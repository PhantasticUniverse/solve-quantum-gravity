"""Audit 24 (J02), Part II: the implication lattice of {A01(i), A01(ii), A02, A03, F} under the floor (5.35c).

Standing hypothesis (SH): H_D = ran 1_(-inf, l](T) inside the gauge-reduced H_omega, and W = C_b^dag C_b satisfies
c I <= W <= I on H_D with c > 0 (v2 (5.35c)).  Nodes, as in PROOF.md Part II:

  F        dim H_D < infinity.
  A01(i)   Tr_{H_D} W < infinity (ordinary trace).
  A01(ii)  for the fixed insertion X and cycle permutation V of (D.24)-(D.25): the net P -> Z_P[X] over finite unions
           of complete V-cycles, directed by inclusion, converges (ii-conv) to the uncut amplitude (ii-id).  When C_b
           is Hilbert-Schmidt the uncut amplitude is <Phi, X Phi>, Phi = vec(C_b).  The uniform negative margin
           M_gamma (Z_P[X] <= -gamma Z_P on a cofinal family of cuts) is a modifier, not a node.
  A02      for a fixed NONZERO regular projection S <= H_D, an order n > 1 and a strongly exhaustive net (P_V):
           f_V = Tr(S W_V S)/Tr W_V >= f0 > 0 and h_V = Tr((S W_V S)^n)/(Tr S W_V S)^n >= h0 > 0 on a cofinal
           subfamily, W_V = P_V W P_V.
  A03      there are a > 0, b and a self-adjoint H_conf with compact resolvent on H_omega with T >= a H_conf - b.

All models are diagonal or finite, so every quantity is an exact rational (Fraction) or a closed form.
"""

from __future__ import annotations

import math
from fractions import Fraction

import numpy as np

# ---------------------------------------------------------------------------
# P05 Prop. 5.1 and Cor. 5.2 (Mogni, arXiv:2611.40520v1)
# ---------------------------------------------------------------------------


def p05_sandwich(eigs: list[Fraction], c: Fraction) -> tuple[Fraction, Fraction, int]:
    """(c dim, Tr W, dim) for W with spectrum in [c, 1]: Prop. 5.1 says c dim <= Tr W <= dim."""
    if any(e < c or e > 1 for e in eigs):
        raise ValueError("spectrum outside [c, 1]")
    return c * len(eigs), sum(eigs, Fraction(0)), len(eigs)


def p05_cor52_bounds(w_chi: Fraction, p_chi: Fraction, c: Fraction) -> tuple[Fraction, Fraction]:
    """Cor. 5.2: w_chi / p_chi <= d <= w_chi / (c p_chi), with p_chi = w_chi / Tr W the normalised uncut probability."""
    return w_chi / p_chi, w_chi / (c * p_chi)


# ---------------------------------------------------------------------------
# A02: one-copy capture f_V and conditional moment h_V (diagonal W, coordinate cuts)
# ---------------------------------------------------------------------------


def capture(weights: dict, regular: set, cut: set, n: int = 2) -> tuple[Fraction, Fraction, Fraction]:
    """(f_V, h_V(n), R_V(n)) for diagonal W, S = span{e_i : i in regular}, P_V = span{e_i : i in cut}."""
    sel = [weights[i] for i in cut if i in regular]
    z_v = sum((weights[i] for i in cut), Fraction(0))
    tr_a = sum(sel, Fraction(0))
    f = tr_a / z_v
    h = sum((x**n for x in sel), Fraction(0)) / tr_a**n if tr_a else Fraction(0)
    r = sum((weights[i] ** n for i in cut), Fraction(0)) / z_v**n
    return f, h, r


def capture_certificate(f0: Fraction, h0: Fraction, c: Fraction, n: int = 2) -> tuple[float, float]:
    """Dimension certificates from A02: Z_V <= h0^{-1/(n-1)} / f0 (via (D.47) on A = S W_V S), and the weaker
    Z_V <= (f0^n h0)^{-1/(n-1)} (via R_V >= f^n h); both divided by c bound dim H_D."""
    strong = float(h0) ** (-1.0 / (n - 1)) / float(f0)
    weak = (float(f0) ** n * float(h0)) ** (-1.0 / (n - 1))
    return strong / float(c), weak / float(c)


def compression_moments(w: np.ndarray, s_idx: list[int], cut_idx: list[int], n: int) -> tuple[float, float]:
    """(Tr((S W_V S)^n), Tr(W_V^n)) for a dense (coherent) W; compression contracts the Schatten n-norm."""
    wv = w[np.ix_(cut_idx, cut_idx)]
    pos = [cut_idx.index(i) for i in s_idx]
    a = wv[np.ix_(pos, pos)]
    return float(np.trace(np.linalg.matrix_power(a, n))), float(np.trace(np.linalg.matrix_power(wv, n)))


# ---------------------------------------------------------------------------
# A03: min-max counting and the essential-spectrum separator
# ---------------------------------------------------------------------------


def count_below(eigs: np.ndarray, level: float, tol: float = 1e-12) -> int:
    return int(np.sum(eigs <= level + tol))


def minmax_check(t_mat: np.ndarray, h_mat: np.ndarray, a: float, b: float) -> tuple[bool, bool]:
    """If T >= a H - b (as matrices), then lambda_k(T) >= a lambda_k(H) - b for every k (Courant-Fischer), hence
    N_T(l) <= N_H((l + b)/a).  Returns (form inequality holds, eigenvalue inequalities hold)."""
    gap = np.linalg.eigvalsh(t_mat - a * h_mat + b * np.eye(len(t_mat)))
    lt, lh = np.linalg.eigvalsh(t_mat), np.linalg.eigvalsh(h_mat)
    return bool(gap.min() >= -1e-10), bool(np.all(lt >= a * lh - b - 1e-10))


def separator_clock(k: int) -> Fraction:
    """T = diag(0, 2, 2, 2, ...): window l = 1 has rank 1, but lambda_k(T) = 2 for all k >= 2 (sigma_ess = {2})."""
    return Fraction(0) if k == 0 else Fraction(2)


def compact_resolvent_clock(k: int) -> Fraction:
    """T = diag(0, 1, 2, ...): compact resolvent, A03 with H_conf = T, a = 1, b = 0."""
    return Fraction(k)


def window_rank(clock, ell: Fraction, n_probe: int) -> int:
    """#{k < n_probe : t_k <= l} (monotone in n_probe; stabilises iff the window is finite)."""
    return sum(1 for k in range(n_probe) if clock(k) <= ell)


def comparator_violation(clock, a: float, b: float, h_eigs, k_max: int = 10**12) -> int | None:
    """Smallest k with lambda_k(T) < a h_k - b, for the bounded separator clock (lambda_k(T) = t_k <= 2) and an
    increasing comparator spectrum h_k -> infinity.  By min-max any comparator obeys lambda_k(T) >= a lambda_k(H) - b,
    so a violation rules out T >= a H - b.  Bisection on the monotone h_k (t_k is constant for k >= 1)."""
    def bad(k: int) -> bool:
        return float(clock(k)) < a * h_eigs(k) - b

    if bad(1):
        return 0 if bad(0) else 1
    if not bad(k_max):
        return None
    lo, hi = 1, k_max
    while hi - lo > 1:
        mid = (lo + hi) // 2
        lo, hi = (lo, mid) if bad(mid) else (mid, hi)
    return hi


# ---------------------------------------------------------------------------
# A01(ii): convergent signed cycle sums at infinite dimension, margins and the identity subtraction
# ---------------------------------------------------------------------------


def signed_model_sqrt_weight(i: int) -> Fraction:
    """c_i = sqrt(w_i): 1 on even labels, 1/2 on odd ones (w in {1, 1/4}, floor c = 1/4); cycles are (2j, 2j+1)."""
    return Fraction(1) if i % 2 == 0 else Fraction(1, 2)


def signed_model_u2(i: int) -> Fraction:
    """|u_i|^2 = 2^{-i-1} (unit vector u)."""
    return Fraction(1, 2 ** (i + 1))


def signed_cut_sum(cut: set, t: Fraction = Fraction(0)) -> tuple[Fraction, Fraction]:
    """X = A (x) conj(B) - t 1 with A = |u><u|, B = 2|u><u| - 1 (both of norm 1):
    Z_P[X] = 2 s_P^2 - m_P - t Z_P with s_P = sum_P c_i u_i^2, m_P = sum_P w_i u_i^2, Z_P = sum_P w_i.
    Returns (Z_P[X], Z_P)."""
    s_p = sum((signed_model_sqrt_weight(i) * signed_model_u2(i) for i in cut), Fraction(0))
    m_p = sum((signed_model_sqrt_weight(i) ** 2 * signed_model_u2(i) for i in cut), Fraction(0))
    z_p = sum((signed_model_sqrt_weight(i) ** 2 for i in cut), Fraction(0))
    return 2 * s_p**2 - m_p - t * z_p, z_p


SIGNED_LIMIT_S = Fraction(5, 6)
SIGNED_LIMIT_M = Fraction(3, 4)
SIGNED_LIMIT = 2 * SIGNED_LIMIT_S**2 - SIGNED_LIMIT_M  # = 23/36


def signed_superset_error_bound(k: int) -> Fraction:
    """For every finite P containing labels 0..k-1: |Z_P[X] - 23/36| <= 2 (s^2 - s_k^2) + (m - m_k) (exact)."""
    first = set(range(k))
    s_k = sum((signed_model_sqrt_weight(i) * signed_model_u2(i) for i in first), Fraction(0))
    m_k = sum((signed_model_sqrt_weight(i) ** 2 * signed_model_u2(i) for i in first), Fraction(0))
    return 2 * (SIGNED_LIMIT_S**2 - s_k**2) + (SIGNED_LIMIT_M - m_k)


def margin_reductio_bound(limit: Fraction, gamma: Fraction, c: Fraction) -> tuple[Fraction, Fraction]:
    """(ii-conv) + M_gamma: Z_P[X] <= -gamma Z_P on cofinal cuts and Z_P[X] -> Z force Tr W <= -Z/gamma, hence
    dim H_D <= -Z/(gamma c).  Returns (trace bound, dimension bound)."""
    return -limit / gamma, -limit / (gamma * c)


# ---------------------------------------------------------------------------
# The 5-node lattice: models with certified truth values
# ---------------------------------------------------------------------------

NODES = ("F", "A01i", "A01ii", "A02", "A03")

VALID = {
    ("A01i", "F"): "P05 Prop. 5.1: Tr W >= c dim H_D",
    ("F", "A01i"): "P05 Prop. 5.1: Tr W <= dim H_D",
    ("A02", "F"): "R_V(n) >= f^n h and (D.47); Z_V <= h0^{-1/(n-1)}/f0 on a cofinal subfamily",
    ("F", "A02"): "finite nets are eventually I: f_V = Tr(SWS)/Tr W, h_V constant (S != 0)",
    ("A01i", "A02"): "via F",
    ("A02", "A01i"): "via F",
    ("A03", "F"): "min-max: rank 1_(-inf,l](T) <= rank 1_(-inf,(l+b)/a](H_conf) < infinity",
    ("A03", "A01i"): "via F",
    ("A03", "A02"): "via F",
    ("A03", "A01ii"): "via F",
    ("F", "A01ii"): "the cycle net has a largest element I; ii-id is <Phi, X Phi> for Hilbert-Schmidt C_b",
    ("A01i", "A01ii"): "Phi_P -> Phi in norm: ||Phi - Phi_P||^2 = Tr((1 - P) W)",
    ("A02", "A01ii"): "via F",
}


def lattice_models() -> dict:
    """Three models with every node certified exactly.

    INF_CONV: H_D = l^2, W = diag(1, 1/4, 1, 1/4, ...), T = 0 on H_D and l = 1 (so H_D is the whole window), cycles
      (2j, 2j+1), X as in signed_cut_sum, S = span(e_0), net P_N = span(e_0..e_{2N-1}).
    FIN_NO_A03: H_omega = l^2, T = diag(0, 2, 2, ...), l = 1, H_D = span(e_0), W = 1/2 on H_D, S = H_D.
    FIN_A03: T = diag(0, 1, 2, ...), l = 5/2, H_D = span(e_0, e_1, e_2), W = 1 on H_D, S = span(e_0)."""
    models = {}
    # INF_CONV --------------------------------------------------------------
    zs = [signed_cut_sum(set(range(2 * n)))[1] for n in (10, 100, 1000)]
    floor_growth = all(z >= Fraction(1, 4) * 2 * n for z, n in zip(zs, (10, 100, 1000)))
    f_tail = [Fraction(1) / signed_cut_sum(set(range(2 * n)))[1] for n in (10, 100, 1000)]
    conv_err = signed_superset_error_bound(60)
    models["INF_CONV"] = {
        "F": False,  # T = 0 on an infinite-dimensional H_D; certified by Z_P >= c rank P
        "A01i": not floor_growth,
        "A01ii": conv_err < Fraction(1, 10**15),
        "A02": f_tail[-1] > Fraction(1, 100),  # f_N = 1/Z_N -> 0 for S = span(e_0)
        "A03": False,  # infinite-rank window of T: no compact-resolvent comparator (min-max)
    }
    # FIN_NO_A03 ------------------------------------------------------------
    rank = window_rank(separator_clock, Fraction(1), 10**4)
    no_comp = all(
        comparator_violation(separator_clock, a, b, lambda k, p=p: float(k + 1) ** p) is not None
        for a in (0.1, 1.0, 10.0)
        for b in (0.0, 5.0, 100.0)
        for p in (0.5, 1.0, 2.0)
    )
    models["FIN_NO_A03"] = {
        "F": rank == 1,
        "A01i": rank == 1,  # Tr W = 1/2
        "A01ii": rank == 1,  # the cycle net is eventually I
        "A02": rank == 1,  # S = H_D: f = 1, h = 1
        "A03": not no_comp,
    }
    # FIN_A03 ---------------------------------------------------------------
    rank3 = window_rank(compact_resolvent_clock, Fraction(5, 2), 10**4)
    models["FIN_A03"] = {"F": rank3 == 3, "A01i": rank3 == 3, "A01ii": rank3 == 3, "A02": rank3 == 3, "A03": True}
    return models


def lattice_table() -> dict:
    """For every ordered pair (P, Q), P != Q: ('valid', reason) checked against all models, or ('separated', models)
    listing every model with P true and Q false."""
    models = lattice_models()
    table = {}
    for p in NODES:
        for q in NODES:
            if p == q:
                continue
            if (p, q) in VALID:
                bad = [m for m, v in models.items() if v[p] and not v[q]]
                table[(p, q)] = ("valid", VALID[(p, q)]) if not bad else ("contradicted", bad)
            else:
                seps = [m for m, v in models.items() if v[p] and not v[q]]
                table[(p, q)] = ("separated", seps) if seps else ("open", None)
    return table


def projection_distance_to_identity(p: np.ndarray) -> float:
    """||P - I|| for an orthogonal projection is 0 or 1: a strongly exhaustive net in finite dimension is eventually I."""
    return float(np.linalg.norm(p - np.eye(len(p)), 2))


def sqrt_floor_dimension_bound(trace_bound: Fraction, c: Fraction) -> int:
    """floor(B / c): dimension certificate from Tr W <= B and W >= c."""
    return math.floor(trace_bound / c)
