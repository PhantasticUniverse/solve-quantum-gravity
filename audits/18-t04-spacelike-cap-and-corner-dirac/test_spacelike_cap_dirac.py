"""Audit 18 (T04 / C01) witnesses: dynamical spacelike cap (A.18), curved corners, corner Dirac matrix.

arXiv:2611.34924v1 Sec. 3 and Apps. A-B. Every assertion is an exact SymPy identity or an exact rational
evaluation; densities carry 16*pi*G_N.
"""

import sympy as sp

from corner_dirac import (
    ETA, CornerSystem, Ultralocal, canonical_poisson, dirac_at, gradient_rows, jacobiator_vanishes, leading_minors,
    rational_tetrads,
)
from covariant_kernel import noether_charge
from curved_corner import (
    CURVED_CUT, H1, H2, KAPPA, LAMBDA, ORIENTATION_PATCHES, SIGMA, TAU, algebraic_wave, area_densities,
    b1_metric, b17_prediction, boost_charge_split, generic_b1, is_zero, matched_sides, minus_side, oriented_sum,
    plus_side, pull_to_graph, pullback_by_y, r, t, x, y,
)
from curved_corner import COORDS as CURVED_COORDS
from joint_cap import (
    AREA, L, P, PARAMS, Z, JointGeometry, area_p, at_rim, cap_slope, exterior_derivative, log_family_density,
    log_family_fields, log_family_radiative_density, on_shell, pulled_back_potentials, rim_boost_and_area, rim_pair,
    s, shear_p, tilt_p, v, w,
)


# ------------------------------------------------------------------------------------------- Probe 1
def test_joint_potential_closes_on_shell_for_dynamical_caps():
    """d theta = 0 for h = d_s g + Lie_chi g on the vacuum family; off shell the defect is R_vv-weighted."""
    undressed = JointGeometry(dynamical=False)
    assert sp.simplify(undressed.theta_w12) == 0
    audit05 = AREA * v**2 * (L.diff(s, v) - 2 * L.diff(s) / v + Z.diff(v) * Z.diff(s)) + 2 * v * AREA.diff(s)
    assert sp.simplify(undressed.theta_v12 - audit05) == 0

    geometry = JointGeometry()
    closure = geometry.closure()
    assert sp.simplify(on_shell(closure)) == 0
    chi_v = geometry.chi[1]
    defect = v * AREA * (v * Z.diff(v)**2 - 4 * L.diff(v)) * chi_v.diff(w)
    assert sp.simplify(closure.doit() - defect) == 0
    assert sp.simplify(geometry.theta_w12.subs(w, 0)) != 0


def test_null_sheet_potential_obeys_A8_A9():
    """theta|_N = delta(kappa eta)/(8 pi G) + db + E with E, b of (A.9), for a rim-moving, cap-tilting variation."""
    split = JointGeometry().sheet_split()
    residual = split["theta"] - split["delta_kappa_eta"] - split["b"].diff(v) - split["E"]
    assert sp.simplify(residual.subs(w, 0).doit()) == 0
    assert sp.simplify(split["h_ll"].subs(w, 0)) == 0
    p0 = sp.Function("p0", real=True)(v)
    assert sp.simplify((split["delta_kappa"] + sp.exp(-L) * p0.diff(v)).subs(w, 0).doit()) == 0


def test_cap_potential_splits_into_adm_and_corner_form():
    """16 pi G theta|_Sigma = 2 delta(sqrt(gamma) K) + sqrt(gamma)(K^ij - K gamma^ij) delta gamma_ij + dC,
    with corner 2-form C_12 = -eps_{12cd} n^c delta n^d, nonzero only when the cap moves."""
    for dynamical in (False, True):
        cap = JointGeometry(dynamical=dynamical).cap_split()
        corner_flux = sp.diff(cap["corner_on_cap"], v)
        residual = cap["theta"] - 2 * cap["delta_root_K"] - cap["pi_delta_gamma"] + corner_flux
        assert sp.simplify(cap_slope(residual)) == 0
        assert (sp.simplify(cap_slope(cap["corner_on_cap"])) == 0) is (not dynamical)


def test_rim_remainder_is_the_A18_joint_term():
    """C_Sigma - b_N at v = b equals (1/8 pi G)[mu delta log(-n.l) - delta mu_C], i.e. the exact variation of
    mu (log(-n.l) - 1)/(8 pi G) plus the A.18 term -(1/8 pi G) log(-n.l) delta mu_C, with delta mu_C as in A.17c."""
    geometry = JointGeometry()
    sheet, cap = geometry.sheet_split(), geometry.cap_split()
    rim = sp.Symbol("b", positive=True)
    remainder = at_rim(-cap["corner"] - sheet["b"], rim)
    mu, d_mu = at_rim(cap["mu"], rim), at_rim(cap["delta_mu"], rim)
    d_log = at_rim(cap["delta_log_minus_n_ell"], rim)
    assert sp.simplify(remainder - (2 * mu * d_log - 2 * d_mu)) == 0
    rim_shift = geometry.chi[1].subs(w, 0).subs(v, rim)
    assert sp.simplify(d_mu - (rim**2 * AREA.diff(s) + 2 * AREA * rim * rim_shift)) == 0
    boost = at_rim(cap["minus_n_ell"], rim)
    assert sp.simplify(boost**2 - P.subs(v, rim)**2 * sp.exp(-L.subs(v, rim)) / 2) == 0
    # Eq. (3.12): n_C = l/(2(-n_C.l)) - (n_C.l) n_s with n_s = d_w the transverse null normal (l.n_s = -1).
    joint_frame = at_rim(cap["generator"], rim) / (2 * boost) + boost * sp.Matrix([1, 0, 0, 0])
    assert (at_rim(cap["normal"], rim) - joint_frame).applyfunc(sp.simplify) == sp.zeros(4, 1)
    # The tilt of the cap (d_w chi^v) enters delta log(-n.l) but not delta mu_C.
    q1 = sp.Function("q1", real=True)(v).subs(v, rim)
    assert sp.diff(d_log, q1) == P.subs(v, rim)**2 / 2 and sp.diff(d_mu, q1) == 0


def test_joint_two_form_is_rim_law_independent():
    """With the cap's inner edge v0 = 1/8 and the corner v = 1 held fixed, Omega = d(Theta_N + Theta_Sigma) is the
    same for fixed fraction, fixed area and fixed affine rims; the sheet alone is not."""
    area_target, affine_target = sp.symbols("C u_C", positive=True)
    order = shear_p**2 / 4 + 1
    laws = {
        "fraction": sp.Rational(1, 2),
        "area": sp.sqrt(area_target / area_p),
        "affine": (1 - order * affine_target)**(1 / order),
    }
    joint, sheet_only = {}, {}
    for name, rim in laws.items():
        sheet, cap = pulled_back_potentials(rim)
        joint[name] = exterior_derivative({p: sheet[p] + cap[p] for p in PARAMS})
        sheet_only[name] = exterior_derivative(sheet)
    for name in ("area", "affine"):
        assert all(sp.simplify(joint[name][k] - joint["fraction"][k]) == 0 for k in joint[name])
        assert any(sp.simplify(sheet_only[name][k] - sheet_only["fraction"][k]) != 0 for k in sheet_only[name])


def test_fixed_embedding_sheet_remainder_is_the_A18_pair():
    """At a fixed embedding (rim b and cap tilt frozen) Omega_N - Omega_E = -(1/8 pi G) d log(-n.l) ^ d mu_C
    = b^2 dL(b) ^ dA, with N integrated from b to 1 and E the engine's (A.9) density. On (d_A, d_a) the pair is
    -a b^2 log(b)/2: it vanishes as b -> 0, but as Theta(b^2 |log b|), not O(b^2)."""
    rim = sp.Symbol("b", positive=True)
    density, log_lapse = log_family_density()
    radiative_density = log_family_radiative_density()
    sheet = exterior_derivative({p: sp.integrate(sp.expand(density[p]), (v, rim, 1)) for p in PARAMS})
    radiative = exterior_derivative({p: sp.integrate(radiative_density[p], (v, rim, 1)) for p in PARAMS})
    pair = rim_pair(rim)
    # A fixed embedding freezes the cap tilt tau. A moving cap adds d C_Sigma, which the sheet alone omits.
    frozen = [k for k in pair if tilt_p not in k]
    assert len(frozen) == 3
    assert all(sp.simplify(sheet[k] - radiative[k] - pair[k]) == 0 for k in frozen)
    component = pair[area_p, shear_p]
    assert sp.simplify(component + rim**2 * log_lapse.subs(v, rim).diff(shear_p)) == 0     # b^2 dL(b) ^ dA
    assert sp.simplify(component + shear_p * rim**2 * sp.log(rim) / 2) == 0
    assert sp.limit(component, rim, 0, "+") == 0
    assert sp.limit(component / (rim**2 * sp.log(rim)), rim, 0, "+") == -shear_p / 2
    assert sp.limit(component / rim**2, rim, 0, "+") == sp.oo
    assert sp.simplify(component.subs(rim, sp.Rational(1, 2)) - sp.log(2) * shear_p / 8) == 0


def test_A18_pair_is_opposite_to_audit05_closed_term_in_common_orientation():
    """Audit 05 integrates the sheet from v = 1 to v = b. In that orientation and at a fixed embedding,
    Omega_w - Omega_E = +X with X = b^2 dA ^ dL(b), while Audit 05's closed transverse-frame term
    -[v^2 dA ^ dL]_1^b equals -X: equal magnitude, opposite sign, with X != 0 on (d_A, d_a)."""
    rim = sp.Symbol("b", positive=True)
    density, log_lapse = log_family_density()
    radiative_density = log_family_radiative_density()
    potential = exterior_derivative({p: sp.integrate(sp.expand(density[p]), (v, 1, rim)) for p in PARAMS})
    radiative = exterior_derivative({p: sp.integrate(radiative_density[p], (v, 1, rim)) for p in PARAMS})
    pair = rim_pair(rim)

    def wedge_area(field, key):
        return sp.diff(area_p, key[0]) * sp.diff(field, key[1]) - sp.diff(area_p, key[1]) * sp.diff(field, key[0])

    for key in (k for k in pair if tilt_p not in k):
        x_form = rim**2 * wedge_area(log_lapse.subs(v, rim), key)
        normal = v**2 * wedge_area(log_lapse, key)
        audit05_closed = -(normal.subs(v, rim) - normal.subs(v, 1))
        assert sp.simplify(potential[key] - radiative[key] - x_form) == 0
        assert sp.simplify(potential[key] - radiative[key] + pair[key]) == 0
        assert sp.simplify(audit05_closed + x_form) == 0
    x_shear = rim**2 * wedge_area(log_lapse.subs(v, rim), (area_p, shear_p))
    assert sp.simplify(x_shear - shear_p * rim**2 * sp.log(rim) / 2) == 0 and x_shear != 0


def test_A18_pair_vanishes_iff_dlog_boost_wedge_dmu_vanishes():
    """The pair is -2 d log(-n.l) ^ d mu_C (scaled), so it vanishes iff d log(-n.l) ^ d mu_C = 0. Fixed cap area
    (d mu_C = 0) suffices but is not necessary: at fixed fraction b = 1/2 the field-dependent tilt
    tau = 2 exp(L(b)) fixes -n.l = 1 while mu_C = A b^2 varies, and the pair vanishes identically. A fixed-affine
    rim and a tilting cap at fixed fraction give nonzero pairs."""
    area_target, affine_target = sp.symbols("C u_C", positive=True)
    fixed_area = rim_pair(sp.sqrt(area_target / area_p))
    assert all(value == 0 for value in fixed_area.values())
    rim = sp.Rational(1, 2)
    _, log_lapse = log_family_fields()
    boost_law = 2 * sp.exp(log_lapse.subs(v, rim))
    log_boost, mu = rim_boost_and_area(rim, boost_law)
    assert sp.simplify(log_boost) == 0 and sp.diff(mu, area_p) == rim**2
    assert all(sp.simplify(value) == 0 for value in rim_pair(rim, boost_law).values())
    order = shear_p**2 / 4 + 1
    fixed_affine = rim_pair((1 - order * affine_target)**(1 / order))
    assert sp.simplify(fixed_affine[area_p, shear_p]) != 0
    tilting = rim_pair(rim)
    assert tilting[area_p, tilt_p] == sp.Rational(1, 4) / tilt_p
    assert sp.simplify(tilting[area_p, shear_p]) != 0


# ------------------------------------------------------------------------------------------- Probe 2
def test_B17_charge_on_curved_cut_with_shift():
    """(3.50c) pulled back to an arbitrary graph r = b(x, y) in an arbitrary (B.1) metric with N = 1 (F, V^A and
    a full q_AB depending on t, r, x, y) equals (B.17) for every chi with chi^t = 0; flipping the shift term fails."""
    lapse_f, shift, transverse = generic_b1()
    metric, inverse = b1_metric(lapse_f, shift, transverse)
    assert (metric * inverse).applyfunc(sp.simplify) == sp.eye(4)
    assert sp.simplify(metric.det() + transverse.det()) == 0
    cut = sp.Function("b", real=True)(x, y)
    chi = [0] + [sp.Function(name, real=True)(t, r, x, y) for name in ("chi_r", "chi_x", "chi_y")]
    charge = noether_charge(metric, inverse, chi, CURVED_COORDS, sp.sqrt(transverse.det()))
    pulled = pull_to_graph(charge, cut).subs(t, 0)
    predicted = b17_prediction(shift, transverse, cut, chi).subs(t, 0)
    assert sp.simplify((pulled - predicted).subs(r, cut)) == 0
    flipped = b17_prediction([-v_ for v_ in shift], transverse, cut, chi).subs(t, 0)
    assert sp.simplify((pulled - flipped).subs(r, cut)) != 0


def test_normal_data_match_as_3_62_across_curved_identification():
    """On a curved cut (b_xx, b_xy, b_yy != 0) with shift, a curved Y of Jacobian 1 + y and an angle-dependent
    relative boost gamma(x, y): q_+ = Y*q_-, K^(l)_+ = e^gamma Y*K^(l)_-, K^(n)_+ = e^-gamma Y*K^(n)_-, and
    varpi_+ = Y*varpi_- + d gamma; omitting d gamma leaves exactly d gamma."""
    boost = sp.Function("gamma", real=True)(x, y)
    plus, minus = matched_sides(boost)
    frame = plus["frame"]
    assert is_zero(frame["l.l"]) and is_zero(frame["n.n"]) and frame["l.n"] == -1
    assert all(is_zero(value) for value in frame["normal"])
    assert sp.diff(CURVED_CUT, x, 2) * sp.diff(CURVED_CUT, y, 2) * sp.diff(CURVED_CUT, x, y) != 0
    assert not is_zero(plus["varpi"][0])
    assert all(is_zero(e) for e in plus["q"] - pullback_by_y(minus["q"]))
    assert all(is_zero(e) for e in plus["K_l"] - sp.exp(boost) * pullback_by_y(minus["K_l"]))
    assert all(is_zero(e) for e in plus["K_n"] - sp.exp(-boost) * pullback_by_y(minus["K_n"]))
    d_boost = sp.Matrix([boost.diff(x), boost.diff(y)])
    assert all(is_zero(e) for e in plus["varpi"] - pullback_by_y(minus["varpi"]) - d_boost)
    assert (plus["varpi"] - pullback_by_y(minus["varpi"]) - d_boost * 0).applyfunc(sp.simplify) == d_boost


def test_common_boost_shift_is_gauge_iff_areas_match():
    """8 pi G K_+ = sqrt(det q_+) and 8 pi G K_- = |det DY| Y*sqrt(det q_-) per unit d^2y, each computed on its own
    side. On both orientation patches of Y (det DY = 1 + y positive or negative) the positive densities agree
    exactly, so with the computed K_- a common shift of Gamma_R, Gamma_L has zero charge (3.64). The signed
    Jacobian gives K_- = -K_+ on the reversing patch, e.g. at (0, -2). Perturbing the - side's q_22 off the cut by
    eta (r - b) changes K^(l) but not Delta K; perturbing it on the cut gives Delta K != 0 and charge Delta K eps."""
    boost = sp.Function("gamma", real=True)(x, y)
    d_r, d_l, shift_amount = sp.symbols("dGamma_R dGamma_L epsilon", real=True)
    plus, minus = matched_sides(boost)
    for patch in ORIENTATION_PATCHES.values():
        k_plus, k_minus = area_densities(plus["q"], minus["q"], patch)
        assert k_plus - k_minus == 0
        total, split = boost_charge_split(k_plus, k_minus, d_r, d_l)
        assert sp.expand(total - split) == 0 and sp.expand(total.subs(d_l, d_r)) == 0

    reversing = ORIENTATION_PATCHES["reversing"]
    k_plus, signed = area_densities(plus["q"], minus["q"], reversing, absolute=False)
    assert k_plus + signed == 0
    reversed_point = {x: 0, SIGMA: 1}
    assert reversing[y].subs(reversed_point) == -2
    induced = plus["q"].subs(reversing).subs(reversed_point)
    assert induced[0, 0] > 0 and induced.det() > 0 and k_plus.subs(reversed_point) > 0
    total, _ = boost_charge_split(k_plus, signed, shift_amount, shift_amount)
    assert sp.simplify(total - 2 * k_plus * shift_amount) == 0

    preserving = ORIENTATION_PATCHES["preserving"]
    off_cut = sp.Symbol("eta", positive=True) * (r - CURVED_CUT)
    plus_off, minus_off = matched_sides(boost, perturbation=off_cut)
    k_plus_off, k_minus_off = area_densities(plus_off["q"], minus_off["q"], preserving)
    assert k_plus_off - k_minus_off == 0
    assert not is_zero((plus_off["K_l"] - sp.exp(boost) * pullback_by_y(minus_off["K_l"]))[1, 1])

    on_cut = sp.Rational(1, 2)
    plus_on, minus_on = matched_sides(boost, perturbation=on_cut)
    k_plus_on, k_minus_on = area_densities(plus_on["q"], minus_on["q"], preserving)
    total_on, split_on = boost_charge_split(k_plus_on, k_minus_on, shift_amount, shift_amount)
    assert sp.simplify(total_on - split_on) == 0
    assert sp.simplify(total_on - (k_plus_on - k_minus_on) * shift_amount) == 0
    assert (k_plus_on - k_minus_on).subs({x: 0, SIGMA: 1}).is_zero is False


def test_corner_charge_variation_cancels_across_curved_cut():
    """On a curved cut of an exact vacuum wave, Q_chi and delta H_chi = delta Q - Q_{delta chi} - i_chi theta (3.50b,c)
    of a common displacement (translation, field-dependent boost, tangential shifts) cancel pointwise between two
    sides described in charts related by a constant relative boost and a non-diagonal angular map, Jacobian
    and opposite orientation included."""
    a, c = algebraic_wave(r)
    tidal = -(a.diff(r, 2) / a + c.diff(r, 2) / c)
    assert sp.simplify(tidal) == 0 and sp.simplify(a.diff(r, 2) / a) != 0
    plus = plus_side()
    assert sp.simplify(plus[0].subs({x: 0, y: 0, s: 0}) - (KAPPA - 4 * H1 / 5 + 6 * H2 / 25)) == 0
    for residual in oriented_sum(plus, minus_side()):
        assert sp.simplify(residual.subs(s, 0)) == 0


def test_charge_variation_subtracts_Q_delta_chi_on_one_side():
    """(3.50b) on one side: with tau = kappa = h1 = h2 = 0 the displacement vanishes at s = 0 while
    delta chi = (r - b) d_r. Then Q_chi = i_chi theta = 0 and delta Q = Q_{delta chi} = a(b) c(b) on the whole cut
    (1 at x = y = 0), so delta H must vanish; omitting Q_{delta chi} would leave a(b) c(b)."""
    background = {s: 0, TAU: 0, KAPPA: 0, H1: 0, H2: 0}
    charge, variation, terms = plus_side(pieces=True)
    a, c = algebraic_wave(CURVED_CUT)
    weight = (a * c).subs(s, 0)
    assert weight.subs({x: 0, y: 0}) == 1
    assert sp.simplify(charge.subs(background)) == 0
    assert sp.simplify(terms["i_chi_theta"].subs(background)) == 0
    assert sp.simplify(terms["delta_Q"].subs(background) - weight) == 0
    assert sp.simplify(terms["Q_delta_chi"].subs(background) - weight) == 0
    assert sp.simplify(variation.subs(background)) == 0


def test_curved_cut_mismatch_controls_leave_exact_residuals():
    """Matching induced metrics but not normal derivatives (a -> a + s eta (r - b)) leaves the exact residual
    2 eta c(b) (tau + b_x h1), which reduces to Audit 05's planar 6 tau eta when c(0) = 3. Transporting the
    displacement without the relative boost leaves a residual that vanishes at lambda = 1; at x = y = 0 it is
    2 (lambda - 1)(5 h1 - 3 h2 - 20 kappa + 15 tau)/25, generically nonzero but zero on that hyperplane."""
    eta = sp.Symbol("eta", positive=True)
    plus = plus_side()
    control = plus_side(perturbation=s * eta * (r - CURVED_CUT))
    assert sp.simplify((plus[0] - control[0]).subs(s, 0)) == 0
    _, c_scale = algebraic_wave(CURVED_CUT)
    expected = 2 * eta * c_scale * (TAU + CURVED_CUT.diff(x) * H1)
    assert sp.simplify((plus[1] - control[1] - expected).subs(s, 0)) == 0
    frame = oriented_sum(plus, minus_side(boost_frame=False))[1].subs(s, 0)
    assert sp.simplify(frame.subs(LAMBDA, 1)) == 0
    origin = sp.simplify(frame.subs({x: 0, y: 0}))
    assert sp.simplify(origin - 2 * (LAMBDA - 1) * (5 * H1 - 3 * H2 - 20 * KAPPA + 15 * TAU) / 25) == 0
    assert origin.subs({LAMBDA: 2, TAU: 1, KAPPA: 0, H1: 0, H2: 0}) != 0
    assert origin.subs({LAMBDA: 2, KAPPA: 1, TAU: 1, H2: 1, H1: sp.Rational(8, 5)}) == 0


# ------------------------------------------------------------------------------------------- Probe 3
def test_ultralocal_simplicity_is_the_first_class_kernel():
    """For Theta = P(e) . d omega from (3.4) and (3.34): P is the densitised triad in time gauge, S(P(e)) = 0
    identically, dS/dpi annihilates J = dP/de, and on spacelike, null and timelike slices rank J = 12,
    rank M = 24, and ker M is the simplicity span."""
    sector = Ultralocal()
    # Orientation of (3.4) with eps_{0123} = 1: in time gauge the boost momenta are the densitised triad,
    # P^c_{0i} = 2 det(e) (e^-1)^c_i, while the rotation momenta P^c_{ij} vanish.
    triad = sector.tetrad[1:, :]
    time_gauge = {sector.tetrad[0, a]: 0 for a in range(3)}
    densitised = 2 * triad.det() * triad.inv()
    for k, ((i, j), c) in enumerate(sector.w_keys):
        expected = densitised[c, j - 1] if i == 0 else 0
        assert sp.simplify(sector.momentum[k].subs(time_gauge) - expected) == 0
    simplicity = sector.simplicity()
    assert all(sector.on_momentum(s_).expand() == 0 for s_ in simplicity)
    gradients = sector.on_momentum(sp.Matrix([[sp.diff(s_, p) for p in sector.pi_vars] for s_ in simplicity]))
    assert (gradients * sector.jacobian).applyfunc(sp.expand) == sp.zeros(6, 12)
    signatures = {}
    for name, rows in rational_tetrads().items():
        point = {sector.tetrad[i, a]: rows[i][a] for i in range(4) for a in range(3)}
        induced = (sector.tetrad.T * ETA * sector.tetrad).subs(point)
        signatures[name] = leading_minors(induced)
        omega = sector.presymplectic(point)
        assert sector.jacobian.subs(point).rank() == 12 and omega.rank() == 24
        kernel = sp.Matrix.hstack(*omega.nullspace())
        assert kernel.shape[1] == 6 and kernel[:12, :] == sp.zeros(12, 6)
        assert gradients.subs(point).rank() == 6
        assert sp.Matrix.hstack(kernel[12:, :], gradients.subs(point).T).rank() == 6
    assert all(m > 0 for m in signatures["spacelike"])
    assert signatures["null"][-1] == 0 and signatures["timelike"][-1] < 0


def test_ultralocal_second_class_dirac_bracket():
    """With C = (p_e, J^T(pi - P(e))) the 24 x 24 matrix is invertible at one off-shell rational point on the
    spacelike coframe; there the Dirac bracket is antisymmetric, annihilates C and obeys Jacobi on all 60^3
    coordinate triples (exact rationals). On shell it keeps the six linearised simplicity constraints first class
    and gives {e^i, xi_j}_D = -delta with xi = J^T omega."""
    sector = Ultralocal()
    rows = rational_tetrads()["spacelike"]
    tetrad = {sector.tetrad[i, a]: rows[i][a] for i in range(4) for a in range(3)}
    coords = sector.coordinates()
    poisson = canonical_poisson(30)
    constraints = sector.second_class()
    sampled = [sp.Rational((7 * k) % 13 - 6, 1 + k % 5) for k in range(60)]
    off_shell = dict(tetrad)
    off_shell.update({q: sampled[k] for k, q in enumerate(sector.w_vars + sector.pe_vars + sector.pi_vars)})
    data = dirac_at(constraints, coords, poisson, off_shell)
    assert data["M"].det() != 0
    assert data["D"] + data["D"].T == sp.zeros(60, 60)
    assert data["grad"] * data["D"] == sp.zeros(24, 60)
    assert jacobiator_vanishes(data["D"], data["dD"])

    on_shell = dict(tetrad)
    on_shell.update({q: sampled[k] for k, q in enumerate(sector.w_vars)})
    on_shell.update({q: 0 for q in sector.pe_vars})
    on_shell.update(dict(zip(sector.pi_vars, sector.momentum.subs(tetrad))))
    bracket = dirac_at(constraints, coords, poisson, on_shell)["D"]
    xi = list(sector.jacobian.T * sp.Matrix(sector.w_vars))
    rows_e = gradient_rows(sector.e_vars, coords).subs(on_shell)
    rows_xi = gradient_rows(xi, coords).subs(on_shell)
    rows_w = gradient_rows(sector.w_vars, coords).subs(on_shell)
    assert rows_e * bracket * rows_xi.T == -sp.eye(12)
    assert rows_e * bracket * rows_e.T == sp.zeros(12, 12) and rows_w * bracket * rows_w.T == sp.zeros(18, 18)
    first_class, _ = sector.first_class_simplicity()
    rows_s = gradient_rows(first_class, coords).subs(on_shell)
    rows_c = gradient_rows(constraints, coords).subs(on_shell)
    assert rows_s * poisson * rows_c.T == sp.zeros(6, 24) and rows_s * poisson * rows_s.T == sp.zeros(6, 6)


def test_ultralocal_constraint_matrix_degenerates_on_the_euler_locus():
    """{Phi, Phi} = 0 for Phi = J^T (pi - P(e)), so M is invertible iff d_e Phi is. On shell d_e Phi = -J^T J, regular
    iff rank J = 12. Off shell, Euler homogeneity (P quadratic, J linear in e) gives e^k d_k Phi = J^T (pi - 3P(e)),
    so wherever J^T (pi - 3P) = 0 the dilatation e . p_e lies in ker M. At pi = 3P(e) rank M = 22 on the spacelike,
    null and timelike coframes, while pi = P(e) and pi = 2P(e) keep rank 24."""
    sector = Ultralocal()
    constraints = sector.second_class()
    grad = gradient_rows(constraints, sector.coordinates())
    matrix = grad * canonical_poisson(30) * grad.T
    assert matrix[12:, 12:].applyfunc(sp.expand) == sp.zeros(12, 12)
    d_phi = sp.Matrix(constraints[12:]).jacobian(sector.e_vars)
    on_shell = sector.on_momentum(d_phi) + sector.jacobian.T * sector.jacobian
    assert on_shell.applyfunc(sp.expand) == sp.zeros(12, 12)
    euler = d_phi * sp.Matrix(sector.e_vars) - sector.jacobian.T * (sp.Matrix(sector.pi_vars) - 3 * sector.momentum)
    assert euler.applyfunc(sp.expand) == sp.zeros(12, 1)
    for rows in rational_tetrads().values():
        tetrad = {sector.tetrad[i, a]: rows[i][a] for i in range(4) for a in range(3)}
        dilatation = sp.Matrix([rows[i][a] for i in range(4) for a in range(3)] + [0] * 12)
        for scale, rank in ((1, 24), (2, 24), (3, 22)):
            point = dict(tetrad)
            point.update(zip(sector.pi_vars, (scale * sector.momentum).subs(tetrad)))
            at_point = matrix.subs(point)
            assert at_point.rank() == rank
            assert (at_point * dilatation == sp.zeros(24, 1)) is (scale == 3)


def test_corner_matching_is_first_class_common_boost():
    """Delta K = K_+ - K_- = 0 adds one first-class direction, the common shift of Gamma_R and Gamma_L (3.64);
    the null-frame gauge Gamma_L = 0 makes the set second class with {gamma, K}_D = +1, {z, K}_D = 0 and
    {z0, z1}_D = 32/(7K). With the -2 K dJ term of (3.42a), J = 25 (z1 - z0)^2/512, the physical relative boost has
    {z0, gamma}_D + (19/9){z1, gamma}_D = 25 (z1 - z0)/(9K), while for tilde gamma = gamma - 2J it vanishes."""
    system = CornerSystem(2)
    gamma, mean_area, mismatch = system.relative_boost()
    primaries = system.primaries()
    matching = system.constraint_matrix(primaries + [mismatch])
    assert matching.shape == (7, 7) and matching.rank() == 6
    kernel = matching.nullspace()
    assert len(kernel) == 1
    generator = sum(c * f for c, f in zip(kernel[0], primaries + [mismatch]))
    shifts = [sp.simplify(system.bracket(q, generator) / system.bracket(system.gamma_r, generator))
              for q in system.config]
    assert shifts == [0, 0, 1, 1, 0, 0]
    constraints = primaries + [mismatch, system.gamma_l]
    bracket, m, _ = system.dirac_matrix(constraints)
    assert sp.factor(m.det()) == 49 * system.k_plus**2 / 1024
    z0, z1 = system.modes
    assert sp.expand(system.shear_j - sp.Rational(25, 512) * (z1 - z0)**2) == 0
    shifted = system.shifted_boost()
    rows = gradient_rows([gamma, mean_area, z0, z1, shifted], system.coordinates)
    pairs = (rows * bracket * rows.T).applyfunc(sp.simplify)
    k = system.k_plus
    assert pairs[0, 1] == 1 and pairs[4, 1] == 1 and pairs[1, 2] == 0 and pairs[1, 3] == 0
    assert pairs[2, 3] == sp.Rational(32, 7) / k
    # Physical gamma: dressed by both K_+ alpha and -2 K_+ dJ.
    assert sp.simplify(pairs[2, 0] - 3 * (z1 - z0) / (14 * k)) == 0
    assert sp.simplify(pairs[3, 0] - 17 * (z1 - z0) / (14 * k)) == 0
    assert sp.simplify(pairs[2, 0] + pairs[3, 0] * sp.Rational(19, 9) - 25 * (z1 - z0) / (9 * k)) == 0
    # tilde gamma = gamma - 2J: only the alpha dressing remains.
    assert sp.simplify(pairs[2, 4] + 19 * (z1 - z0) / (28 * k)) == 0
    assert sp.simplify(pairs[2, 4] + pairs[3, 4] * sp.Rational(19, 9)) == 0


def test_finite_mode_radiative_block_and_corner_zero_mode():
    """det Omega = det(K_+ A) on configuration space: nonzero for even mode number (2, 4, 6), while the odd
    truncations (3, 5, 7) keep one staggered zero mode nu (v nu -> 1 on alternate nodes) that also shifts the boost:
    (0, 0, -(alpha - 2 dJ).nu, 0, nu), i.e. tilde gamma = gamma - 2J moves by -alpha.nu."""
    for count in (2, 4, 6):
        system = CornerSystem(count)
        block = system.radiative_block()
        assert block.det() != 0
        assert sp.factor(system.omega().det()) == sp.factor(system.k_plus**count * block.det())
    defects = []
    for count in (3, 5, 7):
        system = CornerSystem(count)
        block = system.radiative_block()
        assert block.rank() == count - 1
        nu = block.nullspace()[0] / block.nullspace()[0][-1]
        assert all(nu[i] == 0 for i in range(1, count, 2))
        defects.append(abs(1 - nu[0] * system.nodes[0]))
        kernel = system.omega().nullspace()
        assert len(kernel) == 1
        vec = kernel[0] / kernel[0][-1]
        alpha = [sum(system.alpha_matrix[j, k] * system.modes[j] for j in range(count)) for k in range(count)]
        d_j = [sp.diff(system.shear_j, zk) for zk in system.modes]
        assert list(vec[:2]) == [0, 0] and vec[3] == 0 and list(vec[4:]) == list(nu)
        assert sp.simplify(vec[2] + sum((alpha[k] - 2 * d_j[k]) * nu[k] for k in range(count))) == 0
        assert sp.expand(sum(d_j[k] * nu[k] for k in range(count))) != 0
        shifted = gradient_rows([system.shifted_boost()], system.config) * vec
        assert sp.simplify(shifted[0] + sum(alpha[k] * nu[k] for k in range(count))) == 0
    assert defects == sorted(defects, reverse=True) and defects[0] == sp.Rational(9, 52)


def test_corner_radiative_dirac_bracket_obeys_jacobi():
    """For the gauge-fixed corner + radiative system the symbolic Dirac bracket is antisymmetric, annihilates
    every constraint and satisfies Jacobi identically in (K_+, z)."""
    system = CornerSystem(2)
    constraints = system.primaries() + [system.relative_boost()[2], system.gamma_l]
    bracket, _, grad = system.dirac_matrix(constraints)
    n = len(system.coordinates)
    assert (bracket + bracket.T).applyfunc(sp.simplify) == sp.zeros(n, n)
    assert (grad * bracket).applyfunc(sp.simplify) == sp.zeros(len(constraints), n)
    coords = system.coordinates
    derivative = [bracket.diff(q) for q in coords]
    for a in range(n):
        for b in range(a + 1, n):
            for c in range(b + 1, n):
                jac = sum(bracket[a, l] * derivative[l][b, c] + bracket[b, l] * derivative[l][c, a]
                          + bracket[c, l] * derivative[l][a, b] for l in range(n))
                assert sp.simplify(jac) == 0
