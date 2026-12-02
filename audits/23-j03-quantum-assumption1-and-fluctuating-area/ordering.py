"""Finite-mode target Laplacian and independently Weyl-ordered cell models."""

import sympy as sp


def horospherical_weyl(state, x, y, hbar):
    """Flat-measure Weyl action for p_x² + exp(-2x) p_y²."""
    return -hbar**2 * (sp.diff(state, x, 2) + sp.exp(-2*x)*sp.diff(state, y, 2))


def horospherical_lb(state, x, y, hbar):
    """Divergence-form action, transported from hyperbolic to flat measure."""
    density = sp.exp(x)
    scalar = state / sp.sqrt(density)
    flux_x = density * sp.diff(scalar, x)
    flux_y = density * sp.exp(-2*x) * sp.diff(scalar, y)
    return -hbar**2 * (sp.diff(flux_x, x) + sp.diff(flux_y, y)) / sp.sqrt(density)


def weyl_polynomial(symbol, state, q, p, hbar):
    """Midpoint-kernel differential action for symbols polynomial in momentum."""
    result = 0
    for (degree,), coefficient in sp.Poly(symbol, p).terms():
        for j in range(degree + 1):
            term = sp.diff(coefficient, q, j) * sp.diff(state, q, degree - j)
            result += (-sp.I*hbar)**degree * sp.binomial(degree, j) * term / 2**j
    return result


def cubic_cell(scale, weight, g_third, hbar):
    """Return [X,Y]/i and inf (X²+Y²)/4 for a constant third derivative."""
    effective_scale = scale + weight * g_third * hbar**2 / 4
    commutator = hbar * effective_scale
    return commutator, abs(commutator) / 4
