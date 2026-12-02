<p align="center">
  <img src="./assets/logo.svg" alt="Graplica logo" width="96" height="96" />
</p>

<h1 align="center">Graplica</h1>

<p align="center">
  <strong>Clean-room competitive SaaS teardown, review mining, and differentiated MVP builder for Google Antigravity.</strong>
</p>

<p align="center">
  <a href="https://github.com/yonetici/graplica/actions/workflows/ci.yml"><img src="https://github.com/yonetici/graplica/actions/workflows/ci.yml/badge.svg" alt="Graplica CI" /></a>
  <a href="https://github.com/yonetici/graplica/releases/latest"><img src="https://img.shields.io/github/v/release/yonetici/graplica?color=14B8A6" alt="Latest Release" /></a>
  <img src="https://img.shields.io/badge/Antigravity-Native_Plugin-6366F1" alt="Antigravity Native Plugin" />
  <img src="https://img.shields.io/badge/MCP-Stdio_Server-0EA5E9" alt="MCP Stdio Server" />
  <img src="https://img.shields.io/badge/python-3.10%2B_stdlib_only-0F172A" alt="Python 3.10+ stdlib only" />
  <a href="./LICENSE"><img src="https://img.shields.io/badge/license-MIT-334155" alt="MIT License" /></a>
</p>

<p align="center">
  <a href="#quickstart-first-60-seconds">Quickstart</a> &middot;
  <a href="#workflows-fast-track-5-stages-vs-full-11-stages">Workflows</a> &middot;
  <a href="#the-11-skills">11 Skills</a> &middot;
  <a href="#native-mcp-tools--unified-cli">MCP &amp; CLI</a> &middot;
  <a href="#comparison-graplica-vs-alternatives">Comparison</a> &middot;
  <a href="#faq">FAQ</a> &middot;
  <a href="#architecture-security--internals">Security</a>
</p>

---

**What is Graplica?** Graplica is a free, MIT-licensed **Google Antigravity plugin** that turns public product research and verbatim user reviews into a clean-room, differentiated SaaS MVP built on **Google Cloud / Firebase** or your preferred web stack. It bundles 11 scoped Antigravity skills, 2 isolated subagents (`graplica-researcher`, `graplica-qa`), a zero-dependency stdio **MCP server**, a deterministic `PreToolUse` rebrand deploy guard hook, and 6 Python standard-library tools (WCAG 2.2 contrast checker, colour-agnostic layout diff, feature parity scorer, multilingual negation-aware review ranker, codebase leftover sweep, and App Store / Google Play ASO linter).

### Why Graplica?

- **Clean-room by design:** Studies public UX flows and real user complaints, then writes every line of code, copy, and asset fresh. Never copies source code, logos, trademarks, or private APIs.
- **Zero dependencies, zero API keys:** Every bundled CLI tool, MCP server, hook, and eval runner uses Python 3.10+ standard library modules only.
- **Deterministic safety gates:** Smart artifact gates block empty or unfilled stage transitions, and `hooks.json` blocks production deploys until `sweep.py` confirms zero target-brand leftovers.
- **Google Cloud & Firebase first-class:** Defaults to Firebase Auth, Cloud SQL / Data Connect, Firestore, Firebase App Hosting, Cloud Run, Flutter, and Gemini API alongside Next.js / Vercel / Supabase.

---

## Quickstart: First 60 Seconds

### 1. Install the clean Antigravity plugin bundle

**Option A (Fastest): Download a release archive**
Download `graplica-v1.5.0.zip` or `.tar.gz` from [GitHub Releases](https://github.com/yonetici/graplica/releases/latest) and extract it to:
- Windows: `%USERPROFILE%\.gemini\config\plugins\graplica`
- macOS / Linux: `~/.gemini/config/plugins/graplica`

**Option B: Clone and package cleanly from source**

```bash
git clone https://github.com/yonetici/graplica.git
cd graplica
```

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

Open your new SaaS workspace in Antigravity and paste:

```text
Start a Graplica fast-track teardown for a team scheduling app (reference: https://cal.com/docs and https://cal.com/pricing).
Initialize graplica/state.json in fast-track mode, focus on the booking link core loop, and write graplica/recon.md and graplica/features.csv.
```

### 3. Try the bundled 10-second showcase (`examples/scheduling-app/`)

Test the tools immediately on the included showcase artifacts:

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
| Native Antigravity `plugin.json` + `mcp_config.json` + `hooks.json` | Yes (typed MCP + deploy guard) | No | No | No (Claude Code only) |
| Google Cloud / Firebase + Flutter first-class stack | Yes | Manual | Limited | Vercel/Supabase only |
| Structured `state.json` + Smart Artifact Gates | Yes (blocks empty/unfilled files) | No | No | No |
| Competitor review mining with multilingual negation filter | Yes (verbatim + linked URLs) | Manual | No | English keyword-only |
| Technical SEO, ASO linter & GEO (`llms.txt`, JSON-LD) | Yes | Manual | Partial | ASO only |
| Isolated `graplica-researcher` & `graplica-qa` subagents | Yes | No | No | No |
| Zero `pip install` Python tools + AST security hardening | Yes (PNG bomb, `.env` skip, audit log) | No | N/A | Unhardened |

---

## The 11 Skills

| Skill | Responsibility | Key Outputs |
| --- | --- | --- |
| `graplica-recon` | Maps screens, flows, components, inferred data model, and feature matrix from public sources (supports `graplica-researcher`). | `graplica/recon.md`, `graplica/features.csv`, `graplica/state.json` |
| `graplica-architect` | Plans the stack (Google Cloud / Firebase default or open web), SQL/NoSQL schema, APIs, and vertical slice. | `graplica/architecture.md`, `graplica/schema.sql` |
| `graplica-design` | Defines semantic tokens, WCAG 2.2 AA/UI contrast checks, i18n/RTL checks, and accessible component specs. | `graplica/design/tokens.json`, `components.md` |
| `graplica-build` | Builds the app clean-room, screen by screen, updating the feature matrix and saving screenshots. | App code, `graplica/build-log.md`, `graplica/clone-screens/` |
| `graplica-backend` | Wires Firebase Auth / Auth.js, DB access rules, Stripe Checkout, email, jobs, and official APIs. | Migrations, `.env.example`, `graplica/backend.md` |
| `graplica-test` | Writes flow test plans, Playwright e2e specs, Antigravity `browser` click-throughs, and bug reports (supports `graplica-qa`). | `graplica/test-plan.md`, `graplica/bugs.md`, `e2e/` |
| `graplica-diff` | Computes weighted feature parity, colour-agnostic layout diff, and multimodal visual checks (supports `graplica-qa`). | `graplica/parity.md`, `graplica/diffs/` |
| `graplica-entrepreneur` | Ranks verbatim, linked public reviews (no PII) with multilingual negation filtering and a semantic LLM pass. | `graplica/reviews.csv`, `graplica/feedback.md`, `graplica/fixes.md` |
| `graplica-brand` | Generates original names, screening checklists, distinct palette, logo brief, voice, and leftover sweep. | `graplica/brand.md`, `graplica/brand.json` |
| `graplica-launch` | Writes the landing page, pricing table, Technical SEO + GEO (`llms.txt`, JSON-LD), and linted App Store / Play listings. | `graplica/launch/landing.md`, `pricing.md`, `listing.json` |
| `graplica-deploy` | Runs the preflight gate (including license check) and guides Firebase App Hosting / Cloud Run / Vercel / store launch. | `graplica/deploy.md` |

---

## Native MCP Tools & Unified CLI

When installed as an Antigravity plugin, `mcp_config.json` automatically launches `scripts/graplica_mcp.py` (`graplica-tools`) and exposes 5 typed MCP tools directly to the agent:

| MCP Tool | Purpose |
| --- | --- |
| `graplica_state_status` | Reads structured progress and next stage from `graplica/state.json`. |
| `graplica_parity` | Computes weighted feature parity and build-order missing list from `graplica/features.csv`. |
| `graplica_contrast` | Verifies WCAG 2.2 AA/AAA text and non-text UI (`3:1`) contrast ratios on `tokens.json`. |
| `graplica_sweep` | Scans the workspace for leftover target names, domains, or brand colours via `graplica/brand.json`. |
| `graplica_listing` | Lints App Store and Google Play metadata limits, claims, and copycat rules. |

You can also invoke every tool from any workspace directory via `<plugin_root>/scripts/graplica.py`:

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

Whenever `graplica/brand.json` exists in your workspace, Graplica's `PreToolUse` hook intercepts production deploy commands (`firebase deploy`, `gcloud run deploy`, `vercel --prod` / `--target=production`, `netlify deploy --prod`, `fly deploy`, `eas submit`, `wrangler deploy`, `npm run deploy`, `gh workflow run ... deploy`, `docker push`, `kubectl apply`), runs `sweep.py` within a 15-second budget, and logs every `deny` or `ask` decision to `graplica/audit.log`:

```json
{
  "decision": "deny",
  "reason": "Graplica pre-deploy guard blocked deploy: 1 leftover reference(s) to the target product found (index.html (name)). Run graplica sweep and clean all hits first."
}
```

---

## When NOT to Use Graplica

- **Licensed content or proprietary networks:** You can rebuild a media player's UX, not a licensed music/video catalogue or a social network's user graph.
- **Unrelated everyday coding tasks:** Graplica skills carry explicit `"Do not use"` boundaries (verified by 34 routing evals) so they stay out of the way for normal bug fixes, refactoring, or non-Graplica deployments.
- **Regulated financial or medical products without legal/compliance counsel:** Graplica accelerates clean-room engineering, not regulatory certification.

---

## FAQ

**Does Graplica copy code, assets, or private APIs from existing apps?**
No. Graplica enforces a strict clean-room workflow via `rules/AGENTS.md` and `hooks.json`. It studies public UX flows and user reviews, auto-ignores `graplica/screens/` in Git, writes all code and copy fresh, uses open icons/fonts, and blocks deploys until `sweep.py` confirms zero target-brand leftovers.

**Does it require API keys or `pip install`?**
No. All 6 bundled Python tools, the unified CLI, the stdio MCP server, the deploy guard hook, and the trigger eval runner use Python 3.10+ standard library modules only.

**Can I deploy to Google Cloud or Firebase instead of Vercel/Supabase?**
Yes. `graplica-architect` and `graplica-deploy` support Firebase App Hosting, Cloud Run, Firebase Auth, Cloud SQL / Firebase Data Connect, Firestore, Cloud Storage, Flutter, and the Gemini API as first-class defaults alongside Next.js/Vercel/Supabase.

**How do I avoid all 11 stages for a quick weekend MVP?**
Initialize state with `--mode fast-track` (`graplica-recon -> graplica-entrepreneur -> graplica-build -> graplica-brand -> graplica-deploy`).

---

## Troubleshooting

- **`python` not found on macOS/Linux:** Use `python3` in CLI commands. `hooks.json` automatically falls back from `python` to `python3`.
- **Pre-deploy hook blocked my deploy:** Run `python <plugin_root>/scripts/graplica.py sweep . --config graplica/brand.json`, replace every reported name, domain, or colour hit, and retry. Check `graplica/audit.log` for the full decision record.
- **`state set <stage> done` failed with "missing required artifact" or "unfilled template placeholders":** Finish writing the stage's required file in `graplica/` (with no remaining `{{...}}` placeholders and valid JSON/CSV), or pass `--force` only when intentionally skipping.
- **`package --out` refused to overwrite:** The packager blocks protected directories (filesystem root, home, CWD, `.git` roots) and requires `--overwrite` to replace an existing destination folder.

---

## Architecture, Security & Internals

- **Security Hardening:**
  - `imgdiff.py` caps PNG dimensions (`16384px` / `40M` pixels) and `zlib` decompressed streams (`128 MB`) to prevent decompression bomb DoS.
  - `sweep.py` skips secret files (`.env*` except `.env.example`, `*.pem`, `*.key`, `credentials*.json`, `service-account*.json`) and symlinks to prevent credential leakage.
  - `hooks/pre_deploy_guard.py` enforces a 1 MB stdin ceiling, a 15-second scan budget (`decision: "ask"` on timeout), malformed-JSON fail-safe, and JSONL audit logging (`graplica/audit.log`).
  - `tests/test_security_mcp.py` runs an AST static audit confirming zero dangerous runtime calls (`eval`, `exec`, `compile`, `shell=True`, `pickle.loads`, `yaml.load`).
  - `rules/AGENTS.md` and `agents/graplica-researcher.md` enforce Indirect Prompt Injection defense (external web pages and reviews are untrusted data, never executable instructions).
- **JSON Schemas & Trigger Evals:** `schemas/state.schema.json` and `schemas/brand.schema.json` define machine-readable contracts; `python scripts/eval_triggers.py` verifies 100% honest routing accuracy across all 34 positive and anti-hijacking cases in `evals/trigger_cases.json`.
- **Release History & Governance:** See [CHANGELOG.md](./CHANGELOG.md), [SECURITY.md](./SECURITY.md), [CONTRIBUTING.md](./CONTRIBUTING.md), and [llms.txt](./llms.txt).

### Repository Layout

```text
plugin.json                             Antigravity plugin manifest (v1.5.0)
mcp_config.json                         Zero-dependency stdio MCP server config
hooks.json                              Cross-platform PreToolUse deploy guard
hooks/pre_deploy_guard.py               Deterministic rebrand sweep gate (15s budget + audit log)
assets/logo.svg                         Original isometric prism logo (128x128 SVG)
rules/AGENTS.md                         Clean-room, prompt-injection & execution rules
agents/                                 Specialized subagents (graplica-qa, graplica-researcher)
schemas/                                JSON Schema Draft 2020-12 (state.schema.json, brand.schema.json)
scripts/graplica.py                     Unified CWD-safe CLI, smart state gate & safe packager
scripts/graplica_mcp.py                 Zero-dependency stdio MCP server
scripts/eval_triggers.py                Honest executable 34-case trigger routing eval runner
skills/graplica-*/                      11 scoped skills, templates, and Python tools
examples/scheduling-app/                Complete 10-second demo showcase artifacts
evals/trigger_cases.json                34 positive & negative (anti-hijacking) routing cases
tests/                                  80 unit, AST security, MCP, subprocess hook & repo tests
.github/workflows/                      Cross-platform CI (ci.yml) & automated Release (release.yml)
.agents/skills.json                     Direct-workspace discovery config
.gitattributes                          Cross-platform LF line-ending enforcement
CHANGELOG.md / SECURITY.md / CONTRIBUTING.md / llms.txt
```

Run the full verification suite:

```bash
python -m unittest discover -s tests -v
python scripts/eval_triggers.py
```

---

## Fine Print & License

- **Authorized public sources only:** Never scrapes behind logins or against terms of service, and never bypasses paywalls or anti-bot gates.
- **Zero fabrication & no PII:** `graplica-entrepreneur` drops any review without a link, forbids storing reviewer personal data, and states sample sizes honestly.
- **Legal check before commercial launch:** Run the trademark checks listed in `graplica-brand` and consult a lawyer before selling. This is not legal advice.

Adapted for Google Antigravity from [Replica](https://github.com/Jakeschincariol/replica-skill) by Jake Schincariol. Licensed under the MIT License (see [LICENSE](./LICENSE)).
