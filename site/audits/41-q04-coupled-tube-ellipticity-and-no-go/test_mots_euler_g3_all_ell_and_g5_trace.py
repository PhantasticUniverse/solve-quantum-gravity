"""Pytest Layer 1 witnesses for Audit 41 Module 2: Kruskal MOTS vs. extremal (G1),
all-ell warped ghost Frobenius theorem + 35-dps coupled ODE residuals (G3), sharp-cone
Ch.D trace blow-up vs. Ward-identity survival on L v_F (G5), and bulk Euler / exact
genus-g Riemann-Roch / Gaussian replica / power-law scaling no-go theorems (G6, G7).
"""

from __future__ import annotations

import sympy as sp
from sympy import Rational as R, exp, log, pi, simplify, sqrt

from mots_euler_g3_all_ell_and_g5_trace import (
    gate_g1_kruskal_mots_vs_extremal,
    gate_g3_all_ell_warped_ghost_frobenius_symbolic,
    gate_g5_sharp_cone_chd_trace_and_ward_survival,
    gate_g6_and_g7_no_go_theorems,
    verify_35dps_g3_coupled_ode_residuals,
)


def test_gate_g1_kruskal_mots_vs_extremal_and_raychaudhuri():
    """Certify Kruskal-Schwarzschild O(e^2) Theta_{(l)}^{(1)}[h, xi] with exact h_VV term,
    relative sign of +A_L^{(2)}, V_0 = 0 / h_VV = 0 equivalence, and V_0 > 0 de Donder inequivalence."""
    res = gate_g1_kruskal_mots_vs_extremal()
    b, V0, J_s, PU_s, PV_s, hVV_s, V_s, eta_b, P0, P1 = res["symbols"]

    # Vacuum Einstein verification along entire future horizon U = 0, V = V0
    assert res["r_uu_at_v0"] == 0
    assert res["r_thth_0"] == 0
    assert res["r_uv_0"] == 0
    assert res["dudv_r2_0"] == -1
    assert simplify(res["dudv_logf_0"] - 1 / b**2) == 0
    assert simplify(res["r2_coeff_u2v2"] - (-1 / (4 * b**2))) == 0

    # Exact O(e) and O(e^2) pullback identities & Euler-Lagrange functional derivatives
    assert res["d0"] == 1
    assert simplify(res["theta_n"] - (-V0 / b**2)) == 0
    assert res["a1_residual"] == 0
    assert simplify(res["c_xiU2_exact"] - (-V0**2 / (4 * b**4))) == 0
    assert res["raychaudhuri_residual"] == 0
    assert res["a2_xiV_only"] == 0  # strict linearity in xi^V
    assert res["a2_xi_residual"] == 0
    assert res["el_xiV_residual"] == 0
    assert res["el_xiU_residual"] == 0

    # First-principles 4D covariant outgoing null normal l_a and Theta_{(l)}^{(1)}[h, xi]
    assert res["bg_k_l_zero"] is True
    # l_a = -dU_a + eps*(lU dU_a + (1/2) h_VV dV_a + d_A xi^U dy^A_a) => verify all 4 raised components l^a
    h4_vv_0 = next(iter(res["aV_sol"].atoms(sp.Function)))
    th_s, ph_s = h4_vv_0.args[2], h4_vv_0.args[3]
    lU_0 = sp.Function("lU")(th_s, ph_s)
    xiU_0 = sp.Function("xiU")(th_s, ph_s)
    h4_uv_0 = sp.Function("h4_UV")(0, V0, th_s, ph_s)
    h4_v2_0 = sp.Function("h4_V2")(0, V0, th_s, ph_s)
    h4_v3_0 = sp.Function("h4_V3")(0, V0, th_s, ph_s)
    assert simplify(res["aV_sol"] - R(1, 2) * h4_vv_0) == 0
    assert simplify(res["l1_up"][0] - R(1, 2) * h4_vv_0) == 0
    assert simplify(res["l1_up"][1] - (h4_uv_0 - lU_0)) == 0
    assert simplify(res["l1_up"][2] - (sp.diff(xiU_0, th_s) - h4_v2_0) / b**2) == 0
    assert simplify(res["l1_up"][3] - (sp.diff(xiU_0, ph_s) - h4_v3_0) / (b**2 * sp.sin(th_s) ** 2)) == 0
    assert res["theta_l_1_residual"] == 0
    assert res["theta_l_minus_el_xiV"] == 0

    # Exact relative signs in +A_L^{(2)} and -A_L^{(2)}
    assert simplify(res["u_ext"] - (-PV_s / J_s)) == 0
    assert simplify(res["v_ext"] - ((-PU_s + (V0**2 / (2 * b**4)) * PV_s / J_s) / J_s)) == 0
    assert res["a_l_ext_residual"] == 0
    assert res["neg_a_l_ext_residual"] == 0
    assert simplify(res["a_l_ext"] - (PU_s * PV_s / J_s - (V0**2 / (4 * b**4)) * (PV_s / J_s) ** 2)) == 0
    assert simplify(res["neg_a_l_ext"] - (-PU_s * PV_s / J_s + (V0**2 / (4 * b**4)) * (PV_s / J_s) ** 2)) == 0

    # Full linearized MOTS vs. extremal dichotomy:
    # (a) V_0 = 0 (bifurcation sphere) OR h_VV = 0 (null gauge) => exact equivalence A_L^{MOTS} == A_L^{ext}
    # (b) V_0 > 0 in general de Donder gauge (h_VV != 0) => xi^U_MOTS != xi^U_ext, xi^V fails to cancel,
    #     and the linear shift +(V_0/(2 b^2)) <P_U h, J^{-1} h_VV> has total boost weight 0!
    assert simplify(res["u_mots"] - (-(PV_s + (V0 / (2 * b**2)) * hVV_s) / J_s)) == 0
    assert res["mots_minus_ext_at_v0_0"] == 0
    assert res["mots_minus_ext_at_hvv_0"] == 0
    assert simplify(res["mots_xiV_coeff"] - (V0 / (2 * b**2)) * hVV_s) == 0
    assert simplify(res["mots_pu_hvv_shift"] - (V0 / (2 * b**2)) * PU_s * hVV_s / J_s) == 0
    assert simplify(
        res["mots_linear_hvv_shift"]
        - ((V0 / (2 * b**2)) * PU_s * hVV_s / J_s - (V0**3 / (4 * b**6)) * PV_s * hVV_s / J_s**2)
    ) == 0
    expected_mots_diff = (
        (V0 / (2 * b**2)) * hVV_s * V_s
        + (V0 / (2 * b**2)) * PU_s * hVV_s / J_s
        - (V0**3 / (4 * b**6)) * PV_s * hVV_s / J_s**2
        - (V0**4 / (16 * b**8)) * hVV_s**2 / J_s**2
    )
    assert simplify(res["mots_minus_ext"] - expected_mots_diff) == 0

    # Boost-weight and Wick-rotation checks
    assert res["boost_transform_a_l_ext"] == 0
    assert res["boost_transform_a_l_mots"] == 0
    assert res["mots_hvv_total_boost_factor"] == 1
    assert simplify(res["pv_sq_boost_weight"] - exp(-2 * eta_b)) == 0
    assert simplify(res["pu_hvv_field_boost_weight"] - exp(-eta_b)) == 0
    assert res["wick_v0_0"] == 0

    # Negative control: single Euclidean normal H_0 = 0 breaks SO(2) and leaves dK4/d(alpha_gf) = -1 != 0
    assert simplify(res["a_e_single_h0"] - (-P0**2 / (2 * J_s))) == 0
    assert simplify(res["so2_rot_diff"] - (P0**2 - P1**2) / (2 * J_s)) == 0
    assert res["so2_rot_diff"] != 0
    assert res["dK4_da_single_h0"] == -1
    assert res["dK4_da_full_ext"] == 0


def test_gate_g3_all_ell_warped_ghost_frobenius_and_h1_dichotomy():
    """Certify exact 4D covariant vector Laplacian and all-ell coupled 3x3 warped ghost Frobenius theorem."""
    res = gate_g3_all_ell_warped_ghost_frobenius_symbolic()
    r, n, L_ang = res["symbols"]

    # First-principles 4D covariant vector Laplacian & divergence match coupled 3x3 warped operator
    assert res["cov_op_residuals"] == (0, 0, 0, 0)

    # Exact all-ell Frobenius coefficients for n > 1
    assert simplify(res["sol_a2"] - (3 * L_ang * n**2 - 4 * n**2 + 3 * n + 1) / (12 * n * (2 * n - 1))) == 0
    assert res["sol_b2"] == 0
    assert simplify(res["sol_c3"] - (-sqrt(2 * L_ang) * n / (32 * n - 16))) == 0
    assert simplify(res["sol_b4_vm"] - n / (48 * (2 * n - 1))) == 0

    # Leading 2*div(v_F) is strictly ell-independent (no L in two_div_lead!)
    assert simplify(res["two_div_lead"] - (2 - 2 / n)) == 0
    assert L_ang not in res["two_div_lead"].free_symbols
    assert res["vS_div_shift"] == 4
    assert res["vm_div_shift"] == 4

    # Exact H^1 radial divergence vs. tangential S^2 finiteness for all ell >= 0, n > 1
    assert simplify(res["rad_h1_integrand"] - (2 - 2 / n) ** 2 / n**2 * r ** (-1 - 2 / n)) == 0
    assert simplify(res["tang_h1_integrand"] - L_ang * (2 - 2 / n) ** 2 * r ** (1 - 2 / n)) == 0
    assert simplify(res["rad_h1_exp"] - (-1 - 2 / n)) == 0
    assert simplify(res["tang_h1_exp"] - (1 - 2 / n)) == 0
    # Verify signs at n = 2 and n = 3: radial < -1 (divergent), tangential > -1 (finite)
    for n_val in (2, 3, 5):
        assert float(res["rad_h1_exp"].subs(n, n_val)) < -1.0
        assert float(res["tang_h1_exp"].subs(n, n_val)) > -1.0


def test_35dps_g3_coupled_3x3_ode_residuals_and_negative_controls():
    """Verify 35-dps mpmath coupled 3x3 warped ghost ODE residual slopes at (ell, n) = (2, 2) and (3, 3)."""
    res = verify_35dps_g3_coupled_ode_residuals()

    benchmarks = (
        (
            "ell2_n2",
            [2.5, 4.5, 3.5],
            [3.5795226e-13, 9.2233098e-24, 2.3962862e-18],
            1.0,
            1.0000000003208334,
            [5.30061e9, 6.17143e10, 1.58359e10],
        ),
        (
            "ell3_n3",
            [8.0 / 3.0, 14.0 / 3.0, 11.0 / 3.0],
            [5.0302025e-13, 3.5155738e-24, 1.8570223e-18],
            4.0 / 3.0,
            1.3333333339462963,
            [6.15163e8, 2.64059e10, 3.33264e9],
        ),
    )
    for key, exp_slopes, exp_res, exp_div, exp_div_at_r, exp_amps in benchmarks:
        entry = res[key]
        assert len(entry["slopes"]) == 3
        assert len(entry["residuals_at_1e_5"]) == 3
        assert entry["max_slope_err"] < 1e-8, f"{key} slope err {entry['max_slope_err']}"
        for s_obs, s_exp in zip(entry["slopes"], exp_slopes):
            assert abs(s_obs - s_exp) < 1e-8
        for r_obs, r_exp in zip(entry["residuals_at_1e_5"], exp_res):
            assert abs(r_obs - r_exp) / r_exp < 1e-5
        assert abs(entry["two_div_exact"] - exp_div) < 1e-15
        assert abs(entry["two_div_norm_at_1e_5"] - exp_div_at_r) < 1e-13
        assert entry["two_div_err"] < 1e-9
        # Negative controls: perturbing any of (a2, b4, c3) by +0.1 amplifies residual by > 1e8 at r = 1e-5
        for amp, amp_exp in zip(entry["neg_ctrl_amplification"], exp_amps):
            assert amp > 1e8, f"{key} weak negative control amplification {amp}"
            assert abs(amp - amp_exp) / amp_exp < 1e-4


def test_gate_g5_sharp_cone_chd_trace_blowup_and_ward_survival():
    """Certify Gate G5: genuine Ch.D Friedrichs trace blow-up vs. 4D covariant Ward survival P(L v_F) -> 0 = -J v_F|_S."""
    res = gate_g5_sharp_cone_chd_trace_and_ward_survival()
    r, n, L_ang = res["symbols"]

    # 1. Genuine Ch.D Friedrichs k = 1: (P h_D)_r = -(1/(2n)) r^{-(n-1)/n}, (P h_D)_1 = +(1/(2n)) r^{-(n-1)/n} -> oo (n > 1)
    assert simplify(res["p_hd_f_r"] - (-1 / (2 * n) * r ** (-(n - 1) / n))) == 0
    assert simplify(res["p_hd_f_1"] - (1 / (2 * n) * r ** (-(n - 1) / n))) == 0
    assert simplify(res["p_hd_k1_exp"] - (1 - n) / n) == 0
    assert float(res["p_hd_k1_exp"].subs(n, 2)) < 0.0
    # Contrast with cyclic k = n mode (finite O(r^0)) and deficit n < 1 (vanishes as r^{+(1-n)/n})
    assert res["p_hd_cyc_r"] == R(-1, 2)
    assert res["p_hd_cyc_1"] == R(1, 2)
    assert float(res["p_hd_k1_exp"].subs(n, R(1, 2))) > 0.0

    # Ch.B Friedrichs vs. Krein exponents
    assert simplify(res["h_b_f_exp"] - (1 - 1 / n)) == 0
    assert simplify(res["h_b_k_exp"] - (1 / n - 1)) == 0

    # 2. Direct 4D covariant contrast on Friedrichs ghost image h = L v_F (all ell >= 0):
    #    - 2D normal-plane trace (Ch.A trace D_0, NOT Ch.D h_T) diverges as 2*(1 - 1/n) r^{-1/n} (breaking Gate G3 H^1)
    assert simplify(res["flat_tr_2d_vf"] - 2 * (1 - 1 / n) * r ** (-1 / n)) == 0
    assert simplify(res["warp_tr_2d_lead"] - 2 * (1 - 1 / n)) == 0
    #    - S^2 surface trace h_T(L v_F) vanishes identically on the flat cone and as r^{2 - 1/n} -> 0 on warped Schwarzschild
    assert res["flat_h_T_vf"] == 0
    assert res["warp_h_T_lead"] == 1
    #    - Ward identity P(L v_F) = O(r^{1 - 1/n}) -> 0 = -J v_F|_S SURVIVES at r = 0 for all n > 1 and all ell >= 0!
    assert simplify(res["flat_p_lvf_r"] - (-L_ang / 2) * r ** (1 - 1 / n)) == 0
    assert simplify(res["flat_p_lvf_1"] - (L_ang / 2) * r ** (1 - 1 / n)) == 0
    assert simplify(res["warp_p_lvf_r_lead"] - (-L_ang - 2 + 1 / n) / 2) == 0
    assert simplify(res["warp_p_lvf_1_lead"] - (L_ang + 1 / n) / 2) == 0
    assert simplify(res["warp_p_lvf_exp"] - (1 - 1 / n)) == 0
    assert float(res["warp_p_lvf_exp"].subs(n, 2)) > 0.0
    #    - Smooth n = 1 limit recovers exact P(L v_F)|_{r=0} = -J v_F(0) for arbitrary L = ell*(ell+1)
    assert res["smooth_n1_ward_check"] == (0, 0, 0)


def test_gate_g6_and_g7_euler_riemann_roch_gaussian_and_scaling_no_go():
    """Certify Gates G6 & G7 bulk Euler invariance, exact genus-g Riemann-Roch, sign-consistent Gaussian replica,
    and gamma_1 = -2 scaling obstruction."""
    res = gate_g6_and_g7_no_go_theorems()
    n, B, K4, c3, cS, chi_M1, chi_S, g, n_qd_sym, s_area, gam0, gam1 = res["symbols"]

    # 1. Bulk Euler invariance when chi(M_1) == chi(S) vs. pure codimension-2 conical counterterm
    assert simplify(res["b_bulk"] - (B + c3 * chi_M1)) == 0
    assert simplify(res["k4_bulk"] - (K4 + c3 * chi_S)) == 0
    assert simplify(res["slope_bulk"] - (B - K4 + c3 * (chi_M1 - chi_S))) == 0
    assert simplify(res["slope_bulk_equal_chi"] - (B - K4)) == 0
    assert res["c3_fix_k4"] == 1
    assert res["b_bulk_after_fix"] == R(302, 45)
    assert res["c_m_bulk_after_fix"] == R(151, 45)
    assert res["b_bulk_after_fix"] != R(212, 45)

    assert simplify(res["b_cone_schw"] - B) == 0
    assert simplify(res["k4_cone_schw"] - (K4 + 2 * cS)) == 0
    assert simplify(res["slope_cone_schw"] - (B - K4 - 2 * cS)) == 0
    assert res["cS_fix_k4"] == 1
    assert res["b_cone_after_fix"] == R(212, 45)

    # 2. Exact genus-g Riemann-Roch operator identity (N_CKV - N_QD = 3*chi) & once-per-tube obstruction
    a2g = res["a2_genus_g"]
    chi_g = 2 - 2 * g
    assert simplify(a2g["scalar"] - chi_g / 6) == 0
    assert simplify(a2g["hodge_1"] - (-R(2, 3) * chi_g)) == 0
    assert simplify(a2g["J"] - (-R(2, 3) * chi_g)) == 0
    assert simplify(a2g["D_CKV"] - (R(4, 3) * chi_g)) == 0
    assert simplify(a2g["D_C"] - (-R(5, 3) * chi_g)) == 0
    assert res["riemann_roch_residual"] == 0
    assert simplify(res["diff_J_minus_DC"] - chi_g) == 0
    assert simplify(res["a2_D_CKV_prime_gen"] - (a2g["D_C"] - n_qd_sym)) == 0
    assert res["primed_rr_residual"] == 0
    assert simplify(res["diff_J_minus_DCKV_prime_gen"] - (chi_g + n_qd_sym)) == 0

    # Explicit genus g = 0, 1, 2 checks: a_2'(D_CKV) matches unprimed a_2(D_C) ONLY at g = 0 (N_QD = 0)
    gb = res["genus_benchmarks"]
    assert gb[0] == {
        "chi": 2,
        "N_CKV": 6,
        "N_QD": 0,
        "rr_index_check": 0,
        "a2_J": R(-4, 3),
        "a2_D_C": R(-10, 3),
        "a2_D_CKV_prime": R(-10, 3),
        "a2_D_C_prime": R(-10, 3),
        "J_minus_DC": 2,
        "J_minus_DCKV_prime": 2,
    }
    assert gb[1] == {
        "chi": 0,
        "N_CKV": 2,
        "N_QD": 2,
        "rr_index_check": 0,
        "a2_J": 0,
        "a2_D_C": 0,
        "a2_D_CKV_prime": -2,
        "a2_D_C_prime": -2,
        "J_minus_DC": 0,
        "J_minus_DCKV_prime": 2,
    }
    assert gb[1]["a2_D_CKV_prime"] != gb[1]["a2_D_C"]
    assert gb[2] == {
        "chi": -2,
        "N_CKV": 0,
        "N_QD": 6,
        "rr_index_check": 0,
        "a2_J": R(4, 3),
        "a2_D_C": R(10, 3),
        "a2_D_CKV_prime": R(-8, 3),
        "a2_D_C_prime": R(-8, 3),
        "J_minus_DC": -2,
        "J_minus_DCKV_prime": 4,
    }
    assert gb[2]["a2_D_CKV_prime"] != gb[2]["a2_D_C"]

    assert res["x_tube_pair"] == (2, 0)
    assert res["b_with_tube"] == R(302, 45)
    assert res["k4_with_tube"] == R(212, 45)
    assert res["slope_with_tube"] == 2  # fails flatness (slope != 0) AND shifts B != 212/45!

    # 3. 4D Ricci-flat 360*b_4 & a_4(S^2) table
    assert res["b4_360"] == {
        "scalar": 2,
        "vector_1form": -22,
        "ghost": 44,
        "maxwell": -26,
        "lichnerowicz": 380,
        "graviton_total": 424,
    }
    assert res["a4_s2_table"] == {
        "scalar": R(1, 45),
        "vector_1form": R(-11, 45),
        "ghost": R(22, 45),
        "maxwell": R(-13, 45),
        "lichnerowicz": R(38, 9),
        "graviton_total": R(212, 45),
    }

    # 4. 1D Gaussian replica sign-consistent identity: S_rep^{bare} == log Z_1 + <s[h]>_1 for BOTH +c_q and -c_q (zero doubling!)
    gr = res["gaussian_replica"]
    for sign_label, sign_val in (("plus_cq", 1), ("minus_cq", -1)):
        entry = gr[sign_label]
        syms_g = {s_i.name: s_i for s_i in entry["s_rep_bare"].free_symbols}
        s_0, c_q, k_h = syms_g["s_0"], syms_g["c_q"], syms_g["k_h"]
        assert simplify(entry["s2_avg"] - sign_val * c_q / (2 * k_h)) == 0
        assert simplify(entry["s_hat_avg"] - (s_0 + sign_val * c_q / (2 * k_h))) == 0
        assert simplify(entry["s_rep_bare"] - (s_0 + sign_val * c_q / (2 * k_h) + log(2 * pi / k_h) / 2)) == 0
        assert entry["identity_residual"] == 0

    # 5. Gate G7 exact K_4 -> (w_4, c_D, q, c_M) table & power-law scaling obstruction
    assert res["g7_table"] == {
        "bare_fps": {"K4": R(212, 45), "w4": R(167, 90), "cD": R(257, 90), "q": R(257, 302), "cM": R(106, 45)},
        "ext_bare": {"K4": R(122, 45), "w4": R(77, 90), "cD": R(167, 90), "q": R(167, 212), "cM": R(61, 45)},
        "frozen": {"K4": R(32, 45), "w4": R(-13, 90), "cD": R(77, 90), "q": R(77, 122), "cM": R(16, 45)},
    }
    C_fn = sp.Function("C")
    assert simplify(
        res["mp_over_2m1_pow"] - (-gam1 * log(s_area) / 2 + sp.diff(C_fn(n), n).subs(n, 1) / (2 * C_fn(1)))
    ) == 0
    assert simplify(res["log_s_coeff_pow"] - (-gam1 / 2)) == 0
    assert res["delta_cM_gap"] == 1
    assert res["gamma1_required"] == -2
    assert res["mp_over_2m1_v5"] == R(1, 2)
    assert log(s_area) not in res["mp_over_2m1_v5"].free_symbols
    c_J_sym = list(res["kerr_shift"].free_symbols)[0]
    assert simplify(res["kerr_shift"] - 4 * pi**2 * c_J_sym) == 0
    assert s_area not in res["kerr_shift"].free_symbols
