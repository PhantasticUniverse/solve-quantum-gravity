import math

import mpmath as mp
import numpy as np

from fock_bound import corner_peak, gram_logs, model_envelope, phase_volume


def test_weyl_plancherel_volume_and_angular_commutator():
    """Integrate a Gaussian Weyl kernel in midpoint/difference variables for each pair."""
    epsilon, s, decay, hbar, newton = 0.37, 12.0, 0.71, 0.81, 0.26
    rho_squared = (4 * newton * hbar * s) / (4 * math.pi)
    cy = 16 * math.pi * newton / (epsilon**2 * rho_squared)
    a = decay * epsilon**4 / 8
    d = (1 - epsilon) / 2
    for ell in (0, 2, 5):
        # Pole addition theorem from normalized m=0 zonal harmonics.
        heff = hbar * sum((2 * j + 1) / (4 * math.pi) for j in range(ell + 1))
        product = 1
        for n in range(1, 5):
            with mp.workdps(30):
                omega = mp.pi * n / d
                # Kernel of exp[-a(omega^2 q^2 + cy^2 p^2)/2], Fourier transform in p.
                midpoint = mp.quad(lambda x: mp.exp(-a * (omega * x)**2), [-mp.inf, mp.inf])
                delta = mp.quad(lambda y: mp.exp(-(y / (heff * cy))**2 / a),
                                [-mp.inf, mp.inf])
                pair = midpoint * delta / (2 * mp.pi * a * (heff * cy)**2)
                product *= float(pair)**2
            assert math.isclose(product, phase_volume(n, ell, epsilon, s, decay), rel_tol=2e-12)


def test_fixed_area_density_and_gaussian_moment_envelope():
    """Normalize a deformed sphere independently and integrate its Gaussian peak moments."""
    for t in (-1.6, 0, 0.32, 4):
        avg = mp.quad(lambda u: mp.exp(t * u), [-1, 1]) / 2
        assert abs(corner_peak(t) - float(mp.exp(abs(t)) / avg)) < 2e-14
        assert 1 <= corner_peak(t) <= 1 + 2 * abs(t)
    eps, s, decay = 0.6, 0.4, 1.1
    nodes, weights = np.polynomial.hermite.hermgauss(96)
    for sigma in (0.13, 0.8):
        for n in (2, 5, 10, 20):
            peaks = [corner_peak(float(x * math.sqrt(2) * sigma)) for x in nodes]
            moment = np.dot(weights, np.power(peaks, 2 * n)) / math.sqrt(math.pi)
            v = phase_volume(n, 0, eps, s, decay)
            envelope = model_envelope(n, eps, s, decay, sigma)
            assert v < moment * v < envelope
            # Independent value from the moment ceiling and elementary factorial bound.
            k = math.sqrt(phase_volume(1, 0, eps, s, decay))
            expected = ((math.e * k / n)**(2 * n)
                        * 4**n * max(1, 8 * sigma**2)**n * n**n)
            assert math.isclose(envelope, expected, rel_tol=2e-14)
    # Fixed total area alone permits an N-dependent concentration with peak >= 8 N^2.
    assert all(phase_volume(n, 0, eps, s, decay) * corner_peak(4*n**2)**(2*n) > 2**n
               for n in (12, 18, 24))


def test_opposite_gram_weights_and_uniform_fourier_lower_bound():
    """Non-diagonal weighted determinants, Jensen bound and the limiting derivative cost."""
    # Integrate the low-position Cauchy–Schwarz weight independently in polar coordinates.
    with mp.workdps(30):
        for qbar in (mp.mpf("-1.7"), mp.mpf("0.63"), mp.mpf("3.1")):
            radial = mp.quad(lambda u: 2*mp.pi*u/(1+mp.exp(2*qbar)*u**2)**2, [0, mp.inf])
            assert abs(radial*mp.exp(2*qbar) - mp.pi) < mp.mpf("1e-27")
    x, w = np.polynomial.legendre.leggauss(100)
    x, w = (x + 1) / 2, w / 2
    for n in (1, 3, 8):
        def profile(t):
            return 0.23 * np.cos(2 * np.pi * t) - 0.14 * np.cos(6 * np.pi * t)
        logs = gram_logs(profile, n, x, w)
        shifted = gram_logs(lambda t: 0.61 + profile(t), n, x, w)
        assert abs(shifted[0] - logs[0] - 1.22 * n) < 2e-11
        assert abs(shifted[1] - logs[1] + 1.22 * n) < 2e-11
        assert abs(logs[2] + 2 * (0.23 - (0.14 if n >= 3 else 0))) < 2e-12
        assert sum(logs[:2]) > logs[2]
        neg = gram_logs(lambda t: -profile(t), n, x, w)
        assert sum(neg[:2]) > neg[2] > 0
        assert max(abs(v) for v in gram_logs(lambda t: 0 * t, n, x, w)[:2]) < 1e-12
        def extremizer(t):
            return sum(np.cos(2 * np.pi * j * t) / j**2 for j in range(1, n+1))
        trunc = sum(1 / j**2 for j in range(1, n+1))
        lower = gram_logs(extremizer, n, x, w)[2]
        derivative_norm = np.pi * math.sqrt(2 * trunc)
        assert abs(lower + 2 * trunc) < 3e-11
        assert abs(lower) / derivative_norm < 1 / math.sqrt(3)


def test_constant_pair_weyl_envelope_needs_midpoint_control():
    """Same momentum majorant for every real Schwartz symbol; growing output on one Gaussian."""
    import sympy as sp
    from fock_bound import chirp_branch_norm_squared

    r = sp.symbols("R", positive=True)
    assert sp.limit(chirp_branch_norm_squared(r, sp.S.One, sp.S.One) / r, r, sp.oo) == sp.Rational(1, 10)
    with mp.workdps(30):
        radius, sigma, hbar = map(mp.mpf, ("1.73", "0.64", "1.23"))
        for x, y in ((mp.mpf(".72"), mp.mpf("-.19")), (mp.mpf("-.62"), mp.mpf(".55"))):
            q = (x+y)/2
            def symbol(p):
                return mp.exp(-q**2/(2*radius**2) - p**2/(2*sigma**2)) * mp.cos(2*q*p/hbar)
            kernel = mp.quad(lambda p: symbol(p)*mp.cos(p*(x-y)/hbar),
                             [-mp.inf, mp.inf]) / (2*mp.pi*hbar)
            window = mp.exp(-(x+y)**2/(8*radius**2))
            g = lambda t: mp.exp(-2*(sigma*t/hbar)**2)
            prefactor = sigma/(2*mp.sqrt(2*mp.pi)*hbar)
            assert abs(kernel - prefactor*window*(g(x)+g(y))) < mp.mpf("1e-27")
        # Complete the y square for the g(y) branch, then independently integrate x.
        a, d = 1/(8*radius**2), mp.mpf(".5")+2*(sigma/hbar)**2
        def output(x):
            return (prefactor * mp.pi**(-mp.mpf(".25")) * mp.sqrt(mp.pi/(a+d))
                    * mp.exp(-a*d*x*x/(a+d)))
        direct = mp.quad(lambda x: output(x)**2, [-mp.inf, mp.inf])
        expected = chirp_branch_norm_squared(*map(sp.Rational, ("1.73", ".64", "1.23")))
        assert abs(direct - mp.mpf(str(expected.evalf(31)))) < mp.mpf("1e-26")


def test_weyl_phase_metric_pullback_and_finite_packet_overlap():
    """Signed Weyl product, tensor-metric pullback and an absolutely summable packet in (4.18)."""
    import sympy as sp
    from transport import fiber_metric

    a, b, c, d, x, hbar = sp.symbols("a b c d x hbar", real=True)
    # In position representation the ordered translation evaluates the linear phase at the midpoint.
    phase = a*(x+hbar*b/2) + c*(x+hbar*b+hbar*d/2)
    combined = (a+c)*(x+hbar*(b+d)/2)
    assert sp.expand(phase - combined + hbar*(a*d-b*c)/2) == 0
    z, u = sp.symbols("z u", real=True)
    metric = sp.Matrix([[sp.exp(z), sp.exp(z)*u],
                        [sp.exp(z)*u, sp.exp(-z)+sp.exp(z)*u**2]])
    diff = [metric.inv()*metric.diff(v) for v in (z, u)]
    pullback = sp.Matrix(2, 2, lambda i,j: sp.simplify(sp.trace(diff[i]*diff[j])/2))
    assert metric.det().simplify() == 1 and pullback == fiber_metric(z)
    # In units hbar=s=1 choose packets 2^-k and (-1/3)^k. Derive the single
    # excitation coefficients by differentiating the normalized Gaussian at each mode.
    k = sp.symbols("k", integer=True, positive=True)
    vacuum = (k/sp.pi)**sp.Rational(1, 4) * sp.exp(-k*x**2/2)
    momentum_norm = sp.integrate(sp.diff(vacuum, x)**2, (x, -sp.oo, sp.oo))
    pairing = sp.Rational(-1, 6)**k * momentum_norm
    assert sp.summation(pairing, (k, 1, sp.oo)) == sp.Rational(-3, 49)
    assert sp.summation(abs(pairing), (k, 1, sp.oo)) == sp.Rational(3, 25)
