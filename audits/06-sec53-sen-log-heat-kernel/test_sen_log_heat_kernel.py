"""Pytest witnesses for Audit 06 (C09 / T07): one-loop logarithm of Sec. 5.3, arXiv:2611.34924v1.

Expected rationals appear only on the right-hand side of assertions; every left-hand side is
computed from a metric, a curvature tensor, a spectrum, or an explicit integral.
"""

from __future__ import annotations

from fractions import Fraction

import sympy as sp

from sen_log_heat_kernel import (
    M,
    clock_ratio_bounds,
    ensemble_log_slopes,
    field_coefficients,
    has_riemann_symmetries,
    n_angle,
    r,
    random_weyl_tensor,
    ricci_of,
    riem_contract_sq,
    schwarzschild_orthonormal_riemann,
    sen_ensemble_coefficients,
    verify_567c_assembly,
    verify_clock_power_counting,
    verify_euclidean_schwarzschild_euler,
    verify_gauss_identity_567b,
    verify_s4_spectral_zeta,
    verify_schwarzschild_tip_data,
    verify_warped_gauss_bonnet,
)


def test_euclidean_schwarzschild_euler_number():
    """Ricci-flat, Kretschmann 48M^2/r^6, smooth period 8 pi M, and (1/32pi^2) int E4 = 2n for period n * 8 pi M."""
    res = verify_euclidean_schwarzschild_euler()
    assert res["ricci_flat"] is True
    assert sp.simplify(res["kretschmann"] - 48 * M**2 / r**6) == 0
    assert res["horizon_radius"] == 2 * M
    assert sp.simplify(res["beta_smooth"] - 8 * sp.pi * M) == 0
    assert sp.simplify(res["bulk_riem2_integral"] - 64 * sp.pi**2 * n_angle) == 0
    assert sp.simplify(res["chi_bulk"] - 2 * n_angle) == 0
    assert res["chi_bulk"].subs(n_angle, 1) == 2


def test_opening_angle_corner_term_gauss_bonnet():
    """sqrt(g) E4 is the exact rho-derivative of W = -8 F'(k - R'^2) for arbitrary F, R; the corner term at
    opening angle 2 pi n equals 8 pi (1 - n) int_S R[q] dA for k = 1, 0, -1 (mechanism of Eqs. 5.67a-c)."""
    res = verify_warped_gauss_bonnet()
    for kval in (1, 0, -1):
        item = res[kval]
        assert item["total_derivative_identity"] is True
        assert item["corner_matches_8pi_1mn_intRq"] is True
    rh = sp.symbols("r_h", positive=True)
    assert sp.simplify(res[1]["R_q"] - 2 / rh**2) == 0
    assert sp.simplify(res[-1]["R_q"] + 2 / rh**2) == 0
    assert res[0]["corner_term"] == 0
    tip = verify_schwarzschild_tip_data()
    assert tip["Fprime_at_tip"] == n_angle
    assert tip["W_at_infinity"] == 0
    assert sp.simplify(tip["bulk_from_W"] - 64 * sp.pi**2 * n_angle) == 0
    # independent route (Section B integral) and total-derivative route agree for the Schwarzschild bulk
    bulk_b = verify_euclidean_schwarzschild_euler()["bulk_riem2_integral"]
    assert sp.simplify(bulk_b - tip["bulk_from_W"]) == 0


def test_gauss_identity_567b_on_schwarzschild_cuts():
    """Eq. (5.67b) holds identically in r on spherical Schwarzschild cuts; Theta(l) vanishes only at r = 2M."""
    res = verify_gauss_identity_567b()
    assert (res["l_dot_n"], res["l_null"], res["n_null"]) == (-1, 0, 0)
    assert res["identity_567b"] is True
    assert res["theta_l_at_horizon"] == 0
    assert sp.simplify(res["theta_n_at_horizon"] + 1 / M) == 0
    assert sp.simplify(res["theta_product_at_3M"] + sp.Rational(2, 27) / M**2) == 0  # nonzero off the horizon
    assert sp.simplify(res["R_lnln"] + 2 * M / r**3) == 0
    assert sp.simplify(res["int_S_Rq"] - 8 * sp.pi) == 0


def test_heat_kernel_b4_formula_matches_exact_s4_spectra():
    """Gilkey b4 (incl. R E, E^2 and Omega^2 terms) reproduces exact zeta(0) for the scalar and Hodge 1-form Laplacians on S^4."""
    res = verify_s4_spectral_zeta()
    assert res["heat_kernel_scalar"] == res["spectral_scalar_plus_zero_mode"]
    assert res["heat_kernel_scalar"] == sp.Rational(29, 90)
    assert res["heat_kernel_oneform"] == res["spectral_oneform"]
    assert res["heat_kernel_oneform"] == sp.Rational(-2, 45)


def test_graviton_ghost_b4_on_schwarzschild_and_sen_controls():
    """Explicit bundle traces on the computed Schwarzschild Riemann tensor: graviton+ghosts 212/180 Riem^2;
    controls reproduce Sen Eq. (1.2) ratios scalar 2, Maxwell -26, Dirac 7, graviton 424 (in units of 1/90)."""
    rt = schwarzschild_orthonormal_riemann(Fraction(1), Fraction(3))
    assert has_riemann_symmetries(rt)
    assert all(x == 0 for row in ricci_of(rt) for x in row)
    assert riem_contract_sq(rt) == Fraction(48, 3**6)
    c = field_coefficients(rt)
    assert c["symmetric_tensor_operator"] == 190
    assert c["vector_operator"] == -11
    assert c["graviton_with_ghosts"] == 212
    assert c["graviton_without_ghosts"] != 212
    assert (2 * c["scalar"], 2 * c["maxwell_with_ghosts"], 2 * c["dirac_fermion"], 2 * c["graviton_with_ghosts"]) == (
        2,
        -26,
        7,
        424,
    )


def test_graviton_ghost_b4_on_random_exact_weyl_tensors():
    """The 212/180 graviton+ghost coefficient is pointwise algebraic: it holds on random exact Ricci-flat (Weyl) tensors."""
    for seed in (11, 23, 37, 41, 59):
        wt = random_weyl_tensor(seed)
        assert has_riemann_symmetries(wt)
        assert all(x == 0 for row in ricci_of(wt) for x in row)
        assert riem_contract_sq(wt) > 0
        c = field_coefficients(wt)
        assert c["graviton_with_ghosts"] == 212
        assert c["maxwell_with_ghosts"] == -13
        assert c["scalar"] == 1
        assert c["dirac_fermion"] == Fraction(7, 2)


def test_eq_567c_assembled_and_equal_to_half_smooth_bulk_c_local():
    """Eq. (5.67c): 53/(45(4pi)^2) * 8pi * int_S R[q] * log s^{1/2} -> 106/45 log s, built from computed pieces,
    and equal to half of the smooth Euclidean bulk C_local = 212/45 (Sen Eq. 2.22)."""
    res = verify_567c_assembly()
    assert res["c_grav_schwarzschild"] == 212
    assert res["c_grav_weyl_samples"] == [212, 212, 212]
    assert res["density_coeff_times_16pi2"] == sp.Rational(53, 45)
    assert res["coefficient_log_s_567c"] == sp.Rational(106, 45)
    assert res["C_local_smooth_bulk"] == sp.Rational(212, 45)
    assert res["corner_equals_half_C_local"] is True


def test_clock_power_counting_eqs_558_to_569_symbolic():
    """From Tr ~ s^a, the (5.66) measure and s_* ~ l^2: q = (2a+1)/(2a+2), (5.58), (5.63), (5.61) consistent,
    and the (5.69) -1/2 is exactly the (5.66) measure read as dM, so the fixed-mass coefficient is a itself."""
    a = sp.symbols("a", positive=True)
    res = verify_clock_power_counting()
    assert sp.simplify(res["p_dlogZ_dlogl"] - (2 * a + 1)) == 0
    assert sp.simplify(res["q"] - (2 * a + 1) / (2 * a + 2)) == 0
    assert res["eq_558_consistent"] is True
    assert res["eq_563_consistent"] is True
    assert res["eq_561_consistent"] is True
    assert sp.simplify(res["mean_s_over_s_star"] - (2 * a + 1) / (2 * a + 3)) == 0
    assert res["measure_equals_mass_jacobian"] is True
    assert sp.simplify(res["fixed_mass_coeff_log_s"] - a) == 0
    assert res["fixed_mass_minus_565"] == sp.Rational(-1, 2)


def test_clock_power_counting_at_computed_exponent_and_ratio_pinning():
    """At the computed exponent a = coefficient_log_s_567c = (1/2) * C_local = 106/45: q = 257/302, (5.65) 257/90, fixed mass 106/45;
    the paper's own (5.61)/(5.63) then pin x^2 = ((1-eps) r_h / l(D))^2 = 257/347, and e.g. x = 1/2 violates (5.54b)."""
    a_exp = verify_567c_assembly()["coefficient_log_s_567c"]
    res = verify_clock_power_counting(a_exp)
    assert res["q"] == sp.Rational(257, 302)
    assert res["coeff_565"] == sp.Rational(257, 90)
    assert res["fixed_mass_coeff_log_s"] == sp.Rational(106, 45)
    assert res["mean_s_over_s_star"] == sp.Rational(257, 347)
    assert res["q_from_561"] == res["q"]
    pinned = clock_ratio_bounds(res["mean_s_over_s_star"], res["q"])
    assert pinned["lower_ok"] and pinned["upper_ok"]
    other = clock_ratio_bounds(sp.Rational(1, 4), res["q"])
    assert other["upper_ok"] is False
    assert other["q_from_561"] != res["q"]


def test_ensemble_shifts_from_kerr_entropy_vs_sen():
    """Summing exp S_BH(M, J3) over J3 shifts the fixed-J3 log coefficient by +1 ln a; singlets by -2 ln a.
    Compared with the differences of Sen's Eqs. (1.1), (1.4), (1.5) (D = 4, N_C = 1, N_R = 3)."""
    slopes = ensemble_log_slopes()
    assert abs(slopes["mixed_minus_fixed_J3"][-1] - 1.0) < 1e-3
    assert abs(slopes["singlet_minus_fixed_J3"][-1] + 2.0) < 1e-2
    # convergence toward the asymptotic slopes as M grows
    assert abs(slopes["mixed_minus_fixed_J3"][-1] - 1.0) < abs(slopes["mixed_minus_fixed_J3"][0] - 1.0)
    assert abs(slopes["singlet_minus_fixed_J3"][-1] + 2.0) < abs(slopes["singlet_minus_fixed_J3"][0] + 2.0)
    c_local = verify_567c_assembly()["C_local_smooth_bulk"]
    sen = sen_ensemble_coefficients(c_local)
    assert sen["mixed"] - sen["fixed_J3"] == 1
    assert sen["singlet"] - sen["fixed_J3"] == -2
    # Sen's mixed (fixed M, J3 summed) coefficient of ln A = (1/2) ln-a coefficient equals Eq. (5.69)
    fixed_mass = verify_clock_power_counting(verify_567c_assembly()["coefficient_log_s_567c"])["fixed_mass_coeff_log_s"]
    assert sen["mixed"] / 2 == fixed_mass
    assert sen["singlet"] / 2 == sp.Rational(77, 90)
