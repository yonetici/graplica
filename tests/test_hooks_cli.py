import importlib.util
import io
import json
import os
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib
from contextlib import redirect_stdout, redirect_stderr

from _load import ROOT, load


def load_by_rel(rel_path, mod_name):
    path = os.path.join(ROOT, rel_path)
    spec = importlib.util.spec_from_file_location(mod_name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


cli = load_by_rel(os.path.join("scripts", "graplica.py"), "graplica_cli")
guard = load_by_rel(os.path.join("hooks", "pre_deploy_guard.py"), "graplica_guard")
eval_mod = load_by_rel(os.path.join("scripts", "eval_triggers.py"), "graplica_eval")
sweep_mod = load("graplica-brand", "sweep")
imgdiff_mod = load("graplica-diff", "imgdiff")
reviews_mod = load("graplica-entrepreneur", "reviews")


class UnifiedCli(unittest.TestCase):
    def test_help_and_unknown_command(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(cli.main(["--help"]), 0)
        self.assertIn("state", buf.getvalue())
        self.assertIn("package", buf.getvalue())
        self.assertIn("sweep", buf.getvalue())

        err = io.StringIO()
        with redirect_stderr(err):
            self.assertEqual(cli.main(["nonexistent"]), 2)
        self.assertIn("unknown command", err.getvalue())

    def test_dispatches_contrast_from_any_cwd(self):
        tokens = os.path.join(ROOT, "skills", "graplica-design", "tokens.json")
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = cli.main(["contrast", tokens, "--json"])
        self.assertEqual(rc, 0)
        data = json.loads(buf.getvalue())
        self.assertGreater(len(data), 0)
        self.assertTrue(all(row["aa"] for row in data))

    def test_state_artifact_gate_and_fast_track_lifecycle(self):
        with tempfile.TemporaryDirectory() as tmp:
            with redirect_stdout(io.StringIO()):
                rc = cli.main(["state", "init", "--app", "AcmeCal", "--mode", "fast-track", "--root", tmp])
            self.assertEqual(rc, 0)
            gi = os.path.join(tmp, "graplica", ".gitignore")
            self.assertTrue(os.path.isfile(gi))
            with open(gi, encoding="utf-8") as fh:
                gi_txt = fh.read()
            self.assertIn("screens/", gi_txt)
            self.assertIn("diffs/", gi_txt)

            # Artifact gate blocks marking done when required outputs are missing
            err = io.StringIO()
            with redirect_stderr(err):
                rc = cli.main(["state", "set", "graplica-recon", "done", "--root", tmp])
            self.assertEqual(rc, 2)
            self.assertIn("missing required artifact", err.getvalue())

            # Empty / placeholder files are also blocked by the smart artifact gate
            with open(os.path.join(tmp, "graplica", "recon.md"), "w", encoding="utf-8") as fh:
                fh.write("# Recon map: {{app}}\nLots of template text here.\n")
            with open(os.path.join(tmp, "graplica", "features.csv"), "w", encoding="utf-8") as fh:
                fh.write("feature,area,priority,original,clone,notes\n")
            err2 = io.StringIO()
            with redirect_stderr(err2):
                rc = cli.main(["state", "set", "graplica-recon", "done", "--root", tmp])
            self.assertEqual(rc, 2)
            self.assertIn("unfilled template placeholders", err2.getvalue())

            # Create valid required artifacts and retry
            with open(os.path.join(tmp, "graplica", "recon.md"), "w", encoding="utf-8") as fh:
                fh.write("# Recon map: AcmeCal\nCore loop: share booking link and confirm slot.\n")
            with open(os.path.join(tmp, "graplica", "features.csv"), "w", encoding="utf-8") as fh:
                fh.write("feature,area,priority,original,clone,notes\nBook slot,booking,must,yes,no,\n")

            with redirect_stdout(io.StringIO()):
                rc = cli.main(["state", "set", "graplica-recon", "done", "--root", tmp])
            self.assertEqual(rc, 0)

            buf = io.StringIO()
            with redirect_stdout(buf):
                cli.main(["state", "status", "--root", tmp, "--json"])
            st = json.loads(buf.getvalue())
            self.assertEqual(st["mode"], "fast-track")
            self.assertEqual(len(st["stages"]), 5)
            self.assertEqual(st["nextStage"], "graplica-entrepreneur")

            # Explicit --force bypasses the gate
            with redirect_stdout(io.StringIO()):
                rc = cli.main(["state", "set", "graplica-entrepreneur", "done", "--root", tmp, "--force"])
            self.assertEqual(rc, 0)

    def test_package_exports_clean_plugin_without_dev_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = os.path.join(tmp, "graplica-dist")
            with redirect_stdout(io.StringIO()):
                rc = cli.main(["package", "--out", out_dir])
            self.assertEqual(rc, 0)
            # Refuses to overwrite existing destination without --overwrite
            with redirect_stderr(io.StringIO()):
                rc_dup = cli.main(["package", "--out", out_dir])
            self.assertEqual(rc_dup, 2)

            # Refuses dangerous protected paths (home / CWD)
            with redirect_stderr(io.StringIO()):
                rc_home = cli.main(["package", "--out", "~", "--overwrite"])
            self.assertEqual(rc_home, 2)

            # Succeeds with explicit --overwrite
            with redirect_stdout(io.StringIO()):
                rc_ow = cli.main(["package", "--out", out_dir, "--overwrite"])
            self.assertEqual(rc_ow, 0)

            self.assertTrue(os.path.isfile(os.path.join(out_dir, "plugin.json")))
            self.assertTrue(os.path.isfile(os.path.join(out_dir, "hooks.json")))
            self.assertTrue(os.path.isfile(os.path.join(out_dir, "assets", "logo.svg")))
            self.assertTrue(os.path.isdir(os.path.join(out_dir, "skills", "graplica-recon")))
            self.assertFalse(os.path.exists(os.path.join(out_dir, "tests")))
            self.assertFalse(os.path.exists(os.path.join(out_dir, "evals")))
            self.assertFalse(os.path.exists(os.path.join(out_dir, ".agents")))


class SecurityAndPreDeployHook(unittest.TestCase):
    def test_allows_non_deploy_commands(self):
        res = guard.evaluate({
            "toolCall": {"name": "run_command", "args": {"CommandLine": "npm test"}},
            "cwd": ROOT,
        })
        self.assertEqual(res["decision"], "allow")

    def test_allows_deploy_when_no_graplica_brand_config(self):
        with tempfile.TemporaryDirectory() as tmp:
            res = guard.evaluate({
                "toolCall": {"name": "run_command", "args": {"CommandLine": "firebase deploy"}},
                "cwd": tmp,
            })
            self.assertEqual(res["decision"], "allow")

    def test_denies_deploy_variants_including_flags_when_leftovers_exist(self):
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "graplica"), exist_ok=True)
            with open(os.path.join(tmp, "graplica", "brand.json"), "w", encoding="utf-8") as fh:
                json.dump({"avoid": ["Calendly"], "domains": ["calendly.com"], "colors": ["#006bff"]}, fh)
            with open(os.path.join(tmp, "index.html"), "w", encoding="utf-8") as fh:
                fh.write("<title>Calendly Clone</title>\n")

            for cmd in (
                "firebase deploy",
                "firebase --project prod deploy --only hosting",
                "gcloud --project my-gcp run deploy web",
                "vercel --prod",
                "vercel deploy --target=production",
                "npm run deploy",
                "yarn deploy",
                "gh workflow run deploy.yml",
                "docker push gcr.io/myproj/app:latest",
                "kubectl apply -f k8s/prod.yaml",
            ):
                res = guard.evaluate({
                    "toolCall": {"name": "run_command", "args": {"CommandLine": cmd}},
                    "cwd": tmp,
                })
                self.assertEqual(res["decision"], "deny", cmd)
                self.assertIn("leftover", res["reason"].lower())

    def test_allows_deploy_when_sweep_is_clean(self):
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "graplica"), exist_ok=True)
            with open(os.path.join(tmp, "graplica", "brand.json"), "w", encoding="utf-8") as fh:
                json.dump({"avoid": ["Calendly"], "domains": ["calendly.com"], "colors": ["#006bff"]}, fh)
            with open(os.path.join(tmp, "index.html"), "w", encoding="utf-8") as fh:
                fh.write("<title>Slotwise</title>\n")

            res = guard.evaluate({
                "toolCall": {"name": "run_command", "args": {"CommandLine": "firebase deploy"}},
                "cwd": tmp,
            })
            self.assertEqual(res["decision"], "allow")

    def test_sweep_skips_secret_files_to_prevent_leakage(self):
        with tempfile.TemporaryDirectory() as tmp:
            for secret_name in (".env", ".env.local", "service-account.json", "private.pem"):
                with open(os.path.join(tmp, secret_name), "w", encoding="utf-8") as fh:
                    fh.write("API_KEY=calendly_secret_12345\n")
            with open(os.path.join(tmp, ".env.example"), "w", encoding="utf-8") as fh:
                fh.write("APP_NAME=calendly\n")

            hits = sweep_mod.sweep(tmp, avoid=["Calendly"])
            files = {h["file"] for h in hits}
            self.assertIn(".env.example", files)
            for secret_name in (".env", ".env.local", "service-account.json", "private.pem"):
                self.assertNotIn(secret_name, files)

    def test_imgdiff_rejects_oversized_png_dimensions(self):
        def chunk(ctype, payload):
            crc = zlib.crc32(ctype + payload) & 0xFFFFFFFF
            return struct.pack(">I", len(payload)) + ctype + payload + struct.pack(">I", crc)

        with tempfile.TemporaryDirectory() as tmp:
            bad_png = os.path.join(tmp, "bomb.png")
            ihdr = struct.pack(">IIBBBBB", 30000, 30000, 8, 2, 0, 0, 0)
            data = imgdiff_mod.SIG + chunk(b"IHDR", ihdr) + chunk(b"IEND", b"")
            with open(bad_png, "wb") as fh:
                fh.write(data)
            with self.assertRaises(imgdiff_mod.PngError):
                imgdiff_mod.read_png(bad_png)

    def test_reviews_negation_window_prevents_false_complaint(self):
        themes_path = os.path.join(ROOT, "skills", "graplica-entrepreneur", "themes.json")
        themes, req_pats = reviews_mod.load_themes(themes_path)
        sample = [
            {
                "line": 2, "source": "reddit", "url": "https://reddit.com/r/saas/1",
                "date": None, "rating": 5.0,
                "text": "Honestly the plan is not expensive at all, great value for small teams.",
            }
        ]
        out = reviews_mod.analyse(sample, themes, req_pats)
        theme_ids = {t["id"] for t in out["themes"]}
        self.assertNotIn("pricing", theme_ids)

    def test_executable_trigger_routing_eval_achieves_100_percent(self):
        report = eval_mod.run_eval()
        self.assertEqual(report["failed"], 0, "Failed eval cases: %s" % [r for r in report["results"] if not r["passed"]])
        self.assertEqual(report["accuracy"], 100.0)

    def test_sweep_enforces_timeout_budget(self):
        with self.assertRaises(sweep_mod.SweepTimeout):
            sweep_mod.sweep(ROOT, avoid=["Calendly"], max_seconds=-1.0)

    def test_pre_deploy_guard_subprocess_stdin_stdout_contract(self):
        hook_script = os.path.join(ROOT, "hooks", "pre_deploy_guard.py")
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "graplica"), exist_ok=True)
            with open(os.path.join(tmp, "graplica", "brand.json"), "w", encoding="utf-8") as fh:
                json.dump({"avoid": ["Calendly"]}, fh)
            with open(os.path.join(tmp, "app.html"), "w", encoding="utf-8") as fh:
                fh.write("<h1>Calendly</h1>\n")

            payload = json.dumps({
                "toolCall": {"name": "run_command", "args": {"CommandLine": "firebase deploy"}},
                "cwd": tmp,
            })
            proc = subprocess.run(
                [sys.executable, hook_script],
                input=payload, text=True, capture_output=True, check=False,
            )
            self.assertEqual(proc.returncode, 0)
            out = json.loads(proc.stdout)
            self.assertEqual(out["decision"], "deny")

            # Malformed JSON must fail-safe to ask
            proc_bad = subprocess.run(
                [sys.executable, hook_script],
                input="{not-valid-json", text=True, capture_output=True, check=False,
            )
            self.assertEqual(proc_bad.returncode, 0)
            self.assertEqual(json.loads(proc_bad.stdout)["decision"], "ask")


if __name__ == "__main__":
    unittest.main()
