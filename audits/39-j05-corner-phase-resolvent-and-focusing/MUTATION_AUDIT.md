# Deterministic Single-Edit AST Mutation Audit — Audit 39 (`39-j05-corner-phase-resolvent-and-focusing`)

- **Date:** `2026-12-23T05:44Z`
- **Scope:** Single-edit AST mutation sweep over frozen `focusing_intervals.py` and `phase_regulators_and_rim.py` against `test_focusing_intervals.py` and `test_phase_regulators_and_rim.py`.
- **Method:** Fully deterministic pre-order AST traversal sorted by `(line, col, path, kind, desc)` with zero randomness, executed strictly in isolated throwaway copies under `/tmp` with `PYTHONDONTWRITEBYTECODE=1`, `-W error`, and single-threaded BLAS (`OPENBLAS_NUM_THREADS=1`, `OMP_NUM_THREADS=1`, `VECLIB_MAXIMUM_THREADS=1`, `MKL_NUM_THREADS=1`, `NUMEXPR_NUM_THREADS=1`). Baseline passed `8/8` (`0` warnings) before mutating; every mutant passed `ast.parse` (`0/3,569` parse errors).
- **Timeouts, pytest confirmation & additive test-hardening pass:** The initial sweep used a `30s` per-mutant timeout (`33` timeouts), retesting every timeout uncontended at `120s` (`21` resolved, `12` remained genuine `>120s` SymPy hangs — zero false timeout kills; note that timeout counts are runtime-dependent across execution environments). Following strictly additive assertions appended to the end of `test_interval_certified_blocks_cross_check_gl_and_equality_regime` and `test_regulator_negative_controls_non_fibrewise_extension_and_cdf_plateau` (zero helper edits; zero existing assertions altered), all `396` prior survivors were retested directly under `pytest -W error -q --tb=short --no-header -x` (`120s` timeout), killing `8` additional mutants (`8` assertion-killed, `0` exception-killed) and leaving `388` confirmed survivors (`0` reclassified).
- **Epistemic discipline (no speculative equivalence partition):** Earlier drafts attempted a subjective semantic-equivalence partition and hand-written per-mutant rationales. That partition is **withdrawn**. Because universal program equivalence across arbitrary untested inputs is undecidable and fixture parity cannot certify general equivalence, this audit reports **only machine-verified empirical outcomes**: (1) exact deterministic kill/hang/survival counts, (2) exact programmatic per-function spans and `ast.unparse` edits, and (3) observed canonical-hash parity (`bit-same` / `meta-diff` / `val-diff`) produced by the verbatim embedded `probe_parity.py` script strictly on the registered test fixtures. **All remaining survivors are conservatively treated as uneliminated (potentially non-equivalent) mutants.**

## Empirical Summary

| Module | Total Mutants | Assertion-Killed | Exception-Killed | Genuine `>120s` Hangs | Total Killed | Raw Kill Rate | Survivors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `focusing_intervals.py` | 1551 | 1254 | 94 | 1 | 1349 | 87.0% | 202 |
| `phase_regulators_and_rim.py` | 2018 | 1607 | 214 | 11 | 1832 | 90.8% | 186 |
| **Total** | **3569** | **2861** | **308** | **12** | **3181** | **89.1%** | **388** |

### Observed Fixture Parity of Surviving Mutants (Machine-Probed via Embedded `probe_parity.py`; Not Universal Equivalence)

Every surviving mutant was probed in an isolated subprocess by the verbatim `probe_parity.py` script embedded below, exercising all registered helper invocations from both test suites and comparing lossless canonical SHA-256 hashes (exact `mpmath` `_mpf_`/`_mpi_` binary tuples, IEEE-754 `float.hex()`, NumPy raw bytes, and SymPy `srepr` with and without `.assumptions0` metadata; `0` probe errors). **Caution:** `bit-same` means only that serialized outputs matched on the exercised fixture inputs; it does **not** certify equivalence on untested inputs (for example, overridden default parameters, precision headroom, or unexercised branches).

| Observed Fixture Parity | Definition (Strictly on Exercised Test Fixtures) | `focusing_intervals.py` | `phase_regulators_and_rim.py` | Total |
| --- | --- | ---: | ---: | ---: |
| `bit-same` | Identical lossless canonical hash on exercised fixtures (NOT a proof of universal equivalence) | 103 | 107 | **210** |
| `meta-diff` | Identical algebraic/numerical values; differing returned SymPy `.assumptions0` metadata | 9 | 7 | **16** |
| `val-diff` | Observably different numerical/string outputs still passing registered assertions | 90 | 72 | **162** |
| **Sum** | **All uneliminated survivors (conservatively treated as potentially non-equivalent)** | **202** | **186** | **388** |

### Newly Killed Mutants from Appended Invariant Checks (`8`)

Appending low-precision outward-containment checks (`_iv_lo_exact`/`_iv_hi_exact` on `1/5` at `dps = 15`), pure `p(x) = x^2` (`R = 2, 4`) and `p(x) = x^3` (`R = 2`) Taylor-exponential containment checks, and compressed-unitary contractivity (`||P U_t P||_2 <= 1` plus pinned `t = 2` norm) killed the following former survivors without modifying any helper code:

| ID | Function | Location | Kind | Exact AST Edit | Outcome |
| --- | --- | --- | --- | --- | --- |
| `F0004` | `_iv_lo_exact` | `focusing_intervals.py:85:11` | `BinOp` | `max(mp.mp.prec, mp.iv.prec, x_iv._mpi_[0][3], x_iv._mpi_[1][3]) + 16` ==> `max(mp.mp.prec, mp.iv.prec, x_iv._mpi_[0][3], x_iv._mpi_[1][3]) - 16` | `ASSERT` |
| `F0556` | `taylor_exp_integral_real_iv` | `focusing_intervals.py:325:20` | `NumConst` | `0` ==> `1` | `ASSERT` |
| `F0558` | `taylor_exp_integral_real_iv` | `focusing_intervals.py:326:20` | `NumConst` | `0` ==> `1` | `ASSERT` |
| `F0599` | `taylor_exp_integral_real_iv` | `focusing_intervals.py:342:34` | `BinOp` | `R ** 2` ==> `R * 2` | `ASSERT` |
| `F0611` | `taylor_exp_integral_complex_iv` | `focusing_intervals.py:357:20` | `NumConst` | `0` ==> `1` | `ASSERT` |
| `F0613` | `taylor_exp_integral_complex_iv` | `focusing_intervals.py:358:20` | `NumConst` | `0` ==> `1` | `ASSERT` |
| `F0654` | `taylor_exp_integral_complex_iv` | `focusing_intervals.py:374:34` | `BinOp` | `R ** 2` ==> `R * 2` | `ASSERT` |
| `P2003` | `cdf_phase_plateau_and_bessel` | `phase_regulators_and_rim.py:1446:49` | `NumConst` | `2` ==> `1` | `ASSERT` |

### Non-Exhaustive Spot-Audit of Known Uneliminated Mutants (`21` Examples)

Because all surviving mutants are conservatively treated as uneliminated, the table below transparently highlights documented surviving faults and non-trivial fixture-masked mutations (non-exhaustive; every single survivor appears in the complete inventory below):

| ID | Function | Location | Exact AST Edit | Observed Fixture Parity |
| --- | --- | --- | --- | --- |
| `F0299` | `analytic_focusing_family_symbolic` | `focusing_intervals.py:220:68` | `th_sym * A1_s` ==> `th_sym / A1_s` | bit-same |
| `F0985` | `analytic_excess_bounds` | `focusing_intervals.py:556:15` | `55` ==> `54` | val-diff |
| `F0986` | `analytic_excess_bounds` | `focusing_intervals.py:556:15` | `55` ==> `56` | val-diff |
| `F1526` | `perturbation_stability_witnesses` | `focusing_intervals.py:905:40` | `eigs_comp <= cap_above_1` ==> `eigs_comp > cap_above_1` | bit-same |
| `F1535` | `perturbation_stability_witnesses` | `focusing_intervals.py:911:16` | `T_mat + V_bdd` ==> `T_mat - V_bdd` | bit-same |
| `F1550` | `perturbation_stability_witnesses` | `focusing_intervals.py:919:30` | `eigs_bdd <= cap_bdd` ==> `eigs_bdd > cap_bdd` | bit-same |
| `P0078` | `fixed_area_rim_defect_and_moyal_symbolic` | `phase_regulators_and_rim.py:137:38` | `0` ==> `1` | bit-same |
| `P0079` | `fixed_area_rim_defect_and_moyal_symbolic` | `phase_regulators_and_rim.py:137:53` | `0` ==> `1` | bit-same |
| `P0192` | `fixed_area_rim_defect_and_moyal_symbolic` | `phase_regulators_and_rim.py:188:41` | `-1` ==> `+1` | bit-same |
| `P1051` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:864:49` | `0.0` ==> `1.0` | bit-same |
| `P1515` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1135:43` | `0.0` ==> `1.0` | val-diff |
| `P1522` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1137:56` | `0.0` ==> `1.0` | val-diff |
| `P1531` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1141:46` | `1.0 / L_z` ==> `1.0 * L_z` | bit-same |
| `P1533` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1141:46` | `1.0` ==> `2.0` | bit-same |
| `P1550` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1147:48` | `0.0` ==> `1.0` | val-diff |
| `P1885` | `cdf_phase_plateau_and_bessel` | `phase_regulators_and_rim.py:1364:14` | `1.0 + 0.5 * xs ** 2` ==> `1.0 - 0.5 * xs ** 2` | val-diff |
| `P1891` | `cdf_phase_plateau_and_bessel` | `phase_regulators_and_rim.py:1364:27` | `xs ** 2` ==> `xs * 2` | val-diff |
| `P1893` | `cdf_phase_plateau_and_bessel` | `phase_regulators_and_rim.py:1364:31` | `2` ==> `3` | val-diff |
| `P1903` | `cdf_phase_plateau_and_bessel` | `phase_regulators_and_rim.py:1368:67` | `1` ==> `2` | bit-same |
| `P1904` | `cdf_phase_plateau_and_bessel` | `phase_regulators_and_rim.py:1368:70` | `2` ==> `1` | bit-same |
| `P1940` | `cdf_phase_plateau_and_bessel` | `phase_regulators_and_rim.py:1401:57` | `np.cos(0.3 * p) * u_vec + np.sin(0.3 * p) * v_vec` ==> `np.cos(0.3 * p) * u_vec - np.sin(0.3 * p) * v_vec` | bit-same |

## Programmatic Per-Function Mutation Breakdown

Computed programmatically from each top-level `ast.FunctionDef` exact `[lineno, end_lineno]` span (verified to sum identically to `1,551` and `2,018`; `_block_matrix_gl` is reported on its own row). The non-fibrewise extension uses `J = 2 phi phi^dag - I` (zero unescaped vertical bars in Markdown cells).

| Module | Function (`span`) | Killed / Total | Survivors | `bit-same` | `meta-diff` | `val-diff` |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `focusing_intervals.py` | `_to_exact_iv` (`L61–L73`) | `2/2` (100.0%) | `0` | `0` | `0` | `0` |
| `focusing_intervals.py` | `_to_python_float` (`L76–L80`) | `1/1` (100.0%) | `0` | `0` | `0` | `0` |
| `focusing_intervals.py` | `_iv_lo_exact` (`L83–L87`) | `1/3` (33.3%) | `2` | `2` | `0` | `0` |
| `focusing_intervals.py` | `_iv_hi_exact` (`L90–L94`) | `1/3` (33.3%) | `2` | `2` | `0` | `0` |
| `focusing_intervals.py` | `analytic_focusing_family_symbolic` (`L97–L295`) | `490/512` (95.7%) | `22` | `13` | `9` | `0` |
| `focusing_intervals.py` | `_cauchy_tail_interval` (`L298–L313`) | `28/30` (93.3%) | `2` | `2` | `0` | `0` |
| `focusing_intervals.py` | `taylor_exp_integral_real_iv` (`L316–L346`) | `47/55` (85.5%) | `8` | `8` | `0` | `0` |
| `focusing_intervals.py` | `taylor_exp_integral_complex_iv` (`L349–L378`) | `47/55` (85.5%) | `8` | `8` | `0` | `0` |
| `focusing_intervals.py` | `block_eigenvalues_iv` (`L381–L490`) | `194/207` (93.7%) | `13` | `10` | `0` | `3` |
| `focusing_intervals.py` | `_smooth_np` (`L493–L495`) | `11/11` (100.0%) | `0` | `0` | `0` | `0` |
| `focusing_intervals.py` | `block_eigenvalues_gl` (`L498–L547`) | `98/101` (97.0%) | `3` | `3` | `0` | `0` |
| `focusing_intervals.py` | `analytic_excess_bounds` (`L550–L581`) | `37/46` (80.4%) | `9` | `7` | `0` | `2` |
| `focusing_intervals.py` | `analytic_lam_min_bounds` (`L584–L613`) | `43/52` (82.7%) | `9` | `9` | `0` | `0` |
| `focusing_intervals.py` | `cross_check_iv_vs_gl` (`L616–L678`) | `28/75` (37.3%) | `47` | `9` | `0` | `38` |
| `focusing_intervals.py` | `certify_rank_65_vs_infinity` (`L681–L783`) | `127/185` (68.6%) | `58` | `17` | `0` | `41` |
| `focusing_intervals.py` | `_block_matrix_gl` (`L786–L808`) | `79/81` (97.5%) | `2` | `0` | `0` | `2` |
| `focusing_intervals.py` | `perturbation_stability_witnesses` (`L811–L950`) | `115/132` (87.1%) | `17` | `13` | `0` | `4` |
| `phase_regulators_and_rim.py` | `moyal_star_product` (`L23–L84`) | `46/51` (90.2%) | `5` | `5` | `0` | `0` |
| `phase_regulators_and_rim.py` | `fixed_area_rim_defect_and_moyal_symbolic` (`L87–L281`) | `220/232` (94.8%) | `12` | `8` | `4` | `0` |
| `phase_regulators_and_rim.py` | `sister_mode_xi_k_analysis` (`L284–L555`) | `325/348` (93.4%) | `23` | `20` | `1` | `2` |
| `phase_regulators_and_rim.py` | `replica_compression_and_cycle_bound` (`L562–L768`) | `274/284` (96.5%) | `10` | `9` | `0` | `1` |
| `phase_regulators_and_rim.py` | `shift_fourier_zero_padded` (`L775–L792`) | `7/10` (70.0%) | `3` | `3` | `0` | `0` |
| `phase_regulators_and_rim.py` | `resolvent_tail_circle_regulator` (`L795–L988`) | `259/306` (84.6%) | `47` | `16` | `1` | `30` |
| `phase_regulators_and_rim.py` | `gaussian_probe_lattice_uniform_bound` (`L991–L1045`) | `102/103` (99.0%) | `1` | `0` | `1` | `0` |
| `phase_regulators_and_rim.py` | `regulator_negative_controls` (`L1052–L1167`) | `191/232` (82.3%) | `41` | `24` | `0` | `17` |
| `phase_regulators_and_rim.py` | `non_fibrewise_extension_counterexample` (`L1170–L1274`) | `111/122` (91.0%) | `11` | `8` | `0` | `3` |
| `phase_regulators_and_rim.py` | `cdf_phase_plateau_and_bessel` (`L1277–L1482`) | `297/330` (90.0%) | `33` | `14` | `0` | `19` |

## Genuine `>120s` SymPy Hangs (`12`)

All `12` mutants below exceeded both the `30s` initial timeout and the uncontended `120s` retest timeout due to symbolic integration/series explosion in SymPy:

| ID | Function | Location | Kind | Exact AST Edit |
| --- | --- | --- | --- | --- |
| `F0321` | `analytic_focusing_family_symbolic` | `focusing_intervals.py:223:60` | `NumConst` | `0` ==> `1` |
| `P0083` | `fixed_area_rim_defect_and_moyal_symbolic` | `phase_regulators_and_rim.py:140:18` | `BinOp` | `v * zp` ==> `v / zp` |
| `P0319` | `sister_mode_xi_k_analysis` | `phase_regulators_and_rim.py:341:11` | `BinOp` | `sp.Rational(1, 2) * (eps_s * sp.diff(Q_cauchy, r_c) + P_cauchy / (rho_S ** 2 * eps_s) - 2 * Q_cauchy)` ==> `sp.Rational(1, 2) / (eps_s * sp.diff(Q_cauchy, r_c) + P_cauchy / (rho_S ** 2 * eps_s) - 2 * Q_cauchy)` |
| `P0326` | `sister_mode_xi_k_analysis` | `phase_regulators_and_rim.py:342:8` | `BinOp` | `eps_s * sp.diff(Q_cauchy, r_c)` ==> `eps_s / sp.diff(Q_cauchy, r_c)` |
| `P0340` | `sister_mode_xi_k_analysis` | `phase_regulators_and_rim.py:347:12` | `NumConst` | `1` ==> `0` |
| `P0363` | `sister_mode_xi_k_analysis` | `phase_regulators_and_rim.py:364:40` | `NumConst` | `1` ==> `2` |
| `P0364` | `sister_mode_xi_k_analysis` | `phase_regulators_and_rim.py:364:54` | `NumConst` | `0` ==> `1` |
| `P0370` | `sister_mode_xi_k_analysis` | `phase_regulators_and_rim.py:367:41` | `BinOp` | `vt_c * dz_in_dv.subs(v_c, vt_c) ** 2` ==> `vt_c / dz_in_dv.subs(v_c, vt_c) ** 2` |
| `P0414` | `sister_mode_xi_k_analysis` | `phase_regulators_and_rim.py:389:69` | `NumConst` | `0` ==> `1` |
| `P0430` | `sister_mode_xi_k_analysis` | `phase_regulators_and_rim.py:394:41` | `BinOp` | `rho0 * sqrt_J_series` ==> `rho0 / sqrt_J_series` |
| `P0438` | `sister_mode_xi_k_analysis` | `phase_regulators_and_rim.py:398:23` | `BinOp` | `rho0 * (1 + c1_s * sp.cos(th)) * sqrt_J_series` ==> `rho0 * (1 + c1_s * sp.cos(th)) / sqrt_J_series` |
| `P0439` | `sister_mode_xi_k_analysis` | `phase_regulators_and_rim.py:398:23` | `BinOp` | `rho0 * (1 + c1_s * sp.cos(th))` ==> `rho0 / (1 + c1_s * sp.cos(th))` |

## Complete Deterministic Survivor Inventory (`388`)

Every column below is machine-extracted (`ast.unparse(orig) ==> ast.unparse(mut)` plus isolated subprocess lossless canonical-hash fixture parity from `probe_parity.py`). No speculative semantic equivalence or hand-written rationale is asserted.

| ID | Function | Location | Kind | Exact AST Edit | Observed Fixture Parity |
| --- | --- | --- | --- | --- | --- |
| `F0005` | `_iv_lo_exact` | `focusing_intervals.py:85:77` | `NumConst` | `16` ==> `15` | bit-same |
| `F0006` | `_iv_lo_exact` | `focusing_intervals.py:85:77` | `NumConst` | `16` ==> `17` | bit-same |
| `F0008` | `_iv_hi_exact` | `focusing_intervals.py:92:77` | `NumConst` | `16` ==> `15` | bit-same |
| `F0009` | `_iv_hi_exact` | `focusing_intervals.py:92:77` | `NumConst` | `16` ==> `17` | bit-same |
| `F0010` | `analytic_focusing_family_symbolic` | `focusing_intervals.py:99:28` | `BoolConst` | `True` ==> `False` | meta-diff |
| `F0011` | `analytic_focusing_family_symbolic` | `focusing_intervals.py:100:28` | `BoolConst` | `True` ==> `False` | meta-diff |
| `F0012` | `analytic_focusing_family_symbolic` | `focusing_intervals.py:101:32` | `BoolConst` | `True` ==> `False` | meta-diff |
| `F0013` | `analytic_focusing_family_symbolic` | `focusing_intervals.py:102:32` | `BoolConst` | `True` ==> `False` | meta-diff |
| `F0014` | `analytic_focusing_family_symbolic` | `focusing_intervals.py:103:36` | `BoolConst` | `True` ==> `False` | meta-diff |
| `F0015` | `analytic_focusing_family_symbolic` | `focusing_intervals.py:104:39` | `BoolConst` | `True` ==> `False` | meta-diff |
| `F0016` | `analytic_focusing_family_symbolic` | `focusing_intervals.py:105:41` | `BoolConst` | `True` ==> `False` | meta-diff |
| `F0019` | `analytic_focusing_family_symbolic` | `focusing_intervals.py:108:44` | `BoolConst` | `True` ==> `False` | bit-same |
| `F0020` | `analytic_focusing_family_symbolic` | `focusing_intervals.py:109:39` | `BoolConst` | `True` ==> `False` | meta-diff |
| `F0052` | `analytic_focusing_family_symbolic` | `focusing_intervals.py:119:28` | `BoolConst` | `True` ==> `False` | meta-diff |
| `F0293` | `analytic_focusing_family_symbolic` | `focusing_intervals.py:220:26` | `BinOp` | `A0_s - th_sym ** 2 * A2_s` ==> `A0_s + th_sym ** 2 * A2_s` | bit-same |
| `F0294` | `analytic_focusing_family_symbolic` | `focusing_intervals.py:220:33` | `BinOp` | `th_sym ** 2 * A2_s` ==> `th_sym ** 2 / A2_s` | bit-same |
| `F0297` | `analytic_focusing_family_symbolic` | `focusing_intervals.py:220:41` | `NumConst` | `2` ==> `3` | bit-same |
| `F0299` | `analytic_focusing_family_symbolic` | `focusing_intervals.py:220:68` | `BinOp` | `th_sym * A1_s` ==> `th_sym / A1_s` | bit-same |
| `F0305` | `analytic_focusing_family_symbolic` | `focusing_intervals.py:221:15` | `BinOp` | `M_small[0, 0] - M_small[1, 1]` ==> `M_small[0, 0] + M_small[1, 1]` | bit-same |
| `F0314` | `analytic_focusing_family_symbolic` | `focusing_intervals.py:222:76` | `BinOp` | `delta_s ** 2 + M_small[0, 1] ** 2` ==> `delta_s ** 2 - M_small[0, 1] ** 2` | bit-same |
| `F0320` | `analytic_focusing_family_symbolic` | `focusing_intervals.py:222:106` | `NumConst` | `2` ==> `3` | bit-same |
| `F0322` | `analytic_focusing_family_symbolic` | `focusing_intervals.py:223:63` | `NumConst` | `4` ==> `3` | bit-same |
| `F0513` | `analytic_focusing_family_symbolic` | `focusing_intervals.py:262:68` | `NumConst` | `0` ==> `1` | bit-same |
| `F0514` | `analytic_focusing_family_symbolic` | `focusing_intervals.py:262:88` | `NumConst` | `1` ==> `0` | bit-same |
| `F0520` | `analytic_focusing_family_symbolic` | `focusing_intervals.py:285:59` | `NumConst` | `30` ==> `29` | bit-same |
| `F0521` | `analytic_focusing_family_symbolic` | `focusing_intervals.py:285:59` | `NumConst` | `30` ==> `31` | bit-same |
| `F0522` | `_cauchy_tail_interval` | `focusing_intervals.py:298:57` | `NumConst` | `2` ==> `1` | bit-same |
| `F0523` | `_cauchy_tail_interval` | `focusing_intervals.py:298:57` | `NumConst` | `2` ==> `3` | bit-same |
| `F0552` | `taylor_exp_integral_real_iv` | `focusing_intervals.py:317:57` | `NumConst` | `2` ==> `1` | bit-same |
| `F0553` | `taylor_exp_integral_real_iv` | `focusing_intervals.py:317:57` | `NumConst` | `2` ==> `3` | bit-same |
| `F0554` | `taylor_exp_integral_real_iv` | `focusing_intervals.py:323:19` | `NumConst` | `0` ==> `1` | bit-same |
| `F0562` | `taylor_exp_integral_real_iv` | `focusing_intervals.py:329:11` | `BoolOp` | `k >= 2 and (not zero_p2)` ==> `k >= 2 or not zero_p2` | bit-same |
| `F0565` | `taylor_exp_integral_real_iv` | `focusing_intervals.py:329:16` | `NumConst` | `2` ==> `1` | bit-same |
| `F0573` | `taylor_exp_integral_real_iv` | `focusing_intervals.py:331:11` | `BoolOp` | `k >= 3 and (not zero_p3)` ==> `k >= 3 or not zero_p3` | bit-same |
| `F0576` | `taylor_exp_integral_real_iv` | `focusing_intervals.py:331:16` | `NumConst` | `3` ==> `2` | bit-same |
| `F0606` | `taylor_exp_integral_real_iv` | `focusing_intervals.py:346:11` | `BinOp` | `total + tail_iv` ==> `total - tail_iv` | bit-same |
| `F0607` | `taylor_exp_integral_complex_iv` | `focusing_intervals.py:350:57` | `NumConst` | `2` ==> `1` | bit-same |
| `F0608` | `taylor_exp_integral_complex_iv` | `focusing_intervals.py:350:57` | `NumConst` | `2` ==> `3` | bit-same |
| `F0609` | `taylor_exp_integral_complex_iv` | `focusing_intervals.py:355:19` | `NumConst` | `0` ==> `1` | bit-same |
| `F0617` | `taylor_exp_integral_complex_iv` | `focusing_intervals.py:361:11` | `BoolOp` | `k >= 2 and (not zero_p2)` ==> `k >= 2 or not zero_p2` | bit-same |
| `F0620` | `taylor_exp_integral_complex_iv` | `focusing_intervals.py:361:16` | `NumConst` | `2` ==> `1` | bit-same |
| `F0628` | `taylor_exp_integral_complex_iv` | `focusing_intervals.py:363:11` | `BoolOp` | `k >= 3 and (not zero_p3)` ==> `k >= 3 or not zero_p3` | bit-same |
| `F0631` | `taylor_exp_integral_complex_iv` | `focusing_intervals.py:363:16` | `NumConst` | `3` ==> `2` | bit-same |
| `F0661` | `taylor_exp_integral_complex_iv` | `focusing_intervals.py:378:11` | `BinOp` | `total + mp.iv.mpc(tail_iv, tail_iv)` ==> `total - mp.iv.mpc(tail_iv, tail_iv)` | bit-same |
| `F0666` | `block_eigenvalues_iv` | `focusing_intervals.py:387:15` | `NumConst` | `55` ==> `54` | bit-same |
| `F0667` | `block_eigenvalues_iv` | `focusing_intervals.py:387:15` | `NumConst` | `55` ==> `56` | bit-same |
| `F0668` | `block_eigenvalues_iv` | `focusing_intervals.py:388:14` | `NumConst` | `200` ==> `199` | bit-same |
| `F0669` | `block_eigenvalues_iv` | `focusing_intervals.py:388:14` | `NumConst` | `200` ==> `201` | bit-same |
| `F0670` | `block_eigenvalues_iv` | `focusing_intervals.py:389:16` | `NumConst` | `64` ==> `63` | bit-same |
| `F0671` | `block_eigenvalues_iv` | `focusing_intervals.py:389:16` | `NumConst` | `64` ==> `65` | bit-same |
| `F0675` | `block_eigenvalues_iv` | `focusing_intervals.py:399:15` | `NumConst` | `2` ==> `1` | bit-same |
| `F0677` | `block_eigenvalues_iv` | `focusing_intervals.py:405:16` | `BinOp` | `dps + 10` ==> `dps - 10` | bit-same |
| `F0678` | `block_eigenvalues_iv` | `focusing_intervals.py:405:22` | `NumConst` | `10` ==> `11` | bit-same |
| `F0679` | `block_eigenvalues_iv` | `focusing_intervals.py:405:22` | `NumConst` | `10` ==> `9` | bit-same |
| `F0731` | `block_eigenvalues_iv` | `focusing_intervals.py:423:69` | `NumConst` | `2` ==> `3` | val-diff |
| `F0758` | `block_eigenvalues_iv` | `focusing_intervals.py:435:14` | `NumConst` | `2` ==> `3` | val-diff |
| `F0804` | `block_eigenvalues_iv` | `focusing_intervals.py:450:14` | `NumConst` | `2` ==> `3` | val-diff |
| `F0880` | `block_eigenvalues_gl` | `focusing_intervals.py:502:17` | `NumConst` | `48` ==> `47` | bit-same |
| `F0881` | `block_eigenvalues_gl` | `focusing_intervals.py:502:17` | `NumConst` | `48` ==> `49` | bit-same |
| `F0889` | `block_eigenvalues_gl` | `focusing_intervals.py:515:12` | `NumConst` | `2.0` ==> `1.0` | bit-same |
| `F0981` | `analytic_excess_bounds` | `focusing_intervals.py:553:35` | `NumConst` | `4` ==> `3` | bit-same |
| `F0982` | `analytic_excess_bounds` | `focusing_intervals.py:553:35` | `NumConst` | `4` ==> `5` | bit-same |
| `F0983` | `analytic_excess_bounds` | `focusing_intervals.py:554:36` | `NumConst` | `1` ==> `0` | bit-same |
| `F0984` | `analytic_excess_bounds` | `focusing_intervals.py:554:36` | `NumConst` | `1` ==> `2` | bit-same |
| `F0985` | `analytic_excess_bounds` | `focusing_intervals.py:556:15` | `NumConst` | `55` ==> `54` | val-diff |
| `F0986` | `analytic_excess_bounds` | `focusing_intervals.py:556:15` | `NumConst` | `55` ==> `56` | val-diff |
| `F0987` | `analytic_excess_bounds` | `focusing_intervals.py:567:16` | `BinOp` | `dps + 10` ==> `dps - 10` | bit-same |
| `F0988` | `analytic_excess_bounds` | `focusing_intervals.py:567:22` | `NumConst` | `10` ==> `11` | bit-same |
| `F0989` | `analytic_excess_bounds` | `focusing_intervals.py:567:22` | `NumConst` | `10` ==> `9` | bit-same |
| `F1027` | `analytic_lam_min_bounds` | `focusing_intervals.py:587:35` | `NumConst` | `4` ==> `3` | bit-same |
| `F1028` | `analytic_lam_min_bounds` | `focusing_intervals.py:587:35` | `NumConst` | `4` ==> `5` | bit-same |
| `F1029` | `analytic_lam_min_bounds` | `focusing_intervals.py:588:36` | `NumConst` | `1` ==> `0` | bit-same |
| `F1030` | `analytic_lam_min_bounds` | `focusing_intervals.py:588:36` | `NumConst` | `1` ==> `2` | bit-same |
| `F1031` | `analytic_lam_min_bounds` | `focusing_intervals.py:590:15` | `NumConst` | `55` ==> `54` | bit-same |
| `F1032` | `analytic_lam_min_bounds` | `focusing_intervals.py:590:15` | `NumConst` | `55` ==> `56` | bit-same |
| `F1033` | `analytic_lam_min_bounds` | `focusing_intervals.py:599:16` | `BinOp` | `dps + 10` ==> `dps - 10` | bit-same |
| `F1034` | `analytic_lam_min_bounds` | `focusing_intervals.py:599:22` | `NumConst` | `10` ==> `11` | bit-same |
| `F1035` | `analytic_lam_min_bounds` | `focusing_intervals.py:599:22` | `NumConst` | `10` ==> `9` | bit-same |
| `F1080` | `cross_check_iv_vs_gl` | `focusing_intervals.py:617:27` | `NumConst` | `2` ==> `3` | val-diff |
| `F1081` | `cross_check_iv_vs_gl` | `focusing_intervals.py:617:30` | `NumConst` | `4` ==> `3` | val-diff |
| `F1082` | `cross_check_iv_vs_gl` | `focusing_intervals.py:617:30` | `NumConst` | `4` ==> `5` | val-diff |
| `F1083` | `cross_check_iv_vs_gl` | `focusing_intervals.py:617:33` | `NumConst` | `8` ==> `7` | val-diff |
| `F1084` | `cross_check_iv_vs_gl` | `focusing_intervals.py:617:33` | `NumConst` | `8` ==> `9` | val-diff |
| `F1085` | `cross_check_iv_vs_gl` | `focusing_intervals.py:617:36` | `NumConst` | `16` ==> `15` | val-diff |
| `F1086` | `cross_check_iv_vs_gl` | `focusing_intervals.py:617:36` | `NumConst` | `16` ==> `17` | val-diff |
| `F1087` | `cross_check_iv_vs_gl` | `focusing_intervals.py:617:40` | `NumConst` | `32` ==> `31` | val-diff |
| `F1088` | `cross_check_iv_vs_gl` | `focusing_intervals.py:617:40` | `NumConst` | `32` ==> `33` | val-diff |
| `F1089` | `cross_check_iv_vs_gl` | `focusing_intervals.py:617:44` | `NumConst` | `64` ==> `63` | val-diff |
| `F1090` | `cross_check_iv_vs_gl` | `focusing_intervals.py:617:44` | `NumConst` | `64` ==> `65` | val-diff |
| `F1093` | `cross_check_iv_vs_gl` | `focusing_intervals.py:617:53` | `NumConst` | `256` ==> `255` | val-diff |
| `F1094` | `cross_check_iv_vs_gl` | `focusing_intervals.py:617:53` | `NumConst` | `256` ==> `257` | val-diff |
| `F1095` | `cross_check_iv_vs_gl` | `focusing_intervals.py:617:58` | `NumConst` | `512` ==> `511` | val-diff |
| `F1096` | `cross_check_iv_vs_gl` | `focusing_intervals.py:617:58` | `NumConst` | `512` ==> `513` | val-diff |
| `F1099` | `cross_check_iv_vs_gl` | `focusing_intervals.py:617:69` | `NumConst` | `2048` ==> `2047` | val-diff |
| `F1100` | `cross_check_iv_vs_gl` | `focusing_intervals.py:617:69` | `NumConst` | `2048` ==> `2049` | val-diff |
| `F1118` | `cross_check_iv_vs_gl` | `focusing_intervals.py:633:14` | `NumConst` | `86` ==> `85` | val-diff |
| `F1119` | `cross_check_iv_vs_gl` | `focusing_intervals.py:633:14` | `NumConst` | `86` ==> `87` | val-diff |
| `F1120` | `cross_check_iv_vs_gl` | `focusing_intervals.py:633:20` | `Compare` | `n >= 128` ==> `n > 128` | val-diff |
| `F1121` | `cross_check_iv_vs_gl` | `focusing_intervals.py:633:20` | `Compare` | `n >= 128` ==> `n < 128` | val-diff |
| `F1122` | `cross_check_iv_vs_gl` | `focusing_intervals.py:633:25` | `NumConst` | `128` ==> `127` | bit-same |
| `F1123` | `cross_check_iv_vs_gl` | `focusing_intervals.py:633:25` | `NumConst` | `128` ==> `129` | val-diff |
| `F1124` | `cross_check_iv_vs_gl` | `focusing_intervals.py:633:34` | `NumConst` | `60` ==> `59` | val-diff |
| `F1125` | `cross_check_iv_vs_gl` | `focusing_intervals.py:633:34` | `NumConst` | `60` ==> `61` | val-diff |
| `F1126` | `cross_check_iv_vs_gl` | `focusing_intervals.py:634:13` | `NumConst` | `360` ==> `359` | bit-same |
| `F1127` | `cross_check_iv_vs_gl` | `focusing_intervals.py:634:13` | `NumConst` | `360` ==> `361` | val-diff |
| `F1128` | `cross_check_iv_vs_gl` | `focusing_intervals.py:634:20` | `Compare` | `n >= 512` ==> `n > 512` | val-diff |
| `F1129` | `cross_check_iv_vs_gl` | `focusing_intervals.py:634:20` | `Compare` | `n >= 512` ==> `n < 512` | val-diff |
| `F1130` | `cross_check_iv_vs_gl` | `focusing_intervals.py:634:25` | `NumConst` | `512` ==> `511` | bit-same |
| `F1131` | `cross_check_iv_vs_gl` | `focusing_intervals.py:634:25` | `NumConst` | `512` ==> `513` | val-diff |
| `F1132` | `cross_check_iv_vs_gl` | `focusing_intervals.py:634:35` | `NumConst` | `240` ==> `239` | bit-same |
| `F1133` | `cross_check_iv_vs_gl` | `focusing_intervals.py:634:35` | `NumConst` | `240` ==> `241` | val-diff |
| `F1134` | `cross_check_iv_vs_gl` | `focusing_intervals.py:634:42` | `Compare` | `n >= 64` ==> `n > 64` | val-diff |
| `F1136` | `cross_check_iv_vs_gl` | `focusing_intervals.py:634:47` | `NumConst` | `64` ==> `63` | bit-same |
| `F1137` | `cross_check_iv_vs_gl` | `focusing_intervals.py:634:47` | `NumConst` | `64` ==> `65` | val-diff |
| `F1138` | `cross_check_iv_vs_gl` | `focusing_intervals.py:634:55` | `NumConst` | `160` ==> `159` | bit-same |
| `F1139` | `cross_check_iv_vs_gl` | `focusing_intervals.py:634:55` | `NumConst` | `160` ==> `161` | val-diff |
| `F1140` | `cross_check_iv_vs_gl` | `focusing_intervals.py:635:15` | `NumConst` | `140` ==> `139` | bit-same |
| `F1141` | `cross_check_iv_vs_gl` | `focusing_intervals.py:635:15` | `NumConst` | `140` ==> `141` | val-diff |
| `F1142` | `cross_check_iv_vs_gl` | `focusing_intervals.py:635:22` | `Compare` | `n >= 128` ==> `n > 128` | val-diff |
| `F1144` | `cross_check_iv_vs_gl` | `focusing_intervals.py:635:27` | `NumConst` | `128` ==> `127` | bit-same |
| `F1145` | `cross_check_iv_vs_gl` | `focusing_intervals.py:635:27` | `NumConst` | `128` ==> `129` | val-diff |
| `F1146` | `cross_check_iv_vs_gl` | `focusing_intervals.py:635:36` | `NumConst` | `80` ==> `79` | bit-same |
| `F1147` | `cross_check_iv_vs_gl` | `focusing_intervals.py:635:36` | `NumConst` | `80` ==> `81` | val-diff |
| `F1148` | `cross_check_iv_vs_gl` | `focusing_intervals.py:638:62` | `NumConst` | `48` ==> `47` | val-diff |
| `F1149` | `cross_check_iv_vs_gl` | `focusing_intervals.py:638:62` | `NumConst` | `48` ==> `49` | val-diff |
| `F1171` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:705:62` | `NumConst` | `55` ==> `54` | val-diff |
| `F1172` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:705:62` | `NumConst` | `55` ==> `56` | val-diff |
| `F1173` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:705:69` | `NumConst` | `200` ==> `199` | bit-same |
| `F1174` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:705:69` | `NumConst` | `200` ==> `201` | val-diff |
| `F1175` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:705:79` | `NumConst` | `60` ==> `59` | bit-same |
| `F1176` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:705:79` | `NumConst` | `60` ==> `61` | val-diff |
| `F1178` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:710:11` | `Compare` | `lmax_lo < min_lam_max_lo` ==> `lmax_lo <= min_lam_max_lo` | bit-same |
| `F1180` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:712:11` | `Compare` | `lo < min_lam_min_lo` ==> `lo <= min_lam_min_lo` | bit-same |
| `F1182` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:715:11` | `Compare` | `hi < cap` ==> `hi <= cap` | bit-same |
| `F1183` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:717:13` | `Compare` | `lo > cap` ==> `lo >= cap` | bit-same |
| `F1185` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:722:17` | `NumConst` | `2` ==> `1` | val-diff |
| `F1186` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:722:17` | `NumConst` | `2` ==> `3` | val-diff |
| `F1197` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:722:40` | `NumConst` | `128` ==> `127` | val-diff |
| `F1198` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:722:40` | `NumConst` | `128` ==> `129` | val-diff |
| `F1199` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:722:45` | `NumConst` | `149` ==> `148` | val-diff |
| `F1200` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:722:45` | `NumConst` | `149` ==> `150` | val-diff |
| `F1208` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:732:75` | `NumConst` | `55` ==> `54` | val-diff |
| `F1209` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:732:75` | `NumConst` | `55` ==> `56` | val-diff |
| `F1217` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:733:82` | `NumConst` | `55` ==> `54` | val-diff |
| `F1218` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:733:82` | `NumConst` | `55` ==> `56` | val-diff |
| `F1219` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:739:16` | `NumConst` | `55` ==> `54` | val-diff |
| `F1220` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:739:16` | `NumConst` | `55` ==> `56` | val-diff |
| `F1221` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:740:16` | `NumConst` | `65` ==> `64` | bit-same |
| `F1222` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:740:16` | `NumConst` | `65` ==> `66` | bit-same |
| `F1267` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:754:14` | `NumConst` | `86` ==> `85` | val-diff |
| `F1268` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:754:14` | `NumConst` | `86` ==> `87` | val-diff |
| `F1269` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:754:20` | `Compare` | `n >= 128` ==> `n > 128` | val-diff |
| `F1270` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:754:20` | `Compare` | `n >= 128` ==> `n < 128` | val-diff |
| `F1271` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:754:25` | `NumConst` | `128` ==> `127` | bit-same |
| `F1272` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:754:25` | `NumConst` | `128` ==> `129` | val-diff |
| `F1273` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:754:34` | `NumConst` | `60` ==> `59` | val-diff |
| `F1274` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:754:34` | `NumConst` | `60` ==> `61` | val-diff |
| `F1275` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:755:13` | `NumConst` | `360` ==> `359` | bit-same |
| `F1276` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:755:13` | `NumConst` | `360` ==> `361` | val-diff |
| `F1277` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:755:20` | `Compare` | `n >= 512` ==> `n > 512` | val-diff |
| `F1278` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:755:20` | `Compare` | `n >= 512` ==> `n < 512` | val-diff |
| `F1279` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:755:25` | `NumConst` | `512` ==> `511` | bit-same |
| `F1280` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:755:25` | `NumConst` | `512` ==> `513` | val-diff |
| `F1281` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:755:35` | `NumConst` | `240` ==> `239` | bit-same |
| `F1282` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:755:35` | `NumConst` | `240` ==> `241` | val-diff |
| `F1283` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:755:42` | `Compare` | `n >= 64` ==> `n > 64` | val-diff |
| `F1284` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:755:42` | `Compare` | `n >= 64` ==> `n < 64` | val-diff |
| `F1285` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:755:47` | `NumConst` | `64` ==> `63` | bit-same |
| `F1286` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:755:47` | `NumConst` | `64` ==> `65` | val-diff |
| `F1287` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:755:55` | `NumConst` | `160` ==> `159` | bit-same |
| `F1288` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:755:55` | `NumConst` | `160` ==> `161` | val-diff |
| `F1289` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:756:15` | `NumConst` | `140` ==> `139` | bit-same |
| `F1290` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:756:15` | `NumConst` | `140` ==> `141` | val-diff |
| `F1291` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:756:22` | `Compare` | `n >= 128` ==> `n > 128` | val-diff |
| `F1292` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:756:22` | `Compare` | `n >= 128` ==> `n < 128` | val-diff |
| `F1293` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:756:27` | `NumConst` | `128` ==> `127` | bit-same |
| `F1294` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:756:27` | `NumConst` | `128` ==> `129` | val-diff |
| `F1295` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:756:36` | `NumConst` | `80` ==> `79` | bit-same |
| `F1296` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:756:36` | `NumConst` | `80` ==> `81` | val-diff |
| `F1324` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:763:88` | `NumConst` | `55` ==> `54` | val-diff |
| `F1325` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:763:88` | `NumConst` | `55` ==> `56` | val-diff |
| `F1337` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:764:76` | `NumConst` | `55` ==> `54` | val-diff |
| `F1338` | `certify_rank_65_vs_infinity` | `focusing_intervals.py:764:76` | `NumConst` | `55` ==> `56` | val-diff |
| `F1339` | `_block_matrix_gl` | `focusing_intervals.py:786:52` | `NumConst` | `48` ==> `47` | val-diff |
| `F1340` | `_block_matrix_gl` | `focusing_intervals.py:786:52` | `NumConst` | `48` ==> `49` | val-diff |
| `F1444` | `perturbation_stability_witnesses` | `focusing_intervals.py:840:13` | `NumConst` | `0.5` ==> `0.25` | bit-same |
| `F1445` | `perturbation_stability_witnesses` | `focusing_intervals.py:840:13` | `NumConst` | `0.5` ==> `1.0` | bit-same |
| `F1455` | `perturbation_stability_witnesses` | `focusing_intervals.py:845:11` | `UnaryOp` | `-10.0` ==> `+10.0` | val-diff |
| `F1456` | `perturbation_stability_witnesses` | `focusing_intervals.py:845:12` | `NumConst` | `10.0` ==> `20.0` | val-diff |
| `F1457` | `perturbation_stability_witnesses` | `focusing_intervals.py:845:12` | `NumConst` | `10.0` ==> `5.0` | val-diff |
| `F1465` | `perturbation_stability_witnesses` | `focusing_intervals.py:848:76` | `NumConst` | `2` ==> `1` | val-diff |
| `F1472` | `perturbation_stability_witnesses` | `focusing_intervals.py:854:31` | `Compare` | `eigs_TV0 <= cap0` ==> `eigs_TV0 < cap0` | bit-same |
| `F1474` | `perturbation_stability_witnesses` | `focusing_intervals.py:855:37` | `Compare` | `eigs_T0 <= cap0 + V0_norm` ==> `eigs_T0 < cap0 + V0_norm` | bit-same |
| `F1499` | `perturbation_stability_witnesses` | `focusing_intervals.py:870:12` | `BinOp` | `weights_comp * np.array([(-1.0) ** k for k in range(K_blocks)], dtype=float)` ==> `weights_comp / np.array([(-1.0) ** k for k in range(K_blocks)], dtype=float)` | bit-same |
| `F1525` | `perturbation_stability_witnesses` | `focusing_intervals.py:904:22` | `NumConst` | `1.05` ==> `2.1` | bit-same |
| `F1526` | `perturbation_stability_witnesses` | `focusing_intervals.py:905:40` | `Compare` | `eigs_comp <= cap_above_1` ==> `eigs_comp > cap_above_1` | bit-same |
| `F1527` | `perturbation_stability_witnesses` | `focusing_intervals.py:905:40` | `Compare` | `eigs_comp <= cap_above_1` ==> `eigs_comp < cap_above_1` | bit-same |
| `F1528` | `perturbation_stability_witnesses` | `focusing_intervals.py:906:39` | `Compare` | `eigs_comp >= 0.0` ==> `eigs_comp > 0.0` | bit-same |
| `F1532` | `perturbation_stability_witnesses` | `focusing_intervals.py:906:60` | `Compare` | `eigs_comp <= cap_above_1` ==> `eigs_comp < cap_above_1` | bit-same |
| `F1535` | `perturbation_stability_witnesses` | `focusing_intervals.py:911:16` | `BinOp` | `T_mat + V_bdd` ==> `T_mat - V_bdd` | bit-same |
| `F1550` | `perturbation_stability_witnesses` | `focusing_intervals.py:919:30` | `Compare` | `eigs_bdd <= cap_bdd` ==> `eigs_bdd > cap_bdd` | bit-same |
| `F1551` | `perturbation_stability_witnesses` | `focusing_intervals.py:919:30` | `Compare` | `eigs_bdd <= cap_bdd` ==> `eigs_bdd < cap_bdd` | bit-same |
| `P0003` | `moyal_star_product` | `phase_regulators_and_rim.py:48:15` | `BoolOp` | `dQ_l != 0 and dP_r != 0` ==> `dQ_l != 0 or dP_r != 0` | bit-same |
| `P0008` | `moyal_star_product` | `phase_regulators_and_rim.py:51:15` | `BoolOp` | `dP_l != 0 and dQ_r != 0` ==> `dP_l != 0 or dQ_r != 0` | bit-same |
| `P0014` | `moyal_star_product` | `phase_regulators_and_rim.py:56:19` | `BoolOp` | `dx_l != 0 and dpx_r != 0` ==> `dx_l != 0 or dpx_r != 0` | bit-same |
| `P0019` | `moyal_star_product` | `phase_regulators_and_rim.py:59:19` | `BoolOp` | `dpx_l != 0 and dx_r != 0` ==> `dpx_l != 0 or dx_r != 0` | bit-same |
| `P0049` | `moyal_star_product` | `phase_regulators_and_rim.py:80:11` | `Compare` | `j < max_order` ==> `j <= max_order` | bit-same |
| `P0052` | `fixed_area_rim_defect_and_moyal_symbolic` | `phase_regulators_and_rim.py:113:61` | `BoolConst` | `True` ==> `False` | meta-diff |
| `P0078` | `fixed_area_rim_defect_and_moyal_symbolic` | `phase_regulators_and_rim.py:137:38` | `NumConst` | `0` ==> `1` | bit-same |
| `P0079` | `fixed_area_rim_defect_and_moyal_symbolic` | `phase_regulators_and_rim.py:137:53` | `NumConst` | `0` ==> `1` | bit-same |
| `P0179` | `fixed_area_rim_defect_and_moyal_symbolic` | `phase_regulators_and_rim.py:182:36` | `BoolConst` | `True` ==> `False` | meta-diff |
| `P0180` | `fixed_area_rim_defect_and_moyal_symbolic` | `phase_regulators_and_rim.py:183:38` | `BoolConst` | `True` ==> `False` | bit-same |
| `P0181` | `fixed_area_rim_defect_and_moyal_symbolic` | `phase_regulators_and_rim.py:184:40` | `BoolConst` | `True` ==> `False` | meta-diff |
| `P0192` | `fixed_area_rim_defect_and_moyal_symbolic` | `phase_regulators_and_rim.py:188:41` | `UnaryOp` | `-1` ==> `+1` | bit-same |
| `P0197` | `fixed_area_rim_defect_and_moyal_symbolic` | `phase_regulators_and_rim.py:190:28` | `NumConst` | `0` ==> `1` | bit-same |
| `P0198` | `fixed_area_rim_defect_and_moyal_symbolic` | `phase_regulators_and_rim.py:191:44` | `NumConst` | `0` ==> `1` | bit-same |
| `P0199` | `fixed_area_rim_defect_and_moyal_symbolic` | `phase_regulators_and_rim.py:192:28` | `NumConst` | `1` ==> `0` | bit-same |
| `P0201` | `fixed_area_rim_defect_and_moyal_symbolic` | `phase_regulators_and_rim.py:193:44` | `NumConst` | `1` ==> `0` | bit-same |
| `P0242` | `fixed_area_rim_defect_and_moyal_symbolic` | `phase_regulators_and_rim.py:206:84` | `BoolConst` | `True` ==> `False` | meta-diff |
| `P0285` | `sister_mode_xi_k_analysis` | `phase_regulators_and_rim.py:325:58` | `BoolConst` | `True` ==> `False` | bit-same |
| `P0286` | `sister_mode_xi_k_analysis` | `phase_regulators_and_rim.py:326:67` | `BoolConst` | `True` ==> `False` | meta-diff |
| `P0456` | `sister_mode_xi_k_analysis` | `phase_regulators_and_rim.py:403:50` | `BinOp` | `1 + c1_s * sp.cos(th)` ==> `1 - c1_s * sp.cos(th)` | bit-same |
| `P0470` | `sister_mode_xi_k_analysis` | `phase_regulators_and_rim.py:405:89` | `NumConst` | `3` ==> `4` | bit-same |
| `P0477` | `sister_mode_xi_k_analysis` | `phase_regulators_and_rim.py:406:86` | `NumConst` | `3` ==> `2` | bit-same |
| `P0478` | `sister_mode_xi_k_analysis` | `phase_regulators_and_rim.py:406:86` | `NumConst` | `3` ==> `4` | bit-same |
| `P0483` | `sister_mode_xi_k_analysis` | `phase_regulators_and_rim.py:413:49` | `NumConst` | `48` ==> `47` | val-diff |
| `P0484` | `sister_mode_xi_k_analysis` | `phase_regulators_and_rim.py:413:49` | `NumConst` | `48` ==> `49` | val-diff |
| `P0485` | `sister_mode_xi_k_analysis` | `phase_regulators_and_rim.py:418:81` | `NumConst` | `0.5` ==> `0.25` | bit-same |
| `P0486` | `sister_mode_xi_k_analysis` | `phase_regulators_and_rim.py:418:81` | `NumConst` | `0.5` ==> `1.0` | bit-same |
| `P0571` | `sister_mode_xi_k_analysis` | `phase_regulators_and_rim.py:461:37` | `BinOp` | `1j * 1.3` ==> `1j / 1.3` | bit-same |
| `P0572` | `sister_mode_xi_k_analysis` | `phase_regulators_and_rim.py:461:42` | `NumConst` | `1.3` ==> `0.65` | bit-same |
| `P0573` | `sister_mode_xi_k_analysis` | `phase_regulators_and_rim.py:461:42` | `NumConst` | `1.3` ==> `2.6` | bit-same |
| `P0578` | `sister_mode_xi_k_analysis` | `phase_regulators_and_rim.py:466:26` | `NumConst` | `1` ==> `2` | bit-same |
| `P0583` | `sister_mode_xi_k_analysis` | `phase_regulators_and_rim.py:470:22` | `NumConst` | `2` ==> `1` | bit-same |
| `P0584` | `sister_mode_xi_k_analysis` | `phase_regulators_and_rim.py:470:22` | `NumConst` | `2` ==> `3` | bit-same |
| `P0586` | `sister_mode_xi_k_analysis` | `phase_regulators_and_rim.py:470:32` | `NumConst` | `2` ==> `1` | bit-same |
| `P0587` | `sister_mode_xi_k_analysis` | `phase_regulators_and_rim.py:470:32` | `NumConst` | `2` ==> `3` | bit-same |
| `P0591` | `sister_mode_xi_k_analysis` | `phase_regulators_and_rim.py:474:85` | `NumConst` | `2` ==> `1` | bit-same |
| `P0594` | `sister_mode_xi_k_analysis` | `phase_regulators_and_rim.py:477:92` | `NumConst` | `2` ==> `1` | bit-same |
| `P0597` | `sister_mode_xi_k_analysis` | `phase_regulators_and_rim.py:478:88` | `NumConst` | `2` ==> `1` | bit-same |
| `P0600` | `sister_mode_xi_k_analysis` | `phase_regulators_and_rim.py:480:86` | `NumConst` | `2` ==> `1` | bit-same |
| `P0606` | `sister_mode_xi_k_analysis` | `phase_regulators_and_rim.py:486:84` | `NumConst` | `2` ==> `1` | bit-same |
| `P0687` | `replica_compression_and_cycle_bound` | `phase_regulators_and_rim.py:619:88` | `NumConst` | `2` ==> `1` | val-diff |
| `P0765` | `replica_compression_and_cycle_bound` | `phase_regulators_and_rim.py:673:28` | `NumConst` | `0.1` ==> `0.05` | bit-same |
| `P0766` | `replica_compression_and_cycle_bound` | `phase_regulators_and_rim.py:673:28` | `NumConst` | `0.1` ==> `0.2` | bit-same |
| `P0767` | `replica_compression_and_cycle_bound` | `phase_regulators_and_rim.py:673:34` | `NumConst` | `2.9` ==> `1.45` | bit-same |
| `P0768` | `replica_compression_and_cycle_bound` | `phase_regulators_and_rim.py:673:34` | `NumConst` | `2.9` ==> `5.8` | bit-same |
| `P0774` | `replica_compression_and_cycle_bound` | `phase_regulators_and_rim.py:677:22` | `Compare` | `np.abs(s_all - s0_num) <= w_half + 1e-12` ==> `np.abs(s_all - s0_num) < w_half + 1e-12` | bit-same |
| `P0777` | `replica_compression_and_cycle_bound` | `phase_regulators_and_rim.py:677:57` | `NumConst` | `1e-12` ==> `2e-12` | bit-same |
| `P0778` | `replica_compression_and_cycle_bound` | `phase_regulators_and_rim.py:677:57` | `NumConst` | `1e-12` ==> `5e-13` | bit-same |
| `P0909` | `replica_compression_and_cycle_bound` | `phase_regulators_and_rim.py:731:60` | `NumConst` | `2` ==> `1` | bit-same |
| `P0912` | `replica_compression_and_cycle_bound` | `phase_regulators_and_rim.py:732:60` | `NumConst` | `2` ==> `1` | bit-same |
| `P0918` | `shift_fourier_zero_padded` | `phase_regulators_and_rim.py:785:9` | `Compare` | `shift_k > 0` ==> `shift_k >= 0` | bit-same |
| `P0922` | `shift_fourier_zero_padded` | `phase_regulators_and_rim.py:786:11` | `Compare` | `shift_k < n` ==> `shift_k <= n` | bit-same |
| `P0925` | `shift_fourier_zero_padded` | `phase_regulators_and_rim.py:790:11` | `Compare` | `s < n` ==> `s <= n` | bit-same |
| `P0926` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:813:57` | `BoolConst` | `True` ==> `False` | meta-diff |
| `P0941` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:822:13` | `NumConst` | `520` ==> `519` | val-diff |
| `P0942` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:822:13` | `NumConst` | `520` ==> `521` | val-diff |
| `P0944` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:823:31` | `BinOp` | `M_grid + 1` ==> `M_grid - 1` | bit-same |
| `P0945` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:823:40` | `NumConst` | `1` ==> `0` | bit-same |
| `P0946` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:823:40` | `NumConst` | `1` ==> `2` | bit-same |
| `P0987` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:849:16` | `NumConst` | `1` ==> `0` | val-diff |
| `P0988` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:849:16` | `NumConst` | `1` ==> `2` | val-diff |
| `P0989` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:849:19` | `NumConst` | `0.25` ==> `0.125` | val-diff |
| `P0990` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:849:19` | `NumConst` | `0.25` ==> `0.5` | val-diff |
| `P0991` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:850:16` | `NumConst` | `4` ==> `3` | val-diff |
| `P0992` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:850:16` | `NumConst` | `4` ==> `5` | val-diff |
| `P0993` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:850:19` | `NumConst` | `0.25` ==> `0.125` | val-diff |
| `P0994` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:850:19` | `NumConst` | `0.25` ==> `0.5` | val-diff |
| `P0998` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:852:17` | `NumConst` | `16` ==> `15` | val-diff |
| `P0999` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:852:17` | `NumConst` | `16` ==> `17` | val-diff |
| `P1000` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:852:21` | `NumConst` | `0.25` ==> `0.125` | val-diff |
| `P1001` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:852:21` | `NumConst` | `0.25` ==> `0.5` | val-diff |
| `P1002` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:853:17` | `NumConst` | `32` ==> `31` | val-diff |
| `P1003` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:853:17` | `NumConst` | `32` ==> `33` | val-diff |
| `P1004` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:853:21` | `NumConst` | `0.25` ==> `0.125` | val-diff |
| `P1005` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:853:21` | `NumConst` | `0.25` ==> `0.5` | val-diff |
| `P1006` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:854:17` | `NumConst` | `64` ==> `63` | val-diff |
| `P1007` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:854:17` | `NumConst` | `64` ==> `65` | val-diff |
| `P1008` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:854:21` | `NumConst` | `0.25` ==> `0.125` | val-diff |
| `P1009` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:854:21` | `NumConst` | `0.25` ==> `0.5` | val-diff |
| `P1010` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:855:18` | `NumConst` | `128` ==> `127` | val-diff |
| `P1011` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:855:18` | `NumConst` | `128` ==> `129` | val-diff |
| `P1012` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:855:23` | `NumConst` | `0.25` ==> `0.125` | val-diff |
| `P1013` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:855:23` | `NumConst` | `0.25` ==> `0.5` | val-diff |
| `P1014` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:856:18` | `NumConst` | `256` ==> `255` | val-diff |
| `P1015` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:856:18` | `NumConst` | `256` ==> `257` | val-diff |
| `P1016` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:856:23` | `NumConst` | `0.25` ==> `0.125` | val-diff |
| `P1017` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:856:23` | `NumConst` | `0.25` ==> `0.5` | val-diff |
| `P1046` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:864:15` | `Compare` | `eigs <= ell + (1e-12 if offset == 0.0 else 0.0)` ==> `eigs < ell + (1e-12 if offset == 0.0 else 0.0)` | bit-same |
| `P1048` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:864:30` | `NumConst` | `1e-12` ==> `2e-12` | bit-same |
| `P1049` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:864:30` | `NumConst` | `1e-12` ==> `5e-13` | bit-same |
| `P1050` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:864:39` | `Compare` | `offset == 0.0` ==> `offset != 0.0` | bit-same |
| `P1051` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:864:49` | `NumConst` | `0.0` ==> `1.0` | bit-same |
| `P1068` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:866:93` | `NumConst` | `1e-12` ==> `2e-12` | bit-same |
| `P1069` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:866:93` | `NumConst` | `1e-12` ==> `5e-13` | bit-same |
| `P1139` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:920:23` | `NumConst` | `10.0` ==> `20.0` | bit-same |
| `P1140` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:920:23` | `NumConst` | `10.0` ==> `5.0` | bit-same |
| `P1144` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:920:47` | `NumConst` | `2` ==> `3` | bit-same |
| `P1145` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:920:51` | `BinOp` | `tau_neg ** 2` ==> `tau_neg * 2` | bit-same |
| `P1146` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:920:60` | `NumConst` | `2` ==> `1` | bit-same |
| `P1162` | `resolvent_tail_circle_regulator` | `phase_regulators_and_rim.py:929:23` | `BinOp` | `(1.0 - tau_neg) ** 2 * 1.0` ==> `(1.0 - tau_neg) ** 2 / 1.0` | bit-same |
| `P1232` | `gaussian_probe_lattice_uniform_bound` | `phase_regulators_and_rim.py:1000:54` | `BoolConst` | `True` ==> `False` | meta-diff |
| `P1364` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1069:25` | `NumConst` | `2` ==> `3` | bit-same |
| `P1365` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1069:29` | `BinOp` | `tau ** 2` ==> `tau * 2` | bit-same |
| `P1366` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1069:34` | `NumConst` | `2` ==> `1` | bit-same |
| `P1370` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1070:22` | `Compare` | `lam_N > ell` ==> `lam_N >= ell` | bit-same |
| `P1372` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1070:39` | `NumConst` | `1` ==> `0` | bit-same |
| `P1373` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1070:39` | `NumConst` | `1` ==> `2` | bit-same |
| `P1402` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1090:44` | `BinOp` | `-N_s ** 2 * x_s ** 2 + sp.I * t_s * x_s` ==> `-N_s ** 2 * x_s ** 2 - sp.I * t_s * x_s` | bit-same |
| `P1492` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1125:29` | `NumConst` | `1` ==> `2` | val-diff |
| `P1498` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1128:13` | `BinOp` | `np.eye(dim_H) - S_skew` ==> `np.eye(dim_H) + S_skew` | val-diff |
| `P1499` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1128:53` | `BinOp` | `np.eye(dim_H) + S_skew` ==> `np.eye(dim_H) - S_skew` | val-diff |
| `P1500` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1130:23` | `NumConst` | `0.5` ==> `0.25` | val-diff |
| `P1501` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1130:23` | `NumConst` | `0.5` ==> `1.0` | val-diff |
| `P1502` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1130:28` | `NumConst` | `1.5` ==> `0.75` | val-diff |
| `P1505` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1130:33` | `NumConst` | `4.0` ==> `8.0` | val-diff |
| `P1506` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1130:38` | `NumConst` | `8.0` ==> `16.0` | val-diff |
| `P1507` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1130:38` | `NumConst` | `8.0` ==> `4.0` | val-diff |
| `P1510` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1132:10` | `NumConst` | `3.0` ==> `1.5` | val-diff |
| `P1511` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1132:10` | `NumConst` | `3.0` ==> `6.0` | val-diff |
| `P1515` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1135:43` | `NumConst` | `0.0` ==> `1.0` | val-diff |
| `P1522` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1137:56` | `NumConst` | `0.0` ==> `1.0` | val-diff |
| `P1523` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1141:17` | `BinOp` | `1.0 / (L_z + ell_z) - 1e-12` ==> `1.0 / (L_z + ell_z) + 1e-12` | bit-same |
| `P1528` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1141:39` | `NumConst` | `1e-12` ==> `2e-12` | bit-same |
| `P1529` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1141:39` | `NumConst` | `1e-12` ==> `5e-13` | bit-same |
| `P1530` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1141:46` | `BinOp` | `1.0 / L_z + 1e-12` ==> `1.0 / L_z - 1e-12` | bit-same |
| `P1531` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1141:46` | `BinOp` | `1.0 / L_z` ==> `1.0 * L_z` | bit-same |
| `P1533` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1141:46` | `NumConst` | `1.0` ==> `2.0` | bit-same |
| `P1534` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1141:58` | `NumConst` | `1e-12` ==> `2e-12` | bit-same |
| `P1535` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1141:58` | `NumConst` | `1e-12` ==> `5e-13` | bit-same |
| `P1536` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1142:14` | `Compare` | `evals_R >= lo_r` ==> `evals_R > lo_r` | bit-same |
| `P1539` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1142:34` | `Compare` | `evals_R <= hi_r` ==> `evals_R < hi_r` | bit-same |
| `P1550` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1147:48` | `NumConst` | `0.0` ==> `1.0` | val-diff |
| `P1551` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1149:16` | `Compare` | `evals_bad >= -1e-12` ==> `evals_bad > -1e-12` | bit-same |
| `P1554` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1149:30` | `NumConst` | `1e-12` ==> `2e-12` | bit-same |
| `P1555` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1149:30` | `NumConst` | `1e-12` ==> `5e-13` | bit-same |
| `P1557` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1149:40` | `Compare` | `evals_bad <= ell_z + 1e-12` ==> `evals_bad < ell_z + 1e-12` | bit-same |
| `P1558` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1149:53` | `BinOp` | `ell_z + 1e-12` ==> `ell_z - 1e-12` | bit-same |
| `P1559` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1149:61` | `NumConst` | `1e-12` ==> `2e-12` | bit-same |
| `P1560` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1149:61` | `NumConst` | `1e-12` ==> `5e-13` | bit-same |
| `P1562` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1163:75` | `NumConst` | `2` ==> `1` | val-diff |
| `P1564` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1164:76` | `NumConst` | `2` ==> `1` | val-diff |
| `P1566` | `regulator_negative_controls` | `phase_regulators_and_rim.py:1166:50` | `BinOp` | `P_bad - P_ell_from_R` ==> `P_bad + P_ell_from_R` | val-diff |
| `P1567` | `non_fibrewise_extension_counterexample` | `phase_regulators_and_rim.py:1170:54` | `NumConst` | `12` ==> `11` | bit-same |
| `P1568` | `non_fibrewise_extension_counterexample` | `phase_regulators_and_rim.py:1170:54` | `NumConst` | `12` ==> `13` | bit-same |
| `P1569` | `non_fibrewise_extension_counterexample` | `phase_regulators_and_rim.py:1170:69` | `NumConst` | `40` ==> `39` | bit-same |
| `P1570` | `non_fibrewise_extension_counterexample` | `phase_regulators_and_rim.py:1170:69` | `NumConst` | `40` ==> `41` | bit-same |
| `P1571` | `non_fibrewise_extension_counterexample` | `phase_regulators_and_rim.py:1187:45` | `BoolConst` | `True` ==> `False` | bit-same |
| `P1614` | `non_fibrewise_extension_counterexample` | `phase_regulators_and_rim.py:1206:25` | `BinOp` | `x_grid - 0.3` ==> `x_grid + 0.3` | val-diff |
| `P1655` | `non_fibrewise_extension_counterexample` | `phase_regulators_and_rim.py:1232:62` | `NumConst` | `2` ==> `1` | bit-same |
| `P1658` | `non_fibrewise_extension_counterexample` | `phase_regulators_and_rim.py:1235:14` | `NumConst` | `5.0` ==> `2.5` | val-diff |
| `P1660` | `non_fibrewise_extension_counterexample` | `phase_regulators_and_rim.py:1236:30` | `Compare` | `evals_tw <= ell_cap` ==> `evals_tw < ell_cap` | bit-same |
| `P1682` | `non_fibrewise_extension_counterexample` | `phase_regulators_and_rim.py:1254:32` | `Compare` | `evals_fib <= ell_cap` ==> `evals_fib < ell_cap` | bit-same |
| `P1684` | `non_fibrewise_extension_counterexample` | `phase_regulators_and_rim.py:1256:84` | `NumConst` | `2` ==> `1` | val-diff |
| `P1689` | `cdf_phase_plateau_and_bessel` | `phase_regulators_and_rim.py:1277:49` | `NumConst` | `16` ==> `15` | bit-same |
| `P1690` | `cdf_phase_plateau_and_bessel` | `phase_regulators_and_rim.py:1277:49` | `NumConst` | `16` ==> `17` | bit-same |
| `P1691` | `cdf_phase_plateau_and_bessel` | `phase_regulators_and_rim.py:1277:71` | `NumConst` | `96` ==> `95` | bit-same |
| `P1692` | `cdf_phase_plateau_and_bessel` | `phase_regulators_and_rim.py:1277:71` | `NumConst` | `96` ==> `97` | bit-same |
| `P1693` | `cdf_phase_plateau_and_bessel` | `phase_regulators_and_rim.py:1289:30` | `BoolConst` | `True` ==> `False` | bit-same |
| `P1727` | `cdf_phase_plateau_and_bessel` | `phase_regulators_and_rim.py:1302:18` | `BinOp` | `lobe_mass + sp.Integer(0)` ==> `lobe_mass - sp.Integer(0)` | bit-same |
| `P1774` | `cdf_phase_plateau_and_bessel` | `phase_regulators_and_rim.py:1310:16` | `BinOp` | `G_left.subs(s_u, 1) - G_left.subs(s_u, 0) + sp.Integer(0)` ==> `G_left.subs(s_u, 1) - G_left.subs(s_u, 0) - sp.Integer(0)` | bit-same |
| `P1865` | `cdf_phase_plateau_and_bessel` | `phase_regulators_and_rim.py:1346:14` | `BinOp` | `xs ** 2` ==> `xs * 2` | val-diff |
| `P1866` | `cdf_phase_plateau_and_bessel` | `phase_regulators_and_rim.py:1346:18` | `NumConst` | `2` ==> `1` | val-diff |
| `P1867` | `cdf_phase_plateau_and_bessel` | `phase_regulators_and_rim.py:1346:18` | `NumConst` | `2` ==> `3` | val-diff |
| `P1868` | `cdf_phase_plateau_and_bessel` | `phase_regulators_and_rim.py:1347:62` | `UnaryOp` | `-1` ==> `+1` | bit-same |
| `P1872` | `cdf_phase_plateau_and_bessel` | `phase_regulators_and_rim.py:1348:63` | `UnaryOp` | `-1` ==> `+1` | bit-same |
| `P1883` | `cdf_phase_plateau_and_bessel` | `phase_regulators_and_rim.py:1358:76` | `NumConst` | `1` ==> `2` | bit-same |
| `P1885` | `cdf_phase_plateau_and_bessel` | `phase_regulators_and_rim.py:1364:14` | `BinOp` | `1.0 + 0.5 * xs ** 2` ==> `1.0 - 0.5 * xs ** 2` | val-diff |
| `P1886` | `cdf_phase_plateau_and_bessel` | `phase_regulators_and_rim.py:1364:14` | `NumConst` | `1.0` ==> `0.5` | val-diff |
| `P1887` | `cdf_phase_plateau_and_bessel` | `phase_regulators_and_rim.py:1364:14` | `NumConst` | `1.0` ==> `2.0` | val-diff |
| `P1889` | `cdf_phase_plateau_and_bessel` | `phase_regulators_and_rim.py:1364:20` | `NumConst` | `0.5` ==> `0.25` | val-diff |
| `P1890` | `cdf_phase_plateau_and_bessel` | `phase_regulators_and_rim.py:1364:20` | `NumConst` | `0.5` ==> `1.0` | val-diff |
| `P1891` | `cdf_phase_plateau_and_bessel` | `phase_regulators_and_rim.py:1364:27` | `BinOp` | `xs ** 2` ==> `xs * 2` | val-diff |
| `P1892` | `cdf_phase_plateau_and_bessel` | `phase_regulators_and_rim.py:1364:31` | `NumConst` | `2` ==> `1` | val-diff |
| `P1893` | `cdf_phase_plateau_and_bessel` | `phase_regulators_and_rim.py:1364:31` | `NumConst` | `2` ==> `3` | val-diff |
| `P1903` | `cdf_phase_plateau_and_bessel` | `phase_regulators_and_rim.py:1368:67` | `NumConst` | `1` ==> `2` | bit-same |
| `P1904` | `cdf_phase_plateau_and_bessel` | `phase_regulators_and_rim.py:1368:70` | `NumConst` | `2` ==> `1` | bit-same |
| `P1940` | `cdf_phase_plateau_and_bessel` | `phase_regulators_and_rim.py:1401:57` | `BinOp` | `np.cos(0.3 * p) * u_vec + np.sin(0.3 * p) * v_vec` ==> `np.cos(0.3 * p) * u_vec - np.sin(0.3 * p) * v_vec` | bit-same |
| `P1956` | `cdf_phase_plateau_and_bessel` | `phase_regulators_and_rim.py:1406:68` | `NumConst` | `1` ==> `2` | bit-same |
| `P1958` | `cdf_phase_plateau_and_bessel` | `phase_regulators_and_rim.py:1411:88` | `NumConst` | `2` ==> `1` | val-diff |
| `P1971` | `cdf_phase_plateau_and_bessel` | `phase_regulators_and_rim.py:1417:71` | `NumConst` | `2` ==> `1` | val-diff |
| `P1972` | `cdf_phase_plateau_and_bessel` | `phase_regulators_and_rim.py:1417:71` | `NumConst` | `2` ==> `3` | val-diff |
| `P1987` | `cdf_phase_plateau_and_bessel` | `phase_regulators_and_rim.py:1440:75` | `NumConst` | `2` ==> `1` | val-diff |
| `P1992` | `cdf_phase_plateau_and_bessel` | `phase_regulators_and_rim.py:1442:27` | `NumConst` | `10.0` ==> `20.0` | val-diff |
| `P1995` | `cdf_phase_plateau_and_bessel` | `phase_regulators_and_rim.py:1442:33` | `NumConst` | `40.0` ==> `80.0` | val-diff |
| `P1996` | `cdf_phase_plateau_and_bessel` | `phase_regulators_and_rim.py:1442:39` | `NumConst` | `80.0` ==> `160.0` | val-diff |
| `P1997` | `cdf_phase_plateau_and_bessel` | `phase_regulators_and_rim.py:1442:39` | `NumConst` | `80.0` ==> `40.0` | val-diff |

## Reproducible Deterministic Mutant Generator (`gen_mutants.py`)

The exact `3,569`-mutant population (`F0001..F1551` for `focusing_intervals.py`, `P0001..P2018` for `phase_regulators_and_rim.py`) is reproduced bit-for-bit by the standalone script below (`python3 gen_mutants.py` run from the repository root):

```python
"""Deterministic single-edit AST mutation generator for Audit 39."""

from __future__ import annotations

import ast
import copy
from pathlib import Path
from typing import Iterator

BINOP_SWAPS: dict[type[ast.operator], tuple[type[ast.operator], ...]] = {
    ast.Add: (ast.Sub,),
    ast.Sub: (ast.Add,),
    ast.Mult: (ast.Div,),
    ast.Div: (ast.Mult,),
    ast.Pow: (ast.Mult,),
    ast.FloorDiv: (ast.Div,),
    ast.Mod: (ast.Mult,),
}
AUGOP_SWAPS: dict[type[ast.operator], tuple[type[ast.operator], ...]] = {
    ast.Add: (ast.Sub,),
    ast.Sub: (ast.Add,),
    ast.Mult: (ast.Div,),
    ast.Div: (ast.Mult,),
}
CMP_SWAPS: dict[type[ast.cmpop], tuple[type[ast.cmpop], ...]] = {
    ast.Lt: (ast.LtE, ast.GtE),
    ast.LtE: (ast.Lt, ast.Gt),
    ast.Gt: (ast.GtE, ast.LtE),
    ast.GtE: (ast.Gt, ast.Lt),
    ast.Eq: (ast.NotEq,),
    ast.NotEq: (ast.Eq,),
}
UNARY_SWAPS: dict[type[ast.unaryop], tuple[type[ast.unaryop], ...]] = {
    ast.UAdd: (ast.USub,),
    ast.USub: (ast.UAdd,),
}


def _collect_skip_ids(tree: ast.AST) -> set[int]:
    """Return AST node ids excluded from mutation (docstrings, annotations, imports,
    f-strings, dict keys, subscript slices)."""
    skip: set[int] = set()

    def mark_subtree(n: ast.AST | None) -> None:
        if n is None:
            return
        skip.add(id(n))
        for ch in ast.iter_child_nodes(n):
            mark_subtree(ch)

    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            if (
                node.body
                and isinstance(node.body[0], ast.Expr)
                and isinstance(node.body[0].value, ast.Constant)
                and isinstance(node.body[0].value.value, str)
            ):
                mark_subtree(node.body[0])
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            mark_subtree(node.returns)
        elif isinstance(node, ast.arg):
            mark_subtree(node.annotation)
        elif isinstance(node, ast.AnnAssign):
            mark_subtree(node.annotation)
        elif isinstance(node, (ast.Import, ast.ImportFrom, ast.JoinedStr, ast.FormattedValue)):
            mark_subtree(node)
        elif isinstance(node, ast.Dict):
            for k in node.keys:
                mark_subtree(k)
        elif isinstance(node, ast.Subscript):
            mark_subtree(node.slice)
    return skip


def _iter_preorder(node: ast.AST, path: tuple[str | int, ...] = ()) -> Iterator[tuple[tuple[str | int, ...], ast.AST]]:
    """Deterministic pre-order traversal matching ast.iter_fields order."""
    yield path, node
    for field, val in ast.iter_fields(node):
        if isinstance(val, ast.AST):
            yield from _iter_preorder(val, path + (field,))
        elif isinstance(val, list):
            for idx, item in enumerate(val):
                if isinstance(item, ast.AST):
                    yield from _iter_preorder(item, path + (field, idx))


def _resolve_path(tree: ast.AST, path: tuple[str | int, ...]) -> ast.AST:
    cur: object = tree
    for step in path:
        cur = getattr(cur, step) if isinstance(step, str) else cur[step]  # type: ignore[index]
    return cur  # type: ignore[return-value]


def _set_at_path(tree: ast.AST, path: tuple[str | int, ...], new_node: ast.AST) -> None:
    cur: object = tree
    for step in path[:-1]:
        cur = getattr(cur, step) if isinstance(step, str) else cur[step]  # type: ignore[index]
    last = path[-1]
    if isinstance(last, str):
        setattr(cur, last, new_node)
    else:
        cur[last] = new_node  # type: ignore[index]


def _const_replacements(val: object) -> list[tuple[str, object]]:
    if isinstance(val, bool):
        return [(f"{val}->{not val}", not val)]
    if isinstance(val, int):
        if val == 0:
            return [("0->1", 1)]
        if val == 1:
            return [("1->0", 0), ("1->2", 2)]
        return [(f"{val}->{val - 1}", val - 1), (f"{val}->{val + 1}", val + 1)]
    if isinstance(val, float):
        if val == 0.0:
            return [("0.0->1.0", 1.0)]
        return [(f"{val!r}->{val * 0.5!r}", val * 0.5), (f"{val!r}->{val * 2.0!r}", val * 2.0)]
    return []


def collect_specs(source: str, prefix: str) -> list[dict]:
    """Return sorted deterministic list of single-edit AST mutation specs."""
    tree = ast.parse(source)
    skip = _collect_skip_ids(tree)
    raw: list[tuple[int, int, str, tuple[str | int, ...], str, str, object]] = []
    for path, node in _iter_preorder(tree):
        if id(node) in skip:
            continue
        # Skip list/tuple repetition counts: [x] * N or (x,) * N
        if (
            isinstance(node, ast.BinOp)
            and isinstance(node.op, ast.Mult)
            and isinstance(node.left, (ast.List, ast.Tuple))
        ):
            continue
        ln = getattr(node, "lineno", 0)
        col = getattr(node, "col_offset", 0)
        pkey = "/".join(map(str, path))
        if isinstance(node, ast.BinOp) and type(node.op) in BINOP_SWAPS:
            for rep in BINOP_SWAPS[type(node.op)]:
                raw.append((ln, col, pkey, path, "BinOp", f"{type(node.op).__name__}->{rep.__name__}", rep.__name__))
        elif isinstance(node, ast.AugAssign) and type(node.op) in AUGOP_SWAPS:
            for rep in AUGOP_SWAPS[type(node.op)]:
                raw.append((ln, col, pkey, path, "AugAssign", f"{type(node.op).__name__}->{rep.__name__}", rep.__name__))
        elif isinstance(node, ast.UnaryOp):
            if type(node.op) in UNARY_SWAPS:
                for rep in UNARY_SWAPS[type(node.op)]:
                    raw.append((ln, col, pkey, path, "UnaryOp", f"{type(node.op).__name__}->{rep.__name__}", rep.__name__))
            elif isinstance(node.op, ast.Not):
                raw.append((ln, col, pkey, path, "UnaryNot", "not x->x", "DROP_NOT"))
        elif isinstance(node, ast.Compare):
            for idx, op in enumerate(node.ops):
                if type(op) in CMP_SWAPS:
                    for rep in CMP_SWAPS[type(op)]:
                        raw.append((ln, col, f"{pkey}/ops/{idx}", path, "Compare", f"{type(op).__name__}->{rep.__name__}", (idx, rep.__name__)))
        elif isinstance(node, ast.BoolOp):
            rep = ast.Or if isinstance(node.op, ast.And) else ast.And
            raw.append((ln, col, pkey, path, "BoolOp", f"{type(node.op).__name__}->{rep.__name__}", rep.__name__))
        elif isinstance(node, ast.Constant):
            # Also skip sequence repetition multiplier literal: [0] * N
            if path and path[-1] == "right":
                parent = _resolve_path(tree, path[:-1])
                if isinstance(parent, ast.BinOp) and isinstance(parent.op, ast.Mult) and isinstance(parent.left, (ast.List, ast.Tuple)):
                    continue
            for label, new_val in _const_replacements(node.value):
                kind = "BoolConst" if isinstance(node.value, bool) else "NumConst"
                raw.append((ln, col, pkey, path, kind, label, new_val))
    raw.sort(key=lambda r: (r[0], r[1], r[2], r[4], r[5]))
    specs: list[dict] = []
    for i, (ln, col, pkey, path, kind, desc, payload) in enumerate(raw, start=1):
        specs.append(
            {
                "id": f"{prefix}{i:04d}",
                "line": ln,
                "col": col,
                "path": path,
                "path_str": pkey,
                "kind": kind,
                "desc": desc,
                "payload": payload,
            }
        )
    return specs


def apply_spec(source: str, spec: dict) -> str:
    """Apply a single mutation spec to source and return unparsed Python code."""
    tree = copy.deepcopy(ast.parse(source))
    kind = spec["kind"]
    path = spec["path"]
    payload = spec["payload"]
    node = _resolve_path(tree, path)
    if kind in ("BinOp", "AugAssign", "UnaryOp", "BoolOp"):
        node.op = getattr(ast, payload)()  # type: ignore[attr-defined]
    elif kind == "UnaryNot":
        assert isinstance(node, ast.UnaryOp)
        _set_at_path(tree, path, node.operand)
    elif kind == "Compare":
        idx, rep_name = payload
        node.ops[idx] = getattr(ast, rep_name)()  # type: ignore[attr-defined]
    elif kind in ("BoolConst", "NumConst"):
        assert isinstance(node, ast.Constant)
        node.value = payload
    else:
        raise ValueError(f"Unknown mutation kind: {kind}")
    ast.fix_missing_locations(tree)
    code = ast.unparse(tree) + "\n"
    ast.parse(code)  # verify syntactic validity
    return code


if __name__ == "__main__":
    root = Path("audits/39-j05-corner-phase-resolvent-and-focusing")
    for fname, pref in (("focusing_intervals.py", "F"), ("phase_regulators_and_rim.py", "P")):
        src = (root / fname).read_text(encoding="utf-8")
        specs = collect_specs(src, pref)
        by_kind: dict[str, int] = {}
        for s in specs:
            by_kind[s["kind"]] = by_kind.get(s["kind"], 0) + 1
        print(f"{fname}: {len(specs)} mutants | {dict(sorted(by_kind.items()))}")
```

## Reproducible Canonical Fixture-Parity Probe (`probe_parity.py`)

The exact observed fixture-parity classification (`bit-same` / `meta-diff` / `val-diff`) across all `388` surviving mutants is reproduced bit-for-bit by the standalone script below (invoked in an isolated throwaway copy containing each mutated module with `PYTHONPATH` pointing to that copy):

```python
"""Deterministic Canonical Fixture-Parity Probe for Audit 39 Surviving Mutants.

Runs all registered fixture invocations from `test_focusing_intervals.py` and
`test_phase_regulators_and_rim.py` in isolated subprocesses with exact binary
serialization (raw `mpmath` `_mpf_`/`_mpi_` tuples, IEEE-754 `float.hex()`,
NumPy raw bytes, and SymPy `srepr` with and without `.assumptions0` metadata)
and classifies each surviving mutant as `bit-same`, `meta-diff`, or `val-diff`
strictly on the exercised test fixtures (NOT universal equivalence).

Usage (from repository root):
    python3 probe_parity.py --module focusing_intervals.py
    python3 probe_parity.py --module phase_regulators_and_rim.py
"""

from __future__ import annotations

import argparse
from fractions import Fraction
import hashlib
import json
import sys

import mpmath as mp
import numpy as np
import sympy as sp


def _strip_sympy_assumptions(obj):
    if isinstance(obj, sp.MatrixBase):
        return obj.applyfunc(_strip_sympy_assumptions)
    if isinstance(obj, sp.Basic):
        reps = {s: sp.Symbol(s.name) for s in obj.free_symbols if s.assumptions0}
        return obj.xreplace(reps) if reps else obj
    return obj


def _canon(obj, *, include_meta: bool):
    if obj is None or isinstance(obj, (bool, str)):
        return [type(obj).__name__, obj]
    if isinstance(obj, (int, np.integer)):
        return ["int", int(obj)]
    if isinstance(obj, (float, np.floating)):
        fval = float(obj)
        if fval == 0.0:
            fval = 0.0
        return ["float", fval.hex()]
    if isinstance(obj, Fraction):
        return ["Fraction", obj.numerator, obj.denominator]
    if isinstance(obj, mp.mpf):
        s, man, exp, bc = obj._mpf_
        return ["mpf", int(s), int(man), int(exp), int(bc)]
    if isinstance(obj, mp.mpc):
        rs, rman, rexp, rbc = obj.real._mpf_
        is_, iman, iexp, ibc = obj.imag._mpf_
        return ["mpc", [int(rs), int(rman), int(rexp), int(rbc)], [int(is_), int(iman), int(iexp), int(ibc)]]
    if isinstance(obj, mp.iv.mpf):
        (s0, m0, e0, b0), (s1, m1, e1, b1) = obj._mpi_
        return ["ivmpf", [int(s0), int(m0), int(e0), int(b0)], [int(s1), int(m1), int(e1), int(b1)]]
    if isinstance(obj, mp.iv.mpc):
        (rs0, rm0, re0, rb0), (rs1, rm1, re1, rb1) = obj.real._mpi_
        (is0, im0, ie0, ib0), (is1, im1, ie1, ib1) = obj.imag._mpi_
        return [
            "ivmpc",
            [[int(rs0), int(rm0), int(re0), int(rb0)], [int(rs1), int(rm1), int(re1), int(rb1)]],
            [[int(is0), int(im0), int(ie0), int(ib0)], [int(is1), int(im1), int(ie1), int(ib1)]],
        ]
    if isinstance(obj, np.ndarray):
        return ["ndarray", list(obj.shape), str(obj.dtype), obj.tobytes().hex()]
    if isinstance(obj, (sp.Basic, sp.MatrixBase)):
        if include_meta:
            meta = sorted(
                (sym.name, sorted((k, bool(v)) for k, v in sym.assumptions0.items()))
                for sym in obj.free_symbols
            )
            return ["sympy_full", type(obj).__name__, sp.srepr(obj), meta]
        stripped = _strip_sympy_assumptions(obj)
        return ["sympy_val", type(obj).__name__, sp.srepr(stripped)]
    if isinstance(obj, dict):
        items = sorted(
            ((repr(k), _canon(k, include_meta=include_meta), _canon(v, include_meta=include_meta)) for k, v in obj.items()),
            key=lambda kv: kv[0],
        )
        return ["dict", [[k_c, v_c] for _, k_c, v_c in items]]
    if isinstance(obj, tuple):
        return ["tuple", [_canon(x, include_meta=include_meta) for x in obj]]
    if isinstance(obj, list):
        return ["list", [_canon(x, include_meta=include_meta) for x in obj]]
    return ["repr", type(obj).__name__, repr(obj)]


def _hash_payload(payload) -> tuple[str, str]:
    full_blob = json.dumps(_canon(payload, include_meta=True), separators=(",", ":"), sort_keys=False).encode("utf-8")
    val_blob = json.dumps(_canon(payload, include_meta=False), separators=(",", ":"), sort_keys=False).encode("utf-8")
    return hashlib.sha256(full_blob).hexdigest(), hashlib.sha256(val_blob).hexdigest()


def run_focusing_fixtures() -> dict:
    import focusing_intervals as fi

    out = {}
    out["sym"] = fi.analytic_focusing_family_symbolic()

    old_iv = mp.iv.dps
    try:
        mp.iv.dps = 60
        out["lin"] = fi.taylor_exp_integral_real_iv(
            mp.iv.mpf("0.7"), mp.iv.mpf("1.3"), mp.iv.mpf(0), mp.iv.mpf(0), N=140, R=2
        )
        out["cauchy"] = fi._cauchy_tail_interval(mp.iv.mpf(2), 11, R=2)
        out["real_cubic"] = fi.taylor_exp_integral_real_iv(
            mp.iv.mpf("0.2"), mp.iv.mpf("0.3"), mp.iv.mpf("0.4"), mp.iv.mpf("0.1"), N=40, R=2
        )
        out["cplx_cubic"] = fi.taylor_exp_integral_complex_iv(
            mp.iv.mpc("0.2", "0.1"),
            mp.iv.mpc("0.3", "0.2"),
            mp.iv.mpc("0.4", "-0.1"),
            mp.iv.mpc("0.0", "0.15"),
            N=40,
            R=2,
        )
        mp.iv.dps = 15
        fifth_iv = mp.iv.mpf(1) / mp.iv.mpf(5)
        out["fifth_lo_hi"] = (fi._iv_lo_exact(fifth_iv), fi._iv_hi_exact(fifth_iv))
        mp.iv.dps = 60
        z0, z1 = mp.iv.mpf(0), mp.iv.mpf(1)
        out["step6_taylor"] = (
            fi.taylor_exp_integral_real_iv(z0, z0, z1, z0, N=40, R=2),
            fi.taylor_exp_integral_complex_iv(z0, z0, z1, z0, N=40, R=2),
            fi.taylor_exp_integral_real_iv(z0, z0, z0, z1, N=40, R=2),
            fi.taylor_exp_integral_complex_iv(z0, z0, z0, z1, N=40, R=2),
            fi.taylor_exp_integral_real_iv(z0, z0, z1, z0, N=32, R=4),
            fi.taylor_exp_integral_complex_iv(z0, z0, z1, z0, N=32, R=4),
        )
    finally:
        mp.iv.dps = old_iv

    out["to_exact_half"] = fi._to_exact_iv(0.5)
    out["iv_np64"] = fi.block_eigenvalues_iv(np.int64(128), np.int64(0), dps=60, N0=240, Nrot=80)
    out["gl_np64"] = fi.block_eigenvalues_gl(np.int64(128), np.int64(0), order=48)
    out["cc"] = fi.cross_check_iv_vs_gl()
    out["zero_rot_iv"] = fi.block_eigenvalues_iv(128, 0, dps=60, N0=240, Nrot=80, zero_rotation=True)
    out["zero_rot_gl"] = fi.block_eigenvalues_gl(128, 0, order=48, zero_rotation=True)
    out["blk_gl"] = [(fi._block_matrix_gl(128, d_c), fi.block_eigenvalues_gl(128, d_c, order=48)) for d_c in (0.0, 1.5, 2.0)]
    out["analytic_128"] = [
        (fi.analytic_excess_bounds(n_b, d_b, beta=4, gamma=1, dps=55), fi.analytic_lam_min_bounds(n_b, d_b, beta=4, gamma=1, dps=55))
        for n_b, d_b in ((128, Fraction(0)), (128, Fraction(3, 2)), (128, Fraction(2)))
    ]
    bad_caps = []
    for bad_cap in (1, 4, 6, 13, True):
        try:
            fi.certify_rank_65_vs_infinity(cap=bad_cap)
            bad_caps.append(("NO_ERROR", ""))
        except Exception as exc:
            bad_caps.append((type(exc).__name__, str(exc)))
    out["bad_caps"] = bad_caps
    out["rank65"] = fi.certify_rank_65_vs_infinity()
    out["analytic_150_default_dps"] = fi.analytic_excess_bounds(150, 0, beta=4, gamma=1)
    out["pert"] = fi.perturbation_stability_witnesses()
    return out


def run_phase_fixtures() -> dict:
    import phase_regulators_and_rim as pr

    out = {}
    rim = pr.fixed_area_rim_defect_and_moyal_symbolic()
    out["rim"] = rim
    s = rim["symbols"]
    x_s, px_s, Q_s, P_s, hbar_s = s["x_s"], s["px_s"], s["Q_s"], s["P_s"], s["hbar"]
    out["moyal_default"] = pr.moyal_star_product(rim["moyal_f_indep"], rim["moyal_g_indep"], x_s, px_s, Q_s, P_s, hbar_s)
    out["moyal_lin"] = (
        pr.moyal_star_product(Q_s, P_s, x_s, px_s, Q_s, P_s, hbar_s, max_order=2),
        pr.moyal_star_product(P_s, Q_s, x_s, px_s, Q_s, P_s, hbar_s, max_order=2),
        pr.moyal_star_product(x_s, px_s, x_s, px_s, Q_s, P_s, hbar_s, max_order=2),
        pr.moyal_star_product(px_s, x_s, x_s, px_s, Q_s, P_s, hbar_s, max_order=2),
    )
    out["moyal_trunc"] = [
        (
            pr.moyal_star_product(rim["moyal_f_indep"], rim["moyal_g_indep"], x_s, px_s, Q_s, P_s, hbar_s, max_order=k),
            pr.moyal_star_product(rim["moyal_f_dep"], rim["moyal_g_dep"], x_s, px_s, Q_s, P_s, hbar_s, max_order=k),
        )
        for k in (1, 2, 3)
    ]
    out["xi"] = pr.sister_mode_xi_k_analysis()
    out["rep"] = pr.replica_compression_and_cycle_bound()
    probe_vec = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
    out["shift"] = (pr.shift_fourier_zero_padded(probe_vec, 2), pr.shift_fourier_zero_padded(probe_vec, -2))
    out["reg"] = pr.resolvent_tail_circle_regulator()
    out["gau"] = pr.gaussian_probe_lattice_uniform_bound()
    out["neg"] = pr.regulator_negative_controls()
    out["nf"] = pr.non_fibrewise_extension_counterexample(N_x=12, N_y=40)
    out["cdf_96"] = pr.cdf_phase_plateau_and_bessel(N_states=16, quad_order=96)
    out["cdf_94"] = pr.cdf_phase_plateau_and_bessel(N_states=16, quad_order=94)
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--module", choices=["focusing_intervals.py", "phase_regulators_and_rim.py"], required=True)
    args = parser.parse_args()
    payload = run_focusing_fixtures() if args.module == "focusing_intervals.py" else run_phase_fixtures()
    full_h, val_h = _hash_payload(payload)
    print(json.dumps({"full": full_h, "val": val_h}))


if __name__ == "__main__":
    main()
```
