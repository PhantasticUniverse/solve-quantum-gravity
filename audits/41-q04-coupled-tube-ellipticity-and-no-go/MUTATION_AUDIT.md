# Blind Single-Edit Mutation Audit — Audit 41 (`41-q04-coupled-tube-ellipticity-and-no-go`)

- **Date:** `2026-12-28T02:30Z`
- **Method:** Exhaustive automated blind single-edit AST mutation sweep executed in an isolated throwaway copy after verifying a clean baseline pass (`9/9` tests passing, `0` warnings under `PYTHONDONTWRITEBYTECODE=1 pytest -p no:cacheprovider -v -W error`, runtime `14.15s`). Mutations cover arithmetic binary/augmented operators (`+`/`-`, `*`/`/`, `**`), comparison operators (`<`/`<=`/`>`/`>=`/`==`/`!=`), unary signs/negations (`-`, `+`, `not`), boolean logic (`and`/`or`, `True`/`False`), and integer/float numeric constants (excluding docstrings, comments, type annotations, dict keys, subscript indices, and structural list/tuple repetitions) across both implementation modules (`tube_ellipticity_and_natural_bcs.py`, `mots_euler_g3_all_ell_and_g5_trace.py`). Round 2 re-ran all `478` Round 1 survivors against the hardened test suite (`--workers 8 --timeout 30`) and re-ran every Round 1 timeout (`38` mutants) at `--workers 4 --timeout 120` on the identical implementation AST (`3,578` mutants).

## Summary

| Round | Mutants Tested | Assertion-Killed | Non-Timeout Exc-Killed | Genuine >120s Hangs | Total Killed | Remaining Survivors (Strictly Equivalent / Non-Equivalent) |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Round 1 (30s timeout) | 3,578 | 2,449 | 613 | 38 *(30s TO)* | 3,100 (86.6%) | 478 |
| Round 2 (hardened invariants + 120s timeout retest) | **3,578** | **2,458** | **613** | **33** | **3,104 (86.8%)** | **474** (377 strictly equivalent / 97 non-equivalent) |

*Effective non-equivalent kill rate:* `3,104 / (3,578 - 377) = 3,104 / 3,201 = 97.0%`.

### Per-Module Breakdown (Final Round 2)

| Module | Total | Assertion-Killed | Non-Timeout Exc-Killed | Genuine >120s Hangs | Total Killed | Strictly Equivalent | Non-Equivalent |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `tube_ellipticity_and_natural_bcs.py` | 1,756 | 1,003 | 471 | 14 | **1,488 (84.7%)** | 241 | 27 |
| `mots_euler_g3_all_ell_and_g5_trace.py` | 1,822 | 1,455 | 142 | 19 | **1,616 (88.7%)** | 136 | 70 |
| **Total** | **3,578** | **2,458** | **613** | **33** | **3,104 (86.8%)** | **377** | **97** |

*Note on 120s timeout retests:* Re-running all `38` Round 1 timeouts (`15` in `tube_ellipticity_and_natural_bcs.py`, `23` in `mots_euler_g3_all_ell_and_g5_trace.py`) at `--workers 4 --timeout 120` resolved `5` to `AssertionError` (`1` Module 1, `4` Module 2) and confirmed `33` genuine `>120s` SymPy symbolic hangs (`14` Module 1, `19` Module 2), with `0` surviving timeouts.

## Round 1 → Round 2 Hardening

- **`test_tube_ellipticity_and_natural_bcs.py` (`1,488 / 1,756 = 84.7%` total; `1,488 / 1,515 = 98.2%` non-equivalent):**
  - Pinned exact signs and values of all six 35-dps bulk eigenvalue benchmark pairs (`beta_0`, `beta_quarter`, `beta_neg_quarter`, `beta_half`, `beta_one`, `alpha2_beta_quarter`), killing `4` additional Round 1 survivors (`#1252`, `#1253`, `#1426`, `#1431`), alongside full two-parameter $Q_{\alpha,\beta}(X,\mu)$, `(2, 1/4)` positive control `{1/4: 1, 1/2: 4, 1: 5}`, and degree-2 Jordan-chain boundary tests at `(2, 1/4)`.
- **`test_mots_euler_g3_all_ell_and_g5_trace.py` (`1,616 / 1,822 = 88.7%` total; `1,616 / 1,686 = 95.8%` non-equivalent):**
  - Pinned all four raised components of the perturbed outgoing null vector $\ell^a$ (`l1_up[0..3]`), both Euler–Lagrange variations `el_xiV`/`el_xiU` of $+A^{(2)}$, exact $\Theta_{(\ell)}^{(1)}[h,\xi]$ with $-\frac{V_0}{2 b^2} h_{VV}$, exact $V_0 = 0 / h_{VV} = 0$ equivalence vs. $V_0 > 0$ de Donder inequivalence, direct 4D covariant Gate G5 Ward survival on $L v_F$, exact genus-$g$ Riemann–Roch benchmarks ($g = 0, 1, 2$), and sign-consistent 1D Gaussian replica identity for both $\pm c_q$.

## Honest Classification of 474 Remaining Survivors

Every surviving `BoolConst` assumption mutation (`15` total) was checked programmatically against all SymPy `Basic` and `MatrixBase` objects returned by every public function (`1` trig-free identity + `1` internal-only in Section A; `13` returned-symbol metadata changes in Section B). All `474` remaining survivors partition cleanly with zero overlap and zero omission into **377 strictly equivalent** and **97 non-equivalent** mutants:

### A. Strictly Equivalent Survivors (377)

| Count | Equivalence Class | Mathematical / Semantic Reason |
| ---: | --- | --- |
| 234 | Exact algebraic, basis-shear, scaling, parity & determinant row-combination symmetries | `s -> -s` parity in `p_vec`/`p_sc` ($s^2$-only dependence); unimodular intra-block basis shears in `p_so2` (`det = 1`); exact trace-term cancellation in `build_sc_pencil_mp`; determinant-preserving row combinations in `B_sc`/`B_vec`; identically zero $O(r^2)$ bulk coefficient `ex.coeff(r, 2) == 0` and vanishing $r^2 \to r^3$ boundary values/first derivatives at $r = 0$ in `(2, 1/4)` Jordan evaluation; exact 2D Weyl linearity `sqa == sqb == 0` of $\sqrt{q}$ on Ch.A/Ch.B; exact `l_gf == 0` on transverse-traceless Ch.C; affine-in-$n$ evaluation points in `gate_g6_and_g7`; exact multiplication/division by $\pm 1$ (`g0_inv[0,1] == -1`, `f_kr(0,0) == 1`, `dK4_da_emb_per_normal == 1`) and `diff(G0^U_{AA}, V)|_{U=0} == 0` in `gate_g1`; exact `cot*Y'` cancellation in `div_s2_r`/`div_s2_1` in `gate_g5`; and `g0` constant diagonal entries annihilated by `diff(g0, coords)`. |
| 57 | Higher-order truncated series & subleading terms | Higher-order terms dropped identically by `series(..., 0, k)` in `gate_g1_kruskal_mots_vs_extremal`, `gate_g3_all_ell_warped_ghost_frobenius_symbolic`, and `gate_g5_sharp_cone_chd_trace_and_ward_survival`, plus `v_S`/`v_-` back-reaction terms dropped by truncation in `res_p`/`res_m2`. |
| 47 | Identically zero/invariant guards & symmetries | Redundant `if x != 0` optimization guards, `s_grr[2] * div_n[0] == 0` on flat background (`div_n[0] == 0`), `V_s = 0` terms in `a_e_two`, `use_trig=False -> True` on trig-free Ch.C, and `slice(6, 10 -> 11)` Python slice end clamp on a 10-row matrix. |
| 38 | Zero-initialized matrix/array padding | Overwritten scratch-array allocations (`range(4 -> 5)` in `ch`, `ch1`, `ch2`, `dh`, `dv`, `lap`, `h`, `res_h`, `mat`, and `sp.eye(4 -> 5)`). |
| 1 | Internal-only SymPy symbol assumption flag | `h_var = symbols("h", real=True -> False)` in `gate_g6_and_g7_no_go_theorems` (strictly local Gaussian integration variable absent from every returned object). |

### B. Non-Equivalent Survivors (97)

| Count | Non-Equivalent Class | Why It Survived Under Current Tests |
| ---: | --- | --- |
| 27 | Working-precision, Newton solver, sampling & `zip`-truncated list-length parameters | `mp.mp.dps: 35 -> 36`, Newton initial guess/damping/iteration cap/stop threshold in `_exact_schwarzschild_geom_mp`, pivot boundary comparisons (`>=`/`<=`) in `_mp_nullspace_vectors`, sample ray points `mu_rays` and `mp.nstr` format width, negative-control perturbation sign `+0.1 -> -0.1` in `verify_35dps_g3_coupled_ode_residuals`, and `5` trailing-`1` list-length increments (`[mp.mpc(1)] * k -> k+1`) silently truncated by `zip(eigs_sorted, exp_sorted)` in `verify_35dps_lopatinskii_and_bulk_eigenvalues`. |
| 25 | Tolerance-masked $O(r^4)$ subleading ODE & divergence couplings | Subleading `w2*vm`, `dvm`, `vs`, and `l_val/rs^2` terms in `verify_35dps_g3_coupled_ode_residuals` contribute at $O(10^{-10})$ relative to the $O(r^{\tilde\nu+2})$ leading residual at $r = 10^{-5}$ (inside the `1e-5` relative tolerance) or at $O(10^{-20})$ in `two_div_norm` (below float64 representation). |
| 18 | Unobserved intermediate components in G1 pullback & G5 `h_{r\tau}` | `17` mutations on off-diagonal `h23`/`h23_U`/`h23_V`, `- q_pb[0,1]^2`, and pure-metric `hUU/hUV/hVV` zeros in `gate_g1_kruskal_mots_vs_extremal` (which drop out of `a1_dens`, `el_xiV`, `el_xiU`, and pure-embedding `a2_xi`), plus `1` mutation (`* -> /` on `ginv[1,1]` in `ch[1][0][1]`) affecting only the unobserved `h_{r\tau}` component of `h_lv` in `gate_g5_sharp_cone_chd_trace_and_ward_survival`. |
| 13 | Returned SymPy symbol assumption metadata | `real=True`/`positive=True`/`integer=True`/`nonnegative=True -> False` on returned symbols (`b, V0, J_s, PU_s, PV_s, hVV_s, V_s, eta_b, P0, P1` in `gate_g1`; `r, alpha_gf` in `lopatinskii_jordan`; `r, alpha, k_int` in `flat_cone`; `g, N_QD, s, c_J` in `gate_g6_and_g7`), altering `.assumptions0` metadata while all algebraic identities remain identical. |
| 7 | Leading-order $R_s(0) = 1$ masking in Gate G5 | `Rs_fn**2 -> Rs_fn*2` (same derivative $2 R_s'$ at $R_s(0) = 1$) and `Rs_fn**2 -> Rs_fn**3` / `f_fn * Rs_fn**2 -> f_fn / Rs_fn**2` in `gate_g5_sharp_cone_chd_trace_and_ward_survival`, masked because the witness evaluates leading order at $r \to 0$ where $R_s(0) = 1$. |
| 4 | Off-block slice start increments masked by zero blocks | `slice(0->1, 2)`, `slice(2->3, 4)`, `slice(4->5, 6)`, `slice(6->7, 10)` in `block_slices` in `full_10comp_symbol_and_bulk_ellipticity`, masked because the unmutated matrix is genuinely block-diagonal. |
| 3 | Conjunction on identically zero background $K^{(\ell)}_{22}, K^{(\ell)}_{33}$ | `and -> or` and `2 -> 3` in `bg_k_l_zero` in `gate_g1_kruskal_mots_vs_extremal`, masked because both background horizon extrinsic-curvature components vanish identically. |
