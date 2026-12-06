"""Check what a regular block must control to bound a full replica ratio."""

import sympy as sp


def rotated_compression(rank, floor):
    """First rank basis vectors of a single operator on ell^2 for each floor.

    Rotate each adjacent eigenpair of w_j=max(2**(-j), floor) by pi/4.
    An odd cutoff splits an eigenpair. The leading three-dimensional block
    is the same for floor=0 and floor=1/8, and has coherence with its complement.
    """
    result = sp.zeros(rank)
    for j in range(0, rank, 2):
        upper = max(sp.Rational(1, 2)**j, floor)
        lower = max(sp.Rational(1, 2)**(j+1), floor)
        mean = (upper + lower) / 2
        result[j, j] = mean
        if j+1 < rank:
            result[j+1, j+1] = mean
            result[j, j+1] = result[j+1, j] = (upper - lower) / 2
    return result


def test_identical_regular_block_requires_one_copy_weight_control():
    for rank in (5, 10, 31, 64):
        summable = rotated_compression(rank, sp.S.Zero)
        bounded_below = rotated_compression(rank, sp.Rational(1, 8))
        core = summable[:3, :3]
        assert core == bounded_below[:3, :3]
        core_purity = (core**2).trace() / core.trace()**2
        assert core_purity == sp.Rational(329, 729)

        # Bias the modeled conditional state toward its leading eigenvector.
        # The modeled purity overestimates the physical conditional purity.
        conditional = core / core.trace()
        leading = sp.Matrix([1, 1, 0])
        projector = leading * leading.T / leading.dot(leading)
        regular = (3*conditional + projector)/4
        regular_norm = sp.sqrt((regular**2).trace())
        delta = sp.sqrt(((regular - conditional)**2).trace())
        assert regular_norm**2 > core_purity
        assert 0 < delta < regular_norm

        for weight in (summable, bounded_below):
            state = weight / weight.trace()
            fraction = state[:3, :3].trace()
            hidden = state[3:, 3:]
            coherence = state[:3, 3:]
            leakage = (coherence * coherence.T).trace()
            full_purity = (state**2).trace()
            assert leakage > 0
            assert full_purity >= fraction**2 * (regular_norm - delta)**2
            assert (state**3).trace() >= fraction**3 * (conditional**3).trace()
            assert full_purity == fraction**2 * core_purity + (hidden**2).trace() + 2*leakage

        # Geometric spectrum. The complete rotated pairs retain their
        # eigenvalues; only the final diagonal entry of an odd cut remains.
        paired = 2*(rank//2)
        last = sp.Rational(3, 4) / 2**paired if rank % 2 else 0
        trace = 2*(1 - sp.Rational(1, 2)**paired) + last
        cyclic = sp.Rational(4, 3)*(1 - sp.Rational(1, 4)**paired) + last**2
        assert summable.trace() == trace
        assert (summable**2).trace() == cyclic
        assert core.trace() / trace >= sp.Rational(27, 32)

        # Same regular block, infinitely many orthogonal tail states of
        # weight 1/8. The full purity vanishes although core_purity is fixed.
        assert bounded_below.trace() == sp.Rational(rank + 11, 8)
        assert (bounded_below**2).trace() / bounded_below.trace()**2 == sp.Rational(
            rank + 81, (rank + 11)**2
        )
