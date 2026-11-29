"""Exact two-copy rank envelope, including finite-rank integrality effects."""

from fractions import Fraction
from itertools import combinations_with_replacement

import sympy as sp


def purity(values):
    return sum(value**2 for value in values) / sum(values)**2


def endpoint_purity(rank, heavy, floor):
    return (heavy + (rank - heavy) * floor**2) / (heavy + (rank - heavy) * floor)**2


def maximum_purity(rank, floor):
    """0 < floor <= lambda <= 1. At most two integer multiplicities compete."""
    optimum = rank * floor / (1 + floor)
    lower = optimum.numerator // optimum.denominator
    return max(endpoint_purity(rank, k, floor) for k in {lower, min(rank, lower + 1)})


def test_sharp_purity_envelope_accounts_for_integer_multiplicities():
    # For one eigenvalue x, other eigenvalues have sum a and square-sum b.
    # The derivative changes only from minus to plus. Replace x by an
    # endpoint without decreasing purity, then optimize the endpoint count k.
    x, a, b = sp.symbols("x a b", positive=True)
    slice_purity = (x**2 + b) / (x + a)**2
    assert sp.cancel(sp.diff(slice_purity, x) * (a + x)**3 - 2*(a*x - b)) == 0
    k, d, c = sp.symbols("k d c", positive=True)
    numerator = sp.diff(endpoint_purity(d, k, c), k) * (k + (d-k)*c)**3
    assert sp.cancel(numerator - (1-c)**2 * (d*c - (1+c)*k)) == 0

    for floor in (Fraction(1, 4), Fraction(2, 5), Fraction(5, 6), Fraction(1)):
        grid = [floor + j * (1-floor) / 3 for j in range(4)]
        for rank in range(1, 10):
            # Independent exhaustive spectra on an interior grid containing both endpoints.
            observed = max(purity(values) for values in combinations_with_replacement(grid, rank))
            assert observed == maximum_purity(rank, floor)


def test_integer_envelope_excludes_rank_allowed_by_continuous_bound():
    c = Fraction(1, 4)
    threshold = Fraction(51, 100)
    # S17's sharp rank-independent constant permits rank 3 at this threshold.
    assert (1+c)**2 / (4*c*threshold) // 1 == 3
    assert maximum_purity(3, c) == Fraction(1, 2) < threshold
    assert maximum_purity(2, c) == Fraction(17, 25) > threshold
    # Rank 5 realizes S17's equality condition with one unit eigenvalue.
    assert 5 * maximum_purity(5, c) == (1+c)**2 / (4*c)
