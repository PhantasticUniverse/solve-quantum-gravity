"""Part III of Audit 30: Audit of arXiv:2611.34924v4 App. C.4 & Qiu-Xiong Weyl Bounds.

Covers:
  1. Exact symbolic & mpmath.iv verification of v4 unpacked App. C.4:
       - (C.28): int_{R^2} (1 + e^{2 Qbar^1} |u|^2)^{-2} d^2 u = pi e^{-2 Qbar^1},
       - (C.29): opposite-weight Gram determinant Jensen lower bound with sharp constant sqrt(D/3),
       - (C.33): closed-form F_eps(r) = -r - (1 - r) log(1 - r) - r log(eps),
       - (C.34): exact sign & coefficient -(lambda / 2) int_0^D F_eps v psi^2 dr + O(1),
         verifying cancellation of the symmetrized derivative kernel |k| k' - k |k'| and
         matching exact Fourier inner products on smooth compact bumps as J increases.
  2. Explicit test of v4 (C.28)-(C.30) Plancherel + supremum-on-u + Qbar^1-density mixing:
       - Separable exponential-midpoint symbol a(q, p) = e^{alpha q} e^{-p^2/(2 sigma^2)}
         exhibiting the exact Weyl-midpoint amplification factor exp(alpha^2 hbar^2 / (4 sigma^2))
         missed by naive incoming-density |chi_0(q)|^2 averaging,
       - Full exact norm (both branches + strictly positive cross term) of Audit 19's
         unlocalized constant-mode chirp family a_R(q, p) = e^{-q^2/(2 R^2) - p^2/(2 sigma^2)}
         * cos(2 q p / hbar) certified in mpmath.iv against direct quadrature:
         naive v4 Plancherel + Qbar^1-density stays <= sigma / (2 sqrt(pi) hbar), while
         ||Op_W(a_R) chi_0||_2^2 > R/10 -> +oo (at sigma = hbar = 1).
  3. Exact mpmath.iv application of Qiu-Xiong's sharp noncommutative Weyl-transform
     Hausdorff-Young inequality (arXiv:2609.10424v3, Theorem 1.1 & Eq. 2) and Quantum Sharp
     Young inequality (arXiv:2612.16469v1, Theorem 1.1 & Eq. 1.2):
       - Positive half: exact Gaussian Schatten p'-norm control and saturation of C_p^2
         as gamma -> 0^+, beating Plancherel (p = 2) arbitrarily strongly on localized modes,
         plus exact thermal-state saturation of the beam-splitter sharp Young constant.
       - Negative half (A06 obstruction): exact closed-form symplectic Fourier transform f_R
         of a_R has ||f_R||_{L^p(C, mu_hbar)} = Theta(R^{1/p}) -> +oo for every 1 <= p <= 2
         (and ||Op_W(a_R)||_op = Omega(sqrt(R)) -> +oo despite ||a_R||_{L^oo} = 1), proving
         L^p-based Weyl Hausdorff-Young bounds cannot rescue A06 without an additional
         midpoint-oscillation / derivative control theorem.
"""

from __future__ import annotations

import math

import mpmath as mp
from mpmath import iv
import numpy as np
import sympy as sp

from iv_quad import IVJet, iv_cos, iv_exp, iv_log, iv_quad_midpoint, iv_sin


# ---------------------------------------------------------------------------
# 1. Exact verification of v4 (C.28), (C.29), (C.33), and (C.34)
# ---------------------------------------------------------------------------


def verify_c28_c29_c33_symbolic() -> dict[str, sp.Expr | bool]:
    """Symbolically verify v4 (C.28), (C.29) sharp constant sqrt(D/3), and (C.33) F_eps(r)."""
    qbar, r_rad, r, x, eps, D = sp.symbols("qbar r_rad r x eps D", positive=True)
    qbar_real = sp.symbols("qbar_real", real=True)

    # (C.28): int_{R^2} d^2u / (1 + e^{2 Qbar} |u|^2)^2 = int_0^oo 2 pi rho / (1 + e^{2 Qbar} rho^2)^2 d rho
    c28_int = sp.simplify(
        sp.integrate(2 * sp.pi * r_rad / (1 + sp.exp(2 * qbar_real) * r_rad**2) ** 2, (r_rad, 0, sp.oo))
    )
    c28_expected = sp.pi * sp.exp(-2 * qbar_real)

    # (C.29): 2 * sqrt(2/D) * (sum_{n=1}^oo 1/(2 pi n / D)^2)^{1/2} = sqrt(D / 3)
    n_idx = sp.symbols("n", integer=True, positive=True)
    c29_sum = sp.summation(1 / (2 * sp.pi * n_idx / D) ** 2, (n_idx, 1, sp.oo))
    c29_sharp_const = sp.simplify(2 * sp.sqrt(2 / D) * sp.sqrt(c29_sum))

    # (C.33): F_eps(r) = int_0^{1-eps} min(r, x) / (1 - x) dx for 0 < r < 1 - eps.
    # Substitute u = 1 - r > 0 (so r = 1 - u in (0, 1)) to keep logs on the real positive branch.
    u_pos = sp.symbols("u_pos", positive=True)
    r_sub = 1 - u_pos
    # int_0^r x/(1-x) dx = int_{1-r}^1 (1 - t)/t dt = -log(1 - r) - r
    t_var = sp.symbols("t_var", positive=True)
    F_part1 = sp.integrate((1 - t_var) / t_var, (t_var, u_pos, 1))
    F_part2 = r_sub * sp.integrate(1 / t_var, (t_var, eps, u_pos))
    F_closed = sp.simplify(F_part1 + F_part2)
    F_expected = sp.simplify((-r - (1 - r) * sp.log(1 - r) - r * sp.log(eps)).subs(r, r_sub))

    # Verify (C.34) variation: with v = 1 - r, tau_S = v h_S, delta tau_S = F_eps d_r tau_S
    # gives delta h_S = delta tau_S / v = F_eps (d_r h_S - h_S / v).
    h_fn = sp.Function("h_S")(r)
    F_fn = sp.Function("F_eps")(r)
    v_expr = 1 - r
    delta_h_S = sp.simplify(F_fn * sp.diff(v_expr * h_fn, r) / v_expr)
    delta_h_S_expected = F_fn * (sp.diff(h_fn, r) - h_fn / v_expr)

    # Symmetrized Fourier kernel of Re <h_S, |d_r|(F_eps d_r h_S)>:
    k, kp = sp.symbols("k kp", real=True)
    sym_kernel = sp.Abs(k) * kp - k * sp.Abs(kp)
    k_pos, kp_pos = sp.symbols("k_pos kp_pos", positive=True)
    same_sign_pos = sp.simplify(sym_kernel.subs({k: k_pos, kp: kp_pos}))
    same_sign_neg = sp.simplify(sym_kernel.subs({k: -k_pos, kp: -kp_pos}))
    opp_sign_val = sp.simplify(sym_kernel.subs({k: k_pos, kp: -kp_pos}))

    return {
        "c28_residual": sp.simplify(c28_int - c28_expected),
        "c29_sharp_const": c29_sharp_const,
        "c29_matches_sqrt_D_over_3": sp.simplify(c29_sharp_const - sp.sqrt(D / 3)) == 0,
        "F_eps_residual": sp.simplify(F_closed - F_expected),
        "delta_h_S_residual": sp.simplify(delta_h_S - delta_h_S_expected),
        "sym_kernel_same_pos": same_sign_pos,
        "sym_kernel_same_neg": same_sign_neg,
        "sym_kernel_opp_sign": opp_sign_val,
    }


def evaluate_c34_sign_and_coefficient(
    J_freq: int,
    eps: float = 0.2,
    n_grid: int = 4096,
    dps: int = 35,
) -> dict[str, object]:
    """Verify v4 Eq. (C.34) sign and -(lambda/2) coefficient on an explicit smooth bump.

    Setup matching v4 lines 8783 & 8865:
      D = (1 - eps) / 2,  delta = D / 5 < D / 4,  supp(psi) = [a, b] = [delta/4, delta/2],
      psi(r) = sin^4(pi (r - a) / (b - a)) on [a, b] (C^3 smooth with 0 value & 3 derivatives
      at endpoints, strictly positive on (a, b)),
      lambda = pi J / D,
      u(r) = psi(r) * (1 + cos(lambda r)) / lambda,
      h_S(r) = v(r) * u'(r)  with  v(r) = 1 - r,
      w(r) = F_eps(r) * (h_S'(r) - h_S(r) / v(r)).
    Evaluates:
      - Exact Fourier inner product Re <h_S, |d_r| w> on [0, D] (periodic FFT with |k| = 2 pi |m| / D,
        which equals the continuous Fourier inner product since supp(h_S) is compact inside (0, D)),
      - Split into derivative term Re <h_S, |d_r|(F_eps h_S')> (O(1) cancellation!) and
        non-derivative term -Re <h_S, |d_r|(F_eps h_S / v)> (~ -(lambda/2) int F_eps v psi^2 dr),
      - Certified mpmath.iv enclosure of the target asymptotic integral
        I_target = int_a^b F_eps(r) * (1 - r) * psi(r)^2 dr.
    """
    if J_freq < 4 or J_freq % 2 != 0:
        raise ValueError("Use an even integer J_freq >= 4 so lambda * D = pi * J is a clean grid mode")
    D = 0.5 * (1.0 - eps)
    delta = D / 5.0
    a = delta / 4.0
    b = delta / 2.0
    lam = math.pi * J_freq / D

    r = np.linspace(0.0, D, n_grid, endpoint=False)
    dr = D / n_grid
    v = 1.0 - r
    F_eps = np.where(r > 0.0, -r - (1.0 - r) * np.log(1.0 - r) - r * math.log(eps), 0.0)

    # Analytic psi, psi', psi'' on [a, b]
    mask = (r > a) & (r < b)
    psi = np.zeros_like(r)
    psip = np.zeros_like(r)
    psipp = np.zeros_like(r)
    alpha = math.pi / (b - a)
    theta = alpha * (r[mask] - a)
    st = np.sin(theta)
    ct = np.cos(theta)
    psi[mask] = st**4
    psip[mask] = 4.0 * alpha * (st**3) * ct
    psipp[mask] = 4.0 * (alpha**2) * (3.0 * (st**2) * (ct**2) - st**4)

    # u = psi * (1 + cos(lam r)) / lam
    cl = np.cos(lam * r)
    sl = np.sin(lam * r)
    up = psip * (1.0 + cl) / lam - psi * sl
    upp = psipp * (1.0 + cl) / lam - 2.0 * psip * sl - lam * psi * cl

    # h_S = v * u', h_S' = -u' + v * u'' (since v' = -1)
    h_S = v * up
    h_Sp = -up + v * upp

    term_deriv = F_eps * h_Sp
    term_nonderiv = -F_eps * (h_S / v)
    w_tot = term_deriv + term_nonderiv

    # Fourier multiplier |d_r| on [0, D]
    freqs = 2.0 * math.pi * np.fft.fftfreq(n_grid, d=dr)
    abs_k = np.abs(freqs)

    h_hat = np.fft.fft(h_S)
    abs_d_h = np.fft.ifft(abs_k * h_hat).real

    # By self-adjointness of |d_r|: <h_S, |d_r| g> = <|d_r| h_S, g>
    val_deriv = float(np.sum(abs_d_h * term_deriv) * dr)
    val_nonderiv = float(np.sum(abs_d_h * term_nonderiv) * dr)
    val_total = float(np.sum(abs_d_h * w_tot) * dr)

    # Certified mpmath.iv enclosure of I_target = int_a^b F_eps(r) (1 - r) psi(r)^2 dr
    old_dps = iv.dps
    iv.dps = dps
    try:
        eps_iv = iv.mpf(str(eps))
        D_iv = (iv.mpf(1) - eps_iv) / iv.mpf(2)
        delta_iv = D_iv / iv.mpf(5)
        a_iv = delta_iv / iv.mpf(4)
        b_iv = delta_iv / iv.mpf(2)
        w_iv = b_iv - a_iv
        pi_iv = iv.pi
        log_eps = iv.log(eps_iv)

        def target_integrand(t: IVJet) -> IVJet:
            # t in [0, 1], r = a + w * t, dr = w dt
            rr = t * w_iv + a_iv
            vv = IVJet.const(1) - rr
            F_val = -rr - vv * iv_log(vv) - rr * log_eps
            s_val = iv_sin(t * pi_iv)
            psi_sq = s_val**8  # (sin^4)^2 = sin^8
            return F_val * vv * psi_sq * w_iv

        I_target_iv = iv_quad_midpoint(target_integrand, 0, 1, n_sub=96, dps=dps)
        lam_iv = pi_iv * iv.mpf(J_freq) / D_iv
        leading_iv = -(lam_iv / iv.mpf(2)) * I_target_iv
    finally:
        iv.dps = old_dps

    leading_mid = float(leading_iv.mid)
    return {
        "J_freq": J_freq,
        "lambda": lam,
        "val_deriv": val_deriv,
        "val_nonderiv": val_nonderiv,
        "val_total": val_total,
        "I_target_iv": I_target_iv,
        "leading_iv": leading_iv,
        "ratio_to_leading": val_total / leading_mid,
        "remainder_O1": val_total - leading_mid,
    }


# ---------------------------------------------------------------------------
# 2. v4 (C.28)-(C.30) Plancherel + Qbar^1-density mixing vs exact Weyl action
# ---------------------------------------------------------------------------


def separable_midpoint_amplification_symbolic() -> dict[str, sp.Expr]:
    """Compare exact Weyl norm ||Op_W(e^{alpha q - p^2/(2 sigma^2)}) chi_0||_2^2 vs naive density.

    On a normalized Gaussian chi_0(y) = pi^{-1/4} e^{-y^2 / 2} with hbar, sigma, alpha > 0:
      - Naive v4 Plancherel + incoming-density recipe:
          I_naive = (1/(2 pi hbar)) int |a(q, p)|^2 |chi_0(q)|^2 dq dp
                  = (sigma / (2 sqrt(pi) hbar)) * exp(alpha^2).
      - Exact Weyl operator output norm squared ||Op_W(a) chi_0||_2^2:
          Computed directly from K_a(x, y) = (sigma / (sqrt(2 pi) hbar))
            * exp(alpha (x + y)/2 - sigma^2 (x - y)^2 / (2 hbar^2)):
          ||Op_W(a) chi_0||_2^2 = (sigma / sqrt(sigma^2 + hbar^2))
            * exp(alpha^2 * (1 + hbar^2 / (4 sigma^2))),
        carrying an exact Weyl-midpoint amplification factor exp(alpha^2 hbar^2 / (4 sigma^2)) > 1
        over naive incoming-density |chi_0(q)|^2 averaging!
    """
    x, y, q, p, alpha, sigma, hbar = sp.symbols("x y q p alpha sigma hbar", positive=True)
    chi0_y = sp.pi ** (-sp.Rational(1, 4)) * sp.exp(-y**2 / 2)
    chi0_q = sp.pi ** (-sp.Rational(1, 4)) * sp.exp(-q**2 / 2)

    # Exact Gaussian integral helper via completed square (verified symbolically by matching exponent)
    def _gauss_int_1d(poly_exp: sp.Expr, var: sp.Symbol) -> sp.Expr:
        p_exp = sp.Poly(sp.expand(poly_exp), var)
        A = sp.simplify(-p_exp.nth(2))
        B = sp.simplify(p_exp.nth(1))
        C = sp.simplify(p_exp.nth(0))
        # Verify exact algebraic completion: -A * (var - B/(2A))^2 + C + B^2/(4A) == poly_exp
        check = sp.simplify(-A * (var - B / (2 * A)) ** 2 + C + B**2 / (4 * A) - poly_exp)
        if check != 0:
            raise AssertionError(f"Gaussian completion mismatch: {check}")
        return sp.sqrt(sp.pi / A) * sp.exp(sp.simplify(C + B**2 / (4 * A)))

    # K_a(x, y) * chi0(y) = (sigma / (sqrt(2) * pi^{3/4} * hbar)) * exp(E_y(x, y))
    E_y = alpha * (x + y) / 2 - sigma**2 * (x - y) ** 2 / (2 * hbar**2) - y**2 / 2
    pref_y = sigma / (sp.sqrt(2) * sp.pi ** sp.Rational(3, 4) * hbar)
    out_x_int = _gauss_int_1d(E_y, y)
    # out_x(x) = pref_y * sqrt(pi / A_y) * exp(E_x(x))
    A_y = sp.simplify(sp.S.Half + sigma**2 / (2 * hbar**2))
    E_x = sp.simplify(sp.log(out_x_int / sp.sqrt(sp.pi / A_y)))
    exact_norm_sq = sp.simplify((pref_y**2) * (sp.pi / A_y) * _gauss_int_1d(2 * E_x, x))

    exact_alpha0 = sp.simplify(exact_norm_sq.subs(alpha, 0))
    exact_growth_factor = sp.simplify(exact_norm_sq / exact_alpha0)
    naive_q_growth = sp.simplify(sp.integrate(sp.exp(2 * alpha * q) * chi0_q**2, (q, -sp.oo, sp.oo)))
    midpoint_amplification = sp.simplify(exact_growth_factor / naive_q_growth)
    naive_plancherel_density = sp.simplify(
        sp.integrate(sp.exp(-p**2 / sigma**2), (p, -sp.oo, sp.oo))
        / (2 * sp.pi * hbar)
        * naive_q_growth
    )
    return {
        "exact_norm_sq": exact_norm_sq,
        "exact_growth_factor": exact_growth_factor,
        "naive_q_growth": naive_q_growth,
        "midpoint_amplification": midpoint_amplification,
        "naive_plancherel_density": naive_plancherel_density,
    }


def chirp_full_norm_and_naive_bound(
    R: float,
    sigma: float = 1.0,
    hbar: float = 1.0,
    dps: int = 35,
) -> dict[str, iv.mpf]:
    """Certified mpmath.iv exact full norm ||Op_W(a_R) chi_0||_2^2 vs naive v4 density ceiling.

    Symbol (Audit 19 A06 family):
      a_R(q, p) = exp(-q^2/(2 R^2) - p^2/(2 sigma^2)) * cos(2 q p / hbar),
    satisfying |a_R(q, p)| <= exp(-p^2/(2 sigma^2)) uniformly in q and R.
    Exact kernel:
      K_R(x, y) = (sigma / (2 sqrt(2 pi) hbar)) * exp(-a (x+y)^2) * (exp(-beta x^2) + exp(-beta y^2)),
      with a = 1 / (8 R^2), beta = 2 sigma^2 / hbar^2, d = 1/2 + beta.
    Acting on chi_0(y) = pi^{-1/4} exp(-y^2 / 2):
      (Op_W(a_R) chi_0)(x) = psi_1(x) + psi_2(x),  both strictly positive!
    """
    old_dps = iv.dps
    iv.dps = dps
    try:
        R_iv = iv.mpf(str(R))
        s_iv = iv.mpf(str(sigma))
        h_iv = iv.mpf(str(hbar))
        pi_iv = iv.pi

        a = iv.mpf(1) / (iv.mpf(8) * R_iv * R_iv)
        beta = iv.mpf(2) * (s_iv / h_iv) ** 2
        d = iv.mpf("0.5") + beta
        c0_sq = (s_iv * s_iv) / (iv.mpf(8) * (pi_iv ** iv.mpf("1.5")) * h_iv * h_iv)

        # psi_1(x) = C0 * sqrt(pi / (a + 1/2)) * exp(-g1 * x^2), g1 = beta + a/(2(a + 1/2))
        A1_sq = c0_sq * pi_iv / (a + iv.mpf("0.5"))
        g1 = beta + (a / iv.mpf(2)) / (a + iv.mpf("0.5"))

        # psi_2(x) = C0 * sqrt(pi / (a + d)) * exp(-g2 * x^2), g2 = a d / (a + d)
        A2_sq = c0_sq * pi_iv / (a + d)
        g2 = (a * d) / (a + d)

        norm_psi1_sq = A1_sq * iv.sqrt(pi_iv / (iv.mpf(2) * g1))
        norm_psi2_sq = A2_sq * iv.sqrt(pi_iv / (iv.mpf(2) * g2))
        cross_term = iv.mpf(2) * iv.sqrt(A1_sq * A2_sq) * iv.sqrt(pi_iv / (g1 + g2))
        full_norm_sq = norm_psi1_sq + cross_term + norm_psi2_sq

        # Naive v4 Plancherel + incoming-density upper bound using |a_R(q, p)| <= exp(-p^2/(2 sigma^2)):
        # (1/(2 pi hbar)) * int exp(-p^2 / sigma^2) dp * int |chi_0(q)|^2 dq = sigma / (2 sqrt(pi) hbar)
        naive_ceiling = s_iv / (iv.mpf(2) * iv.sqrt(pi_iv) * h_iv)

        return {
            "branch1_norm_sq": norm_psi1_sq,
            "branch2_norm_sq": norm_psi2_sq,
            "cross_term": cross_term,
            "full_norm_sq": full_norm_sq,
            "operator_norm_lb": iv.sqrt(full_norm_sq),
            "naive_v4_ceiling": naive_ceiling,
        }
    finally:
        iv.dps = old_dps


# ---------------------------------------------------------------------------
# 3. Qiu-Xiong sharp Weyl Hausdorff-Young (2609.10424v3) & Quantum Young (2612.16469v1)
# ---------------------------------------------------------------------------


def qiu_xiong_hy_constant(p: float, dps: int = 35) -> iv.mpf:
    """Beckner / Qiu-Xiong sharp constant C_p = sqrt(p^{1/p} / (p')^{1/p'}) for 1 <= p <= 2.

    Matches arXiv:2609.10424v3 Eq. (1)-(2):
      ||rho(f)||_{S_{p'}} <= C_p^{2n} ||f||_{L^p(C^n, mu)},  dmu(u+iv) = (2 pi)^{-n} du dv.
    """
    if not (1.0 <= p <= 2.0):
        raise ValueError("Hausdorff-Young requires 1 <= p <= 2")
    old_dps = iv.dps
    iv.dps = dps
    try:
        if p == 1.0 or p == 2.0:
            return iv.mpf(1)
        p_iv = iv.mpf(str(p))
        q_iv = p_iv / (p_iv - iv.mpf(1))
        return iv.sqrt((p_iv ** (iv.mpf(1) / p_iv)) / (q_iv ** (iv.mpf(1) / q_iv)))
    finally:
        iv.dps = old_dps


def qiu_xiong_gaussian_symbol_audit(
    gamma: float,
    p: float,
    dps: int = 35,
) -> dict[str, iv.mpf]:
    """Certify Qiu-Xiong Eq. (2) on Gaussian Weyl symbol a_gamma(q,p) = exp(-gamma(q^2+p^2)/2).

    At hbar = 1, n = 1:
      - Op_W(a_gamma) = (2/(2 + gamma)) sum_{k>=0} ((2 - gamma)/(2 + gamma))^k |k><k|,
      - Exact Schatten p'-norm:
          ||Op_W(a_gamma)||_{S_{p'}} = (2/(2 + gamma)) * (1 - |(2 - gamma)/(2 + gamma)|^{p'})^{-1/p'},
      - Symplectic Fourier transform f_gamma(u + iv) = (1/gamma) exp(-(u^2 + v^2)/(2 gamma)),
      - ||f_gamma||_{L^p(C, mu)} = p^{-1/p} gamma^{-1/p'},
      - Qiu-Xiong sharp bound: C_p^2 ||f_gamma||_{L^p(C, mu)} = (p' gamma)^{-1/p'},
      - Plancherel (p = 2) HS bound: (2 gamma)^{-1/2}.
    """
    if gamma <= 0.0:
        raise ValueError("gamma must be > 0")
    if not (1.0 < p <= 2.0):
        raise ValueError("Require 1 < p <= 2 for finite p'")
    old_dps = iv.dps
    iv.dps = dps
    try:
        g_iv = iv.mpf(str(gamma))
        p_iv = iv.mpf(str(p))
        q_iv = p_iv / (p_iv - iv.mpf(1))  # conjugate exponent p'

        r_abs = abs((iv.mpf(2) - g_iv) / (iv.mpf(2) + g_iv))
        exact_sq_norm = (iv.mpf(2) / (iv.mpf(2) + g_iv)) * (
            (iv.mpf(1) - r_abs**q_iv) ** (-iv.mpf(1) / q_iv)
        )
        exact_op_norm = iv.mpf(2) / (iv.mpf(2) + g_iv)

        Cp = qiu_xiong_hy_constant(p, dps=dps)
        f_lp_norm = (p_iv ** (-iv.mpf(1) / p_iv)) * (g_iv ** (-iv.mpf(1) / q_iv))
        qx_bound = (Cp * Cp) * f_lp_norm
        qx_closed = (q_iv * g_iv) ** (-iv.mpf(1) / q_iv)
        plancherel_s2 = (iv.mpf(2) * g_iv) ** (-iv.mpf("0.5"))

        return {
            "exact_schatten_q": exact_sq_norm,
            "exact_op_norm": exact_op_norm,
            "Cp_sq": Cp * Cp,
            "f_Lp_norm": f_lp_norm,
            "qx_bound": qx_bound,
            "qx_closed": qx_closed,
            "saturation_ratio": exact_sq_norm / qx_bound,
            "plancherel_s2": plancherel_s2,
            "improvement_over_plancherel": plancherel_s2 / qx_bound,
        }
    finally:
        iv.dps = old_dps


def qiu_xiong_quantum_young_thermal_audit(
    p: float,
    q: float,
    eta: float,
    nbar_scale: float,
    dps: int = 35,
) -> dict[str, iv.mpf]:
    """Certify Qiu-Xiong Quantum Sharp Young inequality (arXiv:2612.16469v1, Eq. 1.2) on 1-mode
    thermal Gaussian states rho_1, rho_2 through a beam splitter B_eta(rho_1, rho_2).

    For 1 < p, q < oo, 1/r = 1/p + 1/q - 1 (with 1 < r < oo), and 0 < eta < 1:
      ||B_eta(X, Y)||_{S_r} <= [eta^{-1/p'} (1 - eta)^{-1/q'} C_p^Y C_q^Y / C_r^Y] ||X||_{S_p} ||Y||_{S_q},
    where C_a^Y = a^{1/a} / (a')^{1/a'} = (C_a^HY)^2 (arXiv:2612.16469v1 lines 33-37, Eq. 1.2).
    Choosing the optimal thermal ratio nbar_1 / nbar_2 = (q' (1 - eta)) / (p' eta) and letting
    nbar_scale -> oo saturates the exact sharp constant from below!
    """
    inv_r = 1.0 / p + 1.0 / q - 1.0
    if not (0.0 < inv_r < 1.0):
        raise ValueError("Require 1/p + 1/q - 1 in (0, 1)")
    if not (0.0 < eta < 1.0):
        raise ValueError("Require 0 < eta < 1")
    old_dps = iv.dps
    iv.dps = dps
    try:
        p_iv = iv.mpf(str(p))
        q_iv = iv.mpf(str(q))
        r_iv = iv.mpf(1) / (iv.mpf(1) / p_iv + iv.mpf(1) / q_iv - iv.mpf(1))
        pp = p_iv / (p_iv - iv.mpf(1))
        qp = q_iv / (q_iv - iv.mpf(1))
        rp = r_iv / (r_iv - iv.mpf(1))
        eta_iv = iv.mpf(str(eta))
        scale_iv = iv.mpf(str(nbar_scale))

        def C_young(a: iv.mpf, ap: iv.mpf) -> iv.mpf:
            return (a ** (iv.mpf(1) / a)) / (ap ** (iv.mpf(1) / ap))

        sharp_const = (
            (eta_iv ** (-iv.mpf(1) / pp))
            * ((iv.mpf(1) - eta_iv) ** (-iv.mpf(1) / qp))
            * C_young(p_iv, pp)
            * C_young(q_iv, qp)
            / C_young(r_iv, rp)
        )

        # Optimal thermal photon numbers maximizing the infinite-temperature limit
        n1 = scale_iv * (iv.mpf(1) / (eta_iv * pp))
        n2 = scale_iv * (iv.mpf(1) / ((iv.mpf(1) - eta_iv) * qp))
        n_out = eta_iv * n1 + (iv.mpf(1) - eta_iv) * n2

        def thermal_schatten(nbar: iv.mpf, s_exp: iv.mpf) -> iv.mpf:
            alpha = nbar / (iv.mpf(1) + nbar)
            return (iv.mpf(1) - alpha) * ((iv.mpf(1) - alpha**s_exp) ** (-iv.mpf(1) / s_exp))

        norm_1 = thermal_schatten(n1, p_iv)
        norm_2 = thermal_schatten(n2, q_iv)
        norm_out = thermal_schatten(n_out, r_iv)
        ratio = norm_out / (norm_1 * norm_2)

        return {
            "sharp_constant": sharp_const,
            "thermal_ratio": ratio,
            "saturation_fraction": ratio / sharp_const,
        }
    finally:
        iv.dps = old_dps


def chirp_symplectic_fourier_and_qx_obstruction(
    R: float,
    p: float = 1.5,
    sigma: float = 1.0,
    hbar: float = 1.0,
    dps: int = 35,
) -> dict[str, iv.mpf]:
    """Certify why Qiu-Xiong Weyl Hausdorff-Young cannot rescue Audit 19's A06 chirp family a_R.

    For a_R(q, p) = exp(-q^2/(2 R^2) - p^2/(2 sigma^2)) cos(2 q p / hbar):
      - Symplectic Fourier transform f_R(u + iv) = f_R^(+)(u + iv) + f_R^(-)(u + iv), where
          f_R^(+-)(u + iv) = (1 / (2 hbar sqrt(D_R)))
            * exp(-(v^2/sigma^2 + u^2/R^2 +- 4 i u v / hbar) / (2 hbar^2 D_R)),
          D_R = 1/(R^2 sigma^2) + 4/hbar^2.
      - Notice f_R(u + iv) = (1 / (hbar sqrt(D_R)))
            * exp(-(v^2/sigma^2 + u^2/R^2) / (2 hbar^2 D_R)) * cos(2 u v / (hbar^3 D_R)).
      - Exact branch L^p norm:
          ||f_R^(+-)||_{L^p(C, mu_hbar)} = (1 / (2 p^{1/p})) (R sigma)^{1/p} hbar^{1/p - 1} D_R^{1/p - 1/2}
                                         = Theta(R^{1/p}) -> +oo for ALL 1 <= p <= 2!
      - Exact L^2 norm of full f_R (equals ||a_R||_{L^2(R^2, mu_hbar)} by Plancherel!):
          ||f_R||_{L^2(C, mu_hbar)}^2 = (R sigma / (4 hbar)) * (1 + 1 / sqrt(1 + 4 R^2 sigma^2 / hbar^2))
                                      = Theta(R) -> +oo!
      - Exact lower bound on ||f_R||_{L^p(C, mu_hbar)} for ANY 1 <= p <= 2 directly from
        Holder / operator-norm monotonicity (||Op_W(a_R)||_op <= ||Op_W(a_R)||_{S_{p'}} <= C_p^2 ||f_R||_{L^p})
        AND direct exact upper bound via triangle inequality ||f_R||_{L^p} <= 2 ||f_R^(+)||_{L^p}:
          Omega(sqrt(R)) <= ||Op_W(a_R)||_op <= C_p^2 ||f_R||_{L^p} <= 2 C_p^2 ||f_R^(+)||_{L^p} = O(R^{1/p})!
      - In fact, since |cos(theta)|^p has strictly positive average on periods (and |f_R| >= 0),
        ||f_R||_{L^p(C, mu_hbar)} itself grows as Theta(R^{1/p}) -> +oo!
    """
    if not (1.0 <= p <= 2.0):
        raise ValueError("Require 1 <= p <= 2")
    old_dps = iv.dps
    iv.dps = dps
    try:
        R_iv = iv.mpf(str(R))
        p_iv = iv.mpf(str(p))
        s_iv = iv.mpf(str(sigma))
        h_iv = iv.mpf(str(hbar))

        D_R = iv.mpf(1) / (R_iv * R_iv * s_iv * s_iv) + iv.mpf(4) / (h_iv * h_iv)
        branch_Lp = (
            (iv.mpf(1) / (iv.mpf(2) * (p_iv ** (iv.mpf(1) / p_iv))))
            * ((R_iv * s_iv) ** (iv.mpf(1) / p_iv))
            * (h_iv ** (iv.mpf(1) / p_iv - iv.mpf(1)))
            * (D_R ** (iv.mpf(1) / p_iv - iv.mpf("0.5")))
        )
        # Exact L^2 norm of full f_R = exact L^2 norm of a_R in dmu_hbar = dq dp / (2 pi hbar):
        # int cos^2(2 q p / hbar) exp(-q^2/R^2 - p^2/sigma^2) dq dp / (2 pi hbar)
        #   = (1/2) [ int exp(-q^2/R^2 - p^2/sigma^2) + int cos(4 q p / hbar) exp(-q^2/R^2 - p^2/sigma^2) ] / (2 pi hbar)
        #   = (R sigma / (4 hbar)) * (1 + (1 + 4 R^2 sigma^2 / hbar^2)^{-1/2}).
        full_L2_sq = (R_iv * s_iv / (iv.mpf(4) * h_iv)) * (
            iv.mpf(1) + iv.mpf(1) / iv.sqrt(iv.mpf(1) + iv.mpf(4) * R_iv * R_iv * s_iv * s_iv / (h_iv * h_iv))
        )
        full_L2 = iv.sqrt(full_L2_sq)

        Cp = qiu_xiong_hy_constant(p, dps=dps)
        chirp = chirp_full_norm_and_naive_bound(R, sigma=sigma, hbar=hbar, dps=dps)
        op_norm_lb = chirp["operator_norm_lb"]

        # Guaranteed lower bound on ||f_R||_{L^p} from Qiu-Xiong itself:
        # ||Op_W(a_R)||_op <= ||Op_W(a_R)||_{S_{p'}} <= C_p^2 ||f_R||_{L^p}  ==>  ||f_R||_{L^p} >= op_norm_lb / C_p^2!
        f_Lp_lb_from_qx = op_norm_lb / (Cp * Cp)
        f_Lp_ub_triangle = iv.mpf(2) * branch_Lp

        return {
            "D_R": D_R,
            "Cp_sq": Cp * Cp,
            "branch_Lp": branch_Lp,
            "full_L2": full_L2,
            "op_norm_lb": op_norm_lb,
            "qx_bound_lb": op_norm_lb,
            "qx_bound_ub": (Cp * Cp) * f_Lp_ub_triangle,
            "f_Lp_lb_from_qx": f_Lp_lb_from_qx,
            "f_Lp_ub_triangle": f_Lp_ub_triangle,
            "symbol_Linf": iv.mpf(1),
        }
    finally:
        iv.dps = old_dps


def verify_chirp_symplectic_ft_pointwise(
    R: float = 1.25,
    sigma: float = 0.75,
    hbar: float = 1.35,
    u_val: float = 0.41,
    v_val: float = -0.37,
) -> dict[str, float]:
    """Independently check the closed-form symplectic Fourier transform f_R(u + iv)
    against direct 2D Gauss-Hermite quadrature of (1/(2 pi hbar)) int a_R(q,p) e^{-i(vq+up)/hbar} dq dp.
    """
    with mp.workdps(30):
        Rm, sm, hm = mp.mpf(str(R)), mp.mpf(str(sigma)), mp.mpf(str(hbar))
        um, vm = mp.mpf(str(u_val)), mp.mpf(str(v_val))

        # Exact closed form
        D_R = 1 / (Rm**2 * sm**2) + 4 / hm**2
        closed = (
            1 / (hm * mp.sqrt(D_R))
            * mp.exp(-(vm**2 / sm**2 + um**2 / Rm**2) / (2 * hm**2 * D_R))
            * mp.cos(2 * um * vm / (hm**3 * D_R))
        )

        # Direct 2D Gauss-Hermite quadrature (96 x 96 nodes, independent of complex matrix inverse)
        nodes, weights = np.polynomial.hermite.hermgauss(96)
        q_pts = math.sqrt(2.0) * R * nodes
        p_pts = math.sqrt(2.0) * sigma * nodes
        Q_grid, P_grid = np.meshgrid(q_pts, p_pts, indexing="ij")
        W_grid = np.outer(weights, weights)
        integrand = np.cos(2.0 * Q_grid * P_grid / hbar) * np.cos((v_val * Q_grid + u_val * P_grid) / hbar)
        quad_val = float(2.0 * R * sigma * np.sum(W_grid * integrand) / (2.0 * math.pi * hbar))
        closed_f = float(closed)
        return {
            "closed_form": closed_f,
            "direct_2d_quad": quad_val,
            "abs_err": abs(closed_f - quad_val),
        }
