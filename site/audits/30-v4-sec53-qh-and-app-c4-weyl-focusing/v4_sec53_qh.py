"""Part I of Audit 30: Forensic audit of arXiv:2611.34924v4 Sec. 5.3 & App. D.3.

Covers:
  1. Exact symbolic derivation of v4 (D.37a-d), (D.38)-(D.41), (D.42b), including
     the S^2 tensor-harmonic divergence eigenvalue t_j^2 = (j - 1)(j + 2)/2 directly
     from the unit 2-sphere metric, and the exact 1/(8 pi) delta^2 second-variation
     normalization in (D.40).
  2. Explicit free-endpoint boundary-term witnesses breaking (D.42b) and (D.42c),
     and fixed-endpoint angular-degree witnesses decoupling Q[h] from the affine
     diamond clock bound ubar_* <= ell(D) alone.
  3. Ageev's Schwarzschild-Tangherlini horizon breakdown (arXiv:2612.15375v1,
     Eqs. 197-201 & App. D p. 107): exact D = m + 2 radial weight v(v^{m-1} - a_0)
     and explicit Dirichlet negative-Q[h] witnesses at R = b in D = 4, 5, 6.
  4. Vacuum zero-point divergence of Q_hat (sum nu_i / 2 = +oo), Bose-gas saddle
     beta = (s^3 / Q_*)^{1/4} for (5.29), and A02 non-regular weight-floor
     countermodel surviving v4's silent deletion of v3 (D.50)-(D.55).
"""

from __future__ import annotations

import math

from mpmath import iv
import sympy as sp

from iv_quad import IVJet, iv_cos, iv_quad_midpoint, iv_sin


# ---------------------------------------------------------------------------
# 1. Exact S^2 tensor-harmonic divergence eigenvalue t_j^2 = (j-1)(j+2)/2
# ---------------------------------------------------------------------------


def _s2_christoffel(th: sp.Symbol) -> list[list[list[sp.Expr]]]:
    """Christoffel symbols Gamma^a_{bc} of unit S^2 metric diag(1, sin^2(th))."""
    gam = [[[sp.S.Zero for _ in range(2)] for _ in range(2)] for _ in range(2)]
    gam[0][1][1] = -sp.sin(th) * sp.cos(th)
    gam[1][0][1] = sp.cos(th) / sp.sin(th)
    gam[1][1][0] = sp.cos(th) / sp.sin(th)
    return gam


def _s2_cov_deriv_covector(
    V: list[sp.Expr], coords: tuple[sp.Symbol, sp.Symbol], gam
) -> sp.Matrix:
    """Compute nabla_a V_b on unit S^2."""
    out = sp.zeros(2, 2)
    for a in range(2):
        for b in range(2):
            val = sp.diff(V[b], coords[a]) - sum(gam[c][a][b] * V[c] for c in range(2))
            out[a, b] = sp.simplify(val)
    return out


def _s2_divergence_tensor2(
    T: sp.Matrix, coords: tuple[sp.Symbol, sp.Symbol], gam
) -> list[sp.Expr]:
    """Compute (nabla^b T_{ba}) on unit S^2 with inverse metric diag(1, 1/sin^2(th))."""
    th = coords[0]
    ginv = [sp.S.One, 1 / sp.sin(th) ** 2]
    div = []
    for a in range(2):
        total = sp.S.Zero
        for b in range(2):
            nab = (
                sp.diff(T[b, a], coords[b])
                - sum(gam[c][b][b] * T[c, a] + gam[c][b][a] * T[b, c] for c in range(2))
            )
            total += ginv[b] * nab
        div.append(sp.simplify(total))
    return div


def verify_s2_tensor_harmonic_tj_squared(j: int) -> dict[str, sp.Expr | bool]:
    """Compute t_j^2 = ||nabla.T||^2 / ||T||^2 directly on S^2 for zonal even & odd harmonics.

    Uses Y_j(th) = P_j(cos th) (m = 0 zonal spherical harmonic, -Delta Y_j = j(j+1) Y_j).
    Constructs:
      - Even (electric) trace-free symmetric tensor E_{ab} = nabla_a nabla_b Y + (j(j+1)/2) gamma_{ab} Y
      - Odd (magnetic) trace-free symmetric tensor B_{ab} = (eps_a^c E_{cb} + eps_b^c E_{ca})/2
    and checks directly from unit S^2 covariant derivatives that:
      - Tr(E) = Tr(B) = 0
      - ||nabla.E||_{L2}^2 / ||E||_{L2}^2 = ||nabla.B||_{L2}^2 / ||B||_{L2}^2 = (j - 1)(j + 2) / 2.
    """
    if j < 2:
        raise ValueError("Radiative tensor harmonics on S^2 require j >= 2")
    th, ph = sp.symbols("th ph", real=True)
    coords = (th, ph)
    gam = _s2_christoffel(th)
    s = sp.sin(th)
    ginv = sp.diag(1, 1 / s**2)
    gamma_mat = sp.diag(1, s**2)

    Y = sp.legendre(j, sp.cos(th))
    lam = sp.Integer(j * (j + 1))
    dY = [sp.diff(Y, th), sp.S.Zero]
    hessY = _s2_cov_deriv_covector(dY, coords, gam)

    E = sp.Matrix(2, 2, lambda a, b: sp.simplify(hessY[a, b] + (lam / 2) * gamma_mat[a, b] * Y))
    # Levi-Civita eps_a^c = eps_{ad} g^{dc} with eps_{01} = +sin(th), eps_{10} = -sin(th)
    eps_mixed = sp.Matrix([[0, 1 / s], [-s, 0]])
    B_raw = eps_mixed * E
    B = sp.Matrix(2, 2, lambda a, b: sp.simplify((B_raw[a, b] + B_raw[b, a]) / 2))

    def trace_gamma(T: sp.Matrix) -> sp.Expr:
        return sp.simplify(sum(ginv[a, a] * T[a, a] for a in range(2)))

    def tensor_norm_sq(T: sp.Matrix) -> sp.Expr:
        dens = sum(
            ginv[a, a] * ginv[b, b] * T[a, b] ** 2 for a in range(2) for b in range(2)
        )
        return sp.simplify(sp.integrate(sp.simplify(dens * s / 2), (th, 0, sp.pi)))

    def vec_norm_sq(V: list[sp.Expr]) -> sp.Expr:
        dens = sum(ginv[a, a] * V[a] ** 2 for a in range(2))
        return sp.simplify(sp.integrate(sp.simplify(dens * s / 2), (th, 0, sp.pi)))

    divE = _s2_divergence_tensor2(E, coords, gam)
    divB = _s2_divergence_tensor2(B, coords, gam)

    normE = tensor_norm_sq(E)
    normDivE = vec_norm_sq(divE)
    normB = tensor_norm_sq(B)
    normDivB = vec_norm_sq(divB)

    expected = sp.Rational((j - 1) * (j + 2), 2)
    return {
        "j": sp.Integer(j),
        "trace_E": trace_gamma(E),
        "trace_B": trace_gamma(B),
        "tj2_even": sp.simplify(normDivE / normE),
        "tj2_odd": sp.simplify(normDivB / normB),
        "expected": expected,
        "matches_formula": (
            sp.simplify(normDivE / normE - expected) == 0
            and sp.simplify(normDivB / normB - expected) == 0
        ),
    }


# ---------------------------------------------------------------------------
# 2. Exact non-affine derivation of v4 (D.37a-d), (D.38), (D.40), (D.41), (D.42b)
# ---------------------------------------------------------------------------


def verify_v4_nonaffine_derivation() -> dict[str, sp.Expr | bool]:
    """Verify v4 (D.37a-d) -> (D.38) -> (D.40) -> (D.41) -> (D.42b) symbolically."""
    v, b, eps, lam, tj = sp.symbols("v b eps lam tj", positive=True)
    h = sp.Function("h")(v)
    g = sp.Function("g")(v)
    w_var = sp.symbols("w", positive=True)

    # Background Minkowski cone (D.39): q_AB = b^2 v^2 gamma_AB, R[q] = 2/(b^2 v^2), Theta_(n) = -1/(b^2 v)
    R_bg = 2 / (b**2 * v**2)
    Theta_bg = -1 / (b**2 * v)
    dA_factor = b**2 * v**2  # dA = b^2 v^2 eps_0, with int eps_0 = 4 pi
    # Check background cross-focusing (D.37c) at kappa = 0, varpi = 0, Lambda = 0:
    d37c_bg_residual = sp.simplify(sp.diff(v**2 * Theta_bg, v) - v**2 * (-sp.Rational(1, 2) * R_bg))
    # Gauss-Bonnet (D.37d): int R[q] dA = 4 pi * R_bg * dA_factor = 8 pi
    gb_integral = sp.simplify(4 * sp.pi * R_bg * dA_factor)

    # Second-order integrand of (D.38) in a formal perturbation parameter lam:
    # delta q_bar = lam * h * T, delta varpi = lam * varpi_I * V, both unit-normalized in eps_0/(4 pi).
    # kappa = (v / 8) * lam^2 * (h')^2  (after angular averaging over S^2 with int |T|^2 eps_0/(4 pi) = 1).
    # varpi_A varpi^A dA = (b^2 v^2)^{-1} * lam^2 varpi_I^2 * (4 pi b^2 v^2) = 4 pi lam^2 varpi_I^2.
    # -kappa Theta_(n) dA = -(v/8) lam^2 (h')^2 * (-1/(b^2 v)) * (4 pi b^2 v^2) = 4 pi lam^2 (v^2 / 8) (h')^2.
    varpi_sym = sp.Function("varpi")(v)
    d38_pert_integrand = (
        4 * sp.pi * lam**2 * varpi_sym**2
        - (v * lam**2 * sp.diff(h, v) ** 2 / 8) * Theta_bg * (4 * sp.pi * dA_factor)
    )
    # Exact second variation (1/(8 pi)) * d^2/d(lam)^2 |_{lam=0} matches Q[h] integrand (5.27), (D.40)!
    q_integrand_from_d40 = sp.simplify(sp.diff(d38_pert_integrand, lam, 2).subs(lam, 0) / (8 * sp.pi))
    q_integrand_expected = varpi_sym**2 + v**2 * sp.diff(h, v) ** 2 / 8

    # Verify (D.41) satisfies (5.26): d_v (v^2 varpi_I) = -(t_j / 2) v^2 d_v h_I
    varpi_d41 = -tj * h / 2 + (tj / v**2) * sp.Integral(w_var * h.subs(v, w_var), (w_var, eps, v))
    d526_residual = sp.simplify(
        sp.diff(v**2 * varpi_d41, v) + (tj / 2) * v**2 * sp.diff(h, v)
    )

    # Verify (D.42b) integration-by-parts identity with explicit boundary term:
    # v^2 (d_v h) g = -(2/t_j) d_v(v^2 varpi) g = d_v(-(2/t_j) v^2 varpi g) + (2/t_j) v^2 varpi (d_v g)
    # Substitute d_v(v^2 varpi) = -(t_j / 2) v^2 d_v h:
    ibp_diff = sp.simplify(
        v**2 * sp.diff(h, v) * g
        - (2 / tj) * v**2 * varpi_sym * sp.diff(g, v)
        - sp.diff(-(2 / tj) * v**2 * varpi_sym * g, v).subs(
            sp.diff(varpi_sym, v), (-tj * v**2 * sp.diff(h, v) / 2 - 2 * v * varpi_sym) / v**2
        )
    )

    return {
        "d37c_bg_residual": d37c_bg_residual,
        "gb_integral": gb_integral,
        "q_integrand_from_d40": q_integrand_from_d40,
        "q_integrand_diff": sp.simplify(q_integrand_from_d40 - q_integrand_expected),
        "d526_residual": d526_residual,
        "d42b_ibp_residual": ibp_diff,
    }


# ---------------------------------------------------------------------------
# 3. Free-endpoint boundary-term witnesses & decoupling from affine clock
# ---------------------------------------------------------------------------


def free_endpoint_d42b_witness(
    eps_val: sp.Rational = sp.Rational(1, 5),
    j: int = 2,
    varpi_eps: sp.Rational = sp.S.Zero,
    g_sign: int = 1,
) -> dict[str, sp.Expr]:
    """Exact polynomial witness breaking v4 (D.42b) when corner/cap data are not clamped.

    Takes h(v) = (v - eps) and g(v) = g_sign * (v - eps)^2 (so h(eps) = g(eps) = 0,
    but h(1) != 0 and g(1) != 0), with optional nonzero initial normal connection
    varpi_I(eps) = varpi_eps. Computes exact LHS of (D.42b), RHS of (D.42b), and the
    surviving boundary term [-(2/t_j) v^2 varpi_I[h] g]_eps^1.
    """
    v = sp.symbols("v", positive=True)
    tj = sp.sqrt(sp.Rational((j - 1) * (j + 2), 2))
    h = v - eps_val
    g = sp.Integer(g_sign) * (v - eps_val) ** 2

    # Exact solution of (5.26): v^2 varpi(v) = eps^2 varpi_eps - (t_j / 2) int_eps^v w^2 h'(w) dw
    v2_varpi = eps_val**2 * varpi_eps - (tj / 2) * sp.integrate(v**2 * sp.diff(h, v), (v, eps_val, v))
    varpi = sp.simplify(v2_varpi / v**2)

    lhs = sp.simplify(sp.integrate(v**2 * sp.diff(h, v) * g, (v, eps_val, 1)))
    rhs = sp.simplify((2 / tj) * sp.integrate(v2_varpi * sp.diff(g, v), (v, eps_val, 1)))
    bdy = sp.simplify(
        -(2 / tj) * (v2_varpi.subs(v, 1) * g.subs(v, 1) - v2_varpi.subs(v, eps_val) * g.subs(v, eps_val))
    )
    return {
        "lhs": lhs,
        "rhs": rhs,
        "boundary_term": bdy,
        "identity_residual": sp.simplify(lhs - rhs - bdy),
        "varpi_at_1": sp.simplify(varpi.subs(v, 1)),
    }


def free_cap_constant_mode_d42c_witness(
    eps_val: sp.Rational = sp.Rational(1, 5),
    j: int = 2,
) -> dict[str, sp.Expr]:
    """Shear-free constant-mode witness breaking v4 (D.42c) when h(eps) is not clamped to 0.

    Take h(v) = 1 (constant in v, varpi_I = 0) and g(v) = (v - eps) (g(eps) = 0, g(1) = 1 - eps).
    Then:
      - h has zero shear (dh/dv = 0), zero focusing Xi[h] = 0, zero Q[h] = 0.
      - Q[g] > 0 is finite.
      - Yet the symplectic pairing int_eps^1 v^2 (h' g - g' h) dv = -(1 - eps^3)/3 != 0,
        violating |Omega(h, g)| <= C_eps (s / t_j) sqrt(Q[h] Q[g]) = 0 for every finite C_eps.
    """
    v = sp.symbols("v", positive=True)
    tj = sp.sqrt(sp.Rational((j - 1) * (j + 2), 2))
    h = sp.S.One
    g = v - eps_val

    varpi_h = sp.S.Zero
    v2_varpi_g = -(tj / 2) * sp.integrate(v**2 * sp.diff(g, v), (v, eps_val, v))
    varpi_g = sp.simplify(v2_varpi_g / v**2)

    q_h = sp.simplify(sp.integrate(varpi_h**2 + v**2 * sp.diff(h, v) ** 2 / 8, (v, eps_val, 1)))
    q_g = sp.simplify(sp.integrate(varpi_g**2 + v**2 * sp.diff(g, v) ** 2 / 8, (v, eps_val, 1)))
    omega_raw = sp.simplify(
        sp.integrate(v**2 * (sp.diff(h, v) * g - sp.diff(g, v) * h), (v, eps_val, 1))
    )
    return {
        "Q_h": q_h,
        "Q_g": q_g,
        "omega_raw": omega_raw,
        "expected_omega_raw": -(1 - eps_val**3) / 3,
    }


def affine_clock_decoupling_witness(
    eps: float = 0.2,
    amp: float = 0.05,
    j_values: tuple[int, ...] = (2, 10, 50, 200),
    dps: int = 35,
) -> dict[str, object]:
    """Certified mpmath.iv witness decoupling Q[h] from the affine clock ubar_* <= ell(D).

    Uses a smooth Dirichlet mode h(v) = amp * sin(pi*(v - eps)/(1 - eps)) satisfying
    h(eps) = h(1) = varpi_I(eps) = 0 on a fixed angular harmonic I = (j, m, p).
    Because Xi_avg(v) = (1/8) int_eps^v s |h'(s)|^2 ds depends ONLY on the radial profile
    (independent of j), the averaged affine clock u_avg / b = int_eps^1 exp(Xi_avg(v)) dv
    stays strictly constant and arbitrarily close to (1 - eps) for ALL j >= 2, whereas
    Q_j[h] = Q_shear + t_j^2 * I_varpi grows quadratically as O(j^2) -> +oo.
    """
    old_dps = iv.dps
    iv.dps = dps
    try:
        eps_iv = iv.mpf(str(eps))
        amp_iv = iv.mpf(str(amp))
        L = iv.mpf(1) - eps_iv
        pi_iv = iv.pi

        # Exact h'(v) = amp * (pi/L) * cos(pi*(v - eps)/L)
        # Shear term Q_shear = (1/8) int_eps^1 v^2 (h'(v))^2 dv (j-independent!)
        def shear_integrand(t: IVJet) -> IVJet:
            # t in [0, 1], v = eps + L*t, dv = L dt
            vv = t * L + eps_iv
            hp = iv_cos(t * pi_iv) * (amp_iv * pi_iv / L)
            return (vv * vv) * (hp * hp) * (L / iv.mpf(8))

        q_shear = iv_quad_midpoint(shear_integrand, 0, 1, n_sub=128, dps=dps)

        # Normalized varpi profile w(v) = varpi_I(v)/t_j = -h(v)/2 + (1/v^2) int_eps^v w h(w) dw
        # Exact closed form for int_eps^v w sin(pi*(w - eps)/L) dw:
        # Let theta = pi*(v - eps)/L = pi*t, w = eps + (L/pi)*phi:
        # int_0^theta (eps + (L/pi)*phi) sin(phi) dphi
        #   = eps*(1 - cos(theta)) + (L/pi)*(sin(theta) - theta*cos(theta))
        # Multiply by (L/pi) for dw = (L/pi) dphi.
        def varpi_unit_sq_integrand(t: IVJet) -> IVJet:
            vv = t * L + eps_iv
            theta = t * pi_iv
            st = iv_sin(theta)
            ct = iv_cos(theta)
            h_val = st * amp_iv
            int_wh = (
                (IVJet.const(1) - ct) * eps_iv + (st - theta * ct) * (L / pi_iv)
            ) * (amp_iv * L / pi_iv)
            w_val = -h_val / iv.mpf(2) + int_wh / (vv * vv)
            return (w_val * w_val) * L

        i_varpi = iv_quad_midpoint(varpi_unit_sq_integrand, 0, 1, n_sub=128, dps=dps)

        # Exact upper bound on Xi_avg(1) = (1/8) int_eps^1 v (h'(v))^2 dv (j-independent!)
        def xi_max_integrand(t: IVJet) -> IVJet:
            vv = t * L + eps_iv
            hp = iv_cos(t * pi_iv) * (amp_iv * pi_iv / L)
            return vv * (hp * hp) * (L / iv.mpf(8))

        xi_1 = iv_quad_midpoint(xi_max_integrand, 0, 1, n_sub=128, dps=dps)
        # Clock reading u_avg / b = int_eps^1 exp(Xi_avg(v)) dv <= (1 - eps) * exp(Xi_avg(1))
        clock_upper = L * iv.exp(xi_1)

        q_by_j = {}
        for j in j_values:
            tj2 = iv.mpf((j - 1) * (j + 2)) / iv.mpf(2)
            q_by_j[j] = q_shear + tj2 * i_varpi

        return {
            "eps": eps_iv,
            "amp": amp_iv,
            "Q_shear": q_shear,
            "I_varpi": i_varpi,
            "Xi_1": xi_1,
            "clock_upper_over_b": clock_upper,
            "Q_by_j": q_by_j,
        }
    finally:
        iv.dps = old_dps


# ---------------------------------------------------------------------------
# 4. Ageev's Schwarzschild-Tangherlini horizon breakdown (arXiv:2612.15375v1)
# ---------------------------------------------------------------------------


def derive_tangherlini_radial_weight(D: int) -> dict[str, sp.Expr | bool]:
    """Derive Ageev's radial weight v(v^{m-1} - a_0)|h'|^2 from the D = m+2 metric.

    Metric (arXiv:2612.15375v1 Eq. 197):
      ds^2 = -f(r) dw^2 + 2 dw dr + r^2 dOmega_m^2,   f(r) = 1 - (b/r)^{m-1},  m = D - 2.
    Expanding areal frame:
      d_v = R d_r  (r = R v),  n = -(1/R)(d_w + (f(r)/2) d_r),  n . d_v = -1.
    Transverse expansion: Theta_(n) = (m / r) * n(r) = -m f(R v) / (2 R^2 v).
    Non-affinity along expanding cone: kappa = (v / (4 m)) |h'|^2.
    Combined radial weight in -kappa * Theta_(n) * dA (with dA = R^m v^m dOmega_m):
      (R^{m-2} / 8) * v * (v^{m-1} - a_0) * |h'|^2,  where a_0 = (b / R)^{m-1}.
    """
    if D < 4:
        raise ValueError("Spacetime dimension D must be >= 4")
    m = D - 2
    v, b, R, a0, hp = sp.symbols("v b R a0 hp", positive=True)
    r = R * v
    f_r = 1 - (b / r) ** (m - 1)

    # Check null normalization n . d_v = -1 on g = [[-f, 1], [1, 0]] in (w, r) coordinates:
    g_wr = sp.Matrix([[-f_r, 1], [1, 0]])
    dv_vec = sp.Matrix([0, R])
    n_vec = sp.Matrix([-1 / R, -f_r / (2 * R)])
    norm_dv = sp.simplify((dv_vec.T * g_wr * dv_vec)[0, 0])
    norm_n = sp.simplify((n_vec.T * g_wr * n_vec)[0, 0])
    inner_n_dv = sp.simplify((n_vec.T * g_wr * dv_vec)[0, 0])

    # Transverse expansion Theta_(n) = (m / r) * n^r
    theta_n = sp.simplify((m / r) * n_vec[1])
    # Non-affinity kappa = (v / (4 m)) * hp^2
    kappa = v * hp**2 / (4 * m)
    # Volume factor R^m v^m
    radial_term = sp.simplify(-kappa * theta_n * R**m * v**m)
    expected_radial = sp.simplify(
        (R ** (m - 2) / 8) * v * (v ** (m - 1) - (b / R) ** (m - 1)) * hp**2
    )
    weight_in_a0 = sp.simplify(v * (v ** (m - 1) - a0))
    return {
        "D": sp.Integer(D),
        "m": sp.Integer(m),
        "norm_dv": norm_dv,
        "norm_n": norm_n,
        "inner_n_dv": inner_n_dv,
        "theta_n": theta_n,
        "radial_term": radial_term,
        "weight_in_a0": weight_in_a0,
        "matches_ageev": sp.simplify(radial_term - expected_radial) == 0,
        "horizon_root_v": a0 ** sp.Rational(1, m - 1),
        "horizon_weight_at_a0_1": sp.simplify(weight_in_a0.subs(a0, 1)),
    }


def tangherlini_negative_q_witness(
    D: int,
    k_freq: int,
    j: int = 2,
    eps: float = 0.2,
    a0: float = 1.0,
    dps: int = 35,
) -> dict[str, iv.mpf]:
    """Certified mpmath.iv Dirichlet witness h_k(v) = sin(k pi (v-eps)/(1-eps)) giving Q_ST < 0.

    Evaluates the scalar/vector-free-curvature Tangherlini quadratic form (Ageev App. D,
    Eq. D.11 with radial weight v(v^{m-1} - a_0)/8 replacing v^m/8, and vector sector V_Y = 0
    for D >= 5 or exact D = 4 where V_Y = 0 by Gauss-Bonnet):
      Q_ST[h] = int_eps^1 [ (v(v^{m-1} - a_0)/8) |h'|^2 + v^{m-2} (t_Y^2 / 4) |T_m h|^2 ] dv,
    where T_m h(v) = h(v) - m v^{-m} int_eps^v w^{m-1} h(w) dw,
    t_Y^2 = (j-1)(j+2)/2 for D=4 (m=2), and t_Y^2 = (j(j+m-1) - m)/2 for D >= 5 (vector sector, V_Y = 0).
    At R = b (a_0 = 1), v(v^{m-1} - 1) < 0 on (eps, 1), so Q_radial ~ -c k^2 -> -oo
    while Q_angular = O(1), certifying strict negativity Q_ST[h_k] < 0!
    """
    if D < 4:
        raise ValueError("D must be >= 4")
    if k_freq < 1:
        raise ValueError("k_freq must be >= 1")
    m = D - 2
    old_dps = iv.dps
    iv.dps = dps
    try:
        eps_iv = iv.mpf(str(eps))
        a0_iv = iv.mpf(str(a0))
        L = iv.mpf(1) - eps_iv
        omega = iv.mpf(k_freq) * iv.pi

        if m == 2:
            tY2 = iv.mpf((j - 1) * (j + 2)) / iv.mpf(2)
        else:
            lam_sphere = j * (j + m - 1)
            tY2 = iv.mpf(lam_sphere - m) / iv.mpf(2)

        def radial_integrand(t: IVJet) -> IVJet:
            vv = t * L + eps_iv
            hp = iv_cos(t * omega) * (omega / L)
            weight = vv * (vv ** (m - 1) - a0_iv)
            return weight * (hp * hp) * (L / iv.mpf(8))

        # Exact closed-form antiderivative of w^{m-1} sin(omega*(w-eps)/L) dw via repeated IBP!
        # Let P_n(phi) = int_0^phi u^n sin(u) du, computed analytically by exact polynomial recurrence:
        #   I_0(phi) = 1 - cos(phi)
        #   I_1(phi) = sin(phi) - phi*cos(phi)
        #   I_2(phi) = 2*phi*sin(phi) + (2 - phi^2)*cos(phi) - 2
        #   I_3(phi) = (3*phi^2 - 6)*sin(phi) + (6*phi - phi^3)*cos(phi)
        # Since w = eps + c*phi (c = L/omega), w^{m-1} = sum_{r=0}^{m-1} C(m-1,r) eps^{m-1-r} c^r phi^r.
        c_scale = L / omega

        def _sin_moment(r_pow: int, phi: IVJet) -> IVJet:
            sp_v = iv_sin(phi)
            cp_v = iv_cos(phi)
            if r_pow == 0:
                return IVJet.const(1) - cp_v
            if r_pow == 1:
                return sp_v - phi * cp_v
            if r_pow == 2:
                return (phi * sp_v) * iv.mpf(2) + (IVJet.const(2) - phi * phi) * cp_v - iv.mpf(2)
            if r_pow == 3:
                return (
                    (phi * phi * iv.mpf(3) - iv.mpf(6)) * sp_v
                    + (phi * iv.mpf(6) - phi * phi * phi) * cp_v
                )
            raise ValueError("Supported for D <= 6 (m <= 4)")

        def angular_integrand(t: IVJet) -> IVJet:
            vv = t * L + eps_iv
            phi = t * omega
            h_val = iv_sin(phi)
            integral_wm1_h = IVJet.const(0)
            for r_pow in range(m):
                binom = math.comb(m - 1, r_pow)
                coeff = iv.mpf(binom) * (eps_iv ** (m - 1 - r_pow)) * (c_scale ** (r_pow + 1))
                integral_wm1_h = integral_wm1_h + _sin_moment(r_pow, phi) * coeff
            Tm_h = h_val - (integral_wm1_h * iv.mpf(m)) / (vv**m)
            return (vv ** (m - 2)) * (Tm_h * Tm_h) * (L * tY2 / iv.mpf(4))

        n_sub = max(128, 32 * k_freq)
        q_rad = iv_quad_midpoint(radial_integrand, 0, 1, n_sub=n_sub, dps=dps)
        q_ang = iv_quad_midpoint(angular_integrand, 0, 1, n_sub=n_sub, dps=dps)
        return {
            "Q_radial": q_rad,
            "Q_angular": q_ang,
            "Q_total": q_rad + q_ang,
        }
    finally:
        iv.dps = old_dps


# ---------------------------------------------------------------------------
# 5. Vacuum zero-point divergence, (5.29) saddle, & A02 weight-floor gap
# ---------------------------------------------------------------------------


def verify_bose_saddle_and_zpe_divergence() -> dict[str, sp.Expr]:
    """Verify v4 (D.45)-(D.46b) saddle and zero-point energy divergence sum nu_i / 2 = +oo.

    For mode count N(nu) = C * (s nu)^3, the i-th ordered frequency obeys nu_i = (i / C)^{1/3} / s:
      - Zero-point partial sum E_vac(M) = (1/2) sum_{i=1}^M nu_i satisfies the exact integral
        enclosure: (3 / (8 s C^{1/3})) * M^{4/3} <= E_vac(M) <= (3 / (8 s C^{1/3})) * (M+1)^{4/3},
        diverging as Theta(M^{4/3} / s) -> +oo.
      - Bose-gas partition bound (D.45)-(D.46a):
        int_0^oo e^{-m beta nu} d(C (s nu)^3) = 6 C (s / (m beta))^3,
        summing over m >= 1 gives 6 C zeta(4) (s / beta)^3 = (pi^4 / 15) C (s / beta)^3.
      - Optimizing beta Q_* + A (s / beta)^3 gives beta_* = (3 A s^3 / Q_*)^{1/4},
        yielding the exact (s Q_*)^{3/4} exponent of (5.29).
    """
    s, Q_star, beta, C_const, m_var, nu, M_cut = sp.symbols(
        "s Q_star beta C_const m_var nu M_cut", positive=True
    )
    # Exact Laplace-Stieltjes integral int_0^oo e^{-m beta nu} d(C s^3 nu^3)
    laplace_m = sp.integrate(sp.exp(-m_var * beta * nu) * 3 * C_const * s**3 * nu**2, (nu, 0, sp.oo))
    # Sum over m >= 1 of (1/m) * laplace_m = 6 C (s/beta)^3 * zeta(4)
    # zeta(4) = pi^4 / 90, so 6 * zeta(4) = pi^4 / 15
    coeff_bose = sp.simplify(6 * sp.zeta(4))
    free_energy_bound = beta * Q_star + coeff_bose * C_const * (s / beta) ** 3

    # Exact saddle derivative d/dbeta = 0
    beta_opt = sp.solve(sp.diff(free_energy_bound, beta), beta)[0]
    val_opt = sp.simplify(free_energy_bound.subs(beta, beta_opt))

    # Zero-point integral lower bound int_0^M (x / C)^{1/3} / (2 s) dx
    zpe_lower_int = sp.integrate((nu / C_const) ** sp.Rational(1, 3) / (2 * s), (nu, 0, M_cut))

    return {
        "laplace_m": sp.simplify(laplace_m),
        "coeff_bose": coeff_bose,
        "beta_opt": sp.simplify(beta_opt),
        "val_opt": val_opt,
        "zpe_lower_int": sp.simplify(zpe_lower_int),
    }


def a02_nonregular_floor_countermodel(
    s_star: float = 4.0,
    n_nonreg: int = 1000,
    w_nonreg: float = 1e-2,
    q_star_const: float = 1.0,
    dps: int = 35,
) -> dict[str, iv.mpf]:
    """Explicit countermodel showing v4 (5.29) + (D.49) do not imply A02 (f_V >= f_0 > 0).

    Regular sector: d(s) = floor(exp(1 + (s * Q_*)^{3/4})) on s in [0, s_*],
    with uniform regular eigenvalue k_a(s) = 1/d(s) (so Z_1^reg = s_*, Z_{2,cyc}^reg > 0,
    and R_2^reg = Z_{2,cyc}^reg / (Z_1^reg)^2 >= (int_0^{s_*} e^s d(s) ds)^{-1} > 0
    satisfies v4 (D.48)-(D.49) identically!).
    Non-regular sector: n_nonreg orthogonal states each of small positive weight w_nonreg <= 1,
    contributing Z_1^nonreg = n_nonreg * w_nonreg and Z_{2,cyc}^nonreg = n_nonreg * w_nonreg^2.
    As n_nonreg -> oo with w_nonreg = 1 / sqrt(n_nonreg) (so Z_1^nonreg = sqrt(n_nonreg) -> oo
    while Z_{2,cyc}^nonreg = 1 stays bounded):
      - R_2^reg stays strictly constant and positive,
      - f_V = Z_1^reg / (Z_1^reg + Z_1^nonreg) -> 0,
      - R_V(2) = (Z_{2,cyc}^reg + Z_{2,cyc}^nonreg) / (Z_1^reg + Z_1^nonreg)^2 -> 0!
    """
    old_dps = iv.dps
    iv.dps = dps
    try:
        s_iv = iv.mpf(str(s_star))
        # Regular sector: Z_1^reg = s_star, Z_{2,cyc}^reg = int_0^{s_*} e^{-s} (1/d(s)) ds
        # Use continuous positive majorant d_cont(s) = exp(1 + (s * q_star)^{3/4}) >= 1
        # Wait: for exact Cauchy-Schwarz in (D.49), set k_a(s) = 1 / d_cont(s) on [0, s_*]
        # with density d_cont(s): Z_1^reg = int_0^{s_*} d_cont(s) * k_a(s) ds = s_*.
        # Z_{2,cyc}^reg = int_0^{s_*} e^{-s} d_cont(s) * k_a(s)^2 ds = int_0^{s_*} e^{-s} / d_cont(s) ds.
        # Bound denominator int_0^{s_*} e^s d_cont(s) ds <= s_* * exp(s_* + 1 + (s_* q_*)^{3/4}).
        qs_iv = iv.mpf(str(q_star_const))
        exp_max = iv.exp(iv.mpf(1) + (s_iv * qs_iv) ** iv.mpf("0.75"))
        # Lower bound on Z_{2,cyc}^reg >= (1 - e^{-s_*}) / exp_max > 0
        z1_reg = s_iv
        z2_reg_lower = (iv.mpf(1) - iv.exp(-s_iv)) / exp_max
        z2_reg_upper = iv.mpf(1) - iv.exp(-s_iv)
        z2_reg = iv.mpf([z2_reg_lower.a, z2_reg_upper.b])
        d49_rhs_lower = iv.mpf(1) / (s_iv * iv.exp(s_iv) * exp_max)
        r2_reg = z2_reg / (z1_reg * z1_reg)

        n_iv = iv.mpf(n_nonreg)
        w_iv = iv.mpf(str(w_nonreg))
        z1_nonreg = n_iv * w_iv
        z2_nonreg = n_iv * w_iv * w_iv

        z1_tot = z1_reg + z1_nonreg
        z2_tot = z2_reg + z2_nonreg
        f_V = z1_reg / z1_tot
        r_V_2 = z2_tot / (z1_tot * z1_tot)

        return {
            "Z1_reg": z1_reg,
            "Z2_reg": z2_reg,
            "R2_reg": r2_reg,
            "D49_lower_bound": d49_rhs_lower,
            "f_V": f_V,
            "R_V_2": r_V_2,
        }
    finally:
        iv.dps = old_dps
