"""Probe 3: finite-mode first-order constraint algebra and Dirac brackets (Secs. 3.1-3.3, 3.6; App. A).

Conventions. A first-order Lagrangian Theta_i(x) dx^i - H gives primary constraints phi_i = p_i - Theta_i with
{x^i, p_j} = delta^i_j, so M_ij = {phi_i, phi_j} = d_i Theta_j - d_j Theta_i = Omega_ij. With Theta = p dq this
yields {q, p} = +1, the sign used by Audits 08 and 16 and by (A.36). The Dirac bracket of second-class
constraints C_a is {f, g}_D = {f, g} - {f, C_a} (M^-1)^{ab} {C_b, g}; with A_{za} = {z, C_a} the coordinate
bracket matrix is D = Pi + A M^-1 A^T. 16*pi*G_N = 1 throughout.

Sector A (ultralocal): one spatial point of a slice, B_{IJ} = (1/2) eps_{IJKL} e^K ^ e^L (3.4) and
theta_M = B_{IJ} ^ delta omega^{IJ} (3.34). The improvement d alpha has no ultralocal component.
Sector B (corner + radiative): corner pairs (K_+, Gamma_R), (K_-, Gamma_L) with oriented potential
K_+ dGamma_R - K_- dGamma_L as in (3.63)-(3.64), coupled to piecewise-linear radiative modes through
K_+ (alpha - 2 dJ) as in (3.42a), with alpha = (1/2) int v^2 z' dz dv and J = (1/8) int v (1 - v^2) z'^2 dv,
i.e. (3.42c,d) for one polarization. Upsilon (3.44) is not modelled.
"""

from itertools import combinations

import sympy as sp
from sympy.polys.matrices import DomainMatrix

ETA = sp.diag(-1, 1, 1, 1)
PAIRS = tuple(combinations(range(4), 2))


# --------------------------------------------------------------------------------------- Sector A
class Ultralocal:
    """e^I_a (12), omega^{IJ}_c (18) and conjugate momenta; Theta = P(e) . d omega with P = eps^{abc} B_{IJ ab}."""

    def __init__(self):
        self.tetrad = sp.Matrix(4, 3, lambda i, a: sp.Symbol(f"e{i}{a + 1}", real=True))
        self.e_vars = list(self.tetrad)
        self.w_keys = [(ij, c) for ij in PAIRS for c in range(3)]
        self.w_vars = [sp.Symbol(f"w{ij[0]}{ij[1]}_{c + 1}", real=True) for ij, c in self.w_keys]
        self.pi_vars = [sp.Symbol(f"pi{ij[0]}{ij[1]}_{c + 1}", real=True) for ij, c in self.w_keys]
        self.pe_vars = [sp.Symbol(f"pe{k}", real=True) for k in range(12)]
        e = self.tetrad

        def bivector(ij, a, b):
            i, j = ij
            return sum(sp.LeviCivita(i, j, k, m) * e[k, a] * e[m, b] for k in range(4) for m in range(4))

        self.momentum = sp.Matrix([
            sp.expand(sum(sp.LeviCivita(a, b, c) * bivector(ij, a, b) for a in range(3) for b in range(3)))
            for ij, c in self.w_keys
        ])
        self.jacobian = self.momentum.jacobian(self.e_vars)          # J = dP/de, 18 x 12

    def simplicity(self):
        """S^{ab} = eps^{IJKL} pi^a_{IJ} pi^b_{KL} (eps^{0123} = -1), the slice form of (3.3); 6 components."""
        pi = dict(zip(self.w_keys, self.pi_vars))
        out = []
        for a in range(3):
            for b in range(a, 3):
                out.append(sp.expand(sum(-4 * sp.LeviCivita(*ij, *kl) * pi[ij, a] * pi[kl, b]
                                         for ij in PAIRS for kl in PAIRS)))
        return out

    def on_momentum(self, expression):
        return expression.subs(dict(zip(self.pi_vars, self.momentum)))

    def presymplectic(self, point):
        """Omega = M on configuration space (e, omega) at a tetrad, 30 x 30."""
        j0 = self.jacobian.subs(point)
        omega = sp.zeros(30, 30)
        omega[:12, 12:] = j0.T
        omega[12:, :12] = -j0
        return omega

    def coordinates(self):
        return self.e_vars + self.w_vars + self.pe_vars + self.pi_vars

    def second_class(self):
        """p_e (12) and Phi = J^T (pi - P(e)) (12)."""
        residual = sp.Matrix(self.pi_vars) - self.momentum
        return list(self.pe_vars) + list(self.jacobian.T * residual)

    def first_class_simplicity(self):
        """Linearised simplicity S_k = (dS_k/dpi)|_{pi=P(e)} . (pi - P(e))."""
        gradients = sp.Matrix([[sp.diff(s_, p) for p in self.pi_vars] for s_ in self.simplicity()])
        gradients = self.on_momentum(gradients)
        residual = sp.Matrix(self.pi_vars) - self.momentum
        return list(gradients * residual), gradients


def canonical_poisson(n_config):
    pi = sp.zeros(2 * n_config)
    pi[:n_config, n_config:] = sp.eye(n_config)
    pi[n_config:, :n_config] = -sp.eye(n_config)
    return pi


def gradient_rows(functions, coordinates):
    return sp.Matrix([[sp.diff(f, q) for q in coordinates] for f in functions])


def dirac_at(constraints, coordinates, poisson, point):
    """Exact Dirac data at a rational point: M, D and dD/dz_l (list over l)."""
    grad = gradient_rows(constraints, coordinates)
    a_sym = poisson * grad.T
    m_sym = grad * poisson * grad.T
    m0, a0 = m_sym.subs(point), a_sym.subs(point)
    m_inv = m0.inv()
    d0 = poisson + a0 * m_inv * a0.T
    derivatives = []
    for q in coordinates:
        da, dm = a_sym.diff(q).subs(point), m_sym.diff(q).subs(point)
        first = da * m_inv * a0.T
        # (M^-1)^T = -M^-1 for antisymmetric M, so d(A M^-1 A^T) = dA M^-1 A^T - A M^-1 dM M^-1 A^T - (dA M^-1 A^T)^T.
        derivatives.append(first - a0 * m_inv * dm * m_inv * a0.T - first.T)
    return {"M": m0, "D": d0, "dD": derivatives, "grad": grad.subs(point)}


def jacobiator_vanishes(bracket, derivatives):
    """All J_abc = sum_l (D_al d_l D_bc + cyclic) vanish, computed in exact rational arithmetic."""
    n = bracket.shape[0]
    stacked = sp.Matrix.vstack(*[d.reshape(1, n * n) for d in derivatives])
    product = (DomainMatrix.from_Matrix(bracket).convert_to(sp.QQ)
               * DomainMatrix.from_Matrix(stacked).convert_to(sp.QQ)).to_Matrix()
    return all(product[a, b * n + c] + product[b, c * n + a] + product[c, a * n + b] == 0
               for a in range(n) for b in range(n) for c in range(n))


def rational_tetrads():
    """Deterministic rational coframes on a spacelike, a null and a timelike slice."""
    half, third, quarter, fifth = (sp.Rational(1, k) for k in (2, 3, 4, 5))
    return {
        "spacelike": [[third, -quarter, fifth], [2, third, 0], [half, 3, -third], [0, quarter, 5 * half]],
        "null": [[1, 0, 0], [1, 0, 0], [0, 2, third], [0, fifth, 3]],
        "timelike": [[2, 0, 0], [1, 0, 0], [0, 2, third], [0, fifth, 3]],
    }


def leading_minors(matrix):
    return [matrix[:k, :k].det() for k in range(1, matrix.shape[0] + 1)]


# --------------------------------------------------------------------------------------- Sector B
def finite_element_alpha(nodes):
    """a_jk with alpha = sum_jk a_jk z_j dz_k = (1/2) int v^2 z' dz dv for hat functions on the nodes."""
    v = sp.Symbol("v", positive=True)
    n = len(nodes)
    a = sp.zeros(n, n)
    for e in range(n - 1):
        v0, v1 = nodes[e], nodes[e + 1]
        hats = {e: (v1 - v) / (v1 - v0), e + 1: (v - v0) / (v1 - v0)}
        for j, phi_j in hats.items():
            for k, phi_k in hats.items():
                a[j, k] += sp.integrate(v**2 * phi_j.diff(v) * phi_k, (v, v0, v1)) / 2
    return a


def finite_element_j(nodes):
    """j_jk with J = sum_jk j_jk z_j z_k = (1/8) int v (1 - v^2) z'^2 dv for hat functions on the nodes."""
    v = sp.Symbol("v", positive=True)
    n = len(nodes)
    j = sp.zeros(n, n)
    for e in range(n - 1):
        v0, v1 = nodes[e], nodes[e + 1]
        hats = {e: (v1 - v) / (v1 - v0), e + 1: (v - v0) / (v1 - v0)}
        for a, phi_a in hats.items():
            for b, phi_b in hats.items():
                j[a, b] += sp.integrate(v * (1 - v**2) * phi_a.diff(v) * phi_b.diff(v), (v, v0, v1)) / 8
    return j


def uniform_nodes(count, rim=sp.Rational(1, 4)):
    return [rim + (1 - rim) * sp.Rational(i, count - 1) for i in range(count)]


class CornerSystem:
    """x = (K_+, K_-, Gamma_R, Gamma_L, z_0..z_{n-1}); Theta = K_+ dGamma_R - K_- dGamma_L + K_+ (alpha - 2 dJ)."""

    def __init__(self, count):
        self.nodes = uniform_nodes(count)
        self.alpha_matrix = finite_element_alpha(self.nodes)
        self.k_plus, self.k_minus = sp.symbols("K_p K_m", positive=True)
        self.gamma_r, self.gamma_l = sp.symbols("Gamma_R Gamma_L", real=True)
        self.modes = list(sp.symbols(f"z0:{count}", real=True))
        self.config = [self.k_plus, self.k_minus, self.gamma_r, self.gamma_l, *self.modes]
        modes = sp.Matrix(self.modes)
        self.shear_j = sp.expand((modes.T * finite_element_j(self.nodes) * modes)[0])
        theta = {q: sp.S.Zero for q in self.config}
        theta[self.gamma_r] += self.k_plus
        theta[self.gamma_l] -= self.k_minus
        for j, zj in enumerate(self.modes):
            for k, zk in enumerate(self.modes):
                theta[zk] += self.k_plus * self.alpha_matrix[j, k] * zj
        for zk in self.modes:
            theta[zk] -= 2 * self.k_plus * sp.diff(self.shear_j, zk)
        self.theta = theta
        self.momenta = list(sp.symbols(f"p0:{len(self.config)}", real=True))
        self.coordinates = self.config + self.momenta
        self.poisson = canonical_poisson(len(self.config))

    def omega(self):
        x, th = self.config, self.theta
        return sp.Matrix(len(x), len(x), lambda i, j: sp.diff(th[x[j]], x[i]) - sp.diff(th[x[i]], x[j]))

    def radiative_block(self):
        return self.alpha_matrix - self.alpha_matrix.T

    def primaries(self):
        return [p - self.theta[q] for q, p in zip(self.config, self.momenta)]

    def bracket(self, f, g):
        gf = sp.Matrix([sp.diff(f, q) for q in self.coordinates])
        gg = sp.Matrix([sp.diff(g, q) for q in self.coordinates])
        return (gf.T * self.poisson * gg)[0]

    def constraint_matrix(self, constraints):
        return sp.Matrix(len(constraints), len(constraints),
                         lambda i, j: sp.simplify(self.bracket(constraints[i], constraints[j])))

    def dirac_matrix(self, constraints):
        """Symbolic D = Pi + A M^-1 A^T on all coordinates."""
        grad = gradient_rows(constraints, self.coordinates)
        a = self.poisson * grad.T
        m = grad * self.poisson * grad.T
        return (self.poisson + a * m.inv() * a.T).applyfunc(sp.simplify), m, grad

    def relative_boost(self):
        """The physical relative boost gamma = Gamma_R - Gamma_L of (3.63)-(3.64), K and Delta K."""
        return self.gamma_r - self.gamma_l, (self.k_plus + self.k_minus) / 2, self.k_plus - self.k_minus

    def shifted_boost(self):
        """tilde gamma = gamma - 2J: K_+ (dGamma_R - 2 dJ) = K_+ d(Gamma_R - 2J), so tilde gamma is the coordinate
        conjugate to K once the -2 K dJ term of (3.42a) is absorbed."""
        return self.relative_boost()[0] - 2 * self.shear_j
