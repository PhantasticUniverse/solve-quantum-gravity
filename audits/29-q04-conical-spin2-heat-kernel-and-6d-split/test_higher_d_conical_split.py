"""Layer 1 witnesses for Part II: higher-D (D = 4, 5, 6) conical-vs.-exterior heat-kernel split."""

from __future__ import annotations

from fractions import Fraction

import mpmath as mp
import sympy as sp

from conical_spin2_heat_kernel import schwarzschild_4d_offshell_a4_horizon
from higher_d_conical_split import (
    higher_d_ensemble_table,
    isolated_area_hessian_diagnostic,
    quantile_and_asymmetry_intervals,
    six_d_heat_kernel_table3_and_split,
    tangherlini_orthonormal_geometry,
    universal_collective_radius_mode,
    verify_general_d_smooth_f4,
)


def test_tangherlini_spin_connection_derives_6d_grad_riem_sq_and_laplacian():
    """From 6D Tangherlini f(r)=1-(b/r)^3 spin connection: Ricci=0, |nabla R|^2=8400 f X^2/r^2, (nabla^2 R)_{0101}=-90 b^6/r^{10}."""
    g6 = tangherlini_orthonormal_geometry(6)
    r, b, f = g6["r"], g6["b"], g6["f"]
    x_rad = b**3 / r**5
    assert all(p == 0 for p in g6["ric_diag"])
    assert sp.simplify(g6["k01"] - 6 * x_rad) == 0
    assert sp.simplify(g6["kt"] - (-sp.Rational(3, 2) * x_rad)) == 0
    assert sp.simplify(g6["ks"] - x_rad) == 0
    assert sp.simplify(g6["grad_R_sq"] - 8400 * f * x_rad**2 / r**2) == 0
    assert sp.simplify(g6["lap_R_0101"] - (-90 * b**6 / r**10)) == 0
    assert sp.simplify(g6["lap_R_0101_at_horizon"] - (-90 / b**4)) == 0
    assert sp.simplify(g6["beta_H"] - sp.Rational(4, 3) * sp.pi * b) == 0
    assert sp.simplify(g6["Omega_m"] - sp.Rational(8, 3) * sp.pi**2) == 0

    # Cross-check D=4 as well: f = 1 - b/r, k01 = b/r^3, beta_H = 4 pi b, Omega_2 = 4 pi
    g4 = tangherlini_orthonormal_geometry(4)
    assert all(p == 0 for p in g4["ric_diag"])
    assert sp.simplify(g4["k01"] - g4["b"] / g4["r"] ** 3) == 0
    assert sp.simplify(g4["beta_H"] - 4 * sp.pi * g4["b"]) == 0
    assert sp.simplify(g4["Omega_m"] - 4 * sp.pi) == 0


def test_general_d_smooth_f4_matches_exact_bundle_traces_d4_d5_d6():
    """Explicit bundle traces in D=4,5,6 verify Str E^2=3 C_2, Str Omega^2=-D C_2, F_4=(D^2-33D+540)/360 C_2."""
    expected_coeffs = {
        4: sp.Rational(53, 45),
        5: sp.Rational(10, 9),
        6: sp.Rational(21, 20),
    }
    for dim, exp_c in expected_coeffs.items():
        res = verify_general_d_smooth_f4(dim)
        assert res["N_eff"] == dim * (dim - 3) // 2
        assert res["Str_E2_over_C2"] == 3
        assert res["Str_Om2_over_C2"] == -dim
        assert res["F4_coeff_computed"] == res["F4_coeff_formula"] == exp_c


def test_isolated_area_hessian_diagnostic_eqs_e3_e4():
    """Explicit matrix traces of B = C^{-1}(|P_T><P_T| - 2 Q_T) verify Ageev Eq. (E.4) and delta K_4=-4, delta K_6=+2."""
    d4 = isolated_area_hessian_diagnostic(4)
    ks4 = d4["ks"]
    assert d4["tr_B"] == -4
    assert sp.simplify(d4["tr_BE2"] - 8 * ks4) == 0
    assert sp.simplify(d4["tr_BE2_sq"] - (-16 * ks4**2)) == 0
    assert sp.simplify(d4["tr_BOm2"] - 40 * ks4**2) == 0
    assert d4["delta_K_D"] == -4

    d6 = isolated_area_hessian_diagnostic(6)
    ks6 = d6["ks"]
    assert d6["tr_B"] == -18
    assert sp.simplify(d6["tr_BE2"] - 48 * ks6) == 0
    assert sp.simplify(d6["tr_BE2_sq"] - 144 * ks6**2) == 0
    assert sp.simplify(d6["tr_BOm2"] - 576 * ks6**2) == 0
    assert d6["a2_four_terms"] == (-24, -120, 72, 48)
    assert d6["delta_K_D"] == 2


def test_six_d_table3_all_six_rows_and_k6_cone_exact_rationals():
    """First-principles 21x21 + 6x6 matrix contractions reproduce ALL 6 rows of Ageev Table 3 and K_6^{cone}=-2279/1260."""
    res = six_d_heat_kernel_table3_and_split()
    assert (res["C2_at_horizon"], res["C3_at_horizon"], res["J_at_horizon"]) == (240, 1560, 510)
    assert res["T_sq_diag_at_horizon"] == [90, 90, 15, 15, 15, 15]
    assert res["horizon_prefactor"] == sp.Rational(1, 12)

    expected_rows = {
        "scalar_curvature": (sp.Rational(152, 7), sp.Rational(374, 35)),
        "omega_cubed": (sp.Integer(-102), -sp.Rational(54, 5)),
        "curvature_omega_sq": (sp.Integer(-156), -sp.Rational(572, 5)),
        "E_cubed": (sp.Integer(420), sp.Integer(-252)),
        "E_omega_sq": (sp.Integer(390), sp.Integer(406)),
        "ricci_E_sq_and_C2_E": (sp.Integer(0), sp.Rational(224, 3)),
    }
    for key, (exp_f, exp_df) in expected_rows.items():
        got_f, got_df = res["table3"][key]
        assert got_f == exp_f
        assert got_df == exp_df

    assert res["F6_deriv_coeff"] == -sp.Rational(317, 1680)
    assert res["lap_R_0101_unit"] == -90
    assert res["d01_grad_T_sq"] == 720
    assert res["K6_cone"] == -sp.Rational(2279, 1260)


def test_six_d_offshell_invariant_X_and_conical_vs_exterior_split():
    """6D on-shell-vanishing X=(P_ab - R/6 g_ab)T^a_{cde}T^{bcde} has K_6[X]=25/3 != 0, and K_6^{ext}-K_6^{cone}=11/9."""
    res = six_d_heat_kernel_table3_and_split()
    assert res["X_on_shell"] == 0
    assert res["d01_X"] == 100
    assert res["K6_X"] == sp.Rational(25, 3)

    # Smooth exterior integral from direct spin-connection |nabla R|^2:
    assert res["grad_equiv_coeff"] == 3600
    assert res["grad_equiv_coeff"] == res["C3_at_horizon"] + 4 * res["J_at_horizon"]
    assert res["smooth_X3_coeff"] == -sp.Rational(739, 7)
    assert res["K6_ext"] == -sp.Rational(739, 1260)
    assert res["K6_ext"] != res["K6_cone"]
    assert res["geom_area_shift_6"] == sp.Rational(11, 9)


def test_universal_collective_radius_mode_minus_half_log_s_all_d():
    """Collective radius mode gives Delta S_radius = -(1/2) log s identically in all D >= 4 despite J_1 ~ b^{(4-D)/2}."""
    res = universal_collective_radius_mode()
    dim_sym = res["D"]
    assert sp.simplify(res["J1_b_exponent"] - (4 - dim_sym) / 2) == 0
    # J_1 is b-independent ONLY in D = 4:
    assert res["J1_b_exponent"].subs(dim_sym, 4) == 0
    assert res["J1_b_exponent"].subs(dim_sym, 5) == -sp.Rational(1, 2)
    assert res["J1_b_exponent"].subs(dim_sym, 6) == -1
    # Yet combined with -log(b/l_P) it yields -(D-2)/2 log(b/l_P) = -(1/2) log s universally:
    assert sp.simplify(res["coeff_log_b"] - (2 - dim_sym) / 2) == 0
    assert res["dlogs_dlogb"] == dim_sym - 2
    assert res["coeff_log_s"] == -sp.Rational(1, 2)


def test_higher_d_bounded_clock_and_adm_mass_tables_plus_6d_median_interval():
    """Verify Ageev Tables 1 & 2 across D=4,5,6 (and odd D=7) plus `mpmath.iv` 6D median/mean asymmetry."""
    k4 = schwarzschild_4d_offshell_a4_horizon()["graviton_minus_2ghosts_offshell"]["K4_cone"]
    s6 = six_d_heat_kernel_table3_and_split()

    t4 = higher_d_ensemble_table(4, k4, k4)
    assert t4["w_D"] == sp.Rational(167, 90)
    assert t4["c_D"] == sp.Rational(257, 90)
    assert t4["q_D"] == sp.Rational(257, 302)
    assert t4["mean_Y"] == sp.Rational(257, 347)
    assert t4["geom_shift_log_b"] == 0
    assert t4["c_M_cl"] == sp.Rational(106, 45)
    assert t4["c_M_ADM"] == sp.Rational(106, 45) == t4["sen_mixed_formula"]

    t5 = higher_d_ensemble_table(5, 0, 0)
    assert t5["w_D"] == -sp.Rational(1, 2)
    assert t5["c_D"] == sp.Rational(1, 2)
    assert t5["q_D"] == sp.Rational(3, 5)
    assert t5["mean_Y"] == sp.Rational(1, 3)
    assert t5["geom_shift_log_b"] == 0
    assert t5["c_M_cl"] == -sp.Rational(1, 6)
    assert t5["c_M_ADM"] == -sp.Rational(1, 6) == t5["sen_mixed_formula"]

    t6 = higher_d_ensemble_table(6, s6["K6_cone"], s6["K6_ext"])
    assert t6["w_D"] == -sp.Rational(4799, 5040)
    assert t6["c_D"] == sp.Rational(241, 5040)
    assert t6["q_D"] == sp.Rational(241, 1501)
    assert t6["mean_Y"] == sp.Rational(241, 5281)
    assert t6["geom_shift_log_b"] == sp.Rational(11, 9)
    assert t6["c_M_cl"] == -sp.Rational(3539, 5040)
    assert t6["c_M_ADM"] == -sp.Rational(1999, 5040) == t6["sen_mixed_formula"]
    assert t6["c_M_ADM"] - t6["c_M_cl"] == sp.Rational(11, 36)

    # Odd D = 7 check: K_7 = 0 => c_7 = 1/2, c_M = (4 - 7)/(2*5) = -3/10
    t7 = higher_d_ensemble_table(7, 0, 0)
    assert t7["c_D"] == sp.Rational(1, 2)
    assert t7["c_M_cl"] == t7["c_M_ADM"] == -sp.Rational(3, 10)

    # Outward-rounded `mpmath.iv` certification of 6D extreme quantile asymmetry (Ageev Eq. 320):
    q6 = quantile_and_asymmetry_intervals(t6["c_D"])
    assert q6["median"].a > mp.mpf("5.0652e-7") and q6["median"].b < mp.mpf("5.0653e-7")
    assert q6["mean"].a > mp.mpf("0.04563") and q6["mean"].b < mp.mpf("0.04564")
    assert q6["median_over_mean"].b < mp.mpf("1.111e-5")


def test_parametric_delta_k_measure_and_offshell_redefinition_invariance():
    """Nonzero Delta K_D shifts c_D, c_M^{cl}, c_M^{ADM} by Delta K_D/m; off-shell X shift preserves c_M^{ADM} while changing c_D."""
    s6 = six_d_heat_kernel_table3_and_split()
    k6_c, k6_e, k6_x = s6["K6_cone"], s6["K6_ext"], s6["K6_X"]

    # 1) Reduced-vs.-covariant measure discrepancy Delta K_D != 0 (Ageev Eqs. 281-282)
    dk_6 = Fraction(13, 20)
    base6 = higher_d_ensemble_table(6, k6_c, k6_e, delta_k_measure=0)
    shifted6 = higher_d_ensemble_table(6, k6_c, k6_e, delta_k_measure=dk_6)
    assert shifted6["w_D"] - base6["w_D"] == sp.Rational(13, 80)
    assert shifted6["c_D"] - base6["c_D"] == sp.Rational(13, 80)
    assert shifted6["c_M_cl"] - base6["c_M_cl"] == sp.Rational(13, 80)
    assert shifted6["c_M_ADM"] - base6["c_M_ADM"] == sp.Rational(13, 80)
    # Note: a sufficiently negative Delta K_6 < -241/1260 breaks equilibrium positivity c_6 > 0!
    neg6 = higher_d_ensemble_table(6, k6_c, k6_e, delta_k_measure=-Fraction(1, 5))
    assert neg6["c_D"] < 0

    # 2) Off-shell field redefinition adding alpha_X * X to a_6 shifts K_6^{cone} -> K_6^{cone} + alpha_X * (25/3)
    #    while leaving K_6^{ext} unchanged (since X = 0 on smooth Ricci-flat exterior!).
    #    Consequently c_M^{ADM} is IDENTICALLY INVARIANT, proving fixed-ADM-mass matching cannot verify A09!
    alpha_x = Fraction(3, 50)  # shifts K_6^{cone} by +1/2
    redef6 = higher_d_ensemble_table(6, k6_c + sp.Rational(alpha_x) * k6_x, k6_e, delta_k_measure=0)
    assert redef6["c_D"] - base6["c_D"] == sp.Rational(1, 8)
    assert redef6["c_M_cl"] - base6["c_M_cl"] == sp.Rational(1, 8)
    assert redef6["geom_shift_log_b"] - base6["geom_shift_log_b"] == -sp.Rational(1, 2)
    assert redef6["c_M_ADM"] == base6["c_M_ADM"] == -sp.Rational(1999, 5040)
