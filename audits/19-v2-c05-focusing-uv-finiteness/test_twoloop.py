"""Independent oracles for the leading Gaussian contraction and packet response."""

import math
from fractions import Fraction

import mpmath as mp
import numpy as np

from twoloop import (
    affine_kernel,
    linear_axis_shears,
    linear_wick,
    opposite_packet_coefficient,
    periodic_packet_response,
    wick_leading,
)


def test_affine_kernel_integral_endpoints_and_finite_cut_shape():
    with mp.workdps(45):
        for epsilon in (0.1, 0.375, 0.75):
            a = 1 - epsilon
            for r in (0, a / 37, a / 2, a, a + 0.1):
                knots = sorted(set([0, min(r, a), a]))
                integral = mp.quad(lambda x: min(r, x) / (1 - x), knots)
                assert abs(float(integral) - affine_kernel(r, epsilon)) < 2e-15
            r = a / 3
            h = 1e-4
            slope = (affine_kernel(r + h, epsilon) - affine_kernel(r - h, epsilon)) / (2 * h)
            curvature = (affine_kernel(r + h, epsilon) + affine_kernel(r - h, epsilon)
                         - 2 * affine_kernel(r, epsilon)) / h**2
            assert abs(slope - math.log((1 - r) / epsilon)) < 4e-8
            assert abs(curvature + 1 / (1 - r)) < 1e-7
            # At the far cut F'=0; the one-sided quadratic deficit has curvature -1/eps.
            deficit = affine_kernel(a, epsilon) - affine_kernel(a - h, epsilon)
            assert abs(2 * epsilon * deficit / h**2 - 1) < 4e-4
        for epsilon in (2**-120, 1 - 2**-40, 1 - 0.00009):
            eps_mp = mp.mpf(epsilon)
            a = 1 - eps_mp
            # Exact endpoint integral, also for double precision 1-epsilon=1.
            endpoint = -a - mp.log(eps_mp)
            assert abs(affine_kernel(float(a), epsilon) / float(endpoint) - 1) < 3e-15
        r = 0.3
        assert abs(affine_kernel(r, 0.001) - affine_kernel(r, 0.1)
                   - r * math.log(100)) < 1e-15


def test_linear_axis_solution_and_wick_against_independent_gaussian_quadrature():
    with mp.workdps(32):
        eps, s, cy, hbar = map(mp.mpf, ('0.375', '3', '1.75', '0.5'))
        half = (1 - eps) / 2
        r = mp.mpf('0.16')
        angular_cutoff = 3
        result = mp.mpf(0)
        for n in (1, 2, 3):
            omega = mp.pi * n / half
            # wZ=f(x)+f(l). Check both data directly on x+l=2D, before
            # differentiating that solution on the axis to obtain the oracle.
            for is_pos in (True, False):
                def f(t):
                    if is_pos:
                        return eps * mp.cos(omega * t) / 2 - mp.sin(omega * t) / omega
                    return eps * cy * mp.sin(omega * t) / (2 * omega)

                def field(x, ell):
                    return (f(x) + f(ell)) / (1 - x - ell)

                def axis_shear(x):
                    return mp.diff(lambda t: field(t, 0), x)

                ell = 2 * half - r
                value = field(r, ell)
                normal = mp.diff(lambda t: field(r + t, ell + t), 0) / cy
                cosine = mp.cos(omega * r)
                assert abs(value - (cosine if is_pos else 0)) < mp.mpf('1e-28')
                assert abs(normal - (0 if is_pos else cosine)) < mp.mpf('1e-28')
                pair = linear_axis_shears(float(r), float(omega), float(eps), float(cy))
                assert abs(float(axis_shear(r)) - pair[0 if is_pos else 1]) < 2e-14
                variance = 1 / (2 * s * n) if is_pos else hbar**2 * s * n / 2
                integral = mp.quad(lambda x: min(x, r) * (1 - x) * axis_shear(x)**2,
                                   [0, r, 2 * half])
                result += integral * variance
        angular = sum(2 * ell + 1 for ell in range(angular_cutoff + 1)) / (4 * mp.pi)
        result *= 2 * (2 / half) * angular / 4
        params = (3, angular_cutoff, float(r), float(eps), float(s), float(cy), float(hbar))
        assert abs(linear_wick(*params, order=14) / float(result) - 1) < 8e-14


def test_wick_quadratic_asymptote_and_angular_multiplicity():
    # Distinct widths and couplings give different Q'/P weights. The Wick
    # oracle integrates complete shear modes, including subleading fields.
    for eps, s, cy, hbar in ((0.25, 7, 3, 0.5), (0.5, 3, 11, 0.75)):
        errors = []
        for n in (12, 24, 48, 96):
            params = (n, 2, 0.135, eps, s, cy, hbar)
            exact = linear_wick(*params, order=8)
            assert abs(linear_wick(*params, order=12) / exact - 1) < 1e-11
            leading = wick_leading(*params)
            errors.append(abs(exact / leading - 1))
            assert abs(exact - leading) / n < 0.01
        assert all(new < old for old, new in zip(errors, errors[1:]))
        assert errors[-1] < 0.0007
    # Boundaries of the fixed-L claim: C.27 grows as (L+1)^2 at fixed local c_y.
    base = (0.16, 0.375, 3, 1.75, 0.5)
    for ell in (1, 3, 7):
        assert math.isclose(linear_wick(2, ell, *base) / linear_wick(2, 0, *base),
                            (ell + 1)**2, rel_tol=1e-14)
    # Isolate the n(n+1)/2 finite-sum term, including its O(N) edge.
    k1 = wick_leading(1, 0, *base)
    assert math.isclose(wick_leading(11, 0, *base), sum(range(1, 12)) * k1)


def test_packet_response_independent_spectral_variation_and_high_frequency_sign():
    eps, half = 0.25, 0.375
    grid = 32768
    x = np.arange(grid) * (2 * half / grid)
    k = 2 * math.pi * np.fft.fftfreq(grid, 2 * half / grid)
    y = (x - 3 * half / 40) / (half / 40)
    mask = np.abs(y) < 1
    psi = np.zeros_like(x)
    psi[mask] = np.exp(1 - 1 / (1 - y[mask]**2))
    # Independent low-harmonic oracle: differentiate the sampled source twice
    # by Fourier multipliers rather than using the module's analytic derivatives.
    frequency = 4 * math.pi / half
    u = psi * (1 + np.cos(frequency * x)) / frequency
    u_prime = np.fft.ifft(1j * k * np.fft.fft(u)).real
    h = (1 - x) * u_prime
    h[~mask] = 0
    h_hat = np.fft.fft(h)
    abs_d_h = np.fft.ifft(abs(k) * h_hat).real[mask]
    h_prime = np.fft.ifft(1j * k * h_hat).real[mask]
    f = affine_kernel(x[mask], eps)
    expected_d = 2 * half / grid * np.dot(abs_d_h, f * h_prime)
    expected_a = -2 * half / grid * np.dot(abs_d_h, f * h[mask] / (1 - x[mask]))
    term_d, term_a, _ = periodic_packet_response(eps, 4, grid)
    assert abs(term_d - expected_d) < 3e-9
    assert abs(term_a - expected_a) < 1e-11
    errors = []
    for harmonic in (256, 512, 1024):
        term_d, term_a, slope = periodic_packet_response(eps, harmonic, grid)
        coarse = periodic_packet_response(eps, harmonic, grid // 2)
        assert np.allclose((term_d, term_a, slope), coarse, atol=4e-9, rtol=1e-10)
        assert term_d + term_a < 0
        errors.append(abs((term_d + term_a) / (slope * harmonic * math.pi / half) - 1))
    assert errors[0] > errors[1] > errors[2]
    assert errors[-1] < 0.0015


def test_real_mixed_overlap_equal_norm_packets_and_possible_cancellation():
    # Independent finite quadratic-form interference with nonorthogonal equal-
    # norm sources and a symmetric two-loop form that has nonzero cross terms.
    b, other = (3, 4), (4, 3)
    def metric(x, y):
        return 2*x[0]*y[0] + x[0]*y[1] + x[1]*y[0] + 7*x[1]*y[1]

    cb, co = Fraction(metric(b, b), 25), Fraction(metric(other, other), 25)
    for alpha in (Fraction(1, 9), Fraction(1, 3), Fraction(2, 3)):
        plus = [x + alpha*y for x, y in zip(b, other)]
        minus = [x - alpha*y for x, y in zip(b, other)]
        overlap = -metric(plus, minus) / sum(x*y for x, y in zip(plus, minus))
        assert opposite_packet_coefficient(cb, co, alpha) == overlap < 0
    # Sufficiently small alpha, not a claim for arbitrary opposite packets.
    assert opposite_packet_coefficient(1, 4, Fraction(1, 2)) == 0
    assert opposite_packet_coefficient(1, 4, Fraction(2, 3)) > 0
