"""Closed windows, compression to a finite core, and a moving two-level form."""

import numpy as np
import sympy as sp


def comparator_rank(levels, threshold, slope, shift):
    """Count the nonnegative comparator levels up to the form energy budget."""
    budget = (threshold + shift) / slope
    return sum(0 <= level <= budget for level in levels)


def comparison_margin(clock, embedding, confiner, slope, shift):
    """Bottom of the regulated form difference, using the embedding adjoint."""
    pulled_back = embedding.conj().T @ confiner @ embedding
    difference = clock + shift * np.eye(clock.shape[0]) - slope * pulled_back
    return np.linalg.eigvalsh(difference)[0]


def window_geometry(clock, embedding, confiner, threshold, cutoff):
    """Return accepted rank, trace in [0,cutoff], and greatest tail probability.

    Uses closed endpoints with no numerical tolerance. The endpoint fixtures
    use exact diagonal matrices.
    """
    energies, vectors = np.linalg.eigh(clock)
    accepted = embedding @ vectors[:, (energies >= 0) & (energies <= threshold)]
    levels, basis = np.linalg.eigh(confiner)
    core = basis[:, (levels >= 0) & (levels <= cutoff)]
    overlaps = core.conj().T @ accepted
    trace = np.sum(np.abs(overlaps) ** 2)
    tail = accepted - core @ overlaps
    leakage = np.linalg.norm(tail, ord=2) ** 2 if accepted.shape[1] else 0.0
    return accepted.shape[1], trace, leakage


def discrete_tail_ceiling(budget, ground, first_omitted):
    """Two-point energy bound for ground <= budget and ground < first_omitted."""
    return min(1, (budget - ground) / (first_omitted - ground))


def moving_pair_block(threshold, penalty, core_amplitude, tail_amplitude):
    """Hermitian block of the moving line on (e_0,e_N); c²+d²=1, c,d real."""
    low = sp.Matrix([core_amplitude, sp.I * tail_amplitude])
    high = sp.Matrix([sp.I * tail_amplitude, core_amplitude])
    return threshold * (low * low.H) + penalty * (high * high.H)
