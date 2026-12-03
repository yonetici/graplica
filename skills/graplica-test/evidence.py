"""Verify the review, feature and reviewed files behind a product decision."""
import argparse
import csv
import hashlib
import json
from pathlib import Path, PureWindowsPath
import re
import sys


def project_file(root, name):
    if (not isinstance(name, str) or not name or "\\" in name or PureWindowsPath(name).drive
            or any(part in ("", ".", "..") for part in name.split("/"))):
        raise ValueError("expected a relative project file")
    path = (root / name).resolve()
    if not path.is_relative_to(root):
        raise ValueError("file outside project: %s" % name)
    return path


def read_rows(root, name, columns):
    with project_file(root, name).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not columns.issubset(reader.fieldnames or ()):
            raise ValueError("%s: missing required CSV columns" % name)
        return list(reader)


def verify(root):
    root = root.resolve()
    manifest = project_file(root, "graplica/evidence.json")
    decisions = json.loads(manifest.read_text(encoding="utf-8"))
    if not isinstance(decisions, list) or not decisions:
        raise ValueError("evidence.json needs a nonempty array of decisions")
    reviews = read_rows(root, "graplica/reviews.csv", {"url", "text"})
    features = read_rows(root, "graplica/features.csv", {"feature", "clone"})
    results = []
    ids = set()
    for decision in decisions:
        fields = ("id", "feature", "reviewUrl", "quote")
        if not isinstance(decision, dict) or any(
                not isinstance(decision.get(k), str) or not decision[k].strip() for k in fields):
            raise ValueError("each decision needs an id, feature, reviewUrl and quote")
        key = decision["id"]
        if key in ids:
            raise ValueError("duplicate decision id: %s" % key)
        ids.add(key)
        issues = []
        if not any(r["url"] == decision["reviewUrl"] and decision["quote"] in (r["text"] or "") for r in reviews):
            issues.append("graplica/reviews.csv: source URL and quote no longer match")
        matches = [r for r in features if r["feature"] == decision["feature"]]
        if len(matches) != 1 or (matches[0]["clone"] or "").strip().lower() not in ("yes", "done"):
            issues.append("graplica/features.csv: expected one implemented feature named " + decision["feature"])
        files = decision.get("files")
        if not isinstance(files, list):
            raise ValueError("%s: expected a list of reviewed files" % key)
        roles = set()
        paths = set()
        for entry in files:
            if not isinstance(entry, dict) or entry.get("role") not in ("decision", "implementation", "test"):
                raise ValueError("%s: invalid file role" % key)
            name = entry.get("path")
            path = project_file(root, name)
            digest = entry.get("sha256")
            if not isinstance(digest, str) or not re.fullmatch("[0-9a-f]{64}", digest):
                raise ValueError("%s: invalid SHA-256 for %s" % (key, name))
            if path in paths:
                raise ValueError("%s: duplicate file %s" % (key, name))
            paths.add(path)
            roles.add(entry["role"])
            if not path.is_file():
                issues.append("%s: missing %s" % (name, entry["role"]))
            elif hashlib.sha256(path.read_bytes()).hexdigest() != digest:
                issues.append("%s: %s changed since review" % (name, entry["role"]))
        if roles != {"decision", "implementation", "test"}:
            raise ValueError("%s: decision, implementation and test files are required" % key)
        results.append({"id": key, "feature": decision["feature"], "issues": issues})
    return results


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        results = verify(args.root)
    except (OSError, ValueError, csv.Error, RuntimeError) as exc:
        print("evidence: %s" % exc, file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(results, indent=2))
    else:
        for row in results:
            print("%s: %s" % (row["id"], "; ".join(row["issues"]) or "references current"))
    return int(any(row["issues"] for row in results))
