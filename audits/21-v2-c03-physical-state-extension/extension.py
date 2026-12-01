"""Exact finite-source and state-extension examples for v2 (4.22)–(4.28)."""

import sympy as sp


def area_frequency_block(operator, areas, newton, hbar, frequency):
    """Four boost samples resolve integer changes −1, 0, +1 (no frequency alias)."""
    units = [a / (8 * sp.pi * newton * hbar) for a in areas]
    result = sp.zeros(operator.rows)
    for j in range(4):
        boost = sp.diag(*(sp.I**(j * a) for a in units))
        result += sp.I**(-j * frequency) * boost * operator * boost.H
    return (result / 4).applyfunc(sp.simplify)


def corner_source(phase):
    """Unitary on radiation ⊗ area; phase is a complex number of modulus one."""
    c, s = sp.Rational(3, 5), sp.Rational(4, 5)
    rotation = sp.Matrix([[c, -s * sp.conjugate(phase)], [s * phase, c]])
    # A nontrivial rotation of radiation occurs in every central sector.
    radiation = sp.Matrix([[c, -s], [s, c]])
    return sp.kronecker_product(radiation, rotation)


def sector_overlap(left, right, state, final_projection):
    """A complex cross-source overlap resolved at a final spectral projection."""
    return sp.expand((state.H * left.H * final_projection * right * state)[0])


def intertwiner_basis(source, target):
    """Nullspace of T A_i = B_i T with column stacking for the generators."""
    a, b = source[0].rows, target[0].rows
    equations = [
        sp.kronecker_product(op.T, sp.eye(b)) - sp.kronecker_product(sp.eye(a), image)
        for op, image in zip(source, target, strict=True)
    ]
    return [v.reshape(a, b).T for v in sp.Matrix.vstack(*equations).nullspace()]


def centered_qubit_distance(weight, coherence):
    """Trace distance to |0><0| for a normalized PSD state with rho_11=weight."""
    return sp.sqrt(weight**2 + sp.Abs(coherence)**2)


def truncated_central_errors(n, ray_ratio, limits, common, share):
    """Exact vector-squared and operator errors in two tails of c ⊕ c.

    After site n-1 each sector is replaced by the same scalar. The unit test
    vector has shares share and 1-share on the two copies, with first-site
    amplitude sqrt(1-r²) and geometric ratio r on each.
    """
    left, right = (sp.Abs(value - common)**2 for value in limits)
    vector_squared = ray_ratio**(2 * n) * (share*left + (1-share)*right)
    return vector_squared, sp.sqrt(sp.Max(left, right))
