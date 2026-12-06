"""Finite Fock cuts for a two-sided boson-pair comparator to (D.47).

Each mode contributes Schmidt amplitudes q_j**(k/2), with vacuum amplitude
one and q_j = a/j**p, a = exp(-1/g**2). A cut keeps modes 1..M and
occupations 0..K, with remaining modes in their vacua. Its one-side weight
has no cutoff-independent positive floor. For p=1 the infinite Schmidt
vector has divergent squared norm, so only its finite cuts are normalized.
"""

from mpmath import mp


def pair_replica(modes, a, p, n, occupation=None):
    """Compute the one-side trace ratio by finite geometric sums per mode.

    occupation=None removes the occupation cutoff at fixed mode count.
    """
    if modes < 1 or not 0 < a < 1 or p not in (1, 2) or n <= 1:
        raise ValueError("Require M >= 1, 0 < a < 1, p in {1, 2} and n > 1")
    if occupation is not None and occupation < 0:
        raise ValueError("Occupation cutoff must be nonnegative")
    a = mp.mpf(a)
    n = mp.mpf(n)
    terms = []
    for j in range(1, modes + 1):
        q = a / j**p
        term = n * mp.log1p(-q) - mp.log1p(-q**n)
        if occupation is not None:
            x = q**(occupation + 1)
            term += mp.log1p(-x**n) - n * mp.log1p(-x)
        terms.append(term)
    return mp.exp(mp.fsum(terms))


def occupation_log_bound(a, p, n, occupation):
    """Uniform upper bound on log(R_M,K / R_M,infinity), for n > 1.

    Each discarded tail x=q_j**(K+1) contributes log(1-x**n)-n*log(1-x)
    between zero and n*x/(1-x). Summing over every j bounds all finite M.
    """
    power = p * (occupation + 1)
    if power <= 1:
        raise ValueError("The summable occupation error requires p*(K+1) > 1")
    largest_tail = mp.mpf(a)**(occupation + 1)
    return n * largest_tail * mp.zeta(power) / (1 - largest_tail)


def harmonic_purity(modes, a):
    """Exact p=1, n=2, K=infinity product, evaluated without a mode loop."""
    return mp.gammaprod([modes + 1 - a, 1 + a], [modes + 1 + a, 1 - a])


def inverse_square_purity(a):
    """p=2, n=2 after both cutoffs, from the sine and sinh Euler products."""
    angle = mp.pi * mp.sqrt(a)
    return mp.sin(angle) / mp.sinh(angle)
