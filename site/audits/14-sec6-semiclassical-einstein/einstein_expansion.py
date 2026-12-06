"""Second-order expansion of the full Einstein tensor E_ab = G_ab + Lambda g_ab (Eq. 3.5 / 6.4 of
arXiv:2611.34924v1), for Eqs. (6.11), (6.12), (6.13) and (6.15) on p. 53-54.

Every quantity is carried as a jet [A0, A1, A2] in the perturbation parameters a_I of
g = g0 + sum_I a_I h_I, where A1 is linear and A2 quadratic in a.  Products truncate at second
order, and the inverse metric is the exact second-order jet g0^-1 - g0^-1 H g0^-1 + g0^-1 H g0^-1 H g0^-1.
The jets of g^-1, the Christoffel symbols, the Ricci tensor and E are therefore the exact first and
second derivatives of the full nonlinear expressions at a = 0.  No perturbative formula for E1 or E2
is assumed.  With the paper's convention (6.11), E[g0 + eps h] = eps E1[h] + eps^2 E2[h, h], so

    E1[h_I] = d/da_I (A1),    E2[h_I, h_J] = (1/2) d^2/(da_I da_J) (A2)   (symmetric bilinear form).
"""

from __future__ import annotations

import functools

import sympy as sp

T, XC, YC, ZC = sp.symbols("t x y z", real=True)
MINK_COORDS = (T, XC, YC, ZC)
R, TH = sp.symbols("r theta", positive=True)
KOTTLER_COORDS = (T, R, TH, sp.Symbol("varphi", real=True))
MASS, LAMBDA, SHIFT = sp.symbols("M Lambda s", real=True)

DIM = 4


def _zero():
    return [sp.Integer(0), sp.Integer(0), sp.Integer(0)]


def jet_add(a, b):
    return [a[0] + b[0], a[1] + b[1], a[2] + b[2]]


def jet_scale(c, a):
    return [c * a[0], c * a[1], c * a[2]]


def jet_mul(a, b, simp, max_order=2):
    second = simp(a[0] * b[2] + a[1] * b[1] + a[2] * b[0]) if max_order >= 2 else sp.Integer(0)
    return [simp(a[0] * b[0]), simp(a[0] * b[1] + a[1] * b[0]), second]


def jet_diff(a, x, simp):
    return [simp(sp.diff(a[0], x)), simp(sp.diff(a[1], x)), simp(sp.diff(a[2], x))]


def metric_jets(g0, perts, params, simp):
    H = sp.zeros(DIM, DIM)
    for p, h in zip(params, perts):
        H += p * h
    g0inv = g0.inv().applyfunc(simp)
    first = (-g0inv * H * g0inv).applyfunc(simp)
    second = (g0inv * H * g0inv * H * g0inv).applyfunc(simp)
    g = [[[g0[i, j], H[i, j], sp.Integer(0)] for j in range(DIM)] for i in range(DIM)]
    ginv = [[[g0inv[i, j], first[i, j], second[i, j]] for j in range(DIM)] for i in range(DIM)]
    return g, ginv


def christoffel_jets(g, ginv, coords, simp, max_order=2):
    dg = [[[jet_diff(g[i][j], coords[k], simp) for k in range(DIM)] for j in range(DIM)] for i in range(DIM)]
    gam = [[[None] * DIM for _ in range(DIM)] for _ in range(DIM)]
    for a in range(DIM):
        for b in range(DIM):
            for c in range(b, DIM):
                acc = _zero()
                for d in range(DIM):
                    if all(v == 0 for v in ginv[a][d]):
                        continue
                    comb = [dg[d][c][b][o] + dg[d][b][c][o] - dg[b][c][d][o] for o in range(3)]
                    if all(v == 0 for v in comb):
                        continue
                    acc = jet_add(acc, jet_mul(ginv[a][d], comb, simp, max_order))
                acc = [simp(v / 2) for v in acc]
                gam[a][b][c] = acc
                gam[a][c][b] = acc
    return gam


def ricci_jets(gam, coords, simp, max_order=2):
    ric = [[None] * DIM for _ in range(DIM)]
    for b in range(DIM):
        for c in range(b, DIM):
            acc = _zero()
            for a in range(DIM):
                acc = jet_add(acc, jet_diff(gam[a][b][c], coords[a], simp))
                acc = jet_add(acc, jet_scale(-1, jet_diff(gam[a][b][a], coords[c], simp)))
                for d in range(DIM):
                    acc = jet_add(acc, jet_mul(gam[a][a][d], gam[d][b][c], simp, max_order))
                    acc = jet_add(acc, jet_scale(-1, jet_mul(gam[a][c][d], gam[d][b][a], simp, max_order)))
            acc = [simp(v) for v in acc]
            ric[b][c] = acc
            ric[c][b] = acc
    return ric


def einstein_jets(g0, perts, params, coords, lam=0, simp=sp.expand, max_order=2):
    """Jets of E_ab = R_ab - (1/2) g_ab R + Lambda g_ab together with g, g^-1 and Gamma
    (``max_order = 1`` skips the second-order parts when only E1 is needed)."""
    g, ginv = metric_jets(g0, perts, params, simp)
    gam = christoffel_jets(g, ginv, coords, simp, max_order)
    ric = ricci_jets(gam, coords, simp, max_order)
    scal = _zero()
    for b in range(DIM):
        for c in range(DIM):
            scal = jet_add(scal, jet_mul(ginv[b][c], ric[b][c], simp, max_order))
    scal = [simp(v) for v in scal]
    E = [[None] * DIM for _ in range(DIM)]
    for a in range(DIM):
        for b in range(DIM):
            val = jet_add(ric[a][b], jet_scale(-sp.Rational(1, 2), jet_mul(g[a][b], scal, simp, max_order)))
            val = jet_add(val, jet_scale(lam, g[a][b]))
            E[a][b] = [simp(v) for v in val]
    return {"E": E, "g": g, "ginv": ginv, "gam": gam}


def linear_and_bilinear(jets, params, simp):
    """E1[h_I] (list of 4x4 matrices) and E2[h_I, h_J] (dict of 4x4 matrices) from the jets of E."""
    zero = {p: 0 for p in params}
    E = jets["E"]
    E1 = []
    for p in params:
        E1.append(sp.Matrix(DIM, DIM, lambda a, b: simp(sp.diff(E[a][b][1], p).subs(zero))))
    E2 = {}
    for i, p in enumerate(params):
        for j, q in enumerate(params):
            if j < i:
                E2[(i, j)] = E2[(j, i)]
                continue
            E2[(i, j)] = sp.Matrix(DIM, DIM, lambda a, b: simp(sp.diff(E[a][b][2], p, q).subs(zero) / 2))
    return E1, E2


def background_divergence(T_ab, jets, simp):
    """nabla_0^a T_ab with the background metric and connection (order-0 parts of the jets)."""
    ginv0 = [[jets["ginv"][i][j][0] for j in range(DIM)] for i in range(DIM)]
    gam0 = [[[jets["gam"][a][b][c][0] for c in range(DIM)] for b in range(DIM)] for a in range(DIM)]
    coords = jets["coords"]
    out = []
    for b in range(DIM):
        acc = sp.Integer(0)
        for a in range(DIM):
            for c in range(DIM):
                if ginv0[a][c] == 0:
                    continue
                term = sp.diff(T_ab[a, b], coords[c])
                for d in range(DIM):
                    term -= gam0[d][c][a] * T_ab[d, b] + gam0[d][c][b] * T_ab[a, d]
                acc += ginv0[a][c] * term
        out.append(simp(acc))
    return out


def full_divergence_jets(E_jets, jets, simp):
    """Jets of nabla_g^a E_ab[g] with the full (jet) metric and connection; any E_jets may be supplied."""
    ginv, gam, coords = jets["ginv"], jets["gam"], jets["coords"]
    out = []
    for b in range(DIM):
        acc = _zero()
        for a in range(DIM):
            for c in range(DIM):
                if all(v == 0 for v in ginv[a][c]):
                    continue
                term = jet_diff(E_jets[a][b], coords[c], simp)
                for d in range(DIM):
                    term = jet_add(term, jet_scale(-1, jet_mul(gam[d][c][a], E_jets[d][b], simp)))
                    term = jet_add(term, jet_scale(-1, jet_mul(gam[d][c][b], E_jets[a][d], simp)))
                acc = jet_add(acc, jet_mul(ginv[a][c], term, simp))
        out.append([simp(v) for v in acc])
    return out


def run_expansion(g0, perts, params, coords, lam=0, simp=sp.expand, max_order=2):
    jets = einstein_jets(g0, perts, params, coords, lam, simp, max_order)
    jets["coords"] = coords
    E1, E2 = linear_and_bilinear(jets, params, simp)
    if max_order < 2:
        E2 = None
    return jets, E1, E2


# ---------------------------------------------------------------------------------------------
# Exact solution families: Kottler (Schwarzschild-de Sitter) in M and radial translation s
# ---------------------------------------------------------------------------------------------


def kottler_family():
    """g(M, s) = diag(-f(r+s), 1/f(r+s), (r+s)^2, (r+s)^2 sin^2 theta), f(R) = 1 - 2M/R - Lambda R^2/3.
    For every (M, s) this solves E[g] = 0 at fixed Lambda (s is the pull-back by r -> r + s)."""
    Rs = R + SHIFT
    f = 1 - 2 * MASS / Rs - LAMBDA * Rs**2 / 3
    return sp.diag(-f, 1 / f, Rs**2, Rs**2 * sp.sin(TH) ** 2)


def kottler_exact_einstein():
    """Exact Einstein tensor of the two-parameter family (diagonal metric, exact inverse)."""
    g = kottler_family()
    jets = einstein_jets(g, [], [], KOTTLER_COORDS, LAMBDA, sp.cancel)
    return sp.Matrix(DIM, DIM, lambda a, b: sp.simplify(jets["E"][a][b][0]))


def kottler_variations():
    """Background g0 = g(M, 0) and the variations h_M, h_s, h_MM, h_Ms, h_ss of the exact family."""
    g = kottler_family()
    at0 = {SHIFT: 0}

    def d(*vars_):
        return sp.diff(g, *vars_).subs(at0).applyfunc(sp.cancel)

    return {
        "g0": g.subs(at0),
        "h_M": d(MASS),
        "h_s": d(SHIFT),
        "h_MM": d(MASS, MASS),
        "h_Ms": d(MASS, SHIFT),
        "h_ss": d(SHIFT, SHIFT),
    }


def kottler_run(perts, max_order=2):
    """Jets about Kottler g0 = g(M, 0) for the given perturbations (exact symbolic M and Lambda)."""
    var = kottler_variations()
    params = sp.symbols(f"a0:{len(perts)}")
    jets, E1, E2 = run_expansion(var["g0"], perts, params, KOTTLER_COORDS, LAMBDA, sp.cancel, max_order)
    return {"params": params, "jets": jets, "E1": E1, "E2": E2}


KOTTLER_SIGMA = sp.Matrix([[2, sp.Rational(1, 3)], [sp.Rational(1, 3), 1]])


def kottler_ensemble_perturbation(sigma=KOTTLER_SIGMA):
    """X = (1/2) Sigma^{IJ} d_I d_J g over (M, s): the (6.9a) mean shift per unit sigma^2."""
    var = kottler_variations()
    X = (sigma[0, 0] * var["h_MM"] + 2 * sigma[0, 1] * var["h_Ms"] + sigma[1, 1] * var["h_ss"]) / 2
    return X.applyfunc(sp.cancel)


def kottler_offshell_perturbation():
    """A static diagonal perturbation that is not a linearised Kottler solution."""
    return sp.diag(1 / R**2, 0, 0, 0)


def is_zero_matrix(Mx):
    return all(sp.simplify(v) == 0 for v in Mx)


# ---------------------------------------------------------------------------------------------
# Minkowski: transverse-traceless plane waves (on shell) and modified-dispersion modes (off shell)
# ---------------------------------------------------------------------------------------------

A_COEF = sp.symbols("alpha0:4", real=True)
B_COEF = sp.symbols("beta0:4", real=True)
C_COEF = sp.symbols("gamma0:4", real=True)
OMEGA, KWAVE = sp.symbols("omega k", positive=True)


def _profile(coeffs, u):
    return sum(c * u**k for k, c in enumerate(coeffs))


def tt_plane_waves():
    """h1 = F1(t - z) e_+ (propagation along z), h2 = F2(t - (3x + 4z)/5) e_x (propagation along (3/5, 0, 4/5)),
    with generic cubic profiles: their 3-jets are arbitrary at every point, so identities that involve up
    to three derivatives of h hold for arbitrary profiles."""
    u1 = T - ZC
    u2 = T - (3 * XC + 4 * ZC) / 5
    e_plus = sp.zeros(4, 4)
    e_plus[1, 1], e_plus[2, 2] = 1, -1
    m = sp.Matrix([0, sp.Rational(4, 5), 0, -sp.Rational(3, 5)])
    ey = sp.Matrix([0, 0, 1, 0])
    e_cross = m * ey.T + ey * m.T
    h1 = _profile(A_COEF, u1) * e_plus
    h2 = _profile(B_COEF, u2) * e_cross
    n2 = sp.Matrix([0, sp.Rational(3, 5), 0, sp.Rational(4, 5)])
    return {"h1": h1, "h2": h2, "e_plus": e_plus, "e_cross": e_cross, "n2": n2, "m": m}


def offshell_mode():
    """h3 = F3(omega t - k z) e_+: transverse and traceless, but off the linearised shell unless omega = k
    (a modified-dispersion regulator of the graviton mode)."""
    e_plus = sp.zeros(4, 4)
    e_plus[1, 1], e_plus[2, 2] = 1, -1
    return _profile(C_COEF, OMEGA * T - KWAVE * ZC) * e_plus


def brinkmann_mode():
    """h = x^2 du^2 with u = t - z (the Brinkmann pp-wave profile H = x^2 on flat space): off the linearised shell,
    with E1[h] = -du du (E1_uu = -1), yet E2[h, h] = 0, so an off-shell mode need not violate (6.15)."""
    k = sp.Matrix([1, 0, 0, -1])
    return XC**2 * k * k.T


def minkowski_expansion(perts):
    eta = sp.diag(-1, 1, 1, 1)
    params = sp.symbols(f"a0:{len(perts)}")
    jets, E1, E2 = run_expansion(eta, perts, params, MINK_COORDS, 0, sp.expand)
    return {"params": params, "jets": jets, "E1": E1, "E2": E2}


def second_order_bianchi_split(exp, simp):
    """Order-2 part of nabla_g . E[g] split as nabla_0 . E2[h,h] + (cross terms built from E1[h] only).
    The cross terms are computed by feeding the jet [0, E1, 0] through the full divergence, so they are
    linear in E1 and vanish whenever h is on shell; a background with E[g0] != 0 is not used here."""
    jets = exp["jets"]
    E = jets["E"]
    full = full_divergence_jets(E, jets, simp)
    E_lin = [[[sp.Integer(0), E[a][b][1], sp.Integer(0)] for b in range(DIM)] for a in range(DIM)]
    cross = full_divergence_jets(E_lin, jets, simp)
    E_quad = sp.Matrix(DIM, DIM, lambda a, b: E[a][b][2])
    div_quad = background_divergence(E_quad, jets, simp)
    return {
        "full_order2": [full[b][2] for b in range(DIM)],
        "full_order1": [full[b][1] for b in range(DIM)],
        "cross_order2": [cross[b][2] for b in range(DIM)],
        "div_E2": div_quad,
    }


@functools.lru_cache(maxsize=None)
def kottler_pair():
    """Shared jets for (h_M, h_s): E1, E2 bilinears and the second-order Bianchi split."""
    var = kottler_variations()
    run = kottler_run([var["h_M"], var["h_s"]])
    run["bianchi"] = second_order_bianchi_split(run, sp.cancel)
    return run


@functools.lru_cache(maxsize=None)
def minkowski_tt_pair():
    w = tt_plane_waves()
    run = minkowski_expansion([w["h1"], w["h2"]])
    run["bianchi"] = second_order_bianchi_split(run, sp.expand)
    run["waves"] = w
    return run
