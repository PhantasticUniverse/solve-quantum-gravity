"""Part II: Certified mpmath.iv Banach-ball CAP for v2/v4 App. A.4's nonlinear H^2 Darboux PDE.

Certifies existence, uniqueness, and real-analyticity of solutions to Chandrasekaran
arXiv:2611.34924v2/v4 App. A.4 Eq. (A.44) on the full characteristic triangle
  T_eps = {(r, l) : r >= 0, l >= 0, r + l <= a = 1 - eps},   w = 1 - r - l in [eps, 1],
with target hyperbolic plane H^2 metric g = diag(1, exp(2 Z^1)) of Eq. (4.15c):
  d_r d_l Z^1 - exp(2 Z^1) (d_r Z^2)(d_l Z^2) = (d_r Z^1 + d_l Z^1) / w,
  d_r d_l Z^2 + (d_r Z^1)(d_l Z^2) + (d_l Z^1)(d_r Z^2) = (d_r Z^2 + d_l Z^2) / w.

Method (Radii-Polynomial / Newton-Kantorovich Theorem in a Simplex-Weighted Wiener Algebra):
  1. Rescale tr = r/a, tl = l/a (tr, tl >= 0, tr + tl <= 1) and work in the unital commutative
     Banach algebra A_nu of 2D power series f(tr, tl) = sum_{m,n >= 0} f_{m,n} tr^m tl^n with
       ||f||_nu = sum_{m,n >= 0} |f_{m,n}| * nu^{m+n} / C(m+n, m)   (nu > 1, a * nu < 1).
     Submultiplicativity holds by Vandermonde's identity C(m1+m2+n1+n2, m1+m2) >= C(m1+n1, m1) C(m2+n2, m2);
     uniform triangle control sup_{T_eps} |f| <= ||f||_nu holds by the binomial theorem;
     the pole W = a / (1 - a(tr + tl)) has exact norm ||W||_nu = a / (1 - a*nu)^2;
     and the integral operators I_tr, I_tl satisfy ||I pi_{>=k}|| <= nu / (k + 1).
  2. Introduce E = exp(2 Z^1) and first derivatives u^a = d_{tr} Z^a, v^a = d_{tl} Z^a to convert
     Eq. (A.44) into the exact cubic polynomial fixed-point system F(x) = 0 on X = A_nu^5
     (with weighted l1 product norm ||x||_X = sum_{c=1}^4 ||x_c||_nu + gamma_5 ||x_5||_nu).
     Exact closure d_{tl} u^a = d_{tr} v^a and E = exp(2 Z^1) follow identically from F(x) = 0.
  3. Because I_tr and I_tl strictly increase total degree m + n, the finite Jacobian DF^(N)(xbar)
     is unit lower-triangular by total degree and Pi_N DT(xbar) Pi_inf == 0 identically.
  4. Every bound (Y_0, Z_0, Z_1, Z_2(r), ||A_N||, p(r_*)) is rigorously enclosed with ZERO
     heuristic floating-point tolerances:
       - A_N is chosen as an exact dyadic rational matrix A_N = 2^{-S} A_int (S = 28);
       - The exact mpmath.iv Jacobian J_N is enclosed as 2^{-S} J_int +/- 2^{-S_rad} R_int;
       - 2^{2S} I - A_int J_int and |A_int| R_int are computed BIT-EXACTLY via radix-2^{18}
         int64 arithmetic with programmatic overflow assertions (zero rounding error);
       - All norms, infinite-tail bounds, and p(r_*) < 0 checks are evaluated in mpmath.iv.
  5. Connects directly to Santos arXiv:2612.00157v1 by contrasting App. A.4's ultralocal-in-angle
     first-derivative shear regularity with the full 4D Bondi-Sachs (App. B.1 Eq. (B.1))
     evolution, where angular gradients of F and V^A couple to second radial derivatives d_r^2 q_AB
     and full angular gradients.
"""

from __future__ import annotations

import math
from typing import Callable

import numpy as np
import sympy as sp
from mpmath import iv

# ---------------------------------------------------------------------- Simplex Banach algebra helpers
def _iv_sinh(x: iv.mpf) -> iv.mpf:
    return (iv.exp(x) - iv.exp(-x)) / iv.mpf(2)


def _iv_cosh(x: iv.mpf) -> iv.mpf:
    return (iv.exp(x) + iv.exp(-x)) / iv.mpf(2)


def _iv_tanh(x: iv.mpf) -> iv.mpf:
    ex = iv.exp(2 * x)
    return (ex - iv.mpf(1)) / (ex + iv.mpf(1))


def simplex_weight(m: int, n: int, nu: iv.mpf) -> iv.mpf:
    """Weight w_{m,n} = nu^{m+n} / C(m+n, m) of the simplex-weighted Wiener algebra A_nu."""
    return (nu ** (m + n)) / iv.mpf(math.comb(m + n, m))


def degree_index_table(degree: int) -> tuple[list[tuple[int, int]], dict[tuple[int, int], int]]:
    """Canonical ordering of 2D multi-indices (m, n) with total degree m + n <= degree."""
    idx_list = [(m, k - m) for k in range(degree + 1) for m in range(k + 1)]
    idx_map = {mn: i for i, mn in enumerate(idx_list)}
    return idx_list, idx_map


def _poly_mul_iv(
    a_dict: dict[tuple[int, int], iv.mpf],
    b_dict: dict[tuple[int, int], iv.mpf],
) -> dict[tuple[int, int], iv.mpf]:
    out: dict[tuple[int, int], iv.mpf] = {}
    for (m1, n1), v1 in a_dict.items():
        if v1 == 0:
            continue
        for (m2, n2), v2 in b_dict.items():
            if v2 == 0:
                continue
            key = (m1 + m2, n1 + n2)
            out[key] = out.get(key, iv.mpf(0)) + v1 * v2
    return out


def _deg_norms_iv(poly: dict[tuple[int, int], iv.mpf], nu: iv.mpf) -> dict[int, iv.mpf]:
    """Group A_nu norm contributions by exact total degree k = m + n."""
    out: dict[int, iv.mpf] = {}
    for (m, n), val in poly.items():
        if val == 0:
            continue
        k = m + n
        w = simplex_weight(m, n, nu)
        out[k] = out.get(k, iv.mpf(0)) + abs(val) * w
    return out


# ---------------------------------------------------------------------- Bit-exact radix-2^18 int64 matmul
_RADIX_BITS = 18
_RADIX_MASK = (1 << _RADIX_BITS) - 1
_MAX_SLICE_SUM = (1 << 60)  # strict guard well below int64 max 2^63 - 1


def _split3_int64(mat: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Exact signed 3-chunk radix-2^18 decomposition: mat == c0 + (c1 << 18) + (c2 << 36)."""
    if mat.dtype != np.int64:
        raise TypeError("Expected int64 array for bit-exact radix decomposition.")
    c0 = mat & _RADIX_MASK
    q1 = mat >> _RADIX_BITS
    c1 = q1 & _RADIX_MASK
    c2 = q1 >> _RADIX_BITS
    if not np.array_equal(c0 + (c1 << _RADIX_BITS) + (c2 << (2 * _RADIX_BITS)), mat):
        raise ArithmeticError("Radix-2^18 decomposition reconstruction check failed.")
    return c0, c1, c2


def exact_int64_matmul_radix(a_int: np.ndarray, b_int: np.ndarray) -> list[np.ndarray]:
    """Compute exact integer matrix product A @ B as 5 int64 radix-2^18 limb matrices P[0..4].

    Satisfies sum_{p=0}^4 P[p] * 2^{18 p} == A @ B bit-for-bit with zero rounding error.
    Asserts strict no-overflow bounds on every slice product before multiplication.
    """
    if a_int.ndim != 2 or b_int.ndim != 2 or a_int.shape[1] != b_int.shape[0]:
        raise ValueError(f"Incompatible shapes for matrix product: {a_int.shape} vs {b_int.shape}.")
    k_dim = a_int.shape[1]
    a_limbs = _split3_int64(a_int)
    b_limbs = _split3_int64(b_int)

    a_max = [int(np.max(np.abs(limb))) if limb.size else 0 for limb in a_limbs]
    b_max = [int(np.max(np.abs(limb))) if limb.size else 0 for limb in b_limbs]

    limbs = [np.zeros((a_int.shape[0], b_int.shape[1]), dtype=np.int64) for _ in range(5)]
    running_bound = [0] * 5
    for i in range(3):
        for j in range(3):
            term_bound = k_dim * a_max[i] * b_max[j]
            running_bound[i + j] += term_bound
            if running_bound[i + j] >= _MAX_SLICE_SUM:
                raise OverflowError(
                    f"Radix-2^18 int64 overflow guard triggered on limb {i + j}: "
                    f"bound {running_bound[i + j]} >= {_MAX_SLICE_SUM}."
                )
            limbs[i + j] += a_limbs[i] @ b_limbs[j]
    return limbs


def exact_identity_minus_product_int64(
    a_int: np.ndarray,
    j_int: np.ndarray,
    shift_bits: int,
) -> np.ndarray:
    """Compute E = 2^{2*shift_bits} * I - A_int @ J_int bit-exactly as a single int64 matrix.

    Propagates exact integer carries across the 5 radix-2^18 limbs and asserts that all
    upper limbs cancel identically to zero, proving E fits without overflow in int64.
    """
    dim = a_int.shape[0]
    if a_int.shape != (dim, dim) or j_int.shape != (dim, dim):
        raise ValueError("Expected square matrices of matching dimension.")
    limbs = exact_int64_matmul_radix(a_int, j_int)

    # Negate limbs to represent -A_int @ J_int, then add 2^{2*shift_bits} on the diagonal!
    # 2*shift_bits = q_limb * 18 + r_bits
    q_limb, r_bits = divmod(2 * shift_bits, _RADIX_BITS)
    if q_limb >= 5:
        raise ValueError(f"shift_bits={shift_bits} exceeds 5-limb radix capacity.")
    neg_limbs = [-limb for limb in limbs]
    diag_idx = np.arange(dim)
    neg_limbs[q_limb][diag_idx, diag_idx] += np.int64(1 << r_bits)

    # Exact signed carry propagation from limb 0 -> limb 4:
    # We decompose each limb into low 18 bits and arithmetic right shift carry.
    # For the top limb, check that exact value is tiny enough to recombine cleanly into int64.
    carries = [np.zeros((dim, dim), dtype=np.int64) for _ in range(5)]
    acc = np.zeros((dim, dim), dtype=np.int64)
    for p in range(4):
        cur = neg_limbs[p] + acc
        carries[p] = cur & _RADIX_MASK
        acc = cur >> _RADIX_BITS
    top = neg_limbs[4] + acc
    # Exact value = carries[0] + carries[1]*2^18 + carries[2]*2^36 + carries[3]*2^54 + top*2^72.
    # Because I - A_N J_N is tiny, signed representation has top in {-1, 0} (sign extension!).
    # Normalize around 0: exact_val = carries[0] + carries[1]*2^18 + carries[2]*2^36 + (carries[3] + top*2^18)*2^54.
    high3 = carries[3] + (top << _RADIX_BITS)
    # To fit cleanly in int64 with zero overflow when multiplying by 2^54, require |high3| <= 2^7 = 128
    # (for residual ~ 2^{-28}, |E| ~ 2^{28}, so high3 is 0 or -1!).
    max_high3 = int(np.max(np.abs(high3)))
    if max_high3 > 128:
        raise OverflowError(f"Residual 2^(2S)*I - A_int*J_int too large for single int64: max_high3={max_high3}.")
    low = carries[0] + (carries[1] << _RADIX_BITS) + (carries[2] << (2 * _RADIX_BITS))
    result = low + (high3 << (3 * _RADIX_BITS))
    return result


def exact_nonneg_product_upper_iv(
    abs_a_int: np.ndarray,
    r_int: np.ndarray,
    shift_a: int,
    shift_r: int,
    full_w: list[iv.mpf],
) -> iv.mpf:
    """Compute exact mpmath.iv upper bound on weighted l1 norm of (2^{-shift_a} |A_int|)(2^{-shift_r} R_int)."""
    limbs = exact_int64_matmul_radix(abs_a_int, r_int)
    # Column-wise weighted norm: max_j (1/w_j) * sum_i (sum_p limbs[p][i, j] * 2^{18p}) * w_i * 2^{-(shift_a+shift_r)}
    dim = abs_a_int.shape[0]
    scale_inv = iv.mpf(1) / iv.mpf(1 << (shift_a + shift_r))
    # First compute non-negative integer weighted column sums? Even faster: sum each limb with w_i in iv!
    # Use float64-free exact iv summation only over nonzero entries? Wait: dim <= 600, so looping i,j in Python
    # over 5 limbs would be 5*360k. Instead, collapse limbs into exact int64 first (asserting no overflow)!
    # Since R_int is tiny (radius <= 2^12) and |A_int| ~ 2^{30}, max entry of |A_int|@R_int < 2^{48} << 2^{62}!
    for p in range(5):
        if int(np.min(limbs[p])) < 0:
            raise ArithmeticError("Negative limb in nonnegative matrix product.")
    # Exact carry propagation for nonnegative matrices:
    acc = np.zeros((dim, dim), dtype=np.int64)
    c_limbs = []
    for p in range(4):
        cur = limbs[p] + acc
        c_limbs.append(cur & _RADIX_MASK)
        acc = cur >> _RADIX_BITS
    top = limbs[4] + acc
    if int(np.max(top)) != 0 or int(np.max(c_limbs[3])) > 128:
        raise OverflowError("Nonnegative radius product exceeds single int64 safe bound.")
    prod_int = c_limbs[0] + (c_limbs[1] << _RADIX_BITS) + (c_limbs[2] << (2 * _RADIX_BITS)) + (c_limbs[3] << (3 * _RADIX_BITS))

    # Exact mpmath.iv weighted column norm using integer upper-bound weights!
    # Convert w_i <= W_hi_int[i] / 2^W_BITS (exact integer ceiling) so w_hi @ prod_int is ALSO bit-exact!
    return _weighted_l1_norm_int64_iv(prod_int, scale_inv, full_w)


def _exact_iv_ceil_scaled(val_iv: iv.mpf, scale_int: int) -> int:
    """Return an exact int n certified in mpmath.iv to satisfy n / scale_int >= val_iv.b."""
    scaled_iv = val_iv * iv.mpf(scale_int)
    n = int(math.ceil(float(scaled_iv.b)))
    inv_s = iv.mpf(1) / iv.mpf(scale_int)
    while (iv.mpf(n) * inv_s).a < val_iv.b:
        n += 1
    return n


def _weighted_l1_norm_int64_iv(
    nonneg_int: np.ndarray,
    scale_iv: iv.mpf,
    full_w: list[iv.mpf],
) -> iv.mpf:
    """Exact mpmath.iv upper bound on max_j (1/w_j) * sum_i (scale_iv * nonneg_int[i, j]) * w_i.

    Avoids any float64 matmul rounding by bracketing each weight w_i from above with an exact
    24-bit integer ceiling W_i = ceil(w_i.b * 2^24) and evaluating W_row @ nonneg_int via
    exact Python-int / radix-2^18 int64 dot products!
    """
    dim = nonneg_int.shape[0]
    w_shift = 24
    w_scale = 1 << w_shift
    w_hi_int = np.array([_exact_iv_ceil_scaled(w, w_scale) for w in full_w], dtype=np.int64)
    inv_w_scale = iv.mpf(1) / iv.mpf(w_scale)

    # Compute exact 1 x dim matrix product w_hi_int[None, :] @ nonneg_int via radix-2^18!
    limbs = exact_int64_matmul_radix(w_hi_int[None, :], nonneg_int)
    best = iv.mpf(0)
    two18 = iv.mpf(1 << _RADIX_BITS)
    for j in range(dim):
        # Exact Python integer reconstruction of column j weighted sum:
        col_int = 0
        for p in range(5):
            col_int += int(limbs[p][0, j]) << (_RADIX_BITS * p)
        col_val = (iv.mpf(col_int) * inv_w_scale * scale_iv) / full_w[j]
        if col_val.b > best.b:
            best = col_val
    return best


# ---------------------------------------------------------------------- Axis data builders
def default_curved_axis_data(
    a: iv.mpf,
    delta: iv.mpf,
    degree: int,
    nu: iv.mpf,
) -> dict[str, object]:
    """Asymmetric two-polarization smooth curved Goursat axis data on [0, a].

      z_L(1 - a*tr) = (delta * a*tr + (delta/2) * (a*tr)^2,  0.8 * delta * a*tr),
      z_R(1 - a*tl) = (0.7 * delta * a*tl, -0.9 * delta * a*tl + 0.4 * delta * (a*tl)^2),
    matching at S (tr = tl = 0) with z_L(1) = z_R(1) = (0, 0).
    """
    idx_list, idx_map = degree_index_table(degree)
    d_len = len(idx_list)
    d1, d2, d3 = delta, delta / iv.mpf(2), delta * iv.mpf("0.8")
    e1, e2, e3 = delta * iv.mpf("0.7"), -delta * iv.mpf("0.9"), delta * iv.mpf("0.4")

    x0 = [[iv.mpf(0)] * d_len for _ in range(5)]
    x0[0][idx_map[(0, 0)]] = d1 * a
    if degree >= 1:
        x0[0][idx_map[(1, 0)]] = 2 * d2 * a * a
    x0[1][idx_map[(0, 0)]] = d3 * a
    x0[2][idx_map[(0, 0)]] = e1 * a
    x0[3][idx_map[(0, 0)]] = e2 * a
    if degree >= 1:
        x0[3][idx_map[(0, 1)]] = 2 * e3 * a * a

    alpha_e = 2 * e1 * a
    for n in range(degree + 1):
        x0[4][idx_map[(0, n)]] = (alpha_e ** n) / iv.mpf(math.factorial(n))
    abs_ae_nu = abs(alpha_e) * nu
    x0_tails = [
        iv.mpf(0),
        iv.mpf(0),
        iv.mpf(0),
        iv.mpf(0),
        (abs_ae_nu ** (degree + 1)) / iv.mpf(math.factorial(degree + 1)) * iv.exp(abs_ae_nu),
    ]

    def z_r_eval(tl: iv.mpf) -> tuple[iv.mpf, iv.mpf]:
        return (e1 * a * tl, e2 * a * tl + e3 * (a * tl) ** 2)

    def z_l_eval(tr: iv.mpf) -> tuple[iv.mpf, iv.mpf]:
        return (d1 * a * tr + d2 * (a * tr) ** 2, d3 * a * tr)

    return {
        "x0": x0,
        "x0_tails": x0_tails,
        "z_l_eval": z_l_eval,
        "z_r_eval": z_r_eval,
        "z0": (iv.mpf(0), iv.mpf(0)),
        "label": "asymmetric_curved_two_pol",
    }


def geodesic_benchmark_axis_data(
    a: iv.mpf,
    delta: iv.mpf,
    degree: int,
    nu: iv.mpf,
) -> dict[str, object]:
    """Exact hyperbolic geodesic benchmark solution of Eq. (A.44) (Audit 20 Sec. 1):

      Z^1(r, l) = log cosh(U(r, l)),   Z^2(r, l) = tanh(U(r, l)),
      w U(r, l) = F(r) + G(l),   F(r) = delta * r * (1 - r),   G(l) = delta * l * (1 - l).

    Since F(r)/(1-r) = delta * r and G(l)/(1-l) = delta * l, the axis data U_L(tr) = delta * a * tr
    and U_R(tl) = delta * a * tl are linear (entire!), while the interior solution
      U(tr, tl) = delta * a * (tr*(1 - a*tr) + tl*(1 - a*tl)) / (1 - a*(tr + tl))
    is genuinely 2D, non-separable, and curved on H^2 (nonzero Christoffel term everywhere).

    Exact derivatives on the axes:
      u_0^1(tr) = c * tanh(c * tr),   u_0^2(tr) = c * sech^2(c * tr),   E_0(tl) = cosh^2(c * tl),
    where c = delta * a. Cauchy-estimate tail bounds on |s| <= R_c = 1.2 / |c| (< pi/(2|c|)) give
    exponentially tiny certified axis truncation errors in mpmath.iv!
    """
    idx_list, idx_map = degree_index_table(degree)
    d_len = len(idx_list)
    x0 = [[iv.mpf(0)] * d_len for _ in range(5)]

    c_val = delta * a
    # Solve 1D ODEs in power series up to degree N for T(s) = tanh(c*s), S(s) = sech^2(c*s), C(s) = cosh^2(c*s):
    #   T' = c * S,   S = 1 - T^2,   C' = 2 * c * C * T,   T(0) = 0, S(0) = 1, C(0) = 1.
    t_ser = [iv.mpf(0)] * (degree + 1)
    s_ser = [iv.mpf(0)] * (degree + 1)
    c_ser = [iv.mpf(0)] * (degree + 1)
    s_ser[0] = iv.mpf(1)
    c_ser[0] = iv.mpf(1)

    for k in range(degree):
        t_ser[k + 1] = c_val * s_ser[k] / iv.mpf(k + 1)
        t2_k1 = sum((t_ser[j] * t_ser[k + 1 - j] for j in range(k + 2)), iv.mpf(0))
        s_ser[k + 1] = -t2_k1
        ct_k = sum((c_ser[j] * t_ser[k - j] for j in range(k + 1)), iv.mpf(0))
        c_ser[k + 1] = iv.mpf(2) * c_val * ct_k / iv.mpf(k + 1)

    for k in range(degree + 1):
        u0_1_k = c_val * t_ser[k]
        u0_2_k = c_val * s_ser[k]
        x0[0][idx_map[(k, 0)]] = u0_1_k
        x0[1][idx_map[(k, 0)]] = u0_2_k
        x0[2][idx_map[(0, k)]] = u0_1_k
        x0[3][idx_map[(0, k)]] = u0_2_k
        x0[4][idx_map[(0, k)]] = c_ser[k]

    # Rigorous Cauchy tail bounds on |s| = R_c where |c * s| <= M_U = 1.2 < pi/2:
    abs_c = abs(c_val)
    if abs_c.b == 0:
        x0_tails = [iv.mpf(0)] * 5
    else:
        m_u = iv.mpf("1.2")
        r_c = iv.mpf((m_u / abs_c).a)
        if r_c.a <= nu.b:
            raise ValueError("Geodesic benchmark requires |delta * a| * nu < 1.2 for Cauchy disk R_c > nu.")
        cos_mu = iv.cos(m_u)
        m_u01 = (_iv_sinh(m_u) / cos_mu) * abs_c
        m_u02 = (iv.mpf(1) / (cos_mu ** 2)) * abs_c
        m_e0 = _iv_cosh(m_u) ** 2
        ratio = nu / r_c
        tail_factor = (ratio ** (degree + 1)) / (iv.mpf(1) - ratio)
        x0_tails = [
            m_u01 * tail_factor,
            m_u02 * tail_factor,
            m_u01 * tail_factor,
            m_u02 * tail_factor,
            m_e0 * tail_factor,
        ]

    def exact_solution_eval(tr: iv.mpf, tl: iv.mpf) -> tuple[iv.mpf, iv.mpf, iv.mpf, iv.mpf, iv.mpf, iv.mpf, iv.mpf]:
        """Exact closed-form (Z^1, Z^2, u^1, u^2, v^1, v^2, E) of the geodesic solution."""
        r_phys = a * tr
        l_phys = a * tl
        w_val = iv.mpf(1) - r_phys - l_phys
        num_u = delta * (r_phys * (iv.mpf(1) - r_phys) + l_phys * (iv.mpf(1) - l_phys))
        u_val = num_u / w_val
        # d_{tr} U = a * d_r U = a * (delta*(1 - 2r)*w + num_u) / w^2
        du_tr = a * (delta * (iv.mpf(1) - iv.mpf(2) * r_phys) * w_val + num_u) / (w_val ** 2)
        du_tl = a * (delta * (iv.mpf(1) - iv.mpf(2) * l_phys) * w_val + num_u) / (w_val ** 2)
        z1 = iv.log(_iv_cosh(u_val))
        z2 = _iv_tanh(u_val)
        th = _iv_tanh(u_val)
        ch = _iv_cosh(u_val)
        sech2 = iv.mpf(1) / (ch ** 2)
        return z1, z2, th * du_tr, sech2 * du_tr, th * du_tl, sech2 * du_tl, ch ** 2

    def z_axis_eval(s: iv.mpf) -> tuple[iv.mpf, iv.mpf]:
        u_val = c_val * s
        return (iv.log(_iv_cosh(u_val)), _iv_tanh(u_val))

    return {
        "x0": x0,
        "x0_tails": x0_tails,
        "z_l_eval": z_axis_eval,
        "z_r_eval": z_axis_eval,
        "z0": (iv.mpf(0), iv.mpf(0)),
        "exact_solution_eval": exact_solution_eval,
        "label": "exact_hyperbolic_geodesic",
    }


# ---------------------------------------------------------------------- Certified Radii-Polynomial CAP
def certify_darboux_pde_cap(
    eps_str: str = "0.5",
    delta_str: str = "0.15",
    degree: int = 16,
    nu_str: str = "1.01",
    gamma5_str: str = "0.25",
    m_extra: int = 18,
    axis_builder: Callable[[iv.mpf, iv.mpf, int, iv.mpf], dict[str, object]] = default_curved_axis_data,
    dps: int = 30,
    shift_bits: int = 28,
) -> dict[str, object]:
    """Run the 100% rigorous mpmath.iv + bit-exact int64 Radii-Polynomial CAP for Eq. (A.44).

    Returns a certificate dictionary containing:
      - ``certified``: True iff Z_0 < 1, 1 - Z_1^{tot} > 0, and p(r_*) < 0 in mpmath.iv.
      - ``Y0``, ``Z0``, ``Z1_inf_N``, ``Z1_inf_inf``, ``Z1_tot``, ``Z2_rstar``, ``A_norm``:
        exact mpmath.iv upper enclosures (and float summaries).
      - ``r_star``: certified Banach-ball radius r_* > 0 (or None if contraction fails).
      - ``p_rstar``: certified negative value p(r_*) < 0 (upper endpoint < 0).
      - ``xbar``: exact midpoint approximate polynomial coefficients (5 lists of iv.mpf).
      - ``axis_data``: axis data dictionary for hypotenuse reconstruction.
    """
    iv.dps = dps
    eps = iv.mpf(eps_str)
    a = iv.mpf(1) - eps
    nu = iv.mpf(nu_str)
    gamma5 = iv.mpf(gamma5_str)
    delta = iv.mpf(delta_str)
    comp_w = [iv.mpf(1), iv.mpf(1), iv.mpf(1), iv.mpf(1), gamma5]

    q = a * nu
    if not (nu.a > 1 and q.b < 1):
        raise ValueError(f"Require nu > 1 and (1 - eps)*nu < 1, got nu={nu_str}, a*nu={float(q.b):.4f}.")

    idx_list, idx_map = degree_index_table(degree)
    d_len = len(idx_list)
    dim = 5 * d_len
    weights = [simplex_weight(m, n, nu) for m, n in idx_list]
    full_w = [comp_w[c] * weights[i] for c in range(5) for i in range(d_len)]

    # Exact pole series W(tr, tl) = a / (1 - a*(tr + tl)) up to M_W = degree + m_extra, plus exact closed-form tail
    m_w = degree + m_extra
    w_norm = a / ((iv.mpf(1) - q) ** 2)
    w_tail = a * ((m_w + 2) * (q ** (m_w + 1)) - (m_w + 1) * (q ** (m_w + 2))) / ((iv.mpf(1) - q) ** 2)
    w_cache = {
        (m, k - m): iv.mpf(math.comb(k, m)) * (a ** (k + 1))
        for k in range(m_w + 1)
        for m in range(k + 1)
    }

    axis_data = axis_builder(a, delta, degree, nu)
    x0: list[list[iv.mpf]] = axis_data["x0"]  # type: ignore[assignment]
    x0_tails: list[iv.mpf] = axis_data["x0_tails"]  # type: ignore[assignment]

    # Step 1: Compute candidate finite approximate solution xbar in float64 (degree-by-degree recursion),
    # then promote every entry to an EXACT dyadic rational point interval iv.mpf(float_val)!
    a_f = float(a.mid)
    w_f_map = {(m, k - m): math.comb(k, m) * (a_f ** (k + 1)) for k in range(degree + 1) for m in range(k + 1)}
    x0_f = [[float(v.mid) for v in comp] for comp in x0]
    xb_f = [[0.0] * d_len for _ in range(5)]
    u2v2_f = [0.0] * d_len

    def _mul_f(arr_a: list[float], arr_b: list[float], m: int, n: int) -> float:
        s = 0.0
        for m1 in range(m + 1):
            for n1 in range(n + 1):
                s += arr_a[idx_map[(m1, n1)]] * arr_b[idx_map[(m - m1, n - n1)]]
        return s

    for k in range(degree + 1):
        for m in range(k + 1):
            n = k - m
            idx = idx_map[(m, n)]
            if n == 0:
                xb_f[0][idx] = x0_f[0][idx]
                xb_f[1][idx] = x0_f[1][idx]
            else:
                nm = n - 1
                r1 = (
                    sum(
                        w_f_map[(m1, n1)]
                        * (xb_f[0][idx_map[(m - m1, nm - n1)]] + xb_f[2][idx_map[(m - m1, nm - n1)]])
                        for m1 in range(m + 1)
                        for n1 in range(nm + 1)
                    )
                    + _mul_f(xb_f[4], u2v2_f, m, nm)
                )
                xb_f[0][idx] = x0_f[0][idx] + r1 / n
                r2 = (
                    sum(
                        w_f_map[(m1, n1)]
                        * (xb_f[1][idx_map[(m - m1, nm - n1)]] + xb_f[3][idx_map[(m - m1, nm - n1)]])
                        for m1 in range(m + 1)
                        for n1 in range(nm + 1)
                    )
                    - _mul_f(xb_f[0], xb_f[3], m, nm)
                    - _mul_f(xb_f[1], xb_f[2], m, nm)
                )
                xb_f[1][idx] = x0_f[1][idx] + r2 / n
            if m == 0:
                xb_f[2][idx] = x0_f[2][idx]
                xb_f[3][idx] = x0_f[3][idx]
                xb_f[4][idx] = x0_f[4][idx]
            else:
                mm = m - 1
                r3 = (
                    sum(
                        w_f_map[(m1, n1)]
                        * (xb_f[0][idx_map[(mm - m1, n - n1)]] + xb_f[2][idx_map[(mm - m1, n - n1)]])
                        for m1 in range(mm + 1)
                        for n1 in range(n + 1)
                    )
                    + _mul_f(xb_f[4], u2v2_f, mm, n)
                )
                xb_f[2][idx] = x0_f[2][idx] + r3 / m
                r4 = (
                    sum(
                        w_f_map[(m1, n1)]
                        * (xb_f[1][idx_map[(mm - m1, n - n1)]] + xb_f[3][idx_map[(mm - m1, n - n1)]])
                        for m1 in range(mm + 1)
                        for n1 in range(n + 1)
                    )
                    - _mul_f(xb_f[0], xb_f[3], mm, n)
                    - _mul_f(xb_f[1], xb_f[2], mm, n)
                )
                xb_f[3][idx] = x0_f[3][idx] + r4 / m
                xb_f[4][idx] = x0_f[4][idx] + 2.0 * _mul_f(xb_f[4], xb_f[0], mm, n) / m
            u2v2_f[idx] = _mul_f(xb_f[1], xb_f[3], m, n)

    # Promote xbar to exact point intervals (zero width!)
    xbar = [[iv.mpf(v) for v in comp] for comp in xb_f]
    xbar_d = [{idx_list[i]: xbar[c][i] for i in range(d_len) if xbar[c][i] != 0} for c in range(5)]

    # Step 2: Rigorous mpmath.iv evaluation of F(xbar) = (F_N, F_tail)
    u1_p_v1 = {
        mn: xbar_d[0].get(mn, iv.mpf(0)) + xbar_d[2].get(mn, iv.mpf(0))
        for mn in set(xbar_d[0]) | set(xbar_d[2])
    }
    u2_p_v2 = {
        mn: xbar_d[1].get(mn, iv.mpf(0)) + xbar_d[3].get(mn, iv.mpf(0))
        for mn in set(xbar_d[1]) | set(xbar_d[3])
    }
    n1_d = _poly_mul_iv(w_cache, u1_p_v1)
    u2v2_d = _poly_mul_iv(xbar_d[1], xbar_d[3])
    for mn, val in _poly_mul_iv(xbar_d[4], u2v2_d).items():
        n1_d[mn] = n1_d.get(mn, iv.mpf(0)) + val

    n2_d = _poly_mul_iv(w_cache, u2_p_v2)
    for prod_d in (_poly_mul_iv(xbar_d[0], xbar_d[3]), _poly_mul_iv(xbar_d[1], xbar_d[2])):
        for mn, val in prod_d.items():
            n2_d[mn] = n2_d.get(mn, iv.mpf(0)) - val

    n5_d = {mn: iv.mpf(2) * val for mn, val in _poly_mul_iv(xbar_d[4], xbar_d[0]).items()}

    f_n = [iv.mpf(0)] * dim
    f_tail_norm = sum((comp_w[c] * x0_tails[c] for c in range(5)), iv.mpf(0))

    def _add_integrated_residual(comp: int, integrand_d: dict[tuple[int, int], iv.mpf], axis: str) -> None:
        nonlocal f_tail_norm
        for i in range(d_len):
            f_n[comp * d_len + i] = xbar[comp][i] - x0[comp][i]
        for (m, n), val in integrand_d.items():
            m2, n2, div = (m, n + 1, n + 1) if axis == "l" else (m + 1, n, m + 1)
            term = val / iv.mpf(div)
            if m2 + n2 <= degree:
                f_n[comp * d_len + idx_map[(m2, n2)]] -= term
            else:
                f_tail_norm += comp_w[comp] * abs(term) * simplex_weight(m2, n2, nu)

    _add_integrated_residual(0, n1_d, "l")
    _add_integrated_residual(1, n2_d, "l")
    _add_integrated_residual(2, n1_d, "r")
    _add_integrated_residual(3, n2_d, "r")
    _add_integrated_residual(4, n5_d, "r")

    norms = [sum((abs(xbar[c][i]) * weights[i] for i in range(d_len)), iv.mpf(0)) for c in range(5)]
    # Exact ultra-tail from W_{>M_W}: modes have degree >= M_W + 1, after integration >= M_W + 2
    ultra_tail = (nu / iv.mpf(m_w + 2)) * w_tail * (2 * (norms[0] + norms[2]) + 2 * (norms[1] + norms[3]))
    f_tail_norm += ultra_tail

    # Step 3: Build EXACT mpmath.iv finite Jacobian J_N, split into exact int64 J_int and exact integer radius R_int,
    # construct exact dyadic rational candidate inverse A_N = 2^{-S} A_int, and certify Z_0 and ||A_N|| BIT-EXACTLY!
    eu2_d = _poly_mul_iv(xbar_d[4], xbar_d[1])
    ev2_d = _poly_mul_iv(xbar_d[4], xbar_d[3])

    w_iv_vec = [w_cache[mn] for mn in idx_list]
    u2v2_iv_vec = [u2v2_d.get(mn, iv.mpf(0)) for mn in idx_list]
    eu2_iv_vec = [eu2_d.get(mn, iv.mpf(0)) for mn in idx_list]
    ev2_iv_vec = [ev2_d.get(mn, iv.mpf(0)) for mn in idx_list]
    w_minus_v1 = [w_iv_vec[i] - xbar[2][i] for i in range(d_len)]
    w_minus_u1 = [w_iv_vec[i] - xbar[0][i] for i in range(d_len)]
    two_e_iv = [iv.mpf(2) * xbar[4][i] for i in range(d_len)]
    two_u1_iv = [iv.mpf(2) * xbar[0][i] for i in range(d_len)]

    scale_j = 1 << shift_bits
    inv_scale_j = iv.mpf(1) / iv.mpf(scale_j)
    # Radius bits: capture |J_iv - J_int * 2^{-S}| <= R_int * 2^{-S_rad} with S_rad = shift_bits + 12
    shift_rad = shift_bits + 12
    scale_rad = 1 << shift_rad

    j_int = np.zeros((dim, dim), dtype=np.int64)
    r_int = np.zeros((dim, dim), dtype=np.int64)
    for i in range(dim):
        j_int[i, i] = np.int64(scale_j)

    def _encode_j_entry(row: int, col: int, val_iv: iv.mpf) -> None:
        mid_scaled = int(round(float(val_iv.mid) * scale_j))
        j_int[row, col] = np.int64(mid_scaled)
        # Exact mpmath.iv enclosure of deviation |val_iv - mid_scaled * 2^{-S}|:
        dev = abs(val_iv - iv.mpf(mid_scaled) * inv_scale_j)
        rad_ceil = _exact_iv_ceil_scaled(dev, scale_rad)
        r_int[row, col] = np.int64(rad_ceil)

    # Precompute all (row, col) index pairs once
    for col_i, (mc, nc) in enumerate(idx_list):
        for row_i, (mr, nr) in enumerate(idx_list):
            if mr >= mc and nr >= nc + 1:
                si = idx_map[(mr - mc, nr - 1 - nc)]
                inv_div = iv.mpf(1) / iv.mpf(nr)
                _encode_j_entry(0 * d_len + row_i, 0 * d_len + col_i, -w_iv_vec[si] * inv_div)
                _encode_j_entry(0 * d_len + row_i, 2 * d_len + col_i, -w_iv_vec[si] * inv_div)
                _encode_j_entry(0 * d_len + row_i, 1 * d_len + col_i, -ev2_iv_vec[si] * inv_div)
                _encode_j_entry(0 * d_len + row_i, 3 * d_len + col_i, -eu2_iv_vec[si] * inv_div)
                _encode_j_entry(0 * d_len + row_i, 4 * d_len + col_i, -u2v2_iv_vec[si] * inv_div)
                _encode_j_entry(1 * d_len + row_i, 1 * d_len + col_i, -w_minus_v1[si] * inv_div)
                _encode_j_entry(1 * d_len + row_i, 3 * d_len + col_i, -w_minus_u1[si] * inv_div)
                _encode_j_entry(1 * d_len + row_i, 0 * d_len + col_i, xbar[3][si] * inv_div)
                _encode_j_entry(1 * d_len + row_i, 2 * d_len + col_i, xbar[1][si] * inv_div)
            if mr >= mc + 1 and nr >= nc:
                si = idx_map[(mr - 1 - mc, nr - nc)]
                inv_div = iv.mpf(1) / iv.mpf(mr)
                _encode_j_entry(2 * d_len + row_i, 0 * d_len + col_i, -w_iv_vec[si] * inv_div)
                _encode_j_entry(2 * d_len + row_i, 2 * d_len + col_i, -w_iv_vec[si] * inv_div)
                _encode_j_entry(2 * d_len + row_i, 1 * d_len + col_i, -ev2_iv_vec[si] * inv_div)
                _encode_j_entry(2 * d_len + row_i, 3 * d_len + col_i, -eu2_iv_vec[si] * inv_div)
                _encode_j_entry(2 * d_len + row_i, 4 * d_len + col_i, -u2v2_iv_vec[si] * inv_div)
                _encode_j_entry(3 * d_len + row_i, 1 * d_len + col_i, -w_minus_v1[si] * inv_div)
                _encode_j_entry(3 * d_len + row_i, 3 * d_len + col_i, -w_minus_u1[si] * inv_div)
                _encode_j_entry(3 * d_len + row_i, 0 * d_len + col_i, xbar[3][si] * inv_div)
                _encode_j_entry(3 * d_len + row_i, 2 * d_len + col_i, xbar[1][si] * inv_div)
                _encode_j_entry(4 * d_len + row_i, 0 * d_len + col_i, -two_e_iv[si] * inv_div)
                _encode_j_entry(4 * d_len + row_i, 4 * d_len + col_i, -two_u1_iv[si] * inv_div)

    # Candidate inverse A_f computed in float64, then fixed to EXACT dyadic rational matrix A_N = 2^{-S} A_int!
    j_float = j_int.astype(np.float64) / float(scale_j)
    a_float = np.linalg.inv(j_float)
    a_int = np.round(a_float * float(scale_j)).astype(np.int64)
    abs_a_int = np.abs(a_int)

    # Bit-exact ||A_N||_{B(X_N)} and Z_0 = ||I_N - A_N J_N||_{B(X_N)}!
    a_norm_iv = _weighted_l1_norm_int64_iv(abs_a_int, inv_scale_j, full_w)
    e_int = exact_identity_minus_product_int64(a_int, j_int, shift_bits)
    z0_main = _weighted_l1_norm_int64_iv(np.abs(e_int), iv.mpf(1) / iv.mpf(1 << (2 * shift_bits)), full_w)
    z0_rad = exact_nonneg_product_upper_iv(abs_a_int, r_int, shift_bits, shift_rad, full_w)
    z0_iv = z0_main + z0_rad

    # Step 4: Certified Y_0 = ||A_N F_N||_{X_N} + ||F_tail||_{X_inf}
    f_n_norm = sum((abs(f_n[i]) * full_w[i] for i in range(dim)), iv.mpf(0))
    y0_iv = a_norm_iv * f_n_norm + f_tail_norm

    # Step 5: Certified infinite-dimensional tail bounds Z_{1, inf N} and Z_{1, inf inf} in mpmath.iv!
    dn_w = _deg_norms_iv(w_cache, nu)
    dn_ev2 = _deg_norms_iv(ev2_d, nu)
    dn_eu2 = _deg_norms_iv(eu2_d, nu)
    dn_u2v2 = _deg_norms_iv(u2v2_d, nu)
    dn_x = [_deg_norms_iv(xbar_d[c], nu) for c in range(5)]

    def _tail_op_norm(
        dn_s: dict[int, iv.mpf],
        k_in: int,
        extra_tail: iv.mpf = iv.mpf(0),
        m_cut: int = 0,
    ) -> iv.mpf:
        s = iv.mpf(0)
        for j_deg, norm_j in dn_s.items():
            if k_in + j_deg >= degree:
                s += norm_j * nu / iv.mpf(k_in + j_deg + 1)
        if extra_tail != 0:
            s += extra_tail * nu / iv.mpf(max(degree + 1, k_in + m_cut + 2))
        return s

    z1_inf_n = iv.mpf(0)
    for k_in in range(degree + 1):
        cols = [
            2 * _tail_op_norm(dn_w, k_in, w_tail, m_w)
            + 2 * _tail_op_norm(dn_x[3], k_in)
            + 2 * gamma5 * _tail_op_norm(dn_x[4], k_in),
            2 * _tail_op_norm(dn_ev2, k_in)
            + 2 * _tail_op_norm(dn_w, k_in, w_tail, m_w)
            + 2 * _tail_op_norm(dn_x[2], k_in),
            2 * _tail_op_norm(dn_w, k_in, w_tail, m_w) + 2 * _tail_op_norm(dn_x[1], k_in),
            2 * _tail_op_norm(dn_eu2, k_in)
            + 2 * _tail_op_norm(dn_w, k_in, w_tail, m_w)
            + 2 * _tail_op_norm(dn_x[0], k_in),
            (iv.mpf(2) / gamma5) * _tail_op_norm(dn_u2v2, k_in) + 2 * _tail_op_norm(dn_x[0], k_in),
        ]
        for val in cols:
            if val.b > z1_inf_n.b:
                z1_inf_n = val

    nu1, nu2, nv1, nv2, ne = norms
    nev2 = sum(dn_ev2.values(), iv.mpf(0))
    neu2 = sum(dn_eu2.values(), iv.mpf(0))
    nu2v2 = sum(dn_u2v2.values(), iv.mpf(0))
    inf_cols = [
        2 * w_norm + 2 * nv2 + 2 * gamma5 * ne,
        2 * nev2 + 2 * w_norm + 2 * nv1,
        2 * w_norm + 2 * nu2,
        2 * neu2 + 2 * w_norm + 2 * nu1,
        (iv.mpf(2) / gamma5) * nu2v2 + 2 * nu1,
    ]
    z1_inf_inf = (nu / iv.mpf(degree + 2)) * max(inf_cols, key=lambda val: val.b)
    z1_tot = max(z0_iv + z1_inf_n, z1_inf_inf, key=lambda val: val.b)

    # Step 6: Certified nonlinear Lipschitz bound Z_2(r) and Radii Polynomial p(r) < 0 in mpmath.iv!
    a_full_norm = a_norm_iv if a_norm_iv.b >= 1 else iv.mpf(1)

    def z2_of(r_val: iv.mpf) -> iv.mpf:
        r5 = r_val / gamma5
        k_cols = [
            iv.mpf(4),
            iv.mpf(2) * (ne + nv2 / gamma5 + r5 + iv.mpf(1)),
            iv.mpf(2),
            iv.mpf(2) * (ne + nu2 / gamma5 + r5 + iv.mpf(1)),
            iv.mpf(2) * ((nu2 + nv2 + r_val) / gamma5 + iv.mpf(1)),
        ]
        return a_full_norm * nu * max(k_cols, key=lambda val: val.b)

    gap = iv.mpf(1) - z1_tot
    r_star_iv: iv.mpf | None = None
    p_rstar_iv: iv.mpf | None = None
    z2_rstar_iv = z2_of(iv.mpf(0))
    certified = False

    if z0_iv.b < 1 and gap.a > 0:
        # Candidate radius r_try near the minimum of the quadratic radii polynomial
        r_try_val = (iv.mpf(2) * y0_iv / gap).b
        if r_try_val <= 0:
            r_try_val = iv.mpf("1e-18").b
        r_try = iv.mpf(r_try_val)
        z2_try = z2_of(r_try)
        p_try = y0_iv + (z1_tot - iv.mpf(1)) * r_try + z2_try * (r_try ** 2)
        if p_try.b < 0:
            certified = True
            r_star_iv = r_try
            p_rstar_iv = p_try
            z2_rstar_iv = z2_try

    return {
        "certified": certified,
        "label": axis_data["label"],
        "eps": eps,
        "a": a,
        "delta": delta,
        "nu": nu,
        "gamma5": gamma5,
        "degree": degree,
        "dim": dim,
        "Y0": y0_iv,
        "Z0": z0_iv,
        "Z0_main": z0_main,
        "Z0_rad": z0_rad,
        "Z1_inf_N": z1_inf_n,
        "Z1_inf_inf": z1_inf_inf,
        "Z1_tot": z1_tot,
        "Z2_rstar": z2_rstar_iv,
        "A_norm": a_norm_iv,
        "F_N_norm": f_n_norm,
        "F_tail_norm": f_tail_norm,
        "r_star": r_star_iv,
        "p_rstar": p_rstar_iv,
        "xbar": xbar,
        "idx_list": idx_list,
        "idx_map": idx_map,
        "axis_data": axis_data,
    }


def evaluate_certified_solution_at(
    cert: dict[str, object],
    tr_val: iv.mpf,
    tl_val: iv.mpf,
) -> dict[str, iv.mpf]:
    """Evaluate certified mpmath.iv enclosures of (Z^1, Z^2, u^1, u^2, v^1, v^2, E) at (tr, tl) in T_eps.

    Uses sup_{T_eps} |x_c - xbar_c| <= r_* / comp_w[c] and
      Z^a(tr, tl) = z_R^a(1 - a*tl) + int_0^{tr} u^a(s, tl) ds,
    giving certified interval error <= tr * r_* <= r_* for Z^1, Z^2!
    """
    if not cert["certified"] or cert["r_star"] is None:
        raise ValueError("Cannot enclose solution from an uncertified CAP result.")
    r_star: iv.mpf = cert["r_star"]  # type: ignore[assignment]
    gamma5: iv.mpf = cert["gamma5"]  # type: ignore[assignment]
    xbar: list[list[iv.mpf]] = cert["xbar"]  # type: ignore[assignment]
    idx_list: list[tuple[int, int]] = cert["idx_list"]  # type: ignore[assignment]
    axis_data: dict[str, object] = cert["axis_data"]  # type: ignore[assignment]
    z_r_eval = axis_data["z_r_eval"]

    # Pointwise evaluation of xbar_c(tr, tl) plus exact interval ball [-r_c, +r_c]
    comp_err = [r_star, r_star, r_star, r_star, r_star / gamma5]
    vals = []
    for c in range(5):
        s = iv.mpf(0)
        for i, (m, n) in enumerate(idx_list):
            if xbar[c][i] != 0:
                s += xbar[c][i] * (tr_val ** m) * (tl_val ** n)
        vals.append(s + iv.mpf([-comp_err[c].b, comp_err[c].b]))

    # Reconstruct Z^1, Z^2 via z_R(1 - a*tl) + int_0^{tr} ubar(s, tl) ds +/- tr * r_star
    zr1, zr2 = z_r_eval(tl_val)
    int_u = [iv.mpf(0), iv.mpf(0)]
    for c in (0, 1):
        for i, (m, n) in enumerate(idx_list):
            if xbar[c][i] != 0:
                int_u[c] += xbar[c][i] * (tr_val ** (m + 1)) * (tl_val ** n) / iv.mpf(m + 1)
    z_err = (abs(tr_val) * r_star).b
    z1 = zr1 + int_u[0] + iv.mpf([-z_err, z_err])
    z2 = zr2 + int_u[1] + iv.mpf([-z_err, z_err])

    return {
        "Z1": z1,
        "Z2": z2,
        "u1": vals[0],
        "u2": vals[1],
        "v1": vals[2],
        "v2": vals[3],
        "E": vals[4],
    }


def evaluate_hypotenuse_canonical_pair(
    cert: dict[str, object],
    tr_val: iv.mpf,
    kappa: iv.mpf = iv.mpf(1),
) -> dict[str, iv.mpf]:
    """Certified mpmath.iv enclosure of Eq. (A.45b) canonical pair (Q^a, P_a) on l = a - r (tl = 1 - tr)."""
    tl_val = iv.mpf(1) - tr_val
    eps: iv.mpf = cert["eps"]  # type: ignore[assignment]
    a: iv.mpf = cert["a"]  # type: ignore[assignment]
    sol = evaluate_certified_solution_at(cert, tr_val, tl_val)
    # Physical derivatives d_r Z = u / a, d_l Z = v / a; Eq. (A.45b): P_a = eps^2 * kappa * g_{ab}(Q) (d_r + d_l) Z^b
    dr_z1, dl_z1 = sol["u1"] / a, sol["v1"] / a
    dr_z2, dl_z2 = sol["u2"] / a, sol["v2"] / a
    p1 = (eps ** 2) * kappa * (dr_z1 + dl_z1)
    p2 = (eps ** 2) * kappa * sol["E"] * (dr_z2 + dl_z2)
    # Hyperbolic norm |d_r Z|_g and |d_l Z|_g from Eq. (4.15c)
    norm_dr = iv.sqrt(dr_z1 ** 2 + sol["E"] * (dr_z2 ** 2))
    norm_dl = iv.sqrt(dl_z1 ** 2 + sol["E"] * (dl_z2 ** 2))
    return {
        "Q1": sol["Z1"],
        "Q2": sol["Z2"],
        "P1": p1,
        "P2": p2,
        "norm_dr": norm_dr,
        "norm_dl": norm_dl,
    }


# ---------------------------------------------------------------------- Santos (2612.00157v1) Regularity Hierarchy
def bondi_sachs_angular_radial_coupling() -> dict[str, object]:
    """Symbolic principal-coupling check linking v4 App. A.4 / App. B.1 Eq. (B.1) to Santos arXiv:2612.00157v1.

    In Chandrasekaran App. B.1 Eq. (B.1) (with N = 1),
      ds^2 = -F dt^2 - 2 dt dr + q_AB (dy^A + V^A dt)(dy^B + V^B dt),
    the vacuum Einstein component R_{AB} along the transverse 2-sphere depends on angular derivatives
    of F and V^A AND on second radial derivatives d_r^2 q_AB (via d_t d_r q_AB + (F/2) d_r^2 q_AB + ...).
    We compute the exact covariant Christoffel/Ricci principal-order coefficient of d_r^2 q_11 and of
    the angular-shift transport term in R_{11} for a generic (t, r, x, y)-dependent diagonal transverse
    metric q = diag(q11, q22), contrasting this directly with App. A.4 Eq. (A.44) (which has zero
    angular derivatives d_x, d_y).
    """
    t_s, r_s, x_s, y_s = sp.symbols("t r x y", real=True)
    coords = (t_s, r_s, x_s, y_s)
    f_fn = sp.Function("F", real=True)(*coords)
    v1_fn = sp.Function("V1", real=True)(*coords)
    q11 = sp.Function("q11", positive=True)(*coords)
    q22 = sp.Function("q22", positive=True)(*coords)

    # Metric (B.1) with N = 1, V^2 = 0, q = diag(q11, q22)
    g = sp.Matrix(
        [
            [-f_fn + q11 * v1_fn**2, -1, q11 * v1_fn, 0],
            [-1, 0, 0, 0],
            [q11 * v1_fn, 0, q11, 0],
            [0, 0, 0, q22],
        ]
    )
    gi = sp.Matrix(
        [
            [0, -1, 0, 0],
            [-1, f_fn, v1_fn, 0],
            [0, v1_fn, 1 / q11, 0],
            [0, 0, 0, 1 / q22],
        ]
    )
    # Verify exact inverse
    assert (g * gi).applyfunc(sp.simplify) == sp.eye(4)

    # Compute exact Gamma^a_{bc} and R_{22} (i.e. R_{xx}, index 2) principal second-derivative part!
    gam = {}
    for a in range(4):
        for b in range(4):
            for c in range(b, 4):
                val = (
                    sum(
                        gi[a, d]
                        * (sp.diff(g[d, c], coords[b]) + sp.diff(g[d, b], coords[c]) - sp.diff(g[b, c], coords[d]))
                        for d in range(4)
                    )
                    / 2
                )
                gam[a, b, c] = gam[a, c, b] = sp.expand(val)

    # Exact R_{xx} = R_{22} = d_a Gamma^a_{22} - d_2 Gamma^a_{a2} + Gamma^a_{ab} Gamma^b_{22} - Gamma^a_{2b} Gamma^b_{a2}
    # Extract the exact principal second-derivative symbol of R_{xx} (coefficients of d^2 q11, d^2 q22, d^2 F, d^2 V1):
    r22_principal = sp.expand(
        sum(sp.diff(gam[a, 2, 2], coords[a]) - sp.diff(gam[a, a, 2], coords[2]) for a in range(4))
    )

    coeff_dt_dr_q11 = sp.simplify(r22_principal.coeff(sp.diff(q11, t_s, r_s)))
    coeff_dr2_q11 = sp.simplify(r22_principal.coeff(sp.diff(q11, r_s, 2)))
    coeff_dr_dx_q11 = sp.simplify(r22_principal.coeff(sp.diff(q11, r_s, x_s)))
    coeff_dx2_q22 = sp.simplify(r22_principal.coeff(sp.diff(q22, x_s, 2)))
    coeff_dy2_q11 = sp.simplify(r22_principal.coeff(sp.diff(q11, y_s, 2)))
    coeff_dr_dx_v1 = sp.simplify(r22_principal.coeff(sp.diff(v1_fn, r_s, x_s)))

    # Commutator of d_x with the radial characteristic operator L = d_t - (F/2) d_r - V^1 d_x:
    # [d_x, L] q11 = -(1/2)(d_x F) d_r q11 - (d_x V^1) d_x q11.
    # Applying d_x to the evolution equation for d_r q11 therefore sources (d_x F) * d_r^2 q11 and (d_x V^1) * d_r d_x q11,
    # precisely the obstruction resolved in Santos arXiv:2612.00157v1 by promoting d_r^2 q_AB and full angular gradients!
    d_op_r_q11 = (
        sp.diff(q11, t_s, r_s)
        - (f_fn / 2) * sp.diff(q11, r_s, 2)
        - v1_fn * sp.diff(q11, r_s, x_s)
    )
    dx_comm_coeff_dr2 = sp.simplify(sp.expand(sp.diff(d_op_r_q11, x_s)).coeff(sp.diff(q11, r_s, 2)))
    dx_comm_coeff_drdx = sp.simplify(sp.expand(sp.diff(d_op_r_q11, x_s)).coeff(sp.diff(q11, r_s, x_s)))

    return {
        "coeff_dt_dr_q11": coeff_dt_dr_q11,
        "coeff_dr2_q11": coeff_dr2_q11,
        "coeff_dr_dx_q11": coeff_dr_dx_q11,
        "coeff_dx2_q22": coeff_dx2_q22,
        "coeff_dy2_q11": coeff_dy2_q11,
        "coeff_dr_dx_v1": coeff_dr_dx_v1,
        "dx_comm_coeff_dr2": dx_comm_coeff_dr2,
        "dx_comm_coeff_drdx": dx_comm_coeff_drdx,
    }
