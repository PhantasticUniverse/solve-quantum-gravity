"""Pytest witnesses for Audit 14 (C10), part 2: a real-time 0+1D Schwinger-Keldysh analogue of Sec. 6.

arXiv:2611.34924v1, Eqs. (6.1)-(6.3) p. 52, (6.6), (6.9)-(6.13) p. 53, (6.16) p. 54 and (D.3) p. 69.
Exact quantum dynamics (sinc DVR, exact eigen-decomposition) is compared with the paper's one-loop
construction built from the classical solution map.  The remainder exponents are four-point least-squares
log-log fits on the hbar ladder 1/20, 1/40, 1/80, 1/160 at t = 0.75, 1.5, 2.25 and 3.0.
"""

from __future__ import annotations

import numpy as np

from sk_oscillator import (
    HBAR_LADDER,
    SAMPLE_STEPS,
    asymptotic_fit,
    backreaction_residual,
    backreaction_scan,
    classical_flow,
    gauss_legendre,
    grid_size,
    loglog_slope,
    one_loop_from_flow,
    quantum_moments,
    quantum_system,
    retarded_duhamel_q1,
    sk_generating_functional,
    sk_W,
    wightman,
)


def test_sk_generating_functional_unitarity_and_source_derivatives():
    """(D.3) on the closed time path: Z[j, j] = 1 (unitarity), -i hbar d_{j+} log Z = int <q> over the source
    window, and d_{j+} d_{j-} W = -(i/hbar) int int <q(t') q(t)>_c (Wightman ordering, backward branch left)."""
    hb = 1 / 20
    S = quantum_system(hb)
    T = 3.0
    wp, wm = (0.6, 0.3), (1.4, 0.3)
    for j in (0.3, -0.7):
        assert abs(sk_generating_functional(S, j, j, wp, wp, T) - 1) < 1e-13
        assert abs(sk_generating_functional(S, j, j, wm, wm, T) - 1) < 1e-13
    assert abs(sk_generating_functional(S, 0.3, 0.0, wp, wm, T) - 1) > 1e-3
    h = 1e-4
    d1 = (sk_W(S, h, 0, wp, wm, T) - sk_W(S, -h, 0, wp, wm, T)) / (2 * h)
    tg, wg = gauss_legendre(wp[0], wp[0] + wp[1])
    window_mean = sum(w * quantum_moments(S, t)["qbar"] for t, w in zip(tg, wg))
    assert abs(d1 - window_mean) < 1e-9
    h = 1e-3
    d2 = (
        sk_W(S, h, h, wp, wm, T) - sk_W(S, h, -h, wp, wm, T) - sk_W(S, -h, h, wp, wm, T) + sk_W(S, -h, -h, wp, wm, T)
    ) / (4 * h * h)
    tgm, wgm = gauss_legendre(wm[0], wm[0] + wm[1])
    conn = sum(w1 * w2 * wightman(S, t2, t1) for t1, w1 in zip(tg, wg) for t2, w2 in zip(tgm, wgm))
    assert abs(d2 + 1j / hb * conn) < 1e-8
    assert abs(conn.imag) > 1e-4


def test_ehrenfest_shift_identity_and_classical_trajectory_at_leading_order():
    """Operator form of (4.2d) -> (6.3): d^2<q>/dt^2 (spectral) = -<V'(q)> to < 1e-10 at every hbar and t,
    and <q(t)> - q_cl(t) = O(hbar) (it divided by hbar converges to the (6.9a) coefficient q1), so the classical
    trajectory of (6.1b) solves E[q] = 0 at leading order."""
    rows = backreaction_scan()
    for row in rows.values():
        assert abs(row["ehrenfest"]) < 1e-10
        assert row["edge_weight"] < 1e-10
    for k in SAMPLE_STEPS:
        ratios = [rows[(hb, k)]["mean_shift"] / hb for hb in HBAR_LADDER]
        q1 = rows[(HBAR_LADDER[0], k)]["q1"]
        for hb, r in zip(HBAR_LADDER, ratios):
            assert abs(r - q1) < 0.5 * hb
        assert abs(q1) > 0.1


def test_one_loop_mean_eq_6_9a_and_retarded_solution_eq_6_16():
    """(6.9a) and (6.16): hbar q1 = (1/2) Sigma^{IJ} d_I d_J q from second variations, and q1 equals the retarded
    solution -G_R <E2[h,h]>_G / hbar of E1 (source per unit hbar; to 1e-11, Delta g0 = 0); the exact quantum mean
    obeys <q> - q0 - hbar q1 = O(hbar^2) (four-point log-log fit exponent in [1.9, 2.1] at each t); the RK4 flow is
    converged to < 1e-10 under dt halving."""
    ts, ys = classical_flow()
    _, ys_fine = classical_flow(dt=5e-4)
    assert np.abs(ys[-1] - ys_fine[-1]).max() < 1e-10
    q1, _ = one_loop_from_flow(ys)
    q1_ret = retarded_duhamel_q1(ts, ys)
    for k in SAMPLE_STEPS:
        assert abs(q1_ret[k] - q1[k]) < 1e-11
        assert abs(q1[k]) > 0.1
    rows = backreaction_scan()
    for k in SAMPLE_STEPS:
        rem = [rows[(hb, k)]["mean_remainder"] for hb in HBAR_LADDER]
        assert 1.9 < loglog_slope(HBAR_LADDER, rem) < 2.1


def test_connected_wightman_function_eq_6_10():
    """(6.10): the exact connected <q(t) q(t')>_c equals d_I q(t) (Sigma^{IJ} + (i hbar/2) J^{IJ}) d_J q(t') + O(hbar^2)
    for three ordered and anti-ordered time pairs (four-point log-log fit exponent in [1.9, 2.1]); the commutator
    term is required (dropping it leaves an O(hbar) error)."""
    ts, ys = classical_flow()
    Jsym = np.array([[0.0, 1.0], [-1.0, 0.0]])
    pairs = [(750, 1500), (1500, 2250), (2250, 750)]
    res = {p: [] for p in pairs}
    res_nc = {p: [] for p in pairs}
    for hb in HBAR_LADDER:
        S = quantum_system(hb)
        for k, kp in pairs:
            w = wightman(S, ts[k], ts[kp])
            dk, dkp = ys[k, 2:4], ys[kp, 2:4]
            sym = dk @ ((hb / 2) * np.eye(2)) @ dkp
            pred = sym + dk @ (0.5j * hb * Jsym) @ dkp
            res[(k, kp)].append(abs(w - pred))
            res_nc[(k, kp)].append(abs(w - sym))
    for p in pairs:
        assert 1.9 < loglog_slope(HBAR_LADDER, res[p]) < 2.1
        assert 0.95 < loglog_slope(HBAR_LADDER, res_nc[p]) < 1.05


def test_backreaction_eq_6_13_remainder_is_O_hbar2_and_quadratic_source_is_needed():
    """0+1D analogue of (6.13): E[qbar] + <E2[h,h]>_G = qbar'' + V'(qbar) + V'''(q0) G / 2, with exact quantum qbar
    and both E2 and G taken about the classical background q0 (convention 6.11), is O(hbar^2) (four-point log-log
    fit exponent in [1.9, 2.1] at each t); without <E2[h,h]>_G the residual is O(hbar) with coefficient
    -V'''(q0) G / (2 hbar) (agreement within 2 hbar); at hbar = 1/160 and t = 1.5, 3 a 1.3x larger DVR grid changes
    R by < 1e-10."""
    rows = backreaction_scan()
    for k in SAMPLE_STEPS:
        R = [rows[(hb, k)]["R"] for hb in HBAR_LADDER]
        assert 1.9 < loglog_slope(HBAR_LADDER, R) < 2.1
        for hb in HBAR_LADDER:
            row = rows[(hb, k)]
            assert abs(row["R_bare"] / hb - row["source_coefficient"]) < 2 * hb
        assert abs(rows[(HBAR_LADDER[-1], k)]["source_coefficient"]) > 0.2
    ts, ys = classical_flow()
    _, G = one_loop_from_flow(ys)
    hb = HBAR_LADDER[-1]
    S1 = quantum_system(hb)
    S2 = quantum_system(hb, n=int(1.3 * grid_size(hb)), L=3.6)
    for k in (1500, 3000):
        a = quantum_moments(S1, ts[k])
        b = quantum_moments(S2, ts[k])
        Ra = backreaction_residual(ys[k, 0], a["qbar"], a["qdd"], hb * G[k])
        Rb = backreaction_residual(ys[k, 0], b["qbar"], b["qdd"], hb * G[k])
        assert abs(Ra - Rb) < 1e-10


def test_O_hbar2_remainder_matches_moyal_cumulant_closure():
    """The O(hbar^2) remainder of the (6.13) analogue (E2 about q0) is predicted by the exact Moyal moment hierarchy
    closed at third cumulants: exact minus closure is O(hbar^3) (four-point log-log fit exponent > 2.8); dropping the
    hbar^2 Moyal term (the O(hbar^2) correction of (6.1a)) leaves a mismatch a hbar^2 + b hbar^3 (two-term fit within
    1% at all four hbar, |a| > 1e-3)."""
    rows = backreaction_scan()
    for k in SAMPLE_STEPS:
        diff = [rows[(hb, k)]["R"] - rows[(hb, k)]["R_closure"] for hb in HBAR_LADDER]
        assert loglog_slope(HBAR_LADDER, diff) > 2.8
        diff_nm = [rows[(hb, k)]["R"] - rows[(hb, k)]["R_closure_no_moyal"] for hb in HBAR_LADDER]
        coeffs, worst = asymptotic_fit(HBAR_LADDER, diff_nm, (2, 3))
        assert worst < 0.01
        assert abs(coeffs[0]) > 1e-3
