"""One regular D.39-D.49 Galerkin model, including the disk in D.48.

One pair of real radial profiles spans a symplectic plane in each (j,m,p).
Use the D.42a pairing with its overall constant absorbed in the focusing
budget. Vacuum-subtracted oscillator costs are measured in units of the
j=2 spacing at s=1. The area range is [0,5/2] and s Q_* in these units is s.
"""

from itertools import combinations_with_replacement
from math import comb

import mpmath as mp
import sympy as sp


AREA_MAX = sp.Rational(5, 2)


def radial_profiles(v):
    cap = sp.Rational(1, 2)
    primitives = [v**power * (v - cap)**2 * (1 - v)**2 for power in (2, 3)]
    h = [sp.expand(p.diff(v) / v) for p in primitives]
    # Integrating D.39 by parts, int v² h' = v² h - 2P, where P' = v h.
    connection = [sp.expand(p / v**2 - mode/2) for p, mode in zip(primitives, h)]
    return h, connection


def radial_forms():
    """Return B_12 in D.42a and H,W in the exact energy Gram H+t_j²W."""
    v = sp.Symbol("v", positive=True)
    h, connection = radial_profiles(v)
    bounds = (v, sp.Rational(1, 2), 1)

    def integral(f):
        return sp.integrate(sp.expand(f), bounds)

    b12 = integral(v**2 * (h[0].diff(v)*h[1] - h[1].diff(v)*h[0]))
    h_gram = sp.Matrix(2, 2, lambda i, k: integral(v**2*h[i].diff(v)*h[k].diff(v)/8))
    w_gram = sp.Matrix(2, 2, lambda i, k: integral(connection[i]*connection[k]))
    return b12, h_gram, w_gram


def angular_shells(h_gram, w_gram):
    """All single-particle shells in budget; positivity of W certifies termination."""
    def determinant(j):
        t_squared = sp.Rational((j-1)*(j+2), 2)
        return (h_gram + t_squared*w_gram).det()

    baseline = determinant(2)
    shells = []
    j = 2
    while (cost_squared := determinant(j) / baseline) <= AREA_MAX**2:
        shells.append((cost_squared, 2*(2*j+1)))
        j += 1
    return shells


def occupation_sectors(shells):
    """Pairs of squared single costs and their exact Bose multiplicities.

    The minimum cost is one, so at the maximum area 5/2 at most two bosons
    can occur. Compare sums of square roots by squaring rational sides.
    """
    sectors = [((), 1)]
    sectors.extend(((squared,), multiplicity) for squared, multiplicity in shells)
    for (a, multiplicity_a), (b, multiplicity_b) in combinations_with_replacement(shells, 2):
        remainder = AREA_MAX**2 - a - b
        if remainder >= 0 and remainder**2 >= 4*a*b:
            count = comb(multiplicity_a+1, 2) if a == b else multiplicity_a*multiplicity_b
            sectors.append(((a, b), count))
    return sectors


def energy(squares):
    return mp.fsum(mp.sqrt(mp.mpf(int(q.p))/int(q.q)) for q in squares)


def regular_integrals(sectors):
    """Closed endpoint formulas for Z1, Z2,cyc, and the D.49 weighted volume.

    A state's threshold area is E. Set the model weight k(s,E)=exp((s-S)/2-E)
    with S=5/2. It includes the one-copy disk exp(s), envelope
    exp(-(s+S)/2), and chosen occupation weight exp(-E).
    """
    upper = mp.mpf(5)/2
    z1, z2, volume = [], [], []
    for squares, count in sectors:
        e = energy(squares)
        z1.append(2*count*mp.exp(-e)*(-mp.expm1((e-upper)/2)))
        z2.append(count*mp.exp(-upper-2*e)*(upper-e))
        volume.append(count*mp.exp(e)*mp.expm1(upper-e))
    return tuple(mp.fsum(terms) for terms in (z1, z2, volume))


def midpoint_integrals(sectors, panels):
    """Direct D.48-D.49 integrals and composite-midpoint truncation bounds.

    Paneling each state's allowed interval aligns every occupation threshold.
    Z2 has constant integrand there. Convexity gives lower sums for Z1 and
    V. On [E,S], max k'' = exp(-E)/4 and max (exp(s))'' = exp(S).
    """
    upper = mp.mpf(5)/2
    z1, z2, volume = [], [], []
    z1_error, volume_error = [], []
    for squares, count in sectors:
        e = energy(squares)
        length = upper-e
        width = length/panels
        for i in range(panels):
            s = e + (i + mp.mpf("0.5"))*width
            disk = mp.exp(s)
            k = disk*mp.exp(-(s+upper)/2-e)
            weight = count*width
            z1.append(weight*k)
            z2.append(weight*k**2/disk)
            volume.append(weight*disk)
        factor = count*length**3/(24*panels**2)
        z1_error.append(factor*mp.exp(-e)/4)
        volume_error.append(factor*mp.exp(upper))
    return tuple(mp.fsum(terms) for terms in (z1, z2, volume, z1_error, volume_error))


def gaussian_preparation_integrals(sectors, center, width):
    """D.48 with k multiplied by the positive one-copy f_b in Eq. (5.25)."""
    upper = mp.mpf(5)/2

    def gaussian_interval(lower, sigma, tilt):
        # Complete the square in exp(tilt*s - (s-center)^2/(2*sigma^2)).
        shift = center + tilt*sigma**2
        scale = mp.sqrt(2)*sigma
        prefactor = mp.sqrt(mp.pi/2)*sigma*mp.exp(tilt*center + (tilt*sigma)**2/2)
        return prefactor*(mp.erf((upper-shift)/scale) - mp.erf((lower-shift)/scale))

    z1, z2 = [], []
    for squares, count in sectors:
        e = energy(squares)
        z1.append(count*mp.exp(-upper/2-e)*gaussian_interval(e, width, mp.mpf("0.5")))
        z2.append(count*mp.exp(-upper-2*e)*gaussian_interval(e, width/mp.sqrt(2), 0))
    return mp.fsum(z1), mp.fsum(z2)
