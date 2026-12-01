"""Part II.1: Audit 16's exact H^2 parallel-propagator bracket against Mogni (P05) Eq. (13), (23), App. A and (24)."""

import math

import numpy as np
import sympy as sp

from h2_transport import (
    audit16_loop,
    block_constant,
    block_hs,
    cell_pairs,
    focusing,
    focusing2,
    holonomy,
    hs_norms,
    mogni_c_eps,
    mogni_hs_bound,
    pair_transport,
    pair_transport_ibp,
    term_bounds,
    z1_smearing_bracket,
)


def test_audit16_kernel_is_mogni_eq13_and_eq23_symbolic():
    """SymPy.  The frame dual to Audit 16's coframe is g-orthonormal and parallel exactly when theta' = -e^{z1} zdot2
    (Christoffels G^1_22 = -e^{2 z1}, G^2_12 = 1); its kernel tensor sum_c E_c(v) (x) E_c(v') has {z1, z1} factor
    cos(theta - theta') = cos Phi with Phi = Theta(w) - Theta(w'), Theta = -theta (Mogni Eqs. (13), (21)), and Audit 16's
    cross factors e^{-z1'} sin(theta' - theta).  Coefficients: Audit 16's 1/(4 kappa) = 1/(2K) (K = 2 kappa) equals
    Mogni's gamma^lat/hbar = 1/(2 K dOmega) per unit cell, with gamma^lat = 4 pi l_P^2/(rho_S^2 dOmega).  Differentiating
    cos Phi/(w w') in both arguments gives the linearised 1/(w^2 w'^2) plus exactly Mogni's four-term rho (Eq. 23);
    cos Phi - 1 = O((w - w')^2) with first derivatives O(w - w') at coincidence, so the delta' and delta coefficients are
    the linearised ones.  sqrt(w w') rho splits into the four (a, d) terms of App. A, and eps^2 C_eps exceeds
    tau + 4 sqrt(2 tau) + 4 at tau = log(1/eps) by exactly log(1/eps)."""
    v, vp, kappa, K, dO, G, hbar, rho = sp.symbols("v vp kappa K dOmega G hbar rho_S", positive=True)
    z1, z2, th = (sp.Function(n)(v) for n in ("z1", "z2", "theta"))
    z1p, thp = sp.symbols("z1p thetap", real=True)
    t0, t1 = sp.symbols("t0 t1", real=True)
    e1 = sp.Matrix([sp.cos(th), sp.sin(th) * sp.exp(-z1)])
    e2 = sp.Matrix([-sp.sin(th), sp.cos(th) * sp.exp(-z1)])
    g = sp.diag(1, sp.exp(2 * z1))
    for a, b, want in ((e1, e1, 1), (e2, e2, 1), (e1, e2, 0)):
        assert sp.simplify((a.T * g * b)[0] - want) == 0
    zdot = [z1.diff(v), z2.diff(v)]
    gam = {(0, 1, 1): -sp.exp(2 * z1), (1, 0, 1): sp.Integer(1), (1, 1, 0): sp.Integer(1)}
    for E in (e1, e2):
        cov = [E[i].diff(v) + sum(gam.get((i, j, k), 0) * zdot[j] * E[k] for j in range(2) for k in range(2))
               for i in range(2)]
        cov = [sp.simplify(c.subs(sp.Derivative(th, v), -sp.exp(z1) * z2.diff(v))) for c in cov]
        assert cov == [0, 0]
    sub = {th: t0}
    E1p = e1.subs(sub).subs(z1, z1p).subs(t0, t1)
    E2p = e2.subs(sub).subs(z1, z1p).subs(t0, t1)
    E1, E2 = e1.subs(sub), e2.subs(sub)
    kern = E1 * E1p.T + E2 * E2p.T
    assert sp.simplify(kern[0, 0] - sp.cos(t0 - t1)) == 0
    assert sp.simplify(kern[0, 1] - sp.exp(-z1p) * sp.sin(t1 - t0)) == 0
    assert sp.simplify(kern[1, 1] - sp.exp(-z1 - z1p) * sp.cos(t0 - t1)) == 0
    assert sp.simplify(sp.cos(t0 - t1) - sp.cos((-t0) - (-t1))) == 0  # Theta = -theta: same cosine
    assert sp.simplify(1 / (4 * kappa) - (1 / (2 * K)).subs(K, 2 * kappa)) == 0
    gamma_lat = 4 * sp.pi * G * hbar / (rho**2 * dO)
    assert sp.simplify(gamma_lat / hbar - 1 / (2 * K * dO).subs(K, rho**2 / (8 * sp.pi * G))) == 0
    w, wp, s = sp.symbols("w wp s", positive=True)
    Th = sp.Function("Theta")
    phi = Th(w) - Th(wp)
    m, mp_ = Th(w).diff(w), Th(wp).diff(wp)
    rho23 = ((sp.cos(phi) - 1) / (w**2 * wp**2) - sp.sin(phi) * mp_ / (w**2 * wp) + sp.sin(phi) * m / (w * wp**2)
             + sp.cos(phi) * m * mp_ / (w * wp))
    assert sp.simplify(sp.diff(sp.cos(phi) / (w * wp), w, wp) - 1 / (w**2 * wp**2) - rho23) == 0
    # coincidence orders, with a generic local cubic Theta(x) = c1 x + c2 x^2 + c3 x^3 (only C^2 matters)
    c1, c2, c3 = sp.symbols("c1 c2 c3", real=True)
    cubic = lambda x: c1 * x + c2 * x**2 + c3 * x**3
    f_minus_lin = (sp.cos(cubic(w) - cubic(wp)) - 1) / (w * wp)
    for expr, order in ((f_minus_lin, 2), (sp.diff(f_minus_lin, w), 1), (sp.diff(f_minus_lin, wp), 1)):
        ser = sp.series(expr.subs(wp, w + s), s, 0, order).removeO()
        assert sp.simplify(ser) == 0
    assert sp.simplify(sp.series(f_minus_lin.subs(wp, w + s), s, 0, 3).removeO()) != 0  # exactly second order
    assert sp.simplify(sp.diff(sp.cos(phi) / (w * wp), w).subs(wp, w) + 1 / w**3) == 0  # m-independent
    a, ap = w ** sp.Rational(-3, 2), wp ** sp.Rational(-3, 2)
    d, dp = m / sp.sqrt(w), mp_ / sp.sqrt(wp)
    four = (sp.cos(phi) - 1) * a * ap - sp.sin(phi) * a * dp + sp.sin(phi) * d * ap + sp.cos(phi) * d * dp
    assert sp.simplify(sp.sqrt(w * wp) * rho23 - four) == 0
    eps = sp.symbols("epsilon", positive=True)
    tau = sp.log(1 / eps)
    c_eps = (2 + sp.sqrt(2 * tau)) ** 2 / eps**2
    assert sp.simplify(eps**2 * c_eps - (tau + 4 * sp.sqrt(2 * tau) + 4) - tau) == 0
    assert math.isclose(mogni_c_eps(0.1), float(c_eps.subs(eps, sp.Rational(1, 10))), rel_tol=1e-14)


def test_exact_galerkin_bracket_converges_to_eq13_on_admissible_z1_smearings():
    """Independent exact Galerkin Omega = d alpha (alpha = kappa int v^2 g(zdot, dz), Pi = +Omega^{-1}, Audit 16's sign) on
    Audit 16's loops, for two z1 smearings projected to be frame-mean-zero (admissible, so Mogni's k_d drops out): the
    bracket converges to Mogni's Eq. (13) with its cos Phi factor at the algebraic rate ~M^-4 (M = 32..128 modes);
    relative errors < 3e-6 (amplitude 0.5, holonomy 1.26 rad) and < 1e-4 (amplitude 1, holonomy 8.93 rad) at M = 128.
    The linearised sign kernel on the same smearings misses by a factor 1.9 at amplitude 1, and the bracket scales as
    1/kappa."""
    f = lambda v: np.sin(2 * np.pi * (v - 0.1) / 0.9) + 0.5 * np.cos(3 * np.pi * (v - 0.1) / 0.9)
    h = lambda v: np.cos(2 * np.pi * (v - 0.1) / 0.9) * v + 0.2
    for amp, tol in ((0.5, 3e-6), (1.0, 1e-4)):
        errs = []
        for modes in (32, 64, 96, 128):
            r = z1_smearing_bracket(audit16_loop(amp, modes), f, h, nodes=1024)
            assert max(abs(x) for x in r["means"]) < 1e-13
            assert r["eq13"] < 0 and r["galerkin"] < 0
            errs.append(abs(r["galerkin"] / r["eq13"] - 1))
        assert errs[-1] < tol
        assert all(b < a / 2.5 for a, b in zip(errs, errs[1:]))
        order = math.log(errs[2] / errs[3]) / math.log(128 / 96)
        assert 3.5 < order < 4.5
        ratio = r["linear"] / r["eq13"]
        assert (ratio > 1.85) if amp == 1.0 else (1.1 < ratio < 1.2)
    hol = holonomy(audit16_loop(1.0, 8), [1.0])[0]
    assert math.isclose(hol, 8.9316, abs_tol=1e-3)  # Audit 16: theta(1) = -8.93 (theta = -Theta)
    r1 = z1_smearing_bracket(audit16_loop(0.5, 96), f, h, kappa=1.0, nodes=1024)
    r7 = z1_smearing_bracket(audit16_loop(0.5, 96), f, h, kappa=0.7, nodes=1024)
    assert math.isclose(0.7 * r7["galerkin"], r1["galerkin"], rel_tol=1e-9)
    assert math.isclose(0.7 * r7["eq13"], r1["eq13"], rel_tol=1e-12)


def test_mogni_hs_bound_and_four_terms_on_large_holonomy_loops():
    """Mogni App. A on Audit 16's loops (amplitudes 0.5, 1, 1.5: holonomy 1.26, 8.93, 38.9 rad; max |Phi| up to 54.7 rad):
    ||T||_HS from Eq. (23) literally equals the four-term (a, d) sum, every term obeys its App. A bound, and
    ||T||_HS <= eps^-2 (tau + 4 sqrt(2 tau) + 4) Xi2 <= C_eps Xi2 on [eps, v] for v = 0.7, 1.  The bound holds with
    room (ratio 44-86 here; the d (x) d term dominates).  Quadrature converged (48 vs 96 panels).  The derivative-free
    integration-by-parts form of <F_h, T G_h> (cos Phi only) matches the four-term kernel to 1e-7."""
    eps = 0.1
    for amp, hol in ((0.5, 1.2557), (1.0, 8.9316), (1.5, 38.875)):
        c = audit16_loop(amp)
        assert math.isclose(holonomy(c, [1.0])[0], hol, rel_tol=1e-4)
        for v in (0.7, 1.0):
            xi2 = focusing2(c, eps, v)
            assert xi2 <= focusing(c, eps, v)
            r = hs_norms(c, eps, v)
            assert math.isclose(r["hs"], r["hs_from_rho"], rel_tol=1e-12)
            for t, b in zip(r["terms"], term_bounds(eps, v, xi2)):
                assert t <= b
            bound = mogni_hs_bound(eps, v, xi2)
            assert math.isclose(sum(term_bounds(eps, v, xi2)), bound, rel_tol=1e-12)  # App. A arithmetic
            assert r["hs"] <= bound <= mogni_c_eps(eps) * xi2
            assert 40 < bound / r["hs"] < 120
            assert r["terms"][3] == max(r["terms"])
        assert math.isclose(hs_norms(c, eps, 1.0, 96)["hs"], hs_norms(c, eps, 1.0, 48)["hs"], rel_tol=1e-10)
    assert hs_norms(audit16_loop(1.5), eps, 1.0)["max_abs_phi"] > 50
    c = audit16_loop(1.0)
    cells, h = cell_pairs(0.2, 0.9, 8)
    for cell in cells[:4]:
        direct, ibp = pair_transport(c, cell, h, 64), pair_transport_ibp(c, cell, h, 128)
        assert abs(direct - ibp) <= 1e-7 * max(1.0, abs(direct))


def test_pair_sum_is_uniform_in_n_block_bound_versus_eq24():
    """New (composition of Audit 16's transport with the cell structure of Mogni's pairs).  For one rescaled pair per
    cell (N/2 disjoint cells of [0.2, 0.9]) on the 8.93-rad loop, sum_k |<a_k, T b_k>| <= sum_k ||T|_{I_k x I_k}||_HS
    <= eps^-2 (4 + 8 tau* + 2 tau*^2) Xi2 uniformly in N, so the classical transport remainder stays bounded (it
    saturates near 745) while Mogni's Eq. (24) majorant sqrt(N/2) ||T||_HS grows as sqrt N."""
    c = audit16_loop(1.0)
    lo, hi = 0.2, 0.9
    xi2 = focusing2(c, lo, hi)
    hs = hs_norms(c, lo, hi)["hs"]
    sums, blocks, mogni = [], [], []
    for npairs in (4, 16, 64, 128):
        cells, h = cell_pairs(lo, hi, npairs)
        pairs = [pair_transport(c, cell, h) for cell in cells]
        bl = [block_hs(c, cell) for cell in cells]
        tau_star = max(math.log(b / a) for a, b in cells)
        s_abs = sum(abs(p) for p in pairs)
        assert all(abs(p) <= b * (1 + 1e-9) for p, b in zip(pairs, bl))
        assert sum(bl) <= block_constant(0.1, tau_star) * xi2
        assert sum(bl) <= block_constant(lo, tau_star) * xi2  # same bound with eps -> lower end of the cells
        assert s_abs <= math.sqrt(npairs) * hs
        sums.append(s_abs)
        blocks.append(sum(bl))
        mogni.append(math.sqrt(npairs) * hs)
    assert abs(sums[-1] / sums[-2] - 1) < 0.02 and 700 < sums[-1] < 760
    # per-cell form with the cell's own lower end l_k: ||T_kk||_HS <= l_k^-2 (4 + 8 tau_k + 2 tau_k^2) Xi2(I_k),
    # asymptotically attained (the d (x) d term, cos Phi -> 1 on shrinking cells)
    cells, _ = cell_pairs(lo, hi, 128)
    ratios = np.array([block_hs(c, (a_, b_)) / (block_constant(a_, math.log(b_ / a_)) * focusing2(c, a_, b_, 16))
                       for a_, b_ in cells])
    assert ratios.max() <= 1 and ratios.min() > 0.9 and np.median(ratios) > 0.95
    assert max(blocks) < 1700 and blocks[-1] / blocks[0] < 1.4
    assert math.isclose(mogni[-1] / mogni[0], math.sqrt(32), rel_tol=1e-12)
    assert mogni[-1] / sums[-1] > 17
    assert block_constant(0.1, 0.0) * xi2 < mogni_c_eps(0.1) * xi2 * math.sqrt(64)
    # the block constant from the proof's three per-block inputs |Phi| <= 2 sqrt(tau Xi), ||a||^2 <= tau/l^2,
    # ||d||^2 <= 4 Xi/l^2: |cos Phi - 1| ||a||^2 + 2 |sin Phi| ||a|| ||d|| + ||d||^2, exact at non-tiny tau
    t_, xi_, l_ = sp.symbols("tau Xi l", positive=True)
    phi_max, na2, nd2 = 2 * sp.sqrt(t_ * xi_), t_ / l_**2, 4 * xi_ / l_**2
    derived = sp.expand((phi_max**2 / 2) * na2 + 2 * phi_max * sp.sqrt(na2 * nd2) + nd2)
    assert sp.simplify(derived - (4 + 8 * t_ + 2 * t_**2) * xi_ / l_**2) == 0
    for tau_v in (0.5, 2.0):
        for eps_v in (0.1, 0.2):
            exact = float(derived.subs({t_: sp.nsimplify(tau_v), xi_: 1, l_: sp.nsimplify(eps_v)}))
            assert math.isclose(block_constant(eps_v, tau_v), exact, rel_tol=1e-14)
