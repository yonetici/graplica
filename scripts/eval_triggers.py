#!/usr/bin/env python3
"""Executable deterministic routing eval runner for Graplica skill triggers.

Loads every skills/graplica-*/SKILL.md frontmatter description and evaluates
evals/trigger_cases.json against a lexical + context-boundary router to verify
positive recall and zero false-positive hijacking on unrelated coding prompts.

Usage:
    python scripts/eval_triggers.py
    python scripts/eval_triggers.py --json
"""

import argparse
import json
import math
import os
import re
import sys

PLUGIN_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS_DIR = os.path.join(PLUGIN_ROOT, "skills")
DEFAULT_CASES = os.path.join(PLUGIN_ROOT, "evals", "trigger_cases.json")

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "do", "for", "from", "in",
    "into", "is", "it", "its", "my", "not", "of", "on", "only", "or", "our",
    "the", "their", "this", "to", "use", "using", "we", "when", "with", "you",
    "your", "during", "after", "before", "general", "unrelated", "tasks",
    "project", "projects", "app", "apps", "product", "build", "work",
}

GRAPLICA_CONTEXT_RE = re.compile(
    r"\b(?:graplica(?:-[a-z]+)?|teardown|rebrand|parity|leftovers|clean-room|"
    r"reverse-engineer|positioning angle|fix plan|preflight gate)\b|"
    r"graplica/",
    re.I,
)


def tokenize(text):
    raw = re.findall(r"[^\W_][\w./-]*", text.lower())
    out = []
    for w in raw:
        w = w.strip(".,;:/-")
        if w and len(w) > 1 and w not in STOPWORDS:
            out.append(w)
    return out


def load_skill_descriptions(skills_dir=SKILLS_DIR):
    skills = {}
    for name in sorted(os.listdir(skills_dir)):
        path = os.path.join(skills_dir, name, "SKILL.md")
        if not os.path.isfile(path):
            continue
        with open(path, encoding="utf-8") as fh:
            text = fh.read().replace("\r\n", "\n")
        m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        if not m:
            continue
        fm = m.group(1)
        desc_part = fm.split("description:", 1)[-1]
        # Strip negative boundary sentence ("Do not use ...") so positive scorer scores positive scope
        pos_desc = re.split(r"Do not use", desc_part, maxsplit=1)[0]
        skills[name] = " ".join(pos_desc.split())
    return skills


def route_prompt(prompt, skills):
    # Explicit skill mention wins immediately
    low = prompt.lower()
    for name in skills:
        if name in low:
            return name, 10.0

    # Context boundary gate: unrelated general prompts must not trigger Graplica
    if not GRAPLICA_CONTEXT_RE.search(prompt):
        return None, 0.0

    # TF-IDF weighted overlap against each skill's positive description
    docs = {name: set(tokenize(desc + " " + name.replace("-", " "))) for name, desc in skills.items()}
    n_docs = len(docs) or 1
    df = {}
    for toks in docs.values():
        for t in toks:
            df[t] = df.get(t, 0) + 1

    q_toks = set(tokenize(prompt))
    best_name, best_score = None, 0.0
    for name, toks in docs.items():
        score = 0.0
        for t in q_toks:
            if t in toks:
                score += math.log((n_docs + 1) / (df.get(t, 1) + 0.5)) + 1.0
        if score > best_score:
            best_name, best_score = name, score

    if best_score < 2.0:
        return None, round(best_score, 2)
    return best_name, round(best_score, 2)


def run_eval(cases_path=DEFAULT_CASES):
    skills = load_skill_descriptions()
    with open(cases_path, encoding="utf-8") as fh:
        data = json.load(fh)
    results = []
    passed = 0
    for case in data.get("cases", []):
        predicted, score = route_prompt(case["prompt"], skills)
        ok = predicted == case["expectedSkill"]
        if ok:
            passed += 1
        results.append({
            "id": case["id"],
            "category": case["category"],
            "expected": case["expectedSkill"],
            "predicted": predicted,
            "score": score,
            "passed": ok,
        })
    total = len(results)
    categories = {}
    for result in results:
        group = categories.setdefault(result["category"], {"passed": 0, "total": 0})
        group["passed"] += int(result["passed"])
        group["total"] += 1
    return {
        "categories": categories,
        "total": total,
        "passed": passed,
        "failed": total - passed,
        "accuracy": round(100.0 * passed / total, 1) if total else 0.0,
        "results": results,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description="Run Graplica trigger routing evals.")
    ap.add_argument("--cases", default=DEFAULT_CASES)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    report = run_eval(args.cases)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for r in report["results"]:
            status = "PASS" if r["passed"] else "FAIL"
            print("%-4s %-22s expected=%-22s predicted=%-22s score=%.2f"
                  % (status, r["id"], str(r["expected"]), str(r["predicted"]), r["score"]))
        for name, group in report["categories"].items():
            print("%s: %d/%d" % (name, group["passed"], group["total"]))
        print("\nEval summary: %d/%d passed (%.1f%%)" % (report["passed"], report["total"], report["accuracy"]))
    return 0 if report["failed"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
