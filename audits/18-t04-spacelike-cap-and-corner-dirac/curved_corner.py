"""Probe 2: curved two-dimensional cuts, Eqs. (3.50b,c), (3.61)-(3.64) and (B.17).

Coordinates (t, r, x, y) with eps_{t r x y} = +sqrt(-g). A cut is the graph r = b(x, y) at t = 0, with
tangents e_x = d_x + b_x d_r and e_y = d_y + b_y d_r; a 2-form pulls back to Q(e_x, e_y). Densities carry
16*pi*G_N. Angular identifications Y and relative boosts gamma(x, y) are explicit and invertible.
"""

from functools import lru_cache

import sympy as sp

from covariant_kernel import christoffel, noether_charge, potential_form, potential_vector

t, r, x, y, s = sp.symbols("t r x y s", real=True)
u1, u2 = sp.symbols("u1 u2", real=True)
COORDS = (t, r, x, y)
ANGLES = (x, y)


def b1_metric(lapse_f, shift, transverse):
    """(B.1) with N = 1: ds^2 = -F dt^2 - 2 dt dr + q_AB (dy^A + V^A dt)(dy^B + V^B dt), and its inverse."""
    shift = sp.Matrix(shift)
    metric = sp.zeros(4)
    metric[0, 0] = -lapse_f + (shift.T * transverse * shift)[0]
    metric[0, 1] = metric[1, 0] = -1
    lowered = transverse * shift
    inverse_q = transverse.inv()
    inverse = sp.zeros(4)
    inverse[0, 1] = inverse[1, 0] = -1
    inverse[1, 1] = lapse_f
    for i in range(2):
        metric[0, 2 + i] = metric[2 + i, 0] = lowered[i]
        inverse[1, 2 + i] = inverse[2 + i, 1] = shift[i]
        for j in range(2):
            metric[2 + i, 2 + j] = transverse[i, j]
            inverse[2 + i, 2 + j] = inverse_q[i, j]
    return metric, inverse


def generic_b1():
    """Arbitrary F, V^A and symmetric q_AB, all functions of (t, r, x, y)."""
    lapse_f = sp.Function("F", real=True)(*COORDS)
    shift = [sp.Function(f"V{i}", real=True)(*COORDS) for i in (1, 2)]
    q11, q12, q22 = (sp.Function(name, real=True)(*COORDS) for name in ("q11", "q12", "q22"))
    transverse = sp.Matrix([[q11, q12], [q12, q22]])
    return lapse_f, shift, transverse


def pull_to_graph(two_form, cut):
    """Q(e_x, e_y) = Q_xy + b_y Q_xr + b_x Q_ry for the graph r = cut(x, y)."""
    return two_form[2, 3] + cut.diff(y) * two_form[2, 1] + cut.diff(x) * two_form[1, 3]


def b17_prediction(shift, transverse, cut, displacement):
    """sqrt(det q) [d_r chi^r - q_AB (d_r V^A) chi^B - q^AC d_C b d_r(q_AB chi^B)], Eq. (B.17)."""
    chi_angular = sp.Matrix(displacement[2:])
    slope = sp.Matrix([cut.diff(x), cut.diff(y)])
    inverse_q = transverse.inv()
    lowered = transverse * chi_angular
    return sp.sqrt(transverse.det()) * (
        sp.diff(displacement[1], r)
        - (chi_angular.T * transverse * sp.Matrix(shift).diff(r))[0]
        - sum(inverse_q[a, c] * slope[c] * lowered[a].diff(r) for a in range(2) for c in range(2))
    )


# ------------------------------------------------------------------------- normal data, Eqs. (3.61)-(3.64)
def polynomial_b1():
    """A concrete shifted (B.1) metric with t, r and angle dependence; d_r V != 0 so varpi != 0."""
    lapse_f = 1 + r**2 / 3 + x * t - y * r / 2
    shift = [r * x / 2 + t * y, r**2 / 5 - t * x]
    transverse = sp.diag(2 + r * x + t / 3, 3 + r**2 - x * y / 7 + t * r)
    return lapse_f, shift, transverse


CURVED_CUT = x / 3 - y / 5 + (2 * x**2 - x * y + 3 * y**2) / 7
ALPHA_Y = sp.Rational(1, 3)
# A curved angular identification with non-constant Jacobian 1 + y and explicit inverse.
Y_MAP = sp.Matrix([x * (1 + y) + ALPHA_Y * y**2, y])
Y_INVERSE = sp.Matrix([(u1 - ALPHA_Y * u2**2) / (1 + u2), u2])


def side_normal_data(metric, inverse, gamma, embedding, ell_up, n_lo, parameters):
    """q_AB, K^(l)_AB, K^(n)_AB and varpi_A for one side, in that side's angular coordinates.

    Only tangential derivatives enter, so the null frame needs to be known on the cut alone.
    varpi_A = -n_mu e_A^b nabla_b l^mu (3.56a); K^(l) and K^(n) use the lowered normals.
    """
    at_cut = dict(zip(COORDS, embedding))
    g_s = metric.subs(at_cut, simultaneous=True)
    gamma_s = {k: value.subs(at_cut, simultaneous=True) for k, value in gamma.items()}
    tangents = [sp.Matrix([component.diff(p) for component in embedding]) for p in parameters]
    ell_lo = g_s * ell_up

    def nabla_lower(field, a_index):
        return [sp.diff(field[b], parameters[a_index]) - sum(
            tangents[a_index][a] * gamma_s[c, a, b] * field[c] for a in range(4) for c in range(4))
            for b in range(4)]

    def nabla_upper(field, a_index):
        return [sp.diff(field[b], parameters[a_index]) + sum(
            tangents[a_index][a] * gamma_s[b, a, c] * field[c] for a in range(4) for c in range(4))
            for b in range(4)]

    induced = sp.Matrix(2, 2, lambda i, j: (tangents[i].T * g_s * tangents[j])[0])
    k_ell = sp.Matrix(2, 2, lambda i, j: sum(tangents[j][b] * nabla_lower(ell_lo, i)[b] for b in range(4)))
    k_n = sp.Matrix(2, 2, lambda i, j: sum(tangents[j][b] * nabla_lower(n_lo, i)[b] for b in range(4)))
    varpi = sp.Matrix([-sum(n_lo[m] * nabla_upper(ell_up, i)[m] for m in range(4)) for i in range(2)])
    frame = {
        "l.l": (ell_up.T * g_s * ell_up)[0],
        "n.n": (n_lo.T * inverse.subs(at_cut, simultaneous=True) * n_lo)[0],
        "l.n": (n_lo.T * ell_up)[0],
        "normal": [(ell_lo.T * e)[0] for e in tangents] + [(n_lo.T * e)[0] for e in tangents],
    }
    return {"q": induced, "K_l": k_ell, "K_n": k_n, "varpi": varpi, "frame": frame}


def matched_sides(boost, perturbation=0):
    """The + side in (x, y) and the - side in u = Y(x, y), with l_- = exp(-gamma) l_+, n_- = exp(gamma) n_+.

    perturbation adds to q_22 of the - side's spacetime metric (a control that breaks (3.62a)).
    """
    lapse_f, shift, transverse = polynomial_b1()
    metric, inverse = b1_metric(lapse_f, shift, transverse)
    gamma = christoffel(metric, inverse, COORDS, simplify=False)
    on_plus = {t: 0, r: CURVED_CUT}
    slope = sp.Matrix([CURVED_CUT.diff(x), CURVED_CUT.diff(y)])
    lapse_p = lapse_f.subs(on_plus)
    shift_p = sp.Matrix([v_.subs(on_plus) for v_ in shift])
    q_p = transverse.subs(on_plus)
    # n null, n.l = -1, n normal to the cut: n_t from (B.8d) with N = 1.
    n_t = -(lapse_p - 2 * (shift_p.T * slope)[0] + (slope.T * q_p.inv() * slope)[0]) / 2
    n_plus = sp.Matrix([n_t, -1, slope[0], slope[1]])
    ell_plus = sp.Matrix([0, 1, 0, 0])
    plus = side_normal_data(metric, inverse, gamma, [sp.S.Zero, CURVED_CUT, x, y], ell_plus, n_plus, ANGLES)

    back = {x: Y_INVERSE[0], y: Y_INVERSE[1]}
    if perturbation:
        transverse = transverse + sp.diag(0, perturbation)
        metric, inverse = b1_metric(lapse_f, shift, transverse)
        gamma = christoffel(metric, inverse, COORDS, simplify=False)
    boost_minus = boost.subs(back, simultaneous=True)
    embedding = [sp.S.Zero, CURVED_CUT.subs(back, simultaneous=True), Y_INVERSE[0], Y_INVERSE[1]]
    ell_minus = sp.exp(-boost_minus) * ell_plus
    n_minus = sp.exp(boost_minus) * n_plus.subs(back, simultaneous=True)
    minus = side_normal_data(metric, inverse, gamma, embedding, ell_minus, n_minus, (u1, u2))
    return plus, minus


def pullback_by_y(tensor):
    """Y^* of a covariant tensor on the - side, evaluated on the + side's angles."""
    jac = Y_MAP.jacobian(ANGLES)
    forward = {u1: Y_MAP[0], u2: Y_MAP[1]}
    if tensor.shape[1] == 1:
        return jac.T * tensor.subs(forward, simultaneous=True)
    return jac.T * tensor.subs(forward, simultaneous=True) * jac


def is_zero(expression):
    return sp.cancel(sp.together(sp.sympify(expression).doit())) == 0


SIGMA = sp.Symbol("sigma", positive=True)
# det DY = 1 + y: Y preserves orientation on y > -1 and reverses it on y < -1 (e.g. at (0, -2)).
ORIENTATION_PATCHES = {"preserving": {y: SIGMA - 1}, "reversing": {y: -1 - SIGMA}}


def area_densities(plus_q, minus_q, patch, absolute=True):
    """8 pi G K_+ = sqrt(det q_+) and 8 pi G K_- = |det DY| Y^* sqrt(det q_-), each computed from its own side.

    K(y) = rho_S(y)^2 / 8 pi G (3.63a), so sqrt(det q) is 8 pi G K per unit reference angular measure d^2y.
    patch restricts y to one side of det DY = 0, so that |det DY| is a polynomial there. absolute=False uses the
    signed Jacobian (a control).
    """
    jacobian = Y_MAP.jacobian(ANGLES).det().subs(patch)

    def root(det):
        return sp.sqrt(sp.factor(sp.cancel(sp.together(det.subs(patch)))))

    pulled = minus_q.det().subs({u1: Y_MAP[0], u2: Y_MAP[1]}, simultaneous=True)
    return root(plus_q.det()), (sp.Abs(jacobian) if absolute else jacobian) * root(pulled)


def boost_charge_split(k_plus, k_minus, d_gamma_r, d_gamma_l):
    """K_+ dGamma_R - K_- dGamma_L = K d gamma + (Delta K / 2)(dGamma_R + dGamma_L), cf. (3.63)-(3.64)."""
    mean, mismatch = (k_plus + k_minus) / 2, k_plus - k_minus
    return k_plus * d_gamma_r - k_minus * d_gamma_l, mean * (d_gamma_r - d_gamma_l) + mismatch * (
        d_gamma_r + d_gamma_l) / 2


# ------------------------------------------------------------------------- two-sided charge variation (3.50b)
def algebraic_wave(radial):
    """An exact curved vacuum plane wave for every s: a = (1+3s) R^(6/5), c = (1-5s) R^(3/5), R = 1 + 2s + r.

    R_rr = -(a''/a + c''/c) = -(6/25 - 6/25)/R^2 = 0, while the transverse tidal tensor is nonzero.
    """
    base = 1 + 2 * s + radial
    return (1 + 3 * s) * base**sp.Rational(6, 5), (1 - 5 * s) * base**sp.Rational(3, 5)


def potential_of(metric, inverse, volume):
    """16 pi G theta_{abc} of (A.6) for the variation d/ds, keyed by increasing triples."""
    gamma = christoffel(metric, inverse, COORDS)
    vector = [sp.simplify(e) for e in potential_vector(inverse, gamma, metric.diff(s), COORDS)]
    return potential_form(volume, vector)


def graph_densities(metric, inverse, volume, cut, displacement, theta=None, pieces=False):
    """16 pi G (Q_chi, delta H_chi) on r = cut(x, y), t = 0, with delta H = delta Q - Q_{delta chi} - i_chi theta.

    Eqs. (3.50b,c) and the torsion-free potential (A.6); delta = d/ds. With pieces, also return the three terms
    of delta H.
    """
    if theta is None:
        theta = potential_of(metric, inverse, volume)

    def theta_component(a, b, c):
        index = (a, b, c)
        if len(set(index)) < 3:
            return 0
        ordered = sorted(index)
        return sp.LeviCivita(*[ordered.index(i) for i in index]) * theta[tuple(ordered)]

    e_x = sp.Matrix([0, cut.diff(x), 1, 0])
    e_y = sp.Matrix([0, cut.diff(y), 0, 1])
    charge = noether_charge(metric, inverse, displacement, COORDS, volume)
    charge_of_variation = noether_charge(metric, inverse, [sp.diff(c, s) for c in displacement], COORDS, volume)
    contraction = sum(displacement[a] * e_x[b] * e_y[c] * theta_component(a, b, c)
                      for a in range(4) for b in range(4) for c in range(4))
    variation = pull_to_graph(charge.diff(s), cut) - pull_to_graph(charge_of_variation, cut) - contraction
    densities = tuple(density.subs(t, 0).subs(r, cut) for density in (pull_to_graph(charge, cut), variation))
    if not pieces:
        return densities
    terms = {"delta_Q": pull_to_graph(charge.diff(s), cut), "Q_delta_chi": pull_to_graph(charge_of_variation, cut),
             "i_chi_theta": contraction}
    return densities + ({name: term.subs(t, 0).subs(r, cut) for name, term in terms.items()},)


TAU, KAPPA, H1, H2, LAMBDA = sp.symbols("tau kappa h1 h2 lambda", positive=True)
# Affine, non-diagonal angular identification (constant Jacobian 5/2) with explicit inverse.
Y_AFFINE = sp.Matrix([2 * x + sp.Rational(5, 12) * y, sp.Rational(5, 4) * y])
Y_AFFINE_INVERSE = sp.Matrix([(x - y / 3) / 2, sp.Rational(4, 5) * y])


def common_displacement():
    """Translation tau, field-dependent boost kappa + s about the cut, and tangential (h1, h2)."""
    normal = TAU + (KAPPA + s) * (r - CURVED_CUT)
    return [0, normal + CURVED_CUT.diff(x) * H1 + CURVED_CUT.diff(y) * H2, H1, H2]


def plus_side(perturbation=0, pieces=False):
    """Densities on the + side; perturbation is added to the scale a (a normal-data control if it vanishes on
    the cut)."""
    a, c = algebraic_wave(r)
    a = a + perturbation
    metric = sp.diag(0, 0, a**2, c**2)
    metric[0, 1] = metric[1, 0] = -1
    inverse = sp.diag(0, 0, a**-2, c**-2)
    inverse[0, 1] = inverse[1, 0] = -1
    return graph_densities(metric, inverse, a * c, CURVED_CUT, common_displacement(), pieces=pieces)


@lru_cache(maxsize=1)
def minus_geometry():
    """The wave in t' = lambda t, r' = r / lambda, u = Y(x, y); the - chart reuses the symbols (t, r, x, y)."""
    jac_inverse = Y_AFFINE_INVERSE.jacobian(ANGLES)
    a, c = algebraic_wave(LAMBDA * r)
    transverse = jac_inverse.T * sp.diag(a**2, c**2) * jac_inverse
    metric, inverse = sp.zeros(4), sp.zeros(4)
    metric[0, 1] = metric[1, 0] = inverse[0, 1] = inverse[1, 0] = -1
    metric[2:, 2:] = transverse
    inverse[2:, 2:] = transverse.inv().applyfunc(sp.simplify)
    volume = a * c * jac_inverse.det()
    return metric, inverse, volume, potential_of(metric, inverse, volume)


def minus_side(boost_frame=True):
    """Densities on the - side. With boost_frame False the displacement is transported without the relative boost
    (a frame mismatch)."""
    back = {r: LAMBDA * r, x: Y_AFFINE_INVERSE[0], y: Y_AFFINE_INVERSE[1]}
    metric, inverse, volume, theta = minus_geometry()
    cut = CURVED_CUT.subs({x: Y_AFFINE_INVERSE[0], y: Y_AFFINE_INVERSE[1]}, simultaneous=True) / LAMBDA
    chi = common_displacement()
    angular = Y_AFFINE.jacobian(ANGLES) * sp.Matrix(chi[2:])
    radial = chi[1] / LAMBDA if boost_frame else chi[1]
    moved = [0, radial.subs(back, simultaneous=True),
             angular[0].subs(back, simultaneous=True), angular[1].subs(back, simultaneous=True)]
    return graph_densities(metric, inverse, volume, cut, moved, theta)


def oriented_sum(plus, minus):
    """Opposite orientations: rho_+ - |det DY| Y^* rho_- on the + side's angles."""
    jacobian = sp.Abs(Y_AFFINE.jacobian(ANGLES).det())
    forward = {x: Y_AFFINE[0], y: Y_AFFINE[1]}
    return tuple(p - jacobian * m.subs(forward, simultaneous=True) for p, m in zip(plus, minus))
