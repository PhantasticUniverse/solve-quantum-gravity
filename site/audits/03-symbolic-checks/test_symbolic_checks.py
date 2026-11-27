"""Pytest verification suite for Audit 03 (Symbolic checks + C04 Cauchy-Schwarz/Walsh scope)."""

from __future__ import annotations

import sympy as sp

from symbolic_checks import (
    verify_c04_cauchy_schwarz_and_walsh_counterexample,
    verify_conformal_metric_eq_421_422,
    verify_graviton_pair_sum_eq_433_434,
)


def test_eq_421_and_422_conformal_metric():
    """Verify classical 2x2 conformal metric det(qbar)=1, Eq. (4.21b)-(4.21c), and Eq. (4.22) 1/4 shear integrand."""
    res = verify_conformal_metric_eq_421_422()
    assert res == {"det_eq_1": True, "metric_eq_421": True, "integrand_eq_422": True}


def test_c04_cauchy_schwarz_and_walsh_counterexample():
    """Verify Eq. (4.30) per-cut Cauchy-Schwarz and 4-block Walsh-Hadamard matrix replay (S02)."""
    res = verify_c04_cauchy_schwarz_and_walsh_counterexample(n_blocks=16)
    assert res["explicit_blocks_checked"] == 4.0
    assert abs(res["explicit_abs_path_sum"] - 4.0) < 1e-12
    assert abs(res["analytic_amp_M"] - 1.0 / 3.0) < 1e-9


def test_eq_434_symbolic_taylor_and_harmonic_sum():
    """Verify SymPy exact O(G_N^3) per-mode Taylor coefficient (-i c^3 / k) and N=200 harmonic sum identity for Eq. (4.34)."""
    g, c_sym, k_sym = sp.symbols("g c k", positive=True)
    term_k = (c_sym * g) ** 2 / 2 * sp.exp(-2 * sp.I * k_sym * c_sym * g) / k_sym**2
    coeff_k = sp.simplify(sp.diff(term_k, g, 3).subs(g, 0) / sp.factorial(3))
    assert sp.simplify(coeff_k - (-sp.I * c_sym**3 / k_sym)) == 0

    n_harm = 200
    exact_n_sum = sum(
        sp.diff(term_k.subs(k_sym, j), g, 3).subs(g, 0) / sp.factorial(3)
        for j in range(1, n_harm + 1)
    )
    assert sp.simplify(exact_n_sum - (-sp.I * c_sym**3 * sp.harmonic(n_harm))) == 0


def test_eq_433_and_434_graviton_pair_sum():
    """Verify 40-digit mpmath comparison of 10,000-term sum vs. Li_2(e^{-2i/s})/(2s^2) at s=10 and asymptotic at s=1e6."""
    res = verify_graviton_pair_sum_eq_433_434()
    assert res["partial_sum_err"] < 2.0 * res["tail_bound"]
    assert res["asymp_rel_err"] < 1e-10
    assert res["harm_rem_N200"] < 0.005
