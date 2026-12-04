from fractions import Fraction

import mpmath as mp
import numpy as np
import pytest
import sympy as sp

from v3_replica_oneloop import (
    ball_spin_factor, beta_moments, christoffel, clock_law_mean, clock_of_area, completed_square,
    conformal_mode, cov_tensor2, cov_vector, cyclic_killing_dimension, exterior_rotation_norm,
    gauss_bonnet_round_sphere, gaussian_spin_factor, gaussian_spin_factor_hermite, joint_cdf,
    joint_cdf_quadrature, kerr_relations, killing_data, killing_fields, kretschmann, lichnerowicz,
    lie_bracket,
    log_exponent, log_slope, metric_zero_mode_shift, multiplier_integral,
    multiplier_integral_quadrature, replica_chain, replica_identity, ricci, riemann, rotation,
    scaled_region_norms, schwarzschild, sen_ln_area, simplify_trig, soft_edge_relative_fluctuation,
    width_entropy_term, zero_mode_shift,
)


@pytest.fixture(scope='module')
def geometry():
    x, g, b = schwarzschild()
    gam = christoffel(x, g)
    riem = riemann(x, gam)
    return x, g, b, gam, riem, ricci(riem)


def test_schwarzschild_curvature_and_both_64pi2_routes(geometry):
    """(5.85)-(5.87) and (5.99): Ricci = 0, Riem^2 = 12 b^2/r^6, and two routes to 64 pi^2."""
    x, g, b, _, riem, ric = geometry
    assert ric == sp.zeros(4, 4)
    K = kretschmann(g, riem)
    assert sp.simplify(K - 12 * b**2 / x[1] ** 6) == 0
    r = sp.Symbol('r', positive=True)
    exterior = (4 * sp.pi * b) * 4 * sp.pi * sp.integrate(K.subs(x[1], r) * r**2, (r, b, sp.oo))
    assert sp.simplify(exterior - 64 * sp.pi**2) == 0                       # (5.99), Euclidean bulk
    assert sp.simplify(8 * sp.pi * gauss_bonnet_round_sphere() - 64 * sp.pi**2) == 0  # (5.87)
    # a different horizon (wrong period 2 pi b) would miss the Lorentzian corner term by 2
    wrong = (2 * sp.pi * b) * 4 * sp.pi * sp.integrate(K.subs(x[1], r) * r**2, (r, b, sp.oo))
    assert sp.simplify(wrong - 32 * sp.pi**2) == 0


def test_replica_chain_exact_rationals_and_v2_v3_bookkeeping():
    """(5.92)-(5.95), (5.100), (5.103)-(5.104), computed from the curvature term and the zero mode."""
    out = replica_chain()
    assert out['gauss_bonnet'] == 8 * sp.pi
    assert out['curvature_log_s'] == sp.Rational(106, 45)
    assert out['zero_mode_log_s'] == sp.Rational(-1, 2)
    assert out['log_w'] == sp.Rational(167, 90)                              # (5.93)
    assert out['c_d'] == sp.Rational(257, 90)                                # (5.94)-(5.95)
    assert out['q'] == sp.Rational(257, 302)
    assert out['jacobian_power'] == sp.Rational(1, 2)                        # ds_M/dM ~ s_M^(1/2)
    assert out['c_m'] == sp.Rational(106, 45)                                # (5.104)
    # v2 (5.67c)-(5.69) put +1/2 from the measure ds_b/s_b^(1/2) on 106/45; v3 puts -1/2
    # (zero mode) and +1 (band).  Both land on 257/90; only the intermediate terms moved.
    assert out['curvature_log_s'] + sp.Rational(1, 2) == out['c_d']
    assert out['curvature_log_s'] + out['zero_mode_log_s'] + 1 == out['c_d']
    # c_M = curvature + zero mode + 1 (band) - 1 (Delta s) + 1/2 (Jacobian): the match with
    # 106/45 requires the zero-mode term to be exactly -1/2.
    assert out['c_m'] - out['curvature_log_s'] == out['zero_mode_log_s'] + sp.Rational(1, 2) == 0


def test_width_term_completed_square_and_replica_identity():
    """(5.76) completing the square, (5.78) the width term, (5.82) the replica identity."""
    assert completed_square() == 0
    assert completed_square(n=sp.Integer(3)) == 0
    sig, term = width_entropy_term()
    assert sp.simplify(term - sp.log(2 * sp.pi * sp.E * sig**2) / 2) == 0
    lam, sb = sp.symbols('lambda s_b', positive=True)
    per_log_sb = sp.simplify(sb * sp.diff(term.subs(sig, sp.sqrt(lam * sb)), sb))
    assert per_log_sb == sp.Rational(1, 2)                                   # (1/2) log s_b + O(1)
    s, W, rhs = replica_identity()
    assert sp.simplify(rhs - (s + sp.log(W))) == 0
    # (5.82) is an identity once W_{l,n} = e^{-(n-1)s} W_l is assumed; a different boost weight per
    # copy, e.g. e^{-(n-1)s/2}, changes the classical term, so the content is that assumption.
    n = sp.Symbol('n', positive=True)
    alt = sp.exp(-(n - 1) * s / 2) * W / W**n
    assert sp.simplify(-sp.diff(sp.expand_log(sp.log(alt), force=True), n).subs(n, 1) - rhs) == -s / 2


def test_beta_law_moments_clock_mean_and_relative_area_fluctuation():
    """(5.97)-(5.98) with c_D = 257/90: Beta(257/90, 1) area law and its O(1) relative spread."""
    c = Fraction(257, 90)
    m1, m2, var, rel2 = beta_moments(c)
    assert m1 == Fraction(257, 347)
    assert m2 == Fraction(257, 437)
    assert rel2 == Fraction(8100, 257 * 437) == Fraction(1, 1) / (c * (c + 2))
    rel = float(mp.sqrt(mp.mpf(rel2.numerator) / rel2.denominator))
    assert abs(rel - 90 / np.sqrt(112309)) < 1e-15 and abs(rel - 0.26855623) < 1e-8
    assert abs(np.sqrt(90 / (257 * 437)) - rel) > 0.24                       # brief's printed formula
    # the clock law x^(2c) has mean q, an independent route to (5.95)
    assert clock_law_mean(c) == Fraction(257, 302)
    for x, a in [(0.3, 0.5), (0.9, 0.2), (0.5, 0.25), (0.95, 0.99), (0.1, 0.9)]:
        exact = joint_cdf(mp.mpf(x), mp.mpf(a), mp.mpf(257) / 90)
        assert abs(exact - mp.mpf(min(x, mp.sqrt(a))) ** (mp.mpf(257) / 45)) < 1e-15
        assert abs(exact - joint_cdf_quadrature(x, a, mp.mpf(257) / 90)) < 1e-14
    # the O(1) spread does not need the sharp edge at s*: an exponential edge gives 1/sqrt(c),
    # a steep one recovers the Beta value; no edge shape gives the saddle-point O(s*^-1/2)
    c_mp = mp.mpf(257) / 90
    assert abs(soft_edge_relative_fluctuation(c_mp, 1) - 1 / mp.sqrt(c_mp)) < 1e-14
    assert abs(soft_edge_relative_fluctuation(c_mp, 4000) - rel) < 1e-3
    # a sharp Gaussian saddle with sigma^2 = lambda s (the width of (5.74)) has relative spread
    # sqrt(lambda/s*) -> 0; at s* = 10^8 and lambda = 2 the Beta law is 1899 times wider.
    assert abs(rel / np.sqrt(2 / 1e8) - 1899.0) < 1


def test_killing_fields_solve_killing_divergence_and_ghost_equations(geometry):
    """(5.88)-(5.89): so(3) and d_t are Killing, divergence-free and ghost zero modes."""
    x, g, b, gam, _, ric = geometry
    fields = killing_fields(x)
    for name, X in fields.items():
        killing, div, ghost = killing_data(x, g, gam, ric, X)
        assert killing == sp.zeros(4, 4), name
        assert div == 0 and ghost == [0, 0, 0, 0], name
    eps = {('X1', 'X2'): 'X3', ('X2', 'X3'): 'X1', ('X3', 'X1'): 'X2'}
    for (p, q), r in eps.items():
        br = lie_bracket(x, fields[p], fields[q])
        assert [sp.simplify(u + v) for u, v in zip(br, fields[r])] == [0, 0, 0, 0]
    # controls: a radial dilation and a theta translation are not Killing and not ghost zero modes.
    # Their ghost operator obeys -(Delta_gh X)_b = nabla^a K_ab - nabla_b div X, with K the Killing
    # form, an identity that tests the second covariant derivatives independently.
    ginv = g.inv()
    for X in ([0, x[1], 0, 0], [0, 0, 1, 0]):
        killing, div, ghost = killing_data(x, g, gam, ric, X)
        assert killing != sp.zeros(4, 4) and any(sp.simplify(c) != 0 for c in ghost)
        nK = cov_tensor2(x, gam, killing)
        for bb in range(4):
            divK = sum(ginv[a, c] * nK[c, a, bb] for a in range(4) for c in range(4))
            assert simplify_trig(ghost[bb] + divK - sp.diff(div, x[bb])) == 0


def test_rotations_tangent_to_every_boundary_but_nonvanishing(geometry):
    """Boundary conditions on dD_n: X_i are tangent to caps and null cones and do not vanish there."""
    x, g, b, _, _, _ = geometry
    t, r, th, ph = x
    rstar = r + b * sp.log(sp.Abs(r / b - 1))
    boundaries = [r - sp.Rational(1, 2) * b, t + rstar, t - rstar]
    fields = killing_fields(x)
    for name in ('X1', 'X2', 'X3'):
        X = fields[name]
        for f in boundaries:
            assert sp.simplify(sum(X[a] * sp.diff(f, x[a]) for a in range(4))) == 0
        norm = sp.simplify(sum(g[a, a] * X[a] ** 2 for a in range(4)))
        assert norm.subs({r: b / 2, th: sp.pi / 3, ph: sp.pi / 5}) > 0         # Dirichlet would exclude it
    X0 = fields['X0']
    assert sp.simplify(sum(X0[a] * sp.diff(t + rstar, x[a]) for a in range(4))) == 1  # d_t leaves the cone


def test_norm_scalings_ghost_exponent_and_exterior_divergence():
    """||X||^2 ~ b^6 on finite-volume D (beta = 3), Vol ~ b^4, J_n b-independent; infinite on Sen's cigar."""
    rho1, rho2, tbar = sp.Rational(1, 3), sp.Rational(9, 10), 2
    b, vol, upper, lower = scaled_region_norms(rho1, rho2, tbar)
    assert sp.simplify(vol - 4 * sp.pi * tbar * (rho2**3 - rho1**3) / 3 * b**4) == 0
    assert sp.simplify(upper - 2 * sp.pi * sp.Rational(4, 3) * tbar * (rho2**5 - rho1**5) / 5 * b**6) == 0
    assert log_exponent(vol, b) == 4
    assert log_exponent(upper, b) == 6                                       # group parameter fixed: beta = 3
    assert log_exponent(lower, b) == 2                                       # lower components fixed: beta = 1
    assert sp.simplify(upper / lower) == b**4                                # same profile, b^4 apart
    s = sp.pi * b**2                                                         # l_P = 1
    jn2 = vol / s**2                                                         # (D.62)
    assert sp.diff(jn2, b) == 0
    R = sp.Symbol('R', positive=True)
    ext = exterior_rotation_norm(R)
    assert sp.limit(ext, R, sp.oo) == sp.oo and sp.limit(ext / R**5, R, sp.oo) == 32 * sp.pi**2 / 15


def test_cyclic_gluing_shares_three_rotations_not_3n():
    """N_zero(D_n) = 3 for the cyclic trace with R_n...R_1 = 1 (5.89); 3n when closed separately."""
    rng = np.random.default_rng(28)
    R = rotation([1.0, 2.0, -0.5], 0.7)
    assert np.allclose(R.T @ R, np.eye(3), atol=1e-15) and abs(np.linalg.det(R) - 1) < 1e-15
    assert abs(np.trace(R) - (1 + 2 * np.cos(0.7))) < 1e-15
    for n in range(1, 7):
        Rs = [rotation(rng.normal(size=3), rng.uniform(0.2, 3.0)) for _ in range(n - 1)]
        prod = np.eye(3)
        for R in Rs:
            prod = R @ prod
        Rs.append(prod.T)                                                    # enforce R_n ... R_1 = 1
        assert cyclic_killing_dimension(Rs) == 3
        assert sum(cyclic_killing_dimension([np.eye(3)]) for _ in range(n)) == 3 * n
        if n > 1:
            Rs[-1] = rotation([0.3, -1.0, 0.5], 1.1) @ Rs[-1]                 # holonomy != 1
            assert cyclic_killing_dimension(Rs) == 1


def test_zero_mode_bookkeeping_boundary_conditions_and_sen_ensembles():
    """(D.66)-(D.68) and the SO(3) ghost zero modes under each boundary condition."""
    shift, djn = metric_zero_mode_shift()
    assert shift == sp.Rational(-1, 2) and djn == 0                          # (D.68)
    chain = replica_chain()
    dirichlet = zero_mode_shift(3, 0, 0)                                     # X|dD = 0 excludes them
    absolute = zero_mode_shift(3, 3, 3)                                      # tangent X allowed, L2 measure
    assert dirichlet == 0 and absolute == sp.Rational(-3, 2)
    assert zero_mode_shift(2, 3, 3) == 0                                     # beta = 2 would cancel
    beta = sp.Symbol('beta')
    assert sp.simplify(zero_mode_shift(beta, 3, 3) - sp.Rational(3, 2) * (2 - beta)) == 0
    c_m_absolute = chain['c_m'] + absolute
    assert c_m_absolute == sp.Rational(77, 90)
    assert chain['c_m'] == sen_ln_area('mixed')                              # Sen (1.4)
    assert c_m_absolute == sen_ln_area('singlet')                            # Sen (1.5)
    assert sen_ln_area('fixed_J_vector') == sp.Rational(167, 90)             # Sen (1.1)
    c_d = chain['c_d'] + absolute
    q = sp.Symbol('q')
    assert sp.solve(sp.Eq(q / (2 * (1 - q)), c_d), q)[0] == sp.Rational(122, 167)


def test_rescaling_mode_de_donder_lichnerowicz_and_negative_dewitt(geometry):
    """(D.60)-(D.62): h = g/s is de Donder and Lichnerowicz-harmonic, with DeWitt density -4/s^2."""
    x, g, b, gam, riem, ric = geometry
    s = sp.Symbol('s', positive=True)
    donder, lich, dewitt, trace = conformal_mode(x, g, gam, riem, ric, 1 / s)
    assert donder == [0, 0, 0, 0] and lich == sp.zeros(4, 4)
    assert dewitt == -4 / s**2 and trace == 4 / s
    D = sp.Symbol('D', positive=True)
    assert sp.factor(D / s**2 - (D / s) ** 2 / 2) == -D * (D - 2) / (2 * s**2)   # negative for D > 2
    # (D.62): J_n^2 = (1/4 l_P^4)|int (-4/s^2) dV| = Vol/(l_P^4 s^2); the |.| is needed for J_n real
    vol, lp = sp.symbols('Vol l_P', positive=True)
    assert sp.simplify(sp.Abs(dewitt * vol) / (4 * lp**4) - vol / (lp**4 * s**2)) == 0
    # control: h = phi(r) g has de Donder vector -d phi and Delta_L h = -(box phi) g exactly
    r = x[1]
    phi = r / (b * s)
    donder2, lich2, _, _ = conformal_mode(x, g, gam, riem, ric, phi)
    assert donder2 == [0, -1 / (b * s), 0, 0]
    box_phi = sp.diff(r**2 * (1 - b / r) * sp.diff(phi, r), r) / r**2
    assert sp.simplify(lich2 + box_phi * g) == sp.zeros(4, 4) and box_phi != 0
    # the curvature term of Delta_L: on Ricci-flat backgrounds Delta_L (L_X g) = L_Y g with
    # Y = Delta_gh X, checked on two non-Killing fields (conformal modes cannot see R_acbd h^cd)
    for X in ([0, r, 0, 0], [0, 0, 1, 0]):
        K, _, ghost = killing_data(x, g, gam, ric, X)
        nY = cov_vector(x, gam, ghost)
        diff = lichnerowicz(x, g, gam, riem, ric, K) - (nY + nY.T)
        assert all(simplify_trig(diff[i, j]) == 0 for i in range(4) for j in range(4))


def test_ricci_signs_on_schwarzschild_de_sitter():
    """The Ricci terms of Delta_gh and Delta_L vanish on Schwarzschild; check them where Ric = Lambda g."""
    x = sp.symbols('t r theta phi', real=True)
    r, th = x[1], x[2]
    b, lam = sp.symbols('b Lambda', positive=True)
    f = 1 - b / r - lam * r**2 / 3
    g = sp.diag(-f, 1 / f, r**2, r**2 * sp.sin(th) ** 2)
    gam = christoffel(x, g)
    riem = riemann(x, gam)
    ric = ricci(riem)
    assert sp.simplify(ric - lam * g) == sp.zeros(4, 4)
    # Delta_L g = -2 R_ab + 2 R_ab: the Ricci terms must cancel the Riemann trace
    lich = lichnerowicz(x, g, gam, riem, ric, g)
    assert all(sp.simplify(lich[i, j]) == 0 for i in range(4) for j in range(4))
    # Killing d_phi: box X_b = -R_bc X^c, so Delta_gh X = 0 fixes the sign of -R_ab X^b
    killing, div, ghost = killing_data(x, g, gam, ric, [0, 0, 0, 1])
    assert killing == sp.zeros(4, 4) and div == 0 and ghost == [0, 0, 0, 0]
    # non-Killing radial field, R_bc X^c = Lambda X_b != 0: -(Delta_gh X)_b = nabla^a K_ab - nabla_b div X
    X = [0, r, 0, 0]
    assert sp.simplify(sum(ric[1, c] * X[c] for c in range(4))) != 0
    killing, div, ghost = killing_data(x, g, gam, ric, X)
    ginv = g.inv()
    nK = cov_tensor2(x, gam, killing)
    for bb in range(4):
        divK = sum(ginv[a, c] * nK[c, a, bb] for a in range(4) for c in range(4))
        assert simplify_trig(ghost[bb] + divK - sp.diff(div, x[bb])) == 0


def test_multiplier_contour_projects_sign_blind_only_at_zero_hessian():
    """(D.63)-(D.65): int dz dbeta/2pi exp(-i beta (z/J + L h)) = J for either DeWitt sign."""
    J, c = mp.mpf('1.7'), mp.mpf('0.6')
    for sign in (1, -1):
        for eps in ('1e-2', '1e-4'):
            exact = multiplier_integral(J, c, 0, sign, eps)
            assert abs(exact - J) < 1e-14
            assert abs(multiplier_integral_quadrature(J, c, 0, sign, eps) - J) < 1e-12
    a = mp.mpf('0.3')
    plus = multiplier_integral(J, c, a, 1, '1e-8')
    minus = multiplier_integral(J, c, a, -1, '1e-8')
    assert abs(plus - J * mp.exp(-a * J**2 * c**2)) < 1e-6
    assert abs(minus - J * mp.exp(a * J**2 * c**2)) < 1e-6
    assert abs(multiplier_integral_quadrature(J, c, a, -1, '1e-3') - multiplier_integral(J, c, a, -1, '1e-3')) < 1e-12
    assert multiplier_integral(J, c, a, -1, mp.mpf('1.01') / (4 * a * J**2)) is None  # wrong sign diverges
    # the signed norm J_n^2 < 0 gives J_n = i|J_n|: J_n/J_1^n gains i^(1-n), an O(1) constant
    n = sp.Symbol('n', positive=True)
    assert sp.simplify(-sp.diff((1 - n) * sp.log(sp.I), n)) == sp.I * sp.pi / 2


def test_rescaling_mode_moves_the_clock_but_stays_inside_the_projector():
    """(D.57): u* = (1 - eps) b = l sqrt(s/s*) moves along v_n but obeys u* <= l in the band."""
    s, ell, G, hb, kap, a2 = sp.symbols('s ell G hbar kappa a2', positive=True)  # kappa = 1 - eps
    s_star = sp.pi * ell**2 / (kap**2 * G * hb)                              # (5.72)
    b = sp.sqrt(G * hb * s / sp.pi)                                          # s = pi b^2 / l_P^2
    assert sp.simplify(clock_of_area(s, s_star, ell) - kap * b) == 0
    assert sp.simplify(s * sp.diff(sp.log(clock_of_area(s, s_star, ell)), s)) == sp.Rational(1, 2)
    slack = sp.simplify(ell - clock_of_area(a2 * s_star, s_star, ell))
    assert sp.simplify(slack - ell * (1 - sp.sqrt(a2))) == 0
    assert slack.subs({a2: sp.Rational(9, 10), ell: 1}) > 0


def test_christodoulou_relation_is_exact_and_series_is_in_s_mass():
    """(5.101): s_M - s = 4 pi^2 j^2 / s exactly; the j^4 term appears only when expanding in s_M."""
    exact, consistency, series, (sm, j) = kerr_relations()
    assert exact == 0 and consistency == 0
    assert series.coeff(j, 2) == 4 * sp.pi**2 / sm
    assert series.coeff(j, 4) == 16 * sp.pi**4 / sm**3
    assert series.coeff(j, 6) == 128 * sp.pi**6 / sm**5
    s = sp.Symbol('s', positive=True)
    extremal = sp.solve(sp.Eq(s + 4 * sp.pi**2 * j**2 / s, 2 * s), j)        # s_M = 2 s at |J| = G M^2
    assert extremal == [s / (2 * sp.pi)]


def test_gaussian_spin_average_reproduces_D78():
    """(D.76)-(D.78): <exp(-4 pi^2 j^2/s)> = det(1 + 8 pi^2 C)^(-1/2) for <j j> = s C."""
    rng = np.random.default_rng(7)
    for _ in range(3):
        L = rng.normal(size=(3, 3)) * 0.05
        C = L @ L.T + 0.002 * np.eye(3)
        closed = gaussian_spin_factor(C)
        for s in (5.0, 400.0):
            assert abs(gaussian_spin_factor_hermite(C, s, order=64) - closed) < 1e-13
    m = 7
    Hbar = rng.normal(size=(m, m))
    Hbar = Hbar @ Hbar.T + m * np.eye(m)
    B = rng.normal(size=(3, m))
    lhs = np.linalg.det(Hbar) / np.linalg.det(Hbar + 8 * np.pi**2 * B.T @ B)
    C = B @ np.linalg.solve(Hbar, B.T)
    assert abs(np.sqrt(lhs) - gaussian_spin_factor(C)) < 1e-12
    j, sv = sp.symbols('j s', positive=True)                                 # (D.77)
    assert sp.diff(4 * sp.pi**2 * j**2 / sv, j, 2) == 8 * sp.pi**2 / sv


def test_broad_spin_measure_shifts_c_m_by_three_halves_gamma_minus_one():
    """<J^2> ~ s^gamma: shift -3(gamma - 1)/2 log s for gamma > 1; the Kerr ball (gamma = 2) gives 77/90."""
    with mp.workdps(40):
        kerr = lambda s: ball_spin_factor(s, s / (2 * mp.pi))                # |J| <= hbar s/(2 pi)
        for s in ('1e6', '1e9'):
            assert abs(log_slope(kerr, s) + mp.mpf(3) / 2) < 1e-5
        for gamma, kappa in ((mp.mpf('1.5'), 1), (mp.mpf(3), mp.mpf('0.01'))):
            f = lambda s: ball_spin_factor(s, kappa * s ** (gamma / 2))
            assert abs(log_slope(f, '1e10') + 3 * (gamma - 1) / 2) < 1e-4
        for s, R in (('3', '0.4'), ('20', '1.1')):                             # a R^2 = O(1): full formula
            s, R = mp.mpf(s), mp.mpf(R)
            quad = mp.quad(lambda r: 4 * mp.pi * r**2 * mp.exp(-4 * mp.pi**2 * r**2 / s), [0, R])
            assert abs(ball_spin_factor(s, R) - quad / (4 * mp.pi * R**3 / 3)) < 1e-30
        at_one = lambda s: ball_spin_factor(s, mp.sqrt(s))
        assert abs(log_slope(at_one, '1e8')) < 1e-12
        assert abs(at_one(mp.mpf('1e8')) - at_one(mp.mpf('1e4'))) < 1e-12      # O(1), as in (D.78)
        broad = lambda s: 1 / mp.sqrt(mp.det(mp.eye(3) + 8 * mp.pi**2 * mp.mpf('0.1') * s * mp.eye(3)))
        assert abs(log_slope(broad, '1e12') + mp.mpf(3) / 2) < 1e-10          # Gaussian, C ~ s
    assert replica_chain()['c_m'] - sp.Rational(3, 2) == sp.Rational(77, 90) == sen_ln_area('singlet')
