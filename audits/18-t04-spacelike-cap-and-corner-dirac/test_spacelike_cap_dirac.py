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
    ANGLES, CURVED_CUT, H1, H2, KAPPA, LAMBDA, TAU, Y_MAP, algebraic_wave, b1_metric, b17_prediction,
    boost_charge_split, generic_b1, is_zero, matched_sides, minus_side, oriented_sum, plus_side, pull_to_graph,
    pullback_by_y, r, t, u1, u2, x, y,
)
from curved_corner import COORDS as CURVED_COORDS
from joint_cap import (
    AREA, L, P, PARAMS, Z, JointGeometry, area_p, at_rim, cap_slope, exterior_derivative,
    log_family_density, on_shell, pulled_back_potentials, rim_pair, s, shear_p, tilt_p, v, w,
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
    """Omega = d(Theta_N + Theta_Sigma) is the same for fixed fraction, fixed area and fixed affine rims;
    the sheet alone is not."""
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


def test_fixed_fraction_rim_pair_equals_audit05_endpoint_term():
    """At fixed b (Eq. 3.18) and a fixed cap, Omega_N - Omega_E = -(1/8 pi G) d log(-n.l) ^ d mu_C = b^2 dL(b) ^ dA,
    the rim value of Audit 05's closed transverse-frame endpoint term; it is O(b^2)."""
    rim = sp.Rational(1, 2)
    density, log_lapse = log_family_density()
    shape = shear_p * sp.log(v) + sp.Symbol("c", positive=True)
    e_density = {p: area_p * v**2 * shape.diff(v) * shape.diff(p) - 2 * v * sp.diff(area_p, p)
                 - 4 * area_p * v * log_lapse.diff(p) for p in PARAMS}
    sheet = exterior_derivative({p: sp.integrate(sp.expand(density[p]), (v, rim, 1)) for p in PARAMS})
    radiative = exterior_derivative({p: sp.integrate(sp.expand(e_density[p]), (v, rim, 1)) for p in PARAMS})
    pair = rim_pair(rim)
    # A fixed embedding freezes the cap tilt tau; tilt is an embedding variation (covered by the chi tests).
    frozen = [k for k in pair if tilt_p not in k]
    assert len(frozen) == 3
    assert all(sp.simplify(sheet[k] - radiative[k] - pair[k]) == 0 for k in frozen)
    expected = rim**2 * log_lapse.subs(v, rim).diff(shear_p)     # b^2 dL(b) ^ dA on (a, A)
    assert sp.simplify(pair[area_p, shear_p] + expected) == 0
    assert sp.simplify(pair[area_p, shear_p] - sp.log(2) * shear_p / 8) == 0


def test_A18_pair_vanishes_only_at_fixed_cap_area():
    """The A.18 rim pair is zero iff delta mu_C = 0 here: fixed area kills it, fixed affine and a tilting cap
    at fixed fraction do not."""
    area_target, affine_target = sp.symbols("C u_C", positive=True)
    fixed_area = rim_pair(sp.sqrt(area_target / area_p))
    assert all(value == 0 for value in fixed_area.values())
    order = shear_p**2 / 4 + 1
    fixed_affine = rim_pair((1 - order * affine_target)**(1 / order))
    assert sp.simplify(fixed_affine[area_p, shear_p]) != 0
    tilting = rim_pair(sp.Rational(1, 2))
    assert tilting[area_p, tilt_p] == sp.Rational(1, 4) / tilt_p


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
    """K_+ = sqrt(det q_+) and K_- = |det DY| Y*sqrt(det q_-) per unit d^2y: Delta K = 0 when (3.62a) holds, so a
    common shift of Gamma_R, Gamma_L has zero charge (3.64); perturbing the - side's q_22 off the cut by
    s (r - b) changes K^(l) but not Delta K, while perturbing it on the cut gives Delta K != 0."""
    boost = sp.Function("gamma", real=True)(x, y)
    jac = Y_MAP.jacobian(ANGLES).det()
    d_r, d_l, shift_amount = sp.symbols("dGamma_R dGamma_L epsilon", real=True)

    def area_mismatch(minus_q, plus_q):
        k_plus = sp.sqrt(plus_q.det())
        k_minus = jac * sp.sqrt(minus_q.det()).subs({u1: Y_MAP[0], u2: Y_MAP[1]}, simultaneous=True)
        return k_plus, k_minus

    plus, minus = matched_sides(boost)
    k_plus, k_minus = area_mismatch(minus["q"], plus["q"])
    assert is_zero(k_plus**2 - k_minus**2)
    total, split = boost_charge_split(k_plus, k_plus, d_r, d_l)
    assert sp.expand(total - split) == 0 and sp.expand(total.subs(d_l, d_r)) == 0

    off_cut = sp.Symbol("eta", positive=True) * (r - CURVED_CUT)
    plus_off, minus_off = matched_sides(boost, perturbation=off_cut)
    k_plus_off, k_minus_off = area_mismatch(minus_off["q"], plus_off["q"])
    assert is_zero(k_plus_off**2 - k_minus_off**2)
    assert not is_zero((plus_off["K_l"] - sp.exp(boost) * pullback_by_y(minus_off["K_l"]))[1, 1])

    on_cut = sp.Rational(1, 2)
    plus_on, minus_on = matched_sides(boost, perturbation=on_cut)
    k_plus_on, k_minus_on = area_mismatch(minus_on["q"], plus_on["q"])
    total_on, split_on = boost_charge_split(k_plus_on, k_minus_on, shift_amount, shift_amount)
    assert sp.simplify(total_on - split_on) == 0
    assert sp.simplify(total_on - (k_plus_on - k_minus_on) * shift_amount) == 0
    assert not is_zero(k_plus_on**2 - k_minus_on**2)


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


def test_curved_cut_mismatch_controls_leave_exact_residuals():
    """Matching induced metrics but not normal derivatives (a -> a + s eta (r - b)) leaves the exact residual
    2 eta c(b) (tau + b_x h1), which reduces to Audit 05's planar 6 tau eta when c(0) = 3; transporting the
    displacement without the relative boost leaves a residual proportional to lambda - 1."""
    eta = sp.Symbol("eta", positive=True)
    plus = plus_side()
    control = plus_side(perturbation=s * eta * (r - CURVED_CUT))
    assert sp.simplify((plus[0] - control[0]).subs(s, 0)) == 0
    _, c_scale = algebraic_wave(CURVED_CUT)
    expected = 2 * eta * c_scale * (TAU + CURVED_CUT.diff(x) * H1)
    assert sp.simplify((plus[1] - control[1] - expected).subs(s, 0)) == 0
    frame = oriented_sum(plus, minus_side(boost_frame=False))[1].subs(s, 0)
    assert sp.simplify(frame.subs(LAMBDA, 1)) == 0
    assert sp.simplify(frame.subs({LAMBDA: 2, x: 0, y: 0, TAU: 1, KAPPA: 0, H1: 0, H2: 0})) != 0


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
    """With C = (p_e, J^T(pi - P(e))) the 24 x 24 matrix is invertible; the Dirac bracket is antisymmetric,
    annihilates C, obeys Jacobi on all 60^3 coordinate triples (exact rationals, off shell), keeps the six
    linearised simplicity constraints first class and, on shell, gives {e^i, xi_j}_D = -delta with xi = J^T omega."""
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


def test_corner_matching_is_first_class_common_boost():
    """Delta K = K_+ - K_- = 0 adds one first-class direction, the common shift of Gamma_R and Gamma_L (3.64);
    the null-frame gauge Gamma_L = 0 makes the set second class with {gamma, K}_D = +1 and {z, K}_D = 0."""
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
    rows = gradient_rows([gamma, mean_area, *system.modes], system.coordinates)
    pairs = (rows * bracket * rows.T).applyfunc(sp.simplify)
    assert pairs[0, 1] == 1 and pairs[1, 2] == 0 and pairs[1, 3] == 0
    assert pairs[2, 3] == sp.Rational(32, 7) / system.k_plus
    # The radiative coupling K_+ alpha dresses the relative boost: {z_j, gamma}_D != 0.
    assert pairs[2, 0] != 0 and sp.simplify(pairs[2, 0] + pairs[3, 0] * sp.Rational(19, 9)) == 0


def test_finite_mode_radiative_block_and_corner_zero_mode():
    """det Omega = det(K_+ A) on configuration space: nonzero for even mode number, while odd truncations keep
    one staggered zero mode (v nu -> 1 on alternate nodes) that also shifts the boost: (0, 0, -alpha.nu, 0, nu)."""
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
        assert list(vec[:2]) == [0, 0] and vec[3] == 0 and list(vec[4:]) == list(nu)
        assert sp.simplify(vec[2] + sum(alpha[k] * nu[k] for k in range(count))) == 0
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
