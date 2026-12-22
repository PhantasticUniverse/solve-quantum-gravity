"""Pytest Layer 1 witnesses for matched-collar SUSY, intertwining, and certified negative modes."""

from __future__ import annotations

from dataclasses import FrozenInstanceError
from fractions import Fraction

import mpmath as mp
import pytest
import sympy as sp
from mpmath import iv

from collar_susy_and_negmodes import (
    TRIALS,
    RayleighCertificate,
    TrialSpec,
    _analytic_end_bounds,
    _interval_partition,
    _trial_values,
    certify_all_12_rayleigh_ritz,
    certify_rayleigh_ritz,
    cone_product_operators_and_intertwining,
    radial_operator_and_susy_symbolic,
    sign_changing_curvature_witness,
    unified_completed_square_symbolic,
)


def test_exact_susy_factorizations_partners_and_brane_positivity():
    """Verify A^dag A = L[f;-s], B^dag B = L[f;+s], B_{k,s} = A_{k,s-1}^dag, and |c|=|s| positivity."""
    res = radial_operator_and_susy_symbolic()
    assert res["ibp_A"] == 0
    assert res["ibp_B"] == 0
    assert res["factor_A"] == 0
    assert res["factor_B"] == 0
    assert res["partner_B_eq_Adag"] == 0
    assert res["partner_Bdag_eq_A"] == 0
    assert res["ghost_to_chA"] == 0
    assert res["scalar_to_chB"] == 0

    brane_facs = res["brane_factorizations"]
    assert len(brane_facs) == 6
    for key, diff_expr in brane_facs.items():
        assert diff_expr == 0, f"Factorization residual nonzero in {key}: {diff_expr}"

    # Regular tip-normalized zero-energy solutions in k = s channel
    assert res["A_on_um"] == 0
    assert res["B_on_up"] == 0
    assert res["L_on_um"] == 0
    assert res["L_on_up"] == 0


def test_cone_product_couplings_diffeo_intertwining_and_corrected_chd_commutator():
    """Verify C_{alpha,delta} x R^2 couplings, direct 4D Ch.C Hessian, Ch.A intertwining, and Ch.D commutator."""
    res = cone_product_operators_and_intertwining()
    K = res["K_sym"]

    # Exact diagonal curvature couplings on C_{alpha,delta} x R^2
    assert res["M_lich"] == sp.diag(4 * K, 4 * K, K, K, K, K, 0, 0, 0, 0)
    assert res["M_eh"] == sp.diag(2 * K, 2 * K, K, K, K, K, 2 * K, 2 * K, 0, 0)
    assert res["M_brane"] == sp.diag(2 * K, 2 * K, K, K, K, K, 0, 0, 0, 0)
    assert res["V_gh"] == sp.diag(-K, -K, 0, 0)

    # Independent direct 4D O(eps^2) Ch.C Hessian and off-shell pure-gauge obstruction
    assert res["eh_chc_residual"] == 0
    pg_expr = res["eh_pure_gauge_xx"]
    assert pg_expr != 0
    pg_num, pg_den = sp.fraction(sp.together(pg_expr))
    r_pg = pg_den.args[0]
    f_pg = pg_den.func
    xi_pg = next(iter(pg_num.atoms(sp.Function) - {f_pg(r_pg)})).func
    pg_eval = sp.simplify(pg_expr.subs({f_pg(r_pg): r_pg**3, xi_pg(r_pg): r_pg**2}).doit())
    assert sp.simplify(pg_eval - 18 / r_pg) == 0
    assert res["brane_compensated_pure_gauge_xx"] == 0
    assert res["delta_l_flat_pg"] == sp.diag(-16, -16)

    # Exact 2D helicity Bochner Laplacian, Ch.A formal diffeomorphism intertwining,
    # and corrected Ch.D divergence commutator (+2 K div(xi) + 2 K' xi_r)
    assert res["vec_bochner_plus_diff"] == 0
    assert res["vec_bochner_minus_diff"] == 0
    assert res["l_ct_eq_A_diff"] == 0
    assert res["chA_intertwine_eh"] == 0
    assert res["chA_intertwine_lich"] == 0
    assert res["chD_div_comm_residual"] == 0

    # Krein-ghost Ch.D BRST domain obstruction on sharp cone f(r) = alpha * r inside the
    # tip-L^2 limit-circle window 1/2 < alpha < 1 (where 0 < nu = (1 - alpha)/alpha < 1 so
    # u_K = r^{-nu} lies in L^2(r dr); at alpha <= 1/2, nu >= 1 and u_K already exits L^2).
    # Formal Ch.A intertwining does NOT imply Q(D_ghost) subset D_graviton in Ch.D!
    alpha_c, nu_c, r_pos, R_cut = res["alpha_c"], res["nu_c"], res["r_pos"], res["R_cut"]
    assert res["chD_div_eq_neg_B"] == 0
    # Krein ghost u_K = r^{-nu}: Ch.A image vanishes, Ch.D image = -2*nu*r^{-nu-1} is non-L^2 at the tip
    assert res["A_11_uK"] == 0
    assert sp.simplify(res["B_11_uK"] - 2 * nu_c * r_pos ** (-nu_c - 1)) == 0
    assert sp.simplify(res["two_div_uK"] - (-2 * nu_c * r_pos ** (-nu_c - 1))) == 0
    assert sp.simplify(res["krein_chD_l2_exponent"] - (1 - 2 / alpha_c)) == 0
    # Strictly < -1 throughout the tip-L^2 limit-circle window 1/2 < alpha < 1
    for a_val in (sp.Rational(3, 5), sp.Rational(3, 4), sp.Rational(9, 10)):
        nu_val = (1 - a_val) / a_val
        assert 0 < nu_val < 1
        assert res["krein_chD_l2_exponent"].subs(alpha_c, a_val) < -1
        assert res["friedrichs_chA_l2_exponent"].subs(alpha_c, a_val) > -1
    # Friedrichs ghost u_F = r^{+nu}: Ch.D image vanishes, Ch.A image = +2*nu*r^{nu-1} is in L^2(r dr)
    assert sp.simplify(res["friedrichs_chA_l2_exponent"] - (2 / alpha_c - 3)) == 0
    assert res["B_11_uF"] == 0
    assert res["two_div_uF"] == 0
    assert sp.simplify(res["A_11_uF"] - 2 * nu_c * r_pos ** (nu_c - 1)) == 0
    assert sp.simplify(res["friedrichs_chA_l2_norm"] - 2 * nu_c * R_cut ** (2 * nu_c)) == 0


def test_unified_completed_square_theorem_and_sign_changing_collar_witness():
    """Certify unified completed-square identity (k=s), affine-tail Ch.C trial, and sign-changing witness."""
    res = unified_completed_square_symbolic()
    assert res["identity_residual"] == 0
    assert res["cutoff_trial_residual"] == 0
    assert res["chC_coeff_s2_minus_c2"] == -4
    assert res["chA_lich_coeff_s2_minus_c2"] == -12
    assert res["chc_affine_residual"] == 0

    alpha, R0, L = res["alpha"], res["R0"], res["L"]
    expected_conical = 2 * (1 - alpha) + alpha / sp.log(L / R0)
    assert sp.simplify(res["chc_conical"] - expected_conical) == 0

    # Sign-changing curvature witness: Phi'' takes BOTH signs, yet Q[u_c * chi_L] < 0 in both channels
    w = sign_changing_curvature_witness(alpha=2.0, gamma=3.0)
    w_default = sign_changing_curvature_witness()
    assert w_default == w
    assert abs(w["min_phi_over_x"] - 1.0330215487629169) < 1e-10
    assert abs(w["phi_pp_at_0p3"] - 4.458662547931023) < 1e-10
    assert abs(w["phi_pp_at_1p3"] - (-4.043628485711439)) < 1e-10
    assert abs(w["q_deltaL_chA"] - (-0.38776458946199666)) < 1e-10
    assert abs(w["rayleigh_deltaL_chA"] - (-24.380195370070936)) < 1e-9
    assert abs(w["q_bare_chC"] - (-0.5119307663601618)) < 1e-10
    assert abs(w["rayleigh_bare_chC"] - (-6.508398263659608)) < 1e-9
    assert w["q_deltaL_chA"] < -0.35
    assert w["rayleigh_deltaL_chA"] < -20.0
    assert w["q_bare_chC"] < -0.50
    assert w["rayleigh_bare_chC"] < -6.0


def test_12_certified_40dps_interval_rayleigh_ritz_enclosures():
    """Certify all 12 outward-rounded 40-dps mpmath.iv enclosures proving lambda_min <= -mu_cert/delta^2."""
    # Immutability contract on dataclasses
    spec0 = TRIALS["Delta_L Ch.A"]
    with pytest.raises(FrozenInstanceError):
        spec0.p = Fraction(1, 2)  # type: ignore[misc]

    # Direct checks of interval partition coverage (no gaps/overlaps) and analytic derivative
    cells_def = _interval_partition()
    assert len(cells_def) == 3328
    assert cells_def[0][0] == Fraction(1, 1024)
    assert cells_def[-1][1] == Fraction(128)
    for i in range(len(cells_def) - 1):
        assert cells_def[i][1] == cells_def[i + 1][0]

    prev_dps = iv.dps
    iv.dps = 40
    try:
        x_pt = iv.mpf(3) / 2
        h_fd = iv.mpf(1) / 2**20
        u_pt, ux_pt = _trial_values(x_pt, TRIALS["bare EH+gf Ch.C"])
        u_p, _ = _trial_values(x_pt + h_fd, TRIALS["bare EH+gf Ch.C"])
        u_m, _ = _trial_values(x_pt - h_fd, TRIALS["bare EH+gf Ch.C"])
        fd_ux = (u_p - u_m) / (2 * h_fd)
        assert abs(float(ux_pt.a) - float(fd_ux.a)) < 1e-10
        assert abs(float(ux_pt.b) - float(fd_ux.b)) < 1e-10

        # Direct macroscopic checks of _analytic_end_bounds (verifying near/tail upper bounds)
        for prof, exp_qe, exp_de in (
            ("rational_fps", 0.32391136216669214, 4.8209405675014025),
            ("hyperbolic_tanh", 0.32391136216669214, 4.017450472917836),
        ):
            qe, de = _analytic_end_bounds(
                prof, Fraction(6, 5), 2, TRIALS["Delta_L Ch.A"], h=Fraction(1, 4), cutoff=Fraction(4)
            )
            assert abs(float(qe.b) - exp_qe) < 1e-12
            assert abs(float(de.b) - exp_de) < 1e-12

        # Cross-check tail Gaussian moment formulas against direct 30-dps quadrature on [4, inf)
        prev_mp_dps = mp.mp.dps
        mp.mp.dps = 30
        try:
            a_f = mp.mpf(6) / 5
            tr = TRIALS["Delta_L Ch.A"]
            p_f = mp.mpf(tr.p.numerator) / tr.p.denominator
            eps_f = mp.mpf(tr.eps.numerator) / tr.eps.denominator
            h_f = mp.mpf(1) / 4
            R_f = mp.mpf(4)
            alg_f = (1 + R_f**2) ** (-2 * p_f)
            iz_quad = mp.quad(lambda z: z * mp.exp(-2 * eps_f * z**2), [R_f, 16, mp.inf])
            iz3_quad = mp.quad(lambda z: z**3 * mp.exp(-2 * eps_f * z**2), [R_f, 16, mp.inf])
            iinv_upper = iz_quad / R_f**2
            q_near_ref = a_f * (p_f + eps_f) ** 2 * h_f**4 + 4 * (a_f - 1) ** 2 * h_f**4 / 4
            d_near_ref = a_f * a_f * h_f**2 / 2
            q_tail_ref = 4 * a_f * alg_f * (
                eps_f**2 * iz3_quad + 2 * eps_f * p_f * iz_quad + p_f**2 * iinv_upper
            ) + 4 * (a_f - 1) ** 2 * alg_f * iinv_upper
            d_tail_ref = a_f * a_f * alg_f * iz_quad
            qe_chk, de_chk = _analytic_end_bounds(
                "rational_fps", Fraction(6, 5), 2, tr, h=Fraction(1, 4), cutoff=Fraction(4)
            )
            assert abs(float(qe_chk.b) - float(q_near_ref + q_tail_ref)) < 1e-12
            assert abs(float(de_chk.b) - float(d_near_ref + d_tail_ref)) < 1e-12
        finally:
            mp.mp.dps = prev_mp_dps
    finally:
        iv.dps = prev_dps

    certs = certify_all_12_rayleigh_ritz()
    assert len(certs) == 12
    with pytest.raises(FrozenInstanceError):
        certs[0].s = 0  # type: ignore[misc]

    # Exact certified enclosures (q_upper, d_upper, mu_cert) and outward-rounded PROOF.md table thresholds
    expected = {
        ("rational_fps", Fraction(6, 5), "Delta_L Ch.A"): (2, 4, -0.0917926755332645, 5.17280906673073, 0.017745227853785538, -0.091792, 5.172810, 1.7745e-2),
        ("rational_fps", Fraction(6, 5), "bare EH+gf Ch.C"): (0, 2, -0.029070696675168036, 36.74473040397078, 0.0007911528090032346, -0.029070, 36.744731, 7.9115e-4),
        ("hyperbolic_tanh", Fraction(6, 5), "Delta_L Ch.A"): (2, 4, -0.13867042056025494, 4.987467941003278, 0.027803771813791366, -0.138670, 4.987468, 2.7803e-2),
        ("hyperbolic_tanh", Fraction(6, 5), "bare EH+gf Ch.C"): (0, 2, -0.06223978297278496, 36.38702520009445, 0.0017104938540736605, -0.062239, 36.387026, 1.7104e-3),
        ("gaussian_erf", Fraction(6, 5), "Delta_L Ch.A"): (2, 4, -0.1599937960352703, 4.916497417198385, 0.032542231279446325, -0.159993, 4.916498, 3.2542e-2),
        ("gaussian_erf", Fraction(6, 5), "bare EH+gf Ch.C"): (0, 2, -0.07464679881591278, 36.30729328233154, 0.0020559725627423363, -0.074646, 36.307294, 2.0559e-3),
        ("rational_fps", Fraction(2, 1), "Delta_L Ch.A"): (2, 4, -0.8177523588750495, 10.027872025877494, 0.08154794524349664, -0.817752, 10.027873, 8.1547e-2),
        ("rational_fps", Fraction(2, 1), "bare EH+gf Ch.C"): (0, 2, -0.7789418040601584, 63.602200518023565, 0.0122470889012625, -0.778941, 63.602201, 1.2247e-2),
        ("hyperbolic_tanh", Fraction(2, 1), "Delta_L Ch.A"): (2, 4, -0.1585642454431982, 8.312446568338796, 0.01907552056300153, -0.158564, 8.312447, 1.9075e-2),
        ("hyperbolic_tanh", Fraction(2, 1), "bare EH+gf Ch.C"): (0, 2, -1.1281156787012676, 60.64504200015742, 0.0186019440583179, -1.128115, 60.645043, 1.8601e-2),
        ("gaussian_erf", Fraction(2, 1), "Delta_L Ch.A"): (2, 4, -0.08541528193191607, 7.957593949314331, 0.010733807539812446, -0.085415, 7.957594, 1.0733e-2),
        ("gaussian_erf", Fraction(2, 1), "bare EH+gf Ch.C"): (0, 2, -1.1901507579169068, 60.246382411342886, 0.01975472568279604, -1.190150, 60.246383, 1.9754e-2),
    }

    seen = set()
    for cert in certs:
        key = (cert.profile, cert.alpha, cert.operator)
        seen.add(key)
        exp_s, exp_c, exp_q, exp_d, exp_mu, pub_q, pub_d, pub_mu = expected[key]
        assert cert.s == exp_s
        assert cert.k == exp_s
        assert cert.c_curv == exp_c
        assert cert.finite_cells == 3328
        assert cert.cutoff == Fraction(128)
        assert cert.q_upper < 0.0
        assert cert.d_upper > 0.0
        assert abs(cert.q_upper - exp_q) <= 1e-6 * abs(exp_q)
        assert abs(cert.d_upper - exp_d) <= 1e-6 * abs(exp_d)
        assert abs(cert.mu_cert - exp_mu) <= 1e-6 * abs(exp_mu)
        # Verify published PROOF.md table values round strictly outward (never overstating margins)
        assert cert.q_upper <= pub_q
        assert cert.d_upper <= pub_d
        assert cert.mu_cert >= pub_mu
        assert cert.mu_cert <= (-cert.q_upper) / cert.d_upper + 1e-12
    assert seen == set(expected.keys())

    # Strict ULP outward-rounding direction check (kills nextafter +inf <-> -inf reversals!)
    prev_iv_dps2 = iv.dps
    prev_mp_dps2 = mp.mp.dps
    iv.dps = 40
    mp.mp.dps = 50
    try:
        c_dir = certify_rayleigh_ritz("rational_fps", Fraction(6, 5), "Delta_L Ch.A", 2, 4, partition_scale=1)
        from collar_susy_and_negmodes import _iv_fraction, _iv_hull, _profile_integrand
        integrand_dir = _profile_integrand("rational_fps", Fraction(6, 5), 2, 4, TRIALS["Delta_L Ch.A"])
        q_s = iv.mpf(0)
        d_s = iv.mpf(0)
        for lo_c, hi_c in _interval_partition(1):
            q_cell, d_cell = integrand_dir(_iv_hull(lo_c, hi_c))
            w_c = _iv_fraction(hi_c - lo_c)
            q_s += q_cell * w_c
            d_s += d_cell * w_c
        q_e, d_e = _analytic_end_bounds("rational_fps", Fraction(6, 5), 2, TRIALS["Delta_L Ch.A"])
        q_up_ref = (q_s + q_e).b
        d_up_ref = (d_s + d_e).b
        mu_a_ref = ((-q_up_ref) / d_up_ref).a
        assert mp.mpf(c_dir.q_upper) > mp.mpf(q_up_ref)
        assert mp.mpf(c_dir.d_upper) > mp.mpf(d_up_ref)
        assert mp.mpf(c_dir.mu_cert) < mp.mpf(mu_a_ref)
    finally:
        iv.dps = prev_iv_dps2
        mp.mp.dps = prev_mp_dps2

    # Default partition_scale parity on single certificate call
    single_def = certify_rayleigh_ritz("rational_fps", Fraction(6, 5), "Delta_L Ch.A", 2, 4)
    assert single_def == certs[0]
