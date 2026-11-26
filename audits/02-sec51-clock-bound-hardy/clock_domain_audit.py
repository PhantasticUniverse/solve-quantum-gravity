#!/usr/bin/env python3
"""
Audit 02 (Analytical + Numerical): Section 5.1 Quantum-Clock Bound in arXiv:2611.34924v1.

Target claim: C06 — Chandrasekaran (arXiv:2611.34924v1), Section 5.1 (pp. 35-38),
Eq. (5.7), Eq. (5.16), Footnote 18 (p. 37), and Appendix C.2 (pp. 65-67, Eqs. C.11-C.16).

Summary of finding:
  By Appendix C.2 Eq. (C.13)-(C.14), taking Xi_* -> infinity at fixed L gives
      1 - <Omega | Psi_L>  --[L -> inf]-->  ||(1 - P_M) |Omega>||^2,
  where M = closure(Dom(Q)) is the closure of the quadratic form domain of the clock operator.

  Footnote 18 (p. 37) applies a classical Wigner probability bound (Eq. 5.16) as a heuristic
  for noncommuting operators in Eq. (4.26). We prove analytically and verify numerically on
  two canonical noncommuting models ([q, p] = i, hbar = 1):

  1. Hardy benchmark:
         U(Xi_*) = exp(min(2*a*q^2, Xi_*)) + exp(min(2*b*p^2, Xi_*))
     Classical Wigner integral -> 0 as L -> inf for ALL a, b > 0.
     Exact quantum form domain collapses to {0} iff 4*a*b >= 1 (Hardy's uncertainty principle),
     forcing lim_{Xi_* -> inf} <Omega | U(Xi_*)/(L + U(Xi_*)) | Omega> = 1 for EVERY L > 0.

  2. Null-cone two-slice squeezed quadratic model (Eqs. 3.42c, 4.22, 4.26):
         H_1 = (w/2) (e^{2r} q^2 + e^{-2r} p^2),
         H_2 = (w/2) (e^{-2r} q^2 + e^{2r} p^2),
         U(Xi_*) = exp(min(H_1, Xi_*)) + exp(min(H_2, Xi_*)).
     Exact sharp threshold (Mehler kernel + Hardy's uncertainty principle + squeezed vacuum):
         w_crit(r) = ln(coth r)   <==>   e^w * tanh(r) = 1   <==>   tanh(w/2) * e^{2r} = 1.
     - For w < w_crit(r): Dom(Q) is dense (contains |0> with exact expectation
       <0| e^{H_1} + e^{H_2} |0> = 2 e^{w/2} / (cosh r * sqrt(1 - e^{2w} tanh^2 r))),
       so lambda_min(U(Xi_*)) saturates and resolvent -> 0 as L -> inf.
     - For w >= w_crit(r): Dom(Q) = {0}, lambda_min(U(Xi_*)) diverges exponentially with Xi_*,
       and lim_{Xi_* -> inf} <0 | U(Xi_*)/(L + U(Xi_*)) | 0> = 1 for every fixed L > 0,
       even while the classical Wigner integral and all O(hbar^n) terms vanish as L -> inf.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
import numpy as np


@dataclass(frozen=True)
class ModelResult:
    label: str
    param: float
    critical_param: float
    is_supercritical: bool
    xi_values: tuple[float, ...]
    lmin_values: tuple[float, ...]
    resolvent_values: tuple[float, ...]
    classical_wigner_val: float
    L: float


def build_self_dual_fft_grid(M: int) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Build M-point self-dual FFT grid (hbar = 1) where q_max = p_max = sqrt(pi * M / 2)."""
    if M <= 0 or M % 2 != 0:
        raise ValueError(f"M must be a positive even integer, got {M}")
    X = math.sqrt(math.pi * M / 2.0)
    dx = 2.0 * X / M
    q = -X + np.arange(M, dtype=np.float64) * dx
    p = 2.0 * math.pi * np.fft.fftfreq(M, d=dx)
    F = np.fft.fft(np.eye(M, dtype=np.complex128), axis=0, norm="ortho")
    omega = (math.pi ** -0.25) * np.exp(-0.5 * q**2) * math.sqrt(dx)
    omega = omega / np.linalg.norm(omega)
    return q, p, F, omega


def hardy_svd_spectrum(
    alpha: float,
    xi_star: float,
    L: float,
    M: int = 256,
) -> tuple[float, float]:
    """Compute (lambda_min, <0| U(Xi_*)/(L + U(Xi_*)) |0>) for Hardy benchmark via thin SVD."""
    if alpha <= 0 or xi_star <= 0 or L <= 0:
        raise ValueError("alpha, xi_star, and L must be strictly positive")
    q, p, F, omega = build_self_dual_fft_grid(M)
    aq = np.diag(np.exp(np.minimum(alpha * q**2, 0.5 * xi_star))).astype(np.complex128)
    bp = (np.exp(np.minimum(alpha * p**2, 0.5 * xi_star))[:, None]) * F
    stacked = np.vstack([aq, bp])
    _, svals, vh = np.linalg.svd(stacked, full_matrices=False)
    evals = svals**2
    coeffs = vh @ omega
    resolvent = float(np.sum((np.abs(coeffs) ** 2) * (evals / (L + evals))))
    return float(evals.min()), resolvent


def hardy_classical_wigner(alpha: float, L: float, n_samples: int = 300_000, seed: int = 2026) -> float:
    """Monte Carlo evaluation of classical Wigner integral <u_cl / (L + u_cl)>_W for |0>."""
    rng = np.random.default_rng(seed)
    # W_|0>(q, p) = (1/pi) exp(-q^2 - p^2) -> q, p ~ N(0, 1/sqrt(2))
    q_s = rng.normal(0.0, 1.0 / math.sqrt(2.0), size=n_samples)
    p_s = rng.normal(0.0, 1.0 / math.sqrt(2.0), size=n_samples)
    u_cl = np.exp(np.minimum(2.0 * alpha * q_s**2, 700.0)) + np.exp(
        np.minimum(2.0 * alpha * p_s**2, 700.0)
    )
    return float(np.mean(u_cl / (L + u_cl)))


def slepian_lower_bound(alpha: float, xi_star: float, M: int = 256) -> float:
    """
    Rigorous discrete time-bandlimiting operator lower bound:
        U(Xi_*) >= e^{Xi_*} (2*I - P_R - Q_R) >= e^{Xi_*} (1 - ||P_R Q_R||) I,
    where R = sqrt(Xi_* / (2 * alpha)).
    """
    q, p, F, _ = build_self_dual_fft_grid(M)
    R = math.sqrt(xi_star / (2.0 * alpha))
    mask_q = np.abs(q) < R
    mask_p = np.abs(p) < R
    if not np.any(mask_q) or not np.any(mask_p):
        return math.exp(xi_star)
    # ||P_R Q_R|| is the largest singular value of F[mask_p][:, mask_q]
    sub = F[np.ix_(mask_p, mask_q)]
    sigma_max = float(np.linalg.svd(sub, compute_uv=False)[0])
    gap = max(0.0, 1.0 - sigma_max)
    return math.exp(xi_star) * gap


def build_fock_quadratics(N: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Build (q^2, p^2, |0>) in truncated harmonic-oscillator Fock basis of size N."""
    if N < 10:
        raise ValueError(f"Fock dimension N must be >= 10, got {N}")
    n = np.arange(1, N, dtype=np.float64)
    a_op = np.diag(np.sqrt(n), 1)
    q = (a_op + a_op.T) / math.sqrt(2.0)
    p = 1j * (a_op.T - a_op) / math.sqrt(2.0)
    q2 = q @ q
    p2 = (p @ p).real
    omega = np.zeros(N, dtype=np.float64)
    omega[0] = 1.0
    return q2, p2, omega


def squeezed_critical_omega(r: float) -> float:
    """Exact Hardy-Mehler critical coupling w_crit(r) = ln(coth r) for r > 0."""
    if r <= 0:
        return math.inf
    return math.log(1.0 / math.tanh(r))


def squeezed_exact_vacuum_expectation(w: float, r: float) -> float:
    """Exact <0| exp(H_1) + exp(H_2) |0> in subcritical regime w < ln(coth r)."""
    factor = math.exp(w) * math.tanh(r)
    if factor >= 1.0:
        return math.inf
    return 2.0 * math.exp(0.5 * w) / (math.cosh(r) * math.sqrt(1.0 - factor**2))


def squeezed_svd_spectrum(
    w: float,
    r: float,
    xi_star: float,
    L: float,
    N: int = 160,
) -> tuple[float, float]:
    """Compute (lambda_min, <0| U(Xi_*)/(L + U(Xi_*)) |0>) for two squeezed quadratics via SVD."""
    if w <= 0 or r < 0 or xi_star <= 0 or L <= 0:
        raise ValueError("Invalid parameter sign")
    q2, p2, omega = build_fock_quadratics(N)
    h1_base = 0.5 * (math.exp(2.0 * r) * q2 + math.exp(-2.0 * r) * p2)
    h2_base = 0.5 * (math.exp(-2.0 * r) * q2 + math.exp(2.0 * r) * p2)
    e1, v1 = np.linalg.eigh(h1_base)
    e2, v2 = np.linalg.eigh(h2_base)
    a1 = (np.exp(np.minimum(0.5 * w * e1, 0.5 * xi_star))[:, None]) * v1.T
    a2 = (np.exp(np.minimum(0.5 * w * e2, 0.5 * xi_star))[:, None]) * v2.T
    _, svals, vh = np.linalg.svd(np.vstack([a1, a2]), full_matrices=False)
    evals = svals**2
    coeffs = vh @ omega
    resolvent = float(np.sum((coeffs**2) * (evals / (L + evals))))
    return float(evals.min()), resolvent


def squeezed_classical_wigner(
    w: float, r: float, L: float, n_samples: int = 300_000, seed: int = 2026
) -> float:
    """Classical Wigner expectation <u_cl / (L + u_cl)>_W for H_1, H_2 in |0>."""
    rng = np.random.default_rng(seed)
    q_s = rng.normal(0.0, 1.0 / math.sqrt(2.0), size=n_samples)
    p_s = rng.normal(0.0, 1.0 / math.sqrt(2.0), size=n_samples)
    h1 = 0.5 * w * (math.exp(2.0 * r) * q_s**2 + math.exp(-2.0 * r) * p_s**2)
    h2 = 0.5 * w * (math.exp(-2.0 * r) * q_s**2 + math.exp(2.0 * r) * p_s**2)
    u_cl = np.exp(np.minimum(h1, 700.0)) + np.exp(np.minimum(h2, 700.0))
    return float(np.mean(u_cl / (L + u_cl)))


def run_audit() -> None:
    L = 100.0
    print("=" * 84)
    print("AUDIT 02: Noncommuting Clock-Operator Domain Collapse (Sec. 5.1, Eq. 5.16 / fn. 18)")
    print("=" * 84)

    print("\n[1] Hardy Benchmark: U(Xi*) = exp(min(2*a*q^2, Xi*)) + exp(min(2*a*p^2, Xi*))")
    print("    Exact critical threshold: a_crit = 0.50 (4*a^2 = 1.00), evaluated at L = 100, M = 256")
    print(f"    {'alpha':>6} | {'regime':>12} | {'Wigner(L=100)':>13} | {'R(Xi=8)':>9} | {'R(Xi=16)':>9} | {'R(Xi=24)':>9} | {'lmin(Xi=24)':>11}")
    print("    " + "-" * 80)
    for alpha in [0.25, 0.40, 0.50, 0.75, 1.00, 1.50, 2.00]:
        w_cl = hardy_classical_wigner(alpha, L)
        res = []
        lmin_last = 0.0
        for xi in (8.0, 16.0, 24.0):
            lmin, rval = hardy_svd_spectrum(alpha, xi, L, M=256)
            res.append(rval)
            lmin_last = lmin
        regime = "SUPERCRIT" if alpha >= 0.50 else "subcrit"
        print(
            f"    {alpha:6.2f} | {regime:>12} | {w_cl:13.5f} | {res[0]:9.5f} | {res[1]:9.5f} | {res[2]:9.5f} | {lmin_last:11.3e}"
        )

    print("\n    Slepian time-bandlimiting lower bound check (a = 1.50, Xi* = 24):")
    lmin_exact, _ = hardy_svd_spectrum(1.50, 24.0, L, M=256)
    lmin_slep = slepian_lower_bound(1.50, 24.0, M=256)
    print(f"    Exact lmin = {lmin_exact:.4e} >= Slepian bound = {lmin_slep:.4e} (holds: {lmin_exact >= lmin_slep})")

    print("\n[2] Null-Cone Two-Slice Squeezed Quadratic Model (Eqs. 3.42c, 4.22, 4.26):")
    print("    H_1 = (w/2)(e^{2r} q^2 + e^{-2r} p^2), H_2 = (w/2)(e^{-2r} q^2 + e^{2r} p^2)")
    print("    Exact Hardy-Mehler critical threshold: w_crit(r) = ln(coth r)")
    for r in (0.0, 0.5, 1.0):
        w_crit = squeezed_critical_omega(r)
        crit_str = "inf (commuting)" if math.isinf(w_crit) else f"{w_crit:.5f}"
        print(f"\n    --- squeezing r = {r:.1f}, w_crit(r) = {crit_str} (L = 100, Fock N = 160) ---")
        print(f"    {'w':>5} | {'regime':>10} | {'Wigner':>9} | {'R(Xi=10)':>9} | {'R(Xi=20)':>9} | {'R(Xi=30)':>9} | {'lmin(Xi=30)':>11} | {'<0|U|0> exact':>13}")
        print("    " + "-" * 86)
        for w in (0.5, 1.0, 2.0, 3.0):
            w_cl = squeezed_classical_wigner(w, r, L)
            res = []
            lmin_last = 0.0
            for xi in (10.0, 20.0, 30.0):
                lmin, rval = squeezed_svd_spectrum(w, r, xi, L, N=160)
                res.append(rval)
                lmin_last = lmin
            ex_vac = squeezed_exact_vacuum_expectation(w, r)
            ex_str = "inf" if math.isinf(ex_vac) else f"{ex_vac:13.4f}"
            regime = "SUPERCRIT" if w >= w_crit else "subcrit"
            print(
                f"    {w:5.1f} | {regime:>10} | {w_cl:9.5f} | {res[0]:9.5f} | {res[1]:9.5f} | {res[2]:9.5f} | {lmin_last:11.3e} | {ex_str:>13}"
            )


if __name__ == "__main__":
    run_audit()
