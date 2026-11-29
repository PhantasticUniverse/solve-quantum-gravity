"""A nonlinear focusing surrogate on L²(R), in dimensionless units.

The hard clock cut is the spectral projection of H=-d²/dx²+2k² tanh²(kx)
at a fixed cost E, with k>0. Its bound state and accepted scattering band
span the physical model space. At fixed area the weight in (5.30c) is
constant on this space. A two-area example assigns one value to the bound
state and inner half of the accepted momentum band, another to the rest.
All finite cutoffs below are subspaces of a single accepted space.

The saturating potential and area assignments are model assumptions.
"""

import sympy as sp


def focusing_cost(field, x, k):
    return -field.diff(x, 2) + 2*k**2*sp.tanh(k*x)**2*field


def wave_operator(field, x, k, *, adjoint=False):
    """D=d/dx+k tanh(kx), or its Hilbert-space adjoint on the line."""
    derivative = -field.diff(x) if adjoint else field.diff(x)
    return derivative + k*sp.tanh(k*x)*field


def fixed_area_weights():
    """Two values of exp(-s)*f_b(s) from (5.25), (5.30c) at one regulator."""
    first, second = sp.log(2), 2*sp.log(2)
    center = (first+second)/2
    width = (second-first)/2
    return tuple(sp.exp(-area-(area-center)**2/(2*width**2)) for area in (first, second))


def half_band_coefficient(offset):
    """Inner product on |p|≤p*/2 of two full-band Fourier basis vectors."""
    if offset == 0:
        return sp.Rational(1, 2)
    return sp.sin(sp.pi*offset/2)/(sp.pi*offset)


def cut_matrix(modes, inner, outer):
    """One bound state plus M Fourier modes on the entire accepted band.

    Consecutive labels centered about zero grow as 0,1,-1,2,-2,... .
    The matrix entries depend only on the difference of the labels.
    """
    labels = [0]
    for label in range(1, modes):
        frequency = (label + 1) // 2
        labels.append(frequency if label % 2 else -frequency)
    block = sp.Matrix(modes, modes, lambda i, j: half_band_coefficient(labels[j]-labels[i]))
    return sp.diag(inner, outer*sp.eye(modes) + (inner-outer)*block)


def replica_traces(modes, inner, outer):
    """Tr W_V and Tr(W_V²) from Toeplitz multiplicities, without diagonalization."""
    mean = (inner+outer)/2
    trace = inner + modes*mean
    second = inner**2 + modes*mean**2 + 2*(inner-outer)**2*sum(
        (modes-d)*half_band_coefficient(d)**2 for d in range(1, modes, 2)
    )
    return trace, second


def leakage_bound(modes, inner, outer):
    """Upper bound on Tr(P_V W² P_V) - Tr[(P_V W P_V)²] for M>=1."""
    return 2*(inner-outer)**2*(3+sp.log(modes))/sp.pi**2
