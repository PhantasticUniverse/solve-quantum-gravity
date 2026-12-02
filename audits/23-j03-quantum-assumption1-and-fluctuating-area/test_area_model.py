"""Tests of the corner CCR, bounds, area migration and the angular normalization."""

from fractions import Fraction

import numpy as np
import sympy as sp

from area_model import (
    discrete_fibre,
    reference_sum,
    shear_actions,
    shifted_angle,
    vacuum_band_acceptance,
)


def test_corner_half_shift_and_radial_commutator_by_differentiation():
    k, hbar, s = sp.symbols("k hbar s", positive=True)
    q, t = sp.symbols("q t", real=True)
    f = q**3 + t * q
    wave = sp.Function("u")(k, q)
    phase = sp.exp(sp.I * k * f / (2 * hbar))
    x, y = shear_actions(wave, k, q, hbar, f, s)
    angle = shifted_angle(wave, k, hbar, f)
    assert sp.simplify(angle - phase * sp.I * hbar * sp.diff(wave / phase, k)) == 0
    assert sp.simplify(shifted_angle(k * wave, k, hbar, f) - k * angle - sp.I * hbar * wave) == 0
    assert sp.simplify(y + sp.sqrt(s / k) * phase * sp.I * hbar * sp.diff(wave / phase, q)) == 0
    xy, _ = shear_actions(y, k, q, hbar, f, s)
    _, yx = shear_actions(x, k, q, hbar, f, s)
    assert sp.simplify((xy - yx) / sp.I - hbar * s * wave / k) == 0


def test_area_coherence_fibre_compression_and_sharp_floor():
    rng = np.random.default_rng(2301)
    ks = [0.9, 3.1, 6.0]
    dim, n_tests, hbar, solid_angle = 8, 10, 1.4, 0.7
    weights = rng.normal(size=3) + 1j * rng.normal(size=3)
    weights /= np.linalg.norm(weights)
    commutator, energy, states = [], [], []
    for k in ks:
        x, y, unitary = discrete_fibre(k, hbar, n_tests / (2 * solid_angle), 0.8, dim)
        low = unitary[:, :-1]
        bracket = (x @ y - y @ x) / 1j
        commutator.append(n_tests / 2 * bracket)
        energy.append(n_tests / 8 * (x @ x + y @ y))
        states.append(unitary[:, 0])
        strength = hbar * n_tests / (2 * solid_angle * k)
        np.testing.assert_allclose(low.conj().T @ bracket @ low, strength * np.eye(dim - 1), atol=9e-13)
        np.testing.assert_allclose(np.linalg.eigvalsh(bracket)[0], -(dim - 1) * strength, atol=2e-13)
        # Gaussian phase transports a vacuum to positive chirp away from the top defect.
        q_eigs, q_vecs = np.linalg.eigh(x / np.sqrt(n_tests / (2 * solid_angle * k)))
        reference = q_vecs @ (np.exp(0.4j * k * q_eigs**2 / hbar) * q_vecs[0, :])
        np.testing.assert_allclose(states[-1], reference, atol=2e-14)
    expect = np.array([np.vdot(v, c @ v).real for c, v in zip(commutator, states)])
    focus = np.array([np.vdot(v, t @ v).real for t, v in zip(energy, states)])
    total = reference_sum(n_tests, hbar, solid_angle)
    np.testing.assert_allclose(focus * 4, expect, atol=2e-13)
    np.testing.assert_allclose(expect, total / np.array(ks), atol=2e-13)
    np.testing.assert_allclose(min(expect), total / max(ks), atol=2e-13)
    np.testing.assert_allclose(abs(weights)**2 @ expect, total * np.sum(abs(weights)**2 / ks))
    assert abs(np.vdot(states[0], states[-1])) < 0.9


def test_area_band_escape_threshold_and_fixed_lattice_normalization():
    hbar, solid_angle, threshold = Fraction(3, 2), Fraction(2, 5), Fraction(9, 4)
    for n in [4, 8, 32, 128]:
        # Ground energy per fibre, adding n/2 independent vacuum fluctuations.
        ground_at_one = sum(hbar * n / (8 * solid_angle) for _ in range(n // 2))
        dividing_k = ground_at_one / threshold
        for low, high, mass in [
            (dividing_k / 2, dividing_k, 0),
            (dividing_k * 3 / 4, dividing_k * 5 / 4, Fraction(1, 2)),
            (dividing_k, dividing_k * 2, 1),
            (n**3, n**3 + 1, 1),
        ]:
            assert vacuum_band_acceptance(n, hbar, solid_angle, low, high, threshold) == mass
        assert reference_sum(n, hbar, solid_angle) / n**3 == hbar / (4 * n * solid_angle)
        # Patch area at the cap in units 16πG=1 equals K times solid_angle/2.
        cap = Fraction(7, 3)
        for delta in [Fraction(2, 3), Fraction(1, n)]:
            density = 2 * cap / delta
            assert reference_sum(n, hbar, delta) / density == n**2 * hbar / (8 * cap)


def test_integrated_area_ceiling_allows_smooth_pointwise_concentration():
    # u=(1+cos(theta))/2 is uniform under normalized round measure.
    u, m = sp.symbols("u m", nonnegative=True)
    density = (1 + (m + 1) * u**m) / 2
    assert sp.simplify(sp.integrate(density, (u, 0, 1))) == 1
    peak = density.subs(u, 1)
    assert sp.limit(1 / peak, m, sp.oo) == 0
    for n in [4, 8, 16]:
        delta = Fraction(1, n)
        # Integrate over the polar cap u≥1-delta at the increasingly sharp peak.
        m_int = n**3
        mean = (1 + (1 - (1 - delta)**(m_int + 1)) / delta) / 2
        assert mean * delta <= 1
        assert reference_sum(n, Fraction(1), delta) / (2 * mean) >= Fraction(n**2, 8)


def test_corner_flows_transport_the_area_and_preserve_the_capped_floor():
    k, cap, hbar, t = sp.symbols("k M h t", positive=True)
    q = sp.Symbol("q", real=True)
    wave = sp.Function("u")(k, q)
    potential = q**2 + q**3
    for velocity, flow in [(k, k * sp.exp(t)),
                           (k * (1-k/cap), cap*k*sp.exp(t)/(cap+k*(sp.exp(t)-1)))]:
        def generator(f):
            return (velocity * shifted_angle(f, k, hbar, potential)
                    + shifted_angle(velocity*f, k, hbar, potential)) / 2

        assert sp.simplify((generator(k*wave) - k*generator(wave))
                           / (sp.I*hbar) - velocity*wave) == 0
        assert sp.simplify(sp.diff(flow, t) - velocity.subs(k, flow)) == 0
        assert sp.simplify(flow.subs(t, 0) - k) == 0
        assert sp.simplify(sp.diff(flow,k) * velocity - velocity.subs(k,flow)) == 0
    assert sp.simplify(1/flow - 1/cap - sp.exp(-t)*(1/k - 1/cap)) == 0
    for n in [4, 12, 40]:
        # A multiplicatively dilated band carries the entire vacuum packet below the window.
        assert vacuum_band_acceptance(n, Fraction(3, 2), Fraction(1, 2),
                                      n**3, 2*n**3, Fraction(1, 5)) == 1
