"""Pytest witnesses for Audit 16 (C06 / T01), Part I.2: exact-symplectic geodesic-element truncation, quantised on
L^2(H^2).

arXiv:2611.34924v1, Eqs. (3.26c), (3.42c), (4.21a-c), (4.22), (4.26) and the cutoff min(Xi, Xi_*) of Sec. 5.1 /
(C.11).  Vertices v = (0.1, 0.4, 0.7, 1.0) for the n = 2 clock; coupling kappa = s/(20 pi) as in Audit 08.  Random
vertex configurations use fixed seeds.  Every clock number is for the stated regulators: n = 2 vertices, geodesic
disc R, N radial cells, sectors ell <= 3, cap Xi_* <= 20, and either the vertex-sampled (trapezoid) or the
link-integrated (Gauss-Legendre per geodesic link) v-quadrature of u_*.
"""

from __future__ import annotations

import mpmath as mp
import numpy as np

from hyperbolic_quantization import (
    chart_poisson_matrix,
    continuum_alpha_on_geodesic,
    darboux_chart,
    darboux_inverse,
    darboux_inverse_roundtrip,
    darboux_pullback_error,
    exp_from_covector,
    grad_S,
    hyperboloid_differential,
    kappa_from_area,
    laplacian_ground,
    lattice_alpha_on_link,
    link_clock_lambda_min,
    link_clock_operators,
    mixed_hessian_S,
    momentum_shift_dependence,
    radial_laplacian,
    reference_derivatives_S,
    symbolic_sl2_casimir,
)


def test_sl2_killing_algebra_casimir_and_laplace_beltrami_gap_symbolic():
    """The three Killing fields of g = dz1^2 + e^{2z1} dz2^2 close into sl(2,R); the Casimir on functions is the
    Laplace-Beltrami operator d_1^2 + d_1 + e^{-2z1} d_2^2; conjugating -Delta by e^{z1/2} gives
    -d_1^2 + 1/4 - e^{-2z1} d_2^2 >= 1/4 (the hyperbolic spectral gap)."""
    s = symbolic_sl2_casimir()
    assert all(s.values()), s


def test_geodesic_elements_restrict_the_exact_potential_exactly():
    """On a geodesic link the continuum alpha = kappa int v^2 g(zdot, J) dv (Jacobi field J by finite differences of
    geodesic interpolation, 64-point quadrature) equals the lattice form kappa[-a d_1 S . dz + b d_2 S . dw] with
    S = d^2/2 to 1e-8 relative for three seeded links; the flat formula (coordinate differences) misses by > 1e-3."""
    rng = np.random.default_rng(161)
    for _ in range(3):
        z, w, dz, dw = (rng.uniform(-0.9, 0.9, 2) for _ in range(4))
        v0 = rng.uniform(0.1, 0.6)
        v1 = v0 + rng.uniform(0.1, 0.35)
        cont = continuum_alpha_on_geodesic(z, w, dz, dw, v0, v1, kappa=1.3)
        lat = lattice_alpha_on_link(z, w, dz, dw, v0, v1, kappa=1.3)
        assert abs(lat / cont - 1) < 1e-8
        assert abs(lattice_alpha_on_link(z, w, dz, dw, v0, v1, kappa=1.3, curved=False) / cont - 1) > 1e-3


def test_global_darboux_chart_pulls_back_exact_omega():
    """For n = 2, 4, 6 free vertices (seeded, in [-0.8, 0.8]^2) the chart Q = (z_2, ..., z_{n-2}, z_{n-1}),
    P = (p^+ + p^-, ..., p^-_{n-1}) satisfies J^T w_can J = Omega_lat to < 1e-8 relative and inverts by exp maps to
    < 1e-9; a chart built with the flat S on the curved Omega fails by > 30%; the flat model's chart is exact too.
    Signed: with Pi = +Omega_lat^{-1} the chart functions satisfy {Q, P} = +1, {Q, Q} = {P, P} = 0 (to 1e-8)."""
    rng = np.random.default_rng(16)
    for n in (2, 4, 6):
        zs = rng.uniform(-0.8, 0.8, size=(n, 2))
        vs = np.linspace(0.1, 1.0, n + 2)
        assert darboux_pullback_error(zs, vs, kappa=1.3)["relative"] < 1e-8
        assert darboux_pullback_error(zs, vs, kappa=1.3, chart_curved=False)["relative"] > 0.3
        assert darboux_pullback_error(zs, vs, kappa=1.3, curved=False)["relative"] < 1e-8
        assert darboux_inverse_roundtrip(zs, vs, kappa=1.3) < 1e-9
        can = np.block([[np.zeros((n, n)), np.eye(n)], [-np.eye(n), np.zeros((n, n))]])
        assert np.abs(chart_poisson_matrix(zs, vs, kappa=1.3) - can).max() < 1e-8


def test_global_chart_is_smooth_at_coincident_vertices():
    """S = (1/2) d^2 is analytic through z = w, but d acosh evaluates a removable 0/0 there (the SymPy reference
    returns NaN).  The stable form grad S = psi(t) grad t, t = cosh d - 1, psi = d/sinh d, and the mixed Hessian
    psi d_z d_w t + psi' d_z t (x) d_w t: agree with the reference at generic points (1e-13) and with 50-digit mpmath
    derivatives at separations 1e-12 ... 2 (1e-14); vanish exactly at z = w, where d_z d_w S = -g(z).  At the spherical
    background (all vertices at o) the chart is finite with every momentum exactly 0 for n = 2, 4, 6, pulls back
    Omega_lat (1e-8), round-trips, and keeps {Q, P} = +1; likewise with one repeated (zero-length) link.
    INVERSE chart: the exp map uses the analytic embedding differential dX (tangent and isometric, 1e-12; the
    finite-difference tangent of the draft rounded to 0 for tiny links and returned NaN), exp_z(log_z w) = w (1e-12,
    separations 1e-12 ... 1); full forward+inverse round trips (z -> (Q, P) -> z and (Q, P) -> z -> (Q, P), 1e-13
    absolute) on Astra's repeated-first-link n = 6 configuration and, for n = 2, 4, 6, with EVERY link (including the
    two links to o) of length 0 and of length 1e-12."""
    rng = np.random.default_rng(162)
    for _ in range(20):
        z, w = rng.uniform(-1.5, 1.5, 2), rng.uniform(-1.5, 1.5, 2)
        ref = reference_derivatives_S(z, w)
        for got, key in ((grad_S(z, w, 1), "grad1"), (grad_S(z, w, 2), "grad2"), (mixed_hessian_S(z, w), "mixed")):
            assert np.abs(got - ref[key]).max() < 1e-13 * np.abs(ref[key]).max()
    with np.errstate(invalid="ignore", divide="ignore"):
        assert np.isnan(reference_derivatives_S(np.zeros(2), np.zeros(2))["grad1"]).all()

    def s_mp(a1, a2, b1, b2):
        t = mp.cosh(a1 - b1) - 1 + mp.exp(a1 + b1) * (a2 - b2) ** 2 / 2
        return mp.acosh(1 + t) ** 2 / 2

    z, dirn = np.array([0.37, -0.81]), np.array([0.6, -0.8])
    for sep in (1e-12, 1e-8, 1e-4, 1e-2, 0.3, 2.0):
        w = z + sep * dirn
        with mp.workdps(50):
            x = [mp.mpf(float(c)) for c in (*z, *w)]
            g1 = np.array([float(mp.diff(s_mp, x, tuple(int(i == k) for i in range(4)))) for k in (0, 1)])
            hm = np.array([[float(mp.diff(s_mp, x, tuple(int(i == a) + int(i == 2 + b) for i in range(4))))
                            for b in (0, 1)] for a in (0, 1)])
        assert np.abs(grad_S(z, w, 1) - g1).max() < 1e-14 * np.abs(g1).max()
        assert np.abs(mixed_hessian_S(z, w) - hm).max() < 1e-14 * np.abs(hm).max()
    zc = np.array([0.3, -0.2])
    assert np.all(grad_S(zc, zc, 1) == 0) and np.all(grad_S(zc, zc, 2) == 0)
    assert np.abs(mixed_hessian_S(zc, zc) + np.diag([1.0, np.exp(0.6)])).max() < 1e-15
    for n in (2, 4, 6):
        vs = np.linspace(0.1, 1.0, n + 2)
        can = np.block([[np.zeros((n, n)), np.eye(n)], [-np.eye(n), np.zeros((n, n))]])
        configs = [np.zeros((n, 2))]
        if n > 2:
            zr = rng.uniform(-0.8, 0.8, size=(n, 2))
            zr[2] = zr[1]
            configs.append(zr)
        for k, zs in enumerate(configs):
            qp = darboux_chart(zs, vs, kappa=1.3)
            assert np.isfinite(qp).all()
            if k == 0:
                assert np.all(qp == 0)
            assert darboux_pullback_error(zs, vs, kappa=1.3)["relative"] < 1e-8
            assert darboux_inverse_roundtrip(zs, vs, kappa=1.3) < 1e-9
            assert np.abs(chart_poisson_matrix(zs, vs, kappa=1.3) - can).max() < 1e-8

    def minkowski(a, b):
        return a[0] * b[0] - a[1] * b[1] - a[2] * b[2]

    for _ in range(8):
        z, vel = rng.uniform(-1.5, 1.5, 2), rng.uniform(-1, 1, 2) * 10.0 ** rng.uniform(-14, 0)
        x, y = z[1], np.exp(-z[0])
        X = np.array([(x * x + y * y + 1) / (2 * y), x / y, (x * x + y * y - 1) / (2 * y)])
        T = hyperboloid_differential(z, vel)
        speed2 = vel[0] ** 2 + np.exp(2 * z[0]) * vel[1] ** 2
        assert abs(minkowski(T, X)) < 1e-12 * np.sqrt(speed2) and abs(-minkowski(T, T) / speed2 - 1) < 1e-12
        for sep in (1e-12, 1e-6, 1.0):
            w = z + sep * rng.uniform(-1, 1, 2)
            assert np.abs(exp_from_covector(z, -grad_S(z, w, 1)) - w).max() < 1e-12

    def full_roundtrip(zs, vs):
        qp = darboux_chart(zs, vs, kappa=1.3)
        rec = darboux_inverse(qp, vs, len(zs), kappa=1.3)
        assert np.isfinite(qp).all() and np.isfinite(rec).all()
        return max(np.abs(rec - zs).max(), np.abs(darboux_chart(rec, vs, kappa=1.3) - qp).max())

    za = 0.08 * np.array([(1, -2), (1, -2), (3, 1), (-1, 3), (-2, -1), (2, 1)], dtype=float)
    va = np.linspace(0.1, 1.0, 8)
    assert full_roundtrip(za, va) < 1e-13 and darboux_pullback_error(za, va, kappa=1.3)["relative"] < 1e-8
    can6 = np.block([[np.zeros((6, 6)), np.eye(6)], [-np.eye(6), np.zeros((6, 6))]])
    assert np.abs(chart_poisson_matrix(za, va, kappa=1.3) - can6).max() < 1e-8
    for n in (2, 4, 6):
        vs = np.linspace(0.1, 1.0, n + 2)
        for sep in (0.0, 1e-12):
            for link in range(n + 1):  # link i joins vertices i, i + 1 (vertices 0 and n + 1 are o)
                full = np.vstack([np.zeros(2), rng.uniform(-0.8, 0.8, size=(n, 2)), np.zeros(2)])
                moved, anchor = (link + 1, link) if link < n else (n, n + 1)  # place a free vertex at sep from its partner
                full[moved] = full[anchor] + sep * np.array([0.6, -0.8])
                assert full_roundtrip(full[1:-1], vs) < 1e-13


def test_link_momentum_shifts_are_q_gradients_at_n4_but_not_at_n6():
    """In the chart, link (z_{j-1}, z_j) has length |P_k - p_j^-|/(kappa m), shifted by p_j^- = -kappa m_j d_1 S(z_j, z_{j+1}).
    For n = 4 that shift depends only on Q (z_3 is a chart coordinate), so e^{iG(Q)} removes it; for n = 6 the
    shift of the first link depends on the chart momentum P_2 (|d p_2^- / d P| = 0.64, 1.36) because z_3 is reconstructed
    from P_2: the one-factor -Delta floor argument does not extend beyond n = 4 without a multi-mode construction."""
    rng = np.random.default_rng(163)
    for _ in range(2):
        d4 = momentum_shift_dependence(rng.uniform(-0.8, 0.8, (4, 2)), np.linspace(0.1, 1.0, 6), kappa=1.3)
        assert list(d4) == [2] and d4[2] < 1e-9
        d6 = momentum_shift_dependence(rng.uniform(-0.8, 0.8, (6, 2)), np.linspace(0.1, 1.0, 8), kappa=1.3)
        assert list(d6) == [2, 4] and d6[4] < 1e-9 and d6[2] > 0.1


def test_laplace_beltrami_gap_on_geodesic_discs():
    """Dirichlet ground state of -Delta on the geodesic disc rho < R (ell = 0, N = 800): H^2 gives 0.3283, 0.2717,
    0.2558 at R = 10, 20, 40 (above and tending to 1/4), the flat disc gives j_{0,1}^2/R^2 -> 0; the ell = 1, 2 flat
    sectors give j_{ell,1}^2/R^2 (1e-3) and the curved sector ground energies increase with ell."""
    cur = [laplacian_ground(R, 800, True) for R in (10, 20, 40)]
    flat = [laplacian_ground(R, 800, False) for R in (10, 20, 40)]
    assert all(c > 0.25 for c in cur) and cur[0] > cur[1] > cur[2] and cur[2] - 0.25 < 0.01
    for R, f in zip((10, 20, 40), flat):
        assert abs(f * R**2 / 2.404825557695773**2 - 1) < 0.01
    # centrifugal ell^2/sinh^2 term: flat sectors reproduce j_{ell,1}^2 / R^2, curved sectors increase with ell
    for ell, j1 in ((1, 3.831705970207512), (2, 5.135622301840683)):
        f = np.linalg.eigvalsh(radial_laplacian(10.0, 800, ell, False)[1])[0]
        assert abs(f * 100 / j1**2 - 1) < 1e-3
    cur_ell = [np.linalg.eigvalsh(radial_laplacian(10.0, 800, ell, True)[1])[0] for ell in (0, 1, 2)]
    assert cur_ell[0] < cur_ell[1] < cur_ell[2]


def test_vertex_sampled_clock_flat_and_curved_share_the_window():
    """VERTEX-SAMPLED clock (trapezoid in v over the n = 2 vertices; R = 10, N = 300, ell <= 3, Xi_* <= 20):
    lambda_min of u_*(Xi_*) = sum_k w_k exp(min(Xi(v_k), Xi_*)), flat versus EXACT curved (L^2(H^2),
    Laplace-Beltrami, geodesic-flow Egorov map).  s = 50: > 300x growth over Xi_* = 4..16 in both; s = 100: > 4x over
    4..20 in both, curved above flat at every cap (curved ell = 0 at Xi_* = 20: 50.31483); s = 200: < 0.2% change over
    12..20 (curved/flat 1.12).  (R, N) = (12, 400) agrees to 1e-3 at s = 100, 200 (curved, ell = 0, Xi_* = 8, 20) but
    NOT at s = 50, Xi_* = 20, where it moves lambda_min by -5.53%; the double-precision floor is < 1e-6 lambda_min.
    This is growth and a plateau within the window for these regulators, not a continuum statement: every finite matrix
    saturates for Xi_* > lambda_max(Xi(1)) (> 10^3 here), and the link-integrated clock differs (next witness)."""
    xs = (4, 8, 12, 16, 20)
    table = {}
    for s in (50, 100, 200):
        k = kappa_from_area(s)
        for curved in (False, True):
            r = link_clock_lambda_min(k, xs, curved, ells=(0, 1, 2, 3))
            assert max(f / v for f, v in zip(r["fp_floor"], r["lambda_min"])) < 1e-6
            assert r["lambda_max_xi_end"] > 1e3
            table[(s, curved)] = r["lambda_min"]
    for curved in (False, True):
        low = table[(50, curved)]
        assert low[3] / low[0] > 300 and all(b > a for a, b in zip(low, low[1:]))
        mid = table[(100, curved)]
        assert mid[4] / mid[0] > 4 and all(b > a for a, b in zip(mid, mid[1:]))
        high = table[(200, curved)]
        assert abs(high[4] / high[2] - 1) < 2e-3
    assert all(c > f for c, f in zip(table[(100, True)], table[(100, False)]))
    assert 1.10 < table[(200, True)][4] / table[(200, False)][4] < 1.14
    assert abs(link_clock_lambda_min(kappa_from_area(100), (20,), True, ells=(0,))["lambda_min"][0] - 50.31483) < 1e-5
    for s in (100, 200):
        k = kappa_from_area(s)
        a = link_clock_lambda_min(k, (8, 20), True, ells=(0,))["lambda_min"]
        b = link_clock_lambda_min(k, (8, 20), True, R=12.0, N=400, ells=(0,))["lambda_min"]
        assert all(abs(y / x - 1) < 1e-3 for x, y in zip(a, b))
    k50 = kappa_from_area(50)
    a50 = link_clock_lambda_min(k50, (20,), True, ells=(0,))["lambda_min"][0]
    b50 = link_clock_lambda_min(k50, (20,), True, R=12.0, N=400, ells=(0,))["lambda_min"][0]
    assert -0.060 < b50 / a50 - 1 < -0.050


def test_link_integrated_clock_window_and_regulator_dependence():
    """LINK-INTEGRATED clock: u_* = int exp(min(Xi(v), Xi_*)) dv with Xi(v) = Xi(v_i) + s(v)(Xi(v_{i+1}) - Xi(v_i)) on
    each geodesic link (s = (v^2 - v_i^2)/(v_{i+1}^2 - v_i^2), the exact (3.26c) density), Gauss-Legendre per link.  Same
    operators as the vertex-sampled witness, same (R, N) = (10, 300).  s = 100, Xi_* = 20, ell = 0: 23.25763 (8 nodes),
    23.23700 (16 nodes) against 50.31483 vertex-sampled; the 16-node growth over Xi_* = 4..20 is 3.10x, BELOW the
    vertex-sampled witness's 4x.  Table (8 nodes, ell <= 3): s = 50 grows > 150x over 4..16 in both models; s = 100
    keeps growing in both (2.5x - 3.5x over 4..20, curved above flat); s = 200 plateaus in both (curved/flat 1.11).
    (R, N) = (12, 400) agrees to 1e-3 at s = 100, 200 (curved, ell = 0, Xi_* = 8, 20) but NOT at s = 50, Xi_* = 20,
    where it moves lambda_min by -0.581% (8 nodes) and -1.54% (16 nodes); double-precision floor < 1e-6 lambda_min."""
    k100 = kappa_from_area(100)
    g8 = link_clock_lambda_min(k100, (4, 20), True, ells=(0,), quadrature="gauss", nodes=8)["lambda_min"]
    g16 = link_clock_lambda_min(k100, (4, 20), True, ells=(0,), quadrature="gauss", nodes=16)["lambda_min"]
    assert abs(g8[1] - 23.25763) < 2e-5 and abs(g16[1] - 23.23700) < 2e-5
    assert abs(g8[1] / g16[1] - 1) < 2e-3 and 3.0 < g16[1] / g16[0] < 3.2
    xs = (4, 8, 12, 16, 20)
    table = {}
    for s in (50, 100, 200):
        k = kappa_from_area(s)
        for curved in (False, True):
            r = link_clock_lambda_min(k, xs, curved, ells=(0, 1, 2, 3), quadrature="gauss", nodes=8)
            assert max(f / v for f, v in zip(r["fp_floor"], r["lambda_min"])) < 1e-6
            table[(s, curved)] = r["lambda_min"]
    for curved in (False, True):
        low = table[(50, curved)]
        assert low[3] / low[0] > 150 and all(b > a for a, b in zip(low, low[1:]))
        mid = table[(100, curved)]
        assert 2.5 < mid[4] / mid[0] < 3.5 and all(b > a for a, b in zip(mid, mid[1:]))
        high = table[(200, curved)]
        assert abs(high[4] / high[2] - 1) < 2e-3
    assert all(c > f for c, f in zip(table[(100, True)], table[(100, False)]))
    assert 1.09 < table[(200, True)][4] / table[(200, False)][4] < 1.13
    for s in (100, 200):
        k = kappa_from_area(s)
        a = link_clock_lambda_min(k, (8, 20), True, ells=(0,), quadrature="gauss", nodes=8)["lambda_min"]
        b = link_clock_lambda_min(k, (8, 20), True, R=12.0, N=400, ells=(0,), quadrature="gauss", nodes=8)["lambda_min"]
        assert all(abs(y / x - 1) < 1e-3 for x, y in zip(a, b))
    k50 = kappa_from_area(50)
    for nodes, lo, hi in ((8, -0.0065, -0.0050), (16, -0.0170, -0.0140)):
        a50 = link_clock_lambda_min(k50, (20,), True, ells=(0,), quadrature="gauss", nodes=nodes)["lambda_min"][0]
        b50 = link_clock_lambda_min(k50, (20,), True, R=12.0, N=400, ells=(0,), quadrature="gauss",
                                    nodes=nodes)["lambda_min"][0]
        assert lo < b50 / a50 - 1 < hi


def test_casimir_floor_of_the_exact_link_term():
    """In the exact curved quantisation the middle-link focusing c_1 d(z_1, z_2)^2 = c_1 |P|^2/(kappa m_1)^2 becomes
    c_1 (-Delta)/(kappa m_1)^2 >= c_1/(4 (kappa m_1)^2) (Laplace-Beltrami ordering), so lambda_min(Xi(v_3)) is at least
    that floor at every s; in the flat model the same term has no floor (-> 0 as R grows)."""
    for s in (200, 1000):
        k = kappa_from_area(s)
        cur = link_clock_operators(k, True, 10.0, 300, 0)
        flat = link_clock_operators(k, False, 10.0, 300, 0)
        floor = cur["c"][1] / (4 * cur["km"] ** 2)
        mid_cur = np.linalg.eigvalsh(cur["c"][1] * cur["L"] / cur["km"] ** 2)[0]
        mid_flat = np.linalg.eigvalsh(flat["c"][1] * flat["L"] / flat["km"] ** 2)[0]
        assert mid_cur > floor and mid_flat < 0.25 * floor
        x3 = cur["Xi"][2]
        assert np.linalg.eigvalsh((x3 + x3.conj().T) / 2)[0] > floor
