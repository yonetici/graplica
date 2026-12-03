#!/usr/bin/env python3
"""Antigravity PreToolUse hook: deterministically blocks production deploys
when graplica/brand.json exists and sweep.py finds leftover target-app
identifiers, domains, or brand colours in the workspace.

Input (stdin): Antigravity PreToolUse JSON payload.
Output (stdout): {"decision": "allow" | "ask" | "deny", "reason": "..."}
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


def _write_audit(cwd, decision, reason):
    if not cwd or decision == "allow":
        return
    log_dir = os.path.join(cwd, "graplica")
    if not os.path.isdir(log_dir):
        return
    entry = {
        "timestamp": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "decision": decision,
        "event": "pre_deploy",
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

    sweep_mod = load_sweep()
    try:
        with open(brand_cfg, encoding="utf-8") as fh:
            cfg = json.load(fh)
        sweep_mod.validate_config(cfg, require_targets=True)
    except (OSError, ValueError) as exc:
        reason = "Graplica pre-deploy guard: invalid graplica/brand.json (%s)." % exc
        _write_audit(cwd, "deny", "invalid_brand_config")
        return {"decision": "deny", "reason": reason}

    avoid = cfg.get("avoid", [])
    domains = cfg.get("domains", [])
    colors = cfg.get("colors", [])

    count = 0
    sample = []

    def count_blocking(finding):
        nonlocal count
        if finding["status"] == "blocking":
            count += 1
            if len(sample) < 3:
                sample.append("%s (%s)" % (finding["file"], finding["kind"]))

    try:
        sweep_mod.sweep(cwd, avoid=avoid, domains=domains, colors=colors, max_seconds=15.0,
                        outputs=cfg.get("outputs", []), allowlist=cfg.get("allowlist", []),
                        on_finding=count_blocking)
    except ValueError as exc:
        reason = "Graplica pre-deploy guard: %s" % exc
        _write_audit(cwd, "deny", "scan_error")
        return {"decision": "deny", "reason": reason}
    except sweep_mod.SweepTimeout:
        reason = (
            "Graplica pre-deploy guard timed out scanning a large repository (15s budget). "
            "Run graplica sweep manually before confirming deploy."
        )
        _write_audit(cwd, "ask", "scan_timeout")
        return {"decision": "ask", "reason": reason}
    if count:
        reason = (
            "Graplica pre-deploy guard blocked deploy: %d leftover reference(s) "
            "to the target product found (%s). Run graplica sweep and resolve the blocking matches."
            % (count, ", ".join(sample))
        )
        _write_audit(cwd, "deny", "blocking_matches")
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
