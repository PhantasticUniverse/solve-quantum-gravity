import math

import numpy as np
import sympy as sp

from matter_comparison import radial_transform, sector_density


def test_fixed_total_momentum_shells_and_spin_trace():
    """Recover both UV powers at interior configurations and the transverse Dirac numerator."""
    k, p = np.array([0, 0, 1/3]), np.array([1/3, 0, -1/6])
    scalar = np.array([k, p, -k, -p, [0.1, 0.17, 0.14]])
    zero = np.zeros(3)
    scalar_value = 1 / (2**6 * np.prod(np.linalg.norm(scalar, axis=1))
                        * np.linalg.norm(scalar.sum(axis=0)))
    qed_value = (8/5) / (2/3)
    for cutoff in (1, 2, 7):
        assert math.isclose(sector_density(scalar, zero, cutoff), scalar_value * cutoff**9)
        assert math.isclose(sector_density([k, p], zero, cutoff, True), qed_value * cutoff**5)
    assert sector_density([2*k, 2*k], zero, 1, True) == 0
    gamma0 = np.diag([1, 1, -1, -1])
    pauli = [np.array([[0, 1], [1, 0]]), np.array([[0, -1j], [1j, 0]]),
             np.diag([1, -1])]
    null = np.zeros((2, 2))
    gamma = [np.block([[null, m], [-m, null]]) for m in pauli]
    def slash(v):
        return np.linalg.norm(v) * gamma0 - sum(x*g for x, g in zip(v, gamma))
    for total in (zero, [0.09, -0.05, 0.26], [0.25, 0.1, 0.4]):
        partner = np.asarray(total) - k - p
        transverse = sum(np.trace(slash(p) @ g @ slash(partner) @ g) for g in gamma[:2])
        normalized = transverse.real / (4 * np.linalg.norm(p) * np.linalg.norm(partner))
        assert 0 < normalized <= 4 and abs(transverse.imag) < 1e-14
        assert abs(normalized - 2*np.linalg.norm(k)*sector_density([k, p], total, 1, True)) < 1e-14
    for modes, qed in ((scalar, False), ([k, p], True)):
        target = sector_density(modes, zero, 1, qed)
        errors = [abs(sector_density(modes, [0.1, 0, 0], lam, qed)
                      / lam**(5 if qed else 9) - target) for lam in (4, 64, 1024)]
        assert errors[0] > 8*errors[1] > 64*errors[2] > 0


def test_ball_parseval_weight_and_signed_null_variation():
    """Derive the Fourier weight, squared spatial integral and first inward variation."""
    u, b, z, delta = sp.symbols("u b z delta", positive=True)
    bell = b * (1 - u**2) / 2
    measure = 4 * sp.pi * b**3 * u**2
    ft = sp.integrate(measure * bell * sp.sin(z*u)/(z*u), (u, 0, 1))
    assert sp.simplify(ft - radial_transform(b, z)) == 0
    assert sp.limit(ft, z, 0) == 4*sp.pi*b**4/15
    parseval = sp.integrate(measure * bell**2, (u, 0, 1))
    assert parseval == 8*sp.pi*b**5/105
    inward = sp.diff(parseval.subs(b, b-delta), delta).subs(delta, 0)
    assert inward == -8*sp.pi*b**4/21
