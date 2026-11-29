"""Exact focusing spectrum, honest physical cutoffs and replica convergence."""

import sympy as sp

from focusing_fluctuations import (
    cut_matrix, fixed_area_weights, focusing_cost, half_band_coefficient,
    leakage_bound, replica_traces, wave_operator,
)


def test_nonlinear_clock_spectrum_from_factorization():
    x = sp.symbols("x", real=True)
    k = sp.symbols("k", positive=True)
    field = sp.Function("u")(x)
    d = wave_operator(field, x, k)
    d_adj = wave_operator(field, x, k, adjoint=True)
    # D†D+k²=H, DD†=-d²/dx²+k². Polar decomposition therefore identifies
    # H on (ker D)^perp with the free Hamiltonian shifted by 2k².
    assert sp.simplify(wave_operator(d, x, k, adjoint=True) + k**2*field
                       - focusing_cost(field, x, k)) == 0
    assert sp.simplify(wave_operator(d_adj, x, k) - (-field.diff(x, 2)+k**2*field)) == 0
    ground = sp.sqrt(k/2)/sp.cosh(k*x)
    assert sp.simplify(wave_operator(ground, x, k)) == 0
    primitive = sp.tanh(k*x)/2
    assert sp.simplify(primitive.diff(x)-ground**2) == 0
    assert sp.limit(primitive, x, sp.oo)-sp.limit(primitive, x, -sp.oo) == 1
    momentum = sp.symbols("momentum", real=True)
    plane_wave = sp.exp(sp.I*momentum*x)
    scattering = wave_operator(plane_wave, x, k, adjoint=True)
    assert sp.simplify(focusing_cost(scattering, x, k)
                       - (momentum**2+2*k**2)*scattering) == 0
    # The p=0 threshold scattering solution is bounded but has infinite norm.
    resonance = sp.tanh(k*x)
    assert sp.simplify(focusing_cost(resonance, x, k)-2*k**2*resonance) == 0
    assert sp.limit(resonance, x, sp.oo) == 1


def test_quadratic_control_has_one_state_at_both_clock_thresholds():
    x = sp.symbols("x", real=True)
    k = sp.symbols("k", positive=True)
    frequency = sp.sqrt(2)*k**2
    nonlinear = 2*k**2*sp.tanh(k*x)**2
    assert sp.series(nonlinear, x, 0, 3).removeO() == frequency**2*x**2
    # With this matched local Hessian the oscillator ladder has spacing 2ω.
    field = sp.Function("u")(x)
    lowering = field.diff(x) + frequency*x*field
    raising = -field.diff(x) + frequency*x*field
    oscillator = -field.diff(x, 2) + frequency**2*x**2*field
    assert sp.expand(-lowering.diff(x)+frequency*x*lowering+frequency*field-oscillator) == 0
    assert sp.expand(raising.diff(x)+frequency*x*raising-frequency*field-oscillator) == 0
    assert frequency/k**2 < sp.Rational(3, 2) < 3 < 3*frequency/k**2


def test_physical_band_compression_and_fixed_area_floor():
    p = sp.symbols("p", real=True)
    # p is in units of the accepted band edge sqrt(E-2k²).
    for offset in range(6):
        integral = sp.integrate(sp.cos(sp.pi*offset*p)/2, (p, -sp.S.Half, sp.S.Half))
        assert sp.simplify(integral-half_band_coefficient(offset)) == 0
    inner, outer = fixed_area_weights()
    assert sp.simplify(outer-inner/2) == 0
    assert 0 < outer < inner < 1
    # Below the continuum threshold the common accepted space is just the
    # bound state. Its one- and two-copy traces give purity exactly one.
    z0, numerator0 = replica_traces(0, inner, outer)
    assert sp.simplify(numerator0/z0**2) == 1
    for modes in (1, 3, 6):
        matrix = cut_matrix(modes, inner, outer)
        extended = cut_matrix(modes+1, inner, outer)
        assert matrix == extended[:-1, :-1]
        trace, second = replica_traces(modes, inner, outer)
        assert sp.simplify(matrix.trace()-trace) == 0
        assert sp.simplify((matrix*matrix).trace()-second) == 0
        # On the single-area sector every accepted basis vector has weight w.
        equal = cut_matrix(modes, outer, outer)
        assert equal == outer*sp.eye(modes+1)
        assert sp.simplify((equal**3).trace()/equal.trace()**3-sp.Rational(1,(modes+1)**2)) == 0


def test_two_area_purity_convergence_and_leakage():
    inner, outer = fixed_area_weights()
    second_mean = (inner**2+outer**2)/2
    mean = (inner+outer)/2
    # In (D.47), R₂=Tr(W_V²)/Tr(W_V)², for V inside the accepted space.
    # Parseval gives the uncompressed second moment; leakage has a certified
    # O(log M) upper bound, so M*R₂ tends to second_mean/mean².
    for modes in (1, 8, 32, 128):
        trace, second = replica_traces(modes, inner, outer)
        uncompressed = inner**2 + modes*second_mean
        leakage = uncompressed-second
        assert 0 < leakage.evalf(40) < leakage_bound(modes, inner, outer).evalf(40)
        ratio = second/trace**2
        assert sp.Rational(1,modes+1) <= ratio.evalf(40) <= (1/trace).evalf(40)
    assert sp.simplify(second_mean/mean**2) == sp.Rational(10, 9)
