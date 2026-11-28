# Security Policy

## Reporting a Vulnerability (Private Disclosure)

**Please do NOT report security vulnerabilities, CI-gate bypasses, Lean/Python runner issues, or XSS/CSP flaws in public GitHub Issues or Pull Requests.**

Report vulnerabilities privately through GitHub's built-in **Private Vulnerability Reporting** channel:

- **Direct link:** https://github.com/PhantasticUniverse/solve-quantum-gravity/security/advisories/new
- Or go to the repository's **Security** tab -> **Advisories** -> **Report a vulnerability**.

## Scope

In-scope security boundaries include:

- Layer 1 Lean 4 policy, CST allowlist, kernel audit, and `leanchecker` witness binding (`scripts/check_lean_policy.py`)
- Layer 1 Python/pytest witness discovery, environment isolation, and reporting (`scripts/run_pytest_witnesses.py`)
- Campaign ledger validation, URL/path sanitization, and tracked-tree integrity (`scripts/validate_claims.py`, `scripts/run_all_audits.sh`)
- Static site generation, CSP / `_headers`, and client DOM sanitization (`scripts/build_site.py`, `site_src/app.js`)
- GitHub Actions workflow supply chain & deployment permissions (`.github/workflows/`)

*(Note: As documented in `GOVERNANCE.md` §3.4, CPython executes contributor test code in-process with `pytest` and scientific libraries; mandatory human PR diff review before CI approval is the adversarial boundary for untrusted external Python code.)*

## What to Include

- A concise description of the issue and the security boundary affected
- Minimal reproduction steps (preferably tested against a clean local clone of the latest tag)
- Any suggested fix or hardening patch (optional)

## Response Expectations

- We aim to acknowledge private reports within **72 hours** and coordinate a fix before public disclosure.
- For non-security math, citation, attribution, or website/accessibility bugs, please use our public Issue templates (`03-correction-or-scope-review.yml`).
