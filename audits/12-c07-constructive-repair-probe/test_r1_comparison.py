import sympy as sp

from r1_comparison import (
    HEAT_SCALE,
    clock_shell,
    clock_window_shell,
    comparison_shell,
    unfiltered_weight_shell,
)


def nonnegative_form(matrix):
    """All principal minors for an exact symmetric two-channel form."""
    return (
        matrix == matrix.T
        and matrix[0, 0] >= 0
        and matrix[1, 1] >= 0
        and matrix.det() >= 0
    )


def test_uniform_heat_order_for_noncommuting_clock_window():
    # A single base-shell positivity certificate propagates by a positive scale.
    j = sp.Symbol("j", integer=True, nonnegative=True)
    difference = comparison_shell(j) - unfiltered_weight_shell(j)
    base = difference.subs(j, 0)
    assert sp.simplify(difference - sp.S.Half**j * base) == sp.zeros(2)
    assert base[0, 0] > 0 and base.det() > 0

    # Both the shared eigenbasis of B and the open boundary of the window matter.
    for m in (0, 1, 5):
        c = HEAT_SCALE * sp.S.Half**m
        for k in range(m + 3):
            q = comparison_shell(k)
            b = unfiltered_weight_shell(k)
            p = clock_window_shell(k, m)
            w = p * b * p
            assert p.T == p == p * p
            assert p * b == b * p
            assert nonnegative_form(w - c * p)
            assert nonnegative_form(b - w)
            assert nonnegative_form(q - w)
            if k == m:
                assert p * q != q * p
                assert w == c * p and p.rank() == 1


def test_spectral_count_is_attained_and_the_heat_tail_is_certified():
    j = sp.Symbol("j", integer=True, nonnegative=True)
    k = sp.Symbol("k", integer=True, nonnegative=True)
    tail = sp.summation(comparison_shell(j).trace(), (j, k, sp.oo))
    assert sp.simplify(tail - 3 * sp.S.Half**k) == 0
    trace_budget = tail.subs(k, 0)
    for m in (0, 1, 4, 11):
        c = HEAT_SCALE * sp.S.Half**m
        clock_count = heat_count = 0
        for k in range(m + 2):
            # Count the eigenvalues including multiplicities independently.
            clock_count += sum(
                mult for level, mult in clock_shell(k).eigenvals().items() if level <= m
            )
            heat_count += sum(
                mult for value, mult in comparison_shell(k).eigenvals().items() if value >= c
            )
            if k < m:
                assert clock_count == heat_count == 2 * (k + 1)
            else:
                assert clock_count == heat_count == 2 * m + 1
        # Later clock levels >= m+2, comparison norms <= 2^(-m-2).
        assert max(comparison_shell(m + 2).eigenvals()) < c
        assert clock_count <= sp.floor(trace_budget / c)


def test_summable_weight_can_have_full_support_without_a_floor():
    k = sp.Symbol("k", integer=True, nonnegative=True)
    cut = sp.Symbol("cut", integer=True, positive=True)
    b = unfiltered_weight_shell(k)
    assert b.det().is_positive
    eigenvalues = list(b.eigenvals())
    assert all(sp.limit(value, k, sp.oo) == 0 for value in eigenvalues)
    trace_cut = sp.summation(b.trace(), (k, 0, cut - 1))
    assert trace_cut.is_positive
    assert sp.limit(trace_cut, cut, sp.oo) == sp.Rational(12, 5)
    # Conversely identity on every shell forces every local comparison to
    # spend at least two trace units per shell. This defeats any fixed budget.
    identity_cut = sp.summation(sp.eye(2).trace(), (k, 0, cut - 1))
    assert sp.limit(identity_cut, cut, sp.oo) == sp.oo


def test_compression_order_and_finite_threshold_count_can_hold_separately():
    v = sp.Matrix([3, 4]) / 5
    p = v * v.T
    q = comparison_shell(0)
    c = (v.T * q * v)[0]
    assert c > 0 and p * q * p == c * p
    assert (q - c * p).det() < 0  # Compressed form order is strictly weaker.

    # This essential spectral tail starts at 1/2 and has infinite trace.
    # At threshold 3/4 the count is finite and includes the equality modes.
    k = sp.Symbol("k", integer=True, nonnegative=True)
    qk = sp.eye(2) / 2 + comparison_shell(k)
    assert sp.summation(qk.trace(), (k, 0, sp.oo)) == sp.oo
    c = sp.Rational(3, 4)
    rank = equality_modes = 0
    for j in range(4):
        diag = qk.subs(k, j)
        p = sp.diag(*(1 if value >= c else 0 for value in (diag[0, 0], diag[1, 1])))
        rank += p.rank()
        equality_modes += sum(value == c for value in (diag[0, 0], diag[1, 1]))
        assert nonnegative_form(diag - c * p)
    assert rank == 5 and equality_modes == 2
    assert sp.simplify(qk[0, 0] - qk[0, 0].subs(k, k + 1)).is_positive
    assert qk[0, 0].subs(k, 3) < c
