"""Diagonal spectra of four operator models. Units are hbar = ell = 1.

m = N / 2 is a positive integer. Occupations are finite-support Fock number
vectors indexed from j = 1. Unlisted modes have occupation zero. All returned
spectral levels use exact arithmetic on integer or Fraction inputs.
"""

from fractions import Fraction


def oscillator_energy(occupation):
    """Compact Fock comparator D = sum (j+2) n_j."""
    return sum((j + 2) * number for j, number in enumerate(occupation, 1))


def pair_signal(m):
    """Sum of m canonical commutators, each of strength m/4."""
    return Fraction(m * m, 4)


def focusing_energy(m, occupation):
    """Quarter squared-quadrature energy in an active flag or unit-area fibre."""
    return Fraction(m * (m + 2 * sum(occupation[:m])), 16)


def collapse_level(m, flag, occupation, h):
    """Model 1. Only flag zero carries the regulated pairs."""
    energy = oscillator_energy(occupation)
    if flag == 0:
        return energy + focusing_energy(m, occupation)
    if flag == 1:
        return energy + h
    return energy + flag + 2


def tilt_parameters(h, slack):
    """Outside mass and orthogonal cost making T_* - H_conf positive singular."""
    outside_mass = (1 - slack) / h
    orthogonal_cost = h * (1 - outside_mass) / slack
    return outside_mass, orthogonal_cost


def survival_level(m, flag, occupation, orthogonal_cost):
    """Model 2 in the eigenbasis (p, b, e_2, ...). Only e_(m+1) is active."""
    energy = oscillator_energy(occupation)
    if flag == 0:
        return energy + 1
    if flag == 1:
        return energy + orthogonal_cost
    energy += flag + 2
    if flag == m + 1:
        energy += focusing_energy(m, occupation)
    return energy


def escape_level(m, flag, occupation):
    """Model 3. Only the moving flag m is dark, with a single accepted vacuum."""
    energy = oscillator_energy(occupation)
    if flag == m:
        return energy
    return energy + 2 + focusing_energy(m, occupation)


def escape_response(m, ratio):
    """Squared norm of (1+T_m)^-1 on the normalized geometric vacuum packet."""
    dark_mass = (1 - ratio**2) * ratio**(2 * m)
    bright_resolvent = 1 / (3 + focusing_energy(m, ()))
    return dark_mass + (1 - dark_mass) * bright_resolvent**2


def area_level(m, k, occupation):
    """Model 4. The positive integer k labels the fixed density operator K."""
    return oscillator_energy(occupation) + focusing_energy(m, occupation) / k


def capped_epsilon(m, k_max, reading=1, beta=4, negative_remainder=0):
    """Window upper bound from the one-sided signal on a capped patch with lower remainder -r."""
    return k_max * (beta * reading + negative_remainder) / pair_signal(m)
