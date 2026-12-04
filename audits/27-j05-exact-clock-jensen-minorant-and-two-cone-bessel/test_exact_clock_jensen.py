from fractions import Fraction
from itertools import product

import mpmath as mp
import numpy as np
import sympy as sp

from exact_clock_jensen import (
    bump, circle_xi, count_normal_ordered, count_unsubtracted, depth_to_v,
    equal_gap_count, fibonacci, gap_floor, h2_speed2, holonomy_rate,
    jensen_deficit, jensen_entropy, jensen_log_minorant, log_exact_clock,
    odd_compositions, packet_forms, parallel_transport_angle, power_density,
    symplectic_ratios, tail_weight, transit_of_depth, transit_time,
)


def test_jensen_entropy_bound_and_gibbs_equality():
    """Entropy, tail weight and the Gibbs variational identity for the exact clock."""
    mp.mp.dps = 30
    for lam, eps in [(0.3, 0.1), (0.5, 0.2), (0.85, 0.45), (1.0, 0.3)]:
        density = lambda v: lam * (1 - v) ** (lam - 1) / (1 - eps) ** lam
        # Quantile coordinate y = P(V >= v): 1 - v = (1 - eps) y^(1/lam), p dv = -dy.
        gap = lambda y: (1 - eps) * y ** (1 / mp.mpf(lam))
        log_density = lambda g: mp.log(lam * g ** (lam - 1) / (1 - eps) ** lam)
        entropy = -mp.quad(lambda y: log_density(gap(y)), [0, 1])
        assert abs(entropy - jensen_entropy(lam, eps)) < 1e-12
        assert abs(mp.quad(density, [eps, 0.5 * (1 + eps), 1]) - 1) < 1e-6
        for v in [eps + 0.01, 0.5 * (1 + eps), 0.99]:
            tail = mp.quad(lambda y: density(1 - y), [0, 1 - v], maxdegree=10)
            assert abs(tail - tail_weight(v, lam, eps)) < 1e-9
            assert abs(density(v) - power_density(v, lam, eps)) < 1e-12
        deficit = np.log(1 - eps) - jensen_entropy(lam, eps)
        assert abs(deficit - jensen_deficit(lam)) < 1e-14
        assert (deficit > 0.01) == (lam < 0.9)

    # Arbitrary signed profiles: log int e^Xi >= H(p) + <Xi>_p, with equality at
    # the Gibbs density e^Xi / int e^Xi (Donsker-Varadhan with uniform reference).
    rng = np.random.default_rng(2701)
    eps = 0.2
    x, w = np.polynomial.legendre.leggauss(600)
    t = 80 * (1 + x)
    v, dv = depth_to_v(t, eps), (1 - eps) * np.exp(-t) * 80 * w
    for lam in [0.25, 0.6, 0.95]:
        # p dv = lam e^{-lam t} dt in the depth coordinate.
        p = lam * np.exp((1 - lam) * t) / (1 - eps)
        near = t < 8
        assert np.allclose(p[near], power_density(v[near], lam, eps), rtol=1e-9)
        assert abs(np.sum(p * dv) - 1) < 1e-10
        for _ in range(6):
            c = rng.normal(size=4)
            xi = c[0] + c[1] * np.sin(3 * v) + c[2] * v**2 + c[3] * np.log1p(t)
            log_clock = np.log(np.sum(np.exp(xi) * dv))
            minorant = jensen_entropy(lam, eps) + np.sum(p * xi * dv)
            assert log_clock - minorant > 1e-4
            gibbs = np.exp(xi - log_clock)
            gibbs_bound = -np.sum(gibbs * np.log(gibbs) * dv) + np.sum(gibbs * xi * dv)
            assert abs(gibbs_bound - log_clock) < 1e-10


def test_transit_time_closed_form_and_brief_constants():
    """tau_lambda exactly, the strict inequalities, and which brief constant it obeys."""
    y = sp.symbols('y', positive=True)
    for lam in [sp.Rational(1, 3), sp.Rational(1, 2), sp.Rational(3, 4)]:
        for eps in [sp.Rational(1, 10), sp.Rational(9, 10)]:
            # v = 1 - y: int_0^{1-eps} (1 - y) ((1 - eps) / y)^lam dy
            value = sp.integrate((1 - y) * (1 - eps) ** lam * y ** (-lam), (y, 0, 1 - eps))
            closed = (1 - eps) / (1 - lam) - (1 - eps) ** 2 / (2 - lam)
            assert sp.simplify(value - closed) == 0
            assert abs(transit_time(float(lam), float(eps)) - float(value)) < 1e-14
            assert abs(gap_floor(float(lam), float(eps)) - float(sp.pi * eps / value)) < 1e-13
    lam, eps = sp.symbols('lambda epsilon', positive=True)
    tau = (1 - eps) / (1 - lam) - (1 - eps) ** 2 / (2 - lam)
    # tau > (1 - eps) / (2 (1 - lam)): numerator lambda + 2 eps (1 - lambda) > 0.
    gap = sp.factor(sp.together(tau - (1 - eps) / (2 * (1 - lam))))
    assert sp.simplify(gap - (1 - eps) * (lam + 2 * eps * (1 - lam))
                       / (2 * (1 - lam) * (2 - lam))) == 0
    assert sp.simplify(tau - (1 - eps) / (1 - lam) + (1 - eps) ** 2 / (2 - lam)) == 0
    for l, ep in product([0.1, 0.5, 0.9], [0.05, 0.3, 0.8]):
        tl = transit_time(l, ep)
        assert tl / 2 <= (1 - ep) / (2 * (1 - l)) < tl < (1 - ep) / (1 - l)
        assert gap_floor(l, ep) > np.pi * ep * (1 - l) / (1 - ep)
        assert abs(transit_of_depth(1000.0, ep, l) - tl) < 1e-12
        assert abs(transit_of_depth(30.0, ep, l) - tl) > 1e-7 * (l > 0.5)
        assert transit_of_depth(80.0, ep, 1) > 78


def _random_pair(rng, eps, lam, depth, nodes=800):
    """Smooth compactly supported random h, g on [0, depth] in the depth coordinate."""
    x, w = np.polynomial.legendre.leggauss(nodes)
    t, w = depth * (1 + x) / 2, depth * w / 2
    v = depth_to_v(t, eps)
    k = np.arange(1, 9)[:, None]
    phase = k * np.pi * t / depth
    a, b = rng.normal(size=(2, 8)) / np.arange(1, 9) ** 1.5
    envelope = np.sin(np.pi * t / depth) ** 2
    d_env = np.pi / depth * np.sin(2 * np.pi * t / depth)
    h, g = envelope * (a @ np.sin(phase)), envelope * (b @ np.cos(phase))
    h_t = d_env * (a @ np.sin(phase)) + envelope * (a @ (k * np.pi / depth * np.cos(phase)))
    g_t = d_env * (b @ np.cos(phase)) - envelope * (b @ (k * np.pi / depth * np.sin(phase)))
    form = lambda f: np.sum(w * v * np.exp((1 - lam) * t) * f * f) / (1 - eps)
    omega = np.sum(w * v * v * (h_t * g - g_t * h))
    return form(h_t) + form(g_t), omega


def test_floor_holds_on_random_pairs_at_every_cut():
    """q_lambda(h) + q_lambda(g) >= (pi eps / tau_lambda) |Omega(h, g)| without Galerkin."""
    rng = np.random.default_rng(27)
    for lam, eps in [(0.3, 0.15), (0.5, 0.2), (0.8, 0.5)]:
        floor = gap_floor(lam, eps)
        worst = np.inf
        for depth in [0.5, 3.0, 20.0]:
            for _ in range(10):
                form, omega = _random_pair(rng, eps, lam, depth)
                worst = min(worst, form / abs(omega))
        assert worst >= floor
        # The Galerkin first ratio is attained by an explicit pair and so is an upper bound.
        nu, _ = symplectic_ratios(eps, lam, 24.0)
        assert floor < nu[0] <= worst


def test_unweighted_ratio_vanishes_like_two_pi_over_cut():
    """Mogni's corner weight: nu_1 T -> 2 pi from below and nu_2 / nu_1 -> 2."""
    eps = 0.2
    previous = None
    for depth in [16.0, 32.0, 64.0, 128.0]:
        nu, total = symplectic_ratios(eps, 1, depth, modes=40, nodes=1400)
        assert abs(total - (depth - (1 - eps) * (1 - np.exp(-depth)))) < 1e-12
        scaled = nu[0] * depth
        assert scaled < 2 * np.pi + 0.08
        if previous is not None:
            assert 1.9 < previous / nu[0] < 2.1
        previous = nu[0]
    assert abs(scaled - 2 * np.pi) < 0.04
    assert abs(nu[1] / nu[0] - 2) < 2e-3
    # The explicit packet pair bounds the infimum from above by order 1 / L.
    q1, _, omega = packet_forms(eps, 0.5, 40.0)
    assert q1 / omega < 0.6 and q1 / omega * 40 < 23


def test_jensen_ratio_plateau_is_cut_independent():
    """The minorant's first ratio decreases to a positive limit, far above the floor."""
    eps = 0.2
    for lam, expected in [(0.25, 7.9357), (0.5, 4.5350), (0.75, 1.9206)]:
        ladder = [symplectic_ratios(eps, lam, d, modes=40, nodes=1400)[0][0]
                  for d in [2.0, 4.0, 8.0, 16.0, 32.0, 64.0, 128.0]]
        assert all(a >= b - 1e-9 for a, b in zip(ladder, ladder[1:]))
        assert abs(ladder[-1] - ladder[-2]) < 1e-6
        assert abs(ladder[-1] - expected) < 2e-3 * expected
        assert ladder[-1] > 3 * gap_floor(lam, eps)
        assert 5 < ladder[-1] * transit_time(lam, eps) < 2 * np.pi
        finer = symplectic_ratios(eps, lam, 64.0, modes=56, nodes=2000)[0][0]
        assert 0 <= ladder[-1] - finer < 5e-3


def test_stretched_packets_vanishing_delay_versus_exact_divergence():
    """Packets with q_1 = O(1/L) and fixed Omega diverge under q_lambda and the exact clock."""
    tau = sp.symbols('tau')
    f = tau**3 * (1 - tau) ** 3
    q_limit = sp.integrate(sp.diff(f, tau) ** 2 + sp.diff(f, tau, 2) ** 2, (tau, 0, 1))
    omega_limit = 2 * sp.integrate(sp.diff(f, tau) ** 2, (tau, 0, 1))
    assert (q_limit, omega_limit) == (sp.Rational(9, 154), sp.Rational(1, 385))
    x = np.linspace(0.1, 0.9, 5)
    assert np.allclose(bump(x)[1], [float(sp.diff(f, tau).subs(tau, y)) for y in x], atol=1e-15)

    eps, lam = 0.2, 0.5
    growth = []
    for depth in [4.0, 8.0, 16.0, 24.0]:
        q1, ql, omega = packet_forms(eps, lam, depth)
        assert abs(depth * q1 - 9 / 154) < 0.05 * np.exp(-depth) + 1e-14
        assert abs(omega - 1 / 385) < 2 * np.exp(-depth) / 770 + 1e-15
        # The tail weight is at least e^{(1 - lam) L} on the packet.
        assert ql >= np.exp((1 - lam) * depth) * q1 / (1 - eps) > gap_floor(lam, eps) * omega
        growth.append(ql)
    assert all(b > 30 * a for a, b in zip(growth[1:], growth[2:]))
    # Shallow packets, where v is far from 1, against a quadrature in v itself:
    # q_1 = int v (1 - v)(h'^2 + g'^2) dv, q_lambda with W_lambda, Omega = int v^2 (h' g - g' h) dv.
    x, w = np.polynomial.legendre.leggauss(400)
    for depth in [0.5, 1.0]:
        start, stop = depth_to_v(depth, eps), depth_to_v(2 * depth, eps)
        v, wv = 0.5 * (stop - start) * x + 0.5 * (stop + start), 0.5 * (stop - start) * w
        f, df, ddf = bump((np.log((1 - eps) / (1 - v)) - depth) / depth)
        h_v, g, g_v = df / (depth * (1 - v)), df, ddf / (depth * (1 - v))
        energy = h_v**2 + g_v**2
        expected = (np.sum(wv * v * (1 - v) * energy), np.sum(wv * v * tail_weight(v, lam, eps) * energy),
                    np.sum(wv * v * v * (h_v * g - g_v * f)))
        assert np.allclose(packet_forms(eps, lam, depth), expected, rtol=1e-12, atol=0)

    # Independent fine grid in v for the exact clock and for <Xi>_p at L = 2.
    for amp in [0.3, 2.5]:
        depth = 2.0
        v = np.linspace(eps, 1 - (1 - eps) * np.exp(-2.2 * depth), 400001)
        t = np.log((1 - eps) / (1 - v))
        x = (t - depth) / depth
        inside = (x > 0) & (x < 1)
        slope = np.where(inside, bump(np.clip(x, 0, 1))[1] / (depth * (1 - v)), 0.0)
        rate = 0.25 * amp**2 * v * slope**2
        dv = v[1] - v[0]
        xi = np.concatenate([[0.0], np.cumsum(0.5 * dv * (rate[1:] + rate[:-1]))])
        body = np.exp(xi)
        clock = 0.5 * dv * np.sum(body[1:] + body[:-1]) + (1 - v[-1]) * np.exp(xi[-1])
        assert abs(np.log(clock) - log_exact_clock(eps, amp, depth)) < 2e-7
        weight = power_density(v, lam, eps)
        mean = 0.5 * dv * np.sum((weight * xi)[1:] + (weight * xi)[:-1]) \
            + xi[-1] * tail_weight(v[-1], lam, eps)
        assert abs(jensen_log_minorant(eps, lam, amp, depth) - jensen_entropy(lam, eps) - mean) < 1e-5 * (1 + mean)

    amplitude = 0.3
    # Depth 24 reaches 1 - v < 1e-16, where forming 1 - v once cancelled to zero.
    readings = [log_exact_clock(eps, amplitude, d) for d in [2.0, 4.0, 8.0, 12.0, 24.0]]
    for d, reading in zip([2.0, 4.0, 8.0, 12.0, 24.0], readings):
        assert reading >= jensen_log_minorant(eps, lam, amplitude, d)
        assert reading >= np.log(1 - eps)
    assert readings[1] - np.log(1 - eps) < 2e-5
    assert readings[3] > 2000 and np.isfinite(readings[-1]) and readings[-1] > readings[3]
    assert jensen_log_minorant(eps, lam, amplitude, 24.0) > 1e3
    # Holding the Jensen bound at a fixed reading forces alpha^2 Omega to zero.
    for depth in [8.0, 16.0, 24.0]:
        _, ql, omega = packet_forms(eps, lam, depth)
        alpha2 = 4 * (1.0 - jensen_entropy(lam, eps)) / ql
        assert alpha2 * omega < 8 * depth * np.exp(-(1 - lam) * depth)


def test_h2_precessing_curves_isometry_holonomy_and_jensen():
    """Exact two-polarization focusing on the curvature -1 plane."""
    eps, radius, rate = 0.1, 0.8, 5.0
    x, w = np.polynomial.legendre.leggauss(300)
    s, ws = eps + (1 - eps) * (1 + x) / 2, (1 - eps) * w / 2
    quad = np.sum(ws * 0.25 * s * h2_speed2(radius, 0.0, rate))
    assert abs(quad - circle_xi(1.0, eps, radius, rate)) < 1e-13
    flat = 0.25 * np.sum(ws * s * radius**2 * rate**2)
    assert abs(quad / flat - np.sinh(radius) ** 2 / radius**2) < 1e-13

    # Speed is invariant under a boost of the hyperboloid model.
    def curve(u):
        r, phi = 0.4 + 0.6 * u**2, 3.0 * u + np.sin(2 * u)
        return np.array([np.cosh(r), np.sinh(r) * np.cos(phi), np.sinh(r) * np.sin(phi)])
    boost = np.array([[np.cosh(1.3), np.sinh(1.3), 0], [np.sinh(1.3), np.cosh(1.3), 0], [0, 0, 1]])
    for u in [0.2, 0.55, 0.9]:
        h = 1e-5
        y = (boost @ curve(u + h) - boost @ curve(u - h)) / (2 * h)
        r, phi = 0.4 + 0.6 * u**2, 3.0 * u + np.sin(2 * u)
        minkowski = -y[0] ** 2 + y[1] ** 2 + y[2] ** 2
        assert abs(minkowski - h2_speed2(r, 1.2 * u, 3.0 + 2 * np.cos(2 * u))) < 1e-8

    # Parallel transport around a full circle rotates by minus the enclosed area.
    loop = 2 * np.pi / (1 - eps)
    angle = parallel_transport_angle(lambda q: (radius, 0.0), lambda q: (loop * (q - eps), loop), eps, 1.0)
    area = 2 * np.pi * (np.cosh(radius) - 1)
    assert abs(np.angle(np.exp(1j * (angle + area)))) < 1e-9
    assert abs(holonomy_rate(radius, loop) * (1 - eps) + 2 * np.pi + area) < 1e-12
    # Precessing spiral: holonomy is the integrated rate, and Jensen holds for the full clock.
    spiral = lambda q: (0.5 + 0.4 * np.sin(4 * q), 1.6 * np.cos(4 * q))
    twist = lambda q: (7.0 * q, 7.0)
    angle = parallel_transport_angle(spiral, twist, eps, 1.0)
    rate_int = np.sum(ws * holonomy_rate(spiral(s)[0], 7.0))
    assert abs(np.angle(np.exp(1j * (angle - rate_int)))) < 1e-8
    speed = h2_speed2(spiral(s)[0], spiral(s)[1], 7.0)
    flat_speed = spiral(s)[1] ** 2 + spiral(s)[0] ** 2 * 49.0
    assert np.all(speed > flat_speed)
    # Xi(y) at each node by its own 60-point rule on [eps, y]; the endpoint Xi(1)
    # is then compared with the 300-point rule, and the profile with a fine trapezoid.
    rate = lambda q: 0.25 * q * h2_speed2(spiral(q)[0], spiral(q)[1], 7.0)
    xl, wl = np.polynomial.legendre.leggauss(60)
    cumulative = lambda y: np.sum((y - eps) / 2 * wl * rate(eps + (y - eps) * (1 + xl) / 2))
    xi = np.array([cumulative(y) for y in s])
    xi_exact_end = np.sum(ws * 0.25 * s * speed)
    assert abs(cumulative(1.0) - xi_exact_end) < 1e-12 * xi_exact_end
    grid = np.linspace(eps, 1.0, 200001)
    trapezoid = np.concatenate([[0.0], np.cumsum(np.diff(grid) * (rate(grid)[1:] + rate(grid)[:-1]) / 2)])
    assert np.max(np.abs(np.interp(s, grid, trapezoid) - xi)) < 1e-9 * xi_exact_end
    assert np.all(np.diff(xi) > 0)
    log_clock = np.log(np.sum(ws * np.exp(xi)))
    for lam in [0.3, 0.7]:
        bound = jensen_entropy(lam, eps) + np.sum(ws * 0.25 * s * tail_weight(s, lam, eps) * speed)
        assert log_clock > bound


def test_curvature_mass_raises_the_transverse_gap():
    """Fermi coordinates: |z'|^2 = cosh^2(y) x'^2 + y'^2 adds x'^2 y^2 at second order."""
    y, xd, yd, eta = sp.symbols('y xdot ydot eta', real=True)
    speed = sp.cosh(eta * y) ** 2 * xd**2 + eta**2 * yd**2
    assert sp.expand(sp.series(speed, eta, 0, 3).removeO().coeff(eta, 2)) == yd**2 + xd**2 * y**2
    xx, yy = sp.symbols('x y_f', real=True)
    g = sp.cosh(yy)  # metric cosh^2 dx^2 + dy^2: K = -g_yy / g
    assert sp.simplify(-sp.diff(g, yy, 2) / g) == -1

    eps, lam = 0.2, 0.5
    ratios = [symplectic_ratios(eps, lam, 24.0, mass=c * c)[0] for c in [0.0, 1.0, 2.0, 4.0]]
    first = [r[0] for r in ratios]
    assert all(b > a + 0.1 for a, b in zip(first, first[1:]))
    assert abs(first[0] - 4.5396) < 2e-3 and abs(first[-1] - 6.289) < 5e-3
    assert np.all(ratios[-1][:4] > ratios[0][:4])


def test_finite_n_fibonacci_collapse_and_normal_ordered_degeneracy():
    """Audit 24 III.5 at finite N: a uniform gap alone does not give both C06 and C07."""
    c = Fraction(3, 2)
    for budget_over_gap in range(1, 9):
        budget = budget_over_gap * c + Fraction(1, 7)
        total = 0
        for modes in range(1, budget_over_gap + 4):
            exact = count_unsubtracted([c] * modes, budget)
            assert exact == equal_gap_count(modes, budget_over_gap)
            assert exact <= fibonacci(budget_over_gap + 2) - 1
            assert (exact == 0) == (modes > budget_over_gap)
            total += exact
        assert total == fibonacci(budget_over_gap + 2) - 1
    assert [sum(odd_compositions(j, k) for k in range(j + 1)) for j in range(1, 10)] == \
        [fibonacci(j) for j in range(1, 10)]
    # Unequal frequencies above the gap only lower the count.
    rng = np.random.default_rng(5)
    for _ in range(20):
        nus = [c + Fraction(int(k), 4) for k in rng.integers(0, 6, size=4)]
        assert count_unsubtracted(nus, 7 * c) <= equal_gap_count(4, 7) <= fibonacci(9) - 1

    # Closed windows: the bare vacuum sits exactly at the zero-point floor.
    assert [count_unsubtracted([c] * k, k * c) for k in (1, 3, 5)] == [1, 1, 1]
    assert count_unsubtracted([c] * 3, 3 * c - Fraction(1, 100)) == 0
    # Normal ordering: vacuum alone below 2c, degenerate growth above it.
    assert all(count_normal_ordered([c] * n, 2 * c - Fraction(1, 9)) == 1 for n in range(1, 12))
    counts = [count_normal_ordered([c] * n, 2 * c) for n in range(1, 12)]
    assert counts == [n + 1 for n in range(1, 12)]
    ladder = [count_normal_ordered([c * k for k in range(1, n + 1)], 6 * c) for n in range(1, 12)]
    # Frequencies c k: sum k n_k <= 3 counts partitions, 1 + 1 + 2 + 3 = 7 for N >= 3.
    assert ladder == [4, 6] + [7] * 9
    # The computed radial spectrum of q_lambda repeated on N angular cells.
    nu, _ = symplectic_ratios(0.2, 0.5, 24.0)
    cell = [Fraction(float(x)).limit_denominator(10**6) for x in nu[:3]]
    budget = 2 * cell[0] + Fraction(1, 10)
    assert [count_normal_ordered(cell * n, budget) for n in [1, 2, 4, 8]] == [2, 3, 5, 9]
    assert count_unsubtracted(cell * 2, budget) == 0
