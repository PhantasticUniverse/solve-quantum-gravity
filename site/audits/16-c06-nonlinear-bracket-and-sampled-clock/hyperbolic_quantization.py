"""Audit 16 (C06 / T01), Part I.2: an exact-symplectic finite truncation of the SL(2,R)/SO(2) clock, quantised.

arXiv:2611.34924v1, Eqs. (3.26c), (3.42c), (4.21a-c), (4.22), (4.26), Sec. 5.1 / (C.11) cutoff min(Xi, Xi_*).

Truncation ("geodesic finite elements").  Restrict the exact potential alpha = kappa int v^2 g(zdot, dz) dv to
curves that are piecewise geodesics of H^2 = SL(2,R)/SO(2) with vertices z_i = z(v_i), z_0 = z_{n+1} = o fixed
(x(eps) = x(1) = 0 as in Audit 08).  Along a geodesic g(zdot, J) is linear in v for every Jacobi field J, so the
restriction is exact:
    alpha_lat = sum_i kappa [ b_i dS_i - m_i d_1 S_i . dz_i ],  S_i = (1/2) d(z_i, z_{i+1})^2,
    m_i = (v_i^2 + v_i v_{i+1} + v_{i+1}^2)/3,  b_i = (1/dv) int v^2 t dv,
    Omega_lat = sum_i kappa m_i d(-d_1 S_i . dz_i)   (a sum of generating-function 'link' forms).
Each link form equals dp_i^- ^ dz_i = dp_{i+1}^+ ^ dz_{i+1} with p_i^- = kappa m_i log_{z_i} z_{i+1} (as covector),
so for n even the chart Q = (z_2, z_4, ..., z_{n-2}, z_{n-1}), P = (p_2^+ + p_2^-, ..., p_{n-1}^-) is a GLOBAL
Darboux chart (H^2 is Cartan-Hadamard, exp is a global diffeomorphism).  The flat analogue is linear finite
elements with Omega_0.  The clock (3.26c) on a geodesic link is (1/4) d_i^2 (v_i + v_{i+1})/(2 dv).

Quantisation (n = 2, one link between the free vertices, the M = 2 analogue of Audit 08): L^2(H^2), Q = z_1,
P = kappa m_1 log_{z_1} z_2 conjugate; |P|^2 -> -Laplace-Beltrami (the SL(2,R) Casimir on functions, spectrum
[1/4, inf)), z_2 = exp_{z_1}(P/(kappa m_1)) -> e^{iH} z_1 e^{-iH} with H = -Delta/(2 kappa m_1) (time-one geodesic
flow; exact Egorov in the flat case).  Every operator is SO(2)-invariant, so it is block-diagonal in angular
momentum; each block is a symmetric finite-volume radial discretisation on a geodesic disc of radius R.
"""

from __future__ import annotations

import math

import numpy as np
import sympy as sp

from exact_bracket import poisson_from_omega

# ---------------------------------------------------------------------------
# A. H^2 geometry in the paper's coordinates (z^1, z^2): upper half plane y = e^{-z^1}, x = z^2
# ---------------------------------------------------------------------------


def _build_reference_functions():
    """SymPy/lambdify REFERENCE for S = (1/2) d^2 via d = acosh(cosh d): exact away from the diagonal, but its
    derivatives evaluate a removable 0/0 at z = w (NaN).  Used only to cross-check the stable formulas below."""
    a1, a2, b1, b2 = sp.symbols("a1 a2 b1 b2", real=True)
    # cosh d = 1 + |w - z|^2_E / (2 y_z y_w) in the upper half plane
    yz, yw = sp.exp(-a1), sp.exp(-b1)
    ch = 1 + ((a2 - b2) ** 2 + (yz - yw) ** 2) / (2 * yz * yw)
    d = sp.acosh(ch)
    S = d**2 / 2
    grad1 = [sp.diff(S, s) for s in (a1, a2)]
    grad2 = [sp.diff(S, s) for s in (b1, b2)]
    mixed = [[sp.diff(S, s, t) for t in (b1, b2)] for s in (a1, a2)]
    args = (a1, a2, b1, b2)
    return sp.lambdify(args, grad1, "numpy"), sp.lambdify(args, grad2, "numpy"), sp.lambdify(args, mixed, "numpy")


_REF_GRAD1, _REF_GRAD2, _REF_MIXED = _build_reference_functions()


def reference_derivatives_S(z, w) -> dict:
    """Unstabilised SymPy derivatives of S (NaN at z = w); for cross-checks only."""
    args = (z[0], z[1], w[0], w[1])
    return {"grad1": np.array(_REF_GRAD1(*args), dtype=float), "grad2": np.array(_REF_GRAD2(*args), dtype=float),
            "mixed": np.array(_REF_MIXED(*args), dtype=float)}


def _t_and_derivatives(z, w):
    """t = cosh d(z, w) - 1 = cosh(z1 - w1) - 1 + (1/2) e^{z1 + w1} (z2 - w2)^2 (no cancellation), with its gradients
    in z and w and the mixed Hessian d_z d_w t."""
    d1, d2 = z[0] - w[0], z[1] - w[1]
    e = math.exp(z[0] + w[0])
    q = 0.5 * e * d2 * d2
    sh = math.sinh(d1)
    t = 2 * math.sinh(d1 / 2) ** 2 + q
    tz = np.array([sh + q, e * d2])
    tw = np.array([-sh + q, -e * d2])
    tzw = np.array([[-math.cosh(d1) + q, -e * d2], [e * d2, -e]])
    return t, tz, tw, tzw


def _psi_and_derivative(t: float) -> tuple[float, float, float]:
    """d = acosh(1 + t), psi = dS/dt = d/sinh d and psi' = d psi/dt = (sinh d - d cosh d)/sinh^3 d, with their
    removable singularities at d = 0 resolved by Taylor series (psi(0) = 1, psi'(0) = -1/3)."""
    d = math.log1p(t + math.sqrt(t * (2 + t)))
    d2 = d * d
    if d < 1e-2:
        psi = 1 - d2 / 6 + 7 * d2**2 / 360 - 31 * d2**3 / 15120
    else:
        psi = d / math.sinh(d)
    if d < 0.1:
        dpsi = -1 / 3 + 2 * d2 / 15 - 2 * d2**2 / 63 + 4 * d2**3 / 675 - 2 * d2**4 / 2079
    else:
        dpsi = (math.sinh(d) - d * math.cosh(d)) / math.sinh(d) ** 3
    return d, psi, dpsi


def hyp_distance(z, w) -> float:
    return _psi_and_derivative(_t_and_derivatives(z, w)[0])[0]


def grad_S(z, w, which: int, curved: bool = True) -> np.ndarray:
    """Coordinate gradient of S = (1/2) d(z, w)^2 in its first (which=1) or second argument; flat: (1/2)|z - w|^2.
    Curved: grad S = psi(t) grad t, smooth through the diagonal (exactly 0 at z = w)."""
    if not curved:
        return np.asarray(z) - np.asarray(w) if which == 1 else np.asarray(w) - np.asarray(z)
    t, tz, tw, _ = _t_and_derivatives(z, w)
    return _psi_and_derivative(t)[1] * (tz if which == 1 else tw)


def mixed_hessian_S(z, w, curved: bool = True) -> np.ndarray:
    """d^2 S / dz^a dw^b = psi(t) d_z d_w t + psi'(t) d_z t (x) d_w t; equals -g(z) = -diag(1, e^{2 z1}) at z = w."""
    if not curved:
        return -np.eye(2)
    t, tz, tw, tzw = _t_and_derivatives(z, w)
    _, psi, dpsi = _psi_and_derivative(t)
    return psi * tzw + dpsi * np.outer(tz, tw)


def _uhp(z):
    return np.array([z[1], math.exp(-z[0])])  # (x, y)


def _from_uhp(p):
    return np.array([-math.log(p[1]), p[0]])


def _to_hyperboloid(z):
    x, y = _uhp(z)
    return np.array([(x * x + y * y + 1) / (2 * y), x / y, (x * x + y * y - 1) / (2 * y)])


def _from_hyperboloid(X):
    # inverse of the map above: y = 1/(X0 - X2), x = X1 y
    y = 1.0 / (X[0] - X[2])
    return _from_uhp(np.array([X[1] * y, y]))


def _minkowski(a, b):
    return a[0] * b[0] - a[1] * b[1] - a[2] * b[2]


def geodesic_point(z, w, t: float) -> np.ndarray:
    """Point at fraction t along the H^2 geodesic from z to w (hyperboloid model)."""
    X, Y = _to_hyperboloid(z), _to_hyperboloid(w)
    ch = max(1.0, _minkowski(X, Y))
    d = math.acosh(ch)
    if d < 1e-14:
        return np.array(z, dtype=float)
    return _from_hyperboloid((math.sinh((1 - t) * d) * X + math.sinh(t * d) * Y) / math.sinh(d))


def hyperboloid_differential(z, vel) -> np.ndarray:
    """Analytic differential of the embedding z -> X(z) applied to a coordinate velocity: with x = z2, y = e^{-z1},
    dx = vel_2 and dy = -y vel_1, dX = (x/y, 1/y, x/y) dx + ((y^2 - x^2 - 1)/(2y^2), -x/y^2, (y^2 - x^2 + 1)/(2y^2)) dy.
    The embedding is isometric, so <dX, X> = 0 and -<dX, dX> = vel_1^2 + e^{2 z1} vel_2^2 (Minkowski) exactly."""
    x, y = _uhp(z)
    dx, dy = vel[1], -y * vel[0]
    return np.array([x / y * dx + (y * y - x * x - 1) / (2 * y * y) * dy,
                     dx / y - x / (y * y) * dy,
                     x / y * dx + (y * y - x * x + 1) / (2 * y * y) * dy])


def exp_from_covector(z, p, curved: bool = True) -> np.ndarray:
    """exp_z(g^{-1} p): the point reached from z with initial velocity g^{-1}p in unit time, cosh(s) X + sinh(s)/s dX
    on the hyperboloid with the analytic tangent dX (no renormalisation: |dX| = s by isometry, so tiny or repeated
    links stay finite and exact to rounding)."""
    if not curved:
        return np.asarray(z) + np.asarray(p)
    vel = np.array([p[0], math.exp(-2 * z[0]) * p[1]])  # g^{-1} p, g = diag(1, e^{2 z1})
    speed = math.hypot(vel[0], math.exp(z[0]) * vel[1])
    if speed == 0.0:
        return np.array(z, dtype=float)
    return _from_hyperboloid(math.cosh(speed) * _to_hyperboloid(z)
                             + math.sinh(speed) / speed * hyperboloid_differential(z, vel))


# ---------------------------------------------------------------------------
# B. Exactness of the geodesic-element restriction and the global Darboux chart
# ---------------------------------------------------------------------------


def link_weights(vs: np.ndarray) -> dict:
    v0, v1 = vs[:-1], vs[1:]
    dv = v1 - v0
    m = (v0**2 + v0 * v1 + v1**2) / 3  # (1/dv) int v^2 dv
    b = v0**2 / 2 + 2 * v0 * dv / 3 + dv**2 / 4  # (1/dv) int v^2 t dv, t = (v - v0)/dv
    a = m - b
    return {"dv": dv, "m": m, "a": a, "b": b, "clock": (v0 + v1) / (8 * dv)}


def continuum_alpha_on_geodesic(z, w, dz, dw, v0: float, v1: float, kappa: float = 1.0, nodes: int = 64,
                                h: float = 1e-6) -> float:
    """kappa int_{v0}^{v1} v^2 g(zdot, J) dv along the geodesic from z to w, J = d/d eps of the geodesic from
    z + eps dz to w + eps dw (central differences), Gauss-Legendre in v."""
    x, wq = np.polynomial.legendre.leggauss(nodes)
    t = (x + 1) / 2
    dv = v1 - v0
    tot = 0.0
    for tk, wk in zip(t, wq):
        p0 = geodesic_point(z, w, tk)
        pp = geodesic_point(np.asarray(z) + h * np.asarray(dz), np.asarray(w) + h * np.asarray(dw), tk)
        pm = geodesic_point(np.asarray(z) - h * np.asarray(dz), np.asarray(w) - h * np.asarray(dw), tk)
        J = (pp - pm) / (2 * h)
        dt = 1e-6
        vel = (geodesic_point(z, w, min(1, tk + dt)) - geodesic_point(z, w, max(0, tk - dt))) / (
            min(1, tk + dt) - max(0, tk - dt)) / dv
        g = np.array([1.0, math.exp(2 * p0[0])])
        vv = v0 + dv * tk
        tot += wk / 2 * dv * vv**2 * float(np.sum(g * vel * J))
    return kappa * tot


def lattice_alpha_on_link(z, w, dz, dw, v0: float, v1: float, kappa: float = 1.0, curved: bool = True) -> float:
    """alpha_lat on one link: kappa [ -a d_1 S . dz + b d_2 S . dw ] (a = m - b)."""
    lw = link_weights(np.array([v0, v1]))
    return kappa * (-lw["a"][0] * float(grad_S(z, w, 1, curved) @ dz) + lw["b"][0] * float(grad_S(z, w, 2, curved) @ dw))


def chain_alpha(zs: np.ndarray, vs: np.ndarray, kappa: float = 1.0, curved: bool = True) -> np.ndarray:
    """alpha_lat components along dz_i (i = 1..n) for free vertices zs (n x 2), fixed z_0 = z_{n+1} = o."""
    n = len(zs)
    o = np.zeros(2)
    full = [o] + [np.asarray(z) for z in zs] + [o]
    lw = link_weights(vs)
    out = np.zeros((n, 2))
    for i in range(n + 1):
        z, w = full[i], full[i + 1]
        if 1 <= i <= n:
            out[i - 1] += kappa * (-lw["a"][i]) * grad_S(z, w, 1, curved)
        if 1 <= i + 1 <= n:
            out[i] += kappa * lw["b"][i] * grad_S(z, w, 2, curved)
    return out.ravel()


def chain_omega(zs: np.ndarray, vs: np.ndarray, kappa: float = 1.0, curved: bool = True, h: float = 1e-6) -> np.ndarray:
    """Omega_ij = d_i alpha_j - d_j alpha_i by central differences of the analytic alpha_lat."""
    x0 = np.asarray(zs, dtype=float).ravel()
    dim = len(x0)
    D = np.empty((dim, dim))
    for k in range(dim):
        e = np.zeros(dim)
        e[k] = h
        D[k] = (chain_alpha((x0 + e).reshape(-1, 2), vs, kappa, curved)
                - chain_alpha((x0 - e).reshape(-1, 2), vs, kappa, curved)) / (2 * h)
    return D - D.T


def darboux_chart(zs: np.ndarray, vs: np.ndarray, kappa: float = 1.0, curved: bool = True,
                  chart_curved: bool | None = None) -> np.ndarray:
    """(Q, P) for an even number n of free vertices: Q = (z_2, z_4, ..., z_{n-2}, z_{n-1}),
    P = (p_2^+ + p_2^-, ..., p_{n-2}^+ + p_{n-2}^-, p_{n-1}^-), p_i^- = -kappa m_i d_1 S_i, p_{i+1}^+ = kappa m_i d_2 S_i
    (1-based vertex labels, link i joins z_i and z_{i+1}).  chart_curved=False builds the chart with the flat S
    (negative control)."""
    cc = curved if chart_curved is None else chart_curved
    n = len(zs)
    if n % 2:
        raise ValueError("n must be even")
    lw = link_weights(vs)
    m = lw["m"]
    Z = {i + 1: np.asarray(zs[i], dtype=float) for i in range(n)}

    def pminus(i):
        return -kappa * m[i] * grad_S(Z[i], Z[i + 1], 1, cc)

    def pplus(i):  # at vertex i, from link (i-1, i)
        return kappa * m[i - 1] * grad_S(Z[i - 1], Z[i], 2, cc)

    Q, P = [], []
    if n == 2:
        return np.concatenate([Z[1], pminus(1)])
    for j in range(2, n - 1, 2):
        Q.append(Z[j])
        P.append(pplus(j) + pminus(j))
    Q.append(Z[n - 1])
    P.append(pminus(n - 1))
    return np.concatenate(Q + P)


def darboux_pullback_error(zs: np.ndarray, vs: np.ndarray, kappa: float = 1.0, curved: bool = True,
                           chart_curved: bool | None = None, h: float = 1e-6) -> dict:
    """max |J^T w_can J - Omega_lat| with w_can = [[0, -I], [I, 0]] in (Q, P) order, relative to max |Omega_lat|."""
    x0 = np.asarray(zs, dtype=float).ravel()
    dim = len(x0)
    Jm = np.empty((dim, dim))
    for k in range(dim):
        e = np.zeros(dim)
        e[k] = h
        Jm[:, k] = (darboux_chart((x0 + e).reshape(-1, 2), vs, kappa, curved, chart_curved)
                    - darboux_chart((x0 - e).reshape(-1, 2), vs, kappa, curved, chart_curved)) / (2 * h)
    half = dim // 2
    w = np.block([[np.zeros((half, half)), -np.eye(half)], [np.eye(half), np.zeros((half, half))]])
    om = chain_omega(zs, vs, kappa, curved)
    err = np.abs(Jm.T @ w @ Jm - om).max()
    return {"error": float(err), "scale": float(np.abs(om).max()), "relative": float(err / np.abs(om).max())}


def chart_jacobian(zs: np.ndarray, vs: np.ndarray, kappa: float = 1.0, h: float = 1e-6) -> np.ndarray:
    """d(Q, P)/d(z_1, ..., z_n) by central differences of the analytic chart."""
    x0 = np.asarray(zs, dtype=float).ravel()
    dim = len(x0)
    Jm = np.empty((dim, dim))
    for k in range(dim):
        e = np.zeros(dim)
        e[k] = h
        Jm[:, k] = (darboux_chart((x0 + e).reshape(-1, 2), vs, kappa)
                    - darboux_chart((x0 - e).reshape(-1, 2), vs, kappa)) / (2 * h)
    return Jm


def chart_poisson_matrix(zs: np.ndarray, vs: np.ndarray, kappa: float = 1.0) -> np.ndarray:
    """Poisson brackets of the chart functions, {X^A, X^B} = (J Pi J^T)^{AB} with Pi = +Omega_lat^{-1}
    (poisson_from_omega): the signed canonical-pair regression {Q, P} = +1, {Q, Q} = {P, P} = 0."""
    Jm = chart_jacobian(zs, vs, kappa)
    return Jm @ poisson_from_omega(chain_omega(zs, vs, kappa)) @ Jm.T


def _chart_labels(n: int) -> list[int]:
    return [1] if n == 2 else list(range(2, n - 1, 2)) + [n - 1]


def darboux_inverse(qp: np.ndarray, vs: np.ndarray, n: int, kappa: float = 1.0) -> np.ndarray:
    """Reconstruct the n free vertices from (Q, P) with exp maps (global on H^2, right to left along the chain)."""
    m = link_weights(vs)["m"]
    half = len(qp) // 2
    Q, P = qp[:half].reshape(-1, 2), qp[half:].reshape(-1, 2)
    labels = _chart_labels(n)
    rec = {lab: Q[k] for k, lab in enumerate(labels)}
    last = labels[-1]
    rec[last + 1] = exp_from_covector(rec[last], P[-1] / (kappa * m[last]))  # p^-_{last} = kappa m g log
    for k in range(len(labels) - 2, -1, -1):
        lab = labels[k]
        p_minus = -kappa * m[lab] * grad_S(rec[lab], rec[lab + 1], 1)
        p_plus = P[k] - p_minus  # p^+_lab = -kappa m_{lab-1} g log_{z_lab} z_{lab-1}
        rec[lab - 1] = exp_from_covector(rec[lab], -p_plus / (kappa * m[lab - 1]))
    return np.array([rec[i + 1] for i in range(n)])


def darboux_inverse_roundtrip(zs: np.ndarray, vs: np.ndarray, kappa: float = 1.0) -> float:
    """Max coordinate error of darboux_inverse(darboux_chart(zs))."""
    rec = darboux_inverse(darboux_chart(zs, vs, kappa), vs, len(zs), kappa)
    return float(np.abs(rec - np.asarray(zs)).max())


def momentum_shift_dependence(zs: np.ndarray, vs: np.ndarray, kappa: float = 1.0, h: float = 1e-6) -> dict:
    """For each chart pair (Q_k = z_j, P_k = p_j^+ + p_j^-) with j < n - 1, the link (z_{j-1}, z_j) has length
    |p_j^+|/(kappa m_{j-1}) = |P_k - p_j^-|/(kappa m_{j-1}): a momentum SHIFTED by p_j^- = -kappa m_j d_1 S(z_j, z_{j+1}).
    The shift is a Q-gradient (removable by e^{iG(Q)}) only if z_{j+1} is a chart coordinate.  Returns, per j, the
    max |d p_j^- / d P| over the chart momenta (central differences through darboux_inverse)."""
    n = len(zs)
    m = link_weights(vs)["m"]
    qp0 = darboux_chart(zs, vs, kappa)
    half = len(qp0) // 2
    labels = _chart_labels(n)
    out = {}
    for j in labels[:-1]:
        def shift(qp):
            z = darboux_inverse(qp, vs, n, kappa)
            return -kappa * m[j] * grad_S(z[j - 1], z[j], 1)
        dmax = 0.0
        for k in range(half, len(qp0)):
            e = np.zeros(len(qp0))
            e[k] = h
            dmax = max(dmax, float(np.abs((shift(qp0 + e) - shift(qp0 - e)) / (2 * h)).max()))
        out[j] = dmax
    return out


# ---------------------------------------------------------------------------
# C. Laplace-Beltrami on H^2: Killing algebra, Casimir, gap
# ---------------------------------------------------------------------------


def symbolic_sl2_casimir() -> dict:
    """Killing fields of g = dz1^2 + e^{2 z1} dz2^2 (upper half plane x = z2, y = e^{-z1}): e = d_x,
    h = x d_x + y d_y, f = (x^2 - y^2) d_x + 2 x y d_y.  Checks [h, e] = -e, [h, f] = f, [e, f] = 2 h (sl(2,R)),
    the Casimir h^2 - (e f + f e)/2 acting on functions equals y^2 (d_x^2 + d_y^2) = Delta_LB, Delta_LB in (z1, z2)
    is d_1^2 + d_1 + e^{-2 z1} d_2^2, and e^{z1/2} (-Delta) e^{-z1/2} = -d_1^2 + 1/4 - e^{-2 z1} d_2^2 (gap 1/4)."""
    x, y, z1, z2 = sp.symbols("x y z1 z2", real=True)
    F = sp.Function("F")(x, y)
    E = lambda u: sp.diff(u, x)  # noqa: E731
    Hh = lambda u: x * sp.diff(u, x) + y * sp.diff(u, y)  # noqa: E731
    Ff = lambda u: (x**2 - y**2) * sp.diff(u, x) + 2 * x * y * sp.diff(u, y)  # noqa: E731
    br = lambda A, B: sp.simplify(A(B(F)) - B(A(F)))  # noqa: E731
    he = sp.simplify(br(Hh, E) + E(F)) == 0
    hf = sp.simplify(br(Hh, Ff) - Ff(F)) == 0
    ef = sp.simplify(br(E, Ff) - 2 * Hh(F)) == 0
    cas = sp.simplify(Hh(Hh(F)) - (E(Ff(F)) + Ff(E(F))) / 2 - y**2 * (sp.diff(F, x, 2) + sp.diff(F, y, 2))) == 0
    G = sp.Function("G")(z1, z2)
    lb = sp.exp(-z1) * sp.diff(sp.exp(z1) * sp.diff(G, z1), z1) + sp.exp(-2 * z1) * sp.diff(G, z2, 2)
    lb_ok = sp.simplify(lb - (sp.diff(G, z1, 2) + sp.diff(G, z1) + sp.exp(-2 * z1) * sp.diff(G, z2, 2))) == 0
    # same operator in (x, y): with z1 = -log y, z2 = x
    hfun = sp.Function("h")(z1, z2)
    conj = sp.exp(z1 / 2) * (-(sp.diff(sp.exp(-z1 / 2) * hfun, z1, 2) + sp.diff(sp.exp(-z1 / 2) * hfun, z1)
                               + sp.exp(-2 * z1) * sp.diff(sp.exp(-z1 / 2) * hfun, z2, 2)))
    gap_ok = sp.simplify(conj - (-sp.diff(hfun, z1, 2) + hfun / 4 - sp.exp(-2 * z1) * sp.diff(hfun, z2, 2))) == 0
    killing = []
    g = sp.diag(1 / y**2, 1 / y**2)
    for X in ((1, 0), (x, y), (x**2 - y**2, 2 * x * y)):
        Xv = sp.Matrix(X)
        L = sp.zeros(2, 2)
        co = (x, y)
        for i in range(2):
            for j in range(2):
                L[i, j] = sum(Xv[k] * sp.diff(g[i, j], co[k]) for k in range(2)) + sum(
                    g[k, j] * sp.diff(Xv[k], co[i]) + g[i, k] * sp.diff(Xv[k], co[j]) for k in range(2))
        killing.append(sp.simplify(L) == sp.zeros(2, 2))
    return {"h_e": he, "h_f": hf, "e_f": ef, "casimir_is_laplacian": cas, "laplacian_z_coords": lb_ok,
            "ground_state_transform_gap": gap_ok, "killing": all(killing)}


def radial_laplacian(R: float, N: int, ell: int, curved: bool = True) -> tuple[np.ndarray, np.ndarray]:
    """Symmetric finite-volume -Delta in angular sector ell on the geodesic disc rho < R (Dirichlet at R):
    cell centres rho_i, measure sinh(rho) (flat: rho).  Returns (rho, L) with L acting on sqrt(measure) psi."""
    h = R / N
    rho = (np.arange(N) + 0.5) * h
    edges = np.arange(N + 1) * h
    S = np.sinh if curved else (lambda t: t)
    wts = S(rho) * h
    s = S(edges)
    main = (s[:-1] + s[1:]) / h
    main[-1] = (s[-2] + 2 * s[-1]) / h
    K = np.diag(main) + np.diag(-s[1:-1] / h, 1) + np.diag(-s[1:-1] / h, -1) + np.diag(ell**2 * h / S(rho))
    iw = 1 / np.sqrt(wts)
    return rho, iw[:, None] * K * iw[None, :]


def laplacian_ground(R: float, N: int, curved: bool) -> float:
    return float(np.linalg.eigvalsh(radial_laplacian(R, N, 0, curved)[1])[0])


# ---------------------------------------------------------------------------
# D. The n = 2 geodesic-element clock: lambda_min(u_*(Xi_*)) flat vs exact-curved
# ---------------------------------------------------------------------------


def _fun_herm(M: np.ndarray, f) -> np.ndarray:
    e, V = np.linalg.eigh(M)
    return (V * f(e)) @ V.conj().T


def link_clock_operators(kappa: float, curved: bool, R: float, N: int, ell: int,
                         vs=(0.1, 0.4, 0.7, 1.0)) -> dict:
    """Cumulative clock operators Xi(v_1), Xi(v_2), Xi(v_3) of the n = 2 geodesic-element truncation in sector ell:
    Xi_1 = c_0 rho^2, Xi_2 = Xi_1 + c_1 (-Delta)/(kappa m_1)^2, Xi_3 = Xi_2 + c_2 e^{iH} rho^2 e^{-iH},
    H = -Delta/(2 kappa m_1), c_i = (v_i + v_{i+1})/(8 dv)."""
    vs = np.asarray(vs, dtype=float)
    lw = link_weights(vs)
    km = kappa * lw["m"][1]
    c = lw["clock"]
    rho, L = radial_laplacian(R, N, ell, curved)
    D = np.diag(rho**2)
    e, V = np.linalg.eigh(L)
    U = (V * np.exp(-1j * e / (2 * km))) @ V.T
    D2 = U.conj().T @ D @ U
    X1 = c[0] * D
    X2 = X1 + c[1] * L / km**2
    X3 = X2 + c[2] * D2
    return {"Xi": [X1, X2, X3], "L": L, "km": km, "c": c, "vs": vs}


def clock_nodes(vs, quadrature: str = "vertex", nodes: int = 16) -> list[tuple[int, float, float]]:
    """Quadrature of u_* = int_{v_0}^{v_n} exp(min(Xi(v), Xi_*)) dv as (link i, fraction s, weight): Xi(v) on link i is
    Xi(v_i) + s(v) (Xi(v_{i+1}) - Xi(v_i)) with s(v) = (v^2 - v_i^2)/(v_{i+1}^2 - v_i^2), the exact (3.26c) clock
    density (v/4)|zdot|^2 of a constant-speed geodesic link.  'vertex': trapezoid on the vertices only (the
    vertex-SAMPLED clock, s in {0, 1}); 'gauss': Gauss-Legendre with `nodes` points on every link (link-integrated)."""
    vs = np.asarray(vs, dtype=float)
    out = []
    if quadrature == "vertex":
        d = np.diff(vs)
        out.append((0, 0.0, d[0] / 2))
        for i in range(len(d)):
            out.append((i, 1.0, (d[i] + (d[i + 1] if i + 1 < len(d) else 0.0)) / 2))
        return out
    if quadrature != "gauss":
        raise ValueError(quadrature)
    x, w = np.polynomial.legendre.leggauss(nodes)
    for i in range(len(vs) - 1):
        v0, v1 = vs[i], vs[i + 1]
        v = v0 + (v1 - v0) * (x + 1) / 2
        for vk, wk in zip(v, w):
            out.append((i, (vk**2 - v0**2) / (v1**2 - v0**2), wk * (v1 - v0) / 2))
    return out


def link_clock_lambda_min(kappa: float, xi_stars, curved: bool, R: float = 10.0, N: int = 300,
                          ells=(0, 1, 2), vs=(0.1, 0.4, 0.7, 1.0), quadrature: str = "vertex",
                          nodes: int = 16) -> dict:
    """lambda_min of u_*(Xi_*) = sum_k w_k exp(min(Xi(v_k), Xi_*)) for every cap in xi_stars, minimised over angular
    sectors (each quadrature operator is diagonalised once and reused for all caps).  Also returns the double-precision
    floor eps_mach ||u_*|| per cap: lambda_min is resolved only where it exceeds this floor by a wide margin (for
    Xi_* >~ 30 at these couplings it does not).  Every finite matrix saturates for Xi_* > lambda_max(Xi(v_n))."""
    caps = np.atleast_1d(np.asarray(xi_stars, dtype=float))
    qnodes = clock_nodes(vs, quadrature, nodes)
    per = {}
    floor = np.zeros(len(caps))
    lam_max = 0.0
    for ell in ells:
        ops = link_clock_operators(kappa, curved, R, N, ell, vs)
        X = [np.zeros((N, N))] + ops["Xi"]
        lam_max = max(lam_max, float(np.linalg.eigvalsh((X[-1] + X[-1].conj().T) / 2)[-1]))
        eig = []
        for i, sfrac, wk in qnodes:
            Xi = X[i] + sfrac * (X[i + 1] - X[i])
            e, V = np.linalg.eigh((Xi + Xi.conj().T) / 2)
            eig.append((wk, e, V))
        vals = []
        for c, cap in enumerate(caps):
            T = sum((V * (wk * np.exp(np.minimum(e, cap)))) @ V.conj().T for wk, e, V in eig)
            T = (T + T.conj().T) / 2
            ev = np.linalg.eigvalsh(T)
            vals.append(float(ev[0]))
            floor[c] = max(floor[c], np.finfo(float).eps * float(np.abs(ev).max()))
        per[ell] = vals
    lam = [min(per[ell][c] for ell in ells) for c in range(len(caps))]
    return {"lambda_min": lam, "per_ell": per, "fp_floor": floor.tolist(), "lambda_max_xi_end": lam_max,
            "caps": caps.tolist()}


def kappa_from_area(s_area: float, j: int = 2) -> float:
    """Audit 08's coupling kappa = s/(4 pi (2j + 1))."""
    return s_area / (4 * math.pi * (2 * j + 1))
