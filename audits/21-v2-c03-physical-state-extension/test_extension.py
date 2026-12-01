"""Exact probes for spectrally resolved overlaps, purity and extension equivalence."""

import sympy as sp

from extension import (
    area_frequency_block, centered_qubit_distance, corner_source, intertwiner_basis,
    sector_overlap, truncated_central_errors,
)


def test_signed_boost_filter_and_coherent_partition_of_area():
    g, h = sp.symbols("G h", positive=True)
    labels = [5, 6, 5, 6]  # radiation index first, area index second
    areas = [8 * sp.pi * g * h * m for m in labels]
    c, s = sp.Rational(3, 5), sp.Rational(4, 5)
    first = sp.Matrix([[c, -s], [s, c]])
    second = sp.Matrix([[s, sp.I*c], [sp.I*c, s]])
    rad = sp.Matrix([[1, sp.I], [sp.I, 1]]) / sp.sqrt(2)
    op = sp.diag(first, second) * sp.kronecker_product(rad, sp.eye(2))
    assert op.H * op == sp.eye(4)
    components = []
    for k in (-1, 0, 1):
        block = area_frequency_block(op, areas, g, h, k)
        direct = sp.Matrix(4, 4, lambda j, i: op[j, i] if labels[j]-labels[i] == k else 0)
        assert block == direct and block != sp.zeros(4)
        # Definite-frequency relation as an intertwining equation on every column.
        area = sp.diag(*areas)
        assert area * block - block * area == 8*sp.pi*g*h*k*block
        components.append(block)
    assert sum(components, sp.zeros(4)) == op
    inc = sp.eye(4)[:, [0, 2]]
    compressions = [(block*inc).H*(block*inc) for block in components]
    assert compressions[0] == sp.zeros(2)
    assert compressions[1] == sp.Matrix([[25, -7*sp.I], [7*sp.I, 25]])/50
    assert compressions[2] == sp.Matrix([[25, 7*sp.I], [-7*sp.I, 25]])/50
    assert sum(compressions, sp.zeros(2)) == sp.eye(2)


def test_area_changing_grams_resolve_one_central_weight_and_leave_two_sectors():
    # Three summands of M4, all with the same incoming pure fixed-area vector.
    # The cross amplitude sees the third label while the individual source norms coincide.
    c, s = sp.Rational(3, 5), sp.Rational(4, 5)
    chi = sp.Matrix([c, 0, sp.I*s, 0])
    lower = sp.diag(1, 0, 1, 0)
    upper = sp.eye(4) - lower
    left = corner_source(1)
    phases = [1, 1, sp.I]
    rows = []
    for p in (lower, upper):
        rows.append([sector_overlap(left, corner_source(u), chi, p) for u in phases])
    data = sp.Matrix(rows)
    assert data == sp.Matrix([[9, 9, 9], [16, 16, 16*sp.I]])/25
    assert data.nullspace() == [sp.Matrix([-1, 1, 0])]
    weights = sp.Matrix([sp.Rational(1, 7), sp.Rational(2, 7), sp.Rational(4, 7)])
    measured = data * weights
    assert sp.im(measured[1])/s**2 == weights[2]
    assert sp.re(measured[1])/s**2 == weights[0] + weights[1]
    # Direct forward evolution, separately including positive and negative boost phases.
    for boost in (sp.I, -sp.I):
        final = sp.diag(1, boost, 1, boost)
        direct = sum(w * ((left*chi).H * (final*corner_source(u)*chi))[0]
                     for u, w in zip(phases, weights))
        assert sp.expand(direct - measured[0] - boost*measured[1]) == 0
    for u in phases:
        right = corner_source(u)
        # Both directions are measured, including the sign on reabsorption.
        expected0 = sp.Matrix([9, 12*u, 12, 16*u])/25
        expected1 = sp.Matrix([-12*sp.conjugate(u), 9, -16*sp.conjugate(u), 12])/25
        assert right[:, 0] == expected0 and right[:, 1] == expected1
        assert right[0, 2] == -12*sp.Rational(1, 25)
        assert right.H*right == sp.eye(4)
        assert sector_overlap(right, right, chi, upper) == s**2
        assert sector_overlap(right, left, chi, upper) == s**2 * sp.conjugate(u)


def test_central_support_intertwiners_and_fixed_clock_compression():
    # Independent generators of the full M4 images, plus an observable z in the hidden center.
    rotation = corner_source(sp.I)
    distinct = sp.diag(1, 2, 4, 8)
    common = [distinct, rotation]
    assert intertwiner_basis(common, common) == [sp.eye(4)]
    # For equivalent actions with a genuinely complex change of basis, solve T A = B T.
    basis_change = sp.Matrix([[0, 1, 0, 0], [sp.I, 0, 0, 0],
                              [0, 0, 0, 1], [0, 0, 1, 0]])
    twisted = [basis_change * a * basis_change.H for a in common]
    solutions = intertwiner_basis(common, twisted)
    assert len(solutions) == 1
    candidate = solutions[0]
    assert candidate * basis_change.H == candidate[3, 2] * sp.eye(4)
    assert candidate.H*candidate == sp.eye(4)
    # At the same cyclic vector e0 these equivalent actions give distinct expectations.
    assert (distinct[0, 0], twisted[0][0, 0]) == (1, 2)
    assert all(candidate*a == b*candidate for a, b in zip(common, twisted))
    # A rectangular intertwiner can embed an irreducible copy into a reducible action.
    # Both inclusions are visible, yet neither is a unitary between the two spaces.
    source = [sp.diag(1, 2), sp.Matrix([[0, -sp.I], [sp.I, 0]])]
    twice = [sp.diag(op, op) for op in source]
    rectangular = intertwiner_basis(source, twice)
    assert len(rectangular) == 2
    for inclusion, missing in zip(rectangular, reversed(rectangular)):
        assert inclusion.shape == (4, 2) and inclusion.H*inclusion == sp.eye(2)
        assert inclusion.H*missing == sp.zeros(2)
        assert all(inclusion*a == b*inclusion for a, b in zip(source, twice))
    assert sum((u*u.H for u in rectangular), sp.zeros(4)) == sp.eye(4)
    # The two compatible pure summand states map z to 1 and 0 respectively.
    assert intertwiner_basis(common+[sp.eye(4)], common+[sp.zeros(4)]) == []
    clock = sp.eye(4)[:, [0, 2]]
    compressed = [clock.H * a * clock for a in common]
    assert intertwiner_basis(compressed+[sp.eye(2)], compressed+[sp.zeros(2)]) == []


def test_saturation_identifies_a_pure_qubit_on_a_proper_measured_span():
    # The pair {1, |0><0|} has complex span dimension 2 in M2. PSD forces
    # |coherence|² <= d(1-d), hence D(rho, |0><0|) <= sqrt(d), sharp for a pure tilt.
    d = sp.symbols("d", nonnegative=True)
    u, v = sp.symbols("u v", real=True)
    coherence = u + sp.I * v
    state = sp.Matrix([[1-d, coherence], [sp.conjugate(coherence), d]])
    target = sp.diag(1, 0)
    dist = centered_qubit_distance(d, coherence)
    assert ((state-target)**2 - dist**2*sp.eye(2)).applyfunc(sp.simplify) == sp.zeros(2)
    assert sp.simplify(d-dist**2 - state.det()) == 0
    for t in (sp.Rational(1, 5), sp.Rational(4, 5)):
        pure = sp.sqrt(t*(1-t)) * sp.I
        assert centered_qubit_distance(t, pure) == sp.sqrt(t)
        assert centered_qubit_distance(t, 0) == t < sp.sqrt(t)
    assert centered_qubit_distance(0, 0) == 0


def test_strong_cutoff_approximation_and_separated_endpoint_characters():
    # c ⊕ c acting diagonally on two copies of l². B has equal end limits.
    # Every truncation z_n=(1_{j<n},0) belongs to B; the endpoint states agree there.
    n, j = sp.symbols("n j", integer=True, nonnegative=True)
    for r in (sp.Rational(1, 2), sp.Rational(2, 3)):
        tail = sp.summation((1-r*r) * r**(2*j), (j, n, sp.oo))
        vector_error, operator_error = truncated_central_errors(n, r, (1, 0), 0, 1)
        assert sp.simplify(vector_error - tail) == 0
        assert sp.limit(vector_error, n, sp.oo) == 0
        for cutoff in (1, 3, 7):
            z = sp.diag(*([1]*(cutoff+1) + [0]*(cutoff+1)))
            trunc = sp.diag(*([1]*cutoff + [0]*(cutoff+2)))
            next_vector = sp.eye(2*(cutoff+1))[:, cutoff]
            assert ((z-trunc)*next_vector).norm() == operator_error == 1
            assert (z-trunc)**2 == z-trunc
    # Different complex sector limits and a nonzero common tail probe the full formula.
    share = sp.Rational(1, 4)
    limits, common = (2+sp.I, -2*sp.I), sp.I
    for cutoff in (0, 2):
        err, norm = truncated_central_errors(cutoff, sp.Rational(1, 2), limits, common, share)
        assert err == sp.Rational(31, 4**(cutoff+1)) and norm == 3
    # z has limiting values 1 and 0. For any common end limit a, the mean
    # squared distance to them is 1/4 + |a-1/2|²; the constant 1/2 attains it.
    x, y = sp.symbols("x y", real=True)
    limit = x + sp.I*y
    midpoint = sp.Rational(1, 2)
    assert sp.simplify((abs(1-limit)**2 + abs(limit)**2)/2 - abs(limit-midpoint)**2) == midpoint**2
    assert abs(1-midpoint) == abs(midpoint) == midpoint
