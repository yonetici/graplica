"""Exercise an extracted release against a disposable, separate consumer workspace."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def verify(bundle):
    example = bundle / "examples" / "brand-guard"
    scheduling = bundle / "examples" / "scheduling-app"
    cli_path = bundle / "scripts" / "graplica.py"
    subprocess.run([sys.executable, cli_path, "state", "verify", "--root", scheduling], check=True)
    subprocess.run([sys.executable, cli_path, "evidence", "--root", scheduling], check=True)
    subprocess.run([sys.executable, cli_path, "parity", scheduling / "graplica/features.csv",
                    "--qa", scheduling / "graplica/qa.json", "--build", "scheduling-booking-2"],
                   check=True, stdout=subprocess.PIPE)
    live = subprocess.check_output([sys.executable, scheduling / "booking_acceptance.py"], text=True)
    if live.strip() != (scheduling / "graplica/qa/booking-http.txt").read_text().strip():
        raise AssertionError("Packaged HTTP acceptance result differs from recorded evidence")
    server = json.loads((bundle / "mcp_config.json").read_text())["mcpServers"]["graplica-tools"]
    server_args = [arg.replace("${PLUGIN_ROOT}", str(bundle)) for arg in server["args"]]
    with tempfile.TemporaryDirectory() as temp:
        # Assemble the static deliverable, then apply the same brand policy as the hook.
        built = Path(temp) / "public"
        built.mkdir()
        for filename in ("confirm.html", "confirm.js"):
            shutil.copy2(scheduling / filename, built / filename)
        settings = json.loads((scheduling / "graplica/brand.json").read_text())
        settings["outputs"] = ["confirm.html"]
        settings_path = Path(temp) / "brand.json"
        settings_path.write_text(json.dumps(settings))
        subprocess.run([sys.executable, cli_path, "sweep", built, "--config", settings_path], check=True)
        ws = Path(temp) / "consumer"
        shutil.copytree(example, ws)
        config = str(ws / "graplica" / "brand.json")
        request = {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {
            "name": "graplica_sweep", "arguments": {"root": str(ws), "configPath": config}}}
        payload = {"cwd": str(ws), "toolCall": {"args": {"command": "vercel --prod"}}}
        for code, decision in [(1, "deny"), (0, "allow")]:
            cli = subprocess.run([sys.executable, bundle / "scripts/graplica.py", "sweep", ".",
                                  "--config", config, "--json"], cwd=ws, capture_output=True, text=True)
            assert cli.returncode == code, cli.stderr
            hits = json.loads(cli.stdout)
            assert sum(h.get("status") == "approved" for h in hits) == 2, hits
            mcp = subprocess.check_output([server["command"], *server_args], cwd=ws,
                                          input=json.dumps(request) + "\n", text=True)
            result = json.loads(mcp)["result"]
            assert not result["isError"] and json.loads(result["content"][0]["text"]) == hits, result
            hook = subprocess.check_output([sys.executable, "hooks/pre_deploy_guard.py"], cwd=bundle,
                                           input=json.dumps(payload), text=True)
            assert json.loads(hook)["decision"] == decision, hook
            if decision == "deny":
                page = ws / "index.html"
                page.write_text(page.read_text().replace('content="AcmeCal"', 'content="Slotwise"'))
    print("Packaged CLI, MCP and deploy hook passed the migration-page demo.")


if __name__ == "__main__":
    verify(Path(sys.argv[1]).resolve())
