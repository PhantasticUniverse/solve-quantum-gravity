"""Part II.3: quantitative escape of fixed-window states in the regulated positive-rank regime."""

import math

import numpy as np

from bright_window import (
    accepted_vectors,
    oscillator_levels,
    compression_ratio,
    escape_bound_vector,
    flag_block,
    mogni_pair_strengths,
    window_bound,
    window_overlap,
)
from h2_transport import block_constant, mogni_c_eps
from spectral_escape import spectral_projection


def _psd_contraction(rng, dim):
    q, _ = np.linalg.qr(rng.standard_normal((dim, dim)))
    return (q * rng.uniform(0, 1, dim)) @ q.T


def test_window_escape_bound_abstract_saturation_and_cor32():
    """Theorem II.3 on random finite instances: T = (1/beta) sum_k (X_k^2 + Y_k^2) + S (so (H1) holds with beta = 4),
    C = sum_k [X_k, Y_k]/i, any 0 <= A <= 1 and Lam > 0, R = C - Lam A, r = max |<psi, R psi>| on ran P: then
    P A P <= eps P with eps = (beta l + r)/Lam and ||P phi|| <= sqrt(eps) ||A^{1/2} phi|| + ||(1 - A) phi||.  Both
    inequalities are attained in the two-dimensional model P = |p><p|, A = |b><b|, |<p, b>|^2 = eps, phi = b, also with
    eps carried entirely by the remainder (X = Y = 0, l = 0, r = Lam |<p, b>|^2), and the dark term is attained by
    P = |d><d|, phi = d (||P phi|| = 1 = ||(1 - A) phi||).  With A = 1
    and R = 0 the bound forces P = 0 once Lam > beta l (Mogni Cor. 3.2).  Remainder control is necessary: X = Y = 0,
    T = 0 has C = 0 = Lam A + R with R = -Lam A, so r = Lam, eps = 1 and the window survives whatever Lam."""
    rng = np.random.default_rng(2611)
    dim, beta = 10, 4.0
    worst = 0.0
    for _ in range(40):
        X = [(g + g.T) / 2 for g in rng.standard_normal((3, dim, dim))]
        Y = [(g + g.T) / 2 for g in rng.standard_normal((3, dim, dim))]
        S = _psd_contraction(rng, dim)
        T = sum(x @ x + y @ y for x, y in zip(X, Y)) / beta + S
        C = sum((x @ y - y @ x) / 1j for x, y in zip(X, Y))
        A = _psd_contraction(rng, dim)
        lam = float(rng.uniform(1, 20))
        R = C - lam * A
        ell = float(np.quantile(np.linalg.eigvalsh(T), 0.4))
        P = spectral_projection(T, 0, ell)
        w, u = np.linalg.eigh(P)
        Bs = u[:, w > 0.5]
        r = float(np.abs(np.linalg.eigvalsh(Bs.T @ R @ Bs)).max())
        eps = window_bound(ell, lam, r, beta)
        ratio = compression_ratio(P, A)
        assert ratio <= eps * (1 + 1e-10)
        worst = max(worst, ratio / eps)
        aw, au = np.linalg.eigh(A)
        a_half = (au * np.sqrt(np.clip(aw, 0, None))) @ au.T
        assert math.isclose(ratio, float(np.linalg.norm(a_half @ P, 2)) ** 2, rel_tol=1e-9)  # ||A^{1/2} P||^2
        for phi in rng.standard_normal((5, dim)):
            lhs = float(np.linalg.norm(P @ phi))
            rhs = escape_bound_vector(min(eps, 1.0), float(np.linalg.norm(a_half @ phi)),
                                      float(np.linalg.norm((np.eye(dim) - A) @ phi)))
            assert lhs <= rhs * (1 + 1e-10) + 1e-12
    assert 0 < worst <= 1
    for eps in (0.01, 0.2, 0.7):
        p = np.array([math.sqrt(eps), math.sqrt(1 - eps)])
        P, A, b = np.outer(p, p), np.diag([1.0, 0.0]), np.array([1.0, 0.0])
        assert math.isclose(compression_ratio(P, A), eps, rel_tol=1e-12)
        assert math.isclose(float(np.linalg.norm(P @ b)), escape_bound_vector(eps, 1.0, 0.0), rel_tol=1e-12)
        # attained through the remainder alone: X = Y = 0 (so C = 0 and R = -Lam A), T = 3 (1 - |p><p|), l = 0,
        # hence P = |p><p|, r = max_{ran P} |<psi, R psi>| = Lam |<p, b>|^2 and eps_N = (beta 0 + r)/Lam = |<p, b>|^2
        T2 = 3.0 * (np.eye(2) - P)
        P2 = spectral_projection(T2, 0, 0.0)
        assert np.allclose(P2, P, atol=1e-12)
        for lam in (0.5, 7.0, 1e6):
            r = abs(float(p @ (-lam * A) @ p))
            assert math.isclose(window_bound(0.0, lam, r), compression_ratio(P2, A), rel_tol=1e-12)
    # the dark term is attained: P = |d><d|, A = |b><b|, phi = d gives ||P phi|| = 1 = sqrt(0) * 0 + ||(1 - A) d||
    d = np.array([0.0, 1.0])
    Pd, A = np.outer(d, d), np.diag([1.0, 0.0])
    eps_d = compression_ratio(Pd, A)
    assert eps_d == 0.0 and float(np.linalg.norm(Pd @ d)) == 1.0
    assert escape_bound_vector(eps_d, float(np.linalg.norm(A @ d)), float(np.linalg.norm((np.eye(2) - A) @ d))) == 1.0
    # Cor. 3.2: bright sector only (flag frozen to b), H_osc >= Lam/4, so P = 0 for l < Lam/4
    lams = mogni_pair_strengths(8)
    lam_total = float(lams.sum())
    for ell in (1.0, 10.0, lam_total / 4 - 1e-6):
        assert window_bound(ell, lam_total) < 1
        assert not [a for a in accepted_vectors(lams, 0.0, 0.0, ell, 1) if abs(a[0][0]) > 0.5]
    assert [a for a in accepted_vectors(lams, 0.0, 0.0, lam_total / 4 + 1e-6, 0) if abs(a[0][0]) > 0.5]
    # necessity of remainder control (Mogni Prop. A.1: cancellation of order Lam)
    for lam in (1.0, 1e3, 1e9):
        T0 = np.zeros((2, 2))
        P0 = spectral_projection(T0, 0, 0.5)
        r0 = lam  # R = -Lam A on ran P with A = 1
        assert window_bound(0.5, lam, r0) >= 1 and float(np.linalg.norm(P0 @ np.array([1.0, 0.0]))) == 1.0


def test_positive_rank_bright_flag_model_rate_sharpness_and_dark_survival():
    """Explicit positive-rank regulated clock (flag (x) oscillators, Mogni's leading pair strengths lam_k = 2 gamma ||F'||
    /(w_k h), Lam_N ~ N^2).  At g = 1 the projection keeps one tilted-dark accepted state per oscillator level (rank grows
    with the levels retained), the bright window b (x) |0> escapes with ||P_N phi||^2 <= eps_N = 4 l / Lam_N, and the
    dark window d (x) |0> survives (overlap -> 1): the dark term of the bound cannot be dropped.  Sharpness: tilt
    sin^2 alpha = l_0/E_0 with the nominal window l_0 = 1 (E_0 = Lam_N/4 the oscillator ground level), and threshold at
    l = mu_-(E_0), the lower eigenvalue of the ground-level block (l < l_0, l -> l_0 as g -> inf); then the bright
    overlap / eps_N(l) -> 1 (rank 1): the sqrt(l/Lam) rate is sharp.  With a Mogni Assumption-1 remainder
    r_N = c2 sqrt N (N = 2 x pairs) the rate is N^{-3/2}; with the uniform classical block bound of Part II.1 (c2 = 0
    at leading classical order) it is N^{-2}."""
    # H_osc = (1/4)(x^2 + p^2) with [x, p] = i lam: levels (lam/2)(n + 1/2), checked against a truncated oscillator
    for lam in (0.7, 3.0):
        a = np.diag(np.sqrt(np.arange(1, 40)), 1)
        x, p = math.sqrt(lam / 2) * (a + a.T), 1j * math.sqrt(lam / 2) * (a.T - a)
        low = np.linalg.eigvalsh(0.25 * (x @ x + p @ p))[:5]
        levels = sorted(e for e, _ in oscillator_levels([lam], max_quanta=4))
        assert np.allclose(low, levels, rtol=1e-10)
        assert np.allclose(np.diag(x @ p - p @ x)[:30], 1j * lam)
    lev = dict((n, e) for e, n in oscillator_levels([1.0, 2.0], max_quanta=2))
    assert math.isclose(lev[(1, 0)] - lev[(0, 0)], 0.5) and math.isclose(lev[(0, 1)] - lev[(0, 0)], 1.0)
    lams = {n: mogni_pair_strengths(n) for n in (4, 8, 16, 32, 64)}
    totals = [float(v.sum()) for v in lams.values()]
    for a, b in zip(totals, totals[1:]):
        assert 3.9 < b / a < 4.1
    g, alpha, ell = 1.0, 0.3, 1.0
    dark_prev = 0.0
    for n, lam_k in lams.items():
        lam_total = float(lam_k.sum())
        acc1 = accepted_vectors(lam_k, g, alpha, ell, max_quanta=1)
        acc2 = accepted_vectors(lam_k, g, alpha, ell, max_quanta=2)
        assert len(acc1) == 1 + n and len(acc2) == 1 + n + n * (n + 1) // 2  # one accepted state per level
        bright = window_overlap(lam_k, g, alpha, ell, [1.0, 0.0])
        dark = window_overlap(lam_k, g, alpha, ell, [0.0, 1.0])
        eps = window_bound(ell, lam_total)
        assert 0 < bright <= eps and bright < 1e-4
        assert math.isclose(bright + dark, 1.0, rel_tol=1e-12) and dark > dark_prev
        dark_prev = dark
        mixed = np.array([1.0, 1.0]) / math.sqrt(2)
        assert math.sqrt(window_overlap(lam_k, g, alpha, ell, mixed)) <= escape_bound_vector(eps, 1 / math.sqrt(2),
                                                                                              1 / math.sqrt(2))
    assert dark_prev > 1 - 1e-8
    for n in (4, 16, 64):
        lam_total = float(lams[n].sum())
        e0, ell0 = lam_total / 4, 1.0  # oscillator ground level, nominal window l_0
        alpha_s = math.asin(math.sqrt(ell0 / e0))
        ratios, mus = [], []
        for g_big in (1e2, 1e4, 1e8):
            mu = float(np.linalg.eigvalsh(flag_block(e0, g_big, alpha_s))[0])  # the threshold l = mu_-(E_0) < l_0
            mus.append(mu)
            assert len(accepted_vectors(lams[n], g_big, alpha_s, mu, max_quanta=1)) == 1
            ratios.append(window_overlap(lams[n], g_big, alpha_s, mu, [1.0, 0.0]) / window_bound(mu, lam_total))
        assert ratios[0] < ratios[1] < ratios[2] <= 1 and ratios[2] > 0.9998
        # det = E_0 g sin^2 alpha, trace = E_0 + g: l_0 - mu_-(E_0) = l_0 (E_0 - l_0)/g + O(E_0^2/g^2) from below
        assert mus[0] < mus[1] < mus[2] < ell0
        for g_big, mu in zip((1e2, 1e4, 1e8), mus):
            exact = 2 * g_big * ell0 / ((e0 + g_big) + math.sqrt((e0 + g_big) ** 2 - 4 * g_big * ell0))  # det/mu_+
            assert math.isclose(mu, exact, rel_tol=1e-6)
            if g_big > 100 * e0:
                assert math.isclose((ell0 - mu) * g_big / (ell0 * (e0 - ell0)), 1.0, rel_tol=0.02)
    # rates: Mogni's Assumption 1 remainder on accepted unit vectors (q <= l = 1, gamma = 1, c3 = B = 0,
    # c2 = C_eps/sqrt 2) versus the uniform classical block constant of Part II.1.  ns counts pairs (N/2 in Mogni's
    # Eq. (15)), so his c2 sqrt N is c2 sqrt(2 n) = C_eps sqrt(n): the sqrt(N/2) ||T||_HS <= sqrt(N/2) C_eps Xi2 of (24)
    ns = np.array([2**10, 2**12, 2**14, 2**16], dtype=float)
    lam_big = np.array([float(mogni_pair_strengths(int(n)).sum()) for n in ns])
    c2 = mogni_c_eps(0.1) / math.sqrt(2)
    eps_mogni = np.array([window_bound(1.0, t, c2 * math.sqrt(2 * n)) for t, n in zip(lam_big, ns)])
    assert np.allclose([c2 * math.sqrt(2 * n) for n in ns], mogni_c_eps(0.1) * np.sqrt(ns), rtol=1e-14)
    tau_star = math.log(0.2 + 0.7 / 2**10) - math.log(0.2)
    eps_block = np.array([window_bound(1.0, t, block_constant(0.1, tau_star)) for t in lam_big])
    slope_m = np.polyfit(np.log(ns), np.log(eps_mogni), 1)[0]
    slope_b = np.polyfit(np.log(ns), np.log(eps_block), 1)[0]
    assert -1.55 < slope_m < -1.45 and -2.01 < slope_b < -1.99
    assert np.all(eps_block < eps_mogni)
