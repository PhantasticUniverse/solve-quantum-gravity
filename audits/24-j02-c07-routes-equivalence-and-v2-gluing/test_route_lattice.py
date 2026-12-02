"""Part II: the valid arrows of the {F, A01(i), A01(ii), A02, A03} lattice under the floor (5.35c), the computable
ingredients of each separating model, and the consistency of the declared model table."""

import math
from fractions import Fraction

import numpy as np

from route_lattice import (
    LATTICE_MODELS,
    NODES,
    SIGNED_LIMIT,
    VALID,
    capture,
    capture_certificate,
    compact_resolvent_clock,
    comparator_count_bound,
    comparator_violations,
    compression_moments,
    count_below,
    lattice_models,
    lattice_table,
    margin_reductio_bound,
    minmax_check,
    negative_comparator_control,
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
    """A02 is read as exact compression on a cofinal subfamily.  F => A02 with S != 0: once S <= P_V,
    f_V = Tr(SWS)/Tr(P_V W) >= Tr(SWS)/Tr W (equality at P_V = I) and h_V is constant >= rank(S)^{1-n}; the floors
    need not hold on early cuts (dimension two, W = I, S = P_{e0}: f = 0 on P_{e1}, h undefined, then f = 1/2 on I).
    A02 => F: Z_V <= h0^{-1/(n-1)}/f0 (equality for a projection block; at n = 3, f0 = h0 = 1/4 the strong and weak
    certificates are 8 and 16) and R_V >= f^n h even with coherence (complex Hermitian W included; complex symmetric
    and real non-symmetric inputs are rejected).  Sharpness at dim = infinity (W = diag(1, 1/4, ...)): h-only (S = span e_0,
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
    strong3, weak3 = capture_certificate(Fraction(1, 4), Fraction(1, 4), Fraction(1), n=3)
    assert math.isclose(strong3, 8.0, rel_tol=1e-15) and math.isclose(weak3, 16.0, rel_tol=1e-15)
    # cofinal, not all-cut: in dimension two the first cut misses the regular block entirely
    w2 = {0: Fraction(1), 1: Fraction(1)}
    assert capture(w2, {0}, {1}) == (Fraction(0), None, Fraction(1))
    assert capture(w2, {0}, {0, 1}) == (Fraction(1, 2), Fraction(1), Fraction(1, 2))
    # coherent W: compression contracts Schatten norms
    rng = np.random.default_rng(702)
    for _ in range(30):
        q, _r = np.linalg.qr(rng.normal(size=(6, 6)))
        w = q @ np.diag(rng.uniform(0.2, 1.0, 6)) @ q.T
        for n in (2, 3):
            a_n, w_n = compression_moments(w, [0, 3], [0, 1, 3, 4], n)
            assert a_n <= w_n + 1e-12
    # complex Hermitian W: the traces are real and returned as such (Tr A^2 = 1/4, Tr W^2 = 0.61 + 2 * 0.01)
    w_c = np.array([[0.6, 0.1j], [-0.1j, 0.5]])
    a2, w2_tr = compression_moments(w_c, [1], [0, 1], 2)
    assert isinstance(a2, float) and math.isclose(a2, 0.25, rel_tol=1e-14) and math.isclose(w2_tr, 0.63, rel_tol=1e-14)
    try:
        compression_moments(np.array([[0.6, 0.1j], [0.1j, 0.5]]), [1], [0, 1], 2)  # complex symmetric, not Hermitian
        raised = False
    except ValueError:
        raised = True
    assert raised
    try:
        compression_moments(np.array([[0.5, 0.1], [0.0, 0.4]]), [1], [0, 1], 2)  # real, not symmetric
        raised = False
    except ValueError:
        raised = True
    assert raised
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
    # f, h <= 1, so f^n h <= min(f^n, h): on the actual h-only and f-only nets the product tends to 0
    for n in (5, 20, 50):
        f_h, h_h, _ = capture(INF_W, {0}, set(range(2 * n)))
        f_f, h_f, _ = capture(INF_W, {i for i in range(2 * n * n) if i % 2 == 0}, set(range(2 * n)))
        assert f_h**2 * h_h == Fraction(16, 25 * n * n) and f_f**2 * h_f == Fraction(16, 25 * n)
        assert f_h**2 * h_h <= min(f_h**2, h_h) and f_f**2 * h_f <= min(f_f**2, h_f)
    for _ in range(20):
        k = int(rng.integers(0, 6))
        z = rng.normal(size=(5, k)) + 1j * rng.normal(size=(5, k))
        qz = np.linalg.qr(z)[0] if k else np.zeros((5, 0))
        dist = projection_distance_to_identity(qz @ qz.conj().T)
        assert math.isclose(dist, 0.0 if k == 5 else 1.0, abs_tol=1e-12)


def test_a03_minmax_count_and_finite_window_without_comparator():
    """A03 => F by min-max for a comparator bounded below with compact resolvent: T >= a H - b gives
    lambda_k(T) >= a lambda_k(H) - b and N_T(l) <= N_H((l + b)/a), with equality when T = a H - b; the window is
    closed (an eigenvalue at l counts).  A03 is equivalent to T having compact resolvent.  F does not imply A03:
    T = diag(0, 2, 2, ...) has a rank-one window at l = 1, an infinite window at l = 2, and lambda_k(T) = 2 for
    k >= 1, so every comparator spectrum h_k -> infinity is violated on a terminal segment.  The first violation and
    the start of the persistent tail are distinct (a = 1, b = 0, h_k = sqrt(k + 1): 0 and 4); the single-index range
    k_max = 0 reports nothing outside itself.  count_below is exact by default (nextafter(1, +inf) is outside the
    window at 1) and takes a tolerance only for eigensolver spectra.  Stabilisation of the min-max count at one
    threshold does not give compact resolvent: the separator used as a comparator stabilises at l = 1, not at l = 2."""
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
            for ell in (-1.0, 0.0, 2.0, 7.5):  # eigensolver spectra: explicit tolerance
                assert count_below(lt, ell, tol=1e-12) <= count_below(lh, (ell + b) / a, tol=1e-12)
                if not gap.any():
                    assert count_below(lt, ell, tol=1e-12) == count_below(lh, (ell + b) / a, tol=1e-12)
    # exact by default: the closed window counts a level at l and nothing above it, however close
    assert count_below(np.array([1.0]), 1.0) == 1 and count_below(np.array([0.0, 1.0, 1.5]), 1.0) == 2
    above = np.array([np.nextafter(1.0, np.inf)])
    assert count_below(above, 1.0) == 0 and count_below(above, 1.0, tol=1e-12) == 1
    for n in (10, 100, 10000):
        assert window_rank(separator_clock, Fraction(1), n) == 1
        assert window_rank(separator_clock, Fraction(2), n) == n
        assert window_rank(compact_resolvent_clock, Fraction(5, 2), n) == 3
    for a in (0.1, 1.0, 10.0):
        for b in (0.0, 5.0, 100.0):
            for p in (0.5, 1.0, 2.0):
                def h_p(j, p=p):
                    return float(j + 1) ** p

                first, tail = comparator_violations(separator_clock, a, b, h_p)
                assert first is not None and tail is not None and first <= tail
                assert float(separator_clock(first)) < a * h_p(first) - b
                assert all(float(separator_clock(j)) >= a * h_p(j) - b for j in range(first))
                # minimality of the tail and persistence beyond it
                assert tail == 0 or float(separator_clock(tail - 1)) >= a * h_p(tail - 1) - b
                for j in (tail, tail + 1, 2 * tail + 5, 10 * tail + 50):
                    assert float(separator_clock(j)) < a * h_p(j) - b
                # the min-max count bound stabilises for an admissible comparator, at #{k : (k+1)^p <= (1+b)/a}
                cross = ((1.0 + b) / a) ** (1.0 / p)
                if cross < 2.0e4:
                    probe = int(cross) + 50
                    assert comparator_count_bound(h_p, a, b, 1.0, probe) == comparator_count_bound(h_p, a, b, 1.0, 2 * probe)
                    assert abs(comparator_count_bound(h_p, a, b, 1.0, probe) - cross) <= 1.0
    assert comparator_violations(separator_clock, 1.0, 0.0, lambda j: math.sqrt(j + 1)) == (0, 4)
    assert comparator_violations(separator_clock, 1.0, 0.0, lambda j: float(j + 1)) == (0, 2)
    assert comparator_violations(separator_clock, 1.0, 0.0, lambda j: float(j + 2)) == (0, 0)
    assert comparator_violations(separator_clock, 0.001, 5.0, lambda j: float(j + 1), k_max=3) == (None, None)
    # the single-index range k_max = 0 reports nothing outside it; a negative range is rejected
    assert comparator_violations(separator_clock, 1.0, 0.0, lambda j: 3.0 * j, k_max=0) == (None, None)
    assert comparator_violations(separator_clock, 1.0, 0.0, lambda j: 3.0 * j + 1.0, k_max=0) == (0, 0)
    try:
        comparator_violations(separator_clock, 1.0, 0.0, lambda j: 3.0 * j, k_max=-1)
        raised = False
    except ValueError:
        raised = True
    assert raised
    # stabilisation at one threshold does not give compact resolvent: the separator used as a comparator has a
    # stable count at l = 1 but not at l = 2
    def sep_levels(j):
        return float(separator_clock(j))

    for n in (10, 100, 1000):
        assert comparator_count_bound(sep_levels, 1.0, 0.0, 1.0, n) == 1
        assert comparator_count_bound(sep_levels, 1.0, 0.0, 2.0, n) == n


def test_a03_requires_lower_semibounded_comparator_negative_control():
    """The negative ladder falsifies only the weaker common-core comparison.  On l^2 take T = 0, H_conf e_j = -j e_j,
    W = I, l = 1: H_conf has compact resolvent and T - H_conf = diag(j) >= 0 on every finite section and on finitely
    supported vectors, yet every state is in the window, and the min-max count N_H((l + b)/a) grows with the probe
    size.  The same comparator satisfies diag(0, 2, 2, ...) - H_conf >= 0 there, and the comparator-violation search
    (which assumes h_k nondecreasing to +infinity) finds no violation.  The full-domain inclusion of A03 fails:
    x_j = 1/(j + 1) is in D(q_T) = l^2 (sum |x_j|^2 < pi^2/6) but sum j |x_j|^2 = H_n - H_n^(2) diverges, so x is not
    in D(|H_conf|^{1/2}).  With an admissible comparator (bounded below, h_k -> infinity) the separator is violated."""
    sizes = (10, 100, 1000)
    data = [negative_comparator_control(n) for n in sizes]
    for n, dat in zip(sizes, data):
        assert dat["form_gap_min_T0"] == 0.0 and dat["form_gap_min_separator"] == 0.0
        assert dat["window_rank_T0"] == n and dat["count_bound"] == n
        assert dat["lower_bound_seen"] == -(n - 1)
        assert dat["separator_violations"] == (None, None)
        harmonic = sum((Fraction(1, k) for k in range(1, n + 1)), Fraction(0))
        harmonic2 = sum((Fraction(1, k * k) for k in range(1, n + 1)), Fraction(0))
        assert dat["domain_l2_partial"] == harmonic2 < Fraction(33, 20)
        assert dat["domain_h_partial"] == harmonic - harmonic2 > math.log(n) - Fraction(33, 20)
    assert data[0]["domain_h_partial"] < data[1]["domain_h_partial"] < data[2]["domain_h_partial"]
    # with an admissible comparator (bounded below, h_k -> infinity) the same separator is violated
    assert comparator_violations(separator_clock, 1.0, 0.0, lambda j: float(j)) == (3, 3)
    assert comparator_count_bound(lambda j: float(j), 1.0, 0.0, 1.0, 10**4) == 2


def test_a01ii_convergent_signed_sum_margin_reductio_and_identity_subtraction():
    """A01(ii) does not imply A01(i) or F for an arbitrary fixed bounded insertion: on H_D = l^2 with
    W = diag(1, 1/4, ...) (floor 1/4, cycles (2j, 2j+1)), X = A (x) conj(B), A = |u><u|, B = 2|u><u| - 1,
    u_i^2 = 2^{-i-1}, gives Z_P[X] = 2 s_P^2 - m_P -> 23/36 > 0 along every exhaustion (exact superset bound), with
    negative values on complete-cycle unions omitting cycle 0 (Z_{2,3} = -47/512), while Tr W = infinity.  Adding the identity subtraction t 1 (t != 0), as in (5.42a), makes the same sums diverge.
    With the margin M_gamma, a lower bound Z_P[X] >= -b forces Tr W <= b/gamma (and -Z/gamma for a convergent net;
    sharp: X = -gamma 1 on a finite space).  Without a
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
    # complete cycles: (2, 3) alone has s = 5/32, m = 9/64 and Z = 2 s^2 - m = -47/512; (0, 1) alone gives 7/32
    assert signed_cut_sum({2, 3}) == (Fraction(-47, 512), Fraction(5, 4))
    assert signed_cut_sum({0, 1})[0] == Fraction(7, 32)
    for n in (10, 50):
        z_px, z_p = signed_cut_sum(set(range(2, 2 * n)))
        assert z_px < 0 and z_p == Fraction(5 * (n - 1), 4)
    prev = None
    for n in (10, 100, 1000):
        cut = set(range(2 * n))
        z_px, z_p = signed_cut_sum(cut, Fraction(1, 2))
        assert z_px == signed_cut_sum(cut)[0] - z_p / 2  # Z_P[Y - t 1] = Z_P[Y] - t Z_P exactly
        assert z_p == Fraction(5 * n, 4) and z_px <= SIGNED_LIMIT + Fraction(1, 2**10) - z_p / 2
        if prev is not None:
            assert z_px < prev
        prev = z_px
    assert signed_cut_sum({1}, Fraction(1, 2)) == (Fraction(-5, 32), Fraction(1, 4))
    # margin reductio on a finite model, sharp: X = -gamma 1 has Z_P[X] = -gamma Z_P >= -gamma Tr W =: -b
    w4 = [Fraction(1), Fraction(1, 2), Fraction(1, 3), Fraction(1, 4)]
    gamma = Fraction(1, 3)
    lower = -gamma * sum(w4)
    tr_bound, dim_bound = margin_reductio_bound(lower, gamma, Fraction(1, 4))
    assert tr_bound == sum(w4) == Fraction(25, 12) and dim_bound == Fraction(25, 3) and math.floor(dim_bound) >= 4
    assert margin_reductio_bound(Fraction(-2), Fraction(1, 2), Fraction(1, 5)) == (Fraction(4), Fraction(20))
    # no margin: X' = -A (x) conj(A) gives -s_P^2, nonpositive, bounded and convergent at dim = infinity
    for n in (5, 20, 40):
        cut = set(range(2 * n))
        s_p = sum(Fraction(1) * Fraction(1, 2 ** (i + 1)) if i % 2 == 0 else Fraction(1, 2) * Fraction(1, 2 ** (i + 1)) for i in cut)
        assert -Fraction(25, 36) <= -(s_p**2) <= 0
        assert abs(-(s_p**2) + Fraction(25, 36)) < Fraction(3, 2 ** (2 * n - 1))


def test_twenty_pair_lattice_table_consistency():
    """Model-table consistency over the 20 ordered pairs of {F, A01(i), A01(ii), A02, A03}: the 13 arrows of the
    repaired theorem are consistent with every declared model and each of the 7 non-arrows is separated by a
    declared model.  The truth values are analytic certificates (PROOF.md), whose computable ingredients are checked
    in the other witnesses: FIN_NO_A03 (bounded clock, eigenvalues 0 and 2, l = 1) separates {F, A01(i), A01(ii), A02}
    -> A03; INF_CONV (the signed 23/36 example, T = 0, divergent closed trace) separates A01(ii) -> {F, A01(i), A02}."""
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
    assert all(set(nodes) == set(NODES) and all(reason for _, reason in nodes.values()) for nodes in LATTICE_MODELS.values())
    # a declared table that contradicted a claimed arrow would be reported, not silently accepted
    flipped = {m: dict(v) for m, v in models.items()}
    flipped["FIN_NO_A03"]["A01ii"] = False
    assert [m for m, v in flipped.items() if v["F"] and not v["A01ii"]] == ["FIN_NO_A03"]
