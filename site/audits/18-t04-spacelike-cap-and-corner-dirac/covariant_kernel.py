"""Shared covariant kernel: Christoffels, the torsion-free potential (A.6) and the Noether charge (3.50c).

All densities carry a factor 16*pi*G_N, as in Audit 05. Coordinates are a 4-tuple of SymPy symbols and
metrics are explicit 4x4 SymPy matrices. Nothing here imposes field equations.
"""

from itertools import product

import sympy as sp


def christoffel(metric, inverse, coords, simplify=True):
    """Gamma^a_{ij} of the Levi-Civita connection, keyed by (a, i, j)."""
    n = len(coords)
    tidy = sp.simplify if simplify else (lambda expression: expression)
    return {
        (a, i, j): tidy(sum(
            inverse[a, k] * (metric[k, j].diff(coords[i]) + metric[k, i].diff(coords[j])
                             - metric[i, j].diff(coords[k])) for k in range(n)
        ) / 2)
        for a, i, j in product(range(n), repeat=3)
    }


def lie_metric(metric, vector, coords):
    """(Lie_chi g)_{ij} for a coordinate vector field chi."""
    n = len(coords)
    return sp.Matrix(n, n, lambda i, j: sum(
        vector[k] * metric[i, j].diff(coords[k]) + metric[k, j] * sp.diff(vector[k], coords[i])
        + metric[i, k] * sp.diff(vector[k], coords[j]) for k in range(n)
    ))


def potential_vector(inverse, gamma, h, coords):
    """V^d = nabla_e h^{de} - nabla^d h, so 16 pi G theta_{abc} = eps_{dabc} V^d by (A.6)."""
    n = len(coords)
    h_up = inverse * h * inverse
    trace = (inverse * h).trace()
    return [
        sum(h_up[d, e].diff(coords[e]) + sum(gamma[d, e, f] * h_up[f, e] + gamma[e, e, f] * h_up[d, f]
                                            for f in range(n)) for e in range(n))
        - sum(inverse[d, e] * trace.diff(coords[e]) for e in range(n))
        for d in range(n)
    ]


def covariant_h(gamma, h, coords, a, d, c):
    """nabla_a h_{dc}."""
    n = len(coords)
    return sp.diff(h[d, c], coords[a]) - sum(gamma[e, a, d] * h[e, c] + gamma[e, a, c] * h[d, e]
                                             for e in range(n))


def connection_variation(inverse, gamma, h, coords):
    """delta Gamma^b_{ac} = (1/2) g^{bd} (nabla_a h_{dc} + nabla_c h_{da} - nabla_d h_{ac})."""
    n = len(coords)
    return {
        (b, a, c): sum(inverse[b, d] * (covariant_h(gamma, h, coords, a, d, c)
                                        + covariant_h(gamma, h, coords, c, d, a)
                                        - covariant_h(gamma, h, coords, d, a, c)) for d in range(n)) / 2
        for b, a, c in product(range(n), repeat=3)
    }


def noether_charge(metric, inverse, vector, coords, volume):
    """16 pi G (Q_chi)_{ab} = -eps_{abcd} nabla^c chi^d, Eq. (3.50c), as an antisymmetric matrix.

    volume is eps_{0123} for the coordinate order, i.e. +sqrt(-g) for a positively oriented chart.
    nabla^[c chi^d] = g^{ce} g^{df} partial_[e chi_f] since the connection is torsion free.
    """
    n = len(coords)
    lowered = metric * sp.Matrix(vector)
    curl = sp.Matrix(n, n, lambda e, f: lowered[f].diff(coords[e]) - lowered[e].diff(coords[f]))
    raised = inverse * curl * inverse / 2          # nabla^[c chi^d] = g^{ce} g^{df} d_[e chi_f]
    return sp.Matrix(n, n, lambda a, b: -sum(
        volume * sp.LeviCivita(a, b, c, d) * raised[c, d] for c in range(n) for d in range(n)
    ))


def potential_form(volume, potential):
    """16 pi G theta_{abc} = eps_{dabc} V^d as a dictionary over increasing triples (a, b, c)."""
    n = len(potential)
    out = {}
    for a, b, c in ((i, j, k) for i in range(n) for j in range(i + 1, n) for k in range(j + 1, n)):
        out[a, b, c] = sum(volume * sp.LeviCivita(d, a, b, c) * potential[d] for d in range(n))
    return out
