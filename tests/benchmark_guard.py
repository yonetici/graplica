"""Benchmark the local deploy hook on a warm synthetic file tree (macOS/Linux)."""
import argparse
import json
import math
import os
from pathlib import Path
import platform
import statistics
import subprocess
import sys
import tempfile
import time


def measure(hook, root, count):
    payload = {"cwd": str(root), "toolCall": {"args": {"command": "vercel --prod"}}}
    with tempfile.TemporaryFile() as stdin, tempfile.TemporaryFile() as stdout:
        stdin.write(json.dumps(payload).encode())
        stdin.seek(0)
        start = time.perf_counter()
        with subprocess.Popen([sys.executable, hook], stdin=stdin, stdout=stdout) as proc:
            _, status, usage = os.wait4(proc.pid, 0)
            proc.returncode = os.waitstatus_to_exitcode(status)
            seconds = time.perf_counter() - start
            if proc.returncode:
                raise RuntimeError(f"Hook exited with {proc.returncode}")
        stdout.seek(0)
        result = json.load(stdout)
    timeout = result.get("decision") == "ask" and "timed out" in result.get("reason", "")
    complete = result.get("decision") == "deny" and f": {count * 4} leftover reference(s)" in result.get("reason", "")
    if not (timeout or complete):
        raise RuntimeError(f"Unexpected decision for {count} files: {result}")
    rss = usage.ru_maxrss / (1024 ** 2 if sys.platform == "darwin" else 1024)
    return seconds, rss, timeout


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hook", type=Path, default=Path(__file__).resolve().parents[1] / "hooks/pre_deploy_guard.py")
    parser.add_argument("--sizes", nargs="+", type=int, default=[1000, 10000, 50000])
    parser.add_argument("--runs", type=int, default=30)
    args = parser.parse_args()
    if sys.platform not in ("darwin", "linux") or min(args.runs, *args.sizes) < 1:
        parser.error("Use positive sizes and runs on macOS or Linux")
    print(f"{platform.system()} {platform.release()} {platform.machine()}, Python {platform.python_version()}", flush=True)
    for size in args.sizes:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "graplica").mkdir()
            (root / "graplica/brand.json").write_text('{"avoid":["FormerName"]}')
            for i in range(size):
                folder = root / str(i // 250)
                if i % 250 == 0:
                    folder.mkdir()
                (folder / f"{i}.txt").write_text("FormerName " * 4 + "\n")
            measure(args.hook, root, size)
            samples = [measure(args.hook, root, size) for _ in range(args.runs)]
            times = sorted(t for t, _, _ in samples)
            print(json.dumps({"files": size, "runs": args.runs, "median_s": round(statistics.median(times), 3),
                              "p95_s": round(times[math.ceil(len(times) * .95) - 1], 3),
                              "peak_mib": round(max(r for _, r, _ in samples), 2),
                              "timeouts": sum(timeout for _, _, timeout in samples)}), flush=True)


if __name__ == "__main__":
    main()
