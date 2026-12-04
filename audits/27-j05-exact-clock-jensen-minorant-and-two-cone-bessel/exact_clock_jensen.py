"""Part I: exact-clock Jensen minorant, its symplectic gap, H^2 focusing and finite-N counts.

Conventions (PROOF.md, Part I).  The exact clock of one generator is
u_*/rho_S = int_eps^1 exp(Xi(v)) dv with Xi(v) = (1/4) int_eps^v s |z'(s)|_g^2 ds
(Chandrasekaran (3.26c)-(3.27) with Audit 16's identity), z a curve in the
curvature -1 plane.  Quadratic forms use Mogni's normalisation
q_W(h) = int v W(v) h'(v)^2 dv and Omega(h, g) = int v^2 (h' g - g' h) dv,
so the paper's forms are q_W / 4.  The depth coordinate is
t = log((1 - eps) / (1 - v)), with 1 - v = (1 - eps) exp(-t).
"""

from fractions import Fraction
from functools import lru_cache
from math import comb

import numpy as np


@lru_cache(maxsize=None)
def _legendre(n):
    return np.polynomial.legendre.leggauss(n)


def gauss_legendre(n, a, b):
    x, w = _legendre(n)
    return 0.5 * (b - a) * x + 0.5 * (b + a), 0.5 * (b - a) * w


# ---------------------------------------------------------------- Jensen data

def power_density(v, lam, eps):
    """Normalised p_lambda(v) = lam (1 - v)^(lam - 1) / (1 - eps)^lam on [eps, 1)."""
    return lam * (1 - v) ** (lam - 1) / (1 - eps) ** lam


def jensen_entropy(lam, eps):
    """Differential entropy -int p log p of p_lambda on [eps, 1]."""
    return np.log(1 - eps) - np.log(lam) + 1 - 1 / lam


def jensen_deficit(lam):
    """Relative entropy of p_lambda to the uniform density, log(1 - eps) - H(p_lambda)."""
    return 1 / lam - 1 + np.log(lam)


def tail_weight(v, lam, eps):
    """W_lambda(v) = int_v^1 p_lambda = ((1 - v) / (1 - eps))^lam, the weight of Xi'(v)."""
    return ((1 - v) / (1 - eps)) ** lam


def transit_time(lam, eps):
    """tau_lambda = int_eps^1 v / W_lambda(v) dv: the full corner transit time of q_lambda."""
    return (1 - eps) / (1 - lam) - (1 - eps) ** 2 / (2 - lam)


def gap_floor(lam, eps):
    """Cut-independent lower bound pi eps / tau_lambda on the first symplectic ratio."""
    return np.pi * eps / transit_time(lam, eps)


def depth_to_v(t, eps):
    return 1 - (1 - eps) * np.exp(-t)


def transit_of_depth(t, eps, lam):
    """tau(t) = int_0^t rho / a dt' for a = v W; lam = 1 means Mogni's weight v (1 - v)."""
    if lam == 1:
        return t - (1 - eps) * (1 - np.exp(-t))
    om = 1 - lam
    return (1 - eps) * ((1 - np.exp(-om * t)) / om
                        - (1 - eps) * (1 - np.exp(-(1 + om) * t)) / (1 + om))


def _depth_of_transit(s, eps, lam, depth):
    low, high = np.zeros_like(s), np.full_like(s, depth)
    for _ in range(120):
        mid = 0.5 * (low + high)
        below = transit_of_depth(mid, eps, lam) < s
        low, high = np.where(below, mid, low), np.where(below, high, mid)
    return 0.5 * (low + high)


def symplectic_ratios(eps, lam, depth, modes=32, nodes=900, mass=0.0):
    """Ratios nu_k = inf (q(h) + q(g)) / |Omega(h, g)| on the cut [eps, v0], ascending.

    In the transit coordinate tau the pair becomes q = int rho (h_tau^2 + m h^2)
    and Omega = int rho (h_tau g - g_tau h) with rho = v^2.  The optional
    term mass * int v W h^2 dv = mass * int (a^2 / rho) h^2 dtau is the
    curvature contribution of Part I.5 (mass = squared background speed).  A sine Galerkin space with fixed ends gives upper bounds that
    decrease to the true ratios.
    """
    total = transit_of_depth(depth, eps, lam)
    s, w = gauss_legendre(nodes, 0.0, total)
    v = depth_to_v(_depth_of_transit(s, eps, lam, depth), eps)
    rho = v * v
    a = v * (1 - v) if lam == 1 else v * tail_weight(v, lam, eps)
    k = np.arange(1, modes + 1)[:, None]
    phase = k * np.pi * s / total
    basis, slope = np.sin(phase), (k * np.pi / total) * np.cos(phase)
    form = (slope * rho * w) @ slope.T + (basis * mass * a * a / rho * w) @ basis.T
    pairing = (slope * rho * w) @ basis.T
    pairing = pairing - pairing.T
    inverse = np.linalg.inv(np.linalg.cholesky(form))
    mu = np.abs(np.linalg.eigvals(inverse @ pairing @ inverse.T).imag)
    return np.sort(2 / mu[mu > 1e-12])[::2], total


# ---------------------------------------------------------- packets and clock

def bump(x):
    """F = x^3 (1 - x)^3 on [0, 1] and its first two derivatives."""
    return x**3 * (1 - x)**3, 3 * x**2 * (1 - x)**2 * (1 - 2 * x), \
        6 * x * (1 - x) * (1 - 5 * x + 5 * x * x)


def packet_forms(eps, lam, depth, nodes=200):
    """Stretched packets h = F((t - L) / L), g = F'((t - L) / L) at depth L.

    Returns (q_1(h) + q_1(g), q_lambda(h) + q_lambda(g), Omega(h, g)).  In the
    depth coordinate q_1 = int v h_t^2 dt (Mogni's v (1 - v) weight),
    q_lambda = int v e^{(1 - lam) t} h_t^2 dt / (1 - eps) and
    Omega = int v^2 (h_t g - g_t h) dt.
    """
    x, w = gauss_legendre(nodes, 0.0, 1.0)
    t = depth * (1 + x)
    v = depth_to_v(t, eps)
    f, df, ddf = bump(x)
    h_t, g, g_t = df / depth, df, ddf / depth
    h = f
    q1 = np.sum(w * depth * v * (h_t**2 + g_t**2))
    ql = np.sum(w * depth * v * np.exp((1 - lam) * t) * (h_t**2 + g_t**2)) / (1 - eps)
    omega = np.sum(w * depth * v * v * (h_t * g - g_t * h))
    return q1, ql, omega


def log_exact_clock(eps, amplitude, depth, points=20001):
    """log int_eps^1 exp(Xi) dv for the radial geodesic r = amplitude * h_L.

    Xi(v) = (1/4) int s r'(s)^2 ds is exact on a geodesic of the curvature
    -1 plane.  In t: s r_s^2 ds = v e^t r_t^2 dt / (1 - eps).  The integral is
    split at the packet and accumulated in log form.
    """
    x = np.linspace(0.0, 1.0, points)
    t = depth * (1 + x)
    v = depth_to_v(t, eps)
    _, df, _ = bump(x)
    rate = 0.25 * amplitude**2 * v * np.exp(t) * (df / depth) ** 2 / (1 - eps) * depth
    step = x[1] - x[0]
    xi = np.concatenate([[0.0], np.cumsum(0.5 * step * (rate[1:] + rate[:-1]))])
    xi_end = xi[-1]
    # 1 - v = (1 - eps) e^{-t} exactly; forming 1 - v cancels to 0 in float64 beyond t ~ 37.
    weight = (1 - eps) * np.exp(-t) * depth * np.exp(xi - xi_end)
    # pieces: [eps, v(L)] with Xi = 0; the packet; [v(2L), 1) with Xi = xi_end
    before = np.log((1 - eps) * (1 - np.exp(-depth)))
    during = np.log(0.5 * step * np.sum(weight[1:] + weight[:-1])) + xi_end
    after = np.log((1 - eps) * np.exp(-2 * depth)) + xi_end
    return np.logaddexp(np.logaddexp(before, during), after)


def jensen_log_minorant(eps, lam, amplitude, depth):
    """H(p_lambda) + (amplitude^2 / 4) q_lambda(h_L), the Jensen bound on log u_*."""
    x, w = gauss_legendre(200, 0.0, 1.0)
    t = depth * (1 + x)
    v = depth_to_v(t, eps)
    _, df, _ = bump(x)
    ql = np.sum(w * depth * v * np.exp((1 - lam) * t) * (df / depth) ** 2) / (1 - eps)
    return jensen_entropy(lam, eps) + 0.25 * amplitude**2 * ql


# ------------------------------------------------------------- H^2 geometry

def h2_speed2(r, r_dot, phi_dot):
    """|z'|^2 in geodesic polar coordinates of the curvature -1 plane."""
    return r_dot**2 + np.sinh(r) ** 2 * phi_dot**2


def circle_xi(v, eps, radius, rate):
    """Exact Xi(v) for r = radius, phi = rate (s - eps): (1/8) sinh^2 r rate^2 (v^2 - eps^2)."""
    return np.sinh(radius) ** 2 * rate**2 * (v * v - eps * eps) / 8


def holonomy_rate(r, phi_dot):
    """Rotation rate of a parallel vector relative to (e_r, e_phi): -cosh(r) phi'."""
    return -np.cosh(r) * phi_dot


def parallel_transport_angle(radius_fn, phi_fn, s0, s1, steps=4000):
    """Integrate D V / ds = 0 in polar coordinates (RK4) and return the angle of V in (e_r, e_phi)."""
    def field(s, y):
        r, dr = radius_fn(s)
        _, dphi = phi_fn(s)
        vr, vphi = y
        # Gamma^r_{phi phi} = -sinh cosh, Gamma^phi_{r phi} = coth
        return np.array([np.sinh(r) * np.cosh(r) * dphi * vphi,
                         -(np.cosh(r) / np.sinh(r)) * (dr * vphi + dphi * vr)])
    y, s, ds = np.array([1.0, 0.0]), s0, (s1 - s0) / steps
    for _ in range(steps):
        k1 = field(s, y)
        k2 = field(s + ds / 2, y + ds * k1 / 2)
        k3 = field(s + ds / 2, y + ds * k2 / 2)
        k4 = field(s + ds, y + ds * k3)
        y, s = y + ds * (k1 + 2 * k2 + 2 * k3 + k4) / 6, s + ds
    r, _ = radius_fn(s1)
    return np.arctan2(np.sinh(r) * y[1], y[0])


# ---------------------------------------------------- finite-N mode counting

def _lattice_count(costs, left):
    """#{n in N^len(costs) : sum costs_k n_k <= left} by exact recursion."""
    if not costs:
        return 1
    head = costs[0]
    return sum(_lattice_count(costs[1:], left - n * head)
               for n in range(int(left // head) + 1))


def count_unsubtracted(nus, budget):
    """#{n in N^N : sum nu_k (2 n_k + 1) <= budget}, exact for rational inputs."""
    nus = [Fraction(x) for x in nus]
    left = Fraction(budget) - sum(nus)
    return 0 if left < 0 else _lattice_count([2 * x for x in nus], left)


def count_normal_ordered(nus, budget):
    """#{n in N^N : sum 2 nu_k n_k <= budget}, exact for rational inputs."""
    return _lattice_count([2 * Fraction(x) for x in nus], Fraction(budget))


def odd_compositions(total, parts):
    """Compositions of total into exactly `parts` odd positive parts."""
    if parts == 0:
        return 1 if total == 0 else 0
    if total < parts or (total - parts) % 2:
        return 0
    return comb((total - parts) // 2 + parts - 1, parts - 1)


def equal_gap_count(modes, budget_over_gap):
    """Unsubtracted count for `modes` equal frequencies c with floor(budget / c) = M."""
    return sum(odd_compositions(j, modes) for j in range(budget_over_gap + 1))


def fibonacci(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a
