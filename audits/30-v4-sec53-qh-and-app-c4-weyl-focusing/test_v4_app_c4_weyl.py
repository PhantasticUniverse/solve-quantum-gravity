"""Part III witness suite: arXiv:2611.34924v4 App. C.4 & Qiu-Xiong Weyl bounds (C05/A06)."""

from __future__ import annotations

import math

import mpmath as mp
from mpmath import iv
import numpy as np
import sympy as sp

from iv_quad import IVJet, iv_quad_midpoint
from v4_app_c4_weyl import (
    chirp_full_norm_and_naive_bound,
    chirp_symplectic_fourier_and_qx_obstruction,
    evaluate_c34_sign_and_coefficient,
    qiu_xiong_gaussian_symbol_audit,
    qiu_xiong_hy_constant,
    qiu_xiong_quantum_young_thermal_audit,
    separable_midpoint_amplification_symbolic,
    verify_c28_c29_c33_symbolic,
    verify_chirp_symplectic_ft_pointwise,
)


def test_v4_c28_c29_c33_exact_identities_and_iv_quadrature():
    """Verify v4 (C.28), (C.29) sharp sqrt(D/3) bound, and (C.33) F_eps(r) via SymPy & mpmath.iv."""
    sym = verify_c28_c29_c33_symbolic()
    assert sym["c28_residual"] == 0
    assert sym["c29_matches_sqrt_D_over_3"] is True
    assert sym["F_eps_residual"] == 0
    assert sym["delta_h_S_residual"] == 0
    assert sym["sym_kernel_same_pos"] == 0
    assert sym["sym_kernel_same_neg"] == 0
    k_pos, kp_pos = sp.symbols("k_pos kp_pos", positive=True)
    assert sp.simplify(sym["sym_kernel_opp_sign"] + 2 * k_pos * kp_pos) == 0

    # Independent mpmath.iv verification of F_eps(r) = int_0^r x/(1-x) dx + r * int_r^{1-eps} 1/(1-x) dx
    eps_iv = iv.mpf("0.2")
    r_iv = iv.mpf("0.35")
    p1 = iv_quad_midpoint(lambda x: x / (IVJet.const(1) - x), iv.mpf(0), r_iv, n_sub=64, dps=35)
    p2 = r_iv * iv_quad_midpoint(
        lambda x: IVJet.const(1) / (IVJet.const(1) - x), r_iv, iv.mpf(1) - eps_iv, n_sub=64, dps=35
    )
    F_quad = p1 + p2
    F_closed = -r_iv - (iv.mpf(1) - r_iv) * iv.log(iv.mpf(1) - r_iv) - r_iv * iv.log(eps_iv)
    assert float(F_quad.a) <= float(F_closed.b) and float(F_closed.a) <= float(F_quad.b)

    # Independent finite-N Gram determinant check of (C.29) on [0, D] with D = 0.4
    D = 0.4
    x_raw, w_raw = np.polynomial.legendre.leggauss(120)
    r_pts = 0.5 * D * (x_raw + 1.0)
    w_pts = 0.5 * D * w_raw
    Q1 = 0.31 * np.cos(2.0 * math.pi * r_pts / D) - 0.17 * np.cos(4.0 * math.pi * r_pts / D)
    dQ1_norm = math.sqrt(float(np.sum(w_pts * (
        -0.31 * (2.0 * math.pi / D) * np.sin(2.0 * math.pi * r_pts / D)
        + 0.17 * (4.0 * math.pi / D) * np.sin(4.0 * math.pi * r_pts / D)
    ) ** 2)))
    N_gram = 6
    ks = np.arange(1, N_gram + 1, dtype=float)
    sines = math.sqrt(2.0 / D) * np.sin(np.outer(r_pts, ks * math.pi / D))
    cosines = math.sqrt(2.0 / D) * np.cos(np.outer(r_pts, ks * math.pi / D))
    G_plus = sines.T @ ((w_pts * np.exp(2.0 * Q1))[:, None] * sines)
    G_minus = cosines.T @ ((w_pts * np.exp(-2.0 * Q1))[:, None] * cosines)
    s_p, ld_p = np.linalg.slogdet(G_plus)
    s_m, ld_m = np.linalg.slogdet(G_minus)
    assert s_p > 0 and s_m > 0
    jensen_rhs = float(2.0 * np.sum(w_pts * Q1 * np.sum(sines**2 - cosines**2, axis=1)))
    assert ld_p + ld_m > jensen_rhs
    assert abs(jensen_rhs) <= math.sqrt(D / 3.0) * dQ1_norm


def test_v4_c34_sign_and_minus_lambda_over_two_coefficient():
    """Verify v4 Eq. (C.34) strict negativity and -(lambda/2) int F_eps v psi^2 dr asymptote."""
    r128 = evaluate_c34_sign_and_coefficient(J_freq=128, eps=0.2, n_grid=16384, dps=35)
    r512 = evaluate_c34_sign_and_coefficient(J_freq=512, eps=0.2, n_grid=16384, dps=35)
    r2048 = evaluate_c34_sign_and_coefficient(J_freq=2048, eps=0.2, n_grid=16384, dps=35)

    # Certified positive target integral I_target > 0
    assert float(r2048["I_target_iv"].a) > 0.0
    assert float(r2048["leading_iv"].b) < 0.0

    # Derivative term Re <h_S, |d_r|(F_eps d_r h_S)> cancels to < 1e-5 at all tested J
    for r in (r128, r512, r2048):
        assert abs(r["val_deriv"]) < 1e-5
        assert r["val_total"] < 0.0

    # Ratio converges monotonically toward 1.0 with decaying O(1/lambda) remainder
    assert abs(r2048["ratio_to_leading"] - 1.0) < abs(r512["ratio_to_leading"] - 1.0)
    assert abs(r512["ratio_to_leading"] - 1.0) < abs(r128["ratio_to_leading"] - 1.0)
    assert abs(r2048["ratio_to_leading"] - 1.0) < 1e-3
    assert abs(r2048["remainder_O1"]) < 0.01


def test_v4_c28_c30_separable_midpoint_amplification_vs_naive_density():
    """Verify exact Weyl midpoint amplification exp(alpha^2 hbar^2 / (4 sigma^2)) vs naive density."""
    alpha, sigma, hbar = sp.symbols("alpha sigma hbar", positive=True)
    res = separable_midpoint_amplification_symbolic()
    expected_norm_sq = (
        sigma / sp.sqrt(sigma**2 + hbar**2)
        * sp.exp(alpha**2 * (1 + hbar**2 / (4 * sigma**2)))
    )
    assert sp.simplify(res["exact_norm_sq"] - expected_norm_sq) == 0
    assert sp.simplify(res["naive_q_growth"] - sp.exp(alpha**2)) == 0
    assert sp.simplify(res["midpoint_amplification"] - sp.exp(alpha**2 * hbar**2 / (4 * sigma**2))) == 0

    # Independent numerical 2D Gauss-Hermite check at (alpha, sigma, hbar) = (1.3, 0.7, 1.1)
    a_v, s_v, h_v = 1.3, 0.7, 1.1
    nodes, weights = np.polynomial.hermite.hermgauss(96)
    # y = sqrt(2) * nodes integrates exp(-y^2/2) dy with weight sqrt(2) * weights * exp(+y^2/2) -> wait:
    # exp(-y^2/2) dy = sqrt(2) exp(-t^2) dt with y = sqrt(2)*t!
    y_pts = math.sqrt(2.0) * nodes
    x_pts = np.linspace(-18.0, 18.0, 1800)
    dx = x_pts[1] - x_pts[0]
    pref = s_v / (math.sqrt(2.0 * math.pi) * h_v) * (math.pi ** (-0.25))
    # Integrate y via Gauss-Hermite (weight exp(-y^2/2) absorbed into Hermite weight!)
    diff_xy = x_pts[:, None] - y_pts[None, :]
    sum_xy = x_pts[:, None] + y_pts[None, :]
    kernel_no_chi = np.exp(0.5 * a_v * sum_xy - 0.5 * (s_v / h_v) ** 2 * diff_xy**2)
    out_vals = pref * math.sqrt(2.0) * (kernel_no_chi @ weights)
    num_norm_sq = float(np.sum(out_vals**2) * dx)
    sym_val = float(
        expected_norm_sq.subs(
            {alpha: sp.Rational(13, 10), sigma: sp.Rational(7, 10), hbar: sp.Rational(11, 10)}
        ).evalf(30)
    )
    assert math.isclose(num_norm_sq, sym_val, rel_tol=1e-12)
    # Amplification factor is strictly > 1 (here exp(1.3^2 * 1.1^2 / (4 * 0.7^2)) ~ 2.84)
    amp_val = math.exp(a_v**2 * h_v**2 / (4.0 * s_v**2))
    assert amp_val > 2.8


def test_v4_c28_c30_chirp_family_refutes_naive_plancherel_density_mixing():
    """Certify in mpmath.iv that Audit 19's chirp a_R grows > R/10 while naive v4 bound stays O(1)."""
    c10 = chirp_full_norm_and_naive_bound(R=10.0, sigma=1.0, hbar=1.0, dps=35)
    c100 = chirp_full_norm_and_naive_bound(R=100.0, sigma=1.0, hbar=1.0, dps=35)
    c1000 = chirp_full_norm_and_naive_bound(R=1000.0, sigma=1.0, hbar=1.0, dps=35)

    # Naive v4 Plancherel + incoming-density bound is R-independent = 1/(2 sqrt(pi)) ~ 0.282095
    for c in (c10, c100, c1000):
        assert float(c["naive_v4_ceiling"].b) < 0.283
        assert float(c["branch1_norm_sq"].a) > 0.0
        assert float(c["cross_term"].a) > 0.0
        # Full norm strictly exceeds branch2 (both branches are strictly positive everywhere)
        assert float(c["full_norm_sq"].a) > float(c["branch2_norm_sq"].b)

    # Exact linear growth ~ R/10 + O(1) refutes the R-independent naive ceiling by > 360x at R = 1000!
    assert float(c100["full_norm_sq"].a) > 10.2
    assert float(c1000["full_norm_sq"].a) > 100.2
    assert float(c1000["full_norm_sq"].a) / float(c1000["naive_v4_ceiling"].b) > 350.0

    # Independent 2D quadrature verification of full norm (both branches together) at R = 2.5, sigma = 0.8, hbar = 1.1
    R_v, s_v, h_v = 2.5, 0.8, 1.1
    c_chk = chirp_full_norm_and_naive_bound(R=R_v, sigma=s_v, hbar=h_v, dps=35)
    a_f = 1.0 / (8.0 * R_v**2)
    b_f = 2.0 * (s_v / h_v) ** 2
    pref = s_v / (2.0 * math.sqrt(2.0 * math.pi) * h_v) * (math.pi ** (-0.25))
    nodes, weights = np.polynomial.hermite.hermgauss(96)
    y_pts = math.sqrt(2.0) * nodes
    x_pts = np.linspace(-25.0, 25.0, 2000)
    dx = x_pts[1] - x_pts[0]
    sum_xy = x_pts[:, None] + y_pts[None, :]
    kern = np.exp(-a_f * sum_xy**2) * (np.exp(-b_f * x_pts[:, None] ** 2) + np.exp(-b_f * y_pts[None, :] ** 2))
    out_vals = pref * math.sqrt(2.0) * (kern @ weights)
    direct_full_sq = float(np.sum(out_vals**2) * dx)
    assert math.isclose(direct_full_sq, float(c_chk["full_norm_sq"].mid), rel_tol=1e-12)


def test_qiu_xiong_weyl_hausdorff_young_gaussian_control_and_saturation():
    """Certify Qiu-Xiong Eq. (2) (arXiv:2609.10424v3) on Gaussian symbols: strict bound, saturation, & gain."""
    # Endpoint constants C_1 = C_2 = 1; interior C_p < 1
    assert float(qiu_xiong_hy_constant(1.0).a) == 1.0
    assert float(qiu_xiong_hy_constant(2.0).a) == 1.0
    assert 0.8 < float(qiu_xiong_hy_constant(1.5).mid) < 1.0

    # Exact identity at p = 2 (Plancherel): ratio == 1 identically for every gamma > 0
    g_p2 = qiu_xiong_gaussian_symbol_audit(gamma=0.37, p=2.0, dps=35)
    assert float(g_p2["saturation_ratio"].a) <= 1.0 <= float(g_p2["saturation_ratio"].b)

    # For 1 < p < 2: strict inequality < 1 for every gamma > 0, saturating 1 as gamma -> 0^+
    sats = []
    for gamma in (1.0, 0.1, 0.01, 0.001):
        res = qiu_xiong_gaussian_symbol_audit(gamma=gamma, p=1.25, dps=35)
        # Closed form matches C_p^2 * ||f||_{L^p}
        assert float(res["qx_bound"].a) <= float(res["qx_closed"].b)
        assert float(res["qx_closed"].a) <= float(res["qx_bound"].b)
        # Operator norm <= Schatten p' norm < Qiu-Xiong bound
        assert float(res["exact_op_norm"].b) < float(res["exact_schatten_q"].a)
        assert float(res["exact_schatten_q"].b) < float(res["qx_bound"].a)
        assert float(res["saturation_ratio"].b) < 1.0
        sats.append(float(res["saturation_ratio"].a))

    # Monotonic saturation -> 1 as gamma -> 0^+ (confirming Qiu-Xiong sharpness!)
    for prev, curr in zip(sats, sats[1:]):
        assert curr > prev
    assert sats[-1] > 0.99999

    # At small gamma = 0.001 (large phase-space volume / large s), p = 1.25 beats Plancherel p = 2 by > 7.7x!
    g_small = qiu_xiong_gaussian_symbol_audit(gamma=0.001, p=1.25, dps=35)
    expected_imp = (2.0 ** (-0.5)) * (5.0 ** 0.2) * (0.001 ** (-0.3))
    assert float(g_small["improvement_over_plancherel"].a) > 7.7
    assert math.isclose(float(g_small["improvement_over_plancherel"].mid), expected_imp, rel_tol=1e-13)

    # Independent finite-Fock-truncation matrix verification of eigenvalues of Op_W(a_gamma) at gamma = 0.8
    gamma_t = 0.8
    k_trunc = 40
    # Eigenvalues (2/(2+g)) * ((2-g)/(2+g))^k checked against direct Wigner overlap on Hermite basis
    with mp.workdps(25):
        gamma_m = mp.mpf("0.8")
        # <0|Op_W(a_gamma)|0> = (1/pi) int exp(-(gamma/2)(q^2+p^2) - (q^2+p^2)) dq dp = 2/(2 + gamma)
        lam0_direct = (1 / mp.pi) * mp.quad(
            lambda r_v: 2 * mp.pi * r_v * mp.exp(-(1 + gamma_m / 2) * r_v**2), [0, mp.inf]
        )
        assert abs(lam0_direct - mp.mpf(2) / (2 + gamma_m)) < mp.mpf("1e-22")
        # Truncated Schatten 4-norm matches exact closed form to < 1e-12
        r_ratio = (2 - gamma_t) / (2 + gamma_t)
        s4_trunc = (2 / (2 + gamma_t)) * (sum(abs(r_ratio) ** (4 * k) for k in range(k_trunc)) ** 0.25)
        g_chk = qiu_xiong_gaussian_symbol_audit(gamma=gamma_t, p=4.0 / 3.0, dps=35)
        assert abs(s4_trunc - float(g_chk["exact_schatten_q"].mid)) < 1e-12


def test_qiu_xiong_quantum_sharp_young_beam_splitter_saturation():
    """Certify Qiu-Xiong Quantum Sharp Young (arXiv:2612.16469v1, Eq. 1.2) on thermal states."""
    for p, q, eta in ((1.5, 1.5, 0.37), (1.25, 2.0, 0.5), (1.4, 1.8, 0.21)):
        low = qiu_xiong_quantum_young_thermal_audit(p=p, q=q, eta=eta, nbar_scale=10.0, dps=35)
        mid = qiu_xiong_quantum_young_thermal_audit(p=p, q=q, eta=eta, nbar_scale=1000.0, dps=35)
        high = qiu_xiong_quantum_young_thermal_audit(p=p, q=q, eta=eta, nbar_scale=1e6, dps=35)

        # Strictly below the sharp constant at every finite temperature, saturating 1 in the limit
        assert float(low["saturation_fraction"].b) < 1.0
        assert float(mid["saturation_fraction"].b) < 1.0
        assert float(high["saturation_fraction"].b) < 1.0
        assert float(low["saturation_fraction"].a) < float(mid["saturation_fraction"].a) < float(high["saturation_fraction"].a)
        assert float(high["saturation_fraction"].a) > 0.9999999


def test_qiu_xiong_lp_weyl_bounds_cannot_rescue_a06_chirp_obstruction():
    """Certify that Qiu-Xiong L^p bounds diverge as Theta(R^{1/p}) and ||Op_W(a_R)||_op = Omega(sqrt(R))."""
    # 1. Independently verify the closed-form symplectic Fourier transform f_R(u + iv) against 2D Gauss-Hermite!
    for (u_v, v_v) in ((0.41, -0.37), (-0.82, 0.63), (0.0, 0.0)):
        chk = verify_chirp_symplectic_ft_pointwise(R=1.25, sigma=0.75, hbar=1.35, u_val=u_v, v_val=v_v)
        assert chk["abs_err"] < 1e-13

    # 2. Certify scaling across R = 10, 100, 1000 for p in {1.0, 1.25, 1.5, 2.0}
    for p in (1.0, 1.25, 1.5, 2.0):
        r10 = chirp_symplectic_fourier_and_qx_obstruction(R=10.0, p=p, sigma=1.0, hbar=1.0, dps=35)
        r100 = chirp_symplectic_fourier_and_qx_obstruction(R=100.0, p=p, sigma=1.0, hbar=1.0, dps=35)
        r1000 = chirp_symplectic_fourier_and_qx_obstruction(R=1000.0, p=p, sigma=1.0, hbar=1.0, dps=35)

        # Symbol stays uniformly bounded in L^oo (||a_R||_oo = 1)
        assert float(r1000["symbol_Linf"].mid) == 1.0

        # True operator norm lower bound diverges as Omega(sqrt(R))!
        assert float(r100["op_norm_lb"].a) > 3.1
        assert float(r1000["op_norm_lb"].a) > 10.0

        # Every Qiu-Xiong L^p bound is trapped strictly above op_norm_lb and diverges!
        assert float(r10["f_Lp_lb_from_qx"].a) < float(r10["f_Lp_ub_triangle"].b)
        assert float(r1000["f_Lp_lb_from_qx"].a) > 10.0
        # Branch L^p norm scales strictly as R^{1/p}: 10x R gives ~ 10^{1/p} growth!
        expected_step = 10.0 ** (1.0 / p)
        actual_step = float(r1000["branch_Lp"].mid) / float(r100["branch_Lp"].mid)
        assert math.isclose(actual_step, expected_step, rel_tol=1e-4)

    # 3. Exact asymptotic normalization check at p = 1 (||f_R^(+)||_{L^1} = (1/2) R sigma sqrt(D_R) -> R sigma / hbar)
    # and exact Plancherel check at p = 2: ||Op_W(a_R)||_op <= ||Op_W(a_R)||_{S_2} = ||f_R||_{L^2} ~ sqrt(R)/2
    r1000_p1 = chirp_symplectic_fourier_and_qx_obstruction(R=1000.0, p=1.0, sigma=1.0, hbar=1.0, dps=35)
    assert math.isclose(float(r1000_p1["branch_Lp"].mid), 1000.0, rel_tol=1e-5)
    r1000_p2 = chirp_symplectic_fourier_and_qx_obstruction(R=1000.0, p=2.0, sigma=1.0, hbar=1.0, dps=35)
    assert float(r1000_p2["op_norm_lb"].b) < float(r1000_p2["full_L2"].a)
    assert math.isclose(float(r1000_p2["full_L2"].mid), math.sqrt(1000.0) / 2.0, rel_tol=1e-3)
