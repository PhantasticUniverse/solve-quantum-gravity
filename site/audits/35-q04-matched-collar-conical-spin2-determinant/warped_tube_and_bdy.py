"""Clean-room symbolic & numerical verification of excised-tube BCs and 4D warped Schwarzschild.

Verifies:
  1. Sign-locked Vassilevich (hep-th/0306138 Eq. 5.33) boundary heat kernel a_4^{bdy}:
     - Flat unit 4-ball B^4 (scalar Dirichlet -1/180, Neumann +29/180, conformal Robin -1/180),
     - Conformal scalar on geodesic cap B_{th0} subset S^4 (identically -1/180 for all th0,
       uniquely locking R_{abab}^{Vass} = -k_{ab}),
     - Maxwell electric-magnetic duality (Abs == Rel == -31/90 on B^4 and
       -16*alpha/(315*eps^2) + 377*alpha/945 on excised 4D Schwarzschild tube r = eps).
  2. Exact Excised-Tube Theorem for replica-independent local geometric boundary data:
     a_4(alpha, eps) = alpha * F(eps) => (1 - alpha d_alpha) a_4|_{alpha=1} = 0 identically
     (giving K_4 = 0 in the local t << eps^2 regime, neither 212/45 nor 32/45), paired with
     TWO explicit alpha-dependent local Robin counterexamples: (a) UV-finite scalar Robin
     S_alpha = lam*(alpha^2 - 1)*eps/b^2 giving -8*lam/15, and (b) Krein-like Robin
     S(alpha) = sigma(alpha)/eps via Vassilevich 720*S*E giving -sigma'(1)*tr(E_bg) != 0.
  3. Corrected 4D warped Schwarzschild near-horizon curvature expansion:
     -f''/f = K_exc + 1 + (2/3)*eta + O(r^2), V_C^{EH} = 2*K_exc + 2 + (1/3)*eta,
     zero K_exc entry in Ch.D, V_warp = O(r^2/b^4), and O(eta*K_exc) = O((1-alpha)^2)
     vanishing from K_4 = (1 - alpha d_alpha) a_4|_{alpha=1} (= -d_alpha a_4^{cone}|_{alpha=1}).
  4. Exact symbolic proof that the l=2 trace-free symmetric tensor T_{AB} = diag(sin^2 th, -sin^4 th)
     on unit S^2 satisfies -nabla^2 T = 2 T (eigenvalue l(l+1) - 4 = 2), paired with the
     corrected projected Ch.C stretched-grid numerical check (alpha=0.75 logarithmic collapse
     trend delta = 1e-1 -> 1e-5; alpha=1.25 negative mode scaling as -mu_0 / delta^2).

Uses Python stdlib, numpy, and sympy only (zero scipy).
"""

from __future__ import annotations

import numpy as np
import sympy as sp
from sympy import Matrix, Rational as R, cos, cot, diff, expand, pi, series, simplify, sin, symbols, trace


def vassilevich_a4_bdy_density(
    dim_bundle: int,
    E: Matrix,
    E_n: Matrix,
    R_scal: sp.Expr,
    R_n: sp.Expr,
    R_anan: sp.Expr,
    R_anbn: Matrix,
    R_abcb: Matrix,
    L: Matrix,
    Pi_p: Matrix,
    Pi_m: Matrix,
    S: Matrix,
    chi_da_sq: Matrix | None = None,
    chi_da_db_L: Matrix | None = None,
    chi_chi_da_Om_an: Matrix | None = None,
) -> sp.Expr:
    """Exact local boundary integrand 360 * (4 pi)^2 b_4^{bdy} from Vassilevich hep-th/0306138 Eq. (5.33)."""
    I_b = sp.eye(dim_bundle)
    Laa = trace(L)
    Lab2 = trace(L * L)
    Lab3 = trace(L * L * L)
    tr_Ranbn_Lab = trace(R_anbn * L)
    tr_Rabcb_Lac = trace(R_abcb * L)

    term = sp.zeros(dim_bundle, dim_bundle)
    term += (240 * Pi_p - 120 * Pi_m) * E_n
    term += (42 * Pi_p - 18 * Pi_m) * R_n
    term += 120 * E * Laa
    term += 20 * R_scal * Laa * I_b
    term += (4 * R_anan * Laa - 12 * tr_Ranbn_Lab + 4 * tr_Rabcb_Lac) * I_b
    term += R(1, 21) * (
        (280 * Pi_p + 40 * Pi_m) * (Laa**3)
        + (168 * Pi_p - 264 * Pi_m) * Lab2 * Laa
        + (224 * Pi_p + 320 * Pi_m) * Lab3
    )
    term += 720 * S * E
    term += 120 * S * R_scal
    term += 144 * S * (Laa**2)
    term += 48 * S * Lab2
    term += 480 * (S * S) * Laa
    term += 480 * (S * S * S)
    if chi_chi_da_Om_an is not None:
        term += 60 * chi_chi_da_Om_an
    if chi_da_sq is not None:
        term += -12 * chi_da_sq * Laa - 120 * chi_da_sq * S
    if chi_da_db_L is not None:
        term += -24 * chi_da_db_L
    return expand(trace(term))


def eval_vector_abs_rel(
    L: Matrix,
    R_anan: sp.Expr,
    R_anbn: Matrix,
    R_abcb: Matrix,
    pref: sp.Expr,
    k1n: sp.Expr,
    k2n: sp.Expr,
    mode: str,
) -> sp.Expr:
    """Exact Vassilevich a_4^{bdy} for a 4-vector with Absolute or Relative BCs (including chi_{:a}, Omega_{an})."""
    Laa = trace(L)
    if mode == "abs":
        Pi_m = Matrix.diag(1, 0, 0, 0)
        Pi_p = Matrix.diag(0, 1, 1, 1)
        S = Matrix.diag(0, -L[0, 0], -L[1, 1], -L[2, 2])
    else:
        Pi_m = Matrix.diag(0, 1, 1, 1)
        Pi_p = Matrix.diag(1, 0, 0, 0)
        S = Matrix.diag(-Laa, 0, 0, 0)
    chi = Pi_p - Pi_m

    # Normal-tangential bundle connection omega_a on 1-forms: (omega_a)_{0,b} = +L_{ab}, (omega_a)_{b,0} = -L_{ab}
    chi_da = []
    for a in range(3):
        om_a = sp.zeros(4, 4)
        for b in range(3):
            om_a[0, b + 1] = L[a, b]
            om_a[b + 1, 0] = -L[a, b]
        chi_da.append(om_a * chi - chi * om_a)

    chi_da_sq = sum((M * M for M in chi_da), sp.zeros(4, 4))
    chi_da_db_L = sp.zeros(4, 4)
    for a in range(3):
        for b in range(3):
            if L[a, b] != 0:
                chi_da_db_L += chi_da[a] * chi_da[b] * L[a, b]

    # Bundle curvature Omega_{a n} on 1-forms (sign-locked Vassilevich convention: R_{anan}^{Vass} = -k_{an})
    k_vec = [k1n, k2n, k2n]
    chi_Om = sp.zeros(4, 4)
    for a in range(3):
        Om_an = sp.zeros(4, 4)
        Om_an[0, a + 1] = -k_vec[a]
        Om_an[a + 1, 0] = k_vec[a]
        chi_Om += chi * chi_da[a] * Om_an

    Z4 = sp.zeros(4, 4)
    tr_bdy = vassilevich_a4_bdy_density(
        4,
        Z4,
        Z4,
        sp.Integer(0),
        sp.Integer(0),
        R_anan,
        R_anbn,
        R_abcb,
        L,
        Pi_p,
        Pi_m,
        S,
        chi_da_sq=chi_da_sq,
        chi_da_db_L=chi_da_db_L,
        chi_chi_da_Om_an=chi_Om,
    )
    return expand(tr_bdy * pref)


def sign_lock_vassilevich_eq533() -> dict[str, sp.Expr]:
    """Lock all Vassilevich Eq. (5.33) signs via B^4, conformal S^4 cap, and Maxwell E-M duality."""
    Z1 = sp.zeros(1, 1)
    I1 = sp.eye(1)
    Z3 = sp.zeros(3, 3)

    # 1. Unit flat 4-ball B^4 (L = I_3, Vol(S^3) = 2 pi^2 => pref = 2 pi^2 / (360 * 16 pi^2) = 1/2880)
    L_b4 = sp.eye(3)
    pref_b4 = R(1, 2880)
    sc_b4_D = simplify(vassilevich_a4_bdy_density(1, Z1, Z1, 0, 0, 0, Z3, Z3, L_b4, Z1, I1, Z1) * pref_b4)
    sc_b4_N = simplify(vassilevich_a4_bdy_density(1, Z1, Z1, 0, 0, 0, Z3, Z3, L_b4, I1, Z1, Z1) * pref_b4)
    sc_b4_confR = simplify(vassilevich_a4_bdy_density(1, Z1, Z1, 0, 0, 0, Z3, Z3, L_b4, I1, Z1, -I1) * pref_b4)

    # 2. Conformal scalar (E = -R/6 = -2) on geodesic cap B_{th0} subset unit S^4
    th0 = symbols("th0", positive=True)
    vol_bulk = 2 * pi**2 * (R(2, 3) - cos(th0) + cos(th0) ** 3 / 3)
    vol_bdy = 2 * pi**2 * sin(th0) ** 3
    pref = 1 / (360 * 16 * pi**2)
    a4_bulk = pref * (-24) * vol_bulk
    L_cap = cot(th0) * sp.eye(3)
    E_conf = Matrix([[-2]])

    cap_results: dict[int, tuple[sp.Expr, sp.Expr]] = {}
    for s_R in (1, -1):
        R_anan = -3 * s_R
        R_anbn = -s_R * sp.eye(3)
        R_abcb = -2 * s_R * sp.eye(3)
        tr_D = vassilevich_a4_bdy_density(1, E_conf, Z1, 12, 0, R_anan, R_anbn, R_abcb, L_cap, Z1, I1, Z1)
        tr_R = vassilevich_a4_bdy_density(
            1, E_conf, Z1, 12, 0, R_anan, R_anbn, R_abcb, L_cap, I1, Z1, -cot(th0) * I1
        )
        cap_results[s_R] = (
            sp.trigsimp(a4_bulk + pref * tr_D * vol_bdy),
            sp.trigsimp(a4_bulk + pref * tr_R * vol_bdy),
        )

    # 3. Maxwell E-M duality on B^4: Max(Abs) = Vec(Abs) - 2*Sc(N) == Max(Rel) = Vec(Rel) - 2*Sc(D)
    vec_abs_b4 = eval_vector_abs_rel(L_b4, 0, Z3, Z3, pref_b4, 0, 0, "abs")
    vec_rel_b4 = eval_vector_abs_rel(L_b4, 0, Z3, Z3, pref_b4, 0, 0, "rel")
    max_abs_b4 = simplify(vec_abs_b4 - 2 * sc_b4_N)
    max_rel_b4 = simplify(vec_rel_b4 - 2 * sc_b4_D)

    return {
        "sc_b4_D": sc_b4_D,
        "sc_b4_N": sc_b4_N,
        "sc_b4_confR": sc_b4_confR,
        "s4_cap_D_sR_plus1": cap_results[1][0],
        "s4_cap_confR_sR_plus1": cap_results[1][1],
        "s4_cap_D_sR_minus1": cap_results[-1][0],
        "vec_abs_b4": vec_abs_b4,
        "vec_rel_b4": vec_rel_b4,
        "max_abs_b4": max_abs_b4,
        "max_rel_b4": max_rel_b4,
        "th0": th0,
    }


def excised_tube_theorem_and_robin_counterexample() -> dict[str, object]:
    """Compute excised-Schwarzschild a_4^{bdy} for replica-independent BCs and alpha-dependent Robin counterexample."""
    r, eps, alpha, lam = symbols("r eps alpha lam", positive=True)
    lam_real = symbols("lam_real", real=True)
    c2, c4, c6 = symbols("c2 c4 c6")
    rs_ansatz = 1 + c2 * r**2 + c4 * r**4 + c6 * r**6
    poly_eq = expand(diff(rs_ansatz, r) ** 2 * rs_ansatz - (rs_ansatz - 1))
    c2_val = [sol for sol in sp.solve(sp.Poly(poly_eq, r).coeff_monomial(r**2), c2) if sol > 0][0]
    c4_val = sp.solve(sp.Poly(poly_eq.subs(c2, c2_val), r).coeff_monomial(r**4), c4)[0]
    c6_val = sp.solve(sp.Poly(poly_eq.subs({c2: c2_val, c4: c4_val}), r).coeff_monomial(r**6), c6)[0]

    Rs = 1 + c2_val * r**2 + c4_val * r**4 + c6_val * r**6
    f_r = expand(2 * alpha * diff(Rs, r))

    # Near-horizon sectional curvatures & Ricci-flatness check through O(r^2)
    K_01 = series(-diff(f_r, r, 2) / f_r, r, 0, 4).removeO()
    K_02 = series(-diff(Rs, r, 2) / Rs, r, 0, 4).removeO()
    K_12 = series(-diff(f_r, r) * diff(Rs, r) / (f_r * Rs), r, 0, 4).removeO()
    K_23 = series((1 - diff(Rs, r) ** 2) / Rs**2, r, 0, 4).removeO()
    ric_rr = series(K_01 + 2 * K_02, r, 0, 4).removeO()
    ric_tt = series(K_01 + 2 * K_12, r, 0, 4).removeO()
    ric_22 = series(K_02 + K_12 + K_23, r, 0, 4).removeO()

    # Excised tube r = eps geometry (inward normal +d_r)
    L11 = series(-diff(f_r, r) / f_r, r, 0, 4).removeO().subs(r, eps)
    L22 = series(-diff(Rs, r) / Rs, r, 0, 4).removeO().subs(r, eps)
    L = Matrix.diag(L11, L22, L22)
    pref_bdy = series(f_r * Rs**2 / 720, r, 0, 5).removeO().subs(r, eps)

    k1n = K_01.subs(r, eps)
    k2n = K_02.subs(r, eps)
    k12 = K_12.subs(r, eps)
    k23 = K_23.subs(r, eps)
    R_anan = series(-(k1n + 2 * k2n), eps, 0, 2).removeO()
    R_anbn = Matrix.diag(-k1n, -k2n, -k2n)
    R_abcb = Matrix.diag(-(k12 + k12), -(k12 + k23), -(k12 + k23))

    Z1, I1 = sp.zeros(1, 1), sp.eye(1)
    Z4, I4 = sp.zeros(4, 4), sp.eye(4)
    Z10, I10 = sp.zeros(10, 10), sp.eye(10)

    def trunc0(expr: sp.Expr) -> sp.Expr:
        return expand(series(expr, eps, 0, 1).removeO())

    def replica_op(expr: sp.Expr) -> sp.Expr:
        return simplify((expr - alpha * diff(expr, alpha)).subs(alpha, 1))

    # 1. Scalar Dirichlet & Neumann
    sc_D = trunc0(vassilevich_a4_bdy_density(1, Z1, Z1, 0, 0, R_anan, R_anbn, R_abcb, L, Z1, I1, Z1) * pref_bdy)
    sc_N = trunc0(vassilevich_a4_bdy_density(1, Z1, Z1, 0, 0, R_anan, R_anbn, R_abcb, L, I1, Z1, Z1) * pref_bdy)

    # 2. Vector Absolute & Relative + Maxwell E-M duality on excised Schwarzschild tube
    vec_abs = trunc0(eval_vector_abs_rel(L, R_anan, R_anbn, R_abcb, pref_bdy, k1n, k2n, "abs"))
    vec_rel = trunc0(eval_vector_abs_rel(L, R_anan, R_anbn, R_abcb, pref_bdy, k1n, k2n, "rel"))
    max_abs = expand(vec_abs - 2 * sc_N)
    max_rel = expand(vec_rel - 2 * sc_D)

    # 3. Graviton (10 comps, E = E_0 / R_s^3) minus 2 * Ghost (4 comps, E = 0)
    E_grav_0 = Matrix.diag(-2, -2, 1, 1, 1, 1, -2, -2, 0, 4)
    E_grav_eps = (E_grav_0 / Rs**3).subs(r, eps)
    E_grav_n_eps = diff(E_grav_0 / Rs**3, r).subs(r, eps)

    grav_D = trunc0(
        vassilevich_a4_bdy_density(10, E_grav_eps, E_grav_n_eps, 0, 0, R_anan, R_anbn, R_abcb, L, Z10, I10, Z10)
        * pref_bdy
    )
    grav_N = trunc0(
        vassilevich_a4_bdy_density(10, E_grav_eps, E_grav_n_eps, 0, 0, R_anan, R_anbn, R_abcb, L, I10, Z10, Z10)
        * pref_bdy
    )
    gh_D = trunc0(vassilevich_a4_bdy_density(4, Z4, Z4, 0, 0, R_anan, R_anbn, R_abcb, L, Z4, I4, Z4) * pref_bdy)
    gh_N = trunc0(vassilevich_a4_bdy_density(4, Z4, Z4, 0, 0, R_anan, R_anbn, R_abcb, L, I4, Z4, Z4) * pref_bdy)
    net_D = expand(grav_D - 2 * gh_D)
    net_N = expand(grav_N - 2 * gh_N)

    # 4. General channel-diagonal alpha-independent Robin S_I = s_I / eps
    sA, sB, sC, sD0, sD4 = symbols("sA sB sC sD0 sD4", real=True)
    S_diag = Matrix.diag(sA, sA, sB, sB, sB, sB, sC, sC, sD0, sD4) / eps
    grav_robin_indep = trunc0(
        vassilevich_a4_bdy_density(10, E_grav_eps, E_grav_n_eps, 0, 0, R_anan, R_anbn, R_abcb, L, I10, Z10, S_diag)
        * pref_bdy
    )

    # 5. EXPLICIT alpha-DEPENDENT ROBIN COUNTEREXAMPLES:
    #    (a) UV-finite scalar Robin S_alpha = lam_real * (alpha^2 - 1) * eps (b = 1) => -8*lam_real/15
    S_counter = Matrix([[lam_real * (alpha**2 - 1) * eps]])
    sc_robin_counter = trunc0(
        vassilevich_a4_bdy_density(1, Z1, Z1, 0, 0, R_anan, R_anbn, R_abcb, L, I1, Z1, S_counter) * pref_bdy
    )
    counter_replica_response = replica_op(sc_robin_counter)

    #    (b) Krein-like Robin S(alpha) = sigma(alpha) / eps (with sigma(1) = 0, e.g. -nu(alpha)/eps)
    #        coupled through Vassilevich Eq. (5.33)'s 720 * S * E term on a channel with nonzero E_bg:
    #        (1/(360 * (4 pi)^2)) * int_{dM} 720 * tr(S * E_bg) dA = alpha * sigma(alpha) * tr(E_bg) + O(eps^2)
    #        => (1 - alpha d_alpha)|_{alpha=1} = -sigma'(1) * tr(E_bg) != 0!
    sigma_fn = sp.Function("sigma")(alpha)
    E0_sym = symbols("E_0", real=True)
    S_krein = Matrix([[sigma_fn / eps]])
    E_chan = Matrix([[E0_sym / Rs.subs(r, eps) ** 3]])
    # Isolate the 720 * S * E contribution directly from Vassilevich Eq. (5.33) (pref_bdy = Vol(dM)/(360*16*pi^2)):
    krein_720SE_a4 = trunc0(720 * trace(S_krein * E_chan) * pref_bdy)
    krein_720SE_replica = simplify(
        (krein_720SE_a4 - alpha * diff(krein_720SE_a4, alpha)).subs(alpha, 1).subs(sigma_fn.subs(alpha, 1), 0)
    )
    # Concrete Krein example: sigma(alpha) = -s_spin * (1/alpha - 1) on Ch.A (2 modes, tr(E_bg) = -4, s = 2 => +8)
    s_spin = symbols("s_spin", positive=True)
    krein_sigma_concrete = -s_spin * (1 / alpha - 1)
    krein_720SE_chA = simplify(
        krein_720SE_a4.subs({sigma_fn: krein_sigma_concrete, E0_sym: sp.Integer(-4), s_spin: sp.Integer(2)})
    )
    krein_720SE_chA_replica = replica_op(krein_720SE_chA)

    return {
        "Rs": Rs,
        "f_r": f_r,
        "ric_rr": ric_rr,
        "ric_tt": ric_tt,
        "ric_22": ric_22,
        "sc_D": sc_D,
        "sc_N": sc_N,
        "vec_abs": vec_abs,
        "vec_rel": vec_rel,
        "max_abs": max_abs,
        "max_rel": max_rel,
        "net_D": net_D,
        "net_N": net_N,
        "replica_responses_independent": {
            "sc_D": replica_op(sc_D),
            "sc_N": replica_op(sc_N),
            "vec_abs": replica_op(vec_abs),
            "vec_rel": replica_op(vec_rel),
            "net_D": replica_op(net_D),
            "net_N": replica_op(net_N),
            "grav_robin_indep": replica_op(grav_robin_indep),
        },
        "sc_robin_counter": sc_robin_counter,
        "counter_replica_response": counter_replica_response,
        "counter_at_minus15_over_2": counter_replica_response.subs(lam_real, R(-15, 2)),
        "krein_720SE_a4": krein_720SE_a4,
        "krein_720SE_replica": krein_720SE_replica,
        "krein_720SE_chA_replica": krein_720SE_chA_replica,
        "sigma_fn": sigma_fn,
        "E0_sym": E0_sym,
        "eps": eps,
        "alpha": alpha,
        "lam_real": lam_real,
    }


def corrected_warped_schwarzschild_near_horizon() -> dict[str, object]:
    """Derive corrected 4D warped Schwarzschild -f''/f, V_warp, V_C^{EH}, Ch.D, and b_4(K_exc, eta)."""
    r, tau, th, ph = symbols("r tau th ph", real=True)
    f = sp.Function("f")(r)
    Rs = sp.Function("R_s")(r)
    coords = (r, tau, th, ph)

    # 1. Exact corrected -f''/f expansion for f = f_delta * g(r) with g(r) = 1 - r^2/6 + 11*r^4/240
    fd = sp.Function("f_delta")(r)
    K_exc, eta = symbols("K_exc eta", real=True)
    g_warp = 1 - r**2 / 6 + R(11, 240) * r**4
    f_prod = fd * g_warp
    neg_fpp_over_f = expand(-diff(f_prod, r, 2) / f_prod)
    # Substitute fd'' = -K_exc * fd and fd' = (1 + eta) * fd / r, then take O(r^0)
    k01_corrected = series(
        neg_fpp_over_f.subs({diff(fd, r, 2): -K_exc * fd, diff(fd, r): (1 + eta) * fd / r}),
        r,
        0,
        2,
    ).removeO()

    # 2. Exact 4D warped metric Christoffels, Riemann, orthonormal spin connection, and V_warp
    g = Matrix.diag(1, f**2, Rs**2, Rs**2 * sin(th) ** 2)
    ginv = Matrix.diag(1, 1 / f**2, 1 / Rs**2, 1 / (Rs**2 * sin(th) ** 2))
    e_co = [sp.Integer(1), f, Rs, Rs * sin(th)]
    e_inv = [1 / x for x in e_co]

    G = [[[sp.Integer(0)] * 4 for _ in range(4)] for _ in range(4)]
    for i in range(4):
        for j in range(4):
            for k in range(4):
                val = R(1, 2) * ginv[i, i] * (
                    (diff(g[i, i], coords[j]) if i == k else 0)
                    + (diff(g[i, i], coords[k]) if i == j else 0)
                    - (diff(g[j, j], coords[i]) if j == k else 0)
                )
                if val != 0:
                    G[i][j][k] = simplify(val)

    # Orthonormal spin connection om[c][a][b]
    om = [[[sp.Integer(0)] * 4 for _ in range(4)] for _ in range(4)]
    for c in range(4):
        for a in range(4):
            for b in range(4):
                t1 = diff(e_co[a], coords[c]) if a == b else 0
                t2 = G[a][c][b] * e_co[a]
                om[c][a][b] = simplify(-e_inv[c] * e_inv[b] * (t1 - t2))

    s2 = sp.sqrt(2)

    def sym_mat(entries: dict[tuple[int, int], sp.Expr]) -> Matrix:
        mat = sp.zeros(4, 4)
        for (i, j), val in entries.items():
            mat[i, j] += val
        return mat

    basis = [
        sym_mat({(0, 0): 1 / s2, (1, 1): -1 / s2}),
        sym_mat({(0, 1): 1 / s2, (1, 0): 1 / s2}),
        sym_mat({(0, 2): 1 / s2, (2, 0): 1 / s2}),
        sym_mat({(0, 3): 1 / s2, (3, 0): 1 / s2}),
        sym_mat({(1, 2): 1 / s2, (2, 1): 1 / s2}),
        sym_mat({(1, 3): 1 / s2, (3, 1): 1 / s2}),
        sym_mat({(2, 2): 1 / s2, (3, 3): -1 / s2}),
        sym_mat({(2, 3): 1 / s2, (3, 2): 1 / s2}),
        sym_mat({(0, 0): 1 / s2, (1, 1): 1 / s2}),
        sym_mat({(2, 2): 1 / s2, (3, 3): 1 / s2}),
    ]

    def conn_mat_10(c_idx: int) -> Matrix:
        mat = sp.zeros(10, 10)
        for j in range(10):
            h = basis[j]
            out = sp.zeros(4, 4)
            for a in range(4):
                for b in range(4):
                    acc = sp.Integer(0)
                    for m in range(4):
                        w1 = om[c_idx][m][a]
                        w2 = om[c_idx][m][b]
                        if c_idx == 3 and ((m == 2 and a == 3) or (m == 3 and a == 2)):
                            w1 = 0
                        if c_idx == 3 and ((m == 2 and b == 3) or (m == 3 and b == 2)):
                            w2 = 0
                        acc += -w1 * h[m, b] - w2 * h[a, m]
                    out[a, b] = acc
            for i in range(10):
                mat[i, j] = simplify(trace(basis[i] * out))
        return mat

    W2 = conn_mat_10(2)
    W3 = conn_mat_10(3)
    V_warp = simplify(-(W2 * W2 + W3 * W3))
    w_ratio = diff(Rs, r) / Rs
    # Verify every entry of V_warp is a pure numerical multiple of (Rs'/Rs)^2
    V_warp_ratio_ok = all(
        simplify(V_warp[i, j] / w_ratio**2).is_number for i in range(10) for j in range(10) if V_warp[i, j] != 0
    )
    V_warp_chC_offblock = [
        V_warp[i, j]
        for i in range(10)
        for j in range(10)
        if ((i in (6, 7)) ^ (j in (6, 7))) and V_warp[i, j] != 0
    ]

    # 3. Corrected warped collar potential V_EH and 360*b_4 with k01 = K_exc + 1 + (2/3)*eta
    kmap = {
        (0, 1): K_exc + 1 + R(2, 3) * eta,
        (0, 2): -R(1, 2),
        (0, 3): -R(1, 2),
        (1, 2): -(1 + eta) / 2,
        (1, 3): -(1 + eta) / 2,
        (2, 3): sp.Integer(1),
    }
    Riem_c = [[[[sp.Integer(0)] * 4 for _ in range(4)] for _ in range(4)] for _ in range(4)]
    for (i, j), val in kmap.items():
        Riem_c[i][j][i][j] = val
        Riem_c[j][i][j][i] = val
        Riem_c[i][j][j][i] = -val
        Riem_c[j][i][i][j] = -val
    Ric_c = Matrix(4, 4, lambda i, j: expand(sum(Riem_c[m][i][m][j] for m in range(4))))
    R_c = expand(trace(Ric_c))
    Ric2_c = expand(trace(Ric_c * Ric_c))
    Riem2_c = expand(
        sum(Riem_c[a][b][c][d] ** 2 for a in range(4) for b in range(4) for c in range(4) for d in range(4))
    )

    def v_eh_c(h: Matrix) -> Matrix:
        trh = trace(h)
        rh = trace(Ric_c * h)
        gv = sp.zeros(4, 4)
        for a in range(4):
            for b in range(4):
                acc = sp.Integer(0)
                for c in range(4):
                    acc += -Ric_c[a, c] * h[c, b] - Ric_c[b, c] * h[c, a]
                    for d in range(4):
                        acc += -2 * Riem_c[a][c][b][d] * h[c, d]
                if a == b:
                    acc += rh - R(1, 2) * R_c * trh
                acc += trh * Ric_c[a, b] + R_c * h[a, b]
                gv[a, b] = expand(acc)
        return gv - R(1, 2) * trace(gv) * sp.eye(4)

    V_collar = sp.zeros(10, 10)
    for j in range(10):
        res = v_eh_c(basis[j])
        for i in range(10):
            V_collar[i, j] = expand(trace(basis[i] * res))

    E_eh = -V_collar
    E_br = E_eh.copy()
    E_br[6, 6] += 2 * K_exc
    E_br[7, 7] += 2 * K_exc

    def net_360_b4(E_mat: Matrix) -> sp.Expr:
        grav = (
            60 * R_c * trace(E_mat)
            + 180 * trace(E_mat * E_mat)
            + 30 * (-6 * Riem2_c)
            + 10 * (5 * R_c**2 - 2 * Ric2_c + 2 * Riem2_c)
        )
        gh = (
            60 * R_c * trace(Ric_c)
            + 180 * trace(Ric_c * Ric_c)
            + 30 * (-Riem2_c)
            + 4 * (5 * R_c**2 - 2 * Ric2_c + 2 * Riem2_c)
        )
        return expand(grav - 2 * gh)

    b4_eh = net_360_b4(E_eh)
    b4_br = net_360_b4(E_br)
    c1_eh_eta0 = sp.Poly(b4_eh.subs(eta, 0), K_exc).coeff_monomial(K_exc)
    c1_br_eta0 = sp.Poly(b4_br.subs(eta, 0), K_exc).coeff_monomial(K_exc)

    return {
        "k01_corrected": k01_corrected,
        "V_warp_chC_diag": V_warp[6, 6],
        "V_warp_ratio_ok": V_warp_ratio_ok,
        "V_warp_chC_offblock": V_warp_chC_offblock,
        "V_chC_eh": V_collar[6:8, 6:8],
        "V_chC_brane": -E_br[6:8, 6:8],
        "V_chD_eh": V_collar[8:10, 8:10],
        "chD_has_K_exc": K_exc in V_collar[8:10, 8:10].free_symbols,
        "b4_360_eh": b4_eh,
        "b4_360_br": b4_br,
        "K4_eh_eta0": R(c1_eh_eta0, 720),
        "K4_br_eta0": R(c1_br_eta0, 720),
        "K_exc": K_exc,
        "eta": eta,
        "w_ratio": w_ratio,
    }


def s2_tracefree_rough_laplacian_symbolic() -> dict[str, sp.Expr]:
    """Prove directly from S^2 Christoffels that T_{AB} = diag(sin^2 th, -sin^4 th) satisfies -nabla^2 T = 2 T."""
    th, ph = symbols("theta phi", real=True)
    coords = (th, ph)
    g = Matrix.diag(sp.Integer(1), sin(th) ** 2)
    ginv = Matrix.diag(sp.Integer(1), 1 / sin(th) ** 2)

    # Christoffels on unit S^2
    G = [[[sp.Integer(0)] * 2 for _ in range(2)] for _ in range(2)]
    for i in range(2):
        for j in range(2):
            for k in range(2):
                val = R(1, 2) * ginv[i, i] * (
                    (diff(g[i, i], coords[j]) if i == k else 0)
                    + (diff(g[i, i], coords[k]) if i == j else 0)
                    - (diff(g[j, j], coords[i]) if j == k else 0)
                )
                if val != 0:
                    G[i][j][k] = simplify(val)

    T = Matrix.diag(sin(th) ** 2, -(sin(th) ** 4))
    trace_T = simplify(ginv[0, 0] * T[0, 0] + ginv[1, 1] * T[1, 1])

    # First covariant derivative DT[c][a][b] = nabla_c T_{ab}
    DT = [[[sp.Integer(0)] * 2 for _ in range(2)] for _ in range(2)]
    for c in range(2):
        for a in range(2):
            for b in range(2):
                val = diff(T[a, b], coords[c])
                for m in range(2):
                    val -= G[m][c][a] * T[m, b] + G[m][c][b] * T[a, m]
                DT[c][a][b] = simplify(val)

    # Rough Laplacian (-nabla^2 T)_{ab} = -g^{cd} nabla_d (nabla_c T_{ab})
    neg_lap_T = sp.zeros(2, 2)
    for a in range(2):
        for b in range(2):
            acc = sp.Integer(0)
            for c in range(2):
                val = diff(DT[c][a][b], coords[c])
                for m in range(2):
                    val -= G[m][c][c] * DT[m][a][b] + G[m][c][a] * DT[c][m][b] + G[m][c][b] * DT[c][a][m]
                acc -= ginv[c, c] * val
            neg_lap_T[a, b] = simplify(sp.trigsimp(acc))

    eigen_residual = sp.Matrix(2, 2, lambda i, j: simplify(sp.trigsimp(neg_lap_T[i, j] - 2 * T[i, j])))
    return {
        "trace_T": trace_T,
        "neg_lap_T": neg_lap_T,
        "eigen_residual": eigen_residual,
    }


def _solve_projected_chc_stretched(
    alpha: float,
    delta: float,
    include_k_exc: bool,
    n_cells: int = 1200,
    r_max: float = 2.0,
    t_val: float = 0.2,
) -> tuple[float, float]:
    """Symmetric finite-volume stretched-grid solver for the projected Ch.C radial block (l = 2: +2/R_s^2)."""

    def eval_w_V(rv: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        rv_safe = np.maximum(rv, 1e-30)
        rh = rv_safe / delta
        ph = alpha * rh + 0.5 * (1.0 - alpha) * (rh / (1.0 + rh**2) + np.arctan(rh))
        php = alpha + (1.0 - alpha) / (1.0 + rh**2) ** 2
        phpp = -4.0 * (1.0 - alpha) * rh / (1.0 + rh**2) ** 3
        fd = delta * ph
        fdp = php
        fdpp = phpp / delta
        kex = -fdpp / fd

        xv = 0.25 * rv_safe**2
        for _ in range(15):
            sx = np.sqrt(xv)
            fx = np.sqrt(xv * (1.0 + xv)) + np.arcsinh(sx) - rv_safe
            dfx = np.sqrt((1.0 + xv) / xv)
            xv = np.maximum(xv - fx / dfx, 1e-30)
        rsv = 1.0 + xv
        rsvp = np.sqrt(1.0 - 1.0 / rsv)
        rsvpp = 0.5 / rsv**2
        rsvppp = -rsvp / rsv**3

        small = rv_safe < 1e-4
        r2 = rv_safe**2
        gw = np.where(small, 1.0 - r2 / 6.0 + 11.0 * r2**2 / 240.0, 2.0 * rsvp / rv_safe)
        gp = np.where(
            small,
            -rv_safe / 3.0 + 11.0 * rv_safe**3 / 60.0,
            (2.0 * rsvpp * rv_safe - 2.0 * rsvp) / rv_safe**2,
        )
        gpp = np.where(
            small,
            -1.0 / 3.0 + 11.0 * r2 / 20.0,
            (2.0 * rsvppp * rv_safe**2 - 4.0 * rsvpp * rv_safe + 4.0 * rsvp) / rv_safe**3,
        )

        fv = fd * gw
        fvp = fdp * gw + fd * gp
        wv = np.where(rv == 0.0, 0.0, fv * rsv**2)
        k01_bg = -2.0 * (fdp / fd) * (gp / gw) - gpp / gw
        k02v = -rsvpp / rsv
        k12v = -(fvp / fv) * (rsvp / rsv)
        k23v = 1.0 / rsv**3
        # Corrected angular rough-Laplacian eigenvalue l(l+1) - 4 = 2 at l = 2 (+2.0 / rsv^2)
        vb = 2.0 * k23v + 2.0 * k01_bg + 2.0 * k02v + 2.0 * k12v + 2.0 * (rsvp / rsv) ** 2 + 2.0 / rsv**2
        vt = vb + (2.0 * kex if include_k_exc else 0.0)
        return wv, vt

    gam = max(4.0, float(np.log(20.0 * r_max / (delta * n_cells)) + 2.0))
    u_edge = np.linspace(0.0, 1.0, n_cells + 1)
    u_c = 0.5 * (u_edge[:-1] + u_edge[1:])
    r_edge = r_max * np.expm1(gam * u_edge) / np.expm1(gam)
    r_c = r_max * np.expm1(gam * u_c) / np.expm1(gam)
    dr_cell = np.diff(r_edge)
    dr_mid = np.diff(r_c)

    w_c, V_c = eval_w_V(r_c)
    w_e, _ = eval_w_V(r_edge)
    mass = w_c * dr_cell
    flux_int = w_e[1:-1] / dr_mid
    flux_r = w_e[-1] / (r_max - r_c[-1])

    k_diag = np.zeros(n_cells)
    k_diag[:-1] += flux_int
    k_diag[1:] += flux_int
    k_diag[-1] += flux_r

    diag = k_diag / mass + V_c
    off = -flux_int / np.sqrt(mass[:-1] * mass[1:])
    H = np.diag(diag) + np.diag(off, 1) + np.diag(off, -1)
    evals = np.linalg.eigvalsh(H)
    ht = float(np.sum(np.exp(-t_val * evals[evals < 100.0 / t_val])))
    return float(evals[0]), ht


def projected_chc_stretched_grid_numerics(n_cells: int = 1200) -> dict[str, list[dict[str, float]]]:
    """Run corrected projected Ch.C stretched-grid checks on alpha=0.75 and alpha=1.25."""
    deficit_rows: list[dict[str, float]] = []
    for delta in (1e-1, 1e-2, 1e-3, 1e-4, 1e-5):
        l_br, ht_br = _solve_projected_chc_stretched(0.75, delta, False, n_cells=n_cells)
        l_off, ht_off = _solve_projected_chc_stretched(0.75, delta, True, n_cells=n_cells)
        diff_ht = ht_off - ht_br
        deficit_rows.append(
            {
                "delta": delta,
                "lam0_brane": l_br,
                "lam0_off": l_off,
                "tr_brane": ht_br,
                "tr_off": ht_off,
                "diff_tr": diff_ht,
                "diff_times_log": diff_ht * float(np.log(1.0 / delta)),
            }
        )

    excess_rows: list[dict[str, float]] = []
    for delta in (1e-1, 5e-2, 2.5e-2, 1.25e-2):
        l_br, _ = _solve_projected_chc_stretched(1.25, delta, False, n_cells=n_cells)
        l_off, _ = _solve_projected_chc_stretched(1.25, delta, True, n_cells=n_cells)
        excess_rows.append(
            {
                "delta": delta,
                "lam0_brane": l_br,
                "lam0_off": l_off,
                "delta2_lam0_off": delta**2 * l_off,
            }
        )
    return {"deficit_0p75": deficit_rows, "excess_1p25": excess_rows}
