"""Pytest Layer 1 witnesses for Audit 39 Module 2: fixed-area rim defect & sister mode xi_k,
exact replica compression & v5 Appendix D.2 Eqs. (D.24)-(D.25) / Candler (S17) quarter-gap
cycle variance bound, resolvent-tail regulator rank-growth theorem (v5 Eq. C.14),
uniform-in-k Gaussian probe lattice, non-fibrewise self-adjoint extension counterexample,
and continuous CDF plateau / negative controls.
"""

from __future__ import annotations

import numpy as np
import sympy as sp

from phase_regulators_and_rim import (
    cdf_phase_plateau_and_bessel,
    fixed_area_rim_defect_and_moyal_symbolic,
    gaussian_probe_lattice_uniform_bound,
    moyal_star_product,
    non_fibrewise_extension_counterexample,
    regulator_negative_controls,
    replica_compression_and_cycle_bound,
    resolvent_tail_circle_regulator,
    shift_fourier_zero_padded,
    sister_mode_xi_k_analysis,
)


def test_fixed_area_rim_defect_momentum_shift_moyal_closure_and_sister_mode_xi_k():
    """Certify exact d Omega_literal = (eps^3/2)(1 - eps)^2 (= 1/64 at eps = 1/2, reverifying
    Audit 20), persistence at x = 0 under an angularly compensated fixed-total-area variation
    (C^1 bump chi on [0, 1]), exact absorption of the corrected closed form Omega_literal + R
    into the corner momentum shift d J_+ ^ d rho, non-vacuous fourth-order Moyal (C.10)
    p_x-free star-product closure (all j = 0..4 nonzero + mixed p_x-dependent negative control
    + truncation failure checks at orders 1, 2, 3), and qualified incoming (A.44)-(A.46)
    vs. outgoing spherical polar (A.29)/(5.4) sister-mode xi_k behavior.
    """
    rim = fixed_area_rim_defect_and_moyal_symbolic()
    s = rim["symbols"]
    v, eps, A_tot, u_ang = s["v"], s["eps"], s["A_tot"], s["u_ang"]

    # 1. Exact exterior derivative of literal (A.14) at fixed v = eps (reverification of Audit 20)
    assert rim["d_om_lit_integrand_diff"] == 0
    assert rim["d_Om_lit_diff"] == 0
    assert rim["d_Om_lit_at_half"] == sp.Rational(1, 64)

    # 2. Exact cancellation with rim term R (dR != 0 alone; corrected closed form Omega_literal + R
    #    satisfies d(Omega_literal + R) = 0 and Omega_literal + R - d theta_rad = d J_+ ^ d rho)
    assert sp.simplify(rim["d_R"] + eps**3 * (1 - eps) ** 2 / 2) == 0
    assert rim["d_Om_lit_plus_R"] == 0
    assert rim["shift_decomposition_residual"] == [0, 0, 0]
    assert rim["J_plus"] != 0
    assert s["rho"] not in rim["J_plus"].free_symbols

    # 3. Angularly compensated fixed-total-area variation does NOT cancel d Omega_literal at x = 0
    assert rim["mean_g"] == 0
    assert rim["chi_boundary"] == (0, 0, 0, 0)
    assert rim["total_area_preserved"] == A_tot
    assert sp.simplify(rim["drho_dx_at_0"] - A_tot * u_ang / (4 * sp.pi)) == 0
    assert rim["ang_weight"] == A_tot / 2520
    assert sp.simplify(rim["fixed_area_rim_coeff"] - A_tot * eps**3 * (1 - eps) ** 2 / 5040) == 0
    assert rim["fixed_area_rim_at_half"] == A_tot / 161280

    # 4. Non-vacuous fourth-order Moyal (C.10) star-product closure + higher-order negative control
    x_s, px_s, Q_s, P_s, hbar_s, alpha_s = (
        s["x_s"],
        s["px_s"],
        s["Q_s"],
        s["P_s"],
        s["hbar"],
        s["alpha"],
    )
    assert rim["moyal_x_contr_indep"] == 0
    assert rim["moyal_x_contr_indep_rev"] == 0
    assert rim["moyal_star_indep_dp_x"] == 0
    assert sorted(rim["moyal_star_indep_orders"].keys()) == [0, 1, 2, 3, 4]
    assert sorted(rim["moyal_star_indep_rev_orders"].keys()) == [0, 1, 2, 3, 4]
    assert sorted(rim["moyal_x_contr_dep_orders"].keys()) == [0, 1, 2, 3, 4]
    assert sorted(rim["moyal_x_contr_dep_rev_orders"].keys()) == [0, 1, 2, 3, 4]
    _, _, def_full_orders, _ = moyal_star_product(
        rim["moyal_f_indep"], rim["moyal_g_indep"], x_s, px_s, Q_s, P_s, hbar_s
    )
    assert sorted(def_full_orders.keys()) == [0, 1, 2, 3, 4]
    assert sp.simplify(
        rim["moyal_star_indep"] - sum(rim["moyal_star_indep_orders"][j] * (hbar_s**j) for j in range(5))
    ) == 0
    assert sp.simplify(
        rim["moyal_x_contr_dep"] - sum(rim["moyal_x_contr_dep_orders"][j] * (hbar_s**j) for j in range(5))
    ) == 0
    expected_f_dep = sp.exp(x_s) * Q_s**4 + alpha_s * (px_s**4) * (Q_s**4)
    expected_g_dep = x_s**4 * P_s**4
    assert sp.simplify(rim["moyal_f_dep"] - expected_f_dep) == 0
    assert sp.simplify(rim["moyal_g_dep"] - expected_g_dep) == 0

    # Canonical linear Moyal commutators Q * P - P * Q = i hbar and x * p_x - p_x * x = i hbar
    # (exercises unit first derivatives in both sectors; kills != 0 -> != 1 guard mutations)
    qp_star, qp_x, _, _ = moyal_star_product(Q_s, P_s, x_s, px_s, Q_s, P_s, hbar_s, max_order=2)
    pq_star, pq_x, _, _ = moyal_star_product(P_s, Q_s, x_s, px_s, Q_s, P_s, hbar_s, max_order=2)
    assert sp.simplify(qp_star - (Q_s * P_s + sp.I * hbar_s / 2)) == 0
    assert sp.simplify(pq_star - (Q_s * P_s - sp.I * hbar_s / 2)) == 0
    assert sp.simplify((qp_star - pq_star) - sp.I * hbar_s) == 0
    assert qp_x == 0 and pq_x == 0
    xpx_star, xpx_x, _, _ = moyal_star_product(x_s, px_s, x_s, px_s, Q_s, P_s, hbar_s, max_order=2)
    pxx_star, pxx_x, _, _ = moyal_star_product(px_s, x_s, x_s, px_s, Q_s, P_s, hbar_s, max_order=2)
    assert sp.simplify(xpx_star - (x_s * px_s + sp.I * hbar_s / 2)) == 0
    assert sp.simplify(pxx_star - (x_s * px_s - sp.I * hbar_s / 2)) == 0
    assert sp.simplify((xpx_star - pxx_star) - sp.I * hbar_s) == 0
    assert sp.simplify(xpx_x - sp.I * hbar_s / 2) == 0
    assert sp.simplify(pxx_x + sp.I * hbar_s / 2) == 0

    # Independently assert EVERY order j = 0, 1, 2, 3, 4 for f = exp(x) Q^4, g = x^2 P^4
    # (and reversed g * f exercising -d_P u d_Q w) against exact closed-form coefficients!
    for j in range(5):
        falling_sq = (sp.factorial(4) / sp.factorial(4 - j)) ** 2
        expected_j = (
            ((sp.I / 2) ** j / sp.factorial(j))
            * falling_sq
            * sp.exp(x_s)
            * (x_s**2)
            * (Q_s ** (4 - j))
            * (P_s ** (4 - j))
        )
        expected_rev_j = ((-1) ** j) * expected_j
        assert rim["moyal_star_indep_orders"][j] != 0
        assert sp.simplify(rim["moyal_star_indep_orders"][j] - expected_j) == 0
        assert rim["moyal_x_contr_indep_orders"][j] == 0
        assert rim["moyal_star_indep_rev_orders"][j] != 0
        assert sp.simplify(rim["moyal_star_indep_rev_orders"][j] - expected_rev_j) == 0
        assert rim["moyal_x_contr_indep_rev_orders"][j] == 0

    # Higher-order p_x-dependent negative control: f_dep = exp(x) Q^4 + alpha p_x^4 Q^4, g_dep = x^4 P^4
    # Pure (x, p_x) contribution at j = 1 and genuine mixed (x, p_x)-(Q, P) contractions at j = 2, 3, 4 are explicitly nonzero!
    assert rim["moyal_x_contr_dep_orders"][0] == 0
    assert rim["moyal_x_contr_dep_rev_orders"][0] == 0
    for j in range(1, 5):
        expected_x_j = (
            ((sp.I / 2) ** j / sp.factorial(j))
            * alpha_s
            * sum(
                sp.binomial(j, r_idx)
                * ((-1) ** r_idx)
                * ((sp.factorial(4) / sp.factorial(4 - r_idx)) ** 2)
                * ((sp.factorial(4) / sp.factorial(4 - (j - r_idx))) ** 2)
                * (px_s ** (4 - r_idx))
                * (x_s ** (4 - r_idx))
                * (Q_s ** (4 - (j - r_idx)))
                * (P_s ** (4 - (j - r_idx)))
                for r_idx in range(1, j + 1)
            )
        )
        expected_x_rev_j = ((-1) ** j) * expected_x_j
        assert rim["moyal_x_contr_dep_orders"][j] != 0
        assert sp.simplify(rim["moyal_x_contr_dep_orders"][j] - expected_x_j) == 0
        assert rim["moyal_x_contr_dep_rev_orders"][j] != 0
        assert sp.simplify(rim["moyal_x_contr_dep_rev_orders"][j] - expected_x_rev_j) == 0

    # Explicitly assert truncating the Moyal loop at order 1, 2, or 3 FAILS to match order 4
    for trunc_ord in (1, 2, 3):
        star_trunc, _, _, _ = moyal_star_product(
            rim["moyal_f_indep"], rim["moyal_g_indep"], x_s, px_s, Q_s, P_s, hbar_s, max_order=trunc_ord
        )
        assert sp.simplify(star_trunc - rim["moyal_star_indep"]) != 0
        _, x_dep_trunc, _, _ = moyal_star_product(
            rim["moyal_f_dep"], rim["moyal_g_dep"], x_s, px_s, Q_s, P_s, hbar_s, max_order=trunc_ord
        )
        assert sp.simplify(x_dep_trunc - rim["moyal_x_contr_dep"]) != 0

    # 5. Qualified sister-mode xi_k (A.50b) vs. incoming (A.44)-(A.46) & outgoing spherical (A.29)/(5.4)
    xi = sister_mode_xi_k_analysis()
    xs = xi["symbols"]
    assert xi["d_eta_diff"] == 0
    assert xi["eta_limits"] == (-xs["b_pos"], xs["b_pos"])
    assert abs(xi["dxi"] - 0.125) < 1e-15

    # Incoming cone: derived from actual (A.44)-(A.46) Cauchy reconstruction -> nontrivial in (q0, p0, rho_S),
    # with v5 Eqs. (3.26c)-(3.27)/(4.18) focusing Xi(v) = (1/4) int_eps^v vt z'(vt)^2 dvt
    # (Xi(eps) = 0, Xi'(v) = (1/4) v z'(v)^2 >= 0, Xi(1) = 1025/6144 - (23/192) log 2)
    # while independent of BOTH xi_k and p_{xi_k} (conditional on domain factorization for operators)
    assert xi["in_pde_residual"] == 0
    assert xi["in_Q_residual"] == 0
    assert xi["in_P_residual"] == 0
    assert xi["in_Xi_at_eps_sym"] == 0
    assert xi["in_Xi_deriv_residual"] == 0
    assert (
        sp.simplify(xi["in_Xi_at_1_exact"] - (sp.Rational(1025, 6144) - sp.Rational(23, 192) * sp.log(2)))
        == 0
    )
    assert xi["in_d_xi"] == 0
    assert xi["in_d_pxi"] == 0
    assert xi["in_Xi_at_eps"] == 0.0
    assert 0.08379 < xi["in_Xi_at_1"] < 0.08380
    assert 0.52650 < xi["in_u_star_val"] < 0.52651
    assert -0.00549 < xi["in_du_dq0"] < -0.00548
    assert 0.06015 < xi["in_du_dp0"] < 0.06016
    assert 0.40620 < xi["in_du_drhoS"] < 0.40621
    assert xi["comm_in_phase"] < 1e-14
    assert xi["comm_in_trans"] < 1e-14

    # Outgoing cone under smooth spherical polar map (theta, phi) -> (theta + eta sin theta, phi):
    # Exact O(eta^2) Jacobian expansion, total sphere area conservation under change of variables,
    # nonconstant even angular average for uniform incoming density, first-order variation at xi = 0
    # for dipole-modulated density, and zero p_xi dependence
    expected_J_series = (
        1
        + 2 * xs["eta_s"] * sp.cos(xs["th"])
        + xs["eta_s"] ** 2 * (sp.cos(xs["th"]) ** 2 - sp.sin(xs["th"]) ** 2 / 2)
    )
    assert sp.simplify(xi["J_eta_series"] - expected_J_series) == 0
    assert xi["sphere_area_series"] == 1
    assert xi["max_sphere_area_err"] < 1e-14
    assert sp.simplify(xi["a_q_unif_series"] - xs["rho0"] * (1 - xs["eta_s"] ** 2 / 6)) == 0
    assert (
        sp.simplify(
            xi["a_q_dip_series"]
            - xs["rho0"] * (1 + xs["c1_s"] * xs["eta_s"] / 3 - xs["eta_s"] ** 2 / 6)
        )
        == 0
    )
    assert sp.simplify(xi["d2_uq_unif_dxi2_at_0"] - xs["rho0"] * (1 - xs["eps_s"]) / 3) == 0
    assert (
        sp.simplify(
            xi["d_uq_dip_dxi_at_0"]
            + xs["c1_s"] * xs["rho0"] * (1 - xs["eps_s"]) * (1 + xs["c1_s"] ** 2 / 3) / 3
        )
        == 0
    )
    assert xi["d_uq_dpxi"] == 0

    # Non-wrapping interior shift operator checks (zero periodic wraparound!)
    assert xi["shift_isometry_err"] < 1e-14
    assert xi["comm_out_unif_phase"] < 1e-14
    assert xi["comm_out_dip_phase"] < 1e-14
    assert 0.003117 < xi["comm_out_unif_trans"] < 0.003118
    assert 0.007890 < xi["comm_out_dip_trans"] < 0.007891
    assert abs(xi["comm_out_unif_trans"] - xi["expected_unif_trans"]) < 1e-14
    assert abs(xi["comm_out_dip_trans"] - xi["expected_dip_trans"]) < 1e-14
    assert -0.05020 < xi["num_du_dip_dxi_0"] < -0.05018
    assert 0.1573 < xi["num_d2u_unif_dxi2_0"] < 0.1574


def test_exact_replica_compression_unitary_mixing_and_page2_cycle_variance_bound():
    """Certify exact compressed weight matrices K_V = P_V W P_V and R_V(2) for matched equal-area
    states (= 1/N with nontrivial w_0 != 1) versus unitarily mixed unequal-area states
    (strictly 1/N < R_V(2) <= 1/(c N)), global floor c R_V(2) rank(V) <= 1, and v5 Appendix D.2,
    Eqs. (D.24)-(D.25), with Candler's (S17) quarter-gap refinement on a single compatible
    noncommuting ([P, W] != 0) projection with an explicit K-Lipschitz response operator and
    non-Hermitian product A B witness.
    """
    res = replica_compression_and_cycle_bound()
    c_floor = res["c_floor"]
    w0 = res["w0"]

    # Non-trivial weights (kills mutant replacing weight with 1)
    assert abs(c_floor - 0.023693449707324264) < 1e-12
    assert abs(w0 - 0.13031800778310343) < 1e-12

    # 1. Matched fixed-area states: K_V = w_0 I_N -> R_V(2) = 1/N
    assert [r["N"] for r in res["matched_records"]] == [2, 5, 13, 65]
    for rec in res["matched_records"]:
        assert abs(rec["tr_K"] - rec["N"] * w0) < 1e-13
        assert abs(rec["R2"] - rec["inv_N"]) < 1e-14
        assert abs(rec["global_prod"] - c_floor) < 1e-14

    # 2. Mismatched unequal-area states after nontrivial Cayley unitary mixing
    assert res["U_cayley_err"] < 1e-14
    assert [r["N"] for r in res["mismatched_records"]] == [3, 5, 8]
    for rec in res["mismatched_records"]:
        assert rec["off_diag_norm"] > 0.05  # genuinely non-diagonal compressed matrix
        assert c_floor - 1e-12 <= rec["min_eig"] < rec["max_eig"] <= 1.0 + 1e-12
        assert abs(rec["eig_spread"] - (rec["max_eig"] - rec["min_eig"])) < 1e-14
        assert rec["eig_spread"] > 0.1
        # Strict separation from 1/N (refutes asserting 1/N on unequal weights!)
        assert abs(rec["inv_N"] - 1.0 / rec["N"]) < 1e-15
        assert rec["R2"] > rec["inv_N"] + 0.03
        assert abs(rec["upper_bound"] - 1.0 / (c_floor * rec["N"])) < 1e-12
        assert abs(rec["c_R2_N"] - c_floor * rec["R2"] * rec["N"]) < 1e-14
        assert rec["R2"] <= rec["upper_bound"] + 1e-12
        assert rec["c_R2_N"] <= 1.0 + 1e-12
    m0 = res["mismatched_records"][0]
    assert abs(m0["R2"] - 0.37159564225655856) < 1e-10
    assert abs(m0["off_diag_norm"] - 0.34021381245263094) < 1e-10
    assert abs(m0["eig_spread"] - 0.5388508670693946) < 1e-10

    # 3. Symbolic + single-projection compatible noncommuting v5 App. D.2 Eqs. (D.24)-(D.25)
    #    / Candler (S17) quarter-gap bound (ALL FOUR inequalities on the EXACT SAME P_cyc!)
    delta_sym = list(res["symbolic_delta_P_at_choice"].free_symbols)[0]
    assert sp.simplify(res["symbolic_delta_P_at_choice"] - delta_sym / 4) == 0
    assert sp.simplify(res["symbolic_quarter_gap_coeff"] + delta_sym / 4) == 0

    assert res["m_rank"] == 12
    assert res["r_cycle"] == 6
    assert abs(res["w_half"] - 0.08) < 1e-15
    assert abs(res["K_num"] - 0.008) < 1e-15
    assert abs(res["delta_eta_num"] - 0.4) < 1e-15
    assert 0.00171 < res["comm_PW_norm"] < 0.00172  # genuinely noncommuting [P, W] != 0

    # Inequality (1): Tr(P(I - E)) <= m / r on P_cyc (exact equality 2 == 12 / 6)
    assert abs(res["tr_P_out"] - 2.0) < 1e-12
    assert abs(res["m_over_r"] - 2.0) < 1e-15
    assert res["tr_P_out"] <= res["m_over_r"] + 1e-12
    # Plus separate balanced sufficient conditions w <= w_crit and r >= r_crit BOTH hold on P_cyc
    assert abs(res["w_crit"] - 8.838834764831843) < 1e-10
    assert res["w_half"] <= res["w_crit"]
    assert res["r_cycle"] >= res["r_crit"]
    assert 4.862 < res["r_crit"] < 4.863

    # Weight floor D_P >= c * m
    assert abs(res["c_times_m"] - 12.0 * c_floor) < 1e-12
    assert 2.51721 < res["D_P"] < 2.51722
    assert res["D_P"] >= res["c_times_m"] - 1e-12

    # Inequality (2): actual variance <= w^2 + s_*^2 / (r c) on the SAME P_cyc
    assert 0.80521 < res["actual_var"] < 0.80522
    assert 63.3150 < res["analytic_var_bound"] < 63.3151
    assert 0.0 < res["actual_var"] <= res["analytic_var_bound"]

    # Inequality (3): K * sqrt(actual_var) <= K * sqrt(analytic_var_bound) <= delta_eta / 4 on P_cyc
    assert 0.004409 < res["Delta_P_lip_exact"] < 0.004411
    assert 0.007178 < res["Delta_P_actual_bound"] < 0.007179
    assert 0.063656 < res["Delta_P_analytic_bound"] < 0.063657
    assert res["Delta_P_lip_exact"] <= res["Delta_P_actual_bound"] + 1e-12
    assert res["Delta_P_actual_bound"] <= res["Delta_P_analytic_bound"] + 1e-12
    assert res["Delta_P_analytic_bound"] <= 0.25 * res["delta_eta_num"]

    # Inequality (4): Re Z_P[X] <= -(1/4) delta_eta D_P <= -(1/4) delta_eta c rank P on the SAME P_cyc
    assert -0.51455 < res["Z_P_lip"] < -0.51454
    assert -0.48538 < res["Re_Z_P_actual_upper"] < -0.48537
    assert -0.34321 < res["Re_Z_P_analytic_upper"] < -0.34320
    assert -0.25173 < res["quarter_gap_D_P_rhs"] < -0.25172
    assert -0.028433 < res["quarter_gap_rhs"] < -0.028432
    assert res["Z_P_lip"] <= res["Re_Z_P_actual_upper"] + 1e-12
    assert res["Re_Z_P_actual_upper"] <= res["Re_Z_P_analytic_upper"] + 1e-12
    assert res["Re_Z_P_analytic_upper"] <= res["quarter_gap_D_P_rhs"] + 1e-12
    assert res["quarter_gap_D_P_rhs"] <= res["quarter_gap_rhs"] + 1e-12

    # Non-Hermitian product A B of two bounded self-adjoint operators witnesses need for Re Z_P[X]
    assert res["A_herm_err"] < 1e-15
    assert res["B_herm_err"] < 1e-15
    assert abs(res["tr_rho_AB_imag"] - 0.0006799621853300353) < 1e-12


def test_resolvent_tail_regulator_rank_growth_and_uniform_gaussian_lattice():
    """Certify the resolvent-tail regulator rank-growth & replica-floor theorem (v5 Eq. C.14)
    on the circle control with independent zero-padded Fourier shifts (zero np.roll), sharpness
    and negative controls for tau^2, (1 - tau^2), and Gram factor (1 + eta), and the
    uniform-in-k Gaussian probe lattice spacing bound across k = 4..64.
    """
    # Direct unit test that zero-padded shift does NOT wrap around like np.roll
    probe_vec = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
    assert np.array_equal(shift_fourier_zero_padded(probe_vec, 2), np.array([0.0, 0.0, 1.0, 2.0, 3.0]))
    assert np.array_equal(shift_fourier_zero_padded(probe_vec, -2), np.array([3.0, 4.0, 5.0, 0.0, 0.0]))

    reg = resolvent_tail_circle_regulator()
    sym_map = {sym.name: sym for sym in reg["margin_above"].free_symbols}
    lam_s, L_s, ell_s = sym_map["lam"], sym_map["L"], sym_map["ell"]
    # Check exact rational spectral inequality margins
    assert sp.simplify(reg["margin_below"].subs({L_s: 4, lam_s: 2}) - sp.Rational(5, 9)) == 0
    assert sp.simplify(reg["margin_above"].subs({L_s: 4, ell_s: 2, lam_s: 4}) - sp.Rational(7, 36)) == 0
    assert abs(reg["tau"] - 2.0 / 3.0) < 1e-15
    assert abs(reg["one_minus_tau2"] - 5.0 / 9.0) < 1e-15
    assert reg["boundary_tail_norm"] == 0.0
    assert reg["probe_norm_err"] < 1e-14
    assert 1.32 < reg["gram_norm"] < 1.34

    # Circle control across interior and exact-eigenvalue boundary cutoffs
    recs = reg["circle_records"]
    assert len(recs) == 9
    for rec in recs:
        assert rec["rank_num"] == rec["rank_formula"]
        assert rec["op_ineq_slack"] >= -1e-15
        assert rec["S_N"] <= rec["lhs_rank_budget"] + 1e-12
        assert rec["replica_prod_eq"] <= rec["replica_rhs"] + 1e-12
        assert rec["replica_prod_nonunif"] <= rec["replica_rhs"] + 1e-12
        if rec["R_cut"] >= 4:
            assert rec["R2_nonunif"] > rec["R2_eq"]

    # Exact-eigenvalue boundary cutoff check (R = 8 -> rank = 17)
    r8 = [r for r in recs if r["label"] == "R=8_exact"][0]
    assert r8["rank_num"] == 17

    # Polynomial O(1/R^2) decay of resolvent commutator from R = 128 -> 256 -> 512
    r128, r256, r512 = recs[-3], recs[-2], recs[-1]
    assert r128["max_e_N"] > 3.5 * r256["max_e_N"]
    assert r256["max_e_N"] > 3.5 * r512["max_e_N"]

    # High-cutoff R = 512 check: small commutator, exact slack/S_N/R2_nonunif, certified rank > 3.0
    assert r512["rank_num"] == 1025
    assert r512["max_e_N"] < 0.006
    assert abs(r512["op_ineq_slack"] - 0.00043381569541717235) < 1e-12
    assert abs(r512["S_N"] - 2.3062015893827215) < 1e-10
    assert abs(r512["R2_nonunif"] - 0.0011262403969477027) < 1e-12
    assert abs(r512["replica_rhs"] - reg["gram_norm"] * (5.0 / 9.0)) < 1e-14
    assert abs(r512["lhs_rank_budget"] - r512["replica_rhs"] * 1025) < 1e-12
    assert abs(r512["replica_prod_nonunif"] - 0.2 * r512["R2_nonunif"] * r512["S_N"]) < 1e-14
    assert r512["certified_rank_lb"] > 3.0
    assert abs(r512["R2_eq"] - 1.0 / 1025.0) < 1e-14

    # Approximately linear growth of S_k and certified rank lower bound across k = 4, 8, 12, 16
    # at fixed R = 512 (S_k / k stays within 0.006 of the R -> oo fixed-k limit 44/225 ~= 0.195556)
    kg = reg["k_growth_records"]
    assert [g["k"] for g in kg] == [4, 8, 12, 16]
    expected_Sk = (0.780299, 1.551643, 2.306202, 3.036375)
    for g_rec, exp_s in zip(kg, expected_Sk):
        assert abs(g_rec["S_k"] - exp_s) < 1e-5
    for idx in range(len(kg) - 1):
        assert kg[idx + 1]["S_k"] > kg[idx]["S_k"] + 0.7
        assert kg[idx + 1]["certified_rank_lb"] > kg[idx]["certified_rank_lb"] + 0.9
    # At fixed R = 512, S_k / k decreases slightly with k (larger shifts see larger commutator error)
    slopes = [g["S_k"] / g["k"] for g in kg]
    assert slopes[0] > slopes[1] > slopes[2] > slopes[3]
    assert abs(slopes[-1] - 44.0 / 225.0) < 0.006
    assert kg[-1]["certified_rank_lb"] > 4.0

    # Negative controls: dropping tau^2, omitting/shrinking (1 - tau^2), omitting Gram factor (1 + eta)
    assert abs(reg["neg_drop_tau2_naive_sum"] - 10.0 / (2.01**2)) < 1e-14  # violates rank P = 1 if tau^2 dropped!
    assert reg["neg_drop_tau2_true_S"] == 0.0
    assert abs(reg["sharp_S"] - 0.75) < 1e-15
    assert abs(reg["sharp_lb_correct"] - 1.0) < 1e-15
    assert abs(reg["sharp_lb_omitted"] - 0.75) < 1e-15  # omitting (1 - tau^2) loses sharpness
    assert abs(reg["wrong_factor_lhs"] - 0.25) < 1e-15  # wrong (1 - tau)^2 fails!
    assert 4.01369 < reg["mass_on_rank1"] < 4.01370  # violates rank P = 1 if Gram factor is omitted!
    assert 5.20448 < reg["gram_tight_norm"] < 5.20449
    assert reg["mass_on_rank1"] <= reg["gram_tight_norm"] + 1e-12

    # Uniform-in-k Gaussian probe lattice spacing bound across k = 4, 8, 16, 32, 64
    gau = gaussian_probe_lattice_uniform_bound()
    assert gau["geom_bound_diff"] == 0
    expected_gau = (
        (1.0, 0.25, 2.096294, 1.222266, 2.970762),
        (0.7, 0.10, 3.525141, 1.095137, 2.528007),
        (2.5, 0.05, 1.090111, 1.048724, 2.290811),
    )
    for case, (sig_e, eta_e, s_e, n_last_e, bad_e) in zip(gau["cases"], expected_gau):
        assert case["ks"] == (4, 8, 16, 32, 64)
        assert case["sigma"] == sig_e and case["eta"] == eta_e
        assert abs(case["s_star"] - s_e) < 1e-5
        assert abs(case["s_crude_64"] - np.sqrt(2.0 * np.log(63.0 / eta_e)) / sig_e) < 1e-12
        norms = case["norms"]
        assert case["s_star"] < case["s_crude_64"]
        assert all(norms[i] < norms[i + 1] for i in range(len(norms) - 1))
        assert abs(norms[-1] - n_last_e) < 1e-5
        assert norms[-1] < case["ceiling"]
        # Negative control: compressed spacing 0.4 * s_* violates 1 + eta
        assert abs(case["bad_norm_k32"] - bad_e) < 1e-5
        assert case["bad_norm_k32"] > case["ceiling"] + 0.8


def test_regulator_negative_controls_non_fibrewise_extension_and_cdf_plateau():
    """Certify five structural negative controls and continuous plateau witnesses:
      (i)  Threshold saturation T_N = (ell + 1/N) I (rank 0 despite b_N^2 -> tau^2);
      (ii) Moving observer Omega_N (rank 1 despite ||[P_N, e^{itx}] Omega_N|| -> 0);
      (iii) T oplus 0 vs. zero-extended P_ell = 1_{[0, ell]}(T) P_M (rank 5 vs. rank 2);
      (iv) Non-fibrewise self-adjoint extension counterexample T = -d_y^2 with J = 2|phi><phi| - I
           (rank 1 for 0 <= ell < pi^2 despite p_x-free differential expression);
      (v)  Continuous CDF phase construction with genuine interior flat plateau [-1, 1],
           exact orthonormality, Bessel leakage >= 1 - d/N, and Riemann-Lebesgue maximal leakage.
    """
    neg = regulator_negative_controls()

    # (i) Threshold saturation T_N = (ell + 1/N) I
    sats = neg["sat_records"]
    assert [r["N"] for r in sats] == [10, 100, 10**4, 10**8]
    for rec in sats:
        expected_b_sq = (2.0 / (5.0 + 1.0 / rec["N"])) ** 2
        assert abs(rec["tau_sq"] - 0.16) < 1e-15
        assert abs(rec["b_N_sq"] - expected_b_sq) < 1e-15
        assert abs(rec["gap_below_tau_sq"] - (rec["tau_sq"] - rec["b_N_sq"])) < 1e-15
        assert rec["b_N_sq"] < rec["tau_sq"]
        assert rec["S_val"] == 0.0
        assert rec["rank_P"] == 0
    assert sats[-1]["gap_below_tau_sq"] < 1e-8

    # (ii) Moving observer Omega_N escaping fixed-observer survival
    assert neg["moving_norm_sq_sym"] == 1
    mov_syms = {sym.name: sym for sym in neg["moving_phase_ov_sym"].free_symbols}
    N_s, t_s = mov_syms["N"], mov_syms["t"]
    assert sp.simplify(neg["moving_phase_ov_sym"] - sp.exp(-(t_s**2) / (4 * N_s**2))) == 0
    assert sp.simplify(neg["moving_comm_sq_sym"] - (1 - sp.exp(-(t_s**2) / (2 * N_s**2)))) == 0
    assert sp.simplify(neg["moving_fix_ov_sq_sym"] - 2 * N_s / (N_s**2 + 1)) == 0
    mov = neg["moving_records"]
    assert [r["N"] for r in mov] == [2, 10, 50, 200]
    for r in mov:
        assert r["rank_P"] == 1 and r["moving_survival"] == 1.0
        assert abs(r["comm_norm"] - np.sqrt(1.0 - np.exp(-(2.5**2) / (2.0 * r["N"] ** 2)))) < 1e-14
        assert abs(r["fixed_survival"] - 2.0 * r["N"] / (r["N"] ** 2 + 1.0)) < 1e-14
    assert mov[0]["comm_norm"] > mov[-1]["comm_norm"]
    assert mov[-1]["comm_norm"] < 0.01
    assert mov[-1]["fixed_survival"] < 0.011

    # (iii) T oplus 0 vs. zero-extended P_ell = 1_{[0, ell]}(T) P_M
    assert neg["rank_P_ell_true"] == 2
    assert neg["rank_P_oplus_0_bad"] == 5
    assert neg["P_ell_vs_R_err"] < 1e-14
    assert neg["P_ell_on_Mperp_norm"] < 1e-14
    assert abs(neg["P_bad_on_v_perp"] - 1.0) < 1e-12
    assert abs(neg["P_diff_on_v_perp"] - 1.0) < 1e-12

    # (iv) Non-fibrewise self-adjoint extension counterexample
    nf = non_fibrewise_extension_counterexample(N_x=12, N_y=40)
    assert nf["J_sq_minus_I"] == sp.zeros(3, 3)
    assert nf["J_on_phi"] == sp.zeros(3, 1)
    assert nf["J_on_v_orth"] == sp.zeros(3, 1)
    assert nf["H_sym_err"] < 1e-12
    assert nf["rank_twisted"] == 1
    assert abs(nf["lam0_twisted"]) < 1e-11
    assert abs(nf["lam1_twisted"] - nf["antiperiodic_exact_disc"]) < 1e-10
    assert abs(nf["lam1_twisted"] - nf["pi_sq"]) < 0.01
    assert abs(nf["bc_violation"] - 1.7377236812995582) < 1e-10
    assert abs(nf["comm_P_Ut_twisted"] - 0.8688618406497758) < 1e-10
    assert abs(nf["bc_violation"] - 2.0 * nf["comm_P_Ut_twisted"]) < 1e-10
    # Fibrewise control J = +I retains all N_x modes and commutes with U_t
    assert nf["rank_fibrewise"] == nf["N_x"] == 12
    assert nf["comm_P_Ut_fibrewise"] < 1e-12

    # (v) Continuous CDF phase construction with genuine interior flat plateau [-1, 1]:
    #     verified at BOTH quad_order = 96 AND quad_order = 94 using QR-orthogonalized
    #     isometries and the numerically stable squared inequality leak^2 + ||P U_t P||^2 >= 1 - eps
    expected_tilted = (0.9826080261823017, 0.9457549202718676, 0.9331450804868854)
    for q_ord in (96, 94):
        cdf = cdf_phase_plateau_and_bessel(N_states=16, quad_order=q_ord)
        assert cdf["sym_lobe_mass"] == sp.Rational(1, 2)
        assert cdf["sym_F_right_endpoints"] == (sp.Rational(1, 2), sp.Integer(1))
        assert cdf["sym_F_right_deriv_diff"] == 0
        assert cdf["sym_orth_results"] == {0: 1, 1: 0, 2: 0, 3: 0}
        assert cdf["plateau_density_max"] == 0.0
        assert cdf["plateau_F_spread"] == 0.0
        assert cdf["F_all_min_step"] >= 0.0
        assert 0.5 < cdf["F3_endpoints"][0] < cdf["F3_endpoints"][1] < 1.0
        assert cdf["F3_endpoints"][1] > 0.9999
        assert abs(cdf["total_norm"] - 1.0) < 1e-14
        assert cdf["gram_err"] < 1e-14
        assert cdf["Q_orth_isom_err"] < 1e-14
        assert cdf["Q_rl_isom_err"] < 1e-14
        assert cdf["T_fib_sym_err"] < 1e-14
        assert cdf["T_fib_eig_u_err"] < 1e-13
        assert cdf["T_fib_eig_v_err"] < 1e-13
        assert cdf["T_fib_trace_err"] < 1e-13
        assert cdf["T_fib_det_err"] < 1e-13
        assert cdf["clock_prob_spread"] < 1e-14
        assert cdf["clock_second_moment_spread"] < 1e-13

        assert [b["d_rank"] for b in cdf["bessel_records"]] == [1, 3, 5]
        for brec, exp_t in zip(cdf["bessel_records"], expected_tilted):
            assert abs(brec["mean_leak_aligned"] - brec["bessel_floor"]) < 1e-13
            assert abs(brec["mean_leak_tilted"] - exp_t) < 1e-10
            assert brec["bessel_floor"] + 0.04 < brec["mean_leak_tilted"] < 1.0

        rls = cdf["rl_records"]
        # Test t = 0 separately (zero leakage, unit norm)
        assert rls[0]["t"] == 0.0
        assert rls[0]["leak_norm"] < 1e-12
        assert abs(rls[0]["norm_PUtP"] - 1.0) < 1e-14
        assert 0.495 < rls[1]["leak_norm"] < 0.496
        assert rls[2]["leak_norm"] > 0.999
        assert rls[3]["leak_norm"] > 0.999999
        assert rls[4]["leak_norm"] > 0.999999
        # Squared inequality leak^2 + ||P U_t P||^2 >= 1 - eps_num (no sqrt(1 - norm^2) instability!)
        # plus compressed-unitary contractivity ||P U_t P||_2 <= 1 and pinned t = 2 norm
        for rrec in rls:
            sq_sum = rrec["leak_norm"] ** 2 + rrec["norm_PUtP"] ** 2
            assert abs(rrec["squared_sum"] - sq_sum) < 1e-15
            assert sq_sum >= 1.0 - 1e-12
            assert 0.0 <= rrec["norm_PUtP"] <= 1.0 + 1e-13
        assert 0.99481 < rls[1]["norm_PUtP"] < 0.99482
