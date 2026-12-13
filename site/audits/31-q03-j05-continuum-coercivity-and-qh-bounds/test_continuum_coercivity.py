"""Layer 1 witness tests for Part I: True N = infinity continuum coercivity and exact-rational bounds."""

from __future__ import annotations

from fractions import Fraction
import math

import mpmath as mp
import numpy as np
import pytest
import sympy as sp

from certified_linalg import (
    TaylorIV,
    certify_j05_pincer_gram_ozaki,
    certify_rational_negative_index,
    certify_rational_spd,
    certify_schur_continuum_coercivity,
    certified_integrate_iv,
    exact_bareiss_leading_minors,
    exact_rational_ldlt,
    interval_matrix_to_rational_lower_bound,
    iv_cholesky_certify,
    ozaki_gram_exact,
    ozaki_split_int64,
    taylor_atanh,
    taylor_exp,
    taylor_sin_cos,
    taylor_sqrt,
    verify_exact_ldlt_reconstruction,
)
from continuum_coercivity import (
    _sinc_pi_iv,
    certify_jensen_minorant_continuum_gap,
    certify_p06_filtered_chiral_continuum,
    certify_radial_clock_rational_bracket,
    certify_v4_qj_continuum_symplectic_gap,
    jensen_half_audit27_analytic_floor_iv,
    jensen_half_liouville_length_iv,
    p06_unfiltered_shale_divergence,
    p06_vacuum_shift_scaling,
    v4_tj_squared,
    v4_volterra_inverse_norm_iv,
    verify_v4_completed_square_symbolic,
)
from strong_gpi_and_pincer import j05_pincer_minimum_reading_iv


def test_exact_rational_ldlt_bareiss_and_negative_index():
    """Verify exact rational LDL^T, Bareiss minors, Sylvester inertia, and rejection guards."""
    # Exact 4x4 Hilbert matrix (notoriously ill-conditioned in float, exact in Q!)
    hilb4 = [[Fraction(1, i + j + 1) for j in range(4)] for i in range(4)]
    res = certify_rational_spd(hilb4)
    assert res["certified"] is True
    assert res["reconstructed"] is True
    assert res["det_matches"] is True
    assert len(res["pivots"]) == 4
    assert all(p > 0 for p in res["pivots"])
    assert res["min_pivot"] == min(res["pivots"])
    assert res["min_pivot"] < res["pivots"][0]
    # Cross-check every leading principal minor against SymPy exact determinant:
    H_sp = sp.Matrix([[sp.Rational(1, i + j + 1) for j in range(4)] for i in range(4)])
    for k in range(1, 5):
        expected_minor = H_sp[:k, :k].det()
        got = res["leading_minors"][k - 1]
        assert sp.Rational(got.numerator, got.denominator) == expected_minor
    assert res["leading_minors"][-1] == Fraction(1, 6048000)

    # Verify Sylvester negative-index certification on indefinite and negative-definite matrices:
    neg_mat = [
        [Fraction(-3), Fraction(1), Fraction(0)],
        [Fraction(1), Fraction(-2), Fraction(1, 2)],
        [Fraction(0), Fraction(1, 2), Fraction(-4)],
    ]
    neg_res = certify_rational_negative_index(neg_mat)
    assert neg_res["certified"] is True
    assert neg_res["n_neg"] == 3 and neg_res["n_pos"] == 0

    mixed_mat = [
        [Fraction(2), Fraction(1)],
        [Fraction(1), Fraction(-1)],
    ]
    mixed_res = certify_rational_negative_index(mixed_mat)
    assert mixed_res["certified"] is True
    assert mixed_res["n_neg"] == 1 and mixed_res["n_pos"] == 1
    assert certify_rational_spd(mixed_mat)["certified"] is False

    # Singular matrix (zero pivot) must raise in LDL^T and return zero trailing minors in Bareiss:
    sing_mat = [[Fraction(1), Fraction(2)], [Fraction(2), Fraction(4)]]
    with pytest.raises(ValueError):
        exact_rational_ldlt(sing_mat)
    assert exact_bareiss_leading_minors(sing_mat) == [Fraction(1), Fraction(0)]
    sing3 = [
        [Fraction(1), Fraction(1), Fraction(0)],
        [Fraction(1), Fraction(1), Fraction(1)],
        [Fraction(0), Fraction(1), Fraction(1)],
    ]
    assert exact_bareiss_leading_minors(sing3) == [Fraction(1), Fraction(0), Fraction(0)]

    # Reconstruction check must fail if a pivot is perturbed:
    L, D = exact_rational_ldlt(hilb4)
    D_bad = list(D)
    D_bad[0] += Fraction(1, 1000)
    assert verify_exact_ldlt_reconstruction(hilb4, L, D) is True
    assert verify_exact_ldlt_reconstruction(hilb4, L, D_bad) is False

    # Asymmetric and empty matrices must be rejected:
    with pytest.raises(ValueError):
        exact_rational_ldlt([[Fraction(1), Fraction(2)], [Fraction(3), Fraction(1)]])
    with pytest.raises(ValueError):
        exact_rational_ldlt([])


def test_iv_cholesky_rational_ball_and_abstract_schur_theorem():
    """Verify outward-rounded mpmath.iv Cholesky, rational Frobenius ball, and Theorem I.1 Schur gate."""
    mp.iv.dps = 35
    # 1. Interval Cholesky certifies a perturbed 3x3 SPD box and rejects a box touching singularity:
    A_good = [
        [mp.iv.mpf(["4.0", "4.01"]), mp.iv.mpf(["1.0", "1.01"]), mp.iv.mpf(["0.0", "0.01"])],
        [mp.iv.mpf(["1.0", "1.01"]), mp.iv.mpf(["3.0", "3.01"]), mp.iv.mpf(["0.5", "0.51"])],
        [mp.iv.mpf(["0.0", "0.01"]), mp.iv.mpf(["0.5", "0.51"]), mp.iv.mpf(["2.5", "2.51"])],
    ]
    ch = iv_cholesky_certify(A_good)
    assert ch["certified"] is True
    assert ch["min_diag_sq_lower"] > mp.mpf("2.0")

    # Rational lower-bound matrix S_Q <= M for every M in A_good (check extremal corner matrices):
    S_Q, delta = interval_matrix_to_rational_lower_bound(A_good, denom_bits=30)
    assert delta > 0
    assert certify_rational_spd(S_Q)["certified"] is True
    S_np = np.array([[float(x) for x in row] for row in S_Q])
    # Check lower-endpoint symmetric matrix minus S_Q is strictly PSD:
    M_lo = np.array([[float(A_good[i][j].a) for j in range(3)] for i in range(3)])
    assert np.min(np.linalg.eigvalsh(M_lo - S_np)) >= -1e-12

    # Indefinite box (diagonal 1, off-diagonal 1.01 => det < 0) must fail interval Cholesky:
    A_bad = [
        [mp.iv.mpf(["1.0", "1.0"]), mp.iv.mpf(["0.99", "1.01"])],
        [mp.iv.mpf(["0.99", "1.01"]), mp.iv.mpf(["1.0", "1.0"])],
    ]
    ch_bad = iv_cholesky_certify(A_bad)
    assert ch_bad["certified"] is False
    assert ch_bad["failed_index"] == 1

    # 2. Abstract Theorem I.1 Schur-complement certification:
    # A_RR has min eigenvalue 2.0; beta = 1.0, tau_tail = 5.0:
    # At target_lambda = 1.5: margin = 3.5, penalty = 1/3.5 = 0.2857, 2.0 - 1.5 - 0.2857 = 0.2143 > 0 -> PASS!
    A_RR = [
        [mp.iv.mpf("3.0"), mp.iv.mpf("1.0")],
        [mp.iv.mpf("1.0"), mp.iv.mpf("3.0")],
    ]
    c_pass = certify_schur_continuum_coercivity(
        A_RR, beta_upper_iv=mp.iv.mpf("1.0"), tau_tail_lower_iv=mp.iv.mpf("5.0"), target_lambda=mp.iv.mpf("1.5")
    )
    assert c_pass["certified"] is True
    assert c_pass["iv_cholesky"]["certified"] is True
    assert c_pass["rational_ldlt"]["certified"] is True
    # Exact analytical eigenvalue of [[3,1,1],[1,3,0],[1,0,5]] is >= 1.5:
    M_block = np.array([[3.0, 1.0, 1.0], [1.0, 3.0, 0.0], [1.0, 0.0, 5.0]])
    assert np.min(np.linalg.eigvalsh(M_block)) > 1.5

    # At target_lambda = 1.8: margin = 3.2, penalty = 1/3.2 = 0.3125, 2.0 - 1.8 - 0.3125 < 0 -> MUST FAIL!
    c_fail = certify_schur_continuum_coercivity(
        A_RR, beta_upper_iv=mp.iv.mpf("1.0"), tau_tail_lower_iv=mp.iv.mpf("5.0"), target_lambda=mp.iv.mpf("1.8")
    )
    assert c_fail["certified"] is False

    # Target above tail floor must fail immediately:
    c_above = certify_schur_continuum_coercivity(
        A_RR, beta_upper_iv=mp.iv.mpf("0.1"), tau_tail_lower_iv=mp.iv.mpf("5.0"), target_lambda=mp.iv.mpf("5.1")
    )
    assert c_above["certified"] is False
    assert c_above["reason"] == "tail_margin_nonpositive"


def test_taylor_iv_certified_quadrature_matches_closed_forms():
    """Verify order-4 TaylorIV jets and 5th-order certified_integrate_iv against exact integrals."""
    mp.mp.dps = 40
    mp.iv.dps = 40

    # Test all TaylorIV transcendental primitives in one certified quadrature pass on [0, 1/2]:
    #   f0(u) = exp(u) * sin(pi u)          => int_0^{1/2} = (pi + e^{1/2}) / (1 + pi^2)
    #   f1(u) = artanh(u)                   => int_0^{1/2} = (1/2) artanh(1/2) + (1/2) log(3/4)
    #   f2(u) = 1 / sqrt(1 + u^2)           => int_0^{1/2} = asinh(1/2) = log((1 + sqrt(5))/2)
    #   f3(u) = cos(pi u)^2 / (1 + u)       => cross-checked against mp.quad to 35 digits
    pi_iv = mp.iv.pi

    def jets(u: TaylorIV) -> list[TaylorIV]:
        s, c = taylor_sin_cos(u * pi_iv)
        e = taylor_exp(u)
        at = taylor_atanh(u)
        sq = taylor_sqrt(TaylorIV.const(1) + u.sq())
        return [e * s, at, TaylorIV.const(1) / sq, (c * c) / (TaylorIV.const(1) + u)]

    res = certified_integrate_iv(jets, mp.iv.mpf(0), mp.iv.mpf("0.5"), panels=24)

    exact0 = (mp.pi + mp.sqrt(mp.e)) / (1 + mp.pi**2)
    exact1 = mp.mpf("0.5") * mp.atanh(mp.mpf("0.5")) + mp.mpf("0.5") * mp.log(mp.mpf(3) / 4)
    exact2 = mp.log((1 + mp.sqrt(5)) / 2)
    exact3 = mp.quad(lambda t: mp.cos(mp.pi * t) ** 2 / (1 + t), [0, mp.mpf("0.5")])

    for got, exact in zip(res, (exact0, exact1, exact2, exact3)):
        assert got.a <= exact <= got.b
        assert float(got.b - got.a) < 1e-8

    # Also verify exact jet derivative c4 at a point matches SymPy 4th derivative / 24!
    x0 = mp.iv.mpf("0.3")
    u0 = TaylorIV.var(x0)
    s_j, c_j = taylor_sin_cos(u0 * mp.iv.mpf(2))
    e_j = taylor_exp(u0 * mp.iv.mpf("1.5"))
    at_j = taylor_atanh(u0)
    sq_j = taylor_sqrt(TaylorIV.const(2) + u0 * u0)
    t_s = sp.Symbol("t")
    checks = [
        (s_j, sp.sin(2 * t_s)),
        (c_j, sp.cos(2 * t_s)),
        (e_j, sp.exp(sp.Rational(3, 2) * t_s)),
        (at_j, sp.atanh(t_s)),
        (sq_j, sp.sqrt(2 + t_s**2)),
    ]
    for jet_val, expr in checks:
        for order, attr in enumerate(("c0", "c1", "c2", "c3", "c4")):
            d_exact = mp.mpf(str(sp.N(sp.diff(expr, t_s, order).subs(t_s, sp.Rational(3, 10)) / math.factorial(order), 48)))
            iv_c = getattr(jet_val, attr)
            assert iv_c.a <= d_exact <= iv_c.b


def test_jensen_minorant_true_continuum_gap_beats_audit27_floor():
    """Upgrade Audit 27 Gibbs-Jensen minorant q_{1/2} to a true N = infinity continuum bracket."""
    mp.mp.dps = 35
    mp.iv.dps = 35
    eps = Fraction(1, 5)

    # Independent cross-check of Liouville length L_{1/2} = int_0^1 2(1-eps)/(1 - (1-eps)y^2) dy:
    L_iv = jensen_half_liouville_length_iv(eps)
    L_quad = mp.quad(lambda y: 2 * mp.mpf("0.8") / (1 - mp.mpf("0.8") * y * y), [0, 1])
    assert L_iv.a <= L_quad <= L_iv.b

    # Independent check of Audit 27 analytic floor pi * eps / tau_{1/2} = pi * (1/5) / (88/75) = 15 pi / 88:
    floor_iv = jensen_half_audit27_analytic_floor_iv(eps)
    floor_exact = mp.mpf(15) * mp.pi / 88
    assert floor_iv.a <= floor_exact <= floor_iv.b

    # True N = infinity certification via BOTH mpmath.iv Cholesky AND exact-rational LDL^T/Bareiss:
    cert = certify_jensen_minorant_continuum_gap(
        eps=eps, target_nu=Fraction(420, 100), n_resolved=12, panels=64
    )
    assert cert["certified"] is True
    assert cert["iv_cholesky"]["certified"] is True
    assert cert["rational_ldlt"]["certified"] is True
    assert cert["improvement_factor_lower"] > 7.8
    # Certified two-sided continuum bracket [4.20, nu_upper]:
    assert cert["nu_upper_iv"].a > mp.mpf("4.53")
    assert cert["nu_upper_iv"].b < mp.mpf("4.545")
    assert cert["beta_W_upper"] < mp.mpf("0.06")
    # Independent Gauss-Legendre Parseval check of beta_W = beta_w1 + beta_w2 (verifies both tail pieces):
    xs_g, ws_g = np.polynomial.legendre.leggauss(120)
    u_g = 0.5 * (xs_g + 1.0)
    wu_g = 0.5 * ws_g
    a_g = math.sqrt(0.8)
    L_g = float(L_quad)
    rho_g = (1.0 / np.cosh(L_g * (1.0 - u_g) / (2.0 * a_g))) ** 4
    N0 = 12
    C_g = np.array([math.sqrt(2.0) * np.cos(m * np.pi * u_g) for m in range(1, N0 + 1)])
    S_g = np.array([math.sqrt(2.0) * np.sin(m * np.pi * u_g) for m in range(1, N0 + 1)])
    CS_g = (C_g * (rho_g * wu_g)) @ S_g.T
    sc0_g = (S_g * (rho_g * wu_g)) @ np.ones_like(u_g)
    n_rc = np.sum((C_g * rho_g) ** 2 * wu_g, axis=1)
    n_rs = np.sum((S_g * rho_g) ** 2 * wu_g, axis=1)
    inv_m = np.array([L_g / (m * np.pi) for m in range(1, N0 + 1)])
    bw1_g = (L_g / (2.0 * (N0 + 1) * np.pi)) * math.sqrt(float(np.sum(np.maximum(0.0, n_rc - np.sum(CS_g**2, axis=1)))))
    bw2_g = 0.5 * math.sqrt(float(np.sum(inv_m**2 * np.maximum(0.0, n_rs - sc0_g**2 - np.sum(CS_g**2, axis=0)))))
    assert abs(float(cert["beta_W_upper"]) - (bw1_g + bw2_g)) < 2e-3
    # Exact quantitative check of analytic tail floor tau_tail = 1 - nu * L / ((N0 + 1) * pi):
    expected_tau = 1 - (mp.mpf(42) / 10) * L_quad / (13 * mp.pi)
    assert abs(cert["tau_tail_lower"] - expected_tau) < mp.mpf("1e-12")

    # Negative control: requesting nu = 4.70 (strictly above the variational upper bound 4.54!) MUST FAIL!
    cert_over = certify_jensen_minorant_continuum_gap(
        eps=eps, target_nu=Fraction(47, 10), n_resolved=12, panels=48
    )
    assert cert_over["certified"] is False


def test_v4_completed_square_ageev_factorization_and_volterra_inverse():
    """Verify v4 Sec. 5.3 completed-square identity, Ageev App. D factorization, and Volterra inverse."""
    mp.mp.dps = 35
    mp.iv.dps = 35
    sym = verify_v4_completed_square_symbolic()
    assert sym["m2_completed_square_exact"] is True
    assert sym["ageev_general_m_exact"] is True
    assert all(sym["ageev_dim_checks"].values())
    assert sym["volterra_inverse_exact"] is True
    assert sym["fixed_endpoint_mass_constant"] == Fraction(1, 36)
    assert v4_tj_squared(2) == Fraction(2)
    assert v4_tj_squared(4) == Fraction(9)
    assert v4_tj_squared(6) == Fraction(20)
    with pytest.raises(ValueError):
        v4_tj_squared(1)

    # Independent numerical check of BOTH fixed-endpoint (1/36) and free-endpoint (1/(4 C_inv^2))
    # coercivity bounds on explicit non-polynomial functions in H_0^1([1/5, 1]):
    eps_f = 0.2
    xs, ws = np.polynomial.legendre.leggauss(120)
    v = 0.5 * (1.0 - eps_f) * xs + 0.5 * (1.0 + eps_f)
    w = 0.5 * (1.0 - eps_f) * ws

    # 1. Function satisfying h(eps) = h(1) = 0 AND varpi(1) = 0 (int_eps^1 v h(v) dv = 0):
    s = (v - eps_f) / (1.0 - eps_f)
    p1 = np.sin(np.pi * s)
    p2 = np.sin(2.0 * np.pi * s)
    alpha_orth = -np.sum(w * v * p1) / np.sum(w * v * p2)
    h_fixed = p1 + alpha_orth * p2
    assert abs(np.sum(w * v * h_fixed)) < 1e-13

    # 2. General function in H_0^1([eps, 1]) with varpi(1) != 0:
    h_free = np.sin(np.pi * s) * np.exp(-0.5 * s)
    assert abs(np.sum(w * v * h_free)) > 0.1

    c_inv_iv = v4_volterra_inverse_norm_iv(Fraction(1, 5))
    # Cross-check C_inv(1/5) = 1 + 2 sqrt(4 - ln 5) directly:
    c_inv_ref = 1 + 2 * mp.sqrt(4 - mp.log(5))
    assert c_inv_iv.a <= c_inv_ref <= c_inv_iv.b

    # Compute int_eps^v u h(u) du accurately by cumulative Gauss-Legendre sub-quadrature on each v_i:
    def compute_varpi_sq_and_h_sq(h_fn, j):
        tj = math.sqrt(float(v4_tj_squared(j)))
        varpi_vals = np.zeros_like(v)
        for idx, vi in enumerate(v):
            u = 0.5 * (vi - eps_f) * xs + 0.5 * (vi + eps_f)
            wu = 0.5 * (vi - eps_f) * ws
            integral = np.sum(wu * u * h_fn(u))
            varpi_vals[idx] = -0.5 * tj * h_fn(vi) + (tj / (vi * vi)) * integral
        return float(np.sum(w * varpi_vals**2)), float(np.sum(w * h_fn(v) ** 2))

    fn_fixed = lambda u: np.sin(np.pi * (u - eps_f) / (1 - eps_f)) + alpha_orth * np.sin(
        2 * np.pi * (u - eps_f) / (1 - eps_f)
    )
    fn_free = lambda u: np.sin(np.pi * (u - eps_f) / (1 - eps_f)) * np.exp(-0.5 * (u - eps_f) / (1 - eps_f))

    w_sq_fix, h_sq_fix = compute_varpi_sq_and_h_sq(fn_fixed, j=4)
    assert w_sq_fix >= (float(v4_tj_squared(4)) / 36.0) * h_sq_fix
    w_sq_free, h_sq_free = compute_varpi_sq_and_h_sq(fn_free, j=4)
    assert w_sq_free >= (float(v4_tj_squared(4)) / (4.0 * float(c_inv_iv.b) ** 2)) * h_sq_free


def test_v4_qj_continuum_symplectic_gap_both_endpoint_regimes():
    """Certify true N = infinity symplectic gap for v4 Sec. 5.3 Q_j[h] across j and endpoint rules."""
    mp.mp.dps = 35
    mp.iv.dps = 35
    eps = Fraction(1, 2)

    # Fixed-endpoint varpi_j(1) = 0 regime: certified N = infinity gap grows with j and beats analytic floor at j=2, 6:
    cert_j2 = certify_v4_qj_continuum_symplectic_gap(
        j=2, eps=eps, target_nu=Fraction(12, 10), fixed_varpi_endpoint=True, n_resolved=12, panels=48
    )
    cert_j12 = certify_v4_qj_continuum_symplectic_gap(
        j=12, eps=eps, target_nu=Fraction(18, 10), fixed_varpi_endpoint=True, n_resolved=12, panels=48
    )
    assert cert_j2["certified"] is True
    assert cert_j2["schur_cert"]["iv_cholesky"]["certified"] is True
    assert cert_j2["schur_cert"]["rational_ldlt"]["certified"] is True
    # At j=2, target 1.2 strictly exceeds the exact AM-GM analytic floor sqrt(c_2 / 2) = 1/6 by > 7x:
    assert abs(float(cert_j2["analytic_floor_iv"].mid) - 1.0 / 6.0) < 1e-12
    assert float(cert_j2["target_nu"]) > 7.0 * float(cert_j2["analytic_floor_iv"].b)
    # Quantitative check of exact Liouville tail floor tau_tail = 1 - nu * L_eps / ((N0+1) pi d_{N0+1}) at L_eps = 8:
    c2_exact = mp.mpf(2) / 36
    d13_exact = mp.sqrt(1 + c2_exact * mp.mpf("0.25") * 64 / (8 * 169 * mp.pi**2))
    tau_j2_expected = 1 - mp.mpf("1.2") * 8 / (13 * mp.pi * d13_exact)
    assert abs(cert_j2["tau_tail_lower"] - tau_j2_expected) < mp.mpf("1e-12")
    assert cert_j12["certified"] is True
    assert cert_j12["target_nu"] > cert_j2["target_nu"]

    # Tight resolved-block negative control (tau_tail > 0, failure comes from H_RR, catching R_RR inflation!):
    # For j=2, eps=1/2, true symplectic gap of Q_2^{loc} is ~1.54, so nu = 1.65 has tau_tail > 0.6 yet MUST FAIL!
    cert_j2_over = certify_v4_qj_continuum_symplectic_gap(
        j=2, eps=eps, target_nu=Fraction(165, 100), fixed_varpi_endpoint=True, n_resolved=12, panels=36
    )
    assert cert_j2_over["tau_tail_lower"] > mp.mpf("0.6")
    assert cert_j2_over["certified"] is False

    # General H_0^1([eps, 1]) regime (WITHOUT fixing varpi_j(1) = 0, via Volterra inverse):
    cert_free_j2 = certify_v4_qj_continuum_symplectic_gap(
        j=2, eps=eps, target_nu=Fraction(12, 10), fixed_varpi_endpoint=False, n_resolved=12, panels=48
    )
    cert_free_j12 = certify_v4_qj_continuum_symplectic_gap(
        j=12, eps=eps, target_nu=Fraction(20, 10), fixed_varpi_endpoint=False, n_resolved=12, panels=48
    )
    assert cert_free_j2["certified"] is True
    assert cert_free_j12["certified"] is True
    assert cert_free_j12["target_nu"] > cert_free_j2["target_nu"]
    # Verify exact general-endpoint AM-GM floor sqrt(t_2^2 / (8 C_inv(1/2)^2)) = 1 / (2 C_inv(1/2)):
    c_inv_half = v4_volterra_inverse_norm_iv(eps)
    free_floor_ref = mp.mpf(1) / (2 * c_inv_half.mid)
    assert abs(float(cert_free_j2["analytic_floor_iv"].mid) - float(free_floor_ref)) < 1e-12

    # Negative control: requesting nu = 5.5 > (N0+1) pi / L = 13 pi / 8 ~ 5.105 must fail tail floor!
    cert_bad = certify_v4_qj_continuum_symplectic_gap(
        j=2, eps=eps, target_nu=Fraction(11, 2), fixed_varpi_endpoint=True, n_resolved=12, panels=24
    )
    assert cert_bad["certified"] is False


def test_radial_clock_pure_exact_rational_two_sided_bracket():
    """Certify pure exact-rational two-sided continuum eigenvalue bracket on radial L_2[h]."""
    # 1. Exact symbolic verification of the completed-square identity -(d/dv)(v^2 (Q/v)') = -v Q'':
    v_s, eps_s = sp.symbols("v eps", positive=True)
    Q_fn = sp.Function("Q")(v_s)
    lhs = -sp.diff(v_s**2 * sp.diff(Q_fn / v_s, v_s), v_s)
    assert sp.simplify(lhs + v_s * sp.diff(Q_fn, v_s, 2)) == 0

    # 2. Pure exact-rational lower (Bernstein W > 0) and upper (weighted-residual negative-index) bracket:
    res = certify_radial_clock_rational_bracket(
        j=2,
        eps=Fraction(1, 5),
        lower_mu=Fraction(197, 100),
        upper_mu_targets=((1, Fraction(212, 100)), (2, Fraction(8, 1)), (3, Fraction(18, 1))),
    )
    assert res["certified"] is True
    assert res["lower_certified"] is True
    assert res["upper_certified"] is True
    # Pure exact rational lower bound 197/100 strictly exceeds the bare kinetic ground state 25 pi^2 / 128 ~ 1.9277:
    bare_kinetic = 25.0 * (math.pi**2) / 128.0
    assert float(res["lower_mu"]) > bare_kinetic
    assert res["lower_mu"] < res["upper_mu_1"]
    assert all(b > 0 for b in res["Q_bernstein"])
    assert all(b >= 0 for b in res["P_bernstein"])
    assert [r["n_neg"] for r in res["neg_index_results"]] == [1, 2, 3]
    # Single trial function phi_0 = u(1-u) has Rayleigh quotient strictly above 212/100 (proving
    # that multi-mode weighted-residual inertia tightens the upper bound beyond 1D Rayleigh!):
    assert res["rayleigh_phi0"] > res["upper_mu_1"]

    # Independent high-order Galerkin cross-check confirms true lambda_1 lies strictly inside [1.97, 2.12):
    xs, ws = np.polynomial.legendre.leggauss(50)
    u = 0.5 * (xs + 1.0)
    wu = 0.5 * ws
    v = 0.2 + 0.8 * u
    Phi = np.array([u ** (a + 1) - u ** (a + 2) for a in range(8)])
    dPhi = np.array([(a + 1) * u**a - (a + 2) * u ** (a + 1) for a in range(8)])
    A = ((dPhi * (v**2 / (8 * 0.8)) * wu) @ dPhi.T) + ((Phi * (0.8 * 2.0 / 36.0) * wu) @ Phi.T)
    B = (Phi * (0.8 * v**2) * wu) @ Phi.T
    L_inv = np.linalg.inv(np.linalg.cholesky(B))
    eigs = np.linalg.eigvalsh(L_inv @ A @ L_inv.T)
    assert float(res["lower_mu"]) < eigs[0] < float(res["upper_mu_1"])
    assert eigs[1] < 8.0 and eigs[2] < 18.0

    # Negative control: requesting lower_mu = 215/100 > true lambda_1 ~ 2.1156 MUST FAIL Bernstein check!
    bad_low = certify_radial_clock_rational_bracket(j=2, eps=Fraction(1, 5), lower_mu=Fraction(215, 100))
    assert bad_low["lower_certified"] is False
    assert bad_low["certified"] is False


def test_p06_filtered_chiral_continuum_coercivity_shale_and_concentration():
    """Verify Romero P06 unfiltered divergence, filtered true N = infinity coercivity, and c/eta scaling."""
    mp.iv.dps = 35

    # 1. Unfiltered (eta = 0) Shale-Stinespring logarithmic non-HS divergence:
    div = p06_unfiltered_shale_divergence(n_values=(16, 32, 64, 128, 256), gamma_pair=Fraction(1, 2))
    assert div["monotone_increasing"] is True
    assert all(r["exceeds_log_lower"] for r in div["records"])
    # Cross-check N = 16 directly by explicit 16x16 matrix Frobenius norm squared:
    m = np.arange(1, 17)
    B0 = 0.5 * np.sinc((m[:, None] + m[None, :]) / 2.0)
    direct_hs_sq = float(np.sum(B0**2))
    r16 = div["records"][0]["hs_sq_iv"]
    assert abs(direct_hs_sq - float(r16.mid)) < 1e-15

    # 2. Filtered (eta = 1/4) true N = infinity coercivity D +- B_eta >= (1/4) diag(1, 2, 3, ...):
    # First check exact signed _sinc_pi_iv(k) = sin(k pi / 2) / (k pi / 2) for k = 1..6:
    for k in range(1, 7):
        got_s = _sinc_pi_iv(k)
        ref_s = mp.sin(k * mp.pi / 2) / (k * mp.pi / 2)
        assert abs(float(got_s.mid) - float(ref_s)) < 1e-15
    cert = certify_p06_filtered_chiral_continuum(
        kappa=Fraction(1, 2), gamma_pair=Fraction(1, 2), eta=Fraction(1, 4), target_floor=Fraction(1, 4), n_resolved=10
    )
    assert cert["certified"] is True
    assert cert["minus_cert"]["iv_cholesky"]["certified"] is True
    assert cert["minus_cert"]["rational_ldlt"]["certified"] is True
    assert cert["plus_cert"]["iv_cholesky"]["certified"] is True
    assert cert["plus_cert"]["rational_ldlt"]["certified"] is True
    # Because B_{12} = gamma e^{-3 eta} (-2 / (3 pi)) < 0, D - B has larger (1,2) coupling than D + B:
    assert cert["minus_cert"]["rational_ldlt"]["min_pivot"] < cert["plus_cert"]["rational_ldlt"]["min_pivot"]
    assert mp.mpf("0.49") < cert["tau_tail_lower"] < mp.mpf("0.50")
    assert cert["b_tt_norm_upper"] < mp.mpf("1e-3")

    # Negative control: requesting target_floor = 0.55 > tail limit 1 - kappa = 0.50 MUST FAIL on tail margin!
    cert_bad = certify_p06_filtered_chiral_continuum(
        kappa=Fraction(1, 2), gamma_pair=Fraction(1, 2), eta=Fraction(1, 4), target_floor=Fraction(55, 100), n_resolved=10
    )
    assert cert_bad["certified"] is False
    assert cert_bad["minus_cert"]["reason"] == "tail_margin_nonpositive"

    # 3. Romero P06 concentration scaling Delta E_0(c, eta) = Theta(c / eta):
    scaling = p06_vacuum_shift_scaling(eta_values=(0.2, 0.1, 0.05, 0.025), kappa=0.0, gamma_pair=0.5, c_strength=1.0, n_modes=120)
    # Delta E_0 increases monotonically as eta decreases, while eta * Delta E_0 stabilizes to a positive O(1) constant!
    deltas = [x["delta_e0"] for x in scaling]
    prods = [x["eta_times_delta_e0"] for x in scaling]
    assert all(deltas[i + 1] > 1.7 * deltas[i] for i in range(len(deltas) - 1))
    assert 0.0005 < prods[0] < prods[-1] < 0.003
    # Rescaling c -> c * eta^2 (so c / eta -> 0) drives Delta E_0 -> 0:
    vanishing = [
        p06_vacuum_shift_scaling(eta_values=(eta,), c_strength=eta * eta, n_modes=80)[0]["delta_e0"]
        for eta in (0.2, 0.1, 0.05)
    ]
    assert vanishing[2] < vanishing[1] < vanishing[0]


def test_int64_ozaki_split_gram_certificate_on_j05_pincer_and_overflow_trap():
    """Verify exact int64 Ozaki-split Gram on J05 pincer duals and demonstrate naive int64 overflow."""
    # 1. Demonstrate naive int64 overflow trap vs exact Ozaki-split Gram:
    # Entries ~ 3 * 10^9 so X^T X ~ 1.3 * 10^19 in (2^63, 2^64) wraps negative in naive int64!
    big_X = [
        [3_000_000_003, -2_000_000_001],
        [2_000_000_007, 3_000_000_009],
    ]
    naive_int64 = np.array(big_X, dtype=np.int64).T @ np.array(big_X, dtype=np.int64)
    # Naive int64 wraps around to a NEGATIVE diagonal entry on a strictly positive Gram matrix!
    assert int(naive_int64[0, 0]) < 0
    oz_big = ozaki_gram_exact(big_X, slice_bits=20)
    assert oz_big["num_slices"] == 2
    assert oz_big["overflow_bound"] < oz_big["int64_max"]
    assert oz_big["max_slice_prod_abs"] <= oz_big["overflow_bound"]
    # Compare bit-for-bit against exact Python arbitrary-precision integer matrix product:
    expected_big = [
        [sum(big_X[k][i] * big_X[k][j] for k in range(2)) for j in range(2)]
        for i in range(2)
    ]
    assert oz_big["gram"] == expected_big
    assert oz_big["gram"][0][0] > 0 and oz_big["gram"][1][1] > 0

    # Overflow guard must reject unsafe slice_bits:
    with pytest.raises(ValueError):
        ozaki_split_int64(big_X, slice_bits=32)

    # 2. Certify Audit 25's exact rational 2x2 J05 pincer dual (alpha = 16/25, t = 25/169 -> 1089/4225):
    # x = (12/13, 5/13), Q = diag(1, 0), multiplier = 154/169.
    # Negative eigenvalue of D = x x^T - (154/169) Q is -50/169? Let's verify exact eigenvector b = (4/5, -3/5):
    # D b = (x.b) x - (154/169) (4/5, 0) = (33/65)(12/13, 5/13) - (616/845, 0)
    #     = (396/845 - 616/845, 165/845) = (-220/845, 165/845) = (-55/169) * (4/5, -3/5)!
    # Wait: negative eigenvalue is neg = -55/169, so M_minus = (55/169) b b^T!
    # Notice sqrt(55/169) is irrational, so write M_minus = U^T U with rational rank-2 or exact scaled rows?
    # EVEN BETTER: 55 = 7^2 + 2^2 + 1^2 + 1^2 (Lagrange four-square theorem! 49 + 4 + 1 + 1 = 55!!),
    # so U has 4 exact rational rows [c_k * (4/65), c_k * (-3/65)] for c_k in (7, 2, 1, 1)!!
    # Check: sum c_k^2 * (1/13)^2 * (4/5, -3/5)^T(4/5, -3/5) = (55/169) b b^T EXACTLY IN Q!!
    x2 = [Fraction(12, 13), Fraction(5, 13)]
    U2 = [[Fraction(c * 4, 65), Fraction(-c * 3, 65)] for c in (7, 2, 1, 1)]
    c2 = certify_j05_pincer_gram_ozaki(
        x_vec=x2, head_rank=1, alpha=Fraction(16, 25), multiplier=Fraction(154, 169), gram_factor_rows=U2
    )
    assert c2["certified"] is True
    assert c2["M_plus_psd"] is True
    assert c2["M_plus_rank"] == 1
    assert c2["trace_M_minus"] == Fraction(55, 169)
    assert c2["pincer_bound"] == Fraction(1089, 4225)
    assert c2["leakage"] == Fraction(25, 169)
    # Exact match with mpmath.iv J05 pincer formula:
    f_iv = j05_pincer_minimum_reading_iv(Fraction(16, 25), Fraction(25, 169))
    exact_1089 = mp.mpf(1089) / 4225
    assert f_iv.a <= exact_1089 <= f_iv.b

    # 3. Multi-block d = 4 (head_rank = 2) J05 pincer dual with wide denominator forcing multi-slice Ozaki:
    # Embed the exact same plane into R^4 via orthogonal unit head vector e_h = (3/5, 4/5, 0, 0)
    # and unit tail vector e_t = (0, 0, 5/13, 12/13), so x = (12/13) e_h + (5/13) e_t!
    # Also multiply/divide denominator by a prime factor 99991 so U_int exceeds 2^20 and triggers 2-slice Ozaki!
    e_h = [Fraction(3, 5), Fraction(4, 5), Fraction(0), Fraction(0)]
    e_t = [Fraction(0), Fraction(0), Fraction(5, 13), Fraction(12, 13)]
    x4 = [Fraction(12, 13) * e_h[i] + Fraction(5, 13) * e_t[i] for i in range(4)]
    b4 = [Fraction(4, 5) * e_h[i] - Fraction(3, 5) * e_t[i] for i in range(4)]
    # Exact 4-square split of 55/169 = (49 + 4 + 1 + 1)/169 with extra rational split 7 = 700001/100000 - 1/100000
    # -> use exact 5-row factor with large common denominator 100003 * 65 * 13 > 2^26 (multi-slice Ozaki!):
    big_p = 100003
    # Split 49 = (7*big_p)^2 / big_p^2 -> just split one row as two equal half-scaled? Better:
    # 55 * big_p^2 = (7*big_p)^2 + (2*big_p)^2 + big_p^2 + big_p^2, wait: Fraction simplifies common factors!
    # To force non-simplifying large denominator in U_frac: split 1 = (1/p) + ((p-1)/p) in squared weights?
    # Use Pythagorean triple: (3/5)^2 + (4/5)^2 = 1, and (200/29009)^2 + ... simpler:
    # (u^2 - v^2)^2 + (2 u v)^2 = (u^2 + v^2)^2 with u = 200, v = 13 => u^2+v^2 = 40169 (coprime to 65!)
    # Replace the c = 1 row by two rows with weights (u^2-v^2)/(u^2+v^2) and (2uv)/(u^2+v^2)!
    u_py, v_py = 200, 13
    hyp = u_py * u_py + v_py * v_py  # 40169
    leg1, leg2 = u_py * u_py - v_py * v_py, 2 * u_py * v_py
    assert leg1 * leg1 + leg2 * leg2 == hyp * hyp
    weights_b4 = [
        Fraction(7, 13),
        Fraction(2, 13),
        Fraction(1, 13),
        Fraction(leg1, 13 * hyp),
        Fraction(leg2, 13 * hyp),
    ]
    U4 = [[w * b4[i] for i in range(4)] for w in weights_b4]
    c4 = certify_j05_pincer_gram_ozaki(
        x_vec=x4, head_rank=2, alpha=Fraction(16, 25), multiplier=Fraction(154, 169), gram_factor_rows=U4, slice_bits=20
    )
    assert c4["certified"] is True
    assert c4["ozaki"]["num_slices"] >= 2
    assert c4["pincer_bound"] == Fraction(1089, 4225)
    assert c4["M_plus_rank"] == 1

    # Negative control: shrinking M_minus slightly breaks M_plus >= 0 (must fail certification!):
    U2_weak = [[val * Fraction(9, 10) for val in row] for row in U2]
    c2_bad = certify_j05_pincer_gram_ozaki(
        x_vec=x2, head_rank=1, alpha=Fraction(16, 25), multiplier=Fraction(154, 169), gram_factor_rows=U2_weak
    )
    assert c2_bad["certified"] is False
    assert c2_bad["M_plus_psd"] is False
