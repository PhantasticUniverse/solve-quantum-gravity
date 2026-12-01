"""Part I.A-B: exact spectral-escape countermodels (mode shift, Audit 17's escaping basis, Audit 21 dyadic running)."""

import math
from fractions import Fraction

import mpmath as mp
import numpy as np
import sympy as sp

from spectral_escape import (
    audit21_angle_schedule,
    chain_product,
    escaping_basis_clock,
    f12_shell_weight,
    log_cos_schedule,
    mode_shift_clock,
    running_clock,
    running_vector,
    running_vector_by_rotations,
    shell_occupancy,
    spectral_projection,
    weighted_shell_increment,
)


def test_mode_shift_and_audit17_basis_escape_with_rank_one_zero_eigenvalue():
    """T_N = I - |e_N><e_N|: rank P_N = 1 with eigenvalue exactly 0 at every cutoff, yet ||P_N phi|| -> 0 for a
    fixed phi of full support, while T_N -> I strongly (so the limit has no spectrum in [0, l], l < 1).  Audit 17's
    monotone escapingBasisEnergy clock has increasing forms, zero energy on the moving label, and a generalised
    resolvent tending to 0 on fixed vectors (empty limiting form domain)."""
    dim, ell = 160, 0.5
    phi = 1.0 / np.arange(1, dim + 1)
    phi /= np.linalg.norm(phi)
    overlaps = []
    for n in (4, 8, 16, 32, 64, 128):
        T = mode_shift_clock(n, dim)
        w = np.linalg.eigvalsh(T)
        assert w[0] == 0.0 and np.all(w[1:] == 1.0)
        P = spectral_projection(T, 0.0, ell)
        assert round(np.trace(P)) == 1 and np.allclose(P[n - 1, n - 1], 1.0, atol=1e-14)
        overlaps.append(float(np.linalg.norm(P @ phi)))
        # strong convergence T_N -> I on phi: ||(T_N - I) phi|| = |phi_N|
        assert math.isclose(float(np.linalg.norm((T - np.eye(dim)) @ phi)), phi[n - 1], rel_tol=1e-12)
    assert all(b < a / 1.9 for a, b in zip(overlaps, overlaps[1:]))
    assert math.isclose(overlaps[-1], phi[127], rel_tol=1e-12) and overlaps[-1] < 0.01
    # Audit 17 CutoffDiagnostics.escaping_basis_energy_separates_pointwise_uniform, as operators
    prev = None
    for n in (2, 4, 8, 16, 32, 64):
        E = escaping_basis_clock(n, dim)
        if prev is not None:
            assert np.all(np.diag(E) >= np.diag(prev))  # q_n <= q_{n+1}
        assert E[n, n] == 0.0 and E[0, 0] == n
        P = spectral_projection(E, 0.0, ell)
        assert round(np.trace(P)) == dim - n  # positive (here infinite-in-the-limit) rank
        R = np.diag(1 / (np.diag(E) + 1))
        tail = math.sqrt(float(np.sum(phi[n:] ** 2)))
        assert math.isclose(float(np.linalg.norm(P @ phi)), tail, rel_tol=1e-12)
        assert np.linalg.norm(R @ phi) <= 1 / (n + 1) + tail + 1e-15
        prev = E
    assert float(np.linalg.norm(spectral_projection(escaping_basis_clock(64, dim), 0, ell) @ phi)) < 0.13


def test_dyadic_running_chain_escapes_with_summable_f12_shells():
    """Composed with Audit 21: at dyadic cutoffs N = 2^m the clock Lam (I - |psi_N><psi_N|) has rank P_N = 1 and
    eigenvalue 0, psi_N is the product of Givens rotations with cumulative log-fidelity lam log N, every fixed e_j has
    ||P_N e_j||^2 = N^{-2 lam} (j^{2 lam} - (j-1)^{2 lam}) (geometric in m), the both-new (F.12)-weighted shell
    increment is bounded by the zero-lag shell weight S_N(0) = sum_{N<k<=2N} k^-2 (summable over m), while the
    unweighted shell occupancy is the constant 1 - 2^{-2 lam}."""
    k, N, lam = sp.symbols("k N lam", positive=True)
    # telescoping unit norm, exactly at lam = 1/2 and lam = 1/4 for symbolic N
    for lv in (sp.Rational(1, 2), sp.Rational(1, 4)):
        tel = sp.summation(k ** (2 * lv) - (k - 1) ** (2 * lv), (k, 1, N))
        assert sp.simplify(tel - N ** (2 * lv)) == 0
    for lam_v in (0.5, 0.25):
        prev_overlap = None
        for m in range(1, 9):
            n = 2**m
            psi = running_vector(n, lam_v)
            assert np.allclose(psi, running_vector_by_rotations(n, log_cos_schedule(lam_v)), atol=1e-14)
            assert math.isclose(float(psi @ psi), 1.0, rel_tol=1e-13)
            T = running_clock(n, lam_v, big=2.0)
            w = np.linalg.eigvalsh(T)
            assert abs(w[0]) < 1e-12 and np.allclose(w[1:], 2.0, atol=1e-12)
            P = spectral_projection(T, 0.0, 1.0)
            assert round(np.trace(P)) == 1
            e3 = np.zeros(n)
            if n >= 3:
                e3[2] = 1.0
                ov = float(e3 @ P @ e3)
                assert math.isclose(ov, (3 ** (2 * lam_v) - 2 ** (2 * lam_v)) / n ** (2 * lam_v), rel_tol=1e-10)
                if prev_overlap is not None:
                    assert math.isclose(ov / prev_overlap, 2 ** (-2 * lam_v), rel_tol=1e-10)
                prev_overlap = ov
            assert math.isclose(shell_occupancy(n, lam_v), 1 - 2 ** (-2 * lam_v), rel_tol=1e-12)
            s_n = f12_shell_weight(n)
            inc = weighted_shell_increment(n, lam_v)
            assert inc <= float(s_n)
            if lam_v == 0.5:  # uniform psi_2N: increment = S_N(0)/(2N) exactly
                assert math.isclose(inc, float(s_n) / (2 * n), rel_tol=1e-12)
            else:  # lam = 1/4: |<e_k, psi_2N>|^2 = (sqrt k - sqrt(k-1))/sqrt(2N) on the new shell only
                new_shell = range(n + 1, 2 * n + 1)
                closed = (2 * n) ** -0.5 * sum((math.sqrt(j) - math.sqrt(j - 1)) / j**2 for j in new_shell)
                assert math.isclose(inc, closed, rel_tol=1e-12)
    # (F.12) zero-lag weight: exact rational = trigamma difference; S_N N in [1/4, 1]; dyadic sum < 1
    mp.mp.dps = 40
    total = Fraction(0)
    for m in range(0, 12):
        n = 2**m
        s_n = f12_shell_weight(n)
        assert abs(mp.mpf(s_n.numerator) / s_n.denominator - (mp.psi(1, n + 1) - mp.psi(1, 2 * n + 1))) < mp.mpf(10) ** -35
        assert Fraction(1, 4) <= s_n * n <= 1
        total += s_n
    assert total < 1 and f12_shell_weight(3) == Fraction(1, 16) + Fraction(1, 25) + Fraction(1, 36)
    for n in (1, 3, 8):  # Audit 21 shells.py: radial / s_b^2 at mean dimensionless area s_b
        assert f12_shell_weight(n, s_b=3) == f12_shell_weight(n, 1) / 9
    # a fixed phi of full support escapes: <psi_N, phi> = H_N / sqrt(N) at lam = 1/2
    for n in (2**10, 2**14):
        psi = running_vector(n, 0.5)
        phi = 1.0 / np.arange(1, n + 1)
        assert math.isclose(float(psi @ phi), float(sum(1 / j for j in range(1, n + 1))) / math.sqrt(n), rel_tol=1e-10)
    assert float(running_vector(2**14, 0.5) @ (1.0 / np.arange(1, 2**14 + 1))) < 0.085


def test_givens_chain_survival_iff_square_summable_angles():
    """Infinite-product lemma for Givens chains: <e_1, psi_N> = prod cos t_k has a positive limit iff
    sum sin^2 t_k < inf.  Audit 21's literal increments t_k = lam log(k/(k-1)) (lam = pi/(4 log 2), cumulative
    angle m pi/4 at N = 2^m) are square-summable: used as mixing angles into new modes they do NOT escape (psi_N is
    Cauchy, ||P_N e_1|| -> a positive limit).  The log-cos schedule with the same lam log N running escapes exactly as
    N^{-lam}."""
    lam = math.pi / (4 * math.log(2))
    sched = audit21_angle_schedule(lam)
    for m in (3, 6, 10):
        n = 2**m
        cum = sum(lam * math.log(k / (k - 1)) for k in range(2, n + 1))
        assert math.isclose(cum, m * math.pi / 4, rel_tol=1e-12)
    vals = {m: chain_product(sched, 2**m) for m in (8, 12, 16)}
    assert vals[8] > vals[12] > vals[16] > 0.5
    assert vals[12] - vals[16] < 1e-4
    # rigorous positive lower bound of the infinite product: tail sum of t_k^2 <= lam^2 / (K - 1)
    K = 2**16
    lower = vals[16] * (1 - lam**2 / (2 * (K - 1)))
    assert 0.511 < lower < vals[16]
    # Cauchy: <psi_N, psi_M> = prod_{M<k<=N} cos t_k -> 1, so psi_N converges in norm (survival)
    p_n = running_vector_by_rotations(2**12, sched)
    p_m = running_vector_by_rotations(2**11, sched)
    inner = float(p_n[: 2**11] @ p_m)
    assert math.isclose(inner, chain_product(sched, 2**12) / chain_product(sched, 2**11), rel_tol=1e-10)
    # ||psi_2M - psi_M||^2 = 2 - 2 prod ~ sum_{M<k<=2M} t_k^2 ~ lam^2/(2M): norm-Cauchy at rate M^{-1/2}
    assert math.isclose(math.sqrt(2 - 2 * inner), lam / math.sqrt(2 * 2**11), rel_tol=0.01)
    assert math.isclose(float(p_n[0]), vals[12], rel_tol=1e-10)
    # log-cos schedule: prod = N^{-lam'} exactly, sum sin^2 diverges like 2 lam' log N
    for lam2 in (0.25, 0.5, 1.0):
        sc = log_cos_schedule(lam2)
        for n in (64, 4096):
            assert math.isclose(chain_product(sc, n), n ** (-lam2), rel_tol=1e-10)
        s2 = [sum(1 - sc(k) ** 2 for k in range(2, n + 1)) for n in (2**8, 2**12)]
        assert math.isclose((s2[1] - s2[0]) / math.log(16), 2 * lam2, rel_tol=0.02)
    # the same lam is square-summable as an angle but not as a log-fidelity
    s_angle = sum((lam * math.log(k / (k - 1))) ** 2 for k in range(2, 2**16))
    assert s_angle < lam**2 * math.pi**2 / 6
