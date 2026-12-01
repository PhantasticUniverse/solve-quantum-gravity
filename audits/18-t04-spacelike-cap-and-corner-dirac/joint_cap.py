"""Probe 1: a finite null sheet joined to a dynamical spacelike cap, Eqs. (A.6)-(A.9), (A.17)-(A.18).

Chart (w, v, y1, y2) with eps_{w v 1 2} = +sqrt(-g). The vacuum Rosen family of Audit 05,

    ds^2 = -2 exp(L) dw dv + A v^2 (exp(z) dy1^2 + exp(-z) dy2^2),   R_vv = 0  <=>  L_v = v z_v^2 / 4,

contains the sheet N = {w = 0, b <= v <= 1} and the cap Sigma = {w = H(v), v0 <= v <= b}, H(b) = 0, H' < 0.
Both are traversed with increasing v, so N u Sigma runs from the cap's inner edge through the rim C = {v = b}
to the corner S = {v = 1}. The future-directed generator is l_a = -d_a w, i.e. l = exp(-L) d_v (affine).

A dynamical cap is the pullback of the family by a field-dependent embedding. To first order this is a fixed
embedding with the variation h = d_s g + Lie_chi g, Eq. (B.16). Here chi^w = w xi keeps N null, while chi^v and
xi are arbitrary: chi^v moves the rim along N (delta b = chi^v at the rim) and d_w chi^v tilts the cap.
All densities below carry 16*pi*G_N.
"""

import sympy as sp

from covariant_kernel import (
    christoffel, connection_variation, lie_metric, potential_vector,
)

w, v, y1, y2, s = sp.symbols("w v y1 y2 s", real=True)
COORDS = (w, v, y1, y2)
L = sp.Function("L", real=True)(v, s)
AREA = sp.Function("A", positive=True)(s)
Z = sp.Function("z", real=True)(v, s)
H = sp.Function("H", real=True)(v)
# The cap slope is written H' = -P^2 with P > 0, so the cap is spacelike.
P = sp.Function("P", positive=True)(v)
DEGREE = 3


def rosen_metric(log_lapse=L, area=AREA, shape=Z):
    metric = sp.diag(0, 0, area * v**2 * sp.exp(shape), area * v**2 * sp.exp(-shape))
    metric[0, 1] = metric[1, 0] = -sp.exp(log_lapse)
    return metric


def displacement():
    """chi = (w xi, chi^v, 0, 0) with generic cubic w dependence and free v coefficients."""
    xi = sum(sp.Function(f"p{i}", real=True)(v) * w**i for i in range(DEGREE + 1))
    chi_v = sum(sp.Function(f"q{i}", real=True)(v) * w**i for i in range(DEGREE + 1))
    return [w * xi, chi_v, 0, 0]


def is_displacement(function):
    name = function.func.__name__
    return name[0] in "pq" and name[1:].isdigit()


def on_shell(expression):
    """Impose L_v = v z_v^2/4 and all of its derivatives (vacuum family and its linearization)."""
    expression = expression.doit()
    replacements = {}
    for derivative in expression.atoms(sp.Derivative):
        if derivative.expr != L or v not in derivative.variables:
            continue
        orders = list(derivative.variables)
        orders.remove(v)
        value = v * Z.diff(v)**2 / 4
        for variable in orders:
            value = value.diff(variable)
        replacements[derivative] = value
    return expression.xreplace(replacements)


def cap_slope(expression):
    """Write H' = -P^2 so that sqrt(-H') simplifies."""
    expression = expression.doit()
    return expression.xreplace({H.diff(v, 2): -2 * P * P.diff(v), H.diff(v): -P**2})


class JointGeometry:
    """Background geometry, the dynamical variation h and the (A.6) potential components."""

    def __init__(self, dynamical=True):
        self.metric = rosen_metric()
        self.inverse = self.metric.inv().applyfunc(sp.simplify)
        self.gamma = christoffel(self.metric, self.inverse, COORDS)
        self.chi = displacement() if dynamical else [0, 0, 0, 0]
        self.h = self.metric.diff(s) + lie_metric(self.metric, self.chi, COORDS)
        self.h_up = self.inverse * self.h * self.inverse
        self.trace = (self.inverse * self.h).trace()
        self.volume = sp.exp(L) * AREA * v**2
        vector = potential_vector(self.inverse, self.gamma, self.h, COORDS)
        # theta_{v12} = eps_{w v 1 2} V^w and theta_{w12} = eps_{v w 1 2} V^v.
        self.theta_v12 = self.volume * vector[0]
        self.theta_w12 = -self.volume * vector[1]

    def closure(self):
        """(d theta)_{w v 1 2} = d_w theta_{v12} - d_v theta_{w12}."""
        return self.theta_v12.diff(w) - self.theta_w12.diff(v)

    def nabla_lower(self, covector):
        n = len(COORDS)
        return sp.Matrix(n, n, lambda a, b: sp.diff(covector[b], COORDS[a])
                         - sum(self.gamma[c, a, b] * covector[c] for c in range(n)))

    def nabla_upper(self, vector):
        n = len(COORDS)
        return sp.Matrix(n, n, lambda a, b: sp.diff(vector[b], COORDS[a])
                         + sum(self.gamma[b, a, c] * vector[c] for c in range(n)))

    # ----------------------------------------------------------------- null sheet, Eqs. (A.7)-(A.10)
    def sheet_split(self):
        """Pieces of (A.8): theta|_N = delta(kappa eta)/(8 pi G) + db + E, with psi = delta psi = 0."""
        g, gi, h = self.metric, self.inverse, self.h
        ell_lo = sp.Matrix([-1, 0, 0, 0])
        ell = gi * ell_lo
        n_up = sp.Matrix([1, 0, 0, 0])          # l.n = -1, n null and normal to the v = const cuts
        n_lo = g * n_up
        q_lo = g + ell_lo * n_lo.T + n_lo * ell_lo.T
        q_mix = sp.eye(4) + ell * n_lo.T + n_up * ell_lo.T
        q_up = gi * q_lo * gi
        grad_ell = self.nabla_lower(ell_lo)
        k_ab = q_mix.T * grad_ell * q_mix
        expansion = sum(q_up[i, j] * k_ab[i, j] for i in range(4) for j in range(4))
        shear = k_ab - expansion / 2 * q_lo
        upsilon = -self.h_up * ell_lo                     # delta l^a = -h^{ab} l_b
        varpi = -(q_mix.T * grad_ell.T * n_up)            # varpi_a = -n^b q_a^c nabla_c l_b
        shear_h = sum((gi * shear * gi)[i, j] * h[i, j] for i in range(4) for j in range(4))
        trace_q = sum(q_up[i, j] * h[i, j] for i in range(4) for j in range(4))
        eta = -g[0, 1] * AREA * v**2                      # eta_{v12} = mu_{12} / l^v
        mu = AREA * v**2
        # delta kappa = -n_b delta(l^a nabla_a l^b) on the affine background.
        dgamma = connection_variation(gi, self.gamma, h, COORDS)
        grad_l, grad_u = self.nabla_upper(ell), self.nabla_upper(upsilon)
        acceleration = [sum(upsilon[a] * grad_l[a, b] + ell[a] * grad_u[a, b]
                            + sum(ell[a] * dgamma[b, a, c] * ell[c] for c in range(4)) for a in range(4))
                        for b in range(4)]
        delta_kappa = -sum(n_lo[b] * acceleration[b] for b in range(4))
        # 16 pi G E_{v12} from (A.9) and 16 pi G b_{12} = (h - 2 delta psi) mu + (i_upsilon eta)_{12}.
        e_density = eta * (shear_h - expansion / 2 * trace_q
                           - 2 * sum((varpi[i] + expansion * n_lo[i]) * upsilon[i] for i in range(4)))
        b_density = self.trace * mu + upsilon[1] * eta
        null_check = (ell.T * h * ell)[0]
        return {
            "theta": self.theta_v12, "delta_kappa_eta": 2 * delta_kappa * eta,
            "b": b_density, "E": e_density, "h_ll": null_check, "delta_kappa": delta_kappa,
        }

    # ----------------------------------------------------------------- spacelike cap
    def cap_split(self):
        """Pullback to w = H(v) of theta, delta(sqrt(gamma) K), pi^{ij} delta gamma_ij and the corner 2-form.

        n_a = -(dw - H' dv)/N is the future unit normal. C_{12} = eps_{12cd} n^c delta n^d, with delta n^a the
        variation at fixed embedding in the pulled-back chart.
        """
        g, gi, h = self.metric, self.inverse, self.h
        slope = H.diff(v)
        k_lo = sp.Matrix([1, -slope, 0, 0])
        norm = sp.sqrt(-(k_lo.T * gi * k_lo)[0])
        n_lo = -k_lo / norm
        n_up = gi * n_lo
        d_norm = (k_lo.T * self.h_up * k_lo)[0] / (2 * norm)
        dn_lo = k_lo * d_norm / norm**2
        dn_up = -self.h_up * n_lo + gi * dn_lo
        tangents = [sp.Matrix([slope, 1, 0, 0]), sp.Matrix([0, 0, 1, 0]), sp.Matrix([0, 0, 0, 1])]
        dgamma = connection_variation(gi, self.gamma, h, COORDS)

        def along(i, field):
            return sum(tangents[i][a] * sp.diff(field, COORDS[a]) for a in range(4))

        induced = sp.Matrix(3, 3, lambda i, j: (tangents[i].T * g * tangents[j])[0])
        d_induced = sp.Matrix(3, 3, lambda i, j: (tangents[i].T * h * tangents[j])[0])
        extrinsic = sp.zeros(3, 3)
        d_extrinsic = sp.zeros(3, 3)
        for i in range(3):
            for j in range(3):
                for b in range(4):
                    if tangents[j][b] == 0:
                        continue
                    t_i = tangents[i]
                    extrinsic[i, j] += tangents[j][b] * (along(i, n_lo[b]) - sum(
                        t_i[a] * self.gamma[c, a, b] * n_lo[c] for a in range(4) for c in range(4)))
                    d_extrinsic[i, j] += tangents[j][b] * (along(i, dn_lo[b]) - sum(
                        t_i[a] * (self.gamma[c, a, b] * dn_lo[c] + dgamma[c, a, b] * n_lo[c])
                        for a in range(4) for c in range(4)))
        inv_induced = induced.inv()
        mean = sum(inv_induced[i, j] * extrinsic[i, j] for i in range(3) for j in range(3))
        d_mean = sum(-(inv_induced * d_induced * inv_induced)[i, j] * extrinsic[i, j]
                     + inv_induced[i, j] * d_extrinsic[i, j] for i in range(3) for j in range(3))
        root = sp.sqrt(induced.det())
        d_root_mean = root * (sum(inv_induced[i, j] * d_induced[i, j] for i in range(3) for j in range(3))
                              / 2 * mean + d_mean)
        momentum = (inv_induced * extrinsic * inv_induced - mean * inv_induced)
        pi_dgamma = root * sum(momentum[i, j] * d_induced[i, j] for i in range(3) for j in range(3))
        corner = self.volume * (n_up[0] * dn_up[1] - n_up[1] * dn_up[0])
        on_cap = {w: H}
        ell_lo = sp.Matrix([-1, 0, 0, 0])
        minus_n_ell = -(n_up.T * ell_lo)[0]
        d_minus_n_ell = -(dn_up.T * ell_lo)[0]
        mu = AREA * v**2
        d_mu = mu * (h[2, 2] / g[2, 2] + h[3, 3] / g[3, 3]) / 2
        return {
            "theta": (self.theta_v12 + slope * self.theta_w12).subs(on_cap),
            "delta_root_K": d_root_mean.subs(on_cap),
            "pi_delta_gamma": pi_dgamma.subs(on_cap),
            "corner": corner,                      # function of (w, v); evaluate on the cap after differentiating
            "corner_on_cap": corner.subs(on_cap),
            "normal": n_up, "generator": gi * ell_lo,
            "minus_n_ell": minus_n_ell, "delta_log_minus_n_ell": d_minus_n_ell / minus_n_ell,
            "mu": mu, "delta_mu": d_mu,
        }


def at_rim(expression, rim):
    """Evaluate a field on the rim w = 0, v = b of the joint hypersurface (H(b) = 0)."""
    return cap_slope(expression).subs(w, 0).subs(v, rim)


# --------------------------------------------------------------------------- integrated two-forms
# A concrete three-parameter vacuum family (A, a, c): z = a log v + c, L = (a^2/4) log v, L(1) = 0. The cap
# is w = tau (b - v) near its rim, with tau > 0 a cap-tilt parameter at the rim.
area_p, shear_p, offset_p, tilt_p = sp.symbols("A a c tau", positive=True)
PARAMS = (area_p, shear_p, offset_p, tilt_p)


def log_family_fields():
    """z = a log v + c and L = (a^2/4) log v, a vacuum member of the Rosen family with L(1) = 0."""
    shape = shear_p * sp.log(v) + offset_p
    log_lapse = shear_p**2 / 4 * sp.log(v)
    assert sp.simplify(log_lapse.diff(v) - v * shape.diff(v)**2 / 4) == 0
    return shape, log_lapse


def on_log_family(expression, parameter):
    """Evaluate a density of the generic family on the log family, with the variation d/ds -> d/d parameter."""
    shape, log_lapse = log_family_fields()
    concrete = {Z: shape, L: log_lapse, AREA: area_p}
    expression = expression.doit()
    replacements = {}
    for derivative in expression.atoms(sp.Derivative):
        value = concrete[derivative.expr]
        for variable, count in derivative.variable_count:
            value = value.diff(parameter if variable == s else variable, count)
        replacements[derivative] = value
    return expression.xreplace(replacements).xreplace(concrete)


def log_family_radiative_density():
    """16 pi G E_{v12} of (A.9) for the log family, from the engine's sheet split at h = d_s g on w = 0."""
    radiative = JointGeometry(dynamical=False).sheet_split()["E"].subs(w, 0)
    return {p: sp.expand(on_log_family(radiative, p)) for p in PARAMS}


def log_family_density():
    """16 pi G theta_{v12} for the log family, by direct substitution in the Audit 05 sheet density."""
    shape, log_lapse = log_family_fields()
    return {
        p: area_p * v**2 * (log_lapse.diff(p).diff(v) - 2 * log_lapse.diff(p) / v
                            + shape.diff(v) * shape.diff(p)) + 2 * v * sp.diff(area_p, p)
        for p in PARAMS
    }, log_lapse


def exterior_derivative(form):
    """d of a parameter-space one-form {p: component} as {(p, q): component}."""
    keys = list(form)
    return {(keys[i], keys[j]): sp.simplify(sp.diff(form[keys[j]], keys[i]) - sp.diff(form[keys[i]], keys[j]))
            for i in range(len(keys)) for j in range(i + 1, len(keys))}


def pulled_back_potentials(rim, inner=sp.Rational(1, 8)):
    """Theta_N = int_b^1 theta and Theta_Sigma = int_{v0}^b theta with b = rim(params), v0 and v = 1 held fixed.

    In this w-independent chart theta_{w12} = 0 identically, so the cap integrand is theta_{v12} for every
    cap profile; the moving limit is the only place the embedding enters.
    """
    density, _ = log_family_density()
    sheet = {p: sp.integrate(sp.expand(density[p]), (v, rim, 1)) for p in PARAMS}
    cap = {p: sp.integrate(sp.expand(density[p]), (v, inner, rim)) for p in PARAMS}
    return sheet, cap


def rim_boost_and_area(rim, tilt=tilt_p):
    """log(-n_C.l) and mu_C at the rim v = b of the cap w = tau (b - v).

    -n.l = sqrt(tau/(2 F(b))) and mu_C = A b^2 (A.17c). rim and tilt may be functions of the parameters
    (a rim law, or a field-dependent cap tilt).
    """
    _, log_lapse = log_family_fields()
    log_boost = sp.log(tilt / 2) / 2 - log_lapse.subs(v, rim) / 2
    return log_boost, area_p * rim**2


def rim_pair(rim, tilt=tilt_p):
    """16 pi G times the A.18 contribution -(1/8 pi G) d log(-n.l) ^ d mu_C to Omega, at the rim v = b.

    This is d(C_Sigma - b_N) at the rim for any embedding; it vanishes iff d log(-n.l) ^ d mu_C = 0.
    """
    log_boost, mu = rim_boost_and_area(rim, tilt)
    d_boost = {p: sp.diff(log_boost, p) for p in PARAMS}
    d_mu = {p: sp.diff(mu, p) for p in PARAMS}
    keys = PARAMS
    return {(keys[i], keys[j]): sp.simplify(-2 * (d_boost[keys[i]] * d_mu[keys[j]] - d_boost[keys[j]] * d_mu[keys[i]]))
            for i in range(len(keys)) for j in range(i + 1, len(keys))}
