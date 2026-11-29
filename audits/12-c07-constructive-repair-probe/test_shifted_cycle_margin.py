"""Move the scalar subtraction inside a verified gap for the same cut family."""

from sympy import Matrix, Rational, simplify, sqrt, symbols

from r3_cycle_gluing import boosted_cycle_cut, boosted_pair


def test_gap_shift_changes_the_required_signed_gluing_estimate():
    # Same boosted operator and reference vector as the summable-margin control.
    half = Rational(1, 2)
    def margin(j):
        return half**(j+2)

    o, u = boosted_pair(margin(0))
    ref = Matrix([0, 1, 1, 0])
    uncut_response = (ref.T * (u.T * o * u - o) * ref)[0] / ref.dot(ref)
    middle = (half + uncut_response) / 2
    assert uncut_response == 1 and middle == Rational(3, 4)
    for cycles in ((0,), (4, 9), tuple(range(13)), tuple(range(2, 19))):
        mass, original = boosted_cycle_cut(cycles, margin)
        shifted = original - (middle-half) * mass
        assert -1 < original < 0
        assert shifted <= -(uncut_response-middle) * mass
        assert shifted == -(mass / 4) - 2 * sum(margin(j) for j in cycles)


def test_signed_lower_slope_can_suffice_without_any_finite_lower_bound():
    # Positive differences of successive square roots: gains decrease with j.
    # For any N selected cycles their sum is at most the first N gains.
    def margin(j):
        return (sqrt(j+1) - sqrt(j)) / 4

    j = symbols("j", positive=True)
    assert simplify(4 * margin(j) * (sqrt(j+1) + sqrt(j))) == 1
    for count in (1, 4, 9, 16):
        rank, z = boosted_cycle_cut(range(count), margin)
        assert z == -sqrt(count)/2
        _, late = boosted_cycle_cut(range(count, 2*count), margin)
        assert simplify(late - (sqrt(count)-sqrt(2*count))/2) == 0
        assert z < late < 0
        # Lower envelope Z >= -rank/8 - 1/4 for every complete cut, since
        # count+1 >= 2 sqrt(count); initial segments approach minus infinity.
        assert z >= -rank/8 - Rational(1, 4)
        # With a *uniform* 1/4 gap (and c=1), intersecting that envelope
        # with Z <= -rank/4 would allow only rank <= 2.
        _, fixed = boosted_cycle_cut(range(count), lambda _: Rational(1, 4))
        assert (fixed >= -rank/8 - Rational(1, 4)) == (rank <= 2)
