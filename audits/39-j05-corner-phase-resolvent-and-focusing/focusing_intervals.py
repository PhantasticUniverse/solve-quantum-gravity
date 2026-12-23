"""Audit 39 Module 1: Noncommuting isospectral focusing family, certified mpmath.iv
Taylor-exponential enclosures, exact 65-vs.-infinity theorem, and perturbation stability.

Clean-room symbolic (SymPy), outward-rounded interval (mpmath.iv), and numerical (NumPy)
verification using only pinned repository dependencies (stdlib, sympy, mpmath, numpy).
Zero scipy.

Mathematical model (arXiv:2611.34924v5 effective focusing clock comparator):
  On direct sum_{n >= 2} C^2, let
      T_n = int_0^1 exp(Xi_n(v)) dv,
  with Xi_n(v) = 0 on [0, 1 - w] and, for t = (v - 1 + w) / w in [0, 1],
      Xi_n(t) = a(t) I + m r(t) P_{theta g(t)},
  where:
      S(u) = 3 u^2 - 2 u^3 on [0, 1] (extended by 0 for u <= 0, 1 for u >= 1),
      r(t) = S(6 t),
      a(t) = clip((6 t - 2) / 3, 0, 1),
      g(t) = S(6 t - 2) - S(6 t - 4),
      m = beta log n,  w = n^{-gamma},  theta = n^{-d} / (8 (1 + m)),
      with beta > 0, gamma > 0, d >= 0 (shrinking width gamma > 0 is required for
      L_n -> 0^+ on the equality/reverse side beta <= gamma + 2 d),
      P_phi = e_phi e_phi^T,  e_phi = (cos phi, sin phi)^T.

Key certified results:
  1. Exact SymPy proof of S'(u) = 6 u (1 - u) in [0, 3/2], |g'(t)| <= 9, and that the
     focusing paths are absolutely continuous and nondecreasing in Loewner order, with
     d_t Xi_n >= (7/8) I on the rotation region 2/6 < t < 5/6 (rank-1 nonnegative
     derivative on the initial ramp (0, 1/6), identically zero on (1/6, 2/6) and (5/6, 1)),
     identical instantaneous spectra {a, a + m r} and final matrix diag(1 + m, 1)
     independent of d, nonzero plateau commutator [P_0, P_theta], exact C_a = (4 e - 7)/6,
     exact weighted Cauchy-Schwarz asymptotic A_2 - A_1^2 / A_0 ~= 0.27351144227 (with
     initial-ramp term D_m -> 0 by dominated convergence), and strict monotonicity of the
     analytic tail lower bound for all n >= 2.
  2. Independent certified mpmath.iv Taylor-coefficient polynomial-exponential integrator
     on each of the 6 subintervals [k/6, (k+1)/6] with rigorous outward-rounded Cauchy
     remainder bound on |z| = 2, cross-checked against 48-pt Gauss-Legendre quadrature
     across 36 power-of-two blocks (dps = 60 for n <= 64, dps = 86 for n >= 128; portable
     test tolerance < 1e-13).
  3. Certified 65-vs.-infinity theorem at (beta, gamma) = (4, 1), fixed cap ell = 5:
     encloses every n = 2..149 at d = 0 (dps = 55; proving n = 2..66 strictly < 5,
     n = 67..149 strictly > 5, lam_max > 5 for all n >= 2), certifies the analytic lower
     bound at n = 150 (> 4.96233 > 4, strictly increasing for all n >= 150) => exact
     rank 65 on the finite-rank side beta > gamma + 2d; encloses equality d = 3/2
     (beta = gamma + 2d) and d = 2 (beta < gamma + 2d) tending to 1^+ => infinite rank
     at cap ell = 5.
  4. Finite-section perturbation stability witnesses for both d = 3/2 and d = 2 (resolvent
     identity, Weyl sequence at 1, compact-perturbation finite sections with negative
     eigenvalues of both V_comp and T + V_comp, and Rayleigh-Ritz variational bounds on
     10-block sections of the infinite half-line tridiagonal chain of norm 0.6).
"""

from __future__ import annotations

from fractions import Fraction
from typing import Any

import mpmath as mp
import numpy as np
import sympy as sp


def _to_exact_iv(val: int | float | Fraction | mp.mpf | np.number) -> Any:
    """Convert pure Python / NumPy / Fraction / mpmath scalar cleanly into mp.iv.mpf."""
    if isinstance(val, (int, np.integer)):
        return mp.iv.mpf(int(val))
    if isinstance(val, Fraction):
        return mp.iv.mpf(val.numerator) / mp.iv.mpf(val.denominator)
    if isinstance(val, mp.mpf):
        return mp.iv.mpf(val)
    if isinstance(val, (float, np.floating)):
        # Exact binary floating-point value converted via Fraction to avoid decimal drift
        frac = Fraction(float(val))
        return mp.iv.mpf(frac.numerator) / mp.iv.mpf(frac.denominator)
    return mp.iv.mpf(val)


def _to_python_float(val: int | float | Fraction | mp.mpf | np.number) -> float:
    """Convert scalar to pure Python float so negative integer powers never fail."""
    if isinstance(val, Fraction):
        return float(val.numerator) / float(val.denominator)
    return float(val)


def _iv_lo_exact(x_iv: Any) -> mp.mpf:
    """Losslessly extract the lower endpoint of an mp.iv.mpf without ambient precision rounding."""
    bits = max(mp.mp.prec, mp.iv.prec, x_iv._mpi_[0][3], x_iv._mpi_[1][3]) + 16
    with mp.workprec(bits):
        return mp.mpf(x_iv.a)


def _iv_hi_exact(x_iv: Any) -> mp.mpf:
    """Losslessly extract the upper endpoint of an mp.iv.mpf without ambient precision rounding."""
    bits = max(mp.mp.prec, mp.iv.prec, x_iv._mpi_[0][3], x_iv._mpi_[1][3]) + 16
    with mp.workprec(bits):
        return mp.mpf(x_iv.b)


def analytic_focusing_family_symbolic() -> dict[str, Any]:
    """Derive all exact symbolic properties of the noncommuting isospectral focusing family."""
    u = sp.Symbol("u", real=True)
    t = sp.Symbol("t", real=True)
    phi = sp.Symbol("phi", real=True)
    a_sym = sp.Symbol("a", real=True)
    m_sym = sp.Symbol("m", positive=True)
    r_sym = sp.Symbol("r", nonnegative=True)
    th_sym = sp.Symbol("theta", positive=True)
    n_sym = sp.Symbol("n", positive=True)
    beta_sym = sp.Symbol("beta", positive=True)
    gamma_sym = sp.Symbol("gamma", positive=True)
    d_sym = sp.Symbol("d", nonnegative=True)
    x_sym = sp.Symbol("x", positive=True)

    # 1. Cubic smoothstep S(u) = 3 u^2 - 2 u^3 on [0, 1]
    S = 3 * u**2 - 2 * u**3
    S_prime = sp.factor(sp.diff(S, u))
    S_prime_completed = sp.Rational(3, 2) - 6 * (u - sp.Rational(1, 2)) ** 2
    S_prime_identity = sp.simplify(S_prime - S_prime_completed)

    # Shifted cubic on [-1, 1]: u = (1 + y)/2
    y = sp.Symbol("y", real=True)
    S_on_m1_1 = sp.expand(S.subs(u, (1 + y) / 2))

    # Derivative structure on the 6 subintervals [k/6, (k+1)/6] (absolutely continuous,
    # nondecreasing in Loewner order everywhere):
    # On k = 0 (initial ramp): a = 0, g = 0, r'(t) = 6 S'(6t) in [0, 9] => d_t Xi = m r'(t) P_0 (rank 1, min eig 0)
    # On k = 1 (first plateau): r = 1, a = 0, g = 0 => d_t Xi = 0 identically
    # On k = 2 (up-rotation): a'(t) = 2, g'(t) = 6 S'(6t - 2) in [0, 9] => d_t Xi >= (7/8) I
    # On k = 3 (rotated plateau): a'(t) = 2, g'(t) = 0 => d_t Xi = 2 I >= (7/8) I
    # On k = 4 (down-rotation): a'(t) = 2, g'(t) = -6 S'(6t - 4) in [-9, 0] => d_t Xi >= (7/8) I
    # On k = 5 (final plateau): r = 1, a = 1, g = 0 => d_t Xi = 0 identically
    g_prime_max = sp.Integer(6) * sp.Rational(3, 2)  # 9

    # 2. Rank-one projector P_phi and its angular derivative d_phi P_phi
    e_phi = sp.Matrix([sp.cos(phi), sp.sin(phi)])
    P_phi = sp.simplify(e_phi * e_phi.T)
    dP_dphi = sp.simplify(sp.diff(P_phi, phi))
    dP_dphi_double_angle = sp.Matrix(
        [[-sp.sin(2 * phi), sp.cos(2 * phi)], [sp.cos(2 * phi), sp.sin(2 * phi)]]
    )
    dP_dphi_match = sp.simplify(dP_dphi - dP_dphi_double_angle)
    dP_dphi_eigs = {sp.simplify(k): v for k, v in dP_dphi_double_angle.eigenvals().items()}

    # Double-angle identity for P_phi
    P_phi_double = sp.Rational(1, 2) * sp.Matrix(
        [[1 + sp.cos(2 * phi), sp.sin(2 * phi)], [sp.sin(2 * phi), 1 - sp.cos(2 * phi)]]
    )
    P_phi_double_diff = sp.simplify(P_phi - P_phi_double)

    # 3. Instantaneous eigenvalues of Xi = a I + m r P_phi
    Xi = a_sym * sp.eye(2) + m_sym * r_sym * P_phi
    Xi_tr = sp.simplify(Xi.trace())
    Xi_det = sp.simplify(Xi.det())
    lam = sp.Symbol("lam")
    Xi_charpoly = sp.factor(sp.simplify(lam**2 - Xi_tr * lam + Xi_det))
    # Final matrix at t = 1: a = 1, r = 1, g = 0 => phi = 0
    Xi_final = sp.simplify(Xi.subs({a_sym: 1, r_sym: 1, phi: 0}))

    # 4. Derivative d_t Xi on rotation subintervals (r = 1, a' = 2, |g'| <= 9):
    #    d_t Xi = 2 I + m theta g' (dP/dphi) has eigenvalues 2 +- m theta |g'|.
    #    With theta = n^{-d} / (8 (1 + m)), m theta = m n^{-d} / (8 (1 + m)) < 1/8,
    #    so min eigenvalue > 2 - 9/8 = 7/8.
    rot_min_floor = sp.Integer(2) - g_prime_max * sp.Rational(1, 8)  # 7/8
    # Exact symbolic gap: (2 - 9 * m * n^{-d} / (8 * (1 + m))) - 7/8
    theta_expr = n_sym ** (-d_sym) / (8 * (1 + m_sym))
    rot_margin_above_7_8 = sp.simplify(
        (2 - 9 * m_sym * theta_expr) - sp.Rational(7, 8)
    )

    # 5. Plateau commutator [P_0, P_theta] and plateau sum P_0 + P_theta
    P_0 = P_phi.subs(phi, 0)
    P_th = P_phi.subs(phi, th_sym)
    comm_P0_Pth = sp.simplify(P_0 * P_th - P_th * P_0)
    comm_expected = sp.Matrix(
        [[0, sp.sin(th_sym) * sp.cos(th_sym)], [-sp.sin(th_sym) * sp.cos(th_sym), 0]]
    )
    comm_diff = sp.simplify(comm_P0_Pth - comm_expected)

    sum_P0_Pth = sp.simplify(P_0 + P_th)
    sum_tr = sp.simplify(sum_P0_Pth.trace())
    sum_det = sp.simplify(sum_P0_Pth.det())
    sum_charpoly = sp.simplify(lam**2 - sum_tr * lam + sum_det)
    sum_expected_poly = sp.simplify((lam - (1 - sp.cos(th_sym))) * (lam - (1 + sp.cos(th_sym))))
    sum_poly_diff = sp.simplify(sum_charpoly - sum_expected_poly)

    # 6. Pointwise matrix exponential identity exp(Xi) = e^a (I + (e^{m r} - 1) P_phi)
    #    Verify via exact diagonalization Q diag(a + m r, a) Q^T since P_phi^2 = P_phi:
    P_phi_idem_diff = sp.simplify(P_phi * P_phi - P_phi)
    exp_Xi_direct = sp.simplify(Xi.exp())
    exp_Xi_formula = sp.simplify(sp.exp(a_sym) * (sp.eye(2) + (sp.exp(m_sym * r_sym) - 1) * P_phi))
    exp_Xi_diff = sp.simplify(exp_Xi_direct - exp_Xi_formula)

    # 7. Exact C_a = int_0^1 (e^{a(t)} - 1) dt = (4 e - 7) / 6
    #    and exact A_j = int_{1/6}^1 e^{a(t)} g(t)^j dt (j = 0, 1, 2)
    C_a_expr = sp.simplify(
        sp.Rational(1, 2) * sp.integrate(sp.exp(u) - 1, (u, 0, 1))
        + sp.Rational(1, 6) * (sp.exp(1) - 1)
    )
    C_a_expected = (4 * sp.E - 7) / 6
    C_a_diff = sp.simplify(C_a_expr - C_a_expected)

    A_exprs: list[sp.Expr] = []
    for j in range(3):
        val = (
            (sp.Rational(1, 6) if j == 0 else sp.Integer(0))
            + sp.Rational(1, 6) * sp.integrate(sp.exp(u / 3) * S**j, (u, 0, 1))
            + sp.Rational(1, 6) * sp.integrate(sp.exp((1 + u) / 3), (u, 0, 1))
            + sp.Rational(1, 6) * sp.integrate(sp.exp((2 + u) / 3) * (1 - S) ** j, (u, 0, 1))
            + (sp.E / 6 if j == 0 else sp.Integer(0))
        )
        A_exprs.append(sp.simplify(val))
    A_0, A_1, A_2 = A_exprs
    weighted_cs_coeff = sp.simplify(A_2 - A_1**2 / A_0)

    # Small-theta Schur expansion proof:
    # The initial ramp (0, 1/6) adds D_m = (1/6) int_0^1 (e^{m S(u)} - 1)/(e^m - 1) du to the
    # normalized (1, 1) entry; since 0 <= S(u) < 1 on [0, 1), dominated convergence gives D_m -> 0
    # as m -> oo, so the leading matrix converges to
    # M(th) = [[A_0 - th^2 A_2, th A_1], [th A_1, th^2 A_2]] (up to O(th^3)),
    # whose smaller eigenvalue is th^2 (A_2 - A_1^2 / A_0) + O(th^4).
    A0_s, A1_s, A2_s = sp.symbols("A0 A1 A2", positive=True)
    M_small = sp.Matrix([[A0_s - th_sym**2 * A2_s, th_sym * A1_s], [th_sym * A1_s, th_sym**2 * A2_s]])
    delta_s = (M_small[0, 0] - M_small[1, 1]) / 2
    lam_min_small = M_small[1, 1] - M_small[0, 1] ** 2 / (delta_s + sp.sqrt(delta_s**2 + M_small[0, 1] ** 2))
    lam_min_small_series = sp.series(lam_min_small, th_sym, 0, 4).removeO()
    schur_coeff_diff = sp.simplify(lam_min_small_series / th_sym**2 - (A2_s - A1_s**2 / A0_s))

    # 8. Analytic lower and upper bounds on L_n = lam_min(T_n) - 1
    m_n = beta_sym * sp.log(n_sym)
    w_n = n_sym ** (-gamma_sym)
    th_n = n_sym ** (-d_sym) / (8 * (1 + m_n))
    L_lo_general = sp.simplify(w_n * (sp.exp(m_n) - 1) * th_n**2 / 24)
    L_lo_expected = n_sym ** (-gamma_sym) * (n_sym**beta_sym - 1) * n_sym ** (-2 * d_sym) / (
        1536 * (1 + beta_sym * sp.log(n_sym)) ** 2
    )
    L_lo_diff = sp.simplify(L_lo_general - L_lo_expected)

    L_hi_general = sp.simplify(w_n * (sp.E - 1) + w_n * sp.E * (sp.exp(m_n) - 1) * th_n**2)
    L_hi_expected = n_sym ** (-gamma_sym) * (sp.E - 1) + sp.E * n_sym ** (-gamma_sym) * (
        n_sym**beta_sym - 1
    ) * n_sym ** (-2 * d_sym) / (64 * (1 + beta_sym * sp.log(n_sym)) ** 2)
    L_hi_diff = sp.simplify(L_hi_general - L_hi_expected)

    # 9. Exact derivative of the (beta=4, gamma=1, d=0) tail bound:
    #    f(x) = (x^3 - x^{-1}) / (1536 (1 + 4 log x)^2)
    u_log = 1 + 4 * sp.log(x_sym)
    f_tail = (x_sym**3 - x_sym ** (-1)) / (1536 * u_log**2)
    f_tail_deriv = sp.simplify(sp.diff(f_tail, x_sym))
    f_tail_deriv_expected = (x_sym**2 * (3 * u_log - 8) + x_sym ** (-2) * (u_log + 8)) / (
        1536 * u_log**3
    )
    f_tail_deriv_diff = sp.simplify(f_tail_deriv - f_tail_deriv_expected)

    # Verify the threshold where 3(1 + 4 log x) - 8 = 0 is x = exp(5/12) < 2
    u_zero_x = sp.solve(sp.Eq(3 * u_log - 8, 0), x_sym)[0]

    # 10. Lower bound on (1 - cos theta) - theta^2/4 on [0, 1/8]:
    #     1 - cos(th) >= th^2/2 - th^4/24, so (1 - cos(th)) - th^2/4 >= th^2/4 - th^4/24 = th^2 (6 - th^2)/24 > 0
    cos_lower_margin = sp.factor(sp.Rational(1, 2) * th_sym**2 - sp.Rational(1, 24) * th_sym**4 - sp.Rational(1, 4) * th_sym**2)

    return {
        "S": S,
        "S_prime": S_prime,
        "S_endpoints": (S.subs(u, 0), S.subs(u, 1), S_prime.subs(u, 0), S_prime.subs(u, 1)),
        "S_prime_max": S_prime.subs(u, sp.Rational(1, 2)),
        "S_prime_identity": S_prime_identity,
        "S_on_m1_1": S_on_m1_1,
        "g_prime_max": g_prime_max,
        "dP_dphi_match": dP_dphi_match,
        "dP_dphi_eigs": dP_dphi_eigs,
        "P_phi_double_diff": P_phi_double_diff,
        "P_phi_idem_diff": P_phi_idem_diff,
        "Xi_charpoly": Xi_charpoly,
        "Xi_final": Xi_final,
        "rot_min_floor": rot_min_floor,
        "rot_margin_above_7_8": rot_margin_above_7_8,
        "comm_P0_Pth": comm_P0_Pth,
        "comm_diff": comm_diff,
        "sum_poly_diff": sum_poly_diff,
        "exp_Xi_diff": exp_Xi_diff,
        "C_a": C_a_expr,
        "C_a_diff": C_a_diff,
        "A_0": A_0,
        "A_1": A_1,
        "A_2": A_2,
        "weighted_cs_coeff": weighted_cs_coeff,
        "weighted_cs_float": float(sp.N(weighted_cs_coeff, 30)),
        "schur_coeff_diff": schur_coeff_diff,
        "L_lo_diff": L_lo_diff,
        "L_hi_diff": L_hi_diff,
        "f_tail": f_tail,
        "f_tail_deriv": f_tail_deriv,
        "f_tail_deriv_diff": f_tail_deriv_diff,
        "f_tail_monotone_threshold": u_zero_x,
        "cos_lower_margin": cos_lower_margin,
        "symbols": {"u": u, "t": t, "phi": phi, "a": a_sym, "m": m_sym, "r": r_sym, "theta": th_sym, "lam": lam, "x": x_sym},
    }


def _cauchy_tail_interval(logM_iv: Any, N: int, R: int = 2) -> tuple[Any, mp.mpf]:
    """Compute a rigorous outward-rounded symmetric interval [-E, E] bounding the omitted tail
    of (1/2) int_{-1}^1 exp(p(x)) dx = sum_{k even} c_k / (k + 1) from k >= N_even,
    using Cauchy's estimate |c_k| <= M(R) / R^k on |z| = R.

    Retains full interval arithmetic throughout (no ambient-precision scalar extraction)
    and extracts the scalar reporting bound err_hi losslessly at >= mp.iv.prec bits.
    """
    N_even = N if N % 2 == 0 else N + 1
    R_iv = mp.iv.mpf(R)
    # |sum_{j >= N_even/2} c_{2j} / (2j + 1)| <= M(R) / ((N_even + 1) * (1 - R^{-2}) * R^{N_even})
    denom = mp.iv.mpf(N_even + 1) * (mp.iv.mpf(1) - mp.iv.mpf(1) / (R_iv * R_iv)) * (R_iv**N_even)
    err_iv = mp.iv.exp(logM_iv) / denom
    tail_iv = mp.iv.mpf([-1, 1]) * err_iv
    err_hi = _iv_hi_exact(err_iv)
    return tail_iv, err_hi


def taylor_exp_integral_real_iv(
    p0: Any, p1: Any, p2: Any, p3: Any, N: int, R: int = 2
) -> tuple[Any, mp.mpf]:
    """Certified mpmath.iv evaluation of (1/2) int_{-1}^1 exp(p0 + p1 x + p2 x^2 + p3 x^3) dx
    via exact recurrence c_0 = exp(p0), c_k = (1/k) sum_{j=1}^{min(3, k)} j p_j c_{k-j}
    with rigorous Cauchy remainder bound on |z| = R.
    """
    c = [mp.iv.mpf(0)] * N
    c[0] = mp.iv.exp(p0)
    zero_p2 = p2 == 0
    zero_p3 = p3 == 0
    for k in range(1, N):
        s = p1 * c[k - 1]
        if k >= 2 and not zero_p2:
            s += 2 * p2 * c[k - 2]
        if k >= 3 and not zero_p3:
            s += 3 * p3 * c[k - 3]
        c[k] = s / k

    total = mp.iv.mpf(0)
    for k in range(0, N, 2):
        total += c[k] / (k + 1)

    logM_iv = (
        mp.iv.mpf(p0.b)
        + mp.iv.mpf(abs(p1).b) * R
        + mp.iv.mpf(abs(p2).b) * (R**2)
        + mp.iv.mpf(abs(p3).b) * (R**3)
    )
    tail_iv, tail_hi = _cauchy_tail_interval(logM_iv, N, R=R)
    return total + tail_iv, tail_hi


def taylor_exp_integral_complex_iv(
    p0: Any, p1: Any, p2: Any, p3: Any, N: int, R: int = 2
) -> tuple[Any, mp.mpf]:
    """Certified mpmath.iv evaluation of (1/2) int_{-1}^1 exp(p0 + p1 x + p2 x^2 + p3 x^3) dx
    for complex cubic p(x), using the exact Taylor recurrence and Cauchy remainder on |z| = R.
    """
    c = [mp.iv.mpc(0)] * N
    c[0] = mp.iv.exp(p0)
    zero_p2 = p2 == 0
    zero_p3 = p3 == 0
    for k in range(1, N):
        s = p1 * c[k - 1]
        if k >= 2 and not zero_p2:
            s += 2 * p2 * c[k - 2]
        if k >= 3 and not zero_p3:
            s += 3 * p3 * c[k - 3]
        c[k] = s / k

    total = mp.iv.mpc(0)
    for k in range(0, N, 2):
        total += c[k] / (k + 1)

    logM_iv = (
        mp.iv.mpf(p0.real.b)
        + mp.iv.mpf(abs(p1).b) * R
        + mp.iv.mpf(abs(p2).b) * (R**2)
        + mp.iv.mpf(abs(p3).b) * (R**3)
    )
    tail_iv, tail_hi = _cauchy_tail_interval(logM_iv, N, R=R)
    return total + mp.iv.mpc(tail_iv, tail_iv), tail_hi


def block_eigenvalues_iv(
    n: int | np.integer,
    d: int | float | Fraction | mp.mpf | np.number,
    beta: int | float | Fraction = 4,
    gamma: int | float | Fraction = 1,
    *,
    dps: int = 55,
    N0: int = 200,
    Nrot: int = 64,
    zero_rotation: bool = False,
) -> dict[str, Any]:
    """Certified mpmath.iv enclosure of both eigenvalues of T_n via Taylor-exponential integration
    on all 6 subintervals [k/6, (k+1)/6] using the double-angle representation of P_{theta g(t)}.

    Uses pure Python/mpmath arithmetic (safe for np.int64 inputs) and a cancellation-free
    rationalized formula for lambda_min(T_n).
    """
    n_int = int(n)
    if n_int < 2:
        raise ValueError(f"Block index n must be >= 2, got {n_int}")

    old_iv_dps = mp.iv.dps
    old_mp_dps = mp.mp.dps
    mp.iv.dps = dps
    mp.mp.dps = dps + 10
    try:
        n_iv = mp.iv.mpf(n_int)
        beta_iv = _to_exact_iv(beta)
        gamma_iv = _to_exact_iv(gamma)
        d_iv = _to_exact_iv(d)

        m = beta_iv * mp.iv.log(n_iv)
        w = n_iv ** (-gamma_iv)
        theta = mp.iv.mpf(0) if zero_rotation else (n_iv ** (-d_iv)) / (8 * (1 + m))

        em_m1 = mp.iv.exp(m) - 1
        e1 = mp.iv.exp(1)
        Ca = (4 * e1 - 7) / 6
        A0 = (2 * e1 - 1) / 3

        # Subinterval k = 0: t in [0, 1/6], a = 0, g = 0, r(x) = 1/2 + (3/4) x - (1/4) x^3
        I0_exp, tail0 = taylor_exp_integral_real_iv(
            m / 2, m * mp.iv.mpf(3) / 4, mp.iv.mpf(0), -m / 4, N0, R=2
        )
        I0 = I0_exp - 1

        # Subinterval k = 1: t in [1/6, 2/6], a = 0, g = 0, r = 1 -> (1/6) * e^0 * e^{i 0} = 1/6
        # Subinterval k = 2: t in [2/6, 3/6], a(x) = 1/6 + x/6, g(x) = 1/2 + 3x/4 - x^3/4
        I2_raw, tail2 = taylor_exp_integral_complex_iv(
            mp.iv.mpc(mp.iv.mpf(1) / 6, theta),
            mp.iv.mpc(mp.iv.mpf(1) / 6, theta * mp.iv.mpf(3) / 2),
            mp.iv.mpc(0),
            mp.iv.mpc(0, -theta / 2),
            Nrot,
            R=2,
        )
        I2 = I2_raw / 6

        # Subinterval k = 3: t in [3/6, 4/6], g = 1 constant, int e^a dt = (1/2)(e^{2/3} - e^{1/3})
        c3 = (mp.iv.exp(mp.iv.mpf(2) / 3) - mp.iv.exp(mp.iv.mpf(1) / 3)) / 2
        I3 = c3 * mp.iv.exp(mp.iv.mpc(0, 2 * theta))

        # Subinterval k = 4: t in [4/6, 5/6], a(x) = 5/6 + x/6, g(x) = 1/2 - 3x/4 + x^3/4
        I4_raw, tail4 = taylor_exp_integral_complex_iv(
            mp.iv.mpc(mp.iv.mpf(5) / 6, theta),
            mp.iv.mpc(mp.iv.mpf(1) / 6, -theta * mp.iv.mpf(3) / 2),
            mp.iv.mpc(0),
            mp.iv.mpc(0, theta / 2),
            Nrot,
            R=2,
        )
        I4 = I4_raw / 6

        # Subinterval k = 5: t in [5/6, 1], a = 1, g = 0 -> (1/6) * e
        Z = mp.iv.mpc(mp.iv.mpf(1) / 6 + e1 / 6, 0) + I2 + I3 + I4
        C_int = Z.real
        S_int = Z.imag

        # P_phi = (1/2) [[1 + cos(2 phi), sin(2 phi)], [sin(2 phi), 1 - cos(2 phi)]]
        T00 = 1 + w * Ca + w * (I0 / 6) + w * em_m1 * (A0 + C_int) / 2
        T11 = 1 + w * Ca + w * em_m1 * (A0 - C_int) / 2
        T01 = w * em_m1 * S_int / 2

        # Cancellation-free eigenvalues (since T00 > T11 whenever 0 <= theta < 1/8)
        delta = (T00 - T11) / 2
        D = mp.iv.sqrt(delta * delta + T01 * T01)
        lam_min = T11 - (T01 * T01) / (delta + D)
        lam_max = (T00 + T11) / 2 + D

        return {
            "n": n_int,
            "d": _to_python_float(d),
            "lam_min_iv": lam_min,
            "lam_max_iv": lam_max,
            "lam_min_lo": _iv_lo_exact(lam_min),
            "lam_min_hi": _iv_hi_exact(lam_min),
            "lam_max_lo": _iv_lo_exact(lam_max),
            "lam_max_hi": _iv_hi_exact(lam_max),
            "lam_min_mid": float(mp.mpf(lam_min.mid)),
            "lam_max_mid": float(mp.mpf(lam_max.mid)),
            "lam_min_width": float(mp.mpf(lam_min.delta)),
            "lam_max_width": float(mp.mpf(lam_max.delta)),
            "T00_iv": T00,
            "T11_iv": T11,
            "T01_iv": T01,
            "tail_bounds": (tail0, tail2, tail4),
        }
    finally:
        mp.iv.dps = old_iv_dps
        mp.mp.dps = old_mp_dps


def _smooth_np(x: np.ndarray) -> np.ndarray:
    xc = np.clip(x, 0.0, 1.0)
    return xc * xc * (3.0 - 2.0 * xc)


def block_eigenvalues_gl(
    n: int | np.integer,
    d: int | float | Fraction | np.number,
    *,
    order: int = 48,
    beta: int | float | Fraction = 4.0,
    gamma: int | float | Fraction = 1.0,
    zero_rotation: bool = False,
) -> tuple[float, float]:
    """Independent composite Gauss-Legendre evaluator across the 6 subintervals [k/6, (k+1)/6].

    Explicitly converts n, d, beta, gamma to pure Python float to avoid NumPy negative-int-power bugs.
    """
    nf = float(int(n))
    df = _to_python_float(d)
    bf = _to_python_float(beta)
    gf = _to_python_float(gamma)
    if nf < 2.0:
        raise ValueError(f"Block index n must be >= 2, got {n}")

    z, weights = np.polynomial.legendre.leggauss(order)
    t = ((np.arange(6, dtype=float)[:, None] + 0.5 * (z + 1.0)) / 6.0).ravel()
    wt = np.tile(weights / 12.0, 6)

    m = bf * float(np.log(nf))
    w = nf ** (-gf)
    r = _smooth_np(6.0 * t)
    a = np.clip((6.0 * t - 2.0) / 3.0, 0.0, 1.0)
    g = _smooth_np(6.0 * t - 2.0) - _smooth_np(6.0 * t - 4.0)

    th_amp = 0.0 if zero_rotation else (nf ** (-df)) / (8.0 * (1.0 + m))
    phi = th_amp * g
    c = np.cos(phi)
    s = np.sin(phi)

    aniso_wt = wt * np.exp(a) * np.expm1(m * r)
    scalar_shift = w * float(wt @ np.expm1(a))
    G00 = float(aniso_wt @ (c * c))
    G11 = float(aniso_wt @ (s * s))
    G01 = float(aniso_wt @ (c * s))

    T00 = 1.0 + scalar_shift + w * G00
    T11 = 1.0 + scalar_shift + w * G11
    T01 = w * G01

    delta = 0.5 * (T00 - T11)
    D = float(np.hypot(delta, T01))
    lam_min = T11 - (T01 * T01) / (delta + D)
    lam_max = 0.5 * (T00 + T11) + D
    return lam_min, lam_max


def analytic_excess_bounds(
    n: int | np.integer,
    d: int | float | Fraction,
    beta: int | float | Fraction = 4,
    gamma: int | float | Fraction = 1,
    *,
    dps: int = 55,
) -> tuple[mp.mpf, mp.mpf]:
    """Return outward-rounded (L_lo_lower_bound, L_hi_upper_bound) enclosing the analytic
    bounds on L_n = lam_min(T_n) - 1:
        L_lo = n^{-gamma} (n^beta - 1) n^{-2 d} / (1536 (1 + beta log n)^2),
        L_hi = n^{-gamma} (e - 1) + e n^{-gamma} (n^beta - 1) n^{-2 d} / (64 (1 + beta log n)^2).
    """
    n_int = int(n)
    old_iv = mp.iv.dps
    old_mp = mp.mp.dps
    mp.iv.dps = dps
    mp.mp.dps = dps + 10
    try:
        n_iv = mp.iv.mpf(n_int)
        b_iv = _to_exact_iv(beta)
        g_iv = _to_exact_iv(gamma)
        d_iv = _to_exact_iv(d)
        denom_sq = (1 + b_iv * mp.iv.log(n_iv)) ** 2
        fac = (n_iv ** (-g_iv)) * (n_iv**b_iv - 1) * (n_iv ** (-2 * d_iv)) / denom_sq
        L_lo_iv = fac / 1536
        e1 = mp.iv.exp(1)
        L_hi_iv = (n_iv ** (-g_iv)) * (e1 - 1) + e1 * fac / 64
        return _iv_lo_exact(L_lo_iv), _iv_hi_exact(L_hi_iv)
    finally:
        mp.iv.dps = old_iv
        mp.mp.dps = old_mp


def analytic_lam_min_bounds(
    n: int | np.integer,
    d: int | float | Fraction,
    beta: int | float | Fraction = 4,
    gamma: int | float | Fraction = 1,
    *,
    dps: int = 55,
) -> tuple[mp.mpf, mp.mpf]:
    """Return outward-rounded (1 + L_lo, 1 + L_hi) enclosing lam_min(T_n) with the
    addition +1 performed strictly inside mp.iv at `dps` precision (no ambient rounding).
    """
    n_int = int(n)
    old_iv = mp.iv.dps
    old_mp = mp.mp.dps
    mp.iv.dps = dps
    mp.mp.dps = dps + 10
    try:
        n_iv = mp.iv.mpf(n_int)
        b_iv = _to_exact_iv(beta)
        g_iv = _to_exact_iv(gamma)
        d_iv = _to_exact_iv(d)
        denom_sq = (1 + b_iv * mp.iv.log(n_iv)) ** 2
        fac = (n_iv ** (-g_iv)) * (n_iv**b_iv - 1) * (n_iv ** (-2 * d_iv)) / denom_sq
        lam_lo_iv = mp.iv.mpf(1) + fac / 1536
        e1 = mp.iv.exp(1)
        lam_hi_iv = mp.iv.mpf(1) + (n_iv ** (-g_iv)) * (e1 - 1) + e1 * fac / 64
        return _iv_lo_exact(lam_lo_iv), _iv_hi_exact(lam_hi_iv)
    finally:
        mp.iv.dps = old_iv
        mp.mp.dps = old_mp


def cross_check_iv_vs_gl(
    ns: tuple[int, ...] = (2, 4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048, 4096),
    ds: tuple[Fraction, ...] = (Fraction(0), Fraction(3, 2), Fraction(2)),
    beta: int = 4,
    gamma: int = 1,
) -> dict[str, Any]:
    """Cross-check the independent mpmath.iv Taylor-exponential integrator against
    high-order Gauss-Legendre quadrature across all 36 power-of-two (n, d) pairs.
    """
    records: list[dict[str, Any]] = []
    max_rel_err_min = 0.0
    max_rel_err_max = 0.0
    max_width_min = 0.0
    max_width_max = 0.0

    for n in ns:
        # Scale Taylor order and precision rigorously with m = beta log n
        dps = 86 if n >= 128 else 60
        N0 = 360 if n >= 512 else (240 if n >= 64 else 160)
        Nrot = 140 if n >= 128 else 80
        for d in ds:
            iv_res = block_eigenvalues_iv(n, d, beta=beta, gamma=gamma, dps=dps, N0=N0, Nrot=Nrot)
            gl_min, gl_max = block_eigenvalues_gl(n, d, order=48, beta=beta, gamma=gamma)
            lo_bound, hi_bound = analytic_excess_bounds(n, d, beta=beta, gamma=gamma, dps=dps)
            lam_lo_bound, lam_hi_bound = analytic_lam_min_bounds(n, d, beta=beta, gamma=gamma, dps=dps)

            rel_min = abs(gl_min - iv_res["lam_min_mid"]) / abs(iv_res["lam_min_mid"])
            rel_max = abs(gl_max - iv_res["lam_max_mid"]) / abs(iv_res["lam_max_mid"])
            max_rel_err_min = max(max_rel_err_min, rel_min)
            max_rel_err_max = max(max_rel_err_max, rel_max)
            max_width_min = max(max_width_min, iv_res["lam_min_width"])
            max_width_max = max(max_width_max, iv_res["lam_max_width"])

            records.append(
                {
                    "n": n,
                    "d": d,
                    "lam_min_lo": iv_res["lam_min_lo"],
                    "lam_min_hi": iv_res["lam_min_hi"],
                    "lam_max_lo": iv_res["lam_max_lo"],
                    "lam_max_hi": iv_res["lam_max_hi"],
                    "lam_min_mid": iv_res["lam_min_mid"],
                    "lam_max_mid": iv_res["lam_max_mid"],
                    "lam_min_width": iv_res["lam_min_width"],
                    "lam_max_width": iv_res["lam_max_width"],
                    "gl_min": gl_min,
                    "gl_max": gl_max,
                    "rel_err_min": rel_min,
                    "rel_err_max": rel_max,
                    "analytic_L_lo": lo_bound,
                    "analytic_L_hi": hi_bound,
                    "analytic_lam_lo": lam_lo_bound,
                    "analytic_lam_hi": lam_hi_bound,
                }
            )

    return {
        "records": records,
        "max_rel_err_min": max_rel_err_min,
        "max_rel_err_max": max_rel_err_max,
        "max_width_min": max_width_min,
        "max_width_max": max_width_max,
    }


def certify_rank_65_vs_infinity(cap: int = 5) -> dict[str, Any]:
    """Certify exact rank 65 (d = 0) versus infinite rank (d = 3/2 and d = 2) at
    (beta, gamma) = (4, 1) and the FIXED cap ell = 5 using outward-rounded mpmath.iv
    enclosures (dps = 55) for EVERY n = 2..149 plus the analytic tail bound for n >= 150.

    Rejects any cap != 5 because the block cutoff n = 150 and larger-eigenvalue exclusion
    e_1^T T_n e_1 > 5.6478 > 5 are certified specifically for ell = 5.
    """
    if isinstance(cap, bool) or cap != 5:
        raise ValueError(
            f"certify_rank_65_vs_infinity certifies only the fixed cap ell = 5 "
            f"(tail cutoff n = 150 and lam_max exclusion are specific to ell = 5); got cap={cap!r}"
        )

    accepted_d0: list[int] = []
    rejected_d0: list[int] = []
    boundary_d0: dict[int, dict[str, Any]] = {}
    min_lam_max_lo = mp.mpf("inf")
    min_lam_min_lo = mp.mpf("inf")
    max_width_min = 0.0
    max_width_max = 0.0

    for n in range(2, 150):
        # At n <= 149, m <= 4 log 149 ~= 20.02, 4 m <= 80.1; N0 = 200 gives Cauchy tail < 1e-26
        res = block_eigenvalues_iv(n, 0, beta=4, gamma=1, dps=55, N0=200, Nrot=60)
        lo, hi = res["lam_min_lo"], res["lam_min_hi"]
        lmax_lo = res["lam_max_lo"]
        max_width_min = max(max_width_min, res["lam_min_width"])
        max_width_max = max(max_width_max, res["lam_max_width"])
        if lmax_lo < min_lam_max_lo:
            min_lam_max_lo = lmax_lo
        if lo < min_lam_min_lo:
            min_lam_min_lo = lo

        if hi < cap:
            accepted_d0.append(n)
        elif lo > cap:
            rejected_d0.append(n)
        else:
            raise AssertionError(f"Interval enclosure straddles cap {cap} at n={n}: [{lo}, {hi}]")

        if n in (2, 64, 65, 66, 67, 68, 128, 149):
            boundary_d0[n] = {
                "lam_min_lo": lo,
                "lam_min_hi": hi,
                "lam_max_lo": lmax_lo,
                "width": res["lam_min_width"],
            }

    # Tail bound at n = 150 (strictly increasing for all n >= 2 by analytic_focusing_family_symbolic)
    # Both L_150^{lo} and 1 + L_150^{lo} are evaluated strictly in mp.iv at dps = 55.
    tail_L_lo_150, _ = analytic_excess_bounds(150, 0, beta=4, gamma=1, dps=55)
    tail_lam_min_lo_150, _ = analytic_lam_min_bounds(150, 0, beta=4, gamma=1, dps=55)

    # Analytic lower bound on lam_max(T_n) for ALL n >= 2 (from k=1,5 plateaux at g=0):
    # e_1^T T_n e_1 >= 1 + ((1 + e) / 6) * (n^3 - n^{-1}), strictly increasing for n >= 2.
    old_iv = mp.iv.dps
    old_mp = mp.mp.dps
    mp.iv.dps = 55
    mp.mp.dps = 65
    try:
        e1 = mp.iv.exp(1)
        lmax_analytic_n2_iv = mp.iv.mpf(1) + (mp.iv.mpf(1) + e1) / 6 * (mp.iv.mpf(8) - mp.iv.mpf(1) / 2)
        lmax_analytic_n2 = _iv_lo_exact(lmax_analytic_n2_iv)
    finally:
        mp.iv.dps = old_iv
        mp.mp.dps = old_mp

    # Equality case d = 3/2 (beta = gamma + 2 d) and subcritical case d = 2 (beta < gamma + 2 d)
    eq_and_sub_ns = (2, 4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048, 4096)
    d_3_2_enclosures: dict[int, tuple[mp.mpf, mp.mpf]] = {}
    d_2_enclosures: dict[int, tuple[mp.mpf, mp.mpf]] = {}
    for n in eq_and_sub_ns:
        dps = 86 if n >= 128 else 60
        N0 = 360 if n >= 512 else (240 if n >= 64 else 160)
        Nrot = 140 if n >= 128 else 80
        r_eq = block_eigenvalues_iv(n, Fraction(3, 2), beta=4, gamma=1, dps=dps, N0=N0, Nrot=Nrot)
        r_sub = block_eigenvalues_iv(n, 2, beta=4, gamma=1, dps=dps, N0=N0, Nrot=Nrot)
        d_3_2_enclosures[n] = (r_eq["lam_min_lo"], r_eq["lam_min_hi"])
        d_2_enclosures[n] = (r_sub["lam_min_lo"], r_sub["lam_min_hi"])

    # Large-n analytic upper bounds proving lim_{n -> oo} lam_min(T_n) = 1 for BOTH d = 3/2 and d = 2
    _, L_hi_eq_1e6 = analytic_excess_bounds(10**6, Fraction(3, 2), beta=4, gamma=1, dps=55)
    _, L_hi_sub_1e6 = analytic_excess_bounds(10**6, 2, beta=4, gamma=1, dps=55)

    return {
        "cap": cap,
        "accepted_d0": accepted_d0,
        "rejected_d0": rejected_d0,
        "exact_rank_d0": len(accepted_d0),
        "boundary_d0": boundary_d0,
        "min_lam_max_lo_d0": min_lam_max_lo,
        "min_lam_min_lo_d0": min_lam_min_lo,
        "lmax_analytic_n2_lower": lmax_analytic_n2,
        "tail_L_lo_150": tail_L_lo_150,
        "tail_lam_min_lo_150": tail_lam_min_lo_150,
        "max_width_d0_2_149": max_width_min,
        "max_width_max_d0_2_149": max_width_max,
        "d_3_2_enclosures": d_3_2_enclosures,
        "d_2_enclosures": d_2_enclosures,
        "L_hi_eq_1e6": L_hi_eq_1e6,
        "L_hi_sub_1e6": L_hi_sub_1e6,
    }


def _block_matrix_gl(n: int, d: float, order: int = 48, beta: float = 4.0, gamma: float = 1.0) -> np.ndarray:
    """Return the exact 2x2 symmetric block matrix T_n via Gauss-Legendre quadrature."""
    nf = float(int(n))
    z, weights = np.polynomial.legendre.leggauss(order)
    t = ((np.arange(6, dtype=float)[:, None] + 0.5 * (z + 1.0)) / 6.0).ravel()
    wt = np.tile(weights / 12.0, 6)
    m = beta * float(np.log(nf))
    w = nf ** (-gamma)
    r = _smooth_np(6.0 * t)
    a = np.clip((6.0 * t - 2.0) / 3.0, 0.0, 1.0)
    g = _smooth_np(6.0 * t - 2.0) - _smooth_np(6.0 * t - 4.0)
    phi = (nf ** (-float(d))) / (8.0 * (1.0 + m)) * g
    c = np.cos(phi)
    s = np.sin(phi)
    aniso = wt * np.exp(a) * np.expm1(m * r)
    scalar = 1.0 + w * float(wt @ np.expm1(a))
    return np.array(
        [
            [scalar + w * float(aniso @ (c * c)), w * float(aniso @ (c * s))],
            [w * float(aniso @ (c * s)), scalar + w * float(aniso @ (s * s))],
        ],
        dtype=float,
    )


def perturbation_stability_witnesses() -> dict[str, Any]:
    """Construct explicit FINITE-SECTION witnesses illustrating infinite-dimensional
    perturbation stability (see PROOF.md §2.1 for the continuum resolvent, Weyl-sequence,
    and min-max variational arguments):
      1. d = 0 finite section (M = 16 blocks, n = 60..75): exact resolvent identity,
         Weyl eigenvalue perturbation bound, and finite-rank stability under a dense
         bounded symmetric coupling V_0 (||V_0||_2 = 0.75).
      2. BOTH d = 3/2 (equality) and d = 2 (subcritical) 10-block finite sections
         (n = 8, 16, ..., 4096):
         - Orthonormal Weyl sequence psi_k at lambda = 1;
         - Finite section of a rank-2 Hilbert-Schmidt coupling V_comp with geometrically
           decaying weights (recording BOTH min_eig(V_comp) ~= -2.851041 and
           min_eig(T + V_comp) ~= -1.778, illustrating why perturbed caps use (-oo, ell]);
         - 10-block finite section V_bdd of the infinite half-line symmetric tridiagonal
           chain with uniform off-diagonal coupling 0.3 (infinite half-line norm 0.6;
           10-block finite-section norm 0.6 cos(pi / 11) ~= 0.575696), verifying the
           Rayleigh-Ritz variational upper bound on the 6-block tail subspace above
           1 + ||V_bdd||.
    """
    # --- 1. d = 0 compact-resolvent finite section on M = 16 blocks n = 60..75 ---
    ns_d0 = list(range(60, 76))
    dim0 = 2 * len(ns_d0)
    T_d0 = np.zeros((dim0, dim0), dtype=float)
    for idx, n in enumerate(ns_d0):
        T_d0[2 * idx : 2 * idx + 2, 2 * idx : 2 * idx + 2] = _block_matrix_gl(n, 0.0)

    # Deterministic bounded off-block symmetric coupling V_0 with ||V_0||_2 = 0.75
    i_idx, j_idx = np.meshgrid(np.arange(dim0), np.arange(dim0), indexing="ij")
    raw_V0 = np.cos(0.37 * (i_idx + 1) * (j_idx + 1)) / (1.0 + np.abs(i_idx - j_idx))
    raw_V0 = 0.5 * (raw_V0 + raw_V0.T)
    V0 = 0.75 * raw_V0 / float(np.linalg.norm(raw_V0, 2))
    V0_norm = float(np.linalg.norm(V0, 2))

    # Resolvent identity at z = -10.0: (T + V - z)^{-1} - (T - z)^{-1} = -(T + V - z)^{-1} V (T - z)^{-1}
    z_pt = -10.0
    R_T = np.linalg.inv(T_d0 - z_pt * np.eye(dim0))
    R_TV = np.linalg.inv(T_d0 + V0 - z_pt * np.eye(dim0))
    resolvent_id_err = float(np.linalg.norm((R_TV - R_T) + R_TV @ V0 @ R_T, 2))

    eigs_T0 = np.linalg.eigvalsh(T_d0)
    eigs_TV0 = np.linalg.eigvalsh(T_d0 + V0)
    max_weyl_shift = float(np.max(np.abs(eigs_TV0 - eigs_T0)))
    cap0 = 5.0
    rank_TV0_cap5 = int(np.sum(eigs_TV0 <= cap0))
    rank_T0_cap5_plus_V = int(np.sum(eigs_T0 <= cap0 + V0_norm))

    # --- 2 & 3. BOTH infinite-rank branches (d = 3/2 and d = 2) on 10-block finite sections ---
    ns_tail = [2**k for k in range(3, 13)]  # n = 8, 16, ..., 4096 (10 blocks)
    K_blocks = len(ns_tail)
    dim_t = 2 * K_blocks

    # Tridiagonal coupling matrix on the 10-block finite section of the infinite half-line
    # chain (infinite half-line operator norm = 2 * 0.3 = 0.6; 10-block norm = 0.6 cos(pi/11))
    V_bdd_infinite_norm = 0.6
    tridiag = np.zeros((K_blocks, K_blocks), dtype=float)
    for k in range(K_blocks - 1):
        tridiag[k, k + 1] = 0.3
        tridiag[k + 1, k] = 0.3
    weights_comp = np.array([2.0 ** (-k) for k in range(K_blocks)], dtype=float)
    alt_w = weights_comp * np.array([(-1.0) ** k for k in range(K_blocks)], dtype=float)

    weyl_residuals: dict[str, list[float]] = {}
    branch_sections: dict[str, dict[str, Any]] = {}

    for label, d_val in (("d_3_2", 1.5), ("d_2", 2.0)):
        T_mat = np.zeros((dim_t, dim_t), dtype=float)
        Q_low = np.zeros((dim_t, K_blocks), dtype=float)
        res_list: list[float] = []
        for idx, n in enumerate(ns_tail):
            blk = _block_matrix_gl(n, d_val)
            T_mat[2 * idx : 2 * idx + 2, 2 * idx : 2 * idx + 2] = blk
            _, evecs = np.linalg.eigh(blk)
            v_low = evecs[:, 0]
            Q_low[2 * idx : 2 * idx + 2, idx] = v_low
            res_list.append(float(np.linalg.norm((blk - np.eye(2)) @ v_low)))
        weyl_residuals[label] = res_list
        gram_err = float(np.max(np.abs(Q_low.T @ Q_low - np.eye(K_blocks))))

        # Finite section of a rank-2 Hilbert-Schmidt perturbation V_comp with geometrically
        # decaying coefficients along the low-eigenvector basis
        u1 = Q_low @ (weights_comp / np.linalg.norm(weights_comp))
        u2 = Q_low @ (alt_w / np.linalg.norm(alt_w))
        V_comp = -2.5 * np.outer(u1, u1) - 0.8 * np.outer(u2, u2)
        V_comp_hs_norm = float(np.linalg.norm(V_comp, "fro"))
        min_eig_V_comp = float(np.linalg.eigvalsh(V_comp)[0])

        T_comp = T_mat + V_comp
        eigs_comp = np.linalg.eigvalsh(T_comp)
        min_eig_T_plus_V_comp = float(eigs_comp[0])
        v_comp_on_weyl = [float(np.linalg.norm(V_comp @ Q_low[:, k])) for k in range(K_blocks)]
        tv_comp_weyl_res = [
            float(np.linalg.norm((T_comp - np.eye(dim_t)) @ Q_low[:, k])) for k in range(K_blocks)
        ]
        cap_above_1 = 1.05
        rank_comp_halfline = int(np.sum(eigs_comp <= cap_above_1))
        rank_comp_nonneg = int(np.sum((eigs_comp >= 0.0) & (eigs_comp <= cap_above_1)))

        # Finite section of the non-compact bounded tridiagonal chain V_bdd
        V_bdd = Q_low @ tridiag @ Q_low.T
        V_bdd_section_norm = float(np.linalg.norm(V_bdd, 2))
        T_bdd = T_mat + V_bdd
        Q_tail = Q_low[:, 4:]  # last 6 low eigenvectors (n = 128..4096)
        rayleigh_sub = Q_tail.T @ T_bdd @ Q_tail
        rayleigh_max = float(np.linalg.eigvalsh(rayleigh_sub)[-1])
        variational_ceiling_section = float(res_list[4] + 1.0 + V_bdd_section_norm)
        variational_ceiling_infinite = float(res_list[4] + 1.0 + V_bdd_infinite_norm)
        cap_bdd = 1.0 + V_bdd_infinite_norm + 0.02
        eigs_bdd = np.linalg.eigvalsh(T_bdd)
        rank_bdd = int(np.sum(eigs_bdd <= cap_bdd))

        branch_sections[label] = {
            "weyl_gram_err": gram_err,
            "V_comp_hs_norm": V_comp_hs_norm,
            "min_eig_V_comp": min_eig_V_comp,
            "min_eig_T_plus_V_comp": min_eig_T_plus_V_comp,
            "v_comp_on_weyl": v_comp_on_weyl,
            "tv_comp_weyl_res": tv_comp_weyl_res,
            "rank_comp_halfline": rank_comp_halfline,
            "rank_comp_nonneg": rank_comp_nonneg,
            "V_bdd_section_norm": V_bdd_section_norm,
            "V_bdd_infinite_norm": V_bdd_infinite_norm,
            "rayleigh_max": rayleigh_max,
            "variational_ceiling_section": variational_ceiling_section,
            "variational_ceiling_infinite": variational_ceiling_infinite,
            "cap_bdd": cap_bdd,
            "tail_subspace_dim": Q_tail.shape[1],
            "rank_bdd": rank_bdd,
        }

    return {
        "V0_norm": V0_norm,
        "resolvent_id_err": resolvent_id_err,
        "max_weyl_shift": max_weyl_shift,
        "rank_TV0_cap5": rank_TV0_cap5,
        "rank_T0_cap5_plus_V": rank_T0_cap5_plus_V,
        "ns_tail": ns_tail,
        "weyl_residuals": weyl_residuals,
        "V_bdd_infinite_norm": V_bdd_infinite_norm,
        "branch_sections": branch_sections,
    }
