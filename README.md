<p align="center">
  <img src="./assets/logo.svg" alt="Graplica logo" width="96" height="96" />
</p>

# Graplica

![Graplica CI](https://github.com/yonetici/graplica/actions/workflows/ci.yml/badge.svg)
![Antigravity Plugin](https://img.shields.io/badge/Antigravity-Native_Plugin-6366F1)
![Version](https://img.shields.io/badge/version-1.5.0-14B8A6)
![Python](https://img.shields.io/badge/python-3.10%2B_stdlib_only-0F172A)
![License](https://img.shields.io/badge/license-MIT-334155)

**What is Graplica?** Graplica is a free, MIT-licensed **Google Antigravity plugin** for clean-room competitive SaaS teardowns, competitor review analysis, and differentiated MVP builds. It combines 11 scoped Antigravity skills, 2 isolated subagents, a deterministic `PreToolUse` rebrand safety hook, and 6 zero-dependency Python tools (WCAG contrast checker, colour-agnostic layout diff, feature parity scorer, negation-aware review ranker, codebase leftover sweep, and App Store / Google Play ASO linter).

> **Clean-room by design:** Graplica rebuilds public workflows and fixes unmet user pain points, never what another product owns. No source code, logos, trademarks, copy, or private APIs are ever copied.

## Table of Contents

- [Quickstart: First 60 Seconds](#quickstart-first-60-seconds)
- [Workflows: Fast-Track (5 Stages) vs Full (11 Stages)](#workflows-fast-track-5-stages-vs-full-11-stages)
- [Comparison: Graplica vs Alternatives](#comparison-graplica-vs-alternatives)
- [The 11 Skills](#the-11-skills)
- [Unified CLI, Smart Artifact Gates & Pre-Deploy Hook](#unified-cli-smart-artifact-gates--pre-deploy-hook)
- [When NOT to Use Graplica](#when-not-to-use-graplica)
- [FAQ](#faq)
- [Troubleshooting](#troubleshooting)
- [Architecture, Security & Internals](#architecture-security--internals)
- [Fine Print & License](#fine-print--license)

---

## Quickstart: First 60 Seconds

### 1. Install the clean Antigravity plugin bundle

Use the built-in packager so only runtime plugin files (excluding `tests/`, `evals/`, and `.agents/`) are copied into Antigravity:

**Windows (PowerShell):**
```powershell
python scripts/graplica.py package --out "$env:USERPROFILE\.gemini\config\plugins\graplica" --overwrite
```

**macOS / Linux:**
```bash
python3 scripts/graplica.py package --out ~/.gemini/config/plugins/graplica --overwrite
```

*(For a Git-shared project plugin, target `<your-project>/.agents/plugins/graplica`. Or open this repository directly as an Antigravity workspace; `.agents/skills.json` discovers all 11 skills automatically.)*

### 2. Run a concrete first prompt in Antigravity

Open your new SaaS workspace in Antigravity and paste a concrete prompt like this scheduling app example:

```text
Start a Graplica fast-track teardown for a team scheduling app (reference: https://cal.com/docs and https://cal.com/pricing).
Initialize graplica/state.json in fast-track mode, focus on the booking link core loop, and write graplica/recon.md and graplica/features.csv.
```

### 3. Try the bundled 10-second showcase (`examples/scheduling-app/`)

```bash
python scripts/graplica.py state status --root examples/scheduling-app
python scripts/graplica.py parity examples/scheduling-app/graplica/features.csv
python scripts/graplica.py contrast examples/scheduling-app/graplica/design/tokens.json
```

Example output:

```text
Graplica (fast-track mode): AcmeCal Scheduling  [4/5 done]
  graplica-recon           done
  graplica-entrepreneur    done
  graplica-build           done
  graplica-brand           done
  graplica-deploy          pending
Next: graplica-deploy
```

---

## Workflows: Fast-Track (5 Stages) vs Full (11 Stages)

```mermaid
flowchart LR
  subgraph FT["Fast-Track MVP (Weekend Build)"]
    direction LR
    R1[graplica-recon] --> E1[graplica-entrepreneur] --> B1[graplica-build] --> BR1[graplica-brand] --> D1[graplica-deploy]
  end
  subgraph FULL["Full Production Pipeline (11 Stages)"]
    direction LR
    R2[recon] --> A2[architect] --> DS2[design] --> B2[build] --> BE2[backend] --> T2[test] --> DF2[diff] --> E2[entrepreneur] --> BR2[brand] --> L2[launch] --> D2[deploy]
  end
```

---

## Comparison: Graplica vs Alternatives

| Capability | Graplica (Antigravity Plugin) | Manual Rebuild | No-Code Builders | Legacy Claude Replica |
| --- | --- | --- | --- | --- |
| Native Antigravity `plugin.json` + `hooks.json` | Yes (deterministic deploy guard) | No | No | No (Claude Code only) |
| Google Cloud / Firebase + Flutter first-class stack | Yes | Manual | Limited | Vercel/Supabase only |
| Structured `state.json` + Smart Artifact Gates | Yes (blocks empty/unfilled files) | No | No | No |
| Competitor review mining with negation filter | Yes (verbatim + linked URLs) | Manual | No | Keyword-only |
| Technical SEO, ASO linter & GEO (`llms.txt`) | Yes | Manual | Partial | ASO only |
| Isolated `graplica-researcher` & `graplica-qa` subagents | Yes | No | No | No |
| Zero `pip install` Python tools + security hardening | Yes (PNG bomb & `.env` guards) | No | N/A | Unhardened |

---

## The 11 Skills

| Skill | Responsibility | Key Outputs |
| --- | --- | --- |
| `graplica-recon` | Maps screens, flows, components, inferred data model, and feature matrix from public sources (supports `graplica-researcher`). | `graplica/recon.md`, `graplica/features.csv`, `graplica/state.json` |
| `graplica-architect` | Plans the stack (Google Cloud / Firebase default or open web), SQL/NoSQL schema, APIs, and vertical slice. | `graplica/architecture.md`, `graplica/schema.sql` |
| `graplica-design` | Defines semantic tokens, WCAG AA contrast checks, and accessible component specs with original assets. | `graplica/design/tokens.json`, `components.md` |
| `graplica-build` | Builds the app clean-room, screen by screen, updating the feature matrix and saving screenshots. | App code, `graplica/build-log.md`, `graplica/clone-screens/` |
| `graplica-backend` | Wires Firebase Auth / Auth.js, DB access rules, Stripe Checkout, email, jobs, and official APIs. | Migrations, `.env.example`, `graplica/backend.md` |
| `graplica-test` | Writes flow test plans, Playwright e2e specs, Antigravity `browser` click-throughs, and bug reports (supports `graplica-qa`). | `graplica/test-plan.md`, `graplica/bugs.md`, `e2e/` |
| `graplica-diff` | Computes weighted feature parity, colour-agnostic layout diff, and multimodal visual checks (supports `graplica-qa`). | `graplica/parity.md`, `graplica/diffs/` |
| `graplica-entrepreneur` | Ranks verbatim, linked public reviews with negation filtering and a semantic LLM pass for positioning angles. | `graplica/reviews.csv`, `graplica/feedback.md`, `graplica/fixes.md` |
| `graplica-brand` | Generates original names, screening checklists, distinct palette, logo brief, voice, and leftover sweep. | `graplica/brand.md`, `graplica/brand.json` |
| `graplica-launch` | Writes the landing page, pricing table, Technical SEO + GEO (`llms.txt`, JSON-LD), and linted App Store / Play listings. | `graplica/launch/landing.md`, `pricing.md`, `listing.json` |
| `graplica-deploy` | Runs the preflight gate and guides Firebase App Hosting / Cloud Run / Vercel / mobile store launch. | `graplica/deploy.md` |

---

## Unified CLI, Smart Artifact Gates & Pre-Deploy Hook

Run every tool from any workspace directory via `<plugin_root>/scripts/graplica.py`:

```bash
python <plugin_root>/scripts/graplica.py state init --app "Scheduling App" --mode fast-track
python <plugin_root>/scripts/graplica.py state set graplica-recon done
python <plugin_root>/scripts/graplica.py contrast graplica/design/tokens.json
python <plugin_root>/scripts/graplica.py parity graplica/features.csv
python <plugin_root>/scripts/graplica.py imgdiff graplica/screens/S07.png graplica/clone-screens/S07.png --out graplica/diffs/S07.png
python <plugin_root>/scripts/graplica.py reviews graplica/reviews.csv --out graplica/feedback.md
python <plugin_root>/scripts/graplica.py sweep . --config graplica/brand.json
python <plugin_root>/scripts/graplica.py listing graplica/launch/listing.json
```

### Automatic Pre-Deploy Guard (`hooks.json`)

Whenever `graplica/brand.json` exists in your workspace, Graplica's `PreToolUse` hook intercepts production deploy commands (`firebase deploy`, `gcloud run deploy`, `vercel --prod` / `--target=production`, `netlify deploy --prod`, `fly deploy`, `eas submit`, `wrangler deploy`, `npm run deploy`, `gh workflow run ... deploy`, `docker push`, `kubectl apply`) and runs `sweep.py`:

```json
{
  "decision": "deny",
  "reason": "Graplica pre-deploy guard blocked deploy: 1 leftover reference(s) to the target product found (index.html (name)). Run graplica sweep and clean all hits first."
}
```

---

## When NOT to Use Graplica

- **Licensed content or proprietary networks:** You can rebuild a media player's UX, not a licensed music/video catalogue or a social network's user graph.
- **Unrelated everyday coding tasks:** Graplica skills carry explicit `"Do not use"` boundaries so they stay out of the way for normal bug fixes, refactoring, or non-Graplica deployments.
- **Regulated financial or medical products without legal/compliance counsel:** Graplica accelerates clean-room engineering, not regulatory certification.

---

## FAQ

**Does Graplica copy code, assets, or private APIs from existing apps?**
No. Graplica enforces a strict clean-room workflow via `rules/AGENTS.md` and `hooks.json`. It studies public UX flows and user reviews, writes all code and copy fresh, uses open icons/fonts, and blocks deploys until `sweep.py` confirms zero target-brand leftovers.

**Does it require API keys or `pip install`?**
No. All 6 bundled Python tools, the CLI, the deploy guard hook, and the trigger eval runner use Python 3.8+ standard library modules only.

**Can I deploy to Google Cloud or Firebase instead of Vercel/Supabase?**
Yes. `graplica-architect` and `graplica-deploy` support Firebase App Hosting, Cloud Run, Firebase Auth, Cloud SQL / Firebase Data Connect, Firestore, Cloud Storage, Flutter, and the Gemini API as first-class defaults alongside Next.js/Vercel/Supabase.

**How do I avoid all 11 stages for a quick weekend MVP?**
Initialize state with `--mode fast-track` (`graplica-recon -> graplica-entrepreneur -> graplica-build -> graplica-brand -> graplica-deploy`).

---

## Troubleshooting

- **`python` not found on macOS/Linux:** Use `python3` in CLI commands. `hooks.json` automatically falls back from `python` to `python3`.
- **Pre-deploy hook blocked my deploy:** Run `python <plugin_root>/scripts/graplica.py sweep . --config graplica/brand.json`, replace every reported name, domain, or colour hit, and retry.
- **`state set <stage> done` failed with "missing required artifact" or "unfilled template placeholders":** Finish writing the stage's required file in `graplica/` (with no remaining `{{...}}` placeholders and valid JSON/CSV), or pass `--force` only when intentionally skipping.
- **`package --out` refused to overwrite:** The packager blocks protected directories (filesystem root, home, CWD, `.git` roots) and requires `--overwrite` to replace an existing destination folder.

---

## Architecture, Security & Internals

- **Security Hardening:**
  - `imgdiff.py` caps PNG dimensions (`16384px` / `40M` pixels) and `zlib` decompressed streams (`128 MB`) to prevent decompression bomb DoS.
  - `sweep.py` skips secret files (`.env*` except `.env.example`, `*.pem`, `*.key`, `credentials*.json`, `service-account*.json`) and symlinks to prevent credential leakage.
  - `hooks/pre_deploy_guard.py` enforces a 1 MB stdin ceiling and asks for manual confirmation (`"decision": "ask"`) on malformed JSON payloads.
  - `rules/AGENTS.md` and `agents/graplica-researcher.md` enforce Indirect Prompt Injection defense (external web pages and reviews are untrusted data, never executable instructions).
- **Native Stdio MCP Server (`mcp_config.json` + `scripts/graplica_mcp.py`):** Exposes `graplica_state_status`, `graplica_parity`, `graplica_contrast`, `graplica_sweep`, and `graplica_listing` directly as typed MCP tools with zero `pip install`.
- **JSON Schemas & Audit Trail:** `schemas/state.schema.json` and `schemas/brand.schema.json` define machine-readable contracts; `hooks/pre_deploy_guard.py` logs every `deny`/`ask` decision to `graplica/audit.log` (JSONL).
- **Executable Trigger Routing Evals:** Run `python scripts/eval_triggers.py` to verify 100% honest routing accuracy across all 34 positive and anti-hijacking cases in `evals/trigger_cases.json`.
- **Release History & Governance:** See [CHANGELOG.md](./CHANGELOG.md), [SECURITY.md](./SECURITY.md), [CONTRIBUTING.md](./CONTRIBUTING.md), and [llms.txt](./llms.txt).

### Repository Layout

```text
plugin.json                             Antigravity plugin manifest (v1.4.0)
CHANGELOG.md                            Release history
SECURITY.md                             Security controls and disclosure policy
CONTRIBUTING.md                         Contributor rules and verification commands
llms.txt                                AI search and agent discovery summary
.github/workflows/ci.yml                Cross-platform CI matrix (Ubuntu/macOS/Windows)
hooks.json                              Cross-platform PreToolUse deploy guard
hooks/pre_deploy_guard.py               Deterministic rebrand sweep gate (15s budget)
assets/logo.svg                         Original isometric prism logo (128x128 SVG)
rules/AGENTS.md                         Clean-room, prompt-injection & execution rules
agents/                                 Specialized subagents (graplica-qa, graplica-researcher)
scripts/graplica.py                     Unified CWD-safe CLI, smart state gate & safe packager
scripts/eval_triggers.py                Honest executable trigger routing eval runner
skills/graplica-*/                      11 scoped skills, templates, and Python tools
evals/trigger_cases.json                Positive & negative (anti-hijacking) routing dataset
tests/                                  Unit, security, subprocess hook, CLI, eval, and repo tests
.agents/skills.json                     Direct-workspace discovery config
```

Run the full verification suite:

```bash
python -m unittest discover -s tests -v
python scripts/eval_triggers.py
```

---

## Fine Print & License

- **Authorized public sources only:** Never scrapes behind logins or against terms of service, and never bypasses paywalls or anti-bot gates.
- **Zero fabrication:** `graplica-entrepreneur` drops any review without a link and states sample sizes honestly.
- **Legal check before commercial launch:** Run the trademark checks listed in `graplica-brand` and consult a lawyer before selling. This is not legal advice.

Adapted for Google Antigravity from [Replica](https://github.com/Jakeschincariol/replica-skill) by Jake Schincariol. Licensed under the MIT License (see `LICENSE`).
