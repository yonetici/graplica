import io
import json
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from _load import ROOT, load
from test_hooks_cli import cli


class DeliveryChecks(unittest.TestCase):
    def test_retry_and_parallel_stage_writers(self):
        with tempfile.TemporaryDirectory() as tmp:
            cli.init_state(tmp, "Scheduling")
            cli.set_stage(tmp, "graplica-build", "in_progress")
            path = Path(cli.state_path(tmp))
            before = path.read_bytes()
            cli.init_state(tmp, "Scheduling")
            self.assertEqual(path.read_bytes(), before)
            with self.assertRaises(ValueError):
                cli.init_state(tmp, "Other project")
            procs = [subprocess.Popen([sys.executable, Path(ROOT) / "scripts/graplica.py",
                                       "state", "set", stage, "in_progress", "--root", tmp],
                                      stdout=subprocess.DEVNULL) for stage in cli.FULL_STAGES]
            self.assertEqual([proc.wait() for proc in procs], [0] * len(procs))
            self.assertEqual(set(cli.read_state(tmp)[0]["stages"].values()), {"in_progress"})
            cli.set_stage(tmp, "graplica-recon", "done", force=True)
            before = path.read_bytes()
            with redirect_stdout(io.StringIO()):
                self.assertEqual(cli.main(["state", "verify", "--root", tmp]), 1)
            self.assertEqual(path.read_bytes(), before)

    def test_failed_package_preserves_install(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "graplica"
            cli.package_plugin(dest)
            before = (dest / "plugin.json").read_bytes()
            with patch.object(cli.shutil, "copy2", side_effect=OSError("copy failed")):
                with self.assertRaises(OSError):
                    cli.package_plugin(dest, overwrite=True)
            self.assertEqual((dest / "plugin.json").read_bytes(), before)
            self.assertTrue((dest / "examples/brand-guard/index.html").is_file())

    def test_contrast_rejects_empty_and_invalid_pairs(self):
        contrast = load("graplica-design", "contrast")
        with tempfile.TemporaryDirectory() as tmp, redirect_stderr(io.StringIO()), redirect_stdout(io.StringIO()):
            path = Path(tmp) / "tokens.json"
            for pairs in ([], [["text"]], [["missing", "bg"]], [["text", "bg", "typo"]]):
                path.write_text(json.dumps({"color": {"text": "#fff", "bg": "#fff"}, "pairs": pairs}))
                self.assertEqual(contrast.main([str(path), "--json"]), 2)

    def test_pricing_praise_and_actual_performance_quote(self):
        reviews = load("graplica-entrepreneur", "reviews")
        themes, requests = reviews.load_themes()
        for text, expected in [("It is not slow on desktop. It is slow on mobile.", "It is slow on mobile."),
                               ("Masaüstünde hızlı. Mobilde çok yavaş.", "Mobilde çok yavaş.")]:
            sample = {"text": text, "url": "https://example.invalid", "source": "test", "date": None, "rating": 2}
            result = reviews.analyse([sample], themes, requests)
            theme = next(t for t in result["themes"] if t["id"] == "performance")
            self.assertEqual(theme["quotes"][0]["quote"], expected)
        sample["text"] = "The price is fair and customer service is excellent."
        self.assertFalse(reviews.analyse([sample], themes, requests)["themes"])

    def test_ios_keywords_in_bytes(self):
        listing = load("graplica-launch", "listing")
        for value, invalid in [("界" * 33 + "a", False), ("界" * 33 + "ab", True), ("", True)]:
            issues = listing.lint({"app_store": {"keywords": value}})
            self.assertEqual(any(i["field"] == "keywords" and i["level"] == "error" for i in issues), invalid)

    def test_parity_reports_deferred_critical_work(self):
        parity = load("graplica-diff", "parity")
        rows = parity.load(Path(ROOT) / "examples/scheduling-app/graplica/features.csv")
        next(row for row in rows if row["feature"] == "Persist a reservation")["clone"] = "skip"
        result = parity.score(rows)
        self.assertEqual(result["feature_score"], 100)
        self.assertEqual([r["feature"] for r in result["deferred_must_haves"]], ["Persist a reservation"])
