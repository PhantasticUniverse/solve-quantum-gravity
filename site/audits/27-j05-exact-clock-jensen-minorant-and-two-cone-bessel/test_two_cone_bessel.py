import mpmath as mp
import numpy as np
import sympy as sp

from two_cone_bessel import (
    PairKernel, amplitude, bessel_j, bessel_zeros, bogoliubov, bump_window,
    cancelling_combination, composite_nodes, gamma, galerkin_frequencies,
    harmonic_test_vector, in_mode, mode_norm, omega_form, transport,
    vertex_kernel, wedge_remainder, window_moments,
)


def test_bessel_modes_solve_the_clock_with_the_natural_condition():
    """phi = e^{-i a tau} J0(a tau) satisfies H(psi, phi) = Omega(psi, 8 pi i a phi) iff J1(a) = 0."""
    tau, a = sp.symbols('tau a', positive=True)
    phi = sp.exp(-sp.I * a * tau) * sp.besselj(0, a * tau)
    d = sp.diff(phi, tau)
    bulk = sp.diff(tau * d, tau) + sp.I * a * (2 * tau * d + phi)
    assert sp.simplify(sp.expand(sp.expand_func(bulk))) == 0
    boundary = (8 * sp.pi * d + 8 * sp.pi * sp.I * a * phi).subs(tau, 1)
    assert sp.simplify(boundary + 8 * sp.pi * a * sp.besselj(1, a) * sp.exp(-sp.I * a)) == 0

    xs = np.concatenate([np.linspace(0, 20, 81), np.linspace(20.5, 3000, 81)])
    for order in (0, 1):
        ref = np.array([float(mp.besselj(order, x)) for x in xs])
        assert np.max(np.abs(bessel_j(order, xs) - ref)) < 5e-15
    nu = bessel_zeros(40)
    n = np.arange(1, 41)
    assert np.all((np.pi * n < nu) & (nu < np.pi * (n + 1)))
    assert np.max(np.abs(bessel_j(1, nu))) < 1e-14

    # Weak form on the reduced sector, tested against charge-free polynomials psi.
    t, w = composite_nodes(np.linspace(0, 1, 41), 16)
    rng = np.random.default_rng(7)
    for a_value, good in [(nu[0], True), (nu[2], True), (float(mp.besseljzero(0, 2)), False)]:
        phi_v = np.exp(-1j * a_value * t) * bessel_j(0, a_value * t)
        dphi = np.exp(-1j * a_value * t) * (-1j * a_value * bessel_j(0, a_value * t)
                                            - a_value * bessel_j(1, a_value * t))
        defects = []
        for _ in range(5):
            c = rng.normal(size=6)
            powers = np.arange(1, 7)[:, None]
            psi, dpsi = c @ t ** powers, c @ (powers * t ** (powers - 1))
            charge = np.sum(c) - np.sum(w * psi)  # Q(psi) = psi(1) - int psi
            psi, dpsi = psi - charge * 2 * t, dpsi - charge * 2  # Q(2 tau) = 1
            assert abs(np.sum(c) - 2 * charge - np.sum(w * psi)) < 1e-12
            h = 8 * np.pi * np.sum(w * t * dpsi * dphi)
            om = 8j * np.pi * a_value * np.sum(w * t * (psi * dphi - phi_v * dpsi))
            defects.append(abs(h - om) / abs(h))
        assert (max(defects) < 1e-11) == good
        assert good or min(defects) > 1e-3

    # Positive Klein-Gordon norm i Omega(conj b, b) = nu J0(nu)^2 in chi form.
    r, wr = composite_nodes(np.linspace(0, 1, 201), 16)
    b, db = in_mode(nu[:12, None], r[None, :])
    norms = (1j * omega_form(b.conj(), db.conj(), b, db, wr)).real
    assert np.allclose(norms, mode_norm(nu[:12]), rtol=1e-11)
    assert np.all(norms > 0)
    assert abs(np.pi / 2 * mode_norm(nu[39]) - 1) < 0.01 < abs(np.pi / 2 * mode_norm(nu[0]) - 1)


def test_reduced_galerkin_spectrum_is_eight_pi_j1():
    """Independent polynomial Galerkin on Q = 0 modulo the shift gives omega_n = 8 pi j_{1,n}."""
    freq = galerkin_frequencies(degree=41)
    nu = bessel_zeros(8)
    assert np.allclose(freq[:8] / (8 * np.pi), nu, rtol=1e-9, atol=0)
    dirichlet = np.array([float(mp.besseljzero(0, n)) for n in range(1, 9)])
    assert np.min(np.abs(freq[:8, None] / (8 * np.pi) - dirichlet[None, :])) > 0.1
    coarse = galerkin_frequencies(degree=21)
    assert np.all(coarse[:4] >= freq[:4] - 1e-9)


def test_transport_is_an_antisymplectic_involution_exactly():
    """E^2 = id, E s = s, Q o E = -Q, Omega(Ef, Eg) = -Omega(f, g), and the (11) identity."""
    rho = sp.symbols('rho')
    omega = lambda a, b: sp.integrate(a * sp.diff(b, rho) - sp.diff(a, rho) * b, (rho, 0, 1))
    charge = lambda b: b.subs(rho, 1) - 2 * sp.integrate(b, (rho, 0, 1))
    move = lambda chi: sp.expand(chi.subs(rho, 1) - chi.subs(rho, 1 - rho))
    rng = np.random.default_rng(11)
    for _ in range(4):
        f, g = [sum(sp.Rational(int(c), 7) * rho**k for k, c in enumerate(rng.integers(-9, 10, 5), 1))
                for _ in range(2)]
        assert sp.expand(move(move(f)) - f) == 0
        assert move(f).subs(rho, 0) == 0
        assert charge(move(f)) == -charge(f)
        assert omega(move(f), move(g)) == -omega(f, g)
        big_a = f.subs(rho, 1 - rho)
        formula = -big_a.subs(rho, 0) * g.subs(rho, 1) + 2 * sp.integrate(big_a * sp.diff(g, rho), (rho, 0, 1))
        assert omega(f, move(g)) == formula
    assert sp.expand(move(rho) - rho) == 0
    assert omega(rho, rho**3) == charge(rho**3) == sp.Rational(1, 2)
    # Numerical transport of a mode agrees with the closed operator.
    e = transport(lambda r: np.sin(3 * r) * r)
    r = np.linspace(0, 1, 7)
    assert np.allclose(e(r), np.sin(3.0) - np.sin(3 * (1 - r)) * (1 - r))


def test_bogoliubov_matrix_is_skew_hermitian_not_antisymmetric():
    """beta_mn = -conj(beta_nm): imaginary diagonal, so beta + beta^T != 0."""
    alpha, beta = bogoliubov(256)
    nu = bessel_zeros(256)
    # Direct pairing Omega(a_m, E b_n) with E applied to samples, for a few entries.
    r, w = composite_nodes(np.linspace(0, 1, 801), 12)
    for m, n in [(1, 1), (1, 2), (2, 1), (5, 9), (17, 4)]:
        out, dout = in_mode(nu[m - 1], r)
        out, dout = out.conj(), dout.conj()
        end, _ = in_mode(nu[n - 1], np.ones(1))
        back, dback = in_mode(nu[n - 1], 1 - r)
        moved, dmoved = end[0] - back, dback
        scale = np.sqrt(mode_norm(nu[m - 1]) * mode_norm(nu[n - 1]))
        direct = 1j * omega_form(out, dout, moved, dmoved, w) / scale
        assert abs(direct - beta[m - 1, n - 1]) < 1e-12
        # alpha_mn = -i Omega(conj(a_m), E b_n) / sqrt(N_m N_n), conj(a_m) = b_m.
        direct = -1j * omega_form(out.conj(), dout.conj(), moved, dmoved, w) / scale
        assert abs(direct - alpha[m - 1, n - 1]) < 1e-12
    assert np.max(np.abs(beta + beta.T.conj())) < 1e-12
    assert np.max(np.abs(np.diag(beta).real)) < 5e-14
    assert np.min(-np.diag(beta)[:64].imag) > 0.002
    assert np.max(np.abs(beta + beta.T)) > 0.16
    assert np.max(np.abs(beta.real + beta.real.T)) < 1e-12
    # Column identities (12): residual shrinks about fourfold per doubling.
    for n in [0, 1, 3]:
        res = [np.sum(np.abs(alpha[:k, n]) ** 2 - np.abs(beta[:k, n]) ** 2) - 1 for k in (64, 128, 256)]
        assert all(x < 0 for x in res) and abs(res[-1]) < 3e-3
        assert 3.5 < res[0] / res[1] < 4.6 and 3.5 < res[1] / res[2] < 4.6
    pair = alpha[:256, :4].T @ beta[:256, :4] - beta[:256, :4].T @ alpha[:256, :4]
    assert np.max(np.abs(pair)) < 4e-4
    assert np.max(np.abs(bogoliubov(64, panels=800)[1] - beta[:64, :64])) < 1e-12


def test_joint_asymptotics_in_the_wedge_and_off_it():
    """R_mn -> 0 on B_N = I_N x I_N but not on the line m = n^2."""
    _, beta = bogoliubov(256)
    rem = wedge_remainder(beta, bessel_zeros(256))
    deltas = []
    for start in [4, 8, 16, 32]:
        block = np.arange(start, int(np.floor(start ** 1.5)) + 1) - 1
        deltas.append(np.max(np.abs(rem[np.ix_(block, block)])))
    assert all(a > b for a, b in zip(deltas, deltas[1:]))
    assert deltas[-1] < 0.15 and deltas[-1] < deltas[0] * 32 ** -0.25 * np.log(32) / np.log(4) * 4 ** 0.25
    diagonal = np.abs(np.diag(rem))
    assert diagonal[63] < 0.07 and diagonal[255] < diagonal[63]
    line = [abs(rem[n * n - 1, n - 1]) for n in range(6, 17)]
    assert 0.31 < min(line) and max(line) < 0.34 and line[-1] > line[0]


def test_transport_unbounded_and_beta_not_hilbert_schmidt():
    """Theorems 3.7-3.8 with the computed sup remainder delta_N."""
    _, beta = bogoliubov(256)
    rem = wedge_remainder(beta, bessel_zeros(256))
    previous = 0.0
    for start in [4, 8, 16, 32]:
        x, level = harmonic_test_vector(start, 256)
        assert abs(np.sum(x * x) - 1) < 1e-14
        block = np.arange(start, int(np.floor(start ** 1.5)) + 1) - 1
        assert np.array_equal(np.flatnonzero(x), block)
        assert abs(level - np.sum(1.0 / (block + 1.0))) < 1e-14 * level
        delta = np.max(np.abs(rem[np.ix_(block, block)]))
        value = abs(x @ beta @ x)
        assert (1 - delta) * (level - 1 / start) ** 2 / (2 * np.pi * level) <= value
        assert value <= (1 + delta) * level / (2 * np.pi)
        ratio = value / (level / (2 * np.pi))
        assert ratio > previous
        previous = ratio
        harmonic = np.sum(1 / (block + 2.0))
        assert np.sum(np.abs(beta[np.ix_(block, block)]) ** 2) >= (1 - delta) ** 2 / (4 * np.pi**2) * harmonic**2
        # Real x: the antisymmetric real part drops out entirely.
        assert abs(x @ beta.real @ x) < 1e-14
    assert previous > 0.92
    totals = [np.sum(np.abs(beta[:k, :k]) ** 2) for k in (16, 32, 64, 128, 256)]
    for k, total in zip((16, 32, 64, 128, 256), totals):
        assert total >= np.log(k) ** 2 / (8 * np.pi**2)
    gains = np.diff(totals)
    assert np.all(gains > 0.05) and np.all(np.diff(gains) > 0)
    scaled = [n * np.sum(np.abs(beta[n - 1:2 * n, n - 1]) ** 2) for n in (16, 32, 64, 128)]
    assert all(a < b < np.log(2) / (4 * np.pi**2) for a, b in zip(scaled, scaled[1:]))
    assert scaled[-1] > 0.9 * np.log(2) / (4 * np.pi**2)


def test_vertex_moments_control_the_pair_kernel():
    """A(0, r) = L0 - r L1 near the vertex; P ~ L0 k, then -2 L1 sqrt(w w')/(w + w')^2, then o(1/w)."""
    w1, w2, w3 = bump_window(0.3, 0.45), bump_window(0.55, 0.7), bump_window(0.75, 0.9)
    moments = np.array([window_moments(w, [0, 1]) for w in (w1, w2, w3)])
    assert np.allclose(moments[:, 0], 1, atol=1e-13)
    diff = lambda r: w2(r) - w1(r)
    l0, l1 = window_moments(diff, [0, 1])
    r = np.linspace(0.005, 0.29, 12)
    assert np.max(np.abs(amplitude(diff, 0.0, r, 0.7) - (l0 - r * l1))) < 1e-11
    assert np.max(np.abs(amplitude(w2, 0.0, r, 0.7) - (moments[1, 0] - r * moments[1, 1]))) < 1e-11

    # gamma(t) = e^{-it}(1 + it) - 1 on both sides of the series switch at |t| = 1e-2;
    # the series is truncated after t^5, so its error is about t^6 / 144.
    for t in [1e-6, 1e-3, 9e-3, 1.1e-2]:
        with mp.workdps(40):
            exact = complex(mp.exp(-1j * mp.mpf(t)) * (1 + 1j * mp.mpf(t)) - 1)
        error = abs(complex(gamma(t)) - exact)
        assert error < 1e-14 and error <= t**6 / 100 + 1e-16

    kernel = PairKernel(diff, 0.7)
    for w_a, w_b in [(400.0, 400.0), (800.0, 800.0), (400.0, 1200.0)]:
        value = kernel(w_a, w_b)
        lead = vertex_kernel(l1, w_a, w_b)
        assert abs(value / lead - 1) < 2e-2
    assert abs(kernel(800.0, 800.0) / vertex_kernel(l1, 800.0, 800.0) - 1) < 3e-3
    assert abs(kernel(25.0, 25.0) / vertex_kernel(l1, 25.0, 25.0) - 1) > 0.3

    # L0 != 0: a degree-zero vertex term that sees the window only through L0.
    singles = [PairKernel(w, hi) for w, hi in [(w1, 0.45), (w2, 0.7)]]
    for k in singles:
        assert abs(k(800.0, 800.0) - k(400.0, 400.0)) < 2e-3
    tops = [k(800.0, 800.0) - vertex_kernel(m, 800.0, 800.0) for k, m in zip(singles, moments[:2, 1])]
    assert abs(tops[0] - tops[1]) < 1e-3 and abs(tops[0]) > 0.19
    assert abs(tops[0].real) < 2e-3

    # L0 = L1 = 0: faster decay than the vertex kernel.
    c = cancelling_combination(moments)
    three = lambda q: c[0] * w1(q) + c[1] * w2(q) + c[2] * w3(q)
    assert np.allclose(window_moments(three, [0, 1]), 0, atol=1e-12)
    kernel3 = PairKernel(three, 0.9)
    tails = [abs(kernel3(w, w)) * 4 * w for w in (400.0, 800.0)]
    assert tails[1] < 0.01 and tails[1] < tails[0] / 10


def test_window_classes_and_log_coefficient():
    """Two ordered windows always leave L1 < 0; three can cancel L0 and L1; V grows by (4/3) L1^2 log 2."""
    rng = np.random.default_rng(29)
    for _ in range(8):
        cuts = np.sort(rng.uniform(0.05, 1.0, 4))
        first, second = bump_window(cuts[0], cuts[1]), bump_window(cuts[2], cuts[3])
        l0, l1 = (window_moments(second, [0, 1], (cuts[2], cuts[3]))
                  - window_moments(first, [0, 1], (cuts[0], cuts[1])))
        assert abs(l0) < 1e-12 and l1 < -1e-3
    moments = np.array([window_moments(bump_window(a, b), [0, 1])
                        for a, b in [(0.2, 0.3), (0.4, 0.5), (0.6, 0.8)]])
    c = cancelling_combination(moments)
    assert c[0] > 0 > c[1] and c[2] > 0
    assert np.allclose(c @ moments, 0, atol=1e-12)

    w, v, lam = sp.symbols('omega omega_p Lambda', positive=True)
    density = 2 * 4 * w * v / (w + v) ** 4  # 2 |P^0|^2 / L1^2
    # The square [0, 2]^2 minus [0, 1]^2: the infrared end is not part of the kernel's tail.
    shell = (sp.integrate(sp.integrate(density, (v, 0, 2)), (w, 1, 2))
             + sp.integrate(sp.integrate(density, (v, 1, 2)), (w, 0, 1)))
    assert sp.simplify(shell - sp.Rational(4, 3) * sp.log(2)) == 0
    scaled = sp.simplify(density.subs({w: lam * w, v: lam * v}) * lam**2 - density)
    assert scaled == 0
