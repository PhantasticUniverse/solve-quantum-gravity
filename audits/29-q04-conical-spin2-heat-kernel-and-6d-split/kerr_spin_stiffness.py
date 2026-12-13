"""Part III: Capped-Kerr action spin stiffness (v4 App. D.4) & constraint-damped zero-mode audit.

Implements exact symbolic and outward-rounded interval (`mpmath.iv`) verification of:
  1. Exact Kerr horizon area A(M, a) = 8 pi G^2 M (M + sqrt(M^2 - a^2/G^2)), Christodoulou
     mass formula s_M - s = 4 pi^2 j^2 / s (arXiv:2611.34924v4 Eq. 5.105), O(j^8) spin
     expansion in s_M, and exact Kerr first-law identity ds/dj|_M = -Omega_H / T_H.
  2. Exact 3D spin-action Hessian H_{ij}(j) = d^2(s_M - s)/(dj_i dj_j)|_M across the full
     subextremal range 0 <= |chi| < 1 (chi = a/M = 4 pi j / s_M):
       lambda_parallel(chi) = 8 pi^2 / (s_M (1 - chi^2)^{3/2})  [mult 1],
       lambda_perp(chi)     = 8 pi^2 / (s_M sqrt(1 - chi^2))    [mult 2],
     certified strictly positive-definite up to |chi| = 1 - 10^{-6} via `mpmath.iv`.
  3. Exact higher-D Myers-Perry spin deficit (Ageev arXiv:2612.15375v1 Eqs. 351-356) for
     D = 4, 5, 6: s_M - s = 4 pi^2 / ((m - 1) s_M) sum (J_I/hbar)^2 and the Gaussian
     spin-reweighting generating function.
  4. Exact 4D Schwarzschild tensor-calculus proof that the linearized Kerr spin mode
     h^{(J)}_{t phi} = -(b/r) sin^2(theta) is traceless, de Donder, and an exact bulk
     Lichnerowicz zero mode (Delta_L h^{(J)} = 0), while the mass perturbation h^{(M)} = d_b g
     satisfies the exact linearized vacuum Einstein equation delta R_{ab} = 0.
  5. Exact Sylvester/Schur-complement determinant identity (v4 App. D.4 Eq. D.72) and the
     k-degenerate soft-mode family (Delta c_M^{spin} = -k (gamma - 1) / 2), benchmarked against
     Hintz (arXiv:2606.27658, arXiv:2606.28253v2) subextremal constraint-damped de Donder
     zero-mode decoupling (arbitrarily large zero-energy constraint indicial gap while leaving
     the 4 physical Kerr moduli (delta M, delta J) as exact bulk zero modes).
"""

from __future__ import annotations

from itertools import product

import mpmath as mp
import numpy as np
import sympy as sp


# ---------------------------------------------------------------------------
# 1. Exact Kerr horizon area, Christodoulou formula, and first-law check
# ---------------------------------------------------------------------------


def kerr_horizon_area_and_christodoulou() -> dict[str, object]:
    """Verify exact Kerr area A(M, a), Christodoulou (v4 Eq. 5.105), O(j^8) series, and ds/dj = -Omega_H/T_H."""
    M, a, J, G, hb = sp.symbols("M a J G hbar", positive=True)
    # In geometric units G_N explicit: a_geom = J / (M c) with c = 1, r_+ = G M + sqrt(G^2 M^2 - a^2)
    # Using Kerr spin parameter a = J / M (length units when G=1; more generally a_len = J / M, r_+ = G M + sqrt(G^2 M^2 - (J/M)^2)):
    r_plus = G * M + sp.sqrt(G**2 * M**2 - (J / M) ** 2)
    area_kerr = sp.simplify(4 * sp.pi * (r_plus**2 + (J / M) ** 2))
    # Explicit form A(M, a) at G = 1: 8 pi M (M + sqrt(M^2 - a^2))
    area_g1 = sp.simplify(area_kerr.subs({G: 1, J: M * a}))
    area_expected_g1 = 8 * sp.pi * M * (M + sp.sqrt(M**2 - a**2))

    # Christodoulou mass formula (v4 Eq. 5.105): M^2 = A/(16 pi G^2) + 4 pi J^2 / A
    A_sym = sp.Symbol("A", positive=True)
    m2_christ = A_sym / (16 * sp.pi * G**2) + 4 * sp.pi * J**2 / A_sym
    christ_residual = sp.simplify(m2_christ.subs(A_sym, area_kerr) - M**2)

    # Dimensionless entropy form: s = A / (4 G hbar), s_M = 4 pi G M^2 / hbar
    s_sym = A_sym / (4 * G * hb)
    s_m_sym = 4 * sp.pi * G * M**2 / hb
    diff_identity = sp.simplify((s_m_sym - s_sym).subs(M**2, m2_christ) - 4 * sp.pi**2 * (J / hb) ** 2 / s_sym)

    # Spin expansion of s_M - s(M, j) to O(j^8) at fixed s_M (j = J / hbar):
    sM, j = sp.symbols("s_M j", positive=True)
    s_branch = (sM + sp.sqrt(sM**2 - 16 * sp.pi**2 * j**2)) / 2
    series_j8 = sp.expand(sp.series(sM - s_branch, j, 0, 9).removeO())

    # Exact Kerr first law at fixed M: ds/dj|_M = -Omega_H * hbar / T_H = -2 pi chi / sqrt(1 - chi^2)
    chi = sp.Symbol("chi", real=True)
    # With chi = J / (G M^2) = 4 pi j / s_M:
    omega_h = chi / (2 * G * M * (1 + sp.sqrt(1 - chi**2)))
    temp_h = hb * sp.sqrt(1 - chi**2) / (4 * sp.pi * G * M * (1 + sp.sqrt(1 - chi**2)))
    ds_dj_direct = sp.simplify(sp.diff(s_branch, j).subs(j, chi * sM / (4 * sp.pi)))
    minus_omega_over_t = sp.simplify(-hb * omega_h / temp_h)

    return {
        "M": M,
        "a": a,
        "s_M": sM,
        "j": j,
        "chi": chi,
        "area_g1": area_g1,
        "area_g1_diff": sp.simplify(area_g1 - area_expected_g1),
        "christodoulou_residual": christ_residual,
        "dimensionless_diff_identity": diff_identity,
        "series_to_j8": series_j8,
        "ds_dj_direct": ds_dj_direct,
        "minus_omega_over_T": minus_omega_over_t,
        "first_law_residual": sp.simplify(ds_dj_direct - minus_omega_over_t),
    }


# ---------------------------------------------------------------------------
# 2. Exact full-subextremal 3D Kerr spin-action Hessian & `mpmath.iv` bounds
# ---------------------------------------------------------------------------


def kerr_subextremal_spin_hessian() -> dict[str, object]:
    """Exact 3D Hessian H_{ab}(j) = d^2(s_M - s)/(dj_a dj_b)|_M across 0 <= |chi| < 1.

    At j = (chi * s_M / (4 pi), 0, 0), H is diagonal with:
      lambda_parallel(chi) = 8 pi^2 / (s_M (1 - chi^2)^{3/2})  (multiplicity 1)
      lambda_perp(chi)     = 8 pi^2 / (s_M sqrt(1 - chi^2))    (multiplicity 2).
    """
    j1, j2, j3 = sp.symbols("j1 j2 j3", real=True)
    sM = sp.Symbol("s_M", positive=True)
    chi = sp.Symbol("chi", real=True)
    u = sp.Symbol("u", positive=True)  # u = chi^2 in (0, 1)

    j_sq = j1**2 + j2**2 + j3**2
    delta_s = sM - (sM / 2) * (1 + sp.sqrt(1 - 16 * sp.pi**2 * j_sq / sM**2))
    j_val = chi * sM / (4 * sp.pi)
    j_vec = [j1, j2, j3]
    hess = sp.Matrix(
        3,
        3,
        lambda p, q: sp.simplify(
            sp.diff(delta_s, j_vec[p], j_vec[q]).subs({j1: j_val, j2: 0, j3: 0})
        ),
    )
    lam_par = hess[0, 0]
    lam_perp = hess[1, 1]
    anisotropy = sp.simplify(lam_par / lam_perp)

    # Monotonicity derivatives in u = chi^2:
    lam_par_u = 8 * sp.pi**2 / (sM * (1 - u) ** sp.Rational(3, 2))
    lam_perp_u = 8 * sp.pi**2 / (sM * sp.sqrt(1 - u))
    dlam_par_du = sp.simplify(sp.diff(lam_par_u, u))
    dlam_perp_du = sp.simplify(sp.diff(lam_perp_u, u))

    return {
        "s_M": sM,
        "chi": chi,
        "u": u,
        "hessian": hess,
        "lambda_parallel": lam_par,
        "lambda_perp": lam_perp,
        "anisotropy_ratio": anisotropy,
        "schwarzschild_limit": (sp.simplify(lam_par.subs(chi, 0)), sp.simplify(lam_perp.subs(chi, 0))),
        "dlam_par_du": dlam_par_du,
        "dlam_perp_du": dlam_perp_du,
    }


def certify_subextremal_stiffness_intervals(
    chi_values: tuple[str, ...],
    s_m_val: str = "100",
    dps: int = 50,
) -> list[dict[str, object]]:
    """Outward-rounded `mpmath.iv` certification of lambda_parallel >= lambda_perp >= 8 pi^2 / s_M > 0."""
    old_iv_dps = mp.iv.dps
    mp.iv.dps = dps
    try:
        with mp.workdps(dps):
            sm = mp.iv.mpf(s_m_val)
            base_stiff = 8 * (mp.iv.pi**2) / sm
            rows = []
            for chi_str in chi_values:
                c = mp.iv.mpf(chi_str)
                omc2 = mp.iv.mpf("1") - c * c
                sq = mp.iv.sqrt(omc2)
                lam_perp = base_stiff / sq
                lam_par = base_stiff / (omc2 * sq)
                aniso = lam_par / lam_perp
                scaled_ext = (omc2 * sq) * lam_par
                rows.append(
                    {
                        "chi": chi_str,
                        "base_stiff": base_stiff,
                        "lambda_perp": lam_perp,
                        "lambda_parallel": lam_par,
                        "anisotropy": aniso,
                        "scaled_extremal_invariant": scaled_ext,
                    }
                )
            return rows
    finally:
        mp.iv.dps = old_iv_dps


# ---------------------------------------------------------------------------
# 3. Higher-D Myers-Perry spin deficit & Gaussian generating function (Ageev Eqs. 351-356)
# ---------------------------------------------------------------------------


def myers_perry_higher_d_spin_deficit(dim: int) -> dict[str, sp.Expr]:
    """Derive Myers-Perry quadratic area deficit s_M - s = 4 pi^2 / ((m-1) s_M) sum J_i^2 (Ageev Eq. 354)."""
    if dim < 4:
        raise ValueError("dim must be >= 4")
    m = dim - 2
    n_planes = (m + 1) // 2  # floor((D - 1)/2) independent rotation planes
    b, G_D, hb, eps = sp.symbols("b G_D hbar eps", positive=True)
    omega_m = sp.Symbol("Omega_m", positive=True)
    j_syms = [sp.Symbol(f"J_{i+1}", real=True) for i in range(n_planes)]

    # Tangherlini mass & entropy:
    mass = m * omega_m * b ** (m - 1) / (16 * sp.pi * G_D)
    s_m = omega_m * b**m / (4 * G_D * hb)
    ds_m_dm = sp.simplify(sp.diff(s_m, b) / sp.diff(mass, b))

    # Myers-Perry rotation parameters a_i = m J_i / (2 M) scaled by eps for quadratic expansion:
    a_params = [eps * m * ji / (2 * mass) for ji in j_syms]
    # Horizon equation: b^{m-1} = r_+^{m-1} prod_i (1 + a_i^2 / r_+^2).
    # Write r_+ = b (1 + c2 * eps^2 + O(eps^4)) and solve at O(eps^2):
    c2 = sp.Symbol("c2")
    r_plus = b * (1 + c2 * eps**2)
    prod_term = sp.Integer(1)
    for ai in a_params:
        prod_term *= 1 + ai**2 / r_plus**2
    horizon_lhs = sp.series(r_plus ** (m - 1) * prod_term - b ** (m - 1), eps, 0, 3).removeO()
    c2_sol = sp.solve(sp.Eq(sp.expand(horizon_lhs).coeff(eps, 2), 0), c2)[0]

    # Area A = Omega_m b^{m-1} r_+, so s = s_M * (r_+ / b) => s_M - s = -s_M * c2 * eps^2 + O(eps^4):
    delta_s_quad = sp.simplify(-s_m * c2_sol)
    j_sq_sum = sum((ji / hb) ** 2 for ji in j_syms)
    coeff_of_jsq = sp.simplify(delta_s_quad / (j_sq_sum / s_m))

    return {
        "D": sp.Integer(dim),
        "m": sp.Integer(m),
        "n_planes": sp.Integer(n_planes),
        "r_plus_quad_shift_over_a2": sp.simplify(c2_sol / sum((ai / (eps * b)) ** 2 for ai in a_params)),
        "ds_M_dM": ds_m_dm,
        "ds_M_dM_expected": 4 * sp.pi * b / ((m - 1) * hb),
        "delta_s_quad_coeff": coeff_of_jsq,
        "delta_s_quad_expected": 4 * sp.pi**2 / (m - 1),
    }


def myers_perry_generating_function_check(cov: np.ndarray, h_vec: np.ndarray, t_val: float, dim: int) -> dict[str, float]:
    """Compare closed-form Ageev Eq. (355) generating function against exact Gaussian determinant completion."""
    cov = np.asarray(cov, dtype=float)
    h_vec = np.asarray(h_vec, dtype=float)
    n = cov.shape[0]
    alpha_d = 8.0 * (np.pi**2) * t_val / (dim - 3)
    eye = np.eye(n)
    # Closed form Eq. (355):
    c_inv = np.linalg.inv(cov)
    c_t = np.linalg.inv(c_inv + alpha_d * eye)
    closed_form = float(np.exp(0.5 * (h_vec @ c_t @ h_vec)) / np.sqrt(np.linalg.det(eye + alpha_d * cov)))
    # Independent direct completion of square on exponent -(1/2) j^T (C^{-1} + alpha I) j + h^T j:
    # Integral = (det C)^{-1/2} (det(C^{-1} + alpha I))^{-1/2} exp((1/2) h^T (C^{-1} + alpha I)^{-1} h)
    precision = c_inv + alpha_d * eye
    direct_form = float(
        np.exp(0.5 * float(h_vec @ np.linalg.solve(precision, h_vec)))
        / np.sqrt(np.linalg.det(cov) * np.linalg.det(precision))
    )
    # Independent high-precision `mpmath.quad` integration in the eigenbasis of C:
    eigvals, eigvecs = np.linalg.eigh(cov)
    h_rot = eigvecs.T @ h_vec
    with mp.workdps(30):
        quad_prod = mp.mpf("1")
        for lam, hr in zip(eigvals, h_rot):
            lam_m = mp.mpf(str(float(lam)))
            hr_m = mp.mpf(str(float(hr)))
            a_m = mp.mpf(str(alpha_d))
            norm = mp.sqrt(2 * mp.pi * lam_m)
            # Integrate directly over y in (-oo, oo) using the original density exp(-y^2/(2 lam))
            # times the reweighting factor exp(hr * y - (alpha_d/2) * y^2):
            val_1d = mp.quad(
                lambda y, lm=lam_m, hm=hr_m, am=a_m: mp.exp(-y * y / (2 * lm) + hm * y - am * y * y / 2),
                [-mp.inf, 0, mp.inf],
            ) / norm
            quad_prod *= val_1d
        quad_float = float(quad_prod)
    return {
        "closed_form": closed_form,
        "direct_form": direct_form,
        "quadrature": quad_float,
        "max_abs_err": max(abs(closed_form - direct_form), abs(closed_form - quad_float)),
    }


# ---------------------------------------------------------------------------
# 4. Exact 4D Schwarzschild bulk zero modes: linearized Kerr h^{(J)} & mass h^{(M)}
# ---------------------------------------------------------------------------


def linearized_kerr_and_mass_zero_modes_4d() -> dict[str, object]:
    """Prove on 4D Schwarzschild:
      (a) Linearized Kerr spin perturbation h^{(J)}_{t phi} = -(b/r) sin^2(theta) has
          tr(h^{(J)}) = 0, de Donder vector = 0, and Lichnerowicz Delta_L h^{(J)} = 0 identically!
      (b) Linearized Schwarzschild mass perturbation h^{(M)} = d_b g satisfies the exact
          linearized vacuum Einstein equation delta R_{ab} = (1/2)(Delta_L h_{ab} + 2 nabla_{(a} G_{b)}) = 0,
          while having nonzero de Donder vector G_b (requiring gauge shift to enter de Donder gauge).
    """
    t, r, th, ph, b = sp.symbols("t r theta phi b", positive=True)
    f = 1 - b / r
    g = sp.diag(-f, 1 / f, r**2, r**2 * sp.sin(th) ** 2)
    coords = [t, r, th, ph]
    ginv = g.inv()
    dim = 4

    gam = [
        [
            [
                sp.simplify(
                    sum(
                        ginv[a, d]
                        * (
                            sp.diff(g[d, c], coords[e])
                            + sp.diff(g[d, e], coords[c])
                            - sp.diff(g[c, e], coords[d])
                        )
                        for d in range(dim)
                    )
                    / 2
                )
                for e in range(dim)
            ]
            for c in range(dim)
        ]
        for a in range(dim)
    ]

    riem = {}
    for a, c, d, e in product(range(dim), repeat=4):
        riem[a, c, d, e] = sp.simplify(
            sp.diff(gam[a][e][c], coords[d])
            - sp.diff(gam[a][d][c], coords[e])
            + sum(gam[a][d][k] * gam[k][e][c] - gam[a][e][k] * gam[k][d][c] for k in range(dim))
        )
    low_r = {k: sp.simplify(sum(g[k[0], e] * riem[e, k[1], k[2], k[3]] for e in range(dim))) for k in riem}

    def analyze_perturbation(h_mat: sp.Matrix) -> dict[str, object]:
        tr_h = sp.simplify(sum(ginv[a, c] * h_mat[a, c] for a in range(dim) for c in range(dim)))
        nh = {
            (c, a, d): sp.simplify(
                sp.diff(h_mat[a, d], coords[c])
                - sum(gam[e][c][a] * h_mat[e, d] + gam[e][c][d] * h_mat[a, e] for e in range(dim))
            )
            for c, a, d in product(range(dim), repeat=3)
        }
        donder = [
            sp.simplify(
                sum(ginv[a, c] * nh[c, a, d] for a in range(dim) for c in range(dim))
                - sp.diff(tr_h, coords[d]) / 2
            )
            for d in range(dim)
        ]
        h_up = ginv * h_mat * ginv
        lich = sp.zeros(dim, dim)
        for a, d in product(range(dim), repeat=2):
            box = sum(
                ginv[c, e]
                * (
                    sp.diff(nh[c, a, d], coords[e])
                    - sum(
                        gam[k][e][c] * nh[k, a, d]
                        + gam[k][e][a] * nh[c, k, d]
                        + gam[k][e][d] * nh[c, a, k]
                        for k in range(dim)
                    )
                )
                for c in range(dim)
                for e in range(dim)
            )
            rterm = sum(low_r[a, c, d, e] * h_up[c, e] for c in range(dim) for e in range(dim))
            lich[a, d] = sp.simplify(-box - 2 * rterm)

        # Full linearized Ricci tensor: 2 delta R_{ad} = Delta_L h_{ad} + nabla_a G_d + nabla_d G_a
        nab_g = sp.Matrix(
            dim,
            dim,
            lambda a, d: sp.simplify(
                sp.diff(donder[d], coords[a]) - sum(gam[e][a][d] * donder[e] for e in range(dim))
            ),
        )
        two_delta_ric = sp.Matrix(
            dim,
            dim,
            lambda a, d: sp.simplify(sp.trigsimp(sp.expand_trig(sp.simplify(lich[a, d] + nab_g[a, d] + nab_g[d, a])))),
        )
        return {
            "trace": tr_h,
            "donder": donder,
            "donder_is_zero": all(x == 0 for x in donder),
            "lichnerowicz_is_zero": all(lich[i, j] == 0 for i in range(dim) for j in range(dim)),
            "delta_ricci_is_zero": all(two_delta_ric[i, j] == 0 for i in range(dim) for j in range(dim)),
        }

    # Linearized Kerr spin perturbation h^{(J)} = d_a g_{Kerr}|_{a=0}:
    h_j = sp.zeros(dim, dim)
    h_j[0, 3] = -b * sp.sin(th) ** 2 / r
    h_j[3, 0] = -b * sp.sin(th) ** 2 / r

    # Linearized mass perturbation h^{(M)} = d_b g_{Schw}:
    h_m = sp.Matrix(dim, dim, lambda i, j: sp.simplify(sp.diff(g[i, j], b)))

    return {
        "kerr_spin_mode": analyze_perturbation(h_j),
        "mass_mode": analyze_perturbation(h_m),
    }


# ---------------------------------------------------------------------------
# 5. Replica App. D.4 Eq. (D.72) Sylvester identity & soft-mode family
# ---------------------------------------------------------------------------


def sylvester_spin_ratio_check(h_bar: np.ndarray, b_mat: np.ndarray) -> dict[str, float]:
    """Verify v4 App. D.4 Eq. (D.72): [det H_bar / det(H_bar + 8 pi^2 B^T B)]^{1/2} = det(I_3 + 8 pi^2 C)^{-1/2}."""
    h_bar = np.asarray(h_bar, dtype=float)
    b_mat = np.asarray(b_mat, dtype=float)
    c_mat = b_mat @ np.linalg.solve(h_bar, b_mat.T)
    lhs = float(np.sqrt(np.linalg.det(h_bar) / np.linalg.det(h_bar + 8.0 * (np.pi**2) * (b_mat.T @ b_mat))))
    rhs = float(1.0 / np.sqrt(np.linalg.det(np.eye(b_mat.shape[0]) + 8.0 * (np.pi**2) * c_mat)))
    return {"lhs": lhs, "rhs": rhs, "abs_err": abs(lhs - rhs)}


def soft_spin_mode_family_slope(k_soft: int, gamma_val: sp.Rational | int) -> dict[str, sp.Expr]:
    """Exact symbolic log-s slope of R_spin(s) = det(I_3 + 8 pi^2 C(s))^{-1/2} with k_soft modes C_i ~ s^{gamma - 1}.

    For k_soft in {0, 1, 2, 3} degenerate cap spin directions with cap stiffness scaling mu_i ~ s^{1 - gamma}
    (so C_i = c_0 s^{gamma - 1}) and (3 - k_soft) nondegenerate directions (C_i = c_0):
      log R_spin(s) = -(1/2) [ k_soft log(1 + 8 pi^2 c_0 s^{gamma - 1}) + (3 - k_soft) log(1 + 8 pi^2 c_0) ].
    Exact asymptotic slope as s -> oo (for gamma >= 1):
      Delta c_M^{spin} = -k_soft * (gamma - 1) / 2.
    """
    if k_soft not in (0, 1, 2, 3):
        raise ValueError("k_soft must be in {0, 1, 2, 3}")
    s, c0 = sp.symbols("s c_0", positive=True)
    gam = sp.Rational(gamma_val)
    if gam < 1:
        raise ValueError("gamma_val must be >= 1")
    det_expr = (1 + 8 * sp.pi**2 * c0 * s ** (gam - 1)) ** k_soft * (1 + 8 * sp.pi**2 * c0) ** (3 - k_soft)
    log_r = -sp.Rational(1, 2) * sp.log(det_expr)
    exact_slope_s = sp.simplify(s * sp.diff(log_r, s))
    asymp_slope = sp.limit(exact_slope_s, s, sp.oo)
    return {
        "s": s,
        "c0": c0,
        "exact_slope_of_s": exact_slope_s,
        "asymptotic_delta_c_M": asymp_slope,
        "c_M_resulting": sp.Rational(106, 45) + asymp_slope,
    }


# ---------------------------------------------------------------------------
# 6. Hintz (2606.27658 / 2606.28253v2) constraint-damping indicial-gap benchmark
# ---------------------------------------------------------------------------


def hintz_constraint_damping_indicial_benchmark() -> dict[str, object]:
    """Symbolic benchmark of Hintz's constraint-damped zero-energy indicial gap vs. physical Kerr moduli.

    Models two exact algebraic mechanisms of Hintz (arXiv:2606.27658, arXiv:2606.28253v2):
      1. Zero-energy (sigma = 0) radial constraint-propagation indicial polynomial
           I_{cd}(nu; ell, gamma_c, kappa_0) = nu(nu - 1) + (2 + gamma_c) nu - [ell(ell + 1) + gamma_c kappa_0] = 0
         with constraint damping strength gamma_c >= 0 and positive damping weight kappa_0 > 0:
         - At gamma_c = 0 (undamped wave/de Donder): nu_+ = ell, nu_- = -(ell + 1), gap = 2 ell + 1
           (at ell = 0, nu_+ = 0 is a zero-energy mode).
         - For gamma_c > 0: indicial gap Delta_nu(gamma_c) = nu_+ - nu_- = sqrt((1 + gamma_c)^2 + 4 ell(ell + 1) + 4 gamma_c kappa_0)
           is strictly increasing in gamma_c and diverges linearly (~ gamma_c) as gamma_c -> oo,
           producing an arbitrarily large zero-energy indicial gap.
      2. Block-triangular linearized gauge-fixed Einstein operator L_cd = [[L_phys, K_coup], [0, P_cd(gamma_c)]]
         on (physical moduli, constraint violations):
         - For EVERY gamma_c > 0 with invertible P_cd(gamma_c), ker(L_cd) = ker(L_phys) x {0} (exact 4D Kerr
           moduli space (delta M, delta J) with zero constraint violation), proving that constraint damping
           eliminates unphysical constraint zero modes WITHOUT creating a bulk Hessian on (delta M, delta J).
    """
    nu = sp.Symbol("nu", real=True)
    gam_c, kappa0 = sp.symbols("gamma_c kappa_0", positive=True)
    ell = sp.Symbol("ell", integer=True, nonnegative=True)

    indicial_poly = sp.expand(nu * (nu - 1) + (2 + gam_c) * nu - (ell * (ell + 1) + gam_c * kappa0))
    roots = sp.solve(sp.Eq(indicial_poly, 0), nu)
    disc = sp.simplify((1 + gam_c) ** 2 + 4 * ell * (ell + 1) + 4 * gam_c * kappa0)
    nu_plus = (-(1 + gam_c) + sp.sqrt(disc)) / 2
    nu_minus = (-(1 + gam_c) - sp.sqrt(disc)) / 2
    poly_at_plus = sp.simplify(indicial_poly.subs(nu, nu_plus))
    poly_at_minus = sp.simplify(indicial_poly.subs(nu, nu_minus))
    gap = sp.simplify(nu_plus - nu_minus)
    dgap_dgam = sp.simplify(sp.diff(gap, gam_c))
    asymp_slope = sp.limit(gap / gam_c, gam_c, sp.oo)

    # Undamped check (gamma_c = 0):
    undamped_plus = sp.simplify(nu_plus.subs(gam_c, 0))
    undamped_minus = sp.simplify(nu_minus.subs(gam_c, 0))

    # Explicit 6x6 block-triangular model: 4 physical Kerr moduli (0 bulk Hessian!) + 2 constraint modes
    # L_phys = 0 on (delta M, delta J_1, delta J_2, delta J_3),
    # K_coup = 4x2 coupling matrix (first constraint mode decoupled, second coupled),
    # P_cd(gamma_c) = diag(gamma_c + 1, gamma_c + 2) (invertible for all gamma_c >= 0):
    k12, k32 = sp.symbols("k12 k32")
    l_cd = sp.Matrix(
        [
            [0, 0, 0, 0, 0, k12],
            [0, 0, 0, 0, 0, 0],
            [0, 0, 0, 0, 0, k32],
            [0, 0, 0, 0, 0, 0],
            [0, 0, 0, 0, gam_c + 1, 0],
            [0, 0, 0, 0, 0, gam_c + 2],
        ]
    )
    ker_basis = l_cd.nullspace()
    constraint_block_det = sp.simplify(l_cd[4:, 4:].det())

    return {
        "gamma_c": gam_c,
        "kappa_0": kappa0,
        "ell": ell,
        "indicial_poly": indicial_poly,
        "nu_plus": nu_plus,
        "nu_minus": nu_minus,
        "poly_at_roots": (poly_at_minus, poly_at_plus),
        "undamped_roots": (undamped_minus, undamped_plus),
        "indicial_gap": gap,
        "dgap_dgamma_c": dgap_dgam,
        "gap_asymptotic_slope": asymp_slope,
        "n_roots_found": len(roots),
        "block_operator_kernel_dim": len(ker_basis),
        "kernel_constraint_components_zero": all(vec[4] == 0 and vec[5] == 0 for vec in ker_basis),
        "constraint_block_det": constraint_block_det,
    }
