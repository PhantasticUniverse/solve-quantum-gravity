"""Pytest verification suite for Audit 02 (Section 5.1 noncommuting clock bound)."""

from __future__ import annotations

import math
import pytest

from clock_domain_audit import (
    hardy_classical_wigner,
    hardy_svd_spectrum,
    slepian_lower_bound,
    squeezed_classical_wigner,
    squeezed_critical_omega,
    squeezed_exact_vacuum_expectation,
    squeezed_svd_spectrum,
)


def test_hardy_subcritical_saturates_and_matches_wigner_order_of_magnitude():
    """Below Hardy threshold (a = 0.25 < 0.5), lmin saturates and resolvent stays small."""
    lmin_16, r_16 = hardy_svd_spectrum(alpha=0.25, xi_star=16.0, L=100.0, M=192)
    lmin_24, r_24 = hardy_svd_spectrum(alpha=0.25, xi_star=24.0, L=100.0, M=192)
    assert abs(lmin_24 - lmin_16) / lmin_16 < 1e-4
    assert abs(r_24 - r_16) < 1e-5
    assert r_24 < 0.05


def test_hardy_supercritical_diverges_against_classical_wigner():
    """Above Hardy threshold (a = 1.50 > 0.5), quantum resolvent -> 1 while classical Wigner drops small."""
    L = 1000.0
    w_cl = hardy_classical_wigner(alpha=1.50, L=L, n_samples=100_000, seed=7)
    lmin_8, r_8 = hardy_svd_spectrum(alpha=1.50, xi_star=8.0, L=L, M=192)
    lmin_24, r_24 = hardy_svd_spectrum(alpha=1.50, xi_star=24.0, L=L, M=192)
    assert w_cl < 0.10
    assert lmin_24 > 100.0 * lmin_8
    assert r_24 > 0.99
    assert r_24 > r_8 + 0.80


def test_hardy_grid_convergence():
    """Verify FFT grid stability across M = 128, 256, 512 (non-smooth min-cutoff kink gives ~O(dx) jitter)."""
    lmin_128, r_128 = hardy_svd_spectrum(alpha=1.50, xi_star=16.0, L=100.0, M=128)
    lmin_256, r_256 = hardy_svd_spectrum(alpha=1.50, xi_star=16.0, L=100.0, M=256)
    lmin_512, r_512 = hardy_svd_spectrum(alpha=1.50, xi_star=16.0, L=100.0, M=512)
    assert abs(lmin_256 - lmin_128) / lmin_512 < 0.03
    assert abs(lmin_512 - lmin_256) / lmin_512 < 0.03
    assert abs(r_256 - r_128) < 1e-3
    assert abs(r_512 - r_256) < 1e-3


def test_slepian_operator_lower_bound():
    """Verify exact operator inequality lmin(U(Xi_*)) >= e^{Xi_*} (1 - ||P_R Q_R||)."""
    lmin, _ = hardy_svd_spectrum(alpha=1.50, xi_star=24.0, L=100.0, M=192)
    lb = slepian_lower_bound(alpha=1.50, xi_star=24.0, M=192)
    assert lb > 100.0
    assert lmin >= lb * (1.0 - 1e-9)


def test_squeezed_threshold_identity():
    """Verify algebraic identity: w_crit = ln(coth r) iff tanh(w_crit/2) * e^{2r} = 1."""
    for r in (0.2, 0.5, 1.0, 1.7):
        wc = squeezed_critical_omega(r)
        assert math.isclose(math.tanh(0.5 * wc) * math.exp(2.0 * r), 1.0, rel_tol=1e-12)
        assert math.isclose(math.exp(wc) * math.tanh(r), 1.0, rel_tol=1e-12)


def test_squeezed_subcritical_vs_supercritical_phase_transition():
    """Verify sharp transition across w_crit(r = 0.5) = ln(coth 0.5) ~= 0.77194."""
    r = 0.5
    L = 100.0
    # Subcritical w = 0.5 < 0.77194: bounded by exact vacuum expectation <0|U|0>
    ex_vac = squeezed_exact_vacuum_expectation(0.5, r)
    lmin_sub_20, r_sub_20 = squeezed_svd_spectrum(0.5, r, 20.0, L, N=140)
    lmin_sub_30, r_sub_30 = squeezed_svd_spectrum(0.5, r, 30.0, L, N=140)
    assert lmin_sub_30 <= ex_vac * (1.0 + 1e-9)
    assert abs(lmin_sub_30 - lmin_sub_20) / lmin_sub_20 < 1e-3
    assert r_sub_30 < 0.05

    # Supercritical w = 2.0 > 0.77194: lmin explodes, resolvent -> 1, while classical Wigner stays tiny
    w_cl = squeezed_classical_wigner(2.0, r, L, n_samples=100_000, seed=11)
    lmin_sup_10, r_sup_10 = squeezed_svd_spectrum(2.0, r, 10.0, L, N=140)
    lmin_sup_30, r_sup_30 = squeezed_svd_spectrum(2.0, r, 30.0, L, N=140)
    assert w_cl < 0.25
    assert lmin_sup_30 > 500.0 * lmin_sup_10
    assert r_sup_30 > 0.999
    assert r_sup_30 > r_sup_10 + 0.20


def test_squeezed_fock_truncation_convergence():
    """Confirm supercritical collapse is not a Fock truncation artifact (N=120 vs N=160)."""
    lmin_120, r_120 = squeezed_svd_spectrum(2.0, 0.5, 20.0, 100.0, N=120)
    lmin_160, r_160 = squeezed_svd_spectrum(2.0, 0.5, 20.0, 100.0, N=160)
    assert abs(lmin_160 - lmin_120) / lmin_160 < 5e-3
    assert abs(r_160 - r_120) < 1e-4


def test_commuting_control_never_collapses():
    """When r = 0 (H_1 = H_2 commute), even w = 5.0 never collapses: lmin = 2*exp(w/2)."""
    lmin_10, r_10 = squeezed_svd_spectrum(5.0, 0.0, 10.0, 100.0, N=120)
    lmin_30, r_30 = squeezed_svd_spectrum(5.0, 0.0, 30.0, 100.0, N=120)
    expected = 2.0 * math.exp(2.5)
    assert math.isclose(lmin_30, expected, rel_tol=1e-9)
    assert math.isclose(lmin_10, expected, rel_tol=1e-9)
    assert math.isclose(r_30, expected / (100.0 + expected), rel_tol=1e-9)
