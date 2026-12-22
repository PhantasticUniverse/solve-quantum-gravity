"""Pytest Layer 1 witnesses for conical heat kernels, 10D Weyl theorem, and action variations."""

from __future__ import annotations

import sympy as sp

from collar_heat_kernel_and_weyl import (
    general_10d_weyl_theorem,
    schur_cigar_vs_cone_and_nambu_goto,
    sharp_cone_friedrichs_and_krein_mpmath,
    smooth_cap_vs_cut_annulus_variations,
    unification_table_2d_cone,
)


def test_sharp_cone_friedrichs_and_krein_jumps_30dps():
    """Verify a_1^F(alpha; s), Krein heat-trace jump (+nu), and zeta-det shift to < 1e-28."""
    res = sharp_cone_friedrichs_and_krein_mpmath()
    assert res["friedrichs_max_err"] < 1e-28
    assert res["heat_jump_max_err"] < 1e-28
    assert res["det_shift_max_err"] < 1e-28


def test_2d_cone_unification_table_and_susy_analyticity():
    """Verify -5/3, -17/3, -23/3, FM -13/3 -> -7/3 (+2), anomaly conservation, and SUSY analyticity."""
    res = unification_table_2d_cone()

    # Exact SUSY analyticity across alpha = 1 on both deficit and excess sides
    assert set(res["susy_analyticity"].keys()) == {(0, 0), (1, -1), (1, 1), (2, -2), (2, 2)}
    for (s, c), (sl_def, sl_exc, sl_fps) in res["susy_analyticity"].items():
        assert sl_def == sl_fps, f"Deficit slope mismatch for (s={s}, c={c})"
        assert sl_exc == sl_fps, f"Excess slope mismatch for (s={s}, c={c})"

    # Exact 2D C_alpha x R^2 unification table
    assert res["friedrichs_pure"] == sp.Rational(-5, 3)
    assert res["ghost_krein_shift"] == sp.Integer(-4)
    assert res["matched_collar_deficit_eh"] == sp.Rational(-17, 3)
    assert res["matched_collar_deficit_lich"] == sp.Rational(-17, 3)
    assert res["matched_collar_deficit_brane"] == sp.Rational(-17, 3)
    assert res["fps_brane"] == sp.Rational(-17, 3)
    assert res["fps_eh"] == sp.Rational(-23, 3)
    assert res["fps_lich"] == sp.Rational(-23, 3)

    # Spin-2-only Fursaev-Miele jump and conserved non-SUSY excess
    assert res["fm_spin2_only_fps"] == sp.Rational(-13, 3)
    assert res["fm_spin2_only_friedrichs"] == sp.Rational(-7, 3)
    assert res["fm_spin2_only_jump"] == sp.Integer(2)
    assert res["non_susy_excess"] == {
        "Delta_L": 4,
        "O_EH+O_gf": 4,
        "O_EH+O_gf+O_brane": 0,
    }


def test_general_10d_algebraic_weyl_tensor_theorem_and_replica_sum_rule():
    """Certify 360 b_4, Delta K_4 = -2*chi(S) on totally geodesic bolts, and X'(1) = -4 over all 10 Weyl DOF."""
    res = general_10d_weyl_theorem()

    # Full 10D algebraic Weyl space validation
    assert res["max_sym_err"] == 0
    assert res["max_bianchi_err"] == 0
    assert res["max_ric_err"] == 0
    assert res["weyl_space_rank"] == 10

    # Index contraction and curvature identities
    assert res["R_parallel_minus_2C2323"] == 0
    assert res["wrong_contraction"] == 0
    assert res["tr_Om2_vec_residual"] == 0
    assert res["tr_Om2_sym2_residual"] == 0
    assert res["tr_PC_Ebg_residual"] == 0
    assert res["projector_linear_shift_residual"] == 0

    # Exact 360 b_4 polynomials over all 10 Weyl parameters + K_exc
    assert res["res_bare"] == 0
    assert res["res_brane"] == 0
    assert res["res_lich"] == 0
    assert res["delta_360_b4_residual"] == 0

    # Universal totally geodesic bolt coefficients & S^2 specialization
    assert res["K4_bare_per_chi"] == sp.Rational(106, 45)
    assert res["K4_brane_per_chi"] == sp.Rational(16, 45)
    assert res["Delta_K4_per_chi"] == sp.Integer(-2)
    assert res["K4_bare_S2"] == sp.Rational(212, 45)
    assert res["K4_brane_S2"] == sp.Rational(32, 45)
    assert res["Delta_K4_S2"] == sp.Integer(-4)

    # First-order replica response and fixed-area flatness sum rule
    assert res["mult_exponent_diff"] == 0
    assert res["dA_dn_at_1"] == sp.Integer(4)
    assert res["entropy_op_at_1"] == sp.Rational(32, 45)
    assert res["X_remaining_p1"] == sp.Integer(-4)


def test_smooth_cap_vs_cut_annulus_action_and_neumann_bc():
    """Verify O_brane is genuine (no double counting) and fixed-area cut tube gives pure Neumann d'(eps)=0."""
    res = smooth_cap_vs_cut_annulus_variations()
    R0, n, r, f, c, d = res["R0"], res["n"], res["r"], res["f"], res["c"], res["d"]

    # Background identities (I_EH[cut]+I_GHY = I_EH[smooth] + s, not +(1-n)s)
    assert sp.simplify(res["L0_flat"] - (2 * R0**2 * sp.diff(f, r, 2) - 2 * f)) == 0
    assert sp.simplify(res["B0_flat"] - 2 * R0**2 * sp.diff(f, r)) == 0

    # 1st variation at r = eps: all normal derivatives cancel identically, leaving +n delta s
    assert res["ibp1_residual"] == 0
    assert all(val == 0 for val in res["bdy1_deriv_coeffs"])
    assert sp.simplify(res["bdy1_horizon"] - 2 * R0**2 * sp.diff(f, r) * c) == 0

    # 2nd variation on constant perturbations & smooth-at-tip cancellation
    assert res["L2_const_fpp_minus_B2_const_fp"] == 0
    d0 = sp.Symbol("d0", real=True)
    assert sp.simplify(res["s2_const"] - (-R0**2 * d0**2)) == 0
    assert res["smooth_tip_cancel"] == 0

    # Natural BC for Ch.C mode d(r) on cut sharp cone r >= eps
    assert res["bc_dp_no_brane"] == 0
    # Without -n*s: tachyonic Robin d' + (2/r) d = 0
    assert sp.simplify(res["bc_d_no_brane"] - R0**2 * n * (-r * sp.diff(d, r) - 2 * d)) == 0
    # With -n*s: pure Neumann d'(eps) = 0
    assert sp.simplify(res["bc_d_with_brane"] - (-R0**2 * n * r * sp.diff(d, r))) == 0


def test_schur_complement_cigar_vs_cone_audit29_and_isolated_nambu_goto():
    """Verify area-mode Schur complement, cigar-vs.-cone table, ghost decoupling, Audit 29 shift, and NG a_2."""
    res = schur_cigar_vs_cone_and_nambu_goto()

    # Single shared area zero-mode Schur complement
    assert res["schur_det_residual"] == 0

    # Exact branch accounting tables
    assert res["bare_branch"] == {
        "K4": sp.Rational(212, 45),
        "log_b_density": sp.Rational(167, 45),
        "w4": sp.Rational(167, 90),
        "c_D": sp.Rational(257, 90),
        "q": sp.Rational(257, 302),
        "c_M": sp.Rational(106, 45),
    }
    assert res["brane_branch"] == {
        "K4": sp.Rational(32, 45),
        "log_b_density": sp.Rational(-13, 45),
        "w4": sp.Rational(-13, 90),
        "c_D": sp.Rational(77, 90),
        "q": sp.Rational(77, 122),
        "c_M": sp.Rational(16, 45),
    }

    # Audit 29 continued-branch diagnostic (91/45 -> 121/45, exact difference +2/3)
    assert sp.simplify(res["cont_entropy_op"] - (res["C_s"] + res["J_s"])) == 0
    assert res["audit29_old"]["K4"] == sp.Rational(182, 45)
    assert res["audit29_old"]["c_M"] == sp.Rational(91, 45)
    assert res["audit29_consistent"]["K4"] == sp.Rational(242, 45)
    assert res["audit29_consistent"]["c_M"] == sp.Rational(121, 45)
    assert res["audit29_consistent"]["c_M"] - res["audit29_old"]["c_M"] == sp.Rational(2, 3)

    # Channel-by-channel smooth cigar bulk a_4(M_1) vs. conical K_4
    tbl = res["channel_table"]
    assert tbl["Ch.A"] == {
        "bulk": sp.Rational(37, 45),
        "K4_lich": sp.Rational(272, 45),
        "K4_eh": sp.Rational(92, 45),
        "K4_brane": sp.Rational(92, 45),
    }
    assert tbl["Ch.B"] == {
        "bulk": sp.Rational(-1, 45),
        "K4_lich": sp.Rational(-86, 45),
        "K4_eh": sp.Rational(-86, 45),
        "K4_brane": sp.Rational(-86, 45),
    }
    assert tbl["Ch.C"] == {
        "bulk": sp.Rational(37, 45),
        "K4_lich": sp.Rational(-28, 45),
        "K4_eh": sp.Rational(152, 45),
        "K4_brane": sp.Rational(-28, 45),
    }
    assert tbl["Ch.D"] == {
        "bulk": sp.Rational(117, 45),
        "K4_lich": sp.Rational(32, 45),
        "K4_eh": sp.Rational(32, 45),
        "K4_brane": sp.Rational(32, 45),
    }
    assert tbl["-2*Ghost"] == {
        "bulk": sp.Rational(22, 45),
        "K4_lich": sp.Rational(22, 45),
        "K4_eh": sp.Rational(22, 45),
        "K4_brane": sp.Rational(22, 45),
    }
    assert sum(row["bulk"] for row in tbl.values()) == sp.Rational(212, 45)
    assert sum(row["K4_lich"] for row in tbl.values()) == sp.Rational(212, 45)
    assert sum(row["K4_eh"] for row in tbl.values()) == sp.Rational(212, 45)
    assert sum(row["K4_brane"] for row in tbl.values()) == sp.Rational(32, 45)

    # Toy scalar mismatch & ghost Krein A_2 product-ansatz caveat
    # (0 only under naive 4D R_4=0 product ansatz; intrinsic S^2 R[q]/6 coupling gives -4/3 != 0)
    lam = res["lam"]
    assert sp.simplify(res["toy_bulk"] - (sp.Rational(1, 45) + lam**2 / 6)) == 0
    assert sp.simplify(res["toy_k4_sharp"] - (sp.Rational(1, 45) - lam / 6)) == 0
    assert res["delta_A2_gh_naive_4d_product"] == 0
    assert res["delta_A2_gh_intrinsic_s2"] == sp.Rational(-4, 3)

    # Isolated Nambu-Goto two-normal Jacobi operator on Schwarzschild bolt
    assert sp.simplify(res["jacobi_mass_sq"] - 1 / res["b_rad"] ** 2) == 0
    assert res["a2_ng"] == sp.Rational(-4, 3)
    assert res["mixed_ng_chC"] == 0
