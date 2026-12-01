"""Symbolic pieces of App. A.4: (4.15a)–(4.15c), the action (A.43), its variation (A.44)–(A.45c), (A.46)."""

import sympy as sp
from sympy.calculus.euler import euler_equations

r, l = sp.symbols("r l", real=True)
z1, z2 = sp.symbols("z1 z2", real=True)


def qbar(x1, x2):
    """(4.15a), the unit-determinant conformal metric."""
    e = sp.exp(x1)
    return sp.Matrix([[e, e * x2], [e * x2, sp.exp(-x1) + e * x2**2]])


def fibre_metric():
    """(4.15b): g(δz, δ'z) = ½ q̄^{AC} q̄^{BD} δq̄_{AB} δ'q̄_{CD}, returned as a 2x2 matrix in (z1, z2)."""
    q = qbar(z1, z2)
    qi = q.inv()
    d = [q.diff(z1), q.diff(z2)]
    g = sp.zeros(2, 2)
    for a in range(2):
        for b_ in range(2):
            g[a, b_] = sp.simplify(sp.Rational(1, 2) * (qi * d[a] * qi * d[b_]).trace())
    return g


def christoffel(g, coords=(z1, z2)):
    gi = g.inv()
    return [[[sp.simplify(sum(gi[a, d] * (sp.diff(g[d, b_], coords[c]) + sp.diff(g[d, c], coords[b_])
                                          - sp.diff(g[b_, c], coords[d])) for d in range(2)) / 2)
              for c in range(2)] for b_ in range(2)] for a in range(2)]


def gauss_curvature(g, coords=(z1, z2)):
    """K for a diagonal metric E dz1² + G dz2² (Brioschi for orthogonal coordinates)."""
    E, G = g[0, 0], g[1, 1]
    sE, sG = sp.sqrt(E), sp.sqrt(G)
    u_, v_ = coords
    return sp.simplify(-(sp.diff(sp.diff(sG, u_) / sE, u_) + sp.diff(sp.diff(sE, v_) / sG, v_)) / (sE * sG))


def field(name):
    return sp.Matrix([sp.Function(f"{name}{k}")(r, l) for k in (1, 2)])


def metric_at(Z):
    return sp.Matrix([[1, 0], [0, sp.exp(2 * Z[0])]])


def lagrangian(Z, g=None):
    """The integrand of (A.43) without ϱ_S² ε0/(16πG_N): w² g(Z)(∂_r Z, ∂_l Z)."""
    w = 1 - r - l
    g = metric_at(Z) if g is None else g
    return w**2 * (Z.diff(r).T * g * Z.diff(l))[0]


def covariant_mixed(Z):
    """∇_r ∂_l Z in coordinates."""
    gam = christoffel(sp.Matrix([[1, 0], [0, sp.exp(2 * z1)]]))
    out = Z.diff(r).diff(l)
    for a in range(2):
        out[a] += sum(gam[a][b_][c].subs(z1, Z[0]) * Z[b_].diff(r) * Z[c].diff(l)
                      for b_ in range(2) for c in range(2))
    return out


def field_equation_residual(Z):
    """∇_r ∂_l Z - (∂_r Z + ∂_l Z)/w: zero is (A.44)."""
    w = 1 - r - l
    return covariant_mixed(Z) - (Z.diff(r) + Z.diff(l)) / w


def fluxes(Z, dZ, g=None):
    """Fluxes with δL - E·δZ = ∂_r F^r + ∂_l F^l: F^r = w² g(δZ, ∂_l Z), F^l = w² g(∂_r Z, δZ)."""
    w = 1 - r - l
    g = metric_at(Z) if g is None else g
    return w**2 * (dZ.T * g * Z.diff(l))[0], w**2 * (Z.diff(r).T * g * dZ)[0]


def euler_lagrange(L, Z):
    """E_α = ∂L/∂Z^α - ∂_r ∂L/∂(∂_r Z^α) - ∂_l ∂L/∂(∂_l Z^α), via SymPy's euler_equations."""
    return sp.Matrix([eq.lhs for eq in euler_equations(L, list(Z), [r, l])])


def boundary_split(Fr, Fl, eps):
    """∮ over the triangle: hypotenuse (A.45a) and the two axes, each with its outward sign."""
    a = 1 - eps
    hyp = sp.integrate((Fr + Fl).subs(l, a - r), (r, 0, a))
    axis_l0 = -sp.integrate(Fl.subs(l, 0), (r, 0, a))
    axis_r0 = -sp.integrate(Fr.subs(r, 0), (l, 0, a))
    return hyp, axis_l0, axis_r0
