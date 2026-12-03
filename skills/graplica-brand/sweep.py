#!/usr/bin/env python3
"""Rebrand sweep for graplica-brand and graplica-deploy. Standard library only.

Searches your clone's codebase for anything that still belongs to the original
app: its name, its domain, its brand colours. Run it before every launch. It
exits 1 if it finds unapproved matches, so it can block a deploy.

    python sweep.py . --avoid "Calendly"
    python sweep.py . --avoid "Calendly,Calendly LLC" --domains calendly.com \\
        --colors "#006bff,#0ae8f0"
    python sweep.py . --config graplica/brand.json --json

The config shares its "avoid" list with listing.py. It also accepts
per-occurrence approvals (allowlist) and selected generated files (outputs).

Names match case-insensitively anywhere, including inside identifiers
(CalendlyButton, calendly_sync), because those ship too. Colours match in any
case and in short form (#06f matches #0066ff). File and folder names are
checked as well as contents.

Skipped: .git, node_modules, build output folders, lock files, binary files,
and the graplica/ (or legacy replica/) planning folder (where the original's
name belongs). Pass --include-planning (or --include-replica) to check that
too, for example if it sits inside public/.
"""

from pathlib import PureWindowsPath
import argparse
import io
import json
import os
import re
import stat
import sys
import time


class SweepTimeout(Exception):
    pass

PLANNING_DIRS = {"graplica", "replica"}
SKIP_DIRS = {".git", "node_modules", ".next", ".nuxt", ".svelte-kit", "dist", "build",
             "out", ".vercel", ".turbo", ".cache", "coverage", "__pycache__", ".venv",
             "venv", "Pods", ".expo", "DerivedData", ".gradle"}
SKIP_FILES = {"package-lock.json", "yarn.lock", "pnpm-lock.yaml", "bun.lockb",
              "Podfile.lock", "Cargo.lock", "poetry.lock"}
SECRET_EXT = {".pem", ".key", ".p12", ".pfx", ".jks", ".keystore"}
SECRET_NAMES = {"id_rsa", "id_ed25519", "id_dsa", ".npmrc", ".pypirc", ".netrc"}
SECRET_FILE_RX = re.compile(r"(?:^\.env(?:\..+)?$|service[-_]?account.*\.json$|credentials.*\.json$)", re.I)


def is_secret_file(filename):
    low = filename.lower()
    if low in SECRET_NAMES:
        return True
    if os.path.splitext(low)[1] in SECRET_EXT:
        return True
    if low == ".env.example":
        return False
    return bool(SECRET_FILE_RX.search(low))
BINARY_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".icns", ".pdf", ".zip",
              ".gz", ".woff", ".woff2", ".ttf", ".otf", ".eot", ".mp4", ".mov", ".mp3",
              ".wav", ".avif", ".heic", ".psd", ".sketch", ".fig", ".jar", ".so", ".dylib"}
HEX = re.compile(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})(?![0-9a-zA-Z])")


def norm_hex(h):
    h = h.lower().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return "#" + h


def build_patterns(avoid, domains):
    pats = []
    for name in avoid:
        name = name.strip()
        if not name:
            continue
        # "Acuity Scheduling" also matches AcuityScheduling and acuity-scheduling
        parts = [re.escape(p) for p in re.split(r"[\s_-]+", name) if p]
        pats.append(("name", name, re.compile(r"[\s_-]?".join(parts), re.I)))
    for d in domains:
        d = d.strip().lower()
        if d:
            pats.append(("domain", d, re.compile(re.escape(d), re.I)))
    return pats


def is_binary(stream):
    return b"\0" in stream.peek(4096)[:4096]


def relative_file(value):
    return (isinstance(value, str) and value.strip() and not PureWindowsPath(value).drive
            and "\x00" not in value and "\\" not in value and all(part not in ("", ".", "..") for part in value.split("/")))


def validate_config(cfg, require_targets=False):
    if not isinstance(cfg, dict):
        raise ValueError("brand config must be an object")
    for field in ("avoid", "domains", "colors", "outputs", "allowlist"):
        if not isinstance(cfg.get(field, []), list):
            raise ValueError("%s must be an array" % field)
    for field in ("avoid", "domains", "colors"):
        for value in cfg.get(field, []):
            if not isinstance(value, str) or not value.strip():
                raise ValueError("%s requires nonempty strings" % field)
            if field == "avoid" and not re.search(r"[^\s_-]", value):
                raise ValueError("brand names must contain a searchable character")
            if field == "colors" and not HEX.fullmatch(value):
                raise ValueError("invalid brand colour: %s" % value)
    if require_targets or cfg.get("outputs") or cfg.get("allowlist"):
        if not any(cfg.get(k) for k in ("avoid", "domains", "colors")):
            raise ValueError("configure at least one name, domain or colour")
    for path in cfg.get("outputs", []):
        if not relative_file(path) or not path.lower().endswith((".html", ".htm", ".xml")):
            raise ValueError("outputs requires workspace-relative HTML or XML files")
    keys = set()
    for index, rule in enumerate(cfg.get("allowlist", []), 1):
        if not isinstance(rule, dict) or not relative_file(rule.get("file")):
            raise ValueError("allowlist rule %d requires an exact relative file" % index)
        if (rule.get("kind") not in ("name", "domain", "color")
                or type(rule.get("column")) is not int or rule["column"] < 1
                or any(not isinstance(rule.get(k), str) or not rule[k].strip()
                       for k in ("match", "lineText", "reason"))
                or any(c in rule["lineText"] for c in "\r\n")):
            raise ValueError("invalid kind, column, match, lineText or reason in allowlist rule %d" % index)
        key = tuple(rule[k] for k in ("file", "kind", "match", "lineText", "column"))
        if key in keys:
            raise ValueError("duplicate allowlist rule %d" % index)
        keys.add(key)


def sweep(root, avoid=(), domains=(), colors=(), include_replica=False, max_size=2_000_000,
          max_seconds=None, allowlist=(), outputs=(), coverage=None, include_context=False, on_finding=None):
    """Return findings, or stream them to on_finding and return an empty list."""
    pats = build_patterns(avoid, domains)
    cols = {norm_hex(c) for c in colors if HEX.fullmatch(c.strip())}
    hits = []
    emit = hits.append if on_finding is None else on_finding
    root = os.path.abspath(root)
    deadline = time.monotonic() + max_seconds if max_seconds is not None else None
    if not os.path.isdir(root):
        raise ValueError("workspace root is not a directory")
    rules = {}
    for i, rule in enumerate(allowlist):
        key = (rule["file"], rule["kind"], rule["match"], rule["lineText"], rule["column"])
        rules[key] = i
    if coverage is None:
        coverage = {}
    coverage.update(files_scanned=0, bytes_scanned=0, skipped_files={},
                    directories_pruned=0, unreadable_directories=0)
    skipped = coverage["skipped_files"]

    def skip_file(reason, rel, required):
        skipped[reason] = skipped.get(reason, 0) + 1
        if required:
            raise ValueError("cannot scan required output %s (%s)" % (rel, reason))

    def walk_error(error):
        coverage["unreadable_directories"] += 1

    used = set()
    selected = set(outputs)
    # A workspace-local plugin contains documentation and test fixtures from its
    # distribution. Those are tool inputs, outside the consumer application.
    plugin_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    installed_parent = os.path.join(root, ".agents", "plugins")
    installed_name = os.path.basename(plugin_dir) if os.path.dirname(plugin_dir) == installed_parent else None

    def check_time():
        if deadline is not None and time.monotonic() >= deadline:
            raise SweepTimeout("sweep exceeded %.1fs time budget" % max_seconds)

    def record(rel, number, kind, label, line, column):
        item = {"file": rel, "line": number, "kind": kind, "match": label,
                "text": line.strip()[:160] if include_context else label, "column": column, "status": "blocking"}
        i = rules.get((rel, kind, label, line, column))
        if i is not None and i not in used:
            item["reason"] = allowlist[i]["reason"]
            item["status"] = "approved"
            used.add(i)
        emit(item)

    def scan_file(rel, required=False):
        check_time()
        path = os.path.join(root, rel)
        fn = os.path.basename(path)
        if is_secret_file(fn):
            return skip_file("secret", rel, required)
        if fn in SKIP_FILES:
            return skip_file("lockfile", rel, required)
        try:
            metadata = os.lstat(path)
        except OSError:
            return skip_file("unreadable", rel, required)
        if stat.S_ISLNK(metadata.st_mode):
            return skip_file("symlink", rel, required)
        if not stat.S_ISREG(metadata.st_mode):
            return skip_file("nonregular", rel, required)
        for kind, label, rx in pats:
            if kind == "name" and rx.search(fn):
                emit({"file": rel, "line": 0, "kind": "path", "match": label, "text": "file name", "status": "blocking"})
        try:
            if metadata.st_size > max_size:
                return skip_file("oversize", rel, required)
            if os.path.splitext(fn)[1].lower() in BINARY_EXT:
                return skip_file("binary", rel, required)
            with open(path, "rb") as stream:
                if is_binary(stream):
                    return skip_file("binary", rel, required)
                with io.TextIOWrapper(stream, encoding="utf-8", errors="replace") as fh:
                    for number, line in enumerate(fh, 1):
                        check_time()
                        line = line.rstrip("\r\n")
                        for kind, label, rx in pats:
                            for match in rx.finditer(line):
                                check_time()
                                record(rel, number, kind, label, line, match.start() + 1)
                        if cols:
                            for match in HEX.finditer(line):
                                color = norm_hex(match.group())
                                if color in cols:
                                    check_time()
                                    record(rel, number, "color", color, line, match.start() + 1)
            coverage["files_scanned"] += 1
            coverage["bytes_scanned"] += metadata.st_size
        except OSError:
            skip_file("unreadable", rel, required)

    for rel in sorted(selected):
        path = os.path.join(root, rel)
        if (not relative_file(rel) or os.path.realpath(path) != os.path.join(os.path.realpath(root), *rel.split("/"))
                or not os.path.isfile(path)):
            raise ValueError("selected output missing or linked: %s" % rel)
        scan_file(rel, required=True)
    for dirpath, dirnames, filenames in os.walk(root, onerror=walk_error):
        check_time()
        rel_dir = os.path.relpath(dirpath, root)
        before = len(dirnames)
        if dirpath == installed_parent and installed_name in dirnames:
            dirnames.remove(installed_name)
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS and
                             (include_replica or rel_dir != "." or d not in PLANNING_DIRS))
        dirnames[:] = [d for d in dirnames if not os.path.islink(os.path.join(dirpath, d))]
        coverage["directories_pruned"] += before - len(dirnames)
        for d in dirnames:
            check_time()
            for kind, label, rx in pats:
                if kind == "name" and rx.search(d):
                    emit({"file": os.path.normpath(os.path.join(rel_dir, d)) + "/",
                                 "line": 0, "kind": "path", "match": label, "text": "folder name", "status": "blocking"})
        prefix = "" if rel_dir == "." else rel_dir.replace(os.sep, "/") + "/"
        for fn in sorted(filenames):
            rel = prefix + fn
            if rel not in selected:
                scan_file(rel)
    for i, rule in enumerate(allowlist):
        if i not in used:
            emit({"file": rule["file"], "line": 0, "kind": rule["kind"], "match": rule["match"],
                         "text": rule["lineText"][:160] if include_context else rule["match"], "status": "unused", "reason": rule["reason"]})
    return hits


def blocking(hits):
    return [hit for hit in hits if hit["status"] == "blocking"]


def render(hits):
    if not hits:
        return "Clean. Nothing of the original's name, domain or colours found."
    out = []
    by_kind = {}
    for h in hits:
        loc = h["file"] if not h["line"] else "%s:%d:%d" % (h["file"], h["line"], h["column"])
        if h["status"] != "blocking":
            out.append("%s %s (%s): %s" % (h["status"], loc, h["match"], h["reason"]))
            continue
        by_kind.setdefault(h["kind"], 0)
        by_kind[h["kind"]] += 1
        out.append("%-7s %-18s %s  %s" % (h["kind"], h["match"][:18], loc, h["text"]))
    out.append("")
    count = sum(by_kind.values())
    out.append("%d blocking %s." % (count, "match" if count == 1 else "matches"))
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("root", nargs="?", default=".")
    ap.add_argument("--avoid", default="", help="comma-separated names")
    ap.add_argument("--domains", default="", help="comma-separated domains")
    ap.add_argument("--colors", default="", help="comma-separated hex colours")
    ap.add_argument("--config", help="JSON with avoid / domains / colors lists")
    ap.add_argument("--include-planning", "--include-replica", dest="include_replica", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--report", action="store_true", help="JSON object with findings and coverage counts")
    ap.add_argument("--include-context", action="store_true", help="Include source-line excerpts in findings")
    args = ap.parse_args(argv)
    coverage = {}
    avoid = [x for x in args.avoid.split(",") if x.strip()]
    domains = [x for x in args.domains.split(",") if x.strip()]
    colors = [x for x in args.colors.split(",") if x.strip()]
    cfg = {}
    if args.config:
        try:
            with open(args.config, encoding="utf-8") as fh:
                cfg = json.load(fh)
            validate_config(cfg)
        except (OSError, ValueError) as exc:
            print("sweep: %s" % exc, file=sys.stderr)
            return 2
        avoid += cfg.get("avoid", [])
        domains += cfg.get("domains", [])
        colors += cfg.get("colors", [])
    if not (avoid or domains or colors):
        print("sweep: nothing to look for. Pass --avoid with the original app's name.",
              file=sys.stderr)
        return 2
    try:
        validate_config({"avoid": avoid, "domains": domains, "colors": colors})
        hits = sweep(args.root, avoid, domains, colors, args.include_replica,
                     allowlist=cfg.get("allowlist", []), outputs=cfg.get("outputs", []),
                     coverage=coverage, include_context=args.include_context)
    except ValueError as exc:
        print("sweep: %s" % exc, file=sys.stderr)
        return 2
    if args.report:
        print(json.dumps({"findings": hits, "coverage": coverage}, indent=2))
    else:
        print(json.dumps(hits, indent=2) if args.json else render(hits))
    return 1 if blocking(hits) else 0


if __name__ == "__main__":
    sys.exit(main())
