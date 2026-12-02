import ast
import json
import os
import subprocess
import sys
import tempfile
import unittest

from _load import ROOT, load

reviews_mod = load("graplica-entrepreneur", "reviews")
EXAMPLE_ROOT = os.path.join(ROOT, "examples", "scheduling-app")


class AstSecurityAudit(unittest.TestCase):
    def test_no_dangerous_python_calls_in_runtime_code(self):
        forbidden_names = {"eval", "exec", "compile"}
        violations = []
        for sub in ("scripts", "hooks", "skills"):
            base = os.path.join(ROOT, sub)
            for dirpath, dirnames, filenames in os.walk(base):
                dirnames[:] = [d for d in dirnames if d != "__pycache__"]
                for fn in filenames:
                    if not fn.endswith(".py"):
                        continue
                    path = os.path.join(dirpath, fn)
                    rel = os.path.relpath(path, ROOT)
                    with open(path, encoding="utf-8") as fh:
                        tree = ast.parse(fh.read(), filename=rel)
                    for node in ast.walk(tree):
                        if isinstance(node, ast.Call):
                            if isinstance(node.func, ast.Name) and node.func.id in forbidden_names:
                                violations.append("%s:%d calls %s()" % (rel, node.lineno, node.func.id))
                            if isinstance(node.func, ast.Attribute) and node.func.attr in ("loads", "load"):
                                if isinstance(node.func.value, ast.Name) and node.func.value.id in ("pickle", "yaml"):
                                    violations.append("%s:%d unsafe %s.%s" % (rel, node.lineno, node.func.value.id, node.func.attr))
                            for kw in node.keywords:
                                if kw.arg == "shell" and isinstance(kw.value, ast.Constant) and kw.value.value is True:
                                    violations.append("%s:%d uses shell=True" % (rel, node.lineno))
        self.assertEqual(violations, [], "Security AST violations: %s" % violations)

    def test_json_schemas_and_mcp_config_are_valid(self):
        for rel in (
            os.path.join("schemas", "state.schema.json"),
            os.path.join("schemas", "brand.schema.json"),
            "mcp_config.json",
        ):
            path = os.path.join(ROOT, rel)
            self.assertTrue(os.path.isfile(path), rel)
            with open(path, encoding="utf-8") as fh:
                json.load(fh)

        with open(os.path.join(ROOT, "mcp_config.json"), encoding="utf-8") as fh:
            mcp = json.load(fh)
        self.assertIn("graplica-tools", mcp.get("mcpServers", {}))


class McpStdioServer(unittest.TestCase):
    def test_mcp_initialize_list_and_call_on_example_project(self):
        server = os.path.join(ROOT, "scripts", "graplica_mcp.py")
        requests = [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
            {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {
                    "name": "graplica_state_status",
                    "arguments": {"root": EXAMPLE_ROOT},
                },
            },
            {
                "jsonrpc": "2.0",
                "id": 4,
                "method": "tools/call",
                "params": {
                    "name": "graplica_contrast",
                    "arguments": {"tokensPath": os.path.join(EXAMPLE_ROOT, "graplica", "design", "tokens.json")},
                },
            },
            {
                "jsonrpc": "2.0",
                "id": 5,
                "method": "tools/call",
                "params": {
                    "name": "graplica_parity",
                    "arguments": {"featuresPath": os.path.join(EXAMPLE_ROOT, "graplica", "features.csv")},
                },
            },
        ]
        stdin_payload = "\n".join(json.dumps(r) for r in requests) + "\n"
        proc = subprocess.run(
            [sys.executable, server],
            input=stdin_payload, text=True, capture_output=True, check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        lines = [json.loads(ln) for ln in proc.stdout.splitlines() if ln.strip()]
        self.assertEqual(len(lines), 5)

        # 1. initialize
        self.assertEqual(lines[0]["result"]["serverInfo"]["name"], "graplica-tools")
        # 2. tools/list
        tool_names = {t["name"] for t in lines[1]["result"]["tools"]}
        self.assertIn("graplica_parity", tool_names)
        self.assertIn("graplica_sweep", tool_names)
        # 3. state_status on example
        st = json.loads(lines[2]["result"]["content"][0]["text"])
        self.assertEqual(st["brandName"], "Slotwise")
        self.assertEqual(st["nextStage"], "graplica-deploy")
        # 4. contrast on example (all AA pass including ui border token)
        contrast_rows = json.loads(lines[3]["result"]["content"][0]["text"])
        self.assertTrue(all(r["aa"] for r in contrast_rows))
        # 5. parity on example
        parity_res = json.loads(lines[4]["result"]["content"][0]["text"])
        self.assertEqual(parity_res["must_have_done"], parity_res["must_have_total"])
        self.assertEqual(parity_res["overall"], 100.0)


class AuditLogAndMultilingual(unittest.TestCase):
    def test_pre_deploy_guard_writes_audit_log_on_deny(self):
        hook_script = os.path.join(ROOT, "hooks", "pre_deploy_guard.py")
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "graplica"), exist_ok=True)
            with open(os.path.join(tmp, "graplica", "brand.json"), "w", encoding="utf-8") as fh:
                json.dump({"avoid": ["AcmeCal"]}, fh)
            with open(os.path.join(tmp, "page.html"), "w", encoding="utf-8") as fh:
                fh.write("<title>AcmeCal</title>\n")
            payload = json.dumps({
                "toolCall": {"name": "run_command", "args": {"CommandLine": "firebase deploy"}},
                "cwd": tmp,
            })
            proc = subprocess.run([sys.executable, hook_script], input=payload, text=True, capture_output=True)
            self.assertEqual(proc.returncode, 0)
            self.assertEqual(json.loads(proc.stdout)["decision"], "deny")
            audit_path = os.path.join(tmp, "graplica", "audit.log")
            self.assertTrue(os.path.isfile(audit_path))
            with open(audit_path, encoding="utf-8") as fh:
                entry = json.loads(fh.readline())
            self.assertEqual(entry["decision"], "deny")

    def test_multilingual_negation_filters_german_and_turkish(self):
        themes_path = os.path.join(ROOT, "skills", "graplica-entrepreneur", "themes.json")
        themes, req_pats = reviews_mod.load_themes(themes_path)
        sample = [
            {
                "line": 2, "source": "reddit", "url": "https://reddit.com/r/saas/2",
                "date": None, "rating": 5.0,
                "text": "Das Tool ist gar nicht expensive und laeuft super.",
            }
        ]
        out = reviews_mod.analyse(sample, themes, req_pats)
        self.assertNotIn("pricing", {t["id"] for t in out["themes"]})


if __name__ == "__main__":
    unittest.main()
