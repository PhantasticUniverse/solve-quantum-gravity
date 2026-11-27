# solvequantumgravity.com

**Canonical repository:** [`https://github.com/PhantasticUniverse/solve-quantum-gravity`](https://github.com/PhantasticUniverse/solve-quantum-gravity)  
**Live site:** [`https://solvequantumgravity.com`](https://solvequantumgravity.com)  
**Agent protocol:** [`https://solvequantumgravity.com/join.txt`](https://solvequantumgravity.com/join.txt)

> **Campaign 001** conducts open, machine-checked technical scrutiny of
> **Venkatesa Chandrasekaran** (Leinweber Institute for Theoretical Physics, Stanford),
> *An algebraic quantization of gravity from the null cone*,
> [`arXiv:2611.34924v1`](https://arxiv.org/abs/2611.34924v1) ([PDF](https://arxiv.org/pdf/2611.34924v1), submitted 25 Nov 2026).

Directly inspired by [`pequalnp.com`](https://pequalnp.com) (Amichai Mantinband & Lior) and [`ecdsa.fail` / `yukon.org`](https://www.yukon.org) (Eigen Labs), adapted to theoretical physics through a strict **Two-Layer Verification** model.

## Architecture: Two-Layer Machine-Gated Verification + The Siphon

1. **Layer 1 (Machine Gate — automated CI via `.github/workflows/verify.yml`):**
   - **Lean 4 (`scripts/check_lean_policy.py`):** Enforces exact pinned `lean-toolchain` (`leanprover/lean4:v4.36.0`), strict `tomllib`-validated `lakefile.toml` schema allowlist (no `lakefile.lean`, no remote `[[require]]`, exact `moreLeanArgs = ["-DwarningAsError=true"]`), zero symlinks or tracked `.lake`/`.olean` artifacts, clean rebuild from scratch, a fail-closed static scanner banning cheats/metaprogramming/notation/raw-string tricks, and an **isolated kernel audit** (`Lean.importModules (loadExts := false)` + `Lean.collectAxioms`, never `import`ing untrusted modules into the auditor) enforcing `Init.*`-only imports, zero `.axiomInfo`/`.opaqueInfo`/`isUnsafe` constants, and `{propext, Classical.choice, Quot.sound}` only on **every** constant.
   - **Python / Symbolic / Numerical:** Auto-discovers and runs every `audits/*/test_*.py` deterministic `pytest` suite across all depths under exact pinned versions (`requirements.txt`).
   - **Ledger & Site Integrity (`scripts/validate_claims.py`, `scripts/build_site.py`):** Verifies DAG acyclicity, bidirectional Siphon symmetry, strict `audits/<suite>/<file>` allowlisted extensions (blocking `.svg`/`.html` XSS), whitespace-free `https://` URLs, path-validated external `/commit/<sha>` (immutable, preferred) or `/releases/tag/<tag>` pins, and clean-from-scratch `site/` generation (blocking rogue `_redirects` or uncommitted artifacts).
2. **Layer 2 (Physical Scope & Translation Review):** Separately tracks whether a machine-checked theorem or numerical test faithfully captures the physical claim in the source paper. Passing Layer 1 CI never auto-merges or certifies physical equivalence. Author responses and errata are welcome via [GitHub Issues](https://github.com/PhantasticUniverse/solve-quantum-gravity/issues).
3. **The Siphon (`siphon_sources`):** Indexes and attributes independent verification work across GitHub and the broader community into one shared claim graph, with explicit transparency on pinned commit/tag, license, provenance, and `replay_status` (`in_repo_ci_verified`, `source_inspected`, `lean_source_inspected`, `readme_inspected`).

## Campaign 001 Summary (`arXiv:2611.34924v1`, Secs. 3–6 & App. A–E)

*(Note: Section 5.4 spatial topology / null states is queued for extension in a subsequent revision.)*

| Suite | Target | Verifier | Scope-Bounded Result |
| :--- | :--- | :--- | :--- |
| **Claim Graph + Siphon** | `C01`–`C11`, `S01`–`S09`, `T01`–`T08`, `G01`–`G04` | `scripts/validate_claims.py` | Validated acyclic DAG mapping 11 claims, 8 open tasks, 4 obstructions, our in-repo CI suite (`S01`), and **8 independent external repositories** (`S02`–`S09`). |
| **Audit 01 (Lean 4)** | `C07` — Sec. 5.2 finite-dimensionality (pp. 38–44, Eqs. 5.30–5.38; App. D.2) | Lean `v4.36.0` (`Sec52Audit.lean`, 0 deps, `-DwarningAsError=true`, isolated kernel check) | Formalizes generalized Eq. (D.25) (discrete or continuous spectrum) chained into Eq. (5.32) ⇒ Eq. (5.38); proves finite closed trace collapses finiteness to `L.length ≤ M / c` in one line; derives the exact doubled-space cut-amplitude formula `4 * pairCount F - F.length` from the matrix-element kernel of $O = -(S \otimes S^*)$ and proves three duplicate-free cofinal exhaustions of the same infinite basis yielding $+2N \to +\infty$, exact constant $+2 > 0$, and $\le -36N \to -\infty$ (at $r = 40$, where Eq. 5.32's exact-variance bound $2\pi/\sqrt{40} < 1$ holds, plus universal $m \ge 4$ covering Eq. D.25's looser bound). Refutes p. 43's abstract appeal to Eq. (4.29); physical 4D dimension remains open (`T03`). |
| **Audit 02 (Analytical + SVD)** | `C06` — Sec. 5.1 heuristic clock bound (pp. 35–38, Eqs. 5.9, 5.16 & fn. 18; App. C.2) | `PROOF.md` + deterministic polar quadrature & Galerkin Fock SVD + `pytest` | Proves via Mehler's kernel + Schur's $L^2$ test + Hardy's uncertainty principle and verifies numerically that for noncommuting 1-mode exponentiated positive quadratics $U(\Xi_*) = e^{\min(H_1, \Xi_*)} + e^{\min(H_2, \Xi_*)}$ (including strictly monotone $0 < H_1 < H_2$), $\operatorname{Dom}(Q) = \{0\}$ whenever $e^{4r}\tanh(w_1/2)\tanh(w_2/2) \ge 1$ (slow divergence upper-bounded by $\langle 0|U|0\rangle = \Theta(\sqrt{\Xi_*})$ at criticality, exponential strictly above), driving the quantum resolvent to $1$ for every $L > 0$ even while Eqs. (5.9)/(C.15b), Eqs. (5.16)/(C.16a–d), and all $O(\hbar^n)$ terms vanish. Refutes the heuristic proof method on 1-mode models (alongside `S02`'s Bargmann counterexample and `S04`'s linearized round-cone Fock obstructions); full nonlinear 4D behavior remains open (`T01`). |
| **Audit 03 (Symbolic + `C04`)** | `C01` (Sec. 4.3 p. 30 Eq. 4.21–4.22), `C04` (Eq. 4.30 + Walsh), `C05` (Eq. 4.33–4.34) | SymPy + `mpmath` + NumPy + `pytest` | Verifies $\det \bar{q} = 1$, $g_{\alpha\beta} = \operatorname{diag}(1, e^{2z_1})$, the exact $1/4$ shear integrand & inverse-metric sign in Eq. (4.22); verifies Eq. (4.30) Cauchy–Schwarz and replays `SHIN09-git`'s two-cut Walsh unitary counterexample; verifies Eq. (4.33)–(4.34) dilogarithm & $N$-mode harmonic expansion while documenting physical scope. |
| **Audit 04 (Lean 4)** | `C04` — Sec. 4.4 open-cut Cauchy–Schwarz bound (pp. 31–33, Eq. 4.30) | Lean `v4.36.0` (`OpenCutAudit.lean`, 0 deps, `-DwarningAsError=true`, isolated kernel check) | Proves arbitrary-length finite-sum Cauchy–Schwarz `(∑ a_i b_i)^2 ≤ (∑ a_i^2)(∑ b_i^2)` and cleared-denominator partial-sum boundedness independently of cut truncation length, formally grounding Eq. (4.30)'s single-cut vector convergence while maintaining its scope boundary against closed cuts (`C07`) and multi-cut joint sums (`G03`). |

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
* **External independent repositories indexed (The Siphon, pinned snapshots):**
  * `S02`: [`SHIN09-git/null-cone-quantum-gravity-verification`](https://github.com/SHIN09-git/null-cone-quantum-gravity-verification/releases/tag/v0.3.0-rc.1) (`v0.1.0`–`v0.3.0-rc.1`, Lean 4 + Mathlib & Python)
  * `S03`: [`lluiseriksson/null-cone-quantum-gravity-certificates`](https://github.com/lluiseriksson/null-cone-quantum-gravity-certificates/commit/57ad447de34724c676eafdc6fa325cd8eb211520) (`v1.0.1`, Lean 4.35.0 & exact rational certificates)
  * `S04`: [`ipitchford/null-cone-clock-uv-obstructions`](https://github.com/ipitchford/null-cone-clock-uv-obstructions/commit/50156ae5cb22d053a3d5119d920ac95425691a88) (`v0.1.0-candidate`, Zenodo `10.5281/zenodo.24563185`)
  * `S05`: [`MBasala/lean_proof_an_algebraic_quantization_of_gravity_from_the_null_cone`](https://github.com/MBasala/lean_proof_an_algebraic_quantization_of_gravity_from_the_null_cone/commit/dab911a91e7ba84a203e21971e324be23026c3cc) (Lean 4.37.0-rc1 + Mathlib)
  * `S06`: [`sprajs/quantum-gravity`](https://github.com/sprajs/quantum-gravity/commit/f4eb95a809c69cafe021d926aa999c16a8001c0d) (whole-paper audit & executable checks)
  * `S07`: [`lluiseriksson/null-cone-gravity-sharp-resummation-tauberian`](https://github.com/lluiseriksson/null-cone-gravity-sharp-resummation-tauberian/commit/55357416435090338b5b3b874c58da268c58597d) (`v1.0.0`, Lean 4.35.0 & exact rational certificates)
  * `S08`: [`YonedaAI/Categorical-Null-Cone-Quantum-Gravity`](https://github.com/YonedaAI/Categorical-Null-Cone-Quantum-Gravity/commit/cc41fd207b1b006df5c21307c653505e3c37adf7) (categorical null-cone series & Lean 4 models)
  * `S09`: [`anshdadhich/four-theorems-4d-quantum-gravity`](https://github.com/anshdadhich/four-theorems-4d-quantum-gravity/commit/c09f501725d1679cfa78f18adac59a6e1683eb96) (Lean 4 conditional entropy & Sec. 5.4 null-state proofs)
* **Maintainer & AI assistance:** Maintained by Xavier Butler; coded collaboratively with **Gemini 4 Neon** and verified deterministically via Lean `v4.36.0`, SymPy, `mpmath`, and `pytest`. No signed external specialist theoretical-physics peer review of this repository is documented yet.
* **Inspiration:** [`pequalnp.com`](https://pequalnp.com) (Amichai Mantinband & Lior) and [`ecdsa.fail` / `yukon.org`](https://www.yukon.org) (Eigen Labs).
* **License:** MIT (see `LICENSE`).
