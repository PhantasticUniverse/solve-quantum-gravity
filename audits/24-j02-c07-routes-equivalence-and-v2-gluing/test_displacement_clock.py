"""Part III: Mogni P05 Thm. 6.1's displacement mechanism on a normal-ordered clock, its exact escape criterion,
and the C06 / C07 trade-off."""

import math
from fractions import Fraction

import mpmath as mp
import numpy as np
import sympy as sp

from displacement_clock import (
    BUMP,
    TAU,
    capacity_ratio,
    clock_shift_pair,
    corner_costs,
    free_clock,
    mogni_limits,
    mogni_pair,
    packet_integrals,
    quadratic_delay,
    quotient_window,
    single_excitation_lower_bound,
    ring_window,
    symplectic_pairing,
    tower_shift_conjugation,
    tower_window_brute,
    tower_window_formula,
    unsubtracted_zero_point,
    vacuum_escape,
    weyl,
    window_count,
    window_count_brute,
)


def test_mogni_packets_vanishing_delay_fixed_pairing_and_d40_blowup():
    """P05 (27)-(28) with the C^2 bump F = tau^3 (1 - tau)^3, G = F': the endpoint moments of h_L and g_L vanish
    exactly, L (q(h_L) + q(g_L)) -> int (F'^2 + F''^2) = 9/154 and Omega(h_L, g_L) -> 2 int F'^2 = 1/385, each within
    O(e^{-2L}).  On the same packets the (D.40) radial term (1/8) int v^2 |d_v h|^2 dv exceeds
    (1 - e^{-2L})^2 e^{2L} int F'^2 / (8L), so q(h_L)/Q_rad(h_L) -> 0: no bound q >= a Q - b with a > 0 holds, and the
    (D.45a) mode count for Q cannot be transferred to the quadratic delay.  This is within the quadratic clock only: for the
    exact nonlinear reading Mogni's (30)-(31) penalise the same packets."""
    lim_q, lim_om = mogni_limits()
    assert (lim_q, lim_om) == (sp.Rational(9, 154), sp.Rational(1, 385))
    f1 = sp.diff(BUMP, TAU)
    int_f1sq = sp.integrate(f1**2, (TAU, 0, 1))
    f2_num = sp.lambdify(TAU, sp.diff(f1, TAU) * BUMP, "mpmath")
    f1_num = sp.lambdify(TAU, f1**2, "mpmath")
    with mp.workdps(30):
        abs_cross = mp.quad(lambda x: f1_num(x) + abs(f2_num(x)), [0, 0.5 - mp.sqrt(5) / 10, 0.5, 0.5 + mp.sqrt(5) / 10, 1])
    with mp.workdps(60):
        ratios = []
        int_f1sq_mp = mp.mpf(int(int_f1sq.p)) / int(int_f1sq.q)
        for L in (2, 4, 8, 16):
            d = mogni_pair(sp.Integer(L))
            assert d["moment_h"] == 0 and d["moment_g"] == 0
            err_q = L * d["q_sum"] - mp.mpf(9) / 154
            err_om = d["omega"] - mp.mpf(1) / 385
            assert -mp.mpf(9) / 154 * mp.exp(-2 * L) <= err_q <= 0
            assert abs(err_om) <= 2 * mp.exp(-2 * L) * abs_cross
            lower = (1 - mp.exp(-2 * L)) ** 2 * mp.exp(2 * L) * int_f1sq_mp / (8 * L)
            assert d["radial"] >= lower
            ratios.append(d["q_sum"] / d["radial"])
        assert all(b < a / 100 for a, b in zip(ratios, ratios[1:]))
        # independent quadrature of one packet at L = 3
        L, i = 3, 2
        data = packet_integrals(sp.Integer(L), i)

        def fq(x):
            return 3 * x**2 * (1 - x) ** 3 - 3 * x**3 * (1 - x) ** 2

        def vq(x):
            return 1 - mp.e ** (-(2 * i + x) * L)

        assert abs(sp.N(data["qF"], 30) - mp.quad(lambda x: vq(x) * fq(x) ** 2, [0, 1]) / L) < mp.mpf(10) ** -25
        assert abs(sp.N(data["mG"], 30) - L * mp.quad(lambda x: vq(x) * (1 - vq(x)) * fq(x), [0, 1])) < mp.mpf(10) ** -25
        rad = mp.quad(lambda x: vq(x) ** 2 * mp.e ** ((2 * i + x) * L) * fq(x) ** 2, [0, 1]) / (8 * L)
        assert abs(sp.N(data["radF"], 30) - rad) < mp.mpf(10) ** -20

        def bump(x):
            return x**3 * (1 - x) ** 3

        def fqq(x):
            return 6 * x * (1 - x) ** 3 - 18 * x**2 * (1 - x) ** 2 + 6 * x**3 * (1 - x)

        om = mp.quad(lambda x: vq(x) ** 2 * (fq(x) ** 2 - fqq(x) * bump(x)), [0, 1])
        assert abs(sp.N(data["omega"], 30) - om) < mp.mpf(10) ** -25
        mfq = L * mp.quad(lambda x: vq(x) * (1 - vq(x)) * bump(x), [0, 1])
        assert abs(sp.N(data["mF"], 30) - mfq) < mp.mpf(10) ** -25
        # the full pair at L = 3 from independent quadratures: c from the moment cross product, then q and Omega
        mom = []
        for j in (1, 2, 3):
            def vj(x, j=j):
                return 1 - mp.e ** (-(2 * j + x) * L)

            mom.append(
                (
                    L * mp.quad(lambda x, vj=vj: vj(x) * (1 - vj(x)) * bump(x), [0, 1]),
                    L * mp.quad(lambda x, vj=vj: vj(x) * (1 - vj(x)) * fq(x), [0, 1]),
                    mp.quad(lambda x, vj=vj: vj(x) * (fq(x) ** 2 + fqq(x) ** 2), [0, 1]) / L,
                    mp.quad(lambda x, vj=vj: vj(x) ** 2 * (fq(x) ** 2 - fqq(x) * bump(x)), [0, 1]),
                )
            )
        (a1, b1, _, _), (a2, b2, _, _), (a3, b3, _, _) = mom
        cross = [a2 * b3 - a3 * b2, a3 * b1 - a1 * b3, a1 * b2 - a2 * b1]
        nrm = sum(x**2 for x in cross)
        q_ind = sum(x**2 / nrm * m[2] for x, m in zip(cross, mom))
        om_ind = sum(x**2 / nrm * m[3] for x, m in zip(cross, mom))
        pair3 = mogni_pair(sp.Integer(3))
        assert abs(pair3["q_sum"] - q_ind) < mp.mpf(10) ** -25 and abs(pair3["omega"] - om_ind) < mp.mpf(10) ** -25


def test_displacement_identity_weyl_relation_and_gap_compression():
    """On a truncated two-mode Fock space (low-level test vectors), the normal-ordered clock U = sum eps_k n_k obeys
    Mogni's displacement identity (29), u[W(f)psi] + u[W(-f)psi] - 2u[psi] = 2 q(f) ||psi||^2 with
    q(f) = sum eps_k |f_k|^2 (state-independent subtractions cancel), and W(f) W(g) = e^{-i Omega} W(g) W(f) with
    Omega = 2 Im <f, g>; the canonical pair (r e_k, i r e_k) has q(h) + q(g) = eps_k Omega.  In a gapped clock
    (gap Delta) the Thm. 6.1 compression step ||(1 - P0) W(+-f) |0>||^2 <= 2 q(f)/Delta holds, with the exact value
    1 - e^{-||f||^2}."""
    n_lev = 22
    eps = [0.7, 0.05]
    u_mat = free_clock(eps, n_lev)
    # normal ordering: the vacuum reads exactly 0 and the spectrum is {eps . n}
    assert u_mat[0, 0] == 0 and np.allclose(np.diag(u_mat)[: n_lev + 2].real, [0.05 * b + 0.7 * a for a, b in ((0, j) for j in range(n_lev))] + [0.7, 0.75])
    rng = np.random.default_rng(2961)
    low = [a * n_lev + b for a in range(4) for b in range(4)]
    for _ in range(6):
        psi = np.zeros(n_lev**2, complex)
        psi[low] = rng.normal(size=len(low)) + 1j * rng.normal(size=len(low))
        f = list(rng.normal(size=2) * 0.4 + 1j * rng.normal(size=2) * 0.4)
        g = list(rng.normal(size=2) * 0.4 + 1j * rng.normal(size=2) * 0.4)
        wp, wm = weyl(f, n_lev), weyl([-x for x in f], n_lev)

        def form(x):
            return float(np.real(np.vdot(x, u_mat @ x)))

        lhs = form(wp @ psi) + form(wm @ psi) - 2 * form(psi)
        assert abs(lhs - 2 * quadratic_delay(eps, f) * np.vdot(psi, psi).real) < 1e-9
        wg = weyl(g, n_lev)
        om = symplectic_pairing(f, g)
        # compare on occupation levels < 12 per mode, away from the truncation edge (n_lev = 22)
        keep = [a * n_lev + b for a in range(12) for b in range(12)]
        diff = wp @ (wg @ psi) - np.exp(-1j * om) * (wg @ (wp @ psi))
        assert np.linalg.norm(diff[keep]) < 1e-10 * np.linalg.norm(psi)
    for k, e in enumerate(eps):
        for r in (0.3, 1.0):
            h = [0.0, 0.0]
            gg = [0.0, 0.0]
            h[k], gg[k] = r, 1j * r
            om = symplectic_pairing(h, gg)
            assert math.isclose(om, 2 * r * r, rel_tol=1e-14)
            assert math.isclose(quadratic_delay(eps, h) + quadratic_delay(eps, gg), e * om, rel_tol=1e-14)
    gapped = [1.0, 1.5]
    gap = min(gapped)
    vac = np.zeros(n_lev**2, complex)
    vac[0] = 1.0
    ug = free_clock(gapped, n_lev)
    for f in ([0.3, 0.2j], [0.5 + 0.1j, -0.4], [0.05, 0.0]):
        for sign in (1, -1):
            disp = weyl([sign * x for x in f], n_lev) @ vac
            esc = 1.0 - abs(disp[0]) ** 2
            assert abs(esc - vacuum_escape(f)) < 1e-12
            assert esc <= quadratic_delay(gapped, f) / gap <= 2 * quadratic_delay(gapped, f) / gap
            assert float(np.real(np.vdot(disp, ug @ disp))) >= gap * esc - 1e-12


def test_weyl_determinant_obstruction():
    """The finite-dimensional step of Thm. 6.1: unitaries with A B = e^{i theta} B A on C^d force e^{i theta d} = 1
    (take determinants) and Tr(AB) = 0 when e^{i theta} != 1.  Clock and shift matrices realise theta = 2 pi/d
    exactly; for theta/(2 pi) = sqrt 2 - 1 no dimension d <= 400 works, which is why rescaling one packet to an
    irrational Weyl phase excludes every finite-dimensional ground space."""
    for d in range(2, 7):
        a, b, omega = clock_shift_pair(d)
        assert sp.simplify(a * b - omega * b * a) == sp.zeros(d, d)
        assert sp.simplify(omega**d) == 1
        assert sp.simplify(a.det() * b.det() - omega**d * b.det() * a.det()) == 0
        assert sp.simplify((a * b).trace()) == 0
        assert sp.simplify(a * a.H) == sp.eye(d) and b * b.T == sp.eye(d)
    theta_frac = math.sqrt(2.0) - 1.0
    gaps = [abs(np.exp(2j * math.pi * theta_frac * d) - 1.0) for d in range(1, 401)]
    assert min(gaps) > 1e-3
    # rescaling g by lambda rescales Omega(h, lambda g) = lambda Omega(h, g)
    h, g = [0.4 + 0.1j], [0.2 - 0.7j]
    for lam in (0.5, math.sqrt(2.0), 3.0):
        assert math.isclose(symplectic_pairing(h, [lam * x for x in g]), lam * symplectic_pairing(h, g), rel_tol=1e-14)


def test_capacity_phase_diagram_and_c06_c07_tradeoff():
    """Free clocks with infinitely many modes.  Normal-ordered U0 = sum eps_k n_k: rank 1_{U0 <= l} is finite iff only
    finitely many eps_k <= l, so finite below the capacity kappa_inf = liminf eps_k and infinite above it
    ((q(h) + q(g))/|Omega(h, g)| >= min eps on the support, equality on canonical pairs).  At l = kappa_inf both
    outcomes occur (eps_k = 1 + 1/k vs 1 - 1/(k+1)).  Mogni-type corner costs eps_k = v_k (1 - v_k) -> 0 give
    infinite rank at every l > 0.  Unsubtracted U1 = sum eps_k (n_k + 1/2): if sum eps_k = infinity no state is
    accepted at any finite l (C06 collapse); if it is finite (corner costs, E0 = 1/3), U1 accepts only the vacuum at
    l = E0 and infinitely many states at every l > E0.  So C06 for U1 with slack and C07 above the bottom are
    incompatible; normal ordering restores C06 but C07 then needs kappa_inf > l."""
    rng = np.random.default_rng(6101)
    for _ in range(25):
        k = int(rng.integers(1, 4))
        costs = [Fraction(int(rng.integers(1, 9)), int(rng.integers(1, 5))) for _ in range(k)]
        ell = Fraction(int(rng.integers(0, 13)), 2)
        assert window_count(costs, ell) == window_count_brute(costs, ell, math.floor(ell / min(costs)))
    eps = np.array([3.0, 0.9, 1.7, 0.6, 2.2])
    for _ in range(200):
        h = rng.normal(size=5) + 1j * rng.normal(size=5)
        g = rng.normal(size=5) + 1j * rng.normal(size=5)
        mask = rng.random(5) < 0.6
        if not mask.any():
            continue
        h, g = h * mask, g * mask
        if abs(np.imag(np.vdot(h, g))) < 1e-9:
            continue
        assert capacity_ratio(eps, h, g) >= eps[mask].min() - 1e-12
    canon = np.zeros(5, complex)
    canon[3] = 1.0
    assert math.isclose(capacity_ratio(eps, canon, 1j * canon), eps[3], rel_tol=1e-14)
    above = [1 + Fraction(1, k) for k in range(1, 41)]
    below = [1 - Fraction(1, k + 1) for k in range(1, 41)]
    for n_modes in (10, 20, 40):
        assert window_count(above[:n_modes], Fraction(1, 2)) == 1
        assert window_count(above[:n_modes], Fraction(1)) == 1
        assert window_count(above[:n_modes], Fraction(3, 2)) >= n_modes
        assert window_count(below[:n_modes], Fraction(1)) >= n_modes + 1
    corner = corner_costs(40)
    assert all(a > b for a, b in zip(corner, corner[1:]))
    assert single_excitation_lower_bound(corner[:10], Fraction(1, 10)) == 8
    for ell in (Fraction(1, 10), Fraction(1, 1000)):
        counts = [single_excitation_lower_bound(corner[:n], ell) for n in (10, 20, 40)]
        assert counts[0] < counts[1] < counts[2] and counts[2] - counts[1] == 20
    assert window_count(corner[:5], Fraction(1, 10)) == window_count_brute(corner[:5], Fraction(1, 10), 4)
    # unsubtracted zero-point energy
    partial = []
    acc = Fraction(0)
    for e in corner:
        acc += e
        partial.append(acc)
    e0 = unsubtracted_zero_point(partial)
    e0_inf = Fraction(1, 3)
    assert all(x < e0_inf for x in e0) and e0_inf - e0[-1] < Fraction(1, 2**39)
    assert window_count(corner, e0_inf, offset=e0_inf) == 1
    slack_counts = [single_excitation_lower_bound(corner[:n], e0_inf + Fraction(1, 100), offset=e0_inf) for n in (10, 20, 40)]
    assert slack_counts[0] < slack_counts[1] < slack_counts[2]
    assert single_excitation_lower_bound(corner, Fraction(1, 4), offset=e0_inf) == 0
    flat = [Fraction(1)] * 40
    flat_e0 = unsubtracted_zero_point([Fraction(n) for n in range(1, 41)])
    for ell in (Fraction(3), Fraction(10)):
        assert window_count(flat, ell, offset=flat_e0[-1]) == 0
        assert window_count(flat, Fraction(1, 2)) == 1


def test_symmetry_breaking_gauge_quotient_and_finite_orbit_escapes():
    """Spectator tower l^2(Z) (x) C^3 with internal clock t = (0, 1/2, 2) and l = 1.  Translation invariance
    (mu = 0): the shift commutes with T, the orbit S^k e_0 is orthonormal and the window is infinite (count
    2 (2M + 1) on |x| <= M), so no compact-resolvent comparator exists on the kinematic space.  A confining
    symmetry-breaking term mu X^2 makes T compact-resolvent with exact window sum_j (2 floor(sqrt((l - t_j)/mu)) + 1),
    which diverges as mu -> 0; the shift then moves the clock by mu (2x + 1), an unbounded shift.  A gauge quotient
    by Z leaves rank 2 and a finite orbit Z_N leaves rank 2N."""
    t_levels = [Fraction(0), Fraction(1, 2), Fraction(2)]
    ell = Fraction(1)
    for m in (5, 50, 500):
        assert tower_window_brute(t_levels, Fraction(0), ell, m) == 2 * (2 * m + 1)
    assert all(tower_shift_conjugation(Fraction(0), x) == 0 for x in range(-20, 21))
    orbit = np.eye(41)[[20 + k for k in range(-10, 11)]]
    assert np.allclose(orbit @ orbit.T, np.eye(21))
    prev = 0
    for mu in (Fraction(1), Fraction(1, 4), Fraction(1, 100), Fraction(1, 10**4)):
        x_max = int(math.isqrt(int(ell / mu)) + 3)
        exact = tower_window_formula(t_levels, mu, ell)
        assert exact == tower_window_brute(t_levels, mu, ell, x_max)
        assert tower_window_brute(t_levels, mu, ell, 3 * x_max + 10) == exact
        assert exact > prev
        prev = exact
        for lam in (Fraction(5), Fraction(50)):
            assert tower_window_formula(t_levels, mu, lam) == tower_window_brute(
                t_levels, mu, lam, int(math.isqrt(int(lam / mu)) + 3)
            )
    assert tower_window_formula(t_levels, Fraction(1, 4), ell) == 5 + 3
    assert tower_window_formula(t_levels, Fraction(1, 10**4), ell) == 201 + 141
    assert [tower_shift_conjugation(Fraction(1, 4), x) for x in (0, 10, 100)] == [Fraction(1, 4), Fraction(21, 4), Fraction(201, 4)]
    assert quotient_window(t_levels, ell) == 2
    assert [ring_window(t_levels, n, ell) for n in (1, 7, 64)] == [2, 14, 128]
