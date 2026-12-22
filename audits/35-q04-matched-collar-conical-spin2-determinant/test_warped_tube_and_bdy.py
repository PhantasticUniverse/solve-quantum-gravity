"""Pytest Layer 1 witnesses for Vassilevich excised-tube BCs, Robin counterexample, and warped checks."""

from __future__ import annotations

import mpmath as mp
import sympy as sp

from warped_tube_and_bdy import (
    corrected_warped_schwarzschild_near_horizon,
    excised_tube_theorem_and_robin_counterexample,
    projected_chc_stretched_grid_numerics,
    s2_tracefree_rough_laplacian_symbolic,
    sign_lock_vassilevich_eq533,
    vassilevich_a4_bdy_density,
)


def test_vassilevich_eq533_sign_locks_and_maxwell_duality():
    """Lock Vassilevich Eq. (5.33) signs on B^4, conformal S^4 cap, and Maxwell E-M duality."""
    res = sign_lock_vassilevich_eq533()
    assert res["sc_b4_D"] == sp.Rational(-1, 180)
    assert res["sc_b4_N"] == sp.Rational(29, 180)
    assert res["sc_b4_confR"] == sp.Rational(-1, 180)

    # Conformal scalar on geodesic cap B_{th0} subset S^4 uniquely locks s_R = +1
    assert res["s4_cap_D_sR_plus1"] == sp.Rational(-1, 180)
    assert res["s4_cap_confR_sR_plus1"] == sp.Rational(-1, 180)
    assert res["th0"] in res["s4_cap_D_sR_minus1"].free_symbols

    # Maxwell electric-magnetic duality on B^4
    assert res["max_abs_b4"] == sp.Rational(-31, 90)
    assert res["max_rel_b4"] == sp.Rational(-31, 90)

    # First-principles lock of normal-derivative terms (240*Pi_p - 120*Pi_m)*E_n and (42*Pi_p - 18*Pi_m)*R_n:
    # (1) 4D Weyl invariance of conformal scalar (E = -R/6) on g = exp(2*d*(r-1)^3/6)*g_{B^4}
    #     where R_n = 6*d, E_n = -d, and all lower derivatives vanish at r = 1.
    Z1, I1, Z3 = sp.zeros(1, 1), sp.eye(1), sp.zeros(3, 3)
    d_sym = sp.Symbol("d_sym", real=True)
    for Pp, Pm, S in ((Z1, I1, Z1), (I1, Z1, -I1)):
        dens = vassilevich_a4_bdy_density(
            1, Z1, sp.Matrix([[-d_sym]]), sp.Integer(0), 6 * d_sym, sp.Integer(0), Z3, Z3, sp.eye(3), Pp, Pm, S
        )
        assert sp.simplify(dens - (12 * 6 * d_sym + 60 * (-d_sym)) - (-16)) == 0

    # (2) 1D Airy heat-trace difference for D = -d_x^2 + x on [0, inf) (E_n = -1):
    #     Tr_N - Tr_D = 1/2 + (c_N - c_D)*(-1)*t^(3/2)/(360*sqrt(4*pi)) + O(t^3) => c_N - c_D = 360,
    #     and parity after removing bulk 60*E_{;mm} -> -60*E_n gives c_N - 60 = -(c_D - 60) = 180.
    c_N = vassilevich_a4_bdy_density(1, Z1, I1, 0, 0, 0, Z3, Z3, Z3, I1, Z1, Z1)
    c_D = vassilevich_a4_bdy_density(1, Z1, I1, 0, 0, 0, Z3, Z3, Z3, Z1, I1, Z1)
    assert c_N - 60 == -(c_D - 60)
    prev_dps = mp.mp.dps
    mp.mp.dps = 18
    try:
        t_ai = mp.mpf("0.20")
        tr_D = mp.fsum(mp.exp(-t_ai * (-mp.airyaizero(k))) for k in range(1, 160))
        tr_N = mp.fsum(mp.exp(-t_ai * (-mp.airyaizero(k, derivative=1))) for k in range(1, 160))
        airy_coeff = float((tr_N - tr_D - mp.mpf("0.5")) / (t_ai ** mp.mpf("1.5")) * (360 * mp.sqrt(4 * mp.pi)))
        assert abs(airy_coeff - float(-(c_N - c_D))) < 12.0
    finally:
        mp.mp.dps = prev_dps
    assert c_N == 240
    assert c_D == -120


def test_excised_tube_theorem_and_explicit_alpha_robin_counterexample():
    """Verify replica-independent excised-tube theorem AND explicit alpha-dependent Robin counterexample."""
    res = excised_tube_theorem_and_robin_counterexample()
    eps, alpha, lam_real = res["eps"], res["alpha"], res["lam_real"]

    # Near-horizon Schwarzschild Ricci-flatness through O(r^2)
    assert res["ric_rr"] == 0
    assert res["ric_tt"] == 0
    assert res["ric_22"] == 0

    # Exact excised-tube boundary coefficients
    assert sp.simplify(res["sc_D"] - (-2 * alpha / (315 * eps**2) - 8 * alpha / 945)) == 0
    assert sp.simplify(res["sc_N"] - (-2 * alpha / (45 * eps**2) - 8 * alpha / 135)) == 0
    assert sp.simplify(res["vec_abs"] - (-44 * alpha / (315 * eps**2) + 53 * alpha / 189)) == 0
    assert sp.simplify(res["vec_rel"] - (-4 * alpha / (63 * eps**2) + 361 * alpha / 945)) == 0
    assert sp.simplify(res["max_abs"] - (-16 * alpha / (315 * eps**2) + 377 * alpha / 945)) == 0
    assert sp.simplify(res["max_rel"] - res["max_abs"]) == 0
    assert sp.simplify(res["net_D"] - (-4 * alpha / (315 * eps**2) - 16 * alpha / 945)) == 0
    assert sp.simplify(res["net_N"] - (-4 * alpha / (45 * eps**2) - 16 * alpha / 135)) == 0

    # Exact theorem: (1 - alpha d_alpha) a_4^{bdy}|_{alpha=1} == 0 for ALL replica-independent local BCs
    assert set(res["replica_responses_independent"].keys()) == {
        "sc_D", "sc_N", "vec_abs", "vec_rel", "net_D", "net_N", "grav_robin_indep"
    }
    for label, val in res["replica_responses_independent"].items():
        assert val == 0, f"Expected zero replica response for {label}, got {val}"

    # Explicit alpha-dependent Robin counterexamples:
    # (a) UV-finite scalar Robin S_alpha = lam * (alpha^2 - 1) * eps => -8*lam/15
    expected_sc_counter = (
        4 * alpha**3 * lam_real / 15 - 4 * alpha * lam_real / 15 - 8 * alpha / 135 - 2 * alpha / (45 * eps**2)
    )
    assert sp.simplify(res["sc_robin_counter"] - expected_sc_counter) == 0
    assert sp.simplify(res["counter_replica_response"] - (-sp.Rational(8, 15) * lam_real)) == 0
    assert res["counter_at_minus15_over_2"] == sp.Integer(4)

    # (b) Krein-like Robin S(alpha) = sigma(alpha) / eps via Vassilevich 720 * S * E term:
    #     yields finite alpha * sigma(alpha) * tr(E_bg) and (1 - alpha d_alpha)|_1 = -sigma'(1) * tr(E_bg) != 0
    sigma_fn, E0_sym = res["sigma_fn"], res["E0_sym"]
    assert sp.simplify(res["krein_720SE_a4"] - alpha * sigma_fn * E0_sym) == 0
    expected_krein_rep = -sp.diff(sigma_fn, alpha).subs(alpha, 1) * E0_sym
    assert sp.simplify(res["krein_720SE_replica"] - expected_krein_rep) == 0
    # Concrete Ch.A Krein slope (s = 2, sigma(alpha) = -2*(1/alpha - 1) => sigma'(1) = +2, tr(E_bg) = -4 => +8)
    assert res["krein_720SE_chA_replica"] == sp.Integer(8)


def test_corrected_warped_schwarzschild_expansion_and_k4_invariance():
    """Verify corrected -f''/f = K_exc + 1 + (2/3)eta, V_C^{EH} = 2K_exc + 2 + (1/3)eta, and Ch.D."""
    res = corrected_warped_schwarzschild_near_horizon()
    K_exc, eta, w_ratio = res["K_exc"], res["eta"], res["w_ratio"]

    assert sp.simplify(res["k01_corrected"] - (K_exc + 1 + sp.Rational(2, 3) * eta)) == 0
    assert res["V_warp_ratio_ok"] is True
    assert sp.simplify(res["V_warp_chC_diag"] - 2 * w_ratio**2) == 0
    assert res["V_warp_chC_offblock"] == []

    # Corrected Ch.C potentials
    assert res["V_chC_eh"] == (2 * K_exc + 2 + sp.Rational(1, 3) * eta) * sp.eye(2)
    assert res["V_chC_brane"] == (2 + sp.Rational(1, 3) * eta) * sp.eye(2)

    # Ch.D block has exact corrected form and zero K_exc entry
    assert res["V_chD_eh"] == sp.Matrix([[-eta - 2, eta + 2], [eta + 2, -eta - 2]])
    assert res["chD_has_K_exc"] is False

    # Exact corrected warped 360*b_4 polynomials (including +(2/3)*eta in k_{01})
    expected_eh = (
        528 * K_exc**2
        + 152 * K_exc * eta
        + 3392 * K_exc
        + sp.Rational(806, 3) * eta**2
        + sp.Rational(11872, 3) * eta
        + 5088
    )
    expected_br = (
        -432 * K_exc**2
        - 488 * K_exc * eta
        + 512 * K_exc
        + sp.Rational(806, 3) * eta**2
        + sp.Rational(11872, 3) * eta
        + 5088
    )
    assert sp.expand(res["b4_360_eh"] - expected_eh) == 0
    assert sp.expand(res["b4_360_br"] - expected_br) == 0

    # K_4 at linear order in (1 - alpha) (where eta = O(1-alpha) => eta*K_exc = O((1-alpha)^2))
    assert res["K4_eh_eta0"] == sp.Rational(212, 45)
    assert res["K4_br_eta0"] == sp.Rational(32, 45)


def test_s2_l2_rough_laplacian_and_corrected_projected_chc_numerics():
    """Verify -nabla^2 T = 2 T on unit S^2 and run corrected projected Ch.C stretched-grid checks."""
    sym = s2_tracefree_rough_laplacian_symbolic()
    assert sym["trace_T"] == 0
    assert sym["eigen_residual"] == sp.zeros(2, 2)

    num = projected_chc_stretched_grid_numerics(n_cells=1200)
    def_rows = num["deficit_0p75"]
    exc_rows = num["excess_1p25"]

    # Cross-check corrected lowest eigenvalues, heat traces, and log-scaled differences (alpha=0.75)
    expected_def = [
        (1e-1, 4.657769, 5.009158, 0.527324, 0.466326, -0.060997, -0.140452),
        (1e-2, 4.686039, 4.899794, 0.521337, 0.483682, -0.037655, -0.173406),
        (1e-3, 4.689213, 4.840609, 0.520545, 0.493873, -0.026672, -0.184244),
        (1e-4, 4.689544, 4.806558, 0.520467, 0.499841, -0.020626, -0.189972),
        (1e-5, 4.689590, 4.784922, 0.520464, 0.503655, -0.016808, -0.193514),
    ]
    assert len(def_rows) == len(expected_def)
    for row, (d_exp, lb, lo, tb, to, dt, dtl) in zip(def_rows, expected_def):
        assert row["delta"] == d_exp
        assert abs(row["lam0_brane"] - lb) < 1e-4
        assert abs(row["lam0_off"] - lo) < 1e-4
        assert abs(row["tr_brane"] - tb) < 1e-4
        assert abs(row["tr_off"] - to) < 1e-4
        assert abs(row["diff_tr"] - dt) < 1e-4
        assert abs(row["diff_times_log"] - dtl) < 1e-4

    # Logarithmic collapse trend on alpha = 0.75 across 4 decades of delta (1e-1 -> 1e-5)
    diffs = [abs(r["diff_tr"]) for r in def_rows]
    assert all(diffs[i + 1] < diffs[i] for i in range(len(diffs) - 1))
    assert diffs[-1] < 0.02
    assert all(r["diff_tr"] < 0.0 for r in def_rows)

    # Replica cover alpha = 1.25: brane operator stays strictly positive (> 4.6) at all delta,
    # while bare operator dives below zero for delta <= 0.05 and scales as -mu_0 / delta^2
    expected_exc = [
        (1e-1, 4.709778, 2.446008, 0.024460),
        (5e-2, 4.699973, -2.347447, -0.005869),
        (2.5e-2, 4.694841, -22.661853, -0.014164),
        (1.25e-2, 4.692220, -104.524338, -0.016332),
    ]
    assert len(exc_rows) == len(expected_exc)
    for row, (d_exp, lb, lo, d2l) in zip(exc_rows, expected_exc):
        assert row["delta"] == d_exp
        assert abs(row["lam0_brane"] - lb) < 1e-4
        assert abs(row["lam0_off"] - lo) < 1e-3
        assert abs(row["delta2_lam0_off"] - d2l) < 1e-4
        assert row["lam0_brane"] > 4.6
    assert exc_rows[0]["lam0_off"] < exc_rows[0]["lam0_brane"]
    for row in exc_rows[1:]:
        assert row["lam0_off"] < 0.0
    assert exc_rows[-1]["lam0_off"] < -90.0
    assert -0.025 < exc_rows[-1]["delta2_lam0_off"] < -0.012
