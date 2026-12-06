"""Sharp bounds for a positive contraction probed on a finite-rank subspace."""

from math import sqrt

import numpy as np


def _probabilities(*values):
    if not all(0 <= value <= 1 for value in values):
        raise ValueError("brightness, leakage and readings must belong to [0, 1]")


def minimum_reading(brightness, leakage):
    """Infimum of <x,Ax> at ||Qx||² >= 1-leakage and QAQ >= brightness Q."""
    _probabilities(brightness, leakage)
    if brightness <= leakage:
        return 0.0
    # Rationalizing preserves a small positive answer near the dark threshold.
    denominator = sqrt(brightness * (1 - leakage)) + sqrt((1 - brightness) * leakage)
    return ((brightness - leakage) / denominator) ** 2


def maximum_brightness(leakage, reading_cap):
    """Largest compressed brightness consistent with one accepted unit vector."""
    _probabilities(leakage, reading_cap)
    if reading_cap >= 1 - leakage:
        return 1.0
    return (sqrt(leakage * (1 - reading_cap)) + sqrt((1 - leakage) * reading_cap)) ** 2


def minimum_dark_defect(leakage, reading_cap):
    """Lower bound for ||Q(I-A)Q||, evaluated without subtracting a near-one square."""
    _probabilities(leakage, reading_cap)
    if reading_cap >= 1 - leakage:
        return 0.0
    bright = sqrt((1 - leakage) * (1 - reading_cap))
    dark = sqrt(leakage * reading_cap)
    return (((1 - leakage) - reading_cap) / (bright + dark)) ** 2


def compression_data(effect, basis):
    """Minimum compression eigenvalue and ||sqrt(I-A)Q|| for isometric basis columns."""
    compressed = basis.conj().T @ effect @ basis
    brightness = float(np.linalg.eigvalsh(compressed)[0])
    eigenvalues, eigenvectors = np.linalg.eigh(np.eye(len(effect)) - effect)
    # Discard roundoff below zero at an exact endpoint of the assumed effect.
    dark_coordinates = np.sqrt(np.maximum(eigenvalues, 0))[:, None] * (eigenvectors.conj().T @ basis)
    dark_amplitude = float(np.linalg.norm(dark_coordinates, ord=2))
    return brightness, dark_amplitude


def plane_extremizer(brightness, leakage, phase=0.0):
    """Rank-one effect and unit vector attaining the abstract sharp bound; Q projects on e0."""
    _probabilities(brightness, leakage)
    used = min(brightness, leakage)
    rotation = np.exp(1j * phase)
    bright_vector = np.array([sqrt(brightness), -rotation * sqrt(1 - brightness)])
    state = np.array([sqrt(1 - used), rotation * sqrt(used)])
    return np.outer(bright_vector, bright_vector.conj()), state
