"""Pytest Layer 1 witnesses for Audit 39 Module 1: noncommuting isospectral focusing family,
certified mpmath.iv Taylor-exponential enclosures, exact 65-vs.-infinity theorem, and
perturbation stability.
"""

from __future__ import annotations

from fractions import Fraction
import math

import mpmath as mp
import numpy as np
import sympy as sp

from focusing_intervals import (
    _block_matrix_gl,
    _cauchy_tail_interval,
    _iv_hi_exact,
    _iv_lo_exact,
    _to_exact_iv,
    analytic_excess_bounds,
    analytic_focusing_family_symbolic,
    analytic_lam_min_bounds,
    block_eigenvalues_gl,
    block_eigenvalues_iv,
    certify_rank_65_vs_infinity,
    cross_check_iv_vs_gl,
    perturbation_stability_witnesses,
    taylor_exp_integral_complex_iv,
    taylor_exp_integral_real_iv,
)


def test_focusing_family_symbolic_monotonicity_isospectrality_and_asymptotics():
    """Certify exact SymPy Loewner nondecreasing monotonicity (d_t Xi >= (7/8)I on the
    rotation region 2/6 < t < 5/6, rank-1 nonnegative on (0, 1/6), 0 on (1/6, 2/6) and
    (5/6, 1)), isospectrality, plateau noncommutation, C_a = (4e - 7)/6, weighted
    Cauchy-Schwarz A_2 - A_1^2/A_0, and strict monotonicity of the analytic tail bound
    for all n >= 2.
    """
    res = analytic_focusing_family_symbolic()
    s = res["symbols"]
    u, a, m, r, theta, lam, x = s["u"], s["a"], s["m"], s["r"], s["theta"], s["lam"], s["x"]

    # 1. Smoothstep S(u) = 3 u^2 - 2 u^3 and shifted cubic on [-1, 1]
    assert res["S_endpoints"] == (0, 1, 0, 0)
    assert sp.simplify(res["S_prime"] - 6 * u * (1 - u)) == 0
    assert res["S_prime_max"] == sp.Rational(3, 2)
    assert res["S_prime_identity"] == 0
    assert res["g_prime_max"] == 9
    y = list(res["S_on_m1_1"].free_symbols)[0]
    assert sp.simplify(res["S_on_m1_1"] - (sp.Rational(1, 2) + sp.Rational(3, 4) * y - sp.Rational(1, 4) * y**3)) == 0

    # 2. Projector derivative eigenvalues {-1, +1} and rotation monotonicity >= 7/8 I
    assert res["dP_dphi_match"] == sp.zeros(2, 2)
    assert res["dP_dphi_eigs"] == {sp.Integer(-1): 1, sp.Integer(1): 1}
    assert res["P_phi_double_diff"] == sp.zeros(2, 2)
    assert res["P_phi_idem_diff"] == sp.zeros(2, 2)
    assert res["rot_min_floor"] == sp.Rational(7, 8)
    # Margin above 7/8 is exact and strictly positive for all m > 0, n >= 2, d >= 0
    n_sym = [sym for sym in res["rot_margin_above_7_8"].free_symbols if sym.name == "n"][0]
    d_sym = [sym for sym in res["rot_margin_above_7_8"].free_symbols if sym.name == "d"][0]
    expected_margin = 9 * (n_sym**d_sym * (m + 1) - m) / (8 * n_sym**d_sym * (m + 1))
    assert sp.simplify(res["rot_margin_above_7_8"] - expected_margin) == 0
    for m_val, d_val in ((1, 0), (10, 0), (50, 2)):
        val = float(res["rot_margin_above_7_8"].subs({m: m_val, n_sym: 2, d_sym: d_val}))
        assert val > 0.0

    # 3. Identical instantaneous spectrum {a, a + m r} independent of angle/d, final diag(1 + m, 1)
    assert sp.simplify(res["Xi_charpoly"] - (lam - a) * (lam - a - m * r)) == 0
    assert res["Xi_final"] == sp.Matrix([[1 + m, 0], [0, 1]])

    # 4. Nonzero plateau commutator [P_0, P_theta], plateau sum P_0 + P_theta, pointwise exp(Xi)
    assert res["comm_diff"] == sp.zeros(2, 2)
    assert float(res["comm_P0_Pth"][0, 1].subs(theta, sp.Rational(1, 16))) > 0.06
    assert res["sum_poly_diff"] == 0
    assert res["exp_Xi_diff"] == sp.zeros(2, 2)
    assert sp.simplify(res["cos_lower_margin"] - theta**2 * (6 - theta**2) / 24) == 0

    # 5. Exact C_a = (4e - 7)/6, A_0 = (2e - 1)/3, weighted Cauchy-Schwarz A_2 - A_1^2/A_0
    assert res["C_a_diff"] == 0
    assert sp.simplify(res["A_0"] - (2 * sp.E - 1) / 3) == 0
    assert abs(res["weighted_cs_float"] - 0.27351144226981333) < 1e-14
    assert res["schur_coeff_diff"] == 0

    # 6. Analytic L_lo / L_hi formulas and strict monotonicity of tail bound for all x >= 2
    assert res["L_lo_diff"] == 0
    assert res["L_hi_diff"] == 0
    assert res["f_tail_deriv_diff"] == 0
    assert sp.simplify(res["f_tail_monotone_threshold"] - sp.exp(sp.Rational(5, 12))) == 0
    # Spot check exact positive derivatives at x = 2 and x = 150
    assert abs(float(res["f_tail_deriv"].subs(x, 2).evalf()) - 0.00019660123467541107) < 1e-12
    assert abs(float(res["f_tail_deriv"].subs(x, 150).evalf()) - 0.08666944527880456) < 1e-12


def test_interval_certified_blocks_cross_check_gl_and_equality_regime():
    """Certify independent mpmath.iv Taylor-exponential enclosures against Gauss-Legendre
    quadrature across n = 2..4096 and d in {0, 3/2, 2}, including np.int64 safety,
    zero-rotation negative control, and weighted Cauchy-Schwarz asymptotic approach.
    """
    # 1. Exact closed-form & outward-containment checks of the Taylor-exponential integrator
    #    and standalone Cauchy tail helper (with ambient mp.mp.dps left at default 15 to verify
    #    that outward rounding never suffers ambient-precision truncation!).
    old_iv = mp.iv.dps
    mp.iv.dps = 60
    try:
        a_iv = mp.iv.mpf("0.7")
        b_iv = mp.iv.mpf("1.3")
        val_iv, tail_hi = taylor_exp_integral_real_iv(a_iv, b_iv, mp.iv.mpf(0), mp.iv.mpf(0), N=140, R=2)
        with mp.workdps(120):
            exact_lin_120 = mp.exp(mp.mpf("0.7")) * mp.sinh(mp.mpf("1.3")) / mp.mpf("1.3")
            val_lo_120 = mp.mpf(val_iv.a)
            val_hi_120 = mp.mpf(val_iv.b)
            assert val_lo_120 <= exact_lin_120 <= val_hi_120
            assert val_hi_120 - val_lo_120 < mp.mpf("1e-40")
            assert tail_hi < mp.mpf("1e-40")

        # Direct Cauchy remainder outward containment (odd N -> N_even rounding & symmetric interval)
        tail_sym_iv, tail_sym_hi = _cauchy_tail_interval(mp.iv.mpf(2), 11, R=2)
        with mp.workdps(120):
            exact_tail_120 = mp.exp(mp.mpf(2)) / (mp.mpf(13) * mp.mpf("0.75") * (mp.mpf(2) ** 12))
            assert tail_sym_hi >= exact_tail_120  # strictly outward (never rounded down!)
            assert mp.mpf(tail_sym_iv.a) <= -exact_tail_120
            assert mp.mpf(tail_sym_iv.b) >= exact_tail_120
            assert mp.mpf(tail_sym_iv.a) == -tail_sym_hi
            assert mp.mpf(tail_sym_iv.b) == tail_sym_hi
            assert (tail_sym_hi - exact_tail_120) / exact_tail_120 < mp.mpf("1e-55")

        # Full nonzero-p2, nonzero-p3 real & complex cubic checks against 120-dps reference
        vr, tr_hi = taylor_exp_integral_real_iv(
            mp.iv.mpf("0.2"), mp.iv.mpf("0.3"), mp.iv.mpf("0.4"), mp.iv.mpf("0.1"), N=40, R=2
        )
        with mp.workdps(120):
            exact_r_120 = mp.quad(
                lambda xx: mp.exp(
                    mp.mpf("0.2") + mp.mpf("0.3") * xx + mp.mpf("0.4") * xx**2 + mp.mpf("0.1") * xx**3
                ),
                [-1, 1],
            ) / 2
            assert mp.mpf(vr.a) <= exact_r_120 <= mp.mpf(vr.b)
            assert abs(mp.mpf(vr.mid) - exact_r_120) < mp.mpf("1e-11")
            expected_tr_120 = mp.exp(
                mp.mpf("0.2") + mp.mpf("0.3") * 2 + mp.mpf("0.4") * 4 + mp.mpf("0.1") * 8
            ) / (mp.mpf(41) * mp.mpf("0.75") * (mp.mpf(2) ** 40))
            assert tr_hi >= expected_tr_120
            assert (tr_hi - expected_tr_120) / expected_tr_120 < mp.mpf("1e-55")

        vc, tc_hi = taylor_exp_integral_complex_iv(
            mp.iv.mpc("0.2", "0.1"),
            mp.iv.mpc("0.3", "0.2"),
            mp.iv.mpc("0.4", "-0.1"),
            mp.iv.mpc("0.0", "0.15"),
            N=40,
            R=2,
        )
        with mp.workdps(120):
            exact_c_120 = mp.quad(
                lambda xx: mp.exp(
                    mp.mpc("0.2", "0.1")
                    + mp.mpc("0.3", "0.2") * xx
                    + mp.mpc("0.4", "-0.1") * xx**2
                    + mp.mpc("0.0", "0.15") * xx**3
                ),
                [-1, 1],
            ) / 2
            assert mp.mpf(vc.real.a) <= exact_c_120.real <= mp.mpf(vc.real.b)
            assert mp.mpf(vc.imag.a) <= exact_c_120.imag <= mp.mpf(vc.imag.b)
            expected_logM_c_120 = (
                mp.mpf("0.2")
                + mp.hypot(mp.mpf("0.3"), mp.mpf("0.2")) * 2
                + mp.hypot(mp.mpf("0.4"), mp.mpf("-0.1")) * 4
                + mp.mpf("0.15") * 8
            )
            expected_tc_120 = mp.exp(expected_logM_c_120) / (mp.mpf(41) * mp.mpf("0.75") * (mp.mpf(2) ** 40))
            assert tc_hi >= expected_tc_120
            assert (tc_hi - expected_tc_120) / expected_tc_120 < mp.mpf("1e-55")
    finally:
        mp.iv.dps = old_iv

    # 2. Pure Python / np.int64 safety and exact binary float conversion in _to_exact_iv
    iv_half = _to_exact_iv(0.5)
    assert mp.mpf(iv_half.a) == mp.mpf("0.5") and mp.mpf(iv_half.b) == mp.mpf("0.5")
    iv_np64 = block_eigenvalues_iv(np.int64(128), np.int64(0), dps=60, N0=240, Nrot=80)
    gl_np64 = block_eigenvalues_gl(np.int64(128), np.int64(0), order=48)
    assert abs(iv_np64["lam_min_mid"] - gl_np64[0]) / iv_np64["lam_min_mid"] < 1e-13

    # 3. Full 36 power-of-two block cross-check across n = 2..4096 and d in {0, 3/2, 2}
    cc = cross_check_iv_vs_gl()
    assert len(cc["records"]) == 36
    assert cc["max_rel_err_min"] < 1e-13
    assert cc["max_rel_err_max"] < 1e-13
    assert cc["max_width_min"] < 1e-18
    assert cc["max_width_max"] < 1e-18

    by_key = {(r["n"], r["d"]): r for r in cc["records"]}

    # Exact outward-rounded sandwich 1 + L_lo <= lam_min <= 1 + L_hi at EVERY (n, d) block
    for r in cc["records"]:
        assert r["analytic_lam_lo"] <= r["lam_min_lo"]
        assert r["lam_min_hi"] <= r["analytic_lam_hi"]
        assert r["lam_min_lo"] > mp.mpf(1)
        assert r["lam_max_lo"] > r["lam_min_hi"]

    # High-precision reference enclosures at n = 128 (kills weight doubling, beta-1, dropped scalar/rotation)
    r128_0 = by_key[(128, Fraction(0))]
    r128_eq = by_key[(128, Fraction(3, 2))]
    r128_2 = by_key[(128, Fraction(2))]
    with mp.workdps(40):
        assert mp.mpf("22.752951965729916") < r128_0["lam_min_lo"] < r128_0["lam_min_hi"] < mp.mpf("22.752951965729917")
        assert mp.mpf("1.0050535047691006") < r128_eq["lam_min_lo"] < r128_eq["lam_min_hi"] < mp.mpf("1.0050535047691008")
        assert mp.mpf("1.0050432155407700") < r128_2["lam_min_lo"] < r128_2["lam_min_hi"] < mp.mpf("1.0050432155407702")

    # High-n reference at n = 4096
    r4096_0 = by_key[(4096, Fraction(0))]
    r4096_eq = by_key[(4096, Fraction(3, 2))]
    r4096_2 = by_key[(4096, Fraction(2))]
    assert 252056.53146 < r4096_0["lam_min_mid"] < 252056.53148
    assert 1.0001575 < r4096_2["lam_min_mid"] < 1.0001577
    assert r4096_eq["lam_min_lo"] > r4096_2["lam_min_hi"]
    assert r4096_eq["lam_min_hi"] < mp.mpf("1.0002")

    # 4. Zero-rotation negative control: constant direction gives exact 1 + w C_a (kills removing rotation
    #    or deleting the isotropic (e^a - 1) I term!)
    Ca = (4.0 * math.e - 7.0) / 6.0
    zero_rot_128 = block_eigenvalues_iv(128, 0, dps=60, N0=240, Nrot=80, zero_rotation=True)
    zero_rot_gl_128 = block_eigenvalues_gl(128, 0, order=48, zero_rotation=True)
    expected_scalar_128 = 1.0 + Ca / 128.0
    assert abs(zero_rot_128["lam_min_mid"] - expected_scalar_128) < 1e-15
    assert abs(zero_rot_gl_128[0] - expected_scalar_128) < 1e-14
    # Verify _block_matrix_gl matches block_eigenvalues_gl / iv to high precision
    for d_chk in (0.0, 1.5, 2.0):
        blk = _block_matrix_gl(128, d_chk)
        assert np.allclose(blk, blk.T, atol=1e-15)
        b_evals = np.linalg.eigvalsh(blk)
        g_min, g_max = block_eigenvalues_gl(128, d_chk, order=48)
        assert abs(b_evals[0] - g_min) / g_min < 1e-12
        assert abs(b_evals[1] - g_max) / g_max < 1e-12
    # Exact outward containment of analytic_excess_bounds & analytic_lam_min_bounds against 120-dps reference
    for n_b, d_b in ((128, Fraction(0)), (128, Fraction(3, 2)), (128, Fraction(2))):
        b_lo, b_hi = analytic_excess_bounds(n_b, d_b, beta=4, gamma=1, dps=55)
        l_lo, l_hi = analytic_lam_min_bounds(n_b, d_b, beta=4, gamma=1, dps=55)
        with mp.workdps(120):
            n_ref = mp.mpf(n_b)
            d_ref = mp.mpf(d_b.numerator) / mp.mpf(d_b.denominator)
            fac_ref = (n_ref ** (-1)) * (n_ref**4 - 1) * (n_ref ** (-2 * d_ref)) / ((1 + 4 * mp.log(n_ref)) ** 2)
            exact_lo = fac_ref / 1536
            exact_hi = (n_ref ** (-1)) * (mp.e - 1) + mp.e * fac_ref / 64
            assert b_lo <= exact_lo
            assert b_hi >= exact_hi
            assert (exact_lo - b_lo) / exact_lo < mp.mpf("1e-50")
            assert (b_hi - exact_hi) / exact_hi < mp.mpf("1e-50")
            assert l_lo <= 1 + exact_lo
            assert l_hi >= 1 + exact_hi
            assert ((1 + exact_lo) - l_lo) / (1 + exact_lo) < mp.mpf("1e-50")
            assert (l_hi - (1 + exact_hi)) / (1 + exact_hi) < mp.mpf("1e-50")
    # Verify d = 2, d = 3/2, and d = 0 are strictly ordered above the zero-rotation floor
    assert float(r128_2["lam_min_lo"]) > expected_scalar_128 + 7e-8
    assert float(r128_eq["lam_min_lo"]) > float(r128_2["lam_min_hi"]) + 1e-5
    assert float(r128_0["lam_min_lo"]) > 20.0

    # 5. Asymptotic ratio (lam_min - 1 - w C_a) / (w (e^m - 1) theta^2) approaches A_2 - A_1^2/A_0 from above
    cs_target = 0.27351144226981333
    ratios: list[float] = []
    for n_as in (128, 1024, 4096):
        m_v = 4.0 * math.log(n_as)
        w_v = 1.0 / n_as
        th_v = 1.0 / (8.0 * (1.0 + m_v))
        lmin_v = by_key[(n_as, Fraction(0))]["lam_min_mid"]
        ratios.append((lmin_v - 1.0 - w_v * Ca) / (w_v * math.expm1(m_v) * th_v * th_v))
    assert ratios[0] > ratios[1] > ratios[2] > cs_target
    assert ratios[2] - cs_target < 2.5e-3

    # 6. Targeted outward-containment invariants at low precision and on pure quadratic/cubic
    #    polynomials and R = 4 (verifies directed endpoint extraction and full Taylor/Cauchy terms)
    old_iv2 = mp.iv.dps
    try:
        mp.iv.dps = 15
        fifth_iv = mp.iv.mpf(1) / mp.iv.mpf(5)
        lo_fifth = _iv_lo_exact(fifth_iv)
        hi_fifth = _iv_hi_exact(fifth_iv)
        with mp.workdps(120):
            exact_fifth = mp.mpf(1) / mp.mpf(5)
            assert lo_fifth <= exact_fifth <= hi_fifth

        mp.iv.dps = 60
        z0 = mp.iv.mpf(0)
        z1 = mp.iv.mpf(1)
        vr_x2_r2, _ = taylor_exp_integral_real_iv(z0, z0, z1, z0, N=40, R=2)
        vc_x2_r2, _ = taylor_exp_integral_complex_iv(z0, z0, z1, z0, N=40, R=2)
        vr_x3_r2, _ = taylor_exp_integral_real_iv(z0, z0, z0, z1, N=40, R=2)
        vc_x3_r2, _ = taylor_exp_integral_complex_iv(z0, z0, z0, z1, N=40, R=2)
        vr_x2_r4, _ = taylor_exp_integral_real_iv(z0, z0, z1, z0, N=32, R=4)
        vc_x2_r4, _ = taylor_exp_integral_complex_iv(z0, z0, z1, z0, N=32, R=4)
        with mp.workdps(120):
            ex_x2 = mp.quad(lambda xx: mp.exp(xx**2), [-1, 1]) / 2
            ex_x3 = mp.quad(lambda xx: mp.exp(xx**3), [-1, 1]) / 2
            assert mp.mpf(vr_x2_r2.a) <= ex_x2 <= mp.mpf(vr_x2_r2.b)
            assert mp.mpf(vc_x2_r2.real.a) <= ex_x2 <= mp.mpf(vc_x2_r2.real.b)
            assert mp.mpf(vr_x3_r2.a) <= ex_x3 <= mp.mpf(vr_x3_r2.b)
            assert mp.mpf(vc_x3_r2.real.a) <= ex_x3 <= mp.mpf(vc_x3_r2.real.b)
            assert mp.mpf(vr_x2_r4.a) <= ex_x2 <= mp.mpf(vr_x2_r4.b)
            assert mp.mpf(vc_x2_r4.real.a) <= ex_x2 <= mp.mpf(vc_x2_r4.real.b)
    finally:
        mp.iv.dps = old_iv2


def test_certified_rank_65_vs_infinity_at_cap_5():
    """Certify exact rank 1_{[0, 5]}(T_{d=0}) = 65 (enclosing EVERY n = 2..149 at dps = 55
    plus outward-rounded analytic tail n >= 150) versus infinite rank for both d = 3/2
    (equality) and d = 2 at fixed cap ell = 5, reject unsupported caps != 5, and check the
    cap ell = 1 zero-rank negative control.
    """
    # 0. Reject unsupported caps != 5 (no false general-cap API)
    for bad_cap in (1, 4, 6, 13, True):
        try:
            certify_rank_65_vs_infinity(cap=bad_cap)
        except ValueError:
            pass
        else:
            raise AssertionError(f"Expected ValueError for unsupported cap={bad_cap!r}")

    res = certify_rank_65_vs_infinity()

    # 1. Exact block-by-block classification for n = 2..149 at d = 0
    assert res["accepted_d0"] == list(range(2, 67))
    assert res["rejected_d0"] == list(range(67, 150))
    assert res["exact_rank_d0"] == 65
    assert res["max_width_d0_2_149"] < 1e-12
    assert res["max_width_max_d0_2_149"] < 1e-12

    # Tight boundary enclosures around the cutoff n = 66 (< 5) vs n = 67 (> 5)
    b = res["boundary_d0"]
    with mp.workdps(40):
        assert mp.mpf("4.653793390109") < b[64]["lam_min_lo"] < b[64]["lam_min_hi"] < mp.mpf("4.653793390111")
        assert mp.mpf("4.800328654569") < b[65]["lam_min_lo"] < b[65]["lam_min_hi"] < mp.mpf("4.800328654571")
        assert mp.mpf("4.950493882808486") < b[66]["lam_min_lo"] < b[66]["lam_min_hi"] < mp.mpf("4.950493882808492")
        assert mp.mpf("5.104324433270428") < b[67]["lam_min_lo"] < b[67]["lam_min_hi"] < mp.mpf("5.104324433270434")
        assert mp.mpf("5.261855533386") < b[68]["lam_min_lo"] < b[68]["lam_min_hi"] < mp.mpf("5.261855533387")
        assert b[66]["lam_min_hi"] < mp.mpf(5)
        assert b[67]["lam_min_lo"] > mp.mpf(5)

    # 2. Larger eigenvalue strictly > 5 for ALL n >= 2 (outward-rounded lower bound verified against 120-dps reference)
    assert mp.mpf("12.836895") < res["min_lam_max_lo_d0"] < mp.mpf("12.836896")
    with mp.workdps(120):
        exact_lmax_n2_120 = mp.mpf(1) + (mp.mpf(1) + mp.e) / 6 * (mp.mpf(8) - mp.mpf("0.5"))
        assert res["lmax_analytic_n2_lower"] <= exact_lmax_n2_120  # strictly outward lower bound!
        assert (exact_lmax_n2_120 - res["lmax_analytic_n2_lower"]) / exact_lmax_n2_120 < mp.mpf("1e-50")
    assert mp.mpf("5.647852") < res["lmax_analytic_n2_lower"] < mp.mpf("5.647853")

    # 3. Outward-rounded analytic tail lower bound for n >= 150 verified against 120-dps reference
    with mp.workdps(120):
        n150 = mp.mpf(150)
        exact_L150_120 = (n150**3 - n150 ** (-1)) / (1536 * (1 + 4 * mp.log(n150)) ** 2)
        exact_lam150_120 = mp.mpf(1) + exact_L150_120
        assert res["tail_L_lo_150"] <= exact_L150_120
        assert res["tail_lam_min_lo_150"] <= exact_lam150_120
        assert (exact_L150_120 - res["tail_L_lo_150"]) / exact_L150_120 < mp.mpf("1e-50")
        assert (exact_lam150_120 - res["tail_lam_min_lo_150"]) / exact_lam150_120 < mp.mpf("1e-50")
    assert mp.mpf("4.96233") < res["tail_L_lo_150"] < mp.mpf("4.96234")
    assert mp.mpf("5.96233") < res["tail_lam_min_lo_150"] < mp.mpf("5.96234")

    # 4. Equality d = 3/2 (beta = gamma + 2 d) and subcritical d = 2 (beta < gamma + 2 d) -> rank = oo
    for enc_map in (res["d_3_2_enclosures"], res["d_2_enclosures"]):
        assert sorted(enc_map.keys()) == [2, 4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048, 4096]
        for n_val, (lo, hi) in enc_map.items():
            assert mp.mpf(1) < lo < hi < mp.mpf(5), f"Unexpected enclosure at n={n_val}: [{lo}, {hi}]"
        assert enc_map[4096][1] < mp.mpf("1.0002")
    with mp.workdps(40):
        assert mp.mpf("1.0050535047691006") < res["d_3_2_enclosures"][128][0] < res["d_3_2_enclosures"][128][1] < mp.mpf("1.0050535047691008")
        assert mp.mpf("1.0050432155407700") < res["d_2_enclosures"][128][0] < res["d_2_enclosures"][128][1] < mp.mpf("1.0050432155407702")
    assert mp.mpf("1.513615e-5") < res["L_hi_eq_1e6"] < mp.mpf("1.513616e-5")
    assert mp.mpf("1.718295e-6") < res["L_hi_sub_1e6"] < mp.mpf("1.718296e-6")

    # 5. Cap ell = 1 negative control: every block has lam_min > 1 strictly -> rank = 0 at ell = 1
    assert mp.mpf("1.104761") < res["min_lam_min_lo_d0"] < mp.mpf("1.104762")
    lo_150_d0, _ = analytic_excess_bounds(150, 0, beta=4, gamma=1)
    assert lo_150_d0 > mp.mpf(4)


def test_perturbation_stability_compact_resolvent_weyl_sequence_and_variational_bound():
    """Certify finite-section perturbation stability witnesses for bounded and compact couplings V:
    compact-resolvent finite section in the d = 0 regime (resolvent identity + Weyl bound),
    and BOTH d = 3/2 (equality) and d = 2 (subcritical) 10-block finite sections under
    orthonormal Weyl sequences, compact Hilbert-Schmidt sections V_comp (tracking min_eig(V_comp)
    and min_eig(T + V_comp) separately), and 10-block sections of the infinite half-line
    tridiagonal chain V_bdd (infinite norm 0.6; 10-block norm 0.6 cos(pi/11)).
    """
    res = perturbation_stability_witnesses()

    # 1. d = 0 compact-resolvent finite section & resolvent identity
    assert abs(res["V0_norm"] - 0.75) < 1e-12
    assert res["resolvent_id_err"] < 1e-14
    assert 0.3557 < res["max_weyl_shift"] < 0.3558
    assert res["max_weyl_shift"] <= res["V0_norm"] + 1e-12
    assert res["rank_TV0_cap5"] == 7
    assert res["rank_T0_cap5_plus_V"] == 11
    assert res["rank_TV0_cap5"] <= res["rank_T0_cap5_plus_V"]

    # 2, 3, 4. BOTH infinite-rank branches d = 3/2 and d = 2 on 10-block finite sections
    assert res["ns_tail"] == [2**k for k in range(3, 13)]
    assert res["V_bdd_infinite_norm"] == 0.6
    expected_section_norm = 0.6 * math.cos(math.pi / 11.0)

    expected_wres0 = {"d_3_2": 0.0807401895664224, "d_2": 0.08069640702111484}
    for label in ("d_3_2", "d_2"):
        wres = res["weyl_residuals"][label]
        assert abs(wres[0] - expected_wres0[label]) < 1e-8
        assert wres[0] > wres[-1] > 0.0
        assert all(wres[i] > wres[i + 1] for i in range(len(wres) - 1))
        assert wres[-1] < 2e-4

        sec = res["branch_sections"][label]
        assert sec["weyl_gram_err"] < 1e-14

        # Compact Hilbert-Schmidt section V_comp: separate min_eig(V_comp) vs min_eig(T + V_comp)
        assert 2.8861 < sec["V_comp_hs_norm"] < 2.8862
        assert -2.85105 < sec["min_eig_V_comp"] < -2.85103
        assert -1.778 < sec["min_eig_T_plus_V_comp"] < -1.777
        assert sec["min_eig_V_comp"] < sec["min_eig_T_plus_V_comp"] < 0.0
        v_on_w = sec["v_comp_on_weyl"]
        assert 2.639 < v_on_w[0] < 2.640
        assert 0.0035 < v_on_w[-1] < 0.0037
        assert 2.563 < sec["tv_comp_weyl_res"][0] < 2.565
        assert 0.0035 < sec["tv_comp_weyl_res"][-1] < 0.0037
        # Negative eigenvalue of T + V_comp witnesses why perturbed caps use (-oo, ell]
        assert sec["rank_comp_halfline"] == 10
        assert sec["rank_comp_nonneg"] == 9
        assert sec["rank_comp_halfline"] > sec["rank_comp_nonneg"]

        # 10-block finite section of infinite half-line tridiagonal chain V_bdd
        assert abs(sec["V_bdd_section_norm"] - expected_section_norm) < 1e-13
        assert sec["V_bdd_section_norm"] < sec["V_bdd_infinite_norm"] == 0.6
        assert 1.54187 < sec["rayleigh_max"] < 1.54189
        assert 1.58073 < sec["variational_ceiling_section"] < 1.58076
        assert 1.60504 < sec["variational_ceiling_infinite"] < 1.60506
        assert abs(sec["cap_bdd"] - 1.62) < 1e-14
        assert sec["tail_subspace_dim"] == 6
        assert sec["rank_bdd"] == 10
        assert sec["rayleigh_max"] <= sec["variational_ceiling_section"] + 1e-12
        assert sec["variational_ceiling_section"] < sec["variational_ceiling_infinite"]
        assert sec["variational_ceiling_infinite"] < sec["cap_bdd"]
        assert sec["rank_bdd"] >= sec["tail_subspace_dim"]
