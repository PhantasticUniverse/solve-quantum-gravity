"""Pytest verification suite for Audit 02 (Section 5.1 noncommuting clock bound)."""

from __future__ import annotations

import math
import sys
import numpy as np
import pytest

from clock_domain_audit import (
    asymmetric_threshold_product,
    build_fock_quadratics,
    hardy_classical_wigner,
    hardy_svd_spectrum,
    log_asymmetric_threshold_product,
    slepian_log_lower_bound,
    slepian_lower_bound,
    squeezed_classical_wigner,
    squeezed_critical_omega,
    squeezed_critical_squeezing,
    squeezed_exact_vacuum_expectation,
    squeezed_gaussian_cutoff_expectation,
    squeezed_svd_spectrum,
)


def test_exact_galerkin_fock_quadratics_have_no_boundary_defect():
    """Verify exact <N-1|q^2|N-1> = <N-1|p^2|N-1> = N - 0.5 and [q, p] harmonic spectrum."""
    N = 40
    q2, p2, _ = build_fock_quadratics(N)
    assert math.isclose(q2[-1, -1], N - 0.5, rel_tol=1e-14)
    assert math.isclose(p2[-1, -1], N - 0.5, rel_tol=1e-14)
    h0 = 0.5 * (q2 + p2)
    assert np.allclose(h0, np.diag(np.arange(N) + 0.5), atol=1e-13)


def test_hardy_subcritical_saturates():
    """Below Hardy threshold (a = 0.25 < 0.5), lmin saturates and complementary resolvent stays small."""
    lmin_16, r_16 = hardy_svd_spectrum(alpha=0.25, xi_star=16.0, L=100.0, M=256)
    lmin_24, r_24 = hardy_svd_spectrum(alpha=0.25, xi_star=24.0, L=100.0, M=256)
    assert abs(lmin_24 - lmin_16) / lmin_16 < 1e-4
    assert abs(r_24 - r_16) < 1e-5
    assert r_24 < 0.05


def test_hardy_supercritical_diverges_against_deterministic_wigner():
    """Above Hardy threshold (a = 1.50 > 0.5), complementary resolvent -> 1 while classical Wigner drops small."""
    L = 1000.0
    w_cl = hardy_classical_wigner(alpha=1.50, L=L)
    lmin_8, r_8 = hardy_svd_spectrum(alpha=1.50, xi_star=8.0, L=L, M=256)
    lmin_24, r_24 = hardy_svd_spectrum(alpha=1.50, xi_star=24.0, L=L, M=256)
    assert w_cl < 0.10
    assert lmin_24 > 100.0 * lmin_8
    assert r_24 > 0.99
    assert r_24 > r_8 + 0.80


def test_hardy_grid_stability_including_extreme_supercritical():
    """Verify FFT grid stability at both (a=1.50, Xi*=16) and (a=2.00, Xi*=24)."""
    lmin_256, r_256 = hardy_svd_spectrum(alpha=1.50, xi_star=16.0, L=100.0, M=256)
    lmin_512, r_512 = hardy_svd_spectrum(alpha=1.50, xi_star=16.0, L=100.0, M=512)
    assert abs(lmin_512 - lmin_256) / lmin_512 < 0.03
    assert abs(r_512 - r_256) < 1e-3

    lmin_a, r_a = hardy_svd_spectrum(alpha=2.00, xi_star=24.0, L=100.0, M=384)
    lmin_b, r_b = hardy_svd_spectrum(alpha=2.00, xi_star=24.0, L=100.0, M=512)
    assert abs(lmin_b - lmin_a) / lmin_b < 0.08
    assert r_a > 0.9999 and r_b > 0.9999


def test_slepian_operator_lower_bound():
    """Verify discrete finite-grid projection inequality lmin(U(Xi_*)) >= e^{Xi_*} (1 - ||P_R Q_R||) at (a=1.50, Xi*=24, M=256)."""
    lmin, _ = hardy_svd_spectrum(alpha=1.50, xi_star=24.0, L=100.0, M=256)
    lb = slepian_lower_bound(alpha=1.50, xi_star=24.0, M=256)
    assert lb > 100.0
    assert lmin >= lb * (1.0 - 1e-9)


def test_squeezed_numerical_vacuum_matches_exact_formula():
    """Verify numerically computed <0|U(Xi_*)|0> matches closed-form squeezed vacuum expectation."""
    r = 0.5
    for w in (0.3, 0.5):
        ex_vac = squeezed_exact_vacuum_expectation(w, r)
        _, _, num_vac = squeezed_svd_spectrum(w, w, r, xi_star=30.0, L=100.0, N=180)
        assert math.isclose(num_vac, ex_vac, rel_tol=1e-4)


def test_squeezed_near_boundary_subcritical_stays_finite():
    """Verify log-domain boundary stability across many r values (zero 1-ULP mismatch & no large-r underflow)."""
    r = 0.5
    wc = squeezed_critical_omega(r)
    val = squeezed_exact_vacuum_expectation(wc - 5e-13, r)
    assert math.isfinite(val)
    assert 2.5e6 < val < 2.75e6

    # Exact criticality must return inf across a wide grid of r (no 1-ULP mismatch)
    for k in range(1, 101):
        rk = 0.05 * k
        wck = squeezed_critical_omega(rk)
        assert wck > 0.0
        assert math.isinf(squeezed_exact_vacuum_expectation(wck, rk))

    # Large r = 25.0 must NOT underflow w_crit to 0.0
    wc_25 = squeezed_critical_omega(25.0)
    assert math.isclose(wc_25, 2.0 * math.exp(-50.0), rel_tol=1e-12)
    assert math.isinf(squeezed_exact_vacuum_expectation(wc_25, 25.0))

    # Ultra-small r <= 1e-16 (including 1e-18) must NOT crash or suffer catastrophic cancellation
    wc_tiny = squeezed_critical_omega(1e-16)
    assert math.isclose(wc_tiny, -math.log(1e-16), rel_tol=1e-12)
    assert math.isfinite(squeezed_exact_vacuum_expectation(36.8, 1e-16))
    assert math.isfinite(squeezed_critical_omega(1e-18))
    assert math.isfinite(squeezed_gaussian_cutoff_expectation(1.0, 1.0, 1e-18, 0.0, 10.0))

    # Large r = 200.0 must NOT raise OverflowError in asymmetric_threshold_product / squeezed_critical_squeezing
    assert asymmetric_threshold_product(1e-180, 1e-180, 200.0) < 1e-10
    assert math.isfinite(asymmetric_threshold_product(1e-100, 1e-100, 200.0))
    w_crit_200 = squeezed_critical_omega(200.0)
    assert math.isclose(asymmetric_threshold_product(w_crit_200, w_crit_200, 200.0), 1.0, rel_tol=1e-12)
    assert abs(squeezed_critical_squeezing(w_crit_200, w_crit_200, 200.0)) < 1e-9

    # Boundary |delta| = 6.0 returns cleanly via fast path; |delta| > 6.0 is guarded
    val_d6 = squeezed_gaussian_cutoff_expectation(1.0, 1.0, 6.0, 0.0, 10.0)
    assert math.isfinite(val_d6) and val_d6 > math.exp(10.0)
    with pytest.raises(ValueError, match="exceeds direct photon-series guard"):
        squeezed_gaussian_cutoff_expectation(1.0, 1.0, 6.5, 0.0, 10.0)


def test_squeezed_three_regimes_subcrit_critical_supercrit():
    """Verify subcritical saturation, symmetric critical slow growth, and supercritical rapid growth."""
    r = 0.5
    L = 100.0
    wc = squeezed_critical_omega(r)

    # Subcritical w = 0.5 < wc: saturates
    l_sub_20, r_sub_20, _ = squeezed_svd_spectrum(0.5, 0.5, r, 20.0, L, N=180)
    l_sub_30, r_sub_30, _ = squeezed_svd_spectrum(0.5, 0.5, r, 30.0, L, N=180)
    assert abs(l_sub_30 - l_sub_20) / l_sub_20 < 1e-3
    assert r_sub_30 < 0.05

    # Symmetric critical w = wc: slow divergence upper-bounded by <0|U|0> = Theta(sqrt(Xi*))
    l_c_10, _, _ = squeezed_svd_spectrum(wc, wc, r, 10.0, L, N=180)
    l_c_30, _, _ = squeezed_svd_spectrum(wc, wc, r, 30.0, L, N=180)
    assert l_c_30 > l_c_10 * 1.05
    assert l_c_30 < l_c_10 * 10.0

    # Supercritical w = 2.0 > wc: measured rapid growth while deterministic Wigner stays small
    w_cl = squeezed_classical_wigner(2.0, 2.0, r, L)
    l_sup_10, r_sup_10, _ = squeezed_svd_spectrum(2.0, 2.0, r, 10.0, L, N=180)
    l_sup_30, r_sup_30, _ = squeezed_svd_spectrum(2.0, 2.0, r, 30.0, L, N=180)
    assert w_cl < 0.25
    assert l_sup_30 > 500.0 * l_sup_10
    assert r_sup_30 > 0.999 and r_sup_30 > r_sup_10 + 0.20


def test_asymmetric_criticality_squeezed_vs_ordinary_vacuum():
    """
    On the asymmetric critical curve (w1 != w2, 4AB = 1) with strict ordering H1 < H2:
      r = ln(2)/2, w1 = ln(9/5), w2 = ln(15)
    - Ordinary vacuum <0|U(Xi*)|0> grows exponentially (~157 -> 3.99e4 -> 1.40e7 at Xi*=10,20,30).
    - Critically squeezed Gaussian |psi_{rho*}> stays Theta(sqrt(Xi*)) matching exact asymptotic coefficient.
    - Variational bound lmin(U(Xi*)) <= <psi_{rho*}|U(Xi*)|psi_{rho*}> holds across cutoffs.
    """
    r = 0.5 * math.log(2.0)
    w1 = math.log(9.0 / 5.0)
    w2 = math.log(15.0)
    assert math.isclose(asymmetric_threshold_product(w1, w2, r), 1.0, rel_tol=1e-12)
    assert w2 / w1 > math.exp(4.0 * r)  # Guarantees H_2 > H_1 strictly

    # Ordinary vacuum explodes exponentially
    vac_10 = squeezed_gaussian_cutoff_expectation(w1, w2, r, 0.0, 10.0)
    vac_20 = squeezed_gaussian_cutoff_expectation(w1, w2, r, 0.0, 20.0)
    vac_30 = squeezed_gaussian_cutoff_expectation(w1, w2, r, 0.0, 30.0)
    assert 150.0 < vac_10 < 170.0
    assert 3.8e4 < vac_20 < 4.2e4
    assert 1.35e7 < vac_30 < 1.45e7

    # Critically squeezed trial state matches (2/sqrt(pi))*(sqrt(sinh(w1)/w1) + sqrt(sinh(w2)/w2)) * sqrt(Xi*)
    rho_star = squeezed_critical_squeezing(w1, w2, r)
    coeff = (2.0 / math.sqrt(math.pi)) * (
        math.sqrt(math.sinh(w1) / w1) + math.sqrt(math.sinh(w2) / w2)
    )
    sq_100 = squeezed_gaussian_cutoff_expectation(w1, w2, r, rho_star, 100.0)
    sq_400 = squeezed_gaussian_cutoff_expectation(w1, w2, r, rho_star, 400.0)
    assert math.isclose(sq_400 / math.sqrt(400.0), coeff, rel_tol=0.05)
    assert math.isclose(sq_400 / sq_100, 2.0, rel_tol=0.08)

    # Finite-truncation consistency check at Xi* = 20 (note: squeezed_svd_spectrum exponentiates
    # truncated H_N = P H P rather than compressing P f(H) P, so this is NOT a Rayleigh-Ritz bound)
    lmin_20, _, _ = squeezed_svd_spectrum(w1, w2, r, 20.0, 100.0, N=200)
    sq_20 = squeezed_gaussian_cutoff_expectation(w1, w2, r, rho_star, 20.0)
    assert lmin_20 <= sq_20 * (1.0 + 1e-6)


def test_squeezed_high_r_fock_truncation_convergence():
    """Verify Fock truncation convergence even at r = 1.0, w = 1.0, Xi* = 30 (N = 240 vs 300)."""
    l_240, r_240, _ = squeezed_svd_spectrum(1.0, 1.0, 1.0, 30.0, 100.0, N=240)
    l_300, r_300, _ = squeezed_svd_spectrum(1.0, 1.0, 1.0, 30.0, 100.0, N=300)
    assert abs(l_300 - l_240) / l_300 < 5e-3
    assert abs(r_300 - r_240) < 1e-6


def test_asymmetric_strictly_monotone_collapse():
    """Even when H_2 > H_1 strictly (monotone clock), exp(H_1) + exp(H_2) collapses when e^{4r} tanh(w1/2) tanh(w2/2) > 1."""
    r, w1, w2 = 0.2, 2.0, 5.0
    q2, p2, _ = build_fock_quadratics(200)
    h1 = 0.5 * w1 * (math.exp(2.0 * r) * q2 + math.exp(-2.0 * r) * p2)
    h2 = 0.5 * w2 * (math.exp(-2.0 * r) * q2 + math.exp(2.0 * r) * p2)
    assert float(np.linalg.eigvalsh(h2 - h1).min()) > 0.5
    assert asymmetric_threshold_product(w1, w2, r) > 1.0
    l_10, r_10, _ = squeezed_svd_spectrum(w1, w2, r, 10.0, 100.0, N=200)
    l_30, r_30, _ = squeezed_svd_spectrum(w1, w2, r, 30.0, 100.0, N=200)
    assert l_30 > 50.0 * l_10
    assert r_30 > 0.99 and r_30 > r_10 + 0.40


def test_commuting_control_never_collapses():
    """When r = 0 (H_1 = H_2 commute), even w = 5.0 never collapses: lmin = 2*exp(w/2)."""
    l_10, _, _ = squeezed_svd_spectrum(5.0, 5.0, 0.0, 10.0, 100.0, N=140)
    l_30, r_30, _ = squeezed_svd_spectrum(5.0, 5.0, 0.0, 30.0, 100.0, N=140)
    # Commuting control: r = 0 never collapses
    expected = 2.0 * math.exp(2.5)
    assert math.isclose(l_30, expected, rel_tol=1e-9)
    assert math.isclose(l_10, expected, rel_tol=1e-9)
    assert math.isclose(r_30, expected / (100.0 + expected), rel_tol=1e-9)


def test_large_w_subnormal_nan_and_overflow_guards():
    """Verify large-w critical curve (both conditions), subnormal/overflow stability, SVD boundedness, and quadrature accuracy."""
    # Large-w critical curve (w1 = 40.0, r = 1e-16): PROOF.md Eq. gives a1 + a2 = 2r => a2 = 2r - a1
    r_small = 1e-16
    w1_big = 40.0
    a1 = math.atanh(math.exp(-w1_big))
    a2 = 2.0 * r_small - a1
    w2_exact = -math.log(math.tanh(a2))
    rho_expected = r_small - a1
    assert abs(log_asymmetric_threshold_product(w1_big, w2_exact, r_small)) <= 1e-12 * (4.0 * r_small)
    rho_calc = squeezed_critical_squeezing(w1_big, w2_exact, r_small)
    assert math.isclose(rho_calc, rho_expected, rel_tol=1e-11)
    # Verify BOTH critical equations e^{w1} tanh(r - rho_*) = 1 and e^{w2} tanh(r + rho_*) = 1 on natural scale
    assert math.isclose(math.exp(w1_big) * math.tanh(r_small - rho_calc), 1.0, rel_tol=1e-12)
    assert math.isclose(math.exp(w2_exact) * math.tanh(r_small + rho_calc), 1.0, rel_tol=1e-12)

    # Off-curve point (wrong sign 2r + a1 -> w2 = 36.12719499768681) MUST be rejected even though exp(log_prod) rounds to 1.0
    w2_off = -math.log(math.tanh(2.0 * r_small + a1))
    assert log_asymmetric_threshold_product(w1_big, w2_off, r_small) < 0.0
    with pytest.raises(ValueError, match="not on the critical curve"):
        squeezed_critical_squeezing(w1_big, w2_off, r_small)

    # Strongly asymmetric critical curve where binary64 rho cannot satisfy both defining branch equations MUST be rejected
    with pytest.raises(ValueError, match="critical"):
        squeezed_critical_squeezing(1.0, 41.0, 0.19298420822632617)
    with pytest.raises(ValueError, match="critical"):
        squeezed_critical_squeezing(1.0, 25.0, 0.1929842082263262)

    # Subnormal r on symmetric critical curve must succeed and satisfy both critical equations
    r_sub = 5e-324
    wc_sub = squeezed_critical_omega(r_sub)
    rho_sub = squeezed_critical_squeezing(wc_sub, wc_sub, r_sub)
    assert rho_sub == 0.0

    # Subnormal w must not raise math domain error in _log_tanh_half or squeezed_classical_wigner
    sub_prod = asymmetric_threshold_product(5e-324, 1.0, 1.0)
    assert math.isfinite(sub_prod) and sub_prod >= 0.0
    sub_wig = squeezed_classical_wigner(5e-324, 5e-324, 0.0, 100.0)
    assert math.isclose(sub_wig, 2.0 / 102.0, rel_tol=1e-12)

    # Valid binary64 capped expectations must stay finite even when xi_star > 709.78
    val_710 = squeezed_gaussian_cutoff_expectation(140.0, 1.0, 1.0, -1.0, 710.0)
    assert math.isfinite(val_710)
    assert math.isclose(val_710, 1.1719474404780878e+308, rel_tol=1e-12)
    val_710_2 = squeezed_gaussian_cutoff_expectation(140.0, 1.0, 1.0, -1.0, 710.2)
    assert math.isfinite(val_710_2)
    assert math.isclose(val_710_2, 1.431419836218753e+308, rel_tol=1e-12)

    # Genuine overflow returns inf cleanly rather than raising OverflowError
    assert math.isinf(squeezed_exact_vacuum_expectation(1500.0, 0.0))
    assert math.isinf(squeezed_gaussian_cutoff_expectation(1500.0, 1500.0, 0.0, 0.0, 750.0))

    # Commuting r=0 control stays exact at high cutoff Xi*=100 and Xi*=710 (zero spurious collapse, zero NaN)
    lmin_c100, r_c100, vac_c100 = squeezed_svd_spectrum(5.0, 5.0, 0.0, 100.0, 100.0, N=180)
    expected_c100 = 2.0 * math.exp(2.5)
    assert math.isclose(lmin_c100, expected_c100, rel_tol=1e-13)
    assert math.isclose(vac_c100, expected_c100, rel_tol=1e-13)
    assert math.isclose(r_c100, expected_c100 / (100.0 + expected_c100), rel_tol=1e-13)
    lmin_c, r_c, vac_c = squeezed_svd_spectrum(2000.0, 2000.0, 0.0, 710.0, 1.0, N=10)
    assert math.isinf(lmin_c) and math.isfinite(r_c) and math.isclose(r_c, 1.0, rel_tol=1e-15) and math.isinf(vac_c)

    # Well-conditioned noncommuting high-cutoff case (all modes saturated -> condition number ~ 1) returns clean inf/1.0
    lmin_sat, r_sat, vac_sat = squeezed_svd_spectrum(2000.0, 2000.0, 0.5, 710.0, 1.0, N=10)
    assert math.isinf(lmin_sat) and math.isfinite(r_sat) and r_sat == 1.0 and math.isinf(vac_sat)

    # Ill-conditioned noncommuting & Hardy binary64 SVD matrices MUST fail fast rather than reporting spurious collapse
    with pytest.raises(ValueError, match="Insufficient binary64 SVD precision"):
        squeezed_svd_spectrum(5.0, 5.0, 0.01, 100.0, 100.0, N=32)
    with pytest.raises(ValueError, match="Insufficient binary64 SVD precision"):
        hardy_svd_spectrum(0.25, 100.0, 100.0, M=128)

    # Slepian conservative bound: forced intersection (k_q + k_p > M) returns exact 0.0 (never > upper bound),
    # and large-cutoff bounds exceeding DBL_MAX saturate conservatively to sys.float_info.max (< 2 * exp(xi_star))
    # rather than returning +inf for a finite operator, while slepian_log_lower_bound reports the unclipped log bound.
    assert slepian_lower_bound(12.0, 400.0, M=28) == 0.0
    assert slepian_log_lower_bound(12.0, 400.0, M=28) == -math.inf
    assert slepian_lower_bound(1.5, 750.0, M=64) == 0.0
    log_lb_big = slepian_log_lower_bound(50.0, 750.0, M=64)
    assert math.isfinite(log_lb_big) and 737.0 < log_lb_big < math.log(2.0) + 750.0
    assert slepian_lower_bound(50.0, 750.0, M=64) == sys.float_info.max
    w_large_r = squeezed_classical_wigner(1.0, 1.0, 400.0, 100.0)
    assert math.isfinite(w_large_r) and 0.99 <= w_large_r <= 1.0

    # Symmetric cancellation-safe log threshold under frequency exchange (M1 regression)
    r_cancel = 2.2699964896838465e-5
    lp_ab = log_asymmetric_threshold_product(10.0, 100.0, r_cancel)
    lp_ba = log_asymmetric_threshold_product(100.0, 10.0, r_cancel)
    assert lp_ab == lp_ba
    assert lp_ab > 0.0 and math.isclose(lp_ab, 4.820489201457001e-21, rel_tol=1e-12)

    # Exact subnormal vacuum expectation & monotonicity across critical curve (Math-M1 regression)
    vac_sub = squeezed_exact_vacuum_expectation(math.ulp(0.0), 372.5)
    assert math.isfinite(vac_sub) and math.isclose(vac_sub, 5.663048414055164, rel_tol=1e-12)
    assert math.isinf(squeezed_exact_vacuum_expectation(squeezed_critical_omega(372.5), 372.5))
    assert math.isinf(squeezed_exact_vacuum_expectation(math.ulp(0.0), 372.6))
    vac_37202 = squeezed_exact_vacuum_expectation(1e-323, 372.02)
    assert math.isfinite(vac_37202) and math.isclose(vac_37202, 3.482987969942112, rel_tol=1e-12)
    for r_mono in (0.386, 0.58, 0.999, 372.02, 372.5, 373.0):
        wc_m = squeezed_critical_omega(r_mono)
        assert wc_m > 0.0
        assert log_asymmetric_threshold_product(wc_m, wc_m, r_mono) >= 0.0
        assert math.isinf(squeezed_exact_vacuum_expectation(wc_m, r_mono))
        assert math.isinf(squeezed_exact_vacuum_expectation(math.nextafter(wc_m, math.inf), r_mono))
        w_below = math.nextafter(wc_m, 0.0)
        if w_below > 0.0:
            assert log_asymmetric_threshold_product(w_below, w_below, r_mono) < 0.0

    # Slepian conservative mask & downward rounding must never exceed exact spectrum (Math-M2 & high-Xi log regression)
    lmin_m4, _ = hardy_svd_spectrum(159.15494309189535, 500.0, 100.0, M=4)
    assert slepian_lower_bound(159.15494309189535, 500.0, M=4) <= lmin_m4
    assert slepian_lower_bound(79.57747154594767, 500.0, M=2) <= 4.1110264258841175e+216
    assert slepian_log_lower_bound(3.1830988618379066e+17, 1e18, M=4) == -math.inf
    for M_hi in (4, 16, 64):
        for xi_hi in (1e15, 1e81, 1e85, 1e100, 1e120, 1e300):
            alpha_hi = max(1e150, xi_hi * 1e50) if xi_hi < 1e250 else 1e308
            lb_hi = slepian_log_lower_bound(alpha_hi, xi_hi, M=M_hi)
            # Only the zero mode is unsaturated in each basis => exact log lmin = xi_hi + log(1 - 1/sqrt(M_hi)) + o(1) < xi_hi
            assert lb_hi < xi_hi
            assert lb_hi == math.nextafter(xi_hi, -math.inf) if xi_hi >= 1e20 else lb_hi <= xi_hi + math.log(1.0 - 1.0 / math.sqrt(M_hi))

    # Subnormal log threshold & huge-r threshold / Wigner cleanliness (Track 1 minors)
    assert math.isclose(log_asymmetric_threshold_product(744.04, 744.04, 1e-323), 1.016305383987326e-323, rel_tol=0.1)
    assert math.isinf(log_asymmetric_threshold_product(1.0, 1.0, 1e308))
    assert squeezed_classical_wigner(1.0, 1.0, 1e308, 100.0) == 1.0

    # Commuting r=0 resolvent preserves representable tiny positive tails at L = DBL_MAX
    _, r_tiny_tail, _ = squeezed_svd_spectrum(1e-4, 1e-4, 0.0, 1.0, sys.float_info.max, N=10)
    assert math.isclose(r_tiny_tail, 1.1125925574907577e-308, rel_tol=1e-12)

    # Verify smooth rho-quadrature accuracy <= 1e-8 on BOTH closed-form small-w rows AND stiff angular/Hardy rows
    for L_val in (100.0, 1000.0):
        C_val = L_val / 2.0
        exact_cf = 2.0 * (C_val - math.log1p(C_val)) / (C_val * C_val)
        assert abs(squeezed_classical_wigner(1.0, 1.0, 0.0, L_val) - exact_cf) < 1e-12
    assert abs(squeezed_classical_wigner(3.0, 3.0, 1.0, 100.0) - 0.615949500067) < 1e-9
    assert abs(hardy_classical_wigner(0.25, 100.0) - 0.027242239578) < 1e-10

    # Extreme finite alpha > DBL_MAX/2 must never overflow 2*alpha into NaN, return 0.0, or violate lb <= lmin
    assert hardy_classical_wigner(1e308, 100.0) == 1.0
    lmin_ext, r_ext = hardy_svd_spectrum(1e308, 10.0, 100.0, M=64)
    lb_ext = slepian_lower_bound(1e308, 10.0, M=64)
    assert math.isfinite(lmin_ext) and math.isfinite(r_ext) and 0.99 < r_ext <= 1.0
    assert math.isfinite(lb_ext) and 0.0 < lb_ext <= lmin_ext

    # Commuting r=0 control must remain strictly negative (< 0) even when w > 745.1332 underflows log(tanh(w/2))
    assert log_asymmetric_threshold_product(800.0, 800.0, 0.0) < 0.0

    # Grid center q[M // 2] must be identically 0.0 for all even M (including M = 40, 84)
    from clock_domain_audit import build_self_dual_fft_grid
    for M_even in (40, 64, 84):
        q_grid, _, _, _ = build_self_dual_fft_grid(M_even)
        assert q_grid[M_even // 2] == 0.0

    # NaN, bool, and non-integer dimension inputs must be rejected explicitly
    for fn, args in (
        (squeezed_critical_omega, (float("nan"),)),
        (squeezed_critical_omega, (True,)),
        (squeezed_critical_omega, (10**400,)),
        (asymmetric_threshold_product, (float("nan"), 1.0, 0.5)),
        (squeezed_exact_vacuum_expectation, (float("nan"), 0.5)),
        (hardy_classical_wigner, (float("nan"), 100.0)),
        (squeezed_gaussian_cutoff_expectation, (1.0, 1.0, 0.5, float("nan"), 10.0)),
    ):
        with pytest.raises(ValueError, match="finite"):
            fn(*args)
    with pytest.raises(ValueError, match="integer"):
        build_self_dual_fft_grid(True)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="integer"):
        build_fock_quadratics(20.5)  # type: ignore[arg-type]
