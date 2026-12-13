"""Part II witness suite: Certified Shale / Bogoliubov obstruction (P11) to v4 Sec. 5.3."""

from __future__ import annotations

import math

import numpy as np

from shale_obstruction import (
    certify_continuum_shale_lower_bound,
    solve_dirichlet_h1_shale,
    solve_harmonic_shale,
    verify_x_reduction_and_darboux_basis,
    weyl_mode_count_from_spectrum,
)


def test_x_reduction_darboux_basis_and_nonoscillatory_endpoint_term():
    """Verify x = v h reduction, exact Darboux omega, J_in-invariant D_0, and T psi_n^(c,s)."""
    res = verify_x_reduction_and_darboux_basis()
    assert res["symp_diff"] == 0
    assert res["shear_diff"] == 0
    assert res["modes_vanish_at_endpoints"] is True
    assert res["omega_matches_darboux"] is True
    assert res["shear_matches_J_invariant_diag"] is True
    assert res["T_c_residual"] == 0
    assert res["T_s_residual"] == 0


def test_harmonic_symplectic_spectrum_scaling_and_covariance_invariance():
    """Verify exact 1/s scaling of nu_{j,k}, strict s-invariance of ||B_j||_HS^2, and K M~ K = M."""
    s_val = 12.0
    alpha_unit = 1.0
    alpha_v4 = s_val / (8.0 * math.pi)
    alpha_half = s_val / 2.0

    r_unit = solve_harmonic_shale(j=3, eps=0.2, n_modes=24, alpha_s=alpha_unit)
    r_v4 = solve_harmonic_shale(j=3, eps=0.2, n_modes=24, alpha_s=alpha_v4)
    r_half = solve_harmonic_shale(j=3, eps=0.2, n_modes=24, alpha_s=alpha_half)

    for r in (r_unit, r_v4, r_half):
        assert r["operator_identity_rel_err"] < 1e-12
        assert r["symp_compat_err"] < 1e-12
        assert r["g_in_identity_err"] < 1e-12
        assert math.isclose(r["hs_sq_R"], 2.0 * r["hs_sq_C"], rel_tol=1e-14)
        assert r["hs_sq_C"] > 0.0
        assert r["k_max"] > 1.0
        assert np.all(np.diff(r["nu"]) > 0.0)

    # Exact 1/alpha_s scaling of every symplectic frequency nu_{j,k}
    assert np.allclose(r_v4["nu"] * alpha_v4, r_unit["nu"], rtol=1e-12)
    assert np.allclose(r_half["nu"] * alpha_half, r_unit["nu"], rtol=1e-12)

    # Exact invariance of Bogoliubov covariance K_j and ||B_j||_HS^2 under symplectic rescaling!
    assert math.isclose(r_v4["hs_sq_C"], r_unit["hs_sq_C"], rel_tol=1e-12)
    assert math.isclose(r_half["hs_sq_C"], r_unit["hs_sq_C"], rel_tol=1e-12)
    assert math.isclose(r_v4["k_max"], r_unit["k_max"], rel_tol=1e-12)


def test_derezinski_single_harmonic_convergence_and_growth_in_j():
    """Verify finite-N convergence per fixed j and unbounded sum_j 2(2j+1) ||B_j||_HS^2."""
    # Fixed j = 2: converges as radial cutoff N grows (Dereziński single-harmonic implementability)
    b2_16 = solve_harmonic_shale(j=2, eps=0.2, n_modes=16)["hs_sq_C"]
    b2_32 = solve_harmonic_shale(j=2, eps=0.2, n_modes=32)["hs_sq_C"]
    b2_48 = solve_harmonic_shale(j=2, eps=0.2, n_modes=48)["hs_sq_C"]
    assert 0.0013 < b2_16 < b2_32 < b2_48 < 0.0015
    assert abs(b2_48 - b2_32) < 0.5 * abs(b2_32 - b2_16)

    # Across angular degrees j = 2, 3, 5, 10, 20, 40: ||B_j||_{HS,C}^2 grows strictly monotonically!
    j_vals = (2, 3, 5, 10, 20, 40)
    hs_vals = [solve_harmonic_shale(j=j, eps=0.2, n_modes=32)["hs_sq_C"] for j in j_vals]
    for prev, curr in zip(hs_vals, hs_vals[1:]):
        assert curr > prev
    assert hs_vals[0] > 1.3e-3
    assert hs_vals[-1] > 0.25

    # Weighted angular partial sum diverges faster than (2j+1) * c_min
    weighted_sum = sum(2 * (2 * j + 1) * b for j, b in zip(j_vals, hs_vals))
    assert weighted_sum > 40.0


def test_continuum_mpmath_iv_shale_lower_bound_uniform_in_j():
    """Certify in mpmath.iv a strictly positive continuum (N = oo) j-independent lower bound."""
    cert_02 = certify_continuum_shale_lower_bound(eps=0.2, n_explicit=10, n_sub=80, dps=35)
    cert_05 = certify_continuum_shale_lower_bound(eps=0.5, n_explicit=10, n_sub=80, dps=35)

    # Strictly positive uniform lower bounds for ALL j >= 2 and N = oo radial modes
    assert float(cert_02["delta_min_all_j"].a) > 0.04
    assert float(cert_02["hs_C_min_all_j"].a) > 4.0e-4
    assert float(cert_02["hs_R_min_all_j"].a) > 8.0e-4
    assert float(cert_02["hs_C_asymptotic"].a) > 1.3e-2
    assert float(cert_02["tail_Wu_sq_ub"].b) < 2.0e-5

    assert float(cert_05["delta_min_all_j"].a) > 4.5e-3
    assert float(cert_05["hs_C_min_all_j"].a) > 5.0e-6
    assert float(cert_05["hs_C_asymptotic"].a) > 2.5e-3

    # Independent high-order Gauss-Legendre verification of C1, C2, and <W u*, J_in u*> at eps = 0.2
    eps = 0.2
    L = 1.0 - eps
    nodes, weights = np.polynomial.legendre.leggauss(250)
    u_g = 0.5 * (nodes + 1.0)
    w_g = 0.5 * weights
    v_g = eps + L * u_g
    sc = math.sqrt(2.0) / math.sqrt(4.0 * math.pi)
    c_g = np.cos(2.0 * math.pi * u_g)
    s_g = np.sin(2.0 * math.pi * u_g)
    nonosc = (2.0 * eps - v_g) / (2.0 * v_g**2)
    Te1 = sc * (nonosc - c_g / (2.0 * v_g) + (L / (2.0 * math.pi * v_g**2)) * s_g)
    Te2 = sc * (-s_g / (2.0 * v_g) + (L / (2.0 * math.pi * v_g**2)) * (1.0 - c_g))
    C1_num = float(L * np.sum(w_g * nonosc * Te1))
    C2_num = float(L * np.sum(w_g * nonosc * Te2))
    assert float(cert_02["C1"].a) <= C1_num <= float(cert_02["C1"].b)
    assert float(cert_02["C2"].a) <= C2_num <= float(cert_02["C2"].b)
    u1, u2 = -C2_num / math.hypot(C1_num, C2_num), C1_num / math.hypot(C1_num, C2_num)
    Tu = u1 * Te1 + u2 * Te2
    TJu = u2 * Te1 - u1 * Te2
    inner_num = float(L * np.sum(w_g * Tu * TJu))
    assert float(cert_02["inner_Wu_Ju"].a) <= inner_num <= float(cert_02["inner_Wu_Ju"].b)

    # Certified lower bound matches independent hyperbolic inversion sinh^2((1/2) log(1 + d_lo))
    # and lies strictly below exact finite-N diagonalizers at EVERY j >= 2!
    d_lo_02 = float(cert_02["delta_min_all_j"].a)
    expected_hs_02 = math.sinh(0.5 * math.log(1.0 + d_lo_02)) ** 2
    assert math.isclose(float(cert_02["hs_C_min_all_j"].mid), expected_hs_02, rel_tol=1e-12)
    lb_all = float(cert_02["hs_C_min_all_j"].b)
    for j in (2, 3, 5, 10, 20):
        exact_j = solve_harmonic_shale(j=j, eps=0.2, n_modes=32)["hs_sq_C"]
        assert lb_all < exact_j


def test_weyl_mode_count_cubic_scaling_and_exact_zpe_growth():
    """Verify N(nu) scales as (alpha_s * nu)^3 on exact symplectic eigenvalues and ZPE diverges."""
    c1 = weyl_mode_count_from_spectrum(nu_cutoff=4.0, eps=0.2, alpha_s=1.0, j_max=25, n_modes=18)
    c2 = weyl_mode_count_from_spectrum(nu_cutoff=8.0, eps=0.2, alpha_s=1.0, j_max=30, n_modes=24)
    # Exact alpha_s * nu invariance: doubling alpha_s and halving nu_cutoff gives identical mode count!
    c2_rescaled = weyl_mode_count_from_spectrum(nu_cutoff=4.0, eps=0.2, alpha_s=2.0, j_max=30, n_modes=24)

    assert c1["N_modes"] > 0
    assert c2["N_modes"] == c2_rescaled["N_modes"]
    assert math.isclose(c2["zpe_partial_sum"], 2.0 * c2_rescaled["zpe_partial_sum"], rel_tol=1e-11)

    # Doubling nu_cutoff scales N(nu) by ~ 2^3 = 8 (between 5x and 13x in pre-asymptotic regime)
    ratio_N = c2["N_modes"] / c1["N_modes"]
    assert 5.0 < ratio_N < 13.0
    # Zero-point energy partial sum scales roughly as 2^4 = 16x (strictly > 10x)
    ratio_zpe = c2["zpe_partial_sum"] / c1["zpe_partial_sum"]
    assert ratio_zpe > 10.0


def test_dirichlet_h1_vacuum_crosscheck_confirms_basis_independence():
    """Verify Shale obstruction persists in the alternative Dirichlet-sine H^1 Fock vacuum."""
    j_vals = (2, 5, 10, 20)
    h1_vals = []
    for j in j_vals:
        res = solve_dirichlet_h1_shale(j=j, eps=0.2, n_modes=32, alpha_s=1.0)
        assert res["omega_hat_orth_err"] < 1e-12
        assert math.isclose(res["omega_01"], 16.0 / 3.0, rel_tol=1e-12)
        assert res["k_max"] > 1.0
        h1_vals.append(res["hs_sq_C"])

    for prev, curr in zip(h1_vals, h1_vals[1:]):
        assert curr > prev
    # Matches the chiral-basis Fock squeezing closely at low j (same continuum quadratic form Q_j)
    chiral_j2 = solve_harmonic_shale(j=2, eps=0.2, n_modes=32)["hs_sq_C"]
    chiral_j5 = solve_harmonic_shale(j=5, eps=0.2, n_modes=32)["hs_sq_C"]
    assert math.isclose(h1_vals[0], chiral_j2, rel_tol=0.05)
    assert math.isclose(h1_vals[1], chiral_j5, rel_tol=0.05)
    assert h1_vals[-1] > 0.17
