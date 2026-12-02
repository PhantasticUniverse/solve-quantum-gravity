"""Half-density calculus, midpoint Weyl actions, and signed cell spectra."""

import numpy as np
import sympy as sp

from ordering import cubic_cell, horospherical_lb, horospherical_weyl, weyl_polynomial


def test_hyperbolic_half_density_similarity_and_curvature():
    x, y, hbar = sp.symbols("x y h", real=True)
    state = sp.Function("u")(x, y)
    weyl = horospherical_weyl(state, x, y, hbar)
    lb = horospherical_lb(state, x, y, hbar)
    assert sp.simplify(lb - weyl - hbar**2 * state / 4) == 0
    def px(f):
        return -sp.I*hbar*(sp.diff(f, x) + f/2)

    def transverse(f):
        return -sp.I*hbar*sp.exp(-x)*sp.diff(f, y)

    assert sp.expand(x*px(state) - px(x*state) - sp.I*hbar*state) == 0
    assert sp.simplify(px(transverse(state)) - transverse(px(state))
                       - sp.I*hbar*transverse(state)) == 0
    scalar = sp.exp(-x/2)*state
    squares = px(px(scalar)) + transverse(transverse(scalar))
    assert sp.simplify(lb - sp.exp(x/2)*squares - hbar**2*state/4) == 0
    warp = sp.exp(x)
    assert -sp.diff(warp, x, 2) / warp == -1
    # Applying the quadratic Weyl symbol in each canonical direction.
    p = sp.Symbol("p")
    midpoint = weyl_polynomial(p**2, state, x, p, hbar)
    midpoint += weyl_polynomial(p**2 / warp**2, state, y, p, hbar)
    assert sp.simplify(midpoint - weyl) == 0


def test_hyperbolic_kinetic_energies_against_gaussian_dirichlet_integral():
    x, y = sp.symbols("x y", real=True)
    nodes, weights = np.polynomial.hermite.hermgauss(28)
    sx, sy, kx, ky, hbar = np.random.default_rng(2302).uniform(.4, 1.1, 5)
    wave = sp.exp(-x**2/(4*sx**2) - y**2/(4*sy**2) + sp.I*(kx*x + ky*y))
    # |wave|² equals a product Gaussian after normalization.
    xs, ys = np.meshgrid(np.sqrt(2)*sx*nodes, np.sqrt(2)*sy*nodes, indexing="ij")
    values = []
    for operator in (horospherical_weyl, horospherical_lb):
        local = sp.lambdify((x, y), sp.simplify(operator(wave, x, y, hbar)/wave), "numpy")
        values.append(np.sum(np.outer(weights, weights)*local(xs, ys)) / np.pi)
    kinetic = hbar**2 * (1/(4*sx**2) + kx**2 + np.exp(2*sx**2)*(1/(4*sy**2) + ky**2))
    np.testing.assert_allclose(values, [kinetic, kinetic + hbar**2/4], rtol=2e-13, atol=2e-13)


def test_shifted_cubic_midpoint_operator_and_commutator_on_arbitrary_jet():
    q, p, hbar, scale, weight = sp.symbols("q p h d t", real=True)
    g = sp.Function("g")(q)
    wave = sp.Function("u")(q)
    momentum = p + g

    def shifted(f):
        return -sp.I*hbar*sp.diff(f, q) + g*f

    def old_chart_x(f):
        return weyl_polynomial(scale*q + weight*momentum**3, f, q, p, hbar)

    assert sp.expand(weyl_polynomial(momentum**2, wave, q, p, hbar) - shifted(shifted(wave))) == 0
    difference = old_chart_x(wave) - scale*q*wave - weight*shifted(shifted(shifted(wave)))
    assert sp.expand(difference - weight*hbar**2*sp.diff(g, q, 2)*wave/4) == 0
    actual = (old_chart_x(shifted(wave)) - shifted(old_chart_x(wave))) / sp.I
    prediction = hbar*scale + weight*hbar**3*sp.diff(g, q, 3)/4
    assert sp.expand(actual - prediction*wave) == 0


def test_cubic_cell_signed_sum_scaling_and_ground_floor():
    hbar = sp.Rational(3, 4)
    g_third = sp.Rational(-5, 7)
    for n in (2, 8, 32):
        scales = [n + sp.Rational(k, n) for k in range(n//2)]
        for factor in (0, 1, 2):
            # factor 1 cancels every bracket; factor 2 reverses orientation.
            weights = [-4*d*factor/(g_third*hbar**2) for d in scales]
            outputs = [cubic_cell(d, t, g_third, hbar) for d, t in zip(scales, weights)]
            assert sum(c for c, _ in outputs) == (1-factor)*sum(scales)*hbar
            assert sum(e for _, e in outputs) == abs(1-factor)*sum(scales)*hbar/4
        # Alternating bounded couplings can cancel in the signed sum. Eq. (15)
        # uses absolute remainders, which accumulate linearly here.
        absolute = sum(abs(cubic_cell(d, (-1)**k, g_third, hbar)[0] - hbar*d)
                       for k, d in enumerate(scales))
        assert absolute == n*abs(g_third)*hbar**3/8


def test_nonlinear_squared_shear_ground_state_in_momentum_space():
    p = sp.Symbol("p", real=True)
    d, t, hbar = sp.Rational(3, 2), sp.Rational(-2, 3), sp.Rational(1, 2)
    for g_third in (6, 60):
        commutator, floor = cubic_cell(d, t, g_third, hbar)
        effective = d + t*g_third*hbar**2/4
        # Strip the g(q) momentum translation and solve in the Fourier chart.
        wave = sp.exp(sp.I*t*p**4/(4*hbar*effective) - p**2/(2*hbar*abs(effective)))
        x_wave = sp.I*hbar*effective*sp.diff(wave, p) + t*p**3*wave
        h_wave = (sp.I*hbar*effective*sp.diff(x_wave, p) + t*p**3*x_wave + p**2*wave)/4
        assert sp.simplify(h_wave/wave - floor) == 0
        assert sp.simplify(x_wave/wave + sp.I*sp.sign(commutator)*p) == 0
