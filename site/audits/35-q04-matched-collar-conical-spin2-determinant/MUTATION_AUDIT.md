# Blind Single-Edit Mutation Audit — Audit 35 (`35-q04-matched-collar-conical-spin2-determinant`)

- **Date:** `2026-12-22T16:17Z`
- **Method:** Exhaustive automated blind single-edit AST mutation sweep executed in an isolated throwaway `/tmp` copy after verifying a clean baseline pass (`13/13` tests passing, `0` warnings). Mutations cover arithmetic binary/augmented operators (`+`/`-`, `*`/`/`, `**`), comparison operators (`<`/`<=`/`>`/`>=`/`==`/`!=`), unary signs/negations (`-`, `+`, `not`), boolean logic (`and`/`or`, `True`/`False`), and integer/float numeric constants (excluding docstrings, comments, type annotations, dict keys, subscript indices, and structural list/tuple repetitions) across all three implementation modules (`collar_susy_and_negmodes.py`, `collar_heat_kernel_and_weyl.py`, `warped_tube_and_bdy.py`). Round 3 re-ran the full 1,214-mutant sweep on `collar_susy_and_negmodes.py` (with a 120s retest of every slow mutant, eliminating all false timeout kills). None of the three implementation modules had executable AST nodes modified.

## Summary

| Round | Mutants Tested | Assertion-Killed | Exception/Timeout-Killed | Total Killed | Remaining Survivors (Strictly Equivalent / Non-Equivalent) |
| --- | ---: | ---: | ---: | ---: | --- |
| Round 1 (initial tests) | 3,742 | 2,712 | 487 | 3,199 (85.5%) | 543 |
| Round 2 (hardened invariants) | 3,742 | 2,912 | 490 | 3,402 (90.9%) | 340 |
| Round 3 (strict ULP lock & outward ceilings, full re-run) | 3,742 | **2,918** | **488** | **3,406 (91.0%)** | **336** (229 strictly equivalent / 107 non-equivalent) |

### Per-Module Breakdown (After Round 3)

| Module | Total | R1 Killed (Assert / Exc) | R2+R3 Net Change (Assert / Exc) | Final Killed (Assert / Exc) | Strictly Equivalent | Non-Equivalent (Param / Meta / Tol / Guard) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `collar_susy_and_negmodes.py` | 1,214 | 990 (927 / 63) | +178 (+177 / +1) | **1,168** (1,104 / 64) | 34 | 12 |
| `collar_heat_kernel_and_weyl.py` | 1,340 | 1,196 (1,007 / 189) | +4 (+4 / +0) | **1,200** (1,011 / 189) | 98 | 42 |
| `warped_tube_and_bdy.py` | 1,188 | 1,013 (778 / 235) | +25 (+25 / +0) | **1,038** (803 / 235) | 97 | 53 |
| **Total** | **3,742** | **3,199** (2,712 / 487) | **+207** (+206 / +1) | **3,406** (2,918 / 488) | **229** | **107** |

## Round 1 → Round 3 Hardening

- **`test_collar_susy_and_negmodes.py` (+178 net kills: +174 R2, +4 empirical R3 AST kills):**
  - Tightened all 12 40-dps `mpmath.iv` Rayleigh-Ritz enclosures with exact quantum-number checks (`s, k, c_curv` — catching `c_curv: 4 -> 5` and `2 -> 3` mutations), two-sided `1e-6` relative bounds on `(q_upper, d_upper, mu_cert)`, published `PROOF.md` strictly outward-rounded table inequalities (`q_upper <= pub_q`, `d_upper <= pub_d`, `mu_cert >= pub_mu`), and default `partition_scale=2` parity.
  - **Round 3 full re-run (+4 empirical AST kills, plus 2 manual bare-`math.inf` kills):** Added direct 50-dps ULP comparison against raw `mpmath.iv` endpoints (`mp.mpf(q_upper) > q_up_ref`, `mp.mpf(d_upper) > d_up_ref`, `mp.mpf(mu_cert) < mu_a_ref`) alongside tightened outward-rounded `PROOF.md` ceilings. Re-running all 1,214 AST mutants of `collar_susy_and_negmodes.py` (with a 120s retest of slow cases, zero remaining timeouts) empirically killed 4 Round 2 AST survivors — **3 directly killed by the Round 3 ULP block** (`q_sum + q_ends -> -`, `d_sum + d_ends -> -`, and `mu_lower = math.nextafter(..., -math.inf) -> +math.inf`) and **1 killed by the tightened published denominator ceiling** (`h: Fraction(1, 1024) -> Fraction(2, 1024)` failing `cert.d_upper <= pub_d`) — while also resolving 2 prior 25s-timeout kills into clean `AssertionError` kills. Independently verified outside the unary-op AST set that manually reversing bare `math.inf -> -math.inf` on `q_upper` and `d_upper` is also assertion-killed by the ULP block.
  - Added direct checks of `_interval_partition()` gap-free/overlap-free coverage on `[1/1024, 128]`, central finite-difference verification of `_trial_values()`, dataclass `frozen=True` immutability checks on `TrialSpec` and `RayleighCertificate`, and macroscopic `_analytic_end_bounds()` checks at `h = 1/4, cutoff = 4` cross-checked against independent 30-dps `mp.quad` tail moment integrals.
  - Pinned exact `friedrichs_chA_l2_exponent == 2/alpha_c - 3` and explicit limit-circle tip-$L^2$ bounds (`0 < nu < 1` on `1/2 < alpha < 1`), evaluated `eh_pure_gauge_xx` on concrete test functions (`f = r^3, xi_r = r^2 -> 18/r`), and tightened all 7 outputs of `sign_changing_curvature_witness()` plus default-argument parity (`< 1e-9` / `1e-10`).
- **`test_collar_heat_kernel_and_weyl.py` (+4 kills):**
  - Added exact key-set assertion `set(res["susy_analyticity"].keys()) == {(0, 0), (1, -1), (1, 1), (2, -2), (2, 2)}` (killing omitted/shifted spin loops in `unification_table_2d_cone`).
- **`test_warped_tube_and_bdy.py` (+25 kills):**
  - Added first-principles locks for Vassilevich Eq. (5.33) normal-derivative coefficients `(240 Pi_+ - 120 Pi_-) E_n` and `(42 Pi_+ - 18 Pi_-) R_n`: exact 4D Weyl invariance of the conformal scalar (`E = -R/6`) under `g = exp(2 d (r-1)^3/6) g_{B^4}` for both Dirichlet and conformal Robin BCs, paired with an independent 1D Airy spectral heat-trace difference (`D = -d_x^2 + x` on `[0, inf)`, `t = 0.20`, 159 zeros) verifying `c_N - c_D = 360` and parity `c_N - 60 = -(c_D - 60) = 180`.
  - Pinned exact `sc_robin_counter` polynomial `4 alpha^3 lam_real / 15 - 4 alpha lam_real / 15 - 8 alpha / 135 - 2 alpha / (45 eps^2)` and exact key set of `replica_responses_independent`.
  - Pinned all 5 deficit (`alpha = 0.75`: `lam0_brane, lam0_off, tr_brane, tr_off, diff_tr, diff_times_log`) and all 4 excess (`alpha = 1.25`: `lam0_brane, lam0_off, delta2_lam0_off`) stretched-grid numerical rows.

## Honest Classification of 336 Remaining Survivors

Tolerance masking, algorithmic/grid parameter shifts, returned-symbol metadata changes, input-specific coincidences, and test-sample self-consistency do **not** constitute function-wide mathematical equivalence. The 336 remaining survivors are therefore partitioned strictly into **229 function-wide strictly equivalent** mutants (identical returned values and metadata across all valid inputs) and **107 non-equivalent** mutants:

### A. Strictly Equivalent Survivors (229)

| Count | Equivalence Class | Mathematical / Semantic Reason |
| ---: | --- | --- |
| 86 | Higher-order truncated or `(1 - alpha d_alpha)`-annihilated terms | Terms dropped identically by `trunc0` (`O(eps)`/`O(eps^2)`), `O(r^2)`/`O(r^4)` series truncations, `Rs(0) = 1`, `O(eps^2)` slopes dropped by `lim_{eps->0} expr/eps`, `alpha`-linear constants annihilated by `(1 - alpha d_alpha)|_1`, `R_s` cancellation in `g_{33}`, or constant `r^0` terms ignored by `r^2/r^4/r^6` polynomial coefficient extraction. |
| 45 | Zero-initialized array/matrix padding, empty loop tail & slice clamping | Allocating extra unused zero-filled slots (`* 4 -> * 5`, `zeros(4, 4) -> zeros(5, 5)`), upper bound `range(4) -> range(5)` on triangular `for n in range(m+1, 4)` (empty inner loop at `m = 4`), `slice(8, 10) -> slice(8, 11)` on a 10-element list, and unindexed `xs[n_steps + 1]`. |
| 25 | Exact sign, gauge, scaling, and algebraic symmetries | Tridiagonal similarity transform / lower-triangle `eigvalsh` invariance on `H = diag + off`, quadratic `Omega_{mn}^2` / `chip_v^2` / `(log(L/rho))'^2` / `e_i^T Op e_i` sign flips, `W^+ -> -W^+` / `sqrt(2) -> sqrt(3)` basis rescaling over free Weyl parameters, symmetric 2D `R_parallel`/`wrong_contraction` sum, and exact `S^2` `m = 0, l = 2` `Gamma^0_{11}` sign-flip cancellation. |
| 23 | Redundant zero-skip guard branches | `if x != 0` / `and` -> `if x != 1` / `or` optimization guards where multiplying by `0` still adds `0` identically. |
| 19 | Internal-only SymPy symbol/function assumption flags | `real=True`/`positive=True -> False` on strictly local symbols/functions that never appear in any returned value and whose internal polynomial/rational identities hold identically over `C`. |
| 14 | Identically zero expressions & constant arithmetic coincidences | Multiplying/dividing identically `0` (`R_4 = 0`, `tr(h_chC) = 0`, `f'' - f'' = 0`), dead boundary value `np.where(rv == 0.0, 0.0 -> 1.0, ...)` at unindexed `w_e[0]`, and exact fixed-literal identities `0^2 = 0*2 = 0^3`, `2^2 = 2*2` (including internal `s_val in {0, 2}`). |
| 9 | Exact 4D trace identity | `tr(mat) = 0` identically in 4D for every symmetric tensor `h`, so `mat - (1/2) tr(mat) I_4` is invariant under changing the coefficient of `tr(mat)`. |
| 8 | Boundary/zero-case logical & running-max invariances | Strict `>` vs. `>=` on running-maximum updates, `eta > 0 -> >= 0` (`eta in {1, -2}`), `gamma == 0 -> 1` (since `zeta_H(-1, 1) = zeta(-1)` and `gamma(1-gamma) = 0`), and `s > 0 -> >= 0` (adds `0` at `s = 0`). |

### B. Non-Equivalent Survivors (107)

| Count | Non-Equivalent Class | Why It Survived Under Current Tests |
| ---: | --- | --- |
| 28 | Small-`r` Taylor fallback (`r < 1e-4`) in `warped_tube_and_bdy.py` | Mutating fallback Taylor terms (`r^2/6`, `11 r^2/20`, `11 r^3/60`, `11 r^4/240`) shifts projected radial eigenvalues by `<= 5.5e-9`, below the `1e-4` finite-volume test tolerance. |
| 26 | Sample-point tuples & self-consistency inputs in `sharp_cone_friedrichs_and_krein_mpmath` | Changing sample `(alpha, s, nu, R)` tuples or `sa`/`gamma` shifts the evaluated check points while both closed-form and Hurwitz/Mellin sides still agree to `< 1e-28`. |
| 21 | Working-precision, quadrature-breakpoint, stretched-grid & Newton parameters | Increasing `mp.mp.dps`/`iv.dps`, altering `mp.quad` breakpoints (`10 -> 11`, `5 -> 6`, `20 -> 21`), changing stretched-grid parameters (`n_cells: 1200 -> 1201`, `gam` constants `20.0 -> 30.0` / `2.0 -> 3.0`, shifting discrete eigenvalues by `~1e-7`–`1e-5` inside `1e-4` tolerance), Newton initial guess/iterations/slope (`xv`, `15 -> 16`, `dfx`, `1e-30`), small-`r` switch (`< 1e-4`), or heat-trace tail cutoff (`evals < 100/t_val`). |
| 15 | Returned SymPy symbol assumption metadata | `real=True`/`positive=True -> False` on symbols returned in output dicts/expressions/matrices (`K_delta`, `r`, `r_pos` in `collar_susy_and_negmodes.py`; `r`, `R_0`/`n`, `C`/`J`, `lam`, `b` in `collar_heat_kernel_and_weyl.py`; `th0`, `r`/`eps`/`alpha`, `lam_real`, `E_0`, `r`, `K_exc`/`eta`, `theta` in `warped_tube_and_bdy.py`), which alters returned `.assumptions0` metadata while algebraic residuals remain identical. |
| 12 | Zero-hit defensive guards, internal error counters & vacuous internal filter | Unhit defensive/error branches (`max_sym_err += 1`, `max_bianchi_err += 1`, `max_ric_err += 1`, `if not float(q_up) < 0.0`, `if not mu_lower > 0.0`) and `V_warp[i, j] != 0 -> == 0` (where zero entries also satisfy `.is_number`). |
| 3 | Tested-input & grid-specific coincidences | `-2 * (1 - a) -> -2 / (1 - a)` in `sign_changing_curvature_witness` (identical at tested `a = 2.0`, differs at `a = 1.2`), `range(1, 100) -> range(1, 101)` (identical when min occurs at `k = 1`), and `rv == 0.0 -> rv == 1.0` in `_solve_projected_chc_stretched` (unhit on tested stretched grids). |
| 2 | Default end-bound parameters (`h = 1/1024 -> 1/1025`, `cutoff = 128 -> 129`) in `collar_susy_and_negmodes.py` | Slightly shrink `q_ends`/`d_ends` (`~1.3e-9` shift on `d_upper`, masked by the `1e-6` relative tolerance on default `cutoff = 128` certificates; `_analytic_end_bounds` itself is directly checked to `1e-12` at macroscopic `h = 1/4, cutoff = 4`). |
