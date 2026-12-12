"""Exercise the optional revision check with a compiler-free environment."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class RevisionChecks(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.work = Path(work.name)
        self.base = {
            "version": "v3",
            "decisions": {
                "R": {"layer": "L1", "value": "exact reservation", "tests": ["T0"]},
                "S": {"layer": "L2", "value": 0.4, "tests": ["T1"]},
                "Q": {"layer": "L3", "value": "size(rate)", "depends_on": ["R"], "tests": ["T2"]},
                "U": {"layer": "L3", "value": "reserve then open", "depends_on": ["Q"], "tests": ["T3"]},
                "A": {"layer": "L4", "value": "aligned storage", "depends_on": ["U"], "tests": ["T4"]},
            },
        }
        self.proposal = deepcopy(self.base)
        self.proposal["version"] = "v4"
        self.proposal["decisions"]["Q"]["value"] = "size(rate, package)"
        self.change = {
            "base": "v3", "candidate": "v4", "route": "contract", "scope": ["Q"],
            "reason": "rate alone is insufficient",
            "evidence": ["W7", "W8"], "compatibility": "source and ABI break, rebuild required",
            "rerun": ["T2", "T3", "T4"],
        }

    def check(self, expected):
        files = ["base.json", "proposal.json", "feedback.json"]
        for name, data in zip(files, [self.base, self.proposal, self.change]):
            (self.work / name).write_text(json.dumps(data), encoding="utf-8")
        before = {p.name: p.read_bytes() for p in self.work.iterdir()}
        p = subprocess.run([sys.executable, "-I", "-B", str(ROOT / "scripts/check_design.py"),
                            "--revision", *files], cwd=self.work, env={"PATH": ""}, capture_output=True, text=True)
        self.assertEqual(p.returncode, expected, p.stderr + p.stdout)
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.work.iterdir()})
        return json.loads(p.stdout)["checks"]["revision"]

    def test_transitive_impact_without_compiler(self):
        result = self.check(0)
        self.assertEqual(result["status"], "verified")
        self.assertEqual(result["changed"], ["Q"])
        self.assertEqual(result["prerequisites"], ["R"])
        self.assertEqual(result["affected"], ["A", "Q", "U"])
        self.assertEqual(result["required_tests"], ["T2", "T3", "T4"])

    def test_cannot_hide_prior_consumer_by_removing_dependency(self):
        self.proposal["decisions"]["U"].pop("depends_on")
        self.change["scope"].append("U")
        self.change["rerun"].remove("T4")
        self.assertIn("T4", str(self.check(1)["errors"]))

    def test_protected_semantics_business_and_frozen_abi(self):
        base, proposal, change = self.base, self.proposal, self.change
        for key in ["R", "S", "A"]:
            with self.subTest(key=key):
                self.base, self.proposal, self.change = deepcopy((base, proposal, change))
                if key == "A":
                    self.base["decisions"][key]["frozen"] = True
                self.proposal["decisions"][key]["value"] = "relaxed"
                self.change["scope"].append(key)
                self.assertIn("protected", str(self.check(1)["errors"]))

    def test_wrong_base_unrelated_edit_or_version_only(self):
        self.change["base"] = "v2"
        self.assertIn("base", str(self.check(1)["errors"]))
        self.change["base"] = "v3"
        self.proposal["decisions"]["A"]["value"] = "other layout"
        self.assertIn("scope", str(self.check(1)["errors"]))
        self.proposal["decisions"] = self.base["decisions"]
        self.assertIn("unchanged", str(self.check(1)["errors"]))

    def test_no_silent_test_loss_or_layer_relabel(self):
        self.proposal["decisions"]["Q"]["tests"] = ["T5"]
        self.change["rerun"].append("T5")
        self.assertIn("T2", str(self.check(1)["errors"]))
        self.proposal["decisions"]["Q"]["layer"] = "L4"
        self.assertIn("layer", str(self.check(1)["errors"]))

    def test_stale_candidate_and_missing_evidence(self):
        self.change["candidate"] = "v3"
        self.assertIn("candidate", str(self.check(1)["errors"]))
        self.change["evidence"] = []
        self.assertEqual(self.check(2)["status"], "blocked")

    def test_new_dependency_and_missing_decision(self):
        self.proposal["decisions"]["adapter"] = {
            "layer": "L4", "value": "new", "depends_on": ["Q"], "tests": ["T5"],
        }
        self.change["scope"].append("adapter")
        self.assertIn("T5", str(self.check(1)["errors"]))
        self.change["rerun"].append("T5")
        self.check(0)
        self.proposal["decisions"]["adapter"]["depends_on"] = ["absent"]
        self.assertEqual(self.check(2)["status"], "blocked")

    def test_build_or_implementation_feedback_does_not_reopen_design(self):
        for route in ("environment", "implementation", "verification", "investigate", "baseline-review", "keep"):
            self.change["route"] = route
            self.assertIn("route", str(self.check(1)["errors"]))

    def test_reordered_links_and_default_flags_are_not_revisions(self):
        self.base["decisions"]["Q"].update(depends_on=["R", "S"], tests=["T2", "T5"])
        self.proposal["decisions"]["Q"].update(value="size(rate)", depends_on=["S", "R"],
                                                  tests=["T5", "T2"], frozen=False)
        self.assertIn("unchanged", str(self.check(1)["errors"]))

    def test_documented_revision(self):
        guide = (ROOT / "references/iteration.md").read_text(encoding="utf-8")
        self.base, self.proposal, self.change = [
            json.loads(block.split("```", 1)[0]) for block in guide.split("```json\n")[1:]
        ]
        result = self.check(0)
        self.assertEqual(result["changed"], ["B"])
        self.assertEqual(result["affected"], ["B", "C"])
        self.assertEqual(result["prerequisites"], ["R"])
        self.assertEqual(result["required_tests"], ["T2", "T3"])
