import json
from pathlib import Path
import shutil
import tempfile
import unittest

from _load import ROOT, load

evidence = load("graplica-test", "evidence")


class Evidence(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "consumer"
        shutil.copytree(Path(ROOT) / "examples/scheduling-app", self.root)
        self.manifest = self.root / "graplica/evidence.json"

    def test_report_identifies_changed_links_without_rewriting_manifest(self):
        original = self.manifest.read_bytes()
        self.assertFalse(evidence.verify(self.root)[0]["issues"])
        for path in ("graplica/reviews.csv", "graplica/features.csv"):
            file = self.root / path
            file.write_text(file.read_text().splitlines()[0] + "\n")
        (self.root / "confirm.js").write_text("// changed\n")
        (self.root / "confirm.test.cjs").unlink()
        issues = evidence.verify(self.root)[0]["issues"]
        self.assertEqual({msg.split(":")[0] for msg in issues},
                         {"confirm.js", "confirm.test.cjs", "graplica/features.csv", "graplica/reviews.csv"})
        self.assertEqual(original, self.manifest.read_bytes())

    def test_requires_test_and_project_relative_files(self):
        records = json.loads(self.manifest.read_text())
        records[0]["files"].pop()
        self.manifest.write_text(json.dumps(records))
        with self.assertRaisesRegex(ValueError, "test files are required"):
            evidence.verify(self.root)
        records[0]["files"][0]["path"] = "../outside.md"
        self.manifest.write_text(json.dumps(records))
        with self.assertRaisesRegex(ValueError, "relative project file"):
            evidence.verify(self.root)
