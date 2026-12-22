"""Pytest Layer 1 witnesses for arXiv:2611.34924v5 Sec. 5.3 & App. D.3 (D.37)-(D.49)."""

from __future__ import annotations

import mpmath as mp
import sympy as sp

from v5_hawking_and_thooft import (
    darbouxx2_spacing_check,
    hawking_mass_flux_symbolic,
    reall_cap_spinors_symbolic,
    thooft_prefactor_iv,
    thooft_quadratic_constants_symbolic,
)


def test_v5_hawking_mass_flux_and_reall_cap_positivity():
    """Verify (5.27)-(5.28), (D.37)-(D.41) Hawking mass flux, Lambda shift, and Reall spinor identity."""
    flux = hawking_mass_flux_symbolic()
    assert flux["gb_cancellation"] == 0
    eps, b, Lam_any = flux["eps"], flux["b"], flux["Lambda_any"]
    assert sp.simplify(flux["cosmo_delta_q_units"] - b**2 * Lam_any * (1 - eps**3) / 3) == 0
    # At Lambda = 0 the cosmological shift vanishes; at Lambda < 0 (AdS) it is strictly negative for eps < 1.
    assert flux["cosmo_delta_q_units"].subs(Lam_any, 0) == 0
    assert float(flux["cosmo_delta_q_units"].subs({Lam_any: -1, b: 1, eps: sp.Rational(1, 5)})) < -0.33

    v, tr_dh2 = flux["v"], flux["tr_dh2"]
    assert sp.simplify(flux["rad_term"] - v**2 * tr_dh2 / 8) == 0

    reall = reall_cap_spinors_symbolic()
    assert reall["sum_F_sq"] == 1
    assert sp.simplify(reall["sum_ethbar_sq"] - reall["expected_ethbar_sq"]) == 0
    assert reall["d41_minus_d37"] == 0
    # Verify explicitly on concrete cap data: eps = 1/5, b = 1, flat Minkowski Theta_(n) = -1/(b^2 eps) = -5
    # gives E_H(C_eps) = 0 identically!
    flat_val = sp.simplify(
        reall["d41_integral"].subs({reall["eps"]: sp.Rational(1, 5), reall["b"]: 1, reall["theta_n_avg"]: -5})
    )
    assert flat_val == 0


def test_v5_d42_to_d49_exact_mode_counting_and_thooft_3_4_bound():
    """Verify every algebraic constant in (D.42)-(D.49) and certify c(eps) < 1 in 50-digit mpmath.iv."""
    darb = darbouxx2_spacing_check()
    assert darb["osc_energy_diff"] == 0

    sym = thooft_quadratic_constants_symbolic()
    j, J = sp.symbols("j J", integer=True, positive=True)
    assert sp.simplify(sym["d43_margin"] - (j - 2)) == 0
    assert sym["ibp_diff"] == 0
    assert sp.simplify(sym["ang_sum"] - (J**2 + 2 * J - 3)) == 0
    assert sp.simplify(sym["d47_margin"] - sp.Rational(1, 3) * (J - 3) ** 2) == 0
    # Verify strict nonnegativity and unique equality at J = 3 across J = 2..12
    for J_val in range(2, 13):
        margin_val = sym["d47_margin"].subs(J, J_val)
        if J_val == 3:
            assert margin_val == 0
        else:
            assert margin_val > 0
    assert sym["d47_diff"] == 0
    assert sp.simplify(sym["bose_int"] - sp.pi**4 / 15) == 0
    assert sym["d48_diff"] == 0
    assert sym["stat_check"] == 0
    # Second derivative at stationary point is strictly positive (true global minimum over beta > 0)
    assert float(sym["d2f_star"].subs({sym["eps"]: sp.Rational(1, 5), sym["s"]: 10, sym["E_q"]: 1})) > 0
    assert sym["d49_diff"] == 0

    # Rigorous 50-digit interval enclosures of c(eps) at eps = 0, 1/5, 1/2
    c0 = thooft_prefactor_iv(0, 1)["prefactor"]
    c15 = thooft_prefactor_iv(1, 5)["prefactor"]
    c12 = thooft_prefactor_iv(1, 2)["prefactor"]
    assert mp.mpf("0.805700") < c0.a and c0.b < mp.mpf("0.805701")
    assert c0.b < mp.mpf("1.0")
    assert c15.b < c0.a
    assert c12.b < c15.a
    assert mp.mpf("0.67750") < c12.a and c12.b < mp.mpf("0.67752")
