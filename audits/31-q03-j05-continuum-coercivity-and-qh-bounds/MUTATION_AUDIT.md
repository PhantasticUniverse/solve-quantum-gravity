# Mutation audit

This blind fault-injection catalogue contains **93 single-edit trials** across all four mathematical helper modules of Audit 31 (`certified_linalg.py`, `continuum_coercivity.py`, `strong_gpi_and_pincer.py`, and `clock_obstructions.py`). Each entry gives a unique literal search-and-replacement pair numbered sequentially within its module:

- **L01–L23 (`certified_linalg.py`, 23 edits):** exact-rational $LDL^\top$ pivot and subdiagonal elimination signs, reconstruction bound, Bareiss denominator exponent and zero-pivot trailing fill, determinant cross-check, `min_pivot` selector, Sylvester negative-index sign counter, outward-rounded `mpmath.iv` Cholesky diagonal/off-diagonal elimination and symmetrization, rational Frobenius-ball off-diagonal multiplicity and lower-shift sign, Theorem I.1 Schur-complement penalty and shift sign, order-4 `TaylorIV` multiplication, `sin`/`cos` ODE sign, `artanh` leading factor, 5th-order quadrature `h^3/12` and Lagrange remainder `h^5/80` weights, Ozaki `int64` overflow guard threshold and base recombination exponent, and the `J05` pincer dual bound sign.
- **C01–C24 (`continuum_coercivity.py`, 24 edits):** Gibbs–Jensen Liouville length, Audit 27 transit time $\tau_{1/2}$, Liouville coordinate $v = \operatorname{sech}^2$, area density $\rho = v^2$, symplectic antisymmetry sign, Parseval cross-coupling piece $\beta_{W,1}$, analytic tail floor, Rayleigh–Ritz upper bound factor; `v4` Sec. 5.3 eigenvalue $t_j^2$, completed-square mass coefficient $1/9$, Ageev App. D scalar factorization parameter $c = (m-3)/2$, exact Volterra inverse kernel factor and Hilbert–Schmidt norm $C_{\mathrm{inv}}(\epsilon)$, both endpoint mass constants ($1/36$ and $1/(4 C_{\mathrm{inv}}^2)$), Liouville length $8(1/\epsilon - 1)$, rescaled symplectic antisymmetry sign; exact-rational Bernstein binomial denominator, completed-square kinetic factor $-1/8$, and Rayleigh kinetic factor $8\delta$; Romero `P06` `_sinc_pi_iv` alternating sign, unfiltered logarithmic lower-bound slope, filtered tail floor $1 - \kappa - \|(\widetilde{B}_\eta)_{TT}\|$, and Bogoliubov vacuum-shift factor $1/2$.
- **G01–G22 (`strong_gpi_and_pincer.py`, 22 edits):** Ouimet–Greaves orthant-branch gradient sign, Jacobian matrix $M$ weight term, orthogonal matrix $U$ subset determinant square root, and pointwise Jensen exponent sign; exact-rational Hafnian recursion factor, odd double factorial loop range, and Rényi-$D_2$ squared excess; Nabeya Euler transformation exponent and positive-series parameter $p_1$; exponential focusing symmetric matrix factor $2$, diagonal product factor $2$, and Hadamard ratio orientation; Cor. 5 diagonal variance $\pi^2/8$, off-diagonal covariance $\frac{1}{2}\arcsin^2(\rho)$, and symmetry factor $2$; Audit 25 `J05` pincer numerator; `v4`/Ageev Weyl 4D $\zeta(4) = \pi^4/90$, normal-ordered entropy exponent, zero-point integral lower-bound prefactor, and exact partial-sum factor $1/2$; `J05` pincer energy budget and dark-defect numerator.
- **O01–O24 (`clock_obstructions.py`, 24 edits):** Ageev subcritical parameter $\gamma = \hbar^2\alpha\beta$, core window upper edge $1/\alpha$, oscillator gap floor, Fourier-sector polynomial floor $r^2/4$, Bazley–Fox Gram matrix $G$, Fourier cross-term $H_{\mathrm{tot}}$, diagonal $A_0$ slope, Hermite matrix prefactor, optimized Gaussian upper bound, critical cutoff leading factor $4/\sqrt{\pi}$, and supercritical cutoff radius $R$; glue-point pure-step slope ratio, diagonal integral $D_k$, pairing integral $|P_k|$, and squeezed-state discriminant factor; compact single-jump $D_k$ polynomial coefficient, $P_k$ prefactor, and asymptotic slope; smooth $C_c^2$ Fewster–Eveson QEI floor $-\frac{64}{105\pi}$ and smooth-ramp floor $-\frac{1}{16\pi\delta}$; Longo modular-difference operator sign, Weyl residual for $B$, positive-sum variance factor for $M_{e^\theta}$, and exact bump expectation constant $\frac{4\pi^2(e-1)}{1+4\pi^2}$.

## Defects & Weak Assertions Caught During Blind Mutation

Running blind fault injection exposed **13 weak test assertions** and **1 real factor-of-2 diagnostic bug**, all of which were fixed before locking the suite:

1. **Factor-of-2 diagnostic bug in `certify_v4_qj_continuum_symplectic_gap` (`C15`):** Mutating the general-endpoint mass constant $c_j = t_j^2 / (4 C_{\mathrm{inv}}^2)$ survived because no test checked `analytic_floor_iv` quantitatively; verifying the exact AM–GM bound $(\frac{1}{8} v^2 |h'|^2 + c_j |g|^2) \ge \sqrt{c_j / 2}\, v^2 |h' g|$ revealed an extraneous factor of $2$ in the diagnostic field `analytic_floor_iv` (the Schur-complement proof itself was unaffected). Both `continuum_coercivity.py` and `PROOF.md` were corrected to $\sqrt{c_j/2}$ ($1/6$ at $j = 2$, fixed endpoint) and locked with tight assertions in both endpoint regimes.
2. **Tight resolved-block negative control (`C14`, `C07`, `C23`):** Inflating $c_j$ or flipping signs in tail floors (`tau_tail`) originally survived because tests checked only passing thresholds or extreme tail failures. Added exact quantitative assertions on `tau_tail_lower` and a tight resolved-block negative control at $j = 2, \nu = 1.65$ (where $\tau_{\mathrm{tail}} > 0.6$ yet the finite Schur block rejects).
3. **Independent Parseval cross-check of `beta_W` (`C06`):** Halving the first Parseval cross-coupling piece $\beta_{W,1}$ made the bound optimistically tighter and survived an upper-cap-only check; added an independent 120-node Gauss–Legendre Parseval check verifying `beta_W_upper` against $\beta_{W,1} + \beta_{W,2}$ within $2\times 10^{-3}$.
4. **Signed `P06` pairing kernel asymmetry (`C21`):** Flipping the alternating sign of `_sinc_pi_iv(k)` merely swapped the `minus` and `plus` coercivity certificates; added direct sign/value checks on `_sinc_pi_iv(1..6)` and verified the strict pivot ordering `minus_cert.min_pivot < plus_cert.min_pivot`.
5. **Exact zero-leading-minor Bareiss guard (`L05`):** Added a $3\times 3$ matrix with zero second leading minor (`[[1,1,0],[1,1,1],[0,1,1]]`) to verify trailing zero fill.
6. **Signed Ouimet–Greaves Jensen exponent (`G04`):** Flipping $-\frac{1}{2} \to +\frac{1}{2}$ in $\sum_b w_b \exp(-\frac{1}{2} d_b^\top(I-R)d_b)$ still exceeded $1$ by Jensen's inequality; added an exact closed-form 4-branch analytical verification at $R = [[1, 1/2],[1/2, 1]], c = (1/2, 1/2), y = (1, 1)$ (golden-ratio antisymmetric branches, $J(y) = \frac{27}{40}e^{1/18} + \frac{1}{8}e^{1/2} + \frac{1}{5}e^{-1/2}$).
7. **Exact Rényi-$D_2$ rational formula (`G07`), upper integral bound on $E_{\mathrm{vac}}(N)$ (`G20`), Fourier-sector polynomial floor (`O04`), and asymmetric Gaussian upper bound (`O09`):** Upgraded loose positivity/inequality checks to exact rational/interval cross-checks against independent closed forms.
8. **Catalogue hygiene (`L07`, `O17`):** Two initially drafted edits were replaced to keep every trial non-equivalent and strictly assertion-killed: `all_pivots_pos` in `certify_rational_spd` is mathematically redundant with `all_minors_pos` (replaced by `min_pivot`: `min(D) -> max(D)`), and doubling `P_c_iv` in `glue_jump_compact_weight_squeezed_iv` exceeded $D_k/2$ and raised `mpmath.ComplexResult` (replaced by halving `P_c_iv`, which produces a clean assertion kill).

## Reproducible Mutation Replay

Run the block below from the repository root with the project's Python audit environment active. It copies the suite into isolated temporary directories, verifies a clean baseline first, enforces a 120-second timeout per trial, checks pairwise AST distinctness across all 93 mutated programs, and accepts a kill **only** on a failing test assertion (`returncode == 1` with `assert`, `AssertionError`, or `Failed: DID NOT RAISE`).

```json
{
  "certified_linalg": [
    ["pivot = A[j][j] - sum(L[j][k] * L[j][k] * D[k] for k in range(j))", "pivot = A[j][j] + sum(L[j][k] * L[j][k] * D[k] for k in range(j))"],
    ["numer = A[i][j] - sum(L[i][k] * L[j][k] * D[k] for k in range(j))", "numer = A[i][j] + sum(L[i][k] * L[j][k] * D[k] for k in range(j))"],
    ["for k in range(min(i, j) + 1)", "for k in range(min(i, j))"],
    ["minors.append(Fraction(pivot, denom ** (k + 1)))", "minors.append(Fraction(pivot, denom ** k))"],
    ["minors.append(Fraction(0))", "minors.append(Fraction(1))"],
    ["det_from_pivots *= d", "det_from_pivots += d"],
    ["\"min_pivot\": min(D),", "\"min_pivot\": max(D),"],
    ["n_neg = sum(1 for d in D if d < 0)", "n_neg = sum(1 for d in D if d > 0)"],
    ["s = s - L[i][k] * L[i][k]", "s = s + L[i][k] * L[i][k]"],
    ["off = off - L[j][k] * L[i][k]", "off = off + L[j][k] * L[i][k]"],
    ["off = (A[j][i] + A[i][j]) / 2", "off = (A[j][i] + A[i][j])"],
    ["mult = 1 if i == j else 2", "mult = 1"],
    ["S_mid[i][j] - (delta if i == j else Fraction(0))", "S_mid[i][j] + (delta if i == j else Fraction(0))"],
    ["schur_penalty_iv = (beta_hi * beta_hi) / margin_lo", "schur_penalty_iv = beta_hi / margin_lo"],
    ["mp.iv.mpf(A_RR_iv[i][j]) - (total_shift_iv if i == j else mp.iv.mpf(0))", "mp.iv.mpf(A_RR_iv[i][j]) + (total_shift_iv if i == j else mp.iv.mpf(0))"],
    ["a0 * b2 + a1 * b1 + a2 * b0,", "a0 * b2 + 2 * a1 * b1 + a2 * b0,"],
    ["c1 = -u1 * s0", "c1 = u1 * s0"],
    ["val0 = mp.iv.log((1 + u0) / (1 - u0)) / 2", "val0 = mp.iv.log((1 + u0) / (1 - u0))"],
    ["h3_12 = (h ** 3) / 12", "h3_12 = (h ** 3) / 24"],
    ["h5_80 = (h ** 5) / 80", "h5_80 = (h ** 5) / 160"],
    ["if rows * max_abs * max_abs >= int64_max:", "if rows * max_abs >= int64_max:"],
    ["weight = base ** (p + q)", "weight = base ** (p * q)"],
    ["pincer_bound = multiplier * alpha - tr_minus", "pincer_bound = multiplier * alpha + tr_minus"]
  ],
  "continuum_coercivity": [
    ["return 2 * a * mp.iv.log((1 + a) / (1 - a)) / 2", "return 2 * a * mp.iv.log((1 + a) / (1 - a))"],
    ["tau_q = 2 * om - Fraction(2, 3) * om * om", "tau_q = 2 * om - Fraction(1, 3) * om * om"],
    ["v = TaylorIV.const(1) / (cosh_w * cosh_w)", "v = TaylorIV.const(1) / cosh_w"],
    ["rho = v * v\n        theta1 = u * pi_iv", "rho = v\n        theta1 = u * pi_iv"],
    ["A_RR[i][j] = (inv_mpi[j] * CS[i][j] - inv_mpi[i] * CS[j][i]) / 2", "A_RR[i][j] = (inv_mpi[j] * CS[i][j] + inv_mpi[i] * CS[j][i]) / 2"],
    ["beta_w1 = (L / (2 * (N0 + 1) * pi_iv)) * mp.iv.sqrt(tail_cs_sum_hi)", "beta_w1 = (L / (4 * (N0 + 1) * pi_iv)) * mp.iv.sqrt(tail_cs_sum_hi)"],
    ["tau_tail = mp.iv.mpf(1) - nu_iv * L / ((N0 + 1) * mp.iv.pi)", "tau_tail = mp.iv.mpf(1) + nu_iv * L / ((N0 + 1) * mp.iv.pi)"],
    ["nu_upper_iv = (norm_u2 + norm_v2) / (2 * abs_pair)", "nu_upper_iv = (norm_u2 + norm_v2) / abs_pair"],
    ["return Fraction((j - 1) * (j + 2), 2)", "return Fraction((j - 1) * (j + 1), 2)"],
    ["sp.Rational(1, 9) * (Zp + sp.Rational(3, 2) * Z) ** 2", "sp.Rational(1, 4) * (Zp + sp.Rational(3, 2) * Z) ** 2"],
    ["c = (m_s - 3) / 2", "c = (m_s - 1) / 2"],
    ["h_rec = g_poly + 2 * sp.integrate(g_poly.subs(v, w) / w, (w, eps_s, v))", "h_rec = g_poly + sp.integrate(g_poly.subs(v, w) / w, (w, eps_s, v))"],
    ["return mp.iv.mpf(1) + 2 * mp.iv.sqrt(hs_sq)", "return mp.iv.mpf(1) + mp.iv.sqrt(hs_sq)"],
    ["c_j = tj2_iv / mp.iv.mpf(36)", "c_j = tj2_iv / mp.iv.mpf(18)"],
    ["c_j = tj2_iv / (4 * c_inv * c_inv)", "c_j = tj2_iv / (2 * c_inv * c_inv)"],
    ["L_q = 8 * (Fraction(1) / eps - Fraction(1))", "L_q = 4 * (Fraction(1) / eps - Fraction(1))"],
    ["A_RR[i][j] = (inv_mpi[j] * CS[i][j] - inv_mpi[i] * CS[j][i]) / (2 * d_R[i] * d_R[j])", "A_RR[i][j] = (inv_mpi[j] * CS[i][j] + inv_mpi[i] * CS[j][i]) / (2 * d_R[i] * d_R[j])"],
    ["out[j] += ck * Fraction(math.comb(j, k), denom)", "out[j] += ck * Fraction(math.comb(j, k), denom + 1)"],
    ["_poly_scale(Qpp, -Fraction(1, 8) * inv_delta2),", "_poly_scale(Qpp, -Fraction(1, 4) * inv_delta2),"],
    ["a_val = _poly_integrate_01(kin_poly) / (8 * delta) + pot_const * delta * _poly_integrate_01(pot_poly)", "a_val = _poly_integrate_01(kin_poly) / (4 * delta) + pot_const * delta * _poly_integrate_01(pot_poly)"],
    ["sign = mp.iv.mpf(1) if (k % 4 == 1) else mp.iv.mpf(-1)", "sign = mp.iv.mpf(-1) if (k % 4 == 1) else mp.iv.mpf(1)"],
    ["log_lower = (2 * gp2 / pi2) * mp.iv.log(mp.iv.mpf(2 * M + 5) / mp.iv.mpf(5))", "log_lower = (4 * gp2 / pi2) * mp.iv.log(mp.iv.mpf(2 * M + 5) / mp.iv.mpf(5))"],
    ["tau_tail = mp.iv.mpf(1) - kap - mp.iv.mpf([b_tt_norm.b, b_tt_norm.b])", "tau_tail = mp.iv.mpf(1) + kap - mp.iv.mpf([b_tt_norm.b, b_tt_norm.b])"],
    ["delta_e0 = 0.5 * c_strength * float(np.sum(np.diag(D) - nu))", "delta_e0 = c_strength * float(np.sum(np.diag(D) - nu))"]
  ],
  "strong_gpi_and_pincer": [
    ["grad = mp.matrix([Rd[i] + y_vec[i] - c_vec[i] / d[i] for i in range(n)])", "grad = mp.matrix([Rd[i] - y_vec[i] - c_vec[i] / d[i] for i in range(n)])"],
    ["M[i, j] += R[i, j] * (db[j] * db[j] / c_vec[j])", "M[i, j] += 2 * R[i, j] * (db[j] * db[j] / c_vec[j])"],
    ["sub_factor.append(mp.sqrt(_mp_det(R_SS) / c_S))", "sub_factor.append(_mp_det(R_SS) / c_S)"],
    ["jensen_lhs += wb * mp.exp(-mp.mpf(\"0.5\") * quad)", "jensen_lhs += wb * mp.exp(mp.mpf(\"0.5\") * quad)"],
    ["total += w * solve(rem ^ bit_j)", "total += 2 * w * solve(rem ^ bit_j)"],
    ["for k in range(1, 2 * m, 2):", "for k in range(1, 2 * m + 2, 2):"],
    ["renyi_arg_q = Fraction(1) + ((ratio - Fraction(1)) ** 2) / (var_denom_prod - Fraction(1))", "renyi_arg_q = Fraction(1) + (ratio - Fraction(1)) / (var_denom_prod - Fraction(1))"],
    ["m_euler2 = ((1 - r2) ** ((a1 + a2 + 1) / 2)) * mp.hyp2f1(", "m_euler2 = ((1 - r2) ** ((a1 + a2) / 2)) * mp.hyp2f1("],
    ["p1 = (a1_iv + 1) / 2", "p1 = (a1_iv + 2) / 2"],
    ["(Fraction(1) / cw[i] if i == j else Fraction(0)) - 2 * S[i][j]", "(Fraction(1) / cw[i] if i == j else Fraction(0)) - S[i][j]"],
    ["diag_prod *= Fraction(1) - 2 * cw[i] * S[i][i]", "diag_prod *= Fraction(1) - cw[i] * S[i][i]"],
    ["sq_ratio_exact = diag_prod / det_M", "sq_ratio_exact = det_M / diag_prod"],
    ["pi2_over_8 = (mp.iv.pi * mp.iv.pi) / 8", "pi2_over_8 = (mp.iv.pi * mp.iv.pi) / 4"],
    ["cov_ij = (asin_r * asin_r) / 2", "cov_ij = asin_r * asin_r"],
    ["excess = excess + 2 * a_iv[i] * a_iv[j] * cov_ij", "excess = excess + a_iv[i] * a_iv[j] * cov_ij"],
    ["ratio = (a - t) / denom", "ratio = (a + t) / denom"],
    ["zeta_iv = (mp.iv.pi ** 4) / 90", "zeta_iv = (mp.iv.pi ** 4) / 45"],
    ["entropy_exp = Fraction(m + 1, m + 2)", "entropy_exp = Fraction(m, m + 2)"],
    ["vac_pref = (mp.iv.mpf(m + 1) / mp.iv.mpf(2 * (m + 2))) * (c_iv / s_iv)", "vac_pref = (mp.iv.mpf(m + 1) / mp.iv.mpf(m + 2)) * (c_iv / s_iv)"],
    ["direct_sums[i] = (c_iv / (2 * s_iv)) * running", "direct_sums[i] = (c_iv / s_iv) * running"],
    ["E = (clock_threshold + shift_b) / slope_a", "E = (clock_threshold - shift_b) / slope_a"],
    ["num = (mp.iv.mpf(1) - t_iv) - eps_iv", "num = (mp.iv.mpf(1) - t_iv) + eps_iv"]
  ],
  "clock_obstructions": [
    ["gamma = hbar * hbar * alpha * beta", "gamma = hbar * alpha * beta"],
    ["sigma2_max = Fraction(1) / alpha", "sigma2_max = Fraction(2) / alpha"],
    ["osc_floor_n0 = u_iv + v_iv + osc_gap", "osc_floor_n0 = u_iv + v_iv + 2 * osc_gap"],
    ["return mp.iv.mpf(2) + r_iv * e + (r_iv * r_iv) * (e * e) / 4", "return mp.iv.mpf(2) + r_iv * e + (r_iv * r_iv) * (e * e) / 2"],
    ["g_val = _iv_gauss_mom(0, ab - r_iv) - _iv_gauss_mom(0, ab) - r_iv * _iv_gauss_mom(1, ab)", "g_val = _iv_gauss_mom(0, ab - r_iv) - _iv_gauss_mom(0, ab) + r_iv * _iv_gauss_mom(1, ab)"],
    ["H_tot[i][j] = H_tot[j][i] = h_dir + h_f", "H_tot[i][j] = H_tot[j][i] = h_dir - h_f"],
    ["A0_diag = [mp.iv.mpf(2) + r_iv * (8 * k + 1) for k in range(K_R)]", "A0_diag = [mp.iv.mpf(2) + r_iv * (4 * k + 1) for k in range(K_R)]"],
    ["pref = 2 / mp.iv.sqrt(omr)", "pref = 1 / mp.iv.sqrt(omr)"],
    ["gauss_upper_iv = u_iv / mp.iv.sqrt(1 - s_opt_iv) + v_iv / mp.iv.sqrt(1 - gamma_iv / s_opt_iv)", "gauss_upper_iv = u_iv / (1 - s_opt_iv) + v_iv / (1 - gamma_iv / s_opt_iv)"],
    ["lead_term = (4 / mp.iv.sqrt(mp.iv.pi)) * sqrt_xi", "lead_term = (2 / mp.iv.sqrt(mp.iv.pi)) * sqrt_xi"],
    ["R = mp.iv.sqrt(xi_iv / r_sup)", "R = mp.iv.sqrt(xi_iv * r_sup)"],
    ["ratio = abs(dg) / (2 * g_sum)", "ratio = abs(dg) / g_sum"],
    ["D_iv = (g_sum / 2) * k_iv", "D_iv = g_sum * k_iv"],
    ["absP_iv = (abs(dg) / 8) * k_iv\n        E_iv = -(D_iv - mp.iv.sqrt(D_iv * D_iv - 4 * absP_iv * absP_iv)) / 2", "absP_iv = (abs(dg) / 4) * k_iv\n        E_iv = -(D_iv - mp.iv.sqrt(D_iv * D_iv - 4 * absP_iv * absP_iv)) / 2"],
    ["absP_iv = (abs(dg) / 8) * k_iv\n        E_iv = -(D_iv - mp.iv.sqrt(D_iv * D_iv - 4 * absP_iv * absP_iv)) / 2", "absP_iv = (abs(dg) / 8) * k_iv\n        E_iv = -(D_iv - mp.iv.sqrt(D_iv * D_iv - 2 * absP_iv * absP_iv)) / 2"],
    ["D_iv = (a_iv / 2) * (I0 - 3 * invL * I1 + 3 * invL2 * I2 - invL3 * I3)", "D_iv = (a_iv / 2) * (I0 - 2 * invL * I1 + 3 * invL2 * I2 - invL3 * I3)"],
    ["P_c_iv = (a_iv / 4) * (-i_unit) * prim", "P_c_iv = (a_iv / 8) * (-i_unit) * prim"],
    ["asymp_slope = -(2 - mp.iv.sqrt(mp.iv.mpf(3))) / 8", "asymp_slope = -(2 - mp.iv.sqrt(mp.iv.mpf(3))) / 4"],
    ["qei_floor_smooth = -mp.iv.mpf(64) / (mp.iv.mpf(105) * mp.iv.pi)", "qei_floor_smooth = -mp.iv.mpf(32) / (mp.iv.mpf(105) * mp.iv.pi)"],
    ["floor_iv = -mp.iv.mpf(1) / (16 * mp.iv.pi * d_iv)", "floor_iv = -mp.iv.mpf(1) / (8 * mp.iv.pi * d_iv)"],
    ["diff_op = sp.simplify(Bf - mBm_f)", "diff_op = sp.simplify(Bf + mBm_f)"],
    ["res_norm = mp.iv.mpf(1) / (2 * sigma)", "res_norm = mp.iv.mpf(1) / sigma"],
    ["var_factor = ex1 * ex1 + 2 * ex_half * (ex_half - 1)", "var_factor = ex1 * ex1 + ex_half * (ex_half - 1)"],
    ["bump_const = 4 * pi2 * (mp.iv.e - 1) / (1 + 4 * pi2)", "bump_const = 2 * pi2 * (mp.iv.e - 1) / (1 + 4 * pi2)"]
  ]
}
```

```sh
PYTHONDONTWRITEBYTECODE=1 python3 - <<'PY'
import ast
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

suite = Path("audits/31-q03-j05-continuum-coercivity-and-qh-bounds").resolve(strict=True)
doc = (suite / "MUTATION_AUDIT.md").read_text(encoding="utf-8")
catalogue = json.loads(doc.split("```json\n", 1)[1].split("\n```", 1)[0])
test_map = {
    "certified_linalg": "test_continuum_coercivity.py",
    "continuum_coercivity": "test_continuum_coercivity.py",
    "strong_gpi_and_pincer": "test_strong_gpi_and_pincer.py",
    "clock_obstructions": "test_clock_obstructions.py",
}
prefix_map = {
    "certified_linalg": "L",
    "continuum_coercivity": "C",
    "strong_gpi_and_pincer": "G",
    "clock_obstructions": "O",
}
env = dict(
    os.environ,
    PYTHONDONTWRITEBYTECODE="1",
    PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
    OPENBLAS_NUM_THREADS="1",
    OMP_NUM_THREADS="1",
    VECLIB_MAXIMUM_THREADS="1",
)
for key in ("PYTHONPATH", "PYTEST_ADDOPTS", "PYTEST_PLUGINS"):
    env.pop(key, None)
command = [
    sys.executable, "-I", "-B", "-m", "pytest", "-q", "-x", "--tb=short",
    "--noconftest", "-p", "no:cacheprovider", "-W", "error",
]

def run_pytest(path, target):
    return subprocess.run(
        command + [target], cwd=path, env=env, timeout=120,
        text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
    )

def replay(case):
    label, module, old, new = case
    with tempfile.TemporaryDirectory(prefix="a31-mutant-") as scratch:
        path = Path(scratch)
        for source in suite.glob("*.py"):
            shutil.copyfile(source, path / source.name)
        helper = path / (module + ".py")
        original = helper.read_text(encoding="utf-8")
        if original.count(old) != 1:
            raise ValueError(f"{label} needs one unique anchor")
        mutated = original.replace(old, new, 1)
        syntax = ast.dump(ast.parse(mutated))
        if syntax == ast.dump(ast.parse(original)):
            raise ValueError(f"{label} changed only formatting")
        helper.write_text(mutated, encoding="utf-8")
        result = run_pytest(path, test_map[module])
        if result.returncode != 1 or not re.search(
            r"^E\s+(?:assert\b|AssertionError\b|Failed: DID NOT RAISE\b)", result.stdout, re.M
        ):
            raise RuntimeError(f"{label} failed to produce an assertion kill\n{result.stdout}")
        return label, module, syntax

with tempfile.TemporaryDirectory(prefix="a31-baseline-") as workspace:
    for source in suite.glob("*.py"):
        shutil.copyfile(source, Path(workspace) / source.name)
    baseline = run_pytest(workspace, ".")
    if baseline.returncode or "skipped" in baseline.stdout:
        raise RuntimeError(baseline.stdout)
    print("Baseline:", baseline.stdout.strip().splitlines()[-1])

assert set(catalogue) == {p.stem for p in suite.glob("*.py") if not p.name.startswith("test_")}
cases = [
    (f"{prefix_map[module]}{i:02d}", module, old, new)
    for module, edits in catalogue.items()
    for i, (old, new) in enumerate(edits, 1)
]
seen = set()
with ThreadPoolExecutor(max_workers=4) as pool:
    for label, module, syntax in pool.map(replay, cases):
        assert (module, syntax) not in seen, label
        seen.add((module, syntax))
print(f"{len(seen)}/{len(cases)} assertion-killed")
PY
```

The baseline passed all 24 tests (`24 passed`, zero warnings, zero skips). All 23 `certified_linalg`, 24 `continuum_coercivity`, 22 `strong_gpi_and_pincer`, and 24 `clock_obstructions` mutants failed strictly by test assertion (**93/93 assertion-killed**). No mutant survived, timed out, or failed only by unhandled exception, and all 93 mutated programs are pairwise distinct by AST.
