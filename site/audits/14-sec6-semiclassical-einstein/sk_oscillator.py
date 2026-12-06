"""Real-time 0+1D Schwinger-Keldysh analogue of Sec. 6 (arXiv:2611.34924v1, pp. 51-54).

Model: H_c = p^2/2 + V(q), V = q^2/2 + lam q^3/3 + g q^4/4 (Weyl quantised, so Q(H_c) has no
ordering ambiguity), incoming coherent state centred at phi_0 = (q0, p0) with
Sigma^{IJ} = (hbar/2) delta^{IJ} (Eq. 6.6) and J^{IJ} = {phi^I, phi^J} (Eq. 6.10).

The 0+1D dictionary used throughout:

* "metric"            g(t) = q(t) on the classical trajectory through the incoming data phi;
* field equation      E[q] = q'' + V'(q)  (so E[q0 + eps h] = eps E1[h] + eps^2 E2[h, h] + ...);
* E1[h] = h'' + V''(q0) h,  E2[h, h] = V'''(q0) h^2 / 2  (Eq. 6.11 convention);
* graviton two-point  G(t, t') = d_I q(t) Sigma^{IJ} d_J q(t')  (Eq. 6.9b).

Exact quantum dynamics uses a sinc discrete-variable representation (Colbert-Miller) and exact
eigen-decomposition, so time evolution and second time derivatives are spectral.  The O(hbar^2)
remainder is also predicted independently from the exact Moyal moment hierarchy (the quartic V
makes the Moyal bracket terminate at hbar^2) closed at third cumulants.
"""

from __future__ import annotations

import functools
import math

import numpy as np
import sympy as sp

LAM = 0.5
G4 = 0.25
Q0 = 1.0
P0 = 0.5


def V(q):
    return q**2 / 2 + LAM * q**3 / 3 + G4 * q**4 / 4


def dV(q):
    return q + LAM * q**2 + G4 * q**3


def d2V(q):
    return 1.0 + 2 * LAM * q + 3 * G4 * q**2


def d3V(q):
    return 2 * LAM + 6 * G4 * q


D4V = 6 * G4

# ---------------------------------------------------------------------------------------------
# Classical solution map phi -> q(t; phi) and its first and second variations
# ---------------------------------------------------------------------------------------------

_PAIRS = [(0, 0), (0, 1), (1, 1)]


def _flow_rhs(y):
    q, p = y[0], y[1]
    jq, jp = y[2:4], y[4:6]
    hq = y[6:9]
    out = np.empty(12)
    out[0] = p
    out[1] = -dV(q)
    out[2:4] = jp
    out[4:6] = -d2V(q) * jq
    out[6:9] = y[9:12]
    out[9:12] = -d2V(q) * hq - d3V(q) * np.array([jq[a] * jq[b] for a, b in _PAIRS])
    return out


def classical_flow(T=3.0, dt=1e-3, q0=Q0, p0=P0):
    """RK4 integration of Hamilton's equations (6.1b) with first and second variations in (q_i, p_i).

    Columns: q, p, dq/dq_i, dq/dp_i, dp/dq_i, dp/dp_i, d2q/(qq, qp, pp), d2p/(qq, qp, pp)."""
    n = int(round(T / dt))
    ys = np.zeros((n + 1, 12))
    y = np.zeros(12)
    y[0], y[1] = q0, p0
    y[2], y[5] = 1.0, 1.0
    ys[0] = y
    for k in range(n):
        k1 = _flow_rhs(y)
        k2 = _flow_rhs(y + dt / 2 * k1)
        k3 = _flow_rhs(y + dt / 2 * k2)
        k4 = _flow_rhs(y + dt * k3)
        y = y + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        ys[k + 1] = y
    return np.linspace(0.0, n * dt, n + 1), ys


def one_loop_from_flow(ys):
    """Per unit hbar: q1 = (1/2) Sigma^{IJ} d_I d_J q / hbar (Eq. 6.9a) and G(t,t)/hbar (Eq. 6.9b)."""
    q1 = 0.25 * (ys[:, 6] + ys[:, 8])
    G = 0.5 * (ys[:, 2] ** 2 + ys[:, 3] ** 2)
    return q1, G


def retarded_duhamel_q1(ts, ys):
    """Eq. (6.16) in 0+1D, per unit hbar: q1 = -int_0^t G_R(t, s) <E2[h,h]>_G(s) / hbar ds, with source
    V'''(q0) G / (2 hbar), G_R(t,s) = [Phi(t) Phi(s)^{-1}]_{qp} the retarded Green function of E1, and
    Delta g0 = 0 because q(0), p(0) are linear in phi."""
    phi = np.stack([np.stack([ys[:, 2], ys[:, 3]], -1), np.stack([ys[:, 4], ys[:, 5]], -1)], -2)
    _, G = one_loop_from_flow(ys)
    source = 0.5 * d3V(ys[:, 0]) * G
    inv = np.linalg.inv(phi)
    out = np.zeros(len(ts))
    dt = ts[1] - ts[0]
    for k in range(2, len(ts), 2):
        gr = (phi[k] @ inv[: k + 1])[:, 0, 1]
        f = gr * source[: k + 1]
        w = np.ones(k + 1)
        w[1:-1:2] = 4.0
        w[2:-1:2] = 2.0
        out[k] = -dt / 3 * np.dot(w, f)
    return out


# ---------------------------------------------------------------------------------------------
# Exact quantum dynamics (sinc DVR)
# ---------------------------------------------------------------------------------------------


def grid_size(hbar, density=7.0):
    return int(math.ceil(density / hbar))


def quantum_system(hbar, n=None, L=3.2):
    """Eigen-decomposition of Q(H_c) on a sinc DVR grid and the incoming coherent state."""
    if n is None:
        n = grid_size(hbar)
    x = np.linspace(-L, L, n)
    dx = x[1] - x[0]
    idx = np.arange(n)
    diff = idx[:, None] - idx[None, :]
    safe = np.where(diff == 0, 1, diff)
    kin = np.where(diff == 0, np.pi**2 / 3, 2.0 * np.where(diff % 2 == 0, 1.0, -1.0) / safe**2)
    H = hbar**2 / (2 * dx**2) * kin + np.diag(V(x))
    E, vec = np.linalg.eigh(H)
    psi0 = (np.pi * hbar) ** -0.25 * np.exp(-((x - Q0) ** 2) / (2 * hbar) + 1j * P0 * (x - Q0) / hbar)
    psi0 = psi0 * np.sqrt(dx)
    psi0 = psi0 / np.linalg.norm(psi0)
    c = vec.T @ psi0
    Qe = vec.T @ (x[:, None] * vec)
    return {"hbar": hbar, "x": x, "E": E, "vec": vec, "c": c, "Qe": Qe, "H": H, "psi0": psi0}


def evolve(sysq, t):
    return sysq["vec"] @ (np.exp(-1j * sysq["E"] * t / sysq["hbar"]) * sysq["c"])


def quantum_moments(sysq, t):
    """<q>, second and third central moments, <V'(q)>, and the spectral d^2<q>/dt^2 = -<[H,[H,q]]>/hbar^2."""
    hb = sysq["hbar"]
    x = sysq["x"]
    E = sysq["E"]
    a = np.exp(-1j * E * t / hb) * sysq["c"]
    psi = sysq["vec"] @ a
    rho = np.abs(psi) ** 2
    qbar = float(np.dot(rho, x))
    dq = x - qbar
    c2 = float(np.dot(rho, dq**2))
    c3 = float(np.dot(rho, dq**3))
    dvbar = float(np.dot(rho, dV(x)))
    Qe = sysq["Qe"]
    comm2 = E**2 * (Qe @ a) - 2 * E * (Qe @ (E * a)) + Qe @ (E**2 * a)
    qdd = -float(np.real(np.vdot(a, comm2))) / hb**2
    tail = float(np.sum(np.abs(psi[:5]) ** 2 + np.abs(psi[-5:]) ** 2))
    return {"qbar": qbar, "c2": c2, "c3": c3, "dVbar": dvbar, "qdd": qdd, "edge_weight": tail}


def wightman(sysq, t, tp):
    """Exact connected <q_H(t) q_H(t')>_c in the incoming state."""
    hb = sysq["hbar"]
    x = sysq["x"]
    vec = sysq["vec"]
    E = sysq["E"]
    psi_t = evolve(sysq, t)
    psi_tp = evolve(sysq, tp)
    v = vec.T @ (x * psi_tp)
    v = vec @ (np.exp(-1j * E * (t - tp) / hb) * v)
    full = np.vdot(psi_t, x * v)
    mt = np.dot(np.abs(psi_t) ** 2, x)
    mtp = np.dot(np.abs(psi_tp) ** 2, x)
    return complex(full - mt * mtp)


# ---------------------------------------------------------------------------------------------
# Schwinger-Keldysh generating functional with window sources (Eq. D.3 normalisation)
# ---------------------------------------------------------------------------------------------


def sk_generating_functional(sysq, jp, jm, win_p, win_m, T):
    """Z[j+, j-] = <psi| U_{j-}^dag U_{j+} |psi> for H - j q switched on in a time window on each branch."""
    hb = sysq["hbar"]
    H = sysq["H"]
    x = sysq["x"]
    E = sysq["E"]
    vec = sysq["vec"]
    psi = sysq["psi0"]

    def U0(v, tau):
        return vec @ (np.exp(-1j * E * tau / hb) * (vec.T @ v))

    def branch(j, win):
        a, tau = win
        Ej, vj = np.linalg.eigh(H - j * np.diag(x))
        v = U0(psi, a)
        v = vj @ (np.exp(-1j * Ej * tau / hb) * (vj.T @ v))
        return U0(v, T - a - tau)

    return complex(np.vdot(branch(jm, win_m), branch(jp, win_p)))


def sk_W(sysq, jp, jm, win_p, win_m, T):
    return -1j * sysq["hbar"] * np.log(sk_generating_functional(sysq, jp, jm, win_p, win_m, T))


def gauss_legendre(a, b, n=24):
    xg, wg = np.polynomial.legendre.leggauss(n)
    return 0.5 * (b - a) * xg + 0.5 * (b + a), 0.5 * (b - a) * wg


# ---------------------------------------------------------------------------------------------
# Moyal moment hierarchy closed at third cumulants (independent O(hbar^2) prediction)
# ---------------------------------------------------------------------------------------------

_MOMENT_KEYS = [(2, 0), (1, 1), (0, 2), (3, 0), (2, 1), (1, 2), (0, 3)]


def _build_closure_rhs(include_moyal):
    qb, pb, hb = sp.symbols("qb pb hb", real=True)
    dq, dp, s, u = sp.symbols("dq dp s u", real=True)
    M = {k: sp.Symbol(f"M{k[0]}{k[1]}", real=True) for k in _MOMENT_KEYS}
    q = qb + dq
    p = pb + dp
    Vs = q**2 / 2 + sp.nsimplify(LAM) * q**3 / 3 + sp.nsimplify(G4) * q**4 / 4
    dVs = sp.diff(Vs, dq)
    d3Vs = sp.diff(Vs, dq, 3)
    Kgen = (M[(2, 0)] * s**2 + 2 * M[(1, 1)] * s * u + M[(0, 2)] * u**2) / 2 + (
        M[(3, 0)] * s**3 + 3 * M[(2, 1)] * s**2 * u + 3 * M[(1, 2)] * s * u**2 + M[(0, 3)] * u**3
    ) / 6
    # every term of Kgen has degree >= 2, so 1 + K + K^2/2 is exact through degree 5
    gen = sp.expand(1 + Kgen + Kgen**2 / 2)

    def central_moment(c, d):
        if c + d == 0:
            return sp.Integer(1)
        if c + d == 1:
            return sp.Integer(0)
        if (c, d) in M:
            return M[(c, d)]
        coeff = gen.coeff(s, c).coeff(u, d)
        return sp.expand(coeff * sp.factorial(c) * sp.factorial(d))

    def expect(expr):
        poly = sp.Poly(sp.expand(expr), dq, dp)
        return sp.expand(sum(cf * central_moment(a, b) for (a, b), cf in poly.terms()))

    mean_dV = expect(dVs)
    pb_dot = -mean_dV
    rhs = [pb, pb_dot]
    for a, b in _MOMENT_KEYS:
        f = dq**a * dp**b
        flow = p * sp.diff(f, dq) - dVs * sp.diff(f, dp)
        if include_moyal:
            flow += hb**2 / 24 * d3Vs * sp.diff(f, dp, 3)
        drift = -sp.diff(f, dq) * pb - sp.diff(f, dp) * pb_dot
        rhs.append(expect(flow + drift))
    args = [qb, pb] + [M[k] for k in _MOMENT_KEYS] + [hb]
    return sp.lambdify(args, rhs, "numpy")


_CLOSURE = {True: _build_closure_rhs(True), False: _build_closure_rhs(False)}


def closure_trajectory(hbar, T=3.0, dt=1e-3, include_moyal=True):
    """RK4 for (qbar, pbar, M20, M11, M02, M30, M21, M12, M03) from the Gaussian incoming state."""
    f = _CLOSURE[include_moyal]
    n = int(round(T / dt))
    y = np.array([Q0, P0, hbar / 2, 0.0, hbar / 2, 0.0, 0.0, 0.0, 0.0])
    out = np.zeros((n + 1, 9))
    out[0] = y

    def rhs(v):
        return np.array(f(*v, hbar), dtype=float)

    for k in range(n):
        k1 = rhs(y)
        k2 = rhs(y + dt / 2 * k1)
        k3 = rhs(y + dt / 2 * k2)
        k4 = rhs(y + dt * k3)
        y = y + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        out[k + 1] = y
    return out


def backreaction_residual(q0, qbar, qdd, G):
    """0+1D analogue of Eq. (6.13): E[qbar] + <E2[h,h]>_G = qbar'' + V'(qbar) + V'''(q0) G / 2, with E2 taken
    about the classical background q0(t) as in the convention (6.11)."""
    return qdd + dV(qbar) + 0.5 * d3V(q0) * G


def closure_residual(state, q0, G):
    """Same residual for a closure state, using qbar'' = -<V'(q)> = -(V' + V''' M20/2 + V'''' M30/6) at the
    closure mean qbar (the closure's own Ehrenfest equation) and E2 about q0."""
    qb, m20, m30 = state[0], state[2], state[5]
    qdd = -(dV(qb) + 0.5 * d3V(qb) * m20 + D4V * m30 / 6)
    return backreaction_residual(q0, qb, qdd, G)


def loglog_slope(hbars, values):
    return float(np.polyfit(np.log(np.asarray(hbars)), np.log(np.abs(np.asarray(values))), 1)[0])


HBAR_LADDER = (1 / 20, 1 / 40, 1 / 80, 1 / 160)
SAMPLE_STEPS = (750, 1500, 2250, 3000)


@functools.lru_cache(maxsize=None)
def backreaction_scan():
    """Exact-quantum versus one-loop data on the hbar ladder at t = 0.75, 1.5, 2.25, 3.0 (dt = 1e-3)."""
    ts, ys = classical_flow()
    q1, G = one_loop_from_flow(ys)
    rows = {}
    for hb in HBAR_LADDER:
        S = quantum_system(hb)
        cl = closure_trajectory(hb)
        cln = closure_trajectory(hb, include_moyal=False)
        for k in SAMPLE_STEPS:
            m = quantum_moments(S, ts[k])
            Gt = hb * G[k]
            rows[(hb, k)] = {
                "t": float(ts[k]),
                "ehrenfest": m["qdd"] + m["dVbar"],
                "edge_weight": m["edge_weight"],
                "mean_remainder": m["qbar"] - ys[k, 0] - hb * q1[k],
                "mean_shift": m["qbar"] - ys[k, 0],
                "R": backreaction_residual(ys[k, 0], m["qbar"], m["qdd"], Gt),
                "R_bare": m["qdd"] + dV(m["qbar"]),
                "R_closure": closure_residual(cl[k], ys[k, 0], Gt),
                "R_closure_no_moyal": closure_residual(cln[k], ys[k, 0], Gt),
                "source_coefficient": -0.5 * d3V(ys[k, 0]) * G[k],
                "q1": q1[k],
            }
    return rows


def asymptotic_fit(hbars, values, powers):
    """Least-squares fit values ~ sum_k c_k hbar^{p_k}; returns (coefficients, max relative residual)."""
    h = np.asarray(hbars, dtype=float)
    v = np.asarray(values, dtype=float)
    A = np.stack([h**p for p in powers], 1)
    coeffs, *_ = np.linalg.lstsq(A, v, rcond=None)
    return coeffs, float(np.max(np.abs(A @ coeffs - v) / np.abs(v)))
