"""Fixed-background phase-space densities after eliminating one spatial momentum (F.21)."""

import numpy as np
import sympy as sp


def sector_density(independent, total, cutoff, qed=False):
    """Massless integrand in dimensionless integration coordinates, physical total P."""
    free = np.asarray(independent, dtype=float) * cutoff
    momenta = np.vstack((free, np.asarray(total) - free.sum(axis=0)))
    energies = np.linalg.norm(momenta, axis=1)
    if np.any(energies > cutoff):
        return 0.0
    if np.any(energies == 0):
        raise ValueError("The pointwise massless integrand is singular at zero momentum")
    jacobian = cutoff**free.size
    if not qed:
        return jacobian / np.prod(2 * energies)
    k, p, partner = momenta / energies[:, None]
    spin = 2 * (1 - (k @ p) * (k @ partner))
    return jacobian * spin / (2 * energies[0])


def radial_transform(b, z):
    """Fourier transform of (b^2-r^2)/(2b) on the ball, z=b|P|/hbar."""
    return 4 * sp.pi * b**4 * ((3 - z**2) * sp.sin(z) - 3 * z * sp.cos(z)) / z**5
