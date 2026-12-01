"""Pytest witnesses for Audit 16 (C06 / T01), Part II: A. M. Silva, arXiv:2611.36695v1.

Eqs. (3)-(17) and App. A-C are recomputed from the Sachs solution (3) and the mode expansion (4); l_P = 1, b = 1.
Every exponent is a successive two-point log-log slope on the stated ladder.  Every "infimum" is over all states of a
FINITE oscillator system (UV cutoff, quadrature grids, and for S^2 an angular truncation j <= j_max): the ladders
corroborate Silva's unboundedness; they do not fix an asymptotic slope.
"""

from __future__ import annotations

import math

import mpmath as mp
import numpy as np
import pytest
import sympy as sp

from silva_sampled_clock import (
    app_c_packet,
    area_cap,
    boost_vector_field,
    averaged_cone_infimum,
    bump_norms,
    clock_floor_exact,
    cumulative_density,
    fewster_bound_exact,
    fewster_floor_for_profile,
    j_closed,
    j_quadrature,
    j_reference,
    limiting_diagonal_G0,
    local_exponents,
    raised_cosine_norms,
    response_bounds,
    sampled_cone_infimum,
    single_cone_infimum,
    single_cone_vacuum_closed,
    symbolic_clock_bound_algebra,
    symbolic_helicity_selection,
    symbolic_polarisation_identities,
    symbolic_response_identities,
    symbolic_vacuum_coefficient,
    trial_state_minimum,
    uniform_density_constant_enclosure,
    vacuum_remainder_exact,
    vacuum_term_relative_remainder,
)


def test_sachs_response_closed_forms_exact_J_and_abel_integral():
    """(6) -> (19) symbolically; z^4|H|^2 = z^2 + 4cos z - 8 sin z/z + 8(1 - cos z)/z^2 exactly, hence the closed form
    J(Z) = Z^3/3 + 4 sin Z - 8(1 - cos Z)/Z (so J = Z^3/3 + O(1), no Z^2 or log term); App. A's Abel integral
    int_0^inf z^4 H^2 = -24 i int int t^2 s^2/(t+s)^5 = -5i/4; App. A's two-sided J bounds hold for 4 <= Z <= 1000."""
    s = symbolic_response_identities()
    assert s["eq19_closed_form"] and s["density_closed_form"] and s["J_derivative"]
    assert s["J_at_zero"] == 0 and s["H_at_zero"] == sp.Rational(1, 3)
    assert s["abel_double_integral"] == sp.Rational(5, 96) and s["abel_I"] == -5 * sp.I / 4
    for Z in (3.0, 10.0, 57.3):
        assert abs(j_quadrature(Z) / float(j_closed(Z)) - 1) < 1e-12
    Z = np.linspace(4.0, 1000.0, 200001)
    J = j_closed(Z)
    assert np.all(J >= Z**3 / 3 - 2 * Z**2 - 8 * Z)
    assert np.all(J <= Z**3 / 3 + 2 * Z**2 + 12 * Z + 16 * np.log(Z) + 16)
    assert np.all(np.abs(J - Z**3 / 3) <= 4.0 + 16.0 / Z + 1e-6)


def test_polarisation_sum_curvature_contraction_and_helicity_selection():
    """Rational-parametrised symbolic checks of Sec. 2: (P V_A).(P V_B) = q^2 d_AB; the TT plane-wave curvature
    contraction equals R_AB = (1/2) V_A V_B e; sum_lambda R_AB R_CD = (q^4/4)(dd + dd - dd) (so Eq. 7 holds and
    sigma_11, sigma_12 are uncorrelated copies); tracelessness; the Sachs integral gives -r H(qr) R; sigma_mm couples
    only to helicity +2."""
    s = symbolic_polarisation_identities()
    assert all(s.values()), s
    h = symbolic_helicity_selection()
    assert h["plus_selection"] and h["minus_vanishes"]


def test_response_bounds_and_uniform_density_constant():
    """|H| <= 1/3 is sharp (z -> 0); Silva's |zH| <= 2 holds with sharp maximum 1.0631 at z = 5.487.
    c_J = sup_Z 3J(Z)/Z^3 is ENCLOSED in [1.022231, 1.022232] (outward-rounded interval branch-and-bound on [3, 9],
    analytic bounds 0.6 and 1 + 12/729 outside), attained near Z = 7.31; so rho_r <= 1.022232 (16/3pi) w^3 (1.0222 is
    NOT an upper bound) and the (64/3pi) w^3 bound behind (11) is 3.913x loose.  The analytic tail bounds need the
    search to cover [3, 9]: a narrower interval ((8, 9) would return 1.016476, (3, 8), (0, 9)) raises ValueError; a
    wider one, (1, 12), returns the same enclosure."""
    b = response_bounds()
    assert abs(b["max_abs_H"] - 1 / 3) < 1e-9
    assert 1.0630 < b["max_abs_zH"] < 1.0632 and 5.48 < b["argmax_zH"] < 5.50
    enc = uniform_density_constant_enclosure()
    assert 1.022231 <= enc["lower"] <= enc["upper"] <= 1.022232 and enc["outside_bound"] < enc["lower"]
    assert 7.30 < enc["argmax"] < 7.33 and enc["lower"] <= b["c_J"] <= enc["upper"]
    assert b["c_J"] > 1.0222 and 3.913 < 4 / enc["upper"] < 4 / enc["lower"] < 3.914
    for lo, hi in ((8.0, 9.0), (3.0, 8.0), (0.0, 9.0)):
        with pytest.raises(ValueError, match=r"must contain \[3, 9\]"):
            uniform_density_constant_enclosure(lo, hi)
    wide = uniform_density_constant_enclosure(1.0, 12.0)
    assert 1.022231 <= wide["lower"] <= wide["upper"] <= 1.022232


def test_j_closed_form_is_stable_at_the_origin():
    """The closed form J = Z^3/3 + 4 sin Z - 8(1 - cos Z)/Z cancels to O(Z^5) (it returned NaN at 0 and
    -3.3e-12 at 1e-5).  j_closed uses the series sum_{n>=2} (-1)^n 8n Z^{2n+1}/(2n+2)! = Z^5/45 - Z^7/1680 + Z^9/113400
    for |Z| < 5 (double-double Horner, IEEE + and * only; odd by construction): J(0) = 0, J(1e-5) = 2.2222e-27, exactly
    odd, and within 4e-16 of a cancellation-proof mpmath reference on 1e-8 <= |Z| <= 31.6 including both switches; the
    cumulative density int_0^x J (double-double series below x = 8) matches mpmath to 1e-15 on both sides of its switch
    and at x = 3 and 5, where the plain closed form lost ~12 eps and ~2.5 eps (2.9e-15 on CI at x = 3)."""
    assert float(j_closed(0.0)) == 0.0
    assert abs(float(j_closed(1e-5)) / (1e-25 / 45 - 1e-35 / 1680) - 1) < 1e-12
    zs = np.concatenate([np.logspace(-8, 1.5, 40), [2.9999999, 3.0, 3.0000001, 4.9999999, 5.0, 5.0000001]])
    for z in zs:
        assert abs(float(j_closed(z)) / j_reference(z) - 1) < 4e-16
        assert float(j_closed(-z)) == -float(j_closed(z))
    for x in (1e-3, 0.5, 2.9999999, 3.0000001, 4.9999999, 5.0000001, 7.9999999, 8.0000001, 31.0):
        with mp.workdps(40):
            xm = mp.mpf(x)
            ref = float((xm**4 / 12 + 4 * (1 - mp.cos(xm)) - 8 * (mp.euler + mp.log(xm) - mp.ci(xm))) / mp.pi)
        assert abs(float(cumulative_density(np.array([x / 2, x / 2]), 1.0)[0]) / ref - 1) < 1e-15


def test_vacuum_term_coefficient_polarisation_factor_and_remainder():
    """Eq. (10) is a leading asymptote (Silva's '~'): mu_Lambda ~ (2/(3pi)) Lambda^4 int r f dr
    (= Lambda^4 b^2 (v^2 - eps^2)/(3pi) for the sharp profile), rho_r -> (16/3pi) w^3.  At fixed r the exact relative
    correction is [3(1 - cos 2x) - 6 Cin(2x)]/x^4, x = Lambda r (closed-form cumulative density vs mpmath, 1e-8), whose
    leading logarithmic coefficient is -6: x^4 rem + 6 log 2x = 3(1 - cos 2x) - 6 gamma + 6 Ci(2x) stays in
    [-3.6, 2.7] for 8 <= x <= 1e9.  This is far below Silva's 1/(Lambda eps b); the closed-form vacuum equals the
    polarisation-summed mode sum (to 1e-7)."""
    s = symbolic_vacuum_coefficient()
    assert s["mu_coefficient"] == 2 / (3 * sp.pi)
    assert s["sharp_profile_ok"] and s["rho_asymptotic_coefficient"] == sp.Rational(16, 3) / sp.pi
    for lam, r in ((40, 0.2), (160, 0.2), (40, 0.9), (400, 0.5)):
        rem = vacuum_term_relative_remainder(lam, r)
        x = lam * r
        assert rem < 0 and abs(rem / vacuum_remainder_exact(x) - 1) < 1e-8
        assert abs(rem) < 0.05 / x
    for x in (8.0, 36.0, 1e3, 1e4, 1e6, 1e9):
        assert -3.6 < x**4 * vacuum_remainder_exact(x) + 6 * math.log(2 * x) < 2.7
    for lam in (10, 40):
        assert abs(single_cone_vacuum_closed(lam) / single_cone_infimum(lam)["vacuum"] - 1) < 1e-7


def test_single_cone_finite_oscillator_infimum_grows_with_cutoff():
    """Sec. 3.2: the infimum over all states of the finite oscillator system discretising the cutoff normal-ordered
    single-cone focusing Xi_f (bump f on (0.2, 0.9), one generator) for Lambda = 10..160 is -15.7, -64.5, -195.6,
    -506.4, -1164.0; successive exponents fall 2.04, 1.60, 1.37, 1.20 (last-step slope ~ -8.2 per unit Lambda), which
    corroborates Silva's trial-state unboundedness; the ladder does not control the cutoff limit, so it does not fix an
    asymptotic slope.  Doubling the radial resolution changes nothing (< 1e-8 relative)."""
    lams = [10, 20, 40, 80, 160]
    vals = [single_cone_infimum(lam)["infimum"] for lam in lams]
    assert all(v < 0 for v in vals) and all(b < a for a, b in zip(vals, vals[1:]))
    ex = local_exponents(lams, vals)
    assert all(b < a for a, b in zip(ex, ex[1:]))
    assert 1.0 < ex[-1] < 1.25 and ex[0] > 1.9
    slope = (vals[-1] - vals[-2]) / (lams[-1] - lams[-2])
    assert -8.5 < slope < -8.0
    fine = single_cone_infimum(40, r_nodes=280)["infimum"]
    assert abs(fine / vals[2] - 1) < 1e-8


def test_generator_averaged_infimum_spin_weighted_sectors_and_sum_rule():
    """Sec. 3.2 / App. A 'average over generators' for the uniform weight on S^2, decomposed into spin-weight-2
    harmonic sectors truncated at j <= j_max: the averaged vacuum equals the single-generator vacuum (sum rule, 1e-7),
    the Wigner d^j_{2,-2} are orthogonal (1e-12) and the j-tail of the vacuum is negligible; the finite-system infimum
    is -12.2, -48.9, -146.9 at Lambda = 10, 20, 40, between the single-generator value and 0.  Each finite system has a
    finite lower bound; the infimum DECREASES across the tested truncations, so averaging over generators does not stop
    the decrease (corroborating Silva App. A)."""
    out = {lam: averaged_cone_infimum(lam) for lam in (10, 20, 40)}
    for lam, o in out.items():
        single = single_cone_infimum(lam)
        assert abs(o["vacuum"] / single["vacuum"] - 1) < 1e-7
        assert o["dmatrix_orthogonality_error"] < 1e-12 and o["tail_last3"] < 1e-15 * o["vacuum"]
        assert single["infimum"] < o["infimum"] < 0
    vals = [out[lam]["infimum"] for lam in (10, 20, 40)]
    ex = local_exponents([10, 20, 40], vals)
    assert ex[1] < ex[0] and 1.2 < ex[1] < 1.7
    assert vals[-1] < -140


def test_trial_states_scale_linearly_and_are_killed_by_time_sampling():
    """App. A trial superposition (two gravitons with energies in (Omega, 2 Omega), fixed null-frequency profile):
    min <psi, Xi psi> = n/2 - (n^2/4 + |k|^2)^{1/2} is exactly linear in Omega (ratio 2.000 per doubling);
    with time sampling (delta = 0.5) the pair amplitude is multiplied by g2hat(w + w') and the minimum vanishes
    (|k| suppressed > 10^4 at Omega = 20).  App. A's G(0) = (1/9) int r^3 f is reproduced."""
    mins = [trial_state_minimum(om)["min"] for om in (10, 20, 40, 80)]
    assert all(m < 0 for m in mins)
    for a, b in zip(mins, mins[1:]):
        assert abs(b / a - 2) < 1e-9
    for om in (20, 40):
        un = trial_state_minimum(om)
        sa = trial_state_minimum(om, delta=0.5)
        assert abs(sa["k"]) < 1e-4 * abs(un["k"]) and sa["min"] > -1e-10 and sa["n"] > 0
    g = limiting_diagonal_G0()
    assert abs(g["G0"].real / g["target"] - 1) < 1e-6 and abs(g["G0"].imag) < 1e-6 * g["target"]


def test_sampled_finite_system_infimum_respects_fewster_bound_unsampled_does_not():
    """Sec. 4: Bogoliubov infima of the finite (w, q)-grid time-sampled single-cone focusing (delta = 1) at Lambda = 4, 6, 8 are
    -0.054, -0.090, -0.116, inside the exact-density Fewster bound -3.46 (Silva's constant: -16.05), while the
    unsampled infimum at the same cutoffs (-1.53, -4.38, -9.64; same code path) crosses below the exact bound.
    The unsampled Bogoliubov value reproduces the independent field-space value of the single-cone test."""
    floor = fewster_floor_for_profile(1.0)
    assert -3.5 < floor["exact"] < -3.4 and floor["silva"] < 4 * floor["exact"]
    sampled, unsampled = [], []
    for lam in (4, 6, 8):
        sampled.append(sampled_cone_infimum(lam, 1.0)["infimum"])
        unsampled.append(sampled_cone_infimum(lam, None)["infimum"])
    assert all(floor["exact"] < s < 0 for s in sampled) and max(abs(s) for s in sampled) < 0.15
    assert unsampled[1] < floor["exact"] and unsampled[2] < 50 * min(sampled)
    assert abs(sampled_cone_infimum(10, None, r_nodes=40)["infimum"] / single_cone_infimum(10)["infimum"] - 1) < 1e-5


def test_fewster_constant_bump_norm_eta_scaling_and_clock_floor():
    """(11)-(14): the symbolic chain; the bump exp(-1/(1-t^2)) has ||g0''||^2 = 81.408 and a = 34.46 l_P^2/eta^4 at
    eps = 0.05 (Silva's numbers); cos^8(pi t/2) gives 128 pi^4/39.  With the exact density the per-radius bound is at
    most 1/4 of Silva's (-> 1/4 for r >> delta) and scales exactly as delta^{-4} F(r/delta) (pure delta^{-4} only for
    r >> delta: 16.1 for delta = 1/2 -> 1/4 at r = 0.9); for the cumulative clock (b = 1, eps = 0.05)
    the exact deficit is 0.080 L a/b at eta = 0.5 and 0.085 L a/b at eta = 0.25, so T_b >= L(b - a/b) holds with room."""
    assert all(symbolic_clock_bound_algebra().values())
    bn = bump_norms()
    assert abs(bn["g0pp_sq"] - 81.408) < 1e-3 and abs(bn["a_eta1"] - 34.46) < 5e-3
    rc = raised_cosine_norms(4)
    assert rc["ratio"] == sp.Rational(128, 39) * sp.pi**4
    for r in (0.1, 0.5, 0.9):
        for d in (0.5, 0.25):
            fb = fewster_bound_exact(r, d)
            assert abs(fb["gpp_sq"] * d**4 - bn["g0pp_sq"]) < 1e-6
            assert 0 < fb["B"] / fb["silva"] <= 0.2501
    assert fewster_bound_exact(0.9, 0.25)["B"] / fewster_bound_exact(0.9, 0.25)["silva"] > 0.2495
    ratio = fewster_bound_exact(0.9, 0.25)["B"] / fewster_bound_exact(0.9, 0.5)["B"]
    assert 15.5 < ratio < 16.5 and abs(ratio - 16) > 0.05
    scaled = [fewster_bound_exact(r, d)["B"] * d**4 for r, d in ((0.45, 0.25), (0.9, 0.5), (0.225, 0.125))]
    assert max(scaled) / min(scaled) - 1 < 1e-12
    for eta, hi in ((0.5, 0.085), (0.25, 0.09)):
        cf = clock_floor_exact(eta=eta)
        assert abs(cf["g0pp_sq"] - bn["g0pp_sq"]) < 1e-6
        assert 0.07 < cf["deficit_exact"] / cf["deficit_silva"] < hi


def test_area_cap_root_series_and_undecided_band():
    """(15): b_max solves L(b - a/b) = ell exactly; A_max = 4 pi ell^2/L^2 + 8 pi a - 4 pi a^2 L^2/ell^2
    + 8 pi a^3 L^4/ell^4 + O(a^4);
    b - a/b is increasing; the undecided band ell/L <= b <= b_max has width -> a L/ell."""
    for ell, L, a in ((10.0, 0.95, 0.3), (40.0, 0.9, 2.0), (5.0, 1.0, 0.05)):
        cap = area_cap(ell, L, a)
        assert abs(cap["residual"]) < 1e-12 * ell
        third = 8 * math.pi * a**3 * L**4 / ell**4
        assert 0.9 < (cap["Amax"] - cap["second_order"]) / third < 1.1
        assert abs((cap["bmax"] - ell / L) / (a * L / ell) - 1) < 2 * a * L**2 / ell**2 + 1e-12
    bs = np.linspace(0.1, 10, 1000)
    assert np.all(np.diff(bs - 0.7 / bs) > 0)


def test_app_c_packet_number_kernel_outgrows_boost():
    """App. C step 4: for a normalised one-graviton packet of fixed width at energy Lambda and null frequency Lambda/2,
    the sampled one-particle number kernel <u, A u> grows as Lambda^2 (A/Lambda^2 -> 0.065) while ||K_0 u|| grows as
    Lambda.  K_0 = iV with Silva's V = (w - q) d_w - q d_q (p. 13): checked symbolically as d/d beta of the finite boost
    q -> e^{-beta} q, 2w - q -> e^{beta}(2w - q), and SIGNED, pointwise, against a finite-difference boost of the
    packet (1e-4; the negative of V fails).  <A>/(||K_0 u|| + 2b||w u||) is a LOWER bound on the displaced-wedge ratio
    <A>/||K_W u|| and doubles with Lambda, contradicting A <= c0 + (pi/s)|K| for any fixed s: Silva's Eq. (17)
    mechanism."""
    w, q, bt = sp.symbols("w q beta", positive=True)
    vw, vq = boost_vector_field(w, q)
    assert sp.simplify(vw - (w - q)) == 0 and sp.simplify(vq + q) == 0
    qb = sp.exp(-bt) * q
    wb = (sp.exp(bt) * (2 * w - q) + qb) / 2
    assert sp.simplify(sp.diff(wb, bt).subs(bt, 0) - vw) == 0 and sp.simplify(sp.diff(qb, bt).subs(bt, 0) - vq) == 0
    assert sp.diff(vw, w) + sp.diff(vq, q) == 0
    res = {lam: app_c_packet(lam) for lam in (20, 40, 80, 160)}
    for r in res.values():
        assert r["boost_mismatch"] < 1e-4 and abs(r["K0_finite_difference"] / r["K0"] - 1) < 1e-4
    a = [res[lam]["A"] / lam**2 for lam in (80, 160)]
    k = [res[lam]["K0"] / lam for lam in (80, 160)]
    assert abs(a[1] / a[0] - 1) < 0.02 and 0.06 < a[1] < 0.07
    assert abs(k[1] / k[0] - 1) < 0.02
    ratios = [res[lam]["ratio_lower_bound"] for lam in (20, 40, 80, 160)]
    for x, y in zip(ratios[1:], ratios[2:]):
        assert 1.9 < y / x < 2.1
