"""Pytest Layer 1 witnesses for Audit 37 Module 1: extremal area, gauge invariance, and bare-area accounting."""

from __future__ import annotations

import numpy as np
import sympy as sp
from sympy import Rational as R, diff, exp, log, pi, simplify, sin

from extremal_area_schur_and_gauge import (
    _eval_F_emb_grid_talbot,
    _schwarzschild_stretched_grid,
    bare_contraction_blind_identity_and_countertest,
    independent_F_emb_analytic_derivations,
    numerical_3grid_F_emb_convergence,
    schwarzschild_near_horizon_and_fermi_area,
    slaved_vs_integrated_brane_prescriptions,
    two_parameter_gauge_invariance,
)


def test_fermi_schwarzschild_quartic_metric_extremal_area_and_ckv_zero_modes():
    """Certify exact R_s^2 = b^2 + r^2/2 + r^4/(48 b^2), Area^{(2)}, Ward identity, and 6-zero-mode CKV."""
    res = schwarzschild_near_horizon_and_fermi_area()
    r, b = res["r_symbol"], res["b_symbol"]

    # Exact ODE-derived metric expansion with positive +1/48 quartic term in R_s^2
    assert simplify(res["Rs_exact"] - (b + r**2 / (4 * b) - r**4 / (48 * b**3) + R(11, 2880) * r**6 / b**5)) == 0
    assert simplify(res["Rs2_exact"] - (b**2 + r**2 / 2 + r**4 / (48 * b**2))) == 0
    assert simplify(res["f_exact"] - (r - r**3 / (6 * b**2) + R(11, 240) * r**5 / b**4)) == 0
    assert res["Rs_exact_ode_residual"] == 0
    # Negative control: wrong -1/48 sign in R_s^2 MUST fail the Schwarzschild ODE with exact residual -r^4/(4 b^2)
    assert res["Rs_wrong_ode_residual"] != 0
    assert simplify(res["Rs_wrong_ode_residual"] - (-r**4 / (4 * b**2))) == 0

    # Ricci-flat Fermi bolt geometry & orthonormal sectional curvatures
    assert res["Ric0"] == sp.zeros(4, 4)
    assert res["sectionals"] == (1 / b**2, -1 / (2 * b**2), -1 / (2 * b**2), 1 / b**2)

    # Exact Area[g + e*h, X + e*xi] second variation: first variation a1, 2D trace cancellation, Jacobi operator, mixed IBP
    assert res["d0"] == 1
    assert res["a0"] == 1
    a1_syms = {s.name: s for s in res["a1"].free_symbols}
    th_s, ph_s = a1_syms["theta"], a1_syms["phi"]
    h22_f = sp.Function("h22")(th_s, ph_s)
    h33_f = sp.Function("h33")(th_s, ph_s)
    assert simplify(res["a1"] - (h22_f / (2 * b**2) + h33_f / (2 * b**2 * sin(th_s) ** 2))) == 0
    assert res["a2_metric_residual"] == 0
    assert res["a2_metric_trace_free"] == 0
    assert res["a2_xi_residual"] == 0
    assert res["mixed_ibp_residual"] == 0

    # Curved Ward identity P = G - div_perp P_A and normal diffeomorphism equivariance P L v = -J v^perp|_S
    assert res["ward_res_a0"] == 0
    assert res["ward_res_a1"] == 0
    assert res["h_AB_at_S"] == sp.zeros(2, 2)
    assert res["dH0_plus_J_v0"] == 0
    assert res["k2_minus_Lv"] == 0

    # Exact 6-zero-mode S^2 CKV operator: 3 polar + 3 axial at l = 1 => a_2' = 8/3 - 6 = -10/3 (NOT -1/3)
    assert res["ckv_th_residual"] == 0
    assert res["ckv_ph_residual"] == 0
    assert res["ckv_polar_l1_zero"] == (0, 0)
    assert res["ckv_axial_l1_zero"] == (0, 0)
    assert res["ckv_polar_l2_eigenvalue"] == 4
    a2_tab = res["a2_table"]
    assert a2_tab == {
        "scalar": {"a2": R(1, 3), "n_zero": 1, "a2_primed": R(-2, 3)},
        "jacobi_J": {"a2": R(-4, 3), "n_zero": 0, "a2_primed": R(-4, 3)},
        "vec_bochner": {"a2": R(2, 3), "n_zero": 0, "a2_primed": R(2, 3)},
        "hodge_1form": {"a2": R(-4, 3), "n_zero": 0, "a2_primed": R(-4, 3)},
        "ckv_D": {"a2": R(8, 3), "n_zero": 6, "a2_primed": R(-10, 3)},
        "sym2_tf": {"a2": R(2, 3), "n_zero": 0, "a2_primed": R(2, 3)},
    }
    # Negative control: old 3-zero-mode value -1/3 is explicitly rejected
    assert a2_tab["ckv_D"]["a2_primed"] != R(-1, 3)

    # Flat-space Schur momentum contraction using identical SymPy symbols (symbol-assumption parity)
    assert res["G_dw_is_involution"] is True
    p0, p1, k2, k3 = res["flat_mom_symbols"]
    M_flat = res["M_mat_flat"]
    assert M_flat[0, 1] == 0 and M_flat[1, 0] == 0
    assert simplify(M_flat[0, 0] - (k2**2 + k3**2) / 2) == 0
    assert simplify(M_flat[1, 1] - (k2**2 + k3**2) / 2) == 0
    assert p0 not in M_flat[0, 0].free_symbols and p1 not in M_flat[0, 0].free_symbols
    assert k2 in M_flat[0, 0].free_symbols and k3 in M_flat[0, 0].free_symbols


def test_slaved_extremal_vs_integrated_fluctuating_brane_branch_point():
    """Certify Schur identity, zero det(J) for slaved extremal surface, and +(2/3) log(1 - n) branch point."""
    res = slaved_vs_integrated_brane_prescriptions()
    assert res["schur_identity_residual"] == 0
    assert res["jacobian_cancellation"] == 0
    assert res["gauss_residual"] == 0
    t_sym = list(res["tr_J_ser"].free_symbols)[0]
    assert simplify(res["tr_J_ser"] - (2 / t_sym - R(4, 3))) == 0
    assert res["zeta_J_0"] == R(-4, 3)
    assert res["integrated_brane_log_b_coeff"] == R(-4, 3)
    assert res["integrated_brane_log_1_minus_n_coeff"] == R(2, 3)
    assert res["branch_deriv_diverges_at_1"] is True
    # Negative control: integrated brane is NOT analytic at n = 1 (nonzero branch-point coeff)
    assert res["integrated_brane_log_1_minus_n_coeff"] != 0


def test_two_parameter_gauge_invariance_alpha_gf_and_beta_families():
    """Certify exact cancellation in BOTH alpha_gf (-2 + 2 = 0) and beta (+16/3 lam^2 - 16/3 lam^2 = 0) gauges."""
    res = two_parameter_gauge_invariance()

    # Family 1: de Donder weight alpha_gf
    assert res["gauge_inv_zero"] is True
    assert res["alpha_inv_verified"] is True
    tau_a = list(res["d_vperp"].free_symbols)[0]
    assert simplify(res["d_vperp"] - (tau_a - 2) * exp(-tau_a) / 6) == 0
    assert simplify(res["d_vpar"] - (tau_a + 1) * exp(-tau_a) / 6) == 0
    assert res["c1_alpha_frozen_duhamel"] == -1
    assert res["c1_alpha_emb_duhamel"] == +1
    assert res["c1_alpha_frozen_local"] == res["c1_alpha_frozen_duhamel"]
    assert res["c1_alpha_emb_local"] == res["c1_alpha_emb_duhamel"]
    assert res["dK4_da_frozen"] == -2
    assert res["dK4_da_emb"] == +2
    assert res["dK4_da_sum"] == 0
    # Negative control: frozen embedding alone is strictly gauge-dependent
    assert res["dK4_da_frozen"] != 0

    # Family 2: non-harmonic G_beta = G - beta d tr(h) (lam = beta / (1 - 2 beta))
    assert res["ghost_long_weight_ok"] is True
    assert res["beta_congruence_ok"] is True
    assert res["trace_Gdw_ok"] is True
    assert res["trace_Gdw_trace"] == -4
    assert res["tr_PC_beta_res"] == 0
    assert res["tr_Pemb_beta_res"] == 0
    assert simplify(res["d_sc_m0"] - (tau_a - 2) * exp(-tau_a) / 6) == 0
    assert simplify(res["d_sc_m1"] - (2 * tau_a - 3) * exp(-tau_a) / (6 * tau_a)) == 0
    assert res["c1_beta_emb_linear_lam"] == 0
    assert res["dK4_beta_frozen_lam2"] == R(16, 3)
    assert res["dK4_beta_emb_lam2"] == R(-16, 3)
    assert res["dK4_beta_sum_lam2"] == 0
    # Negative control: frozen embedding alone is also beta-gauge-dependent
    assert res["dK4_beta_frozen_lam2"] != 0

    # Bastianelli-Bonezzi-Melis / 't Hooft-Veltman smooth off-shell bulk identity
    assert res["tv_residual_vs_audit35"] == 0


def test_independent_F_emb_local_duhamel_ward_and_torus_zero_mode_caveat():
    """Certify F_emb(t) = b^2/t^2 + 1/t (Delta K_4^{emb} = +2) via 3 analytic routes + flat T^2 caveat."""
    res = independent_F_emb_analytic_derivations()
    tau = list(res["diff_f1_f0"].free_symbols)[0]

    # Route 1: local off-diagonal coincident heat kernel (B-B, B-tr, tr-tr) -> 1/3 + 2/3 = 1
    assert res["local_num_residual"] == 0
    assert res["local_part1"] == R(1, 3)
    assert res["local_part2"] == R(2, 3)
    assert res["c1_local"] == 1

    # Route 2: exact 7x7 coupled Schwarzschild Duhamel (with exact D_+ decoupling)
    assert res["D_plus_decoupled"] is True
    assert simplify(res["diff_f1_f0"] - (tau + 1) * exp(-tau) / 6) == 0
    assert res["c1_7x7"] == 1
    assert res["Delta_K4_emb"] == 2

    # Route 3: independent (D_gh, Ch.A) Ward-identity Duhamel matches 7x7 identically for all tau > 0
    assert res["k01_ward_check"] == 0
    assert res["ward_minus_7x7"] == 0

    # Flat T^2 zero-mode caveat: chi(T^2) = 0 yet primed trace gives A/(4 pi t^2) - 1/t (requiring ker(J) = {0}!)
    t2_syms = {s.name: s for s in res["F_emb_T2_primed"].free_symbols}
    assert simplify(res["F_emb_T2_primed"] - (t2_syms["A_T2"] / (4 * pi * t2_syms["t"] ** 2) - 1 / t2_syms["t"])) == 0
    assert res["c1_T2_primed"] == -1
    assert res["c1_T2_primed"] != 0


def test_3grid_radial_convergence_F_emb_numerical():
    """Verify F_emb(t) -> 1/t^2 + 1/t on exact 7x7 Schwarzschild across N in {72, 144, 216} grids."""
    # Direct geometry & discrete-operator invariants for _schwarzschild_stretched_grid
    g32 = _schwarzschild_stretched_grid(32)
    assert np.all(np.diff(g32["r_c"]) > 0.0)
    assert np.all(g32["Rs_c"] > 1.0)
    assert np.max(np.abs(g32["Rsp_c"] ** 2 - (1.0 - 1.0 / g32["Rs_c"]))) < 1e-14
    assert np.max(np.abs(g32["f_c"] - 2.0 * g32["Rsp_c"])) < 1e-14
    assert np.max(np.abs(g32["fp_c"] - 1.0 / g32["Rs_c"] ** 2)) < 1e-14
    assert np.all(g32["kin_diag"] > 0.0)
    assert np.all(g32["kin_off"] < 0.0)

    res = numerical_3grid_F_emb_convergence()
    # Talbot contour solver (m_half=12) matches direct dense eigh to < 1e-8 absolute
    # (< 3e-12 relative on F_emb(0.016) ~ 3906; ~2.8e-10 on Apple Accelerate, ~3.0e-9 on Linux OpenBLAS)
    assert res["talbot_vs_eigh_err"] < 1e-8
    # Default m_half=10 matches m_half=12 at N=72, t=0.016 to < 1e-7 (actual ~3.13e-8)
    assert abs(_eval_F_emb_grid_talbot(72, (0.016,))[0.016] - res["table"][72][0.016]) < 1e-7

    # Grid convergence: discretization error shrinks monotonically from N=72 -> 144 -> 216 at every t
    tab = res["table"]
    pub_table = {
        72: {0.016: 0.980842, 0.008: 1.049095, 0.004: 1.216457},
        144: {0.016: 0.960625, 0.008: 0.991867, 0.004: 1.041423},
        216: {0.016: 0.956979, 0.008: 0.981529, 0.004: 1.009732},
    }
    pub_cont = {0.016: 0.954085, 0.008: 0.973317, 0.004: 0.984542}
    pub_err_ceil = {0.016: 3e-5, 0.008: 8e-5, 0.004: 2e-4}
    for tv in res["t_list"]:
        assert abs(tab[216][tv] - tab[144][tv]) < abs(tab[144][tv] - tab[72][tv])
        assert res["grid_err_by_t"][tv] < pub_err_ceil[tv]
        assert abs(res["continuum_by_t"][tv] - pub_cont[tv]) < 1e-6
        for n_pts in res["grids"]:
            assert abs(tab[n_pts][tv] - pub_table[n_pts][tv]) < 1e-6

    # Continuum t -> 0 extrapolation confirms c_1 = +1 cleanly and matches published PROOF.md fits
    assert abs(res["c1_tlogt_fit"] - 0.998985) < 1e-6
    assert abs(res["c1_linear_fit"] - 0.995767) < 1e-6
    assert abs(res["c1_tlogt_fit"] - 1.0) < 0.002
    assert abs(res["c1_linear_fit"] - 1.0) < 0.005
    assert res["t_extrap_spread"] < 0.004
    # Negative controls: decisively excludes 0 (no embedding shift) and +2 (which would give Delta K_4 = +4)
    assert abs(res["c1_tlogt_fit"] - 0.0) > 0.95
    assert abs(res["c1_tlogt_fit"] - 2.0) > 0.95


def test_bare_contraction_blind_identity_and_nonzero_mp_countertest():
    """Certify K_4^{ext,bare} = 122/45, blind-identity theorem, nonzero m_p/(2 m_1) countertest, and counterterms."""
    res = bare_contraction_blind_identity_and_countertest()

    # Exact bare quadratic contraction and halved discrepancy bookkeeping (122/45, leaving +2 open)
    dq_syms = {s.name: s for s in res["Delta_s_quad"].free_symbols}
    assert simplify(
        res["Delta_s_quad"]
        - (-2 * dq_syms["b"] ** 2 / dq_syms["eps_uv"] ** 2 + 2 * log(dq_syms["b"] / dq_syms["eps_uv"]) + 2)
    ) == 0
    assert res["Delta_s_quad_residual"] == 0
    assert res["B_smooth"] == R(212, 45)
    assert res["K4_frozen"] == R(32, 45)
    assert res["K4_ext_bare"] == R(122, 45)
    assert res["a4_prime_ext_bare"] == 2
    assert res["X_emb"] == (0, -2)
    assert res["X_unresolved_target"] == 2
    # Negative control: bare extremal-area prescription does NOT close Q04 (122/45 != 212/45)
    assert res["K4_ext_bare"] != res["B_smooth"]

    # Structural blind-identity theorem (m_p = 0 => S_fixed_M is independent of brane coeff a!)
    sr_syms = {s.name: s for s in res["S_rep_gen"].free_symbols}
    hbar_s, s_bare_s, a_s, m1_s, mp_s = (
        sr_syms["hbar"],
        sr_syms["s_bare"],
        sr_syms["a"],
        sr_syms["m1"],
        sr_syms["m_p"],
    )
    S_rep_expected = s_bare_s / hbar_s - (a_s - mp_s) / (2 * m1_s) + R(1, 2) * log(2 * pi * hbar_s / m1_s)
    assert simplify(res["S_rep_gen"] - S_rep_expected) == 0
    assert res["blind_residual"] == 0
    assert res["blind_to_brane_coeff_a"] is True

    # Nonzero countertest when m_n = m_1 + (n - 1) m_p: residual = m_p / (2 m_1) != 0!
    assert res["countertest_match"] is True
    assert res["countertest_residual"] != 0
    assert res["mp_symbol"] in res["countertest_residual"].free_symbols
    assert res["m1_symbol"] in res["countertest_residual"].free_symbols
    assert res["brane_symbol"] not in res["countertest_residual"].free_symbols

    # G_N bulk contact vs. quadratic contraction mismatch (-23/6 vs -2) and Euler counterterm
    assert res["coeff_GN_bulk_contact"] == R(-23, 6)
    assert res["coeff_quad_contraction"] == -2
    assert res["coeff_GN_minus_quad"] == R(-11, 6)
    assert res["ratio_power_to_scl"] == 2 / pi
    c3, chi_S = res["c3_symbol"], res["chi_symbol"]
    assert simplify(res["Delta_S_euler"] - (-32 * pi**2 * c3 * chi_S)) == 0
