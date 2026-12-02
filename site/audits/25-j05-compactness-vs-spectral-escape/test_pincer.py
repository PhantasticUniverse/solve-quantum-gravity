from math import cos, sin, sqrt

import numpy as np
import pytest
import sympy as sp

from pincer import (
    compression_data, maximum_brightness, minimum_dark_defect, minimum_reading,
    plane_extremizer,
)


def test_effect_minimum_by_independent_semidefinite_optimization():
    """Optimize both principal-minor constraints, including a dark interior optimum."""
    def optimize_diagonal(a, t):
        # For fixed A00=a, A11=c, these are exactly the two PSD determinant tests.
        def objective(c):
            coupling = min(sqrt(a*c), sqrt((1-a)*(1-c)))
            return a*(1-t) + c*t - 2*coupling*sqrt(t*(1-t))

        # The objective is convex in c: it is the maximum of two convex functions.
        left, right = 0., 1.
        for _ in range(95):
            low = (2*left + right)/3
            high = (left + 2*right)/3
            if objective(low) <= objective(high):
                right = high
            else:
                left = low
        return min(objective(0), objective(1), objective((left+right)/2))

    for alpha in [0, 0.02, 0.375, 0.74, 1]:
        for t in [0, 0.125, 0.375, 0.9, 1]:
            # Search a >= alpha as well. Fixing the leakage to t is already sufficient.
            optimum = min(optimize_diagonal(a, t) for a in np.linspace(alpha, 1, 9))
            assert abs(optimum - minimum_reading(alpha, t)) < 3e-15

    # Exact primal/dual certificate for Q=e0 e0*: the negative spectral part
    # of xx* - lambda Q bounds its pairing with every 0 <= A <= I from below.
    q = sp.diag(1, 0)
    x = sp.Matrix([12, 5])/13
    b = sp.Matrix([4, -3])/5
    multiplier = sp.Rational(154, 169)
    dual = x*x.T - multiplier*q
    neg, pos = sorted(dual.eigenvals())
    assert neg < 0 < pos and dual*b == neg*b
    bound = multiplier*(b.T*q*b)[0] + neg
    assert bound == (x.dot(b))**2 == sp.Rational(1089, 4225)
    assert abs(minimum_reading(16/25, 25/169) - float(bound)) < 2e-16


def test_phase_rotated_extremizers_and_near_threshold_readings():
    """Direct projective measurements on a complex plane attain both branches."""
    phase = 0.83
    for alpha, t in [(0, .4), (.08, .74), (.25, .25), (.83, .17), (1, .23), (1, 1), (.72, 0)]:
        effect, x = plane_extremizer(alpha, t, phase)
        np.testing.assert_allclose(np.linalg.eigvalsh(effect), [0, 1], atol=4e-16)
        assert abs(np.vdot(x, x) - 1) < 4e-16
        assert abs(effect[0, 0] - alpha) < 3e-16
        assert abs(x[1])**2 <= t + 3e-16
        # An interferometric probe resolves the signed relative phase of the effect.
        probe = np.array([1, 1j])/sqrt(2)
        measured = np.vdot(probe, effect @ probe).real
        assert abs(measured - (.5 - sin(phase)*sqrt(alpha*(1-alpha)))) < 3e-16
        assert abs(np.vdot(x, effect @ x) - minimum_reading(alpha, t)) < 4e-16

    # One representable step above threshold must still have the correct scale.
    for t in [0.125, 0.5, 0.75]:
        alpha = float(np.nextafter(t, 1))
        a, u = sp.Rational(alpha), sp.Rational(t)
        exact = (sp.sqrt(a*(1-u)) - sp.sqrt((1-a)*u))**2
        assert abs(minimum_reading(alpha, t) / float(exact.evalf(60)) - 1) < 6e-16


def test_compressed_dark_amplitude_for_complex_nonprojective_effects():
    """General complex, noncommuting measurements and non-coordinate cutoff planes."""
    rng = np.random.default_rng(2519)

    def unitary(n):
        return np.linalg.qr(rng.normal(size=(n,n)) + 1j*rng.normal(size=(n,n)))[0]

    levels = np.array([0., .12, .26, .55, .69, .84, .96])
    for rank in [1, 3, 5]:
        frame, directions = unitary(7), unitary(7)
        basis, outside = frame[:, :rank], frame[:, rank:]
        effect = (directions * levels) @ directions.conj().T
        alpha, delta = compression_data(effect, basis)
        spectral_coordinates = directions.conj().T @ basis
        min_signal = np.linalg.svd(np.sqrt(levels)[:,None]*spectral_coordinates,
                                   compute_uv=False)[-1]
        direct_defect = np.eye(rank) - basis.conj().T @ effect @ basis
        assert abs(alpha - min_signal**2) < 2e-15
        assert abs(delta**2 - np.linalg.eigvalsh(direct_defect)[-1]) < 3e-15
        assert abs(alpha + delta**2 - 1) < 3e-15
        for t in [.005, .08, .43, .75]:
            x = sqrt(1-t)*basis[:, -1] + 1j*sqrt(t)*outside[:, 0]
            actual = np.vdot(x, effect @ x).real
            sharp = minimum_reading(alpha, t)
            assert actual >= sharp - 2e-15
            assert sqrt(sharp) >= sqrt(1 - t) - delta - 2e-15


def test_inverse_brightness_plateau_and_persistent_dark_defect():
    """Interference in a fixed state attains the inverse bound and its dark limit."""
    for t in [0, .07, .36, .8, 1]:
        x = np.array([sqrt(1-t), sqrt(t)])
        orthogonal = np.array([sqrt(t), -sqrt(1-t)])
        for cap in [0., 1e-8, .018, .38, 1-t, .96, 1.]:
            if cap < 1-t:
                b = sqrt(cap)*x + sqrt(1-cap)*orthogonal
            else:
                b = np.array([1., 0.])
            effect = np.outer(b, b)
            assert np.vdot(x, effect @ x) <= cap + 3e-16
            assert abs(effect[0,0] - maximum_brightness(t, cap)) < 4e-16
            assert abs((1-effect[0,0]) - minimum_dark_defect(t, cap)) < 5e-16
            for alpha in [.02, .21, .59, .91]:
                critical = maximum_brightness(t, cap)
                if abs(critical-alpha) > 1e-10:
                    assert (minimum_reading(alpha, t) <= cap) == (alpha < critical)
    # Limits at positive rank along vanishing caps, with both sides sharp.
    t = .29
    x = np.array([sqrt(1-t), sqrt(t)])
    y = np.array([sqrt(t), -sqrt(1-t)])
    for angle in [1e-2, 1e-4, 1e-6, 1e-8]:
        bright = cos(angle)*y + sin(angle)*x
        measured = np.dot(bright, x)**2
        defect = bright[1]**2
        assert abs(measured / sin(angle)**2 - 1) < 2e-8
        assert abs(defect - minimum_dark_defect(t, sin(angle)**2)) < 5e-16
        assert 0 < ((1-t)-defect) / angle < 1
    assert minimum_dark_defect(t, 0) == pytest.approx(1-t, abs=2e-16, rel=0)
    for fn, args in [
        (minimum_reading, (1.5, 0)), (minimum_reading, (.9, np.nan)),
        (maximum_brightness, (-.1, .2)), (maximum_brightness, (.3, 1.5)),
        (minimum_dark_defect, (1.5, 0)), (minimum_dark_defect, (.3, 1.1)),
        (plane_extremizer, (1.1, .1)), (plane_extremizer, (.5, 1.5)),
    ]:
        try:
            fn(*args)
        except ValueError as exc:
            assert "[0, 1]" in str(exc)
        else:
            assert False, f"{fn.__name__} accepted invalid probabilities {args}"
