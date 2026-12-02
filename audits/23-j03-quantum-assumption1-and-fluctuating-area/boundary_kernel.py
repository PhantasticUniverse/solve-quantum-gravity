"""Fixed-area boundary bracket on a single generator, in a transported frame."""

import numpy as np


def field_profiles(radius, phase):
    """The two columns projecting the transported frame onto polarization 1."""
    return np.stack((np.cos(phase) / radius, np.sin(phase) / radius), axis=-1)


def shear_profiles(radius, phase, rotation_rate):
    """sqrt(w) times the radial derivative of each field profile, theta' = m."""
    c, s = np.cos(phase), np.sin(phase)
    scale = radius**(-1.5)
    twist = rotation_rate / np.sqrt(radius)
    return np.stack((-scale * c - twist * s, -scale * s + twist * c), axis=-1)


def cut_kernel(columns, cut_strength):
    """Evaluate the signed scalar cut kernel c U J U^T (field or shear)."""
    u, v = columns.T
    return cut_strength * (np.outer(u, v) - np.outer(v, u))


def cell_pair_extremum(columns, weights, cut_strength):
    """Weighted sample space, at least two nodes. Exact in its discrete norm."""
    scaled = np.sqrt(weights)[:, None] * columns
    # The area of the two columns is stable even on narrow, nearly flat cells.
    _, triangular = np.linalg.qr(scaled, mode="reduced")
    return abs(cut_strength * triangular[0, 0] * triangular[1, 1])
