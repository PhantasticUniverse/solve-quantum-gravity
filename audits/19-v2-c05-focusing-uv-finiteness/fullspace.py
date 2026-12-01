"""Finite oscillator calculations for v2 §4.6. The Gaussian damping model is a toy."""

import sympy as sp


def cut_charges(weights, radii, lapse_ratios, newton):
    """K and J at one cut, with solid-angle weights summing to one (4.32, 4.37)."""
    radius_squared = sum(w * r**2 for w, r in zip(weights, radii, strict=True))
    loss = sum(w * r * f for w, r, f in zip(weights, radii, lapse_ratios, strict=True))
    return radius_squared / (2 * newton), loss / newton


def variance_slope(probabilities, charges):
    """d Var(K)/dd at zero on a finite ensemble, including the disconnected piece."""
    mean_k = sum(w * k for w, (k, j) in zip(probabilities, charges, strict=True))
    return -2 * sum(
        w * (k - mean_k) * j
        for w, (k, j) in zip(probabilities, charges, strict=True)
    )


def oscillator_variances(cutoff, s_b):
    return [sp.S.One / (2 * s_b * k) for k in range(1, cutoff + 1)]


def pair_coefficients(cutoff, s_b):
    """Coefficients of normalized |2_k> in the unnormalized emitted vector."""
    return [sp.sqrt(2) * v for v in oscillator_variances(cutoff, s_b)]


def wigner_connected_parts(coeffs, z, zbar):
    """The two nonnegative terms of (4.38) divided by W_chi, for real coefficients."""
    triples = list(zip(coeffs, z, zbar, strict=True))
    holomorphic = sum(c * a**2 for c, a, b in triples)
    antiholomorphic = sum(c * b**2 for c, a, b in triples)
    incoherent = sum(c**2 * a * b for c, a, b in triples)
    return 8 * holomorphic * antiholomorphic, 8 * incoherent


def commutator_envelope(cutoff, s_b):
    """Upper bound in (4.39) after the corner average, in units of 8*pi*b*hbar."""
    return 4 * sum(c**2 for c in pair_coefficients(cutoff, s_b))


def shear_comparator(cutoff, s_b):
    """Displayed signed oscillator comparator (4.40), with its leading i."""
    variances = oscillator_variances(cutoff, s_b)
    coeffs = pair_coefficients(cutoff, s_b)
    return 4 * sp.I * sum(
        k**2 * c**2 * v for k, (v, c) in enumerate(zip(variances, coeffs), start=1)
    )


def emission_tail_envelope(max_emission, max_modes, s_b):
    """Difference bound for (4.38) insertions with the same bounded symbol 0 <= F <= 1."""
    coeffs = pair_coefficients(max_modes, s_b)
    head = sum(c**2 for c in coeffs[:max_emission])
    tail = sum(c**2 for c in coeffs[max_emission:])
    # E|S_h S_t| <= sqrt(head * tail)/2. Each incoherent tail has mean tail/2.
    return 8 * (sp.sqrt(head * tail) + tail)


def damped_shear(cutoff, s_b, coupling):
    """E exp(-coupling*X), connected pair expectation, X = sum k² q_k².

    Independent real q_k have Gaussian variances v_k. The centered pair insertion
    in the q representation is S=sum(q_k²-v_k). Tilting the vacuum changes each
    variance to d_k. E_t S²=(sum(d_k-v_k))²+2 sum(d_k²).
    """
    variances = oscillator_variances(cutoff, s_b)
    tilted = []
    vacuum = sp.S.One
    for k, v in enumerate(variances, start=1):
        scale = 1 + 2 * coupling * k**2 * v
        vacuum /= sp.sqrt(scale)
        tilted.append(v / scale)
    bias = sum(d - v for d, v in zip(tilted, variances))
    centered = 2 * sum(d**2 - v**2 for d, v in zip(tilted, variances))
    return vacuum, vacuum * (bias**2 + centered)


def boost_overlap_response(eta, hbar, probabilities, charges):
    """Finite positive-ensemble version of C and its d derivative in (4.33)."""
    phases = [w * sp.exp(sp.I * eta * k / hbar)
              for w, (k, j) in zip(probabilities, charges, strict=True)]
    response = sum(phase * j for phase, (k, j) in zip(phases, charges))
    return sum(phases), -sp.I * eta * response / hbar


def gaussian_corner_projection(s_b, boost_width):
    """Mass below zero and mean after conditioning s >= 0 in the full-line (F.3) law."""
    spread = sp.pi / boost_width
    distance = s_b / spread
    negative = sp.erfc(distance / sp.sqrt(2)) / 2
    boundary_density = sp.exp(-distance**2 / 2) / sp.sqrt(2 * sp.pi)
    conditional_mean = s_b + spread * boundary_density / (1 - negative)
    return negative, conditional_mean
