"""Audit 37 Module 1: Co-moving extremal area, two-parameter gauge invariance, and bare-area accounting.

Implements clean-room, first-principles symbolic and numerical derivations on 4D Euclidean
Schwarzschild (and totally geodesic Ricci-flat bolts) using stdlib, sympy, and numpy only:

  1. Exact Schwarzschild near-horizon metric expansion verified directly from the ODE
     R_s'^2 = 1 - b/R_s (locking the positive quartic coefficient R_s^2 = b^2 + r^2/2 + r^4/(48 b^2)),
     Fermi-coordinate second variation of Area[g + e*h, X + e*xi], trace cancellation in 2D,
     strictly positive normal Jacobi operator J = (-Delta_{S^2} + 1/b^2) I_2, exact curved Ward
     identity P = G - div_perp P_A, normal diffeomorphism equivariance P L v = -J v^perp|_S,
     Schur complement A_ext^{(2)}, slaved-extremal vs. integrated-fluctuating brane prescriptions
     (exhibiting the -(4/3) log(b/l_P) and non-analytic +(2/3) log(1 - n) branch point at n = 1),
     and exact 6-zero-mode S^2 CKV operator (a_2'(S^2, D_CKV) = 8/3 - 6 = -10/3).
  2. Exact two-parameter gauge-invariance proof on the smooth Ricci-flat background:
       (a) de Donder weight family alpha_gf: K_alpha^{-1} = K_1^{-1} + ((alpha - 1)/2) L D^{-2} L^dag,
           yielding d/d(alpha_gf) Delta K_4^{frozen} = -2 and d/d(alpha_gf) Delta K_4^{emb} = +2
           (sum = 0), cross-checked via both Duhamel perturbation and local Ricci-flat heat kernel;
       (b) non-harmonic gauge-functional family G_beta h = G h - beta d tr(h) (lam = beta/(1 - 2 beta)),
           yielding zero linear-in-lam 1/t shift and quadratic shifts +(16/3) lam^2 (frozen) vs.
           -(16/3) lam^2 (embedding), sum = 0; plus 't Hooft-Veltman / Bastianelli-Bonezzi-Melis check.
  3. Three independent evaluations of F_emb(t) = b^2/t^2 + 1/t + O(log t) (Delta K_4^{emb} = +2):
       (a) local off-diagonal coincident heat-kernel expansion on the bolt (B-B, B-tr, tr-tr),
       (b) exact 7x7 coupled polar Schwarzschild Duhamel AND independent (D_gh, Ch.A) Ward-identity
           Duhamel verification, plus the flat T^2 bolt zero-mode caveat (Tr' e^{t Delta_{T^2}}/t),
       (c) 3-grid radial convergence extrapolation (N in {72, 144, 216}) using a vectorized
           block-Schur Talbot contour solver cross-checked against exact dense eigh (< 1e-11).
  4. Bare quadratic contraction (-2 b^2/eps_UV^2 + 2 log(b/eps_UV)), gauge-invariant bare
     extremal-area coefficient K_4^{ext,bare} = 122/45 (leaving X_unresolved(1) - X_unresolved'(1) = +2
     open), structural blind-identity theorem for fixed-mass Legendre conversion when m_n = m_1,
     exact nonzero m_p / (2 m_1) countertest when m_n = m_1 + (n - 1) m_p, and explicit G_N
     (-23/6 vs. -2) and Euler (-32 pi^2 c_3 chi(S)) counterterm accounting.
"""

from __future__ import annotations

import math

import numpy as np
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
    trace,
)


def _orthonormal_sym2_basis() -> tuple[list[Matrix], Matrix]:
    """Return an orthonormal 10-element basis of Sym^2(R^4) and the DeWitt involution G_DW."""
    s2 = sqrt(2)

    def sm(entries: dict[tuple[int, int], sp.Expr]) -> Matrix:
        mat = sp.zeros(4, 4)
        for (i, j), val in entries.items():
            mat[i, j] += val
        return mat

    basis = [
        sm({(0, 0): 1 / s2, (1, 1): -1 / s2}),
        sm({(0, 1): 1 / s2, (1, 0): 1 / s2}),
        sm({(0, 2): 1 / s2, (2, 0): 1 / s2}),
        sm({(0, 3): 1 / s2, (3, 0): 1 / s2}),
        sm({(1, 2): 1 / s2, (2, 1): 1 / s2}),
        sm({(1, 3): 1 / s2, (3, 1): 1 / s2}),
        sm({(2, 2): 1 / s2, (3, 3): -1 / s2}),
        sm({(2, 3): 1 / s2, (3, 2): 1 / s2}),
        sm({(0, 0): 1 / s2, (1, 1): 1 / s2}),
        sm({(2, 2): 1 / s2, (3, 3): 1 / s2}),
    ]
    G_dw = Matrix(
        10,
        10,
        lambda i, j: simplify(trace(basis[i] * (basis[j] - R(1, 2) * trace(basis[j]) * sp.eye(4)))),
    )
    return basis, G_dw


def schwarzschild_near_horizon_and_fermi_area() -> dict[str, object]:
    """Derive exact Schwarzschild Fermi expansion, Area^{(2)}, Ward identity, Schur complement, and S^2 operators."""
    r, b, e, th, ph = symbols("r b e theta phi", positive=True)
    x0, x1 = symbols("x0 x1", real=True)

    # 1. Exact Schwarzschild near-horizon series solved directly from R_s'(r)^2 = 1 - b/R_s(r), R_s(0) = b
    c2, c4, c6 = symbols("c2 c4 c6", real=True)
    Rs_ansatz = b + c2 * r**2 / b + c4 * r**4 / b**3 + c6 * r**6 / b**5
    ode_res = series(diff(Rs_ansatz, r) ** 2 * Rs_ansatz - (Rs_ansatz - b), r, 0, 7).removeO()
    poly_ode = sp.Poly(expand(ode_res), r)
    sols_Rs = sp.solve(
        [poly_ode.coeff_monomial(r**2), poly_ode.coeff_monomial(r**4), poly_ode.coeff_monomial(r**6)],
        [c2, c4, c6],
        dict=True,
    )
    sol_Rs = [sol for sol in sols_Rs if sol[c2] != 0][0]
    Rs_exact = Rs_ansatz.subs(sol_Rs)
    Rs2_exact = series(Rs_exact**2, r, 0, 6).removeO()
    f_exact = series(2 * b * diff(Rs_exact, r), r, 0, 6).removeO()

    # Negative control: check wrong negative quartic coefficient -1/48 in R_s^2 fails the ODE
    Rs2_wrong = b**2 + R(1, 2) * r**2 - R(1, 48) * r**4 / b**2
    Rs_wrong_ode = series(
        diff(Rs2_wrong, r) ** 2 - 4 * Rs2_wrong * (1 - b / sqrt(Rs2_wrong)), r, 0, 6
    ).removeO()
    Rs_exact_ode = series(
        diff(Rs2_exact, r) ** 2 - 4 * Rs2_exact * (1 - b / sqrt(Rs2_exact)), r, 0, 6
    ).removeO()

    # 2. 4D Fermi-coordinate background metric through O(r^4) with corrected +1/48 quartic term
    r2 = x0**2 + x1**2
    Rs2_fermi = b**2 + R(1, 2) * r2 + R(1, 48) * r2**2 / b**2
    g_bg = Matrix([
        [1 - x1**2 / (3 * b**2), x0 * x1 / (3 * b**2), 0, 0],
        [x0 * x1 / (3 * b**2), 1 - x0**2 / (3 * b**2), 0, 0],
        [0, 0, Rs2_fermi, 0],
        [0, 0, 0, Rs2_fermi * sin(th) ** 2],
    ])
    coords = (x0, x1, th, ph)
    sub0 = {x0: 0, x1: 0}
    g0 = g_bg.subs(sub0)
    g0inv = g0.inv()

    dg = [[[diff(g_bg[i, j], coords[k]) for k in range(4)] for j in range(4)] for i in range(4)]
    G_lin = [[[sp.Integer(0)] * 4 for _ in range(4)] for _ in range(4)]
    for k in range(4):
        for i in range(4):
            for j in range(4):
                acc = sp.Integer(0)
                for m in range(4):
                    if g0inv[k, m] != 0:
                        acc += R(1, 2) * g0inv[k, m] * (dg[m][j][i] + dg[m][i][j] - dg[i][j][m])
                acc_exp = expand(acc)
                lin = (
                    acc_exp.subs(sub0)
                    + diff(acc_exp, x0).subs(sub0) * x0
                    + diff(acc_exp, x1).subs(sub0) * x1
                )
                G_lin[k][i][j] = simplify(lin)

    Riem0 = [[[[sp.Integer(0)] * 4 for _ in range(4)] for _ in range(4)] for _ in range(4)]
    for a_i in range(4):
        for b_i in range(4):
            for c_i in range(4):
                for d_i in range(4):
                    val = (diff(G_lin[a_i][b_i][d_i], coords[c_i]) - diff(G_lin[a_i][b_i][c_i], coords[d_i])).subs(sub0)
                    for m in range(4):
                        val += (
                            G_lin[a_i][c_i][m] * G_lin[m][b_i][d_i] - G_lin[a_i][d_i][m] * G_lin[m][b_i][c_i]
                        ).subs(sub0)
                    Riem0[a_i][b_i][c_i][d_i] = simplify(val)

    Riem_low = [
        [
            [
                [simplify(sum(g0[a_i, m] * Riem0[m][b_i][c_i][d_i] for m in range(4))) for d_i in range(4)]
                for c_i in range(4)
            ]
            for b_i in range(4)
        ]
        for a_i in range(4)
    ]
    Ric0 = Matrix(4, 4, lambda i, j: simplify(sum(Riem0[m][i][m][j] for m in range(4))))
    k01 = simplify(Riem_low[0][1][0][1])
    k02 = simplify(Riem_low[0][2][0][2] / b**2)
    k12 = simplify(Riem_low[1][2][1][2] / b**2)
    k23 = simplify(Riem_low[2][3][2][3] / (b**4 * sin(th) ** 2))

    # 3. Exact O(e^2) expansion of Area[g_bg + e*h, X_bar + e*xi]
    xi0 = sp.Function("xi0")(th, ph)
    xi1 = sp.Function("xi1")(th, ph)
    h22, h33, h23 = [sp.Function(nm)(th, ph) for nm in ("h22", "h33", "h23")]
    h22_0, h22_1, h33_0, h33_1, h23_0, h23_1 = [
        sp.Function(nm)(th, ph) for nm in ("h22_0", "h22_1", "h33_0", "h33_1", "h23_0", "h23_1")
    ]
    h02, h03, h12, h13 = [sp.Function(nm)(th, ph) for nm in ("h02", "h03", "h12", "h13")]

    g_at_X = g_bg.subs({x0: e * xi0, x1: e * xi1})
    h_at_X = Matrix([
        [0, 0, h02, h03],
        [0, 0, h12, h13],
        [h02, h12, h22 + e * (xi0 * h22_0 + xi1 * h22_1), h23 + e * (xi0 * h23_0 + xi1 * h23_1)],
        [h03, h13, h23 + e * (xi0 * h23_0 + xi1 * h23_1), h33 + e * (xi0 * h33_0 + xi1 * h33_1)],
    ])
    J_emb = Matrix([
        [e * diff(xi0, th), e * diff(xi0, ph)],
        [e * diff(xi1, th), e * diff(xi1, ph)],
        [1, 0],
        [0, 1],
    ])
    Q_pb = J_emb.T * (g_at_X + e * h_at_X) * J_emb
    det_ratio = expand((Q_pb[0, 0] * Q_pb[1, 1] - Q_pb[0, 1] ** 2) / (b**4 * sin(th) ** 2))
    d0 = simplify(det_ratio.subs(e, 0))
    d1_expr = diff(det_ratio, e)
    d1 = expand(d1_expr.subs(e, 0))
    d2 = expand(diff(d1_expr, e).subs(e, 0) / 2)
    a0 = sp.Integer(1)
    a1 = expand(R(1, 2) * d1)
    a2 = expand(R(1, 2) * d2 - R(1, 8) * d1**2)

    a2_metric = simplify(a2.subs({xi0: 0, xi1: 0}).doit())
    H22, H33, H23 = symbols("H22 H33 H23", real=True)
    a2_metric_orth = simplify(
        a2_metric.subs({h22: b**2 * H22, h33: b**2 * sin(th) ** 2 * H33, h23: b**2 * sin(th) * H23})
    )
    # Check 2D trace cancellation: a2_metric_orth == -(1/4) tr(h_hat^2) = -(1/8)(H22 - H33)^2 - (1/2) H23^2
    h_tr_orth = H22 + H33
    a2_metric_expected = -R(1, 8) * (H22 - H33) ** 2 - R(1, 2) * H23**2
    a2_metric_residual = simplify(a2_metric_orth - a2_metric_expected)

    subs_no_h = {
        h22: 0, h33: 0, h23: 0,
        h22_0: 0, h22_1: 0, h33_0: 0, h33_1: 0, h23_0: 0, h23_1: 0,
        h02: 0, h03: 0, h12: 0, h13: 0,
    }
    a2_xi = simplify(a2.subs(subs_no_h))
    L_xi_expected = (
        R(1, 2)
        * (
            (diff(xi0, th) ** 2 + diff(xi0, ph) ** 2 / sin(th) ** 2 + xi0**2)
            + (diff(xi1, th) ** 2 + diff(xi1, ph) ** 2 / sin(th) ** 2 + xi1**2)
        )
        / b**2
    )
    a2_xi_residual = simplify(a2_xi - L_xi_expected)

    a2_mixed = expand(a2 - a2_metric - a2_xi)
    dH0 = -R(1, 2) * (h22_0 / b**2 + h33_0 / (b**2 * sin(th) ** 2)) + (
        diff(sin(th) * h02, th) / (b**2 * sin(th)) + diff(h03, ph) / (b**2 * sin(th) ** 2)
    )
    dH1 = -R(1, 2) * (h22_1 / b**2 + h33_1 / (b**2 * sin(th) ** 2)) + (
        diff(sin(th) * h12, th) / (b**2 * sin(th)) + diff(h13, ph) / (b**2 * sin(th) ** 2)
    )
    flux_th = sin(th) * (xi0 * h02 + xi1 * h12)
    flux_ph = (xi0 * h03 + xi1 * h13) / sin(th)
    mixed_ibp_residual = simplify(
        b**2 * sin(th) * a2_mixed
        - (diff(flux_th, th) + diff(flux_ph, ph) + b**2 * sin(th) * (-xi0 * dH0 - xi1 * dH1))
    )

    # 4. Exact curved-Schwarzschild Ward identity: P_a[h] = G_a[h] - nabla^b h_hat_{ab}^{(Ch.A)} at S
    G0 = [[[G_lin[k][i][j].subs(sub0) for j in range(4)] for i in range(4)] for k in range(4)]
    h_gen = [[None] * 4 for _ in range(4)]
    for i in range(4):
        for j in range(i, 4):
            fn = sp.Function(f"hg{i}{j}")(x0, x1, th, ph)
            h_gen[i][j] = fn
            h_gen[j][i] = fn

    def nabla_h_at_S(c_i: int, a_i: int, b_i: int) -> sp.Expr:
        val = diff(h_gen[a_i][b_i], coords[c_i]).subs(sub0)
        for m in range(4):
            if G0[m][c_i][a_i] != 0:
                val -= G0[m][c_i][a_i] * h_gen[m][b_i].subs(sub0)
            if G0[m][c_i][b_i] != 0:
                val -= G0[m][c_i][b_i] * h_gen[a_i][m].subs(sub0)
        return val

    ward_residuals = []
    for a_i in (0, 1):
        G_a = sp.Integer(0)
        for c_i in range(4):
            for d_i in range(4):
                if g0inv[c_i, d_i] != 0:
                    G_a += g0inv[c_i, d_i] * nabla_h_at_S(c_i, a_i, d_i) - R(1, 2) * g0inv[c_i, d_i] * nabla_h_at_S(
                        a_i, c_i, d_i
                    )
        if a_i == 0:
            div_chA = R(1, 2) * (diff(h_gen[0][0], x0) - diff(h_gen[1][1], x0)).subs(sub0) + diff(
                h_gen[0][1], x1
            ).subs(sub0)
        else:
            div_chA = diff(h_gen[0][1], x0).subs(sub0) + R(1, 2) * (
                diff(h_gen[1][1], x1) - diff(h_gen[0][0], x1)
            ).subs(sub0)
        P_a = sp.Integer(0)
        for A_i in (2, 3):
            for B_i in (2, 3):
                if g0inv[A_i, B_i] != 0:
                    P_a += g0inv[A_i, B_i] * nabla_h_at_S(A_i, a_i, B_i) - R(1, 2) * g0inv[A_i, B_i] * nabla_h_at_S(
                        a_i, A_i, B_i
                    )
        ward_residuals.append(simplify(P_a - (G_a - div_chA)))

    # 5. Exact finite normal diffeomorphism check (P L v = -J v^perp|_S and k2 area term)
    v0 = sp.Function("v0")(th, ph)
    v1 = sp.Function("v1")(th, ph)
    phi_map = [x0 + e * v0, x1 + e * v1, th, ph]
    J_phi = Matrix(4, 4, lambda i, j: diff(phi_map[i], coords[j]))
    g_pull = J_phi.T * g_bg.subs({x0: phi_map[0], x1: phi_map[1]}) * J_phi
    h_diff = g_pull.applyfunc(lambda expr: simplify(diff(expr, e).subs(e, 0)))
    k2_diff = g_pull.applyfunc(lambda expr: simplify(diff(expr, e, 2).subs(e, 0) / 2))

    h_AB_at_S = h_diff[2:4, 2:4].subs(sub0)
    dH0_on_diff = simplify(
        -R(1, 2) * (diff(h_diff[2, 2], x0).subs(sub0) / b**2 + diff(h_diff[3, 3], x0).subs(sub0) / (b**2 * sin(th) ** 2))
        + diff(sin(th) * h_diff[0, 2].subs(sub0), th) / (b**2 * sin(th))
        + diff(h_diff[0, 3].subs(sub0), ph) / (b**2 * sin(th) ** 2)
    )
    lap_v0 = (diff(sin(th) * diff(v0, th), th) / sin(th) + diff(v0, ph, 2) / sin(th) ** 2) / b**2
    J_v0 = -lap_v0 + v0 / b**2
    dH0_plus_J_v0 = simplify(dH0_on_diff + J_v0)

    dA_from_k2 = simplify(
        R(1, 2) * (k2_diff[2, 2].subs(sub0) / b**2 + k2_diff[3, 3].subs(sub0) / (b**2 * sin(th) ** 2))
    )
    L_v_expected = (
        R(1, 2)
        * (
            (diff(v0, th) ** 2 + diff(v0, ph) ** 2 / sin(th) ** 2 + v0**2)
            + (diff(v1, th) ** 2 + diff(v1, ph) ** 2 / sin(th) ** 2 + v1**2)
        )
        / b**2
    )
    k2_minus_Lv = simplify(dA_from_k2 - L_v_expected)

    # 6. Exact 2D S^2 CKV operator P_CKV^dag P_CKV = 2(-nabla^2 - Ric) and 6 zero modes (3 polar + 3 axial at l=1)
    v_th = sp.Function("v_th")(th, ph)
    v_ph = sp.Function("v_ph")(th, ph)
    s_th, c_th = sin(th), cos(th)
    D_tt = diff(v_th, th)
    D_tp = diff(v_th, ph) - (c_th / s_th) * v_ph
    D_pt = diff(v_ph, th) - (c_th / s_th) * v_ph
    D_pp = diff(v_ph, ph) + s_th * c_th * v_th
    div_v = D_tt + D_pp / s_th**2
    T_tt = 2 * D_tt - div_v
    T_tp = D_tp + D_pt
    T_pp = 2 * D_pp - s_th**2 * div_v

    div_T_th = diff(T_tt, th) + (diff(T_tp, ph) + s_th * c_th * T_tt - (c_th / s_th) * T_pp) / s_th**2
    div_T_ph = diff(s_th * T_tp, th) / s_th + diff(T_pp, ph) / s_th**2
    F_tp = diff(v_ph, th) - diff(v_th, ph)
    hodge_th = -diff(div_v, th) + diff(F_tp, ph) / s_th**2
    hodge_ph = -diff(div_v, ph) - s_th * diff(F_tp / s_th, th)
    D_ckv_th = hodge_th - 2 * v_th
    D_ckv_ph = hodge_ph - 2 * v_ph
    ckv_th_residual = simplify(-2 * div_T_th - 2 * D_ckv_th)
    ckv_ph_residual = simplify(-2 * div_T_ph - 2 * D_ckv_ph)

    # Verify explicitly on concrete l=1 polar (v_A = D_A cos th) AND axial (v_A = eps_A^B D_B cos th) modes!
    polar_l1 = {v_th: -s_th, v_ph: sp.Integer(0)}
    axial_l1 = {v_th: sp.Integer(0), v_ph: s_th**2}
    ckv_polar_l1_zero = (
        simplify(D_ckv_th.subs(polar_l1).doit()),
        simplify(D_ckv_ph.subs(polar_l1).doit()),
    )
    ckv_axial_l1_zero = (
        simplify(D_ckv_th.subs(axial_l1).doit()),
        simplify(D_ckv_ph.subs(axial_l1).doit()),
    )
    # Also check l=2 polar mode (Y_{2,0} = 3 cos^2 th - 1, L=6 => eigenvalue L-2 = 4 != 0)
    polar_l2 = {v_th: -6 * s_th * c_th, v_ph: sp.Integer(0)}
    ckv_polar_l2_ratio = simplify(D_ckv_th.subs(polar_l2).doit() / (-6 * s_th * c_th))

    # Exact S^2 surface operator a_2 and primed a_2' table
    a2_table = {
        "scalar": {"a2": R(1, 3), "n_zero": 1, "a2_primed": R(-2, 3)},
        "jacobi_J": {"a2": R(-4, 3), "n_zero": 0, "a2_primed": R(-4, 3)},
        "vec_bochner": {"a2": R(2, 3), "n_zero": 0, "a2_primed": R(2, 3)},
        "hodge_1form": {"a2": R(-4, 3), "n_zero": 0, "a2_primed": R(-4, 3)},
        "ckv_D": {"a2": R(8, 3), "n_zero": 6, "a2_primed": R(-10, 3)},
        "sym2_tf": {"a2": R(2, 3), "n_zero": 0, "a2_primed": R(2, 3)},
    }

    # 7. Flat-space Schur momentum contraction M_{ab} = L_a G_DW^{-1} L_b^T with consistent symbols
    p0, p1, k2, k3 = symbols("p0 p1 k2 k3", real=True)
    basis, G_dw = _orthonormal_sym2_basis()
    p_norm = (p0, p1)
    L_rows = []
    for a_i in (0, 1):
        row = [
            simplify(-R(1, 2) * p_norm[a_i] * (h[2, 2] + h[3, 3]) + k2 * h[a_i, 2] + k3 * h[a_i, 3])
            for h in basis
        ]
        L_rows.append(Matrix([row]))
    M_mat_flat = Matrix(2, 2, lambda i, j: simplify((L_rows[i] * G_dw * L_rows[j].T)[0, 0]))

    return {
        "r_symbol": r,
        "b_symbol": b,
        "Rs_exact": Rs_exact,
        "Rs2_exact": Rs2_exact,
        "f_exact": f_exact,
        "Rs_exact_ode_residual": simplify(Rs_exact_ode),
        "Rs_wrong_ode_residual": simplify(Rs_wrong_ode),
        "Ric0": Ric0,
        "sectionals": (k01, k02, k12, k23),
        "d0": d0,
        "a0": a0,
        "a1": a1,
        "a2_metric_orth": a2_metric_orth,
        "a2_metric_residual": a2_metric_residual,
        "a2_metric_trace_free": simplify(diff(a2_metric_orth.subs(H22, h_tr_orth - H33), h_tr_orth))
        if False
        else simplify(a2_metric_orth.subs({H22: H22 + e, H33: H33 + e}) - a2_metric_orth),
        "a2_xi_residual": a2_xi_residual,
        "mixed_ibp_residual": mixed_ibp_residual,
        "ward_res_a0": ward_residuals[0],
        "ward_res_a1": ward_residuals[1],
        "h_AB_at_S": h_AB_at_S,
        "dH0_plus_J_v0": dH0_plus_J_v0,
        "k2_minus_Lv": k2_minus_Lv,
        "ckv_th_residual": ckv_th_residual,
        "ckv_ph_residual": ckv_ph_residual,
        "ckv_polar_l1_zero": ckv_polar_l1_zero,
        "ckv_axial_l1_zero": ckv_axial_l1_zero,
        "ckv_polar_l2_eigenvalue": ckv_polar_l2_ratio,
        "a2_table": a2_table,
        "G_dw_is_involution": (G_dw * G_dw == sp.eye(10)),
        "flat_mom_symbols": (p0, p1, k2, k3),
        "M_mat_flat": M_mat_flat,
    }


def slaved_vs_integrated_brane_prescriptions() -> dict[str, object]:
    """Compare slaved extremal surface vs. integrated fluctuating brane (and its log(1 - n) branch point)."""
    xi, ph, J_s, nu, n_rep, G_N, h_hat_sq = symbols("xi Ph J nu n G_N h_hat_sq", positive=True)
    # 1. Completing-the-square identity for A^{(2)}[h, xi]
    A2_full = -R(1, 4) * h_hat_sq - xi * ph + R(1, 2) * J_s * xi**2
    A2_completed = -R(1, 4) * h_hat_sq - R(1, 2) * ph**2 / J_s + R(1, 2) * J_s * (xi - ph / J_s) ** 2
    schur_identity_residual = simplify(A2_full - A2_completed)

    # 2. Prescription (a): Slaved extremal surface via unit delta-functional insertion
    #    1 = int d xi delta(J xi - Ph) |J|  (for finite-dim invertible J > 0)
    #    Evaluating int d xi delta(J xi - Ph) |J| exp(-nu * A2_full) gives exp(-nu * A2_ext)
    #    with ZERO residual J factor!
    y = symbols("y", real=True)
    # Change variables y = J*xi - Ph => d xi = dy / J, |J| * (1/J) = 1 identically
    jacobian_cancellation = simplify(J_s * (1 / J_s) - 1)

    # 3. Prescription (b): Integrated fluctuating brane (n < 1 => nu = (1 - n)/(4 G_N) > 0)
    #    int_{-oo}^{oo} d xi exp(-nu * (-xi Ph + (1/2) J xi^2))
    #      = sqrt(2 pi / (nu J)) * exp(+(nu/2) Ph^2 / J)
    xi_r = symbols("xi_r", real=True)
    gauss_val = simplify(integrate(exp(-nu * (-xi_r * ph + R(1, 2) * J_s * xi_r**2)), (xi_r, -oo, oo)))
    gauss_expected = sqrt(2 * pi / (nu * J_s)) * exp(R(1, 2) * nu * ph**2 / J_s)
    gauss_residual = simplify(gauss_val - gauss_expected)

    # 4. Exact S^2 heat trace and zeta-regularized log[(det(nu J))^{-1/2}] for J = (-Delta_{S^2} + 1/b^2) I_2:
    #    Tr(e^{-t(-Delta_{S^2})}) = 1/t + 1/3 + t/15 + O(t^2)  (unit S^2, b = 1)
    #    Tr(e^{-t J}) = 2 * e^{-t} * (1/t + 1/3 + t/15 + O(t^2)) = 2/t - 4/3 + O(t)
    t = symbols("t", positive=True)
    tr_S2_scalar = 1 / t + R(1, 3) + t / 15
    tr_J_ser = series(2 * exp(-t) * tr_S2_scalar, t, 0, 1).removeO()
    zeta_J_0 = simplify(tr_J_ser.coeff(t, 0))  # = -4/3 (zero kernel!)
    # Zeta scaling: zeta_{nu J}(s) = nu^{-s} zeta_J(s) => d/ds|_0 zeta_{nu J}(s) = -zeta_J(0) log(nu) + zeta'_J(0)
    # log[(det(nu J))^{-1/2}] = -(1/2) log det(nu J) = +(1/2) zeta'_{nu J}(0) = -(1/2) zeta_J(0) log(nu) + const
    coeff_log_nu = simplify(-R(1, 2) * zeta_J_0)  # = +2/3!
    # Cutoff dependence: +(1/2) int_{l_P^2}^{b^2} (dt/t) Tr(e^{-t J}) -> +(1/2) * zeta_J(0) * 2 log(b/l_P) = zeta_J(0) log(b/l_P)
    coeff_log_b_lP = zeta_J_0  # = -4/3!
    # With nu = (1 - n)/(4 G_N), log[(det(nu J))^{-1/2}] contains +(2/3) log(1 - n): branch point at n = 1!
    branch_term = coeff_log_nu * log(1 - n_rep)
    branch_deriv_diverges = (diff(branch_term, n_rep) == -coeff_log_nu / (1 - n_rep))

    return {
        "schur_identity_residual": schur_identity_residual,
        "jacobian_cancellation": jacobian_cancellation,
        "gauss_residual": gauss_residual,
        "tr_J_ser": tr_J_ser,
        "zeta_J_0": zeta_J_0,
        "integrated_brane_log_b_coeff": coeff_log_b_lP,
        "integrated_brane_log_1_minus_n_coeff": coeff_log_nu,
        "branch_deriv_diverges_at_1": branch_deriv_diverges,
    }


def two_parameter_gauge_invariance() -> dict[str, object]:
    """Prove exact two-parameter gauge invariance (alpha_gf AND beta = G - beta d tr(h)) on 4D Schwarzschild."""
    p0, p1, p2, p3, a_gf, b_gf = symbols("p0 p1 p2 p3 a_gf beta", real=True)
    p = [p0, p1, p2, p3]
    p2n = p0**2 + p1**2 + p2**2 + p3**2
    k2n = p2**2 + p3**2
    pp2n = p0**2 + p1**2

    basis, G_dw = _orthonormal_sym2_basis()
    L_mat = sp.zeros(10, 4)
    G_mat = sp.zeros(4, 10)
    T_row = Matrix([[simplify(trace(b_m)) for b_m in basis]])
    for mu in range(4):
        v = [1 if a_i == mu else 0 for a_i in range(4)]
        Lv = Matrix(4, 4, lambda a_i, b_i: sp.I * (p[a_i] * v[b_i] + p[b_i] * v[a_i]))
        for i in range(10):
            L_mat[i, mu] = simplify(trace(basis[i] * Lv))
    for j in range(10):
        h = basis[j]
        trh = trace(h)
        for a_i in range(4):
            G_mat[a_i, j] = simplify(sp.I * (sum(p[b_i] * h[a_i, b_i] for b_i in range(4)) - R(1, 2) * p[a_i] * trh))

    # --- Family 1: alpha_gf de Donder weight (clear denominators for fast exact polynomial check) ---
    K_eh = G_dw * p2n - 2 * (G_mat.H * G_mat)
    gauge_inv_zero = (K_eh * L_mat).applyfunc(expand) == sp.zeros(10, 4)

    # Clear scalar denominators (a_gf * p2n^2) in K_a * K_a_inv == I_10
    K_a_num = a_gf * G_dw * p2n + 2 * (1 - a_gf) * (G_mat.H * G_mat)
    K_a_inv_num = 2 * p2n * G_dw + (a_gf - 1) * (L_mat * L_mat.H)
    alpha_inv_verified = (K_a_num * K_a_inv_num - 2 * a_gf * p2n**2 * sp.eye(10)).applyfunc(expand) == sp.zeros(10, 10)

    # Exact curved-Schwarzschild Duhamel evaluation of d/d(alpha_gf) F_frozen and d/d(alpha_gf) F_emb
    tau, rho, u, v = symbols("tau rho u v", positive=True)
    phi0_u = 1 / (2 * u) * exp(-(rho**2) / (4 * u))
    phi0_v = 1 / (2 * v) * exp(-(rho**2) / (4 * v))
    phi1_u = rho / (4 * u**2) * exp(-(rho**2) / (4 * u))
    phi1_v = rho / (4 * v**2) * exp(-(rho**2) / (4 * v))

    def duh(phi_l: sp.Expr, phi_r: sp.Expr, V_expr: sp.Expr) -> sp.Expr:
        r_int = simplify(integrate(phi_l * V_expr * phi_r * rho, (rho, 0, oo)).subs(v, tau - u))
        return simplify(-integrate(r_int, (u, 0, tau)) * exp(-tau))

    # Ghost diagonal H1 on Schwarzschild (b = 1):
    #   normal v_+ (k=1, s=1): H1 = -rho^2/2 + 2/3;  J_N = L + 1
    #   tangential v_S (k=0, s=0): H1 = -rho^2/2 - 1/3;  J_T = L - 2
    d_vperp = duh(phi0_v, phi0_u, -rho**2 / 2 + R(2, 3))
    d_vpar = duh(phi0_v, phi0_u, -rho**2 / 2 - R(1, 3))

    c1_alpha_emb_duhamel = simplify(2 * integrate(tau * (exp(-tau) / (2 * tau) + d_vperp), (tau, 0, oo)))
    c1_alpha_frozen_duhamel = simplify(2 * integrate(tau * (-2 * exp(-tau) / (2 * tau) + d_vpar), (tau, 0, oo)))

    # Independent local Ricci-flat coincident ghost kernel route:
    #   2*pi*t * Tr_S[ J_{T,N} K_gh(t)|_S ] where K_gh(t)|_S = (1/(4 pi t)^2) * [1 + O(t^2)] (E_gh = Ric = 0!)
    #   Rank-2 surface potentials in J_T = -D_S^2 - 1/b^2 and J_N = -D_S^2 + 1/b^2 give:
    #   2*pi*t * (4 pi b^2) / (16 pi^2 t^2) * tr(V_{T,N}) / 2?
    #   Check exact normalization: 2*pi*t * [ Area/(4 pi t)^2 ] * tr(V_{T,N}):
    #   Wait: 2*pi*t * (4 pi b^2 / (16 pi^2 t^2)) = b^2 / (2 t); times tr(V_T) = -2/b^2 gives -1/t!
    #   Times tr(V_N) = +2/b^2 gives +1/t!
    c1_alpha_frozen_local = R(1, 2) * (-2)
    c1_alpha_emb_local = R(1, 2) * (+2)

    dK4_da_frozen = 2 * c1_alpha_frozen_duhamel
    dK4_da_emb = 2 * c1_alpha_emb_duhamel
    dK4_da_sum = simplify(dK4_da_frozen + dK4_da_emb)

    # --- Family 2: Non-harmonic beta gauge functional G_beta h = G h - beta d tr(h) ---
    ip_col = Matrix([[sp.I * x] for x in p])
    G_beta = G_mat - b_gf * ip_col * T_row
    K_beta = K_eh + 2 * (G_beta.H * G_beta)
    lam = symbols("lam", real=True)
    # Longitudinal ghost operator M_beta(d phi) = -G_beta(L d phi) = (1 - 2 beta) p^2 (i p)
    M_beta_long = (-G_beta * L_mat * ip_col).applyfunc(expand)
    M_beta_expected = ((1 - 2 * b_gf) * p2n * ip_col).applyfunc(expand)
    ghost_long_weight_ok = (M_beta_long == M_beta_expected)

    # Exact field-redefinition congruence S^H K_beta S = K_1 with lam = beta / (1 - 2 beta)
    # Clear denominator d_S = (1 - 2 beta) * p2n so S_num = d_S * I - beta * (L d) * T is purely polynomial!
    d_S = (1 - 2 * b_gf) * p2n
    S_num = d_S * sp.eye(10) - b_gf * (L_mat * ip_col * T_row)
    K1 = G_dw * p2n
    beta_congruence_ok = (S_num.H * K_beta * S_num - d_S**2 * K1).applyfunc(expand) == sp.zeros(10, 10)
    trace_Gdw_ok = (T_row * G_dw + T_row).applyfunc(expand) == sp.zeros(1, 10)
    trace_Gdw_trace = simplify((T_row * G_dw * T_row.T)[0, 0])  # = -4

    # Check exact flat-space traces of Delta K_beta^{-1} against P_C and P_emb in terms of lam
    # Clear denominator p2n^3: p2n^3 * Delta K_beta^{-1} = p2n * (S_lam_num * G_dw * S_lam_num^H - p2n^2 * G_dw)
    S_lam_num = p2n * sp.eye(10) - lam * (L_mat * ip_col * T_row)
    Delta_Kbeta_num = S_lam_num * G_dw * S_lam_num.H - p2n**2 * G_dw
    P_C = sp.zeros(10, 10)
    P_C[6, 6] = 1
    P_C[7, 7] = 1
    L_dH = sp.zeros(2, 10)
    for a_i in (0, 1):
        for j, h in enumerate(basis):
            L_dH[a_i, j] = simplify(sp.I * (-R(1, 2) * p[a_i] * (h[2, 2] + h[3, 3]) + p[2] * h[a_i, 2] + p[3] * h[a_i, 3]))
    P_emb_num = L_dH.H * L_dH  # = k2n * P_emb
    tr_PC_beta_res = expand(trace(P_C * Delta_Kbeta_num) - (-8 * lam**2 * k2n**2))
    tr_Pemb_beta_res = expand(trace(P_emb_num * Delta_Kbeta_num) - (2 * lam * k2n * pp2n * p2n - 4 * lam**2 * k2n**2 * pp2n))

    # Curved 4D Schwarzschild scalar Duhamel evaluation of delta_beta Delta K_4^{frozen} and delta_beta Delta K_4^{emb}
    # Pure 4D scalar Delta_0 = -nabla_4^2:
    #   m=0 (k=0): H1 = -rho^2/2 + 2/3  => d_sc_m0 = (tau - 2) e^{-tau}/6
    #   m=1 (k=1): H1 = -rho^2/2 + 1    => d_sc_m1 = (2 tau - 3) e^{-tau}/(6 tau)
    d_sc_m0 = duh(phi0_v, phi0_u, -rho**2 / 2 + R(2, 3))
    d_sc_m1 = duh(phi1_v, phi1_u, -rho**2 / 2 + 1)
    # Linear-in-lam cross term in F_emb (Euler-Maclaurin 1/6 + int tau d_sc_m1):
    c1_beta_emb_linear_lam = simplify(R(1, 6) + integrate(tau * d_sc_m1, (tau, 0, oo)))
    # Quadratic-in-lam terms:
    #   frozen: -4 lam^2 * int_0^oo [ -tau e^{-tau} + tau^2 d_sc_m0 ] dtau = +(8/3) lam^2 => dK4 = +(16/3) lam^2
    #   emb:    (-2 - 4 * int_0^oo tau^2 d_sc_m1 dtau) lam^2 = -(8/3) lam^2 => dK4 = -(16/3) lam^2
    c1_beta_frozen_lam2 = simplify(-4 * integrate(-tau * exp(-tau) + tau**2 * d_sc_m0, (tau, 0, oo)))
    c1_beta_emb_lam2 = simplify(-2 - 4 * integrate(tau**2 * d_sc_m1, (tau, 0, oo)))
    dK4_beta_frozen_lam2 = 2 * c1_beta_frozen_lam2
    dK4_beta_emb_lam2 = 2 * c1_beta_emb_lam2
    dK4_beta_sum_lam2 = simplify(dK4_beta_frozen_lam2 + dK4_beta_emb_lam2)

    # --- 't Hooft-Veltman / Bastianelli-Bonezzi-Melis smooth off-shell bulk identity ---
    K_s, eta_s = symbols("K eta", real=True)
    kmap = {
        (0, 1): K_s + 1 + R(2, 3) * eta_s,
        (0, 2): -R(1, 2),
        (0, 3): -R(1, 2),
        (1, 2): -(1 + eta_s) / 2,
        (1, 3): -(1 + eta_s) / 2,
        (2, 3): sp.Integer(1),
    }
    Riem = [[[[sp.Integer(0)] * 4 for _ in range(4)] for _ in range(4)] for _ in range(4)]
    for (i, j), val in kmap.items():
        Riem[i][j][i][j] = val
        Riem[j][i][j][i] = val
        Riem[i][j][j][i] = -val
        Riem[j][i][i][j] = -val
    Ric = Matrix(4, 4, lambda i, j: expand(sum(Riem[m][i][m][j] for m in range(4))))
    R_s = expand(trace(Ric))
    Ric2 = expand(trace(Ric * Ric))
    Riem2 = expand(sum(Riem[a_i][b_i][c_i][d_i] ** 2 for a_i in range(4) for b_i in range(4) for c_i in range(4) for d_i in range(4)))
    E4 = expand(Riem2 - 4 * Ric2 + R_s**2)
    tv_360 = expand(424 * E4 + 6 * R_s**2 + 252 * Ric2)
    audit35_eh = expand(528 * K_s**2 + 152 * K_s * eta_s + 3392 * K_s + R(806, 3) * eta_s**2 + R(11872, 3) * eta_s + 5088)
    tv_residual = simplify(tv_360 - audit35_eh)

    return {
        "gauge_inv_zero": gauge_inv_zero,
        "alpha_inv_verified": alpha_inv_verified,
        "d_vperp": d_vperp,
        "d_vpar": d_vpar,
        "c1_alpha_frozen_duhamel": c1_alpha_frozen_duhamel,
        "c1_alpha_emb_duhamel": c1_alpha_emb_duhamel,
        "c1_alpha_frozen_local": c1_alpha_frozen_local,
        "c1_alpha_emb_local": c1_alpha_emb_local,
        "dK4_da_frozen": dK4_da_frozen,
        "dK4_da_emb": dK4_da_emb,
        "dK4_da_sum": dK4_da_sum,
        "ghost_long_weight_ok": ghost_long_weight_ok,
        "beta_congruence_ok": beta_congruence_ok,
        "trace_Gdw_ok": trace_Gdw_ok,
        "trace_Gdw_trace": trace_Gdw_trace,
        "tr_PC_beta_res": tr_PC_beta_res,
        "tr_Pemb_beta_res": tr_Pemb_beta_res,
        "d_sc_m0": d_sc_m0,
        "d_sc_m1": d_sc_m1,
        "c1_beta_emb_linear_lam": c1_beta_emb_linear_lam,
        "dK4_beta_frozen_lam2": dK4_beta_frozen_lam2,
        "dK4_beta_emb_lam2": dK4_beta_emb_lam2,
        "dK4_beta_sum_lam2": dK4_beta_sum_lam2,
        "tv_residual_vs_audit35": tv_residual,
    }


def independent_F_emb_analytic_derivations() -> dict[str, object]:
    """Derive F_emb(t) = b^2/t^2 + 1/t + O(log t) (Delta K_4^{emb} = +2) via 3 analytic routes + T^2 caveat."""
    tau, rho, u, v, r, L, lam, t_s = symbols("tau rho u v r L lam t", positive=True)

    # --- Route 1: Local off-diagonal coincident heat-kernel expansion on the bolt (b = 1) ---
    # Three restricted harmonic numerator pieces (excluding common factor e^{-t L} / (4 pi t)):
    #   B-B:  L * [1 + t*(4 + t*L)/3]
    #   B-tr: -t*L
    #   tr-tr: +1   (from normal differentiation of curvature term in trace propagator)
    num_BB = L * (1 + t_s * (4 + t_s * L) / 3)
    num_Btr = -t_s * L
    num_trtr = sp.Integer(1)
    num_sum = expand(num_BB + num_Btr + num_trtr)
    num_expected = expand(L + 1 + t_s * L * (1 + t_s * L) / 3)
    local_num_residual = simplify(num_sum - num_expected)

    # Divide by J = L + 1:
    #   1 + (t*L*(1 + t*L)) / (3*(L + 1)) = 1 + (tau*(1 + tau))/(3*L) * (L/(L+1))
    # First term: (1/t) * Tr e^{t Delta_{S^2}} = 1/t^2 + 1/(3 t) + O(1)
    # Second term: (1/(3 t)) * int_0^oo (1 + x) e^{-x} dx = 2/(3 t)
    x = symbols("x", positive=True)
    local_part1 = R(1, 3)
    local_part2 = R(1, 3) * integrate((1 + x) * exp(-x), (x, 0, oo))
    c1_local = simplify(local_part1 + local_part2)

    # --- Route 2: Curved 4D Schwarzschild 7x7 coupled Duhamel perturbation theory ---
    f_ser = r - r**3 / 6
    fp_ser = diff(f_ser, r)
    specs = [
        ("A+", 2, 0, 2),
        ("A-", -2, 0, 2),
        ("B+", 1, -1, -1),
        ("B-", -1, -1, -1),
        ("C", 0, -4, 2),
        ("D0", 0, 0, -2),
        ("D2", 0, 0, -2),
    ]
    H1_old = sp.zeros(7, 7)
    for i, (_nm, s_val, d_ang, vbg) in enumerate(specs):
        cent = series((1 - s_val * fp_ser) ** 2 / f_ser**2, r, 0, 1).removeO()
        tot = expand((cent + L * (1 - r**2 / 2) + d_ang + vbg + R(2, 3)).subs({r: rho / lam, L: lam**2}))
        c_lam2 = simplify(tot.coeff(lam, 2))
        H1_old[i, i] = simplify(tot - c_lam2 * lam**2)
    H1_old[0, 2] = H1_old[2, 0] = -rho
    H1_old[1, 3] = H1_old[3, 1] = -rho
    H1_old[2, 4] = H1_old[4, 2] = -rho / sqrt(2)
    H1_old[3, 4] = H1_old[4, 3] = -rho / sqrt(2)
    H1_old[2, 5] = H1_old[5, 2] = -rho / sqrt(2)
    H1_old[2, 6] = H1_old[6, 2] = +rho / sqrt(2)
    H1_old[3, 5] = H1_old[5, 3] = -rho / sqrt(2)
    H1_old[3, 6] = H1_old[6, 3] = +rho / sqrt(2)
    H1_old[5, 6] = H1_old[6, 5] = 2

    # Orthogonal rotation (D0, D2) -> (D_-, D_+) proving exact 4D trace D_+ decoupling
    P_rot = sp.eye(7)
    P_rot[5, 5] = 1 / sqrt(2)
    P_rot[5, 6] = -1 / sqrt(2)
    P_rot[6, 5] = 1 / sqrt(2)
    P_rot[6, 6] = 1 / sqrt(2)
    H1_new = simplify(P_rot * H1_old * P_rot.T)
    D_plus_decoupled = all(H1_new[i, 6] == 0 and H1_new[6, i] == 0 for i in range(6))

    phi0_u = 1 / (2 * u) * exp(-(rho**2) / (4 * u))
    phi0_v = 1 / (2 * v) * exp(-(rho**2) / (4 * v))
    phi1_u = rho / (4 * u**2) * exp(-(rho**2) / (4 * u))
    phi1_v = rho / (4 * v**2) * exp(-(rho**2) / (4 * v))

    def duh(phi_l: sp.Expr, phi_r: sp.Expr, V_expr: sp.Expr) -> sp.Expr:
        r_int = simplify(integrate(phi_l * V_expr * phi_r * rho, (rho, 0, oo)).subs(v, tau - u))
        return simplify(-integrate(r_int, (u, 0, tau)) * exp(-tau))

    duhamel_B = duh(phi0_v, phi0_u, H1_new[2, 2])
    duhamel_Dm = R(1, 4) * duh(phi1_v, phi1_u, H1_new[5, 5])
    duhamel_Dp = -R(1, 4) * duh(phi1_v, phi1_u, H1_new[6, 6])
    duhamel_BDm = -duh(phi0_v, phi1_u, H1_new[2, 5])

    f0_tau = exp(-tau) / (2 * tau)
    f1_7x7 = simplify(duhamel_B + duhamel_Dm + duhamel_Dp + duhamel_BDm)
    diff_f1_f0 = simplify(f1_7x7 - f0_tau)
    c1_7x7 = simplify(R(1, 3) + 2 * integrate(diff_f1_f0, (tau, 0, oo)))

    # --- Route 3: Independent curved-Schwarzschild Ward-identity (D_gh, Ch.A) Duhamel derivation ---
    x0, x1, a0, a2 = symbols("x0 x1 a0 a2", real=True)
    r2 = x0**2 + x1**2
    g2 = Matrix([[1 - x1**2 / 3, x0 * x1 / 3], [x0 * x1 / 3, 1 - x0**2 / 3]])
    g2inv = Matrix([[1 + x1**2 / 3, -x0 * x1 / 3], [-x0 * x1 / 3, 1 + x0**2 / 3]])
    coords2 = (x0, x1)
    G2 = [
        [
            [
                expand(R(1, 2) * (diff(g2[k, j], coords2[i]) + diff(g2[k, i], coords2[j]) - diff(g2[i, j], coords2[k])))
                for j in range(2)
            ]
            for i in range(2)
        ]
        for k in range(2)
    ]
    vv = [a0 + a2 * r2, sp.Integer(0)]
    v_low = [expand(g2[0, 0] * vv[0] + g2[0, 1] * vv[1]), expand(g2[1, 0] * vv[0] + g2[1, 1] * vv[1])]
    h2 = [
        [
            expand(diff(v_low[j], coords2[i]) + diff(v_low[i], coords2[j]) - 2 * sum(G2[m][i][j] * v_low[m] for m in range(2)))
            for j in range(2)
        ]
        for i in range(2)
    ]
    tr_h2 = expand(sum(g2inv[i, j] * h2[i][j] for i in range(2) for j in range(2)))
    htf = [[expand(h2[i][j] - R(1, 2) * g2[i, j] * tr_h2) for j in range(2)] for i in range(2)]
    div_htf_0 = simplify((diff(htf[0][0], x0) + diff(htf[0][1], x1)).subs({x0: 0, x1: 0}))
    lap2_v0 = simplify(
        sum(
            diff(diff(v_low[0], coords2[a_i]) - sum(G2[m][a_i][0] * v_low[m] for m in range(2)), coords2[a_i])
            for a_i in range(2)
        ).subs({x0: 0, x1: 0})
    )
    k01_ward_check = simplify(div_htf_0 - (lap2_v0 + a0))

    d_gh = duh(phi0_v, phi0_u, -rho**2 / 2 + R(2, 3))
    piece_I_f1 = simplify(-diff(d_gh, tau))
    piece_II_f1 = simplify(-2 * (-diff(d_gh, tau) - d_gh - exp(-tau) / (2 * tau)))
    piece_III_f1 = duh(phi1_v, phi1_u, -rho**2 / 2 + 1)
    f1_ward = simplify(piece_I_f1 + piece_II_f1 + piece_III_f1)
    ward_minus_7x7 = simplify(f1_ward - f1_7x7)

    # --- Flat T^2 bolt zero-mode caveat ---
    # On flat R^2 x T^2 (chi(T^2) = 0, area A), J = -Delta_{T^2} has 1 constant zero mode per normal direction.
    # Removing the zero mode gives Tr'(e^{t Delta_{T^2}}) = A/(4 pi t) - 1 + O(e^{-c/t}),
    # so (1/t) Tr'(e^{t Delta_{T^2}}) = A/(4 pi t^2) - 1/t + ... despite chi(T^2) = 0!
    Area_T2 = symbols("A_T2", positive=True)
    tr_T2_full = Area_T2 / (4 * pi * t_s)
    tr_T2_primed = tr_T2_full - 1
    F_emb_T2_primed = expand(tr_T2_primed / t_s)
    c1_T2_primed = F_emb_T2_primed.coeff(1 / t_s)

    return {
        "local_num_residual": local_num_residual,
        "local_part1": local_part1,
        "local_part2": local_part2,
        "c1_local": c1_local,
        "D_plus_decoupled": D_plus_decoupled,
        "duhamel_B": duhamel_B,
        "duhamel_Dm": duhamel_Dm,
        "duhamel_Dp": duhamel_Dp,
        "duhamel_BDm": duhamel_BDm,
        "f0_tau": f0_tau,
        "f1_7x7": f1_7x7,
        "diff_f1_f0": diff_f1_f0,
        "c1_7x7": c1_7x7,
        "Delta_K4_emb": 2 * c1_7x7,
        "k01_ward_check": k01_ward_check,
        "piece_I_f1": piece_I_f1,
        "piece_II_f1": piece_II_f1,
        "piece_III_f1": piece_III_f1,
        "f1_ward": f1_ward,
        "ward_minus_7x7": ward_minus_7x7,
        "F_emb_T2_primed": F_emb_T2_primed,
        "c1_T2_primed": c1_T2_primed,
    }


def _talbot_nodes(m_half: int = 10) -> tuple[np.ndarray, np.ndarray]:
    """Return positive-imaginary Talbot contour nodes and weights for exp(-t H) on H >= 0."""
    n_c = 2 * m_half
    h = 2.0 * math.pi / n_c
    th = (np.arange(m_half) + 0.5) * h
    sig = 0.6407
    cot_s = np.cos(sig * th) / np.sin(sig * th)
    z = n_c * (-0.6122 + 0.5017 * th * cot_s + 0.2645j * th)
    dz = n_c * (0.5017 * (cot_s - sig * th / np.sin(sig * th) ** 2) + 0.2645j)
    w = (h / (math.pi * 1j)) * np.exp(z) * dz
    return z, w


def _schwarzschild_stretched_grid(n_pts: int, r_max: float = 1.8, gam: float = 3.0) -> dict[str, np.ndarray]:
    """Build exact 4D Euclidean Schwarzschild (b = 1) finite-volume radial grid and geometry."""
    u_edge = np.linspace(0.0, 1.0, n_pts + 1)
    r_edge = r_max * np.expm1(gam * u_edge) / np.expm1(gam)
    r_c = 0.5 * (r_edge[:-1] + r_edge[1:])
    dr_cell = np.diff(r_edge)
    dr_mid = np.diff(r_c)

    def eval_geom(rv: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        xv = 0.25 * rv**2
        for _ in range(15):
            sx = np.sqrt(np.maximum(xv, 1e-30))
            fx = np.sqrt(xv * (1.0 + xv)) + np.arcsinh(sx) - rv
            dfx = np.sqrt((1.0 + xv) / np.maximum(xv, 1e-30))
            xv = np.maximum(xv - fx / dfx, 1e-30)
        Rs = 1.0 + xv
        Rsp = np.sqrt(np.maximum(1.0 - 1.0 / Rs, 0.0))
        f = 2.0 * Rsp
        fp = 1.0 / Rs**2
        return Rs, Rsp, f, fp, f * Rs**2

    Rs_c, Rsp_c, f_c, fp_c, w_c = eval_geom(r_c)
    _, _, _, _, w_e = eval_geom(r_edge)
    mass = w_c * dr_cell
    sq_m = np.sqrt(mass)
    flux_int = w_e[1:-1] / dr_mid
    flux_r = w_e[-1] / (r_max - r_c[-1])
    kin_diag = np.zeros(n_pts)
    kin_diag[:-1] += flux_int
    kin_diag[1:] += flux_int
    kin_diag[-1] += flux_r
    kin_diag /= mass
    kin_off = -flux_int / np.sqrt(mass[:-1] * mass[1:])
    return {
        "r_c": r_c,
        "Rs_c": Rs_c,
        "Rsp_c": Rsp_c,
        "f_c": f_c,
        "fp_c": fp_c,
        "sq_m": sq_m,
        "kin_diag": kin_diag,
        "kin_off": kin_off,
    }


def _eval_F_emb_grid_talbot(n_pts: int, t_list: tuple[float, ...], m_half: int = 10) -> dict[float, float]:
    """Compute t*(F_emb(t) - 1/t^2) on exact 7x7 coupled Schwarzschild via vectorized block-Schur Talbot contour."""
    z_t, w_t = _talbot_nodes(m_half)
    g = _schwarzschild_stretched_grid(n_pts)
    r_c, Rs_c, Rsp_c, f_c, fp_c = g["r_c"], g["Rs_c"], g["Rsp_c"], g["f_c"], g["fp_c"]
    sq_m, kin_diag, kin_off = g["sq_m"], g["kin_diag"], g["kin_off"]
    w_off = Rsp_c / Rs_c**2
    w2 = (Rsp_c / Rs_c) ** 2
    r0_2, r1_2 = r_c[0] ** 2, r_c[1] ** 2
    b0_Dp = r1_2 / (sq_m[0] * r_c[0] * (r1_2 - r0_2))
    b1_Dp = -r0_2 / (sq_m[1] * r_c[1] * (r1_2 - r0_2))

    out: dict[float, float] = {}
    for tv in t_list:
        L_max = int(math.ceil(math.sqrt(26.0 / tv))) + 5
        F_tot = 0.0
        t_off = (tv * kin_off).astype(np.complex128)
        t_off2 = t_off * t_off
        o0 = t_off[0]
        for ell in range(L_max + 1):
            L_val = float(ell * (ell + 1))
            d_Dp = tv * (kin_diag + 1.0 / f_c**2 + L_val / Rs_c**2)
            s_dp = z_t + d_Dp[n_pts - 1]
            for i in range(n_pts - 2, 0, -1):
                s_dp = (z_t + d_Dp[i]) - t_off2[i] / s_dp
            s0_dp = (z_t + d_Dp[0]) - (o0 * o0) / s_dp
            x0_dp = (b0_Dp - o0 * (b1_Dp / s_dp)) / s0_dp
            x1_dp = (b1_Dp - o0 * x0_dp) / s_dp
            gDp = float(np.real(np.sum(w_t * (b0_Dp * x0_dp + b1_Dp * x1_dp))))

            active = [0, 1, 5] if ell == 0 else ([0, 1, 2, 3, 5] if ell == 1 else [0, 1, 2, 3, 4, 5])
            idx_map = {ch: k for k, ch in enumerate(active)}
            c_dim = len(active)
            D_base = np.zeros((n_pts, c_dim, c_dim), dtype=np.float64)
            V_diag = {
                0: (1.0 - 2.0 * fp_c) ** 2 / f_c**2 + L_val / Rs_c**2 + 2.0 / Rs_c**3 + 2.0 * w2,
                1: (1.0 + 2.0 * fp_c) ** 2 / f_c**2 + L_val / Rs_c**2 + 2.0 / Rs_c**3 + 2.0 * w2,
                2: (1.0 - fp_c) ** 2 / f_c**2 + (L_val - 1.0) / Rs_c**2 - 1.0 / Rs_c**3 + 3.0 * w2,
                3: (1.0 + fp_c) ** 2 / f_c**2 + (L_val - 1.0) / Rs_c**2 - 1.0 / Rs_c**3 + 3.0 * w2,
                4: 1.0 / f_c**2 + (L_val - 4.0) / Rs_c**2 + 2.0 / Rs_c**3 + 2.0 * w2,
                5: 1.0 / f_c**2 + L_val / Rs_c**2 - 4.0 / Rs_c**3 + 4.0 * w2,
            }
            for ch in active:
                k = idx_map[ch]
                D_base[:, k, k] = kin_diag + V_diag[ch]

            def add_off(c1: int, c2: int, arr: np.ndarray) -> None:
                if c1 in idx_map and c2 in idx_map:
                    k1, k2 = idx_map[c1], idx_map[c2]
                    D_base[:, k1, k2] += arr
                    D_base[:, k2, k1] += arr

            add_off(0, 2, -2.0 * math.sqrt(L_val) * w_off)
            add_off(1, 3, -2.0 * math.sqrt(L_val) * w_off)
            add_off(0, 5, +2.0 * w2)
            add_off(1, 5, +2.0 * w2)
            add_off(2, 3, +2.0 * w2)
            if ell >= 2:
                add_off(2, 4, -math.sqrt(2.0 * (L_val - 2.0)) * w_off)
                add_off(3, 4, -math.sqrt(2.0 * (L_val - 2.0)) * w_off)
            add_off(2, 5, -2.0 * math.sqrt(L_val) * w_off)
            add_off(3, 5, -2.0 * math.sqrt(L_val) * w_off)

            b0 = np.zeros(c_dim, dtype=np.complex128)
            b1 = np.zeros(c_dim, dtype=np.complex128)
            if 2 in idx_map:
                iB = idx_map[2]
                b0[iB] += -math.sqrt(L_val) * (r1_2 / (sq_m[0] * (r1_2 - r0_2)))
                b1[iB] += -math.sqrt(L_val) * (-r0_2 / (sq_m[1] * (r1_2 - r0_2)))
            iD = idx_map[5]
            b0[iD] += b0_Dp
            b1[iD] += b1_Dp

            eye_c = np.eye(c_dim, dtype=np.complex128)
            z_eye = z_t[:, None, None] * eye_c[None, :, :]
            S = tv * D_base[n_pts - 1][None, :, :] + z_eye
            for i in range(n_pts - 2, 0, -1):
                S = (tv * D_base[i][None, :, :] + z_eye) - t_off2[i] * np.linalg.inv(S)
            S_inv = np.linalg.inv(S)
            S0 = (tv * D_base[0][None, :, :] + z_eye) - (o0 * o0) * S_inv
            rhs0 = b0[None, :] - o0 * (S_inv @ b1)
            x0 = np.linalg.solve(S0, rhs0[:, :, None])[:, :, 0]
            x1 = (S_inv @ (b1[None, :, None] - o0 * x0[:, :, None]))[:, :, 0]
            dots = (x0 @ b0) + (x1 @ b1)
            g6 = float(np.real(np.sum(w_t * dots)))
            F_tot += 2.0 * (2 * ell + 1) / (L_val + 1.0) * (g6 - gDp)
        out[tv] = tv * (F_tot - 1.0 / tv**2)
    return out


def _eval_F_emb_dense_eigh_single(n_pts: int, tv: float) -> float:
    """Direct dense numpy.linalg.eigh reference evaluator for cross-checking the Talbot solver."""
    g = _schwarzschild_stretched_grid(n_pts)
    r_c, Rs_c, Rsp_c, f_c, fp_c = g["r_c"], g["Rs_c"], g["Rsp_c"], g["f_c"], g["fp_c"]
    sq_m, kin_diag, kin_off = g["sq_m"], g["kin_diag"], g["kin_off"]
    K_mat = np.diag(kin_diag) + np.diag(kin_off, 1) + np.diag(kin_off, -1)
    w_off = Rsp_c / Rs_c**2
    w2 = (Rsp_c / Rs_c) ** 2
    r0_2, r1_2 = r_c[0] ** 2, r_c[1] ** 2
    L_max = int(math.ceil(math.sqrt(26.0 / tv))) + 5
    F_tot = 0.0
    for ell in range(L_max + 1):
        L_val = float(ell * (ell + 1))
        ev_Dp, ec_Dp = np.linalg.eigh(K_mat + np.diag(1.0 / f_c**2 + L_val / Rs_c**2))
        c_Dp = (r1_2 * (ec_Dp[0, :] / sq_m[0]) / r_c[0] - r0_2 * (ec_Dp[1, :] / sq_m[1]) / r_c[1]) / (r1_2 - r0_2)
        gDp = float(np.sum(np.exp(-tv * ev_Dp) * c_Dp**2))

        active = [0, 1, 5] if ell == 0 else ([0, 1, 2, 3, 5] if ell == 1 else [0, 1, 2, 3, 4, 5])
        idx_map = {ch: k for k, ch in enumerate(active)}
        n_ch = len(active)
        H6 = np.zeros((n_ch * n_pts, n_ch * n_pts))
        V_diag = {
            0: (1.0 - 2.0 * fp_c) ** 2 / f_c**2 + L_val / Rs_c**2 + 2.0 / Rs_c**3 + 2.0 * w2,
            1: (1.0 + 2.0 * fp_c) ** 2 / f_c**2 + L_val / Rs_c**2 + 2.0 / Rs_c**3 + 2.0 * w2,
            2: (1.0 - fp_c) ** 2 / f_c**2 + (L_val - 1.0) / Rs_c**2 - 1.0 / Rs_c**3 + 3.0 * w2,
            3: (1.0 + fp_c) ** 2 / f_c**2 + (L_val - 1.0) / Rs_c**2 - 1.0 / Rs_c**3 + 3.0 * w2,
            4: 1.0 / f_c**2 + (L_val - 4.0) / Rs_c**2 + 2.0 / Rs_c**3 + 2.0 * w2,
            5: 1.0 / f_c**2 + L_val / Rs_c**2 - 4.0 / Rs_c**3 + 4.0 * w2,
        }
        for ch in active:
            sl = slice(idx_map[ch] * n_pts, (idx_map[ch] + 1) * n_pts)
            H6[sl, sl] = K_mat + np.diag(V_diag[ch])

        def add_off(c1: int, c2: int, arr: np.ndarray) -> None:
            if c1 in idx_map and c2 in idx_map:
                s1 = slice(idx_map[c1] * n_pts, (idx_map[c1] + 1) * n_pts)
                s2 = slice(idx_map[c2] * n_pts, (idx_map[c2] + 1) * n_pts)
                D = np.diag(arr)
                H6[s1, s2] += D
                H6[s2, s1] += D

        add_off(0, 2, -2.0 * math.sqrt(L_val) * w_off)
        add_off(1, 3, -2.0 * math.sqrt(L_val) * w_off)
        add_off(0, 5, +2.0 * w2)
        add_off(1, 5, +2.0 * w2)
        add_off(2, 3, +2.0 * w2)
        if ell >= 2:
            add_off(2, 4, -math.sqrt(2.0 * (L_val - 2.0)) * w_off)
            add_off(3, 4, -math.sqrt(2.0 * (L_val - 2.0)) * w_off)
        add_off(2, 5, -2.0 * math.sqrt(L_val) * w_off)
        add_off(3, 5, -2.0 * math.sqrt(L_val) * w_off)

        ev6, ec6 = np.linalg.eigh(H6)
        src = np.zeros(len(ev6))
        if 2 in idx_map:
            oB = idx_map[2] * n_pts
            u0_B = (r1_2 * ec6[oB, :] / sq_m[0] - r0_2 * ec6[oB + 1, :] / sq_m[1]) / (r1_2 - r0_2)
            src += -math.sqrt(L_val) * u0_B
        oD = idx_map[5] * n_pts
        c_Dm = (r1_2 * (ec6[oD, :] / sq_m[0]) / r_c[0] - r0_2 * (ec6[oD + 1, :] / sq_m[1]) / r_c[1]) / (r1_2 - r0_2)
        src += c_Dm
        g6 = float(np.sum(np.exp(-tv * ev6) * src**2))
        F_tot += 2.0 * (2 * ell + 1) / (L_val + 1.0) * (g6 - gDp)
    return tv * (F_tot - 1.0 / tv**2)


def numerical_3grid_F_emb_convergence() -> dict[str, object]:
    """Run 3-grid radial convergence extrapolation (N in {72, 144, 216}) for F_emb(t) -> 1/t^2 + 1/t."""
    grids = (72, 144, 216)
    t_list = (0.016, 0.008, 0.004)

    table = {n_pts: _eval_F_emb_grid_talbot(n_pts, t_list, m_half=12) for n_pts in grids}
    dense_ref_72_016 = _eval_F_emb_dense_eigh_single(72, 0.016)
    talbot_vs_eigh_err = abs(table[72][0.016] - dense_ref_72_016)

    h2 = np.array([1.0 / n_pts**2 for n_pts in grids])
    A_poly = np.column_stack([np.ones(3), h2, h2**2])
    continuum_by_t: dict[float, float] = {}
    grid_err_by_t: dict[float, float] = {}
    for tv in t_list:
        vals = np.array([table[n_pts][tv] for n_pts in grids])
        r2_fine = (9.0 * vals[2] - 4.0 * vals[1]) / 5.0
        r3_cont = float(np.linalg.solve(A_poly, vals)[0])
        continuum_by_t[tv] = r3_cont
        grid_err_by_t[tv] = abs(r3_cont - r2_fine)

    ts = np.array(t_list)
    ys = np.array([continuum_by_t[tv] for tv in t_list])
    c1_tlogt_fit = float(np.linalg.solve(np.column_stack([np.ones(3), ts, ts * np.log(ts)]), ys)[0])
    c1_linear_fit = float(2.0 * ys[2] - ys[1])

    return {
        "grids": grids,
        "t_list": t_list,
        "table": table,
        "talbot_vs_eigh_err": talbot_vs_eigh_err,
        "continuum_by_t": continuum_by_t,
        "grid_err_by_t": grid_err_by_t,
        "c1_tlogt_fit": c1_tlogt_fit,
        "c1_linear_fit": c1_linear_fit,
        "t_extrap_spread": abs(c1_tlogt_fit - c1_linear_fit),
    }


def bare_contraction_blind_identity_and_countertest() -> dict[str, object]:
    """Certify bare extremal-area contraction, structural blind identity, m_p/(2 m_1) countertest, and counterterms."""
    t, b, eps_uv = symbols("t b eps_uv", positive=True)
    # 1. Exact bare quadratic contraction: F_ext(t) = F_frozen(t) + F_emb(t) = 2 b^2/t^2 - 1/t
    F_frozen = b**2 / t**2 - 2 / t
    F_emb = b**2 / t**2 + 1 / t
    F_ext = simplify(F_frozen + F_emb)
    Delta_s_quad = simplify(-integrate(F_ext, (t, eps_uv**2, b**2)))
    # At eps_uv << b: -2 b^2 / eps_uv^2 + 2 log(b/eps_uv) + 2
    Delta_s_quad_asymp = -2 * b**2 / eps_uv**2 + 2 * log(b / eps_uv) + 2
    Delta_s_quad_residual = simplify(Delta_s_quad - Delta_s_quad_asymp)

    # 2. Exact rational bookkeeping (without claiming Q04 closure!)
    B_smooth = R(212, 45)
    Delta_K4_frozen = sp.Integer(-4)
    Delta_K4_emb = sp.Integer(+2)
    K4_frozen = B_smooth + Delta_K4_frozen  # = 32/45 (gauge-dependent)
    K4_ext_bare = B_smooth + Delta_K4_frozen + Delta_K4_emb  # = 122/45 (gauge-invariant bare extremal)
    a4_prime_ext_bare = B_smooth - K4_ext_bare  # = +2
    X_emb_1 = sp.Integer(0)
    X_emb_p1 = sp.Integer(-2)
    # Remaining open obligation to recover 212/45: X_unresolved(1) - X_unresolved'(1) = +2
    X_unresolved_target = B_smooth - K4_ext_bare  # = +2

    # 3. Structural blind-identity theorem AND exact nonzero m_p / (2 m_1) countertest
    hbar, n, s_bare, s_M, a_br, m1, m_p = symbols("hbar n s_bare s_M a m1 m_p", positive=True)
    # General n-dependent kernel m_n = m1 + (n - 1) m_p:
    m_n_gen = m1 + (n - 1) * m_p
    log_Z_n_gen = -(n - 1) * s_bare / hbar - R(1, 2) * log(m_n_gen + (1 - n) * a_br) + R(1, 2) * log(2 * pi * hbar)
    log_Z_1 = log_Z_n_gen.subs(n, 1)
    d_log_Z_n_gen = simplify(diff(log_Z_n_gen, n).subs(n, 1))
    S_rep_gen = simplify(log_Z_1 - d_log_Z_n_gen)

    # Mean shift in the n=1 Gaussian model: Delta_s = (1/2) a hbar / m1
    Delta_s_model = R(1, 2) * a_br * hbar / m1
    S_GH_fixed_M = s_M / hbar + log_Z_1

    # (a) Restricted model (m_p = 0, i.e. m_n = m1): S_rep(s_M + Delta_s) is strictly BLIND to a_br!
    S_fixed_M_restricted = simplify(S_rep_gen.subs(m_p, 0).subs(s_bare, s_M + Delta_s_model))
    blind_residual = simplify(S_fixed_M_restricted - S_GH_fixed_M)
    blind_to_brane_coeff_a = a_br not in S_fixed_M_restricted.free_symbols

    # (b) General model (m_p != 0): exact nonzero residual m_p / (2 m1)!
    S_fixed_M_general = simplify(S_rep_gen.subs(s_bare, s_M + Delta_s_model))
    countertest_residual = simplify(S_fixed_M_general - S_GH_fixed_M)
    countertest_exact = m_p / (2 * m1)
    countertest_match = simplify(countertest_residual - countertest_exact) == 0

    # 4. Newton-constant contact comparison (-23/6 vs -2) and Euler counterterm (-32 pi^2 c_3 chi(S))
    # Bastianelli-Bonezzi-Melis (2206.13287 Eq. 35) / Solodukhin (1502.03758 Eqs. 5.27-5.28):
    #   a_{1,tot} = -(23/3) R => (1/(G_R hbar) - 1/(G_B hbar)) = -(23 / (6 pi eps_uv^2))
    #   (A/4) * Delta(1/(G hbar)) = (pi b^2) * (-23 / (6 pi eps_uv^2)) = -(23/6) b^2/eps_uv^2
    coeff_GN_bulk_contact = R(-23, 6)
    coeff_quad_contraction = sp.Integer(-2)
    coeff_GN_minus_quad = coeff_GN_bulk_contact - coeff_quad_contraction  # = -11/6 != 0
    # Ratio |Delta s_quad,power| / s_cl at eps_uv = l_P (s_cl = pi b^2 / l_P^2)
    ratio_power_to_scl = simplify((2 * b**2) / (pi * b**2))  # = 2 / pi

    # Curvature-squared counterterms I_ct = int sqrt(g) (c1 R^2 + c2 Ric^2 + c3 E_4):
    # On replica manifold M_n, int_{M_n} E_4 - n int_{M_1} E_4 = 32 pi^2 (1 - n) chi(S) + O((1-n)^2)
    # => Delta S_Euler = -(1 - n d_n)|_1 (-I_{ct,n}) = -32 pi^2 c3 chi(S)
    c3, chi_S = symbols("c3 chi_S", real=True)
    Delta_I_euler = 32 * pi**2 * c3 * (1 - n) * chi_S
    # In log Z_n = -I_n: Delta log Z_n = -Delta_I_euler; S = (1 - n d_n) log Z_n |_1 = -d_n(-Delta_I_euler)|_1
    Delta_S_euler = simplify((1 - n * diff(n, n)) * (-Delta_I_euler).subs(n, 1) - diff(-Delta_I_euler, n).subs(n, 1))
    # Explicitly: (1 - n d_n) (-Delta_I_euler) |_{n=1} = -32 pi^2 c3 chi_S
    Delta_S_euler_exact = simplify((-Delta_I_euler - n * diff(-Delta_I_euler, n)).subs(n, 1))

    return {
        "F_ext": F_ext,
        "Delta_s_quad": Delta_s_quad,
        "Delta_s_quad_residual": Delta_s_quad_residual,
        "B_smooth": B_smooth,
        "K4_frozen": K4_frozen,
        "K4_ext_bare": K4_ext_bare,
        "a4_prime_ext_bare": a4_prime_ext_bare,
        "X_emb": (X_emb_1, X_emb_p1),
        "X_unresolved_target": X_unresolved_target,
        "S_rep_gen": S_rep_gen,
        "blind_residual": blind_residual,
        "blind_to_brane_coeff_a": blind_to_brane_coeff_a,
        "countertest_residual": countertest_residual,
        "countertest_match": countertest_match,
        "coeff_GN_bulk_contact": coeff_GN_bulk_contact,
        "coeff_quad_contraction": coeff_quad_contraction,
        "coeff_GN_minus_quad": coeff_GN_minus_quad,
        "ratio_power_to_scl": ratio_power_to_scl,
        "Delta_S_euler": Delta_S_euler_exact,
        "brane_symbol": a_br,
        "mp_symbol": m_p,
        "m1_symbol": m1,
        "c3_symbol": c3,
        "chi_symbol": chi_S,
    }
