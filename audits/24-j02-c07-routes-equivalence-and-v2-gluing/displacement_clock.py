"""Audit 24 (J02 x J03), Part III: Mogni P05 Thm. 6.1 (infinite rank of a vacuum-subtracted quadratic clock under
canonical displacements) re-derived, and the exact escape criterion that restores a finite window.

Conventions (hbar = 1).  Fock space over modes k with a_k; W(f) = exp(a^dag(f) - a(f)), a^dag(f) = sum f_k a_k^dag.
Then W(f)^dag a_k W(f) = a_k + f_k and W(f) W(g) = exp(-i Omega(f, g)) W(g) W(f) with Omega(f, g) = 2 Im <f, g>.
The free normal-ordered clock U = sum_k eps_k a_k^dag a_k obeys Mogni's displacement identity (29),
u[W(f) psi] + u[W(-f) psi] - 2 u[psi] = 2 q(f) ||psi||^2 with q(f) = sum_k eps_k |f_k|^2, and a canonical pair
(h, g) = (r e_k, i r e_k) has Omega = 2 r^2 and q(h) + q(g) = eps_k Omega.

  * Mogni's packets (P05 (27)-(28)), specialised to the zero-extended polynomial bump F = tau^3 (1 - tau)^3 (C^2,
    with C^1 derivative; Mogni uses a smooth compactly supported F) and a = b = 1: q -> 0 like 1/L,
    Omega -> 2 int F'^2, and the (D.40) radial term is bounded below by a constant times e^{2L}/L on the same
    packets (Mogni p. 20), with the explicit constant computed here;
  * the gap-compression step and the determinant obstruction of the Thm. 6.1 proof;
  * the symplectic capacity kappa_inf = liminf eps_k and the exact window counts of free clocks;
  * the C06 / C07 trade-off between unsubtracted and normal-ordered free clocks;
  * escapes: a confining symmetry-breaking term, a gauge quotient and a finite orbit for a spectator tower.
"""

from __future__ import annotations

import math
from fractions import Fraction

import mpmath as mp
import numpy as np
import sympy as sp

# ---------------------------------------------------------------------------
# Mogni (27)-(28): packets with vanishing quadratic delay and fixed symplectic pairing
# ---------------------------------------------------------------------------

TAU = sp.Symbol("tau", positive=True)
BUMP = TAU**3 * (1 - TAU) ** 3


def tau_power_exp_integral(n: int, s_exp: sp.Expr) -> sp.Expr:
    """int_0^1 tau^n e^{s tau} dtau exactly: I_0 = (e^s - 1)/s, I_n = (e^s - n I_{n-1})/s, and 1/(n + 1) at s = 0."""
    if s_exp == 0:
        return sp.Rational(1, n + 1)
    val = (sp.exp(s_exp) - 1) / s_exp
    for m in range(1, n + 1):
        val = (sp.exp(s_exp) - m * val) / s_exp
    return val


def laurent_integral(expr: sp.Expr, y_sym: sp.Symbol, L: sp.Expr, lowest: int = 4) -> sp.Expr:
    """int_0^1 expr dtau for expr polynomial in tau and Laurent-polynomial in y = e^{L tau} (powers >= -lowest):
    each monomial y^k tau^n integrates to I_n(k L)."""
    poly = sp.Poly(sp.expand(expr * y_sym**lowest), y_sym, TAU)
    total = sp.Integer(0)
    for (m, n), coeff in poly.terms():
        total += coeff * tau_power_exp_integral(n, (m - lowest) * L)
    return total


def packet_integrals(L: sp.Expr, i: int, prof: sp.Expr = BUMP) -> dict:
    """Exact integrals for F_i(t) = F((t - 2 i L)/L) in t = -log(1 - v), v = 1 - e^{-t}, with G = F'.

    q(h) = a int v |d_t h|^2 dt, Omega(h, g) = b int v^2 (d_t h g - d_t g h) dt, moment int v h dv, and the
    (D.40) radial term (1/8) int v^2 |d_v h|^2 dv = (1/8) int v^2 e^t |d_t h|^2 dt (returned with a = b = 1).
    On packet i, t = (2 i + tau) L, so e^{-t} = e^{-2 i L} / y with y = e^{L tau}."""
    y = sp.Symbol("y", positive=True)
    f1 = sp.diff(prof, TAU)
    g = f1
    g1 = sp.diff(g, TAU)
    shift = sp.exp(-2 * i * L)
    v = 1 - shift / y
    expo = y / shift

    def integ(expr):
        return laurent_integral(expr, y, L)

    return {
        "qF": integ(v * f1**2) / L,
        "qG": integ(v * g1**2) / L,
        "omega": integ(v**2 * (f1 * g - g1 * prof)),
        "mF": L * integ(v * (1 - v) * prof),
        "mG": L * integ(v * (1 - v) * g),
        "radF": integ(v**2 * expo * f1**2) / (8 * L),
    }


def mogni_pair(L: sp.Expr, prof: sp.Expr = BUMP, digits: int = 60) -> dict:
    """h_L = sum c_i F_i, g_L = sum c_i G_i (i = 1, 2, 3) with c a unit vector orthogonal to both moment vectors
    (c parallel to m^F x m^G).  Disjoint supports make q, Omega and the radial term diagonal in i.

    The moment conditions are checked exactly (SymPy); q, Omega and the radial term are then evaluated from the
    exact per-packet integrals at `digits` significant digits (mpmath)."""
    data = [packet_integrals(L, i, prof) for i in (1, 2, 3)]
    mf = sp.Matrix([d["mF"] for d in data])
    mg = sp.Matrix([d["mG"] for d in data])
    cvec = mf.cross(mg)
    with mp.workdps(digits):
        num = [{k: mp.mpf(str(sp.N(v, digits))) for k, v in d.items()} for d in data]
        cnum = [mp.mpf(str(sp.N(x, digits))) for x in cvec]
        norm2 = sum(x**2 for x in cnum)
        c2 = [x**2 / norm2 for x in cnum]
        out = {
            "moment_h": sp.expand(cvec.dot(mf)),
            "moment_g": sp.expand(cvec.dot(mg)),
            "q_sum": sum(w * (d["qF"] + d["qG"]) for w, d in zip(c2, num)),
            "omega": sum(w * d["omega"] for w, d in zip(c2, num)),
            "radial": sum(w * d["radF"] for w, d in zip(c2, num)),
        }
    return out


def mogni_limits(prof: sp.Expr = BUMP) -> tuple[sp.Expr, sp.Expr]:
    """(int (F'^2 + F''^2) dtau, 2 int F'^2 dtau): the limits of L (q(h_L) + q(g_L)) and Omega(h_L, g_L)."""
    f1 = sp.diff(prof, TAU)
    f2 = sp.diff(f1, TAU)
    return sp.integrate(f1**2 + f2**2, (TAU, 0, 1)), 2 * sp.integrate(f1**2, (TAU, 0, 1))


# ---------------------------------------------------------------------------
# Truncated Fock space: displacement identity, Weyl relation, gap compression
# ---------------------------------------------------------------------------


def ladder(n_levels: int) -> np.ndarray:
    return np.diag(np.sqrt(np.arange(1, n_levels)), 1).astype(complex)


def expm_hermitian_times_i(gen: np.ndarray) -> np.ndarray:
    """exp(gen) for anti-Hermitian gen, via eigh of the Hermitian -i gen."""
    w, v = np.linalg.eigh(-1j * gen)
    return (v * np.exp(1j * w)) @ v.conj().T


def weyl(fs: list[complex], n_levels: int) -> np.ndarray:
    """W(f) on the truncated product space of len(fs) modes."""
    a = ladder(n_levels)
    eye = np.eye(n_levels)
    gen = np.zeros((n_levels ** len(fs),) * 2, complex)
    for k, f in enumerate(fs):
        ops = [eye] * len(fs)
        ops[k] = f * a.conj().T - np.conj(f) * a
        term = ops[0]
        for op in ops[1:]:
            term = np.kron(term, op)
        gen += term
    return expm_hermitian_times_i(gen)


def free_clock(eps: list[float], n_levels: int) -> np.ndarray:
    """U = sum_k eps_k a_k^dag a_k on the truncated product space."""
    num = np.diag(np.arange(n_levels)).astype(complex)
    eye = np.eye(n_levels)
    out = np.zeros((n_levels ** len(eps),) * 2, complex)
    for k, e in enumerate(eps):
        ops = [eye] * len(eps)
        ops[k] = e * num
        term = ops[0]
        for op in ops[1:]:
            term = np.kron(term, op)
        out += term
    return out


def symplectic_pairing(f: list[complex], g: list[complex]) -> float:
    """Omega(f, g) = 2 Im <f, g>."""
    return 2.0 * float(np.imag(np.vdot(np.array(f), np.array(g))))


def quadratic_delay(eps: list[float], f: list[complex]) -> float:
    """q(f) = sum_k eps_k |f_k|^2."""
    return float(sum(e * abs(x) ** 2 for e, x in zip(eps, f)))


def vacuum_escape(f: list[complex]) -> float:
    """||(1 - P_0) W(f) |0>||^2 = 1 - exp(-||f||^2) for the Fock vacuum P_0 = |0><0|."""
    return 1.0 - math.exp(-sum(abs(x) ** 2 for x in f))


# ---------------------------------------------------------------------------
# Determinant obstruction (finite-dimensional Weyl pairs)
# ---------------------------------------------------------------------------


def clock_shift_pair(d: int) -> tuple[sp.Matrix, sp.Matrix, sp.Expr]:
    """Exact clock and shift matrices with A B = omega B A, omega = exp(2 pi i / d)."""
    omega = sp.exp(2 * sp.pi * sp.I / d)
    a = sp.diag(*[omega**k for k in range(d)])
    b = sp.Matrix(d, d, lambda r, c: 1 if r == (c + 1) % d else 0)
    return a, b, omega


# ---------------------------------------------------------------------------
# Free clocks: window counts, capacity and the C06 / C07 trade-off
# ---------------------------------------------------------------------------


def window_count(costs: list[Fraction], ell: Fraction, offset: Fraction = Fraction(0)) -> int:
    """#{n in N^K : offset + sum eps_k n_k <= ell} for finitely many positive costs (exact dynamic programme)."""
    budget = ell - offset
    if budget < 0:
        return 0
    states = {Fraction(0): 1}
    for e in costs:
        new = {}
        for used, cnt in states.items():
            m = 0
            while used + m * e <= budget:
                key = used + m * e
                new[key] = new.get(key, 0) + cnt
                m += 1
        states = new
    return sum(states.values())


def single_excitation_lower_bound(costs: list[Fraction], ell: Fraction, offset: Fraction = Fraction(0)) -> int:
    """1 + #{k : offset + eps_k <= l} (the vacuum and the one-quantum states), a lower bound for the window rank that
    stays cheap when the costs accumulate at 0 (where the full count is astronomically large)."""
    if offset > ell:
        return 0
    return 1 + sum(1 for e in costs if offset + e <= ell)


def window_count_brute(costs: list[Fraction], ell: Fraction, n_max: int) -> int:
    """Brute-force enumeration over 0 <= n_k <= n_max (independent check of window_count for small K)."""
    total = 0
    for occ in np.ndindex(*([n_max + 1] * len(costs))):
        if sum(e * n for e, n in zip(costs, occ)) <= ell:
            total += 1
    return total


def corner_costs(n_modes: int) -> list[Fraction]:
    """Mogni-type costs eps_k = v_k (1 - v_k) at v_k = 1 - 2^{-k}: the quadratic delay weight vanishing at the corner."""
    return [(1 - Fraction(1, 2**k)) * Fraction(1, 2**k) for k in range(1, n_modes + 1)]


def capacity_ratio(eps: np.ndarray, h: np.ndarray, g: np.ndarray) -> float:
    """(q(h) + q(g)) / |Omega(h, g)| for complex mode vectors; >= min eps on the support (AM-GM)."""
    q = float(np.sum(eps * (np.abs(h) ** 2 + np.abs(g) ** 2)))
    return q / abs(2.0 * float(np.imag(np.vdot(h, g))))


def unsubtracted_zero_point(costs_partial_sums: list[Fraction]) -> list[Fraction]:
    """E_0(K) = (1/2) sum_{k <= K} eps_k: bottom of the unsubtracted clock sum eps_k (n_k + 1/2) on K modes."""
    return [s / 2 for s in costs_partial_sums]


# ---------------------------------------------------------------------------
# Spectator tower: symmetry breaking, gauge quotient and finite orbit
# ---------------------------------------------------------------------------


def tower_window_formula(t_levels: list[Fraction], mu: Fraction, ell: Fraction) -> int:
    """rank 1_{T_mu <= l} for T_mu = 1 (x) t + mu X^2 (x) 1 on l^2(Z) (x) C^m, mu > 0:
    sum over t_j <= l of (2 floor(sqrt((l - t_j)/mu)) + 1), with the integer square root taken exactly."""
    total = 0
    for t in t_levels:
        if t > ell:
            continue
        ratio = (ell - t) / mu
        x = math.isqrt(ratio.numerator // ratio.denominator)
        while Fraction((x + 1) ** 2) <= ratio:
            x += 1
        while Fraction(x**2) > ratio:
            x -= 1
        total += 2 * x + 1
    return total


def tower_window_brute(t_levels: list[Fraction], mu: Fraction, ell: Fraction, x_max: int) -> int:
    """Direct count of lattice sites |x| <= x_max with mu x^2 + t_j <= l."""
    return sum(1 for x in range(-x_max, x_max + 1) for t in t_levels if mu * x * x + t <= ell)


def tower_shift_conjugation(mu: Fraction, x: int) -> Fraction:
    """S^dag T_mu S - T_mu on the site x for the unit shift S e_x = e_{x+1}: mu ((x + 1)^2 - x^2) = mu (2x + 1)."""
    return mu * ((x + 1) ** 2 - x**2)


def tower_shift(vec: dict, k: int) -> dict:
    """S^k on finitely supported vectors of l^2(Z) (x) C^m, stored as {(x, j): coefficient}: (S^k psi)(x + k, j) = psi(x, j)."""
    return {(x + k, j): c for (x, j), c in vec.items()}


def tower_clock(vec: dict, t_levels: list[Fraction], mu: Fraction) -> dict:
    """T_mu = 1 (x) t + mu X^2 (x) 1 applied to a finitely supported vector."""
    return {(x, j): (t_levels[j] + mu * x * x) * c for (x, j), c in vec.items()}


def tower_inner(u: dict, v: dict) -> Fraction | complex:
    """<u, v> = sum conj(u) v for finitely supported (complex) vectors: antilinear in u, linear in v."""
    return sum((c.conjugate() * v[key] for key, c in u.items() if key in v), Fraction(0))


def group_averaged_inner(u: dict, v: dict) -> Fraction | complex:
    """Group-averaging (rigging) form <eta(u), eta(v)> = sum_n <u, S^n v> over the shift group Z, for finitely
    supported u, v; only finitely many n contribute.  It is sesquilinear and equals sum_j conj(sum_x u(x, j))
    sum_y v(y, j).  The Z-invariant subspace of l^2(Z) (x) C^m is {0}, so the gauge quotient is defined by this form
    on finitely supported data (its completion is the reduced space C^m)."""
    if not u or not v:
        return Fraction(0)
    xs_u = [x for x, _ in u]
    xs_v = [x for x, _ in v]
    return sum((tower_inner(u, tower_shift(v, n)) for n in range(min(xs_u) - max(xs_v), max(xs_u) - min(xs_v) + 1)), Fraction(0))


def ring_window(t_levels: list[Fraction], n_sites: int, ell: Fraction) -> int:
    """Finite orbit Z_N: T = 1 (x) t on l^2(Z_N) (x) C^m has window rank N #{j : t_j <= l}."""
    return n_sites * sum(1 for t in t_levels if t <= ell)


def quotient_window(t_levels: list[Fraction], ell: Fraction) -> int:
    """Gauge quotient by the shift group (group averaging on finitely supported data): the reduced space is C^m with
    clock t, a finite-dimensional space on which A03 holds trivially with H_conf = t."""
    return sum(1 for t in t_levels if t <= ell)
