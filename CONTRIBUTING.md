# Contributing to Graplica

Thank you for contributing to Graplica. Every contribution must preserve our clean-room policy, zero external Python dependencies (Python 3.10+ standard library only), and strict Antigravity compatibility.

## Commit messages

Give each commit a specific subject and a body that explains the problem, what changed for users or maintainers, and how you verified it. Include relevant outcomes and remaining limitations so readers can follow the work from the Git history. For documentation changes, identify the guidance or evidence you checked.

## Local Verification

Before opening a pull request, run all checks from the repository root:

```bash
python -m unittest discover -s tests -v
python scripts/eval_triggers.py
python scripts/graplica.py package --out ./tmp-dist --overwrite
```

## Contribution Rules

1. **Standard library only:** Do not add third-party `pip` dependencies to bundled tools, hooks, or CLI scripts.
2. **No em-dashes (`U+2014`):** Keep ASCII punctuation across Markdown, Python, JSON, TypeScript, and CSV files (enforced by `tests/test_repo.py`).
3. **Scoped skill triggers:** Any new or updated `SKILL.md` must include a clear `"Do not use ..."` negative boundary and pass `scripts/eval_triggers.py` at 100% accuracy without hardcoded router boosts.
4. **Clean-room and privacy:** Never commit proprietary reference screenshots, target source code, or personal data (PII) from user reviews.
5. **Update docs and changelog:** Reflect user-facing changes in `README.md` and `CHANGELOG.md`.
6. **License agreement:** By submitting a pull request, you agree that your contributions will be licensed under the repository's MIT License.

## Routing diagnostics and release acceptance

Run `python scripts/eval_triggers.py --cases evals/diagnostic_cases.json` for implicit requests, overlapping skills and Turkish examples. The score measures the local lexical router. Record real client choices separately when evaluating Antigravity.

Exercise an installed release in Antigravity using a disposable copy of `examples/brand-guard` as the workspace. Confirm the client lists `graplica_sweep` and reports two approvals and one blocking OG title. In a workspace without deploy credentials, exercise the hook using a harmless command containing the sample command string, e.g. `echo "vercel --prod"`. The hook matches command text and should deny this simulated deploy before execution. Correct the OG title and repeat. Record client version, tool result and both hook decisions in release notes. The archive smoke check exercises the same transitions using subprocesses.

For a public demonstration, show the license, heading and OG title before and after the edit. Use demo runs and issue reports as adoption signals.
