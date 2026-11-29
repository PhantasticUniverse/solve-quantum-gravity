"""Finite compressions of a single radiation/corner/edge operator, ordered by shell."""

from math import isqrt

import sympy as sp


def feedback_block():
    """Solve the three coupled response equations, then form the positive Gram matrix."""
    adjacency = sp.Matrix([[0, 1, 1], [1, 0, 0], [1, 0, 0]])
    response = (sp.eye(3) - adjacency / 4).inv()
    amplitudes = sp.diag(1, sp.Rational(1, 2), sp.Rational(1, 2)) * response
    return amplitudes.T * amplitudes / 2


def clock_shells(budget):
    """The independent discrete clock has cost j(j+1) on all three channels."""
    return [j for j in range(isqrt(budget) + 1) if j * (j + 1) <= budget]


def channel_cut(block, shells):
    """Compress the fixed dyadic ladder to coordinates and locate its regular rows.

    Each (j, channels) selects distinct coordinates of shell j. Channel 0 is
    radiation, 1 is corner and 2 is edge. A general cut may omit channel 0.
    """
    pieces = []
    regular = []
    rows = 0
    for j, channels in shells:
        pieces.append(sp.Rational(1, 2)**j * block.extract(channels, channels))
        if 0 in channels:
            regular.append(rows + channels.index(0))
        rows += len(channels)
    return sp.diag(*pieces), regular
