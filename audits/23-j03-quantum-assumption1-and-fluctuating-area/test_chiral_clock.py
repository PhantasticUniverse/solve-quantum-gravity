from fractions import Fraction
from math import factorial

import numpy as np
import pytest
import sympy as sp

from chiral_clock import arc_blocks, coherent_moments, level_count, oscillator_spectrum


def test_local_pair_filter_preserves_every_occupation_coefficient():
    """Integrate the filtered current on the arc, retaining complex phases."""
    nodes, weights = np.polynomial.legendre.leggauss(32)
    weights = weights / 2
    mode = np.sqrt(2) * np.cos(np.pi * nodes / 2)
    for half_angle in [0.75, np.pi/2, 2.31]:
        radial = np.array([np.exp(1j * half_angle * nodes),
                           np.sqrt(2) * np.exp(2j * half_angle * nodes)])
        first = (radial * weights) @ mode
        for damping in [0, 0.15, 0.6, 5]:
            occupation, pair = arc_blocks(half_angle, damping)
            low = np.outer(first, mode)
            filtered = low + np.exp(-damping) * (radial - low)
            np.testing.assert_allclose(occupation, (radial.conj()*weights) @ radial.T, atol=2e-14)
            np.testing.assert_allclose(pair, (filtered*weights) @ filtered.T, atol=2e-14)
            assert min(np.linalg.eigvalsh(occupation-pair)) > 0
            assert min(np.linalg.eigvalsh(occupation+pair)) > 0


def test_arc_gap_exact_invariants_and_squeezed_ground():
    """Trace and determinant fix both frequencies; direct Fock variational check."""
    # On the half-circle, exp(-2*damping)=1/2 cancels the off-diagonal pair entry.
    mix = 2*sp.sqrt(2)/sp.pi
    d = sp.Matrix([[1, mix], [mix, 2]])
    b = sp.diag(sp.Rational(1, 4), 8/(9*sp.pi**2))
    a, c = d-b, d+b
    exact_sum = sp.sqrt(sp.trace(a*c) + 2*sp.sqrt(a.det()*c.det()))
    frequencies_sum = float(exact_sum)
    gap = (3 - frequencies_sum) / 2
    assert 0 < gap < 0.05
    occupation, pair = arc_blocks(np.pi/2, np.log(2)/2)
    np.testing.assert_allclose(pair, np.array(b).astype(float), atol=3e-16)
    hbar, geometric = 0.78, 3.4
    for offset in [0., gap, 0.2]:
        ground, spacings = oscillator_spectrum(occupation, pair, geometric, hbar, offset)
        assert abs(ground - (geometric+hbar*(offset-gap))) < 2e-15
        assert abs(sum(spacings) - hbar*frequencies_sum) < 2e-15
        assert abs(np.prod(spacings)**2/hbar**4 - float(a.det()*c.det())) < 2e-15
    # At the same arc the unfiltered pair coefficient is the sum-frequency
    # sine integral; infinite damping projects onto the first Dirichlet mode.
    raw_pair = sp.Matrix([[0, -mix/3], [-mix/3, 0]])
    first_mode = sp.Matrix([1/sp.sqrt(2), 4/(3*sp.pi)])
    for eta, band, reported_gap in ((0, raw_pair, 0.0546804),
                                     (np.log(2)/2, b, 0.0279493),
                                     (np.inf, first_mode * first_mode.T, 0.0713618)):
        minus, plus = d - band, d + band
        nu_sum = sp.sqrt(sp.trace(minus * plus) + 2 * sp.sqrt(minus.det() * plus.det()))
        exact_gap = float((3 - nu_sum) / 2)
        actual_d, actual_b = arc_blocks(np.pi/2, eta)
        np.testing.assert_allclose(actual_b, np.array(band).astype(float), atol=3e-16, rtol=0)
        reading, _ = oscillator_spectrum(actual_d, actual_b, geometric, hbar, 0)
        assert abs((geometric - reading)/hbar - exact_gap) < 2e-15
        assert abs(exact_gap - reported_gap) < 5e-8
    # The same normally ordered clock with no pair creation has zero gap.
    unpaired, _ = oscillator_spectrum(occupation, np.zeros_like(pair), geometric, hbar, 0)
    assert abs(unpaired - geometric) < 2e-15
    # Project the exact quadratic Hamiltonian into a finite Fock rectangle.
    dim = 16
    lower = np.diag(np.sqrt(np.arange(1, dim)), 1)
    annihilators = [np.kron(lower, np.eye(dim)), np.kron(np.eye(dim), lower)]
    ham = np.zeros((dim*dim, dim*dim))
    for j, aj in enumerate(annihilators):
        for k, ak in enumerate(annihilators):
            ham += occupation[j,k] * aj.T @ ak + pair[j,k] * (aj @ ak + aj.T @ ak.T)/2
    low_eigenvalues = np.linalg.eigvalsh(ham)
    assert -gap - 2e-15 < low_eigenvalues[0] < -gap + 2e-8
    assert low_eigenvalues[0] < 0 == ham[0, 0]


def test_displaced_current_clock_mean_variance_and_concentration():
    """Fock actions on coherent states and the joint classical/filter limit."""
    occupation, pair = arc_blocks(1.39, 0.37)
    hbar, geometric, offset = 0.4, 3.7, 0.28
    dim = 18
    lower = np.diag(np.sqrt(np.arange(1, dim)), 1)
    def act(state, j, dagger):
        matrix = lower.T if dagger else lower
        return matrix @ state if j == 0 else state @ matrix.T

    for alpha in [np.zeros(2), np.array([0.42-0.27j, -0.31+0.61j])]:
        n = np.arange(dim)
        basis = alpha[:, None]**n / np.sqrt([float(factorial(j)) for j in n])
        state = np.outer(*basis) * np.exp(-np.vdot(alpha, alpha).real/2)
        image = (geometric+hbar*offset) * state
        for j in range(2):
            for k in range(2):
                image += hbar*occupation[j,k] * act(act(state,k,False),j,True)
                image += hbar*pair[j,k]/2 * (act(act(state,k,True),j,True)
                                             + act(act(state,k,False),j,False))
        mean = np.vdot(state, image).real
        variance = np.linalg.norm(image - mean*state)**2
        np.testing.assert_allclose(coherent_moments(alpha, occupation, pair, geometric,
                                                    hbar, offset), [mean, variance], atol=4e-14, rtol=0)
    action = np.array([0.6+0.4j, -0.2+0.77j])
    nodes, weights = np.polynomial.legendre.leggauss(32)
    current = action[0]*np.exp(1.39j*nodes) + np.sqrt(2)*action[1]*np.exp(2.78j*nodes)
    classical = geometric + weights @ current.real**2
    for hbar in [1/50, 1/500, 1/5000]:
        occupation, pair = arc_blocks(1.39, hbar)
        mean, variance = coherent_moments(action/np.sqrt(hbar), occupation, pair,
                                          geometric, hbar, 0)
        assert mean >= geometric
        assert abs(mean-classical) < 2*hbar
        assert 0 < variance < 10*hbar


def test_quadratic_spectral_count_including_threshold_degeneracy():
    """Count threshold lattice points independently and sandwich by triangle areas."""
    with pytest.raises(TypeError, match="exact rational"):
        level_count(0.3, 0, (Fraction(1, 10), Fraction(1, 5)))
    with pytest.raises(TypeError, match="exact rational"):
        level_count(Fraction(2), 0.5, (Fraction(1, 2), Fraction(1, 3)))
    with pytest.raises(TypeError, match="exact rational"):
        level_count(Fraction(3, 10), Fraction(0), (0.1, 0.2))
    with pytest.raises(TypeError, match="exact rational"):
        level_count(Fraction(3, 10), Fraction(0), (Fraction(1, 10), 0.1))
    with pytest.raises(TypeError, match="exact rational"):
        level_count(Fraction(3, 10), Fraction(0), (0.1, Fraction(1, 10)))
    for rates in [(Fraction(3, 4), Fraction(9, 4)), (Fraction(6, 7), Fraction(4, 5))]:
        g = Fraction(17, 5)
        for delta in [Fraction(-1, 100), 0, rates[0], 3*rates[0], 5*rates[1]+rates[0]]:
            exact = sum(n*rates[0]+m*rates[1] <= delta for n in range(24) for m in range(24))
            assert level_count(g+delta, g, rates) == exact
        for t in [300, 600]:
            number = level_count(g+t, g, rates)
            assert t*t <= number * 2*rates[0]*rates[1] <= (t+sum(rates))**2
