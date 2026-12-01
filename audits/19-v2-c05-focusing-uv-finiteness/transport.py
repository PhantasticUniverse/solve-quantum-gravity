"""Classical per-angle characteristic transport in v2, (A.43)–(A.46), (C.24)–(C.25)."""

import sympy as sp


def fiber_metric(z1):
    return sp.diag(1, sp.exp(2 * z1))


def connection(z1, x, y):
    """Christoffel contraction Γ(x,y) for the metric in (4.15c)."""
    return sp.Matrix([-sp.exp(2 * z1) * x[1] * y[1], x[0] * y[1] + x[1] * y[0]])


def characteristic_derivatives(w, z1, right, left, h_right, h_left):
    """Ordinary coordinate derivatives (Z_rl, ∂l H_r, ∂r H_l) on a solution."""
    mixed = (right + left) / w - connection(z1, right, left)
    h_rl = (h_right - h_left) / w - connection(z1, left, h_right)
    h_lr = (h_left - h_right) / w - connection(z1, right, h_left)
    return mixed, h_rl, h_lr


def canonical_line(eps, radius, newton, metric, right, left):
    """Q' is contravariant; P in (A.45b) is a covector."""
    inverse_scale = eps**2 * radius**2 / (16 * sp.pi * newton)
    return right - left, inverse_scale * metric * (right + left)


def reflected_geodesic(r, ell, eps):
    """Geodesic arclength U and scalar components of H along its parallel tangent.

    For U=(r²+l²)/w, wU has zero mixed derivative. The antisymmetric potential
    S=[k(r)-k(l)]/w gives H_r=S_r and H_l=-S_l. The quartic k enforces equal
    reflected endpoint data of nonconstant amplitude at w=ε.
    """
    w = 1 - r - ell
    midpoint = (1 - eps) / 2

    def k(x):
        t = x - midpoint
        return t**4/2 - eps*t**3 + 3*eps**2*t**2/2 - 3*eps**3*t/2

    arclength = (r**2 + ell**2) / w
    potential = (k(r) - k(ell)) / w
    return arclength, sp.diff(potential, r), -sp.diff(potential, ell)


def layer_affine_length(height_factor):
    """Affine length of the last T⁻³ in v for e^Ξ=(1+(T−1)t⁴)², 0≤t≤1."""
    increment = height_factor - 1
    return (1 + 2 * increment / 5 + increment**2 / 9) / height_factor**3
