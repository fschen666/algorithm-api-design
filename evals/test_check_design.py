"""Run with python3 -B -m unittest discover -s evals from the skill root."""

import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_design.py"


class DesignChecks(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.contract = {
            "initial": "READY",
            "rules": [
                {"id": "F0", "from": "READY", "op": "feed", "when": {"n": 0},
                 "then": {"status": "OK", "state": "READY", "consumed": 0}, "tests": ["T"]},
                {"id": "F1", "from": "READY", "op": "feed", "when": {"n": 1},
                 "then": {"status": "OK", "state": "STREAMING", "consumed": 1}, "tests": ["T"]},
                {"id": "R", "from": "STREAMING", "op": "reset", "when": {"fault": True},
                 "then": {"status": "FAIL", "state": "FAILED", "result": "clear"}, "tests": ["T"]},
            ],
            "tests": {"T": [
                {"op": "feed", "args": {"n": 0}, "expect": {"status": "OK", "state": "READY", "consumed": 0}},
                {"op": "feed", "args": {"n": 1}, "expect": {"status": "OK", "state": "STREAMING", "consumed": 1}},
                {"op": "reset", "args": {"fault": True},
                 "expect": {"status": "FAIL", "state": "FAILED", "result": "clear"}},
            ]},
        }

    def check(self, *args, code=0):
        (self.root / "table.json").write_text(json.dumps(self.contract))
        p = subprocess.run([sys.executable, str(SCRIPT), *args], cwd=self.root, text=True, capture_output=True)
        self.assertEqual(p.returncode, code, p.stdout + p.stderr)
        return json.loads(p.stdout)

    def test_replay(self):
        result = self.check("--contract", "table.json")
        self.assertEqual(result["checks"]["contract"]["status"], "verified")

    def test_zero_overlaps_general_success(self):
        self.contract["rules"][1]["when"] = {}
        result = self.check("--contract", "table.json", code=1)
        self.assertIn("F0", str(result))
        self.assertIn("F1", str(result))

    def test_failed_reset_conflicts_with_general_failure(self):
        self.contract["rules"].append({
            "id": "ALL", "from": "*", "op": "reset", "when": {"fault": True},
            "then": {"status": "FAIL", "state": "FAILED", "result": "retain"}, "tests": ["T"]})
        self.assertIn("ALL", str(self.check("--contract", "table.json", code=1)))

    def test_null_output_cannot_be_written_even_if_test_agrees(self):
        rule = self.contract["rules"][0]
        step = self.contract["tests"]["T"][0]
        rule["when"]["out"] = step["args"]["out"] = None
        rule["then"]["outputs"] = step["expect"]["outputs"] = {"out": None}
        self.assertIn("out", str(self.check("--contract", "table.json", code=1)))

    def test_missing_and_unexercised_test_ids(self):
        self.contract["rules"][0]["tests"].append("T-MISSING")
        self.assertIn("T-MISSING", str(self.check("--contract", "table.json", code=1)))
        self.contract["tests"]["T-MISSING"] = self.contract["tests"]["T"][1:]
        self.assertIn("F0", str(self.check("--contract", "table.json", code=1)))

    def test_null_slot_vs_writable_slot_holding_null(self):
        self.contract = {
            "initial": "EMPTY",
            "rules": [
                {"id": "null", "op": "create", "from": "EMPTY", "when": {"out": None},
                 "then": {"status": "INVALID", "state": "EMPTY"}, "tests": ["T"]},
                {"id": "slot", "op": "create", "from": "EMPTY", "when": {"out": "writable"},
                 "then": {"status": "FAIL", "state": "EMPTY", "outputs": {"out": None}}, "tests": ["T"]},
            ],
            "tests": {"T": [
                {"op": "create", "args": {"out": None}, "expect": {"status": "INVALID", "state": "EMPTY"}},
                {"op": "create", "args": {"out": "writable"},
                 "expect": {"status": "FAIL", "state": "EMPTY", "outputs": {"out": None}}},
            ]},
        }
        self.check("--contract", "table.json")

    def test_capacity_retry_requires_retained_result(self):
        self.contract = {
            "initial": "QUEUED",
            "rules": [
                {"id": "short", "op": "read", "from": "QUEUED", "when": {"capacity": 1},
                 "then": {"status": "SPACE", "state": "QUEUED", "produced": 0}, "tests": ["retry"]},
                {"id": "exact", "op": "read", "from": "QUEUED", "when": {"capacity": 2},
                 "then": {"status": "OK", "state": "EMPTY", "produced": 2}, "tests": ["retry"]},
            ],
            "tests": {"retry": [
                {"op": "read", "args": {"capacity": 1},
                 "expect": {"status": "SPACE", "state": "QUEUED", "produced": 0}},
                {"op": "read", "args": {"capacity": 2},
                 "expect": {"status": "OK", "state": "EMPTY", "produced": 2}},
            ]},
        }
        self.check("--contract", "table.json")
        self.contract["rules"][0]["then"]["state"] = "EMPTY"
        self.assertIn("0 rules for EMPTY read", str(self.check("--contract", "table.json", code=1)))

    def test_unreachable_call_and_wrong_postcondition(self):
        self.contract["tests"]["T"][0]["expect"]["consumed"] = 1
        self.assertIn("consumed", str(self.check("--contract", "table.json", code=1)))
        self.contract["tests"]["T"].pop(1)
        self.assertIn("reset", str(self.check("--contract", "table.json", code=1)))

    def test_incomplete_evidence_is_not_success(self):
        for contract in ({}, {"initial": "READY", "rules": [], "tests": {}}, {"rules": "bad"}):
            self.contract = contract
            self.check("--contract", "table.json", code=2)
        self.check("--values", "table.json", "--oracle", "table.json", code=2)
        self.check("--header", "missing.h", code=2)

    def test_values_from_independent_probe(self):
        actual = {"padding": math.log(2**-23), "bytes": sum([2388488, 320, 320]),
                  "matches": [[i, i+len(k), j] for i in range(3)
                              for j, k in enumerate(["é", "éx", "x"]) if "ééx".startswith(k, i)]}
        (self.root / "oracle.json").write_text(json.dumps(actual))
        args = ("--values", "values.json", "--oracle", "oracle.json")
        design = {"padding": -87.3365478515625, "bytes": 2388808,
                  "matches": [[0, 1, 0], [0, 2, 1], [1, 2, 0], [1, 3, 1], [2, 3, 2]]}
        (self.root / "values.json").write_text(json.dumps(design))
        result = self.check(*args, code=1)
        for key in design:
            self.assertIn(key, str(result))
        design.update(padding=-15.942385152878742, bytes=2389128)
        del design["matches"][1]
        (self.root / "values.json").write_text(json.dumps(design))
        self.check(*args)

    def test_no_silent_coercion_or_overwrite(self):
        (self.root / "oracle.json").write_text('{"v":0}')
        for content, code in [('{"v":false}', 1), ('{"other":0}', 1), ('{"v":0,"v":0}', 2),
                              ('{"v":NaN}', 2), ('{"v":1e999}', 2), ('{}', 2)]:
            (self.root / "values.json").write_text(content)
            self.check("--values", "values.json", "--oracle", "oracle.json", code=code)

    @unittest.skipUnless(shutil.which("cc"), "C compiler unavailable")
    def test_real_header_and_caller(self):
        header = self.root / "api.h"
        caller = self.root / "caller.c"
        header.write_text("#include <stddef.h>\nvoid init(int *, size_t);\n")
        args = ("--header", "api.h", "--caller", "caller.c")
        caller.write_text('#include "api.h"\nvoid f(void){int x; init(&x, sizeof x);}\n')
        self.check(*args)
        caller.write_text('#include "api.h"\nvoid f(void){int x = init(); (void)x;}\n')
        self.check(*args, code=1)
        caller.write_text("void f(void){}\n")
        self.check(*args, code=1)
        header.write_text("void init(int *, size_t);\n")
        self.check("--header", "api.h", code=1)
        result = self.check("--header", "api.h", "--cc", "missing-cc", "--contract", "table.json", code=2)
        self.assertEqual(result["checks"]["contract"]["status"], "verified")
