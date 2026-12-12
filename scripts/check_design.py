"""Check contracts, scenarios, values and revision impact. C compilation is optional."""

import argparse
from itertools import combinations
import json
from pathlib import Path
import re
import subprocess


def unique_object(pairs):
    data = {}
    for key, value in pairs:
        if not key.strip() or key in data:
            raise ValueError(f"blank or duplicate key {key!r}")
        data[key] = value
    return data


def canonical(value):
    # Preserve JSON type distinctions, including false vs 0, and reject NaN/Inf.
    return json.dumps(value, sort_keys=True, allow_nan=False, ensure_ascii=False)


def load(path):
    data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
    canonical(data)
    if not isinstance(data, dict) or not data:
        raise ValueError(f"{path}: expected a nonempty JSON object")
    return data


def differences(expected, actual):
    errors = []
    for key in sorted(expected.keys() | actual.keys()):
        if key not in actual:
            errors.append(f"{key}: missing")
        elif key not in expected:
            errors.append(f"{key}: unexpected")
        elif canonical(expected[key]) != canonical(actual[key]):
            errors.append(f"{key}: expected {canonical(expected[key])}, got {canonical(actual[key])}")
    return errors


def check_values(values, oracle):
    if values.samefile(oracle):
        raise ValueError("supply a separate independently computed oracle")
    return differences(load(oracle), load(values))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def validate_row(row, rule, label):
    fields = {"id", "from", "op", "when", "then", "tests"} if rule else {"op", "args", "expect"}
    require(isinstance(row, dict) and row.keys() == fields, f"{label}: expected fields {sorted(fields)}")
    names = [row["op"]]
    if rule:
        tests = row["tests"]
        require(isinstance(tests, list) and tests, f"{label}: missing test IDs")
        names.extend([row["from"], row["id"], *tests])
    args = row["when" if rule else "args"]
    result = row["then" if rule else "expect"]
    require(isinstance(args, dict) and isinstance(result, dict), f"{label}: expected input and outcome objects")
    require(isinstance(result.get("outputs", {}), dict), f"{label}: outputs must be an object")
    names.extend([result.get("state"), result.get("status")])
    require(all(isinstance(name, str) and name.strip() for name in names), f"{label}: invalid ID, state or status")
    require(result["state"] != "*", f"{label}: expected a concrete next state")


def check_contract(path):
    model = load(path)
    require(model.keys() == {"initial", "rules", "tests"}, "contract requires initial, rules and tests")
    initial, rules, tests = model["initial"], model["rules"], model["tests"]
    require(isinstance(initial, str) and initial.strip() and initial != "*", "invalid initial state")
    require(isinstance(rules, list) and rules and isinstance(tests, dict) and tests, "empty rules or tests")
    ids = set()
    errors = []
    for index, rule in enumerate(rules):
        validate_row(rule, True, f"rule {index}")
        name = rule["id"]
        require(name not in ids, f"duplicate rule {name}")
        ids.add(name)
        for test in sorted(set(rule["tests"]) - tests.keys()):
            errors.append(f"{name}: unknown test {test}")

    # Guards are conjunctions of exact values. Missing keys impose no constraint.
    for a, b in combinations(rules, 2):
        if a["op"] != b["op"] or (a["from"] != b["from"] and "*" not in (a["from"], b["from"])):
            continue
        left, right = a["when"], b["when"]
        if all(canonical(left[k]) == canonical(right[k]) for k in left.keys() & right.keys()):
            errors.append(f"{a['id']} and {b['id']}: overlapping rules for {a['op']}")

    exercised = set()
    for test, steps in tests.items():
        require(isinstance(steps, list) and steps, f"{test}: empty trace")
        state = initial
        for index, step in enumerate(steps, 1):
            label = f"{test} step {index}"
            validate_row(step, False, label)
            args = step["args"]
            matches = [
                rule for rule in rules
                if rule["op"] == step["op"] and rule["from"] in ("*", state)
                and all(k in args and canonical(args[k]) == canonical(v) for k, v in rule["when"].items())
            ]
            if len(matches) != 1:
                errors.append(f"{label}: {len(matches)} rules for {state} {step['op']} {args}")
                break
            rule = matches[0]
            exercised.add((rule["id"], test))
            result = rule["then"]
            for error in differences(step["expect"], result):
                errors.append(f"{label} {rule['id']}: {error}")
            outputs = result.get("outputs", {}).keys() | step["expect"].get("outputs", {}).keys()
            for output in sorted(outputs):
                if args.get(output) is None:
                    errors.append(f"{label}: cannot write or inspect null or absent output {output}")
            state = result["state"]
    for rule in rules:
        for test in rule["tests"]:
            if test in tests and (rule["id"], test) not in exercised:
                errors.append(f"{rule['id']}: not exercised by {test}")
    return errors


def compile_c(header, caller, cc, standard):
    header = header.resolve(strict=True)
    command = [cc, "-std=" + standard, "-Wall", "-Wextra", "-Werror", "-pedantic",
               "-fsyntax-only", "-x", "c", "-I", str(header.parent)]
    if caller:
        command.extend(["-H", str(caller.resolve(strict=True))])
    else:
        command.extend(["-include", str(header), "-"])
    result = subprocess.run(command, input="", capture_output=True, text=True, timeout=30)
    if result.returncode:
        return [result.stderr.strip() or f"compiler exited {result.returncode}"]
    if caller:
        includes = re.findall(r"^\.+ (.+)$", result.stderr, re.MULTILINE)
        if not any(Path(name).resolve() == header for name in includes):
            return [f"{caller}: compiler did not report including {header}"]
    return []


def check_scenario(name, plan, observation, recoveries):
    require(isinstance(plan, dict) and isinstance(observation, dict), "missing scenario or observation")
    require(plan.keys() <= {"input", "expect", "requires", "allow"} and len(plan) >= 2,
            "supply input and at least one of expect, requires or allow")
    require(isinstance(plan.get("input"), dict) and plan["input"], "missing concrete input")
    require(canonical(plan["input"]) == canonical(observation.get("input")), "input differs or missing")
    evidence = observation.get("evidence")
    require(isinstance(evidence, str) and evidence.strip(), "missing evidence reference")
    fields = {"input", "evidence"}
    errors = []
    for wanted, measured in (("expect", "actual"), ("requires", "available")):
        if wanted not in plan:
            continue
        fields.add(measured)
        expected, observed = plan[wanted], observation.get(measured)
        require(isinstance(expected, dict) and expected and isinstance(observed, dict),
                f"expected nonempty {wanted} and corresponding {measured} object")
        require(expected.keys() == observed.keys(), f"{wanted} and {measured} keys differ")
        if wanted == "expect":
            errors.extend(differences(expected, observed))
        else:
            for key, minimum in sorted(expected.items()):
                available = observed[key]
                require(all(type(v) is int and v >= 0 for v in (minimum, available)),
                        f"{key}: expected nonnegative integer counts in matching units")
                if minimum > available:
                    errors.append(f"{key}: requires {minimum}, only {available} available")

    if "allow" in plan:
        fields.update(("visible", "next"))
        choices = plan["allow"]
        visible, action = observation.get("visible"), observation.get("next")
        require(isinstance(choices, list) and choices and
                all(isinstance(v, str) and v.strip() for v in [*choices, action]), "invalid allow or next")
        require(isinstance(visible, dict) and isinstance(visible.get("op"), str) and visible["op"].strip(),
                "visible must identify the public operation")
        status = visible.get("status")
        require(type(status) is int or (isinstance(status, str) and status.strip()),
                "visible.status must be an integer or a nonempty string")
    require(observation.keys() == fields, f"expected observation fields {sorted(fields)}")
    if "allow" in plan:
        # Never group by the hidden fault, fixture ID or internal destination state.
        recoveries.setdefault(canonical(visible), []).append((name, set(choices), action))
    return errors


def scenario_checks(plans, observations, checks):
    require(plans and observations, "supply both --scenarios and --observations")
    require(not plans.samefile(observations), "supply separate scenario and observation files")
    plan, observed = load(plans), load(observations)
    recoveries = {}
    for name in sorted(plan.keys() | observed.keys()):
        checks[f"scenario:{name}"] = checked(check_scenario, name, plan.get(name), observed.get(name), recoveries)
    for rows in recoveries.values():
        # An action must be safe for every case indistinguishable to the caller.
        safe = set.intersection(*(choices for _, choices, _ in rows))
        for name, _, action in rows:
            if action not in safe:
                result = checks[f"scenario:{name}"]
                result["status"] = "counterexample"
                peers = ", ".join(case for case, _, _ in rows)
                result["errors"].append(
                    f"{action!r} unsafe for identical observations [{peers}], common choices {sorted(safe)}"
                )


def identifiers(values, label, *, allow_empty=False):
    require(isinstance(values, list) and (values or allow_empty)
            and all(isinstance(v, str) and v.strip() for v in values),
            f"{label}: expected a list of nonempty identifiers")
    require(len(values) == len(set(values)), f"{label}: duplicate identifiers")
    return set(values)


def decision_index(snapshot):
    require(snapshot.keys() == {"version", "decisions"}, "snapshot requires version and decisions")
    require(isinstance(snapshot["version"], str) and snapshot["version"].strip(), "invalid version")
    items = snapshot["decisions"]
    require(isinstance(items, dict) and items, "empty decision index")
    for name, row in items.items():
        require(isinstance(row, dict) and row.keys() <= {"layer", "value", "depends_on", "tests", "frozen"}
                and "value" in row and row.get("layer") in ("L1", "L2", "L3", "L4"), f"{name}: invalid decision")
        require(isinstance(row.get("frozen", False), bool), f"{name}: invalid frozen flag")
        row["tests"] = sorted(identifiers(row.get("tests"), f"{name}.tests"))
        deps = identifiers(row.get("depends_on", []), f"{name}.depends_on", allow_empty=True)
        require(name not in deps and deps <= items.keys(), f"{name}: unknown or self dependency")
        row["depends_on"] = sorted(deps)
        row.setdefault("frozen", False)
    return items


def reachable(start, edges):
    seen = set(start)
    pending = list(start)
    while pending:
        for key in edges.get(pending.pop(), set()) - seen:
            seen.add(key)
            pending.append(key)
    return seen


def check_revision(base_path, candidate_path, change_path):
    base, candidate, change = map(load, (base_path, candidate_path, change_path))
    old, new = decision_index(base), decision_index(candidate)
    for key in ("base", "candidate", "route", "reason", "compatibility"):
        require(isinstance(change.get(key), str) and change[key].strip(), f"missing {key}")
    identifiers(change.get("evidence"), "evidence")
    scope = identifiers(change.get("scope"), "scope")
    rerun = identifiers(change.get("rerun"), "rerun")
    errors = []
    if change["route"] != "contract":
        errors.append("only a reviewed contract route permits local revision")
    if change["base"] != base["version"]:
        errors.append("base version mismatch")
    if change["candidate"] != candidate["version"] or candidate["version"] == base["version"]:
        errors.append("candidate needs a distinct matching version")
    changed = {key for key in old.keys() | new.keys() if canonical(old.get(key)) != canonical(new.get(key))}
    if not changed:
        errors.append("unchanged decisions: retain the existing version")
    if changed != scope:
        errors.append(f"change differs from reviewed scope: {sorted(changed ^ scope)}")
    for key in sorted(changed):
        prior, proposed = old.get(key), new.get(key)
        if any(row and row["layer"] in ("L1", "L2") for row in (prior, proposed)) or (prior and prior.get("frozen")):
            errors.append(f"{key}: protected decision requires a separate baseline review")
        if prior and proposed:
            if prior["layer"] != proposed["layer"]:
                errors.append(f"{key}: layer changed")
            dropped = set(prior["tests"]) - set(proposed["tests"])
            if dropped:
                errors.append(f"{key}: dropped acceptance links {sorted(dropped)}")

    # Use both graphs so a removed dependency cannot hide an existing consumer.
    users, inputs = {}, {}
    for index in (old, new):
        for key, row in index.items():
            for dep in row.get("depends_on", []):
                users.setdefault(dep, set()).add(key)
                inputs.setdefault(key, set()).add(dep)
    affected = reachable(changed, users)
    prerequisites = reachable(changed, inputs) - changed
    required = {test for index in (old, new) for key in affected if key in index for test in index[key]["tests"]}
    if required - rerun:
        errors.append(f"missing regression checks: {sorted(required - rerun)}")
    return {
        "status": "counterexample" if errors else "verified", "errors": errors,
        "changed": sorted(changed), "prerequisites": sorted(prerequisites),
        "affected": sorted(affected), "required_tests": sorted(required),
    }


def checked(check, *params):
    try:
        errors = check(*params)
        status = "counterexample" if errors else "verified"
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        status, errors = "blocked", [str(exc)]
    return {"status": status, "errors": errors}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--header", type=Path)
    parser.add_argument("--caller", type=Path)
    parser.add_argument("--cc", default="cc", help="GCC or Clang compatible C compiler")
    parser.add_argument("--std", default="c11")
    parser.add_argument("--contract", type=Path)
    parser.add_argument("--values", type=Path)
    parser.add_argument("--oracle", type=Path)
    parser.add_argument("--scenarios", type=Path, help="caller requirements keyed by case ID")
    parser.add_argument("--observations", type=Path, help="independent probes for those exact inputs")
    parser.add_argument("--revision", nargs=3, type=Path, metavar=("BASE", "CANDIDATE", "CHANGE"),
                        help="compare decision indexes and a proposed change without modifying them")
    args = parser.parse_args()
    checks = {}

    if args.header:
        checks["header"] = checked(compile_c, args.header, None, args.cc, args.std)
        if args.caller:
            checks["caller"] = checked(compile_c, args.header, args.caller, args.cc, args.std)
    elif args.caller:
        checks["caller"] = {"status": "blocked", "errors": ["--caller requires --header"]}
    if args.contract:
        checks["contract"] = checked(check_contract, args.contract)
    if args.values and args.oracle:
        checks["values"] = checked(check_values, args.values, args.oracle)
    elif args.values or args.oracle:
        checks["values"] = {"status": "blocked", "errors": ["supply both --values and --oracle"]}
    if args.scenarios or args.observations:
        try:
            scenario_checks(args.scenarios, args.observations, checks)
        except (OSError, ValueError) as exc:
            checks["scenarios"] = {"status": "blocked", "errors": [str(exc)]}
    if args.revision:
        try:
            checks["revision"] = check_revision(*args.revision)
        except (OSError, ValueError) as exc:
            checks["revision"] = {"status": "blocked", "errors": [str(exc)]}
    if not checks:
        parser.error("supply --header, --contract, --revision, --values/--oracle or --scenarios/--observations")
    print(json.dumps({"checks": checks}, indent=2, ensure_ascii=False))
    statuses = {check["status"] for check in checks.values()}
    if "counterexample" in statuses:
        return 1
    return 2 if "blocked" in statuses else 0


if __name__ == "__main__":
    raise SystemExit(main())
