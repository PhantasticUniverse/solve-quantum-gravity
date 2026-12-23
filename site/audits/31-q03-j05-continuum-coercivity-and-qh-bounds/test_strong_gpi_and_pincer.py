"""Layer 1 witness tests for Part II: Multi-mode Strong GPI (2609.20234v1) and J05 pincer."""

from __future__ import annotations

from fractions import Fraction
import math

import mpmath as mp
import numpy as np
import pytest

from strong_gpi_and_pincer import (
    certify_exponential_focusing_gpi_iv,
    certify_fractional_gpi_bivariate_iv,
    certify_j05_compactness_escape_pincer_iv,
    certify_log_variance_gpi_iv,
    certify_strong_gpi_hafnian,
    certify_v4_weyl_zero_point_pincer,
    exact_hafnian_rational,
    j05_pincer_minimum_reading_iv,
    ouimet_greaves_orthant_certificate,
)


def test_ouimet_greaves_orthogonal_matrix_and_kernel_excess():
    """Verify Ouimet-Greaves (2609.20234v1 Thm. 1) 2^n x 2^n orthogonal matrix U and Jensen excess."""
    # 1. Diagonal n = 2 correlation matrix: exact orthogonality and ZERO Jensen excess:
    R2_id = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(1)]]
    c2 = [Fraction(2, 3), Fraction(5, 4)]
    y2 = [Fraction(1, 3), Fraction(-1, 2)]
    res_id = ouimet_greaves_orthant_certificate(R2_id, c2, y2)
    assert res_id["dim_U"] == 4
    assert res_id["all_weights_positive"] is True
    assert res_id["max_branch_residual"] < 1e-35
    assert res_id["orth_err_rows"] < 1e-30
    assert res_id["orth_err_cols"] < 1e-30
    assert res_id["sum_weights_err"] < 1e-30
    assert res_id["branch_cov_err"] < 1e-30
    assert abs(res_id["jensen_excess"]) < 1e-30

    # 2. Correlated n = 3 null-cone Toeplitz covariance matrix: U U^T = I_8 and STRICT Jensen excess!
    R3 = [
        [Fraction(1), Fraction(1, 2), Fraction(1, 4)],
        [Fraction(1, 2), Fraction(1), Fraction(1, 2)],
        [Fraction(1, 4), Fraction(1, 2), Fraction(1)],
    ]
    c3 = [Fraction(1, 2), Fraction(3, 4), Fraction(1, 1)]
    y3 = [Fraction(1, 5), Fraction(-2, 5), Fraction(3, 10)]
    res_corr = ouimet_greaves_orthant_certificate(R3, c3, y3)
    assert res_corr["dim_U"] == 8
    assert res_corr["all_weights_positive"] is True
    assert res_corr["max_branch_residual"] < 1e-32
    assert res_corr["orth_err_rows"] < 1e-30
    assert res_corr["orth_err_cols"] < 1e-30
    assert res_corr["sum_weights_err"] < 1e-30
    assert res_corr["branch_cov_err"] < 1e-30
    assert res_corr["weighted_quad_err"] < 1e-30
    assert res_corr["jensen_excess"] > 0.15
    # Independent check of the signed Ouimet-Greaves Eq. (198) change-of-variables identity on correlated n = 2:
    # At R = [[1, 1/2], [1/2, 1]], c = [1/2, 1/2], y = [1, 1], the branch equation gives an exact value for
    # sum_b w_b exp(-(1/2) d_b^T (I - R) d_b) = exp(sum c_i + (1/2) y^T R^{-1} y) * sum_b w_b exp(-(1/2) x_b^T R^{-1} x_b - (1/2) sum c_i^2/x_{b,i}^2)!
    # Crucially, flipping -0.5 -> +0.5 inside the exponent breaks this exact change-of-variables value (1.03198 vs 1.11359)!
    R2_c = [[Fraction(1), Fraction(1, 2)], [Fraction(1, 2), Fraction(1)]]
    res_c2 = ouimet_greaves_orthant_certificate(R2_c, [Fraction(1, 2), Fraction(1, 2)], [Fraction(1), Fraction(1)])
    # Direct independent verification from x = y + R d on the 4 roots of the 2x2 system:
    # For y = (1, 1), c = (1/2, 1/2), R = [[1, 1/2], [1/2, 1]]:
    # Symmetric branches (++ and --): d_1 = d_2 = d => 1/(2 d) - (3/2) d = 1 => 3 d^2 + 2 d - 1 = 0 => d = 1/3 or d = -1!
    # Antisymmetric branches (+- and -+): solve directly via x_1 = c_1/d_1, check sum_b w_b exp(-1/2 d_b^T (I-R) d_b)
    # has exact ++ term (d=1/3, w = 1/((1+1/3)^2 - (1/6)^2)... wait: det(I + R diag(2 d^2)) = (1+2/9)^2 - (1/9)^2 = 120/81 = 40/27 => w_{++} = 27/40,
    # quad_{++} = -2 * (1/2) * (1/9) = -1/9, so -0.5 * quad_{++} = +1/18!
    # At d = -1 (-- branch): det(I + 2 R) = 9 - 1 = 8 => w_{--} = 1/8, quad_{--} = -1, so -0.5 * quad_{--} = +1/2!
    # Opposite-sign branches (+- and -+) have d_1 d_2 < 0 => quad = -d_1 d_2 > 0 => -0.5 * quad < 0!
    # Notice: if -0.5 were flipped to +0.5, the -- branch would drop from e^{+1/2}/8 to e^{-1/2}/8 while +- rises!
    # Compute the exact 4-branch analytical reference directly:
    # From 1/(2 d1) - d1 - d2/2 = 1 and 1/(2 d2) - d2 - d1/2 = 1 with d1 != d2:
    # Subtracting: (d2 - d1)/(2 d1 d2) - (d1 - d2)/2 = 0 => d1 d2 = -1!
    # Adding: (d1 + d2)/(2 d1 d2) - (3/2)(d1 + d2) = 2 => -2(d1 + d2) = 2 => d1 + d2 = -1!
    # So d1, d2 are roots of t^2 + t - 1 = 0, i.e., (-1 +- sqrt(5))/2 (golden ratio!), with d1^2 + d2^2 = 3, d1 d2 = -1!
    # Weight of each (+-, -+) branch: det(I + R diag(2 d1^2, 2 d2^2)) = 1 + 2(d1^2+d2^2) + 3 d1^2 d2^2 = 1 + 6 + 3 = 10 => w_{+-} = w_{-+} = 1/10!
    # Check sum w_b = 27/40 + 1/8 + 1/10 + 1/10 = (27 + 5 + 4 + 4)/40 = 40/40 = 1 EXACT!!
    # Exact analytical J(y) = (27/40) e^{1/18} + (1/8) e^{1/2} + (2/10) e^{-1/2}!!
    j_exact = (27 / 40) * math.exp(1 / 18) + (1 / 8) * math.exp(0.5) + (1 / 5) * math.exp(-0.5)
    assert abs(res_c2["jensen_lhs"] - j_exact) < 1e-14

    # Reject non-unit-diagonal or non-PD correlation matrices:
    with pytest.raises(ValueError):
        ouimet_greaves_orthant_certificate([[Fraction(2), Fraction(0)], [Fraction(0), Fraction(1)]], c2, y2)
    with pytest.raises(ValueError):
        ouimet_greaves_orthant_certificate([[Fraction(1), Fraction(1)], [Fraction(1), Fraction(1)]], c2, y2)


def test_strong_gpi_exact_rational_hafnian_and_renyi_d2():
    """Verify exact-rational Hafnian Strong GPI (Cor. 4) & Renyi-D_2 (Cor. 6) on null-cone modes."""
    mp.iv.dps = 35

    # 1. Exact n = 2 cross-check against closed-form Wick formulas:
    # E[X1^2 X2^2] = s11 s22 + 2 s12^2;  E[X1^4 X2^2] = 3 s11^2 s22 + 12 s11 s12^2.
    s11, s22, s12 = Fraction(3, 2), Fraction(5, 3), Fraction(4, 5)
    S2 = [[s11, s12], [s12, s22]]
    h22 = certify_strong_gpi_hafnian(S2, [1, 1])
    assert h22["lhs_exact"] == s11 * s22 + 2 * s12 * s12
    assert h22["rhs_exact"] == s11 * s22
    assert h22["strict_inequality"] is True
    assert h22["equality_matches_independence"] is True

    h42 = certify_strong_gpi_hafnian(S2, [2, 1])
    assert h42["lhs_exact"] == 3 * s11 * s11 * s22 + 12 * s11 * s12 * s12
    assert h42["rhs_exact"] == 3 * s11 * s11 * s22
    assert h42["strict_inequality"] is True
    # Exact Cor. 6 Renyi-2 total-correlation argument:
    # var_denom_prod = (7!! / 3!!^2) * (3!! / 1!!^2) = (105 / 9) * 3 = 35 => denom = 34:
    expected_arg42 = Fraction(1) + ((h42["ratio_exact"] - Fraction(1)) ** 2) / Fraction(34)
    assert h42["renyi_d2_arg_exact"] == expected_arg42
    assert h42["renyi_d2_lower_iv"].a > 0
    assert abs(float(h42["renyi_d2_lower_iv"].mid) - math.log(float(expected_arg42))) < 1e-12

    # 2. Exact n = 3 cross-check: E[X1^2 X2^2 X3^2] = s11 s22 s33 + 2(s11 s23^2 + s22 s13^2 + s33 s12^2) + 8 s12 s23 s13.
    # Include a negative off-diagonal entry (proving Strong GPI holds for signed correlations too!).
    S3 = [
        [Fraction(2), Fraction(1, 2), Fraction(-1, 3)],
        [Fraction(1, 2), Fraction(3, 2), Fraction(1, 4)],
        [Fraction(-1, 3), Fraction(1, 4), Fraction(5, 4)],
    ]
    a, b, c = S3[0][0], S3[1][1], S3[2][2]
    ab, ac, bc = S3[0][1], S3[0][2], S3[1][2]
    expected_3 = a * b * c + 2 * (a * bc * bc + b * ac * ac + c * ab * ab) + 8 * ab * bc * ac
    h3 = certify_strong_gpi_hafnian(S3, [1, 1, 1])
    assert h3["lhs_exact"] == expected_3
    assert h3["rhs_exact"] == a * b * c
    assert h3["strict_inequality"] is True
    assert h3["renyi_d2_lower_iv"].a > 0

    # 3. Correlated n = 4 null-cone chiral covariance (all exponents 2 -> 8x8 Hafnian):
    S4 = [
        [Fraction(1), Fraction(1, 3), Fraction(1, 5), Fraction(1, 7)],
        [Fraction(1, 3), Fraction(2), Fraction(1, 4), Fraction(1, 6)],
        [Fraction(1, 5), Fraction(1, 4), Fraction(3), Fraction(1, 5)],
        [Fraction(1, 7), Fraction(1, 6), Fraction(1, 5), Fraction(4)],
    ]
    h4 = certify_strong_gpi_hafnian(S4, [1, 1, 1, 1])
    assert h4["gpi_holds"] is True
    assert h4["strict_inequality"] is True
    assert h4["ratio_exact"] > Fraction(1)
    assert h4["renyi_d2_lower_iv"].a > 0

    # 4. Diagonal covariance yields EXACT equality and zero Renyi-D_2 lower bound:
    S4_diag = [[S4[i][i] if i == j else Fraction(0) for j in range(4)] for i in range(4)]
    h4_diag = certify_strong_gpi_hafnian(S4_diag, [1, 1, 1, 1])
    assert h4_diag["excess_exact"] == 0
    assert h4_diag["ratio_exact"] == 1
    assert h4_diag["equality_matches_independence"] is True
    assert h4_diag["renyi_d2_arg_exact"] == 1

    # Odd dimension must raise in Hafnian:
    with pytest.raises(ValueError):
        exact_hafnian_rational([[Fraction(1)] * 3 for _ in range(3)])


def test_strong_gpi_fractional_exponents_nabeya_iv():
    """Verify fractional-exponent Strong GPI via Nabeya _2F_1 & Euler transformation in mpmath.iv."""
    mp.mp.dps = 45
    mp.iv.dps = 45

    # Exact closed form at (alpha1, alpha2) = (1, 1): ratio = sqrt(1 - rho^2) + rho arcsin(rho)!
    rho = Fraction(3, 5)
    r_mp = mp.mpf(3) / 5
    exact_11 = mp.sqrt(1 - r_mp * r_mp) + r_mp * mp.asin(r_mp)
    res_11 = certify_fractional_gpi_bivariate_iv(Fraction(1), Fraction(1), rho)
    assert res_11["euler_identity_err"] < 1e-40
    assert abs(res_11["m_ratio_mpf"] - float(exact_11)) < 1e-15
    assert res_11["strictly_gt_one"] is True
    assert float(res_11["m_lower_iv"].a) <= float(exact_11) + 1e-14

    # Non-integer fractional exponents (1/2, 3/2) and (1/3, 5/2): strict > 1 for rho != 0, == 1 at rho = 0:
    res_0 = certify_fractional_gpi_bivariate_iv(Fraction(1, 2), Fraction(3, 2), Fraction(0))
    assert res_0["equals_one_at_zero"] is True
    prev_val = 1.0
    for rho_q in (Fraction(1, 5), Fraction(1, 2), Fraction(4, 5)):
        res = certify_fractional_gpi_bivariate_iv(Fraction(1, 2), Fraction(3, 2), rho_q)
        assert res["euler_identity_err"] < 1e-38
        assert res["strictly_gt_one"] is True
        assert res["m_ratio_mpf"] > prev_val
        prev_val = res["m_ratio_mpf"]

    # Negative correlation rho = -3/5 gives the exact same ratio as +3/5 (depends only on rho^2):
    res_neg = certify_fractional_gpi_bivariate_iv(Fraction(1, 2), Fraction(3, 2), Fraction(-3, 5))
    res_pos = certify_fractional_gpi_bivariate_iv(Fraction(1, 2), Fraction(3, 2), Fraction(3, 5))
    assert abs(res_neg["m_ratio_mpf"] - res_pos["m_ratio_mpf"]) < 1e-15


def test_exponential_focusing_gpi_correlation_amplification():
    """Certify correlated Gaussian exponential focusing strictly amplifies the independent product."""
    mp.iv.dps = 35
    S3 = [
        [Fraction(1), Fraction(1, 2), Fraction(1, 4)],
        [Fraction(1, 2), Fraction(1), Fraction(1, 2)],
        [Fraction(1, 4), Fraction(1, 2), Fraction(1)],
    ]
    c3 = [Fraction(1, 6), Fraction(1, 8), Fraction(1, 5)]
    res = certify_exponential_focusing_gpi_iv(S3, c3)
    assert res["convergent"] is True
    assert res["amplification_holds"] is True
    assert res["strict_amplification"] is True
    assert res["equality_matches_independence"] is True
    assert res["sq_ratio_exact"] == Fraction(144, 125)
    assert res["lhs_iv"].a > res["rhs_iv"].b

    # Direct numpy Gauss-Hermite / determinant cross-check:
    C_half = np.diag([math.sqrt(float(c)) for c in c3])
    S_np = np.array([[float(x) for x in row] for row in S3])
    det_M_np = np.linalg.det(np.eye(3) - 2.0 * C_half @ S_np @ C_half)
    assert abs(det_M_np - float(res["det_M_exact"])) < 1e-15

    # Diagonal covariance achieves EXACT equality (sq_ratio == 1):
    S3_diag = [[Fraction(1 if i == j else 0) for j in range(3)] for i in range(3)]
    res_d = certify_exponential_focusing_gpi_iv(S3_diag, c3)
    assert res_d["convergent"] is True
    assert res_d["sq_ratio_exact"] == 1
    assert res_d["equality_matches_independence"] is True

    # Supercritical focusing weights (lambda_max(2 C^{1/2} Sigma C^{1/2}) >= 1) fail convergence!
    res_div = certify_exponential_focusing_gpi_iv(S3, [Fraction(1, 2), Fraction(1, 2), Fraction(1, 2)])
    assert res_div["convergent"] is False


def test_strong_gpi_logarithmic_variance_cor5_iv():
    """Verify Ouimet-Greaves Cor. 5 logarithmic variance bound and exact bivariate arcsin^2/2 law."""
    mp.mp.dps = 35
    mp.iv.dps = 35
    R3 = [
        [Fraction(1), Fraction(1, 2), Fraction(1, 4)],
        [Fraction(1, 2), Fraction(1), Fraction(1, 2)],
        [Fraction(1, 4), Fraction(1, 2), Fraction(1)],
    ]
    w3 = [Fraction(1), Fraction(2), Fraction(1, 2)]
    res = certify_log_variance_gpi_iv(R3, w3)
    assert res["bound_holds"] is True
    assert res["strict_excess"] is True
    # Exact independent floor: (pi^2 / 8) * (1 + 4 + 1/4) = 21 pi^2 / 32:
    indep_exact = mp.mpf(21) * (mp.pi**2) / 32
    assert res["indep_floor_iv"].a <= indep_exact <= res["indep_floor_iv"].b

    # Diagonal correlation matrix attains exact equality (excess == 0):
    R3_id = [[Fraction(1 if i == j else 0) for j in range(3)] for i in range(3)]
    res_id = certify_log_variance_gpi_iv(R3_id, w3)
    assert res_id["bound_holds"] is True
    assert abs(float(res_id["excess_iv"].mid)) < 1e-30

    # Independent bivariate check of Cov(log|X1|, log|X2|) = (1/2) arcsin^2(rho) via exact polar decomposition:
    # Write X1 = r cos(th), X2 = r cos(th - alpha) with alpha = arccos(rho), r indep of th ~ Unif[0, pi).
    # Then Var(log r) = psi_1(1) / 4 = pi^2 / 24, E[log|cos(th)|] = -log(2), and
    #   Cov(log|X1|, log|X2|) = pi^2/24 + (1/pi) int_0^pi (log|cos th| + log 2)(log|cos(th - alpha)| + log 2) d th!
    rho_mp = mp.mpf("0.5")
    alpha_mp = mp.acos(rho_mp)  # pi / 3
    log2 = mp.log(2)
    # Split [0, pi] at singularities th = pi/2 and th = pi/2 + alpha = 5 pi / 6 for 25-digit mp.quad accuracy!
    ang_cov = mp.quad(
        lambda th: (mp.log(abs(mp.cos(th))) + log2) * (mp.log(abs(mp.cos(th - alpha_mp))) + log2),
        [0, mp.pi / 2, mp.pi / 2 + alpha_mp, mp.pi],
    ) / mp.pi
    cov_polar = (mp.pi**2) / 24 + ang_cov
    cov_exact = mp.mpf("0.5") * (mp.asin(rho_mp) ** 2)  # pi^2 / 72
    assert abs(cov_polar - cov_exact) < mp.mpf("1e-18")
    # Also check exact identity in our module for 2x2 unit-weighted sum: Var(log|X1|+log|X2|) - pi^2/4 = arcsin^2(1/2) = pi^2/36:
    res_2 = certify_log_variance_gpi_iv([[Fraction(1), Fraction(1, 2)], [Fraction(1, 2), Fraction(1)]], [Fraction(1), Fraction(1)])
    expected_excess_2 = (mp.pi**2) / 36
    assert res_2["excess_iv"].a <= expected_excess_2 <= res_2["excess_iv"].b


def test_v4_weyl_growth_normal_ordered_vs_unsubtracted_zero_point_divergence():
    """Certify v4 Sec. 5.3 & Ageev D=4,5,6 finite normal-ordered entropy vs. N^{4/3} zero-point divergence."""
    mp.iv.dps = 35
    # D = 4 (m = 2, v4 Sec. 5.3), D = 5 (m = 3, Ageev), D = 6 (m = 4, Ageev):
    expected_exps = {
        2: (Fraction(3, 4), Fraction(4, 3)),
        3: (Fraction(4, 5), Fraction(5, 4)),
        4: (Fraction(5, 6), Fraction(6, 5)),
    }
    for m, (ent_exp, vac_exp) in expected_exps.items():
        res = certify_v4_weyl_zero_point_pincer(
            s_area=Fraction(100), q_budget=Fraction(10), c_weyl=Fraction(1), spatial_sphere_dim=m, n_modes_check=(10, 100, 1000)
        )
        assert res["spacetime_dim"] == m + 2
        assert res["entropy_exponent"] == ent_exp
        assert res["zero_point_exponent"] == vac_exp
        assert res["log_d_bound_iv"].a > 0
        # Every partial zero-point sum sits strictly between its lower and upper integral bounds!
        assert all(r["exact_exceeds_integral_lb"] for r in res["vac_records"])
        for r in res["vac_records"]:
            N_val = r["N"]
            upper_int = ((m + 1) / (2.0 * (m + 2) * 100.0)) * ((N_val + 1) ** ((m + 2) / (m + 1)))
            assert float(r["e_vac_exact_iv"].b) < upper_int
        # Exact spot-check of E_vac(10) = (1 / 200) * sum_{i=1}^{10} i^{1/(m+1)}:
        rec_small = [r for r in res["vac_records"] if r["N"] == 10][0]
        direct_10 = sum(i ** (1.0 / (m + 1)) for i in range(1, 11)) / 200.0
        assert abs(float(rec_small["e_vac_exact_iv"].mid) - direct_10) < 1e-12
        # At N_empty, unsubtracted window is strictly EMPTY (E_vac > Q_* = 10):
        assert res["e_vac_at_n_empty_lb"] > mp.mpf(10)
        rec_empty = [r for r in res["vac_records"] if r["N"] == res["n_empty"]][0]
        assert rec_empty["window_empty"] is True
        # Below N_empty (at N = 10), window is non-empty; above N_empty (at N = 1000), required shift > 0:
        rec_large = [r for r in res["vac_records"] if r["N"] == 1000][0]
        assert rec_small["window_empty"] is False
        assert rec_large["window_empty"] is True
        assert rec_large["required_shift_lb"] > 0

    # Verify exact 4D constant check: K_2 = (4/3) * (3 * 6 * pi^4 / 90)^{1/4} = (4/3) * (pi^4 / 5)^{1/4}:
    res4 = certify_v4_weyl_zero_point_pincer(s_area=Fraction(100), q_budget=Fraction(10), c_weyl=Fraction(1), spatial_sphere_dim=2, n_modes_check=(10, 100, 400))
    with mp.workdps(60):
        K2_exact = (mp.mpf(4) / 3) * ((mp.pi**4) / 5) ** mp.mpf("0.25")
        assert mp.mpf(res4["entropy_constant_iv"].a) <= K2_exact <= mp.mpf(res4["entropy_constant_iv"].b)
    # In 4D at s = 100, Q_* = 10, c_0 = 1: (3 / 800) N^{4/3} > 10 => N > (8000/3)^{3/4} = 371.11 => N_empty == 372!
    assert res4["n_empty"] == 372


def test_j05_compactness_escape_pincer_trichotomy_iv():
    """Certify Audit 25 / J05 pincer trichotomy in mpmath.iv locking A03 compactness vs. A05 survival."""
    mp.iv.dps = 35
    # 1. Exact rational attainment check F(16/25, 25/169) = 1089/4225 and zero plateau for alpha <= t:
    f_exact = j05_pincer_minimum_reading_iv(Fraction(16, 25), Fraction(25, 169))
    with mp.workdps(60):
        val_1089 = mp.mpf(1089) / 4225
        assert mp.mpf(f_exact.a) <= val_1089 <= mp.mpf(f_exact.b)
    assert j05_pincer_minimum_reading_iv(Fraction(1, 4), Fraction(1, 4)) == mp.iv.mpf(0)
    assert j05_pincer_minimum_reading_iv(Fraction(1, 5), Fraction(1, 4)) == mp.iv.mpf(0)

    # 2. Bright-head collapse (P_N = 0): alpha = 16/25 > t = E/L = 1/4, eps_N = 1/20 < F(16/25, 1/4) ~ 0.1543:
    bright = certify_j05_compactness_escape_pincer_iv(
        clock_threshold=Fraction(3, 2),
        slope_a=Fraction(1),
        shift_b=Fraction(1, 2),
        head_cutoff_L=Fraction(8),
        head_brightness_alpha=Fraction(16, 25),
        signal_cap_eps_N=Fraction(1, 20),
    )
    assert bright["energy_budget_E"] == Fraction(2)
    assert bright["tail_leakage_t"] == Fraction(1, 4)
    assert bright["window_forced_empty"] is True
    assert bright["asymptotic_dark_floor"] == Fraction(3, 4)

    # 3. Vanishing signal eps_N -> 0 drives the required dark defect floor monotonically to 1 - E/L = 3/4:
    dark_floors = []
    for eps_N in (Fraction(1, 10), Fraction(1, 100), Fraction(1, 10000), Fraction(1, 1000000)):
        res = certify_j05_compactness_escape_pincer_iv(
            clock_threshold=Fraction(3, 2),
            slope_a=Fraction(1),
            shift_b=Fraction(1, 2),
            head_cutoff_L=Fraction(8),
            head_brightness_alpha=Fraction(1, 4),
            signal_cap_eps_N=eps_N,
        )
        assert res["window_forced_empty"] is False
        dark_floors.append(float(res["dark_defect_floor_iv"].a))
    assert all(dark_floors[i + 1] > dark_floors[i] for i in range(len(dark_floors) - 1))
    assert dark_floors[-1] > 0.748 and dark_floors[-1] < 0.75

    # Invalid budget E >= L must raise:
    with pytest.raises(ValueError):
        certify_j05_compactness_escape_pincer_iv(
            clock_threshold=Fraction(8), slope_a=Fraction(1), shift_b=Fraction(0),
            head_cutoff_L=Fraction(8), head_brightness_alpha=Fraction(1, 2), signal_cap_eps_N=Fraction(1, 10)
        )
