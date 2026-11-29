"""Audit 06: first-principles checks of the one-loop logarithm in Sec. 5.3 of arXiv:2611.34924v1.

Target claim: C09 (Sec. 5.3, pp. 45-49; Eqs. 5.58, 5.61, 5.63, 5.65-5.69).  Task: T07.

Every number that enters Eqs. (5.67c)-(5.69) is recomputed here from a metric, a curvature
tensor, or an explicit integral.  None of 53/45, 106/45, 257/302 or 212/45 is typed in as an
input; they appear only as expected values in the test assertions.

What is imported rather than derived (see PROOF.md for the full scope statement):
  * the universal Seeley-DeWitt / Gilkey coefficient formula for a Laplace-type operator
    (validated here against two exact spectra on the unit four-sphere);
  * the de Donder-gauge graviton / vector-ghost operators on a Ricci-flat background;
  * the squashed-cone prescription of Ref. [73] beyond first order in (1 - n);
  * Sen's zero-mode analysis (arXiv:1205.0971v2) for the absolute fixed-J3 coefficient.

Sections
  A. Generic curvature from a metric (SymPy).
  B. Euclidean Schwarzschild: Ricci-flatness, Kretschmann scalar, smoothness period, Euler number.
  C. Gauss-Bonnet with an opening angle 2*pi*n: exact total derivative and the corner term
     (the mechanism behind Eqs. 5.67a-c).
  D. Gauss identity Eq. (5.67b) on spherical cuts of Schwarzschild (ingoing Eddington-Finkelstein).
  E. Heat-kernel b4 traces on explicit bundles (graviton, ghost, scalar, Maxwell, Dirac),
     on Schwarzschild and on random exact Ricci-flat (Weyl) curvature tensors.
  F. Spectral validation of the b4 formula on S^4 (exact zeta(0) via Hurwitz zeta).
  G. Assembly of Eq. (5.67c) and comparison with the smooth Euclidean bulk integral.
  H. Clock power counting Eqs. (5.56)-(5.58), (5.61), (5.63), (5.65), (5.66), (5.68), (5.69).
  I. Ensemble shifts from the Kerr entropy (fixed J3 vs summed J3 vs singlets).
"""

from __future__ import annotations

import itertools
import random
from fractions import Fraction

import mpmath
import sympy as sp

# ---------------------------------------------------------------------------
# A. Generic curvature
# ---------------------------------------------------------------------------


def christoffel(g: sp.Matrix, coords: list) -> list:
    """Gamma[a][b][c] = Gamma^a_{bc} for metric g in coordinates coords."""
    n = len(coords)
    gi = g.inv()
    return [
        [
            [
                sp.simplify(
                    sum(
                        gi[a, d] * (sp.diff(g[d, b], coords[c]) + sp.diff(g[d, c], coords[b]) - sp.diff(g[b, c], coords[d]))
                        for d in range(n)
                    )
                    / 2
                )
                for c in range(n)
            ]
            for b in range(n)
        ]
        for a in range(n)
    ]


def riemann_up(g: sp.Matrix, coords: list) -> tuple:
    """Return (Gamma, R) with R[a][b][c][d] = R^a_{bcd} (MTW sign: unit sphere has R > 0)."""
    n = len(coords)
    gam = christoffel(g, coords)
    rie = [[[[sp.Integer(0)] * n for _ in range(n)] for _ in range(n)] for _ in range(n)]
    for a, b, c, d in itertools.product(range(n), repeat=4):
        if c >= d:
            continue
        val = (
            sp.diff(gam[a][d][b], coords[c])
            - sp.diff(gam[a][c][b], coords[d])
            + sum(gam[a][c][e] * gam[e][d][b] - gam[a][d][e] * gam[e][c][b] for e in range(n))
        )
        val = sp.simplify(val)
        rie[a][b][c][d] = val
        rie[a][b][d][c] = -val
    return gam, rie


def curvature_invariants(g: sp.Matrix, coords: list) -> dict:
    """Riemann (all-lower), Ricci, scalar, Riem^2, Ric^2 and the Euler density for a metric."""
    n = len(coords)
    gi = g.inv()
    _, rup = riemann_up(g, coords)
    rlow = [[[[sp.simplify(sum(g[a, e] * rup[e][b][c][d] for e in range(n))) for d in range(n)] for c in range(n)] for b in range(n)] for a in range(n)]
    ric = sp.Matrix(n, n, lambda b, d: sp.simplify(sum(rup[a][b][a][d] for a in range(n))))
    rs = sp.simplify(sum(gi[a, b] * ric[a, b] for a in range(n) for b in range(n)))
    diag = all(gi[a, b] == 0 for a in range(n) for b in range(n) if a != b)
    if diag:
        riem2 = sum(
            rlow[a][b][c][d] ** 2 * gi[a, a] * gi[b, b] * gi[c, c] * gi[d, d]
            for a, b, c, d in itertools.product(range(n), repeat=4)
        )
    else:
        rupall = [[[[sum(gi[b, f] * gi[c, h] * gi[d, k] * rup[a][f][h][k] for f in range(n) for h in range(n) for k in range(n)) for d in range(n)] for c in range(n)] for b in range(n)] for a in range(n)]
        riem2 = sum(rlow[a][b][c][d] * rupall[a][b][c][d] for a, b, c, d in itertools.product(range(n), repeat=4))
    riem2 = sp.simplify(riem2)
    ric2 = sp.simplify(sum(ric[a, b] * ric[c, d] * gi[a, c] * gi[b, d] for a, b, c, d in itertools.product(range(n), repeat=4)))
    return {
        "riemann_up": rup,
        "riemann_low": rlow,
        "ricci": ric,
        "scalar": rs,
        "riem2": riem2,
        "ric2": ric2,
        "euler_density": sp.simplify(riem2 - 4 * ric2 + rs**2),
    }


def scalar_curvature_2d(q: sp.Matrix, coords: list) -> sp.Expr:
    """Ricci scalar of a two-dimensional metric."""
    gi = q.inv()
    _, rup = riemann_up(q, coords)
    ric = sp.Matrix(2, 2, lambda b, d: sum(rup[a][b][a][d] for a in range(2)))
    return sp.simplify(sum(gi[a, b] * ric[a, b] for a in range(2) for b in range(2)))


# ---------------------------------------------------------------------------
# B. Euclidean Schwarzschild
# ---------------------------------------------------------------------------

M, r, tau, th, ph = sp.symbols("M r tau theta phi", positive=True)
n_angle = sp.symbols("n", positive=True)


def verify_euclidean_schwarzschild_euler() -> dict:
    """Ricci-flatness, Kretschmann 48 M^2/r^6, smooth period 8 pi M, and chi = (1/32pi^2) int E4 = 2 n.

    The thermal circle is taken with period n * beta_smooth; n = 1 is the smooth Euclidean black
    hole, and n != 1 has an opening angle 2 pi n at the horizon (the integral then excludes the tip).
    """
    f = 1 - 2 * M / r
    g = sp.diag(f, 1 / f, r**2, r**2 * sp.sin(th) ** 2)
    inv = curvature_invariants(g, [tau, r, th, ph])
    ricci_flat = all(sp.simplify(x) == 0 for x in inv["ricci"])
    kretschmann = sp.simplify(inv["riem2"])
    rh = sp.solve(sp.Eq(f, 0), r)[0]
    beta_smooth = sp.simplify(4 * sp.pi / sp.diff(f, r).subs(r, rh))
    sqrtg = r**2 * sp.sin(th)  # sqrt(f * 1/f) * r^2 sin(theta)
    integrand = sp.simplify(inv["euler_density"] * sqrtg)
    radial = sp.integrate(sp.integrate(integrand, (th, 0, sp.pi)), (r, rh, sp.oo))
    bulk = sp.simplify(radial * 2 * sp.pi * n_angle * beta_smooth)
    chi = sp.simplify(bulk / (32 * sp.pi**2))
    return {
        "ricci_flat": ricci_flat,
        "kretschmann": kretschmann,
        "horizon_radius": rh,
        "beta_smooth": beta_smooth,
        "bulk_riem2_integral": bulk,  # = int sqrt(g) Riem^2 = int sqrt(g) E4 (Ricci-flat)
        "chi_bulk": chi,
    }


# ---------------------------------------------------------------------------
# C. Gauss-Bonnet with an opening angle: exact total derivative
# ---------------------------------------------------------------------------

rho = sp.symbols("rho", positive=True)
Ffun = sp.Function("F")(rho)
Rfun = sp.Function("R")(rho)
kcurv = sp.symbols("k")


def _transverse(kval: int, theta) -> sp.Expr:
    return {1: sp.sin(theta), 0: theta, -1: sp.sinh(theta)}[kval]


def gauss_bonnet_potential(kval) -> sp.Expr:
    """W(rho) = -8 F'(rho) (k - R'(rho)^2), the claimed primitive of sqrt(g) E4 / s_k(theta)."""
    return -8 * sp.diff(Ffun, rho) * (kval - sp.diff(Rfun, rho) ** 2)


def verify_warped_gauss_bonnet(kvals=(1, 0, -1)) -> dict:
    """For ds^2 = drho^2 + F(rho)^2 dtau^2 + R(rho)^2 gamma_k (gamma_k of constant curvature k),
    check symbolically, for ARBITRARY functions F and R, that sqrt(g) E4 = s_k(theta) dW/drho.

    Consequently int E4 over tau in [0, 2 pi), the transverse space and rho in [0, inf) equals
    2 pi A_k [W(inf) - W(0)], which depends only on F'(0) at the tip (F' -> 0 at infinity).
    With tip data F(0) = 0, F'(0) = n (opening angle 2 pi n), R(0) = r_h, R'(0) = 0 the bulk
    integral is 16 pi k A_k n; a smoothed tip (F'(0) = 1) always gives 16 pi k A_k, so the
    distributional corner term is 16 pi k A_k (1 - n) = 8 pi (1 - n) int_S R[q] dA.
    """
    out = {}
    for kval in kvals:
        s_k = _transverse(kval, th)
        g = sp.diag(1, Ffun**2, Rfun**2, Rfun**2 * s_k**2)
        inv = curvature_invariants(g, [rho, tau, th, ph])
        density = sp.simplify(inv["euler_density"] * Ffun * Rfun**2)  # sqrt(g) / s_k(theta)
        w = gauss_bonnet_potential(kval)
        identity_ok = sp.simplify(sp.diff(w, rho) - density) == 0

        rh_sym, ak = sp.symbols("r_h A_k", positive=True)
        tip = {sp.Derivative(Ffun, rho): n_angle, sp.Derivative(Rfun, rho): 0}
        w_tip = w.subs(tip)
        w_inf = w.subs({sp.Derivative(Ffun, rho): 0})
        bulk_cone = sp.simplify(2 * sp.pi * ak * (w_inf - w_tip))
        bulk_smooth = sp.simplify(bulk_cone.subs(n_angle, 1))
        corner = sp.simplify(bulk_smooth - bulk_cone)

        # int_S R[q] dA for the cut S = {rho = 0}: induced metric r_h^2 gamma_k
        q = sp.diag(rh_sym**2, rh_sym**2 * s_k**2)
        rq = scalar_curvature_2d(q, [th, ph])
        int_rq = sp.simplify(rq * rh_sym**2 * ak)  # area element r_h^2 * (unit-area measure) integrated -> A_k r_h^2
        out[kval] = {
            "total_derivative_identity": identity_ok,
            "R_q": rq,
            "int_S_Rq": int_rq,
            "bulk_cone": bulk_cone,
            "corner_term": corner,
            "corner_matches_8pi_1mn_intRq": sp.simplify(corner - 8 * sp.pi * (1 - n_angle) * int_rq) == 0,
        }
    return out


def verify_schwarzschild_tip_data() -> dict:
    """Map Euclidean Schwarzschild with period n * 8 pi M to the warped form and evaluate W."""
    f = 1 - 2 * M / r
    beta = 8 * sp.pi * M * n_angle
    fprime_rho = beta * sp.diff(f, r) / (4 * sp.pi)  # dF/drho with F = (beta/2pi) sqrt(f), drho = dr/sqrt(f)
    rprime_rho_sq = f  # (dr/drho)^2
    w_of_r = -8 * fprime_rho * (1 - rprime_rho_sq)
    return {
        "Fprime_at_tip": sp.simplify(fprime_rho.subs(r, 2 * M)),
        "W_at_tip": sp.simplify(w_of_r.subs(r, 2 * M)),
        "W_at_infinity": sp.limit(w_of_r, r, sp.oo),
        "bulk_from_W": sp.simplify(2 * sp.pi * 4 * sp.pi * (sp.limit(w_of_r, r, sp.oo) - w_of_r.subs(r, 2 * M))),
    }


# ---------------------------------------------------------------------------
# D. Gauss identity Eq. (5.67b) on Schwarzschild cuts (ingoing Eddington-Finkelstein)
# ---------------------------------------------------------------------------

v = sp.symbols("v", real=True)


def verify_gauss_identity_567b() -> dict:
    """On the spherical cut {v = v0, r = r0} of Schwarzschild in ingoing EF coordinates with
    null normals l = d_v + (f/2) d_r and n = -d_r (l.n = -1), compute the null extrinsic
    curvatures from Christoffel symbols and check, identically in r,

        2 K^(l)_{AB} K^(n)AB - 2 R_{abcd} l^a n^b l^c n^d = R[q] + 2 Theta(l) Theta(n)   (5.67b)

    together with Theta(l) = 0 exactly at r = 2M (marginally trapped, Eq. 5.51) and
    int_S R[q] dA = 8 pi.
    """
    f = 1 - 2 * M / r
    coords = [v, r, th, ph]
    g = sp.Matrix([[-f, 1, 0, 0], [1, 0, 0, 0], [0, 0, r**2, 0], [0, 0, 0, r**2 * sp.sin(th) ** 2]])
    gam, rup = riemann_up(g, coords)
    ell = [sp.Integer(1), f / 2, 0, 0]
    nn = [sp.Integer(0), sp.Integer(-1), 0, 0]

    def lower(vec):
        return [sp.simplify(sum(g[a, b] * vec[b] for b in range(4))) for a in range(4)]

    ell_l, nn_l = lower(ell), lower(nn)
    dot = lambda x, y: sp.simplify(sum(g[a, b] * x[a] * y[b] for a in range(4) for b in range(4)))

    def ext_curv(vec_low):
        # K_AB = e_A^a e_B^b nabla_a k_b for tangent coordinate vectors e_theta, e_phi
        idx = [2, 3]
        return sp.Matrix(
            2,
            2,
            lambda i, j: sp.simplify(
                sp.diff(vec_low[idx[j]], coords[idx[i]]) - sum(gam[c][idx[i]][idx[j]] * vec_low[c] for c in range(4))
            ),
        )

    k_l, k_n = ext_curv(ell_l), ext_curv(nn_l)
    q = sp.diag(r**2, r**2 * sp.sin(th) ** 2)
    qi = q.inv()
    theta_l = sp.simplify(sum(qi[i, j] * k_l[i, j] for i in range(2) for j in range(2)))
    theta_n = sp.simplify(sum(qi[i, j] * k_n[i, j] for i in range(2) for j in range(2)))
    kk = sp.simplify(sum(qi[i, a] * qi[j, b] * k_l[i, j] * k_n[a, b] for i, j, a, b in itertools.product(range(2), repeat=4)))
    rlow = lambda a, b, c, d: sum(g[a, e] * rup[e][b][c][d] for e in range(4))
    r_lnln = sp.simplify(
        sum(rlow(a, b, c, d) * ell[a] * nn[b] * ell[c] * nn[d] for a, b, c, d in itertools.product(range(4), repeat=4))
    )
    rq = scalar_curvature_2d(q, [th, ph])
    lhs = 2 * kk - 2 * r_lnln
    rhs = rq + 2 * theta_l * theta_n
    int_rq = sp.integrate(sp.integrate(rq * r**2 * sp.sin(th), (th, 0, sp.pi)), (ph, 0, 2 * sp.pi))
    return {
        "l_dot_n": dot(ell, nn),
        "l_null": dot(ell, ell),
        "n_null": dot(nn, nn),
        "theta_l": theta_l,
        "theta_n": theta_n,
        "R_lnln": r_lnln,
        "R_q": rq,
        "identity_567b": sp.simplify(lhs - rhs) == 0,
        "theta_l_at_horizon": sp.simplify(theta_l.subs(r, 2 * M)),
        "theta_n_at_horizon": sp.simplify(theta_n.subs(r, 2 * M)),
        "theta_product_at_3M": sp.simplify((theta_l * theta_n).subs(r, 3 * M)),
        "int_S_Rq": sp.simplify(int_rq),
    }


# ---------------------------------------------------------------------------
# E. Heat-kernel b4 traces on explicit bundles (exact arithmetic)
# ---------------------------------------------------------------------------

DIM = 4
IDX = range(DIM)


def _zeros4():
    return [[[[Fraction(0)] * DIM for _ in IDX] for _ in IDX] for _ in IDX]


def riem_contract_sq(rt) -> Fraction:
    return sum(rt[a][b][c][d] ** 2 for a, b, c, d in itertools.product(IDX, repeat=4))


def ricci_of(rt):
    return [[sum(rt[a][b][a][d] for a in IDX) for d in IDX] for b in IDX]


def has_riemann_symmetries(rt) -> bool:
    for a, b, c, d in itertools.product(IDX, repeat=4):
        x = rt[a][b][c][d]
        if x != -rt[b][a][c][d] or x != -rt[a][b][d][c] or x != rt[c][d][a][b]:
            return False
        if rt[a][b][c][d] + rt[a][c][d][b] + rt[a][d][b][c] != 0:
            return False
    return True


def random_weyl_tensor(seed: int, span: int = 7):
    """Exact rational algebraic Weyl tensor in 4D Euclidean signature (10 free components).

    Start from a random integer symmetric matrix on bivectors, remove the totally antisymmetric
    part (algebraic Bianchi), then subtract all traces (Weyl projection).
    """
    rng = random.Random(seed)
    pairs = [(a, b) for a in IDX for b in IDX if a < b]
    bmat = {}
    for i, p in enumerate(pairs):
        for j, qq in enumerate(pairs):
            if j < i:
                continue
            val = Fraction(rng.randint(-span, span))
            bmat[(p, qq)] = val
            bmat[(qq, p)] = val
    rt = _zeros4()
    for (a, b), (c, d) in itertools.product(pairs, pairs):
        x = bmat[((a, b), (c, d))]
        rt[a][b][c][d] = x
        rt[b][a][c][d] = -x
        rt[a][b][d][c] = -x
        rt[b][a][d][c] = x
    # Bianchi: remove the eps_{abcd} component
    def eps(*p):
        return sp.LeviCivita(*p)
    s = sum(Fraction(int(eps(a, b, c, d))) * rt[a][b][c][d] for a, b, c, d in itertools.product(IDX, repeat=4))
    for a, b, c, d in itertools.product(IDX, repeat=4):
        rt[a][b][c][d] -= Fraction(int(eps(a, b, c, d))) * s / 24
    ric = ricci_of(rt)
    rsc = sum(ric[a][a] for a in IDX)
    dl = lambda i, j: Fraction(1 if i == j else 0)
    wt = _zeros4()
    for a, b, c, d in itertools.product(IDX, repeat=4):
        wt[a][b][c][d] = (
            rt[a][b][c][d]
            - Fraction(1, 2) * (dl(a, c) * ric[b][d] - dl(a, d) * ric[b][c] - dl(b, c) * ric[a][d] + dl(b, d) * ric[a][c])
            + rsc / 6 * (dl(a, c) * dl(b, d) - dl(a, d) * dl(b, c))
        )
    return wt


def schwarzschild_orthonormal_riemann(m_val: Fraction, r_val: Fraction):
    """Euclidean Schwarzschild Riemann tensor in the static orthonormal frame at radius r (theta = pi/2),
    obtained from the symbolic coordinate tensor of Section B (not typed in)."""
    f = 1 - 2 * M / r
    g = sp.diag(f, 1 / f, r**2, r**2 * sp.sin(th) ** 2)
    inv = curvature_invariants(g, [tau, r, th, ph])
    rl = inv["riemann_low"]
    subs = {M: sp.Rational(m_val.numerator, m_val.denominator), r: sp.Rational(r_val.numerator, r_val.denominator), th: sp.pi / 2}
    gdiag = [sp.simplify(g[i, i].subs(subs)) for i in IDX]
    rt = _zeros4()
    for a, b, c, d in itertools.product(IDX, repeat=4):
        val = sp.nsimplify(sp.simplify(rl[a][b][c][d].subs(subs)))
        if val == 0:
            continue
        # diagonal metric: hatted component = R_abcd / sqrt(g_aa g_bb g_cc g_dd); nonzero entries
        # have {a,b} = {c,d} so the square root is rational
        den = sp.sqrt(gdiag[a] * gdiag[b] * gdiag[c] * gdiag[d])
        hv = sp.Rational(sp.nsimplify(sp.simplify(val / den)))
        rt[a][b][c][d] = Fraction(int(hv.p), int(hv.q))
    return rt


# --- bundle representations -------------------------------------------------

def _mat_mul(x, y):
    n = len(x)
    return [[sum(x[i][k] * y[k][j] for k in range(n)) for j in range(n)] for i in range(n)]


def _trace(x):
    return sum(x[i][i] for i in range(len(x)))


def vector_bundle_ops(rt):
    """E = 0 (Ricci-flat ghost / Feynman-gauge Maxwell; Hodge E = -Ric in general),
    Omega_ij acting on vectors: (Omega_ij v)_a = R_{abij} v_b."""
    ric = ricci_of(rt)
    e_mat = [[-ric[a][b] for b in IDX] for a in IDX]
    omegas = {(i, j): [[rt[a][b][i][j] for b in IDX] for a in IDX] for i in IDX for j in IDX}
    return e_mat, omegas, DIM


SYM_BASIS = [(a, b) for a in IDX for b in IDX if a <= b]


def _sym_to_vec(h):
    return [h[a][b] for (a, b) in SYM_BASIS]


def _sym_from_basis(idx):
    a, b = SYM_BASIS[idx]
    h = [[Fraction(0)] * DIM for _ in IDX]
    h[a][b] = Fraction(1)
    h[b][a] = Fraction(1)
    return h


def _sym_operator_matrix(action):
    cols = [_sym_to_vec(action(_sym_from_basis(j))) for j in range(len(SYM_BASIS))]
    return [[cols[j][i] for j in range(len(SYM_BASIS))] for i in range(len(SYM_BASIS))]


def symmetric_tensor_bundle_ops(rt):
    """de Donder graviton on a Ricci-flat background: Delta h = -box h - 2 R_{acbd} h_cd,
    so E h_ab = 2 R_{acbd} h_cd; (Omega_ij h)_ab = R_{acij} h_cb + R_{bcij} h_ac."""
    e_mat = _sym_operator_matrix(
        lambda h: [[2 * sum(rt[a][c][b][d] * h[c][d] for c in IDX for d in IDX) for b in IDX] for a in IDX]
    )
    omegas = {}
    for i in IDX:
        for j in IDX:
            omegas[(i, j)] = _sym_operator_matrix(
                lambda h, i=i, j=j: [
                    [sum(rt[a][c][i][j] * h[c][b] + rt[b][c][i][j] * h[a][c] for c in IDX) for b in IDX] for a in IDX
                ]
            )
    return e_mat, omegas, len(SYM_BASIS)


def scalar_bundle_ops(rt):
    return [[Fraction(0)]], {(i, j): [[Fraction(0)]] for i in IDX for j in IDX}, 1


def dirac_bundle_trace_omega2(rt) -> sp.Expr:
    """tr Omega_ij Omega_ij for the Dirac spinor bundle, Omega_ij = (1/4) R_{abij} gamma_a gamma_b,
    with explicit Euclidean gamma matrices {gamma_a, gamma_b} = 2 delta_ab (exact, complex)."""
    s1 = sp.Matrix([[0, 1], [1, 0]])
    s2 = sp.Matrix([[0, -sp.I], [sp.I, 0]])
    s3 = sp.Matrix([[1, 0], [0, -1]])
    i2 = sp.eye(2)
    kron = sp.kronecker_product
    gam = [kron(s1, s1), kron(s1, s2), kron(s1, s3), kron(s2, i2)]
    for a in IDX:
        for b in IDX:
            assert gam[a] * gam[b] + gam[b] * gam[a] == 2 * (1 if a == b else 0) * sp.eye(4)
    tot = sp.Integer(0)
    for i in IDX:
        for j in IDX:
            om = sp.zeros(4, 4)
            for a in IDX:
                for b in IDX:
                    x = rt[a][b][i][j]
                    if x:
                        om += sp.Rational(x.numerator, x.denominator) / 4 * gam[a] * gam[b]
            tot += (om * om).trace()
    return sp.nsimplify(sp.simplify(tot))


def b4_local_times_360(rt, e_mat, omegas, dim_v, extra_tr_omega2=None) -> Fraction:
    """360 (4pi)^2 b4(x) for D = -(box + E), dropping total derivatives (box E, box R):

        60 R tr E + 180 tr E^2 + dim_V (5 R^2 - 2 Ric^2 + 2 Riem^2) + 30 tr Omega_ij Omega_ij
    (Gilkey; Vassilevich, Phys. Rept. 388 (2003) Eq. 4.28)."""
    ric = ricci_of(rt)
    rsc = sum(ric[a][a] for a in IDX)
    ric2 = sum(ric[a][b] ** 2 for a in IDX for b in IDX)
    riem2 = riem_contract_sq(rt)
    tr_e = _trace(e_mat)
    tr_e2 = _trace(_mat_mul(e_mat, e_mat))
    if extra_tr_omega2 is None:
        tr_om2 = sum(_trace(_mat_mul(omegas[(i, j)], omegas[(i, j)])) for i in IDX for j in IDX)
    else:
        tr_om2 = extra_tr_omega2
    return 60 * rsc * tr_e + 180 * tr_e2 + dim_v * (5 * rsc**2 - 2 * ric2 + 2 * riem2) + 30 * tr_om2


def field_coefficients(rt) -> dict:
    """Coefficient c with (4pi)^2 b4_total = (c/180) Riem^2 on a Ricci-flat curvature tensor rt,
    for each field's full one-loop combination (sign: log Z gains +ln(a) int b4 for each real
    bosonic Laplace operator, -1 for each real ghost scalar, x2 for complex vector ghosts, and the
    Dirac fermion enters as +(1/2) log det(Dslash^2) ... i.e. with a relative minus sign)."""
    riem2 = riem_contract_sq(rt)
    assert riem2 != 0
    unit = lambda val: Fraction(val) / (2 * riem2)  # (val/360) = (c/180) Riem^2
    sc = unit(b4_local_times_360(rt, *scalar_bundle_ops(rt)))
    vec = unit(b4_local_times_360(rt, *vector_bundle_ops(rt)))
    sym = unit(b4_local_times_360(rt, *symmetric_tensor_bundle_ops(rt)))
    tr_om2_dirac = dirac_bundle_trace_omega2(rt)
    tr_om2_dirac_frac = Fraction(int(sp.Rational(tr_om2_dirac).p), int(sp.Rational(tr_om2_dirac).q))
    dirac_sq = unit(
        b4_local_times_360(rt, [[Fraction(0)] * 4 for _ in range(4)], None, 4, extra_tr_omega2=tr_om2_dirac_frac)
    )
    return {
        "scalar": sc,
        "vector_operator": vec,
        "symmetric_tensor_operator": sym,
        "maxwell_with_ghosts": vec - 2 * sc,
        "graviton_with_ghosts": sym - 2 * vec,
        "graviton_without_ghosts": sym,
        "dirac_fermion": -dirac_sq,
        "riem2": riem2,
    }


# ---------------------------------------------------------------------------
# F. Spectral validation of the b4 formula on the unit S^4
# ---------------------------------------------------------------------------

nu = sp.symbols("nu")


def zeta0_exact(degeneracy_in_nu: sp.Expr, b_sq: sp.Rational, nu0: sp.Rational) -> sp.Rational:
    """zeta(0) for eigenvalues nu^2 - b^2 with polynomial degeneracy D(nu), nu = nu0, nu0 + 1, ...

    Binomial expansion and Hurwitz zeta: zeta(0) = sum_k c_k zeta_H(-k, nu0) + sum_{j>=1} b^{2j} c_{2j-1} / (2j).
    """
    poly = sp.Poly(sp.expand(degeneracy_in_nu), nu)
    coeffs = {mon[0]: c for mon, c in zip(poly.monoms(), poly.coeffs())}
    total = sp.Integer(0)
    for kdeg, c in coeffs.items():
        total += c * (-sp.bernoulli(kdeg + 1, nu0) / (kdeg + 1))
    for kdeg, c in coeffs.items():
        if kdeg % 2 == 1:
            j = (kdeg + 1) // 2
            total += c * b_sq**j / (2 * j)
    return sp.nsimplify(sp.simplify(total))


def unit_sphere_riemann():
    rt = _zeros4()
    for a, b, c, d in itertools.product(IDX, repeat=4):
        rt[a][b][c][d] = Fraction((1 if a == c and b == d else 0) - (1 if a == d and b == c else 0))
    return rt


def verify_s4_spectral_zeta() -> dict:
    """Compare exact spectral zeta(0) with (1/(4pi)^2) int b4 on the unit S^4 (volume 8 pi^2 / 3).

    scalar Laplacian: eigenvalues l(l+3) = nu^2 - 9/4 (nu = l + 3/2), D = nu (nu^2 - 1/4)/3, one zero mode.
    Hodge Laplacian on 1-forms (E = -Ric, Omega = Riemann): exact part = nonzero scalar spectrum;
    coexact part (l+1)(l+2) = nu^2 - 1/4 with D = nu (nu^2 - 9/4), l >= 1; no harmonic 1-forms.
    """
    rt = unit_sphere_riemann()
    vol_over_16pi2 = sp.Rational(1, 6)  # (8 pi^2/3) / (16 pi^2)
    b4_scalar = sp.Rational(b4_local_times_360(rt, *scalar_bundle_ops(rt))) / 360
    b4_oneform = sp.Rational(b4_local_times_360(rt, *vector_bundle_ops(rt))) / 360
    zeta_scalar_nonzero = zeta0_exact(nu * (nu**2 - sp.Rational(1, 4)) / 3, sp.Rational(9, 4), sp.Rational(5, 2))
    zeta_coexact = zeta0_exact(nu * (nu**2 - sp.Rational(9, 4)), sp.Rational(1, 4), sp.Rational(5, 2))
    return {
        "heat_kernel_scalar": b4_scalar * vol_over_16pi2,
        "spectral_scalar_plus_zero_mode": zeta_scalar_nonzero + 1,
        "heat_kernel_oneform": b4_oneform * vol_over_16pi2,
        "spectral_oneform": zeta_scalar_nonzero + zeta_coexact,
    }


# ---------------------------------------------------------------------------
# G. Assembly of Eq. (5.67c) and comparison with the smooth Euclidean bulk
# ---------------------------------------------------------------------------


def verify_567c_assembly(seeds=(1, 2, 3)) -> dict:
    """Assemble the coefficient of log s_b in Eq. (5.67c) from computed ingredients only:

        coeff = [(c_grav / 180) / (4 pi)^2] * [8 pi int_S R[q] dA] * (1/2)      (log s^{1/2})

    and compare with Sen's C_local = [(c_grav/180)/(4pi)^2] * int_{smooth E-Schw} Riem^2 (Eq. 2.22).
    """
    rt_s = schwarzschild_orthonormal_riemann(Fraction(1), Fraction(3))
    c_schw = field_coefficients(rt_s)["graviton_with_ghosts"]
    c_weyl = [field_coefficients(random_weyl_tensor(s))["graviton_with_ghosts"] for s in seeds]
    c = sp.Rational(c_schw.numerator, c_schw.denominator)
    density_coeff = c / 180 / (4 * sp.pi) ** 2  # multiplies Riem^2
    int_rq = verify_gauss_identity_567b()["int_S_Rq"]
    corner_coeff = sp.simplify(density_coeff * 8 * sp.pi * int_rq * sp.Rational(1, 2))
    bulk = verify_euclidean_schwarzschild_euler()["bulk_riem2_integral"].subs(n_angle, 1)
    c_local = sp.simplify(density_coeff * bulk)
    return {
        "c_grav_schwarzschild": c_schw,
        "c_grav_weyl_samples": c_weyl,
        "density_coeff_times_16pi2": sp.simplify(density_coeff * 16 * sp.pi**2),
        "coefficient_log_s_567c": corner_coeff,
        "C_local_smooth_bulk": c_local,
        "corner_equals_half_C_local": sp.simplify(corner_coeff - c_local / 2) == 0,
    }


# ---------------------------------------------------------------------------
# H. Clock power counting (Eqs. 5.56-5.58, 5.61, 5.63, 5.65, 5.66, 5.68, 5.69)
# ---------------------------------------------------------------------------


def verify_clock_power_counting(a_exp: sp.Expr | None = None) -> dict:
    """Given Tr(C_b^dag C_b) proportional to s^a (Eq. 5.67c) and the measure ds / (4 pi s)^{1/2} (Eq. 5.66),
    with the focusing cutoff s <= s_* = kappa l^2 (footnote 24), derive q and all downstream coefficients.
    """
    s, ell, kap, aa, lp = sp.symbols("s ell kappa a ellp", positive=True)
    a_sym = aa if a_exp is None else a_exp

    def tidy(expr):
        return sp.simplify(sp.powsimp(sp.expand_power_base(sp.powdenest(expr, force=True), force=True), force=True))

    def integ(expr, var, lo, hi):
        # antiderivative + boundary values (definite integration with a symbolic exponent trips
        # SymPy's Meijer-G path); every integrand here is a positive power, so F(0+) = 0.
        prim = sp.integrate(sp.powsimp(sp.expand_power_base(expr, force=True), force=True), var)
        assert not prim.has(sp.Integral) and not prim.has(sp.Piecewise)
        lower_val = sp.limit(prim, var, lo, "+") if lo == 0 else prim.subs(var, lo)
        return tidy(prim.subs(var, hi) - lower_val)

    dens = s ** (a_sym - sp.Rational(1, 2))  # Eq. (5.66) measure times Tr(C_b^dag C_b) ~ s^a
    smax = kap * ell**2  # focusing cutoff s_* proportional to l^2 (footnote 24)
    z_of_l = integ(dens, s, 0, smax)
    p = tidy(ell * sp.diff(sp.log(z_of_l), ell))  # d log Z / d log l
    qs = sp.symbols("q")
    # (5.57b): (1/l) int_0^l Z(l') dl' = (1 - q) Z(l)
    avg = integ(z_of_l.subs(ell, lp), lp, 0, ell) / ell
    q_val = sp.solve(sp.Eq(tidy(avg / z_of_l), 1 - qs), qs)[0]
    coeff_565 = sp.simplify(q_val / (2 * (1 - q_val)))
    # (5.58): log Z = [q/(1-q)] log l  must reproduce p
    eq_558_ok = sp.simplify(q_val / (1 - q_val) - p) == 0
    # (5.63): Pr(s <= x s_*) = x^{q/(2(1-q))}
    xs = sp.symbols("x", positive=True)
    cdf = tidy(integ(dens, s, 0, xs * smax) / z_of_l)
    eq_563_ok = sp.simplify(cdf - xs**coeff_565) == 0
    mean_ratio = tidy(integ(s * dens, s, 0, smax) / z_of_l / smax)
    # footnote 23 / (5.61): q = 2 x^2 / (1 + x^2) with x^2 = <s>/s_* (from 5.59 and fn. 24)
    q_561 = sp.simplify(2 * mean_ratio / (1 + mean_ratio))
    eq_561_consistent = sp.simplify(q_561 - q_val) == 0
    # (5.69): s = c M^2  =>  ds / s^{1/2} = 2 sqrt(c) dM ; density per unit mass ~ s^{1/2} * s^{a-1/2}
    cm, mm = sp.symbols("c_M M_mass", positive=True)
    s_of_m = cm * mm**2
    jac = sp.simplify(sp.diff(s_of_m, mm) / sp.sqrt(s_of_m))  # ds/dM / s^{1/2}
    measure_is_jacobian = sp.simplify(jac.diff(mm)) == 0  # constant: the 5.66 measure IS dM up to a constant
    per_mass_density = sp.simplify(dens * sp.diff(s_of_m, mm)).subs(s, s_of_m)
    fixed_mass_coeff = sp.simplify(sp.diff(sp.log(per_mass_density), mm) * s_of_m / sp.diff(s_of_m, mm))
    return {
        "p_dlogZ_dlogl": p,
        "q": sp.simplify(q_val),
        "eq_558_consistent": eq_558_ok,
        "coeff_565": coeff_565,
        "eq_563_consistent": eq_563_ok,
        "mean_s_over_s_star": mean_ratio,
        "q_from_561": q_561,
        "eq_561_consistent": eq_561_consistent,
        "measure_equals_mass_jacobian": measure_is_jacobian,
        "fixed_mass_coeff_log_s": sp.simplify(fixed_mass_coeff),
        "fixed_mass_minus_565": sp.simplify(fixed_mass_coeff - coeff_565),
    }


def clock_ratio_bounds(x_sq: sp.Rational, q: sp.Rational) -> dict:
    """Eq. (5.54b)-(5.54c): x^2 <= q <= x with x = (1 - eps) r_h / l(D)."""
    x = sp.sqrt(x_sq)
    return {"lower_ok": bool(x_sq <= q), "upper_ok": bool(q <= x), "q_from_561": sp.simplify(2 * x_sq / (1 + x_sq))}


# ---------------------------------------------------------------------------
# I. Ensemble shifts from the Kerr entropy
# ---------------------------------------------------------------------------


def kerr_entropy(m, j):
    """S_BH(M, J) = 2 pi (M^2 + sqrt(M^4 - J^2)) in G = hbar = c = 1 units."""
    return 2 * mpmath.pi * (m**2 + mpmath.sqrt(m**4 - j**2))


def ensemble_log_slopes(masses=(16, 32, 64, 128), dps=40) -> dict:
    """Numerically sum exp[S_BH(M, J3) - S_BH(M, 0)] over integer J3 (|J3| <= M^2) and the singlet
    count n(J3=0) - n(J3=1), and return d log(.)/d log M between consecutive masses.

    Size parameter a is proportional to M, so these slopes are the shifts in units of ln a between
    Sen's fixed-J3 ensemble and (i) the J3-summed ('mixed') ensemble, (ii) the singlet ensemble.
    """
    with mpmath.workdps(dps):
        logs_mixed, logs_singlet = [], []
        for m in masses:
            m = mpmath.mpf(m)
            s0 = kerr_entropy(m, 0)
            jmax = int(m**2)
            tot = mpmath.mpf(1)
            for j in range(1, jmax + 1):
                term = mpmath.e ** (kerr_entropy(m, j) - s0)
                tot += 2 * term
                if term < mpmath.mpf(10) ** (-dps):
                    break
            logs_mixed.append(mpmath.log(tot))
            logs_singlet.append(mpmath.log(1 - mpmath.e ** (kerr_entropy(m, 1) - s0)))
        lm = [mpmath.log(mpmath.mpf(x)) for x in masses]
        slope = lambda ys: [float((ys[i + 1] - ys[i]) / (lm[i + 1] - lm[i])) for i in range(len(ys) - 1)]
        return {"mixed_minus_fixed_J3": slope(logs_mixed), "singlet_minus_fixed_J3": slope(logs_singlet)}


def sen_ensemble_coefficients(c_local: sp.Rational, dim: int = 4, n_vectors: int = 0) -> dict:
    """Transcription (NOT a derivation) of Sen arXiv:1205.0971v2 Eqs. (1.1), (1.4), (1.5): coefficient of ln a."""
    n_c = (dim - 1) // 2
    n_r = (dim - 1) * (dim - 2) // 2
    half = sp.Rational(1, 2)
    return {
        "fixed_J3": c_local - half * (dim - 4) - half * (dim - 2) * n_c - half * (dim - 4) * n_vectors,
        "mixed": c_local - half * (dim - 4) - half * (dim - 4) * n_vectors,
        "singlet": c_local - half * (dim - 4) - half * (dim - 2) * n_r - half * (dim - 4) * n_vectors,
    }
