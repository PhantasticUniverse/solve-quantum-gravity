"""Finite area-line amplitudes; the reflected null tangent supplies the minus sign (F.9)."""

import numpy as np


def corner_weights(areas, center, width):
    """w_i of the unnormalized cut. Use width=None for the boost weight alone."""
    s = np.asarray(areas, dtype=float)
    exponent = -s / 2
    if width is not None:
        exponent = exponent - (s - center)**2 / (4 * width**2)
    return np.exp(exponent)


def reflected_transitions(areas, weights, shear):
    """Row j, column i labels a transition i to j; shear is Hermitian."""
    s = np.asarray(areas)
    nu = (s[:, None] - s[None, :]) / (2 * np.pi)
    right = shear * weights[None, :]
    left = -shear * weights[:, None]
    return nu, left, right


def line_amplitudes(eta, nu, left, right):
    """Complex reflected pairing and the right/right characteristic before normalization."""
    phase = np.exp(1j * eta * nu)
    return np.vdot(left, phase * right), np.vdot(right, phase * right)
