"""Regular focusing spectrum, occupation multiplicities, and D.48-D.49 integrals."""

import mpmath as mp
import sympy as sp

from regular_saddle import (
    AREA_MAX,
    angular_shells,
    energy,
    gaussian_preparation_integrals,
    midpoint_integrals,
    occupation_sectors,
    radial_forms,
    radial_profiles,
    regular_integrals,
)


def test_angular_constraint_pairing_and_focusing_spectrum():
    v = sp.Symbol("v", positive=True)
    h, connection = radial_profiles(v)
    bounds = (v, sp.Rational(1, 2), 1)
    for mode, w in zip(h, connection):
        assert all(f.subs(v, endpoint) == 0 for f in (mode, w) for endpoint in bounds[1:])
        assert sp.expand((v**2*w).diff(v) + v**2*mode.diff(v)/2) == 0
        for other in h:
            # D.42b, after cancellation of t_j with w = varpi / t_j.
            residual = v**2*(mode.diff(v)*other - 2*w*other.diff(v))
            assert sp.integrate(sp.expand(residual), bounds) == 0

    b12, h_gram, w_gram = radial_forms()
    assert b12 == -sp.Rational(1, 6160)
    assert all(g[0, 0] > 0 and g.det() > 0 for g in (h_gram, w_gram))
    g2 = h_gram + 2*w_gram
    s = sp.Symbol("s", positive=True)
    omega = s*sp.Matrix([[0, b12], [-b12, 0]])
    evolution = omega.inv()*2*g2
    assert evolution**2 == -4*g2.det()*sp.eye(2)/(s*b12)**2
    assert sp.simplify(2*sp.sqrt(g2.det())/abs(b12) - sp.sqrt(47909631)/2304) == 0


def test_microcanonical_count_including_equal_mode_pairs():
    _, h_gram, w_gram = radial_forms()
    shells = angular_shells(h_gram, w_gram)
    assert len(shells) == 13  # j=2 through 14; W>0 makes all later costs larger.
    assert [g for _, g in shells] == [2*(2*j+1) for j in range(2, 15)]
    g2 = h_gram + 2*w_gram
    g15 = h_gram + sp.Rational(14*17, 2)*w_gram
    assert shells[0][0] == 1
    assert shells[-1][0] < AREA_MAX**2 < g15.det()/g2.det()
    sectors = occupation_sectors(shells)
    assert len(sectors) == 32
    counts = [sum(g for occupation, g in sectors if len(occupation) == n) for n in (0, 1, 2)]
    assert counts == [1, 442, 5344]
    assert dict(sectors)[(sp.S.One, sp.S.One)] == 55  # ten j=2 flavors, repeated occupation allowed


def test_regular_replica_ratio_and_disk_with_midpoint_enclosures():
    _, h_gram, w_gram = radial_forms()
    sectors = occupation_sectors(angular_shells(h_gram, w_gram))
    with mp.workdps(60):
        z1, cyclic, volume = regular_integrals(sectors)
        ratio = cyclic / z1**2
        bound = 1/volume
        assert abs(ratio - mp.mpf("0.0001084103930221874697531757454957311410")) < mp.mpf("1e-39")
        assert abs(bound - mp.mpf("0.0000749671760209260552163223176316294862")) < mp.mpf("1e-39")
        previous_width = None
        for panels in (16, 32, 64):
            z1_mid, cyclic_mid, vol_mid, z1_err, vol_err = midpoint_integrals(sectors, panels)
            assert 0 < z1-z1_mid < z1_err
            assert 0 < volume-vol_mid < vol_err
            assert abs(cyclic_mid-cyclic) < mp.mpf("1e-55")
            lower = cyclic_mid/(z1_mid+z1_err)**2
            upper = cyclic_mid/z1_mid**2
            assert 1/(vol_mid+vol_err) < bound < 1/vol_mid < lower < ratio < upper
            width = upper-lower
            if previous_width is not None:
                assert width < previous_width*mp.mpf("0.251")
            previous_width = width
        assert width < mp.mpf("4.5e-10")


def test_gaussian_area_preparation_in_regular_replica_ratio():
    """Compare Eq. (5.25) in D.48 with two-precision adaptive quadrature."""
    _, h_gram, w_gram = radial_forms()
    sectors = occupation_sectors(angular_shells(h_gram, w_gram))
    for digits in (35, 60):
        with mp.workdps(digits):
            upper = mp.mpf(5)/2
            center, width = upper/2, mp.mpf(1)/2
            z1, z2 = gaussian_preparation_integrals(sectors, center, width)
            volume = regular_integrals(sectors)[2]
            direct_one, direct_cyclic = [], []
            for squares, count in sectors:
                e = energy(squares)

                def k(s):
                    fb = mp.exp(-(s-center)**2/(2*width**2))
                    return mp.exp((s-upper)/2-e)*fb

                direct_one.append(count*mp.quadgl(k, [e, upper]))
                direct_cyclic.append(count*mp.quadgl(lambda s: k(s)**2/mp.exp(s), [e, upper]))
            tol = mp.mpf(10)**(5-digits)
            assert abs(mp.fsum(direct_one)/z1-1) < tol
            assert abs(mp.fsum(direct_cyclic)/z2-1) < tol
            ratio = z2/z1**2
            expected = mp.mpf("0.000607586598749068225837752610532392850822502579704176111044")
            assert abs(ratio/expected-1) < tol
            assert ratio > 1/volume
