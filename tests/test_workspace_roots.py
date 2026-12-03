import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from _load import ROOT


class WorkspaceRoots(unittest.TestCase):
    def call(self, setting, calls):
        requests = [{"jsonrpc": "2.0", "id": i, "method": "tools/call",
                     "params": {"name": name, "arguments": args}} for i, (name, args) in enumerate(calls)]
        proc = subprocess.run([sys.executable, str(Path(ROOT) / "scripts/graplica_mcp.py")],
                              text=True, capture_output=True, check=True,
                              input="".join(json.dumps(req) + "\n" for req in requests),
                              env=dict(os.environ, GRAPLICA_WORKSPACE_ROOTS=setting))
        return [json.loads(line)["result"] for line in proc.stdout.splitlines()]

    def test_all_tool_paths_and_recovery(self):
        demo = Path(ROOT) / "examples/scheduling-app"
        with tempfile.TemporaryDirectory() as other:
            outside = str(Path(other) / "outside.json")
            calls = [
                ("graplica_listing", {"listingPath": outside}),
                ("graplica_contrast", {"tokensPath": outside}),
                ("graplica_parity", {"featuresPath": str(demo / "graplica/features.csv"), "qaPath": outside}),
                ("graplica_sweep", {"root":str(demo), "configPath":outside}),
                ("graplica_state_status", {"root":other}),
                ("graplica_state_status", {"root":str(demo)})]
            results = self.call(json.dumps([str(demo)]), calls)
            self.assertTrue(all(r["isError"] for r in results[:-1]))
            self.assertNotIn(other, json.dumps(results[:-1]))
            self.assertFalse(results[-1]["isError"])

    def test_invalid_setting(self):
        for setting in ("", "[]", '["relative"]'):
            result, = self.call(setting, [("graplica_state_status", {"root": ROOT})])
            self.assertTrue(result["isError"])
            self.assertIn("configuration", result["content"][0]["text"])

    def test_nested_state_symlink(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "graplica").mkdir()
            try:
                (root / "graplica/state.json").symlink_to(Path(ROOT) / "examples/scheduling-app/graplica/state.json")
            except OSError:
                self.skipTest("symlink creation unavailable")
            result, = self.call(json.dumps([str(root)]), [("graplica_state_status", {"root":temp})])
            self.assertTrue(result["isError"])
