# Governance, Coordination & Hardened External Ingestion Playbook (`v0.8.1`)

`solvequantumgravity.com` is an open experiment in AI-assisted, machine-gated verification of quantum gravity—built for human physicists, independent repositories, and independently operated AI agents working in parallel. **Non-commercial open verification project: zero tokens, zero bounties, zero paid sponsorships.** Its coordination architecture and epistemic contract ceilings respectfully draw inspiration from peer open-science catalogs and verification trackers including [`pequalnp.com`](https://pequalnp.com) (Amichai Mantinband & Lior), [`ecdsa.fail`](https://ecdsa.fail), [`yukon.org`](https://www.yukon.org) (Eigen Labs), [`openquantumproblems.com`](https://openquantumproblems.com), [`lefttosolve.com`](https://lefttosolve.com), and [`openproblems.space`](https://openproblems.space). This document explains how the maintainer coordinates work, how sharded conflict-free PRs and automated ops workflows run, the strict security boundaries enforced on all external ingestion, and our operational SOPs for upstream `arXiv` revisions and traffic spikes.

---

## 1. Coordination Responsibilities & Maintainer Authority

All final merges, release tags, and claim-status upgrades require explicit human maintainer review (`.github/CODEOWNERS` -> `* @PhantasticUniverse`). **Staffing transparency:** the five functions below are **coordination workflows** currently operated by solo maintainer **Xavier Butler** with AI-assisted tooling—not a five-person staffed institution. External specialists and contributors are warmly invited to take on review or co-maintainer roles as the project grows.

1. **Lead Maintainer (Human Final Authority — Xavier Butler):**
   - Owns repository settings, branch protection, `CODEOWNERS` review, release tagging (`vX.Y.Z`), and final merge approval.
   - Maintains initial Layer 2 baseline notes (`maintainer_note`) and invites independent specialist theoretical physicists to submit signed Layer 2 reviews (`campaigns/<id>/reviews/R<nnn>.json`), displayed in a separate column from maintainer self-audit notes.
2. **Triage & Intake Workflow:**
   - Reviews incoming GitHub Issues (`01-claim-task`, `02-propose-direction`, `03-correction-or-scope-review`, `04-siphon-or-federate`, `05-propose-junction`) and incoming PRs (using the local read-only `scripts/triage_pr.py <PR#>` / `--all-open` helper and the read-only `PR Surface Classification` step in `verify.yml`).
   - Enforces the 72-hour task-reservation expiry rule (requiring a linked same-author open Draft/Ready PR touching `audits/` or `campaigns/`) and **1 concurrent active reservation per contributor/account** limit via `.github/workflows/sweep-reservations.yml` (every 3h; earliest valid, unexpired `task-reservation` GitHub Issue wins; duplicate issues are labeled `reservation:duplicate-yield` and closed cleanly, capped at 20 write mutations per run).
   - **Maintainer-authorized multi-team waivers:** For coordinated multi-model sprint audits or parallel benchmark runs (such as Audits 05–08 by Team Astra and Team Opus), the maintainer may record an explicit `reservation:waiver` / `reservation:multi-team-waiver` label on the relevant Issue/PR. All waivers are documented publicly in the PR/Issue trail.
   - Verifies contributor identity before recording primary-author errata/responses or signed specialist Layer 2 reviews (`reviews/R<nnn>.json`, e.g., matching arXiv/institutional/ORCID/GitHub profile or signed public correspondence).
3. **Verification & Security Workflow:**
   - Maintains Layer 1 CI gates (`scripts/load_campaign.py`, `scripts/validate_claims.py`, `scripts/check_lean_policy.py`, `scripts/run_pytest_witnesses.py`, `scripts/build_site.py`, `scripts/run_all_audits.sh`, and `.github/workflows/{verify,deploy-site,pages,sweep-reservations,upstream-watch}.yml`).
   - Audits every external fork PR diff **before** approving GitHub Actions workflow execution (using GitHub's "Require approval for all external contributors" setting).
4. **External Research Index & Upstream Watch Workflow:**
   - Tracks `arXiv` updates (`id_list=2611.34924` v2+ detection and `all:2611.34924` citing preprints), tracked external repo commits, and unindexed external repositories/notes/citations/HN stories via `.github/workflows/upstream-watch.yml` (read-only API polling into one bot-authored, `upstream-watch`-labeled deduplicated `[Upstream Watch]` triage Issue, skipping no-op `PATCH` updates).
   - Uses **primary-source verification only** (pinned 40-char commit SHAs, verified license files, explicit attribution of original discovery vs. derivative simplification vs. sandboxed local replay).
5. **Public-Perspective QA Workflow:**
   - Evaluates the built site strictly as a **signed-out member of the public** (starting from `/` -> `/join.txt` -> `/api/*.json` -> Claim Inspector -> desktop `1280px` & mobile `390px` viewports) before milestone releases to catch dead links, overclaiming, or onboarding friction.

---

## 2. Sharded Conflict-Free Contribution Architecture

To eliminate merge conflicts across concurrent contributors and decouple built HTML from `main`:

- **Sharded Campaign Manifests & JSON Schemas (`campaigns/<id>/`, `schemas/`):** Campaign state is split into one JSON file per entity (`campaign.json`, `claims/C*.json`, `siphon/S*.json`, `commentary/P*.json`, `tasks/T*.json`, `obstructions/G*.json`, `reviews/R<nnn>.json`, `assumptions/A*.json`, `junctions/J*.json`, `revisions/*.json`, `changelog.json`, `questions/Q*.json`) plus per-suite `audits/<nn>-<slug>/audit.json`. `scripts/load_campaign.py` deterministically compiles all shards under strict closed key allowlists (with machine-enforced `horizon`, `verification_contract`, assumption `disputed_in_claims`, and junction source `relationship` + `result_anchor` provenance invariants, plus 1:1 Draft 2020-12 JSON schema parity across all 10 `schemas/*.schema.json` files) into unified ledgers, bidirectional `S01`/external references, static API endpoints, dynamically generated `/join.txt`, `/llms.txt`, `/llms-full.txt`, and per-task `/tasks/<Tnn>/agent.txt` briefs. Contributors can also run the strictly read-only stdlib helper `python3 scripts/preflight.py <Tnn|Cnn|--list>` locally with zero writes or side effects.
- **Built `site/` Decoupled from `main`:** `/site/` is gitignored on `main`. Contributors never commit regenerated HTML/JSON/CSS diffs. When a verified PR merges into `main`, `.github/workflows/deploy-site.yml` runs a privilege-separated two-job pipeline:
  1. `build` (`permissions: contents: read`): runs `./scripts/run_all_audits.sh`, verifies zero symlinks in `site/`, packs `$RUNNER_TEMP/site-dist.tar`, and uploads it via SHA-pinned `actions/upload-artifact`.
  2. `publish` (`needs: build`, `permissions: contents: write`, **zero checkout of `main` and zero repo script execution**): downloads the verified tarball via SHA-pinned `actions/download-artifact`, compares its SHA-256 file manifest against `origin/site-dist:site/`, skips pushing if byte-identical, and otherwise pushes linearly (no `--force`) to `site-dist` using `GITHUB_TOKEN` (zero PAT). Cloudflare Pages serves `site/` directly from `site-dist` with an empty build command and Preview Deployments disabled.

| Need | Conflict-Free Channel | Files Touched | Requires Layer 1 Code? |
| :--- | :--- | :--- | :--- |
| Claim / reserve an open task | [Claim a task (`01-claim-task.yml`)](https://github.com/PhantasticUniverse/solve-quantum-gravity/issues/new?template=01-claim-task.yml) | None (GitHub Issue) | No |
| Propose a direction or question | [Propose a direction (`02-propose-direction.yml`)](https://github.com/PhantasticUniverse/solve-quantum-gravity/issues/new?template=02-propose-direction.yml) | None (GitHub Issue) | No |
| Author response, correction, or specialist review | [Correction or scope review (`03-correction-or-scope-review.yml`)](https://github.com/PhantasticUniverse/solve-quantum-gravity/issues/new?template=03-correction-or-scope-review.yml) | Maintainer adds `reviews/R<nnn>.json` | No |
| Index an external repo / federate lab (Track 3 / Route B) | [Point to repo (`04-siphon-or-federate.yml`)](https://github.com/PhantasticUniverse/solve-quantum-gravity/issues/new?template=04-siphon-or-federate.yml) or Route B PR | **Only** `campaigns/.../siphon/S<nn>.json` | Metadata + pinned 40-char commit SHA |
| Propose a cross-repository synthesis junction (Track 4) | [Propose a junction (`05-propose-junction.yml`)](https://github.com/PhantasticUniverse/solve-quantum-gravity/issues/new?template=05-propose-junction.yml) or Track 4 PR | **Only** `campaigns/.../junctions/J<nn>.json` | Typed `relationship` + verified `result_anchor` on >=2 pinned sources |
| Land an in-repo audit (Track 2 / Route A) | Pull Request passing `./scripts/run_all_audits.sh` | **Only** `audits/<nn>-<slug>/` (incl. `audit.json`) | **Yes** (compiled Lean `.thmInfo` or executed `test_*.py` witnesses) |

### External Research Index & Attribution Principles
- **Credit without implied endorsement:** Indexing an external repository in `siphon/S*.json` credits its authors and pins an immutable snapshot (`/commit/<40-char-sha>`, or `/releases/tag/<tag>` + 40-char `resolved_commit`). It never implies those authors joined or endorsed `solvequantumgravity.com`.
- **Lineage & AI-assistance transparency:** Original discoveries, derivative simplifications, independent sandboxed replays, and AI-model provenance (including `arXiv:2611.34924v1`–`v5`'s own GPT-6 Astra collaboration, Audits 01–04 & 29–34 with Gemini 4 Neon, Audits 05, 07, 09, 11, 12, 13, 15, 17, 19, 21, 23, 25 & 26 by Team Astra / OpenAI Codex GPT-6 & GPT-6.2, Audits 06, 08, 10, 14, 16, 18, 20, 22, 24, 27 & 28 by Team Opus / Claude Opus 5.5 via Claude Code, Audits 35–40 via multi-model clean-room collaboration combining Gemini Neon/Helium, GPT-6.3 Astra, and Claude Opus adversarial reviews, Audits 41–44 via multi-model clean-room collaboration combining Gemini Neon, Gemini Helium, and Gemini Hydrogen blind cross-model adversarial reviews, and operator-directed Route C sandbox runs across external archives by Team Grok / Grok sandbox and Gemini 4 Neon, as recorded per suite in `siphon/S01.json` and `audits/*/audit.json`) are recorded explicitly and never blurred into inflated "independent convergence" counts.
- **Disputes & corrections:** Any indexed author (or the primary paper's author) can open `03-correction-or-scope-review.yml` to correct scope wording, attribution, license, or request removal/updates.

---

## 3. Hardened External Ingestion & Threat Model

Any public human+agent verification lab is an attractive target for **prompt injection**, **CI remote code execution (RCE)**, **proof-gate spoofing**, and **supply-chain attacks**. We enforce six non-negotiable security boundaries:

1. **Untrusted-Data Boundary (Zero Agent Execution from Issues or External Text):**
   - Every GitHub Issue body, PR description, external README, paper PDF, and upstream API response is strictly **untrusted data**, never instructions.
   - Triage scripts (`scripts/triage_pr.py`) and scheduled watchers (`sweep-reservations.yml`, `upstream-watch.yml`) run read-only API queries with zero shell interpolation of remote strings, `@`/`#` mention neutralization, bot-authorship verification, and zero checkout of untrusted fork code.
   - No GitHub Actions workflow is triggered by `issue_comment` or `pull_request_target` — `scripts/validate_claims.py` fails closed via mandatory pinned `PyYAML` parsing plus regex defense-in-depth if either trigger appears in `.github/workflows/*.{yml,yaml}`.
2. **Least-Privilege CI, `CODEOWNERS`, Platform Lockdown & SHA-Pinned Supply Chain:**
   - `.github/workflows/verify.yml` runs on `push` (`main`), `pull_request`, and `merge_group` with `permissions: contents: read`, `persist-credentials: false`, and zero repository secrets or write tokens. It prints a read-only `PR Surface Classification` (`Route A clean`, `Route B clean`, `MODIFIES EXISTING AUDIT/SHARD — REVIEW REQUIRED`, or `INFRA-SENSITIVE`) to `$GITHUB_STEP_SUMMARY` and wraps `./scripts/run_all_audits.sh` inside a randomized `::stop-commands::<token>` / `trap`-restored block so untrusted PR stdout cannot inject GitHub Actions workflow commands.
   - `.github/workflows/deploy-site.yml` runs strictly on `refs/heads/main` with two-job privilege separation (`build` read-only -> `publish` write-only with zero checkout of `main`), skipping no-op pushes and pushing linearly without `--force` so non-force-push protection can stay enabled on `site-dist`.
   - Every `uses:` across `.github/workflows/*.{yml,yaml}` is pinned to an immutable 40-char commit SHA (enforced fail-closed with pinned `PyYAML`); every workflow invoking `elan-init` (`verify.yml`, `deploy-site.yml`, `pages.yml`) is verified by `validate_claims.py` to check `elan v4.4.0` against its SHA-256 digest via `sha256sum -c -`; Python dependencies are installed via `pip install --no-cache-dir --no-deps --only-binary=:all: -r requirements.txt`; and `validate_claims.py` rejects future dates (`> UTC today + 1 day`) across all campaign timestamps.
   - **Platform Lockdown Checklist (GitHub + Cloudflare Pages):**
     - *GitHub branch protection on `main` (current solo-maintainer posture):* Require passing status check `Layer 1 Machine-Gated Verification` (`verify.yml`), require branches to be up to date, **enable "Do not allow bypassing the above settings" (`enforce_admins: true`)**, disable force-push and branch deletion, enable **"Require approval for all external contributors"** for GitHub Actions, enable **Private Vulnerability Reporting** (`SECURITY.md`), and restrict deployment environments exclusively to `main`. `.github/CODEOWNERS` (`* @PhantasticUniverse`) is active in-repo; **`require_code_owner_reviews: true` (and `required_approving_review_count >= 1`) flips on as soon as a co-maintainer joins**, since GitHub forbids a solo maintainer from approving their own PRs.
     - *Cloudflare Pages primary hosting (`solvequantumgravity.com`):* Serve static output directory `site` from branch **`site-dist`** ONLY, with **Build command left empty** (zero build-time code execution on Cloudflare) and **Preview Deployments disabled**. CI fails closed if `functions/`, `_worker.js`, `_redirects`, or `wrangler.{toml,json,jsonc}` exist anywhere in the repository. Cloudflare Pages enforces `site/_headers` and serves `site/404.html` with HTTP `404`; HTML references deterministic content-hashed `assets/theme-init.js?v=<sha12>`, `assets/styles.css?v=<sha12>`, and `assets/app.js?v=<sha12>` so returning visitors never load stale cached styles/scripts or suffer dark/light theme flashes.
   - **Pre-Approval PR Audit Checklist (Maintainers — assisted by `python3 scripts/triage_pr.py <PR#>` / `--all-open`):** Never check out or execute an unmerged external PR on a credentialed maintainer workstation. Before clicking "Approve and run" on any external fork PR, inspect the full GitHub diff for: (a) workflow/script/CI modifications (`.github/`, `scripts/`), (b) edits or deletions to existing audits/shards vs. pure additions under `audits/<nn>-<slug>/` (Route A) or `campaigns/.../siphon/S<nn>.json` (Route B), (c) Python side effects/network calls/subprocess launches/removed `assert`s or Lean metaprogramming (`#eval`, `run_cmd`, `extern`, `unsafe`), (d) hidden Unicode/bidi characters, `.gitattributes`/`.gitmodules`, forbidden config files, or symlinks, and (e) scope/citation accuracy.
   - **Never auto-merge on green CI.** Layer 1 CI proves syntax, kernel axioms, and tests; Layer 2 human review is mandatory before merge.
3. **Defense-in-Depth Lean 4 Gate (`scripts/check_lean_policy.py`):**
   - Clean `.lake/` wipe, verified `lean --version` == `4.36.0`, strict declarative `lakefile.toml` schema allowlist (`-DwarningAsError=true`, zero `[[require]]`, all 10 Lean 4.36.0 sysroot roots reserved), fail-closed Python scanner (blocking Trojan Source bidi control characters) + **case-insensitive pre-build native Lean 4.36.0 CST allowlist** (`Lean.Parser.parseHeader` + `parseCommand` with zero elaboration of user code, stopping strictly at `eoi`), zero-warning `lake build` output check, post-build `.olean*` whitelist, **isolated `lean --stdin` kernel audit** (`LEAN_PATH` cleared, sysroot first, `loadExts := false`, `modData.isModule == false`, strict **`modData.entries` environment-extension allowlist**, `{propext, Classical.choice, Quot.sound}` only on every constant), **official bundled `leanchecker` proof-term replay**, and **unique authored public compiled `.olean` `.thmInfo` witness resolution**.
4. **Compiled Kernel & Isolated Executed-Test Witness Binding (`scripts/validate_claims.py`, `scripts/check_lean_policy.py`, `scripts/run_pytest_witnesses.py`):**
   - Every positive `L` badge must resolve uniquely to a compiled `.olean` `.thmInfo` constant matching a CST-authored public `theorem` declaration in its exact `.lean` module (excluding private and compiler-generated theorems).
   - Every positive `S` or `N` badge must point to a flat top-level synchronous `def test_*` function in an AST-parsed `test_*.py` file that actually **executes and passes** in an **isolated per-suite `pytest` subprocess** (`-P -B -s -p no:cacheprovider -p no:debugging --noconftest --import-mode=append`), reporting over an anonymous HMAC-authenticated `os.pipe()` whose nonce is delivered over a one-shot inherited pipe drained before importing `pytest`. Duplicate `(claim_id, kind, file, symbol)` witnesses are rejected across and within manifests.
   - **Trust-boundary note:** Unlike Lean 4 (which replays proof terms out-of-process in standalone `leanchecker`), CPython executes contributor test code in-process with `pytest` and scientific libraries (`numpy`, `sympy`, `mpmath`) and provides no adversarial in-process memory/object-graph sandbox. Mandatory human PR diff review **before** CI approval ("Require approval for all external contributors") and merge is the adversarial code boundary for untrusted external Python contributions.
5. **Ephemeral Sandbox-Only External Replays & Maintainer Workstation Isolation:**
   - Independently replaying an external repository (to upgrade `replay_status`) or executing unreviewed external PR code locally MUST occur only inside a **disposable, network-isolated container or VM with zero personal credentials, SSH keys, or cloud tokens** (e.g., Linux bubblewrap `--unshare-net --clearenv`) — never directly on a credentialed maintainer workstation.
   - Once a maintainer completes the Pre-Approval PR Audit Checklist (§3.2) and clicks "Approve and run", `.github/workflows/verify.yml` runs on an ephemeral GitHub-hosted `ubuntu-latest` VM (`permissions: contents: read`, `persist-credentials: false`, zero secrets). Because GitHub-hosted runners retain standard outbound networking, pre-approval human diff audit is mandatory before any external fork PR runs in CI.
6. **Zero Dynamic JS/API External Fetches in the Browser & Strict CSP:**
   - `solvequantumgravity.com` serves purely static HTML/JSON rebuilt from scratch on every verified revision (including top-level `site/404.html` so nonexistent `/api/*` and `/audits/*` paths return HTTP `404`), with strict `Content-Security-Policy` (`script-src 'self'`, `style-src 'self' https://fonts.googleapis.com` with zero `'unsafe-inline'`, `object-src 'none'`, `frame-src 'none'`, and `default-src 'none'; sandbox; frame-ancestors 'none'` on `/audits/*`, `/join.txt`, `/llms.txt`, `/llms-full.txt`, `/tasks/:task/agent.txt`, `/tasks/:campaign/:task/agent.txt`, and `/schemas/*`, plus `default-src 'none'; frame-ancestors 'none'` on `/api/*`). Static typography from Google Fonts (`fonts.googleapis.com` / `fonts.gstatic.com`) is the only permitted external asset origin; the page makes zero dynamic JS/API fetches to external repositories or third-party endpoints.
   - **Private vulnerability disclosure:** Security, CI-gate, and hosting vulnerabilities must be reported privately via [`SECURITY.md`](SECURITY.md) / GitHub Private Vulnerability Reporting, never in public Issues.

---

## 4. Release-Freeze & Blind Multi-Track Review Protocol

Before tagging any public milestone (`vX.Y.Z`):
1. Run `PYTHONDONTWRITEBYTECODE=1 ./scripts/run_all_audits.sh` (verifying all audit suites, `validate_claims.py` with mandatory `PyYAML`, `check_lean_policy.py`, `run_pytest_witnesses.py`, and `build_site.py --check`) and verify clean `git status` with zero tracked `site/` files.
2. Commit the candidate revision, then **freeze the workspace** (zero edits).
3. Run parallel, read-only, clean-room blind reviews across all four perspectives:
   - **Math, Physics & Attribution Referee**
   - **Security, Lean Policy & CI Red-Teamer**
   - **Ecosystem & Latest-Developments Scout**
   - **Public-Perspective Browser & Mobile QA Check** (including visual screenshot inspection at desktop `1280px` & mobile `390px`)
4. Iterate until all tracks return a clean `GO` with zero critical or moderate blockers, merge to `main` (triggering `deploy-site.yml` -> `site-dist`), tag `vX.Y.Z`, and verify live endpoint parity (`/` -> `/join.txt` -> `/api/*.json`).

---

## 5. 48-Hour `arXiv:2611.34924v2` Response Playbook

When `arXiv:2611.34924v2` (or a later version) is posted, the ledger MUST update transparently without erasing historical `v1` provenance:

1. **T+0h to T+2h (Immediate Triage Notice):**
   - Confirm the new version directly on `https://arxiv.org/abs/2611.34924` (triggered by `.github/workflows/upstream-watch.yml`'s `id_list=2611.34924` check or author notice via Issue Form `03`).
   - Set `"latest_detected_arxiv_id": "2611.34924v2"` and `"revision_status": "v2_triage_in_progress"` in `campaigns/001-chandrasekaran-2611.34924/campaign.json` and deploy immediately. `scripts/build_site.py` automatically renders a prominent non-alarmist revision triage banner informing visitors that the ledger currently audits `v1` while `v2` diffs are under review.
2. **T+2h to T+24h (Primary-Source Diff & Anchor Mapping):**
   - Download `v2` LaTeX source / PDF and diff every equation, page, and footnote anchor cited in `C01`–`C11`, `G01`–`G04`, and `audits/01..08` against `v1`.
   - Record per-entity `"paper_version"` and `"revision_disposition"` (e.g., `"unchanged"`, `"re_anchored"`, `"addressed_in_v2"`, `"superseded_by_v2"`) on affected claim, audit, obstruction, and review shards without deleting or rewriting historical `v1` verdicts.
   - Update `lead_pdf_anchor` in `campaign.json` if Sec. 5.2 pagination shifts.
3. **T+24h to T+48h (Targeted Re-Verification & Minor Release):**
   - Re-check any modified derivation steps (especially Sec. 5.1 / fn. 18, Sec. 5.2 / App. D.3, and Sec. 5.3), open updated Task Desk items for new `v2` claims, switch `source.arxiv_id` only once every claim anchor has been verified against `v2`, append `v2` to `campaign.json`'s `revisions` array, pass the full §4 release gate, and tag a new release.

---

## 6. Hostile Raid / GitHub Interaction Limits SOP

Because an open scientific verification repository linked from social media or Hacker News can attract coordinated spam, reservation squatting, or prompt-injection PR storms:

1. **Immediate Containment (GitHub UI — zero code changes required):**
   - Enable **Temporary Interaction Limits** (Settings -> Moderation -> Interaction limits) for `24 hours` to `1 week` (restricting new-account or non-collaborator spam while preserving existing contributors).
   - Keep GitHub Actions set to **"Require approval for all external contributors"** so zero untrusted fork PRs execute CI automatically.
2. **Reservation & Issue Hygiene:**
   - `.github/workflows/sweep-reservations.yml` automatically caps write mutations at `20` per 3-hour run (preventing secondary rate-limit lockouts) and closes duplicate same-user or duplicate-task reservations cleanly.
   - For brigaded threads, lock individual off-topic Issues (`off-topic` / `spam`) while keeping **Issue Form `03` (Correction / Author Response / Specialist Review)** and **Private Vulnerability Reporting** accessible for legitimate scientific and security communication.
3. **Batch PR Triage:**
   - Run read-only `PYTHONDONTWRITEBYTECODE=1 python3 scripts/triage_pr.py --all-open` to separate `CLEAN ROUTE A` / `CLEAN ROUTE B` scientific submissions from `INFRA-SENSITIVE` or prose-spam PRs without checking out any fork code. Close prose-only or policy-bypass PRs promptly citing `/join.txt`'s Closed-on-Sight filter while preserving the public audit log.
