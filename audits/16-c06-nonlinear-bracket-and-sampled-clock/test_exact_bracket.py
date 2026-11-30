"""Pytest witnesses for Audit 16 (C06 / T01), Part I.1: the exact nonlinear bracket Omega = iota^* dTheta.

arXiv:2611.34924v1, Eqs. (3.42a-c), (3.45), (4.21a-c), (A.13)-(A.15), (A.34)-(A.36); Audit 08's Galerkin basis and
normalisation (Omega_0 = 2 kappa T).  Sign: Omega = d alpha with alpha = p dz, Pi = +Omega^{-1}, {q, p} = +1, as in
Chandrasekaran (A.36) (Audit 08 used -Omega^{-1}).  Base loops are fixed deterministic coefficient vectors; vacuum
samples use a fixed seed.
"""

from __future__ import annotations

import math

import numpy as np

from exact_bracket import (
    ExactGalerkin,
    bracket_vs_closed_form,
    canonical_pair_bracket,
    demo_loop_coefficients,
    holonomy_three_ways,
    jacobiator,
    sgn_kernel_pairing,
    symbolic_target_and_omega,
    vacuum_kernel_statistics,
    wrap_angle,
)


def test_exact_presymplectic_structure_symbolic():
    """det q_bar = 1, g = diag(1, e^{2z1}) with K = -1, Gamma^1_22 = -e^{2z1}, Gamma^2_12 = 1; (3.42c) integrand
    = (1/2) g(zdot, dz); d alpha equals the covariant (A.14) integrand v^2 [g(nabla_v d1, d2) - (1 <-> 2)] pointwise,
    with explicit cross term 2 e^{2z1} zdot^2 dz1 ^ dz2; with Y = v dz it is g(nabla Y1, Y2) - (1 <-> 2); the frame
    rotating by theta' = -e^{z1} zdot^2 is parallel and orthonormal; the bracket kernel factors are cos, e^{-z1} sin,
    e^{-z1} sin, e^{-z1-z1'} cos of the angle difference; d(e^{z1} dz2) = sqrt(det g) dz1 ^ dz2."""
    s = symbolic_target_and_omega()
    assert s["gaussian_curvature"] == -1
    assert str(s["christoffel_1_22"]) == "-exp(2*s1)" and s["christoffel_2_12"] == 1
    flags = {k: v for k, v in s.items() if isinstance(v, bool)}
    assert len(flags) == 10 and all(flags.values()), flags


def test_exact_galerkin_omega_reduces_to_audit08_at_zero_and_first_order():
    """Omega(0) equals Audit 08's Omega_0 = 2 kappa T, T_mn = 2mn(1 - (-1)^{m+n})/(n^2 - m^2), in both polarisation
    blocks; Omega(c) - Omega_0 - Omega_1(c) is O(c^2) (ratio ~4 per halving of the amplitude), so Audit 08's
    first-order cross bracket is the exact first-order term; at an O(1) loop Omega differs from Omega_0 by O(1)."""
    m, kappa = 8, 0.7
    mod = ExactGalerkin(m, kappa)
    a, b = np.meshgrid(np.arange(1, m + 1.0), np.arange(1, m + 1.0), indexing="ij")
    with np.errstate(divide="ignore", invalid="ignore"):
        T = np.where(a != b, 2 * a * b * (1 - (-1.0) ** (a + b)) / (b * b - a * a), 0.0)
    o0 = mod.omega(np.zeros(2 * m))
    assert np.abs(o0[:m, :m] - 2 * kappa * T).max() < 1e-10 and np.abs(o0[m:, m:] - 2 * kappa * T).max() < 1e-10
    assert np.abs(o0[:m, m:]).max() == 0
    c = demo_loop_coefficients(m)
    errs = [np.abs(mod.omega(s * c) - o0 - mod.omega_first_order(s * c)).max() for s in (0.1, 0.05, 0.025)]
    assert 3.6 < errs[0] / errs[1] < 4.6 and 3.6 < errs[1] / errs[2] < 4.4
    assert np.abs(mod.omega(c) - o0).max() > 0.5 * np.abs(o0).max()


def test_jacobi_identity_holds_exactly_and_fails_without_cross_term():
    """Jacobiator of Pi(c) = +Omega(c)^{-1} from central differences of Pi alone: < 1e-5 relative for the exact form
    (O(1) loop, small loop), but O(1) when the cross term 2 e^{2z1} zdot^2 dz1 ^ dz2 is dropped while keeping e^{2z1}
    in the dz2 block, even at the spherical background c = 0: the cross bracket is forced by consistency.  (Jacobi is
    quadratic in Pi, so it cannot see the overall sign; that is pinned by the canonical-pair witness.)"""
    mod = ExactGalerkin(8, 1.0)
    c = demo_loop_coefficients(8)
    for cc in (c, 0.1 * c):
        assert jacobiator(mod, cc)["relative"] < 1e-5
    for cc in (c, np.zeros_like(c)):
        assert jacobiator(mod, cc, drop_cross=True)["relative"] > 0.5


def test_galerkin_bracket_converges_to_parallel_propagator_closed_form():
    """Admissible (frame-mean-zero) smearings: the exact Galerkin bracket converges, with its sign, to the closed form
    -(1/(2 kappa)) int f~_a int_0^u h~_a = +1/(8 pi kappa) = +0.0397887 and to Chandrasekaran's (A.36) transport kernel
    -(1/(4 kappa)) sgn(u - u') integrated directly (errors fall with M = 16, 32, 64 to < 1e-5 relative) on loops with
    holonomy -8.93 rad (amp 1) and -1.256 rad (amp 0.5); the linear Omega_0 bracket of the same differentials is
    -0.0331 (wrong sign) and +0.0778 (factor 2): an O(1) nonlinear correction."""
    for amp, hol in ((1.0, -8.93157), (0.5, -1.25566)):
        res = [bracket_vs_closed_form(m, amp=amp) for m in (16, 32, 64)]
        err = [abs(r["exact_galerkin"] / r["closed_form"] - 1) for r in res]
        assert err[2] < err[1] < err[0] and err[2] < 1e-5
        assert abs(res[2]["closed_form"] - 1 / (8 * math.pi)) < 1e-12
        assert abs(res[2]["a36_kernel"] / res[2]["closed_form"] - 1) < 1e-12
        assert max(abs(x) for x in res[2]["frame_means"]) < 1e-12
        assert abs(res[2]["holonomy_angle"] - hol) < 1e-4
        assert abs(res[2]["linear_omega0"] / res[2]["closed_form"] - 1) > 0.9
    assert res[2]["exact_galerkin"] > 0 and bracket_vs_closed_form(64, amp=1.0)["linear_omega0"] < -0.03


def test_poisson_sign_canonical_pair_and_a36_kernel_on_admissible_smearings():
    """The overall sign of Pi, which Jacobi cannot see: for alpha = p dq (Omega = dp ^ dq) the shared inverse gives
    {q, p} = +1.  At the spherical background (amp 0) and on an O(1) loop, for kappa = 1 and 0.7, the Galerkin bracket
    of admissible smearings equals +1/(8 pi kappa), the sign of (A.36)'s -sgn(v - w)/(2 K vw) with K = 2 kappa.
    Admissibility: with both ends fixed only smearings with int f~_a du = 0 have Hamiltonian vector fields (a point
    field z^a(v) does not).  If one side is admissible the bracket is fixed; for two non-admissible smearings
    (f~ = 1, h~ = u) the fixed-end form does not determine it, and the sine truncation converges to the k_d = 0
    sgn-kernel value 1/24 rather than the theta-kernel value -1/12: a regulator-selected boundary completion."""
    assert canonical_pair_bracket() == 1.0
    for kappa in (1.0, 0.7):
        for amp in (0.0, 0.5):
            r = bracket_vs_closed_form(64, amp=amp, kappa=kappa)
            assert abs(r["exact_galerkin"] * 8 * math.pi * kappa - 1) < 1e-5
            assert abs(r["a36_kernel"] * 8 * math.pi * kappa - 1) < 1e-12
    mod = ExactGalerkin(64, 1.0)

    def dform(f1):
        return np.concatenate([(mod.wu * mod.v * f1) @ mod.F, np.zeros(64)])

    pi0 = mod.poisson(np.zeros(128))
    one = np.ones_like(mod.u)
    mixed = dform(one) @ pi0 @ dform(np.sin(2 * np.pi * mod.u))  # one admissible side: fixed
    ref = -sgn_kernel_pairing(lambda u: np.stack([np.ones_like(u), 0 * u]),
                              lambda u: np.stack([np.sin(2 * np.pi * u), 0 * u])) / 4
    assert abs(mixed / ref - 1) < 1e-3 and abs(ref + 1 / (4 * math.pi)) < 1e-12
    both = dform(one) @ pi0 @ dform(mod.u)  # neither admissible
    assert abs(both * 24 - 1) < 1e-3 and abs(both + 1 / 12) > 0.1


def test_holonomy_angle_three_independent_ways():
    """theta(1) = -oint e^{z1} dz2 equals (mod 2 pi) the RK4 Christoffel transport of a vector around the closed loop
    (to 1e-7) and minus the enclosed signed hyperbolic area (winding-number quadrature, 2e-3 relative): the curvature
    -1 correction to the bracket is the holonomy."""
    for amp in (1.0, 0.5):
        h = holonomy_three_ways(amp=amp)
        assert abs(wrap_angle(h["theta_formula"] - h["theta_ode"])) < 1e-7
        assert abs(h["minus_signed_area"] / h["theta_formula"] - 1) < 2e-3


def test_vacuum_dephasing_of_exact_bracket_kernel():
    """In Audit 08's L2 vacuum (fixed seed, 1500 samples, v = 0.45, v' = 0.7) the diagonal kernel factor
    <cos(theta(v') - theta(v))> falls from 0.47 (M = 8) to 0.12 (M = 64) at s = 100 and stays above 0.85 at s = 1000:
    the exact {z1, z1} bracket is dephased by the holonomy, an O(1) effect the linear Omega_0 omits.  The exact cross
    factor e^{-z1} sin(.) has rms 0.87 - 1.27 at s = 100 (O(1), as Audit 08's first-order estimate, which it stays
    below)."""
    lo = [vacuum_kernel_statistics(m, 100.0) for m in (8, 16, 32, 64)]
    cos_lo = [r["mean_cos"] for r in lo]
    assert all(b < a for a, b in zip(cos_lo, cos_lo[1:])) and cos_lo[0] > 0.4 and cos_lo[-1] < 0.2
    assert all(0.8 < r["rms_cross_exact"] < r["rms_cross_first_order"] for r in lo)
    hi = [vacuum_kernel_statistics(m, 1000.0) for m in (8, 64)]
    assert all(r["mean_cos"] > 0.85 for r in hi)
    assert all(abs(r["rms_cross_exact"] / r["rms_cross_first_order"] - 1) < 0.1 for r in hi)
    assert math.isclose(lo[-1]["rms_angle"], 5.27, rel_tol=0.05)
