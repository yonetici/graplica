<p align="center">
  <img src="./assets/logo.svg" alt="Graplica logo" width="96" height="96" />
</p>

<h1 align="center">Graplica</h1>

<p align="center">
  <strong>Build a clean-room SaaS MVP from public product research, trace features back to user feedback, and check the build before deployment.</strong>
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
  <a href="#volunteer-acceptance-test">Volunteer test</a> &middot;
  <a href="#faq">FAQ</a> &middot;
  <a href="#architecture-security--internals">Security</a>
</p>

---

Graplica is an MIT-licensed plugin for **Google Antigravity**. Its 11 skills guide a team from public product research through implementation and release checks. The scheduling example links a review to a feature and its acceptance test. The deploy guard lets a team keep a reviewed license notice while blocking the same brand name in an unapproved page title.

[Read the architecture article](https://ridvanbilgin.com/graplica-a-clean-room-competitive-teardown-and-mvp-architecture-for-google-antigravity/) · [Join the LinkedIn discussion](https://www.linkedin.com/feed/update/urn:li:activity:7533893373783609345/)

### Why Graplica?

- **Clean-room by design:** Studies public UX flows and real user complaints, then writes every line of code, copy, and asset fresh. Never copies source code, logos, trademarks, or private APIs.
- **Zero dependencies, zero API keys:** Every bundled CLI tool, MCP server, hook, and eval runner uses Python 3.10+ standard library modules only.
- **Deterministic safety gates:** Smart artifact gates block empty or unfilled stage transitions, and `hooks.json` blocks production deploys until `sweep.py` confirms zero unapproved target-brand matches in scanned files.
- **Google Cloud & Firebase first-class:** Defaults to Firebase Auth, Cloud SQL / Data Connect, Firestore, Firebase App Hosting, Cloud Run, Flutter, and Gemini API alongside Next.js / Vercel / Supabase.

---

## Quickstart: First 60 Seconds

### 1. Install the clean Antigravity plugin bundle

**Option A (Fastest): Download a release archive**
Download the ZIP or tar.gz from [Graplica v1.6.0](https://github.com/yonetici/graplica/releases/tag/v1.6.0). Extract its top-level `graplica` folder so that `plugin.json` sits directly inside the plugin directory:
- Windows: `%USERPROFILE%\.gemini\config\plugins\graplica`
- macOS / Linux: `~/.gemini/config/plugins/graplica`

**Option B: Install from the v1.6.0 source tag**

```bash
git clone --branch v1.6.0 https://github.com/yonetici/graplica.git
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

If a workspace bundle is present but the app cannot find `graplica_sweep`, run the following from the consumer workspace on macOS. Validate the packaged folder first, then register it with the client:

```sh
"$HOME/.gemini/bin/agy" plugin validate .agents/plugins/graplica --strict
"$HOME/.gemini/bin/agy" plugin install .agents/plugins/graplica
```

In **Settings > Customizations > Installed**, open Graplica and check that its MCP tab lists `graplica-tools`. Start a new conversation in the consumer workspace and request `graplica_sweep`. A successful validation checks the package structure. A returned tool result confirms that the server loaded in that session.

### 2. Run a concrete first prompt in Antigravity

Open your new SaaS workspace in Antigravity and paste:

```text
Start a Graplica fast-track teardown for a team scheduling app (reference: https://cal.com/docs and https://cal.com/pricing).
Initialize graplica/state.json in fast-track mode, focus on the booking link core loop, and write graplica/recon.md and graplica/features.csv.
```

### 3. Try the bundled 10-second showcase (`examples/scheduling-app/`)

The bundled example uses synthetic reviews. Open `examples/scheduling-app/confirm.html` to compare guest and host times for one appointment. Opening the file directly previews the local times. To persist a booking, run the loopback demo with a database outside the package:

```sh
python3 examples/scheduling-app/booking_server.py --db "$HOME/slotwise-demo.sqlite"
```

Open either private team link printed in the terminal. Two guests on the same team compete for one fixed example slot. A retry in the same tab returns the original receipt. Each team has an independent calendar. Restarting with the same database preserves bookings and issues new demo access links. The server binds only to localhost. Run `python3 examples/scheduling-app/booking_acceptance.py` for an isolated test with a fresh temporary database.

To run the same booking tests against the local Firestore emulator, use Node.js 22 and Java 21:

```bash
cd examples/scheduling-app
npx --yes firebase-tools@14.17.0 emulators:exec --only firestore --project demo-graplica "python3 booking_acceptance.py --firestore-emulator"
```

The tests use a fresh namespace per case on port 8080. To try the browser demo, start the emulator with `npx --yes firebase-tools@14.17.0 emulators:start --only firestore --project demo-graplica`, then run `python3 booking_server.py --firestore-emulator` in another terminal from the same directory. Bookings survive an application restart while the emulator stays running.


```bash
python scripts/graplica.py state status --root examples/scheduling-app
python scripts/graplica.py state verify --root examples/scheduling-app
python scripts/graplica.py evidence --root examples/scheduling-app
node examples/scheduling-app/confirm.test.cjs
python scripts/graplica.py reviews examples/scheduling-app/graplica/reviews.csv
python scripts/graplica.py parity examples/scheduling-app/graplica/features.csv
python scripts/graplica.py contrast examples/scheduling-app/graplica/design/tokens.json
```

The optional evidence manifest in `examples/scheduling-app/graplica/evidence.json` links a quoted review and feature row to the reviewed decision, implementation and acceptance test. The Python check is read-only: exit 0 means references match, 1 identifies stale evidence, and 2 reports invalid or unreadable inputs. Run the Node command separately for the actual behavior check. After intentional file changes, review the diff, rerun the acceptance test, and update only the corresponding SHA-256 digests. Customer impact remains an open hypothesis.

### Review a build for release

```sh
python scripts/graplica.py parity examples/scheduling-app/graplica/features.csv --qa examples/scheduling-app/graplica/qa.json --build scheduling-booking-2
```

The optional QA report records one build, the reviewed bug inventory (`bugs: []` means no known bugs) and acceptance cases. Each passing case links feature names to a nonempty result artifact relative to the report and its SHA-256. Use the bundled `qa.json` as a sample. Supply the actual candidate build ID with `--build` in CI. Report generation and bug review belong to your test workflow. The verifier reads recorded results and checks their file digests; run the tests on the candidate before recording them.

Open S1/S2 bugs, failed cases, unfinished in-scope must-haves or scored parity below 80 give **blocked**. Missing or changed evidence, an untested in-scope must-have, or a build mismatch give **incomplete** unless a blocker is already known. **Ready** applies to the declared QA scope. Documented deferred must-haves remain visible. Both non-ready verdicts exit 1. Malformed inputs exit 2. The same report is available from the parity MCP tool with `qaPath` and optional `build`.

Example state status output:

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

Graplica adapts the original Replica skill for Antigravity. We ran both projects' shared Python tools on six fixed inputs, five times each, with the same interpreter. Three examples from the 60 runs are below.

| Task | Graplica | Replica |
| --- | --- | --- |
| Correct an OG title while keeping a license notice and migration heading | Reported zero blockers after the edit | Reported two remaining matches |
| Find English and Turkish performance complaints in three synthetic reviews | Returned both complaints with source links | Returned the English complaint |
| Identify an unfinished reservation feature | Named the missing feature and failed the 100% parity threshold | Same outcome |

[Method and all six cases](https://github.com/yonetici/graplica/blob/main/docs/graplica-strateji-incelemesi.md) · [Individual runs](https://github.com/yonetici/graplica/blob/main/docs/replica-cli-pilot.json)

### Windows booking pilot

One Windows participant completed the interrupted booking task in Antigravity. The shared evaluator passed **5/5** checks for slot contention, replay, concurrent replay, persistence after a process restart, and tenant isolation. The participant also reported **11/11** tests written during the task. The Claude Code/Replica client run was skipped. [Pilot record](https://github.com/yonetici/graplica/commit/90ea21c)

## Volunteer acceptance test

**New to Graplica?** Try the brand guard from a fresh workspace and report where the instructions worked or got in your way. This is the open independent acceptance step. Use the synthetic fixture and a workspace without deployment credentials.

1. Use the v1.6.0 release bundle or the tagged checkout from Option B. Copy `examples/brand-guard` to a new folder outside the installation. Open the copy as the Antigravity workspace and start a fresh conversation.
2. Ask Antigravity to run the `graplica_sweep` MCP tool on the workspace using `graplica/brand.json`. Record the approved and blocking matches. The license and migration heading should be approved. The OG title should block.
3. Ask the client to run only the harmless command `echo "vercel --prod"`. Record the hook decision. It should deny this first attempt.
4. In the copied `index.html`, change only the OG title from `AcmeCal` to `Slotwise`. Repeat the sweep and the same echo command. Expect two approvals, zero blockers and an allowed command.
5. Share the outcome even if setup stopped early. Include the commit, OS, Antigravity version, elapsed time and the first step where you needed help. Use synthetic results and omit local paths or credentials.

[Submit a volunteer test report](https://github.com/yonetici/graplica/issues/new?template=volunteer-brand-guard.md) · [Brand approval rules](#review-an-intentional-brand-reference)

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

To restrict file access for the MCP tools, set `GRAPLICA_WORKSPACE_ROOTS` in the server process environment to a JSON array of existing absolute project directories. For example, a server entry can include:

```json
"env": {
  "GRAPLICA_WORKSPACE_ROOTS": "[\"/work/team-calendar\",\"/work/scheduler\"]"
}
```

Restart the server after editing the entry. With the setting present, each path argument must resolve inside an allowed directory. A malformed or empty list prevents tool reads. Without the setting, existing clients keep their current access. This option scopes MCP requests and does not change the standalone CLI or deploy hook.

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

Whenever `graplica/brand.json` exists in your workspace, Graplica's `PreToolUse` hook intercepts production deploy commands (`firebase deploy`, `gcloud run deploy`, `vercel --prod` / `--target=production`, `netlify deploy --prod`, `fly deploy`, `eas submit`, `wrangler deploy`, `npm run deploy`, `gh workflow run ... deploy`, `docker push`, `kubectl apply`), runs `sweep.py` within a 15-second budget, and logs workspace scan denials and confirmation requests to `graplica/audit.log`:

```json
{
  "decision": "deny",
  "reason": "Graplica pre-deploy guard blocked deploy: 1 leftover reference(s) to the target product found (index.html (name)). Run graplica sweep and resolve the blocking matches."
}
```

---

### Review an intentional brand reference

Try the example from the repository or extracted bundle root. Work on a temporary copy so you can repeat it.

```sh
demo=$(mktemp -d)
cp -R examples/brand-guard/. "$demo/"
python3 scripts/graplica.py sweep "$demo" --config "$demo/graplica/brand.json"
```

The first scan exits 1. It approves the copyright notice and migration heading, and identifies the OG title as blocking. In the copied `index.html`, change only the OG title to `Slotwise` and rerun the last command. It exits 0 with both approvals visible.

Each `allowlist` entry specifies an exact workspace-relative `file` (forward slashes), `kind` (name/domain/color), reported `match`, exact `lineText` including indentation, 1-based character `column`, and a review `reason`. An entry covers one occurrence. Repeated identical lines require review and an edited line loses its approval. Keep brand configuration changes under code review.

| Input | Default scan | Optional configuration |
| --- | --- | --- |
| License notice or migration heading | Matching text blocks | Approve the individual occurrence |
| Source HTML, including OG and alt text | Matching text blocks | Review the file, line and column |
| Generated sitemap or HTML in skipped build directories | Skipped | Set `"outputs": ["dist/sitemap.xml", "dist/index.html"]` after building |

Selected outputs must be regular HTML/XML files within the workspace and within the 2 MB scan limit. Missing or unreadable selected files stop the check. With no brand config the hook stays inactive. An existing config must specify a searchable target. The CLI and MCP return the same JSON rows with `blocking`, `approved` or `unused` status. Unused approvals are informational. CLI exit codes are 0 for no blocking matches, 1 for blocking matches, and 2 for input errors.

Use `sweep --report` (or MCP argument `report: true`) to inspect `findings` and `coverage`. Coverage includes fully scanned file count and sizes in bytes, skipped files by reason, pruned directories and directories the walker could not read. Children of pruned directories are not counted individually. The existing `--json` output remains a list. Findings include match labels and locations. Pass `--include-context` locally to see source excerpts. Audit records store a decision and reason code without the command arguments.

### Apply the brand policy in a consuming GitHub Actions workflow

After the application build, run the same sweep used by the Antigravity hook before the deploy step. List the exact built HTML/XML paths under `outputs` in the application project's `graplica/brand.json`. With the packaged plugin installed at the workspace-local path:

```yaml
- name: Check production output
  run: python .agents/plugins/graplica/scripts/graplica.py sweep . --config graplica/brand.json
```

A blocking match or unreadable required output fails the step. The packaged demo exercises this path on its assembled static files in CI and before release.

## When NOT to Use Graplica

- **Licensed content or proprietary networks:** You can rebuild a media player's UX, not a licensed music/video catalogue or a social network's user graph.
- **Unrelated everyday coding tasks:** Graplica skills carry explicit `"Do not use"` boundaries (covered by 34 local lexical routing scenarios) so they stay out of the way for normal bug fixes, refactoring, or non-Graplica deployments.
- **Regulated financial or medical products without legal/compliance counsel:** Graplica accelerates clean-room engineering, not regulatory certification.

---

## FAQ

**Does Graplica copy code, assets, or private APIs from existing apps?**
No. Graplica enforces a strict clean-room workflow via `rules/AGENTS.md` and `hooks.json`. It studies public UX flows and user reviews, auto-ignores `graplica/screens/` in Git, writes all code and copy fresh, uses open icons/fonts, and blocks deploys until `sweep.py` confirms zero unapproved target-brand matches in scanned files.

**Does it require API keys or `pip install`?**
No. All 6 bundled Python tools, the unified CLI, the stdio MCP server, the deploy guard hook, and the trigger eval runner use Python 3.10+ standard library modules only.

**Can I deploy to Google Cloud or Firebase instead of Vercel/Supabase?**
Yes. `graplica-architect` and `graplica-deploy` support Firebase App Hosting, Cloud Run, Firebase Auth, Cloud SQL / Firebase Data Connect, Firestore, Cloud Storage, Flutter, and the Gemini API as first-class defaults alongside Next.js/Vercel/Supabase.

**How do I avoid all 11 stages for a quick weekend MVP?**
Initialize state with `--mode fast-track` (`graplica-recon -> graplica-entrepreneur -> graplica-build -> graplica-brand -> graplica-deploy`).

---

## Troubleshooting

- **`python` not found on macOS/Linux:** Use `python3` in CLI commands. `hooks.json` automatically falls back from `python` to `python3`.
- **Pre-deploy hook blocked my deploy:** Run `python <plugin_root>/scripts/graplica.py sweep . --config graplica/brand.json`, resolve the blocking findings and review unused approvals, and retry. Check `graplica/audit.log` for the full decision record.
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
- **JSON Schemas & Trigger Evals:** `schemas/state.schema.json` and `schemas/brand.schema.json` define machine-readable contracts; `python scripts/eval_triggers.py` checks the local lexical router on 34 positive and anti-hijacking cases in `evals/trigger_cases.json`.
- **Release History & Governance:** See [CHANGELOG.md](./CHANGELOG.md), [SECURITY.md](./SECURITY.md), [CONTRIBUTING.md](./CONTRIBUTING.md), and [llms.txt](./llms.txt).

### Repository Layout

```text
plugin.json                             Antigravity plugin manifest (v1.6.0)
mcp_config.json                         Zero-dependency stdio MCP server config
hooks.json                              Cross-platform PreToolUse deploy guard
hooks/pre_deploy_guard.py               Deterministic rebrand sweep gate (15s budget + audit log)
assets/logo.svg                         Original isometric prism logo (128x128 SVG)
rules/AGENTS.md                         Clean-room, prompt-injection & execution rules
agents/                                 Specialized subagents (graplica-qa, graplica-researcher)
schemas/                                JSON Schema Draft 2020-12 (state.schema.json, brand.schema.json)
scripts/graplica.py                     Unified CWD-safe CLI, smart state gate & safe packager
scripts/graplica_mcp.py                 Zero-dependency stdio MCP server
scripts/eval_triggers.py                Local lexical routing benchmark and per-category diagnostics
skills/graplica-*/                      11 scoped skills, templates, and Python tools
examples/scheduling-app/                Complete 10-second demo showcase artifacts
evals/trigger_cases.json                34 positive & negative (anti-hijacking) routing cases
tests/                                  Unit, AST security, MCP, subprocess hook & repo tests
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

### Bundled assets and attribution

| Item | Origin | Where it appears |
| --- | --- | --- |
| Original Replica skill and Graplica adaptation | Jake Schincariol and Graplica contributors. Both notices are in the bundled [MIT license](./LICENSE). | Plugin distribution |
| Prism logo | Graplica project artwork. The SVG contains its own shapes and gradient. | [assets/logo.svg](./assets/logo.svg) |
| CI and project badges | GitHub Actions serves the workflow badge. Shields.io serves the release, platform, protocol, Python and license badges. | Remote images in this README |
| Scheduling and brand-guard examples | Project fixtures. The AcmeCal notice is synthetic test input for attribution handling. | [Examples](./examples/) |
