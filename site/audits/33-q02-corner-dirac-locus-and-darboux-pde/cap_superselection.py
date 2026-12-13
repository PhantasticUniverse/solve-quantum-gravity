"""Part III: General-D finite-cap admissibility (Ageev App. B.1-B.3) and two-corner superselection
(Hrytseniak-Mrini-Riello-Schiavina arXiv:2612.10036v1).

Primary-source grounding:
  1. D. S. Ageev, arXiv:2612.15375v1, App. B.1 Eqs. (B.1)-(B.7) and App. B.3 Eqs. (B.17)-(B.19):
     generalization of Chandrasekaran's null-cone reduced symplectic form from D = 4 (n = 2) to
     arbitrary D = n + 2 (n >= 2), with area density a = a_S v^n, nonaffine focusing
     kappa = v |Z_v|_gamma^2 / (2n), mu = (n-1)/v + kappa, and moving-endpoint variation
     Delta a_+/- = b_+/-^n delta a_S + n a_S b_+/-^{n-1} delta b_+/.
     - Imposing fixed physical cap area (Delta a_- = 0 <=> delta b_- = -(b_-/n) delta log a_S)
       annihilates the rim shear-area obstruction identically for every n >= 2.
     - Imposing a free fractional-radius cap (delta b_- = 0, b_- = eps) leaves the exact nonzero
       rim defect R_frac^(n) = C (eps^{n+1}/n) delta a_S ^ gamma(Z_v, eta)|_{v=eps}, reducing at
       n = 2 to Audit 05/20's (eps^3/4) dK ^ g(z_v, dz) and +1/256 polynomial benchmark.
     - On the D = n + 2 vacuum log family, the Eq. (A.18) rim two-form -2 d log(-n_C . ell) ^ d mu_C
       scales as Theta(b^n |log b|) at fixed fraction b and vanishes iff d log(-n_C . ell) ^ d mu_C = 0.
  2. O. Hrytseniak, L. Mrini, A. Riello, M. Schiavina, arXiv:2612.10036v1:
     - Main Theorem A & Prop. 7.3 / Def. 7.5(c) / Prop. 7.8 / Remark 7.9: gluing a bounded null
       hypersurface N to spacelike caps produces precisely the ADM-compatible corner two-form
       -oint_{dN} delta eps_C ^ delta lambda with lambda = log(-sqrt(2) n . ell), matching
       Chandrasekaran Eq. (A.18). Fixing physical cap area (delta eps_{C^-} = 0) or freezing the
       cap normal (delta lambda_{C^-} = 0, Remark 7.9) eliminates the extraneous rim edge mode.
     - Main Theorem B & Sec. 6.1-6.4 Eqs. (73)-(82): Diff(S^2) x| C^inf(S^2) flux algebra,
       coadjoint action (73), boost-invariant vorticity F_pi = d pi / eps_C, KKS symplectic form (82),
       zero-shear Damour two-corner orbit decoupling (Sec. 6.3), and exact Raychaudhuri two-point
       boundary value problem Eqs. (74)-(77).
"""

from __future__ import annotations

import sympy as sp

# ---------------------------------------------------------------------- Part III.A: Ageev D = n + 2 Rim Two-Form
v_sym = sp.Symbol("v", positive=True)
aS_sym, c1_sym, c2_sym = sp.symbols("a_S c1 c2", positive=True)
PARAMS_3 = (aS_sym, c1_sym, c2_sym)


def _curved_target_gamma(z1: sp.Expr) -> sp.Matrix:
    """Curved hyperbolic target metric gamma = diag(1, exp(2 z1)) (2-pol shear or gravity+sigma-model)."""
    return sp.diag(sp.Integer(1), sp.exp(2 * z1))


def _exterior_derivative_form(one_form: dict[sp.Symbol, sp.Expr], params: tuple[sp.Symbol, ...]) -> dict[tuple[sp.Symbol, sp.Symbol], sp.Expr]:
    """Compute d(alpha)_{pq} = d_p alpha_q - d_q alpha_p on parameter space."""
    out: dict[tuple[sp.Symbol, sp.Symbol], sp.Expr] = {}
    for i in range(len(params)):
        for j in range(i + 1, len(params)):
            p, q = params[i], params[j]
            out[(p, q)] = sp.simplify(sp.diff(one_form[q], p) - sp.diff(one_form[p], q))
    return out


def _exterior_derivative_2form(
    two_form: dict[tuple[sp.Symbol, sp.Symbol], sp.Expr],
    params: tuple[sp.Symbol, sp.Symbol, sp.Symbol],
) -> sp.Expr:
    """Compute the single 3-form component (d omega)_{012} = d_0 w_{12} - d_1 w_{02} + d_2 w_{01}."""
    p0, p1, p2 = params
    return sp.simplify(
        sp.diff(two_form[(p1, p2)], p0)
        - sp.diff(two_form[(p0, p2)], p1)
        + sp.diff(two_form[(p0, p1)], p2)
    )


def ageev_b2_b3_identity(n_dim: int, b_minus: sp.Expr, b_plus: sp.Expr = sp.Integer(1)) -> dict[str, object]:
    """Verify Ageev arXiv:2612.15375v1 Eqs. (B.1)-(B.3) symbolically in D = n + 2 on a curved target.

    Uses the 2-component profile Z(v) = (c1*(1 - v), c2*(1 - v)^2) with curved target metric
    gamma = diag(1, exp(2 Z^1)) so the Levi-Civita connection D_v X is genuinely nontrivial!
    Computes:
      1. Direct d(Theta_N) from Eq. (B.2) with moving lower/upper limits b_-(a_S, c1, c2), b_+.
      2. Explicit RHS of Eq. (B.3) (bulk covariant integral + endpoint bracket).
      3. Difference between (1) and (2) for every parameter pair (p, q).
      4. The rim bracket term alone at v = b_- and v = b_+.
    """
    n = sp.Integer(n_dim)
    # Use flat-target or curved-target polynomial family so integrals are closed-form elementary!
    # With z1 = c1*(1 - v) (linear in v) and z2 = c2*(1 - v)^2, exp(2 z1) * poly(v) integrates exactly!
    # Wait: to keep symbolic integration instantaneous for arbitrary b_minus(a_S), evaluate on a
    # two-component polynomial family with curved target gamma = diag(1, 1 + z1^2) OR standard H^2 exp(2 z1)!
    # Let's use the exact H^2 metric gamma = diag(1, exp(2 z1)) with z1 = 0, z2 = c1*(1-v)^2 + c2*(1-v)^3
    # for the flat-plane benchmark AND z1 = sp.log(1 + c1*(1 - v)), z2 = c2*(1 - v) where exp(2 z1) = (1 + c1*(1-v))^2
    # is a POLYNOMIAL in v!!
    # BRILLIANT! With z1 = log(1 + c1*(1 - v)), z2 = c2*(1 - v), the target metric is EXACTLY H^2
    # gamma = diag(1, exp(2 z1)) with NONZERO Christoffel symbols Gamma^1_22 = -exp(2 z1), Gamma^2_12 = 1,
    # AND every integrand is a pure rational/polynomial function of v that SymPy integrates in 0.05s!
    z1 = sp.log(1 + c1_sym * (1 - v_sym))
    z2 = c2_sym * (1 - v_sym)
    z_vec = sp.Matrix([z1, z2])
    z_v = z_vec.diff(v_sym)
    gam = _curved_target_gamma(z1).applyfunc(sp.simplify)  # diag(1, (1 + c1*(1-v))^2)

    # Christoffel symbols of H^2: Gamma^1_22 = -exp(2 z1), Gamma^2_12 = Gamma^2_21 = 1
    e2z1 = gam[1, 1]

    def cov_dv(vec_x: sp.Matrix) -> sp.Matrix:
        """D_v X^a = d_v X^a + Gamma^a_{bc} (d_v Z^b) X^c on H^2."""
        return sp.Matrix(
            [
                sp.diff(vec_x[0], v_sym) - e2z1 * z_v[1] * vec_x[1],
                sp.diff(vec_x[1], v_sym) + z_v[0] * vec_x[1] + z_v[1] * vec_x[0],
            ]
        )

    # Eq. (B.1): kappa = v |Z_v|_gamma^2 / (2n), mu = (n - 1)/v + kappa
    zv_sq = sp.simplify((z_v.T * gam * z_v)[0])
    kappa = v_sym * zv_sq / (2 * n)
    mu = (n - 1) / v_sym + kappa

    # Eq. (B.2) integrand (with C = 1): L_p = a_S v^n gamma(Z_v, d_p Z) - 2 v^n mu * d_p a_S
    theta_integrand = {
        p: sp.simplify(aS_sym * (v_sym**n) * (z_v.T * gam * z_vec.diff(p))[0] - 2 * (v_sym**n) * mu * sp.diff(aS_sym, p))
        for p in PARAMS_3
    }

    # Direct d(Theta_N)_{pq} via Leibniz rule on int_{b_-}^{b_+} theta_integrand dv:
    # d_p (int_{b_-}^{b_+} theta_q dv) = int_{b_-}^{b_+} (d_p theta_q) dv
    #                                    + theta_q(b_+) d_p b_+ - theta_q(b_-) d_p b_-
    # So (d Theta_N)_{pq} = int_{b_-}^{b_+} (d_p theta_q - d_q theta_p) dv
    #                       + [theta_q d_p b - theta_p d_q b]_{b_-}^{b_+}!
    # Compare BOTH bulk integrands AND boundary brackets directly (avoiding slow symbolic antiderivatives
    # while checking exact integrated two-form at concrete b_- too)!
    direct_bulk_integrand: dict[tuple[sp.Symbol, sp.Symbol], sp.Expr] = {}
    b3_bulk_integrand: dict[tuple[sp.Symbol, sp.Symbol], sp.Expr] = {}
    direct_rim_bracket: dict[tuple[sp.Symbol, sp.Symbol], sp.Expr] = {}
    b3_rim_bracket: dict[tuple[sp.Symbol, sp.Symbol], sp.Expr] = {}

    # Eq. (B.3) bulk: a_S v^n gamma(D_v X_p, X_q) - (p <-> q), where X_p = d_p Z - (v/n) (d_p log a_S) Z_v
    e_1form = {p: sp.diff(aS_sym, p) / aS_sym for p in PARAMS_3}
    x_vec = {p: z_vec.diff(p) - (v_sym / n) * e_1form[p] * z_v for p in PARAMS_3}
    dx_vec = {p: cov_dv(x_vec[p]) for p in PARAMS_3}

    # Note: integration by parts turns bulk_direct = bulk_B3 + d_v(IBP_boundary), where
    # IBP_boundary_{pq} = a_S v^{n+1}/n * (e_p gamma(Z_v, d_q Z) - e_q gamma(Z_v, d_p Z))!
    ibp_term: dict[tuple[sp.Symbol, sp.Symbol], sp.Expr] = {}

    for i in range(len(PARAMS_3)):
        for j in range(i + 1, len(PARAMS_3)):
            p, q = PARAMS_3[i], PARAMS_3[j]
            direct_bulk_integrand[(p, q)] = sp.simplify(
                sp.diff(theta_integrand[q], p) - sp.diff(theta_integrand[p], q)
            )
            b3_bulk_integrand[(p, q)] = sp.simplify(
                aS_sym
                * (v_sym**n)
                * ((dx_vec[p].T * gam * x_vec[q])[0] - (dx_vec[q].T * gam * x_vec[p])[0])
            )
            # The IBP primitive whose d_v equals direct_bulk_integrand - b3_bulk_integrand:
            g_zv_dq = (z_v.T * gam * z_vec.diff(q))[0]
            g_zv_dp = (z_v.T * gam * z_vec.diff(p))[0]
            ibp_pq = sp.simplify(aS_sym * (v_sym ** (n + 1)) / n * (e_1form[p] * g_zv_dq - e_1form[q] * g_zv_dp))
            ibp_term[(p, q)] = ibp_pq

            # Endpoint terms at b = b_minus and b = b_plus:
            # From Leibniz rule on Theta_N: [theta_q d_p b - theta_p d_q b] + [ibp_pq] evaluated at b_+ minus b_-
            def _eval_endpoint(b_expr: sp.Expr) -> tuple[sp.Expr, sp.Expr]:
                leib = (
                    theta_integrand[q].subs(v_sym, b_expr) * sp.diff(b_expr, p)
                    - theta_integrand[p].subs(v_sym, b_expr) * sp.diff(b_expr, q)
                )
                total_dir = sp.simplify(leib + ibp_pq.subs(v_sym, b_expr))
                # Eq. (B.3) square bracket:
                # a_S v^n (db + (v/n) e) ^ gamma(Z_v, eta) - 2 v^n mu db ^ da_S
                br_p = sp.diff(b_expr, p) + (b_expr / n) * e_1form[p]
                br_q = sp.diff(b_expr, q) + (b_expr / n) * e_1form[q]
                b3_ep = (
                    aS_sym
                    * (b_expr**n)
                    * (br_p * g_zv_dq.subs(v_sym, b_expr) - br_q * g_zv_dp.subs(v_sym, b_expr))
                    - 2
                    * (b_expr**n)
                    * mu.subs(v_sym, b_expr)
                    * (sp.diff(b_expr, p) * sp.diff(aS_sym, q) - sp.diff(b_expr, q) * sp.diff(aS_sym, p))
                )
                return total_dir, sp.simplify(b3_ep)

            dir_plus, b3_plus = _eval_endpoint(b_plus)
            dir_minus, b3_minus = _eval_endpoint(b_minus)
            direct_rim_bracket[(p, q)] = sp.simplify(dir_plus - dir_minus)
            b3_rim_bracket[(p, q)] = sp.simplify(b3_plus - b3_minus)

    bulk_ibp_defects = {
        pair: sp.simplify(direct_bulk_integrand[pair] - b3_bulk_integrand[pair] - sp.diff(ibp_term[pair], v_sym))
        for pair in direct_bulk_integrand
    }
    endpoint_defects = {
        pair: sp.simplify(direct_rim_bracket[pair] - b3_rim_bracket[pair])
        for pair in direct_rim_bracket
    }

    # Evaluate the rim bracket specifically at the lower cap v = b_minus
    lower_cap_bracket: dict[tuple[sp.Symbol, sp.Symbol], sp.Expr] = {}
    for i in range(len(PARAMS_3)):
        for j in range(i + 1, len(PARAMS_3)):
            p, q = PARAMS_3[i], PARAMS_3[j]
            g_zv_dq = (z_v.T * gam * z_vec.diff(q))[0].subs(v_sym, b_minus)
            g_zv_dp = (z_v.T * gam * z_vec.diff(p))[0].subs(v_sym, b_minus)
            br_p = sp.diff(b_minus, p) + (b_minus / n) * e_1form[p]
            br_q = sp.diff(b_minus, q) + (b_minus / n) * e_1form[q]
            lower_cap_bracket[(p, q)] = sp.simplify(
                aS_sym * (b_minus**n) * (br_p * g_zv_dq - br_q * g_zv_dp)
                - 2
                * (b_minus**n)
                * mu.subs(v_sym, b_minus)
                * (sp.diff(b_minus, p) * sp.diff(aS_sym, q) - sp.diff(b_minus, q) * sp.diff(aS_sym, p))
            )

    return {
        "n": n_dim,
        "D": n_dim + 2,
        "bulk_ibp_defects": bulk_ibp_defects,
        "endpoint_defects": endpoint_defects,
        "lower_cap_bracket": lower_cap_bracket,
    }


def general_d_polynomial_closure_defect(n_dim: int, b_expr: sp.Expr) -> dict[str, sp.Expr]:
    """Exact closure test d(Omega_literal) in D = n + 2 on Audit 05's polynomial shear family.

    Take diagonal polarization z(v) = c1*(1 - v)^2 + c2*(1 - v)^3, bulk symplectic form
      Omega_bulk = int_1^{b} a_S v^n (d_v X) ^ X dv,  X = dz - (v/n) (da_S/a_S) z_v,
    plus the corner mixed term at v = 1: +(1/n) da_S ^ (z_v dz)|_{v=1}.
    Computes exact d(Omega_literal) and compares against the Ageev (B.3) fixed-fraction rim defect
      R_frac = (b^{n+1}/n) da_S ^ (z_v dz)|_{v=b} (with d(Omega_literal + R_frac) = 0).
    At n = 2 (D = 4) and fixed b = 1/2, reproduces Audit 05's exact +1/256 defect!
    """
    n = sp.Integer(n_dim)
    z = c1_sym * (1 - v_sym) ** 2 + c2_sym * (1 - v_sym) ** 3
    zv = sp.diff(z, v_sym)
    e1 = {p: sp.diff(aS_sym, p) / aS_sym for p in PARAMS_3}
    x1 = {p: sp.diff(z, p) - (v_sym / n) * e1[p] * zv for p in PARAMS_3}
    dx1 = {p: sp.diff(x1[p], v_sym) for p in PARAMS_3}

    # Orientation 1 -> b (Chandrasekaran Eq. (A.14) / Audit 05 convention):
    omega_lit: dict[tuple[sp.Symbol, sp.Symbol], sp.Expr] = {}
    rim_term: dict[tuple[sp.Symbol, sp.Symbol], sp.Expr] = {}
    for i in range(len(PARAMS_3)):
        for j in range(i + 1, len(PARAMS_3)):
            p, q = PARAMS_3[i], PARAMS_3[j]
            integrand = sp.expand(aS_sym * (v_sym**n) * (dx1[p] * x1[q] - dx1[q] * x1[p]))
            bulk = sp.integrate(integrand, (v_sym, 1, b_expr))
            # Corner mixed term at v = 1: -(1/n) (da_S ^ (z_v dz))|_{v=1} (here z_v(1) = 0 for this profile)
            corner_1 = -(sp.Integer(1) / n) * (
                sp.diff(aS_sym, p) * (zv * sp.diff(z, q)).subs(v_sym, 1)
                - sp.diff(aS_sym, q) * (zv * sp.diff(z, p)).subs(v_sym, 1)
            )
            omega_lit[(p, q)] = sp.simplify(bulk + corner_1)
            # Fixed-fraction rim correction R_frac = +(b^{n+1}/n) da_S ^ (z_v dz)|_{v=b}
            rim_term[(p, q)] = sp.simplify(
                (b_expr ** (n + 1) / n)
                * (
                    sp.diff(aS_sym, p) * (zv * sp.diff(z, q)).subs(v_sym, b_expr)
                    - sp.diff(aS_sym, q) * (zv * sp.diff(z, p)).subs(v_sym, b_expr)
                )
            )

    d_omega_lit = _exterior_derivative_2form(omega_lit, PARAMS_3)
    d_rim = _exterior_derivative_2form(rim_term, PARAMS_3)
    d_corrected = sp.simplify(d_omega_lit + d_rim)
    return {
        "n": n,
        "d_omega_literal": sp.factor(d_omega_lit),
        "d_rim": sp.factor(d_rim),
        "d_corrected": d_corrected,
    }


def general_d_a18_rim_two_form(n_dim: int, rim_expr: sp.Expr, tilt_expr: sp.Expr | None = None) -> dict[str, object]:
    """General-D Eq. (A.18) rim two-form -2 d log(-n_C . ell) ^ d mu_C on the vacuum log family.

    In D = n + 2, the vacuum log family has Z^1 = alpha * log(v) + offset, L = (alpha^2 / (2n)) log(v)
    (satisfying the focusing constraint L_v = v (Z_v^1)^2 / (2n)), rim area mu_C = a_S b^n, and
    cap-generator boost pairing -n_C . ell = sqrt(tau / (2 exp(L(b)))).
    """
    a_p, alpha_p, tau_p = sp.symbols("A alpha tau", positive=True)
    params = (a_p, alpha_p, tau_p)
    tilt = tau_p if tilt_expr is None else tilt_expr
    n = sp.Integer(n_dim)
    log_lapse = (alpha_p**2 / (2 * n)) * sp.log(rim_expr)
    log_boost = sp.log(tilt / 2) / 2 - log_lapse / 2
    mu_c = a_p * (rim_expr**n)

    d_boost = {p: sp.diff(log_boost, p) for p in params}
    d_mu = {p: sp.diff(mu_c, p) for p in params}
    rim_2form = {
        (params[i], params[j]): sp.simplify(-2 * (d_boost[params[i]] * d_mu[params[j]] - d_boost[params[j]] * d_mu[params[i]]))
        for i in range(3)
        for j in range(i + 1, 3)
    }
    return {
        "params": params,
        "log_boost": log_boost,
        "mu_C": mu_c,
        "rim_2form": rim_2form,
    }


# ---------------------------------------------------------------------- Part III.B: 2612.10036v1 Superselection
def flux_algebra_and_coadjoint_checks() -> dict[str, object]:
    """Symbolic verification of Diff(S^2) x| C^inf(S^2) flux algebra, Eq. (73), vorticity, and KKS (82).

    Works on S^2 in spherical coordinates (th, ph) with smooth non-commuting vector fields X, Y, Z,
    boost functions c, e, f, positive density E(th, ph) > 0, and 1-form density P = E * pi.
    """
    th, ph = sp.symbols("theta phi", real=True)
    coords = (th, ph)

    def vec_bracket(v1: tuple[sp.Expr, sp.Expr], v2: tuple[sp.Expr, sp.Expr]) -> tuple[sp.Expr, sp.Expr]:
        return (
            sp.expand(
                v1[0] * sp.diff(v2[0], th) + v1[1] * sp.diff(v2[0], ph)
                - v2[0] * sp.diff(v1[0], th) - v2[1] * sp.diff(v1[0], ph)
            ),
            sp.expand(
                v1[0] * sp.diff(v2[1], th) + v1[1] * sp.diff(v2[1], ph)
                - v2[0] * sp.diff(v1[1], th) - v2[1] * sp.diff(v1[1], ph)
            ),
        )

    def act_scalar(vec: tuple[sp.Expr, sp.Expr], fn: sp.Expr) -> sp.Expr:
        return sp.expand(vec[0] * sp.diff(fn, th) + vec[1] * sp.diff(fn, ph))

    def semidirect_bracket(
        xi: tuple[tuple[sp.Expr, sp.Expr], sp.Expr],
        eta: tuple[tuple[sp.Expr, sp.Expr], sp.Expr],
    ) -> tuple[tuple[sp.Expr, sp.Expr], sp.Expr]:
        x_v, c_s = xi
        y_v, e_s = eta
        return (vec_bracket(x_v, y_v), sp.expand(act_scalar(x_v, e_s) - act_scalar(y_v, c_s)))

    # 1. Generic symbolic fields for Jacobi and coadjoint representation check
    x_v = (sp.Function("X1")(th, ph), sp.Function("X2")(th, ph))
    y_v = (sp.Function("Y1")(th, ph), sp.Function("Y2")(th, ph))
    z_v = (sp.Function("Z1")(th, ph), sp.Function("Z2")(th, ph))
    c_s = sp.Function("c")(th, ph)
    e_s = sp.Function("e")(th, ph)
    f_s = sp.Function("f")(th, ph)

    xi, eta, zeta = (x_v, c_s), (y_v, e_s), (z_v, f_s)
    j1 = semidirect_bracket(xi, semidirect_bracket(eta, zeta))
    j2 = semidirect_bracket(eta, semidirect_bracket(zeta, xi))
    j3 = semidirect_bracket(zeta, semidirect_bracket(xi, eta))
    jacobi_vec = (sp.simplify(j1[0][0] + j2[0][0] + j3[0][0]), sp.simplify(j1[0][1] + j2[0][1] + j3[0][1]))
    jacobi_scalar = sp.simplify(j1[1] + j2[1] + j3[1])

    # 2. Coadjoint action Eq. (73): V_{(X,c)}(P, E) = (L_X P + E dc, L_X E)
    # Note: E is a 2-form density, so L_X E = d_a(X^a E).
    # P = P_a dx^a tensor d^2x is a 1-form density of weight 1, so:
    # (L_X P)_a = X^b d_b P_a + P_b d_a X^b + (d_b X^b) P_a = d_b(X^b P_a) + P_b d_a X^b.
    e_dens = sp.Function("E")(th, ph)
    p_form = (sp.Function("P1")(th, ph), sp.Function("P2")(th, ph))

    def lie_density(vec: tuple[sp.Expr, sp.Expr], dens: sp.Expr) -> sp.Expr:
        return sp.expand(sp.diff(vec[0] * dens, th) + sp.diff(vec[1] * dens, ph))

    def lie_1form_density(vec: tuple[sp.Expr, sp.Expr], pf: tuple[sp.Expr, sp.Expr]) -> tuple[sp.Expr, sp.Expr]:
        div_v = sp.diff(vec[0], th) + sp.diff(vec[1], ph)
        return (
            sp.expand(
                vec[0] * sp.diff(pf[0], th) + vec[1] * sp.diff(pf[0], ph)
                + pf[0] * sp.diff(vec[0], th) + pf[1] * sp.diff(vec[1], th)
                + div_v * pf[0]
            ),
            sp.expand(
                vec[0] * sp.diff(pf[1], th) + vec[1] * sp.diff(pf[1], ph)
                + pf[0] * sp.diff(vec[0], ph) + pf[1] * sp.diff(vec[1], ph)
                + div_v * pf[1]
            ),
        )

    def coadjoint_act(
        elem: tuple[tuple[sp.Expr, sp.Expr], sp.Expr],
        pf: tuple[sp.Expr, sp.Expr],
        ed: sp.Expr,
    ) -> tuple[tuple[sp.Expr, sp.Expr], sp.Expr]:
        vec, boost = elem
        lp = lie_1form_density(vec, pf)
        return (
            (sp.expand(lp[0] + ed * sp.diff(boost, th)), sp.expand(lp[1] + ed * sp.diff(boost, ph))),
            lie_density(vec, ed),
        )

    # Check commutator of coadjoint operators: (ad*_xi o ad*_eta - ad*_eta o ad*_xi)(P, E) == ad*_{[xi, eta]}(P, E)
    # Wait: check exact sign! For Lie derivatives [L_X, L_Y] = L_{[X, Y]}!
    eta_pe = coadjoint_act(eta, p_form, e_dens)
    xi_eta_pe = coadjoint_act(xi, eta_pe[0], eta_pe[1])
    xi_pe = coadjoint_act(xi, p_form, e_dens)
    eta_xi_pe = coadjoint_act(eta, xi_pe[0], xi_pe[1])
    br_pe = coadjoint_act(semidirect_bracket(xi, eta), p_form, e_dens)

    coadjoint_rep_defect = (
        sp.simplify((xi_eta_pe[0][0] - eta_xi_pe[0][0]) - br_pe[0][0]),
        sp.simplify((xi_eta_pe[0][1] - eta_xi_pe[0][1]) - br_pe[0][1]),
        sp.simplify((xi_eta_pe[1] - eta_xi_pe[1]) - br_pe[1]),
    )

    # 3. Boost invariance of vorticity F_pi = (d_th pi_ph - d_ph pi_th) / E where pi = P / E:
    pi_1 = p_form[0] / e_dens
    pi_2 = p_form[1] / e_dens
    vort_before = sp.simplify((sp.diff(pi_2, th) - sp.diff(pi_1, ph)) / e_dens)
    p_boosted = (p_form[0] + e_dens * sp.diff(c_s, th), p_form[1] + e_dens * sp.diff(c_s, ph))
    pi_b1 = p_boosted[0] / e_dens
    pi_b2 = p_boosted[1] / e_dens
    vort_after = sp.simplify((sp.diff(pi_b2, th) - sp.diff(pi_b1, ph)) / e_dens)
    vorticity_boost_defect = sp.simplify(vort_after - vort_before)

    # 4. KKS 2-form Eq. (82) well-definedness (exact divergence identity on closed C):
    # Integrand of omega_O(V_xi, V_eta) = <P, [X, Y]> + E (X[e] - Y[c])
    # Must equal <V_eta^P, X> + V_eta^E * c + total_divergence(div_th, div_ph)!
    # Check exact divergence identity:
    # (L_Y P)_a X^a + E (d_a e) X^a + (L_Y E) c - (P_a [X, Y]^a + E (X[e] - Y[c]))
    # = d_b (Y^b P_a X^a + Y^b E c)!
    br_xy = vec_bracket(x_v, y_v)
    kks_lhs = p_form[0] * br_xy[0] + p_form[1] * br_xy[1] + e_dens * (act_scalar(x_v, e_s) - act_scalar(y_v, c_s))
    v_eta_p, v_eta_e = coadjoint_act(eta, p_form, e_dens)
    kks_rhs = v_eta_p[0] * x_v[0] + v_eta_p[1] * x_v[1] + v_eta_e * c_s
    flux_vec_th = y_v[0] * (p_form[0] * x_v[0] + p_form[1] * x_v[1] + e_dens * c_s)
    flux_vec_ph = y_v[1] * (p_form[0] * x_v[0] + p_form[1] * x_v[1] + e_dens * c_s)
    kks_div_identity = sp.simplify((kks_rhs - kks_lhs) - (sp.diff(flux_vec_th, th) + sp.diff(flux_vec_ph, ph)))

    # 5. Concrete S^2 sphere integrals: zero total vorticity int_{S^2} F_pi E dth dph = 0,
    # and Arnold-Khesin SDiff KKS restriction on E_0 = sin(th) with Hamiltonian stream functions psi, chi!
    e_round = sp.sin(th)
    pi_concrete = (sp.sin(th) * sp.cos(ph), sp.sin(th) ** 2 * sp.cos(th) + sp.sin(th) ** 2 * sp.sin(ph))
    d_pi = sp.simplify(sp.diff(pi_concrete[1], th) - sp.diff(pi_concrete[0], ph))
    f_vort = sp.simplify(d_pi / e_round)
    total_vorticity = sp.integrate(sp.integrate(f_vort * e_round, (ph, 0, 2 * sp.pi)), (th, 0, sp.pi))

    # Area-preserving Hamiltonian vector fields on (S^2, E_0 = sin th):
    # iota_{X_psi} (sin th dth ^ dph) = d psi => X_psi^th = -(1/sin th) d_ph psi, X_psi^ph = (1/sin th) d_th psi
    psi = sp.cos(th)
    chi = sp.sin(th) * sp.cos(ph)
    x_psi = (-sp.diff(psi, ph) / e_round, sp.diff(psi, th) / e_round)
    x_chi = (-sp.diff(chi, ph) / e_round, sp.diff(chi, th) / e_round)
    div_x_psi = sp.simplify(lie_density(x_psi, e_round))
    div_x_chi = sp.simplify(lie_density(x_chi, e_round))
    p_round = (e_round * pi_concrete[0], e_round * pi_concrete[1])
    br_ham = vec_bracket(x_psi, x_chi)
    kks_sdiff_val = sp.simplify(
        sp.integrate(
            sp.integrate(p_round[0] * br_ham[0] + p_round[1] * br_ham[1], (ph, 0, 2 * sp.pi)),
            (th, 0, sp.pi),
        )
    )
    # Poisson bracket {psi, chi}_{E_0} = (d_th psi d_ph chi - d_ph psi d_th chi) / E_0
    pb_psi_chi = sp.simplify((sp.diff(psi, th) * sp.diff(chi, ph) - sp.diff(psi, ph) * sp.diff(chi, th)) / e_round)
    arnold_vort_val = sp.simplify(
        sp.integrate(
            sp.integrate(f_vort * pb_psi_chi * e_round, (ph, 0, 2 * sp.pi)),
            (th, 0, sp.pi),
        )
    )

    return {
        "jacobi_vec": jacobi_vec,
        "jacobi_scalar": jacobi_scalar,
        "coadjoint_rep_defect": coadjoint_rep_defect,
        "vorticity_boost_defect": vorticity_boost_defect,
        "kks_div_identity": kks_div_identity,
        "total_vorticity_S2": sp.simplify(total_vorticity),
        "div_x_psi": div_x_psi,
        "div_x_chi": div_x_chi,
        "kks_sdiff_val": kks_sdiff_val,
        "arnold_vort_val": arnold_vort_val,
    }


def two_corner_damour_and_raychaudhuri_checks() -> dict[str, object]:
    """Verify 2612.10036v1 Sec. 6.3 Damour zero-shear orbit decoupling and Raychaudhuri BVP (74)-(77)."""
    th, ph = sp.symbols("theta phi", real=True)
    # 1. Damour zero-shear orbit decoupling (Sec. 6.3, lines 2975-2986):
    # With sigma = 0, E^+ pi^+ = E^- pi^-. Take non-constant ratio r = E^+/E^- = 2 + cos(th),
    # E^- = sin(th), E^+ = (2 + cos(th)) sin(th), and f = sin(th) cos(ph).
    # Representative A: pi^+ = 0 => pi^- = 0 (vorticities F_+ = 0, F_- = 0).
    # Representative B: pi^+ = df (same O_+ via corner boost c = f!) => pi^- = r df
    #   has d(pi^-) = dr ^ df = (-sin th dth) ^ (cos th cos ph dth - sin th sin ph dph) = sin^2 th sin ph dth ^ dph != 0!
    e_minus = sp.sin(th)
    ratio_r = 2 + sp.cos(th)
    e_plus = ratio_r * e_minus
    f_boost = sp.sin(th) * sp.cos(ph)

    pi_plus_b = (sp.diff(f_boost, th), sp.diff(f_boost, ph))
    vort_plus_b = sp.simplify((sp.diff(pi_plus_b[1], th) - sp.diff(pi_plus_b[0], ph)) / e_plus)

    pi_minus_b = (ratio_r * pi_plus_b[0], ratio_r * pi_plus_b[1])
    vort_minus_b = sp.simplify((sp.diff(pi_minus_b[1], th) - sp.diff(pi_minus_b[0], ph)) / e_minus)
    expected_vort_minus_b = sp.simplify(
        (sp.diff(ratio_r, th) * sp.diff(f_boost, ph) - sp.diff(ratio_r, ph) * sp.diff(f_boost, th)) / e_minus
    )

    # 2. Raychaudhuri two-point BVP on u in [0, 1] with constant positive shear squared m = omega^2 (0 < omega < pi):
    u_s = sp.Symbol("u", real=True)
    omega = sp.Symbol("omega", positive=True)
    ep_sym, em_sym = sp.symbols("E_plus E_minus", positive=True)
    m_shear = omega**2

    z_minus = sp.sin(omega * (1 - u_s)) / sp.sin(omega)
    z_plus = sp.sin(omega * u_s) / sp.sin(omega)
    eps_u = em_sym * z_minus + ep_sym * z_plus

    # Check ODE eps'' + m * eps = 0 and boundary values eps(0) = E_-, eps(1) = E_+
    ode_residual = sp.simplify(sp.diff(eps_u, u_s, 2) + m_shear * eps_u)
    bc_0 = sp.simplify(eps_u.subs(u_s, 0) - em_sym)
    bc_1 = sp.simplify(eps_u.subs(u_s, 1) - ep_sym)
    # Wronskian identity Eq. (76) preamble: z_-'(1) = -z_+'(0) = -omega / sin(omega)
    wronskian_diff = sp.simplify(sp.diff(z_minus, u_s).subs(u_s, 1) + sp.diff(z_plus, u_s).subs(u_s, 0))

    # Expansion densities theta_eps = d_u eps_u at C^- (u = 0) and C^+ (u = 1)
    th_eps_0 = sp.diff(eps_u, u_s).subs(u_s, 0)
    th_eps_1 = sp.diff(eps_u, u_s).subs(u_s, 1)

    def _fast_definite_int_0_1(integrand: sp.Expr) -> sp.Expr:
        """Compute definite integral on [0, 1] via indefinite antiderivative (verified by d/du == integrand)."""
        antideriv = sp.integrate(sp.expand(integrand), u_s)
        if sp.simplify(sp.diff(antideriv, u_s) - integrand) != 0:
            raise ArithmeticError("Antiderivative verification failed.")
        return sp.simplify(antideriv.subs(u_s, 1) - antideriv.subs(u_s, 0))

    # Eq. (74): (theta eps)|_{C^+} - (theta eps)|_{C^-} = -int_0^1 m eps du
    int_m_eps = _fast_definite_int_0_1(m_shear * eps_u)
    eq74_defect = sp.simplify((th_eps_1 - th_eps_0) + int_m_eps)

    # Eq. (75): E^+ - E^- = (theta eps)|_{C^+} + int_0^1 u m eps du = (theta eps)|_{C^-} - int_0^1 (1 - u) m eps du
    int_u_m_eps = _fast_definite_int_0_1(u_s * m_shear * eps_u)
    int_1mu_m_eps = _fast_definite_int_0_1((1 - u_s) * m_shear * eps_u)
    eq75a_defect = sp.simplify((ep_sym - em_sym) - (th_eps_1 + int_u_m_eps))
    eq75b_defect = sp.simplify((ep_sym - em_sym) - (th_eps_0 - int_1mu_m_eps))

    # Eq. (77): imposing theta|_{C^+} = 0 fixes E^+/E^- = 1 / cos(omega) > 1 (for 0 < omega < pi/2)
    # and gives E^+ - E^- = int_0^1 u m eps du > 0!
    sol_ep = sp.solve(sp.Eq(th_eps_1, 0), ep_sym)
    ep_from_stationary_plus = sol_ep[0] if sol_ep else sp.nan
    eq77_ratio = sp.simplify(ep_from_stationary_plus / em_sym)
    eq77_area_gain = sp.simplify((ep_from_stationary_plus - em_sym) - int_u_m_eps.subs(ep_sym, ep_from_stationary_plus))

    # Imposing BOTH theta|_{C^-} = 0 and theta|_{C^+} = 0 gives determinant (omega^2 / sin^2(omega)) * (cos^2(omega) - 1)
    # = -omega^2 != 0 for omega > 0, forcing E_+ = E_- = 0 (impossible for positive areas -> forces m = 0!).
    both_mat = sp.Matrix(
        [
            [sp.diff(th_eps_0, em_sym), sp.diff(th_eps_0, ep_sym)],
            [sp.diff(th_eps_1, em_sym), sp.diff(th_eps_1, ep_sym)],
        ]
    )
    both_stationary_det = sp.simplify(both_mat.det())

    # 3. ADM-compatible vs Chandrasekaran Eq. (A.18) corner-term gauge invariance check (Prop. 7.8):
    # On K x C^inf(dN): Omega_ADM = pr1* Omega - d(eps_C) ^ d(lambda), with boost shift
    # (eps_C, lambda) -> (eps_C, lambda + alpha_g) and Omega -> Omega + d(eps_C) ^ d(alpha_g).
    # In parameter space (s1, s2), total shift of Omega_ADM vanishes identically!
    s1, s2 = sp.symbols("s1 s2", real=True)
    eps_fn = sp.Function("epsC")(s1, s2)
    lam_fn = sp.Function("lam")(s1, s2)
    alpha_fn = sp.Function("alpha_g")(s1, s2)

    def wedge2(f1: sp.Expr, f2: sp.Expr) -> sp.Expr:
        return sp.diff(f1, s1) * sp.diff(f2, s2) - sp.diff(f1, s2) * sp.diff(f2, s1)

    adm_corner_before = -wedge2(eps_fn, lam_fn)
    # Under boost-shift g: bulk shifts by +d(eps_C)^d(alpha_g), corner shifts lambda -> lambda + alpha_g
    adm_corner_after_with_bulk_shift = wedge2(eps_fn, alpha_fn) - wedge2(eps_fn, lam_fn + alpha_fn)
    prop78_invariance_defect = sp.simplify(adm_corner_after_with_bulk_shift - adm_corner_before)

    # Admissibility condition: d(eps_C) ^ d(lam) = 0 holds identically when either eps_C = const
    # (fixed physical cap area) OR lam = const (frozen cap normal, Remark 7.9).
    fixed_area_corner = sp.simplify(wedge2(sp.Symbol("C_cap", positive=True), lam_fn))
    frozen_normal_corner = sp.simplify(wedge2(eps_fn, sp.Symbol("lam_0", real=True)))

    return {
        "vort_plus_b": vort_plus_b,
        "vort_minus_b": vort_minus_b,
        "expected_vort_minus_b": expected_vort_minus_b,
        "ode_residual": ode_residual,
        "bc_0": bc_0,
        "bc_1": bc_1,
        "wronskian_diff": wronskian_diff,
        "eq74_defect": eq74_defect,
        "eq75a_defect": eq75a_defect,
        "eq75b_defect": eq75b_defect,
        "eq77_ratio": eq77_ratio,
        "eq77_area_gain": eq77_area_gain,
        "both_stationary_det": both_stationary_det,
        "prop78_invariance_defect": prop78_invariance_defect,
        "fixed_area_corner": fixed_area_corner,
        "frozen_normal_corner": frozen_normal_corner,
    }
