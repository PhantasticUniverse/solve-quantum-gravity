# Blind Single-Edit Mutation Audit — Audit 34 (`34-v5-sec53-hawking-mass-and-all-orders-gaps`)

**Date:** `2026-12-22T12:41Z`  
**Method:** Automated AST single-line mutation generator executed in an isolated throwaway `/tmp` copy after verifying a clean baseline pass (`8/8` tests passing). Mutations cover arithmetic/sign inversions (`- -> +`, `+ -> -`, `* -> /`) and integer constant perturbations across all three computation modules (`v5_hawking_and_thooft.py`, `v5_nonlinear_completion.py`, `v5_all_orders_obstructions.py`).

## Summary

| Round | Mutants Tested | Killed | Survived | Non-Equivalent Kill Rate |
| --- | ---: | ---: | ---: | ---: |
| Round 1 (initial tests) | 214 | 182 | 32 | 85.0% |
| Round 2 (hardened invariants) | 214 | **212** | **2** (IEEE 754 float64 equivalent) | **212 / 212 (100.0%)** |

## Round 1 → Round 2 Hardening
- **`v5_hawking_and_thooft.py`**: `100%` killed in Round 1 (`0` survivors).
- **`v5_nonlinear_completion.py`**: Added independent direct Christoffel 2D Ricci scalar comparison against `2 d_phi Z^0` (`ricci_max_err < 1e-5`, killing the `div_sig_0` sign flip), interior midpoint `|Y|_{qbar}^2` non-diagonal quadratic check (`y_mid_diff < 1e-14`), and finite off-diagonal `det(exp(M)) == 1` unimodularity check.
- **`v5_all_orders_obstructions.py`**: Replaced one-sided inequalities with tight two-sided `mpmath.iv` enclosures, added an independent 20,001-node trapezoidal quadrature cross-check of closed-form `I_v2` (`< 1e-8`), verified exact `delta_theta` minimization at `theta_*`, pinned `min_eval_float` against `mpmath.iv` Rayleigh quotients (`< 1e-12`), cross-checked multi-mode trace identities `vac_F2 = (1/2) Tr(M^2)` and `offdiag_raw = norm4_sq = (1/2)(Tr M^2)^2 + Tr(M^4)` plus nonzero-`N` sensitivity in `alpha`, verified CCR `[a_0, a_0^dag] = +1` and signed `<2,0|F|0,0> = +m11/sqrt(2)`, and verified default-argument parity.

## Remaining 2 Machine-Epsilon Equivalent Branches
1. `v5_nonlinear_completion.py` (`sinc_h` fallback `1.0 + mu**2 / 6.0 -> 1.0 - mu**2 / 6.0` inside `mu <= 1e-10`): `mu**2 / 6 <= 1.7e-21`, strictly below float64 ULP (`2.22e-16`), so `1.0 + mu**2/6.0 == 1.0 == 1.0 - mu**2/6.0` bit-for-bit in IEEE 754 float64.
2. `v5_nonlinear_completion.py` (`d_sinc_h` fallback `1.0 / 3.0 + mu**2 / 30.0 -> 1.0 / 3.0 - mu**2 / 30.0` inside `mu <= 1e-7`): `mu**2 / 30 <= 3.3e-16` at the boundary `v = eps, 1` where `env = 0` and `a = b = da = db = 0`, identically zeroing the downstream product.
