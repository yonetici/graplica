# Changelog

All notable changes to the **Graplica** Antigravity plugin are documented in this file.

## [1.6.0] - 2026-12-03

This release connects review evidence to tested features and brings scoped brand approvals to the deployment workflow. Both release archives include the scheduling and brand guard examples.

- Exercise the booking contract against SQLite and the local Firestore emulator. A participant using Antigravity on Windows passed all five predefined booking checks.
- Invite independent developers to run the brand guard exercise against the v1.6.0 tag and report their results in the volunteer issue template.

- Count every blocking brand match in the deploy hook while retaining only the first three examples. CLI and MCP sweeps still return the full findings list.

- Add an optional local SQLite booking server to the scheduling demo. Concurrent requests, retries, restart persistence and separate team calendars are checked through its HTTP API in the packaged acceptance suite.

- Allow teams to restrict MCP file arguments to explicit workspace roots through the server environment.

- Share a build-scoped QA verdict between parity CLI, MCP and agent guidance. Report blocking defects, missing acceptance evidence and deferred scope separately.

- Link scheduling feedback to the implemented feature and packaged acceptance test. The read-only `evidence` CLI identifies stale quotes, feature rows and reviewed files.

- Add optional CLI and MCP sweep coverage reports. Default results omit surrounding source text. Hook audit records use decision codes instead of command arguments.
- Generate reproducible ZIP and tar.gz archives and publish SHA256SUMS. Release tags run the platform test matrix before packaging. MCP reads the packaged manifest version.

- Preserve existing pipeline progress across repeated initialization and serialize state updates. Add read-only `state verify` for completed stage artifacts.
- Ship working demos in the bundle, including a synthetic request and a dual-time-zone appointment preview. Report must-haves deferred from the parity score.
- Quote the occurrence used to classify a review. Require valid contrast pairs and enforce the iOS keywords limit in UTF-8 bytes.
- Stage plugin upgrades before replacing an existing installation and test the extracted archives using their own fixtures.

- Review individual brand matches with exact, reasoned approvals in the CLI, MCP and deploy hook. Require selected generated HTML/XML files and report unused approvals.
- Validate stage CSV files with their consumers, validate brand settings and audit invalid configurations. Check sweep deadlines within directories and files.
- Check release tags and exercise extracted archives from an independent workspace. Add diagnostic routing cases, accessibility examples and a reproducible deploy guard demo.
- Verified in Antigravity on 2026-12-03. The MCP sweep approved the license notice and migration heading and flagged the old OG title. The pre-deploy hook denied the simulated deploy command (`echo "vercel --prod"`). After only the OG title changed, the sweep reported two approvals and zero blocking matches, and the same command exited 0.

## [1.5.0] - 2026-12-02

### CI, Cross-Platform & Release Automation
- Added `.gitattributes` (`eol=lf`) and CRLF-safe frontmatter parsing in `scripts/eval_triggers.py` and `tests/test_repo.py` plus trailing punctuation stripping in `tokenize()`.
- Upgraded `.github/workflows/ci.yml` to `permissions: contents: read`, Python `3.10–3.13` across Ubuntu/macOS/Windows, and bytecode `compileall` verification.
- Added `.github/workflows/release.yml` to automatically build and attach clean `.zip` and `.tar.gz` Antigravity plugin archives to GitHub Releases on `v*` tags.

### Native MCP Server, Schemas, Security & Showcase
- Added zero-dependency stdio MCP server `scripts/graplica_mcp.py` + `mcp_config.json` exposing `graplica_state_status`, `graplica_parity`, `graplica_contrast`, `graplica_sweep`, and `graplica_listing` directly as typed MCP tools.
- Added `schemas/state.schema.json` and `schemas/brand.schema.json` (JSON Schema Draft 2020-12).
- Added AST-based static security audit (`tests/test_security_mcp.py`) verifying zero dangerous calls (`eval`, `exec`, `shell=True`, `pickle.loads`, `yaml.load`), plus JSONL audit logging (`graplica/audit.log`) in `hooks/pre_deploy_guard.py`.
- Added multilingual negation words (Turkish, Spanish, German, French) to `reviews.py`, dependency license check to `graplica-deploy`, `.github/ISSUE_TEMPLATE/bug_report.md`, and complete `examples/scheduling-app/` showcase.
- Expanded `evals/trigger_cases.json` from 17 to 34 positive and anti-hijacking routing cases (100% honest accuracy).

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
