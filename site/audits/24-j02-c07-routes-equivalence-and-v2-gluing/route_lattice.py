"""Audit 24 (J02), Part II: the implication lattice of {A01(i), A01(ii), A02, A03, F} under the floor (5.35c).

Standing hypothesis (SH): H_D = ran 1_(-inf, l](T) inside the gauge-reduced H_omega, and W = C_b^dag C_b satisfies
c I <= W <= I on H_D with c > 0 (v2 (5.35c)).  Nodes, as in PROOF.md Part II:

  F        dim H_D < infinity.
  A01(i)   Tr_{H_D} W < infinity (ordinary trace).
  A01(ii)  for the fixed bounded insertion X and cycle permutation V of (D.24)-(D.25): the net P -> Z_P[X] over finite
           unions of complete V-cycles, directed by inclusion, converges (ii-conv) AND its limit is identified with
           the independently specified uncut amplitude Z[X] (ii-id).  When C_b is Hilbert-Schmidt the canonical limit
           is <Phi, X Phi>, Phi = vec(C_b); equating it with Z[X] is still an input.  The uniform negative margin
           M_gamma (Z_P[X] <= -gamma Z_P on a cofinal family of cuts) is a modifier, not a node.
  A02      (exact compression, cofinal): for a fixed NONZERO regular projection S <= H_D, an order n > 1 and a
           strongly exhaustive net (P_V): f_V = Tr(S W_V S)/Tr W_V >= f0 > 0 and h_V = Tr((S W_V S)^n)/(Tr S W_V S)^n
           >= h0 > 0 on a cofinal subfamily, W_V = P_V W P_V.  The campaign ledger A02 asks more: the floor on all V
           and the physical identification of the (D.47) and (D.49) closures with these operator traces.
  A03      there are a > 0, b and a self-adjoint H_conf on H_omega, BOUNDED BELOW and with compact resolvent, such that
           T >= a H_conf - b as closed quadratic forms (form domain of T inside that of H_conf).  The weaker
           common-core comparison (the inequality on finitely supported vectors only, comparator unbounded below)
           certifies nothing: T = 0 >= H_conf = diag(-j) there, although D(q_T) = l^2 is not inside
           D(|H_conf|^{1/2}) (negative_comparator_control).

The model table (lattice_models) declares truth values certified analytically in PROOF.md; the finite checks in
the tests verify the computable ingredients of each certificate.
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


def capture(weights: dict, regular: set, cut: set, n: int = 2) -> tuple[Fraction, Fraction | None, Fraction]:
    """(f_V, h_V(n), R_V(n)) for diagonal W, S = span{e_i : i in regular}, P_V = span{e_i : i in cut}.

    h_V is undefined (None) when the regular block carries no mass on the cut (Tr S W_V S = 0, so f_V = 0)."""
    sel = [weights[i] for i in cut if i in regular]
    z_v = sum((weights[i] for i in cut), Fraction(0))
    tr_a = sum(sel, Fraction(0))
    f = tr_a / z_v
    h = sum((x**n for x in sel), Fraction(0)) / tr_a**n if tr_a else None
    r = sum((weights[i] ** n for i in cut), Fraction(0)) / z_v**n
    return f, h, r


def capture_certificate(f0: Fraction, h0: Fraction, c: Fraction, n: int = 2) -> tuple[float, float]:
    """Dimension certificates from A02: Z_V <= h0^{-1/(n-1)} / f0 (via (D.47) on A = S W_V S), and the weaker
    Z_V <= (f0^n h0)^{-1/(n-1)} (via R_V >= f^n h); both divided by c bound dim H_D."""
    strong = float(h0) ** (-1.0 / (n - 1)) / float(f0)
    weak = (float(f0) ** n * float(h0)) ** (-1.0 / (n - 1))
    return strong / float(c), weak / float(c)


def compression_moments(w: np.ndarray, s_idx: list[int], cut_idx: list[int], n: int) -> tuple[float, float]:
    """(Tr((S W_V S)^n), Tr(W_V^n)) for a dense (coherent, possibly complex Hermitian) W; compression contracts the
    Schatten n-norm.  Both traces are real for Hermitian W; the imaginary residual is checked, not discarded."""
    if not np.allclose(w, w.conj().T, rtol=0.0, atol=1e-14):
        raise ValueError("W is not Hermitian")
    wv = w[np.ix_(cut_idx, cut_idx)]
    pos = [cut_idx.index(i) for i in s_idx]
    a = wv[np.ix_(pos, pos)]
    traces = [complex(np.trace(np.linalg.matrix_power(m, n))) for m in (a, wv)]
    if any(abs(t.imag) > 1e-12 * (1.0 + abs(t)) for t in traces):
        raise ValueError("imaginary trace residual")
    return traces[0].real, traces[1].real


# ---------------------------------------------------------------------------
# A03: min-max counting and the essential-spectrum separator
# ---------------------------------------------------------------------------


def count_below(eigs: np.ndarray, level: float, tol: float = 0.0) -> int:
    """#{k : lambda_k <= level} (up to tol): the window 1_(-inf, level] is closed, so an eigenvalue at the level counts.
    The comparison is exact by default; pass a tolerance only for approximate (eigensolver) spectra."""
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


def comparator_violations(clock, a: float, b: float, h_eigs, k_max: int = 10**12) -> tuple[int | None, int | None]:
    """(first, tail) for the inequality lambda_k(T) >= a h_k - b on k <= k_max, where `first` is the smallest violated
    index and `tail` the smallest K with every k in [K, k_max] violated (None when there is no such index).

    Contract: k_max >= 0; the clock is the separator (t_k constant for k >= 1) and h_k is nondecreasing, as for the
    ordered eigenvalues of a comparator that is bounded below with compact resolvent (h_k -> +infinity).  Then
    violations for k >= 1 form a terminal segment, found by bisection.  By min-max any admissible comparator obeys
    lambda_k(T) >= a lambda_k(H) - b, so a violation rules out T >= a H - b."""
    def bad(k: int) -> bool:
        return float(clock(k)) < a * h_eigs(k) - b

    if k_max < 0:
        raise ValueError("empty index range")
    if k_max == 0:
        return (0, 0) if bad(0) else (None, None)
    if bad(1):
        k1 = 1
    elif not bad(k_max):
        k1 = None
    else:
        lo, hi = 1, k_max
        while hi - lo > 1:
            mid = (lo + hi) // 2
            lo, hi = (lo, mid) if bad(mid) else (mid, hi)
        k1 = hi
    first = 0 if bad(0) else k1
    tail = 0 if (bad(0) and k1 == 1) else k1
    return first, tail


def comparator_count_bound(h_eigs, a: float, b: float, ell: float, n_probe: int) -> int:
    """#{k < n_probe : a h_k - b <= l} = N_H((l + b)/a) on the first n_probe comparator levels: the min-max bound on
    the window rank of T.  For H bounded below it stabilises in n_probe at EVERY finite threshold l iff H has compact
    resolvent; stabilisation at one threshold is weaker (the separator diag(0, 2, 2, ...) stabilises at l = 1 only)."""
    return sum(1 for k in range(n_probe) if a * h_eigs(k) - b <= ell)


def negative_comparator_control(n: int) -> dict:
    """T = 0, H_conf e_j = -j e_j, W = I, l = 1 on the first n basis vectors of l^2 (the finite sections).  H_conf
    has compact resolvent and T - H_conf = diag(j) >= 0 on every finite section and on finitely supported vectors,
    yet every state lies in the window: this common-core comparison, with H_conf unbounded below, certifies nothing.
    The same comparator satisfies diag(0, 2, 2, ...) - H_conf >= 0 there.  It is NOT the full-domain A03 inclusion:
    x_j = 1/(j + 1) lies in D(q_T) = l^2 (partial sums of |x_j|^2 stay below pi^2/6) but not in D(|H_conf|^{1/2})
    (partial sums of j |x_j|^2 equal H_n - H_n^(2), harmonic numbers, and diverge); the same holds for the bounded
    separator."""
    def neg(k: int) -> float:
        return -float(k)

    x2 = [Fraction(1, (j + 1) ** 2) for j in range(n)]

    return {
        "form_gap_min_T0": min(0.0 - neg(k) for k in range(n)),
        "form_gap_min_separator": min(float(separator_clock(k)) - neg(k) for k in range(n)),
        "window_rank_T0": window_rank(lambda k: Fraction(0), Fraction(1), n),
        "count_bound": comparator_count_bound(neg, 1.0, 0.0, 1.0, n),
        "lower_bound_seen": min(neg(k) for k in range(n)),
        "separator_violations": comparator_violations(separator_clock, 1.0, 0.0, neg, k_max=n),
        "domain_l2_partial": sum(x2, Fraction(0)),
        "domain_h_partial": sum((j * x for j, x in enumerate(x2)), Fraction(0)),
    }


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


def margin_reductio_bound(lower: Fraction, gamma: Fraction, c: Fraction) -> tuple[Fraction, Fraction]:
    """M_gamma with a lower bound: Z_P[X] <= -gamma Z_P and Z_P[X] >= lower on a cofinal family of cuts give
    gamma Z_P <= -lower there, hence Tr W <= -lower/gamma and dim H_D <= -lower/(gamma c).  With lower = -b this is
    b/gamma and b/(gamma c); a convergent net Z_P[X] -> Z allows every lower = Z - epsilon, giving -Z/gamma.
    Returns (trace bound, dimension bound)."""
    return -lower / gamma, -lower / (gamma * c)


# ---------------------------------------------------------------------------
# The 5-node lattice: models with certified truth values
# ---------------------------------------------------------------------------

NODES = ("F", "A01i", "A01ii", "A02", "A03")

# Arrows of the repaired abstract theorem: (SH), fixed nonzero S, cofinal exact compression on a strongly exhaustive
# net, lower-semibounded compact-resolvent comparator, arbitrary fixed bounded insertion, and the stipulated canonical
# uncut amplitude <vec C_b, X vec C_b> whenever C_b is Hilbert-Schmidt.
VALID = {
    ("A01i", "F"): "P05 Prop. 5.1: Tr W >= c dim H_D",
    ("F", "A01i"): "P05 Prop. 5.1: Tr W <= dim H_D",
    ("A02", "F"): "(D.47) on A = S W_V S: Z_V <= h0^{-1/(n-1)}/f0 cofinally; Fatou gives Tr W <= liminf Z_V",
    ("F", "A02"): "finite nets are eventually I: f_V = Tr(SWS)/Tr W, h_V constant (S != 0)",
    ("A01i", "A02"): "via F",
    ("A02", "A01i"): "via F",
    ("A03", "F"): "min-max, H_conf bounded below with compact resolvent: rank 1(T <= l) <= rank 1(H <= (l+b)/a)",
    ("A03", "A01i"): "via F",
    ("A03", "A02"): "via F",
    ("A03", "A01ii"): "via F",
    ("F", "A01ii"): "the cycle net has a largest element I (ii-conv); (ii-id) by the stipulated canonical amplitude",
    ("A01i", "A01ii"): "Phi_P -> vec C_b in norm, ||vec C_b - Phi_P||^2 = Tr((1 - P) W); (ii-id) as stipulated",
    ("A02", "A01ii"): "via F",
}

# Declared truth values with their analytic certificates (PROOF.md Part II).  The tests check the computable
# ingredients of each certificate separately; lattice_table only checks consistency of this table with VALID.
LATTICE_MODELS = {
    "INF_CONV": {
        "F": (False, "T = 0 on H_D = l^2 and l = 1: the window is all of l^2"),
        "A01i": (False, "W = diag(1, 1/4, ...): Z_P = 5n/4 on n cycles, unbounded"),
        "A01ii": (True, "Z_P[X] -> 23/36 with the exact superset bound; uncut vector u (x) conj(C u) has amplitude 23/36"),
        "A02": (False, "A02 => F and F is false"),
        "A03": (False, "lambda_k(T) = 0 for all k, while a lambda_k(H) - b -> infinity for every admissible comparator"),
    },
    "FIN_NO_A03": {
        "F": (True, "T = diag(0, 2, 2, ...), l = 1: the window is span(e_0)"),
        "A01i": (True, "Tr W = 1/2"),
        "A01ii": (True, "the net is eventually I; canonical amplitude stipulated"),
        "A02": (True, "S = H_D: f = h = 1"),
        "A03": (False, "lambda_k(T) <= 2 for all k, while a lambda_k(H) - b -> infinity for every admissible comparator"),
    },
    "FIN_A03": {
        "F": (True, "T = diag(0, 1, 2, ...), l = 5/2: rank 3"),
        "A01i": (True, "Tr W = 3"),
        "A01ii": (True, "the net is eventually I; canonical amplitude stipulated"),
        "A02": (True, "S = span(e_0): f = 1/3, h = 1"),
        "A03": (True, "H_conf = T, a = 1, b = 0"),
    },
}


def lattice_models() -> dict:
    """{model: {node: truth value}} from LATTICE_MODELS."""
    return {m: {n: v[0] for n, v in nodes.items()} for m, nodes in LATTICE_MODELS.items()}


def lattice_table() -> dict:
    """For every ordered pair (P, Q), P != Q: ('valid', reason) checked against all declared models, or
    ('separated', models) listing every model with P true and Q false (model-table consistency, not a proof)."""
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
