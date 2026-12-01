"""Null-cone two-forms of (A.14), (A.30a) and (A.45) on finite families of profiles (v2 pp. 63–69).

Per angle and per branch, in units κ = ϱ_S²/(16πG_N) = 1 unless `kappa` is given, and ρ = ϱ_S².
Two orientations appear in the paper:
  (A.14) integrates v from 1 at S to the outer cut b_j, ∫_1^{b_j}; with b_j = ε < 1 this is -∫_ε^1.
  (A.30a), whose Dirac reduction is (A.34)–(A.36), uses the positive measure on the generator, ∫_ε^1.
Profiles are callables z(v, s) -> (..., 2) with parameters s; derivatives use 5-point stencils.
"""

import numpy as np

import hyperbolic as hyp
import triangle as tr

GL_NODES, GL_WEIGHTS = np.polynomial.legendre.leggauss(64)
STEP_V = 1e-3
STEP_S = 1e-3


def gauss(lo, hi):
    """Nodes and weights of ∫_lo^hi (signed: lo > hi gives negative weights)."""
    x = 0.5 * (hi - lo) * GL_NODES + 0.5 * (hi + lo)
    return x, 0.5 * (hi - lo) * GL_WEIGHTS


def d5(f, x, h):
    return (f(x - 2 * h) - 8 * f(x - h) + 8 * f(x + h) - f(x + 2 * h)) / (12 * h)


def jets(zfun, v, s):
    """z, ż, ∇_v ż and the parameter derivatives ∂_k z with ∇_v ∂_k z, at nodes v."""
    s = np.asarray(s, float)
    z = zfun(v, s)
    zd = d5(lambda x: zfun(x, s), v, STEP_V)
    zdd = d5(lambda x: d5(lambda y: zfun(y, s), x, STEP_V), v, STEP_V)
    acc = zdd + hyp.gamma(z[..., 0], zd, zd)
    var, dvar = [], []
    for k in range(len(s)):
        e = np.zeros_like(s)
        e[k] = 1.0
        X = d5(lambda t: zfun(v, s + t * e), 0.0, STEP_S)
        Xd = d5(lambda t: d5(lambda x: zfun(x, s + t * e), v, STEP_V), 0.0, STEP_S)
        var.append(X)
        dvar.append(Xd + hyp.gamma(z[..., 0], zd, X))
    return z, zd, acc, var, dvar


def radiative_pair(v, wts, z, X, DX, Y, DY):
    """∫ v² [g(∇_v X, Y) - g(∇_v Y, X)] dv with the signed weights `wts`."""
    return float(np.sum(wts * v**2 * (hyp.inner(z[..., 0], DX, Y) - hyp.inner(z[..., 0], DY, X))))


def a14_radiative(zfun, s, eps, kappa=1.0):
    """(A.14) radiative block at fixed x for one branch, as a matrix over the parameters s."""
    v, wts = gauss(1.0, eps)
    z, _, _, var, dvar = jets(zfun, v, s)
    n = len(s)
    out = np.zeros((n, n))
    for a in range(n):
        for b in range(n):
            out[a, b] = kappa * radiative_pair(v, wts, z, var[a], dvar[a], var[b], dvar[b])
    return out


def a14_k_sector(zfun, rho, c, eps, law, rim=False, rho_ref=1.0, corner_term=True):
    """(A.14) on coordinates (ρ, c_1..c_n) at fixed angular identification, one branch, 16πG_N = 1.

    ρ multiplies the radiative integral and δ°z = δz - (v/2) δlog ρ ż (A.13).
    law = "area": outer cut at fixed physical area, b = ε √(ρ_ref/ρ); law = "v": cut at v = ε.
    The mixed term -½ δρ ∧ g(ż, δz) of (A.14) sits at S (v = 1).
    rim adds +(b³/2) δρ ∧ g(ż, δz) at the outer cut.
    """
    c = np.asarray(c, float)
    b = eps * np.sqrt(rho_ref / rho) if law == "area" else eps
    v, wts = gauss(1.0, b)
    z, zd, acc, var, dvar = jets(zfun, v, c)
    # δ°z and ∇_v δ°z along ∂_ρ (z is held at fixed v) and along ∂_{c_k}
    X = [-(v[:, None] / (2 * rho)) * zd] + var
    DX = [-(zd + v[:, None] * acc) / (2 * rho)] + dvar
    n = len(c) + 1
    om = np.zeros((n, n))
    for a in range(n):
        for b_ in range(n):
            om[a, b_] = rho * radiative_pair(v, wts, z, X[a], DX[a], X[b_], DX[b_])
    for at, coef in ((1.0, -0.5 if corner_term else 0.0), (b, 0.5 * b**3 if rim else 0.0)):
        if coef == 0.0:
            continue
        zt, zdt, _, vart, _ = jets(zfun, np.array([at]), c)
        for k in range(len(c)):
            val = coef * float(hyp.inner(zt[..., 0], zdt, vart[k])[0])
            om[0, k + 1] += val
            om[k + 1, 0] -= val
    return om


def exterior_derivative_3(form, x0, h=1e-4):
    """(dΩ)_{012} at x0 for a 2-form given as a callable x -> 3x3 antisymmetric matrix."""
    x0 = np.asarray(x0, float)

    def partial(k, a, b):
        e = np.zeros_like(x0)
        e[k] = h
        return (-form(x0 + 2 * e)[a, b] + 8 * form(x0 + e)[a, b] - 8 * form(x0 - e)[a, b]
                + form(x0 - 2 * e)[a, b]) / (12 * h)

    return partial(0, 1, 2) - partial(1, 0, 2) + partial(2, 0, 1)


def j_plus(zfun, s, eps):
    """J_+ = ½ ∫_ε^1 v³ |∂_v z|²_g dv: the shear part of -µ δ(ϱ²) in (A.30a) at fixed v."""
    v, wts = gauss(eps, 1.0)
    z = zfun(v, np.asarray(s, float))
    zd = d5(lambda x: zfun(x, np.asarray(s, float)), v, STEP_V)
    return float(0.5 * np.sum(wts * v**3 * hyp.inner(z[..., 0], zd, zd)))


def profile_path(zfun, z_star, kind="geodesic"):
    """z_t(v) from the shear-free z_* to z(v): the geodesic of (4.15c) (v2 p. 70) or the coordinate chord."""
    def path(v, c):
        zv = zfun(v)
        zs = np.broadcast_to(z_star, zv.shape)
        if kind == "chord":
            return zs + c[0] * (zv - zs)
        return hyp.geodesic(zs, zv, np.full(np.shape(v), c[0]))
    return path


def homotopy_shift(zL, zR, z_star, eps, n, rim=True, t_nodes=10, dt=1e-4, kind="geodesic"):
    """F(z) - F(z_*) = ∫_0^1 R(∂_t z_t, ∂_ρ) dt with R = Ω - δλ∧δK - ∫δP∧δQ = δF∧δρ (16πG_N = 1, per angle).

    The δλ∧δK of (A.16) is the sum of the two branches' δλ∧δρ in (A.14), K = 2ρ; it vanishes on ∂_t.
    R(X, ∂_ρ) = Ω_(A.14)(X, ∂_ρ) + ∫ P̂ · δ_X Q dr, where P̂ = P/ρ is the (A.45b) momentum at κ = 1.
    The momentum conjugate to ρ shifts by F; the angle conjugate to K shifts by F/2.
    """
    h = (1 - eps) / n
    v = 1 - np.arange(n + 1) * h
    paths = [profile_path(zf, z_star, kind) for zf in (zL, zR)]
    tn, tw = np.polynomial.legendre.leggauss(t_nodes)
    total = 0.0
    for t, wt in zip(0.5 * (tn + 1), 0.5 * tw):
        mixed = sum(a14_k_sector(p, 1.0, [t], eps, "v", rim)[1, 0] for p in paths)
        Qs = [tr.hypotenuse(tr.solve_forward(paths[0](v, [tt]), paths[1](v, [tt]), eps), eps, 1.0)[0]
              for tt in (t - dt, t + dt)]
        _, Phat, _, _ = tr.hypotenuse(tr.solve_forward(paths[0](v, [t]), paths[1](v, [t]), eps), eps, 1.0)
        flux = tr.trapezoid(np.sum(Phat * (Qs[1] - Qs[0]) / (2 * dt), axis=-1), h)
        total += wt * (mixed + flux)
    return total


def shift_closed_form(zL, zR, eps, n):
    """F = S_on-shell + J_+(z_L) + J_+(z_R): the primitive F of R = δF∧δρ in the K sector (16πG_N = 1)."""
    h = (1 - eps) / n
    v = 1 - np.arange(n + 1) * h
    S = tr.onshell_action(tr.solve_forward(zL(v), zR(v), eps), eps)
    return S + j_plus(lambda x, s: zL(x), [0.0], eps) + j_plus(lambda x, s: zR(x), [0.0], eps)
