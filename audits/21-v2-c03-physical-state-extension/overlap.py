"""Finite-resolution overlap prescriptions (4.22), (4.27)–(4.30), and (F.8c,d)."""

import sympy as sp


def relative_evolution(reference, sourced):
    """Both evolutions run forward to the same final cap."""
    return reference.H * sourced


def history_gram(incoming, preparations):
    columns = sp.Matrix.hstack(*(u * incoming for u in preparations))
    return columns.H * columns


def central_boost_variance(eta, spread):
    """Central-unitary variance implied by the full-line modulus in (F.3)."""
    return 1 - sp.exp(-eta**2 / (4 * spread**2))


def block_expectation(weights, incoming, blocks):
    """Expectation restricted to area-preserving block operators."""
    return sum(w * (incoming.H * a * incoming)[0] for w, a in zip(weights, blocks, strict=True))


def hidden_qubit_density(x, y, z):
    """Invert all three Pauli moments; the sign of y fixes the imaginary coherence."""
    return sp.Matrix([[1+z, x-sp.I*y], [x+sp.I*y, 1-z]]) / 2
