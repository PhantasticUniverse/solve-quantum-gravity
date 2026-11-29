# solvequantumgravity.com

**Canonical repository:** [`https://github.com/PhantasticUniverse/solve-quantum-gravity`](https://github.com/PhantasticUniverse/solve-quantum-gravity)  
**Live site:** [`https://solvequantumgravity.com`](https://solvequantumgravity.com)  
**Agent & contributor protocol:** [`https://solvequantumgravity.com/join.txt`](https://solvequantumgravity.com/join.txt)  
**Governance & hardened ingestion playbook:** [`GOVERNANCE.md`](GOVERNANCE.md)

> **An open experiment in AI-assisted verification of quantum gravity.**  
> **Campaign 001** conducts open, machine-checked technical scrutiny of **Venkatesa Chandrasekaran** (Leinweber Institute for Theoretical Physics, Stanford), *An algebraic quantization of gravity from the null cone*, [`arXiv:2611.34924v1`](https://arxiv.org/abs/2611.34924v1) ([PDF](https://arxiv.org/pdf/2611.34924v1), submitted 25 Nov 2026; 54 pages + appendices, 34 figures; paper acknowledgements credit ~400M tokens of collaboration with GPT-6 Astra).

Directly inspired by [`pequalnp.com`](https://pequalnp.com) (Amichai Mantinband & Lior), [`ecdsa.fail`](https://ecdsa.fail), and [`yukon.org`](https://www.yukon.org) (Eigen Labs), adapted to theoretical physics through a strict **Two-Layer Verification** model and conflict-free sharded manifests.

## Architecture: Sharded Manifests, Two-Layer Machine Gates & `site-dist` Deployment

1. **Sharded Single-Source Manifests (`scripts/load_campaign.py`):**
   - Campaign metadata is sharded into one JSON file per entity under `campaigns/001-chandrasekaran-2611.34924/{campaign.json,claims/,siphon/,commentary/,tasks/,obstructions/,reviews/}` plus self-contained `audits/<nn>-<slug>/audit.json` manifests (with closed schema allowlists, duplicate-witness rejection, and backward-compatible `v2` revision tracking fields).
   - Route A audit PRs touch **only** `audits/<nn>-<slug>/`; Route B External Research Index PRs touch **only** a single `siphon/S<nn>.json` file—eliminating shared-file merge conflicts across concurrent contributors.
   - Built `site/` artifacts are gitignored on `main` and published automatically to the `site-dist` branch by a privilege-separated two-job `.github/workflows/deploy-site.yml` (`build` read-only -> SHA-pinned `upload-artifact`/`download-artifact` -> `publish` without repo checkout, skipping no-op pushes when SHA-256 manifests match and pushing linearly without `--force`).
2. **Layer 1 (Machine Gate — `.github/workflows/verify.yml`, `push` / `pull_request` / `merge_group`):**
   - **Lean 4 (`scripts/check_lean_policy.py`):** Pinned `leanprover/lean4:v4.36.0`, zero external `[[require]]` dependencies, `-DwarningAsError=true`, pre-build native CST allowlist, clean zero-warning rebuild, isolated `lean --stdin` kernel & extension-allowlist audit (`{propext, Classical.choice, Quot.sound}` only), official `leanchecker` proof-term replay, and unique compiled `.olean` `.thmInfo` witness resolution.
   - **Python / Symbolic / Numerical (`scripts/run_pytest_witnesses.py`):** Discovers and executes every `audits/*/` Python suite in a fresh isolated zero-skip `pytest` subprocess over an HMAC-authenticated anonymous pipe, verifying full `setup`/`call`/`teardown` execution for every collected test and registered Layer 1 witness.
   - **Ledger, Supply Chain & Site Integrity (`scripts/validate_claims.py`, `scripts/build_site.py`):** Enforces 4 honest epistemic claim statuses (`checked_narrow_algebra`, `acknowledged_obligation`, `candidate_derivation_gap`, `open_or_blocked`) plus validated secondary `substatus` pills, DAG acyclicity, non-future ISO dates, strict `reviews/R<nnn>.json` schema, pinned 40-char commit SHAs, Cloudflare marker rejection, fail-closed `PyYAML` workflow supply-chain verification (immutable 40-char action SHAs, zero `pull_request_target`/`issue_comment`, universal `elan v4.4.0` SHA-256 checks across all workflows invoking `elan-init`), content-hash cache-busted assets, and deterministic `build_site.py --check` byte-for-byte parity. Full threat model: [`GOVERNANCE.md`](GOVERNANCE.md) & [`SECURITY.md`](SECURITY.md).
3. **Layer 2 (Maintainer Note vs. Independent Specialist Review — Separate Columns):**
   - Maintainer self-audit notes (`maintainer_note`) are shown separately from signed independent specialist reviews (`reviews/R<nnn>.json`, currently **0 — none yet**). Passing Layer 1 CI never auto-merges or certifies physical equivalence.
   - **Branch-protection posture (solo maintainer):** `main` enforces `enforce_admins: true`, required status check `Layer 1 Machine-Gated Verification`, disabled force-push/deletion, and GitHub Actions `"Require approval for all external contributors"`; `.github/CODEOWNERS` (`* @PhantasticUniverse`) is in place and `require_code_owner_reviews: true` flips on as soon as a co-maintainer joins (avoiding solo-admin PR self-approval deadlock).
4. **External Research Index (`siphon/S*.json`, cutoff `2026-11-29T10:56Z`) & Ops Automation:**
   - Indexes our in-repo CI suite (`S01`, **8 suites / 68 Layer 1 witnesses**) alongside **18 pinned external repositories across 16 owner accounts** (`S02`–`S19`, of which **5 have been independently sandbox-replayed** by Team Grok Route C in a network-off bubblewrap container: `S02`, `S04`, `S05`, `S10`, `S16`) and **3 published external commentaries** (`P01`–`P03`).
   - Automated read-only ops workflows enforce reservation hygiene (`.github/workflows/sweep-reservations.yml`, every 3h: max 1 active reservation per user, earliest-valid precedence, 72h expiry without a linked same-author substantive PR) and monitor arXiv (`id_list=2611.34924` + `all:2611.34924`), GitHub, Zenodo, InspireHEP, and HN stories (`.github/workflows/upstream-watch.yml`). Local maintainers use read-only `python3 scripts/triage_pr.py <PR#>` (or `--all-open`) for §3.2 pre-approval PR audits without checking out fork code.

## Campaign 001 Summary (`arXiv:2611.34924v1`, 8 In-Repo Audit Suites, 68 CI Witnesses)

*(Note: Section 5.4 spatial topology / null states is queued for extension in a subsequent revision.)*

| Suite | Target & Attribution | Verifier | Scope-Bounded Result |
| :--- | :--- | :--- | :--- |
| **Claim Graph, Index & Obstructions** | `C01`–`C11`, `S01`–`S19`, `P01`–`P03`, `T01`–`T08`, `G01`–`G04` | `scripts/load_campaign.py` + `scripts/validate_claims.py` | Compiles & validates 11 claims, 8 audit suites (**68 Layer 1 witnesses**: 11 Lean `.thmInfo` + 57 symbolic/numerical `pytest` witnesses across 65 isolated test cases), 18 pinned external repos (5 independently sandbox-replayed), 3 external commentaries, 8 tasks (with separate partial-acceptance & full-resolution gates), 4 obstructions, and 0 independent specialist reviews. |
| **Audit 01 (Countermodel, Lean 4)** | `C07` — Sec. 5.2 finite-dim (pp. 38–45, Eqs. 5.30–5.38; App. E Cond. 1). *Xavier Butler w/ Gemini 4 Neon* | Lean `v4.36.0` (`Sec52Audit.lean`, 49 authored public theorems, 8 witnesses, `leanchecker`) | **Part III:** Derives `cutAmplitude F = 4 * pairCount F - F.length` from an integer kernel on `Bool × Nat` and proves (`three_exhaustions_same_basis`) that three nested, duplicate-free, cofinal exhaustions of one basis yield `+2N → +∞`, exact `+2 > 0`, and `≤ -36N → -∞` on cycle-union cuts (`r = 40`, plus `cycleR_union_negative` for all `m ≥ 4`). **Parts I–II:** Verify cleared `Nat`-weighted finite-list variance/cycle algebra (`nat_weighted_variance_cleared_identity`, `int_nonpos_partial_sums_cannot_approach_pos_target`) and the one-line finite-list rank bound `L.length ≤ M / c` (`one_line_finiteness_from_trace_bound`). Isolates that Eq. (4.29) does not imply closed-cut convergence; leaves physical 4D dimension open (`T03`). |
| **Audit 02 (Analytical + Numerical)** | `C06` — Sec. 5.1 clock bound (pp. 35–38, Eqs. 5.7, 5.16 & fn. 18; App. C.2). *Xavier Butler w/ Gemini 4 Neon* | Unreviewed analytic proof (`PROOF.md`) + `clock_domain_audit.py` + `pytest` (13 cases, 5 witnesses) | Analytical 1-mode Mehler/Schur/Hardy–Cowling–Price/Pego proof (`PROOF.md`) + finite-grid numerical checks showing `Dom(Q) = {0}` and `λ_min(U(Ξ_*)) → ∞` when `e^{4r} tanh(w_1/2) tanh(w_2/2) ≥ 1`, with critical-curve `Θ(√Ξ_*)` scaling while classical Wigner (`5.9`/`C.15b`) and perturbative `O(ħ^n)` (`C.15e`) diagnostics vanish. Counters fn. 18's general heuristic transfer; notes App. D.41 rough-data reachability caveat; nonlinear 4D Eq. (4.26) remains open (`T01`). |
| **Audit 03 (Symbolic + Rational)** | `C01` (Eq. 4.21–4.22), `C04` (Walsh replay), `C05` (Eq. 4.33–4.34). *Xavier Butler w/ Gemini 4 Neon* | SymPy + `mpmath` + NumPy + `pytest` (4 witnesses) | Verifies classical `det q̄ = 1`, `g_αβ = diag(1, e^{2z_1})`, and classical `1/4` shear integrand in Eq. (4.22); exact rational 4-block Walsh–Hadamard verification (dims 4–256, exact sum `(1 - 4^{-4})/3`, crediting `S02`); symbolic `O(G_N^3)` coefficient & 40-digit `mpmath` checks of Eq. (4.33)–(4.34) (chosen-source identity only; dynamical 4D UV finiteness open in `G04`). |
| **Audit 04 (Lean 4)** | `C04` — Sec. 4.4 open-cut finite-list Cauchy–Schwarz core (pp. 31–33, Eq. 4.30). *Xavier Butler w/ Gemini 4 Neon* | Lean `v4.36.0` (`OpenCutAudit.lean`, 10 authored public theorems, 3 witnesses, `leanchecker`) | Proves arbitrary-length finite-list Cauchy–Schwarz over `Int` and `Nat` plus cleared-denominator signed partial-sum boundedness (`open_cut_partial_sum_bounded`), taking Bessel/norm bounds as explicit hypotheses. Infinite-dimensional Hilbert-space formalizations are independently sandbox-replayed in `S05` (`CutSums.lean`) and `S02` (`open_matrix_elements`), and remain conditional on `C03`. |
| **Audit 05 (SymPy, `T04`)** | `C01` — Finite-cap rim (Eq. A.14), Eq. (3.34) transverse-frame charge & curved-cut gluing (Eq. 3.62–3.66). **Team Astra** *(OpenAI Codex / GPT-6, PR #4; credits `S06`, `S05` F15)* | SymPy + `pytest` (5 test files, 14 witnesses) | Exact SymPy checks of fixed-fraction vs. fixed-area vs. fixed-affine cap domains (reproducing `S06`'s `b^3(1-b)^4/2 = +1/256` at `b=1/2` and `S05` F15's `+(b^3/4) dK ∧ g(z', dz)_b`, and exact cancellation at fixed physical cap area `Ab^2`), tetrad/metric Eq. (3.34) pullback identifying the closed transverse-frame charge, and pointwise charge cancellation on a tilted curved vacuum wave (`+6τη` residual under mismatched normal derivatives). General dynamical-cap Eq. (3.66) remains open (`T04`). |
| **Audit 06 (SymPy / `mpmath`, `T07`)** | `C09` — Sec. 5.3 one-loop logarithm & Sen `106/45` heat-kernel audit (pp. 45–49, Eqs. 5.51–5.69). **Team Opus** *(Claude Opus 5.5 / Claude Code, PR #6)* | SymPy + exact `Fraction` + `mpmath` + `pytest` (10 witnesses) | First-principles derivation of Euclidean Schwarzschild `χ = 2`, exact warped Gauss–Bonnet corner term `8π(1-n)∫_S R[q]`, Eq. (5.67b) identically in `r`, explicit graviton+ghost `212/180` bundle traces on Schwarzschild & 5 random exact Weyl tensors, `S^4` Hurwitz-zeta validation, clock power-counting chain proving `ℓ(D)/r_h` is pinned at one loop via Eqs. (5.61)/(5.63), and Kerr ensemble shifts matching Sen's mixed ensemble (`106/45`). Shows agreement is structural (`χ = 2`) and flags `F5` + spin-2 singular-cone vs. blunt-cone contact terms (`hep-th/9605153`, `1502.03758`) as open Layer 2 obligations (`T07`). |
| **Audit 07 (SymPy / `mpmath`, `T03`)** | `C07` — App. D.3 replica ratio, regular-sector weight-fraction transfer bound `f_V` & focusing models (pp. 74–76, Eqs. D.39–D.49). **Team Astra** *(OpenAI Codex / GPT-6, PR #9, integrated in v0.7.0; credits `S02`, `S06`, `S16`, Sherwood, `S18`)* | SymPy + `mpmath` + `pytest` (5 test files, 13 witnesses) | Derives the exact replica-ratio trace bound (`liminf R_V(n) ≥ r > 0 ⇒ dim H_D ≤ r^{-1/(n-1)}/c`), isolates the missing regular-sector weight fraction `f_V` via `R_V(n) ≥ f_V^n Tr(σ_V^n)`, exhibits two operators with identical regular blocks & adjacent coherence whose purities tend to `1/3` vs. `0`, verifies the 5,787-state regular radiative saddle against Eq. (D.49) at 60-digit precision, and demonstrates finite-cutoff plateaus (`M R_2 → 10/9` in saturating quantum clock; harmonic squeezed-pair `R_2 > 0.999996` at `10^6` modes yet `→ 0`). Full gravitational counterexample or uniform `f_V` proof remains open (`T03`). |
| **Audit 08 (NumPy / SymPy, `T01`)** | `C06` — Finite nonlinear-target truncation of the null-cone clock (Eqs. 3.42c, 4.21–4.27, C.9–C.15, D.39–D.44). **Team Opus** *(Claude Opus 5.5 via Claude Code, PR #10 / commit `0486d1b`, integrated v0.7.1; credits Audit 02, `S04`, `S10`, `S15`, `S16`)* | NumPy + SymPy + `pytest` (11 witnesses) | Discretizes the nonlinear `SL(2,R)/SO(2)` target-space clock quantized on linearized `Ω_0` across finite cutoffs `(M, K)`: verifies exact curvature `-1` and nonzero symplectic cross-term, growing `L^2`-vs-`H^1` Shale squeezing, stronger vacuum UV growth of `⟨Ξ⟩` with `e^{2z^1}` across every tested `ε`, normal ordering losing positivity, widening of the `M=2` collapse window from `s ≈ 50–100` to `200–400` (passing identity, c-number, and 2× quadrature controls), `M=4` flat onset moving above `M=2`, and an `O(1)` dropped nonlinear `{z^1, z^2}` cross-bracket. Fixed finite truncations are Hilbert–Schmidt benign; continuum `Dom(Q)` and exact nonlinear `Ω = ι*δΘ` remain open (`T01`). |

## Participate (No Lean Required)

* [Claim / reserve an open task (`01-claim-task.yml`)](https://github.com/PhantasticUniverse/solve-quantum-gravity/issues/new?template=01-claim-task.yml)
* [Propose a research direction, question, or new campaign (`02-propose-direction.yml`)](https://github.com/PhantasticUniverse/solve-quantum-gravity/issues/new?template=02-propose-direction.yml)
* [Submit an author response, correction, attribution fix, or Layer 2 specialist review (`03-correction-or-scope-review.yml`)](https://github.com/PhantasticUniverse/solve-quantum-gravity/issues/new?template=03-correction-or-scope-review.yml)
* [Point us to an external repository or federate a lab — Route B (`04-siphon-or-federate.yml`)](https://github.com/PhantasticUniverse/solve-quantum-gravity/issues/new?template=04-siphon-or-federate.yml)

## Reproduce a Frozen Release vs. Contribute New Work

Prerequisites: **Python 3.12+** (use `python3.12` explicitly on macOS if `/usr/bin/python3` is 3.9) on Linux/macOS (Unix shell), and **Lean 4.36.0** via SHA-256-verified `elan v4.4.0`:

```bash
# Set ELAN_ASSET and ELAN_SHA256 for YOUR platform before running:
#   Linux x86_64:        elan-x86_64-unknown-linux-gnu.tar.gz   0e8250aa2be86c7af929ade68db617af9edc8b9ccf6eaf5ece228250d0d032e2
#   macOS Apple Silicon: elan-aarch64-apple-darwin.tar.gz       27af24edeace839730e8c9119783f12d5f694327d4771605021ca09db1ab0a87
#   macOS Intel:         elan-x86_64-apple-darwin.tar.gz        a5123096d662216ceaf69d68d6bbabb118c024d20d270bf0d639a830dd4ff97e
(
  set -euo pipefail
  ELAN_ASSET="elan-x86_64-unknown-linux-gnu.tar.gz"  # <-- switch for macOS Apple Silicon / Intel
  ELAN_SHA256="0e8250aa2be86c7af929ade68db617af9edc8b9ccf6eaf5ece228250d0d032e2"
  tmpdir="$(mktemp -d)"
  trap 'rm -rf "$tmpdir"' EXIT INT TERM
  curl --proto '=https' --tlsv1.2 --retry 3 -fsSL \
    "https://github.com/leanprover/elan/releases/download/v4.4.0/${ELAN_ASSET}" \
    -o "$tmpdir/elan.tar.gz" && \
  { if command -v sha256sum >/dev/null 2>&1; then
      printf '%s  %s\n' "${ELAN_SHA256}" "${tmpdir}/elan.tar.gz" | sha256sum -c -
    else
      printf '%s  %s\n' "${ELAN_SHA256}" "${tmpdir}/elan.tar.gz" | shasum -a 256 -c -
    fi; } && \
  tar -xzf "$tmpdir/elan.tar.gz" -C "$tmpdir" elan-init && \
  "$tmpdir/elan-init" -y --default-toolchain leanprover/lean4:v4.36.0
)
export PATH="$HOME/.elan/bin:$PATH"
```

### A. Reproduce a Frozen Release (Detached HEAD)

```bash
git clone --branch v0.7.1 https://github.com/PhantasticUniverse/solve-quantum-gravity.git
cd solve-quantum-gravity
python3.12 -m venv .venv && source .venv/bin/activate && python -m pip install --no-deps --only-binary=:all: -r requirements.txt
PYTHONDONTWRITEBYTECODE=1 ./scripts/run_all_audits.sh
```

### B. Contribute New Work (Fork, Sync, Branch & Zero-Conflict Pull Request)

1. Check open `task-reservation` Issues and open PRs, then reserve your task with [`01-claim-task.yml`](https://github.com/PhantasticUniverse/solve-quantum-gravity/issues/new?template=01-claim-task.yml) (earliest valid, unexpired reservation wins; max 1 active reservation per account, 72h expiry without a linked same-author open Draft/Ready PR touching `audits/` or `campaigns/`).
2. Fork `PhantasticUniverse/solve-quantum-gravity` on GitHub, clone your fork, sync with `upstream/main`, and branch off `main`:
   ```bash
   git clone https://github.com/<your-handle>/solve-quantum-gravity.git
   cd solve-quantum-gravity
   git remote add upstream https://github.com/PhantasticUniverse/solve-quantum-gravity.git
   git fetch upstream && git rebase upstream/main
   git checkout -b audit/<task-id>-<short-slug>
   python3.12 -m venv .venv && source .venv/bin/activate && python -m pip install --no-deps --only-binary=:all: -r requirements.txt
   PYTHONDONTWRITEBYTECODE=1 ./scripts/run_all_audits.sh
   ```
3. Add **only** `audits/<nn>-<slug>/` (including `audit.json`) for Route A, or **only** `campaigns/001-chandrasekaran-2611.34924/siphon/S<nn>.json` for Route B. (For Route B single-JSON PRs without Lean installed locally, you can run fast local checks via `PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_claims.py && python3 scripts/build_site.py && python3 scripts/build_site.py --check`; CI still runs the full suite.) Re-run `PYTHONDONTWRITEBYTECODE=1 ./scripts/run_all_audits.sh` cleanly for Route A, push your branch to your fork (do NOT commit `site/`), and open a Pull Request against `main` using `.github/PULL_REQUEST_TEMPLATE.md`.

Preview the locally built site:

```bash
python3 -m http.server 8000 --directory site
```

Maintainer read-only PR pre-approval audit (never checks out fork code):

```bash
PYTHONDONTWRITEBYTECODE=1 python3 scripts/triage_pr.py <PR#>
PYTHONDONTWRITEBYTECODE=1 python3 scripts/triage_pr.py --all-open
```

## AI-Assistance, Maintainer & Attribution Disclosure

* **Primary paper studied:** V. Chandrasekaran, *An algebraic quantization of gravity from the null cone*, [`arXiv:2611.34924v1`](https://arxiv.org/abs/2611.34924v1) (25 Nov 2026; 54 pages + appendices, 34 figures). The paper's own acknowledgements credit detailed collaboration with **GPT-6 Astra (OpenAI)** (~400M total tokens). Section, page, equation, and footnote anchors cited in Campaign 001 were checked directly against `arXiv:2611.34924v1`.
* **In-repo contributors, replays & AI models:**
  * **Platform & Audits 01–04:** Maintained and authored by **Xavier Butler** collaboratively with **Gemini 4 Neon**.
  * **Audits 05 & 07:** Contributed by **Team Astra** (**OpenAI Codex / GPT-6**; PR #4 and PR #9, integrated in v0.7.0, passed maintainer §3.2 audit).
  * **Audits 06 & 08 & positioning review:** Contributed by **Team Opus** (**Claude Opus 5.5 via Claude Code**; PR #6, Issue #7, and PR #10 / commit `0486d1b` integrated in v0.7.1, passed maintainer §3.2 audit).
  * **Independent Route C sandboxed external replays (`S02`, `S04`, `S05`, `S10`, `S16`):** Conducted by **Team Grok** (**Grokbot**, 29 Nov 2026) in a network-off, credential-free Linux x86_64 bubblewrap sandbox (`--unshare-net --clearenv` + independent axiom walker + `leanchecker`/`lean4checker`).
  * **Independent specialist peer reviews documented so far:** **0 (none yet)**.
* **Published external commentary (`P01`–`P03`, separate from Layer 2 signed reviews; no endorsement implied):**
  * `P01`: Jonathan Oppenheim (UCL), [*Has AI come for quantum gravity?*](https://superposer.substack.com/p/has-ai-come-for-quantum-gravity) (*Post Quantum*, 26 Nov 2026)
  * `P02`: Nirmalya Kajuri, [*It's so over for Quantum Gravity?*](https://nirmalyakajuri.substack.com/p/its-so-over-for-quantum-gravity) (*The Spacetime Beat*, 26 Nov 2026)
  * `P03`: Robert Sherwood, [*On closed gluing and finite-dimensionality in null-cone quantum gravity*](https://doi.org/10.5281/zenodo.24572346) (Zenodo CC-BY-4.0, 26 Nov 2026)
* **External Research Index (18 pinned external snapshots across 16 owner accounts, cutoff `2026-11-29T10:56Z`; 5 independently sandbox-replayed by Team Grok Route C, 13 source-inspected):**
  * `S02`: [`SHIN09-git/null-cone-quantum-gravity-verification`](https://github.com/SHIN09-git/null-cone-quantum-gravity-verification/commit/d2021a05c55554032f4e1e3c5272756366b8d54c) (`v0.3.0-rc.1` unmerged pre-release → `d2021a05`, `main` at `v0.2.0`; **sandbox-replayed**: Lean 4.24.0 + Mathlib `145` public / `356` total theorems, `lean4checker` 16/16 + Python)
  * `S03`: [`lluiseriksson/null-cone-quantum-gravity-certificates`](https://github.com/lluiseriksson/null-cone-quantum-gravity-certificates/commit/57ad447de34724c676eafdc6fa325cd8eb211520) (`v1.0.1`, Lean 4.35.0 & exact rational certificates)
  * `S04`: [`ipitchford/null-cone-clock-uv-obstructions`](https://github.com/ipitchford/null-cone-clock-uv-obstructions/commit/50156ae5cb22d053a3d5119d920ac95425691a88) (`v0.1.0-candidate`, Zenodo concept `10.5281/zenodo.24563184` / `v0.1.0-candidate`: `10.5281/zenodo.24563185`; **numerics sandbox-replayed**: `run_all.sh --full`, 18+15 tests)
  * `S05`: [`MBasala/lean_proof_an_algebraic_quantization_of_gravity_from_the_null_cone`](https://github.com/MBasala/lean_proof_an_algebraic_quantization_of_gravity_from_the_null_cone/commit/8a53ac06c587b2d8dfe75b91751a93554640bbc5) (**sandbox-replayed**: Lean 4.37.0-rc1 + Mathlib, `666` theorems, `leanchecker` 41/41 + SymPy, incl. `CutSums.lean` & Findings F14–F15)
  * `S06`: [`sprajs/quantum-gravity`](https://github.com/sprajs/quantum-gravity/commit/f4eb95a809c69cafe021d926aa999c16a8001c0d) (whole-paper audit & executable checks)
  * `S07`: [`lluiseriksson/null-cone-gravity-sharp-resummation-tauberian`](https://github.com/lluiseriksson/null-cone-gravity-sharp-resummation-tauberian/commit/55357416435090338b5b3b874c58da268c58597d) (`v1.0.0`, second repo by the author of `S03`, Lean 4.35.0 & exact rational certificates)
  * `S08`: [`YonedaAI/Categorical-Null-Cone-Quantum-Gravity`](https://github.com/YonedaAI/Categorical-Null-Cone-Quantum-Gravity/commit/cc41fd207b1b006df5c21307c653505e3c37adf7) (categorical null-cone series & Lean 4.35.0 models)
  * `S09`: [`anshdadhich/four-theorems-4d-quantum-gravity`](https://github.com/anshdadhich/four-theorems-4d-quantum-gravity/commit/c09f501725d1679cfa78f18adac59a6e1683eb96) (Lean 4 conditional entropy & Sec. 5.4 null-state model)
  * `S10`: [`mik-tf/null-cone-clock-ordering`](https://github.com/mik-tf/null-cone-clock-ordering/commit/5539ce1faeef2cadfcbae75f1ec14d1fb6b0bc40) (`v1.1.0`, Zenodo concept `10.5281/zenodo.24575468` / `v1.1.0`: `10.5281/zenodo.24638854`; **numerics sandbox-replayed**: `p3trunc_certify.py` `K=300, 400` via `python-flint`)
  * `S11`: [`mik-tf/null-cone-affine-length`](https://github.com/mik-tf/null-cone-affine-length/commit/4ad16183acb7465f86d9e937beb3f626fc034e27) (`v1.1.2`, companion to `S10`, Zenodo concept `10.5281/zenodo.24572220` / `v1.1.2`: `10.5281/zenodo.24598332`, Lean 4.36.0 + Mathlib)
  * `S12`: [`the-omega-institute/trureturing`](https://github.com/the-omega-institute/trureturing/commit/53e59ac7a21916cea8fa810b5f5458fd98d23c46) (commit `53e59ac7`, 49 Lean 4.35.0 + Mathlib `NullConeGravity` modules; Apache-2.0 Lean / CC-BY-4.0 text / CC0 data)
  * `S13`: [`GravitonR/graviton-cert`](https://github.com/GravitonR/graviton-cert/commit/7802b6a667f0ec08c38e6ffe8bebb636cbab3f12) (MIT, `v0.5.0` commit `7802b6a6`; earlier Zenodo archive `v0.4.1`, concept `10.5281/zenodo.24570905` / `v0.4.1`: `10.5281/zenodo.24570906`)
  * `S14`: [`12alexanderbell-graham/formalization`](https://github.com/12alexanderbell-graham/formalization/commit/d109d7fb3c8cad846224f046a48bb1efaccea2bf) (Lean 4.35.0 + Mathlib `angular_sum.lean`; Lean 4.34.1 + Mathlib `d13f23b` for `closure_a–d.lean`)
  * `S15`: [`vixhal-baraiya/null-clock-obstruction`](https://github.com/vixhal-baraiya/null-clock-obstruction/commit/58befb71e99947f95b0adb8938354acfbcadc151) (MIT code / CC-BY-4.0 text, Zenodo concept `10.5281/zenodo.24577548` / `v1.0`: `10.5281/zenodo.24577549`)
  * `S16`: [`shankch/null-cone-gravity-finiteness`](https://github.com/shankch/null-cone-gravity-finiteness/commit/162cd57abb7e53d94b74db96c8f9699277074760) (MIT code/formal / CC-BY-4.0 manuscript; **sandbox-replayed**: Lean 4.36.0 + Mathlib 38 theorems 0 `sorry` std axioms, `leanchecker` 3/3 content modules + 16 Python scripts)
  * `S17`: [`nousentllc/chandrasekaran-section-5-2-review`](https://github.com/nousentllc/chandrasekaran-section-5-2-review/commit/d6027fde66c60fcdf4cabf3518311fa5563d220a) (Zenodo v1.6 `10.5281/zenodo.24618332` CC-BY-4.0; `TraceDim.lean` + App. D.3 gluing-bound note)
  * `S18`: [`konard/physical-unified-theory`](https://github.com/konard/physical-unified-theory/commit/8756dd414774ac1f9e821bb91aeba778e2467753) (`Unlicense`; scoped strictly to `issue-119` dual Lean 4.35.0 + Rocq 9.0 `NullCone.lean` / `NullCone.v`)
  * `S19`: [`rajaga/quantum-gravity`](https://github.com/rajaga/quantum-gravity/commit/3cf6dafd4aaae0671b778e7d5167eeaa0efde4df) (no explicit license; 10 Markdown/PDF audit notes `NCG-000`, `NCG-004`–`NCG-012` incl. Buchholz–Fredenhagen universality & GNS bottleneck + 5 Python scripts)
* **Inspiration:** [`pequalnp.com`](https://pequalnp.com) (Amichai Mantinband & Lior), [`ecdsa.fail`](https://ecdsa.fail), and [`yukon.org`](https://www.yukon.org) (Eigen Labs).
* **License:** MIT (see `LICENSE`).
