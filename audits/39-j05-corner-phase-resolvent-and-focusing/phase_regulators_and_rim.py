"""Audit 39 Module 2: Fixed-area rim defect & sister mode xi_k, exact replica compression
& v5 Appendix D.2 Eqs. (D.24)-(D.25) / Candler (S17) quarter-gap cycle variance bound,
resolvent-tail regulator rank-growth theorem (v5 Eq. C.14), uniform-in-k Gaussian probe
lattice, non-fibrewise self-adjoint extension counterexample, and continuous CDF plateau /
negative controls.

Clean-room symbolic (SymPy) and numerical (NumPy) verification using only pinned
repository dependencies (stdlib, sympy, numpy). Zero scipy.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import sympy as sp


# ---------------------------------------------------------------------------
# 1. Fixed-area rim defect, corner momentum shift, Moyal closure & sister mode xi_k
# ---------------------------------------------------------------------------

def moyal_star_product(
    f_expr: sp.Expr,
    g_expr: sp.Expr,
    x_s: sp.Symbol,
    px_s: sp.Symbol,
    Q_s: sp.Symbol,
    P_s: sp.Symbol,
    hbar: sp.Symbol,
    max_order: int = 4,
) -> tuple[sp.Expr, sp.Expr, dict[int, sp.Expr], dict[int, sp.Expr]]:
    """Compute the canonical Moyal (C.10) star product through O(hbar^max_order) on the
    canonical pairs (x, p_x) and (Q, P), returning:
      - full_sum: full star product through order hbar^max_order,
      - x_sector_diff: difference between full star product and (Q, P)-only star product
        (isolating every contraction involving the (x, p_x) pair),
      - full_orders: dict mapping j = 0..max_order to the exact hbar^j coefficient of full_sum,
      - x_orders: dict mapping j = 0..max_order to the exact hbar^j coefficient of x_sector_diff.
    """
    def _apply_bidiff(
        terms: list[tuple[sp.Expr, sp.Expr]], include_x: bool
    ) -> list[tuple[sp.Expr, sp.Expr]]:
        out: list[tuple[sp.Expr, sp.Expr]] = []
        for lhs, rhs in terms:
            # (Q, P) Poisson contraction: d_Q u d_P w - d_P u d_Q w
            dQ_l, dP_r = sp.diff(lhs, Q_s), sp.diff(rhs, P_s)
            if dQ_l != 0 and dP_r != 0:
                out.append((dQ_l, dP_r))
            dP_l, dQ_r = sp.diff(lhs, P_s), sp.diff(rhs, Q_s)
            if dP_l != 0 and dQ_r != 0:
                out.append((-dP_l, dQ_r))
            if include_x:
                # (x, p_x) Poisson contraction: d_x u d_{px} w - d_{px} u d_x w
                dx_l, dpx_r = sp.diff(lhs, x_s), sp.diff(rhs, px_s)
                if dx_l != 0 and dpx_r != 0:
                    out.append((dx_l, dpx_r))
                dpx_l, dx_r = sp.diff(lhs, px_s), sp.diff(rhs, x_s)
                if dpx_l != 0 and dx_r != 0:
                    out.append((-dpx_l, dx_r))
        return out

    terms_full = [(f_expr, g_expr)]
    terms_Q_only = [(f_expr, g_expr)]
    full_sum = sp.Integer(0)
    x_sector_diff = sp.Integer(0)
    full_orders: dict[int, sp.Expr] = {}
    x_orders: dict[int, sp.Expr] = {}

    for j in range(max_order + 1):
        coeff = (sp.I / 2) ** j / sp.factorial(j)
        val_full = sp.expand(sum((lhs * rhs for lhs, rhs in terms_full), sp.Integer(0)))
        val_Q = sp.expand(sum((lhs * rhs for lhs, rhs in terms_Q_only), sp.Integer(0)))
        ord_full = sp.expand(coeff * val_full)
        ord_x = sp.expand(coeff * sp.expand(val_full - val_Q))
        full_orders[j] = ord_full
        x_orders[j] = ord_x
        full_sum += ord_full * (hbar**j)
        x_sector_diff += ord_x * (hbar**j)
        if j < max_order:
            terms_full = _apply_bidiff(terms_full, include_x=True)
            terms_Q_only = _apply_bidiff(terms_Q_only, include_x=False)

    return sp.expand(full_sum), sp.expand(x_sector_diff), full_orders, x_orders


def fixed_area_rim_defect_and_moyal_symbolic() -> dict[str, Any]:
    """Symbolically certify:
      (a) Reverification (building on SQG Audit 20 and S05 F15) of the exact exterior
          derivative of the literal fixed-v radiative 2-form in v5 Eq. (A.14):
              d Omega_literal = (eps^3 / 2) (1 - eps)^2 d rho ^ da ^ db  (= 1/64 at eps = 1/2).
      (b) Distinct Audit 39 fixed-area refinement: an explicit angularly compensated
          fixed-total-area variation (h = x g with int g = 0, modulated by the C^1 bump
          chi(u) = u^2 (1 - u)^2 1_{[0,1]}(u) whose support [0, 1] meets the equator u = 0;
          smooth compactly supported approximations on (0, 1) preserving rho > 0 give a
          strictly positive nearby integral) proves fixing total area A does NOT cancel
          d Omega_literal at x = 0 (exact coeff A eps^3 (1 - eps)^2 / 5040 > 0 at x = 0).
      (c) Reverification (Audit 20) of the rim correction R = (eps^3 / 2) d rho ^ (z'(eps) dz(eps)):
          d R = -d Omega_literal != 0, so R alone is not closed, while the corrected closed
          two-form Omega_literal + R satisfies d(Omega_literal + R) = 0 AND
              Omega_literal + R - d(theta_rad) = d J_+ ^ d rho,
          so the discrepancy of the corrected closed form is absorbed purely into the corner
          momentum shift without introducing p_h into z^alpha(v, y).
      (d) Non-vacuous fourth-order Moyal (C.10) star-product closure:
          - For p_x-independent f = exp(x) Q^4, g = x^2 P^4 (and the reversed pair g * f),
            ALL FIVE orders j = 0, 1, 2, 3, 4 are explicitly nonzero in the (Q, P) sector
            and identically free of (x, p_x) contractions.
          - For the p_x-dependent negative control f_dep = exp(x) Q^4 + alpha p_x^4 Q^4,
            g_dep = x^4 P^4 (and reversed g_dep * f_dep), the (x, p_x) sector contributes
            explicitly at order j = 1 and genuine mixed (x, p_x)-(Q, P) contractions appear
            at EVERY order j = 2, 3, 4.
    """
    v, eps, rho, a, b = sp.symbols("v eps rho a b", positive=True)
    coords = (rho, a, b)

    def _grad(expr: sp.Expr) -> list[sp.Expr]:
        return [sp.diff(expr, c) for c in coords]

    def _wedge2(u_vec: list[sp.Expr], w_vec: list[sp.Expr]) -> list[sp.Expr]:
        # Returns components (omega_{rho,a}, omega_{rho,b}, omega_{a,b})
        return [
            sp.simplify(u_vec[0] * w_vec[1] - u_vec[1] * w_vec[0]),
            sp.simplify(u_vec[0] * w_vec[2] - u_vec[2] * w_vec[0]),
            sp.simplify(u_vec[1] * w_vec[2] - u_vec[2] * w_vec[1]),
        ]

    def _ext_deriv_2form(om: list[sp.Expr]) -> sp.Expr:
        # Coefficient of d rho ^ da ^ db
        return sp.simplify(sp.diff(om[2], rho) - sp.diff(om[1], a) + sp.diff(om[0], b))

    # Single geodesic polarization vanishing at corner v = 1
    z = a * (1 - v) + b * (1 - v) ** 2
    zp = sp.diff(z, v)

    dz = _grad(z)
    dzp = _grad(zp)
    drho = [sp.Integer(1), sp.Integer(0), sp.Integer(0)]

    # Fixed-physical-area variation expressed in fixed-v chart: X = dz - (v z' / (2 rho)) drho
    X = [dz[i] - (v * zp / (2 * rho)) * drho[i] for i in range(3)]
    Xp = [sp.diff(X[i], v) for i in range(3)]

    # Literal (A.14) radiative integrand omega_lit(v) = rho v^2 (X' ^ X) integrated int_1^eps dv
    om_lit_integrand = [sp.simplify(rho * v**2 * c) for c in _wedge2(Xp, X)]
    d_om_lit_integrand = sp.factor(_ext_deriv_2form(om_lit_integrand))
    d_om_lit_integrand_expected = sp.Rational(1, 2) * v**2 * (v - 1) * (5 * v - 3)

    Om_lit = [sp.simplify(sp.integrate(c, (v, 1, eps))) for c in om_lit_integrand]
    d_Om_lit = sp.factor(_ext_deriv_2form(Om_lit))
    d_Om_lit_expected = eps**3 * (1 - eps) ** 2 / 2
    d_Om_lit_at_half = sp.simplify(d_Om_lit.subs(eps, sp.Rational(1, 2)))

    # Rim correction R = (eps^3 / 2) drho ^ (z'(eps) dz(eps)) (with 16 pi G_N = 1)
    z_e = z.subs(v, eps)
    zp_e = zp.subs(v, eps)
    R_form = [sp.simplify((eps**3 / 2) * zp_e * c) for c in _wedge2(drho, _grad(z_e))]
    d_R = sp.factor(_ext_deriv_2form(R_form))
    d_Om_lit_plus_R = sp.simplify(_ext_deriv_2form([Om_lit[i] + R_form[i] for i in range(3)]))

    # Exact decomposition: Omega_literal + R = d(theta_rad) + d J_+ ^ d rho
    # where theta_rad = int_1^eps rho v^2 z' dz dv,  J_+ = (1/2) int_eps^1 v^3 (z')^2 dv
    Om_theta_rad = [
        sp.simplify(
            sp.integrate(
                v**2 * zp * _wedge2(drho, dz)[i] + rho * v**2 * _wedge2(dzp, dz)[i],
                (v, 1, eps),
            )
        )
        for i in range(3)
    ]
    J_plus = sp.simplify(sp.Rational(1, 2) * sp.integrate(v**3 * zp**2, (v, eps, 1)))
    dJ_wedge_drho = _wedge2(_grad(J_plus), drho)
    shift_decomposition_residual = [
        sp.simplify((Om_lit[i] + R_form[i] - Om_theta_rad[i]) - dJ_wedge_drho[i])
        for i in range(3)
    ]

    # (b) Angularly compensated fixed-total-area variation on S^2 (u_ang = cos(theta) in [-1, 1]):
    #     h(u_ang) = x * g(u_ang), g(u_ang) = u_ang (exact zero mean on S^2),
    #     chi(u_ang) = u_ang^2 (1 - u_ang)^2 on [0, 1] and 0 on [-1, 0]
    #     (C^1 bump supported on [0, 1], meeting the equator u_ang = 0 with chi(0) = chi'(0) = 0).
    u_ang = sp.Symbol("u_ang", real=True)
    x_mode = sp.Symbol("x_mode", real=True)
    A_tot = sp.Symbol("A_tot", positive=True)
    g_ang = u_ang
    chi_ang = u_ang**2 * (1 - u_ang) ** 2

    mean_g = sp.integrate(g_ang, (u_ang, -1, 1))
    chi_boundary = (
        chi_ang.subs(u_ang, 0),
        sp.diff(chi_ang, u_ang).subs(u_ang, 0),
        chi_ang.subs(u_ang, 1),
        sp.diff(chi_ang, u_ang).subs(u_ang, 1),
    )
    denom_area = 2 * sp.pi * sp.integrate(sp.exp(x_mode * g_ang), (u_ang, -1, 1))
    rho_fixed_A = A_tot * sp.exp(x_mode * g_ang) / denom_area
    total_area_preserved = sp.simplify(2 * sp.pi * sp.integrate(rho_fixed_A, (u_ang, -1, 1)))
    drho_dx_at_0 = sp.simplify(sp.limit(sp.diff(rho_fixed_A, x_mode), x_mode, 0))
    # Integrated angular weight int_{S^2} (d rho / dx)|_{x=0} chi^2 d mu_0
    # = (A / (4 pi)) * 2 pi int_0^1 u * u^4 (1 - u)^4 du = A / 2520 > 0
    ang_weight = sp.simplify(2 * sp.pi * sp.integrate(drho_dx_at_0 * chi_ang**2, (u_ang, 0, 1)))
    fixed_area_rim_coeff = sp.simplify(ang_weight * d_Om_lit)
    fixed_area_rim_at_half = sp.simplify(fixed_area_rim_coeff.subs(eps, sp.Rational(1, 2)))

    # (d) Non-vacuous fourth-order Moyal (C.10) star-product closure on (x, p_x) + (Q, P)
    x_s, px_s, Q_s, P_s, hbar, alpha_ctrl = sp.symbols("x p_x Q P hbar alpha", real=True)

    f_indep = sp.exp(x_s) * Q_s**4
    g_indep = x_s**2 * P_s**4
    star_indep, x_contr_indep, star_indep_orders, x_contr_indep_orders = moyal_star_product(
        f_indep, g_indep, x_s, px_s, Q_s, P_s, hbar, max_order=4
    )
    # Reversed ordering g_indep * f_indep exercises the -d_P u d_Q w bidifferential branch through order 4
    star_indep_rev, x_contr_indep_rev, star_indep_rev_orders, x_contr_indep_rev_orders = (
        moyal_star_product(g_indep, f_indep, x_s, px_s, Q_s, P_s, hbar, max_order=4)
    )
    star_indep_dp_x = sp.diff(star_indep, px_s)

    # Higher-order p_x-dependent negative control: pure (x, p_x) contribution at order j = 1
    # and genuine mixed (x, p_x)-(Q, P) contractions at orders j = 2, 3, 4 (both directions
    # exercise -d_{px} u d_x w and +d_x u d_{px} w)
    f_dep = sp.exp(x_s) * Q_s**4 + alpha_ctrl * px_s**4 * Q_s**4
    g_dep = x_s**4 * P_s**4
    star_dep, x_contr_dep, star_dep_orders, x_contr_dep_orders = moyal_star_product(
        f_dep, g_dep, x_s, px_s, Q_s, P_s, hbar, max_order=4
    )
    star_dep_rev, x_contr_dep_rev, star_dep_rev_orders, x_contr_dep_rev_orders = (
        moyal_star_product(g_dep, f_dep, x_s, px_s, Q_s, P_s, hbar, max_order=4)
    )

    return {
        "d_om_lit_integrand": d_om_lit_integrand,
        "d_om_lit_integrand_diff": sp.simplify(d_om_lit_integrand - d_om_lit_integrand_expected),
        "d_Om_lit": d_Om_lit,
        "d_Om_lit_diff": sp.simplify(d_Om_lit - d_Om_lit_expected),
        "d_Om_lit_at_half": d_Om_lit_at_half,
        "d_R": d_R,
        "d_Om_lit_plus_R": d_Om_lit_plus_R,
        "J_plus": J_plus,
        "shift_decomposition_residual": shift_decomposition_residual,
        "mean_g": mean_g,
        "chi_boundary": chi_boundary,
        "total_area_preserved": total_area_preserved,
        "drho_dx_at_0": drho_dx_at_0,
        "ang_weight": ang_weight,
        "fixed_area_rim_coeff": fixed_area_rim_coeff,
        "fixed_area_rim_at_half": fixed_area_rim_at_half,
        "moyal_f_indep": f_indep,
        "moyal_g_indep": g_indep,
        "moyal_f_dep": f_dep,
        "moyal_g_dep": g_dep,
        "moyal_star_indep": star_indep,
        "moyal_star_indep_orders": star_indep_orders,
        "moyal_x_contr_indep": x_contr_indep,
        "moyal_x_contr_indep_orders": x_contr_indep_orders,
        "moyal_star_indep_rev": star_indep_rev,
        "moyal_star_indep_rev_orders": star_indep_rev_orders,
        "moyal_x_contr_indep_rev": x_contr_indep_rev,
        "moyal_x_contr_indep_rev_orders": x_contr_indep_rev_orders,
        "moyal_star_indep_dp_x": star_indep_dp_x,
        "moyal_star_dep": star_dep,
        "moyal_x_contr_dep": x_contr_dep,
        "moyal_x_contr_dep_orders": x_contr_dep_orders,
        "moyal_x_contr_dep_rev": x_contr_dep_rev,
        "moyal_x_contr_dep_rev_orders": x_contr_dep_rev_orders,
        "symbols": {
            "v": v,
            "eps": eps,
            "rho": rho,
            "a": a,
            "b": b,
            "A_tot": A_tot,
            "u_ang": u_ang,
            "x_s": x_s,
            "px_s": px_s,
            "Q_s": Q_s,
            "P_s": P_s,
            "hbar": hbar,
            "alpha": alpha_ctrl,
        },
    }


def sister_mode_xi_k_analysis() -> dict[str, Any]:
    """Symbolic + non-wrapping operator verification of the qualified sister-mode xi_k analysis:
      - Compactified diffeomorphism parameter (A.50b):
            eta_k(xi_k) = xi_k / sqrt(1 + (xi_k / b_k)^2),
            d eta_k / d xi_k = (1 + xi_k^2 / b_k^2)^{-3/2} > 0.
      - Incoming cone reconstruction (A.44)-(A.46) and incoming clock (3.26c)-(3.27), (4.18)
        (paper-reading check separated from operator illustration): solving the actual flat
        single-cone characteristic PDE (A.44) d_r d_l Z = (d_r Z + d_l Z)/w from symmetric
        Cauchy data (Q(r) = q_0 r(a - r), P(r) = p_0, corner radius rho_S) recovers
        z(v) = Z(1 - v, 0), exact focusing exponent Xi(v) = (1/4) int_eps^v vt (z'(vt))^2 dvt
        (satisfying Xi(eps) = 0 and Xi'(v) = (1/4) v (z'(v))^2 >= 0), and incoming clock
        u_{*,in} = rho_S int_eps^1 exp(Xi(v)) dv. It depends nontrivially on (q_0, p_0, rho_S)
        (all three partial derivatives strictly nonzero) while d/d(xi_k) = d/d(p_{xi_k}) = 0.
        CONDITIONAL CAVEAT: upgrading symbol independence to operator commutation with BOTH
        e^{i t xi_k} and e^{i s p_{xi_k}} requires domain factorization H = L^2(R, d xi_k) otimes H'.
      - Outgoing cone matching (A.29) and shear-free normalized (5.4) spherical clock on the
        smooth spherical polar diffeomorphism Y_eta(theta, phi) = (theta + eta sin(theta), phi)
        (|eta| < 1) with spherical area Jacobian
            J_eta(theta) = (1 + eta cos(theta)) * sin(theta + eta sin(theta)) / sin(theta) > 0:
        Y_eta preserves total integrated sphere area under change of variables while altering
        the local round area form (e.g. J_eta(pi/2) = cos(eta)). Under the weighted area-matching
        condition Y_eta^*(rho_{S,q}^2 eps_{0,q}) = rho_{S,p}^2 eps_{0,p},
            rho_{S,q}(tilde_theta) = rho_{S,p}(theta) / sqrt(J_eta(theta)),
            a_q(eta) = (1/2) int_0^pi rho_{S,q}(tilde_theta) sin(tilde_theta) d(tilde_theta)
                     = (1/2) int_0^pi rho_{S,p}(theta) sqrt(J_eta(theta)) sin(theta) d(theta),
        and the shear-free (Xi = 0) normalized (5.4) angular-averaged clock density ratio
        rho_{S,q}^2 / a_q gives
            u_{*,q}(eta) = (1 - eps) * (1/2) int_0^pi (rho_{S,q}^2 / a_q) J_eta sin(theta) d(theta)
                         = (1 - eps) * mean(rho_{S,p}^2) / a_q(eta).
        Even for uniform incoming rho_{S,p} = rho_0, the even angular average
        a_q(eta) = rho_0 (1 - eta^2/6 + O(eta^4)) is nonconstant in eta; for dipole-modulated
        rho_{S,p}(theta) = rho_0 (1 + c_1 cos theta), d/d(xi_k) u_{*,q}|_{xi_k=0} != 0 already
        at first order, while d/d(p_{xi_k}) = 0.
      - Non-wrapping finite-operator illustration on an interior xi-subspace V_int (strictly
        avoiding periodic np.roll wraparound!) with a 48-point Gauss-Legendre polar grid
        verifies [e^{i s p_xi}, T_out] V_int != 0 (matching the exact interior finite difference)
        and [e^{i t xi}, T_out] V_int = 0.
    """
    xi, p_xi, b_pos, rho_S, q0, p0, eps_s = sp.symbols(
        "xi p_xi b_pos rho_S q_0 p_0 eps_s", positive=True
    )
    r_c, l_c, v_c, vt_c = sp.symbols("r l v vt", positive=True)
    th, eta_s, c1_s, rho0 = sp.symbols("theta eta c_1 rho_0", real=True)

    # 1. (A.50b) algebraic compactification
    eta = xi / sp.sqrt(1 + (xi / b_pos) ** 2)
    d_eta_d_xi = sp.simplify(sp.diff(eta, xi))
    d_eta_expected = (1 + xi**2 / b_pos**2) ** (-sp.Rational(3, 2))
    d_eta_diff = sp.simplify(d_eta_d_xi - d_eta_expected)
    eta_limit_pos = sp.limit(eta, xi, sp.oo)
    eta_limit_neg = sp.limit(eta, xi, -sp.oo)

    # 2. Incoming (A.44)-(A.46) exact flat single-cone Cauchy reconstruction -> Xi(v) -> u_{*,in}
    a_side = 1 - eps_s
    Q_cauchy = q0 * r_c * (a_side - r_c)
    P_cauchy = p0
    # Flat symmetric (A.44)-(A.46) reconstruction: F'(r) = (eps Q'(r) + P(r)/(rho_S^2 eps) - 2 Q(r)) / 2
    Fp_r = sp.Rational(1, 2) * (
        eps_s * sp.diff(Q_cauchy, r_c) + P_cauchy / (rho_S**2 * eps_s) - 2 * Q_cauchy
    )
    F_rel = sp.integrate(Fp_r, (r_c, 0, r_c))
    F0 = -F_rel.subs(r_c, a_side)
    F_at = lambda s_arg: F0 + F_rel.subs(r_c, s_arg)
    w_tri = 1 - r_c - l_c
    Z_sol = sp.simplify((F_at(r_c) + F_at(l_c) - F0) / w_tri)

    # Verify PDE (A.44) and Cauchy boundary data recovery on w = eps (l = a - r)
    in_pde_residual = sp.simplify(
        sp.diff(Z_sol, r_c, l_c) - (sp.diff(Z_sol, r_c) + sp.diff(Z_sol, l_c)) / w_tri
    )
    in_Q_residual = sp.simplify(Z_sol.subs(l_c, a_side - r_c) - Q_cauchy)
    in_P_residual = sp.simplify(
        (rho_S**2 * eps_s**2 * (sp.diff(Z_sol, r_c) + sp.diff(Z_sol, l_c))).subs(
            l_c, a_side - r_c
        )
        - P_cauchy
    )

    # Reconstructed cone profile z(v) = Z(1 - v, 0), slope dz/dv, focusing Xi(v) per v5 (3.26c)/(4.18),
    # and (3.27) clock u_{*,in} (Xi(eps) = 0, Xi'(v) = (1/4) v (z'(v))^2 >= 0)
    z_in = sp.simplify(Z_sol.subs({r_c: 1 - v_c, l_c: 0}))
    dz_in_dv = sp.simplify(sp.diff(z_in, v_c))
    Xi_in = sp.simplify(
        sp.Rational(1, 4) * sp.integrate(vt_c * dz_in_dv.subs(v_c, vt_c) ** 2, (vt_c, eps_s, v_c))
    )
    in_Xi_at_eps_sym = sp.simplify(Xi_in.subs(v_c, eps_s))
    in_Xi_deriv_residual = sp.simplify(sp.diff(Xi_in, v_c) - sp.Rational(1, 4) * v_c * dz_in_dv**2)
    u_star_in = rho_S * sp.Integral(sp.exp(Xi_in), (v_c, eps_s, 1))
    in_d_xi = sp.diff(u_star_in, xi)
    in_d_pxi = sp.diff(u_star_in, p_xi)

    # Evaluate u_{*,in} and its partial derivatives wrt (q_0, p_0, rho_S) at concrete positive data
    # to certify non-constancy (replacing u_star_in with 0 or a constant immediately fails!)
    in_sample_pt = {q0: sp.Integer(1), p0: sp.Integer(1), rho_S: sp.Integer(1), eps_s: sp.Rational(1, 2)}
    in_Xi_at_eps = float(Xi_in.subs({v_c: sp.Rational(1, 2), **in_sample_pt}))
    in_Xi_at_1_exact = sp.simplify(Xi_in.subs({v_c: sp.Integer(1), **in_sample_pt}))
    in_Xi_at_1 = float(in_Xi_at_1_exact.evalf())
    in_u_star_val = float(u_star_in.subs(in_sample_pt).evalf())
    in_du_dq0 = float(sp.diff(u_star_in, q0).subs(in_sample_pt).evalf())
    in_du_dp0 = float(sp.diff(u_star_in, p0).subs(in_sample_pt).evalf())
    in_du_drhoS = float(sp.diff(u_star_in, rho_S).subs(in_sample_pt).evalf())

    # 3. Outgoing (A.29) + (5.4) spherical polar map (theta, phi) -> (theta + eta sin(theta), phi)
    J_eta_sym = (1 + eta_s * sp.cos(th)) * sp.sin(th + eta_s * sp.sin(th)) / sp.sin(th)
    J_eta_series = sp.simplify(sp.series(J_eta_sym, eta_s, 0, 3).removeO())
    sqrt_J_series = sp.simplify(sp.series(sp.sqrt(J_eta_sym), eta_s, 0, 3).removeO())
    sphere_area_series = sp.simplify(sp.Rational(1, 2) * sp.integrate(J_eta_series * sp.sin(th), (th, 0, sp.pi)))

    # Angular average a_q(eta) = (1/2) int_0^pi rho_{S,p}(theta) sqrt(J_eta(theta)) sin(theta) d theta
    a_q_unif_series = sp.simplify(
        sp.Rational(1, 2) * sp.integrate(rho0 * sqrt_J_series * sp.sin(th), (th, 0, sp.pi))
    )
    a_q_dip_series = sp.simplify(
        sp.Rational(1, 2)
        * sp.integrate(rho0 * (1 + c1_s * sp.cos(th)) * sqrt_J_series * sp.sin(th), (th, 0, sp.pi))
    )
    # Normalized (5.4) shear-free outgoing clock u_{*,q}(eta) = (1 - eps) * mean(rho_{S,p}^2) / a_q(eta)
    mean_rho_p2_unif = rho0**2
    mean_rho_p2_dip = sp.simplify(
        sp.Rational(1, 2) * sp.integrate((rho0 * (1 + c1_s * sp.cos(th))) ** 2 * sp.sin(th), (th, 0, sp.pi))
    )
    u_q_unif_ser = sp.series((1 - eps_s) * mean_rho_p2_unif / a_q_unif_series, eta_s, 0, 3).removeO()
    u_q_dip_ser = sp.series((1 - eps_s) * mean_rho_p2_dip / a_q_dip_series, eta_s, 0, 3).removeO()
    # Apply chain rule with eta(xi) (at xi = 0, eta = 0 and d eta / d xi = 1):
    d2_uq_unif_dxi2_at_0 = sp.simplify(sp.diff(u_q_unif_ser.subs(eta_s, eta), xi, 2).subs(xi, 0))
    d_uq_dip_dxi_at_0 = sp.simplify(sp.diff(u_q_dip_ser.subs(eta_s, eta), xi).subs(xi, 0))
    d_uq_dpxi = sp.diff(u_q_dip_ser.subs(eta_s, eta), p_xi)

    # 4. Non-wrapping finite-operator illustration on a Gauss-Legendre polar grid + interior xi-grid
    z_gl, w_gl = np.polynomial.legendre.leggauss(48)  # u = cos(theta) strictly interior to (-1, 1)
    th_gl = np.arccos(z_gl)
    sin_gl = np.sin(th_gl)
    cos_gl = z_gl

    def _eval_spherical_outgoing(eta_val: float, c1_val: float, eps_val: float = 0.5) -> tuple[float, float, float]:
        th_tilde = th_gl + eta_val * sin_gl
        J_val = (1.0 + eta_val * cos_gl) * (np.sin(th_tilde) / sin_gl)
        area_int = 0.5 * float(w_gl @ J_val)
        rho_p = 1.0 + c1_val * cos_gl
        rho_q = rho_p / np.sqrt(J_val)
        a_q = 0.5 * float(w_gl @ (rho_q * J_val))
        # Normalized (5.4) density ratio rho_{S,q}^2 / a_q integrated against d Omega_q / (4 pi)
        u_q = (1.0 - eps_val) * 0.5 * float(w_gl @ ((rho_q**2 / a_q) * J_val))
        return area_int, a_q, u_q

    N_xi = 33
    xi_grid = np.linspace(-2.0, 2.0, N_xi)
    dxi = float(xi_grid[1] - xi_grid[0])  # 0.125
    b_num = 0.5
    eta_grid = xi_grid / np.sqrt(1.0 + (xi_grid / b_num) ** 2)

    # Evaluate spherical Jacobian area conservation & normalized (5.4) outgoing clocks across xi_grid
    out_unif_vals = np.empty(N_xi, dtype=float)
    out_dip_vals = np.empty(N_xi, dtype=float)
    max_sphere_area_err = 0.0
    for j, eta_v in enumerate(eta_grid):
        area_u, _, uq_u = _eval_spherical_outgoing(float(eta_v), 0.0, eps_val=0.5)
        area_d, _, uq_d = _eval_spherical_outgoing(float(eta_v), 0.3, eps_val=0.5)
        max_sphere_area_err = max(max_sphere_area_err, abs(area_u - 1.0), abs(area_d - 1.0))
        out_unif_vals[j] = uq_u
        out_dip_vals[j] = uq_d

    # Build a 2x2 fibre operator from two actual incoming Cauchy clock evaluations (q0=1 and q0=2)
    in_u_star_val_2 = float(
        u_star_in.subs({q0: sp.Integer(2), p0: sp.Integer(1), rho_S: sp.Integer(1), eps_s: sp.Rational(1, 2)}).evalf()
    )
    T_fibre = np.array(
        [[in_u_star_val, 0.12], [0.12, in_u_star_val_2 + 0.35]], dtype=float
    )
    T_fibre_norm = float(np.linalg.norm(T_fibre, 2))

    # Incoming operator (xi-independent under domain factorization) vs. outgoing spherical (5.4) operators
    T_in_mat = np.kron(np.eye(N_xi), T_fibre)
    T_out_unif_mat = np.kron(np.diag(out_unif_vals), T_fibre)
    T_out_dip_mat = np.kron(np.diag(out_dip_vals), T_fibre)

    # Phase unitary U_phase = diag(e^{i t xi_j}) otimes I_2 (t = 1.3)
    U_phase = np.kron(np.diag(np.exp(1j * 1.3 * xi_grid)), np.eye(2))

    # Strictly NON-WRAPPING zero-padded shift S_pad (NO np.roll!) restricted to interior subspace V_int
    # Indices j = 2..N_xi - 3 shift to j + 1 = 3..N_xi - 2, strictly inside the grid with exact isometry!
    S_1d_pad = np.zeros((N_xi, N_xi), dtype=float)
    for j in range(N_xi - 1):
        S_1d_pad[j + 1, j] = 1.0
    S_pad = np.kron(S_1d_pad, np.eye(2))

    int_slice = slice(2, N_xi - 2)
    V_int_1d = np.eye(N_xi)[:, int_slice]
    V_int = np.kron(V_int_1d, np.eye(2))
    shift_isometry_err = float(
        np.linalg.norm((S_pad @ V_int).T @ (S_pad @ V_int) - np.eye(V_int.shape[1]), 2)
    )

    comm_in_phase = float(np.linalg.norm((T_in_mat @ U_phase - U_phase @ T_in_mat) @ V_int, 2))
    comm_in_trans = float(np.linalg.norm((T_in_mat @ S_pad - S_pad @ T_in_mat) @ V_int, 2))
    comm_out_unif_phase = float(
        np.linalg.norm((T_out_unif_mat @ U_phase - U_phase @ T_out_unif_mat) @ V_int, 2)
    )
    comm_out_unif_trans = float(
        np.linalg.norm((T_out_unif_mat @ S_pad - S_pad @ T_out_unif_mat) @ V_int, 2)
    )
    comm_out_dip_phase = float(
        np.linalg.norm((T_out_dip_mat @ U_phase - U_phase @ T_out_dip_mat) @ V_int, 2)
    )
    comm_out_dip_trans = float(
        np.linalg.norm((T_out_dip_mat @ S_pad - S_pad @ T_out_dip_mat) @ V_int, 2)
    )
    # Exact interior neighbor difference (zero wraparound!)
    expected_unif_trans = T_fibre_norm * float(
        np.max(np.abs(out_unif_vals[3 : N_xi - 1] - out_unif_vals[2 : N_xi - 2]))
    )
    expected_dip_trans = T_fibre_norm * float(
        np.max(np.abs(out_dip_vals[3 : N_xi - 1] - out_dip_vals[2 : N_xi - 2]))
    )
    # Central finite-difference derivative d u_{*,q} / d xi at xi = 0 (index 16)
    mid_idx = N_xi // 2
    num_du_dip_dxi_0 = float((out_dip_vals[mid_idx + 1] - out_dip_vals[mid_idx - 1]) / (2.0 * dxi))
    num_d2u_unif_dxi2_0 = float(
        (out_unif_vals[mid_idx + 1] - 2.0 * out_unif_vals[mid_idx] + out_unif_vals[mid_idx - 1])
        / (dxi**2)
    )

    return {
        "eta": eta,
        "d_eta_d_xi": d_eta_d_xi,
        "d_eta_diff": d_eta_diff,
        "eta_limits": (eta_limit_neg, eta_limit_pos),
        "in_pde_residual": in_pde_residual,
        "in_Q_residual": in_Q_residual,
        "in_P_residual": in_P_residual,
        "in_d_xi": in_d_xi,
        "in_d_pxi": in_d_pxi,
        "in_Xi_at_eps_sym": in_Xi_at_eps_sym,
        "in_Xi_deriv_residual": in_Xi_deriv_residual,
        "in_Xi_at_eps": in_Xi_at_eps,
        "in_Xi_at_1_exact": in_Xi_at_1_exact,
        "in_Xi_at_1": in_Xi_at_1,
        "in_u_star_val": in_u_star_val,
        "in_du_dq0": in_du_dq0,
        "in_du_dp0": in_du_dp0,
        "in_du_drhoS": in_du_drhoS,
        "J_eta_series": J_eta_series,
        "sqrt_J_series": sqrt_J_series,
        "sphere_area_series": sphere_area_series,
        "a_q_unif_series": a_q_unif_series,
        "a_q_dip_series": a_q_dip_series,
        "d2_uq_unif_dxi2_at_0": d2_uq_unif_dxi2_at_0,
        "d_uq_dip_dxi_at_0": d_uq_dip_dxi_at_0,
        "d_uq_dpxi": d_uq_dpxi,
        "max_sphere_area_err": max_sphere_area_err,
        "shift_isometry_err": shift_isometry_err,
        "comm_in_phase": comm_in_phase,
        "comm_in_trans": comm_in_trans,
        "comm_out_unif_phase": comm_out_unif_phase,
        "comm_out_unif_trans": comm_out_unif_trans,
        "comm_out_dip_phase": comm_out_dip_phase,
        "comm_out_dip_trans": comm_out_dip_trans,
        "expected_unif_trans": expected_unif_trans,
        "expected_dip_trans": expected_dip_trans,
        "num_du_dip_dxi_0": num_du_dip_dxi_0,
        "num_d2u_unif_dxi2_0": num_d2u_unif_dxi2_0,
        "dxi": dxi,
        "symbols": {
            "xi": xi,
            "b_pos": b_pos,
            "rho0": rho0,
            "th": th,
            "eta_s": eta_s,
            "c1_s": c1_s,
            "eps_s": eps_s,
        },
    }


# ---------------------------------------------------------------------------
# 2. Exact replica compression, unitary mixing & v5 App. D.2 / S17 cycle variance bound
# ---------------------------------------------------------------------------

def replica_compression_and_cycle_bound() -> dict[str, Any]:
    """Verify exact replica-weight compression K_V = P_V W P_V and v5 Appendix D.2,
    Eqs. (D.24)-(D.25), with Candler's (S17) quarter-gap refinement:
      (a) Matched fixed-area subspace V_N: K_V = w_0 I_N with w_0 = e^{-s_0} f_b(s_0) != 1,
          Tr(K_V) = N w_0, R_V(2) = Tr(K_V^2)/(Tr K_V)^2 = 1/N.
      (b) Mismatched unequal-area subspace after nontrivial Cayley unitary mixing U_cayley:
          K_V is non-diagonal, eigenvalues lie in [c, 1], and strictly
              1/N < R_V(2) <= 1 / (c N),   c R_V(2) rank(V) <= 1.
      (c) Symbolic + compatible noncommuting ([P, W] != 0) numerical verification of the
          v5 Appendix D.2, Eqs. (D.24)-(D.25) cycle variance bound
              Tr(rho_P (s_hat - s_0)^2) <= w^2 + s_*^2 / (r c)
          and Candler's (S17) quarter-gap bound Re Z_P[X] <= -(1/4) delta_eta c rank P,
          with ALL FOUR premises and conclusions verified on the EXACT SAME projection P_cyc
          (m = 12, r = 6, w = 0.08, conditional Lipschitz constant K = 0.008, delta_eta = 0.4),
          plus an explicit K-Lipschitz response operator X_lip and an explicit non-Hermitian
          product A B of two bounded self-adjoint operators with Im Tr(rho_P A B) != 0.
          (Physical identification of K remains explicitly conditional.)
    """
    # --- (a) Matched fixed-area states ---
    s_star = 3.0
    # Smooth positive preparation factor f_b(s) = 0.25 + 0.75 * exp(-0.4 s) in (0, 1]
    def f_b(s_val: float | np.ndarray) -> float | np.ndarray:
        return 0.25 + 0.75 * np.exp(-0.4 * s_val)

    c_floor = float(np.exp(-s_star) * f_b(s_star))  # global lower bound on [0, s_*]
    s_fixed = 1.6
    w0 = float(np.exp(-s_fixed) * f_b(s_fixed))

    matched_records: list[dict[str, float | int]] = []
    for N in (2, 5, 13, 65):
        K_matched = w0 * np.eye(N, dtype=float)
        tr_K = float(np.trace(K_matched))
        tr_K2 = float(np.trace(K_matched @ K_matched))
        R2 = tr_K2 / (tr_K**2)
        matched_records.append(
            {
                "N": N,
                "w0": w0,
                "tr_K": tr_K,
                "R2": R2,
                "inv_N": 1.0 / N,
                "global_prod": c_floor * R2 * N,
            }
        )

    # --- (b) Mismatched unequal-area states after nontrivial Cayley unitary mixing ---
    D_full = 12
    s_spec = np.linspace(0.05, s_star, D_full)
    w_spec = np.exp(-s_spec) * f_b(s_spec)
    W_full = np.diag(w_spec)

    # Deterministic skew-Hermitian generator -> exact Cayley unitary U_cayley = (I - A)(I + A)^{-1}
    A_skew = np.zeros((D_full, D_full), dtype=complex)
    for idx in range(D_full - 1):
        A_skew[idx, idx + 1] = 0.55 + 0.15j
        A_skew[idx + 1, idx] = -0.55 + 0.15j
    U_cayley = (np.eye(D_full) - A_skew) @ np.linalg.inv(np.eye(D_full) + A_skew)
    U_unitary_err = float(np.linalg.norm(U_cayley.conj().T @ U_cayley - np.eye(D_full), 2))

    # Select rank-N subspaces V = span(first N columns of U_cayley) -> spans low to high s_spec
    mismatched_records: list[dict[str, float | int]] = []
    for N in (3, 5, 8):
        V_basis = U_cayley[:, :N]
        K_V = V_basis.conj().T @ W_full @ V_basis
        K_V = 0.5 * (K_V + K_V.conj().T)
        eigs_K = np.linalg.eigvalsh(K_V)
        off_diag = float(np.linalg.norm(K_V - np.diag(np.diag(K_V)), "fro"))
        tr_K = float(np.real(np.trace(K_V)))
        tr_K2 = float(np.real(np.trace(K_V @ K_V)))
        R2 = tr_K2 / (tr_K**2)
        mismatched_records.append(
            {
                "N": N,
                "min_eig": float(eigs_K[0]),
                "max_eig": float(eigs_K[-1]),
                "eig_spread": float(eigs_K[-1] - eigs_K[0]),
                "off_diag_norm": off_diag,
                "tr_K": tr_K,
                "R2": R2,
                "inv_N": 1.0 / N,
                "upper_bound": 1.0 / (c_floor * N),
                "c_R2_N": c_floor * R2 * N,
            }
        )

    # --- (c) Symbolic + compatible noncommuting v5 App. D.2 Eqs. (D.24)-(D.25) / S17 quarter-gap ---
    w_s, s_st, r_s, c_s, K_s, delta_s = sp.symbols(
        "w s_star r c K delta_eta", positive=True
    )
    var_bound = w_s**2 + s_st**2 / (r_s * c_s)
    w_choice = delta_s / (4 * sp.sqrt(2) * K_s)
    r_choice = 32 * K_s**2 * s_st**2 / (c_s * delta_s**2)
    delta_P_at_choice = sp.simplify(
        K_s * sp.sqrt(var_bound.subs({w_s: w_choice, r_s: r_choice}))
    )
    # Re Z_P[X] = D_P (Re Delta_P - delta_eta / 2) <= -(1/4) delta_eta D_P <= -(1/4) delta_eta c rank P
    quarter_gap_coeff = sp.simplify(delta_P_at_choice - delta_s / 2)

    # Concrete noncommuting ([P, W] != 0) complete-cycle matrix verification:
    # Hilbert space dim = 24, cycle length r = 6, rank(P) = m = 12 (2 complete cycles).
    # In-band subspace E: 20 states inside [s_0 - w, s_0 + w]; out-of-band (I - E): 4 states.
    # Choose P so that in each cycle of length r = 6, 5 basis vectors lie in E and 1 in I - E
    # (so Tr(P (I - E)) = 2 = m / r exactly), and apply a noncommuting unitary rotation INSIDE E
    # across distinct weights so [P, W] != 0 while keeping E and I - E invariant!
    m_rank = 12
    r_cycle = 6
    s0_num = 1.5
    w_half = 0.08
    # 20 in-band areas spanning the closed band [s0 - w, s0 + w] (including both endpoints,
    # matched by the 1e-12 boundary-inclusion tolerance in E_band), plus 4 out-of-band areas in [0, s_*]
    s_in = np.linspace(s0_num - w_half, s0_num + w_half, 20)
    s_out = np.array([0.05, 0.10, 2.90, 2.95])
    s_all = np.concatenate([s_in, s_out])
    W_cyc = np.diag(np.exp(-s_all) * f_b(s_all))
    s_hat = np.diag(s_all)
    E_band = np.diag((np.abs(s_all - s0_num) <= w_half + 1e-12).astype(float))

    # Build rank-12 projection P: 10 rotated vectors inside E (mixing distinct s_in -> [P, W] != 0)
    # plus 2 vectors inside I - E -> exact Tr(P(I - E)) = 2 = m / r!
    # Deterministic orthogonal mixing on the 20-dim E block via Cayley transform
    B_skew = np.zeros((20, 20), dtype=float)
    for idx in range(19):
        B_skew[idx, idx + 1] = 0.7
        B_skew[idx + 1, idx] = -0.7
    Q_in = (np.eye(20) - B_skew) @ np.linalg.inv(np.eye(20) + B_skew)
    V_P = np.zeros((24, m_rank), dtype=float)
    V_P[:20, :10] = Q_in[:, :10]
    V_P[20, 10] = 1.0
    V_P[23, 11] = 1.0
    P_cyc = V_P @ V_P.T

    comm_PW_norm = float(np.linalg.norm(P_cyc @ W_cyc - W_cyc @ P_cyc, 2))
    tr_P_out = float(np.trace(P_cyc @ (np.eye(24) - E_band)))
    D_P = float(np.trace(P_cyc @ W_cyc))
    rho_P = (P_cyc @ W_cyc @ P_cyc) / D_P
    actual_var = float(
        np.trace(rho_P @ (s_hat - s0_num * np.eye(24)) @ (s_hat - s0_num * np.eye(24)))
    )
    analytic_var_bound = w_half**2 + (s_star**2) / (r_cycle * c_floor)

    # Compatible quarter-gap parameter set on the EXACT SAME projection P_cyc (r = 6, m = 12, w = 0.08):
    # Conditional Lipschitz constant K = 0.008, gap delta_eta = 0.4 satisfy ALL FOUR inequalities
    # PLUS the separate balanced sufficient thresholds w <= w_crit and r >= r_crit simultaneously!
    # (Physical identification of K remains explicitly conditional.)
    delta_eta_num = 0.4
    K_num = 0.008
    w_crit = delta_eta_num / (4.0 * np.sqrt(2.0) * K_num)
    r_crit = 32.0 * (K_num**2) * (s_star**2) / (c_floor * (delta_eta_num**2))
    Delta_P_actual_bound = K_num * np.sqrt(actual_var)
    Delta_P_analytic_bound = K_num * np.sqrt(analytic_var_bound)
    Re_Z_P_actual_upper = D_P * (Delta_P_actual_bound - 0.5 * delta_eta_num)
    Re_Z_P_analytic_upper = D_P * (Delta_P_analytic_bound - 0.5 * delta_eta_num)
    quarter_gap_D_P_rhs = -0.25 * delta_eta_num * D_P
    quarter_gap_rhs = -0.25 * delta_eta_num * c_floor * m_rank

    # Explicit K-Lipschitz response operator X_lip = (-delta_eta/2) I + K (s_hat - s_0 I) on P_cyc
    X_lip = (-0.5 * delta_eta_num) * np.eye(24) + K_num * (s_hat - s0_num * np.eye(24))
    Z_P_lip = float(np.trace(P_cyc @ W_cyc @ P_cyc @ X_lip))
    Delta_P_lip_exact = float(abs(np.trace(rho_P @ (X_lip + 0.5 * delta_eta_num * np.eye(24)))))

    # Non-Hermitian product A B of two bounded self-adjoint operators with Im Tr(rho_P A B) != 0
    # Use Pauli-like 2x2 block inside the first two indices of rho_P
    A_sa = np.zeros((24, 24), dtype=complex)
    B_sa = np.zeros((24, 24), dtype=complex)
    A_sa[0, 1] = 1.0
    A_sa[1, 0] = 1.0
    B_sa[0, 1] = -1j
    B_sa[1, 0] = 1j
    # Verify A_sa, B_sa are self-adjoint and rho_P[0,0] != rho_P[1,1]
    A_herm_err = float(np.linalg.norm(A_sa - A_sa.conj().T, 2))
    B_herm_err = float(np.linalg.norm(B_sa - B_sa.conj().T, 2))
    tr_rho_AB = complex(np.trace(rho_P @ A_sa @ B_sa))

    return {
        "c_floor": c_floor,
        "w0": w0,
        "matched_records": matched_records,
        "U_cayley_err": U_unitary_err,
        "mismatched_records": mismatched_records,
        "symbolic_delta_P_at_choice": delta_P_at_choice,
        "symbolic_quarter_gap_coeff": quarter_gap_coeff,
        "m_rank": m_rank,
        "r_cycle": r_cycle,
        "w_half": w_half,
        "K_num": K_num,
        "delta_eta_num": delta_eta_num,
        "w_crit": w_crit,
        "r_crit": r_crit,
        "comm_PW_norm": comm_PW_norm,
        "tr_P_out": tr_P_out,
        "m_over_r": m_rank / r_cycle,
        "D_P": D_P,
        "c_times_m": c_floor * m_rank,
        "actual_var": actual_var,
        "analytic_var_bound": analytic_var_bound,
        "Delta_P_lip_exact": Delta_P_lip_exact,
        "Delta_P_actual_bound": Delta_P_actual_bound,
        "Delta_P_analytic_bound": Delta_P_analytic_bound,
        "Z_P_lip": Z_P_lip,
        "Re_Z_P_actual_upper": Re_Z_P_actual_upper,
        "Re_Z_P_analytic_upper": Re_Z_P_analytic_upper,
        "quarter_gap_D_P_rhs": quarter_gap_D_P_rhs,
        "quarter_gap_rhs": quarter_gap_rhs,
        "A_herm_err": A_herm_err,
        "B_herm_err": B_herm_err,
        "tr_rho_AB_imag": float(np.imag(tr_rho_AB)),
    }


# ---------------------------------------------------------------------------
# 3. Resolvent-tail regulator rank-growth theorem (v5 Eq. C.14) & Gaussian lattice
# ---------------------------------------------------------------------------

def shift_fourier_zero_padded(vec: np.ndarray, shift_k: int) -> np.ndarray:
    """Apply an independent zero-padded Fourier mode shift m -> m + shift_k.

    Explicitly avoids circular wrap-around (NO np.roll) so truncated modes vanish rather
    than aliasing onto the opposite spectral boundary.
    """
    n = vec.shape[0]
    out = np.zeros_like(vec)
    if shift_k == 0:
        out[:] = vec
    elif shift_k > 0:
        if shift_k < n:
            out[shift_k:] = vec[: n - shift_k]
    else:
        s = -shift_k
        if s < n:
            out[: n - s] = vec[s:]
    return out


def resolvent_tail_circle_regulator() -> dict[str, Any]:
    """Verify the resolvent-tail regulator rank-growth & replica-floor theorem (v5 Eq. C.14):
        B_N = L (L + T_N)^{-1} P_{M_N},   tau = L / (L + ell),
        B_N^2 <= tau^2 I + (1 - tau^2) P_N,
        (1 + eta)(1 - tau^2) rank P_N >= sum_{j=1}^k [(b_N - e_{N,j})_+^2 - tau^2]_+ = S_N,
        c R_N(2) S_N <= (1 + eta)(1 - tau^2).

    Includes:
      - Symbolic proof of the scalar spectral inequality on [0, ell] and (ell, oo).
      - Circle control T_eps = 1 - eps d_x^2 with exact rank 1 + 2 floor(sqrt((ell - 1)/eps)/(2 pi))
        (including an exact-eigenvalue boundary cutoff) and independent zero-padded Fourier shifts.
      - Sharpness & negative controls for:
          (a) omitting tau^2 subtraction (violates naive bound 2.475 > 1 = rank P),
          (b) exact sharpness of the (1 - tau^2) factor (attained with equality on rank-1 core;
              wrong smaller factor (1 - tau)^2 fails),
          (c) omitting the Gram factor (1 + eta) on nonorthogonal probes (violates naive sum <= rank P).
    """
    # --- Symbolic spectral inequality check ---
    lam_s, L_s, ell_s = sp.symbols("lam L ell", positive=True)
    tau_s = L_s / (L_s + ell_s)
    b_sq = (L_s / (L_s + lam_s)) ** 2
    # On [0, ell]: 1 - b_sq = lam (2 L + lam) / (L + lam)^2 >= 0
    margin_below = sp.factor(1 - b_sq)
    # On (ell, oo): tau^2 - b_sq = L^2 (lam - ell)(2 L + lam + ell) / ((L + ell)^2 (L + lam)^2) > 0
    margin_above = sp.factor(tau_s**2 - b_sq)

    # --- Circle control T_eps = 1 - eps d_x^2 with independent zero-padded Fourier shifts ---
    M_grid = 520
    modes = np.arange(-M_grid, M_grid + 1, dtype=int)
    ell = 2.0
    L_res = 4.0
    tau = L_res / (L_res + ell)  # 2/3
    one_minus_tau2 = 1.0 - tau**2  # 5/9

    # Fixed Gaussian packet omega in Fourier space (width 3.0 modes -> identically 0 beyond |m| > 120)
    sigma_m = 3.0
    omega = np.exp(-0.5 * (modes / sigma_m) ** 2)
    omega = omega / np.linalg.norm(omega)
    boundary_tail_norm = float(np.linalg.norm(omega[np.abs(modes) > 150]))

    # Choose 12 probes with spacing 8 modes so Gram matrix is GENUINELY nonorthogonal (||G|| ~= 1.33 > 1)
    k_probes = 12
    spacing = 8
    shifts = np.arange(1, k_probes + 1, dtype=int) * spacing  # max shift = 96, well inside 320 - 150 = 170
    probes = np.array([shift_fourier_zero_padded(omega, int(s)) for s in shifts], dtype=float)
    # Verify every shifted probe keeps unit norm (zero boundary truncation loss)
    probe_norm_err = float(np.max(np.abs(np.linalg.norm(probes, axis=1) - 1.0)))

    G_mat = probes @ probes.T
    gram_norm = float(np.linalg.eigvalsh(G_mat)[-1])  # 1 + eta ~= 1.3297 > 1

    # Sweep cutoffs including both interior and exact-eigenvalue boundary cutoffs
    c_rep = 0.2
    cutoff_specs = [
        ("R=1", 1, 0.25),
        ("R=4", 4, 0.25),
        ("R=8_exact", 8, 0.0),  # exact eigenvalue equality 1 + eps (2 pi * 8)^2 == ell
        ("R=16", 16, 0.25),
        ("R=32", 32, 0.25),
        ("R=64", 64, 0.25),
        ("R=128", 128, 0.25),
        ("R=256", 256, 0.25),
        ("R=512", 512, 0.25),
    ]
    circle_records: list[dict[str, Any]] = []
    for label, R_cut, offset in cutoff_specs:
        eps_val = (ell - 1.0) / ((2.0 * np.pi * (R_cut + offset)) ** 2)
        eigs = 1.0 + eps_val * ((2.0 * np.pi * modes) ** 2)
        # Allow 1e-12 floating-point tolerance strictly for exact-eigenvalue boundary R=8_exact
        keep = eigs <= ell + (1e-12 if offset == 0.0 else 0.0)
        rank_num = int(np.sum(keep))
        rank_formula = 1 + 2 * int(np.floor(np.sqrt((ell - 1.0) / eps_val) / (2.0 * np.pi) + 1e-12))

        B_diag = L_res / (L_res + eigs)
        # Verify operator inequality B^2 <= tau^2 I + (1 - tau^2) P pointwise on all modes
        op_ineq_slack = float(np.min(tau**2 + one_minus_tau2 * keep.astype(float) - B_diag**2))

        b_N = float(np.linalg.norm(B_diag * omega))
        # Commutator [B_N, U_s] omega = B_N (U_s omega) - U_s (B_N omega) using zero-padded shift
        e_vec = np.array(
            [
                float(np.linalg.norm(B_diag * probe - shift_fourier_zero_padded(B_diag * omega, int(s))))
                for s, probe in zip(shifts, probes)
            ],
            dtype=float,
        )
        pos_part = np.maximum(b_N - e_vec, 0.0)
        S_N = float(np.sum(np.maximum(pos_part**2 - tau**2, 0.0)))
        lhs_rank_budget = gram_norm * one_minus_tau2 * rank_num

        # Replica ratio for (i) equal weights w = c_rep and (ii) non-uniform weights in [c_rep, 1]
        w_eq = np.full(rank_num, c_rep, dtype=float)
        R2_eq = float((w_eq @ w_eq) / (np.sum(w_eq) ** 2))
        idx_keep = np.where(keep)[0]
        w_nonunif = c_rep + (1.0 - c_rep) * np.exp(-0.08 * np.abs(modes[idx_keep]))
        R2_nonunif = float((w_nonunif @ w_nonunif) / (np.sum(w_nonunif) ** 2))

        circle_records.append(
            {
                "label": label,
                "R_cut": R_cut,
                "eps": eps_val,
                "rank_num": rank_num,
                "rank_formula": rank_formula,
                "op_ineq_slack": op_ineq_slack,
                "b_N": b_N,
                "max_e_N": float(np.max(e_vec)),
                "S_N": S_N,
                "lhs_rank_budget": lhs_rank_budget,
                "certified_rank_lb": S_N / (gram_norm * one_minus_tau2),
                "R2_eq": R2_eq,
                "R2_nonunif": R2_nonunif,
                "replica_prod_eq": c_rep * R2_eq * S_N,
                "replica_prod_nonunif": c_rep * R2_nonunif * S_N,
                "replica_rhs": gram_norm * one_minus_tau2,
            }
        )

    # --- Negative controls for tau^2, (1 - tau^2), and Gram factor (1 + eta) ---
    # (a) Dropping tau^2 subtraction fails: T = diag(0, ell+0.01, ..., ell+0.01) (1 accepted + 10 rejected),
    #     L = 1, ell = 1 => tau = 1/2, 10 orthonormal probes supported on the 10 rejected modes (P Omega_j = 0).
    L_neg, ell_neg = 1.0, 1.0
    tau_neg = L_neg / (L_neg + ell_neg)  # 0.5
    b_tail_only = L_neg / (L_neg + ell_neg + 0.01)  # 1 / 2.01 < 0.5
    naive_sum_without_tau2 = 10.0 * (b_tail_only**2)  # ~= 2.475 > 1 = rank P
    true_S_with_tau2 = 10.0 * max(b_tail_only**2 - tau_neg**2, 0.0)  # 0.0 <= (3/4) * 1

    # (b) Sharpness of (1 - tau^2): rank-1 block T = [0] on 1D space, 1 probe Omega = [1], G = [1] (eta = 0),
    #     b = 1, e = 0 => S = 1 - tau^2 = 3/4.
    #     Exact bound S / (1 - tau^2) = 1.0 == rank P; omitting (1 - tau^2) drops to 0.75 < 1;
    #     wrong smaller factor (1 - tau)^2 = 1/4 violates (1 - tau)^2 * rank P >= S (0.25 < 0.75)!
    S_sharp = 1.0 - tau_neg**2  # 0.75
    sharp_lb_correct = S_sharp / (1.0 - tau_neg**2)  # 1.0
    sharp_lb_omitted = S_sharp  # 0.75 (strictly weaker)
    wrong_factor_lhs = ((1.0 - tau_neg) ** 2) * 1.0  # 0.25 < 0.75 (violated!)

    # (c) Omitting Gram factor (1 + eta) on nonorthogonal probes fails:
    #     6 closely spaced unit Gaussian probes (spacing = 1 mode, sigma = 3) all projected onto
    #     the rank-1 subspace P = |probe_0><probe_0|.
    tight_probes = np.array(
        [shift_fourier_zero_padded(omega, k) for k in range(6)], dtype=float
    )
    G_tight = tight_probes @ tight_probes.T
    gram_tight_norm = float(np.linalg.eigvalsh(G_tight)[-1])
    # Rank-1 projection onto tight_probes[0]
    p0 = tight_probes[0]
    mass_on_rank1 = float(np.sum((tight_probes @ p0) ** 2))  # > 1.0 = rank(P), <= gram_tight_norm * 1

    # Probe-count scaling at R = 512 (k in {4, 8, 12, 16} with spacing = 8, max shift = 128 << 520 - 150)
    eps_512 = (ell - 1.0) / ((2.0 * np.pi * 512.25) ** 2)
    eigs_512 = 1.0 + eps_512 * ((2.0 * np.pi * modes) ** 2)
    B_512 = L_res / (L_res + eigs_512)
    b_512 = float(np.linalg.norm(B_512 * omega))
    k_growth_records: list[dict[str, float | int]] = []
    for k_cnt in (4, 8, 12, 16):
        sh_k = np.arange(1, k_cnt + 1, dtype=int) * spacing
        pr_k = np.array([shift_fourier_zero_padded(omega, int(s)) for s in sh_k], dtype=float)
        gn_k = float(np.linalg.eigvalsh(pr_k @ pr_k.T)[-1])
        ek = np.array(
            [
                float(np.linalg.norm(B_512 * p - shift_fourier_zero_padded(B_512 * omega, int(s))))
                for s, p in zip(sh_k, pr_k)
            ],
            dtype=float,
        )
        S_k = float(np.sum(np.maximum(np.maximum(b_512 - ek, 0.0) ** 2 - tau**2, 0.0)))
        k_growth_records.append(
            {
                "k": k_cnt,
                "gram_norm": gn_k,
                "S_k": S_k,
                "certified_rank_lb": S_k / (gn_k * one_minus_tau2),
            }
        )

    return {
        "margin_below": margin_below,
        "margin_above": margin_above,
        "tau": tau,
        "one_minus_tau2": one_minus_tau2,
        "boundary_tail_norm": boundary_tail_norm,
        "probe_norm_err": probe_norm_err,
        "gram_norm": gram_norm,
        "circle_records": circle_records,
        "k_growth_records": k_growth_records,
        "neg_drop_tau2_naive_sum": naive_sum_without_tau2,
        "neg_drop_tau2_true_S": true_S_with_tau2,
        "sharp_S": S_sharp,
        "sharp_lb_correct": sharp_lb_correct,
        "sharp_lb_omitted": sharp_lb_omitted,
        "wrong_factor_lhs": wrong_factor_lhs,
        "gram_tight_norm": gram_tight_norm,
        "mass_on_rank1": mass_on_rank1,
    }


def gaussian_probe_lattice_uniform_bound() -> dict[str, Any]:
    """Verify the uniform-in-k Gaussian probe lattice spacing bound:
        s_*(sigma, eta) = sqrt(2 log(1 + 2 / eta)) / sigma
    guarantees ||G^{(k)}||_2 <= 1 + 2 r / (1 - r) = 1 + eta (with r = exp(-sigma^2 s^2 / 2))
    simultaneously for ALL k >= 1, contrasted against k-dependent row-sum spacing and a
    negative control at 0.4 * s_* that violates 1 + eta.
    """
    # Exact symbolic identity: for r = exp(-sigma^2 s_*^2 / 2) = eta / (2 + eta),
    # 1 + 2 r / (1 - r) == 1 + eta.
    sigma_s, eta_s = sp.symbols("sigma eta", positive=True)
    s_star_sym = sp.sqrt(2 * sp.log(1 + 2 / eta_s)) / sigma_s
    r_sym = sp.simplify(sp.exp(-sigma_s**2 * s_star_sym**2 / 2))
    geom_bound_sym = sp.simplify(1 + 2 * r_sym / (1 - r_sym))
    geom_bound_diff = sp.simplify(geom_bound_sym - (1 + eta_s))

    ks = (4, 8, 16, 32, 64)
    cases = ((1.0, 0.25), (0.7, 0.10), (2.5, 0.05))
    results: list[dict[str, Any]] = []

    for sigma, eta in cases:
        s_star = float(np.sqrt(2.0 * np.log(1.0 + 2.0 / eta)) / sigma)
        norms: list[float] = []
        for k in ks:
            idx = np.arange(k, dtype=float)
            diff = idx[:, None] - idx[None, :]
            G = np.exp(-0.5 * (sigma * s_star * diff) ** 2)
            norms.append(float(np.linalg.eigvalsh(G)[-1]))

        # Negative control: compressed spacing 0.4 * s_star at k = 32 exceeds 1 + eta
        s_bad = 0.4 * s_star
        idx_bad = np.arange(32, dtype=float)
        G_bad = np.exp(-0.5 * (sigma * s_bad * (idx_bad[:, None] - idx_bad[None, :])) ** 2)
        bad_norm = float(np.linalg.eigvalsh(G_bad)[-1])

        # Crude k-dependent spacing at k = 64 is strictly larger than uniform s_star
        s_crude_64 = float(np.sqrt(2.0 * np.log(63.0 / eta)) / sigma)

        results.append(
            {
                "sigma": sigma,
                "eta": eta,
                "s_star": s_star,
                "s_crude_64": s_crude_64,
                "ks": ks,
                "norms": norms,
                "ceiling": 1.0 + eta,
                "bad_norm_k32": bad_norm,
            }
        )

    return {
        "r_sym": r_sym,
        "geom_bound_diff": geom_bound_diff,
        "cases": results,
    }


# ---------------------------------------------------------------------------
# 4. Five structural negative controls & continuous CDF plateau
# ---------------------------------------------------------------------------

def regulator_negative_controls() -> dict[str, Any]:
    """Implement explicit negative controls (i)-(iii):
      (i)  Threshold saturation T_N = (ell + 1/N) I: b_N^2 -> tau^2, e_{N,j} = 0, S_N = 0, rank P_N = 0.
      (ii) Moving observer Omega_N(x) = (N^2 / pi)^{1/4} exp(-N^2 x^2 / 2), P_N = |Omega_N><Omega_N|:
           rank P_N = 1, ||P_N Omega_N|| = 1, ||[P_N, e^{i t x}] Omega_N|| = sqrt(1 - e^{-t^2/(2 N^2)}) -> 0,
           while fixed-observer overlap |<Omega_fix, Omega_N>|^2 = 2 N / (N^2 + 1) -> 0.
      (iii) T oplus 0 vs. zero-extended P_ell = 1_{[0, ell]}(T) P_M = 1_{[1/(L+ell), 1/L]}(R_L):
           T oplus 0 spuriously accepts M^perp (rank 5 vs. true rank 2).
    """
    # --- (i) Threshold saturation T_N = (ell + 1/N) I ---
    ell = 3.0
    L_res = 2.0
    tau = L_res / (L_res + ell)  # 0.4
    sat_records: list[dict[str, float | int]] = []
    for N in (10, 100, 10**4, 10**8):
        lam_N = ell + 1.0 / N
        b_N = L_res / (L_res + lam_N)
        S_val = max(b_N**2 - tau**2, 0.0)
        rank_P = 0 if lam_N > ell else 1
        sat_records.append(
            {
                "N": N,
                "b_N_sq": b_N**2,
                "tau_sq": tau**2,
                "gap_below_tau_sq": tau**2 - b_N**2,
                "S_val": S_val,
                "rank_P": rank_P,
            }
        )

    # --- (ii) Moving observer Omega_N escaping fixed-observer survival ---
    # Analytic SymPy verification of the Gaussian overlaps:
    x_s, t_s, N_s = sp.symbols("x t N", real=True, positive=True)
    # Normalization check: int_{-oo}^{oo} (N / sqrt(pi)) exp(-N^2 x^2) dx = 1
    norm_sq_sym = sp.simplify(sp.integrate((N_s / sp.sqrt(sp.pi)) * sp.exp(-(N_s**2) * x_s**2), (x_s, -sp.oo, sp.oo)))
    # <Omega_N, e^{i t x} Omega_N> = exp(-t^2 / (4 N^2))
    phase_ov_sym = sp.simplify(
        sp.integrate(
            (N_s / sp.sqrt(sp.pi)) * sp.exp(-(N_s**2) * x_s**2 + sp.I * t_s * x_s),
            (x_s, -sp.oo, sp.oo),
        )
    )
    # Commutator norm squared: ||[P_N, U_t] Omega_N||^2 = 1 - |<Omega_N, U_t Omega_N>|^2 = 1 - exp(-t^2/(2 N^2))
    comm_sq_sym = sp.simplify(1 - phase_ov_sym**2)
    # Fixed observer Omega_fix (N = 1): <Omega_fix, Omega_N> = sqrt(2 N / (N^2 + 1))
    fix_ov_sym = sp.simplify(
        sp.integrate(
            (N_s / sp.pi) ** sp.Rational(1, 2) * sp.exp(-sp.Rational(1, 2) * (N_s**2 + 1) * x_s**2),
            (x_s, -sp.oo, sp.oo),
        )
    )
    fix_ov_sq_sym = sp.simplify(fix_ov_sym**2)

    moving_records: list[dict[str, float | int]] = []
    t_test = 2.5
    for N_val in (2, 10, 50, 200):
        comm_norm = float(np.sqrt(1.0 - np.exp(-(t_test**2) / (2.0 * (N_val**2)))))
        fix_surv = float(2.0 * N_val / (N_val**2 + 1.0))
        moving_records.append(
            {
                "N": N_val,
                "rank_P": 1,
                "moving_survival": 1.0,
                "comm_norm": comm_norm,
                "fixed_survival": fix_surv,
            }
        )

    # --- (iii) T oplus 0 vs. zero-extended P_ell = 1_{[0, ell]}(T) P_M ---
    dim_M, dim_Mperp = 4, 3
    dim_H = dim_M + dim_Mperp
    # Rotate into a non-coordinate basis via deterministic Cayley orthogonal matrix U
    S_skew = np.zeros((dim_H, dim_H), dtype=float)
    for idx in range(dim_H - 1):
        S_skew[idx, idx + 1] = 0.45
        S_skew[idx + 1, idx] = -0.45
    U_rot = (np.eye(dim_H) - S_skew) @ np.linalg.inv(np.eye(dim_H) + S_skew)

    eigs_M = np.array([0.5, 1.5, 4.0, 8.0], dtype=float)
    ell_z = 2.0
    L_z = 3.0

    # Projector P_M and extended resolvent R_L = (L + T)^{-1} P_M
    P_M = U_rot @ np.diag([1.0] * dim_M + [0.0] * dim_Mperp) @ U_rot.T
    P_Mperp = np.eye(dim_H) - P_M
    R_L = U_rot @ np.diag(list(1.0 / (L_z + eigs_M)) + [0.0] * dim_Mperp) @ U_rot.T

    # True zero-extended spectral projection from R_L on [1/(L + ell), 1/L] (excludes 0!)
    evals_R, evecs_R = np.linalg.eigh(R_L)
    lo_r, hi_r = 1.0 / (L_z + ell_z) - 1e-12, 1.0 / L_z + 1e-12
    mask_R = (evals_R >= lo_r) & (evals_R <= hi_r)
    P_ell_from_R = evecs_R[:, mask_R] @ evecs_R[:, mask_R].T
    P_ell_exact = U_rot @ np.diag([1.0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0]) @ U_rot.T

    # Erroneous operator T oplus 0
    T_oplus_0 = U_rot @ np.diag(list(eigs_M) + [0.0] * dim_Mperp) @ U_rot.T
    evals_bad, evecs_bad = np.linalg.eigh(T_oplus_0)
    mask_bad = (evals_bad >= -1e-12) & (evals_bad <= ell_z + 1e-12)
    P_bad = evecs_bad[:, mask_bad] @ evecs_bad[:, mask_bad].T

    # Check action on a unit vector v_perp in M^perp
    v_perp = U_rot[:, dim_M]  # unit vector strictly in M^perp
    return {
        "sat_records": sat_records,
        "moving_norm_sq_sym": norm_sq_sym,
        "moving_phase_ov_sym": phase_ov_sym,
        "moving_comm_sq_sym": comm_sq_sym,
        "moving_fix_ov_sq_sym": fix_ov_sq_sym,
        "moving_records": moving_records,
        "rank_P_ell_true": int(np.sum(mask_R)),
        "rank_P_oplus_0_bad": int(np.sum(mask_bad)),
        "P_ell_vs_R_err": float(np.linalg.norm(P_ell_from_R - P_ell_exact, 2)),
        "P_ell_on_Mperp_norm": float(np.linalg.norm(P_ell_from_R @ P_Mperp, 2)),
        "P_bad_on_v_perp": float(np.linalg.norm(P_bad @ v_perp)),
        "P_diff_on_v_perp": float(np.linalg.norm((P_bad - P_ell_from_R) @ v_perp)),
    }


def non_fibrewise_extension_counterexample(N_x: int = 12, N_y: int = 40) -> dict[str, Any]:
    """Negative control (iv): Non-fibrewise self-adjoint extension counterexample.

    Operator: T = -d_y^2 on L^2(R_x) otimes L^2([0, 1]_y) with boundary condition
        f(1) = J f(0),   f'(1) = J f'(0),   J = 2 |phi><phi| - I,   ||phi|| = 1.

    - The formal differential expression -d_y^2 contains ZERO p_x.
    - Yet J = +1 on span{phi} (periodic, eigenvalues (2 pi m)^2: ground state 0) and
      J = -1 on phi^perp (antiperiodic, eigenvalues ((2 m + 1) pi)^2 >= pi^2).
    - In the continuum, rank 1_{[0, ell]}(T) = 1 for ALL 0 <= ell < pi^2 (neither 0 nor infinity!).
    - Verified both symbolically (J^2 = I, spectrum separation) and by an explicit
      symmetric 2nd-order finite-difference discretization on an N_x x N_y grid at
      ell = 5 (where the first discrete antiperiodic eigenvalue is
      (2 N_y sin(pi / (2 N_y)))^2 ~= 9.864532 < pi^2), contrasted directly against
      the fibrewise periodic control J = +I (rank = N_x).
    """
    # --- Symbolic check of involution J = 2 |phi><phi| - I on 3D test space ---
    p1, p2, p3 = sp.symbols("p1 p2 p3", real=True)
    norm_sq = p1**2 + p2**2 + p3**2
    phi_sym = sp.Matrix([p1, p2, p3])
    J_sym = 2 * (phi_sym * phi_sym.T) / norm_sq - sp.eye(3)
    J_sq_minus_I = sp.simplify(J_sym * J_sym - sp.eye(3))
    J_on_phi = sp.simplify(J_sym * phi_sym - phi_sym)
    # Orthogonal vector v_perp = (-p2, p1, 0) satisfies J v_perp = -v_perp
    v_orth = sp.Matrix([-p2, p1, 0])
    J_on_v_orth = sp.simplify(J_sym * v_orth + v_orth)

    # --- Finite-difference discretization of -d_y^2 on N_x x N_y grid ---
    # Grid y_j = (j + 0.5) * h for j = 0, ..., N_y - 1, h = 1 / N_y.
    # For a unitary/orthogonal twist f(y + 1) = J f(y), the finite-difference stencil
    #   (H f)_j = (2 f_j - f_{j-1} - f_{j+1}) / h^2
    # wraps j = 0 -> f_{-1} = J^T f_{N_y - 1} and j = N_y - 1 -> f_{N_y} = J f_0.
    # Since J = J^T (symmetric orthogonal involution), H is EXACTLY symmetric!
    h = 1.0 / N_y
    x_grid = np.linspace(-3.0, 3.0, N_x)
    # Smooth non-delta unit vector phi in R^{N_x}
    phi = np.exp(-0.4 * (x_grid - 0.3) ** 2)
    phi = phi / np.linalg.norm(phi)
    J_mat = 2.0 * np.outer(phi, phi) - np.eye(N_x)

    def _build_twisted_laplacian(twist_J: np.ndarray) -> np.ndarray:
        # Ordering: index = j * N_x + a (y-slice j, x-mode a)
        dim = N_x * N_y
        H = np.zeros((dim, dim), dtype=float)
        I_x = np.eye(N_x)
        inv_h2 = 1.0 / (h * h)
        for j in range(N_y):
            r0, r1 = j * N_x, (j + 1) * N_x
            H[r0:r1, r0:r1] = 2.0 * inv_h2 * I_x
            if j > 0:
                H[r0:r1, (j - 1) * N_x : j * N_x] = -inv_h2 * I_x
            else:
                # Wrap left boundary: f_{-1} = J^T f_{N_y - 1}
                H[r0:r1, (N_y - 1) * N_x : N_y * N_x] = -inv_h2 * twist_J.T
            if j < N_y - 1:
                H[r0:r1, (j + 1) * N_x : (j + 2) * N_x] = -inv_h2 * I_x
            else:
                # Wrap right boundary: f_{N_y} = J f_0
                H[r0:r1, 0:N_x] = -inv_h2 * twist_J
        return H

    H_twisted = _build_twisted_laplacian(J_mat)
    H_sym_err = float(np.linalg.norm(H_twisted - H_twisted.T, 2))
    evals_tw, evecs_tw = np.linalg.eigh(H_twisted)

    ell_cap = 5.0  # strictly in (0, pi^2 ~= 9.8696)
    rank_twisted = int(np.sum(evals_tw <= ell_cap))
    # Exact discrete antiperiodic ground eigenvalue: (2/h * sin(pi / (2 N_y)))^2 ~= pi^2
    antiperiodic_exact_disc = (2.0 / h * np.sin(np.pi / (2.0 * N_y))) ** 2

    # Ground-state projector P_ell and phase unitary U_t = diag(e^{i t x}) otimes I_{N_y}
    P_tw = evecs_tw[:, :rank_twisted] @ evecs_tw[:, :rank_twisted].T
    t_phase = 1.5
    u_x = np.exp(1j * t_phase * x_grid)
    U_t_full = np.kron(np.eye(N_y), np.diag(u_x))

    # Boundary-condition violation on ground state psi_0 = phi otimes 1_y:
    # Under U_t, f(0) = f(1) = U_t phi, so f(1) - J f(0) = (I - J) U_t phi != 0!
    bc_violation = float(np.linalg.norm((np.eye(N_x) - J_mat) @ (u_x * phi)))
    comm_P_Ut_twisted = float(np.linalg.norm(P_tw @ U_t_full - U_t_full @ P_tw, 2))

    # Fibrewise control: J = +I (purely periodic independent of x)
    H_fib = _build_twisted_laplacian(np.eye(N_x))
    evals_fib, evecs_fib = np.linalg.eigh(H_fib)
    rank_fibrewise = int(np.sum(evals_fib <= ell_cap))
    P_fib = evecs_fib[:, :rank_fibrewise] @ evecs_fib[:, :rank_fibrewise].T
    comm_P_Ut_fibrewise = float(np.linalg.norm(P_fib @ U_t_full - U_t_full @ P_fib, 2))

    return {
        "J_sq_minus_I": J_sq_minus_I,
        "J_on_phi": J_on_phi,
        "J_on_v_orth": J_on_v_orth,
        "H_sym_err": H_sym_err,
        "ell_cap": ell_cap,
        "rank_twisted": rank_twisted,
        "lam0_twisted": float(evals_tw[0]),
        "lam1_twisted": float(evals_tw[1]),
        "antiperiodic_exact_disc": float(antiperiodic_exact_disc),
        "pi_sq": float(np.pi**2),
        "bc_violation": bc_violation,
        "comm_P_Ut_twisted": comm_P_Ut_twisted,
        "rank_fibrewise": rank_fibrewise,
        "N_x": N_x,
        "comm_P_Ut_fibrewise": comm_P_Ut_fibrewise,
    }


def cdf_phase_plateau_and_bessel(N_states: int = 16, quad_order: int = 96) -> dict[str, Any]:
    """Negative control / continuous witness (v): Continuous CDF phase construction WITH a
    genuine interior flat plateau ||psi(x)|| = 0 on [-1, 1], Bessel leakage >= 1 - d/N,
    and Riemann-Lebesgue maximal leakage ||(I - P) U_t P|| -> 1.

    Density on [-2, -1] U [1, 2]:
        rho(x) = 15 * (s (1 - s))^2  on each lobe (s = x + 2 on [-2, -1]; s = x - 1 on [1, 2]),
        rho(x) = 0 identically on [-1, 1],
    so int_{-2}^{-1} rho = 15/30 = 1/2, int_{-1}^{1} rho = 0, int_{1}^{2} rho = 1/2, and the
    CDF F(x) is strictly constant F(x) = 1/2 on the entire interior plateau [-1, 1].
    """
    # --- Exact SymPy check on the two-lobe density with flat plateau [-1, 1] ---
    s_u = sp.Symbol("s", real=True)
    # Normalization on one lobe [0, 1] to mass 1/2: int_0^1 (s(1-s))^2 ds = 1/30 => coeff = 15
    rho_lobe = 15 * (s_u * (1 - s_u)) ** 2
    lobe_mass = sp.integrate(rho_lobe, (s_u, 0, 1))  # 1/2
    F_left = sp.integrate(rho_lobe, (s_u, 0, s_u))  # rises from 0 to 1/2
    F_right = sp.Rational(1, 2) + F_left  # rises from 1/2 to 1; plateau on [-1, 1] has F = 1/2!
    sym_F_right_endpoints = (F_right.subs(s_u, 0), F_right.subs(s_u, 1))
    sym_F_right_deriv_diff = sp.simplify(sp.diff(F_right, s_u) - rho_lobe)
    # Verify exact orthogonality integral int e^{2 pi i m F(x)} F'(x) dx = delta_{m, 0}
    # by exact antiderivative on each lobe (chain rule holds despite flat plateau [-1, 1]!)
    sym_orth_results: dict[int, sp.Expr] = {}
    for m_int in (0, 1, 2, 3):
        if m_int == 0:
            val = lobe_mass + sp.Integer(0) + lobe_mass
        else:
            G_left = sp.exp(2 * sp.pi * sp.I * m_int * F_left) / (2 * sp.pi * sp.I * m_int)
            G_right = sp.exp(2 * sp.pi * sp.I * m_int * F_right) / (2 * sp.pi * sp.I * m_int)
            # Check d/ds G_left and d/ds G_right == e^{2 pi i m F} * rho_lobe identically
            assert sp.simplify(sp.diff(G_left, s_u) - sp.exp(2 * sp.pi * sp.I * m_int * F_left) * rho_lobe) == 0
            assert sp.simplify(sp.diff(G_right, s_u) - sp.exp(2 * sp.pi * sp.I * m_int * F_right) * rho_lobe) == 0
            val = sp.simplify(
                (G_left.subs(s_u, 1) - G_left.subs(s_u, 0))
                + sp.Integer(0)  # plateau [-1, 1] where F'(x) == 0
                + (G_right.subs(s_u, 1) - G_right.subs(s_u, 0))
            )
        sym_orth_results[m_int] = val

    # --- Composite Gauss-Legendre quadrature across ALL 3 intervals [-2, -1], [-1, 1], [1, 2] ---
    z_q, w_q = np.polynomial.legendre.leggauss(quad_order)

    def _map_interval(a_lo: float, b_hi: float) -> tuple[np.ndarray, np.ndarray]:
        return 0.5 * (b_hi - a_lo) * z_q + 0.5 * (a_lo + b_hi), 0.5 * (b_hi - a_lo) * w_q

    x1, w1 = _map_interval(-2.0, -1.0)
    x2, w2 = _map_interval(-1.0, 1.0)  # genuine interior flat plateau!
    x3, w3 = _map_interval(1.0, 2.0)

    xs = np.concatenate([x1, x2, x3])
    ws = np.concatenate([w1, w2, w3])

    def _F_lobe_poly(s_arr: np.ndarray) -> np.ndarray:
        # Exact antiderivative of 15 (s^2 - 2 s^3 + s^4) = 5 s^3 - (15/2) s^4 + 3 s^5
        return 5.0 * s_arr**3 - 7.5 * s_arr**4 + 3.0 * s_arr**5

    s1 = x1 + 2.0
    s3 = x3 - 1.0
    rho1 = 15.0 * (s1 * (1.0 - s1)) ** 2
    rho2 = np.zeros_like(x2)
    rho3 = 15.0 * (s3 * (1.0 - s3)) ** 2
    rho_all = np.concatenate([rho1, rho2, rho3])

    F1 = _F_lobe_poly(s1)
    F2 = np.full_like(x2, 0.5)
    F3 = 0.5 + _F_lobe_poly(s3)
    F_all = np.concatenate([F1, F2, F3])

    # Non-trivial 2-component fibre state psi(x) = sqrt(rho(x)) * (cos(x^2), sin(x^2))^T
    alpha_x = xs**2
    u_vec = np.stack([np.cos(alpha_x), np.sin(alpha_x)], axis=-1)
    v_vec = np.stack([-np.sin(alpha_x), np.cos(alpha_x)], axis=-1)
    psi_base = np.sqrt(rho_all)[:, None] * u_vec  # shape (3*quad_order, 2)

    # N_states CDF phase states psi_j(x) = exp(2 pi i j F(x)) psi(x)
    js = np.arange(N_states, dtype=float)
    phases = np.exp(2j * np.pi * js[:, None] * F_all[None, :])
    psi_family = phases[:, :, None] * psi_base[None, :, :]  # shape (N_states, n_pts, 2)

    # Weighted L^2 inner product via quadrature weights sqrt(ws)
    sqrt_w = np.sqrt(ws)
    flat_weighted = (psi_family * sqrt_w[None, :, None]).reshape(N_states, -1)
    Gram = flat_weighted.conj() @ flat_weighted.T
    gram_err = float(np.max(np.abs(Gram - np.eye(N_states))))

    # Fibrewise non-diagonal clock T(x) = (1 + 0.5 x^2) |u(x)><u(x)| + 7 |v(x)><v(x)|
    # Every psi_j has identical eigenvalue distribution (1 + 0.5 x^2) and identical clock expectation!
    lam_low = 1.0 + 0.5 * (xs**2)
    T_fib = lam_low[:, None, None] * (u_vec[:, :, None] * u_vec[:, None, :]) + 7.0 * (
        v_vec[:, :, None] * v_vec[:, None, :]
    )
    T_fib_sym_err = float(np.max(np.abs(T_fib - np.swapaxes(T_fib, 1, 2))))
    T_fib_eig_u_err = float(
        np.max(np.abs(np.einsum("nij,nj->ni", T_fib, u_vec) - lam_low[:, None] * u_vec))
    )
    T_fib_eig_v_err = float(
        np.max(np.abs(np.einsum("nij,nj->ni", T_fib, v_vec) - 7.0 * v_vec))
    )
    T_fib_trace_err = float(np.max(np.abs(T_fib[:, 0, 0] + T_fib[:, 1, 1] - (lam_low + 7.0))))
    T_fib_det_err = float(
        np.max(np.abs(T_fib[:, 0, 0] * T_fib[:, 1, 1] - T_fib[:, 0, 1] * T_fib[:, 1, 0] - 7.0 * lam_low))
    )
    T_psi = np.einsum("nij,knj->kni", T_fib, psi_family)
    clock_expectations = np.array(
        [
            float(np.real(np.sum(ws[:, None] * np.conj(psi_family[k]) * T_psi[k])))
            for k in range(N_states)
        ]
    )
    clock_prob_spread = float(np.max(np.abs(clock_expectations - clock_expectations[0])))
    # Also check variance <T^2> - <T>^2 matches identically across all j
    T2_expectations = np.array(
        [
            float(np.real(np.sum(ws[:, None] * np.conj(T_psi[k]) * T_psi[k])))
            for k in range(N_states)
        ]
    )
    clock_second_moment_spread = float(np.max(np.abs(T2_expectations - T2_expectations[0])))

    # --- Bessel leakage >= 1 - d/N for rank-d projections ---
    bessel_records: list[dict[str, float | int]] = []
    # Construct a deterministic tilted orthonormal basis outside span{psi_j} using x^p * psi_base
    raw_tilted = np.array(
        [
            ((xs**p) * np.exp(-0.2 * xs**2))[:, None] * (np.cos(0.3 * p) * u_vec + np.sin(0.3 * p) * v_vec)
            for p in range(6)
        ],
        dtype=complex,
    )
    raw_tilted_w = (raw_tilted * sqrt_w[None, :, None]).reshape(6, -1).T  # shape (2*n_pts, 6)
    Q_tilted, _ = np.linalg.qr(raw_tilted_w)  # orthonormal columns

    # QR-orthogonalize the numerical CDF basis before treating subspaces as exact isometries
    Q_orth, _ = np.linalg.qr(flat_weighted.T)
    Q_orth_isom_err = float(np.linalg.norm(Q_orth.conj().T @ Q_orth - np.eye(N_states), 2))

    for d_rank in (1, 3, 5):
        # Aligned projection onto first d_rank QR-orthogonalized CDF states attains exact equality 1 - d/N
        Q_aligned = Q_orth[:, :d_rank]
        proj_aligned = flat_weighted @ Q_aligned.conj()  # <e_a, psi_j>^T
        mean_leak_aligned = float(1.0 - np.sum(np.abs(proj_aligned) ** 2) / N_states)

        # Tilted projection has strictly larger leakage > 1 - d/N
        Q_tilt_d = Q_tilted[:, :d_rank]
        proj_tilted = flat_weighted @ Q_tilt_d.conj()
        mean_leak_tilted = float(1.0 - np.sum(np.abs(proj_tilted) ** 2) / N_states)

        bessel_records.append(
            {
                "d_rank": d_rank,
                "bessel_floor": 1.0 - d_rank / N_states,
                "mean_leak_aligned": mean_leak_aligned,
                "mean_leak_tilted": mean_leak_tilted,
            }
        )

    # --- Riemann-Lebesgue maximal leakage ||(I - P) U_t P|| -> 1 as |t| -> oo ---
    # Rank-3 projection P onto first 3 QR-orthogonalized CDF states; compute ||P U_t P||_2
    # and ||(I - P) U_t P||_2. The algebraically exact squared identity
    #     ||(I - P) U_t P||_2^2 + ||P U_t P||_2^2 = 1 + (sigma_max^2 - sigma_min^2) >= 1
    # avoids the O(sqrt(eps_machine)) numerical instability of sqrt(max(1 - ||P U_t P||^2, 0))
    # near t = 0 where ||P U_t P|| ~= 1.
    Q_rl = Q_orth[:, :3]  # shape (2*n_pts, 3), QR-orthonormal to machine precision
    Q_rl_isom_err = float(np.linalg.norm(Q_rl.conj().T @ Q_rl - np.eye(3), 2))
    rl_records: list[dict[str, float]] = []
    for t_rl in (0.0, 2.0, 10.0, 40.0, 80.0):
        mult = np.repeat(np.exp(1j * t_rl * xs), 2)
        Ut_Q = mult[:, None] * Q_rl
        M_PUtP = Q_rl.conj().T @ Ut_Q
        norm_PUtP = float(np.linalg.norm(M_PUtP, 2))
        # Exact operator norm of (I - P) U_t P via singular values of (Ut_Q - Q_rl @ M_PUtP)
        leak_norm = float(np.linalg.norm(Ut_Q - Q_rl @ M_PUtP, 2))
        rl_records.append(
            {
                "t": t_rl,
                "norm_PUtP": norm_PUtP,
                "leak_norm": leak_norm,
                "squared_sum": float(leak_norm**2 + norm_PUtP**2),
            }
        )

    return {
        "sym_lobe_mass": lobe_mass,
        "sym_F_right_endpoints": sym_F_right_endpoints,
        "sym_F_right_deriv_diff": sym_F_right_deriv_diff,
        "sym_orth_results": sym_orth_results,
        "plateau_density_max": float(np.max(np.abs(rho2))),
        "plateau_F_spread": float(np.max(np.abs(F2 - 0.5))),
        "F_all_min_step": float(np.min(np.diff(F_all))),
        "F3_endpoints": (float(F3[0]), float(F3[-1])),
        "total_norm": float(np.sum(ws * rho_all)),
        "N_states": N_states,
        "quad_order": quad_order,
        "gram_err": gram_err,
        "Q_orth_isom_err": Q_orth_isom_err,
        "Q_rl_isom_err": Q_rl_isom_err,
        "T_fib_sym_err": T_fib_sym_err,
        "T_fib_eig_u_err": T_fib_eig_u_err,
        "T_fib_eig_v_err": T_fib_eig_v_err,
        "T_fib_trace_err": T_fib_trace_err,
        "T_fib_det_err": T_fib_det_err,
        "clock_prob_spread": clock_prob_spread,
        "clock_second_moment_spread": clock_second_moment_spread,
        "bessel_records": bessel_records,
        "rl_records": rl_records,
    }
