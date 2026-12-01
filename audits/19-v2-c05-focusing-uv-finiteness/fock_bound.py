"""Finite-mode phase-volume estimates for the argument preceding (C.26)."""

import math

import numpy as np


def phase_volume(n, angular_cutoff, epsilon, s, decay):
    """Two polarizations, round density, exponent -decay times the (C.25) form."""
    d = (1 - epsilon) / 2
    factor = d * s / (math.pi**2 * decay * epsilon**2 * (angular_cutoff + 1)**2)
    return (factor**n / math.factorial(n))**2


def corner_peak(amplitude):
    """sup rho_S^2 divided by A/(4 pi), h = amplitude cos(theta) in (A.48a)."""
    x = abs(amplitude)
    if x == 0:
        return 1.0
    return 2 * x / (-math.expm1(-2 * x))


def model_envelope(n, epsilon, s, decay, sigma):
    """Explicit C1 for a one-Gaussian angular density and the phase volume above."""
    d = (1 - epsilon) / 2
    k = d * s / (math.pi**2 * decay * epsilon**2)
    c1 = 4 * max(1, 8 * sigma**2) * (math.e * k)**2
    return (c1 / n)**n


def gram_logs(profile, n, nodes, weights):
    """Quadrature on [0,1] for log dets in the normalized sine/cosine bases."""
    angles = np.pi * np.outer(nodes, np.arange(1, n + 1))
    sines = np.sqrt(2) * np.sin(angles)
    cosines = np.sqrt(2) * np.cos(angles)
    q = profile(nodes)
    def log_gram(basis, exponent):
        gram = basis.T @ ((weights * np.exp(exponent))[:, None] * basis)
        return np.linalg.slogdet(gram)
    signs, logs = zip(log_gram(sines, 2 * q), log_gram(cosines, -2 * q))
    if min(signs) <= 0:
        raise ValueError("Gram matrices must be positive definite")
    lower = 2 * np.dot(weights * q, np.sum(sines**2 - cosines**2, axis=1))
    return logs[0], logs[1], lower


def chirp_branch_norm_squared(radius, momentum_width, hbar):
    """Squared norm of one positive kernel branch on a normalized Gaussian.

    Midpoint window exp(-q²/(2R²)), momentum window exp(-p²/(2 sigma²)),
    and the real Weyl phase cos(2qp/hbar); the other branch adds positively.
    """
    import sympy as sp

    a = 1 / (8 * radius**2)
    d = sp.S.Half + 2 * (momentum_width / hbar)**2
    return momentum_width**2 / (8 * hbar**2 * sp.sqrt(2*a*d*(a+d)))
