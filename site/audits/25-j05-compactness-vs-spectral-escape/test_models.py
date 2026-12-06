"""Independent quadrature, spectral projection and resolvent checks for Models 1–4."""

from fractions import Fraction

import numpy as np
import sympy as sp

from models import (
    area_level,
    capped_epsilon,
    collapse_level,
    escape_level,
    escape_response,
    focusing_energy,
    oscillator_energy,
    pair_signal,
    survival_level,
    tilt_parameters,
)


def test_mogni_rate_pairs_and_first_empty_window():
    assert oscillator_energy((4, 0, 7)) == 3 * 4 + 5 * 7

    # Matrix mechanics is exact on interior number states; exclude the top
    # row of the finite ladder, where the canonical commutator has a defect.
    lowering = np.diag(np.sqrt(np.arange(1, 7)), 1)
    x = (lowering + lowering.T) / np.sqrt(2)
    p = (lowering - lowering.T) / (1j * np.sqrt(2))
    h = Fraction(2) + Fraction(1, 2**42)
    ranks, certified_empty = [], []
    for m in range(1, 13):
        scale = np.sqrt(m / 4)
        xs, ps = scale * x, scale * p
        comm = (xs @ ps - ps @ xs) / 1j
        energy = (xs @ xs + ps @ ps) / 4
        np.testing.assert_allclose(m * comm[:6, :6], float(pair_signal(m)) * np.eye(6),
                                   rtol=2e-15, atol=2e-13)
        for n in range(6):
            # Excite only mode one; the remaining m-1 active modes are vacua.
            observed = energy[n, n].real + (m - 1) * energy[0, 0].real
            assert abs(observed - float(focusing_energy(m, (n,)))) < 2e-13
        # Every excitation costs at least three from D. Enumerate the
        # vacuum and all one-quantum directions through the first omitted mode.
        occupations = [()] + [(0,) * j + (1,) for j in range(m + 1)]
        levels = np.array([[float(collapse_level(m, j, occ, h)) for occ in occupations]
                           for j in (0, 1, 2, 3)])
        expected = np.array([[float((0, h, 4, 5)[j]) + (k + 2 if k else 0)
                              + (m * (m + 2 * (0 < k <= m)) / 16 if j == 0 else 0)
                              for k in range(m + 2)] for j in range(4)])
        np.testing.assert_array_equal(levels, expected)
        ranks.append(np.count_nonzero(levels <= 1))
        # Q_2 is perfectly bright. Its universal capture is 1 - 1/2.
        certified_empty.append(4 / pair_signal(m) < Fraction(1, 2))
    assert ranks == [1] * 4 + [0] * 8
    assert certified_empty == [False] * 5 + [True] * 7


def test_tilted_contact_and_dark_floor():
    h_sym, slack_sym, shift_sym = sp.symbols('h s d', positive=True)
    s_sym = (1 - slack_sym) / h_sym
    # In the (p,b) basis the rank-one high-energy comparator is h times
    # the outer product of the column (sqrt(s),sqrt(1-s)).
    determinant = ((1 - h_sym * s_sym) * (shift_sym - h_sym * (1 - s_sym))
                   - h_sym**2 * s_sym * (1 - s_sym))
    roots = sp.solve(determinant, shift_sym)
    for h, slack in [(Fraction(3), Fraction(1, 4)), (Fraction(7, 3), Fraction(1, 7)),
                     (Fraction(2) + Fraction(1, 2**42), Fraction(1, 2**42))]:
        s, d = tilt_parameters(h, slack)
        assert s * h == 1 - slack
        assert roots[0].subs({h_sym: h, slack_sym: slack}) == d
        assert d - h * (1 - s) > 0
        assert determinant.subs({h_sym: h, slack_sym: slack, shift_sym: d - 1}) == -slack
        p = np.sqrt([1 - float(s), float(s)])
        b = np.array([-p[1], p[0]])
        bright = np.outer(b, b)
        assert abs(np.vdot(p, bright @ p)) < 3e-16
        defect = 1 - bright[0, 0]
        assert abs(defect - float(1 - s)) < 2e-16
    assert 0 < 1 - s - Fraction(1, 2) < Fraction(2, 10**13)


def test_moving_active_flag_full_resolvent_and_window_remainder():
    h, slack = Fraction(2) + Fraction(1, 2**42), Fraction(1, 2**42)
    s, d = tilt_parameters(h, slack)
    for m in (1, 2, 5, 12, 47):
        flags = sorted({0, 1, 2, m, m + 1, m + 2})
        occupations = [(), (2,), (0,) * m + (3,), (1,) * (m + 1)]
        for j in flags:
            for occ in occupations:
                clock = survival_level(m, j, occ, d)
                base_flag = (1, d)[j] if j < 2 else j + 2
                base = base_flag + sum(k * n for k, n in enumerate(occ, 3))
                increment = Fraction(m, 16) * (m + 2 * sum(occ[:m])) if j == m + 1 else 0
                assert clock == base + increment
                assert (clock <= 1) == (j == 0 and sum(occ) == 0)
                assert abs(Fraction(1, 1 + clock) - Fraction(1, 1 + base)) <= Fraction(1, m + 4)
        # Work in the original flags e_0,e_1,e_(m+1). A names a signal;
        # C is the actual summed commutator from the moving pairs.
        p = np.array([np.sqrt(float(1 - s)), np.sqrt(float(s)), 0])
        b = np.array([-p[1], p[0], 0])
        active = np.diag([0., 0., 1.])
        signal = active + np.outer(b, b)
        comm = float(pair_signal(m)) * active
        remainder = comm - float(pair_signal(m)) * signal
        assert np.linalg.norm(remainder @ p) <= 1e-13
        assert np.isclose(np.vdot(b, remainder @ b), -float(pair_signal(m)), rtol=1e-15)
        assert abs(signal[0, 0] - float(s)) < 2e-16
        assert active[0, 0] == 0 and np.linalg.norm(comm @ p) == 0


def test_noncompact_escape_against_fixed_observers():
    for m in (1, 2, 4, 8, 24, 64):
        # The coordinate basis reveals a single accepted flag and unit
        # resolvent norm. The test packet has support on every flag.
        for j in range(m + 3):
            assert escape_level(m, j, ()) == (0 if j == m else 2 + Fraction(m**2, 16))
        occ = (0,) * (m - 1) + (2, 3)
        assert escape_level(m, m, occ) == 2 * (m + 2) + 3 * (m + 3)
        assert escape_level(m, m + 1, occ) == 2 + escape_level(m, m, occ) + Fraction(m*(m+4), 16)
        for r in (Fraction(1, 2), Fraction(3, 4)):
            norm = sum((1 - r*r) * r**(2*j) / (1 + escape_level(m, j, ()))**2
                       for j in range(m + 3))
            norm += r**(2*(m+3)) / (1 + escape_level(m, m+3, ()))**2
            assert escape_response(m, r) == norm
            if m == 64:
                assert 0 < norm < Fraction(1, 60000)
    # A fixed two-dimensional noncoordinate observation space spanned by
    # normalized even/odd geometric packets. e_m restricts to a rank-one row.
    r = 0.7
    compressions = []
    for m in (2, 6, 14, 30):
        rotation = np.array([[0.8, -0.6], [0.6, 0.8]])
        dark_compression = np.zeros((2, 2))
        for j in range(m + 3):
            row = np.zeros(2)
            row[j % 2] = np.sqrt(1 - r**4) * r**(j - j % 2)
            row = row @ rotation
            if escape_level(m, j, ()) <= 1:
                dark_compression += np.outer(row, row)
        minimum = np.linalg.eigvalsh(np.eye(2) - dark_compression)[0]
        assert abs(minimum - (1 - (1-r**4) * r**(2*m))) < 3e-16
        compressions.append(minimum)
    assert 0.8 < compressions[0] < 0.9
    assert all(y > x for x, y in zip(compressions, compressions[1:]))
    assert 1 - compressions[-1] < 1e-9


def test_fixed_area_cap_and_migrating_coherent_state():
    for m in (1, 4, 7, 8, 9, 16, 32):
        cutoff = m * m
        # k is a spectral coordinate of one fixed multiplication operator.
        accepted = [k for k in range(1, 5) if area_level(m, k, ()) <= 1]
        assert accepted == [k for k in range(1, 5) if 16 * k >= cutoff]
        assert (accepted == []) == (m >= 9)
        assert capped_epsilon(m, 4) == Fraction(64, cutoff)
        for k in (1, 2, 4):
            occ = (2,) + (0,) * (m - 1) + (1,)
            assert oscillator_energy(occ) == m + 9
            assert area_level(m, k, occ) == m + 9 + Fraction(m*(m+4), 16*k)
        n = 2*m
        sites = (n**3, 2*n**3)
        ground = np.array([3/5, 4j/5])
        k_mat = np.diag(sites)
        measured = np.vdot(ground, np.linalg.solve(k_mat, ground))
        assert abs(measured * n**3 - 17/25) < 2e-15
        levels = np.array([float(area_level(m, k, ())) for k in sites])
        np.testing.assert_allclose(levels * n, [1/64, 1/128], rtol=2e-15)
        assert abs(np.vdot(ground, (levels <= 1) * ground) - 1) < 2e-15
        assert abs(np.vdot(ground, levels * ground) * n - 17/1600) < 2e-15
        assert capped_epsilon(m, max(sites)) == 128 * n

def test_nondiagonal_capped_signal_and_signed_remainder_budget():
    # K has eigenvalues 1 and 4. S is the positive square root of the effect.
    direction = np.array([3/5, 4j/5])
    low_k = np.outer(direction, direction.conj())
    density = 4*np.eye(2) - 3*low_k
    factor = np.diag([.8, .5])
    effect = factor @ factor
    assert np.linalg.norm(effect @ density - density @ effect) > .3
    leading = float(pair_signal(9))
    signal = leading * factor @ np.linalg.solve(density, factor)
    excess = signal - leading/4 * effect
    compressed_low = factor @ direction
    expected = (3*leading/4) * np.outer(compressed_low, compressed_low.conj())
    np.testing.assert_allclose(excess, expected, atol=5e-15, rtol=3e-15)
    null = np.array([compressed_low[1].conjugate(), -compressed_low[0].conjugate()])
    assert np.linalg.norm(excess @ null) < 3e-15
    assert np.vdot(direction, excess @ direction).real > 4

    # At the capped endpoint, use actual canonical quadratures on the vacuum
    # to attain a negative signed remainder. H1 is saturated at reading ell.
    beta, ell, deficit = Fraction(5, 2), Fraction(3, 2), Fraction(21, 16)
    lowering = np.diag(np.sqrt(np.arange(1, 4)), 1)
    strength = float(beta*ell)
    x = np.sqrt(strength/2) * (lowering + lowering.T)
    y = np.sqrt(strength/2) * (lowering - lowering.T) / 1j
    raw_clock = (x @ x + y @ y) / float(beta)
    comm = (x @ y - y @ x) / 1j
    assert abs(raw_clock[0, 0] - float(ell)) < 2e-15
    assert abs(comm[0, 0] - leading/4 + float(deficit)) < 2e-15
    assert capped_epsilon(9, 4, ell, beta, deficit) == 1
    assert capped_epsilon(9, 4, ell, beta) == Fraction(20, 27)
