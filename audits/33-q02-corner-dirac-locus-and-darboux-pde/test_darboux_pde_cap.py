"""Layer 1 witnesses for Part II: Certified mpmath.iv Banach-ball CAP for Eq. (A.44) & Santos hierarchy."""

from __future__ import annotations

from functools import lru_cache
import math

import numpy as np
import pytest
import sympy as sp
from mpmath import iv

from darboux_pde_cap import (
    bondi_sachs_angular_radial_coupling,
    certify_darboux_pde_cap,
    default_curved_axis_data,
    evaluate_certified_solution_at,
    evaluate_hypotenuse_canonical_pair,
    exact_identity_minus_product_int64,
    exact_int64_matmul_radix,
    geodesic_benchmark_axis_data,
    simplex_weight,
)


@lru_cache(maxsize=16)
def _cached_cap(eps_str: str, delta_str: str, degree: int, kind: str = "curved") -> dict[str, object]:
    builder = geodesic_benchmark_axis_data if kind == "geodesic" else default_curved_axis_data
    return certify_darboux_pde_cap(eps_str=eps_str, delta_str=delta_str, degree=degree, axis_builder=builder)


def test_simplex_wiener_algebra_and_bit_exact_radix_int64_matmul():
    """Verify A_nu Banach-algebra submultiplicativity, pole tail formula, and bit-exact radix-2^18 int64 matmul."""
    iv.dps = 30
    # Use exact dyadic rational nu = 17/16 = 1.0625 (zero interval width) to test exact submultiplicativity
    nu = iv.mpf(17) / iv.mpf(16)
    # 1. Exact integer Vandermonde inequality & simplex-weight submultiplicativity w_{m1+m2, n1+n2} <= w_{m1,n1} * w_{m2,n2}
    for m1 in range(5):
        for n1 in range(5):
            for m2 in range(5):
                for n2 in range(5):
                    assert math.comb(m1 + m2 + n1 + n2, m1 + m2) >= math.comb(m1 + n1, m1) * math.comb(m2 + n2, m2)
                    lhs = simplex_weight(m1 + m2, n1 + n2, nu)
                    rhs = simplex_weight(m1, n1, nu) * simplex_weight(m2, n2, nu)
                    assert lhs.b <= rhs.a * (iv.mpf(1) + iv.mpf("1e-26"))

    # 2. Exact integral-operator degree decay w_{m+1, n}/((m+1) w_{m,n}) == nu / (m + n + 1)
    for m in range(6):
        for n in range(6):
            ratio_r = (simplex_weight(m + 1, n, nu) / iv.mpf(m + 1)) / simplex_weight(m, n, nu)
            ratio_l = (simplex_weight(m, n + 1, nu) / iv.mpf(n + 1)) / simplex_weight(m, n, nu)
            expected = nu / iv.mpf(m + n + 1)
            assert abs((ratio_r - expected).mid) < 1e-28
            assert abs((ratio_l - expected).mid) < 1e-28

    # 3. Exact closed-form norm & tail of W = a / (1 - a*(tr + tl)) against direct finite summation
    a = iv.mpf("0.5")
    q = a * nu
    m_cut = 12
    w_norm = a / ((iv.mpf(1) - q) ** 2)
    w_tail = a * ((m_cut + 2) * (q ** (m_cut + 1)) - (m_cut + 1) * (q ** (m_cut + 2))) / ((iv.mpf(1) - q) ** 2)
    partial = sum((iv.mpf(k + 1) * (a ** (k + 1)) * (nu ** k) for k in range(m_cut + 1)), iv.mpf(0))
    assert abs((partial + w_tail - w_norm).mid) < 1e-27

    # 4. Bit-exact int64 radix-2^18 matrix multiplication against arbitrary-precision Python int
    rng = np.random.default_rng(20261213)
    n_dim = 18
    a_int = rng.integers(-(1 << 29), 1 << 29, size=(n_dim, n_dim), dtype=np.int64)
    b_int = rng.integers(-(1 << 29), 1 << 29, size=(n_dim, n_dim), dtype=np.int64)
    limbs = exact_int64_matmul_radix(a_int, b_int)
    for r in range(n_dim):
        for c in range(n_dim):
            exact_py = sum(int(a_int[r, k]) * int(b_int[k, c]) for k in range(n_dim))
            recon = sum(int(limbs[p][r, c]) << (18 * p) for p in range(5))
            assert exact_py == recon

    # 5. Exact identity residual 2^{2S} I - A_int J_int on an exact unimodular pair + shift perturbation
    shift = 24
    j_small = np.eye(6, dtype=np.int64) * (1 << shift)
    j_small[2, 0] = 1 << (shift - 2)
    a_small = np.eye(6, dtype=np.int64) * (1 << shift)
    a_small[2, 0] = -(1 << (shift - 2))
    # Perturb one entry of a_small by +7 so exact residual at (2, 0) is -7 * 2^shift
    a_small[2, 0] += 7
    res_int = exact_identity_minus_product_int64(a_small, j_small, shift)
    assert int(res_int[2, 0]) == -7 * (1 << shift)
    res_int[2, 0] = 0
    assert np.all(res_int == 0)

    # 6. Overflow guard triggers cleanly BEFORE matmul when limb bound >= 2^60 (k=256, c2=2^26 => 2^60)
    huge = np.full((256, 256), (1 << 62), dtype=np.int64)
    with pytest.raises(OverflowError):
        exact_int64_matmul_radix(huge, huge)


def test_darboux_pde_cap_certifies_asymmetric_curved_small_shear_solution():
    """Certify existence, uniqueness, and real-analyticity of asymmetric curved H^2 Eq. (A.44) at delta=0.15."""
    cert = _cached_cap("0.5", "0.15", 14, "curved")
    assert cert["certified"] is True
    assert cert["Z0"].b < 1e-5
    assert cert["Z0_main"].b < 1e-5 and cert["Z0_rad"].b < 1e-5
    assert cert["Z1_tot"].b < 0.40
    # Independent analytical lower floor on Z1_inf_inf (guards against illegal under-estimation of ||W||_nu):
    # column 3 has >= 2*W_norm = 2*a/(1 - a*nu)^2, so Z1_inf_inf >= (nu/(N+2)) * 2*a/(1 - a*nu)^2!
    a_iv, nu_iv = cert["a"], cert["nu"]
    w_norm_exact = a_iv / ((iv.mpf(1) - a_iv * nu_iv) ** 2)
    z1_inf_floor = (nu_iv / iv.mpf(cert["degree"] + 2)) * iv.mpf(2) * w_norm_exact
    assert cert["Z1_inf_inf"].a >= z1_inf_floor.a
    assert cert["Y0"].b < 2e-3
    assert cert["r_star"] is not None and cert["r_star"].b < 5e-3
    assert cert["p_rstar"] is not None and cert["p_rstar"].b < 0

    # Verify certified positive H^2 fibre metric E = exp(2 Z^1) > 0 and nontrivial curvature (u2*v2 != 0)
    enc_mid = evaluate_certified_solution_at(cert, iv.mpf("0.4"), iv.mpf("0.4"))
    assert enc_mid["E"].a > 0.5
    assert enc_mid["u2"].a > 0 and enc_mid["v2"].b < 0
    # Cross-check exp(2 Z^1) enclosure overlaps E enclosure strictly (consistency of E = exp(2 Z^1))
    e_from_z1 = iv.exp(2 * enc_mid["Z1"])
    assert max(float(e_from_z1.a), float(enc_mid["E"].a)) <= min(float(e_from_z1.b), float(enc_mid["E"].b))


def test_darboux_pde_cap_encloses_exact_curved_hyperbolic_geodesic_solution():
    """Certify the exact closed-form curved 2D H^2 geodesic solution lies strictly inside the Banach ball."""
    cert = _cached_cap("0.5", "0.15", 14, "geodesic")
    assert cert["certified"] is True
    assert cert["p_rstar"] is not None and cert["p_rstar"].b < 0
    assert cert["r_star"] is not None and cert["r_star"].b < 6e-3

    exact_fn = cert["axis_data"]["exact_solution_eval"]
    sample_points = [
        ("0.0", "0.0"),
        ("0.25", "0.25"),
        ("0.3", "0.7"),
        ("0.75", "0.25"),
        ("0.5", "0.5"),
    ]
    for tr_s, tl_s in sample_points:
        tr_iv, tl_iv = iv.mpf(tr_s), iv.mpf(tl_s)
        enc = evaluate_certified_solution_at(cert, tr_iv, tl_iv)
        ez1, ez2, eu1, eu2, ev1, ev2, ee = exact_fn(tr_iv, tl_iv)
        for key, exact_val in (
            ("Z1", ez1),
            ("Z2", ez2),
            ("u1", eu1),
            ("u2", eu2),
            ("v1", ev1),
            ("v2", ev2),
            ("E", ee),
        ):
            assert exact_val in enc[key], f"Exact {key} at ({tr_s}, {tl_s}) escaped certified box."
    # Verify nontrivial curvature: at (0.5, 0.5), Z1 > 0 and Z2 > 0 strictly
    enc_hyp = evaluate_certified_solution_at(cert, iv.mpf("0.5"), iv.mpf("0.5"))
    assert enc_hyp["Z1"].a > 0 and enc_hyp["Z2"].a > 0


def test_darboux_pde_cap_hypotenuse_canonical_pair_and_a47_derivative_bounds():
    """Certify Eq. (A.45b) hypotenuse pair (Q, P), outer-cut matching, symmetry, and Eq. (A.47) bounds."""
    cert = _cached_cap("0.5", "0.15", 14, "geodesic")
    assert cert["certified"] is True
    eps = cert["eps"]

    # Outer-cut identities z_R(eps) = Q(0) and z_L(eps) = Q(a)
    z_axis_eval = cert["axis_data"]["z_r_eval"]
    zr_eps = z_axis_eval(iv.mpf(1))
    hyp_0 = evaluate_hypotenuse_canonical_pair(cert, iv.mpf(0))
    hyp_1 = evaluate_hypotenuse_canonical_pair(cert, iv.mpf(1))
    assert zr_eps[0] in hyp_0["Q1"] and zr_eps[1] in hyp_0["Q2"]
    assert zr_eps[0] in hyp_1["Q1"] and zr_eps[1] in hyp_1["Q2"]

    # Single-cone symmetry Q(tr) == Q(1 - tr) and P(tr) == P(1 - tr) (overlapping certified boxes)
    hyp_a = evaluate_hypotenuse_canonical_pair(cert, iv.mpf("0.3"))
    hyp_b = evaluate_hypotenuse_canonical_pair(cert, iv.mpf("0.7"))
    for key in ("Q1", "Q2", "P1", "P2"):
        assert max(float(hyp_a[key].a), float(hyp_b[key].a)) <= min(float(hyp_a[key].b), float(hyp_b[key].b))

    # Eq. (A.47) forward derivative bound: on axes, unit-speed geodesic has |d_r Z|_g = |d_r U| = delta = 0.15,
    # so M_0 = 0.15 and Eq. (A.47) guarantees |d_r Z|_g, |d_l Z|_g <= M_0 / eps^2 = 0.15 / 0.25 = 0.60!
    m0_over_eps2 = iv.mpf("0.15") / (eps ** 2)
    for tr_s in ("0.0", "0.25", "0.5", "0.75", "1.0"):
        hyp = evaluate_hypotenuse_canonical_pair(cert, iv.mpf(tr_s))
        assert hyp["norm_dr"].b <= m0_over_eps2.a
        assert hyp["norm_dl"].b <= m0_over_eps2.a
        assert hyp["norm_dr"].a > 0

    # Curved H^2 fibre metric E = exp(2 Z^1) check on moderate-shear asymmetric solution (delta = 0.30, N = 16):
    # Verify P_2 and |d_r Z|_g strictly include E != 1 (disjoint from flat-metric formulas dropping E)!
    c_mod = _cached_cap("0.5", "0.30", 16, "curved")
    tr_mid = iv.mpf("0.5")
    sol_mod = evaluate_certified_solution_at(c_mod, tr_mid, tr_mid)
    hyp_mod = evaluate_hypotenuse_canonical_pair(c_mod, tr_mid)
    a_mod, eps_mod = c_mod["a"], c_mod["eps"]
    assert sol_mod["E"].a > 1.35
    p2_flat = (eps_mod ** 2) * (sol_mod["u2"] + sol_mod["v2"]) / a_mod
    # Disjointness of curved P_2 from flat P_2 (kills dropping E in P_2)
    assert hyp_mod["P2"].b < p2_flat.a or hyp_mod["P2"].a > p2_flat.b
    # Disjointness of curved |d_r Z|_g from Euclidean norm (kills dropping E in norm_dr)
    dr_z1_mod, dr_z2_mod = sol_mod["u1"] / a_mod, sol_mod["u2"] / a_mod
    norm_dr_flat = iv.sqrt(dr_z1_mod ** 2 + dr_z2_mod ** 2)
    assert hyp_mod["norm_dr"].a > norm_dr_flat.b


def test_darboux_pde_cap_moderate_shear_certification_and_large_shear_breakdown():
    """Map certified small/moderate shear existence (delta=0.15, 0.30) vs large-shear breakdown (delta=0.65)."""
    c_small = _cached_cap("0.5", "0.15", 14, "curved")
    c_mod = _cached_cap("0.5", "0.30", 16, "curved")
    c_large = _cached_cap("0.5", "0.65", 14, "curved")

    assert c_small["certified"] is True
    assert c_mod["certified"] is True
    assert c_large["certified"] is False

    # Nonlinear Lipschitz constant Z_2 and tail coupling Z_1 grow monotonically with shear amplitude
    assert c_small["Z2_rstar"].b < c_mod["Z2_rstar"].a
    assert c_mod["Z2_rstar"].b < c_large["Z2_rstar"].a
    assert c_small["Z1_tot"].b < c_large["Z1_tot"].a
    assert c_large["r_star"] is None and c_large["p_rstar"] is None


def test_darboux_pde_cap_rejects_inadmissible_domain_and_tightens_with_degree():
    """Verify fail-fast domain validation (a*nu < 1, nu > 1) and strict degree-refinement tightening."""
    # Outside analyticity disk of 1/(1 - a*(tr + tl)): eps = 0.5 => a = 0.5, nu = 2.1 gives a*nu = 1.05 >= 1
    with pytest.raises(ValueError):
        certify_darboux_pde_cap(eps_str="0.5", delta_str="0.15", degree=8, nu_str="2.1")
    with pytest.raises(ValueError):
        certify_darboux_pde_cap(eps_str="0.5", delta_str="0.15", degree=8, nu_str="0.95")

    # Increasing truncation degree N = 14 -> 16 strictly tightens Y_0, Z_1, and certified radius r_*
    c14 = _cached_cap("0.5", "0.15", 14, "curved")
    c16 = _cached_cap("0.5", "0.15", 16, "curved")
    assert c14["certified"] is True and c16["certified"] is True
    assert c16["Y0"].b < c14["Y0"].a * 0.5
    assert c16["Z1_tot"].b < c14["Z1_tot"].a
    assert c16["r_star"].b < c14["r_star"].a * 0.5


def test_santos_bondi_sachs_second_radial_and_angular_regularity_obstruction():
    """Verify full 4D Bondi-Sachs R_xx principal coupling requires d_r^2 q_AB and full angular gradients."""
    t_s, r_s, x_s, y_s = sp.symbols("t r x y", real=True)
    f_fn = sp.Function("F", real=True)(t_s, r_s, x_s, y_s)
    v1_fn = sp.Function("V1", real=True)(t_s, r_s, x_s, y_s)
    q11 = sp.Function("q11", positive=True)(t_s, r_s, x_s, y_s)
    q22 = sp.Function("q22", positive=True)(t_s, r_s, x_s, y_s)

    bs = bondi_sachs_angular_radial_coupling()
    # Exact principal coefficients of R_{xx} in App. B.1 Eq. (B.1) Bondi-Sachs coordinates:
    assert bs["coeff_dt_dr_q11"] == 1
    assert sp.simplify(bs["coeff_dr2_q11"] + f_fn / 2) == 0
    assert sp.simplify(bs["coeff_dr_dx_q11"] + v1_fn) == 0
    assert sp.simplify(bs["coeff_dx2_q22"] + 1 / (2 * q22)) == 0
    assert sp.simplify(bs["coeff_dy2_q11"] + 1 / (2 * q22)) == 0
    assert sp.simplify(bs["coeff_dr_dx_v1"] + q11) == 0

    # Commuting angular derivative d_x with the radial transport operator L = d_t - (F/2) d_r - V^1 d_x
    # generates nonzero coefficients of d_r^2 q_11 and d_r d_x q_11 whenever d_x F != 0 or d_x V^1 != 0,
    # directly corroborating Santos arXiv:2612.00157v1's need for second radial + full angular derivatives.
    assert sp.simplify(bs["dx_comm_coeff_dr2"] + sp.diff(f_fn, x_s) / 2) == 0
    assert sp.simplify(bs["dx_comm_coeff_drdx"] + sp.diff(v1_fn, x_s)) == 0
