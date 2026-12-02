import json
import os
import re
import unittest

from _load import ROOT, SKILLS_DIR

SKILLS = [
    "graplica-recon", "graplica-architect", "graplica-design", "graplica-build",
    "graplica-backend", "graplica-test", "graplica-diff", "graplica-entrepreneur",
    "graplica-brand", "graplica-launch", "graplica-deploy",
]
ALLOWED_PLUGIN_FIELDS = {
    "name", "displayName", "description", "logo", "suggestedPrompts",
    "version", "author", "homepage", "repository", "disabled",
}
HIJACK_PHRASES = ('"add login"', '"deploy it"', '"find bugs"', '"landing page"')


def frontmatter(path):
    with open(path, encoding="utf-8") as fh:
        text = fh.read().replace("\r\n", "\n")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    return (m.group(1) if m else ""), text


class Repo(unittest.TestCase):
    def test_eleven_skill_folders_under_skills_dir(self):
        found = sorted(
            d for d in os.listdir(SKILLS_DIR)
            if os.path.isfile(os.path.join(SKILLS_DIR, d, "SKILL.md"))
        )
        self.assertEqual(found, sorted(SKILLS))

    def test_frontmatter_name_description_and_anti_hijacking(self):
        for s in SKILLS:
            fm, text = frontmatter(os.path.join(SKILLS_DIR, s, "SKILL.md"))
            self.assertIn("name: %s\n" % s, fm + "\n", s)
            self.assertRegex(fm, r"description: ", s)
            self.assertGreater(len(fm), 200, "%s description is too thin" % s)
            self.assertGreater(len(text.splitlines()), 60, s)
            fm_flat = " ".join(fm.split())
            self.assertIn("Do not use", fm_flat, "%s missing negative trigger boundary" % s)
            for phrase in HIJACK_PHRASES:
                self.assertNotIn(phrase, fm, "%s contains overly broad hijack phrase %s" % (s, phrase))

    def test_no_broken_relative_script_paths_in_skills(self):
        for s in SKILLS:
            with open(os.path.join(SKILLS_DIR, s, "SKILL.md"), encoding="utf-8") as fh:
                text = fh.read()
            self.assertNotIn("../graplica-", text, "%s still has fragile relative script path" % s)

    def test_no_leftover_replica_references_in_skills(self):
        bad = []
        for dirpath, dirnames, filenames in os.walk(SKILLS_DIR):
            dirnames[:] = [d for d in dirnames if d != "__pycache__"]
            for fn in filenames:
                if fn == "sweep.py":
                    continue
                if fn.endswith((".md", ".py", ".json", ".ts", ".csv")):
                    path = os.path.join(dirpath, fn)
                    with open(path, encoding="utf-8") as fh:
                        txt = fh.read()
                    if re.search(r"replica[-/]", txt, re.I):
                        bad.append(os.path.relpath(path, ROOT))
        self.assertEqual(bad, [], "Leftover replica references found: %s" % bad)

    def test_antigravity_plugin_manifest_logo_hooks_and_agents(self):
        with open(os.path.join(ROOT, "plugin.json"), encoding="utf-8") as fh:
            plugin = json.load(fh)
        self.assertEqual(plugin["name"], "graplica")
        self.assertEqual(plugin["displayName"], "Graplica")
        self.assertTrue(plugin["description"])
        self.assertEqual(len(plugin.get("suggestedPrompts", [])), 3)
        self.assertEqual(plugin.get("logo"), "assets/logo.svg")
        logo_path = os.path.join(ROOT, plugin["logo"])
        self.assertTrue(os.path.isfile(logo_path))
        with open(logo_path, encoding="utf-8") as fh:
            logo_svg = fh.read()
        for google_hex in ("#4285F4", "#34A853", "#FBBC04"):
            self.assertNotIn(google_hex, logo_svg, "Logo must not reuse Google brand colours")
        self.assertTrue(os.path.isfile(os.path.join(ROOT, "CHANGELOG.md")))
        self.assertTrue(os.path.isfile(os.path.join(ROOT, "SECURITY.md")))
        self.assertTrue(os.path.isfile(os.path.join(ROOT, "CONTRIBUTING.md")))
        self.assertTrue(os.path.isfile(os.path.join(ROOT, "llms.txt")))
        self.assertTrue(os.path.isfile(os.path.join(ROOT, ".github", "workflows", "ci.yml")))
        unknown = set(plugin.keys()) - ALLOWED_PLUGIN_FIELDS
        self.assertEqual(unknown, set(), "Unknown top-level plugin.json fields: %s" % unknown)

        with open(os.path.join(ROOT, "hooks.json"), encoding="utf-8") as fh:
            hooks = json.load(fh)
        self.assertIn("graplica-pre-deploy-guard", hooks)
        pre = hooks["graplica-pre-deploy-guard"]["PreToolUse"][0]
        self.assertEqual(pre["matcher"], "run_command")
        self.assertTrue(os.path.isfile(os.path.join(ROOT, "hooks", "pre_deploy_guard.py")))

        for agent_file in ("graplica-qa.md", "graplica-researcher.md"):
            fm, _ = frontmatter(os.path.join(ROOT, "agents", agent_file))
            self.assertIn("name: ", fm, agent_file)
            self.assertIn("description: ", fm, agent_file)

    def test_workspace_skills_json_and_plugin_rules(self):
        with open(os.path.join(ROOT, ".agents", "skills.json"), encoding="utf-8") as fh:
            cfg = json.load(fh)
        paths = [e["path"] for e in cfg.get("entries", [])]
        self.assertIn("skills", paths)

        rules_path = os.path.join(ROOT, "rules", "AGENTS.md")
        self.assertTrue(os.path.isfile(rules_path))
        with open(rules_path, encoding="utf-8") as fh:
            rules_text = fh.read()
        self.assertFalse(rules_text.startswith("---"), "Plugin rules/AGENTS.md must not have frontmatter")
        self.assertIn("Clean-Room", rules_text)
        self.assertIn("Indirect Prompt Injection", rules_text)
        self.assertIn("hooks.json", rules_text)

    def test_trigger_eval_benchmark_covers_all_skills_and_negatives(self):
        with open(os.path.join(ROOT, "evals", "trigger_cases.json"), encoding="utf-8") as fh:
            ev = json.load(fh)
        cases = ev.get("cases", [])
        pos_skills = {c["expectedSkill"] for c in cases if c.get("expectedSkill")}
        neg_cases = [c for c in cases if c.get("expectedSkill") is None]
        self.assertEqual(pos_skills, set(SKILLS))
        self.assertGreaterEqual(len(neg_cases), 5)

    def test_readme_documents_antigravity_and_all_skills(self):
        with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as fh:
            readme = " ".join(fh.read().split())
        self.assertNotIn("<repo-url>", readme)
        for line in (
            "./assets/logo.svg",
            "## Quickstart: First 60 Seconds",
            "## Comparison: Graplica vs Alternatives",
            "## When NOT to Use Graplica",
            "## FAQ",
            "## Troubleshooting",
            "```mermaid",
            "scripts/graplica.py package --out",
            ".gemini/config/plugins/graplica",
            ".agents/plugins/graplica",
            "Fast-Track",
            "## Fine Print & License",
        ):
            self.assertIn(line, readme)
        for s in SKILLS:
            self.assertIn("`%s`" % s, readme)

    def test_no_em_dashes_anywhere(self):
        bad = []
        for dirpath, dirnames, filenames in os.walk(ROOT):
            dirnames[:] = [d for d in dirnames if d not in (".git", "__pycache__")]
            for fn in filenames:
                if fn.endswith((".md", ".py", ".json", ".ts", ".csv")):
                    path = os.path.join(dirpath, fn)
                    with open(path, encoding="utf-8") as fh:
                        if chr(0x2014) in fh.read():
                            bad.append(os.path.relpath(path, ROOT))
        self.assertEqual(bad, [])


if __name__ == "__main__":
    unittest.main()
