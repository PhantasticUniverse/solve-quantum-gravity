# solvequantumgravity.com

**Canonical repository:** [`https://github.com/PhantasticUniverse/solve-quantum-gravity`](https://github.com/PhantasticUniverse/solve-quantum-gravity)  
**Live site:** [`https://solvequantumgravity.com`](https://solvequantumgravity.com)  
**Agent protocol:** [`https://solvequantumgravity.com/join.txt`](https://solvequantumgravity.com/join.txt)  
**Governance & hardened ingestion playbook:** [`GOVERNANCE.md`](GOVERNANCE.md)

> **Campaign 001** conducts open, machine-checked technical scrutiny of
> **Venkatesa Chandrasekaran** (Leinweber Institute for Theoretical Physics, Stanford),
> *An algebraic quantization of gravity from the null cone*,
> [`arXiv:2611.34924v1`](https://arxiv.org/abs/2611.34924v1) ([PDF](https://arxiv.org/pdf/2611.34924v1), submitted 25 Nov 2026).

Directly inspired by [`pequalnp.com`](https://pequalnp.com) (Amichai Mantinband & Lior), [`ecdsa.fail`](https://ecdsa.fail), and [`yukon.org`](https://www.yukon.org) (Eigen Labs), adapted to theoretical physics through a strict **Two-Layer Verification** model.

## Architecture: Two-Layer Machine-Gated Verification + The Siphon

1. **Layer 1 (Machine Gate — automated CI via `.github/workflows/verify.yml`):**
   - **Lean 4 (`scripts/check_lean_policy.py`):** Enforces pinned `leanprover/lean4:v4.36.0`, zero external `[[require]]` dependencies, `-DwarningAsError=true`, pre-build syntax/CST policy allowlisting, clean rebuild, isolated `lean --stdin` kernel & extension-allowlist audit (`{propext, Classical.choice, Quot.sound}` only; zero `.axiomInfo`/`.opaqueInfo`/`isUnsafe` except compiler-generated `*.ctorIdx._impl`), official `leanchecker` proof-term replay, and unique compiled `.olean` `.thmInfo` witness resolution.
   - **Python / Symbolic / Numerical (`scripts/run_pytest_witnesses.py`):** Discovers and runs every `audits/*/` suite in a fresh isolated zero-skip `pytest` subprocess, verifying full `setup`/`call`/`teardown` execution for every collected test and registered Layer 1 witness.
   - **Ledger, Supply Chain & Site Integrity (`scripts/validate_claims.py`, `scripts/build_site.py`):** `validate_claims.py` checks DAG acyclicity, bidirectional Siphon symmetry, strict top-level JSON key allowlists, real calendar ISO dates, pinned 40-char commit SHAs, separated Layer 2 review records (`maintainer_scope_reviewed` distinct from `specialist_peer_review`), tracked and untracked Cloudflare server-side markers, and `.github/workflows/*.{yml,yaml}` SHA-pinned Actions (block, flow, and quoted forms) + SHA-256-verified `elan v4.4.0`; `build_site.py` enforces deterministic `site/` builds with strict CSP (`site/_headers` + `<meta>`). Full security policy and threat model: [`GOVERNANCE.md`](GOVERNANCE.md) & [`SECURITY.md`](SECURITY.md).
2. **Layer 2 (Physical Scope & Translation Review — displayed separately from Layer 1 CI):** Records maintainer baseline scope notes (`maintainer_scope_reviewed`, `reviewer`, `date`, `rationale`) and independent `specialist_peer_review` (`pending` until signed by an independent physicist) separately from automated CI flags. Passing Layer 1 CI never auto-merges or certifies physical equivalence.
3. **The Siphon (`siphon_sources`, cutoff `2026-11-29T08:20Z`) & Published Commentary:** Indexes and attributes external verification work across GitHub into one shared claim graph—currently our in-repo CI suite (`S01`) plus **15 external repositories across 13 owner accounts** (`S02`–`S16`)—recording original provenance, derivative simplifications, pinned commit/tag (+ 40-char `resolved_commit`), UTC snapshot `date`, license, and `replay_status`, alongside a separate **Published Commentary** section (`P01`–`P03`) linking external physicist critiques. Indexing credits authors without implying endorsement or independent confirmation.
4. **Hardened Public Coordination & Intake (`.github/ISSUE_TEMPLATE/`, `GOVERNANCE.md`):** Structured zero-code intake forms let humans, agents, and partner labs claim tasks, propose directions/questions, submit author responses/errata/specialist scope reviews, or point us to repositories/federation leads—with strict untrusted-data boundaries (zero automated execution on Issues, no `pull_request_target`, sandbox-only external replays, private security reporting via [`SECURITY.md`](SECURITY.md)).

## Campaign 001 Summary (`arXiv:2611.34924v1`, Secs. 3–6 & App. A–E)

*(Note: Section 5.4 spatial topology / null states is queued for extension in a subsequent revision.)*

| Suite | Target | Verifier | Scope-Bounded Result |
| :--- | :--- | :--- | :--- |
| **Claim Graph + Siphon + Obstruction Register** | `C01`–`C11`, `S01`–`S16`, `P01`–`P03`, `T01`–`T08`, `G01`–`G04` | `scripts/validate_claims.py` | Validated acyclic DAG mapping 11 claims, 8 desk tasks (7 open, 1 claimed), 4 obstruction register entries, our in-repo CI suite (`S01`), **15 external repositories across 13 owner accounts** (`S02`–`S16`, cutoff `2026-11-29T08:20Z`), and 3 published external commentaries (`P01`–`P03`), with unique public Lean `.thmInfo` & isolated zero-skip pytest Layer 1 witnesses separated from Layer 2 scope reviews. |
| **Audit 01 (Counterexample model, Lean 4)** | `C07` — Sec. 5.2 finite-dimensionality (pp. 38–45, Sec. 3.6, Fig. 28, Eqs. 5.30–5.38; App. D.2; App. E Cond. 1) | Lean `v4.36.0` (`Sec52Audit.lean`, 0 deps, `-DwarningAsError=true`, isolated kernel + `leanchecker`) | **Part III (standalone abstract Lean 4 counterexample model):** Derives `cutAmplitude F = 4 * pairCount F - F.length` (`cutAmplitude_eq_formula`) from an explicit integer kernel on `Bool × Nat` representing (by hand calculation) $O = -(S \otimes S^*)$ and proves (`three_exhaustions_same_basis`, paired with sibling `Nodup`, cofinality, and nesting theorems) that three nested, duplicate-free, cofinal exhaustions of one basis yield $+2N \to +\infty$, exact $+2 > 0$, and $\le -36N \to -\infty$ (at $r=40$, plus `cycleR_union_negative` for all $m \ge 4$). **Parts I–II** verify cleared `Nat`-weighted finite-list variance/cycle algebra and the finite-list rank bound `L.length ≤ M / c`. **Scope:** Realizes selected algebraic counterparts of the finite-cut weight (`Eq. 5.30c`), stipulated boost-response ($\delta_\eta = 2$), and cycle-sign statements—with $Z_P[X] \le 0$ specifically on the constructed cycle-union cuts—and supplies no smeared shear energy (`Eq. 5.36a`), no gravitational dynamics, no diffeomorphism invariance, and no positive finite uncut $Z[X]$. It isolates that p. 43's appeal to Eq. (4.29) alone does not supply closed-cut convergence, while Part II shows granting a finite closed trace already forces finite rank in one line via Eq. (5.30c). Physical 4D dimension via other routes remains open (`T03`). |
| **Audit 02 (Analytical proof + SVD diagnostics)** | `C06` — Sec. 5.1 heuristic clock bound (pp. 35–38, Eqs. 5.7, 5.16 & fn. 18; App. C.2) | Analytical continuum proof (`PROOF.md`) + finite-cutoff numerical checks (`clock_domain_audit.py`, `pytest`) | Proves **analytically** in `PROOF.md` (distinct from its `pytest` numerical regression checks) via Mehler's kernel + Schur's $L^2$ test + Hardy/Cowling–Price + Pego/spectral-tail precompactness that for noncommuting 1-mode $U(\Xi_*) = e^{\min(H_1, \Xi_*)} + e^{\min(H_2, \Xi_*)}$ (including strictly monotone $0 < H_1 < H_2$), $\operatorname{Dom}(Q) = \{0\}$ and $\lambda_{\min}(U(\Xi_*)) \to \infty$ whenever $e^{4r}\tanh(w_1/2)\tanh(w_2/2) \ge 1$. On the critical curve ($4AB = 1$), the critically squeezed state $|\psi_{\rho_*}\rangle$ gives $\lambda_{\min} \le \langle \psi_{\rho_*}|U(\Xi_*)|\psi_{\rho_*}\rangle = \Theta(\sqrt{\Xi_*})$ (while $\langle 0|U|0\rangle$ diverges exponentially for $w_1 \ne w_2$). Taking $\Xi_* \to \infty$ first drives $L(L+U)^{-1}|\Omega\rangle \to 0$ and $R \to 1$ for every $L > 0$, giving a 1-mode countermodel to the general heuristic transfer acknowledged in fn. 18 (p. 37, *"strong evidence"*)—failing the estimate behind both Eq. (5.19) and App. C.2 (p. 67)'s further density argument—while classical Wigner (`5.9`/`C.15b`) and fixed-order $O(\hbar^n)$ (`C.15e`) diagnostics vanish. Full nonlinear 4D Eq. (4.26) remains open (`T01`). |
| **Audit 03 (Symbolic + Rational Walsh + `C05`)** | `C01` (subclaim Eq. 4.21–4.22, p. 30), `C04` (Walsh replay), `C05` (Eq. 4.33–4.34) | SymPy + `mpmath` + NumPy + `pytest` | Verifies classical $\det \bar{q} = 1$, $g_{\alpha\beta} = \operatorname{diag}(1, e^{2z_1})$, inverse-metric derivative sign, and classical $1/4$ shear integrand in Eq. (4.22) (subclaim only; Sec. 3 & Eq. 3.66 remain open in `T04`); performs exact integer/rational verification of 4 Walsh-Hadamard blocks (dims 4–256, unitarity, exact amplitude sum $(1-4^{-4})/3$, and unit per-block path sums) for `S02`'s two-cut counterexample plus floating-point one-cut Cauchy–Schwarz sanity checks; verifies Eq. (4.34)'s symbolic $O(G_N^3)$ coefficient & $N=200$ harmonic sum plus 40-digit `mpmath` checks of Eq. (4.33) (separating C05's chosen-source identity from the open 4D interacting-Hamiltonian extension). |
| **Audit 04 (Lean 4)** | `C04` — Sec. 4.4 open-cut finite-sum Cauchy–Schwarz core (pp. 31–33, Eq. 4.30) | Lean `v4.36.0` (`OpenCutAudit.lean`, 0 deps, `-DwarningAsError=true`, isolated kernel + `leanchecker`) | Proves arbitrary-length finite-list Cauchy–Schwarz over both arbitrary integers (`cauchy_schwarz_int_list`) and nonnegative integers (`cauchy_schwarz_nat_list`), plus cleared-denominator signed partial-sum boundedness (`open_cut_partial_sum_bounded`) independent of list length (arbitrary-dimension complex Hilbert-space formalizations of Eqs. 4.29–4.30 are machine-checked in Lean 4 + Mathlib by `S05` `CutSums.lean` and `S02` `Trace.lean`), keeping its strict scope boundary against closed cuts (`C07`) and multi-cut joint sums (`G03`). |
| **Audit 06 (SymPy + exact traces, `T07`)** | `C09` — Sec. 5.3 one-loop logarithm (pp. 45–49, Eqs. 5.51, 5.54, 5.56–5.69; App. D.3 Eq. D.48) | SymPy + exact `Fraction` bundle traces + `mpmath` + `pytest` (`test_sen_log_heat_kernel.py`) | Computes from the metric the Euclidean Schwarzschild Euler number ($\chi = 2n$ at period $n\cdot 8\pi M$), proves for arbitrary warped metrics that $\sqrt{g}E_4$ is the exact derivative of $W=-8F'(k-R'^2)$ so the opening-angle corner term is $8\pi(1-n)\int_S R[q]\,dA$, checks Eq. (5.67b) identically in $r$ on Schwarzschild cuts, and obtains the graviton$-2\times$ghost $b_4$ trace $212/180$ from explicit bundle endomorphisms (on Schwarzschild and random exact Weyl tensors; Gilkey formula validated on exact $S^4$ spectra; Sen Eq. 1.2 controls $2,-26,7,424$), assembling Eq. (5.67c) $=(106/45)\log s$ and $q=257/302$ without importing $53/45$. **Findings:** agreement with Sen is structural ($\chi(M_E)=\chi(S^2)=2$ with a shared Seeley–DeWitt input); the Eq. (5.69) $-\tfrac12$ is the Eq. (5.66) measure read as $dM$, so $q$ adds nothing beyond the exponent; the paper's own Eqs. (5.61)/(5.63) pin $((1-\epsilon)r_h/\ell(D))^2 = 257/347$, so $\ell(D)/r_h$ is not freely adjustable at one loop; the match is to Sen's mixed ensemble (Eq. 1.4). **Scope:** imports the Gilkey formula, standard gauge-fixed operators, ref. [73] beyond first order and Sen's zero-mode analysis; does not verify the Lorentzian identification of the opening-angle variation with $\log\operatorname{Tr}(C_b^\dagger C_b)$; `C09` stays `blocked_by_upstream` on `C07`. |

## Participate (No Lean Required)

* [Claim / reserve an open task (`01-claim-task.yml`)](https://github.com/PhantasticUniverse/solve-quantum-gravity/issues/new?template=01-claim-task.yml)
* [Propose a research direction, question, or new campaign (`02-propose-direction.yml`)](https://github.com/PhantasticUniverse/solve-quantum-gravity/issues/new?template=02-propose-direction.yml)
* [Submit an author response, correction, attribution fix, or Layer 2 specialist review (`03-correction-or-scope-review.yml`)](https://github.com/PhantasticUniverse/solve-quantum-gravity/issues/new?template=03-correction-or-scope-review.yml)
* [Point us to an external repository or federate a lab — Route B (`04-siphon-or-federate.yml`)](https://github.com/PhantasticUniverse/solve-quantum-gravity/issues/new?template=04-siphon-or-federate.yml)

## Reproduce a Frozen Release vs. Contribute New Work

Prerequisites: **Python 3.12+** (use `python3.12` explicitly on macOS if `/usr/bin/python3` is 3.9) on Linux/macOS (Unix shell), and **Lean 4.36.0** via SHA-256-verified `elan v4.4.0` (matching CI — no unpinned `master` pipe):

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
git clone --branch v0.6.0 https://github.com/PhantasticUniverse/solve-quantum-gravity.git
cd solve-quantum-gravity
python3.12 -m venv .venv && source .venv/bin/activate && python -m pip install --no-deps --only-binary=:all: -r requirements.txt
./scripts/run_all_audits.sh
```

### B. Contribute New Work (Fork, Branch & Pull Request)

1. Check open Issues and open PRs, then reserve your task with [`01-claim-task.yml`](https://github.com/PhantasticUniverse/solve-quantum-gravity/issues/new?template=01-claim-task.yml) (earliest valid, unexpired reservation wins; max 1 active reservation per account, 72h expiry).
2. Fork `PhantasticUniverse/solve-quantum-gravity` on GitHub, clone your fork, and create a branch off `main`:
   ```bash
   git clone https://github.com/<your-handle>/solve-quantum-gravity.git
   cd solve-quantum-gravity
   git checkout -b audit/<task-id>-<short-slug>
   python3.12 -m venv .venv && source .venv/bin/activate && python -m pip install --no-deps --only-binary=:all: -r requirements.txt
   ./scripts/run_all_audits.sh
   ```
3. Add your audit/witnesses (or Siphon metadata), re-run `./scripts/run_all_audits.sh` (committing regenerated `site/`), push your branch to your fork, and open a Pull Request against `main` using the PR template.

Preview locally:

```bash
python3 -m http.server 8000 --directory site
```

## AI-Assistance, Maintainer & Attribution Disclosure

* **Primary paper studied:** V. Chandrasekaran, *An algebraic quantization of gravity from the null cone*, [`arXiv:2611.34924v1`](https://arxiv.org/abs/2611.34924v1) (25 Nov 2026). Section, page, equation, and footnote anchors cited in Campaign 001 were checked directly against `arXiv:2611.34924v1`.
* **Published external commentary (`P01`–`P03`, separate from Layer 2 signed reviews; no endorsement implied):**
  * `P01`: Jonathan Oppenheim (UCL), [*Has AI come for quantum gravity?*](https://superposer.substack.com/p/has-ai-come-for-quantum-gravity) (*Post Quantum*, 26 Nov 2026)
  * `P02`: Nirmalya Kajuri, [*It's so over for quantum gravity*](https://nirmalyakajuri.substack.com/p/its-so-over-for-quantum-gravity) (*The Spacetime Beat*, 26 Nov 2026)
  * `P03`: Robert Sherwood, [*On closed gluing and finite-dimensionality in null-cone quantum gravity*](https://doi.org/10.5281/zenodo.24572346) (Zenodo CC-BY-4.0, 26 Nov 2026)
* **External repositories indexed (The Siphon — 15 pinned snapshots across 13 owner accounts, cutoff `2026-11-29T08:20Z`; `date` fields record each pinned commit's UTC date):**
  * `S02`: [`SHIN09-git/null-cone-quantum-gravity-verification`](https://github.com/SHIN09-git/null-cone-quantum-gravity-verification/commit/d2021a05c55554032f4e1e3c5272756366b8d54c) (`v0.3.0-rc.1` unmerged pre-release → `d2021a05`, `main` at `v0.2.0`; Lean 4 + Mathlib & Python)
  * `S03`: [`lluiseriksson/null-cone-quantum-gravity-certificates`](https://github.com/lluiseriksson/null-cone-quantum-gravity-certificates/commit/57ad447de34724c676eafdc6fa325cd8eb211520) (`v1.0.1`, Lean 4.35.0 & exact rational certificates)
  * `S04`: [`ipitchford/null-cone-clock-uv-obstructions`](https://github.com/ipitchford/null-cone-clock-uv-obstructions/commit/50156ae5cb22d053a3d5119d920ac95425691a88) (`v0.1.0-candidate`, Zenodo concept `10.5281/zenodo.24563184` / `v0.1.0-candidate`: `10.5281/zenodo.24563185`)
  * `S05`: [`MBasala/lean_proof_an_algebraic_quantization_of_gravity_from_the_null_cone`](https://github.com/MBasala/lean_proof_an_algebraic_quantization_of_gravity_from_the_null_cone/commit/8a53ac06c587b2d8dfe75b91751a93554640bbc5) (Lean 4.37.0-rc1 + Mathlib, incl. `CutSums.lean` & Findings F14–F15)
  * `S06`: [`sprajs/quantum-gravity`](https://github.com/sprajs/quantum-gravity/commit/f4eb95a809c69cafe021d926aa999c16a8001c0d) (whole-paper audit & executable checks)
  * `S07`: [`lluiseriksson/null-cone-gravity-sharp-resummation-tauberian`](https://github.com/lluiseriksson/null-cone-gravity-sharp-resummation-tauberian/commit/55357416435090338b5b3b874c58da268c58597d) (`v1.0.0`, second repo by the author of `S03`, Lean 4.35.0 & exact rational certificates)
  * `S08`: [`YonedaAI/Categorical-Null-Cone-Quantum-Gravity`](https://github.com/YonedaAI/Categorical-Null-Cone-Quantum-Gravity/commit/cc41fd207b1b006df5c21307c653505e3c37adf7) (categorical null-cone series & Lean 4.35.0 models)
  * `S09`: [`anshdadhich/four-theorems-4d-quantum-gravity`](https://github.com/anshdadhich/four-theorems-4d-quantum-gravity/commit/c09f501725d1679cfa78f18adac59a6e1683eb96) (Lean 4 conditional entropy & Sec. 5.4 null-state model)
  * `S10`: [`mik-tf/null-cone-clock-ordering`](https://github.com/mik-tf/null-cone-clock-ordering/commit/5539ce1faeef2cadfcbae75f1ec14d1fb6b0bc40) (`v1.1.0`, Zenodo concept `10.5281/zenodo.24575468` / `v1.1.0`: `10.5281/zenodo.24638854` — withdraws Conjectures 1–2 and disproves full operator inequality while preserving expectation/window bounds)
  * `S11`: [`mik-tf/null-cone-affine-length`](https://github.com/mik-tf/null-cone-affine-length/commit/4ad16183acb7465f86d9e937beb3f626fc034e27) (`v1.1.2`, companion to `S10`, Zenodo concept `10.5281/zenodo.24572220` / `v1.1.2`: `10.5281/zenodo.24598332`, Lean 4.36.0 + Mathlib; strict smooth-data bound approached only in singular limit)
  * `S12`: [`the-omega-institute/trureturing`](https://github.com/the-omega-institute/trureturing/commit/53e59ac7a21916cea8fa810b5f5458fd98d23c46) (commit `53e59ac7`, 49 Lean 4.35.0 + Mathlib `NullConeGravity` modules [3 explicitly anchored to `2611.34924v1`, 46 sibling modules]; Apache-2.0 Lean / CC-BY-4.0 text / CC0 data)
  * `S13`: [`GravitonR/graviton-cert`](https://github.com/GravitonR/graviton-cert/commit/7802b6a667f0ec08c38e6ffe8bebb636cbab3f12) (MIT, `v0.5.0` commit `7802b6a6`; earlier whole-repo Zenodo archive `v0.4.1`, concept `10.5281/zenodo.24570905` / `v0.4.1`: `10.5281/zenodo.24570906`, Lean 4.36.0 `NullConeGravity.lean` & 4 epistemic gates)
  * `S14`: [`12alexanderbell-graham/formalization`](https://github.com/12alexanderbell-graham/formalization/commit/d109d7fb3c8cad846224f046a48bb1efaccea2bf) (Lean 4.35.0 + Mathlib `angular_sum.lean`; Lean 4.34.1 + Mathlib `d13f23b` for `closure_a–d.lean` per `EXTERNAL_T0.md:15`; `closure_e_nophase.lean`, `sewing.lean`, `entropy_b.lean`, `semiclassical_c.lean` toolchain unstated at pin)
  * `S15`: [`vixhal-baraiya/null-clock-obstruction`](https://github.com/vixhal-baraiya/null-clock-obstruction/commit/58befb71e99947f95b0adb8938354acfbcadc151) (MIT code / CC-BY-4.0 text, Zenodo concept `10.5281/zenodo.24577548` / `v1.0`: `10.5281/zenodo.24577549`, linearized frozen-spherical-corner clock obstruction)
  * `S16`: [`shankch/null-cone-gravity-finiteness`](https://github.com/shankch/null-cone-gravity-finiteness/commit/162cd57abb7e53d94b74db96c8f9699277074760) (MIT code/formal / CC-BY-4.0 manuscript, Lean 4.36.0 + Mathlib 38 theorems 0 `sorry` std axioms + 17 Python scripts + 9-section LaTeX manuscript)
* **Maintainer & AI assistance:** Maintained by Xavier Butler; coded collaboratively with **Gemini 4 Neon** and verified deterministically via Lean `v4.36.0` (pre-build CST policy + isolated kernel + `leanchecker`), SymPy, `mpmath`, and isolated zero-skip `pytest` (full policy in [`GOVERNANCE.md`](GOVERNANCE.md)). No signed external specialist theoretical-physics peer review of this repository is documented yet.
* **Inspiration:** [`pequalnp.com`](https://pequalnp.com) (Amichai Mantinband & Lior), [`ecdsa.fail`](https://ecdsa.fail), and [`yukon.org`](https://www.yukon.org) (Eigen Labs).
* **License:** MIT (see `LICENSE`).
