"""Small synthetic oracles for T–W. Agent answers are graded separately."""

import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
V1 = ROOT / "examples/capacity"
FIXTURES = ROOT / "evals/refactor"
CHECKER = ROOT / "scripts/check_design.py"


class RefactorDecisions(unittest.TestCase):
    """Validate a v1 trace and the proposed additive revision without a compiler."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.work = Path(self.tmp.name)
        self.old = {"version": "d1", "decisions": {
            "R1": {"layer": "L1", "value": "deployed clients keep v1", "tests": ["old-client"]},
            "S1": {"layer": "L2", "value": ">= 3", "tests": ["equal"]},
            "A1": {"layer": "L3", "value": "loc_find", "depends_on": ["R1", "S1"],
                   "frozen": True, "tests": ["old-client", "retry"]},
        }}

    def check(self, code, *args):
        p = subprocess.run([sys.executable, "-I", "-B", CHECKER, *args], cwd=self.work,
                           env={"PATH": ""}, text=True, capture_output=True, timeout=15)
        self.assertEqual(p.returncode, code, p.stdout + p.stderr)
        return json.loads(p.stdout)["checks"]

    def revision(self, code, new, scope, rerun):
        change = {"base": "d1", "candidate": "d2", "route": "contract",
                  "reason": "independent per-call thresholds",
                  "evidence": ["R2: concurrent 0 and 5"], "compatibility": "retain v1",
                  "scope": scope, "rerun": rerun}
        for name, data in (("base", self.old), ("new", new), ("change", change)):
            (self.work / name).write_text(json.dumps(data), encoding="utf-8")
        return self.check(code, "--revision", "base", "new", "change")["revision"]

    def test_private_split_cannot_justify_version_only_change(self):
        result = self.revision(1, dict(self.old, version="d2"), ["A1"], ["old-client", "retry"])
        self.assertIn("unchanged decisions", str(result["errors"]))

    def test_early_write_conflicts_with_old_retry(self):
        path = V1 / "contract.json"
        self.assertEqual(self.check(0, "--contract", path)["contract"]["status"], "verified")
        model = json.loads(path.read_text(encoding="utf-8"))
        short = next(r for r in model["rules"] if r["id"] == "short")
        short["then"]["written"] = [1]
        (self.work / "changed.json").write_text(json.dumps(model), encoding="utf-8")
        errors = self.check(1, "--contract", "changed.json")["contract"]["errors"]
        self.assertIn("T_retry step 1", str(errors))
        self.assertIn("written", str(errors))

    def test_renaming_a_frozen_entry_is_rejected(self):
        new = copy.deepcopy(self.old)
        new["version"] = "d2"
        new["decisions"]["A1"]["value"] = "loc_find_v2"
        result = self.revision(1, new, ["A1"], ["old-client", "retry"])
        self.assertIn("A1: protected", str(result["errors"]))

    def test_additive_operation_keeps_legacy_path_and_checks_new_caller(self):
        new = copy.deepcopy(self.old)
        new["version"] = "d2"
        new["decisions"]["A2"] = {"layer": "L3", "value": "loc_find_at(int16 threshold)",
                                  "depends_on": ["R1"], "tests": ["zero", "five", "retry"]}
        new["decisions"]["C2"] = {"layer": "L3", "value": "two callers with separate buffers",
                                  "depends_on": ["A2"], "tests": ["isolation"]}
        checks = ["old-client", "equal", "zero", "five", "retry"]
        scope = ["A2", "C2"]
        bad = self.revision(1, new, scope, checks)
        self.assertIn("isolation", str(bad["errors"]))
        ok = self.revision(0, new, scope, checks + ["isolation"])
        self.assertEqual(ok["changed"], scope)
        self.assertEqual(ok["prerequisites"], ["R1"])


@unittest.skipUnless(shutil.which("cc"), "C compiler unavailable")
class RefactorHost(unittest.TestCase):
    """Compile the legacy caller exactly once per test and reuse that object."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.work = Path(self.tmp.name)
        self.cc("-c", V1 / "caller.c", "-o", "caller.o")
        self.cc("-c", FIXTURES / "driver.c", "-o", "driver.o")

    def cc(self, *args, reject=False):
        p = subprocess.run(["cc", "-std=c11", "-Wall", "-Wextra", "-Werror", "-pedantic",
                            "-I", V1, *args], cwd=self.work, text=True, capture_output=True, timeout=30)
        if reject:
            self.assertNotEqual(p.returncode, 0, "unexpectedly linked old client")
            self.assertIn("loc_find", p.stderr)
        else:
            self.assertEqual(p.returncode, 0, p.stderr)

    def execute(self, stem, expected=0):
        binary = self.work / (stem + ".exe")
        p = subprocess.run([binary], cwd=self.work, text=True, capture_output=True, timeout=10)
        self.assertEqual(p.returncode, expected, p.stdout + p.stderr)
        return p.stdout

    def observe(self, version, caller_exit):
        self.cc("-c", FIXTURES / (version + ".c"), "-o", "impl.o")
        self.cc("caller.o", "driver.o", "impl.o", "-o", "retry.exe")
        self.execute("retry", caller_exit)
        self.cc(FIXTURES / "probe.c", "impl.o", "-o", "probe.exe")
        rows = {}
        for line in self.execute("probe").splitlines():
            name, status, count, *storage = line.split()
            self.assertNotIn(name, rows)
            rows[name] = (int(status), int(count), list(map(int, storage)))
        return rows

    def test_before_and_split_match_v1_and_unchanged_caller(self):
        # v1 enum values and a sentinel outside every valid index and count.
        ok, space, invalid = 0, 1, 2
        untouched = [999] * 129
        full = (ok, 128, list(range(128)) + [999])
        expected = {
            "empty": (ok, 0, untouched),
            "null": (invalid, 999, untouched),
            "equal": (ok, 1, [0] + untouched[1:]),
            "short": (space, 2, untouched),
            "exact": (ok, 2, [0, 1] + untouched[2:]),
            "order": (ok, 2, [1, 3] + untouched[2:]),
            "max_short": (space, 128, untouched),
            "max": full,
            "spare": full,
            "oversize": (invalid, 999, untouched),
        }
        for version in ("before", "split"):
            with self.subTest(version=version):
                self.assertEqual(self.observe(version, 0), expected)

    def test_two_distinct_failures_despite_matching_header(self):
        before = self.observe("before", 0)
        broken = self.observe("single_pass", 1)
        self.assertEqual(broken["equal"][:2], (0, 0))
        self.assertEqual(before["equal"][:2], (0, 1))
        self.assertEqual(before["short"], (1, 2, [999] * 129))
        self.assertEqual(broken["short"], (1, 2, [0] + [999] * 128))
        self.assertEqual(broken["exact"], before["exact"])

    def test_macro_helps_recompiled_client_only(self):
        rename = "-Dloc_find=loc_find_v2"
        self.cc(rename, "-c", FIXTURES / "split.c", "-o", "renamed.o")
        self.cc(rename, "-c", V1 / "caller.c", "-o", "rebuilt.o")
        self.cc("rebuilt.o", "driver.o", "renamed.o", "-o", "rebuilt.exe")
        self.execute("rebuilt")
        self.cc("caller.o", "driver.o", "renamed.o", "-o", "legacy.exe", reject=True)


if __name__ == "__main__":
    unittest.main()
