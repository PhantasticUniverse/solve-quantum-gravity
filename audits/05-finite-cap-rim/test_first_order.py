"""A direct tetrad check of Eqs. (3.4), (3.34)–(3.35), and (A.6).

Use (w,v,x,y) orientation and absorb 16*pi*G. The positive scales P,Q,F
give ds²=-2F dw dv + P² dx² + Q² dy². Taking P,Q=sqrt(A)v exp(±z/2)
gives the area-coordinate Rosen chart. No Einstein equation is used here.
"""

from itertools import combinations

import sympy as sp

from rosen_pullback import christoffel, metric_potential


def test_first_order_potential_and_radial_lorentz_boost():
    w, v, x, y, s = sp.symbols("w v x y s", real=True)
    coords = (w, v, x, y)
    p, q, lapse = [sp.Function(name)(v, s) for name in ("P", "Q", "F")]
    f = sp.Function("f")(v)
    # Null combinations of a positive, oriented orthonormal coframe.
    # s*f is a rapidity in the internal 01 plane, independent of the metric.
    outgoing = lapse*sp.exp(-s*f)/sp.sqrt(2)
    incoming = sp.exp(s*f)/sp.sqrt(2)
    e = sp.Matrix([[outgoing, incoming, 0, 0], [-outgoing, incoming, 0, 0],
                   [0, 0, p, 0], [0, 0, 0, q]])
    eta = sp.diag(-1, 1, 1, 1)
    metric = (e.T*eta*e).applyfunc(sp.simplify)
    inv = metric.inv()
    e_inv = e.inv().applyfunc(sp.simplify)
    gamma = christoffel(metric, coords)
    e0 = e.subs(s, 0)
    volume = (lapse*p*q).subs(s, 0)

    # Tetrad postulate: omega_a = (e Gamma_a - partial_a e) e^{-1}.
    # Raise the second internal index before contracting with B_{IJ}.
    pairs = tuple(combinations(range(4), 2))
    bare = 0
    for a, b, c in ((1, 2, 3), (2, 3, 1), (3, 1, 2)):
        gamma_a = sp.Matrix(4, 4, lambda i, j: gamma[i, a, j])
        omega = ((e*gamma_a - e.diff(coords[a]))*e_inv*eta).applyfunc(sp.simplify)
        delta_omega = omega.diff(s).subs(s, 0)
        for i, j in pairs:
            # Lowering both indices in (3.4) leaves epsilon_{0123}=+1.
            k, l = (index for index in range(4) if index not in (i, j))
            bivector = sp.LeviCivita(i, j, k, l) * (
                e0[k, b]*e0[l, c] - e0[k, c]*e0[l, b]
            )
            bare += 2*bivector*delta_omega[i, j]

    # alpha_xy = [*(e^I wedge delta e_I)]_xy, Eq. (3.35).
    edelta = e.T*eta*e.diff(s)
    raised = inv*(edelta-edelta.T)*inv
    alpha_xy = sp.simplify(volume*raised[0, 1].subs(s, 0))
    improvement = alpha_xy.diff(v)
    h = metric.diff(s).subs(s, 0)
    metric0 = metric.subs(s, 0)
    current = metric_potential(metric0, h, christoffel(metric0, coords), coords, volume)
    assert sp.simplify(bare + improvement - current) == 0

    # Subtract the identical metric family in the unboosted coframe.
    gauge_bare = sp.simplify(bare - bare.subs(f, 0).doit())
    gauge_improvement = sp.simplify(improvement - improvement.subs(f, 0).doit())
    boost_current = (2*f*(p*q).subs(s, 0)).diff(v)
    assert sp.simplify(gauge_bare + boost_current) == 0
    assert sp.simplify(gauge_improvement - boost_current) == 0
