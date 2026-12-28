# Deterministic Single-Edit AST Mutation Audit — Audit 43 (`43-j05-compact-bergman-swap-defect-and-antiwick`)

- **Date:** `2026-12-28T01:10Z`
- **Scope:** Single-edit AST mutation sweep over frozen `compact_and_bergman_audit.py` and `gluing_and_antiwick_audit.py` against `test_compact_and_bergman_audit.py` and `test_gluing_and_antiwick_audit.py`.
- **Method:** Fully deterministic pre-order AST traversal sorted by `(line, col, path, kind, desc)` with zero randomness, executed strictly in isolated throwaway copies under an out-of-repo scratch directory with `PYTHONDONTWRITEBYTECODE=1`, `-W error`, and single-threaded BLAS (`OPENBLAS_NUM_THREADS=1`, `OMP_NUM_THREADS=1`, `VECLIB_MAXIMUM_THREADS=1`, `MKL_NUM_THREADS=1`, `NUMEXPR_NUM_THREADS=1`). Baseline passed `8/8` (`0` warnings) before mutating; every mutant passed `ast.parse` (`0/2,739` parse errors). Each mutant ran fast-fail on its primary exercising witness followed by full-module confirmation before any `SURVIVED` verdict.
- **Timeouts & strictly additive test-hardening pass:** The initial sweep (`30s` per-mutant timeout) flagged `8` timeouts; retesting all `8` uncontended at `120s` resolved `7` as runtime failures and left `1` genuine `>120s` SymPy hang (`C0908`, zero false timeout kills; note that timeout counts are environment-dependent). Following strictly additive assertions added to `test_compact_and_bergman_audit.py` and `test_gluing_and_antiwick_audit.py` (zero helper edits; zero existing assertions weakened), all `558` initial survivors were retested directly under `pytest -W error -q --tb=short --no-header -x` (`120s` timeout), killing `315` additional mutants (`315` assertion-killed, `0` exception-killed) and leaving `243` confirmed survivors.
- **Epistemic discipline (no speculative equivalence partition):** Because universal program equivalence across arbitrary untested inputs is undecidable and fixture parity cannot certify general equivalence, this audit reports **only machine-verified empirical outcomes**: (1) exact deterministic kill/hang/survival counts, (2) exact programmatic per-function spans and `ast.unparse` edits, and (3) observed lossless canonical-hash parity (`bit-same` / `meta-diff` / `val-diff`) produced by the verbatim embedded `probe_parity.py` script strictly on the registered test fixtures. **All remaining survivors are conservatively treated as uneliminated (potentially non-equivalent) mutants.**

## Empirical Summary

| Module | Total Mutants | Test-Failure Killed | Genuine `>120s` Hangs | Total Killed | Raw Kill Rate | Survivors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `compact_and_bergman_audit.py` | 1780 | 1611 | 1 | 1612 | 90.56% | 168 |
| `gluing_and_antiwick_audit.py` | 959 | 884 | 0 | 884 | 92.18% | 75 |
| **Total** | **2739** | **2495** | **1** | **2496** | **91.13%** | **243** |

### Observed Fixture Parity of Surviving Mutants (Machine-Probed via Embedded `probe_parity.py`; Not Universal Equivalence)

Every confirmed surviving mutant was probed in an isolated subprocess by the verbatim `probe_parity.py` script embedded below, exercising all registered helper invocations from both test suites and comparing lossless canonical SHA-256 hashes (exact `mpmath` `_mpf_`/`_mpi_` binary tuples, IEEE-754 `float.hex()`, NumPy raw bytes, and SymPy `srepr` with and without `.assumptions0` metadata; `0` probe errors). **Caution:** `bit-same` means only that serialized outputs matched on the exercised fixture inputs; it does **not** certify equivalence on untested inputs (such as overridden default parameters, precision headroom, or unexercised branches).

| Observed Fixture Parity | Definition (Strictly on Exercised Test Fixtures) | `compact_and_bergman_audit.py` | `gluing_and_antiwick_audit.py` | Total |
| --- | --- | ---: | ---: | ---: |
| `bit-same` | Identical lossless canonical hash on exercised fixtures (NOT a proof of universal equivalence) | 110 | 60 | **170** |
| `meta-diff` | Identical algebraic/numerical values; differing returned SymPy `.assumptions0` metadata | 0 | 0 | **0** |
| `val-diff` | Observably different numerical/string outputs still passing registered assertions | 58 | 15 | **73** |
| **Sum** | **All uneliminated survivors (conservatively treated as potentially non-equivalent)** | **168** | **75** | **243** |

### Representative Mutants Killed by Strictly Additive Test-Hardening Pass (`315` Total: `315` Assertion-Killed, `0` Exception-Killed)

Tightening one-sided bounds into portable two-sided reference brackets, pinning exact symbolic commutators and rational POVM powers, adding low-precision `1/5` outward-containment checks on `gluing_and_antiwick_audit._iv_lo`/`_iv_hi`, bounding `trunc_tail_ub` tightly from above, and pinning `K = 160` crossover diagnostics eliminated `315` former survivors without modifying helper code. Representative kills include:

| ID | Function | Location | Kind | Exact AST Edit | Outcome |
| --- | --- | --- | --- | --- | --- |
| `C1316` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:608:35` | `BinOp` | `num / den ==> num * den` | `ASSERT` |
| `C1335` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:621:32` | `BinOp` | `R_iv ** 4 ==> R_iv * 4` | `ASSERT` |
| `C1343` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:622:39` | `BinOp` | `ratio_iv / delta_cut_iv ** 2 ==> ratio_iv * delta_cut_iv ** 2` | `ASSERT` |
| `C1673` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:712:16` | `BinOp` | `_to_exact_iv(Fraction(61, 240)) + _to_exact_iv(Fraction(1, 16)) * _to_exact_iv(m + 1) / _to_exact_iv(m + 5) ==> _to_exact_iv(Fraction(61, 240)) - _to_exact_iv(Fraction(1, 16)) * _to_exact_iv(m + 1) / _to_exact_iv(m + 5)` | `ASSERT` |
| `C1779` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:751:38` | `BinOp` | `num_p / den_p ==> num_p * den_p` | `ASSERT` |
| `G0001` | `_iv_lo` | `gluing_and_antiwick_audit.py:39:11` | `BinOp` | `max(mp.mp.prec, mp.iv.prec, x_iv._mpi_[0][3], x_iv._mpi_[1][3]) + 16 ==> max(mp.mp.prec, mp.iv.prec, x_iv._mpi_[0][3], x_iv._mpi_[1][3]) - 16` | `ASSERT` |
| `G0011` | `_iv_hi` | `gluing_and_antiwick_audit.py:46:11` | `BinOp` | `max(mp.mp.prec, mp.iv.prec, x_iv._mpi_[0][3], x_iv._mpi_[1][3]) + 16 ==> max(mp.mp.prec, mp.iv.prec, x_iv._mpi_[0][3], x_iv._mpi_[1][3]) - 16` | `ASSERT` |
| `G0234` | `open_convergent_closed_divergent_step_witness` | `gluing_and_antiwick_audit.py:151:31` | `BinOp` | `np.pi ** 2 / 8.0 - np.sum(1.0 / ms_odd_upto ** 2) ==> np.pi ** 2 / 8.0 + np.sum(1.0 / ms_odd_upto ** 2)` | `ASSERT` |
| `G0247` | `open_convergent_closed_divergent_step_witness` | `gluing_and_antiwick_audit.py:152:24` | `BinOp` | `2.0 * rk * ((1.0 - c) ** 2 / np.pi ** 2) * omitted_inv_sq ==> 2.0 * rk * ((1.0 - c) ** 2 / np.pi ** 2) / omitted_inv_sq` | `ASSERT` |
| `G0556` | `pure_rational_povm_jensen_reversal` | `gluing_and_antiwick_audit.py:333:30` | `BinOp` | `Tf ** 2 * D2 - D2 * Tf ** 2 ==> Tf ** 2 * D2 + D2 * Tf ** 2` | `ASSERT` |
| `G0639` | `pure_rational_povm_jensen_reversal` | `gluing_and_antiwick_audit.py:352:53` | `BinOp` | `M ** p ==> M * p` | `ASSERT` |
| `G0651` | `pure_rational_povm_jensen_reversal` | `gluing_and_antiwick_audit.py:362:24` | `BinOp` | `mp.iv.mpf(1) + mp.iv.mpf(4) * mp.iv.exp(c_iv * mp.iv.mpf(4)) ==> mp.iv.mpf(1) - mp.iv.mpf(4) * mp.iv.exp(c_iv * mp.iv.mpf(4))` | `ASSERT` |
| `G0662` | `pure_rational_povm_jensen_reversal` | `gluing_and_antiwick_audit.py:365:23` | `BinOp` | `(mp.iv.mpf(61) + sqrt_disc) / mp.iv.mpf(18) ==> (mp.iv.mpf(61) + sqrt_disc) * mp.iv.mpf(18)` | `ASSERT` |
| `G0855` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:498:23` | `Compare` | `err > s34_lemma2_max_err ==> err <= s34_lemma2_max_err` | `ASSERT` |
| `G0857` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:502:29` | `BinOp` | `A4[0, j4] ** 2 ==> A4[0, j4] * 2` | `ASSERT` |
| `G0949` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:543:16` | `AugAssign` | `tau_tot += eps_iv * dt * (f0 + f1) ==> tau_tot -= eps_iv * dt * (f0 + f1)` | `ASSERT` |

### Non-Exhaustive Spot-Audit of Remaining `val-diff` Survivors (`15` of `73`)

Because all remaining survivors are conservatively treated as uneliminated, the table below highlights representative `val-diff` survivors whose perturbed numerical outputs still fell inside portable tolerances or non-pinning invariants (every single survivor appears in the complete inventory below):

| ID | Function | Location | Exact AST Edit | Observed Fixture Parity |
| --- | --- | --- | --- | --- |
| `C0125` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:107:13` | `0.5 ==> 1.0` | val-diff |
| `C0177` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:119:15` | `np.sqrt(0.85) * np.exp(1j * 0.7 * x_all) ==> np.sqrt(0.85) / np.exp(1j * 0.7 * x_all)` | val-diff |
| `C0180` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:119:38` | `1j * 0.7 * x_all ==> 1j * 0.7 / x_all` | val-diff |
| `C0181` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:119:38` | `1j * 0.7 ==> 1j / 0.7` | val-diff |
| `C0182` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:119:43` | `0.7 ==> 0.35` | val-diff |
| `C0183` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:119:43` | `0.7 ==> 1.4` | val-diff |
| `C0184` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:120:15` | `np.sqrt(0.15) * np.exp(-1j * 1.1 * x_all) ==> np.sqrt(0.15) / np.exp(-1j * 1.1 * x_all)` | val-diff |
| `C0187` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:120:38` | `-1j * 1.1 * x_all ==> -1j * 1.1 / x_all` | val-diff |
| `C0188` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:120:38` | `-1j * 1.1 ==> -1j / 1.1` | val-diff |
| `C0189` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:120:38` | `-1j ==> +1j` | val-diff |
| `C0190` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:120:44` | `1.1 ==> 0.55` | val-diff |
| `C0191` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:120:44` | `1.1 ==> 2.2` | val-diff |
| `C0227` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:141:24` | `np.abs(B0_int * p0_int[k] - ph_int[k] * (B0_int * psi0_int)) ** 2 + np.abs(B1_int * p1_int[k] - ph_int[k] * (B1_int * psi1_int)) ** 2 ==> np.abs(B0_int * p0_int[k] - ph_int[k] * (B0_int * psi0_int)) ** 2 - np.abs(B1_int * p1_int[k] - ph_int[k] * (B1_int * psi1_int)) ** 2` | val-diff |
| `C0234` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:141:88` | `2 ==> 3` | val-diff |
| `C0241` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:142:90` | `2 ==> 3` | val-diff |

## Programmatic Per-Function Mutation Breakdown

Computed programmatically from each top-level `ast.FunctionDef` exact `[lineno, end_lineno]` span (verified to sum identically to `1780` and `959`).

| Module | Function (`span`) | Killed / Total | Survivors | `bit-same` | `meta-diff` | `val-diff` |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `compact_and_bergman_audit.py` | `_to_exact_iv` (`L37–L50`) | `2/2` (100.0%) | `0` | `0` | `0` | `0` |
| `compact_and_bergman_audit.py` | `_iv_lo` (`L53–L57`) | `4/10` (40.0%) | `6` | `6` | `0` | `0` |
| `compact_and_bergman_audit.py` | `_iv_hi` (`L60–L64`) | `4/10` (40.0%) | `6` | `6` | `0` | `0` |
| `compact_and_bergman_audit.py` | `compact_fibrewise_cdf_and_simplex` (`L72–L276`) | `450/502` (89.6%) | `52` | `18` | `0` | `34` |
| `compact_and_bergman_audit.py` | `compact_support_weyl_probe_lattices` (`L279–L448`) | `371/382` (97.1%) | `11` | `5` | `0` | `6` |
| `compact_and_bergman_audit.py` | `weighted_bergman_symbolic` (`L456–L553`) | `325/354` (91.8%) | `29` | `29` | `0` | `0` |
| `compact_and_bergman_audit.py` | `bergman_boundary_dichotomy_certified` (`L556–L779`) | `456/520` (87.7%) | `64` | `46` | `0` | `18` |
| `gluing_and_antiwick_audit.py` | `_iv_lo` (`L37–L41`) | `4/10` (40.0%) | `6` | `6` | `0` | `0` |
| `gluing_and_antiwick_audit.py` | `_iv_hi` (`L44–L48`) | `4/10` (40.0%) | `6` | `6` | `0` | `0` |
| `gluing_and_antiwick_audit.py` | `closed_cut_swap_and_cycle_symbolic` (`L56–L123`) | `126/133` (94.7%) | `7` | `7` | `0` | `0` |
| `gluing_and_antiwick_audit.py` | `open_convergent_closed_divergent_step_witness` (`L126–L295`) | `335/347` (96.5%) | `12` | `4` | `0` | `8` |
| `gluing_and_antiwick_audit.py` | `pure_rational_povm_jensen_reversal` (`L303–L393`) | `196/200` (98.0%) | `4` | `4` | `0` | `0` |
| `gluing_and_antiwick_audit.py` | `_phi_of_sqrt` (`L396–L399`) | `6/6` (100.0%) | `0` | `0` | `0` | `0` |
| `gluing_and_antiwick_audit.py` | `s32_s34_antiwick_tail_crossover_check` (`L402–L570`) | `213/253` (84.2%) | `40` | `33` | `0` | `7` |

## Genuine `>120s` SymPy Hangs (`1`)

The mutant below exceeded both the `30s` initial timeout and the uncontended `120s` retest timeout due to symbolic integration/simplification explosion in SymPy:

| ID | Function | Location | Kind | Exact AST Edit |
| --- | --- | --- | --- | --- |
| `C0908` | `weighted_bergman_symbolic` | `compact_and_bergman_audit.py:467:45` | `BoolConst` | `True ==> False` |

## Complete Deterministic Survivor Inventory (`243`)

Every column below is machine-extracted (`ast.unparse(orig) ==> ast.unparse(mut)` plus isolated subprocess lossless canonical-hash fixture parity from `probe_parity.py`). No speculative semantic equivalence or hand-written rationale is asserted.

| ID | Function | Location | Kind | Exact AST Edit | Observed Fixture Parity |
| --- | --- | --- | --- | --- | --- |
| `C0004` | `_iv_lo` | `compact_and_bergman_audit.py:55:50` | `NumConst` | `0 ==> 1` | bit-same |
| `C0005` | `_iv_lo` | `compact_and_bergman_audit.py:55:53` | `NumConst` | `3 ==> 2` | bit-same |
| `C0007` | `_iv_lo` | `compact_and_bergman_audit.py:55:68` | `NumConst` | `1 ==> 0` | bit-same |
| `C0009` | `_iv_lo` | `compact_and_bergman_audit.py:55:71` | `NumConst` | `3 ==> 2` | bit-same |
| `C0011` | `_iv_lo` | `compact_and_bergman_audit.py:55:77` | `NumConst` | `16 ==> 15` | bit-same |
| `C0012` | `_iv_lo` | `compact_and_bergman_audit.py:55:77` | `NumConst` | `16 ==> 17` | bit-same |
| `C0014` | `_iv_hi` | `compact_and_bergman_audit.py:62:50` | `NumConst` | `0 ==> 1` | bit-same |
| `C0015` | `_iv_hi` | `compact_and_bergman_audit.py:62:53` | `NumConst` | `3 ==> 2` | bit-same |
| `C0017` | `_iv_hi` | `compact_and_bergman_audit.py:62:68` | `NumConst` | `1 ==> 0` | bit-same |
| `C0019` | `_iv_hi` | `compact_and_bergman_audit.py:62:71` | `NumConst` | `3 ==> 2` | bit-same |
| `C0021` | `_iv_hi` | `compact_and_bergman_audit.py:62:77` | `NumConst` | `16 ==> 15` | bit-same |
| `C0022` | `_iv_hi` | `compact_and_bergman_audit.py:62:77` | `NumConst` | `16 ==> 17` | bit-same |
| `C0023` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:73:20` | `NumConst` | `12 ==> 11` | bit-same |
| `C0024` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:73:20` | `NumConst` | `12 ==> 13` | bit-same |
| `C0025` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:74:22` | `NumConst` | `80 ==> 79` | bit-same |
| `C0026` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:74:22` | `NumConst` | `80 ==> 81` | bit-same |
| `C0027` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:85:32` | `BoolConst` | `True ==> False` | bit-same |
| `C0070` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:97:28` | `BinOp` | `2 * sp.pi * sp.I ==> 2 * sp.pi / sp.I` | bit-same |
| `C0082` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:98:28` | `BinOp` | `2 * sp.pi * sp.I ==> 2 * sp.pi / sp.I` | bit-same |
| `C0125` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:107:13` | `NumConst` | `0.5 ==> 1.0` | val-diff |
| `C0177` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:119:15` | `BinOp` | `np.sqrt(0.85) * np.exp(1j * 0.7 * x_all) ==> np.sqrt(0.85) / np.exp(1j * 0.7 * x_all)` | val-diff |
| `C0180` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:119:38` | `BinOp` | `1j * 0.7 * x_all ==> 1j * 0.7 / x_all` | val-diff |
| `C0181` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:119:38` | `BinOp` | `1j * 0.7 ==> 1j / 0.7` | val-diff |
| `C0182` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:119:43` | `NumConst` | `0.7 ==> 0.35` | val-diff |
| `C0183` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:119:43` | `NumConst` | `0.7 ==> 1.4` | val-diff |
| `C0184` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:120:15` | `BinOp` | `np.sqrt(0.15) * np.exp(-1j * 1.1 * x_all) ==> np.sqrt(0.15) / np.exp(-1j * 1.1 * x_all)` | val-diff |
| `C0187` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:120:38` | `BinOp` | `-1j * 1.1 * x_all ==> -1j * 1.1 / x_all` | val-diff |
| `C0188` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:120:38` | `BinOp` | `-1j * 1.1 ==> -1j / 1.1` | val-diff |
| `C0189` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:120:38` | `UnaryOp` | `-1j ==> +1j` | val-diff |
| `C0190` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:120:44` | `NumConst` | `1.1 ==> 0.55` | val-diff |
| `C0191` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:120:44` | `NumConst` | `1.1 ==> 2.2` | val-diff |
| `C0192` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:121:34` | `BinOp` | `wt_all * (np.abs(psi0_int) ** 2 + np.abs(psi1_int) ** 2) ==> wt_all / (np.abs(psi0_int) ** 2 + np.abs(psi1_int) ** 2)` | bit-same |
| `C0227` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:141:24` | `BinOp` | `np.abs(B0_int * p0_int[k] - ph_int[k] * (B0_int * psi0_int)) ** 2 + np.abs(B1_int * p1_int[k] - ph_int[k] * (B1_int * psi1_int)) ** 2 ==> np.abs(B0_int * p0_int[k] - ph_int[k] * (B0_int * psi0_int)) ** 2 - np.abs(B1_int * p1_int[k] - ph_int[k] * (B1_int * psi1_int)) ** 2` | val-diff |
| `C0234` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:141:88` | `NumConst` | `2 ==> 3` | val-diff |
| `C0241` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:142:90` | `NumConst` | `2 ==> 3` | val-diff |
| `C0262` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:155:42` | `BoolConst` | `True ==> False` | bit-same |
| `C0319` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:172:65` | `NumConst` | `1 ==> 0` | bit-same |
| `C0320` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:172:65` | `NumConst` | `1 ==> 2` | bit-same |
| `C0321` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:172:89` | `NumConst` | `0 ==> 1` | bit-same |
| `C0383` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:196:11` | `BinOp` | `np.sqrt(0.85) * np.exp(1j * (u1_g - u2_g)) ==> np.sqrt(0.85) / np.exp(1j * (u1_g - u2_g))` | val-diff |
| `C0386` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:196:34` | `BinOp` | `1j * (u1_g - u2_g) ==> 1j / (u1_g - u2_g)` | val-diff |
| `C0387` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:196:40` | `BinOp` | `u1_g - u2_g ==> u1_g + u2_g` | val-diff |
| `C0388` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:197:11` | `BinOp` | `np.sqrt(0.15) * np.exp(-1j * (2.0 * u1_g + u3_g)) ==> np.sqrt(0.15) / np.exp(-1j * (2.0 * u1_g + u3_g))` | val-diff |
| `C0391` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:197:34` | `BinOp` | `-1j * (2.0 * u1_g + u3_g) ==> -1j / (2.0 * u1_g + u3_g)` | val-diff |
| `C0392` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:197:34` | `UnaryOp` | `-1j ==> +1j` | val-diff |
| `C0393` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:197:41` | `BinOp` | `2.0 * u1_g + u3_g ==> 2.0 * u1_g - u3_g` | val-diff |
| `C0394` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:197:41` | `BinOp` | `2.0 * u1_g ==> 2.0 / u1_g` | val-diff |
| `C0395` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:197:41` | `NumConst` | `2.0 ==> 1.0` | val-diff |
| `C0396` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:197:41` | `NumConst` | `2.0 ==> 4.0` | val-diff |
| `C0397` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:198:30` | `BinOp` | `W_grid * (np.abs(psi0) ** 2 + np.abs(psi1) ** 2) ==> W_grid / (np.abs(psi0) ** 2 + np.abs(psi1) ** 2)` | bit-same |
| `C0405` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:200:10` | `BinOp` | `1.0 - (1.0 - u1_g) ** 2 ==> 1.0 + (1.0 - u1_g) ** 2` | val-diff |
| `C0406` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:200:10` | `NumConst` | `1.0 ==> 0.5` | val-diff |
| `C0407` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:200:10` | `NumConst` | `1.0 ==> 2.0` | val-diff |
| `C0422` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:205:73` | `NumConst` | `1 ==> 2` | bit-same |
| `C0426` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:206:73` | `NumConst` | `1 ==> 2` | bit-same |
| `C0447` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:219:24` | `BinOp` | `np.abs(B0 * probes0[k_idx] - phases[k_idx] * (B0 * psi0)) ** 2 + np.abs(B1 * probes1[k_idx] - phases[k_idx] * (B1 * psi1)) ** 2 ==> np.abs(B0 * probes0[k_idx] - phases[k_idx] * (B0 * psi0)) ** 2 - np.abs(B1 * probes1[k_idx] - phases[k_idx] * (B1 * psi1)) ** 2` | val-diff |
| `C0454` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:219:85` | `NumConst` | `2 ==> 3` | val-diff |
| `C0461` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:220:87` | `NumConst` | `2 ==> 3` | val-diff |
| `C0502` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:236:23` | `NumConst` | `0.0 ==> 1.0` | val-diff |
| `C0504` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:236:28` | `NumConst` | `0.6 ==> 1.2` | val-diff |
| `C0508` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:239:20` | `BinOp` | `w_atom[None, None, :] * np.exp(2j * np.pi * diff_a[:, :, None] * f_atom[None, None, :]) ==> w_atom[None, None, :] / np.exp(2j * np.pi * diff_a[:, :, None] * f_atom[None, None, :])` | val-diff |
| `C0514` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:241:54` | `NumConst` | `1e-10 ==> 2e-10` | bit-same |
| `C0515` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:241:54` | `NumConst` | `1e-10 ==> 5e-11` | bit-same |
| `C0521` | `compact_fibrewise_cdf_and_simplex` | `compact_and_bergman_audit.py:273:62` | `NumConst` | `4 ==> 3` | bit-same |
| `C0675` | `compact_support_weyl_probe_lattices` | `compact_and_bergman_audit.py:333:12` | `NumConst` | `2.5 ==> 1.25` | bit-same |
| `C0676` | `compact_support_weyl_probe_lattices` | `compact_and_bergman_audit.py:333:12` | `NumConst` | `2.5 ==> 5.0` | bit-same |
| `C0687` | `compact_support_weyl_probe_lattices` | `compact_and_bergman_audit.py:337:45` | `NumConst` | `120 ==> 119` | val-diff |
| `C0688` | `compact_support_weyl_probe_lattices` | `compact_and_bergman_audit.py:337:45` | `NumConst` | `120 ==> 121` | val-diff |
| `C0694` | `compact_support_weyl_probe_lattices` | `compact_and_bergman_audit.py:338:28` | `BinOp` | `1.0 - zg ==> 1.0 + zg` | val-diff |
| `C0701` | `compact_support_weyl_probe_lattices` | `compact_and_bergman_audit.py:339:27` | `BinOp` | `1.0 + zg ==> 1.0 - zg` | val-diff |
| `C0713` | `compact_support_weyl_probe_lattices` | `compact_and_bergman_audit.py:346:18` | `NumConst` | `2.0 ==> 4.0` | bit-same |
| `C0730` | `compact_support_weyl_probe_lattices` | `compact_and_bergman_audit.py:354:56` | `NumConst` | `2.0 ==> 1.0` | bit-same |
| `C0732` | `compact_support_weyl_probe_lattices` | `compact_and_bergman_audit.py:354:73` | `NumConst` | `2 ==> 1` | val-diff |
| `C0733` | `compact_support_weyl_probe_lattices` | `compact_and_bergman_audit.py:354:73` | `NumConst` | `2 ==> 3` | val-diff |
| `C0894` | `compact_support_weyl_probe_lattices` | `compact_and_bergman_audit.py:419:12` | `BinOp` | `np.sin(M_num * xi_v) / (M_num * xi_v) + 0.5j * (1.0 - np.cos(M_num * xi_v)) / (M_num * xi_v) ==> np.sin(M_num * xi_v) / (M_num * xi_v) - 0.5j * (1.0 - np.cos(M_num * xi_v)) / (M_num * xi_v)` | bit-same |
| `C0951` | `weighted_bergman_symbolic` | `compact_and_bergman_audit.py:478:32` | `BoolConst` | `True ==> False` | bit-same |
| `C0952` | `weighted_bergman_symbolic` | `compact_and_bergman_audit.py:479:69` | `BoolConst` | `True ==> False` | bit-same |
| `C0956` | `weighted_bergman_symbolic` | `compact_and_bergman_audit.py:480:47` | `NumConst` | `1 ==> 0` | bit-same |
| `C0957` | `weighted_bergman_symbolic` | `compact_and_bergman_audit.py:480:47` | `NumConst` | `1 ==> 2` | bit-same |
| `C0967` | `weighted_bergman_symbolic` | `compact_and_bergman_audit.py:480:104` | `NumConst` | `7 ==> 8` | bit-same |
| `C0968` | `weighted_bergman_symbolic` | `compact_and_bergman_audit.py:483:18` | `NumConst` | `0 ==> 1` | bit-same |
| `C0969` | `weighted_bergman_symbolic` | `compact_and_bergman_audit.py:483:21` | `NumConst` | `1 ==> 0` | bit-same |
| `C0970` | `weighted_bergman_symbolic` | `compact_and_bergman_audit.py:483:21` | `NumConst` | `1 ==> 2` | bit-same |
| `C0971` | `weighted_bergman_symbolic` | `compact_and_bergman_audit.py:483:24` | `NumConst` | `2 ==> 1` | bit-same |
| `C0972` | `weighted_bergman_symbolic` | `compact_and_bergman_audit.py:483:24` | `NumConst` | `2 ==> 3` | bit-same |
| `C0973` | `weighted_bergman_symbolic` | `compact_and_bergman_audit.py:483:27` | `NumConst` | `3 ==> 2` | bit-same |
| `C0974` | `weighted_bergman_symbolic` | `compact_and_bergman_audit.py:483:27` | `NumConst` | `3 ==> 4` | bit-same |
| `C0975` | `weighted_bergman_symbolic` | `compact_and_bergman_audit.py:483:30` | `NumConst` | `4 ==> 3` | bit-same |
| `C1080` | `weighted_bergman_symbolic` | `compact_and_bergman_audit.py:507:36` | `BoolConst` | `True ==> False` | bit-same |
| `C1092` | `weighted_bergman_symbolic` | `compact_and_bergman_audit.py:509:11` | `BinOp` | `sp.integrate(sp.exp(-sp.I * phi_p) * sp.sin(phi_p) ** 2, (phi_p, 0, 2 * sp.pi)) / (2 * sp.pi) ==> sp.integrate(sp.exp(-sp.I * phi_p) * sp.sin(phi_p) ** 2, (phi_p, 0, 2 * sp.pi)) * (2 * sp.pi)` | bit-same |
| `C1095` | `weighted_bergman_symbolic` | `compact_and_bergman_audit.py:509:31` | `UnaryOp` | `-sp.I ==> +sp.I` | bit-same |
| `C1103` | `weighted_bergman_symbolic` | `compact_and_bergman_audit.py:509:94` | `BinOp` | `2 * sp.pi ==> 2 / sp.pi` | bit-same |
| `C1104` | `weighted_bergman_symbolic` | `compact_and_bergman_audit.py:509:94` | `NumConst` | `2 ==> 1` | bit-same |
| `C1105` | `weighted_bergman_symbolic` | `compact_and_bergman_audit.py:509:94` | `NumConst` | `2 ==> 3` | bit-same |
| `C1109` | `weighted_bergman_symbolic` | `compact_and_bergman_audit.py:510:31` | `BinOp` | `-2 * sp.I ==> -2 / sp.I` | bit-same |
| `C1110` | `weighted_bergman_symbolic` | `compact_and_bergman_audit.py:510:31` | `UnaryOp` | `-2 ==> +2` | bit-same |
| `C1123` | `weighted_bergman_symbolic` | `compact_and_bergman_audit.py:514:18` | `NumConst` | `0 ==> 1` | bit-same |
| `C1124` | `weighted_bergman_symbolic` | `compact_and_bergman_audit.py:514:21` | `NumConst` | `1 ==> 0` | bit-same |
| `C1125` | `weighted_bergman_symbolic` | `compact_and_bergman_audit.py:514:21` | `NumConst` | `1 ==> 2` | bit-same |
| `C1126` | `weighted_bergman_symbolic` | `compact_and_bergman_audit.py:514:24` | `NumConst` | `2 ==> 1` | bit-same |
| `C1127` | `weighted_bergman_symbolic` | `compact_and_bergman_audit.py:514:24` | `NumConst` | `2 ==> 3` | bit-same |
| `C1194` | `weighted_bergman_symbolic` | `compact_and_bergman_audit.py:530:48` | `BoolConst` | `True ==> False` | bit-same |
| `C1195` | `weighted_bergman_symbolic` | `compact_and_bergman_audit.py:531:40` | `BoolConst` | `True ==> False` | bit-same |
| `C1227` | `weighted_bergman_symbolic` | `compact_and_bergman_audit.py:538:35` | `BoolConst` | `True ==> False` | bit-same |
| `C1261` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:556:52` | `NumConst` | `60 ==> 59` | bit-same |
| `C1262` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:556:52` | `NumConst` | `60 ==> 61` | bit-same |
| `C1318` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:609:19` | `Compare` | `_iv_hi(row_off) > _iv_hi(off_diag_sum_max_iv) ==> _iv_hi(row_off) >= _iv_hi(off_diag_sum_max_iv)` | bit-same |
| `C1321` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:619:27` | `BinOp` | `(mp.iv.mpf(1) - rho_v ** 2) / rho_v ==> (mp.iv.mpf(1) - rho_v ** 2) * rho_v` | val-diff |
| `C1351` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:625:19` | `Compare` | `_iv_hi(res_iv) > _iv_hi(max_res_ub_iv) ==> _iv_hi(res_iv) >= _iv_hi(max_res_ub_iv)` | bit-same |
| `C1375` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:643:67` | `NumConst` | `50 ==> 49` | bit-same |
| `C1376` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:643:67` | `NumConst` | `50 ==> 51` | bit-same |
| `C1379` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:644:52` | `Compare` | `x <= 3.5 ==> x < 3.5` | bit-same |
| `C1411` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:647:67` | `NumConst` | `100 ==> 101` | bit-same |
| `C1412` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:647:67` | `NumConst` | `100 ==> 99` | bit-same |
| `C1420` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:649:41` | `BinOp` | `(5.0 - 2.0) / (6.0 - 5.0) ==> (5.0 - 2.0) * (6.0 - 5.0)` | bit-same |
| `C1436` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:650:31` | `BinOp` | `2.0 * 3.5 / (6.0 - 5.0) ==> 2.0 * 3.5 * (6.0 - 5.0)` | bit-same |
| `C1459` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:656:31` | `NumConst` | `160 ==> 159` | bit-same |
| `C1460` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:656:31` | `NumConst` | `160 ==> 161` | bit-same |
| `C1535` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:670:29` | `NumConst` | `5 ==> 4` | bit-same |
| `C1537` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:670:34` | `BinOp` | `_to_exact_iv(16) / _to_exact_iv(m + 5) ==> _to_exact_iv(16) * _to_exact_iv(m + 5)` | bit-same |
| `C1538` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:670:47` | `NumConst` | `16 ==> 15` | bit-same |
| `C1539` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:670:47` | `NumConst` | `16 ==> 17` | bit-same |
| `C1541` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:670:70` | `NumConst` | `5 ==> 4` | bit-same |
| `C1542` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:670:70` | `NumConst` | `5 ==> 6` | bit-same |
| `C1543` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:670:88` | `NumConst` | `40 ==> 39` | bit-same |
| `C1544` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:670:88` | `NumConst` | `40 ==> 41` | bit-same |
| `C1545` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:672:37` | `Compare` | `_iv_hi(x) < mp.mpf(5) ==> _iv_hi(x) <= mp.mpf(5)` | bit-same |
| `C1548` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:672:56` | `NumConst` | `5 ==> 6` | bit-same |
| `C1551` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:675:29` | `NumConst` | `5 ==> 6` | bit-same |
| `C1552` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:675:34` | `BinOp` | `_to_exact_iv(16) / _to_exact_iv(m + 5) ==> _to_exact_iv(16) * _to_exact_iv(m + 5)` | bit-same |
| `C1553` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:675:47` | `NumConst` | `16 ==> 15` | bit-same |
| `C1554` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:675:47` | `NumConst` | `16 ==> 17` | bit-same |
| `C1556` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:675:70` | `NumConst` | `5 ==> 4` | bit-same |
| `C1557` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:675:70` | `NumConst` | `5 ==> 6` | bit-same |
| `C1558` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:675:88` | `NumConst` | `40 ==> 39` | bit-same |
| `C1559` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:675:88` | `NumConst` | `40 ==> 41` | bit-same |
| `C1561` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:677:37` | `Compare` | `_iv_lo(x) > mp.mpf(5) ==> _iv_lo(x) >= mp.mpf(5)` | bit-same |
| `C1562` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:677:56` | `NumConst` | `5 ==> 4` | bit-same |
| `C1584` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:684:31` | `NumConst` | `30 ==> 29` | bit-same |
| `C1585` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:684:31` | `NumConst` | `30 ==> 31` | bit-same |
| `C1588` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:686:59` | `Compare` | `_iv_lo(x) <= mp.mpf(5) ==> _iv_lo(x) < mp.mpf(5)` | bit-same |
| `C1612` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:698:38` | `BinOp` | `R_num ** 2 ==> R_num * 2` | bit-same |
| `C1625` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:699:23` | `UnaryOp` | `-(R_num ** 2 / 4.0) ==> +(R_num ** 2 / 4.0)` | val-diff |
| `C1627` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:699:25` | `BinOp` | `R_num ** 2 ==> R_num * 2` | bit-same |
| `C1661` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:704:24` | `BinOp` | `np.diag(diag) + np.diag(off2, 2) + np.diag(off2, -2) ==> np.diag(diag) + np.diag(off2, 2) - np.diag(off2, -2)` | val-diff |
| `C1662` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:704:24` | `BinOp` | `np.diag(diag) + np.diag(off2, 2) ==> np.diag(diag) - np.diag(off2, 2)` | bit-same |
| `C1668` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:706:50` | `NumConst` | `0 ==> 1` | val-diff |
| `C1669` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:707:48` | `Compare` | `evals <= 1.0 ==> evals < 1.0` | bit-same |
| `C1710` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:725:42` | `NumConst` | `3 ==> 2` | val-diff |
| `C1711` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:725:42` | `NumConst` | `3 ==> 4` | val-diff |
| `C1712` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:725:45` | `NumConst` | `0 ==> 1` | val-diff |
| `C1725` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:735:59` | `NumConst` | `48 ==> 47` | val-diff |
| `C1726` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:735:59` | `NumConst` | `48 ==> 49` | val-diff |
| `C1736` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:737:21` | `BinOp` | `0.5 * b_f ==> 0.5 / b_f` | val-diff |
| `C1737` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:737:21` | `NumConst` | `0.5 ==> 0.25` | bit-same |
| `C1738` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:737:21` | `NumConst` | `0.5 ==> 1.0` | bit-same |
| `C1740` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:738:19` | `NumConst` | `96 ==> 95` | val-diff |
| `C1741` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:738:19` | `NumConst` | `96 ==> 97` | val-diff |
| `C1745` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:739:39` | `NumConst` | `2.0 ==> 4.0` | val-diff |
| `C1747` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:740:18` | `BinOp` | `2.0 * np.pi / n_th ==> 2.0 * np.pi * n_th` | val-diff |
| `C1748` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:740:18` | `BinOp` | `2.0 * np.pi ==> 2.0 / np.pi` | val-diff |
| `C1749` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:740:18` | `NumConst` | `2.0 ==> 1.0` | bit-same |
| `C1750` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:740:18` | `NumConst` | `2.0 ==> 4.0` | bit-same |
| `C1751` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:742:20` | `BinOp` | `wt_rad[:, None] * dth ==> wt_rad[:, None] / dth` | val-diff |
| `C1752` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:743:19` | `BinOp` | `np.sqrt(S_ag) * np.exp(1j * TH_ag) ==> np.sqrt(S_ag) / np.exp(1j * TH_ag)` | val-diff |
| `C1758` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:745:24` | `NumConst` | `0.5 ==> 0.25` | bit-same |
| `C1759` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:745:24` | `NumConst` | `0.5 ==> 1.0` | bit-same |
| `C1760` | `bergman_boundary_dichotomy_certified` | `compact_and_bergman_audit.py:745:31` | `BinOp` | `1.0 + z_ag / math.sqrt(b_f) ==> 1.0 - z_ag / math.sqrt(b_f)` | val-diff |
| `G0002` | `_iv_lo` | `gluing_and_antiwick_audit.py:39:50` | `NumConst` | `0 ==> 1` | bit-same |
| `G0003` | `_iv_lo` | `gluing_and_antiwick_audit.py:39:53` | `NumConst` | `3 ==> 2` | bit-same |
| `G0005` | `_iv_lo` | `gluing_and_antiwick_audit.py:39:68` | `NumConst` | `1 ==> 0` | bit-same |
| `G0007` | `_iv_lo` | `gluing_and_antiwick_audit.py:39:71` | `NumConst` | `3 ==> 2` | bit-same |
| `G0009` | `_iv_lo` | `gluing_and_antiwick_audit.py:39:77` | `NumConst` | `16 ==> 15` | bit-same |
| `G0010` | `_iv_lo` | `gluing_and_antiwick_audit.py:39:77` | `NumConst` | `16 ==> 17` | bit-same |
| `G0012` | `_iv_hi` | `gluing_and_antiwick_audit.py:46:50` | `NumConst` | `0 ==> 1` | bit-same |
| `G0013` | `_iv_hi` | `gluing_and_antiwick_audit.py:46:53` | `NumConst` | `3 ==> 2` | bit-same |
| `G0015` | `_iv_hi` | `gluing_and_antiwick_audit.py:46:68` | `NumConst` | `1 ==> 0` | bit-same |
| `G0017` | `_iv_hi` | `gluing_and_antiwick_audit.py:46:71` | `NumConst` | `3 ==> 2` | bit-same |
| `G0019` | `_iv_hi` | `gluing_and_antiwick_audit.py:46:77` | `NumConst` | `16 ==> 15` | bit-same |
| `G0020` | `_iv_hi` | `gluing_and_antiwick_audit.py:46:77` | `NumConst` | `16 ==> 17` | bit-same |
| `G0021` | `closed_cut_swap_and_cycle_symbolic` | `gluing_and_antiwick_audit.py:68:78` | `BoolConst` | `True ==> False` | bit-same |
| `G0022` | `closed_cut_swap_and_cycle_symbolic` | `gluing_and_antiwick_audit.py:70:16` | `NumConst` | `1 ==> 0` | bit-same |
| `G0024` | `closed_cut_swap_and_cycle_symbolic` | `gluing_and_antiwick_audit.py:70:19` | `NumConst` | `1 ==> 0` | bit-same |
| `G0026` | `closed_cut_swap_and_cycle_symbolic` | `gluing_and_antiwick_audit.py:70:22` | `NumConst` | `0 ==> 1` | bit-same |
| `G0039` | `closed_cut_swap_and_cycle_symbolic` | `gluing_and_antiwick_audit.py:77:19` | `NumConst` | `3 ==> 2` | bit-same |
| `G0041` | `closed_cut_swap_and_cycle_symbolic` | `gluing_and_antiwick_audit.py:78:23` | `NumConst` | `3 ==> 2` | bit-same |
| `G0092` | `closed_cut_swap_and_cycle_symbolic` | `gluing_and_antiwick_audit.py:99:36` | `BoolConst` | `True ==> False` | bit-same |
| `G0156` | `open_convergent_closed_divergent_step_witness` | `gluing_and_antiwick_audit.py:134:12` | `NumConst` | `2048 ==> 2047` | val-diff |
| `G0157` | `open_convergent_closed_divergent_step_witness` | `gluing_and_antiwick_audit.py:134:12` | `NumConst` | `2048 ==> 2049` | val-diff |
| `G0186` | `open_convergent_closed_divergent_step_witness` | `gluing_and_antiwick_audit.py:141:43` | `NumConst` | `2 ==> 1` | val-diff |
| `G0187` | `open_convergent_closed_divergent_step_witness` | `gluing_and_antiwick_audit.py:141:43` | `NumConst` | `2 ==> 3` | bit-same |
| `G0229` | `open_convergent_closed_divergent_step_witness` | `gluing_and_antiwick_audit.py:150:35` | `BinOp` | `m_cut + 1 ==> m_cut - 1` | val-diff |
| `G0230` | `open_convergent_closed_divergent_step_witness` | `gluing_and_antiwick_audit.py:150:43` | `NumConst` | `1 ==> 0` | bit-same |
| `G0231` | `open_convergent_closed_divergent_step_witness` | `gluing_and_antiwick_audit.py:150:43` | `NumConst` | `1 ==> 2` | val-diff |
| `G0296` | `open_convergent_closed_divergent_step_witness` | `gluing_and_antiwick_audit.py:164:11` | `Compare` | `N == 32 ==> N != 32` | bit-same |
| `G0396` | `open_convergent_closed_divergent_step_witness` | `gluing_and_antiwick_audit.py:213:14` | `BinOp` | `0.1 * idx_op + 1.0 ==> 0.1 * idx_op - 1.0` | val-diff |
| `G0446` | `open_convergent_closed_divergent_step_witness` | `gluing_and_antiwick_audit.py:250:11` | `NumConst` | `80 ==> 79` | val-diff |
| `G0447` | `open_convergent_closed_divergent_step_witness` | `gluing_and_antiwick_audit.py:250:11` | `NumConst` | `80 ==> 81` | val-diff |
| `G0464` | `open_convergent_closed_divergent_step_witness` | `gluing_and_antiwick_audit.py:255:30` | `NumConst` | `1 ==> 2` | bit-same |
| `G0642` | `pure_rational_povm_jensen_reversal` | `gluing_and_antiwick_audit.py:358:24` | `NumConst` | `60 ==> 59` | bit-same |
| `G0643` | `pure_rational_povm_jensen_reversal` | `gluing_and_antiwick_audit.py:358:24` | `NumConst` | `60 ==> 61` | bit-same |
| `G0644` | `pure_rational_povm_jensen_reversal` | `gluing_and_antiwick_audit.py:359:24` | `NumConst` | `60 ==> 59` | bit-same |
| `G0645` | `pure_rational_povm_jensen_reversal` | `gluing_and_antiwick_audit.py:359:24` | `NumConst` | `60 ==> 61` | bit-same |
| `G0707` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:402:51` | `NumConst` | `160 ==> 159` | bit-same |
| `G0708` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:402:51` | `NumConst` | `160 ==> 161` | bit-same |
| `G0709` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:402:67` | `NumConst` | `45 ==> 44` | bit-same |
| `G0710` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:402:67` | `NumConst` | `45 ==> 46` | bit-same |
| `G0711` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:425:20` | `NumConst` | `24 ==> 23` | bit-same |
| `G0712` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:425:20` | `NumConst` | `24 ==> 25` | bit-same |
| `G0713` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:426:22` | `BinOp` | `K_chk // 2 + 1 ==> K_chk // 2 - 1` | bit-same |
| `G0715` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:426:31` | `NumConst` | `2 ==> 1` | bit-same |
| `G0716` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:426:31` | `NumConst` | `2 ==> 3` | bit-same |
| `G0717` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:426:35` | `NumConst` | `1 ==> 0` | bit-same |
| `G0718` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:426:35` | `NumConst` | `1 ==> 2` | bit-same |
| `G0720` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:430:20` | `NumConst` | `2 ==> 1` | bit-same |
| `G0721` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:430:20` | `NumConst` | `2 ==> 3` | bit-same |
| `G0722` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:431:21` | `BinOp` | `mp.mpf(K_chk) / 2 ==> mp.mpf(K_chk) * 2` | bit-same |
| `G0723` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:431:37` | `NumConst` | `2 ==> 1` | bit-same |
| `G0724` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:431:37` | `NumConst` | `2 ==> 3` | bit-same |
| `G0725` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:431:42` | `Compare` | `n == K_chk ==> n != K_chk` | val-diff |
| `G0726` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:431:58` | `BinOp` | `mp.mpf(n) + mp.mpf('0.5') ==> mp.mpf(n) - mp.mpf('0.5')` | bit-same |
| `G0731` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:434:25` | `NumConst` | `1 ==> 2` | bit-same |
| `G0732` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:435:25` | `BinOp` | `mp.sqrt(mp.mpf((n + 1) * (n + 2))) / 2 ==> mp.sqrt(mp.mpf((n + 1) * (n + 2))) * 2` | bit-same |
| `G0733` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:435:40` | `BinOp` | `(n + 1) * (n + 2) ==> (n + 1) / (n + 2)` | bit-same |
| `G0734` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:435:41` | `BinOp` | `n + 1 ==> n - 1` | bit-same |
| `G0735` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:435:45` | `NumConst` | `1 ==> 0` | bit-same |
| `G0736` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:435:45` | `NumConst` | `1 ==> 2` | bit-same |
| `G0737` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:435:51` | `BinOp` | `n + 2 ==> n - 2` | bit-same |
| `G0738` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:435:55` | `NumConst` | `2 ==> 1` | bit-same |
| `G0739` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:435:55` | `NumConst` | `2 ==> 3` | bit-same |
| `G0740` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:435:62` | `NumConst` | `2 ==> 1` | bit-same |
| `G0741` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:435:62` | `NumConst` | `2 ==> 3` | bit-same |
| `G0762` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:442:45` | `BinOp` | `a - b ==> a + b` | bit-same |
| `G0770` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:456:20` | `BinOp` | `a - b ==> a + b` | bit-same |
| `G0819` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:486:28` | `NumConst` | `11 ==> 10` | val-diff |
| `G0820` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:486:28` | `NumConst` | `11 ==> 12` | val-diff |
| `G0824` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:488:32` | `NumConst` | `11 ==> 10` | val-diff |
| `G0825` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:488:32` | `NumConst` | `11 ==> 12` | val-diff |
| `G0856` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:498:23` | `Compare` | `err > s34_lemma2_max_err ==> err >= s34_lemma2_max_err` | bit-same |
| `G0877` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:511:55` | `Compare` | `w_j > 0 ==> w_j >= 0` | bit-same |
| `G0887` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:521:45` | `Compare` | `neg_ln_w < gauss_exp ==> neg_ln_w <= gauss_exp` | bit-same |
| `G0911` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:533:20` | `NumConst` | `200 ==> 199` | val-diff |
| `G0912` | `s32_s34_antiwick_tail_crossover_check` | `gluing_and_antiwick_audit.py:533:20` | `NumConst` | `200 ==> 201` | val-diff |

## Verbatim Fixture Parity Prober (`probe_parity.py`)

```python
#!/usr/bin/env python3
"""Lossless canonical SHA-256 fixture parity prober for Audit 43 surviving mutants.

Strictly measures observed output parity (`bit-same` / `meta-diff` / `val-diff`)
on the registered test fixtures; does NOT claim universal semantic equivalence.
"""

from __future__ import annotations

import argparse
from fractions import Fraction
import hashlib
import json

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
        return [
            "mpc",
            [int(rs), int(rman), int(rexp), int(rbc)],
            [int(is_), int(iman), int(iexp), int(ibc)],
        ]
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
            (
                (repr(k), _canon(k, include_meta=include_meta), _canon(v, include_meta=include_meta))
                for k, v in obj.items()
            ),
            key=lambda kv: kv[0],
        )
        return ["dict", [[k_c, v_c] for _, k_c, v_c in items]]
    if isinstance(obj, tuple):
        return ["tuple", [_canon(x, include_meta=include_meta) for x in obj]]
    if isinstance(obj, list):
        return ["list", [_canon(x, include_meta=include_meta) for x in obj]]
    return ["repr", type(obj).__name__, repr(obj)]


def _hash_payload(payload) -> tuple[str, str]:
    full_blob = json.dumps(_canon(payload, include_meta=True), separators=(",", ":")).encode("utf-8")
    val_blob = json.dumps(_canon(payload, include_meta=False), separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(full_blob).hexdigest(), hashlib.sha256(val_blob).hexdigest()


def run_compact_fixtures() -> dict:
    import compact_and_bergman_audit as cb

    out = {}
    out["cdf_80"] = cb.compact_fibrewise_cdf_and_simplex(N_states=12, quad_order=80)
    out["cdf_78"] = cb.compact_fibrewise_cdf_and_simplex(N_states=12, quad_order=78)
    out["lattices"] = cb.compact_support_weyl_probe_lattices()
    out["bergman_sym"] = cb.weighted_bergman_symbolic()
    old_iv = mp.iv.dps
    try:
        with mp.workdps(15):
            mp.iv.dps = 15
            x5 = cb._to_exact_iv(Fraction(1, 5))
            out["fifth_lo_hi"] = (cb._iv_lo(x5), cb._iv_hi(x5))
        with mp.workdps(40):
            mp.iv.dps = 40
            out["exact_inputs"] = (
                cb._iv_lo(cb._to_exact_iv(np.int64(7))),
                cb._iv_hi(cb._to_exact_iv(0.25)),
                cb._iv_lo(cb._to_exact_iv(mp.mpf("1.5"))),
            )
    finally:
        mp.iv.dps = old_iv
    bad = []
    for bad_in in (True, "bad"):
        try:
            cb._to_exact_iv(bad_in)  # type: ignore[arg-type]
            bad.append(("NO_ERROR", ""))
        except Exception as exc:
            bad.append((type(exc).__name__, str(exc)))
    out["bad_inputs"] = bad
    out["bergman_cert"] = cb.bergman_boundary_dichotomy_certified(dps=60)
    return out


def run_gluing_fixtures() -> dict:
    import gluing_and_antiwick_audit as ga

    out = {}
    out["swap_sym"] = ga.closed_cut_swap_and_cycle_symbolic()
    out["step_wit"] = ga.open_convergent_closed_divergent_step_witness()
    old_iv = mp.iv.dps
    try:
        with mp.workdps(15):
            mp.iv.dps = 15
            x5 = mp.iv.mpf(1) / mp.iv.mpf(5)
            out["fifth_lo_hi"] = (ga._iv_lo(x5), ga._iv_hi(x5))
    finally:
        mp.iv.dps = old_iv
    out["povm"] = ga.pure_rational_povm_jensen_reversal()
    out["s32_s34"] = ga.s32_s34_antiwick_tail_crossover_check(K=160, dps=45)
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--module",
        choices=["compact_and_bergman_audit.py", "gluing_and_antiwick_audit.py"],
        required=True,
    )
    args = parser.parse_args()
    payload = run_compact_fixtures() if args.module == "compact_and_bergman_audit.py" else run_gluing_fixtures()
    full_h, val_h = _hash_payload(payload)
    print(json.dumps({"full": full_h, "val": val_h}))


if __name__ == "__main__":
    main()
```
