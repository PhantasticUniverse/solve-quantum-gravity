"""Pytest Layer 1 witnesses for Audit 41 Module 1: coupled 10-component symbol,
two-parameter bulk parameter-ellipticity, Lopatinskii-Shapiro / Jordan classification,
35-dps numerical verification, and arbitrary-k flat excised-cone natural tube BCs.
"""

from __future__ import annotations

import sympy as sp
from sympy import Rational as R, diff, expand, simplify, sqrt

from tube_ellipticity_and_natural_bcs import (
    flat_cone_arbitrary_k_natural_bcs_and_chc_controls,
    full_10comp_symbol_and_bulk_ellipticity,
    lopatinskii_jordan_and_oblique_classification,
    verify_35dps_lopatinskii_and_bulk_eigenvalues,
)


def test_full_10comp_symbol_and_beta_bulk_parameter_ellipticity():
    """Certify full 10-component K_{alpha, beta} factorization, alpha_gf = 1 bulk failure for beta != 0,
    and bulk-elliptic two-parameter positive control at (alpha_gf, beta_gf) = (2, 1/4)."""
    res = full_10comp_symbol_and_bulk_ellipticity()
    s, mu, a_gf, b_gf, x_var, r_lam = res["symbols"]

    assert res["det_g_dw"] == -64
    assert res["det_g_sc"] == -4
    assert res["eh_gauge_residual"] == sp.zeros(4, 4)
    assert res["m10_a1_b0_check"] == sp.zeros(10, 10)
    assert res["block_decoupling_zero"] is True
    assert res["vec_blocks_identical"] is True

    # Exact block & full 10x10 determinant factorizations
    assert expand(res["det_tt"] - (mu + s**2 - 1) ** 2) == 0
    assert expand(res["det_vec"] - (mu + s**2 - 1) * (a_gf * mu + s**2 - 1) / a_gf) == 0
    assert expand(res["det_sc_b0"] - (mu + s**2 - 1) ** 2 * (a_gf * mu + s**2 - 1) ** 2 / a_gf**2) == 0
    assert expand(res["det_10_b0"] - (mu + s**2 - 1) ** 6 * (a_gf * mu + s**2 - 1) ** 4 / a_gf**4) == 0

    # Full two-parameter scalar bulk polynomial Q_{alpha, beta}(X, mu) and (2, 1/4) positive control
    q_ab_exp = expand(
        a_gf * mu**2
        + (a_gf + 1 - 4 * b_gf - 8 * b_gf**2) * x_var * mu
        + (1 - 2 * b_gf) ** 2 * x_var**2
    )
    assert expand(res["q_ab"] - q_ab_exp) == 0
    assert res["sc_2p_factorization_residual"] == 0
    assert expand(
        res["det_sc_2p"] - (mu + s**2 - 1) * (a_gf * mu + s**2 - 1) * q_ab_exp.subs(x_var, s**2 - 1) / a_gf**2
    ) == 0
    assert expand(
        res["det_10_2p"] - (mu + s**2 - 1) ** 5 * (a_gf * mu + s**2 - 1) ** 3 * q_ab_exp.subs(x_var, s**2 - 1) / a_gf**4
    ) == 0
    assert expand(
        res["bulk_poly_r_2p"] - (a_gf * r_lam**2 + (8 * b_gf**2 + 4 * b_gf - a_gf - 1) * r_lam + (1 - 2 * b_gf) ** 2)
    ) == 0
    assert res["bulk_eigs_a2_bquarter"] == {R(1, 4): 1, R(1, 2): 4, sp.Integer(1): 5}
    assert res["r_2p_at_a2_bquarter"] == [R(1, 4), R(1, 2)]

    # alpha_gf = 1 specialization: bulk parameter-ellipticity fails for every beta != 0
    q_exp = expand(mu**2 + 2 * (1 - 2 * b_gf - 4 * b_gf**2) * x_var * mu + (1 - 2 * b_gf) ** 2 * x_var**2)
    assert expand(res["q_beta"] - q_exp) == 0
    assert res["sc_a1_factorization_residual"] == 0
    assert res["raw_sc_factorization_residual"] == 0
    assert expand(res["det_10_a1"] - (mu + s**2 - 1) ** 8 * q_exp.subs(x_var, s**2 - 1)) == 0

    # Bulk eigenvalue quadratic, reduced/full discriminant, critical roots, and failure across all beta != 0
    assert expand(res["bulk_poly_r"] - (r_lam**2 + 2 * (4 * b_gf**2 + 2 * b_gf - 1) * r_lam + (1 - 2 * b_gf) ** 2)) == 0
    assert expand(res["reduced_discriminant"] - 8 * b_gf**2 * (2 * b_gf**2 + 2 * b_gf - 1)) == 0
    assert expand(res["full_discriminant"] - 32 * b_gf**2 * (2 * b_gf**2 + 2 * b_gf - 1)) == 0
    assert res["disc_roots"] == [(-1 - sqrt(3)) / 2, (-1 + sqrt(3)) / 2]

    # Exact complex conjugate pair at beta = 1/4 and beta = -1/4
    r_q_set = set(res["r_at_beta_quarter"])
    assert r_q_set == {R(1, 4) - sp.I * sqrt(3) / 4, R(1, 4) + sp.I * sqrt(3) / 4}
    r_nq_set = set(res["r_at_beta_neg_quarter"])
    assert r_nq_set == {R(5, 4) - sp.I * sqrt(11) / 4, R(5, 4) + sp.I * sqrt(11) / 4}

    # Exact degenerate bulk roots at beta = 1/2: mu/X in {0, 2} <=> lambda/p^2 in {-2, 0}
    assert res["mu_over_x_at_half"] == [0, 2]
    assert res["r_at_beta_half"] == [-2, 0]

    # Outside complex interval: both real bulk roots <= 0 (explicitly verified at beta = 1 and algebraically)
    assert res["r_at_beta_one"] == [-5 - 2 * sqrt(6), -5 + 2 * sqrt(6)]
    assert all(float(rt.evalf()) < 0.0 for rt in res["r_at_beta_one"])
    assert expand(res["sum_of_r_roots"] - 2 * (1 - 2 * b_gf - 4 * b_gf**2)) == 0
    assert expand(res["prod_of_r_roots"] - (1 - 2 * b_gf) ** 2) == 0
    assert res["sum_decomp_residual"] == 0


def test_lopatinskii_jordan_classification_type1_type2_type3_and_oblique():
    """Certify exact mu = 0 Jordan-chain and mu != 0 Lopatinskii classification for Type I/II/III and oblique i*Gamma^1."""
    res = lopatinskii_jordan_and_oblique_classification()
    a_gf, b_gf, s, s1, s2, mu = res["symbols"]

    # First-principles variational delta q' cancellation and exact natural BC expressions in both sectors
    assert res["dp_v"] == {"u02(r)": 0, "u12(r)": 0}
    assert res["dp_s"] == {"u00(r)": 0, "u01(r)": 0, "u11(r)": 0, "uT(r)": 0}
    r_v = next(sym for sym in res["nat_v"]["u02(r)"].free_symbols if sym.name == "r")
    u02_f, u12_f = sp.Function("u02")(r_v), sp.Function("u12")(r_v)
    u00_f, u01_f, u11_f, uT_f = [sp.Function(nm)(r_v) for nm in ("u00", "u01", "u11", "uT")]
    assert simplify(res["nat_v"]["u02(r)"] - (u12_f - diff(u02_f, r_v)) / a_gf) == 0
    assert simplify(res["nat_v"]["u12(r)"] - (u02_f - diff(u12_f, r_v))) == 0
    assert simplify(
        res["nat_s"]["u00(r)"] - (-2 * u01_f - diff(u00_f, r_v) + diff(u11_f, r_v) + 2 * diff(uT_f, r_v)) / (4 * a_gf)
    ) == 0
    assert simplify(
        res["nat_s"]["u01(r)"] - (-u00_f / 2 + u11_f / 2 - uT_f - diff(u01_f, r_v)) / a_gf
    ) == 0
    assert simplify(
        res["nat_s"]["u11(r)"]
        - (4 * a_gf * diff(uT_f, r_v) + 2 * u01_f + diff(u00_f, r_v) - diff(u11_f, r_v) - 2 * diff(uT_f, r_v)) / (4 * a_gf)
    ) == 0
    assert simplify(
        res["nat_s"]["uT(r)"]
        - (
            a_gf * (-2 * u01_f + diff(u11_f, r_v) + diff(uT_f, r_v))
            + u01_f + diff(u00_f, r_v) / 2 - diff(u11_f, r_v) / 2 - diff(uT_f, r_v)
        ) / a_gf
    ) == 0
    assert res["dim_vec_jordan"] == 2
    assert res["dim_sc_jordan"] == 4

    # Exact mu = 0 Jordan-chain determinants for all alpha_gf != 1 (Type II passes for all alpha_gf > 0, incl. 2)
    assert simplify(res["det_vec_j_i"] - (-2 * a_gf / (a_gf - 1))) == 0
    assert simplify(res["det_vec_j_ii_lit"] - (2 / (a_gf - 1))) == 0
    assert simplify(res["det_vec_j_ii_nat"] - (-2 / (a_gf - 1))) == 0
    assert res["det_vec_j_iii"] == 0
    assert res["det_vec_j_ii_lit"].subs(a_gf, 2) == 2
    assert res["det_vec_j_ii_nat"].subs(a_gf, 2) == -2

    assert res["det_sc_j_i"] == 0
    assert simplify(res["det_sc_j_ii_nat"] - 1 / (2 * (a_gf - 1) ** 2)) == 0
    assert simplify(res["det_sc_j_ii_lit"] - a_gf / (a_gf - 1) ** 2) == 0
    assert res["det_sc_j_iii"] == 0

    # Explicit nullmodes and negative controls across ALL alpha_gf > 0
    assert res["v0_el"] == [0, 0, 0, 0]
    assert res["v0_type1"] == [0, 0, 0, 0]
    # Negative control: normal diffeomorphism v_0 alone fails Type III natural BCs with (0, 0, 0, -2) != 0
    assert res["v0_type3_neg_control"] == [0, 0, 0, -2]

    # Tangential diffeomorphisms v_1 (scalar) and v_2 (vector) annihilate ALL Type III natural BCs
    assert res["v1_el"] == [0, 0, 0, 0]
    assert res["v1_type3"] == [0, 0, 0, 0]
    assert res["v2_null_el"] == [0, 0]
    assert res["v2_null_type3"] == [0, 0]
    assert res["v2_null_type2"] == [-1, 0]  # Type II kills v_2 via h_02 = 0

    # Exact mu != 0 basis-invariant Lopatinskii ratios across all alpha_gf > 0
    vr = res["vec_ratios_mu"]
    assert simplify(vr["I"] - s1 * (s2**2 - 1) / (s1 * s2 - 1)) == 0
    assert simplify(vr["II_lit"] - (-s2 * (s1**2 - 1) / (s1 * s2 - 1))) == 0
    assert simplify(vr["II_nat"] - (s2 * (s1**2 - 1) / (s1 * s2 - 1))) == 0
    assert simplify(vr["III"] - (s1**2 - 1) * (s2**2 - 1) / (a_gf * (s1 * s2 - 1))) == 0

    sr = res["sc_ratios_mu"]
    assert simplify(sr["I"] - (s2**2 - 1) / 2) == 0
    assert simplify(sr["II_nat"] - s1**2 * s2 / (4 * a_gf)) == 0
    assert simplify(sr["II_lit"] - s1**2 * s2 / 2) == 0
    assert simplify(sr["III"] - (-s1**2 * (s2**2 - 1) / (4 * a_gf**2))) == 0

    # Exact alpha_gf = 1 scalar evaluations (confirming Type I/III vanish at s=1 <=> mu=0, Type II != 0)
    assert simplify(res["det_a1_sc_i"] - (s**2 - 1) / 2) == 0
    assert simplify(res["det_a1_sc_ii_nat"] - s**3 / 4) == 0
    assert simplify(res["det_a1_sc_ii_lit"] - s**3 / 2) == 0
    assert simplify(res["det_a1_sc_iii"] - (-s**2 * (s**2 - 1) / 4)) == 0

    # Bulk-elliptic two-parameter point (alpha_gf, beta_gf) = (2, 1/4) at mu = 0:
    # Type I and Type III STILL fail Lopatinskii-Shapiro, while Type II natural passes and vector block is beta-free
    assert res["dp_s_2q"] == {"u00(r)": 0, "u01(r)": 0, "u11(r)": 0, "uT(r)": 0}
    assert res["dim_sc_jordan_2q"] == 4
    assert res["det_sc_2q_i"] == 0
    assert res["det_sc_2q_ii_nat"] == R(1, 2)
    assert res["det_sc_2q_iii"] == 0
    assert res["vec_tr_zero"] == 0

    # Oblique tangential-derivative matrix i*Gamma^1 in Type I for general beta
    ig1 = res["i_gamma_1"]
    assert ig1[0, 0] == 0 and ig1[1, 1] == 0
    assert simplify(ig1[0, 1] - 2 * sp.I / (1 - 2 * b_gf)) == 0
    assert simplify(ig1[1, 0] - (-sp.I * (R(1, 2) + b_gf))) == 0
    eigs_sq = {simplify(ev**2) for ev in res["oblique_eigs"]}
    assert eigs_sq == {simplify((1 + 2 * b_gf) / (1 - 2 * b_gf))}
    assert simplify(res["oblique_det_s"] - (s**2 - (1 + 2 * b_gf) / (1 - 2 * b_gf))) == 0
    assert simplify(res["oblique_min_lap_mu_root"] - (-4 * b_gf / (1 - 2 * b_gf))) == 0
    assert res["oblique_min_lap_mu_root"].subs(b_gf, 0) == 0
    assert res["oblique_min_lap_mu_root"].subs(b_gf, R(1, 4)) == -2


def test_35dps_lopatinskii_determinants_and_complex_bulk_eigenvalues():
    """Verify 35-dps mpmath Type I/II/III Lopatinskii determinants and complex 10x10 bulk eigenvalues."""
    res = verify_35dps_lopatinskii_and_bulk_eigenvalues()

    # All 35-dps Lopatinskii-Shapiro ratios match closed-form theorems to < 1e-33 on O(1) rays
    # and < 1e-23 even at near-degenerate mu = -1e-12 (expected O(|mu|) Jordan-collision conditioning)
    for nm, err in res["max_err_sc_rays"].items():
        assert err < 1e-33, f"scalar ray {nm} error {err}"
    for nm, err in res["max_err_vec_rays"].items():
        assert err < 1e-33, f"vector ray {nm} error {err}"
    for nm, err in res["max_err_sc_small"].items():
        assert err < 1e-23, f"scalar small-mu {nm} error {err}"
    for nm, err in res["max_err_vec_small"].items():
        assert err < 1e-23, f"vector small-mu {nm} error {err}"

    # Verify mu -> 0^- scaling (1e-6 -> 1e-12): Type I (scalar) and Type III (scalar + vector) scale linearly ~ 1e6,
    # whereas Type II (natural, including alpha_gf = 2!) and Type I (vector) remain strictly O(1) nonzero
    expected_limits = {
        "alpha=0.5": (1.0 / 2.0, 2.0 / 1.5, 1.0 / 1.5),
        "alpha=2.0": (1.0 / 8.0, 2.0 / 3.0, 4.0 / 3.0),
        "alpha=5.0": (1.0 / 20.0, 2.0 / 6.0, 10.0 / 6.0),
    }
    for a_key, (lim_sc_ii, lim_vec_ii, lim_vec_i) in expected_limits.items():
        sc = res["mu0_scaling"][a_key]
        assert abs(sc["sc_I_ratio_1e6"] - 1e6) < 1e2
        assert abs(sc["sc_III_ratio_1e6"] - 1e6) < 1e2
        assert abs(sc["vec_III_ratio_1e6"] - 1e6) < 1e2
        assert abs(sc["sc_II_nat_at_1e_12"] - lim_sc_ii) < 1e-10
        assert abs(sc["vec_II_nat_at_1e_12"] - lim_vec_ii) < 1e-10
        assert abs(sc["vec_I_at_1e_12"] - lim_vec_i) < 1e-10

    # Full 10x10 bulk eigenvalues at unit real momentum p = (3/5, 4/5, 0, 0) verified to < 1e-33
    # (10x10 raw det scales by |1 - lam|^8 ~ 2e8 at beta = 1, giving < 1e-24 raw det residual)
    bb = res["bulk_benchmarks"]
    for label in ("beta_0", "beta_quarter", "beta_neg_quarter", "beta_half", "beta_one", "alpha2_beta_quarter"):
        assert bb[label]["max_eig_err"] < 1e-33, f"{label} eig err {bb[label]['max_eig_err']}"
        assert bb[label]["char_det_residual"] < 1e-24, f"{label} char det err {bb[label]['char_det_residual']}"

    # Confirm all six benchmark pairs: beta=0, complex conjugate pairs at beta=+-1/4, degenerate {0, -2} at beta=1/2,
    # negative real roots at beta=1, and strictly positive real spectrum {1/4, 1/2, 1} at (alpha_gf, beta_gf) = (2, 1/4)
    assert bb["beta_0"]["nontrivial_pair"] == [(1.0, 0.0), (1.0, 0.0)]
    q_pair = bb["beta_quarter"]["nontrivial_pair"]
    assert abs(q_pair[0][0] - 0.25) < 1e-15 and abs(q_pair[0][1] - (-float(sqrt(3) / 4))) < 1e-15
    assert abs(q_pair[1][0] - 0.25) < 1e-15 and abs(q_pair[1][1] - float(sqrt(3) / 4)) < 1e-15
    nq_pair = bb["beta_neg_quarter"]["nontrivial_pair"]
    assert abs(nq_pair[0][0] - 1.25) < 1e-15 and abs(nq_pair[0][1] - (-float(sqrt(11) / 4))) < 1e-15
    assert abs(nq_pair[1][0] - 1.25) < 1e-15 and abs(nq_pair[1][1] - float(sqrt(11) / 4)) < 1e-15
    assert bb["beta_half"]["nontrivial_pair"] == [(-2.0, 0.0), (0.0, 0.0)]
    one_pair = bb["beta_one"]["nontrivial_pair"]
    assert abs(one_pair[0][0] - float(-5 - 2 * sqrt(6))) < 1e-14 and one_pair[0][1] == 0.0
    assert abs(one_pair[1][0] - float(-5 + 2 * sqrt(6))) < 1e-14 and one_pair[1][1] == 0.0
    assert bb["alpha2_beta_quarter"]["nontrivial_pair"] == [(0.25, 0.0), (0.5, 0.0)]


def test_flat_cone_arbitrary_k_alpha_invariance_and_chc_brane_controls():
    """Certify arbitrary-k flat excised-cone geometric alpha-independence and Ch.C inconsistent-brane controls."""
    res = flat_cone_arbitrary_k_natural_bcs_and_chc_controls()
    r, alpha, k_int, d1_sym = res["symbols"]
    uA, vA, cA = [sp.Function(nm)(r) for nm in ("uA", "vA", "cA")]
    uB, vB = [sp.Function(nm)(r) for nm in ("uB", "vB")]
    uC = sp.Function("uC")(r)

    # Exact delta q' cancellation
    assert res["dp_a"] == {"uA(r)": 0, "vA(r)": 0, "cA(r)": 0}
    assert res["dp_b"] == {"uB(r)": 0, "vB(r)": 0}

    # Exact arbitrary-k Ch.A + trace natural BCs and strict alpha-independence in orthonormal frame D1 = k_int/(alpha*r)
    assert simplify(res["bcs_a"]["uA(r)"] - (-alpha * r / 2 * diff(uA, r) - alpha * uA - k_int * vA / 2)) == 0
    assert simplify(res["bcs_a"]["vA(r)"] - (-alpha * r / 2 * diff(vA, r) - alpha * vA - k_int * (uA + cA) / 2)) == 0
    assert simplify(res["bcs_a"]["cA(r)"] - (-k_int * vA / 2)) == 0
    assert res["geom_a_alpha_free"] is True
    assert simplify(res["geom_a"]["uA(r)"] - (diff(uA, r) + 2 * uA / r + d1_sym * vA)) == 0
    assert simplify(res["geom_a"]["vA(r)"] - (diff(vA, r) + 2 * vA / r + d1_sym * (uA + cA))) == 0
    assert simplify(res["geom_a"]["cA(r)"] - d1_sym * vA) == 0

    # Exact arbitrary-k Ch.B natural BCs and strict alpha-independence
    assert simplify(res["bcs_b"]["uB(r)"] - (-alpha * r / 2 * diff(uB, r) - alpha * uB / 2 - k_int * vB / 2)) == 0
    assert simplify(res["bcs_b"]["vB(r)"] - (-alpha * r / 2 * diff(vB, r) - alpha * vB / 2 - k_int * uB / 2)) == 0
    assert res["geom_b_alpha_free"] is True
    assert simplify(res["geom_b"]["uB(r)"] - (diff(uB, r) + uB / r + d1_sym * vB)) == 0
    assert simplify(res["geom_b"]["vB(r)"] - (diff(vB, r) + vB / r + d1_sym * uB)) == 0

    # Helicity-projected Robin traces are strictly alpha-independent for all k_int
    assert simplify(res["s_a_plus"] - (2 - k_int / alpha) / r) == 0
    assert simplify(res["s_a_minus"] - (2 + k_int / alpha) / r) == 0
    assert simplify(res["s_a_sum"] - 4 / r) == 0
    assert simplify(res["s_b_plus"] - (1 - k_int / alpha) / r) == 0
    assert simplify(res["s_b_minus"] - (1 + k_int / alpha) / r) == 0
    assert simplify(res["s_b_sum"] - 2 / r) == 0
    assert res["replica_resp_geom"] == 0

    # Ch.C inconsistent-brane negative controls (none yields +2!)
    chc = res["chc_controls"]
    for label in ("no_brane", "minus_alpha_s", "nu_only", "minus_s_only"):
        assert chc[label]["dp_cancel"] == 0

    assert simplify(chc["no_brane"]["bc"] - (-alpha * r * diff(uC, r) - 2 * alpha * uC)) == 0
    assert simplify(chc["no_brane"]["S_C"] - 2 / r) == 0
    assert simplify(chc["no_brane"]["a4_720SE"] - (-8 * alpha)) == 0
    assert chc["no_brane"]["replica_resp"] == 0

    assert chc["minus_alpha_s"]["S_C"] == 0
    assert simplify(chc["minus_alpha_s"]["bc"] - (-alpha * r * diff(uC, r))) == 0
    assert chc["minus_alpha_s"]["a4_720SE"] == 0
    assert chc["minus_alpha_s"]["replica_resp"] == 0

    assert simplify(chc["nu_only"]["bc"] - (-alpha * r * diff(uC, r) - 2 * uC)) == 0
    assert simplify(chc["nu_only"]["S_C"] - 2 / (alpha * r)) == 0
    assert chc["nu_only"]["a4_720SE"] == -8
    assert chc["nu_only"]["replica_resp"] == -8
    assert chc["nu_only"]["replica_resp"] != 2

    assert simplify(chc["minus_s_only"]["bc"] - (-alpha * r * diff(uC, r) - 2 * alpha * uC + 2 * uC)) == 0
    assert simplify(chc["minus_s_only"]["S_C"] - 2 * (alpha - 1) / (alpha * r)) == 0
    assert simplify(chc["minus_s_only"]["a4_720SE"] - (8 - 8 * alpha)) == 0
    assert chc["minus_s_only"]["replica_resp"] == +8
    assert chc["minus_s_only"]["replica_resp"] != 2
