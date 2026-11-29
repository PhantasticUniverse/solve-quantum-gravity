from itertools import combinations

from sympy import Matrix, Rational, diag, eye, simplify, sqrt, symbols

from r3_cycle_gluing import (
    Q, boosted_cycle_cut, boosted_pair, cut_vector, cycle_labels,
    density_defect_on_span, nuclear_product_cut, preparation_mass,
)


def subsets(labels):
    return (subset for k in range(len(labels) + 1) for subset in combinations(labels, k))


def test_nuclear_product_contraction_has_uniform_tail_on_arbitrary_cycle_unions():
    # Every superset of the first k cycles has missing mass at most Q**(2*k).
    # Adding isolated, distant cycles must retain their cross terms in the double sum.
    for k in (0, 1, 3, 6):
        for added in subsets((k + 1, k + 3, k + 8)):
            cycles = (*range(k), *added)
            t = preparation_mass(cycles)
            z = nuclear_product_cut(cycles)
            assert z == 2*t**2 - t
            assert 0 <= 1 - t <= Q**(2*k)
            assert 0 <= 1 - z <= 3*Q**(2*k)
    # Cuts of arbitrarily large rank may omit cycle zero. Rank alone is no modulus.
    for end in (3, 7, 15):
        assert nuclear_product_cut(range(1, end)) < 0
        assert nuclear_product_cut(range(end)) > 0
    z0, z4 = (nuclear_product_cut((j,)) for j in (0, 4))
    assert (nuclear_product_cut((0, 4)) - z0 - z4
            == 4 * preparation_mass((0,)) * preparation_mass((4,)) > 0)


def test_nuclear_density_trace_norm_controls_actual_doubled_cut_error():
    t = symbols('t', real=True)
    defect = density_defect_on_span(t)
    assert simplify(defect.det() + t*(1-t)) == 0
    # Eigenvalues have opposite signs for 0<t<1. Their absolute sum is the gap.
    norm_squared = (defect.trace()**2 - 4*defect.det()).expand()
    assert simplify(norm_squared - (1-t)*(1+3*t)) == 0
    for cut in ((0,), (2, 5, 8), (0, 1, 2, 10)):
        mass = preparation_mass(cut)
        z = nuclear_product_cut(cut)
        residual = density_defect_on_span(mass)
        # In this adapted basis B=2A-I is a reflection: ||B||=1 exactly.
        v = Matrix([sqrt(mass), sqrt(1-mass)])
        a = v * v.T
        p = diag(1, 0)
        b = 2*a - eye(2)
        assert a - p*a*p == residual
        assert b*b == eye(2)
        assert (b*residual).trace() == 1-z
        assert (1-z)**2 <= norm_squared.subs(t, mass) <= 4*(1-mass)


def test_fixed_external_gluing_and_uniform_negative_cycle_margin_coexist():
    # On each pair of labels U changes one sign and V exchanges the labels.
    # Fixed normalized external vectors y=u, x=VUu give open matrix element 1.
    swap = Matrix([[0, 1], [1, 0]])
    phase = diag(1, -1)
    assert (swap.T*swap, phase.T*phase) == (eye(2), eye(2))
    margin = Rational(1, 4)
    o, u = boosted_pair(margin)
    delta_o = u.T*o*u - o
    # A separate normalized reference has actual response δ=1.
    ref = Matrix([0, 1, 1, 0])
    assert (ref.T * delta_o * ref)[0] / ref.dot(ref) == 1
    assert delta_o[0, 3] == Rational(1, 2) - margin
    for k in (1, 2, 5, 11):
        for delayed in ((), (k+2, k+4)):
            cut = (*range(k), *delayed)
            open_sum = 0
            for j in cut:
                y = cut_vector(cycle_labels((j,)))
                x = swap * phase * y
                open_sum += (x.T * swap * phase * y)[0]
            assert 0 <= 1 - open_sum <= Q**(2*k)
            mass, z = boosted_cycle_cut(cut, lambda j: margin)
            assert mass == 2*len(cut)
            assert z == -margin*mass <= -2*k*margin
            # Effective finite rank barrier if the same signed cuts obey Z >= -B.
            bound = Rational(9, 4)
            assert (z >= -bound) == (mass <= bound/margin)


def test_summable_margins_keep_signed_gluing_finite_at_unbounded_rank():
    # Same W=I, boost, separate reference and pair geometry. Only O's coefficients vary.
    def margin(j):
        return Rational(1, 2**(j+2))

    for k in (1, 2, 5, 12):
        for late in ((), (k+1, k+3)):
            cut = (*range(k), *late)
            mass, z = boosted_cycle_cut(cut, margin)
            assert mass == 2*len(cut)
            assert z == -2*sum(margin(j) for j in cut)
            assert 0 <= z+1 <= Rational(1, 2**k)
            assert 0 < -z/mass <= Rational(1, 2*k)
