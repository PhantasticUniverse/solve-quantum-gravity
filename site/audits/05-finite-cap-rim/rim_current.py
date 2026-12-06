"""One null branch oriented from S to C, with angular labels and normal frames fixed.

Use R = sqrt(K), r = R v. In the r coordinate, the A.13 subtracted
variation is the ordinary field variation at fixed r. For fixed b, A.30a
on the A.30b constraint surface differs from the shear primitive below by
-(b**2 - 1) dK/2, an exact one-form. For fixed outer r it is exact as well.
All forms are densities per unit reference angular area.
"""

import sympy as sp


radius, corner_radius, fraction = sp.symbols("r R b", positive=True)
offset, slope = sp.symbols("p a", real=True)
coordinates = (corner_radius, offset, slope)
# Smooth two-component curves with the target metric of Eq. (4.21c).
curve = sp.Matrix([offset + sp.log(1 + radius), slope * radius + offset * radius**2])
velocity = curve.diff(radius)
metric_22 = sp.exp(2 * curve[0])
variations = [curve.diff(q) for q in coordinates]


def inner(x, y):
    return x[0] * y[0] + metric_22 * x[1] * y[1]


def covariant_derivative(x):
    """A.15 for diag(1, exp(2 Z¹)) along the radius curve."""
    return x.diff(radius) + sp.Matrix([
        -metric_22 * velocity[1] * x[1],
        velocity[0] * x[1] + velocity[1] * x[0],
    ])


def exterior_derivative(form):
    """Represent a two-form by the antisymmetric matrix of its values."""
    return sp.Matrix(3, 3, lambda i, j: form[j].diff(coordinates[i]) - form[i].diff(coordinates[j]))


def shear_forms(cap_radius):
    """Return the exact potential curl and the displayed A.14 shear/corner block.

    Differentiate an integral with both physical radii as limits. Separately
    integrate the A.14 covariant bulk current and add its corner at v=1.
    """
    density = sp.Matrix([radius**2 * inner(velocity, x) / 2 for x in variations])
    bounds = (radius, corner_radius, cap_radius)
    potential = density.applyfunc(lambda f: sp.integrate(f, bounds))
    exact = exterior_derivative(potential)

    # W_ij = g(D_r X_i, X_j) - g(D_r X_j, X_i); integral 1 -> b.
    nabla = [covariant_derivative(x) for x in variations]
    current = sp.Matrix(3, 3, lambda i, j: radius**2 * inner(nabla[i], variations[j]) / 2)
    bulk = (current - current.T).applyfunc(lambda f: sp.integrate(f, bounds))
    dR = sp.Matrix([1, 0, 0])
    corner_density = density.subs(radius, corner_radius)
    displayed = bulk - (dR * corner_density.T - corner_density * dR.T)

    return exact, displayed


def fixed_fraction_rim():
    """F15 at v=b, using z_v and the variations taken at fixed v."""
    v = sp.Symbol("v", positive=True)
    z = curve.subs(radius, v * corner_radius)
    g_v = sp.diag(1, sp.exp(2 * z[0]))
    shear = sp.Matrix([z.diff(v).dot(g_v * z.diff(q)) for q in coordinates])
    shear = shear.subs(v, fraction)
    dK = sp.Matrix([2 * corner_radius, 0, 0])
    return fraction**3 * (dK * shear.T - shear * dK.T) / 4


def three_form_component(two_form):
    """Exterior derivative on the ordered triple (∂R, ∂p, ∂a)."""
    return (
        two_form[1, 2].diff(corner_radius)
        + two_form[2, 0].diff(offset)
        + two_form[0, 1].diff(slope)
    )


def fixed_affine_cap():
    """A.17b on z=(a log(v)+c, 0), with u(1)=0 and u_v(1)=1.

    Evaluate the cap's shear contribution on (∂a, ∂c) at K=1, a=2, b=1/2.
    The trace term in A.30a is proportional to dK and vanishes on this pair.
    """
    v, a, c = sp.symbols("v a c", real=True, positive=True)
    z = a * sp.log(v) + c
    kappa = v * z.diff(v)**2 / 4
    # A.23d gives ∂v log(u_v) = kappa.
    u_v = sp.exp(sp.integrate(kappa, (v, 1, v)))
    u = sp.integrate(u_v, (v, 1, v))
    at_cap = {v: sp.Rational(1, 2), a: 2}
    db_da = -u.diff(a) / u_v
    # d r_C ∧ g(Z_r, dZ_C) on this pair: dr_C(∂c)=0 at fixed u.
    cap_current = v**2 * db_da * z.diff(v) * z.diff(c) / 2
    # Independently differentiate the integrated potential along the moving cap.
    # Since K=1, r=v and the fixed-r and fixed-v target variations coincide.
    b_of_a = sp.Function("b")(a)
    bounds = (v, 1, b_of_a)
    theta_c = sp.integrate(v**2 * z.diff(v) * z.diff(c) / 2, bounds)
    theta_a = sp.integrate(v**2 * z.diff(v) * z.diff(a) / 2, bounds)
    direct = theta_c.diff(a) - theta_a.diff(c)
    bulk = sp.integrate(
        v**2 * (z.diff(v, a) * z.diff(c) - z.diff(v, c) * z.diff(a)) / 2, bounds
    )
    measured_rim = (direct - bulk).subs(b_of_a.diff(a), db_da).subs(b_of_a, v)
    results = (u, db_da, cap_current, measured_rim)
    return tuple(sp.simplify(value.subs(at_cap)) for value in results)
