"""Arc-local pairing filter for two positive radial current frequencies."""

from numbers import Rational

import numpy as np


def arc_blocks(half_angle, damping):
    """Occupation and pair blocks for a centered arc and a Dirichlet-mode filter."""
    modes = np.array([1., 2.])
    weights = np.sqrt(np.outer(modes, modes))
    phases = modes * half_angle / np.pi
    occupation = weights * np.sinc(phases[:, None] - phases)
    bare_pair = weights * np.sinc(phases[:, None] + phases)
    first_mode = np.sqrt(modes / 2) * (np.sinc(phases + 0.5) + np.sinc(phases - 0.5))
    complement = np.exp(-2 * damping)
    pair = complement * bare_pair + (1 - complement) * np.outer(first_mode, first_mode)
    return occupation, pair


def oscillator_spectrum(occupation, pair, geometric, hbar, offset):
    """Return the ground reading and two positive spacings of the closed clock."""
    kinetic = occupation - pair
    potential = occupation + pair
    factor = np.linalg.cholesky(kinetic)
    frequencies = np.sqrt(np.linalg.eigvalsh(factor.T @ potential @ factor))
    shift = (sum(frequencies) - np.trace(occupation)) / 2
    return geometric + hbar * (offset + shift), hbar * frequencies


def coherent_moments(amplitudes, occupation, pair, geometric, hbar, offset):
    """Expectation and variance for real symmetric blocks and complex amplitudes."""
    alpha = np.asarray(amplitudes)
    one_particle = occupation @ alpha + pair @ alpha.conj()
    kinetic = np.vdot(alpha, occupation @ alpha).real
    pairing = (alpha @ pair @ alpha).real
    mean = geometric + hbar * (kinetic + pairing + offset)
    variance = np.vdot(one_particle, one_particle).real + np.sum(pair**2) / 2
    return mean, hbar**2 * variance


def level_count(threshold, ground, spacings):
    """Exact rational counting oracle for the two-spacing lattice, including endpoints."""
    if not all(isinstance(x, Rational) for x in (threshold, ground, *spacings)):
        raise TypeError("threshold, ground and spacings require exact rational inputs")
    budget = threshold - ground
    low, high = spacings
    if budget < 0:
        return 0
    total = 0
    for n in range(1 + int(budget // low)):
        remaining = budget - n * low
        total += 1 + int(remaining // high)
    return total
