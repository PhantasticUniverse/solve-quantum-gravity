"""Corner coordinates (A.48a)–(A.48b), v2 p. 69, and the chart cutoff of App. C.3, v2 p. 78."""

import numpy as np
import sympy as sp

xi, eta = sp.symbols("xi eta", real=True)
b = sp.Symbol("b", positive=True)


def eta_of_xi(x=xi, bk=b):
    """(A.48b): η_k = ξ_k / [1 + (ξ_k/b_k)²]^{1/2}."""
    return x / sp.sqrt(1 + (x / bk) ** 2)


def xi_of_eta(y=eta, bk=b):
    """Inverse on |η| < b."""
    return y / sp.sqrt(1 - (y / bk) ** 2)


def tanh_eta_of_xi(x=xi, bk=b):
    """A comparison compactification with exponential (not polynomial) inverse growth."""
    return bk * sp.tanh(x / bk)


def derivative_in_eta(expr_in_xi, order, eta_map=eta_of_xi):
    """d^n/dη^n of a function of ξ, written back as a function of ξ via d/dη = (dξ/dη) d/dξ."""
    dxi_deta = 1 / sp.diff(eta_map(), xi)
    out = expr_in_xi
    for _ in range(order):
        out = dxi_deta * sp.diff(out, xi)
    return out


def area_density(h_values, weights, total_area):
    """(A.48a) on a quadrature of S: dA = A e^h ε0 / ∫ e^h ε0, with ∫ h ε0 = 0 imposed by the caller."""
    e = np.exp(h_values)
    return total_area * e / np.sum(weights * e)


def log_density_modes(density, weights):
    """Inverse of (A.48a): h = log(density) minus its ε0-average."""
    lg = np.log(density)
    return lg - np.sum(weights * lg) / np.sum(weights)
