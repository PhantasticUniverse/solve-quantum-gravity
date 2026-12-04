"""Part II: finite energy under gluing (v3 Sec. 4.7) and the graviton S matrix (v3 Sec. 7.5).

Equation numbers are those printed in the arXiv:2611.34924v3 PDF.  The bracket is
B(v) = v e^{-Xi(v)} + int_v^1 e^{-Xi(w)} dw - e^{-Xi(1)} of (4.44); D(z) =
exp(sum_j z_j a_j^dag - conj(z_j) a_j) as in (7.7).  See PROOF.md.
"""

from itertools import permutations, product
from math import comb

import mpmath as mp
import numpy as np


# ------------------------------------------------------- classical bracket (4.43)
def bracket(xi, v, nodes=200):
    """Classical bracket of (4.44) for a scalar profile xi(w) (Gauss-Legendre on [v, 1])."""
    x, w = np.polynomial.legendre.leggauss(nodes)
    ws = 0.5 * (1 - v) * x + 0.5 * (1 + v)
    return v * np.exp(-xi(v)) + 0.5 * (1 - v) * np.sum(w * np.exp(-xi(ws))) - np.exp(-xi(1.0))


def bracket_parts_form(xi, dxi, v, nodes=200):
    """Right-hand side of (4.43): -int_v^1 w d_w exp(-Xi(w)) dw."""
    x, w = np.polynomial.legendre.leggauss(nodes)
    ws = 0.5 * (1 - v) * x + 0.5 * (1 + v)
    return -0.5 * (1 - v) * np.sum(w * ws * (-dxi(ws)) * np.exp(-xi(ws)))


def piecewise_linear_bracket(knots, values, v):
    """Exact bracket for the piecewise-linear Xi through (knots, values), knots[0] = v, knots[-1] = 1."""
    total = v * np.exp(-values[0]) - np.exp(-values[-1])
    for (w0, w1), (x0, x1) in zip(zip(knots[:-1], knots[1:]), zip(values[:-1], values[1:])):
        slope = (x1 - x0) / (w1 - w0)
        total += (w1 - w0) * np.exp(-x0) if slope == 0 else (np.exp(-x0) - np.exp(-x1)) / slope
    return total


def flux_bound_chain(rho, weights):
    """(4.46): returns ((1/4pi) int rho eps0, sqrt(A/4pi)) for A = int rho^2 eps0 on a sphere grid."""
    first = np.sum(weights * rho) / (4 * np.pi)
    area = np.sum(weights * rho**2)
    return first, np.sqrt(area / (4 * np.pi))


def sphere_grid(n=24):
    """Gauss-Legendre in cos(theta) times a uniform phi grid: weights sum to 4 pi."""
    x, w = np.polynomial.legendre.leggauss(n)
    phi = np.linspace(0, 2 * np.pi, 2 * n, endpoint=False)
    ct, ph = np.meshgrid(x, phi, indexing='ij')
    return ct, ph, np.outer(w, np.full(2 * n, np.pi / n))


# -------------------------------------------------------- quantum bracket (4.44)
def expm_neg(M):
    """exp(-M) for a real symmetric matrix."""
    w, V = np.linalg.eigh(M)
    return (V * np.exp(-w)) @ V.T


WITNESS_A = np.array([[4.0, 0.0], [0.0, 0.0]])
WITNESS_D = 3.0 * np.outer([3.0, 1.0], [3.0, 1.0])  # B = A + D, D >= 0 of rank one


def monotone_family(A, D, v, power):
    """Xi(w) = A + ((w - v)/(1 - v))^power D: Loewner non-decreasing on [v, 1] since D >= 0."""
    return lambda w: A + ((w - v) / (1 - v)) ** power * D


def quantum_bracket(family, v, nodes=400):
    """B(v) = v e^{-Xi(v)} + int_v^1 e^{-Xi(w)} dw - e^{-Xi(1)} for a matrix family Xi(w)."""
    edges = 1 - (1 - v) * np.geomspace(1, 1e-6, 25)
    edges = np.concatenate([[v], edges[1:], [1.0]])
    x, w = np.polynomial.legendre.leggauss(nodes // 25 + 2)
    total = v * expm_neg(family(v)) - expm_neg(family(1.0))
    for lo, hi in zip(edges[:-1], edges[1:]):
        for xi, wi in zip(0.5 * (hi - lo) * x + 0.5 * (hi + lo), 0.5 * (hi - lo) * w):
            total = total + wi * expm_neg(family(xi))
    return total


def expm_neg_mpmath(M, dps=40):
    """Independent route for exp(-M): mpmath's Pade expm at the given precision."""
    with mp.workdps(dps):
        return mp.expm(-mp.matrix(M.tolist()))


# ------------------------------------------------------ glued area law (4.50)-(4.51)
def half_line_gaussian(m, var):
    """int_0^inf exp(-(s - m)^2 / (2 var)) ds."""
    sd = mp.sqrt(var)
    return sd * mp.sqrt(mp.pi / 2) * mp.erfc(-mp.mpf(m) / (sd * mp.sqrt(2)))


def packet_infidelity(sb, ds, delta):
    """1 - |<chi|chi_delta>|^2 on s >= 0 for chi ~ exp(-(s - sb)^2/(4 ds^2)) and (4.50)."""
    sb, ds, delta = mp.mpf(sb), mp.mpf(ds), mp.mpf(delta)
    var = ds**2
    log_overlap2 = (-delta**2 / (4 * var)
                    + 2 * mp.log(half_line_gaussian(sb + delta / 2, var))
                    - mp.log(half_line_gaussian(sb, var)) - mp.log(half_line_gaussian(sb + delta, var)))
    return -mp.expm1(log_overlap2)


def packet_infidelity_quadrature(sb, ds, delta):
    """Independent route: normalise chi and chi_delta numerically and integrate."""
    chi = lambda s: mp.exp(-(s - sb) ** 2 / (4 * ds**2))
    chid = lambda s: mp.exp(delta * s / (2 * ds**2)) * chi(s)
    top = sb + delta + 40 * ds
    nrm = lambda f: mp.quad(lambda s: f(s) ** 2, [0, sb, sb + delta, top])
    ov = mp.quad(lambda s: chi(s) * chid(s), [0, sb, sb + delta, top])
    return 1 - ov**2 / (nrm(chi) * nrm(chid))


def glued_moments(sb, ds, k, lam, sref=1):
    """Moments of the glued law p(s) ~ chi(s)^4 (s/sref)^k e^{lam s} on s >= 0.

    chi enters the glued amplitude twice (once per side of S), so |amplitude|^2 ~ chi^4;
    (s/sref)^k models a positive N-mode matching weight (k = alpha N); lam = 0 gives Psi_N
    and lam = 2 delta/ds^2 gives Psi_{N,delta}.  Returns (Z, <s>, density).
    """
    sb, ds, k, lam, sref = (mp.mpf(x) for x in (sb, ds, k, lam, sref))
    peak = sb / 2 + lam * ds**2 / 4 + mp.sqrt((sb / 2 + lam * ds**2 / 4) ** 2 + k * ds**2 / 2)
    logpeak = k * mp.log(peak / sref) - (peak - sb) ** 2 / ds**2 + lam * peak

    def dens(s):
        if s <= 0:
            return mp.mpf(0)
        return mp.exp(k * mp.log(s / sref) - (s - sb) ** 2 / ds**2 + lam * s - logpeak)
    pts = [0, peak / 2, peak, peak + 10 * ds, peak + 40 * ds]
    Z = mp.quad(dens, pts)
    mean = mp.quad(lambda s: s * dens(s), pts) / Z
    return Z, mean, dens, pts


def glued_probability_below(sb, ds, k, lam, s0):
    Z, _, dens, pts = glued_moments(sb, ds, k, lam)
    return mp.quad(dens, [0, min(s0, pts[1]), s0]) / Z if s0 > 0 else mp.mpf(0)


def eq451_bound(s, p, lam, s0):
    """(4.51) for a discrete law p on points s: returns (<s>_p, e^{lam s0 - 1}/(lam Pr_tilt(s <= s0))).

    The tilted law p e^{lam s} plays Psi_{N,delta}; <s>_p is recovered from it by the inverse tilt.
    """
    s, p = np.asarray(s, float), np.asarray(p, float)
    q = p * np.exp(lam * s)
    mean = np.sum(s * np.exp(-lam * s) * q) / np.sum(np.exp(-lam * s) * q)
    below = np.sum(q[s <= s0]) / np.sum(q)
    return mean, np.exp(lam * s0 - 1) / (lam * below)


def eq451_sides(sb, ds, k, delta, s0):
    """(4.51): <s>_{Psi_N} and the bound e^{lam s0 - 1}/(lam Pr_{N,delta}(s <= s0))."""
    lam = 2 * mp.mpf(delta) / mp.mpf(ds) ** 2
    _, mean, _, _ = glued_moments(sb, ds, k, 0)
    prob = glued_probability_below(sb, ds, k, lam, s0)
    return mean, mp.exp(lam * s0 - 1) / (lam * prob), lam, prob


def tail_ratio_bound(sb, ds, k, lam, s0, s1):
    """Exact bound Pr(s <= s0) <= (s0/s1)^k G(0, s0)/G(s1, inf) for s1 > s0 (any k >= 0).

    G(a, b) = int_a^b exp(-(s - sb)^2/ds^2 + lam s) ds; the bound decays like (s0/s1)^k.
    """
    g = lambda s: mp.exp(-(s - sb) ** 2 / ds**2 + lam * s)
    return (mp.mpf(s0) / s1) ** k * mp.quad(g, [0, s0]) / mp.quad(g, [s1, s1 + 60 * ds + abs(lam) * ds**2])


# --------------------------------------------------------- displacements (7.7)-(7.9)
def disp_elem(m, n, z):
    """<m|D(z)|n> = sqrt(n!/m!) z^(m-n) e^{-|z|^2/2} L_n^(m-n)(|z|^2) (and the mirror for m < n)."""
    z = mp.mpc(z)
    x = abs(z) ** 2
    if m >= n:
        return mp.sqrt(mp.factorial(n) / mp.factorial(m)) * z ** (m - n) * mp.exp(-x / 2) * mp.laguerre(n, m - n, x)
    return mp.sqrt(mp.factorial(m) / mp.factorial(n)) * (-mp.conj(z)) ** (n - m) * mp.exp(-x / 2) * mp.laguerre(m, n - m, x)


def ladder(K):
    return np.diag(np.sqrt(np.arange(1, K)), 1)


def disp_truncated(z, K):
    """exp(z a^dag - conj(z) a) on the K-level truncation, via the Hermitian generator."""
    a = ladder(K)
    G = z * a.T - np.conj(z) * a
    w, V = np.linalg.eigh(1j * G)
    return (V * np.exp(-1j * w)) @ V.conj().T


def moyal_phase(z, w):
    """exp(i Im(z . conj(w))) of (7.8) for complex vectors z, w."""
    return np.exp(1j * np.imag(np.dot(np.atleast_1d(z), np.conj(np.atleast_1d(w)))))


def compose_discrete(terms2, terms1):
    """(7.8) for U_i = sum_k D(z_k) (x) F_k: returns [(z + w, phase F2 F1)]."""
    return [(z + w, moyal_phase(z, w) * F2 @ F1) for z, F2 in terms2 for w, F1 in terms1]


def four_mode_element(z):
    """<34|D(z)|12>: one graviton removed from modes 1, 2 and created in 3, 4."""
    return disp_elem(0, 1, z[0]) * disp_elem(0, 1, z[1]) * disp_elem(1, 0, z[2]) * disp_elem(1, 0, z[3])


def polar_rule(nr=40, nphi=32):
    """Nodes and weights for int d^2z f(z) e^{-|z|^2} with f polynomial in z, conj(z): exact for low degree."""
    x, w = np.polynomial.laguerre.laggauss(nr)
    phi = 2 * np.pi * np.arange(nphi) / nphi
    z = (np.sqrt(x)[:, None] * np.exp(1j * phi)[None, :]).ravel()
    weights = (0.5 * w[:, None] * np.full(nphi, 2 * np.pi / nphi)[None, :]).ravel()
    return z, weights


def fourier_coefficient(m, n, z):
    """F(z) = Tr[D(z)^dag |m><n|]/pi = <n|D(-z)|m>/pi for one mode."""
    return disp_elem(n, m, -z) / mp.pi


# ---------------------------------------------------------- Fock words and orderings
def two_particle_basis(modes=4):
    return [s for s in product(range(3), repeat=modes) if sum(s) == 2]


def apply_word(word, state):
    """Apply a word [(mode, dagger), ...] (rightmost acts first) to {occupation: amplitude}."""
    for mode, dag in reversed(word):
        out = {}
        for occ, amp in state.items():
            k = occ[mode]
            if dag:
                new, factor = k + 1, np.sqrt(k + 1)
            elif k == 0:
                continue
            else:
                new, factor = k - 1, np.sqrt(k)
            key = occ[:mode] + (new,) + occ[mode + 1:]
            out[key] = out.get(key, 0) + amp * factor
        state = out
    return state


def mode_words(mode, m, n, ordering):
    """Quantize conj(z)^m z^n of one mode: 'normal' or 'weyl' (symmetrised over orderings)."""
    if ordering == 'normal':
        return [(1.0, [(mode, True)] * m + [(mode, False)] * n)]
    letters = [True] * m + [False] * n
    words = sorted(set(permutations(letters)))
    return [(1.0 / comb(m + n, m), [(mode, d) for d in w]) for w in words]


def monomial_matrix(powers, ordering, basis, hbar):
    """Matrix of hbar^(deg/2) Op(prod_j conj(z_j)^m_j z_j^n_j) on a number-conserving sector."""
    index = {s: i for i, s in enumerate(basis)}
    deg = sum(m + n for m, n in powers)
    terms = [(1.0, [])]
    for j, (m, n) in enumerate(powers):
        if m or n:
            terms = [(c1 * c2, w1 + w2) for c1, w1 in terms for c2, w2 in mode_words(j, m, n, ordering)]
    M = np.zeros((len(basis), len(basis)))
    for col, s in enumerate(basis):
        for c, word in terms:
            for occ, amp in apply_word(word, {s: 1.0}).items():
                M[index[occ], col] += c * amp
    return hbar ** (deg / 2) * M


def dressed_exchange_hamiltonian(g, mu, kappa, ordering, hbar, basis):
    """Quantize H_c = g X (1 + mu sum_j |z_j|^2) + kappa sum_j |z_j|^4, X = conj(z3 z4) z1 z2 + c.c."""
    exch = [[(0, 1), (0, 1), (1, 0), (1, 0)], [(1, 0), (1, 0), (0, 1), (0, 1)]]
    H = np.zeros((len(basis), len(basis)))
    for p in exch:
        H += g * monomial_matrix(p, ordering, basis, hbar)
        for j in range(4):
            q = [list(x) for x in p]
            q[j] = [q[j][0] + 1, q[j][1] + 1]
            H += g * mu * monomial_matrix([tuple(x) for x in q], ordering, basis, hbar)
    for j in range(4):
        q = [(0, 0)] * 4
        q[j] = (2, 2)
        H += kappa * monomial_matrix(q, ordering, basis, hbar)
    return H


def evolve(H, time, hbar):
    w, V = np.linalg.eigh(H)
    return (V * np.exp(-1j * w * time / hbar)) @ V.conj().T


ROTATION = (2, 3, 1, 0)  # pi/2 about e_y: mode 1 -> 3, 2 -> 4, 3 -> 2, 4 -> 1 (0-based images)


def rotation_operator(basis):
    index = {s: i for i, s in enumerate(basis)}
    P = np.zeros((len(basis), len(basis)))
    for col, s in enumerate(basis):
        image = [0] * 4
        for src, dst in enumerate(ROTATION):
            image[dst] = s[src]
        P[index[tuple(image)], col] = 1
    return P


def eq76_sides(S, basis):
    """(7.6): returns (<34|S|12>, (1/2)(<+|S|+> - <-|S|->))."""
    index = {s: i for i, s in enumerate(basis)}
    k12, k34 = np.zeros(len(basis)), np.zeros(len(basis))
    k12[index[(1, 1, 0, 0)]] = 1
    k34[index[(0, 0, 1, 1)]] = 1
    plus, minus = (k12 + k34) / np.sqrt(2), (k12 - k34) / np.sqrt(2)
    return k34 @ S @ k12, 0.5 * (plus @ S @ plus - minus @ S @ minus)


def weyl_correction_coefficient(basis, hbar=1.0):
    """<34| (H_W - H_N) |12> / (g mu hbar^3) for the dressed exchange."""
    index = {s: i for i, s in enumerate(basis)}
    diff = (dressed_exchange_hamiltonian(1.0, 1.0, 0.0, 'weyl', hbar, basis)
            - dressed_exchange_hamiltonian(1.0, 1.0, 0.0, 'normal', hbar, basis))
    return diff[index[(0, 0, 1, 1)], index[(1, 1, 0, 0)]] / hbar**3
