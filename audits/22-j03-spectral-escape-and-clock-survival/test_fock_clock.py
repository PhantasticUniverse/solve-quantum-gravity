"""Part I.C: multi-mode Gaussian/Fock clocks, the summability phase boundary, Audit 17 Wallis law, Audit 19 limits."""

import itertools
import math
from fractions import Fraction

import numpy as np
import sympy as sp

from fock_clock import (
    audit19_laplace,
    excited_count_tail,
    filtered_fidelity,
    gaussian_fidelity_quadrature,
    laplace_weight,
    low_focusing_mass,
    squeeze_of_filter,
    squeezed_number_law,
    squeezed_vacuum_fock,
    survival_amplitude,
    survival_probability,
    wallis,
)


def test_squeezed_clock_wallis_law_and_exact_survival_amplitude():
    """One squeezed-number mode: the reference vacuum's clock law is P(n = 2m) = sech r b_m tanh^{2m} r with Audit 17's
    Wallis weights b_m (checked against an independent truncated-Fock construction of S(r)|0>), normalised by
    sum b_m q^m = (1 - q)^{-1/2}; Audit 17's Wallis identities (antidiagonal convolution = 1, inclusive unit-gain sum =
    (2n + 1) b_n) hold exactly.  Multi-mode: for every l below the first excitation ||P_N Omega_0||^2 = prod sech r_k
    exactly, and the exact dynamic programme agrees with brute-force enumeration above it."""
    for r in (0.3, 0.8, 1.2):
        law = squeezed_number_law(r, 20)
        amp = squeezed_vacuum_fock(r, 400)
        assert np.allclose(amp[0:41:2] ** 2, law, atol=1e-12) and np.allclose(amp[1:41:2], 0, atol=1e-12)
        assert np.sum(amp[::2] < 0) > 0  # signed amplitudes (-tanh r)^m: the law is a modulus, not a sign
        assert math.isclose(float(squeezed_number_law(r, 400).sum()), 1.0, rel_tol=1e-12)
    q = sp.symbols("q")
    series = sp.series((1 - q) ** sp.Rational(-1, 2), q, 0, 25).removeO()
    assert all(sp.Rational(wallis(m).numerator, wallis(m).denominator) == series.coeff(q, m) for m in range(25))
    for n in range(30):
        assert sum(wallis(j) * wallis(n - j) for j in range(n + 1)) == 1  # Audit 17 wallis_cauchy_square_one
        assert sum(wallis(j) for j in range(n + 1)) == (2 * n + 1) * wallis(n)  # wallis_unit_sum_exact
    assert wallis(3) == Fraction(5, 16)
    rs = [0.9, 0.4, 0.7, 0.2, 1.1]
    assert math.isclose(survival_probability(rs, [1] * 5, 1), survival_amplitude(rs), rel_tol=1e-14)
    assert math.isclose(survival_amplitude(rs), float(np.prod(1 / np.cosh(rs))), rel_tol=1e-14)
    rs3, om3 = [0.6, 1.0, 0.3], [1, 2, 1]
    for ell in (0, 2, 4, 6, 9):
        laws = [squeezed_number_law(r, 6) for r in rs3]
        brute = sum(laws[0][a] * laws[1][b] * laws[2][c] for a, b, c in itertools.product(range(7), repeat=3)
                    if 2 * (a * om3[0] + b * om3[1] + c * om3[2]) <= ell)
        assert math.isclose(survival_probability(rs3, om3, ell), brute, rel_tol=1e-12)


def test_kakutani_phase_boundary_and_borel_cantelli_escape():
    """Phase boundary Delta_k = 1 - sech r_k: inf_N ||P_N Omega_0|| > 0 iff sum Delta_k < inf (iff sum r_k^2 < inf, the
    Shale condition).  Two-sided bounds exp(-sum r^2/2) <= prod sech r_k <= exp(-sum (r^2/2 - r^4/12)).  Escape phase
    r_k = 0.8/sqrt k: every finite-mode vector escapes (vacuum tail factor), at every threshold l (at most l/2 modes can
    leave their ground state; Borel-Cantelli tail -> 0); fixed-N clock-scale limit l -> inf still gives 1 (the
    Sec. 5.2 order), fixed-l resolution limit gives 0 (fn. 18 order).  Migrating all the squeezing to the top mode,
    cosh R_N = prod cosh r_k, gives the same vacuum overlap and a weakly null accepted state."""
    surv = [0.8 / k for k in range(1, 4097)]
    esc = [0.8 / math.sqrt(k) for k in range(1, 4097)]
    for rs in (surv, esc):
        for n in (16, 256, 4096):
            p = survival_amplitude(rs[:n])
            s2 = sum(r * r for r in rs[:n])
            s4 = sum(r**4 for r in rs[:n])
            assert math.exp(-s2 / 2) <= p <= math.exp(-(s2 / 2 - s4 / 12))
    p_s = [survival_amplitude(surv[:n]) for n in (256, 1024, 4096)]
    assert p_s[0] - p_s[2] < 1e-3 and p_s[2] > math.exp(-0.32 * math.pi**2 / 6) > 0.5
    p_e = [survival_amplitude(esc[:n]) for n in (256, 1024, 4096)]
    for a, b in zip(p_e, p_e[1:]):
        assert math.isclose(math.log(a / b) / math.log(4), 0.32, rel_tol=0.01)  # N^{-0.32}: sum Delta diverges
    # a finite-mode vector phi (arbitrary on modes <= 3, vacuum beyond): ||P_N phi||^2 <= ||phi||^2 prod_{3<k<=N} sech r_k
    tail = [survival_amplitude(esc[3:n]) for n in (64, 1024, 4096)]
    assert tail[0] > tail[1] > tail[2] and math.isclose(math.log(tail[1] / tail[2]) / math.log(4), 0.32, rel_tol=0.02)
    const = [0.5] * 4096  # constant squeezing: Delta_k = 1 - sech(1/2), geometric escape
    tail_c = [survival_amplitude(const[3:n]) for n in (64, 1024)]
    assert tail_c[0] < 1e-3 and tail_c[1] < 1e-50
    # every threshold: l = 6 with unit omegas allows at most 3 excited modes (each excitation costs >= 2)
    for fam in (esc, const):
        deltas = [1 - 1 / math.cosh(r) for r in fam]
        for n in (32, 256, 2048):
            assert survival_probability(fam[:n], [1] * n, 6) <= excited_count_tail(deltas[:n], 3) + 1e-15
    deltas_s = [1 - 1 / math.cosh(r) for r in surv]
    deltas_c = [1 - 1 / math.cosh(r) for r in const]
    assert excited_count_tail(deltas_c[:256], 3) < 1e-9 < 0.99 < excited_count_tail(deltas_s[:2048], 3)
    slow = [survival_probability(esc[:n], [1] * n, 6) for n in (32, 256, 2048)]
    assert slow[0] > slow[1] > slow[2]  # the borderline family escapes too, slowly
    # limit-order split at fixed resolution N = 64 (clock scale l -> inf) versus fixed l, N -> inf
    fixed_n = [survival_probability(const[:64], [1] * 64, ell) for ell in (2, 40, 400)]
    assert fixed_n[0] < 0.01 < fixed_n[1] < fixed_n[2] and 1 - 1e-12 < fixed_n[2] < 1 + 1e-12
    fixed_l = [survival_probability(const[:n], [1] * n, 40) for n in (64, 512, 4096)]
    assert fixed_l[0] > 0.99 and fixed_l[1] < 1e-9 and fixed_l[2] < 1e-100
    # migration of the accumulated squeezing to mode N: cosh R_N = prod cosh r_k
    for rs in (surv, esc, const):
        for n in (64, 2048):
            big_r = math.acosh(float(np.prod(np.cosh(rs[:n]))))
            assert math.isclose(1 / math.cosh(big_r), survival_amplitude(rs[:n]), rel_tol=1e-9)
    r_surv = [math.acosh(float(np.prod(np.cosh(surv[:n])))) for n in (64, 4096)]
    r_esc = [math.acosh(float(np.prod(np.cosh(esc[:n])))) for n in (64, 4096)]
    assert r_surv[1] - r_surv[0] < 0.01 < 0.5 < r_esc[1] - r_esc[0]


def test_audit19_filtered_vacuum_and_classical_quantum_boundaries():
    """Composition with Audit 19 (fullspace.damped_shear, v_k = 1/(2 s_b k), a_k = t k^2 v_k): Z_N(1) = 1/sqrt((N+1)!)
    exactly at t = s_b = 1 (and at t = s_b = 3; Z depends on t/s_b only); the normalised low-focusing filter
    chi_N = e^{-X_N/2} Omega_0 / || . || is the squeezed vacuum with e^{2 r_k} = 1 + 2 a_k and |<Omega_0, chi_N>|^2 = Z_N(1/2)^2 / Z_N(1) = prod sqrt(1 + 2a)/(1 + a) = prod sech r_k
    (checked symbolically and by direct Gaussian quadrature).  Phase boundaries differ: the multiplication clock's
    low-focusing mass survives iff sum a_k < inf, the filtered state survives iff sum a_k^2 < inf
    (F_N >= exp(-sum a^2/2)); a_k = 1/k evacuates classically (fn. 18) while chi_N keeps fidelity > exp(-pi^2/12)."""
    for n in range(1, 13):
        z1 = audit19_laplace(n, 1, 1)
        assert sp.simplify(z1 * sp.sqrt(sp.factorial(n + 1))) == 1
        ratio = sp.simplify(audit19_laplace(n, sp.Rational(1, 2), 1) ** 2 / z1)
        target = sp.Mul(*[sp.sqrt(1 + k) / (1 + sp.Rational(k, 2)) for k in range(1, n + 1)])
        assert sp.simplify(ratio - target) == 0
        a_k = [k / 2 for k in range(1, n + 1)]
        assert math.isclose(float(ratio), filtered_fidelity(a_k), rel_tol=1e-12)
        assert math.isclose(filtered_fidelity(a_k), survival_amplitude([squeeze_of_filter(a) for a in a_k]), rel_tol=1e-12)
        # the float Laplace weight Z(t) = prod (1 + 2 t a_k)^{-1/2} at t = 1/2 and t = 1 against the exact Audit 19 product
        half = laplace_weight(a_k, 0.5)
        assert math.isclose(half, float(audit19_laplace(n, sp.Rational(1, 2), 1)), rel_tol=1e-12)
        assert math.isclose(half**2 / laplace_weight(a_k, 1.0), filtered_fidelity(a_k), rel_tol=1e-12)
        # s_b enters only through t/s_b: a_k = t k/(2 s_b), so Z_N(t = s_b) = 1/sqrt((N+1)!) for every s_b
        z3 = sp.Mul(*[(1 + sp.Rational(2 * k, 3)) ** sp.Rational(-1, 2) for k in range(1, n + 1)])  # t = 2, s_b = 3
        assert sp.simplify(audit19_laplace(n, 2, 3) - z3) == 0
        assert sp.simplify(audit19_laplace(n, 3, 3) * sp.sqrt(sp.factorial(n + 1))) == 1
    for a in (0.5, 3.0, 10.0):
        assert math.isclose(gaussian_fidelity_quadrature(1.0, 1 / (1 + 2 * a)), math.sqrt(1 + 2 * a) / (1 + a),
                            rel_tol=1e-12)
    # Audit 19's own weights: superexponential escape of the filtered states
    f_audit19 = [filtered_fidelity([k / 2 for k in range(1, n + 1)]) for n in (4, 8, 16)]
    assert f_audit19[0] > f_audit19[1] > f_audit19[2] > 3e-4 and filtered_fidelity([k / 2 for k in range(1, 65)]) < 1e-27
    # the window sum a^2 < inf = sum a
    for n in (100, 1000, 10000):
        harmonic = [1 / k for k in range(1, n + 1)]
        fid = filtered_fidelity(harmonic)
        assert fid >= math.exp(-0.5 * sum(a * a for a in harmonic)) > math.exp(-math.pi**2 / 12)
        # prod_k (1 + 2/k)^{-1/2} = sqrt(2 / ((N + 1)(N + 2))): the classical Laplace weight evacuates like 1/N
        assert math.isclose(laplace_weight(harmonic), math.sqrt(2 / ((n + 1) * (n + 2))), rel_tol=1e-9)
    # fn. 18 order: P(X_N <= 2) <= e^2 Z_N -> 0 (here e^2 sqrt(2/((N+1)(N+2))) at N = 10^4)
    assert math.isclose(low_focusing_mass([1 / k for k in range(1, 10001)], 2.0),
                        math.exp(2) * math.sqrt(2 / (10001 * 10002)), rel_tol=1e-9)
    # escape direction of the a^2 boundary: h(a) = log(1 + a) - log(1 + 2a)/2 >= min(a^2, 1)/8, so
    # F_N <= exp(-sum min(a_k^2, 1)/8) -> 0 whenever sum a_k^2 = inf
    a = sp.symbols("a", nonnegative=True)
    hfun = sp.log(1 + a) - sp.log(1 + 2 * a) / 2
    assert sp.simplify(sp.diff(hfun, a) - a / ((1 + a) * (1 + 2 * a))) == 0  # h increasing: h(a) >= h(1) for a >= 1
    gfun = hfun - a**2 / 8
    assert sp.simplify(sp.diff(gfun, a) * 4 * (1 + a) * (1 + 2 * a) - a * (3 - 3 * a - 2 * a**2)) == 0
    assert gfun.subs(a, 0) == 0 and float(gfun.subs(a, 1)) > 0.018 and float(hfun.subs(a, 1)) > sp.Rational(1, 8)
    grid = np.linspace(0, 1, 4001)  # g rises on [0, a*] and falls on [a*, 1]: positive at both ends => g >= 0
    assert np.all(np.log1p(grid) - 0.5 * np.log1p(2 * grid) >= grid**2 / 8 - 1e-15)
    for fam in ([1 / math.sqrt(k) for k in range(1, 4001)], [k / 2 for k in range(1, 33)],
                [1 / k for k in range(1, 4001)], [0.3] * 200):
        upper = math.exp(-sum(min(x * x, 1.0) for x in fam) / 8)
        assert math.exp(-0.5 * sum(x * x for x in fam)) <= filtered_fidelity(fam) <= upper
    root = [1 / math.sqrt(k) for k in range(1, 4001)]
    assert filtered_fidelity(root) < 0.05 and laplace_weight(root) < 1e-20
    square = [1 / k**2 for k in range(1, 4001)]
    assert filtered_fidelity(square) >= math.exp(-0.5 * sum(a * a for a in square)) > 0.5 and laplace_weight(square) > 0.15
