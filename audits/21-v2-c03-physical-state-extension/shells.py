"""Leading transverse contractions and the radial shell of Appendix F.2, page 96."""

from fractions import Fraction

import mpmath as mp


def leading_transverse_fields(h, dh, expansion):
    """One high-frequency term in a parallel frame, omitting the angular force."""
    return dh / 2, -expansion * h / 4


def integrated_leading_contraction(lower, upper, metric_square, expansion, expansion_slope):
    """Leading shear-times-transverse contraction including both cuts and the bulk."""
    endpoints = expansion(upper) * metric_square(upper) - expansion(lower) * metric_square(lower)
    bulk = mp.quad(lambda v: expansion_slope(v) * metric_square(v), [lower, upper])
    return (bulk - endpoints) / 16


def scalar_transport(lower, upper, wave, expansion, expansion_slope):
    """Scalar component model for (B.5b) retaining eta/v and the transverse shear term.

    Set eta(lower)=-expansion(lower)*wave(lower)/4 and omit the angular force.
    An integrating factor separates the (F.10) term from a derivative remainder.
    """
    remainder = mp.quad(
        lambda v: (expansion_slope(v) / v - expansion(v) / v**2) * wave(v),
        [lower, upper],
    )
    return (-expansion(upper) * wave(upper) + upper * remainder) / 4


def shell_weight(n, lag, s_b=1):
    """Exact (F.12) weight at fixed transverse factors, using boundary harmonic sums."""
    if n < 1 or s_b <= 0:
        raise ValueError("positive radial cutoff and mean dimensionless area required")
    d = abs(lag)
    if d >= n:
        return Fraction(0)
    if d == 0:
        radial = sum(Fraction(1, k**2) for k in range(n + 1, 2*n + 1))
    else:
        lower_edge = sum(Fraction(1, n + j) for j in range(1, d + 1))
        upper_edge = sum(Fraction(1, 2*n - d + j) for j in range(1, d + 1))
        radial = (lower_edge - upper_edge) / d
    return radial / s_b**2


def straddling_weight(n, lag, s_b=1):
    """Both indices <=2N, with one <=N and the other >N; one fixed signed lag."""
    if n < 1 or s_b <= 0:
        raise ValueError("positive radial cutoff and mean dimensionless area required")
    d = abs(lag)
    lower = max(1, n + 1 - d)
    upper = min(n, 2*n - d)
    return sum((Fraction(1, k*(k+d)) for k in range(lower, upper + 1)), Fraction(0)) / s_b**2
