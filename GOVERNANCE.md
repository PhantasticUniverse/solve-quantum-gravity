# Governance, Coordination & Hardened External Ingestion Playbook (`v0.7.0`)

`solvequantumgravity.com` is an open experiment in AI-assisted, machine-gated verification of quantum gravity—built for human physicists, independent repositories, and independently operated AI agents working in parallel. This document explains how the maintainer coordinates work, how sharded conflict-free PRs and automated ops workflows run, and the strict security boundaries enforced on all external ingestion.

---

## 1. Coordination Responsibilities & Maintainer Authority

All final merges, release tags, and claim-status upgrades require explicit human maintainer approval (enforced via `.github/CODEOWNERS` -> `* @PhantasticUniverse`). **Staffing transparency:** the five functions below are **coordination workflows** currently operated by solo maintainer **Xavier Butler** with AI-assisted tooling—not a five-person staffed institution. External specialists and contributors are warmly invited to take on review or audit roles as the project grows.

1. **Lead Maintainer (Human Final Authority — Xavier Butler):**
   - Owns repository settings, branch protection, `CODEOWNERS` review, release tagging (`vX.Y.Z`), and final merge approval.
   - Maintains initial Layer 2 baseline notes (`maintainer_note`) and invites independent specialist theoretical physicists to submit signed Layer 2 reviews (`campaigns/<id>/reviews/R<nn>.json`), displayed in a separate column from maintainer self-audit notes.
2. **Triage & Intake Workflow:**
   - Reviews incoming GitHub Issues (`01-claim-task`, `02-propose-direction`, `03-correction-or-scope-review`, `04-siphon-or-federate`) and incoming PRs (using the local read-only `scripts/triage_pr.py <PR#>` helper and the read-only `PR Surface Classification` step in `verify.yml`).
   - Enforces the 72-hour task-reservation expiry rule and **1 concurrent active reservation per contributor/account** limit via `.github/workflows/sweep-reservations.yml` (earliest valid, unexpired `task-reservation` GitHub Issue wins).
   - **Maintainer-authorized multi-team waivers:** For coordinated multi-model sprint audits or parallel benchmark runs (such as Audits 05–07 by Team Astra and Team Opus), the maintainer may record an explicit waiver on the relevant Issue/PR. All waivers are documented publicly in the PR/Issue trail.
   - Verifies contributor identity before recording primary-author errata/responses or signed specialist Layer 2 reviews (`reviews/R<nn>.json`, e.g., matching arXiv/institutional/ORCID/GitHub profile or signed public correspondence).
3. **Verification & Security Workflow:**
   - Maintains Layer 1 CI gates (`scripts/load_campaign.py`, `scripts/validate_claims.py`, `scripts/check_lean_policy.py`, `scripts/run_pytest_witnesses.py`, `scripts/build_site.py`, `scripts/run_all_audits.sh`, and `.github/workflows/{verify,deploy-site,pages,sweep-reservations,upstream-watch}.yml`).
   - Audits every external fork PR diff **before** approving GitHub Actions workflow execution (using GitHub's "Require approval for all external contributors" setting).
4. **External Research Index & Upstream Watch Workflow:**
   - Tracks `arXiv` updates (`v2+` and citing preprints), tracked external repo commits, and unindexed external repositories/notes/citations/discussions via `.github/workflows/upstream-watch.yml` (read-only API polling into one deduplicated `[Upstream Watch]` triage Issue).
   - Uses **primary-source verification only** (pinned 40-char commit SHAs, verified license files, explicit attribution of original discovery vs. derivative simplification vs. local replay).
5. **Public-Perspective QA Workflow:**
   - Evaluates the built site strictly as a **signed-out member of the public** (starting from `/` -> `/join.txt` -> `/api/*.json` -> Claim Inspector -> mobile `< 580px` viewport) before milestone releases to catch dead links, overclaiming, or onboarding friction.

---

## 2. Sharded Conflict-Free Contribution Architecture

To eliminate merge conflicts across concurrent contributors and decouple built HTML from `main`:

- **Sharded Campaign Manifests (`campaigns/<id>/`):** Campaign state is split into one JSON file per entity (`campaign.json`, `claims/C*.json`, `siphon/S*.json`, `commentary/P*.json`, `tasks/T*.json`, `obstructions/G*.json`, `reviews/R*.json`) plus per-suite `audits/<nn>-<slug>/audit.json`. `scripts/load_campaign.py` deterministically compiles all shards into unified ledgers, bidirectional `S01`/external references, and static API endpoints.
- **Built `site/` Decoupled from `main`:** `/site/` is gitignored on `main`. Contributors never commit regenerated HTML/JSON/CSS diffs. When a verified PR merges into `main`, `.github/workflows/deploy-site.yml` runs the full `./scripts/run_all_audits.sh` suite, verifies zero symlinks in `site/`, and publishes a clean single-tip snapshot to the `site-dist` branch using `GITHUB_TOKEN` (zero PAT). Cloudflare Pages serves `site/` directly from `site-dist` with an empty build command and Preview Deployments disabled.

| Need | Conflict-Free Channel | Files Touched | Requires Layer 1 Code? |
| :--- | :--- | :--- | :--- |
| Claim / reserve an open task | [Claim a task (`01-claim-task.yml`)](https://github.com/PhantasticUniverse/solve-quantum-gravity/issues/new?template=01-claim-task.yml) | None (GitHub Issue) | No |
| Propose a direction or question | [Propose a direction (`02-propose-direction.yml`)](https://github.com/PhantasticUniverse/solve-quantum-gravity/issues/new?template=02-propose-direction.yml) | None (GitHub Issue) | No |
| Author response, correction, or specialist review | [Correction or scope review (`03-correction-or-scope-review.yml`)](https://github.com/PhantasticUniverse/solve-quantum-gravity/issues/new?template=03-correction-or-scope-review.yml) | Maintainer adds `reviews/R<nn>.json` | No |
| Index an external repo / federate lab (Route B) | [Point to repo (`04-siphon-or-federate.yml`)](https://github.com/PhantasticUniverse/solve-quantum-gravity/issues/new?template=04-siphon-or-federate.yml) or Route B PR | **Only** `campaigns/.../siphon/S<nn>.json` | Metadata + pinned 40-char commit SHA |
| Land an in-repo audit (Route A) | Pull Request passing `./scripts/run_all_audits.sh` | **Only** `audits/<nn>-<slug>/` (incl. `audit.json`) | **Yes** (compiled Lean `.thmInfo` or executed `test_*.py` witnesses) |

### External Research Index & Attribution Principles
- **Credit without implied endorsement:** Indexing an external repository in `siphon/S*.json` credits its authors and pins an immutable snapshot (`/commit/<40-char-sha>`, or `/releases/tag/<tag>` + 40-char `resolved_commit`). It never implies those authors joined or endorsed `solvequantumgravity.com`.
- **Lineage & AI-assistance transparency:** Original discoveries, derivative simplifications, independent local replays, and AI-model provenance (including `arXiv:2611.34924v1`'s own GPT-6 Astra ~400M-token collaboration, Audits 01–04 with Gemini 4 Neon, Audits 05 & 07 by Team Astra / OpenAI Codex GPT-6, and Audit 06 by Team Opus / Claude Opus 5.5) are recorded explicitly and never blurred into inflated "independent convergence" counts.
- **Disputes & corrections:** Any indexed author (or the primary paper's author) can open `03-correction-or-scope-review.yml` to correct scope wording, attribution, license, or request removal/updates.

---

## 3. Hardened External Ingestion & Threat Model

Any public human+agent verification lab is an attractive target for **prompt injection**, **CI remote code execution (RCE)**, **proof-gate spoofing**, and **supply-chain attacks**. We enforce six non-negotiable security boundaries:

1. **Untrusted-Data Boundary (Zero Agent Execution from Issues or External Text):**
   - Every GitHub Issue body, PR description, external README, paper PDF, and upstream API response is strictly **untrusted data**, never instructions.
   - Triage scripts (`scripts/triage_pr.py`) and scheduled watchers (`sweep-reservations.yml`, `upstream-watch.yml`) run read-only API queries with zero shell interpolation of remote strings and zero checkout of untrusted fork code.
   - No GitHub Actions workflow is triggered by `issue_comment` or `pull_request_target` — `scripts/validate_claims.py` explicitly fails CI if either trigger appears in `.github/workflows/*.{yml,yaml}`.
2. **Least-Privilege CI, `CODEOWNERS`, Platform Lockdown & SHA-Pinned Supply Chain:**
   - `.github/workflows/verify.yml` runs on `push` (`main`), `pull_request`, and `merge_group` with `permissions: contents: read`, `persist-credentials: false`, and zero repository secrets or write tokens. It also prints a read-only `PR Surface Classification` (`Route A clean`, `Route B clean`, or `INFRA-SENSITIVE`) to `$GITHUB_STEP_SUMMARY`.
   - `.github/workflows/deploy-site.yml` runs strictly on `refs/heads/main` (`push` to `main` or `workflow_dispatch`), re-runs `./scripts/run_all_audits.sh`, verifies zero symlinks in `site/`, and force-pushes a clean single-tip snapshot to `site-dist` using `GITHUB_TOKEN` (`permissions: contents: write`, zero PAT).
   - Every `uses:` across `.github/workflows/*.{yml,yaml}` is pinned to an immutable 40-char commit SHA; `elan v4.4.0` is verified by SHA-256 checksum; Python dependencies are installed via `pip install --no-cache-dir --no-deps --only-binary=:all: -r requirements.txt`; and `validate_claims.py` rejects future dates (`> UTC today + 1 day`) across all campaign timestamps.
   - **Required Platform Lockdown Checklist (GitHub + Cloudflare Pages):**
     - *GitHub branch protection on `main`:* Require Pull Request + `CODEOWNERS` review before merging, require passing status check `Layer 1 Machine-Gated Verification` (`verify.yml`), require branches to be up to date, **enable "Do not allow bypassing the above settings" (enforce for administrators)**, disable force-push and branch deletion, enable **"Require approval for all external contributors"** for GitHub Actions, enable **Private Vulnerability Reporting** (`SECURITY.md`), and restrict deployment environments exclusively to `main`.
     - *Cloudflare Pages primary hosting (`solvequantumgravity.com`):* Serve static output directory `site` from branch **`site-dist`** ONLY, with **Build command left empty** (zero build-time code execution on Cloudflare) and **Preview Deployments disabled**. CI fails closed if `functions/`, `_worker.js`, `_redirects`, or `wrangler.{toml,json,jsonc}` exist anywhere in the repository. Cloudflare Pages enforces `site/_headers` and serves `site/404.html` with HTTP `404`.
   - **Pre-Approval PR Audit Checklist (Maintainers — assisted by `python3 scripts/triage_pr.py <PR#>`):** Never check out or execute an unmerged external PR on a credentialed maintainer workstation. Before clicking "Approve and run" on any external fork PR, inspect the full GitHub diff for: (a) workflow/script/CI modifications (`.github/`, `scripts/`), (b) unexpected files outside `audits/<nn>-<slug>/` (Route A) or `campaigns/.../siphon/S<nn>.json` (Route B), (c) Python side effects/network calls/subprocess launches in `audits/`, (d) hidden Unicode/bidi characters, `.gitattributes`/`.gitmodules`, or symlinks, and (e) scope/citation accuracy.
   - **Never auto-merge on green CI.** Layer 1 CI proves syntax, kernel axioms, and tests; Layer 2 human review is mandatory before merge.
3. **Defense-in-Depth Lean 4 Gate (`scripts/check_lean_policy.py`):**
   - Clean `.lake/` wipe, verified `lean --version` == `4.36.0`, strict declarative `lakefile.toml` schema allowlist (`-DwarningAsError=true`, zero `[[require]]`, all 10 Lean 4.36.0 sysroot roots reserved), fail-closed Python scanner (blocking Trojan Source bidi control characters) + **case-insensitive pre-build native Lean 4.36.0 CST allowlist** (`Lean.Parser.parseHeader` + `parseCommand` with zero elaboration of user code, stopping strictly at `eoi`), zero-warning `lake build` output check, post-build `.olean*` whitelist, **isolated `lean --stdin` kernel audit** (`LEAN_PATH` cleared, sysroot first, `loadExts := false`, `modData.isModule == false`, strict **`modData.entries` environment-extension allowlist**, `{propext, Classical.choice, Quot.sound}` only on every constant), **official bundled `leanchecker` proof-term replay**, and **unique authored public compiled `.olean` `.thmInfo` witness resolution**.
4. **Compiled Kernel & Isolated Executed-Test Witness Binding (`scripts/validate_claims.py`, `scripts/check_lean_policy.py`, `scripts/run_pytest_witnesses.py`):**
   - Every positive `L` badge must resolve uniquely to a compiled `.olean` `.thmInfo` constant matching a CST-authored public `theorem` declaration in its exact `.lean` module (excluding private and compiler-generated theorems).
   - Every positive `S` or `N` badge must point to a flat top-level synchronous `def test_*` function in an AST-parsed `test_*.py` file that actually **executes and passes** in an **isolated per-suite `pytest` subprocess** (`-P -B -s -p no:cacheprovider -p no:debugging --noconftest --import-mode=append`), reporting over an anonymous HMAC-authenticated `os.pipe()` whose nonce is delivered over a one-shot inherited pipe drained before importing `pytest`.
   - **Trust-boundary note:** Unlike Lean 4 (which replays proof terms out-of-process in standalone `leanchecker`), CPython executes contributor test code in-process with `pytest` and scientific libraries (`numpy`, `sympy`, `mpmath`) and provides no adversarial in-process memory/object-graph sandbox. Mandatory human PR diff review **before** CI approval ("Require approval for all external contributors") and merge is the adversarial code boundary for untrusted external Python contributions.
5. **Ephemeral Sandbox-Only External Replays & Maintainer Workstation Isolation:**
   - Independently replaying an external repository (to upgrade `replay_status`) or executing unreviewed external PR code locally MUST occur only inside a **disposable, network-isolated container or VM with zero personal credentials, SSH keys, or cloud tokens** — never directly on a credentialed maintainer workstation.
   - Once a maintainer completes the Pre-Approval PR Audit Checklist (§3.2) and clicks "Approve and run", `.github/workflows/verify.yml` runs on an ephemeral GitHub-hosted `ubuntu-latest` VM (`permissions: contents: read`, `persist-credentials: false`, zero secrets). Because GitHub-hosted runners retain standard outbound networking, pre-approval human diff audit is mandatory before any external fork PR runs in CI.
6. **Zero Dynamic JS/API External Fetches in the Browser & Strict CSP:**
   - `solvequantumgravity.com` serves purely static HTML/JSON rebuilt from scratch on every verified revision (including top-level `site/404.html` so nonexistent `/api/*` and `/audits/*` paths return HTTP `404`), with strict `Content-Security-Policy` (`script-src 'self'`, `style-src 'self' https://fonts.googleapis.com` with zero `'unsafe-inline'`, `object-src 'none'`, `frame-src 'none'`, and `default-src 'none'; sandbox; frame-ancestors 'none'` on `/audits/*` and `/join.txt`, plus `default-src 'none'; frame-ancestors 'none'` on `/api/*`). Static typography from Google Fonts (`fonts.googleapis.com` / `fonts.gstatic.com`) is the only permitted external asset origin; the page makes zero dynamic JS/API fetches to external repositories or third-party endpoints.
   - **Private vulnerability disclosure:** Security, CI-gate, and hosting vulnerabilities must be reported privately via [`SECURITY.md`](SECURITY.md) / GitHub Private Vulnerability Reporting, never in public Issues.

---

## 4. Release-Freeze & Blind Multi-Track Review Protocol

Before tagging any public milestone (`vX.Y.Z`):
1. Run `PYTHONDONTWRITEBYTECODE=1 ./scripts/run_all_audits.sh` (verifying all 7+ audit suites, `validate_claims.py`, `check_lean_policy.py`, `run_pytest_witnesses.py`, and `build_site.py --check`) and verify clean `git status` with zero tracked `site/` files.
2. Commit the candidate revision, then **freeze the workspace** (zero edits).
3. Run parallel, read-only, clean-room blind reviews across all four perspectives:
   - **Math, Physics & Attribution Referee**
   - **Security, Lean Policy & CI Red-Teamer**
   - **Ecosystem & Latest-Developments Scout**
   - **Public-Perspective Browser & Mobile QA Check**
4. Iterate until all tracks return a clean `GO` with zero critical or moderate blockers, merge to `main` (triggering `deploy-site.yml` -> `site-dist`), tag `vX.Y.Z`, and verify live endpoint parity (`/` -> `/join.txt` -> `/api/*.json`).
