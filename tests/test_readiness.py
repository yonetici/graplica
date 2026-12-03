import io
import json
import shutil
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from _load import ROOT, load

parity = load("graplica-diff", "parity")


class Readiness(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "graplica"
        shutil.copytree(Path(ROOT) / "examples/scheduling-app/graplica", self.root)
        self.path = self.root / "qa.json"
        self.report = json.loads(self.path.read_text())

    def run_check(self, build="scheduling-booking-2"):
        self.path.write_text(json.dumps(self.report))
        output = io.StringIO()
        with redirect_stdout(output):
            code = parity.main([str(self.root / "features.csv"), "--qa", str(self.path),
                                "--build", build, "--json"])
        return code, json.loads(output.getvalue())["readiness"]

    def test_ready_only_for_scoped_features(self):
        code, qa = self.run_check()
        self.assertEqual((code, qa["verdict"]), (0, "ready"))
        self.assertEqual(qa["deferred"], [])
        matrix = self.root / "features.csv"
        matrix.write_text(matrix.read_text().replace("Persist a reservation,booking,must,yes,yes",
                                                     "Persist a reservation,booking,must,yes,skip"))
        self.assertIn("Persist a reservation", self.run_check()[1]["deferred"])

    def test_open_s2_blocks_even_with_missing_evidence(self):
        self.report["bugs"] = [{"id": "B1", "severity": "S2", "status": "open"}]
        self.report["tests"] = []
        code, qa = self.run_check()
        self.assertEqual((code, qa["verdict"]), (1, "blocked"))
        self.assertIn("Open S2: B1", qa["blockers"])
        self.assertTrue(qa["missing_evidence"])

    def test_changed_test_result_or_wrong_build_is_incomplete(self):
        self.assertEqual(self.run_check("another-build")[1]["verdict"], "incomplete")
        (self.root / "qa/appointment.txt").write_text("changed")
        code, qa = self.run_check()
        self.assertEqual((code, qa["verdict"]), (1, "incomplete"))
        self.assertIn("Missing or changed evidence: qa/appointment.txt", qa["missing_evidence"])

    def test_missing_bug_review_and_uncovered_new_feature(self):
        self.report.pop("bugs")
        self.report["tests"][0]["features"] = ["Local time preview"]
        code, qa = self.run_check()
        self.assertEqual((code, qa["verdict"]), (1, "incomplete"))
        self.assertIn("Bug review missing", qa["missing_evidence"])
        self.assertTrue(any("Show host time" in gap for gap in qa["missing_evidence"]))

    def test_failed_case_and_unimplemented_must_have(self):
        self.report["tests"][0]["result"] = "fail"
        matrix = self.root / "features.csv"
        matrix.write_text(matrix.read_text().replace("booking,must,no,yes", "booking,must,no,no"))
        code, qa = self.run_check()
        self.assertEqual((code, qa["verdict"]), (1, "blocked"))
        self.assertEqual(len(qa["blockers"]), 2)
