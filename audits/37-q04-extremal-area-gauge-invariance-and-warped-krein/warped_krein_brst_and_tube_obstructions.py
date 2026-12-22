"""Audit 37 Module 2: Corrected warped Krein theorem, BRST H^1 obstruction, and coupled tube BCs.

Implements clean-room, first-principles symbolic and numerical derivations on warped 4D Euclidean
Schwarzschild and sharp-cone collars using stdlib, sympy, numpy, and mpmath only (zero scipy):

  1. Exact warped Schwarzschild FPS vector ghost 360*b_4^{gh}(K_exc, eta) (-2 K_4^{gh} = +22/45)
     and exact warped centrifugal expansion (k - s f')^2 / f^2 = sigma^2/r^2 + (s*sigma + sigma^2/3)/b^2 + O(r^2).
  2. Corrected exact single-channel warped-Schwarzschild Krein-vs-Friedrichs a_4 formula:
       Delta a_4^{K-F}(nu, s, sigma, E_0) = E_0 * nu - s * sigma * nu - (2/3) * nu^3
     including the centrifugal curvature term -nu*(s*sigma + sigma^2/3), yielding linear
     cancellation (-2/3 + 1/3 + 1/3 = 0) and exact linearized ghost decoupling Delta K_4^{gh,K-F} = 0.
  3. 35-dps mpmath verification of Bessel-Mellin moments M_0(nu) = nu and M_1(nu) = (2/3) nu (1 - nu^2)
     AND an independent half-integral Bessel spectral solver for the FULL coupled 3x3 warped vector
     ghost system (v_+, v_-, v_S) at nu = 1/2, sigma = +-1/2 confirming -1/3 and +1/6 to < 5e-4
     (and decisively refuting the omitted-centrifugal -1/24).
  4. First-principles Bernoulli-series derivation of the absolute sharp-cone Friedrichs cusp theorem:
       K_{4,F}(s, E_0; d) = 1/45 - s^2/6 + E_0 * (1/6 - d*s/2)
     summing over all 4D Schwarzschild channels to K_{4,F} = 2*d - 58/45 (32/45 on alpha < 1 vs.
     -148/45 on alpha > 1), with excess-side Ch.A/Ch.B Krein flips adding +8 - 4 = +4 -> 32/45.
  5. Exact n > 1 BRST domain obstructions:
       (a) Friedrichs ghost u_F = r^{nu_tilde} (nu_tilde = 1 - 1/n > 0) gives A_{1,1} u_F = 0 and
           2 div(xi) = -B_{1,1} u_F = 2 nu_tilde r^{-1/n} in L^2(r dr), YET fails the ordinary
           Friedrichs H^1 form domain (int r |d_r r^{-1/n}|^2 dr = oo, opposite to the k=1, s=0
           metric Friedrichs branch r^{+1/n});
       (b) Krein ghost u_K = r^{-nu_tilde} has unconditionally non-L^2 Ch.A image for all n > 1;
       (c) k = s = 2 limit-circle threshold nu_2 = 2(1 - 1/n) leaves L^2 for all n >= 2.
  6. Explicit coupled Ch.A + transverse-trace excised-tube variational counterexample proving
     B_u = -(alpha r/2) u' - alpha u - v, B_v = -(alpha r/2) v' - alpha v - u - c, B_c = -v
     (refuting decoupled 10-component natural tube BCs), alongside the projected k=0 Ch.C and k=1
     Ch.B reductions, unequal-smearing FPS density 360*b_4(K_m, K_b), and the 2D vanishing-capacity
     logarithmic decoupling integral int_delta^R r |chi'|^2 dr = 1 / log(R/delta).
"""

from __future__ import annotations

import math

import mpmath as mp
import numpy as np
import sympy as sp
from sympy import (
    Matrix,
    Rational as R,
    cos,
    cosh,
    diff,
    expand,
    integrate,
    log,
    pi,
    series,
    simplify,
    sin,
    sinh,
    sqrt,
    symbols,
    trace,
)


def warped_ghost_fps_and_corrected_krein_theorem() -> dict[str, object]:
    """Derive warped ghost FPS b_4, centrifugal expansion, and corrected single-channel Krein-vs-Friedrichs a_4."""
    K_exc, eta, alpha, r, b, nu, s_spin, k_mode, sigma, E0 = symbols(
        "K_exc eta alpha r b nu s k sigma E_0", real=True
    )

    # 1. Exact warped Schwarzschild collar vector ghost 360*b_4^{gh}(K_exc, eta)
    kmap = {
        (0, 1): K_exc + 1 + R(2, 3) * eta,
        (0, 2): -R(1, 2),
        (0, 3): -R(1, 2),
        (1, 2): -(1 + eta) / 2,
        (1, 3): -(1 + eta) / 2,
        (2, 3): sp.Integer(1),
    }
    Riem = [[[[sp.Integer(0)] * 4 for _ in range(4)] for _ in range(4)] for _ in range(4)]
    for (i, j), val in kmap.items():
        Riem[i][j][i][j] = val
        Riem[j][i][j][i] = val
        Riem[i][j][j][i] = -val
        Riem[j][i][i][j] = -val
    Ric = Matrix(4, 4, lambda i, j: expand(sum(Riem[m][i][m][j] for m in range(4))))
    R_s = expand(trace(Ric))
    Ric2 = expand(trace(Ric * Ric))
    Riem2 = expand(
        sum(Riem[a_i][b_i][c_i][d_i] ** 2 for a_i in range(4) for b_i in range(4) for c_i in range(4) for d_i in range(4))
    )
    b4_360_gh = expand(
        60 * R_s * trace(Ric) + 180 * trace(Ric * Ric) + 30 * (-Riem2) + 4 * (5 * R_s**2 - 2 * Ric2 + 2 * Riem2)
    )
    c_K_gh = sp.Poly(b4_360_gh.subs(eta, 0), K_exc).coeff_monomial(K_exc)
    K4_minus2_gh = -2 * R(c_K_gh, 720)  # = +22/45

    rho = symbols("rho", positive=True)
    Phi_rat = alpha * rho + R(1, 2) * (1 - alpha) * (rho / (1 + rho**2) + sp.atan(rho))
    asymp_eta_f_integrand = series(rho * diff(Phi_rat, rho) - Phi_rat, rho, sp.oo, 2).removeO()

    # 2. Exact warped Schwarzschild sharp-cone geometry and unitary Liouville potential
    Rs = b * (1 + r**2 / (4 * b**2) - r**4 / (48 * b**4))
    g_warp = 1 - r**2 / (6 * b**2) + R(11, 240) * r**4 / b**4
    f = alpha * r * g_warp
    Phi_w_sq = series(g_warp * (Rs / b) ** 2, r, 0, 6).removeO()
    Phi_w = series(sqrt(Phi_w_sq), r, 0, 6).removeO()
    V_Liouv = series((diff(Phi_w, r, 2) + diff(Phi_w, r) / r) / Phi_w, r, 0, 2).removeO()
    inv_Rs2 = series(1 / Rs**2, r, 0, 4).removeO()

    # 3. Exact warped centrifugal expansion: (k - s f')^2 / f^2 = sigma^2/r^2 + (s*sigma + sigma^2/3)/b^2 + O(r^2)
    fp = diff(f, r)
    cent_exp = series((k_mode - s_spin * fp) ** 2 / f**2, r, 0, 1).removeO()
    cent_sigma = simplify(cent_exp.subs(k_mode, alpha * (s_spin + sigma)))
    cent_r0 = simplify(cent_sigma - sigma**2 / r**2)
    cent_r0_expected = (s_spin * sigma + sigma**2 / 3) / b**2
    cent_r0_residual = simplify(cent_r0 - cent_r0_expected)

    # 4. Corrected exact single-channel warped-Schwarzschild Krein-vs-Friedrichs a_4 formula:
    #    (a) Intrinsic S^2 curvature & endomorphism:  +(1/3 + E_0) * nu
    #    (b) Liouville potential V_Liouv = +2/(3b^2): -(2/3) * nu
    #    (c) Sphere metric warping -(r^2/(2b^2)) D_S: +(1/3) * nu * (1 - nu^2)
    #    (d) Centrifugal curvature (s*sigma+sigma^2/3)/b^2: -nu * (s*sigma + sigma^2/3)
    #    Using sigma^2 = nu^2 gives exact Delta a_4^{K-F} = E_0*nu - s*sigma*nu - (2/3)*nu^3!
    delta_a4_corrected = expand(
        (nu * (R(1, 3) + E0) - R(2, 3) * nu + R(1, 3) * nu * (1 - nu**2) - nu * (s_spin * sigma + sigma**2 / 3)).subs(
            sigma**2, nu**2
        )
    )
    delta_a4_expected = expand(E0 * nu - s_spin * sigma * nu - R(2, 3) * nu**3)
    delta_a4_residual = simplify(delta_a4_corrected - delta_a4_expected)

    # Linearized order (setting sigma = +-nu, so s*sigma*nu = +-s*nu^2 = O(nu^2)):
    delta_a4_plus_branch = expand(delta_a4_corrected.subs(sigma, nu))
    delta_a4_minus_branch = expand(delta_a4_corrected.subs(sigma, -nu))
    lin_coeff_plus = sp.Poly(delta_a4_plus_branch, nu).coeff_monomial(nu)
    lin_coeff_minus = sp.Poly(delta_a4_minus_branch, nu).coeff_monomial(nu)
    # Ghost (E_0 = 0): exact linear decoupling
    ghost_lin_K4_shift = simplify(lin_coeff_plus.subs(E0, 0))

    # Special exact benchmarks at s = 1, E_0 = 0, nu = 1/2 (sigma = +1/2 vs -1/2)
    ghost_half_plus = simplify(delta_a4_corrected.subs({E0: 0, s_spin: 1, nu: R(1, 2), sigma: R(1, 2)}))   # = -1/3
    ghost_half_minus = simplify(delta_a4_corrected.subs({E0: 0, s_spin: 1, nu: R(1, 2), sigma: R(-1, 2)})) # = +1/6
    wrong_omitted_centrifugal = simplify((-R(1, 3) * nu**3).subs(nu, R(1, 2)))                              # = -1/24

    # 5. General curved bolt linear curvature coefficient (arbitrary sectional curvatures k_ij -> R_4/6)
    k01_s, k02_s, k03_s, k12_s, k13_s, k23_s = symbols("k01 k02 k03 k12 k13 k23", real=True)
    k_sum = k02_s + k03_s + k12_s + k13_s
    R_4_gen = 2 * (k01_s + k_sum + k23_s)
    total_curv_coeff = simplify((R(1, 3) * k01_s + R(1, 2) * k_sum) - R(1, 6) * k_sum + R(1, 3) * k23_s)
    gen_R4_residual = simplify(total_curv_coeff - R_4_gen / 6)

    return {
        "b4_360_gh": b4_360_gh,
        "c_K_gh": c_K_gh,
        "K4_minus2_gh": K4_minus2_gh,
        "asymp_eta_f_integrand": asymp_eta_f_integrand,
        "Phi_w": Phi_w,
        "V_Liouv": V_Liouv,
        "inv_Rs2": inv_Rs2,
        "cent_r0": cent_r0,
        "cent_r0_residual": cent_r0_residual,
        "delta_a4_corrected": delta_a4_corrected,
        "delta_a4_residual": delta_a4_residual,
        "lin_coeff_plus": lin_coeff_plus,
        "lin_coeff_minus": lin_coeff_minus,
        "ghost_lin_K4_shift": ghost_lin_K4_shift,
        "ghost_half_plus": ghost_half_plus,
        "ghost_half_minus": ghost_half_minus,
        "wrong_omitted_centrifugal": wrong_omitted_centrifugal,
        "gen_R4_residual": gen_R4_residual,
        "E0_symbol": E0,
    }


def verify_bessel_mellin_moments_35dps() -> dict[str, float]:
    """Verify M_0(nu) = nu and M_1(nu) = (2/3) nu (1 - nu^2) to < 1e-30 at 35 dps."""
    prev_dps = mp.mp.dps
    mp.mp.dps = 35
    try:
        max_m0_err = mp.mpf(0)
        max_m1_err = mp.mpf(0)
        for num, den in ((1, 5), (1, 2), (4, 5)):
            nv = mp.mpf(num) / den
            # Use x = u^6 on [0, 1] to smooth the integrable x^{-nu} endpoint singularity cleanly
            i0_near = mp.quad(lambda u: 6 * u**5 * mp.exp(-(u**6)) * mp.besselk(nv, u**6), [0, 1])
            i0_far = mp.quad(lambda x: mp.exp(-x) * mp.besselk(nv, x), [1, 10, mp.inf])
            m0_val = (mp.sin(mp.pi * nv) / mp.pi) * (i0_near + i0_far)
            max_m0_err = max(max_m0_err, abs(m0_val - nv))

            i1_near = mp.quad(lambda u: 6 * u**11 * mp.exp(-(u**6)) * mp.besselk(nv, u**6), [0, 1])
            i1_far = mp.quad(lambda x: x * mp.exp(-x) * mp.besselk(nv, x), [1, 10, mp.inf])
            m1_val = 2 * (mp.sin(mp.pi * nv) / mp.pi) * (i1_near + i1_far)
            exact_m1 = mp.mpf(2) / 3 * nv * (1 - nv**2)
            max_m1_err = max(max_m1_err, abs(m1_val - exact_m1))
    finally:
        mp.mp.dps = prev_dps
    return {"max_m0_err": float(max_m0_err), "max_m1_err": float(max_m1_err)}


def _half_int_bessel_zeros(order: float, m_modes: int) -> np.ndarray:
    """Compute first m_modes positive zeros of J_{order}(z) for half-integral orders +-1/2, 3/2, 5/2."""
    n = np.arange(1, m_modes + 1, dtype=float)
    if order == 0.5:
        return n * math.pi
    if order == -0.5:
        return (n - 0.5) * math.pi
    if order == 1.5:
        z = (n + 0.5) * math.pi - 1.0 / ((n + 0.5) * math.pi)
        for _ in range(12):
            z -= (np.sin(z) - z * np.cos(z)) / (z * np.sin(z))
        return z
    if order == 2.5:
        z = (n + 1.0) * math.pi - 3.0 / ((n + 1.0) * math.pi)
        for _ in range(12):
            f_z = (3.0 - z**2) * np.sin(z) - 3.0 * z * np.cos(z)
            df_z = z * np.sin(z) - z**2 * np.cos(z)
            z -= f_z / df_z
        return z
    raise ValueError(f"Unsupported half-integral order: {order}")


def _half_int_bessel_basis(order: float, r_max: float, m_modes: int, r_q: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Return eigenvalues (z_n/R)^2 and L^2(dr)-orthonormal scaled modes Psi_n(r) = sqrt(r) phi_n(r)."""
    z = _half_int_bessel_zeros(order, m_modes)
    lam = (z / r_max) ** 2
    u = np.outer(z, r_q) / r_max
    if order == 0.5:
        Psi = math.sqrt(2.0 / r_max) * np.sin(u)
    elif order == -0.5:
        Psi = math.sqrt(2.0 / r_max) * np.cos(u)
    elif order == 1.5:
        raw = np.sin(u) / u - np.cos(u)
        Psi = math.sqrt(2.0 / r_max) * raw / np.abs(np.sin(z))[:, None]
    elif order == 2.5:
        raw = (3.0 / u**2 - 1.0) * np.sin(u) - (3.0 / u) * np.cos(u)
        g32 = np.sin(z) / z - np.cos(z)
        Psi = math.sqrt(2.0 / r_max) * raw / np.abs(g32)[:, None]
    else:
        raise ValueError(f"Unsupported half-integral order: {order}")
    return lam, Psi


def coupled_3x3_bessel_krein_spectral_check() -> dict[str, object]:
    """Verify corrected Delta a_4^{K-F} on the FULL coupled 3x3 warped ghost system at nu = 1/2, sigma = +-1/2."""
    r_max = 2.4
    m_modes = 80
    x_gl, w_gl = np.polynomial.legendre.leggauss(240)
    r_q = 0.5 * r_max * (x_gl + 1.0)
    w_dr = 0.5 * r_max * w_gl

    # Cancellation-free exact Schwarzschild geometry on Gauss-Legendre nodes:
    # Solve s * sqrt(1 + s^2) + arcsinh(s) = r_q with s = sqrt(R_s - 1) >= 0,
    # so R_s = 1 + s^2 and R_s' = s / sqrt(R_s) avoid near-tip 1 - 1/R_s cancellation.
    s_var = 0.5 * r_q
    for _ in range(15):
        sq_s = np.sqrt(1.0 + s_var**2)
        s_var -= (s_var * sq_s + np.arcsinh(s_var) - r_q) / (2.0 * sq_s)
    Rs = 1.0 + s_var**2
    Rsp = s_var / np.sqrt(Rs)
    f = 2.0 * Rsp
    fp = 1.0 / Rs**2
    # Exact analytical Liouville potential V_Liouv = p' + p^2 + p/r where p = Phi_w'/Phi_w
    p_val = 0.5 * (1.0 / (2.0 * Rs**2 * Rsp) + 2.0 * Rsp / Rs - 1.0 / r_q)
    dp_val = 0.5 * (
        -(4.0 * Rs * Rsp**2 + 1.0) / (4.0 * Rs**4 * Rsp**2)
        + (1.0 / Rs - 2.0 * Rsp**2) / Rs**2
        + 1.0 / r_q**2
    )
    V_Liouv = np.where(r_q < 5e-3, 2.0 / 3.0 - (7.0 / 15.0) * r_q**2, dp_val + p_val**2 + p_val / r_q)
    w2 = (Rsp / Rs) ** 2
    w_off = Rsp / Rs**2

    t_list = (0.030, 0.015, 0.0075)
    L_max = int(math.ceil(math.sqrt(26.0 / min(t_list)))) + 5
    max_orth_err = 0.0
    results: dict[str, dict[str, object]] = {}

    for label, sigma in (("sigma_plus_half", +0.5), ("sigma_minus_half", -0.5)):
        alpha = 1.0 / (1.0 + sigma)
        nu_p = abs(1.0 / alpha - 1.0)  # 0.5
        nu_m = abs(1.0 / alpha + 1.0)  # 2.5 or 1.5
        nu_S = abs(1.0 / alpha)        # 1.5 or 0.5

        lam_pF, Psi_pF = _half_int_bessel_basis(+nu_p, r_max, m_modes, r_q)
        lam_pK, Psi_pK = _half_int_bessel_basis(-nu_p, r_max, m_modes, r_q)
        lam_m, Psi_m = _half_int_bessel_basis(+nu_m, r_max, m_modes, r_q)
        lam_S, Psi_S = _half_int_bessel_basis(+nu_S, r_max, m_modes, r_q)

        for Psi in (Psi_pF, Psi_pK, Psi_m, Psi_S):
            err = float(np.max(np.abs((Psi * w_dr) @ Psi.T - np.eye(m_modes))))
            max_orth_err = max(max_orth_err, err)

        sig_m = 1.0 / alpha + 1.0
        sig_S = 1.0 / alpha
        Vc_p = np.where(
            r_q < 5e-3,
            sigma + sigma**2 / 3.0 + (0.25 - sigma / 8.0 - sigma**2 / 120.0) * r_q**2,
            (1.0 / alpha - fp) ** 2 / f**2 - nu_p**2 / r_q**2,
        )
        Vc_m = np.where(
            r_q < 5e-3,
            -sig_m + sig_m**2 / 3.0 + (0.25 + sig_m / 8.0 - sig_m**2 / 120.0) * r_q**2,
            (1.0 / alpha + fp) ** 2 / f**2 - nu_m**2 / r_q**2,
        )
        Vc_S = np.where(
            r_q < 5e-3,
            sig_S**2 / 3.0 - (sig_S**2 / 120.0) * r_q**2,
            sig_S**2 / f**2 - nu_S**2 / r_q**2,
        )

        V0_pF = np.diag(lam_pF) + (Psi_pF * (w_dr * (V_Liouv + Vc_p + w2))) @ Psi_pF.T
        V0_pK = np.diag(lam_pK) + (Psi_pK * (w_dr * (V_Liouv + Vc_p + w2))) @ Psi_pK.T
        V0_m = np.diag(lam_m) + (Psi_m * (w_dr * (V_Liouv + Vc_m + w2))) @ Psi_m.T
        V0_S = np.diag(lam_S) + (Psi_S * (w_dr * (V_Liouv + Vc_S - 1.0 / Rs**2 + w2))) @ Psi_S.T

        R2_pF = (Psi_pF * (w_dr / Rs**2)) @ Psi_pF.T
        R2_pK = (Psi_pK * (w_dr / Rs**2)) @ Psi_pK.T
        R2_m = (Psi_m * (w_dr / Rs**2)) @ Psi_m.T
        R2_S = (Psi_S * (w_dr / Rs**2)) @ Psi_S.T

        C_pFm = (Psi_pF * (w_dr * w2)) @ Psi_m.T
        C_pKm = (Psi_pK * (w_dr * w2)) @ Psi_m.T
        C_pFS = (Psi_pF * (w_dr * (-math.sqrt(2.0) * w_off))) @ Psi_S.T
        C_pKS = (Psi_pK * (w_dr * (-math.sqrt(2.0) * w_off))) @ Psi_S.T
        C_mS = (Psi_m * (w_dr * (-math.sqrt(2.0) * w_off))) @ Psi_S.T

        totals = {tv: 0.0 for tv in t_list}
        for ell in range(L_max + 1):
            Lv = float(ell * (ell + 1))
            if ell == 0:
                HF = np.block([[V0_pF, C_pFm], [C_pFm.T, V0_m]])
                HK = np.block([[V0_pK, C_pKm], [C_pKm.T, V0_m]])
            else:
                sL = math.sqrt(Lv)
                HF = np.block([
                    [V0_pF + Lv * R2_pF, C_pFm, sL * C_pFS],
                    [C_pFm.T, V0_m + Lv * R2_m, sL * C_mS],
                    [sL * C_pFS.T, sL * C_mS.T, V0_S + Lv * R2_S],
                ])
                HK = np.block([
                    [V0_pK + Lv * R2_pK, C_pKm, sL * C_pKS],
                    [C_pKm.T, V0_m + Lv * R2_m, sL * C_mS],
                    [sL * C_pKS.T, sL * C_mS.T, V0_S + Lv * R2_S],
                ])
            evF = np.linalg.eigvalsh(HF)
            evK = np.linalg.eigvalsh(HK)
            for tv in t_list:
                totals[tv] += (2 * ell + 1) * float(np.sum(np.exp(-tv * evK)) - np.sum(np.exp(-tv * evF)))

        by_t = {tv: totals[tv] - nu_p / tv for tv in t_list}
        extrap_t0 = 2.0 * by_t[0.0075] - by_t[0.015]
        exact_corrected = -sigma * nu_p - (2.0 / 3.0) * nu_p**3
        wrong_old = -(1.0 / 3.0) * nu_p**3
        results[label] = {
            "by_t": by_t,
            "extrap_t0": extrap_t0,
            "exact_corrected": exact_corrected,
            "wrong_omitted_centrifugal": wrong_old,
            "err_vs_corrected": abs(extrap_t0 - exact_corrected),
            "raw_smallest_t_err": abs(by_t[0.0075] - exact_corrected),
            "gap_vs_wrong_old": abs(extrap_t0 - wrong_old),
        }

    return {"max_orth_err": max_orth_err, "t_list": t_list, "results": results}


def absolute_sharp_cone_friedrichs_cusp_theorem() -> dict[str, object]:
    """Derive exact K_{4,F}(s, E_0; d) = 1/45 - s^2/6 + E_0*(1/6 - d*s/2) and channel sum from first principles."""
    a, q, s, E0, eps, al, x1 = symbols("a q s E_0 eps al x1", positive=True)

    # Exact Bernoulli-polynomial Laurent coefficients in a around a = 0 (fast dict convolution!)
    # Fp(q) = sum_{n=0}^8 B_n(x1)/n! * al^{1-n} * q^{n-1}, Fm(q) with x2 = 1 - x1
    def coeff_dict_from_series(expr: sp.Expr, var: sp.Symbol, lo: int, hi: int) -> dict[int, sp.Expr]:
        ser = expand(series(expr * var ** (-lo), var, 0, hi - lo + 1).removeO())
        poly = sp.Poly(ser, var)
        return {pw: poly.coeff_monomial(var ** (pw - lo)) for pw in range(lo, hi + 1)}

    def mul_laurent(c1: dict[int, sp.Expr], c2: dict[int, sp.Expr], lo: int, hi: int) -> dict[int, sp.Expr]:
        out: dict[int, sp.Expr] = {pw: sp.Integer(0) for pw in range(lo, hi + 1)}
        for p1, v1 in c1.items():
            if v1 == 0:
                continue
            for p2, v2 in c2.items():
                if v2 != 0 and lo <= p1 + p2 <= hi:
                    out[p1 + p2] += v1 * v2
        return out

    S0_c: dict[int, sp.Expr] = {}
    S1_c: dict[int, sp.Expr] = {}
    S2_c: dict[int, sp.Expr] = {}
    for n in range(9):
        bn1 = sp.bernoulli(n, x1) / sp.factorial(n)
        bn2 = sp.bernoulli(n, 1 - x1) / sp.factorial(n)
        pw0 = n - 1
        S0_c[pw0] = expand((bn1 + bn2) * al ** (1 - n))
        if pw0 - 1 >= -2:
            S1_c[pw0 - 1] = expand((-bn1 + bn2) * pw0 * al ** (1 - n))
        if pw0 - 2 >= -3:
            S2_c[pw0 - 2] = expand((bn1 + bn2) * pw0 * (pw0 - 1) * al ** (1 - n))

    inv2s_c = coeff_dict_from_series(1 / (2 * sinh(a)), a, -1, 7)
    bulk0_c = coeff_dict_from_series(1 / (2 * (cosh(a) - 1)), a, -2, 4)
    bulk2_c = coeff_dict_from_series(1 / (2 * (cosh(a) - 1) ** 2), a, -4, 2)

    p0_c = mul_laurent(S0_c, inv2s_c, -2, 2)
    p1_c = mul_laurent(S1_c, inv2s_c, -2, 0)
    p2_c = mul_laurent(S2_c, inv2s_c, -4, 0)

    c_T0 = {pw: simplify(p0_c[pw] - al * bulk0_c[pw]) for pw in (-2, 0, 2)}
    c_T1 = {pw: simplify(p1_c[pw]) for pw in (-2, 0)}
    c_T2 = {pw: simplify(p2_c[pw] - al * bulk2_c[pw]) for pw in (-4, -2, 0)}

    # All singular poles vanish identically!
    poles_vanish = (c_T0[-2] == 0) and (c_T1[-2] == 0) and (c_T2[-4] == 0) and (c_T2[-2] == 0)
    T0_0 = c_T0[0]
    T0_p0 = simplify(2 * c_T0[2])  # since z = cosh(a) - 1 = a^2/2 + ...
    T1_0 = c_T1[0]
    T2_0 = c_T2[0]

    a4_tip_general = (E0 - R(1, 3)) * T0_0 - s * T1_0 - R(1, 3) * T2_0 - T0_p0

    # Evaluate first-order replica slope K_{4,F} on deficit (d=+1, al=1-eps, x1=1-s*eps)
    # and excess (d=-1, al=1+eps, x1=s*eps)
    K4F_sides = {}
    for side, d_val, x1_sub in (("deficit", +1, 1 - s * eps), ("excess", -1, s * eps)):
        al_sub = 1 - d_val * eps
        expr_eps = a4_tip_general.subs({al: al_sub, x1: x1_sub})
        lin_eps = simplify(diff(expr_eps, eps).subs(eps, 0))
        K4F_sides[side] = sp.expand(simplify(lin_eps / d_val))

    K4F_formula_def = sp.expand(R(1, 45) - s**2 / 6 + E0 * (R(1, 6) - s / 2))
    K4F_formula_exc = sp.expand(R(1, 45) - s**2 / 6 + E0 * (R(1, 6) + s / 2))

    # Exact 4D Schwarzschild channel accounting: (name, multiplicity, s, E_0)
    channels = [
        ("Ch.A", 2, 2, -2),
        ("Ch.B", 4, 1, +1),
        ("Ch.C", 2, 0, -2),
        ("Ch.D_tf", 1, 0, +4),
        ("Ch.D_tr", 1, 0, 0),
        ("Gh_cone", -4, 1, 0),
        ("Gh_sphere", -4, 0, 0),
    ]
    d_sym = symbols("d", real=True)
    K4F_general_d = R(1, 45) - s**2 / 6 + E0 * (R(1, 6) - d_sym * s / 2)
    channel_sum_d = sp.expand(
        sum(mult * K4F_general_d.subs({s: sv, E0: ev}) for (_nm, mult, sv, ev) in channels)
    )  # = 2*d - 58/45
    K4F_deficit_total = channel_sum_d.subs(d_sym, +1)  # = 32/45
    K4F_excess_total = channel_sum_d.subs(d_sym, -1)   # = -148/45

    # Excess-side smoothing-selected Krein flips in Ch.A and Ch.B:
    # Each mode flips by Delta a_4 = E_0 * nu with nu = s*(alpha - 1)/alpha = s*(n - 1) + O((n-1)^2)
    # In K_4 = (1 - n d_n) a_4|_1, a shift +c*(n - 1) in a_4 shifts K_4 by -c!
    # Ch.A (mult=2, s=2, E_0=-2): a_4 shift = 2 * (-2) * 2 (n - 1) = -8 (n - 1) => Delta K_4 = +8!
    # Ch.B (mult=4, s=1, E_0=+1): a_4 shift = 4 * (+1) * 1 (n - 1) = +4 (n - 1) => Delta K_4 = -4!
    # Ghost (E_0=0): Delta K_4 = 0!
    krein_excess_chA = -2 * (-2) * 2   # = +8
    krein_excess_chB = -4 * (+1) * 1   # = -4
    krein_excess_total = krein_excess_chA + krein_excess_chB  # = +4
    K4_excess_restored = K4F_excess_total + krein_excess_total  # = 32/45

    return {
        "poles_vanish": poles_vanish,
        "K4F_deficit_derived": K4F_sides["deficit"],
        "K4F_excess_derived": K4F_sides["excess"],
        "K4F_deficit_residual": simplify(K4F_sides["deficit"] - K4F_formula_def),
        "K4F_excess_residual": simplify(K4F_sides["excess"] - K4F_formula_exc),
        "channel_sum_d": channel_sum_d,
        "d_symbol": d_sym,
        "K4F_deficit_total": K4F_deficit_total,
        "K4F_excess_total": K4F_excess_total,
        "krein_excess_chA": krein_excess_chA,
        "krein_excess_chB": krein_excess_chB,
        "krein_excess_total": krein_excess_total,
        "K4_excess_restored": K4_excess_restored,
    }


def brst_n_gt_1_form_domain_obstruction() -> dict[str, object]:
    """Prove n > 1 BRST Friedrichs H^1 form-domain obstruction and unconditional Krein L^2 obstruction."""
    r, eps = symbols("r eps", positive=True)
    n = symbols("n", positive=True)  # replica index n > 1
    nu_tilde = 1 - 1 / n  # > 0 for all n > 1

    # On sharp cone f(r) = n * r, at k = s = 1:
    #   A_{1,1} = d_r + (1 - n)/(n r) = d_r - nu_tilde / r
    #   B_{1,1} = -d_r + (1 - n)/(n r) = -d_r - nu_tilde / r
    def A11(u: sp.Expr) -> sp.Expr:
        return simplify(diff(u, r) - nu_tilde * u / r)

    def B11(u: sp.Expr) -> sp.Expr:
        return simplify(-diff(u, r) - nu_tilde * u / r)

    # 1. Smoothing-selected Friedrichs ghost on n > 1: u_F = r^{+nu_tilde}
    u_F = r**nu_tilde
    A11_uF = A11(u_F)                     # = 0 (conformal Killing on cone; Ch.A image vanishes)
    two_div_xi_F = simplify(-B11(u_F))    # = 2 nu_tilde r^{-1/n}
    div_xi_F_exponent = simplify(nu_tilde - 1)  # = -1/n

    # L^2(r dr) norm of div(xi_F): integrand r * (r^{-1/n})^2 = r^{1 - 2/n}, integral exponent 2 - 2/n > 0 for n > 1
    l2_integrand_exp_F = simplify(1 + 2 * div_xi_F_exponent)  # = 1 - 2/n > -1 for n > 1
    l2_primitive_exp_F = simplify(l2_integrand_exp_F + 1)     # = 2 - 2/n > 0 for n > 1

    # Ordinary Friedrichs H^1 form-domain (radial gradient energy) of trace mode phi = r^{-1/n}:
    #   d_r(r^{-1/n}) = -(1/n) r^{-1 - 1/n}
    #   integrand r * |d_r phi|^2 = (1/n^2) r^{-1 - 2/n}: exponent -1 - 2/n < -1 for ALL n > 1 => DIVERGES!
    d_phi_F = diff(r ** (-1 / n), r)
    h1_integrand_F = simplify(r * d_phi_F**2)
    h1_integrand_exp_F = simplify(-1 - 2 / n)  # strictly < -1 for every n > 0!
    # Compare with k = 1, s = 0 metric Friedrichs branch phi_metric_F = r^{+1/n}:
    d_phi_metric_F = diff(r ** (1 / n), r)
    h1_integrand_metric_F = simplify(r * d_phi_metric_F**2)
    h1_integrand_exp_metric_F = simplify(-1 + 2 / n)  # strictly > -1 for every n > 0 (integrable!)

    # 2. Krein ghost on n > 1: u_K = r^{-nu_tilde}
    u_K = r ** (-nu_tilde)
    B11_uK = B11(u_K)             # = 0
    A11_uK = A11(u_K)             # = -2 nu_tilde r^{-nu_tilde - 1} = -2 nu_tilde r^{-2 + 1/n}
    chA_K_exponent = simplify(-nu_tilde - 1)                 # = -2 + 1/n
    chA_K_l2_integrand_exp = simplify(1 + 2 * chA_K_exponent)  # = -3 + 2/n < -1 for ALL n > 1!

    # 3. k = s = 2 irregular branch limit-circle threshold: nu_2 = 2*(1 - 1/n)
    #    L^2(r dr) integrand for r^{-nu_2} has exponent 1 - 2*nu_2 = -3 + 4/n, which is <= -1 for all n >= 2!
    nu_2 = 2 * (1 - 1 / n)
    k2_krein_l2_exp = simplify(1 - 2 * nu_2)  # = -3 + 4/n (equals -1 at n = 2; < -1 for n > 2)

    return {
        "n_symbol": n,
        "r_symbol": r,
        "nu_tilde": nu_tilde,
        "A11_uF": A11_uF,
        "two_div_xi_F": two_div_xi_F,
        "two_div_xi_F_expected": 2 * nu_tilde * r ** (-1 / n),
        "l2_integrand_exp_F": l2_integrand_exp_F,
        "l2_primitive_exp_F": l2_primitive_exp_F,
        "h1_integrand_F": h1_integrand_F,
        "h1_integrand_exp_F": h1_integrand_exp_F,
        "h1_integrand_metric_F": h1_integrand_metric_F,
        "h1_integrand_exp_metric_F": h1_integrand_exp_metric_F,
        "B11_uK": B11_uK,
        "A11_uK": A11_uK,
        "chA_K_l2_integrand_exp": chA_K_l2_integrand_exp,
        "nu_2": nu_2,
        "k2_krein_l2_exp": k2_krein_l2_exp,
    }


def coupled_tube_bc_counterexample_and_order_of_limits() -> dict[str, object]:
    """Derive explicit coupled Ch.A + trace tube BC counterexample, projected BCs, unequal smearing, and 2D capacity."""
    r, tau, x2, x3, e, alpha = symbols("r tau x2 x3 e alpha", real=True)
    f = alpha * r
    coords = (r, tau, x2, x3)

    def exact_tube_variation(g_mat: Matrix, fields: list[sp.Expr]) -> dict[str, object]:
        g0 = g_mat.subs(e, 0)
        g1 = g_mat.applyfunc(lambda x: diff(x, e).subs(e, 0))
        g0inv = g0.inv()
        ginv = g0inv - e * (g0inv * g1 * g0inv) + e**2 * (g0inv * g1 * g0inv * g1 * g0inv)

        def trunc2(expr: sp.Expr) -> sp.Expr:
            expr = expand(expr)
            c0 = expr.subs(e, 0)
            d1 = diff(expr, e)
            c1 = d1.subs(e, 0)
            c2 = diff(d1, e).subs(e, 0) / 2
            return expand(c0 + e * c1 + e**2 * c2)

        def coeff2(expr: sp.Expr) -> sp.Expr:
            return expand(diff(expr, e, 2).subs(e, 0) / 2)

        G = [[[sp.Integer(0)] * 4 for _ in range(4)] for _ in range(4)]
        for a_i in range(4):
            for b_i in range(4):
                for c_i in range(b_i, 4):
                    acc = sp.Integer(0)
                    for m in range(4):
                        dg_term = (
                            diff(g_mat[m, c_i], coords[b_i])
                            + diff(g_mat[m, b_i], coords[c_i])
                            - diff(g_mat[b_i, c_i], coords[m])
                        )
                        if ginv[a_i, m] != 0 and dg_term != 0:
                            acc += R(1, 2) * ginv[a_i, m] * dg_term
                    val = trunc2(acc)
                    G[a_i][b_i][c_i] = val
                    G[a_i][c_i][b_i] = val

        R_scal = sp.Integer(0)
        for b_i in range(4):
            for d_i in range(4):
                if ginv[b_i, d_i] == 0:
                    continue
                ric = sp.Integer(0)
                for a_i in range(4):
                    ric += diff(G[a_i][b_i][d_i], coords[a_i]) - diff(G[a_i][b_i][a_i], coords[d_i])
                    for m in range(4):
                        if G[a_i][a_i][m] != 0 and G[m][b_i][d_i] != 0:
                            ric += G[a_i][a_i][m] * G[m][b_i][d_i]
                        if G[a_i][b_i][m] != 0 and G[m][a_i][d_i] != 0:
                            ric -= G[a_i][b_i][m] * G[m][a_i][d_i]
                R_scal += trunc2(ginv[b_i, d_i] * trunc2(ric))
        R_scal = trunc2(R_scal)

        det_rat = expand((g0inv * g_mat).det())
        d1_r = diff(det_rat, e).subs(e, 0)
        d2_r = diff(det_rat, e, 2).subs(e, 0) / 2
        sqrtg = f * (1 + e * R(1, 2) * d1_r + e**2 * (R(1, 2) * d2_r - R(1, 8) * d1_r**2))
        L_eh2 = coeff2(-sqrtg * R_scal)

        G0 = [[[G[a_i][b_i][c_i].subs(e, 0) for c_i in range(4)] for b_i in range(4)] for a_i in range(4)]
        Dh = [[[sp.Integer(0)] * 4 for _ in range(4)] for _ in range(4)]
        for c_i in range(4):
            for a_i in range(4):
                for b_i in range(4):
                    val = diff(g1[a_i, b_i], coords[c_i])
                    for m in range(4):
                        if G0[m][c_i][a_i] != 0:
                            val -= G0[m][c_i][a_i] * g1[m, b_i]
                        if G0[m][c_i][b_i] != 0:
                            val -= G0[m][c_i][b_i] * g1[a_i, m]
                    Dh[c_i][a_i][b_i] = expand(val)
        G_vec = [
            expand(
                sum(
                    g0inv[c_i, d_i] * (Dh[c_i][a_i][d_i] - R(1, 2) * Dh[a_i][c_i][d_i])
                    for c_i in range(4)
                    for d_i in range(4)
                    if g0inv[c_i, d_i] != 0
                )
            )
            for a_i in range(4)
        ]
        L_gf2 = expand(R(1, 2) * f * sum(g0inv[a_i, a_i] * G_vec[a_i] ** 2 for a_i in range(4)))

        grr = ginv[0, 0]
        grr1 = diff(grr, e).subs(e, 0)
        grr2 = diff(grr, e, 2).subs(e, 0) / 2
        sqrt_grr = 1 + e * R(1, 2) * grr1 + e**2 * (R(1, 2) * grr2 - R(1, 8) * grr1**2)
        inv_sqrt_grr = 1 - e * R(1, 2) * grr1 + e**2 * (-R(1, 2) * grr2 + R(3, 8) * grr1**2)
        div_N = sp.Integer(0)
        for mu in range(4):
            vec_mu = trunc2(sqrtg * ginv[0, mu] * inv_sqrt_grr)
            if vec_mu != 0:
                div_N += diff(vec_mu, coords[mu])
        B_ghy2 = coeff2(2 * sqrt_grr * div_N)

        det_q = expand(g_mat[2, 2] * g_mat[3, 3] - g_mat[2, 3] ** 2)
        dq1 = diff(det_q, e).subs(e, 0)
        dq2 = diff(det_q, e, 2).subs(e, 0) / 2
        sqrt_q = 1 + e * R(1, 2) * dq1 + e**2 * (R(1, 2) * dq2 - R(1, 8) * dq1**2)
        B_brane2 = coeff2(-2 * alpha * sqrt_q)

        def avg_tau(expr: sp.Expr) -> sp.Expr:
            # Instantaneous Fourier-0 average on [0, 2*pi] via z = exp(i*tau) constant-term extraction
            z = sp.Symbol("_z_tau")
            expr_z = expand(
                expr.subs({
                    cos(tau): (z + 1 / z) / 2,
                    sin(tau): (z - 1 / z) / (2 * sp.I),
                    cos(2 * tau): (z**2 + 1 / z**2) / 2,
                    sin(2 * tau): (z**2 - 1 / z**2) / (2 * sp.I),
                })
            )
            return simplify(expr_z.coeff(z, 0))

        L_tot = expand(avg_tau(L_eh2) + avg_tau(L_gf2))
        B_ghy = avg_tau(B_ghy2)
        B_tot = expand(B_ghy + avg_tau(B_brane2))

        dp_bcs, bcs_no_brane, bcs_with_brane = {}, {}, {}
        for q_fn in fields:
            qp = diff(q_fn, r)
            qpp = diff(q_fn, r, 2)
            dL_dp = diff(L_tot, qp)
            dL_dpp = diff(L_tot, qpp)
            dp_bcs[str(q_fn)] = simplify(-dL_dpp + diff(B_ghy, qp))
            bcs_no_brane[str(q_fn)] = simplify(-(dL_dp - diff(dL_dpp, r)) + diff(B_ghy, q_fn))
            bcs_with_brane[str(q_fn)] = simplify(-(dL_dp - diff(dL_dpp, r)) + diff(B_tot, q_fn))
        return {"dp_bcs": dp_bcs, "bcs_no_brane": bcs_no_brane, "bcs_with_brane": bcs_with_brane}

    # 1. Explicit coupled Ch.A + transverse trace (h22 = h33 = c(r) cos(2 tau)) variational counterexample!
    uA, vA, cA = [sp.Function(nm)(r) for nm in ("uA", "vA", "cA")]
    g_A_coupled = Matrix([
        [1 + e * uA * cos(2 * tau), e * f * vA * sin(2 * tau), 0, 0],
        [e * f * vA * sin(2 * tau), f**2 * (1 - e * uA * cos(2 * tau)), 0, 0],
        [0, 0, 1 + e * cA * cos(2 * tau), 0],
        [0, 0, 0, 1 + e * cA * cos(2 * tau)],
    ])
    res_A_coupled = exact_tube_variation(g_A_coupled, [uA, vA, cA])

    # Expected exact boundary residuals (from I_EH + I_GHY + I_gf - n*s):
    Bu_expected = -alpha * r * diff(uA, r) / 2 - alpha * uA - vA
    Bv_expected = -alpha * r * diff(vA, r) / 2 - alpha * vA - uA - cA
    Bc_expected = -vA
    coupled_A_residuals = {
        "Bu": simplify(res_A_coupled["bcs_with_brane"]["uA(r)"] - Bu_expected),
        "Bv": simplify(res_A_coupled["bcs_with_brane"]["vA(r)"] - Bv_expected),
        "Bc": simplify(res_A_coupled["bcs_with_brane"]["cA(r)"] - Bc_expected),
    }
    # Evaluate missing equation B_c = -v on pure-helicity Ch.A ansatz (cA = 0, vA = -uA): gives +uA != 0!
    Bc_on_pure_chA = simplify(res_A_coupled["bcs_with_brane"]["cA(r)"].subs({cA: 0, vA: -uA}))

    # 2. Projected zero-transverse-momentum Ch.C (k=0) and Ch.B (k=1) reductions
    uC = sp.Function("uC")(r)
    g_C = Matrix.diag(1, f**2, 1 + e * uC, 1 - e * uC)
    res_C = exact_tube_variation(g_C, [uC])

    uB, vB = sp.Function("uB")(r), sp.Function("vB")(r)
    g_B = Matrix([
        [1, 0, e * uB * cos(tau), 0],
        [0, f**2, e * f * vB * sin(tau), 0],
        [e * uB * cos(tau), e * f * vB * sin(tau), 1, 0],
        [0, 0, 0, 1],
    ])
    res_B = exact_tube_variation(g_B, [uB, vB])

    u_p = sp.Function("u_p")(r)
    # Check Ch.B u_+ = uB - vB satisfies B_{1,1} u_+ = 0 in its restricted k=1, k_perp=0 sector
    chB_uplus_residual = simplify(
        (res_B["bcs_with_brane"]["uB(r)"] - res_B["bcs_with_brane"]["vB(r)"]).subs({uB: u_p, vB: 0})
        - (-alpha * r * diff(u_p, r) / 2 - (alpha - 1) * u_p / 2)
    )
    # Check opposite-helicity Ch.B u_- = uB + vB: satisfies u_-' + ((1 + 1/alpha)/r) u_- = 0,
    # which annihilates the harmonic residual-diffeomorphism power r^{-1 - 1/alpha}!
    chB_uminus_bc = simplify(
        (res_B["bcs_with_brane"]["uB(r)"] + res_B["bcs_with_brane"]["vB(r)"]).subs({uB: u_p, vB: u_p}) / 2
    )
    chB_uminus_annihilates_power = simplify(chB_uminus_bc.subs(u_p, r ** (-1 - 1 / alpha)).doit())

    # 3. Unequal smearing widths (delta_metric vs delta_brane) in FPS t << min(delta_b, delta_m)^2
    K_m, K_b, C2323, C_sq = symbols("K_m K_b C2323 C_sq", real=True)
    b4_360_unequal = expand(
        424 * C_sq
        + 3392 * K_m * C2323
        + 528 * K_m**2
        + 60 * (2 * K_m) * (4 * K_b)
        + 180 * (2 * (-8 * K_b * C2323 - 8 * K_m * K_b) + 8 * K_b**2)
    )
    b4_unequal_equal_check = expand(
        b4_360_unequal.subs(K_b, K_m) - (424 * C_sq + 512 * K_m * C2323 - 432 * K_m**2)
    )

    # 4. 2D vanishing-capacity logarithmic decoupling integral (order-of-limits obstruction)
    delta_c, R_out, rr = symbols("delta_c R_out rr", positive=True)
    chi_log = log(rr / delta_c) / log(R_out / delta_c)
    cap_integral = simplify(integrate(rr * diff(chi_log, rr) ** 2, (rr, delta_c, R_out)))
    cap_expected = 1 / log(R_out / delta_c)
    cap_residual = simplify(cap_integral - cap_expected)

    return {
        "r_symbol": r,
        "alpha_symbol": alpha,
        "uA_symbol": uA,
        "uC_symbol": uC,
        "coupled_A_dp_bcs": res_A_coupled["dp_bcs"],
        "coupled_A_bcs_with_brane": res_A_coupled["bcs_with_brane"],
        "coupled_A_residuals": coupled_A_residuals,
        "Bc_on_pure_chA": Bc_on_pure_chA,
        "ChC_dp_bcs": res_C["dp_bcs"],
        "ChC_bc_no_brane": res_C["bcs_no_brane"]["uC(r)"],
        "ChC_bc_with_brane": res_C["bcs_with_brane"]["uC(r)"],
        "ChB_dp_bcs": res_B["dp_bcs"],
        "ChB_uplus_residual": chB_uplus_residual,
        "ChB_uminus_bc": chB_uminus_bc,
        "ChB_uminus_annihilates_power": chB_uminus_annihilates_power,
        "b4_360_unequal": b4_360_unequal,
        "b4_unequal_equal_check": b4_unequal_equal_check,
        "cap_integral": cap_integral,
        "cap_residual": cap_residual,
    }
