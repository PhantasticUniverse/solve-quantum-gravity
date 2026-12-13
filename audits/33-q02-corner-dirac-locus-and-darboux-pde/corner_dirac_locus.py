"""Part I: Global semialgebraic and exact-integer Bareiss classification of the corner Dirac locus.

Matches the exact first-order constraint definitions of Audit 18 (arXiv:2611.34924v4 Sec. 3,
Eqs. (3.3)-(3.5), (3.34), (3.42a)-(3.42d), (3.63)-(3.64)) and lifts finite-point checks to:

  1. Sector A (ultralocal Plebanski/Palatini slice constraints):
     - Exact 18x12 Jacobian J(e) = dP/de and 24x24 second-class bracket matrix M = {C, C}
       for C = (p_e, Phi = J^T (pi - P(e))).
     - Global O(4) x O(3) invariant identity on all R^{4x3} coframes:
         det(J(e)^T J(e)) = 2^26 * I_3^3 * (I_1 * I_2 - I_3),
       where G_e = e^T e, I_1 = tr(G_e), I_2 = tr(adj(G_e)), I_3 = det(G_e) = sum_I N_I(e)^2.
     - Explicit physical null-cone coframe factorization in (-n_0 . ell, sqrt(q), tr(q)),
       classifying every on-shell rank-drop stratum (ranks 12, 9, 6, 0 for J; 24, 18, 12, 0 for M)
       and showing that marginally trapped / bifurcation slices with sqrt(q) > 0, ell != 0 keep
       full ultralocal rank 12 (rank M = 24).
     - Complete off-shell factorization of det(d_e Phi) along pi = lam * P(e), revealing all
       four off-shell degeneracy families:
         (i)   universal Euler dilatation hyperplane lam = 3 (rank M: 24 -> 22);
         (ii)  six anisotropic shear hypersurfaces lam = 1 +/- s_k^2 / (s_i s_j), which coalesce
               at lam = 2 (rank M: 24 -> 18) and lam = 0 (rank M: 24 -> 14) on isotropic slices;
         (iii) quadratic hypersurface Q(lam; s) = 2 I_3 lam^2 + (lam - 1)(I_1 I_2 - 9 I_3) = 0;
         (iv)  coframe collapse I_3 = 0.

  2. Sector B (corner boost-area + n-mode radiative second-class constraints):
     - Exact (n+6)x(n+6) skew-symmetric Dirac bracket matrix M_B(K_+, b) for n = 2..7
       (specifically 12x12 at n = 6 radiative modes).
     - Complete symbolic factorization of det(M_B) and Pf(M_B) in (K_+, b) for even n = 2, 4, 6:
       every polynomial factor in b is strictly positive definite over R (negative discriminant),
       proving K_+ = rho_S^2 / (8 pi G_N) = 0 (corner area collapse sqrt(q) = 0) is the unique
       real rank-drop hypersurface for even truncations, whereas odd truncations n = 3, 5, 7
       drop rank identically by 2 due to the staggered zero mode approximating 1/v.

Every numerical rank, determinant, and Pfaffian witness is certified via exact division-free
integer Bareiss elimination (bareiss_int.py) with zero floating-point arithmetic.
"""

from __future__ import annotations

from itertools import combinations
from typing import Mapping

import sympy as sp

from bareiss_int import (
    bareiss_det_int,
    bareiss_pfaffian_int,
    bareiss_rank_and_minor_int,
    rational_matrix_to_scaled_int,
)

ETA = sp.diag(-1, 1, 1, 1)
PAIRS = tuple(combinations(range(4), 2))


# ------------------------------------------------------------------------------ Sector A: Ultralocal
class UltralocalDiracLocus:
    """First-order slice constraints Theta = P(e) . d omega, matching Audit 18 Sector A 1:1."""

    def __init__(self) -> None:
        self.tetrad = sp.Matrix(4, 3, lambda i, a: sp.Symbol(f"e{i}{a + 1}", real=True))
        self.e_vars = list(self.tetrad)
        self.w_keys = [(ij, c) for ij in PAIRS for c in range(3)]
        self.pi_vars = [sp.Symbol(f"pi{ij[0]}{ij[1]}_{c + 1}", real=True) for ij, c in self.w_keys]
        self.pe_vars = [sp.Symbol(f"pe{k}", real=True) for k in range(12)]
        e = self.tetrad

        def bivector(ij: tuple[int, int], a: int, b: int) -> sp.Expr:
            i, j = ij
            return sum(
                sp.LeviCivita(i, j, k, m) * e[k, a] * e[m, b]
                for k in range(4)
                for m in range(4)
            )

        self.momentum = sp.Matrix(
            [
                sp.expand(
                    sum(
                        sp.LeviCivita(a, b, c) * bivector(ij, a, b)
                        for a in range(3)
                        for b in range(3)
                    )
                )
                for ij, c in self.w_keys
            ]
        )
        self.jacobian = self.momentum.jacobian(self.e_vars)  # 18 x 12
        residual = sp.Matrix(self.pi_vars) - self.momentum
        self.phi = (self.jacobian.T * residual).applyfunc(sp.expand)  # 12 x 1
        self.d_phi_de = self.phi.jacobian(self.e_vars).applyfunc(sp.expand)  # 12 x 12

    def tetrad_subs(self, mat: sp.Matrix) -> dict[sp.Symbol, sp.Expr]:
        if mat.shape != (4, 3):
            raise ValueError(f"Expected 4x3 coframe matrix, got {mat.shape}.")
        return {self.tetrad[i, a]: mat[i, a] for i in range(4) for a in range(3)}

    def block_d_at(self, mat: sp.Matrix, pi_scale: sp.Expr = sp.Integer(1)) -> sp.Matrix:
        """Evaluate the 12x12 off-shell block D = d_e Phi at pi = pi_scale * P(e)."""
        sub = self.tetrad_subs(mat)
        p_val = self.momentum.subs(sub)
        for pv, val in zip(self.pi_vars, p_val):
            sub[pv] = pi_scale * val
        return self.d_phi_de.subs(sub).applyfunc(sp.expand)

    def full_24x24_matrix_at(self, mat: sp.Matrix, pi_scale: sp.Expr = sp.Integer(1)) -> sp.Matrix:
        """Evaluate the full 24x24 skew-symmetric bracket matrix M = {C, C} for C = (p_e, Phi).

        With {e^k, p_{e,l}} = delta^k_l and {Phi, Phi} = 0, {p_{e,k}, Phi_l} = -d_{e^k} Phi_l,
        so M = [[0, -D^T], [D, 0]] where D = d_e Phi (on shell D = -J^T J, symmetric).
        """
        d_mat = self.block_d_at(mat, pi_scale=pi_scale)
        m = sp.zeros(24, 24)
        m[:12, 12:] = -d_mat.T
        m[12:, :12] = d_mat
        return m


def coframe_gram_invariants(mat: sp.Matrix) -> tuple[sp.Expr, sp.Expr, sp.Expr]:
    """Return O(4) x O(3) Gram invariants (I_1, I_2, I_3) of G_e = e^T e."""
    g = mat.T * mat
    i1 = sp.expand(g.trace())
    i2 = sp.expand(
        (g[0, 0] * g[1, 1] - g[0, 1] * g[1, 0])
        + (g[0, 0] * g[2, 2] - g[0, 2] * g[2, 0])
        + (g[1, 1] * g[2, 2] - g[1, 2] * g[2, 1])
    )
    i3 = sp.expand(g.det())
    return i1, i2, i3


def plucker_normal_covector(mat: sp.Matrix) -> sp.Matrix:
    """Four 3x3 maximal minors N_I(e) = (-1)^I det(e_{hat I}); Cauchy-Binet gives sum_I N_I^2 = det(e^T e)."""
    out = []
    for drop in range(4):
        rows = [i for i in range(4) if i != drop]
        minor = mat.extract(rows, [0, 1, 2]).det()
        out.append(sp.expand(((-1) ** drop) * minor))
    return sp.Matrix(out)


def closed_form_gram_det(mat: sp.Matrix) -> sp.Expr:
    """Exact global formula det(J(e)^T J(e)) = 2^26 * I_3^3 * (I_1 * I_2 - I_3)."""
    i1, i2, i3 = coframe_gram_invariants(mat)
    return sp.expand((2**26) * (i3**3) * (i1 * i2 - i3))


def symbolic_svd_factorizations(locus: UltralocalDiracLocus) -> dict[str, sp.Expr]:
    """Exact factored determinants on the SVD normal form e = [[0,0,0],[s1,0,0],[0,s2,0],[0,0,s3]]."""
    s1, s2, s3, lam = sp.symbols("s1 s2 s3 lam", real=True)
    svd_mat = sp.Matrix([[0, 0, 0], [s1, 0, 0], [0, s2, 0], [0, 0, s3]])
    j_svd = locus.jacobian.subs(locus.tetrad_subs(svd_mat))
    det_jtj = sp.factor((j_svd.T * j_svd).det())

    d_off = locus.block_d_at(svd_mat, pi_scale=lam)
    det_d_off = sp.factor(d_off.det())

    i1, i2, i3 = coframe_gram_invariants(svd_mat)
    predicted_on = sp.factor((2**26) * (i3**3) * (i1 * i2 - i3))
    q_factor = 2 * i3 * lam**2 + (lam - 1) * (i1 * i2 - 9 * i3)
    shear_prod = (
        ((lam - 1) ** 2 * s1**2 * s2**2 - s3**4)
        * ((lam - 1) ** 2 * s1**2 * s3**2 - s2**4)
        * ((lam - 1) ** 2 * s2**2 * s3**2 - s1**4)
    )
    predicted_off = sp.factor((2**24) * (lam - 3) * (i1 * i2 - i3) * shear_prod * q_factor)
    return {
        "det_jtj": det_jtj,
        "predicted_on": predicted_on,
        "det_d_off": det_d_off,
        "predicted_off": predicted_off,
        "q_factor": sp.expand(q_factor),
    }


def symbolic_null_cone_coframe_factorization(locus: UltralocalDiracLocus) -> dict[str, sp.Expr]:
    """Exact factorization of det(J^T J) on a physical null-cone slice coframe.

    Column 1 is a null generator ell = (beta, beta, 0, 0)^T (so eta(ell, ell) = 0 and
    rho_nl := -n_0 . ell = sqrt(2) beta against reference null normal n_0 = (1, -1, 0, 0)/sqrt(2)).
    Columns 2, 3 span the transverse 2-sphere with metric q_AB = [[a^2, a*b], [a*b, b^2 + c^2]],
    so det(q) = a^2 c^2 = (sqrt_q)^2 and T_q = tr(q) = a^2 + b^2 + c^2.
    """
    rho_nl, a_s, b_s, c_s = sp.symbols("rho_nl a b c", real=True)
    beta = rho_nl / sp.sqrt(2)
    e_null = sp.Matrix(
        [
            [beta, 0, 0],
            [beta, 0, 0],
            [0, a_s, b_s],
            [0, 0, c_s],
        ]
    )
    j_null = locus.jacobian.subs(locus.tetrad_subs(e_null))
    det_jtj = sp.factor((j_null.T * j_null).det())
    det_q = a_s**2 * c_s**2
    tr_q = a_s**2 + b_s**2 + c_s**2
    predicted = sp.factor(
        (2**26) * (rho_nl**6) * (det_q**3) * tr_q * (rho_nl**4 + rho_nl**2 * tr_q + det_q)
    )
    induced = sp.simplify(e_null.T * ETA * e_null)
    return {
        "coframe": e_null,
        "induced_metric": induced,
        "det_jtj": det_jtj,
        "predicted": predicted,
        "det_q": det_q,
        "tr_q": tr_q,
    }


def canonical_test_coframes() -> dict[str, sp.Matrix]:
    """Deterministic exact rational coframes spanning all physical signatures and rank strata."""
    half, third, quarter, fifth = (sp.Rational(1, k) for k in (2, 3, 4, 5))
    return {
        # Audit 18's three exact rational coframes (spacelike, null, timelike)
        "spacelike": sp.Matrix(
            [[third, -quarter, fifth], [2, third, 0], [half, 3, -third], [0, quarter, 5 * half]]
        ),
        "null": sp.Matrix([[1, 0, 0], [1, 0, 0], [0, 2, third], [0, fifth, 3]]),
        "timelike": sp.Matrix([[2, 0, 0], [1, 0, 0], [0, 2, third], [0, fifth, 3]]),
        # Isotropic spacelike triad (s1 = s2 = s3 = 1)
        "isotropic": sp.Matrix([[0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1]]),
        # Dense generic integer coframe (rank 3)
        "dense_int": sp.Matrix([[1, -2, 3], [4, 1, -1], [-1, 3, 2], [2, 1, -3]]),
        # Null bifurcation / marginally-trapped slice (nondegenerate null cone with round 2-sphere)
        "null_bifurcation": sp.Matrix([[1, 0, 0], [1, 0, 0], [0, 3, 0], [0, 0, 3]]),
        # Rank-drop Stratum 2a: null-generator collapse (-n_0 . ell = 0, q > 0)
        "degenerate_null_generator": sp.Matrix([[0, 0, 0], [0, 0, 0], [0, 2, 1], [0, 0, 3]]),
        # Rank-drop Stratum 2b: 1D caustic / transverse pinch (sqrt(q) = 0, tr(q) > 0, ell != 0)
        "degenerate_caustic_pinch": sp.Matrix([[1, 0, 0], [1, 0, 0], [0, 2, 4], [0, 0, 0]]),
        # Rank-drop Stratum 1: isotropic apex / vertex collapse (sqrt(q) = tr(q) = 0, ell != 0)
        "degenerate_apex_collapse": sp.Matrix([[1, 0, 0], [1, 0, 0], [0, 0, 0], [0, 0, 0]]),
        # Rank-drop Stratum 0: total coframe collapse (e = 0)
        "degenerate_zero": sp.zeros(4, 3),
    }


def certify_sector_a_bareiss(
    locus: UltralocalDiracLocus,
    mat: sp.Matrix,
    pi_scale: sp.Expr = sp.Integer(1),
) -> dict[str, object]:
    """Certify rank(J), rank(D), rank(M), det(D), and Pf(M) via exact integer Bareiss arithmetic."""
    j_eval = locus.jacobian.subs(locus.tetrad_subs(mat))
    d_eval = locus.block_d_at(mat, pi_scale=pi_scale)
    m_eval = locus.full_24x24_matrix_at(mat, pi_scale=pi_scale)

    j_int, j_scale = rational_matrix_to_scaled_int(j_eval)
    d_int, d_scale = rational_matrix_to_scaled_int(d_eval)
    m_int, m_scale = rational_matrix_to_scaled_int(m_eval)

    j_info = bareiss_rank_and_minor_int(j_int)
    d_info = bareiss_rank_and_minor_int(d_int)
    m_info = bareiss_rank_and_minor_int(m_int)
    det_d_int = bareiss_det_int(d_int)
    pf_m_int = bareiss_pfaffian_int(m_int)

    det_d_rat = sp.Rational(det_d_int, d_scale**12)
    pf_m_rat = sp.Rational(pf_m_int, m_scale**12)

    return {
        "rank_J": j_info["rank"],
        "rank_D": d_info["rank"],
        "rank_M": m_info["rank"],
        "J_minor_det_int": j_info["minor_det"],
        "D_minor_det_int": d_info["minor_det"],
        "M_minor_det_int": m_info["minor_det"],
        "det_D_int": det_d_int,
        "det_D_scale": d_scale,
        "det_D": det_d_rat,
        "pf_M_int": pf_m_int,
        "pf_M_scale": m_scale,
        "pf_M": pf_m_rat,
    }


# ------------------------------------------------------------------------------ Sector B: Corner + Radiative
def finite_element_alpha_symbolic(count: int, rim: sp.Expr) -> sp.Matrix:
    """Exact symbolic a_jk for alpha = (1/2) int_b^1 v^2 z' dz dv on uniform hat nodes in [b, 1]."""
    v = sp.Symbol("v", positive=True)
    nodes = [rim + (1 - rim) * sp.Rational(i, count - 1) for i in range(count)]
    a = sp.zeros(count, count)
    for e_idx in range(count - 1):
        v0, v1 = nodes[e_idx], nodes[e_idx + 1]
        hats = {e_idx: (v1 - v) / (v1 - v0), e_idx + 1: (v - v0) / (v1 - v0)}
        for j, pj in hats.items():
            for k, pk in hats.items():
                a[j, k] += sp.integrate(v**2 * pj.diff(v) * pk, (v, v0, v1)) / 2
    return a.applyfunc(sp.simplify)


def finite_element_j_symbolic(count: int, rim: sp.Expr) -> sp.Matrix:
    """Exact symbolic j_jk for J = (1/8) int_b^1 v (1 - v^2) z'^2 dv on uniform hat nodes in [b, 1]."""
    v = sp.Symbol("v", positive=True)
    nodes = [rim + (1 - rim) * sp.Rational(i, count - 1) for i in range(count)]
    j_mat = sp.zeros(count, count)
    for e_idx in range(count - 1):
        v0, v1 = nodes[e_idx], nodes[e_idx + 1]
        hats = {e_idx: (v1 - v) / (v1 - v0), e_idx + 1: (v - v0) / (v1 - v0)}
        for a_idx, pa in hats.items():
            for b_idx, pb in hats.items():
                j_mat[a_idx, b_idx] += sp.integrate(
                    v * (1 - v**2) * pa.diff(v) * pb.diff(v), (v, v0, v1)
                ) / 8
    return j_mat.applyfunc(sp.simplify)


def corner_radiative_constraint_matrix(count: int, rim: sp.Expr, k_plus: sp.Expr) -> sp.Matrix:
    """Exact (n+6)x(n+6) skew-symmetric constraint bracket matrix M_B for Sector B (Audit 18).

    Configuration x = (K_+, K_-, Gamma_R, Gamma_L, z_0..z_{n-1}) with
      Theta = K_+ dGamma_R - K_- dGamma_L + K_+ (alpha - 2 dJ),
    primaries phi_i = p_i - Theta_i (n+4), corner matching Delta K = K_+ - K_-, and gauge Gamma_L.
    For n = 6 radiative modes, M_B is an exact 12x12 skew-symmetric matrix.

    Note: By Audit 18's unit-determinant shear transformation Gamma_R -> Gamma_R - 2J, the -2 K_+ dJ
    term leaves det(M_B) and the bracket entries depending only on (K_+, b) invariant while dressing
    the off-diagonal (K_+, z) entries linearly in z. We construct M_B directly from canonical brackets
    with explicit symbolic z_0..z_{n-1} so no shortcut is assumed.
    """
    k_p = k_plus
    k_m = sp.Symbol("K_m", real=True)
    g_r, g_l = sp.symbols("Gamma_R Gamma_L", real=True)
    modes = list(sp.symbols(f"z0:{count}", real=True))
    config = [k_p, k_m, g_r, g_l, *modes]
    n_cfg = len(config)

    a_mat = finite_element_alpha_symbolic(count, rim)
    j_mat = finite_element_j_symbolic(count, rim)
    m_vec = sp.Matrix(modes)
    shear_j = sp.expand((m_vec.T * j_mat * m_vec)[0])

    theta: dict[sp.Expr, sp.Expr] = {q: sp.S.Zero for q in config}
    theta[g_r] += k_p
    theta[g_l] -= k_m
    for j_idx, zj in enumerate(modes):
        for k_idx, zk in enumerate(modes):
            theta[zk] += k_p * a_mat[j_idx, k_idx] * zj
    for zk in modes:
        theta[zk] -= 2 * k_p * sp.diff(shear_j, zk)

    # First-order presymplectic block Omega_ij = d_i Theta_j - d_j Theta_i = {phi_i, phi_j}.
    # Extra constraints: C_{n_cfg} = K_+ - K_-, C_{n_cfg+1} = Gamma_L.
    # Since {phi_i, f(x)} = {p_i - Theta_i(x), f(x)} = -df/dx^i,
    # M_{i, n_cfg} = -d(Delta K)/dx^i, M_{i, n_cfg+1} = -d(Gamma_L)/dx^i, and {Delta K, Gamma_L} = 0.
    dim = n_cfg + 2
    m_b = sp.zeros(dim, dim)
    for i in range(n_cfg):
        for j in range(i + 1, n_cfg):
            val = sp.simplify(sp.diff(theta[config[j]], config[i]) - sp.diff(theta[config[i]], config[j]))
            m_b[i, j] = val
            m_b[j, i] = -val
    # Delta K = K_+ - K_- (indices 0 and 1)
    m_b[0, n_cfg] = -1
    m_b[n_cfg, 0] = 1
    m_b[1, n_cfg] = 1
    m_b[n_cfg, 1] = -1
    # Gamma_L (index 3)
    m_b[3, n_cfg + 1] = -1
    m_b[n_cfg + 1, 3] = 1
    return m_b


def sector_b_symbolic_determinant(count: int) -> dict[str, sp.Expr]:
    """Exact factored det(M_B) and radiative block det(A - A^T) as functions of (K_+, b)."""
    b_sym = sp.Symbol("b", real=True)
    k_sym = sp.Symbol("K_p", real=True)
    a_mat = finite_element_alpha_symbolic(count, b_sym)
    rad_skew = (a_mat - a_mat.T).applyfunc(sp.simplify)
    rad_det = sp.factor(rad_skew.det())
    m_b = corner_radiative_constraint_matrix(count, b_sym, k_sym)
    # Using block Schur / direct determinant (independent of z_j!)
    mb_det = sp.factor(m_b.det())
    return {
        "count": count,
        "dim": count + 6,
        "b": b_sym,
        "K_p": k_sym,
        "radiative_skew": rad_skew,
        "det_radiative": rad_det,
        "det_M_B": mb_det,
        "M_B": m_b,
    }


def certify_sector_b_bareiss(
    count: int,
    rim_val: sp.Rational,
    k_plus_val: sp.Rational,
    mode_values: Mapping[int, sp.Rational] | None = None,
) -> dict[str, object]:
    """Certify exact rank, determinant, and Pfaffian of M_B via exact integer Bareiss arithmetic."""
    b_sym = sp.Symbol("b", real=True)
    k_sym = sp.Symbol("K_p", real=True)
    m_b = corner_radiative_constraint_matrix(count, b_sym, k_sym)
    subs: dict[sp.Expr, sp.Expr] = {b_sym: rim_val, k_sym: k_plus_val}
    for idx in range(count):
        z_sym = sp.Symbol(f"z{idx}", real=True)
        val = mode_values[idx] if (mode_values and idx in mode_values) else sp.Rational(idx + 1, 5)
        subs[z_sym] = val
    m_eval = m_b.subs(subs).applyfunc(sp.Rational)
    m_int, scale = rational_matrix_to_scaled_int(m_eval)
    dim = m_eval.rows
    info = bareiss_rank_and_minor_int(m_int)
    det_int = bareiss_det_int(m_int)
    pf_int = bareiss_pfaffian_int(m_int) if dim % 2 == 0 else 0
    return {
        "dim": dim,
        "rank": info["rank"],
        "minor_det_int": info["minor_det"],
        "det_int": det_int,
        "pf_int": pf_int,
        "scale": scale,
        "det_rat": sp.Rational(det_int, scale**dim),
        "pf_rat": sp.Rational(pf_int, scale ** (dim // 2)) if dim % 2 == 0 else sp.Integer(0),
    }
