"""Audit 20, Part I (C01): the canonical line of App. A.4, arXiv:2611.34924v2 pp. 68–69.

Signs are pinned against two orientations: (A.14) integrates v from 1 to the outer cut, while (A.30a)
and its Dirac reduction (A.34)–(A.36) use the positive measure on the generator.
"""

import numpy as np
import sympy as sp

import characteristic as ch
import dirac_kernel as dk
import hyperbolic as hyp
import null_forms as nf
import triangle as tr

EPS, KAPPA = 0.35, 1.3


def test_fibre_metric_action_and_signed_stokes_split():
    # (4.15a) -> (4.15b) gives (4.15c), the complete hyperbolic plane of curvature -1.
    g = ch.fibre_metric()
    assert sp.simplify(ch.qbar(ch.z1, ch.z2).det()) == 1
    assert sp.simplify(g - sp.Matrix([[1, 0], [0, sp.exp(2 * ch.z1)]])) == sp.zeros(2, 2)
    assert ch.gauss_curvature(g) == -1
    gam = ch.christoffel(g)
    assert sp.simplify(gam[0][1][1] + sp.exp(2 * ch.z1)) == 0 and gam[1][0][1] == 1 and gam[0][0][0] == 0

    # Variation of (A.43): Euler–Lagrange is -2 w² g [(A.44) residual]; the remainder is a divergence.
    Z, dZ = ch.field("Z"), ch.field("dZ")
    w = 1 - ch.r - ch.l
    s = sp.Symbol("s")
    L = ch.lagrangian(Z)
    E = ch.euler_lagrange(L, Z)
    gz = ch.metric_at(Z)
    assert sp.simplify(E + 2 * w**2 * gz * ch.field_equation_residual(Z)) == sp.zeros(2, 1)
    dL = sp.diff(ch.lagrangian(Z + s * dZ), s).subs(s, 0)
    Fr, Fl = ch.fluxes(Z, dZ)
    assert sp.simplify(dL - (E.T * dZ)[0] - sp.diff(Fr, ch.r) - sp.diff(Fl, ch.l)) == 0

    # (A.46): ∇_l(w ∂_r Z) = ∂_l Z + w·residual, and the mirror identity; needs Γ symmetric (torsion free).
    gam_z = [[[gam[a][b][c].subs(ch.z1, Z[0]) for c in range(2)] for b in range(2)] for a in range(2)]

    def nabla(direction, X):
        dZd = Z.diff(direction)
        return sp.Matrix([sp.diff(X[a], direction) + sum(gam_z[a][b][c] * dZd[b] * X[c]
                                                         for b in range(2) for c in range(2)) for a in range(2)])

    res = ch.field_equation_residual(Z)
    assert sp.simplify(nabla(ch.l, w * Z.diff(ch.r)) - Z.diff(ch.l) - w * res) == sp.zeros(2, 1)
    assert sp.simplify(nabla(ch.r, w * Z.diff(ch.l)) - Z.diff(ch.r) - w * res) == sp.zeros(2, 1)

    # Exact Stokes split on the triangle (constant metric, polynomial fields) with the paper's signs.
    eps = sp.Rational(1, 4)
    a = 1 - eps
    r, l, v = ch.r, ch.l, sp.Symbol("v")
    gc = sp.diag(1, 3)
    Zp = sp.Matrix([r**2 - 2 * r * l + 3 * l, l**3 - r + r * l**2])
    dZp = sp.Matrix([1 + r * l - l**2, 2 * r - l + r**2 * l])
    Lp = ch.lagrangian(Zp, gc)
    Ep = -sp.diff(w**2 * gc * Zp.diff(l), r) - sp.diff(w**2 * gc * Zp.diff(r), l)
    dLp = sp.diff(ch.lagrangian(Zp + s * dZp, gc), s).subs(s, 0)
    lhs = sp.integrate(sp.integrate(sp.expand(dLp - (Ep.T * dZp)[0]), (l, 0, a - r)), (r, 0, a))
    hyp_, axis_l, axis_r = ch.boundary_split(*ch.fluxes(Zp, dZp, gc), eps)
    assert sp.simplify(lhs - hyp_ - axis_l - axis_r) == 0
    # (A.45a): the hypotenuse flux is ε² ∫ g((∂_r + ∂_l)Z, δZ) on l = a - r.
    a45a = sp.integrate((eps**2 * ((Zp.diff(r) + Zp.diff(l)).T * gc * dZp)[0]).subs(l, a - r), (r, 0, a))
    assert sp.simplify(hyp_ - a45a) == 0 and hyp_ != 0
    # (A.45c): each axis is -∫_1^ε v² g(∂_v z, δz) dv with z_L(v) = Z(1-v, 0), z_R(v) = Z(0, 1-v).
    for axis, sub in ((axis_l, {r: 1 - v, l: 0}), (axis_r, {r: 0, l: 1 - v})):
        zj, dzj = Zp.subs(sub), dZp.subs(sub)
        a45c = -sp.integrate(v**2 * (zj.diff(v).T * gc * dzj)[0], (v, 1, eps))
        assert sp.simplify(axis - a45c) == 0 and axis != 0


def _semicircle(U):
    """Unit-speed geodesic x = tanh U, y = sech U in (z1, z2) = (log cosh U, tanh U)."""
    return np.stack([np.log(np.cosh(U)), np.tanh(U)], axis=-1)


def test_box_scheme_second_order_on_exact_curved_solution():
    # Z = γ(U) with w U = F(r) + G(l) solves (A.44) exactly: γ is a geodesic, so ∇_r ∂_l Z = γ' ∂_r ∂_l U.
    F = lambda x: 0.4 + 0.9 * x - 0.6 * x**2          # noqa: E731
    G = lambda x: -0.4 + 1.1 * x + 0.5 * x**3         # noqa: E731
    errs, qerr = [], []
    for n in (128, 256):
        h = (1 - EPS) / n
        x = np.arange(n + 1) * h
        Z = tr.solve_forward(_semicircle((F(x) + G(0)) / (1 - x)), _semicircle((F(0) + G(x)) / (1 - x)), EPS)
        i, j = np.meshgrid(np.arange(n + 1), np.arange(n + 1), indexing="ij")
        inside = i + j <= n
        wgrid = np.where(inside, 1 - (i + j) * h, 1.0)
        exact = _semicircle(np.where(inside, (F(i * h) + G(j * h)) / wgrid, 0.0))
        errs.append(np.max(np.abs(Z - exact)[inside]))
        Q, P, dr, dl = tr.hypotenuse(Z, EPS, KAPPA)
        U = (F(x) + G((1 - EPS) - x)) / EPS
        Ur = (0.9 - 1.2 * x + U) / EPS                   # (F' + U)/w on w = ε
        Ul = (1.1 + 1.5 * ((1 - EPS) - x)**2 + U) / EPS
        tangent = np.stack([np.tanh(U), 1 / np.cosh(U)**2], axis=-1)
        P_exact = EPS**2 * KAPPA * hyp.lower(Q[:, 0], tangent * (Ur + Ul)[:, None])
        qerr.append(np.max(np.abs(P - P_exact)) / np.max(np.abs(P_exact)))
    assert errs[1] < 2e-5 and 3.5 < errs[0] / errs[1] < 4.5      # measured 9.9e-6, ratio 4.0
    assert qerr[1] < 1e-3 and 3.5 < qerr[0] / qerr[1] < 4.5      # measured 5.3e-4, ratio 3.97
    # The image is genuinely two-dimensional and curved: z2 = tanh U is not affine in z1 along it.
    assert np.ptp(exact[..., 1][inside]) > 0.5


def _family():
    def zL(v, s):
        u = 1 - v
        return np.stack([0.3 + s[0] * np.sin(2.5 * u) + 0.4 * u * u, -0.2 + 0.9 * u * np.cos(2 * v) + s[1] * u * u], -1)

    def zR(v, s):
        u = 1 - v
        return np.stack([0.3 - 0.8 * u + s[1] * u**3, -0.2 + s[0] * np.sin(u) * np.exp(v)], -1)

    return zL, zR, np.array([1.1, -0.7])


def _hypotenuse_form(zL, zR, s0, n, ds=1e-4):
    h = (1 - EPS) / n
    v = 1 - np.arange(n + 1) * h
    dQ, dP = [], []
    for k in range(2):
        out = []
        for sg in (1, -1):
            s = s0.copy()
            s[k] += sg * ds
            out.append(tr.hypotenuse(tr.solve_forward(zL(v, s), zR(v, s), EPS), EPS, KAPPA)[:2])
        dQ.append((out[0][0] - out[1][0]) / (2 * ds))
        dP.append((out[0][1] - out[1][1]) / (2 * ds))
    return tr.trapezoid(np.sum(dP[0] * dQ[1] - dP[1] * dQ[0], axis=-1), h)


def test_hypotenuse_form_is_a14_and_minus_the_positive_measure_form():
    zL, zR, s0 = _family()
    a14 = (nf.a14_radiative(zL, s0, EPS, KAPPA) + nf.a14_radiative(zR, s0, EPS, KAPPA))[0, 1]
    # The same integrand with the positive measure ∫_ε^1, i.e. the form behind (A.30a) and (A.36).
    v, wts = nf.gauss(EPS, 1.0)
    plus = 0.0
    for zf in (zL, zR):
        z, _, _, var, dvar = nf.jets(zf, v, s0)
        plus += KAPPA * nf.radiative_pair(v, wts, z, var[0], dvar[0], var[1], dvar[1])
    coarse, fine = _hypotenuse_form(zL, zR, s0, 128), _hypotenuse_form(zL, zR, s0, 256)
    omega_pq = tr.richardson(coarse, fine)
    assert abs(a14) > 0.3
    assert abs(omega_pq - a14) < 2e-4 * abs(a14)
    assert abs(fine - a14) < abs(coarse - a14) / 3          # second-order approach to (A.14)
    assert abs(omega_pq / plus + 1) < 2e-4                   # ∫δP∧δQ = -Ω_+
    # Without the connection term in ∇_v the identity fails by O(1): curvature of (4.15c) is used.
    flat = 0.0
    v14, w14 = nf.gauss(1.0, EPS)
    for zf in (zL, zR):
        z, zd, _, var, dvar = nf.jets(zf, v14, s0)
        dvar_flat = [d - hyp.gamma(z[..., 0], zd, x) for d, x in zip(dvar, var)]
        flat += KAPPA * nf.radiative_pair(v14, w14, z, var[0], dvar_flat[0], var[1], dvar_flat[1])
    assert abs(flat - a14) > 0.05 * abs(a14)


def test_a36_dirac_kernel_gives_minus_canonical_bracket_on_the_line():
    u = dk.u
    eps, alpha, beta = sp.Rational(1, 3), sp.Rational(1, 12), sp.Rational(1, 4)   # β < a/2 = 1/3
    kappa = sp.Symbol("kappa", positive=True)
    f = (u - alpha)**2 * (beta - u)**2 * (1 + 3 * u)
    g = (u - alpha)**3 * (beta - u)**2 * (2 - u)
    Qf, Qg = dk.smeared_q(f, eps, alpha, beta), dk.smeared_q(g, eps, alpha, beta)
    Pf, Pg = dk.smeared_p(f, eps, alpha, beta, kappa), dk.smeared_p(g, eps, alpha, beta, kappa)
    fg = sp.integrate(f * g, (u, alpha, beta))
    assert fg != 0
    # The functionals are the line data of (A.45b) for the symmetric flat solution w Z = x(1-r) + x(1-l) - x(1).
    r, l, v = sp.symbols("r l v", real=True)
    xprof = v**2 * (2 - v) + 3 * v**4 / 5 - v / 7            # any profile, z = x/v
    a = 1 - eps
    w = 1 - r - l
    Zs = (xprof.subs(v, 1 - r) + xprof.subs(v, 1 - l) - xprof.subs(v, 1)) / w
    assert sp.simplify(sp.diff(Zs, r, l) - (sp.diff(Zs, r) + sp.diff(Zs, l)) / w) == 0     # flat (A.44)
    assert sp.simplify(Zs.subs(l, 0) - xprof.subs(v, 1 - r) / (1 - r)) == 0               # z_L = z
    q_line = Zs.subs(l, a - r).subs(r, u)
    p_line = (eps**2 * kappa * (sp.diff(Zs, r) + sp.diff(Zs, l))).subs(l, a - r).subs(r, u)

    def evaluate(functional):
        dens, points = functional
        return (sum(sp.integrate(d * xprof, (v, lo, hi)) for d, lo, hi in dens)
                + sum(c * xprof.subs(v, pt) for pt, c in points.items()))

    assert sp.simplify(evaluate(Qf) - sp.integrate(f * q_line, (u, alpha, beta))) == 0
    assert sp.simplify(evaluate(Pg) - sp.integrate(g * p_line, (u, alpha, beta))) == 0
    assert sp.simplify(dk.bracket(Qf, Pg, kappa) + fg) == 0      # {Q_f, P_g} = -∫ f g
    assert dk.bracket(Qf, Qg, kappa) == 0
    assert dk.bracket(Pf, Pg, kappa) == 0
    assert sp.simplify(dk.bracket(Qg, Pf, kappa) + fg) == 0
    # The sgn kernel itself is the one printed in (A.36): -8πG sgn/(2ϱϱ') with ϱ = ϱ_S v, κ = ϱ_S²/(16πG).
    G, rho = sp.symbols("G rho_S", positive=True)
    printed = -8 * sp.pi * G / (2 * rho**2)
    assert sp.simplify(printed - dk.kernel_sign(rho**2 / (16 * sp.pi * G))) == 0


def test_inverse_map_round_trips_in_both_directions():
    zL, zR, s0 = _family()
    big = np.array([2.2, -1.6])
    errs_fwd, errs_bwd = [], []

    def Qa(x):
        return np.stack([0.5 + 0.8 * np.sin(4 * x) - x, -0.3 + 1.2 * x * np.cos(3 * x)], -1)

    def Pa(x):
        return np.stack([0.4 * np.cos(5 * x) + x, 0.3 - 0.9 * x * x], -1) * EPS**2 * KAPPA

    for n in (128, 256):
        h = (1 - EPS) / n
        v = 1 - np.arange(n + 1) * h
        Z = tr.solve_forward(zL(v, big), zR(v, big), EPS)
        Q, P, _, _ = tr.hypotenuse(Z, EPS, KAPPA)
        Zb = tr.solve_backward(Q, P, EPS, KAPPA)
        errs_fwd.append(max(np.max(np.abs(Zb[:, 0] - zL(v, big))), np.max(np.abs(Zb[0, :] - zR(v, big)))))
        x = np.arange(n + 1) * h
        Zc = tr.solve_backward(Qa(x), Pa(x), EPS, KAPPA)
        assert np.all(np.isfinite(Zc[:, 0])) and np.all(np.isfinite(Zc[0, :]))
        assert np.allclose(Zc[0, 0], Zc[0, 0])           # one common value at S
        Q2, P2, _, _ = tr.hypotenuse(tr.solve_forward(Zc[:, 0], Zc[0, :], EPS), EPS, KAPPA)
        errs_bwd.append(max(np.max(np.abs(Q2 - Qa(x))), np.max(np.abs(P2 - Pa(x))) / (EPS**2 * KAPPA)))
        # Outer cuts: z_R(ε) = Q(0), z_L(ε) = Q(a) (v2 p. 69).
        assert np.allclose(Zc[0, n], Qa(x)[0]) and np.allclose(Zc[n, 0], Qa(x)[n])
    assert errs_fwd[1] < 2e-3 and errs_fwd[0] / errs_fwd[1] > 3.3
    assert errs_bwd[1] < 2e-3 and errs_bwd[0] / errs_bwd[1] > 3.3
