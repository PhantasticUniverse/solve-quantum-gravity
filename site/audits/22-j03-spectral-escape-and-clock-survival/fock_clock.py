"""Audit 22 (J03), Part I.C: multi-mode Gaussian / Fock clocks, the summability phase boundary, and the
composition with Audit 17 (Wallis weights) and Audit 19 (separable Gaussian, v2 fn. 18 vs Sec. 5.2 limit split).

Two clock families on the Fock space over modes k = 1, 2, ... with reference vacuum Omega_0:
  (A) multiplication clock X_N = sum_{k<=N} a_k g_k^2 (g_k the vacuum-normalised field quadratures; Audit 19's
      fullspace.damped_shear has a_k = t k^2 v_k with v_k = 1/(2 s_b k));
  (B) squeezed-number clock T_N = sum_{k<=N} omega_k S_k n_k S_k^dagger, kernel xi_k = S(r_k)|0> per mode.
Per-mode defect Delta_k = 1 - |<0|xi_k>|^2 = 1 - sech r_k.
"""

from __future__ import annotations

import math
from fractions import Fraction

import mpmath as mp
import numpy as np
import sympy as sp


def wallis(m: int) -> Fraction:
    """b_m = (2m)!/(4^m (m!)^2) (Audit 17 Wallis.lean: wallis_weight_factorial)."""
    return Fraction(math.factorial(2 * m), 4**m * math.factorial(m) ** 2)


def squeezed_number_law(r: float, m_max: int) -> np.ndarray:
    """P(n = 2m) for the reference vacuum in the squeezed number basis S(r)|n>:
    sech r * b_m * tanh(r)^{2m}; odd n have probability zero."""
    t2 = math.tanh(r) ** 2
    return np.array([float(wallis(m)) * t2**m / math.cosh(r) for m in range(m_max + 1)])


def squeezed_vacuum_fock(r: float, nmax: int) -> np.ndarray:
    """Independent construction: S(r)|0> = exp(r (a^2 - a^dag^2)/2)|0> in a truncated Fock space, via the
    eigendecomposition of the Hermitian matrix i (a^2 - a^dag^2)/2 (real antisymmetric generator)."""
    a = np.diag(np.sqrt(np.arange(1, nmax)), 1)
    gen = 0.5 * (a @ a - a.T @ a.T)
    w, u = np.linalg.eigh(1j * gen)
    s = (u * np.exp(-1j * r * w)) @ u.conj().T
    return np.real_if_close(s[:, 0], tol=1e6)


def survival_amplitude(rs) -> float:
    """||P_N Omega_0||^2 = prod_k sech r_k for thresholds below the first excitation of every mode."""
    return float(np.prod([1 / math.cosh(r) for r in rs]))


def survival_probability(rs, omegas, ell: int) -> float:
    """||1_[0, l](T_N) Omega_0||^2 = P(sum_k omega_k n_k <= l), n_k independent with the Wallis law (integer omegas),
    by exact dynamic programming on the total reading."""
    dist = np.zeros(ell + 1)
    dist[0] = 1.0
    for r, om in zip(rs, omegas):
        law = squeezed_number_law(r, ell // 2 + 1)
        new = np.zeros(ell + 1)
        for m, p in enumerate(law):
            shift = 2 * m * om
            if shift > ell:
                break
            new[shift:] += p * dist[: ell + 1 - shift]
        dist = new
    return float(dist.sum())


def excited_count_tail(deltas, k_max: int) -> float:
    """P(at most k_max modes leave their squeezed ground state) for independent excitation probabilities Delta_k:
    an upper bound for ||P_N^(l) phi||^2 / ||phi||^2 on vacuum tails when every excitation costs > l / (k_max + 1)."""
    dist = np.zeros(k_max + 2)
    dist[0] = 1.0
    for d in deltas:
        new = dist * (1 - d)
        new[1:] += dist[:-1] * d
        new[-1] += dist[-1] * d  # absorb overflow into the last bin
        dist = new
    return float(dist[: k_max + 1].sum())


# ---------------------------------------------------------------------------
# Audit 19 composition: Laplace weights and the normalised low-focusing filter
# ---------------------------------------------------------------------------


def audit19_laplace(n_cut: int, t, s_b=1):
    """Z_N(t) = E exp(-t X_N) = prod_{k<=N} (1 + 2 t k^2 v_k)^{-1/2}, v_k = 1/(2 s_b k) (Audit 19 fullspace.py), exact."""
    t, s_b = sp.nsimplify(t), sp.nsimplify(s_b)
    return sp.Mul(*[(1 + 2 * t * k**2 / (2 * s_b * k)) ** sp.Rational(-1, 2) for k in range(1, n_cut + 1)])


def filtered_fidelity(weights) -> float:
    """|<Omega_0, chi_N>|^2 for the normalised filter chi_N = e^{-X_N/2} Omega_0 / ||.||, X_N = sum a_k g_k^2 with
    a_k = weights: prod_k sqrt(1 + 2 a_k)/(1 + a_k)  (= Z(1/2)^2 / Z(1) with Z(t) = prod (1 + 2 t a_k)^{-1/2})."""
    return float(np.prod([math.sqrt(1 + 2 * a) / (1 + a) for a in weights]))


def laplace_weight(weights, t: float = 1.0) -> float:
    return float(np.prod([(1 + 2 * t * a) ** -0.5 for a in weights]))


def squeeze_of_filter(a: float) -> float:
    """r with e^{2r} = 1 + 2a: the filtered Gaussian has variance v/(1 + 2a), i.e. it is S(r)|0>."""
    return 0.5 * math.log(1 + 2 * a)


def gaussian_fidelity_quadrature(var_a: float, var_b: float) -> float:
    """|int psi_a psi_b|^2 for real centred Gaussian wavefunctions with position variances var_a, var_b (mpmath quad)."""
    mp.mp.dps = 30

    def psi(var, x):
        return (2 * mp.pi * var) ** mp.mpf(-0.25) * mp.e ** (-x**2 / (4 * var))

    val = mp.quad(lambda x: psi(var_a, x) * psi(var_b, x), [-mp.inf, 0, mp.inf])
    return float(val) ** 2


def low_focusing_mass(weights, x: float) -> float:
    """Upper bound e^{x} E e^{-X_N} on P(X_N <= x) (Mogni Sec. 3.1 / Audit 19)."""
    return math.exp(x) * laplace_weight(weights, 1.0)
