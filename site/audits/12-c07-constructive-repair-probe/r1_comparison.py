"""Exact two-channel heat comparison on the countable sum of two-state shells."""

import sympy as sp


# The clock and the comparison Hamiltonian have different eigenvectors.
ROTATION = sp.Matrix([[24, -7], [7, 24]]) / 25
CHANNEL_HEAT = sp.diag(1, sp.S.Half)
HEAT_SCALE = sp.Rational(4, 5)


def comparison_shell(j):
    """exp(-log(2) H_0) with H_0 = diag(j, j+1) on shell j >= 0."""
    return sp.S.Half**j * CHANNEL_HEAT


def clock_shell(j):
    """Rotated clock with adjacent integer levels on shell j."""
    return ROTATION * sp.diag(j, j + 1) * ROTATION.T


def unfiltered_weight_shell(j):
    """Positive heat weight for the rotated clock, independent of the cutoff."""
    return HEAT_SCALE * ROTATION * comparison_shell(j) * ROTATION.T


def clock_window_shell(j, m):
    """Spectral projection onto clock readings <= m (j, m nonnegative integers)."""
    if j < m:
        return sp.eye(2)
    if j > m:
        return sp.zeros(2)
    # Linear interpolation takes values 1 at level j and 0 at level j+1.
    return (j + 1) * sp.eye(2) - clock_shell(j)
