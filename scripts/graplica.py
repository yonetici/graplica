#!/usr/bin/env python3
"""Unified CWD-safe CLI, state manager, and plugin packager for Graplica.

Runs any bundled Graplica tool from any workspace directory without relative
path issues, enforces artifact existence gates on graplica/state.json stage
transitions, and exports clean distributable Antigravity plugin bundles.

Usage:
    python scripts/graplica.py contrast graplica/design/tokens.json
    python scripts/graplica.py parity graplica/features.csv
    python scripts/graplica.py imgdiff a.png b.png --out diff.png
    python scripts/graplica.py reviews graplica/reviews.csv --out graplica/feedback.md
    python scripts/graplica.py sweep . --config graplica/brand.json
    python scripts/graplica.py listing graplica/launch/listing.json
    python scripts/graplica.py state init --app "Target App" --mode full
    python scripts/graplica.py state status
    python scripts/graplica.py state set graplica-recon done
    python scripts/graplica.py package --out ~/.gemini/config/plugins/graplica
"""

import argparse
import datetime
import importlib.util
import json
import os
import shutil
import sys

PLUGIN_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS_DIR = os.path.join(PLUGIN_ROOT, "skills")

TOOLS = {
    "contrast": ("graplica-design", "contrast"),
    "imgdiff": ("graplica-diff", "imgdiff"),
    "parity": ("graplica-diff", "parity"),
    "reviews": ("graplica-entrepreneur", "reviews"),
    "sweep": ("graplica-brand", "sweep"),
    "listing": ("graplica-launch", "listing"),
}

FULL_STAGES = [
    "graplica-recon",
    "graplica-architect",
    "graplica-design",
    "graplica-build",
    "graplica-backend",
    "graplica-test",
    "graplica-diff",
    "graplica-entrepreneur",
    "graplica-brand",
    "graplica-launch",
    "graplica-deploy",
]

FAST_TRACK_STAGES = [
    "graplica-recon",
    "graplica-entrepreneur",
    "graplica-build",
    "graplica-brand",
    "graplica-deploy",
]

STAGE_ARTIFACTS = {
    "graplica-recon": ["graplica/recon.md", "graplica/features.csv"],
    "graplica-architect": ["graplica/architecture.md"],
    "graplica-design": ["graplica/design/tokens.json"],
    "graplica-build": ["graplica/build-log.md"],
    "graplica-backend": ["graplica/backend.md"],
    "graplica-test": ["graplica/test-plan.md", "graplica/bugs.md"],
    "graplica-diff": ["graplica/parity.md"],
    "graplica-entrepreneur": ["graplica/reviews.csv", "graplica/fixes.md"],
    "graplica-brand": ["graplica/brand.md", "graplica/brand.json"],
    "graplica-launch": ["graplica/launch/landing.md"],
    "graplica-deploy": ["graplica/deploy.md"],
}

PACKAGE_ITEMS = [
    "plugin.json",
    "hooks.json",
    "mcp_config.json",
    "README.md",
    "LICENSE",
    "assets",
    "rules",
    "agents",
    "hooks",
    "schemas",
    "scripts",
    "skills",
]

VALID_STATUSES = {"pending", "in_progress", "done", "skipped"}


def load_tool(name):
    folder, mod_name = TOOLS[name]
    path = os.path.join(SKILLS_DIR, folder, mod_name + ".py")
    spec = importlib.util.spec_from_file_location("graplica_tool_" + mod_name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def state_path(root="."):
    return os.path.join(os.path.abspath(root), "graplica", "state.json")


def missing_artifacts(root, stage):
    abs_root = os.path.abspath(root)
    req = STAGE_ARTIFACTS.get(stage, [])
    problems = []
    for rel in req:
        path = os.path.join(abs_root, rel)
        if not os.path.isfile(path):
            problems.append("%s (missing)" % rel)
            continue
        try:
            with open(path, encoding="utf-8") as fh:
                content = fh.read()
        except OSError:
            problems.append("%s (unreadable)" % rel)
            continue
        if len(content.strip()) < 20:
            problems.append("%s (too short / empty)" % rel)
            continue
        if "{{" in content and "}}" in content:
            problems.append("%s (contains unfilled template placeholders)" % rel)
            continue
        if rel.endswith(".json"):
            try:
                json.loads(content)
            except ValueError:
                problems.append("%s (invalid JSON)" % rel)
        elif rel.endswith(".csv"):
            lines = [ln for ln in content.splitlines() if ln.strip()]
            if len(lines) < 2:
                problems.append("%s (CSV has no data rows)" % rel)
    return problems


def init_state(root, target_app, mode="full", brand_name=""):
    stages = FAST_TRACK_STAGES if mode == "fast-track" else FULL_STAGES
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    data = {
        "schemaVersion": 1,
        "targetApp": target_app,
        "brandName": brand_name,
        "mode": mode,
        "updatedAt": now,
        "stages": {s: "pending" for s in stages},
    }
    path = state_path(root)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2)
        fh.write("\n")
    gitignore_path = os.path.join(os.path.dirname(path), ".gitignore")
    if not os.path.exists(gitignore_path):
        with open(gitignore_path, "w", encoding="utf-8") as fh:
            fh.write("# Reference screenshots and diff images must never be committed\n")
            fh.write("screens/\n")
            fh.write("diffs/\n")
    return data, path


def read_state(root="."):
    path = state_path(root)
    with open(path, encoding="utf-8") as fh:
        return json.load(fh), path


def set_stage(root, stage, status, force=False):
    if status not in VALID_STATUSES:
        raise ValueError("Invalid status '%s'. Expected one of: %s"
                         % (status, ", ".join(sorted(VALID_STATUSES))))
    data, path = read_state(root)
    if stage not in data.get("stages", {}):
        raise ValueError("Unknown stage '%s' for mode '%s'" % (stage, data.get("mode")))
    if status == "done" and not force:
        missing = missing_artifacts(root, stage)
        if missing:
            raise ValueError(
                "Cannot mark '%s' done; missing required artifact(s): %s "
                "(create them first or pass --force)" % (stage, ", ".join(missing))
            )
    data["stages"][stage] = status
    data["updatedAt"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2)
        fh.write("\n")
    return data


def next_stage(data):
    for stage, status in data.get("stages", {}).items():
        if status in ("in_progress", "pending"):
            return stage
    return None


def _is_unsafe_delete_target(dest_abs):
    norm = os.path.normcase(os.path.normpath(dest_abs))
    parent = os.path.dirname(norm)
    if norm == parent:
        return "filesystem root"
    home = os.path.normcase(os.path.normpath(os.path.expanduser("~")))
    cwd = os.path.normcase(os.path.normpath(os.getcwd()))
    proot = os.path.normcase(os.path.normpath(PLUGIN_ROOT))
    if norm in (home, cwd, proot):
        return "protected directory (%s)" % dest_abs
    if os.path.isdir(os.path.join(dest_abs, ".git")):
        return "git repository root (%s)" % dest_abs
    return None


def package_plugin(dest, overwrite=False):
    dest_abs = os.path.abspath(os.path.expanduser(dest))
    unsafe = _is_unsafe_delete_target(dest_abs)
    if unsafe:
        raise ValueError("Refusing to package into %s" % unsafe)
    if os.path.exists(dest_abs):
        if not overwrite:
            raise ValueError(
                "Destination already exists: %s (pass --overwrite to replace)" % dest_abs
            )
        shutil.rmtree(dest_abs)
    os.makedirs(dest_abs, exist_ok=True)
    ignore = shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store", "*.tmp")
    copied = []
    for item in PACKAGE_ITEMS:
        src = os.path.join(PLUGIN_ROOT, item)
        dst = os.path.join(dest_abs, item)
        if os.path.isdir(src):
            shutil.copytree(src, dst, ignore=ignore)
            copied.append(item + "/")
        elif os.path.isfile(src):
            shutil.copy2(src, dst)
            copied.append(item)
    return dest_abs, copied


def cmd_state(argv):
    ap = argparse.ArgumentParser(prog="graplica state")
    sub = ap.add_subparsers(dest="action", required=True)

    p_init = sub.add_parser("init", help="Create graplica/state.json")
    p_init.add_argument("--app", required=True, help="Target app being analysed")
    p_init.add_argument("--mode", choices=("full", "fast-track"), default="full")
    p_init.add_argument("--brand", default="", help="Your product brand name (once chosen)")
    p_init.add_argument("--root", default=".")

    p_status = sub.add_parser("status", help="Show pipeline progress")
    p_status.add_argument("--root", default=".")
    p_status.add_argument("--json", action="store_true")

    p_set = sub.add_parser("set", help="Update a stage status")
    p_set.add_argument("stage")
    p_set.add_argument("status", choices=sorted(VALID_STATUSES))
    p_set.add_argument("--root", default=".")
    p_set.add_argument("--force", action="store_true",
                       help="Bypass artifact existence check when marking done")

    args = ap.parse_args(argv)
    if args.action == "init":
        data, path = init_state(args.root, args.app, args.mode, args.brand)
        print("Initialized %s (%s mode, %d stages)." % (path, data["mode"], len(data["stages"])))
        return 0
    if args.action == "status":
        try:
            data, _ = read_state(args.root)
        except OSError as exc:
            print("graplica state: %s" % exc, file=sys.stderr)
            return 2
        nxt = next_stage(data)
        if args.json:
            out = dict(data)
            out["nextStage"] = nxt
            print(json.dumps(out, indent=2))
            return 0
        done = sum(1 for v in data["stages"].values() if v == "done")
        total = len(data["stages"])
        print("Graplica (%s mode): %s  [%d/%d done]" % (data["mode"], data["targetApp"], done, total))
        for stage, st in data["stages"].items():
            print("  %-24s %s" % (stage, st))
        print("Next: %s" % (nxt or "all stages complete"))
        return 0
    if args.action == "set":
        try:
            data = set_stage(args.root, args.stage, args.status, force=args.force)
        except (OSError, ValueError) as exc:
            print("graplica state: %s" % exc, file=sys.stderr)
            return 2
        print("%s -> %s (next: %s)" % (args.stage, args.status, next_stage(data) or "complete"))
        return 0
    return 2


def cmd_package(argv):
    ap = argparse.ArgumentParser(prog="graplica package")
    ap.add_argument("--out", required=True, help="Destination directory for the clean plugin bundle")
    ap.add_argument("--overwrite", action="store_true",
                    help="Replace destination directory if it already exists")
    args = ap.parse_args(argv)
    try:
        dest, copied = package_plugin(args.out, overwrite=args.overwrite)
    except ValueError as exc:
        print("graplica package: %s" % exc, file=sys.stderr)
        return 2
    print("Packaged clean Antigravity plugin to %s (%d items)." % (dest, len(copied)))
    return 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help"):
        print("Usage: python graplica.py <command> [args...]")
        print("Commands: " + ", ".join(sorted(list(TOOLS.keys()) + ["state", "package"])))
        return 0
    cmd, rest = argv[0], argv[1:]
    if cmd == "state":
        return cmd_state(rest)
    if cmd == "package":
        return cmd_package(rest)
    if cmd in TOOLS:
        mod = load_tool(cmd)
        return mod.main(rest)
    print("graplica: unknown command '%s'. Choose from: %s"
          % (cmd, ", ".join(sorted(list(TOOLS.keys()) + ["state", "package"]))), file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
