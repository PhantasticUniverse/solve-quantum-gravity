"""Finite Gaussian and Fourier checks for v2 (4.19), (4.20) and (C.27)."""

import math

import numpy as np


def affine_kernel(r, epsilon):
    """Integral of min(r,x)/(1-x) on 0 <= x <= 1-epsilon; r >= 0."""
    t = np.minimum(r, 1 - epsilon)
    # Continuous value of (1-t) log(1-t) when 1-epsilon rounds to one.
    interior = np.where(t == 1, 0, t)
    primitive = -t - (1 - t) * np.log1p(-interior)
    # The two O(t) terms cancel for very short cones.
    short = -t**2 * (0.5 + t * (1 / 6 + t * (1 / 12 + t / 20)))
    return np.where(t < 1e-4, short, primitive) - t * math.log(epsilon)


def wick_leading(nmax, angular_cutoff, r, epsilon, s, cy, hbar):
    """Leading C.27 contraction, with B_L^2 given by the addition theorem."""
    half = (1 - epsilon) / 2
    angular_density = (angular_cutoff + 1) ** 2 / (4 * math.pi)
    ky = epsilon**2 * angular_density / (16 * half) * (
        (math.pi / half) ** 2 + (cy * hbar * s) ** 2
    )
    return ky / s * affine_kernel(r, epsilon) * (nmax * (nmax + 1) / 2)


def linear_axis_shears(x, omega, epsilon, cy):
    """dZ/dx on the axis, per unit cosine position/momentum amplitude."""
    v = 1 - x
    cosine = np.cos(omega * x)
    sine = np.sin(omega * x)
    pos = (-epsilon * omega * sine / 2 - cosine) / v
    pos += (epsilon * (1 + cosine) / 2 - sine / omega) / v**2
    mom = epsilon * cy / 2 * (cosine / v + sine / (omega * v**2))
    return pos, mom


def linear_wick(nmax, angular_cutoff, r, epsilon, s, cy, hbar, order=8):
    """Nonzero-mode part of the affine Wick contraction on the linear solution.

    Composite Gauss quadrature is split at the kernel kink. No asymptotic
    coefficient, angular averaging in r, or fit is used in the finite sum.
    """
    half = (1 - epsilon) / 2
    nodes, weights = np.polynomial.legendre.leggauss(order)
    edges = np.unique(np.append(np.linspace(0, 2 * half, 2 * nmax + 1), r))
    widths = np.diff(edges)[:, None]
    x = (edges[:-1, None] + widths * (nodes + 1) / 2).ravel()
    quadrature = (widths * weights / 2).ravel()
    kernel = quadrature * np.minimum(x, r) * (1 - x) / 4
    angular_density = (angular_cutoff + 1) ** 2 / (4 * math.pi)
    variance = np.zeros_like(x)
    for n in range(1, nmax + 1):
        pos, mom = linear_axis_shears(x, math.pi * n / half, epsilon, cy)
        variance += pos**2 / (2 * s * n) + mom**2 * (hbar**2 * s * n / 2)
    # Independent polarizations; normalized nonconstant cosine has norm sqrt(2/D).
    return 2 * angular_density * (2 / half) * np.dot(kernel, variance)


def periodic_packet_response(epsilon, harmonic, grid):
    """Principal |d/dr| form on a circle of length 2D for a C.4-type bump.

    Returns the two real pairings against F h' and -F h/v separately,
    and the leading coefficient multiplying lambda in the latter.
    """
    half = (1 - epsilon) / 2
    spacing = 2 * half / grid
    x = spacing * np.arange(grid)
    delta = half / 5
    center = 3 * delta / 8
    radius = delta / 8
    y = (x - center) / radius
    support = abs(y) < 1
    y = y[support]
    denominator = 1 - y**2
    # Standard smooth compact bump; psi' and psi'' are analytic inside.
    psi = np.exp(1 - 1 / denominator)
    log_first = -2 * y / (radius * denominator**2)
    log_second = -2 * (1 + 3 * y**2) / (radius**2 * denominator**3)
    first = psi * log_first
    second = psi * (log_first**2 + log_second)
    r = x[support]
    v = 1 - r
    frequency = harmonic * math.pi / half
    phase = frequency * r
    u_prime = first * (1 + np.cos(phase)) / frequency - psi * np.sin(phase)
    u_second = second * (1 + np.cos(phase)) / frequency
    u_second -= 2 * first * np.sin(phase) + frequency * psi * np.cos(phase)
    h = np.zeros_like(x)
    h[support] = v * u_prime
    modulus = 2 * math.pi * abs(np.fft.fftfreq(grid, spacing))
    abs_d_h = np.fft.ifft(modulus * np.fft.fft(h)).real[support]
    f = affine_kernel(r, epsilon)
    derivative = spacing * np.dot(abs_d_h, f * (v * u_second - u_prime))
    attenuation = -spacing * np.dot(abs_d_h, f * h[support] / v)
    leading = -spacing * np.sum(f * v * psi**2) / 2
    return derivative, attenuation, leading


def opposite_packet_coefficient(c_b, c_other, alpha):
    """Coefficient of N^2 in the normalized real overlap in (4.20)."""
    return -(c_b - alpha**2 * c_other) / (1 - alpha**2)
