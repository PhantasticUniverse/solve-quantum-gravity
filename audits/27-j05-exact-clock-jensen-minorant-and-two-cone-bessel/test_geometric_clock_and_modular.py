import numpy as np
import sympy as sp

from geometric_clock_and_modular import (
    EPS, diamond_readings, jacobian_at_constant_wave, matched_pair,
    second_order_readings, separated_commutator, spectral_modular_split, tt_projector,
)

P_SOURCE = 39 + 4 * (EPS + EPS**2 + EPS**3) - 2516 * EPS**4 + 5380 * EPS**5 - 2880 * EPS**6
R_SOURCE = 9 + 4 * (EPS + EPS**2 + EPS**3) - 116 * EPS**4 + 100 * EPS**5


def _hessians():
    """Exact Hessians of (Y_A, Y_p) at the flat wave by polarization."""
    unit = np.eye(3, dtype=int)
    single = [second_order_readings(tuple(unit[i])) for i in range(3)]
    out = [sp.zeros(3, 3), sp.zeros(3, 3)]
    for i in range(3):
        for j in range(i, 3):
            pair = second_order_readings(tuple(unit[i] + unit[j])) if i != j else None
            for k in range(2):
                value = 2 * single[i][k] if i == j else pair[k] - single[i][k] - single[j][k]
                out[k][i, j] = out[k][j, i] = sp.factor(value)
    return out


def test_second_order_map_reproduces_the_source_jacobian():
    """alpha_1 = 1/270, alpha_2 = 1/1260, P(eps), R(eps) and det J, derived independently."""
    jac = jacobian_at_constant_wave()
    assert list(jac[0, :]) == [sp.Rational(1, 270), sp.Rational(1, 1260), 0]
    assert list(jac[1, :2]) == list(jac[2, :2]) and sp.simplify(jac[1, 2] + jac[2, 2]) == 0
    minor = sp.expand(jac[0, 0] * jac[1, 1] - jac[0, 1] * jac[1, 0])
    assert sp.expand(minor + P_SOURCE / 285768000) == 0
    assert sp.expand(jac[1, 2] + R_SOURCE / 10800) == 0
    det = sp.expand(jac.det())
    assert sp.expand(det + 2 * minor * jac[1, 2]) == 0
    for poly in (P_SOURCE, R_SOURCE):
        assert sp.Poly(poly, EPS).count_roots(0, 1) == 0 and poly.subs(EPS, sp.Rational(1, 2)) > 0
    assert sp.Poly(det, EPS).count_roots(0, 1) == 0 and det.subs(EPS, sp.Rational(1, 3)) < 0
    # h = eta u: (C_p - C_q) / C_* = -R(eps) eta^2 / 21600 + O(eta^4).
    gap = second_order_readings((sp.Rational(1, 2), 0, sp.Rational(1, 2)))[1] \
        - second_order_readings((sp.Rational(1, 2), 0, -sp.Rational(1, 2)))[1]
    assert sp.simplify(gap + R_SOURCE / 21600) == 0
    assert second_order_readings((0, 0, 1))[0] == sp.Rational(1, 15120)


def test_nonperturbative_rays_converge_to_the_exact_coefficients():
    """Ray-by-ray root finding agrees with the eta^2 coefficients, with O(eta^2) error."""
    assert np.allclose(diamond_readings((0.0, 0.0, 0.0), 0.4), 1, atol=1e-15)
    for coeffs, eps in [((1, 2, -1), 0.3), ((-1, 3, 2), 0.7)]:
        ya2, yp2 = second_order_readings(coeffs)
        yq2 = second_order_readings((coeffs[0], coeffs[1], -coeffs[2]))[1]
        exact = np.array([float(ya2), float(yp2.subs(EPS, eps)), float(yq2.subs(EPS, eps))])
        errors = []
        for eta in (0.2, 0.1):
            values, other_area = diamond_readings(tuple(eta * np.array(coeffs)), eps, both_areas=True)
            assert abs(values[0] - other_area) < 1e-14
            errors.append((values - 1) / eta**2 - exact)
        assert np.all(np.abs(errors[1]) < 1e-5)
        assert np.all((np.abs(errors[0]) / np.abs(errors[1]) > 3.5) & (np.abs(errors[0]) / np.abs(errors[1]) < 4.5))
    coarse = diamond_readings((0.5, 1.0, -0.5), 0.3, radial=32, angular=12)
    fine = diamond_readings((0.5, 1.0, -0.5), 0.3, radial=80, angular=24)
    assert np.max(np.abs(coarse - fine)) < 1e-13


def test_area_bounds_between_the_two_clocks_at_second_order():
    """pi T^2 <= A <= 4 pi C_i^2 / (1 - eps)^2 as quadratic forms, for every cap fraction."""
    area, clock = _hessians()
    assert area.is_positive_definite
    margin = (2 * clock - area).applyfunc(sp.factor)
    for size in (1, 2, 3):
        minor = sp.factor(margin[:size, :size].det())
        numerator = sp.numer(sp.together(minor))
        denominator = sp.denom(sp.together(minor))
        for poly in (numerator, denominator):
            assert sp.Poly(poly, EPS).count_roots(0, 1) == 0
        assert minor.subs(EPS, sp.Rational(1, 2)) > 0
    # Nonperturbatively at a finite amplitude and both tips.
    for eps in (0.2, 0.8):
        values = diamond_readings((0.4, 1.1, -0.7), eps)
        assert 1 < values[0] < min(values[1], values[2]) ** 2


def test_two_waves_share_both_tip_clocks_but_not_the_area():
    """Newton on the exact map: (C_p, C_q) matched to 1e-12 with A / 2 pi shifted by 1e-6."""
    eps, base = 0.3, (1.0, 0.0, 0.0)
    other, target = matched_pair(base, eps, 1e-6)
    first, second = diamond_readings(base, eps), diamond_readings(tuple(other), eps)
    assert np.max(np.abs(second - target)) < 1e-12
    assert np.max(np.abs(second[1:] - first[1:])) < 1e-12
    assert abs(second[0] - first[0] - 1e-6) < 1e-12
    # Leading order: Delta c = 0, Delta b = -(gamma_1 / gamma_2) Delta a and
    # Delta(A / 2 pi) = eta (alpha_1 gamma_2 - alpha_2 gamma_1) Delta a / gamma_2.
    jac = jacobian_at_constant_wave().subs(EPS, sp.Rational(3, 10))
    g1, g2 = float(jac[1, 0]), float(jac[1, 1])
    slope = (float(jac[0, 0]) * g2 - float(jac[0, 1]) * g1) / g2
    step = other - np.array(base)
    assert abs(step[2]) < 1e-3 * abs(step[0])
    assert abs(step[1] / step[0] + g1 / g2) < 0.05 * g1 / g2
    assert abs(step[0] * slope / 1e-6 - 1) < 0.05


def test_modular_split_identity_symbolic_and_spectral():
    """int N (|grad Z|^2 - |curl Z|^2) = int (d_a d_b N) Z_ai Z_bi = -||Z||^2 / R for divergence-free Z."""
    x = sp.symbols('x1:4', real=True)
    big_r = sp.symbols('R', positive=True)
    lapse = (big_r**2 - sum(c * c for c in x)) / (2 * big_r)
    assert sp.hessian(lapse, x) == -sp.eye(3) / big_r
    field = [sp.Function(f'V{i}')(*x) for i in range(3)]
    grad = sp.Matrix(3, 3, lambda a, b: sp.diff(field[b], x[a]))
    div = sum(sp.diff(field[i], x[i]) for i in range(3))
    curl = [sp.diff(field[(i + 2) % 3], x[(i + 1) % 3]) - sp.diff(field[(i + 1) % 3], x[(i + 2) % 3])
            for i in range(3)]
    density = lapse * (sum(g * g for g in grad) - sum(c * c for c in curl))
    # J_a = N V_b d_b V_a - (V . grad N) V_a
    current = [lapse * sum(field[b] * sp.diff(field[a], x[b]) for b in range(3))
               - sum(sp.diff(lapse, x[b]) * field[b] for b in range(3)) * field[a]
               for a in range(3)]
    remainder = sp.expand(density - sum(sp.diff(current[a], x[a]) for a in range(3))
                          - sum(sp.hessian(lapse, x)[a, b] * field[a] * field[b] for a in range(3) for b in range(3)))
    leftover = sp.expand(remainder - (sum(sp.diff(lapse, x[a]) * field[a] for a in range(3)) * div
                                      - lapse * sum(field[b] * sp.diff(div, x[b]) for b in range(3))))
    assert leftover == 0
    lhs, rhs, pairing, curl_error, max_trace, max_div = spectral_modular_split()
    assert abs(lhs / rhs - 1) < 1e-12 and rhs < 0
    assert abs(pairing) < 1e-12 * abs(rhs) and curl_error < 1e-10 * abs(rhs)
    # P is TT: traceless and divergence-free relative to max |P|.
    assert max_trace < 1e-12 and max_div < 1e-12
    lhs2, rhs2, *_ = spectral_modular_split(radius=0.9)
    assert abs(lhs2 / rhs2 - 1) < 1e-12 and abs(rhs2 / rhs - 1.7 / 0.9) < 1e-12


def test_separated_curvature_commutator():
    """Pi_11,11 = (1 - k1^2/k^2)^2 / 2, d_1^4 (1/r) = 24 / d^5, and -24 / (R d^5)."""
    k = sp.Matrix(sp.symbols('k1:4', real=True))
    pi = tt_projector(k)
    k2 = (k.T * k)[0]
    assert sp.simplify(pi(0, 0, 0, 0) - (1 - k[0] ** 2 / k2) ** 2 / 2) == 0
    assert sp.simplify(sum(pi(0, 0, m, m) for m in range(3))) == 0
    assert sp.simplify(sum(k[m] * pi(0, 0, m, 1) for m in range(3))) == 0
    # -k^2 Pi_11,11 = polynomial + (-k1^4 / (2 k^2)): only the last term survives at separation.
    assert sp.simplify(-k2 * pi(0, 0, 0, 0) - (-k2 + 2 * k[0] ** 2) / 2 + k[0] ** 4 / (2 * k2)) == 0
    x, y, z, d = sp.symbols('x y z d', positive=True)
    radial = 1 / sp.sqrt(x**2 + y**2 + z**2)
    fourth = sp.diff(radial, x, 4)
    assert sp.simplify(fourth.subs({x: d, y: 0, z: 0}) - 24 / d**5) == 0
    assert sp.simplify(sum(sp.diff(fourth, v, 2) for v in (x, y, z))) == 0
    # Mean value over a sphere about d e1 (harmonic kernel, radial test function).
    f = sp.lambdify((x, y, z), fourth, 'numpy')
    nodes, weights = np.polynomial.legendre.leggauss(24)
    phi = 2 * np.pi * np.arange(48) / 48
    ct, ph = np.meshgrid(nodes, phi, indexing='ij')
    st = np.sqrt(1 - ct**2)
    for dist, rad in [(1.7, 0.5), (3.1, 1.2)]:
        values = f(dist + rad * ct, rad * st * np.cos(ph), rad * st * np.sin(ph))
        mean = np.sum(weights[:, None] * values) / (2 * 48)
        assert abs(mean / (24 / dist**5) - 1) < 1e-12
    assert abs(float(separated_commutator(1, sp.Rational(17, 10))) + 1.6903110665) < 1e-10
    assert abs(float(separated_commutator(sp.Rational(19, 10), sp.Rational(31, 10))) + 0.0441213885) < 1e-10
    big_r = sp.Symbol('R', positive=True)
    assert sp.simplify(separated_commutator(big_r, d) * big_r * d**5 + 24) == 0
