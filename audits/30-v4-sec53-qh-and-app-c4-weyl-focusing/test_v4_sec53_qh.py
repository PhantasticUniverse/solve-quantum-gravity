"""Part I witness suite: arXiv:2611.34924v4 Sec. 5.3 & App. D.3 forensic audit."""

from __future__ import annotations

import mpmath as mp
from mpmath import iv
import sympy as sp

from iv_quad import IVJet, iv_cos, iv_exp, iv_log, iv_quad_midpoint, iv_sin
from v4_sec53_qh import (
    a02_nonregular_floor_countermodel,
    affine_clock_decoupling_witness,
    derive_tangherlini_radial_weight,
    free_cap_constant_mode_d42c_witness,
    free_endpoint_d42b_witness,
    tangherlini_negative_q_witness,
    verify_bose_saddle_and_zpe_divergence,
    verify_s2_tensor_harmonic_tj_squared,
    verify_v4_nonaffine_derivation,
)


def test_iv_jet_quadrature_enclosures_and_jet_chain_rules():
    """Verify guaranteed mpmath.iv midpoint-jet enclosures on three analytic integrals."""
    with mp.workdps(35):
        # 1. int_0^1 exp(t) * sin(pi t) dt = pi * (1 + e) / (1 + pi^2)
        exact_1 = mp.pi * (1 + mp.e) / (1 + mp.pi**2)
        enc_1_coarse = iv_quad_midpoint(
            lambda t: iv_exp(t) * iv_sin(t * iv.pi), 0, 1, n_sub=32, dps=35
        )
        enc_1_fine = iv_quad_midpoint(
            lambda t: iv_exp(t) * iv_sin(t * iv.pi), 0, 1, n_sub=128, dps=35
        )
        assert float(enc_1_coarse.a) <= float(exact_1) <= float(enc_1_coarse.b)
        assert float(enc_1_fine.a) <= float(exact_1) <= float(enc_1_fine.b)
        w_coarse = float(enc_1_coarse.delta)
        w_fine = float(enc_1_fine.delta)
        # Midpoint rule remainder is O(h^2): 4x refinement shrinks width by ~16x
        assert w_fine < w_coarse / 10.0

        # 2. int_0^1 log(1 + t) / (1 + t)^2 dt = (1 - log(2)) / 2
        exact_2 = (1 - mp.log(2)) / 2
        enc_2 = iv_quad_midpoint(
            lambda t: iv_log(t + iv.mpf(1)) / ((t + iv.mpf(1)) ** 2), 0, 1, n_sub=64, dps=35
        )
        assert float(enc_2.a) <= float(exact_2) <= float(enc_2.b)
        assert float(enc_2.delta) < 1e-4

        # 3. int_0^1 t^3 * cos(t) / (2 + t) dt verified against 35-dps mp.quad
        exact_3 = mp.quad(lambda t: t**3 * mp.cos(t) / (2 + t), [0, 1])
        enc_3 = iv_quad_midpoint(
            lambda t: (t**3) * iv_cos(t) / (t + iv.mpf(2)), 0, 1, n_sub=64, dps=35
        )
        assert float(enc_3.a) <= float(exact_3) <= float(enc_3.b)
        assert float(enc_3.delta) < 1e-4

        # 4. Negative exponent jet check: int_0^1 (1 + t)^{-2} dt = 1/2
        enc_4 = iv_quad_midpoint(
            lambda t: (t + iv.mpf(1)) ** (-2), 0, 1, n_sub=32, dps=35
        )
        assert float(enc_4.a) <= 0.5 <= float(enc_4.b)


def test_s2_tensor_harmonic_tj_squared_even_and_odd():
    """Verify t_j^2 = (j - 1)(j + 2)/2 directly from S^2 covariant derivatives for j = 2, 3, 4."""
    expected_map = {2: sp.Integer(2), 3: sp.Integer(5), 4: sp.Integer(9)}
    for j, exp_val in expected_map.items():
        res = verify_s2_tensor_harmonic_tj_squared(j)
        assert res["trace_E"] == 0
        assert res["trace_B"] == 0
        assert res["tj2_even"] == exp_val
        assert res["tj2_odd"] == exp_val
        assert res["matches_formula"] is True


def test_v4_nonaffine_derivation_d37_to_d42b():
    """Verify v4 (D.37a-d) -> (D.38) -> (D.40) 1/(8 pi) delta^2 -> (D.41) -> (D.42b)."""
    res = verify_v4_nonaffine_derivation()
    assert res["d37c_bg_residual"] == 0
    assert res["gb_integral"] == 8 * sp.pi
    assert res["q_integrand_diff"] == 0
    assert res["d526_residual"] == 0
    assert res["d42b_ibp_residual"] == 0


def test_free_endpoint_boundary_term_breaks_d42b_with_arbitrary_sign():
    """Verify surviving IBP boundary term breaks v4 (D.42b) when corner/cap data are unclamped."""
    w_pos = free_endpoint_d42b_witness(eps_val=sp.Rational(1, 5), j=2, varpi_eps=sp.S.Zero, g_sign=1)
    w_neg = free_endpoint_d42b_witness(eps_val=sp.Rational(1, 5), j=2, varpi_eps=sp.S.Zero, g_sign=-1)
    w_j5 = free_endpoint_d42b_witness(eps_val=sp.Rational(1, 5), j=5, varpi_eps=sp.S.Zero, g_sign=1)
    w_cap = free_endpoint_d42b_witness(eps_val=sp.Rational(1, 5), j=2, varpi_eps=sp.Rational(3, 1), g_sign=1)

    # Exact IBP identity LHS = RHS + boundary holds in every case
    for w in (w_pos, w_neg, w_j5, w_cap):
        assert w["identity_residual"] == 0

    # With h(1), g(1) != 0 and varpi(eps) = 0, LHS and RHS of (D.42b) even have OPPOSITE signs!
    assert w_pos["lhs"] == sp.Rational(5312, 46875)
    assert w_pos["rhs"] == sp.Rational(-1536, 15625)
    assert w_pos["boundary_term"] == sp.Rational(1984, 9375)
    assert w_pos["lhs"] > 0 and w_pos["rhs"] < 0

    # Flipping g -> -g flips boundary term sign cleanly; boundary term is independent of j!
    assert w_neg["boundary_term"] == -w_pos["boundary_term"]
    assert w_j5["boundary_term"] == w_pos["boundary_term"]

    # Nonzero initial normal connection varpi_I(eps) shifts the corner boundary term linearly
    expected_cap_shift = -(2 / sp.sqrt(2)) * (sp.Rational(1, 5) ** 2) * sp.Integer(3) * (sp.Rational(4, 5) ** 2)
    assert sp.simplify(w_cap["boundary_term"] - w_pos["boundary_term"] - expected_cap_shift) == 0

    # Independent mpmath.iv quadrature check of LHS and RHS for w_pos
    eps_iv = iv.mpf("0.2")
    lhs_iv = iv_quad_midpoint(
        lambda v: (v * v) * ((v - eps_iv) ** 2), eps_iv, iv.mpf(1), n_sub=64, dps=35
    )
    assert float(lhs_iv.a) <= float(w_pos["lhs"].evalf(30)) <= float(lhs_iv.b)


def test_free_cap_constant_mode_breaks_d42c_symplectic_bound():
    """Verify shear-free constant mode h(v) = 1 has Q[h] = 0 yet Omega(h, g) != 0, breaking (D.42c)."""
    for eps_val in (sp.Rational(1, 10), sp.Rational(1, 5), sp.Rational(1, 2)):
        w = free_cap_constant_mode_d42c_witness(eps_val=eps_val, j=3)
        assert w["Q_h"] == 0
        assert sp.N(w["Q_g"]) > 0
        assert sp.simplify(w["omega_raw"] - w["expected_omega_raw"]) == 0
        assert w["omega_raw"] < 0


def test_affine_clock_decouples_from_qh_across_angular_degree():
    """Certify in mpmath.iv that fixed-endpoint Dirichlet modes keep ubar_* fixed while Q_j ~ j^2 -> oo."""
    res = affine_clock_decoupling_witness(eps=0.2, amp=0.05, j_values=(2, 10, 50, 200), dps=35)
    # Affine clock upper bound u_avg / b is independent of j and < 0.801 (within 0.12% of flat 0.8)
    assert float(res["Xi_1"].b) < 0.0012
    assert float(res["clock_upper_over_b"].b) < 0.801
    # Yet Q_j grows quadratically in j by > 1000x from j = 2 to j = 200!
    q2 = res["Q_by_j"][2]
    q10 = res["Q_by_j"][10]
    q50 = res["Q_by_j"][50]
    q200 = res["Q_by_j"][200]
    assert float(q2.b) < 1e-3
    assert float(q10.a) > 3.8 * float(q2.b)
    assert float(q50.a) > 18.0 * float(q10.b)
    assert float(q200.a) > 1000.0 * float(q2.b)

    # Independent high-order Gauss-Legendre verification of I_varpi
    import math
    import numpy as np

    eps_f, amp_f, L_f = 0.2, 0.05, 0.8
    x_raw, w_raw = np.polynomial.legendre.leggauss(200)
    u_g = 0.5 * (x_raw + 1.0)
    w_g = 0.5 * w_raw
    v_g = eps_f + L_f * u_g
    # Nested Gauss-Legendre on [eps, v_i] for each outer node v_i (completely independent of closed antiderivative!)
    t_inner = 0.5 * (x_raw[None, :] + 1.0)
    w_inner = 0.5 * w_raw[None, :]
    w_pts = eps_f + (v_g[:, None] - eps_f) * t_inner
    h_w = amp_f * np.sin(math.pi * (w_pts - eps_f) / L_f)
    int_wh = (v_g - eps_f) * np.sum(w_inner * w_pts * h_w, axis=1)
    h_v = amp_f * np.sin(math.pi * u_g)
    w_prof = -0.5 * h_v + int_wh / (v_g**2)
    i_varpi_direct = float(L_f * np.sum(w_g * w_prof**2))
    assert float(res["I_varpi"].a) <= i_varpi_direct <= float(res["I_varpi"].b)


def test_ageev_tangherlini_horizon_sign_change_and_negative_q_witness():
    """Verify Ageev's Schwarzschild-Tangherlini weight v(v^{m-1} - a_0) and Q_ST < 0 at R = b in D = 4, 5, 6."""
    v = sp.symbols("v", positive=True)
    for D in (4, 5, 6):
        m = D - 2
        der = derive_tangherlini_radial_weight(D)
        assert der["norm_dv"] == 0
        assert der["norm_n"] == 0
        assert der["inner_n_dv"] == -1
        assert der["matches_ageev"] is True

        # Sign change at v = a_0^{1/(m-1)} = b/R: positive for v > b/R, negative for v < b/R
        w_hor = der["horizon_weight_at_a0_1"]
        assert sp.simplify(w_hor - v * (v ** (m - 1) - 1)) == 0
        assert float(w_hor.subs(v, sp.Rational(1, 2))) < 0
        assert float(w_hor.subs(v, sp.Rational(1, 1))) == 0

        # Flat-space control (a_0 = 0): strictly positive Q_flat > 0
        q_flat = tangherlini_negative_q_witness(D, k_freq=10, j=2, eps=0.2, a0=0.0, dps=35)
        assert float(q_flat["Q_radial"].a) > 0.0
        assert float(q_flat["Q_total"].a) > 0.0

        # Horizon cut R = b (a_0 = 1): strictly negative Q_ST < 0, scaling like -k^2
        q_hor_10 = tangherlini_negative_q_witness(D, k_freq=10, j=2, eps=0.2, a0=1.0, dps=35)
        q_hor_20 = tangherlini_negative_q_witness(D, k_freq=20, j=2, eps=0.2, a0=1.0, dps=35)
        assert float(q_hor_10["Q_angular"].a) > 0.0
        assert float(q_hor_10["Q_radial"].b) < -10.0
        assert float(q_hor_10["Q_total"].b) < -10.0
        # Doubling frequency roughly quadruples the negative radial energy
        assert float(q_hor_20["Q_total"].b) < 3.5 * float(q_hor_10["Q_total"].a)

    # Independent direct quadrature check of D = 4 horizon radial AND angular integrals at k = 10
    import math
    import numpy as np

    eps_f, L_f = 0.2, 0.8
    x_raw, w_raw = np.polynomial.legendre.leggauss(200)
    u_g = 0.5 * (x_raw + 1.0)
    w_g = 0.5 * w_raw
    v_g = eps_f + L_f * u_g
    t_in = 0.5 * (x_raw[None, :] + 1.0)
    w_in = 0.5 * w_raw[None, :]
    w_pts = eps_f + (v_g[:, None] - eps_f) * t_in
    omega_f = 10.0 * math.pi / L_f
    h_w = np.sin(omega_f * (w_pts - eps_f))
    h_v = np.sin(omega_f * (v_g - eps_f))
    hp_v = omega_f * np.cos(omega_f * (v_g - eps_f))
    q_rad_direct = float(L_f * np.sum(w_g * v_g * (v_g - 1.0) * (hp_v**2) / 8.0))
    int_wh = (v_g - eps_f) * np.sum(w_in * w_pts * h_w, axis=1)
    T2_h = h_v - 2.0 * int_wh / (v_g**2)
    q_ang_direct = float(L_f * np.sum(w_g * (2.0 / 4.0) * (T2_h**2)))
    q4 = tangherlini_negative_q_witness(4, k_freq=10, j=2, eps=0.2, a0=1.0, dps=35)
    assert float(q4["Q_radial"].a) <= q_rad_direct <= float(q4["Q_radial"].b)
    assert float(q4["Q_angular"].a) <= q_ang_direct <= float(q4["Q_angular"].b)


def test_vacuum_zpe_divergence_bose_saddle_and_a02_nonregular_floor_gap():
    """Verify v4 (D.45)-(D.46b) saddle, sum nu_i / 2 = +oo divergence, and A02 weight-floor gap."""
    s, Q_star, beta, C_const, m_var, M_cut = sp.symbols(
        "s Q_star beta C_const m_var M_cut", positive=True
    )
    bs = verify_bose_saddle_and_zpe_divergence()
    assert sp.simplify(bs["laplace_m"] - 6 * C_const * s**3 / (beta**3 * m_var**3)) == 0
    assert bs["coeff_bose"] == sp.pi**4 / 15
    # Verify exact (s * Q_*)^{3/4} scaling of the saddle bound
    ratio_exponent = sp.simplify(bs["val_opt"] / (C_const ** sp.Rational(1, 4) * (s * Q_star) ** sp.Rational(3, 4)))
    assert ratio_exponent.is_number and float(ratio_exponent.evalf()) > 0
    # Verify exact M^{4/3} / s divergence of vacuum zero-point energy lower integral
    assert sp.simplify(bs["zpe_lower_int"] - sp.Rational(3, 8) * M_cut ** sp.Rational(4, 3) / (C_const ** sp.Rational(1, 3) * s)) == 0

    # A02 gap countermodel: fixed strictly positive R_2^reg >= D.49 bound while f_V -> 0, R_V(2) -> 0
    m1 = a02_nonregular_floor_countermodel(s_star=4.0, n_nonreg=100, w_nonreg=0.1, dps=35)
    m2 = a02_nonregular_floor_countermodel(s_star=4.0, n_nonreg=10000, w_nonreg=0.01, dps=35)
    m3 = a02_nonregular_floor_countermodel(s_star=4.0, n_nonreg=1000000, w_nonreg=0.001, dps=35)

    for m in (m1, m2, m3):
        # Regular sector obeys v4 (D.49) strictly with identical positive floor
        assert float(m["D49_lower_bound"].a) > 0.0
        assert float(m["R2_reg"].a) >= float(m["D49_lower_bound"].b)

    # Non-regular trace drives f_V and R_V(2) strictly to 0 despite fixed R_2^reg > 0!
    assert float(m1["f_V"].a) > float(m2["f_V"].b) > float(m3["f_V"].b)
    assert float(m3["f_V"].b) < 0.005
    assert float(m3["R_V_2"].b) < 2e-6
    # Verify exact bound R_V(2) >= f_V^2 * R_2^reg
    assert float(m2["R_V_2"].a) >= float((m2["f_V"] ** 2 * m2["R2_reg"]).a) - 1e-12
