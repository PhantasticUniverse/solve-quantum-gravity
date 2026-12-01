"""Audit 20, Part I (C01): closedness of (A.14) and the momentum shift of App. A.4 (v2 pp. 64, 70).

A.4 keeps the outer cuts at v_j = ε while x = (K, Y) varies and subtracts closed forms from (A.14).
(A.14) is closed only for outer cuts at fixed physical area; Audit 05 found the fixed-fraction defect
(b³/2) DA for v1. Here the same defect is measured on a two-polarization H² family, and the momentum
shift is computed from the paper's own geodesic homotopy and compared with a closed form.
"""

import numpy as np
import sympy as sp

import hyperbolic as hyp
import null_forms as nf
import triangle as tr


def _branch(v, c):
    """One branch; z(1) moves with c so that the corner term of (A.14) is exercised."""
    u = 1 - v
    return np.stack([0.2 + 0.3 * c[1] + c[0] * u * u + 0.3 * np.sin(2 * u) + 0.5 * c[1] * u**3,
                     -0.1 + 0.4 * c[0] * c[1] + c[1] * np.sin(1.5 * u) + 0.6 * u * c[0]], -1)


def test_a14_closure_depends_on_the_outer_cut_law():
    x0 = np.array([1.3, 0.7, -0.5])          # (ρ = ϱ_S², c1, c2), 16πG_N = 1
    for eps in (0.45, 0.6):
        def d(law, rim=False, corner=True):
            return nf.exterior_derivative_3(
                lambda x: nf.a14_k_sector(_branch, x[0], x[1:], eps, law, rim, rho_ref=x0[0], corner_term=corner), x0)

        area, fixed_v, completed = d("area"), d("v"), d("v", rim=True)
        z, _, _, var, dvar = nf.jets(_branch, np.array([eps]), x0[1:])
        # Predicted defect at v = ε: d[(ε³/2) δρ ∧ g(ż, δz)] restricted to (ρ, c1, c2).
        pred = 0.5 * eps**3 * float((hyp.inner(z[..., 0], dvar[0], var[1]) - hyp.inner(z[..., 0], dvar[1], var[0]))[0])
        assert abs(pred) > 5e-3                               # 9.4e-3 at ε = 0.45
        assert abs(area) < 1e-7                               # fixed physical area: closed
        assert abs(fixed_v - pred) < 1e-6 * abs(pred)         # A.4's cut v = ε: not closed
        assert abs(completed) < 1e-7                          # rim term restores closure
        # The (A.14) corner term must sit at S: without it even the fixed-area form is not closed.
        assert abs(d("area", corner=False)) > 1e-3
    # Normalisation of the rim term: (1/16πG)(ε³/2) δ(ϱ_S²) = (ε³/4) δK with K = ϱ_S²/(8πG) (S05 F15).
    G, e, rho = sp.symbols("G epsilon rho", positive=True)
    assert sp.simplify((e**3 / 2) * rho / (16 * sp.pi * G) - (e**3 / 4) * rho / (8 * sp.pi * G)) == 0


EPS_PROBE = 0.35


def _two_branch():
    z_star = np.array([0.3, -0.2])

    def zL(v):
        u = 1 - v
        return np.stack([0.3 + 1.1 * np.sin(2.5 * u) + 0.4 * u * u, -0.2 + 0.9 * u * np.cos(2 * v) - 0.7 * u * u], -1)

    def zR(v):
        u = 1 - v
        return np.stack([0.3 - 0.8 * u - 0.7 * u**3, -0.2 + 1.1 * np.sin(u) * np.exp(v)], -1)

    return zL, zR, z_star


def test_geodesic_homotopy_shift_equals_action_plus_shear_moment():
    eps = 0.35
    zL, zR, z_star = _two_branch()
    closed = tr.richardson(nf.shift_closed_form(zL, zR, eps, 128), nf.shift_closed_form(zL, zR, eps, 256))
    hom = tr.richardson(nf.homotopy_shift(zL, zR, z_star, eps, 128), nf.homotopy_shift(zL, zR, z_star, eps, 256))
    literal = tr.richardson(nf.homotopy_shift(zL, zR, z_star, eps, 128, rim=False),
                            nf.homotopy_shift(zL, zR, z_star, eps, 256, rim=False))
    chord = tr.richardson(nf.homotopy_shift(zL, zR, z_star, eps, 128, kind="chord"),
                          nf.homotopy_shift(zL, zR, z_star, eps, 256, kind="chord"))
    jp = nf.j_plus(lambda v, s: zL(v), [0], eps) + nf.j_plus(lambda v, s: zR(v), [0], eps)
    assert abs(closed - jp) > 0.05 and jp > 1.0              # both pieces are present
    assert abs(hom - closed) < 2e-5 * abs(closed)             # A = S_on-shell + J_+
    assert abs(literal - closed) > 5e-3 * abs(closed)         # literal (A.14) at v = ε gives another A
    # Path independence: once R is closed any contraction gives the same A, so the geodesic of
    # (4.15c) is a convenient choice, not an essential one. The two paths really differ:
    assert abs(chord - closed) < 2e-5 * abs(closed)
    v = np.linspace(EPS_PROBE, 1, 7)
    gpath, cpath = nf.profile_path(zL, z_star), nf.profile_path(zL, z_star, "chord")
    assert np.max(np.abs(gpath(v, [0.5]) - cpath(v, [0.5]))) > 0.03     # measured 0.043
    # The geodesic itself: d(z_*, z_t) = t d(z_*, z) and d(z_t, z) = (1 - t) d(z_*, z).
    zv = zL(v)
    zs = np.broadcast_to(z_star, zv.shape)
    # (arccosh(1 + δ) has √δ conditioning: at v = 1, where z = z_*, distances are accurate to ~1e-8.)
    for t in (0.2, 0.5, 0.9):
        zt = hyp.geodesic(zs, zv, np.full(len(v), t))
        assert np.allclose(hyp.distance(zs, zt), t * hyp.distance(zs, zv), atol=1e-7)
        assert np.allclose(hyp.distance(zt, zv), (1 - t) * hyp.distance(zs, zv), atol=1e-7)

    # δA ∧ δρ = R also along a second direction c (amplitude of z_L), where only the rim-completed
    # form agrees; the literal remainder differs by -(ε³/2) g(ż, ∂_c z) at v = ε.
    def zLc(v, c):
        u = 1 - v
        return np.stack([0.3 + c[0] * np.sin(2.5 * u) + 0.4 * u * u, -0.2 + 0.9 * u * np.cos(2 * v) - 0.7 * u * u], -1)

    c0, dc = 1.1, 1e-4
    dA = tr.richardson(*[(nf.shift_closed_form(lambda v: zLc(v, [c0 + dc]), zR, eps, n)
                          - nf.shift_closed_form(lambda v: zLc(v, [c0 - dc]), zR, eps, n)) / (2 * dc) for n in (128, 256)])

    def R(n, rim):
        h = (1 - eps) / n
        v = 1 - np.arange(n + 1) * h
        Qs = [tr.hypotenuse(tr.solve_forward(zLc(v, [c]), zR(v), eps), eps, 1.0)[0] for c in (c0 - dc, c0 + dc)]
        _, Phat, _, _ = tr.hypotenuse(tr.solve_forward(zLc(v, [c0]), zR(v), eps), eps, 1.0)
        flux = tr.trapezoid(np.sum(Phat * (Qs[1] - Qs[0]) / (2 * dc), axis=-1), h)
        return nf.a14_k_sector(zLc, 1.0, [c0], eps, "v", rim)[1, 0] + flux

    r_completed = tr.richardson(R(128, True), R(256, True))
    r_literal = tr.richardson(R(128, False), R(256, False))
    z, zd, _, var, _ = nf.jets(zLc, np.array([eps]), np.array([c0]))
    rim_piece = -0.5 * eps**3 * float(hyp.inner(z[..., 0], zd, var[0])[0])
    assert abs(rim_piece) > 1e-3
    assert abs(r_completed - dA) < 1e-4 * abs(dA)
    assert abs((r_completed - r_literal) - rim_piece) < 1e-9
