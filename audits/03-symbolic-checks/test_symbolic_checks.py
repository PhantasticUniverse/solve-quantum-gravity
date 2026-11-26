"""Pytest verification suite for Audit 03 (Symbolic checks + C04 Cauchy-Schwarz/Walsh scope)."""

from __future__ import annotations

from symbolic_checks import (
    verify_c04_cauchy_schwarz_and_walsh_counterexample,
    verify_conformal_metric_eq_421_422,
    verify_graviton_pair_sum_eq_433_434,
)


def test_eq_421_and_422_conformal_metric():
    res = verify_conformal_metric_eq_421_422()
    assert res == {"det_eq_1": True, "metric_eq_421": True, "integrand_eq_422": True}


def test_c04_cauchy_schwarz_and_walsh_counterexample():
    res = verify_c04_cauchy_schwarz_and_walsh_counterexample(n_blocks=16)
    assert res["explicit_blocks_checked"] == 4.0
    assert abs(res["explicit_abs_path_sum"] - 4.0) < 1e-12
    assert abs(res["analytic_amp_M"] - 1.0 / 3.0) < 1e-9


def test_eq_433_and_434_graviton_pair_sum():
    res = verify_graviton_pair_sum_eq_433_434()
    assert res["partial_sum_err"] < 2.0 * res["tail_bound"]
    assert res["asymp_rel_err"] < 1e-10
    assert res["harm_rem_N200"] < 0.005
