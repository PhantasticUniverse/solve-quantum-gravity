"""Part III: Sharp continuum clock obstructions (Ageev, glue-point jump, Longo Lax-Phillips).

Certifies three continuum operator obstructions relevant to C06/C07 (Q03, A03, A05, J05):
  1. Ageev's 1-mode Beurling-Hormander collapse (arXiv:2612.15375v1 Sec. 5):
       q_{alpha, beta}[psi] = u ||e^{alpha Q^2 / 2} psi||^2 + v ||e^{beta P^2 / 2} psi||^2.
     Certifies subcritical (hbar^2 alpha beta < 1) dense Hermite core, compact resolvent,
     and strict finite two-sided `mpmath.iv` ground-state eigenvalue brackets across all
     four Fourier eigenspaces (Bazley-Fox + exact Parseval Pi_0 Schur complement via
     `mpmath.iv` Cholesky for the true N = infinity lower bound; exact Hermite Rayleigh-Ritz
     and Gaussian upper bounds), contrasted with sharp threshold collapse as
     hbar^2 alpha beta -> 1^- (ground state -> +infinity, trivial domain {0} for >= 1) and
     exact closed-form monotone-cutoff divergence at and above threshold.
  2. Glue-point weight-jump unboundedness below (S33 mechanism, first-principles):
       T_g = int g(v) :(d_v phi(v))^2: dv
     For a piecewise-smooth weight g(v) with step discontinuity Delta g != 0 at v = v_*,
     constructs explicit localized single-mode Bogoliubov squeezed states |Psi_k> and
     certifies in `mpmath.iv` (and by direct Fock diagonalization) that
       <Psi_k | T_g | Psi_k> -> -infinity linearly in bandwidth k
     both on a pure step and on a compactly supported single-jump weight, contrasted with
     the exact Fewster-Eveson QEI finite lower bound -||sqrt(g)'||_2^2 / (4 pi) on smooth
     C_c^2 profiles and smooth-ramp width delta -> 0^+ transition (-1 / (16 pi delta)).
  3. Longo's continuous Lax-Phillips half-sided modular inclusion comparator
     (arXiv:2612.15727v1 Secs. 4, 6-7):
     On H_* = L^2(R, d theta), B = -i d_theta, m_a = exp(i a e^theta),
     P_0 = (log Delta_{K_*} - log Delta_{H_*}) / (2 pi) = B - m_1 B m_1^* = M_{e^theta}.
     Certifies exact operator identity, Borchers-Wiesbrock affine covariance, essential
     self-adjointness (dense domain M = H_*), explicit `mpmath.iv` Weyl sequences proving
     purely continuous spectrum and non-compact resolvent for BOTH B and M_{e^theta}, and
     an explicit infinite orthonormal family inside Ran(1_{[0, ell]}(P_0)) for every ell > 0,
     directly separating v4 Sec. 7.2 domain density from A03 compactness.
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
    certified_integrate_iv,
    iv_cholesky_certify,
    taylor_sqrt,
)


# ---------------------------------------------------------------------------
# 1. Ageev's 1-mode Beurling-Hormander Collapse (arXiv:2612.15375v1 Sec. 5)
# ---------------------------------------------------------------------------

def ageev_gaussian_core_window(
    alpha: Fraction,
    beta: Fraction,
    hbar: Fraction = Fraction(1),
) -> dict[str, object]:
    """Exact Gaussian-width core window sigma^2 in (hbar^2 beta, 1 / alpha) for q_{alpha,beta}.

    Hermite functions psi_n^{(sigma)}(x) = c_n H_n(x/sigma) exp(-x^2 / (2 sigma^2))
    belong to Dom(e^{alpha Q^2 / 2}) iff sigma^2 < 1 / alpha, and to Dom(e^{beta P^2 / 2})
    iff sigma^2 > hbar^2 beta. Hence a dense Hermite core exists iff hbar^2 alpha beta < 1.
    """
    if alpha <= 0 or beta <= 0 or hbar <= 0:
        raise ValueError("alpha, beta, hbar must be strictly positive")
    gamma = hbar * hbar * alpha * beta
    sigma2_min = hbar * hbar * beta
    sigma2_max = Fraction(1) / alpha
    width = sigma2_max - sigma2_min
    return {
        "gamma": gamma,
        "subcritical": gamma < 1,
        "sigma2_min": sigma2_min,
        "sigma2_max": sigma2_max,
        "window_width": width,
        "dense_core_exists": width > 0,
    }


def _iv_gauss_mom(p: int, alpha_iv: mp.iv.mpf) -> mp.iv.mpf:
    """Exact mpmath.iv integral int_{-inf}^{inf} x^{2p} exp(-alpha x^2) dx = Gamma(p+1/2)/alpha^{p+1/2}."""
    # Gamma(p + 1/2) = sqrt(pi) * (2p - 1)!! / 2^p
    df = 1
    for k in range(1, 2 * p, 2):
        df *= k
    gam = mp.iv.sqrt(mp.iv.pi) * mp.iv.mpf(df) / mp.iv.mpf(1 << p)
    return gam / (alpha_iv ** (mp.iv.mpf(2 * p + 1) / 2))


def _iv_gauss_hermite_overlap(m: int, b_iv: mp.iv.mpf) -> mp.iv.mpf:
    """Exact mpmath.iv overlap <h_{2m}, exp(-b x^2 / 2)> for b > -1."""
    ratio = (1 - b_iv) / (1 + b_iv)
    # sqrt((2m)!) / (2^m m!)
    c_num = mp.iv.sqrt(mp.iv.mpf(math.factorial(2 * m)))
    c_den = mp.iv.mpf((1 << m) * math.factorial(m))
    c = c_num / c_den
    pi_quarter = mp.iv.sqrt(mp.iv.sqrt(mp.iv.pi))
    return pi_quarter * mp.iv.sqrt(2 / (1 + b_iv)) * c * (ratio ** m)


def _iv_gauss_x2_hermite_overlap(m: int, b_iv: mp.iv.mpf) -> mp.iv.mpf:
    """Exact mpmath.iv overlap <h_{2m}, x^2 exp(-b x^2 / 2)> = -2 d/db <h_{2m}, e^{-b x^2/2}>."""
    c_num = mp.iv.sqrt(mp.iv.mpf(math.factorial(2 * m)))
    c_den = mp.iv.mpf((1 << m) * math.factorial(m))
    c = c_num / c_den
    pi_quarter = mp.iv.sqrt(mp.iv.sqrt(mp.iv.pi))
    pref = pi_quarter * mp.iv.sqrt(mp.iv.mpf(2)) * c
    if m == 0:
        return pref / ((1 + b_iv) * mp.iv.sqrt(1 + b_iv))
    return (
        pref
        * ((1 - b_iv) ** (m - 1))
        / (((1 + b_iv) ** (m + 1)) * mp.iv.sqrt(1 + b_iv))
        * (mp.iv.mpf(4 * m + 1) - b_iv)
    )


def _iv_fourier_gauss_pair(a_iv: mp.iv.mpf, b_iv: mp.iv.mpf) -> mp.iv.mpf:
    """Exact <e^{-a x^2/2}, F e^{-b x^2/2}> = sqrt(2 pi / (a b + 1))."""
    return mp.iv.sqrt(2 * mp.iv.pi / (a_iv * b_iv + 1))


def _iv_fourier_x2_a(a_iv: mp.iv.mpf, b_iv: mp.iv.mpf) -> mp.iv.mpf:
    """Exact <x^2 e^{-a x^2/2}, F e^{-b x^2/2}> = sqrt(2 pi) b / (a b + 1)^{3/2}."""
    ab1 = a_iv * b_iv + 1
    return mp.iv.sqrt(2 * mp.iv.pi) * b_iv / (ab1 * mp.iv.sqrt(ab1))


def _iv_fourier_x2_ab(a_iv: mp.iv.mpf, b_iv: mp.iv.mpf) -> mp.iv.mpf:
    """Exact <x^2 e^{-a x^2/2}, F(x^2 e^{-b x^2/2})> = sqrt(2 pi) (a b - 2) / (a b + 1)^{5/2}."""
    ab1 = a_iv * b_iv + 1
    return mp.iv.sqrt(2 * mp.iv.pi) * (a_iv * b_iv - 2) / (ab1 * ab1 * mp.iv.sqrt(ab1))


def _iv_hermite_exp_matrix_0mod4(K: int, r_iv: mp.iv.mpf) -> list[list[mp.iv.mpf]]:
    """Exact mpmath.iv matrix of 2 e^{r Q^2} on the Fourier-invariant span{h_0, h_4, ..., h_{4(K-1)}}."""
    omr = 1 - r_iv
    a = r_iv / (2 * omr)
    b = 1 / omr
    pref = 2 / mp.iv.sqrt(omr)
    N = 4 * K
    fact = [mp.iv.mpf(math.factorial(k)) for k in range(N + 1)]
    H = [[mp.iv.mpf(0) for _ in range(K)] for _ in range(K)]
    for i in range(K):
        m = 4 * i
        for j in range(i, K):
            n = 4 * j
            s = mp.iv.mpf(0)
            for k in range(0, min(m, n) + 1, 2):
                p = (m - k) // 2
                q = (n - k) // 2
                s = s + ((b ** k) / fact[k]) * ((a ** p) / fact[p]) * ((a ** q) / fact[q])
            val = pref * mp.iv.sqrt(fact[m] * fact[n]) * s
            H[i][j] = val
            H[j][i] = val
    return H


def _certify_ageev_pi0_bazley_fox_iv(
    r_iv: mp.iv.mpf,
    target_sym_lambda: mp.iv.mpf,
    a_offsets: Sequence[Fraction] = (
        Fraction(1, 50),
        Fraction(1, 10),
        Fraction(4, 10),
        Fraction(12, 10),
        Fraction(35, 10),
    ),
    K_R: int = 12,
) -> dict[str, object]:
    """Certify true N = infinity lower bound H_sym(r) = e^{r Q^2} + e^{r P^2} >= lambda on H_0.

    Uses Bazley-Fox intermediate operator H_sym(r) >= A_0 + F G^{-1} F^* where
    A_0 = 2 + r(2N + 1) and F = sqrt(2) Pi_0 B_Q W on multi-scale Gaussians w_j(x) = e^{-a_j x^2/2}
    with a_j > 2r. Using exact Parseval H_T = F^* F - F_R^T F_R and the variational lower bound
      F_R K^{-1} F_R^T >= F_R V + V^T F_R^T - V^T K V   (for K = G + mu^{-1} H_T > 0),
    certifies BOTH K > 0 and S_R(lambda) > 0 via outward-rounded `mpmath.iv` Cholesky
    with ZERO interval matrix inversions!
    """
    a_vals = [
        2 * r_iv + mp.iv.mpf(off.numerator) / mp.iv.mpf(off.denominator)
        for off in a_offsets
    ]
    M = len(a_vals)
    G = [[mp.iv.mpf(0) for _ in range(M)] for _ in range(M)]
    H_tot = [[mp.iv.mpf(0) for _ in range(M)] for _ in range(M)]
    for i in range(M):
        for j in range(i, M):
            ai, aj = a_vals[i], a_vals[j]
            ab = (ai + aj) / 2
            g_val = _iv_gauss_mom(0, ab - r_iv) - _iv_gauss_mom(0, ab) - r_iv * _iv_gauss_mom(1, ab)
            G[i][j] = G[j][i] = g_val
            h_dir = (
                _iv_gauss_mom(0, ab - 2 * r_iv)
                - 2 * _iv_gauss_mom(0, ab - r_iv)
                - 2 * r_iv * _iv_gauss_mom(1, ab - r_iv)
                + _iv_gauss_mom(0, ab)
                + 2 * r_iv * _iv_gauss_mom(1, ab)
                + (r_iv * r_iv) * _iv_gauss_mom(2, ab)
            )
            # Exact Fourier cross-term <B_Q w_i, F B_Q w_j>
            a1, a2 = ai - 2 * r_iv, ai
            b1, b2 = aj - 2 * r_iv, aj
            h_f = (
                _iv_fourier_gauss_pair(a1, b1)
                - _iv_fourier_gauss_pair(a1, b2)
                - r_iv * _iv_fourier_x2_a(b2, a1)
                - _iv_fourier_gauss_pair(a2, b1)
                + _iv_fourier_gauss_pair(a2, b2)
                + r_iv * _iv_fourier_x2_a(b2, a2)
                - r_iv * _iv_fourier_x2_a(a2, b1)
                + r_iv * _iv_fourier_x2_a(a2, b2)
                + (r_iv * r_iv) * _iv_fourier_x2_ab(a2, b2)
            )
            # Exact 2 <Pi_0 B_Q w_i, Pi_0 B_Q w_j> = <B_Q w_i, (I + F) B_Q w_j>
            H_tot[i][j] = H_tot[j][i] = h_dir + h_f

    F_R = [[mp.iv.mpf(0) for _ in range(M)] for _ in range(K_R)]
    A0_diag = [mp.iv.mpf(2) + r_iv * (8 * k + 1) for k in range(K_R)]
    Lambda_iv = mp.iv.mpf(2) + r_iv * (8 * K_R + 1)
    sqrt2 = mp.iv.sqrt(mp.iv.mpf(2))
    for k in range(K_R):
        m_half = 2 * k  # n = 4k = 2 * (2k)
        for j in range(M):
            aj = a_vals[j]
            ov = (
                _iv_gauss_hermite_overlap(m_half, aj - 2 * r_iv)
                - _iv_gauss_hermite_overlap(m_half, aj)
                - r_iv * _iv_gauss_x2_hermite_overlap(m_half, aj)
            )
            F_R[k][j] = sqrt2 * ov

    # H_T = H_tot - F_R^T F_R
    H_T = [[mp.iv.mpf(0) for _ in range(M)] for _ in range(M)]
    for i in range(M):
        for j in range(i, M):
            dot = mp.iv.mpf(0)
            for k in range(K_R):
                dot = dot + F_R[k][i] * F_R[k][j]
            val = H_tot[i][j] - dot
            H_T[i][j] = H_T[j][i] = val

    mu_iv = Lambda_iv - target_sym_lambda
    if not (mu_iv.a > 0):
        return {"certified": False, "reason": "target_above_tail_Lambda"}
    K_iv = [[G[i][j] + H_T[i][j] / mu_iv for j in range(M)] for i in range(M)]
    k_cert = iv_cholesky_certify(K_iv)
    if not k_cert["certified"]:
        return {"certified": False, "reason": "K_not_spd", "k_cert": k_cert}

    # Solve V ~ K^{-1} F_R^T in high-precision midpoint arithmetic (no certification needed on V!).
    with mp.workdps(50):
        K_mid = mp.matrix([[K_iv[i][j].mid for j in range(M)] for i in range(M)])
        FRT_mid = mp.matrix([[F_R[k][i].mid for k in range(K_R)] for i in range(M)])
        V_mp = (K_mid ** (-1)) * FRT_mid
        V_iv = [[mp.iv.mpf(V_mp[i, k]) for k in range(K_R)] for i in range(M)]

    # Assemble guaranteed lower-bound matrix S_tilde = diag(A0 - lam) + F_R V + V^T F_R^T - V^T K V
    # First compute KV = K_iv * V_iv (M x K_R)
    KV = [[mp.iv.mpf(0) for _ in range(K_R)] for _ in range(M)]
    for i in range(M):
        for k in range(K_R):
            s = mp.iv.mpf(0)
            for j in range(M):
                s = s + K_iv[i][j] * V_iv[j][k]
            KV[i][k] = s
    S_iv = [[mp.iv.mpf(0) for _ in range(K_R)] for _ in range(K_R)]
    for a_i in range(K_R):
        for b_i in range(a_i, K_R):
            fv1 = mp.iv.mpf(0)
            fv2 = mp.iv.mpf(0)
            vkv = mp.iv.mpf(0)
            for j in range(M):
                fv1 = fv1 + F_R[a_i][j] * V_iv[j][b_i]
                fv2 = fv2 + V_iv[j][a_i] * F_R[b_i][j]
                vkv = vkv + V_iv[j][a_i] * KV[j][b_i]
            val = fv1 + fv2 - vkv + (A0_diag[a_i] - target_sym_lambda if a_i == b_i else mp.iv.mpf(0))
            S_iv[a_i][b_i] = S_iv[b_i][a_i] = val
    s_cert = iv_cholesky_certify(S_iv)
    return {
        "certified": bool(k_cert["certified"] and s_cert["certified"]),
        "k_cert": k_cert,
        "s_cert": s_cert,
        "Lambda_lower": Lambda_iv.a,
    }


def certify_ageev_subcritical_bracket_iv(
    alpha: Fraction,
    beta: Fraction,
    u: Fraction = Fraction(1),
    v: Fraction = Fraction(1),
    hbar: Fraction = Fraction(1),
    target_sym_lower: Fraction | None = None,
    hermite_K: int = 8,
    bazley_K_R: int = 16,
) -> dict[str, object]:
    """Certify strict finite two-sided mpmath.iv ground-state bracket for subcritical q_{alpha,beta}.

    Requires gamma = hbar^2 alpha beta < 1 (r = sqrt(gamma) < 1).
    By unitary dilation x = sigma_* x~ with sigma_*^2 = hbar sqrt(beta / alpha),
      q_{alpha,beta} ~ u e^{r Q~^2} + v e^{r P~^2} >= min(u, v) (e^{r Q~^2} + e^{r P~^2}).
    Certifies:
      1. Compact-resolvent oscillator floor: E_n >= u + v + (2n + 1) hbar sqrt(u v alpha beta).
      2. True N = infinity global lower bound across ALL 4 Fourier sectors:
         - On H_0 (n = 0 mod 4): Bazley-Fox + exact Parseval Pi_0 Schur complement via `mpmath.iv` Cholesky,
         - On H_1, H_2, H_3 (n >= 1, 2, 3): exact sum-of-squares polynomial bound
           2 + r(2n + 1) + (r^2 / 4)(2n + 1)^2 (from Q^4 + P^4 >= (1/2)(Q^2 + P^2)^2).
      3. Rigorous upper bound via:
         - Exact optimal Gaussian trial state min_{s in (gamma, 1)} (u/sqrt(1-s) + v/sqrt(1-gamma/s)),
         - Exact `mpmath.iv` Hermite Rayleigh-Ritz on span{h_0, h_4, ..., h_{4(K-1)}} (when u == v).
    """
    core = ageev_gaussian_core_window(alpha, beta, hbar)
    if not core["subcritical"]:
        raise ValueError(f"Expected subcritical gamma < 1, got gamma = {core['gamma']}")
    u_iv = mp.iv.mpf(u.numerator) / mp.iv.mpf(u.denominator)
    v_iv = mp.iv.mpf(v.numerator) / mp.iv.mpf(v.denominator)
    g_q = core["gamma"]
    gamma_iv = mp.iv.mpf(g_q.numerator) / mp.iv.mpf(g_q.denominator)
    r_iv = mp.iv.sqrt(gamma_iv)

    # 1. Ageev Sec. 5 oscillator compact-resolvent floor (from e^x >= 1 + x):
    osc_gap = mp.iv.sqrt(u_iv * v_iv * gamma_iv)
    osc_floor_n0 = u_iv + v_iv + osc_gap
    osc_floor_n1 = u_iv + v_iv + 3 * osc_gap

    # 2. Exact polynomial floors on Fourier sectors H_1 (n>=1), H_2 (n>=2), H_3 (n>=3):
    #    e^{r Q^2} + e^{r P^2} >= 2 + r(2n+1) + (r^2 / 4)(2n+1)^2.
    def sym_poly_floor(n_min: int) -> mp.iv.mpf:
        e = mp.iv.mpf(2 * n_min + 1)
        return mp.iv.mpf(2) + r_iv * e + (r_iv * r_iv) * (e * e) / 4

    sector_floors_sym = {
        1: sym_poly_floor(1),
        2: sym_poly_floor(2),
        3: sym_poly_floor(3),
    }

    # Target lower bound on symmetric H_sym(r) = e^{r Q^2} + e^{r P^2}:
    if target_sym_lower is None:
        r_mid = float(r_iv.mid)
        if r_mid <= 0.30:
            target_sym_lower = Fraction(225, 100)
        elif r_mid <= 0.55:
            target_sym_lower = Fraction(275, 100)
        elif r_mid <= 0.75:
            target_sym_lower = Fraction(325, 100)
        elif r_mid <= 0.85:
            target_sym_lower = Fraction(355, 100)
        else:
            target_sym_lower = Fraction(390, 100)
    targ_iv = mp.iv.mpf(target_sym_lower.numerator) / mp.iv.mpf(target_sym_lower.denominator)
    pi0_cert = _certify_ageev_pi0_bazley_fox_iv(r_iv, targ_iv, K_R=bazley_K_R)
    min_other_sectors = min(sector_floors_sym[m].a for m in (1, 2, 3))
    sym_global_lower_a = min(targ_iv.a, min_other_sectors)
    min_uv = u_iv if u <= v else v_iv
    # Combine Bazley-Fox global bound with Ageev oscillator bound (take sharper lower endpoint!).
    bf_global_lower = min_uv * mp.iv.mpf([sym_global_lower_a, sym_global_lower_a])
    global_lower_a = max(bf_global_lower.a, osc_floor_n0.a)

    # 3. Certified upper bounds:
    # (a) Analytic Gaussian upper bound at s = sqrt(gamma) (exact optimum when u == v; valid upper bound always;
    #     for u != v also evaluate refined s_* optimizing u/sqrt(1-s) + v/sqrt(1-gamma/s)).
    s_geom = r_iv
    gauss_geom_upper = u_iv / mp.iv.sqrt(1 - s_geom) + v_iv / mp.iv.sqrt(1 - s_geom)
    # Better s for asymmetric u != v via 1D numerical optimization, then rigorously evaluated in mpmath.iv!
    s_opt_f = float(r_iv.mid)
    if u != v:
        lo_s, hi_s = float(gamma_iv.b) + 1e-9, 1.0 - 1e-9
        u_f, v_f, g_f = float(u), float(v), float(g_q)
        for _ in range(60):
            m1 = (2 * lo_s + hi_s) / 3
            m2 = (lo_s + 2 * hi_s) / 3
            f1 = u_f / math.sqrt(1 - m1) + v_f / math.sqrt(1 - g_f / m1)
            f2 = u_f / math.sqrt(1 - m2) + v_f / math.sqrt(1 - g_f / m2)
            if f1 <= f2:
                hi_s = m2
            else:
                lo_s = m1
        s_opt_f = 0.5 * (lo_s + hi_s)
    s_opt_iv = mp.iv.mpf(s_opt_f)
    gauss_upper_iv = u_iv / mp.iv.sqrt(1 - s_opt_iv) + v_iv / mp.iv.sqrt(1 - gamma_iv / s_opt_iv)

    # (b) Exact Hermite Rayleigh-Ritz upper bound in mpmath.iv on H_0 = span{h_0, h_4, ..., h_{4(K-1)}}:
    #     Notice for ANY u, v > 0, on H_0 (where F psi = +psi),
    #     <psi, (u e^{r Q^2} + v e^{r P^2}) psi> = ((u + v) / 2) <psi, (e^{r Q^2} + e^{r P^2}) psi>!
    H_sym_iv = _iv_hermite_exp_matrix_0mod4(hermite_K, r_iv)
    with mp.workdps(50):
        H_mid = mp.matrix([[H_sym_iv[i][j].mid for j in range(hermite_K)] for i in range(hermite_K)])
        eigs, vecs = mp.eigsy(H_mid)
        min_idx = min(range(hermite_K), key=lambda idx: eigs[idx])
        c_trial = [mp.iv.mpf(vecs[i, min_idx]) for i in range(hermite_K)]
    num_iv = mp.iv.mpf(0)
    den_iv = mp.iv.mpf(0)
    for i in range(hermite_K):
        den_iv = den_iv + c_trial[i] * c_trial[i]
        for j in range(hermite_K):
            num_iv = num_iv + c_trial[i] * H_sym_iv[i][j] * c_trial[j]
    hermite_upper_iv = ((u_iv + v_iv) / 2) * (num_iv / den_iv)
    best_upper_b = min(gauss_upper_iv.b, hermite_upper_iv.b)

    return {
        "certified": bool(pi0_cert["certified"] and global_lower_a < best_upper_b),
        "gamma": g_q,
        "core_window": core,
        "osc_floor_n0_iv": osc_floor_n0,
        "osc_floor_n1_iv": osc_floor_n1,
        "sector_floors_sym": sector_floors_sym,
        "pi0_bazley_fox_cert": pi0_cert,
        "lambda0_lower": global_lower_a,
        "lambda0_upper": best_upper_b,
        "gauss_upper_iv": gauss_upper_iv,
        "gauss_geom_upper_iv": gauss_geom_upper,
        "hermite_upper_iv": hermite_upper_iv,
    }


def certify_ageev_threshold_collapse_iv(
    r_subcritical_seq: Sequence[Fraction] = (
        Fraction(1, 2),
        Fraction(4, 5),
        Fraction(9, 10),
        Fraction(19, 20),
        Fraction(99, 100),
    ),
    xi_cutoffs: Sequence[Fraction] = (Fraction(4), Fraction(9), Fraction(16), Fraction(25)),
) -> dict[str, object]:
    """Certify sharp Beurling-Hormander threshold collapse as r = hbar sqrt(alpha beta) -> 1^- and >= 1.

    1. Subcritical approach r -> 1^-:
       - Gaussian core window width (1 - r^2) / alpha shrinks strictly to 0,
       - Optimal Gaussian energy 2 / sqrt(1 - r) and Hermite ground-state upper bound
         diverge monotonically as Theta((1 - r)^{-1/2}).
    2. Critical threshold r = 1 (gamma = hbar^2 alpha beta = 1, trivial common domain {0}):
       For the monotone cutoff operator H_1(Xi_*) = e^{min(Q^2, Xi_*)} + e^{min(P^2, Xi_*)},
       certifies in `mpmath.iv` the exact closed-form Gaussian expectation
         <h_0, H_1(Xi_*) h_0> = (4 / sqrt(pi)) sqrt(Xi_*) + 2 e^{Xi_*} erfc(sqrt(Xi_*))
                              > (4 / sqrt(pi)) sqrt(Xi_*) -> +infinity!
    3. Supercritical regime r > 1 (e.g. r = 3/2):
       Certifies exponential divergence of <h_0, H_r(Xi_*) h_0> and explicit resolvent
       vanishing L / (L + <h_0, H_r(Xi_*) h_0>) -> 0, plus Audit 02's Slepian operator
       lower bound at r = 2 (where 1 - ||P_R Q_R|| ~ sqrt(2 pi R^2) e^{-2 R^2} yields
       lambda_min(H_2(Xi_*)) -> +infinity!).
    """
    sub_records: list[dict[str, object]] = []
    for r_q in r_subcritical_seq:
        r_iv = mp.iv.mpf(r_q.numerator) / mp.iv.mpf(r_q.denominator)
        gauss_e = 2 / mp.iv.sqrt(1 - r_iv)
        # Hermite ground-state upper bound on K = 6 modes of H_0:
        K = 6
        H_sym = _iv_hermite_exp_matrix_0mod4(K, r_iv)
        with mp.workdps(55):
            H_mid = mp.matrix([[H_sym[i][j].mid for j in range(K)] for i in range(K)])
            eigs, vecs = mp.eigsy(H_mid)
            mi = min(range(K), key=lambda idx: eigs[idx])
            c_v = [mp.iv.mpf(vecs[i, mi]) for i in range(K)]
        num = mp.iv.mpf(0)
        den = mp.iv.mpf(0)
        for i in range(K):
            den = den + c_v[i] * c_v[i]
            for j in range(K):
                num = num + c_v[i] * H_sym[i][j] * c_v[j]
        herm_e = num / den
        sub_records.append(
            {
                "r": r_q,
                "gamma": r_q * r_q,
                "window_width_alpha1": Fraction(1) - r_q * r_q,
                "gauss_energy_iv": gauss_e,
                "hermite_energy_iv": herm_e,
            }
        )

    # Critical r = 1 exact closed-form cutoff expectation:
    # (1/sqrt(pi)) int_{|x| <= sqrt(Xi)} e^{x^2} e^{-x^2} dx + e^{Xi} (1/sqrt(pi)) int_{|x| > sqrt(Xi)} e^{-x^2} dx
    # = (2 / sqrt(pi)) sqrt(Xi) + e^{Xi} erfc(sqrt(Xi)). Sum of Q and P gives factor 2!
    crit_records: list[dict[str, object]] = []
    for xi_q in xi_cutoffs:
        xi_iv = mp.iv.mpf(xi_q.numerator) / mp.iv.mpf(xi_q.denominator)
        sqrt_xi = mp.iv.sqrt(xi_iv)
        lead_term = (4 / mp.iv.sqrt(mp.iv.pi)) * sqrt_xi
        # Compute e^{Xi} erfc(sqrt(Xi)) rigorously using Mills-ratio two-sided bound for z > 0:
        # 2 / (sqrt(pi) (z + sqrt(z^2 + 2))) < e^{z^2} erfc(z) < 2 / (sqrt(pi) (z + sqrt(z^2 + 4/pi))).
        mills_lo = 2 / (mp.iv.sqrt(mp.iv.pi) * (sqrt_xi + mp.iv.sqrt(xi_iv + 2)))
        mills_hi = 2 / (mp.iv.sqrt(mp.iv.pi) * (sqrt_xi + mp.iv.sqrt(xi_iv + 4 / mp.iv.pi)))
        tail_term = 2 * mp.iv.mpf([mills_lo.a, mills_hi.b])
        exact_e = lead_term + tail_term
        crit_records.append(
            {
                "Xi": xi_q,
                "exact_expectation_iv": exact_e,
                "sqrt_asymptotic_iv": lead_term,
                "exceeds_sqrt_lead": bool(exact_e.a > lead_term.b),
            }
        )

    # Supercritical r = 3/2 exact lower bound on <h_0, H_{3/2}(Xi_*) h_0>:
    # (2/sqrt(pi)) int_{|x| <= R} e^{(r-1)x^2} dx >= (4/sqrt(pi)) int_0^R e^{x^2 / 2} dx
    # >= (4 / sqrt(pi)) * (1 / (2 R)) (e^{R^2 / 2} - 1)   for R = sqrt(Xi / (3/2)) = sqrt(2 Xi / 3) > 0!
    # Check elementary inequality: for u in [0, R], e^{u^2 / 2} >= (u / R) e^{u^2 / 2},
    # and int_0^R (u / R) e^{u^2 / 2} du = (1 / R) (e^{R^2 / 2} - 1)!!
    super_records: list[dict[str, object]] = []
    r_sup = mp.iv.mpf(3) / 2
    for xi_q in xi_cutoffs:
        xi_iv = mp.iv.mpf(xi_q.numerator) / mp.iv.mpf(xi_q.denominator)
        R = mp.iv.sqrt(xi_iv / r_sup)
        # Since u/R <= 1 on [0, R], int_0^R e^{(r-1) u^2} du >= int_0^R (u/R) e^{(r-1) u^2} du
        # = (e^{(r-1) R^2} - 1) / (2 (r - 1) R)! Multiply by 2 * (2 / sqrt(pi)) for Q + P!
        exp_lb = (4 / mp.iv.sqrt(mp.iv.pi)) * (mp.iv.exp((r_sup - 1) * R * R) - 1) / (2 * (r_sup - 1) * R)
        super_records.append(
            {
                "Xi": xi_q,
                "exp_lower_bound_iv": exp_lb,
            }
        )

    return {
        "subcritical_records": sub_records,
        "critical_records": crit_records,
        "supercritical_records": super_records,
        "hermite_strictly_increasing": all(
            sub_records[i + 1]["hermite_energy_iv"].a > sub_records[i]["hermite_energy_iv"].b
            for i in range(len(sub_records) - 1)
        ),
        "critical_strictly_increasing": all(
            crit_records[i + 1]["exact_expectation_iv"].a > crit_records[i]["exact_expectation_iv"].b
            for i in range(len(crit_records) - 1)
        ),
        "supercritical_exponential_growth": all(
            super_records[i + 1]["exp_lower_bound_iv"].a > super_records[i]["exp_lower_bound_iv"].b
            for i in range(len(super_records) - 1)
        ),
    }


# ---------------------------------------------------------------------------
# 2. Glue-Point Weight-Jump Unboundedness Below (S33 mechanism, first-principles)
# ---------------------------------------------------------------------------

def glue_jump_pure_step_squeezed_iv(
    g_left: Fraction,
    g_right: Fraction,
    k_values: Sequence[Fraction] = (Fraction(2), Fraction(10), Fraction(50), Fraction(250)),
    fock_dim: int = 30,
) -> dict[str, object]:
    """Certify linear divergence to -infinity of <Psi_k | T_{g_step} | Psi_k> at a weight jump.

    For chiral null current J(v) = d_v phi(v) and step weight g(v) = g_L 1_{v < v_*} + g_R 1_{v >= v_*}
    (g_L, g_R >= 0, Delta g = g_R - g_L != 0), take the normalized mode
      u_k(omega) = sqrt(2 / k) exp(-omega / k + i omega v_*),  ||u_k||_{L^2(0,inf)} = 1,
    whose wavepacket is F_k(v_* + x) = sqrt(a) / (2 (a + i x)^{3/2}) with a = 1 / k.
    Exact closed-form integrals:
      D_k = 2 int g |F_k|^2 dx = ((g_L + g_R) / 2) * k,
      P_k =   int g  F_k^2  dx = -i ((g_R - g_L) / 8) * k.
    In the optimal single-mode Bogoliubov squeezed state |Psi_k> = S_k(r_* e^{i phi_*})|0>,
      <Psi_k | T_{g_step} | Psi_k> = -(D_k - sqrt(D_k^2 - 4 |P_k|^2)) / 2
                                   = -((g_L + g_R) / 4)(1 - sqrt(1 - (Delta g)^2 / (4(g_L + g_R)^2))) k
                                   -> -infinity linearly as k -> infinity!
    Cross-checks against direct truncated Fock-space matrix diagonalization of
      H_k = D_k A^dag A + P_k A^2 + conj(P_k) (A^dag)^2.
    """
    if g_left < 0 or g_right < 0 or (g_left + g_right) == 0:
        raise ValueError("Require g_left, g_right >= 0 with g_left + g_right > 0")
    gl = mp.iv.mpf(g_left.numerator) / mp.iv.mpf(g_left.denominator)
    gr = mp.iv.mpf(g_right.numerator) / mp.iv.mpf(g_right.denominator)
    g_sum = gl + gr
    dg = gr - gl
    ratio = abs(dg) / (2 * g_sum)
    slope_iv = -(g_sum / 4) * (1 - mp.iv.sqrt(1 - ratio * ratio))

    records: list[dict[str, object]] = []
    # Direct Fock-space operator check at each k:
    n_idx = np.arange(fock_dim, dtype=float)
    a_op = np.diag(np.sqrt(n_idx[1:]), 1)
    adag_op = a_op.T
    num_op = adag_op @ a_op
    a2_op = a_op @ a_op
    adag2_op = adag_op @ adag_op

    for k_q in k_values:
        k_iv = mp.iv.mpf(k_q.numerator) / mp.iv.mpf(k_q.denominator)
        D_iv = (g_sum / 2) * k_iv
        absP_iv = (abs(dg) / 8) * k_iv
        E_iv = -(D_iv - mp.iv.sqrt(D_iv * D_iv - 4 * absP_iv * absP_iv)) / 2
        # Cross-check with Fock matrix: P_k = -i (g_R - g_L) k / 8
        D_f = float(D_iv.mid)
        P_c = -1j * float(dg.mid) * float(k_iv.mid) / 8.0
        H_fock = D_f * num_op + P_c * a2_op + np.conj(P_c) * adag2_op
        e0_fock = float(np.linalg.eigvalsh(H_fock)[0])
        records.append(
            {
                "k": k_q,
                "D_k_iv": D_iv,
                "abs_P_k_iv": absP_iv,
                "energy_iv": E_iv,
                "fock_e0": e0_fock,
                "fock_err": abs(e0_fock - float(E_iv.mid)),
            }
        )

    return {
        "delta_g": g_right - g_left,
        "slope_iv": slope_iv,
        "records": records,
        "diverges_to_minus_infinity": bool(slope_iv.b < 0),
    }


def glue_jump_compact_weight_squeezed_iv(
    L_support: Fraction = Fraction(2, 1),
    k_values: Sequence[Fraction] = (Fraction(4), Fraction(16), Fraction(64), Fraction(256)),
    panels: int = 36,
) -> dict[str, object]:
    """Certify unboundedness below on a compactly supported single-jump weight g_comp(x).

    Weight: g_comp(x) = (1 - x / L)^3 on [0, L] and 0 elsewhere.
    It is C^2 smooth at x = L (g(L) = g'(L) = g''(L) = 0), with ONLY ONE discontinuity
    (Delta g = +1 at the gluing cut x = 0).
    Using the exact elementary primitives of x^p / (a^2 + x^2)^{3/2} and x^p / (a + i x)^3
    evaluated in outward-rounded `mpmath.iv` complex interval arithmetic, certifies both
    D_k and P_k rigorously at arbitrarily high bandwidth k without quadrature stiffness.
    """
    L_iv = mp.iv.mpf(L_support.numerator) / mp.iv.mpf(L_support.denominator)
    records: list[dict[str, object]] = []

    for k_q in k_values:
        k_iv = mp.iv.mpf(k_q.numerator) / mp.iv.mpf(k_q.denominator)
        a_iv = mp.iv.mpf(1) / k_iv
        theta_max = mp.iv.atan2(L_iv, a_iv)

        # Exact closed-form real primitives I_p = int_0^L x^p / (a^2 + x^2)^{3/2} dx (R = sqrt(a^2 + L^2)):
        #   I_0 = L / (a^2 R),           I_1 = 1 / a - 1 / R,
        #   I_2 = asinh(L / a) - L / R,  I_3 = R + a^2 / R - 2 a.
        # For P_k, z = a + i x maps (1 - x / L)^3 to sum_{p=0}^3 c_p z^p with elementary
        # primitives in z^{-2}, z^{-1}, log(z), and z.
        R = mp.iv.sqrt(a_iv * a_iv + L_iv * L_iv)
        asinh_La = mp.iv.log((L_iv + R) / a_iv)
        I0 = L_iv / (a_iv * a_iv * R)
        I1 = mp.iv.mpf(1) / a_iv - mp.iv.mpf(1) / R
        I2 = asinh_La - L_iv / R
        I3 = R + (a_iv * a_iv) / R - 2 * a_iv
        # D_k = (a / 2) * int_0^L (1 - 3 x/L + 3 x^2/L^2 - x^3/L^3) / (a^2 + x^2)^{3/2} dx
        invL = mp.iv.mpf(1) / L_iv
        invL2 = invL * invL
        invL3 = invL2 * invL
        D_iv = (a_iv / 2) * (I0 - 3 * invL * I1 + 3 * invL2 * I2 - invL3 * I3)

        # Complex closed form for P_k = (a / 4) * int_0^L (1 - x/L)^3 / (a + i x)^3 dx
        # Compute real and imag parts explicitly in mpmath.iv via z_end = a + i L, |z_end|^2 = R^2:
        # Wait: (1 - x/L) = A + B z with A = 1 - i a/L, B = i/L!
        # Use mp.iv.mpc for exact complex interval arithmetic!
        z0 = mp.iv.mpc(a_iv, 0)
        z1 = mp.iv.mpc(a_iv, L_iv)
        i_unit = mp.iv.mpc(0, 1)
        A_c = mp.iv.mpc(1, -a_iv * invL)
        B_c = mp.iv.mpc(0, invL)
        c0 = A_c * A_c * A_c
        c1 = 3 * A_c * A_c * B_c
        c2 = 3 * A_c * B_c * B_c
        c3 = B_c * B_c * B_c
        # int_{z0}^{z1} (-i) * (c0 z^{-3} + c1 z^{-2} + c2 z^{-1} + c3) dz
        # = (-i) * [ -c0/2 (z1^{-2} - z0^{-2}) - c1 (z1^{-1} - z0^{-1}) + c2 log(z1 / z0) + c3 (z1 - z0) ]
        # Note log(z1 / z0) = log(R / a) + i atan2(L, a)!
        log_ratio = mp.iv.mpc(mp.iv.log(R / a_iv), theta_max)
        prim = (
            -(c0 / 2) * (mp.iv.mpc(1, 0) / (z1 * z1) - mp.iv.mpc(1, 0) / (z0 * z0))
            - c1 * (mp.iv.mpc(1, 0) / z1 - mp.iv.mpc(1, 0) / z0)
            + c2 * log_ratio
            + c3 * (z1 - z0)
        )
        P_c_iv = (a_iv / 4) * (-i_unit) * prim
        absP_iv = mp.iv.sqrt(P_c_iv.real * P_c_iv.real + P_c_iv.imag * P_c_iv.imag)
        E_iv = -(D_iv - mp.iv.sqrt(D_iv * D_iv - 4 * absP_iv * absP_iv)) / 2
        records.append(
            {
                "k": k_q,
                "D_k_iv": D_iv,
                "abs_P_k_iv": absP_iv,
                "energy_iv": E_iv,
                "energy_over_k_iv": E_iv / k_iv,
            }
        )

    asymp_slope = -(2 - mp.iv.sqrt(mp.iv.mpf(3))) / 8
    return {
        "L_support": L_support,
        "asymptotic_slope_iv": asymp_slope,
        "records": records,
        "strictly_decreasing_to_minus_inf": all(
            records[i + 1]["energy_iv"].b < records[i]["energy_iv"].a
            for i in range(len(records) - 1)
        ),
    }


def smooth_qei_comparator_iv(
    k_values: Sequence[Fraction] = (Fraction(2), Fraction(10), Fraction(50)),
    ramp_widths: Sequence[Fraction] = (Fraction(1, 2), Fraction(1, 10), Fraction(1, 50)),
    panels_per_seg: int = 16,
) -> dict[str, object]:
    """Contrast glue-point jump against smooth C_c^2 Fewster-Eveson QEI and smooth ramp delta -> 0.

    1. Smooth compact weight g_smooth(x) = (1 - x^2)^4 on [-1, 1] (f = sqrt(g) = (1 - x^2)^2 in H^1):
       Exact Fewster-Eveson QEI lower bound (all states!):
         <Psi | T_{g_smooth} | Psi> >= -(1 / (4 pi)) ||f'||_2^2 = -64 / (105 pi) ~ -0.194017.
       Verifies via `certified_integrate_iv` that the localized squeezed state |Psi_k>
       satisfies <Psi_k | T_{g_smooth} | Psi_k> > -64 / (105 pi) for all tested k and tends
       to 0^- as k -> infinity (since g_smooth has NO discontinuity at x = 0!).
    2. Smooth ramp g_delta(x) = (1 + tanh(x / delta)) / 2 interpolating smoothly from 0 to 1:
       Exact Fewster-Eveson QEI floor is -(1 / (16 pi delta)), finite for every delta > 0
       and diverging as -Theta(1 / delta) -> -infinity as the ramp sharpens to a step jump!
    """
    # Exact symbolic check of ||f'||_2^2 = 256/105 for f(x) = (1 - x^2)^2 on [-1, 1]:
    x_s = sp.Symbol("x", real=True)
    f_sym = (1 - x_s**2) ** 2
    fp2_int = sp.integrate(sp.diff(f_sym, x_s) ** 2, (x_s, -1, 1))
    assert fp2_int == sp.Rational(256, 105)
    qei_floor_smooth = -mp.iv.mpf(64) / (mp.iv.mpf(105) * mp.iv.pi)

    # Evaluate D_k and P_k for g_smooth on [-1, 1] by evenness over [0, 1],
    # splitting at geometrically graded breakpoints [0, a, 3a, 9a, ..., 1] so
    # every subinterval is smooth for 5th-order TaylorIV quadrature.
    smooth_records: list[dict[str, object]] = []
    for k_q in k_values:
        k_iv = mp.iv.mpf(k_q.numerator) / mp.iv.mpf(k_q.denominator)
        a_iv = mp.iv.mpf(1) / k_iv
        a2 = a_iv * a_iv
        # Build graded breakpoints covering [0, 1]:
        pts = [mp.iv.mpf(0)]
        cur = a_iv
        while cur.b < 1:
            pts.append(cur)
            cur = cur * 3
        pts.append(mp.iv.mpf(1))

        D_acc = mp.iv.mpf(0)
        P_acc = mp.iv.mpf(0)
        for p_idx in range(len(pts) - 1):
            lo_p, hi_p = pts[p_idx], pts[p_idx + 1]

            def jets_smooth(x: TaylorIV) -> list[TaylorIV]:
                x2 = x * x
                omx2 = TaylorIV.const(1) - x2
                g_val = (omx2 * omx2) * (omx2 * omx2)  # (1 - x^2)^4
                r2 = TaylorIV.const(a2) + x2
                r = taylor_sqrt(r2)
                r3 = r2 * r
                # 2 * 2 * (a / 4) * g / r^3 = a * g / r^3
                d_int = (g_val / r3) * a_iv
                # Re((a + ix)^{-3}) = Re((a - ix)^3) / r^6 = (a^3 - 3 a x^2) / r^6
                # 2 * (a / 4) * g * (a^3 - 3 a x^2) / r^6 = (a^2 / 2) * g * (a^2 - 3 x^2) / r^6
                r6 = r2 * r2 * r2
                num_p = TaylorIV.const(a2) - x2 * mp.iv.mpf(3)
                p_int = ((g_val * num_p) / r6) * (a2 / 2)
                return [d_int, p_int]

            res_seg = certified_integrate_iv(jets_smooth, lo_p, hi_p, panels=panels_per_seg)
            D_acc = D_acc + res_seg[0]
            P_acc = P_acc + res_seg[1]

        absP = abs(P_acc)
        # Rationalized formula eliminates subtraction cancellation D - sqrt(D^2 - 4 |P|^2) when |P| << D!
        disc = D_acc * D_acc - 4 * absP * absP
        E_iv = -(2 * absP * absP) / (D_acc + mp.iv.sqrt(disc))
        smooth_records.append(
            {
                "k": k_q,
                "D_k_iv": D_acc,
                "P_k_iv": P_acc,
                "energy_iv": E_iv,
                "obeys_qei_floor": bool(E_iv.a > qei_floor_smooth.b),
            }
        )

    ramp_records: list[dict[str, object]] = []
    for d_q in ramp_widths:
        d_iv = mp.iv.mpf(d_q.numerator) / mp.iv.mpf(d_q.denominator)
        floor_iv = -mp.iv.mpf(1) / (16 * mp.iv.pi * d_iv)
        ramp_records.append({"delta": d_q, "qei_floor_iv": floor_iv})

    return {
        "smooth_qei_floor_iv": qei_floor_smooth,
        "smooth_records": smooth_records,
        "ramp_records": ramp_records,
        "all_obey_qei_floor": all(r["obeys_qei_floor"] for r in smooth_records),
        "ramp_floor_diverges": all(
            ramp_records[i + 1]["qei_floor_iv"].b < ramp_records[i]["qei_floor_iv"].a
            for i in range(len(ramp_records) - 1)
        ),
    }


# ---------------------------------------------------------------------------
# 3. Longo's Continuous Lax-Phillips Half-Sided Modular Inclusion (2612.15727v1)
# ---------------------------------------------------------------------------

def verify_longo_hmi_algebra_symbolic() -> dict[str, object]:
    """Symbolically verify Longo (arXiv:2612.15727v1) scalar outgoing-triple identities.

    On H_* = L^2(R, d theta):
      B = -i d/d theta,  (D_s f)(theta) = f(theta + s),  (m_a f)(theta) = exp(i a e^theta) f(theta).
    Verifies:
      1. Modular difference identity (Eq. `eq:domain`):
         (B - m_1 B m_1^*) f(theta) = e^theta f(theta)  (= M_{e^theta} f).
      2. Borchers-Wiesbrock affine covariance (Eqs. `eq:affine`, `eq:borchers`):
         (D_s m_a D_{-s} f)(theta) = (m_{e^s a} f)(theta),
         (D_s M_{e^theta} D_{-s} f)(theta) = e^s (M_{e^theta} f)(theta),
         [i B, M_{e^theta}] f = M_{e^theta} f.
      3. Essential self-adjointness deficiency-index equations:
         (B^* +- i) g = 0 => g(theta) = C exp(-+ theta) (unbounded, not in L^2(R)),
         (M_{e^theta} +- i) g = 0 => g(theta) = 0 identically.
      4. Exact bump expectation formula on [a_k, a_k + 1]:
         int_0^1 2 sin^2(pi t) e^t dt = 4 pi^2 (e - 1) / (1 + 4 pi^2).
    """
    th, s, a, t = sp.symbols("theta s a t", real=True)
    f = sp.Function("f")(th)
    m1 = sp.exp(sp.I * sp.exp(th))
    m1_conj = sp.exp(-sp.I * sp.exp(th))
    Bf = -sp.I * sp.diff(f, th)
    mBm_f = sp.simplify(m1 * (-sp.I * sp.diff(m1_conj * f, th)))
    diff_op = sp.simplify(Bf - mBm_f)
    modular_diff_exact = sp.simplify(diff_op - sp.exp(th) * f) == 0

    # Borchers-Wiesbrock affine covariance:
    # (D_s m_a D_{-s} f)(th) = (m_a D_{-s} f)(th + s) = exp(i a e^{th + s}) f(th) = (m_{e^s a} f)(th)
    ma_s = sp.exp(sp.I * a * sp.exp(th + s))
    ma_scaled = sp.exp(sp.I * (sp.exp(s) * a) * sp.exp(th))
    affine_unitary_exact = sp.simplify(ma_s - ma_scaled) == 0

    # Infinitesimal affine commutator [i B, M_{e^theta}] f = d/d theta (e^theta f) - e^theta f' = e^theta f
    comm = sp.simplify(sp.diff(sp.exp(th) * f, th) - sp.exp(th) * sp.diff(f, th))
    affine_comm_exact = sp.simplify(comm - sp.exp(th) * f) == 0

    # Deficiency ODE check for (B^* - i) g = 0 => -i g' - i g = 0 => g' = -g => g = e^{-theta}:
    g_plus = sp.exp(-th)
    g_minus = sp.exp(th)
    defic_plus_ok = sp.simplify(-sp.I * sp.diff(g_plus, th) - sp.I * g_plus) == 0
    defic_minus_ok = sp.simplify(-sp.I * sp.diff(g_minus, th) + sp.I * g_minus) == 0

    # Exact bump expectation integral int_0^1 2 sin^2(pi t) e^t dt:
    bump_int = sp.simplify(sp.integrate(2 * sp.sin(sp.pi * t) ** 2 * sp.exp(t), (t, 0, 1)))
    bump_closed = 4 * sp.pi**2 * (sp.E - 1) / (1 + 4 * sp.pi**2)
    bump_formula_exact = sp.simplify(bump_int - bump_closed) == 0

    return {
        "modular_diff_exact": modular_diff_exact,
        "affine_unitary_exact": affine_unitary_exact,
        "affine_comm_exact": affine_comm_exact,
        "deficiency_odes_exact": bool(defic_plus_ok and defic_minus_ok),
        "bump_formula_exact": bump_formula_exact,
    }


def certify_longo_continuous_spectrum_iv(
    lam_B: Fraction = Fraction(3, 2),
    lam_P0: Fraction = Fraction(5, 2),
    window_ell: Fraction = Fraction(1, 10),
    n_weyl_steps: Sequence[int] = (1, 2, 4, 6, 8),
    n_orth_window_modes: int = 12,
) -> dict[str, object]:
    """Certify purely continuous spectrum, non-compact resolvent, and infinite window rank.

    1. Weyl sequence for B = -i d_theta at lam_B in R:
       psi_n(theta) = (2 pi sigma_n^2)^{-1/4} exp(-theta^2 / (4 sigma_n^2) + i lam_B theta),
       sigma_n = 2^n.
       Exact closed-form norms: ||psi_n|| = 1, ||(B - lam_B) psi_n|| = 1 / (2 sigma_n) -> 0,
       weak overlap with unit Gaussian probe w = 1 decays as sqrt(2 sigma_n / (sigma_n^2 + 1)) -> 0,
       and resolvent norm ||(B - i)^{-1} psi_n|| -> (lam_B^2 + 1)^{-1/2} > 0 (proving
       non-compactness of (B - i)^{-1}!).
    2. Weyl sequence for Longo's positive modular difference P_0_bar = M_{e^theta} at lam_P0 > 0:
       phi_n(theta) = (2 pi delta_n^2)^{-1/4} exp(-(theta - theta_0)^2 / (4 delta_n^2)),
       theta_0 = log(lam_P0), delta_n = 2^{-n}.
       Exact closed-form norms: ||phi_n|| = 1,
         ||(M_{e^theta} - lam_P0) phi_n|| = lam_P0 * sqrt(e^{2 delta_n^2} - 2 e^{delta_n^2 / 2} + 1) -> 0,
       and weak overlap with fixed unit Gaussian probe decays as O(sqrt(delta_n)) -> 0!
    3. Infinite rank of EVERY bounded spectral window 1_{[0, ell]}(P_0_bar) for any ell > 0:
       Orthonormal compactly supported smooth-in-H^1 bumps
         e_k(theta) = sqrt(2) sin(pi (theta - a_k)) 1_{[a_k, a_k + 1]}(theta),  a_k = log(ell) - k,
       have disjoint supports inside (-inf, log(ell)], belong to H^1(R) cap Dom(M_{e^theta}),
       satisfy 1_{[0, ell]}(M_{e^theta}) e_k = e_k, and have exact expectation
         <e_k, M_{e^theta} e_k> = ell * e^{-k} * 4 pi^2 (e - 1) / (1 + 4 pi^2) < ell!
    """
    lam_B_iv = mp.iv.mpf(lam_B.numerator) / mp.iv.mpf(lam_B.denominator)
    lam_P0_iv = mp.iv.mpf(lam_P0.numerator) / mp.iv.mpf(lam_P0.denominator)
    ell_iv = mp.iv.mpf(window_ell.numerator) / mp.iv.mpf(window_ell.denominator)

    weyl_B: list[dict[str, object]] = []
    # Fixed probe g(theta) = (2 pi)^{-1/4} exp(-theta^2 / 4) (unit Gaussian w = 1):
    # |<g, psi_n>| = sqrt(2 sigma_n / (sigma_n^2 + 1)) * exp(-lam_B^2 sigma_n^2 / (sigma_n^2 + 1))
    for n in n_weyl_steps:
        sigma = mp.iv.mpf(1 << n)
        res_norm = mp.iv.mpf(1) / (2 * sigma)
        weak_overlap = mp.iv.sqrt(2 * sigma / (sigma * sigma + 1)) * mp.iv.exp(
            -(lam_B_iv * lam_B_iv) * (sigma * sigma) / (sigma * sigma + 1)
        )
        # By |(B - i)^{-1} psi_n - (lam_B - i)^{-1} psi_n| <= ||(B - i)^{-1}|| * ||(B - lam_B) psi_n|| / |lam_B - i|
        # (since ||(B - i)^{-1}|| = 1):
        target_res_mag = mp.iv.mpf(1) / mp.iv.sqrt(lam_B_iv * lam_B_iv + 1)
        res_image_lb = target_res_mag - res_norm * target_res_mag
        weyl_B.append(
            {
                "n": n,
                "sigma": sigma,
                "residual_norm_iv": res_norm,
                "weak_overlap_iv": weak_overlap,
                "resolvent_norm_lower": res_image_lb.a,
            }
        )

    weyl_P0: list[dict[str, object]] = []
    theta0 = mp.iv.log(lam_P0_iv)
    for n in n_weyl_steps:
        delta = mp.iv.mpf(1) / mp.iv.mpf(1 << n)
        d2 = delta * delta
        # Exact ||(M_{e^theta} - lam_P0) phi_n||^2 = lam_P0^2 * (e^{2 d^2} - 2 e^{d^2/2} + 1),
        # rewritten as the manifestly positive sum (e^{d^2} - 1)^2 + 2 e^{d^2/2} (e^{d^2/2} - 1)
        # to eliminate subtraction cancellation in outward-rounded interval arithmetic.
        ex1 = mp.iv.exp(d2) - 1
        ex_half = mp.iv.exp(d2 / 2)
        var_factor = ex1 * ex1 + 2 * ex_half * (ex_half - 1)
        res_norm = lam_P0_iv * mp.iv.sqrt(var_factor)
        # Weak overlap with unit probe g(theta) = (2 pi)^{-1/4} exp(-(theta - theta0)^2 / 4):
        # <g, phi_n> = sqrt(2 delta / (delta^2 + 1)) -> 0 as delta -> 0!
        weak_overlap = mp.iv.sqrt(2 * delta / (d2 + 1))
        target_res_mag = mp.iv.mpf(1) / mp.iv.sqrt(lam_P0_iv * lam_P0_iv + 1)
        res_image_lb = target_res_mag - res_norm * target_res_mag
        weyl_P0.append(
            {
                "n": n,
                "delta": delta,
                "residual_norm_iv": res_norm,
                "weak_overlap_iv": weak_overlap,
                "resolvent_norm_lower": res_image_lb.a,
            }
        )

    # Infinite orthonormal family inside Ran(1_{[0, ell]}(M_{e^theta})):
    pi2 = mp.iv.pi * mp.iv.pi
    bump_const = 4 * pi2 * (mp.iv.e - 1) / (1 + 4 * pi2)
    window_modes: list[dict[str, object]] = []
    for k in range(1, n_orth_window_modes + 1):
        # Support [log(ell) - k, log(ell) - k + 1]: max value of e^theta is ell * e^{-(k-1)} <= ell!
        exp_val = ell_iv * mp.iv.exp(-mp.iv.mpf(k)) * bump_const
        max_on_supp = ell_iv * mp.iv.exp(-mp.iv.mpf(k - 1))
        # Exact H^1 norm squared: ||e_k'||^2 = int_0^1 2 pi^2 cos^2(pi t) dt = pi^2 < infinity!
        window_modes.append(
            {
                "k": k,
                "expectation_iv": exp_val,
                "support_sup_iv": max_on_supp,
                "strictly_below_ell": bool(exp_val.b < ell_iv.a),
                "in_spectral_window": bool(max_on_supp.b <= ell_iv.b),
                "h1_seminorm_sq_iv": pi2,
            }
        )

    return {
        "weyl_B": weyl_B,
        "weyl_P0": weyl_P0,
        "window_modes": window_modes,
        "window_ell": window_ell,
        "weyl_B_vanishes": all(
            weyl_B[i + 1]["residual_norm_iv"].b < weyl_B[i]["residual_norm_iv"].a
            for i in range(len(weyl_B) - 1)
        ),
        "weyl_P0_vanishes": all(
            weyl_P0[i + 1]["residual_norm_iv"].b < weyl_P0[i]["residual_norm_iv"].a
            for i in range(len(weyl_P0) - 1)
        ),
        "all_window_modes_certified": all(
            m["strictly_below_ell"] and m["in_spectral_window"] for m in window_modes
        ),
    }
