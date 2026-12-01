"""Independent checks of v2 §4.6 at finite resolution and a Gaussian tail model."""

import sympy as sp

from fullspace import (
    boost_overlap_response,
    commutator_envelope,
    cut_charges,
    damped_shear,
    emission_tail_envelope,
    gaussian_corner_projection,
    oscillator_variances,
    pair_coefficients,
    shear_comparator,
    variance_slope,
    wigner_connected_parts,
)


def test_null_translation_area_and_covariance():
    # The actual areas for a translated cut give an independent variance derivative.
    d = sp.symbols("d", real=True)
    g = sp.Rational(3, 2)
    weights = [sp.Rational(1, 4), sp.Rational(3, 4)]
    probabilities = [sp.Rational(2, 7), sp.Rational(5, 7)]
    radii = [(1, 3), (2, 2)]
    factors = [(sp.Rational(1, 2), sp.Rational(1, 5)), (1, 1)]
    charges = [cut_charges(weights, r, f, g) for r, f in zip(radii, factors)]
    mean_square = sp.S.Zero
    mean = sp.S.Zero
    mean_k = mean_k2 = mean_j2 = sp.S.Zero
    for prob, r, f, (k, j) in zip(probabilities, radii, factors, charges):
        area = 4 * sp.pi * sum(w * (a - d * h)**2 for w, a, h in zip(weights, r, f))
        k_d = area / (8 * sp.pi * g)
        assert k_d.subs(d, 0) == k and -k_d.diff(d).subs(d, 0) == j
        assert 0 <= j**2 <= 2 * k / g
        mean_square += prob * k_d**2
        mean += prob * k_d
        mean_k += prob * k
        mean_k2 += prob * k**2
        mean_j2 += prob * j**2
    slope = variance_slope(probabilities, charges)
    assert slope == (mean_square - mean**2).diff(d).subs(d, 0)
    assert 0 < slope**2 <= 4 * (mean_k2 - mean_k**2) * mean_j2
    assert charges[1][1]**2 == 2 * charges[1][0] / g  # round, shear free


def _apply_q(vector, k, variance):
    out = {}
    for occ, amplitude in vector.items():
        for change, factor in ((1, occ[k] + 1), (-1, occ[k])):
            if factor:
                dest = list(occ)
                dest[k] += change
                dest = tuple(dest)
                out[dest] = out.get(dest, 0) + amplitude * sp.sqrt(variance * factor)
    return out


def test_pair_preparation_and_signed_harmonic_comparator():
    s = sp.Rational(7, 3)
    for n in (1, 2, 5):
        vacuum = (0,) * n
        variances = oscillator_variances(n, s)
        state = {}
        for k, v in enumerate(variances):
            terms = _apply_q(_apply_q({vacuum: 1}, k, v), k, v)
            assert terms.pop(vacuum) == sp.Rational(1, 2) / (s * (k + 1))
            state.update(terms)  # remaining occupation vectors are distinct
        assert list(state.values()) == pair_coefficients(n, s)
        norm = sum(c**2 for c in state.values())
        assert norm == sp.harmonic(n, 2) / (2 * s**2)
        connected = sp.S.Zero
        for k, v in enumerate(variances):
            q_norm = sum(c**2 for c in _apply_q(state, k, v).values())
            connected += (k + 1)**2 * (q_norm - norm * v)
        assert sp.I * connected == shear_comparator(n, s) == sp.I * sp.harmonic(n) / s**3


def _circular_gaussian_mean(poly, z, zbar):
    # Independent phases select equal powers. 2*|alpha|² is unit exponential.
    result = sp.S.Zero
    n = len(z)
    for powers, coefficient in sp.Poly(poly, *z, *zbar).terms():
        if powers[:n] == powers[n:]:
            result += coefficient * sp.prod(sp.factorial(a) / 2**a for a in powers[:n])
    return result


def test_wigner_pair_interference_and_positive_parts():
    z = sp.symbols("z0:3")
    zb = sp.symbols("w0:3")
    c = [sp.Rational(1, 2), sp.Rational(-3, 4), sp.Rational(2, 5)]
    positive, negative = wigner_connected_parts(c, z, zb)
    # W_{22}/W_{00}=L_2(4|z|²). W_{20}/W_{00}=4z²/sqrt(2).
    density = sum(a**2 * sp.laguerre(2, 4 * x * y) for a, x, y in zip(c, z, zb))
    density += sum(
        c[i] * c[j] * (2 * z[i])**2 * (2 * zb[j])**2 / 2
        for i in range(3) for j in range(3) if i != j
    )
    norm = sum(a**2 for a in c)
    assert sp.expand(positive - negative - density + norm) == 0
    assert _circular_gaussian_mean(positive, z, zb) == 4 * norm
    assert _circular_gaussian_mean(negative, z, zb) == 4 * norm
    # On one mode the positive part of the signed density is exactly supported on r>1.
    # A bounded test function there attains the signed variation in that direction.
    r = sp.symbols("r", positive=True)
    plus, minus = wigner_connected_parts([1], [sp.sqrt(r)], [sp.sqrt(r)])
    assert sp.integrate((plus - minus) * 2 * sp.exp(-2 * r), (r, 1, sp.oo)) == 8 * sp.exp(-2)
    # Integrating out spectator modes leaves the first-mode connected polynomial.
    # Alternating this indicator with its complement therefore reverses the response.
    spectator_mean = _circular_gaussian_mean(positive - negative, z[1:], zb[1:])
    reduced = sp.expand(spectator_mean.subs({z[0]: sp.sqrt(r), zb[0]: sp.sqrt(r)}))
    assert sp.expand(reduced - c[0]**2 * (plus - minus)) == 0
    assert sp.integrate(reduced * 2 * sp.exp(-2*r), (r, 0, 1)) == -8*c[0]**2*sp.exp(-2)
    assert 8 * sp.exp(-2) < commutator_envelope(1, 1) / sp.Rational(1, 2)


def test_cutoff_envelope_and_fixed_emission_tail():
    s = sp.Rational(2, 3)
    for n in (2, 8, 24):
        expected = 2 * sp.harmonic(n, 2) / s**2
        assert commutator_envelope(n, s) == expected < sp.pi**2 / (3 * s**2)
        for m in (1, n // 2, n):
            tail = (sp.harmonic(n, 2) - sp.harmonic(m, 2)) / (2 * s**2)
            head = sp.harmonic(m, 2) / (2 * s**2)
            assert 0 <= tail < 1 / (2 * s**2 * m)
            assert emission_tail_envelope(m, n, s) == 8 * (sp.sqrt(head * tail) + tail)
            # A radial filter on all modes gives a nonzero truncation difference.
            # E exp(-2*sum |alpha|²) = 2^-n, tilted radial mean is 1/4.
            full_minus_head = -sp.Rational(1, 2**n) * tail
            assert abs(full_minus_head) <= emission_tail_envelope(m, n, s)


def test_bounded_gaussian_damping_and_nonuniform_linearization():
    t = sp.symbols("t", nonnegative=True)
    s = sp.Rational(3, 2)
    for n in (1, 3, 6):
        vacuum, connected = damped_shear(n, s, t)
        assert vacuum.subs(t, 0) == 1 and connected.subs(t, 0) == 0
        assert -sp.I * connected.diff(t).subs(t, 0) == shear_comparator(n, s)
        v = sp.Rational(1, 2) / s
        if n == 1:
            # Independent real Gaussian moments: E[q^(2m) exp(-t*q²)].
            moments = [
                sp.factorial2(2 * m - 1) * v**m / (1 + 2 * v * t)**(m + sp.Rational(1, 2))
                for m in range(3)
            ]
            direct = moments[2] - 2 * v * moments[1] - v**2 * moments[0]
            assert sp.simplify(connected - direct) == 0
        norm = sp.harmonic(n, 2) / (2 * s**2)
        for t0 in (sp.Rational(1, 7), 1):
            actual = connected.subs(t, t0)
            assert -norm < actual < norm  # 0 <= exp(-t*X) <= 1 as a multiplication operator


def test_fixed_resolution_and_uv_tail_orders_separate():
    # At s_b=t=1, the tilted vacuum has exact mass 1/sqrt((N+1)!).
    # P(X_N <= x) <= exp(x) E exp(-X_N). For finite N, P(X_N>x) <= E X_N/x.
    for n in (2, 6, 12, 24):
        vacuum, connected = damped_shear(n, 1, 1)
        assert sp.simplify(vacuum * sp.sqrt(sp.factorial(n + 1))) == 1
        mean = sum(k**2 * v for k, v in enumerate(oscillator_variances(n, 1), 1))
        assert mean == sp.Rational(n * (n + 1), 4)
        threshold = n**4
        assert mean / threshold <= sp.Rational(1, n**2)
        norm = sp.harmonic(n, 2) / 2
        tilted_pair = connected + norm * vacuum
        # The vacuum and pair LOW-focusing probabilities have small upper bounds at x=2,
        # even though the *unfiltered* pair norm is increasing and bounded away from zero.
        assert tilted_pair > 0 and norm >= sp.Rational(1, 2)
        if n >= 12:
            assert sp.exp(2) * vacuum < sp.Rational(1, 1000)
            assert sp.exp(2) * tilted_pair / norm < sp.Rational(1, 1000)


def test_boost_return_and_characteristic_response():
    # Evaluate the displaced Gaussian overlap in a coordinate centered at the midpoint.
    x, eta, d = sp.symbols("x eta d", real=True)
    width = sp.Rational(7, 5)
    exponent = sp.expand(-((x - eta/2)**2 + (x + eta/2)**2) / (4 * width**2))
    overlap = sp.integrate(sp.exp(exponent), (x, -sp.oo, sp.oo)) / (sp.sqrt(2*sp.pi) * width)
    assert sp.simplify(overlap**2 - sp.exp(-eta**2 / (4 * width**2))) == 0
    # Directly translate two distinct angular profiles before forming the characteristic.
    prob = [sp.Rational(1, 3), sp.Rational(2, 3)]
    k_d = [(1-d)**2 / 2, (2-d/3)**2 / 2]
    charges = [cut_charges([1], [sp.S.One], [1], 1),
               cut_charges([1], [sp.S(2)], [sp.Rational(1, 3)], 1)]
    hbar = sp.Rational(4, 3)
    direct = sum(w * sp.exp(sp.I * eta * k / hbar) for w, k in zip(prob, k_d))
    c, cd = boost_overlap_response(eta, hbar, prob, charges)
    assert sp.simplify(direct.subs(d, 0) - c) == 0
    assert sp.simplify(direct.diff(d).subs(d, 0) - cd) == 0
    # d_d log|C| = Re[(d_d C)/C]; eta derivatives at 0 recover (4.34).
    assert -hbar**2 * sp.re((cd/c).diff(eta, 2).subs(eta, 0)) == variance_slope(prob, charges)


def test_gaussian_boost_area_law_and_positive_projection():
    width, center = sp.symbols("width center", positive=True)
    gamma, frequency, area, eta = sp.symbols("gamma frequency area eta", real=True)
    packet = sp.exp(-gamma**2 / (4 * width**2)) / (2 * sp.pi * width**2)**sp.Rational(1, 4)
    transform = sp.fourier_transform(packet, gamma, frequency)
    # Fourier transform convention exp(-2*pi*i*f*gamma); B_eta has phase eta*s/(2*pi).
    density = transform.subs(frequency, (area - center) / (4 * sp.pi**2))**2 / (4 * sp.pi**2)
    spread = sp.pi / width
    normal = sp.exp(-(area - center)**2 / (2 * spread**2)) / (sp.sqrt(2 * sp.pi) * spread)
    assert sp.simplify(density / normal) == 1
    characteristic = sp.exp(sp.I * eta * center / (2 * sp.pi) - eta**2 / (8 * width**2))
    assert sp.simplify(-4 * sp.pi**2 * sp.log(characteristic).diff(eta, 2) - spread**2) == 0
    z = sp.symbols("z", real=True)
    phi = sp.exp(-z**2 / 2) / sp.sqrt(2 * sp.pi)
    negative, new_mean = gaussian_corner_projection(center, width)
    cutoff = -center / spread
    assert sp.simplify(negative - sp.integrate(phi, (z, -sp.oo, cutoff)).rewrite(sp.erfc)) == 0
    centered_mass = sp.integrate(z * phi, (z, cutoff, sp.oo))
    assert sp.simplify((new_mean - center) * (1 - negative) - spread * centered_mass) == 0
    # A concrete finite-width projection changes the first derivative of its boost overlap.
    loss, projected = gaussian_corner_projection(2 * sp.pi, 1)
    assert 0 < loss < 1 and projected > 2 * sp.pi
