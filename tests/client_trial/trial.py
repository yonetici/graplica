"""Prepare, launch and score the two-client booking trial on one computer."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

KIT = Path(__file__).resolve().parent
ROOT = KIT.parents[1]
REPLICA = "77c9436fb3d18c3d58169efb8caf4fe906b0dc51"


def prepare(folder):
    if folder.exists():
        raise SystemExit(f"Choose a new directory to preserve existing work: {folder}")
    folder.mkdir(parents=True)
    try:
        for name in ("antigravity", "claude"):
            workspace = folder / name
            workspace.mkdir()
            for asset in ("TASK.md", "booking.py"):
                shutil.copy2(KIT / asset, workspace)
        subprocess.run([sys.executable, ROOT / "scripts/graplica.py", "package", "--out",
                        folder / "antigravity/.agents/plugins/graplica"], check=True)
        replica = folder / "replica-plugin"
        subprocess.run(["git", "clone", "https://github.com/Jakeschincariol/replica-skill.git", replica], check=True)
        subprocess.run(["git", "-C", replica, "checkout", "--detach", REPLICA], check=True)
    except (OSError, subprocess.CalledProcessError):
        print(f"Setup incomplete in {folder}. Retry in a fresh directory.", file=sys.stderr)
        raise
    print(f"Antigravity workspace: {folder / 'antigravity'}")


def score(folder):
    results = {}
    for name in ("antigravity", "claude"):
        target = folder / name / "booking.py"
        if not target.is_file():
            raise SystemExit(f"Missing task file: {target}")
        try:
            proc = subprocess.run([sys.executable, "-B", KIT / "judge.py", target],
                                  capture_output=True, text=True, timeout=45)
            checks = json.loads(proc.stdout)
            results[name] = {"edited": target.read_bytes() != (KIT / "booking.py").read_bytes(),
                             "checks": checks, "passed": sum(checks.values())}
        except (ValueError, subprocess.TimeoutExpired) as exc:
            results[name] = {"error": str(exc) if isinstance(exc, subprocess.TimeoutExpired) else proc.stderr[-1200:]}
    report = json.dumps(results, indent=2)
    (folder / "results.json").write_text(report + "\n", encoding="utf-8")
    print(report)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "claude", "score"])
    parser.add_argument("--dir", type=Path, default=Path.home() / "Desktop/Graplica-Pilot")
    args = parser.parse_args()
    folder = args.dir.expanduser().resolve()
    if args.action == "prepare":
        prepare(folder)
    elif args.action == "claude":
        exe = shutil.which("claude")
        if not exe and sys.platform == "win32":
            locations = [Path.home() / ".local/bin"]
            if os.environ.get("LOCALAPPDATA"):
                locations.append(Path(os.environ["LOCALAPPDATA"]) / "Microsoft/WinGet/Links")
            exe = shutil.which("claude.exe", path=os.pathsep.join(map(str, locations)))
        if not exe:
            parser.error("Claude Code CLI not found. Verify 'claude --version' in a fresh terminal. "
                         "On Windows, install with 'winget install --id Anthropic.ClaudeCode -e' "
                         "if needed, then rerun only the claude step.")
        raise SystemExit(subprocess.call([exe, "--plugin-dir", str(folder / "replica-plugin")],
                                         cwd=folder / "claude"))
    else:
        score(folder)
