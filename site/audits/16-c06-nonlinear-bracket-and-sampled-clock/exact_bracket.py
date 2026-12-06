"""Audit 16 (C06 / T01), Part I.1: the exact nonlinear null-cone bracket Omega = iota^* dTheta.

arXiv:2611.34924v1 (V. Chandrasekaran), Eqs. (3.42a-c), (3.45), (4.21a-c), (4.22), (A.13)-(A.15).

Audit 08 quantised the SL(2,R)/SO(2) clock on the LINEARISED form Omega_0 and sized the dropped first-order
cross bracket {z^1, z^2}.  Here the exact form is derived and inverted:

  * Symbolic.  From q_bar(z) (4.21a): det = 1, g = diag(1, e^{2 z^1}) (4.21c), curvature -1, Christoffels;
    alpha = (1/4) int v^2 (d_v q)^{AB} dq_AB dv = (1/2) int v^2 g(zdot, dz) dv (3.42c); Omega = d alpha has the
    covariant integrand v^2 [g(nabla_v d1 z, d2 z) - (1 <-> 2)] of (A.14)/(A.15) POINTWISE in v (no integration by
    parts needed); with Y = v dz it equals g(nabla_v Y1, Y2) - (1 <-> 2); in a frame E_a parallel along z(v)
    (rotation angle theta' = -e^{z^1} zdot^2, holonomy = minus the enclosed hyperbolic area) the 1-forms
    eta^a = v E^a(dz) carry Omega to the FLAT chiral form 2 kappa int eta1' . eta2.
  * Closed-form exact bracket (fixed ends x(eps) = x(1) = 0, Eq. D.42 as in Audit 08).  Sign convention: Omega = d alpha
    with alpha = p dz (Theta = p dq), so Pi = +Omega^{-1} and {Q, P} = +1 in any Darboux chart.  A smearing
    dF = int f~_a eta^a du has a Hamiltonian vector field iff its frame components are mean-zero, int f~_a du = 0
    (both ends fixed); a point field z^a(v) (f~ ~ delta) is NOT admissible.  On admissible smearings
    {F, H} = -(1/(4 kappa)) int int f~_a(u) h~_a(u') sgn(u - u') du du' = -(1/(2 kappa)) int du f~_a(u) int_0^u h~_a,
    i.e. the kernel {z^a(v), z^b(v')} = -(4 kappa v v')^{-1} sgn(v - v') [E_c(v) (x) E_c(v')]^{ab}, defined modulo
    terms A(v) + B(v') that vanish on admissible pairs.  This is the H^2 specialisation of Chandrasekaran's
    parallel-propagator kernel (A.36): coefficient -sgn(v - w)/(2 K vw) with K = rho_S^2/(8 pi G) = 2 kappa; his k_d
    (fixed by the cut/corner terms of (A.14)) is the boundary completion this fixed-end truncation omits.  With
    sum_c E_c^1 E_c'^2 = e^{-z^1(v')} sin(theta(v') - theta(v)) the exact cross bracket is a bounded sine of the
    holonomy angle times e^{-z^1}, not the linear growth of the first-order term.
  * Galerkin numerics (Audit 08's sine basis, x = v z): the exact 1-form is integrated, Omega(c) = d alpha(c) is
    assembled analytically, Pi(c) = +Omega(c)^{-1}; the Jacobi identity holds (finite differences of Pi only) and
    FAILS when the cross term is dropped; the Galerkin bracket converges, with its sign, to the (A.36) kernel and to
    the closed form, while the linear Pi_0 misses it by O(1) on an O(1) base loop.  Jacobi is blind to Pi -> -Pi, so
    the sign is pinned separately by a canonical pair and by (A.36).
"""

from __future__ import annotations

import math

import numpy as np
import sympy as sp

# ---------------------------------------------------------------------------
# A. Symbolic structure of Theta and Omega
# ---------------------------------------------------------------------------


def qbar(z1, z2):
    """Eq. (4.21a)."""
    return sp.Matrix([[sp.exp(z1), sp.exp(z1) * z2], [sp.exp(z1) * z2, sp.exp(-z1) + sp.exp(z1) * z2**2]])


def symbolic_target_and_omega() -> dict:
    """SymPy checks of the exact pre-symplectic structure along one generator (unit prefactor rho_S^2/(16 pi G)).

    Variations are generic functions d1z^a(v), d2z^a(v) of v; Omega(d1, d2) = d1[alpha(d2)] - d2[alpha(d1)] is
    computed literally from the alpha integrand and compared with the covariant (A.14) integrand."""
    v = sp.symbols("v", positive=True)
    Z1, Z2 = sp.Function("z1")(v), sp.Function("z2")(v)
    s1, s2 = sp.symbols("s1 s2", real=True)
    q = qbar(s1, s2)
    det_ok = sp.simplify(q.det() - 1) == 0
    qi = q.inv()
    a1, a2, b1, b2 = sp.symbols("a1 a2 b1 b2", real=True)
    dq = lambda x1, x2: q.diff(s1) * x1 + q.diff(s2) * x2  # noqa: E731
    pairing = sp.simplify(sp.Rational(1, 2) * (qi * dq(a1, a2) * qi * dq(b1, b2)).trace())
    metric_ok = sp.simplify(pairing - (a1 * b1 + sp.exp(2 * s1) * a2 * b2)) == 0
    g = sp.diag(1, sp.exp(2 * s1))
    coords = [s1, s2]
    ginv = g.inv()
    Gam = [[[sp.simplify(sum(ginv[a, d] * (sp.diff(g[d, b], coords[c]) + sp.diff(g[d, c], coords[b])
                                         - sp.diff(g[b, c], coords[d])) for d in range(2)) / 2)
             for c in range(2)] for b in range(2)] for a in range(2)]
    gauss_k = sp.simplify(-sp.diff(sp.exp(s1), s1, 2) / sp.exp(s1))
    # alpha integrand (3.42c): (1/4) (d_v q)^{AB} d q_AB with d_v q = dq(zdot)
    zd1, zd2 = sp.symbols("zd1 zd2", real=True)
    alpha_int = sp.simplify(sp.Rational(1, 4) * (qi * dq(zd1, zd2) * qi * dq(a1, a2)).trace())
    alpha_ok = sp.simplify(alpha_int - sp.Rational(1, 2) * (zd1 * a1 + sp.exp(2 * s1) * zd2 * a2)) == 0
    # Omega integrand from d(alpha) with function-valued variations
    D1 = [sp.Function("d1z1")(v), sp.Function("d1z2")(v)]
    D2 = [sp.Function("d2z1")(v), sp.Function("d2z2")(v)]
    Zs = [Z1, Z2]
    gZ = g.subs({s1: Z1, s2: Z2})
    eps_ = sp.symbols("eps_")

    def alpha_of(var):  # integrand v^2 g(zdot, var) (times 1/2 dropped consistently below)
        return v**2 * sum(gZ[a, b] * sp.diff(Zs[a], v) * var[b] for a in range(2) for b in range(2))

    def vary(expr, var):
        rep = {Zs[a]: Zs[a] + eps_ * var[a] for a in range(2)}
        return sp.diff(expr.subs(rep), eps_).subs(eps_, 0)

    omega_lit = sp.expand(vary(alpha_of(D2), D1) - vary(alpha_of(D1), D2))

    def cov_deriv(var):
        GZ = [[[Gam[a][b][c].subs({s1: Z1, s2: Z2}) for c in range(2)] for b in range(2)] for a in range(2)]
        return [sp.diff(var[a], v) + sum(GZ[a][b][c] * sp.diff(Zs[b], v) * var[c] for b in range(2) for c in range(2))
                for a in range(2)]

    def gdot(x, y):
        return sum(gZ[a, b] * x[a] * y[b] for a in range(2) for b in range(2))

    omega_cov = sp.expand(v**2 * (gdot(cov_deriv(D1), D2) - gdot(cov_deriv(D2), D1)))
    a14_ok = sp.simplify(omega_lit - omega_cov) == 0
    # explicit component form, cross term coefficient 2 e^{2 z1} zdot^2 on dz1 ^ dz2
    comp = v**2 * (
        sp.diff(D1[0], v) * D2[0] - sp.diff(D2[0], v) * D1[0]
        + sp.exp(2 * Z1) * (sp.diff(D1[1], v) * D2[1] - sp.diff(D2[1], v) * D1[1])
        + 2 * sp.exp(2 * Z1) * sp.diff(Z2, v) * (D1[0] * D2[1] - D2[0] * D1[1])
    )
    comp_ok = sp.simplify(omega_lit - sp.expand(comp)) == 0
    # Y = v dz: v^2 [g(nabla d1, d2) - (1<->2)] = g(nabla Y1, Y2) - (1<->2)
    Y1 = [v * D1[a] for a in range(2)]
    Y2 = [v * D2[a] for a in range(2)]
    y_ok = sp.simplify(omega_cov - sp.expand(gdot(cov_deriv(Y1), Y2) - gdot(cov_deriv(Y2), Y1))) == 0
    # parallel frame: e1 = d_1, e2 = e^{-z1} d_2; E1 = cos th e1 + sin th e2, E2 = -sin th e1 + cos th e2
    th = sp.Function("theta")(v)
    E1 = [sp.cos(th), sp.exp(-Z1) * sp.sin(th)]
    E2 = [-sp.sin(th), sp.exp(-Z1) * sp.cos(th)]
    rule = {sp.diff(th, v): -sp.exp(Z1) * sp.diff(Z2, v)}
    par_ok = all(sp.simplify(sp.expand(c.subs(rule))) == 0 for E in (E1, E2) for c in cov_deriv(E))
    orth_ok = (sp.simplify(gdot(E1, E1) - 1) == 0 and sp.simplify(gdot(E2, E2) - 1) == 0
               and sp.simplify(gdot(E1, E2)) == 0)
    # bracket kernel factors sum_c E_c^a(v) E_c^b(v') for two parameter values
    t1, t2, w1, w2 = sp.symbols("theta1 theta2 w1 w2", real=True)
    Ea = [[sp.cos(t1), sp.exp(-w1) * sp.sin(t1)], [-sp.sin(t1), sp.exp(-w1) * sp.cos(t1)]]
    Eb = [[sp.cos(t2), sp.exp(-w2) * sp.sin(t2)], [-sp.sin(t2), sp.exp(-w2) * sp.cos(t2)]]
    K = [[sp.simplify(sp.trigsimp(sum(Ea[c][a] * Eb[c][b] for c in range(2)))) for b in range(2)] for a in range(2)]
    kern_ok = (sp.simplify(K[0][0] - sp.cos(t1 - t2)) == 0
               and sp.simplify(K[0][1] - sp.exp(-w2) * sp.sin(t2 - t1)) == 0
               and sp.simplify(K[1][0] - sp.exp(-w1) * sp.sin(t1 - t2)) == 0
               and sp.simplify(K[1][1] - sp.exp(-w1 - w2) * sp.cos(t1 - t2)) == 0)
    # holonomy: d(e^{z1} dz2) = e^{z1} dz1 ^ dz2 = sqrt(det g) dz1 ^ dz2 (Stokes => Delta theta = -signed area)
    stokes_ok = sp.simplify(sp.diff(sp.exp(s1), s1) - sp.sqrt(g.det())) == 0
    return {
        "det_q_is_1": det_ok,
        "metric_4_21c": metric_ok,
        "gaussian_curvature": gauss_k,
        "christoffel_1_22": Gam[0][1][1],
        "christoffel_2_12": Gam[1][0][1],
        "alpha_integrand_3_42c": alpha_ok,
        "d_alpha_equals_A14_covariant": a14_ok,
        "component_form_with_cross_term": comp_ok,
        "Y_equals_v_dz_identity": y_ok,
        "parallel_frame_theta_prime": par_ok,
        "frame_orthonormal": orth_ok,
        "bracket_kernel_factors": kern_ok,
        "holonomy_stokes_density": stokes_ok,
    }


def poisson_from_omega(omega: np.ndarray) -> np.ndarray:
    """Poisson tensor of a nondegenerate Omega_ij = (d alpha)(d_i, d_j): Pi = +Omega^{-1}, antisymmetrised.  With
    alpha = p dq, Omega = dp ^ dq and {q, p} = Pi^{qp} = +1 (Hamilton's q' = dH/dp); this is the sign of
    Chandrasekaran (A.34)-(A.36).  (Audit 08 used -Omega^{-1}; see PROOF.md.)"""
    p = np.linalg.inv(omega)
    return 0.5 * (p - p.T)


def canonical_pair_bracket() -> float:
    """{q, p} for alpha = p dq on R^2 (coordinates (q, p)): Omega = dp ^ dq = [[0, -1], [1, 0]]."""
    return float(poisson_from_omega(np.array([[0.0, -1.0], [1.0, 0.0]]))[0, 1])


# ---------------------------------------------------------------------------
# B. Galerkin truncation of the EXACT alpha (Audit 08 basis: x = v z = sum c_n sqrt2 sin(n pi u))
# ---------------------------------------------------------------------------


class ExactGalerkin:
    """M sine modes per component on u in [0, 1], v = eps + (1 - eps) u, z^a(v) = sum_n F_n(v) c^a_n with
    F_n = sqrt(2) sin(n pi u)/v.  alpha = kappa int v^2 g_ab(z) zdot^a dz^b dv (Audit 08 normalisation: its
    Omega_0 = 2 kappa T is the c = 0 value).  Omega(c) blocks (ordering c^1_1..c^1_M, c^2_1..c^2_M):
      O11 = kappa int v^2 (F_m' F_n - F_n' F_m),  O22 = kappa int v^2 e^{2 z^1} (F_m' F_n - F_n' F_m),
      O12 = 2 kappa int v^2 e^{2 z^1} zdot^2 F_m F_n = -O21^T   (the cross term),
    and Pi(c) = +Omega(c)^{-1} (poisson_from_omega; Audit 08 used the opposite sign)."""

    def __init__(self, m_modes: int, kappa: float = 1.0, eps: float = 0.1, nodes: int | None = None):
        if m_modes % 2:
            raise ValueError("M must be even")
        self.m, self.kappa, self.eps = m_modes, kappa, eps
        nodes = nodes or (4 * m_modes + 96)
        x, w = np.polynomial.legendre.leggauss(nodes)
        self.u = (x + 1) / 2
        self.wu = w / 2
        self.v = eps + (1 - eps) * self.u
        self.dv = (1 - eps) * self.wu
        n = np.arange(1, m_modes + 1, dtype=float)
        self.n = n
        phi = math.sqrt(2) * np.sin(np.pi * np.outer(self.u, n))
        dphi = math.sqrt(2) * np.pi * n * np.cos(np.pi * np.outer(self.u, n)) / (1 - eps)
        self.F = phi / self.v[:, None]
        self.dF = dphi / self.v[:, None] - phi / self.v[:, None] ** 2

    def fields(self, c: np.ndarray):
        c1, c2 = c[: self.m], c[self.m:]
        return self.F @ c1, self.F @ c2, self.dF @ c1, self.dF @ c2

    def omega(self, c: np.ndarray, drop_cross: bool = False) -> np.ndarray:
        z1, _, _, zd2 = self.fields(c)
        k = self.kappa
        wv2 = self.dv * self.v**2
        anti = (self.dF.T * wv2) @ self.F
        o11 = k * (anti - anti.T)
        e2 = np.exp(2 * z1)
        anti2 = (self.dF.T * (wv2 * e2)) @ self.F
        o22 = k * (anti2 - anti2.T)
        o12 = np.zeros_like(o11) if drop_cross else 2 * k * (self.F.T * (wv2 * e2 * zd2)) @ self.F
        return np.block([[o11, o12], [-o12.T, o22]])

    def poisson(self, c: np.ndarray, drop_cross: bool = False) -> np.ndarray:
        return poisson_from_omega(self.omega(c, drop_cross))

    def omega_first_order(self, c: np.ndarray) -> np.ndarray:
        """Audit 08 Section G: Omega_1(c) = 2 kappa int v^2 (z1 dzdot2 ^ dz2 + zdot2 dz1 ^ dz2) dv."""
        z1, _, _, zd2 = self.fields(c)
        wv2 = self.dv * self.v**2
        k = self.kappa
        anti = 2 * k * (self.dF.T * (wv2 * z1)) @ self.F
        o22 = anti - anti.T
        o12 = 2 * k * (self.F.T * (wv2 * zd2)) @ self.F
        z = np.zeros_like(o22)
        return np.block([[z, o12], [-o12.T, o22]])


def jacobiator(model: ExactGalerkin, c: np.ndarray, drop_cross: bool = False, h: float = 1e-5) -> dict:
    """max |Pi^{il} d_l Pi^{jk} + cyclic| from central differences of Pi(c) ONLY, relative to the largest single
    term max |Pi^{il} d_l Pi^{jk}|."""
    dim = len(c)
    P = model.poisson(c, drop_cross)
    dP = np.empty((dim, dim, dim))
    for l in range(dim):
        e = np.zeros(dim)
        e[l] = h
        dP[l] = (model.poisson(c + e, drop_cross) - model.poisson(c - e, drop_cross)) / (2 * h)
    T = np.einsum("il,ljk->ijk", P, dP)
    J = T + np.transpose(T, (1, 2, 0)) + np.transpose(T, (2, 0, 1))
    return {"max_jacobiator": float(np.abs(J).max()), "max_term": float(np.abs(T).max()),
            "relative": float(np.abs(J).max() / np.abs(T).max())}


def demo_loop_coefficients(m_modes: int, amp: float = 1.0) -> np.ndarray:
    """Fixed O(1) base curve with x(eps) = x(1) = 0 (so z traces a closed loop through the origin of H^2)."""
    c = np.zeros(2 * m_modes)
    c[0], c[1], c[2] = 0.45 * amp, 0.25 * amp, -0.1 * amp
    c[m_modes + 0], c[m_modes + 1], c[m_modes + 2] = 0.2 * amp, -0.6 * amp, 0.15 * amp
    return c


def parallel_angle(model: ExactGalerkin, c: np.ndarray, u_eval: np.ndarray, sub: int = 64) -> np.ndarray:
    """theta(u) = -int_eps^{v(u)} e^{z^1} zdot^2 dv (rotation of the parallel frame), by Gauss-Legendre on [0, u]."""
    m = model.m
    xs, ws = np.polynomial.legendre.leggauss(sub)
    out = np.empty(len(u_eval))
    for i, ue in enumerate(u_eval):
        uu = ue * (xs + 1) / 2
        vv = model.eps + (1 - model.eps) * uu
        nn = model.n
        phi = math.sqrt(2) * np.sin(np.pi * np.outer(uu, nn))
        dphi = math.sqrt(2) * np.pi * nn * np.cos(np.pi * np.outer(uu, nn)) / (1 - model.eps)
        F = phi / vv[:, None]
        dF = dphi / vv[:, None] - phi / vv[:, None] ** 2
        z1 = F @ c[:m]
        zd2 = dF @ c[m:]
        out[i] = -np.sum(ws * ue / 2 * (1 - model.eps) * np.exp(z1) * zd2)
    return out


def sgn_kernel_pairing(f, h, nodes: int = 48) -> float:
    """int int f(u) . h(u') sgn(u - u') du du' over [0, 1]^2, split at the diagonal (Duffy map u' = u t on each
    triangle, Gauss-Legendre), for callables f, h: u -> (2, len(u)) arrays.  Independent of the int_0^u form."""
    x, w = np.polynomial.legendre.leggauss(nodes)
    t, wt = (x + 1) / 2, w / 2
    U, T = np.meshgrid(t, t, indexing="ij")
    W = np.outer(wt, wt) * U
    lower = np.sum(W * np.sum(f(U.ravel()).reshape(2, *U.shape) * h((U * T).ravel()).reshape(2, *U.shape), axis=0))
    upper = np.sum(W * np.sum(h(U.ravel()).reshape(2, *U.shape) * f((U * T).ravel()).reshape(2, *U.shape), axis=0))
    return float(lower - upper)


def _smearing_f(u):
    u = np.asarray(u)
    return np.stack([np.cos(2 * np.pi * u), 0.5 * np.sin(2 * np.pi * u)])


def _smearing_h(u):
    u = np.asarray(u)
    return np.stack([np.sin(2 * np.pi * u) + 0.3 * np.sin(4 * np.pi * u), np.cos(4 * np.pi * u)])


def bracket_vs_closed_form(m_modes: int, amp: float = 1.0, kappa: float = 1.0, eps: float = 0.1) -> dict:
    """Frame-adapted mean-zero (admissible) smearings f~ = (cos 2pi u, 0.5 sin 2pi u),
    h~ = (sin 2pi u + 0.3 sin 4pi u, cos 4pi u): dF(dz) = int f~_a eta^a du with eta^a = v E^a(dz).  Exact Galerkin
    bracket dF^T Pi(c) dH against (i) the closed form -(1/(2 kappa)) int f~_a int_0^u h~_a (= +1/(8 pi kappa) here) and
    (ii) Chandrasekaran's (A.36) transport kernel -(1/(4 kappa)) sgn(u - u') delta_ab integrated directly; and the
    linear Pi_0 = Pi(0) on the same differentials."""
    mod = ExactGalerkin(m_modes, kappa, eps)
    c = demo_loop_coefficients(m_modes, amp)
    z1, z2, _, _ = mod.fields(c)
    th = parallel_angle(mod, c, mod.u)
    u, v = mod.u, mod.v
    ft, ht = _smearing_f(u), _smearing_h(u)
    # coframe E^1 = cos th dz1 + sin th e^{z1} dz2, E^2 = -sin th dz1 + cos th e^{z1} dz2
    cof = np.array([[np.cos(th), np.sin(th) * np.exp(z1)], [-np.sin(th), np.cos(th) * np.exp(z1)]])  # a, alpha, u

    def grad(sm):
        f_alpha = v * np.einsum("au,abu->bu", sm, cof)  # covector smearing per du
        return np.concatenate([(mod.wu * f_alpha[0]) @ mod.F, (mod.wu * f_alpha[1]) @ mod.F])

    dFv, dHv = grad(ft), grad(ht)
    exact = float(dFv @ mod.poisson(c) @ dHv)
    linear = float(dFv @ mod.poisson(np.zeros_like(c)) @ dHv)
    # closed form, analytic: int_0^u h~ for each component
    Hint = np.stack([
        (1 - np.cos(2 * np.pi * u)) / (2 * np.pi) + 0.3 * (1 - np.cos(4 * np.pi * u)) / (4 * np.pi),
        np.sin(4 * np.pi * u) / (4 * np.pi),
    ])
    closed = -float(np.sum(mod.wu * np.sum(ft * Hint, axis=0)) / (2 * kappa))
    a36 = -sgn_kernel_pairing(_smearing_f, _smearing_h) / (4 * kappa)
    return {"exact_galerkin": exact, "closed_form": closed, "a36_kernel": a36, "linear_omega0": linear,
            "frame_means": [float(np.sum(mod.wu * ft[a])) for a in range(2)]
            + [float(np.sum(mod.wu * ht[a])) for a in range(2)],
            "holonomy_angle": float(parallel_angle(mod, c, np.array([1.0]))[0]),
            "max_abs_z1": float(np.abs(z1).max()), "max_abs_z2": float(np.abs(z2).max())}


# ---------------------------------------------------------------------------
# C. Independent holonomy checks: Christoffel ODE transport and enclosed hyperbolic area
# ---------------------------------------------------------------------------


def _curve(model: ExactGalerkin, c: np.ndarray, u: np.ndarray):
    nn = model.n
    vv = model.eps + (1 - model.eps) * u
    phi = math.sqrt(2) * np.sin(np.pi * np.outer(u, nn))
    dphi = math.sqrt(2) * np.pi * nn * np.cos(np.pi * np.outer(u, nn)) / (1 - model.eps)
    F = phi / vv[:, None]
    dF = dphi / vv[:, None] - phi / vv[:, None] ** 2
    m = model.m
    return F @ c[:m], F @ c[m:], dF @ c[:m], dF @ c[m:]


def holonomy_three_ways(m_modes: int = 8, amp: float = 1.0, steps: int = 2000, grid: int = 361,
                        loop_points: int = 2001) -> dict:
    """(i) theta(1) from theta' = -e^{z1} zdot^2; (ii) RK4 transport of a vector with nabla_v V = 0 using the
    Christoffel symbols Gamma^1_22 = -e^{2z1}, Gamma^2_12 = 1, read off as the angle in the orthonormal frame
    (defined modulo 2 pi); (iii) minus the signed hyperbolic area int e^{z1} dz1 dz2 weighted by the winding number."""
    mod = ExactGalerkin(m_modes)
    c = demo_loop_coefficients(m_modes, amp)
    th = float(parallel_angle(mod, c, np.array([1.0]), sub=256)[0])
    hstep = 1.0 / steps
    uu = np.arange(2 * steps + 1) * hstep / 2
    z1, _, zd1, zd2 = _curve(mod, c, uu)
    dv = 1 - mod.eps

    def rhs(k, V):  # k indexes the half-step grid; dV^a/dv = -Gamma^a_bc zdot^b V^c
        return dv * np.array([np.exp(2 * z1[k]) * zd2[k] * V[1], -(zd1[k] * V[1] + zd2[k] * V[0])])

    V = np.array([1.0, 0.0])
    for i in range(steps):
        k0 = 2 * i
        k1 = rhs(k0, V)
        k2 = rhs(k0 + 1, V + hstep / 2 * k1)
        k3 = rhs(k0 + 1, V + hstep / 2 * k2)
        k4 = rhs(k0 + 2, V + hstep * k3)
        V = V + hstep / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    ode_angle = math.atan2(V[1], V[0])  # orthonormal components at z = 0: (V^1, e^{z1} V^2) = (V^1, V^2)
    us = np.linspace(0, 1, loop_points)
    z1c, z2c, _, _ = _curve(mod, c, us)
    g1 = np.linspace(z1c.min() - 0.05, z1c.max() + 0.05, grid)
    g2 = np.linspace(z2c.min() - 0.05, z2c.max() + 0.05, grid)
    P1, P2 = np.meshgrid(g1, g2, indexing="ij")
    wind = np.zeros_like(P1)
    for k in range(len(us) - 1):
        a1, a2 = z1c[k] - P1, z2c[k] - P2
        b1, b2 = z1c[k + 1] - P1, z2c[k + 1] - P2
        wind += np.arctan2(a1 * b2 - a2 * b1, a1 * b1 + a2 * b2)
    wind /= 2 * np.pi
    area = float(np.sum(np.exp(P1) * wind) * (g1[1] - g1[0]) * (g2[1] - g2[0]))
    return {"theta_formula": th, "theta_ode": ode_angle, "minus_signed_area": -area}


def wrap_angle(x: float) -> float:
    return (x + math.pi) % (2 * math.pi) - math.pi


def vacuum_kernel_statistics(m_modes: int, s_area: float, v1: float = 0.45, v2: float = 0.7, samples: int = 1500,
                             seed: int = 16, eps: float = 0.1) -> dict:
    """Field-dependent factors of the exact bracket kernel sampled in Audit 08's L2 vacuum (Gaussian with covariance
    (1/2)|Pi_0| per polarisation, kappa = s/(20 pi), fixed seed): the diagonal factor cos(theta(v2) - theta(v1)) and
    the cross factor e^{-z1(v2)} sin(theta(v2) - theta(v1)), against the first-order cross factor -(z2(v2) - z2(v1)).
    Zeroth order in hbar (classical functions on vacuum samples), like Audit 08 result 9b."""
    kappa = s_area / (20 * math.pi)
    mod = ExactGalerkin(m_modes, kappa, eps)
    p0 = mod.poisson(np.zeros(2 * m_modes))[:m_modes, :m_modes]
    w, u = np.linalg.eigh(p0.T @ p0)
    cov = 0.5 * (u * np.sqrt(np.clip(w, 0, None))) @ u.T
    chol = np.linalg.cholesky(cov + 1e-14 * np.trace(cov) * np.eye(m_modes))
    rng = np.random.default_rng(seed)
    cs = np.concatenate([chol @ rng.standard_normal((m_modes, samples)), chol @ rng.standard_normal((m_modes, samples))])
    xs, ws = np.polynomial.legendre.leggauss(256)

    def theta_z(uend):
        uu = uend * (xs + 1) / 2
        z1, _, _, zd2 = _curve(mod, cs, uu)
        th = -np.sum((ws * uend / 2 * (1 - eps))[:, None] * np.exp(z1) * zd2, axis=0)
        z1e, z2e, _, _ = _curve(mod, cs, np.array([uend]))
        return th, z1e[0], z2e[0]

    t1, _, b1 = theta_z((v1 - eps) / (1 - eps))
    t2, a2, b2 = theta_z((v2 - eps) / (1 - eps))
    cross = np.exp(-a2) * np.sin(t2 - t1)
    first = -(b2 - b1)
    return {"mean_cos": float(np.mean(np.cos(t2 - t1))), "rms_cross_exact": float(np.sqrt(np.mean(cross**2))),
            "rms_cross_first_order": float(np.sqrt(np.mean(first**2))), "rms_angle": float(np.sqrt(np.mean((t2 - t1) ** 2)))}
