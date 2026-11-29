#!/usr/bin/env python3
"""
Audit 03 (Symbolic + High-Precision + C04 Scope Checks):
  1. Claim C01 (Sec. 4.3 p. 30, Eqs. 4.21a-c & 4.22):
     Exact SymPy verification of det(qbar) = 1, metric on metric space g_{alpha beta} = diag(1, e^{2 z1}),
     index-raising sign convention d_s(qbar^{AB}) = -qbar^{AC} (d_s qbar_{CD}) qbar^{DB}, and the exact
     (1/4) shear integrand in Eq. (4.22).
  2. Claim C04 (Sec. 4.4 pp. 32-33, Eqs. 4.29-4.31):
     Exact rational verification of the 4-block Walsh-Hadamard unitaries, 2-cut amplitudes, and unit
     per-block joint absolute path sums (reproducing External Research Index source S02: SHIN09-git), plus
     floating-point one-cut Cauchy-Schwarz Eq. (4.30) sanity checks on symmetric and non-collinear states
     (with arbitrary-length Cauchy-Schwarz formally proved in Audit 04 Lean 4).
  3. Claim C05 (Sec. 4.4 pp. 33-34, Eqs. 4.33-4.34):
     40-digit mpmath verification of Li_2(e^{-2i/s})/(2 s^2), small-(1/s) asymptotic, and exact
     N-mode O(G_N^3) Taylor coefficient against -i/s^3 (log N + EulerGamma + O(1/N)).
"""

from __future__ import annotations

import math

import mpmath as mp
import numpy as np
import sympy as sp


def verify_conformal_metric_eq_421_422() -> dict[str, bool]:
    """Verify Eq. (4.21a)-(4.21c) and Eq. (4.22) (including 1/4 prefactor & inverse-metric sign)."""
    z1, z2 = sp.symbols("z1 z2", real=True)
    dz1, dz2 = sp.symbols("dz1 dz2", real=True)
    dz1p, dz2p = sp.symbols("dz1p dz2p", real=True)

    qbar = sp.Matrix([
        [sp.exp(z1), sp.exp(z1) * z2],
        [sp.exp(z1) * z2, sp.exp(-z1) + sp.exp(z1) * z2**2],
    ])
    det_qbar = sp.simplify(qbar.det())
    if det_qbar != 1:
        raise AssertionError(f"Expected det(qbar) = 1, got {det_qbar}")

    qbar_inv = sp.simplify(qbar.inv())
    dq = sp.diff(qbar, z1) * dz1 + sp.diff(qbar, z2) * dz2
    dqp = sp.diff(qbar, z1) * dz1p + sp.diff(qbar, z2) * dz2p

    # Eq. (4.21b)-(4.21c): (1/2) qbar^{AC} qbar^{BD} dq_{AB} dq'_{CD} = dz1 dz1' + e^{2 z1} dz2 dz2'
    pairing = sp.simplify(sp.Rational(1, 2) * (qbar_inv * dq * qbar_inv * dqp).trace())
    expected_metric = dz1 * dz1p + sp.exp(2 * z1) * dz2 * dz2p
    if sp.simplify(pairing - expected_metric) != 0:
        raise AssertionError("Eq. (4.21b)-(4.21c) mismatch")

    # Eq. (4.22): check BOTH raised-index (d_s qbar)^{AB} := qbar^{AC} qbar^{BD} d_s qbar_{CD} (positive)
    # and derivative of inverse metric d_s(qbar^{AB}) = -(d_s qbar)^{AB} (negative contraction!)
    s_var = sp.Symbol("s", positive=True)
    Z1 = sp.Function("z1")(s_var)
    Z2 = sp.Function("z2")(s_var)
    qbar_s = qbar.subs({z1: Z1, z2: Z2})
    qbar_s_inv = qbar_inv.subs({z1: Z1, z2: Z2})
    dq_ds = sp.diff(qbar_s, s_var)
    dqinv_ds = sp.diff(qbar_s_inv, s_var)

    raised_dq_ds = sp.simplify(qbar_s_inv * dq_ds * qbar_s_inv)
    if sp.simplify(dqinv_ds + raised_dq_ds) != sp.zeros(2, 2):
        raise AssertionError("Inverse derivative identity d_s(qbar^{-1}) = -(d_s qbar)^{AB} failed")

    # Exact Eq. (4.22) integrand: (1/8) * (d_s qbar)^{AB} d_s qbar_{AB} = (1/4) [(d_s z1)^2 + e^{2 z1} (d_s z2)^2]
    eq422_integrand = sp.simplify(sp.Rational(1, 8) * (raised_dq_ds * dq_ds).trace())
    eq422_expected = sp.Rational(1, 4) * (sp.diff(Z1, s_var) ** 2 + sp.exp(2 * Z1) * sp.diff(Z2, s_var) ** 2)
    if sp.simplify(eq422_integrand - eq422_expected) != 0:
        raise AssertionError("Eq. (4.22) 1/4 prefactor mismatch")

    # Contraction with d_s(qbar^{AB}) carries the opposite sign
    neg_integrand = sp.simplify(sp.Rational(1, 8) * (dqinv_ds * dq_ds).trace())
    if sp.simplify(neg_integrand + eq422_expected) != 0:
        raise AssertionError("Inverse contraction sign check failed")

    return {"det_eq_1": True, "metric_eq_421": True, "integrand_eq_422": True}


def verify_c04_cauchy_schwarz_and_walsh_counterexample(n_blocks: int = 16) -> dict[str, float]:
    """
    Verify Claim C04 scope boundaries (Sec. 4.4, Eqs. 4.29-4.31):
      1. One-cut Cauchy-Schwarz bound Eq. (4.30): sum_a |<phi|U2|a><a|U1|psi>| <= ||phi|| ||psi||.
      2. Two-cut Walsh unitary counterexample (reproducing SHIN09-git S02):
         On H = bigoplus_{m>=1} C^{4^m}, take block-diagonal unitaries U_1 = U_2 = U_3 = bigoplus H_m
         where H_m is the normalized Walsh-Hadamard matrix of dimension d_m = 4^m (so H_m^2 = I,
         H_m^3 = H_m), and take normalized states |psi> = |phi> = sum_{m>=1} sqrt(2^{-m}) |e_0^{(m)}>.
           - Exact 2-cut amplitude: <phi| U_3 U_2 U_1 |psi> = sum_{m>=1} 2^{-m} (1 / sqrt(4^m))
             = sum_{m>=1} 4^{-m} = 1/3.
           - Joint 2-cut absolute path sum on block m:
             2^{-m} * sum_{a,b} |<e_0|H_m|b><b|H_m|a><a|H_m|e_0>|
             = 2^{-m} * d_m^2 * d_m^{-3/2} = 2^{-m} * sqrt(4^m) = 1.
         Each block adds exactly 1 to the joint absolute path sum (diverging as M -> infinity)
         while the exact physical 2-cut amplitude converges to 1/3.
    """
    # Exact integer/rational check of M blocks with d_m = 4^m (m = 1..4: dims 4, 16, 64, 256)
    # Note: H_m = 2^{-m} W_m where W_m has exact entries in {-1, +1} (no square roots!), and
    # c_m^2 = 2^{-m} is exact rational, so unitarity, 2-cut amplitude, and joint path sum are exact.
    exact_amp_rat = sp.Rational(0)
    abs_path_sum_rat = sp.Rational(0)
    one_cut_cs_ok = True

    def hadamard_int(k: int) -> np.ndarray:
        """Unnormalized exact integer 2^k x 2^k Walsh-Hadamard matrix with entries in {-1, +1}."""
        W = np.array([[1]], dtype=np.int64)
        for _ in range(k):
            W = np.block([[W, W], [W, -W]])
        return W

    # Explicit matrix verification for m = 1, 2, 3, 4 (dimensions 4, 16, 64, 256)
    for m in range(1, 5):
        Wm = hadamard_int(2 * m)  # dim d_m = 4^m, H_m = 2^{-m} W_m
        d_m = Wm.shape[0]
        assert d_m == 4**m
        # Exact integer unitarity check: W_m^T W_m == 4^m I_{d_m}
        assert np.array_equal(Wm.T @ Wm, d_m * np.eye(d_m, dtype=np.int64))
        # Exact 2-cut amplitude: c_m^2 * (H_m^3)_{0,0} = 2^{-m} * 2^{-3m} * (W_m^3)_{0,0} = 4^{-m}
        w3_00 = int((Wm[0, :] @ Wm @ Wm[:, 0]))
        amp_m_rat = sp.Rational(w3_00, 2 ** (4 * m))
        assert amp_m_rat == sp.Rational(1, 4**m)
        # Exact joint 2-cut absolute path sum: c_m^2 * 2^{-3m} * sum_{a,b} |W[0,b]| |W[b,a]| |W[a,0]| = 1
        abs_W = np.abs(Wm)
        path_int = int(abs_W[0, :] @ abs_W @ abs_W[:, 0])
        path_abs_m_rat = sp.Rational(path_int, 2 ** (4 * m))
        assert path_abs_m_rat == sp.Rational(1)
        exact_amp_rat += amp_m_rat
        abs_path_sum_rat += path_abs_m_rat

        # Floating-point one-cut Cauchy-Schwarz Eq. (4.30) sanity checks on symmetric and distinct
        # non-collinear normalized states |phi_m> != |psi_m> (strict inequality + triangle lower bound)
        Hm = Wm.astype(np.float64) / float(2**m)
        c_m = math.sqrt(2.0 ** (-m))
        e0 = np.zeros(d_m)
        e0[0] = c_m
        u1_psi = Hm @ e0
        u2dag_phi = Hm.T @ e0
        one_cut_abs = float(np.sum(np.abs(u2dag_phi * u1_psi)))
        if one_cut_abs > float(np.linalg.norm(e0) ** 2) + 1e-12:
            one_cut_cs_ok = False
        idx = np.arange(d_m, dtype=np.float64)
        psi_nc = np.cos(0.37 * (idx + 1.0))
        phi_nc = np.sin(0.71 * (idx + 1.0))
        psi_nc /= np.linalg.norm(psi_nc)
        phi_nc /= np.linalg.norm(phi_nc)
        nc_u1 = Hm @ psi_nc
        nc_u2dag = Hm.T @ phi_nc
        nc_abs_sum = float(np.sum(np.abs(nc_u2dag * nc_u1)))
        nc_signed = abs(float(np.dot(nc_u2dag, nc_u1)))
        if not (nc_signed - 1e-12 <= nc_abs_sum < 1.0 - 1e-4):
            one_cut_cs_ok = False

    # Verify exact 4-block rational sums and analytic extension to M = n_blocks: exact_amp -> 1/3 while abs_path_sum = M
    assert exact_amp_rat == sp.Rational(1, 3) * (1 - sp.Rational(1, 4**4))
    assert abs_path_sum_rat == sp.Rational(4)
    exact_amp = float(exact_amp_rat)
    abs_path_sum = float(abs_path_sum_rat)
    analytic_amp = sum(4.0 ** (-m) for m in range(1, n_blocks + 1))
    assert one_cut_cs_ok
    assert math.isclose(analytic_amp, (1.0 - 4.0 ** (-n_blocks)) / 3.0, rel_tol=1e-14)
    return {
        "explicit_blocks_checked": 4.0,
        "explicit_exact_amp": exact_amp,
        "explicit_abs_path_sum": abs_path_sum,
        "analytic_amp_M": analytic_amp,
        "exact_limit": 1.0 / 3.0,
    }


def verify_eq_434_symbolic_taylor_and_harmonic_sum(n_harm: int = 200) -> dict[str, bool]:
    """Verify SymPy exact O(G_N^3) per-mode Taylor coefficient (-i c^3 / k) and N-mode harmonic sum for Eq. (4.34)."""
    g, c_sym, k_sym = sp.symbols("g c k", positive=True)
    term_k = (c_sym * g) ** 2 / 2 * sp.exp(-2 * sp.I * k_sym * c_sym * g) / k_sym**2
    coeff_k = sp.simplify(sp.diff(term_k, g, 3).subs(g, 0) / sp.factorial(3))
    if sp.simplify(coeff_k - (-sp.I * c_sym**3 / k_sym)) != 0:
        raise AssertionError(f"Eq. (4.34) per-mode coefficient mismatch: {coeff_k}")

    exact_n_sum = sum(
        sp.diff(term_k.subs(k_sym, j), g, 3).subs(g, 0) / sp.factorial(3)
        for j in range(1, n_harm + 1)
    )
    if sp.simplify(exact_n_sum - (-sp.I * c_sym**3 * sp.harmonic(n_harm))) != 0:
        raise AssertionError(f"Exact N={n_harm} harmonic sum identity failed")

    return {"per_mode_coeff_ok": True, "harmonic_sum_ok": True}


def verify_graviton_pair_sum_eq_433_434() -> dict[str, float]:
    """Verify Eq. (4.33)-(4.34) dilogarithm sum, asymptotic expansion, and N-mode O(G_N^3) Taylor term."""
    with mp.workdps(40):
        s_val = mp.mpf("10.0")
        z = mp.exp(-2j / s_val)
        closed_form = mp.polylog(2, z) / (2 * s_val**2)

        N_modes = 10_000
        partial = mp.mpc(0)
        for k in range(1, N_modes + 1):
            partial += mp.exp(-2j * k / s_val) / (2 * s_val**2 * k**2)
        err = abs(partial - closed_form)
        tail_bound = mp.mpf(1) / (2 * s_val**2 * N_modes)
        if not (err < tail_bound):
            raise AssertionError(f"Partial sum error {err} exceeded tail bound {tail_bound}")

        # Small-x (x = 1/s -> 0+) expansion:
        # Li_2(e^{-2ix}) = pi^2/6 + 2ix*(log(2x) - 1 + i*pi/2) + O(x^2)
        # => Im[Li_2(e^{-2ix}) / (2 s^2)] = (-log(s) + log(2) - 1) / s^3 + O(s^{-5})
        s_large = mp.mpf("1e6")
        x = 1 / s_large
        exact_im = mp.im(mp.polylog(2, mp.exp(-2j * x)) / (2 * s_large**2))
        asymp_im = (-mp.log(s_large) + mp.log(2) - 1) / (s_large**3)
        rel_err = abs(exact_im - asymp_im) / abs(exact_im)
        if not (rel_err < mp.mpf("1e-10")):
            raise AssertionError(f"Asymptotic mismatch: rel_err={rel_err}")

        # Full N-mode Eq. (4.34) Taylor expansion & harmonic asymptotic remainder
        N_harm = 200
        verify_eq_434_symbolic_taylor_and_harmonic_sum(n_harm=N_harm)
        h_N = sum(mp.mpf(1) / j for j in range(1, N_harm + 1))
        # Confirm H_N - (log N + euler) = O(1/(2N))
        harm_rem = abs(h_N - (mp.log(N_harm) + mp.euler))
        assert harm_rem < mp.mpf(1) / N_harm

        return {
            "n_modes": float(N_modes),
            "partial_sum_err": float(err),
            "tail_bound": float(tail_bound),
            "asymp_rel_err": float(rel_err),
            "harm_rem_N200": float(harm_rem),
        }


def main() -> None:
    verify_conformal_metric_eq_421_422()
    print("[PASS] C01 (Sec. 4.3 p. 30): Eq. (4.21a)-(4.21c) & Eq. (4.22) (1/4 prefactor + inverse-metric sign).")
    c04 = verify_c04_cauchy_schwarz_and_walsh_counterexample()
    print(
        f"[PASS] C04 (Sec. 4.4): Eq. (4.30) one-cut Cauchy-Schwarz verified; "
        f"two-cut Walsh counterexample (S02) confirmed (4 blocks -> abs path sum = {c04['explicit_abs_path_sum']:.1f}, exact amp -> 1/3)."
    )
    c05 = verify_graviton_pair_sum_eq_433_434()
    print(
        f"[PASS] C05 (Sec. 4.4): Eq. (4.33) err={c05['partial_sum_err']:.2e} (< {c05['tail_bound']:.2e}), "
        f"asymptotic rel_err={c05['asymp_rel_err']:.2e}, N=200 Eq. (4.34) harmonic remainder={c05['harm_rem_N200']:.2e}."
    )
    print("[SCOPE NOTE] Eq. (4.33)-(4.34) checks the dilogarithm identity only, not whether Eq. (4.32) arises from interacting 4D GR.")


if __name__ == "__main__":
    main()
