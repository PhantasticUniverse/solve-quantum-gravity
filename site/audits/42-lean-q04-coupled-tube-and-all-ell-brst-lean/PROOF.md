# Audit 42 (Lean 4). Coupled excised-tube strong-ellipticity classification, bulk two-parameter control, bulk Euler and genus-`g` Riemann–Roch no-go, horizon MOTS vs. `h_VV` departure, all-`ell` warped BRST Frobenius obstruction, and sharp-cone trace separation

*Timestamp: `2026-12-28T01:48Z` · Target campaign: Campaign 001 (`arXiv:2611.34924v5`) · Scope: `C09` / `T07`.*

The Lean `4.36.0` package uses core `Init` libraries only (zero Mathlib, zero external dependencies, zero custom axioms). All **26** authored public theorems (`16 + 7 + 3`) compile with `-DwarningAsError=true`; all **26** are registered as Layer 1 witnesses in `audit.json`.

**Scope separation (modeled on `arXiv:2612.30255`, App. F).** Lean certifies exact rational polynomial identities, cleared-denominator matrix determinants, order inequalities, explicit counterexamples, and conditional implications over the structures defined in these files. Continuum PDE/spectral realization — including curved-bulk coupled metric-ghost strong ellipticity beyond flat-space principal symbols, the full `4x4` `mu != 0` scalar Lopatinskii–Shapiro determinant assembly (verified symbolically and at 35 dps in Audit 41), convergence of the full all-`ell` warped Frobenius series away from `r = 0`, distributional redefinitions of `P^\dagger J^{-1} P` on singular replica manifolds, nonlinear non-Gaussian gravitational measure effects in the fixed-area-to-fixed-mass conversion, and an ab initio derivation (or refutation) of a pure codimension-2 `(X(1), X'(1)) = (0, -2)` closure defect — remains an external analytic obligation.

---

## 1. `TubeEllipticityAndNoGo.lean` (16 public theorems)

Exact rational analysis on `Rat` (`Init.Data.Rat.Lemmas`, `Init.Grind.Ordered.Rat`):

- **`alpha_gf = 1`, all-`beta != 0` bulk parameter-ellipticity failure & two-parameter `(2, 1/4)` positive control (`beta_bulk_disc_formula`, `beta_bulk_disc_neg_witnesses`, `beta_bulk_factorizations_and_complex_witness`, `beta_bulk_fails_for_every_nonzero_beta`, `beta_bulk_2param_positive_control`):**
  - For the `alpha_gf = 1` scalar-sector bulk polynomial `Q_beta(X, mu) = (1 - 2 b)^2 X^2 + 2 (1 - 2 b - 4 b^2) X mu + mu^2` and eigenvalue polynomial `bulkPolyR(b, r) = r^2 + 2 (4 b^2 + 2 b - 1) r + (1 - 2 b)^2` (`r = lambda / p^2 = -mu / X`), proves the exact reduced discriminant `8 b^2 (2 b^2 + 2 b - 1)`, full discriminant `32 b^2 (2 b^2 + 2 b - 1)`, completed squares, and sign witnesses (`-3/16` at `1/4`, `-11/16` at `-1/4`, `-8` at `-1`, `1` at `1/2`, `24` at `1`, `0` at `0`).
  - Proves that `G_DW^{-1} K_{1, beta}` (strictly at `alpha_gf = 1`) fails bulk parameter-ellipticity on `C \ (0, oo)` for EVERY `b != 0`: complex-conjugate eigenvalues on `2 b^2 + 2 b - 1 < 0` (witnessed at `b = 1/4` by `4 Q_{1/4}(X, mu) = (X + mu)^2 + 3 mu^2 > 0`), degenerate `{0, -2}` at `b = 1/2`, strictly negative real eigenvalues outside via `4 b^2 + 2 b - 1 = 2 b^2 + (2 b^2 + 2 b - 1) > 0`, and unified `0 < bulkPolyR b r` for every `b != 0, r > 0` (vs. double positive root `r = 1` at `b = 0`).
  - **Two-parameter positive control (`beta_bulk_2param_positive_control`):** For the full two-parameter scalar bulk polynomial `bulkPoly2Param(a, b, r) = a r^2 + (8 b^2 + 4 b - a - 1) r + (1 - 2 b)^2`, proves `bulkPoly2Param 1 b r = bulkPolyR b r` and at `(a, b) = (2, 1/4)` proves `bulkPoly2Param 2 (1/4) r = 2 (r - 1/4) (r - 1/2)` (strictly positive real roots `1/4 > 0` and `1/2 > 0`), establishing that the `alpha_gf = 1` obstruction does NOT exclude bulk ellipticity at general `(alpha_gf != 1, beta != 0)`.
- **Type I / II / III Lopatinskii–Shapiro classification & excised-tube affine slope (`typeI_normal_diff_nullmode`, `typeI_typeIII_mu0_scalar_det_zero`, `typeII_lmp_passes_all_alpha_pos`, `typeI_oblique_det_and_eigenvalues`, `geometric_tube_bc_zero_replica_slope`):**
  - Explicit flat-half-space verification of the normal-diffeomorphism nullmode `v_0 = -(1/k) e^{-k r} cos(k x^1)` (`h_{00} = 2, h_{01} = 1, h_{ij} = 0`), annihilating `K_alpha h` for all `alpha` and `G_mu` iff `beta = 0`, contrasted with Type III natural BCs (`nT = -2 != 0`).
  - Exact `mu = 0` scalar Jordan-basis verification across all 4 linearly independent decaying modes for general `alpha != 0, 1`: exact `4x4` determinant `0` for Type I (normal diff `v_0`) and Type III (tangential diff `v_1`: `(0, -1, 2, 0) e^{-r}`), contrasted with nonzero Type II natural (`1 / (2 (alpha - 1)^2)`), Type II literal LMP (`alpha / (alpha - 1)^2`), and Jordan-free `alpha = 1` Type II LMP (`s^3 / 4` natural, `s^3 / 2` literal).
  - Exact first-principles vector Jordan-basis and `mu != 0` vector rational verification (`typeII_lmp_passes_all_alpha_pos`): true decaying vector Jordan modes `v0 = (-1, 1, 0, 0)` and `v1 = ((alpha + 1)/(alpha - 1), 0, -1, 1)` solve the exact variational Euler–Lagrange equations for all `alpha != 1`. Type II vector Jordan determinants equal `± 2 / (alpha - 1) != 0` (including `alpha = 2`), exact `mu != 0` vector rational identities give `mu -> 0` limits `± 2 / (1 + alpha) != 0` (`± 2/3` at `alpha = 2`), and the `mu -> 0` scalar limits equal `1 / (4 alpha) > 0` (`1/8` at `alpha = 2`) and `1 / 2 > 0` (the full `4x4` `mu != 0` scalar Lopatinskii–Shapiro determinant is proved in Audit 41). Type III fails at `mu = 0` in BOTH scalar (`v_1`) and vector (`v_2, v_3`) blocks for all `alpha > 0` (`v0 = (-1, 1) e^{-r}` annihilates `nat02` and `nat12`, while failing Type II since `u02(0) = -1 != 0`).
  - Type I oblique determinant `det_I(b, s) = -((2 b - 1) s^2 + 2 b + 1) / 2`, matching `det(-s I + i Gamma^1) = s^2 - (2 b + 1)/(1 - 2 b)`, yielding the **minimal-Laplacian** (`beta_bulk = 0, alpha_gf = 1`, NOT `K_{1, beta}`) strong-ellipticity failure root `mu_*(b) = -4 b / (1 - 2 b) < 0` on `0 < b < 1/2` (`mu_*(1/4) = -2`, `eigSq(1/4) = 3`).
  - Affine replica-slope operator `affineReplicaSlope c0 c1 alpha = (c0 + c1 * alpha) - alpha * c1 = c0` (`= 0 <-> c0 = 0`), with helicity-summed `alpha`-independent Robin traces `4` (Ch.A) and `2` (Ch.B) forcing `c0 = 0` (replica slope `0`), contrasted with inconsistent Ch.C branes `c0 = -8 != 2` (`nu_only`) and `c0 = +8 != 2` (`minus_s_only`).
- **Bulk Euler no-go & exact genus-`g` Riemann–Roch identity (`bulk_euler_preserves_B_minus_K4`, `codim2_defect_uniquely_closes_preserving_B`, `genus_g_surface_determinant_identity`):**
  - Bulk Euler counterterm `c_3 E_4` shifts `B -> B + c_3 chi`, `K_4 -> K_4 + c_3 chi` while preserving `B - K_4` identically; fixing `K_4 = 122/45 -> 212/45` at `chi = 2` forces `c_3 = 1` and breaks the smooth baseline to `B_bulk = 302/45 != 212/45` (`c_M = 151/45 != 106/45`).
  - Simultaneous preservation of `B = 212/45`, `K_4 = 212/45`, and flatness `a_4'(1) = 0` holds iff `(X(1), X'(1)) = (0, -2)` (equivalently `c_S * chi_S = 2`, `c_S = 1` on `S^2`).
  - On any compact oriented surface of genus `g` (`chi = 2 - 2 g`), proves the universal unprimed identity `a_2(J) - a_2(D_C) = chi` AND the exact Riemann–Roch primed relation `a_2'(D_CKV) = a_2(D_C) - N_QD` (`a_2(J) - a_2'(D_CKV) = chi + N_QD` whenever `N_CKV - N_QD = 3 chi`), explicitly verified across `g = 0` (`S^2`, `N_CKV = 6, N_QD = 0 -> a_2' = -10/3 = a_2(D_C)`), `g = 1` (`T^2`, `N_CKV = N_QD = 2 -> a_2' = -2 != 0 = a_2(D_C)`), and `g = 2` (`chi = -2, N_CKV = 0, N_QD = 6 -> a_2' = -8/3 != 10/3 = a_2(D_C)`), plus the once-per-tube `(2, 0)` obstruction at `g = 0`.
- **Horizon MOTS Schur equivalence / `h_VV` departure, consistent Gaussian identity & fixed-mass scaling (`mots_schur_equiv_extremal`, `gaussian_replica_consistent_expectation_identity`, `power_law_mn_requires_gamma1_neg2`):**
  - Exact Raychaudhuri identity `-(1/4)(-V_0 / b^2)^2 = -V_0^2 / (4 b^4)` and corrected relative sign in `-A^(2)_xi = J * xiU * xiV + (V_0^2/(4 b^4)) * xiU^2 - PU * xiU - PV * xiV` (sign convention: `(PU, PV)` in `horizonAreaQuadNeg` equals `-(P_U h, P_V h)` in Audit 41's `+A_L^(2)` expansion), giving `-A^(2)_ext = -PU * PV / J + (V_0^2/(4 b^4)) (PV / J)^2` (equivalently `+A^(2)_ext = +PU * PV / J - (V_0^2/(4 b^4)) (PV / J)^2`). Formalizes the exact perturbed null-normal MOTS shift (`arXiv:2611.34924v5` Sec. 5.5 Eq. `(5.67)`, `bfent:marginal-surface`): `Theta_{(l)}^(1) = (-J xiU + PV) - (V_0 / (2 b^2)) h_VV = 0` yields `xiU_MOTS = (PV - (V_0/(2 b^2)) h_VV) / J`, matching `xiU_ext` and `A_ext` identically (independent of `xiV`) whenever `V_0 = 0` or `h_VV = 0`, and departing when `V_0 != 0` and `h_VV != 0` by an explicit `xiV`-dependent residual plus the boost-weight-0 linear shift `-(V_0 / (2 b^2)) PU * h_VV / J`.
  - Exact consistent-sign 1D Gaussian replica expectation-value identity (`s[h] = s_0 + (1/2) c_q h^2`, `<s^(2)>_1 = c_q / (2 k_h)`): `(1 - n d_n) log Z_n|_{n=1} = log Z_1 + s_0 + c_q / (2 k_h) = log Z_1 + <s[h]>_1` identically (zero doubling), alongside the 2D cone `a_1` ladder `(-23/3, -17/3, -11/3, -5/3)` with step `+2` and 4D Ricci-flat `S^2` `a_4` table (`38/9 + 22/45 = 212/45`).
  - Exact `K_4 -> (w_4, c_D, q, c_M)` parameter map across `212/45`, `122/45`, `32/45` (`v5` Sec. 5.6 Eqs. `(5.105)`, `(5.107)`, `(5.113)`–`(5.116)`, App. D.4 Eq. `(D.97)`), and power-law replica width scaling `-gamma_1 / 2 = 1 <-> gamma_1 = -2` (contrasted with `v5` Sec. 5.6 Eq. `(5.88)` `bfent:clock-shared-area`, which has `gamma_1 = 0` and `O(1)` shift `+1/2` matching Eq. `(5.90)` `bfent:shared-area-entropy`).

---

## 2. `AllEllBrstAndSharpConeTrace.lean` (7 public theorems)

- **All-`ell` warped ghost Frobenius obstruction (`warped_ghost_frobenius_den_pos`, `warped_ghost_frobenius_sol_verified`, `all_ell_two_div_lead_independent_of_L`, `warped_ghost_frobenius_ell_witnesses`):**
  - Strictly positive Frobenius denominators `2 n - 1 > 0` for all `n > 1`, with `solC3Coeff n < 0` and `solB4Vm n > 0`.
  - Exact rational and cleared-denominator verification plus uniqueness of `solA2(n, L) = (3 L n^2 - 4 n^2 + 3 n + 1) / (12 n (2 n - 1))`, `solC3Coeff(n) = -n / (16 (2 n - 1))`, `solB4Vm(n) = n / (48 (2 n - 1))` across ALL `L` and ALL `n > 1`.
  - `L`-independent leading 2D normal-plane Friedrichs divergence `2 (1 - 1/n) > 0` at `r^{-1/n}` (subleading `v_+` softer by `+2`, `v_S` and `A_{1,-1} v_-` softer by `+4`), with diverging radial `H^1` exponent `-1 - 2/n < -1` and finite tangential `S^2` `H^1` exponent `1 - 2/n > -1` for all `n > 1, L >= 0`, witnessed at `n = 2, L in {0, 2, 6}`.
- **Gate G5 sharp-cone Ch.D trace divergence vs. pure-gauge survival (`sharp_cone_PhD_diverges_for_all_n_gt_1`, `sharp_cone_PLvF_survives_vs_2d_trace_h1_obstruction`, `sharp_cone_chB_vs_chD_trace_asymmetry`):**
  - On genuine `k = 1` Friedrichs Ch.D metric perturbations (`h_T = r^{1/n}`), `P h_D` diverges with exponent `(1 - n)/n < 0` and coefficient `-1 / (2 n) < 0` for all `n > 1` (vs. `0` for cyclic `k = n` and `> 0` for deficit `0 < n < 1`; Krein Ch.D diverges with `-1/n - 1 < -1` for all `n > 0`).
  - On the pure-gauge Friedrichs ghost image `h = L v_F` (`v_F = r^{1 - 1/n}`), `h_T(L v_F)` vanishes on the flat cone and enters at `2 r^{2 - 1/n}` (`2 - 1/n > 1`) on warped Schwarzschild, so `P(L v_F)` carries exponent `1 - 1/n = nuTilde n > 0` and vanishes as `r -> 0` (matching `-J v_F|_S = 0` — the smooth Ward identity survives at `r = 0`), whereas the `r^{-1/n}` `H^1` obstruction lives in the 2D normal-plane trace `2 div_{2D}(v_F)` (Ch.A trace `D_0`, not `h_T`).
  - Complete channel-by-channel Ch.B vs. Ch.D trace exponent asymmetry at `k = 1` for `n > 1`.

---

## 3. `Q04NoGoSynthesis.lean` (3 public theorems)

- **`Q04NoGoAnalyticBridge`, `noGoBridge_consequences`, `schwarzschildNoGoBridgeWitness`, `schwarzschild_noGo_witness_certified`:** Explicit interface separating continuum hypotheses from machine-certified rational consequences, instantiated non-vacuously on Schwarzschild (`chi = 2, b = 1, J = 7, V_0 = 2, n = 2, L = 6, beta = 1/4, c0 = 0, c1 = -8`) with every witness assertion proved directly through `noGoBridge_consequences`.
- **`q04_coupled_tube_and_all_ell_brst_master_synthesis`:** Master synthesis theorem uniting `alpha_gf = 1` bulk failure and `(2, 1/4)` two-parameter positive control, Type I/II/III Lopatinskii–Shapiro classification, geometric excised-tube affine zero-slope no-go, bulk Euler vs. codimension-2 closure, exact genus-`g` Riemann–Roch relation, consistent-sign Gaussian expectation identity, horizon MOTS Schur equivalence & non-bifurcate `V_0 * h_VV` departure, power-law width scaling, all-`ell` warped ghost Frobenius `H^1` divergence, and Gate G5 Ch.D divergence vs. pure-gauge survival.

---

## 4. Sources, provenance, and AI-assistance disclosure

| Source | Role |
|---|---|
| V. Chandrasekaran, `arXiv:2611.34924v5` (Sec. 5.5 Eq. `(5.67)` `bfent:marginal-surface`; Sec. 5.6 Eqs. `(5.88)` `bfent:clock-shared-area`, `(5.90)` `bfent:shared-area-entropy`, `(5.95)`–`(5.99)`, `(5.105)`, `(5.107)`, `(5.113)`–`(5.116)`; App. D.4 Eqs. `(D.75)`, `(D.78)`, `(D.88)`, `(D.97)`) | Target paper for Campaign 001 claim `C09` / task `T07`. |
| A. Sen, `arXiv:1205.0971` | Mixed-ensemble fixed-mass `212/45` (`c_M = 106/45`) benchmark context. |
| I. G. Avramidi, G. Esposito, `arXiv:hep-th/9708163` | Strong-ellipticity obstruction framework for Euclidean gravity boundary conditions. |
| D. V. Vassilevich, `arXiv:hep-th/0306138` | Local boundary heat-kernel (`720 S E`) asymptotics. |
| H. C. Luckock (1991); I. G. Moss, S. Poletti (1990) | Type II mixed Euclidean gravity boundary conditions. |
| `arXiv:2612.30255`, App. F | Analytic-vs-algebraic bridge interface template. |

**AI-assistance disclosure:** Definitions, proofs, witnesses, and documentation in this audit were authored clean-room with AI engineering assistance under the repository MIT license, cross-checked against first-principles symbolic derivations and independent adversarial review, and typechecked by the pinned Lean `4.36.0` kernel and `leanchecker`. Independent specialist physics review is pending.

---

## 5. Kernel inventory and replay

| Module | Authored public theorems | Registered Layer 1 witnesses |
|---|---:|---:|
| `TubeEllipticityAndNoGo` | 16 | 16 |
| `AllEllBrstAndSharpConeTrace` | 7 | 7 |
| `Q04NoGoSynthesis` | 3 | 3 |
| **Total** | **26** | **26** |

Axiom replay (`VerifyAxioms.lean`) certifies all **26** authored public theorems using strictly subsets of `[propext, Classical.choice, Quot.sound]` (zero `sorryAx`, zero custom axioms, zero compiler-trust axioms).

From this directory:

```sh
lake clean && lake build
lake env leanchecker --fresh TubeEllipticityAndNoGo
lake env leanchecker --fresh AllEllBrstAndSharpConeTrace
lake env leanchecker --fresh Q04NoGoSynthesis
lake env leanchecker --fresh VerifyAxioms
awk '/^import / || /^#print axioms /' VerifyAxioms.lean | lake env lean --stdin
```

From the repository root:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 scripts/check_lean_policy.py
PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_claims.py
```
