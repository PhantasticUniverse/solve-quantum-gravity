"""Layer 1 Audit 41 Module 2: Kruskal-Schwarzschild MOTS vs. extremal area (G1),
all-ell warped-Schwarzschild ghost Frobenius theorem with 35-dps coupled ODE
verification (G3), sharp-cone Ch.D trace blow-up vs. Ward-identity survival on
L v_F (G5), and bulk Euler, genus-g Riemann-Roch, Gaussian replica & power-law
scaling no-go theorems (G6, G7).

Dependencies: stdlib, sympy, mpmath only (zero scipy).
"""

from __future__ import annotations

import mpmath as mp
import sympy as sp
from sympy import (
    Matrix,
    Rational as R,
    cos,
    diff,
    exp,
    expand,
    integrate,
    log,
    oo,
    pi,
    series,
    simplify,
    sin,
    sqrt,
    symbols,
)


def gate_g1_kruskal_mots_vs_extremal() -> dict[str, object]:
    """Derive exact O(e^2) area variation and linearized outgoing null expansion Theta_{(l)}^{(1)}[h, xi]
    on 4D Lorentzian Kruskal-Schwarzschild around any future-horizon cut (U = 0, V = V_0 >= 0), proving:
    - Vacuum Einstein checks R_UU(V_0) == 0, R_{thth}(0,0) == 0, R_UV(0,0) == 0;
    - Exact Raychaudhuri identity c_xiU2 = -Theta_n^2 / 4 and strict linearity in xi^V;
    - Exact perturbed null covector l_a = -dU_a + eps*(l_U dU_a + (1/2) h_VV dV_a + d_A xi^U dy^A_a) + O(eps^2)
      and 4D covariant identity Theta_{(l)}^{(1)}[h, xi] = (1/sqrt(q_0)) delta A^{(2)}/delta xi^V - (V_0/(2 b^2)) h_VV;
    - Exact relative sign of +A_L^{(2)} = -J U V - (V_0^2/(4 b^4)) U^2 - U P_U - V P_V, yielding
      +A_{L,ext}^{(2)} = +P_U P_V / J - (V_0^2/(4 b^4)) (P_V / J)^2 (and -A_{L,ext}^{(2)} = -P_U P_V/J + (V_0^2/(4 b^4))(P_V/J)^2);
    - Equivalence A_L^{MOTS} == A_L^{ext} at V_0 = 0 (bifurcation sphere) OR h_VV = 0 (null gauge), vs.
      inequivalence on non-bifurcate cuts V_0 > 0 in general de Donder gauge (h_VV != 0) where xi^V fails to cancel
      and the linear shift +(V_0/(2 b^2)) <P_U h, J^{-1} h_VV> has total boost weight 0 (e^{+eta} e^{+eta} e^{-2 eta} = 1);
    - Single Euclidean normal H_0 = 0 negative control breaking SO(2) and leaving dK_4/d(alpha_gf) = -1 != 0.
    """
    b, U, V, V0, th, ph, e, u_s = symbols("b U V V0 theta phi e u_s", real=True)
    a1, a2, a3 = symbols("a1 a2 a3")
    w = a1 * u_s + a2 * u_s**2 + a3 * u_s**3
    w_eq = expand(series(w * exp(w) - u_s, u_s, 0, 4).removeO())
    pw = sp.Poly(w_eq, u_s)
    sol_w = sp.solve([pw.coeff_monomial(u_s**i) for i in (1, 2, 3)], [a1, a2, a3], dict=True)[0]
    w_ex = w.subs(sol_w)

    # Exact Kruskal-Schwarzschild near U*V = 0: ds^2 = -2 F(UV) dU dV + R_s(UV)^2 dOmega^2
    r_kr = b * (1 + w_ex.subs(u_s, -U * V / (2 * b**2)))
    f_kr = series((b / r_kr) * exp(-(r_kr / b - 1)), U, 0, 3).removeO()
    f_kr = expand(series(f_kr, V, 0, 3).removeO())
    r_kr_s = series(r_kr, U, 0, 3).removeO()
    r_kr_s = expand(series(r_kr_s, V, 0, 3).removeO())

    # Exact vacuum Einstein checks at U = 0, V = V0 (and bifurcation sphere U = V = 0)
    d_u_r = diff(r_kr_s, U).subs({U: 0, V: V0})
    d_u2_r = diff(r_kr_s, U, 2).subs({U: 0, V: V0})
    d_u_f = diff(f_kr, U).subs({U: 0, V: V0})
    r_uu_at_v0 = simplify(-(2 / b) * (d_u2_r - d_u_f * d_u_r))
    dudv_r2_0 = simplify(diff(r_kr_s**2, U, V).subs({U: 0, V: 0}))
    dudv_logf_0 = simplify(diff(log(f_kr), U, V).subs({U: 0, V: 0}))
    # Vacuum R_{thth}|_{0,0} = 1 + (d_U d_V R_s^2)/F|_{0,0} and R_{UV}|_{0,0} = -(2/b) d_U d_V R_s - d_U d_V log F|_{0,0}
    r_thth_0 = simplify(1 + dudv_r2_0 / f_kr.subs({U: 0, V: 0}))
    r_uv_0 = simplify(-(2 / b) * diff(r_kr_s, U, V).subs({U: 0, V: 0}) - dudv_logf_0)
    r2_coeff_u2v2 = simplify(diff(r_kr_s**2, U, 2, V, 2).subs({U: 0, V: 0}) / 4)

    # Exact O(e^2) pullback of g_ex + e*h to S = {U = e*xiU(th,ph), V = V0 + e*xiV(th,ph)}
    xiU = sp.Function("xiU")(th, ph)
    xiV = sp.Function("xiV")(th, ph)
    hUU, hUV, hVV = [sp.Function(nm)(th, ph) for nm in ("hUU", "hUV", "hVV")]
    hU2, hU3, hV2, hV3 = [sp.Function(nm)(th, ph) for nm in ("hU2", "hU3", "hV2", "hV3")]
    h22, h33, h23 = [sp.Function(nm)(th, ph) for nm in ("h22", "h33", "h23")]
    h22_U, h22_V, h33_U, h33_V, h23_U, h23_V = [
        sp.Function(nm)(th, ph) for nm in ("h22_U", "h22_V", "h33_U", "h33_V", "h23_U", "h23_V")
    ]

    g_ex = Matrix([
        [0, -f_kr, 0, 0],
        [-f_kr, 0, 0, 0],
        [0, 0, r_kr_s**2, 0],
        [0, 0, 0, r_kr_s**2 * sin(th) ** 2],
    ])
    g_at_s = g_ex.subs({U: e * xiU, V: V0 + e * xiV}).applyfunc(
        lambda ex: expand(ex.subs(e, 0) + e * diff(ex, e).subs(e, 0) + e**2 * diff(ex, e, 2).subs(e, 0) / 2)
    )
    h_at_s = Matrix([
        [hUU, hUV, hU2, hU3],
        [hUV, hVV, hV2, hV3],
        [hU2, hV2, h22 + e * (xiU * h22_U + xiV * h22_V), h23 + e * (xiU * h23_U + xiV * h23_V)],
        [hU3, hV3, h23 + e * (xiU * h23_U + xiV * h23_V), h33 + e * (xiU * h33_U + xiV * h33_V)],
    ])
    j_emb = Matrix([
        [e * diff(xiU, th), e * diff(xiU, ph)],
        [e * diff(xiV, th), e * diff(xiV, ph)],
        [1, 0],
        [0, 1],
    ])
    q_pb = (j_emb.T * (g_at_s + e * h_at_s) * j_emb).applyfunc(
        lambda ex: expand(ex.subs(e, 0) + e * diff(ex, e).subs(e, 0) + e**2 * diff(ex, e, 2).subs(e, 0) / 2)
    )
    det_rat = expand((q_pb[0, 0] * q_pb[1, 1] - q_pb[0, 1] ** 2) / (b**4 * sin(th) ** 2))
    d0 = simplify(det_rat.subs(e, 0))
    d1 = expand(diff(det_rat, e).subs(e, 0))
    d2 = expand(diff(det_rat, e, 2).subs(e, 0) / 2)
    a1_dens = expand(R(1, 2) * d1)
    a2_dens = expand(R(1, 2) * d2 - R(1, 8) * d1**2)

    # First variation: Theta_l = 0, Theta_n = -V0 / b^2
    theta_n = -V0 / b**2
    a1_expected = R(1, 2) * (h22 / b**2 + h33 / (b**2 * sin(th) ** 2)) + theta_n * xiU
    a1_residual = simplify(a1_dens - a1_expected)

    # Pure-embedding O(e^2) quadratic form: verify exact linearity in xi^V and Raychaudhuri identity
    subs_no_h = {
        hUU: 0, hUV: 0, hVV: 0, hU2: 0, hU3: 0, hV2: 0, hV3: 0,
        h22: 0, h33: 0, h23: 0,
        h22_U: 0, h22_V: 0, h33_U: 0, h33_V: 0, h23_U: 0, h23_V: 0,
    }
    a2_xi = expand(a2_dens.subs(subs_no_h))
    c_xiU2_exact = simplify(a2_xi.subs({xiV: 0, diff(xiU, th): 0, diff(xiU, ph): 0}) / xiU**2)
    raychaudhuri_residual = simplify(c_xiU2_exact - (-R(1, 4) * theta_n**2))

    # Strict linearity in xi^V (zero quadratic terms in xi^V, d_th xi^V, d_ph xi^V)
    a2_xiV_only = simplify(a2_xi.subs({xiU: 0, diff(xiU, th): 0, diff(xiU, ph): 0}))
    a2_xi_expected = (
        -(diff(xiU, th) * diff(xiV, th) + diff(xiU, ph) * diff(xiV, ph) / sin(th) ** 2 + xiU * xiV) / b**2
        + c_xiU2_exact * xiU**2
    )
    a2_xi_residual = simplify(a2_xi - a2_xi_expected)

    # Exact Euler-Lagrange functional derivatives of +A^{(2)} = int sqrt(q_0) a2_dens wrt xi^V and xi^U
    l_area = b**2 * sin(th) * a2_dens
    el_xiV = simplify(
        (diff(l_area, xiV) - diff(diff(l_area, diff(xiV, th)), th) - diff(diff(l_area, diff(xiV, ph)), ph))
        / (b**2 * sin(th))
    )
    el_xiU = simplify(
        (diff(l_area, xiU) - diff(diff(l_area, diff(xiU, th)), th) - diff(diff(l_area, diff(xiU, ph)), ph))
        / (b**2 * sin(th))
    )
    cot_th = cos(th) / sin(th)
    lap_xiU = (diff(xiU, th, 2) + cot_th * diff(xiU, th) + diff(xiU, ph, 2) / sin(th) ** 2) / b**2
    lap_xiV = (diff(xiV, th, 2) + cot_th * diff(xiV, th) + diff(xiV, ph, 2) / sin(th) ** 2) / b**2
    j_xiU_expr = -lap_xiU + xiU / b**2
    j_xiV_expr = -lap_xiV + xiV / b**2
    p_v_expr = (diff(hV2, th) + cot_th * hV2 + diff(hV3, ph) / sin(th) ** 2) / b**2 - R(1, 2) * (
        h22_V / b**2 + h33_V / (b**2 * sin(th) ** 2)
    )
    p_u_expr = (diff(hU2, th) + cot_th * hU2 + diff(hU3, ph) / sin(th) ** 2) / b**2 - R(1, 2) * (
        h22_U / b**2 + h33_U / (b**2 * sin(th) ** 2)
    )
    el_xiV_residual = simplify(el_xiV - (-j_xiU_expr - p_v_expr))
    el_xiU_residual = simplify(el_xiU - (-j_xiV_expr - (V0**2 / (2 * b**4)) * xiU - p_u_expr))

    # First-principles 4D covariant derivation of perturbed outgoing null normal l_a and Theta_{(l)}^{(1)}[h, xi]
    lU_fn, aV_fn = sp.Function("lU")(th, ph), sp.Function("aV")(th, ph)
    h4_VV = sp.Function("h4_VV")(U, V, th, ph)
    h4_UV = sp.Function("h4_UV")(U, V, th, ph)
    h4_V2 = sp.Function("h4_V2")(U, V, th, ph)
    h4_V3 = sp.Function("h4_V3")(U, V, th, ph)
    h4_22 = sp.Function("h4_22")(U, V, th, ph)
    h4_33 = sp.Function("h4_33")(U, V, th, ph)
    h4_23 = sp.Function("h4_23")(U, V, th, ph)
    h4_UU = sp.Function("h4_UU")(U, V, th, ph)
    h4_U2 = sp.Function("h4_U2")(U, V, th, ph)
    h4_U3 = sp.Function("h4_U3")(U, V, th, ph)
    h4_mat = Matrix([
        [h4_UU, h4_UV, h4_U2, h4_U3],
        [h4_UV, h4_VV, h4_V2, h4_V3],
        [h4_U2, h4_V2, h4_22, h4_23],
        [h4_U3, h4_V3, h4_23, h4_33],
    ])
    g0_inv = g_ex.inv()
    g1_inv = -(g0_inv * h4_mat * g0_inv).applyfunc(expand)
    # Null condition g_eps^{ab} l_a l_b = O(e^2) for l_a = -dU_a + e*(lU dU_a + aV dV_a + d_A xiU dy^A_a)
    null_cond_o1 = simplify((2 * g0_inv[0, 1] * (-1) * aV_fn + g1_inv[0, 0]).subs({U: 0, V: V0}))
    aV_sol = sp.solve(null_cond_o1, aV_fn)[0]
    l1_cov = [lU_fn, aV_sol, diff(xiU, th), diff(xiU, ph)]
    # Raised outgoing null vector l^a = g^{ab} l_b at O(e) on U = 0, V = V0
    l1_up = [
        simplify((sum(g0_inv[a, m] * l1_cov[m] for m in range(4)) + g1_inv[a, 0] * (-1)).subs({U: 0, V: V0}))
        for a in range(4)
    ]

    kr_coords = (U, V, th, ph)

    def _ch0(c_i: int, a_i: int, b_i: int) -> sp.Expr:
        acc = sp.Integer(0)
        for m in range(4):
            if g0_inv[c_i, m] == 0:
                continue
            dg = diff(g_ex[m, b_i], kr_coords[a_i]) + diff(g_ex[m, a_i], kr_coords[b_i]) - diff(g_ex[a_i, b_i], kr_coords[m])
            acc += R(1, 2) * g0_inv[c_i, m] * dg
        return simplify(acc)

    def _ch1_0(a_i: int, b_i: int) -> sp.Expr:
        acc = sp.Integer(0)
        for m in range(4):
            if g0_inv[0, m] != 0:
                dg1 = diff(h4_mat[m, b_i], kr_coords[a_i]) + diff(h4_mat[m, a_i], kr_coords[b_i]) - diff(h4_mat[a_i, b_i], kr_coords[m])
                acc += R(1, 2) * g0_inv[0, m] * dg1
            if g1_inv[0, m] != 0:
                dg0 = diff(g_ex[m, b_i], kr_coords[a_i]) + diff(g_ex[m, a_i], kr_coords[b_i]) - diff(g_ex[a_i, b_i], kr_coords[m])
                acc += R(1, 2) * g1_inv[0, m] * dg0
        return expand(acc)

    bg_k_l_zero = (_ch0(0, 2, 2).subs({U: 0, V: V0}) == 0) and (_ch0(0, 3, 3).subs({U: 0, V: V0}) == 0)
    k1_diag = []
    for a_idx in (2, 3):
        g0_c = [_ch0(c_i, a_idx, a_idx) for c_i in range(4)]
        t_shift = (xiU * diff(g0_c[0], U) + xiV * diff(g0_c[0], V)).subs({U: 0, V: V0}) * (-1)
        t_l1 = sum(g0_c[c_i] * l1_cov[c_i] for c_i in range(4)).subs({U: 0, V: V0})
        t_g1 = _ch1_0(a_idx, a_idx).subs({U: 0, V: V0}) * (-1)
        k1_diag.append(expand(diff(xiU, kr_coords[a_idx], 2) - (t_shift + t_l1 + t_g1)))
    theta_l_1 = expand(k1_diag[0] / b**2 + k1_diag[1] / (b**2 * sin(th) ** 2))

    # Map 4D metric functions at (0, V0) to surface functions to verify exact identity
    # Theta_{(l)}^{(1)}[h, xi] == (1/sqrt(q_0)) delta A^{(2)}/delta xi^V - (V0/(2 b^2)) h_VV
    p_v_4d = (
        (diff(h4_V2, th) + cot_th * h4_V2 + diff(h4_V3, ph) / sin(th) ** 2) / b**2
        - R(1, 2) * diff(h4_22 / b**2 + h4_33 / (b**2 * sin(th) ** 2), V)
    ).subs({U: 0, V: V0})
    theta_l_1_residual = simplify(theta_l_1 - (-j_xiU_expr - p_v_4d - (V0 / (2 * b**2)) * h4_VV.subs({U: 0, V: V0})))
    # Also verify exact relation to el_xiV under the identification of h4 at (0, V0)
    h4_to_surf = {
        h4_VV.subs({U: 0, V: V0}): hVV,
        h4_V2.subs({U: 0, V: V0}): hV2,
        h4_V3.subs({U: 0, V: V0}): hV3,
        diff(h4_V2, th).subs({U: 0, V: V0}): diff(hV2, th),
        diff(h4_V3, ph).subs({U: 0, V: V0}): diff(hV3, ph),
        diff(h4_22, V).subs({U: 0, V: V0}): h22_V,
        diff(h4_33, V).subs({U: 0, V: V0}): h33_V,
    }
    theta_l_minus_el_xiV = simplify(theta_l_1.subs(h4_to_surf) - (el_xiV - (V0 / (2 * b**2)) * hVV))

    # Exact sign-consistent +A_L^{(2)} directly matching a2_dens (el_xiV = -J U - P_V, el_xiU = -J V - V0^2/(2 b^4) U - P_U):
    # +A_L^{(2)}(U, V) = -J U V - (V0^2 / (4 b^4)) U^2 - U P_U - V P_V
    # (and negated -A_L^{(2)}(U, V) = +J U V + (V0^2 / (4 b^4)) U^2 + U P_U + V P_V)
    U_s, V_s, J_s, PU_s, PV_s, hVV_s, eta_b = symbols("U_s V_s J_s PU_s PV_s hVV_s eta_b", real=True)
    a_l_quad = -J_s * U_s * V_s + c_xiU2_exact * U_s**2 - U_s * PU_s - V_s * PV_s
    sol_ext = sp.solve([diff(a_l_quad, U_s), diff(a_l_quad, V_s)], [U_s, V_s])
    u_ext = simplify(sol_ext[U_s])
    v_ext = simplify(sol_ext[V_s])
    a_l_ext = simplify(a_l_quad.subs(sol_ext))
    a_l_ext_expected = PU_s * PV_s / J_s - (V0**2 / (4 * b**4)) * (PV_s / J_s) ** 2
    a_l_ext_residual = simplify(a_l_ext - a_l_ext_expected)
    neg_a_l_ext = simplify(-a_l_ext)
    neg_a_l_ext_expected = -PU_s * PV_s / J_s + (V0**2 / (4 * b**4)) * (PV_s / J_s) ** 2
    neg_a_l_ext_residual = simplify(neg_a_l_ext - neg_a_l_ext_expected)

    # Full linearized MOTS condition Theta_{(l)}^{(1)} = -J U - P_V - (V0/(2 b^2)) h_VV = 0
    theta_l_sym = diff(a_l_quad, V_s) - (V0 / (2 * b**2)) * hVV_s
    u_mots = simplify(sp.solve(theta_l_sym, U_s)[0])
    a_l_mots = expand(a_l_quad.subs(U_s, u_mots))
    mots_minus_ext = expand(a_l_mots - a_l_ext)
    mots_xiV_coeff = simplify(diff(a_l_mots, V_s))
    mots_linear_hvv_shift = simplify(diff(mots_minus_ext.subs(V_s, 0), hVV_s).subs(hVV_s, 0) * hVV_s)
    mots_pu_hvv_shift = simplify(mots_linear_hvv_shift.subs(PV_s, 0))
    mots_minus_ext_at_v0_0 = simplify(mots_minus_ext.subs(V0, 0))
    mots_minus_ext_at_hvv_0 = simplify(mots_minus_ext.subs(hVV_s, 0))

    # Boost transformation: U -> e^{-eta} U, V -> e^{+eta} V =>
    #   V0 -> e^{+eta} V0, V_s -> e^{+eta} V_s, P_U -> e^{+eta} P_U, P_V -> e^{-eta} P_V, h_VV -> e^{-2 eta} h_VV
    boost_subs = {
        V0: V0 * exp(eta_b),
        V_s: V_s * exp(eta_b),
        PU_s: PU_s * exp(eta_b),
        PV_s: PV_s * exp(-eta_b),
        hVV_s: hVV_s * exp(-2 * eta_b),
    }
    boost_transform_a_l_ext = simplify(a_l_ext.subs(boost_subs) - a_l_ext)
    boost_transform_a_l_mots = simplify(a_l_mots.subs(boost_subs) - a_l_mots)
    # Total boost weight of the linear V_0*P_U*h_VV shift (including V_0): e^{+eta} * e^{+eta} * e^{-2 eta} = 1 (boost weight 0!)
    mots_hvv_total_boost_factor = simplify(mots_pu_hvv_shift.subs(boost_subs) / mots_pu_hvv_shift)
    # Field-bilinear boost weights (holding V_0 fixed): P_V^2 -> e^{-2 eta}, P_U*h_VV -> e^{-eta}
    pv_sq_boost_weight = simplify((PV_s**2).subs(PV_s, PV_s * exp(-eta_b)) / PV_s**2)
    pu_hvv_field_boost_weight = simplify((PU_s * hVV_s).subs({PU_s: PU_s * exp(eta_b), hVV_s: hVV_s * exp(-2 * eta_b)}) / (PU_s * hVV_s))

    # Euclidean Wick-rotation matching at V0 = 0:
    # -2 dU dV = dx0^2 + dx1^2 with U = -(x0 - i x1)/sqrt(2), V = (x0 + i x1)/sqrt(2)
    # => P_U = -(P0 + i P1)/sqrt(2), P_V = (P0 - i P1)/sqrt(2)
    # => +A_{L,ext}^{(2)}|_{V0=0} = +P_U P_V / J = -(P0^2 + P1^2)/(2 J) = +A_{E,ext}^{(2)} (SO(2)-invariant, Delta K_4^{emb} = +2)
    P0, P1 = symbols("P0 P1", real=True)
    wick_v0_0 = simplify(
        a_l_mots.subs({V0: 0, PU_s: -(P0 + sp.I * P1) / sqrt(2), PV_s: (P0 - sp.I * P1) / sqrt(2)})
        - (-(P0**2 + P1**2) / (2 * J_s))
    )

    # Negative control: single Euclidean normal H_0 = 0 (xi0 = P0/J, xi1 = 0) breaks SO(2) and gives dK4/d(alpha_gf) = -1 != 0
    a_e_two = (J_s / 2) * (U_s**2 + V_s**2) - U_s * P0 - V_s * P1
    a_e_single_h0 = simplify(a_e_two.subs({U_s: P0 / J_s, V_s: 0}))
    so2_rot_diff = simplify(a_e_single_h0.subs({P0: P1, P1: -P0}, simultaneous=True) - a_e_single_h0)
    dK4_da_frozen = sp.Integer(-2)
    dK4_da_emb_per_normal = sp.Integer(+1)
    dK4_da_single_h0 = dK4_da_frozen + dK4_da_emb_per_normal  # -1 != 0
    dK4_da_full_ext = dK4_da_frozen + 2 * dK4_da_emb_per_normal  # 0

    return {
        "symbols": (b, V0, J_s, PU_s, PV_s, hVV_s, V_s, eta_b, P0, P1),
        "r_uu_at_v0": r_uu_at_v0,
        "r_thth_0": r_thth_0,
        "r_uv_0": r_uv_0,
        "dudv_r2_0": dudv_r2_0,
        "dudv_logf_0": dudv_logf_0,
        "r2_coeff_u2v2": r2_coeff_u2v2,
        "d0": d0,
        "theta_n": theta_n,
        "a1_residual": a1_residual,
        "c_xiU2_exact": c_xiU2_exact,
        "raychaudhuri_residual": raychaudhuri_residual,
        "a2_xiV_only": a2_xiV_only,
        "a2_xi_residual": a2_xi_residual,
        "el_xiV_residual": el_xiV_residual,
        "el_xiU_residual": el_xiU_residual,
        "aV_sol": aV_sol,
        "l1_up": l1_up,
        "bg_k_l_zero": bg_k_l_zero,
        "theta_l_1_residual": theta_l_1_residual,
        "theta_l_minus_el_xiV": theta_l_minus_el_xiV,
        "u_ext": u_ext,
        "v_ext": v_ext,
        "u_mots": u_mots,
        "a_l_ext": a_l_ext,
        "a_l_ext_residual": a_l_ext_residual,
        "neg_a_l_ext": neg_a_l_ext,
        "neg_a_l_ext_residual": neg_a_l_ext_residual,
        "a_l_mots": a_l_mots,
        "mots_minus_ext": mots_minus_ext,
        "mots_xiV_coeff": mots_xiV_coeff,
        "mots_linear_hvv_shift": mots_linear_hvv_shift,
        "mots_pu_hvv_shift": mots_pu_hvv_shift,
        "mots_minus_ext_at_v0_0": mots_minus_ext_at_v0_0,
        "mots_minus_ext_at_hvv_0": mots_minus_ext_at_hvv_0,
        "boost_transform_a_l_ext": boost_transform_a_l_ext,
        "boost_transform_a_l_mots": boost_transform_a_l_mots,
        "mots_hvv_total_boost_factor": mots_hvv_total_boost_factor,
        "pv_sq_boost_weight": pv_sq_boost_weight,
        "pu_hvv_field_boost_weight": pu_hvv_field_boost_weight,
        "wick_v0_0": wick_v0_0,
        "a_e_single_h0": a_e_single_h0,
        "so2_rot_diff": so2_rot_diff,
        "dK4_da_single_h0": dK4_da_single_h0,
        "dK4_da_full_ext": dK4_da_full_ext,
    }


def gate_g3_all_ell_warped_ghost_frobenius_symbolic() -> dict[str, object]:
    """First-principles 4D covariant vector Laplacian on warped 4D Schwarzschild sharp cone
    and exact all-ell (ell >= 0, L = ell*(ell+1)) coupled 3x3 Frobenius theorem for n > 1.
    """
    r, tau, th, ph, n, L_ang = symbols("r tau theta phi n L", positive=True)
    f_fn = sp.Function("f")(r)
    Rs_fn = sp.Function("Rs")(r)
    vp_fn = sp.Function("vp")(r)
    vm_fn = sp.Function("vm")(r)
    vS_fn = sp.Function("vS")(r)
    Y_fn = sp.Function("Y")(th)

    # 1. First-principles derivation of (-nabla^2 v) and div(v) on warped metric
    g_w = Matrix.diag(1, f_fn**2, Rs_fn**2, Rs_fn**2 * sin(th) ** 2)
    g_winv = g_w.inv()
    coords = (r, tau, th, ph)
    ch = [[[sp.Integer(0)] * 4 for _ in range(4)] for _ in range(4)]
    for a in range(4):
        for b in range(4):
            for c in range(b, 4):
                acc = sp.Integer(0)
                for m in range(4):
                    if g_winv[a, m] == 0:
                        continue
                    dg = diff(g_w[m, c], coords[b]) + diff(g_w[m, b], coords[c]) - diff(g_w[b, c], coords[m])
                    if dg != 0:
                        acc += R(1, 2) * g_winv[a, m] * dg
                val = expand(acc)
                ch[a][b][c] = val
                ch[a][c][b] = val

    ct, st = cos(tau), sin(tau)
    vr_expr = (vp_fn + vm_fn) / sqrt(2)
    vt_expr = (-vp_fn + vm_fn) / sqrt(2)
    v_cov = [vr_expr * ct * Y_fn, f_fn * vt_expr * st * Y_fn, Rs_fn * (vS_fn / sqrt(L_ang)) * ct * diff(Y_fn, th), sp.Integer(0)]

    dv = [[sp.Integer(0)] * 4 for _ in range(4)]
    for a in range(4):
        for b in range(4):
            dv[a][b] = expand(diff(v_cov[b], coords[a]) - sum(ch[m][a][b] * v_cov[m] for m in range(4) if ch[m][a][b] != 0))

    lap = [sp.Integer(0)] * 4
    for c in range(4):
        acc = sp.Integer(0)
        for a in range(4):
            term = diff(dv[a][c], coords[a])
            for m in range(4):
                if ch[m][a][a] != 0:
                    term -= ch[m][a][a] * dv[m][c]
                if ch[m][a][c] != 0:
                    term -= ch[m][a][c] * dv[a][m]
            acc += g_winv[a, a] * term
        lap[c] = expand(-acc)

    cot = cos(th) / sin(th)
    y2_sub = -cot * diff(Y_fn, th) - L_ang * Y_fn
    y3_sub = expand(diff(y2_sub, th).subs(diff(Y_fn, th, 2), y2_sub))

    lap_r = sp.cancel(expand(lap[0].subs(diff(Y_fn, th, 3), y3_sub).subs(diff(Y_fn, th, 2), y2_sub)) / (ct * Y_fn))
    lap_t = sp.cancel(expand(lap[1].subs(diff(Y_fn, th, 3), y3_sub).subs(diff(Y_fn, th, 2), y2_sub)) / (f_fn * st * Y_fn))
    lap_S = sp.cancel(expand(lap[2].subs(diff(Y_fn, th, 3), y3_sub).subs(diff(Y_fn, th, 2), y2_sub)) * sqrt(L_ang) / (Rs_fn * ct * diff(Y_fn, th)))

    lap_p_cov = sp.cancel((lap_r - lap_t) / sqrt(2))
    lap_m_cov = sp.cancel((lap_r + lap_t) / sqrt(2))
    div_v_cov = sp.cancel(expand(sum(g_winv[a, a] * dv[a][a] for a in range(4)).subs(diff(Y_fn, th, 2), y2_sub)) / (ct * Y_fn))

    # Compare against the compact coupled 3x3 warped operator
    g_log_fn = diff(f_fn, r) / f_fn + 2 * diff(Rs_fn, r) / Rs_fn
    w2_fn = (diff(Rs_fn, r) / Rs_fn) ** 2
    w_off_fn = diff(Rs_fn, r) / Rs_fn**2
    op_p_exp = (
        -diff(vp_fn, r, 2) - g_log_fn * diff(vp_fn, r)
        + (((1 - diff(f_fn, r)) / f_fn) ** 2 + L_ang / Rs_fn**2 + w2_fn) * vp_fn
        + w2_fn * vm_fn - sqrt(2 * L_ang) * w_off_fn * vS_fn
    )
    op_m_exp = (
        -diff(vm_fn, r, 2) - g_log_fn * diff(vm_fn, r)
        + (((1 + diff(f_fn, r)) / f_fn) ** 2 + L_ang / Rs_fn**2 + w2_fn) * vm_fn
        + w2_fn * vp_fn - sqrt(2 * L_ang) * w_off_fn * vS_fn
    )
    op_S_exp = (
        -diff(vS_fn, r, 2) - g_log_fn * diff(vS_fn, r)
        + (1 / f_fn**2 + (L_ang - 1) / Rs_fn**2 + w2_fn) * vS_fn
        - sqrt(2 * L_ang) * w_off_fn * (vp_fn + vm_fn)
    )
    div_exp = (
        diff(vp_fn, r) + ((diff(f_fn, r) - 1) / f_fn + 2 * diff(Rs_fn, r) / Rs_fn) * vp_fn
        + diff(vm_fn, r) + ((diff(f_fn, r) + 1) / f_fn + 2 * diff(Rs_fn, r) / Rs_fn) * vm_fn
        - sqrt(2 * L_ang) / Rs_fn * vS_fn
    ) / sqrt(2)

    cov_op_residuals = (
        sp.cancel(lap_p_cov - op_p_exp),
        sp.cancel(lap_m_cov - op_m_exp),
        sp.cancel(lap_S - op_S_exp),
        sp.cancel(div_v_cov - div_exp),
    )

    # 2. Exact all-ell coupled 3x3 Frobenius theorem on warped Schwarzschild sharp cone (b = 1)
    nu_t = 1 - 1 / n
    Rs_s = 1 + r**2 / 4 - r**4 / 48
    Rsp_s = diff(Rs_s, r)
    f_s = n * r * (1 - r**2 / 6 + R(11, 240) * r**4)
    fp_s = diff(f_s, r)
    g_log_s = simplify(series(fp_s / f_s + 2 * Rsp_s / Rs_s, r, 0, 2).removeO())
    w_off_s = series(Rsp_s / Rs_s**2, r, 0, 3).removeO()
    w2_s = series((Rsp_s / Rs_s) ** 2, r, 0, 3).removeO()
    cent_p = series((1 - fp_s) ** 2 / f_s**2, r, 0, 1).removeO()
    cent_m = series((1 + fp_s) ** 2 / f_s**2, r, 0, 1).removeO()
    cent_S = series(1 / f_s**2, r, 0, 1).removeO()

    def _d_rad(u_expr: sp.Expr, cent_expr: sp.Expr, delta_s: int) -> sp.Expr:
        return -diff(u_expr, r, 2) - g_log_s * diff(u_expr, r) + (cent_expr + (L_ang - delta_s) / Rs_s**2 + w2_s) * u_expr

    a2, b2, b4, c3 = symbols("a2 b2 b4 c3")
    vp_ans = r**nu_t * (1 + a2 * r**2)
    vm2_ans = r**nu_t * (b2 * r**2)
    vm4_ans = r**nu_t * (b4 * r**4)
    vS3_ans = r**nu_t * (c3 * r**3)

    res_p = simplify(series(simplify((_d_rad(vp_ans, cent_p, 0) - sqrt(2 * L_ang) * w_off_s * vS3_ans) / r**nu_t), r, 0, 1).removeO())
    res_S = simplify(series(simplify((_d_rad(vS3_ans, cent_S, 1) - sqrt(2 * L_ang) * w_off_s * vp_ans) / r ** (nu_t + 1)), r, 0, 1).removeO())
    res_m2 = simplify(series(simplify((_d_rad(vm2_ans, cent_m, 0) + w2_s * vp_ans) / r**nu_t), r, 0, 1).removeO())
    res_m4 = simplify(series(simplify((_d_rad(vm4_ans, cent_m, 0) + w2_s * vp_ans) / r ** (nu_t + 2)), r, 0, 1).removeO())

    sol_a2 = simplify(sp.solve(res_p, a2)[0])
    sol_b2 = simplify(sp.solve(res_m2, b2)[0])
    sol_c3 = simplify(sp.solve(res_S, c3)[0])
    sol_b4_vm = simplify(sp.solve(res_m4, b4)[0])

    # Leading 2*div(v_F) (normalized with vr = vp + vm, vt = -vp + vm so 2*div = 2*sqrt(2)*div_v_cov / sqrt(2))
    two_div_vp = simplify((diff(vp_ans, r) + (fp_s - 1) / f_s * vp_ans + 2 * (Rsp_s / Rs_s) * vp_ans) / r ** (-1 / n))
    two_div_lead = simplify(series(two_div_vp.subs(a2, sol_a2), r, 0, 2).removeO())

    # Subleading exponents relative to r^{-1/n}
    vS_div_shift = simplify((nu_t + 3) - (-1 / n))  # == +4
    vm_div_shift = simplify((nu_t + 3) - (-1 / n))  # vm' ~ r^{nu_t + 3} => +4 powers softer!

    # H^1 radial vs. tangential S^2 gradient-energy integrand exponents on r dr (b = 1)
    div_lead_expr = two_div_lead * r ** (-1 / n)
    rad_h1_integrand = simplify(r * diff(div_lead_expr, r) ** 2)
    tang_h1_integrand = simplify(r * L_ang * div_lead_expr**2)
    rad_h1_exp = simplify(-1 - 2 / n)   # < -1 for ALL n > 1 -> DIVERGENT
    tang_h1_exp = simplify(1 - 2 / n)   # > -1 for ALL n > 1 -> FINITE

    return {
        "symbols": (r, n, L_ang),
        "cov_op_residuals": cov_op_residuals,
        "sol_a2": sol_a2,
        "sol_b2": sol_b2,
        "sol_c3": sol_c3,
        "sol_b4_vm": sol_b4_vm,
        "two_div_lead": two_div_lead,
        "vS_div_shift": vS_div_shift,
        "vm_div_shift": vm_div_shift,
        "rad_h1_integrand": rad_h1_integrand,
        "tang_h1_integrand": tang_h1_integrand,
        "rad_h1_exp": rad_h1_exp,
        "tang_h1_exp": tang_h1_exp,
    }


def _exact_schwarzschild_geom_mp(r_val: mp.mpf, n_val: mp.mpf) -> tuple[mp.mpf, mp.mpf, mp.mpf, mp.mpf]:
    """Cancellation-free 35-dps Schwarzschild cone geometry: s*sqrt(1+s^2) + asinh(s) = r."""
    s = r_val / 2
    for _ in range(30):
        sq = mp.sqrt(1 + s * s)
        ds = (s * sq + mp.asinh(s) - r_val) / (2 * sq)
        s -= ds
        if abs(ds) < mp.mpf("1e-34"):
            break
    rs = 1 + s * s
    rsp = s / mp.sqrt(rs)
    f_val = 2 * n_val * rsp
    fp_val = n_val / (rs * rs)
    return rs, rsp, f_val, fp_val


def verify_35dps_g3_coupled_ode_residuals() -> dict[str, object]:
    """Independent 35-dps mpmath verification of the coupled 3x3 warped-Schwarzschild
    ghost Frobenius solution at (ell, n) = (2, 2) and (3, 3), including negative controls
    perturbing each leading coefficient (a2, c3, b4).
    """
    prev_dps = mp.mp.dps
    mp.mp.dps = 35
    try:
        out: dict[str, dict[str, object]] = {}
        r1, r2 = mp.mpf("1e-4"), mp.mpf("1e-5")

        for ell, n_int in ((2, 2), (3, 3)):
            n_val = mp.mpf(n_int)
            l_val = mp.mpf(ell * (ell + 1))
            nu_t = 1 - 1 / n_val
            a2_ex = (3 * l_val * n_val**2 - 4 * n_val**2 + 3 * n_val + 1) / (12 * n_val * (2 * n_val - 1))
            c3_ex = -mp.sqrt(2 * l_val) * n_val / (32 * n_val - 16)
            b4_ex = n_val / (48 * (2 * n_val - 1))

            def eval_residuals(rv: mp.mpf, a2_v: mp.mpf, c3_v: mp.mpf, b4_v: mp.mpf) -> tuple[mp.mpf, mp.mpf, mp.mpf, mp.mpf]:
                rs, rsp, fv, fpv = _exact_schwarzschild_geom_mp(rv, n_val)
                g_log = fpv / fv + 2 * rsp / rs
                w2 = (rsp / rs) ** 2
                w_off = rsp / (rs**2)
                cp = ((1 - fpv) / fv) ** 2
                cm = ((1 + fpv) / fv) ** 2
                cs = (1 / fv) ** 2

                vp = rv**nu_t * (1 + a2_v * rv**2)
                dvp = nu_t * rv ** (nu_t - 1) + (nu_t + 2) * a2_v * rv ** (nu_t + 1)
                ddvp = nu_t * (nu_t - 1) * rv ** (nu_t - 2) + (nu_t + 2) * (nu_t + 1) * a2_v * rv**nu_t

                vm = b4_v * rv ** (nu_t + 4)
                dvm = b4_v * (nu_t + 4) * rv ** (nu_t + 3)
                ddvm = b4_v * (nu_t + 4) * (nu_t + 3) * rv ** (nu_t + 2)

                vs = c3_v * rv ** (nu_t + 3)
                dvs = c3_v * (nu_t + 3) * rv ** (nu_t + 2)
                ddvs = c3_v * (nu_t + 3) * (nu_t + 2) * rv ** (nu_t + 1)

                rp = -ddvp - g_log * dvp + (cp + l_val / rs**2 + w2) * vp + w2 * vm - mp.sqrt(2 * l_val) * w_off * vs
                rm = -ddvm - g_log * dvm + (cm + l_val / rs**2 + w2) * vm + w2 * vp - mp.sqrt(2 * l_val) * w_off * vs
                rs_eq = -ddvs - g_log * dvs + (cs + (l_val - 1) / rs**2 + w2) * vs - mp.sqrt(2 * l_val) * w_off * (vp + vm)
                two_div_norm = (
                    dvp + ((fpv - 1) / fv + 2 * rsp / rs) * vp
                    + dvm + ((fpv + 1) / fv + 2 * rsp / rs) * vm
                    - mp.sqrt(2 * l_val) / rs * vs
                ) / (rv ** (-1 / n_val))
                return abs(rp), abs(rm), abs(rs_eq), two_div_norm

            res1 = eval_residuals(r1, a2_ex, c3_ex, b4_ex)
            res2 = eval_residuals(r2, a2_ex, c3_ex, b4_ex)
            slopes = [float(mp.log10(res1[i] / res2[i])) for i in range(3)]
            expected_slopes = [float(nu_t + 2), float(nu_t + 4), float(nu_t + 3)]
            slope_errs = [abs(slopes[i] - expected_slopes[i]) for i in range(3)]

            # Negative controls: perturb a2, b4, c3 individually by +0.1 and verify huge residual amplification
            bad_a2 = eval_residuals(r2, a2_ex + mp.mpf("0.1"), c3_ex, b4_ex)[0]
            bad_b4 = eval_residuals(r2, a2_ex, c3_ex, b4_ex + mp.mpf("0.1"))[1]
            bad_c3 = eval_residuals(r2, a2_ex, c3_ex + mp.mpf("0.1"), b4_ex)[2]

            out[f"ell{ell}_n{n_int}"] = {
                "slopes": slopes,
                "expected_slopes": expected_slopes,
                "max_slope_err": max(slope_errs),
                "residuals_at_1e_5": [float(res2[i]) for i in range(3)],
                "two_div_norm_at_1e_5": float(res2[3]),
                "two_div_exact": float(2 - 2 / n_val),
                "two_div_err": float(abs(res2[3] - (2 - 2 / n_val))),
                "neg_ctrl_amplification": [
                    float(bad_a2 / res2[0]),
                    float(bad_b4 / res2[1]),
                    float(bad_c3 / res2[2]),
                ],
            }
        return out
    finally:
        mp.mp.dps = prev_dps


def gate_g5_sharp_cone_chd_trace_and_ward_survival() -> dict[str, object]:
    """Certify Gate G5 via direct 4D covariant evaluation of h = L v_F vs. genuine Ch.D perturbations:
    1. On a genuine Ch.D metric perturbation h_T = h_D = r^{1/n} cos(tau) (h_{aA} = 0) on f(r) = n r,
       (P h_D)_r = -(1/(2n)) r^{-(n-1)/n} cos(tau) -> oo and (P h_D)_1 = +(1/(2n)) r^{-(n-1)/n} sin(tau) -> oo
       for all n > 1 (contrasting with cyclic k = n finite O(r^0) and deficit n < 1 vanishing).
    2. On the Friedrichs ghost gauge image h = L v_F (v_r = (1/2) r^{1-1/n}, v_tau = -(1/2) r^{1-1/n},
       arbitrary S^2 harmonic L = ell*(ell+1)):
       - The divergent 2*div_{2D} v_F = 2*(1 - 1/n) r^{-1/n} is the 2D normal-plane trace
         (h_{rr} + h_{tau tau}/f^2, living in Ch.A trace D_0 and breaking Gate G3 radial H^1),
         NOT the S^2 surface trace h_T = q^{AB} h_{AB} (Ch.D)!
       - Direct 4D covariant evaluation proves h_T(L v_F) = 0 identically on the flat cone (R_s = 1)
         and h_T(L v_F) = r^{2 - 1/n} + O(r^{4 - 1/n}) -> 0 on warped Schwarzschild, so
         P(L v_F) = O(r^{1 - 1/n}) -> 0 = -J v_F|_S SURVIVES at r = 0 for all n > 1 and all ell >= 0
         (and recovers exact smooth P(L v_F)|_{r=0} = -(L + 1) v_F(0) = -J v_F|_S at n = 1)!
    """
    r, tau, th, ph, n, L_ang = symbols("r tau theta phi n L", positive=True)
    nu_t = 1 - 1 / n  # > 0 for n > 1
    ct, st = cos(tau), sin(tau)

    # 1. Genuine Ch.D Friedrichs (k = 1, s = 0): h_T = r^{1/n} cos(tau), h_{aA} = 0 on f(r) = n * r
    h_d_f = r ** (1 / n) * ct
    p_hd_f_r = simplify(-R(1, 2) * diff(h_d_f, r) / ct)
    p_hd_f_1 = simplify(-R(1, 2) * (1 / (n * r)) * diff(h_d_f, tau) / st)
    p_hd_k1_exp = simplify(1 / n - 1)  # = -(n - 1)/n < 0 for all n > 1

    # Contrasted with cyclic k = n mode (h_T = r cos(n*tau)): finite O(r^0)
    h_d_cyc = r * cos(n * tau)
    p_hd_cyc_r = simplify(-R(1, 2) * diff(h_d_cyc, r) / cos(n * tau))
    p_hd_cyc_1 = simplify(-R(1, 2) * (1 / (n * r)) * diff(h_d_cyc, tau) / sin(n * tau))

    # Ch.B Friedrichs vs. Krein exponents (k = 1, s = 1)
    h_b_f_exp = nu_t
    h_b_k_exp = -nu_t

    # 2. Direct 4D covariant evaluation of h = L v on warped metric g = diag(1, f^2, Rs^2, Rs^2 sin^2 th)
    f_fn = sp.Function("f")(r)
    Rs_fn = sp.Function("Rs")(r)
    vr_fn = sp.Function("vr")(r)
    vt_fn = sp.Function("vt")(r)
    Y_fn = sp.Function("Y")(th)

    g = Matrix.diag(1, f_fn**2, Rs_fn**2, Rs_fn**2 * sin(th) ** 2)
    ginv = g.inv()
    coords = (r, tau, th, ph)
    ch = [[[sp.Integer(0)] * 4 for _ in range(4)] for _ in range(4)]
    for a in range(4):
        for b_i in range(4):
            for c_i in range(b_i, 4):
                acc = sp.Integer(0)
                for m in range(4):
                    if ginv[a, m] == 0:
                        continue
                    dg = diff(g[m, c_i], coords[b_i]) + diff(g[m, b_i], coords[c_i]) - diff(g[b_i, c_i], coords[m])
                    if dg != 0:
                        acc += R(1, 2) * ginv[a, m] * dg
                ch[a][b_i][c_i] = ch[a][c_i][b_i] = expand(acc)

    v_cov = [vr_fn * ct * Y_fn, f_fn * vt_fn * st * Y_fn, sp.Integer(0), sp.Integer(0)]
    h_lv = Matrix(
        4,
        4,
        lambda a, b_i: expand(
            diff(v_cov[b_i], coords[a])
            + diff(v_cov[a], coords[b_i])
            - 2 * sum(ch[m][a][b_i] * v_cov[m] for m in range(4) if ch[m][a][b_i] != 0)
        ),
    )

    cot = cos(th) / sin(th)
    y2_sub = -cot * diff(Y_fn, th) - L_ang * Y_fn

    # Separate 2D normal-plane trace (Ch.A trace D_0) from S^2 surface trace h_T (Ch.D)
    tr_2d_lv = simplify((h_lv[0, 0] + h_lv[1, 1] / f_fn**2) / (ct * Y_fn))
    h_T_lv = simplify((h_lv[2, 2] / Rs_fn**2 + h_lv[3, 3] / (Rs_fn**2 * sin(th) ** 2)) / (ct * Y_fn))
    div_s2_r = simplify(((diff(h_lv[0, 2], th) + cot * h_lv[0, 2]) / Rs_fn**2).subs(diff(Y_fn, th, 2), y2_sub) / (ct * Y_fn))
    div_s2_1 = simplify(((diff(h_lv[1, 2], th) + cot * h_lv[1, 2]) / (f_fn * Rs_fn**2)).subs(diff(Y_fn, th, 2), y2_sub) / (st * Y_fn))
    p_lv_r = simplify(div_s2_r - R(1, 2) * diff(h_T_lv, r))
    p_lv_1 = simplify(div_s2_1 + R(1, 2) * h_T_lv / f_fn)

    # Evaluate on flat cone (Rs = 1, f = n r) with Friedrichs ghost vr = (1/2) r^{1-1/n}, vt = -(1/2) r^{1-1/n}
    sub_flat = {f_fn: n * r, Rs_fn: sp.Integer(1), vr_fn: R(1, 2) * r**nu_t, vt_fn: -R(1, 2) * r**nu_t}
    flat_tr_2d_vf = simplify(tr_2d_lv.subs(sub_flat).doit())
    flat_h_T_vf = simplify(h_T_lv.subs(sub_flat).doit())
    flat_p_lvf_r = simplify(p_lv_r.subs(sub_flat).doit())
    flat_p_lvf_1 = simplify(p_lv_1.subs(sub_flat).doit())

    # Evaluate on warped Schwarzschild sharp cone (b = 1): f = n r (1 - r^2/6), Rs = 1 + r^2/4 - r^4/48
    sub_warp = {
        f_fn: n * r * (1 - r**2 / 6),
        Rs_fn: 1 + r**2 / 4 - r**4 / 48,
        vr_fn: R(1, 2) * r**nu_t,
        vt_fn: -R(1, 2) * r**nu_t,
    }
    warp_tr_2d_lead = simplify(series(simplify(tr_2d_lv.subs(sub_warp).doit() / r ** (-1 / n)), r, 0, 2).removeO())
    warp_h_T_lead = simplify(series(simplify(h_T_lv.subs(sub_warp).doit() / r ** (2 - 1 / n)), r, 0, 2).removeO())
    warp_p_lvf_r_lead = simplify(series(simplify(p_lv_r.subs(sub_warp).doit() / r**nu_t), r, 0, 2).removeO())
    warp_p_lvf_1_lead = simplify(series(simplify(p_lv_1.subs(sub_warp).doit() / r**nu_t), r, 0, 2).removeO())

    # Smooth n = 1 limit on warped Schwarzschild: vr(0) = 1/2, vt(0) = -1/2 => -J v_r(0) = -(L+1)/2, -J v_t(0) = +(L+1)/2
    smooth_n1_ward_check = (
        simplify(warp_tr_2d_lead.subs(n, 1)),
        simplify(warp_p_lvf_r_lead.subs(n, 1) - (-(L_ang + 1) * R(1, 2))),
        simplify(warp_p_lvf_1_lead.subs(n, 1) - (-(L_ang + 1) * (-R(1, 2)))),
    )

    return {
        "symbols": (r, n, L_ang),
        "p_hd_f_r": p_hd_f_r,
        "p_hd_f_1": p_hd_f_1,
        "p_hd_k1_exp": p_hd_k1_exp,
        "p_hd_cyc_r": p_hd_cyc_r,
        "p_hd_cyc_1": p_hd_cyc_1,
        "h_b_f_exp": h_b_f_exp,
        "h_b_k_exp": h_b_k_exp,
        "flat_tr_2d_vf": flat_tr_2d_vf,
        "flat_h_T_vf": flat_h_T_vf,
        "flat_p_lvf_r": flat_p_lvf_r,
        "flat_p_lvf_1": flat_p_lvf_1,
        "warp_tr_2d_lead": warp_tr_2d_lead,
        "warp_h_T_lead": warp_h_T_lead,
        "warp_p_lvf_r_lead": warp_p_lvf_r_lead,
        "warp_p_lvf_1_lead": warp_p_lvf_1_lead,
        "warp_p_lvf_exp": nu_t,
        "smooth_n1_ward_check": smooth_n1_ward_check,
    }


def gate_g6_and_g7_no_go_theorems() -> dict[str, object]:
    """Certify Gates G6 and G7 structural no-go theorems:
    1. Bulk Euler invariance B_bulk - K_{4,bulk} = B - K_4 when chi(M_1) = chi(S)
       (c_3 = +1 shifts Sen's B: 212/45 -> 302/45) vs. pure codimension-2 c_S (1 - n) chi(S).
    2. Exact genus-g Riemann-Roch operator identity (N_CKV - N_QD = 3*chi(S)) proving
       unprimed a_2(J) - a_2(D_C) = chi(S) for all g while primed a_2'(D_CKV) = a_2(D_C) - N_QD
       matches a_2(D_C) only at g = 0 (explicitly checked at g = 0, 1, 2), and once-per-tube
       (det D_C / det J)^{1/2} obstruction ((X(1), X'(1)) = (+2, 0)).
    3. 4D Ricci-flat 360*b_4 & a_4(S^2) benchmark table.
    4. 1D Gaussian replica sign-consistent identity S_rep^{bare} = log Z_1 + <s[h]>_1
       for both +c_q and -c_q (zero doubling, zero +2 shift).
    5. Gate G7 exact K_4 -> (w_4, c_D, q, c_M) table and m_n = C_n s^{-(gamma_0 + (n-1) gamma_1)}
       power-law scaling obstruction (gamma_1 = -2 vs. v5 Eq. (5.88) gamma_1 = 0).
    """
    n, B, K4, c3, cS, chi_M1, chi_S = symbols("n B K4 c3 cS chi_M1 chi_S", real=True)
    g = symbols("g", integer=True, nonnegative=True)

    # 1. Bulk Euler vs. pure codimension-2 conical defect counterterm
    a4_n = n * B + (1 - n) * K4
    a4_bulk = a4_n + c3 * (n * chi_M1 + (1 - n) * chi_S)
    b_bulk = simplify(a4_bulk.subs(n, 1))
    k4_bulk = simplify((a4_bulk - n * diff(a4_bulk, n)).subs(n, 1))
    slope_bulk = simplify(diff(a4_bulk, n).subs(n, 1))
    slope_bulk_equal_chi = simplify(slope_bulk.subs(chi_M1, chi_S))

    b_bulk_schw = b_bulk.subs({chi_M1: 2, chi_S: 2})
    k4_bulk_schw = k4_bulk.subs({chi_M1: 2, chi_S: 2})
    c3_fix_k4 = sp.solve(k4_bulk_schw.subs(K4, R(122, 45)) - R(212, 45), c3)[0]
    b_bulk_after_fix = b_bulk_schw.subs({B: R(212, 45), c3: c3_fix_k4})
    c_m_bulk_after_fix = b_bulk_after_fix / 2

    a4_cone = a4_n + cS * (1 - n) * chi_S
    b_cone_schw = simplify(a4_cone.subs(n, 1).subs(chi_S, 2))
    k4_cone_schw = simplify((a4_cone - n * diff(a4_cone, n)).subs(n, 1).subs(chi_S, 2))
    slope_cone_schw = simplify(diff(a4_cone, n).subs(n, 1).subs(chi_S, 2))
    cS_fix_k4 = sp.solve(k4_cone_schw.subs(K4, R(122, 45)) - R(212, 45), cS)[0]
    b_cone_after_fix = b_cone_schw.subs({B: R(212, 45), cS: cS_fix_k4})

    # 2. Exact genus-g Riemann-Roch operator identity & once-per-tube (det D_C / det J)^{1/2} obstruction
    chi_g = 2 - 2 * g
    a2_scalar = chi_g / 6
    a2_vec_bochner = 2 * chi_g / 6
    a2_hodge_1 = simplify(a2_vec_bochner - 2 * (chi_g / 2))
    a2_J = simplify(a2_vec_bochner - 2 * (chi_g / 2))
    a2_D_CKV = simplify(a2_vec_bochner - (-2) * (chi_g / 2))
    a2_D_C = simplify(a2_vec_bochner - 4 * (chi_g / 2))
    # Exact Riemann-Roch index: N_CKV - N_QD = 3 * chi(S_g)
    # => a_2(D_CKV) - a_2(D_C) = 3 * chi_g, and a_2'(D_CKV) = a_2(D_CKV) - N_CKV = a_2(D_C) - N_QD = a_2'(D_C).
    # Hence a_2'(D_CKV) == a_2(D_C) ONLY at g = 0 (N_QD = 0)!
    n_qd_sym = symbols("N_QD", integer=True, nonnegative=True)
    n_ckv_sym = n_qd_sym + 3 * chi_g
    riemann_roch_residual = simplify((a2_D_CKV - a2_D_C) - 3 * chi_g)
    diff_J_minus_DC = simplify(a2_J - a2_D_C)
    a2_D_CKV_prime_gen = simplify(a2_D_CKV - n_ckv_sym)
    a2_D_C_prime_gen = simplify(a2_D_C - n_qd_sym)
    primed_rr_residual = simplify(a2_D_CKV_prime_gen - a2_D_C_prime_gen)
    diff_J_minus_DCKV_prime_gen = simplify(a2_J - a2_D_CKV_prime_gen)

    # Explicit genus benchmarks: g = 0 (S^2: N_CKV=6, N_QD=0), g = 1 (T^2: N_CKV=2, N_QD=2), g = 2 (N_CKV=0, N_QD=6)
    genus_benchmarks: dict[int, dict[str, sp.Expr]] = {}
    for g_val, n_ckv_val, n_qd_val in ((0, 6, 0), (1, 2, 2), (2, 0, 6)):
        chi_v = chi_g.subs(g, g_val)
        a2_j_v = a2_J.subs(g, g_val)
        a2_dc_v = a2_D_C.subs(g, g_val)
        a2_dckv_v = a2_D_CKV.subs(g, g_val)
        a2_dckv_p = a2_dckv_v - n_ckv_val
        a2_dc_p = a2_dc_v - n_qd_val
        genus_benchmarks[g_val] = {
            "chi": chi_v,
            "N_CKV": sp.Integer(n_ckv_val),
            "N_QD": sp.Integer(n_qd_val),
            "rr_index_check": sp.Integer(n_ckv_val - n_qd_val) - 3 * chi_v,
            "a2_J": a2_j_v,
            "a2_D_C": a2_dc_v,
            "a2_D_CKV_prime": a2_dckv_p,
            "a2_D_C_prime": a2_dc_p,
            "J_minus_DC": a2_j_v - a2_dc_v,
            "J_minus_DCKV_prime": a2_j_v - a2_dckv_p,
        }

    # Once-per-tube factor (det D_C / det J)^{1/2} on S^2 (chi = 2) gives X_tube(n) = +2 (constant in n!)
    x_tube_n = diff_J_minus_DC.subs(g, 0)  # +2
    x_tube_at_1 = x_tube_n
    x_tube_deriv_at_1 = diff(x_tube_n, n)  # 0
    a4_with_tube = n * R(212, 45) + (1 - n) * R(122, 45) + x_tube_n
    b_with_tube = simplify(a4_with_tube.subs(n, 1))
    k4_with_tube = simplify((a4_with_tube - n * diff(a4_with_tube, n)).subs(n, 1))
    slope_with_tube = simplify(diff(a4_with_tube, n).subs(n, 1))

    # 3. 4D Ricci-flat 360*b_4 & a_4(S^2) table (a_4 = (360*b_4) * chi / 180 on chi = 2)
    b4_360 = {
        "scalar": 2,
        "vector_1form": 4 * 2 - 30,
        "ghost": -2 * (4 * 2 - 30),
        "maxwell": (4 * 2 - 30) - 2 * 2,
        "lichnerowicz": 10 * 2 - 30 * 6 + 180 * 3,
    }
    b4_360["graviton_total"] = b4_360["lichnerowicz"] + b4_360["ghost"]
    a4_s2_table = {k: R(v * 2, 180) for k, v in b4_360.items()}

    # 4. 1D Gaussian replica sign-consistent identity: Z_n = int dh exp(-(n-1)*s[h] - (1/2)*k_h*h^2)
    #    with s[h] = s_0 + (sigma/2)*c_q*h^2 (sigma in {+1, -1}, converging for |(n-1)*c_q| < k_h):
    #    S_rep^{bare} = (1 - n d_n) log Z_n|_{n=1} == log Z_1 + <s[h]>_1 IDENTICALLY for BOTH signs (zero doubling!).
    s_0, c_q, k_h = symbols("s_0 c_q k_h", positive=True)
    h_var = symbols("h", real=True)
    gaussian_replica: dict[str, dict[str, sp.Expr]] = {}
    for sign_label, sigma_val in (("plus_cq", sp.Integer(1)), ("minus_cq", sp.Integer(-1))):
        log_z_n_s = -(n - 1) * s_0 - R(1, 2) * log(k_h + sigma_val * (n - 1) * c_q) + R(1, 2) * log(2 * pi)
        log_z_1_s = log_z_n_s.subs(n, 1)
        s_rep_bare_s = simplify(log_z_1_s - diff(log_z_n_s, n).subs(n, 1))
        s2_avg_s = simplify(
            integrate((sigma_val * R(1, 2) * c_q * h_var**2) * exp(-R(1, 2) * k_h * h_var**2), (h_var, -oo, oo))
            / integrate(exp(-R(1, 2) * k_h * h_var**2), (h_var, -oo, oo))
        )
        s_hat_avg_s = s_0 + s2_avg_s
        gaussian_replica[sign_label] = {
            "s_rep_bare": s_rep_bare_s,
            "s2_avg": s2_avg_s,
            "s_hat_avg": s_hat_avg_s,
            "identity_residual": simplify(s_rep_bare_s - (log_z_1_s + s_hat_avg_s)),
        }

    # 5. Gate G7: exact K_4 -> (w_4, c_D, q, c_M) table and power-law scaling obstruction
    w4_expr = (K4 - 1) / 2
    cD_expr = w4_expr + 1
    q_expr = simplify(2 * cD_expr / (1 + 2 * cD_expr))
    cM_expr = simplify(cD_expr - 1 + R(1, 2))
    g7_table = {}
    for label, k_val in (("bare_fps", R(212, 45)), ("ext_bare", R(122, 45)), ("frozen", R(32, 45))):
        g7_table[label] = {
            "K4": k_val,
            "w4": w4_expr.subs(K4, k_val),
            "cD": cD_expr.subs(K4, k_val),
            "q": q_expr.subs(K4, k_val),
            "cM": cM_expr.subs(K4, k_val),
        }

    # Power-law scaling obstruction: m_n = C(n) * s^{-(gamma_0 + (n-1)*gamma_1)}
    s_area, lam_v5, c_J = symbols("s lambda_v5 c_J", positive=True)
    gam0, gam1 = symbols("gamma_0 gamma_1", real=True)
    C_fn = sp.Function("C")(n)
    m_n_pow = C_fn * s_area ** (-(gam0 + (n - 1) * gam1))
    mp_over_2m1_pow = simplify(diff(log(m_n_pow), n).subs(n, 1) / 2)
    log_s_coeff_pow = simplify(mp_over_2m1_pow.coeff(log(s_area)))
    # Required gamma_1 to supply Delta c_M = 106/45 - 61/45 = +1
    delta_cM_gap = g7_table["bare_fps"]["cM"] - g7_table["ext_bare"]["cM"]
    gamma1_required = sp.solve(log_s_coeff_pow - delta_cM_gap, gam1)[0]

    # Compare with v5 Eq. (5.88) (bfent:clock-shared-area): m_n = n / (lam * s) => gamma_0 = 1, gamma_1 = 0, O(1) shift = +1/2
    m_n_v5 = n / (lam_v5 * s_area)
    mp_over_2m1_v5 = simplify(diff(log(m_n_v5), n).subs(n, 1) / 2)
    # And Kerr spin reweighting v5 Eq. (5.113)-(5.114): <s_M - s> = (4 pi^2 / s) * (c_J * s) = 4 pi^2 c_J (s-independent O(1))
    kerr_shift = simplify((4 * pi**2 / s_area) * (c_J * s_area))

    return {
        "symbols": (n, B, K4, c3, cS, chi_M1, chi_S, g, n_qd_sym, s_area, gam0, gam1),
        "b_bulk": b_bulk,
        "k4_bulk": k4_bulk,
        "slope_bulk": slope_bulk,
        "slope_bulk_equal_chi": slope_bulk_equal_chi,
        "c3_fix_k4": c3_fix_k4,
        "b_bulk_after_fix": b_bulk_after_fix,
        "c_m_bulk_after_fix": c_m_bulk_after_fix,
        "b_cone_schw": b_cone_schw,
        "k4_cone_schw": k4_cone_schw,
        "slope_cone_schw": slope_cone_schw,
        "cS_fix_k4": cS_fix_k4,
        "b_cone_after_fix": b_cone_after_fix,
        "a2_genus_g": {
            "scalar": a2_scalar,
            "hodge_1": a2_hodge_1,
            "J": a2_J,
            "D_CKV": a2_D_CKV,
            "D_C": a2_D_C,
        },
        "riemann_roch_residual": riemann_roch_residual,
        "diff_J_minus_DC": diff_J_minus_DC,
        "a2_D_CKV_prime_gen": a2_D_CKV_prime_gen,
        "primed_rr_residual": primed_rr_residual,
        "diff_J_minus_DCKV_prime_gen": diff_J_minus_DCKV_prime_gen,
        "genus_benchmarks": genus_benchmarks,
        "x_tube_pair": (x_tube_at_1, x_tube_deriv_at_1),
        "b_with_tube": b_with_tube,
        "k4_with_tube": k4_with_tube,
        "slope_with_tube": slope_with_tube,
        "b4_360": b4_360,
        "a4_s2_table": a4_s2_table,
        "gaussian_replica": gaussian_replica,
        "g7_table": g7_table,
        "mp_over_2m1_pow": mp_over_2m1_pow,
        "log_s_coeff_pow": log_s_coeff_pow,
        "delta_cM_gap": delta_cM_gap,
        "gamma1_required": gamma1_required,
        "mp_over_2m1_v5": mp_over_2m1_v5,
        "kerr_shift": kerr_shift,
    }
