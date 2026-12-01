"""Exact brackets of the canonical line through the Dirac kernel (A.36), v2 p. 67.

Linear, one polarization, flat fibre, a single incoming cone carried on both axes (v2 p. 69).
With x(v) = v z(v) and K = ϱ_S²/(8πG_N) = 2κ, (A.36) gives {x(v), x(w)} = -sgn(v - w)/(4κ).
On the symmetric line, w Z = x(1-r) + x(1-l) - x(1), so for 0 < r < a/2
    ε Q(r) = x(1-r) + x(ε+r) - x(1),   P(r) = κ ε [2 Q(r) - x'(1-r) - x'(ε+r)]   (A.45b).
Smeared functionals become finite sums of densities on [1-β, 1-α], [ε+α, ε+β] and the point v = 1.
"""

import sympy as sp

u, v, w = sp.symbols("u v w", real=True)


def kernel_sign(kappa):
    """Coefficient c in {x(v), x(w)} = c sgn(v - w); (A.36) gives c = -1/(4κ)."""
    return -1 / (4 * kappa)


def smeared_q(f, eps, alpha, beta):
    """Q_f = ∫ f Q du as [(density in v, lo, hi)] + {point: coefficient}."""
    dens = [(f.subs(u, 1 - v) / eps, 1 - beta, 1 - alpha), (f.subs(u, v - eps) / eps, eps + alpha, eps + beta)]
    return dens, {sp.Integer(1): -sp.integrate(f, (u, alpha, beta)) / eps}


def smeared_p(g, eps, alpha, beta, kappa):
    """P_g = κ ε [2 Q_g - ∫ g' x(1-u) du + ∫ g' x(ε+u) du]; g vanishes at α, β."""
    dq, pq = smeared_q(g, eps, alpha, beta)
    dg = sp.diff(g, u)
    dens = [(2 * kappa * eps * d, lo, hi) for d, lo, hi in dq]
    dens += [(-kappa * eps * dg.subs(u, 1 - v), 1 - beta, 1 - alpha),
             (kappa * eps * dg.subs(u, v - eps), eps + alpha, eps + beta)]
    return dens, {k: 2 * kappa * eps * c for k, c in pq.items()}


def _sgn_pair(da, db, c):
    fa, la, ha = da
    fb, lb, hb = db
    if (la, ha) == (lb, hb):
        inner = sp.integrate(fb.subs(v, w), (w, la, v)) - sp.integrate(fb.subs(v, w), (w, v, ha))
        return c * sp.integrate(fa * inner, (v, la, ha))
    sign = 1 if sp.simplify(la - hb) >= 0 else -1
    assert sign == 1 or sp.simplify(lb - ha) >= 0, "intervals must be disjoint or equal"
    return c * sign * sp.integrate(fa, (v, la, ha)) * sp.integrate(fb, (v, lb, hb))


def bracket(fa, fb, kappa):
    """{F_a, F_b} for linear functionals of x under {x(v), x(w)} = c sgn(v - w)."""
    c = kernel_sign(kappa)
    (da, pa), (db, pb) = fa, fb
    total = sum(_sgn_pair(x, y, c) for x in da for y in db)
    for p, cp in pa.items():          # point p against a density: sgn(p - w)
        for fb_, lb, hb in db:
            sgn = 1 if sp.simplify(p - hb) >= 0 else -1
            total += cp * c * sgn * sp.integrate(fb_, (v, lb, hb))
    for p, cp in pb.items():
        for fa_, la, ha in da:
            sgn = 1 if sp.simplify(la - p) >= 0 else -1
            total += cp * c * sgn * sp.integrate(fa_, (v, la, ha))
    return sp.simplify(total)
