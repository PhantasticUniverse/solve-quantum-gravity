"""Audit 20, Part II (C02): the foliation cocycle of Sec. 4.2 (v2 pp. 28–29) and Sec. 7.4 (p. 62)."""

import numpy as np
import sympy as sp

import cocycle as cc
import corner_chart as chart


def test_two_foliation_hamiltonians_differ_by_a_c_number():
    M = cc.model()
    phi, t = cc.PHI, cc.t
    # (4.7a): δ_φ I_t = ι'^*Θ' - ι^*Θ, with ι = id and Θ = Σ p dq.
    pb = cc.pullback_one_form(M["image"])
    theta = [cc.pA, 0, cc.pB, 0]
    for k, x in enumerate(phi):
        assert sp.simplify(sp.diff(M["I"], x) - (pb[k] - theta[k])) == 0
    # (4.7b): ∂_t I_t = [Θ'(∂_t ι') - H'] - [Θ(∂_t ι) - H], with Θ(∂_t ι) = 0 for ι = id.
    assert sp.simplify(sp.diff(M["I"], t) - (M["theta_dt"] - M["Hp"] + M["H"])) == 0
    # c = χ' - χ - I is φ-independent, and (4.8a) H'_c - H_c = ċ.
    c = sp.simplify(M["chi_p"] - M["chi"] - M["I"])
    assert all(sp.diff(c, x) == 0 for x in phi)
    diff = sp.simplify(M["H_cp"] - M["H_c"])
    assert all(sp.simplify(sp.diff(diff, x)) == 0 for x in phi)
    assert sp.simplify(diff - sp.diff(c, t)) == 0
    assert sp.simplify(c - 2 * cc.a_shift * t * (t - 1) * (cc.eA - cc.eB)) == 0      # nonzero in between
    # The foliations coincide at t = 0, 1: I vanishes there, so [χ' - χ] = [c] and (4.8c) closes.
    assert sp.simplify(M["I"].subs(t, 0)) == 0 and sp.simplify(M["I"].subs(t, 1)) == 0
    # (4.8b): with V' = V - [c], the path-integral weight is exp(-i[c]/ℏ) times the old one.
    hbar = sp.Symbol("hbar", positive=True)
    kfun = sp.Function("k")(t)                       # χ'_t is defined up to k(t): c -> c + k, H'_c -> H'_c + k̇
    c_k = c + kfun
    weight_ratio = sp.exp(-sp.I / hbar * sp.integrate(sp.diff(c_k, t), (t, 0, 1)))
    phase_48c = sp.exp(sp.I / hbar * (c_k.subs(t, 1) - c_k.subs(t, 0)))
    assert sp.simplify(phase_48c * weight_ratio) == 1
    # Without -Θ'(∂_t ι') in (3.53b) the difference depends on φ: that term carries the slice motion.
    bad = cc.model(include_theta=False)
    assert sp.simplify(sp.diff(sp.simplify(bad["H_cp"] - bad["H_c"]), cc.qA)) != 0


def test_linear_orderings_cancel_the_cocycle_but_not_the_amplitude():
    n, hbar, lam, e0, a, k1 = 40, 0.25, 0.08, 0.3, 0.6, 0.45
    times = np.linspace(0.0, 1.0, 401)
    tau_dot = lambda s: 1 + a * (1 - 2 * s)               # noqa: E731
    c_dot = lambda s: k1 + a * e0 * (1 - 2 * s)          # noqa: E731
    c_total = k1                                         # [c]_0^1
    terms = {(0, 2): 0.5, (2, 0): 0.5, (4, 0): lam, (0, 0): e0}
    # Pin both quantizers on a low block, away from the truncation edge.
    q, p = cc.canonical_pair(n, hbar)
    blk = slice(0, 12)
    weyl_qqpp = cc.quantize({(2, 2): 1.0}, "weyl", n, hbar)
    assert np.allclose(weyl_qqpp[blk, blk], (q @ q @ p @ p - 2j * hbar * q @ p - hbar**2 / 2 * np.eye(n))[blk, blk])
    normal_qq = cc.quantize({(2, 0): 1.0}, "normal", n, hbar)
    assert np.allclose(normal_qq[blk, blk], (q @ q - hbar / 2 * np.eye(n))[blk, blk])
    normal_q4 = cc.quantize({(4, 0): 1.0}, "normal", n, hbar)
    assert np.allclose(normal_q4[blk, blk], (np.linalg.matrix_power(q, 4) - 3 * hbar * q @ q
                                             + 0.75 * hbar**2 * np.eye(n))[blk, blk])
    amps = {}
    for scheme in ("weyl", "normal"):
        Hq = cc.quantize(terms, scheme, n, hbar)
        one = cc.quantize({(0, 0): 1.0}, scheme, n, hbar)
        assert np.allclose(one, np.eye(n))
        U = cc.evolve(lambda s: tau_dot(s) * Hq / hbar, times)
        Up = cc.evolve(lambda s: (tau_dot(s) * Hq + c_dot(s) * one) / hbar, times)
        assert np.max(np.abs(Up - np.exp(-1j * c_total / hbar) * U)) < 1e-10           # (4.8b)
        glued = np.exp(1j * c_total / hbar) * U.conj().T @ Up                         # (4.8c)
        assert np.max(np.abs(glued - np.eye(n))) < 1e-10
        # A unit that is not represented by 1 leaves the phase exp(-iδ[c]/ℏ) uncancelled.
        delta = 0.1
        Ud = cc.evolve(lambda s: (tau_dot(s) * Hq + c_dot(s) * (1 + delta) * one) / hbar, times)
        residual = np.exp(1j * c_total / hbar) * U.conj().T @ Ud
        assert abs(residual[0, 0] - np.exp(-1j * delta * c_total / hbar)) < 1e-10
        amps[scheme] = U[:, 0]
    # Ordering changes the amplitude on either foliation by more than a phase (q⁴: Weyl vs normal).
    assert abs(abs(amps["weyl"][0]) ** 2 - abs(amps["normal"][0]) ** 2) > 1e-3
    assert abs(abs(amps["weyl"][2]) ** 2 - abs(amps["normal"][2]) ** 2) > 1e-4


def test_weyl_chart_dependence_is_an_hbar_squared_operator():
    q, hbar, psi = cc.qs_, cc.hb, cc.psi(cc.qs_)
    for g, expected in ((q**3 / 3, hbar**2 / 2 * q), (q**2, hbar**2 / 2), (5 * q, 0)):
        # Weyl in the old chart of the symbol (p + g(q))³, i.e. of P³ in the chart (Q, P) = (q, p + g(q)) ...
        old = (cc.weyl_p_power_times(sp.Integer(1), 3, psi) + 3 * cc.weyl_p_power_times(g, 2, psi)
               + 3 * cc.weyl_p_power_times(g**2, 1, psi) + g**3 * psi)
        # ... against Weyl in the new chart, P̂³ with P̂ = p̂ + g(q̂) (implemented by e^{-i∫g/ℏ}).
        new = psi
        for _ in range(3):
            new = cc.p_op(new) + g * new
        diff = sp.simplify(sp.expand(old - new))
        assert sp.simplify(diff - expected * psi) == 0          # (ℏ²/4) g''(q̂) ψ
    # For g'' non-constant the difference does not commute with p̂: two foliations quantized in
    # different charts differ by an operator, not by a phase.
    D = lambda f: hbar**2 / 2 * q * f                            # noqa: E731
    comm = sp.simplify(D(cc.p_op(psi)) - cc.p_op(D(psi)))
    assert sp.simplify(comm - sp.I * hbar**3 / 2 * psi) == 0


def test_corner_support_gives_an_operator_unless_uniform_boost_at_fixed_area():
    x, w = np.polynomial.legendre.leggauss(16)
    phi = np.arange(32) * 2 * np.pi / 32
    X, P = np.meshgrid(x, phi, indexing="ij")
    X, P = X.ravel(), P.ravel()
    W = np.outer(w, np.full(32, 2 * np.pi / 32)).ravel()
    G, area = 1.0 / (8 * np.pi), 5.0                      # 8πG = 1
    rng = np.random.default_rng(4)
    generators = {"uniform": [], "dipole": []}
    for _ in range(6):
        h = rng.normal() * X + rng.normal() * np.sqrt(1 - X**2) * np.cos(P) + rng.normal() * (3 * X**2 - 1)
        h -= np.sum(W * h) / np.sum(W)
        K = chart.area_density(h, W, area) / (8 * np.pi * G)          # K(y) per unit ε0
        generators["uniform"].append(np.sum(W * 0.7 * K))
        generators["dipole"].append(np.sum(W * 0.7 * X * K))
    # A uniform boost at fixed A is the c-number ηA/(8πG): the phase of Sec. 4.3.
    assert np.ptp(generators["uniform"]) < 1e-12 and abs(generators["uniform"][0] - 0.7 * area / (8 * np.pi * G)) < 1e-12
    # A boost profile reaching the corner non-uniformly depends on the h modes: an operator.
    assert np.ptp(generators["dipole"]) > 0.1


def test_constraint_first_virasoro_cocycle_is_not_a_coboundary():
    # ⟨0|[L_m, L_{-m}]|0⟩ = (m³ - m)/12 for one chiral boson (c = 1), from the oscillator algebra.
    from fractions import Fraction

    for m in range(1, 7):
        assert cc.virasoro_vacuum_norm(m, modes=m) == Fraction(m**3 - m, 12)
    # A c-number shift L_0 -> L_0 + f0 (the analogue of H_c -> H_c + ċ) changes ω(m, -m) by 2 m f0 only.
    # No f0 removes (m³ - m)/12 for both m = 2 and m = 3: the central term is a nontrivial cocycle.
    omega = {m: Fraction(m**3 - m, 12) for m in (2, 3)}
    assert omega[2] / (2 * 2) != omega[3] / (2 * 3)
