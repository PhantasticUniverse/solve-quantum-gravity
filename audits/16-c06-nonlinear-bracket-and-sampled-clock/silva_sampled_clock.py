"""Audit 16 (C06 / T01), Part II: independent checks of A. M. Silva, arXiv:2611.36695v1.

Silva, "Renormalizing the gravitational clock of a causal diamond in linearized gravity" (26 Nov 2026),
Eqs. (1)-(17) and App. A-C, studies the second-order clock of Chandrasekaran (arXiv:2611.34924v1,
Eqs. 3.25d, 3.26, 4.26) for free gravitons in Minkowski space.  Units: l_P = 1 and, unless stated, b = 1.

What is coded here (every quantity is recomputed from Eqs. (3)-(6), not from Silva's later equations):

  * Sec. 2 kinematics, symbolically: the Sachs response H(z) (6) and its closed form (19); the plane-wave
    curvature contraction C_{AkBk} -> R^lambda_AB = (1/2) V_A^i V_B^j e_ij (5); the full polarisation sum
    sum_lambda R_AB R_CD = (q^4/4)(d_AC d_BD + d_AD d_BC - d_AB d_CD), which implies (7) and shows that the two
    screen components sigma_11, sigma_12 are independent, identically distributed fields; the helicity
    selection of the spin-weight-2 shear; an exact closed form for J(Z) of Eq. (8).
  * Sec. 3.1: the cutoff vacuum term mu_Lambda of Eq. (10) in closed form.
  * Sec. 3.2 / App. A: the infimum over ALL states of FINITE oscillator systems obtained from the cutoff single-cone
    normal-ordered focusing (UV cutoff Lambda, quadrature in r, q, w; for the S^2 average also an angular truncation
    j <= j_max), from an exact effective mode realisation (one generator) and from a spin-weighted-harmonic sector
    decomposition (uniform average over all generators n in S^2).  inf <psi, :Q: psi> for a quadratic form in finitely
    many linear fields phi_k with vacuum two-point matrix G is (1/2)||W^{1/2} (2 Im G) W^{1/2}||_1 - Tr(W Re G)
    (Williamson).  These finite ladders corroborate Silva's trial-state unboundedness; they do not control the
    omitted modes or the cutoff limit, so no asymptotic slope is inferred from them.
  * Sec. 4-5: the Fewster time-sampling bound (11)-(14) with the exact density rho_r, the bump-function constant
    81.408, the area cap (15); and Silva's trial states (App. A) unsampled vs sampled.
  * App. C: one-graviton packets at energy Lambda: <u, A u> ~ Lambda^2 against ||K_W u|| ~ Lambda.

Nothing here touches the nonlinear theory: these are statements about linearized gravity in the Minkowski Fock
space, which is exactly Silva's scope.
"""

from __future__ import annotations

import math
from fractions import Fraction

import mpmath as mp
import numpy as np
import sympy as sp

# ---------------------------------------------------------------------------
# A. Sachs response function, Eqs. (6), (8), (19)
# ---------------------------------------------------------------------------


def response_H(z) -> np.ndarray:
    """H(z) = int_0^1 t^2 e^{-izt} dt (Eq. 6); closed form (19) for |z| >= 0.05, power series below."""
    z = np.asarray(z, dtype=complex)
    out = np.empty_like(z)
    small = np.abs(z) < 5e-2
    zs = z[small]
    acc = np.zeros_like(zs)
    term = np.ones_like(zs)
    for k in range(12):
        acc = acc + term / (k + 3)
        term = term * (-1j * zs) / (k + 1)
    out[small] = acc
    zl = z[~small]
    out[~small] = np.exp(-1j * zl) * (1j / zl + 2 / zl**2 - 2j / zl**3) + 2j / zl**3
    return out


def _dd_coeffs(fracs) -> list[tuple[float, float]]:
    """Exact rationals as double-double (hi, lo) pairs."""
    out = []
    for c in fracs:
        hi = float(c)
        out.append((hi, float(c - Fraction(hi))))
    return out


# Z^{2n+1} coefficients of J and x^{2n+2} coefficients of int_0^x J, n = 2..24, as exact rationals in double-double
_J_SERIES = _dd_coeffs(Fraction((-1) ** n * 8 * n, math.factorial(2 * n + 2)) for n in range(2, 25))
_JINT_SERIES = _dd_coeffs(Fraction((-1) ** n * 8 * n, (2 * n + 2) * math.factorial(2 * n + 2)) for n in range(2, 25))


def _two_sum(a, b):
    s = a + b
    bb = s - a
    return s, (a - (s - bb)) + (b - bb)


def _fast_two_sum(a, b):
    s = a + b
    return s, b - (s - a)


def _two_prod(a, b):
    p = a * b
    ca, cb = 134217729.0 * a, 134217729.0 * b  # Veltkamp split, 2^27 + 1
    ah, bh = ca - (ca - a), cb - (cb - b)
    al, bl = a - ah, b - bh
    return p, ((ah * bh - p) + ah * bl + al * bh) + al * bl


def _dd_mul(x, y):
    p, e = _two_prod(x[0], y[0])
    return _fast_two_sum(p, e + (x[0] * y[1] + x[1] * y[0]))


def _dd_add(x, y):
    s, e = _two_sum(x[0], y[0])
    return _fast_two_sum(s, e + (x[1] + y[1]))


def _odd_series(x: np.ndarray, coeffs, lead: int) -> np.ndarray:
    """x^lead * sum_k coeffs[k] x^{2k} (coeffs as double-double), by double-double Horner in w = x^2 with IEEE + and *
    only (error-free TwoSum/TwoProduct): ~0.5 ulp despite the alternating terms, and bit-identical across platforms."""
    zero = np.zeros_like(x)
    w = _two_prod(x, x)
    acc = (zero, zero)
    for hi, lo in reversed(coeffs):
        acc = _dd_add(_dd_mul(acc, w), (zero + hi, zero + lo))
    for _ in range(lead // 2):
        acc = _dd_mul(acc, w)
    if lead % 2:
        acc = _dd_mul(acc, (x, zero))
    return acc[0]


def _dd_power_over(x: np.ndarray, k: int, d: float):
    """x^k/d (k = 3 or 4) as double-double (d exactly representable; one correction step of the quotient)."""
    zero = np.zeros_like(x)
    w = _two_prod(x, x)
    c = _dd_mul(w, (x, zero)) if k == 3 else _dd_mul(w, w)
    q = c[0] / d
    p, e = _two_prod(q, zero + d)
    r = _dd_add(c, (-p, -e))
    return _fast_two_sum(q, r[0] / d)


def j_closed(Z) -> np.ndarray:
    """Exact closed form found here: J(Z) = int_0^Z z^4 |H(z)|^2 dz = Z^3/3 + 4 sin Z - 8 (1 - cos Z)/Z.  The three
    terms cancel to O(Z^5) near 0 (and still lose ~3.5 eps at Z = 3), so for |Z| < 5 the entire series
    J = sum_{n>=2} (-1)^n 8n Z^{2n+1}/(2n+2)! = Z^5/45 - Z^7/1680 + Z^9/113400 - ... is used (J(0) = 0), in double-double;
    above, Z^3/3 is formed in double-double and only the bounded sin/cos terms carry libm error.  J is odd by
    construction (evaluated at |Z|, sign copied)."""
    Z = np.asarray(Z, dtype=float)
    a = np.abs(Z)
    out = np.empty_like(a)
    small = a < 5.0
    out[small] = _odd_series(a[small], _J_SERIES, 5)
    zl = a[~small]
    cube = _dd_power_over(zl, 3, 3.0)
    out[~small] = _dd_add(cube, (4 * np.sin(zl) - 8 * (1 - np.cos(zl)) / zl, np.zeros_like(zl)))[0]
    return np.copysign(out, Z)


def j_reference(Z: float) -> float:
    """J(Z) from the closed form in mpmath, with enough digits to absorb its O(Z^5)-relative cancellation."""
    dps = 40 + int(8 * max(0.0, -math.log10(abs(Z)))) if Z != 0 else 40
    with mp.workdps(dps):
        z = mp.mpf(Z)
        return float(z**3 / 3 + 4 * mp.sin(z) - 8 * (1 - mp.cos(z)) / z) if Z != 0 else 0.0


def uniform_density_constant_enclosure(lo: float = 3.0, hi: float = 9.0, tol: float = 2e-7) -> dict:
    """Rigorous enclosure of c_J = sup_{Z>0} 3J(Z)/Z^3 (so that rho_r <= c_J (16/3pi) w^3 uniformly).
    Outside [lo, hi] = [3, 9] analytic bounds suffice: for 0 < Z <= 3 the series of J alternates with terms
    decreasing in n (ratio (n+1) Z^2/(n (2n+3)(2n+4)) <= 27/112), so 0 <= 3J/Z^3 <= Z^2/15 <= 0.6; for Z >= 9,
    3J/Z^3 = 1 + 12 sin Z/Z^3 - 24 (1 - cos Z)/Z^4 <= 1 + 12/729.  On [3, 9]: branch-and-bound with outward-rounded
    interval arithmetic (mpmath.iv) in the mean-value form f(m) + f'(X)(X - m).  The search interval [lo, hi] must
    contain [3, 9] (and lo > 0): a narrower one leaves part of [3, 9] covered by neither the search nor the analytic
    bounds, so ValueError.  A wider one is still rigorous (the two analytic bounds hold on all of (0, 3] and [9, inf))."""
    if not (0.0 < lo <= 3.0 and hi >= 9.0):
        raise ValueError(f"search interval [{lo}, {hi}] must contain [3, 9] (with lo > 0) for the analytic tail bounds")
    iv = mp.iv

    def f(z):
        return 1 + 12 * iv.sin(z) / z**3 - 24 * (1 - iv.cos(z)) / z**4

    def fp(z):
        return 12 * iv.cos(z) / z**3 - 60 * iv.sin(z) / z**4 + 96 * (1 - iv.cos(z)) / z**5

    edges = np.linspace(lo, hi, 241)
    stack = list(zip(edges[:-1], edges[1:]))
    best = max(float(f(iv.mpf(float(m))).a) for m in (edges[:-1] + edges[1:]) / 2)
    upper, boxes, argbest = -math.inf, 0, None
    while stack:
        a, b = stack.pop()
        boxes += 1
        m = 0.5 * (a + b)
        fm = f(iv.mpf(m))
        if float(fm.a) > best:
            best, argbest = float(fm.a), m
        X = iv.mpf([a, b])
        ub = float((fm + fp(X) * (X - m)).b)
        if ub <= best + tol:
            upper = max(upper, ub)
        else:
            stack += [(a, m), (m, b)]
    outside = max(0.6, 1 + 12 / 729)
    return {"lower": best, "upper": upper, "argmax": argbest, "outside_bound": outside, "boxes": boxes}


def symbolic_response_identities() -> dict:
    """SymPy: (6) -> (19); |zH|^2 z^2 = z^2 + 4 cos z - 8 sin z / z + 8 (1 - cos z)/z^2 exactly; the closed form
    of J(Z) (derivative and Z -> 0 limit); H(0) = 1/3; I = int_0^1 int_0^1 t^2 s^2/(t+s)^5 = 5/96 so that the
    Abel-regularised int_0^inf z^4 H(z)^2 dz of App. A equals -24 i (5/96) = -5i/4."""
    z, t, Z = sp.symbols("z t Z", positive=True)
    h_int = sp.integrate(t**2 * sp.exp(-sp.I * z * t), (t, 0, 1))
    h19 = sp.exp(-sp.I * z) * (sp.I / z + 2 / z**2 - 2 * sp.I / z**3) + 2 * sp.I / z**3
    eq19 = sp.simplify(sp.expand_complex(sp.expand(h_int - h19))) == 0
    hc = sp.exp(sp.I * z) * (-sp.I / z + 2 / z**2 + 2 * sp.I / z**3) - 2 * sp.I / z**3  # conjugate for real z
    dens = sp.expand(z**4 * sp.expand(h19 * hc))
    dens_target = z**2 + 4 * sp.cos(z) - 8 * sp.sin(z) / z + 8 * (1 - sp.cos(z)) / z**2
    dens_ok = sp.simplify(sp.expand(sp.expand_complex(dens - dens_target).rewrite(sp.cos))) == 0
    jZ = Z**3 / 3 + 4 * sp.sin(Z) - 8 * (1 - sp.cos(Z)) / Z
    j_deriv_ok = sp.simplify(sp.diff(jZ, Z) - dens_target.subs(z, Z)) == 0
    j_zero = sp.limit(jZ, Z, 0)
    h0 = sp.limit(h19, z, 0)
    s2 = sp.symbols("s2", positive=True)
    abel_double = sp.integrate(sp.integrate(t**2 * s2**2 / (t + s2) ** 5, (t, 0, 1)), (s2, 0, 1))
    return {
        "eq19_closed_form": eq19,
        "density_closed_form": dens_ok,
        "J_derivative": j_deriv_ok,
        "J_at_zero": j_zero,
        "H_at_zero": sp.nsimplify(h0),
        "abel_double_integral": sp.nsimplify(sp.simplify(abel_double)),
        "abel_I": sp.nsimplify(sp.simplify(-24 * sp.I * abel_double)),
    }


def response_bounds(zmax: float = 300.0, n: int = 3_000_001) -> dict:
    """Grid maxima of |H| and |zH| (Silva: |H| <= 1/3, |zH| <= 2) and the sharp constant
    c_J = sup_Z 3 J(Z)/Z^3 (Silva's uniform bound rho_r <= (64/3pi) w^3 corresponds to c_J -> 4)."""
    zz = np.linspace(1e-4, zmax, n)
    hz = response_H(zz)
    zj = np.linspace(1e-2, 200.0, 2_000_001)
    ratio = 3 * j_closed(zj) / zj**3
    k = int(np.argmax(zz * np.abs(hz)))
    m = int(np.argmax(ratio))
    return {
        "max_abs_H": float(np.abs(hz).max()),
        "max_abs_zH": float(zz[k] * abs(hz[k])),
        "argmax_zH": float(zz[k]),
        "c_J": float(ratio[m]),
        "argmax_c_J": float(zj[m]),
    }


def j_quadrature(Z: float, nodes: int = 4000) -> float:
    """Independent check of J(Z): composite Gauss-Legendre quadrature of z^4 |H|^2 using (19)."""
    panels = max(4, int(Z // 2) + 4)
    edges = np.linspace(0.0, Z, panels + 1)
    x, w = np.polynomial.legendre.leggauss(max(8, nodes // panels))
    tot = 0.0
    for a, b in zip(edges[:-1], edges[1:]):
        zz = a + (b - a) * (x + 1) / 2
        tot += float(np.sum(w * (b - a) / 2 * zz**4 * np.abs(response_H(zz)) ** 2))
    return tot


def cin(x: float) -> float:
    """Cin(x) = int_0^x (1 - cos t)/t dt = gamma + log x - Ci(x) (mpmath reference)."""
    return float(mp.euler + mp.log(x) - mp.ci(x))


_GL64 = np.polynomial.legendre.leggauss(64)


def cin_array(x) -> np.ndarray:
    """Vectorised Cin: 64-point Gauss-Legendre on [0, x] for x <= 30, asymptotic Ci series beyond."""
    x = np.atleast_1d(np.asarray(x, dtype=float))
    out = np.empty_like(x)
    lo = x <= 30
    t = (_GL64[0][None, :] + 1) / 2 * x[lo][:, None]
    out[lo] = np.sum(_GL64[1][None, :] / 2 * x[lo][:, None] * 2 * np.sin(t / 2) ** 2 / t, axis=1)
    xh = x[~lo]
    f = np.zeros_like(xh)
    g = np.zeros_like(xh)
    for k in range(8):
        f += (-1) ** k * math.factorial(2 * k) / xh ** (2 * k + 1)
        g += (-1) ** k * math.factorial(2 * k + 1) / xh ** (2 * k + 2)
    ci = f * np.sin(xh) - g * np.cos(xh)
    out[~lo] = np.euler_gamma + np.log(xh) - ci
    return out


def cumulative_density(nu, r: float):
    """R_r(nu) = int_0^nu rho_r(w) dw for rho_r = (2/(pi r^3)) J(2 w r) (Eq. 8, l_P = 1), in closed form:
    (1/(pi r^4)) [ (2 nu r)^4/12 + 4 (1 - cos 2 nu r) - 8 Cin(2 nu r) ]; for x = 2 nu r < 8 the integrated series
    int_0^x J = x^6/270 - x^8/13440 + ... in double-double (the closed form cancels to O(x^6) near 0, still loses ~12
    eps at x = 3, and its Cin quadrature weighs ~0.5 of the result at x = 5 but ~0.06 at x = 8)."""
    x = 2 * np.atleast_1d(np.asarray(nu, dtype=float)) * r
    out = np.empty_like(x)
    small = x < 8.0
    out[small] = _odd_series(x[small], _JINT_SERIES, 6) / (math.pi * r**4)
    xl = x[~small]
    quart = _dd_power_over(xl, 4, 12.0)
    out[~small] = _dd_add(quart, (4 * (1 - np.cos(xl)) - 8 * cin_array(xl), np.zeros_like(xl)))[0] / (math.pi * r**4)
    return out if out.size > 1 else float(out[0])


def symbolic_vacuum_coefficient() -> dict:
    """Leading term of Eq. (10): (1/2) int r f dr * int_0^Lambda rho_r = (2/(3 pi)) Lambda^4 int r f dr, i.e.
    Lambda^4 b^2 (v^2 - eps^2)/(3 pi) for f = 1_[eps b, v b]; the polarisation sum is already in rho_r."""
    lam, r, b, v, eps = sp.symbols("Lambda r b v epsilon", positive=True)
    w = sp.symbols("omega", positive=True)
    rho_asym = sp.Rational(16, 3) / sp.pi * w**3
    lead = sp.Rational(1, 2) * sp.integrate(rho_asym, (w, 0, lam))
    coeff = sp.simplify(lead / lam**4)
    sharp = sp.simplify(lead * sp.integrate(r, (r, eps * b, v * b)))
    target = lam**4 * b**2 * (v**2 - eps**2) / (3 * sp.pi)
    rho_asym_from_J = sp.limit((2 / (sp.pi * r**3)) * ((2 * w * r) ** 3 / 3) / w**3, r, sp.oo)
    return {
        "mu_coefficient": coeff,
        "sharp_profile_ok": sp.simplify(sharp - target) == 0,
        "rho_asymptotic_coefficient": sp.simplify(rho_asym_from_J),
    }


def vacuum_term_relative_remainder(lam: float, r: float) -> float:
    """[int_0^Lambda rho_r - (4/(3pi)) Lambda^4] / ((4/(3pi)) Lambda^4) at radius r, from cumulative_density."""
    lead = 4 * lam**4 / (3 * math.pi)
    return (float(cumulative_density(np.array([lam, lam]), r)[0]) - lead) / lead


def vacuum_remainder_exact(x: float, dps: int = 40) -> float:
    """Exact fixed-radius relative correction to the leading asymptote (10), at x = Lambda r (mpmath):
    [3 (1 - cos 2x) - 6 Cin(2x)] / x^4 = -6 log(2x)/x^4 + [3 (1 - cos 2x) - 6 gamma + 6 Ci(2x)]/x^4."""
    with mp.workdps(dps):
        y = 2 * mp.mpf(x)
        return float((3 * (1 - mp.cos(y)) - 6 * (mp.euler + mp.log(y) - mp.ci(y))) / mp.mpf(x) ** 4)


# ---------------------------------------------------------------------------
# B. Plane-wave kinematics and polarisation sums, Eqs. (3)-(7), symbolically
# ---------------------------------------------------------------------------


def _rational_circle(t):
    return (1 - t**2) / (1 + t**2), 2 * t / (1 + t**2)


def symbolic_polarisation_identities() -> dict:
    """Generator n = z-hat with screen E_1 = x-hat, E_2 = y-hat; momentum p = w (sin T cos f, sin T sin f, cos T)
    with rational parametrisations of (cos T, sin T) and (cos f, sin f) so every identity is a rational-function
    identity.  Checks: (P V_A).(P V_B) = q^2 d_AB; the TT-gauge linearised Riemann contraction
    R_{mu nu rho sigma} E_A^mu k^nu E_B^rho k^sigma of h_ij = e_ij exp(i p.x) equals Silva's
    R^lambda_AB = (1/2) V_A^i V_B^j e_ij (per unit plane-wave amplitude); the full polarisation sum of R_AB R_CD;
    tracelessness; the Sachs integral (3) along x = (tau + s, s n) giving -r H(q r) R e^{-i w tau}."""
    w, tt, uu = sp.symbols("w t u", positive=True)
    cT, sT = _rational_circle(tt)
    cf, sf = _rational_circle(uu)
    n = sp.Matrix([0, 0, 1])
    E = [sp.Matrix([1, 0, 0]), sp.Matrix([0, 1, 0])]
    phat = sp.Matrix([sT * cf, sT * sf, cT])
    p = w * phat
    q = sp.simplify(w - p.dot(n))
    e1 = sp.Matrix([cT * cf, cT * sf, -sT])
    e2 = sp.Matrix([-sf, cf, 0])
    pols = [e1 * e1.T - e2 * e2.T, e1 * e2.T + e2 * e1.T]
    P = sp.eye(3) - phat * phat.T
    V = [q * E[a] + p.dot(E[a]) * n for a in range(2)]
    pv_ok = all(
        sp.simplify((P * V[a]).dot(P * V[b]) - (q**2 if a == b else 0)) == 0 for a in range(2) for b in range(2)
    )
    R = [[[sp.Rational(1, 2) * (V[a].T * e * V[b])[0, 0] for b in range(2)] for a in range(2)] for e in pols]
    # TT plane-wave curvature contraction (metric -+++, d_mu -> i p_mu, p_mu = (-w, p))
    pl = [-w] + list(p)
    kvec = [1] + list(n)
    Ea = [[0] + list(E[a]) for a in range(2)]

    def hcomp(e, m_, n_):
        return 0 if (m_ == 0 or n_ == 0) else e[m_ - 1, n_ - 1]

    riem_ok = True
    for li, e in enumerate(pols):
        for a in range(2):
            for b in range(2):
                tot = 0
                for m_ in range(4):
                    for nu in range(4):
                        for rh in range(4):
                            for si in range(4):
                                c = Ea[a][m_] * kvec[nu] * Ea[b][rh] * kvec[si]
                                if c == 0:
                                    continue
                                term = sp.Rational(1, 2) * (
                                    -pl[nu] * pl[rh] * hcomp(e, m_, si)
                                    - pl[m_] * pl[si] * hcomp(e, nu, rh)
                                    + pl[m_] * pl[rh] * hcomp(e, nu, si)
                                    + pl[nu] * pl[si] * hcomp(e, m_, rh)
                                )
                                tot += c * term
                riem_ok &= sp.simplify(tot - R[li][a][b]) == 0
    d = lambda x, y: 1 if x == y else 0  # noqa: E731
    sum_ok = True
    for a in range(2):
        for b in range(2):
            for c in range(2):
                for dd in range(2):
                    lhs = sum(R[li][a][b] * R[li][c][dd] for li in range(2))
                    rhs = q**4 / 4 * (d(a, c) * d(b, dd) + d(a, dd) * d(b, c) - d(a, b) * d(c, dd))
                    sum_ok &= sp.simplify(lhs - rhs) == 0
    trace_ok = all(sp.simplify(R[li][0][0] + R[li][1][1]) == 0 for li in range(2))
    total_sq = sp.simplify(sum(R[li][a][b] ** 2 for li in range(2) for a in range(2) for b in range(2)) - q**4) == 0
    # Sachs integral (3) along the generator: phase p.x = -w (tau + s) + s p.n = -w tau - q s
    s_, r_, qq = sp.symbols("s r q", positive=True)
    sachs = sp.simplify(-sp.integrate(s_**2 * sp.exp(-sp.I * qq * s_), (s_, 0, r_)) / r_**2)
    hq = sp.integrate(sp.Symbol("x") ** 2 * sp.exp(-sp.I * qq * r_ * sp.Symbol("x")), (sp.Symbol("x"), 0, 1))
    sachs_ok = sp.simplify(sp.expand_complex(sachs + r_ * hq)) == 0
    return {
        "PV_orthogonality": pv_ok,
        "curvature_contraction": riem_ok,
        "polarisation_sum_tensor": sum_ok,
        "traceless": trace_ok,
        "eq7_total": total_sq,
        "sachs_amplitude": sachs_ok,
    }


def symbolic_helicity_selection() -> dict:
    """For p along z-hat and generator n = (sin T cos f, sin T sin f, cos T) with screen dyad
    m = (theta-hat + i phi-hat)/sqrt(2): eps_+ . V_m = -q e^{i f} and eps_- . V_m = 0, so the spin-weight-2
    shear sigma_mm couples only to helicity +2 with |R^+_mm|^2 = q^4/2 (used by the S^2 sector decomposition)."""
    w, tt, f = sp.symbols("w t f", positive=True)
    cT, sT = _rational_circle(tt)
    th = sp.Matrix([cT * sp.cos(f), cT * sp.sin(f), -sT])
    ph = sp.Matrix([-sp.sin(f), sp.cos(f), 0])
    nvec = sp.Matrix([sT * sp.cos(f), sT * sp.sin(f), cT])
    m = (th + sp.I * ph) / sp.sqrt(2)
    p = sp.Matrix([0, 0, w])
    q = sp.simplify(w - p.dot(nvec))
    vm = q * m + p.dot(m) * nvec
    epl = sp.Matrix([1, sp.I, 0]) / sp.sqrt(2)
    emi = sp.Matrix([1, -sp.I, 0]) / sp.sqrt(2)
    plus = sp.simplify(sp.expand(epl.dot(vm) + q * sp.exp(sp.I * f)).rewrite(sp.exp))
    minus = sp.simplify(sp.expand(emi.dot(vm)).rewrite(sp.exp))
    return {"plus_selection": sp.simplify(plus) == 0, "minus_vanishes": sp.simplify(minus) == 0}


# ---------------------------------------------------------------------------
# C. Exact infimum of normal-ordered quadratic forms in linear fields
# ---------------------------------------------------------------------------


def gauss_panels(a: float, b: float, panels: int, n: int) -> tuple[np.ndarray, np.ndarray]:
    x, w = np.polynomial.legendre.leggauss(n)
    edges = np.linspace(a, b, panels + 1)
    xs = [lo + (hi - lo) * (x + 1) / 2 for lo, hi in zip(edges[:-1], edges[1:])]
    ws = [w * (hi - lo) / 2 for lo, hi in zip(edges[:-1], edges[1:])]
    return np.concatenate(xs), np.concatenate(ws)


def bump_profile(r: np.ndarray, r1: float, r2: float) -> np.ndarray:
    """Smooth radial weight f >= 0 supported in (r1, r2) with f = 1 at the centre."""
    out = np.zeros_like(r)
    msk = (r > r1) & (r < r2)
    t = (2 * r[msk] - r1 - r2) / (r2 - r1)
    out[msk] = np.exp(1 - 1 / (1 - t * t))
    return out


def normal_ordered_infimum(gmat: np.ndarray, weights: np.ndarray) -> tuple[float, float]:
    """For Hermitian fields phi_k with vacuum two-point matrix G_kl = <phi_k phi_l> and weights W_k >= 0:
    inf over all states of <sum_k W_k :phi_k^2:> = (1/2) ||W^{1/2} (2 Im G) W^{1/2}||_1 - Tr(W Re G)
    (the ground energy of sum_k W_k phi_k^2 for the CCR [phi_k, phi_l] = 2 i Im G_kl minus the vacuum value).
    Returns (infimum, vacuum value Tr(W Re G))."""
    sw = np.sqrt(weights)
    m = sw[:, None] * gmat.imag * sw[None, :]
    ground = float(np.abs(np.linalg.eigvalsh(1j * m)).sum())
    vac = float(np.sum(weights * gmat.real.diagonal()))
    return ground - vac, vac


def single_cone_infimum(lam: float, r1: float = 0.2, r2: float = 0.9, r_nodes: int | None = None,
                        q_panel_nodes: int = 16) -> dict:
    """Infimum over all states of the finite oscillator system discretising Xi_f(n) = (1/2) int r f :sigma_AB sigma_AB: dr
    (Silva Sec. 3.2) for the cutoff field |p| <= Lambda, one generator, fixed vertex time (r and q quadrature).

    Effective realisation (exact for the algebra generated by sigma_11(r); sigma_12 is an independent copy by the
    polarisation-sum identity): sigma_11(r) = int_0^{2 Lambda} dq sqrt(Lambda - q/2) A_r(q) beta(q) + h.c. with
    A_r(q) = -(1/sqrt(2 pi)) q^2 r H(q r) and canonical beta(q): the Lambda - q/2 weight is int_{q/2}^Lambda dw,
    the 'same strength at every energy' of Silva Sec. 3.2.  Xi_f = int r f (:sigma_11^2: + :sigma_12^2:) dr."""
    r_nodes = r_nodes or (int(2.8 * lam + 40) // 20 * 20)
    r, wr = gauss_panels(r1, r2, max(1, r_nodes // 20), 20)
    weights = wr * r * bump_profile(r, r1, r2)
    q, wq = gauss_panels(0.0, 2 * lam, max(4, int(math.ceil(lam))), q_panel_nodes)
    amp = -(1 / math.sqrt(2 * math.pi)) * q[None, :] ** 2 * r[:, None] * response_H(np.outer(r, q))
    c = amp * np.sqrt(wq * (lam - q / 2))[None, :]
    inf1, vac1 = normal_ordered_infimum(c @ c.conj().T, weights)
    return {"infimum": 2 * inf1, "vacuum": 2 * vac1}


def single_cone_vacuum_closed(lam: float, r1: float = 0.2, r2: float = 0.9, nodes: int = 200) -> float:
    """<Xi_f>_0 = (1/2) int r f int_0^Lambda rho_r dw dr from the closed-form cumulative density."""
    r, wr = gauss_panels(r1, r2, 10, nodes // 10)
    f = bump_profile(r, r1, r2)
    return float(0.5 * sum(wi * ri * fi * cumulative_density(np.array([lam, lam]), ri)[0]
                           for ri, wi, fi in zip(r, wr, f)))


def _jacobi_40(nmax: int, x: np.ndarray) -> np.ndarray:
    """Jacobi P_n^{(4,0)}(x), n = 0..nmax, by the three-term recurrence."""
    a, b = 4.0, 0.0
    P = np.zeros((nmax + 1, len(x)))
    P[0] = 1.0
    if nmax >= 1:
        P[1] = (a + 1) + (a + b + 2) * (x - 1) / 2
    for n in range(2, nmax + 1):
        c1 = 2 * n * (n + a + b) * (2 * n + a + b - 2)
        c2 = (2 * n + a + b - 1) * ((2 * n + a + b) * (2 * n + a + b - 2) * x + a * a - b * b)
        c3 = 2 * (n + a - 1) * (n + b - 1) * (2 * n + a + b)
        P[n] = (c2 * P[n - 1] - c3 * P[n - 2]) / c1
    return P


def averaged_cone_infimum(lam: float, r1: float = 0.2, r2: float = 0.9, scale: float = 1.0) -> dict:
    """Infimum over all states of the finite oscillator system discretising Xi_w = int dOmega_n/(4 pi) Xi_f(n) (uniform
    weight on S^2; Silva App. A 'average over generators') for |p| <= Lambda at fixed vertex time, truncated at
    j <= j_max (with r, w, x quadrature).

    sigma_mm(n) = sigma_AB m^A m^B (spin weight 2) is expanded in 2Y_jm(n); by rotation invariance and the helicity
    selection each (j, m) sector is independent and equal, with sigma_jm(r) = int dw [A_j(w, r) alpha(w) +
    A_j(w, r)^* beta^dagger(w)], A_j = 2 sqrt(w) int_{-1}^{1} dx d^j_{2,-2}(x) F(x), F = -r H(w(1-x) r) w^2 (1-x)^2/sqrt 2,
    d^j_{2,-2}(x) = ((1-x)/2)^2 P^{(4,0)}_{j-2}(x).  Each sector contributes two independent copies of
    X(r) = (1/sqrt 2) int dw [A_j gamma + h.c.], so inf Xi_w = (1/4pi) sum_j (2j+1) 2 inf_j.  The sum rule
    'averaged vacuum = single-generator vacuum' tests every normalisation."""
    r_nodes = int(scale * (2.2 * lam + 60)) // 20 * 20
    w_nodes = int(scale * (1.2 * lam + 40)) // 20 * 20
    r, wr = gauss_panels(r1, r2, r_nodes // 20, 20)
    weights = wr * r * bump_profile(r, r1, r2)
    om, wom = gauss_panels(0.0, lam, max(2, w_nodes // 20), 20)
    jmax = int(1.3 * lam * r2 + 30)
    nx = 2 * (int(2 * lam * r2) + jmax) + 200
    x, wx = gauss_panels(-1.0, 1.0, max(1, nx // 40), 40)
    d = ((1 - x) / 2) ** 2 * _jacobi_40(jmax - 2, x)
    js = np.arange(2, jmax + 1)
    orth = float(np.abs((d * wx) @ d.T - np.diag(2.0 / (2 * js + 1))).max())
    qq = om[None, None, :] * (1 - x)[:, None, None]
    F = -r[None, :, None] * response_H(qq * r[None, :, None]) * qq**2 / math.sqrt(2)
    A = 2 * np.sqrt(om)[None, None, :] * np.tensordot(d * wx, F, axes=(1, 0))
    tot = vac = 0.0
    tail = 0.0
    for k, j in enumerate(js):
        aj = A[k] * np.sqrt(wom)[None, :]
        inf_j, vac_j = normal_ordered_infimum(0.5 * aj @ aj.conj().T, weights)
        tot += (2 * j + 1) * 2 * inf_j / (4 * math.pi)
        vac += (2 * j + 1) * 2 * vac_j / (4 * math.pi)
        if k >= len(js) - 3:
            tail += abs((2 * j + 1) * 2 * vac_j / (4 * math.pi))
    return {"infimum": tot, "vacuum": vac, "dmatrix_orthogonality_error": orth, "tail_last3": tail, "jmax": jmax}


def local_exponents(xs, ys) -> list[float]:
    """Successive log-log slopes d log|y| / d log x."""
    return [math.log(abs(y2 / y1)) / math.log(x2 / x1) for x1, x2, y1, y2 in zip(xs, xs[1:], ys, ys[1:])]


# ---------------------------------------------------------------------------
# D. Silva's trial states (App. A, 'One generator') unsampled and time-sampled
# ---------------------------------------------------------------------------


def bump_g0(t):
    """Unnormalised compact bump exp(-1/(1 - t^2)) on (-1, 1)."""
    t = np.asarray(t, dtype=float)
    out = np.zeros_like(t)
    m = np.abs(t) < 1
    out[m] = np.exp(-1 / (1 - t[m] ** 2))
    return out


def g2_hat(s, delta: float, nodes: int = 400) -> np.ndarray:
    """Fourier transform int e^{i s tau} g_delta(tau)^2 d tau of the squared normalised bump sampler
    g_delta(tau) = delta^{-1/2} g0(tau/delta), ||g0||_2 = 1 (so the value at s = 0 is 1)."""
    x, w = np.polynomial.legendre.leggauss(nodes)
    g0sq = bump_g0(x) ** 2
    g0sq = g0sq / np.sum(w * g0sq)
    s = np.atleast_1d(np.asarray(s, dtype=float))
    return np.cos(np.outer(s * delta, x)) @ (w * g0sq)


def trial_state_minimum(omega: float, q0: float = 1.5, q_width: float = 1.0, delta: float | None = None,
                        r1: float = 0.2, r2: float = 0.9) -> dict:
    """Silva's superposition psi = cos th |0> + e^{i a} sin th |Phi_Omega> (App. A), realised in the exact
    effective (w, q) modes of sigma_11: Phi_Omega has two gravitons with wavefunction chi_Omega(w) u(q) each,
    chi_Omega supported in (Omega, 2 Omega).  min_{th, a} <psi, Xi psi> = n/2 - sqrt(n^2/4 + |k|^2).
    With delta set, the operator is the time-sampled Q[g_delta]: pair kernel x g2hat(w + w'), number kernel
    x g2hat(w - w') (Silva Sec. 4)."""
    xw, ww = gauss_panels(omega, 2 * omega, 8, 12)
    chi = bump_g0(2 * (xw - omega) / omega - 1) * 1.0
    chi = chi / math.sqrt(np.sum(ww * chi**2))
    xq, wq = gauss_panels(q0 - q_width / 2, q0 + q_width / 2, 4, 12)
    u = bump_g0(2 * (xq - q0) / q_width)
    u = u / math.sqrt(np.sum(wq * u**2))
    r, wr = gauss_panels(r1, r2, 6, 20)
    fr = bump_profile(r, r1, r2)
    amp = -(1 / math.sqrt(2 * math.pi)) * xq[None, :] ** 2 * r[:, None] * response_H(np.outer(r, xq))  # r x q
    # Phi(X, X') = 2^{-1/2} psi(X) psi(X'), psi = chi(w) u(q), normalised; <0| :phi^2: |Phi> = sqrt2 (int A psi)^2
    if delta is None:
        pair_fac = num_fac = float(np.sum(ww * chi) ** 2)
    else:
        nw = len(xw)
        gp = g2_hat((xw[:, None] + xw[None, :]).ravel(), delta).reshape(nw, nw)
        gm = g2_hat((xw[:, None] - xw[None, :]).ravel(), delta).reshape(nw, nw)
        pair_fac = float((ww * chi) @ gp @ (ww * chi))
        num_fac = float((ww * chi) @ gm @ (ww * chi))
    au = amp @ (wq * u)  # int dq A_r(q) u(q), per r
    radial_pair = np.sum(wr * r * fr * au**2)
    radial_num = np.sum(wr * r * fr * np.abs(au) ** 2)
    k_amp = math.sqrt(2) * radial_pair * pair_fac  # <0| int r f :phi^2: |Phi>
    n_val = 4 * radial_num * num_fac  # <Phi| int r f :phi^2: |Phi>  (two particles, 2 |.|^2 each)
    mn = n_val / 2 - math.sqrt(n_val**2 / 4 + abs(k_amp) ** 2)
    return {"k": complex(k_amp), "n": float(n_val), "min": float(mn)}


def limiting_diagonal_G0(r1: float = 0.2, r2: float = 0.9) -> dict:
    """App. A: sum_lambda K_inf(X, X) = q^4 G(q), G(q) = int r^3 f H(q r)^2 dr, G(0) = (1/9) int r^3 f dr."""
    r, wr = gauss_panels(r1, r2, 6, 20)
    f = bump_profile(r, r1, r2)
    g_small = complex(np.sum(wr * r**3 * f * response_H(1e-7 * r) ** 2))
    return {"G0": g_small, "target": float(np.sum(wr * r**3 * f) / 9)}


# ---------------------------------------------------------------------------
# E. Fewster time-sampling bound (11)-(14), area cap (15)
# ---------------------------------------------------------------------------


def bump_norms(eps: float = 0.05) -> dict:
    """||g0''||_2^2 for the L2-normalised bump exp(-1/(1-t^2)) and Silva's a = 4(1-eps^2)||g0''||^2/(3 pi) (eta=1)."""
    mp.mp.dps = 30

    def f(t):
        return mp.e ** (-1 / (1 - t**2)) if abs(t) < 1 else mp.mpf(0)

    def f2(t):
        u = 1 - t**2
        h1 = -2 * t / u**2
        h2 = -2 / u**2 - 8 * t**2 / u**3
        return mp.e ** (-1 / u) * (h1**2 + h2)

    n2 = mp.quad(lambda t: f(t) ** 2, [-1, 0, 1])
    d2 = mp.quad(lambda t: f2(t) ** 2, [-1, -0.5, 0, 0.5, 1])
    g2 = float(d2 / n2)
    a = 4 * (1 - eps**2) / (3 * math.pi) * g2
    mp.mp.dps = 15
    return {"g0pp_sq": g2, "a_eta1": a}


def raised_cosine_norms(k: int = 4) -> dict:
    """C^{2k-1} window g0 ∝ cos^{2k}(pi t/2) on [-1, 1]: ||g0''||^2 / ||g0||^2 from a symbolic integral."""
    t = sp.symbols("t", real=True)
    g = sp.cos(sp.pi * t / 2) ** (2 * k)
    n2 = sp.integrate(g**2, (t, -1, 1))
    d2 = sp.integrate(sp.diff(g, t, 2) ** 2, (t, -1, 1))
    return {"ratio": sp.nsimplify(sp.simplify(d2 / n2)), "float": float(d2 / n2)}


def g_hat_sq(nu: np.ndarray, delta: float, nodes: int = 600) -> np.ndarray:
    """|hat g_delta(nu)|^2 for the normalised bump sampler (hat g(s) = int e^{i s tau} g(tau) d tau)."""
    x, w = np.polynomial.legendre.leggauss(nodes)
    g0 = bump_g0(x)
    g0 = g0 / math.sqrt(np.sum(w * g0**2))
    nu = np.atleast_1d(nu)
    gh = math.sqrt(delta) * (np.cos(np.outer(nu * delta, x)) @ (w * g0))
    return gh**2


def fewster_bound_exact(r: float, delta: float, nu_max_factor: float = 400.0, panels: int = 400) -> dict:
    """Per-radius Fewster bound of Eq. (11) with the EXACT density: B(r) = (1/pi) int_0^inf |g^(nu)|^2 R_r(nu) dnu
    (R_r = int_0^nu rho_r), against Silva's (16/(3 pi)) ||g''||^2 and the asymptotic (4/(3 pi)) ||g''||^2."""
    nu, wn = gauss_panels(0.0, nu_max_factor / delta, panels, 16)
    gh = g_hat_sq(nu, delta)
    B = float(np.sum(wn * gh * cumulative_density(nu, r)) / math.pi)
    g2 = float(np.sum(wn * gh * nu**4) / math.pi)  # = ||g_delta''||^2 by Parseval
    return {"B": B, "silva": 16 / (3 * math.pi) * g2, "asymptotic": 4 / (3 * math.pi) * g2, "gpp_sq": g2}


def area_cap(ell: float, L: float, a: float) -> dict:
    """b_max = (1/2)[ell/L + (ell^2/L^2 + 4a)^{1/2}] solves L(b - a/b) = ell; A_max = 4 pi b_max^2 (Eq. 15)."""
    bmax = 0.5 * (ell / L + math.sqrt(ell**2 / L**2 + 4 * a))
    return {
        "bmax": bmax,
        "residual": L * (bmax - a / bmax) - ell,
        "Amax": 4 * math.pi * bmax**2,
        "first_order": 4 * math.pi * ell**2 / L**2 + 8 * math.pi * a,
        "second_order": 4 * math.pi * ell**2 / L**2 + 8 * math.pi * a - 4 * math.pi * a**2 * L**2 / ell**2,
    }


def symbolic_clock_bound_algebra() -> dict:
    """SymPy chain (11) -> (12) -> (14) -> (15): with rho <= (64/(3pi)) w^3 the Fewster integral is
    (16/(3pi)) ||g''||^2; times (1/2) int r f <= b^2 (1 - eps^2)/4 gives C(b, g); ||g_delta''||^2 = ||g0''||^2/delta^4
    with delta = eta b gives C = a/b^2; L(b - a/b) = ell at b_max; A_max series to O(a^2)."""
    nu, w, b, eps, eta, ell, L, a, gn, d = sp.symbols("nu omega b epsilon eta ell L a G delta", positive=True)
    inner = sp.integrate(sp.Rational(64, 3) / sp.pi * w**3, (w, 0, nu))
    ok_inner = sp.simplify(inner - sp.Rational(16, 3) / sp.pi * nu**4) == 0
    # (1/pi) int_0^inf nu^4 |g^|^2 dnu = ||g''||^2 (Parseval for real g): bound per r is (1/pi)(16/(3pi)) pi ||g''||^2
    per_r = sp.Rational(16, 3) / sp.pi * gn
    C = per_r * sp.Rational(1, 2) * sp.integrate(sp.Symbol("r"), (sp.Symbol("r"), eps * b, b))
    ok_C = sp.simplify(C - 4 * (1 - eps**2) / (3 * sp.pi) * b**2 * gn) == 0
    tau = sp.symbols("tau", real=True)
    g0 = sp.Function("g0")
    gd = d ** sp.Rational(-1, 2) * g0(tau / d)
    scale_ok = sp.simplify(sp.diff(gd, tau, 2) - d ** sp.Rational(-5, 2) * sp.Subs(sp.diff(g0(tau), tau, 2), tau, tau / d)
                           .doit()) == 0
    Cb = (4 * (1 - eps**2) / (3 * sp.pi) * b**2 * gn / (eta * b) ** 4).simplify()
    a_expr = 4 * (1 - eps**2) * gn / (3 * sp.pi * eta**4)
    ok_a = sp.simplify(Cb - a_expr / b**2) == 0
    bmax = (ell / L + sp.sqrt(ell**2 / L**2 + 4 * a)) / 2
    ok_root = sp.simplify(L * (bmax - a / bmax) - ell) == 0
    Amax = sp.expand(4 * sp.pi * bmax**2)
    ser = sp.series(Amax, a, 0, 3).removeO()
    target = 4 * sp.pi * ell**2 / L**2 + 8 * sp.pi * a - 4 * sp.pi * a**2 * L**2 / ell**2
    return {
        "inner_integral": ok_inner,
        "C_of_b_g": ok_C,
        "delta_scaling": scale_ok,
        "a_definition": ok_a,
        "bmax_root": ok_root,
        "Amax_series": sp.simplify(ser - target) == 0,
    }


# ---------------------------------------------------------------------------
# F. App. C: one-graviton packets, number kernel ~ Lambda^2 vs boost ~ Lambda
# ---------------------------------------------------------------------------


def app_c_packet(lam: float, gamma: float = 0.5, width: float = 1.0, delta: float = 0.5, b: float = 1.0,
                 v: float = 0.9, eps: float = 0.1) -> dict:
    """Normalised one-graviton packet u(w, q) = chi(w - Lambda) psi(q - gamma Lambda) in the exact effective sigma_11
    modes (width fixed).  <u, A u> = 2 int r f_v int g_delta^2 |<0|sigma_11(tau, r)|u>|^2 (one-particle compression
    of :Q_{v,n}[g_delta]:, f_v = 1_[eps b, v b]); boost K_0 = i[(w - q) d_w - q d_q] (Silva App. C, p. 13) and
    ||K_W u|| <= ||K_0 u|| + 2b ||w u|| for a wedge edge displaced by ~b, so ratio_lower_bound =
    <A>/(||K_0 u|| + 2b ||w u||) is a LOWER bound on the displaced-wedge ratio <A>/||K_W u||.  The generator applied
    to u is compared, SIGNED and pointwise, with d/d beta of the explicit finite boost (boost_mismatch)."""
    nw = nq = 24
    xw, ww = gauss_panels(lam - width, lam + width, 2, nw // 2)
    xq, wq = gauss_panels(gamma * lam - width, gamma * lam + width, 2, nq // 2)
    nw2 = math.sqrt(np.sum(ww * bump_g0((xw - lam) / width) ** 2))
    nq2 = math.sqrt(np.sum(wq * bump_g0((xq - gamma * lam) / width) ** 2))
    cw = bump_g0((xw - lam) / width) / nw2
    cq = bump_g0((xq - gamma * lam) / width) / nq2
    r, wr = gauss_panels(eps * b, v * b, max(4, int(2 * gamma * lam * v)), 16)
    tg, wtg = gauss_panels(-delta, delta, 8, 12)
    gsq = bump_g0(tg / delta) ** 2
    gsq = gsq / np.sum(wtg * gsq)
    amp = -(1 / math.sqrt(2 * math.pi)) * xq[None, :] ** 2 * r[:, None] * response_H(np.outer(r, xq))
    radial = amp @ (wq * cq)  # r
    temporal = np.exp(-1j * np.outer(tg, xw)) @ (ww * cw)  # tau
    sig = radial[:, None] * temporal[None, :]
    A = 2 * float(np.sum((wr * r)[:, None] * (wtg * gsq)[None, :] * np.abs(sig) ** 2))
    # boost: (w - q) d_w u - q d_q u on the product packet, L2(dw dq) norm (derivatives of the bump analytically)

    def dbump(t):
        t = np.asarray(t)
        out = np.zeros_like(t)
        m = np.abs(t) < 1
        out[m] = np.exp(-1 / (1 - t[m] ** 2)) * (-2 * t[m] / (1 - t[m] ** 2) ** 2)
        return out

    dcw = dbump((xw - lam) / width) / width / nw2
    dcq = dbump((xq - gamma * lam) / width) / width / nq2
    W, Qm = np.meshgrid(xw, xq, indexing="ij")
    vw, vq = boost_vector_field(W, Qm)
    ku = vw * np.outer(dcw, cq) + vq * np.outer(cw, dcq)
    k0 = math.sqrt(float(np.sum(np.outer(ww, wq) * ku**2)))
    # independent check: d/d beta of the boosted packet u(B_{-beta} X), with q -> e^{-beta} q and
    # (2w - q) -> e^{beta} (2w - q) (boost along n), by central differences
    beta = 1e-5

    def boosted(bt):
        qb = np.exp(-bt) * Qm
        wb = (np.exp(bt) * (2 * W - Qm) + qb) / 2
        return (bump_g0((wb - lam) / width) / nw2) * (bump_g0((qb - gamma * lam) / width) / nq2)

    kfd = (boosted(beta) - boosted(-beta)) / (2 * beta)
    k0_fd = math.sqrt(float(np.sum(np.outer(ww, wq) * kfd**2)))
    mismatch = float(np.abs(ku - kfd).max() / np.abs(kfd).max())
    wu = math.sqrt(float(np.sum(ww * xw**2 * cw**2)))
    return {"A": A, "K0": k0, "K0_finite_difference": k0_fd, "boost_mismatch": mismatch, "KW_bound": k0 + 2 * b * wu,
            "ratio_lower_bound": A / (k0 + 2 * b * wu)}


def boost_vector_field(w, q):
    """Silva App. C (p. 13): in the variables (w, q) the boost along n acts as K_0 = iV with
    V = (w - q) d_w - q d_q, i.e. V(q) = -q and V(2w - q) = +(2w - q): d/d beta of u(w_beta, q_beta) at beta = 0 for
    q_beta = e^{-beta} q, 2 w_beta - q_beta = e^{beta} (2w - q).  Divergence-free, so K_0 is symmetric on
    L^2(dw dq dphi) = L^2(d^3p / w).  Returns the components (V^w, V^q)."""
    return w - q, -q


def sampled_cone_infimum(lam: float, delta: float | None, dw: float = 0.25, dq: float = 0.5, r1: float = 0.2,
                         r2: float = 0.9, r_nodes: int = 20) -> dict:
    """Infimum over all states of the time-sampled single-cone focusing Q[g_delta] = int r f int g_delta^2
    :sigma_AB sigma_AB:/2 (delta=None: unsampled, fixed vertex time) restricted to a finite (w, q) mode grid, |p| <= Lambda,
    by exact Bogoliubov diagonalisation of that finite system in the effective (w, q) modes of sigma_11 (sigma_12 is an independent copy).  Pair kernel x g2hat(w + w'), number kernel
    x g2hat(w - w') (Silva Sec. 4).  inf :Q: = (1/4)||H^{1/2} J H^{1/2}||_1 - (1/4) Tr H for the real symmetric
    H >= 0 of the un-normal-ordered sum of squares."""
    om, wo = gauss_panels(0.0, lam, max(2, int(math.ceil(lam / (8 * dw)))), 8)
    modes, wts = [], []
    for o, w1 in zip(om, wo):
        qs, wq = gauss_panels(0.0, 2 * o, max(1, int(math.ceil(2 * o / (8 * dq)))), 8)
        for q, w2 in zip(qs, wq):
            modes.append((o, q))
            wts.append(w1 * w2)
    modes = np.array(modes)
    wts = np.array(wts)
    n = len(modes)
    r, wr = gauss_panels(r1, r2, max(1, r_nodes // 20), 20)
    W = wr * r * bump_profile(r, r1, r2)
    c = (-(1 / math.sqrt(2 * math.pi)) * modes[None, :, 1] ** 2 * r[:, None]
         * response_H(np.outer(r, modes[:, 1])) * np.sqrt(wts)[None, :])
    kr = (c.T * W) @ c
    nr = (c.conj().T * W) @ c
    if delta is None:
        K, N = kr, nr
    else:
        o = modes[:, 0]
        K = kr * g2_hat((o[:, None] + o[None, :]).ravel(), delta).reshape(n, n)
        N = nr * g2_hat((o[:, None] - o[None, :]).ravel(), delta).reshape(n, n)
    M = 2 * np.block([[N, K.conj()], [K, N.conj()]])
    eye = np.eye(n)
    T = np.block([[eye, 1j * eye], [eye, -1j * eye]]) / math.sqrt(2)
    Hm = T.conj().T @ M @ T
    Hm = ((Hm + Hm.conj().T) / 2).real
    e, V = np.linalg.eigh(Hm)
    if e.min() < -1e-9 * max(1.0, e.max()):
        raise ValueError("un-normal-ordered form is not positive")
    Hh = (V * np.sqrt(np.clip(e, 0, None))) @ V.T
    J = np.block([[np.zeros((n, n)), eye], [-eye, np.zeros((n, n))]])
    ev = np.linalg.eigvalsh(1j * (Hh @ J @ Hh))
    inf1 = 0.25 * np.abs(ev).sum() - 0.25 * np.trace(Hm)
    return {"infimum": 2 * float(inf1), "vacuum": 2 * 0.25 * float(np.trace(Hm)), "modes": n}


def fewster_floor_for_profile(delta: float, r1: float = 0.2, r2: float = 0.9, nodes: int = 20) -> dict:
    """-(1/2) int r f B(r) dr: the exact-density Fewster lower bound on the sampled single-cone focusing for the bump
    weight f, with Silva's constant for comparison."""
    r, wr = gauss_panels(r1, r2, max(1, nodes // 10), 10)
    f = bump_profile(r, r1, r2)
    bs = [fewster_bound_exact(ri, delta) for ri in r]
    exact = -0.5 * sum(wi * ri * fi * b["B"] for ri, wi, fi, b in zip(r, wr, f, bs))
    silva = -0.5 * sum(wi * ri * fi * b["silva"] for ri, wi, fi, b in zip(r, wr, f, bs))
    return {"exact": float(exact), "silva": float(silva)}


def clock_floor_exact(b: float = 1.0, eta: float = 0.5, eps: float = 0.05, nodes: int = 24) -> dict:
    """Exact-density Fewster deficit of the renormalised clock (13): T_b - L b >= -b int_eps^1 dv C_exact(v),
    C_exact(v) = (1/2) int_{eps b}^{v b} r B(r) dr, against Silva's L a / b with a from (14)."""
    delta = eta * b
    r, wr = gauss_panels(eps * b, b, max(1, nodes // 12), 12)
    B = np.array([fewster_bound_exact(ri, delta)["B"] for ri in r])
    g2 = fewster_bound_exact(b, delta)["gpp_sq"] * delta**4  # ||g0''||^2 recovered from ||g_delta''||^2
    # int_eps^1 dv int_{eps b}^{v b} r B dr = int r B(r) (1 - r/b) dr / b  (swap the order)
    deficit = b * 0.5 * float(np.sum(wr * r * B * (1 - r / b)))
    L = 1 - eps
    a = 4 * (1 - eps**2) * g2 / (3 * math.pi * eta**4)
    return {"deficit_exact": deficit, "deficit_silva": L * a / b, "a": a, "g0pp_sq": g2}
