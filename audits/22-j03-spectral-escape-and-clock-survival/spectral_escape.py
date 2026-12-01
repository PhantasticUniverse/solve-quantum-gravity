"""Audit 22 (J03), Part I: spectral escape versus survival for regulated bounded-clock projections P_N = 1_[0, l](T_N).

Exact finite models.  Every regulated clock here is a finite symmetric matrix on H_N = span(e_1, ..., e_n) inside
l^2(N); a fixed test vector phi has finite support, so ||P_N phi|| is computed exactly at each cutoff.

  * mode shift: T_N = I - |e_N><e_N| (rank P_N = 1, lambda_min = 0, P_N -> 0 strongly, T_N -> I strongly);
  * Givens running chain psi_N = N^{-lam} sum_k sqrt(k^{2 lam} - (k-1)^{2 lam}) e_k, T_N = Lam (I - |psi_N><psi_N|),
    composed with Audit 21's dyadic cutoffs N = 2^m and its zero-lag (F.12) shell weight;
  * survival-theorem probes: Galerkin compressions with spectral pollution in a gap, Audit 17's monotone escaping
    basis, the weak-limit countermodel psi_N = (e_1 + e_N)/sqrt 2 and the endpoint family T_N = (l + 1/N) I.
"""

from __future__ import annotations

import math
from fractions import Fraction

import numpy as np


def spectral_projection(T: np.ndarray, lo: float, hi: float, tol: float = 1e-12) -> np.ndarray:
    """1_[lo, hi](T) for a real symmetric matrix (closed interval, eigenvalues within tol of an end included)."""
    w, u = np.linalg.eigh(0.5 * (T + T.T))
    keep = (w >= lo - tol) & (w <= hi + tol)
    return (u[:, keep]) @ u[:, keep].T


def basis(n: int, k: int) -> np.ndarray:
    e = np.zeros(n)
    e[k - 1] = 1.0
    return e


# ---------------------------------------------------------------------------
# (a) Canonical mode shift
# ---------------------------------------------------------------------------


def mode_shift_clock(n_cut: int, dim: int) -> np.ndarray:
    """T_N = I - |e_N><e_N| on span(e_1..e_dim), dim >= N."""
    e = basis(dim, n_cut)
    return np.eye(dim) - np.outer(e, e)


# ---------------------------------------------------------------------------
# (b) Givens running chain and Audit 21's dyadic shells
# ---------------------------------------------------------------------------


def running_vector(n_cut: int, lam: float) -> np.ndarray:
    """Closed form psi_N = N^{-lam} sum_{k<=N} sqrt(k^{2 lam} - (k-1)^{2 lam}) e_k (unit norm by telescoping)."""
    k = np.arange(1, n_cut + 1, dtype=float)
    return np.sqrt(k ** (2 * lam) - (k - 1) ** (2 * lam)) / n_cut**lam


def running_vector_by_rotations(n_cut: int, cos_schedule) -> np.ndarray:
    """psi_1 = e_1; psi_k = cos(t_k) psi_{k-1} + sin(t_k) e_k: the product of Givens rotations in the planes
    (psi_{k-1}, e_k), built step by step.  cos_schedule(k) = cos t_k for k >= 2."""
    psi = np.zeros(n_cut)
    psi[0] = 1.0
    for k in range(2, n_cut + 1):
        c = cos_schedule(k)
        s = math.sqrt(max(0.0, 1 - c * c))
        psi[: k - 1] *= c
        psi[k - 1] = s
    return psi


def log_cos_schedule(lam: float):
    """cos t_k = ((k-1)/k)^lam: cumulative -log <e_1, psi_N> = lam log N (Audit 21's running, as a log-fidelity)."""
    return lambda k: ((k - 1) / k) ** lam


def audit21_angle_schedule(lam: float):
    """Audit 21's literal increments t_k = lam log(k/(k-1)) (test_reflection.py; cumulative angle lam log N),
    used here as mixing angles into the new mode e_k."""
    return lambda k: math.cos(lam * math.log(k / (k - 1)))


def running_clock(n_cut: int, lam: float, big: float = 2.0) -> np.ndarray:
    psi = running_vector(n_cut, lam)
    return big * (np.eye(n_cut) - np.outer(psi, psi))


def chain_product(cos_schedule, n_cut: int) -> float:
    """<e_1, psi_N> = prod_{k=2}^N cos t_k."""
    return float(np.prod([cos_schedule(k) for k in range(2, n_cut + 1)]))


def f12_shell_weight(n: int, s_b: int = 1) -> Fraction:
    """Zero-lag radial (F.12) shell weight, both indices new: sum_{k=n+1}^{2n} 1/k^2 / s_b^2 (Audit 21 shells.py,
    lag 0 branch; re-implemented, not imported)."""
    if n < 1:
        raise ValueError("n >= 1")
    return sum((Fraction(1, k * k) for k in range(n + 1, 2 * n + 1)), Fraction(0)) / s_b**2


def weighted_shell_increment(n: int, lam: float) -> float:
    """Both-new (F.12)-weighted increment of the accepted vector at cutoff 2n: sum_{n<k<=2n} |<e_k, psi_2n>|^2 / k^2."""
    psi = running_vector(2 * n, lam)
    k = np.arange(n + 1, 2 * n + 1, dtype=float)
    return float(np.sum(psi[n:] ** 2 / k**2))


def shell_occupancy(n: int, lam: float) -> float:
    """Unweighted occupancy of the new shell (n, 2n] by psi_2n: exactly 1 - 2^{-2 lam}."""
    psi = running_vector(2 * n, lam)
    return float(np.sum(psi[n:] ** 2))


# ---------------------------------------------------------------------------
# (c) Survival theorem probes (generalised strong resolvent convergence)
# ---------------------------------------------------------------------------


def embedded(P_small: np.ndarray, dim: int) -> np.ndarray:
    """V_N P V_N^* for the coordinate embedding of span(e_1..e_n) into span(e_1..e_dim)."""
    n = P_small.shape[0]
    out = np.zeros((dim, dim))
    out[:n, :n] = P_small
    return out


def pollution_compression(n_pairs: int, dim: int):
    """T = diag(0, 2, 0, 2, ...) on C^dim (spectrum {0, 2}, gap (0, 2)); Galerkin compression onto
    V_n = span(e_1..e_{2n-1}, (e_{2n} + e_{2n+1})/sqrt 2), dim >= 2n + 1.  Returns (T, V), V with orthonormal columns.
    The compression has the spurious eigenvalue 1 in the gap with eigenvector (e_{2n} + e_{2n+1})/sqrt 2."""
    if dim < 2 * n_pairs + 1:
        raise ValueError("dim >= 2 n + 1")
    diag = np.array([0.0 if k % 2 == 1 else 2.0 for k in range(1, dim + 1)])
    T = np.diag(diag)
    V = np.zeros((dim, 2 * n_pairs))
    V[: 2 * n_pairs - 1, : 2 * n_pairs - 1] = np.eye(2 * n_pairs - 1)
    V[2 * n_pairs - 1, 2 * n_pairs - 1] = V[2 * n_pairs, 2 * n_pairs - 1] = 1 / math.sqrt(2)
    return T, V


def compressed_projection(T: np.ndarray, V: np.ndarray, lo: float, hi: float) -> np.ndarray:
    """V 1_[lo, hi](V^T T V) V^T."""
    return V @ spectral_projection(V.T @ T @ V, lo, hi) @ V.T


def generalized_resolvent(T_small: np.ndarray, dim: int) -> np.ndarray:
    """V (T + 1)^{-1} V^* for the coordinate embedding (zero on the orthogonal complement)."""
    n = T_small.shape[0]
    return embedded(np.linalg.inv(T_small + np.eye(n)), dim)


def escaping_basis_clock(n_cut: int, dim: int) -> np.ndarray:
    """Audit 17's escapingBasisEnergy (CutoffDiagnostics.lean) as a diagonal clock: entry i is n_cut if i < n_cut, else 0
    (labels i = 0..dim-1).  Forms increase with the cutoff; every fixed label diverges; label n_cut has energy 0."""
    return np.diag([float(n_cut) if i < n_cut else 0.0 for i in range(dim)])


def weak_limit_countermodel(n_cut: int, big: float, dim: int) -> np.ndarray:
    """T_N = big (I - |psi_N><psi_N|), psi_N = (e_1 + e_N)/sqrt 2, N >= 2: a uniform overlap ||P_N e_1||^2 = 1/2
    with a weak (not strong) limit big (I - |e_1><e_1|/2)."""
    psi = (basis(dim, 1) + basis(dim, n_cut)) / math.sqrt(2)
    return big * (np.eye(dim) - np.outer(psi, psi))


def endpoint_family(n_cut: int, ell: float, dim: int) -> np.ndarray:
    """T_N = (l + 1/N) I -> l I: P_N = 0 at every N although 1_[0, l](l I) = I."""
    return (ell + 1.0 / n_cut) * np.eye(dim)
