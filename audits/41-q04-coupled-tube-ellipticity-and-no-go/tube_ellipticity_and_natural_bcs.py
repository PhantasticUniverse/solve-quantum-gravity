"""Layer 1 Audit 41 Module 1: Coupled 10-component metric symbol, two-parameter
bulk parameter-ellipticity, Lopatinskii-Shapiro / Jordan-chain classification,
35-dps numerical verification, and arbitrary-k flat excised-cone natural tube BCs.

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
    expand,
    factor,
    simplify,
    sin,
    sqrt,
    symbols,
    trace,
)

_SYM2_PAIRS: tuple[tuple[int, int], ...] = (
    (0, 0),
    (0, 1),
    (0, 2),
    (0, 3),
    (1, 1),
    (2, 2),
    (3, 3),
    (1, 2),
    (1, 3),
    (2, 3),
)


def _sym2_basis_and_dewitt() -> tuple[list[Matrix], Matrix]:
    """Return the 10-component coordinate basis of Sym^2(R^4) and its DeWitt metric G_DW."""
    basis: list[Matrix] = []
    for a, b in _SYM2_PAIRS:
        mat = sp.zeros(4, 4)
        mat[a, b] = 1
        mat[b, a] = 1
        basis.append(mat)
    g_dw = Matrix(
        10,
        10,
        lambda i, j: trace(basis[i] * (basis[j] - R(1, 2) * trace(basis[j]) * sp.eye(4))),
    )
    return basis, g_dw


def _apply_gdg_momentum(h_mat: Matrix, p_vec: list[sp.Expr], beta_val: sp.Expr) -> Matrix:
    """Apply G_beta^dag G_beta in momentum space nabla_mu -> p_mu."""
    tr_h = trace(h_mat)
    g_vec = [
        expand(sum(p_vec[nu] * h_mat[m, nu] for nu in range(4)) - (R(1, 2) + beta_val) * p_vec[m] * tr_h)
        for m in range(4)
    ]
    div_g = expand(sum(p_vec[m] * g_vec[m] for m in range(4)))
    return Matrix(
        4,
        4,
        lambda a, b: expand(
            -R(1, 2) * (p_vec[a] * g_vec[b] + p_vec[b] * g_vec[a])
            + (R(1, 2) + beta_val) * (1 if a == b else 0) * div_g
        ),
    )


def full_10comp_symbol_and_bulk_ellipticity() -> dict[str, object]:
    """Derive the exact 10-component K_{alpha, beta} principal symbol and bulk
    parameter-ellipticity factorization on R^4_+.

    Uses tangential momentum xi = (1, 0, 0) and normal decay d_r -> -s (p = (-s, i, 0, 0)),
    with spectral parameter mu (K_{alpha, beta} - mu G_DW = 0).
    """
    s, mu, a_gf, b_gf, x_var, r_lam = symbols("s mu alpha_gf beta_gf X r_lam")
    basis, g_dw = _sym2_basis_and_dewitt()
    g_dw_inv = g_dw.inv()
    det_g_dw = g_dw.det()

    h_syms = symbols("h00 h01 h02 h03 h11 h22 h33 h12 h13 h23")
    h_mat = sum((h_syms[i] * basis[i] for i in range(10)), sp.zeros(4, 4))
    tr_h = trace(h_mat)
    p_vec = [-s, sp.I, sp.Integer(0), sp.Integer(0)]

    gdg_0 = _apply_gdg_momentum(h_mat, p_vec, sp.Integer(0))
    gdg_b = _apply_gdg_momentum(h_mat, p_vec, b_gf)
    dw_h = h_mat - R(1, 2) * tr_h * sp.eye(4)
    k_eh_h = (1 - s**2) * dw_h - 2 * gdg_0
    k_ab_h = k_eh_h + (2 / a_gf) * gdg_b - mu * dw_h

    # Verify exact linearized diffeomorphism gauge invariance K_EH(L v) == 0 for arbitrary 4-vector v
    v_syms = symbols("v0 v1 v2 v3")
    lv_mat = Matrix(4, 4, lambda a, b: p_vec[a] * v_syms[b] + p_vec[b] * v_syms[a])
    k_eh_lv = (1 - s**2) * (lv_mat - R(1, 2) * trace(lv_mat) * sp.eye(4)) - 2 * _apply_gdg_momentum(
        lv_mat, p_vec, sp.Integer(0)
    )
    eh_gauge_residual = k_eh_lv.applyfunc(expand)

    # Full 10x10 inner-product matrix M10[i, j] = d/dh_j tr(basis[i] * K_{alpha, beta} H)
    m10 = Matrix(10, 10, lambda i, j: expand(diff(trace(basis[i] * k_ab_h), h_syms[j])))
    m10_a1_b0_check = (g_dw_inv * m10.subs({a_gf: 1, b_gf: 0}) - (1 - s**2 - mu) * sp.eye(10)).applyfunc(expand)

    # Exact SO(2) block-diagonalization into:
    #   TT (2): h22 - h33, h23
    #   Vec2 (2): h02, h12
    #   Vec3 (2): h03, h13
    #   Scalar (4): h00, h01, h11, hT = (h22 + h33)/2
    p_so2 = Matrix([
        [0, 0, 0, 0, 0, 0, 1, 0, 0, 0],  # h00
        [0, 0, 0, 0, 0, 0, 0, 1, 0, 0],  # h01
        [0, 0, 1, 0, 0, 0, 0, 0, 0, 0],  # h02
        [0, 0, 0, 0, 1, 0, 0, 0, 0, 0],  # h03
        [0, 0, 0, 0, 0, 0, 0, 0, 1, 0],  # h11
        [1, 0, 0, 0, 0, 0, 0, 0, 0, 1],  # h22 = h_tt + hT
        [-1, 0, 0, 0, 0, 0, 0, 0, 0, 1],  # h33 = -h_tt + hT
        [0, 0, 0, 1, 0, 0, 0, 0, 0, 0],  # h12
        [0, 0, 0, 0, 0, 1, 0, 0, 0, 0],  # h13
        [0, 1, 0, 0, 0, 0, 0, 0, 0, 0],  # h23
    ])
    g_blk = (p_so2.T * g_dw * p_so2).applyfunc(expand)
    m_blk = (p_so2.T * m10 * p_so2).applyfunc(expand)
    op_blk = (g_blk.inv() * m_blk).applyfunc(expand)

    # Verify exact block decoupling (all off-block entries vanish identically)
    block_slices = (slice(0, 2), slice(2, 4), slice(4, 6), slice(6, 10))
    off_block_entries = []
    for bi, sl_i in enumerate(block_slices):
        for bj, sl_j in enumerate(block_slices):
            if bi != bj:
                sub = op_blk[sl_i, sl_j]
                off_block_entries.extend(list(sub))
    block_decoupling_zero = all(entry == 0 for entry in off_block_entries)

    op_tt = op_blk[0:2, 0:2]
    op_vec2 = op_blk[2:4, 2:4]
    op_vec3 = op_blk[4:6, 4:6]
    op_sc = op_blk[6:10, 6:10]
    vec_blocks_identical = (op_vec2 - op_vec3).applyfunc(expand) == sp.zeros(2, 2)

    det_tt = factor(op_tt.det())
    det_vec = factor(op_vec2.det())
    det_sc_2p = factor(op_sc.det())
    det_sc_a1 = factor(op_sc.subs(a_gf, 1).det())
    det_sc_b0 = factor(op_sc.subs(b_gf, 0).det())

    # Full 10x10 determinants via verified block product (general 2-parameter, alpha_gf = 1, beta_gf = 0)
    det_10_2p = factor(det_tt * det_vec**2 * det_sc_2p)
    det_10_a1 = factor(det_tt * det_vec.subs(a_gf, 1) ** 2 * det_sc_a1)
    det_10_b0 = factor(det_tt * det_vec**2 * det_sc_b0)

    # Full 2-parameter scalar bulk polynomial Q_{alpha, beta}(X, mu) and bulk variable r_lam = lambda/p^2 = -mu/X
    q_ab = expand(
        a_gf * mu**2
        + (a_gf + 1 - 4 * b_gf - 8 * b_gf**2) * x_var * mu
        + (1 - 2 * b_gf) ** 2 * x_var**2
    )
    q_ab_in_s = expand(q_ab.subs(x_var, s**2 - 1))
    sc_2p_factorization_residual = expand(
        det_sc_2p - (mu + s**2 - 1) * (a_gf * mu + s**2 - 1) * q_ab_in_s / a_gf**2
    )
    bulk_poly_r_2p = expand(q_ab.subs(mu, -r_lam * x_var) / x_var**2)

    # Explicit positive control at (alpha_gf, beta_gf) = (2, 1/4): ALL 10 bulk eigenvalues strictly positive real!
    # At s = 0, p_vec = (0, i, 0, 0) corresponds to unit real Euclidean momentum p = (0, 1, 0, 0) (p^2 = 1, X = -1).
    bulk_op_a2_bquarter = op_blk.subs({s: 0, mu: 0, a_gf: 2, b_gf: R(1, 4)}).applyfunc(simplify)
    bulk_eigs_a2_bquarter = bulk_op_a2_bquarter.eigenvals()
    r_2p_at_a2_bquarter = sorted(
        [simplify(rt) for rt in sp.solve(bulk_poly_r_2p.subs({a_gf: 2, b_gf: R(1, 4)}), r_lam)],
        key=lambda expr: float(expr.evalf()),
    )

    # Scalar M4 raw matrix at alpha_gf = 1 and Q_beta(X, mu)
    m_sc_a1_raw = m_blk[6:10, 6:10].subs(a_gf, 1)
    det_m_sc_a1_raw = factor(m_sc_a1_raw.det())
    q_beta = expand(q_ab.subs(a_gf, 1))
    q_beta_in_s = expand(q_beta.subs(x_var, s**2 - 1))
    sc_a1_factorization_residual = expand(det_sc_a1 - (mu + s**2 - 1) ** 2 * q_beta_in_s)
    # In the raw inner-product basis on (h00, h01, h11, hT), det(g_blk[6:10,6:10]) = -4 => det(m_sc) = -4*(mu+X)^2*Q_beta
    det_g_sc = g_blk[6:10, 6:10].det()
    raw_sc_factorization_residual = expand(det_m_sc_a1_raw - det_g_sc * (mu + s**2 - 1) ** 2 * q_beta_in_s)

    # Bulk eigenvalue quadratic at alpha_gf = 1 for r_lam = lambda / p^2 = -mu / X (with X = -p^2 < 0)
    bulk_poly_r = expand(q_beta.subs(mu, -r_lam * x_var) / x_var**2)
    reduced_discriminant = factor((4 * b_gf**2 + 2 * b_gf - 1) ** 2 - (1 - 2 * b_gf) ** 2)
    full_discriminant = factor(4 * reduced_discriminant)
    disc_roots = [simplify(rt) for rt in sp.solve(2 * b_gf**2 + 2 * b_gf - 1, b_gf)]
    disc_roots.sort(key=lambda expr: float(expr.evalf()))

    r_roots = [simplify(rt) for rt in sp.solve(bulk_poly_r, r_lam)]
    mu_over_x_roots = [simplify(-rt) for rt in r_roots]

    # Exact benchmark evaluations
    r_at_beta_quarter = [simplify(rt.subs(b_gf, R(1, 4))) for rt in r_roots]
    r_at_beta_neg_quarter = [simplify(rt.subs(b_gf, R(-1, 4))) for rt in r_roots]
    mu_over_x_at_half = sorted(
        [simplify(rt.subs(b_gf, R(1, 2))) for rt in mu_over_x_roots],
        key=lambda expr: float(expr.evalf()),
    )
    r_at_beta_half = sorted(
        [simplify(rt.subs(b_gf, R(1, 2))) for rt in r_roots],
        key=lambda expr: float(expr.evalf()),
    )
    r_at_beta_one = sorted(
        [simplify(rt.subs(b_gf, sp.Integer(1))) for rt in r_roots],
        key=lambda expr: float(expr.evalf()),
    )

    # Algebraic proof that outside the complex interval (2*b^2 + 2*b - 1 >= 0), BOTH real roots are <= 0:
    # r1 + r2 = -2*(4*b^2 + 2*b - 1) = -2*(2*b^2 + (2*b^2 + 2*b - 1)) < 0 and r1*r2 = (1 - 2*b)^2 >= 0
    sum_of_r_roots = expand(r_roots[0] + r_roots[1])
    prod_of_r_roots = expand(r_roots[0] * r_roots[1])
    sum_decomp_residual = expand(sum_of_r_roots + 2 * (2 * b_gf**2 + (2 * b_gf**2 + 2 * b_gf - 1)))

    return {
        "symbols": (s, mu, a_gf, b_gf, x_var, r_lam),
        "det_g_dw": det_g_dw,
        "det_g_sc": det_g_sc,
        "eh_gauge_residual": eh_gauge_residual,
        "m10_a1_b0_check": m10_a1_b0_check,
        "block_decoupling_zero": block_decoupling_zero,
        "vec_blocks_identical": vec_blocks_identical,
        "det_tt": det_tt,
        "det_vec": det_vec,
        "det_sc_2p": det_sc_2p,
        "det_sc_a1": det_sc_a1,
        "det_sc_b0": det_sc_b0,
        "det_10_2p": det_10_2p,
        "det_10_a1": det_10_a1,
        "det_10_b0": det_10_b0,
        "q_ab": q_ab,
        "sc_2p_factorization_residual": sc_2p_factorization_residual,
        "bulk_poly_r_2p": bulk_poly_r_2p,
        "bulk_eigs_a2_bquarter": bulk_eigs_a2_bquarter,
        "r_2p_at_a2_bquarter": r_2p_at_a2_bquarter,
        "q_beta": q_beta,
        "sc_a1_factorization_residual": sc_a1_factorization_residual,
        "raw_sc_factorization_residual": raw_sc_factorization_residual,
        "bulk_poly_r": bulk_poly_r,
        "reduced_discriminant": reduced_discriminant,
        "full_discriminant": full_discriminant,
        "disc_roots": disc_roots,
        "r_roots": r_roots,
        "mu_over_x_roots": mu_over_x_roots,
        "r_at_beta_quarter": r_at_beta_quarter,
        "r_at_beta_neg_quarter": r_at_beta_neg_quarter,
        "mu_over_x_at_half": mu_over_x_at_half,
        "r_at_beta_half": r_at_beta_half,
        "r_at_beta_one": r_at_beta_one,
        "sum_of_r_roots": sum_of_r_roots,
        "prod_of_r_roots": prod_of_r_roots,
        "sum_decomp_residual": sum_decomp_residual,
    }


def _mul2(a: tuple[sp.Expr, sp.Expr, sp.Expr], b: tuple[sp.Expr, sp.Expr, sp.Expr]) -> tuple[sp.Expr, sp.Expr, sp.Expr]:
    """Exact O(e^2) product of two truncated series (x0, x1, x2)."""
    return (
        a[0] * b[0],
        a[0] * b[1] + a[1] * b[0],
        a[0] * b[2] + a[1] * b[1] + a[2] * b[0],
    )


def _derive_flat_el_and_natural_bcs(
    g1: Matrix,
    fields: list[sp.Expr],
    coords: tuple[sp.Symbol, ...],
    a_gf: sp.Expr,
    c1: sp.Expr,
    s1: sp.Expr,
    beta_val: sp.Expr = sp.Integer(0),
) -> tuple[dict[str, sp.Expr], dict[str, sp.Expr], dict[str, sp.Expr]]:
    """First-principles O(e^2) variational derivation of I_EH + I_GHY + I_gf(alpha_gf, beta_gf) on flat R^4_+."""
    r_sym = coords[0]
    zero = sp.Integer(0)

    def avg_x1(ex: sp.Expr) -> sp.Expr:
        z = sp.Symbol("_zx1")
        exz = expand(ex.subs({c1: (z + 1 / z) / 2, s1: (z - 1 / z) / (2 * sp.I)}))
        return expand(2 * exz.coeff(z, 0))

    g0 = sp.eye(4)
    g1_sq = (g1 * g1).applyfunc(expand)
    # Exact O(e^2) g_ab = (g0, g1, 0), g^{ab} = (g0, -g1, g1^2)
    ginv = [[(g0[i, j], -g1[i, j], g1_sq[i, j]) for j in range(4)] for i in range(4)]

    # Christoffel symbols Gamma^a_{bc} = (0, G1, G2) on flat background
    ch1 = [[[zero] * 4 for _ in range(4)] for _ in range(4)]
    ch2 = [[[zero] * 4 for _ in range(4)] for _ in range(4)]
    for a in range(4):
        for b in range(4):
            for c in range(b, 4):
                dg_a = diff(g1[a, c], coords[b]) + diff(g1[a, b], coords[c]) - diff(g1[b, c], coords[a])
                v1 = R(1, 2) * dg_a
                v2 = zero
                for m in range(4):
                    if g1[a, m] == 0:
                        continue
                    dg_m = diff(g1[m, c], coords[b]) + diff(g1[m, b], coords[c]) - diff(g1[b, c], coords[m])
                    if dg_m != 0:
                        v2 -= R(1, 2) * g1[a, m] * dg_m
                ch1[a][b][c] = ch1[a][c][b] = v1
                ch2[a][b][c] = ch2[a][c][b] = v2

    # Ricci scalar R = (0, R1, R2)
    r1_sc = zero
    r2_sc = zero
    for b in range(4):
        for d in range(4):
            if g0[b, d] == 0 and g1[b, d] == 0:
                continue
            ric1 = zero
            ric2 = zero
            for a in range(4):
                ric1 += diff(ch1[a][b][d], coords[a]) - diff(ch1[a][b][a], coords[d])
                ric2 += diff(ch2[a][b][d], coords[a]) - diff(ch2[a][b][a], coords[d])
                for m in range(4):
                    if ch1[a][a][m] != 0 and ch1[m][b][d] != 0:
                        ric2 += ch1[a][a][m] * ch1[m][b][d]
                    if ch1[a][b][m] != 0 and ch1[m][a][d] != 0:
                        ric2 -= ch1[a][b][m] * ch1[m][a][d]
            if g0[b, d] != 0:
                r1_sc += ric1
                r2_sc += ric2
            if g1[b, d] != 0:
                r2_sc -= g1[b, d] * ric1

    tr_g1 = trace(g1)
    sqrt_g = (sp.Integer(1), R(1, 2) * tr_g1, R(1, 8) * tr_g1**2 - R(1, 4) * trace(g1_sq))
    l_eh = expand(-(sqrt_g[0] * r2_sc + sqrt_g[1] * r1_sc))

    # GHY term at r = 0: B_ghy = coeff2(2 * sqrt(g^{00}) * d_m(sqrt(g) g^{0m} / sqrt(g^{00})))
    grr1, grr2 = ginv[0][0][1], ginv[0][0][2]
    s_grr = (sp.Integer(1), R(1, 2) * grr1, R(1, 2) * grr2 - R(1, 8) * grr1**2)
    i_grr = (sp.Integer(1), -R(1, 2) * grr1, -R(1, 2) * grr2 + R(3, 8) * grr1**2)
    div_n = [zero, zero, zero]
    for m in range(4):
        vm = _mul2(_mul2(sqrt_g, ginv[0][m]), i_grr)
        for k in range(3):
            if vm[k] != 0:
                div_n[k] += diff(vm[k], coords[m])
    b_ghy = avg_x1(2 * _mul2(s_grr, (div_n[0], div_n[1], div_n[2]))[2])

    g_vec = [
        expand(sum(diff(g1[m, nu], coords[nu]) for nu in range(4)) - (R(1, 2) + beta_val) * diff(tr_g1, coords[m]))
        for m in range(4)
    ]
    l_gf = expand(R(1, 2) / a_gf * sum(g_vec[m] ** 2 for m in range(4)))
    l_tot = expand(avg_x1(l_eh) + avg_x1(l_gf))

    el_eqs: dict[str, sp.Expr] = {}
    nat_bcs: dict[str, sp.Expr] = {}
    dp_res: dict[str, sp.Expr] = {}
    for qf in fields:
        qp = diff(qf, r_sym)
        qpp = diff(qf, r_sym, 2)
        d_p = diff(l_tot, qp)
        d_pp = diff(l_tot, qpp)
        el_eqs[str(qf)] = expand(diff(l_tot, qf) - diff(d_p, r_sym) + diff(d_pp, r_sym, 2))
        dp_res[str(qf)] = expand(-d_pp + diff(b_ghy, qp))
        nat_bcs[str(qf)] = expand(-(d_p - diff(d_pp, r_sym)) + diff(b_ghy, qf))
    return el_eqs, nat_bcs, dp_res


def lopatinskii_jordan_and_oblique_classification() -> dict[str, object]:
    """Exact first-principles Lopatinskii-Shapiro, Jordan-chain (mu = 0), and
    parameter-elliptic (mu in C \\ [0, oo)) classification for Type I, Type II,
    and Type III boundary conditions across all alpha_gf > 0 (beta = 0), plus
    the Avramidi-Esposito oblique matrix i*Gamma^1 for general beta.
    """
    r, x1, x2, x3 = symbols("r x1 x2 x3", real=True)
    a_gf = symbols("alpha_gf", positive=True)
    b_gf, s, s1, s2, mu = symbols("beta_gf s s1 s2 mu")
    c1, sn1 = cos(x1), sin(x1)
    coords = (r, x1, x2, x3)

    # 1. First-principles vector sector (h02 = u02 sin x1, h12 = u12 cos x1)
    u02, u12 = sp.Function("u02")(r), sp.Function("u12")(r)
    h_vec_mat = Matrix([
        [0, 0, u02 * sn1, 0],
        [0, 0, u12 * c1, 0],
        [u02 * sn1, u12 * c1, 0, 0],
        [0, 0, 0, 0],
    ])
    el_v, nat_v, dp_v = _derive_flat_el_and_natural_bcs(h_vec_mat, [u02, u12], coords, a_gf, c1, sn1)

    # Exact mu = 0 Jordan decaying basis for vector sector (general alpha_gf != 1)
    av, bv, cv, dv = symbols("av bv cv dv")
    er = sp.exp(-r)
    sub_vj = {u02: (av + cv * r) * er, u12: (bv + dv * r) * er}
    ev0 = expand(el_v["u02(r)"].subs(sub_vj).doit() / er)
    ev1 = expand(el_v["u12(r)"].subs(sub_vj).doit() / er)
    unk_v = (av, bv, cv, dv)
    m_vj = Matrix(4, 4, lambda i, j: expand(diff((ev0.coeff(r, 1), ev0.coeff(r, 0), ev1.coeff(r, 1), ev1.coeff(r, 0))[i], unk_v[j])))
    ns_vj = m_vj.nullspace()

    v_cols_i, v_cols_ii_lit, v_cols_ii_nat, v_cols_iii = [], [], [], []
    for vec in ns_vj:
        vs = {u02: (vec[0] + vec[2] * r) * er, u12: (vec[1] + vec[3] * r) * er}
        n02 = sp.cancel(nat_v["u02(r)"].subs(vs).doit().subs(r, 0))
        n12 = sp.cancel(nat_v["u12(r)"].subs(vs).doit().subs(r, 0))
        g2 = sp.cancel((diff(vs[u02], r) - vs[u12]).subs(r, 0))
        v_cols_i.append([sp.cancel(vs[u12].subs(r, 0)), g2])
        v_cols_ii_lit.append([sp.cancel(vs[u02].subs(r, 0)), sp.cancel(diff(vs[u12], r).subs(r, 0))])
        v_cols_ii_nat.append([sp.cancel(vs[u02].subs(r, 0)), n12])
        v_cols_iii.append([n02, n12])

    det_vec_j_i = factor(Matrix(v_cols_i).T.det())
    det_vec_j_ii_lit = factor(Matrix(v_cols_ii_lit).T.det())
    det_vec_j_ii_nat = factor(Matrix(v_cols_ii_nat).T.det())
    det_vec_j_iii = factor(Matrix(v_cols_iii).T.det())

    # Exact tangential-diffeomorphism nullmode of Type III vector block: v_2 = cos(x1) e^{-r} => (u02, u12) = (-1, 1) e^{-r}
    sub_v2_null = {u02: -er, u12: er}
    v2_null_el = [simplify(el_v[nm].subs(sub_v2_null).doit() / er) for nm in ("u02(r)", "u12(r)")]
    v2_null_type3 = [simplify(nat_v[nm].subs(sub_v2_null).doit() / er) for nm in ("u02(r)", "u12(r)")]
    v2_null_type2 = [simplify(sub_v2_null[u02].subs(r, 0)), simplify(nat_v["u12(r)"].subs(sub_v2_null).doit().subs(r, 0))]

    # Exact mu != 0 basis-invariant vector Lopatinskii ratios for all alpha_gf > 0
    a_s, b_s = symbols("a_s b_s")
    e_sr = sp.exp(-s * r)
    el_v_mu = [
        expand(el_v["u02(r)"].subs({u02: a_s * e_sr, u12: b_s * e_sr}).doit() / e_sr - mu * a_s),
        expand(el_v["u12(r)"].subs({u02: a_s * e_sr, u12: b_s * e_sr}).doit() / e_sr - mu * b_s),
    ]
    m_v_mu = Matrix(2, 2, lambda i, j: expand(diff(el_v_mu[i], (a_s, b_s)[j])))
    ns_v_s1 = m_v_mu.subs({s: s1, mu: 1 - s1**2}).applyfunc(simplify).nullspace()
    ns_v_s2 = m_v_mu.subs({s: s2, mu: (1 - s2**2) / a_gf}).applyfunc(simplify).nullspace()
    v_pair = [(ns_v_s1[0], s1), (ns_v_s2[0], s2)]
    det_v_basis = factor(Matrix([list(v) for v, _ in v_pair]).T.det())

    def _eval_vec_mu(vec: Matrix, sv: sp.Expr) -> dict[str, list[sp.Expr]]:
        vs = {u02: vec[0] * sp.exp(-sv * r), u12: vec[1] * sp.exp(-sv * r)}
        n02 = sp.cancel(nat_v["u02(r)"].subs(vs).doit().subs(r, 0))
        n12 = sp.cancel(nat_v["u12(r)"].subs(vs).doit().subs(r, 0))
        g2 = sp.cancel((diff(vs[u02], r) - vs[u12]).subs(r, 0))
        return {
            "I": [sp.cancel(vec[1]), g2],
            "II_lit": [sp.cancel(vec[0]), sp.cancel(-sv * vec[1])],
            "II_nat": [sp.cancel(vec[0]), n12],
            "III": [n02, n12],
        }

    vec_ratios_mu = {
        nm: factor(Matrix([_eval_vec_mu(v, sv)[nm] for v, sv in v_pair]).T.det() / det_v_basis)
        for nm in ("I", "II_lit", "II_nat", "III")
    }

    # 2. First-principles scalar sector (u00 cos, u01 sin, u11 cos, uT cos)
    u00, u01, u11, uT = [sp.Function(nm)(r) for nm in ("u00", "u01", "u11", "uT")]
    h_sc_mat = Matrix([
        [u00 * c1, u01 * sn1, 0, 0],
        [u01 * sn1, u11 * c1, 0, 0],
        [0, 0, uT * c1, 0],
        [0, 0, 0, uT * c1],
    ])
    el_s, nat_s, dp_s = _derive_flat_el_and_natural_bcs(h_sc_mat, [u00, u01, u11, uT], coords, a_gf, c1, sn1)

    # Exact mu = 0 Jordan decaying basis for scalar sector (general alpha_gf != 1)
    a0, a1, a2, aT, c0, c1s, c2s, cT = symbols("a0 a1 a2 aT c0 c1s c2s cT")
    unk_s = (a0, a1, a2, aT, c0, c1s, c2s, cT)
    sub_sj = {
        u00: (a0 + c0 * r) * er,
        u01: (a1 + c1s * r) * er,
        u11: (a2 + c2s * r) * er,
        uT: (aT + cT * r) * er,
    }
    eqs_sj = []
    for nm in ("u00(r)", "u01(r)", "u11(r)", "uT(r)"):
        ex = expand(el_s[nm].subs(sub_sj).doit() / er)
        eqs_sj.append(ex.coeff(r, 1))
        eqs_sj.append(ex.coeff(r, 0))
    m_sj = Matrix(8, 8, lambda i, j: expand(diff(eqs_sj[i], unk_s[j])))
    ns_sj = m_sj.nullspace()

    s_cols_i, s_cols_ii_nat, s_cols_ii_lit, s_cols_iii = [], [], [], []
    for vec in ns_sj:
        vs = {
            u00: (vec[0] + vec[4] * r) * er,
            u01: (vec[1] + vec[5] * r) * er,
            u11: (vec[2] + vec[6] * r) * er,
            uT: (vec[3] + vec[7] * r) * er,
        }
        nv = [sp.cancel(nat_s[nm].subs(vs).doit().subs(r, 0)) for nm in ("u00(r)", "u01(r)", "u11(r)", "uT(r)")]
        tr_s = vs[u00] + vs[u11] + 2 * vs[uT]
        g0 = sp.cancel((diff(vs[u00], r) + vs[u01] - R(1, 2) * diff(tr_s, r)).subs(r, 0))
        g1 = sp.cancel((diff(vs[u01], r) - vs[u11] + R(1, 2) * tr_s).subs(r, 0))
        s_cols_i.append([sp.cancel(vs[u11].subs(r, 0)), sp.cancel(vs[uT].subs(r, 0)), g0, g1])
        s_cols_ii_nat.append([sp.cancel(vs[u01].subs(r, 0)), nv[0], nv[2], nv[3]])
        s_cols_ii_lit.append([sp.cancel(vs[u01].subs(r, 0)), sp.cancel(diff(vs[u11], r).subs(r, 0)), sp.cancel(diff(vs[uT], r).subs(r, 0)), g0])
        s_cols_iii.append(nv)

    det_sc_j_i = factor(Matrix(s_cols_i).T.det())
    det_sc_j_ii_nat = factor(Matrix(s_cols_ii_nat).T.det())
    det_sc_j_ii_lit = factor(Matrix(s_cols_ii_lit).T.det())
    det_sc_j_iii = factor(Matrix(s_cols_iii).T.det())

    # Exact explicit nullmodes and negative controls at mu = 0 for ALL alpha_gf > 0:
    # (a) Normal diff v_0 = -cos(x1) e^{-r} => (u00, u01, u11, uT) = (2, 1, 0, 0) e^{-r}
    sub_v0 = {u00: 2 * er, u01: er, u11: sp.Integer(0), uT: sp.Integer(0)}
    v0_el = [simplify(el_s[nm].subs(sub_v0).doit() / er) for nm in ("u00(r)", "u01(r)", "u11(r)", "uT(r)")]
    tr_v0 = sub_v0[u00] + sub_v0[u11] + 2 * sub_v0[uT]
    v0_type1 = [
        simplify(sub_v0[u11].subs(r, 0)),
        simplify(sub_v0[uT].subs(r, 0)),
        simplify((diff(sub_v0[u00], r) + sub_v0[u01] - R(1, 2) * diff(tr_v0, r)).subs(r, 0)),
        simplify((diff(sub_v0[u01], r) - sub_v0[u11] + R(1, 2) * tr_v0).subs(r, 0)),
    ]
    v0_type3_neg_control = [simplify(nat_s[nm].subs(sub_v0).doit() / er) for nm in ("u00(r)", "u01(r)", "u11(r)", "uT(r)")]

    # (b) Tangential diff v_1 = sin(x1) e^{-r} => (u00, u01, u11, uT) = (0, -1, 2, 0) e^{-r}
    sub_v1 = {u00: sp.Integer(0), u01: -er, u11: 2 * er, uT: sp.Integer(0)}
    v1_el = [simplify(el_s[nm].subs(sub_v1).doit() / er) for nm in ("u00(r)", "u01(r)", "u11(r)", "uT(r)")]
    v1_type3 = [simplify(nat_s[nm].subs(sub_v1).doit() / er) for nm in ("u00(r)", "u01(r)", "u11(r)", "uT(r)")]

    # Exact mu != 0 basis-invariant scalar Lopatinskii ratios for all alpha_gf > 0
    # Use real-Fourier (u00, u01, u11, uT) with DeWitt weights (1/2, 1, 1/2, 1) -> G_DW on (u00, u01, u11, uT)
    p_sc = [-s, sp.I, sp.Integer(0), sp.Integer(0)]
    q0, q1, q2, qT = symbols("q0 q1 q2 qT")
    h_sc_c = Matrix([[q0, -sp.I * q1, 0, 0], [-sp.I * q1, q2, 0, 0], [0, 0, qT, 0], [0, 0, 0, qT]])
    tr_c = q0 + q2 + 2 * qT
    k_sc_c = (1 - s**2 - mu) * (h_sc_c - R(1, 2) * tr_c * sp.eye(4)) + 2 * (1 / a_gf - 1) * _apply_gdg_momentum(
        h_sc_c, p_sc, sp.Integer(0)
    )
    sc_eqs_mu = (k_sc_c[0, 0], sp.I * k_sc_c[0, 1], k_sc_c[1, 1], k_sc_c[2, 2])
    m4_mu = Matrix(4, 4, lambda i, j: expand(diff(sc_eqs_mu[i], (q0, q1, q2, qT)[j])))
    ns4_s1 = m4_mu.subs({s: s1, mu: 1 - s1**2}).applyfunc(expand).nullspace()
    ns4_s2 = m4_mu.subs({s: s2, mu: (1 - s2**2) / a_gf}).applyfunc(expand).nullspace()
    sc_quad = [(v, s1) for v in ns4_s1] + [(v, s2) for v in ns4_s2]
    det_sc_basis = factor(Matrix([list(v) for v, _ in sc_quad]).T.det())

    def _eval_sc_mu(vec: Matrix, sv: sp.Expr) -> dict[str, list[sp.Expr]]:
        vs = {
            u00: vec[0] * sp.exp(-sv * r),
            u01: vec[1] * sp.exp(-sv * r),
            u11: vec[2] * sp.exp(-sv * r),
            uT: vec[3] * sp.exp(-sv * r),
        }
        nv = [sp.cancel(nat_s[nm].subs(vs).doit().subs(r, 0)) for nm in ("u00(r)", "u01(r)", "u11(r)", "uT(r)")]
        tr_v = vec[0] + vec[2] + 2 * vec[3]
        g0 = sp.cancel(-sv * vec[0] + vec[1] + R(1, 2) * sv * tr_v)
        g1 = sp.cancel(-sv * vec[1] - vec[2] + R(1, 2) * tr_v)
        return {
            "I": [sp.cancel(vec[2]), sp.cancel(vec[3]), g0, g1],
            "II_nat": [sp.cancel(vec[1]), nv[0], nv[2], nv[3]],
            "II_lit": [sp.cancel(vec[1]), sp.cancel(-sv * vec[2]), sp.cancel(-sv * vec[3]), g0],
            "III": nv,
        }

    sc_ratios_mu = {
        nm: factor(Matrix([_eval_sc_mu(v, sv)[nm] for v, sv in sc_quad]).T.det() / det_sc_basis)
        for nm in ("I", "II_nat", "II_lit", "III")
    }

    # Exact alpha_gf = 1 (s1 = s2 = s) evaluations (no Jordan degeneracy)
    det_a1_sc_i = factor(sc_ratios_mu["I"].subs({a_gf: 1, s1: s, s2: s}))
    det_a1_sc_ii_nat = factor(sc_ratios_mu["II_nat"].subs({a_gf: 1, s1: s, s2: s}))
    det_a1_sc_ii_lit = factor(sc_ratios_mu["II_lit"].subs({a_gf: 1, s1: s, s2: s}))
    det_a1_sc_iii = factor(sc_ratios_mu["III"].subs({a_gf: 1, s1: s, s2: s}))

    # 3. Bulk-elliptic two-parameter point (alpha_gf, beta_gf) = (2, 1/4) at mu = 0:
    #    Verify that Type I and Type III STILL fail Lopatinskii-Shapiro at mu = 0 (via degree-2 Jordan chain),
    #    while Type II natural passes and the traceless vector block is identically beta-independent.
    el_s_2q, nat_s_2q, dp_s_2q = _derive_flat_el_and_natural_bcs(
        h_sc_mat, [u00, u01, u11, uT], coords, sp.Integer(2), c1, sn1, beta_val=R(1, 4)
    )
    unk_2q = symbols("p0 p1 p2 pT q0j q1j q2j qTj r0j r1j r2j rTj")
    sub_2q = {
        u00: (unk_2q[0] + unk_2q[4] * r + unk_2q[8] * r**2) * er,
        u01: (unk_2q[1] + unk_2q[5] * r + unk_2q[9] * r**2) * er,
        u11: (unk_2q[2] + unk_2q[6] * r + unk_2q[10] * r**2) * er,
        uT: (unk_2q[3] + unk_2q[7] * r + unk_2q[11] * r**2) * er,
    }
    eqs_2q = []
    for nm in ("u00(r)", "u01(r)", "u11(r)", "uT(r)"):
        ex = expand(el_s_2q[nm].subs(sub_2q).doit() / er)
        eqs_2q.extend([ex.coeff(r, 2), ex.coeff(r, 1), ex.coeff(r, 0)])
    m_2q = Matrix(12, 12, lambda i, j: expand(diff(eqs_2q[i], unk_2q[j])))
    ns_2q = m_2q.nullspace()
    s2q_cols_i, s2q_cols_ii_nat, s2q_cols_iii = [], [], []
    for vec in ns_2q:
        vs = {
            u00: (vec[0] + vec[4] * r + vec[8] * r**2) * er,
            u01: (vec[1] + vec[5] * r + vec[9] * r**2) * er,
            u11: (vec[2] + vec[6] * r + vec[10] * r**2) * er,
            uT: (vec[3] + vec[7] * r + vec[11] * r**2) * er,
        }
        nv = [sp.cancel(nat_s_2q[nm].subs(vs).doit().subs(r, 0)) for nm in ("u00(r)", "u01(r)", "u11(r)", "uT(r)")]
        tr_s = vs[u00] + vs[u11] + 2 * vs[uT]
        g0 = sp.cancel((diff(vs[u00], r) + vs[u01] - R(3, 4) * diff(tr_s, r)).subs(r, 0))
        g1 = sp.cancel((diff(vs[u01], r) - vs[u11] + R(3, 4) * tr_s).subs(r, 0))
        s2q_cols_i.append([sp.cancel(vs[u11].subs(r, 0)), sp.cancel(vs[uT].subs(r, 0)), g0, g1])
        s2q_cols_ii_nat.append([sp.cancel(vs[u01].subs(r, 0)), nv[0], nv[2], nv[3]])
        s2q_cols_iii.append(nv)
    det_sc_2q_i = factor(Matrix(s2q_cols_i).T.det())
    det_sc_2q_ii_nat = factor(Matrix(s2q_cols_ii_nat).T.det())
    det_sc_2q_iii = factor(Matrix(s2q_cols_iii).T.det())
    vec_tr_zero = trace(h_vec_mat)

    # 4. Avramidi-Esposito Type I oblique tangential matrix i*Gamma^1 on (h00, h01) for general beta
    # G_{beta,0} = (1/2 - beta) d_r h00 + i k h01 = 0 => d_r h00 + (2 i / (1 - 2 beta)) k h01 = 0
    # G_{beta,1} = d_r h01 - i (1/2 + beta) k h00 = 0
    i_gamma_1 = Matrix([
        [0, 2 * sp.I / (1 - 2 * b_gf)],
        [-sp.I * (R(1, 2) + b_gf), 0],
    ])
    oblique_eigs = list(i_gamma_1.eigenvals().keys())
    oblique_det_s = factor((-s * sp.eye(2) + i_gamma_1).det())
    oblique_min_lap_mu_root = simplify(sp.solve(oblique_det_s.subs(s**2, 1 - mu), mu)[0])

    return {
        "symbols": (a_gf, b_gf, s, s1, s2, mu),
        "dp_v": dp_v,
        "dp_s": dp_s,
        "nat_v": nat_v,
        "nat_s": nat_s,
        "dim_vec_jordan": len(ns_vj),
        "dim_sc_jordan": len(ns_sj),
        "det_vec_j_i": det_vec_j_i,
        "det_vec_j_ii_lit": det_vec_j_ii_lit,
        "det_vec_j_ii_nat": det_vec_j_ii_nat,
        "det_vec_j_iii": det_vec_j_iii,
        "det_sc_j_i": det_sc_j_i,
        "det_sc_j_ii_nat": det_sc_j_ii_nat,
        "det_sc_j_ii_lit": det_sc_j_ii_lit,
        "det_sc_j_iii": det_sc_j_iii,
        "v2_null_el": v2_null_el,
        "v2_null_type3": v2_null_type3,
        "v2_null_type2": v2_null_type2,
        "v0_el": v0_el,
        "v0_type1": v0_type1,
        "v0_type3_neg_control": v0_type3_neg_control,
        "v1_el": v1_el,
        "v1_type3": v1_type3,
        "vec_ratios_mu": vec_ratios_mu,
        "sc_ratios_mu": sc_ratios_mu,
        "det_a1_sc_i": det_a1_sc_i,
        "det_a1_sc_ii_nat": det_a1_sc_ii_nat,
        "det_a1_sc_ii_lit": det_a1_sc_ii_lit,
        "det_a1_sc_iii": det_a1_sc_iii,
        "dp_s_2q": dp_s_2q,
        "dim_sc_jordan_2q": len(ns_2q),
        "det_sc_2q_i": det_sc_2q_i,
        "det_sc_2q_ii_nat": det_sc_2q_ii_nat,
        "det_sc_2q_iii": det_sc_2q_iii,
        "vec_tr_zero": vec_tr_zero,
        "i_gamma_1": i_gamma_1,
        "oblique_eigs": oblique_eigs,
        "oblique_det_s": oblique_det_s,
        "oblique_min_lap_mu_root": oblique_min_lap_mu_root,
    }


def _mp_nullspace_vectors(mat: mp.matrix, expected_dim: int) -> list[list[mp.mpc]]:
    """Compute nullspace basis vectors of a square mpmath matrix via pivoted RREF."""
    n = mat.rows
    a = mat.copy()
    piv_cols: list[int] = []
    row = 0
    for col in range(n):
        if row >= n:
            break
        best_r = max(range(row, n), key=lambda r_i: abs(a[r_i, col]))
        if abs(a[best_r, col]) < mp.mpf("1e-20"):
            continue
        if best_r != row:
            for c_i in range(col, n):
                a[row, c_i], a[best_r, c_i] = a[best_r, c_i], a[row, c_i]
        piv = a[row, col]
        for c_i in range(col, n):
            a[row, c_i] /= piv
        for r_i in range(n):
            if r_i != row and abs(a[r_i, col]) > mp.mpf("1e-34"):
                fac = a[r_i, col]
                for c_i in range(col, n):
                    a[r_i, c_i] -= fac * a[row, c_i]
        piv_cols.append(col)
        row += 1
    free_cols = [c for c in range(n) if c not in piv_cols]
    if len(free_cols) != expected_dim:
        raise RuntimeError(f"Expected nullspace dim {expected_dim}, got {len(free_cols)}")
    vecs: list[list[mp.mpc]] = []
    for fc in free_cols:
        v = [mp.mpc(0)] * n
        v[fc] = mp.mpc(1)
        for r_idx, pc in enumerate(piv_cols):
            v[pc] = -a[r_idx, fc]
        vecs.append(v)
    return vecs


def verify_35dps_lopatinskii_and_bulk_eigenvalues() -> dict[str, object]:
    """Independent 35-dps mpmath verification (zero SymPy/NumPy) of:
    1. Type I / Type II (natural & literal) / Type III scalar and vector normalized
       Lopatinskii-Shapiro determinants across alpha_gf in {1/2, 2, 5}, complex spectral
       rays mu in {-1, i, -1+i}, and small-negative mu -> 0^- scaling {-1e-6, -1e-12}.
    2. Full 10x10 bulk eigenvalues of G_DW^{-1} sigma_2(K_{alpha_gf, beta_gf})(p) at unit bulk
       momentum p = (3/5, 4/5, 0, 0) across alpha_gf = 1, beta in {0, 1/4, -1/4, 1/2, 1}
       and the bulk-elliptic two-parameter positive control (alpha_gf, beta_gf) = (2, 1/4).
    """
    prev_dps = mp.mp.dps
    mp.mp.dps = 35
    try:
        # 1. Lopatinskii-Shapiro 35-dps matrix verification
        def build_sc_pencil_mp(sv: mp.mpc, a_v: mp.mpf, mu_v: mp.mpc) -> mp.matrix:
            p = [-sv, mp.mpc(0, 1), mp.mpc(0), mp.mpc(0)]
            m = mp.matrix(4, 4)
            for j in range(4):
                h = [[mp.mpc(0)] * 4 for _ in range(4)]
                if j == 0:
                    h[0][0] = mp.mpc(1)
                elif j == 1:
                    h[0][1] = mp.mpc(0, -1)
                    h[1][0] = mp.mpc(0, -1)
                elif j == 2:
                    h[1][1] = mp.mpc(1)
                else:
                    h[2][2] = mp.mpc(1)
                    h[3][3] = mp.mpc(1)
                tr_h = h[0][0] + h[1][1] + h[2][2] + h[3][3]
                gv = [
                    sum(p[nu] * h[mi][nu] for nu in range(4)) - mp.mpf("0.5") * p[mi] * tr_h
                    for mi in range(4)
                ]
                dw = sum(p[mi] * gv[mi] for mi in range(4))
                c_k = 1 - sv**2 - mu_v
                c_g = 2 * (1 / a_v - 1)
                res_h = [[mp.mpc(0)] * 4 for _ in range(4)]
                for a_i in range(4):
                    for b_i in range(4):
                        d_ab = mp.mpf(1) if a_i == b_i else mp.mpf(0)
                        gdg_ab = -mp.mpf("0.5") * (p[a_i] * gv[b_i] + p[b_i] * gv[a_i]) + mp.mpf("0.5") * d_ab * dw
                        res_h[a_i][b_i] = c_k * (h[a_i][b_i] - mp.mpf("0.5") * tr_h * d_ab) + c_g * gdg_ab
                m[0, j] = res_h[0][0]
                m[1, j] = mp.mpc(0, 1) * res_h[0][1]
                m[2, j] = res_h[1][1]
                m[3, j] = res_h[2][2]
            return m

        def build_vec_pencil_mp(sv: mp.mpc, a_v: mp.mpf, mu_v: mp.mpc) -> mp.matrix:
            return mp.matrix([
                [1 - sv**2 / a_v - mu_v, (1 - 1 / a_v) * sv],
                [-(1 - 1 / a_v) * sv, 1 / a_v - sv**2 - mu_v],
            ])

        alpha_vals = (mp.mpf("0.5"), mp.mpf("2"), mp.mpf("5"))
        mu_rays = (mp.mpc(-1), mp.mpc(0, 1), mp.mpc(-1, 1))
        mu_small = (mp.mpc("-1e-6"), mp.mpc("-1e-12"))

        max_err_sc_rays = {"I": mp.mpf(0), "II_nat": mp.mpf(0), "II_lit": mp.mpf(0), "III": mp.mpf(0)}
        max_err_vec_rays = {"I": mp.mpf(0), "II_nat": mp.mpf(0), "II_lit": mp.mpf(0), "III": mp.mpf(0)}
        max_err_sc_small = {"I": mp.mpf(0), "II_nat": mp.mpf(0), "II_lit": mp.mpf(0), "III": mp.mpf(0)}
        max_err_vec_small = {"I": mp.mpf(0), "II_nat": mp.mpf(0), "II_lit": mp.mpf(0), "III": mp.mpf(0)}
        mu0_scaling: dict[str, dict[str, float]] = {}

        for a_v in alpha_vals:
            a_key = f"alpha={mp.nstr(a_v, 4)}"
            small_vals: dict[str, list[mp.mpf]] = {k: [] for k in ("sc_I", "sc_II_nat", "sc_III", "vec_I", "vec_II_nat", "vec_III")}
            for mu_v in mu_rays + mu_small:
                sv1 = mp.sqrt(1 - mu_v)
                sv2 = mp.sqrt(1 - a_v * mu_v)

                # Scalar 4x4 nullspace & normalized Lopatinskii ratios
                v_sc1 = _mp_nullspace_vectors(build_sc_pencil_mp(sv1, a_v, mu_v), 2)
                v_sc2 = _mp_nullspace_vectors(build_sc_pencil_mp(sv2, a_v, mu_v), 2)
                cols_sc = [(v, sv1) for v in v_sc1] + [(v, sv2) for v in v_sc2]
                v_mat_sc = mp.matrix([[v[i] for v, _ in cols_sc] for i in range(4)])
                det_v_sc = mp.det(v_mat_sc)

                b_sc = {nm: mp.matrix(4, 4) for nm in ("I", "II_nat", "II_lit", "III")}
                for col_i, (vec, sv) in enumerate(cols_sc):
                    u00_v, u01_v, u11_v, uT_v = vec
                    d00, d01, d11, dT = -sv * u00_v, -sv * u01_v, -sv * u11_v, -sv * uT_v
                    tr_v = u00_v + u11_v + 2 * uT_v
                    dtr_v = d00 + d11 + 2 * dT
                    g0 = d00 + u01_v - mp.mpf("0.5") * dtr_v
                    g1 = d01 - u11_v + mp.mpf("0.5") * tr_v
                    n00 = (-2 * u01_v - d00 + d11 + 2 * dT) / (4 * a_v)
                    n01 = (-mp.mpf("0.5") * u00_v + mp.mpf("0.5") * u11_v - uT_v - d01) / a_v
                    n11 = (4 * a_v * dT + 2 * u01_v + d00 - d11 - 2 * dT) / (4 * a_v)
                    nT = (a_v * (-2 * u01_v + d11 + dT) + u01_v + mp.mpf("0.5") * d00 - mp.mpf("0.5") * d11 - dT) / a_v
                    rows = {
                        "I": (u11_v, uT_v, g0, g1),
                        "II_nat": (u01_v, n00, n11, nT),
                        "II_lit": (u01_v, d11, dT, g0),
                        "III": (n00, n01, n11, nT),
                    }
                    for nm, r_vals in rows.items():
                        for r_i in range(4):
                            b_sc[nm][r_i, col_i] = r_vals[r_i]

                exact_sc = {
                    "I": (sv2**2 - 1) / 2,
                    "II_nat": (sv1**2 * sv2) / (4 * a_v),
                    "II_lit": (sv1**2 * sv2) / 2,
                    "III": -(sv1**2 * (sv2**2 - 1)) / (4 * a_v**2),
                }
                for nm in ("I", "II_nat", "II_lit", "III"):
                    ratio = mp.det(b_sc[nm]) / det_v_sc
                    err = abs(ratio - exact_sc[nm])
                    target_sc = max_err_sc_small if mu_v in mu_small else max_err_sc_rays
                    if err > target_sc[nm]:
                        target_sc[nm] = err
                    if mu_v in mu_small and nm in ("I", "II_nat", "III"):
                        small_vals[f"sc_{nm}"].append(abs(ratio))

                # Vector 2x2 nullspace & normalized Lopatinskii ratios
                v_vc1 = _mp_nullspace_vectors(build_vec_pencil_mp(sv1, a_v, mu_v), 1)
                v_vc2 = _mp_nullspace_vectors(build_vec_pencil_mp(sv2, a_v, mu_v), 1)
                cols_vc = [(v_vc1[0], sv1), (v_vc2[0], sv2)]
                v_mat_vc = mp.matrix([[v[i] for v, _ in cols_vc] for i in range(2)])
                det_v_vc = mp.det(v_mat_vc)

                b_vc = {nm: mp.matrix(2, 2) for nm in ("I", "II_nat", "II_lit", "III")}
                for col_i, (vec, sv) in enumerate(cols_vc):
                    u02_v, u12_v = vec
                    du02, du12 = -sv * u02_v, -sv * u12_v
                    g2 = du02 - u12_v
                    n02 = (u12_v - du02) / a_v
                    n12 = u02_v - du12
                    rows_v = {
                        "I": (u12_v, g2),
                        "II_nat": (u02_v, n12),
                        "II_lit": (u02_v, du12),
                        "III": (n02, n12),
                    }
                    for nm, r_vals in rows_v.items():
                        b_vc[nm][0, col_i] = r_vals[0]
                        b_vc[nm][1, col_i] = r_vals[1]

                denom_v = sv1 * sv2 - 1
                exact_vc = {
                    "I": sv1 * (sv2**2 - 1) / denom_v,
                    "II_nat": sv2 * (sv1**2 - 1) / denom_v,
                    "II_lit": -sv2 * (sv1**2 - 1) / denom_v,
                    "III": (sv1**2 - 1) * (sv2**2 - 1) / (a_v * denom_v),
                }
                for nm in ("I", "II_nat", "II_lit", "III"):
                    ratio_v = mp.det(b_vc[nm]) / det_v_vc
                    err_v = abs(ratio_v - exact_vc[nm])
                    target_vc = max_err_vec_small if mu_v in mu_small else max_err_vec_rays
                    if err_v > target_vc[nm]:
                        target_vc[nm] = err_v
                    if mu_v in mu_small and nm in ("I", "II_nat", "III"):
                        small_vals[f"vec_{nm}"].append(abs(ratio_v))

            mu0_scaling[a_key] = {
                "sc_I_ratio_1e6": float(small_vals["sc_I"][0] / small_vals["sc_I"][1]),
                "sc_III_ratio_1e6": float(small_vals["sc_III"][0] / small_vals["sc_III"][1]),
                "vec_III_ratio_1e6": float(small_vals["vec_III"][0] / small_vals["vec_III"][1]),
                "sc_II_nat_at_1e_12": float(small_vals["sc_II_nat"][1]),
                "vec_II_nat_at_1e_12": float(small_vals["vec_II_nat"][1]),
                "vec_I_at_1e_12": float(small_vals["vec_I"][1]),
            }

        # 2. Full 10x10 bulk eigenvalues of G_DW^{-1} sigma_2(K_{1, beta})(p) at unit real momentum p = (3/5, 4/5, 0, 0)
        p_bulk = [mp.mpf("0.6"), mp.mpf("0.8"), mp.mpf(0), mp.mpf(0)]
        # Build basis and 10x10 G_DW purely in mpmath
        basis_mp = []
        for a_i, b_i in _SYM2_PAIRS:
            mat = [[mp.mpf(0)] * 4 for _ in range(4)]
            mat[a_i][b_i] = mp.mpf(1)
            mat[b_i][a_i] = mp.mpf(1)
            basis_mp.append(mat)

        def tr4(m4: list[list[mp.mpc]]) -> mp.mpc:
            return m4[0][0] + m4[1][1] + m4[2][2] + m4[3][3]

        def inner4(m_a: list[list[mp.mpc]], m_b: list[list[mp.mpc]]) -> mp.mpc:
            return sum(m_a[i][j] * m_b[i][j] for i in range(4) for j in range(4))

        g_dw_mp = mp.matrix(10, 10)
        for i in range(10):
            for j in range(10):
                tr_j = tr4(basis_mp[j])
                dw_j = [[basis_mp[j][a_i][b_i] - mp.mpf("0.5") * tr_j * (1 if a_i == b_i else 0) for b_i in range(4)] for a_i in range(4)]
                g_dw_mp[i, j] = inner4(basis_mp[i], dw_j)
        g_dw_inv_mp = g_dw_mp ** (-1)

        def build_bulk_op_mp(alpha_v: mp.mpf, beta_v: mp.mpf) -> mp.matrix:
            p_i = [mp.mpc(0, pk) for pk in p_bulk]  # nabla_mu -> i p_mu
            p_sq = sum(pk**2 for pk in p_bulk)
            m_k = mp.matrix(10, 10)
            for j in range(10):
                h = basis_mp[j]
                tr_h = tr4(h)

                def gdg_col(bv: mp.mpf) -> list[list[mp.mpc]]:
                    gv = [sum(p_i[nu] * h[mi][nu] for nu in range(4)) - (mp.mpf("0.5") + bv) * p_i[mi] * tr_h for mi in range(4)]
                    dw = sum(p_i[mi] * gv[mi] for mi in range(4))
                    return [
                        [
                            -mp.mpf("0.5") * (p_i[a_i] * gv[b_i] + p_i[b_i] * gv[a_i])
                            + (mp.mpf("0.5") + bv) * (1 if a_i == b_i else 0) * dw
                            for b_i in range(4)
                        ]
                        for a_i in range(4)
                    ]

                g0 = gdg_col(mp.mpf(0))
                gb = gdg_col(beta_v)
                res = [
                    [
                        p_sq * (h[a_i][b_i] - mp.mpf("0.5") * tr_h * (1 if a_i == b_i else 0))
                        - 2 * g0[a_i][b_i]
                        + (2 / alpha_v) * gb[a_i][b_i]
                        for b_i in range(4)
                    ]
                    for a_i in range(4)
                ]
                for i in range(10):
                    m_k[i, j] = inner4(basis_mp[i], res)
            return g_dw_inv_mp * m_k

        bulk_benchmarks: dict[str, dict[str, object]] = {}
        for label, av, bv, expected_all, check_eigs in (
            ("beta_0", mp.mpf(1), mp.mpf(0), [mp.mpc(1)] * 10, [mp.mpc(1), mp.mpc(1)]),
            (
                "beta_quarter",
                mp.mpf(1),
                mp.mpf("0.25"),
                [mp.mpc(1)] * 8 + [mp.mpc("0.25", -mp.sqrt(3) / 4), mp.mpc("0.25", mp.sqrt(3) / 4)],
                [mp.mpc("0.25", -mp.sqrt(3) / 4), mp.mpc("0.25", mp.sqrt(3) / 4)],
            ),
            (
                "beta_neg_quarter",
                mp.mpf(1),
                mp.mpf("-0.25"),
                [mp.mpc(1)] * 8 + [mp.mpc("1.25", -mp.sqrt(11) / 4), mp.mpc("1.25", mp.sqrt(11) / 4)],
                [mp.mpc("1.25", -mp.sqrt(11) / 4), mp.mpc("1.25", mp.sqrt(11) / 4)],
            ),
            ("beta_half", mp.mpf(1), mp.mpf("0.5"), [mp.mpc(1)] * 8 + [mp.mpc(-2), mp.mpc(0)], [mp.mpc(-2), mp.mpc(0)]),
            (
                "beta_one",
                mp.mpf(1),
                mp.mpf(1),
                [mp.mpc(1)] * 8 + [mp.mpc(-5 - 2 * mp.sqrt(6)), mp.mpc(-5 + 2 * mp.sqrt(6))],
                [mp.mpc(-5 - 2 * mp.sqrt(6)), mp.mpc(-5 + 2 * mp.sqrt(6))],
            ),
            (
                "alpha2_beta_quarter",
                mp.mpf(2),
                mp.mpf("0.25"),
                [mp.mpc("0.25")] + [mp.mpc("0.5")] * 4 + [mp.mpc(1)] * 5,
                [mp.mpc("0.25"), mp.mpc("0.5")],
            ),
        ):
            op_m = build_bulk_op_mp(av, bv)
            eigs = mp.eig(op_m, left=False, right=False)
            # Match sorted eigenvalues by (Re, Im)
            eigs_sorted = sorted(eigs, key=lambda z: (float(mp.re(z)), float(mp.im(z))))
            exp_sorted = sorted(expected_all, key=lambda z: (float(mp.re(z)), float(mp.im(z))))
            max_eig_err = max(abs(a_e - b_e) for a_e, b_e in zip(eigs_sorted, exp_sorted))
            # Independent determinant check det(op_m - lam I) == 0 on the nontrivial scalar roots
            det_res = max(abs(mp.det(op_m - lam * mp.eye(10))) for lam in check_eigs)
            bulk_benchmarks[label] = {
                "max_eig_err": float(max_eig_err),
                "char_det_residual": float(det_res),
                "nontrivial_pair": [(float(mp.re(z)), float(mp.im(z))) for z in check_eigs],
            }

        return {
            "max_err_sc_rays": {k: float(v) for k, v in max_err_sc_rays.items()},
            "max_err_vec_rays": {k: float(v) for k, v in max_err_vec_rays.items()},
            "max_err_sc_small": {k: float(v) for k, v in max_err_sc_small.items()},
            "max_err_vec_small": {k: float(v) for k, v in max_err_vec_small.items()},
            "mu0_scaling": mu0_scaling,
            "bulk_benchmarks": bulk_benchmarks,
        }
    finally:
        mp.mp.dps = prev_dps


def flat_cone_arbitrary_k_natural_bcs_and_chc_controls() -> dict[str, object]:
    """Derive exact arbitrary-k_int (k_int in Z) natural BCs of I_EH + I_GHY + I_gf - alpha*s
    on the flat excised cone g_0 = diag(1, (alpha*r)^2, 1, 1) (r >= eps), proving strict
    geometric alpha-independence ((1 - alpha d_alpha) a_4^{bdy}|_{alpha=1} = 0 for any local
    strongly elliptic geometric BC), paired with Ch.C inconsistent-brane controls (injecting
    Schwarzschild tr E_C = -4 externally into the flat-cone scalar Robin coefficient).
    """
    r, tau, x2, x3 = symbols("r tau x2 x3", real=True)
    alpha = symbols("alpha", positive=True)
    k_int = symbols("k_int", integer=True)
    f = alpha * r
    ck, sk = cos(k_int * tau), sin(k_int * tau)
    coords = (r, tau, x2, x3)

    def _cone_lagrangian_parts(g1: Matrix, use_trig: bool) -> tuple[sp.Expr, sp.Expr, sp.Expr]:
        zero = sp.Integer(0)
        g0 = Matrix.diag(1, f**2, 1, 1)
        g0inv = Matrix.diag(1, 1 / f**2, 1, 1)
        g1_up = (g0inv * g1 * g0inv).applyfunc(expand)
        g2_up = (g0inv * g1 * g0inv * g1 * g0inv).applyfunc(expand)
        ginv = [[(g0inv[i, j], -g1_up[i, j], g2_up[i, j]) for j in range(4)] for i in range(4)]

        # Exact O(e^2) Christoffel symbols on cone g0 = diag(1, f^2, 1, 1)
        ch = [[[(zero, zero, zero) for _ in range(4)] for _ in range(4)] for _ in range(4)]
        for a in range(4):
            for b in range(4):
                for c in range(b, 4):
                    acc = [zero, zero, zero]
                    for m in range(4):
                        dg0 = diff(g0[m, c], coords[b]) + diff(g0[m, b], coords[c]) - diff(g0[b, c], coords[m])
                        dg1 = diff(g1[m, c], coords[b]) + diff(g1[m, b], coords[c]) - diff(g1[b, c], coords[m])
                        if dg0 == 0 and dg1 == 0:
                            continue
                        prod = _mul2(ginv[a][m], (dg0, dg1, zero))
                        for k in range(3):
                            if prod[k] != 0:
                                acc[k] += R(1, 2) * prod[k]
                    tup = (expand(acc[0]), expand(acc[1]), expand(acc[2]))
                    ch[a][b][c] = ch[a][c][b] = tup

        # Ricci scalar R = (0, R1, R2) (flat cone background has R0 == 0)
        r_sc = [zero, zero, zero]
        for b in range(4):
            for d in range(4):
                if ginv[b][d] == (zero, zero, zero):
                    continue
                ric = [zero, zero, zero]
                for a in range(4):
                    for k in range(3):
                        if ch[a][b][d][k] != 0:
                            ric[k] += diff(ch[a][b][d][k], coords[a])
                        if ch[a][b][a][k] != 0:
                            ric[k] -= diff(ch[a][b][a][k], coords[d])
                    for m in range(4):
                        p1 = _mul2(ch[a][a][m], ch[m][b][d])
                        p2 = _mul2(ch[a][b][m], ch[m][a][d])
                        for k in range(3):
                            if p1[k] != 0:
                                ric[k] += p1[k]
                            if p2[k] != 0:
                                ric[k] -= p2[k]
                term = _mul2(ginv[b][d], (ric[0], ric[1], ric[2]))
                for k in range(3):
                    if term[k] != 0:
                        r_sc[k] += term[k]

        m_mat = (g0inv * g1).applyfunc(expand)
        tr_m = trace(m_mat)
        tr_m2 = trace(m_mat * m_mat)
        sqrt_g = (f, f * R(1, 2) * tr_m, f * (R(1, 8) * tr_m**2 - R(1, 4) * tr_m2))
        l_eh = expand(-_mul2(sqrt_g, (r_sc[0], r_sc[1], r_sc[2]))[2])

        dh = [[[zero] * 4 for _ in range(4)] for _ in range(4)]
        for c in range(4):
            for a in range(4):
                for b in range(4):
                    val = diff(g1[a, b], coords[c])
                    for m in range(4):
                        if ch[m][c][a][0] != 0:
                            val -= ch[m][c][a][0] * g1[m, b]
                        if ch[m][c][b][0] != 0:
                            val -= ch[m][c][b][0] * g1[a, m]
                    dh[c][a][b] = expand(val)
        g_v = [
            expand(sum(g0inv[c, d] * (dh[c][a][d] - R(1, 2) * dh[a][c][d]) for c in range(4) for d in range(4) if g0inv[c, d] != 0))
            for a in range(4)
        ]
        l_gf = expand(R(1, 2) * f * sum(g0inv[a, a] * g_v[a] ** 2 for a in range(4)))

        grr1, grr2 = ginv[0][0][1], ginv[0][0][2]
        s_grr = (sp.Integer(1), R(1, 2) * grr1, R(1, 2) * grr2 - R(1, 8) * grr1**2)
        i_grr = (sp.Integer(1), -R(1, 2) * grr1, -R(1, 2) * grr2 + R(3, 8) * grr1**2)
        div_n = [zero, zero, zero]
        for m in range(4):
            vm = _mul2(_mul2(sqrt_g, ginv[0][m]), i_grr)
            for k in range(3):
                if vm[k] != 0:
                    div_n[k] += diff(vm[k], coords[m])
        b_ghy = expand(2 * _mul2(s_grr, (div_n[0], div_n[1], div_n[2]))[2])

        dq1 = g1[2, 2] + g1[3, 3]
        dq2 = g1[2, 2] * g1[3, 3] - g1[2, 3] ** 2
        sqrt_q_c2 = expand(R(1, 2) * dq2 - R(1, 8) * dq1**2)

        if use_trig:
            def avg(ex: sp.Expr) -> sp.Expr:
                z = sp.Symbol("_zt")
                exz = expand(ex.subs({ck: (z + 1 / z) / 2, sk: (z - 1 / z) / (2 * sp.I)}))
                return expand(exz.coeff(z, 0))
            return expand(avg(l_eh) + avg(l_gf)), avg(b_ghy), avg(sqrt_q_c2)
        return expand(l_eh + l_gf), b_ghy, sqrt_q_c2

    def _cone_bcs_from_parts(
        l_tot: sp.Expr, b_ghy_p: sp.Expr, sqrt_q_p: sp.Expr, fields: list[sp.Expr], brane_factor: sp.Expr
    ) -> tuple[dict[str, sp.Expr], dict[str, sp.Expr]]:
        b_tot = expand(b_ghy_p + brane_factor * sqrt_q_p)
        bcs_out: dict[str, sp.Expr] = {}
        dp_out: dict[str, sp.Expr] = {}
        for qf in fields:
            qp = diff(qf, r)
            qpp = diff(qf, r, 2)
            dp_out[str(qf)] = expand(-diff(l_tot, qpp) + diff(b_tot, qp))
            bcs_out[str(qf)] = expand(-(diff(l_tot, qp) - diff(diff(l_tot, qpp), r)) + diff(b_tot, qf))
        return bcs_out, dp_out

    # 1. Arbitrary-k Ch.A + transverse trace (uA, vA, cA) with consistent fixed-area brane -2*alpha*sqrt(q)
    uA, vA, cA = [sp.Function(nm)(r) for nm in ("uA", "vA", "cA")]
    h_a = Matrix([
        [uA * ck, f * vA * sk, 0, 0],
        [f * vA * sk, -f**2 * uA * ck, 0, 0],
        [0, 0, cA * ck, 0],
        [0, 0, 0, cA * ck],
    ])
    la_tot, ba_ghy, sqa = _cone_lagrangian_parts(h_a, use_trig=True)
    bcs_a, dp_a = _cone_bcs_from_parts(la_tot, ba_ghy, sqa, [uA, vA, cA], -2 * alpha)

    # Rewrite in orthonormal tangential derivative D1 = k_int / (alpha * r): verify ZERO explicit alpha!
    d1_sym = symbols("D1")
    geom_a = {
        nm: sp.cancel((ex / (-alpha * r / 2)).subs(k_int, d1_sym * alpha * r))
        for nm, ex in bcs_a.items()
    }
    geom_a_alpha_free = all(alpha not in ex.free_symbols for ex in geom_a.values())

    # Helicity-projected (cA = 0) Robin coefficients S_{A,+} and S_{A,-} and exact alpha-independent sum
    u_h = sp.Function("u_h")(r)
    a_plus_expr = expand(((bcs_a["uA(r)"] - bcs_a["vA(r)"]).subs({uA: u_h, vA: -u_h, cA: 0}).doit()) / 2)
    a_minus_expr = expand(((bcs_a["uA(r)"] + bcs_a["vA(r)"]).subs({uA: u_h, vA: u_h, cA: 0}).doit()) / 2)
    s_a_plus = sp.cancel(a_plus_expr.subs(diff(u_h, r), 0) / a_plus_expr.coeff(diff(u_h, r)) / u_h)
    s_a_minus = sp.cancel(a_minus_expr.subs(diff(u_h, r), 0) / a_minus_expr.coeff(diff(u_h, r)) / u_h)
    s_a_sum = sp.cancel(s_a_plus + s_a_minus)

    # 2. Arbitrary-k Ch.B (uB, vB) with consistent fixed-area brane -2*alpha*sqrt(q)
    uB, vB = sp.Function("uB")(r), sp.Function("vB")(r)
    h_b = Matrix([
        [0, 0, uB * ck, 0],
        [0, 0, f * vB * sk, 0],
        [uB * ck, f * vB * sk, 0, 0],
        [0, 0, 0, 0],
    ])
    lb_tot, bb_ghy, sqb = _cone_lagrangian_parts(h_b, use_trig=True)
    bcs_b, dp_b = _cone_bcs_from_parts(lb_tot, bb_ghy, sqb, [uB, vB], -2 * alpha)
    geom_b = {
        nm: sp.cancel((ex / (-alpha * r / 2)).subs(k_int, d1_sym * alpha * r))
        for nm, ex in bcs_b.items()
    }
    geom_b_alpha_free = all(alpha not in ex.free_symbols for ex in geom_b.values())
    b_plus_expr = expand(((bcs_b["uB(r)"] - bcs_b["vB(r)"]).subs({uB: u_h, vB: -u_h}).doit()) / 2)
    b_minus_expr = expand(((bcs_b["uB(r)"] + bcs_b["vB(r)"]).subs({uB: u_h, vB: u_h}).doit()) / 2)
    s_b_plus = sp.cancel(b_plus_expr.subs(diff(u_h, r), 0) / b_plus_expr.coeff(diff(u_h, r)) / u_h)
    s_b_minus = sp.cancel(b_minus_expr.subs(diff(u_h, r), 0) / b_minus_expr.coeff(diff(u_h, r)) / u_h)
    s_b_sum = sp.cancel(s_b_plus + s_b_minus)

    # Purely geometric local boundary heat-kernel response: a_4^{bdy}(alpha, eps) = alpha * F_geom(eps)
    f_geom = symbols("F_geom")
    a4_bdy_geom = alpha * f_geom
    replica_resp_geom = expand((a4_bdy_geom - alpha * diff(a4_bdy_geom, alpha)).subs(alpha, 1))

    # 3. Exact Ch.C (k = 0) flat excised-tube brane negative controls
    #    (injecting Schwarzschild Lichnerowicz endomorphism tr E_C = -4 externally)
    uC = sp.Function("uC")(r)
    h_c = Matrix.diag(0, 0, uC, -uC)
    lc_tot, bc_ghy, sqc = _cone_lagrangian_parts(h_c, use_trig=False)
    chc_controls: dict[str, dict[str, sp.Expr]] = {}
    for label, br_fac in (
        ("no_brane", sp.Integer(0)),
        ("minus_alpha_s", -2 * alpha),
        ("nu_only", 2 * (1 - alpha)),
        ("minus_s_only", sp.Integer(-2)),
    ):
        bcs_c, dp_c = _cone_bcs_from_parts(lc_tot, bc_ghy, sqc, [uC], br_fac)
        bc_expr = expand(bcs_c["uC(r)"])
        c_deriv = bc_expr.coeff(diff(uC, r))
        c_val = bc_expr.subs(diff(uC, r), 0)
        s_c = sp.cancel((c_val / c_deriv) / uC)
        a4_720se = sp.cancel(alpha * (r * s_c) * (-4))
        rep_resp = sp.cancel((a4_720se - alpha * diff(a4_720se, alpha)).subs(alpha, 1))
        chc_controls[label] = {
            "dp_cancel": dp_c["uC(r)"],
            "bc": bc_expr,
            "S_C": s_c,
            "a4_720SE": a4_720se,
            "replica_resp": rep_resp,
        }

    return {
        "symbols": (r, alpha, k_int, d1_sym),
        "dp_a": dp_a,
        "dp_b": dp_b,
        "bcs_a": bcs_a,
        "bcs_b": bcs_b,
        "geom_a": geom_a,
        "geom_b": geom_b,
        "geom_a_alpha_free": geom_a_alpha_free,
        "geom_b_alpha_free": geom_b_alpha_free,
        "s_a_plus": s_a_plus,
        "s_a_minus": s_a_minus,
        "s_a_sum": s_a_sum,
        "s_b_plus": s_b_plus,
        "s_b_minus": s_b_minus,
        "s_b_sum": s_b_sum,
        "replica_resp_geom": replica_resp_geom,
        "chc_controls": chc_controls,
    }
