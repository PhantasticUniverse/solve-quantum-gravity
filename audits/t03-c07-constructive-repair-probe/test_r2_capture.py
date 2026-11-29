"""Exact capture, sharp regular moments and three independent failure controls."""

from itertools import combinations, product

import mpmath as mp
import sympy as sp

from r2_capture import channel_cut, clock_shells, feedback_block


def test_feedback_capture_on_incomplete_and_gapped_shells():
    block = feedback_block()
    coupling = sp.Matrix([[0, 1, 1], [1, 0, 0], [1, 0, 0]]) / 4
    # A single scattering omits the hidden -> regular -> hidden return paths.
    one_pass = sp.diag(1, sp.Rational(1, 2), sp.Rational(1, 2)) * (sp.eye(3) + coupling)
    assert block[0, 0] > (one_pass.T * one_pass / 2)[0, 0]
    assert block[0, 1] == block[0, 2] == sp.Rational(10, 49)
    assert block[1, 2] == sp.Rational(47, 784)
    capture = sp.Rational(264, 409)
    assert block[0, 0] == capture * block.trace()
    # Exhaust every allowed intermediate configuration in two separated shells.
    allowed = ((), (0,), (0, 1), (0, 2), (0, 1, 2))
    for choices in product(allowed, repeat=2):
        shells = [(j, channels) for j, channels in zip((1, 7), choices) if channels]
        if not shells:
            continue
        weight, rows = channel_cut(block, shells)
        regular = weight.extract(rows, rows)
        fraction = regular.trace() / weight.trace()
        assert fraction >= capture
        assert (fraction == capture) == all(len(channels) == 3 for _, channels in shells)
        for n in (2, 3):
            ratio = (weight**n).trace() / weight.trace()**n
            conditional = (regular**n).trace() / regular.trace()**n
            assert ratio >= fraction**n * conditional >= capture**n / (2**n - 1)
    # Capture cannot hold on arbitrary finite cuts that omit the regular partner.
    hidden_only, rows = channel_cut(block, [(0, (1, 2))])
    assert not rows and hidden_only.trace() > 0


def test_lacunary_regular_moments_and_sharp_infinite_ladder():
    half = sp.Rational(1, 2)
    for size in range(1, 6):
        for indices in combinations(range(7), size):
            weights = [half**j for j in indices]
            for n in (2, 3, 5):
                tail = 0
                for w in reversed(weights):
                    assert tail <= w
                    assert (tail + w)**n - tail**n <= (2**n - 1) * w**n
                    tail += w
                assert (2**n - 1) * sum(w**n for w in weights) >= tail**n
    # The finite-size error above the sharp two-copy limit is known exactly.
    for count in (1, 2, 7, 64, 128):
        weights = [half**j for j in range(count)]
        moment = sum(w**2 for w in weights) / sum(weights)**2
        assert moment - sp.Rational(1, 3) == sp.Rational(2, 3 * (2**count - 1))
    # Independently diagonalize an incomplete cut at noninteger replica order.
    weight, rows = channel_cut(feedback_block(), [(0, (0, 2)), (2, (0, 1, 2)), (7, (0,))])
    with mp.workdps(60):
        dense = mp.matrix([[mp.mpf(int(w.p)) / int(w.q) for w in row] for row in weight.tolist()])
        n = mp.mpf(3) / 2
        eigenvalues = mp.eigsy(dense, eigvals_only=True)
        reg_weights = [dense[i, i] for i in rows]
        ratio = sum(w**n for w in eigenvalues) / sum(eigenvalues)**n
        conditional = sum(w**n for w in reg_weights) / sum(reg_weights)**n
        fraction = sum(reg_weights) / sum(eigenvalues)
        assert min(eigenvalues) > 0
        assert ratio > fraction**n * conditional
        assert conditional > 1 / (2**n - 1)


def test_clock_selected_model_certifies_dimension_and_exposes_floor():
    block = feedback_block()
    for matrix, determinants in [
        (sp.eye(3) - block, [sp.Rational(16, 49), sp.Rational(11, 49), sp.Rational(1, 7)]),
        (block - sp.eye(3) / 11, [sp.Rational(314, 539), sp.Rational(89, 6776), sp.Rational(57, 260876)]),
    ]:
        assert [matrix[:n, :n].det() for n in (1, 2, 3)] == determinants
        assert all(x > 0 for x in determinants)
    active = clock_shells(6)
    assert active == [0, 1, 2]
    weight, rows = channel_cut(block, [(j, (0, 1, 2)) for j in active])
    floor = sp.Rational(1, 44)
    capture = sp.Rational(264, 409)
    full_moment = (weight**2).trace() / weight.trace()**2
    assert weight.rank() == 9
    assert floor * weight.rank() <= weight.trace() <= 1 / full_moment
    regular = weight.extract(rows, rows)
    conditional = (regular**2).trace() / regular.trace()**2
    assert full_moment > capture**2 * conditional > capture**2 / 3
    assert sp.floor(3 / (floor * capture**2)) == 316
    assert regular.trace() * conditional <= 1
    assert weight.trace() <= 1 / (capture * conditional)
    assert sp.floor(3 / (floor * capture)) == 204
    s17_constant = (1 + floor)**2 / (4 * floor)
    assert weight.rank() * full_moment <= s17_constant
    assert sp.floor(3 * s17_constant / capture**2) == 82
    # Removing the clock preserves capture and regular purity, but far-shell
    # unit vectors have expectation tending to zero: no positive common floor.
    for power in (1, 8, 32, 80):
        w, _ = channel_cut(block, [(power, (0, 1, 2))])
        assert 0 < w[1, 1] < sp.Rational(1, 2)**power
        assert w[0, 0] / w.trace() == capture


def test_hidden_tower_and_flat_regular_ladder_lose_distinct_hypotheses():
    block = feedback_block()
    base, rows = channel_cut(block, [(j, (0, 1, 2)) for j in clock_shells(6)])
    mass = base.trace()
    square_mass = (base**2).trace()
    reg_mass = base.extract(rows, rows).trace()
    h = sp.Rational(1, 2)
    m = sp.symbols("m", integer=True, positive=True)
    # One fixed orthogonal tower h I, cut after m states, leaves the coupled seed intact.
    ratio = (square_mass + m * h**2) / (mass + m * h)**2
    assert sp.limit(m * ratio, m, sp.oo) == 1
    assert sp.limit(reg_mass / (mass + m * h), m, sp.oo) == 0
    for count in (1, 3, 7):
        enlarged = sp.diag(base, h * sp.eye(count))
        assert (enlarged**2).trace() / enlarged.trace()**2 == ratio.subs(m, count)
        assert enlarged.extract(rows, rows) == base.extract(rows, rows)
    # A flat ladder K on every shell retains capture and the floor K >= I/11.
    # The loss is solely in conditional purity; complete shells have equal regular weights.
    shell_ratio = (block**2).trace() / block.trace()**2
    assert shell_ratio == sp.Rational(106913, 167281)
    for count in (1, 3, 8):
        flat = sp.diag(*([block] * count))
        regular_rows = list(range(0, 3 * count, 3))
        reg = flat.extract(regular_rows, regular_rows)
        assert reg.trace() / flat.trace() == sp.Rational(264, 409)
        assert (reg**2).trace() / reg.trace()**2 == sp.Rational(1, count)
        assert (flat**2).trace() / flat.trace()**2 == shell_ratio / count


def test_clock_blind_multiplicity_restores_the_commuting_orbit():
    # In the seed only the first of two shells is accepted. The shell shift
    # leaves that window; a spectator shift always commutes with the same clock.
    block = feedback_block()
    seed_projection = sp.diag(sp.eye(3), sp.zeros(3))
    shell_shift = sp.kronecker_product(sp.Matrix([[0, 0], [1, 0]]), sp.eye(3))
    first = sp.eye(6)[:, 0]
    assert seed_projection * shell_shift * first == sp.zeros(6, 1)
    assert shell_shift * seed_projection * first != sp.zeros(6, 1)
    for copies in (2, 3, 5):
        shift = sp.zeros(copies)
        for j in range(copies-1):
            shift[j+1, j] = 1
        shift = sp.kronecker_product(shift, sp.eye(6))
        projection = sp.kronecker_product(sp.eye(copies), seed_projection)
        assert projection * shift == shift * projection
        vector = sp.eye(6*copies)[:, 0]
        orbit = sp.Matrix.hstack(*(shift**j * vector for j in range(copies)))
        assert projection * orbit == orbit and orbit.T * orbit == sp.eye(copies)

        weight = sp.kronecker_product(sp.eye(copies), block)
        regular = weight[::3, ::3]
        assert regular.trace() / weight.trace() == block[0, 0] / block.trace()
        for n in (2, 3):
            seed_ratio = (block**n).trace() / block.trace()**n
            factor = sp.Integer(copies)**(1-n)
            assert (weight**n).trace() / weight.trace()**n == factor * seed_ratio
            assert (regular**n).trace() / regular.trace()**n == factor
