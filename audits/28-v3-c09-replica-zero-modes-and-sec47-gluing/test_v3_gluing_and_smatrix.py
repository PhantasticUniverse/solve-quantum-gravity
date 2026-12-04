import mpmath as mp
import numpy as np
import sympy as sp

from v3_gluing_and_smatrix import (
    WITNESS_A, WITNESS_D, bracket, bracket_parts_form, compose_discrete, eq451_bound, disp_elem, disp_truncated,
    dressed_exchange_hamiltonian, eq451_sides, eq76_sides, evolve, expm_neg, expm_neg_mpmath,
    flux_bound_chain, fourier_coefficient, four_mode_element, glued_moments,
    glued_probability_below, monotone_family, moyal_phase, packet_infidelity,
    packet_infidelity_quadrature, piecewise_linear_bracket, polar_rule, quantum_bracket,
    rotation_operator, sphere_grid, tail_ratio_bound, two_particle_basis,
    weyl_correction_coefficient,
)


def test_classical_bracket_identity_bounds_and_where_the_sup_lives():
    """(4.43)-(4.45): integration by parts, 0 <= B <= e^{-Xi(v)} - e^{-Xi(1)} <= 1 for monotone Xi."""
    w, v, kap = sp.symbols('w v kappa', positive=True)
    xi = kap * w
    parts = -sp.integrate(w * sp.diff(sp.exp(-xi), w), (w, v, 1))
    direct = v * sp.exp(-xi.subs(w, v)) + sp.integrate(sp.exp(-xi), (w, v, 1)) - sp.exp(-xi.subs(w, 1))
    assert sp.simplify(sp.expand(parts - direct)) == 0
    k = 1.3
    assert abs(bracket(lambda u: k * u**3, 0.2) - bracket_parts_form(lambda u: k * u**3, lambda u: 3 * k * u**2, 0.2)) < 1e-14
    rng = np.random.default_rng(4)
    for _ in range(40):
        v0 = rng.uniform(0.05, 0.9)
        knots = np.concatenate([[v0], np.sort(rng.uniform(v0, 1, 5)), [1.0]])
        values = np.cumsum(np.concatenate([[rng.exponential(0.5)], rng.exponential(1.0, 6)]))
        b = piecewise_linear_bracket(knots, values, v0)
        xi = lambda u: mp.mpf(np.interp(float(u), knots, values))
        quad = v0 * mp.exp(-xi(v0)) + mp.quad(lambda u: mp.exp(-xi(u)), list(knots)) - mp.exp(-xi(1))
        assert abs(b - quad) < 1e-13
        assert -1e-15 <= b <= np.exp(-values[0]) - np.exp(-values[-1]) + 1e-15 <= 1
    # sup = 1 is approached with Xi = 0 up to w = 1 - eta and a large rise at the corner ...
    # (exact for every K and eta; (2, 0.1) resolves the eta e^{-K}/K term)
    for K, eta in ((30.0, 1e-4), (60.0, 1e-7), (2.0, 0.1)):
        late = piecewise_linear_bracket([0.4, 1 - eta, 1.0], [0.0, 0.0, K], 0.4)
        assert abs(late - (1 - np.exp(-K) - eta * (1 - (1 - np.exp(-K)) / K))) < 1e-12
    # ... while a rise just after v gives B -> v, not 1
    early = piecewise_linear_bracket([0.4, 0.4 + 1e-9, 1.0], [0.0, 60.0, 60.0], 0.4)
    assert abs(early - 0.4) < 1e-8
    # monotonicity matters: a decreasing Xi makes the classical bracket negative
    assert piecewise_linear_bracket([0.4, 1.0], [3.0, 0.0], 0.4) < -0.5


def test_flux_bound_cauchy_schwarz_chain():
    """(4.46), (4.49): (1/4pi) int rho eps0 <= sqrt(A/4pi) = b, with equality for a round cut."""
    ct, ph, wts = sphere_grid()
    assert abs(np.sum(wts) - 4 * np.pi) < 1e-13
    rng = np.random.default_rng(5)
    for _ in range(20):
        c = rng.normal(size=4) * 0.3
        rho = np.exp(c[0] + c[1] * ct + c[2] * np.sin(ph) * np.sqrt(1 - ct**2) + c[3] * ct**2)
        first, bound = flux_bound_chain(rho, wts)
        assert first < bound
    first, bound = flux_bound_chain(np.full_like(ct, 2.5), wts)
    assert abs(first - bound) < 1e-13 and abs(bound - 2.5) < 1e-13


def test_quantum_bracket_is_not_positive_for_a_monotone_noncommuting_family():
    """(4.44)-(4.45): ||B|| <= 1 survives, positivity does not (e^{-t} is not operator monotone)."""
    A, D = WITNESS_A, WITNESS_D
    assert np.linalg.eigvalsh(A).min() >= 0 and np.linalg.eigvalsh(D).min() >= -1e-12
    limit = expm_neg(A) - expm_neg(A + D)
    lam = np.linalg.eigvalsh(limit)
    mp_limit = expm_neg_mpmath(A) - expm_neg_mpmath(A + D)
    assert np.max(np.abs(np.array(mp_limit.tolist(), dtype=float) - limit)) < 1e-14
    assert abs(lam[0] + 0.1136145128916) < 1e-12
    v = 0.3
    lows = []
    for power in (10, 40, 200):
        fam = monotone_family(A, D, v, power)
        grid = np.linspace(v, 1, 60)
        for w1, w2 in zip(grid[:-1], grid[1:]):
            assert np.linalg.eigvalsh(fam(w2) - fam(w1)).min() >= -1e-12       # Loewner monotone
        B = quantum_bracket(fam, v)
        evals = np.linalg.eigvalsh(B)
        lows.append(evals[0])
        assert np.max(np.abs(evals)) <= 1                                      # (4.45)-(4.46) survive
        first = B + expm_neg(fam(1.0))                                         # v e^{-Xi(v)} + int e^{-Xi}
        assert np.linalg.eigvalsh(first).min() >= 0 and np.linalg.eigvalsh(first).max() <= 1
    assert lows[0] < -0.09 and lows[0] > lows[1] > lows[2] > lam[0]
    assert abs(lows[2] - lam[0]) < 2e-3
    # the sandwich rho^{1/2} B rho^{1/2} of (4.44) has a negative expectation for invertible rho
    rho = np.array([[2.0, 0.7], [0.7, 1.0]])
    w, V = np.linalg.eigh(rho)
    root = (V * np.sqrt(w)) @ V.T
    psi = np.linalg.solve(root, np.linalg.eigh(B)[1][:, 0])
    assert psi @ root @ B @ root @ psi / (psi @ psi) < 0
    # commuting control: diagonal A and D always give a positive bracket
    Dc = np.diag([5.0, 2.0])
    assert np.linalg.eigvalsh(quantum_bracket(monotone_family(A, Dc, v, 40), v)).min() > 0


def test_spectral_escape_sends_the_flux_to_zero_while_the_bound_stays_fixed():
    """Xi(w) -> infinity for w > eps' (Audit 22 escape): B(v) -> 0 for v > eps', bound (4.46) unchanged."""
    A = WITNESS_A
    v, cut = 0.5, 0.2
    norms = []
    for lam in (5.0, 20.0, 80.0):
        fam = lambda w, lam=lam: A + (lam if w > cut else 0.0) * np.eye(2) + w * WITNESS_D
        B = quantum_bracket(fam, v)
        norms.append(np.max(np.abs(np.linalg.eigvalsh(B))))
        assert norms[-1] <= np.exp(-lam) * (1 + 1e-12)
    assert norms[0] > norms[1] > norms[2]
    _, bound = flux_bound_chain(np.full(4, 3.0), np.full(4, np.pi))            # sqrt(A/4pi) = 3
    assert bound == 3.0 and norms[2] / bound < 1e-35


def test_packet_infidelity_is_order_delta_squared_and_n_independent():
    """(4.50): 1 - |<chi|chi_delta>|^2 = 1 - e^{-delta^2/(4 ds^2)} up to half-line corrections."""
    for sb, ds, delta in ((50, 3, '0.5'), (12, 2, '0.1'), (6, 2, '0.8')):
        exact = packet_infidelity(sb, ds, delta)
        assert abs(exact - packet_infidelity_quadrature(sb, ds, mp.mpf(delta))) < 1e-13
        line = -mp.expm1(-mp.mpf(delta) ** 2 / (4 * ds**2))
        assert abs(exact / line - 1) < (1e-12 if sb / ds > 10 else 0.05)
    with mp.workdps(50):
        small = packet_infidelity(50, 3, mp.mpf('1e-6'))
        assert abs(small / (mp.mpf('1e-12') / 36) - 1) < 1e-9                  # O(delta^2/ds^2)


def test_eq451_bound_holds_for_every_positive_measure():
    """(4.51): <s> = <s e^{-lam s}>_delta / <e^{-lam s}>_delta <= e^{lam s0 - 1}/(lam Pr_delta(s <= s0))."""
    rng = np.random.default_rng(6)
    for _ in range(200):
        s = rng.exponential(5.0, size=12)
        p = rng.exponential(1.0, size=12)
        lam = rng.uniform(0.05, 2.0)
        s0 = max(rng.uniform(0.5, 8.0), s.min())
        mean, rhs = eq451_bound(s, p, lam, s0)
        assert abs(mean - np.sum(s * p) / np.sum(p)) < 1e-12 * mean            # inverse tilt recovers Psi_N
        assert mean <= rhs * (1 + 1e-12)
    # the bound is sharp: a point mass at s = s0 = 1/lam gives equality
    for lam in (0.3, 1.7):
        mean, rhs = eq451_bound([1 / lam], [1.0], lam, 1 / lam)
        assert abs(rhs / mean - 1) < 1e-14
    for k in (0, 5, 40, 200):
        mean, rhs, lam, prob = eq451_sides(10, 2, k, '0.5', 12)
        assert 0 < prob < 1 and mean <= rhs


def test_positive_matching_weight_drives_glued_area_to_infinity():
    """(s/s_ref)^(alpha N) with fixed small packet change: Pr(s <= s0) -> 0 exponentially, <s> -> infinity."""
    sb, ds, delta, s0 = 10, 2, mp.mpf('0.5'), 12
    lam = 2 * delta / ds**2
    # alpha N = 0: the tilted glued law is a Gaussian of mean sb + lam ds^2/2, variance ds^2/2 on s >= 0
    mu0, sd0 = sb + lam * ds**2 / 2, ds / mp.sqrt(2)
    cdf = lambda t: mp.erfc(-(t - mu0) / (sd0 * mp.sqrt(2)))
    assert abs(glued_probability_below(sb, ds, 0, lam, s0) - (cdf(s0) - cdf(0)) / (2 - cdf(0))) < 1e-12
    Z0, mean0, _, _ = glued_moments(sb, ds, 0, lam)
    trunc = mu0 + sd0 * mp.npdf(-mu0 / sd0) / (1 - mp.ncdf(-mu0 / sd0))
    assert abs(mean0 - trunc) < 1e-12
    assert packet_infidelity(sb, ds, delta) < 0.016                           # the change is small and fixed
    probs, means = [], []
    for k in (0, 25, 50, 100, 200, 400):
        probs.append(glued_probability_below(sb, ds, k, lam, s0))
        means.append(glued_moments(sb, ds, k, 0)[1])
        bound = tail_ratio_bound(sb, ds, k, lam, s0, 18)
        assert probs[-1] <= bound
    assert all(a > b for a, b in zip(probs, probs[1:]))
    rates = [mp.log(probs[i + 1] / probs[i]) / (k1 - k0)
             for i, (k0, k1) in enumerate(zip((0, 25, 50, 100, 200, 400)[:-1], (25, 50, 100, 200, 400)))]
    assert all(r < -0.06 for r in rates[2:])                                  # exponential in N
    assert all(a < b for a, b in zip(means, means[1:]))
    for k, m in zip((100, 200, 400), means[3:]):
        saddle = sb / 2 + mp.sqrt(sb**2 / 4 + k * ds**2 / 2)
        assert abs(m / saddle - 1) < 0.01                                     # <s> ~ ds sqrt(alpha N / 2)
    mean, rhs, _, _ = eq451_sides(sb, ds, 400, delta, s0)
    assert mean > 3 * sb and rhs > 1e30                                       # (4.51) holds and says nothing


def test_displacement_elements_bch_phase_and_moyal_composition():
    """(7.7)-(7.8): D(z)D(w) = e^{i Im(z conj w)} D(z+w); gluing two steps composes the Fourier data."""
    rng = np.random.default_rng(8)
    K = 70
    for _ in range(4):
        z, w = complex(*rng.normal(size=2) * 0.6), complex(*rng.normal(size=2) * 0.6)
        Dz = disp_truncated(z, K)
        for m in range(4):
            for n in range(4):
                assert abs(complex(disp_elem(m, n, z)) - Dz[m, n]) < 1e-13
                prod = mp.fsum(disp_elem(m, j, z) * disp_elem(j, n, w) for j in range(60))
                assert abs(prod - moyal_phase(z, w) * disp_elem(m, n, z + w)) < 1e-14
    # operator-valued Fourier data on a spectator qubit: order F2 F1 and the phase sign both matter
    F = [rng.normal(size=(2, 2)) + 1j * rng.normal(size=(2, 2)) for _ in range(4)]
    assert np.max(np.abs(F[2] @ F[0] - F[0] @ F[2])) > 0.1
    zs = [0.3 - 0.4j, -0.5 + 0.2j]
    ws = [0.6 + 0.1j, -0.2 - 0.45j]
    U1 = sum(np.kron(disp_truncated(w, K), Fk) for w, Fk in zip(ws, F[:2]))
    U2 = sum(np.kron(disp_truncated(z, K), Fl) for z, Fl in zip(zs, F[2:]))
    glued = U2 @ U1
    composed = compose_discrete(list(zip(zs, F[2:])), list(zip(ws, F[:2])))
    for m in range(4):
        for n in range(4):
            pred = sum(complex(disp_elem(m, n, zz)) * G for zz, G in composed)
            assert np.max(np.abs(glued[2 * m:2 * m + 2, 2 * n:2 * n + 2] - pred)) < 1e-12
    # two modes: the phase is exp(i Im sum_j z_j conj(w_j))
    K2 = 22
    z2, w2 = np.array([0.3 + 0.2j, -0.25 + 0.1j]), np.array([-0.1 + 0.35j, 0.2 - 0.3j])
    D = lambda v: np.kron(disp_truncated(v[0], K2), disp_truncated(v[1], K2))
    lhs, rhs = (D(z2) @ D(w2))[:K2 * 2, :K2 * 2], (moyal_phase(z2, w2) * D(z2 + w2))[:K2 * 2, :K2 * 2]
    assert np.max(np.abs(lhs[:3, :3] - rhs[:3, :3])) < 1e-12


def test_fourier_completeness_and_four_graviton_matrix_element():
    """(7.7), (7.9): F(z) = Tr[D(z)^dag U]/pi per mode and <34|D(z)|12> = conj(z1 z2) z3 z4 e^{-|z|^2/2}."""
    nodes, weights = polar_rule()
    assert abs(np.sum(weights) - np.pi) < 1e-12                                # int d^2z e^{-|z|^2}
    assert abs(np.sum(weights * np.abs(nodes) ** 4) - 2 * np.pi) < 1e-12       # int |z|^4 e^{-|z|^2}
    for m, n, mm, nn in [(0, 1, 0, 1), (2, 1, 2, 1), (1, 0, 0, 1), (3, 0, 3, 0), (1, 2, 2, 1)]:
        val = sum(wt * np.exp(abs(z) ** 2) * complex(fourier_coefficient(m, n, z) * disp_elem(mm, nn, z))
                  for z, wt in zip(nodes, weights))
        assert abs(val - (1.0 if (m, n) == (mm, nn) else 0.0)) < 1e-12
    rng = np.random.default_rng(9)
    for _ in range(3):
        z = rng.normal(size=4) * 0.5 + 1j * rng.normal(size=4) * 0.5
        closed = np.conj(z[0] * z[1]) * z[2] * z[3] * np.exp(-np.sum(np.abs(z) ** 2) / 2)
        assert abs(complex(four_mode_element(z)) - closed) < 1e-15
        mats = [disp_truncated(zj, 40) for zj in z]
        fock = mats[0][0, 1] * mats[1][0, 1] * mats[2][1, 0] * mats[3][1, 0]
        assert abs(fock - closed) < 1e-14
    # (7.9) for U = |34><12| (x) 1: F factorises into Tr[D(z_j)^dag |out_j><in_j|]/pi and the
    # integral of conj(z1 z2) z3 z4 e^{-|z|^2/2} F(z) returns <34|U|12> = 1; U = |12><34| gives 0
    def amplitude(outs, ins):
        total = 1.0
        for j, (o, i) in enumerate(zip(outs, ins)):
            weight = (lambda z: np.conj(z)) if j < 2 else (lambda z: z)
            total *= sum(wt * np.exp(abs(z) ** 2 / 2) * weight(z) * complex(fourier_coefficient(o, i, z))
                         for z, wt in zip(nodes, weights))
        return total
    assert abs(amplitude((0, 0, 1, 1), (1, 1, 0, 0)) - 1) < 1e-12
    assert abs(amplitude((1, 1, 0, 0), (0, 0, 1, 1))) < 1e-12


def test_rotation_reduction_eq76_needs_the_symmetry():
    """(7.6): <34|S|12> = (<+|S|+> - <-|S|->)/2 iff S commutes with the pi/2 rotation."""
    basis = two_particle_basis()
    P = rotation_operator(basis)
    assert np.allclose(np.linalg.matrix_power(P, 4), np.eye(len(basis)))
    rng = np.random.default_rng(10)
    H0 = rng.normal(size=(10, 10)) + 1j * rng.normal(size=(10, 10))
    H0 = H0 + H0.conj().T
    Hs = sum(np.linalg.matrix_power(P, k) @ H0 @ np.linalg.matrix_power(P.T, k) for k in range(4))
    for H, invariant in ((Hs, True), (H0, False)):
        S = evolve(H, 0.37, 1.0)
        left, right = eq76_sides(S, basis)
        S12 = eq76_sides(S.T, basis)[0]                                        # <12|S|34>
        assert abs(right - 0.5 * (left + S12)) < 1e-14
        assert (abs(left - right) < 1e-13) == invariant
        if not invariant:
            assert abs(left - right) > 1e-3


def test_operator_ordering_shifts_the_two_to_two_amplitude_at_order_hbar():
    """Sec. 7.3: Weyl and normal ordering of the same step Hamiltonian give different S_{34,12}."""
    basis = two_particle_basis()
    assert weyl_correction_coefficient(basis) == 4.0
    P = rotation_operator(basis)
    g, mu, theta = 1.3, 0.7, 0.9
    diffs = []
    for hbar in (1e-2, 1e-3, 1e-4):
        T = theta / (g * hbar)                                                # hbar g T = theta fixed
        amps = {}
        for order in ('weyl', 'normal'):
            H = dressed_exchange_hamiltonian(g, mu, 0.0, order, hbar, basis)
            assert np.allclose(H, H.T) and np.allclose(P @ H, H @ P)            # Hermitian, R-invariant
            S = evolve(H, T, hbar)
            amp, rhs = eq76_sides(S, basis)
            assert abs(amp - rhs) < 1e-12                                      # (7.6) holds either way
            amps[order] = amp
        assert abs(amps['normal'] + 1j * np.sin(theta)) < 1e-12
        assert abs(amps['weyl'] + 1j * np.sin(theta * (1 + 4 * mu * hbar))) < 1e-12
        diffs.append((amps['weyl'] - amps['normal']) / hbar)
    assert abs(diffs[-1] + 4j * mu * theta * np.cos(theta)) < 1e-3             # O(hbar), exact coefficient
    # a quartic self-coupling only re-phases the sector: e^{-6 i kappa hbar T}
    kappa, hbar, T = 0.4, 0.05, 3.0
    amps = [eq76_sides(evolve(dressed_exchange_hamiltonian(g, 0.0, kappa, o, hbar, basis), T, hbar), basis)[0]
            for o in ('weyl', 'normal')]
    assert abs(amps[0] - np.exp(-6j * kappa * hbar * T) * amps[1]) < 1e-12 and abs(abs(amps[0]) - abs(amps[1])) < 1e-12
