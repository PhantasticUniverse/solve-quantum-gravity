"""Part II: every valid arrow of the {F, A01(i), A01(ii), A02, A03} lattice, and a separating model for every
non-arrow, under the floor (5.35c)."""

import math
from fractions import Fraction

import numpy as np

from route_lattice import (
    NODES,
    SIGNED_LIMIT,
    VALID,
    capture,
    capture_certificate,
    compact_resolvent_clock,
    comparator_violation,
    compression_moments,
    count_below,
    lattice_models,
    lattice_table,
    margin_reductio_bound,
    minmax_check,
    p05_cor52_bounds,
    p05_sandwich,
    projection_distance_to_identity,
    separator_clock,
    signed_cut_sum,
    signed_superset_error_bound,
    sqrt_floor_dimension_bound,
    window_rank,
)

INF_W = {i: (Fraction(1) if i % 2 == 0 else Fraction(1, 4)) for i in range(6000)}


def test_p05_prop51_cor52_sharp_and_a01i_iff_finite_dimension():
    """Mogni P05 Prop. 5.1: c dim <= Tr W <= dim for spectrum in [c, 1], attained at W = c I and W = I, so A01(i) <=> F
    under (5.35c).  Cor. 5.2: w_chi/p_chi <= d <= w_chi/(c p_chi) with p_chi = w_chi/Tr W, again attained at the
    endpoints.  At infinite rank the closed partial traces grow at least like c rank P."""
    rng = np.random.default_rng(51)
    c = Fraction(1, 5)
    for _ in range(100):
        d = int(rng.integers(1, 12))
        eigs = [c + (1 - c) * Fraction(int(v), 97) for v in rng.integers(0, 98, d)]
        lo, tr, dim = p05_sandwich(eigs, c)
        assert lo <= tr <= dim
        w_chi = eigs[0]
        low, high = p05_cor52_bounds(w_chi, w_chi / tr, c)
        assert low <= dim <= high
    for d in (1, 4, 9):
        assert p05_sandwich([c] * d, c)[:2] == (c * d, c * d)
        assert p05_sandwich([Fraction(1)] * d, c)[1:] == (d, d)
        assert p05_cor52_bounds(c, c / (c * d), c)[1] == d
        assert p05_cor52_bounds(Fraction(1), Fraction(1, d), c)[0] == d
    try:
        p05_sandwich([Fraction(1, 10)], c)
        raised = False
    except ValueError:
        raised = True
    assert raised
    for n in (10, 1000, 6000):
        assert sum(INF_W[i] for i in range(n)) == Fraction(5, 8) * n >= Fraction(1, 4) * n
    assert sqrt_floor_dimension_bound(Fraction(25, 12), Fraction(1, 4)) == 8


def test_a02_transfer_two_nets_and_floor_sharpness():
    """F => A02 with S != 0: once S <= P_V, f_V = Tr(SWS)/Tr(P_V W) >= Tr(SWS)/Tr W (equality at P_V = I) and h_V
    is constant >= rank(S)^{1-n}.  A02 => F: Z_V <= h0^{-1/(n-1)}/f0 (equality for a projection block) and
    R_V >= f^n h even with coherence.  Sharpness at dim = infinity (W = diag(1, 1/4, ...)): h-only (S = span e_0,
    f = 4/(5N)), f-only (S = even labels, f = 4/5, h = 1/N), the same S on a second strongly exhaustive net with
    f = 4/(4 + N) -> 0, and a non-exhaustive net with f = 4/5, h = 1, R = 17/25.  Since f, h <= 1,
    liminf f^n h > 0 is equivalent to both floors; in finite dimension every strongly exhaustive net is eventually I,
    so net dependence of liminf f_V certifies dim = infinity."""
    w_fin = {0: Fraction(1), 1: Fraction(1, 2), 2: Fraction(1, 3), 3: Fraction(1, 4)}
    s_reg = {0, 2}
    tr_w = sum(w_fin.values())
    base = (w_fin[0] + w_fin[2]) / tr_w
    assert base == Fraction(16, 25)
    for cut in ({0, 2}, {0, 1, 2}, {0, 2, 3}, {0, 1, 2, 3}):
        f, h, r = capture(w_fin, s_reg, cut)
        assert f >= base and h == Fraction(5, 8) and h >= Fraction(1, 2)
        assert r >= f**2 * h
        assert sum(w_fin[i] for i in cut) <= 1 / (h * f)
    assert capture(w_fin, s_reg, {0, 1, 2, 3})[0] == base
    # equality in Z_V <= h^{-1/(n-1)}/f for a projection block (W = 1 on S = P_V of rank k)
    for k in (1, 3, 7):
        f, h, _ = capture({i: Fraction(1) for i in range(k)}, set(range(k)), set(range(k)))
        assert f == 1 and h == Fraction(1, k) and 1 / (h * f) == k
    strong, weak = capture_certificate(Fraction(16, 25), Fraction(5, 8), Fraction(1, 4))
    assert strong <= weak and math.isclose(strong, 10.0, rel_tol=1e-15)
    assert math.isclose(weak, 1.0 / ((16 / 25) ** 2 * (5 / 8) * (1 / 4)), rel_tol=1e-14)
    # coherent W: compression contracts Schatten norms
    rng = np.random.default_rng(702)
    for _ in range(30):
        q, _r = np.linalg.qr(rng.normal(size=(6, 6)))
        w = q @ np.diag(rng.uniform(0.2, 1.0, 6)) @ q.T
        for n in (2, 3):
            a_n, w_n = compression_moments(w, [0, 3], [0, 1, 3, 4], n)
            assert a_n <= w_n + 1e-12
    # sharpness at dim = infinity
    for n in (5, 20, 50):
        first = set(range(2 * n))
        f, h, _ = capture(INF_W, {0}, first)
        assert f == Fraction(4, 5 * n) and h == 1
        evens = {i for i in range(2 * n * n) if i % 2 == 0}
        f, h, _ = capture(INF_W, evens, first)
        assert f == Fraction(4, 5) and h == Fraction(1, n)
        net_b = {i for i in range(2 * n) if i % 2 == 0} | {i for i in range(2 * n * n) if i % 2 == 1}
        assert first <= net_b
        f_b, _, _ = capture(INF_W, evens, net_b)
        assert f_b == Fraction(4, 4 + n)
    f, h, r = capture(INF_W, {0}, {0, 1})
    assert (f, h, r) == (Fraction(4, 5), Fraction(1), Fraction(17, 25))
    for f, h in ((Fraction(4, 5), Fraction(1, 9)), (Fraction(1, 7), Fraction(1)), (Fraction(2, 3), Fraction(3, 4))):
        assert f**2 * h <= min(f**2, h)
    for _ in range(20):
        k = int(rng.integers(0, 6))
        z = rng.normal(size=(5, k)) + 1j * rng.normal(size=(5, k))
        qz = np.linalg.qr(z)[0] if k else np.zeros((5, 0))
        dist = projection_distance_to_identity(qz @ qz.conj().T)
        assert math.isclose(dist, 0.0 if k == 5 else 1.0, abs_tol=1e-12)


def test_a03_minmax_count_and_finite_window_without_comparator():
    """A03 => F by min-max: T >= a H - b gives lambda_k(T) >= a lambda_k(H) - b and N_T(l) <= N_H((l + b)/a), with
    equality when T = a H - b.  A03 is equivalent to T having compact resolvent, i.e. finite windows at every
    threshold.  F does not imply A03: T = diag(0, 2, 2, ...) has a rank-one window at l = 1, an infinite window at
    l = 2, and lambda_k(T) = 2 for k >= 1, so every candidate comparator with h_k -> infinity is violated."""
    rng = np.random.default_rng(1203)
    for _ in range(40):
        d = 8
        hm = rng.normal(size=(d, d))
        hm = hm @ hm.T
        a, b = float(rng.uniform(0.2, 2.0)), float(rng.uniform(0.0, 3.0))
        g = rng.normal(size=(d, 3))
        for gap in (np.zeros((d, d)), g @ g.T):
            tm = a * hm - b * np.eye(d) + gap
            form_ok, eig_ok = minmax_check(tm, hm, a, b)
            assert form_ok and eig_ok
            lt, lh = np.linalg.eigvalsh(tm), np.linalg.eigvalsh(hm)
            for ell in (-1.0, 0.0, 2.0, 7.5):
                assert count_below(lt, ell) <= count_below(lh, (ell + b) / a)
                if not gap.any():
                    assert count_below(lt, ell) == count_below(lh, (ell + b) / a)
    for n in (10, 100, 10000):
        assert window_rank(separator_clock, Fraction(1), n) == 1
        assert window_rank(separator_clock, Fraction(2), n) == n
        assert window_rank(compact_resolvent_clock, Fraction(5, 2), n) == 3
    for a in (0.1, 1.0, 10.0):
        for b in (0.0, 5.0, 100.0):
            for p in (0.5, 1.0, 2.0):
                k = comparator_violation(separator_clock, a, b, lambda j, p=p: float(j + 1) ** p)
                assert k is not None
                assert float(separator_clock(k)) < a * float(k + 1) ** p - b
                # minimality: the previous index is not violated (bisection on the monotone tail)
                assert k == 0 or float(separator_clock(k - 1)) >= a * float(k) ** p - b
                # every later index is violated too: lambda_j(T) <= 2 while a h_j - b increases
                for j in (k + 1, 2 * k + 5, 10 * k + 50):
                    assert float(separator_clock(j)) < a * float(j + 1) ** p - b


def test_a01ii_convergent_signed_sum_margin_reductio_and_identity_subtraction():
    """A01(ii) does not imply A01(i) or F: on H_D = l^2 with W = diag(1, 1/4, ...) (floor 1/4, cycles (2j, 2j+1)),
    X = A (x) conj(B), A = |u><u|, B = 2|u><u| - 1, u_i^2 = 2^{-i-1}, gives Z_P[X] = 2 s_P^2 - m_P -> 23/36 > 0 along
    every exhaustion (exact superset bound), with negative values on arbitrarily large cuts omitting label 0, while
    Tr W = infinity.  Adding the identity subtraction t 1 (t != 0), as in (5.42a), makes the same sums diverge.
    With the margin M_gamma, (ii-conv) forces Tr W <= -Z/gamma (sharp: X = -gamma 1 on a finite space).  Without a
    margin, convergent nonpositive sums (X' = -A (x) conj(A), limit -25/36) coexist with dim = infinity."""
    assert SIGNED_LIMIT == Fraction(23, 36)
    rng = np.random.default_rng(1112)
    for k in (2, 4, 8, 16, 30):
        bound = signed_superset_error_bound(k)
        for _ in range(10):
            extra = set(int(v) for v in rng.integers(k, 200, size=int(rng.integers(0, 40))))
            z_px, _ = signed_cut_sum(set(range(k)) | extra)
            assert abs(z_px - SIGNED_LIMIT) <= bound
    # hand values: s_1 = m_1 = 1/2, s_2 = 5/8, m_2 = 9/16
    assert signed_superset_error_bound(1) == 2 * (Fraction(25, 36) - Fraction(1, 4)) + Fraction(1, 4) == Fraction(41, 36)
    assert signed_superset_error_bound(2) == 2 * (Fraction(25, 36) - Fraction(25, 64)) + Fraction(3, 16)
    assert signed_superset_error_bound(60) < Fraction(1, 10**15)
    assert signed_superset_error_bound(10) < Fraction(1, 2**8)
    assert signed_cut_sum({1})[0] == Fraction(-1, 32)
    for n in (10, 50):
        z_px, z_p = signed_cut_sum(set(range(1, 2 * n)))
        assert z_px < 0 and z_p >= Fraction(1, 4) * (2 * n - 1)
    assert 2 * Fraction(1, 3) ** 2 - Fraction(1, 4) == Fraction(-1, 36)
    prev = None
    for n in (10, 100, 1000):
        z_px, z_p = signed_cut_sum(set(range(2 * n)), Fraction(1, 2))
        assert z_p == Fraction(5 * n, 4) and z_px <= SIGNED_LIMIT + Fraction(1, 2**10) - z_p / 2
        if prev is not None:
            assert z_px < prev
        prev = z_px
    # margin reductio on a finite model, sharp
    w4 = [Fraction(1), Fraction(1, 2), Fraction(1, 3), Fraction(1, 4)]
    gamma = Fraction(1, 3)
    limit = -gamma * sum(w4)
    tr_bound, dim_bound = margin_reductio_bound(limit, gamma, Fraction(1, 4))
    assert tr_bound == sum(w4) == Fraction(25, 12) and dim_bound == Fraction(25, 3) and math.floor(dim_bound) >= 4
    # no margin: X' = -A (x) conj(A) gives -s_P^2, nonpositive, bounded and convergent at dim = infinity
    for n in (5, 20, 40):
        cut = set(range(2 * n))
        s_p = sum(Fraction(1) * Fraction(1, 2 ** (i + 1)) if i % 2 == 0 else Fraction(1, 2) * Fraction(1, 2 ** (i + 1)) for i in cut)
        assert -Fraction(25, 36) <= -(s_p**2) <= 0
        assert abs(-(s_p**2) + Fraction(25, 36)) < Fraction(3, 2 ** (2 * n - 1))


def test_twenty_arrow_lattice_certificates():
    """The full table over the 20 ordered pairs of {F, A01(i), A01(ii), A02, A03}: 13 valid arrows (each consistent
    with every certified model) and 7 non-arrows, each separated by an exact model: FIN_NO_A03 separates
    {F, A01(i), A01(ii), A02} -> A03; INF_CONV separates A01(ii) -> {F, A01(i), A02}.  Under the floor with S != 0,
    {F, A01(i), A02} is one equivalence class, A03 lies strictly above it and A01(ii) strictly below."""
    table = lattice_table()
    assert len(table) == 20
    valid = {k for k, v in table.items() if v[0] == "valid"}
    seps = {k: set(v[1]) for k, v in table.items() if v[0] == "separated"}
    assert len(valid) == 13 and valid == set(VALID)
    assert len(seps) == 7
    assert all(v[0] in ("valid", "separated") for v in table.values())
    for p in ("F", "A01i", "A02"):
        assert seps[(p, "A03")] == {"FIN_NO_A03"}
    assert seps[("A01ii", "A03")] == {"INF_CONV", "FIN_NO_A03"}
    for q in ("F", "A01i", "A02"):
        assert seps[("A01ii", q)] == {"INF_CONV"}
    cls = {"F", "A01i", "A02"}
    for p in cls:
        for q in cls - {p}:
            assert (p, q) in valid
        assert ("A03", p) in valid and (p, "A01ii") in valid
    models = lattice_models()
    assert models["INF_CONV"] == {"F": False, "A01i": False, "A01ii": True, "A02": False, "A03": False}
    assert models["FIN_NO_A03"] == {"F": True, "A01i": True, "A01ii": True, "A02": True, "A03": False}
    assert all(models["FIN_A03"][n] for n in NODES)
