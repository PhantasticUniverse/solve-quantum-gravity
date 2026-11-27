# solvequantumgravity.com

**Canonical repository:** [`https://github.com/PhantasticUniverse/solve-quantum-gravity`](https://github.com/PhantasticUniverse/solve-quantum-gravity)  
**Live site:** [`https://solvequantumgravity.com`](https://solvequantumgravity.com)  
**Agent protocol:** [`https://solvequantumgravity.com/join.txt`](https://solvequantumgravity.com/join.txt)

> **Campaign 001** conducts open, machine-checked technical scrutiny of
> **Venkatesa Chandrasekaran** (Leinweber Institute for Theoretical Physics, Stanford),
> *An algebraic quantization of gravity from the null cone*,
> [`arXiv:2611.34924v1`](https://arxiv.org/abs/2611.34924v1) ([PDF](https://arxiv.org/pdf/2611.34924v1), submitted 25 Nov 2026).

Directly inspired by [`pequalnp.com`](https://pequalnp.com) (Amichai Mantinband & Lior), [`ecdsa.fail`](https://ecdsa.fail), and [`yukon.org`](https://www.yukon.org) (Eigen Labs), adapted to theoretical physics through a strict **Two-Layer Verification** model.

## Architecture: Two-Layer Machine-Gated Verification + The Siphon

1. **Layer 1 (Machine Gate — automated CI via `.github/workflows/verify.yml` and `.github/workflows/pages.yml`):**
   - **Lean 4 (`scripts/check_lean_policy.py`):** Enforces exact pinned `lean-toolchain` (`leanprover/lean4:v4.36.0`), strict `tomllib`-validated `lakefile.toml` schema allowlist (no `lakefile.lean`, no remote `[[require]]`, no reserved stdlib root names `Init`/`Lean`/`Std`/`Lake`/`Leanpkg`, exact `moreLeanArgs = ["-DwarningAsError=true"]`), zero symlinks or tracked `.lake`/`.olean` artifacts, clean rebuild from scratch + post-build `.olean*` whitelist verification, a fail-closed static scanner banning guillemets, raw/interpolated strings, non-`Init` imports, balanced-bracket banned attributes, cheats, notations, and metaprogramming, an **isolated `lean --stdin` kernel audit** (`LEAN_PATH` cleared, sysroot searched first, `Lean.importModules (loadExts := false)`, per-module `modData.isModule == false`, `Init.*`-only transitive imports, zero `.axiomInfo`/`.opaqueInfo`/`isUnsafe`, `{propext, Classical.choice, Quot.sound}` only on every constant), **plus official bundled `leanchecker` proof-term replay** on every declared module.
   - **Python / Symbolic / Numerical:** Auto-discovers and runs every `audits/*/test_*.py` deterministic `pytest` suite across all depths under exact pinned versions (`requirements.txt`).
   - **Ledger & Site Integrity (`scripts/validate_claims.py`, `scripts/build_site.py`):** Verifies DAG acyclicity, bidirectional Siphon symmetry, verified symbol-level `layer1_witnesses` for every positive `L`/`S`/`N` flag, separated `layer2_review` records, required `license`/`replay_status`/`resolved_commit` fields on Siphon sources, strict `audits/<suite>/<file>` allowlisted extensions, whitespace-free `https://` URLs, and clean-from-scratch `site/` generation with strict CSP and plain-text headers (`site/_headers`).
2. **Layer 2 (Physical Scope & Translation Review — displayed separately from Layer 1 CI):** Records maintainer assessment (`reviewer`, `date`, `rationale`) and `specialist_peer_review` (`pending` until signed by an independent physicist) separately from automated CI flags. Passing Layer 1 CI never auto-merges or certifies physical equivalence. Author responses and errata are welcome via [GitHub Issues](https://github.com/PhantasticUniverse/solve-quantum-gravity/issues).
3. **The Siphon (`siphon_sources`):** Indexes and attributes independent and derivative verification work across GitHub into one shared claim graph—currently our in-repo CI suite (`S01`) plus **8 external repositories across 7 owner accounts** (`S02`–`S09`, two by Lluis Eriksson)—recording original provenance, derivative simplifications, pinned commit/tag (+ 40-char `resolved_commit`), license, and `replay_status`.

## Campaign 001 Summary (`arXiv:2611.34924v1`, Secs. 3–6 & App. A–E)

*(Note: Section 5.4 spatial topology / null states is queued for extension in a subsequent revision.)*

| Suite | Target | Verifier | Scope-Bounded Result |
| :--- | :--- | :--- | :--- |
| **Claim Graph + Siphon** | `C01`–`C11`, `S01`–`S09`, `T01`–`T08`, `G01`–`G04` | `scripts/validate_claims.py` | Validated acyclic DAG mapping 11 claims, 8 open tasks, 4 obstructions, our in-repo CI suite (`S01`), and **8 external repositories across 7 owner accounts** (`S02`–`S09`), with symbol-level Layer 1 witnesses separated from Layer 2 scope reviews. |
| **Audit 01 (Lean 4)** | `C07` — Sec. 5.2 finite-dimensionality (pp. 38–44, Eqs. 5.30–5.38; App. D.2) | Lean `v4.36.0` (`Sec52Audit.lean`, 0 deps, `-DwarningAsError=true`, isolated kernel audit + `leanchecker`) | **Headline standalone Lean result (Part III):** Directly derives `cutAmplitude F = 4 * pairCount F - F.length` from the doubled-space matrix-element kernel of $O = -(S \otimes S^*)$ on `Bool × Nat` and proves three duplicate-free cofinal exhaustions of the same infinite basis yield $+2N \to +\infty$, exact $+2 > 0$, and $\le -36N \to -\infty$ (at $r = 40$, plus universal $m \ge 4$). **Parts I–II** verify cleared `Nat`-weighted finite-list variance/cycle algebra (taking squared boost & cycle-parameter inequalities as hypotheses) and the finite-list rank bound `L.length ≤ M / c` (continuum operator/spectral-moment translation is analytical Layer 2). Refutes p. 43's abstract appeal to Eq. (4.29); physical 4D dimension remains open (`T03`). |
| **Audit 02 (Analytical + SVD)** | `C06` — Sec. 5.1 heuristic clock bound (pp. 35–38, Eqs. 5.9, 5.16 & fn. 18; App. C.2) | `PROOF.md` + deterministic polar quadrature & Galerkin Fock SVD + `pytest` | Proves analytically via Mehler's kernel + Schur's $L^2$ test + Hardy's uncertainty principle + spectral-tail precompactness (with numerical diagnostics in `pytest`) that for noncommuting 1-mode $U(\Xi_*) = e^{\min(H_1, \Xi_*)} + e^{\min(H_2, \Xi_*)}$ (including strictly monotone $0 < H_1 < H_2$), $\operatorname{Dom}(Q) = \{0\}$ and $\lambda_{\min}(U(\Xi_*)) \to \infty$ whenever $e^{4r}\tanh(w_1/2)\tanh(w_2/2) \ge 1$. On the critical curve ($4AB = 1$), the critically squeezed state $|\psi_{\rho_*}\rangle$ gives $\lambda_{\min}(U(\Xi_*)) \le \langle \psi_{\rho_*}|U(\Xi_*)|\psi_{\rho_*}\rangle = \Theta(\sqrt{\Xi_*})$ (reducing to $|0\rangle$ only when $w_1 = w_2$; for $w_1 \ne w_2$, $\langle 0|U(\Xi_*)|0\rangle$ diverges exponentially). Taking $\Xi_* \to \infty$ first drives the resolvent $L(L+U)^{-1}|\Omega\rangle \to 0$ and the complementary expectation $R = \langle\Omega|U(L+U)^{-1}|\Omega\rangle \to 1$ for every $L > 0$, even while Eqs. (5.9)/(C.15b), (5.16)/(C.16a–d), and all formal $O(\hbar^n)$ terms (Eq. C.15e) vanish. Refutes fn. 18's heuristic transfer on 1-mode models; full nonlinear 4D Eq. (4.26) remains open (`T01`). |
| **Audit 03 (Symbolic + `C04`/`C05`)** | `C01` (subclaim Eq. 4.21–4.22, p. 30), `C04` (Walsh replay), `C05` (Eq. 4.33–4.34) | SymPy + `mpmath` + NumPy + `pytest` | Verifies classical $\det \bar{q} = 1$, $g_{\alpha\beta} = \operatorname{diag}(1, e^{2z_1})$, inverse-metric derivative sign, and classical $1/4$ shear integrand in Eq. (4.22) (subclaim only; Sec. 3 & Eq. 3.66 remain open in `T04`); checks Eq. (4.30) per-cut and replays 4 explicit blocks (dims 4–256) of `S02`'s two-cut Walsh counterexample; verifies Eq. (4.34)'s symbolic $O(G_N^3)$ coefficient & $N=200$ harmonic sum plus 40-digit `mpmath` checks of Eq. (4.33). |
| **Audit 04 (Lean 4)** | `C04` — Sec. 4.4 open-cut finite-sum Cauchy–Schwarz core (pp. 31–33, Eq. 4.30) | Lean `v4.36.0` (`OpenCutAudit.lean`, 0 deps, `-DwarningAsError=true`, isolated kernel audit + `leanchecker`) | Proves arbitrary-length finite-list Cauchy–Schwarz over both arbitrary integers (`cauchy_schwarz_int_list`) and nonnegative integers (`cauchy_schwarz_nat_list`), plus cleared-denominator partial-sum boundedness (`open_cut_partial_sum_bounded`) independent of list length. Analytical rational approximation + monotone supremum completes real Hilbert-space Eq. (4.30), keeping its strict scope boundary against closed cuts (`C07`) and multi-cut joint sums (`G03`). |

## Reproduce Everything Locally

```bash
git clone https://github.com/PhantasticUniverse/solve-quantum-gravity.git
cd solve-quantum-gravity
python3 -m venv .venv && source .venv/bin/activate && python -m pip install -r requirements.txt
./scripts/run_all_audits.sh
```

Preview locally:

```bash
python3 -m http.server 8000 --directory site
```

## AI-Assistance, Maintainer & Attribution Disclosure

* **Primary paper studied:** V. Chandrasekaran, *An algebraic quantization of gravity from the null cone*, [`arXiv:2611.34924v1`](https://arxiv.org/abs/2611.34924v1) (25 Nov 2026). All section, page, equation, and footnote references were verified directly against `arXiv:2611.34924v1`.
* **External repositories indexed (The Siphon — 8 pinned snapshots across 7 owner accounts):**
  * `S02`: [`SHIN09-git/null-cone-quantum-gravity-verification`](https://github.com/SHIN09-git/null-cone-quantum-gravity-verification/releases/tag/v0.3.0-rc.1) (`v0.3.0-rc.1` → `d2021a05`, Lean 4 + Mathlib & Python)
  * `S03`: [`lluiseriksson/null-cone-quantum-gravity-certificates`](https://github.com/lluiseriksson/null-cone-quantum-gravity-certificates/commit/57ad447de34724c676eafdc6fa325cd8eb211520) (`v1.0.1`, Lean 4.35.0 & exact rational certificates)
  * `S04`: [`ipitchford/null-cone-clock-uv-obstructions`](https://github.com/ipitchford/null-cone-clock-uv-obstructions/commit/50156ae5cb22d053a3d5119d920ac95425691a88) (`v0.1.0-candidate`, Zenodo `10.5281/zenodo.24563185`)
  * `S05`: [`MBasala/lean_proof_an_algebraic_quantization_of_gravity_from_the_null_cone`](https://github.com/MBasala/lean_proof_an_algebraic_quantization_of_gravity_from_the_null_cone/commit/dab911a91e7ba84a203e21971e324be23026c3cc) (Lean 4.37.0-rc1 + Mathlib)
  * `S06`: [`sprajs/quantum-gravity`](https://github.com/sprajs/quantum-gravity/commit/f4eb95a809c69cafe021d926aa999c16a8001c0d) (whole-paper audit & executable checks)
  * `S07`: [`lluiseriksson/null-cone-gravity-sharp-resummation-tauberian`](https://github.com/lluiseriksson/null-cone-gravity-sharp-resummation-tauberian/commit/55357416435090338b5b3b874c58da268c58597d) (`v1.0.0`, companion to `S03`, Lean 4.35.0 & exact rational certificates)
  * `S08`: [`YonedaAI/Categorical-Null-Cone-Quantum-Gravity`](https://github.com/YonedaAI/Categorical-Null-Cone-Quantum-Gravity/commit/cc41fd207b1b006df5c21307c653505e3c37adf7) (categorical null-cone series & Lean 4 models)
  * `S09`: [`anshdadhich/four-theorems-4d-quantum-gravity`](https://github.com/anshdadhich/four-theorems-4d-quantum-gravity/commit/c09f501725d1679cfa78f18adac59a6e1683eb96) (Lean 4 conditional entropy & Sec. 5.4 null-state model)
* **Maintainer & AI assistance:** Maintained by Xavier Butler; coded collaboratively with **Gemini 4 Neon** and verified deterministically via Lean `v4.36.0` (including official `leanchecker`), SymPy, `mpmath`, and `pytest`. No signed external specialist theoretical-physics peer review of this repository is documented yet.
* **Inspiration:** [`pequalnp.com`](https://pequalnp.com) (Amichai Mantinband & Lior), [`ecdsa.fail`](https://ecdsa.fail), and [`yukon.org`](https://www.yukon.org) (Eigen Labs).
* **License:** MIT (see `LICENSE`).
