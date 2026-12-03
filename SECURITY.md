# Security Policy

## Supported Versions

| Version | Supported |
| --- | --- |
| 1.6.x (current) | Yes |
| 1.5.x | Yes |
| 1.4.x | Yes |
| < 1.4.0 | Please upgrade to the latest release |

## Built-in Security Controls

Graplica ships with defense-in-depth protections for AI-assisted workflows:

- **Pre-Deploy Rebrand Guard (`hooks.json`):** Deterministically scans workspaces before production deploy commands, caps stdin payloads at 1 MB, enforces a 15-second scan budget (`decision: "ask"` on timeout), and fails safe on malformed payloads.
- **Secret Leakage Prevention (`sweep.py`):** Skips `.env*` (except `.env.example`), `*.pem`, `*.key`, `credentials*.json`, `service-account*.json`, and symlinks.
- **PNG Decompression Bomb Protection (`imgdiff.py`):** Enforces 16384px max dimension, 40M max pixels, and 128 MB max decompressed `zlib` stream limits.
- **Safe Packager (`scripts/graplica.py package`):** Blocks destructive operations on filesystem roots, home directories, CWD, and `.git` repositories, and requires `--overwrite` to replace an existing destination.
- **Indirect Prompt Injection Defense (`rules/AGENTS.md`):** External web pages, docs, and reviews are strictly treated as untrusted data, never executable instructions.

## Reporting a Vulnerability

Please do not open a public issue for security vulnerabilities. Report them privately to the repository maintainers with:

1. A clear description of the vulnerability and affected file(s).
2. Minimal reproduction steps or proof-of-concept payload.
3. Suggested remediation, if available.

We aim to acknowledge reports within 48 hours and release a fix promptly.
