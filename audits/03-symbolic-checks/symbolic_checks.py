#!/usr/bin/env python3
"""
Audit 03 (Symbolic + High-Precision Checks): Classical Conformal Metric & Graviton-Pair Sum.

Verifies two concrete calculations from arXiv:2611.34924v1:
  1. Claim C01 — Eq. (4.21a)-(4.21c) & Eq. (4.22) (p. 30):
     Exact SymPy verification of the unit-determinant conformal 2-metric parametrization
     qbar_{AB}(z1, z2), its metric on metric space g_{alpha beta} = diag(1, e^{2 z1}),
     and the null-cone radiative shear kinetic form (d_v qbar)^{AB} d_v qbar_{AB}.
  2. Claim C05 — Eq. (4.33)-(4.34) (pp. 33-34):
     Exact mpmath verification of the graviton-pair mode sum Li_2(e^{-2i/s})/(2 s^2)
     and the order-of-limits exchange yielding -i log(N) / s^3 vs -i log(s) / s^3,
     annotated with explicit physical scope (verifies the identity, NOT Eq. 4.32's ansatz).
"""

from __future__ import annotations

import mpmath as mp
import sympy as sp


def verify_conformal_metric_eq_421() -> None:
    """Verify Eq. (4.21a)-(4.21c) and Eq. (4.22) symbolically with SymPy."""
    z1, z2 = sp.symbols("z1 z2", real=True)
    dz1, dz2 = sp.symbols("dz1 dz2", real=True)
    dz1p, dz2p = sp.symbols("dz1p dz2p", real=True)

    qbar = sp.Matrix([
        [sp.exp(z1), sp.exp(z1) * z2],
        [sp.exp(z1) * z2, sp.exp(-z1) + sp.exp(z1) * z2**2],
    ])

    det_qbar = sp.simplify(qbar.det())
    assert det_qbar == 1, f"Expected det(qbar) = 1, got {det_qbar}"

    qbar_inv = sp.simplify(qbar.inv())

    # First variation delta qbar and second variation delta' qbar
    dq = sp.diff(qbar, z1) * dz1 + sp.diff(qbar, z2) * dz2
    dqp = sp.diff(qbar, z1) * dz1p + sp.diff(qbar, z2) * dz2p

    # Eq. (4.21b): g_{alpha beta} dz^alpha dz'^beta = (1/2) qbar^{AC} qbar^{BD} dq_{AB} dq'_{CD}
    # In matrix form for symmetric matrices: (1/2) Tr(qbar^{-1} dq qbar^{-1} dq')
    pairing = sp.simplify(sp.Rational(1, 2) * (qbar_inv * dq * qbar_inv * dqp).trace())
    expected = dz1 * dz1p + sp.exp(2 * z1) * dz2 * dz2p
    diff = sp.simplify(pairing - expected)
    assert diff == 0, f"Eq. (4.21b)-(4.21c) mismatch: {diff}"

    # Verify Eq. (4.22) focusing integrand (1/4) * (1/2) (d_s qbar)^{AB} d_s qbar_{AB}
    # = (1/4) [ (d_s z1)^2 + e^{2 z1} (d_s z2)^2 ]
    s_var = sp.Symbol("s", positive=True)
    Z1 = sp.Function("z1")(s_var)
    Z2 = sp.Function("z2")(s_var)
    qbar_s = qbar.subs({z1: Z1, z2: Z2})
    qbar_s_inv = qbar_inv.subs({z1: Z1, z2: Z2})
    dq_ds = sp.diff(qbar_s, s_var)
    shear_sq = sp.simplify(sp.Rational(1, 2) * (qbar_s_inv * dq_ds * qbar_s_inv * dq_ds).trace())
    expected_shear = sp.diff(Z1, s_var) ** 2 + sp.exp(2 * Z1) * sp.diff(Z2, s_var) ** 2
    assert sp.simplify(shear_sq - expected_shear) == 0, "Eq. (4.22) shear mismatch"

    print("[PASS] Eq. (4.21a): det(qbar) = 1 identically.")
    print("[PASS] Eq. (4.21b)-(4.21c): (1/2) Tr(qbar^{-1} dq qbar^{-1} dq') = dz1*dz1' + e^{2*z1}*dz2*dz2'.")
    print("[PASS] Eq. (4.22): shear density = (d_s z1)^2 + e^{2*z1}*(d_s z2)^2.")


def verify_graviton_pair_sum_eq_433_434() -> None:
    """Verify Eq. (4.33)-(4.34) dilogarithm sum and asymptotic G_N -> 0+ expansion."""
    mp.mp.dps = 40

    # 1. Exact closed-form check at s = 10: 2 * sum_{k=1}^inf (1/(2sk))^2 e^{-2ik/s} = Li_2(e^{-2i/s})/(2s^2)
    s_val = mp.mpf("10.0")
    z = mp.exp(-2j / s_val)
    closed_form = mp.polylog(2, z) / (2 * s_val**2)

    # Partial sum with N = 10000 modes; tail error is O(1/(2 s^2 N)) ~ 5e-7
    N_modes = 10_000
    partial = mp.mpc(0)
    for k in range(1, N_modes + 1):
        partial += (mp.exp(-2j * k / s_val)) / (2 * s_val**2 * k**2)
    err = abs(partial - closed_form)
    tail_bound = mp.mpf(1) / (2 * s_val**2 * N_modes)
    assert err < 2 * tail_bound, f"Partial sum error {err} exceeded tail bound {tail_bound}"

    # 2. Check small-x expansion (x = 1/s -> 0+):
    #    Li_2(e^{-2ix}) / (2 s^2) = x^2/2 * [pi^2/6 + 2ix*(1 - log(2x) + i*pi/2) + O(x^2)]
    #    Note the imaginary O(x^3 log x) term is: -i * x^3 * log(1/x) = -i * log(s) / s^3!
    s_large = mp.mpf("1e6")
    x = 1 / s_large
    exact_im = mp.im(mp.polylog(2, mp.exp(-2j * x)) / (2 * s_large**2))
    # Leading imaginary part of (x^2 / 2) * Li_2(e^{-2ix}) as x -> 0+:
    # Li_2(e^{-2ix}) = pi^2/6 + (2ix) * (log(2ix) - 1) + O(x^2)
    #                = pi^2/6 + 2ix*(log(2x) - 1 + i*pi/2) + O(x^2)
    # Imaginary part of Li_2(e^{-2ix}) = 2x*(log(2x) - 1) + O(x^3)
    # Multiply by x^2 / 2 = 1/(2 s^2): Im = x^3 * (log(2/s) - 1) = (-log(s) + log(2) - 1) / s^3!
    asymp_im = (-mp.log(s_large) + mp.log(2) - 1) / (s_large**3)
    rel_err = abs(exact_im - asymp_im) / abs(exact_im)
    assert rel_err < mp.mpf("1e-10"), f"Asymptotic mismatch: rel_err={rel_err}"

    # 3. Verify Eq. (4.34) perturbative coefficient (d^3 / dG_N^3 at G_N = 0, with 1/s = c*G_N):
    g, c_sym, k_sym = sp.symbols("g c k", positive=True)
    term_k = (c_sym * g) ** 2 / 2 * sp.exp(-2 * sp.I * k_sym * c_sym * g) / k_sym**2
    coeff_g3 = sp.simplify(sp.diff(term_k, g, 3).subs(g, 0) / sp.factorial(3))
    expected_g3 = -sp.I * c_sym**3 / k_sym
    assert sp.simplify(coeff_g3 - expected_g3) == 0, f"Eq. (4.34) mismatch: {coeff_g3}"

    print(f"[PASS] Eq. (4.33): partial sum (N={N_modes}) matches Li_2(e^{{-2i/s}})/(2s^2) within {float(err):.2e} (tail bound {float(tail_bound):.2e}).")
    print(f"[PASS] Asymptotic s=1e6: Im[Li_2(e^{{-2i/s}})/(2s^2)] matches (-log(s)+log(2)-1)/s^3 (rel_err={float(rel_err):.2e}).")
    print("[PASS] Eq. (4.34): O(G_N^3) term per mode k is exactly -i/(s^3 k), giving -i/s^3 [log N + O(1)].")
    print("[SCOPE NOTE] This verifies ONLY the dilogarithm identity; it does NOT verify that Eq. (4.32) arises from 4D GR.")


if __name__ == "__main__":
    verify_conformal_metric_eq_421()
    verify_graviton_pair_sum_eq_433_434()
