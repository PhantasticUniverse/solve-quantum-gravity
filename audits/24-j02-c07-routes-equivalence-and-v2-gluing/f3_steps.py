"""Audit 24 (J02), Part I.A: the algebraic, Gaussian and positivity steps of v2 App. F.3 (pp. 96-98), with the
Sec. 5.3 and App. D.2-D.3 identities they use, re-derived independently.

Chandrasekaran numbers are v2 (arXiv:2611.34924v2).  App. F and Sec. 7.3 are new in v2.

  * (F.14): Wigner function of the one-quantum packet a^dag(v)|Omega> and the constant 5;
  * (F.15): the Cauchy-Schwarz estimate, plus the sharp envelope m (1 + 2 log(1/m)) over 0 <= f <= 1;
  * (C.15) -> (F.16): the resolvent wavefunction Psi_L = L (L + u)^-1 psi and the Markov step;
  * (F.17a), (F.17d): excluded-component bounds for a clock projection commuting with the boost;
  * (5.33d)-(5.34), (D.21), (F.17c): the one-loop boost ratio and the value c_perp / (16 d^2) at eta = log 3;
  * (D.20), (F.17f): the Gaussian sin-sin expectation and its j -> 0 limit;
  * (D.49): Cauchy-Schwarz lower bound on the regular one-loop replica ratio.
"""

from __future__ import annotations

from fractions import Fraction

import numpy as np
import sympy as sp

# ---------------------------------------------------------------------------
# (F.14): one-quantum Wigner function and the constant 5
# ---------------------------------------------------------------------------


def wigner_transform(psi: sp.Expr, x: sp.Symbol, p: sp.Symbol, hbar: sp.Symbol) -> sp.Expr:
    """W(x, p) = (pi hbar)^-1 int psi(x + y) psi(x - y) exp(2 i p y / hbar) dy for a real wavefunction psi(x)."""
    y = sp.Symbol("y", real=True)
    integrand = psi.subs(x, x + y) * psi.subs(x, x - y) * sp.exp(2 * sp.I * p * y / hbar)
    return sp.simplify(sp.integrate(integrand, (y, -sp.oo, sp.oo)) / (sp.pi * hbar))


def one_mode_states(x: sp.Symbol, delta: sp.Symbol) -> tuple[sp.Expr, sp.Expr]:
    """Gaussian of position variance delta^2 (centred, zero mean momentum) and a^dag applied to it.

    a = x / (2 delta) + delta d/dx, so a^dag psi0 = (x / delta) psi0 with unit norm."""
    psi0 = (2 * sp.pi * delta**2) ** sp.Rational(-1, 4) * sp.exp(-(x**2) / (4 * delta**2))
    return psi0, (x / delta) * psi0


def alpha_squared_one_mode(x: sp.Symbol, p: sp.Symbol, delta: sp.Symbol, hbar: sp.Symbol) -> sp.Expr:
    """|alpha|^2 for (F.14a) with a single mode and v = 1: alpha = x / (2 delta) + i delta p / hbar."""
    return x**2 / (4 * delta**2) + delta**2 * p**2 / hbar**2


def gaussian_expectation(expr: sp.Expr, variables: list[sp.Symbol], variances: list[sp.Expr]) -> sp.Expr:
    """E[expr] for independent centred normal variables, from the moments E z^k = (k - 1)!! sigma^k."""
    poly = sp.Poly(sp.expand(expr), *variables)
    total = sp.Integer(0)
    for monom, coeff in poly.terms():
        term = coeff
        for k, var in zip(monom, variances):
            if k % 2:
                term = sp.Integer(0)
                break
            term *= sp.factorial2(k - 1) * var ** sp.Rational(k, 2)
        total += term
    return sp.simplify(total)


def f14_packet_moments(n_modes: int) -> tuple[sp.Expr, sp.Expr, sp.Expr, list[sp.Symbol]]:
    """E[4|alpha|^2 - 1] and E[(4|alpha|^2 - 1)^2] under the Gaussian (C.16a) for alpha of (F.14a).

    Uses the centred quadratures x_j = q_j - q_j^0 (variance Delta_j^2) and k_j = p_j - p_j^0 (variance
    hbar^2 / (4 Delta_j^2)); v_j = a_j + i b_j are free reals.  Returns (first, second, |v|^2, [a, b])."""
    hbar = sp.Symbol("hbar", positive=True)
    deltas = sp.symbols(f"Delta1:{n_modes + 1}", positive=True)
    xs = sp.symbols(f"x1:{n_modes + 1}", real=True)
    ks = sp.symbols(f"k1:{n_modes + 1}", real=True)
    av = sp.symbols(f"a1:{n_modes + 1}", real=True)
    bv = sp.symbols(f"b1:{n_modes + 1}", real=True)
    u = [xj / (2 * dj) for xj, dj in zip(xs, deltas)]
    w = [dj * kj / hbar for kj, dj in zip(ks, deltas)]
    re_alpha = sum(a * uj - b * wj for a, b, uj, wj in zip(av, bv, u, w))
    im_alpha = sum(b * uj + a * wj for a, b, uj, wj in zip(av, bv, u, w))
    four_alpha2 = 4 * (re_alpha**2 + im_alpha**2)
    variables = list(xs) + list(ks)
    variances = [dj**2 for dj in deltas] + [hbar**2 / (4 * dj**2) for dj in deltas]
    first = gaussian_expectation(four_alpha2 - 1, variables, variances)
    second = gaussian_expectation((four_alpha2 - 1) ** 2, variables, variances)
    norm2 = sum(a**2 + b**2 for a, b in zip(av, bv))
    return first, second, norm2, list(av) + list(bv)


# ---------------------------------------------------------------------------
# (F.15): Cauchy-Schwarz versus the sharp bathtub envelope
# ---------------------------------------------------------------------------


def f15_cauchy_schwarz_bound(m: float) -> float:
    """(F.15): |int W_1 f0| <= (5 int W_Omega f0)^(1/2) for 0 <= f0 <= 1, with m = int W_Omega f0."""
    return float(np.sqrt(5.0 * m))


def f15_sharp_envelope(m: sp.Expr | float):
    """sup over 0 <= f <= 1 with int W_Omega f = m of int W_1 f = m (1 + 2 log(1/m)).

    Under W_Omega, R = 2 |alpha|^2 is Exp(1) and W_1 / W_Omega = 2R - 1; the supremum is attained by the
    indicator of {R >= log(1/m)} (Neyman-Pearson / bathtub)."""
    if isinstance(m, sp.Expr):
        return m * (1 + 2 * sp.log(1 / m))
    return m * (1.0 + 2.0 * np.log(1.0 / m))


def f15_lower_envelope(m: float) -> float:
    """inf over the same class: attained by the indicator of {R <= -log(1 - m)}: m + 2 (1 - m) log(1 - m)."""
    return m + 2.0 * (1.0 - m) * np.log1p(-m)


def bathtub_value(step_values: np.ndarray, edges: np.ndarray) -> tuple[float, float]:
    """For f = sum_i step_values[i] 1[edges[i] <= R < edges[i+1]] (R ~ Exp(1), last edge may be inf), return
    (int W_Omega f, int W_1 f) = (E f(R), E (2R - 1) f(R)) in closed form."""
    lo, hi = edges[:-1], edges[1:]
    mass = np.exp(-lo) - np.exp(-hi)
    # int_lo^hi (2r - 1) e^-r dr = (2 lo + 1) e^-lo - (2 hi + 1) e^-hi
    hi_finite = np.where(np.isinf(hi), 0.0, hi)
    first = (2 * lo + 1) * np.exp(-lo) - np.where(np.isinf(hi), 0.0, (2 * hi_finite + 1) * np.exp(-hi_finite))
    return float(step_values @ mass), float(step_values @ first)


# ---------------------------------------------------------------------------
# (C.15) -> (F.16): resolvent wavefunction and the Markov step
# ---------------------------------------------------------------------------


def resolvent_wavefunction_data(probs: list[Fraction], readings: list[Fraction], L: Fraction, ell: Fraction) -> dict:
    """Exact spectral data for Psi_L = L (L + u)^-1 psi with psi in the closed form domain (P_M psi = psi).

    probs[k] = ||1_{u_k}(clock) psi||^2, readings u_k >= 0.  Returns the (C.15) quantities and the excluded
    norms entering (F.16) for the projection P_D = 1_[0, ell](clock)."""
    overlap = sum((p * L / (L + u) for p, u in zip(probs, readings)), Fraction(0))
    dist2 = sum((p * (u / (L + u)) ** 2 for p, u in zip(probs, readings)), Fraction(0))
    form = sum((p * u * (L / (L + u)) ** 2 for p, u in zip(probs, readings)), Fraction(0))
    excl_psi = sum((p for p, u in zip(probs, readings) if u > ell), Fraction(0))
    excl_psi_l = sum((p * (L / (L + u)) ** 2 for p, u in zip(probs, readings) if u > ell), Fraction(0))
    return {
        "overlap": overlap,
        "dist2": dist2,
        "form": form,
        "excluded_psi": excl_psi,
        "excluded_psi_L": excl_psi_l,
    }


def f16_bound(overlap: Fraction, L: Fraction, ell: Fraction, markov_constant: Fraction) -> float:
    """(F.16) with Markov constant 1/2 as printed, or 1/4 (sharp): (1 - <psi|Psi_L>)^1/2 + (k L / ell)^1/2."""
    return float(np.sqrt(float(1 - overlap)) + np.sqrt(float(markov_constant * L / ell)))


# ---------------------------------------------------------------------------
# (F.17a), (F.17d): excluded components under a boost commuting with P_D
# ---------------------------------------------------------------------------


def f17a_defect(psi: np.ndarray, boost: np.ndarray, proj: np.ndarray) -> tuple[complex, complex]:
    """<psi|B|psi> - <psi|P B P|psi> and <(1-P) psi| B (1-P) psi>; equal when [B, P] = 0."""
    lhs = np.vdot(psi, boost @ psi) - np.vdot(psi, proj @ boost @ proj @ psi)
    exc = psi - proj @ psi
    return complex(lhs), complex(np.vdot(exc, boost @ exc))


def f17d_defect(psi_l: np.ndarray, psi_r: np.ndarray, psi_r_eta: np.ndarray, proj: np.ndarray) -> complex:
    """<psi_L| (1 - P_D) (|psi_R,eta> - |psi_R>), the part of the boost change omitted by P_D."""
    comp = np.eye(proj.shape[0]) - proj
    return complex(np.vdot(comp @ psi_l, comp @ (psi_r_eta - psi_r)))


# ---------------------------------------------------------------------------
# (5.33d)-(5.34), (D.21), (F.17c): one-loop boost ratio
# ---------------------------------------------------------------------------


def vacuum_shear_correlator(u: sp.Expr, u_prime: sp.Expr, c_perp: sp.Expr) -> sp.Expr:
    """(5.33d): G_sigma,0(u, u') = -c_perp / (u - u')^2 in the freely falling vacuum."""
    return -c_perp / (u - u_prime) ** 2


def boost_ratio(eta: sp.Expr) -> sp.Expr:
    """(5.34): e^eta G(-d, e^eta d) / G(-d, d)."""
    d, c = sp.symbols("d c_perp", positive=True)
    return sp.simplify(sp.exp(eta) * vacuum_shear_correlator(-d, sp.exp(eta) * d, c) / vacuum_shear_correlator(-d, d, c))


def boosted_change(eta: sp.Expr, d: sp.Symbol, c_perp: sp.Symbol) -> sp.Expr:
    """One-loop Delta_eta G_LR = e^eta G(-d, e^eta d) - G(-d, d), the change behind (F.17c)."""
    return sp.simplify(
        sp.exp(eta) * vacuum_shear_correlator(-d, sp.exp(eta) * d, c_perp) - vacuum_shear_correlator(-d, d, c_perp)
    )


def d21_left_side(eta: sp.Expr, d: sp.Symbol, c_perp: sp.Symbol) -> sp.Expr:
    """(D.21) under the hypothesis that the boost preserves G_sigma: then only the vacuum terms survive,
    d^2 [ -G0(-d, d) + e^eta G0(-d, e^eta d) ]."""
    return sp.simplify(
        d**2
        * (
            -vacuum_shear_correlator(-d, d, c_perp)
            + sp.exp(eta) * vacuum_shear_correlator(-d, sp.exp(eta) * d, c_perp)
        )
    )


# ---------------------------------------------------------------------------
# (D.20), (F.17f): Gaussian sin-sin expectation
# ---------------------------------------------------------------------------


def d20_closed_form(jl, jr, g_ll, g_rr, g_lr):
    """(D.20): <0| sin(jL sigma_L) sin(jR sigma_R) |0> = exp[-(jL^2 G_LL + jR^2 G_RR)/2] sinh(jL jR G_LR)."""
    if isinstance(jl, sp.Expr) or isinstance(g_lr, sp.Expr):
        return sp.exp(-(jl**2 * g_ll + jr**2 * g_rr) / 2) * sp.sinh(jl * jr * g_lr)
    return float(np.exp(-(jl**2 * g_ll + jr**2 * g_rr) / 2) * np.sinh(jl * jr * g_lr))


def d20_from_characteristic_function(jl, jr, g_ll, g_rr, g_lr) -> sp.Expr:
    """sin a sin b = (cos(a - b) - cos(a + b)) / 2 and E cos(s X + t Y) = exp(-(s^2 GLL + 2 s t GLR + t^2 GRR)/2)."""
    def ecos(s, t):
        return sp.exp(-(s**2 * g_ll + 2 * s * t * g_lr + t**2 * g_rr) / 2)

    return (ecos(jl, -jr) - ecos(jl, jr)) / 2


def d20_gauss_hermite(jl: float, jr: float, g_ll: float, g_rr: float, g_lr: float, order: int = 80) -> float:
    """Independent 2D Gauss-Hermite quadrature of E sin(jL X) sin(jR Y) for (X, Y) ~ N(0, [[GLL, GLR], [GLR, GRR]])."""
    nodes, weights = np.polynomial.hermite.hermgauss(order)
    chol = np.linalg.cholesky(np.array([[g_ll, g_lr], [g_lr, g_rr]]))
    z1, z2 = np.meshgrid(np.sqrt(2.0) * nodes, np.sqrt(2.0) * nodes, indexing="ij")
    wgt = np.outer(weights, weights) / np.pi
    xs = chol[0, 0] * z1
    ys = chol[1, 0] * z1 + chol[1, 1] * z2
    return float(np.sum(wgt * np.sin(jl * xs) * np.sin(jr * ys)))


# ---------------------------------------------------------------------------
# (D.49): regular one-loop replica ratio
# ---------------------------------------------------------------------------


def regular_replica_ratio(areas: list[int], area_weights: list[Fraction], kernels: list[list[sp.Expr]]) -> tuple:
    """(D.48)-(D.49) on a discrete area measure: Z1 = sum_s mu_s sum_a k_a(s), Z2cyc = sum_s mu_s e^-s sum_a k_a^2.

    Returns (R2 = Z2cyc / Z1^2, Cauchy-Schwarz bound 1 / sum_s mu_s e^s d(s))."""
    z1 = sum(mu * sum(ks) for mu, ks in zip(area_weights, kernels))
    z2 = sum(mu * sp.exp(-s) * sum(k**2 for k in ks) for s, mu, ks in zip(areas, area_weights, kernels))
    bound = 1 / sum(mu * sp.exp(s) * len(ks) for s, mu, ks in zip(areas, area_weights, kernels))
    return sp.simplify(z2 / z1**2), bound
