# Changelog

All notable changes to the **Graplica** Antigravity plugin are documented in this file.

## [1.4.0] - 2026-12-02

### Compliance, DevOps & Governance
- `scripts/graplica.py state init` now automatically creates `graplica/.gitignore` (`screens/`, `diffs/`) so reference screenshots are never accidentally committed to public repositories.
- Added `.github/workflows/ci.yml` (Ubuntu, macOS, Windows x Python 3.8, 3.11, 3.13 matrix running unit tests, trigger evals, and packager smoke tests).
- Added `SECURITY.md`, `CONTRIBUTING.md`, and root `llms.txt` for AI search/agent discoverability.
- Added GDPR/KVKK PII prohibition and multilingual review guidance to `graplica-entrepreneur/SKILL.md`, and i18n (+35% text expansion) / RTL (`dir="rtl"`) guidance to `graplica-design/SKILL.md`.

### SRE, Eval Honesty & Testing
- Removed all hardcoded skill boost rules from `scripts/eval_triggers.py` so trigger routing evals honestly measure `SKILL.md` descriptions (improved `graplica-architect` description to reach 17/17 = 100%).
- Added `max_seconds` timeout budget (`SweepTimeout`) to `sweep.py` and wired a 15-second fail-safe `"decision": "ask"` guard into `hooks/pre_deploy_guard.py`.
- Added true end-to-end `subprocess` stdin/stdout tests for `hooks/pre_deploy_guard.py`.

## [1.3.0] - 2026-12-02

### Security
- Added protected-path guards and mandatory `--overwrite` flag to `scripts/graplica.py package` so `shutil.rmtree` can never wipe filesystem roots, home directories, CWD, or `.git` repositories.
- Added 1 MB stdin payload cap, fail-safe `"ask"` on malformed JSON, and expanded deploy detection (`vercel --target=production`, `gh workflow run ... deploy`, `sh deploy.sh`, `docker push`, `kubectl apply`) in `hooks/pre_deploy_guard.py`.
- Redesigned `assets/logo.svg` with an original isometric prism mark and independent slate/indigo/teal palette (zero overlap with Google brand marks or colours).

### AI / Eval / Skills
- Upgraded `scripts/graplica.py` artifact gate to validate minimum content size, reject unfilled `{{...}}` placeholders, and verify JSON/CSV syntax before marking a stage `done`.
- Added negation-window filtering to `skills/graplica-entrepreneur/reviews.py` so negated praise ("not expensive") is not miscounted as a complaint.
- Added executable deterministic trigger routing eval runner `scripts/eval_triggers.py` covering all 11 skills and negative anti-hijacking cases.
- Wired `invoke_subagent` delegation to `graplica-researcher` and `graplica-qa` directly into `graplica-recon`, `graplica-entrepreneur`, `graplica-test`, and `graplica-diff`.
- Added Technical SEO & GEO (`SoftwareApplication`/`FAQPage` JSON-LD, OpenGraph, `sitemap.xml`, `robots.txt`, `/llms.txt`) to `graplica-launch`.

### Docs
- Rewrote `README.md` for SEO, GEO/LLMO, and DevRel onboarding with concrete Quickstart examples, comparison table, FAQ, Troubleshooting, and "When NOT to Use".

## [1.2.0] - 2026-12-02

- Hardened `imgdiff.py` against PNG decompression bombs (`16384px` / `40M` pixel / `128 MB` zlib ceiling).
- Hardened `sweep.py` to skip secret files (`.env*`, `*.pem`, `*.key`, credentials JSON) and symlinks.
- Added Indirect Prompt Injection defense rules to `rules/AGENTS.md` and `agents/graplica-researcher.md`.
- Added `evals/trigger_cases.json`, `scripts/graplica.py package`, and initial artifact existence gate.

## [1.1.0] - 2026-12-02

- Introduced unified CWD-safe CLI `scripts/graplica.py` and `graplica/state.json` (Full 11-stage and Fast-Track 5-stage modes).
- Added deterministic `PreToolUse` deploy guard (`hooks.json` + `hooks/pre_deploy_guard.py`).
- Added `agents/graplica-qa.md` and `agents/graplica-researcher.md` subagents.
- Added first-class Google Cloud / Firebase stack support and tightened skill triggers against hijacking.

## [1.0.0] - 2026-12-02

- Initial Google Antigravity native plugin adaptation of the 11 Replica skills and 6 standard-library Python tools.
