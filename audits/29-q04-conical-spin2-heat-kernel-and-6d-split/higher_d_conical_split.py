"""Part II: Independent exact rational verification of the higher-D (D = 4, 5, 6) conical-vs.-exterior split.

Independently re-derives every rational coefficient and structural identity of Ageev
(arXiv:2612.15375v1 Sec. 4.2-4.4 & Apps. E-F) from first principles using exact
SymPy / Fraction arithmetic and outward-rounded `mpmath.iv` enclosures:
  1. D-dimensional Tangherlini Schwarzschild (D = 4, 5, 6) orthonormal-frame spin connection
     omega^a_{bc}, Riemann curvature (Eq. E.6), exact covariant derivative |nabla R|^2 (deriving
     Eq. F.1: 8400 f X^2 / r^2 directly from omega^a_{bc}), and exact tensor Laplacian
     (nabla^2 R)_{0101} (deriving Eq. E.10: -90 b^6 / r^{10} -> -90/b^4 at r = b).
  2. Explicit off-shell de Donder graviton E_2 and vector ghost E_1 matrices (Eqs. 270, E.8) in
     D = 4, 5, 6, verifying the general-D smooth quadratic invariant F_4 = (D^2 - 33D + 540)/360 C_2
     (Eq. E.5) and the isolated area-Hessian diagnostic B (Eqs. E.3-E.4: delta K_4 = -4, delta K_6 = +2).
  3. Independent first-principles computation of ALL 6 algebraic rows of Ageev Table 3 (F and d01 F)
     from 21x21 symmetric-tensor and 6x6 vector matrices, yielding K_6^{cone} = -2279/1260 and
     K_6^{ext} = -739/1260, plus the on-shell-vanishing off-shell invariant
     X = (P_{ab} - R/6 g_{ab}) T^a_{cde} T^{bcde} with K_6[X] = 25/3 != 0 (Eq. E.12).
  4. Universal collective radius mode Delta S_radius = -(1/2) log s in all D >= 4 (Eqs. 287-293),
     bounded-clock statistics (Table 1: c_4 = 257/90, c_5 = 1/2, c_6 = 241/5040) with `mpmath.iv`
     certification of the 6D median vs. mean asymmetry, fixed-ADM-mass geometric area shift
     delta s_{geom}|_M = (K_D^{ext} - K_D^{cone}) log(b/l_P) (0 in D=4,5; 11/9 in D=6),
     Sen mixed-ensemble reconciliation (Table 2: c_4^{ADM} = 106/45, c_5^{ADM} = -1/6,
     c_6^{ADM} = -1999/5040), and the parametric Delta K_D != 0 / off-shell redefinition family.
"""

from __future__ import annotations

from fractions import Fraction

import mpmath as mp
import sympy as sp


# ---------------------------------------------------------------------------
# 1. Orthonormal-frame Tangherlini Schwarzschild geometry (D = 4, 5, 6)
# ---------------------------------------------------------------------------


def tangherlini_orthonormal_geometry(dim: int) -> dict[str, object]:
    """Derive Tangherlini Schwarzschild curvature, |nabla R|^2, and (nabla^2 R)_{0101} from the spin connection.

    Metric: ds^2 = f(r) dtau^2 + f(r)^{-1} dr^2 + r^2 dOmega_m^2, m = dim - 2,
    f(r) = 1 - (b/r)^{m-1}.
    Orthonormal coframe at the origin of Riemann normal coordinates on unit S^m:
      e^0 = sqrt(f) dtau, e^1 = f^{-1/2} dr, e^i = r hat{e}^i (i = 2, ..., dim - 1).
    Cartan first structure equation de^a + omega^a_b ^ e^b = 0 gives nonzero connection components:
      omega^0_{1 0} = -omega^1_{0 0} = f' / (2 sqrt(f)),
      omega^i_{1 i} = -omega^1_{i i} = sqrt(f) / r  (i = 2, ..., dim - 1).
    """
    if dim < 4:
        raise ValueError("Tangherlini Schwarzschild requires dim >= 4")
    r, b = sp.symbols("r b", positive=True)
    m = dim - 2
    f = 1 - (b / r) ** (m - 1)
    sf = sp.sqrt(f)

    # Spin connection omega[a][b][c] = <omega^a_b, e_c>
    omega = [[[sp.Integer(0)] * dim for _ in range(dim)] for _ in range(dim)]
    omega[0][1][0] = sp.diff(f, r) / (2 * sf)
    omega[1][0][0] = -omega[0][1][0]
    for i in range(2, dim):
        omega[i][1][i] = sf / r
        omega[1][i][i] = -sf / r

    # Sectional curvatures from Cartan second structure equation:
    k01 = sp.simplify(-sp.diff(f, r, 2) / 2)
    kt = sp.simplify(-sp.diff(f, r) / (2 * r))
    ks = sp.simplify((1 - f) / r**2)

    def k_of(a: int, c: int) -> sp.Expr:
        if a == c:
            return sp.Integer(0)
        lo, hi = (a, c) if a < c else (c, a)
        if (lo, hi) == (0, 1):
            return k01
        if lo in (0, 1) and hi >= 2:
            return kt
        return ks

    # Verify Ricci flatness from sectional curvatures:
    ric_diag = [sp.simplify(sum(k_of(a, c) for c in range(dim) if c != a)) for a in range(dim)]

    riem = [[[[sp.Integer(0)] * dim for _ in range(dim)] for _ in range(dim)] for _ in range(dim)]
    for a in range(dim):
        for c in range(dim):
            if a != c:
                kac = k_of(a, c)
                riem[a][c][a][c] = kac
                riem[a][c][c][a] = -kac

    # First covariant derivative nabla_e R_{abcd} in the orthonormal frame:
    dr_map: dict[tuple[int, int, int, int, int], sp.Expr] = {}
    for e in range(dim):
        for a in range(dim):
            for c in range(dim):
                for p in range(dim):
                    for q in range(dim):
                        val = sf * sp.diff(riem[a][c][p][q], r) if e == 1 else sp.Integer(0)
                        for s_idx in range(dim):
                            if omega[s_idx][a][e]:
                                val -= omega[s_idx][a][e] * riem[s_idx][c][p][q]
                            if omega[s_idx][c][e]:
                                val -= omega[s_idx][c][e] * riem[a][s_idx][p][q]
                            if omega[s_idx][p][e]:
                                val -= omega[s_idx][p][e] * riem[a][c][s_idx][q]
                            if omega[s_idx][q][e]:
                                val -= omega[s_idx][q][e] * riem[a][c][p][s_idx]
                        if val != 0:
                            val = sp.simplify(val)
                            if val != 0:
                                dr_map[(e, a, c, p, q)] = val

    grad_r_sq = sp.simplify(sum(v**2 for v in dr_map.values()))

    # Rough tensor Laplacian (nabla^2 R)_{0101}:
    lap_0101 = sp.Integer(0)
    for e in range(dim):
        t0 = sf * sp.diff(dr_map.get((e, 0, 1, 0, 1), sp.Integer(0)), r) if e == 1 else sp.Integer(0)
        t1 = -sum(omega[s_idx][e][e] * dr_map.get((s_idx, 0, 1, 0, 1), sp.Integer(0)) for s_idx in range(dim))
        t2 = -sum(
            omega[s_idx][0][e] * dr_map.get((e, s_idx, 1, 0, 1), sp.Integer(0))
            + omega[s_idx][1][e] * dr_map.get((e, 0, s_idx, 0, 1), sp.Integer(0))
            + omega[s_idx][0][e] * dr_map.get((e, 0, 1, s_idx, 1), sp.Integer(0))
            + omega[s_idx][1][e] * dr_map.get((e, 0, 1, 0, s_idx), sp.Integer(0))
            for s_idx in range(dim)
        )
        lap_0101 += t0 + t1 + t2
    lap_0101 = sp.simplify(lap_0101)

    beta_h = sp.simplify(4 * sp.pi / sp.diff(f, r).subs(r, b))
    omega_m = sp.simplify(2 * sp.pi ** sp.Rational(m + 1, 2) / sp.gamma(sp.Rational(m + 1, 2)))

    return {
        "dim": dim,
        "m": m,
        "r": r,
        "b": b,
        "f": f,
        "k01": k01,
        "kt": kt,
        "ks": ks,
        "ric_diag": ric_diag,
        "grad_R_sq": grad_r_sq,
        "lap_R_0101": lap_0101,
        "lap_R_0101_at_horizon": sp.simplify(lap_0101.subs(r, b)),
        "beta_H": beta_h,
        "Omega_m": omega_m,
    }


# ---------------------------------------------------------------------------
# 2. General-D off-shell matrices E_2, E_1, Omega_{ab}, F_4 (Eq. E.5) & B (Eq. E.4)
# ---------------------------------------------------------------------------


def _build_sym_pairs(dim: int) -> list[tuple[int, int]]:
    return [(a, b) for a in range(dim) for b in range(a + 1, dim)]


def _build_bundle_matrices(dim: int, k_fn):
    """Build exact (E2, E1, Om2_map, U_map, P, Rsc) for diagonal sectional curvature k_fn(a, b)."""
    pairs = _build_sym_pairs(dim)
    n_sym = dim + len(pairs)

    ric = [sp.expand(sum(k_fn(a, c) for c in range(dim) if c != a)) for a in range(dim)]
    rsc = sp.expand(sum(ric))

    # Off-shell de Donder endomorphism E_2 (Ageev Eqs. 270, E.8):
    # Diagonal block (dim x dim): (E2)^diag_{ab} = 2 k_{ab} + (2 P_a - R) delta_{ab} + (R - 2 P_b)/(D - 2) - P_a
    # Off-diagonal (1x1 per pair a < b): -2 k_{ab} + P_a + P_b - R
    e2 = sp.zeros(n_sym, n_sym)
    for a in range(dim):
        for c in range(dim):
            e2[a, c] = sp.expand(
                2 * k_fn(a, c)
                + (2 * ric[a] - rsc) * (1 if a == c else 0)
                + (rsc - 2 * ric[c]) / (dim - 2)
                - ric[a]
            )
    for idx, (a, c) in enumerate(pairs):
        e2[dim + idx, dim + idx] = sp.expand(-2 * k_fn(a, c) + ric[a] + ric[c] - rsc)

    # Gravity ghost endomorphism E_1 = +Ric (Ageev Eq. 270):
    e1 = sp.diag(*ric)

    # Orthonormal basis matrices for symmetric tensors (for fast exact sparse commutator [U_{ab}, B]):
    basis: list[sp.Matrix] = []
    for a in range(dim):
        mat = sp.zeros(dim, dim)
        mat[a, a] = sp.Integer(1)
        basis.append(mat)
    inv_sqrt2 = 1 / sp.sqrt(2)
    for a, c in pairs:
        mat = sp.zeros(dim, dim)
        mat[a, c] = inv_sqrt2
        mat[c, a] = inv_sqrt2
        basis.append(mat)

    u_map: dict[tuple[int, int], sp.Matrix] = {}
    om2_map: dict[tuple[int, int], sp.Matrix] = {}
    for a, c in pairs:
        kab = k_fn(a, c)
        u_ac = sp.zeros(dim, dim)
        u_ac[a, c] = kab
        u_ac[c, a] = -kab
        u_map[(a, c)] = u_ac
        u_map[(c, a)] = -u_ac

        om_ac = sp.zeros(n_sym, n_sym)
        for col, bj in enumerate(basis):
            comm = u_ac * bj - bj * u_ac
            for i in range(dim):
                if comm[i, i] != 0:
                    om_ac[i, col] = comm[i, i]
            for row_idx, (i, j) in enumerate(pairs):
                if comm[i, j] != 0:
                    om_ac[dim + row_idx, col] = sp.simplify(sp.sqrt(2) * comm[i, j])
        om2_map[(a, c)] = om_ac
        om2_map[(c, a)] = -om_ac

    return e2, e1, om2_map, u_map, ric, rsc


def verify_general_d_smooth_f4(dim: int) -> dict[str, sp.Expr]:
    """Verify Ageev Eq. (E.5): F_4 = (D^2 - 33 D + 540)/360 * C_2 on Ricci-flat Tangherlini horizon."""
    m = dim - 2
    ks = sp.Integer(1)
    kt = -sp.Rational(m - 1, 2) * ks
    k01 = -m * kt

    def k_fn(a: int, c: int) -> sp.Expr:
        if a == c:
            return sp.Integer(0)
        lo, hi = (a, c) if a < c else (c, a)
        if (lo, hi) == (0, 1):
            return k01
        if lo in (0, 1) and hi >= 2:
            return kt
        return ks

    e2, e1, om2_map, u_map, ric, rsc = _build_bundle_matrices(dim, k_fn)
    assert all(p == 0 for p in ric) and rsc == 0

    pairs = _build_sym_pairs(dim)
    c2 = sp.simplify(4 * sum(k_fn(a, c) ** 2 for a, c in pairs))

    n_sym = e2.rows
    n_eff = n_sym - 2 * dim
    str_e2 = sp.simplify((e2 * e2).trace() - 2 * (e1 * e1).trace())

    om2_sq = sp.zeros(n_sym, n_sym)
    om1_sq = sp.zeros(dim, dim)
    for a, c in pairs:
        om2_sq += 2 * (om2_map[(a, c)] * om2_map[(a, c)])
        om1_sq += 2 * (u_map[(a, c)] * u_map[(a, c)])
    str_om2 = sp.simplify(om2_sq.trace() - 2 * om1_sq.trace())

    # Smooth Ricci-flat quadratic heat invariant F_4 = (N/180) C2 + (1/2) Str(E^2) + (1/12) Str(Omega^2)
    f4_val = sp.simplify(sp.Rational(n_eff, 180) * c2 + sp.Rational(1, 2) * str_e2 + sp.Rational(1, 12) * str_om2)
    f4_coeff = sp.simplify(f4_val / c2)
    expected_coeff = sp.Rational(dim**2 - 33 * dim + 540, 360)

    return {
        "dim": dim,
        "N_eff": sp.Integer(n_eff),
        "C2": c2,
        "Str_E2_over_C2": sp.simplify(str_e2 / c2),
        "Str_Om2_over_C2": sp.simplify(str_om2 / c2),
        "F4_coeff_computed": f4_coeff,
        "F4_coeff_formula": expected_coeff,
    }


def isolated_area_hessian_diagnostic(dim: int) -> dict[str, sp.Expr]:
    """Compute Ageev Eqs. (E.3)-(E.4) isolated area-Hessian contact insertion B on Ricci-flat horizon.

    B = C^{-1} (|P_T><P_T| - 2 Q_T), with C(gamma) = gamma - (1/2) g tr(gamma),
    C^{-1}(tau) = tau - (1/(D-2)) g tr(tau), and P_T = diag(0, 0, 1, ..., 1).
    Yields exact spurious shifts delta K_4 = -4 and delta K_6 = +2 if double-counted.
    """
    m = dim - 2
    ks = sp.Symbol("k_s")
    kt = -sp.Rational(m - 1, 2) * ks
    k01 = -m * kt

    def k_fn(a: int, c: int) -> sp.Expr:
        if a == c:
            return sp.Integer(0)
        lo, hi = (a, c) if a < c else (c, a)
        if (lo, hi) == (0, 1):
            return k01
        if lo in (0, 1) and hi >= 2:
            return kt
        return ks

    e2, _, om2_map, _, _, _ = _build_bundle_matrices(dim, k_fn)
    pairs = _build_sym_pairs(dim)
    n_sym = e2.rows

    # Build orthonormal basis and explicit B matrix:
    basis: list[sp.Matrix] = []
    for a in range(dim):
        mat = sp.zeros(dim, dim)
        mat[a, a] = sp.Integer(1)
        basis.append(mat)
    inv_sqrt2 = 1 / sp.sqrt(2)
    for a, c in pairs:
        mat = sp.zeros(dim, dim)
        mat[a, c] = inv_sqrt2
        mat[c, a] = inv_sqrt2
        basis.append(mat)

    pt = sp.diag(0, 0, *([1] * m))

    def b_op(gamma: sp.Matrix) -> sp.Matrix:
        tau = pt * (pt * gamma).trace() - 2 * (pt * gamma * pt)
        return tau - sp.eye(dim) * tau.trace() / m

    b_mat = sp.zeros(n_sym, n_sym)
    for col, bj in enumerate(basis):
        img = b_op(bj)
        for i in range(dim):
            b_mat[i, col] = img[i, i]
        for row_idx, (i, j) in enumerate(pairs):
            b_mat[dim + row_idx, col] = sp.simplify(sp.sqrt(2) * img[i, j])

    om2_sq = sp.zeros(n_sym, n_sym)
    for a, c in pairs:
        om2_sq += 2 * (om2_map[(a, c)] * om2_map[(a, c)])

    tr_b = sp.simplify(b_mat.trace())
    tr_be = sp.simplify((b_mat * e2).trace())
    tr_be2 = sp.simplify((b_mat * e2 * e2).trace())
    tr_bom2 = sp.simplify((b_mat * om2_sq).trace())

    out: dict[str, sp.Expr] = {
        "ks": ks,
        "tr_B": tr_b,
        "tr_BE2": tr_be,
        "tr_BE2_sq": tr_be2,
        "tr_BOm2": tr_bom2,
    }
    if dim == 4:
        # delta K_4 = -(2 pi * 4 pi / (4 pi)^2) * tr(B [a_1]) = -(1/2) * tr(B E_2) at ks = 1
        out["delta_K_D"] = sp.simplify(-sp.Rational(1, 2) * tr_be.subs(ks, 1))
    elif dim == 6:
        # [a_2] = (C2/180) I + nabla^2 E_2 / 6 + E_2^2 / 2 + Omega^2 / 12,
        # with C2 = 240 and nabla^2 E_2 = -(m^2 - 1) E_2 = -15 E_2 at b = 1 (ks = 1).
        c2_val = sp.simplify(4 * sum(k_fn(a, c).subs(ks, 1) ** 2 for a, c in pairs))
        t1 = sp.simplify(c2_val * tr_b / 180)
        t2 = sp.simplify(-sp.Rational(m**2 - 1, 6) * tr_be.subs(ks, 1))
        t3 = sp.simplify(sp.Rational(1, 2) * tr_be2.subs(ks, 1))
        t4 = sp.simplify(sp.Rational(1, 12) * tr_bom2.subs(ks, 1))
        out["a2_four_terms"] = (t1, t2, t3, t4)
        # Prefactor 2 pi Omega_4 / (4 pi)^3 = 1/12
        out["delta_K_D"] = sp.simplify(-sp.Rational(1, 12) * (t1 + t2 + t3 + t4))
    return out


# ---------------------------------------------------------------------------
# 3. Full 6D Table 3, K_6^{cone}, K_6[X], K_6^{ext}, and 11/9 geometric shift
# ---------------------------------------------------------------------------


def six_d_heat_kernel_table3_and_split() -> dict[str, object]:
    """Independently compute all 6 rows of Ageev Table 3, K_6^{cone}, K_6[X], and K_6^{ext}.

    Uses exact 21x21 symmetric-tensor and 6x6 vector matrices at b = 1 with k_{01} = 6 + eps,
    combined with the spin-connection-derived (nabla^2 R)_{0101}|_{r=b} = -90/b^4 and
    |nabla R|^2 = 8400 f X^2 / r^2.
    """
    dim = 6
    eps = sp.Symbol("eps")
    pairs = _build_sym_pairs(dim)
    triples = [(a, b, c) for a in range(dim) for b in range(a + 1, dim) for c in range(b + 1, dim)]

    def k_fn(a: int, c: int) -> sp.Expr:
        if a == c:
            return sp.Integer(0)
        lo, hi = (a, c) if a < c else (c, a)
        if (lo, hi) == (0, 1):
            return 6 + eps
        if lo in (0, 1) and hi >= 2:
            return -sp.Rational(3, 2)
        return sp.Integer(1)

    e2, e1, om2_map, u_map, ric, rsc = _build_bundle_matrices(dim, k_fn)

    # Curvature invariants (Ageev Eq. E.7):
    c2 = sp.expand(4 * sum(k_fn(a, c) ** 2 for a, c in pairs))
    c3 = sp.expand(8 * sum(k_fn(a, c) ** 3 for a, c in pairs))
    j_inv = sp.expand(6 * sum(k_fn(a, b) * k_fn(b, c) * k_fn(c, a) for a, b, c in triples))

    # T_{a cde} T_b^{cde} (diagonal for diagonal sectional curvature): 2 * sum_{c != a} k_{ac}^2
    t_sq_diag = [sp.expand(2 * sum(k_fn(a, c) ** 2 for c in range(dim) if c != a)) for a in range(dim)]
    p_tt = sp.expand(sum(ric[a] * t_sq_diag[a] for a in range(dim)))

    # On-shell-vanishing invariant X = (P_{ab} - (1/6) R g_{ab}) T^a_{cde} T^{bcde} (Ageev Eqs. 279, E.12):
    x_inv = sp.expand(sum((ric[a] - rsc / 6) * t_sq_diag[a] for a in range(dim)))
    x_at_0 = sp.simplify(x_inv.subs(eps, 0))
    dx_dk01 = sp.simplify(sp.diff(x_inv, eps).subs(eps, 0))

    # Geometric horizon factor: 2 pi Omega_4 / (4 pi)^3 = 2 pi (8 pi^2 / 3) / (64 pi^3) = 1/12
    geom6 = tangherlini_orthonormal_geometry(6)
    horizon_prefactor = sp.simplify(2 * sp.pi * geom6["Omega_m"] / (4 * sp.pi) ** 3)
    k6_x = sp.simplify(horizon_prefactor * dx_dk01)

    # Table 3 Row 1: N = 21 - 2*6 = 9 scalar-weighted curvature polynomial from Vassilevich Eq. (4.29)
    n_eff = e2.rows - 2 * dim
    row1 = sp.Rational(n_eff, 5040) * (
        sp.Rational(14, 3) * rsc * c2
        - sp.Rational(16, 3) * p_tt
        + sp.Rational(44, 9) * c3
        + sp.Rational(80, 9) * j_inv
    )

    # Table 3 Row 2: -(12/360) Str(Omega_{ab} Omega_{bc} Omega_{ca})
    tr_om3_2 = sp.Integer(0)
    tr_om3_1 = sp.Integer(0)
    for a in range(dim):
        for b_idx in range(dim):
            if a == b_idx:
                continue
            for c in range(dim):
                if c == a or c == b_idx:
                    continue
                tr_om3_2 += (om2_map[(a, b_idx)] * om2_map[(b_idx, c)] * om2_map[(c, a)]).trace()
                tr_om3_1 += (u_map[(a, b_idx)] * u_map[(b_idx, c)] * u_map[(c, a)]).trace()
    row2 = -sp.Rational(12, 360) * sp.expand(tr_om3_2 - 2 * tr_om3_1)

    # Table 3 Row 3: (1/360) sum_{a,b} (12 k_{ab} - 4 P_a + 5 R) Str(Omega_{ab}^2)
    row3_sum = sp.Integer(0)
    om2_sq_sum = sp.zeros(e2.rows, e2.rows)
    om1_sq_sum = sp.zeros(dim, dim)
    for a in range(dim):
        for b_idx in range(dim):
            if a == b_idx:
                continue
            om2_sq = om2_map[(a, b_idx)] * om2_map[(a, b_idx)]
            om1_sq = u_map[(a, b_idx)] * u_map[(a, b_idx)]
            om2_sq_sum += om2_sq
            om1_sq_sum += om1_sq
            str_om2 = om2_sq.trace() - 2 * om1_sq.trace()
            row3_sum += (12 * k_fn(a, b_idx) - 4 * ric[a] + 5 * rsc) * str_om2
    row3 = sp.expand(row3_sum / 360)

    # Table 3 Row 4: (60/360) Str(E^3)
    row4 = sp.Rational(60, 360) * sp.expand((e2**3).trace() - 2 * (e1**3).trace())

    # Table 3 Row 5: (30/360) Str(E Omega_{ab} Omega^{ab})
    row5 = sp.Rational(30, 360) * sp.expand((e2 * om2_sq_sum).trace() - 2 * (e1 * om1_sq_sum).trace())

    # Table 3 Row 6: (1/360) Str(30 R E^2 + 2 C2 E)
    row6 = sp.Rational(1, 360) * sp.expand(
        30 * rsc * ((e2**2).trace() - 2 * (e1**2).trace())
        + 2 * c2 * (e2.trace() - 2 * e1.trace())
    )

    row_exprs = [
        ("scalar_curvature", row1),
        ("omega_cubed", row2),
        ("curvature_omega_sq", row3),
        ("E_cubed", row4),
        ("E_omega_sq", row5),
        ("ricci_E_sq_and_C2_E", row6),
    ]
    table3: dict[str, tuple[sp.Rational, sp.Rational]] = {}
    alg_f0 = sp.Integer(0)
    alg_df = sp.Integer(0)
    for name, expr in row_exprs:
        f0 = sp.simplify(expr.subs(eps, 0))
        df = sp.simplify(sp.diff(expr, eps).subs(eps, 0))
        table3[name] = (f0, df)
        alg_f0 += f0
        alg_df += df

    # Derivative term F_{6,nabla} = -(317/1680) |nabla T|^2 (Ageev Eq. E.9):
    # Derived from Vassilevich Eq. (4.29):
    #   -(3*N / 5040) + [(-4)*(-6) - 30*3] / 360 = -27/5040 - 66/360 = -317/1680.
    f6_deriv_coeff = sp.Rational(-3 * n_eff, 5040) + sp.Rational((-4) * (-6) - 30 * 3, 360)
    lap_at_b_unit = sp.simplify(geom6["lap_R_0101_at_horizon"].subs(geom6["b"], 1))
    d01_grad_t_sq = -8 * lap_at_b_unit  # variational derivative: delta |nabla T|^2 = -2 nabla^2 T^{abcd} delta T_{abcd}
    d_deriv = sp.simplify(f6_deriv_coeff * d01_grad_t_sq)

    k6_cone = sp.simplify(horizon_prefactor * (alg_df + d_deriv))

    # Smooth exterior 6D integral from spin-connection |nabla R|^2 (Ageev Eqs. F.1-F.2):
    r_sym, b_sym = geom6["r"], geom6["b"]
    x_rad = b_sym**3 / r_sym**5
    int_grad_r_sq = sp.integrate(r_sym**4 * geom6["grad_R_sq"], (r_sym, b_sym, sp.oo))
    int_x_cubed = sp.integrate(r_sym**4 * x_rad**3, (r_sym, b_sym, sp.oo))
    grad_equiv_coeff = sp.simplify(int_grad_r_sq / int_x_cubed)  # equals C_3 + 4 J = 1560 + 4*510 = 3600!
    smooth_x3_coeff = sp.simplify(alg_f0 + f6_deriv_coeff * grad_equiv_coeff)

    k6_ext = sp.simplify(
        geom6["beta_H"] * geom6["Omega_m"] / (4 * sp.pi) ** 3 * smooth_x3_coeff * int_x_cubed
    )
    geom_shift_6 = sp.simplify(k6_ext - k6_cone)

    return {
        "C2_at_horizon": sp.simplify(c2.subs(eps, 0)),
        "C3_at_horizon": sp.simplify(c3.subs(eps, 0)),
        "J_at_horizon": sp.simplify(j_inv.subs(eps, 0)),
        "T_sq_diag_at_horizon": [sp.simplify(t.subs(eps, 0)) for t in t_sq_diag],
        "X_on_shell": x_at_0,
        "d01_X": dx_dk01,
        "horizon_prefactor": horizon_prefactor,
        "K6_X": k6_x,
        "table3": table3,
        "alg_F0_sum": alg_f0,
        "alg_d01_sum": alg_df,
        "F6_deriv_coeff": f6_deriv_coeff,
        "lap_R_0101_unit": lap_at_b_unit,
        "d01_grad_T_sq": d01_grad_t_sq,
        "K6_cone": k6_cone,
        "grad_equiv_coeff": grad_equiv_coeff,
        "smooth_X3_coeff": smooth_x3_coeff,
        "K6_ext": k6_ext,
        "geom_area_shift_6": geom_shift_6,
    }


# ---------------------------------------------------------------------------
# 4. Universal collective radius mode, bounded-clock statistics, & ADM ensemble
# ---------------------------------------------------------------------------


def universal_collective_radius_mode() -> dict[str, sp.Expr]:
    """Prove Delta S_radius = -(1/2) log s universally for arbitrary dimension D >= 4 (Ageev Eqs. 287-293).

    In dimension D with m = D - 2:
      - Area scales as s = (Omega_m / 4) * (b / l_P)^m  =>  log(b / l_P) = (1 / m) log s + O(1).
      - Volume of D_n scales as Vol(D_n) = n * c_V * b^D.
      - DeWitt norm Jacobian J_n = sqrt(Vol(D_n) / (l_P^D * s^2)) * const ~ (b / l_P)^{(4 - D)/2}.
      - Removing the radius zero mode from k_n - n k_1 adds (n - 1) -> -log(b / l_P).
      - Combined replica derivative:
          Delta S_radius = -log(b / l_P) + log J_1 = -(D - 2)/2 * log(b / l_P) = -(1/2) log s + O(1).
    """
    dim_sym = sp.Symbol("D", integer=True, positive=True)
    b, lp, cv, om_m, n_rep = sp.symbols("b l_P c_V Omega_m n", positive=True)
    m = dim_sym - 2
    s = (om_m / 4) * (b / lp) ** m
    # J_n^2 proportional to n * c_V * (b / l_P)^D / s^2:
    jn = sp.sqrt(n_rep * cv * (b / lp) ** dim_sym / s**2)
    j1 = jn.subs(n_rep, 1)
    # Scaling exponent of J_1 in (b / l_P):
    j1_b_exp = sp.simplify(b * sp.diff(sp.log(j1), b))
    # Replica derivative -d_n[(n - 1) log(b/l_P) + log(J_n / J_1^n)]|_{n=1} (b-dependent part):
    replica_expr = (n_rep - 1) * sp.log(b / lp) + sp.log(jn) - n_rep * sp.log(j1)
    delta_s_rad = sp.simplify(-sp.diff(sp.expand_log(replica_expr, force=True), n_rep).subs(n_rep, 1))
    coeff_log_b = sp.simplify(b * sp.diff(delta_s_rad, b))
    # Convert to log s via d log s / d log b = m = D - 2:
    dlogs_dlogb = sp.simplify(b * sp.diff(sp.log(s), b))
    coeff_log_s = sp.simplify(coeff_log_b / dlogs_dlogb)

    return {
        "D": dim_sym,
        "J1_b_exponent": j1_b_exp,
        "coeff_log_b": coeff_log_b,
        "dlogs_dlogb": dlogs_dlogb,
        "coeff_log_s": coeff_log_s,
    }


def higher_d_ensemble_table(
    dim: int,
    k_cone: sp.Rational | Fraction,
    k_ext: sp.Rational | Fraction,
    delta_k_measure: sp.Rational | Fraction = Fraction(0),
) -> dict[str, sp.Expr]:
    """Compute exact bounded-clock (Table 1) and fixed-mass (Table 2) exponents with optional Delta K_D.

    Implements Ageev Eqs. (282), (294), (317)-(319), (357)-(364):
      m = D - 2
      K_D^{phys} = K_D^{cone} + Delta K_D
      w_D        = K_D^{phys} / m - 1/2
      c_D        = w_D + 1 = 1/2 + K_D^{phys} / m
      q_D        = m c_D / (1 + m c_D)
      <Y>        = c_D / (1 + c_D)
      c_M^{cl}   = c_D - 1 + 1/m = K_D^{phys}/m - (D - 4)/(2(D - 2))
      delta_s_M  = K_D^{ext} - K_D^{cone}  (coeff of log(b/l_P) in geometric horizon-area shift at fixed M)
      c_M^{ADM}  = c_M^{cl} + (K_D^{ext} - K_D^{cone}) / m = (K_D^{ext} + Delta K_D)/m - (D - 4)/(2(D - 2))
    """
    m = dim - 2
    kc = sp.Rational(k_cone)
    ke = sp.Rational(k_ext)
    dk = sp.Rational(delta_k_measure)

    k_phys = kc + dk
    w_d = k_phys / m - sp.Rational(1, 2)
    c_d = w_d + 1
    q_d = sp.simplify(m * c_d / (1 + m * c_d))
    mean_y = sp.simplify(c_d / (1 + c_d))
    c_m_cl = c_d - 1 + sp.Rational(1, m)
    geom_shift_log_b = ke - kc
    # Note: c_M^{ADM} uses the physical exterior response; under an off-shell redefinition
    # shifting K_D^{cone} -> K_D^{cone} + delta_off without changing K_D^{ext},
    # delta_s_M shifts by -delta_off so c_M^{ADM} is invariant while c_D shifts by +delta_off / m!
    c_m_adm = c_m_cl + geom_shift_log_b / m
    # Sen's mixed-ensemble formula (Ageev Eq. 364): C_local / (D - 2) - (D - 4)/(2(D - 2)) with C_local = K_D^{ext}
    sen_mixed = ke / m - sp.Rational(dim - 4, 2 * m)

    return {
        "D": sp.Integer(dim),
        "m": sp.Integer(m),
        "K_cone": kc,
        "K_ext": ke,
        "Delta_K": dk,
        "K_phys": k_phys,
        "w_D": w_d,
        "c_D": c_d,
        "q_D": q_d,
        "mean_Y": mean_y,
        "c_M_cl": c_m_cl,
        "geom_shift_log_b": geom_shift_log_b,
        "c_M_ADM": c_m_adm,
        "sen_mixed_formula": sen_mixed,
    }


def quantile_and_asymmetry_intervals(c_d: sp.Rational | Fraction, dps: int = 50) -> dict[str, object]:
    """Outward-rounded `mpmath.iv` enclosures for median 2^{-1/c_D}, mean c_D/(1+c_D), and median/mean ratio."""
    old_iv_dps = mp.iv.dps
    mp.iv.dps = dps
    try:
        with mp.workdps(dps):
            c_rat = sp.Rational(c_d)
            c_iv = mp.iv.mpf(int(c_rat.p)) / mp.iv.mpf(int(c_rat.q))
            median_iv = mp.iv.exp(-mp.iv.log(mp.iv.mpf("2")) / c_iv)
            mean_iv = c_iv / (mp.iv.mpf("1") + c_iv)
            ratio_iv = median_iv / mean_iv
            return {
                "c_D": c_iv,
                "median": median_iv,
                "mean": mean_iv,
                "median_over_mean": ratio_iv,
            }
    finally:
        mp.iv.dps = old_iv_dps
