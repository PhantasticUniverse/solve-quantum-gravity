"""Metric and surface-current components for one-polarization Rosen charts.

The coordinate order is (w,v,y1,y2), with positive epsilon_{w v 1 2}.
Factors of 16*pi*G_N and the reference angular area form are suppressed.
"""

from itertools import product

import sympy as sp


def wave_metric(area, shape, log_lapse, coords, *, unit_cross_term):
    w, v, _, _ = coords
    transverse_area = area * v**2
    metric = sp.diag(0, 0, transverse_area * sp.exp(shape), transverse_area * sp.exp(-shape))
    if unit_cross_term:
        # Pullback by w_old = w * exp(-log_lapse(v)).
        metric[0, 1] = metric[1, 0] = -1
        metric[1, 1] = 2 * w * log_lapse.diff(v)
    else:
        metric[0, 1] = metric[1, 0] = -sp.exp(log_lapse)
    return metric


def christoffel(metric, coords):
    inverse = metric.inv()
    indices = range(len(coords))
    return {
        (a, i, j): sp.simplify(sum(
            inverse[a, k] * (metric[k, j].diff(coords[i]) + metric[k, i].diff(coords[j])
                             - metric[i, j].diff(coords[k])) / 2 for k in indices
        ))
        for a, i, j in product(indices, repeat=3)
    }


def ricci_tensor(gamma, coords):
    indices = range(len(coords))
    return sp.Matrix(4, 4, lambda i, j: sp.simplify(sum(
        gamma[k, i, j].diff(coords[k]) - gamma[k, i, k].diff(coords[j])
        + sum(gamma[k, k, m] * gamma[m, i, j] - gamma[k, j, m] * gamma[m, i, k]
              for m in indices)
        for k in indices
    )))


def metric_potential(metric, h, gamma, coords, volume):
    """v12 component of the torsion-free (A.6), evaluated after differentiation."""
    inverse = metric.inv()
    h_up = (inverse * h * inverse).applyfunc(sp.simplify)
    trace = sp.simplify(sp.trace(inverse * h))
    indices = range(len(coords))
    divergence = sum(
        h_up[0, i].diff(coords[i])
        + sum(gamma[0, i, j] * h_up[j, i] + gamma[i, i, j] * h_up[0, j] for j in indices)
        for i in indices
    )
    gradient = sum(inverse[0, i] * trace.diff(coords[i]) for i in indices)
    return sp.simplify((volume * (divergence - gradient)).subs(coords[0], 0))


def transverse_frame_charge(metric, vector, coords, volume):
    """12 component of the Noether charge -*d(chi_flat) from (3.50c)."""
    covector = metric * vector
    derivative = sp.Matrix(4, 4, lambda i, j: covector[j].diff(coords[i])
                           - covector[i].diff(coords[j]))
    inverse = metric.inv()
    raised = inverse * derivative * inverse
    return sp.simplify((-volume * raised[0, 1]).subs(coords[0], 0))


def lapse_chart_density(v, area, shape, da, dz, dl):
    """A.6 density in the w chart, L=log F and dl its field variation."""
    return area * v**2 * (dl.diff(v) - 2*dl/v + shape.diff(v)*dz) + 2*v*da
