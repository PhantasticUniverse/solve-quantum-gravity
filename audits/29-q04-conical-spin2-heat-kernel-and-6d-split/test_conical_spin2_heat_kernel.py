"""Layer 1 witnesses for Part I: singular-cone vs. blunt-cone spin-2 + ghost heat kernel."""

from __future__ import annotations

from fractions import Fraction

import mpmath as mp
import sympy as sp

from conical_spin2_heat_kernel import (
    conical_product_c_alpha_s2_coefficients,
    dipole_north_pole_mass_interval,
    four_lever_sen_decomposition,
    fursaev_1994_scalar_a2_on_schwarzschild,
    fursaev_miele_all_spins_a1_comparison,
    fursaev_miele_dipole_mode_on_s2_beta,
    s2_heat_kernel_coefficients,
    schwarzschild_4d_offshell_a4_horizon,
)


def test_s2_gilkey_matches_exact_spectral_coefficients_all_spins():
    """Gilkey a_0, a_2, a_4 traces on round S^2 match exact spectral/FM decompositions for spins 0, 1, 2."""
    b = sp.Symbol("b", positive=True)
    res = s2_heat_kernel_coefficients(b)
    expected = {
        "scalar": (4 * sp.pi * b**2, sp.Rational(4, 3) * sp.pi, sp.Rational(4, 15) * sp.pi / b**2),
        "hodge_vector": (8 * sp.pi * b**2, -sp.Rational(16, 3) * sp.pi, sp.Rational(8, 15) * sp.pi / b**2),
        "gravity_ghost": (8 * sp.pi * b**2, sp.Rational(32, 3) * sp.pi, sp.Rational(88, 15) * sp.pi / b**2),
        "lichnerowicz": (12 * sp.pi * b**2, -28 * sp.pi, sp.Rational(244, 5) * sp.pi / b**2),
    }
    for key, exp_tuple in expected.items():
        for idx in range(3):
            assert sp.simplify(res[key]["gilkey"][idx] - exp_tuple[idx]) == 0
            assert sp.simplify(res[key]["spectral"][idx] - exp_tuple[idx]) == 0


def test_fursaev_miele_dipole_mode_norm_and_orbifold_vs_nfold_threshold():
    """Exact metric derivation of FM (hep-th/9605153) spin-2 dipole mode on S^2_beta.

    Verifies: eigenvalue gamma*(gamma+1), div=0, tr=0, vanishing at smooth gamma=1,
    exact norm density 2*gamma^2*(gamma-1)^2*c^(2*gamma-3)*(c^4 - 8c^2 + 8), exact Beta/Gamma
    norm matching FM Eq. (3.24) identically, and normalizability iff alpha < 1 (divergent on n-fold covers).
    """
    res = fursaev_miele_dipole_mode_on_s2_beta()
    g = res["gamma"]
    c = res["c_cos_theta"]
    assert sp.simplify(res["eigenvalue"] - g * (g + 1)) == 0
    assert res["div_V"] == 0
    assert res["tr_h"] == 0
    assert res["norm_density_at_smooth"] == 0
    expected_dens = 2 * g**2 * (g - 1) ** 2 * c ** (2 * g - 3) * (c**4 - 8 * c**2 + 8)
    assert sp.simplify(res["norm_density"] - expected_dens) == 0
    assert res["ratio_to_fm_eq324"] == 1
    # Integrability threshold: pole exponent 2*gamma - 3 > -1 iff gamma > 1 (alpha < 1)
    threshold = sp.solve(sp.Eq(res["pole_exponent"], -1), g)
    assert threshold == [1]
    # For any integer n-fold cover alpha = n >= 2, gamma = 1/n <= 1/2 gives pole exponent <= -2 (non-integrable)
    for n_cov in (1, 2, 3, 5):
        assert res["pole_exponent"].subs(g, sp.Rational(1, n_cov)) <= -1


def test_fursaev_miele_dipole_delta_concentration_certified_interval():
    """Outward-rounded `mpmath.iv` proof that dipole mode mass concentrates as 1/2 per pole as alpha -> 1^-."""
    # Fixed cap half-angle delta = 0.25 rad; as gamma -> 1^+ (alpha -> 1^-), fraction in north cap -> 1/2
    frac_far = dipole_north_pole_mass_interval("1.5", "0.25")
    frac_mid = dipole_north_pole_mass_interval("1.01", "0.25")
    frac_close = dipole_north_pole_mass_interval("1.0001", "0.25")
    frac_ultra = dipole_north_pole_mass_interval("1.000001", "0.25")

    # Independent direct quadrature cross-check at gamma = 1.5, delta = 0.25 rad:
    with mp.workdps(30):
        g_q = mp.mpf("1.5")
        d_q = mp.mpf("0.25")
        dens = lambda th: (mp.cos(th) ** (2 * g_q - 3)) * (mp.cos(th) ** 4 - 8 * mp.cos(th) ** 2 + 8)
        cap_q = mp.quad(dens, [mp.pi / 2 - d_q, mp.pi / 2])
        tot_q = 2 * mp.quad(dens, [0, mp.pi / 2])
        frac_quad = cap_q / tot_q
        assert abs(frac_far.mid - frac_quad) < mp.mpf("1e-12")

    assert frac_far.b < mp.mpf("0.49")
    assert frac_mid.a > mp.mpf("0.47") and frac_mid.b < mp.mpf("0.5")
    assert frac_close.a > mp.mpf("0.499") and frac_close.b < mp.mpf("0.5")
    assert frac_ultra.a > mp.mpf("0.49999") and frac_ultra.b < mp.mpf("0.5")
    # Monotonic convergence toward 1/2:
    assert frac_far.b < frac_mid.a and frac_mid.b < frac_close.a and frac_close.b < frac_ultra.a


def test_conical_product_c_alpha_s2_a2_and_a4_singular_vs_blunt():
    """Exact C_alpha x S^2 conical a_2 and a_4: blunt-cone matches O(1-alpha) for all spins, FM adds +2/3 jump."""
    res = conical_product_c_alpha_s2_coefficients()
    # Scalar and Hodge vector: zero jump at alpha=1 and exact O(1-alpha) match with blunt cone
    assert res["scalar"]["jump_at_alpha_1"] == 0
    assert res["scalar"]["blunt_linear_1_minus_alpha"] == sp.Rational(1, 18)
    assert res["scalar"]["singular_linear_1_minus_alpha"] == sp.Rational(1, 18)
    assert res["scalar"]["entropy_op_at_1"] == -sp.Rational(1, 18)

    assert res["hodge_vector"]["jump_at_alpha_1"] == 0
    assert res["hodge_vector"]["blunt_linear_1_minus_alpha"] == -sp.Rational(4, 9)
    assert res["hodge_vector"]["singular_linear_1_minus_alpha"] == -sp.Rational(4, 9)
    assert res["hodge_vector"]["entropy_op_at_1"] == sp.Rational(4, 9)

    # Lichnerowicz spin-2: analytic/n-fold branch matches blunt cone (-13/9), while FM singular
    # orbifold branch adds +8*pi in A_1 and +2/3 in A_2/(4pi)^2, shifting (alpha d_alpha - 1) by -2/3!
    assert res["lichnerowicz_analytic"]["jump_at_alpha_1"] == 0
    assert res["lichnerowicz_analytic"]["blunt_linear_1_minus_alpha"] == -sp.Rational(13, 9)
    assert res["lichnerowicz_analytic"]["singular_linear_1_minus_alpha"] == -sp.Rational(13, 9)
    assert res["lichnerowicz_analytic"]["entropy_op_at_1"] == sp.Rational(13, 9)

    assert res["fm_contact_jump_a1_per_area"] == 8 * sp.pi
    assert res["fm_contact_jump_a2_over_16pi2"] == sp.Rational(2, 3)
    assert res["lichnerowicz_singular_fm"]["jump_at_alpha_1"] == sp.Rational(2, 3)
    assert res["lichnerowicz_singular_fm"]["singular_linear_1_minus_alpha"] == -sp.Rational(13, 9)
    assert res["lichnerowicz_singular_fm"]["entropy_op_at_1"] == sp.Rational(7, 9)
    assert (
        res["lichnerowicz_singular_fm"]["entropy_op_at_1"]
        - res["lichnerowicz_analytic"]["entropy_op_at_1"]
        == -sp.Rational(2, 3)
    )


def test_fursaev_1994_exact_scalar_conical_a4_matches_schwarzschild_bulk():
    """Fursaev (hep-th/9405143) exact scalar conical a_4 reproduces K_4^{scalar} = 1/45 on 4D Schwarzschild."""
    res = fursaev_1994_scalar_a2_on_schwarzschild()
    assert res["K4_scalar_cone"] == sp.Rational(1, 45)
    assert res["K4_scalar_bulk"] == sp.Rational(1, 45)
    assert res["K4_scalar_cone"] == res["K4_scalar_bulk"]
    # O((1 - alpha)^2) nonlinear conical curvature term is nonzero even on Ricci-flat Schwarzschild:
    assert res["O_1_minus_alpha_sq"] != 0


def test_schwarzschild_4d_offshell_de_donder_vs_lichnerowicz_a4():
    """On 4D Schwarzschild horizon, off-shell D_2 and Lichnerowicz agree at O(eps) (212/45) but split at O(eps^2)."""
    res = schwarzschild_4d_offshell_a4_horizon()
    # Individual sector K_4^{cone}: graviton = 38/9, ghost = -11/45, graviton - 2*ghost = 212/45
    assert res["D2_offshell"]["K4_cone"] == sp.Rational(38, 9)
    assert res["D2_lichnerowicz"]["K4_cone"] == sp.Rational(38, 9)
    assert res["D1_gravity_ghost"]["K4_cone"] == -sp.Rational(11, 45)
    assert res["D1_hodge_vector"]["K4_cone"] == -sp.Rational(11, 45)

    comb = res["graviton_minus_2ghosts_offshell"]
    assert comb["K4_cone"] == sp.Rational(212, 45)
    assert comb["K4_bulk"] == sp.Rational(212, 45)
    assert res["graviton_minus_2ghosts_lichnerowicz"]["K4_cone"] == sp.Rational(212, 45)
    assert res["graviton_minus_2hodge_lichnerowicz"]["K4_cone"] == sp.Rational(212, 45)

    # Exact O(eps^2) off-shell sensitivity: quadratic Ricci terms distinguish D_2 vs Delta_L and ghost vs Hodge!
    # For off-shell graviton - 2 ghosts, 't Hooft-Veltman's (7/10) Ric^2 + (1/60) R^2 at Ric^2 = 2 eps^2,
    # R^2 = 4 eps^2 gives (7/5 + 1/15) eps^2 = (22/15) eps^2, whereas Lichnerowicz gives 142/15 (or 182/15 w/ Hodge).
    assert res["D2_offshell"]["d2a4_dk01_sq_half"] == sp.Rational(14, 3)
    assert res["D2_lichnerowicz"]["d2a4_dk01_sq_half"] == sp.Rational(38, 3)
    assert res["D1_gravity_ghost"]["d2a4_dk01_sq_half"] == sp.Rational(8, 5)
    assert res["D1_hodge_vector"]["d2a4_dk01_sq_half"] == sp.Rational(4, 15)
    assert res["graviton_minus_2ghosts_offshell"]["d2a4_dk01_sq_half"] == sp.Rational(22, 15)
    assert res["graviton_minus_2ghosts_lichnerowicz"]["d2a4_dk01_sq_half"] == sp.Rational(142, 15)
    assert res["graviton_minus_2hodge_lichnerowicz"]["d2a4_dk01_sq_half"] == sp.Rational(182, 15)


def test_four_lever_sen_decomposition_and_all_failure_branches():
    """Matching Sen's c_M = +106/45 (W_log = -106/45) requires blunt-cone, Dirichlet ghost, Delta K_4=0, and gamma=1."""
    k4 = schwarzschild_4d_offshell_a4_horizon()["graviton_minus_2ghosts_offshell"]["K4_cone"]
    fm_jump = conical_product_c_alpha_s2_coefficients()["fm_contact_jump_a2_over_16pi2"]

    # Branch 1: Baseline Chandrasekaran v4 / Sen mixed ensemble
    base = four_lever_sen_decomposition(k4)
    assert base["w4"] == sp.Rational(167, 90)
    assert base["c_D"] == sp.Rational(257, 90)
    assert base["q"] == sp.Rational(257, 302)
    assert base["c_M"] == sp.Rational(106, 45)
    assert base["W_eff_action_log"] == -sp.Rational(106, 45)

    # Branch 2: Sign-consistent algebraic continuation of the C_alpha x S^2 FM jump (+2/3)
    # shifts K_4 by +2/3 (212/45 -> 242/45) and c_M by +1/3 (106/45 -> 121/45).
    # (Self-corrected 2026-12-22 after Audit 36 Lean formalization caught a sign mismatch
    #  between (alpha d_alpha - 1) and (1 - alpha d_alpha) that had produced 91/45.)
    fm_branch = four_lever_sen_decomposition(k4, fm_contact_jump=fm_jump)
    assert fm_branch["K4_eff"] == sp.Rational(242, 45)
    assert fm_branch["c_M"] == sp.Rational(121, 45)
    assert fm_branch["c_M"] - base["c_M"] == sp.Rational(1, 3)
    assert fm_branch["c_D"] == sp.Rational(287, 90)
    assert fm_branch["q"] == sp.Rational(287, 332)

    # Branch 3: Audit 28 SO(3) tangent/L^2 ghost zero-mode BC (3 modes, beta=3) shifts c_M by -3/2 to 77/90 (Sen singlet)
    ghost_branch = four_lever_sen_decomposition(k4, n_ghost_zero_modes=3, ghost_beta=3)
    assert ghost_branch["ghost_log_s"] == -sp.Rational(3, 2)
    assert ghost_branch["c_M"] == sp.Rational(77, 90)
    assert ghost_branch["q"] == sp.Rational(122, 167)

    # Branch 4: Broad Kerr-ball spin variance (gamma=2, 3 dirs) shifts c_M by -3/2 to 77/90 while leaving c_D unchanged
    spin_branch = four_lever_sen_decomposition(k4, spin_variance_gamma=2, n_degenerate_spin_dirs=3)
    assert spin_branch["c_D"] == base["c_D"]
    assert spin_branch["c_M"] == sp.Rational(77, 90)

    # Branch 5: Reduced-vs.-covariant measure discrepancy Delta K_4 != 0 shifts c_D and c_M identically by Delta K_4 / 2
    dk_val = Fraction(7, 15)
    meas_branch = four_lever_sen_decomposition(k4, delta_k4_measure=dk_val)
    assert meas_branch["c_D"] - base["c_D"] == sp.Rational(7, 30)
    assert meas_branch["c_M"] - base["c_M"] == sp.Rational(7, 30)
    # Exact cancellation check: Delta K_4 = -2/3 cancels +2/3 FM contact jump, illustrating non-uniqueness without A09
    cancel = four_lever_sen_decomposition(k4, fm_contact_jump=fm_jump, delta_k4_measure=-fm_jump)
    assert cancel["c_M"] == sp.Rational(106, 45)


def test_fursaev_miele_all_spins_a1_uniqueness_of_spin2_entropy_shift():
    """Across spins 0, 1/2, 1, 3/2, 2 in 4D, ONLY spin-2 shifts the conical entropy operator (by +2)."""
    res = fursaev_miele_all_spins_a1_comparison(dim=4)
    for sp_key in ("spin_0", "spin_1/2", "spin_1"):
        assert res[sp_key]["jump_at_alpha_1"] == 0
        assert res[sp_key]["entropy_shift"] == 0
        assert res[sp_key]["energy_deriv_shift_over_4pi"] == 0

    # Spin 3/2: linear-in-beta jump +16*pi in 4D drops out of (alpha d_alpha - 1) entropy, shifts energy by +4
    assert res["spin_3/2"]["jump_at_alpha_1"] == 16 * sp.pi
    assert res["spin_3/2"]["entropy_shift"] == 0
    assert res["spin_3/2"]["energy_deriv_shift_over_4pi"] == 4

    # Spin 2 (Lichnerowicz): constant jump +8*pi survives (alpha d_alpha - 1), shifting c^{(2)} by +2 (FM Eq. 5.10b)
    assert res["spin_2"]["c_smooth"] == -sp.Rational(13, 3)
    assert res["spin_2"]["jump_at_alpha_1"] == 8 * sp.pi
    assert res["spin_2"]["entropy_coeff_blunt"] == -sp.Rational(13, 3)
    assert res["spin_2"]["entropy_coeff_singular"] == -sp.Rational(7, 3)
    assert res["spin_2"]["entropy_shift"] == 2
    assert res["spin_2"]["energy_deriv_shift_over_4pi"] == 0
