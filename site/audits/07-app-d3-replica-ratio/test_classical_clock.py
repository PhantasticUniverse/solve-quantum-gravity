"""Exact classical clock on one fixed-area generator, Eqs. (3.26c), (3.27).

Set rho_S=p_epsilon=1, epsilon=1/2. The diagonal conformal metric has
z¹=q h(v), z²=0 in (4.21). This tests a single profile and a local clock
threshold, with no assignment of a quantum state count or an angular average.
"""

import sympy as sp


def test_exact_generator_clock_bounds_shear_beyond_quadratic_order():
    v = sp.Symbol("v", positive=True)
    q = sp.Symbol("q", real=True)
    cap = sp.Rational(1, 2)
    h = 16*(v-cap)*(1-v)
    assert h.subs(v, cap) == h.subs(v, 1) == 0
    metric = sp.diag(sp.exp(q*h), sp.exp(-q*h))
    shear_squared = sp.simplify(sp.trace((metric.inv()*metric.diff(v))**2))
    assert sp.expand(shear_squared - 2*q**2*h.diff(v)**2) == 0

    # Xi=q² I(v) is monotone. On [3/4,1], I ≥ 3/4; hence for any L
    # clock(q) ≤ L implies q² ≤ (4/3) log(4L).
    focusing = sp.Poly(sp.integrate(v*h.diff(v)**2/4, (v, cap, v)), v)
    assert [focusing.eval(x) for x in (cap, sp.Rational(3, 4), 1)] == [0, sp.Rational(3, 4), 2]
    assert sp.expand(focusing.diff().as_expr() - v*h.diff(v)**2/4) == 0

    # Integrate powers exactly. On 0 ≤ q²I ≤ x_max, terms beyond degree N
    # have ratio ≤ x_max/(N+2), giving a uniform geometric remainder bound.
    order = 12
    moments = []
    for n in range(order+1):
        primitive = (focusing**n).integrate()
        moments.append(primitive.eval(1)-primitive.eval(cap))

    # At q=1, the q² approximation allows the deformation. The positive
    # q⁴ term alone puts the exact clock above the unit cutoff.
    assert moments[0]+moments[1] == sp.Rational(9, 10)
    assert moments[0]+moments[1]+moments[2]/2 == sp.Rational(691, 630)

    def enclose_clock(amplitude):
        x_max = amplitude**2*focusing.eval(1)
        lower = sum(amplitude**(2*n)*moment/sp.factorial(n) for n, moment in enumerate(moments))
        tail = (1-cap)*x_max**(order+1)/sp.factorial(order+1)/(1-x_max/(order+2))
        return lower, lower+tail

    small = sp.Rational(89538, 100000)
    large = sp.Rational(89539, 100000)
    assert enclose_clock(small)[1] < 1 < enclose_clock(large)[0]
