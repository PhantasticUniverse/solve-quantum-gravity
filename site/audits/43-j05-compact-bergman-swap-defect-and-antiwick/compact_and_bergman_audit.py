"""Layer 1 verification module 1 for Audit 43 (`43-j05-compact-bergman-swap-defect-and-antiwick`):

1. Compact-support fibrewise configuration spaces & Weyl probe lattices:
   - Non-atomic CDF resolvent-tail obstruction on a gapped compact interval [-M, M]
     and on the d = 3 fixed-total-area compact simplex Delta_A^2 (v5 Eqs. (5.1)-(5.3),
     (C.14)), plus atomic-measure negative control.
   - Fixed Weyl momentum-shift lattices U_{j s} = exp(i j s x) on [-M, M] for Fejer,
     Hann / W^{2,1}((-M, M)), and discontinuous L^infty([-M, M]) densities.
2. Compact symplectic phase space under weighted Bergman-Toeplitz quantization
   A^2_alpha(D_R) (alpha > -1):
   - Exact reproducing-kernel localization identity, radial & anisotropic Toeplitz
     matrix elements, hyperbolic subdisk trace integral, and exact infinite-product
     polydisk ground offset.
   - Outward-rounded 60-dps mpmath.iv certification of the exact boundary-symbol
     dichotomy (anisotropic ker T = {0} infinite-rank Weyl-sequence & Rayleigh-Ritz
     certificate, exact radial coercive finite ranks vs. hyperbolic trace ceiling,
     critical boundary-touching trichotomy min_bdy f = ell, compact polydisk UV-mode
     obstruction with strictly positive spring constants, and Ageev P16
     arXiv:2612.37643v1 Sec. 3.1 / Sec. 4.3 Eqs. (3.4), (3.8), (4.12)-(4.13) checks).

Clean-room symbolic (SymPy), outward-rounded interval (mpmath.iv), and numerical
(NumPy) verification using pinned repository dependencies only (stdlib, sympy,
mpmath, numpy; zero scipy).
"""

from __future__ import annotations

from fractions import Fraction
import math
from typing import Any

import mpmath as mp
import numpy as np
import sympy as sp


def _to_exact_iv(val: int | float | Fraction | mp.mpf | np.number) -> Any:
    """Convert exact/binary numbers into outward-safe mpmath.iv intervals."""
    if isinstance(val, bool):
        raise TypeError("Boolean values are not accepted as numeric interval inputs")
    if isinstance(val, (int, np.integer)):
        return mp.iv.mpf(int(val))
    if isinstance(val, Fraction):
        return mp.iv.mpf(val.numerator) / mp.iv.mpf(val.denominator)
    if isinstance(val, mp.mpf):
        return mp.iv.mpf(val)
    if isinstance(val, (float, np.floating)):
        frac = Fraction(float(val))
        return mp.iv.mpf(frac.numerator) / mp.iv.mpf(frac.denominator)
    raise TypeError(f"Unsupported value type for exact interval conversion: {type(val)!r}")


def _iv_lo(x_iv: Any) -> mp.mpf:
    """Losslessly extract the lower endpoint of an mpmath.iv interval."""
    bits = max(mp.mp.prec, mp.iv.prec, x_iv._mpi_[0][3], x_iv._mpi_[1][3]) + 16
    with mp.workprec(bits):
        return mp.mpf(x_iv.a)


def _iv_hi(x_iv: Any) -> mp.mpf:
    """Losslessly extract the upper endpoint of an mpmath.iv interval."""
    bits = max(mp.mp.prec, mp.iv.prec, x_iv._mpi_[0][3], x_iv._mpi_[1][3]) + 16
    with mp.workprec(bits):
        return mp.mpf(x_iv.b)


# ---------------------------------------------------------------------------
# 1a. Compact-support fibrewise spaces: non-atomic CDF & Weyl probe lattices
# ---------------------------------------------------------------------------


def compact_fibrewise_cdf_and_simplex(
    N_states: int = 12,
    quad_order: int = 80,
) -> dict[str, Any]:
    """Verify the universal non-atomic CDF resolvent-tail obstruction on:
      (1) A compact interval [-2, 2] with an interior zero-density gap [-0.5, 0.5]
          and smooth 2-lobe density (flat CDF plateau F(x) == 1/2 on [-0.5, 0.5]);
      (2) The fixed-total-area compact simplex Delta_A^2 (d = 3 angular patches,
          A = 16 pi, eps = 1/4, v5 Eqs. (5.1)-(5.3), (C.14));
      (3) Negative control: a purely atomic measure 0.6 delta_{-1} + 0.4 delta_{+1}
          whose CDF phase Gram matrix collapses to rank 2.
    """
    # --- Part 1: Compact gapped interval [-2, 2] with gap [-0.5, 0.5] ---
    s_sym = sp.Symbol("s", real=True)
    # Smooth C^1-vanishing lobe density on [0, 1]: 30 s^2 (1 - s)^2, scaled by 1/2 per lobe
    w_lobe_sym = sp.Rational(1, 2) * 30 * s_sym**2 * (1 - s_sym) ** 2
    lobe_mass_sym = sp.integrate(w_lobe_sym, (s_sym, 0, 1))
    F_left_sym = sp.integrate(w_lobe_sym, (s_sym, 0, s_sym))
    F_right_sym = sp.Rational(1, 2) + F_left_sym

    interval_orth: dict[int, sp.Expr] = {}
    for m_int in (0, 1, 2, 3):
        if m_int == 0:
            interval_orth[m_int] = sp.simplify(2 * lobe_mass_sym)
        else:
            anti_l = sp.exp(2 * sp.pi * sp.I * m_int * F_left_sym) / (2 * sp.pi * sp.I * m_int)
            anti_r = sp.exp(2 * sp.pi * sp.I * m_int * F_right_sym) / (2 * sp.pi * sp.I * m_int)
            val_l = sp.simplify(anti_l.subs(s_sym, 1) - anti_l.subs(s_sym, 0))
            val_r = sp.simplify(anti_r.subs(s_sym, 1) - anti_r.subs(s_sym, 0))
            interval_orth[m_int] = sp.simplify(val_l + val_r)

    z_q, w_q = np.polynomial.legendre.leggauss(quad_order)
    s_1d = 0.5 * (z_q + 1.0)
    w_1d = 0.5 * w_q
    lobe_wt = 15.0 * (s_1d**2) * ((1.0 - s_1d) ** 2) * w_1d
    F_lobe = 0.5 * (10.0 * s_1d**3 - 15.0 * s_1d**4 + 6.0 * s_1d**5)
    x_left = -2.0 + 1.5 * s_1d
    x_right = 0.5 + 1.5 * s_1d
    x_all = np.concatenate([x_left, x_right])
    wt_all = np.concatenate([lobe_wt, lobe_wt])
    F_all = np.concatenate([F_lobe, 0.5 + F_lobe])

    # Fibrewise clock on [-2, 2]: diag(1 + 0.5 x^2, 8 (1 + 0.5 x^2)), cap ell = 3.5, L = 4.0
    t_int = 1.0 + 0.5 * (x_all**2)
    ell_int = 3.5
    L_int = 4.0
    tau_int = L_int / (L_int + ell_int)
    psi0_int = np.sqrt(0.85) * np.exp(1j * 0.7 * x_all)
    psi1_int = np.sqrt(0.15) * np.exp(-1j * 1.1 * x_all)
    int_total_norm = float(np.sum(wt_all * (np.abs(psi0_int) ** 2 + np.abs(psi1_int) ** 2)))

    ns = np.arange(N_states, dtype=float)
    ph_int = np.exp(2j * np.pi * ns[:, None] * F_all[None, :])
    p0_int = ph_int * psi0_int[None, :]
    p1_int = ph_int * psi1_int[None, :]
    fp0_int = p0_int * np.sqrt(wt_all)[None, :]
    fp1_int = p1_int * np.sqrt(wt_all)[None, :]
    G_int = fp0_int.conj() @ fp0_int.T + fp1_int.conj() @ fp1_int.T
    int_gram_err = float(np.max(np.abs(G_int - np.eye(N_states))))

    B0_int = L_int / (L_int + t_int)
    B1_int = L_int / (L_int + 8.0 * t_int)
    b_int = float(np.sqrt(np.sum(wt_all * ((B0_int * np.abs(psi0_int)) ** 2 + (B1_int * np.abs(psi1_int)) ** 2))))
    int_comm_err = max(
        float(
            np.sqrt(
                np.sum(
                    wt_all
                    * (
                        np.abs(B0_int * p0_int[k] - ph_int[k] * (B0_int * psi0_int)) ** 2
                        + np.abs(B1_int * p1_int[k] - ph_int[k] * (B1_int * psi1_int)) ** 2
                    )
                )
            )
        )
        for k in range(N_states)
    )
    int_rank_lbs = {
        k: k * max(b_int**2 - tau_int**2, 0.0) / (1.0 - tau_int**2)
        for k in (4, 8, N_states)
    }

    # --- Part 2: Fixed-total-area d = 3 compact simplex Delta_A^2 ---
    u1, u2 = sp.symbols("u1 u2", positive=True)
    rho1_sym = 2 * sp.integrate(1, (u2, 0, 1 - u1))
    F_simplex_sym = sp.integrate(rho1_sym, (u1, 0, u1))
    simplex_cdf_diff = sp.simplify(F_simplex_sym - (1 - (1 - u1) ** 2))
    simplex_f0 = sp.simplify(F_simplex_sym.subs(u1, 0))
    simplex_f1 = sp.simplify(F_simplex_sym.subs(u1, 1))

    simplex_orth: dict[int, sp.Expr] = {}
    simplex_deriv_diffs: dict[int, sp.Expr] = {}
    for m_int in (0, 1, 2, 3):
        if m_int == 0:
            simplex_orth[m_int] = sp.integrate(rho1_sym, (u1, 0, 1))
        else:
            antideriv = sp.exp(2 * sp.pi * sp.I * m_int * F_simplex_sym) / (2 * sp.pi * sp.I * m_int)
            simplex_deriv_diffs[m_int] = sp.simplify(
                sp.diff(antideriv, u1) - sp.exp(2 * sp.pi * sp.I * m_int * F_simplex_sym) * rho1_sym
            )
            simplex_orth[m_int] = sp.simplify(antideriv.subs(u1, 1) - antideriv.subs(u1, 0))

    # 2D Duffy Gauss-Legendre map (u1, u2) = (s, (1 - s) t) on [0, 1]^2, Jacobian 2 (1 - s)
    S_grid, T_grid = np.meshgrid(s_1d, s_1d, indexing="ij")
    W_grid = 2.0 * (1.0 - S_grid) * np.outer(w_1d, w_1d)
    u1_g = S_grid
    u2_g = (1.0 - S_grid) * T_grid
    u3_g = 1.0 - u1_g - u2_g

    eps_w = np.array([1.2, 1.5, 4.0 * np.pi - 2.7])
    A_tot = 16.0 * np.pi
    eps_cut = 0.25
    a_u = np.sqrt(A_tot) * (
        np.sqrt(eps_w[0] * u1_g) + np.sqrt(eps_w[1] * u2_g) + np.sqrt(eps_w[2] * u3_g)
    )
    u_star = (1.0 - eps_cut) * A_tot / a_u
    u_star_min = float(np.min(u_star))
    u_star_max = float(np.max(u_star))
    u_star_cs_floor = (1.0 - eps_cut) * math.sqrt(A_tot / (4.0 * math.pi))

    ell = 1.15 * u_star_max
    L_res = 4.0
    tau = L_res / (L_res + ell)

    psi0 = np.sqrt(0.85) * np.exp(1j * (u1_g - u2_g))
    psi1 = np.sqrt(0.15) * np.exp(-1j * (2.0 * u1_g + u3_g))
    total_norm = float(np.sum(W_grid * (np.abs(psi0) ** 2 + np.abs(psi1) ** 2)))

    F_u = 1.0 - (1.0 - u1_g) ** 2
    phases = np.exp(2j * np.pi * ns[:, None, None] * F_u[None, :, :])
    probes0 = phases * psi0[None, :, :]
    probes1 = phases * psi1[None, :, :]

    flat_p0 = (probes0 * np.sqrt(W_grid)[None, :, :]).reshape(N_states, -1)
    flat_p1 = (probes1 * np.sqrt(W_grid)[None, :, :]).reshape(N_states, -1)
    G_simplex = flat_p0.conj() @ flat_p0.T + flat_p1.conj() @ flat_p1.T
    gram_err = float(np.max(np.abs(G_simplex - np.eye(N_states))))

    B0 = L_res / (L_res + u_star)
    B1 = L_res / (L_res + 7.0 * u_star)
    b_N = float(np.sqrt(np.sum(W_grid * ((B0 * np.abs(psi0)) ** 2 + (B1 * np.abs(psi1)) ** 2))))
    max_comm_err = max(
        float(
            np.sqrt(
                np.sum(
                    W_grid
                    * (
                        np.abs(B0 * probes0[k_idx] - phases[k_idx] * (B0 * psi0)) ** 2
                        + np.abs(B1 * probes1[k_idx] - phases[k_idx] * (B1 * psi1)) ** 2
                    )
                )
            )
        )
        for k_idx in range(N_states)
    )
    S_N = N_states * max(b_N**2 - tau**2, 0.0)
    rank_lb = S_N / (1.0 - tau**2)
    simplex_rank_lbs = {
        k: k * max(b_N**2 - tau**2, 0.0) / (1.0 - tau**2)
        for k in (4, 8, N_states)
    }

    # --- Part 3: Negative control — purely atomic measure 0.6 delta_{-1} + 0.4 delta_{+1} ---
    w_atom = np.array([0.6, 0.4])
    f_atom = np.array([0.0, 0.6])
    idx_a = np.arange(6, dtype=float)
    diff_a = idx_a[None, :] - idx_a[:, None]
    G_atom = np.sum(w_atom[None, None, :] * np.exp(2j * np.pi * diff_a[:, :, None] * f_atom[None, None, :]), axis=2)
    atom_evals = np.linalg.eigvalsh(G_atom)
    atom_rank = int(np.linalg.matrix_rank(G_atom, tol=1e-10))

    return {
        "interval_lobe_mass": lobe_mass_sym,
        "interval_F_plateau_left": sp.simplify(F_left_sym.subs(s_sym, 1)),
        "interval_F_plateau_right": sp.simplify(F_right_sym.subs(s_sym, 0)),
        "interval_F_end": sp.simplify(F_right_sym.subs(s_sym, 1)),
        "interval_orth": interval_orth,
        "int_total_norm": int_total_norm,
        "int_gram_err": int_gram_err,
        "int_comm_err": int_comm_err,
        "b_int": b_int,
        "tau_int": tau_int,
        "int_rank_lbs": int_rank_lbs,
        "simplex_cdf_diff": simplex_cdf_diff,
        "simplex_f0": simplex_f0,
        "simplex_f1": simplex_f1,
        "simplex_deriv_diffs": simplex_deriv_diffs,
        "simplex_orth": simplex_orth,
        "u_star_min": u_star_min,
        "u_star_max": u_star_max,
        "u_star_cs_floor": u_star_cs_floor,
        "ell": ell,
        "tau": tau,
        "total_norm": total_norm,
        "gram_err": gram_err,
        "b_N": b_N,
        "max_comm_err": max_comm_err,
        "S_N": S_N,
        "rank_lb": rank_lb,
        "simplex_rank_lbs": simplex_rank_lbs,
        "atom_rank": atom_rank,
        "atom_zero_eigs_max": float(np.max(np.abs(atom_evals[:4]))),
        "atom_pos_eigs_min": float(atom_evals[4]),
        "atom_trace": float(np.sum(atom_evals)),
    }


def compact_support_weyl_probe_lattices() -> dict[str, Any]:
    """Verify fixed Weyl momentum-shift probes U_{j s} = exp(i j s x) on [-M, M]
    without any Omega-dependent CDF:
      1. Fejer (triangular) density w_Fej(x) = (1/M)(1 - |x|/M)_+:
         - Exact SymPy mass, FT sinc(M xi / (2 pi))^2, and Schur spacing identity;
         - Exact Nyquist lattice s = 2 pi / M gives G^{(k)} = I_k (eta = 0);
         - Off-lattice spacing s_* = 2 pi / (M sqrt(3 eta)) guarantees ||G^{(k)}|| <= 1 + eta;
         - Direct Gauss-Legendre k = 8 cross-check + compressed 0.35 s_* control.
      2. Hann / W^{2,1}((-M, M)) smooth density w_Hann(x) = (1/(2M))(1 + cos(pi x / M)):
         - Exact SymPy mass, boundary vanishing w(+-M) = w'(+-M) = 0, FT, and ||w''||_{L^1} = 2 pi / M^2;
         - Uniform spacing s_* = pi sqrt(||w''||_{L^1} / (3 eta)) guarantees ||G^{(k)}|| <= 1 + eta;
         - Direct Gauss-Legendre k = 8 cross-check + compressed 0.30 s_* control.
      3. Discontinuous L^infty([-M, M]) step w_step(x) = (1/(2M))(1 + (1/2) sign(x)):
         - Exact SymPy Fourier coefficients at s = pi / M: 1 at m = 0, i / (pi m) for odd m, 0 for nonzero even m;
         - Exact sharp Poisson-lattice ceiling ||G^{(k)}|| <= 2 M ||w||_infty = 1.5 across k = 4..64
           (approaching 1.5 monotonically from below, cross-checked against Gauss-Legendre at k = 8);
         - Negative control: off-lattice s = sqrt(2) pi / M retains slow O(1/|m|) tails.
    """
    x_s, M_s, xi_s, eta_s = sp.symbols("x M xi eta", positive=True)

    # 1. Fejer SymPy identities
    w_fejer_pos = (1 - x_s / M_s) / M_s
    fejer_mass = 2 * sp.integrate(w_fejer_pos, (x_s, 0, M_s))
    ft_fejer = 2 * sp.integrate(w_fejer_pos * sp.cos(xi_s * x_s), (x_s, 0, M_s))
    ft_fejer_exp = (sp.sin(M_s * xi_s / 2) / (M_s * xi_s / 2)) ** 2
    fejer_ft_diff = sp.simplify(ft_fejer - ft_fejer_exp)
    s_fejer_sym = 2 * sp.pi / (M_s * sp.sqrt(3 * eta_s))
    fejer_schur_diff = sp.simplify(2 * (4 / (M_s**2 * s_fejer_sym**2)) * (sp.pi**2 / 6) - eta_s)

    # 2. Hann SymPy identities
    w_hann = (1 + sp.cos(sp.pi * x_s / M_s)) / (2 * M_s)
    hann_mass = sp.integrate(w_hann, (x_s, -M_s, M_s))
    hann_bdy_val = sp.simplify(w_hann.subs(x_s, M_s))
    hann_bdy_deriv = sp.simplify(sp.diff(w_hann, x_s).subs(x_s, M_s))
    ft_hann_direct = (
        sp.sin(M_s * xi_s) / (M_s * xi_s)
        + sp.sin(sp.pi + M_s * xi_s) / (2 * (sp.pi + M_s * xi_s))
        + sp.sin(sp.pi - M_s * xi_s) / (2 * (sp.pi - M_s * xi_s))
    )
    ft_hann_exp = sp.sin(M_s * xi_s) / (M_s * xi_s * (1 - (M_s * xi_s / sp.pi) ** 2))
    hann_ft_diff = sp.simplify(sp.trigsimp(ft_hann_direct - ft_hann_exp))
    w_hann_pp = sp.diff(w_hann, x_s, 2)
    hann_pp_L1 = 4 * sp.integrate(sp.Abs(w_hann_pp), (x_s, 0, M_s / 2))
    hann_pp_L1_diff = sp.simplify(hann_pp_L1 - 2 * sp.pi / M_s**2)

    # 3. Discontinuous step SymPy Fourier coefficients at s = pi / M
    step_ft_exact: dict[int, sp.Expr] = {}
    for m_i in (0, 1, 2, 3, 4):
        xi_m = m_i * sp.pi / M_s
        val_neg = sp.integrate(sp.Rational(1, 4) / M_s * sp.exp(sp.I * xi_m * x_s), (x_s, -M_s, 0))
        val_pos = sp.integrate(sp.Rational(3, 4) / M_s * sp.exp(sp.I * xi_m * x_s), (x_s, 0, M_s))
        step_ft_exact[m_i] = sp.simplify(val_neg + val_pos)

    # --- Numerical verification across k in {4, 8, 16, 32, 64} ---
    M_num = 2.5
    ks = (4, 8, 16, 32, 64)

    # Composite Gauss-Legendre grid on [-M, 0] and [0, M] for independent Gram cross-checks at k = 8
    zg, wg = np.polynomial.legendre.leggauss(120)
    x_neg = -0.5 * M_num * (1.0 - zg)
    x_pos = 0.5 * M_num * (1.0 + zg)
    w_half = 0.5 * M_num * wg
    x_gl = np.concatenate([x_neg, x_pos])
    w_gl = np.concatenate([w_half, w_half])
    idx8 = np.arange(8, dtype=float)

    # Fejer Nyquist + off-lattice
    s_fejer_nyq = 2.0 * np.pi / M_num
    eta_fejer = 0.25
    s_fejer_off = 2.0 * np.pi / (M_num * np.sqrt(3.0 * eta_fejer))
    fejer_nyq_errs = []
    fejer_off_norms = []
    for k in ks:
        idx = np.arange(k, dtype=float)
        diff = idx[:, None] - idx[None, :]
        G_nyq = np.sinc((M_num * s_fejer_nyq * diff) / (2.0 * np.pi)) ** 2
        fejer_nyq_errs.append(float(np.max(np.abs(G_nyq - np.eye(k)))))
        G_off = np.sinc((M_num * s_fejer_off * diff) / (2.0 * np.pi)) ** 2
        fejer_off_norms.append(float(np.linalg.eigvalsh(G_off)[-1]))
        if k == 8:
            w_f_gl = (1.0 - np.abs(x_gl) / M_num) / M_num
            E_f = np.exp(1j * s_fejer_off * idx8[:, None] * x_gl[None, :])
            G_f_gl = (E_f * (w_f_gl * w_gl)[None, :]) @ E_f.conj().T
            fejer_gl_cross_err = float(np.max(np.abs(G_f_gl - G_off)))

    idx32 = np.arange(32, dtype=float)
    diff32 = idx32[:, None] - idx32[None, :]
    G_fejer_bad = np.sinc((M_num * 0.35 * s_fejer_off * diff32) / (2.0 * np.pi)) ** 2
    fejer_bad_norm = float(np.linalg.eigvalsh(G_fejer_bad)[-1])

    # Hann W^{2,1} lattice
    eta_hann = 0.15
    hann_pp_L1_num = 2.0 * np.pi / (M_num**2)
    s_hann_star = float(np.pi * np.sqrt(hann_pp_L1_num / (3.0 * eta_hann)))
    hann_norms = []
    for k in ks:
        idx = np.arange(k, dtype=float)
        diff = idx[:, None] - idx[None, :]
        u = M_num * s_hann_star * diff
        G_h = np.ones((k, k), dtype=float)
        nz = diff != 0
        G_h[nz] = np.sin(u[nz]) / (u[nz] * (1.0 - (u[nz] / np.pi) ** 2))
        hann_norms.append(float(np.linalg.eigvalsh(G_h)[-1]))
        if k == 8:
            w_h_gl = (1.0 + np.cos(np.pi * x_gl / M_num)) / (2.0 * M_num)
            E_h = np.exp(1j * s_hann_star * idx8[:, None] * x_gl[None, :])
            G_h_gl = (E_h * (w_h_gl * w_gl)[None, :]) @ E_h.conj().T
            hann_gl_cross_err = float(np.max(np.abs(G_h_gl - G_h)))

    u_bad = M_num * (0.30 * s_hann_star) * diff32
    G_hann_bad = np.ones((32, 32), dtype=float)
    nz32 = diff32 != 0
    G_hann_bad[nz32] = np.sin(u_bad[nz32]) / (u_bad[nz32] * (1.0 - (u_bad[nz32] / np.pi) ** 2))
    hann_bad_norm = float(np.linalg.eigvalsh(G_hann_bad)[-1])

    # Discontinuous L^infty step at s = pi / M: G_{j,l} = int w(x) e^{i (j - l) (pi/M) x} dx
    # Exact: G_{j,l} = 1 (j == l), i / (pi (j - l)) for (j - l) odd, 0 for nonzero even (j - l)
    step_poisson_norms = []
    s_step_lat = np.pi / M_num
    for k in ks:
        idx = np.arange(k, dtype=int)
        diff_i = idx[:, None] - idx[None, :]
        G_st = np.eye(k, dtype=complex)
        odd_mask = (diff_i != 0) & (np.abs(diff_i) % 2 == 1)
        G_st[odd_mask] = 1j / (np.pi * diff_i[odd_mask])
        step_poisson_norms.append(float(np.linalg.eigvalsh(G_st)[-1]))
        if k == 8:
            w_st_gl = np.concatenate(
                [np.full_like(x_neg, 0.25 / M_num), np.full_like(x_pos, 0.75 / M_num)]
            )
            E_st = np.exp(1j * s_step_lat * idx8[:, None] * x_gl[None, :])
            G_st_gl = (E_st * (w_st_gl * w_gl)[None, :]) @ E_st.conj().T
            step_gl_cross_err = float(np.max(np.abs(G_st_gl - G_st)))

    # Negative control: discontinuous step at off-lattice s = sqrt(2) pi / M shows O(1/|m|) tails
    s_off_step = np.sqrt(2.0) * np.pi / M_num
    off_step_tails = []
    for m in (1, 10, 50, 200):
        xi_v = m * s_off_step
        val = (
            np.sin(M_num * xi_v) / (M_num * xi_v)
            + 0.5j * (1.0 - np.cos(M_num * xi_v)) / (M_num * xi_v)
        )
        off_step_tails.append(float(abs(val)))

    return {
        "fejer_mass": fejer_mass,
        "fejer_ft_diff": fejer_ft_diff,
        "fejer_schur_diff": fejer_schur_diff,
        "hann_mass": hann_mass,
        "hann_bdy_val": hann_bdy_val,
        "hann_bdy_deriv": hann_bdy_deriv,
        "hann_ft_diff": hann_ft_diff,
        "hann_pp_L1_diff": hann_pp_L1_diff,
        "step_ft_exact": step_ft_exact,
        "ks": ks,
        "fejer_nyq_errs": fejer_nyq_errs,
        "eta_fejer": eta_fejer,
        "fejer_off_norms": fejer_off_norms,
        "fejer_gl_cross_err": fejer_gl_cross_err,
        "fejer_bad_norm": fejer_bad_norm,
        "eta_hann": eta_hann,
        "hann_norms": hann_norms,
        "hann_gl_cross_err": hann_gl_cross_err,
        "hann_bad_norm": hann_bad_norm,
        "step_poisson_norms": step_poisson_norms,
        "step_gl_cross_err": step_gl_cross_err,
        "step_poisson_ceiling": 1.5,
        "off_step_tails": off_step_tails,
    }


# ---------------------------------------------------------------------------
# 1b. Compact Symplectic Phase Space: Weighted Bergman-Toeplitz A^2_alpha(D_R)
# ---------------------------------------------------------------------------


def weighted_bergman_symbolic() -> dict[str, Any]:
    """Symbolically verify all structural identities on A^2_alpha(D_R):
      1. Exact reproducing-kernel localization identity:
         |1 - rho u conj(u0)|^2 - rho |u - u0|^2 = (1 - rho)(1 - rho |u|^2).
      2. Exact radial Toeplitz eigenvalues for f_0 + c_1 |z|^2 and interior-dip f_dip.
      3. Direct 2D polar integration of anisotropic symbol f_aniso(z) = delta + (Im z)^2
         verifying diagonal, zero (m -> m+1), and Jacobi (m -> m+2) matrix elements.
      4. Exact hyperbolic subdisk trace integral Tr(T_{1_{D_{r0}}}) = (alpha + 1) r0^2 / (R^2 - r0^2).
      5. Exact infinite-product polydisk ground-state offset and mode-2 spectral ceiling.
    """
    R, alpha, rho = sp.symbols("R alpha rho", positive=True)
    ux, uy, th = sp.symbols("ux uy th", real=True)
    u = ux + sp.I * uy
    u0 = sp.cos(th) + sp.I * sp.sin(th)
    lhs = sp.expand(
        sp.re((1 - rho * u * sp.conjugate(u0)) * sp.conjugate(1 - rho * u * sp.conjugate(u0)))
        - rho * ((ux - sp.cos(th)) ** 2 + (uy - sp.sin(th)) ** 2)
    )
    rhs = sp.expand((1 - rho) * (1 - rho * (ux**2 + uy**2)))
    kernel_den_diff = sp.simplify(sp.trigsimp(lhs - rhs))

    # Radial moments M_k = int_0^1 (alpha + 1) (1 - t)^alpha t^k dt for k = 0..6 (computed once)
    t = sp.Symbol("t", positive=True)
    f0, c1, c2, ell, delta_s = sp.symbols("f0 c1 c2 ell delta", real=True)
    M_mom = [sp.simplify(sp.integrate((alpha + 1) * (1 - t) ** alpha * t**k, (t, 0, 1))) for k in range(7)]
    rad_checks = []
    dip_checks = []
    for m_val in (0, 1, 2, 3, 4):
        norm_m = M_mom[m_val]
        # f(z) = f0 + c1 R^2 t
        num_lin = f0 * M_mom[m_val] + c1 * R**2 * M_mom[m_val + 1]
        lam_lin = sp.simplify(num_lin / norm_m)
        exp_lin = f0 + c1 * R**2 * (m_val + 1) / (m_val + alpha + 2)
        rad_checks.append(sp.simplify(lam_lin - exp_lin))

        # f_dip(z) = ell + c1 R^2 (1 - t) - c2 R^4 (1 - t)^2
        #          = (ell + c1 R^2 - c2 R^4) + (-c1 R^2 + 2 c2 R^4) t - c2 R^4 t^2
        num_dip = (
            (ell + c1 * R**2 - c2 * R**4) * M_mom[m_val]
            + (-c1 * R**2 + 2 * c2 * R**4) * M_mom[m_val + 1]
            - c2 * R**4 * M_mom[m_val + 2]
        )
        lam_dip = sp.simplify(num_dip / norm_m)
        exp_dip = (
            ell
            + c1 * R**2 * (alpha + 1) / (m_val + alpha + 2)
            - c2 * R**4 * (alpha + 1) * (alpha + 2) / ((m_val + alpha + 2) * (m_val + alpha + 3))
        )
        dip_checks.append(sp.simplify(lam_dip - exp_dip))

    # Direct 2D polar integration of f_aniso(z) = delta + (Im z)^2 in orthonormal monomial basis e_m
    phi_p = sp.Symbol("phi_p", real=True)
    ang0 = sp.integrate(sp.sin(phi_p) ** 2, (phi_p, 0, 2 * sp.pi)) / (2 * sp.pi)
    ang1 = sp.integrate(sp.exp(-sp.I * phi_p) * sp.sin(phi_p) ** 2, (phi_p, 0, 2 * sp.pi)) / (2 * sp.pi)
    ang2 = sp.integrate(sp.exp(-2 * sp.I * phi_p) * sp.sin(phi_p) ** 2, (phi_p, 0, 2 * sp.pi)) / (2 * sp.pi)
    aniso_diag_checks = []
    aniso_off1_checks = []
    aniso_off2_checks = []
    for m_val in (0, 1, 2):
        diag_val = sp.simplify(delta_s + R**2 * ang0 * M_mom[m_val + 1] / M_mom[m_val])
        diag_exp = delta_s + (R**2 / 2) * (m_val + 1) / (m_val + alpha + 2)
        aniso_diag_checks.append(sp.simplify(diag_val - diag_exp))

        # Off-diagonal m -> m+1 vanishes by angular symmetry
        aniso_off1_checks.append(sp.simplify(ang1))

        # Off-diagonal m -> m+2: radial factor is t^{(m + m+2)/2 + 1} = t^{m+2}
        off2_val = sp.simplify(R**2 * ang2 * M_mom[m_val + 2] / sp.sqrt(M_mom[m_val] * M_mom[m_val + 2]))
        off2_exp = -(R**2 / 4) * sp.sqrt(
            sp.Integer((m_val + 1) * (m_val + 2)) / ((m_val + alpha + 2) * (m_val + alpha + 3))
        )
        aniso_off2_checks.append(sp.simplify(off2_val - off2_exp))

    # Hyperbolic trace integral for subdisk r0 < R: (alpha + 1) int_0^{(r0/R)^2} (1 - u)^{-2} du
    u_int, r0 = sp.symbols("u_int r0", positive=True)
    s_lim = sp.Symbol("s_lim", positive=True)
    hyp_integral = sp.integrate((alpha + 1) / (1 - u_int) ** 2, (u_int, 0, s_lim))
    hyp_vol_diff = sp.simplify(
        hyp_integral.subs(s_lim, (r0 / R) ** 2) - (alpha + 1) * r0**2 / (R**2 - r0**2)
    )

    # Exact infinite-product polydisk ground offset for R_j = 2^{-j}, c_j = 1, alpha = 3, delta = 1/5
    j_sym = sp.Symbol("j", integer=True, positive=True)
    all_ground = sp.summation(sp.Rational(1, 5) * sp.Rational(1, 4) ** j_sym, (j_sym, 1, sp.oo))
    polydisk_ground_exact = sp.simplify(sp.Rational(1, 5) + all_ground - sp.Rational(1, 5) * sp.Rational(1, 16))
    polydisk_sup_exact = sp.simplify(polydisk_ground_exact + sp.Rational(1, 16))

    return {
        "kernel_den_diff": kernel_den_diff,
        "rad_checks": rad_checks,
        "dip_checks": dip_checks,
        "aniso_diag_checks": aniso_diag_checks,
        "aniso_off1_checks": aniso_off1_checks,
        "aniso_off2_checks": aniso_off2_checks,
        "hyp_vol_diff": hyp_vol_diff,
        "polydisk_ground_exact": polydisk_ground_exact,
        "polydisk_sup_exact": polydisk_sup_exact,
    }


def bergman_boundary_dichotomy_certified(dps: int = 60) -> dict[str, Any]:
    """Outward-rounded 60-dps mpmath.iv certification of the exact boundary-symbol
    dichotomy on A^2_alpha(D_R) at R = 2, alpha = 3:
      1. Geometric Weyl sequence w_n = R (1 - 0.08^n) (n = 4..13, N = 10 states) on
         f_aniso(z) = 0.5 + (Im z)^2 (ker T = {0}): certifies ||G^{(10)} - I_10|| < 0.08,
         monotone decaying residuals ||(T - 0.5 I) k_{w_n}|| -> 0, and a direct
         infinite-dimensional Rayleigh-Ritz upper bound < 1.0 proving rank >= 10
         (and arbitrarily large by shifting the starting index).
      2. Exact radial coercive finite ranks (1 + |z|^2 at ell = 3.5 -> rank 6;
         2 + |z|^2 at ell = 5.0 -> rank 12 <= 196 trace ceiling) plus direct subdisk
         trace-series verification at r0^2 = 2.0.
      3. Critical boundary-touching trichotomy min_{partial D_2} f = ell = 5:
         - f_below = 5 - (4 - |z|^2): all eigenvalues < 5 (rank = infinity);
         - f_above = 5 + (4 - |z|^2): all eigenvalues > 5 (rank = 0);
         - f_dip   = 5 + (4 - |z|^2) - (1/2) (4 - |z|^2)^2 (min = 1 > 0 on D_2):
           exact finite nonzero rank = 5 (lam_3 < 5 = lam_4 < lam_5).
      4. Anisotropic tridiagonal matrix finite sections (N = 20, 60, 150) confirming
         lam_min > 0.5 while count <= 1.0 grows strictly (6 -> 16 -> 36).
      5. Compact polydisk prod_{j >= 1} D_{2^{-j}} with c_j = 1 > 0 everywhere:
         60-dps mpmath.iv verifies mode-2 eigenvalues stay strictly below 19/60 < 0.5.
      6. Ageev P16 (arXiv:2612.37643v1) truncated-Gaussian disk checks at b = 0.3:
         - Sec. 3.1 Eqs. (3.4), (3.8): radial moment ratios r_l = m_{l+1}(b)/m_l(b)
           strictly increase toward b with exact variance step r_{l+1} - r_l = Var_l(s)/r_l;
         - Sec. 4.3 Eqs. (4.12)-(4.13): boundary-concentrating polynomials
           F_m(z) = C_m ((1 + z / sqrt(b))/2)^m drive <F_m, T_{(Im z)^2} F_m> -> 0.
    """
    old_iv_dps = mp.iv.dps
    try:
        with mp.workdps(dps):
            mp.iv.dps = dps

            R_iv = _to_exact_iv(2)
            alpha_iv = _to_exact_iv(3)
            R_num = 2.0
            alpha_num = 3.0

            # --- 1. Geometric Weyl sequence Gram matrix & Rayleigh-Ritz certificate on f_aniso ---
            eps_iv = _to_exact_iv(Fraction(8, 100))
            n_start = 4
            N_weyl = 10
            rhos_iv = [mp.iv.mpf(1) - eps_iv**n for n in range(n_start, n_start + N_weyl)]

            off_diag_sum_max_iv = mp.iv.mpf(0)
            for i in range(N_weyl):
                row_off = mp.iv.mpf(0)
                for j in range(N_weyl):
                    if i == j:
                        continue
                    num = (
                        (mp.iv.mpf(1) - rhos_iv[i] ** 2) * (mp.iv.mpf(1) - rhos_iv[j] ** 2)
                    ) ** ((alpha_iv + mp.iv.mpf(2)) / mp.iv.mpf(2))
                    den = (mp.iv.mpf(1) - rhos_iv[i] * rhos_iv[j]) ** (alpha_iv + mp.iv.mpf(2))
                    row_off += abs(num / den)
                if _iv_hi(row_off) > _iv_hi(off_diag_sum_max_iv):
                    off_diag_sum_max_iv = row_off
            weyl_gram_dev_ub = _iv_hi(off_diag_sum_max_iv)

            # Rigorous analytic bound on ||(T_{f_aniso} - delta I) k_{rho R}||:
            # Using |1 - rho u|^2 >= rho |u - 1|^2 and balancing at delta_cut = ratio^{5/14}.
            weyl_res_records = []
            max_res_ub_iv = mp.iv.mpf(0)
            for idx_w, n_idx in enumerate(range(n_start, n_start + N_weyl)):
                rho_v = rhos_iv[idx_w]
                ratio_iv = (mp.iv.mpf(1) - rho_v**2) / rho_v
                delta_cut_iv = ratio_iv ** (mp.iv.mpf(5) / mp.iv.mpf(14))
                res_sq_ub_iv = (R_iv**4) * (
                    delta_cut_iv**4 + (ratio_iv / (delta_cut_iv**2)) ** (alpha_iv + mp.iv.mpf(2))
                )
                res_iv = mp.iv.sqrt(res_sq_ub_iv)
                if _iv_hi(res_iv) > _iv_hi(max_res_ub_iv):
                    max_res_ub_iv = res_iv
                weyl_res_records.append(
                    {
                        "n": n_idx,
                        "rho_lo": float(_iv_lo(rho_v)),
                        "res_ub": float(_iv_hi(res_iv)),
                    }
                )

            # Direct Rayleigh-Ritz ceiling on V_10 = span{k_{w_n}}:
            # <v, T_{f_aniso} v> <= delta + sqrt(N / (1 - eta)) * max_n res_n
            rr_iv = _to_exact_iv(Fraction(1, 2)) + mp.iv.sqrt(
                _to_exact_iv(N_weyl) / (mp.iv.mpf(1) - off_diag_sum_max_iv)
            ) * max_res_ub_iv
            weyl_rayleigh_ritz_ub = float(_iv_hi(rr_iv))

            # --- 2. Exact radial coercive finite ranks & hyperbolic trace ceiling ---
            eigs_A = [1.0 + 4.0 * (m + 1) / (m + 5) for m in range(50)]
            rank_A_exact = sum(1 for x in eigs_A if x <= 3.5)
            rank_A_formula = math.floor(((3.5 - 1.0) / (5.0 - 3.5)) * (alpha_num + 1.0))

            eigs_B = [2.0 + 4.0 * (m + 1) / (m + 5) for m in range(100)]
            rank_B_exact = sum(1 for x in eigs_B if x <= 5.0)
            rank_B_formula = math.floor(((5.0 - 2.0) / (6.0 - 5.0)) * (alpha_num + 1.0))
            trace_B_ceiling = (2.0 * 3.5 / (6.0 - 5.0)) * (alpha_num + 1.0) * (3.5 / (4.0 - 3.5))

            # Direct series verification of Tr(T_{1_{D_{r0}}}) at r0^2 = 2.0, R^2 = 4.0 (s0 = 1/2):
            # <e_m, 1_{t <= s0} e_m> = (m + alpha + 1 choose m) * (alpha + 1) * int_0^{s0} (1-t)^alpha t^m dt
            s0 = mp.mpf("0.5")
            subdisk_trace_sum = mp.mpf(0)
            for m_val in range(160):
                # Beta incomplete integral for alpha = 3: (1-t)^3 = 1 - 3t + 3t^2 - t^3
                int_val = (
                    s0 ** (m_val + 1) / (m_val + 1)
                    - 3 * s0 ** (m_val + 2) / (m_val + 2)
                    + 3 * s0 ** (m_val + 3) / (m_val + 3)
                    - s0 ** (m_val + 4) / (m_val + 4)
                )
                binom_w = mp.mpf((m_val + 1) * (m_val + 2) * (m_val + 3) * (m_val + 4)) / mp.mpf(6)
                subdisk_trace_sum += binom_w * int_val
            subdisk_trace_exact = (alpha_num + 1.0) * 2.0 / (4.0 - 2.0)

            # --- 3. Critical boundary-touching trichotomy min_{partial D_2} f = ell = 5 ---
            eigs_below_iv = [
                _to_exact_iv(5) - _to_exact_iv(16) / _to_exact_iv(m + 5) for m in range(40)
            ]
            all_strictly_below = all(_iv_hi(x) < mp.mpf(5) for x in eigs_below_iv)

            eigs_above_iv = [
                _to_exact_iv(5) + _to_exact_iv(16) / _to_exact_iv(m + 5) for m in range(40)
            ]
            all_strictly_above = all(_iv_lo(x) > mp.mpf(5) for x in eigs_above_iv)

            # f_dip(z) = 5 + (4 - |z|^2) - (1/2) (4 - |z|^2)^2 >= 1 on D_2
            eigs_dip_iv = [
                _to_exact_iv(5)
                + _to_exact_iv(16) / _to_exact_iv(m + 5)
                - _to_exact_iv(160) / _to_exact_iv((m + 5) * (m + 6))
                for m in range(30)
            ]
            dip_count_le_5 = sum(1 for x in eigs_dip_iv if _iv_lo(x) <= mp.mpf(5))
            dip_m3_hi = float(_iv_hi(eigs_dip_iv[3]))
            dip_m4_lo = float(_iv_lo(eigs_dip_iv[4]))
            dip_m4_hi = float(_iv_hi(eigs_dip_iv[4]))
            dip_m5_lo = float(_iv_lo(eigs_dip_iv[5]))

            # --- 4. Anisotropic non-radial tridiagonal finite sections (delta = 0.5, ker T = {0}) ---
            delta_aniso = 0.5
            aniso_counts: dict[int, int] = {}
            aniso_lam_min: dict[int, float] = {}
            for N_tr in (20, 60, 150):
                m_idx = np.arange(N_tr, dtype=float)
                diag = delta_aniso + (R_num**2 / 2.0) * (m_idx + 1.0) / (m_idx + alpha_num + 2.0)
                off2 = -(R_num**2 / 4.0) * np.sqrt(
                    (m_idx[:-2] + 1.0)
                    * (m_idx[:-2] + 2.0)
                    / ((m_idx[:-2] + alpha_num + 2.0) * (m_idx[:-2] + alpha_num + 3.0))
                )
                T_mat = np.diag(diag) + np.diag(off2, 2) + np.diag(off2, -2)
                evals = np.linalg.eigvalsh(T_mat)
                aniso_lam_min[N_tr] = float(evals[0])
                aniso_counts[N_tr] = int(np.sum(evals <= 1.0))

            # --- 5. Compact polydisk prod_{j >= 1} D_{2^{-j}} (60-dps mpmath.iv) ---
            # Exact infinite-product ground offset 61/240 + mode-2 radial excitation (1/16)*(m+1)/(m+5)
            polydisk_eigs_iv = [
                _to_exact_iv(Fraction(61, 240))
                + _to_exact_iv(Fraction(1, 16)) * _to_exact_iv(m + 1) / _to_exact_iv(m + 5)
                for m in range(50)
            ]
            polydisk_mode2_max_hi = float(max(_iv_hi(x) for x in polydisk_eigs_iv))

            # --- 6. Ageev P16 (arXiv:2612.37643v1) Sec. 3.1 & Sec. 4.3 comparators ---
            b_ageev = mp.mpf("0.3")
            ageev_ratios = []
            ageev_var_step_errs = []
            for l_deg in (0, 2, 5, 10, 20):
                ml = mp.gammainc(l_deg + 1, 0, b_ageev)
                ml1 = mp.gammainc(l_deg + 2, 0, b_ageev)
                ml2 = mp.gammainc(l_deg + 3, 0, b_ageev)
                rl = ml1 / ml
                rl1 = ml2 / ml1
                var_l = (ml2 / ml) - rl**2
                ageev_ratios.append(float(rl))
                ageev_var_step_errs.append(float(abs((rl1 - rl) - var_l / rl)))

            # P16 Eq. (4.13) boundary-concentrating holomorphic polynomial F_m(z) = C_m ((1 + z/sqrt(b))/2)^m
            # Check <F_m, T_{(Im z)^2} F_m> on the truncated-Gaussian disk |z|^2 <= b (b = 0.3)
            b_f = 0.3
            z_rad, w_rad = np.polynomial.legendre.leggauss(48)
            s_rad = 0.5 * b_f * (z_rad + 1.0)
            wt_rad = 0.5 * b_f * w_rad * np.exp(-s_rad)
            n_th = 96
            th_grid = np.linspace(0.0, 2.0 * np.pi, n_th, endpoint=False)
            dth = 2.0 * np.pi / n_th
            S_ag, TH_ag = np.meshgrid(s_rad, th_grid, indexing="ij")
            WT_ag = wt_rad[:, None] * dth
            z_ag = np.sqrt(S_ag) * np.exp(1j * TH_ag)
            im2_ag = (np.imag(z_ag)) ** 2
            base_poly = 0.5 * (1.0 + z_ag / math.sqrt(b_f))
            ageev_poly_exp = []
            for m_deg in (2, 6, 14, 30):
                psi_sq = np.abs(base_poly) ** (2 * m_deg)
                num_p = float(np.sum(WT_ag * im2_ag * psi_sq))
                den_p = float(np.sum(WT_ag * psi_sq))
                ageev_poly_exp.append(num_p / den_p)
    finally:
        mp.iv.dps = old_iv_dps

    return {
        "weyl_gram_dev_ub": float(weyl_gram_dev_ub),
        "weyl_res_records": weyl_res_records,
        "weyl_rayleigh_ritz_ub": weyl_rayleigh_ritz_ub,
        "rank_A_exact": rank_A_exact,
        "rank_A_formula": rank_A_formula,
        "rank_B_exact": rank_B_exact,
        "rank_B_formula": rank_B_formula,
        "trace_B_ceiling": trace_B_ceiling,
        "subdisk_trace_err": float(abs(float(subdisk_trace_sum) - subdisk_trace_exact)),
        "all_strictly_below": all_strictly_below,
        "all_strictly_above": all_strictly_above,
        "dip_count_le_5": dip_count_le_5,
        "dip_m3_hi": dip_m3_hi,
        "dip_m4_lo": dip_m4_lo,
        "dip_m4_hi": dip_m4_hi,
        "dip_m5_lo": dip_m5_lo,
        "aniso_lam_min": aniso_lam_min,
        "aniso_counts": aniso_counts,
        "polydisk_mode2_max_hi": polydisk_mode2_max_hi,
        "b_ageev": float(b_ageev),
        "ageev_ratios": ageev_ratios,
        "ageev_var_step_max_err": max(ageev_var_step_errs),
        "ageev_poly_exp": ageev_poly_exp,
    }
