"""Audit 20, Part I (C01): closedness of (A.14) and the momentum shift of App. A.4 (v2 pp. 64, 70).

A.4 keeps the outer cuts at v_j = ε while x = (K, Y) varies and subtracts closed forms from (A.14).
(A.14) is closed only for outer cuts at fixed physical area; Audit 05 found the fixed-fraction defect
(b³/2) DA for v1. Here the same defect is measured on a two-polarization H² family, and the momentum
shift is computed from the paper's own geodesic homotopy and compared with a closed form F. Since
(A.16) has δλ ∧ δK with K = 2ρ (16πG_N = 1), the angle conjugate to K shifts by F/2.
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
        # Rim term R = (ε³/2) δρ ∧ α with α = g(ż, δz)|_ε, so dR = -(ε³/2) δρ ∧ dα. Predicted defect:
        # dΩ_literal = -dR = +(ε³/2) (dα)_{12} on (ρ, c1, c2), with (dα)_{12} = g(∇_v ∂_1 z, ∂_2 z) - (1 <-> 2).
        pred = 0.5 * eps**3 * float((hyp.inner(z[..., 0], dvar[0], var[1]) - hyp.inner(z[..., 0], dvar[1], var[0]))[0])
        assert abs(pred) > 3e-2                               # 0.065 at ε = 0.45, 0.115 at ε = 0.6
        assert abs(area) < 1e-7                               # fixed physical area: closed
        assert abs(fixed_v - pred) < 1e-6 * abs(pred)         # A.4's cut v = ε: dΩ_literal = -dR ≠ 0
        assert abs((completed - fixed_v) + pred) < 1e-6 * abs(pred)   # dR itself, from the code: -pred
        assert abs(completed) < 1e-7                          # d(Ω_literal + R) = 0
        # The (A.14) corner term must sit at S: without it even the fixed-area form is not closed.
        assert abs(d("area", corner=False)) > 1e-3
    # Flat profile z = (a(1-v) + b(1-v)², 0) on (ρ, a, b): z² = 0 makes g flat along it and z(1) = 0
    # removes the corner term. At ε = 1/2, (dα)_{ab} = (1-ε)² = 1/4, so dΩ_literal = +1/64 and dR = -1/64.
    def flat(v, c):
        u = 1 - v
        return np.stack([c[0] * u + c[1] * u * u, 0 * u], -1)

    xf = np.array([1.3, 0.8, -0.6])
    lit, rimmed = (nf.exterior_derivative_3(
        lambda x: nf.a14_k_sector(flat, x[0], x[1:], 0.5, "v", rim, rho_ref=xf[0]), xf) for rim in (False, True))
    assert abs(lit - 1 / 64) < 1e-8 and abs((rimmed - lit) + 1 / 64) < 1e-8 and abs(rimmed) < 1e-8
    u_, e_ = sp.symbols("u epsilon", positive=True)       # u = 1 - v, so ∇_v = -d/du on this flat line
    za, zb = u_, u_**2                                    # ∂_a z¹, ∂_b z¹
    d_alpha = -sp.diff(za, u_) * zb + sp.diff(zb, u_) * za
    assert sp.simplify(d_alpha - u_**2) == 0
    assert (e_**3 / 2 * d_alpha).subs({u_: 1 - e_}).subs(e_, sp.Rational(1, 2)) == sp.Rational(1, 64)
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
    assert abs(hom - closed) < 2e-5 * abs(closed)             # F = S_on-shell + J_+
    assert abs(literal - closed) > 5e-3 * abs(closed)         # literal (A.14) at v = ε gives another F
    # Path independence: once R is closed any contraction gives the same F, so the geodesic of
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

    # δF ∧ δρ = R also along a second direction c (amplitude of z_L), where only the rim-completed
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

    # Two-branch normalisation. Each branch of (A.14) carries ε0 δλ ∧ δ(ϱ_S²)/(16πG_N), and their sum is the
    # single δλ ∧ δK of (A.16) with K = ϱ_S²/(8πG_N). The remainder is (1/16πG_N) δF ∧ δ(ϱ_S²) = ½ δF ∧ δK,
    # so the momentum conjugate to ρ shifts by F while the angle conjugate to K shifts by F/2 (λ - γ + F/2
    # with (A.28)). Exact coefficients, for any G_N:
    G, rho = sp.symbols("G rho", positive=True)
    lam_coeff = sum(1 / (16 * sp.pi * G) for _ in ("L", "R"))        # δλ ∧ δ(ϱ_S²), summed over j = L, R
    K_of_rho = rho / (8 * sp.pi * G)                                    # K as a function of ρ = ϱ_S²
    assert sp.simplify(lam_coeff - sp.diff(K_of_rho, rho)) == 0         # = δλ ∧ δK
    assert sp.simplify(1 / (16 * sp.pi * G) - sp.diff(K_of_rho, rho) / 2) == 0   # δF∧δρ/(16πG) = ½ δF∧δK
    # Numerically, with 16πG_N = 1: the (λ, ρ, c) block of Ω - ∫δP∧δQ has Ω(∂_λ, ∂_ρ) = 2 and
    # Ω(∂_c, ∂_ρ) = R(∂_c, ∂_ρ) as measured above. In coordinates (ψ = λ + s F, K = 2ρ, c) the
    # δc ∧ δK cross-term vanishes only for s = 1/2.
    block = np.zeros((3, 3))
    block[0, 1], block[2, 1] = 2.0, r_completed
    block -= block.T
    for s, decoupled in ((0.5, True), (1.0, False)):
        frame = np.array([[1.0, 0.0, -s * dA], [0.0, 0.5, 0.0], [0.0, 0.0, 1.0]])   # columns ∂_ψ, ∂_K, ∂_c
        new = frame.T @ block @ frame
        assert abs(new[0, 1] - 1.0) < 1e-12                             # δψ ∧ δK with unit weight
        if decoupled:
            assert abs(new[2, 1]) < 1e-4 * abs(dA)
        else:
            assert abs(new[2, 1] + 0.5 * dA) < 1e-4 * abs(dA)          # λ + F leaves -½ ∂_c F δc ∧ δK
