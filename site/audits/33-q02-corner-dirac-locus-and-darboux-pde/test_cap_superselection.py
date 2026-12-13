"""Layer 1 witnesses for Part III: General-D finite-cap admissibility (Ageev) & two-corner superselection (2612.10036v1)."""

from __future__ import annotations

import sympy as sp

from cap_superselection import (
    aS_sym,
    ageev_b2_b3_identity,
    c1_sym,
    c2_sym,
    flux_algebra_and_coadjoint_checks,
    general_d_a18_rim_two_form,
    general_d_polynomial_closure_defect,
    two_corner_damour_and_raychaudhuri_checks,
)


def test_ageev_general_d_b2_b3_identity_and_fixed_area_rim_annihilation():
    """Verify Ageev arXiv:2612.15375v1 Eqs. (B.1)-(B.4) in D = 4, 5, 6 on curved H^2 target."""
    c_cap = sp.Symbol("C_cap", positive=True)
    eps_s = sp.Symbol("eps", positive=True)

    for n in (2, 3, 4):
        # Fixed physical cap area a_S b_-^n = C_cap => delta b_- = -(b_-/n) delta log a_S
        b_fixed_area = (c_cap / aS_sym) ** sp.Rational(1, n)
        res_fa = ageev_b2_b3_identity(n, b_fixed_area)
        assert res_fa["D"] == n + 2
        assert all(v == 0 for v in res_fa["bulk_ibp_defects"].values())
        assert all(v == 0 for v in res_fa["endpoint_defects"].values())
        # Fixed physical cap area annihilates the lower-cap rim bracket identically!
        assert all(v == 0 for v in res_fa["lower_cap_bracket"].values())

        # Free fractional-radius cap b_- = eps (delta b_- = 0) leaves a nonzero rim bracket!
        res_ff = ageev_b2_b3_identity(n, eps_s)
        assert all(v == 0 for v in res_ff["bulk_ibp_defects"].values())
        assert all(v == 0 for v in res_ff["endpoint_defects"].values())
        assert any(v != 0 for v in res_ff["lower_cap_bracket"].values())

    # Shear-dependent moving rim b_- = 1/2 + c1/10 exercises the -2 v^n mu db ^ da_S term of Eq. (B.3)
    # directly (where mu = (n-1)/v + kappa; pin at c1 = 0, c2 = 0 where kappa = 0 and mu = (n-1)/v):
    res_moving = ageev_b2_b3_identity(3, sp.Rational(1, 2) + c1_sym / 10)
    assert all(v == 0 for v in res_moving["endpoint_defects"].values())
    # At c1 = 0, c2 = 0, z_v = 0 so the shear term vanishes, leaving ONLY -2 * (1/2)^3 * ((3-1)/(1/2)) * (-1/10) = +1/10!
    at_zero_shear = sp.simplify(res_moving["lower_cap_bracket"][(aS_sym, c1_sym)].subs({c1_sym: 0, c2_sym: 0}))
    assert at_zero_shear == sp.Rational(1, 10)


def test_general_d_closure_defect_and_audit05_1_over_256_specialization():
    """Verify d(Omega_literal) = -d(R_frac) = eps^{n+1}(eps-1)^4/n for D=4,5,6 and closure at fixed area."""
    c_cap = sp.Symbol("C_cap", positive=True)
    eps_s = sp.Symbol("eps", positive=True)

    expected_at_half = {
        2: sp.Rational(1, 256),   # Exact Audit 05 / S06 D=4 benchmark
        3: sp.Rational(1, 768),   # D=5 generalization
        4: sp.Rational(1, 2048),  # D=6 generalization
    }
    for n, exp_half in expected_at_half.items():
        res_ff = general_d_polynomial_closure_defect(n, eps_s)
        expected_expr = (eps_s ** (n + 1)) * ((eps_s - 1) ** 4) / n
        assert sp.simplify(res_ff["d_omega_literal"] - expected_expr) == 0
        assert sp.simplify(res_ff["d_rim"] + expected_expr) == 0
        assert res_ff["d_corrected"] == 0
        assert res_ff["d_omega_literal"].subs(eps_s, sp.Rational(1, 2)) == exp_half

        # Fixed physical cap area restores exact closure d(Omega_literal) == 0 with zero rim defect
        b_fixed_area = (c_cap / aS_sym) ** sp.Rational(1, n)
        res_fa = general_d_polynomial_closure_defect(n, b_fixed_area)
        assert res_fa["d_omega_literal"] == 0


def test_general_d_a18_rim_two_form_admissibility_and_cutoff_scaling():
    """Verify Eq. (A.18) rim two-form -2 d log(-n.l) ^ d mu_C scales as Theta(b^n |log b|) in D = n + 2."""
    c_cap = sp.Symbol("C_cap", positive=True)
    b_s = sp.Symbol("b", positive=True)

    for n in (2, 3, 4):
        # 1. Fixed fractional radius b with free cap tilt tau:
        res_ff = general_d_a18_rim_two_form(n, b_s)
        a_p, alpha_p, tau_p = res_ff["params"]
        comp_a_alpha = res_ff["rim_2form"][(a_p, alpha_p)]
        comp_a_tau = res_ff["rim_2form"][(a_p, tau_p)]
        assert sp.simplify(comp_a_alpha + alpha_p * (b_s**n) * sp.log(b_s) / n) == 0
        assert sp.simplify(comp_a_tau - (b_s**n) / tau_p) == 0
        # Exact Theta(b^n |log b|) rate as b -> 0^+ (not O(b^n)):
        assert sp.limit(comp_a_alpha / (b_s**n * sp.log(b_s)), b_s, 0, "+") == -alpha_p / n
        assert sp.limit(comp_a_alpha / (b_s**n), b_s, 0, "+") == sp.oo

        # 2. Fixed physical cap area A b^n = C_cap => d mu_C = 0 => rim two-form vanishes identically
        res_fa = general_d_a18_rim_two_form(n, (c_cap / a_p) ** sp.Rational(1, n))
        assert all(v == 0 for v in res_fa["rim_2form"].values())

        # 3. Fixed boost tilt tau = 2 exp(L(b)) (with varying mu_C = A b^n) => d log(-n.l) = 0 => vanishes identically
        fixed_boost_tilt = 2 * sp.exp((alpha_p**2 / (2 * n)) * sp.log(b_s))
        res_fb = general_d_a18_rim_two_form(n, b_s, tilt_expr=fixed_boost_tilt)
        assert sp.diff(res_fb["mu_C"], a_p) == b_s**n
        assert all(v == 0 for v in res_fb["rim_2form"].values())


def test_hrytseniak_flux_algebra_coadjoint_action_vorticity_and_kks_form():
    """Verify 2612.10036v1 Sec. 6.1-6.4: Diff(S^2) x| C^inf(S^2) Jacobi, Eq. (73), vorticity, and KKS (82)."""
    res = flux_algebra_and_coadjoint_checks()
    assert res["jacobi_vec"] == (0, 0)
    assert res["jacobi_scalar"] == 0
    assert res["coadjoint_rep_defect"] == (0, 0, 0)
    assert res["vorticity_boost_defect"] == 0
    assert res["kks_div_identity"] == 0
    assert res["total_vorticity_S2"] == 0
    assert res["div_x_psi"] == 0 and res["div_x_chi"] == 0
    # Arnold-Khesin SDiff restriction: int P([X_psi, X_chi]) == -int F_pi {psi, chi}_{E_0} E_0 = -pi^2 / 2
    assert res["kks_sdiff_val"] == -(sp.pi**2) / 2
    assert res["arnold_vort_val"] == (sp.pi**2) / 2
    assert sp.simplify(res["kks_sdiff_val"] + res["arnold_vort_val"]) == 0


def test_hrytseniak_damour_two_corner_orbit_decoupling_and_raychaudhuri_bvp():
    """Verify 2612.10036v1 Sec. 6.3 Damour two-corner orbit decoupling and Raychaudhuri BVP Eqs. (74)-(77)."""
    th, ph = sp.symbols("theta phi", real=True)
    omega = sp.Symbol("omega", positive=True)
    res = two_corner_damour_and_raychaudhuri_checks()

    # Zero-shear Damour orbit decoupling: same O_+ (vorticity 0) maps to distinct O_- (nonzero vorticity sin(th) sin(ph))
    assert res["vort_plus_b"] == 0
    assert sp.simplify(res["vort_minus_b"] - sp.sin(th) * sp.sin(ph)) == 0
    assert sp.simplify(res["vort_minus_b"] - res["expected_vort_minus_b"]) == 0

    # Positive-shear Raychaudhuri two-point BVP Eqs. (74)-(77)
    assert res["ode_residual"] == 0
    assert res["bc_0"] == 0 and res["bc_1"] == 0
    assert res["wronskian_diff"] == 0
    assert res["eq74_defect"] == 0
    assert res["eq75a_defect"] == 0
    assert res["eq75b_defect"] == 0
    assert sp.simplify(res["eq77_ratio"] - 1 / sp.cos(omega)) == 0
    assert res["eq77_area_gain"] == 0
    # Simultaneous stationarity theta|_{C^-} = theta|_{C^+} = 0 has determinant omega^2 != 0 -> forces m = 0!
    assert sp.simplify(res["both_stationary_det"] - omega**2) == 0


def test_adm_compatible_corner_form_reconciles_a18_and_superselection_leaves():
    """Verify 2612.10036v1 Prop. 7.3 / Prop. 7.8 / Remark 7.9 ADM-compatible corner form matches Eq. (A.18)."""
    res = two_corner_damour_and_raychaudhuri_checks()
    # Prop. 7.8 boost-shift gauge invariance of Omega_ADM = pr1* Omega - oint delta eps_C ^ delta lambda
    assert res["prop78_invariance_defect"] == 0
    # Admissibility criterion d lambda ^ d eps_C = 0 kills the cap-rim corner two-form under either
    # fixed physical cap area (pinning the C^- coadjoint-orbit area label) or frozen cap normal (Remark 7.9)
    assert res["fixed_area_corner"] == 0
    assert res["frozen_normal_corner"] == 0
