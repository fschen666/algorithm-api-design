# Executable design checks

Check applicable design claims before assigning readiness. Reuse project
checks if they cover the same assertions. For the optional Python 3 helper, set
`SKILL_DIR` to this skill's directory and run from the design workspace.
Use only the flag groups that apply.

```sh
python3 "$SKILL_DIR/scripts/check_design.py" \
  --contract contract.json \
  --values design-values.json --oracle reference-values.json
```

The contract, value, scenario and [revision](iteration.md#optional-offline-impact-check)
checks do not invoke a C compiler. When execution is unavailable, walk the
same cases explicitly, show the arithmetic and record the limits of review.
Do not mark unexecuted commands verified.

Save stdout and the exit code alongside the commands, compiler version, inputs,
source locations and probe code needed to repeat the checks. Each supplied
group reports separately. Exit 0 means the requested checks passed. Exit 1
means at least one counterexample. Exit 2 means blocked or malformed inputs.
Check compiler diagnostics for environment failures. No invocation establishes
overall readiness. List omitted material checks as blocked with reasons or
not applicable. A missing SDK does not block these checks.

## Optional engineering checks

When practical, check the actual language and binding. For C use:

```sh
python3 "$SKILL_DIR/scripts/check_design.py" --header api.h --caller caller.c
```

Use the self-contained public header and the same short consumer flow that the
design references. The helper uses C11 and a GCC/Clang-compatible compiler
(`--cc`, `--std`), checks the header alone, then checks that the caller
includes that header and compiles with strict diagnostics. Exercise real
signatures, cfg initialization, status branches, output arguments and cleanup.
A duplicate set of prototypes or an include-only file is insufficient.
For C++ use the project's C++ compiler and a real C++ call site. Check C
linkage where shared with C. Never force native C++ through this C checker.
Use target compilers and layout assertions where applicable and available.
Keep host and target conclusions separate. The helper reports each requested
group independently. A blocked engineering group leaves design results intact.

For business flows use the [caller workflow procedure](caller-workflows.md)
and optional `--scenarios` / `--observations` check. Compile-only success
does not exercise consumer branches. A matched transition does not establish
that a workload can reach its input or deliver the required result.

## State, failure and retry

Use one authoritative operation table. For a new design the JSON below can
serve as its executable rows. For an existing workflow, derive a temporary
projection from the original table and acceptance cases. Cite the exact
rows, preserve contradictory rules and compare against every relevant header
comment and call site. Do not silently correct inputs to obtain a pass. The
helper cannot infer missing behavior or parse arbitrary prose.

```json
{
  "initial": "READY",
  "rules": [
    {"id":"F0","from":"READY","op":"feed","when":{"n":0},
     "then":{"status":"OK","state":"READY","consumed":0},"tests":["T1"]},
    {"id":"F1","from":"READY","op":"feed","when":{"n":1},
     "then":{"status":"OK","state":"ACTIVE","consumed":1},"tests":["T1"]},
    {"id":"R1","from":"ACTIVE","op":"reset","when":{"fault":true},
     "then":{"status":"FAIL","state":"FAILED","result":"retained"},"tests":["T1"]}
  ],
  "tests": {
    "T1":[
      {"op":"feed","args":{"n":0},"expect":{"status":"OK","state":"READY","consumed":0}},
      {"op":"feed","args":{"n":1},"expect":{"status":"OK","state":"ACTIVE","consumed":1}},
      {"op":"reset","args":{"fault":true},"expect":{"status":"FAIL","state":"FAILED","result":"retained"}}
    ]
  }
}
```

- Every trace starts at `initial`. Every named test must exist and visit its
  linked rule. Use a setup sequence to reach the tested state. Each step must
  match one rule with the same operation, state and guard. The checker compares
  the whole expected outcome and advances to the declared next state.
- Only `from` accepts the wildcard `"*"`. A guard matches exact JSON values
  on all named keys. Omitted keys are unconstrained, so an empty guard
  overlaps every guard for the same operation and state. Partition real
  domains into disjoint cases such as zero, positive and oversize. Include
  failure injection and queue state explicitly when they affect outcomes.
- Outcomes require `status` and `state`. Include material counts, result
  validity, cfg changes and recovery effects. For an output pointer use
  `"args":{"out":null}` for NULL or `"args":{"out":"writable"}` for valid
  storage. Encode writes and expected pointee observations under
  `"outputs":{"out":null}` inside the outcome when a NULL value is stored.
  Omit that entry for a NULL address. Check logical consumption separately.
- Cover success, rejection and partial failure, failed reset, repeated finish,
  drain, retry and destruction as applicable. Compare capacity at required
  count minus one, exact and plus one. Independently check that retry makes
  progress without extra consumption or lost results. Use small probes for
  arithmetic and properties beyond finite traces. Never dereference expired
  buffers or invoke undefined operations to test a lifetime rule.

## Independent values and expected results

Extract named values from the final design, cfg, ledger and tests into one
nonempty JSON object. Compute the comparison object independently using a
small, inspected probe based on the original expression, fixture, source path
or requirement. For example, compare a storage summary against the sum of
the shipped members, and a text span expectation against offsets enumerated
from the input fixture. Retain the extraction and the derivation. A second
copy of design values or a stub echoing them supplies no independent evidence.

Use the same keys and units. Comparison is exact, including types and array
order. Preserve source precision, rounding, clipping, encoding and operation
order. Normalize both sides to the documented representation before comparison.
For a specified tolerance, test that property in a separate numeric probe and
record the actual error and threshold. Never invent tolerances. For RAM, sum
only simultaneously live allocations in each region and leave unknown terms
explicit. Check sizes and offsets for the selected ABI.

The helper reads data and invokes a compiler only when requested. Inspect
probes before running them independently. A successful comparison cannot
establish the source of the values, coverage of unmodeled cases or runtime
conformance. Report those limits using [validation](validation.md).
