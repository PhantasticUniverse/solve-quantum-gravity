"""One-oscillator and positive-frequency models for Appendix F.1–F.2, pp. 93–94.

The right smearing is a real gamma density on u>0 with shape h>1 and scale
ell. Its reflection lives on u<0. c is the positive transverse factor in F.4.
"""

import mpmath as mp


def linear_source(frequency, h, ell, gamma):
    """(F.1) for unit metric variations cos(ωu), sin(ωu), unit angular pairing."""
    dilation = mp.exp(gamma)
    transform = dilation * (1 - 1j * ell * frequency * dilation)**(-h)
    return -frequency * transform.imag / 2, frequency * transform.real / 2


def weyl_cross(first, second, q_variance, hbar):
    """<W(first)χ,W(second)χ> for a centered minimum-uncertainty Gaussian."""
    a, b = first
    c, d = second
    phase = hbar * (a * d - b * c) / 2
    p_variance = hbar**2 / (4 * q_variance)
    variance = q_variance * (c - a)**2 + p_variance * (d - b)**2
    return mp.exp(1j * phase - variance / 2)


def corner_characteristic(eta, s_b, boost_width):
    """Full-line Gaussian boost factor with F.2b's signed area convention."""
    return mp.exp(1j * eta * s_b / (2 * mp.pi) - eta**2 / (8 * boost_width**2))


def dilated_wave(omega, h, ell, c, side, eta=0):
    """F.4 under dilation, with side=+1 right and side=-1 reflected."""
    dilation = mp.exp(eta)
    return dilation * mp.sqrt(c * omega) * (1 - side * 1j * ell * dilation * omega)**(-h)


def mellin_wave(nu, h, ell, c, side, omega1):
    """F.5 after the Abel boundary value on either real half-line in F.7."""
    gamma_terms = mp.gamma(1 - 1j * nu) * mp.gamma(h - 1 + 1j * nu) / mp.gamma(h)
    phase = (omega1 * ell)**(1j * nu)
    return (side * 1j * mp.sqrt(c / (2 * mp.pi)) * mp.exp(side * mp.pi * nu / 2)
            * gamma_terms * phase / ell)


def reflected_overlap(eta, h, ell, c):
    """Finite packet's unnormalized reflected overlap from the Laplace kernel on u>0."""
    dilation = mp.exp(eta)
    def integrand(t):
        return t * ((1 + ell*t) * (1 + ell*dilation*t))**(-h)
    return -c * dilation * mp.quad(integrand, [0, 1, mp.inf])
