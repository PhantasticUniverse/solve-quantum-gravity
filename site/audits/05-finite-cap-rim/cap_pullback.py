"""One-generator, diagonal-polarization pullback of (A.13)-(A.15).

The orientation is corner v=1 to rim v=b. All two-form components are
densities per reference solid angle, multiplied by 16*pi*G_N. The angular
maps and boost are fixed. A is the corner area per reference solid angle.
"""

from itertools import combinations

import sympy as sp


def two_form_terms(z, v, area, coordinates):
    """Return the v=1 mixed term and the bulk density on each coordinate pair."""
    slope = z.diff(v)
    area_variations = [area.diff(q) for q in coordinates]
    shape_variations = [z.diff(q) for q in coordinates]
    # A.13 compares shapes at equal physical area A*v**2. The parameter
    # derivatives of z above are at fixed v. The diagonal target line is flat.
    equal_area = [
        dz - v * slope * da / (2 * area)
        for dz, da in zip(shape_variations, area_variations)
    ]
    corner = {}
    bulk = {}
    for i, j in combinations(range(len(coordinates)), 2):
        corner[i, j] = -slope.subs(v, 1) * (
            area_variations[i] * shape_variations[j]
            - area_variations[j] * shape_variations[i]
        ).subs(v, 1) / 2
        bulk[i, j] = area * v**2 * (
            equal_area[i].diff(v) * equal_area[j]
            - equal_area[j].diff(v) * equal_area[i]
        )
    return corner, bulk


def exterior_derivative(components, coordinates):
    """Evaluate d omega on three commuting coordinate tangent vectors in order."""
    first, second, third = coordinates
    return (
        components[1, 2].diff(first)
        - components[0, 2].diff(second)
        + components[0, 1].diff(third)
    )


def integrate_two_form(corner, bulk, v, rim):
    """Integrate before differentiating, retaining any field dependence of rim."""
    return {
        pair: corner[pair] + sp.integrate(sp.expand(density), (v, 1, rim))
        for pair, density in bulk.items()
    }
