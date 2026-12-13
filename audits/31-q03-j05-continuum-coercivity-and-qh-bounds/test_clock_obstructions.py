"""Layer 1 witness tests for Part III: Sharp continuum clock obstructions."""

from __future__ import annotations

from fractions import Fraction
import math

import mpmath as mp
import pytest
import sympy as sp

from clock_obstructions import (
    ageev_gaussian_core_window,
    certify_ageev_subcritical_bracket_iv,
    certify_ageev_threshold_collapse_iv,
    certify_longo_continuous_spectrum_iv,
    glue_jump_compact_weight_squeezed_iv,
    glue_jump_pure_step_squeezed_iv,
    smooth_qei_comparator_iv,
    verify_longo_hmi_algebra_symbolic,
)


def test_ageev_beurling_hormander_subcritical_core_and_brackets_iv():
    """Certify Ageev (2612.15375v1 Sec. 5) subcritical core, compact resolvent, and two-sided brackets."""
    mp.mp.dps = 40
    mp.iv.dps = 40

    # 1. Core window (hbar^2 beta, 1/alpha) is non-empty iff hbar^2 alpha beta < 1:
    w_sub = ageev_gaussian_core_window(Fraction(1, 2), Fraction(1, 2), hbar=Fraction(1))
    w_crit = ageev_gaussian_core_window(Fraction(1), Fraction(1), hbar=Fraction(1))
    w_sup = ageev_gaussian_core_window(Fraction(3, 2), Fraction(1), hbar=Fraction(1))
    assert w_sub["subcritical"] is True and w_sub["dense_core_exists"] is True
    assert w_sub["sigma2_min"] == Fraction(1, 2) and w_sub["sigma2_max"] == Fraction(2)
    assert w_crit["subcritical"] is False and w_crit["dense_core_exists"] is False and w_crit["window_width"] == 0
    assert w_sup["subcritical"] is False and w_sup["dense_core_exists"] is False and w_sup["window_width"] < 0

    # 2. Certified two-sided true N = infinity brackets across r = 1/2, 4/5, 9/10:
    b50 = certify_ageev_subcritical_bracket_iv(Fraction(1, 2), Fraction(1, 2))
    b80 = certify_ageev_subcritical_bracket_iv(Fraction(4, 5), Fraction(4, 5))
    b90 = certify_ageev_subcritical_bracket_iv(Fraction(9, 10), Fraction(9, 10))
    for b in (b50, b80, b90):
        assert b["certified"] is True
        assert b["pi0_bazley_fox_cert"]["certified"] is True
        # True N = infinity Bazley-Fox lower bound strictly beats Ageev's e^x >= 1+x oscillator floor!
        assert b["lambda0_lower"] > b["osc_floor_n0_iv"].b
        # Compact resolvent: oscillator floor strictly increases with mode number n!
        assert b["osc_floor_n1_iv"].a > b["osc_floor_n0_iv"].b
        # All other Fourier sectors (H_1, H_2, H_3) lie strictly above the certified H_0 ground-state upper bound:
        assert b["sector_floors_sym"][1].a > b["lambda0_lower"]
    # Exact quantitative check of the H_1 sum-of-squares floor at r = 1/2: 2 + 3(1/2) + (1/4)(9/4) = 65/16:
    h1_exact_50 = mp.mpf(65) / 16
    assert b50["sector_floors_sym"][1].a <= h1_exact_50 <= b50["sector_floors_sym"][1].b
    # Tight 1% two-sided bracket at r = 1/2, plus exact symmetric Gaussian upper bound 2 / sqrt(1 - 1/2) = 2 sqrt(2):
    assert mp.mpf("2.75") <= b50["lambda0_lower"] < b50["lambda0_upper"] < mp.mpf("2.78")
    g50_exact = 2 * mp.sqrt(2)
    assert b50["gauss_upper_iv"].a <= g50_exact <= b50["gauss_upper_iv"].b
    # Strict monotonicity of certified lower and upper brackets with r:
    assert b50["lambda0_lower"] < b80["lambda0_lower"] < b90["lambda0_lower"]
    assert b50["lambda0_upper"] < b80["lambda0_upper"] < b90["lambda0_upper"]

    # 3. Asymmetric (u != v, alpha != beta, hbar != 1) unitary reduction invariance check:
    # With alpha=2, beta=1/2, hbar=1/2 => gamma = (1/4)*(2)*(1/2) = 1/4 (same r = 1/2 as alpha=beta=1/2, hbar=1!)
    b_scaled = certify_ageev_subcritical_bracket_iv(Fraction(2), Fraction(1, 2), u=Fraction(1), v=Fraction(1), hbar=Fraction(1, 2))
    assert b_scaled["certified"] is True
    assert b_scaled["gamma"] == Fraction(1, 4)
    assert abs(float(b_scaled["lambda0_upper"] - b50["lambda0_upper"])) < 1e-12

    b_asym = certify_ageev_subcritical_bracket_iv(Fraction(3, 5), Fraction(5, 6), u=Fraction(2), v=Fraction(3), hbar=Fraction(1))
    assert b_asym["certified"] is True
    assert b_asym["lambda0_lower"] < b_asym["lambda0_upper"] < b_asym["gauss_geom_upper_iv"].b
    # Optimized asymmetric Gaussian strictly beats the symmetric width s = sqrt(gamma) bound:
    assert b_asym["gauss_upper_iv"].b < b_asym["gauss_geom_upper_iv"].a

    # Supercritical inputs must be rejected by the subcritical bracket certifier:
    with pytest.raises(ValueError):
        certify_ageev_subcritical_bracket_iv(Fraction(1), Fraction(1))


def test_ageev_beurling_hormander_threshold_collapse_and_cutoff_divergence():
    """Certify sharp threshold collapse as hbar^2 alpha beta -> 1^- and cutoff divergence for >= 1."""
    mp.mp.dps = 40
    mp.iv.dps = 40
    col = certify_ageev_threshold_collapse_iv()
    assert col["hermite_strictly_increasing"] is True
    assert col["critical_strictly_increasing"] is True
    assert col["supercritical_exponential_growth"] is True

    # Verify core window shrinks to 0 and ground-state energy blows up > 16 at r = 99/100:
    sub = col["subcritical_records"]
    widths = [r["window_width_alpha1"] for r in sub]
    assert all(widths[i + 1] < widths[i] for i in range(len(widths) - 1))
    assert sub[-1]["hermite_energy_iv"].a > mp.mpf(16)
    assert sub[-1]["gauss_energy_iv"].a > mp.mpf("19.99")

    # Cross-check exact critical (r = 1) cutoff expectation against direct mp.quad at Xi = 9 and Xi = 25!
    for rec in col["critical_records"]:
        assert rec["exceeds_sqrt_lead"] is True
        xi_mp = mp.mpf(rec["Xi"].numerator) / mp.mpf(rec["Xi"].denominator)
        R = mp.sqrt(xi_mp)
        # 2 * (1/sqrt(pi)) * [ int_{-R}^R e^{x^2} e^{-x^2} dx + e^{Xi} * 2 int_R^inf e^{-x^2} dx ]
        direct = 2 * (2 * R / mp.sqrt(mp.pi) + mp.exp(xi_mp) * mp.erfc(R))
        ev = rec["exact_expectation_iv"]
        assert ev.a <= direct <= ev.b
        # Also verify direct quadrature of int_0^inf exp(min(x^2, Xi) - x^2) dx at Xi = 9:
        if rec["Xi"] == Fraction(9):
            q_val = (4 / mp.sqrt(mp.pi)) * (
                mp.quad(lambda x: 1, [0, R]) + mp.quad(lambda x: mp.exp(xi_mp - x * x), [R, mp.inf])
            )
            assert abs(q_val - direct) < 1e-25

    # Cross-check supercritical (r = 3/2) exponential lower bound against direct exact integral at Xi = 16!
    sup_16 = [r for r in col["supercritical_records"] if r["Xi"] == Fraction(16)][0]
    xi16 = mp.mpf(16)
    R16 = mp.sqrt(xi16 * mp.mpf(2) / 3)
    exact_sup_16 = (4 / mp.sqrt(mp.pi)) * (
        mp.quad(lambda x: mp.exp(mp.mpf("0.5") * x * x), [0, R16])
        + mp.exp(xi16) * (mp.sqrt(mp.pi) / 2) * mp.erfc(R16)
    )
    assert sup_16["exp_lower_bound_iv"].b < exact_sup_16
    assert sup_16["exp_lower_bound_iv"].a > mp.mpf(100)


def test_glue_point_pure_step_jump_unbounded_below_iv_and_fock():
    """Certify glue-point weight-jump (S33) linear divergence to -infinity via mpmath.iv and Fock matrix."""
    mp.mp.dps = 40
    mp.iv.dps = 40

    # 1. Exact symbolic verification of the two fundamental mode integrals for F_k(x) = sqrt(a)/(2(a+ix)^{3/2}):
    x_s = sp.Symbol("x", real=True)
    a_s = sp.Symbol("a", positive=True)
    d_half = sp.integrate(a_s / (4 * (a_s**2 + x_s**2) ** sp.Rational(3, 2)), (x_s, 0, sp.oo))
    p_right = sp.integrate(a_s / (4 * (a_s + sp.I * x_s) ** 3), (x_s, 0, sp.oo))
    p_left = sp.integrate(a_s / (4 * (a_s + sp.I * x_s) ** 3), (x_s, -sp.oo, 0))
    assert sp.simplify(d_half - 1 / (4 * a_s)) == 0
    assert sp.simplify(p_right + sp.I / (8 * a_s)) == 0
    assert sp.simplify(p_left - sp.I / (8 * a_s)) == 0

    # 2. Half-line step jump (g_L = 0, g_R = 1): exact slope -(2 - sqrt(3)) / 8 ~ -0.033494:
    res01 = glue_jump_pure_step_squeezed_iv(Fraction(0), Fraction(1), k_values=(Fraction(2), Fraction(10), Fraction(50), Fraction(250)))
    assert res01["diverges_to_minus_infinity"] is True
    expected_slope01 = -(2 - mp.sqrt(3)) / 8
    assert res01["slope_iv"].a <= expected_slope01 <= res01["slope_iv"].b
    for rec in res01["records"]:
        assert rec["energy_iv"].b < 0
        assert rec["fock_err"] < 1e-12
    assert res01["records"][-1]["energy_iv"].b < mp.mpf(-8)

    # 3. Strictly positive step jump (g_L = 1, g_R = 2): proves g(v) >= 1 > 0 STILL diverges to -infinity!
    res12 = glue_jump_pure_step_squeezed_iv(Fraction(1), Fraction(2), k_values=(Fraction(4), Fraction(40), Fraction(400)))
    assert res12["diverges_to_minus_infinity"] is True
    expected_slope12 = -(6 - mp.sqrt(35)) / 8
    assert res12["slope_iv"].a <= expected_slope12 <= res12["slope_iv"].b
    for rec in res12["records"]:
        assert rec["fock_err"] < 1e-12
    assert res12["records"][-1]["energy_iv"].b < mp.mpf(-4)

    # 4. Zero jump (g_L = g_R = 1, smooth constant weight): exact zero negative energy!
    res_flat = glue_jump_pure_step_squeezed_iv(Fraction(1), Fraction(1), k_values=(Fraction(10), Fraction(100)))
    assert res_flat["delta_g"] == 0
    assert res_flat["diverges_to_minus_infinity"] is False
    assert all(rec["energy_iv"] == mp.iv.mpf(0) for rec in res_flat["records"])


def test_glue_point_compact_single_jump_diverges_to_minus_infinity():
    """Certify linear divergence to -infinity on compactly supported C^2-right single-jump weight."""
    mp.mp.dps = 40
    mp.iv.dps = 40
    res = glue_jump_compact_weight_squeezed_iv(
        L_support=Fraction(2), k_values=(Fraction(4), Fraction(16), Fraction(64), Fraction(256))
    )
    assert res["strictly_decreasing_to_minus_inf"] is True
    # Cross-check exact closed-form D_k and |P_k| against independent mp.quad at k = 4 and k = 16!
    L_mp = mp.mpf(2)
    for idx in (0, 1):
        rec = res["records"][idx]
        k_mp = mp.mpf(rec["k"].numerator) / mp.mpf(rec["k"].denominator)
        a_mp = 1 / k_mp
        D_quad = mp.quad(
            lambda x: ((1 - x / L_mp) ** 3) * (a_mp / 2) / ((a_mp * a_mp + x * x) ** mp.mpf("1.5")),
            [0, L_mp],
        )
        P_re = mp.quad(
            lambda x: ((1 - x / L_mp) ** 3) * (a_mp / 4) * mp.re(1 / ((a_mp + mp.j * x) ** 3)),
            [0, L_mp],
        )
        P_im = mp.quad(
            lambda x: ((1 - x / L_mp) ** 3) * (a_mp / 4) * mp.im(1 / ((a_mp + mp.j * x) ** 3)),
            [0, L_mp],
        )
        absP_quad = mp.sqrt(P_re * P_re + P_im * P_im)
        assert rec["D_k_iv"].a <= D_quad <= rec["D_k_iv"].b
        assert rec["abs_P_k_iv"].a <= absP_quad <= rec["abs_P_k_iv"].b

    # Verify E(k) -> -infinity linearly with E(k)/k approaching -(2 - sqrt(3)) / 8 ~ -0.033494:
    assert res["records"][-1]["energy_iv"].b < mp.mpf(-8.5)
    slope_ref = float(res["asymptotic_slope_iv"].mid)
    assert abs(float(res["records"][-1]["energy_over_k_iv"].mid) - slope_ref) < 5e-4


def test_smooth_qei_finite_floor_and_ramp_sharpening_contrast():
    """Verify Fewster-Eveson finite QEI floor on smooth C_c^2 profile vs. smooth ramp delta -> 0^+."""
    mp.mp.dps = 35
    mp.iv.dps = 35

    # Symbolic verification of smooth-ramp QEI integral int_{-inf}^{inf} ((sqrt((1+tanh(x/d))/2))')^2 dx = 1/(4 d):
    u_s, d_s = sp.symbols("u d", positive=True)
    # Using u = (1 + tanh(x/d))/2 in (0, 1), du/dx = (2/d) u(1-u), (sqrt(u))'^2 dx = (1/(2 d)) (1 - u) du:
    ramp_int = sp.integrate((1 - u_s) / (2 * d_s), (u_s, 0, 1))
    assert ramp_int == 1 / (4 * d_s)

    res = smooth_qei_comparator_iv(
        k_values=(Fraction(2), Fraction(10), Fraction(50)),
        ramp_widths=(Fraction(1, 2), Fraction(1, 10), Fraction(1, 50)),
        panels_per_seg=16,
    )
    assert res["all_obey_qei_floor"] is True
    assert res["ramp_floor_diverges"] is True

    # Smooth profile QEI floor is exactly -64 / (105 pi):
    floor_exact = -mp.mpf(64) / (105 * mp.pi)
    assert res["smooth_qei_floor_iv"].a <= floor_exact <= res["smooth_qei_floor_iv"].b

    # Unlike the step jump (which drops to -infinity), localized squeezed states at x = 0 on the
    # smooth profile have energy tending monotonically to 0^- as k increases!
    e_recs = res["smooth_records"]
    assert e_recs[0]["energy_iv"].b < e_recs[1]["energy_iv"].a
    assert e_recs[1]["energy_iv"].b < e_recs[2]["energy_iv"].a
    assert e_recs[2]["energy_iv"].a > mp.mpf("-1e-3")

    # Ramp floor at delta = 1/50 is -50 / (16 pi) = -25 / (8 pi) ~ -0.9947:
    ramp_last = res["ramp_records"][-1]["qei_floor_iv"]
    ramp_exact = -mp.mpf(25) / (8 * mp.pi)
    assert ramp_last.a <= ramp_exact <= ramp_last.b


def test_longo_hmi_modular_difference_and_borchers_covariance_symbolic():
    """Verify Longo (2612.15727v1) modular difference, Borchers covariance, and deficiency indices."""
    sym = verify_longo_hmi_algebra_symbolic()
    assert sym["modular_diff_exact"] is True
    assert sym["affine_unitary_exact"] is True
    assert sym["affine_comm_exact"] is True
    assert sym["deficiency_odes_exact"] is True
    assert sym["bump_formula_exact"] is True


def test_longo_continuous_spectrum_weyl_sequences_noncompact_resolvent_iv():
    """Certify explicit Weyl sequences and non-compact resolvents for BOTH B = -i d_theta and M_{e^theta}."""
    mp.mp.dps = 35
    mp.iv.dps = 35

    res = certify_longo_continuous_spectrum_iv(
        lam_B=Fraction(3, 2),
        lam_P0=Fraction(5, 2),
        window_ell=Fraction(1, 10),
        n_weyl_steps=(1, 2, 4, 6, 8),
    )
    assert res["weyl_B_vanishes"] is True
    assert res["weyl_P0_vanishes"] is True

    # Independent direct mp.quad cross-checks of closed-form unit norms, Weyl residuals, and weak overlaps!
    # 1. For B = -i d_theta at n = 2 (sigma = 4, lam_B = 3/2):
    sigma = mp.mpf(4)
    lam_B = mp.mpf(3) / 2
    norm_B = mp.quad(lambda th: mp.exp(-th * th / (2 * sigma * sigma)) / mp.sqrt(2 * mp.pi * sigma * sigma), [-mp.inf, mp.inf])
    assert abs(norm_B - 1) < 1e-25
    # |(-i d_theta - lam_B) psi_n(th)|^2 = (th / (2 sigma^2))^2 |psi_n(th)|^2:
    res_B_quad = mp.sqrt(
        mp.quad(
            lambda th: (th / (2 * sigma * sigma)) ** 2 * mp.exp(-th * th / (2 * sigma * sigma)) / mp.sqrt(2 * mp.pi * sigma * sigma),
            [-mp.inf, mp.inf],
        )
    )
    rec_B2 = res["weyl_B"][1]
    assert rec_B2["residual_norm_iv"].a <= res_B_quad <= rec_B2["residual_norm_iv"].b
    # Resolvent image norm stays strictly bounded away from 0 while weak overlap vanishes!
    assert res["weyl_B"][-1]["resolvent_norm_lower"] > mp.mpf("0.5")
    assert res["weyl_B"][-1]["weak_overlap_iv"].b < mp.mpf("1e-1")
    assert res["weyl_B"][-1]["weak_overlap_iv"].b < res["weyl_B"][0]["weak_overlap_iv"].a

    # 2. For P_0_bar = M_{e^theta} at n = 2 (delta = 1/4, lam_P0 = 5/2):
    delta = mp.mpf(1) / 4
    lam_P0 = mp.mpf(5) / 2
    th0 = mp.log(lam_P0)
    res_P0_quad = mp.sqrt(
        mp.quad(
            lambda th: ((mp.exp(th) - lam_P0) ** 2)
            * mp.exp(-((th - th0) ** 2) / (2 * delta * delta))
            / mp.sqrt(2 * mp.pi * delta * delta),
            [-mp.inf, mp.inf],
        )
    )
    rec_P2 = res["weyl_P0"][1]
    assert rec_P2["residual_norm_iv"].a <= res_P0_quad <= rec_P2["residual_norm_iv"].b
    # Resolvent norm bounded away from 0 while residual and weak overlap both vanish!
    assert res["weyl_P0"][-1]["resolvent_norm_lower"] > mp.mpf("0.35")
    assert res["weyl_P0"][-1]["residual_norm_iv"].b < mp.mpf("0.015")
    assert res["weyl_P0"][-1]["weak_overlap_iv"].b < mp.mpf("0.1")

    # Also test a second spectral point (negative lambda for B, small positive lambda for P_0):
    res2 = certify_longo_continuous_spectrum_iv(lam_B=Fraction(-7, 3), lam_P0=Fraction(1, 4), n_weyl_steps=(2, 5, 8))
    assert res2["weyl_B_vanishes"] is True and res2["weyl_P0_vanishes"] is True
    assert res2["weyl_P0"][-1]["resolvent_norm_lower"] > mp.mpf("0.9")


def test_longo_infinite_rank_bounded_window_separates_v4_sec72_from_a03():
    """Certify infinite orthonormal family inside 1_{[0, ell]}(M_{e^theta}) at arbitrarily small ell > 0."""
    mp.mp.dps = 35
    mp.iv.dps = 35

    for ell in (Fraction(1, 10), Fraction(1, 1000)):
        res = certify_longo_continuous_spectrum_iv(window_ell=ell, n_orth_window_modes=12)
        assert res["all_window_modes_certified"] is True
        modes = res["window_modes"]
        assert len(modes) == 12
        # Expectations decay strictly exponentially by factor e^{-1} per mode inside [0, ell]:
        for i in range(len(modes) - 1):
            ratio_iv = modes[i]["expectation_iv"] / modes[i + 1]["expectation_iv"]
            assert ratio_iv.a <= mp.e <= ratio_iv.b
        # Direct quadrature verification of the k = 1 mode's unit norm, H^1 seminorm, and expectation:
        ell_mp = mp.mpf(ell.numerator) / mp.mpf(ell.denominator)
        a1 = mp.log(ell_mp) - 1
        norm_sq = mp.quad(lambda th: 2 * mp.sin(mp.pi * (th - a1)) ** 2, [a1, a1 + 1])
        h1_sq = mp.quad(lambda th: 2 * (mp.pi * mp.cos(mp.pi * (th - a1))) ** 2, [a1, a1 + 1])
        exp_q = mp.quad(lambda th: 2 * mp.sin(mp.pi * (th - a1)) ** 2 * mp.exp(th), [a1, a1 + 1])
        assert abs(norm_sq - 1) < 1e-25
        assert modes[0]["h1_seminorm_sq_iv"].a <= h1_sq <= modes[0]["h1_seminorm_sq_iv"].b
        assert modes[0]["expectation_iv"].a <= exp_q <= modes[0]["expectation_iv"].b
        assert exp_q < ell_mp
