"""Independent checks of the reduced transverse term and fixed-momentum shell."""

import math
from fractions import Fraction

import mpmath as mp
import numpy as np
import sympy as sp

from shells import (
    integrated_leading_contraction, leading_transverse_fields, scalar_transport,
    shell_weight, straddling_weight,
)


def test_transverse_coefficients_flux_and_coincident_frequency():
    v = sp.symbols("v", positive=True)
    a, b = sp.Rational(1, 3), sp.S.One
    h = sp.Matrix([[v**2 - 2*v, 1 + v**3], [1 + v**3, 2*v - v**2]])
    theta = 2 + v + 3*v**2
    sigma, eta = leading_transverse_fields(h, h.diff(v), theta)
    assert sigma.trace() == 0 and sigma[0, 0] == v - 1
    assert sp.expand(eta[0, 1] + (2 + v + 3*v**2)*(1 + v**3)/4) == 0
    norm = sp.trace(h.T * h)
    contraction = sp.trace(sigma.T * eta)
    assert sp.expand(contraction + theta * norm.diff(v)/16) == 0
    exact = sp.integrate(contraction, (v, a, b))
    # Use the independently differentiated tensor contraction as the oracle for both endpoint signs.
    with mp.workdps(45):
        lo, hi = mp.mpf(1)/3, mp.mpf(1)
        theta_fn = sp.lambdify(v, theta, "mpmath")
        dtheta = sp.lambdify(v, theta.diff(v), "mpmath")
        result = integrated_leading_contraction(lo, hi, sp.lambdify(v, norm, "mpmath"), theta_fn, dtheta)
        assert abs(result - mp.mpf(str(exact.evalf(45)))) < mp.mpf("1e-40")
        # Isolate the difference-frequency term of a polarized pair, retaining a nonzero phase.
        for beat in (mp.mpf("-0.8"), mp.mpf("-1e-8"), mp.mpf(0), mp.mpf("1e-8"), mp.mpf("0.8")):
            phase = mp.mpf("0.64")
            cross = lambda x: mp.cos(beat*(x-lo) + phase)
            direct = mp.quad(lambda x: theta_fn(x)*beat*mp.sin(beat*(x-lo) + phase)/16, [lo, hi])
            value = integrated_leading_contraction(lo, hi, cross, theta_fn, dtheta)
            assert abs(value - direct) < mp.mpf("1e-42")
            assert abs(value) <= abs(beat) * (hi-lo)*theta_fn(hi)/16 + mp.mpf("1e-43")


def test_slow_expansion_transport_and_resonant_control():
    with mp.workdps(42):
        a, b = mp.mpf("0.37"), mp.mpf("0.91")
        beta = mp.mpf("1.7")
        for n in (2, 6, 12):
            omega = (2*mp.pi*n + mp.pi/6)/(b-a)
            wave = lambda v: mp.cos(omega*(v-a))
            theta = lambda v: v*(2 + beta*v)
            dtheta = lambda v: 2 + 2*beta*v
            predicted = scalar_transport(a, b, wave, theta, dtheta)
            # Integrate the original ODE for eta/v (source -theta*h'/(4v)).
            initial = -theta(a)*wave(a)/4
            direct = b*(initial/a + mp.quad(
                lambda v: theta(v)*omega*mp.sin(omega*(v-a))/(4*v), [a, b]))
            assert abs(direct - predicted) < mp.mpf("1e-37")
            local = -theta(b)*wave(b)/4
            assert abs((predicted-local)*omega - b*beta/8) < mp.mpf("1e-36")
            # Same scalar equation, positive expansion now varying over one wavelength.
            resonance = 2*mp.pi*n/(b-a)
            phase = lambda v: resonance*(v-a)
            theta_fast = lambda v: v*(2 + mp.sin(phase(v)))
            slope_fast = lambda v: 2 + mp.sin(phase(v)) + v*resonance*mp.cos(phase(v))
            fast = scalar_transport(a, b, lambda v: mp.cos(phase(v)), theta_fast, slope_fast)
            assert abs(fast + theta_fast(b)/4 - b*resonance*(b-a)/8) < mp.mpf("1e-36")


def _both_new(n, lag):
    return sum((Fraction(1, k*(k+lag)) for k in range(n+1, 2*n+1)
                if n < k+lag <= 2*n), Fraction(0))


def test_shell_literal_window_uniform_bound_and_fixed_lag_correction():
    s = Fraction(13, 7)
    for n in (1, 4, 13, 29):
        for lag in range(-2*n-1, 2*n+2):
            d = abs(lag)
            weight = shell_weight(n, lag, s)
            assert weight == _both_new(n, lag)/s**2
            assert 0 <= weight <= shell_weight(n, 0, s) < 1/(2*n*s**2)
            deficit = Fraction(1, 2*n) - s**2*weight
            assert 0 < deficit <= (Fraction(3, 4) + Fraction(11*d, 8))/n**2
    # Midpoints of the endpoint sums give the second coefficient for fixed d.
    for d in (0, 1, 4, 7):
        deviations = []
        for n in (16, 64, 256):
            deficit = n**2 * (Fraction(1, 2*n) - shell_weight(n, -d))
            deviations.append(abs(deficit - Fraction(3 + 5*d, 8)))
        if d == 1:
            assert deviations[-1] == Fraction(1, 257)
        assert deviations[0] > deviations[1] > deviations[2]
        assert deviations[-1] < Fraction(max(1, d*d), 256)


def test_angular_wick_contraction_with_independent_gaussian_cubature():
    # Two real orientations of the angular tensor represented by two independent
    # complex Fourier coefficients per k. Compute E|T_r|² without pairing rules.
    n, s = 2, Fraction(7, 4)
    coords = np.indices((3,)*8).reshape(8, -1)
    rule = np.array([1/6, 2/3, 1/6])
    weights = np.prod(rule[coords], axis=0)
    samples = (math.sqrt(3) * (coords - 1)).reshape(2, 2, 2, -1)
    z = samples[:, :, 0, :] + 1j*samples[:, :, 1, :]
    for index in range(n):
        z[index] *= 1/math.sqrt(4*float(s)*(n + 1 + index))
    for lag in (-1, 0, 1):
        tf = np.zeros_like(weights, dtype=complex)
        for i in range(n):
            j = i+lag
            if 0 <= j < n:
                tf += z[i, 0].conj()*z[j, 0] - z[i, 1].conj()*z[j, 1]
        mean = np.dot(weights, tf)
        assert abs(mean) < 1e-16
        # diag(1,-1) gives angular factor 2; each metric variance is 1/(2 s_b k).
        assert abs(np.dot(weights, abs(tf-mean)**2) - float(shell_weight(n, lag, s))/2) < 1e-15
    anisotropic_mean = np.dot(weights, np.sum(abs(2*z[:, 0])**2 - abs(z[:, 1])**2, axis=0))
    assert abs(anisotropic_mean - sum(3/(2*float(s)*k) for k in (3, 4))) < 1e-14


def test_lag_scaling_straddling_pairs_and_angular_multiplicity():
    # Full window growth includes both-new and old/new pairs.
    def cumulative(ceiling, lag):
        return sum((Fraction(1, j*(j+lag)) for j in range(1, ceiling+1)
                    if 1 <= j+lag <= ceiling), Fraction(0))
    for n in (4, 9, 18):
        for lag in range(-2*n, 2*n+1):
            s = Fraction(4, 3)
            delta = (cumulative(2*n, lag) - cumulative(n, lag))/s**2
            assert delta == shell_weight(n, lag, s) + straddling_weight(n, lag, s)
            if abs(lag) <= n/2:
                assert 0 <= s**2*straddling_weight(n, lag, s) <= Fraction(2*abs(lag), n**2)
        harmonic = lambda m: sum(Fraction(1, j) for j in range(1, m+1))
        assert shell_weight(n, n) == 0
        assert n*straddling_weight(n, n) == 2*harmonic(n) - harmonic(2*n)
    for alpha in (Fraction(1, 4), Fraction(3, 4)):
        # Direct continuum Riemann profile for lag equal to alpha*N.
        limit = math.log(float((1+alpha)*(2-alpha)/2)) / float(alpha)
        errors = [abs(n*float(shell_weight(n, int(alpha*n))) - limit) for n in (32, 64, 128, 256)]
        assert all(first > second for first, second in zip(errors, errors[1:]))
        assert errors[-1] < 0.002 and limit < 0.4
    # N independent equal-weight transverse channels, at constant s_b, no angular decay.
    for n in (16, 64, 256):
        assert Fraction(47, 100) < n*shell_weight(n, 0) < Fraction(1, 2)


def test_smoothed_shell_fourier_locality_and_dyadic_majorant():
    angle = 2*math.pi/5
    ratio = 0.5
    poisson = lambda x: (1-ratio**2)/(1-2*ratio*np.cos(x)+ratio**2)
    values = []
    for n in (4, 8, 16, 32, 64):
        # Add the radial waves in position space, square, then integrate a fixed profile.
        grid = 2*math.pi*np.arange(16*n)/(16*n)
        waves = sum(np.exp(1j*k*grid)/k for k in range(n+1, 2*n+1))
        integral = np.mean(abs(waves)**2 * poisson(grid + angle))
        transformed = float(shell_weight(n, 0)) + 2*sum(
            math.cos(lag*angle)*ratio**lag*float(shell_weight(n, lag))
            for lag in range(1, n))
        assert abs(integral - transformed) < 3e-16
        assert 0 < transformed < 3/(2*n)  # sum of absolute Fourier coefficients is 3
        values.append(abs(2*n*transformed - poisson(angle)))
    assert all(first > second for first, second in zip(values, values[1:]))
    assert values[-1] < 0.012
    # Fixed smearings: sum_j 3/(2 * 2^j N) = 3/N even for arbitrarily many shells.
    n = 8
    assert sum(Fraction(3, 2*(2**j)*n) for j in range(12)) == Fraction(3,n)*(1-Fraction(1, 2**12))
