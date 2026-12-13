"""Layer 1 witnesses for Part I: Global semialgebraic & exact-integer Bareiss corner Dirac locus."""

from __future__ import annotations

import pytest
import sympy as sp

from bareiss_int import (
    bareiss_det_int,
    bareiss_pfaffian_int,
    bareiss_rank_and_minor_int,
    rational_matrix_to_scaled_int,
)
from corner_dirac_locus import (
    UltralocalDiracLocus,
    canonical_test_coframes,
    certify_sector_a_bareiss,
    certify_sector_b_bareiss,
    closed_form_gram_det,
    coframe_gram_invariants,
    corner_radiative_constraint_matrix,
    plucker_normal_covector,
    sector_b_symbolic_determinant,
    symbolic_null_cone_coframe_factorization,
    symbolic_svd_factorizations,
)


def test_bareiss_integer_determinant_rank_and_pfaffian_invariants():
    """Verify exact division-free Bareiss det, complete-pivoting rank/minor, and skew Pfaffian invariants."""
    # Non-trivial 4x4 integer matrix with zero leading (0,0) pivot to exercise row swapping
    mat_4 = [
        [0, 3, -1, 2],
        [2, -5, 4, 1],
        [-3, 2, 0, 5],
        [1, 4, -2, -3],
    ]
    det_b = bareiss_det_int(mat_4)
    det_sp = int(sp.Matrix(mat_4).det())
    assert det_b == det_sp and det_b != 0
    # Swapping two rows flips determinant sign exactly
    mat_4_swap = [mat_4[2], mat_4[1], mat_4[0], mat_4[3]]
    assert bareiss_det_int(mat_4_swap) == -det_b

    # Rank-2 rectangular 4x5 integer matrix (exact rank & certified nonzero 2x2 minor)
    rect = [
        [0, 0, 0, 0, 0],
        [2, -4, 6, 8, -2],
        [-3, 6, -9, -12, 3],
        [1, 1, 2, -1, 5],
    ]
    info = bareiss_rank_and_minor_int(rect)
    assert info["rank"] == 2
    assert info["minor_det"] != 0
    assert abs(info["minor_det"]) == abs(info["last_pivot"])

    # Exact 6x6 skew-symmetric integer matrix: Pf(A)^2 == det(A) and sign flips on simultaneous swap
    skew_6 = [
        [0, 2, -3, 1, 0, 4],
        [-2, 0, 5, -1, 3, -2],
        [3, -5, 0, 2, -4, 1],
        [-1, 1, -2, 0, 6, -3],
        [0, -3, 4, -6, 0, 5],
        [-4, 2, -1, 3, -5, 0],
    ]
    pf = bareiss_pfaffian_int(skew_6)
    det_skew = bareiss_det_int(skew_6)
    assert pf != 0 and pf * pf == det_skew
    assert det_skew == int(sp.Matrix(skew_6).det())

    # Simultaneous swap of indices (0, 1) flips Pfaffian sign
    perm = [1, 0, 2, 3, 4, 5]
    skew_6_swapped = [[skew_6[i][j] for j in perm] for i in perm]
    assert bareiss_pfaffian_int(skew_6_swapped) == -pf

    # Type safety: reject floats and non-skew matrices
    with pytest.raises(TypeError):
        bareiss_det_int([[1.0, 0], [0, 1]])  # type: ignore[list-item]
    with pytest.raises(ValueError):
        bareiss_pfaffian_int([[0, 1], [1, 0]])

    # Exact LCM denominator clearing on a rational matrix
    rmat = sp.Matrix([[sp.Rational(1, 6), sp.Rational(-2, 15)], [sp.Rational(3, 10), sp.Rational(1, 4)]])
    imat, scale = rational_matrix_to_scaled_int(rmat)
    assert scale == 60
    assert sp.Rational(bareiss_det_int(imat), scale**2) == rmat.det()


def test_ultralocal_gram_determinant_global_o4_o3_invariant_factorization():
    """Prove det(J(e)^T J(e)) = 2^26 * I_3^3 * (I_1 I_2 - I_3) globally, with Cauchy-Binet I_3 = sum N_I^2."""
    locus = UltralocalDiracLocus()
    # Orientation pin (Eq. 3.4 with eps_{0123} = +1): in time gauge e^0_a = 0, boost momenta equal
    # +2 det(e_triad) (e_triad^{-1})^c_i and rotation momenta vanish (kills Levi-Civita sign flip).
    triad = locus.tetrad[1:, :]
    time_gauge = {locus.tetrad[0, a]: 0 for a in range(3)}
    densitised = 2 * triad.det() * triad.inv()
    for k, ((i, j), c) in enumerate(locus.w_keys):
        expected = densitised[c, j - 1] if i == 0 else 0
        assert sp.simplify(locus.momentum[k].subs(time_gauge) - expected) == 0

    svd = symbolic_svd_factorizations(locus)
    assert sp.simplify(svd["det_jtj"] - svd["predicted_on"]) == 0

    coframes = canonical_test_coframes()
    for name in ("spacelike", "null", "timelike", "isotropic", "dense_int", "null_bifurcation"):
        mat = coframes[name]
        i1, i2, i3 = coframe_gram_invariants(mat)
        normal = plucker_normal_covector(mat)
        # Cauchy-Binet Plucker identity: det(e^T e) == sum_{I=0}^3 N_I(e)^2 > 0
        assert sp.simplify(i3 - (normal.T * normal)[0]) == 0
        assert i3 > 0
        # AM-GM global positivity floor: I_1 I_2 - I_3 >= 8 I_3, with equality iff isotropic
        diff_amgm = sp.simplify(i1 * i2 - 9 * i3)
        if name == "isotropic":
            assert diff_amgm == 0
        else:
            assert diff_amgm > 0

        # Verify exact match between direct integer Bareiss det(D) and closed-form invariant formula
        cert = certify_sector_a_bareiss(locus, mat)
        assert cert["det_D"] == closed_form_gram_det(mat)
        assert cert["det_D"] >= (2**29) * (i3**4)


def test_null_cone_coframe_factorization_and_on_shell_rank_drop_strata():
    """Classify all on-shell rank-drop strata of Sector A in (-n_0.ell, sqrt(q), tr(q)) via exact Bareiss."""
    locus = UltralocalDiracLocus()
    nc = symbolic_null_cone_coframe_factorization(locus)
    # Induced metric on the null cone is degenerate (g_{ll} = 0), yet det(J^T J) > 0 whenever rho_nl != 0 and det q > 0
    assert nc["induced_metric"][0, 0] == 0
    assert nc["induced_metric"][0, 1] == 0 and nc["induced_metric"][0, 2] == 0
    assert sp.simplify(nc["det_jtj"] - nc["predicted"]) == 0

    coframes = canonical_test_coframes()
    expected_strata = [
        # Non-degenerate rank-3 physical locus (all signatures + bifurcation / marginally-trapped sphere)
        ("spacelike", 12, 12, 24, True),
        ("null", 12, 12, 24, True),
        ("timelike", 12, 12, 24, True),
        ("isotropic", 12, 12, 24, True),
        ("dense_int", 12, 12, 24, True),
        ("null_bifurcation", 12, 12, 24, True),
        # Unphysical / caustic / apex rank-drop strata
        ("degenerate_null_generator", 9, 9, 18, False),
        ("degenerate_caustic_pinch", 9, 9, 18, False),
        ("degenerate_apex_collapse", 6, 6, 12, False),
        ("degenerate_zero", 0, 0, 0, False),
    ]
    for name, exp_rj, exp_rd, exp_rm, is_regular in expected_strata:
        m_mat = locus.full_24x24_matrix_at(coframes[name])
        d_mat = locus.block_d_at(coframes[name])
        assert m_mat + m_mat.T == sp.zeros(24, 24)
        assert m_mat[:12, 12:] == -d_mat.T and m_mat[12:, :12] == d_mat
        cert = certify_sector_a_bareiss(locus, coframes[name])
        assert cert["rank_J"] == exp_rj, f"{name}: rank_J"
        assert cert["rank_D"] == exp_rd, f"{name}: rank_D"
        assert cert["rank_M"] == exp_rm, f"{name}: rank_M"
        if is_regular:
            assert cert["det_D"] > 0 and cert["pf_M"] != 0
            assert cert["pf_M"] ** 2 == cert["det_D"] ** 2
        else:
            assert cert["det_D"] == 0 and cert["pf_M"] == 0
            assert cert["J_minor_det_int"] != 0 if exp_rj > 0 else cert["J_minor_det_int"] == 1


def test_off_shell_dirac_locus_complete_factorization_and_isotropic_coalescence():
    """Prove exact off-shell factorization of det(d_e Phi)|_{pi = lam P(e)} and certify isotropic coalescences."""
    locus = UltralocalDiracLocus()
    svd = symbolic_svd_factorizations(locus)
    assert sp.simplify(svd["det_d_off"] - svd["predicted_off"]) == 0

    # On an isotropic coframe (s1 = s2 = s3 = 1), Q(lam) = 2 lam^2 and shear_prod = ((lam-1)^2 - 1)^3 = lam^3 (lam-2)^3,
    # so det(D) = 2^28 * lam^5 * (lam - 3) * (lam - 2)^3!
    iso = canonical_test_coframes()["isotropic"]
    lam = sp.Symbol("lam", real=True)
    det_iso_sym = sp.factor(locus.block_d_at(iso, pi_scale=lam).det())
    assert sp.simplify(det_iso_sym - (2**28) * (lam**5) * (lam - 3) * ((lam - 2) ** 3)) == 0

    # Certify exact reduced ranks on isotropic slice via integer Bareiss:
    # lam = 0 (pi = 0): rank D = 7, rank M = 14
    # lam = 1 (on shell): rank D = 12, rank M = 24, det D = 2^29 = 536870912
    # lam = 2 (coalesced shear hypersurface, missed by Audit 18's anisotropic samples): rank D = 9, rank M = 18
    # lam = 3 (universal Euler dilatation locus): rank D = 11, rank M = 22
    expected_iso = [
        (0, 7, 14, 0),
        (1, 12, 24, 2**29),
        (2, 9, 18, 0),
        (3, 11, 22, 0),
    ]
    for lval, exp_rd, exp_rm, exp_det in expected_iso:
        cert = certify_sector_a_bareiss(locus, iso, pi_scale=sp.Integer(lval))
        assert cert["rank_D"] == exp_rd
        assert cert["rank_M"] == exp_rm
        assert cert["det_D"] == exp_det


def test_off_shell_anisotropic_shear_and_quadratic_hypersurfaces_bareiss():
    """Certify every rational off-shell rank-drop hypersurface on diag(2, 1, 1) including Q(lam)=0 at lam=3/4."""
    locus = UltralocalDiracLocus()
    aniso = sp.Matrix([[0, 0, 0], [2, 0, 0], [0, 1, 0], [0, 0, 1]])
    # Two shear factors can vanish with the Euler factor. Rank 22 at
    # lambda=3 is generic, but fails for this full-rank off-shell coframe.
    intersection = sp.zeros(1, 3).col_join(sp.diag(1, 2, 2))
    cert = certify_sector_a_bareiss(locus, intersection, pi_scale=sp.Integer(3))
    assert (cert["rank_D"], cert["rank_M"]) == (9, 18)
    assert locus.block_d_at(intersection, 3).rank() == 9
    assert locus.full_24x24_matrix_at(intersection, 3).rank() == 18

    # Here I_1 = 6, I_2 = 9, I_3 = 4 => Q(lam) = 8 lam^2 + 18(lam - 1) = 2(4 lam - 3)(lam + 3)
    # Shear roots: lam = 1 +/- 1/2 in {1/2, 3/2} (each multiplicity 2) and 1 +/- 4 in {-3, 5}.
    # Euler root: lam = 3.
    expected = [
        (sp.Integer(1), 12, 24, True),             # on-shell regular
        (sp.Rational(3, 4), 11, 22, False),        # exact positive root of quadratic Q(lam) = 0 inside (0, 1)
        (sp.Rational(1, 2), 10, 20, False),        # shear hypersurface lam = 1 - s3^2/(s1 s2) (mult 2)
        (sp.Rational(3, 2), 10, 20, False),        # shear hypersurface lam = 1 + s3^2/(s1 s2) (mult 2)
        (sp.Integer(3), 11, 22, False),            # Euler dilatation hypersurface
        (sp.Integer(5), 11, 22, False),            # shear hypersurface lam = 1 + s1^2/(s2 s3)
        (sp.Integer(-3), 10, 20, False),           # intersection of shear lam = 1 - s1^2/(s2 s3) & Q(lam) = 0
        (sp.Integer(2), 12, 24, True),             # regular off-shell point (not on any hypersurface for (2,1,1))
    ]
    for lval, exp_rd, exp_rm, is_reg in expected:
        cert = certify_sector_a_bareiss(locus, aniso, pi_scale=lval)
        assert cert["rank_D"] == exp_rd, f"lam={lval}: rank_D={cert['rank_D']} != {exp_rd}"
        assert cert["rank_M"] == exp_rm, f"lam={lval}: rank_M={cert['rank_M']} != {exp_rm}"
        assert (cert["det_D"] != 0) is is_reg


def test_sector_b_12x12_corner_radiative_pfaffian_and_real_positivity():
    """Factor det(M_B) symbolically for n=2, 4, 6 (12x12 at n=6) and prove all b-factors are positive definite."""
    b_sym = sp.Symbol("b", real=True)
    k_sym = sp.Symbol("K_p", real=True)

    # n = 2 (8x8): det = K_+^2 (b^2 + b + 1)^2 / 36
    r2 = sector_b_symbolic_determinant(2)
    exp2 = (r2["K_p"] ** 2) * ((r2["b"] ** 2 + r2["b"] + 1) ** 2) / 36
    assert sp.simplify(r2["det_M_B"] - exp2) == 0
    # Verify exact oriented corner boost pairings (+dK_+ ^ dGamma_R, -dK_- ^ dGamma_L) and first-class
    # common boost kernel (+1, +1) on (Gamma_R, Gamma_L) before gauge fixing Gamma_L = 0 (Eq. 3.64).
    m2 = r2["M_B"]
    assert m2[0, 2] == 1 and m2[1, 3] == -1
    matching_7x7 = m2[:7, :7].subs({r2["b"]: sp.Rational(1, 4), r2["K_p"]: sp.Rational(3, 2), sp.Symbol("z0", real=True): sp.Rational(1, 5), sp.Symbol("z1", real=True): sp.Rational(2, 5)})
    ker = matching_7x7.nullspace()
    assert len(ker) == 1 and ker[0][2] == ker[0][3] and ker[0][2] != 0

    # n = 4 (10x10): det = K_+^4 (b^2 + 7b + 19)^2 (19b^2 + 7b + 1)^2 / 8503056
    r4 = sector_b_symbolic_determinant(4)
    exp4 = (r4["K_p"] ** 4) * ((r4["b"] ** 2 + 7 * r4["b"] + 19) ** 2) * ((19 * r4["b"] ** 2 + 7 * r4["b"] + 1) ** 2) / 8503056
    assert sp.simplify(r4["det_M_B"] - exp4) == 0

    # n = 6 (exact 12x12 corner + radiative Dirac matrix!):
    r6 = sector_b_symbolic_determinant(6)
    assert r6["dim"] == 12
    q1 = r6["b"] ** 2 + 13 * r6["b"] + 61
    q2 = 19 * r6["b"] ** 2 + 37 * r6["b"] + 19
    q3 = 61 * r6["b"] ** 2 + 13 * r6["b"] + 1
    exp6 = (r6["K_p"] ** 6) * (q1**2) * (q2**2) * (q3**2) / 11390625000000
    assert sp.simplify(r6["det_M_B"] - exp6) == 0

    # Verify strictly negative discriminants of ALL quadratic b-factors across n=2, 4, 6
    # => strictly positive over all real b in R, so K_+ = 0 is the UNIQUE real rank-drop locus!
    quadratics = [
        (1, 1, 1, -3),
        (1, 7, 19, -27),
        (19, 7, 1, -27),
        (1, 13, 61, -75),
        (19, 37, 19, -75),
        (61, 13, 1, -75),
    ]
    for a_c, b_c, c_c, exp_disc in quadratics:
        disc = b_c**2 - 4 * a_c * c_c
        assert disc == exp_disc and disc < 0 and a_c > 0
        # Explicit sum-of-squares positivity witness: 4 a (a b^2 + b_c b + c) = (2 a b + b_c)^2 + (-disc) > 0
        poly = a_c * b_sym**2 + b_c * b_sym + c_c
        sos = (2 * a_c * b_sym + b_c) ** 2 + (-disc)
        assert sp.expand(4 * a_c * poly - sos) == 0


def test_sector_b_bareiss_rank_drop_at_area_collapse_and_odd_mode_staggered_kernel():
    """Certify Sector B ranks & exact Pfaffians via integer Bareiss across n=2..6, K_+ > 0 vs K_+ = 0."""
    rim = sp.Rational(1, 4)
    k_reg = sp.Rational(3, 2)
    k_zero = sp.Integer(0)

    # Pin the exact -2 K_+ dJ dressing in the (K_+, z_0) entry of M_B for n = 2 at b = 1/4:
    # a_{00} = -9/128, a_{10} = +9/128 => alpha_{z0} = (9/128)(z1 - z0);
    # J = (25/512)(z1 - z0)^2 => -2 d_{z0} J = +(25/128)(z1 - z0);
    # hence M_B[0, 4] = d_{K_+} Theta_{z0} = (9/128 + 25/128)(z1 - z0) = 17 (z1 - z0) / 64.
    m2_sym = corner_radiative_constraint_matrix(2, rim, sp.Symbol("K_p", real=True))
    z0_s, z1_s = sp.symbols("z0 z1", real=True)
    assert sp.simplify(m2_sym[0, 4] - sp.Rational(17, 64) * (z1_s - z0_s)) == 0

    expected = [
        (2, 8, 8, sp.Rational(21, 64), 6),
        (3, 9, 8, sp.Integer(0), 6),
        (4, 10, 10, sp.Rational(-259, 4096), 6),
        (5, 11, 10, sp.Integer(0), 6),
        (6, 12, 12, sp.Rational(62521011, 4096000000), 6),
    ]
    for n, exp_dim, exp_rank_reg, exp_pf, exp_rank_zero in expected:
        c_reg = certify_sector_b_bareiss(n, rim, k_reg)
        assert c_reg["dim"] == exp_dim
        assert c_reg["rank"] == exp_rank_reg
        assert c_reg["pf_rat"] == exp_pf
        if n % 2 == 0:
            assert c_reg["pf_rat"] ** 2 == c_reg["det_rat"] and c_reg["det_rat"] > 0
        else:
            assert c_reg["det_rat"] == 0

        # Corner area collapse K_+ = rho_S^2/(8 pi G) = 0 drops rank to 6 for every truncation n
        c_zero = certify_sector_b_bareiss(n, rim, k_zero)
        assert c_zero["rank"] == exp_rank_zero and c_zero["det_rat"] == 0
