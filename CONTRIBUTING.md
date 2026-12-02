# Contributing to Graplica

Thank you for contributing to Graplica. Every contribution must preserve our clean-room policy, zero external Python dependencies (Python 3.8+ standard library only), and strict Antigravity compatibility.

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
