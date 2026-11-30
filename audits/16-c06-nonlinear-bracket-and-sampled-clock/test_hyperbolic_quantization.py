"""Pytest witnesses for Audit 16 (C06 / T01), Part I.2: exact-symplectic geodesic-element truncation, quantised on
L^2(H^2).

arXiv:2611.34924v1, Eqs. (3.26c), (3.42c), (4.21a-c), (4.22), (4.26) and the cutoff min(Xi, Xi_*) of Sec. 5.1 /
(C.11).  Vertices v = (0.1, 0.4, 0.7, 1.0) for the n = 2 clock; coupling kappa = s/(20 pi) as in Audit 08.  Random
vertex configurations use fixed seeds.
"""

from __future__ import annotations

import numpy as np

from hyperbolic_quantization import (
    continuum_alpha_on_geodesic,
    darboux_inverse_roundtrip,
    darboux_pullback_error,
    kappa_from_area,
    laplacian_ground,
    lattice_alpha_on_link,
    link_clock_lambda_min,
    link_clock_operators,
    radial_laplacian,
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
    < 1e-9; a chart built with the flat S on the curved Omega fails by > 30%; the flat model's chart is exact too."""
    rng = np.random.default_rng(16)
    for n in (2, 4, 6):
        zs = rng.uniform(-0.8, 0.8, size=(n, 2))
        vs = np.linspace(0.1, 1.0, n + 2)
        assert darboux_pullback_error(zs, vs, kappa=1.3)["relative"] < 1e-8
        assert darboux_pullback_error(zs, vs, kappa=1.3, chart_curved=False)["relative"] > 0.3
        assert darboux_pullback_error(zs, vs, kappa=1.3, curved=False)["relative"] < 1e-8
        assert darboux_inverse_roundtrip(zs, vs, kappa=1.3) < 1e-9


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


def test_exact_curved_clock_keeps_the_flat_collapse_window():
    """lambda_min of u_*(Xi_*) = sum_k w_k exp(min(Xi(v_k), Xi_*)) for the n = 2 geodesic-element clock, flat versus
    EXACT curved (L^2(H^2), Laplace-Beltrami, geodesic-flow Egorov map), min over ell = 0..3, (R, N) = (10, 300):
    s = 50 collapses in both (> 300x growth over Xi_* = 4..16); s = 100 is near-critical in both (> 4x over 4..20,
    curved above flat at every Xi_*); s = 200 saturates in both (< 0.2% change over Xi_* = 12..20) with
    curved/flat = 1.12.  (R, N) = (12, 400) agrees to 1e-3 at s = 100, 200.  Restoring the exact symplectic structure
    neither rescues the collapse nor widens the window to s = 200."""
    xs = (4, 8, 12, 16, 20)
    table = {}
    for s in (50, 100, 200):
        k = kappa_from_area(s)
        for curved in (False, True):
            table[(s, curved)] = [link_clock_lambda_min(k, x, curved, ells=(0, 1, 2, 3))["lambda_min"] for x in xs]
    for curved in (False, True):
        low = table[(50, curved)]
        assert low[3] / low[0] > 300 and all(b > a for a, b in zip(low, low[1:]))
        mid = table[(100, curved)]
        assert mid[4] / mid[0] > 4 and all(b > a for a, b in zip(mid, mid[1:]))
        high = table[(200, curved)]
        assert abs(high[4] / high[2] - 1) < 2e-3
    assert all(c > f for c, f in zip(table[(100, True)], table[(100, False)]))
    assert 1.10 < table[(200, True)][4] / table[(200, False)][4] < 1.14
    for s in (100, 200):
        k = kappa_from_area(s)
        for x in (8, 20):
            a = link_clock_lambda_min(k, x, True, ells=(0,))["lambda_min"]
            b = link_clock_lambda_min(k, x, True, R=12.0, N=400, ells=(0,))["lambda_min"]
            assert abs(b / a - 1) < 1e-3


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
