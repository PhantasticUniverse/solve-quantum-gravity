import sympy as sp

from transport import (
    canonical_line, characteristic_derivatives, connection, fiber_metric,
    layer_affine_length, reflected_geodesic,
)


def test_characteristic_field_and_adjoint_currents_from_metric_variation():
    w, z = sp.symbols("w z", positive=True)
    right, left, hr, hl = [sp.Matrix(sp.symbols(f"{name}0:2")) for name in ("a", "b", "h", "k")]
    g = fiber_metric(z)
    dg = g.diff(z)
    mixed, dh_r, dh_l = characteristic_derivatives(w, z, right, left, hr, hl)
    # Euler–Lagrange residual of w² RᵀgL. Each characteristic derivative of w is -1.
    lag_gradient = sp.Matrix([right.dot(dg * left), 0])
    el = -2*w*g*(right + left) + w**2 * (
        2*g*mixed + right[0]*dg*left + left[0]*dg*right - lag_gradient
    )
    assert el.applyfunc(sp.expand) == sp.zeros(2, 1)

    def flux_derivative(exponent, x, h, transverse, dh):
        return (-exponent*w**(exponent-1)*x.dot(g*h) + w**exponent*(
            mixed.dot(g*h) + transverse[0]*x.dot(dg*h) + x.dot(g*dh)
        )).expand()

    exchange = w * (left.dot(g*hr) - right.dot(g*hl))
    assert (flux_derivative(2, right, hr, left, dh_r) - exchange).expand() == 0
    assert (flux_derivative(2, left, hl, right, dh_l) + exchange).expand() == 0
    energy_div = flux_derivative(4, right, right, left, mixed) + flux_derivative(4, left, left, right, mixed)
    assert (energy_div + 2*w**3*(right-left).dot(g*(right-left))).expand() == 0


def test_reflected_packet_flux_matches_half_line_canonical_momentum():
    r, ell, v = sp.symbols("r ell v", real=True)
    eps = sp.Rational(2, 5)
    radius, newton = sp.symbols("radius G", positive=True)
    u, hr, hl = reflected_geodesic(r, ell, eps)
    a = 1 - eps
    w = 1 - r - ell
    # One parallel channel on the unit-speed semicircle x=tanh U, y=sech U.
    # Set T=e^U and compute tangent/acceleration in coordinates z¹=-log y, z²=x.
    t = sp.symbols("T", positive=True)
    cosh_u = (t + 1/t) / 2
    position = sp.Matrix([sp.log(cosh_u), (t*t-1)/(t*t+1)])
    tangent = t * position.diff(t)
    g = fiber_metric(position[0])
    assert sp.factor(tangent.dot(g*tangent)) == 1
    assert (t*tangent.diff(t) + connection(position[0], tangent, tangent)).applyfunc(sp.factor) == sp.zeros(2, 1)

    assert sp.factor(w*u.diff(r, ell) - u.diff(r) - u.diff(ell)) == 0
    assert sp.factor((w*hr).diff(ell) + hl) == 0
    assert sp.factor((w*hl).diff(r) + hr) == 0
    b = -3 * (r - a/2)**2 - 3*eps**2/2
    assert sp.factor(hr.subs(ell, a-r) - b) == 0
    assert sp.factor(hl.subs(ell, a-r) - b) == 0

    qprime, p = canonical_line(eps, radius, newton, g, tangent*u.diff(r), tangent*u.diff(ell))
    tangent_speed = sp.factor(tangent.dot(g*qprime)).subs(ell, a-r)
    assert sp.factor(tangent_speed - u.subs(ell, a-r).diff(r)) == 0
    line_density = sp.factor(b*tangent.dot(p)).subs(ell, a-r)
    line = sp.integrate(line_density, (r, 0, a/2))
    axis_u = u.subs({r: 1-v, ell: 0})
    axis_h = hr.subs({r: 1-v, ell: 0})
    axis = -radius**2/(16*sp.pi*newton) * sp.integrate(sp.cancel(v**2*axis_u.diff(v)*axis_h), (v, eps, 1))
    assert sp.simplify(line - axis) == 0
    assert sp.simplify(16*sp.pi*newton*line/radius**2) < 0


def test_coercivity_constant_and_two_separate_losses():
    r, ell, v = sp.symbols("r ell v", real=True)
    eps = sp.symbols("epsilon", positive=True)
    radius, newton = sp.symbols("radius G", positive=True)
    a = 1 - eps
    w = 1 - r - ell
    u = (r*r + ell*ell)/w
    right, left = u.diff(r), u.diff(ell)
    # Nonconstant two-polarization unit tangent at arbitrary arclength.
    t = sp.symbols("T", positive=True)
    g = sp.diag(1, (t + 1/t)**2/4)
    tangent = sp.Matrix([(t**2-1)/(t**2+1), 4*t**2/(t**2+1)**2])
    qprime, p = canonical_line(eps, radius, newton, g, right*tangent, left*tangent)
    cy = 16*sp.pi*newton/(eps**2*radius**2)
    line_density = sp.factor(qprime.dot(g*qprime) + cy**2 * p.dot(g.inv()*p))
    bound = eps**4/8 * sp.integrate(sp.cancel(line_density.subs(ell, a-r)), (r, 0, a/2))

    area_speed = u.subs({r: 1-v, ell: 0}).diff(v)
    xi = sp.integrate(sp.expand(v*area_speed**2).cancel(), (v, eps, 1))/4
    axis_loss = sp.integrate(sp.cancel((v-v**4)*area_speed**2), (v, eps, 1))
    bulk_loss = sp.integrate(sp.factor(w**3*(right-left)**2), (ell, 0, a-r), (r, 0, a))
    assert sp.simplify(4*(xi-bound) - axis_loss - bulk_loss) == 0
    for cutoff in (sp.Rational(1, 4), sp.Rational(2, 3), sp.Rational(9, 10)):
        assert axis_loss.subs(eps, cutoff) > 0
        assert bulk_loss.subs(eps, cutoff) > 0
        assert bound.subs(eps, cutoff) > 0


def test_endpoint_focusing_without_a_uniform_shear_bound():
    # For v below the final δ=T⁻³, Ξ=0. On the layer t=(v-1+δ)/δ,
    # this positive affine density joins 1 with three continuous derivatives.
    t = sp.symbols("t", nonnegative=True)
    size = sp.symbols("T", positive=True)
    density = (1+(size-1)*t**4)**2
    area_width = size**-3
    layer = layer_affine_length(size)
    assert sp.factor(area_width*sp.integrate(density, (t, 0, 1)) - layer) == 0
    assert density.subs(t, 1) == size**2
    assert sp.limit(size*layer, size, sp.oo) == sp.Rational(1, 9)
    # For a fixed affine window 1/8 on [1/2,1], the lower endpoint lies
    # outside the layer for T≥8, where |dv/dd|=1. The exact area width is:
    fixed_window = sp.Rational(1, 8)
    window_width = fixed_window - layer + area_width
    assert sp.limit(window_width, size, sp.oo) == fixed_window
    for sample in (8, 16, 64):
        assert 0 < layer.subs(size, sample) < fixed_window
        assert 0 < window_width.subs(size, sample) < sp.Rational(1, 2)
