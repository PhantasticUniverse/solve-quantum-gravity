"""Part I.A: credit for the exact steps of v2 App. F.3 and the Sec. 5.3 / App. D identities it uses."""

import math
from fractions import Fraction

import numpy as np
import sympy as sp

from f3_steps import (
    alpha_squared_one_mode,
    bathtub_value,
    boost_ratio,
    boosted_change,
    d20_closed_form,
    d20_from_characteristic_function,
    d20_gauss_hermite,
    d21_left_side,
    f14_packet_moments,
    f15_cauchy_schwarz_bound,
    f15_lower_envelope,
    f15_sharp_envelope,
    f16_bound,
    f17a_defect,
    f17d_defect,
    one_mode_states,
    regular_replica_ratio,
    resolvent_wavefunction_data,
    wigner_transform,
)


def test_f14_wigner_constant_five_and_f15_sharp_envelope():
    """(F.14b): W_1 = (4|alpha|^2 - 1) W_Omega exactly (SymPy Wigner transform of a^dag psi_0), the Gaussian is
    (C.16a), and for alpha of (F.14a) with two modes E[(4|alpha|^2 - 1)^2] = 8|v|^4 - 4|v|^2 + 1 = 5 at |v| = 1,
    independent of Delta_j, hbar and v.  (F.15) holds; the sharp envelope over 0 <= f <= 1 is m (1 + 2 log(1/m)),
    attained by an indicator, never above sqrt(5 m) (max ratio 4 e^{-3/4} / sqrt 5) and o(sqrt m)."""
    x, p = sp.symbols("x p", real=True)
    delta, hbar = sp.symbols("Delta hbar", positive=True)
    psi0, psi1 = one_mode_states(x, delta)
    w0 = wigner_transform(psi0, x, p, hbar)
    w1 = wigner_transform(psi1, x, p, hbar)
    c16a = sp.exp(-(x**2) / (2 * delta**2) - 2 * delta**2 * p**2 / hbar**2) / (sp.pi * hbar)
    assert sp.simplify(w0 - c16a) == 0
    assert sp.simplify(w1 - (4 * alpha_squared_one_mode(x, p, delta, hbar) - 1) * w0) == 0
    # R = 2|alpha|^2 is Exp(1) under W_Omega: Laplace transform 1/(1 + s)
    s = sp.Symbol("s", positive=True)
    lap = sp.integrate(w0 * sp.exp(-2 * s * alpha_squared_one_mode(x, p, delta, hbar)), (x, -sp.oo, sp.oo), (p, -sp.oo, sp.oo))
    assert sp.simplify(lap**2 - 1 / (1 + s) ** 2) == 0 and lap.is_positive
    # multi-mode constant (F.14b) by exact Gaussian moments
    for n_modes in (1, 2):
        first, second, norm2, coeffs = f14_packet_moments(n_modes)
        assert sp.expand(first - (2 * norm2 - 1)) == 0
        assert sp.expand(second - (8 * norm2**2 - 4 * norm2 + 1)) == 0
        assert second.free_symbols <= set(coeffs)
    first, second, norm2, coeffs = f14_packet_moments(2)
    unit = {coeffs[0]: sp.Rational(3, 5), coeffs[1]: 0, coeffs[2]: 0, coeffs[3]: sp.Rational(4, 5)}
    assert second.subs(unit) == 5 and first.subs(unit) == 1
    # (F.15) envelope: int_{R0}^inf (2r - 1) e^-r dr = (2 R0 + 1) e^-R0 with e^-R0 = m
    r, r0, m = sp.Symbol("r", positive=True), sp.Symbol("R0", positive=True), sp.Symbol("m", positive=True)
    tail = sp.integrate((2 * r - 1) * sp.exp(-r), (r, r0, sp.oo))
    assert sp.simplify(tail - (2 * r0 + 1) * sp.exp(-r0)) == 0
    assert sp.simplify(tail.subs(r0, sp.log(1 / m)) - f15_sharp_envelope(m)) == 0
    # envelope <= sqrt(5 m): with m = e^-t the ratio (1 + 2t) e^{-t/2} / sqrt 5 peaks at t = 3/2
    t = sp.Symbol("t", positive=True)
    ratio = (1 + 2 * t) * sp.exp(-t / 2)
    assert sp.solve(sp.diff(ratio, t), t) == [sp.Rational(3, 2)]
    peak = ratio.subs(t, sp.Rational(3, 2))
    assert sp.simplify(peak - 4 * sp.exp(-sp.Rational(3, 4))) == 0
    assert sp.N(peak / sp.sqrt(5), 30) < sp.Rational(846, 1000) and sp.N(16 * sp.exp(-sp.Rational(3, 2)), 30) < 5
    # random step functions never beat the envelope; the indicator attains it
    rng = np.random.default_rng(24)
    for _ in range(400):
        edges = np.concatenate(([0.0], np.sort(rng.uniform(0.0, 8.0, 7)), [np.inf]))
        vals = rng.uniform(0.0, 1.0, 8)
        mass, val = bathtub_value(vals, edges)
        assert f15_lower_envelope(mass) - 1e-12 <= val <= f15_sharp_envelope(mass) + 1e-12
        assert f15_sharp_envelope(mass) <= f15_cauchy_schwarz_bound(mass) + 1e-12
    for mm in (0.5, 0.1, 1e-3, 1e-6):
        mass, val = bathtub_value(np.array([1.0]), np.array([np.log(1 / mm), np.inf]))
        assert math.isclose(mass, mm, rel_tol=1e-12) and math.isclose(val, f15_sharp_envelope(mm), rel_tol=1e-12)
    assert f15_sharp_envelope(1e-6) / f15_cauchy_schwarz_bound(1e-6) < 0.013


def test_c15_identity_and_f16_markov_constant_quarter_is_sharp():
    """(C.15): ||psi - Psi_L||^2 + Q[Psi_L]/L = 1 - <psi|Psi_L> and Q[Psi_L] <= L/4 hold exactly for
    Psi_L = L (L + u)^-1 psi (rational spectral data); equality at a point mass u = L.  Markov then gives
    ||(1 - P_D) Psi_L||^2 <= L/(4 l), so (F.16) holds with the printed L/(2 l) and with the sharp L/(4 l):
    a point mass at u = L (1 + 1/n), l = L, has excluded weight (n/(2n+1))^2 -> 1/4."""
    rng = np.random.default_rng(2024)
    for trial in range(60):
        n = int(rng.integers(2, 9))
        raw = [Fraction(int(v)) for v in rng.integers(1, 20, n)]
        probs = [v / sum(raw) for v in raw]
        readings = [Fraction(int(v), int(rng.integers(1, 7))) for v in rng.integers(0, 60, n)]
        L = Fraction(int(rng.integers(1, 30)), int(rng.integers(1, 5)))
        ell = Fraction(int(rng.integers(1, 80)), int(rng.integers(1, 4)))
        dat = resolvent_wavefunction_data(probs, readings, L, ell)
        assert dat["dist2"] + dat["form"] / L == 1 - dat["overlap"]
        assert dat["form"] <= L / 4
        assert dat["excluded_psi_L"] * ell <= dat["form"]
        lhs = math.sqrt(dat["excluded_psi"])
        assert lhs <= math.sqrt(dat["dist2"]) + math.sqrt(dat["excluded_psi_L"]) + 1e-12
        assert lhs <= f16_bound(dat["overlap"], L, ell, Fraction(1, 4)) + 1e-12
        assert f16_bound(dat["overlap"], L, ell, Fraction(1, 4)) < f16_bound(dat["overlap"], L, ell, Fraction(1, 2))
    L = Fraction(7)
    eq = resolvent_wavefunction_data([Fraction(1)], [L], L, L / 2)
    assert eq["form"] == L / 4
    for n in (1, 10, 100, 1000):
        dat = resolvent_wavefunction_data([Fraction(1)], [L * (1 + Fraction(1, n))], L, L)
        assert dat["excluded_psi_L"] == Fraction(n, 2 * n + 1) ** 2
        assert dat["excluded_psi_L"] <= L / (4 * L)
    assert 1 - 4 * Fraction(1000, 2001) ** 2 < Fraction(1, 1000)


def test_f17a_f17d_excluded_component_bounds_exact_and_attained():
    """(F.17a): for a unitary boost B commuting with P_D, <psi|B|psi> - <psi|P_D B P_D|psi> equals
    <(1-P_D)psi|B|(1-P_D)psi> exactly, so its modulus is <= ||(1-P_D)psi||^2 with equality when B = 1 on the
    excluded space.  (F.17d): the omitted part of the boost change is <= 2p ||psi_L|| ||psi_R||, attained when the
    two right-sided excluded components are opposite and aligned with that of psi_L."""
    rng = np.random.default_rng(17)
    dim, k = 7, 3
    proj = np.diag([1.0] * k + [0.0] * (dim - k)).astype(complex)
    for _ in range(50):
        def haar(n):
            z = rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n))
            q, r = np.linalg.qr(z)
            return q * (np.diag(r) / np.abs(np.diag(r)))
        boost = np.zeros((dim, dim), complex)
        boost[:k, :k], boost[k:, k:] = haar(k), haar(dim - k)
        psi = rng.normal(size=dim) + 1j * rng.normal(size=dim)
        psi /= np.linalg.norm(psi)
        lhs, exact = f17a_defect(psi, boost, proj)
        assert abs(lhs - exact) < 1e-13
        excl = np.linalg.norm(psi - proj @ psi) ** 2
        assert abs(lhs) <= excl + 1e-13
        boost_id = boost.copy()
        boost_id[k:, k:] = np.eye(dim - k)
        lhs_id, _ = f17a_defect(psi, boost_id, proj)
        assert abs(abs(lhs_id) - excl) < 1e-13
    # (F.17d) random states with excluded probability at most p
    for _ in range(50):
        states = []
        for _s in range(3):
            v = rng.normal(size=dim) + 1j * rng.normal(size=dim)
            states.append(v / np.linalg.norm(v))
        psi_l, psi_r, psi_r_eta = states
        p = max(float(np.linalg.norm(s - proj @ s) ** 2) for s in states)
        assert abs(f17d_defect(psi_l, psi_r, psi_r_eta, proj)) <= 2 * p + 1e-13
    # attainment: excluded components +-sqrt(p) along a common direction
    pval = 0.09
    e_in, e_out = np.eye(dim)[0], np.eye(dim)[dim - 1]
    psi_l = np.sqrt(1 - pval) * e_in + np.sqrt(pval) * e_out
    psi_r = np.sqrt(1 - pval) * e_in - np.sqrt(pval) * e_out
    psi_r_eta = np.sqrt(1 - pval) * e_in + np.sqrt(pval) * e_out
    assert math.isclose(abs(f17d_defect(psi_l, psi_r, psi_r_eta, proj)), 2 * pval, rel_tol=1e-14)


def test_one_loop_boost_ratio_d21_and_f17c_value():
    """(5.34): e^eta G0(-d, e^eta d)/G0(-d, d) = 4 e^eta/(1 + e^eta)^2 = sech^2(eta/2), so the boost reduces the
    correlator by tanh^2(eta/2) (1/4 at eta = log 3).  (D.21): if the boost preserved G_sigma the vacuum terms would
    give c_perp tanh^2(eta/2)/4.  (F.17c): the one-loop change at eta = log 3 is exactly c_perp/(16 d^2)."""
    eta = sp.Symbol("eta", real=True)
    d, c = sp.symbols("d c_perp", positive=True)
    ratio = boost_ratio(eta)
    assert sp.simplify((ratio - 4 * sp.exp(eta) / (1 + sp.exp(eta)) ** 2).rewrite(sp.exp)) == 0
    assert sp.simplify((ratio - sp.sech(eta / 2) ** 2).rewrite(sp.exp)) == 0
    assert sp.simplify((1 - ratio - sp.tanh(eta / 2) ** 2).rewrite(sp.exp)) == 0
    assert sp.simplify(ratio.subs(eta, sp.log(3))) == sp.Rational(3, 4)
    assert sp.simplify(boosted_change(sp.log(3), d, c) - c / (16 * d**2)) == 0
    assert sp.simplify((d21_left_side(eta, d, c) - c * sp.tanh(eta / 2) ** 2 / 4).rewrite(sp.exp)) == 0
    assert sp.simplify(d21_left_side(sp.log(3), d, c)) == c / 16
    # the change is positive for every eta > 0 and vanishes only at eta = 0
    for val in (sp.Rational(1, 10), 1, sp.log(3), 5):
        assert boosted_change(val, d, c).subs({d: 1, c: 1}) > 0
    assert boosted_change(0, d, c) == 0


def test_d20_sin_sin_closed_form_f17f_limit_and_d49_cauchy_schwarz():
    """(D.20): E sin(jL X) sin(jR Y) = exp(-(jL^2 GLL + jR^2 GRR)/2) sinh(jL jR GLR) for centred Gaussian (X, Y),
    from the characteristic function and by independent Gauss-Hermite quadrature; odd in jL (so the sign of jL fixes
    delta_eta > 0).  (F.17f): the j -> 0 limit of <O>/j^2 is GLR and of delta_eta/j^2 is the change of GLR, with
    the dominating bound |sin a sin b| <= |a b|.  (D.49): Z2cyc/Z1^2 >= 1/int e^s d(s), with equality iff
    k_a(s) is proportional to e^s."""
    jl, jr, j = sp.symbols("j_L j_R j", real=True)
    gll, grr = sp.symbols("G_LL G_RR", positive=True)
    glr, g0, g1 = sp.symbols("G_LR G0 G1", real=True)
    closed = d20_closed_form(jl, jr, gll, grr, glr)
    assert sp.simplify((closed - d20_from_characteristic_function(jl, jr, gll, grr, glr)).rewrite(sp.exp)) == 0
    assert sp.simplify(closed.subs(jl, -jl) + closed) == 0
    for args in ((0.9, -1.3, 1.0, 2.0, 0.7), (0.4, 0.6, 0.5, 0.8, -0.3), (1.7, 1.1, 1.2, 0.9, 0.95)):
        assert abs(d20_gauss_hermite(*args) - d20_closed_form(*args)) < 1e-13
    assert sp.limit(d20_closed_form(j, j, gll, grr, glr) / j**2, j, 0) == glr
    delta_eta = d20_closed_form(j, j, gll, grr, g1) - d20_closed_form(j, j, gll, grr, g0)
    assert sp.simplify(sp.limit(delta_eta / j**2, j, 0) - (g1 - g0)) == 0
    grid = np.linspace(-6.0, 6.0, 41)
    for jj in (0.05, 0.5, 2.0):
        a, b = np.meshgrid(jj * grid, jj * grid)
        assert np.all(np.abs(np.sin(a) * np.sin(b)) <= np.abs(a * b) + 1e-15)
    # (D.49) on a three-area measure
    areas = [0, 1, 2]
    mu = [Fraction(1, 2), Fraction(1, 3), Fraction(1, 6)]
    kernels = [[sp.Rational(1, 2), sp.Rational(1, 3)], [sp.Rational(1, 5)], [sp.Rational(2, 7), sp.Rational(1, 9), 1]]
    r2, bound = regular_replica_ratio(areas, [sp.Rational(m.numerator, m.denominator) for m in mu], kernels)
    assert sp.N(r2 - bound, 40) > 0
    kappa = sp.Rational(3, 11)
    tight = [[kappa * sp.exp(s)] * len(ks) for s, ks in zip(areas, kernels)]
    r2_eq, bound_eq = regular_replica_ratio(areas, [sp.Rational(m.numerator, m.denominator) for m in mu], tight)
    assert sp.simplify(r2_eq - bound_eq) == 0
