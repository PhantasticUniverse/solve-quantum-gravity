"""Independent fixtures for closed endpoint ranks, tightness and weak limits."""

from fractions import Fraction

import numpy as np
import sympy as sp

from compactness import (
    comparator_rank,
    comparison_margin,
    discrete_tail_ceiling,
    moving_pair_block,
    window_geometry,
)


def test_closed_rank_includes_multiplicity_and_noncommuting_compressions():
    levels = [1, 3, 3, 8]
    threshold, slope, shift = 5, 2, 1
    clock = np.diag([1, 5, 5, 15])
    assert comparator_rank(levels, threshold, slope, shift) == 3
    assert comparator_rank(levels, Fraction(499, 100), slope, shift) == 1
    assert comparator_rank([0, 1, Fraction(5, 2), 3], 4, 2, 1) == 3
    assert window_geometry(clock, np.eye(4), np.diag(levels), 5, 3) == (3, 3, 0)
    assert window_geometry(clock, np.eye(4), np.diag(levels), 0, 3) == (0, 0, 0)

    # Rotate the ambient comparator, the complex embedding, and the regulator
    # eigenbasis independently. The single accepted vector has core mass 3/4.
    unitary = np.eye(4, dtype=complex)
    unitary[np.ix_([0, 2], [0, 2])] = [[0.6, 0.8j], [0.8j, 0.6]]
    embedding = unitary @ np.array([[1/np.sqrt(2), 0], [0, 1],
                                    [1j/np.sqrt(2), 0], [0, 0]])
    confiner = unitary @ np.diag([0.25, 1, 4.25, 8]) @ unitary.conj().T
    clock = np.array([[4, 2j], [-2j, 4]])
    threshold = 2.05
    rank, trace, tail = window_geometry(clock, embedding, confiner, threshold, 3)
    np.testing.assert_allclose([rank, trace, tail], [1, 0.75, 0.25], atol=2e-14, rtol=0)
    # Compressed H has diagonal entries (9/4, 1); the off-diagonal is all in T.
    margin = comparison_margin(clock, embedding, confiner, 1.5, 2)
    expected = (57 - np.sqrt(1249)) / 16
    assert abs(margin - expected) < 2e-14
    assert comparison_margin(clock, embedding, confiner, 1.5, 0) < 0

    twisted = np.array([[1, 0.5j], [-0.5j, 1]])
    oriented_clock = np.array([[1, 1j], [-1j, 1]])
    oriented_margin = comparison_margin(oriented_clock, np.eye(2), twisted, 1, 0)
    assert abs(oriented_margin + 0.5) < 1e-15

    # The clock's low eigenline is the chiral core; its conjugate is orthogonal.
    chiral = np.array([1, 1j]) / np.sqrt(2)
    chiral_confiner = np.eye(2) - np.outer(chiral, chiral.conj())
    geometry = window_geometry(clock, np.eye(2), chiral_confiner, threshold, 0.5)
    np.testing.assert_allclose(geometry, (1, 1, 0), atol=2e-15, rtol=0)

    # The accepted plane contains both the chiral core and an entire tail line.
    chiral3 = np.r_[chiral, 0]
    chiral_confiner3 = np.eye(3) - np.outer(chiral3, chiral3.conj())
    geometry = window_geometry(np.diag([0., 0., 5.]), np.eye(3), chiral_confiner3, 1, 0.5)
    np.testing.assert_allclose(geometry, (2, 1, 1), atol=2e-15, rtol=0)


def test_first_excluded_energy_attains_the_refined_tail_ceiling():
    budget, cutoff = Fraction(2), Fraction(3)
    ground = Fraction(1, 2)
    previous = 0
    for gap in (Fraction(1), Fraction(1, 8), Fraction(1, 64), Fraction(1, 1024)):
        omitted = cutoff + gap
        tail = discrete_tail_ceiling(budget, ground, omitted)
        assert previous < tail < (budget - ground) / (cutoff - ground)
        assert (1-tail)*ground + tail*omitted == budget
        # One-dimensional isometric compression of the two-level Hamiltonian.
        embedding = np.array([[np.sqrt(float(1-tail))], [1j*np.sqrt(float(tail))]])
        confiner = np.diag([float(ground), float(omitted)])
        clock = np.array([[3.]])
        assert abs(comparison_margin(clock, embedding, confiner, 2, 1)) < 2e-14
        rank, trace, leakage = window_geometry(clock, embedding, confiner, 3, float(cutoff))
        np.testing.assert_allclose([rank, trace, leakage], [1, float(1-tail), float(tail)],
                                   atol=2e-14, rtol=0)
        previous = tail
    assert discrete_tail_ceiling(10, ground, 3) == 1
    # Two independent leakage directions distinguish the largest tail eigenvalue
    # from its trace. Both regulator states have energy two.
    basis = np.array([[np.sqrt(3)/2, 0], [0, np.sqrt(8)/3],
                      [0.5j, 0], [0, 1j/3]])
    confiner = np.diag([0, 1, 5, 9])
    clock = 2*np.eye(2)
    rank, trace, tail = window_geometry(clock, basis, confiner, 2, 4)
    np.testing.assert_allclose([rank, trace, tail], [2, 59/36, 1/4], atol=2e-14, rtol=0)
    assert abs(comparison_margin(clock, basis, confiner, 1, 0) - 1/9) < 2e-14
    # A zero-ground ladder approaching L from above makes E/L sharp as a supremum.
    for denominator in (4, 32, 256):
        omitted = cutoff + Fraction(1, denominator)
        assert budget / cutoff - discrete_tail_ceiling(budget, 0, omitted) == (
            budget / (cutoff * (denominator * cutoff + 1))
        )


def test_gsr_closed_endpoint_trace_and_compact_weak_limit():
    # On l² let H e_j=j e_j and T e_j=(j+1)e_j. The first regulator
    # eigenvalue approaches the endpoint one from alternating sides.
    endpoint = 1
    for n in (5, 6, 15, 16, 31, 32):
        j = np.arange(n+1)
        weights = (j+1).astype(float)
        weights[0] += (-1)**n / n
        clock = np.diag(weights)
        assert comparison_margin(clock, np.eye(n+1), np.diag(j), 1, 0) >= 0
        rank, trace, tail = window_geometry(clock, np.eye(n+1), np.diag(j), endpoint, 3)
        assert (rank, trace, tail) == (n % 2, n % 2, 0)
        # Extend by zero to include the first missing mode e_(n+1).
        extended = np.zeros((n + 2, n + 2))
        extended[:-1, :-1] = np.linalg.inv(np.eye(n + 1) + clock)
        limiting = np.diag(1 / (2 + np.arange(n + 2)))
        assert abs(np.linalg.norm(extended - limiting, ord=2) - 1/(n+3)) < 1e-14
    # A second sequence has fixed q_conf and a remote tail amplitude O(n^-1/2).
    # It tends strongly to e0 even if only the weak form liminf is assumed.
    for n in (4, 17, 64, 257):
        escaped = Fraction(1, n)
        psi = np.array([np.sqrt(float(1-escaped)), 1j*np.sqrt(float(escaped))])
        assert abs(np.vdot(psi, np.diag([0, n]) @ psi) - 1) < 1e-14
        distance_squared = np.linalg.norm(psi - [1, 0])**2
        assert float(escaped) < distance_squared <= 2*float(escaped)

    # A liminf alone can bound the normalized limit reading without forcing
    # the strong limit itself to belong to the limiting spectral window.
    regulator = np.diag([1, 5])
    candidate = regulator - np.full((2, 2), 0.25)
    assert abs(np.linalg.eigvalsh(regulator - candidate)[0]) < 1e-14
    assert np.linalg.eigvalsh(candidate)[0] > 0
    rank, trace, tail = window_geometry(candidate, np.eye(2), np.diag([0, 4]), 1, 2)
    assert rank == 1 and 0.99 < trace < 1 and 0 < tail < 0.01
    assert candidate[0, 0] == 0.75


def test_single_fixed_core_attains_enlarged_reading_without_compact_tails():
    c, d = sp.Rational(3, 5), sp.Rational(4, 5)
    ell = sp.Rational(3, 2)
    penalty = sp.Symbol("M", positive=True)
    block = moving_pair_block(ell, penalty, c, d)
    low = sp.Matrix([c, sp.I*d])
    assert sp.simplify(block * low - ell * low) == sp.zeros(2, 1)
    # Minimise over the escaping coordinate at fixed core coordinate x_0=1.
    reduced = sp.factor(block.det() / block[1, 1])
    assert sp.simplify(1/reduced - (c**2/ell + d**2/penalty)) == 0
    assert sp.limit(reduced, penalty, sp.oo) == sp.Rational(25, 6) > ell
    argmin = sp.cancel(-block[1, 0] / block[1, 1])
    assert sp.limit(argmin, penalty, sp.oo) == 4*sp.I/3
    # The resolvents send e0 to a vector whose moving tail has nonzero limit.
    response = (sp.eye(2) + block).inv()[:, 0]
    assert sp.limit(response[1], penalty, sp.oo) == 24*sp.I/125
    for n in (3, 7, 31):
        # The positive confiner with levels j would charge n d² on the moving line.
        comparator_cost = (low.H * sp.diag(0, n) * low)[0]
        assert comparator_cost == n * d**2 > ell
        numeric = np.array(block.subs(penalty, n+ell)).astype(complex)
        mineig, upper = np.linalg.eigvalsh(numeric)
        np.testing.assert_allclose([mineig, upper], [float(ell), float(n+ell)], atol=1e-13, rtol=0)


def test_negative_compact_resolvent_loses_both_trapping_and_rank():
    for n in (4, 12, 48):
        levels = -np.arange(1, n+1)
        confiner = np.diag(levels)
        clock = np.zeros((n, n))
        assert comparison_margin(clock, np.eye(n), confiner, 1, 0) == 1
        assert comparator_rank(levels, 1, 1, 0) == 0
        rank, trace, tail = window_geometry(clock, np.eye(n), confiner, 1, 2)
        assert (rank, trace, tail) == (n, 0, 1)
        # The largest singular value in the next dyadic resolvent block occurs
        # at the first omitted level; the same bound controls its entire tail.
        next_block = -np.diag(np.arange(n+1, 2*n+1)) - 1j*np.eye(n)
        largest = np.linalg.norm(np.linalg.inv(next_block), ord=2)
        assert abs(largest - 1/np.sqrt((n+1)**2+1)) < 1e-15
