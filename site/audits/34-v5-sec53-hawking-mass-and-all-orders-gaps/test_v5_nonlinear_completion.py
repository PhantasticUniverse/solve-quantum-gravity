"""Pytest Layer 1 witnesses for arXiv:2611.34924v5 App. D.3 exact classical identities (D.50)-(D.67)."""

from __future__ import annotations

import sympy as sp

from v5_nonlinear_completion import (
    clock_jensen_d50_symbolic,
    completion_of_squares_d65_symbolic,
    hyperbolic_shear_d51_d52_symbolic,
    linearized_d66_d67_symbolic,
    numerical_2d_curved_d65_check,
)


def test_v5_d50_d51_d52_clock_jensen_and_hyperbolic_shear_identities():
    """Verify (D.50) nonlinear clock Jensen bound and (D.51)-(D.52) SL(2,R)/SO(2) shear identities."""
    d50 = clock_jensen_d50_symbolic()
    assert d50["arg_diff"] == 0

    hyp = hyperbolic_shear_d51_d52_symbolic()
    assert hyp["kappa_plus_diff"] == 0
    assert hyp["kappa_even_diff"] == 0
    assert hyp["d52_diff"] == sp.zeros(2, 2)
    assert hyp["det_q_finite"] == 1

    # Verify strict positivity enhancement sinh(r)/r > 1 and sinh(2r)/(2r) > 1 for r > 0
    r_val = sp.Rational(3, 4)
    kappa_curved = float(hyp["kappa_plus"].subs({hyp["r"]: r_val, hyp["a"]: 0, hyp["b"]: 1, hyp["v"]: 1}))
    kappa_flat = 0.25  # (v/8) * 2 b^2 at v=1, b=1
    assert kappa_curved > kappa_flat * 1.19
    a_perp = float((sp.sinh(2 * r_val) / (2 * r_val)).evalf())
    assert a_perp > 1.41


def test_v5_d62_to_d67_exact_nonlinear_completion_of_squares_and_boundary_cancellation():
    """Verify exact 2D (D.65) completion-of-squares (symbolic & curved 2D numerics) and (D.66)-(D.67)."""
    d65 = completion_of_squares_d65_symbolic()
    assert d65["tr_sig"] == 0
    assert d65["matrix_sq_diff"] == sp.zeros(2, 2)
    assert d65["d65_residual"] == 0

    # Independent non-diagonal 2D (v, phi) curved unimodular metric test of (D.65)
    num = numerical_2d_curved_d65_check(eps=0.25, n_v=800, n_phi=64)
    assert num["max_mu"] > 0.34  # genuinely nonlinear curved shear
    assert abs(num["lhs"]) > 0.31 and abs(num["lhs"]) < 0.32  # non-trivial nonzero Hawking mass flux
    assert num["rel_err"] < 1e-6
    # Verify independent Christoffel Ricci scalar matches R[qbar] - 2 = 2 d_phi Z^0 (kills div_sig sign flips)
    assert num["ricci_max_err"] < 1e-5
    # Verify interior non-diagonal |Y|_{qbar}^2 quadratic form consistency (where q01 != 0)
    assert num["y_mid_ip"] > 0.01 and num["y_mid_diff"] < 1e-14
    # Verify O(dv^2) quadratic convergence under mesh refinement (400 -> 800 shrinks error by ~4x)
    num_coarse = numerical_2d_curved_d65_check(eps=0.25, n_v=400, n_phi=64)
    assert num["abs_err"] < 0.27 * num_coarse["abs_err"]

    lin = linearized_d66_d67_symbolic()
    assert lin["d66_diff"] == 0
    assert lin["d67_line1_diff"] == 0
    for j_val in (2, 3, 4):
        assert lin[f"j{j_val}_grad_ratio_diff"] == 0
        assert lin[f"j{j_val}_d67_line2_diff"] == 0
