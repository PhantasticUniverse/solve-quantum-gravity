"""Part II: flat s-wave two-cone focusing clock, Bogoliubov matrix and vertex moments.

Conventions follow Venkateswaran (Zenodo 10.5281/zenodo.24744281, Sec. 2) with
chi = rho phi on the unit past cone, tau = rho^2 and
Omega(a, b) = int_0^1 (a b' - a' b) d rho,  H(a, b) = 4 pi int_0^1 rho phi_a' phi_b' d rho,
H(psi, phi) = Omega(psi, A phi).  The vertex kernel follows Zenodo
10.5281/zenodo.24744631, Sec. 2.  Every formula here is re-derived in PROOF.md.
"""

from functools import lru_cache

import mpmath as mp
import numpy as np


@lru_cache(maxsize=None)
def _legendre(n):
    return np.polynomial.legendre.leggauss(n)


def composite_nodes(edges, order=16):
    """Gauss-Legendre nodes and weights on consecutive panels with the given edges."""
    x, w = _legendre(order)
    left, right = np.asarray(edges[:-1])[:, None], np.asarray(edges[1:])[:, None]
    return (0.5 * (right - left) * x + 0.5 * (right + left)).ravel(), \
        (0.5 * (right - left) * w).ravel()


# ------------------------------------------------------------------ Bessel

_THETA = 2 * np.pi * np.arange(96) / 96


def _hankel_coefficients(order, terms=24):
    mu, out, term = 4 * order * order, [1.0], 1.0
    for k in range(1, terms):
        term *= (mu - (2 * k - 1) ** 2) / (k * 8)
        out.append(term)
    return np.array(out)


_A0, _A1 = _hankel_coefficients(0), _hankel_coefficients(1)


def bessel_j(order, x):
    """J_0 or J_1 for real x >= 0: periodic trapezoid rule below 20, Hankel series above."""
    x = np.asarray(x, dtype=float)
    out = np.empty_like(x)
    small = x <= 20
    xs = x[small][..., None]
    out[small] = np.mean(np.cos(order * _THETA - xs * np.sin(_THETA)), axis=-1)
    xl = x[~small]
    coeff = _A0 if order == 0 else _A1
    powers = xl[..., None] ** -np.arange(len(coeff))
    signs = np.array([1, 1, -1, -1] * (len(coeff) // 4))
    even, odd = (coeff * signs * powers)[..., ::2].sum(-1), (coeff * signs * powers)[..., 1::2].sum(-1)
    chi = xl - (order / 2 + 0.25) * np.pi
    out[~small] = np.sqrt(2 / (np.pi * xl)) * (even * np.cos(chi) - odd * np.sin(chi))
    return out


@lru_cache(maxsize=None)
def bessel_zeros(count):
    """Positive zeros j_{1,n}, n = 1..count."""
    return np.array([float(mp.besseljzero(1, n)) for n in range(1, count + 1)])


# ------------------------------------------------------------ cone data

def transport(chi):
    """(E chi)(rho) = chi(1) - chi(1 - rho)."""
    return lambda rho: chi(1) - chi(1 - rho)


def in_mode(nu, rho):
    """b_nu(rho) = rho e^{-i nu rho^2} J_0(nu rho^2) and its rho-derivative."""
    x = nu * rho * rho
    j0, j1 = bessel_j(0, x), bessel_j(1, x)
    phase = np.exp(-1j * x)
    return rho * phase * j0, phase * (j0 * (1 - 2j * x) - 2 * x * j1)


def mode_norm(nu):
    """Klein-Gordon norm N_nu = nu J_0(nu)^2 of the in-mode."""
    return nu * bessel_j(0, nu) ** 2


def omega_form(a, da, b, db, weights):
    """Bilinear Omega(a, b) = int (a b' - a' b) from samples on quadrature nodes."""
    return np.sum(weights * (a * db - da * b), axis=-1)


@lru_cache(maxsize=4)
def bogoliubov(count, panels=400, order=12):
    """alpha_mn, beta_mn (m, n <= count) from the boundary-plus-integral identity.

    With A(s) = a(1 - s): Omega(a, E b) = -A(0) b(1) + 2 int_0^1 A(s) b'(s) ds.
    beta_mn = i Omega(a_m, E b_n) / sqrt(N_m N_n) with a_m = conj(b_m), and
    alpha_mn = -i Omega(conj(a_m), E b_n) / sqrt(N_m N_n).
    """
    nu = bessel_zeros(count)
    s, w = composite_nodes(np.linspace(0.0, 1.0, panels + 1), order)
    b, db = in_mode(nu[:, None], s[None, :])
    back, _ = in_mode(nu[:, None], 1 - s[None, :])
    end, _ = in_mode(nu, np.ones(1))
    norm = np.sqrt(mode_norm(nu))
    out_back = back.conj()
    pair_beta = -np.outer(end.conj(), end) + 2 * (out_back * w) @ db.T
    pair_alpha = -np.outer(end, end) + 2 * (back * w) @ db.T
    scale = np.outer(norm, norm)
    return -1j * pair_alpha / scale, 1j * pair_beta / scale


def wedge_remainder(beta, nu):
    """R_mn = 2 i sqrt(kappa_m lambda_n) beta_mn - 1."""
    return 2j * np.sqrt(np.outer(nu, nu)) * beta - 1


def harmonic_test_vector(start, count):
    """x_n = (n L)^{-1/2} on I = {start, ..., floor(start^{3/2})}, L = sum_I 1/n."""
    stop = int(np.floor(start ** 1.5))
    n = np.arange(1, count + 1)
    inside = (n >= start) & (n <= stop)
    level = np.sum(1.0 / n[inside])
    return np.where(inside, 1 / np.sqrt(n * level), 0.0), level


# ------------------------------------------------- Galerkin clock spectrum

def galerkin_frequencies(degree=41, nodes=200):
    """Clock frequencies on the reduced sector from polynomial data phi(tau).

    Basis p_j(tau) = P_j(2 tau - 1) - P_j(-1), j = 1..degree (so p_j(0) = 0,
    which fixes the shift), restricted to Q(phi) = phi(1) - int_0^1 phi d tau = 0.
    Then H = 8 pi int tau phi_a' phi_b' and Omega = int tau (phi_a phi_b' - phi_b phi_a'),
    and the frequencies are 1 / |eig T| with Omega = H T.
    """
    t, w = composite_nodes(np.array([0.0, 1.0]), nodes)
    legendre, unit = np.polynomial.legendre, np.eye(degree + 1)
    phi = np.array([legendre.legval(2 * t - 1, unit[j]) - legendre.legval(-1, unit[j])
                    for j in range(1, degree + 1)])
    dphi = np.array([2 * legendre.legval(2 * t - 1, legendre.legder(unit[j]))
                     for j in range(1, degree + 1)])
    end = np.array([legendre.legval(1, unit[j]) - legendre.legval(-1, unit[j])
                    for j in range(1, degree + 1)])
    charge = end - phi @ w
    basis = np.linalg.svd(charge[None, :])[2][1:]
    h = basis @ (8 * np.pi * (dphi * t * w) @ dphi.T) @ basis.T
    om = (phi * t * w) @ dphi.T
    om = basis @ (om - om.T) @ basis.T
    inverse = np.linalg.inv(np.linalg.cholesky(h))
    mu = np.abs(np.linalg.eigvals(inverse @ om @ inverse.T).imag)
    return np.sort(1 / mu[mu > 1e-14])[::2]


# ---------------------------------------------- vertex moment criterion

def bump_window(low, high):
    """Smooth unit-integral bump on [low, high] as (callable) w(R)."""
    centre, half = 0.5 * (low + high), 0.5 * (high - low)
    y, wy = composite_nodes(np.linspace(-1, 1, 129), 16)
    mass = half * np.sum(wy * np.exp(-1 / (1 - y * y)))

    def window(r):
        z = (np.asarray(r, dtype=float) - centre) / half
        inside = np.abs(z) < 1
        out = np.zeros_like(z)
        out[inside] = np.exp(-1 / (1 - z[inside] ** 2)) / mass
        return out
    return window


def window_moments(window, orders, support=(0.0, 1.0)):
    """L_j = int w(R) R^{-j} dR."""
    r, w = composite_nodes(np.linspace(support[0], support[1], 2001), 16)
    values = window(r)
    return np.array([np.sum(w * values * r ** (-j)) for j in orders])


def amplitude(window, u, r, upper):
    """A(u, r) = int_{R > u + r} w(R) (R - u - r) / (R - u) dR for one u and an array r.

    A = Theta(u + r) - r G_u(u + r) with tails Theta(x) = int_x w and
    G_u(x) = int_x w(R) / (R - u) dR, accumulated from upper downwards with an
    8-point rule between consecutive breakpoints (the cuts merged with a fine grid).
    """
    x8, w8 = _legendre(8)
    cuts = np.minimum(u + np.asarray(r, dtype=float), upper)
    points = np.union1d(cuts, np.linspace(u, upper, 801))
    left, right = points[:-1, None], points[1:, None]
    nodes = 0.5 * (right - left) * x8 + 0.5 * (right + left)
    weights = 0.5 * (right - left) * w8 * window(nodes)
    theta = np.append(np.cumsum(weights.sum(1)[::-1])[::-1], 0.0)
    tail = np.append(np.cumsum((weights / (nodes - u)).sum(1)[::-1])[::-1], 0.0)
    where = np.searchsorted(points, cuts)
    return theta[where] - r * tail[where]


def gamma(t):
    """gamma(t) = e^{-it} (1 + i t) - 1, with a series below |t| = 1e-2."""
    t = np.asarray(t, dtype=float)
    series = t * t / 2 - 1j * t**3 / 3 - t**4 / 8 + 1j * t**5 / 30
    return np.where(np.abs(t) < 1e-2, series, np.exp(-1j * t) * (1 + 1j * t) - 1)


class PairKernel:
    """P(omega, omega') = B_w(z_omega, z_omega') on a fixed (u, r) product grid.

    With z_omega(s) = (e^{-i omega s} - 1) / sqrt(4 pi omega) one finds
    d_v f[z_omega] = -e^{-i omega u} gamma(omega r) / (r^2 sqrt(4 pi omega)), hence
    P = (2 / sqrt(omega omega')) int du e^{-i (omega + omega') u}
        int dr A(u, r) r^{-3} gamma(omega r) gamma(omega' r).
    """

    def __init__(self, window, upper, uniform=0.01, finest=2e-5, order=12):
        grade = np.concatenate([[0.0], finest * 2.0 ** np.arange(0, 40)])
        grade = grade[grade < uniform]
        r_edges = np.concatenate([grade, np.arange(uniform, upper + uniform / 2, uniform)])
        self.r, self.wr = composite_nodes(r_edges, order)
        self.u, self.wu = composite_nodes(np.arange(0.0, upper + uniform / 2, uniform), order)
        self.a = np.vstack([amplitude(window, u, self.r, upper) for u in self.u])

    def __call__(self, omega, omega2):
        rad = self.wr * self.r ** -3 * gamma(omega * self.r) * gamma(omega2 * self.r)
        inner = self.a @ rad
        outer = np.sum(self.wu * np.exp(-1j * (omega + omega2) * self.u) * inner)
        return 2 * outer / np.sqrt(omega * omega2)


def vertex_kernel(l1, omega, omega2):
    """Leading kernel P^0 = -2 L_1 sqrt(omega omega') / (omega + omega')^2 for L_0 = 0."""
    return -2 * l1 * np.sqrt(omega * omega2) / (omega + omega2) ** 2


def cancelling_combination(moment_rows):
    """Coefficients c (c_1 = 1) with sum_k c_k L_j(w_k) = 0 for j = 0, 1."""
    rows = np.asarray(moment_rows, dtype=float)  # shape (3 windows, 2 moments)
    tail = np.linalg.solve(rows[1:].T, -rows[0])
    return np.concatenate([[1.0], tail])
