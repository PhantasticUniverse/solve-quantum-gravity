"""Independent position, oscillator, affine-frequency and boost-frequency checks."""

import mpmath as mp

from insertion import corner_characteristic, dilated_wave, linear_source, mellin_wave, reflected_overlap, weyl_cross


def test_linearized_shear_and_boosted_smearing_on_two_quadratures():
    with mp.workdps(30):
        h, ell, omega = 6, mp.mpf("0.21"), mp.mpf("1.3")
        def density(u):
            return u**(h-1)*mp.exp(-u/ell)/(ell**h * mp.factorial(h-1))
        for gamma in (mp.mpf("-0.42"), mp.mpf("0.36")):
            coeffs = linear_source(omega, h, ell, gamma)
            for position, momentum in ((2, -1), (-1, -3)):
                def shear(u):
                    return mp.diff(lambda v: position*mp.cos(omega*v)+momentum*mp.sin(omega*v), u)/2
                direct = mp.quad(lambda u: density(mp.exp(-gamma)*u)*shear(u), [0, 1, 4, mp.inf])
                assert abs(position*coeffs[0] + momentum*coeffs[1] - direct) < mp.mpf("1e-24")
        # For adjacent mode pairs only the sum frequency grows with the cutoff.
        # Compare the normalized shear wave with the exact packet Fourier modulus.
        for n in (4, 8, 16, 32):
            first, second = n*omega, (n+1)*omega
            for frequency in (first+second, second-first):
                form = abs(dilated_wave(frequency, h, ell, 1, 1))/mp.sqrt(frequency)
                modulus = (1+(ell*frequency)**2)**(-mp.mpf(h)/2)
                assert abs(form/modulus-1) < mp.mpf("1e-26")
            direct = abs(dilated_wave(first+second, h, ell, 1, 1))/mp.sqrt(first+second)
            beat = abs(dilated_wave(second-first, h, ell, 1, 1))/mp.sqrt(second-first)
            assert direct < (ell*(first+second))**(-h) and beat > mp.mpf(".8")
        # Double derivative of the metric covariance fixes the F.4 spectral slope.
        omega1, s_b = mp.mpf("0.83"), mp.mpf("17")
        for k in (1, 3, 9):
            def covariance(u, v):
                return mp.cos(k*omega1*(u-v)) / (2*s_b*k)
            coincident = mp.diff(covariance, (mp.mpf("0.4"), mp.mpf("0.4")), (1, 1))/4
            assert abs(coincident - k*omega1**2/(8*s_b)) < mp.mpf("1e-27")


def test_weyl_word_and_gaussian_boost_signed_phases():
    with mp.workdps(30):
        qvar, hbar = mp.mpf("0.37"), mp.mpf("1.4")
        width, s_b = mp.mpf("0.58"), mp.mpf("5.3")
        eta = mp.mpf("0.61")
        def g(x, variance):
            return (2*mp.pi*variance)**(-mp.mpf(".25")) * mp.exp(-x*x/(4*variance))
        def displaced(x, coeffs):
            a, b = coeffs
            return mp.exp(1j*a*(x+hbar*b/2)) * g(x+hbar*b, qvar)
        # A frame-local source before and after boosting samples gamma and gamma+eta.
        for gamma in (mp.mpf("-.28"), mp.mpf(".47")):
            first = linear_source(mp.mpf("1.3"), 5, mp.mpf(".18"), gamma)
            second = linear_source(mp.mpf("1.3"), 5, mp.mpf(".18"), gamma+eta)
            word = mp.quad(lambda x: mp.conj(displaced(x,first))*displaced(x,second), [-mp.inf,0,mp.inf])
            assert abs(weyl_cross(first, second, qvar, hbar)-word) < mp.mpf("1e-24")
            assert abs(word.imag) > mp.mpf("0.01") and abs(word) < 1
        # For an area-preserving displacement (F.3), lambda is independent of gamma.
        first, second = (0, 0), (mp.mpf(".19"), mp.mpf(".71"))
        for eta in (eta, -eta):
            overlap = mp.quad(lambda x: g(x,width**2)*g(x+eta,width**2), [-mp.inf,0,mp.inf])
            normalization = mp.quad(lambda x: g(x,qvar)*displaced(x,second), [-mp.inf,0,mp.inf])
            direct = mp.exp(1j*eta*s_b/(2*mp.pi))*overlap*normalization
            model = corner_characteristic(eta, s_b, width)*weyl_cross(first,second,qvar,hbar)
            assert abs(direct - model) < mp.mpf("1e-24")
        variance = -mp.diff(lambda t: mp.log(corner_characteristic(t, s_b, width)), 0, 2)
        assert abs(variance*(2*mp.pi)**2 - (mp.pi/width)**2) < mp.mpf("1e-25")


def test_abel_mellin_reflection_branches_and_boost_sign():
    with mp.workdps(30):
        h, ell, c, ref = 5, mp.mpf(".37"), mp.mpf("1.7"), mp.mpf("2.1")
        eta = mp.mpf(".43")
        for nu in (mp.mpf("-1.1"), 0, mp.mpf(".79")):
            for side in (-1, 1):
                value = mellin_wave(nu,h,ell,c,side,ref)
                for shift in (0, eta):
                    def integrand(w):
                        return (w/ref)**(-1j*nu)*dilated_wave(w,h,ell,c,side,shift)/mp.sqrt(w)
                    direct = mp.quad(integrand, [0,1,4,mp.inf])/mp.sqrt(2*mp.pi)
                    assert abs(direct - value*mp.exp(1j*nu*shift)) < mp.mpf("1e-24")
                # Independent Abel regularization before the omega integral (F.7).
                # For u>0 the two factors approach respectively -iu and +iu.
                tau = mp.mpf("1e-8")
                def regulated(u):
                    profile = u**(h-1)*mp.exp(-u/ell)/(ell**h*mp.factorial(h-1))
                    return profile*(tau-side*1j*u)**(-1+1j*nu)
                abel = (mp.sqrt(c/(2*mp.pi))*mp.gamma(1-1j*nu)*ref**(1j*nu)
                        * mp.quad(regulated, [0,1,mp.inf]))
                assert abs(abel-value) < mp.mpf("5e-8")
            right = mellin_wave(nu,h,ell,c,1,ref)
            left = mellin_wave(nu,h,ell,c,-1,ref)
            assert abs(left/right + mp.exp(-mp.pi*nu)) < mp.mpf("1e-25")


def test_characteristic_and_reflected_overlap_in_three_representations():
    with mp.workdps(27):
        h, ell, c, ref = 5, mp.mpf(".24"), mp.mpf("1.53"), mp.mpf("2.3")
        eta, s_b, width = mp.mpf(".69"), 6, mp.mpf(".73")
        def m(nu):
            return mellin_wave(nu,h,ell,c,1,ref)
        norm = c/(2*ell**2*(h-1))
        spectral_norm = mp.quad(lambda n: abs(m(n))**2, [-mp.inf,0,mp.inf])
        assert abs(spectral_norm/norm - 1) < mp.mpf("1e-20")
        def affine_product(w, left):
            return mp.conj(dilated_wave(w,h,ell,c,left))*dilated_wave(w,h,ell,c,1,eta)
        same = mp.quad(lambda w: affine_product(w,1), [0,1,mp.inf])
        boost = mp.quad(lambda n: mp.exp(1j*n*eta)*abs(m(n))**2, [-mp.inf,0,mp.inf])
        assert abs(same-boost) < mp.mpf("1e-20") and same.imag > 0
        characteristic = corner_characteristic(eta,s_b,width)*boost/norm
        spread = mp.pi/width
        def corner_density(s):
            return mp.exp(-(s-s_b)**2/(2*spread**2))/(mp.sqrt(2*mp.pi)*spread)
        multiplier = mp.quad(lambda s: corner_density(s)*mp.exp(1j*eta*s/(2*mp.pi)), [-mp.inf,0,mp.inf])
        assert abs(characteristic - multiplier*same/spectral_norm) < mp.mpf("1e-20")
        assert 0 < abs(characteristic) < abs(multiplier) < 1
        reflected = mp.quad(lambda w: affine_product(w,-1), [0,1,mp.inf])
        reflected_boost = -mp.quad(lambda n: mp.cos(n*eta)*mp.exp(-mp.pi*n)*abs(m(n))**2,
                                    [-mp.inf,0,mp.inf])
        position = reflected_overlap(eta,h,ell,c)
        assert abs(reflected-position) < mp.mpf("1e-20")
        assert abs(reflected_boost-position) < mp.mpf("1e-20") and position < 0


def test_narrow_packet_quarter_fall_and_distinct_autocorrelation_scale():
    with mp.workdps(28):
        d, c, eta = mp.mpf("1.49"), mp.mpf("0.73"), mp.log(3)
        target = -c/(4*d**2*mp.cosh(eta/2)**2)
        deviations = []
        norms = []
        for h in (8, 32, 128, 512):
            ell = d/h
            origin = reflected_overlap(0,h,ell,c)
            boosted = reflected_overlap(eta,h,ell,c)
            assert abs(origin+c/(ell**2*(2*h-1)*(2*h-2))) < mp.mpf("1e-22")
            assert boosted < target < 0
            deviations.append(abs(boosted/target-1))
            # First correction at fixed eta by the second-order expansion of 1/(U+e^eta V)^2.
            assert abs(h*deviations[-1]-mp.mpf(15)/8) < 6/h
            ratio = boosted/origin
            assert mp.mpf(".75") < ratio < mp.mpf(".75")+1/h
            norms.append(c/(2*ell**2*(h-1)))
        assert all(a > 3*b for a,b in zip(deviations, deviations[1:]))
        assert deviations[-1] < mp.mpf(".004")
        assert all(b > 3*a for a,b in zip(norms, norms[1:]))
