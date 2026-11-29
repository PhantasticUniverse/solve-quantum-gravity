"""Exact checks of Eqs. (3.34), (3.50b,c), (3.66) and (B.17) on a local cut."""

import sympy as sp

from corner_gluing import cut_densities, r, s, transverse_tidal, wave_scales, x


def test_wave_is_curved_vacuum():
    a, c = wave_scales(r)
    tidal = transverse_tidal(a, c)
    # R_{rArB} comprise the only independent curvature components here.
    assert (tidal - sp.diag(a**2, -c**2)).applyfunc(sp.simplify) == sp.zeros(2)
    ricci_rr = (sp.diag(a**-2, c**-2)*tidal).trace()
    assert sp.simplify(ricci_rr) == 0


def test_tilted_cut_charge_from_covariant_current():
    a = sp.Function("a")(r, s)
    c = sp.Function("c")(r, s)
    beta, h, tau, kappa = sp.symbols("beta h tau kappa")
    b = beta*x
    # Include a field-dependent boost to exercise Q_{delta chi} in (3.50b).
    boost = kappa + s
    chi = sp.Matrix([0, tau + h*beta + boost*(r - b), h, 0])
    charge, variation = cut_densities(a, c, b, chi)
    expected_charge = boost*a*c - 2*beta*h*c*a.diff(r)
    expected_variation = (
        boost*(a*c).diff(s) - 2*beta*h*(c*a.diff(r)).diff(s)
        - 2*tau*(c*a.diff(r, s) + a*c.diff(r, s))
    )
    assert sp.simplify(charge - expected_charge.subs(r, b)) == 0
    assert sp.simplify(variation - expected_variation.subs(r, b)) == 0


def test_common_displacement_cancels_after_frame_pullback():
    beta, h, tau, kappa = sp.symbols("beta h tau kappa")
    # t'=L*t, r'=r/L, x'=m*x, y'=n*y; the Jacobian pulling dx'dy' to
    # the common cut is m*n. Independent charts need not use equal normals.
    boost_scale, x_scale, y_scale = sp.symbols("L m n", positive=True)
    b = beta*x
    chi = sp.Matrix([0, tau + h*beta + kappa*(r-b), h, 0])
    right = cut_densities(*wave_scales(r), b, chi)
    a, c = wave_scales(boost_scale*r)
    b_left = beta*x/(boost_scale*x_scale)
    chi_left = sp.Matrix([
        0, (tau + h*beta)/boost_scale + kappa*(r-b_left), x_scale*h, 0
    ])
    left = cut_densities(a/x_scale, c/y_scale, b_left, chi_left)
    # Evaluate the second chart at x'=m*x before comparing the densities.
    for density, other_chart in zip(right, left):
        oriented_sum = density - x_scale*y_scale*other_chart.subs(x, x_scale*x)
        assert sp.factor_terms(oriented_sum) == 0
    assert sp.expand(right[1].subs({x: 0, s: 0})) == 13*kappa - 62*beta*h - 86*tau


def test_induced_metric_matching_alone_leaves_translation_flux():
    a, c = wave_scales(r)
    mismatch, tau = sp.symbols("mismatch tau")
    # Both families are vacuum waves. Their cut metrics agree for every s.
    # At s=0 even their spacetime fields agree, but delta(a') differs.
    a_left = a + s*mismatch*sp.sin(r)
    assert a_left.subs(r, 0) == a.subs(r, 0)
    assert a_left.subs(s, 0) == a.subs(s, 0)
    translation = sp.Matrix([0, tau, 0, 0])
    _, right = cut_densities(a, c, sp.S.Zero, translation)
    _, left = cut_densities(a_left, c, sp.S.Zero, translation)
    assert sp.simplify((right-left).subs(s, 0) - 6*tau*mismatch) == 0
