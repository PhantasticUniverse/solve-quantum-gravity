"""Layer 1 pytest witnesses for closed-cut SWAP/cycle defects vs. open-cut
gluing and anti-Wick non-operator-convexity (`Audit 43`).
"""

from __future__ import annotations

import mpmath as mp
import sympy as sp

from gluing_and_antiwick_audit import (
    _iv_hi,
    _iv_lo,
    closed_cut_swap_and_cycle_symbolic,
    open_convergent_closed_divergent_step_witness,
    pure_rational_povm_jensen_reversal,
    s32_s34_antiwick_tail_crossover_check,
)


def test_closed_cut_swap_and_multistep_cycle_defect_symbolic():
    sym = closed_cut_swap_and_cycle_symbolic()
    assert sym["swap_identity_diff"] == 0
    assert sym["hs_identity_diff"] == 0
    assert sym["comm_identity_diff"] == 0
    assert sym["replica_gap_diff"] == 0
    for m in (2, 3, 4):
        assert sym["telescope_diffs"][m].is_zero_matrix
        assert sym["qkrp_induction_diffs"][m].is_zero_matrix


def test_open_convergent_closed_divergent_step_countermodel_and_controls():
    wit = open_convergent_closed_divergent_step_witness()
    c = wit["c"]
    recs = wit["step_records"]

    # 1. Open-cut 3-step amplitudes converge monotonically and obey v5 Eq. (4.59)
    errs = wit["open_m3_errs"]
    bnds = wit["open_m3_v5_bounds"]
    ns_op = (4, 8, 16, 32, 64, 128)
    for k_i in range(len(ns_op) - 1):
        assert errs[ns_op[k_i + 1]] < errs[ns_op[k_i]]
    for n_val in ns_op:
        assert errs[n_val] <= bnds[n_val] + 1e-14
    assert 0.122 < errs[4] < 0.123
    assert 0.00175 < errs[128] < 0.00176
    assert 0.805 < bnds[4] < 0.806
    assert 0.0720 < bnds[128] < 0.0721

    # 2. Closed-cut divergence, exact SWAP/HS^2 identity, replica-ratio bounds, and m = 3, 4 cycle bounds
    assert [r["N"] for r in recs] == [8, 16, 32, 64, 128, 256]
    for i, r in enumerate(recs):
        rk = r["rank"]
        assert abs(r["tr_PW2P_minus_tr_PWP2"] - r["hs2_trunc"]) < 1e-12
        tail_diff = r["exact_hs2"] - r["hs2_trunc"]
        assert 0.0 < tail_diff <= r["trunc_tail_ub"] <= 1.2 * tail_diff
        assert abs(r["gap_ratio"]) < 1e-14
        assert 1.0 / rk - 1e-14 <= r["R_P_2"] <= r["R_tilde_2"] <= 1.0 / r["tr_PWP"] + 1e-14
        assert r["R_tilde_2"] <= 1.0 / (c * rk) + 1e-14
        assert abs(r["m3_bound"] - 3.0 * r["exact_hs2"]) < 1e-14
        assert abs(r["m4_bound"] - 6.0 * r["exact_hs2"]) < 1e-14
        assert 0.0 < r["defect_m3"] <= r["m3_bound"] + 1e-12
        assert 0.0 < r["defect_m4"] <= r["m4_bound"] + 1e-12
        if i > 0:
            assert r["exact_hs2"] > recs[i - 1]["exact_hs2"]
            assert r["tr_PWP"] > recs[i - 1]["tr_PWP"]
            assert r["defect_m3"] > recs[i - 1]["defect_m3"]
            assert r["defect_m4"] > recs[i - 1]["defect_m4"]
            assert r["R_P_2"] < recs[i - 1]["R_P_2"]
    assert 0.595 < recs[0]["defect_m3"] < 0.596
    assert 0.993 < recs[-1]["defect_m3"] < 0.994
    assert 0.784 < recs[0]["defect_m4"] < 0.785
    assert 1.308 < recs[-1]["defect_m4"] < 1.309

    # 3. Commuting floor negative control: Delta_ex == 0 yet linear trace diverges & R_P(2) = 1/rank -> 0
    comm = wit["comm_records"]
    assert [rc["N"] for rc in comm] == [8, 32, 128]
    assert all(rc["delta_ex"] == 0.0 for rc in comm)
    for rc in comm:
        rk = 2 * rc["N"] + 1
        assert abs(rc["tr_PWP"] - c * rk) < 1e-12
        assert abs(rc["R_P_2"] - 1.0 / rk) < 1e-14
    assert comm[-1]["tr_PWP"] > comm[0]["tr_PWP"]
    assert comm[-1]["R_P_2"] < comm[0]["R_P_2"]

    # 4. Non-diagonal trace-class negative control: HS^2 -> 0 and closed traces converge
    tc = wit["tc_records"]
    assert [t["N"] for t in tc] == [8, 24, 48]
    assert 8.7e-7 < tc[0]["hs2_tc"] < 8.8e-7
    assert tc[-1]["hs2_tc"] < tc[1]["hs2_tc"] < tc[0]["hs2_tc"] < 1e-4
    assert abs(tc[-1]["tr_PKP"] - wit["tr_K_tc"]) < 1e-10
    assert abs(tc[-1]["tr_PKP2"] - wit["tr_K_tc2"]) < 1e-10
    assert abs(wit["tr_K_tc"] - 3.0) < 1e-12
    assert abs(wit["tr_K_tc2"] - 5.0 / 3.0) < 1e-12

    # 5. Direct Hilbert-Schmidt non-Cauchy separation ||C_b(P_32 - P_16)||_HS^2 >= c * rank(P_32 - P_16)
    assert wit["rank_diff_32_16"] == 32
    assert abs(wit["phi_non_cauchy_sq"] - 19.2) < 1e-12
    assert wit["phi_non_cauchy_sq"] >= c * wit["rank_diff_32_16"] - 1e-12


def test_pure_rational_povm_kadison_vs_anticommutator_reversal():
    # Low-precision outward-containment check on interval endpoint extractors
    old_iv = mp.iv.dps
    try:
        with mp.workdps(15):
            mp.iv.dps = 15
            x5 = mp.iv.mpf(1) / mp.iv.mpf(5)
            lo5, hi5 = _iv_lo(x5), _iv_hi(x5)
            with mp.workdps(60):
                exact5 = mp.mpf(1) / mp.mpf(5)
                assert lo5 <= exact5 <= hi5
                assert hi5 - lo5 < mp.mpf("1e-13")
    finally:
        mp.iv.dps = old_iv

    povm = pure_rational_povm_jensen_reversal()

    assert povm["isom_diff"].is_zero_matrix
    assert povm["V_psi"] == sp.Matrix([1, 2, 0])
    assert povm["D2_det"] == 0
    assert povm["D2_tr"] == sp.Rational(1508, 81)
    assert povm["comm_Tf2_D2"] == sp.Matrix([[0, sp.Rational(3416, 27)], [sp.Rational(-3416, 27), 0]])
    assert povm["decomp_diff"].is_zero_matrix

    # Degree-4 mechanism: both V^T M^2 Q M^2 V and D_2^2 are > 0 on psi, yet {T_f^2, D_2} is strictly < 0
    assert povm["psi_term_q"] > 0
    assert povm["psi_term_d2sq"] > 0
    assert povm["psi_term_ac"] < 0
    assert povm["psi_term_q"] + povm["psi_term_ac"] + povm["psi_term_d2sq"] == sp.Rational(-30464, 729)

    # Kadison-Schwarz (p = 2) holds on psi; Berezin-Lieb trace holds for p = 2..6; psi reverses for p = 3..6
    assert povm["pow_records"][2]["psi_gap"] == sp.Rational(16, 9)
    assert povm["pow_records"][2]["rhs_T_fp"] == 16
    expected_gaps = {
        3: sp.Rational(-32, 81),
        4: sp.Rational(-30464, 729),
        5: sp.Rational(-2164160, 6561),
        6: sp.Rational(-118151744, 59049),
    }
    for p, exp_gap in expected_gaps.items():
        rec = povm["pow_records"][p]
        assert rec["trace_diff"] > 0
        assert rec["psi_gap"] == exp_gap
        assert rec["rhs_T_fp"] == 2 ** (p + 2)
        assert rec["lhs_Tfp"] > rec["rhs_T_fp"]

    # 60-dps mpmath.iv exponential reversal at c = 1/2
    assert 30.556 < povm["exp_cl_hi"] < 30.557
    assert 103714.84 < povm["exp_Tf2_lo"] < 103714.85
    assert povm["exp_Tf2_lo"] > povm["exp_cl_hi"]


def test_s32_s34_antiwick_vacuum_sector_tail_crossover():
    res = s32_s34_antiwick_tail_crossover_check(K=160, dps=45)

    # Direct full (Q2, P2) parity-4 decoupling & exact S34 Lemma 2 Gamma matrix cross-check
    assert res["conj_err"] == 0.0
    assert res["odd_diff_max"] < 1e-35
    assert 0.0 < res["s34_lemma2_max_err"] < 1e-30

    # Order-2 Kadison-Schwarz on vacuum
    assert 2.5531 < res["vac_A2"] < 2.5532
    assert 3.2732 < res["cl_ell2"] < 3.2733
    assert res["vac_A2"] < res["cl_ell2"]

    # Vacuum clock bound inside S34's [0.42, 1 - 10^{-150}] theorem band & below S34 Lemma 5 ceiling
    assert 0.8611 < res["s_over_Lam_lo"] <= res["s_over_Lam_ub"] < 0.8612
    assert 3.279 < res["vac_tau_ub"] < 3.280
    assert 6.480 < res["s34_lemma5_ceiling_ub"] < 6.481
    assert res["vac_tau_ub"] < res["s34_lemma5_ceiling_ub"]

    # Interior 0 (mod 4) spectral tail crossover around E ~= 17.45
    modes = res["tail_modes"]
    assert len(modes) == 24
    assert 14.26 < modes[0]["E"] < 14.28
    assert 23.58 < modes[-1]["E"] < 23.59
    cross_mode = [m for m in modes if m["j"] == 25][0]
    assert 17.44 < cross_mode["E"] < 17.45
    assert 75.86 < cross_mode["neg_ln_w"] < 75.88
    assert 76.09 < cross_mode["gauss_E2_over_4"] < 76.10
    assert cross_mode["exceeds_gauss"] is True
    low_modes = [m for m in modes if m["E"] <= 17.0]
    high_modes = [m for m in modes if m["E"] >= 17.5]
    assert len(low_modes) >= 5
    assert len(high_modes) >= 10
    assert all(not m["exceeds_gauss"] for m in low_modes)
    assert all(m["exceeds_gauss"] for m in high_modes)
    assert all(3.5 <= m["neg_ln_w_over_E"] <= 5.0 for m in high_modes)
