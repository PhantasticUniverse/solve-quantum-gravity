import sympy as sp

from overlap import (
    block_expectation, central_boost_variance, hidden_qubit_density, history_gram, relative_evolution,
)


def test_chronological_relative_operators_gram_and_gluing():
    """Early/late pulses, full complex Gram, rank-null quotient and a later effect."""
    i = sp.I
    early = sp.Matrix([[3, 4*i], [4*i, 3]]) / 5
    background = sp.diag(1, i)
    late = sp.Matrix([[0, -i], [i, 0]])
    chi = sp.Matrix([1, 2*i]) / sp.sqrt(5)
    histories = [background, background*early, late*background, late*background*early]
    ops = [relative_evolution(background, h) for h in histories]
    assert ops[0] == sp.eye(2) and ops[1] == early
    assert ops[2] == sp.Matrix([[0, 1], [1, 0]]) and ops[2] != late
    g = history_gram(chi, ops)
    outgoing = sp.Matrix.hstack(*(h*chi for h in histories))
    assert g == outgoing.H * outgoing
    assert g[0, 1] == sp.Rational(3, 5) and g[0, 3] == 4*i/5
    assert all(g[j,j] == 1 for j in range(4))
    for j in range(4):
        for k in range(j):
            assert 0 <= abs(g[k,j])**2 <= g[k,k]*g[j,j]
    assert g.rank() == 2 and all(outgoing*c == sp.zeros(2,1) for c in g.nullspace())
    coeff = sp.Matrix([1+i, 2, -i, 3])
    superposed = outgoing * coeff
    assert (coeff.H*g*coeff)[0].expand() == superposed.dot(superposed.conjugate()).expand() > 0
    evolved = [late*u for u in ops]
    assert history_gram(chi, evolved) == g
    e = sp.diag(0, 1)
    vector = evolved[1]*chi
    assert (chi.H*ops[1].H*late.H*e*late*ops[1]*chi)[0] == abs(vector[1])**2 == sp.Rational(1,5)


def test_central_boost_and_distinct_coherences_of_one_block_restriction():
    """A sharp central unitary and a finite-width boost have different variances."""
    eta, width, separation = sp.symbols("eta width separation", positive=True)
    a = sp.exp(-eta**2/(8*width**2)) * sp.exp(sp.I*eta*separation)
    assert sp.simplify(1 - a*a.conjugate() - central_boost_variance(eta, width)) == 0
    assert 0 < central_boost_variance(2, sp.S.One) < 1
    assert sp.limit(central_boost_variance(eta, width), width, sp.oo) == 0
    # Two positive area values with the same pure radiative state in both fibres.
    p = sp.Rational(1, 3)
    chi = sp.Matrix([2, sp.I]) / sp.sqrt(5)
    blocks = [sp.Matrix([[0, sp.I], [-sp.I, 1]]), sp.Matrix([[2, 1], [1, -3]])]
    visible = sp.diag(*blocks)
    cross = sp.Matrix([[0, -sp.I], [sp.I, 0]])
    hidden = sp.kronecker_product(cross, sp.eye(2))
    cross_vals = []
    for phase in (sp.I, -sp.I):
        psi = sp.kronecker_product(sp.Matrix([sp.sqrt(p), phase*sp.sqrt(1-p)]), chi)
        rho = psi*psi.H
        assert rho**2 == rho and rho.trace() == 1
        assert (rho*visible).trace() == block_expectation([p, 1-p], chi, blocks).expand()
        cross_vals.append((rho*hidden).trace())
    assert cross_vals == [2*sp.sqrt(2)/3, -2*sp.sqrt(2)/3]
    # A word need not be Hermitian. On the first area fibre |0><1| has
    # positive imaginary expectation; replacing the word by its adjoint changes its sign.
    word = [sp.Matrix([[0,1],[0,0]]), sp.zeros(2)]
    signed = (psi.H*sp.diag(*word)*psi)[0]
    assert signed == 2*sp.I/15 == block_expectation([p,1-p],chi,word)



def test_compatible_positive_overlap_data_can_force_a_mixed_extension():
    """A unitary Pauli source family tomographs a hidden qubit even with pure incoming marginal."""
    x = sp.Matrix([[0, 1], [1, 0]])
    y = sp.Matrix([[0, -sp.I], [sp.I, 0]])
    z = sp.diag(1, -1)
    pauli = [sp.eye(2), x, y, z]
    bell = sp.Matrix([1, 0, 0, 1]) / sp.sqrt(2)
    gram = history_gram(bell, [sp.kronecker_product(a, sp.eye(2)) for a in pauli])
    assert gram == sp.eye(4)
    moments = list(gram[0,1:4])
    rho = hidden_qubit_density(*moments)
    assert rho == sp.eye(2)/2 and rho.trace() == 1 and rho.det() == sp.Rational(1,4)
    # Positive full densities extending the pure incoming |0> must be supported in |0> x C².
    extension = sp.kronecker_product(sp.diag(1,0), rho)
    assert extension.rank() == 2 and extension.trace() == 1
    # Independent complex pure data pin the normalization and all three Pauli signs.
    psi = sp.Matrix([1, 1+sp.I])/sp.sqrt(3)
    moments = [(psi.H * observable * psi)[0].expand() for observable in (x,y,z)]
    assert hidden_qubit_density(*moments).applyfunc(sp.simplify) == (psi*psi.H).applyfunc(sp.simplify)


def test_fixed_local_overlaps_in_a_mixed_limit_of_pure_vector_states():
    """Coherent finite cats lose their off-diagonal elements on every proper initial subsystem."""
    x = sp.Matrix([[0, 1], [1, 0]])
    p = sp.Rational(2,5)
    for n in (2,3,4):
        state = sp.zeros(2**n,1)
        state[0], state[-1] = sp.sqrt(p), sp.I*sp.sqrt(1-p)
        for m in range(1,n):
            side = 2**m
            coefficient_matrix = state.reshape(side, 2**(n-m))
            local = coefficient_matrix*coefficient_matrix.H
            expected = sp.zeros(side)
            expected[0,0], expected[-1,-1] = p, 1-p
            assert local == expected and local.rank()==2
        global_flip = sp.kronecker_product(sp.Matrix([[0,-sp.I],[sp.I,0]]), *(x for _ in range(n-1)))
        assert (state.H*global_flip*state)[0] == 2*sp.sqrt(p*(1-p))


def test_gram_positive_word_assignment_must_descend_through_source_relations():
    """Positive semidefiniteness of a label kernel alone does not enforce XZ+ZX=0."""
    x, z = sp.Matrix([[0, 1], [1, 0]]), sp.diag(1,-1)
    chi = sp.Matrix([2,sp.I])/sp.sqrt(5)
    words = [sp.eye(2), x, z, x*z, z*x]
    relation = sp.Matrix([0,0,0,1,1])
    physical = history_gram(chi, words)
    assert x*z != z*x and x*z + z*x == sp.zeros(2)
    assert physical*relation == sp.zeros(5,1)
    # Reassign just the last ordered word. All diagonal norms and positivity persist.
    bad_words = words[:-1] + [x*z]
    free = history_gram(chi, bad_words)
    assert free.diagonal() == physical.diagonal() and free.is_positive_semidefinite
    assert (relation.H*free*relation)[0] == 4
