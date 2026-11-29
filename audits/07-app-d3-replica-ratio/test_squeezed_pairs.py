"""Finite Schmidt traces and cutoff estimates for the two boson-pair sectors."""

from itertools import product

from mpmath import mp

from squeezed_pairs import (
    harmonic_purity,
    occupation_log_bound,
    pair_replica,
    inverse_square_purity,
)


def test_partial_trace_of_finite_pair_state():
    with mp.workdps(60):
        a = mp.exp(-1)
        # A two-mode Schmidt vector with three occupations per mode. Rotate
        # one copy so its reduced density matrix has off-diagonal entries.
        occupations = list(product(range(3), repeat=2))
        rotation = mp.eye(len(occupations))
        rotation[0, 0] = rotation[1, 1] = mp.mpf(3) / 5
        rotation[1, 0] = mp.mpf(4) / 5
        rotation[0, 1] = -rotation[1, 0]
        for p in (1, 2):
            amplitudes = [
                mp.sqrt(a**k * (a / 2**p)**l) for k, l in occupations
            ]
            coefficients = rotation * mp.diag(amplitudes)
            reduced = coefficients * coefficients.T
            assert abs(reduced[0, 1]) > mp.mpf("0.1")
            weights = mp.eigsy(reduced, eigvals_only=True)
            for n in (mp.mpf(3) / 2, 2, 3):
                ratio = mp.fsum(w**n for w in weights) / mp.fsum(weights)**n
                assert abs(ratio - pair_replica(2, a, p, n, 2)) < mp.mpf("1e-52")


def test_uniform_occupation_cutoff_bound():
    with mp.workdps(60):
        a = mp.exp(-1)
        for p in (1, 2):
            for n in (mp.mpf(3) / 2, 2, 3):
                infinite = pair_replica(72, a, p, n)
                for cutoff in (1, 4, 10):
                    cut = pair_replica(72, a, p, n, cutoff)
                    assert 0 < mp.log(cut / infinite) <= occupation_log_bound(a, p, n, cutoff)


def test_harmonic_loss_and_inverse_square_return():
    with mp.workdps(80):
        a = mp.mpf(1) / 4
        constant = mp.gamma(1 + a) / mp.gamma(1 - a)
        positive_limit = inverse_square_purity(a)
        for modes in (4, 16, 64, 256):
            harmonic = pair_replica(modes, a, 1, 2)
            assert abs(harmonic - harmonic_purity(modes, a)) < mp.mpf("1e-70")
            # H_M - log M - gamma is in (0, 1/(2M)). The cubic remainder
            # of atanh(a/j) is bounded by (a/j)**3 / (3*(1-(a/j)**2)).
            scale_error = abs(mp.log(harmonic * modes**(2 * a) / constant))
            tail = a**3 / (3 * modes**2 * (1 - (a / (modes + 1))**2))
            assert scale_error <= a / modes + tail

            # 2*sum_{j>M} atanh(a/j**2), bracketed by integral tails.
            square = pair_replica(modes, a, 2, 2)
            log_excess = mp.log(square / positive_limit)
            max_omitted = a / (modes + 1)**2
            assert 2 * a / (modes + 1) <= log_excess
            assert log_excess <= 2 * a / (modes * (1 - max_omitted**2))

        # exp(-1/g²) is flat at g=0, yet every fixed g>0 loses the
        # harmonic return at infinite mode count. Test the finite plateau.
        small_a = mp.exp(-16)
        plateau = harmonic_purity(10**6, small_a)
        assert mp.mpf("0.999996") < plateau < mp.mpf("0.999997")
