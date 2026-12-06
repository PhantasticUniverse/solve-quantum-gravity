"""Audit 22 (J03), Part II.3: quantitative escape of fixed-window states in the regulated positive-rank regime.

Window-escape bound (this audit).  Let T_N >= 0, P_N = 1_[0, l](T_N), symmetric X_k, Y_k with
  (H1) sum_k ||X_k psi||^2 + ||Y_k psi||^2 <= beta q_N(psi)               (Mogni (7): beta = 4),
  (H2) sum_k [X_k, Y_k]/i = Lam_N A_N + R_N, Lam_N > 0, 0 <= A_N <= 1, |<psi, R_N psi>| <= r_N ||psi||^2 on ran P_N.
Then P_N A_N P_N <= eps_N P_N with eps_N = (beta l + r_N)/Lam_N, and for every phi
  ||P_N phi|| <= sqrt(eps_N) ||A_N^{1/2} phi|| + ||(1 - A_N) phi||.

Finite witness model ("bright flag"): H = C^2 (flag b, d) (x) oscillators; X_k = B (x) x_k, Y_k = B (x) p_k with
[x_k, p_k] = i lam_k, B = |b><b|; clock T_N = B (x) H_osc + g |u><u| (x) 1, H_osc = (1/4) sum (x_k^2 + p_k^2),
u = cos(alpha) b - sin(alpha) d.  Then (H1) holds with beta = 4, (H2) with A_N = B (x) 1, R_N = 0, and T_N is block
diagonal over oscillator levels E_n with 2x2 blocks E_n B + g |u><u| (exact).
"""

from __future__ import annotations

import itertools
import math

import numpy as np


def flag_block(energy: float, g: float, alpha: float) -> np.ndarray:
    """E |b><b| + g |u><u| in the (b, d) basis."""
    u = np.array([math.cos(alpha), -math.sin(alpha)])
    return energy * np.diag([1.0, 0.0]) + g * np.outer(u, u)


def oscillator_levels(lams, max_quanta: int = 2):
    """(E_n, n) for H_osc = (1/4) sum_k lam_k (2 n_k + 1), all multi-indices with |n| <= max_quanta."""
    lams = np.asarray(lams, dtype=float)
    out = []
    for total in range(max_quanta + 1):
        for combo in itertools.combinations_with_replacement(range(len(lams)), total):
            n = np.zeros(len(lams), dtype=int)
            for k in combo:
                n[k] += 1
            out.append((0.25 * float(np.sum(lams * (2 * n + 1))), tuple(n)))
    return out


def accepted_vectors(lams, g: float, alpha: float, ell: float, max_quanta: int = 2):
    """Eigenvectors (flag part, oscillator label, eigenvalue) of T_N with eigenvalue <= ell, for levels up to
    max_quanta quanta (the lower eigenvalue increases with E, so higher levels are rejected once one is)."""
    acc = []
    for energy, n in oscillator_levels(lams, max_quanta):
        w, v = np.linalg.eigh(flag_block(energy, g, alpha))
        for j in range(2):
            if w[j] <= ell + 1e-12:
                acc.append((v[:, j], n, float(w[j])))
    return acc


def window_overlap(lams, g: float, alpha: float, ell: float, flag_state) -> float:
    """||P_N (flag_state (x) |0>)||^2: only the oscillator ground level n = 0 overlaps the window."""
    flag_state = np.asarray(flag_state, dtype=float)
    total = 0.0
    for vec, n, _ in accepted_vectors(lams, g, alpha, ell, max_quanta=0):
        total += float(vec @ flag_state) ** 2
    return total


def window_bound(ell: float, lam_total: float, remainder: float = 0.0, beta: float = 4.0) -> float:
    """eps_N = (beta l + r_N)/Lam_N."""
    return (beta * ell + remainder) / lam_total


def escape_bound_vector(eps: float, a_half_norm: float, dark_norm: float) -> float:
    """sqrt(eps) ||A^{1/2} phi|| + ||(1 - A) phi||."""
    return math.sqrt(eps) * a_half_norm + dark_norm


def compression_ratio(P: np.ndarray, A: np.ndarray) -> float:
    """Smallest c with P A P <= c P: the largest eigenvalue of A compressed to ran P (0 if P = 0)."""
    w, u = np.linalg.eigh(0.5 * (P + P.T))
    basis = u[:, w > 0.5]
    if basis.shape[1] == 0:
        return 0.0
    return float(np.linalg.eigvalsh(basis.T @ A @ basis).max())


def mogni_pair_strengths(n_pairs: int, lo: float = 0.2, hi: float = 0.9, gamma: float = 1.0,
                         fraction: float = 0.4, fprime_norm: float = 1.0):
    """Leading linearised commutators of Mogni Eq. (8) for one rescaled pair per cell (N/2 cells of [lo, hi],
    h = fraction * cell): lam_k = 2 gamma ||F'|| / (w_k h).  Sum ~ c1 gamma N^2 (Mogni Eq. (10))."""
    edges = np.linspace(lo, hi, n_pairs + 1)
    centres = 0.5 * (edges[:-1] + edges[1:])
    h = fraction * (hi - lo) / n_pairs
    return 2 * gamma * fprime_norm / (centres * h)
