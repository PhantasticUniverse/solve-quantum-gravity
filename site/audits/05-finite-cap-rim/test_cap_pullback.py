"""Exact finite-cap exterior derivative and focusing checks for C01."""

import sympy as sp

from cap_pullback import exterior_derivative, integrate_two_form, two_form_terms


def test_bulk_derivative_and_nonzero_corner_flux():
    v, area, x, y = sp.symbols("v A x y", positive=True)
    background, f, g = [sp.Function(name)(v) for name in ("z0", "f", "g")]
    coordinates = (area, x, y)
    z = background + x * f + y * g
    corner, bulk = two_form_terms(z, v, area, coordinates)
    flux = v**3 * (f.diff(v) * g - g.diff(v) * f) / 2
    assert sp.simplify(exterior_derivative(bulk, coordinates) - flux.diff(v)) == 0
    assert sp.simplify(exterior_derivative(corner, coordinates) - flux.subs(v, 1)) == 0
    # An explicit pair sees the corner cancellation that corner-vanishing
    # polynomials cannot detect. Omitting the mixed term would leave -1/2.
    corner_flux = exterior_derivative(corner, coordinates)
    assert corner_flux.subs({
        f.diff(v).subs(v, 1): 1, g.diff(v).subs(v, 1): 0,
        f.subs(v, 1): 1, g.subs(v, 1): 1,
    }) == sp.Rational(1, 2)


def test_rim_changes_with_cap_boundary_condition():
    v, area, x, y, b, physical_area = sp.symbols("v A x y b C", positive=True)
    coordinates = (area, x, y)
    z = x * (1 - v)**2 + y * (1 - v)**3
    corner, bulk = two_form_terms(z, v, area, coordinates)
    fixed_ratio = integrate_two_form(corner, bulk, v, b)
    defect = sp.factor(exterior_derivative(fixed_ratio, coordinates))
    assert sp.expand(defect - b**3 * (1 - b)**4 / 2) == 0
    assert defect.subs(b, sp.Rational(1, 2)) == sp.Rational(1, 256)
    assert defect.subs(b, 0) == 0

    # A.17a with fixed physical cap area C and fixed angular labels.
    # Pull back the two-form first. Differentiating the fixed-ratio result
    # before imposing b(A) would miss the moving upper limit.
    moving_rim = sp.sqrt(physical_area / area)
    fixed_cap_area = {pair: value.subs(b, moving_rim) for pair, value in fixed_ratio.items()}
    assert sp.simplify(exterior_derivative(fixed_cap_area, coordinates)) == 0


def test_polynomial_shear_solves_radial_focusing_constraint():
    v, area, b, slope_at_cap = sp.symbols("v A b p", positive=True)
    x, y = sp.symbols("x y", real=True)
    z = x * (1 - v)**2 + y * (1 - v)**3
    # 4.21a on the diagonal line. The two inverse metrics in 3.25f raise
    # the indices *after* differentiating the conformal metric.
    metric = sp.diag(sp.exp(z), sp.exp(-z))
    strain = sp.simplify(metric.inv() * metric.diff(v))
    squared = sp.simplify(sp.trace(strain * strain))
    assert sp.simplify(squared - 2 * z.diff(v)**2) == 0
    # 3.26a-c integrates the radial first-order equation with specified
    # initial affine slope. Check the resulting second-order 3.25f directly.
    exponent = sp.integrate(v * squared / 8, (v, b, v))
    radius = sp.sqrt(area) * v
    dv_du = slope_at_cap * sp.exp(-exponent) / sp.sqrt(area)
    dr_du = radius.diff(v) * dv_du
    assert sp.simplify(dr_du.subs(v, b) - slope_at_cap) == 0
    focusing_residual = dr_du.diff(v) * dv_du + radius * squared * dv_du**2 / 8
    assert sp.factor(focusing_residual / dv_du**2) == 0
