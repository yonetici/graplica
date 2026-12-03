import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from _load import load
from test_hooks_cli import cli, guard


class BrandPolicy(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.brand = self.root / "graplica" / "brand.json"
        self.brand.parent.mkdir()
        self.sweep = load("graplica-brand", "sweep")
        self.line = '<h1>OldCo</h1><meta content="OldCo">'
        self.rule = {"file": "index.html", "lineText": self.line, "column": 5,
                     "match": "OldCo", "kind": "name", "reason": "Migration heading"}

    def run_hook(self, config):
        self.brand.write_text(json.dumps(config))
        return guard.evaluate({"cwd": str(self.root), "toolCall": {"args": {"command": "vercel --prod"}}})

    def test_approval_is_single_use_and_column_scoped(self):
        (self.root / "index.html").write_text((self.line + "\n") * 2)
        (self.root / "copied.html").write_text(self.line)
        hits = self.sweep.sweep(self.root, avoid=["OldCo"], allowlist=[self.rule])
        approved = [h for h in hits if h["status"] == "approved"]
        self.assertEqual([(h["file"], h["line"], h["column"]) for h in approved], [("index.html", 1, 5)])
        self.assertEqual(len(self.sweep.blocking(hits)), 5)
        self.assertIn("Migration heading", self.sweep.render(hits))
        (self.root / "index.html").unlink()
        hits = self.sweep.sweep(self.root, avoid=["OldCo"], allowlist=[self.rule])
        self.assertEqual(sum(h["status"] == "unused" for h in hits), 1)

    def test_hook_counts_every_blocker_and_reports_first_three(self):
        folder = self.root / "OldCo-folder"
        folder.mkdir()
        (folder / "OldCo.txt").write_text("OldCo old.example #abc")
        (self.root / "index.html").write_text(self.line)
        config = {"avoid": ["OldCo"], "domains": ["old.example"], "colors": ["#aabbcc"],
                  "outputs": ["index.html"], "allowlist": [self.rule, dict(self.rule, file="unused.html")]}
        full = self.sweep.sweep(self.root, **config)
        streamed = []
        self.assertEqual(self.sweep.sweep(self.root, on_finding=streamed.append, **config), [])
        self.assertEqual(streamed, full)
        blockers = self.sweep.blocking(full)
        self.assertEqual(len(blockers), 6)
        sample = ", ".join("%s (%s)" % (hit["file"], hit["kind"]) for hit in blockers[:3])
        result = self.run_hook(config)
        self.assertEqual(result["decision"], "deny")
        self.assertIn("6 leftover reference(s) to the target product found (%s)." % sample, result["reason"])

    def test_output_required_even_inside_skipped_build_directory(self):
        cfg = {"avoid": ["OldCo"], "outputs": ["dist/index.html"]}
        self.assertEqual(self.run_hook(cfg)["decision"], "deny")
        (self.root / "dist").mkdir()
        page = self.root / cfg["outputs"][0]
        page.write_text("OldCo")
        self.assertEqual(self.run_hook(cfg)["decision"], "deny")
        page.write_text("NewCo")
        self.assertEqual(self.run_hook(cfg)["decision"], "allow")

    def test_invalid_configuration_is_audited(self):
        for cfg in [{}, {"avoid": "OldCo"}, {"outputs": ["../outside.xml"]},
                    {"avoid": ["OldCo"], "allowlist": [dict(self.rule, reason=" ")]}]:
            self.assertEqual(self.run_hook(cfg)["decision"], "deny")
        records = (self.brand.parent / "audit.log").read_text().splitlines()
        self.assertEqual(len(records), 4)
        for record in records:
            entry = json.loads(record)
            self.assertEqual(entry["decision"], "deny")
            self.assertTrue(entry["reason"] and entry["timestamp"])

    def test_deadline_checked_inside_one_directory(self):
        for i in range(30):
            (self.root / ("%d.txt" % i)).touch()
        # Keep a single walk entry so only an intra-directory check can expire.
        files = [p.name for p in self.root.glob("*.txt")]
        with patch.object(self.sweep.os, "walk", return_value=[(self.root, [], files)]), \
             patch.object(self.sweep.time, "monotonic", side_effect=[0, 0, 0, 16]):
            with self.assertRaises(self.sweep.SweepTimeout):
                self.sweep.sweep(self.root, avoid=["OldCo"], max_seconds=15)

    def test_stage_gate_uses_consumer_contracts(self):
        self.brand.write_text('{"avoid": "wrong type here"}')
        self.assertTrue(any("avoid" in msg for msg in cli.missing_artifacts(self.root, "graplica-brand")))
        (self.brand.parent / "features.csv").write_text("feature,irrelevant_column\nA,B\n")
        self.assertTrue(any("priority" in msg for msg in cli.missing_artifacts(self.root, "graplica-recon")))
