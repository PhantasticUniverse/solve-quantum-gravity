"""Layer 1 pytest witnesses for compact-support CDF/Weyl probe lattices and
weighted Bergman-Toeplitz boundary-coercivity dichotomy (`Audit 43`).
"""

from __future__ import annotations

from fractions import Fraction

import mpmath as mp
import numpy as np
import pytest
import sympy as sp

from compact_and_bergman_audit import (
    _iv_hi,
    _iv_lo,
    _to_exact_iv,
    bergman_boundary_dichotomy_certified,
    compact_fibrewise_cdf_and_simplex,
    compact_support_weyl_probe_lattices,
    weighted_bergman_symbolic,
)


def test_compact_cdf_resolvent_tail_simplex_interval_and_atomic_control():
    res80 = compact_fibrewise_cdf_and_simplex(N_states=12, quad_order=80)
    res78 = compact_fibrewise_cdf_and_simplex(N_states=12, quad_order=78)

    for res in (res80, res78):
        # 1. Compact gapped interval [-2, 2] with zero-density interior plateau [-0.5, 0.5]
        assert res["interval_lobe_mass"] == sp.Rational(1, 2)
        assert res["interval_F_plateau_left"] == sp.Rational(1, 2)
        assert res["interval_F_plateau_right"] == sp.Rational(1, 2)
        assert res["interval_F_end"] == 1
        assert res["interval_orth"][0] == 1
        assert res["interval_orth"][1] == 0
        assert res["interval_orth"][2] == 0
        assert res["interval_orth"][3] == 0
        assert abs(res["int_total_norm"] - 1.0) < 1e-12
        assert res["int_gram_err"] < 1e-12
        assert res["int_comm_err"] < 1e-14
        assert res["b_int"] > res["tau_int"]
        assert abs(res["tau_int"] - 8.0 / 15.0) < 1e-14
        assert 0.6428 < res["b_int"] < 0.6429
        assert 0.5 < res["int_rank_lbs"][4] < 1.0 < res["int_rank_lbs"][8] < 2.0 < res["int_rank_lbs"][12]
        assert 2.159 < res["int_rank_lbs"][12] < 2.160
        assert abs(res["int_rank_lbs"][12] - 3.0 * res["int_rank_lbs"][4]) < 1e-12

        # 2. Fixed-total-area d = 3 compact simplex Delta_A^2 (v5 Eqs. (5.1)-(5.3), (C.14))
        assert res["simplex_cdf_diff"] == 0
        assert res["simplex_f0"] == 0
        assert res["simplex_f1"] == 1
        assert all(d == 0 for d in res["simplex_deriv_diffs"].values())
        assert res["simplex_orth"][0] == 1
        assert res["simplex_orth"][1] == 0
        assert res["simplex_orth"][2] == 0
        assert res["simplex_orth"][3] == 0
        assert abs(res["u_star_cs_floor"] - 1.5) < 1e-14
        assert 1.5 <= res["u_star_min"] < 1.5002
        assert 4.76 < res["u_star_max"] < 4.78
        assert 5.48 < res["ell"] < 5.49
        assert 0.421 < res["tau"] < 0.422
        assert abs(res["total_norm"] - 1.0) < 1e-12
        assert res["gram_err"] < 1e-12
        assert res["max_comm_err"] < 1e-14
        assert 0.6368 < res["b_N"] < 0.6369
        assert res["b_N"] > res["tau"]
        assert 2.73 < res["S_N"] < 2.74
        assert 3.32 < res["rank_lb"] < 3.33
        assert res["simplex_rank_lbs"][4] < res["simplex_rank_lbs"][8] < res["simplex_rank_lbs"][12]
        assert abs(res["simplex_rank_lbs"][12] - res["rank_lb"]) < 1e-12

        # 3. Atomic negative control collapses 6 phase probes to exact rank 2
        assert res["atom_rank"] == 2
        assert res["atom_zero_eigs_max"] < 1e-14
        assert 2.22 < res["atom_pos_eigs_min"] < 2.23
        assert abs(res["atom_trace"] - 6.0) < 1e-12

    # Quadrature-order stability check between quad_order = 80 and 78
    # (square-root edge singularity of sqrt(u_j) on Delta^2 converges algebraically)
    assert abs(res80["b_N"] - res78["b_N"]) < 1e-7
    assert abs(res80["b_int"] - res78["b_int"]) < 1e-12


def test_compact_support_weyl_probe_lattices_fejer_hann_and_poisson():
    res = compact_support_weyl_probe_lattices()

    # Exact SymPy mass, FT, W^{2,1} norm, and step Fourier coefficients
    assert res["fejer_mass"] == 1
    assert res["fejer_ft_diff"] == 0
    assert res["fejer_schur_diff"] == 0
    assert res["hann_mass"] == 1
    assert res["hann_bdy_val"] == 0
    assert res["hann_bdy_deriv"] == 0
    assert res["hann_ft_diff"] == 0
    assert res["hann_pp_L1_diff"] == 0
    assert res["step_ft_exact"][0] == 1
    assert res["step_ft_exact"][1] == sp.I / sp.pi
    assert res["step_ft_exact"][2] == 0
    assert res["step_ft_exact"][3] == sp.I / (3 * sp.pi)
    assert res["step_ft_exact"][4] == 0

    # Fejer Nyquist orthogonality, uniform off-lattice bound, GL cross-check, and bad spacing control
    assert res["ks"] == (4, 8, 16, 32, 64)
    assert abs(res["eta_fejer"] - 0.25) < 1e-15
    assert abs(res["eta_hann"] - 0.15) < 1e-15
    assert abs(res["step_poisson_ceiling"] - 1.5) < 1e-15
    assert all(err < 1e-14 for err in res["fejer_nyq_errs"])
    assert all(1.0 <= nv <= 1.0 + res["eta_fejer"] for nv in res["fejer_off_norms"])
    assert 1.042 < res["fejer_off_norms"][0] < 1.043
    assert 1.093 < res["fejer_off_norms"][-1] < 1.094
    assert res["fejer_gl_cross_err"] < 1e-12
    assert 2.40 < res["fejer_bad_norm"] < 2.41

    # Hann W^{2,1} uniform bound, GL cross-check, and bad spacing control
    assert all(1.0 <= nv <= 1.0 + res["eta_hann"] for nv in res["hann_norms"])
    assert 1.0085 < res["hann_norms"][0] < 1.0086
    assert 1.0113 < res["hann_norms"][-1] < 1.0114
    assert res["hann_gl_cross_err"] < 1e-12
    assert 1.78 < res["hann_bad_norm"] < 1.79

    # Discontinuous L^infty step sharp Poisson ceiling 2 M ||w||_infty = 1.5
    st_norms = res["step_poisson_norms"]
    assert res["step_gl_cross_err"] < 1e-12
    assert all(nv <= res["step_poisson_ceiling"] + 1e-12 for nv in st_norms)
    assert 1.488 < st_norms[0] < 1.489
    assert st_norms[0] < st_norms[1] < st_norms[2]
    assert st_norms[-1] > 1.499999
    # Off-lattice discontinuous step retains slow O(1/|m|) tails
    tails = res["off_step_tails"]
    assert 0.259 < tails[0] < 0.260
    assert 0.0097 < tails[1] < 0.0098
    assert 0.0050 < tails[2] < 0.0051
    assert 0.00118 < tails[3] < 0.00119


def test_weighted_bergman_symbolic_identities_and_hyperbolic_trace():
    sym = weighted_bergman_symbolic()
    assert sym["kernel_den_diff"] == 0
    assert all(x == 0 for x in sym["rad_checks"])
    assert all(x == 0 for x in sym["dip_checks"])
    assert all(x == 0 for x in sym["aniso_diag_checks"])
    assert all(x == 0 for x in sym["aniso_off1_checks"])
    assert all(x == 0 for x in sym["aniso_off2_checks"])
    assert sym["hyp_vol_diff"] == 0
    assert sym["polydisk_ground_exact"] == sp.Rational(61, 240)
    assert sym["polydisk_sup_exact"] == sp.Rational(19, 60)


def test_bergman_boundary_dichotomy_certified_polydisk_and_ageev_p16():
    # Outward-rounding & input-type checks on interval helpers (including low-precision 1/5 containment)
    old_iv_dps = mp.iv.dps
    try:
        with mp.workdps(15):
            mp.iv.dps = 15
            x_fifth = _to_exact_iv(Fraction(1, 5))
            lo_f = _iv_lo(x_fifth)
            hi_f = _iv_hi(x_fifth)
            with mp.workdps(60):
                exact_fifth = mp.mpf(1) / mp.mpf(5)
                assert lo_f <= exact_fifth <= hi_f
                assert hi_f - lo_f < mp.mpf("1e-13")
        with mp.workdps(40):
            mp.iv.dps = 40
            assert _iv_lo(_to_exact_iv(np.int64(7))) == mp.mpf(7)
            assert _iv_hi(_to_exact_iv(0.25)) == mp.mpf("0.25")
            assert _iv_lo(_to_exact_iv(mp.mpf("1.5"))) == mp.mpf("1.5")
        with pytest.raises(TypeError):
            _to_exact_iv(True)
        with pytest.raises(TypeError):
            _to_exact_iv("bad")  # type: ignore[arg-type]
    finally:
        mp.iv.dps = old_iv_dps

    cert = bergman_boundary_dichotomy_certified(dps=60)

    # 1. Outward-rounded 60-dps Weyl-sequence & Rayleigh-Ritz infinite-rank certificate (ker T = {0})
    assert 0.07905 < cert["weyl_gram_dev_ub"] < 0.07906
    res_list = [r["res_ub"] for r in cert["weyl_res_records"]]
    assert len(res_list) == 10
    assert cert["weyl_res_records"][0]["n"] == 4
    assert cert["weyl_res_records"][-1]["n"] == 13
    assert 0.999959 < cert["weyl_res_records"][0]["rho_lo"] < 0.999960
    assert 0.00681 < res_list[0] < 0.00682
    assert 6.05e-10 < res_list[-1] < 6.06e-10
    assert all(res_list[i + 1] < res_list[i] for i in range(len(res_list) - 1))
    assert 0.5224 < cert["weyl_rayleigh_ritz_ub"] < 0.5225

    # 2. Exact radial coercive finite ranks & hyperbolic trace ceiling + direct series check
    assert cert["rank_A_exact"] == cert["rank_A_formula"] == 6
    assert cert["rank_B_exact"] == cert["rank_B_formula"] == 12
    assert cert["rank_B_exact"] <= cert["trace_B_ceiling"]
    assert abs(cert["trace_B_ceiling"] - 196.0) < 1e-12
    assert cert["subdisk_trace_err"] < 1e-12

    # 3. Critical boundary-touching trichotomy min_{partial D_2} f = ell = 5
    assert cert["all_strictly_below"] is True
    assert cert["all_strictly_above"] is True
    assert cert["dip_count_le_5"] == 5
    assert abs(cert["dip_m3_hi"] - 43.0 / 9.0) < 1e-12
    assert cert["dip_m4_lo"] <= 5.0 <= cert["dip_m4_hi"]
    assert cert["dip_m4_hi"] - cert["dip_m4_lo"] < 1e-14
    assert abs(cert["dip_m5_lo"] - 283.0 / 55.0) < 1e-12

    # 4. Anisotropic ker T = {0} (lam_min > 0.5) yet rank <= 1.0 grows unboundedly
    assert 0.576 < cert["aniso_lam_min"][20] < 0.578
    assert 0.513 < cert["aniso_lam_min"][60] < 0.514
    assert 0.502 < cert["aniso_lam_min"][150] < 0.503
    assert cert["aniso_counts"][20] == 6
    assert cert["aniso_counts"][60] == 16
    assert cert["aniso_counts"][150] == 36

    # 5. Compact polydisk with strictly positive spring constants c_j = 1 > 0 admits infinite rank < 0.5
    expected_m49 = 61.0 / 240.0 + (1.0 / 16.0) * (50.0 / 54.0)
    assert abs(cert["polydisk_mode2_max_hi"] - expected_m49) < 1e-12
    assert cert["polydisk_mode2_max_hi"] < 19.0 / 60.0 < 0.5

    # 6. Ageev P16 (arXiv:2612.37643v1) Sec. 3.1 & Sec. 4.3 comparators
    rats = cert["ageev_ratios"]
    assert all(rats[i] < rats[i + 1] < cert["b_ageev"] for i in range(len(rats) - 1))
    assert 0.1425 < rats[0] < 0.1426
    assert 0.2215 < rats[1] < 0.2216
    assert 0.2557 < rats[2] < 0.2558
    assert 0.2744 < rats[3] < 0.2745
    assert 0.2861 < rats[4] < 0.2862
    assert cert["ageev_var_step_max_err"] < 1e-14
    poly_exp = cert["ageev_poly_exp"]
    assert all(poly_exp[i + 1] < poly_exp[i] for i in range(len(poly_exp) - 1))
    assert 0.0761 < poly_exp[0] < 0.0762
    assert 0.0539 < poly_exp[1] < 0.0540
    assert 0.0319 < poly_exp[2] < 0.0320
    assert 0.0173 < poly_exp[3] < 0.0174
