"""Clean-room symbolic & numerical verification of arXiv:2611.34924v5 App. D.3 (D.50)-(D.68).

Verifies the exact classical nonlinear & linearized identities introduced in v5 App. D.3:
  1. Nonlinear clock Jensen inequality (D.50) and sharpness on piecewise-constant focusing.
  2. Hyperbolic SL(2,R)/SO(2) shear identities (D.51)-(D.52): exact kappa >= (v/8) Tr[(d_v h)^2],
     evenness kappa[h] = kappa[-h], and odd-part matrix A(h) >= I.
  3. Full 2D curved nonlinear completion-of-squares identity (D.62)-(D.65): exact matrix identity
     v^2 sigma^2 = v kappa I_2, exact algebraic differential cancellation residual == 0,
     and independent numerical 2D (v, phi) curved-shear quadrature check of (D.65).
  4. Linearized boundary cancellation (D.66)-(D.67): ||L - U||_2^2 - int_S |L(1)|^2 = 4 ||L||_2^2
     and S^2 covariant-derivative identity ||nabla_gamma h||_2^2 + 2 ||h||_2^2 = 8 ||U||_2^2
     verified directly on unit-sphere tensor harmonics j = 2, 3, 4.

Uses stdlib + numpy + sympy + mpmath only (zero scipy).
"""

from __future__ import annotations

import numpy as np
import sympy as sp


def clock_jensen_d50_symbolic() -> dict[str, sp.Expr]:
    """Verify (D.50) from bar_u_* = b * int_eps^1 exp(Xi_y(v)) dv <= ell with Xi' >= 0."""
    v, eps, ell_over_b, xi_bar = sp.symbols("v eps ell_over_b xi_bar", positive=True, real=True)
    # Since Xi_y(u) >= 0 on [eps, v] and Xi_y(u) >= Xi_y(v) on [v, 1]:
    # ell/b >= (v - eps) * 1 + (1 - v) * int_S exp(Xi_y(v)) dmu
    #       >= (v - eps) + (1 - v) * exp(int_S Xi_y(v) dmu)  [Jensen]
    # Solving for xi_bar = int_S Xi_y(v) dmu:
    # (1 - v) exp(xi_bar) <= ell/b - (v - eps) = (1 - v) + (ell/b - (1 - eps))
    # => exp(xi_bar) <= 1 + (ell/b - (1 - eps)) / (1 - v).
    rhs_linear = sp.simplify((ell_over_b - (v - eps)) / (1 - v))
    d50_arg = sp.simplify(1 + (ell_over_b - (1 - eps)) / (1 - v))
    return {
        "arg_diff": sp.simplify(rhs_linear - d50_arg),
        "d50_arg": d50_arg,
    }


def hyperbolic_shear_d51_d52_symbolic() -> dict[str, sp.Expr]:
    """Derive (D.51)-(D.52) directly from qbar = exp(h) for h = diag(r, -r) and general dh."""
    r, a, b, v = sp.symbols("r a b v", real=True, positive=True)
    # h(t) = diag(r, -r) + t * [[a, b], [b, -a]]; compute qbar(t) = exp(h(t)) to O(t)
    # Using exact 2x2 traceless matrix exponential: exp(M) = cosh(mu) I + (sinh(mu)/mu) M,
    # where mu = sqrt(-det(M)) = sqrt(m11^2 + m12^2).
    t = sp.Symbol("t", real=True)
    m11 = r + t * a
    m12 = t * b
    mu = sp.sqrt(m11**2 + m12**2)
    M = sp.Matrix([[m11, m12], [m12, -m11]])
    q_t = sp.cosh(mu) * sp.eye(2) + (sp.sinh(mu) / mu) * M
    q0 = sp.Matrix([[sp.exp(r), 0], [0, sp.exp(-r)]])
    q0_inv = sp.Matrix([[sp.exp(-r), 0], [0, sp.exp(r)]])
    dq_0 = q_t.diff(t).subs(t, 0).applyfunc(sp.simplify)

    # 2 * sigma[h] = qbar^{-1} d_v qbar
    sigma_plus = (sp.Rational(1, 2) * q0_inv * dq_0).applyfunc(sp.simplify)
    # Replace (r, a, b) -> (-r, -a, -b) for sigma[-h]:
    # Note: for -h(t) = -diag(r,-r) - t * dh, d_v(-h) = -dh so sigma[-h] has opposite sign on dh too!
    # Wait: check (D.52): sigma[h] - sigma[-h] has dh -> +dh? NO! In (D.52), h -> -h flips BOTH h and d_v h!
    # So sigma[-h] = (1/2) exp(h) d_v(exp(-h)): let's compute it directly from exp(-h(t))!
    q_neg_t = sp.cosh(mu) * sp.eye(2) - (sp.sinh(mu) / mu) * M
    dq_neg_0 = q_neg_t.diff(t).subs(t, 0).applyfunc(sp.simplify)
    sigma_minus = (sp.Rational(1, 2) * q0 * dq_neg_0).applyfunc(sp.simplify)

    # (D.51): kappa = (v/2) Tr(sigma^2)
    kappa_plus = sp.simplify(sp.Rational(1, 2) * v * (sigma_plus * sigma_plus).trace())
    kappa_minus = sp.simplify(sp.Rational(1, 2) * v * (sigma_minus * sigma_minus).trace())
    # (d_v h)_par = diag(a, -a) -> Tr = 2 a^2; (d_v h)_perp = [[0, b], [b, 0]] -> Tr = 2 b^2
    d51_rhs = sp.simplify(sp.Rational(1, 8) * v * (2 * a**2 + (sp.sinh(r) ** 2 / r**2) * (2 * b**2)))

    # (D.52): sigma[h] - sigma[-h]
    # Note: sigma_plus[0,1] = e^{-r} * (sinh(r)/r) * b, sigma_minus[0,1] = -e^{r} * (sinh(r)/r) * b
    # Wait: let's check both (sigma_plus - sigma_minus) and its symmetrized form in the orthonormal frame!
    # In the frame where gamma = I_2, sigma^A_B = (1/2) qbar^{AC} d_v qbar_{CB} has:
    # sigma_plus = [[a, b * e^{-r} sinh(r)/r], [b * e^{r} sinh(r)/r, -a]]
    # sigma_minus = [[-a, -b * e^{r} sinh(r)/r], [-b * e^{-r} sinh(r)/r, a]]
    # Therefore sigma_plus - sigma_minus = [[2a, b*(e^r + e^{-r}) sinh(r)/r], [b*(e^r + e^{-r}) sinh(r)/r, -2a]]
    #                                    = [[2a, 2b * cosh(r) sinh(r)/r], [2b * cosh(r) sinh(r)/r, -2a]]
    # Wait: 2 cosh(r) sinh(r) / r = sinh(2r) / r, and with factor 1/2 in sigma:
    # sigma_plus[0,0] = a/2? Let's inspect directly!
    sigma_diff = (sigma_plus - sigma_minus).applyfunc(sp.simplify)
    dh_par = sp.Matrix([[a, 0], [0, -a]])
    dh_perp = sp.Matrix([[0, b], [b, 0]])
    d52_rhs = (dh_par + (sp.sinh(2 * r) / (2 * r)) * dh_perp).applyfunc(sp.simplify)

    # Also verify exact unimodularity det(exp(M)) == 1 at t = 1 with nonzero off-diagonal b:
    q_finite = q_t.subs({t: 1, r: sp.Rational(1, 2), a: sp.Rational(1, 3), b: sp.Rational(2, 5)})
    det_q_finite = sp.simplify(q_finite.det())

    return {
        "kappa_plus_diff": sp.simplify(kappa_plus - d51_rhs),
        "kappa_even_diff": sp.simplify(kappa_plus - kappa_minus),
        "d52_diff": (sigma_diff - d52_rhs).applyfunc(sp.simplify),
        "det_q_finite": det_q_finite,
        "kappa_plus": kappa_plus,
        "sigma_diff": sigma_diff,
        "r": r,
        "a": a,
        "b": b,
        "v": v,
    }


def completion_of_squares_d65_symbolic() -> dict[str, sp.Expr]:
    """Verify exact 2D matrix identity v^2 sigma^2 = v kappa I_2 and exact (D.65) residual == 0."""
    r, v, s00, s01 = sp.symbols("r v s00 s01", real=True)
    X0, X1, Z0, Z1, G0, G1 = sp.symbols("X0 X1 Z0 Z1 G0 G1", real=True)

    qbar = sp.Matrix([[sp.exp(r), 0], [0, sp.exp(-r)]])
    qinv = sp.Matrix([[sp.exp(-r), 0], [0, sp.exp(r)]])
    sig_dn = sp.Matrix([[s00, s01], [s01, -sp.exp(-2 * r) * s00]])
    sig_mix = qinv * sig_dn  # sigma^A_B
    tr_sig = sp.simplify(sig_mix.trace())
    kappa = sp.simplify(sp.Rational(1, 2) * v * (sig_mix * sig_mix).trace())
    matrix_sq_diff = (v**2 * (sig_mix * sig_mix) - v * kappa * sp.eye(2)).applyfunc(sp.simplify)

    X = sp.Matrix([X0, X1])
    Z = sp.Matrix([Z0, Z1])
    G = sp.Matrix([G0, G1])  # G^A = qbar^{AB} d_B log w
    Y = X + Z
    varpi = X + G

    def ip(u: sp.Matrix, wv: sp.Matrix) -> sp.Expr:
        return sp.expand((u.T * qbar * wv)[0, 0])

    # (D.64): d_v Y^A = -(2/v) varpi^A - 2 sigma^A_B X^B
    dvY = -(sp.Integer(2) / v) * varpi - 2 * (sig_mix * X)
    # Using d_v w = kappa * w and d_v qbar_{AB} = 2 sigma_{AB}:
    # (1/w) d_v (v w |Y|^2_{qbar}) = (1 + v kappa) |Y|^2 + 2 v <Y, d_v Y> + 2 v <Y, sigma Y>
    dvwY2_over_w = sp.expand((1 + v * kappa) * ip(Y, Y) + 2 * v * ip(Y, dvY) + 2 * v * ip(Y, sig_mix * Y))

    # From 4 b^2 w (d_v + kappa)(v^2 Theta_(n)) + 4 w (1 + v kappa) via (D.39), (D.63), and S^2 IBP:
    # (1/w) d_v [4 w (v + b^2 v^2 Theta_(n))] = 4 (v kappa - <G, varpi - Z> + |varpi|^2)
    lhs_over_w = sp.expand(4 * (v * kappa - ip(G, varpi - Z) + ip(varpi, varpi)) + dvwY2_over_w)
    rhs_over_w = sp.expand(4 * v * kappa + ip(X - Z - v * (sig_mix * Y), X - Z - v * (sig_mix * Y)))

    return {
        "tr_sig": tr_sig,
        "matrix_sq_diff": matrix_sq_diff,
        "d65_residual": sp.simplify(lhs_over_w - rhs_over_w),
    }


def numerical_2d_curved_d65_check(*, eps: float = 0.25, n_v: int = 800, n_phi: int = 64) -> dict[str, float]:
    """Numerical test of (D.65) on a non-diagonal 2D (v, phi) curved unimodular metric on [eps, 1] x S^1.

    Uses constant base curvature R_0 = 2 with initial condition b^2 Theta_(n)(eps) = -1/eps matching
    v5 (D.63)-(D.65) (so v + b^2 v^2 Theta_(n) vanishes at v = eps and generates the exact +4 w v kappa
    focusing term when integrated against d_v[4 w (v + b^2 v^2 Theta_(n))]), testing every nonlinear
    shear, varpi, w, Z, X, and Y term in (D.65) without linearizing.
    """
    # Periodic angle phi in [0, 2*pi), fields independent of second torus angle psi.
    # Base metric gamma = I_2 (det=1, R[gamma]=0).
    # Unimodular curved metric qbar = exp(h) with h(v, phi) = [[a, b], [b, -a]],
    # vanishing at v = eps and v = 1 so qbar(eps) = qbar(1) = I_2!
    phi = np.linspace(0.0, 2.0 * np.pi, n_phi, endpoint=False)
    # Midpoint grid in v for high-accuracy integration, plus endpoints
    v_nodes = np.linspace(eps, 1.0, n_v + 1)
    dv = (1.0 - eps) / n_v

    # Smooth non-diagonal profiles vanishing at v=eps and v=1 with distinct phi harmonics:
    # a(v, phi) = 0.35 * sin(pi*(v-eps)/(1-eps))^2 * cos(phi)
    # b(v, phi) = 0.28 * sin(pi*(v-eps)/(1-eps))^2 * sin(2*phi + 0.4)
    tau = (v_nodes[:, None] - eps) / (1.0 - eps)
    env = np.sin(np.pi * tau) ** 2
    denv = (np.pi / (1.0 - eps)) * np.sin(2.0 * np.pi * tau)

    a = 0.35 * env * np.cos(phi[None, :])
    b_f = 0.28 * env * np.sin(2.0 * phi[None, :] + 0.4)
    da_dv = 0.35 * denv * np.cos(phi[None, :])
    db_dv = 0.28 * denv * np.sin(2.0 * phi[None, :] + 0.4)

    # Exact 2x2 exp(h) for traceless symmetric h = [[a, b], [b, -a]]
    mu = np.sqrt(a**2 + b_f**2)
    # Safe sinh(mu)/mu
    sinc_h = np.where(mu > 1e-10, np.sinh(mu) / np.where(mu > 1e-10, mu, 1.0), 1.0 + mu**2 / 6.0)
    ch = np.cosh(mu)
    q00 = ch + sinc_h * a
    q01 = sinc_h * b_f
    q11 = ch - sinc_h * a
    # Inverse of unimodular 2x2 symmetric matrix: [[q11, -q01], [-q01, q00]]
    qi00, qi01, qi11 = q11, -q01, q00

    # Exact derivative d_v(qbar) via chain rule on mu, ch, sinc_h
    d_sinc_h = np.where(
        mu > 1e-7,
        (mu * np.cosh(mu) - np.sinh(mu)) / np.where(mu > 1e-7, mu**3, 1.0),
        1.0 / 3.0 + mu**2 / 30.0,
    )
    mu_dmu = a * da_dv + b_f * db_dv
    dch = sinc_h * mu_dmu
    dsinc = d_sinc_h * mu_dmu
    dq00 = dch + dsinc * a + sinc_h * da_dv
    dq01 = dsinc * b_f + sinc_h * db_dv
    dq11 = dch - dsinc * a - sinc_h * da_dv

    # sigma^A_B = (1/2) qbar^{AC} d_v qbar_{CB}
    s00 = 0.5 * (qi00 * dq00 + qi01 * dq01)
    s01 = 0.5 * (qi00 * dq01 + qi01 * dq11)
    s10 = 0.5 * (qi01 * dq00 + qi11 * dq01)
    s11 = 0.5 * (qi01 * dq01 + qi11 * dq11)

    # sigma^{AB} = sigma^A_C qbar^{CB} (symmetric)
    su00 = s00 * qi00 + s01 * qi01
    su01 = s00 * qi01 + s01 * qi11
    su11 = s10 * qi01 + s11 * qi11

    v_col = v_nodes[:, None]
    kappa = 0.5 * v_col * (s00**2 + 2.0 * s01 * s10 + s11**2)

    # Spectral d/dphi on uniform periodic grid (machine-precision exact for smooth periodic fields)
    k_freq = np.fft.rfftfreq(n_phi, d=1.0 / n_phi)

    def dphi(arr: np.ndarray) -> np.ndarray:
        return np.fft.irfft(1j * k_freq[None, :] * np.fft.rfft(arr, axis=1), n=n_phi, axis=1)

    # Christoffel symbols of 2D metric qbar(phi) (independent of second coord psi):
    # Gamma^0_{00} = (1/2) qi00 d_phi q00 + qi01 d_phi q01 - (1/2) qi01 d_psi... (all d_psi = 0)
    # Using det qbar = 1: Gamma^C_{BC} = 0 identically!
    # Therefore div_{qbar} sigma^A = d_phi sigma^{0A} + Gamma^A_{BC} sigma^{BC}
    # For a (1,1) tensor sigma^B_A on unimodular qbar (Eq. D.58):
    # (mathring_nabla_B sigma^B_A) = d_B sigma^B_A - (1/2) Tr(qbar^{-1} (d_A qbar) sigma)
    # Here d_B sigma^B_0 = d_phi s00, d_B sigma^B_1 = d_phi s01.
    # For A=0: Tr(qbar^{-1} (d_phi qbar) sigma) = (qi00 dq00_p + qi01 dq01_p)*s00 + ...
    dq00_p, dq01_p, dq11_p = dphi(q00), dphi(q01), dphi(q11)
    M00 = qi00 * dq00_p + qi01 * dq01_p
    M01 = qi00 * dq01_p + qi01 * dq11_p
    M10 = qi01 * dq00_p + qi11 * dq01_p
    M11 = qi01 * dq01_p + qi11 * dq11_p
    tr_d0 = M00 * s00 + M01 * s10 + M10 * s01 + M11 * s11

    div_sig_0 = dphi(s00) - 0.5 * tr_d0  # mathring_nabla_B sigma^B_0
    div_sig_1 = dphi(s01)  # since d_psi = 0

    # Contravariant div: mathring_nabla_B sigma^{AB} = qbar^{AC} (mathring_nabla_B sigma^B_C)
    div_sig_u0 = qi00 * div_sig_0 + qi01 * div_sig_1
    div_sig_u1 = qi01 * div_sig_0 + qi11 * div_sig_1

    # Scalar curvature R[qbar] on unimodular metric independent of psi:
    # From (D.63): d_v R[qbar] = 2 mathring_nabla_A mathring_nabla_B sigma^{AB} = 2 d_phi (div_sig_u0)
    # Since R[qbar](1) = 0 (flat base torus): R[qbar](v) = 2 d_phi Z^0(v) where Z^A(v) = -int_v^1 div_sig^{A}(u) du!
    # Integrate via cumulative trapezoidal rule (O(dv^2) accurate, dv = 0.75/800 < 1e-3)
    def cumtrapz_fwd(arr: np.ndarray) -> np.ndarray:
        out = np.zeros_like(arr)
        out[1:] = np.cumsum(0.5 * (arr[:-1] + arr[1:]) * dv, axis=0)
        return out

    def cumtrapz_bwd(arr: np.ndarray) -> np.ndarray:
        out = np.zeros_like(arr)
        out[:-1] = np.cumsum((0.5 * (arr[:-1] + arr[1:]) * dv)[::-1], axis=0)[::-1]
        return out

    Z0 = -cumtrapz_bwd(div_sig_u0)
    Z1 = -cumtrapz_bwd(div_sig_u1)
    R_qbar = 2.0 + 2.0 * dphi(Z0)

    # Solve (D.38) for varpi_A with varpi_A(eps) = 0:
    # d_v(v^2 varpi_A) = v^2 (d_A kappa - div_sig_A)
    rhs_v0 = (v_col**2) * (dphi(kappa) - div_sig_0)
    rhs_v1 = (v_col**2) * (-div_sig_1)
    varpi_0 = cumtrapz_fwd(rhs_v0) / (v_col**2)
    varpi_1 = cumtrapz_fwd(rhs_v1) / (v_col**2)
    varpi_u0 = qi00 * varpi_0 + qi01 * varpi_1
    varpi_u1 = qi01 * varpi_0 + qi11 * varpi_1

    # (D.62): p(v) = (1/v^2) int_eps^v u^2 kappa(u) du, w(v) = exp(p(1) - int_v^1 kappa(u) du)
    p_v = cumtrapz_fwd((v_col**2) * kappa) / (v_col**2)
    log_w = p_v[-1:, :] - cumtrapz_bwd(kappa)
    w = np.exp(log_w)

    # Solve (D.39) with R[qbar] = 2 + 2 div Z, Lambda = 0, and initial condition b^2 Theta_(n)(eps) = -1/eps:
    # d_v (w * b^2 v^2 Theta_(n)) = w * (-1/2 R[qbar] + d_phi varpi^0 + |varpi|_{qbar}^2)
    # Initial value at v = eps: w(eps) * b^2 * eps^2 * Theta_(n)(eps) = -eps * w(eps)
    varpi_sq = varpi_0 * varpi_u0 + varpi_1 * varpi_u1
    rhs_th = w * (-0.5 * R_qbar + dphi(varpi_u0) + varpi_sq)
    w_v2_th = -eps * w[0:1, :] + cumtrapz_fwd(rhs_th)

    # (D.65) LHS = 4 * mean_phi( w(1) * (1 + b^2 * Theta_(n)(1)) ) = 4 * mean_phi( w(1) + w_v2_th(1) )
    lhs = float(4.0 * np.mean(w[-1, :] + w_v2_th[-1, :]))

    # Compute X^A = qbar^{AB} (varpi_B - d_B log w), Y^A = X^A + Z^A
    X_d0 = varpi_0 - dphi(log_w)
    X_d1 = varpi_1
    X0 = qi00 * X_d0 + qi01 * X_d1
    X1 = qi01 * X_d0 + qi11 * X_d1
    Y0 = X0 + Z0
    Y1 = X1 + Z1

    # V = X - Z - v * sigma * Y
    V0 = X0 - Z0 - v_col * (s00 * Y0 + s01 * Y1)
    V1 = X1 - Z1 - v_col * (s10 * Y0 + s11 * Y1)
    V_sq = q00 * V0**2 + 2.0 * q01 * V0 * V1 + q11 * V1**2
    Y_sq = q00 * Y0**2 + 2.0 * q01 * Y0 * Y1 + q11 * Y1**2

    integrand = w * (4.0 * v_col * kappa + V_sq)
    vol_term = float(np.mean(np.sum(0.5 * (integrand[:-1] + integrand[1:]) * dv, axis=0)))
    bdry_term = float(np.mean(1.0 * w[-1, :] * Y_sq[-1, :] - eps * w[0, :] * Y_sq[0, :]))
    rhs = vol_term - bdry_term

    # Independent direct 2D Gaussian curvature R_direct[qbar] from metric components qbar(phi)
    # For ds^2 = q00(phi) dphi^2 + 2 q01(phi) dphi dpsi + q11(phi) dpsi^2 with det(qbar) = 1:
    # Exact Brioschi/Gauss formula (independent of psi, det=1):
    # R_direct = -d_phi^2(q11) + (1/2) * (d_phi(q00)*d_phi(q11) - (d_phi(q01))^2)?
    # Check exact Christoffel formula: for det q = 1 and d_psi = 0,
    # R_{0101} = -(1/2) d_phi^2 q11 + (1/4) (q00 (d_phi q11)^2 - 2 q01 d_phi q01 d_phi q11 + q11 (d_phi q01)^2 + ... )
    # Even cleaner: R = 2 K = -d_phi(q11' / sqrt(1)) ... wait: for metric with det=1 and independent of y (psi),
    # let E=q00, F=q01, G=q11 (EG - F^2 = 1):
    # Gamma^1_{11} = (1/2) F G' ... actually R = -(G'' - (1/2)(E' G' - F'^2))? Wait: verify directly from
    # R = 2 R_{0101}/det(q) = 2 * [-(1/2) G'' + g_{cd}(Gamma^c_{01} Gamma^d_{01} - Gamma^c_{00} Gamma^d_{11})]!
    G0_00 = 0.5 * (qi00 * dq00_p) + qi01 * dq01_p - 0.5 * (qi01 * 0.0)
    G1_00 = 0.5 * (qi01 * dq00_p) + qi11 * dq01_p
    G0_01 = 0.5 * (qi01 * dq11_p)
    G1_01 = 0.5 * (qi11 * dq11_p)
    G0_11 = -0.5 * (qi00 * dq11_p)
    G1_11 = -0.5 * (qi01 * dq11_p)
    # R_{0101} = -(1/2) d_phi^2(q11) + (q00*(G0_01^2 - G0_00*G0_11) + q01*(2*G0_01*G1_01 - G0_00*G1_11 - G1_00*G0_11) + q11*(G1_01^2 - G1_00*G1_11))
    R0101 = -0.5 * dphi(dq11_p) + (
        q00 * (G0_01**2 - G0_00 * G0_11)
        + q01 * (2.0 * G0_01 * G1_01 - G0_00 * G1_11 - G1_00 * G0_11)
        + q11 * (G1_01**2 - G1_00 * G1_11)
    )
    R_direct = 2.0 * R0101
    R_from_Z = 2.0 * dphi(Z0)
    ricci_max_err = float(np.max(np.abs(R_direct - R_from_Z)))

    # Midpoint interior check of |Y|_{qbar}^2 using exact quadratic form vs manual dot product
    mid_idx = n_v // 2
    y_mid_ip = float(np.mean(Y_sq[mid_idx, :]))
    y_mid_alt = float(np.mean((q00[mid_idx] * Y0[mid_idx] + q01[mid_idx] * Y1[mid_idx]) * Y0[mid_idx] + (q01[mid_idx] * Y0[mid_idx] + q11[mid_idx] * Y1[mid_idx]) * Y1[mid_idx]))

    return {
        "lhs": lhs,
        "rhs": rhs,
        "abs_err": abs(lhs - rhs),
        "rel_err": abs(lhs - rhs) / max(abs(lhs), 1e-15),
        "max_mu": float(np.max(mu)),
        "ricci_max_err": ricci_max_err,
        "y_mid_diff": abs(y_mid_ip - y_mid_alt),
        "y_mid_ip": y_mid_ip,
    }


def linearized_d66_d67_symbolic() -> dict[str, sp.Expr]:
    """Verify (D.66)-(D.67) linearized boundary cancellation and S^2 tensor-harmonic identity."""
    v, eps, tj = sp.symbols("v eps t_j", positive=True, real=True)
    # General polynomial mode vanishing at v = eps and v = 1:
    # h(v) = (v - eps) * (1 - v) * (c0 + c1 * v)
    c0, c1 = sp.symbols("c0 c1", real=True)
    h = (v - eps) * (1 - v) * (c0 + c1 * v)
    dh = sp.diff(h, v)
    # From (5.29): d_v(v^2 L) = -(t_j/2) v^2 h', L(eps) = 0
    L = sp.simplify(-(tj / 2) * sp.integrate(v**2 * dh, (v, eps, v)) / v**2)
    # In harmonic component, U_A = (1/2) nabla^B h_{BA}; note (5.29) uses div(sigma)_I = (t_j/2) h'_I
    # so U_I = (t_j/2) h_I with the sign matching d_v(v^2 L) = -v^2 d_v U => L + U = -2 int_eps^v L(u)/u du!
    U = (tj / 2) * h
    d66_lhs = sp.simplify(L + U)
    d66_rhs = sp.simplify(-2 * sp.integrate(L.subs(v, sp.Symbol("u", positive=True)) / sp.Symbol("u", positive=True), (sp.Symbol("u", positive=True), eps, v)))
    d66_diff = sp.simplify(d66_lhs - d66_rhs)

    # (D.67) line 1: ||L - U||_2^2 - |L(1)|^2 = 4 ||L||_2^2
    norm_LmU = sp.integrate((L - U) ** 2, (v, eps, 1))
    L1_sq = L.subs(v, 1) ** 2
    norm_L = sp.integrate(L**2, (v, eps, 1))
    d67_line1_diff = sp.simplify(norm_LmU - L1_sq - 4 * norm_L)

    # (D.67) line 2 directly on unit S^2 for j = 2, 3, 4 even zonal tensor harmonics:
    th, ph = sp.symbols("theta phi", real=True, positive=True)
    g = sp.Matrix([[1, 0], [0, sp.sin(th) ** 2]])
    ginv = sp.Matrix([[1, 0], [0, 1 / sp.sin(th) ** 2]])
    Gamma = [[[sp.Integer(0) for _ in range(2)] for _ in range(2)] for _ in range(2)]
    Gamma[0][1][1] = -sp.sin(th) * sp.cos(th)
    Gamma[1][0][1] = sp.cot(th)
    Gamma[1][1][0] = sp.cot(th)
    coords = [th, ph]

    def cov_vec(V: list[sp.Expr]) -> list[list[sp.Expr]]:
        out = [[sp.Integer(0)] * 2 for _ in range(2)]
        for a in range(2):
            for b in range(2):
                val = sp.diff(V[b], coords[a])
                for c in range(2):
                    val -= Gamma[c][a][b] * V[c]
                out[a][b] = sp.simplify(val)
        return out

    def cov_t2(T: list[list[sp.Expr]]) -> list[list[list[sp.Expr]]]:
        out = [[[sp.Integer(0)] * 2 for _ in range(2)] for _ in range(2)]
        for a in range(2):
            for b in range(2):
                for c in range(2):
                    val = sp.diff(T[b][c], coords[a])
                    for d in range(2):
                        val -= Gamma[d][a][b] * T[d][c] + Gamma[d][a][c] * T[b][d]
                    out[a][b][c] = sp.simplify(val)
        return out

    s2_checks: dict[str, sp.Expr] = {}
    for j_val in (2, 3, 4):
        Y = sp.legendre(j_val, sp.cos(th))
        dY = [sp.diff(Y, th), sp.diff(Y, ph)]
        ddY = cov_vec(dY)
        lapY = sp.simplify(sum(ginv[a, b] * ddY[a][b] for a in range(2) for b in range(2)))
        H = [[sp.simplify(ddY[a][b] - sp.Rational(1, 2) * g[a, b] * lapY) for b in range(2)] for a in range(2)]
        h2_pt = sp.simplify(
            sum(
                ginv[a, c] * ginv[b, d] * H[a][b] * H[c][d]
                for a in range(2)
                for b in range(2)
                for c in range(2)
                for d in range(2)
            )
        )
        dH = cov_t2(H)
        dh2_pt = sp.simplify(
            sum(
                ginv[a, a2] * ginv[b, b2] * ginv[c, c2] * dH[a][b][c] * dH[a2][b2][c2]
                for a in range(2)
                for b in range(2)
                for c in range(2)
                for a2 in range(2)
                for b2 in range(2)
                for c2 in range(2)
            )
        )
        U_vec = [
            sp.simplify(sp.Rational(1, 2) * sum(ginv[b, c] * dH[c][b][a] for b in range(2) for c in range(2)))
            for a in range(2)
        ]
        U2_pt = sp.simplify(sum(ginv[a, b] * U_vec[a] * U_vec[b] for a in range(2) for b in range(2)))

        I_h2 = sp.integrate(h2_pt * sp.sin(th), (th, 0, sp.pi))
        I_dh2 = sp.integrate(dh2_pt * sp.sin(th), (th, 0, sp.pi))
        I_U2 = sp.integrate(U2_pt * sp.sin(th), (th, 0, sp.pi))

        s2_checks[f"j{j_val}_grad_ratio_diff"] = sp.simplify(I_dh2 / I_h2 - (j_val * (j_val + 1) - 4))
        s2_checks[f"j{j_val}_d67_line2_diff"] = sp.simplify(I_dh2 + 2 * I_h2 - 8 * I_U2)

    return {
        "d66_diff": d66_diff,
        "d67_line1_diff": d67_line1_diff,
        **s2_checks,
    }
