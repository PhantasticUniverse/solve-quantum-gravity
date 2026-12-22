# Blind Single-Edit Mutation Audit — Audit 37 (`37-q04-extremal-area-gauge-invariance-and-warped-krein`)

- **Date:** `2026-12-22T19:47Z`
- **Method:** Exhaustive automated blind single-edit AST mutation sweep executed in an isolated throwaway `/tmp` copy after verifying a clean baseline pass (`11/11` tests passing, `0` warnings). Mutations cover arithmetic binary/augmented operators (`+`/`-`, `*`/`/`, `**`), comparison operators (`<`/`<=`/`>`/`>=`/`==`/`!=`), unary signs/negations (`-`, `+`, `not`), boolean logic (`and`/`or`, `True`/`False`), and integer/float numeric constants (excluding docstrings, comments, type annotations, dict keys, subscript indices, and structural list/tuple repetitions) across both implementation modules (`extremal_area_schur_and_gauge.py`, `warped_krein_brst_and_tube_obstructions.py`). Round 2 re-ran all `620` Round 1 survivors against the hardened test suite and re-ran every Round 1 timeout (`96` mutants) with `--workers 4 --timeout 120`. Following the cancellation-free Schwarzschild geometry and Taylor fallback fix in `warped_krein_brst_and_tube_obstructions.py` (which changed its AST from `1,548` to `1,574` mutants while leaving `extremal_area_schur_and_gauge.py` untouched at `2,560`), Round 3 re-ran **all `1,574`** mutants of `warped_krein_brst_and_tube_obstructions.py` against the final hardened test suite plus `--workers 4 --timeout 120` retests of all `6` Round 3 timeouts so zero surviving or assertion-killed mutants were falsely counted as timeout kills.

## Summary

| Round | Mutants Tested | Assertion-Killed | Exception/Timeout-Killed | Total Killed | Remaining Survivors (Strictly Equivalent / Non-Equivalent) |
| --- | ---: | ---: | ---: | ---: | --- |
| Round 1 (initial tests, 25s timeout) | 4,108 | 3,046 | 442 | 3,488 (84.9%) | 620 |
| Round 2 (hardened invariants + 120s timeout retest) | 4,108 | 3,276 | 422 | 3,698 (90.0%) | 410 (270 strictly equivalent / 140 non-equivalent) |
| Round 3 (final cancellation-free M2 full re-run + 120s retest) | **4,134** | **3,285** | **411** | **3,696 (89.4%)** | **438** (270 strictly equivalent / 168 non-equivalent) |

### Per-Module Breakdown (Final Round 3 Code)

| Module | Total | Final Killed (Assert / Exc) | Genuine >120s Hangs | Strictly Equivalent | Non-Equivalent (Param / Meta / Tol / Taylor) |
| --- | ---: | ---: | ---: | ---: | ---: |
| `extremal_area_schur_and_gauge.py` *(untouched since R2)* | 2,560 | **2,343** (2,061 / 282) | 65 | 174 | 43 |
| `warped_krein_brst_and_tube_obstructions.py` *(R3 full re-run)* | 1,574 | **1,353** (1,224 / 129) | 4 | 96 | 125 |
| **Total** | **4,134** | **3,696** (3,285 / 411) | **69** | **270** | **168** |

*Note on 120s timeout retests:* In Round 2 on `extremal_area_schur_and_gauge.py` (`87` Round 1 timeouts), `--workers 4 --timeout 120` resolved `18` to `AssertionError` and `4` to non-timeout exceptions, leaving `0` survivors and `65` genuine `>120s` SymPy symbolic hangs. In Round 3 on the edited `warped_krein_brst_and_tube_obstructions.py` (`6` timeouts at 30s), `--workers 4 --timeout 120` resolved `2` to `AssertionError`, leaving `0` survivors and `4` genuine `>120s` SymPy symbolic hangs (`69` total across both modules).

## Round 1 → Round 3 Hardening & Regeneration

- **`test_extremal_area_schur_and_gauge.py` (+75 net kills R1 → R2: `2,343/2,560 = 91.5%`):**
  - Pinned exact negative-control residual `Rs_wrong_ode_residual == -r^4/(4 b^2)`, exact first-variation `a1 == h22/(2 b^2) + h33/(2 b^2 sin^2 theta)`, and all six entries of `a2_table` (`scalar`, `jacobi_J`, `vec_bochner`, `hodge_1form`, `ckv_D`, `sym2_tf`).
  - Pinned exact `tr_J_ser == 2/t - 4/3`, exact Duhamel kernels `d_vperp = d_sc_m0 = (tau - 2) e^{-tau}/6`, `d_vpar = (tau + 1) e^{-tau}/6`, `d_sc_m1 = (2 tau - 3) e^{-tau}/(6 tau)`, exact `F_emb_T2_primed == A_T2/(4 pi t^2) - 1/t`, exact `Delta_s_quad`, and exact `S_rep_gen`.
  - Added direct geometry and discrete-operator invariants for `_schwarzschild_stretched_grid(32)` (`Rsp_c^2 = 1 - 1/Rs_c`, `f_c = 2 Rsp_c`, `fp_c = 1/Rs_c^2`, monotonicity, `kin_diag > 0`, `kin_off < 0`), verified default Talbot `m_half=10` agrees with `m_half=12` to `< 1e-7` (actual `3.13e-8`), tightened `talbot_vs_eigh_err < 5e-10`, per-`t` grid error ceilings, and `c_1` fits (`|c1_tlogt_fit - 1| < 0.002`, `|c1_linear_fit - 1| < 0.005`, spread `< 0.004`), and locked the published `PROOF.md` 6-decimal 3-grid convergence table (`< 1e-6`).
- **`test_warped_krein_brst_and_tube_obstructions.py` (Round 3 final: `1,353/1,574 = 86.0%`):**
  - Pinned exact symbolic expressions for `b4_360_gh`, `asymp_eta_f_integrand == pi*(alpha - 1)/4`, `Phi_w == 1 + r^2/(6 b^2) - r^4/(45 b^4)`, `V_Liouv == 2/(3 b^2)`, `inv_Rs2 == 1/b^2 - r^2/(2 b^4)`, `cent_r0`, and `delta_a4_corrected`.
  - Pinned exact `h1_integrand_F`, `h1_integrand_exp_F == -1 - 2/n`, `h1_integrand_metric_F`, `h1_integrand_exp_metric_F == -1 + 2/n`, and `A11_uK` (eliminating every non-assumption survivor in `brst_n_gt_1_form_domain_obstruction`).
  - Added direct transcendental zero verification for `_half_int_bessel_zeros` across all four half-integral orders (`-1/2, +1/2, 3/2, 5/2`), tightened coupled `3x3` spectral bounds after switching to cancellation-free Schwarzschild geometry (`max_orth_err < 2e-14`, `raw_smallest_t_err < 4.5e-4 / 3.5e-4`, `err_vs_corrected < 7e-6 / 3e-6`), asserted exact `wrong_omitted_centrifugal == -1/24` and monotone `by_t` convergence, and locked the published `PROOF.md` 6-decimal coupled spectral table (`< 1e-6`, matching independent 70-digit geometry to `< 10^{-9}`).
  - Pinned exact `ChB_uminus_bc`, `b4_360_unequal`, and `cap_integral == 1/log(R_out/delta_c)`.

## Honest Classification of 438 Remaining Survivors

Every surviving `BoolConst` assumption mutation was checked programmatically via AST against all SymPy `Basic` and `MatrixBase` objects returned by every public function in both implementation modules (`8` internal-only in Section A; `12` returned-symbol metadata changes in Section B). All `438` final survivors are partitioned with zero overlap and zero omission into **270 function-wide strictly equivalent** mutants and **168 non-equivalent** mutants:

### A. Strictly Equivalent Survivors (270)

| Count | Equivalence Class | Mathematical / Semantic Reason |
| ---: | --- | --- |
| 107 | Higher-order truncated or annihilated series terms | Terms dropped identically by `series(..., r, 0, k)` / `series(..., t, 0, 1)`, `O(r^4)` quartic term in `Rs2_fermi` invisible at `r = 0`, `r^0` constant dropped by `coeff_monomial(r^2, r^4, r^6)`, `x0 = 0 -> 1` polynomial re-expansion, `O(rho^{-2})` terms dropped at `rho = oo`, `Phi_w = 1 + O(r^2)` factor `/Phi_w -> *Phi_w`, extra Laurent/Bernoulli terms beyond needed pole/constant order, linear/quadratic `subs(e, 0 -> 1)` identities, and `e`-independent constants added to `R_scal`/`ric` producing pure algebraic `q^2` terms with zero boundary variation. |
| 50 | Exact sign, gauge, scaling & algebraic symmetries | Basis-wide sign flip in `_orthonormal_sym2_basis`, upper-triangle `+1` diagonal mutation ignored by `eigh` (`UPLO='L'`), `if 2 in idx_map -> if 3 in idx_map` (always co-occur in `active`), scale-invariant `h2` prefactor in polynomial intercept solve, `c2/c4/c6` reparameterization in `Rs_ansatz`, transverse normal-diff sign flip `x1 + e * v1 -> x1 - e * v1` at `extremal_area_schur_and_gauge.py:297` (`v1` enters `L_v_expected` only quadratically while `x0 + e * v0 -> x0 - e * v0` is assertion-killed), homogeneous kernel sign flip in `polar_l1`, `p_norm` cancellation under `G_dw`, even Gaussian parity `-xi*ph -> +xi*ph`, antisymmetric `Riem[i][j][j][i]` sign flips, `k_sum` cancellation in `gen_R4_residual`, `2*I -> 2/I` even `tau`-average sign flip, `(1-n) -> (1+n)` in `Delta_I_euler`, `sum(mult*E0) = 0` & `sum_{s=1} mult = 0` in `K4F_general_d`, `d_val in {+1,-1}`, `d/d(rr) log(rr*delta_c) = 1/rr`, and `det_rat` scaling cancellation in `g_B`. |
| 41 | Zero-initialized array/matrix padding & unused locals | Overwritten zero-initializations and extra unused dimensions (`range(4 -> 5)`, `G_lin`, `Riem0`, `h_gen`, `Riem`, `G`, `Dh`, extra zero row in `L_dH`), unused local `h_tr_orth`, and unused local `Delta_S_euler` (`Delta_S_euler_exact` is returned). |
| 25 | Unused/decoupled matrix blocks & exact algebraic invariants | Channels `A+, A-, B-, C` and their off-diagonal couplings in `H1_old` that do not enter `duhamel_{B,Dm,Dp,BDm}` and preserve exact `D_+` decoupling. |
| 20 | Identically zero terms & exact fixed-literal identities | `G0` terms cancelling between `G_a` and `P_a`, `ward_res_a0 == ward_res_a1 == 0`, `int_0^oo tau d_vperp dtau == 0`, `2*1 == 2/1` and `2*(-1) == 2/(-1)`, `Delta_I_euler(n=1) == 0` and `n`-independent `Delta_S_euler_exact`, `g_{23} == 0` in tested tube metrics, and `B_c = -vA` independent of `cA`. |
| 19 | Redundant zero-skip guards & dead branches | `if x != 0` / `and` -> `!= 1` / `or` optimization guards where multiplying/adding `0` is invariant, plus the dead `if False else ...` branch in `a2_metric_trace_free`. |
| 8 | Internal-only SymPy symbol assumption flags | `real=True`/`positive=True -> False` on strictly local symbols (`x0, x1`, `y`, `xi_r`, `K, eta`, `x`, `a0, a2, x0, x1`, `rho`, `k01..k23`) absent from every returned `Basic` and `MatrixBase` object. |

### B. Non-Equivalent Survivors (168)

| Count | Non-Equivalent Class | Why It Survived Under Current Tests |
| ---: | --- | --- |
| 56 | Small-`r` Taylor fallbacks & cutoffs in Bessel spectral solver | Mutating the `r_q < 5e-3` cutoffs, `sig_m` fallback helper, or `O(1)`/`O(r^2)` Taylor terms in `V_Liouv`, `Vc_p`, `Vc_m`, `Vc_S` inside `coupled_3x3_bessel_krein_spectral_check` shifts the tested finite-time heat-trace observables and `t -> 0` extrapolations by less than the `1e-6` published table rounding tolerance (even when individual high-`ell` eigenvalues shift substantially under exponential heat-kernel suppression). |
| 51 | Working-precision, quadrature, grid & contour parameters | Default `m_half: 10 -> 11`, `L_max` cutoff parameters, `mp.mp.dps: 35 -> 36`, sample `(num, den)` tuples and `mp.quad` breakpoint `10 -> 11` in `verify_bessel_mellin_moments_35dps`, Newton initial guesses/iterations/step/floor (`s_var`, `xv`, `15 -> 16`, `12 -> 13`, `1e-30`, conservatively including `- r_q -> + r_q` which realizes `s -> -s` exact real-arithmetic parity with `1.4e-12` float64 rounding difference), and spectral truncation (`r_max`, `m_modes: 80 -> 81`, `leggauss(240 -> 241)`). |
| 49 | Tolerance-masked subleading channel & boundary perturbations | `V_diag[1]` (`A-` mode, centrifugal `9/r^2`) and outer-boundary `r_max = 1.8` cells/flux in `extremal_area_schur_and_gauge.py` (exponentially suppressed at `t <= 0.016`), plus subleading `v_-` / `v_S` coupling, `R2_m`, `C_mS`, and `nu_m` mutations in `coupled_3x3_bessel_krein_spectral_check` falling inside the `1e-6` published table rounding / tolerance. |
| 12 | Returned SymPy symbol assumption metadata | `real=True`/`positive=True -> False` on symbols returned in output dicts, expressions, or `MatrixBase` objects (`H22, H23, H33` and `p0, p1, k2, k3` in `schwarzschild_near_horizon_and_fermi_area`; `t` in `slaved_vs_integrated_brane_prescriptions`; `A_T2` in `independent_F_emb_analytic_derivations`; `c3, chi_S` in `bare_contraction_blind_identity_and_countertest`; `E_0, K_exc, alpha, b, eta, nu, r, s, sigma` in `warped_ghost_fps_and_corrected_krein_theorem`; `E_0, s` and `d` in `absolute_sharp_cone_friedrichs_cusp_theorem`; `r` and `n` in `brst_n_gt_1_form_domain_obstruction`; `alpha, r` and `C2323, C_sq, K_b, K_m` in `coupled_tube_bc_counterexample_and_order_of_limits`), altering `.assumptions0` metadata while algebraic residuals remain identical. |
