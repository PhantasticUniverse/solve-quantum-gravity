"""Certified linear algebra, outward-rounded interval quadrature, and Ozaki-split Gram engine.

Provides zero-scipy certified verification primitives used across Audit 31:
  1. Exact rational (`fractions.Fraction`) LDL^T factorization with exact reconstruction
     and fraction-free Bareiss leading-principal-minor positivity checks.
  2. Outward-rounded `mpmath.iv` interval Cholesky certification (Alefeld-Mayer / Rump)
     plus certified rational-ball extraction S_Q = S_mid - delta_rad * I <= [S].
  3. Abstract infinite-dimensional (N = infinity) Resolved-Tail Schur-Complement
     coercivity certifier combining analytic tail floors and cross-coupling bounds with
     both exact-rational and interval-Cholesky finite-block certificates.
  4. Order-4 Taylor-jet interval automatic differentiation and certified 5th-order
     midpoint-plus-Lagrange-remainder quadrature over `mpmath.iv`.
  5. Exact `int64` Ozaki-split Gram matrix certification with explicit overflow guards.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
import math
from typing import Callable, Sequence

import mpmath as mp
import numpy as np


# ---------------------------------------------------------------------------
# Exact rational LDL^T and Bareiss leading principal minor certification
# ---------------------------------------------------------------------------

def _to_fraction_matrix(matrix: Sequence[Sequence[object]]) -> list[list[Fraction]]:
    n = len(matrix)
    if n == 0:
        raise ValueError("Matrix must be non-empty")
    out: list[list[Fraction]] = []
    for row in matrix:
        if len(row) != n:
            raise ValueError("Matrix must be square")
        out.append([v if isinstance(v, Fraction) else Fraction(v) for v in row])
    for i in range(n):
        for j in range(i + 1, n):
            if out[i][j] != out[j][i]:
                raise ValueError(f"Matrix is not symmetric at ({i}, {j})")
    return out


def exact_rational_ldlt(
    matrix: Sequence[Sequence[object]],
) -> tuple[list[list[Fraction]], list[Fraction]]:
    """Compute exact unit-lower-triangular L and diagonal D with A = L D L^T.

    Raises ValueError if a zero pivot is encountered (so A has a singular leading
    principal minor). Does NOT require A to be positive definite, allowing exact
    Sylvester inertia certification (positive, negative, or mixed pivots).
    """
    A = _to_fraction_matrix(matrix)
    n = len(A)
    L = [[Fraction(1 if i == j else 0) for j in range(n)] for i in range(n)]
    D = [Fraction(0) for _ in range(n)]
    for j in range(n):
        pivot = A[j][j] - sum(L[j][k] * L[j][k] * D[k] for k in range(j))
        if pivot == 0:
            raise ValueError(f"Zero pivot encountered at index {j}")
        D[j] = pivot
        for i in range(j + 1, n):
            numer = A[i][j] - sum(L[i][k] * L[j][k] * D[k] for k in range(j))
            L[i][j] = numer / pivot
    return L, D


def verify_exact_ldlt_reconstruction(
    matrix: Sequence[Sequence[object]],
    L: Sequence[Sequence[Fraction]],
    D: Sequence[Fraction],
) -> bool:
    """Verify A == L D L^T identically in exact rational arithmetic."""
    A = _to_fraction_matrix(matrix)
    n = len(A)
    for i in range(n):
        for j in range(n):
            val = sum(L[i][k] * D[k] * L[j][k] for k in range(min(i, j) + 1))
            if val != A[i][j]:
                return False
    return True


def exact_bareiss_leading_minors(matrix: Sequence[Sequence[object]]) -> list[Fraction]:
    """Return exact leading principal minors [det(A[:k, :k]) for k=1..n] via Bareiss.

    Clears denominators to a common integer LCM first so elimination is strictly
    integer fraction-free (exact divisibility verified at every step), then rescales
    each k-th minor by 1 / denom^k.
    """
    A = _to_fraction_matrix(matrix)
    n = len(A)
    denom = 1
    for row in A:
        for val in row:
            denom = math.lcm(denom, val.denominator)
    M = [[int(A[i][j] * denom) for j in range(n)] for i in range(n)]
    minors: list[Fraction] = []
    prev_pivot = 1
    for k in range(n):
        pivot = M[k][k]
        minors.append(Fraction(pivot, denom ** (k + 1)))
        if pivot == 0:
            # Remaining leading minors might still be defined; stop Bareiss division safely.
            for _ in range(k + 1, n):
                minors.append(Fraction(0))
            break
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                num = pivot * M[i][j] - M[i][k] * M[k][j]
                if num % prev_pivot != 0:
                    raise RuntimeError("Bareiss exact divisibility violated")
                M[i][j] = num // prev_pivot
        prev_pivot = pivot
    return minors


def certify_rational_spd(matrix: Sequence[Sequence[object]]) -> dict[str, object]:
    """Certify strict positive definiteness via both exact LDL^T and Bareiss minors."""
    L, D = exact_rational_ldlt(matrix)
    reconstructed = verify_exact_ldlt_reconstruction(matrix, L, D)
    minors = exact_bareiss_leading_minors(matrix)
    all_pivots_pos = all(d > 0 for d in D)
    all_minors_pos = all(m > 0 for m in minors)
    # Cross-check: product of LDL^T pivots must equal the top determinant exactly.
    det_from_pivots = Fraction(1)
    for d in D:
        det_from_pivots *= d
    det_matches = det_from_pivots == minors[-1]
    certified = bool(reconstructed and all_pivots_pos and all_minors_pos and det_matches)
    return {
        "certified": certified,
        "pivots": D,
        "min_pivot": min(D),
        "leading_minors": minors,
        "reconstructed": reconstructed,
        "det_matches": det_matches,
    }


def certify_rational_negative_index(matrix: Sequence[Sequence[object]]) -> dict[str, object]:
    """Certify exact Sylvester inertia (n_neg, n_pos) via exact rational LDL^T."""
    L, D = exact_rational_ldlt(matrix)
    reconstructed = verify_exact_ldlt_reconstruction(matrix, L, D)
    n_neg = sum(1 for d in D if d < 0)
    n_pos = sum(1 for d in D if d > 0)
    return {
        "certified": bool(reconstructed and (n_neg + n_pos == len(D))),
        "n_neg": n_neg,
        "n_pos": n_pos,
        "pivots": D,
        "reconstructed": reconstructed,
    }


# ---------------------------------------------------------------------------
# Outward-rounded mpmath.iv interval Cholesky and rational-ball extraction
# ---------------------------------------------------------------------------

def iv_cholesky_certify(iv_matrix: Sequence[Sequence[mp.iv.mpf]]) -> dict[str, object]:
    """Certify strict positive definiteness of every symmetric M in [A] via interval Cholesky.

    Uses outward-rounded `mpmath.iv` arithmetic throughout. If every diagonal radicand
    [r_i] = [A_{ii}] - sum_{k < i} [L_{ik}]^2 has strictly positive lower endpoint
    r_i.a > 0, then by the Alefeld-Mayer / Rump interval Cholesky theorem every real
    symmetric matrix M in [A] is strictly positive definite.
    """
    n = len(iv_matrix)
    if n == 0:
        raise ValueError("Interval matrix must be non-empty")
    A = [[mp.iv.mpf(iv_matrix[i][j]) for j in range(n)] for i in range(n)]
    L = [[mp.iv.mpf(0) for _ in range(n)] for _ in range(n)]
    radicands: list[mp.iv.mpf] = []
    for i in range(n):
        s = A[i][i]
        for k in range(i):
            s = s - L[i][k] * L[i][k]
        radicands.append(s)
        if not (s.a > 0):
            return {
                "certified": False,
                "failed_index": i,
                "radicand_lower": s.a,
                "radicands": radicands,
            }
        L[i][i] = mp.iv.sqrt(s)
        for j in range(i + 1, n):
            # Symmetrize off-diagonal interval enclosure by intersection/hull-safe average.
            off = (A[j][i] + A[i][j]) / 2
            for k in range(i):
                off = off - L[j][k] * L[i][k]
            L[j][i] = off / L[i][i]
    min_diag_sq_lower = min(r.a for r in radicands)
    return {
        "certified": True,
        "L": L,
        "radicands": radicands,
        "min_diag_sq_lower": min_diag_sq_lower,
    }


def _mpf_to_exact_fraction(x: object) -> Fraction:
    """Convert a finite mpmath mpf or point ivmpf endpoint to its exact binary rational."""
    if hasattr(x, "_mpi_"):
        sign, man, exp, _ = x._mpi_[0]
    elif hasattr(x, "_mpf_"):
        sign, man, exp, _ = x._mpf_
    else:
        raise TypeError(f"Unsupported mpmath scalar type: {type(x)!r}")
    val = -man if sign else man
    if exp >= 0:
        return Fraction(val << exp, 1)
    return Fraction(val, 1 << (-exp))


def interval_matrix_to_rational_lower_bound(
    iv_matrix: Sequence[Sequence[mp.iv.mpf]],
    denom_bits: int = 40,
) -> tuple[list[list[Fraction]], Fraction]:
    """Extract an exact rational matrix S_Q <= M for every symmetric M in [A].

    Rounds each symmetric midpoint entry (A_ij + A_ji)/2 to a dyadic rational with
    denominator 2^denom_bits, computes an exact rational upper bound on the Frobenius
    norm ||M - S_mid||_F for all M in [A], and subtracts that scalar times I so that
    S_Q = S_mid - delta * I <= M holds rigorously in operator order.
    """
    n = len(iv_matrix)
    scale = 1 << denom_bits
    S_mid = [[Fraction(0) for _ in range(n)] for _ in range(n)]
    frob_sq_upper = Fraction(0)
    for i in range(n):
        for j in range(i, n):
            # Intersect (i,j) and (j,i) when symmetric; take midpoint of symmetric average.
            entry = (mp.iv.mpf(iv_matrix[i][j]) + mp.iv.mpf(iv_matrix[j][i])) / 2
            lo_q = _mpf_to_exact_fraction(entry.a)
            hi_q = _mpf_to_exact_fraction(entry.b)
            mid_exact = (lo_q + hi_q) / 2
            rounded_num = round(mid_exact * scale)
            mid_q = Fraction(rounded_num, scale)
            S_mid[i][j] = mid_q
            S_mid[j][i] = mid_q
            err = max(abs(lo_q - mid_q), abs(hi_q - mid_q))
            mult = 1 if i == j else 2
            frob_sq_upper += mult * err * err
    # Upper-bound sqrt(frob_sq_upper) by a clean rational ceiling delta.
    if frob_sq_upper == 0:
        delta = Fraction(0)
    else:
        # Compute integer square-root ceiling at precision 2^denom_bits.
        scaled_sq = frob_sq_upper * (scale * scale)
        ceil_sq = int(scaled_sq.numerator + scaled_sq.denominator - 1) // int(scaled_sq.denominator)
        root_ceil = math.isqrt(ceil_sq)
        if root_ceil * root_ceil < ceil_sq:
            root_ceil += 1
        delta = Fraction(root_ceil, scale)
        assert delta * delta >= frob_sq_upper
    S_lower = [
        [S_mid[i][j] - (delta if i == j else Fraction(0)) for j in range(n)]
        for i in range(n)
    ]
    return S_lower, delta


# ---------------------------------------------------------------------------
# Theorem I.1: True N = infinity Resolved-Tail Schur-Complement Certifier
# ---------------------------------------------------------------------------

def certify_schur_continuum_coercivity(
    A_RR_iv: Sequence[Sequence[mp.iv.mpf]],
    beta_upper_iv: mp.iv.mpf,
    tau_tail_lower_iv: mp.iv.mpf,
    target_lambda: mp.iv.mpf = mp.iv.mpf(0),
    rational_bits: int = 44,
) -> dict[str, object]:
    """Certify A >= target_lambda * I on ALL of l^2(N) via Resolved-Tail Schur complement.

    Theorem I.1: For symmetric A = [[A_RR, B_RT], [B_RT^*, A_TT]] with
      ||B_RT||_op <= beta_upper  and  A_TT >= tau_tail_lower * I_T,
    if target_lambda < tau_tail_lower and the finite N_0 x N_0 reduced Schur complement
      S = A_RR - (target_lambda + beta_upper^2 / (tau_tail_lower - target_lambda)) * I_R
    is strictly positive definite, then <x, A x> >= target_lambda ||x||^2 for EVERY
    x in H_R (+) Dom(A_TT) (true N = infinity continuum coercivity).

    Certifies S > 0 via BOTH:
      (1) Outward-rounded `mpmath.iv` interval Cholesky, AND
      (2) Exact rational (`fractions.Fraction`) LDL^T + Bareiss leading principal minors
          on the certified rational lower-bound matrix S_Q <= S.
    """
    beta = mp.iv.mpf(beta_upper_iv)
    tau = mp.iv.mpf(tau_tail_lower_iv)
    lam = mp.iv.mpf(target_lambda)
    if not (beta.a >= 0):
        raise ValueError("Cross-coupling upper bound beta must be nonnegative")
    margin = tau - lam
    if not (margin.a > 0):
        return {
            "certified": False,
            "reason": "tail_margin_nonpositive",
            "tail_margin_lower": margin.a,
        }
    # Use rigorous upper bound for beta^2 / (tau - lam) so subtracting it lowers S.
    beta_hi = mp.iv.mpf(beta.b)
    margin_lo = mp.iv.mpf(margin.a)
    schur_penalty_iv = (beta_hi * beta_hi) / margin_lo
    total_shift_iv = lam + mp.iv.mpf([schur_penalty_iv.b, schur_penalty_iv.b])
    n = len(A_RR_iv)
    S_iv = [
        [
            mp.iv.mpf(A_RR_iv[i][j]) - (total_shift_iv if i == j else mp.iv.mpf(0))
            for j in range(n)
        ]
        for i in range(n)
    ]
    iv_res = iv_cholesky_certify(S_iv)
    S_Q, frob_delta = interval_matrix_to_rational_lower_bound(S_iv, denom_bits=rational_bits)
    try:
        rat_res = certify_rational_spd(S_Q)
    except ValueError:
        rat_res = {"certified": False, "pivots": [], "min_pivot": Fraction(0)}
    certified = bool(iv_res["certified"] and rat_res["certified"])
    return {
        "certified": certified,
        "iv_cholesky": iv_res,
        "rational_ldlt": rat_res,
        "schur_penalty_upper": schur_penalty_iv.b,
        "tail_margin_lower": margin.a,
        "rational_frob_delta": frob_delta,
        "dim_resolved": n,
    }


# ---------------------------------------------------------------------------
# Order-4 Taylor-Jet Interval Automatic Differentiation & Certified Quadrature
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class TaylorIV:
    """Order-4 Taylor jet (c0, c1, c2, c3, c4) over `mpmath.iv` intervals.

    Represents f(y0 + t) = c0 + c1*t + c2*t^2 + c3*t^3 + c4*t^4 + O(t^5)
    where c_k = f^(k)(y0) / k!. Evaluating at an interval y0 = [a, b] yields
    guaranteed enclosures of f^(k)([a, b]) / k! for k = 0..4.
    """

    c0: mp.iv.mpf
    c1: mp.iv.mpf
    c2: mp.iv.mpf
    c3: mp.iv.mpf
    c4: mp.iv.mpf

    @staticmethod
    def const(val: object) -> "TaylorIV":
        z = mp.iv.mpf(0)
        return TaylorIV(mp.iv.mpf(val), z, z, z, z)

    @staticmethod
    def var(val: object) -> "TaylorIV":
        z = mp.iv.mpf(0)
        return TaylorIV(mp.iv.mpf(val), mp.iv.mpf(1), z, z, z)

    def __neg__(self) -> "TaylorIV":
        return TaylorIV(-self.c0, -self.c1, -self.c2, -self.c3, -self.c4)

    def __add__(self, other: object) -> "TaylorIV":
        o = other if isinstance(other, TaylorIV) else TaylorIV.const(other)
        return TaylorIV(
            self.c0 + o.c0,
            self.c1 + o.c1,
            self.c2 + o.c2,
            self.c3 + o.c3,
            self.c4 + o.c4,
        )

    def __radd__(self, other: object) -> "TaylorIV":
        return self.__add__(other)

    def __sub__(self, other: object) -> "TaylorIV":
        o = other if isinstance(other, TaylorIV) else TaylorIV.const(other)
        return TaylorIV(
            self.c0 - o.c0,
            self.c1 - o.c1,
            self.c2 - o.c2,
            self.c3 - o.c3,
            self.c4 - o.c4,
        )

    def __rsub__(self, other: object) -> "TaylorIV":
        return TaylorIV.const(other).__sub__(self)

    def __mul__(self, other: object) -> "TaylorIV":
        o = other if isinstance(other, TaylorIV) else TaylorIV.const(other)
        a0, a1, a2, a3, a4 = self.c0, self.c1, self.c2, self.c3, self.c4
        b0, b1, b2, b3, b4 = o.c0, o.c1, o.c2, o.c3, o.c4
        return TaylorIV(
            a0 * b0,
            a0 * b1 + a1 * b0,
            a0 * b2 + a1 * b1 + a2 * b0,
            a0 * b3 + a1 * b2 + a2 * b1 + a3 * b0,
            a0 * b4 + a1 * b3 + a2 * b2 + a3 * b1 + a4 * b0,
        )

    def __rmul__(self, other: object) -> "TaylorIV":
        return self.__mul__(other)

    def __truediv__(self, other: object) -> "TaylorIV":
        o = other if isinstance(other, TaylorIV) else TaylorIV.const(other)
        b0, b1, b2, b3, b4 = o.c0, o.c1, o.c2, o.c3, o.c4
        q0 = self.c0 / b0
        q1 = (self.c1 - q0 * b1) / b0
        q2 = (self.c2 - q0 * b2 - q1 * b1) / b0
        q3 = (self.c3 - q0 * b3 - q1 * b2 - q2 * b1) / b0
        q4 = (self.c4 - q0 * b4 - q1 * b3 - q2 * b2 - q3 * b1) / b0
        return TaylorIV(q0, q1, q2, q3, q4)

    def __rtruediv__(self, other: object) -> "TaylorIV":
        return TaylorIV.const(other).__truediv__(self)

    def sq(self) -> "TaylorIV":
        return self * self


def taylor_sin_cos(u: TaylorIV) -> tuple[TaylorIV, TaylorIV]:
    """Compute (sin(u), cos(u)) as order-4 TaylorIV jets via ODE recurrence."""
    u0, u1, u2, u3, u4 = u.c0, u.c1, u.c2, u.c3, u.c4
    s0 = mp.iv.sin(u0)
    c0 = mp.iv.cos(u0)
    # s' = c * u', c' = -s * u' => k*s_k = sum_{j=1}^k j*u_j*c_{k-j}
    s1 = u1 * c0
    c1 = -u1 * s0
    s2 = (u1 * c1 + 2 * u2 * c0) / 2
    c2 = -(u1 * s1 + 2 * u2 * s0) / 2
    s3 = (u1 * c2 + 2 * u2 * c1 + 3 * u3 * c0) / 3
    c3 = -(u1 * s2 + 2 * u2 * s1 + 3 * u3 * s0) / 3
    s4 = (u1 * c3 + 2 * u2 * c2 + 3 * u3 * c1 + 4 * u4 * c0) / 4
    c4 = -(u1 * s3 + 2 * u2 * s2 + 3 * u3 * s1 + 4 * u4 * s0) / 4
    return TaylorIV(s0, s1, s2, s3, s4), TaylorIV(c0, c1, c2, c3, c4)


def taylor_atanh(u: TaylorIV) -> TaylorIV:
    """Compute artanh(u) = (1/2) log((1+u)/(1-u)) as an order-4 TaylorIV jet."""
    # d/dt artanh(u) = u' / (1 - u^2)
    u0 = u.c0
    val0 = mp.iv.log((1 + u0) / (1 - u0)) / 2
    one_minus_u2 = TaylorIV.const(1) - u * u
    # u'(t) = u1 + 2 u2 t + 3 u3 t^2 + 4 u4 t^3
    du = TaylorIV(u.c1, 2 * u.c2, 3 * u.c3, 4 * u.c4, mp.iv.mpf(0))
    deriv = du / one_minus_u2
    return TaylorIV(val0, deriv.c0, deriv.c1 / 2, deriv.c2 / 3, deriv.c3 / 4)


def taylor_exp(u: TaylorIV) -> TaylorIV:
    """Compute exp(u) as an order-4 TaylorIV jet via e' = e * u'."""
    u0, u1, u2, u3, u4 = u.c0, u.c1, u.c2, u.c3, u.c4
    e0 = mp.iv.exp(u0)
    e1 = u1 * e0
    e2 = (u1 * e1 + 2 * u2 * e0) / 2
    e3 = (u1 * e2 + 2 * u2 * e1 + 3 * u3 * e0) / 3
    e4 = (u1 * e3 + 2 * u2 * e2 + 3 * u3 * e1 + 4 * u4 * e0) / 4
    return TaylorIV(e0, e1, e2, e3, e4)


def taylor_sqrt(u: TaylorIV) -> TaylorIV:
    """Compute sqrt(u) for strictly positive u as an order-4 TaylorIV jet."""
    s0 = mp.iv.sqrt(u.c0)
    two_s0 = 2 * s0
    s1 = u.c1 / two_s0
    s2 = (u.c2 - s1 * s1) / two_s0
    s3 = (u.c3 - 2 * s1 * s2) / two_s0
    s4 = (u.c4 - 2 * s1 * s3 - s2 * s2) / two_s0
    return TaylorIV(s0, s1, s2, s3, s4)


def certified_integrate_iv(
    func_jet: Callable[[TaylorIV], list[TaylorIV]],
    a: mp.iv.mpf,
    b: mp.iv.mpf,
    panels: int,
) -> list[mp.iv.mpf]:
    """Rigorous 5th-order interval quadrature of a vector of smooth functions on [a, b].

    On each subinterval [x_j - h/2, x_j + h/2], Taylor's theorem with Lagrange remainder
    at midpoint x_j gives the exact enclosure:
      int_{x_j - h/2}^{x_j + h/2} f(t) dt in h * c0(x_j) + (h^3 / 12) * c2(x_j)
                                            + (h^5 / 80) * c4([x_j - h/2, x_j + h/2]).
    """
    if panels < 1:
        raise ValueError("panels must be >= 1")
    a_iv = mp.iv.mpf(a)
    b_iv = mp.iv.mpf(b)
    h = (b_iv - a_iv) / panels
    h3_12 = (h ** 3) / 12
    h5_80 = (h ** 5) / 80
    totals: list[mp.iv.mpf] | None = None
    for j in range(panels):
        left = a_iv + j * h
        right = a_iv + (j + 1) * h
        mid = (left + right) / 2
        box = mp.iv.mpf([left.a, right.b])
        jets_mid = func_jet(TaylorIV.var(mid))
        jets_box = func_jet(TaylorIV.var(box))
        if totals is None:
            totals = [mp.iv.mpf(0) for _ in range(len(jets_mid))]
        for k, (jm, jb) in enumerate(zip(jets_mid, jets_box)):
            totals[k] = totals[k] + h * jm.c0 + h3_12 * jm.c2 + h5_80 * jb.c4
    assert totals is not None
    return totals


# ---------------------------------------------------------------------------
# Exact int64 Ozaki-Split Gram Certificate Engine (for finite-block J05 pincer)
# ---------------------------------------------------------------------------

def ozaki_split_int64(
    int_matrix: Sequence[Sequence[int]],
    slice_bits: int = 20,
) -> tuple[list[np.ndarray], int]:
    """Split an arbitrary-precision integer matrix X into bounded int64 base-B slices.

    Returns (slices, base) where X = sum_{p=0}^{K-1} base^p * slices[p], each entry of
    every slice lies in [-(base - 1), +(base - 1)], and the strict int64 Gram overflow
    invariant `rows * (base - 1)^2 < 2^63 - 1` is enforced before returning.
    """
    rows = len(int_matrix)
    if rows == 0:
        raise ValueError("Matrix must be non-empty")
    cols = len(int_matrix[0])
    if any(len(r) != cols for r in int_matrix):
        raise ValueError("Matrix must be rectangular")
    base = 1 << slice_bits
    max_abs = base - 1
    int64_max = (1 << 63) - 1
    if rows * max_abs * max_abs >= int64_max:
        raise ValueError(
            f"Slice width 2^{slice_bits} violates int64 overflow guard for rows={rows}"
        )
    # Balanced signed base-B decomposition (exact for arbitrary Python ints).
    rem = [[int(v) for v in row] for row in int_matrix]
    slices: list[np.ndarray] = []
    while any(any(v != 0 for v in row) for row in rem):
        sl = np.zeros((rows, cols), dtype=np.int64)
        for i in range(rows):
            for j in range(cols):
                v = rem[i][j]
                if v >= 0:
                    digit = v % base
                    rem[i][j] = v // base
                else:
                    digit = -((-v) % base)
                    rem[i][j] = -((-v) // base)
                sl[i, j] = digit
        slices.append(sl)
    if not slices:
        slices.append(np.zeros((rows, cols), dtype=np.int64))
    return slices, base


def ozaki_gram_exact(
    int_matrix: Sequence[Sequence[int]],
    slice_bits: int = 20,
) -> dict[str, object]:
    """Compute exact bit-for-bit Gram matrix G = X^T X via overflow-safe int64 Ozaki slices.

    Every slice product S_{pq} = X^(p)^T @ X^(q) is computed in native `np.int64` under
    the certified non-overflow bound `rows * (base - 1)^2 < 2^63 - 1`, then accumulated
    into exact Python arbitrary-precision integers with exact powers `base^(p + q)`.
    """
    slices, base = ozaki_split_int64(int_matrix, slice_bits=slice_bits)
    cols = slices[0].shape[1]
    rows = slices[0].shape[0]
    gram = [[0 for _ in range(cols)] for _ in range(cols)]
    max_slice_prod_abs = 0
    for p, sp_mat in enumerate(slices):
        for q, sq_mat in enumerate(slices):
            prod = sp_mat.T @ sq_mat  # exact int64, guaranteed overflow-free
            assert prod.dtype == np.int64
            peak = int(np.max(np.abs(prod)))
            if peak > max_slice_prod_abs:
                max_slice_prod_abs = peak
            weight = base ** (p + q)
            for i in range(cols):
                for j in range(cols):
                    gram[i][j] += int(prod[i, j]) * weight
    return {
        "gram": gram,
        "num_slices": len(slices),
        "base": base,
        "overflow_bound": rows * ((base - 1) ** 2),
        "int64_max": (1 << 63) - 1,
        "max_slice_prod_abs": max_slice_prod_abs,
    }


def certify_j05_pincer_gram_ozaki(
    x_vec: Sequence[Fraction],
    head_rank: int,
    alpha: Fraction,
    multiplier: Fraction,
    gram_factor_rows: Sequence[Sequence[Fraction]],
    slice_bits: int = 20,
) -> dict[str, object]:
    """Certify a finite-block J05 pincer dual identity via exact int64 Ozaki-split Gram.

    For head projector Q = diag(1, ..., 1, 0, ..., 0) of rank `head_rank` on R^d and
    normalized state x in R^d with nonzero head projection Q x, let P_h = (Q x)(Q x)^T / ||Q x||^2
    be the rank-1 sub-projector inside Q. Since Q A Q >= alpha Q implies Tr(A P_h) >= alpha
    for every contraction 0 <= A <= I, splitting D = x x^T - multiplier * P_h = M_plus - M_minus
    with M_minus = U^T U (certified bit-for-bit via Ozaki-split int64 Gram) and M_plus >= 0
    (certified via exact pivoted rational congruence) rigorously proves
      <x, A x> = multiplier * Tr(A P_h) + Tr(A M_plus) - Tr(A M_minus)
              >= multiplier * alpha - Tr(M_minus)
    for EVERY contraction 0 <= A <= I with Q A Q >= alpha Q.
    """
    d = len(x_vec)
    xv = [v if isinstance(v, Fraction) else Fraction(v) for v in x_vec]
    norm_sq = sum(v * v for v in xv)
    if norm_sq != 1:
        raise ValueError(f"State x must be unit-normalized (||x||^2 = {norm_sq})")
    if not (1 <= head_rank < d):
        raise ValueError(f"head_rank must satisfy 1 <= head_rank < d (got {head_rank}, d={d})")
    head_weight = sum(xv[i] * xv[i] for i in range(head_rank))
    if head_weight <= 0:
        raise ValueError("State x must have positive head weight ||Q x||^2 > 0")
    U_frac = [[v if isinstance(v, Fraction) else Fraction(v) for v in row] for row in gram_factor_rows]
    # Clear common denominator of U_frac to run Ozaki-split int64 Gram.
    denom = 1
    for row in U_frac:
        for val in row:
            denom = math.lcm(denom, val.denominator)
    U_int = [[int(val * denom) for val in row] for row in U_frac]
    oz = ozaki_gram_exact(U_int, slice_bits=slice_bits)
    G_int = oz["gram"]
    denom_sq = denom * denom
    M_minus = [[Fraction(G_int[i][j], denom_sq) for j in range(d)] for i in range(d)]
    # Form P_h = (Q x)(Q x)^T / ||Q x||^2, D = x x^T - multiplier * P_h, M_plus = D + M_minus.
    qx = [xv[i] if i < head_rank else Fraction(0) for i in range(d)]
    D_mat = [
        [xv[i] * xv[j] - multiplier * qx[i] * qx[j] / head_weight for j in range(d)]
        for i in range(d)
    ]
    M_plus = [[D_mat[i][j] + M_minus[i][j] for j in range(d)] for i in range(d)]
    m_plus_psd, m_plus_rank = _verify_rational_psd_pivoted(M_plus)
    tr_minus = sum(M_minus[i][i] for i in range(d))
    pincer_bound = multiplier * alpha - tr_minus
    leakage = Fraction(1) - head_weight
    return {
        "certified": bool(m_plus_psd and oz["overflow_bound"] < oz["int64_max"]),
        "M_minus": M_minus,
        "M_plus": M_plus,
        "M_plus_psd": m_plus_psd,
        "M_plus_rank": m_plus_rank,
        "trace_M_minus": tr_minus,
        "pincer_bound": pincer_bound,
        "head_weight": head_weight,
        "leakage": leakage,
        "ozaki": oz,
    }


def _verify_rational_psd_pivoted(matrix: Sequence[Sequence[Fraction]]) -> tuple[bool, int]:
    """Exact diagonal-pivoted rational congruence check for symmetric PSD (rank-deficient ok)."""
    A = _to_fraction_matrix(matrix)
    n = len(A)
    W = [row[:] for row in A]
    rank = 0
    for k in range(n):
        # Find largest diagonal entry among k..n-1.
        piv_idx = max(range(k, n), key=lambda idx: W[idx][idx])
        piv = W[piv_idx][piv_idx]
        if piv < 0:
            return False, rank
        if piv == 0:
            # For a PSD matrix, zero remaining diagonal forces entire remaining submatrix = 0.
            for i in range(k, n):
                for j in range(k, n):
                    if W[i][j] != 0:
                        return False, rank
            return True, rank
        if piv_idx != k:
            W[k], W[piv_idx] = W[piv_idx], W[k]
            for row in W:
                row[k], row[piv_idx] = row[piv_idx], row[k]
        rank += 1
        for i in range(k + 1, n):
            factor = W[i][k] / piv
            for j in range(k, n):
                W[i][j] -= factor * W[k][j]
    return True, rank
