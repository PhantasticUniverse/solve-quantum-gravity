"""Pytest witnesses for Audit 14 (C10), part 3: second-order Einstein-tensor identities of Sec. 6.2.

arXiv:2611.34924v1, Eqs. (6.4) p. 52, (6.9a)-(6.13) p. 53 and (6.15) p. 54.  E1 and E2 are the exact
first and second derivatives of the full nonlinear E_ab = G_ab + Lambda g_ab (jet expansion in
``einstein_expansion.py``), with the (6.11) convention E[g0 + eps h] = eps E1[h] + eps^2 E2[h, h] + O(eps^3).
"""

from __future__ import annotations

import sympy as sp

from einstein_expansion import (
    KOTTLER_SIGMA,
    KWAVE,
    OMEGA,
    background_divergence,
    brinkmann_mode,
    is_zero_matrix,
    kottler_ensemble_perturbation,
    kottler_exact_einstein,
    kottler_offshell_perturbation,
    kottler_pair,
    kottler_run,
    kottler_variations,
    minkowski_expansion,
    minkowski_tt_pair,
    offshell_mode,
    second_order_bianchi_split,
)


def test_eq_6_12_second_variation_identity_on_exact_kottler_family():
    """(6.12) on the exact two-parameter Kottler family g(M, s) (mass and radial translation, symbolic M and
    Lambda): E[g(M, s)] = 0, E1[h_M] = E1[h_s] = 0 and E1[d'd g] = -2 E2[dg, d'g] for (M,M), (M,s), (s,s), with
    every E2 and E1[d'd g] nonzero; E2[h_M, h_s] equals the polarisation of the eps^2 coefficient."""
    assert is_zero_matrix(kottler_exact_einstein())
    var = kottler_variations()
    pair = kottler_pair()
    E1, E2 = pair["E1"], pair["E2"]
    assert is_zero_matrix(E1[0]) and is_zero_matrix(E1[1])
    second = kottler_run([var["h_MM"], var["h_Ms"], var["h_ss"]], max_order=1)["E1"]
    for k, key in enumerate([(0, 0), (0, 1), (1, 1)]):
        assert is_zero_matrix(second[k] + 2 * E2[key])
        assert not is_zero_matrix(E2[key])
        assert not is_zero_matrix(second[k])
    summed = kottler_run([(var["h_M"] + var["h_s"]).applyfunc(sp.cancel)])["E2"][(0, 0)]
    assert is_zero_matrix(summed - E2[(0, 0)] - E2[(1, 1)] - 2 * E2[(0, 1)])


def test_eq_6_13_gaussian_ensemble_backreaction_on_kottler_cancels_at_sigma2():
    """(6.9a) + (6.12) -> (6.13) on Kottler with covariance sigma^2 Sigma over (M, s): for gbar = g0 + sigma^2 X,
    X = (1/2) Sigma^{IJ} d_I d_J g, the sigma^2 coefficient E1[X] + Sigma^{IJ} E2[h_I, h_J] of E[gbar] + <E2[h,h]>_G
    vanishes exactly, and the sigma^4 coefficient E2[X, X] is nonzero (the truncated mean is used, not the full
    Gaussian average)."""
    pair = kottler_pair()
    source = sp.zeros(4, 4)
    for i in range(2):
        for j in range(2):
            source += KOTTLER_SIGMA[i, j] * pair["E2"][(i, j)]
    assert not is_zero_matrix(source)
    run = kottler_run([kottler_ensemble_perturbation()])
    assert is_zero_matrix(run["E1"][0] + source)
    assert not is_zero_matrix(run["E2"][(0, 0)])


def test_eq_6_15_bianchi_conservation_on_kottler_and_offshell_countermodel():
    """(6.15) on Kottler: the eps^2 part of nabla_g . E[g] vanishes identically; with E[g0] = E1[h] = 0 the cross
    terms vanish and nabla_0 . E2[h_I, h_J] = 0 for (M,M), (M,s), (s,s).  For the off-shell h = diag(r^-2, 0, 0, 0),
    E1[h] != 0, nabla_0 . E2[h, h] != 0 and it equals minus the cross terms built from E1[h]."""
    pair = kottler_pair()
    split = pair["bianchi"]
    assert all(sp.simplify(v) == 0 for v in split["full_order2"])
    assert all(sp.simplify(v) == 0 for v in split["cross_order2"])
    for key in [(0, 0), (0, 1), (1, 1)]:
        div = background_divergence(pair["E2"][key], pair["jets"], sp.cancel)
        assert all(sp.simplify(d) == 0 for d in div)
    off = kottler_run([kottler_offshell_perturbation()])
    assert not is_zero_matrix(off["E1"][0])
    split_off = second_order_bianchi_split(off, sp.cancel)
    assert all(sp.simplify(v) == 0 for v in split_off["full_order2"])
    div_off = background_divergence(off["E2"][(0, 0)], off["jets"], sp.cancel)
    assert sp.simplify(div_off[1]) != 0
    a0 = off["params"][0]
    for d, c in zip(div_off, split_off["cross_order2"]):
        assert sp.simplify(d * a0**2 + c) == 0


def test_eq_6_15_tt_graviton_source_conserved_and_modified_dispersion_breaks_it():
    """(6.15) for gravitons on Minkowski: two TT plane waves with generic cubic profiles along z and (3/5, 0, 4/5) are on
    shell, every E2 bilinear is nonzero, and d^a <E2_ab>_Sigma = 0 for a symbolic (finite) covariance Sigma over the
    pair; for a TT mode F(omega t - k z) e_+ (modified dispersion), E1 and d^a E2_ab are nonzero multiples of
    omega^2 - k^2 and the divergence equals minus the E1 cross terms.  Off-shell modes need not break (6.15): the
    Brinkmann mode x^2 du^2 has E1 = -du du but E2 = 0."""
    run = minkowski_tt_pair()
    w = run["waves"]
    assert w["n2"].dot(w["n2"]) == 1
    assert (w["e_cross"][1:, 1:] * w["n2"][1:, 0]).applyfunc(sp.expand) == sp.zeros(3, 1)
    assert w["e_cross"].trace() == 0
    E1, E2 = run["E1"], run["E2"]
    assert is_zero_matrix(E1[0]) and is_zero_matrix(E1[1])
    s11, s12, s22 = sp.symbols("s11 s12 s22", real=True)
    avg = s11 * E2[(0, 0)] + 2 * s12 * E2[(0, 1)] + s22 * E2[(1, 1)]
    for key in [(0, 0), (0, 1), (1, 1)]:
        assert not is_zero_matrix(E2[key])
    div = background_divergence(avg, run["jets"], sp.expand)
    assert all(sp.expand(d) == 0 for d in div)
    assert all(sp.expand(v) == 0 for v in run["bianchi"]["full_order2"])
    off = minkowski_expansion([offshell_mode()])
    e1 = off["E1"][0]
    assert not is_zero_matrix(e1)
    assert is_zero_matrix(e1.subs(OMEGA, KWAVE))
    for v in e1:
        assert sp.rem(sp.Poly(sp.expand(v), OMEGA), sp.Poly(OMEGA**2 - KWAVE**2, OMEGA)).is_zero
    div_off = background_divergence(off["E2"][(0, 0)], off["jets"], sp.expand)
    assert sp.expand(div_off[0]) != 0
    for d in div_off:
        assert sp.expand(d.subs(OMEGA, KWAVE)) == 0
        assert sp.rem(sp.Poly(sp.expand(d), OMEGA), sp.Poly(OMEGA**2 - KWAVE**2, OMEGA)).is_zero
    split = second_order_bianchi_split(off, sp.expand)
    a0 = off["params"][0]
    for d, c in zip(div_off, split["cross_order2"]):
        assert sp.expand(d * a0**2 + c) == 0
    bk = minkowski_expansion([brinkmann_mode()])
    du = sp.Matrix([1, 0, 0, -1])
    assert is_zero_matrix(bk["E1"][0] + du * du.T)
    assert is_zero_matrix(bk["E2"][(0, 0)])
