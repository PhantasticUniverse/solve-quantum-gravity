# Audit 38 (Lean 4). Smooth extremal-area Schur reduction, two-parameter gauge invariance, corrected warped Krein jump, absolute Friedrichs cusp, and `n > 1` BRST form-domain obstruction

*Timestamp: `2026-12-22T18:00Z` · Target campaign: Campaign 001 (`arXiv:2611.34924v5`) · Scope: `C09` / `T07`.*

The Lean `4.36.0` package uses core `Init` libraries only (zero Mathlib, zero external dependencies, zero custom axioms). All **30** authored public theorems (`17 + 10 + 3`) compile with `-DwarningAsError=true`; all **30** are registered as Layer 1 witnesses in `audit.json`.

**Scope separation (modeled on `arXiv:2612.30255`, App. F).** Lean certifies exact rational algebra, order inequalities, explicit counterexamples, and conditional implications over the structures defined in these files. Continuum PDE/spectral realization — including deriving `X_ext[g]` from the fluctuating Lorentzian cut and reduced gluing variables, matching functional measures and determinants under a common regulator, resolving the `r^{-1/n}` trace-channel BRST obstruction across all channels and nonzero tangential momenta, deriving coupled metric-ghost excised-tube boundary conditions and Lopatinskii–Shapiro / strong ellipticity, controlling `P^\dagger J^{-1} P` on singular limiting domains, charge/area renormalization (Newton's constant, Euler counterterm, and surface counterterms), deriving the constrained fixed-mass Hessian and Jacobian, and establishing the remaining closure target (`X_unresolved(1) - X_unresolved'(1) = +2`, or `X_remaining(1) = 0` and `X_remaining'(1) = -4` with unchanged smooth `n = 1` baseline) — remains an external analytic obligation.

---

## 1. `ExtremalAreaSchurGauge.lean` (17 public theorems)

Exact rational analysis on `Rat` (`Init.Data.Rat.Lemmas`, `Init.Grind.Ordered.Rat`) of the smooth-background extremal-area response:

- **2D determinant expansion & exact metric-trace cancellation (`surfTracelessSq_nonneg_and_zero_iff`, `det2_expansion_trace_cancel`):** For any symmetric `2x2` perturbation `(h11, h12, h22 : Rat)` with trace `hT = h11 + h22` and traceless part `hHat = (h11 - hT/2, h12, h22 - hT/2)`, `h11^2 + 2*h12^2 + h22^2 = hHat_sq + (1/2)*hT^2`, so `(1/8)*hT^2 - (1/4)*(h11^2 + 2*h12^2 + h22^2) = -(1/4)*hHat_sq <= 0` (vanishing iff pure trace `h11 = h22 ∧ h12 = 0`), matching `(1/2)*(h11*h22 - h12^2) - (1/8)*hT^2`.
- **Jacobi positivity & Schur-complement reduction (`jacobi_eig_schwarzschild_pos`, `jacobi_schur_completed_square`, `jacobi_schur_unique_minimizer`, `full_extremal_area_schur_reduction`):** On the Euclidean Schwarzschild `S^2` bolt (`J = -Delta_{S^2} + 1/b^2`), `L + 1/b^2 >= 1/b^2 > 0` for `L >= 0, b != 0`. For every `j != 0`, `(1/2)*j*xi^2 - p*xi = (1/2)*j*(xi - p/j)^2 - p^2/(2*j)`; for `j > 0`, `xi* = p/j` is the unique global minimizer achieving `-p^2/(2*j) <= 0` (strictly negative when `p != 0`), yielding `A_ext^(2) = -(1/4)*hHat_sq - p^2/(2*j) <= 0` with zero `hT` dependence.
- **Finite-dimensional delta-functional Jacobian identity (`delta_jacobian_vs_gaussian_factor`):** Under invertibility (`j != 0`), `(1 / |j|) * |j| = 1`, contrasted with the integrated Gaussian brane factor `nu * j`, which remains strictly positive for `nu > 0` and strictly negative (wrong-sign Gaussian exponent) for `nu < 0` when `j > 0`.
- **Two-parameter gauge-invariance cancellation & Ward identity (`ExtremalGaugeWardBridge`, `extremal_gauge_ward_zero_derivative`, `propagator_alpha_longitudinal_identity`, `alpha_gf_gauge_cancellation`, `two_parameter_gauge_cancellation`, `schwarzschildAlphaWardWitness`):**
  - Abstract Ward-identity bridge encoding `dK4Frozen + dK4Emb = 0` from linearized gauge annihilation `extGaugeResidual = 0`.
  - Longitudinal scalar propagator identity for `K_alpha = K_1 + 2*(alpha^{-1} - 1)*G^dag G` (`K_alpha^{-1} - K_1^{-1} = ((alpha - 1)/2)*L*D^{-2}*L^dag`).
  - Multiplicative de Donder `alpha_gf` family: `-chi + chi = 0` (`-2 + 2 = 0` on `S^2`).
  - Non-harmonic `G_beta = G - beta d tr(h)` family with `lambda = beta / (1 - 2*beta)` (`beta != 1/2`): `delta_beta_frozen = +(16/3)*lambda^2`, `delta_beta_emb = -(16/3)*lambda^2`, sum `= 0` (witnessed at `beta = 1/4`: `lambda = 1/2`, `+-4/3`), and combined two-parameter cancellation `(-2 + delta_beta_frozen) + (2 + delta_beta_emb) = 0`.
- **Coincident heat-kernel moments & conditional `122/45` accounting (`emb_harmonic_numerator_sum`, `emb_heat_kernel_moment_assembly`, `conditional_extremal_area_122_45`, `extremal_area_residual_target`):**
  - Restricted harmonic numerator sum `L*(1 + t*(4 + t*L)/3) - t*L + 1 = L + 1 + t*L*(1 + t*L)/3`.
  - Moments `1/3 + 2/3 = 1`, giving `Delta K_4^{emb} = +2` on `S^2` (`+chi` for invertible-Jacobi totally geodesic bolts; flat `T^2` carries translation zero modes) and `(X_emb(1), X_emb'(1)) = (0, -2)`.
  - Conditional bare extremal-area accounting: `212/45 - 4 + 2 = 122/45` (`(61/45)*chi` at `chi = 2`), `a_4'(1) = +2`, `w_4 = 77/90`, `c_D = 167/90`, `q = 167/212`, `c_M = 61/45`.
  - Residual target for `X_remaining = X_emb + X_unresolved`: restoring `212/45` alone holds iff `X_unresolved(1) - X_unresolved'(1) = +2` (witnessed by `(2, 0)` without flatness); flatness alone holds iff `X_unresolved'(1) = -2`; simultaneous flatness and unchanged smooth `n = 1` baseline holds iff `X_unresolved'(1) = -2 ∧ X_unresolved(1) = 0`.
- **Algebraic `S^2` CKV zero-mode arithmetic (`ckv_s2_zero_modes_and_primed_a2`):** Given the `S^2` CKV eigenvalue formula `l(l + 1) - 2` and supplied polar + axial multiplicities `2*1 + 1 = 3` each at `l = 1` (covariant vector-harmonic verification is performed in Audit 37), proves `1*(1 + 1) - 2 = 0`, positivity for all `l >= 2`, total multiplicity `3 + 3 = 6`, and `a_2'(S^2, D_CKV) = 8/3 - 6 = -10/3` (refuting the rotational-Killing-only value `8/3 - 3 = -1/3`).
- **Blind Sen fixed-mass identity & nonzero `m_p` countertest (`sen_fixed_mass_blind_and_mp_countertest`):** For `m_1 != 0` and `m_n = m_1 + (n - 1)*m_p` (`hbar = 1`), substituting `s = s_M + a/(2*m_1)` into `S_rep(s) = logZ1 + s + (m_p - a)/(2*m_1)` cancels `a` identically for every `a` and leaves exact residual `m_p/(2*m_1)` (vanishing iff `m_p = 0`; witness `m_1 = 1, m_p = 2, a = 10` leaves residual `1 != 0`).

---

## 2. `WarpedKreinAndBrstDomains.lean` (10 public theorems)

- **Warped centrifugal expansion & 4D Liouville potential (`warped_centrifugal_exact_expansion`, `schwarzschild_rs_sq_and_liouville_potential`):** Cleared-denominator identity for `f(r) = alpha*r*(1 - r^2/(6*b^2))`, `sigma = k/alpha - s` matching `(k - s*f')^2 / f^2` to `sigma^2/r^2 + (s*sigma + sigma^2/3)/b^2` with exact `O(r^2)` remainder; corrected quartic coefficient `+1/48` in `R_s^2 = b^2 + r^2/2 + r^4/(48*b^2) + O(r^6)`; and 4D Schwarzschild volume-element Liouville potential `V_L(0) = 2/(3*b^2)`.
- **Corrected warped Krein-vs-Friedrichs `a_4` jump & counterexample (`deltaA4_warped_krein_exact`, `ghost_linear_decoupling_and_counterexample`):** With `M_0(nu) = nu`, `M_1(nu) = (2/3)*nu*(1 - nu^2)`, and `sigma^2 = nu^2`, summing intrinsic `(1/3 + E_0)*nu`, Liouville `-(2/3)*nu`, metric warping `+(1/3)*nu*(1 - nu^2)`, and centrifugal `-nu*(s*sigma + sigma^2/3)` gives `E_0*nu - s*sigma*nu - (2/3)*nu^3`. The linear `O(nu)` terms cancel identically (`1/3 - 2/3 + 1/3 = 0`), leaving linear coefficient `E_0` (so `Delta K_4^{gh, K-F} = 0` at `E_0 = 0`). At `nu = 1/2, s = 1, E_0 = 0`, `sigma = +1/2` gives `-1/3` and `sigma = -1/2` gives `+1/6`, both distinct from the buggy formula `E_0*nu - (1/3)*nu^3 = -1/24`.
- **Absolute sharp-cone Friedrichs cusp theorem (`sharp_cone_friedrichs_cusp_theorem`):** Summing `K_{4,F}(s, E_0; d) = 1/45 - s^2/6 + E_0*(1/6 - d*s/2)` across all 7 gravity+ghost blocks `(2, 4, 2, 1, 1, -4, -4)` yields `2*d - 58/45` identically: `32/45` on the deficit side (`d = +1`) and `-148/45` on the excess side (`d = -1`). Excess-side smoothing-selected Ch.A (`2*(-(-2)*2) = +8`) and Ch.B (`4*(-(1)*1) = -4`) Krein flips sum to `+4`, restoring `-148/45 + 4 = 32/45`.
- **Signed `n > 1` BRST `L^2` vs. Friedrichs `H^1` obstruction (`replica_brst_l2_vs_h1_obstruction`, `susy_s2_irregular_limit_point_ge_two`, `chB_k0_projected_residual_nonzero`):** For every `n > 1` (`nuTilde(n) = 1 - 1/n > 0`), the Friedrichs ghost `u_F = r^{nuTilde}` satisfies `A_{1,1} u_F = 0`, `B_{1,1} u_F = -2*nuTilde*r^{-1/n}`, and `2 div(xi)` carries `L^2(r dr)` exponent `1 - 2/n > -1` (strictly `L^2`) yet `H^1(r dr)` gradient exponent `-1 - 2/n < -1` (strictly non-`H^1`, failing ordinary Friedrichs form-domain membership and opposite to the `k = 1, s = 0` metric Friedrichs exponent `+1/n > 0`). Unconditionally (independent of boundary conditions), the Krein ghost `u_K = r^{-nuTilde}` maps under `A_{1,1}` to exponent `-2 + 1/n` with `L^2(r dr)` exponent `-3 + 2/n < -1`. For `n >= 2`, the `k = s = 2` irregular index `nu_2(n) = 2*(1 - 1/n) >= 1` leaves the limit-circle window (`nu_2(2) = 1`). The projected `k = 0` Ch.B residual `4*nuTilde(n) > 0` is explicitly scoped strictly to the `k = 0` boundary condition (nonzero tangential-momentum terms remain untested).
- **Coupled Ch.A excised-tube boundary counterexample & Ch.B mode (`chA_pure_helicity_violates_coupled_bc`, `chB_opposite_helicity_harmonic_mode`):** Under `(v = -u, c = 0)` (`v' = -u'`), `B_v = -B_u` holds yet the missing third coupled variational residual `B_c = -v = 0` holds iff `u = 0`. Separately, the opposite-helicity Ch.B decaying mode `p = -(1 + k/alpha)` satisfies both `p + (1 + k/alpha) = 0` and `p^2 - (k/alpha + 1)^2 = 0`.

---

## 3. `ExtremalAreaSynthesis.lean` (3 public theorems)

- **`ExtremalAreaAnalyticBridge`, `extremalBridge_consequences`, `schwarzschildExtremalBridgeWitness`, `schwarzschild_witness_yields_122_45`:** Explicit interface separating continuum smooth-bolt analytic hypotheses (positive lowest normal Jacobi eigenvalue excluding flat `T^2` zero modes, coincident moments `1/3` and `2/3`, Ricci-flat bolt baseline, and `E_0^{gh} = 0`) from exact rational consequences (including universal `O(nu^2)` linear ghost Krein factorization for all `nu, s` on both `sigma = ±nu` branches), instantiated on Euclidean Schwarzschild (`chi = 2, b = 1`).
- **`q04_extremal_area_and_warped_krein_master_synthesis`:** Master `v0.13.0` theorem uniting two-parameter gauge cancellation, `122/45` conditional accounting, the `+2` residual target, the universal single-channel warped Krein jump assembly + universal `O(nu^2)` linear ghost decoupling + `nu = 1/2` counterexample, the absolute sharp-cone Friedrichs cusp (`32/45` vs. `-148/45`), the `n > 1` BRST `H^1` obstruction and unconditional Krein Ch.A non-`L^2` image, the coupled Ch.A counterexample, the `S^2` CKV `8/3 - 6 = -10/3` arithmetic, and the blind Sen fixed-mass identity.

---

## 4. Sources, provenance, and AI-assistance disclosure

| Source | Role |
|---|---|
| V. Chandrasekaran, `arXiv:2611.34924v5` (Eqs. 5.67, 5.94, 5.96–5.97, D.5–D.8, D.75–D.84, D.96–D.97) | Target paper for Campaign 001 claim `C09` / task `T07`. |
| A. Sen, `arXiv:1205.0971` (Eq. 1.4) | Mixed-ensemble fixed-mass `212/45` benchmark context. |
| D. S. Ageev, `arXiv:2612.15375v1` | Off-shell bare operator reference (`Delta K_4 = -4` comparison). |
| F. Bastianelli, R. Bonezzi, M. Melis, `arXiv:2206.13287` (Eqs. 35–36) | Smooth 4D off-shell heat-kernel `b_4` cross-check. |
| I. G. Avramidi, G. Esposito, `arXiv:hep-th/9708163` | Strong-ellipticity obstruction context for Euclidean gravity BCs. |
| D. V. Vassilevich, `arXiv:hep-th/0306138` (Secs. 5.3–5.4) | Mixed vs. oblique boundary-condition class context. |
| X. Dong, D. Harlow, D. Marolf, `arXiv:1811.05382`; X. Dong, D. Marolf, `arXiv:1910.06329` | Area/effective-entropy operator context. |
| `arXiv:2612.30255`, App. F | Analytic-vs-algebraic bridge interface template. |

**AI-assistance disclosure:** Definitions, proofs, witnesses, and documentation in this audit were authored clean-room with AI engineering assistance under the repository MIT license, scoped to referee-verified theorems and explicit counterexamples following independent adversarial review, and typechecked by the pinned Lean `4.36.0` kernel and `leanchecker`. Independent specialist physics review is pending.

---

## 5. Kernel inventory and replay

| Module | Authored public theorems | Registered Layer 1 witnesses |
|---|---:|---:|
| `ExtremalAreaSchurGauge` | 17 | 17 |
| `WarpedKreinAndBrstDomains` | 10 | 10 |
| `ExtremalAreaSynthesis` | 3 | 3 |
| **Total** | **30** | **30** |

Axiom replay (`VerifyAxioms.lean`) certifies all **30** authored public theorems using strictly `[propext, Classical.choice, Quot.sound]` (zero `sorryAx`, zero custom axioms, zero compiler-trust axioms).

From this directory:

```sh
lake build
lake env leanchecker --fresh VerifyAxioms
awk '/^import / || /^#print axioms /' VerifyAxioms.lean | lake env lean --stdin
```

From the repository root:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 scripts/check_lean_policy.py
PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_claims.py
```
