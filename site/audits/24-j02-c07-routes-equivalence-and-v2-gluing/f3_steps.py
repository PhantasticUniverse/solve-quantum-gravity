"""Audit 24 (J02), Part I.A: the algebraic, Gaussian and positivity steps of v2 App. F.3 (pp. 96-98), with the
Sec. 5.3 and App. C-D identities they use, re-derived independently.

Chandrasekaran numbers are v2 (arXiv:2611.34924v2).  App. F and Sec. 7.3 are new in v2.

  * (F.13)-(F.14): Wigner function of the one-quantum packet sum_j v_j a_j^dag |Omega> (plain v_j in (F.13),
    conjugated v_j in (F.14a)) and the constant 5;
  * (F.15): the Cauchy-Schwarz estimate, plus the sharp envelopes m (1 - 2 log m) and m + 2 (1 - m) log(1 - m);
  * (C.14)-(C.15) -> (F.16): Psi_L = L (L + u)^-1 P_M psi with M the closure of the clock form domain, and the
    Markov step with the printed coefficient 1/2;
  * (F.17a), (F.17d): excluded-component bounds for a clock projection commuting with the boost;
  * (F.17b): the connected mixed source derivative; (F.17f): the small-source limit of sin(j A) sin(j B);
  * (5.33d)-(5.34), (D.21), (F.17c): the one-loop boost ratio and the leading value c_perp / (16 d^2) at eta = log 3;
  * (D.20): the Gaussian sin-sin expectation;
  * (D.49): Cauchy-Schwarz lower bound on the regular one-loop replica ratio.
"""

from __future__ import annotations

from fractions import Fraction

import numpy as np
import sympy as sp

# ---------------------------------------------------------------------------
# (F.13)-(F.14): one-quantum Wigner function and the constant 5
# ---------------------------------------------------------------------------


def cross_wigner(f: sp.Expr, g: sp.Expr, x: sp.Symbol, p: sp.Symbol, hbar: sp.Symbol) -> sp.Expr:
    """W[f, g](x, p) = (pi hbar)^-1 int conj(f(x + y)) g(x - y) exp(2 i p y / hbar) dy.

    W[psi, psi] is the Wigner function; with this placement of the conjugate e^{i k x} psi0 peaks at p = + hbar k."""
    y = sp.Symbol("y", real=True)
    integrand = sp.conjugate(f.subs(x, x + y)) * g.subs(x, x - y) * sp.exp(2 * sp.I * p * y / hbar)
    return sp.simplify(sp.integrate(integrand, (y, -sp.oo, sp.oo)) / (sp.pi * hbar))


def wigner_transform(psi: sp.Expr, x: sp.Symbol, p: sp.Symbol, hbar: sp.Symbol) -> sp.Expr:
    """W(x, p) = W[psi, psi](x, p)."""
    return cross_wigner(psi, psi, x, p, hbar)


def one_mode_states(x: sp.Symbol, delta: sp.Symbol) -> tuple[sp.Expr, sp.Expr]:
    """Gaussian of position variance delta^2 (centred, zero mean momentum) and a^dag applied to it.

    a = x / (2 delta) + delta d/dx, so a^dag psi0 = (x / delta) psi0 with unit norm."""
    psi0 = (2 * sp.pi * delta**2) ** sp.Rational(-1, 4) * sp.exp(-(x**2) / (4 * delta**2))
    return psi0, (x / delta) * psi0


def one_mode_kernels(x: sp.Symbol, p: sp.Symbol, delta: sp.Symbol, hbar: sp.Symbol) -> dict:
    """Cross-Wigner kernels K[(a, b)] = W[phi_a, phi_b] for phi_0 = psi0 and phi_1 = a^dag psi0."""
    states = one_mode_states(x, delta)
    return {(a, b): cross_wigner(states[a], states[b], x, p, hbar) for a in (0, 1) for b in (0, 1)}


def one_quantum_wigner_ratio(v: list, qs: list, ps: list, deltas: list, hbar, kernels: dict, x, p, delta, hb) -> sp.Expr:
    """W_1 / W_Omega at the phase-space point (qs, ps) for |1> = sum_j v_j a_j^dag |Omega> (F.13), directly from the
    multi-mode Wigner transform: the wavefunction is sum_j v_j (x_j / Delta_j) prod_m psi0(x_m), so the transform is
    sum_{j,k} conj(v_j) v_k prod_m K[(delta_mj, delta_mk)](q_m, p_m).  Centred at q^0 = p^0 = 0."""
    def kern(a: int, b: int, m: int) -> sp.Expr:
        return kernels[(a, b)].subs({x: qs[m], p: ps[m], delta: deltas[m], hb: hbar})

    n = len(v)
    w1 = sum(
        sp.conjugate(v[j]) * v[k] * sp.prod([kern(int(m == j), int(m == k), m) for m in range(n)])
        for j in range(n)
        for k in range(n)
    )
    w0 = sp.prod([kern(0, 0, m) for m in range(n)])
    return sp.simplify(w1 / w0)


def f14_alpha(v: list, qs: list, ps: list, q0: list, p0: list, deltas: list, hbar) -> sp.Expr:
    """(F.14a) as printed (p. 96): alpha = sum_j conj(v_j) ((q_j - q_j^0) / (2 Delta q_j) + i Delta q_j (p_j - p_j^0) / hbar)."""
    return sum(
        sp.conjugate(vj) * ((qj - q0j) / (2 * dj) + sp.I * dj * (pj - p0j) / hbar)
        for vj, qj, pj, q0j, p0j, dj in zip(v, qs, ps, q0, p0, deltas)
    )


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
    """E[4|alpha|^2 - 1] and E[(4|alpha|^2 - 1)^2] under the Gaussian (C.16a) for alpha of (F.14a) (f14_alpha).

    Uses the centred quadratures x_j = q_j - q_j^0 (variance Delta_j^2) and k_j = p_j - p_j^0 (variance
    hbar^2 / (4 Delta_j^2)); v_j = a_j + i b_j are free reals.  Returns (first, second, |v|^2, [a, b])."""
    hbar = sp.Symbol("hbar", positive=True)
    deltas = sp.symbols(f"Delta1:{n_modes + 1}", positive=True)
    xs = sp.symbols(f"x1:{n_modes + 1}", real=True)
    ks = sp.symbols(f"k1:{n_modes + 1}", real=True)
    av = sp.symbols(f"a1:{n_modes + 1}", real=True)
    bv = sp.symbols(f"b1:{n_modes + 1}", real=True)
    zeros = [0] * n_modes
    alpha = f14_alpha([a + sp.I * b for a, b in zip(av, bv)], list(xs), list(ks), zeros, zeros, list(deltas), hbar)
    re_alpha, im_alpha = sp.expand(alpha).as_real_imag()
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
    """sup over 0 <= f <= 1 with int W_Omega f = m of int W_1 f: m (1 - 2 log m) for 0 < m <= 1, and 0 at m = 0.

    Under W_Omega, R = 2 |alpha|^2 is Exp(1) and W_1 / W_Omega = 2R - 1; the supremum is attained by the
    indicator of the upper tail {R >= -log m} (Neyman-Pearson / bathtub).  The constant filters f = 0 and f = 1
    give the endpoint values 0 and 1."""
    if isinstance(m, sp.Expr):
        return sp.Piecewise((0, sp.Eq(m, 0)), (m * (1 - 2 * sp.log(m)), True))
    if not 0.0 <= m <= 1.0:
        raise ValueError("mass outside [0, 1]")
    if m == 0.0:
        return 0.0
    return m * (1.0 - 2.0 * np.log(m))


def f15_lower_envelope(m: float) -> float:
    """inf over the same class: the lower-tail indicator of {R <= -log(1 - m)} gives m + 2 (1 - m) log(1 - m) for
    0 <= m < 1, and the constant filter f = 1 gives 1 at m = 1."""
    if not 0.0 <= m <= 1.0:
        raise ValueError("mass outside [0, 1]")
    if m == 1.0:
        return 1.0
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


def resolvent_wavefunction_data(
    probs: list[Fraction], readings: list[Fraction], L: Fraction, ell: Fraction, perp: Fraction = Fraction(0)
) -> dict:
    """Exact spectral data for Psi_L = L (L + u)^-1 P_M psi ((C.14), p. 76), M the closure of the clock form domain.

    probs[k] = ||1_{u_k}(clock) P_M psi||^2 at readings u_k >= 0, perp = ||(1 - P_M) psi||^2, and
    sum(probs) + perp = 1.  The window projection P_D = 1_[0, ell](clock) on M is extended by zero on M^perp
    (p. 77), so the excluded part of psi includes perp.  Returns the (C.15) quantities and the excluded norms of (F.16)."""
    if sum(probs, Fraction(0)) + perp != 1:
        raise ValueError("input is not normalised")
    overlap = sum((p * L / (L + u) for p, u in zip(probs, readings)), Fraction(0))
    dist2 = perp + sum((p * (u / (L + u)) ** 2 for p, u in zip(probs, readings)), Fraction(0))
    form = sum((p * u * (L / (L + u)) ** 2 for p, u in zip(probs, readings)), Fraction(0))
    excl_psi = perp + sum((p for p, u in zip(probs, readings) if u > ell), Fraction(0))
    excl_psi_l = sum((p * (L / (L + u)) ** 2 for p, u in zip(probs, readings) if u > ell), Fraction(0))
    return {
        "overlap": overlap,
        "dist2": dist2,
        "form": form,
        "excluded_psi": excl_psi,
        "excluded_psi_L": excl_psi_l,
    }


def f16_bound(overlap: Fraction, L: Fraction, ell: Fraction) -> float:
    """(F.16) as printed (p. 97): (1 - <psi|Psi_L>)^1/2 + (1/2) (L / ell)^1/2."""
    return float(np.sqrt(float(1 - overlap)) + np.sqrt(float(L / ell)) / 2)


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
# (D.20): Gaussian sin-sin expectation (the commuting form of (F.17f))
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
# (F.17b): connected mixed source derivative; (F.17f): small-source limit of the bounded insertion
# ---------------------------------------------------------------------------


def f17b_connected_mixed_derivative(probs: list, xs: list, ys: list, norm=1) -> sp.Expr:
    """-Re d^2/(dj_L dj_R) log Z(j_L, j_R) at j = 0 for the unnormalised source amplitude
    Z = norm * sum_k p_k exp(i (j_L x_k + j_R y_k)) of a finite joint distribution of the two smeared insertions
    (means allowed).  (F.17b) applies this to log(Z_eta / Z_0)."""
    jl, jr = sp.symbols("j_L j_R", real=True)
    z = norm * sum(pk * sp.exp(sp.I * (jl * xk + jr * yk)) for pk, xk, yk in zip(probs, xs, ys))
    d2 = sp.diff(sp.log(z), jl, jr).subs({jl: 0, jr: 0})
    return sp.nsimplify(sp.simplify(-sp.re(sp.expand_complex(d2))))


def sin_sin_small_source_limit(probs: list, xs: list, ys: list) -> sp.Expr:
    """lim_{j -> 0} E[sin(j X) sin(j Y)] / j^2 for the same finite distribution (the (F.17f) quotient, j_L = j_R = j)."""
    j = sp.Symbol("j", positive=True)
    expect = sum(pk * sp.sin(j * xk) * sp.sin(j * yk) for pk, xk, yk in zip(probs, xs, ys))
    return sp.limit(expect / j**2, j, 0)


def sine_quotient_defect(a_mat: np.ndarray, psi: np.ndarray, j: float) -> float:
    """||sin(j A) psi / j - A psi|| for Hermitian A, by spectral calculus (|sin(j x)/j - x| <= j^2 |x|^3 / 6)."""
    lam, vec = np.linalg.eigh(a_mat)
    coeff = vec.conj().T @ psi
    return float(np.linalg.norm((np.sin(j * lam) / j - lam) * coeff))


def sin_sin_operator_expectation(a_mat: np.ndarray, b_mat: np.ndarray, psi: np.ndarray, j: float) -> complex:
    """<psi| sin(j A) sin(j B) |psi> for Hermitian A, B (not assumed to commute)."""
    def sin_op(m):
        lam, vec = np.linalg.eigh(m)
        return (vec * np.sin(j * lam)) @ vec.conj().T

    return complex(np.vdot(psi, sin_op(a_mat) @ (sin_op(b_mat) @ psi)))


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
