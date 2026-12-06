"""Foliation change and its cocycle, Sec. 4.2 (v2 pp. 28–29), Sec. 7.4 (p. 62).

Classical model: two spacelike-separated regions X = A, B, each an oscillator H_X = (p² + ω_X² q²)/2
with a c-number term e_X (a stand-in for field-independent boundary terms).  Σ_t advances A first and
Σ'_t advances B first; both coincide at t = 0 and t = 1.  φ = (q_A, p_A, q_B, p_B) is the data on Σ_t, so
ι_t = id and ι'_t = Φ^A_{s_A} × Φ^B_{s_B} with s_X = τ'_X - τ_X (the solution carried from Σ_t to Σ'_t).
"""

import itertools

import numpy as np
import sympy as sp

t, a_shift = sp.symbols("t a", real=True)
sigma = sp.Symbol("sigma", real=True)
qA, pA, qB, pB = sp.symbols("q_A p_A q_B p_B", real=True)
wA, wB = sp.symbols("omega_A omega_B", positive=True)
eA, eB = sp.symbols("e_A e_B", real=True)
PHI = (qA, pA, qB, pB)
REGIONS = ((qA, pA, wA, eA), (qB, pB, wB, eB))


def local_times(primed):
    """τ_A, τ_B on Σ_t (A first) or Σ'_t (B first); equal at t = 0 and t = 1."""
    bump = a_shift * t * (1 - t)
    return (t - bump, t + bump) if primed else (t + bump, t - bump)


def flow(q, p, w, s):
    """Exact oscillator flow Φ_s of H = (p² + ω² q²)/2."""
    return q * sp.cos(w * s) + p / w * sp.sin(w * s), p * sp.cos(w * s) - q * w * sp.sin(w * s)


def hamiltonian(q, p, w):
    return (p**2 + w**2 * q**2) / 2


def model(include_theta=True, chi_sign=1):
    """All objects of (4.7a)–(4.8a) for the two-region model, as SymPy expressions in (φ, t)."""
    tau, taup = local_times(False), local_times(True)
    H_c = sum(sp.diff(tt, t) * (hamiltonian(q, p, w) + e) for tt, (q, p, w, e) in zip(tau, REGIONS))
    image, chi_p, action, theta_dt, Hp = [], 0, 0, 0, 0
    for tt, ttp, (q, p, w, e) in zip(tau, taup, REGIONS):
        s = ttp - tt
        qs, ps = flow(q, p, w, sigma)
        lag = ps * sp.diff(qs, sigma) - hamiltonian(qs, ps, w)     # p q̇ - H along the flow
        gen = sp.integrate(sp.expand(lag), (sigma, 0, s))           # Φ_s^*(p dq) - p dq = d(gen)
        chi_p += gen
        action += gen - e * s                                       # oriented action Σ_t -> Σ'_t
        qi, pi = flow(q, p, w, s)
        image += [qi, pi]
        theta_dt += pi * sp.diff(qi, t)                             # Θ(∂_t ι'_t), Θ = p dq
        Hp += sp.diff(ttp, t) * (hamiltonian(qi, pi, w) + e)
    H_cp = Hp - (theta_dt if include_theta else 0) + chi_sign * sp.diff(chi_p, t)
    return dict(H_c=H_c, H_cp=H_cp, chi=sp.Integer(0), chi_p=chi_p, I=action, image=image, theta_dt=theta_dt,
                H=H_c, Hp=Hp)


def pullback_one_form(image):
    """Components of (ι'_t)^*(Σ p dq) on φ."""
    comps = []
    for x in PHI:
        comps.append(sum(image[2 * k + 1] * sp.diff(image[2 * k], x) for k in range(2)))
    return comps


# --------------------------------------------------------------------------- quantization (Sec. 7.4)
def ladder(n):
    a = np.diag(np.sqrt(np.arange(1, n)), 1)
    return a


def canonical_pair(n, hbar):
    a = ladder(n)
    q = np.sqrt(hbar / 2) * (a + a.T)
    p = 1j * np.sqrt(hbar / 2) * (a.T - a)
    return q, p


def weyl_word(letters, q, p):
    """Weyl (totally symmetric) quantization of a monomial given as a multiset of 'q'/'p'."""
    mats = {"q": q, "p": p}
    perms = set(itertools.permutations(letters))
    out = np.zeros_like(q, dtype=complex)
    for word in perms:
        m = np.eye(q.shape[0], dtype=complex)
        for letter in word:
            m = m @ mats[letter]
        out += m
    return out / len(perms)


def normal_monomial(m, k, n, hbar):
    """Normal (a† left of a) quantization of the symbol q^m p^k, q = √(ℏ/2)(α + ᾱ), p = i√(ℏ/2)(ᾱ - α)."""
    al, alb = sp.symbols("alpha alphabar")
    sym = sp.expand((sp.sqrt(sp.Rational(1, 2)) * (al + alb)) ** m * (sp.I * sp.sqrt(sp.Rational(1, 2)) * (alb - al)) ** k)
    a = ladder(n)
    out = np.zeros((n, n), dtype=complex)
    for (j_bar, j), coeff in sp.Poly(sym, alb, al).terms():
        out += complex(coeff) * np.linalg.matrix_power(a.T, j_bar) @ np.linalg.matrix_power(a, j)
    return out * hbar ** ((m + k) / 2)


def quantize(terms, scheme, n, hbar):
    """Linear quantization of Σ c_{mk} q^m p^k; Q(1) = 1 for both schemes."""
    q, p = canonical_pair(n, hbar)
    out = np.zeros((n, n), dtype=complex)
    for (m, k), coeff in terms.items():
        if scheme == "weyl":
            out += coeff * (weyl_word("q" * m + "p" * k, q, p) if m + k else np.eye(n))
        else:
            out += coeff * normal_monomial(m, k, n, hbar)
    return out


def evolve(generator, times):
    """Time-ordered exponential of -i/ℏ ∫ G(t) dt by midpoint steps (ℏ is inside the generator)."""
    u = np.eye(generator(times[0]).shape[0], dtype=complex)
    for t0, t1 in zip(times[:-1], times[1:]):
        g = generator(0.5 * (t0 + t1))
        vals, vecs = np.linalg.eigh(0.5 * (g + g.conj().T))
        u = (vecs * np.exp(-1j * (t1 - t0) * vals)) @ vecs.conj().T @ u
    return u


# --------------------------------------------------------------------------- chart dependence
qs_, hb = sp.symbols("q hbar", real=True)
psi = sp.Function("psi")


def p_op(expr, n=1):
    for _ in range(n):
        expr = -sp.I * hb * sp.diff(expr, qs_)
    return expr


def weyl_p_power_times(f, n, state):
    """Weyl quantization of p^n f(q) acting on a state: 2^{-n} Σ_k C(n,k) p^k f p^{n-k}."""
    return sum(sp.binomial(n, k) * p_op(f * p_op(state, n - k), k) for k in range(n + 1)) / 2**n


# --------------------------------------------------------------------------- constraints-first comparator
def virasoro_vacuum_norm(m, modes):
    """⟨0| L_m L_{-m} |0⟩ for a chiral boson with oscillators α_1..α_modes (c = 1), exact rationals."""
    # L_{-m}|0⟩ = ½ Σ_{k=1}^{m-1} α_{-k} α_{-(m-k)} |0⟩ ; states are sorted tuples of creation labels.
    from fractions import Fraction

    state = {}
    for k in range(1, m):
        key = tuple(sorted((k, m - k)))
        state[key] = state.get(key, Fraction(0)) + Fraction(1, 2)
    # norm with [α_j, α_{-k}] = j δ_jk: ⟨k1 k2|k1 k2⟩ = k1 k2 (1 + δ_{k1 k2})
    total = Fraction(0)
    for (k1, k2), c in state.items():
        if k2 > modes:
            continue
        total += c * c * k1 * k2 * (2 if k1 == k2 else 1)
    return total
