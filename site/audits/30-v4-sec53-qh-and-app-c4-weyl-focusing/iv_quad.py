"""Rigorous mpmath.iv interval jet arithmetic and composite midpoint quadrature.

Provides guaranteed interval enclosures for definite integrals of C^2 elementary
functions on [a, b] via the exact Taylor remainder of the composite midpoint rule:

    int_{m-r}^{m+r} f(t) dt in 2*r*f(m) + (r^3 / 3) * f''([m-r, m+r]).

Second derivatives over interval cells are propagated automatically via 2-jets
(val, d1, d2) over mpmath.iv.mpf with zero floating-point heuristics.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from mpmath import iv


def _as_iv(x) -> iv.mpf:
    if isinstance(x, iv.mpf):
        return x
    return iv.mpf(x)


@dataclass(frozen=True)
class IVJet:
    """Second-order Taylor jet (f, f', f'') with mpmath.iv.mpf entries."""

    v: iv.mpf
    d1: iv.mpf
    d2: iv.mpf

    @staticmethod
    def var(x: iv.mpf) -> "IVJet":
        return IVJet(_as_iv(x), iv.mpf(1), iv.mpf(0))

    @staticmethod
    def const(c) -> "IVJet":
        return IVJet(_as_iv(c), iv.mpf(0), iv.mpf(0))

    def __pos__(self) -> "IVJet":
        return self

    def __neg__(self) -> "IVJet":
        return IVJet(-self.v, -self.d1, -self.d2)

    def __add__(self, other) -> "IVJet":
        if isinstance(other, IVJet):
            return IVJet(self.v + other.v, self.d1 + other.d1, self.d2 + other.d2)
        return IVJet(self.v + _as_iv(other), self.d1, self.d2)

    def __radd__(self, other) -> "IVJet":
        return self.__add__(other)

    def __sub__(self, other) -> "IVJet":
        if isinstance(other, IVJet):
            return IVJet(self.v - other.v, self.d1 - other.d1, self.d2 - other.d2)
        return IVJet(self.v - _as_iv(other), self.d1, self.d2)

    def __rsub__(self, other) -> "IVJet":
        return IVJet(_as_iv(other) - self.v, -self.d1, -self.d2)

    def __mul__(self, other) -> "IVJet":
        if isinstance(other, IVJet):
            v = self.v * other.v
            d1 = self.d1 * other.v + self.v * other.d1
            d2 = self.d2 * other.v + iv.mpf(2) * self.d1 * other.d1 + self.v * other.d2
            return IVJet(v, d1, d2)
        c = _as_iv(other)
        return IVJet(self.v * c, self.d1 * c, self.d2 * c)

    def __rmul__(self, other) -> "IVJet":
        return self.__mul__(other)

    def __truediv__(self, other) -> "IVJet":
        if isinstance(other, IVJet):
            inv_v = iv.mpf(1) / other.v
            inv_d1 = -other.d1 * (inv_v * inv_v)
            inv_d2 = (iv.mpf(2) * other.d1 * other.d1 - other.v * other.d2) * (inv_v * inv_v * inv_v)
            return self * IVJet(inv_v, inv_d1, inv_d2)
        c = _as_iv(other)
        return IVJet(self.v / c, self.d1 / c, self.d2 / c)

    def __rtruediv__(self, other) -> "IVJet":
        return IVJet.const(other) / self

    def __pow__(self, n: int) -> "IVJet":
        if not isinstance(n, int):
            raise TypeError("IVJet power supports integer exponents only")
        if n == 0:
            return IVJet.const(1)
        if n == 1:
            return self
        if n == 2:
            return self * self
        if n > 2:
            v_nm2 = self.v ** (n - 2)
            v_nm1 = v_nm2 * self.v
            v_n = v_nm1 * self.v
            d1 = iv.mpf(n) * v_nm1 * self.d1
            d2 = iv.mpf(n) * (iv.mpf(n - 1) * v_nm2 * self.d1 * self.d1 + v_nm1 * self.d2)
            return IVJet(v_n, d1, d2)
        return IVJet.const(1) / (self ** (-n))


def iv_sin(x: IVJet) -> IVJet:
    s = iv.sin(x.v)
    c = iv.cos(x.v)
    return IVJet(s, c * x.d1, c * x.d2 - s * x.d1 * x.d1)


def iv_cos(x: IVJet) -> IVJet:
    s = iv.sin(x.v)
    c = iv.cos(x.v)
    return IVJet(c, -s * x.d1, -s * x.d2 - c * x.d1 * x.d1)


def iv_exp(x: IVJet) -> IVJet:
    e = iv.exp(x.v)
    return IVJet(e, e * x.d1, e * (x.d2 + x.d1 * x.d1))


def iv_log(x: IVJet) -> IVJet:
    inv = iv.mpf(1) / x.v
    return IVJet(iv.log(x.v), x.d1 * inv, x.d2 * inv - (x.d1 * inv) ** 2)


def iv_quad_midpoint(
    fn: Callable[[IVJet], IVJet],
    a,
    b,
    n_sub: int = 128,
    dps: int = 35,
) -> iv.mpf:
    """Certified interval enclosure of int_a^b fn(t) dt via composite midpoint + jet f''.

    Requires fn to be C^2 on [a, b] and constructed from IVJet arithmetic and
    iv_sin / iv_cos / iv_exp / iv_log.
    """
    if n_sub < 1:
        raise ValueError("n_sub must be >= 1")
    old_dps = iv.dps
    iv.dps = dps
    try:
        a_iv = _as_iv(a)
        b_iv = _as_iv(b)
        h = (b_iv - a_iv) / iv.mpf(n_sub)
        r = h / iv.mpf(2)
        r3_over_3 = (r * r * r) / iv.mpf(3)
        total = iv.mpf(0)
        for k in range(n_sub):
            left = a_iv + iv.mpf(k) * h
            right = a_iv + iv.mpf(k + 1) * h
            mid = (left + right) / iv.mpf(2)
            cell = iv.mpf([left.a, right.b])
            f_mid = fn(IVJet.var(mid)).v
            f_d2 = fn(IVJet.var(cell)).d2
            total += h * f_mid + r3_over_3 * f_d2
        return total
    finally:
        iv.dps = old_dps
