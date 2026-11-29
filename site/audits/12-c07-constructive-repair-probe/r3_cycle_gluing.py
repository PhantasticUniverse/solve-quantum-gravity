"""Exact complete-cycle models of the doubled contraction in (5.31) and (5.38)."""

from sympy import Matrix, Rational, diag, eye, sqrt, zeros


Q = Rational(3, 5)
PAIR_VECTOR = Matrix([Rational(3, 5), Rational(4, 5)])


def cycle_labels(cycles):
    """Each selected cycle contains both orthonormal labels (j, 0), (j, 1)."""
    return tuple((j, b) for j in sorted(set(cycles)) for b in (0, 1))


def cut_vector(labels):
    """Restriction of one fixed unit vector in the infinite space, without renormalizing."""
    return Matrix(len(labels), 1, [
        Rational(4, 5) * Q**j * PAIR_VECTOR[b] for j, b in labels
    ])


def preparation_mass(cycles):
    return (1 - Q**2) * sum(Q**(2*j) for j in set(cycles))


def nuclear_product_cut(cycles):
    """Full double contraction for C=I, A=|u><u| and B=2A-I, both real."""
    labels = cycle_labels(cycles)
    v = cut_vector(labels)
    a = v * v.T
    b = 2 * a - eye(len(labels))
    return sum(a[i, j] * b[i, j]
               for i in range(len(labels)) for j in range(len(labels)))


def density_defect_on_span(t):
    """A - P A P on the normalized P u and (I-P)u directions, zeros elsewhere."""
    off_diagonal = sqrt(t * (1 - t))
    return Matrix([[0, off_diagonal], [off_diagonal, 1 - t]])


def boosted_pair(margin):
    """O and U on one doubled pair in order 00,01,10,11, for scalar shift δ=1."""
    if not 0 <= margin <= Rational(1, 2):
        raise ValueError("margin must lie between 0 and 1/2")
    o = zeros(4)
    o[0, 3] = o[3, 0] = -(Rational(1, 2) - margin) / 2
    o[1, 2] = o[2, 1] = -Rational(1, 2)
    return o, diag(1, -1, 1, -1)


def boosted_cycle_cut(cycles, margins):
    """Pair blocks couple the two sewn labels. Distinct-cycle blocks of O vanish."""
    omega = Matrix([1, 0, 0, 1])
    response_numerator = 0
    mass = 0
    for j in sorted(set(cycles)):
        o, u = boosted_pair(margins(j))
        response_numerator += (omega.T * (u.T * o * u - o) * omega)[0]
        mass += omega.dot(omega)
    return mass, response_numerator - Rational(1, 2) * mass
