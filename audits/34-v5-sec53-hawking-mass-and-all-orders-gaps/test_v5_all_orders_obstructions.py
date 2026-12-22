"""Pytest Layer 1 witnesses for surviving & newly exposed obstructions in arXiv:2611.34924v5 App. D.3."""

from __future__ import annotations

import mpmath as mp
import sympy as sp

from v5_all_orders_obstructions import (
    canonical_wavepacket_uv_slope_iv,
    multimode_quadrupole_d70_iv,
    oneloop_d72_d74_and_nonregular_dilution_iv,
    single_mode_d70_exact_and_fock_spectrum,
    universal_d70_wick_theorem_symbolic,
    zpe_and_shale_divergence_iv,
)


def test_v5_d69_uv_slope_breakdown_for_canonical_graviton():
    """Certify in mpmath.iv that canonical wavepackets breach (D.69)'s eta << 1 at k ~ s and diverge in the UV."""
    import numpy as np

    s_val = 100
    r_low = canonical_wavepacket_uv_slope_iv(s_val=s_val, k_val=25)
    r_win = canonical_wavepacket_uv_slope_iv(s_val=s_val, k_val=100)
    r_uv = canonical_wavepacket_uv_slope_iv(s_val=s_val, k_val=1600)

    # Independent high-resolution trapezoidal cross-check of exact closed-form I_v2 at k = 25 and k = 100
    for k_chk, r_chk in ((25, r_low), (100, r_win)):
        v_grid = np.linspace(0.2, 1.0, 20001)
        u_grid = np.sin(np.pi * (v_grid - 0.2) / 0.8) * np.sin(k_chk * (v_grid - 0.2))
        iv2_num = float(np.trapezoid((v_grid**2) * (u_grid**2), v_grid))
        assert abs(float(r_chk["I_v2"].mid) - iv2_num) < 1e-8

    # Tight two-sided enclosures on amplitude and slope
    assert r_uv["amp_upper"].b < r_win["amp_at_peak"].a
    assert r_win["amp_upper"].b < r_low["amp_at_peak"].a
    assert mp.mpf("0.0362") < r_win["amp_at_peak"].a and r_win["amp_upper"].b < mp.mpf("0.0363")

    # Inside the counted mode window (k = s = 100), eta >= |d_v h_k| already exceeds 3.62 (breaching eta << 1)!
    assert mp.mpf("3.620") < r_win["eta_lb"].a and r_win["eta_lb"].b < mp.mpf("3.622")
    # Increasing k by 16x (100 -> 1600) multiplies slope by ~4.002x (certified two-sided in mpmath.iv)
    ratio_slope = r_uv["slope_at_zero"] / r_win["slope_at_zero"]
    assert mp.mpf("4.000") < ratio_slope.a and ratio_slope.b < mp.mpf("4.005")
    assert mp.mpf("14.49") < r_uv["eta_lb"].a and r_uv["eta_lb"].b < mp.mpf("14.50")


def test_v5_d70_universal_fourth_order_superposition_negativity():
    """Certify the universal M != 0 obstruction to (D.70): number-state positivity fails on 0+4 superpositions."""
    # 1. Exact symbolic proof for general 2x2 symmetric M and Hermitian N:
    #    <0|F^2|(B^dag)^2 0> = ||(B^dag)^2|0>||^2 = (1/2)(Tr M^2)^2 + Tr(M^4) > 0, independent of N!
    wick = universal_d70_wick_theorem_symbolic()
    assert wick["vac_F2_diff"] == 0
    assert wick["offdiag_minus_norm4_sq"] == 0
    assert wick["norm4_sq_minus_trace_formula"] == 0
    assert wick["offdiag_N_independence"] == 0
    assert wick["d70_margin_10_diff"] == 0
    assert wick["ccr_val"] == 1
    assert wick["signed_20_F_00_diff"] == 0

    # 2. Single-mode exact closed form: (D.70) holds on every |m>, yet 0+4 superposition reaches 5 - sqrt(106)/2 < 0
    #    and higher Fock cutoffs (n_max = 4 -> 40 -> 120) decrease monotonically toward the continuous-spectrum infimum -1/2!
    sm4 = single_mode_d70_exact_and_fock_spectrum(n_max=4)
    sm40 = single_mode_d70_exact_and_fock_spectrum(n_max=40)
    sm120 = single_mode_d70_exact_and_fock_spectrum(n_max=120)
    m = sp.Symbol("m", integer=True, nonnegative=True)
    theta = sp.Symbol("theta", real=True)
    assert sp.simplify(sm4["diag_shift"] - m * (m + 1) / 2) == 0
    assert sp.simplify(sm4["lam_min_04"] - (5 - sp.sqrt(106) / 2)) == 0
    # Verify delta_theta explicitly attains lam_min_04 at tan(2*theta_*) = sqrt(6)/10 (positive theta)
    th_star = sp.Rational(1, 2) * sp.atan(sp.sqrt(6) / 10)
    assert sp.simplify(sm4["delta_theta"].subs(theta, th_star) - sm4["lam_min_04"]) == 0
    assert sm4["lam_min_04_iv"].b < mp.mpf("-0.147815")
    assert sm4["lam_min_04_iv"].a > mp.mpf("-0.147816")
    # Verify exact parity between compressed Fock matrix min_eval_float and mpmath.iv Rayleigh quotient
    assert abs(sm4["min_eval_float"] - float(sm4["rayleigh_iv"].mid)) < 1e-12
    assert abs(sm40["min_eval_float"] - float(sm40["rayleigh_iv"].mid)) < 1e-12
    assert abs(sm120["min_eval_float"] - float(sm120["rayleigh_iv"].mid)) < 1e-12
    # At n_max = 4 the exact Rayleigh witness reproduces 5 - sqrt(106)/2
    assert sm4["rayleigh_iv"].b < mp.mpf("-0.147815") and sm4["rayleigh_iv"].a > mp.mpf("-0.147816")
    # Strict monotonic descent below -0.315 (n_max=40) and below -0.362 (n_max=120) toward -0.5
    assert mp.mpf("-0.316") < sm40["rayleigh_iv"].a and sm40["rayleigh_iv"].b < mp.mpf("-0.315")
    assert mp.mpf("-0.364") < sm120["rayleigh_iv"].a and sm120["rayleigh_iv"].b < mp.mpf("-0.362")
    assert sm120["rayleigh_iv"].b < sm40["rayleigh_iv"].a

    # 3. Multi-mode symmetry-enforced (<F>_0 = 0) 2-mode pair with nonzero number-conserving N:
    #    Cross-check trace formulas vac_F2 = (1/2) Tr(M^2), norm4_sq = (1/2)(Tr M^2)^2 + Tr(M^4) == offdiag_raw
    M2 = [[1.0, 0.3], [0.3, -1.0]]
    N2 = [[0.5, 0.2], [0.2, -0.5]]
    res_2m = multimode_quadrupole_d70_iv(M_list=M2, N_list=N2)
    # Exact M2^2 = [[1.09, 0], [0, 1.09]] => Tr(M2^2) = 2.18, Tr(M2^4) = 2 * 1.09^2 = 2.3762
    assert abs(float(res_2m["vac_F2"].mid) - 1.09) < 1e-12
    expected_n4 = 0.5 * (2.18**2) + 2.0 * (1.09**2)
    assert abs(float(res_2m["norm4_sq"].mid) - expected_n4) < 1e-12
    assert abs(float(res_2m["offdiag_raw"].mid) - expected_n4) < 1e-12
    # Also check N2 actually enters alpha (differing from N = 0) and pin lam_minus two-sided!
    res_2m_zeroN = multimode_quadrupole_d70_iv(M_list=M2, N_list=[[0.0, 0.0], [0.0, 0.0]])
    assert res_2m["alpha"].a > res_2m_zeroN["alpha"].b + mp.mpf("0.5")
    assert mp.mpf("-0.283") < res_2m["lam_minus"].a and res_2m["lam_minus"].b < mp.mpf("-0.282")

    # 4. Complete 5-mode j=2 angular multiplet realization (traceless symmetric M and N, <F>_0 = 0):
    M_j2 = [
        [1.0, 0.0, 0.25, 0.0, 0.0],
        [0.0, -0.5, 0.0, 0.25, 0.0],
        [0.25, 0.0, -1.0, 0.0, 0.25],
        [0.0, 0.25, 0.0, -0.5, 0.0],
        [0.0, 0.0, 0.25, 0.0, 1.0],
    ]
    N_j2 = [
        [0.4, 0.0, 0.0, 0.0, 0.0],
        [0.0, -0.2, 0.0, 0.0, 0.0],
        [0.0, 0.0, -0.4, 0.0, 0.0],
        [0.0, 0.0, 0.0, -0.2, 0.0],
        [0.0, 0.0, 0.0, 0.0, 0.4],
    ]
    res_j2 = multimode_quadrupole_d70_iv(M_list=M_j2, N_list=N_j2)
    assert abs(float(res_j2["offdiag_raw"].mid) - float(res_j2["norm4_sq"].mid)) < 1e-12
    assert mp.mpf("-0.634") < res_j2["lam_minus"].a and res_j2["lam_minus"].b < mp.mpf("-0.633")


def test_v5_p11_shale_obstruction_and_zpe_divergence_persist_on_d42_d48():
    """Certify that v5 (D.42)/(D.48) inherits divergent Bogoliubov squeezing and infinite ZPE across j >= 2."""
    # Exact low-J check (J = 2): sum_{j=2}^2 j(2j+1) = 10 => zpe_lb = (2*pi/100)*10 = pi/5; mode_mult = 2*5 = 10
    r2 = zpe_and_shale_divergence_iv(J_max=2, s_val=100)
    assert abs(float(r2["zpe_lb"].mid) - float(mp.pi / 5)) < 1e-12
    assert abs(float(r2["shale_sum_lb"].mid) - 4.0e-3) < 1e-12

    r20 = zpe_and_shale_divergence_iv(J_max=20, s_val=100)
    r200 = zpe_and_shale_divergence_iv(J_max=200, s_val=100)

    # Zero-point energy grows cubically (~ (4*pi/(3*s)) * J^3) -> +oo (two-sided enclosures!)
    assert mp.mpf("373") < r20["zpe_lb"].a and r20["zpe_lb"].b < mp.mpf("375")
    assert mp.mpf("338883") < r200["zpe_lb"].a and r200["zpe_lb"].b < mp.mpf("338884")
    # Bogoliubov HS^2 sum grows quadratically (~ 2 * c_shale * J^2) -> +oo, exiting K_A (two-sided!)
    assert mp.mpf("0.349") < r20["shale_sum_lb"].a and r20["shale_sum_lb"].b < mp.mpf("0.350")
    assert mp.mpf("32.31") < r200["shale_sum_lb"].a and r200["shale_sum_lb"].b < mp.mpf("32.33")
    ratio_sh = r200["shale_sum_lb"] / r20["shale_sum_lb"]
    assert mp.mpf("92.3") < ratio_sh.a and ratio_sh.b < mp.mpf("92.6")


def test_v5_d72_to_d74_one_loop_return_chain_and_a02_dilution_gap():
    """Verify (D.72)-(D.74) Cauchy-Schwarz/Renyi-2 chain and contrast floored vs unfloored non-regular sectors."""
    res = oneloop_d72_d74_and_nonregular_dilution_iv(s_hi=5, f_reg_num=1, f_reg_den=2, M_nonreg=10000)

    # Pin exact purities (5/8, 1/2) and von Neumann entropies
    assert abs(float(res["purities"][0].mid) - 0.625) < 1e-12
    assert abs(float(res["purities"][1].mid) - 0.5) < 1e-12
    assert mp.mpf("0.562") < res["vne"][0].a and res["vne"][0].b < mp.mpf("0.563")
    assert mp.mpf("0.693") < res["vne"][1].a and res["vne"][1].b < mp.mpf("0.694")

    # Exact (D.73)-(D.74) inequality chain with tight two-sided enclosures
    assert mp.mpf("0.0032") < res["vne_bound"].a and res["vne_bound"].b < mp.mpf("0.0033")
    assert res["cs_bound"].a > res["vne_bound"].b
    assert res["ratio_exact"].a > res["cs_bound"].b

    # (D.72) upper bound holds: 0 < R_V(2) <= 1 / Tr(K_V)
    assert res["R_unfloored"].a > mp.mpf("9.9e-5") and res["R_unfloored"].b < mp.mpf("1.01e-4")
    assert res["R_unfloored"].b <= res["d72_upper"].a + mp.mpf("1e-30")
    assert abs(float(res["R_with_floor_lb"].mid) - 0.125) < 1e-12
    # Also verify default-argument path matches explicit arguments
    res_def = oneloop_d72_d74_and_nonregular_dilution_iv()
    assert abs(float(res_def["R_with_floor_lb"].mid) - 0.125) < 1e-12
    assert abs(float(res_def["vne_bound"].mid) - float(res["vne_bound"].mid)) < 1e-12
