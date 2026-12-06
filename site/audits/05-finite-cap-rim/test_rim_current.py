"""Exact closure and boundary-condition tests for one nonlinear shear chart."""

import sympy as sp

from rim_current import (
    corner_radius,
    fixed_affine_cap,
    fixed_fraction_rim,
    fraction,
    offset,
    shear_forms,
    slope,
    three_form_component,
)


def test_fixed_fraction_f15_rim_and_closure():
    """Compare every component, then detect the omission by its three-form curl."""
    exact, displayed = shear_forms(fraction * corner_radius)
    rim = fixed_fraction_rim()
    assert (exact - displayed - rim).applyfunc(sp.simplify) == sp.zeros(3)
    assert sp.simplify(three_form_component(displayed + rim)) == 0
    point = {corner_radius: 1, fraction: sp.Rational(1, 2), offset: 0, slope: 1}
    assert three_form_component(displayed).subs(point) == sp.Rational(45, 256)


def test_fixed_physical_cap_area_removes_shear_rim():
    """At fixed r_C, the direct curl equals the displayed block without a cap term."""
    physical_radius = sp.Symbol("r_C", positive=True)
    exact, displayed = shear_forms(physical_radius)
    assert (exact - displayed).applyfunc(sp.simplify) == sp.zeros(3)


def test_fixed_affine_cut_moves_in_area_coordinates():
    """Solving focusing and holding u fixed gives a nonzero cap flux even at fixed K."""
    reading, db_da, rim_ac, measured_rim = fixed_affine_cap()
    assert reading == -sp.Rational(3, 8)
    assert db_da == sp.log(2) / 4 - sp.Rational(3, 8)
    assert rim_ac == measured_rim
    assert rim_ac == sp.log(2) / 8 - sp.Rational(3, 16)
