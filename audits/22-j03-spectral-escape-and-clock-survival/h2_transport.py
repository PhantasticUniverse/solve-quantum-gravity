"""Audit 22 (J03), Part II: H^2 parallel transport (Audit 16) against Mogni's App. A (P05, arXiv:2611.40520v1).

Conventions (read from the primary sources, not from memory):
  * Audit 16 (PROOF.md I.1): curve z(v) in H^2 with metric g = diag(1, e^{2 z1}); the parallel orthonormal frame
    rotates by theta' = -e^{z1} zdot^2; the exact {z^a(v), z^b(v')} kernel is -(4 kappa v v')^{-1} sgn(v - v')
    [E_c(v) (x) E_c(v')]^{ab}, with {z1, z1} factor cos(theta(v) - theta(v')).
  * Mogni Eq. (13) (displayed in Sec. 4, p. 8; derived in App. A.1) and App. A.1 Eqs. (16), (17), (21)-(24):
    m = e^{z1} d_w z2, Phi(w, w') = int_{w'}^{w} m, so Phi = -(theta(w) - theta(w')); Xi2(v) = (1/4) int_eps^v w m^2; T(w, w') = sqrt(w w') sgn(w - w') rho(w, w') with the four-term rho of
    Eq. (23); ||T||_HS <= eps^-2 (tau + 4 sqrt(2 tau) + 4) Xi2 <= C_eps Xi2, C_eps = eps^-2 (2 + sqrt(2 log(1/eps)))^2.

Curves use Audit 16's Galerkin basis (re-implemented here, no code imported): u in [0, 1], v = eps + (1 - eps) u,
z^a(v) = sum_n c^a_n sqrt(2) sin(n pi u) / v, so z vanishes at both cuts (fixed ends).
"""

from __future__ import annotations

import math

import numpy as np

EPS = 0.1


# ---------------------------------------------------------------------------
# Curves and their transport data
# ---------------------------------------------------------------------------


class SineCurve:
    """z^a(v) = sum_n c^a_n sqrt(2) sin(n pi u)/v, u = (v - eps)/(1 - eps)."""

    def __init__(self, c1, c2, eps: float = EPS):
        self.c1 = np.asarray(c1, dtype=float)
        self.c2 = np.asarray(c2, dtype=float)
        self.eps = eps
        self.n = np.arange(1, len(self.c1) + 1, dtype=float)

    def fields(self, v):
        """(z1, z2, dz1/dv, dz2/dv) at the points v (any shape)."""
        v = np.asarray(v, dtype=float)
        u = (v - self.eps) / (1 - self.eps)
        arg = np.pi * np.multiply.outer(u, self.n)
        s = math.sqrt(2) * np.sin(arg)
        ds = math.sqrt(2) * np.pi * self.n * np.cos(arg) / (1 - self.eps)
        vv = v[..., None]
        basis = s / vv
        dbasis = ds / vv - s / vv**2
        return basis @ self.c1, basis @ self.c2, dbasis @ self.c1, dbasis @ self.c2

    def shear2(self, v):
        """Mogni's m(v) = e^{z1} d_v z2 (Eq. 16); Audit 16's theta' = -m."""
        z1, _, _, zd2 = self.fields(v)
        return np.exp(z1) * zd2

    def speed2(self, v):
        """g(zdot, zdot) = (zdot1)^2 + e^{2 z1} (zdot2)^2."""
        z1, _, zd1, zd2 = self.fields(v)
        return zd1**2 + np.exp(2 * z1) * zd2**2


def audit16_loop(amp: float = 1.0, modes: int = 8, eps: float = EPS) -> SineCurve:
    """Audit 16's demo loop (exact_bracket.demo_loop_coefficients), coefficients copied as data."""
    c1 = np.zeros(modes)
    c2 = np.zeros(modes)
    c1[:3] = np.array([0.45, 0.25, -0.1]) * amp
    c2[:3] = np.array([0.2, -0.6, 0.15]) * amp
    return SineCurve(c1, c2, eps)


def gauss_panels(a: float, b: float, panels: int, order: int = 8):
    """Composite Gauss-Legendre nodes/weights on [a, b]."""
    x, w = np.polynomial.legendre.leggauss(order)
    edges = np.linspace(a, b, panels + 1)
    half = (edges[1:] - edges[:-1]) / 2
    mid = (edges[1:] + edges[:-1]) / 2
    nodes = (mid[:, None] + half[:, None] * x[None, :]).ravel()
    weights = (half[:, None] * w[None, :]).ravel()
    return nodes, weights


def integral(f, a: float, b: float, panels: int = 64, order: int = 8) -> float:
    x, w = gauss_panels(a, b, panels, order)
    return float(np.sum(w * f(x)))


def cumulative(func, points, start: float, max_step: float = 0.01, order: int = 8) -> np.ndarray:
    """int_start^x func at arbitrary points x >= start; each gap between consecutive sorted points gets
    ceil(gap / max_step) Gauss-Legendre panels (vectorised: func is evaluated once on all nodes)."""
    pts = np.asarray(points, dtype=float)
    flat = pts.ravel()
    if flat.size and flat.min() < start:
        raise ValueError("points must be >= start")
    idx = np.argsort(flat, kind="stable")
    srt = flat[idx]
    lo = np.concatenate([[start], srt[:-1]])
    gap = srt - lo
    npan = np.maximum(1, np.ceil(gap / max_step).astype(int))
    gid = np.repeat(np.arange(len(srt)), npan)
    first = np.concatenate([[0], np.cumsum(npan)[:-1]])
    k = np.arange(gid.size) - first[gid]
    width = gap[gid] / npan[gid]
    left = lo[gid] + k * width
    x, w = np.polynomial.legendre.leggauss(order)
    nodes = left[:, None] + width[:, None] * (x[None, :] + 1) / 2
    vals = func(nodes) * (width[:, None] * w[None, :] / 2)
    per_gap = np.zeros(len(srt))
    np.add.at(per_gap, gid, vals.sum(axis=1))
    out = np.empty_like(flat)
    out[idx] = np.cumsum(per_gap)
    return out.reshape(pts.shape)


def holonomy(curve: SineCurve, points, max_step: float = 0.01, order: int = 8) -> np.ndarray:
    """Theta(x) = int_eps^x m (Mogni's rotation from the cap; Audit 16's theta = -Theta) at arbitrary points >= eps."""
    return cumulative(curve.shear2, points, curve.eps, max_step, order)


def focusing2(curve: SineCurve, a: float, b: float, panels: int = 256) -> float:
    """Second-polarisation focusing (1/4) int_a^b w m^2 (Mogni Eq. 17 with eps -> a)."""
    return 0.25 * integral(lambda w: w * curve.shear2(w) ** 2, a, b, panels)


def focusing(curve: SineCurve, a: float, b: float, panels: int = 256) -> float:
    """Full focusing (1/4) int_a^b w g(zdot, zdot) (Mogni Eq. 1, Audit 16's (3.26c) density v |zdot|^2 / 4)."""
    return 0.25 * integral(lambda w: w * curve.speed2(w), a, b, panels)


# ---------------------------------------------------------------------------
# Mogni App. A: the four-term transport kernel T and its Hilbert-Schmidt bounds
# ---------------------------------------------------------------------------


def transport_terms(W, Wp, Phi, mW, mWp):
    """The four terms of T = sqrt(w w') rho (sgn omitted), rho from Mogni Eq. (23), on matching arrays.
    With a(w) = w^{-3/2}, d(w) = m(w)/sqrt(w): T/sgn = (cos Phi - 1) a a' - sin Phi a d' + sin Phi d a' + cos Phi d d'."""
    a, ap = W**-1.5, Wp**-1.5
    d, dp = mW / np.sqrt(W), mWp / np.sqrt(Wp)
    return ((np.cos(Phi) - 1) * a * ap, -np.sin(Phi) * a * dp, np.sin(Phi) * d * ap, np.cos(Phi) * d * dp)


def rho_eq23(W, Wp, Phi, mW, mWp):
    """Mogni Eq. (23) literally."""
    return ((np.cos(Phi) - 1) / (W**2 * Wp**2) - np.sin(Phi) * mWp / (W**2 * Wp)
            + np.sin(Phi) * mW / (W * Wp**2) + np.cos(Phi) * mW * mWp / (W * Wp))


def kernel_grid(curve: SineCurve, a: float, b: float, panels: int = 48, order: int = 8):
    """Nodes, weights and Phi(w_i, w_j) = Theta(w_i) - Theta(w_j) on a composite Gauss grid of [a, b]."""
    x, wq = gauss_panels(a, b, panels, order)
    th = holonomy(curve, x)
    Phi = th[:, None] - th[None, :]
    return x, wq, Phi


def hs_norms(curve: SineCurve, a: float, b: float, panels: int = 48, order: int = 8) -> dict:
    """||T||_HS on [a, b]^2 and the HS norms of its four terms (|sgn| = 1, so |T|^2 is smooth)."""
    x, wq, Phi = kernel_grid(curve, a, b, panels, order)
    m = curve.shear2(x)
    W, Wp = np.meshgrid(x, x, indexing="ij")
    mW, mWp = np.meshgrid(m, m, indexing="ij")
    w2 = np.outer(wq, wq)
    terms = transport_terms(W, Wp, Phi, mW, mWp)
    total = sum(terms)
    rho = rho_eq23(W, Wp, Phi, mW, mWp)
    return {
        "hs": float(np.sqrt(np.sum(w2 * total**2))),
        "hs_from_rho": float(np.sqrt(np.sum(w2 * W * Wp * rho**2))),
        "terms": [float(np.sqrt(np.sum(w2 * t**2))) for t in terms],
        "max_abs_phi": float(np.abs(Phi).max()),
    }


def mogni_hs_bound(eps: float, v: float, xi2: float) -> float:
    """Mogni App. A: eps^-2 (tau_v + 4 sqrt(2 tau_v) + 4) Xi2, tau_v = log(v/eps)."""
    tau = math.log(v / eps)
    return (tau + 4 * math.sqrt(2 * tau) + 4) * xi2 / eps**2


def mogni_c_eps(eps: float) -> float:
    """Mogni's C_eps = eps^-2 (2 + sqrt(2 log(1/eps)))^2 (App. A, and Assumption 1)."""
    return (2 + math.sqrt(2 * math.log(1 / eps))) ** 2 / eps**2


def term_bounds(eps: float, v: float, xi2: float) -> list[float]:
    """Mogni's per-term bounds: |cos - 1| <= 2 tau Xi2, |sin| <= 2 sqrt(tau Xi2), ||a||^2 <= 1/(2 eps^2), ||d||^2 <= 4 Xi2/eps^2."""
    tau = math.log(v / eps)
    na, nd = 1 / (math.sqrt(2) * eps), 2 * math.sqrt(xi2) / eps
    return [2 * tau * xi2 * na**2, 2 * math.sqrt(tau * xi2) * na * nd, 2 * math.sqrt(tau * xi2) * na * nd, nd**2]


def block_constant(eps: float, tau_star: float) -> float:
    """New (this audit): sum over disjoint cells of ||T restricted to I_k x I_k||_HS <= block_constant * Xi2,
    block_constant = eps^-2 (4 + 8 tau* + 2 tau*^2), tau* = max_k int_{I_k} dw/w.  Uniform in the number of cells."""
    return (4 + 8 * tau_star + 2 * tau_star**2) / eps**2


# ---------------------------------------------------------------------------
# Mogni's shrinking packet pairs (Sec. 3, Eq. (8)-(10)) and the pair sums of Eq. (24)
# ---------------------------------------------------------------------------


def _bump(x):
    out = np.zeros_like(x)
    inside = np.abs(x) < 1
    out[inside] = np.exp(-1 / (1 - x[inside] ** 2))
    return out


def _bump_prime(x):
    out = np.zeros_like(x)
    inside = np.abs(x) < 1
    xi = x[inside]
    out[inside] = np.exp(-1 / (1 - xi**2)) * (-2 * xi / (1 - xi**2) ** 2)
    return out


_XQ, _WQ = gauss_panels(-1, 1, 64, 8)
_F_NORM = math.sqrt(float(np.sum(_WQ * _bump(_XQ) ** 2)))
_FP_NORM = math.sqrt(float(np.sum(_WQ * _bump_prime(_XQ) ** 2)))


def packet_f(x):
    """Unit-norm C_c^infty(-1, 1) bump F (Mogni Thm 3.1 proof)."""
    return _bump(x) / _F_NORM


def packet_g(x):
    """G = F'/||F'||, orthogonal to F with int F G' = -||F'||."""
    return _bump_prime(x) / _FP_NORM


def cell_pairs(lo: float, hi: float, n_pairs: int, fraction: float = 0.4):
    """N/2 equal cells of [lo, hi], one rescaled pair (F_h, G_h) per cell, h = fraction * cell length."""
    edges = np.linspace(lo, hi, n_pairs + 1)
    cells = list(zip(edges[:-1], edges[1:]))
    h = fraction * (hi - lo) / n_pairs
    return cells, h


def pair_transport(curve: SineCurve, cell, h: float, order: int = 32) -> float:
    """<F_h, T G_h> on one cell.  T jumps across w = w' (sgn), so for each outer node w the inner integral is split
    at w' = w and each side is integrated by Gauss-Legendre."""
    c0 = 0.5 * (cell[0] + cell[1])
    lo, hi = c0 - h, c0 + h
    xg, wg = np.polynomial.legendre.leggauss(order)
    xo, wo = (lo + hi) / 2 + (hi - lo) / 2 * xg, (hi - lo) / 2 * wg
    left = lo + (xo[:, None] - lo) * (xg[None, :] + 1) / 2
    right = xo[:, None] + (hi - xo[:, None]) * (xg[None, :] + 1) / 2
    wl = (xo[:, None] - lo) * wg[None, :] / 2
    wr = (hi - xo[:, None]) * wg[None, :] / 2
    th_o = holonomy(curve, xo)
    m_o = curve.shear2(xo)
    fo = packet_f((xo - c0) / h) / math.sqrt(h)
    total = 0.0
    for inner, wi, sign in ((left, wl, 1.0), (right, wr, -1.0)):
        phi = th_o[:, None] - holonomy(curve, inner)
        W = np.broadcast_to(xo[:, None], inner.shape)
        MW = np.broadcast_to(m_o[:, None], inner.shape)
        kern = sum(transport_terms(W, inner, phi, MW, curve.shear2(inner)))
        gi = packet_g((inner - c0) / h) / math.sqrt(h)
        total += sign * float(np.sum(wo[:, None] * fo[:, None] * wi * kern * gi))
    return total


def block_hs(curve: SineCurve, cell, panels: int = 4, order: int = 8) -> float:
    """||T||_HS on cell x cell."""
    return hs_norms(curve, cell[0], cell[1], panels, order)["hs"]


# ---------------------------------------------------------------------------
# Scale separation of the holonomy dephasing (new composed theorem)
# ---------------------------------------------------------------------------


def dephasing_defect(curve: SineCurve, a: float, b: float, cells: int) -> dict:
    """D_M = sum_k (1 - cos dTheta(I_k)) over M equal cells of [a, b], the macroscopic dTheta(a, b), and the bounds
      (sharp form)  D_M <= (1/2) sum_k (int_{I_k} w m^2)(log(r_k / l_k)) <= (delta / (2 a)) int_a^b w m^2,
      (prompt form) D_M <= (delta / (2 a^2)) int_a^b w^2 g(zdot, zdot)   [eps -> a; on [eps, 1] this is the
                    (1 - eps)/(2 M eps^2) int v^2 g form].
    delta = (b - a)/M."""
    edges = np.linspace(a, b, cells + 1)
    th = holonomy(curve, edges, max_step=min(0.01, (b - a) / (4 * cells)))
    dth = np.diff(th)
    defect = float(np.sum(1 - np.cos(dth)))
    sq = float(np.sum(dth**2))
    wm2 = np.array([integral(lambda w: w * curve.shear2(w) ** 2, edges[i], edges[i + 1], 4) for i in range(cells)])
    logs = np.log(edges[1:] / edges[:-1])
    delta = (b - a) / cells
    total_wm2 = float(np.sum(wm2))
    w2g = integral(lambda w: w**2 * curve.speed2(w), a, b, 256)
    return {"defect": defect, "sum_sq": sq, "macro": float(th[-1] - th[0]),
            "cs_bound": 0.5 * float(np.sum(wm2 * logs)),
            "bound": delta * total_wm2 / (2 * a), "xi2": 0.25 * total_wm2,
            "prompt_bound": delta * w2g / (2 * a**2)}


def pair_transport_ibp(curve: SineCurve, cell, h: float, order: int = 32) -> float:
    """Independent form of <F_h, T G_h>: integrating by parts twice (compact supports; cos Phi - 1 = O((w - w')^2)
    kills every diagonal delta term) gives  int int (F_h sqrt w)' (G_h sqrt w')' sgn(w - w') (cos Phi - 1)/(w w'),
    which uses cos Phi only, no derivative of the kernel."""
    c0 = 0.5 * (cell[0] + cell[1])
    lo, hi = c0 - h, c0 + h
    xg, wg = np.polynomial.legendre.leggauss(order)
    xo, wo = (lo + hi) / 2 + (hi - lo) / 2 * xg, (hi - lo) / 2 * wg

    def dfs(prof, prof_prime, x):  # d/dx [prof((x - c0)/h) h^-1/2 sqrt x]
        s = (x - c0) / h
        return (prof_prime(s) / h * np.sqrt(x) + prof(s) / (2 * np.sqrt(x))) / math.sqrt(h)

    fo = dfs(packet_f, lambda s: _bump_prime(s) / _F_NORM, xo)
    g_prime = lambda s: _bump_second(s) / _FP_NORM
    left = lo + (xo[:, None] - lo) * (xg[None, :] + 1) / 2
    right = xo[:, None] + (hi - xo[:, None]) * (xg[None, :] + 1) / 2
    wl = (xo[:, None] - lo) * wg[None, :] / 2
    wr = (hi - xo[:, None]) * wg[None, :] / 2
    th_o = holonomy(curve, xo)
    total = 0.0
    for inner, wi, sign in ((left, wl, 1.0), (right, wr, -1.0)):
        phi = th_o[:, None] - holonomy(curve, inner)
        kern = (np.cos(phi) - 1) / (xo[:, None] * inner)
        gi = dfs(packet_g, g_prime, inner)
        total += sign * float(np.sum(wo[:, None] * fo[:, None] * wi * kern * gi))
    return total


def _bump_second(x):
    out = np.zeros_like(x)
    inside = np.abs(x) < 1
    xi = x[inside]
    q = 1 - xi**2
    out[inside] = np.exp(-1 / q) * ((2 * xi / q**2) ** 2 - (2 / q**2 + 8 * xi**2 / q**3))
    return out


# ---------------------------------------------------------------------------
# Exact Galerkin bracket (independent re-implementation of Audit 16's Omega = d alpha) vs Mogni Eq. (13)
# ---------------------------------------------------------------------------


def galerkin_omega(curve: SineCurve, kappa: float = 1.0, nodes: int = 512):
    """Omega(c) of alpha = kappa int v^2 g(zdot, dz) dv on the sine basis F_n = sqrt2 sin(n pi u)/v, as the
    antisymmetric matrix of Omega = (1/2) O_ij dc^i ^ dc^j, ordering (c^1_1..c^1_M, c^2_1..c^2_M).  Derived here:
    d alpha = kappa int v^2 [dzdot1 ^ dz1 + e^{2 z1} dzdot2 ^ dz2 + 2 e^{2 z1} zdot2 dz1 ^ dz2]."""
    eps = curve.eps
    x, w = gauss_panels(0.0, 1.0, nodes // 8, 8)
    v = eps + (1 - eps) * x
    dv = (1 - eps) * w
    n = curve.n
    s = math.sqrt(2) * np.sin(np.pi * np.outer(x, n))
    ds = math.sqrt(2) * np.pi * n * np.cos(np.pi * np.outer(x, n)) / (1 - eps)
    F = s / v[:, None]
    dF = ds / v[:, None] - s / v[:, None] ** 2
    z1, _, _, zd2 = curve.fields(v)
    e2 = np.exp(2 * z1)
    wv = dv * v**2
    a11 = (dF.T * wv) @ F
    a22 = (dF.T * (wv * e2)) @ F
    o12 = 2 * kappa * (F.T * (wv * e2 * zd2)) @ F
    o11, o22 = kappa * (a11 - a11.T), kappa * (a22 - a22.T)
    return np.block([[o11, o12], [-o12.T, o22]]), (x, v, dv, F)


def z1_smearing_bracket(curve: SineCurve, f, h, kappa: float = 1.0, nodes: int = 512) -> dict:
    """{F, H} for F = int f(v) z1(v) dv, H = int h(v) z1(v) dv, after projecting f, h onto the admissible class
    int f cos(Theta)/v = int f sin(Theta)/v = 0 (frame-mean-zero, Audit 16 I.1), with Pi = +Omega^{-1} on the exact
    Galerkin Omega; against Mogni Eq. (13), -(1/(4 kappa)) int int f(v) h(v') sgn(v - v') cos(Theta(v) - Theta(v'))/(v v')
    (k_d drops out on admissible pairs).  Because cos(Theta - Theta') = cos cos' + sin sin' and the projected smearings
    are frame-mean-zero, Eq. (13) equals -(1/(2 kappa)) int f/v [cos Theta C(v) + sin Theta S(v)] dv with
    C(v) = int_eps^v h cos Theta / v', S(v) likewise: no quadrature across the sgn jump.  'linear' is the same
    expression with Theta -> 0 in the kernel (the linearised sign kernel on the same smearings)."""
    om, (x, v, dv, F) = galerkin_omega(curve, kappa, nodes)
    th = holonomy(curve, v)
    basis_v = np.stack([np.cos(th) / v, np.sin(th) / v])
    gram = (basis_v * dv) @ basis_v.T
    cf = np.linalg.solve(gram, (basis_v * dv) @ f(v))
    ch = np.linalg.solve(gram, (basis_v * dv) @ h(v))

    def proj(fun, coef):
        def out(y):
            t = holonomy(curve, y)
            return fun(y) - coef[0] * np.cos(t) / y - coef[1] * np.sin(t) / y
        return out

    fh, hh = proj(f, cf), proj(h, ch)
    fv, hv = fh(v), hh(v)
    m = len(curve.n)
    dF = np.concatenate([(dv * fv) @ F, np.zeros(m)])
    dH = np.concatenate([(dv * hv) @ F, np.zeros(m)])
    pinv = np.linalg.inv(om)
    galerkin = float(dF @ (0.5 * (pinv - pinv.T)) @ dH)
    cum_c = cumulative(lambda y: hh(y) * np.cos(holonomy(curve, y)) / y, v, curve.eps)
    cum_s = cumulative(lambda y: hh(y) * np.sin(holonomy(curve, y)) / y, v, curve.eps)
    eq13 = -float(np.sum(dv * fv / v * (np.cos(th) * cum_c + np.sin(th) * cum_s))) / (2 * kappa)
    cum_1 = cumulative(lambda y: hh(y) / y, v, curve.eps)
    total_h = float(np.sum(dv * hv / v))
    linear = -float(np.sum(dv * fv / v * (2 * cum_1 - total_h))) / (4 * kappa)
    means = [float(np.sum(dv * fv * basis_v[0])), float(np.sum(dv * fv * basis_v[1])),
             float(np.sum(dv * hv * basis_v[0])), float(np.sum(dv * hv * basis_v[1]))]
    return {"galerkin": galerkin, "eq13": eq13, "linear": linear, "means": means}


# ---------------------------------------------------------------------------
# Ensembles: Audit 16's L2 vacuum (re-implemented) and bounded-focusing families
# ---------------------------------------------------------------------------


def _basis(points, modes: int, eps: float):
    u = (points - eps) / (1 - eps)
    n = np.arange(1, modes + 1, dtype=float)
    s = math.sqrt(2) * np.sin(np.pi * np.outer(u, n))
    ds = math.sqrt(2) * np.pi * n * np.cos(np.pi * np.outer(u, n)) / (1 - eps)
    return s / points[:, None], ds / points[:, None] - s / points[:, None] ** 2


def vacuum_ensemble(modes: int, s_area: float, samples: int = 1500, seed: int = 16, eps: float = EPS):
    """Audit 16's L2 vacuum (exact_bracket.vacuum_kernel_statistics, re-implemented): Gaussian coefficients with
    covariance (1/2)|Pi_0| per polarisation, Pi_0 = +Omega(0)^{-1}, kappa = s/(20 pi), fixed seed.  Returns (C1, C2)."""
    kappa = s_area / (20 * math.pi)
    om, _ = galerkin_omega(SineCurve(np.zeros(modes), np.zeros(modes), eps), kappa, nodes=8 * ((4 * modes + 96) // 8 + 1))
    pinv = np.linalg.inv(om)
    p0 = (0.5 * (pinv - pinv.T))[:modes, :modes]
    w, u = np.linalg.eigh(p0.T @ p0)
    cov = 0.5 * (u * np.sqrt(np.clip(w, 0, None))) @ u.T
    chol = np.linalg.cholesky(cov + 1e-14 * np.trace(cov) * np.eye(modes))
    rng = np.random.default_rng(seed)
    return chol @ rng.standard_normal((modes, samples)), chol @ rng.standard_normal((modes, samples))


def ensemble_cells(C1, C2, a: float, b: float, cells: int, eps: float = EPS, max_panel: float = 0.004):
    """Per sample: cell rotations dTheta_k on M equal cells of [a, b], the cell integrals int_{I_k} w m^2, and
    Xi2 on [a, b].  m = e^{z1} d_v z2.  Columns index samples."""
    modes = C1.shape[0]
    edges = np.linspace(a, b, cells + 1)
    per = max(1, math.ceil((b - a) / cells / max_panel))
    x8, w8 = np.polynomial.legendre.leggauss(8)
    sub = np.linspace(0, 1, per + 1)
    rel = (sub[:-1, None] + (sub[1:] - sub[:-1])[:, None] * (x8[None, :] + 1) / 2).ravel()
    relw = ((sub[1:] - sub[:-1])[:, None] * w8[None, :] / 2).ravel()
    width = (b - a) / cells
    pts = (edges[:-1, None] + width * rel[None, :]).ravel()
    wts = np.tile(width * relw, cells)
    F, dF = _basis(pts, modes, eps)
    m = np.exp(F @ C1) * (dF @ C2)
    q = m.shape[0] // cells
    dth = (wts[:, None] * m).reshape(cells, q, -1).sum(axis=1)
    wm2 = (wts[:, None] * pts[:, None] * m**2).reshape(cells, q, -1).sum(axis=1)
    return dth, wm2


def ensemble_scale_separation(C1, C2, a: float, b: float, cells: int, eps: float = EPS) -> dict:
    """Sample-wise D_M = sum_k (1 - cos dTheta_k) against the sample-wise bound (delta/(2a)) int_a^b w m^2,
    the macroscopic <cos dTheta(a, b)> (Audit 16's diagonal kernel factor) and the mean Xi2 on [a, b]."""
    dth, wm2 = ensemble_cells(C1, C2, a, b, cells, eps)
    defect = np.sum(1 - np.cos(dth), axis=0)
    bound = (b - a) / cells / (2 * a) * np.sum(wm2, axis=0)
    macro = np.sum(dth, axis=0)
    return {"defect": defect, "bound": bound, "mean_cos_macro": float(np.mean(np.cos(macro))),
            "rms_macro": float(np.sqrt(np.mean(macro**2))), "xi2": 0.25 * np.sum(wm2, axis=0)}
