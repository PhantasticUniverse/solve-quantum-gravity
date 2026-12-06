"""Pytest witnesses for Audit 14 (C10), part 1: finite-dimensional saddle models of App. D.1.

arXiv:2611.34924v1, Eqs. (4.2c)-(4.2d) p. 25, (4.28) p. 31, (6.1a)-(6.3) p. 52, (D.2)-(D.12) pp. 68-70.
Expected numbers appear only on the right-hand side of assertions.  Every left-hand side comes from
Isserlis moments, from contour-rotated quadrature of the oscillatory integral, or from exact
determinants and Jacobians.
"""

from __future__ import annotations

import mpmath as mp
import numpy as np
import sympy as sp

from saddle_models import (
    HB,
    Pm,
    Q,
    d10_mean_shift,
    d11_one_loop_coefficient,
    d9_background_prediction_1d,
    d9_trace_terms,
    effective_equation_residual,
    ellipse_senjanovic_density,
    formal_residual_series,
    formal_series,
    gaussian_insertions_via_wick,
    gaussian_W_second_derivatives,
    lorentzian_quad_1d,
    lorentzian_trapezoid_2d,
    model_1d,
    model_2d,
    moyal_star,
    multimode_kinetic_operator,
    operator_contact_identity,
    poisson,
    reduced_mean_series,
    reparametrisation_check,
    rotated_decay_margin_1d,
    rotated_decay_margin_2d,
    rotation_gauge_density,
    schur_elimination_model,
    series_value,
    standard_star,
    weyl_operator,
)

HBARS = [sp.Rational(1, 20), sp.Rational(1, 40), sp.Rational(1, 80), sp.Rational(1, 160)]


def test_field_shift_invariance_gives_schwinger_dyson_and_classical_stationarity():
    """(4.2c)-(4.2d) -> (6.2)-(6.3) in a 1D Lorentzian model: quadrature tests the Schwinger-Dyson identity
    independently (flat (Liouville) measure: <I'> = 0 non-perturbatively; a field-dependent mu forces
    <I'> = i hbar <(log mu)'>), and <e^{if}> = e^{if(x_cl)}(1 + O(hbar)) and <x> - x_cl = O(hbar).  Stationarity
    I'(x_cl) = 0 at x_cl = 0 is an input to the saddle expansion (asserted on the model), not an output."""
    m = model_1d()
    x, act, mu = m["x"], m["action"], m["measure"]
    assert rotated_decay_margin_1d(act, x) < -0.2
    dI = sp.diff(act, x)
    f_def = x / 2 - x**2 / 3
    fs = formal_series(act, mu, [x, x**2], [x], 1)
    f1 = sp.diff(f_def, x).subs(x, 0)
    f2 = sp.diff(f_def, x, 2).subs(x, 0)
    limit = abs(complex(sp.I * f1 * fs[x][1] + (sp.I * f2 / 2 - f1**2 / 2) * fs[x**2][1]))
    assert abs(limit - abs(complex(sp.Rational(5, 12) - sp.I / 8))) < 1e-15
    for hb in (sp.Rational(1, 20), sp.Rational(1, 80)):
        flat_vals, _ = lorentzian_quad_1d(act, sp.Integer(1), [dI], x, hb)
        assert abs(flat_vals[0]) < 1e-20
        vals, raw = lorentzian_quad_1d(act, mu, [dI, sp.diff(mu, x) / mu, x, sp.exp(sp.I * f_def)], x, hb)
        with mp.workdps(30):
            sd_residual = abs(raw[0] - 1j * raw[1] * mp.mpf(hb.p) / hb.q)
        assert sd_residual < 1e-24
        assert abs(vals[0]) / float(hb) > 0.05
        dev = abs(vals[3] - 1.0) / float(hb)
        assert abs(dev - limit) < float(hb)
        assert abs(abs(vals[2]) / float(hb) - abs(complex(fs[x][1]))) < float(hb)
    assert sp.diff(act, x).subs(x, 0) == 0


def test_d10_d11_one_loop_mean_and_observable_three_routes():
    """(D.10)/(D.11) coded literally equal the exact Wick-series hbar^1 coefficients (1D and coupled 2D
    models), and contour quadrature agrees with the Wick series at the next order in hbar."""
    m = model_1d()
    x = m["x"]
    fs = formal_series(m["action"], m["measure"], [x], [x], 3)[x]
    assert d10_mean_shift(m["action"], m["measure"], [x]) == [fs[1]]
    assert fs[1] == -sp.I / 6
    assert fs[2] == -sp.Rational(107, 360)
    residuals = []
    for hb in HBARS:
        vals, _ = lorentzian_quad_1d(m["action"], m["measure"], [x], x, hb)
        residuals.append(abs(vals[0] - series_value(fs, hb)))
    for a, b in zip(residuals, residuals[1:]):
        assert 12.0 < a / b < 20.0
    m2 = model_2d()
    xs, obs = m2["xs"], m2["observable"]
    assert rotated_decay_margin_2d(m2["action"], xs) < -0.2
    fs2 = formal_series(m2["action"], m2["measure"], [xs[0], xs[1], obs], xs, 2)
    shift = d10_mean_shift(m2["action"], m2["measure"], xs)
    assert shift == [fs2[xs[0]][1], fs2[xs[1]][1]]
    assert shift == [2 * sp.I / 147, -29 * sp.I / 147]
    assert d11_one_loop_coefficient(m2["action"], m2["measure"], obs, xs) == fs2[obs][1] == -11 * sp.I / 147
    res2 = []
    for hb in (1 / 20, 1 / 40, 1 / 80):
        vals = lorentzian_trapezoid_2d(m2["action"], m2["measure"], [obs], xs, hb)
        res2.append(abs(vals[0] - series_value(fs2[obs], hb)))
    for a, b in zip(res2, res2[1:]):
        assert 6.0 < a / b < 10.0


def test_d12_effective_action_stationarity_has_O_hbar2_remainder():
    """(D.12)/(6.13) analogue: d_K I + (i hbar/2) Tr(K^{-1} d_K K) - i hbar d_K log mu at the exact mean is
    O(hbar^2) with exact two-loop coefficient -149/540; dropping the trace (the <E^(2)>_G analogue) or the
    measure term leaves an O(hbar) remainder with coefficients -i/2 and i/3."""
    m = model_1d()
    x = m["x"]
    fs = formal_series(m["action"], m["measure"], [x], [x], 3)[x]
    full = formal_residual_series(m["action"], m["measure"], [x], [fs], 3)[0]
    assert full[0] == 0 and full[1] == 0
    assert full[2] == -sp.Rational(149, 540)
    no_trace = formal_residual_series(m["action"], m["measure"], [x], [fs], 3, keep_trace=False)[0]
    no_meas = formal_residual_series(m["action"], m["measure"], [x], [fs], 3, keep_measure=False)[0]
    assert no_trace[1] == -sp.I / 2
    assert no_meas[1] == sp.I / 3
    devs = []
    for hb in HBARS:
        vals, raw = lorentzian_quad_1d(m["action"], m["measure"], [x], x, hb)
        xbar = sp.Float(raw[0].real, 30) + sp.I * sp.Float(raw[0].imag, 30)
        hbf = sp.Float(hb, 30)
        r_full = complex(sp.N(effective_equation_residual(m["action"], m["measure"], [x], [xbar], hbf)[0], 25))
        r_nt = complex(
            sp.N(effective_equation_residual(m["action"], m["measure"], [x], [xbar], hbf, keep_trace=False)[0], 25)
        )
        r_nm = complex(
            sp.N(effective_equation_residual(m["action"], m["measure"], [x], [xbar], hbf, keep_measure=False)[0], 25)
        )
        devs.append(abs(r_full - series_value(full, hb)))
        assert abs(r_full / float(hb) ** 2 - complex(full[2])) < 0.2 * float(hb)
        assert abs(r_nt / float(hb) - complex(no_trace[1])) < 2.0 * float(hb)
        assert abs(r_nm / float(hb) - complex(no_meas[1])) < 2.0 * float(hb)
    for a, b in zip(devs, devs[1:]):
        assert 12.0 < a / b < 20.0


def test_d9_contact_term_multimode_exact_and_omission_discrepancy():
    """(D.9) on a 3-mode Gaussian with source-dependent K(j) (j-quadratic at fixed fields): exact
    d_a d_b W from log det K(j) equals the Wick decomposition <O_ab> + (i/hbar)<O_a O_b>_c, which equals the
    two (D.9) traces; omitting the contact trace leaves an exact nonzero discrepancy; for K affine in the sources the
    contact trace vanishes.  A nonzero contact contribution needs the contracted trace Tr(K^{-1} d'dK) != 0, not just
    d'dK != 0: K(j) = diag(1 + j^2, 1 - j^2) has K'' != 0, Tr(K^{-1} K'') = 0 at j = 0, and W'' equal to the bubble."""
    hb = sp.Symbol("hbar", positive=True)
    K, js = multimode_kinetic_operator()
    W2 = gaussian_W_second_derivatives(K, js, hb)
    contact_w, bubble_w = gaussian_insertions_via_wick(K, js, hb)
    contact_t, bubble_t = d9_trace_terms(K, js, hb)
    for key in W2:
        assert sp.simplify(W2[key] - contact_w[key] - bubble_w[key]) == 0
        assert sp.simplify(contact_w[key] - contact_t[key]) == 0
        assert sp.simplify(bubble_w[key] - bubble_t[key]) == 0
        assert sp.simplify(W2[key] - bubble_t[key] - contact_t[key]) == 0
    assert sp.simplify(contact_t[(0, 0)] - 26 * sp.I * hb / 17) == 0
    assert sp.simplify(contact_t[(0, 1)] - 2 * sp.I * hb / 17) == 0
    assert sp.simplify(contact_t[(1, 1)] - 48 * sp.I * hb / 17) == 0
    assert sp.simplify(W2[(0, 0)] - bubble_t[(0, 0)]) != 0
    zero = {j: 0 for j in js}
    K_lin = K.subs(zero) + sum((sp.diff(K, j).subs(zero) * j for j in js), sp.zeros(3, 3))
    W2_lin = gaussian_W_second_derivatives(K_lin, js, hb)
    contact_lin, bubble_lin = d9_trace_terms(K_lin, js, hb)
    for key in W2_lin:
        assert contact_lin[key] == 0
        assert sp.simplify(W2_lin[key] - bubble_lin[key]) == 0
    j = sp.Symbol("j")
    K_tl = sp.diag(1 + j**2, 1 - j**2)
    assert sp.diff(K_tl, j, 2).subs(j, 0) != sp.zeros(2, 2)
    contact_tl, bubble_tl = d9_trace_terms(K_tl, (j,), hb)
    assert contact_tl[(0, 0)] == 0
    assert sp.simplify(gaussian_W_second_derivatives(K_tl, (j,), hb)[(0, 0)] - bubble_tl[(0, 0)]) == 0


def test_d9_contact_term_for_field_dependent_kinetic_operator_vs_quadrature():
    """(D.9) for K_j = I''(phi_j) in the interacting 1D model with source j x: (D.9) gives the total
    W''(0) = -1 + 2i hbar/45 + O(hbar^2), split as contact trace (i hbar/2) Tr(K^{-1} d'dK) = +i hbar/2, bubble
    -i hbar/2 and measure term +2i hbar/45.  The Wick series and quadrature (residual O(hbar^2)) independently recover
    the total only, not the split; omitting the contact trace leaves an O(hbar) error of modulus hbar/2."""
    m = model_1d()
    x = m["x"]
    pred = d9_background_prediction_1d(m)
    pred_nc = d9_background_prediction_1d(m, keep_contact=False)
    assert pred["classical"] == -1
    assert pred["one_loop"] == 2 * sp.I / 45
    assert pred["contact"] == sp.I / 2
    assert pred["bubble"] == -sp.I / 2
    assert pred["measure"] == 2 * sp.I / 45
    assert pred_nc["one_loop"] == pred["one_loop"] - pred["contact"]
    fs = formal_series(m["action"], m["measure"], [x, x**2], [x], 3)
    hbs = sp.Symbol("hb")
    mean = sum(c * hbs**k for k, c in enumerate(fs[x]))
    sq = sum(c * hbs**k for k, c in enumerate(fs[x**2]))
    wpp = sp.expand(sp.I / hbs * (sq - mean**2))
    assert wpp.coeff(hbs, 0) == pred["classical"]
    assert wpp.coeff(hbs, 1) == pred["one_loop"]
    for hb in HBARS:
        vals, _ = lorentzian_quad_1d(m["action"], m["measure"], [x, x**2], x, hb)
        w_exact = 1j / float(hb) * (vals[1] - vals[0] ** 2)
        one_loop = complex(pred["classical"]) + complex(pred["one_loop"]) * float(hb)
        no_contact = complex(pred_nc["classical"]) + complex(pred_nc["one_loop"]) * float(hb)
        assert abs(w_exact - one_loop) / float(hb) ** 2 < 2.0
        assert abs(abs(w_exact - no_contact) / float(hb) - 0.5) < 2.0 * float(hb)


def test_eq_428_second_source_derivative_requires_contact_insertion():
    """(4.28) on a 10-level truncated oscillator with H[j] = H0 - j O1 - j^2 O2/2: finite differences of
    U0^dag U_j agree with (i/hbar) int O_{2,I} - (2/hbar^2) int_{t>s} O_{1,I} O_{1,I} to < 1e-20; without the
    O_2 term the mismatch equals the contact term norm (> 1)."""
    err, err_nc, contact_norm, lhs_norm = operator_contact_identity()
    assert err < 1e-20
    assert contact_norm > 1.0
    assert abs(err_nc - contact_norm) / contact_norm < 1e-12
    assert lhs_norm > contact_norm


def test_measure_jacobian_cancellation_d7_d8_and_reparametrisation():
    """(D.8): eliminating eta gives the Schur-complement Hessian and the factor (det K_eta_eta)^{-1/2}; the
    full (phi, eta) Wick series of <phi> equals the reduced one with density a(phi)^{-1/2} through hbar^2; omitting
    that factor leaves density 1, which changes the log density by the field-dependent amount (1/2) log a(phi), and
    (naive - full) = 9i/32 at hbar^1.  Chart change phi = F(psi): at the stationary point mu (det K)^{-1/2} is
    invariant (stationarity guarantees the Jacobian cancellation for any smooth invertible chart); off shell this
    nonlinear chart breaks it.  <O> agrees between charts through hbar^2 only when the Jacobian is kept in mu."""
    s = schur_elimination_model()
    phi, eta = s["phi"], s["eta"]
    Hfull = sp.hessian(s["action"], (phi, eta)).subs({phi: 0, eta: 0})
    schur = Hfull[0, 0] - Hfull[0, 1] * Hfull[1, 1] ** -1 * Hfull[1, 0]
    assert sp.simplify(sp.diff(s["V_eff"], phi, 2).subs(phi, 0) - schur) == 0
    assert sp.simplify(Hfull.det() - Hfull[1, 1] * schur) == 0
    assert sp.simplify(Hfull[1, 1] - s["a"].subs(phi, 0)) == 0
    full = formal_series(s["action"], sp.Integer(1), [phi], (phi, eta), 2)[phi]
    red = reduced_mean_series(s["V_eff"], s["a"] ** sp.Rational(-1, 2), phi, 0, 2)
    red_naive = reduced_mean_series(s["V_eff"], sp.Integer(1), phi, 0, 2)
    assert full == red
    assert sp.diff(sp.log(s["a"]), phi).subs(phi, 0) != 0
    assert sp.simplify(red_naive[1] - full[1] - 9 * sp.I / 32) == 0
    assert sp.simplify(red_naive[2] - full[2]) != 0
    rp = reparametrisation_check()
    assert rp["jacobian_at_star"] != 1
    assert rp["on_shell_ratio_sq"] == 1
    assert rp["off_shell_ratio_sq"] != 1
    assert rp["series_phi"] == rp["series_psi"]
    assert rp["series_psi"][0] == rp["series_psi_naive"][0]
    assert sp.simplify(rp["series_psi"][1] - rp["series_psi_naive"][1]) != 0


def test_constrained_measure_senjanovic_faddeev_popov_and_countermodels():
    """(D.7) finite-dimensional checks: on T*(ellipse) the second-class measure delta(chi)sqrt|det{chi,chi}|
    equals Liouville dtheta dP exactly; dropping sqrt|det| leaves 2/(3 sin^2 theta + 1), which shifts <theta>
    at O(hbar) by -6i/5 at theta0 = pi/4; for L = x p_y - y p_x, {G, L} = d_theta G for three gauges, so the
    FP factor gives Liouville on each regular local gauge branch (y = 0 meets each orbit of radius r > 0 twice)
    while dropping it gives gauge-dependent one-loop means."""
    e = ellipse_senjanovic_density()
    th = e["theta"]
    assert e["with_factor"] == 1
    assert e["pullback_dtheta_dP"] == 1
    assert sp.simplify(e["without_factor"] - 2 / (3 * sp.sin(th) ** 2 + 1)) == 0
    assert sp.simplify(sp.diff(e["without_factor"], th)) != 0
    th0 = sp.pi / 4
    act = (th - th0) ** 2 / 2 + (th - th0) ** 3 / 6
    good = reduced_mean_series(act, e["with_factor"] + 0 * th, th, th0, 1)
    bad = reduced_mean_series(act, e["without_factor"], th, th0, 1)
    assert sp.simplify(bad[1] - good[1] + 6 * sp.I / 5) == 0
    gauges = [lambda x, y: y, lambda x, y: y - x**2 / 3, lambda x, y: y - x / 2 + x * y / 5]
    for G in gauges:
        g = rotation_gauge_density(G)
        assert g["liouville_jacobian"] == 1
        assert g["bracket_minus_dtheta"] == 0
    r = sp.Symbol("r", positive=True)
    s_star = (-1 + sp.sqrt(1 + 4 * r**2 / 9)) / (2 * r / 3)
    c_star = sp.sqrt(1 - s_star**2)
    assert sp.simplify(r * s_star - r**2 * c_star**2 / 3) == 0
    dens_flat_slice = 1 / r
    dens_curved_slice = 1 / (r * c_star + 2 * r**2 * c_star * s_star / 3)
    act_r = (r - 1) ** 2 / 2 + (r - 1) ** 3 / 6
    m_fp = reduced_mean_series(act_r, sp.Integer(1), r, 1, 1)
    m_a = reduced_mean_series(act_r, dens_flat_slice, r, 1, 1)
    assert sp.simplify(m_a[1] - m_fp[1] + sp.I) == 0
    dlog_a = sp.diff(sp.log(dens_flat_slice), r).subs(r, 1)
    dlog_b = sp.N(sp.diff(sp.log(dens_curved_slice), r).subs(r, 1), 30)
    assert abs(float(dlog_b - dlog_a)) > 0.1


def test_moyal_bracket_eq_6_1a_has_no_O_hbar_term_and_standard_ordering_does():
    """(6.1a) for Weyl quantisation of a non-separable polynomial H_c: (i/hbar)[Q(H), Q(O)] = Q({O,H}) + O(hbar^2)
    with an explicit nonzero hbar^2 term -p/8 and no hbar^1 term (exact Moyal product, checked against
    truncated Fock matrices); the standard-ordered symbol calculus has a nonzero O(hbar) term."""
    H = Pm**2 / 2 + Q**2 / 2 + Q**3 / 3 + Q**2 * Pm**2 / 8
    O = Q * Pm**2 + Q**3
    assert moyal_star(Q, Pm) == Q * Pm + sp.I * HB / 2
    mb = sp.expand(sp.I / HB * (moyal_star(H, O) - moyal_star(O, H)))
    diff = sp.expand(mb - poisson(O, H))
    assert diff.coeff(HB, 0) == 0
    assert diff.coeff(HB, 1) == 0
    assert sp.expand(diff.coeff(HB, 2) + Pm / 8) == 0
    sb = sp.expand(sp.I / HB * (standard_star(H, O) - standard_star(O, H)))
    sdiff = sp.expand(sb - poisson(O, H))
    assert sp.expand(sdiff.coeff(HB, 1) - sp.I * Q * (Pm**2 - 3 * Q**2 + 8 * Q - 8) / 4) == 0
    hb = 0.37
    n = 60
    a = np.diag(np.sqrt(np.arange(1, n)), 1)
    qop = np.sqrt(hb / 2) * (a + a.T)
    pop = 1j * np.sqrt(hb / 2) * (a.T - a)
    QH = weyl_operator(H, qop, pop)
    QO = weyl_operator(O, qop, pop)
    lhs = 1j / hb * (QH @ QO - QO @ QH)
    rhs = weyl_operator(mb.subs(HB, hb), qop, pop)
    rhs_pb = weyl_operator(poisson(O, H), qop, pop)
    block = 30
    assert np.abs(lhs - rhs)[:block, :block].max() < 1e-10
    assert np.abs(lhs - rhs_pb)[:block, :block].max() > 1e-2
    assert np.abs(weyl_operator(Q * Pm, qop, pop) - (qop @ pop + pop @ qop) / 2).max() < 1e-14
