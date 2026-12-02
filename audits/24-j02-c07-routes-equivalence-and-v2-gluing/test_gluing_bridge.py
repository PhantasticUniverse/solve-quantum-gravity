"""Part I.B: (a) Z[X] > 0, (b) Z_P[X] <= -gamma Z_P on every finite cut and (c) the floor (5.35c) with open-cut
Cauchy-Schwarz (4.42) coexist with dim H_D = infinity; the missing bridge is lim_P Z_P[X] = Z[X]."""

import math
from fractions import Fraction

import numpy as np
import sympy as sp

from gluing_bridge import (
    boost_response,
    certified_cut_bound,
    closed_contraction_partial,
    cut_amplitude,
    cycle_union,
    model_a,
    model_b,
    model_b_closed_form,
    model_b_cut,
    model_b_delta,
    normalized_product_overlap_bound,
    open_cut_pairing,
    paper_floor,
    paper_weight,
)


def test_model_a_uncut_positive_and_exact_cut_margin_at_infinite_dimension():
    """Model A (exact): delta = <Delta_eta O> in Psi_unc = 1, so with N_unc = 1 the uncut Z[X] = 1/2 > 0
    (App. F.3's sign), while <Delta_eta O>_P = 0 and Z_P[X] = -Z_P/2 exactly on every finite cut, not only on
    unions of cycles: the uniform margin gamma = delta/2.  Under the floor c = 1/4, Z_P >= rank(P)/4, so the
    cut amplitudes tend to -infinity at infinite rank instead of approaching Z[X]."""
    model = model_a(40)
    delta = boost_response(model["probe"], model["probe"], model["areas"], model["eta"])
    assert sp.simplify(delta - 1) == 0
    # the boost acts on the conjugate copy only (D.23): a probe spread over the first label sees no phase change
    lopsided = {(0, 0): 1 / sp.sqrt(2), (0, 1): 1 / sp.sqrt(2)}
    assert sp.simplify(boost_response(lopsided, lopsided, model["areas"], model["eta"]) - 1) == 0
    first_copy = {(0, 1): 1 / sp.sqrt(2), (1, 1): 1 / sp.sqrt(2)}
    assert boost_response(first_copy, first_copy, model["areas"], model["eta"]) == 0
    z_uncut = 1 * (delta - delta / 2)
    assert z_uncut == sp.Rational(1, 2)
    cuts = [list(range(2 * n)) for n in (1, 2, 5, 10, 20)] + [[0], [1], [2, 3], [0, 3, 7, 8], [1, 5, 6, 9, 30, 31]]
    for cut in cuts:
        z_p, resp, z_px = cut_amplitude(model, cut, delta)
        assert resp == 0
        assert sp.simplify(z_px + z_p / 2) == 0
        assert z_p >= model["floor"] * len(cut) and z_p <= len(cut)
    # cycles of length 2 are the pairs (2j, 2j + 1); the first n of them give Z_P = 5n/4 and Z_P[X] = -5n/8
    for n in (1, 5, 20):
        z_p, _, z_px = cut_amplitude(model, list(range(2 * n)), delta)
        assert z_p == sp.Rational(5 * n, 4) and z_px == -sp.Rational(5 * n, 8)


def test_model_b_paper_chain_certifies_margin_while_cut_sums_diverge():
    """Model B exercises Sec. 5.3's own chain with W = f_b(s) e^{-s} (5.30) and floor c = e^{-s_*} m_b (5.35c):
    on every sampled finite union of length-160 cycles, (D.23) ||(U - 1) Psi_P||^2 <= eta^2/(4 pi^2) spread,
    (5.37) |<Delta O>_P| <= (|eta|/pi) sqrt(spread), (D.24)-(D.25) one outside vector per cycle and
    spread <= (Delta s)^2 + s_*^2/(r c), and the certified bound < delta/2 gives (5.42b)-(5.43) with a uniform
    margin gamma > 0.048.  The exact cut amplitude is delta (2 sqrt(w_a w_b) 1[a, b in P] - Z_P/2) -> -infinity,
    while the normalisable uncut Psi_unc on the same two areas has response delta = 1 and Z[X] = 1/2 > 0."""
    model = model_b(160, 12)
    delta = model_b_delta(model)
    assert abs(delta - 1.0) < 1e-15
    grid = np.linspace(0.0, model["s_star"], 2001)
    assert np.all(paper_weight(grid, 0.25, 1.0) >= model["floor"] * (1 - 1e-15))
    assert math.isclose(float(paper_weight(np.array([0.5]), 0.25, 1.0)[0]), paper_floor(0.5, 0.25, 1.0), rel_tol=1e-15)
    assert np.all((model["weights"] >= model["floor"] * (1 - 1e-15)) & (model["weights"] <= 1.0))
    cert = certified_cut_bound(model)
    c_floor = math.exp(-0.5) * math.exp(-(0.25**2) / 2.0)
    assert math.isclose(model["floor"], c_floor, rel_tol=1e-15)
    d25 = 0.05**2 + 0.5**2 / (160 * c_floor)
    assert math.isclose(cert, 2.0 * math.pi * math.sqrt(d25), rel_tol=1e-14)
    gamma = delta / 2 - cert
    assert gamma > 0.048
    unions = [[0], [1], [0, 1], [2], [1, 2], [3, 7, 11], [0, 5], list(range(6)), list(range(12)), [4, 6, 8, 10]]
    eta = model["eta"]
    for cyc in unions:
        mask = cycle_union(model, cyc)
        q = model_b_cut(model, mask)
        assert q["d23_distance2"] <= eta**2 / (4 * math.pi**2) * q["spread"] * (1 + 1e-12)
        assert abs(q["response"]) <= 2 * math.sqrt(q["d23_distance2"]) + 1e-15
        assert q["outside_count"] == len(cyc) == q["rank"] // model["r"]
        assert math.isclose(q["d25_spread_bound"], d25, rel_tol=1e-15) and q["spread"] <= d25
        assert abs(q["response"]) <= cert
        z_px = q["Z_P"] * (q["response"] - delta / 2)
        assert z_px <= -gamma * q["Z_P"]
        assert math.isclose(z_px, model_b_closed_form(model, mask, delta), rel_tol=1e-12, abs_tol=1e-12)
        assert q["Z_P"] >= model["floor"] * q["rank"]
    # divergence along the first n cycles; the uncut amplitude stays at +1/2
    prev = None
    for n in (1, 2, 4, 8, 12):
        mask = cycle_union(model, list(range(n)))
        z_px = model_b_closed_form(model, mask, delta)
        assert z_px <= 2.0 - model["floor"] * model["r"] * n / 2
        if prev is not None:
            assert z_px < prev
        prev = z_px
    assert prev < -500.0
    z_uncut = 1.0 * (delta - delta / 2)
    assert math.isclose(z_uncut, 0.5, rel_tol=1e-15) and delta / 2 < delta


def test_open_cut_limit_exists_but_no_normalisable_uncut_vector():
    """The bridge.  For fixed external vectors the open-cut pairing <chi (x) conj(omega), Phi_P> = <chi, C P omega>
    obeys (4.42) and is eventually constant (= <chi, C omega>) along any exhaustion: the open-cut limit always exists.
    But ||Phi_P||^2 = Z_P >= c rank P, Phi_P is not Cauchy (||Phi_Q - Phi_P||^2 = Z_Q - Z_P), and the normalised cut
    state Psi_P tends weakly to 0 (|<chi (x) conj(omega), Psi_P>|^2 <= 1/(c rank P); Mogni Cor. 5.2 in the doubled
    space).  With a trace-class W (no floor) the same pairing is represented by Phi with ||Phi - Phi_P||^2 the tail."""
    floor = Fraction(1, 4)
    c_entries = {i: (Fraction(1) if i % 2 == 0 else Fraction(1, 2)) for i in range(4000)}
    chi = {0: Fraction(3, 5), 3: Fraction(4, 5)}
    omega = {0: Fraction(1, 2), 1: Fraction(1, 2), 3: Fraction(1, 2), 6: Fraction(1, 2)}
    full = open_cut_pairing(chi, omega, set(chi) | set(omega), c_entries)
    assert full == Fraction(3, 10) + Fraction(1, 5)
    rng = np.random.default_rng(5)
    for n in (8, 40, 400, 4000):
        exhaustion_a = set(range(n))
        exhaustion_b = set(range(0, n, 2)) | set(range(1, min(n, 2 * n // 3), 2)) | {1, 3}
        for cut in (exhaustion_a, exhaustion_b | {6}):
            val = open_cut_pairing(chi, omega, cut, c_entries)
            assert val == full and abs(val) <= 1  # ||chi|| = ||omega|| = 1
        z_p = sum(c_entries[i] ** 2 for i in exhaustion_a)
        assert z_p >= floor * n
        assert (full**2) / z_p <= normalized_product_overlap_bound(n, floor)
    # Phi_P is not Cauchy along the exhaustion: increments equal the added closed weight
    zs = [sum(c_entries[i] ** 2 for i in range(n)) for n in (10, 20, 40, 80)]
    for z_small, z_big, gap in zip(zs, zs[1:], (10, 20, 40)):
        assert z_big - z_small >= floor * gap
    # random finitely supported pairs: the normalised overlap decays at least as 1/(c n)
    for _ in range(20):
        sup = rng.choice(60, size=5, replace=False)
        vec = rng.integers(-5, 6, size=5)
        x = {int(k): Fraction(int(v)) for k, v in zip(sup, vec)}
        nx = sum(v**2 for v in x.values())
        if nx == 0:
            continue
        val = open_cut_pairing(x, x, set(range(64)), c_entries)
        assert val**2 / (nx**2 * sum(c_entries[i] ** 2 for i in range(64))) <= normalized_product_overlap_bound(64, floor)
    # the 1/(c rank P) bound is asymptotically attained: w_0 = 1 on chi = omega = e_0 and floor weight 1/4 elsewhere
    tight = {i: (Fraction(1) if i == 0 else Fraction(1, 2)) for i in range(4001)}
    for n in (10, 100, 4000):
        z_p = sum(tight[i] ** 2 for i in range(n))
        val = open_cut_pairing({0: Fraction(1)}, {0: Fraction(1)}, set(range(n)), tight)
        ratio = (val**2 / z_p) / normalized_product_overlap_bound(n, floor)
        assert ratio == Fraction(n, n + 3) and ratio <= 1
    # trace-class contrast: C = diag(2^-i), Phi exists with ||Phi||^2 = 4/3 and tail (4/3) 4^-n
    tc = {i: Fraction(1, 2**i) for i in range(60)}
    total = sum(v**2 for v in tc.values())
    for n in (5, 10, 20):
        tail = total - sum(tc[i] ** 2 for i in range(n))
        assert tail == Fraction(4, 3) * Fraction(1, 4**n) - Fraction(4, 3) * Fraction(1, 4**60)


def test_e15b_uncut_norm_and_e17_closed_contraction_are_a01i():
    """C11 composition.  (E.15b) identifies the squared norm of the uncut C_b with Tr(C_b^dag C_b), and (E.17)'s
    bound |Tr_{H_D} a| <= d_D ||a|| is sharp (a = +-1) and needs d_D < infinity.  Under the floor the closed
    contraction of the allowed operator W = C_b^dag C_b (||W|| <= 1) has partial sums >= c n, so Condition 5 for W
    holds iff Tr W < infinity iff dim H_D < infinity (P05 Prop. 5.1): reading (E.15b) for the uncut norm in Sec. 5.3
    already presupposes A01(i), while Model A shows a separately normalised uncut vector is consistent with
    dim H_D = infinity."""
    rng = np.random.default_rng(1715)
    for d in (1, 3, 6):
        for _ in range(40):
            a = rng.normal(size=(d, d)) + 1j * rng.normal(size=(d, d))
            assert abs(np.trace(a)) <= d * np.linalg.norm(a, 2) + 1e-12
        for sign in (1, -1):
            assert abs(np.trace(sign * np.eye(d))) == d * np.linalg.norm(sign * np.eye(d), 2)
        # P05 sandwich for W with spectrum in [c, 1]
        c = 0.3
        w = np.diag(rng.uniform(c, 1.0, d))
        assert c * d <= np.trace(w) <= d
    weights = [Fraction(1) if i % 2 == 0 else Fraction(1, 4) for i in range(400)]
    partial = closed_contraction_partial(weights)
    for n in (10, 100, 400):
        assert partial[n - 1] >= Fraction(1, 4) * n
        assert partial[n - 1] == Fraction(5, 8) * n
    # reading (E.15b): the uncut squared norm would be the divergent closed trace; Model A's separately
    # normalised uncut vector keeps Z[X] = 1/2 while dim H_D is infinite
    model = model_a(12)
    delta = boost_response(model["probe"], model["probe"], model["areas"], model["eta"])
    assert sp.simplify(delta - 1) == 0
