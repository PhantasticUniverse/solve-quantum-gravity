"""Part I.A: credit for the exact steps of v2 App. F.3 and the Sec. 5.3 / App. D identities it uses."""

import math
from fractions import Fraction

import numpy as np
import sympy as sp

from f3_steps import (
    alpha_squared_one_mode,
    bathtub_value,
    boost_ratio,
    boosted_change,
    cross_wigner,
    d20_closed_form,
    d20_from_characteristic_function,
    d20_gauss_hermite,
    d21_left_side,
    f14_alpha,
    f14_packet_moments,
    f15_cauchy_schwarz_bound,
    f15_lower_envelope,
    f15_sharp_envelope,
    f16_bound,
    f17a_defect,
    f17b_connected_mixed_derivative,
    f17d_defect,
    one_mode_kernels,
    one_mode_states,
    one_quantum_wigner_ratio,
    regular_replica_ratio,
    resolvent_wavefunction_data,
    sin_sin_operator_expectation,
    sin_sin_small_source_limit,
    sine_quotient_defect,
    wigner_transform,
)


def test_f14_wigner_constant_five_and_f15_sharp_envelope():
    """(F.14b): W_1 = (4|alpha|^2 - 1) W_Omega exactly (SymPy Wigner transform of a^dag psi_0), the Gaussian is
    (C.16a), and for alpha of (F.14a) (conjugated v_j) with one or two modes E[(4|alpha|^2 - 1)^2] =
    8|v|^4 - 4|v|^2 + 1 = 5 at |v| = 1, independent of Delta_j, hbar and v.  (F.15) holds; the sharp envelopes over
    0 <= f <= 1 are m (1 - 2 log m) (upper-tail indicator) and m + 2 (1 - m) log(1 - m) (lower-tail indicator),
    with endpoint values 0 and 1 from the constant filters; the upper one also bounds |int W_1 f| (the negative part
    is at most m), is never above sqrt(5 m) (max ratio 4 e^{-3/4} / sqrt 5) and is o(sqrt m)."""
    x, p = sp.symbols("x p", real=True)
    delta, hbar = sp.symbols("Delta hbar", positive=True)
    psi0, psi1 = one_mode_states(x, delta)
    w0 = wigner_transform(psi0, x, p, hbar)
    w1 = wigner_transform(psi1, x, p, hbar)
    c16a = sp.exp(-(x**2) / (2 * delta**2) - 2 * delta**2 * p**2 / hbar**2) / (sp.pi * hbar)
    assert sp.simplify(w0 - c16a) == 0
    assert sp.simplify(w1 - (4 * alpha_squared_one_mode(x, p, delta, hbar) - 1) * w0) == 0
    # R = 2|alpha|^2 is Exp(1) under W_Omega: Laplace transform 1/(1 + s)
    s = sp.Symbol("s", positive=True)
    lap = sp.integrate(w0 * sp.exp(-2 * s * alpha_squared_one_mode(x, p, delta, hbar)), (x, -sp.oo, sp.oo), (p, -sp.oo, sp.oo))
    assert sp.simplify(lap**2 - 1 / (1 + s) ** 2) == 0 and lap.is_positive
    # multi-mode constant (F.14b) by exact Gaussian moments
    for n_modes in (1, 2):
        first, second, norm2, coeffs = f14_packet_moments(n_modes)
        assert sp.expand(first - (2 * norm2 - 1)) == 0
        assert sp.expand(second - (8 * norm2**2 - 4 * norm2 + 1)) == 0
        assert second.free_symbols <= set(coeffs)
    first, second, norm2, coeffs = f14_packet_moments(2)
    unit = {coeffs[0]: sp.Rational(3, 5), coeffs[1]: 0, coeffs[2]: 0, coeffs[3]: sp.Rational(4, 5)}
    assert second.subs(unit) == 5 and first.subs(unit) == 1
    # (F.15) envelope: int_{R0}^inf (2r - 1) e^-r dr = (2 R0 + 1) e^-R0 with e^-R0 = m
    r, r0, m = sp.Symbol("r", positive=True), sp.Symbol("R0", positive=True), sp.Symbol("m", positive=True)
    tail = sp.integrate((2 * r - 1) * sp.exp(-r), (r, r0, sp.oo))
    assert sp.simplify(tail - (2 * r0 + 1) * sp.exp(-r0)) == 0
    assert sp.simplify(tail.subs(r0, sp.log(1 / m)) - f15_sharp_envelope(m)) == 0
    # envelope <= sqrt(5 m): with m = e^-t the ratio (1 + 2t) e^{-t/2} / sqrt 5 peaks at t = 3/2
    t = sp.Symbol("t", positive=True)
    ratio = (1 + 2 * t) * sp.exp(-t / 2)
    assert sp.solve(sp.diff(ratio, t), t) == [sp.Rational(3, 2)]
    peak = ratio.subs(t, sp.Rational(3, 2))
    assert sp.simplify(peak - 4 * sp.exp(-sp.Rational(3, 4))) == 0
    assert sp.N(peak / sp.sqrt(5), 30) < sp.Rational(846, 1000) and sp.N(16 * sp.exp(-sp.Rational(3, 2)), 30) < 5
    # random step functions never beat the envelope; the indicator attains it
    rng = np.random.default_rng(24)
    for _ in range(400):
        edges = np.concatenate(([0.0], np.sort(rng.uniform(0.0, 8.0, 7)), [np.inf]))
        vals = rng.uniform(0.0, 1.0, 8)
        mass, val = bathtub_value(vals, edges)
        assert f15_lower_envelope(mass) - 1e-12 <= val <= f15_sharp_envelope(mass) + 1e-12
        assert f15_sharp_envelope(mass) <= f15_cauchy_schwarz_bound(mass) + 1e-12
        # 2R - 1 >= -1, so the negative part is at most m and the upper envelope bounds |int W_1 f| as well
        assert -mass - 1e-12 <= f15_lower_envelope(mass) and abs(val) <= f15_sharp_envelope(mass) + 1e-12
    for mm in (0.5, 0.1, 1e-3, 1e-6):
        mass, val = bathtub_value(np.array([1.0]), np.array([-np.log(mm), np.inf]))
        assert math.isclose(mass, mm, rel_tol=1e-12) and math.isclose(val, f15_sharp_envelope(mm), rel_tol=1e-12)
        assert math.isclose(f15_sharp_envelope(mm), mm * (1 + 2 * math.log(1 / mm)), rel_tol=1e-14)
    # the lower envelope is attained by the lower-tail indicator 1[R <= -log(1 - m)] (well-conditioned masses)
    for mm in (0.9, 0.5, 0.1, 1e-3):
        mass, val = bathtub_value(np.array([1.0, 0.0]), np.array([0.0, -np.log1p(-mm), np.inf]))
        assert math.isclose(mass, mm, rel_tol=1e-12) and math.isclose(val, f15_lower_envelope(mm), rel_tol=1e-10)
    assert f15_sharp_envelope(1e-6) / f15_cauchy_schwarz_bound(1e-6) < 0.013
    # endpoints: the constant filters f = 0 and f = 1 (both admissible) give exactly 0 and 1 = E(2R - 1)
    for env in (f15_sharp_envelope, f15_lower_envelope):
        assert env(0.0) == 0.0 and env(1.0) == 1.0
    assert bathtub_value(np.array([1.0]), np.array([0.0, np.inf])) == (1.0, 1.0)
    assert f15_sharp_envelope(sp.Integer(0)) == 0 and f15_sharp_envelope(sp.Integer(1)) == 1


def test_f13_f14a_conjugated_coefficients_pointwise_two_mode_wigner():
    """(F.13) has plain v_j and (F.14a) conjugated v_j (rendered p. 96; plain-text extraction loses the overbar).
    The convention of the transform is fixed first: e^{i k x} psi0 has W_0(x, p - hbar k).  The two-mode
    Wigner function of sum_j v_j a_j^dag |Omega>, computed directly from the wavefunction, equals
    (4|alpha|^2 - 1) W_Omega with alpha = sum_j conj(v_j) z_j, z_j = x_j / (2 Delta_j) + i Delta_j p_j / hbar.  At
    v = (1, i)/sqrt 2, Delta = hbar = 1, q = (2, 0), p = (0, 1) the ratio W_1/W_0 is 7; the unconjugated
    coordinate sum_j v_j z_j would give -1.  At a displaced centre alpha depends on z_j - z_j^0 only (v = i at
    q = q^0 = 2, p = p^0 = 0 gives alpha = 0)."""
    x, p, k = sp.symbols("x p k", real=True)
    delta, hbar = sp.symbols("Delta hbar", positive=True)
    psi0, _ = one_mode_states(x, delta)
    boosted = cross_wigner(sp.exp(sp.I * k * x) * psi0, sp.exp(sp.I * k * x) * psi0, x, p, hbar)
    w0 = wigner_transform(psi0, x, p, hbar)
    assert sp.simplify(boosted - w0.subs(p, p - hbar * k)) == 0
    kernels = one_mode_kernels(x, p, delta, hbar)
    assert sp.simplify(kernels[(0, 0)] - w0) == 0
    v = [1 / sp.sqrt(2), sp.I / sp.sqrt(2)]
    one = [sp.Integer(1), sp.Integer(1)]
    qs, ps = [sp.Integer(2), sp.Integer(0)], [sp.Integer(0), sp.Integer(1)]
    ratio = one_quantum_wigner_ratio(v, qs, ps, one, 1, kernels, x, p, delta, hbar)
    assert ratio == 7
    alpha = f14_alpha(v, qs, ps, [0, 0], [0, 0], one, 1)
    assert sp.simplify(alpha - sp.sqrt(2)) == 0 and sp.simplify(4 * alpha * sp.conjugate(alpha) - 1) == 7
    plain = sum(vj * (qj / 2 + sp.I * pj) for vj, qj, pj in zip(v, qs, ps))
    assert sp.simplify(4 * plain * sp.conjugate(plain) - 1) == -1
    # displaced centre: the conjugate multiplies z_j - z_j^0, so v = i at q = q^0 = 2, p = p^0 = 0 gives alpha = 0
    two, zero, unit = sp.Integer(2), sp.Integer(0), sp.Integer(1)
    assert f14_alpha([sp.I], [two], [zero], [two], [zero], [unit], unit) == 0
    # general phase-space points, a second coefficient vector and unequal widths: ratio = 4|alpha|^2 - 1
    rng = np.random.default_rng(1314)
    for vv in (v, [sp.Rational(3, 5), -sp.Rational(4, 5) * sp.I]):
        for _ in range(3):
            qq = [sp.Rational(int(t), 3) for t in rng.integers(-6, 7, 2)]
            pp = [sp.Rational(int(t), 4) for t in rng.integers(-6, 7, 2)]
            dd = [sp.Rational(1, 2), sp.Integer(2)]
            r = one_quantum_wigner_ratio(vv, qq, pp, dd, sp.Rational(3, 2), kernels, x, p, delta, hbar)
            al = f14_alpha(vv, qq, pp, [0, 0], [0, 0], dd, sp.Rational(3, 2))
            assert sp.simplify(r - (4 * al * sp.conjugate(al) - 1)) == 0
            # alpha depends on the displacement from (q^0, p^0) only
            q0 = [sp.Rational(int(t), 5) for t in rng.integers(-6, 7, 2)]
            p0 = [sp.Rational(int(t), 7) for t in rng.integers(-6, 7, 2)]
            moved = f14_alpha(vv, [a + b for a, b in zip(qq, q0)], [a + b for a, b in zip(pp, p0)], q0, p0, dd, sp.Rational(3, 2))
            assert sp.simplify(moved - al) == 0


def test_c15_identity_f16_printed_coefficient_sharp_and_projected_domain():
    """(C.14)-(C.15): with M the closure of the clock form domain and Psi_L = L (L + u)^-1 P_M psi,
    ||psi - Psi_L||^2 + Q[Psi_L]/L = 1 - <psi|Psi_L> and Q[Psi_L] <= L/4 hold exactly (equality at u = L) for every
    normalised psi, including components in M^perp, on which the window projection is extended by zero.  Markov gives
    ||(1 - P_D) Psi_L||^2 <= L/(4 l), which is the square of the coefficient (1/2) (L/l)^{1/2} printed in (F.16);
    the point masses at u = L (1 + 1/n), l = L, with excluded weight (n/(2n+1))^2 -> 1/4 show that this Markov
    subestimate for the projected resolvent vector is sharp.  The complete inequality has a smaller optimal
    coefficient: with p = ||(1 - P_D) psi||^2, d = 1 - <psi|Psi_L> and x = l/L, spectral calculus gives
    d >= p x/(1 + x) (M^perp included), so sqrt p <= sqrt d + C (L/l)^{1/2} with
    C = sup_x sqrt(x) (1 - sqrt(x/(1 + x))) = ((sqrt 5 - 1)/2)^{5/2} = 0.3002831..., approached by a point mass just
    above l at x = (sqrt 5 - 1)/2.  (F.16) holds for psi in M^perp too; membership in M is what makes the overlap
    loss 1 - <psi|Psi_L> -> ||(1 - P_M) psi||^2 vanish as L grows.  The window is closed: a reading u = l is
    accepted."""
    xs = sp.Symbol("x", positive=True)
    gain = sp.sqrt(xs) * (1 - sp.sqrt(xs / (1 + xs)))
    golden = (sp.sqrt(5) - 1) / 2
    assert sp.solve(sp.diff(gain, xs), xs) == [golden]
    assert sp.simplify(gain.subs(xs, golden) - golden ** sp.Rational(5, 2)) == 0
    c_full = float(golden ** sp.Rational(5, 2))
    assert abs(c_full - 0.3002831060007776) < 1e-15 and c_full < 0.5
    rng = np.random.default_rng(2024)
    for trial in range(60):
        n = int(rng.integers(2, 9))
        raw = [Fraction(int(v)) for v in rng.integers(1, 20, n)]
        perp = Fraction(int(rng.integers(0, 4)), 10) if trial % 2 else Fraction(0)
        probs = [(1 - perp) * v / sum(raw) for v in raw]
        readings = [Fraction(int(v), int(rng.integers(1, 7))) for v in rng.integers(0, 60, n)]
        L = Fraction(int(rng.integers(1, 30)), int(rng.integers(1, 5)))
        ell = Fraction(int(rng.integers(1, 80)), int(rng.integers(1, 4)))
        dat = resolvent_wavefunction_data(probs, readings, L, ell, perp)
        assert dat["dist2"] + dat["form"] / L == 1 - dat["overlap"]
        assert dat["form"] <= L / 4
        assert dat["excluded_psi_L"] * ell <= dat["form"]
        lhs = math.sqrt(dat["excluded_psi"])
        assert lhs <= math.sqrt(dat["dist2"]) + math.sqrt(dat["excluded_psi_L"]) + 1e-12
        assert lhs <= f16_bound(dat["overlap"], L, ell) + 1e-12
        x_ratio = ell / L
        assert 1 - dat["overlap"] >= dat["excluded_psi"] * x_ratio / (1 + x_ratio)
        assert lhs <= math.sqrt(1 - dat["overlap"]) + c_full * math.sqrt(L / ell) + 1e-12
        # the overlap loss tends to ||(1 - P_M) psi||^2: exactly sum_k p_k u_k / (L + u_k) above it
        big = resolvent_wavefunction_data(probs, readings, L * 10**6, ell, perp)
        excess = sum((pk * u / (L * 10**6 + u) for pk, u in zip(probs, readings)), Fraction(0))
        assert 1 - big["overlap"] - perp == excess and excess <= Fraction(60, 10**6 * L)
    # the printed form (1 - <psi|Psi_L>)^1/2 + (1/2)(L/l)^1/2, evaluated exactly
    assert f16_bound(Fraction(0), Fraction(4), Fraction(1)) == 2.0
    assert math.isclose(f16_bound(Fraction(3, 4), Fraction(1), Fraction(4)), 0.75, rel_tol=1e-15)
    # psi entirely in M^perp: Psi_L = 0, the loss is 1 for every L, and (F.16) still holds
    for L, ell in ((Fraction(1), Fraction(1)), (Fraction(9), Fraction(1, 3))):
        dat = resolvent_wavefunction_data([], [], L, ell, Fraction(1))
        assert (dat["overlap"], dat["dist2"], dat["form"], dat["excluded_psi"], dat["excluded_psi_L"]) == (0, 1, 0, 1, 0)
        assert 1 <= f16_bound(dat["overlap"], L, ell)
    # threshold equality: a reading exactly at l is inside the closed window 1_[0, l]
    at = resolvent_wavefunction_data([Fraction(1)], [Fraction(1)], Fraction(1), Fraction(1))
    assert (at["excluded_psi"], at["excluded_psi_L"], at["form"]) == (0, 0, Fraction(1, 4))
    above = resolvent_wavefunction_data([Fraction(1)], [Fraction(1)], Fraction(1), Fraction(99, 100))
    assert (above["excluded_psi"], above["excluded_psi_L"]) == (1, Fraction(1, 4))
    L = Fraction(7)
    eq = resolvent_wavefunction_data([Fraction(1)], [L], L, L / 2)
    assert eq["form"] == L / 4
    for n in (1, 10, 100, 1000):
        dat = resolvent_wavefunction_data([Fraction(1)], [L * (1 + Fraction(1, n))], L, L)
        assert dat["excluded_psi_L"] == Fraction(n, 2 * n + 1) ** 2
        assert dat["excluded_psi_L"] <= (Fraction(1, 2)) ** 2 * L / L
    assert 1 - 4 * Fraction(1000, 2001) ** 2 < Fraction(1, 1000)
    # the complete coefficient is approached: one point mass just above l, with l/L near the golden ratio conjugate
    L, ell = Fraction(1), Fraction(618034, 10**6)
    for n, gap in ((10**3, Fraction(1, 10**3)), (10**6, Fraction(1, 10**5))):
        dat = resolvent_wavefunction_data([Fraction(1)], [ell * (1 + Fraction(1, n))], L, ell)
        assert dat["excluded_psi"] == 1
        coeff = (1 - math.sqrt(1 - dat["overlap"])) * math.sqrt(ell / L)
        assert c_full - float(gap) < coeff < c_full
    try:
        resolvent_wavefunction_data([Fraction(1, 2)], [Fraction(1)], Fraction(1), Fraction(1))
        raised = False
    except ValueError:
        raised = True
    assert raised


def test_f17a_f17d_excluded_component_bounds_exact_and_attained():
    """(F.17a): for a unitary boost B commuting with P_D, <psi|B|psi> - <psi|P_D B P_D|psi> equals
    <(1-P_D)psi|B|(1-P_D)psi> exactly, so its modulus is <= ||(1-P_D)psi||^2 with equality when B = 1 on the
    excluded space.  (F.17d): the omitted part of the boost change is <= 2p ||psi_L|| ||psi_R||, attained when the
    two right-sided excluded components are opposite and aligned with that of psi_L."""
    rng = np.random.default_rng(17)
    dim, k = 7, 3
    proj = np.diag([1.0] * k + [0.0] * (dim - k)).astype(complex)
    for _ in range(50):
        def haar(n):
            z = rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n))
            q, r = np.linalg.qr(z)
            return q * (np.diag(r) / np.abs(np.diag(r)))
        boost = np.zeros((dim, dim), complex)
        boost[:k, :k], boost[k:, k:] = haar(k), haar(dim - k)
        psi = rng.normal(size=dim) + 1j * rng.normal(size=dim)
        psi /= np.linalg.norm(psi)
        lhs, exact = f17a_defect(psi, boost, proj)
        assert abs(lhs - exact) < 1e-13
        excl = np.linalg.norm(psi - proj @ psi) ** 2
        assert abs(lhs) <= excl + 1e-13
        boost_id = boost.copy()
        boost_id[k:, k:] = np.eye(dim - k)
        lhs_id, _ = f17a_defect(psi, boost_id, proj)
        assert abs(abs(lhs_id) - excl) < 1e-13
    # (F.17d) random states with excluded probability at most p
    for _ in range(50):
        states = []
        for _s in range(3):
            v = rng.normal(size=dim) + 1j * rng.normal(size=dim)
            states.append(v / np.linalg.norm(v))
        psi_l, psi_r, psi_r_eta = states
        p = max(float(np.linalg.norm(s - proj @ s) ** 2) for s in states)
        assert abs(f17d_defect(psi_l, psi_r, psi_r_eta, proj)) <= 2 * p + 1e-13
    # attainment: excluded components +-sqrt(p) along a common direction
    pval = 0.09
    e_in, e_out = np.eye(dim)[0], np.eye(dim)[dim - 1]
    psi_l = np.sqrt(1 - pval) * e_in + np.sqrt(pval) * e_out
    psi_r = np.sqrt(1 - pval) * e_in - np.sqrt(pval) * e_out
    psi_r_eta = np.sqrt(1 - pval) * e_in + np.sqrt(pval) * e_out
    signed = f17d_defect(psi_l, psi_r, psi_r_eta, proj)
    assert abs(signed - 2 * pval) < 1e-15  # the signed value <psi_L|(1 - P)(psi_R,eta - psi_R)> = +2p
    assert f17d_defect(np.ones(1), -np.ones(1), np.ones(1), np.zeros((1, 1))) == 2


def test_one_loop_boost_ratio_d21_and_f17c_value():
    """(5.34): e^eta G0(-d, e^eta d)/G0(-d, d) = 4 e^eta/(1 + e^eta)^2 = sech^2(eta/2), so the boost reduces the
    correlator by tanh^2(eta/2) (1/4 at eta = log 3).  (D.21): if the boost preserved G_sigma the vacuum terms would
    give c_perp tanh^2(eta/2)/4.  (F.17c): the leading point-insertion one-loop change at eta = log 3 is exactly
    c_perp/(16 d^2); the printed factor 1 + O((Delta u/d)^2 + d^2/b^2) (insertion width, regular part on g_0) is not
    checked here."""
    eta = sp.Symbol("eta", real=True)
    d, c = sp.symbols("d c_perp", positive=True)
    ratio = boost_ratio(eta)
    assert sp.simplify((ratio - 4 * sp.exp(eta) / (1 + sp.exp(eta)) ** 2).rewrite(sp.exp)) == 0
    assert sp.simplify((ratio - sp.sech(eta / 2) ** 2).rewrite(sp.exp)) == 0
    assert sp.simplify((1 - ratio - sp.tanh(eta / 2) ** 2).rewrite(sp.exp)) == 0
    assert sp.simplify(ratio.subs(eta, sp.log(3))) == sp.Rational(3, 4)
    assert sp.simplify(boosted_change(sp.log(3), d, c) - c / (16 * d**2)) == 0
    assert sp.simplify((d21_left_side(eta, d, c) - c * sp.tanh(eta / 2) ** 2 / 4).rewrite(sp.exp)) == 0
    assert sp.simplify(d21_left_side(sp.log(3), d, c)) == c / 16
    # the change is positive for every eta > 0 and vanishes only at eta = 0
    for val in (sp.Rational(1, 10), 1, sp.log(3), 5):
        assert boosted_change(val, d, c).subs({d: 1, c: 1}) > 0
    assert boosted_change(0, d, c) == 0


def test_d20_sin_sin_closed_form_f17f_limit_and_d49_cauchy_schwarz():
    """(D.20): E sin(jL X) sin(jR Y) = exp(-(jL^2 GLL + jR^2 GRR)/2) sinh(jL jR GLR) for centred Gaussian (X, Y),
    from the characteristic function and by independent Gauss-Hermite quadrature; odd in jL (so the sign of jL fixes
    delta_eta > 0).  The Gaussian (commuting) form of (F.17f): the j -> 0 limit of <O>/j^2 is GLR and of
    delta_eta/j^2 is the change of GLR, with the dominating bound |sin a sin b| <= |a b|.  (D.49):
    Z2cyc/Z1^2 >= 1/int e^s d(s), with equality iff k_a(s) is proportional to e^s."""
    jl, jr, j = sp.symbols("j_L j_R j", real=True)
    gll, grr = sp.symbols("G_LL G_RR", positive=True)
    glr, g0, g1 = sp.symbols("G_LR G0 G1", real=True)
    closed = d20_closed_form(jl, jr, gll, grr, glr)
    assert sp.simplify((closed - d20_from_characteristic_function(jl, jr, gll, grr, glr)).rewrite(sp.exp)) == 0
    assert sp.simplify(closed.subs(jl, -jl) + closed) == 0
    for args in ((0.9, -1.3, 1.0, 2.0, 0.7), (0.4, 0.6, 0.5, 0.8, -0.3), (1.7, 1.1, 1.2, 0.9, 0.95)):
        assert abs(d20_gauss_hermite(*args) - d20_closed_form(*args)) < 1e-13
    assert sp.limit(d20_closed_form(j, j, gll, grr, glr) / j**2, j, 0) == glr
    delta_eta = d20_closed_form(j, j, gll, grr, g1) - d20_closed_form(j, j, gll, grr, g0)
    assert sp.simplify(sp.limit(delta_eta / j**2, j, 0) - (g1 - g0)) == 0
    grid = np.linspace(-6.0, 6.0, 41)
    for jj in (0.05, 0.5, 2.0):
        a, b = np.meshgrid(jj * grid, jj * grid)
        assert np.all(np.abs(np.sin(a) * np.sin(b)) <= np.abs(a * b) + 1e-15)
    # (D.49) on a three-area measure
    areas = [0, 1, 2]
    mu = [Fraction(1, 2), Fraction(1, 3), Fraction(1, 6)]
    kernels = [[sp.Rational(1, 2), sp.Rational(1, 3)], [sp.Rational(1, 5)], [sp.Rational(2, 7), sp.Rational(1, 9), 1]]
    r2, bound = regular_replica_ratio(areas, [sp.Rational(m.numerator, m.denominator) for m in mu], kernels)
    assert sp.N(r2 - bound, 40) > 0
    kappa = sp.Rational(3, 11)
    tight = [[kappa * sp.exp(s)] * len(ks) for s, ks in zip(areas, kernels)]
    r2_eq, bound_eq = regular_replica_ratio(areas, [sp.Rational(m.numerator, m.denominator) for m in mu], tight)
    assert sp.simplify(r2_eq - bound_eq) == 0


def test_f17b_connected_source_derivative_and_f17f_operator_limit():
    """(F.17b) defines Delta_eta G_LR as -Re d^2/(dj_L dj_R) log(Z_eta/Z_0) at j = 0.  On finite source
    distributions with nonzero means this is the change of the connected covariance (normalisation of the
    unnormalised Z drops out), while the sin-sin quotient of (F.17f) tends to the change of the uncentred moment
    E[XY]: the two agree exactly when the product of the means is unchanged, e.g. when single insertions have zero
    expectation as on p. 97.  The derivative is signed (anticorrelated X = (1, -1), Y = (-1, 1) give -1).  For a
    Gaussian with means, -d^2 log Z = G_LR.  The operator form of (F.17f): for Hermitian A, B (not commuting) and
    psi with finite second moments, sin(j A) psi / j -> A psi in norm by spectral calculus (error
    <= j^2 ||A^3 psi|| / 6; exactly 1 - sin 1 for A = diag(0, 1), psi = e_1, j = 1), so
    Re<psi, sin(jA) sin(jB) psi>/j^2 -> Re<A psi, B psi>, and the same for the difference of two vectors (boosted
    minus unboosted)."""
    half, third = sp.Rational(1, 2), sp.Rational(1, 3)
    probs0, xs0, ys0 = [half, third, 1 - half - third], [1, -1, 2], [2, 0, -1]
    probs1, xs1, ys1 = [half, half], [1, 3], [1, 2]
    for probs, xs, ys in ((probs0, xs0, ys0), (probs1, xs1, ys1)):
        mean_x = sum(pk * xk for pk, xk in zip(probs, xs))
        mean_y = sum(pk * yk for pk, yk in zip(probs, ys))
        exy = sum(pk * xk * yk for pk, xk, yk in zip(probs, xs, ys))
        conn = f17b_connected_mixed_derivative(probs, xs, ys)
        assert conn == exy - mean_x * mean_y
        assert f17b_connected_mixed_derivative(probs, xs, ys, norm=sp.Rational(7, 3)) == conn
        assert sin_sin_small_source_limit(probs, xs, ys) == exy
    # the boosted-minus-unboosted difference: connected and uncentred changes differ by the change of m_L m_R
    d_conn = f17b_connected_mixed_derivative(probs1, xs1, ys1) - f17b_connected_mixed_derivative(probs0, xs0, ys0)
    d_sin = sin_sin_small_source_limit(probs1, xs1, ys1) - sin_sin_small_source_limit(probs0, xs0, ys0)
    assert (d_conn, d_sin) == (sp.Rational(1, 4), sp.Rational(17, 6))  # 1/2 - 1/4 and 7/2 - 2/3
    centred = ([half, half], [1, -1], [2, -2])
    centred_eta = ([half, half], [1, -1], [3, -3])
    assert f17b_connected_mixed_derivative(*centred_eta) - f17b_connected_mixed_derivative(*centred) == 1
    # the connected derivative is signed: anticorrelated insertions give -1
    assert f17b_connected_mixed_derivative([half, half], [1, -1], [-1, 1]) == -1
    assert sin_sin_small_source_limit(*centred_eta) - sin_sin_small_source_limit(*centred) == 1
    # Gaussian with means: the connected mixed derivative is G_LR
    jl, jr = sp.symbols("j_L j_R", real=True)
    ml, mr, glr = sp.symbols("m_L m_R G_LR", real=True)
    gll, grr = sp.symbols("G_LL G_RR", positive=True)
    log_z = sp.I * (jl * ml + jr * mr) - (jl**2 * gll + 2 * jl * jr * glr + jr**2 * grr) / 2
    assert sp.simplify(-sp.re(sp.diff(log_z, jl, jr))) == glr
    # operator form with non-commuting Hermitian A, B; first an exact spectral value of the sine-quotient defect:
    # A = diag(0, 1), psi = e_1, j = 1 gives |sin 1 - 1| = 1 - sin 1
    defect = sine_quotient_defect(np.diag([0.0, 1.0]), np.array([0.0, 1.0]), 1.0)
    assert math.isclose(defect, 1.0 - math.sin(1.0), rel_tol=1e-14)
    rng = np.random.default_rng(1717)
    dim = 6
    for _ in range(10):
        a_mat = rng.normal(size=(dim, dim)) + 1j * rng.normal(size=(dim, dim))
        b_mat = rng.normal(size=(dim, dim)) + 1j * rng.normal(size=(dim, dim))
        a_mat, b_mat = (a_mat + a_mat.conj().T) / 2, (b_mat + b_mat.conj().T) / 2
        assert np.linalg.norm(a_mat @ b_mat - b_mat @ a_mat) > 1e-3
        psi = rng.normal(size=dim) + 1j * rng.normal(size=dim)
        psi_eta = rng.normal(size=dim) + 1j * rng.normal(size=dim)
        psi, psi_eta = psi / np.linalg.norm(psi), psi_eta / np.linalg.norm(psi_eta)
        cube = np.linalg.norm(np.linalg.matrix_power(a_mat, 3) @ psi)
        target = np.vdot(a_mat @ psi, b_mat @ psi)
        target_diff = (np.vdot(a_mat @ psi_eta, b_mat @ psi_eta) - target).real
        errs = []
        for j in (1e-1, 1e-2, 1e-3):
            defect = sine_quotient_defect(a_mat, psi, j)
            assert defect <= j**2 * cube / 6 * (1 + 1e-9) + 1e-15
            quotient = sin_sin_operator_expectation(a_mat, b_mat, psi, j) / j**2
            errs.append(abs(quotient - target))
            diff = (sin_sin_operator_expectation(a_mat, b_mat, psi_eta, j) / j**2 - quotient).real
            assert abs(diff - target_diff) <= 50 * j**2 * (1 + np.linalg.norm(a_mat, 2) * np.linalg.norm(b_mat, 2)) ** 2
        assert errs[1] < errs[0] / 50 and errs[2] < errs[1] / 50
        assert math.isclose(target.real, 0.5 * np.vdot(psi, (a_mat @ b_mat + b_mat @ a_mat) @ psi).real, rel_tol=1e-12)
