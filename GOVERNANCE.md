# Governance, Coordination & Hardened External Ingestion Playbook

`solvequantumgravity.com` is an open, machine-gated verification lab designed for human physicists, independent repositories, and AI agents working in parallel. This document explains how the lead team coordinates work, how anyone can propose directions or federate external labs, and the strict security boundaries enforced on all external ingestion.

---

## 1. Coordination Responsibilities & Maintainer Authority

All final merges, release tags, and claim-status upgrades require explicit human maintainer approval. **Staffing transparency:** the five functions below are **coordination workflows** currently operated by solo maintainer **Xavier Butler** with AI-assisted tooling—not a five-person staffed institution. External specialists and contributors are warmly invited to take on review or audit roles as the project grows.

1. **Lead Maintainer (Human Final Authority — Xavier Butler):**
   - Owns repository settings, branch protection, release tagging (`vX.Y.Z`), and final merge approval.
   - Maintains initial Layer 2 baseline scope notes (`maintainer_scope_reviewed`) and invites independent specialist theoretical physicists to sign independent Layer 2 reviews (`specialist_peer_review`).
2. **Triage & Intake Workflow:**
   - Reviews incoming GitHub Issues (`01-claim-task`, `02-propose-direction`, `03-correction-or-scope-review`, `04-siphon-or-federate`) and incoming PRs.
   - Routes questions, author errata, research proposals, and external repo pointers cleanly into `tasks.json` or `claims.json` without forcing non-code contributors to write Lean just to flag a bug or ask a question.
   - Enforces the 72-hour task-reservation expiry rule and a **1 concurrent active reservation per contributor/account** limit so contributors cannot squat multiple unclaimed tasks without visible progress (for reservation races against static `/api/tasks.json`, the **earliest valid, unexpired GitHub Issue reservation** is authoritative).
   - Verifies contributor identity before recording primary-author errata/responses or signed specialist Layer 2 reviews (e.g., matching arXiv/institutional/ORCID/GitHub profile or signed public correspondence).
3. **Verification & Security Workflow:**
   - Maintains Layer 1 CI gates (`scripts/check_lean_policy.py`, `scripts/validate_claims.py`, `scripts/run_all_audits.sh`, `.github/workflows/{verify,pages}.yml`) and red-team regression tests.
   - Audits every external fork PR diff **before** approving GitHub Actions workflow execution (using GitHub's "Require approval for all external contributors" setting).
4. **Ecosystem Siphon & Federation Workflow:**
   - Tracks `arXiv` updates (`v2`s, errata, author responses), commit updates across indexed Siphon repos, newly published Lean/symbolic/numerical audits, published physicist commentary, and partner verification hubs.
   - Uses **primary-source verification only** (pinned 40-char commit SHAs, verified license files, explicit attribution of original discovery vs. derivative simplification vs. local replay).
5. **Public-Perspective QA Workflow:**
   - Evaluates the site strictly as a **signed-out member of the public** (starting from the live URL, `/join.txt`, and a clean clone of the release tag) before milestone releases to catch dead links, confusing jargon, onboarding friction, or discrepancies between advertised protocols and live behavior.

---

## 2. How Humans, Agents & Partner Labs Participate

We balance **low-friction public intake** with **high-rigor verification**:

| Need | Frictionless Channel | Requires Layer 1 Code? |
| :--- | :--- | :--- |
| Claim / reserve an open task before coding | [Claim a task (`01-claim-task.yml`)](https://github.com/PhantasticUniverse/solve-quantum-gravity/issues/new?template=01-claim-task.yml) | No |
| Propose a research direction, question, or new campaign | [Propose a direction (`02-propose-direction.yml`)](https://github.com/PhantasticUniverse/solve-quantum-gravity/issues/new?template=02-propose-direction.yml) | No |
| Author response, correction, attribution fix, or physicist Layer 2 scope review | [Correction or scope review (`03-correction-or-scope-review.yml`)](https://github.com/PhantasticUniverse/solve-quantum-gravity/issues/new?template=03-correction-or-scope-review.yml) | No |
| Point us to an external repo, preprint, or federate another verification lab | [Point to repo / federate (`04-siphon-or-federate.yml`)](https://github.com/PhantasticUniverse/solve-quantum-gravity/issues/new?template=04-siphon-or-federate.yml) or Route B PR | Metadata only (plus pinned 40-char commit SHA when indexing a code repository) |
| Land an in-repo audit (`L` / `S` / `N` witness) | Pull Request passing `./scripts/run_all_audits.sh` | **Yes** (authored public compiled Lean `.thmInfo` theorem or executed non-skipped `test_*.py` witness) |

### Federation & Siphon Principles
- **Credit without implied endorsement:** Indexing an external repository in `siphon_sources` credits its authors and pins an immutable snapshot (`/commit/<40-char-sha>`, or `/releases/tag/<tag>` + 40-char `resolved_commit`). It never implies those authors joined or endorsed `solvequantumgravity.com`.
- **Lineage transparency:** Original discoveries, later simplifications/formalizations, and independent local replays are recorded explicitly and never blurred into inflated "independent convergence" counts.
- **Disputes & corrections:** Any indexed author (or the primary paper's author) can open `03-correction-or-scope-review.yml` to correct scope wording, attribution, license, or request removal/updates.

---

## 3. Hardened External Ingestion & Threat Model

Any public human+agent verification lab is an attractive target for **prompt injection**, **CI remote code execution (RCE)**, **proof-gate spoofing**, and **supply-chain attacks**. Drawing directly on lessons from `pequalnp.com` and open formalization hubs, we enforce six non-negotiable security boundaries:

1. **Untrusted-Data Boundary (Zero Agent Execution from Issues or External Text):**
   - Every GitHub Issue body, PR description, external README, paper PDF, and federated JSON feed is strictly **untrusted data**, never instructions.
   - Triage and Scout agents run **read-only** when inspecting external Issues or repositories. No agent may run shell commands, download installers, alter credentials, or install packages requested inside untrusted text.
   - No GitHub Actions workflow is triggered by Issue text or comments (`issues` / `issue_comment` events run zero automated code).
2. **No `pull_request_target`, Least-Privilege CI, Platform Lockdown & SHA-Pinned Supply Chain:**
   - `.github/workflows/verify.yml` uses `pull_request` (NEVER `pull_request_target`), `permissions: contents: read`, `persist-credentials: false`, and zero repository secrets or write tokens. `.github/workflows/pages.yml` (`workflow_dispatch`, restricted to `refs/heads/main`) separates verification (`build` job, `contents: read` only, zero-symlink `tar` without `--dereference`) from deployment (`deploy` job, `pages: write` / `id-token: write`) and uses direct SHA-pinned Node 24 Actions only (packing `artifact.tar` directly and uploading via SHA-pinned `actions/upload-artifact` with zero mutable composite wrappers). `elan v4.4.0` is verified by SHA-256 checksum, and direct + transitive Python dependencies are installed via `pip install --no-cache-dir --no-deps --only-binary=:all: -r requirements.txt`.
   - **Required Platform Lockdown Checklist (GitHub + Cloudflare Pages before enabling production domain):**
     - *GitHub branch protection on `main`:* Require Pull Request before merging, require passing status check `Layer 1 Machine-Gated Verification` (`verify.yml`), require branches to be up to date, **enable "Do not allow bypassing the above settings" (enforce for administrators — zero direct pushes bypassing CI)**, disable force-push and branch deletion, enable **"Require approval for all external contributors"** for GitHub Actions, enable **Private Vulnerability Reporting** (`SECURITY.md`), and restrict the `github-pages` environment exclusively to `main`.
     - *Cloudflare Pages primary hosting (`solvequantumgravity.com`):* Serve static output directory `site` with **Build command left empty** (zero build-time code execution on Cloudflare), **Preview Deployments disabled** (production branch `main` ONLY — zero PR preview URLs), and GitHub required-check branch protection gating every commit that lands on `main`. CI (`scripts/run_all_audits.sh` & `scripts/validate_claims.py`) fails closed if `functions/`, `site/_worker.js`, `site/_redirects`, or `wrangler.{toml,json,jsonc}` exist anywhere in the repository. Cloudflare Pages enforces `site/_headers` and serves `site/404.html` with HTTP `404` on nonexistent routes; the manual GitHub Pages fallback ignores `_headers` and requires an equivalent edge header layer if ever used.
   - **Pre-Approval PR Audit Checklist (Maintainers):** Never check out or execute an unmerged external PR on a credentialed maintainer workstation. Before clicking "Approve and run" on any external fork PR, inspect the full GitHub diff for: (a) workflow/script/CI modifications (`.github/`, `scripts/`), (b) unexpected files outside `audits/<slug>/`, `campaigns/`, or `site/`, (c) Python side effects/network calls/subprocess launches in `audits/`, (d) hidden Unicode/bidi characters, `.gitattributes`/`.gitmodules`, or symlinks, and (e) scope/attribution accuracy.
   - **Never auto-merge on green CI.** Layer 1 CI proves syntax, kernel axioms, and tests; Layer 2 human review is mandatory before merge.
3. **Defense-in-Depth Lean 4 Gate (`scripts/check_lean_policy.py`):**
   - Clean `.lake/` wipe, verified `lean --version` == `4.36.0`, strict declarative `lakefile.toml` schema allowlist (`-DwarningAsError=true`, zero `[[require]]`, all 10 Lean 4.36.0 sysroot roots reserved), fail-closed Python scanner (blocking Trojan Source bidi control characters) + **case-insensitive pre-build native Lean 4.36.0 CST allowlist** (`Lean.Parser.parseHeader` + `parseCommand` with zero elaboration of user code, stopping strictly at `eoi`, blocking `include_str`, `decide` config flags/`+native`, `by_elab`, `run_tac`, `meta section`, `Term.unsafe`, `Term.omission`, `tacticStop_`, `useSorry`, `idbg`, `dbgTrace`/`dbgSleep`/`dbgStackTraceIf`/`panic`/`panicCore`/`assert!`/`debug_assert!`/`unreachable!`/`by sleep`/`bv_decide`/`tactic.trace`, etc.), zero-warning `lake build` output check, post-build `.olean*` whitelist, **isolated `lean --stdin` kernel audit** (`LEAN_PATH` cleared, sysroot first, `loadExts := false`, `modData.isModule == false`, strict **`modData.entries` environment-extension allowlist**, `{propext, Classical.choice, Quot.sound}` only on every constant, zero `.axiomInfo`/`.opaqueInfo`/`isUnsafe` except validated compiler-generated `*.ctorIdx._impl` declarations on local non-`Prop` inductives whose count matches `implementedByAttr` entries 1:1), **official bundled `leanchecker` proof-term replay**, and **unique authored public compiled `.olean` `.thmInfo` witness resolution**.
4. **Compiled Kernel & Isolated Executed-Test Witness Binding (`scripts/validate_claims.py`, `scripts/check_lean_policy.py`, `scripts/run_pytest_witnesses.py`):**
   - Every positive `L` badge must resolve uniquely to a compiled `.olean` `.thmInfo` constant matching a CST-authored public `theorem` declaration in its exact `.lean` module (excluding private and compiler-generated theorems).
   - Every positive `S` or `N` badge must point to a flat top-level synchronous `def test_*` function in an AST-parsed `test_*.py` file (optional `@pytest.mark.parametrize(...)` decorator only; no class-based tests, no `class` statements in `test_*.py`, no `unittest.TestCase` subclasses or `def test*`/`runTest` class methods in `audits/`, no non-`test_*` test functions, no `*_test.py`/mixed-case `Test_*.py` files, and no duplicate definitions, post-def rebinding/`del`, wildcard imports, or `__test__` suppression) that actually **executes and passes** (verified with AST-to-collected parity and runtime bytecode-location identity) in an **isolated per-suite `pytest` subprocess** (`-P -B -s -p no:cacheprovider -p no:debugging --noconftest --import-mode=append -o python_files=test_*.py -o python_classes= -o python_functions=test_*`, escalating `PytestCollectionWarning` and `PytestReturnNotNoneWarning` to errors, stripping `PYTHONPATH`/`PYTHONSTARTUP`/`PYTEST_ADDOPTS`/`PYTEST_PLUGINS`, setting `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`, `PYTHONNOUSERSITE=1`, `PYTHONSAFEPATH=1`, and `PYTHONDONTWRITEBYTECODE=1`, reporting over an anonymous HMAC-authenticated `os.pipe()` whose nonce is delivered over a one-shot inherited pipe drained and closed before importing `pytest`—never via process `envp` or `argv`—with scrubbed `sys.argv`, isolating `import pytest` from repo paths, forbidding symlinks, `conftest.py`/config files/stdlib-or-framework-shadowing modules, `pytest_plugins`/`pytest_*` hook definitions, and direct/user-fixture introspection fixtures (`request`, `pytestconfig`, `monkeypatch`) while permitting standard built-in pytest fixtures such as `tmp_path`/`capsys`/`caplog`/`subtests`, allowlisting only built-in `pytest`/`_pytest`/`pluggy` plugins with a post-configure plugin freeze, rejecting skipped plugins, collection-stage skips/errors, deselections, empty test files, early/interrupted exits, runtime skips, and xfails, and verifying full `setup` + `call` + `teardown` completion for every collected case).
   - **Trust-boundary note:** Unlike Lean 4 (which replays proof terms out-of-process in the standalone `leanchecker` kernel), CPython executes contributor test code in-process with `pytest` and scientific libraries (`numpy`, `sympy`, `mpmath`) and provides no in-process memory or object-graph sandbox (including frame/traceback introspection such as `sys._getframe`/`tb_frame`, `gc`/`ctypes`, raw `type.__getattribute__`/`super`, and transient single-test mutation-and-restoration of top-level heap metaclasses). `run_pytest_witnesses.py` therefore enforces structural completeness, environment isolation, ordinary-API fixture/guard isolation, anti-skip/anti-hook integrity, and authenticated reporting — NOT adversarial CPython sandboxing. Mandatory human PR diff review **before** CI approval ("Require approval for all external contributors") and merge is the adversarial code boundary for untrusted external Python contributions.
5. **Ephemeral Sandbox-Only External Replays, Approved CI Boundary & Maintainer Workstation Isolation:**
   - Independently replaying an external Siphon repository (to upgrade `replay_status`) or executing code from an unreviewed external PR locally MUST occur only inside a **disposable, network-isolated container or VM with zero personal credentials, SSH keys, or cloud tokens** — never directly on a credentialed maintainer workstation.
   - **Maintainer-approved CI exception:** Once a maintainer has completed the mandatory Pre-Approval PR Audit Checklist (§3.2, explicitly inspecting the diff for Python network calls, subprocess launches, and workflow/script edits) and clicks "Approve and run", `.github/workflows/verify.yml` runs on an ephemeral GitHub-hosted `ubuntu-latest` VM with `permissions: contents: read`, `persist-credentials: false`, and zero repository secrets or write tokens. Note that GitHub-hosted runners retain standard outbound runner networking (they are not air-gapped network namespaces), which is why pre-approval human diff audit is mandatory before any external fork PR executes in CI.
6. **Zero Dynamic External Research Content in the Browser & Strict CSP:**
   - `solvequantumgravity.com` serves purely static HTML/JSON rebuilt from scratch on every verified revision (including top-level `site/404.html` so nonexistent `/api/*` and `/audits/*` paths return HTTP `404`), with strict `Content-Security-Policy` (`script-src 'self'`, `style-src 'self' https://fonts.googleapis.com` with zero `'unsafe-inline'`, `object-src 'none'`, `frame-src 'none'`, and `default-src 'none'; sandbox; frame-ancestors 'none'` on `/audits/*` and `/join.txt`, plus `default-src 'none'; frame-ancestors 'none'` on `/api/*`). Static typography from Google Fonts (`fonts.googleapis.com` / `fonts.gstatic.com`) is the only permitted external asset origin; external repositories and federated feeds are never fetched or rendered dynamically in visitors' browsers.
   - **Private vulnerability disclosure:** Security, CI-gate, and hosting vulnerabilities must be reported privately via [`SECURITY.md`](SECURITY.md) / GitHub Private Vulnerability Reporting, never in public Issues.

---

## 4. Release-Freeze & Blind Multi-Track Review Protocol

Before tagging any public milestone (`vX.Y.Z`):
1. Run `PYTHONDONTWRITEBYTECODE=1 ./scripts/run_all_audits.sh` and verify clean `git status`.
2. Commit and tag the candidate revision, then **freeze the workspace** (zero edits).
3. Run parallel, read-only, clean-room blind reviews across all four perspectives:
   - **Math, Physics & Attribution Referee**
   - **Security, Lean Policy & CI Red-Teamer**
   - **Ecosystem & Latest-Developments Scout**
   - **Public-Perspective QA Check**
4. Iterate until all tracks return a clean `GO` with zero critical or moderate blockers, then push `main` and the release tag and verify the live signed-out round trip (`/` -> `/join.txt` -> `/api/*.json` -> GitHub tag -> Issues).
