"""Audit 20: corner chart (A.48a)–(A.48b), v2 p. 69 (C01), and its cutoff extension in App. C.3, p. 78 (C02)."""

import numpy as np
import sympy as sp

import corner_chart as cc

xi, eta, b = cc.xi, cc.eta, cc.b


def _sphere(nt=24, nphi=48):
    x, w = np.polynomial.legendre.leggauss(nt)
    phi = np.arange(nphi) * 2 * np.pi / nphi
    X, P = np.meshgrid(x, phi, indexing="ij")
    W = np.outer(w, np.full(nphi, 2 * np.pi / nphi))
    return X.ravel(), P.ravel(), W.ravel()


def test_corner_coordinates_a48_and_cotangent_lift():
    # (A.48a): every mean-zero h gives a positive density of total area A, and h is recovered from it.
    x, phi, wts = _sphere()
    area = 7.3
    rng = np.random.default_rng(20)
    for _ in range(5):
        coeff = rng.normal(size=4) * 2.0
        h = coeff[0] * x + coeff[1] * np.sqrt(1 - x * x) * np.cos(phi) + coeff[2] * (3 * x * x - 1) + coeff[3] * x**3
        h -= np.sum(wts * h) / np.sum(wts)
        dens = cc.area_density(h, wts, area)
        assert np.all(dens > 0) and abs(np.sum(wts * dens) - area) < 1e-12 * area
        assert np.allclose(cc.area_density(h + 3.7, wts, area), dens, rtol=1e-12)     # constant part is pure gauge
        assert np.allclose(cc.log_density_modes(dens, wts), h, atol=1e-11)
        # Linear modes of the density are bounded at fixed A, |∫ g dA| ≤ A ||g||_∞ (why logs are used).
        g = np.cos(3 * phi) * x
        assert abs(np.sum(wts * g * dens)) <= area * np.max(np.abs(g)) + 1e-12

    # (A.48b): ξ ∈ ℝ ↦ η ∈ (-b, b) is an increasing bijection.
    e = cc.eta_of_xi()
    assert sp.simplify(e**2 - b**2 + b**2 / (1 + xi**2 / b**2)) == 0              # η² < b²
    de = sp.simplify(sp.diff(e, xi))
    assert sp.simplify(de - (1 + xi**2 / b**2) ** sp.Rational(-3, 2)) == 0
    assert sp.limit(e, xi, sp.oo) == b and sp.limit(e, xi, -sp.oo) == -b
    assert sp.simplify(cc.xi_of_eta(e) - xi) == 0
    # Cotangent lift: p_ξ = (dη/dξ) p_η preserves the one form, p_ξ dξ = p_η dη, and dp∧dq.
    p_eta = sp.Symbol("p_eta", real=True)
    p_xi = de * p_eta
    J = sp.Matrix([[sp.diff(xi, xi), 0], [sp.diff(p_xi, xi), sp.diff(p_xi, p_eta)]])   # (ξ, p_ξ) wrt (ξ, p_η)
    J_eta = sp.Matrix([[de, 0], [0, 1]])                                                # (η, p_η) wrt (ξ, p_η)
    assert sp.simplify(J.det() - J_eta.det()) == 0
    assert sp.simplify(p_xi * 1 - p_eta * de) == 0
    assert sp.simplify(p_eta / de * 1 - p_eta * de) != 0                                # the inverse factor is not a lift


def test_c3_cutoff_extension_requires_polynomial_inverse_growth():
    # dξ/dη = (1 + ξ²/b²)^{3/2}; d²ξ/dη² is a polynomial in ξ (degree 5), so η-derivatives grow polynomially.
    one = cc.derivative_in_eta(xi, 1)
    two = cc.derivative_in_eta(xi, 2)
    assert sp.simplify(one - (1 + xi**2 / b**2) ** sp.Rational(3, 2)) == 0
    assert sp.simplify(two - 3 * xi * (1 + xi**2 / b**2) ** 2 / b**2) == 0
    # Schwartz f(ξ) then extends by zero across |η| = b with vanishing η-derivatives.
    for f in (sp.exp(-xi**2), 1 / sp.cosh(xi)):
        for order in (1, 2, 3):
            d = sp.lambdify(xi, cc.derivative_in_eta(f, order).subs(b, 1), "mpmath")
            vals = [abs(d(x)) for x in (40, 80, 160)]           # mpmath: no underflow
            assert vals[2] < vals[1] < vals[0] and vals[2] < 1e-40       # sech, order 3: ~ξ⁹e^{-ξ}
    # With an exponential compactification η = b tanh(ξ/b) the same Schwartz f = sech ξ fails at b = 1:
    # dF/dη = -sinh ξ diverges, so extension by zero is not even C¹.
    d1 = cc.derivative_in_eta(1 / sp.cosh(xi), 1, eta_map=lambda: cc.tanh_eta_of_xi(xi, 1))
    assert sp.simplify(d1 + sp.sinh(xi)) == 0
    assert sp.limit(d1, xi, sp.oo) == -sp.oo
