"""Part I: True N = infinity continuum coercivity certificates and exact-rational bounds.

Upgrades Audit 27's finite-matrix coercivity checks to true infinite-dimensional
(N = infinity) continuum operator lower bounds across three models from the campaign:
  1. Audit 27's Gibbs-Jensen focusing minorant q_lambda (lambda = 1/2) in Liouville
     coordinates, certifying nu_1^{cont} via Resolved-Tail Schur complement (mpmath.iv
     Cholesky + exact rational LDL^T/Bareiss) with rigorous 5th-order TaylorIV quadrature.
  2. Chandrasekaran arXiv:2611.34924v4 Sec. 5.3 / App. D.3 radiative quadratic form Q_j[h]
     (and Ageev arXiv:2612.15375v1 App. D higher-dimensional scalar factorization):
       - Exact-rational completed-square identity on fixed-endpoint normal connection,
       - Exact closed-form Volterra inverse proving full-H_0^1([eps, 1]) coercivity
         without fixing varpi_j(1) = 0,
       - True N = infinity Resolved-Tail Schur-complement symplectic gap certification,
       - Exact-rational weighted completed-square (Bernstein W(v) > 0) lower bound +
         weighted-residual negative-index (Sylvester inertia) two-sided continuum bracket.
  3. Romero P06 (Zenodo 10.5281/zenodo.24733337) Dirichlet-Poisson filtered chiral clock:
       - Unfiltered (eta = 0) logarithmic non-Hilbert-Schmidt Shale-Stinespring divergence,
       - Filtered (eta > 0) true N = infinity coercivity D +- B_eta >= c_+- diag(n) and
         compact resolvent via Resolved-Tail Schur complement,
       - Vacuum-shift concentration scaling c / eta(c) -> 0.
"""

from __future__ import annotations

from fractions import Fraction
import math
from typing import Sequence

import mpmath as mp
import numpy as np
import sympy as sp

from certified_linalg import (
    TaylorIV,
    certify_rational_negative_index,
    certify_rational_spd,
    certify_schur_continuum_coercivity,
    certified_integrate_iv,
    interval_matrix_to_rational_lower_bound,
    iv_cholesky_certify,
    taylor_exp,
    taylor_sin_cos,
)


# ---------------------------------------------------------------------------
# 1. Gibbs-Jensen focusing minorant q_{1/2} (true N = infinity continuum gap)
# ---------------------------------------------------------------------------

def jensen_half_liouville_length_iv(eps: Fraction) -> mp.iv.mpf:
    """Certified interval for L_{1/2} = int_eps^1 dv / (v W_{1/2}(v)) = 2 a artanh(a).

    Here a = sqrt(1 - eps) and W_{1/2}(v) = sqrt((1 - v) / (1 - eps)).
    """
    eps_iv = mp.iv.mpf(eps.numerator) / mp.iv.mpf(eps.denominator)
    om = mp.iv.mpf(1) - eps_iv
    a = mp.iv.sqrt(om)
    return 2 * a * mp.iv.log((1 + a) / (1 - a)) / 2  # a * log((1+a)/(1-a))


def jensen_half_audit27_analytic_floor_iv(eps: Fraction) -> mp.iv.mpf:
    """Audit 27's cut-independent analytic floor pi * eps / tau_{1/2} in mpmath.iv."""
    # tau_{1/2} = 2(1 - eps) - (2/3)(1 - eps)^2
    om = Fraction(1) - eps
    tau_q = 2 * om - Fraction(2, 3) * om * om
    eps_iv = mp.iv.mpf(eps.numerator) / mp.iv.mpf(eps.denominator)
    tau_iv = mp.iv.mpf(tau_q.numerator) / mp.iv.mpf(tau_q.denominator)
    return mp.iv.pi * eps_iv / tau_iv


def _jensen_half_liouville_blocks_iv(
    eps: Fraction,
    n_resolved: int,
    panels: int = 48,
) -> dict[str, object]:
    """Assemble certified mpmath.iv symplectic matrix A_RR and Parseval tail bound beta_W.

    In the Liouville coordinate x(y) = L - 2 a artanh(a y) (y in [0, 1], v = 1 - a^2 y^2,
    dx = 2 a^2 / v dy), the kinetic form q_{1/2}[h] = int_0^L (h_x)^2 dx is the EXACT
    identity operator K = I in the basis psi_n(x) = (L / (n pi)) sqrt(2/L) sin(n pi x / L),
    psi_n'(x) = sqrt(2/L) cos(n pi x / L) = c_n(x), c_0(x) = 1 / sqrt(L).
    The symplectic pairing W = i A has real skew-symmetric entries
      A_{mn} = (1/2) * ( (L / (n pi)) <rho c_m, s_n> - (L / (m pi)) <rho s_m, c_n> ),
    where rho = v^2. All integrals are enclosed rigorously with 5th-order TaylorIV jets.
    """
    eps_iv = mp.iv.mpf(eps.numerator) / mp.iv.mpf(eps.denominator)
    om = mp.iv.mpf(1) - eps_iv
    a = mp.iv.sqrt(om)
    L = jensen_half_liouville_length_iv(eps)
    pi_iv = mp.iv.pi
    inv_sqrt_L = mp.iv.mpf(1) / mp.iv.sqrt(L)
    sqrt_2_L = mp.iv.sqrt(mp.iv.mpf(2) / L)
    pi_over_L = pi_iv / L

    # Integrate directly in normalized Liouville coordinate u = x / L in [0, 1], where
    #   v(u) = sech^2(L (1 - u) / (2 a)),   rho(u) = v(u)^2 = sech^4(L (1 - u) / (2 a)),
    #   dx = L du,  and  c_m(u) = sqrt(2/L) cos(m pi u),  s_m(u) = sqrt(2/L) sin(m pi u).
    # This eliminates the 1/v stretching near y = 1 and keeps every derivative uniform on [0, 1]!
    N0 = n_resolved
    half_L_over_a = L / (2 * a)
    two_iv = mp.iv.mpf(2)
    sqrt_2_iv = mp.iv.sqrt(two_iv)

    def integrand_jets(u: TaylorIV) -> list[TaylorIV]:
        w = (TaylorIV.const(1) - u) * half_L_over_a
        ew = taylor_exp(w)
        emw = taylor_exp(-w)
        cosh_w = (ew + emw) * mp.iv.mpf("0.5")
        v = TaylorIV.const(1) / (cosh_w * cosh_w)
        rho = v * v
        theta1 = u * pi_iv
        s1, c1 = taylor_sin_cos(theta1)
        sines: list[TaylorIV] = [TaylorIV.const(0), s1]
        cosines: list[TaylorIV] = [TaylorIV.const(1), c1]
        for _ in range(2, N0 + 1):
            sprev, cprev = sines[-1], cosines[-1]
            sines.append(sprev * c1 + cprev * s1)
            cosines.append(cprev * c1 - sprev * s1)
        # Note: (2/L) * L du = 2 du!
        rho_du = rho * two_iv
        rho2_du = (rho * rho) * two_iv
        out: list[TaylorIV] = []
        # 1. ||rho c_m||^2 = 2 int_0^1 rho^2 cos^2(m pi u) du
        for m in range(1, N0 + 1):
            out.append(rho2_du * (cosines[m] * cosines[m]))
        # 2. ||rho s_m||^2 = 2 int_0^1 rho^2 sin^2(m pi u) du
        for m in range(1, N0 + 1):
            out.append(rho2_du * (sines[m] * sines[m]))
        # 3. <rho c_m, s_n> = 2 int_0^1 rho cos(m pi u) sin(n pi u) du
        for m in range(1, N0 + 1):
            rcm = rho_du * cosines[m]
            for n in range(1, N0 + 1):
                out.append(rcm * sines[n])
        # 4. <rho s_m, c_0> = sqrt(2) int_0^1 rho sin(m pi u) du
        for m in range(1, N0 + 1):
            out.append((rho * sines[m]) * sqrt_2_iv)
        return out

    vals = certified_integrate_iv(integrand_jets, mp.iv.mpf(0), mp.iv.mpf(1), panels=panels)
    norm2_rc = vals[0:N0]
    norm2_rs = vals[N0 : 2 * N0]
    cs_flat = vals[2 * N0 : 2 * N0 + N0 * N0]
    sc0 = vals[2 * N0 + N0 * N0 : 2 * N0 + N0 * N0 + N0]
    CS = [[cs_flat[i * N0 + j] for j in range(N0)] for i in range(N0)]

    inv_mpi = [L / ((m + 1) * pi_iv) for m in range(N0)]
    A_RR = [[mp.iv.mpf(0) for _ in range(N0)] for _ in range(N0)]
    for i in range(N0):
        for j in range(N0):
            # A_{ij} = (1/2) * (inv_mpi[j] * <rho c_i, s_j> - inv_mpi[i] * <rho c_j, s_i>)
            A_RR[i][j] = (inv_mpi[j] * CS[i][j] - inv_mpi[i] * CS[j][i]) / 2

    # Rigorous Parseval upper bound on ||W_RT||_HS:
    # Piece 1: (1/2) * (L / ((N0 + 1) pi)) * sqrt(sum_m (||rho c_m||^2 - sum_{n=1}^{N0} <rho c_m, s_n>^2))
    tail_cs_sum_hi = mp.iv.mpf(0)
    for i in range(N0):
        row_sq = mp.iv.mpf(0)
        for j in range(N0):
            row_sq = row_sq + CS[i][j] * CS[i][j]
        rem = norm2_rc[i] - row_sq
        rem_hi = rem.b if rem.b > 0 else mp.mpf(0)
        tail_cs_sum_hi = tail_cs_sum_hi + mp.iv.mpf([rem_hi, rem_hi])
    beta_w1 = (L / (2 * (N0 + 1) * pi_iv)) * mp.iv.sqrt(tail_cs_sum_hi)

    # Piece 2: (1/2) * sqrt(sum_m (L/(m pi))^2 * (||rho s_m||^2 - <rho s_m, c_0>^2 - sum_{n=1}^{N0} <rho c_n, s_m>^2))
    tail_sc_sum_hi = mp.iv.mpf(0)
    for i in range(N0):
        row_sq = sc0[i] * sc0[i]
        for j in range(N0):
            row_sq = row_sq + CS[j][i] * CS[j][i]
        rem = norm2_rs[i] - row_sq
        rem_hi = rem.b if rem.b > 0 else mp.mpf(0)
        tail_sc_sum_hi = tail_sc_sum_hi + (inv_mpi[i] * inv_mpi[i]) * mp.iv.mpf([rem_hi, rem_hi])
    beta_w2 = mp.iv.sqrt(tail_sc_sum_hi) / 2
    beta_W = beta_w1 + beta_w2

    return {
        "L": L,
        "A_RR": A_RR,
        "beta_W": beta_W,
        "beta_w1": beta_w1,
        "beta_w2": beta_w2,
        "n_resolved": N0,
    }


def certify_jensen_minorant_continuum_gap(
    eps: Fraction = Fraction(1, 5),
    target_nu: Fraction = Fraction(42, 10),
    n_resolved: int = 12,
    panels: int = 40,
    rational_bits: int = 40,
) -> dict[str, object]:
    """Certify nu_1^{cont}(q_{1/2}, Omega) >= target_nu on ALL of H_0^1([eps, 1]) (N = infinity).

    Because K = I identically in the Liouville coordinate x(v), for every nu > 0 with
      tau_tail(nu) = 1 - nu * L / ((N_0 + 1) * pi) > 0,
    setting gamma(nu) = (nu * beta_W)^2 / tau_tail(nu), strict positivity of the N_0 x N_0
    real symmetric matrix
      M_R(nu) = (1 - gamma(nu))^2 I_R - nu^2 A_RR^T A_RR > 0
    is an EXACT biconditional for (1 - gamma(nu)) I_R - i nu A_RR > 0, and by Theorem I.1
    proves q_{1/2}[h] + q_{1/2}[g] >= nu * |Omega(h, g)| for ALL h, g in H_0^1([eps, 1]).

    Also computes a certified Rayleigh-Ritz upper bound nu_upper_iv using the leading
    singular vector of A_RR, bracketing the true continuum gap nu_1^{cont} from both sides.
    """
    blocks = _jensen_half_liouville_blocks_iv(eps, n_resolved=n_resolved, panels=panels)
    L = blocks["L"]
    A_RR = blocks["A_RR"]
    beta_W = blocks["beta_W"]
    N0 = n_resolved
    nu_iv = mp.iv.mpf(target_nu.numerator) / mp.iv.mpf(target_nu.denominator)
    tau_tail = mp.iv.mpf(1) - nu_iv * L / ((N0 + 1) * mp.iv.pi)
    if not (tau_tail.a > 0):
        return {"certified": False, "reason": "tail_floor_nonpositive", "tau_tail_lower": tau_tail.a}
    beta_total = nu_iv * mp.iv.mpf([beta_W.b, beta_W.b])
    gamma_iv = (beta_total * beta_total) / mp.iv.mpf([tau_tail.a, tau_tail.a])
    c_iv = mp.iv.mpf(1) - mp.iv.mpf([gamma_iv.b, gamma_iv.b])
    if not (c_iv.a > 0):
        return {"certified": False, "reason": "schur_margin_nonpositive", "c_lower": c_iv.a}
    c_sq = c_iv * c_iv
    nu_sq = nu_iv * nu_iv
    # Build real symmetric M_R = c^2 I - nu^2 A_RR^T A_RR in mpmath.iv.
    M_iv = [[mp.iv.mpf(0) for _ in range(N0)] for _ in range(N0)]
    for i in range(N0):
        for j in range(i, N0):
            s = mp.iv.mpf(0)
            for k in range(N0):
                s = s + A_RR[k][i] * A_RR[k][j]
            val = (c_sq if i == j else mp.iv.mpf(0)) - nu_sq * s
            M_iv[i][j] = val
            M_iv[j][i] = val
    iv_res = iv_cholesky_certify(M_iv)
    M_Q, frob_delta = interval_matrix_to_rational_lower_bound(M_iv, denom_bits=rational_bits)
    try:
        rat_res = certify_rational_spd(M_Q)
    except ValueError:
        rat_res = {"certified": False, "pivots": [], "min_pivot": Fraction(0)}

    # Certified variational upper bound on nu_1^{cont} via an explicit real trial pair (u, v)
    # in span{psi_1, ..., psi_{N0}}: nu_1^{cont} <= (||u||^2 + ||v||^2) / |2 u^T A_RR v|!
    A_mid = np.array([[float(A_RR[i][j].mid) for j in range(N0)] for i in range(N0)])
    # Leading singular vector of skew-symmetric A_mid gives optimal real pair (u, v).
    u_svd, _, vt_svd = np.linalg.svd(A_mid)
    u_vec = [mp.iv.mpf(float(x)) for x in u_svd[:, 0]]
    v_vec = [mp.iv.mpf(float(x)) for x in vt_svd[0, :]]
    norm_u2 = sum(x * x for x in u_vec)
    norm_v2 = sum(x * x for x in v_vec)
    pair_iv = mp.iv.mpf(0)
    for i in range(N0):
        for j in range(N0):
            pair_iv = pair_iv + u_vec[i] * A_RR[i][j] * v_vec[j]
    # Because u and v are finite combinations of psi_1..psi_{N0} in H_0^1([eps,1]),
    # (||u||^2 + ||v||^2) / (2 |u^T A_RR v|) is a RIGOROUS upper bound on nu_1^{cont}!
    abs_pair = abs(pair_iv)
    nu_upper_iv = (norm_u2 + norm_v2) / (2 * abs_pair)
    audit27_floor = jensen_half_audit27_analytic_floor_iv(eps)
    return {
        "certified": bool(iv_res["certified"] and rat_res["certified"]),
        "target_nu": target_nu,
        "nu_upper_iv": nu_upper_iv,
        "audit27_floor_iv": audit27_floor,
        "improvement_factor_lower": float(mp.mpf(target_nu.numerator) / target_nu.denominator / audit27_floor.b),
        "L_iv": L,
        "beta_W_upper": beta_W.b,
        "tau_tail_lower": tau_tail.a,
        "gamma_upper": gamma_iv.b,
        "iv_cholesky": iv_res,
        "rational_ldlt": rat_res,
        "rational_frob_delta": frob_delta,
        "n_resolved": N0,
    }


# ---------------------------------------------------------------------------
# 2. v4 Sec. 5.3 Q_j[h] radial form, Volterra inverse, and exact-rational bracket
# ---------------------------------------------------------------------------

def v4_tj_squared(j: int) -> Fraction:
    """Tensor-to-vector divergence eigenvalue t_j^2 = (j - 1)(j + 2) / 2 (v4 Eq. 5.x)."""
    if j < 2:
        raise ValueError("Graviton tensor harmonics require j >= 2")
    return Fraction((j - 1) * (j + 2), 2)


def verify_v4_completed_square_symbolic() -> dict[str, object]:
    """Verify symbolically the v4 Sec. 5.3 completed-square identity & Ageev App. D factorization.

    1. 4D (m = 2) v4 Sec. 5.3 normal connection varpi_j = -(t_j/2)(h - 2 v^{-2} int_eps^v w h dw):
       In x = log v with Z(x) = e^{-3x/2} int_eps^{e^x} w h(w) dw,
         e^{x/2} h = (d_x + 3/2) Z,   e^{x/2} varpi_j = -(t_j/2)(d_x - 1/2) Z.
       Integrating by parts for Z = Z' = 0 at endpoints yields the exact identity
         int |varpi_j|^2 dv - (t_j^2 / 36) int |h|^2 dv = (2 t_j^2 / 9) int |Z'(x)|^2 dx >= 0.
    2. Higher-dimensional Ageev arXiv:2612.15375v1 App. D Eq. (bh:scalar-factorization):
       For every spatial dimension m >= 2 (with p = (m-1)/2, q = (m+1)/2, c = (m-3)/2),
         (xi^2 + p^2)(xi^2 + q^2) + [2(m-1)(lam - m)/m](xi^2 + p^2) - [(m-2)lam/m](xi^2 + q^2)
         == (xi^2 + p^2 + lam)(xi^2 + c^2) >= 0.
    3. Exact closed-form Volterra inverse on ALL of L^2([eps, 1]) without varpi_j(1) = 0:
       If g = h - 2 v^{-2} int_eps^v w h(w) dw, then h(v) = g(v) + 2 int_eps^v (g(w)/w) dw.
    """
    x, v, eps_s, xi, m_s, lam_s = sp.symbols("x v eps xi m lam", positive=True)
    # 1. Exact density-level completed square in Z(x) and Z'(x):
    Z = sp.Function("Z")(x)
    Zp = sp.diff(Z, x)
    # (Z' - Z/2)^2 - (1/9)(Z' + 3Z/2)^2 = (8/9) Z'^2 - (4/3) Z Z' = (8/9) Z'^2 - (2/3) d/dx (Z^2)
    lhs_density = sp.expand((Zp - Z / 2) ** 2 - sp.Rational(1, 9) * (Zp + sp.Rational(3, 2) * Z) ** 2)
    rhs_density = sp.expand(sp.Rational(8, 9) * Zp**2 - sp.Rational(2, 3) * sp.diff(Z**2, x))
    m2_identity_zero = sp.simplify(lhs_density - rhs_density) == 0

    # 2. Ageev App. D scalar-sector factorization for general symbolic m and specific m=2,3,4,5:
    p = (m_s - 1) / 2
    q = (m_s + 1) / 2
    c = (m_s - 3) / 2
    ageev_lhs = (
        (xi**2 + p**2) * (xi**2 + q**2)
        + 2 * (m_s - 1) * (lam_s - m_s) / m_s * (xi**2 + p**2)
        - (m_s - 2) * lam_s / m_s * (xi**2 + q**2)
    )
    ageev_rhs = (xi**2 + p**2 + lam_s) * (xi**2 + c**2)
    ageev_diff_zero = sp.simplify(sp.expand(ageev_lhs - ageev_rhs)) == 0
    dim_checks = {}
    for m_val in (2, 3, 4, 5):
        dim_checks[m_val] = sp.simplify(ageev_lhs.subs(m_s, m_val) - ageev_rhs.subs(m_s, m_val)) == 0

    # 3. Exact Volterra inverse check on a generic polynomial family g(v) = a0 + a1*v + a2*v^2:
    a0, a1, a2, w = sp.symbols("a0 a1 a2 w")
    g_poly = a0 + a1 * v + a2 * v**2
    h_rec = g_poly + 2 * sp.integrate(g_poly.subs(v, w) / w, (w, eps_s, v))
    g_back = sp.simplify(h_rec - 2 / v**2 * sp.integrate(w * h_rec.subs(v, w), (w, eps_s, v)))
    volterra_inverse_exact = sp.simplify(g_back - g_poly) == 0

    return {
        "m2_completed_square_exact": m2_identity_zero,
        "ageev_general_m_exact": ageev_diff_zero,
        "ageev_dim_checks": dim_checks,
        "volterra_inverse_exact": volterra_inverse_exact,
        "fixed_endpoint_mass_constant": Fraction(1, 36),
    }


def v4_volterra_inverse_norm_iv(eps: Fraction) -> mp.iv.mpf:
    """Certified upper bound C_inv(eps) = 1 + 2 sqrt(1/eps - 1 - ln(1/eps)) on ||I + 2 K~||_op.

    Applies to ALL h in H_0^1([eps, 1]) WITHOUT assuming varpi_j(1) = 0, yielding
      Q_j[h] >= (1/8) int_eps^1 v^2 |h'|^2 dv + (t_j^2 / (4 C_inv(eps)^2)) int_eps^1 |h|^2 dv.
    """
    eps_iv = mp.iv.mpf(eps.numerator) / mp.iv.mpf(eps.denominator)
    inv_eps = mp.iv.mpf(1) / eps_iv
    hs_sq = inv_eps - mp.iv.mpf(1) - mp.iv.log(inv_eps)
    return mp.iv.mpf(1) + 2 * mp.iv.sqrt(hs_sq)


def certify_v4_qj_continuum_symplectic_gap(
    j: int,
    eps: Fraction = Fraction(1, 5),
    target_nu: Fraction = Fraction(1, 1),
    fixed_varpi_endpoint: bool = True,
    n_resolved: int = 10,
    panels: int = 36,
    rational_bits: int = 40,
) -> dict[str, object]:
    """Certify true N = infinity symplectic gap nu_1(Q_j, Omega) >= target_nu on H_0^1([eps, 1]).

    Uses the rigorously proved local minorant Q_j[h] >= Q_j^{loc}[h] where
      Q_j^{loc}[h] = (1/8) int_eps^1 v^2 |h'|^2 dv + c_j int_eps^1 |h|^2 dv,
    with c_j = t_j^2 / 36 (if varpi_j(1) = 0) or c_j = t_j^2 / (4 C_inv(eps)^2) (general H_0^1).
    In Liouville coordinate x(v) = 8(1/eps - 1/v) in [0, L_eps], L_eps = 8(1/eps - 1):
      Q_j^{loc}[h] = int_0^{L_eps} (|h_x|^2 + (c_j/8) v(x)^2 |h|^2) dx,
      Omega(h, g)  = int_0^{L_eps} v(x)^2 (h_x g - g_x h) dx.
    Rescaling basis psi_n by d_n = sqrt(1 + c_j eps^2 L_eps^2 / (8 n^2 pi^2)) makes the
    diagonal part identically I, leaving a trace-class positive remainder R_j (weight v^2 - eps^2)
    and compact symplectic operator W = i A. Certifies the 2 N_0 x 2 N_0 real symmetric Schur
    complement via BOTH `mpmath.iv` Cholesky AND exact-rational LDL^T / Bareiss!
    """
    tj2 = v4_tj_squared(j)
    tj2_iv = mp.iv.mpf(tj2.numerator) / mp.iv.mpf(tj2.denominator)
    eps_iv = mp.iv.mpf(eps.numerator) / mp.iv.mpf(eps.denominator)
    if fixed_varpi_endpoint:
        c_j = tj2_iv / mp.iv.mpf(36)
    else:
        c_inv = v4_volterra_inverse_norm_iv(eps)
        c_j = tj2_iv / (4 * c_inv * c_inv)

    L_q = 8 * (Fraction(1) / eps - Fraction(1))
    L = mp.iv.mpf(L_q.numerator) / mp.iv.mpf(L_q.denominator)
    pi_iv = mp.iv.pi
    N0 = n_resolved
    # Normalization weights d_n = sqrt(1 + c_j * eps^2 * L^2 / (8 n^2 pi^2)) for n = 1..N0+1
    d_weights = [
        mp.iv.sqrt(mp.iv.mpf(1) + c_j * (eps_iv * eps_iv) * (L * L) / (8 * (n * n) * (pi_iv * pi_iv)))
        for n in range(1, N0 + 2)
    ]
    d_R = d_weights[:N0]
    d_tail_first = d_weights[N0]  # d_{N0+1}
    inv_mpi = [L / ((m + 1) * pi_iv) for m in range(N0)]
    inv_sqrt_L = mp.iv.mpf(1) / mp.iv.sqrt(L)
    sqrt_2_L = mp.iv.sqrt(mp.iv.mpf(2) / L)
    two_over_L = mp.iv.mpf(2) / L

    # Integrate in normalized coordinate u = x / L in [0, 1], so x = L*u, dx = L du,
    # v(u) = 1 / (1/eps - L*u/8) = eps / (1 - (1 - eps) u).
    om = mp.iv.mpf(1) - eps_iv
    eps2 = eps_iv * eps_iv

    def integrand_jets(u: TaylorIV) -> list[TaylorIV]:
        v = TaylorIV.const(eps_iv) / (TaylorIV.const(1) - u * om)
        rho = v * v
        delta_rho = rho - TaylorIV.const(eps2)
        theta1 = u * pi_iv
        s1, c1 = taylor_sin_cos(theta1)
        sines: list[TaylorIV] = [TaylorIV.const(0), s1]
        cosines: list[TaylorIV] = [TaylorIV.const(1), c1]
        for _ in range(2, N0 + 1):
            sprev, cprev = sines[-1], cosines[-1]
            sines.append(sprev * c1 + cprev * s1)
            cosines.append(cprev * c1 - sprev * s1)
        # dx = L du, and (2/L) * L = 2!
        two_iv = mp.iv.mpf(2)
        rho_du = rho * two_iv
        rho2_du = (rho * rho) * two_iv
        drho_du = delta_rho * two_iv
        drho2_du = (delta_rho * delta_rho) * two_iv
        out: list[TaylorIV] = []
        # 1. ||rho c_m||^2 (N0)
        for m in range(1, N0 + 1):
            out.append(rho2_du * (cosines[m] * cosines[m]))
        # 2. ||rho s_m||^2 (N0)
        for m in range(1, N0 + 1):
            out.append(rho2_du * (sines[m] * sines[m]))
        # 3. ||(rho - eps^2) s_m||^2 (N0)
        for m in range(1, N0 + 1):
            out.append(drho2_du * (sines[m] * sines[m]))
        # 4. <rho c_m, s_n> (N0 * N0)
        for m in range(1, N0 + 1):
            rcm = rho_du * cosines[m]
            for n in range(1, N0 + 1):
                out.append(rcm * sines[n])
        # 5. <rho s_m, c_0> (N0) -> sqrt(2) * int_0^1 rho sin(m pi u) du
        pref0 = mp.iv.sqrt(two_iv)
        for m in range(1, N0 + 1):
            out.append((rho * sines[m]) * pref0)
        # 6. <(rho - eps^2) s_m, s_n> for m <= n (N0*(N0+1)/2)
        for m in range(1, N0 + 1):
            dsm = drho_du * sines[m]
            for n in range(m, N0 + 1):
                out.append(dsm * sines[n])
        return out

    vals = certified_integrate_iv(integrand_jets, mp.iv.mpf(0), mp.iv.mpf(1), panels=panels)
    idx = 0
    norm2_rc = vals[idx : idx + N0]
    idx += N0
    norm2_rs = vals[idx : idx + N0]
    idx += N0
    norm2_drs = vals[idx : idx + N0]
    idx += N0
    cs_flat = vals[idx : idx + N0 * N0]
    idx += N0 * N0
    sc0 = vals[idx : idx + N0]
    idx += N0
    CS = [[cs_flat[i * N0 + j] for j in range(N0)] for i in range(N0)]
    DSS = [[mp.iv.mpf(0) for _ in range(N0)] for _ in range(N0)]
    for i in range(N0):
        for j in range(i, N0):
            DSS[i][j] = vals[idx]
            DSS[j][i] = vals[idx]
            idx += 1

    # Assemble rescaled resolved matrices R_tilde_RR (symmetric PSD) and A_tilde_RR (skew).
    R_RR = [[mp.iv.mpf(0) for _ in range(N0)] for _ in range(N0)]
    A_RR = [[mp.iv.mpf(0) for _ in range(N0)] for _ in range(N0)]
    for i in range(N0):
        for j in range(N0):
            R_RR[i][j] = (c_j / 8) * (inv_mpi[i] * inv_mpi[j]) / (d_R[i] * d_R[j]) * DSS[i][j]
            A_RR[i][j] = (inv_mpi[j] * CS[i][j] - inv_mpi[i] * CS[j][i]) / (2 * d_R[i] * d_R[j])

    # Certified Parseval cross-coupling bounds beta_R and beta_W:
    # 1. ||(R_tilde)_RT||_HS:
    tail_r_sq_hi = mp.iv.mpf(0)
    tail_factor_r = (c_j / 8) * (L / ((N0 + 1) * pi_iv)) / d_tail_first
    for i in range(N0):
        row_sq = mp.iv.mpf(0)
        for j in range(N0):
            row_sq = row_sq + DSS[i][j] * DSS[i][j]
        rem = norm2_drs[i] - row_sq
        rem_hi = rem.b if rem.b > 0 else mp.mpf(0)
        w_i = tail_factor_r * inv_mpi[i] / d_R[i]
        tail_r_sq_hi = tail_r_sq_hi + (w_i * w_i) * mp.iv.mpf([rem_hi, rem_hi])
    beta_R = mp.iv.sqrt(tail_r_sq_hi)

    # 2. ||(W_tilde)_RT||_HS:
    tail_w1_sq_hi = mp.iv.mpf(0)
    tail_w2_sq_hi = mp.iv.mpf(0)
    tail_factor_w1 = L / (2 * (N0 + 1) * pi_iv * d_tail_first)
    for i in range(N0):
        row_cs_sq = mp.iv.mpf(0)
        row_sc_sq = sc0[i] * sc0[i]
        for j in range(N0):
            row_cs_sq = row_cs_sq + CS[i][j] * CS[i][j]
            row_sc_sq = row_sc_sq + CS[j][i] * CS[j][i]
        rem_cs = norm2_rc[i] - row_cs_sq
        rem_sc = norm2_rs[i] - row_sc_sq
        rem_cs_hi = rem_cs.b if rem_cs.b > 0 else mp.mpf(0)
        rem_sc_hi = rem_sc.b if rem_sc.b > 0 else mp.mpf(0)
        w1_i = tail_factor_w1 / d_R[i]
        w2_i = inv_mpi[i] / (2 * d_R[i] * d_tail_first)
        tail_w1_sq_hi = tail_w1_sq_hi + (w1_i * w1_i) * mp.iv.mpf([rem_cs_hi, rem_cs_hi])
        tail_w2_sq_hi = tail_w2_sq_hi + (w2_i * w2_i) * mp.iv.mpf([rem_sc_hi, rem_sc_hi])
    beta_W = mp.iv.sqrt(tail_w1_sq_hi) + mp.iv.sqrt(tail_w2_sq_hi)

    # Tail floor: (I + R_tilde - nu W_tilde)_TT >= (1 - nu * L / ((N0 + 1) pi * d_{N0+1})) I_T
    # (using R_tilde >= 0 and ||psi_T'|| <= ||x_T|| since d_n >= 1, ||psi_T|| <= (L/((N0+1)pi d_{N0+1})) ||x_T||).
    nu_iv = mp.iv.mpf(target_nu.numerator) / mp.iv.mpf(target_nu.denominator)
    tau_tail = mp.iv.mpf(1) - nu_iv * L / ((N0 + 1) * pi_iv * d_tail_first)
    # Cross-coupling norm: since R_RT is real and -nu W_RT is purely imaginary,
    # ||R_RT - nu W_RT||_HS^2 = ||R_RT||_HS^2 + nu^2 ||W_RT||_HS^2!
    beta_total = mp.iv.sqrt(
        mp.iv.mpf([beta_R.b, beta_R.b]) ** 2 + (nu_iv * mp.iv.mpf([beta_W.b, beta_W.b])) ** 2
    )
    # Build 2 N_0 x 2 N_0 real symmetric resolved matrix [[I + R_RR, nu A_RR], [-nu A_RR, I + R_RR]]
    # representing the complex Hermitian resolved block (I + R_RR) - i nu A_RR!
    dim2 = 2 * N0
    H_RR = [[mp.iv.mpf(0) for _ in range(dim2)] for _ in range(dim2)]
    for i in range(N0):
        for j in range(N0):
            c_ij = R_RR[i][j] + (mp.iv.mpf(1) if i == j else mp.iv.mpf(0))
            H_RR[i][j] = c_ij
            H_RR[i + N0][j + N0] = c_ij
            a_ij = nu_iv * A_RR[i][j]
            H_RR[i][j + N0] = a_ij
            H_RR[j + N0][i] = a_ij  # since A_RR^T = -A_RR, (-nu A_RR)_{ji} = +nu A_RR_{ij}!

    cert = certify_schur_continuum_coercivity(
        H_RR,
        beta_upper_iv=beta_total,
        tau_tail_lower_iv=tau_tail,
        target_lambda=mp.iv.mpf(0),
        rational_bits=rational_bits,
    )
    analytic_floor_iv = mp.iv.sqrt(c_j / 2)  # exact AM-GM floor: (1/8) v^2 h'^2 + c_j g^2 >= sqrt(c_j / 2) v^2 |h' g|
    return {
        "certified": cert["certified"],
        "j": j,
        "target_nu": target_nu,
        "fixed_varpi_endpoint": fixed_varpi_endpoint,
        "analytic_floor_iv": analytic_floor_iv,
        "beta_R_upper": beta_R.b,
        "beta_W_upper": beta_W.b,
        "tau_tail_lower": tau_tail.a,
        "schur_cert": cert,
    }


# ---------------------------------------------------------------------------
# 2b. Exact-rational completed-square (Bernstein W > 0) + negative-index bracket
# ---------------------------------------------------------------------------

def _power_to_bernstein(coeffs: Sequence[Fraction]) -> list[Fraction]:
    """Convert exact polynomial p(u) = sum_{k=0}^d coeffs[k] u^k to Bernstein basis on [0, 1].

    Uses the exact identity u^k = sum_{j=k}^d [C(j, k) / C(d, k)] * B_{j, d}(u), where
    B_{j, d}(u) = C(d, j) u^j (1 - u)^{d - j} >= 0 on [0, 1].
    """
    d = len(coeffs) - 1
    out = [Fraction(0) for _ in range(d + 1)]
    for k, ck in enumerate(coeffs):
        if ck == 0:
            continue
        denom = math.comb(d, k)
        for j in range(k, d + 1):
            out[j] += ck * Fraction(math.comb(j, k), denom)
    return out


def _poly_add(a: Sequence[Fraction], b: Sequence[Fraction]) -> list[Fraction]:
    n = max(len(a), len(b))
    return [
        (a[i] if i < len(a) else Fraction(0)) + (b[i] if i < len(b) else Fraction(0))
        for i in range(n)
    ]


def _poly_mul(a: Sequence[Fraction], b: Sequence[Fraction]) -> list[Fraction]:
    out = [Fraction(0) for _ in range(len(a) + len(b) - 1)]
    for i, ai in enumerate(a):
        for j, bj in enumerate(b):
            out[i + j] += ai * bj
    return out


def _poly_diff(a: Sequence[Fraction]) -> list[Fraction]:
    if len(a) <= 1:
        return [Fraction(0)]
    return [a[k] * k for k in range(1, len(a))]


def _poly_scale(a: Sequence[Fraction], s: Fraction) -> list[Fraction]:
    return [x * s for x in a]


def _poly_integrate_01(a: Sequence[Fraction]) -> Fraction:
    """Exact int_0^1 sum_k a_k u^k du = sum_k a_k / (k + 1)."""
    return sum(ak / (k + 1) for k, ak in enumerate(a))


def _elevate_bernstein(b_coeffs: Sequence[Fraction], steps: int) -> list[Fraction]:
    """Exact Bernstein degree elevation (multiplying by (u + (1 - u))^steps === 1)."""
    cur = list(b_coeffs)
    for _ in range(steps):
        d = len(cur) - 1
        cur = [
            (Fraction(i, d + 1) * cur[i - 1] if i > 0 else Fraction(0))
            + (Fraction(d + 1 - i, d + 1) * cur[i] if i <= d else Fraction(0))
            for i in range(d + 2)
        ]
    return cur


def _default_radial_weight_q_poly() -> list[Fraction]:
    """Exact rational degree-6 approximation to cos(pi(u - 1/2)) + 1/500 on u in [0, 1]."""
    t_poly = [Fraction(-1, 2), Fraction(1)]
    t2 = _poly_mul(t_poly, t_poly)
    t4 = _poly_mul(t2, t2)
    t6 = _poly_mul(t4, t2)
    q_poly = [Fraction(501, 500)]
    q_poly = _poly_add(q_poly, _poly_scale(t2, Fraction(-4935, 1000)))
    q_poly = _poly_add(q_poly, _poly_scale(t4, Fraction(4059, 1000)))
    q_poly = _poly_add(q_poly, _poly_scale(t6, Fraction(-1335, 1000)))
    return q_poly


def certify_radial_clock_rational_bracket(
    j: int = 2,
    eps: Fraction = Fraction(1, 5),
    lower_mu: Fraction = Fraction(197, 100),
    upper_mu_targets: Sequence[tuple[int, Fraction]] = (
        (1, Fraction(212, 100)),
        (2, Fraction(8, 1)),
        (3, Fraction(18, 1)),
    ),
    q_poly_u: Sequence[Fraction] | None = None,
    basis_dim: int = 5,
    bernstein_elevations: int = 8,
) -> dict[str, object]:
    """Certify a purely exact-rational two-sided continuum eigenvalue bracket on radial L_j.

    Operator on H_0^1([eps, 1]) with generalized weight rho(v) = v^2:
      L_j[h](v) = -(d/dv)((v^2 / 8) h'(v)) + (t_j^2 / 36) h(v),   h(eps) = h(1) = 0.
    1. Exact-rational completed-square LOWER bound (Agmon-Allegretto-Piepenbrink / W > 0):
       Write v(u) = eps + (1 - eps) u for u in [0, 1] and W(v) = Q(u) / v > 0.
       Because -(d/dv)((v^2 / 8)(Q/v)') = -(v / (8 delta^2)) Q''(u) identically,
       the weighted completed-square identity gives for EVERY h in H_0^1([eps, 1]):
         <h, (L_j - lower_mu * rho) h>
           = int_eps^1 (v^2 / 8) W(v)^2 ((h / W)')^2 dv
             + int_eps^1 [P_num(u(v)) / (v^2 Q(u(v)))] * v^2 h(v)^2 dv,
       where P_num(u) = v(u)^2 * (-Q''(u)/(8 delta^2) - lower_mu Q(u)) + (t_j^2 / 36) Q(u).
       Certifying all Bernstein coefficients of Q(u) > 0 and all degree-elevated
       Bernstein coefficients of P_num(u) >= 0 proves lambda_1(L_j; rho) >= lower_mu
       on ALL of H_0^1([eps, 1]) in pure exact rational arithmetic!
    2. Exact-rational weighted-residual NEGATIVE-INDEX certification:
       Assemble the exact rational basis_dim x basis_dim Rayleigh matrices on polynomial
       trial functions phi_a(u) = u (1 - u) u^a in H_0^1([eps, 1]) and certify via exact
       rational LDL^T that R(mu) = A - mu B has at least `k` negative pivots, proving
       ind_-(L_j - mu * rho) >= k, i.e., lambda_k(L_j; rho) < mu!
    """
    tj2 = v4_tj_squared(j)
    pot_const = tj2 / Fraction(36)
    delta = Fraction(1) - eps
    inv_delta2 = Fraction(1) / (delta * delta)

    v_poly = [eps, delta]
    v2_poly = _poly_mul(v_poly, v_poly)

    # 1. Exact-rational completed-square lower bound via Bernstein positivity of Q and P_num:
    Q_poly = [Fraction(c) for c in (q_poly_u if q_poly_u is not None else _default_radial_weight_q_poly())]
    Q_bern = _elevate_bernstein(_power_to_bernstein(Q_poly), min(4, bernstein_elevations))
    q_strictly_pos = all(b > 0 for b in Q_bern)
    Qpp = _poly_diff(_poly_diff(Q_poly))
    bracket_term = _poly_add(
        _poly_scale(Qpp, -Fraction(1, 8) * inv_delta2),
        _poly_scale(Q_poly, -Fraction(lower_mu)),
    )
    P_num = _poly_add(_poly_mul(v2_poly, bracket_term), _poly_scale(Q_poly, pot_const))
    P_bern = _elevate_bernstein(_power_to_bernstein(P_num), bernstein_elevations)
    p_nonneg = all(b >= 0 for b in P_bern)
    lower_certified = bool(q_strictly_pos and p_nonneg)

    # 2. Exact-rational weighted-residual negative-index certification on span{phi_0..phi_{K-1}}:
    K = basis_dim
    basis: list[list[Fraction]] = []
    dbasis: list[list[Fraction]] = []
    for a in range(K):
        p = [Fraction(0)] * (a + 3)
        p[a + 1] = Fraction(1)
        p[a + 2] = Fraction(-1)
        basis.append(p)
        dbasis.append(_poly_diff(p))

    A_full = [[Fraction(0) for _ in range(K)] for _ in range(K)]
    B_full = [[Fraction(0) for _ in range(K)] for _ in range(K)]
    for a in range(K):
        for b in range(a, K):
            kin_poly = _poly_mul(v2_poly, _poly_mul(dbasis[a], dbasis[b]))
            pot_poly = _poly_mul(basis[a], basis[b])
            mass_poly = _poly_mul(v2_poly, pot_poly)
            a_val = _poly_integrate_01(kin_poly) / (8 * delta) + pot_const * delta * _poly_integrate_01(pot_poly)
            b_val = delta * _poly_integrate_01(mass_poly)
            A_full[a][b] = A_full[b][a] = a_val
            B_full[a][b] = B_full[b][a] = b_val

    neg_index_results: list[dict[str, object]] = []
    all_upper_certified = True
    for req_k, mu_u in upper_mu_targets:
        mu_f = Fraction(mu_u)
        R_mat = [[A_full[a][b] - mu_f * B_full[a][b] for b in range(K)] for a in range(K)]
        inertia = certify_rational_negative_index(R_mat)
        ok_k = bool(inertia["certified"] and inertia["n_neg"] >= req_k)
        if not ok_k:
            all_upper_certified = False
        neg_index_results.append(
            {
                "required_k": req_k,
                "mu_upper": mu_f,
                "n_neg": inertia["n_neg"],
                "pivots": inertia["pivots"],
                "certified": ok_k,
            }
        )
    rayleigh_phi0 = A_full[0][0] / B_full[0][0]

    return {
        "certified": bool(lower_certified and all_upper_certified),
        "lower_certified": lower_certified,
        "upper_certified": all_upper_certified,
        "lower_mu": Fraction(lower_mu),
        "upper_mu_1": Fraction(upper_mu_targets[0][1]),
        "rayleigh_phi0": rayleigh_phi0,
        "Q_bernstein": Q_bern,
        "P_bernstein": P_bern,
        "neg_index_results": neg_index_results,
    }


# ---------------------------------------------------------------------------
# 3. Romero P06 Dirichlet-Poisson filtered chiral clock (true N = infinity)
# ---------------------------------------------------------------------------

def _sinc_pi_iv(k: int) -> mp.iv.mpf:
    """Exact mpmath.iv value of sinc(k / 2) = sin(k pi / 2) / (k pi / 2) for integer k >= 1."""
    if k % 2 == 0:
        return mp.iv.mpf(0)
    sign = mp.iv.mpf(1) if (k % 4 == 1) else mp.iv.mpf(-1)
    return sign * mp.iv.mpf(2) / (mp.iv.mpf(k) * mp.iv.pi)


def p06_unfiltered_shale_divergence(
    n_values: Sequence[int] = (16, 32, 64, 128, 256),
    gamma_pair: Fraction = Fraction(1, 2),
) -> dict[str, object]:
    """Certify logarithmic divergence of ||D_0^{-1/2} B_0 D_0^{-1/2}||_HS^2 at eta = 0.

    At filter scale eta = 0, (B_tilde_0)_{mn} = gamma_pair * sinc((m + n) / 2).
    Summing over odd s = m + n = 2j + 1 (which occurs s - 1 = 2j times for 1 <= m, n <= N
    when s <= N + 1) yields:
      sum_{1 <= m, n <= N} |B_tilde_0(m, n)|^2 >= (4 gamma_pair^2 / pi^2) * sum_{j=1}^{floor(N/2)} 2j / (2j + 1)^2,
    which grows strictly logarithmically as (2 gamma_pair^2 / pi^2) log N -> +infinity,
    confirming Romero P06's non-Hilbert-Schmidt / non-closable unfiltered Wick obstruction.
    """
    gp = mp.iv.mpf(gamma_pair.numerator) / mp.iv.mpf(gamma_pair.denominator)
    gp2 = gp * gp
    pi2 = mp.iv.pi * mp.iv.pi
    records: list[dict[str, object]] = []
    for N in n_values:
        # Exact finite-box HS norm squared:
        # Count multiplicity of sum s = m + n with 1 <= m, n <= N: min(s - 1, 2N + 1 - s).
        hs_sq = mp.iv.mpf(0)
        for s in range(3, 2 * N + 1, 2):
            mult = min(s - 1, 2 * N + 1 - s)
            hs_sq = hs_sq + mp.iv.mpf(mult) * (4 * gp2 / (mp.iv.mpf(s * s) * pi2))
        # Exact analytic logarithmic lower bound on the lower triangle m + n <= N + 1:
        # For odd s = 2j + 1 (j >= 1), 2j / (2j + 1)^2 > 1 / (2j + 3) since
        # 2j (2j + 3) - (2j + 1)^2 = 2j - 1 > 0, and
        # sum_{j=1}^M 1 / (2j + 3) >= int_1^{M+1} dx / (2x + 3) = (1/2) log((2M + 5) / 5).
        M = N // 2
        log_lower = (2 * gp2 / pi2) * mp.iv.log(mp.iv.mpf(2 * M + 5) / mp.iv.mpf(5))
        records.append(
            {
                "N": N,
                "hs_sq_iv": hs_sq,
                "log_lower_iv": log_lower,
                "exceeds_log_lower": bool(hs_sq.a > log_lower.b),
            }
        )
    return {
        "records": records,
        "asymptotic_slope_iv": 2 * gp2 / pi2,
        "monotone_increasing": all(
            records[i + 1]["hs_sq_iv"].a > records[i]["hs_sq_iv"].b
            for i in range(len(records) - 1)
        ),
    }


def certify_p06_filtered_chiral_continuum(
    kappa: Fraction = Fraction(1, 2),
    gamma_pair: Fraction = Fraction(1, 2),
    eta: Fraction = Fraction(1, 4),
    target_floor: Fraction = Fraction(1, 4),
    n_resolved: int = 10,
    rational_bits: int = 44,
) -> dict[str, object]:
    """Certify true N = infinity coercivity of Romero P06 filtered chiral clock on l^2(N).

    After diagonal rescaling M = diag(sqrt(1), sqrt(2), ...):
      D_tilde_{mn} = delta_{mn} + (kappa / 2) (delta_{m, n+1} + delta_{m+1, n})
      (B_tilde_eta)_{mn} = gamma_pair * exp(-eta (m + n)) * sinc((m + n) / 2).
    For BOTH signs s in {+1, -1}, certifies
      D_tilde + s B_tilde_eta >= target_floor * I   on ALL of l^2(N),
    which implies the unrescaled operator obeys
      D + s B_eta >= target_floor * diag(1, 2, 3, ...)  (positive definite & compact resolvent!).
    """
    kap = mp.iv.mpf(kappa.numerator) / mp.iv.mpf(kappa.denominator)
    gp = mp.iv.mpf(gamma_pair.numerator) / mp.iv.mpf(gamma_pair.denominator)
    eta_iv = mp.iv.mpf(eta.numerator) / mp.iv.mpf(eta.denominator)
    lam_iv = mp.iv.mpf(target_floor.numerator) / mp.iv.mpf(target_floor.denominator)
    N0 = n_resolved

    # Build resolved N_0 x N_0 blocks D_RR and B_RR in mpmath.iv.
    D_RR = [[mp.iv.mpf(0) for _ in range(N0)] for _ in range(N0)]
    B_RR = [[mp.iv.mpf(0) for _ in range(N0)] for _ in range(N0)]
    for i in range(N0):
        m = i + 1
        D_RR[i][i] = mp.iv.mpf(1)
        if i + 1 < N0:
            D_RR[i][i + 1] = kap / 2
            D_RR[i + 1][i] = kap / 2
        for j in range(N0):
            n = j + 1
            B_RR[i][j] = gp * mp.iv.exp(-eta_iv * (m + n)) * _sinc_pi_iv(m + n)

    # Exact analytic geometric-series tail bounds on B_tilde_eta:
    # Since |sinc((m+n)/2)| <= 2 / (pi (m + n)):
    #   - On T x T (m, n >= N0 + 1): m + n >= 2 N0 + 2, so
    #       ||(B_tilde)_{TT}||_op <= ||(B_tilde)_{TT}||_HS
    #         <= |gp| * (2 / (pi (2 N0 + 2))) * sum_{m >= N0+1} e^{-2 eta m}
    #            (wait: sqrt(sum_{m,n} e^{-2 eta(m+n)}) = sum_{m >= N0+1} e^{-2 eta m}!)
    #   - On R x T (1 <= m <= N0, n >= N0 + 1): m + n >= N0 + 2, so
    #       ||(B_tilde)_{RT}||_HS <= |gp| * (2 / (pi (N0 + 2)))
    #                                * sqrt((sum_{m=1}^{N0} e^{-2 eta m}) * (sum_{n >= N0+1} e^{-2 eta n})).
    q = mp.iv.exp(-2 * eta_iv)
    one_minus_q = mp.iv.mpf(1) - q
    sum_tail = mp.iv.exp(-2 * eta_iv * (N0 + 1)) / one_minus_q
    sum_res = q * (mp.iv.mpf(1) - mp.iv.exp(-2 * eta_iv * N0)) / one_minus_q
    b_tt_norm = abs(gp) * (mp.iv.mpf(2) / (mp.iv.pi * (2 * N0 + 2))) * sum_tail
    b_rt_norm = abs(gp) * (mp.iv.mpf(2) / (mp.iv.pi * (N0 + 2))) * mp.iv.sqrt(sum_res * sum_tail)

    # Tridiagonal Toeplitz D_tilde has exact tail floor 1 - kappa and single cross-coupling entry kappa/2!
    tau_tail = mp.iv.mpf(1) - kap - mp.iv.mpf([b_tt_norm.b, b_tt_norm.b])
    beta_total = kap / 2 + mp.iv.mpf([b_rt_norm.b, b_rt_norm.b])

    certs: dict[str, dict[str, object]] = {}
    for label, sign in (("minus", -1), ("plus", 1)):
        A_RR = [
            [D_RR[i][j] + sign * B_RR[i][j] for j in range(N0)]
            for i in range(N0)
        ]
        certs[label] = certify_schur_continuum_coercivity(
            A_RR,
            beta_upper_iv=beta_total,
            tau_tail_lower_iv=tau_tail,
            target_lambda=lam_iv,
            rational_bits=rational_bits,
        )
    return {
        "certified": bool(certs["minus"]["certified"] and certs["plus"]["certified"]),
        "minus_cert": certs["minus"],
        "plus_cert": certs["plus"],
        "tau_tail_lower": tau_tail.a,
        "beta_total_upper": beta_total.b,
        "b_tt_norm_upper": b_tt_norm.b,
        "b_rt_norm_upper": b_rt_norm.b,
        "target_floor": target_floor,
    }


def p06_vacuum_shift_scaling(
    eta_values: Sequence[float] = (0.2, 0.1, 0.05, 0.025),
    kappa: float = 0.0,
    gamma_pair: float = 0.5,
    c_strength: float = 1.0,
    n_modes: int = 80,
) -> list[dict[str, float]]:
    """Compute Bogoliubov vacuum energy shift Delta E_0(c, eta) showing P06 c/eta scaling.

    For the quadratic chiral clock H = c * sum (D_{mn} a_m^dag a_n + (1/2) B_{mn}(a_m a_n + h.c.)),
    the Bogoliubov symplectic eigenvalues nu_k are the square roots of eigenvalues of
    (D - B)(D + B), and the normal-ordered vacuum energy shift is
      Delta E_0(c, eta) = (c / 2) * sum_k (D_{kk} - nu_k) > 0.
    Because each mode contributes O(e^{-4 eta n} / n) weighted by frequency n,
    Delta E_0(c, eta) scales as Theta(c / eta), diverging if eta ~ c and vanishing
    in the classical limit iff c / eta(c) -> 0 (Romero P06 Sec. 8).
    """
    modes = np.arange(1, n_modes + 1, dtype=float)
    sqrt_m = np.sqrt(modes)
    D = np.diag(modes)
    if kappa != 0.0:
        off = 0.5 * kappa * np.sqrt(modes[:-1] * modes[1:])
        D = D + np.diag(off, 1) + np.diag(off, -1)
    s_mat = modes[:, None] + modes[None, :]
    sinc_mat = np.sinc(s_mat / 2.0)  # numpy sinc(x) = sin(pi x) / (pi x)
    weights = np.outer(sqrt_m, sqrt_m)
    out: list[dict[str, float]] = []
    for eta in eta_values:
        B = gamma_pair * weights * np.exp(-eta * s_mat) * sinc_mat
        A_minus = D - B
        A_plus = D + B
        # Symmetrize via Cholesky of A_minus: eigs(A_minus A_plus) = eigs(L^T A_plus L).
        L = np.linalg.cholesky(A_minus)
        sym_prod = L.T @ A_plus @ L
        nu = np.sqrt(np.linalg.eigvalsh(sym_prod))
        delta_e0 = 0.5 * c_strength * float(np.sum(np.diag(D) - nu))
        out.append(
            {
                "eta": eta,
                "delta_e0": delta_e0,
                "eta_times_delta_e0": eta * delta_e0,
                "min_symplectic_nu": float(np.min(nu)),
            }
        )
    return out
