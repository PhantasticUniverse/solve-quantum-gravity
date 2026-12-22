"""Clean-room symbolic & 30-dps verification of conical heat kernels, 10D Weyl theorem, and actions.

Verifies:
  1. Exact sharp-cone Friedrichs coefficient a_1^F(alpha; s) = (1 - alpha^2)/(12*alpha) - gamma*(1-gamma)/(2*alpha)
     cross-checked at 30 dps against Hurwitz zeta regularization, plus exact Krein-vs.-Friedrichs
     heat-trace jump (+nu) and Dirichlet-ball zeta-determinant shift (-2*nu*log(R/2) + log(Gamma(1+nu)/Gamma(1-nu)))
     verified via direct 30-dps numerical Mellin/Bessel quadrature.
  2. Exact 2D C_alpha x R^2 unification table at alpha = 1 - eps:
     -5/3 (tip-removed Friedrichs, Blommaert-Colin-Ellerin Eq. 4.27), -17/3 (matched-collar delta->0 on alpha<1
     with ghost Krein jump -4, equal to brane-stabilized FPS), -23/3 (bare FPS with conserved non-SUSY excess 4),
     and spin-2-only Fursaev-Miele jump -13/3 -> -7/3 (+2).
  3. Exact 10-Dimensional General Algebraic Euclidean Weyl Tensor Theorem over ALL 10 independent
     self-dual + anti-self-dual Weyl components C_{abcd} on any 4D Ricci-flat horizon:
       360 b_4^{bare}  = 424 C^2 + 3392 K_exc C_{2323} + 528 K_exc^2,
       360 b_4^{brane} = 424 C^2 +  512 K_exc C_{2323} - 432 K_exc^2,
       Delta(360 b_4)_{linear} = -2880 K_exc C_{2323},
     giving Delta K_4 = -(1/(2*pi)) int_S R_parallel dA = -2*chi(S) + (1/(2*pi)) int_S (|H|^2 - |II|^2) dA
     (specializing to -2*chi(S) on any smooth compact totally geodesic bolt, and to -4 on Euclidean
     Schwarzschild S^2 with chi(S) = 2), first-order replica derivative d_n a_4^{brane}|_{n=1} = +2*chi(S)
     (+4 on S^2), flatness condition d_n X_{remaining}|_{n=1} = -2*chi(S) (-4 on S^2), and replica entropy
     shift (1 - n d_n) X_{remaining}|_{n=1} = X_{remaining}(1) - X_{remaining}'(1).
  4. Exact smooth-cap vs. cut-annulus + GHY background, 1st, and 2nd action variations (verifying O_brane
     is genuine, not double counting, and cut-tube fixed-area yields pure Neumann BC d'(eps) = 0).
  5. Single-shared-area-zero-mode Schur complement det(H_n) = J_n^(-2) det(H_{n,perp}), channel-by-channel
     smooth cigar bulk a_4(M_1) vs. conical K_4, explicit ghost A_2 product-ansatz caveat
     (zero under naive 4D R_4=0 product ansatz, but intrinsic R[q]/6 gives -4/3 on C_alpha x S^2,
     leaving the ghost tip sector open and avoiding Krein-on-FPS double counting), Audit 29
     continued-branch diagnostic (91/45 -> 121/45, shift +2/3), and isolated Nambu-Goto
     two-normal Jacobi operator D_xi = -Delta_{S^2} + 1/b^2 with a_2 = -4/3.

Uses Python stdlib, sympy, and mpmath only (zero scipy).
"""

from __future__ import annotations

from fractions import Fraction

import mpmath as mp
import sympy as sp


def sharp_cone_friedrichs_and_krein_mpmath() -> dict[str, object]:
    """Verify a_1^F(alpha; s), Krein heat-trace jump +nu, and zeta-det shift at 30 dps."""
    prev_dps = mp.mp.dps
    mp.mp.dps = 35
    try:
        # 1. Cross-check closed-form a_1^F(alpha; s) against Hurwitz zeta regularization:
        #    a_1^F(alpha; s) = -(1/(2*alpha)) * [zeta_H(-1, gamma) + zeta_H(-1, 1 - gamma)] - alpha/12
        #    with gamma = {s * alpha} in [0, 1).
        friedrichs_max_err = mp.mpf(0)
        for a_num, a_den in ((3, 4), (9, 10), (6, 5), (5, 3)):
            alpha = mp.mpf(a_num) / a_den
            for s in (0, 1, 2):
                sa = s * alpha
                gamma = sa - mp.floor(sa)
                closed = (1 - alpha**2) / (12 * alpha) - gamma * (1 - gamma) / (2 * alpha)
                # For gamma = 0, zeta_H(-1, 1) = -1/12 and zeta_H(-1, 0) = zeta(-1) = -1/12
                z_sum = (
                    2 * mp.zeta(-1)
                    if gamma == 0
                    else mp.zeta(-1, gamma) + mp.zeta(-1, 1 - gamma)
                )
                hurwitz = -z_sum / (2 * alpha) - alpha / 12
                err = abs(closed - hurwitz)
                if err > friedrichs_max_err:
                    friedrichs_max_err = err

        # 2. Krein-vs.-Friedrichs heat-trace jump:
        #    Delta Tr(e^{-t H_nu}) = (sin(pi*nu)/pi) * int_0^inf e^{-x} K_nu(x) dx = +nu.
        #    Substitute x = u^10 on [0, 1] so x^{-nu} dx = 10 u^{9 - 10 nu} du is smooth at u = 0 for all nu <= 4/5.
        heat_jump_max_err = mp.mpf(0)
        for nu_frac in (Fraction(1, 5), Fraction(1, 3), Fraction(2, 3), Fraction(4, 5)):
            nu = mp.mpf(nu_frac.numerator) / nu_frac.denominator
            int_near = mp.quad(
                lambda u: 10 * u**9 * mp.exp(-(u**10)) * mp.besselk(nu, u**10),
                [0, 1],
            )
            int_far = mp.quad(lambda x: mp.exp(-x) * mp.besselk(nu, x), [1, 10, mp.inf])
            jump = (mp.sin(mp.pi * nu) / mp.pi) * (int_near + int_far)
            err = abs(jump - nu)
            if err > heat_jump_max_err:
                heat_jump_max_err = err

        # 3. Krein-vs.-Friedrichs zeta-determinant shift on [0, R] with Dirichlet BC:
        #    log det(H_K) - log det(H_F) = -2*nu*log(R/2) + log(Gamma(1+nu)/Gamma(1-nu)).
        #    Direct Mellin contour derivative:
        #      zeta_K'(0) - zeta_F'(0) = 2*nu*log(R)
        #        + int_0^1 [I_{1-nu}(y)/I_{-nu}(y) - I_{nu+1}(y)/I_nu(y)] dy
        #        - int_1^inf [2*sin(pi*nu) / (pi*y*I_{-nu}(y)*I_nu(y))] dy.
        det_shift_max_err = mp.mpf(0)
        for nu_frac, R_val in (
            (Fraction(1, 5), mp.mpf("1.5")),
            (Fraction(1, 3), mp.mpf("2.0")),
            (Fraction(2, 3), mp.mpf("3.5")),
            (Fraction(4, 5), mp.mpf("0.7")),
        ):
            nu = mp.mpf(nu_frac.numerator) / nu_frac.denominator
            i_small = mp.quad(
                lambda y: mp.besseli(1 - nu, y) / mp.besseli(-nu, y)
                - mp.besseli(nu + 1, y) / mp.besseli(nu, y),
                [0, 1],
            )
            i_tail = mp.quad(
                lambda y: -(2 * mp.sin(mp.pi * nu))
                / (mp.pi * y * mp.besseli(-nu, y) * mp.besseli(nu, y)),
                [1, 5, 20, mp.inf],
            )
            zeta_prime_diff = 2 * nu * mp.log(R_val) + i_small + i_tail
            log_det_diff_mellin = -zeta_prime_diff
            log_det_diff_closed = -2 * nu * mp.log(R_val / 2) + mp.log(
                mp.gamma(1 + nu) / mp.gamma(1 - nu)
            )
            err = abs(log_det_diff_mellin - log_det_diff_closed)
            if err > det_shift_max_err:
                det_shift_max_err = err

        return {
            "friedrichs_max_err": float(friedrichs_max_err),
            "heat_jump_max_err": float(heat_jump_max_err),
            "det_shift_max_err": float(det_shift_max_err),
        }
    finally:
        mp.mp.dps = prev_dps


def unification_table_2d_cone() -> dict[str, object]:
    """Compute exact 2D C_alpha x R^2 a_1 / eps slopes and SUSY analyticity across alpha = 1."""
    eps = sp.Symbol("eps", positive=True)

    # Exact Friedrichs a_1^F(1 - eps; s) and a_1^F(1 + eps; s) for s in {0, 1, 2} (small eps < 1/2)
    def a1_F_deficit(s: int) -> sp.Expr:
        alpha = 1 - eps
        gamma = sp.Integer(0) if s == 0 else 1 - s * eps
        return sp.simplify((1 - alpha**2) / (12 * alpha) - gamma * (1 - gamma) / (2 * alpha))

    def a1_F_excess(s: int) -> sp.Expr:
        alpha = 1 + eps
        gamma = sp.Integer(0) if s == 0 else s * eps
        return sp.simplify((1 - alpha**2) / (12 * alpha) - gamma * (1 - gamma) / (2 * alpha))

    def slope_limit(expr: sp.Expr) -> sp.Rational:
        return sp.Rational(sp.limit(expr / eps, eps, 0))

    # Verify analytic continuation across alpha = 1 for every SUSY channel (c = +-s)
    # Deficit side alpha = 1 - eps: nu = s*(1/(1-eps) - 1) = s*eps/(1-eps); Krein selected when c = -s
    # Excess side  alpha = 1 + eps: nu = s*(1 - 1/(1+eps)) = s*eps/(1+eps); Krein selected when c = +s
    susy_analyticity: dict[tuple[int, int], tuple[sp.Rational, sp.Rational, sp.Rational]] = {}
    for s in (0, 1, 2):
        for c in ({0} if s == 0 else (-s, s)):
            nu_def = s * (1 / (1 - eps) - 1)
            nu_exc = s * (1 - 1 / (1 + eps))
            # Slope wrt (1 - alpha): on deficit side divide by +eps; on excess side divide by -eps
            a1_def = a1_F_deficit(s) + (nu_def if (c == -s and s > 0) else 0)
            a1_exc = a1_F_excess(s) + (nu_exc if (c == s and s > 0) else 0)
            slope_def = sp.Rational(sp.limit(a1_def / eps, eps, 0))
            slope_exc = sp.Rational(sp.limit(a1_exc / (-eps), eps, 0))
            slope_fps = sp.Rational(1, 6) - sp.Rational(c, 2)
            susy_analyticity[(s, c)] = (slope_def, slope_exc, slope_fps)

    # Channel spectra (mult, stat_sign, abs_spin, c_curv)
    ops = {
        "Delta_L": [
            (2, 1, 2, 4),
            (4, 1, 1, 1),
            (2, 1, 0, 0),
            (2, 1, 0, 0),
            (2, -2, 1, -1),
            (2, -2, 0, 0),
        ],
        "O_EH+O_gf": [
            (2, 1, 2, 2),
            (4, 1, 1, 1),
            (2, 1, 0, 2),
            (2, 1, 0, 0),
            (2, -2, 1, -1),
            (2, -2, 0, 0),
        ],
        "O_EH+O_gf+O_brane": [
            (2, 1, 2, 2),
            (4, 1, 1, 1),
            (2, 1, 0, 0),
            (2, 1, 0, 0),
            (2, -2, 1, -1),
            (2, -2, 0, 0),
        ],
    }

    fried_slopes = {s: slope_limit(a1_F_deficit(s)) for s in (0, 1, 2)}

    def total_fps(spec):
        return sum(m * eta * (sp.Rational(1, 6) - sp.Rational(c, 2)) for m, eta, _, c in spec)

    def total_friedrichs(spec):
        return sum(m * eta * fried_slopes[s] for m, eta, s, _ in spec)

    def total_matched_collar_deficit(spec):
        tot = sp.Rational(0)
        for m, eta, s, c in spec:
            sl = fried_slopes[s] + (s if (c == -s and s > 0) else 0)
            tot += m * eta * sl
        return tot

    def graviton_only(spec, mode: str):
        tot = sp.Rational(0)
        for m, eta, s, c in spec:
            if eta > 0:
                sl = (sp.Rational(1, 6) - sp.Rational(c, 2)) if mode == "fps" else fried_slopes[s]
                tot += m * sl
        return tot

    non_susy_excess = {
        name: sum(m * max(0, c - s) for m, _, s, c in spec) for name, spec in ops.items()
    }

    return {
        "susy_analyticity": susy_analyticity,
        "friedrichs_pure": total_friedrichs(ops["O_EH+O_gf+O_brane"]),
        "matched_collar_deficit_eh": total_matched_collar_deficit(ops["O_EH+O_gf"]),
        "matched_collar_deficit_lich": total_matched_collar_deficit(ops["Delta_L"]),
        "matched_collar_deficit_brane": total_matched_collar_deficit(ops["O_EH+O_gf+O_brane"]),
        "fps_brane": total_fps(ops["O_EH+O_gf+O_brane"]),
        "fps_eh": total_fps(ops["O_EH+O_gf"]),
        "fps_lich": total_fps(ops["Delta_L"]),
        "ghost_krein_shift": total_matched_collar_deficit(ops["O_EH+O_gf+O_brane"])
        - total_friedrichs(ops["O_EH+O_gf+O_brane"]),
        "fm_spin2_only_fps": graviton_only(ops["Delta_L"], "fps"),
        "fm_spin2_only_friedrichs": graviton_only(ops["Delta_L"], "friedrichs"),
        "fm_spin2_only_jump": graviton_only(ops["Delta_L"], "friedrichs")
        - graviton_only(ops["Delta_L"], "fps"),
        "non_susy_excess": non_susy_excess,
    }


def _sym_basis_10() -> list[sp.Matrix]:
    s2 = sp.sqrt(2)

    def m(entries: dict[tuple[int, int], sp.Expr]) -> sp.Matrix:
        mat = sp.zeros(4, 4)
        for (i, j), val in entries.items():
            mat[i, j] += val
        return mat

    return [
        m({(0, 0): 1 / s2, (1, 1): -1 / s2}),
        m({(0, 1): 1 / s2, (1, 0): 1 / s2}),
        m({(0, 2): 1 / s2, (2, 0): 1 / s2}),
        m({(0, 3): 1 / s2, (3, 0): 1 / s2}),
        m({(1, 2): 1 / s2, (2, 1): 1 / s2}),
        m({(1, 3): 1 / s2, (3, 1): 1 / s2}),
        m({(2, 2): 1 / s2, (3, 3): -1 / s2}),
        m({(2, 3): 1 / s2, (3, 2): 1 / s2}),
        m({(0, 0): 1 / s2, (1, 1): 1 / s2}),
        m({(2, 2): 1 / s2, (3, 3): 1 / s2}),
    ]


def general_10d_weyl_theorem() -> dict[str, object]:
    """Prove exact 360 b_4 and Delta K_4 over ALL 10 independent algebraic Euclidean Weyl components."""
    # Orthonormal self-dual (Lambda^2_+) and anti-self-dual (Lambda^2_-) 2-forms in R^4
    s2 = sp.sqrt(2)

    def two_form(pairs: list[tuple[int, int, sp.Expr]]) -> sp.Matrix:
        mat = sp.zeros(4, 4)
        for i, j, val in pairs:
            mat[i, j] += val
            mat[j, i] -= val
        return mat

    om_p = [
        two_form([(0, 1, 1 / s2), (2, 3, 1 / s2)]),
        two_form([(0, 2, 1 / s2), (3, 1, 1 / s2)]),
        two_form([(0, 3, 1 / s2), (1, 2, 1 / s2)]),
    ]
    om_m = [
        two_form([(0, 1, 1 / s2), (2, 3, -1 / s2)]),
        two_form([(0, 2, 1 / s2), (3, 1, -1 / s2)]),
        two_form([(0, 3, 1 / s2), (1, 2, -1 / s2)]),
    ]

    # 10 free Weyl parameters: 5 in symmetric traceless W^+ + 5 in symmetric traceless W^-
    wp11, wp22, wp12, wp13, wp23 = sp.symbols("wp11 wp22 wp12 wp13 wp23", real=True)
    wm11, wm22, wm12, wm13, wm23 = sp.symbols("wm11 wm22 wm12 wm13 wm23", real=True)
    weyl_params = (wp11, wp22, wp12, wp13, wp23, wm11, wm22, wm12, wm13, wm23)
    Wp = sp.Matrix(
        [
            [wp11, wp12, wp13],
            [wp12, wp22, wp23],
            [wp13, wp23, -wp11 - wp22],
        ]
    )
    Wm = sp.Matrix(
        [
            [wm11, wm12, wm13],
            [wm12, wm22, wm23],
            [wm13, wm23, -wm11 - wm22],
        ]
    )

    # Construct full 4-index algebraic Weyl tensor C_{abcd}
    C = [[[[sp.Integer(0)] * 4 for _ in range(4)] for _ in range(4)] for _ in range(4)]
    for a in range(4):
        for b in range(4):
            for c in range(4):
                for d in range(4):
                    val = sp.Integer(0)
                    for i in range(3):
                        for j in range(3):
                            val += Wp[i, j] * om_p[i][a, b] * om_p[j][c, d]
                            val += Wm[i, j] * om_m[i][a, b] * om_m[j][c, d]
                    C[a][b][c][d] = sp.expand(val)

    # Verify algebraic Weyl properties: symmetries, 1st Bianchi, Ricci-flatness, and full rank 10
    max_sym_err = 0
    max_bianchi_err = 0
    max_ric_err = 0
    for a in range(4):
        for b in range(4):
            ric_ab = sp.expand(sum(C[m][a][m][b] for m in range(4)))
            if ric_ab != 0:
                max_ric_err += 1
            for c in range(4):
                for d in range(4):
                    if (
                        sp.expand(C[a][b][c][d] + C[b][a][c][d]) != 0
                        or sp.expand(C[a][b][c][d] + C[a][b][d][c]) != 0
                        or sp.expand(C[a][b][c][d] - C[c][d][a][b]) != 0
                    ):
                        max_sym_err += 1
                    if sp.expand(C[a][b][c][d] + C[a][c][d][b] + C[a][d][b][c]) != 0:
                        max_bianchi_err += 1

    # Verify exact rank 10 of the 10 Weyl basis tensors in R^{256}
    basis_rows = []
    for p in weyl_params:
        row = [sp.diff(C[a][b][c][d], p) for a in range(4) for b in range(4) for c in range(4) for d in range(4)]
        basis_rows.append(row)
    weyl_space_rank = sp.Matrix(basis_rows).rank()

    # Check index-contraction identities on S (directions 2,3):
    # q^{ac} q^{bd} C_{abcd} = 2 C_{2323} = R_parallel, whereas q^{ac} q^{bd} C_{acbd} = 0!
    R_parallel = sp.expand(sum(C[a][b][a][b] for a in (2, 3) for b in (2, 3)))
    wrong_contraction = sp.expand(sum(C[a][a][b][b] for a in (2, 3) for b in (2, 3)))
    C2323 = C[2][3][2][3]
    C_sq = sp.expand(
        sum(C[a][b][c][d] ** 2 for a in range(4) for b in range(4) for c in range(4) for d in range(4))
    )

    # Add collar excess curvature K_exc in the (0,1) plane
    K = sp.Symbol("K_exc", real=True)
    Riem = [[[[C[a][b][c][d] for d in range(4)] for c in range(4)] for b in range(4)] for a in range(4)]
    Riem[0][1][0][1] += K
    Riem[1][0][1][0] += K
    Riem[0][1][1][0] -= K
    Riem[1][0][0][1] -= K

    Ric = sp.Matrix(4, 4, lambda a, b: sp.expand(sum(Riem[m][a][m][b] for m in range(4))))
    R_scal = sp.expand(sp.trace(Ric))
    Ric2 = sp.expand(sum(Ric[a, b] ** 2 for a in range(4) for b in range(4)))
    Riem2 = sp.expand(
        sum(Riem[a][b][c][d] ** 2 for a in range(4) for b in range(4) for c in range(4) for d in range(4))
    )

    basis = _sym_basis_10()

    def apply_G_inv(mat: sp.Matrix) -> sp.Matrix:
        return mat - sp.Rational(1, 2) * sp.trace(mat) * sp.eye(4)

    def v_lich(h: sp.Matrix) -> sp.Matrix:
        out = sp.zeros(4, 4)
        for a in range(4):
            for b in range(4):
                val = sp.Integer(0)
                for c in range(4):
                    val += Ric[a, c] * h[c, b] + Ric[b, c] * h[c, a]
                    for d in range(4):
                        val += -2 * Riem[a][c][b][d] * h[c, d]
                out[a, b] = sp.expand(val)
        return out

    def v_eh(h: sp.Matrix) -> sp.Matrix:
        trh = sp.trace(h)
        rh = sp.trace(Ric * h)
        gv = sp.zeros(4, 4)
        for a in range(4):
            for b in range(4):
                val = sp.Integer(0)
                for c in range(4):
                    val += -Ric[a, c] * h[c, b] - Ric[b, c] * h[c, a]
                    for d in range(4):
                        val += -2 * Riem[a][c][b][d] * h[c, d]
                if a == b:
                    val += rh - sp.Rational(1, 2) * R_scal * trh
                val += trh * Ric[a, b] + R_scal * h[a, b]
                gv[a, b] = sp.expand(val)
        return apply_G_inv(gv)

    def mat_rep(op) -> sp.Matrix:
        mat = sp.zeros(10, 10)
        for j in range(10):
            res = op(basis[j])
            for i in range(10):
                mat[i, j] = sp.expand(sp.trace(basis[i] * res))
        return mat

    # In Vassilevich convention D = -nabla^2 - E => E = -V
    E_lich = -mat_rep(v_lich)
    E_bare = -mat_rep(v_eh)
    P_C = sp.diag(0, 0, 0, 0, 0, 0, 1, 1, 0, 0)
    E_brane = E_bare + 2 * K * P_C
    E_bg = E_bare.subs(K, 0)

    # Invariant projector trace check: tr(P_C E_bg) = -4 C_{2323}
    tr_PC_Ebg = sp.expand(sp.trace(P_C * E_bg))
    projector_linear_shift = sp.expand(360 * sp.trace(E_bg * (2 * K * P_C)))

    # Direct connection curvature tr(Omega^2) = -6 Riem^2 (Sym^2) and -Riem^2 (Vec),
    # using antisymmetry Omega_{nm} = -Omega_{mn} => sum_{m,n} Omega_{mn}^2 = 2 sum_{m<n} Omega_{mn}^2.
    Om2_vec = sp.zeros(4, 4)
    for m in range(4):
        for n in range(m + 1, 4):
            om_mn = sp.Matrix(4, 4, lambda a, b: -Riem[b][a][m][n])
            Om2_vec += 2 * (om_mn * om_mn)
    tr_Om2_vec = sp.expand(sp.trace(Om2_vec))

    def omega_sym2_trace_sq() -> sp.Expr:
        acc = sp.Integer(0)
        for m in range(4):
            for n in range(m + 1, 4):
                om_mat = sp.zeros(10, 10)
                for j in range(10):
                    h = basis[j]
                    out = sp.zeros(4, 4)
                    for a in range(4):
                        for b in range(4):
                            val = sp.Integer(0)
                            for c in range(4):
                                if Riem[c][a][m][n] != 0 and h[c, b] != 0:
                                    val -= Riem[c][a][m][n] * h[c, b]
                                if Riem[c][b][m][n] != 0 and h[a, c] != 0:
                                    val -= Riem[c][b][m][n] * h[a, c]
                            out[a, b] = val
                    for i in range(10):
                        val_ij = sp.trace(basis[i] * out)
                        if val_ij != 0:
                            om_mat[i, j] = val_ij
                acc += 2 * sp.trace(om_mat * om_mat)
        return sp.expand(acc)

    tr_Om2_sym2 = omega_sym2_trace_sq()

    def net_360_b4(E_mat: sp.Matrix) -> sp.Expr:
        grav = (
            60 * R_scal * sp.trace(E_mat)
            + 180 * sp.trace(E_mat * E_mat)
            + 30 * tr_Om2_sym2
            + 10 * (5 * R_scal**2 - 2 * Ric2 + 2 * Riem2)
        )
        gh = (
            60 * R_scal * sp.trace(Ric)
            + 180 * sp.trace(Ric * Ric)
            + 30 * tr_Om2_vec
            + 4 * (5 * R_scal**2 - 2 * Ric2 + 2 * Riem2)
        )
        return sp.expand(grav - 2 * gh)

    b4_360_bare = net_360_b4(E_bare)
    b4_360_brane = net_360_b4(E_brane)
    b4_360_lich = net_360_b4(E_lich)

    res_bare = sp.expand(b4_360_bare - (424 * C_sq + 3392 * K * C2323 + 528 * K**2))
    res_brane = sp.expand(b4_360_brane - (424 * C_sq + 512 * K * C2323 - 432 * K**2))
    res_lich = sp.expand(b4_360_lich - (424 * C_sq + 3392 * K * C2323 + 3408 * K**2))
    delta_360_b4 = sp.expand(b4_360_brane - b4_360_bare)

    # First-order replica response & fixed-area multiplier identity
    n, s_hat, s_val, beta_m, X_p1 = sp.symbols("n s_hat s beta X_p1", real=True)
    nu_mult = 1 - n + sp.I * beta_m
    mult_exponent_diff = sp.simplify((-n * s_hat - nu_mult * (s_hat - s_val)) - (-s_hat - (n - 1) * s_val - sp.I * beta_m * (s_hat - s_val)))

    B_sch = sp.Rational(212, 45)
    C_br = sp.Rational(32, 45)
    A_lin = n * B_sch + (1 - n) * C_br
    dA_dn_at_1 = sp.diff(A_lin, n).subs(n, 1)
    entropy_op_at_1 = sp.simplify((A_lin - n * sp.diff(A_lin, n)).subs(n, 1))
    # Flatness sum rule: A'(1) + X'(1) = 0 => X'(1) = -4
    X_remaining_p1 = sp.solve(sp.Eq(dA_dn_at_1 + X_p1, 0), X_p1)[0]

    return {
        "max_sym_err": max_sym_err,
        "max_bianchi_err": max_bianchi_err,
        "max_ric_err": max_ric_err,
        "weyl_space_rank": weyl_space_rank,
        "R_parallel_minus_2C2323": sp.expand(R_parallel - 2 * C2323),
        "wrong_contraction": wrong_contraction,
        "tr_Om2_vec_residual": sp.expand(tr_Om2_vec + Riem2),
        "tr_Om2_sym2_residual": sp.expand(tr_Om2_sym2 + 6 * Riem2),
        "tr_PC_Ebg_residual": sp.expand(tr_PC_Ebg + 4 * C2323),
        "projector_linear_shift_residual": sp.expand(projector_linear_shift + 2880 * K * C2323),
        "res_bare": res_bare,
        "res_brane": res_brane,
        "res_lich": res_lich,
        "delta_360_b4_residual": sp.expand(delta_360_b4 - (-2880 * K * C2323 - 960 * K**2)),
        "K4_bare_per_chi": sp.Rational(3392, 1440),
        "K4_brane_per_chi": sp.Rational(512, 1440),
        "Delta_K4_per_chi": sp.Rational(-2880, 1440),
        "K4_bare_S2": sp.Rational(3392, 1440) * 2,
        "K4_brane_S2": sp.Rational(512, 1440) * 2,
        "Delta_K4_S2": sp.Rational(-2880, 1440) * 2,
        "mult_exponent_diff": mult_exponent_diff,
        "dA_dn_at_1": dA_dn_at_1,
        "entropy_op_at_1": entropy_op_at_1,
        "X_remaining_p1": X_remaining_p1,
    }


def smooth_cap_vs_cut_annulus_variations() -> dict[str, object]:
    """Derive exact background, 1st, and 2nd variations of I_EH, I_GHY, and I_brane on a 4D cone."""
    r, th, ph, tau, e = sp.symbols("r th ph tau e", real=True)
    R0, n = sp.symbols("R_0 n", positive=True)
    f = sp.Function("f")(r)
    Rs = sp.Function("R_s")(r)
    a = sp.Function("a")(r)
    b = sp.Function("b")(r)
    c = sp.Function("c")(r)
    d = sp.Function("d")(r)
    coords = (r, tau, th, ph)

    g = sp.diag(
        1 + e * a,
        f**2 * (1 + e * b),
        Rs**2 * (1 + e * (c + d)),
        Rs**2 * sp.sin(th) ** 2 * (1 + e * (c - d)),
    )
    ginv = sp.diag(*[1 / g[i, i] for i in range(4)])

    def taylor2(expr: sp.Expr) -> tuple[sp.Expr, sp.Expr, sp.Expr]:
        t0 = expr.subs(e, 0)
        d1 = sp.diff(expr, e)
        t1 = d1.subs(e, 0)
        t2 = sp.diff(d1, e).subs(e, 0) / 2
        return sp.expand(t0), sp.expand(t1), sp.expand(t2)

    def poly2(expr: sp.Expr) -> sp.Expr:
        t0, t1, t2 = taylor2(expr)
        return t0 + e * t1 + e**2 * t2

    G = [[[sp.Integer(0)] * 4 for _ in range(4)] for _ in range(4)]
    for i in range(4):
        for j in range(4):
            for k in range(4):
                val = sp.Rational(1, 2) * ginv[i, i] * (
                    (sp.diff(g[i, i], coords[j]) if i == k else 0)
                    + (sp.diff(g[i, i], coords[k]) if i == j else 0)
                    - (sp.diff(g[j, j], coords[i]) if j == k else 0)
                )
                if val != 0:
                    G[i][j][k] = poly2(val)

    R_scal = sp.Integer(0)
    for j in range(4):
        ric_jj = sp.Integer(0)
        for i in range(4):
            ric_jj += sp.diff(G[i][j][j], coords[i]) - sp.diff(G[i][j][i], coords[j])
            for m in range(4):
                if G[i][i][m] != 0 and G[m][j][j] != 0:
                    ric_jj += G[i][i][m] * G[m][j][j]
                if G[i][j][m] != 0 and G[m][j][i] != 0:
                    ric_jj -= G[i][j][m] * G[m][j][i]
        R_scal += poly2(ginv[j, j] * ric_jj)

    sqrtg_red = poly2(
        f * Rs**2 * sp.sqrt((1 + e * a) * (1 + e * b) * (1 + e * (c + d)) * (1 + e * (c - d)))
    )
    L0, L1, L2 = taylor2(-sqrtg_red * R_scal)

    # Inner GHY boundary term at r = eps with outward normal N_out = -(1/sqrt(g_rr)) d_r
    sqrt_gam_red = poly2(
        f * Rs**2 * sp.sqrt((1 + e * b) * (1 + e * (c + d)) * (1 + e * (c - d)))
    )
    B0, B1, B2 = taylor2(2 / sp.sqrt(1 + e * a) * sp.diff(sqrt_gam_red, r))

    # 1. Background identities at Rs = R0: L0 = 2 R0^2 f'' - 2 f, B0 = 2 R0^2 f'
    L0_flat = sp.simplify(L0.subs(Rs, R0))
    B0_flat = sp.simplify(B0.subs(Rs, R0))

    # 2. First variation boundary term at r = eps via exact IBP: L1 = bulk1 + d/dr(theta1)
    rem = sp.expand(L1)
    bulk1 = sp.Integer(0)
    theta1 = sp.Integer(0)
    for u_fn in (a, b, c, d):
        c2 = rem.coeff(sp.diff(u_fn, r, 2))
        c1 = rem.coeff(sp.diff(u_fn, r, 1))
        c0 = rem.subs({sp.diff(u_fn, r, 2): 0, sp.diff(u_fn, r, 1): 0}).coeff(u_fn)
        bulk1 += (c0 - sp.diff(c1, r) + sp.diff(c2, r, 2)) * u_fn
        theta1 += c2 * sp.diff(u_fn, r) + (c1 - sp.diff(c2, r)) * u_fn
    ibp1_residual = sp.simplify(sp.expand(L1 - bulk1 - sp.diff(theta1, r)))
    bdy1_eh_ghy = sp.expand(-theta1 + B1)
    bdy1_deriv_coeffs = [sp.simplify(bdy1_eh_ghy.coeff(sp.diff(u_fn, r))) for u_fn in (a, b, c, d)]
    bdy1_horizon = sp.simplify(bdy1_eh_ghy.subs({sp.diff(Rs, r): 0, Rs: R0}))

    # 3. Second variation on constant perturbations at Rs = R0
    a0, b0, c0_s, d0 = sp.symbols("a0 b0 c0 d0", real=True)
    subs_const = {
        a: a0,
        b: b0,
        c: c0_s,
        d: d0,
        sp.diff(a, r): 0,
        sp.diff(b, r): 0,
        sp.diff(c, r): 0,
        sp.diff(d, r): 0,
        sp.diff(a, r, 2): 0,
        sp.diff(b, r, 2): 0,
        sp.diff(c, r, 2): 0,
        sp.diff(d, r, 2): 0,
    }
    L2_const_fpp = sp.expand(L2.subs(subs_const).subs(Rs, R0)).coeff(sp.diff(f, r, 2))
    B2_const_fp = sp.expand(B2.subs(subs_const).subs(Rs, R0)).coeff(sp.diff(f, r))
    _, _, s2_const = taylor2(
        2 * R0**2 * sp.sqrt((1 + e * (c0_s + d0)) * (1 + e * (c0_s - d0)))
    )
    # Smooth-at-tip (a0 = b0) collar cancellation: (n-1)*L2_const_fpp + (1-n)*s2_const == 0
    smooth_tip_cancel = sp.simplify(L2_const_fpp.subs(b0, a0) - s2_const)

    # 4. Natural BC for r-dependent Ch.C mode d(r) on cut sharp cone f = n*r, Rs = R0
    L2_cut = sp.expand(L2.subs({f: n * r, Rs: R0}).doit())
    B2_cut = sp.expand(B2.subs({f: n * r, Rs: R0}).doit())
    _, _, s2_func = taylor2(2 * R0**2 * sp.sqrt((1 + e * (c + d)) * (1 + e * (c - d))))
    dp = sp.diff(d, r)
    dpp = sp.diff(d, r, 2)
    dL_dp = sp.diff(L2_cut, dp)
    dL_dpp = sp.diff(L2_cut, dpp)
    # Without -n*s:
    bc_d_no_brane = sp.simplify(-(dL_dp - sp.diff(dL_dpp, r)) + sp.diff(B2_cut, d))
    bc_dp_no_brane = sp.simplify(-dL_dpp + sp.diff(B2_cut, dp))
    # With -n*s:
    bc_d_with_brane = sp.simplify(-(dL_dp - sp.diff(dL_dpp, r)) + sp.diff(B2_cut - n * s2_func, d))

    return {
        "L0_flat": L0_flat,
        "B0_flat": B0_flat,
        "ibp1_residual": ibp1_residual,
        "bdy1_deriv_coeffs": bdy1_deriv_coeffs,
        "bdy1_horizon": bdy1_horizon,
        "L2_const_fpp_minus_B2_const_fp": sp.simplify(L2_const_fpp - B2_const_fp),
        "s2_const": s2_const,
        "smooth_tip_cancel": smooth_tip_cancel,
        "bc_dp_no_brane": bc_dp_no_brane,
        "bc_d_no_brane": bc_d_no_brane,
        "bc_d_with_brane": bc_d_with_brane,
        "R0": R0,
        "n": n,
        "r": r,
        "f": f,
        "c": c,
        "d": d,
    }


def schur_cigar_vs_cone_and_nambu_goto() -> dict[str, object]:
    """Verify area-mode Schur complement, cigar-vs.-cone table, Audit 29 arithmetic, and NG Jacobi."""
    # 1. Exact single-shared-area-zero-mode Schur complement (generic 3x3 symmetric H_perp, vector L, J_n)
    J_n = sp.Symbol("J_n", positive=True)
    h11, h12, h13, h22, h23, h33 = sp.symbols("h11 h12 h13 h22 h23 h33", real=True)
    l1, l2, l3 = sp.symbols("l1 l2 l3", real=True)
    H_perp = sp.Matrix([[h11, h12, h13], [h12, h22, h23], [h13, h23, h33]])
    L_vec = sp.Matrix([[l1, l2, l3]])
    # Block matrix [[0, 0, i/J_n], [0, H_perp, i L^T], [i/J_n, i L, 0]]
    H_full = sp.zeros(5, 5)
    H_full[0, 4] = sp.I / J_n
    H_full[4, 0] = sp.I / J_n
    H_full[1:4, 1:4] = H_perp
    H_full[1:4, 4] = sp.I * L_vec.T
    H_full[4, 1:4] = sp.I * L_vec
    schur_det_residual = sp.simplify(H_full.det() - (1 / J_n**2) * H_perp.det())

    # 2. Exact branch accounting tables (with single shared area zero mode subtracting -1 in K_4)
    def branch_metrics(k4: sp.Rational) -> dict[str, sp.Rational]:
        log_b_density = k4 - 1
        w4 = log_b_density / 2
        c_d = w4 + 1
        q_val = 2 * c_d / (2 * c_d + 1)
        c_m = k4 / 2
        return {
            "K4": k4,
            "log_b_density": log_b_density,
            "w4": w4,
            "c_D": c_d,
            "q": q_val,
            "c_M": c_m,
        }

    bare_branch = branch_metrics(sp.Rational(212, 45))
    brane_branch = branch_metrics(sp.Rational(32, 45))

    # Audit 29 continued-branch diagnostic: f(alpha) = alpha*B + C*(1-alpha) + J => (1 - alpha d_alpha)f|_1 = C + J
    alpha_s, B_s, C_s, J_s = sp.symbols("alpha B C J", real=True)
    f_cont = alpha_s * B_s + C_s * (1 - alpha_s) + J_s
    cont_entropy_op = sp.simplify((f_cont - alpha_s * sp.diff(f_cont, alpha_s)).subs(alpha_s, 1))
    audit29_old = branch_metrics(sp.Rational(212, 45) - sp.Rational(2, 3))
    audit29_consistent = branch_metrics(sp.Rational(212, 45) + sp.Rational(2, 3))

    # 3. Channel-by-channel smooth cigar bulk a_4(M_1) vs. conical K_4 on 4D Schwarzschild (b = 1)
    r_s = sp.Symbol("r_s", positive=True)
    i_bulk = sp.integrate(r_s ** (-4), (r_s, 1, sp.oo))  # exact 1/3
    K = sp.Symbol("K", real=True)
    kmap = {
        (0, 1): 1 + K,
        (0, 2): -sp.Rational(1, 2),
        (0, 3): -sp.Rational(1, 2),
        (1, 2): -sp.Rational(1, 2),
        (1, 3): -sp.Rational(1, 2),
        (2, 3): sp.Integer(1),
    }
    Riem = [[[[sp.Integer(0)] * 4 for _ in range(4)] for _ in range(4)] for _ in range(4)]
    for (i, j), val in kmap.items():
        Riem[i][j][i][j] = val
        Riem[j][i][j][i] = val
        Riem[i][j][j][i] = -val
        Riem[j][i][i][j] = -val
    basis = _sym_basis_10()
    Omega2 = sp.zeros(10, 10)
    for m in range(4):
        for n_idx in range(4):
            Om = sp.zeros(10, 10)
            for j in range(10):
                h = basis[j]
                out = sp.zeros(4, 4)
                for a_i in range(4):
                    for b_i in range(4):
                        out[a_i, b_i] = sum(
                            -Riem[c_i][a_i][m][n_idx] * h[c_i, b_i]
                            - Riem[c_i][b_i][m][n_idx] * h[a_i, c_i]
                            for c_i in range(4)
                        )
                for i in range(10):
                    Om[i, j] = sp.simplify(sp.trace(basis[i] * out))
            Omega2 += Om * Om

    blocks = [
        ("Ch.A", 2, sp.diag(-2, -2), 4, 2, 2, slice(0, 2)),
        ("Ch.B", 4, sp.diag(1, 1, 1, 1), 1, 1, 1, slice(2, 6)),
        ("Ch.C", 2, sp.diag(-2, -2), 0, 2, 0, slice(6, 8)),
        ("Ch.D", 2, sp.Matrix([[2, -2], [-2, 2]]), 0, 0, 0, slice(8, 10)),
    ]
    channel_table: dict[str, dict[str, sp.Rational]] = {}
    for name, dim, Ebg, cL, cEH, cBr, sl in blocks:
        trOm2 = sp.expand(sp.trace(Omega2[sl, sl]))
        trOm2_0 = trOm2.subs(K, 0)
        trOm2_1 = sp.Poly(trOm2, K).coeff_monomial(K)
        bulk_val = sp.Rational(1, 360) * i_bulk * (
            180 * sp.trace(Ebg * Ebg) + 30 * trOm2_0 + dim * 2 * 12
        )

        def k4_ch(c_val: int) -> sp.Rational:
            return sp.Rational(
                120 * sp.trace(Ebg) + 180 * (-2 * c_val * sp.trace(Ebg)) + 30 * trOm2_1 + dim * 2 * 8,
                720,
            )

        channel_table[name] = {
            "bulk": sp.Rational(bulk_val),
            "K4_lich": k4_ch(cL),
            "K4_eh": k4_ch(cEH),
            "K4_brane": k4_ch(cBr),
        }

    gh_bulk = -2 * sp.Rational(1, 360) * i_bulk * (30 * (-12) + 4 * 2 * 12)
    gh_k4 = -2 * sp.Rational(30 * (-8) + 4 * 2 * 8, 720)
    channel_table["-2*Ghost"] = {
        "bulk": sp.Rational(gh_bulk),
        "K4_lich": sp.Rational(gh_k4),
        "K4_eh": sp.Rational(gh_k4),
        "K4_brane": sp.Rational(gh_k4),
    }

    # Toy Weyl-coupled scalar D = -nabla^2 + lam / r_s^3 (E_bg = -lam / r_s^3) on Schwarzschild (b = 1)
    lam = sp.Symbol("lam", real=True)
    toy_bulk = sp.simplify(sp.Rational(1, 360) * i_bulk * (180 * lam**2 + 2 * 12))
    toy_k4_sharp = sp.simplify((120 * (-lam) + 16) / sp.Integer(720))

    # Ghost Krein A_2 coupling caveat:
    # (a) Naive 4D bulk-product ansatz using 4D Ricci scalar R_4 = 0 and E_bg^{gh} = Ric_4 = 0 gives 0.
    # (b) However, a codimension-2 tip BC jump can couple to intrinsic R[q]/6 (or R_{0101} = R[q]/2 != 0):
    #     on C_alpha x S^2, Delta a_1^{gh} * (1/(4*pi)) int_{S^2} (R[q]/6) dA = (-4)*(1/3) = -4/3 != 0,
    #     so the ghost tip sector remains an OPEN candidate chi(S) source on warped 4D Schwarzschild.
    #     Moreover, since the ghost FPS baseline already equals the Krein branch, adding a Krein-minus-Friedrichs
    #     jump onto an FPS baseline would double-count it.
    R_bg_rf = sp.Integer(0)
    E_bg_gh_rf = sp.zeros(4, 4)
    delta_A2_gh_naive_4d_product = sp.trace((sp.Rational(1, 6) * R_bg_rf * sp.eye(4) + E_bg_gh_rf) * (-4))
    b_rad = sp.Symbol("b", positive=True)
    R_q = 2 / b_rad**2
    transverse_s2_a1 = sp.simplify((1 / (4 * sp.pi)) * (4 * sp.pi * b_rad**2) * (R_q / 6))
    delta_A2_gh_intrinsic_s2 = sp.simplify(sp.Integer(-4) * transverse_s2_a1)

    # 4. Isolated Nambu-Goto two-normal Jacobi operator on Euclidean Schwarzschild bolt (radius b)
    #    Normal Riemann contraction: -R_{a A b}^A = -(k_{a2} + k_{a3}) delta_{ab} = -(-1/(2b^2) - 1/(2b^2)) delta_{ab} = +(1/b^2) delta_{ab}
    #    So D_xi = -Delta_{S^2} + (1/b^2) I_2 => E_xi = -(1/b^2) I_2, R[q] = 2/b^2, Area(S^2) = 4*pi*b^2.
    jacobi_mass_sq = sp.simplify(-(-1 / (2 * b_rad**2) - 1 / (2 * b_rad**2)))
    E_xi = -jacobi_mass_sq * sp.eye(2)
    a2_ng = sp.simplify(
        (sp.Rational(1, 4) / sp.pi) * (4 * sp.pi * b_rad**2) * sp.trace(sp.Rational(1, 6) * R_q * sp.eye(2) + E_xi)
    )
    # Check mixed variation xi^a * (1/2 q^{AB} d_a h_{AB} - nabla^A h_{aA}) vanishes identically on Ch.C (h_{aA}=0, q^{AB}h_{AB}=0)
    h22, h23 = sp.symbols("h22 h23", real=True)
    h_chC = sp.Matrix([[h22, h23], [h23, -h22]])
    mixed_ng_chC = sp.simplify(sp.Rational(1, 2) * sp.trace(h_chC))

    return {
        "schur_det_residual": schur_det_residual,
        "bare_branch": bare_branch,
        "brane_branch": brane_branch,
        "cont_entropy_op": cont_entropy_op,
        "audit29_old": audit29_old,
        "audit29_consistent": audit29_consistent,
        "channel_table": channel_table,
        "toy_bulk": toy_bulk,
        "toy_k4_sharp": toy_k4_sharp,
        "delta_A2_gh_naive_4d_product": delta_A2_gh_naive_4d_product,
        "delta_A2_gh_intrinsic_s2": delta_A2_gh_intrinsic_s2,
        "jacobi_mass_sq": jacobi_mass_sq,
        "a2_ng": a2_ng,
        "mixed_ng_chC": mixed_ng_chC,
        "lam": lam,
        "b_rad": b_rad,
        "C_s": C_s,
        "J_s": J_s,
    }
