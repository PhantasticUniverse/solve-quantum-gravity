"""Finite-dimensional saddle-point models for Sec. 6 and App. D.1 of arXiv:2611.34924v1.

Conventions follow App. D.1 of the paper (pp. 68-70):

* Z = int dphi mu(phi) exp(i I(phi)/hbar), W = -i hbar log Z (Eq. D.3);
* one loop, W = I + (i hbar/2) Tr log K - i hbar log mu + O(hbar^2) (Eq. D.2), with K the Hessian of I;
* the interacting covariance is <Delta phi^I Delta phi^J> = i hbar (K^{-1})^{IJ} + O(hbar^2) (as used in Eq. D.11).

Three independent routes are available:

1. ``formal_series``: the exact asymptotic expansion in hbar, built from Isserlis/Wick moments of
   the complex Gaussian exp(i y.K.y/2) with exact SymPy rationals (no trace formula is used);
2. ``lorentzian_quad_1d`` / ``lorentzian_trapezoid_2d``: non-perturbative evaluation of the
   oscillatory integral on the contour x = exp(i pi/8) y (Cauchy rotation inside the sector where
   the quartic term decays), using mpmath tanh-sinh quadrature or a spectrally accurate trapezoid;
3. the closed formulas printed in the paper, (D.9)-(D.12), coded literally.

All three are applied only to the hbar^1 coefficients of (D.10)/(D.11) (1D and 2D models) and to the
one-loop total of W''(0) in (D.9) for K_j = I''(phi_j).  Other witnesses use the subset of routes stated in
their docstrings.  In the field-shift witness, stationarity of the action at x = 0 is an input to the saddle
expansion; quadrature tests the Schwinger-Dyson identity independently.

The paper's dynamical setting is a Schwinger-Keldysh contour; here the contour is a single
finite-dimensional oscillatory integral, so expectation values are complex (in-out type).  The
real-time Schwinger-Keldysh setting with real expectation values is in ``sk_oscillator.py``.
"""

from __future__ import annotations

import math

import mpmath as mp
import numpy as np
import sympy as sp

# ---------------------------------------------------------------------------------------------
# Truncated power series in t = sqrt(hbar) whose coefficients are polynomials in y
# ---------------------------------------------------------------------------------------------


def _ps_mul(a, b, order):
    out = [sp.Integer(0)] * (order + 1)
    for i, ai in enumerate(a):
        if ai == 0:
            continue
        for j in range(order + 1 - i):
            if b[j] != 0:
                out[i + j] += ai * b[j]
    return [sp.expand(c) for c in out]


def _ps_exp(a, order):
    """exp(a) for a truncated series a with vanishing constant term."""
    if a[0] != 0:
        raise ValueError("series exponential needs a vanishing constant term")
    result = [sp.Integer(1)] + [sp.Integer(0)] * order
    term = [sp.Integer(1)] + [sp.Integer(0)] * order
    for m in range(1, order + 1):
        term = [c / m for c in _ps_mul(term, a, order)]
        result = [sp.expand(r + c) for r, c in zip(result, term)]
    return result


def _ps_from_expr(expr, t, order):
    coeffs = [sp.Integer(0)] * (order + 1)
    expr = sp.expand(expr)
    if expr == 0:
        return coeffs
    for (k,), c in sp.Poly(expr, t).terms():
        if k <= order:
            coeffs[k] += c
    return coeffs


def _gaussian_expectation_factory(C, ys):
    """Return E[p(y)] for the (complex) Gaussian with covariance C, via exp(J.C.J/2) moments."""
    n = len(ys)
    Js = sp.symbols(f"J0:{n}")
    S = sp.expand(sum(C[i, j] * Js[i] * Js[j] for i in range(n) for j in range(n)) / 2)
    powers = {0: sp.Poly(sp.Integer(1), *Js)}
    cache = {}

    def moment(alpha):
        if alpha in cache:
            return cache[alpha]
        deg = sum(alpha)
        if deg % 2:
            cache[alpha] = sp.Integer(0)
            return cache[alpha]
        m = deg // 2
        if m not in powers:
            top = max(powers)
            poly = powers[top]
            for k in range(top + 1, m + 1):
                poly = poly * sp.Poly(S, *Js)
                powers[k] = poly
        coeff = powers[m].coeff_monomial(alpha) / math.factorial(m)
        val = coeff
        for a in alpha:
            val *= math.factorial(a)
        cache[alpha] = sp.expand(val)
        return cache[alpha]

    def expect(expr):
        expr = sp.expand(expr)
        if expr == 0:
            return sp.Integer(0)
        total = sp.Integer(0)
        for alpha, c in sp.Poly(expr, *ys).terms():
            total += c * moment(tuple(alpha))
        return sp.expand(total)

    return expect


def hessian_at_origin(action, xs):
    origin = {x: 0 for x in xs}
    return sp.hessian(action, xs).subs(origin)


def formal_series(action, measure, observables, xs, order):
    """Exact asymptotic coefficients <O> = sum_k c_k hbar^k, k = 0..order.

    ``action`` is a polynomial with I(0) = 0, grad I(0) = 0 and invertible Hessian K at 0; the
    Gaussian part exp(i x.K.x/(2 hbar)) fixes <x x> = i hbar K^{-1}.  ``measure`` is a polynomial
    with mu(0) != 0.  Only Isserlis moments enter, so this route is independent of (D.10)-(D.12).
    """
    xs = list(xs)
    n = len(xs)
    origin = {x: 0 for x in xs}
    for x in xs:
        if sp.simplify(sp.diff(action, x).subs(origin)) != 0:
            raise ValueError("origin is not a stationary point of the action")
    if sp.simplify(action.subs(origin)) != 0:
        raise ValueError("normalise the action so that I(0) = 0")
    ys = sp.symbols(f"y0:{n}")
    t = sp.Symbol("t_sqrt_hbar")
    N = 2 * order
    sub = {x: t * y for x, y in zip(xs, ys)}
    K = hessian_at_origin(action, xs)
    yv = sp.Matrix(ys)
    quad = sp.expand(t**2 * (yv.T * K * yv)[0, 0] / 2)
    rest = sp.expand(sp.I * (sp.expand(action.subs(sub, simultaneous=True)) - quad) / t**2)
    weight = _ps_exp(_ps_from_expr(rest, t, N), N)
    mu0 = measure.subs(origin)
    if mu0 == 0:
        raise ValueError("measure must not vanish at the stationary point")
    mu_s = _ps_from_expr(sp.expand(measure.subs(sub, simultaneous=True) / mu0), t, N)
    P = _ps_mul(weight, mu_s, N)
    expect = _gaussian_expectation_factory(sp.I * K.inv(), ys)
    D = [expect(c) for c in P]
    if sp.simplify(D[0] - 1) != 0:
        raise ValueError("normalisation failure")
    results = {}
    for O in observables:
        O_s = _ps_from_expr(sp.expand(O.subs(sub, simultaneous=True)), t, N)
        num = [expect(c) for c in _ps_mul(O_s, P, N)]
        ratio = []
        for k in range(N + 1):
            val = num[k] - sum(D[i] * ratio[k - i] for i in range(1, k + 1))
            ratio.append(sp.expand(val))
        for k in range(1, N + 1, 2):
            if sp.simplify(ratio[k]) != 0:
                raise ValueError("odd power of sqrt(hbar) survived")
        results[O] = [sp.nsimplify(sp.expand(ratio[2 * m])) for m in range(order + 1)]
    return results


def series_value(coeffs, hbar):
    return sum(complex(sp.N(c, 30)) * float(hbar) ** k for k, c in enumerate(coeffs))


# ---------------------------------------------------------------------------------------------
# (D.10)-(D.12) coded literally
# ---------------------------------------------------------------------------------------------


def d10_mean_shift(action, measure, xs):
    """Eq. (D.10): <Delta phi^I> / hbar = i (K^{-1})^{IJ} [d_J log mu - (1/2)(K^{-1})^{KL} I_{JKL}]."""
    xs = list(xs)
    origin = {x: 0 for x in xs}
    Kinv = hessian_at_origin(action, xs).inv()
    n = len(xs)
    vec = []
    for J in range(n):
        dlogmu = sp.diff(sp.log(measure), xs[J]).subs(origin)
        cubic = sum(
            Kinv[K, L] * sp.diff(action, xs[J], xs[K], xs[L]).subs(origin) for K in range(n) for L in range(n)
        )
        vec.append(dlogmu - cubic / 2)
    return [sp.nsimplify(sp.expand(sp.I * sum(Kinv[I, J] * vec[J] for J in range(n)))) for I in range(n)]


def d11_one_loop_coefficient(action, measure, observable, xs):
    """Eq. (D.11): coefficient of hbar in <Q(O)> = O + O_I <Delta phi^I> + (i hbar/2) O_IJ (K^{-1})^{IJ}."""
    xs = list(xs)
    origin = {x: 0 for x in xs}
    Kinv = hessian_at_origin(action, xs).inv()
    shift = d10_mean_shift(action, measure, xs)
    n = len(xs)
    first = sum(sp.diff(observable, xs[I]).subs(origin) * shift[I] for I in range(n))
    second = sum(sp.diff(observable, xs[I], xs[J]).subs(origin) * Kinv[I, J] for I in range(n) for J in range(n))
    return sp.nsimplify(sp.expand(first + sp.I * second / 2))


def effective_equation_residual(action, measure, xs, xbar, hbar, keep_trace=True, keep_measure=True):
    """(D.12) one-loop effective field equation at phibar:
    R_K = d_K I + (i hbar/2) Tr(K^{-1} d_K K) - i hbar d_K log mu, with K(phibar) = Hess I(phibar).
    ``xbar`` and ``hbar`` may be SymPy expressions (formal route) or numbers (quadrature route)."""
    xs = list(xs)
    n = len(xs)
    point = {x: v for x, v in zip(xs, xbar)}
    H = sp.hessian(action, xs)
    Hinv = H.inv()
    out = []
    for k in range(n):
        val = sp.diff(action, xs[k])
        if keep_trace:
            val += sp.I * hbar / 2 * sum(Hinv[a, b] * sp.diff(H[b, a], xs[k]) for a in range(n) for b in range(n))
        if keep_measure:
            val -= sp.I * hbar * sp.diff(sp.log(measure), xs[k])
        out.append(val.subs(point))
    return out


def formal_residual_series(action, measure, xs, mean_coeffs, order, keep_trace=True, keep_measure=True):
    """Expand R_K(phibar(hbar)) in hbar using the formal series phibar = sum_k c_k hbar^k."""
    hb = sp.Symbol("hb")
    xbar = [sum(c * hb**k for k, c in enumerate(coeffs)) for coeffs in mean_coeffs]
    res = effective_equation_residual(action, measure, xs, xbar, hb, keep_trace, keep_measure)
    out = []
    for r in res:
        ser = sp.series(r, hb, 0, order + 1).removeO()
        out.append([sp.nsimplify(sp.expand(ser.coeff(hb, k))) for k in range(order + 1)])
    return out


# ---------------------------------------------------------------------------------------------
# Non-perturbative evaluation of the oscillatory integrals on the rotated contour
# ---------------------------------------------------------------------------------------------

ROTATION_ANGLE_OVER_PI = sp.Rational(1, 8)


def rotated_decay_margin_1d(action, x, samples=4001, span=6.0):
    """max over y != 0 of Re(i I(e^{i pi/8} y)) / y^2 on a grid; negative means the rotated ray
    has a unique dominant point at y = 0 (so the asymptotics is the single-saddle series)."""
    rot = complex(sp.N(sp.exp(sp.I * sp.pi * ROTATION_ANGLE_OVER_PI)))
    f = sp.lambdify(x, action, "numpy")
    y = np.linspace(-span, span, samples)
    y = y[np.abs(y) > 1e-9]
    vals = np.real(1j * f(rot * y)) / y**2
    return float(np.max(vals))


def rotated_decay_margin_2d(action, xs, radii=None, directions=721):
    rot = complex(sp.N(sp.exp(sp.I * sp.pi * ROTATION_ANGLE_OVER_PI)))
    f = sp.lambdify(xs, action, "numpy")
    if radii is None:
        radii = np.linspace(1e-3, 8.0, 800)
    ang = np.linspace(0.0, 2 * np.pi, directions)
    R, A = np.meshgrid(radii, ang, indexing="ij")
    Y1 = R * np.cos(A)
    Y2 = R * np.sin(A)
    vals = np.real(1j * f(rot * Y1, rot * Y2)) / R**2
    return float(np.max(vals))


def lorentzian_quad_1d(action, measure, observables, x, hbar, dps=30):
    """<O> = int O mu e^{iI/hbar} / int mu e^{iI/hbar} on x = e^{i pi/8} y (mpmath tanh-sinh)."""
    with mp.workdps(dps):
        hb = mp.mpf(sp.Rational(hbar).p) / mp.mpf(sp.Rational(hbar).q)
        rot = mp.expjpi(mp.mpf(1) / 8)
        fI = sp.lambdify(x, action, "mpmath")
        fmu = sp.lambdify(x, measure, "mpmath")
        fobs = [sp.lambdify(x, O, "mpmath") for O in observables]
        s = mp.sqrt(hb)
        pts = [-mp.inf, -12 * s, -4 * s, -s, 0, s, 4 * s, 12 * s, mp.inf]

        def weight(y):
            z = rot * y
            return fmu(z) * mp.exp(1j * fI(z) / hb)

        Z = mp.quad(weight, pts)
        vals = [mp.quad(lambda y, fo=fo: fo(rot * y) * weight(y), pts) / Z for fo in fobs]
        return [complex(v) for v in vals], vals


def lorentzian_trapezoid_2d(action, measure, observables, xs, hbar, step=0.08, half_width=12.0):
    """Two-dimensional analogue on (x1, x2) = e^{i pi/8} sqrt(hbar) (u1, u2) (trapezoid rule)."""
    rot = complex(sp.N(sp.exp(sp.I * sp.pi * ROTATION_ANGLE_OVER_PI)))
    hb = float(hbar)
    u = np.arange(-half_width, half_width + step / 2, step)
    U1, U2 = np.meshgrid(u, u, indexing="ij")
    Z1 = rot * np.sqrt(hb) * U1
    Z2 = rot * np.sqrt(hb) * U2
    fI = sp.lambdify(xs, action, "numpy")
    fmu = sp.lambdify(xs, measure, "numpy")
    w = fmu(Z1, Z2) * np.exp(1j * fI(Z1, Z2) / hb)
    Z = w.sum()
    out = []
    for O in observables:
        fo = sp.lambdify(xs, O, "numpy")
        val = fo(Z1, Z2)
        if np.ndim(val) == 0:
            val = val * np.ones_like(Z1)
        out.append(complex((val * w).sum() / Z))
    return out


# ---------------------------------------------------------------------------------------------
# Concrete models (all coefficients exact rationals)
# ---------------------------------------------------------------------------------------------

X = sp.Symbol("x")
X1, X2 = sp.symbols("x1 x2")
ETA = sp.Symbol("eta")


def model_1d():
    """I = K x^2/2 + c x^3/6 + d x^4/24 with (K, c, d) = (1, 1, 2), mu = 1 + x/3 + x^2/5.
    c^2 < 8 K d / 3 so x = 0 is the only real stationary point."""
    K, c, d = sp.Integer(1), sp.Integer(1), sp.Integer(2)
    action = K * X**2 / 2 + c * X**3 / 6 + d * X**4 / 24
    measure = 1 + X / 3 + X**2 / 5
    return {"action": action, "measure": measure, "K": K, "c": c, "d": d, "x": X}


def model_2d():
    """Two coupled modes with field-dependent Hessian, a nonflat measure and a nonlinear observable."""
    action = (
        X1**2
        + X1 * X2 / 2
        + X2**2 / 2
        + X1**3 / 6
        + X1 * X2**2 / 4
        + (X1**2 + X2**2) ** 2 / 8
    )
    measure = 1 + X1 / 2 - X2 / 3 + X1**2 / 4 + X2**2 / 4
    observable = X1 + X1**2 + 3 * X1 * X2 - X2
    return {"action": sp.expand(action), "measure": measure, "observable": observable, "xs": (X1, X2)}


# ---------------------------------------------------------------------------------------------
# Field-shift invariance (4.2c)-(4.2d) and the Schwinger-Dyson identity
# ---------------------------------------------------------------------------------------------


# ---------------------------------------------------------------------------------------------
# Eq. (D.9) and Eq. (4.28): contact terms
# ---------------------------------------------------------------------------------------------

J1, J2 = sp.symbols("j1 j2")


def multimode_kinetic_operator():
    """K(j) = K0 + j1 A + j2 B + j1^2 C + j1 j2 D + j2^2 E (3 modes, exact rationals).
    The j-quadratic pieces are source dependence of K at fixed fields (the analogue of the
    j dependence of iota_{j,t}, chi_{j,t} that the paper says enters the contact term)."""
    K0 = sp.Matrix([[3, 1, 0], [1, 2, sp.Rational(1, 2)], [0, sp.Rational(1, 2), 1]])
    A = sp.Matrix([[1, 0, 1], [0, -1, 0], [1, 0, 2]])
    B = sp.Matrix([[0, 1, 0], [1, 1, 1], [0, 1, 0]])
    C = sp.Matrix([[2, 0, 0], [0, 1, 0], [0, 0, 0]])
    D = sp.Matrix([[0, 0, 1], [0, 0, 0], [1, 0, 0]])
    E = sp.Matrix([[0, 0, 0], [0, 0, 1], [0, 1, 3]])
    K = K0 + J1 * A + J2 * B + J1**2 * C + J1 * J2 * D + J2**2 * E
    return K, (J1, J2)


def gaussian_W_second_derivatives(K, js, hbar_sym):
    """Exact d_a d_b W at j = 0 for the Gaussian Z = int d^n phi exp(i phi.K(j).phi/(2 hbar)):
    W = (i hbar/2) log det K(j) + const, differentiated from the determinant polynomial."""
    det = sp.expand(K.det())
    logdet = sp.log(det)
    zero = {j: 0 for j in js}
    out = {}
    for a, ja in enumerate(js):
        for b, jb in enumerate(js):
            out[(a, b)] = sp.simplify(sp.I * hbar_sym / 2 * sp.diff(logdet, ja, jb).subs(zero))
    return out


def gaussian_insertions_via_wick(K, js, hbar_sym):
    """<O_ab> and (i/hbar)<O_a O_b>_c with O_a = phi.d_aK.phi/2, O_ab = phi.d_a d_b K.phi/2, using the
    generic Isserlis moment table with covariance i hbar K0^{-1} (the (4.28)-type decomposition)."""
    n = K.shape[0]
    zero = {j: 0 for j in js}
    K0 = K.subs(zero)
    ys = sp.symbols(f"p0:{n}")
    phi = sp.Matrix(ys)
    expect = _gaussian_expectation_factory(sp.I * hbar_sym * K0.inv(), ys)
    first = [sp.expand((phi.T * sp.diff(K, j).subs(zero) * phi)[0, 0] / 2) for j in js]
    contact, bubble = {}, {}
    for a, ja in enumerate(js):
        for b, jb in enumerate(js):
            Oab = sp.expand((phi.T * sp.diff(K, ja, jb).subs(zero) * phi)[0, 0] / 2)
            contact[(a, b)] = sp.simplify(expect(Oab))
            conn = expect(first[a] * first[b]) - expect(first[a]) * expect(first[b])
            bubble[(a, b)] = sp.simplify(sp.I / hbar_sym * conn)
    return contact, bubble


def d9_trace_terms(K, js, hbar_sym):
    """The two traces of Eq. (D.9): (i hbar/2) Tr(K^{-1} d'dK) and -(i hbar/2) Tr(K^{-1} d'K K^{-1} dK)."""
    zero = {j: 0 for j in js}
    K0inv = K.subs(zero).inv()
    contact, bubble = {}, {}
    for a, ja in enumerate(js):
        for b, jb in enumerate(js):
            dd = sp.diff(K, ja, jb).subs(zero)
            da = sp.diff(K, ja).subs(zero)
            db = sp.diff(K, jb).subs(zero)
            contact[(a, b)] = sp.simplify(sp.I * hbar_sym / 2 * (K0inv * dd).trace())
            bubble[(a, b)] = sp.simplify(-sp.I * hbar_sym / 2 * (K0inv * da * K0inv * db).trace())
    return contact, bubble


def d9_background_prediction_1d(model, keep_contact=True):
    """(D.9) for a linear source j x on the 1D model: one-loop coefficient of hbar in W''(0).

    K_j = I''(phi_j), I'(phi_j) = -j, so dphi = -1/K, ddphi = -I'''/K^3, dK = I''' dphi,
    ddK = I'''' dphi^2 + I''' ddphi; the contact trace is Tr(K^{-1} ddK)."""
    K, c, d = model["K"], model["c"], model["d"]
    x = model["x"]
    lm = sp.log(model["measure"])
    dphi = -1 / K
    ddphi = -c / K**3
    dK = c * dphi
    ddK = d * dphi**2 + c * ddphi
    contact = sp.I / 2 * ddK / K
    bubble = -sp.I / 2 * (dK / K) ** 2
    lm1 = sp.diff(lm, x).subs(x, 0)
    lm2 = sp.diff(lm, x, 2).subs(x, 0)
    meas = -sp.I * (lm2 * dphi**2 + lm1 * ddphi)
    total = bubble + meas + (contact if keep_contact else 0)
    return {
        "classical": sp.nsimplify(dphi),
        "one_loop": sp.nsimplify(sp.expand(total)),
        "contact": sp.nsimplify(sp.expand(contact)),
        "bubble": sp.nsimplify(sp.expand(bubble)),
        "measure": sp.nsimplify(sp.expand(meas)),
    }


def operator_contact_identity(hbar=sp.Rational(1, 3), levels=10, T=sp.Rational(7, 5), dps=64, step_exp=14):
    """Eq. (4.28) on a truncated oscillator: H[j] = H0 - j O1 - (j^2/2) O2 with O_r = -d^r_j H|_0.

    Returns the finite-difference d_j^2 (U0^dag U_j) at j = 0 and the right side of (4.28),
    (i/hbar) int O_{2,I} - (2/hbar^2) int_{t>s} O_{1,I}(t) O_{1,I}(s), with the interaction-picture
    integrals done in closed form in the H0 eigenbasis."""
    with mp.workdps(dps):
        hb = mp.mpf(hbar.p) / mp.mpf(hbar.q)
        TT = mp.mpf(T.p) / mp.mpf(T.q)
        n = levels
        E = [hb * (k + mp.mpf(1) / 2) for k in range(n)]
        a = mp.zeros(n, n)
        for k in range(1, n):
            a[k - 1, k] = mp.sqrt(k)
        q = mp.sqrt(hb / 2) * (a + a.T)
        O1 = q
        O2 = q * q + q  # a source that enters nonlinearly (contact insertion)
        H0 = mp.diag(E)

        def U(j):
            Hj = H0 - j * O1 - (j**2 / 2) * O2
            return mp.expm(-1j * Hj * TT / hb)

        U0dag = mp.expm(1j * H0 * TT / hb)
        h = mp.mpf(10) ** (-step_exp)
        lhs = U0dag * (U(h) - 2 * U(0) + U(-h)) / h**2

        def phi1(w):
            return TT if w == 0 else (mp.expj(w * TT) - 1) / (1j * w)

        def phi2(w1, w2):
            # int_0^T dt e^{i w1 t} int_0^t ds e^{i w2 s}
            if w2 == 0:
                if w1 == 0:
                    return TT**2 / 2
                return TT * mp.expj(w1 * TT) / (1j * w1) + (mp.expj(w1 * TT) - 1) / w1**2
            return (phi1(w1 + w2) - phi1(w1)) / (1j * w2)

        freq = [[(E[m] - E[k]) / hb for k in range(n)] for m in range(n)]
        single = mp.zeros(n, n)
        double = mp.zeros(n, n)
        for m in range(n):
            for k in range(n):
                single[m, k] = O2[m, k] * phi1(freq[m][k])
                acc = mp.mpc(0)
                for l in range(n):
                    if O1[m, l] != 0 and O1[l, k] != 0:
                        acc += O1[m, l] * O1[l, k] * phi2(freq[m][l], freq[l][k])
                double[m, k] = acc
        rhs = (1j / hb) * single - (2 / hb**2) * double
        rhs_no_contact = -(2 / hb**2) * double
        err = mp.mnorm(lhs - rhs, 1)
        err_no_contact = mp.mnorm(lhs - rhs_no_contact, 1)
        contact_norm = mp.mnorm((1j / hb) * single, 1)
        return float(err), float(err_no_contact), float(contact_norm), float(mp.mnorm(lhs, 1))


# ---------------------------------------------------------------------------------------------
# Measure: (D.7), (D.8), reparametrisation invariance of mu (det K)^{-1/2}
# ---------------------------------------------------------------------------------------------


def schur_elimination_model():
    """I(phi, eta) = a(phi) eta^2/2 + b(phi) eta + V(phi), the first-order elimination pattern of (D.8).
    Integrating eta out exactly leaves V_eff = V - b^2/(2a) and the field-dependent factor a^{-1/2}."""
    phi = X
    a = 1 + phi / 2 + phi**2 / 3
    b = phi**2 / 2 - phi / 3
    V = phi**2 / 2 + phi**3 / 6 + phi**4 / 12 - b.subs(phi, 0) ** 2 / (2 * a.subs(phi, 0))
    action = a * ETA**2 / 2 + b * ETA + V
    veff = sp.simplify(V - b**2 / (2 * a))
    return {"phi": phi, "eta": ETA, "a": a, "b": b, "V": V, "action": sp.expand(action), "V_eff": veff}


def ellipse_senjanovic_density(A=2, B=1):
    """Second-class pair chi1 = x^2/A^2 + y^2/B^2 - 1, chi2 = x px/A^2 + y py/B^2 on T*R^2.

    Returns (density of d^4z delta(chi1) delta(chi2) sqrt|det{chi,chi}| in (theta, P), the same without
    the sqrt|det| factor, and {chi1, chi2}) where (theta, P) are canonical coordinates on T*(ellipse)."""
    th, rho, P, nu = sp.symbols("theta rho P nu", real=True)
    A = sp.Integer(A)
    B = sp.Integer(B)
    T = sp.Matrix([-A * sp.sin(th), B * sp.cos(th)])
    Nn = sp.Matrix([sp.cos(th) / A, sp.sin(th) / B])
    pos = (1 + rho) * sp.Matrix([A * sp.cos(th), B * sp.sin(th)])
    mom = P * T / (T.T * T)[0, 0] + nu * Nn
    xx, yy, px, py = pos[0], pos[1], mom[0], mom[1]
    chi1 = xx**2 / A**2 + yy**2 / B**2 - 1
    chi2 = xx * px / A**2 + yy * py / B**2
    xs, ys_, pxs, pys = sp.symbols("X Y PX PY", real=True)
    c1 = xs**2 / A**2 + ys_**2 / B**2 - 1
    c2 = xs * pxs / A**2 + ys_ * pys / B**2
    bracket = sp.diff(c1, xs) * sp.diff(c2, pxs) + sp.diff(c1, ys_) * sp.diff(c2, pys) - (
        sp.diff(c1, pxs) * sp.diff(c2, xs) + sp.diff(c1, pys) * sp.diff(c2, ys_)
    )
    jac = sp.Matrix([xx, yy, px, py]).jacobian([th, rho, P, nu])
    chi_jac = sp.Matrix([chi1, chi2]).jacobian([rho, nu])
    on = {rho: 0, nu: 0}
    br_on = bracket.subs({xs: xx, ys_: yy, pxs: px, pys: py}).subs(on)
    J_on = sp.simplify(jac.det().subs(on))
    cj_on = sp.simplify(chi_jac.det().subs(on))
    with_factor = sp.simplify(sp.Abs(J_on) * sp.Abs(br_on) / sp.Abs(cj_on))
    without_factor = sp.simplify(sp.Abs(J_on) / sp.Abs(cj_on))
    pullback = _pullback_symplectic(xx.subs(on), yy.subs(on), px.subs(on), py.subs(on), th, P)
    return {
        "theta": th,
        "P": P,
        "with_factor": with_factor,
        "without_factor": without_factor,
        "bracket_on_surface": sp.simplify(br_on),
        "pullback_dtheta_dP": pullback,
    }


def _pullback_symplectic(x, y, px, py, u, v):
    """Coefficient of du ^ dv in the pullback of dx ^ dpx + dy ^ dpy."""
    def wedge(f, g):
        return sp.diff(f, u) * sp.diff(g, v) - sp.diff(f, v) * sp.diff(g, u)

    return sp.simplify(wedge(x, px) + wedge(y, py))


def rotation_gauge_density(gauge):
    """First-class constraint L = x py - y px with gauge condition G(x, y) = 0 on T*R^2.

    In canonical polar coordinates (r, theta, p_r, L) returns ({G, L} - d_theta G) and the
    reduced density |{G, L}| / |d_theta G| (with FP factor) and 1/|d_theta G| (without)."""
    r, th, pr, L = sp.symbols("r theta p_r L", real=True)
    x = r * sp.cos(th)
    y = r * sp.sin(th)
    px = pr * sp.cos(th) - L / r * sp.sin(th)
    py = pr * sp.sin(th) + L / r * sp.cos(th)
    jac = sp.simplify(sp.Matrix([x, y, px, py]).jacobian([r, th, pr, L]).det())
    xs, ys_, pxs, pys = sp.symbols("X Y PX PY", real=True)
    Lc = xs * pys - ys_ * pxs
    G = gauge(xs, ys_)
    bracket = sp.diff(G, xs) * sp.diff(Lc, pxs) + sp.diff(G, ys_) * sp.diff(Lc, pys) - (
        sp.diff(G, pxs) * sp.diff(Lc, xs) + sp.diff(G, pys) * sp.diff(Lc, ys_)
    )
    br = bracket.subs({xs: x, ys_: y, pxs: px, pys: py})
    dthG = sp.diff(gauge(x, y), th)
    return {
        "liouville_jacobian": jac,
        "bracket_minus_dtheta": sp.simplify(br - dthG),
        "r": r,
        "theta": th,
        "bracket": sp.simplify(br),
        "dtheta_G": sp.simplify(dthG),
    }


def reparametrised_model():
    """phi = F(psi) = (psi1 + psi2^2/2, psi2 + psi1 psi2/3): returns action and measure in both charts."""
    p1, p2 = sp.symbols("psi1 psi2")
    F = sp.Matrix([p1 + p2**2 / 2, p2 + p1 * p2 / 3])
    m = model_2d()
    sub = {X1: F[0], X2: F[1]}
    action_psi = sp.expand(m["action"].subs(sub, simultaneous=True))
    jac = sp.expand(F.jacobian([p1, p2]).det())
    measure_psi = sp.expand(m["measure"].subs(sub, simultaneous=True) * jac)
    measure_psi_naive = sp.expand(m["measure"].subs(sub, simultaneous=True))
    obs_psi = sp.expand(m["observable"].subs(sub, simultaneous=True))
    return {
        "psi": (p1, p2),
        "F": F,
        "action_psi": action_psi,
        "measure_psi": measure_psi,
        "measure_psi_naive": measure_psi_naive,
        "observable_psi": obs_psi,
        "jacobian": jac,
        "phi_model": m,
    }


def taylor_polynomial(expr, xs, point, degree):
    """Multivariate Taylor polynomial of ``expr`` about ``point`` in the shifted variables ``xs``."""
    xs = list(xs)
    eps = sp.Symbol("eps_taylor")
    sub = {x: p + eps * x for x, p in zip(xs, point)}
    ser = sp.series(expr.subs(sub, simultaneous=True), eps, 0, degree + 1).removeO()
    return sp.expand(ser.subs(eps, 1))


def reparametrisation_check(order=2):
    """Chart change phi = F(psi) about an exact rational stationary point psi* with J(psi*) != 1.

    The source j = grad I(phi*) makes phi* = F(psi*) stationary for I_j = I - j.phi.  Returns the
    squared ratios [mu_psi (det K_psi)^{-1/2}] / [mu_phi (det K_phi)^{-1/2}] on shell (at psi*, source
    j) and off shell (at psi*, source 0), and the formal series of <O> in the phi chart, in the psi
    chart with the Jacobian in the measure, and in the psi chart without it."""
    rp = reparametrised_model()
    p1, p2 = rp["psi"]
    F = rp["F"]
    m = rp["phi_model"]
    psi_star = (sp.Rational(1, 2), sp.Rational(1, 3))
    phi_star = tuple(sp.nsimplify(F[i].subs({p1: psi_star[0], p2: psi_star[1]})) for i in range(2))
    at_phi = {X1: phi_star[0], X2: phi_star[1]}
    j = [sp.diff(m["action"], X1).subs(at_phi), sp.diff(m["action"], X2).subs(at_phi)]
    jac = rp["jacobian"]
    at_psi = {p1: psi_star[0], p2: psi_star[1]}

    def ratio_sq(src):
        Iphi = m["action"] - src[0] * X1 - src[1] * X2
        Ipsi = sp.expand(Iphi.subs({X1: F[0], X2: F[1]}, simultaneous=True))
        Kphi = sp.hessian(Iphi, (X1, X2)).subs(at_phi)
        Kpsi = sp.hessian(Ipsi, (p1, p2)).subs(at_psi)
        lhs = (m["measure"].subs(at_phi) * jac.subs(at_psi)) ** 2 / Kpsi.det()
        rhs = m["measure"].subs(at_phi) ** 2 / Kphi.det()
        return sp.nsimplify(sp.simplify(lhs / rhs))

    on_shell = ratio_sq(j)
    off_shell = ratio_sq([0, 0])
    # formal one-loop and two-loop series in the two charts, centred at the stationary point
    u1, u2 = sp.symbols("u1 u2")
    Iphi = m["action"] - j[0] * X1 - j[1] * X2
    shift_phi = {X1: phi_star[0] + u1, X2: phi_star[1] + u2}
    act_phi = sp.expand(Iphi.subs(shift_phi, simultaneous=True))
    act_phi = sp.expand(act_phi - act_phi.subs({u1: 0, u2: 0}))
    mu_phi = sp.expand(m["measure"].subs(shift_phi, simultaneous=True))
    obs_phi = sp.expand(m["observable"].subs(shift_phi, simultaneous=True))
    fs_phi = formal_series(act_phi, mu_phi, [obs_phi], (u1, u2), order)[obs_phi]
    shift_psi = {p1: psi_star[0] + u1, p2: psi_star[1] + u2}
    Ipsi = sp.expand(Iphi.subs({X1: F[0], X2: F[1]}, simultaneous=True))
    act_psi = sp.expand(Ipsi.subs(shift_psi, simultaneous=True))
    act_psi = sp.expand(act_psi - act_psi.subs({u1: 0, u2: 0}))
    obs_psi = sp.expand(rp["observable_psi"].subs(shift_psi, simultaneous=True))
    mu_psi = sp.expand(rp["measure_psi"].subs(shift_psi, simultaneous=True))
    mu_naive = sp.expand(rp["measure_psi_naive"].subs(shift_psi, simultaneous=True))
    fs_psi = formal_series(act_psi, mu_psi, [obs_psi], (u1, u2), order)[obs_psi]
    fs_naive = formal_series(act_psi, mu_naive, [obs_psi], (u1, u2), order)[obs_psi]
    return {
        "psi_star": psi_star,
        "phi_star": phi_star,
        "jacobian_at_star": sp.nsimplify(jac.subs(at_psi)),
        "on_shell_ratio_sq": on_shell,
        "off_shell_ratio_sq": off_shell,
        "series_phi": fs_phi,
        "series_psi": fs_psi,
        "series_psi_naive": fs_naive,
    }


def reduced_mean_series(action, measure, x, point, order):
    """formal <x> about ``point`` for non-polynomial action/measure via exact Taylor polynomials."""
    u = sp.Symbol("u_red")
    # the t^(2 order) truncation of formal_series only sees I to degree 2 order + 2 and mu to 2 order
    act = taylor_polynomial(action, [x], [point], 2 * order + 2).subs(x, u)
    act = sp.expand(act - act.subs(u, 0))
    mu = taylor_polynomial(measure, [x], [point], 2 * order).subs(x, u)
    return formal_series(act, mu, [u], [u], order)[u]


# ---------------------------------------------------------------------------------------------
# Eq. (6.1a): Weyl (Moyal) versus standard ordering
# ---------------------------------------------------------------------------------------------

Q, Pm, HB = sp.symbols("q p hbar")


def moyal_star(A, B, max_order=12):
    """Weyl-symbol product A * B = sum_n (i hbar/2)^n/n! sum_k C(n,k)(-1)^k d_q^{n-k} d_p^k A d_p^{n-k} d_q^k B."""
    total = sp.Integer(0)
    for n in range(max_order + 1):
        acc = sp.Integer(0)
        for k in range(n + 1):
            acc += (
                sp.binomial(n, k)
                * (-1) ** k
                * sp.diff(A, Q, n - k, Pm, k)
                * sp.diff(B, Pm, n - k, Q, k)
            )
        total += (sp.I * HB / 2) ** n / sp.factorial(n) * acc
    return sp.expand(total)


def standard_star(A, B, max_order=12):
    """Standard-ordered (q left of p) symbol product: sum_n (-i hbar)^n/n! d_p^n A d_q^n B."""
    total = sp.Integer(0)
    for n in range(max_order + 1):
        total += (-sp.I * HB) ** n / sp.factorial(n) * sp.diff(A, Pm, n) * sp.diff(B, Q, n)
    return sp.expand(total)


def poisson(A, B):
    return sp.expand(sp.diff(A, Q) * sp.diff(B, Pm) - sp.diff(A, Pm) * sp.diff(B, Q))


def weyl_operator(coeff_poly, qop, pop):
    """Weyl (McCoy) quantisation of a polynomial in (q, p): Q(q^a p^b) = 2^{-a} sum_k C(a,k) q^k p^b q^{a-k}."""
    poly = sp.Poly(sp.expand(coeff_poly), Q, Pm)
    n = qop.shape[0]
    out = np.zeros((n, n), dtype=complex)
    for (a, b), c in poly.terms():
        pb = np.linalg.matrix_power(pop, b)
        acc = np.zeros((n, n), dtype=complex)
        for k in range(a + 1):
            acc += math.comb(a, k) * np.linalg.matrix_power(qop, k) @ pb @ np.linalg.matrix_power(qop, a - k)
        out += complex(c) * acc / 2**a
    return out
