"""Audit 20, Part I (C01): derivative bounds (A.46)–(A.47) and the half-side reduction, v2 p. 69."""

import numpy as np
import sympy as sp

import hyperbolic as hyp
import null_forms as nf
import triangle as tr

KAPPA = 1.3


def _large_data(scale):
    def zL(v):
        u = 1 - v
        return np.stack([0.3 + scale * np.sin(3 * u) + 0.4 * u, -0.2 + scale * u * np.cos(4 * v)], -1)

    def zR(v):
        u = 1 - v
        return np.stack([0.3 - scale * u * u * np.cos(2 * u), -0.2 + scale * np.sin(2.5 * u) * np.exp(v)], -1)

    return zL, zR


def _norms(Z, eps):
    zc, dr, dl, wc, sc = tr.cell_derivatives(Z, eps)
    return (np.sqrt(hyp.inner(zc[:, 0], dr, dr)), np.sqrt(hyp.inner(zc[:, 0], dl, dl)), wc, sc)


def test_hypotenuse_maximum_principle_a47():
    """(A.47): on every strip back from r + l = a, max(|∂_r Z|, |∂_l Z|) ≤ M_a; hence sup_T = M_a.

    N = 1024: at N = 256 the one-sided estimate of M_a overshoots by 15% for the steepest case
    (266 vs a converged 232), while the interior supremum converges from below.
    """
    n = 1024
    for eps, scale in ((0.3, 1.5), (0.2, 2.5), (0.5, 0.8)):
        h = (1 - eps) / n
        v = 1 - np.arange(n + 1) * h
        zL, zR = _large_data(scale)
        Z = tr.solve_forward(zL(v), zR(v), eps)
        Q, _, dr, dl = tr.hypotenuse(Z, eps, KAPPA)
        Ma = max(np.max(np.sqrt(hyp.inner(Q[:, 0], dr, dr))), np.max(np.sqrt(hyp.inner(Q[:, 0], dl, dl))))
        nr, nl, wc, sc = _norms(Z, eps)
        for s0 in (0.0, 0.5 * (1 - eps), (1 - eps) - 4 * h):
            strip = sc >= s0
            M = max(nr[strip].max(), nl[strip].max())
            assert M <= Ma * (1 + 2e-3)
            assert M >= Ma * (1 - 2e-2)          # the sup sits on the side itself
        # The pointwise form of the integrated bound: w |∂Z| ≤ ε M_a + (w - ε) M with M = M_a.
        assert np.all(wc * np.maximum(nr, nl) <= eps * Ma + (wc - eps) * Ma + 2e-3 * Ma)
        # The axes do not bound the interior: M_0 is exceeded, so the forward direction needs growth.
        M0 = 0.0
        for axis in (Z[:, 0], Z[0, :]):
            d = np.gradient(axis, h, axis=0, edge_order=2)
            M0 = max(M0, np.max(np.sqrt(hyp.inner(axis[:, 0], d, d))))
        assert Ma > 1.2 * M0


def test_forward_gronwall_bound_and_inverse_square_rate():
    """m(s) ≤ M_0/(1 - s) and |∂Z| ≤ M_0/ε² (v2 p. 69); for ε ≤ 1/2 the ε⁻² rate is attained up to a factor 2."""
    n = 256
    for eps, scale in ((0.3, 1.5), (0.2, 2.5)):
        h = (1 - eps) / n
        v = 1 - np.arange(n + 1) * h
        zL, zR = _large_data(scale)
        vf = np.linspace(eps, 1, 4001)
        M0 = 0.0
        for zf in (zL, zR):
            zd = nf.d5(zf, vf, 1e-4)
            M0 = max(M0, np.max(np.sqrt(hyp.inner(zf(vf)[:, 0], zd, zd))))
        Z = tr.solve_forward(zL(v), zR(v), eps)
        nr, nl, wc, sc = _norms(Z, eps)
        for s in np.linspace(0.05, 1 - eps, 12):
            m = np.max((wc * np.maximum(nr, nl))[sc <= s])
            assert m <= M0 / (1 - s) * (1 + 1e-3)
        assert np.max(np.maximum(nr, nl)) <= M0 / eps**2

    # Sharpness: z_L = z_R = (v, 0) runs along a geodesic with |ż|_g = 1, so M_0 = 1, and
    # Z¹ = [(1-r)² + (1-l)² - 1]/w solves (A.44) exactly.
    r, l, e = sp.symbols("r l epsilon", positive=True)
    w = 1 - r - l
    Z1 = ((1 - r)**2 + (1 - l)**2 - 1) / w
    assert sp.simplify(sp.diff(Z1, r, l) - (sp.diff(Z1, r) + sp.diff(Z1, l)) / w) == 0
    assert sp.simplify(Z1.subs(l, 0) - (1 - r)) == 0 and sp.simplify(Z1.subs(r, 0) - (1 - l)) == 0
    a = 1 - e
    on_side = sp.expand(sp.diff(Z1, r).subs(l, a - r) * e**2)
    assert sp.expand(on_side - (2 * r**2 + (4 * e - 2) * r + e**2 - 2 * e)) == 0
    peak = sp.simplify(sp.diff(Z1, r).subs({r: sp.Rational(1, 2) - e, l: a - sp.Rational(1, 2) + e}))
    assert sp.simplify(peak + (1 + 2 * e**2) / (2 * e**2)) == 0      # stationary value at r* = 1/2 - ε
    # On the side, ∂_r Z¹ is a convex quadratic in r with negative values at both ends (1 - 2/ε and -1),
    # so its sup norm is |stationary value| when r* lies on [0, a], i.e. ε ≤ 1/2, and |1 - 2/ε| otherwise.
    # (∂_l Z¹ on the side is the same function of a - r, and Z² = 0, so |∂Z|_g = |∂Z¹|.)
    assert sp.simplify(on_side.subs(r, 0) / e**2 - (1 - 2 / e)) == 0
    assert sp.simplify(on_side.subs(r, a) / e**2 + 1) == 0

    def side_sup(ev):
        x = sp.Symbol("x", real=True)                     # r may be 0 here; the symbol r is positive
        f = (on_side / e**2).subs({e: ev, r: x})
        crit = [rv for rv in sp.solve(sp.diff(f, x), x) if 0 <= rv <= 1 - ev]
        return max(abs(f.subs(x, rv)) for rv in crit + [sp.Integer(0), 1 - ev]), crit

    for ev in (sp.Rational(1, 2), sp.Rational(2, 5), sp.Rational(1, 5), sp.Rational(1, 20)):
        sup, crit = side_sup(ev)
        assert crit == [sp.Rational(1, 2) - ev] and sup == (-peak).subs(e, ev)
        ratio = sup / (1 / ev**2)                         # attained / bound, with M_0 = 1
        assert sp.Rational(1, 2) < ratio <= 1
    # For ε > 1/2 the stationary point leaves the triangle: at ε = 3/4 the sup is 2/ε - 1 = 5/3 at r = 0,
    # not (1 + 2ε²)/(2ε²) = 17/9. The ε⁻² rate is a small-ε statement.
    sup, crit = side_sup(sp.Rational(3, 4))
    assert crit == [] and sup == sp.Rational(5, 3)
    assert (-peak).subs(e, sp.Rational(3, 4)) == sp.Rational(17, 9)
    # The solver reproduces the closed form (box scheme exact for w Z = F(r) + G(l)) on both branches.
    for eps, sup_exact in ((0.2, (1 + 2 * 0.2**2) / (2 * 0.2**2)), (0.75, 2 / 0.75 - 1)):
        h = (1 - eps) / 128
        vv = 1 - np.arange(129) * h
        Zn = tr.solve_forward(np.stack([vv, 0 * vv], -1), np.stack([vv, 0 * vv], -1), eps)
        _, _, drn, _ = tr.hypotenuse(Zn, eps, KAPPA)
        rr = np.arange(129) * h
        exact = (2 * rr**2 + (4 * eps - 2) * rr + eps**2 - 2 * eps) / eps**2
        assert np.max(np.abs(drn[:, 0] - exact)) < 3e-3 * np.max(np.abs(exact))
        assert abs(np.max(np.abs(exact)) - sup_exact) < 2e-3
        assert abs(np.max(np.abs(drn[:, 0])) - sup_exact) < 3e-3 * sup_exact


def test_half_side_reduction_and_its_parity_condition():
    """Single cone on both axes: Q, P even about a/2 and half the side carries one copy (v2 p. 69)."""
    eps, n = 0.3, 256
    a = 1 - eps

    def zf(v, s):
        u = 1 - v
        return np.stack([0.3 + s[0] * np.sin(2.5 * u) + 0.4 * u * u, -0.2 + s[1] * u * np.cos(2 * v)], -1)

    s0 = np.array([1.2, 0.9])
    one_copy = nf.a14_radiative(zf, s0, eps, KAPPA)[0, 1]
    forms = []
    for nn in (128, 256):
        h = a / nn
        v = 1 - np.arange(nn + 1) * h
        half = nn // 2
        dQ, dP = [], []
        for k in range(2):
            out = []
            for sg in (1, -1):
                s = s0.copy()
                s[k] += sg * 1e-4
                out.append(tr.hypotenuse(tr.solve_forward(zf(v, s), zf(v, s), eps), eps, KAPPA)[:2])
            dQ.append((out[0][0] - out[1][0]) / 2e-4)
            dP.append((out[0][1] - out[1][1]) / 2e-4)
        integrand = np.sum(dP[0] * dQ[1] - dP[1] * dQ[0], axis=-1)
        forms.append(tr.trapezoid(integrand[:half + 1], h))
        if nn == n:
            Q, P, _, _ = tr.hypotenuse(tr.solve_forward(zf(v, s0), zf(v, s0), eps), eps, KAPPA)
            assert np.max(np.abs(Q - Q[::-1])) < 1e-12 and np.max(np.abs(P - P[::-1])) < 1e-9
    half_form = tr.richardson(*forms)
    assert abs(half_form - one_copy) < 3e-4 * abs(one_copy)

    # Parity: smooth symmetric data force Q'(a/2) = P'(a/2) = 0. Flat linear case, x = v z.
    r, vs, e, kap = sp.symbols("r v epsilon kappa", positive=True)
    x = vs**2 * (2 - vs) + vs**3 / 3                  # any smooth profile, z = x/v
    A = 1 - e
    Q = (x.subs(vs, 1 - r) + x.subs(vs, e + r) - x.subs(vs, 1)) / e
    P = kap * e * (2 * Q - sp.diff(x, vs).subs(vs, 1 - r) - sp.diff(x, vs).subs(vs, e + r))
    assert sp.simplify(Q.subs(r, A - r) - Q) == 0 and sp.simplify(P.subs(r, A - r) - P) == 0
    assert sp.simplify(sp.diff(Q, r).subs(r, A / 2)) == 0 and sp.simplify(sp.diff(P, r).subs(r, A / 2)) == 0
    # Conversely, half-side data with Q'(a/2) ≠ 0, extended evenly, recover a profile with a kink:
    # F'(r) = [ε Q' + P/(εκ) - 2Q]/2 jumps by ε Q'(a/2), so z_L' jumps at v = (1 + ε)/2.
    Qh = r * (1 - r)
    Ph = kap * e * (1 + r**2)
    Fp_left = (e * sp.diff(Qh, r) + Ph / (e * kap) - 2 * Qh) / 2
    Qe, Pe = Qh.subs(r, A - r), Ph.subs(r, A - r)
    Fp_right = (e * sp.diff(Qe, r) + Pe / (e * kap) - 2 * Qe) / 2
    jump = sp.simplify((Fp_left - Fp_right).subs(r, A / 2))
    assert sp.simplify(jump - e * sp.diff(Qh, r).subs(r, A / 2)) == 0
    assert jump.subs(e, sp.Rational(3, 10)) != 0
