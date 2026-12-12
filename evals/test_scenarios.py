"""Run with python3 -B -m unittest discover -s evals from the skill root."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_design.py"


class ScenarioChecks(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.plan = {"T": {"input": {"rows": [5, 6]}, "requires": {"groups": 1}}}
        self.observations = {
            "T": {"input": {"rows": [5, 6]}, "available": {"groups": (5 + 6) // 12}, "evidence": "group counter"}
        }

    def run_check(self, code, *extra):
        for name, data in (("plan", self.plan), ("observed", self.observations)):
            (self.root / name).write_text(json.dumps(data), encoding="utf-8")
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--scenarios", "plan", "--observations", "observed", *extra],
            cwd=self.root, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return json.loads(result.stdout)["checks"]

    def test_event_requires_a_reachable_stage_even_if_the_trace_agrees(self):
        self.plan["T"]["expect"] = {"emitted": 1}
        self.observations["T"]["actual"] = {"emitted": 1}
        self.assertIn("groups", str(self.run_check(1)))
        self.plan["T"]["input"]["rows"] = self.observations["T"]["input"]["rows"] = [5, 7]
        self.observations["T"]["available"]["groups"] = (5 + 7) // 12
        self.run_check(0)

    def test_sink_failure_and_partial_invalidation(self):
        self.plan["T"] = {"input": {"fail": "store"},
                          "expect": {"app": "failure", "visible": False, "stored": 0}}
        self.observations["T"] = {"input": {"fail": "store"}, "evidence": "mock log",
                                  "actual": {"app": "success", "visible": True, "stored": 0}}
        check = str(self.run_check(1))
        self.assertIn("app", check)
        self.assertIn("visible", check)
        self.observations["T"]["actual"].update(app="failure", visible=False)
        self.run_check(0)

    def test_data_handoff_exact_and_bounded(self):
        text = "Aé猫Z"
        self.plan["T"] = {"input": {"text": text}, "expect": {"span": [1, 6], "unit": "bytes"},
                          "requires": {"extent": 6}}
        offset = [len(text[:i].encode("utf-8")) for i in (1, 3)]
        self.observations["T"] = {"input": {"text": text}, "evidence": "offset probe",
                                  "actual": {"span": offset, "unit": "bytes"},
                                  "available": {"extent": len(text.encode("utf-8"))}}
        self.run_check(0)
        self.observations["T"]["actual"] = {"span": [1, 3], "unit": "scalars"}
        self.assertIn("span", str(self.run_check(1)))
        self.plan["T"]["requires"]["extent"] = 8
        self.assertIn("extent", str(self.run_check(1)))

    def test_caller_cannot_recover_using_a_hidden_cause(self):
        self.plan, self.observations = {}, {}
        for key, action in [("before", "retry"), ("after", "recreate")]:
            self.plan[key] = {"input": {"fault": key}, "allow": [action]}
            self.observations[key] = {"input": {"fault": key}, "evidence": "caller trace",
                                      "visible": {"op": "submit", "status": "busy", "used": 0}, "next": action}
        errors = str(self.run_check(1))
        self.assertIn("before", errors)
        self.assertIn("after", errors)
        self.observations["after"]["visible"]["status"] = "lost"
        self.run_check(0)
        self.observations["after"]["next"] = "retry"
        self.assertIn("retry", str(self.run_check(1)))

    def test_safe_shared_recovery_is_valid(self):
        self.plan = {key: {"input": {"fault": key}, "allow": [key, "stop"]} for key in ("retry", "drain")}
        self.observations = {key: {"input": {"fault": key}, "visible": {"op": "push", "status": -1},
                                   "next": "stop", "evidence": "mock log"} for key in self.plan}
        self.run_check(0)
        self.observations["retry"]["next"] = "retry"
        self.run_check(1)

    def test_stale_and_incomplete_evidence(self):
        self.observations["T"]["input"] = {"rows": [12]}
        self.assertIn("input", str(self.run_check(2)))
        self.observations["T"]["input"] = {"rows": [5, 6]}
        for invalid in (True, -1, 1.5, "1", None):
            self.observations["T"]["available"]["groups"] = invalid
            self.run_check(2)
        self.observations["T"]["available"] = {"tokens": 1}
        self.run_check(2)
        self.observations["T"].pop("evidence")
        self.run_check(2)

    def test_report_all_cases_and_independent_checks(self):
        self.plan["missing"] = self.plan["T"]
        self.observations["extra"] = self.observations["T"]
        result = self.run_check(1, "--header", "absent.h")
        self.assertEqual(result["header"]["status"], "blocked")
        self.assertEqual(result["scenario:missing"]["status"], "blocked")
        self.assertEqual(result["scenario:extra"]["status"], "blocked")
        self.assertEqual(result["scenario:T"]["status"], "counterexample")

    def test_malformed_cases_never_pass(self):
        for invalid in ({}, {"input": {"n": 1}}, {"input": {"n": 1}, "allow": []},
                        {"input": {"n": 1}, "expect": {}}, {"input": {"n": 1}, "unexpected": True}):
            self.plan["T"] = invalid
            self.run_check(2)

    def test_valid_consumer_status_required_for_recovery(self):
        self.plan["T"] = {"input": {"op": "save"}, "allow": ["stop"]}
        self.observations["T"] = {"input": {"op": "save"}, "evidence": "mock trace",
                                  "visible": {"op": "save", "status": 0}, "next": "stop"}
        self.run_check(0)
        for invalid in (None, False, "", ["error"]):
            self.observations["T"]["visible"]["status"] = invalid
            self.run_check(2)

    def test_documented_scenarios_and_missing_file(self):
        guide = (SCRIPT.parents[1] / "references/caller-workflows.md").read_text(encoding="utf-8")
        self.plan, self.observations = [
            json.loads(block.split("```", 1)[0]) for block in guide.split("```json\n")[1:]
        ]
        self.run_check(0)
        self.run_check(2, "--observations", "plan")
        self.run_check(2, "--observations", "absent.json")
