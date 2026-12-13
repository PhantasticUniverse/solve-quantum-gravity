"""Layer 1 witnesses for Part III: capped-Kerr action spin stiffness and constraint-damped zero modes."""

from __future__ import annotations

import mpmath as mp
import numpy as np
import sympy as sp

from kerr_spin_stiffness import (
    certify_subextremal_stiffness_intervals,
    hintz_constraint_damping_indicial_benchmark,
    kerr_horizon_area_and_christodoulou,
    kerr_subextremal_spin_hessian,
    linearized_kerr_and_mass_zero_modes_4d,
    myers_perry_generating_function_check,
    myers_perry_higher_d_spin_deficit,
    soft_spin_mode_family_slope,
    sylvester_spin_ratio_check,
)


def test_kerr_horizon_area_christodoulou_expansion_and_first_law():
    """Exact Kerr area 8 pi M(M + sqrt(M^2-a^2)), Christodoulou (5.105), O(j^8) series, and ds/dj = -Omega_H/T_H."""
    res = kerr_horizon_area_and_christodoulou()
    sM, j, chi = res["s_M"], res["j"], res["chi"]
    assert res["area_g1_diff"] == 0
    assert res["christodoulou_residual"] == 0
    assert res["dimensionless_diff_identity"] == 0
    expected_series = (
        4 * sp.pi**2 * j**2 / sM
        + 16 * sp.pi**4 * j**4 / sM**3
        + 128 * sp.pi**6 * j**6 / sM**5
        + 1280 * sp.pi**8 * j**8 / sM**7
    )
    assert sp.simplify(res["series_to_j8"] - expected_series) == 0
    assert res["first_law_residual"] == 0
    assert sp.simplify(res["ds_dj_direct"] - (-2 * sp.pi * chi / sp.sqrt(1 - chi**2))) == 0


def test_kerr_full_subextremal_spin_stiffness_hessian_and_iv_bounds():
    """Exact 3D spin Hessian is strictly PD across 0 <= |chi| < 1 with certified `mpmath.iv` bounds up to 1-1e-6."""
    res = kerr_subextremal_spin_hessian()
    sM, chi, u = res["s_M"], res["chi"], res["u"]
    hess = res["hessian"]

    # Off-diagonals vanish identically along j = (j_1, 0, 0):
    for i in range(3):
        for k in range(3):
            if i != k:
                assert hess[i, k] == 0
    assert sp.simplify(res["lambda_parallel"] - 8 * sp.pi**2 / (sM * (1 - chi**2) ** sp.Rational(3, 2))) == 0
    assert sp.simplify(res["lambda_perp"] - 8 * sp.pi**2 / (sM * sp.sqrt(1 - chi**2))) == 0
    assert sp.simplify(hess[2, 2] - res["lambda_perp"]) == 0
    assert sp.simplify(res["anisotropy_ratio"] - 1 / (1 - chi**2)) == 0
    assert res["schwarzschild_limit"] == (8 * sp.pi**2 / sM, 8 * sp.pi**2 / sM)

    # Strict monotonicity in u = chi^2 on (0, 1):
    assert sp.simplify(res["dlam_par_du"] - 12 * sp.pi**2 / (sM * (1 - u) ** sp.Rational(5, 2))) == 0
    assert sp.simplify(res["dlam_perp_du"] - 4 * sp.pi**2 / (sM * (1 - u) ** sp.Rational(3, 2))) == 0

    # Outward-rounded `mpmath.iv` certification across 0 <= |chi| <= 0.999999:
    chi_grid = ("0", "0.25", "0.5", "0.9", "0.99", "0.9999", "0.999999")
    old_iv_dps = mp.iv.dps
    mp.iv.dps = 50
    try:
        rows = certify_subextremal_stiffness_intervals(chi_grid, s_m_val="100", dps=50)
        with mp.workdps(50):
            expected_base = 8 * (mp.pi**2) / mp.mpf("100")
            assert abs(rows[0]["base_stiff"].mid - expected_base) < mp.mpf("1e-40")
            assert rows[0]["base_stiff"].a <= expected_base <= rows[0]["base_stiff"].b
            prev_par_hi = mp.mpf("0")
            prev_perp_hi = mp.mpf("0")
            for idx, row in enumerate(rows):
                assert row["lambda_perp"].a >= row["base_stiff"].a
                assert row["lambda_parallel"].a >= row["lambda_perp"].a
                assert row["anisotropy"].a >= mp.mpf("1") - mp.mpf("1e-40")
                # Exact extremal scaling invariant (1 - chi^2)^{3/2} lambda_parallel == 8 pi^2 / s_M:
                diff_inv = abs(row["scaled_extremal_invariant"].mid - row["base_stiff"].mid)
                assert diff_inv < mp.mpf("1e-40")
                if idx > 0:
                    assert row["lambda_parallel"].a > prev_par_hi
                    assert row["lambda_perp"].a > prev_perp_hi
                prev_par_hi = row["lambda_parallel"].b
                prev_perp_hi = row["lambda_perp"].b
            # At chi = 0.999999, 1 - chi^2 ~ 2e-6 so lambda_parallel / base_stiff > 3.5e8 (extremal blow-up):
            assert (rows[-1]["lambda_parallel"] / rows[-1]["base_stiff"]).a > mp.mpf("3.5e8")
    finally:
        mp.iv.dps = old_iv_dps


def test_myers_perry_higher_d_spin_deficit_and_generating_function():
    """Myers-Perry area deficit matches Ageev Eq. (354) in D=4,5,6 and Gaussian generating function Eq. (355)."""
    for dim, exp_planes, exp_coeff in [
        (4, 1, 4 * sp.pi**2),
        (5, 2, 2 * sp.pi**2),
        (6, 2, sp.Rational(4, 3) * sp.pi**2),
    ]:
        res = myers_perry_higher_d_spin_deficit(dim)
        assert res["n_planes"] == exp_planes
        assert res["r_plus_quad_shift_over_a2"] == -sp.Rational(1, dim - 3)
        assert sp.simplify(res["ds_M_dM"] - res["ds_M_dM_expected"]) == 0
        assert sp.simplify(res["delta_s_quad_coeff"] - exp_coeff) == 0
        assert sp.simplify(res["delta_s_quad_coeff"] - res["delta_s_quad_expected"]) == 0

    # Cross-check Ageev Eq. (355) generating function against direct square completion & quadrature in D=4,5,6:
    cov = np.array([[0.35, -0.08, 0.04], [-0.08, 0.22, 0.05], [0.04, 0.05, 0.41]])
    h_vec = np.array([0.7, -0.4, 0.25])
    for dim in (4, 5, 6):
        chk = myers_perry_generating_function_check(cov, h_vec, t_val=1.0, dim=dim)
        assert chk["closed_form"] > 0.0
        assert chk["max_abs_err"] < 1e-13
        # Independent exact isotropic check at C = I_3, h = 0, t = 1 using 2 * delta_s_quad_coeff = 8 pi^2/(D-3):
        iso = myers_perry_generating_function_check(np.eye(3), np.zeros(3), t_val=1.0, dim=dim)
        exp_iso = (1.0 + 8.0 * (np.pi**2) / (dim - 3)) ** (-1.5)
        assert abs(iso["closed_form"] - exp_iso) < 1e-14


def test_linearized_kerr_spin_and_mass_modes_are_exact_bulk_zero_modes():
    """On 4D Schwarzschild, h^{(J)} is traceless, de Donder, and Lichnerowicz-harmonic; h^{(M)} obeys delta Ric=0."""
    res = linearized_kerr_and_mass_zero_modes_4d()
    kj = res["kerr_spin_mode"]
    assert kj["trace"] == 0
    assert kj["donder_is_zero"] is True
    assert kj["lichnerowicz_is_zero"] is True
    assert kj["delta_ricci_is_zero"] is True

    km = res["mass_mode"]
    assert km["delta_ricci_is_zero"] is True
    # Raw coordinate derivative d_b g is NOT in de Donder gauge (proving gauge-fixing sensitivity of delta_L vs delta_Ric):
    assert km["donder_is_zero"] is False


def test_v4_app_d4_sylvester_identity_and_soft_spin_mode_shifts():
    """Verify v4 Eq. (D.72) Sylvester identity on coupled cap+spin Hessian and exact soft-mode slope -k(gamma-1)/2."""
    # 5D coupled positive-definite cap Hessian (3 j=1 spin-coupled modes + 2 radiative cap modes)
    a_mat = np.array(
        [
            [2.1, 0.3, -0.2, 0.4, 0.1],
            [0.3, 1.8, 0.25, -0.3, 0.2],
            [-0.2, 0.25, 2.5, 0.15, -0.35],
            [0.4, -0.3, 0.15, 3.0, 0.5],
            [0.1, 0.2, -0.35, 0.5, 2.7],
        ]
    )
    h_bar = a_mat @ a_mat.T
    b_mat = np.array(
        [
            [1.0, 0.2, 0.0, -0.3, 0.1],
            [0.0, 0.9, -0.1, 0.2, -0.25],
            [0.15, 0.0, 1.1, 0.05, 0.3],
        ]
    )
    syl = sylvester_spin_ratio_check(h_bar, b_mat)
    assert 0.0 < syl["lhs"] < 1.0
    assert syl["abs_err"] < 1e-14

    # Soft spin mode slopes: nondegenerate (gamma=1) -> 0 (c_M = 106/45);
    # k soft modes with gamma=2 -> -k/2 (k=3 gives -3/2 -> c_M = 77/90, Sen singlet):
    for k_soft in (0, 1, 2, 3):
        nd = soft_spin_mode_family_slope(k_soft, 1)
        assert nd["exact_slope_of_s"] == 0
        assert nd["asymptotic_delta_c_M"] == 0
        assert nd["c_M_resulting"] == sp.Rational(106, 45)

        g2 = soft_spin_mode_family_slope(k_soft, 2)
        assert g2["asymptotic_delta_c_M"] == -sp.Rational(k_soft, 2)
        assert g2["c_M_resulting"] == sp.Rational(106, 45) - sp.Rational(k_soft, 2)

    # Fractional gamma = 3/2, k = 3 gives -3/4 -> c_M = 289/180:
    g32 = soft_spin_mode_family_slope(3, sp.Rational(3, 2))
    assert g32["asymptotic_delta_c_M"] == -sp.Rational(3, 4)
    assert g32["c_M_resulting"] == sp.Rational(289, 180)


def test_hintz_constraint_damping_indicial_gap_preserves_4d_kerr_moduli():
    """Hintz constraint damping opens an arbitrarily large zero-energy constraint indicial gap while leaving 4D Kerr moduli in ker."""
    res = hintz_constraint_damping_indicial_benchmark()
    gam_c, kappa0, ell = res["gamma_c"], res["kappa_0"], res["ell"]

    assert res["n_roots_found"] == 2
    assert res["poly_at_roots"] == (0, 0)
    # Undamped (gamma_c = 0): nu_- = -(ell + 1), nu_+ = ell (so ell = 0 has zero-energy root nu_+ = 0)
    u_minus, u_plus = res["undamped_roots"]
    assert sp.simplify(u_minus.subs(ell, 0) - (-1)) == 0
    assert sp.simplify(u_plus.subs(ell, 0)) == 0
    assert sp.simplify(u_plus.subs(ell, 2) - 2) == 0

    # Enhanced constraint damping (gamma_c > 0, kappa_0 > 0): gap grows linearly with gamma_c -> oo
    assert res["gap_asymptotic_slope"] == 1
    # Check strictly positive growth derivative d(gap)/d(gamma_c) > 0 for concrete (ell, kappa_0, gamma_c):
    for l_val in (0, 1, 2):
        for g_val in (sp.Rational(1, 2), 2, 10, 50):
            deriv = sp.simplify(res["dgap_dgamma_c"].subs({ell: l_val, kappa0: 1, gam_c: g_val}))
            assert deriv > 0
            gap_val = sp.simplify(res["indicial_gap"].subs({ell: l_val, kappa0: 1, gam_c: g_val}))
            gap_0 = sp.simplify(res["indicial_gap"].subs({ell: l_val, kappa0: 1, gam_c: 0}))
            assert gap_val > gap_0

    # Block-triangular gauge-fixed Einstein operator keeps exact 4D physical Kerr moduli in kernel with C = 0:
    assert res["block_operator_kernel_dim"] == 4
    assert res["kernel_constraint_components_zero"] is True
    assert sp.simplify(res["constraint_block_det"] - (gam_c + 1) * (gam_c + 2)) == 0
