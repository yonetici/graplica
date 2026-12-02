#!/usr/bin/env python3
"""Antigravity PreToolUse hook: deterministically blocks production deploys
when graplica/brand.json exists and sweep.py finds leftover target-app
identifiers, domains, or brand colours in the workspace.

Input (stdin): Antigravity PreToolUse JSON payload.
Output (stdout): {"decision": "allow" | "deny", "reason": "..."}
"""

import datetime
import importlib.util
import json
import os
import re
import sys

PLUGIN_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SWEEP_PATH = os.path.join(PLUGIN_ROOT, "skills", "graplica-brand", "sweep.py")

MAX_STDIN_BYTES = 1_048_576

DEPLOY_PATTERNS = [
    re.compile(r"\bvercel\b.*(?:--prod\b|--target\s*=?\s*production\b)", re.I),
    re.compile(r"\bfirebase(?:-tools)?\b.*\bdeploy\b", re.I),
    re.compile(r"\bgcloud\b.*\brun\b.*\bdeploy\b", re.I),
    re.compile(r"\bnetlify\b.*\bdeploy\b.*--prod\b", re.I),
    re.compile(r"\bfly(?:ctl)?\b.*\bdeploy\b", re.I),
    re.compile(r"\beas\b.*\bsubmit\b", re.I),
    re.compile(r"\bwrangler\b.*\bdeploy\b", re.I),
    re.compile(r"\b(?:npm|pnpm|yarn|bun)\b.*\brun\s+deploy\b", re.I),
    re.compile(r"\byarn\s+deploy\b", re.I),
    re.compile(r"\bgh\s+workflow\s+run\b.*deploy", re.I),
    re.compile(r"(?:^|[;&|\s])(?:\./|sh\s+|bash\s+|pwsh\s+|powershell\s+).*deploy\.(?:sh|ps1|bat|cmd)\b", re.I),
    re.compile(r"\bdocker\s+push\b", re.I),
    re.compile(r"\bkubectl\s+apply\b", re.I),
]


def is_deploy_command(cmd):
    if not cmd:
        return False
    return any(rx.search(cmd) for rx in DEPLOY_PATTERNS)


def load_sweep():
    spec = importlib.util.spec_from_file_location("graplica_hook_sweep", SWEEP_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _write_audit(cwd, cmd, decision, reason):
    if not cwd or decision == "allow":
        return
    log_dir = os.path.join(cwd, "graplica")
    if not os.path.isdir(log_dir):
        return
    entry = {
        "timestamp": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "decision": decision,
        "command": (cmd or "")[:120],
        "reason": reason,
    }
    try:
        with open(os.path.join(log_dir, "audit.log"), "a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry) + "\n")
    except OSError:
        pass


def evaluate(payload):
    tool_call = payload.get("toolCall") or {}
    args = tool_call.get("args") or {}
    cmd = args.get("CommandLine") or args.get("command") or ""
    if not is_deploy_command(cmd):
        return {"decision": "allow"}

    cwd = payload.get("cwd") or ""
    if not cwd:
        workspaces = payload.get("workspacePaths") or []
        cwd = workspaces[0] if workspaces else ""
    if not cwd or not os.path.isdir(cwd):
        return {"decision": "allow"}

    brand_cfg = os.path.join(cwd, "graplica", "brand.json")
    if not os.path.isfile(brand_cfg):
        return {"decision": "allow"}

    try:
        with open(brand_cfg, encoding="utf-8") as fh:
            cfg = json.load(fh)
    except (OSError, ValueError) as exc:
        return {
            "decision": "deny",
            "reason": "Graplica pre-deploy guard: invalid graplica/brand.json (%s). Fix it before deploying." % exc,
        }

    avoid = cfg.get("avoid", [])
    domains = cfg.get("domains", [])
    colors = cfg.get("colors", [])
    if not (avoid or domains or colors):
        return {"decision": "allow"}

    sweep_mod = load_sweep()
    try:
        hits = sweep_mod.sweep(cwd, avoid=avoid, domains=domains, colors=colors, max_seconds=15.0)
    except sweep_mod.SweepTimeout:
        reason = (
            "Graplica pre-deploy guard timed out scanning a large repository (15s budget). "
            "Run graplica sweep manually before confirming deploy."
        )
        _write_audit(cwd, cmd, "ask", reason)
        return {"decision": "ask", "reason": reason}
    if hits:
        sample = ", ".join("%s (%s)" % (h["file"], h["kind"]) for h in hits[:3])
        reason = (
            "Graplica pre-deploy guard blocked deploy: %d leftover reference(s) "
            "to the target product found (%s). Run graplica sweep and clean all hits first."
            % (len(hits), sample)
        )
        _write_audit(cwd, cmd, "deny", reason)
        return {"decision": "deny", "reason": reason}
    return {"decision": "allow"}


def main():
    raw = sys.stdin.read(MAX_STDIN_BYTES + 1)
    if len(raw) > MAX_STDIN_BYTES:
        print(json.dumps({
            "decision": "deny",
            "reason": "Graplica pre-deploy guard: hook payload exceeded 1 MB safety limit.",
        }))
        return 0
    raw = raw.strip()
    if not raw:
        print(json.dumps({"decision": "allow"}))
        return 0
    try:
        payload = json.loads(raw)
    except ValueError:
        print(json.dumps({
            "decision": "ask",
            "reason": "Graplica pre-deploy guard: could not parse hook JSON payload; confirm manually.",
        }))
        return 0
    result = evaluate(payload)
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
