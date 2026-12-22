"""Clean-room symbolic & 40-dps interval verification of matched-collar SUSY and negative modes.

Verifies for 4D Euclidean quantum gravity on a smoothed conical collar ds^2 = dr^2 + f(r)^2 dtau^2
(with f_delta(r) = delta * Phi(r/delta), Phi(0)=0, Phi'(0)=1, Phi(rho) = alpha*rho + O(1)):
  1. Exact radial helicity operators L_{k,s}[f; c] derived from first-principles orthonormal
     spin connections and 4D quadratic actions (Delta_L, O_EH + O_gf, O_EH + O_gf + O_brane, D_gh).
  2. Exact weighted L^2(f dr) SUSY factorizations A_{k,s}^dag A_{k,s} = L_{k,s}[f; -s],
     B_{k,s}^dag B_{k,s} = L_{k,s}[f; +s], exact partner relations B_{k,s} = A_{k,s-1}^dag,
     regular tip-normalized zero-energy solutions, and nonnegativity of all 6 brane-stabilized
     product-collar channels (|c| = |s|).
  3. Exact Ch.A formal differential diffeomorphism intertwining (L_CT xi)_{++} = A_{k,1} u_+
     between D_gh and O_EH + O_gf (broken by +2 K_delta in Delta_L), exact Ch.D divergence
     commutator (-nabla^2)(div xi) - div(D_gh xi) = +2 K div(xi) + 2 K' xi_r, AND the
     Krein-ghost Ch.D BRST domain obstruction on the sharp cone f(r) = alpha*r inside the
     tip-L^2 limit-circle window 1/2 < alpha < 1 (where 0 < nu = (1-alpha)/alpha < 1 so
     u_K = r^{-nu} lies in L^2(r dr)): u_K satisfies A_{1,1} u_K = 0 but
     2*div(xi) = -B_{1,1} u_K = -2*nu*r^{-nu-1} has L^2(r dr) exponent 1 - 2/alpha < -1
     (strictly non-L^2 at the tip), proving formal Ch.A intertwining does not imply full
     BRST domain compatibility Q(D_ghost) subset D_graviton.
  4. Unified Completed-Square Theorem (k = s) certifying both SUSY product-collar positivity
     (|c| = |s|) and strict negative variational form value & discrete negative eigenvalue
     lambda_min(H_delta) <= -mu / delta^2 < 0 for every regular smooth profile (Phi = alpha*rho + O(1),
     Phi' = O(1), with no curvature-sign or monotonicity hypothesis) and every alpha > 1 whenever
     c > |s| (bare O_EH + O_gf Ch.C: s=0, c=2 => s^2-c^2 = -4; Delta_L Ch.A: s=2, c=4 => s^2-c^2 = -12).
  5. Twelve 40-digit outward-rounded mpmath.iv Rayleigh-Ritz enclosures across Rational-FPS,
     Hyperbolic-tanh, and Gaussian-erf profiles for alpha in {6/5, 2} and both unstable channels,
     combining interval Riemann sums on [2^-10, 128] with exact analytic positive end bounds.

Uses Python stdlib, sympy, and mpmath only (zero scipy).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from fractions import Fraction
from typing import Callable

import mpmath as mp
import sympy as sp
from mpmath import iv


@dataclass(frozen=True)
class TrialSpec:
    """Analytic Rayleigh-Ritz trial u(z) = (1 + z^2)^(-p) exp(-eps * z^2)."""

    p: Fraction
    eps: Fraction
    description: str


@dataclass(frozen=True)
class RayleighCertificate:
    """Certified outward-rounded 40-dps interval bound lambda_min(H_delta) <= -mu_cert / delta^2."""

    profile: str
    alpha: Fraction
    operator: str
    s: int
    k: int
    c_curv: int
    trial: str
    q_upper: float
    d_upper: float
    mu_cert: float
    finite_cells: int
    cutoff: Fraction


TRIALS: dict[str, TrialSpec] = {
    "Delta_L Ch.A": TrialSpec(
        Fraction(3, 10),
        Fraction(1, 100),
        "u(z)=(1+z^2)^(-3/10) exp(-z^2/100)",
    ),
    "bare EH+gf Ch.C": TrialSpec(
        Fraction(1, 5),
        Fraction(1, 1000),
        "u(z)=(1+z^2)^(-1/5) exp(-z^2/1000)",
    ),
}


def radial_operator_and_susy_symbolic() -> dict[str, object]:
    """Verify exact weighted-adjoint SUSY factorizations, partners, and regular zero solutions."""
    r, k, s = sp.symbols("r k s", real=True)
    f = sp.Function("f")(r)
    u = sp.Function("u")(r)
    v = sp.Function("v")(r)
    fp = sp.diff(f, r)
    K = -sp.diff(f, r, 2) / f

    def L_ks(expr: sp.Expr, spin: sp.Expr, c_val: sp.Expr) -> sp.Expr:
        return (
            -sp.diff(expr, r, 2)
            - (fp / f) * sp.diff(expr, r)
            + (k - spin * fp) ** 2 / f**2 * expr
            + c_val * K * expr
        )

    def A_op(expr: sp.Expr, spin: sp.Expr) -> sp.Expr:
        return sp.diff(expr, r) + (k - spin * fp) / f * expr

    def A_dag(expr: sp.Expr, spin: sp.Expr) -> sp.Expr:
        return -sp.diff(expr, r) - (fp / f) * expr + (k - spin * fp) / f * expr

    def B_op(expr: sp.Expr, spin: sp.Expr) -> sp.Expr:
        return -sp.diff(expr, r) + (k - spin * fp) / f * expr

    def B_dag(expr: sp.Expr, spin: sp.Expr) -> sp.Expr:
        return sp.diff(expr, r) + (fp / f) * expr + (k - spin * fp) / f * expr

    # Exact weighted L^2(f dr) integration-by-parts adjoint identities
    ibp_A = sp.simplify(f * (v * A_op(u, s) - A_dag(v, s) * u) - sp.diff(f * u * v, r))
    ibp_B = sp.simplify(f * (v * B_op(u, s) - B_dag(v, s) * u) - sp.diff(-f * u * v, r))

    # Exact SUSY factorizations
    factor_A = sp.simplify(A_dag(A_op(u, s), s) - L_ks(u, s, -s))
    factor_B = sp.simplify(B_dag(B_op(u, s), s) - L_ks(u, s, s))

    # Exact partner identities: B_{k,s} = A_{k,s-1}^dag and B_{k,s}^dag = A_{k,s-1}
    partner_B_eq_Adag = sp.simplify(B_op(u, s) - A_dag(u, s - 1))
    partner_Bdag_eq_A = sp.simplify(B_dag(u, s) - A_op(u, s - 1))
    # Explicit spin-2 / ghost intertwining (s = 2) and spin-1 / scalar intertwining (s = 1)
    ghost_to_chA = sp.simplify(L_ks(A_op(u, 1), 2, 2) - A_op(L_ks(u, 1, -1), 1))
    scalar_to_chB = sp.simplify(L_ks(A_op(u, 0), 1, 1) - A_op(L_ks(u, 0, 0), 0))

    # Helicity-reflected nonnegativity covering all 10 metric modes of O_EH + O_gf + O_brane (|c| = |s|)
    brane_factorizations = {
        "Ch.A_plus": sp.simplify(B_dag(B_op(u, 2), 2) - L_ks(u, 2, 2)),
        "Ch.A_minus": sp.simplify(A_dag(A_op(u, -2), -2) - L_ks(u, -2, 2)),
        "Ch.B_plus": sp.simplify(B_dag(B_op(u, 1), 1) - L_ks(u, 1, 1)),
        "Ch.B_minus": sp.simplify(A_dag(A_op(u, -1), -1) - L_ks(u, -1, 1)),
        "Ch.C_and_D_B": sp.simplify(B_dag(B_op(u, 0), 0) - L_ks(u, 0, 0)),
        "Ch.C_and_D_A": sp.simplify(A_dag(A_op(u, 0), 0) - L_ks(u, 0, 0)),
    }

    # Regular tip-normalized zero-energy solutions in the k = s channel:
    # u_minus(rho) = exp(+s int_0^rho (Phi'-1)/Phi dt), u_plus(rho) = exp(-s int_0^rho (Phi'-1)/Phi dt).
    # Verify exact first-order annihilation and second-order L_{s,s}[Phi; +-s] u_0 = 0.
    rho = sp.Symbol("rho", positive=True)
    Phi = sp.Function("Phi")(rho)
    Phip = sp.diff(Phi, rho)
    Phipp = sp.diff(Phi, rho, 2)
    K_Phi = -Phipp / Phi
    um = sp.Function("u_m")(rho)
    up = sp.Function("u_p")(rho)
    um_p = s * (Phip - 1) / Phi * um
    up_p = -s * (Phip - 1) / Phi * up
    um_pp = sp.diff(um_p, rho).subs(sp.diff(um, rho), um_p)
    up_pp = sp.diff(up_p, rho).subs(sp.diff(up, rho), up_p)

    A_on_um = sp.simplify(um_p + (s - s * Phip) / Phi * um)
    B_on_up = sp.simplify(-up_p + (s - s * Phip) / Phi * up)
    L_on_um = sp.simplify(
        -um_pp - (Phip / Phi) * um_p + (s - s * Phip) ** 2 / Phi**2 * um - s * K_Phi * um
    )
    L_on_up = sp.simplify(
        -up_pp - (Phip / Phi) * up_p + (s - s * Phip) ** 2 / Phi**2 * up + s * K_Phi * up
    )

    return {
        "ibp_A": ibp_A,
        "ibp_B": ibp_B,
        "factor_A": factor_A,
        "factor_B": factor_B,
        "partner_B_eq_Adag": partner_B_eq_Adag,
        "partner_Bdag_eq_A": partner_Bdag_eq_A,
        "ghost_to_chA": ghost_to_chA,
        "scalar_to_chB": scalar_to_chB,
        "brane_factorizations": brane_factorizations,
        "A_on_um": A_on_um,
        "B_on_up": B_on_up,
        "L_on_um": L_on_um,
        "L_on_up": L_on_up,
    }


def _sym_basis_10() -> list[sp.Matrix]:
    """Orthonormal Frobenius basis of Sym^2(R^4) grouped into Ch.A, Ch.B, Ch.C, Ch.D."""
    s2 = sp.sqrt(2)

    def m(entries: dict[tuple[int, int], sp.Expr]) -> sp.Matrix:
        mat = sp.zeros(4, 4)
        for (i, j), val in entries.items():
            mat[i, j] += val
        return mat

    return [
        m({(0, 0): 1 / s2, (1, 1): -1 / s2}),
        m({(0, 1): 1 / s2, (1, 0): 1 / s2}),
        m({(0, 2): 1 / s2, (2, 0): 1 / s2}),
        m({(0, 3): 1 / s2, (3, 0): 1 / s2}),
        m({(1, 2): 1 / s2, (2, 1): 1 / s2}),
        m({(1, 3): 1 / s2, (3, 1): 1 / s2}),
        m({(2, 2): 1 / s2, (3, 3): -1 / s2}),
        m({(2, 3): 1 / s2, (3, 2): 1 / s2}),
        m({(0, 0): 1 / s2, (1, 1): 1 / s2}),
        m({(2, 2): 1 / s2, (3, 3): 1 / s2}),
    ]


def cone_product_operators_and_intertwining() -> dict[str, object]:
    """Derive C_{alpha,delta} x R^2 couplings, direct 4D Ch.C Hessian, and Ch.A/Ch.D commutators."""
    K_sym = sp.Symbol("K_delta", real=True)
    # 1. Exact 4D curvature matrices on C_{alpha,delta} x R^2 (only k_{01} = K_delta nonzero)
    riem = [[[[sp.Integer(0)] * 4 for _ in range(4)] for _ in range(4)] for _ in range(4)]
    riem[0][1][0][1] = K_sym
    riem[1][0][1][0] = K_sym
    riem[0][1][1][0] = -K_sym
    riem[1][0][0][1] = -K_sym
    ric = sp.diag(K_sym, K_sym, 0, 0)
    r_scal = sp.Integer(2) * K_sym
    basis = _sym_basis_10()

    def apply_G_inv(mat: sp.Matrix) -> sp.Matrix:
        return mat - sp.Rational(1, 2) * sp.trace(mat) * sp.eye(4)

    def v_lich(h: sp.Matrix) -> sp.Matrix:
        out = sp.zeros(4, 4)
        for a in range(4):
            for b in range(4):
                val = sp.Integer(0)
                for c in range(4):
                    val += ric[a, c] * h[c, b] + ric[b, c] * h[c, a]
                    for d in range(4):
                        val += -2 * riem[a][c][b][d] * h[c, d]
                out[a, b] = val
        return out

    def v_eh(h: sp.Matrix) -> sp.Matrix:
        trh = sp.trace(h)
        rh = sp.trace(ric * h)
        gv = sp.zeros(4, 4)
        for a in range(4):
            for b in range(4):
                val = sp.Integer(0)
                for c in range(4):
                    val += -ric[a, c] * h[c, b] - ric[b, c] * h[c, a]
                    for d in range(4):
                        val += -2 * riem[a][c][b][d] * h[c, d]
                if a == b:
                    val += rh - sp.Rational(1, 2) * r_scal * trh
                val += trh * ric[a, b] + r_scal * h[a, b]
                gv[a, b] = val
        return apply_G_inv(gv)

    def v_brane(h: sp.Matrix) -> sp.Matrix:
        res = v_eh(h)
        h_perp_tr = h[2, 2] + h[3, 3]
        hhat = sp.zeros(4, 4)
        hhat[2, 2] = h[2, 2] - sp.Rational(1, 2) * h_perp_tr
        hhat[3, 3] = h[3, 3] - sp.Rational(1, 2) * h_perp_tr
        hhat[2, 3] = h[2, 3]
        hhat[3, 2] = h[3, 2]
        return res - 2 * K_sym * hhat

    def mat_rep(op: Callable[[sp.Matrix], sp.Matrix]) -> sp.Matrix:
        mat = sp.zeros(10, 10)
        for j in range(10):
            res = op(basis[j])
            for i in range(10):
                mat[i, j] = sp.simplify(sp.trace(basis[i] * res))
        return mat

    M_lich = mat_rep(v_lich)
    M_eh = mat_rep(v_eh)
    M_brane = mat_rep(v_brane)
    # Ghost D_gh = -nabla^2 - Ric => V_gh = -Ric
    V_gh = -ric

    # 2. Independent direct 4D O(eps^2) expansion of -sqrt(g) R for Ch.C perturbation
    #    g = diag(1, F(r)^2, 1 + eps*u(r), 1 - eps*u(r))
    r, tau, x2, x3, eps = sp.symbols("r tau x2 x3 eps", real=True)
    F = sp.Function("F", positive=True)(r)
    u = sp.Function("u")(r)
    coords = (r, tau, x2, x3)
    g_4d = sp.diag(1, F**2, 1 + eps * u, 1 - eps * u)
    ginv_4d = sp.diag(1, 1 / F**2, 1 / (1 + eps * u), 1 / (1 - eps * u))
    gamma = [[[sp.Integer(0)] * 4 for _ in range(4)] for _ in range(4)]
    for a in range(4):
        for b in range(4):
            for c in range(4):
                val = sp.Rational(1, 2) * ginv_4d[a, a] * (
                    (sp.diff(g_4d[a, a], coords[b]) if a == c else 0)
                    + (sp.diff(g_4d[a, a], coords[c]) if a == b else 0)
                    - (sp.diff(g_4d[b, b], coords[a]) if b == c else 0)
                )
                if val != 0:
                    gamma[a][b][c] = sp.simplify(val)
    r_4d = sp.Integer(0)
    for j in range(4):
        ric_jj = sp.Integer(0)
        for i in range(4):
            ric_jj += sp.diff(gamma[i][j][j], coords[i]) - sp.diff(gamma[i][j][i], coords[j])
            for m in range(4):
                if gamma[i][i][m] != 0 and gamma[m][j][j] != 0:
                    ric_jj += gamma[i][i][m] * gamma[m][j][j]
                if gamma[i][j][m] != 0 and gamma[m][j][i] != 0:
                    ric_jj -= gamma[i][j][m] * gamma[m][j][i]
        r_4d += ginv_4d[j, j] * ric_jj
    eh_dens = sp.simplify(-sp.sqrt(g_4d.det()) * r_4d)
    eh_chc_e2 = sp.simplify(sp.diff(eh_dens, eps, 2).subs(eps, 0) / 2)
    eh_chc_canonical = F * sp.diff(u, r) ** 2 / 2 - sp.diff(F, r, 2) * u**2
    eh_chc_residual = sp.simplify(eh_chc_e2 - eh_chc_canonical + 2 * sp.diff(F * u * sp.diff(u, r), r))

    # 3. Off-shell pure-gauge obstruction and flat-space Delta_L pure-gauge check
    f = sp.Function("f")(r)
    xi_r = sp.Function("xi_r")(r)
    eh_pure_gauge_xx = sp.simplify(sp.diff(xi_r * sp.diff(f, r, 2), r) / f)
    brane_compensated_pure_gauge_xx = sp.simplify(
        sp.diff(xi_r * (sp.diff(f, r, 2) - sp.diff(f, r, 2)), r) / f
    )
    x, y = sp.symbols("x y", real=True)
    r2 = x**2 + y**2
    xiv = sp.Matrix([r2 * x, r2 * y])
    h_pg = sp.Matrix(
        2, 2, lambda i, j: sp.diff(xiv[j], (x, y)[i]) + sp.diff(xiv[i], (x, y)[j])
    )
    delta_l_flat_pg = h_pg.applyfunc(lambda z: -(sp.diff(z, x, 2) + sp.diff(z, y, 2)))

    # 4. Exact 2D orthonormal helicity Bochner Laplacians, Ch.A intertwining, and
    #    CORRECTED Ch.D divergence commutator:
    #      (-nabla^2)(div xi) - div(D_gh xi) = +2 K div(xi) + 2 K' xi_r
    k = sp.Symbol("k", real=True)
    xi0 = sp.Function("xi0")(r)
    xi1 = sp.Function("xi1")(r)
    I = sp.I
    fp = sp.diff(f, r)
    K_f = -sp.diff(f, r, 2) / f

    # Orthonormal covariant derivatives (e_0 = d_r, e_1 = (1/f) d_tau, d_tau -> i k, omega_{1,0,1} = -f'/f)
    n0_0 = sp.diff(xi0, r)
    n0_1 = sp.diff(xi1, r)
    n1_0 = (I * k / f) * xi0 - (fp / f) * xi1
    n1_1 = (I * k / f) * xi1 + (fp / f) * xi0

    # Symmetric gradient h_{ab} = nabla_a xi_b + nabla_b xi_a
    h00 = 2 * n0_0
    h11 = 2 * n1_1
    h01 = n0_1 + n1_0

    # Vector Bochner Laplacian (-nabla^2 xi)_a
    n11_0 = (I * k / f) * n1_0 - (fp / f) * n1_1
    n11_1 = (I * k / f) * n1_1 + (fp / f) * n1_0
    lap_0 = sp.diff(xi0, r, 2) + (fp / f) * sp.diff(xi0, r) + n11_0
    lap_1 = sp.diff(xi1, r, 2) + (fp / f) * sp.diff(xi1, r) + n11_1

    # Helicity substitution u_+ = xi_0 - i xi_1 (s=+1), u_- = xi_0 + i xi_1 (s=-1)
    up = sp.Function("u_p")(r)
    um = sp.Function("u_m")(r)
    subs_hel = {xi0: (up + um) / 2, xi1: I * (up - um) / 2}

    def L_op(expr: sp.Expr, spin: int, c_val: int) -> sp.Expr:
        return (
            -sp.diff(expr, r, 2)
            - (fp / f) * sp.diff(expr, r)
            + (k - spin * fp) ** 2 / f**2 * expr
            + c_val * K_f * expr
        )

    vec_bochner_plus_diff = sp.simplify((-lap_0 + I * lap_1).subs(subs_hel).doit() - L_op(up, 1, 0))
    vec_bochner_minus_diff = sp.simplify((-lap_0 - I * lap_1).subs(subs_hel).doit() - L_op(um, -1, 0))

    # Cone-traceless diffeomorphism (L_CT xi)_{++} = (h00 - h11)/2 - i h01 == A_{k,1} u_+
    h_pp = sp.simplify(((h00 - h11) / 2 - I * h01).subs(subs_hel).doit())
    A_k1_up = sp.diff(up, r) + (k - fp) / f * up
    l_ct_eq_A_diff = sp.simplify(h_pp - A_k1_up)

    # Intertwining in Ch.A: O_EH + O_gf (c=+2) vs Delta_L (c=+4)
    rhs_gh = sp.diff(L_op(up, 1, -1), r) + (k - fp) / f * L_op(up, 1, -1)
    chA_intertwine_eh = sp.simplify(L_op(A_k1_up, 2, 2) - rhs_gh)
    chA_intertwine_lich = sp.simplify(L_op(A_k1_up, 2, 4) - rhs_gh - 2 * K_f * A_k1_up)

    # Exact Ch.D divergence commutator directly in orthonormal components (xi0, xi1):
    # D_gh xi = (-nabla^2 - Ric) xi = (-lap_0 - K_f * xi0, -lap_1 - K_f * xi1)
    dgh_0 = -lap_0 - K_f * xi0
    dgh_1 = -lap_1 - K_f * xi1
    div_xi = n0_0 + n1_1
    div_dgh_xi = sp.diff(dgh_0, r) + (I * k / f) * dgh_1 + (fp / f) * dgh_0
    lap_div_xi = L_op(div_xi, 0, 0)
    expected_chD_comm = 2 * K_f * div_xi + 2 * sp.diff(K_f, r) * xi0
    chD_div_comm_residual = sp.simplify((lap_div_xi - div_dgh_xi) - expected_chD_comm)

    # 5. Krein-ghost Ch.D BRST domain obstruction on the exact sharp cone f(r) = alpha * r
    #    inside the tip-L^2 limit-circle window 1/2 < alpha < 1 (where 0 < nu = (1 - alpha)/alpha < 1
    #    so u_K = r^{-nu} lies in L^2(r dr); pure s=+1 helicity u_- = 0, k = s = 1):
    #    First verify exact general identity 2*div(xi)|_{u_-=0} = -B_{k,1} u_+ = u_+' + (f' - k)/f * u_+.
    div_xi_plus = sp.simplify(div_xi.subs(subs_hel).doit().subs(um, 0).doit())
    B_k1_up = -sp.diff(up, r) + (k - fp) / f * up
    chD_div_eq_neg_B = sp.simplify(2 * div_xi_plus - (-B_k1_up))

    # Specialize to sharp cone f(r) = alpha * r, k = 1, with nu = (1 - alpha)/alpha > 0
    alpha_c, nu_c, R_cut = sp.symbols("alpha_c nu_c R_cut", positive=True)
    r_pos = sp.Symbol("r_pos", positive=True)
    u_K = r_pos ** (-nu_c)
    u_F = r_pos ** (+nu_c)
    # On f(r) = alpha * r, (1 - f')/f = (1 - alpha)/(alpha * r) = nu / r
    A_11_uK = sp.simplify(sp.diff(u_K, r_pos) + (nu_c / r_pos) * u_K)
    two_div_uK = sp.simplify(sp.diff(u_K, r_pos) - (nu_c / r_pos) * u_K)  # == -B_{1,1} u_K
    B_11_uK = sp.simplify(-sp.diff(u_K, r_pos) + (nu_c / r_pos) * u_K)
    A_11_uF = sp.simplify(sp.diff(u_F, r_pos) + (nu_c / r_pos) * u_F)
    two_div_uF = sp.simplify(sp.diff(u_F, r_pos) - (nu_c / r_pos) * u_F)  # == -B_{1,1} u_F
    B_11_uF = sp.simplify(-sp.diff(u_F, r_pos) + (nu_c / r_pos) * u_F)

    # L^2(r dr) integrand exponents at the tip: |2 div(xi)|^2 * r ~ r^(-2*nu - 1), |A_{1,1} u_F|^2 * r ~ r^(+2*nu - 1)
    krein_chD_l2_exponent = sp.simplify((-2 * nu_c - 1).subs(nu_c, (1 - alpha_c) / alpha_c))
    friedrichs_chA_l2_exponent = sp.simplify((2 * nu_c - 1).subs(nu_c, (1 - alpha_c) / alpha_c))
    # Exact tip L^2 norm integral for Friedrichs Ch.A image (converges for all nu > 0)
    friedrichs_chA_l2_norm = sp.simplify(sp.integrate(A_11_uF**2 * r_pos, (r_pos, 0, R_cut)))

    return {
        "K_sym": K_sym,
        "M_lich": M_lich,
        "M_eh": M_eh,
        "M_brane": M_brane,
        "V_gh": V_gh,
        "eh_chc_residual": eh_chc_residual,
        "eh_pure_gauge_xx": eh_pure_gauge_xx,
        "brane_compensated_pure_gauge_xx": brane_compensated_pure_gauge_xx,
        "delta_l_flat_pg": delta_l_flat_pg,
        "vec_bochner_plus_diff": vec_bochner_plus_diff,
        "vec_bochner_minus_diff": vec_bochner_minus_diff,
        "l_ct_eq_A_diff": l_ct_eq_A_diff,
        "chA_intertwine_eh": chA_intertwine_eh,
        "chA_intertwine_lich": chA_intertwine_lich,
        "chD_div_comm_residual": chD_div_comm_residual,
        "chD_div_eq_neg_B": chD_div_eq_neg_B,
        "A_11_uK": A_11_uK,
        "B_11_uK": B_11_uK,
        "two_div_uK": two_div_uK,
        "A_11_uF": A_11_uF,
        "B_11_uF": B_11_uF,
        "two_div_uF": two_div_uF,
        "krein_chD_l2_exponent": krein_chD_l2_exponent,
        "friedrichs_chA_l2_exponent": friedrichs_chA_l2_exponent,
        "friedrichs_chA_l2_norm": friedrichs_chA_l2_norm,
        "alpha_c": alpha_c,
        "nu_c": nu_c,
        "r_pos": r_pos,
        "R_cut": R_cut,
    }


def unified_completed_square_symbolic() -> dict[str, object]:
    """Prove the unified completed-square identity (k = s) and Ch.C logarithmic trial identities."""
    rho, s, c = sp.symbols("rho s c", real=True)
    Phi = sp.Function("Phi", positive=True)(rho)
    u = sp.Function("u")(rho)
    Phip = sp.diff(Phi, rho)
    Phipp = sp.diff(Phi, rho, 2)
    a = Phip - 1

    # 1. Exact pointwise identity for k = s:
    #    Phi (u')^2 + (s - s Phi')^2/Phi u^2 - c Phi'' u^2
    #    = Phi (u' + c a/Phi u)^2 + (s^2 - c^2) a^2/Phi u^2 + d/drho(-c a u^2)
    lhs = Phi * sp.diff(u, rho) ** 2 + (s - s * Phip) ** 2 / Phi * u**2 - c * Phipp * u**2
    rhs = (
        Phi * (sp.diff(u, rho) + c * (a / Phi) * u) ** 2
        + (s**2 - c**2) * (a**2 / Phi) * u**2
        + sp.diff(-c * a * u**2, rho)
    )
    identity_residual = sp.simplify(lhs - rhs)

    # 2. Compactly-supported cutoff trial u = u_c * chi where u_c' = -c (a/Phi) u_c
    uc = sp.Function("u_c")(rho)
    chi = sp.Function("chi")(rho)
    uc_p = -c * (a / Phi) * uc
    trial_lhs = lhs.subs(u, uc * chi).doit().subs(sp.diff(uc, rho), uc_p)
    trial_expected = (
        Phi * uc**2 * sp.diff(chi, rho) ** 2
        - (c**2 - s**2) * (a**2 / Phi) * uc**2 * chi**2
        + sp.diff(-c * a * uc**2 * chi**2, rho).subs(sp.diff(uc, rho), uc_p)
    )
    cutoff_trial_residual = sp.simplify(trial_lhs - trial_expected)

    # 3. Exact Ch.C logarithmic trial formulas (s = 0, c = 2) for exact conical vs affine tails
    #    psi_L = 1 on [0, R_0], log(L/rho)/T on [R_0, L], 0 on [L, inf), T = log(L/R_0).
    alpha, R0, L, C0 = sp.symbols("alpha R_0 L C_0", positive=True)
    C0_real = sp.Symbol("C0_real", real=True)
    T = sp.log(L / R0)
    psi = sp.log(L / rho) / T
    # Curvature integral over [0, R_0] (where psi = 1, Phi'(0) = 1, Phi'(R_0) = alpha):
    # -2 int_0^{R_0} Phi'' drho = -2 (alpha - 1) = 2 (1 - alpha)
    q_curv_inner = 2 * (1 - alpha)
    # Kinetic integral over [R_0, L] for affine tail Phi = alpha*rho + C0_real:
    q_kin_affine = sp.simplify(sp.integrate((alpha * rho + C0_real) * sp.diff(psi, rho) ** 2, (rho, R0, L)))
    q_chc_affine = sp.simplify(q_curv_inner + q_kin_affine)
    expected_chc_affine = 2 * (1 - alpha) + alpha / T + (C0_real / T**2) * (1 / R0 - 1 / L)
    chc_affine_residual = sp.simplify(q_chc_affine - expected_chc_affine)
    chc_conical = sp.simplify(q_chc_affine.subs(C0_real, 0))

    return {
        "identity_residual": identity_residual,
        "cutoff_trial_residual": cutoff_trial_residual,
        "chC_coeff_s2_minus_c2": sp.Integer(0) ** 2 - sp.Integer(2) ** 2,
        "chA_lich_coeff_s2_minus_c2": sp.Integer(2) ** 2 - sp.Integer(4) ** 2,
        "chc_affine_residual": chc_affine_residual,
        "chc_conical": chc_conical,
        "alpha": alpha,
        "R0": R0,
        "L": L,
    }


def sign_changing_curvature_witness(alpha: float = 2.0, gamma: float = 3.0) -> dict[str, float]:
    """Numerical witness of strictly negative Q[u_c * chi_L] on a sign-changing curvature collar.

    Profile: Phi(rho) = alpha*rho + (1 - alpha)*tanh(rho) + gamma*rho^3*exp(-rho^2).
    Satisfies Phi(0) = 0, Phi'(0) = 1, Phi(rho) > 0 for rho > 0, Phi = alpha*rho + O(1),
    Phi' = O(1), while Phi''(rho) changes sign strictly (takes both positive and negative values).
    """
    prev_dps = mp.mp.dps
    mp.mp.dps = 30
    try:
        a = mp.mpf(alpha)
        g = mp.mpf(gamma)

        def phi(x):
            return a * x + (1 - a) * mp.tanh(x) + g * x**3 * mp.exp(-(x**2))

        def phip(x):
            return a + (1 - a) / mp.cosh(x) ** 2 + g * (3 * x**2 - 2 * x**4) * mp.exp(-(x**2))

        def phipp(x):
            sech2 = 1 / mp.cosh(x) ** 2
            return (
                -2 * (1 - a) * mp.tanh(x) * sech2
                + g * (6 * x - 14 * x**3 + 4 * x**5) * mp.exp(-(x**2))
            )

        # Verify Phi > 0 and Phi'' takes both positive and negative values
        phi_pp_pos = float(phipp(mp.mpf("0.3")))
        phi_pp_neg = float(phipp(mp.mpf("1.3")))
        min_phi_over_x = min(float(phi(mp.mpf(k) / 10) / (mp.mpf(k) / 10)) for k in range(1, 100))

        # Evaluate completed-square Q[u_c * chi_L] on [0, 2L] with linear cutoff chi on [L, 2L]
        # where u_c(rho) = exp(-c int_0^rho (Phi'-1)/Phi dt).
        L = mp.mpf(8)

        def eval_channel(s_val: int, c_val: int) -> tuple[float, float]:
            # Precompute log u_c(x) via adaptive quadrature on piecewise intervals
            def a_over_phi(t):
                if t == 0:
                    return mp.mpf(0)
                return (phip(t) - 1) / phi(t)

            # Build smooth Chebyshev-like table? Even simpler: integrate directly with small steps
            n_steps = 320
            xs = [2 * L * mp.mpf(i) / n_steps for i in range(n_steps + 1)]
            log_uc = [mp.mpf(0)]
            for i in range(n_steps):
                x0, x1 = xs[i], xs[i + 1]
                xm = (x0 + x1) / 2
                # Simpson step on smooth integrand
                step_int = (x1 - x0) / 6 * (a_over_phi(x0) + 4 * a_over_phi(xm) + a_over_phi(x1))
                log_uc.append(log_uc[-1] - c_val * step_int)

            # Simpson integration of completed-square Q and norm D over [0, 2L]
            q_acc = mp.mpf(0)
            d_acc = mp.mpf(0)
            for i in range(0, n_steps, 2):
                h = xs[i + 1] - xs[i]
                vals_q = []
                vals_d = []
                for j in (i, i + 1, i + 2):
                    x = xs[j]
                    uc2 = mp.exp(2 * log_uc[j])
                    if x <= L:
                        chi_v = mp.mpf(1)
                        chip_v = mp.mpf(0)
                    else:
                        chi_v = (2 * L - x) / L
                        chip_v = -1 / L
                    if x == 0:
                        q_pt = mp.mpf(0)
                        d_pt = mp.mpf(0)
                    else:
                        ph = phi(x)
                        av = phip(x) - 1
                        q_pt = ph * uc2 * chip_v**2 - (c_val**2 - s_val**2) * (av**2 / ph) * uc2 * chi_v**2
                        d_pt = ph * uc2 * chi_v**2
                    vals_q.append(q_pt)
                    vals_d.append(d_pt)
                q_acc += (h / 3) * (vals_q[0] + 4 * vals_q[1] + vals_q[2])
                d_acc += (h / 3) * (vals_d[0] + 4 * vals_d[1] + vals_d[2])
            return float(q_acc), float(q_acc / d_acc)

        q_chA, ray_chA = eval_channel(2, 4)
        q_chC, ray_chC = eval_channel(0, 2)
        return {
            "phi_pp_at_0p3": phi_pp_pos,
            "phi_pp_at_1p3": phi_pp_neg,
            "min_phi_over_x": min_phi_over_x,
            "q_deltaL_chA": q_chA,
            "rayleigh_deltaL_chA": ray_chA,
            "q_bare_chC": q_chC,
            "rayleigh_bare_chC": ray_chC,
        }
    finally:
        mp.mp.dps = prev_dps


def _iv_fraction(value: Fraction):
    return iv.mpf(value.numerator) / value.denominator


def _iv_hull(lo: Fraction, hi: Fraction):
    ilo = _iv_fraction(lo)
    ihi = _iv_fraction(hi)
    return iv.mpf([ilo.a, ihi.b])


def _trial_values(x, trial: TrialSpec):
    p = _iv_fraction(trial.p)
    eps = _iv_fraction(trial.eps)
    x2 = x * x
    u = iv.exp(-p * iv.log(1 + x2) - eps * x2)
    ux = -2 * x * (p / (1 + x2) + eps) * u
    return u, ux


def _profile_integrand(profile: str, alpha: Fraction, s: int, c_curv: int, trial: TrialSpec):
    a = _iv_fraction(alpha)
    si = iv.mpf(s)
    ci = iv.mpf(c_curv)

    def rational_fps(x):
        u, ux = _trial_values(x, trial)
        x2 = x * x
        weight = iv.sqrt((x2 + a * a) / (x2 + 1))  # d rho / dx
        phi = a * x
        phi_prime = a / weight
        phi_second = a * x * (a * a - 1) / (x2 + a * a) ** 2
        u_rho = ux / weight
        q = (
            phi * u_rho * u_rho
            + si * si * (1 - phi_prime) ** 2 / phi * u * u
            - ci * phi_second * u * u
        ) * weight
        d = phi * u * u * weight
        return q, d

    def hyperbolic_tanh(x):
        # Phi = a*x - (a-1)*tanh(x) satisfies x <= Phi <= a*x, 1 - Phi' = -(a-1)*tanh(x)^2.
        u, ux = _trial_values(x, trial)
        em2x = iv.exp(-2 * x)
        th = (1 - em2x) / (1 + em2x)
        sech2 = 4 * em2x / (1 + em2x) ** 2
        phi_second = 2 * (a - 1) * th * sech2
        angular_upper = si * si * (a - 1) ** 2 * th**4 / x * u * u
        q_upper = a * x * ux * ux + angular_upper - ci * phi_second * u * u
        d_upper = a * x * u * u
        return q_upper, d_upper

    def gaussian_erf(x):
        # J(x) = int_0^x exp(-t^2) dt >= x exp(-x^2) => x <= Phi <= x*(a - (a-1)*exp(-x^2)).
        u, ux = _trial_values(x, trial)
        x2 = x * x
        ex = iv.exp(-x2)
        phi_upper = x * (a - (a - 1) * ex)
        phi_second = 2 * (a - 1) * x * ex
        angular_upper = si * si * (a - 1) ** 2 * (1 - ex) ** 2 / x * u * u
        q_upper = phi_upper * ux * ux + angular_upper - ci * phi_second * u * u
        d_upper = phi_upper * u * u
        return q_upper, d_upper

    return {
        "rational_fps": rational_fps,
        "hyperbolic_tanh": hyperbolic_tanh,
        "gaussian_erf": gaussian_erf,
    }[profile]


def _interval_partition(scale: int = 2) -> list[tuple[Fraction, Fraction]]:
    """Rational interval partition of [2^-10, 128] (3328 cells at scale=2, 6656 at scale=4)."""
    h = Fraction(1, 1024)
    specs = [
        (h, Fraction(1), 256 * scale),
        (Fraction(1), Fraction(4), 384 * scale),
        (Fraction(4), Fraction(16), 384 * scale),
        (Fraction(16), Fraction(64), 384 * scale),
        (Fraction(64), Fraction(128), 256 * scale),
    ]
    cells: list[tuple[Fraction, Fraction]] = []
    for left, right, count in specs:
        step = (right - left) / count
        for i in range(count):
            cells.append((left + i * step, left + (i + 1) * step))
    return cells


def _analytic_end_bounds(
    profile: str,
    alpha: Fraction,
    s: int,
    trial: TrialSpec,
    h: Fraction = Fraction(1, 1024),
    cutoff: Fraction = Fraction(128),
):
    """Exact analytic positive upper bounds on [0, h] and [cutoff, inf).

    Negative curvature terms (-c * Phi'' * u^2 <= 0) are discarded since Phi'' >= 0 for alpha > 1,
    which strictly raises the upper bound on Q.
    """
    a = _iv_fraction(alpha)
    p = _iv_fraction(trial.p)
    eps = _iv_fraction(trial.eps)
    hi = _iv_fraction(h)
    R = _iv_fraction(cutoff)
    si = iv.mpf(s)

    # Near-origin bound: Phi <= a*z, |u'| <= 2*(p+eps)*z, |1-Phi'| <= (a-1)*z^2
    q_near = a * (p + eps) ** 2 * hi**4 + si * si * (a - 1) ** 2 * hi**4 / 4
    d_coeff = a * a if profile == "rational_fps" else a
    d_near = d_coeff * hi**2 / 2

    # Far-tail Gaussian moment bounds on [R, inf) using u^2 <= (1 + R^2)^(-2p) exp(-2 eps z^2)
    algebraic = iv.exp(-2 * p * iv.log(1 + R * R))
    gaussian = iv.exp(-2 * eps * R * R)
    i_z = gaussian / (4 * eps)
    i_z3 = gaussian * (R * R / (4 * eps) + 1 / (8 * eps * eps))
    i_inv_z = i_z / (R * R)
    kinetic_tail = 4 * a * algebraic * (
        eps * eps * i_z3 + 2 * eps * p * i_z + p * p * i_inv_z
    )
    angular_tail = si * si * (a - 1) ** 2 * algebraic * i_inv_z
    q_tail = kinetic_tail + angular_tail
    d_tail = d_coeff * algebraic * i_z
    return q_near + q_tail, d_near + d_tail


def certify_rayleigh_ritz(
    profile: str,
    alpha: Fraction,
    operator: str,
    s: int,
    c_curv: int,
    partition_scale: int = 2,
) -> RayleighCertificate:
    """Compute a 40-dps outward-rounded interval certificate proving lambda_min <= -mu_cert/delta^2."""
    prev_dps = iv.dps
    iv.dps = 40
    try:
        trial = TRIALS[operator]
        integrand = _profile_integrand(profile, alpha, s, c_curv, trial)
        cells = _interval_partition(partition_scale)
        q_sum = iv.mpf(0)
        d_sum = iv.mpf(0)
        for lo, hi in cells:
            x = _iv_hull(lo, hi)
            width = _iv_fraction(hi - lo)
            q_cell, d_cell = integrand(x)
            q_sum += q_cell * width
            d_sum += d_cell * width
        q_ends, d_ends = _analytic_end_bounds(profile, alpha, s, trial)
        q_encl = q_sum + q_ends
        d_encl = d_sum + d_ends
        q_up = q_encl.b
        d_up = d_encl.b
        if not float(q_up) < 0.0:
            raise AssertionError(
                f"Interval upper bound failed to certify negativity for {profile}, alpha={alpha}, {operator}: {q_encl}"
            )
        mu = (-q_up) / d_up
        mu_lower = math.nextafter(float(mu.a), -math.inf)
        if not mu_lower > 0.0:
            raise AssertionError("Non-positive certified Rayleigh margin")
        return RayleighCertificate(
            profile=profile,
            alpha=alpha,
            operator=operator,
            s=s,
            k=s,
            c_curv=c_curv,
            trial=trial.description,
            q_upper=math.nextafter(float(q_up), math.inf),
            d_upper=math.nextafter(float(d_up), math.inf),
            mu_cert=mu_lower,
            finite_cells=len(cells),
            cutoff=Fraction(128),
        )
    finally:
        iv.dps = prev_dps


def certify_all_12_rayleigh_ritz(partition_scale: int = 2) -> list[RayleighCertificate]:
    """Certify all 12 (profile x alpha x operator) negative-mode enclosures at 40-dps mpmath.iv."""
    certs: list[RayleighCertificate] = []
    for alpha in (Fraction(6, 5), Fraction(2, 1)):
        for profile in ("rational_fps", "hyperbolic_tanh", "gaussian_erf"):
            certs.append(certify_rayleigh_ritz(profile, alpha, "Delta_L Ch.A", 2, 4, partition_scale))
            certs.append(certify_rayleigh_ritz(profile, alpha, "bare EH+gf Ch.C", 0, 2, partition_scale))
    return certs
