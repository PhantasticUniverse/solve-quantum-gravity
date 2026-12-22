"""Pytest Layer 1 witnesses for Audit 37 Module 2: warped Krein theorem, BRST H^1 obstruction, and tube BCs."""

from __future__ import annotations

import numpy as np
import sympy as sp
from sympy import Rational as R, diff, log, pi, simplify

from warped_krein_brst_and_tube_obstructions import (
    _half_int_bessel_zeros,
    absolute_sharp_cone_friedrichs_cusp_theorem,
    brst_n_gt_1_form_domain_obstruction,
    coupled_3x3_bessel_krein_spectral_check,
    coupled_tube_bc_counterexample_and_order_of_limits,
    verify_bessel_mellin_moments_35dps,
    warped_ghost_fps_and_corrected_krein_theorem,
)


def test_warped_ghost_fps_and_corrected_krein_a4_theorem():
    """Certify warped ghost FPS (+22/45), exact centrifugal shift, and corrected Delta a_4^{K-F}."""
    res = warped_ghost_fps_and_corrected_krein_theorem()
    E0 = res["E0_symbol"]

    # Warped Schwarzschild FPS vector ghost
    gh_syms = {s.name: s for s in res["b4_360_gh"].free_symbols}
    K_exc_s, eta_s = gh_syms["K_exc"], gh_syms["eta"]
    assert sp.expand(
        res["b4_360_gh"]
        - (576 * K_exc_s**2 - 216 * K_exc_s * eta_s - 176 * K_exc_s + 134 * eta_s**2 - R(616, 3) * eta_s - 264)
    ) == 0
    assert res["c_K_gh"] == -176
    assert res["K4_minus2_gh"] == R(22, 45)
    alpha_s = list(res["asymp_eta_f_integrand"].free_symbols)[0]
    assert simplify(res["asymp_eta_f_integrand"] - pi * (alpha_s - 1) / 4) == 0

    # Warped Schwarzschild sharp-cone geometry, Liouville potential, and inverse sphere radius
    pw_syms = {s.name: s for s in res["Phi_w"].free_symbols}
    r_s, b_s = pw_syms["r"], pw_syms["b"]
    assert simplify(res["Phi_w"] - (1 + r_s**2 / (6 * b_s**2) - r_s**4 / (45 * b_s**4))) == 0
    assert simplify(res["V_Liouv"] - 2 / (3 * b_s**2)) == 0
    assert simplify(res["inv_Rs2"] - (1 / b_s**2 - r_s**2 / (2 * b_s**4))) == 0

    # Exact centrifugal expansion (k - s f')^2 / f^2 = sigma^2/r^2 + (s*sigma + sigma^2/3)/b^2 + O(r^2)
    cr_syms = {s.name: s for s in res["cent_r0"].free_symbols}
    assert simplify(
        res["cent_r0"] - (cr_syms["s"] * cr_syms["sigma"] + cr_syms["sigma"] ** 2 / 3) / cr_syms["b"] ** 2
    ) == 0
    assert res["cent_r0_residual"] == 0

    # Corrected exact single-channel warped Krein-vs-Friedrichs formula: E_0*nu - s*sigma*nu - (2/3)*nu^3
    da_syms = {s.name: s for s in res["delta_a4_corrected"].free_symbols}
    assert sp.expand(
        res["delta_a4_corrected"]
        - (da_syms["E_0"] * da_syms["nu"] - da_syms["s"] * da_syms["sigma"] * da_syms["nu"] - R(2, 3) * da_syms["nu"] ** 3)
    ) == 0
    assert res["delta_a4_residual"] == 0
    # Linearized order (O(nu)) cancellation (-2/3 + 1/3 + 1/3 = 0) => E_0*nu + O(nu^2)
    assert simplify(res["lin_coeff_plus"] - E0) == 0
    assert simplify(res["lin_coeff_minus"] - E0) == 0
    assert res["ghost_lin_K4_shift"] == 0
    assert res["gen_R4_residual"] == 0

    # Special values at s = 1, E_0 = 0, nu = 1/2 (explicitly differing from omitted-centrifugal -1/24!)
    assert res["ghost_half_plus"] == R(-1, 3)
    assert res["ghost_half_minus"] == R(1, 6)
    assert res["wrong_omitted_centrifugal"] == R(-1, 24)
    # Negative controls: corrected values strictly differ from omitted-centrifugal -1/24 and from each other
    assert res["ghost_half_plus"] != res["wrong_omitted_centrifugal"]
    assert res["ghost_half_minus"] != res["wrong_omitted_centrifugal"]
    assert res["ghost_half_plus"] != res["ghost_half_minus"]


def test_35dps_bessel_moments_and_coupled_3x3_krein_spectral_verification():
    """Verify 35-dps Bessel moments (< 1e-30) and coupled 3x3 warped ghost spectrum confirming -1/3 and +1/6."""
    mom = verify_bessel_mellin_moments_35dps()
    assert mom["max_m0_err"] < 1e-30
    assert mom["max_m1_err"] < 1e-30

    # Direct transcendental zero verification for all four half-integral Bessel orders
    z_m05 = _half_int_bessel_zeros(-0.5, 5)
    z_p05 = _half_int_bessel_zeros(0.5, 5)
    z_p15 = _half_int_bessel_zeros(1.5, 5)
    z_p25 = _half_int_bessel_zeros(2.5, 5)
    assert np.max(np.abs(np.cos(z_m05))) < 1e-13
    assert np.max(np.abs(np.sin(z_p05))) < 1e-13
    assert np.max(np.abs(np.sin(z_p15) - z_p15 * np.cos(z_p15))) < 1e-12
    assert np.max(np.abs((3.0 - z_p25**2) * np.sin(z_p25) - 3.0 * z_p25 * np.cos(z_p25))) < 1e-11
    for z_arr in (z_m05, z_p05, z_p15, z_p25):
        assert np.all(z_arr > 0.0) and np.all(np.diff(z_arr) > 0.0)

    spec = coupled_3x3_bessel_krein_spectral_check()
    assert spec["max_orth_err"] < 2e-14

    # sigma = +1/2 (alpha = 2/3): exact corrected = -1/3 = -0.333333; refuted old = -1/24 = -0.041667
    rp = spec["results"]["sigma_plus_half"]
    assert abs(rp["exact_corrected"] - (-1.0 / 3.0)) < 1e-15
    assert abs(rp["wrong_omitted_centrifugal"] - (-1.0 / 24.0)) < 1e-15
    assert rp["raw_smallest_t_err"] < 4.5e-4
    assert rp["err_vs_corrected"] < 7e-6
    assert abs(rp["by_t"][0.030] - (-0.331580)) < 1e-6
    assert abs(rp["by_t"][0.015] - (-0.332469)) < 1e-6
    assert abs(rp["by_t"][0.0075] - (-0.332904)) < 1e-6
    assert abs(rp["extrap_t0"] - (-0.333340)) < 1e-6
    assert (
        abs(rp["by_t"][0.0075] - rp["exact_corrected"])
        < abs(rp["by_t"][0.015] - rp["exact_corrected"])
        < abs(rp["by_t"][0.030] - rp["exact_corrected"])
    )
    # Negative control: decisively refutes old omitted-centrifugal -1/24
    assert rp["gap_vs_wrong_old"] > 0.25

    # sigma = -1/2 (alpha = 2): exact corrected = +1/6 = +0.166667; refuted old = -1/24 = -0.041667
    rm = spec["results"]["sigma_minus_half"]
    assert abs(rm["exact_corrected"] - (+1.0 / 6.0)) < 1e-15
    assert abs(rm["wrong_omitted_centrifugal"] - (-1.0 / 24.0)) < 1e-15
    assert rm["raw_smallest_t_err"] < 3.5e-4
    assert rm["err_vs_corrected"] < 3e-6
    assert abs(rm["by_t"][0.030] - 0.165419) < 1e-6
    assert abs(rm["by_t"][0.015] - 0.166038) < 1e-6
    assert abs(rm["by_t"][0.0075] - 0.166351) < 1e-6
    assert abs(rm["extrap_t0"] - 0.166664) < 1e-6
    assert (
        abs(rm["by_t"][0.0075] - rm["exact_corrected"])
        < abs(rm["by_t"][0.015] - rm["exact_corrected"])
        < abs(rm["by_t"][0.030] - rm["exact_corrected"])
    )
    # Negative control: decisively refutes old omitted-centrifugal -1/24
    assert rm["gap_vs_wrong_old"] > 0.20


def test_absolute_sharp_cone_friedrichs_cusp_and_excess_krein_restoration():
    """Certify K_{4,F}(s, E_0; d) = 1/45 - s^2/6 + E_0*(1/6 - d*s/2) -> 2*d - 58/45 and excess restoration."""
    res = absolute_sharp_cone_friedrichs_cusp_theorem()
    d_sym = res["d_symbol"]

    assert res["poles_vanish"] is True
    assert res["K4F_deficit_residual"] == 0
    assert res["K4F_excess_residual"] == 0
    assert simplify(res["channel_sum_d"] - (2 * d_sym - R(58, 45))) == 0
    assert res["K4F_deficit_total"] == R(32, 45)
    assert res["K4F_excess_total"] == R(-148, 45)
    # Negative control: pure Friedrichs has a genuine cusp across alpha = 1 (32/45 != -148/45)
    assert res["K4F_deficit_total"] != res["K4F_excess_total"]

    # Excess-side smoothing-selected Krein flips (+8 Ch.A, -4 Ch.B, 0 ghost) restore 32/45
    assert res["krein_excess_chA"] == 8
    assert res["krein_excess_chB"] == -4
    assert res["krein_excess_total"] == 4
    assert res["K4_excess_restored"] == R(32, 45)


def test_n_gt_1_brst_friedrichs_h1_form_domain_and_krein_l2_obstructions():
    """Certify n > 1 Friedrichs ghost H^1 form-domain obstruction and unconditional Krein non-L^2 Ch.A image."""
    res = brst_n_gt_1_form_domain_obstruction()
    n = res["n_symbol"]

    # Friedrichs ghost u_F = r^{1 - 1/n}: Ch.A vanishes, 2 div(xi) in L^2(r dr) for all n > 1
    r_sym = res["r_symbol"]
    assert res["A11_uF"] == 0
    assert simplify(res["two_div_xi_F"] - res["two_div_xi_F_expected"]) == 0
    assert simplify(res["l2_primitive_exp_F"] - (2 - 2 / n)) == 0
    assert simplify(res["h1_integrand_F"] - r_sym ** (-1 - 2 / n) / n**2) == 0
    assert simplify(res["h1_integrand_exp_F"] - (-1 - 2 / n)) == 0
    assert simplify(res["h1_integrand_metric_F"] - r_sym ** (-1 + 2 / n) / n**2) == 0
    assert simplify(res["h1_integrand_exp_metric_F"] - (-1 + 2 / n)) == 0
    for n_val in (R(5, 4), R(3, 2), sp.Integer(2), sp.Integer(3)):
        assert res["l2_primitive_exp_F"].subs(n, n_val) > 0
        # YET radial H^1 gradient-energy integrand r |d_r r^{-1/n}|^2 ~ r^{-1 - 2/n} DIVERGES (exp < -1)!
        assert res["h1_integrand_exp_F"].subs(n, n_val) < -1
        # Contrast with k=1, s=0 metric Friedrichs branch r^{+1/n}, whose H^1 integrand converges (exp > -1)!
        assert res["h1_integrand_exp_metric_F"].subs(n, n_val) > -1

    # Unconditional Krein ghost Ch.A L^2 obstruction for ALL n > 1
    assert res["B11_uK"] == 0
    assert res["A11_uK"] != 0
    assert simplify(res["A11_uK"] - (-2 * (1 - 1 / n) * r_sym ** (-2 + 1 / n))) == 0
    assert simplify(res["chA_K_l2_integrand_exp"] - (-3 + 2 / n)) == 0
    for n_val in (R(11, 10), R(3, 2), sp.Integer(2), sp.Integer(4)):
        assert res["chA_K_l2_integrand_exp"].subs(n, n_val) < -1

    # k = s = 2 irregular branch leaves L^2 for all n >= 2
    assert simplify(res["k2_krein_l2_exp"] - (-3 + 4 / n)) == 0
    assert res["k2_krein_l2_exp"].subs(n, 2) == -1
    assert res["k2_krein_l2_exp"].subs(n, 3) < -1
    assert res["k2_krein_l2_exp"].subs(n, R(3, 2)) > -1


def test_coupled_cha_tube_bc_counterexample_unequal_smearing_and_2d_capacity():
    """Certify coupled Ch.A+trace BC counterexample (B_c = -v), projected BCs, unequal smearing, and 2D capacity."""
    res = coupled_tube_bc_counterexample_and_order_of_limits()
    r = res["r_symbol"]
    alpha = res["alpha_symbol"]
    uA = res["uA_symbol"]
    uC = res["uC_symbol"]

    # GHY cancels all normal 2nd-derivative boundary terms in every channel
    for dp_map in (res["coupled_A_dp_bcs"], res["ChC_dp_bcs"], res["ChB_dp_bcs"]):
        assert all(val == 0 for val in dp_map.values())

    # Exact coupled Ch.A + transverse trace boundary residuals B_u, B_v, B_c = -v
    assert res["coupled_A_residuals"] == {"Bu": 0, "Bv": 0, "Bc": 0}
    # Negative control / refutation: pure-helicity Ch.A (c = 0, v = -u != 0) VIOLATES B_c = 0!
    assert simplify(res["Bc_on_pure_chA"] - uA) == 0
    assert res["Bc_on_pure_chA"] != 0

    # Projected zero-transverse-momentum Ch.C (k=0) and Ch.B (k=1) reductions
    assert simplify(res["ChC_bc_no_brane"] - (-alpha * r * diff(uC, r) - 2 * alpha * uC)) == 0
    assert simplify(res["ChC_bc_with_brane"] - (-alpha * r * diff(uC, r))) == 0
    assert res["ChB_uplus_residual"] == 0
    # Opposite-helicity Ch.B residual-diffeomorphism mode r^{-1 - 1/alpha} satisfies the exact tube BC identically
    u_p_f = sp.Function("u_p")(r)
    assert simplify(res["ChB_uminus_bc"] - (-alpha * r * diff(u_p_f, r) / 2 - (alpha + 1) * u_p_f / 2)) == 0
    assert res["ChB_uminus_annihilates_power"] == 0

    # Unequal smearing FPS density matches equal smearing at K_b = K_m
    uq_syms = {s.name: s for s in res["b4_360_unequal"].free_symbols}
    K_m_s, K_b_s, C2323_s, C_sq_s = uq_syms["K_m"], uq_syms["K_b"], uq_syms["C2323"], uq_syms["C_sq"]
    assert sp.expand(
        res["b4_360_unequal"]
        - (424 * C_sq_s + 3392 * K_m_s * C2323_s + 528 * K_m_s**2 - 2880 * K_b_s * C2323_s - 2400 * K_m_s * K_b_s + 1440 * K_b_s**2)
    ) == 0
    assert res["b4_unequal_equal_check"] == 0

    # 2D vanishing-capacity logarithmic decoupling integral = 1 / log(R_out / delta_c)
    cap_syms = {s.name: s for s in res["cap_integral"].free_symbols}
    assert simplify(res["cap_integral"] - 1 / log(cap_syms["R_out"] / cap_syms["delta_c"])) == 0
    assert res["cap_residual"] == 0
