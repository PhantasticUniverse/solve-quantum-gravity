"""Pull the torsion-free improved potential (3.34)/(A.6) back to a null slab.

The displayed components omit the common factor dy1 dy2/(16 pi G_N).
Choose coordinates (w,v,y1,y2) with epsilon_{w v 1 2} positive and integrate
from v=1 to v=b. The local vacuum solution uses one polarization.
"""

from itertools import combinations

import sympy as sp

from cap_pullback import two_form_terms
from rosen_pullback import (
    christoffel,
    lapse_chart_density,
    metric_potential,
    ricci_tensor,
    transverse_frame_charge,
    wave_metric,
)


def test_rosen_vacuum_and_improved_potential():
    coords = sp.symbols("w v y1 y2", real=True)
    v = coords[1]
    area = sp.Symbol("A", positive=True)
    log_lapse, z, dl, dz = [sp.Function(name)(v) for name in ("L", "z", "dL", "dz")]
    da, t = sp.symbols("dA t")
    family = wave_metric(area + t*da, z + t*dz, log_lapse + t*dl, coords, unit_cross_term=False)
    metric = family.subs(t, 0)
    gamma = christoffel(metric, coords)
    ricci = ricci_tensor(gamma, coords)
    expected = sp.zeros(4)
    expected[1, 1] = 2 * log_lapse.diff(v)/v - z.diff(v)**2/2
    assert (ricci - expected).applyfunc(sp.simplify) == sp.zeros(4)

    h = family.diff(t).subs(t, 0)
    volume = area * v**2 * sp.exp(log_lapse)
    current = metric_potential(metric, h, gamma, coords, volume)
    assert sp.simplify(current - lapse_chart_density(v, area, z, da, dz, dl)) == 0


def test_transverse_frame_change_supplies_endpoint_charge():
    coords = sp.symbols("W v y1 y2", real=True)
    w, v = coords[:2]
    area = sp.Symbol("A", positive=True)
    log_lapse, z, dl, dz = [sp.Function(name)(v) for name in ("L", "z", "dL", "dz")]
    da, t = sp.symbols("dA t")
    family = wave_metric(area + t*da, z + t*dz, log_lapse + t*dl, coords, unit_cross_term=True)
    pulled_metric = family.subs(t, 0)
    metric = wave_metric(area, z, log_lapse, coords, unit_cross_term=False)
    mapping = sp.Matrix([w * sp.exp(-log_lapse), *coords[1:]])
    jacobian = mapping.jacobian(coords)
    assert (jacobian.T * metric * jacobian - pulled_metric).applyfunc(sp.simplify) == sp.zeros(4)
    pulled = metric_potential(pulled_metric, family.diff(t).subs(t, 0),
                              christoffel(pulled_metric, coords), coords, area*v**2)
    original = lapse_chart_density(v, area, z, da, dz, dl)
    # In the original chart chi = delta X o X^{-1}; it vanishes on the
    # sheet, while its derivative normal to the sheet enters the charge.
    chi = sp.Matrix([-w*dl, 0, 0, 0])
    charge = transverse_frame_charge(metric, chi, coords, area*v**2*sp.exp(log_lapse))
    assert sp.simplify(charge - area*v**2*dl) == 0
    assert sp.simplify(pulled - original - charge.diff(v)) == 0


def test_covariant_two_form_minus_displayed_cap_form():
    v, b, area = sp.symbols("v b A", positive=True)
    x, y = sp.symbols("x y", real=True)
    coordinates = (area, x, y)
    z = x*(1-v)**2 + y*(1-v)**3
    # F(1)=1 fixes affine normalization at the corner. R_vv=0 determines F.
    log_lapse = sp.integrate(v * z.diff(v)**2 / 4, (v, 1, v))
    theta = [lapse_chart_density(v, area, z, area.diff(q), z.diff(q), log_lapse.diff(q))
             for q in coordinates]
    corner, bulk = two_form_terms(z, v, area, coordinates)
    for i, j in combinations(range(3), 2):
        covariant = theta[j].diff(coordinates[i]) - theta[i].diff(coordinates[j])
        difference = sp.integrate(sp.expand(covariant - bulk[i, j]), (v, 1, b)) - corner[i, j]

        def wedge_area(field):
            return area.diff(coordinates[i])*field.diff(coordinates[j]) - (
                area.diff(coordinates[j])*field.diff(coordinates[i])
            )

        rim = (v**3 * z.diff(v) * wedge_area(z) / 2).subs(v, b)
        normal = v**2 * wedge_area(log_lapse)
        endpoints = rim - normal.subs(v, b) + normal.subs(v, 1)
        assert sp.expand(difference - endpoints) == 0

        # On a sheared background the closed normal term contributes. Closure
        # alone would only fix the exterior derivative of the proposed repair.
        if (i, j) == (0, 1):
            specimen = {b: sp.Rational(1, 2), x: 1, y: 0}
            assert rim.subs(specimen) == -sp.Rational(1, 64)
            assert (normal.subs(v, 1) - normal.subs(v, b)).subs(specimen) == sp.Rational(5, 384)
            assert difference.subs(specimen) == -sp.Rational(1, 384)
