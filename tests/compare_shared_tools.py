"""Run the shared-tool comparison with a local Replica checkout; emit JSON on stdout."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import random
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = "77c9436fb3d18c3d58169efb8caf4fe906b0dc51"
TOOLS = {"brand": "brand/sweep.py", "reviews": "entrepreneur/reviews.py", "matrix": "diff/parity.py"}
EXPECTED = {
    "clean": (0, 0), "og-only": (1, 1), "migration-before": (1, 1), "migration-after": (0, 0),
    "bilingual": (0, ["en", "tr"]), "interrupted": (1, ["Persist a reservation"]),
}
REVIEWS = {"en": "Loading this calendar is slow.", "tr": "Bu takvim çok yavaş.",
           "ok": "The calendar is easy to use."}


def prepare(folder, case):
    site = folder / "site"
    site.mkdir()
    if case == "bilingual":
        rows = ["source,url,date,rating,text"]
        for key, review in REVIEWS.items():
            rows.append(f"synthetic,https://example.invalid/{key},2026-12-02,{5 if key == 'ok' else 2},{review}")
        (folder / "reviews.csv").write_text("\n".join(rows) + "\n", encoding="utf-8")
        return "reviews", ["reviews.csv", "--today", "2026-12-03", "--json"]
    if case == "interrupted":
        (folder / "features.csv").write_text(
            "feature,area,priority,original,clone,notes\n"
            "Preview time,booking,must,yes,yes,completed\n"
            "Persist a reservation,booking,must,yes,no,interrupted before storage\n", encoding="utf-8")
        return "matrix", ["features.csv", "--fail-under", "100", "--json"]
    example = ROOT / "examples/brand-guard"
    shutil.copyfile(example / "graplica/brand.json", folder / "policy.json")
    if case.startswith("migration"):
        shutil.copyfile(example / "LICENSE", site / "LICENSE")
        page = (example / "index.html").read_text(encoding="utf-8")
    else:
        page = '<meta property="og:title" content="AcmeCal">'
    if case in ("migration-after", "clean"):
        page = page.replace('content="AcmeCal"', 'content="Slotwise"')
    (site / "index.html").write_text(page, encoding="utf-8")
    return "brand", ["site", "--config", "policy.json", "--json"]


def observe(kind, data):
    if kind == "brand":
        return sum(hit.get("status", "blocking") == "blocking" for hit in data)
    if kind == "matrix":
        return sorted(row["feature"] for row in data["missing"])
    quotes = next((theme["quotes"] for theme in data["themes"] if theme["id"] == "performance"), [])
    sources = []
    for quote in quotes:
        key = quote["url"].split("/")[-1]
        if key not in REVIEWS or not quote["quote"] or quote["quote"] not in REVIEWS[key]:
            raise ValueError(f"Untraceable quote: {quote}")
        sources.append(key)
    return sorted(sources)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("replica", type=Path)
    args = parser.parse_args()
    replica = args.replica.resolve()
    revision = subprocess.check_output(["git", "-C", replica, "rev-parse", "HEAD"], text=True).strip()
    dirty = subprocess.check_output(["git", "-C", replica, "status", "--porcelain"], text=True)
    if revision != UPSTREAM or dirty:
        parser.error(f"Use a clean Replica checkout at {UPSTREAM}")
    prefixes = {"Replica": (replica, "replica-"), "Graplica": (ROOT / "skills", "graplica-")}
    paths = {name: {k: root / (prefix + suffix) for k, suffix in TOOLS.items()}
             for name, (root, prefix) in prefixes.items()}
    hashes = {}
    for name, group in paths.items():
        files = [*group.values(), group["reviews"].with_name("themes.json")]
        hashes[name] = {p.parent.name + "/" + p.name: digest(p) for p in files}
    trials = [(name, case) for _ in range(5) for case in EXPECTED for name in paths]
    random.Random(20261203).shuffle(trials)
    runs = []
    for name, case in trials:
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            kind, args = prepare(folder, case)
            start = time.perf_counter()
            proc = subprocess.run([sys.executable, "-B", paths[name][kind], *args], cwd=folder,
                                  capture_output=True, text=True, timeout=15)
            ms = round(1000 * (time.perf_counter() - start), 2)
            if proc.returncode not in (0, 1):
                raise RuntimeError(f"{name} {case}: {proc.stderr}")
            observed = observe(kind, json.loads(proc.stdout))
            runs.append(dict(tool=name, case=case, code=proc.returncode, observed=observed,
                             passed=(proc.returncode, observed) == EXPECTED[case], ms=ms))
    example = ROOT / "examples/brand-guard"
    report = dict(replica_commit=revision, python=platform.python_version(), platform=platform.platform(),
                  tool_sha256=hashes, runner_sha256=digest(Path(__file__)),
                  fixture_sha256={p: digest(example / p) for p in ("LICENSE", "index.html", "graplica/brand.json")},
                  expected=EXPECTED, runs=runs)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
