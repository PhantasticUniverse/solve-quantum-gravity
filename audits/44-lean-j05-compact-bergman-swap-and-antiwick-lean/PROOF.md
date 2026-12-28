# Audit 44 (Lean 4). Compact-support Weyl/CDF probe bounds, weighted Bergman–Toeplitz boundary-symbol dichotomy, closed-cut SWAP/telescoping defect, and pure-rational POVM non-operator-convexity reversal

*Timestamp: `2026-12-28T01:10Z` · Target campaign: Campaign 001 (`arXiv:2611.34924v5`) · Scope: `C06`, `C07` (acknowledging `G01`, `G02`).*

This Lean `4.36.0` package uses core `Init` libraries only (zero Mathlib, zero external dependencies, zero custom axioms, `-DwarningAsError=true`). All **19** authored public theorems (`9 + 10`) are registered as Layer 1 witnesses in `audit.json` and depend strictly on the standard axioms `[propext, Classical.choice, Quot.sound]`.

## Scope separation: kernel-checked theorems vs. external analytic inputs

Lean certifies exact rational (`Rat`), integer (`Int`), finite-sum (`Fin n`), and real finite-dimensional matrix (`Fin m → Fin n → Rat`) identities and inequalities over the explicit hypotheses written in each file. The `CompactBergmanSwapAntiWickBridge` structure in `ClosedCutSwapAndAntiWick.lean` serves as a rational parameter interface bundling the numerical/algebraic hypotheses whose continuum derivations remain **external** to the Lean kernel:

1. **Weighted Bergman–Toeplitz spaces, countable polydisks & Berezin integrals:** constructing `A^2_α(𝔻_R)` (`α > −1`), verifying monomial beta-integral eigenvalues `f_0 + c_1 R^2 (m + 1) / (m + α + 2)`, decomposing `f = f_1 + f_2` with `T_{-f_2}^{(α)}` trace-class on `𝔻_{r_0}`, proving the hyperbolic Poincaré sublevel area equivalence, extending the finite `n`-mode polydisk (`Fin n`) bound in `CompactBergmanDichotomy` `T5` to the `n → ∞` countable-product tail sum (verified in companion Audit 43), and certifying Weyl-sequence Gram matrices (`‖G^{(10)} − I_{10}‖ ≤ 0.07905`) and anisotropic non-radial residuals (`f_aniso(z) = δ + (Im z)^2`) in outward-rounded multi-precision interval arithmetic.
2. **Compact-support Fourier & non-atomic measure realization:** proving the Basel identity `∑_{m≥1} 1/m^2 = π^2 / 6`, the elementary numerical bound `π^2 < 10`, Fejér and Hann `W^{2,1}((-M, M))` Fourier decay bounds, and constructing exact orthonormal CDF phases `U_n = e^{2π i n F(x)}` (`η = 0`, `G = I_k`) on non-atomic compact spaces such as the fixed-total-area simplex `Δ_A^{d-1}`.
3. **Closed-cut operator-ideal links, complex Hermitian extensions & spectral Jensen:** `ClosedCutSwapAndAntiWick` `T1`, `T6`, and `T7` formalize real (`Rat`) symmetric matrices and real transposes (whereas companion Audit 43 checks complex Hermitian matrices). Linking `T2` (`cycle_m_step_matrix_telescoping`) to `T3`'s step-defect hypothesis `stepDefect j ≤ j · D_swap` via the finite-dimensional operator-ideal / Cauchy–Schwarz inequality `‖Q K^r P‖_HS ≤ r ‖Q K P‖_HS`, deriving the scalar eigenvalue/trace hypotheses of `T4` and `T5` (`hswap_nn`, `hcontr`, `c ≤ w i`) from a matrix `W` satisfying `c I ≤ W ≤ I`, extending to infinite-dimensional bounded self-adjoint contractions (e.g., `W_step = 0.2 I + 0.8 · 1_{[0,π]}` on `L^2(S^1)` with `Θ(log N)` SWAP defect divergence while fixed-vector open-cut gluing of `v5` Eqs. `(4.57)–(4.59)` converges), and invoking spectral Jensen for `m ≥ 3` all remain external (verified in companion Audit 43).
4. **Continuum anti-Wick operator functional calculus:** lifting the finite-dimensional real `3 → 2` POVM anticommutator mechanism (`{T_f^2, D_2}` indefiniteness when `[T_f^2, D_2] ≠ 0`) to the one-mode Bargmann/anti-Wick clock operator `φ(Q) + φ(P)`, both on Perreault's truncated `K = 160` matrix (`S32`) and on Perreault's untruncated vacuum counterexample (`S34`), and evaluating `exp(c T_f^2)` in multi-precision interval arithmetic.

---

## 1. `CompactBergmanDichotomy.lean` (9 public theorems)

*Scope note:* Matrix identities in Section 2 (`T1`, `T6`, `T7`) are formalized over real (`Rat`) symmetric matrices (companion Audit 43 checks complex Hermitian matrices), and `T5` below formalizes the finite `n`-mode polydisk (`Fin n`) while the `n → ∞` countable-product tail sum remains external (companion Audit 43).

| ID | Theorem | Formalized content |
|---|---|---|
| T1 | `bergman_kernel_denominator_identity` | Exact algebraic identity `|1 − ρ u ū_0|^2 = ρ |u − u_0|^2 + (1 − ρ)(1 − ρ |u|^2)` for `|u_0|^2 = 1`, plus the uniform kernel localization bound `|1 − ρ u ū_0|^2 ≥ ρ |u − u_0|^2` whenever `0 ≤ ρ ≤ 1` and `|u|^2 ≤ 1`. |
| T2 | `bergman_radial_cutoff_iff` | For `c_1 > 0`, `R^2 > 0`, `α > −1`, `f_0 < ℓ < f_0 + c_1 R^2`, and `θ_0 = (ℓ − f_0) / (c_1 R^2) ∈ (0, 1)`, proves the exact biconditional `f_0 + c_1 R^2 (m + 1) / (m + α + 2) ≤ ℓ ↔ (m + 1) ≤ (θ_0 / (1 − θ_0))(α + 1)` and exact Poincaré area equality `(θ_0 / (1 − θ_0))(α + 1) = ((ℓ − f_0) / (f_0 + c_1 R^2 − ℓ))(α + 1)`. |
| T3 | `bergman_radial_exact_rank_count` | Whenever `K : Nat` satisfies `K ≤ (θ_0 / (1 − θ_0))(α + 1) < K + 1`, proves `radialBergmanEig ≤ ℓ ↔ m < K` (exact rank `K`); instantiated on Model A (`1 + |z|^2`, `R = 2`, `α = 3`, `ℓ = 7/2` → exact rank `6`) and Model B (`2 + |z|^2`, `R = 2`, `α = 3`, `ℓ = 5` → exact rank `12`). |
| T4 | `bergman_threshold_below_vs_above` | Critical boundary-touching trichotomy at `min_{∂𝔻_R} f = ℓ`: general radial approach from below (`< ℓ` for all `m`) vs. above (`> ℓ` for all `m`), and exact `ℓ = 5`, `R = 2`, `α = 3` trichotomy (`f_below < 5` for all `m`, `f_above > 5` for all `m`, and nonnegative `f_dip(u) = 5 + u − u^2/2 ≥ 1` crossing strictly at `m = 4` giving exact rank `5`: `λ_3 = 43/9 < 5`, `λ_4 = 5`, `λ_m > 5` for all `m ≥ 5`). |
| T5 | `bergman_polydisk_inf_rank` | For a finite `n`-mode (`Fin n`) compact polydisk clock `f = δ + ∑ c_j |z_j|^2` with strictly positive `c_j > 0`, `R_j^2 > 0`, `α_j > −1` on every mode (zero free spectator modes), proves that whenever mode `j_0` satisfies `offset_{≠ j_0} + c_{j_0} R_{j_0}^2 ≤ ℓ − δ`, every radial excitation `m : Nat` on mode `j_0` remains strictly below `ℓ` (the `n → ∞` countable-product tail sum remains external, verified in companion Audit 43). |
| T6 | `bergman_hyperbolic_trace_rank_bound` | Exact hyperbolic Poincaré volume identity `(α + 1)/(1 − r_0^2/R^2) − (α + 1) = (α + 1) r_0^2 / (R^2 − r_0^2)` and finite-sum converse trace rank bound `d ≤ (2 M_2 / (m_∂ − ℓ))(α + 1) r_0^2 / (R^2 − r_0^2)` for `m_∂ > ℓ`. |
| T7 | `bergman_weyl_residual_split_bound` | Exact positivity `δ ≤ δ + y^2` (equality iff `y = 0`, matching `ker T = {0}` with boundary minimum `δ` for `f_aniso(z) = δ + (Im z)^2`), near/far arc residual split bound, and exact `α = 3` balancing equivalence `δ_cut^4 = (ratio / δ_cut^2)^5 ↔ δ_cut^{14} = ratio^5`. |
| T8 | `compact_fejer_and_hann_gram_bounds` | Exact rational Fejér Schur-row bound `1 + 4 π_sq / (3 M^2 s^2)` (and cleared strict bound `< 1 + 40 / (3 M^2 s^2)` using `π_sq < 10`), Hann `W^{2,1}` Schur-row bound `1 + π_sq L_1'' / (3 s^2)`, and compact-simplex non-atomic CDF rank lower bound `k (b^2 − τ^2) ≤ (1 − τ^2) d` when `η = 0` (`G = I_k`). |
| T9 | `compact_cdf_unbounded_rank_forcing` | For any proposed finite rank ceiling `D : Nat` and strict survival margin `0 ≤ τ < b` (`τ < 1`), explicitly constructs `k > 0` satisfying `(1 − τ^2) D < k (b^2 − τ^2)`, contradicting every finite rank `d ≤ D` at `η = 0`. |

---

## 2. `ClosedCutSwapAndAntiWick.lean` (10 public theorems)

| ID | Theorem | Formalized content |
|---|---|---|
| T1 | `closed_cut_swap_trace_defect_general` | For arbitrary dimension `n : Nat`, real (`Rat`) symmetric `K : Mat n`, and real orthogonal projection `P : Mat n` (`Q = I − P`), proves `Tr(P K^2 P) − Tr((P K P)^2) = ‖Q K P‖_HS^2 = (1/2) ‖[P, K]‖_HS^2 ≥ 0`; instantiated on the concrete `3 × 3` symmetric witness (`P = diag(1, 1, 0)`) giving exact defect `k_{02}^2 + k_{12}^2` (complex Hermitian matrices are checked in companion Audit 43). |
| T2 | `cycle_m_step_matrix_telescoping` | Exact general `Fin n` real-matrix telescoping identity `P K^{k+1} P − (P K P)^{k+1} = ∑_{j=0}^{k-1} (P K P)^j P K (I − P) K^{k-j} P` for all `k : Nat` (`m = k + 1 ≥ 1`) and any idempotent `P`. |
| T3 | `cycle_m_step_telescoping_bound` | Exact induction `triSum m = ∑_{j=1}^{m-1} j = m(m − 1)/2` summing the supplied step-defect hypothesis `stepDefect j ≤ j · D_swap` to `finSum stepDefect ≤ (m(m − 1)/2) D_swap`, with exact evaluations `1` (`m = 2`), `3` (`m = 3`), and `6` (`m = 4`); the finite-dimensional operator-ideal / Cauchy–Schwarz link `‖Q K^r P‖_HS ≤ r ‖Q K P‖_HS` from `T2` and spectral Jensen for `m ≥ 3` remain external (verified in Audit 43). |
| T4 | `replica_ratio_exact_gap_nonneg` | Taking scalar weight and trace inequalities (`0 < c ≤ w_i ≤ 1`, `hswap_nn : ∑ w_i^2 ≤ trPW2P`, and `hcontr : trPW2P ≤ ∑ w_i`) as hypotheses—rather than deriving them internally from a `Mat r` matrix `W` (`c I ≤ W ≤ I`) and `T1`—proves `1/r ≤ R_P(2) ≤ R̃_P(2) ≤ 1/Tr(P W P) ≤ 1/(c r)` and exact gap `R̃_P(2) − R_P(2) = (trPW2P − ∑ w_i^2) / (∑ w_i)^2 ≥ 0`. |
| T5 | `hs_non_cauchy_closed_cut_separation` | For nested real orthogonal projections `P_1 ≤ P_2` on `Fin n`, proves `Q_{12} = P_2 − P_1` is an orthogonal projection orthogonal to `P_1`; taking scalar eigenvalue lower bounds `c ≤ w_i` as hypotheses—rather than deriving them internally from a `Mat n` matrix `W` (`W ≥ c I`) and `P_2 − P_1`—proves `c · (r_2 − r_1) ≤ ∑ w_i` and constructs explicit `r_2 > r_1` exceeding any Cauchy tolerance `ε > 0`. |
| T6 | `povm_kadison_schwarz_general` | For arbitrary `m, n : Nat`, real (`Rat`) isometry `V : RectMat m n` (`V^T V = I_n`), and real symmetric `M : Mat m`, proves `D_2 = T_{f^2} − T_f^2 = V^T M (I − V V^T) M V` and `⟨x, D_2 x⟩ = ‖(I − V V^T) M V x‖^2 ≥ 0` for every `x : Fin n → Rat` (complex Hermitian matrices are checked in companion Audit 43). |
| T7 | `povm_p4_anticommutator_identity` | For arbitrary `m, n : Nat`, real (`Rat`) `V : RectMat m n`, and `M : Mat m` (`P = V V^T`, `Q = I_m − P`), proves the exact matrix identities `T_{f^4} − T_f^4 = V^T M^2 Q M^2 V + {T_f^2, D_2} + D_2^2` and `T_{f^3} − T_f^3 = V^T M Q M^2 V + T_f D_2` (complex Hermitian matrices are checked in companion Audit 43). |
| T8 | `pure_rational_povm_kadison_vs_higher_reversal` | Direct kernel matrix computation on `V = [[2/3, −1/3], [2/3, 2/3], [1/3, −2/3]]`, `M_f = diag(0, 2, 9)`, `ψ = (2, 1)`: verifies `V^T V = I_2`, `V ψ = (1, 2, 0)`, rank-1 PSD `D_2` (`det = 0`, `⟨x, D_2 x⟩ = (4/81)(11 x_0 − 16 x_1)^2 ≥ 0`, `⟨ψ, D_2 ψ⟩ = 16/9 > 0`), positive Berezin–Lieb traces `Tr(D_p) > 0` for `p = 2..6`, yet strict reversals `⟨ψ, (T_f^p − T_{f^p}) ψ⟩` equal to exact `32/81` (`p = 3`), `30464/729` (`p = 4`), `2164160/6561` (`p = 5`), and `118151744/59049` (`p = 6`). |
| T9 | `escape_routes_bridge_consequences` | Conditional consequences of any `CompactBergmanSwapAntiWickBridge` instance—a rational parameter interface bundling the numerical/algebraic hypotheses whose continuum derivations remain external—backed by non-vacuity witness `canonicalEscapeRoutesBridgeWitness`. |
| T10 | `compact_bergman_swap_antiwick_master_synthesis` | Master synthesis uniting Bergman kernel localization, radial exact ranks (`6` and `12 ≤ 196`), critical threshold trichotomy (`rank = 5` for `f_dip`), closed-cut `3 × 3` SWAP defect, telescoping coefficients (`1, 3, 6`), canonical bridge replica gap (`7/36`), and pure-rational `3 → 2` POVM reversals (`p = 3..6`). |

---

## 3. Prior-art attribution, ecosystem context, and AI-assistance disclosure

| Source | Role |
|---|---|
| **V. Chandrasekaran**, `arXiv:2611.34924v5` (Eqs. `(4.57)–(4.59)`, `(5.1)–(5.3)`, `(5.46c)–(5.55c)`, `(C.14)`) | Target paper for Campaign 001 (`C06`, `C07`); source of open-cut gluing, fixed-total-area simplex parametrization, closed-cut replica bounds, and resolvent family. |
| **P16** — D. S. Ageev, *Null Cone Quantization and the Counting of States in Three-Dimensional Gravity*, `arXiv:2612.37643v1` | Bounded 3D shape-disk Bergman–Toeplitz quantization motivating the weighted `A^2_α(𝔻_R)` boundary-coercivity dichotomy and polydisk analysis. |
| **S31** — OpenPhysicsForum (S. Pasterski et al.), `OpenPhysicsForum/null-cone-QG` @ `bfc422f84f` (and `ed3339a294`) | Corner-mode clock obstruction (`docs/diamond/Window.lean`), single-mode quadratic cost (`docs/one-mode/ModeWindow.lean`), and open-vs-closed sewing separation (`docs/upstream/Gluing.lean`). |
| **S32** — M. Perreault, `mik-tf/anti-wick-clock-bound` @ `1733fd5524` (v1.1, Zenodo `10.5281/zenodo.25426190`; concept DOI `10.5281/zenodo.24962126`) | Anti-Wick/Husimi one-mode clock analysis showing Kadison–Schwarz survival at quadratic order alongside vacuum failure of the truncated `K = 160` operator bound. |
| **S34** — M. Perreault, *Anti-Wick ordering does not restore the operator clock bound on a null cone*, `mik-tf/anti-wick-operator-clock-counterexample` @ `f3eb552c90` (v1.0.1, Zenodo `10.5281/zenodo.25582487`; concept DOI `10.5281/zenodo.25582442`) | Untruncated vacuum counterexample establishing failure of the anti-Wick operator inequality `F_ε(T_ℓ) ≤ T_τ` for every `ε ∈ (0, 1)` and `0.42 ≤ s / Λ ≤ 1 − 10^{-150}` (`Λ = ln(1/ε)`). |

**AI-assistance disclosure:** Definitions, Lean `4.36.0` proofs, witness manifests, and documentation in this suite were authored with AI engineering assistance under the repository MIT license and verified by the pinned Lean `4.36.0` kernel, `leanchecker`, and the repository Lean policy gate (`scripts/check_lean_policy.py`). Independent specialist physics review is pending.

---

## 4. Kernel inventory and replay

| Module | Authored public theorems | Registered Layer 1 witnesses |
|---|---:|---:|
| `CompactBergmanDichotomy` | 9 | 9 |
| `ClosedCutSwapAndAntiWick` | 10 | 10 |
| **Total** | **19** | **19** |

From this directory:

```sh
lake clean && lake build --no-cache
awk '/^import / || /^#print axioms /' VerifyAxioms.lean | lake env lean --stdin
lake env leanchecker --fresh CompactBergmanDichotomy
lake env leanchecker --fresh ClosedCutSwapAndAntiWick
lake env leanchecker --fresh VerifyAxioms
```

From the repository root:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 scripts/check_lean_policy.py
```
