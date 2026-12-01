"""Pytest witnesses for Audit 08 (T01 / C06): finite nonlinear-target truncation of the null-cone clock.

Every assertion is about a FIXED finite truncation (radial modes M, Fock levels K).  None of them is a
continuum statement; see PROOF.md for the separation of (a) finite-cutoff evidence and (b) open continuum
questions.
"""

from __future__ import annotations

import math

import numpy as np
import sympy as sp

from nonlinear_clock import (
    ChiralModel,
    bracket_vs_continuum,
    canonical_pair_bracket,
    clock_lambda_min,
    cross_bracket_first_order_fd,
    cross_bracket_ratio,
    flat_multimode_lambda_min,
    gaussian_xi_expectations,
    kappa_from_area,
    loglog_slope,
    mehler_weyl_symbol,
    normal_ordering_spectrum,
    pairwise_hardy_max,
    relative_squeezing,
    riccati_form_domain,
    single_mode_domain_closed_form,
    squeezed_pair_lambda_min,
    vacuum_in_form_domain,
    verify_target_space_symbolic,
    weyl_symbol_fock,
    weyl_symbol_of_exp_threshold,
    with_quadrature_error,
)

M_LIST = (8, 16, 32, 64)


def test_target_space_metric_curvature_and_symplectic_potential():
    """Eq. (4.21a) -> det 1 and g = diag(1, e^{2 z1}) (4.21b-c), curvature -1 (SL(2,R)/SO(2)); Eq. (3.42c) integrand
    = (1/2) g zdot dz; Eq. (D.43) x = v z identity; and the exact form's nonzero dz1 ^ dz2 cross coefficient."""
    res = verify_target_space_symbolic()
    assert res["det_q_is_1"] is True
    assert res["metric_4_21c"] is True
    assert res["gaussian_curvature"] == -1
    assert res["alpha_integrand_3_42c"] is True
    assert res["eq_D43_identity"] is True
    z1, zd2 = sp.symbols("z1 zd2", real=True)
    assert sp.simplify(res["exact_form_cross_coefficient"] - 2 * zd2 * sp.exp(2 * z1)) == 0


def test_truncated_chiral_bracket_vacua_and_shale_growth():
    """Signed: Pi = +Omega_0^{-1}, so alpha = p dq gives {q, p} = +1 (R^2 and the M = 2 model), the sign of
    Chandrasekaran (A.34)-(A.36) and Audit 16.  The truncated Poisson tensor reproduces the continuum
    -(1/2kappa) theta-kernel, = +1/(8 pi kappa) here, and the (A.36) kernel -(1/4kappa) sgn on mean-zero smearings
    (both orders, kappa = 1 and 0.7); L2 and H1 vacua are pure with a valid Darboux frame in which Omega_0 = dp ^ dq;
    their relative squeezing sum sinh^2 r grows with M (finite at each M: Shale-benign truncation, divergence signals
    continuum inequivalence).  Flipping Pi -> -Pi fails the signed assertions."""
    assert canonical_pair_bracket() == 1.0
    for kappa in (1.0, 0.7):
        # M = 2: Omega_0 = (16 kappa/3) dc1 ^ dc2 = dp ^ dq with q = c2, p = (16 kappa/3) c1 (T_12 = 8/3)
        assert abs(ChiralModel(2, kappa).t[0, 1] - 8 / 3) < 1e-14
        assert abs(16 * kappa / 3 * ChiralModel(2, kappa).pi[1, 0] - 1) < 1e-12
        br = bracket_vs_continuum(kappa=kappa)
        assert abs(br["exact"] * 8 * math.pi * kappa - 1) < 1e-12
        assert abs(br["exact_rev"] * 8 * math.pi * kappa + 1) < 1e-12
        assert abs(br["a36_kernel"] / br["exact"] - 1) < 1e-12
        assert abs(br["a36_kernel_rev"] / br["exact_rev"] - 1) < 1e-12
        for val, rev in zip(br["galerkin"], br["galerkin_rev"]):
            assert abs(val - br["exact"]) < 1e-10
            assert abs(rev - br["exact_rev"]) < 1e-10
    mod = ChiralModel(16, 1.0)
    for cov in (mod.cov, mod.vacuum_covariance("H1")):
        assert np.allclose(mod.symplectic_eigenvalues(cov), 0.5, atol=1e-9)
        s = mod.darboux_frame(cov)
        n = 8
        jmat = np.block([[np.zeros((n, n)), np.eye(n)], [-np.eye(n), np.zeros((n, n))]])
        assert np.allclose(s @ jmat @ s.T, mod.pi, atol=1e-9)
        assert np.allclose(s.T @ mod.omega0 @ s, -jmat, atol=1e-9)  # dp ^ dq: the frame's (q, p) are canonical
        assert np.allclose(s @ s.T, 2 * cov, atol=1e-9)
    sh = [relative_squeezing(m)["sum_sinh2"] for m in (8, 16, 32, 64)]
    assert all(np.isfinite(sh))
    assert all(b > a for a, b in zip(sh, sh[1:]))


def test_flat_vacuum_xi_growth_exponent_area_scaling_and_eps_independence():
    """Weyl-ordered flat <Xi(0.9)> grows like M^p with p in (1.75, 2) (stderr < 0.02), scales exactly as 1/s, has
    quadrature error bars < 1e-6 relative, and p is eps-independent to 0.03."""
    vals = []
    for m in M_LIST:
        r = with_quadrature_error(gaussian_xi_expectations, m_modes=m, s_area=100.0)
        assert r["flat"][1] < 1e-6 * r["flat"][0]
        vals.append(r["flat"][0])
    p, se = loglog_slope(M_LIST, vals)
    assert 1.75 < p < 2.0 and se < 0.02
    for m in (8, 32):
        a = gaussian_xi_expectations(m, 100.0)["flat"]
        b = gaussian_xi_expectations(m, 1000.0)["flat"]
        assert abs(a / b - 10.0) < 1e-8
    slopes = []
    for eps in (0.05, 0.1, 0.2):
        ys = [gaussian_xi_expectations(m, 100.0, eps=eps)["flat"] for m in (16, 32, 64, 128)]
        slopes.append(loglog_slope((16, 32, 64, 128), ys)[0])
    assert max(slopes) - min(slopes) < 0.03


def test_curved_target_factor_worsens_vacuum_growth():
    """With the e^{2 z1} factor of Eq. (4.21c)/(4.22), <e^{2 z1}> = e^{2<z1^2>} multiplies the UV growth: at s = 1000 the
    curved/flat ratio exceeds 1 and increases with M, <z1^2> grows with M, and the fitted exponent exceeds the flat one
    by > 1 (eps = 0.1); at s = 100 the curved expectation is > 10^25 already at M = 32.  The excess is cap-dominated and
    eps-specific (exponent 12.0 / 3.39 / 1.91 at eps = 0.05 / 0.1 / 0.2 vs flat ~1.8) but positive at every eps tested."""
    flat, curved, sig = [], [], []
    for m in M_LIST:
        g = gaussian_xi_expectations(m, 1000.0)
        flat.append(g["flat"])
        curved.append(g["curved"])
        sig.append(g["sigma2_mid"])
    ratios = [c / f for c, f in zip(curved, flat)]
    assert ratios[0] > 1 and all(b > a for a, b in zip(ratios, ratios[1:]))
    assert all(b > a for a, b in zip(sig, sig[1:]))
    pf, _ = loglog_slope(M_LIST, flat)
    pc, sc = loglog_slope(M_LIST, curved)
    assert pc > pf + 1.0 and sc < 0.5
    assert gaussian_xi_expectations(32, 100.0)["curved"] > 1e25
    # eps-specific magnitude (cap-dominated), but curvature still worsens the exponent at eps = 0.2
    ys = [gaussian_xi_expectations(m, 1000.0, eps=0.2) for m in M_LIST]
    pf2, _ = loglog_slope(M_LIST, [y["flat"] for y in ys])
    pc2, sc2 = loglog_slope(M_LIST, [y["curved"] for y in ys])
    assert pc2 > pf2 + 0.05 and sc2 < 0.05


def test_orderings_weyl_positive_normal_ordered_unbounded_below_weyl_exp_threshold():
    """Weyl-ordered flat Xi has lambda_min = (1/2) sum omega >= 0; vacuum normal ordering gives lambda_min < 0 that
    decreases strictly with M (|.| growth exponent > 1).  Q(e^{Xi}) exists only if every Williamson frequency < 2
    (Mehler: Weyl symbol of e^{-beta h} = sech(beta/2) e^{-tanh(beta/2) q^2}, checked in Fock space); omega_max * kappa
    is s-independent and the largest admissible M grows with s."""
    kap = kappa_from_area(100.0)
    rows = [normal_ordering_spectrum(m, kap) for m in M_LIST]
    assert all(r["weyl_lambda_min"] >= 0 for r in rows)
    neg = [r["normal_lambda_min"] for r in rows]
    assert all(x < 0 for x in neg) and all(b < a for a, b in zip(neg, neg[1:]))
    assert loglog_slope(M_LIST, [-x for x in neg])[0] > 1.0
    for beta, q0 in ((0.5, 0.7), (1.3, 1.1)):
        assert abs(weyl_symbol_fock(beta, q0) - mehler_weyl_symbol(beta, q0)) < 1e-9
    om100 = weyl_symbol_of_exp_threshold(16, kappa_from_area(100.0))["omega_max"]
    om400 = weyl_symbol_of_exp_threshold(16, kappa_from_area(400.0))["omega_max"]
    assert abs(om100 / om400 - 4.0) < 1e-8

    def mstar(s_area):
        ok = [m for m in range(2, 40, 2) if weyl_symbol_of_exp_threshold(m, kappa_from_area(s_area))["weyl_exp_defined"]]
        return max(ok) if ok else 0

    stars = [mstar(s) for s in (100.0, 200.0, 400.0, 800.0)]
    assert stars[0] == 0 and all(b > a for a, b in zip(stars[1:], stars[2:])) and stars[1] >= 2


def test_riccati_form_domain_matches_closed_form_and_single_xi_domain_cutoff():
    """The exact Gaussian (Riccati) normalizability test reproduces the 1-mode closed form w/2 < atanh(e^{-2|r|});
    at s = 1000 the L2 and H1 vacua lie in the form domain of each e^{Xi(v)} for M = 2, 4 but not for M = 8
    (finite-cutoff single-Xi domain loss; the paper concedes <Omega|u_*|Omega> may diverge, Sec. 5.1)."""
    for w, r in ((1.0, 0.3), (3.0, 0.3), (1.5, 0.1), (0.8, 0.6), (2.2, -0.05)):
        got = riccati_form_domain(np.diag([w, w]), np.array([[math.exp(2 * r)]]))["normalizable"]
        assert got == single_mode_domain_closed_form(w, r)
    kap = kappa_from_area(1000.0)
    for vac in ("L2", "H1"):
        for v in (0.5, 1.0):
            assert vacuum_in_form_domain(2, kap, v, vacuum=vac)["normalizable"] is True
            assert vacuum_in_form_domain(4, kap, v, vacuum=vac)["normalizable"] is True
            assert vacuum_in_form_domain(8, kap, v, vacuum=vac)["normalizable"] is False


def test_lambda_min_diagnostic_on_audit02_anchor_pairs():
    """K-converged lambda_min(U(Xi_*)) grows exponentially in Xi_* for a supercritical squeezed pair (Hardy number 4.29)
    and saturates for subcritical pairs (0.87, 0.089): the diagnostic used below separates the two regimes."""
    sup = [squeezed_pair_lambda_min(2.0, 0.5, 40, x) for x in (8.0, 12.0, 16.0)]
    sup80 = [squeezed_pair_lambda_min(2.0, 0.5, 80, x) for x in (8.0, 12.0, 16.0)]
    assert all(abs(a - b) < 1e-3 * b for a, b in zip(sup, sup80))
    assert math.log(sup[2] / sup[0]) / 8.0 > 0.3
    for w, r in ((1.0, 0.35), (0.5, 0.1)):
        sub = [squeezed_pair_lambda_min(w, r, 40, x) for x in (8.0, 16.0)]
        assert sub[1] / sub[0] < 1.06


def test_m2_flat_clock_hardy_threshold_and_lambda_min():
    """M = 2 flat model: Audit 02's pairwise Hardy number over the v-family exceeds 1 at s = 50 and is < 1 at s = 200;
    correspondingly Fock lambda_min(u_*(Xi_*)) grows with Xi_* at s = 50 for both K = 16 and 20 (and grows with K, as
    expected in a collapse regime) and saturates at s = 200 (change < 0.1% from Xi_* = 8 to 20 at K = 32)."""
    assert pairwise_hardy_max(kappa_from_area(50.0))["max_hardy_number"] > 1.0
    assert pairwise_hardy_max(kappa_from_area(200.0))["max_hardy_number"] < 1.0
    k50 = kappa_from_area(50.0)
    lo = [clock_lambda_min(k50, kk, 4.0, False) for kk in (16, 20)]
    hi = [clock_lambda_min(k50, kk, 12.0, False) for kk in (16, 20)]
    assert hi[0] / lo[0] > 5.0 and hi[1] / lo[1] > 5.0
    assert hi[1] > hi[0]
    k200 = kappa_from_area(200.0)
    a, b = clock_lambda_min(k200, 32, 8.0, False), clock_lambda_min(k200, 32, 20.0, False)
    assert b / a < 1.001


def test_m2_curved_clock_widens_collapse_window():
    """Same M = 2 model with the curved factor e^{2 z1} (Eq. 4.22): at s = 200, where the flat model saturates, the curved
    lambda_min rises by > 50% from Xi_* = 8 to 20, consistently for K = 20, 24 and for both P e^{2q} P and e^{2 P q P}
    (within 5%); at s = 1600 the curved model also saturates.  Controls: identity factor == flat; c-number factor
    saturates; 2x quadrature nodes < 3% change.  (Near-critical flat controls, s = 100/120, grow by only 10% / 2% with
    decelerating slope over the same Xi_* range; see PROOF.md.)"""
    k200 = kappa_from_area(200.0)
    ratios = []
    for kk in (20, 24):
        a = clock_lambda_min(k200, kk, 8.0, True)
        b = clock_lambda_min(k200, kk, 20.0, True)
        ratios.append(b / a)
    assert min(ratios) > 1.5
    bt = clock_lambda_min(k200, 24, 20.0, True, exp_mode="truncate")
    bc = clock_lambda_min(k200, 24, 20.0, True, exp_mode="compress")
    assert abs(bt - bc) < 0.05 * bc
    k1600 = kappa_from_area(1600.0)
    a, b = clock_lambda_min(k1600, 16, 8.0, True), clock_lambda_min(k1600, 16, 20.0, True)
    assert b / a < 1.001
    # controls: the curved code path with e^{2 z1} -> 1 reproduces the flat model; with the c-number e^{2<z1^2>}
    # it saturates (growth needs the operator content of e^{2 z1}); doubling quadrature changes lambda_min < 3%
    for xs in (8.0, 20.0):  # paths use different s-quadratures (16 vs 72 nodes): agreement limited to ~1e-8
        ident = clock_lambda_min(k200, 16, xs, True, exp_mode="identity")
        flat_ref = clock_lambda_min(k200, 16, xs, False)
        assert abs(ident - flat_ref) < 1e-6 * flat_ref
    c8, c20 = (clock_lambda_min(k200, 24, xs, True, exp_mode="cnumber") for xs in (8.0, 20.0))
    assert c20 / c8 < 1.02
    q20 = clock_lambda_min(k200, 24, 20.0, True, s_nodes=32, v_nodes=16)
    assert abs(q20 - bc) < 0.03 * bc


def test_dropped_nonlinear_cross_bracket_is_order_one():
    """The exact Omega = iota^* dTheta has a field-dependent {z1, z2} bracket that the linearized (Fock) quantization drops.
    Its exact vacuum standard deviation relative to the flat {z1, z1} bracket is > 0.5 for s = 100 and 1000 at every
    M in 8..128 (quadrature error < 1e-10) and scales as s^{-1/2}: the linearization is not self-consistent in the
    collapse window.  The ratio is invariant under Pi -> -Pi; the signed first-order functional (delta Pi =
    -Pi_0 Omega_1 Pi_0) is checked against a central difference of the exact inverse +Omega^{-1}."""
    for m in (8, 16, 32, 64, 128):
        a = cross_bracket_ratio(m, 100.0)
        b = cross_bracket_ratio(m, 1000.0)
        b2 = cross_bracket_ratio(m, 1000.0, nodes=2 * (4 * m + 64))
        assert a["ratio"] > 0.5 and b["ratio"] > 0.5
        assert abs(b["ratio"] - b2["ratio"]) < 1e-10
        assert abs(a["ratio"] / b["ratio"] - math.sqrt(10.0)) < 1e-6
    for m in (8, 16):
        c2 = np.cos(np.arange(1, m + 1))  # fixed deterministic c^2 (c^1 = 0)
        fd = cross_bracket_first_order_fd(m, 100.0, c2)
        assert abs(fd) > 0.1 and abs(cross_bracket_ratio(m, 100.0)["lvec"] @ c2 / fd - 1) < 1e-6


def test_flat_onset_moves_up_with_radial_cutoff_m4_vs_m2():
    """Single-polarization flat clock: at s = 150 the M = 2 model saturates (lambda_min change < 0.1% over Xi_* = 8..16,
    K = 40) while the M = 4 model (two oscillators) still grows by > 3x over Xi_* = 4..16 for K = 14 and 18 (within 10%):
    the finite-cutoff onset in corner area rises with M (evidence for M in {2, 4} only)."""
    k150 = kappa_from_area(150.0)
    a2, b2 = flat_multimode_lambda_min(k150, 2, 40, 8.0), flat_multimode_lambda_min(k150, 2, 40, 16.0)
    assert b2 / a2 < 1.001
    grow = []
    for kk in (14, 18):
        lo, hi = flat_multimode_lambda_min(k150, 4, kk, 4.0), flat_multimode_lambda_min(k150, 4, kk, 16.0)
        grow.append(hi / lo)
    assert min(grow) > 3.0
    assert abs(grow[0] - grow[1]) < 0.1 * grow[1]
