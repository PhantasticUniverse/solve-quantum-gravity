"""A direct integral of sheared Schrödinger oscillators at one angular patch."""

import numpy as np
import sympy as sp


def shifted_angle(wave, k, hbar, potential):
    """Corner derivative in the chart obtained by multiplying by exp(i k F / 2ℏ)."""
    return sp.I * hbar * sp.diff(wave, k) + potential * wave / 2


def shear_actions(wave, k, q, hbar, potential, strength):
    """One pair with strength independent of k, on the interior tensor test domain."""
    scale = sp.sqrt(strength / k)
    momentum = -sp.I * hbar * sp.diff(wave, q) - k * sp.diff(potential, q) * wave / 2
    return scale * q * wave, scale * momentum


def reference_sum(n_tests, hbar, solid_angle):
    """Sum at unit density for n_tests/2 equal pairs of packet strength n_tests."""
    return hbar * n_tests**2 / (4 * solid_angle)


def vacuum_band_acceptance(n_tests, hbar, solid_angle, k_low, k_high, threshold):
    """Spectral mass below a positive threshold for uniform K on [k_low, k_high]."""
    cutoff = reference_sum(n_tests, hbar, solid_angle) / (4 * threshold)
    accepted_length = max(0, k_high - max(k_low, cutoff))
    return accepted_length / (k_high - k_low)


def discrete_fibre(k, hbar, strength, coupling, dim):
    """Finite ladder conjugation, including its top-vector defect, for F=c q²."""
    lower = np.diag(np.sqrt(np.arange(1, dim)), k=1)
    q = np.sqrt(hbar / 2) * (lower + lower.T)
    p = 1j * np.sqrt(hbar / 2) * (lower.T - lower)
    values, vectors = np.linalg.eigh(q)
    phases = np.exp(1j * k * coupling * values**2 / (2 * hbar))
    unitary = (vectors * phases) @ vectors.T
    scale = np.sqrt(strength / k)
    return scale * q, scale * (unitary @ p @ unitary.conj().T), unitary
