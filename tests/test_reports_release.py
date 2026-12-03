import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from _load import ROOT, load
from test_hooks_cli import guard


class Reports(unittest.TestCase):
    def test_coverage_and_private_output_through_cli_and_mcp(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "graplica").mkdir()
            config = root / "graplica/brand.json"
            config.write_text('{"avoid":["OldCo"],"outputs":["dist/sitemap.xml"]}')
            (root / "dist").mkdir()
            (root / "dist/sitemap.xml").write_text("clean")
            (root / "text").write_text("OldCo private-marker")
            (root / ".env").write_text("ignored")
            (root / "logo.png").write_bytes(b"\x00")
            cli = [sys.executable, str(Path(ROOT) / "scripts/graplica.py"), "sweep", tmp, "--config", str(config)]
            proc = subprocess.run(cli + ["--report"], text=True, capture_output=True)
            self.assertEqual(proc.returncode, 1, proc.stderr)
            report = json.loads(proc.stdout)
            self.assertEqual(report["coverage"], {"files_scanned": 2, "bytes_scanned": 25,
                             "skipped_files": {"secret": 1, "binary": 1},
                             "directories_pruned": 2, "unreadable_directories": 0})
            self.assertNotIn("private-marker", proc.stdout)
            legacy = subprocess.run(cli + ["--json"], text=True, capture_output=True)
            self.assertEqual(json.loads(legacy.stdout), report["findings"])
            context = subprocess.run(cli + ["--json", "--include-context"], text=True, capture_output=True)
            self.assertIn("private-marker", context.stdout)
            request = {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {
                "name": "graplica_sweep", "arguments": {"root": tmp, "configPath": str(config), "report": True}}}
            mcp = subprocess.check_output([sys.executable, str(Path(ROOT) / "scripts/graplica_mcp.py")],
                                          input=json.dumps(request), text=True)
            self.assertEqual(json.loads(json.loads(mcp)["result"]["content"][0]["text"]), report)
            decision = guard.evaluate({"cwd": tmp, "toolCall": {"args": {"command": "vercel --prod private-marker"}}})
            self.assertEqual(decision["decision"], "deny")
            record = (root / "graplica/audit.log").read_text()
            self.assertNotIn("private-marker", record)
            self.assertEqual(json.loads(record)["reason"], "blocking_matches")

    def test_binary_probe_preserves_text_and_newline_positions(self):
        sweep = load("graplica-brand", "sweep")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "binary.txt").write_bytes(b"x" * 4095 + b"\x00OldCo")
            (root / "page.txt").write_bytes(b"OldCo\rOldCo\r\n" + b"x" * 4096 + b"\x00OldCo")
            coverage = {}
            hits = sweep.sweep(root, avoid=["OldCo"], coverage=coverage)
            self.assertEqual([(h["file"], h["line"], h["column"]) for h in hits],
                             [("page.txt", 1, 1), ("page.txt", 2, 1), ("page.txt", 3, 4098)])
            self.assertEqual(coverage["skipped_files"], {"binary": 1})

    def test_unreadable_file_counted(self):
        sweep = load("graplica-brand", "sweep")
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "index.html").touch()
            coverage = {}
            with patch.object(sweep, "is_binary", side_effect=PermissionError):
                sweep.sweep(tmp, avoid=["OldCo"], coverage=coverage)
                with self.assertRaises(ValueError):
                    sweep.sweep(tmp, avoid=["OldCo"], outputs=["index.html"])
            self.assertEqual(coverage["skipped_files"], {"unreadable": 1})
            self.assertEqual(coverage["files_scanned"], 0)


class ReleaseArchives(unittest.TestCase):
    def test_independent_builds_and_checksums(self):
        path = Path(ROOT) / ".github/scripts/release_archives.py"
        spec = importlib.util.spec_from_file_location("release_archives", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifests = []
            for i in range(2):
                package = root / str(i)
                package.mkdir()
                files = [("plugin.json", b'{"version":"1.2.3"}'), ("demo.txt", b"hello")]
                for name, data in files[::1 if i else -1]:
                    file = package / name
                    file.write_bytes(data)
                    os.utime(file, (100000 + i, 100000 + i))
                output = root / ("build%d" % i)
                module.build(package, output)
                digest_file = (output / "SHA256SUMS").read_bytes()
                manifests.append(digest_file)
                for line in digest_file.decode().splitlines():
                    digest, name = line.split("  ")
                    self.assertEqual(hashlib.sha256((output / name).read_bytes()).hexdigest(), digest)
                with zipfile.ZipFile(output / "graplica-v1.2.3.zip") as z:
                    self.assertEqual(z.read("graplica/demo.txt"), b"hello")
                with tarfile.open(output / "graplica-v1.2.3.tar.gz") as t:
                    self.assertEqual(t.extractfile("graplica/demo.txt").read(), b"hello")
            self.assertEqual(*manifests)
