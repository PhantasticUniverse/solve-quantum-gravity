"""The characteristic triangle of App. A.4 (v2 pp. 68–69), Eqs. (A.43)–(A.47).

Per angle, with w = 1 - r - l and a = 1 - ε, the field equation (A.44) in coordinates reads
    ∂_r ∂_l Z = (∂_r Z + ∂_l Z)/w - Γ(Z)(∂_r Z, ∂_l Z).
Both solvers use the second-order box scheme on the grid r = i h, l = j h, h = a/N.
Z[i, 0] = z_L(1 - i h) and Z[0, j] = z_R(1 - j h); the hypotenuse is i + j = N (w = ε).
`kappa` is ϱ_S²/(16πG_N), so P = ε² κ g (∂_r + ∂_l) Z as in (A.45b).
"""

import numpy as np

import hyperbolic as hyp

ITERATIONS = 12


def _cell_update(corner_a, corner_b, corner_c, wc, h, forward):
    """Solve the box relation D - B - C + A = h² F(cell) for the unknown corner by fixed point."""
    a_, b_, c_ = corner_a, corner_b, corner_c
    x = b_ + c_ - a_
    for _ in range(ITERATIONS):
        if forward:   # unknown is the far corner D; a_ is the near corner
            A, B, C, D = a_, b_, c_, x
        else:         # unknown is the near corner A; a_ is the far corner D
            A, B, C, D = x, b_, c_, a_
        dr = (B - A + D - C) / (2 * h)
        dl = (C - A + D - B) / (2 * h)
        zc = 0.25 * (A + B + C + D)
        f = (dr + dl) / wc[:, None] - hyp.gamma(zc[:, 0], dr, dl)
        x = b_ + c_ - a_ + h * h * f
    return x


def solve_forward(zl, zr, eps):
    """Goursat problem: axis data at the N+1 nodes v = 1 - i h (equal first entries). Returns Z."""
    zl, zr = np.asarray(zl, float), np.asarray(zr, float)
    n = len(zl) - 1
    h = (1 - eps) / n
    Z = np.full((n + 1, n + 1, 2), np.nan)
    Z[:, 0] = zl
    Z[0, :] = zr
    for s in range(2, n + 1):
        i = np.arange(1, s)
        j = s - i
        wc = 1 - (i - 0.5) * h - (j - 0.5) * h
        Z[i, j] = _cell_update(Z[i - 1, j - 1], Z[i, j - 1], Z[i - 1, j], wc, h, True)
    return Z


def hypotenuse(Z, eps, kappa):
    """Q(r_i), P(r_i), ∂_r Z, ∂_l Z at the nodes (i, N - i), all second-order one-sided."""
    n = Z.shape[0] - 1
    h = (1 - eps) / n
    i = np.arange(n + 1)
    j = n - i
    Q = Z[i, j]
    dQ = np.gradient(Q, h, axis=0, edge_order=2)
    dr = np.full_like(Q, np.nan)
    dl = np.full_like(Q, np.nan)
    m = i >= 2
    dr[m] = (3 * Z[i[m], j[m]] - 4 * Z[i[m] - 1, j[m]] + Z[i[m] - 2, j[m]]) / (2 * h)
    m = j >= 2
    dl[m] = (3 * Z[i[m], j[m]] - 4 * Z[i[m], j[m] - 1] + Z[i[m], j[m] - 2]) / (2 * h)
    m = i < 2
    dr[m] = dQ[m] + dl[m]
    m = j < 2
    dl[m] = dr[m] - dQ[m]
    P = eps**2 * kappa * hyp.lower(Q[:, 0], dr + dl)
    return Q, P, dr, dl


def solve_backward(Q, P, eps, kappa):
    """Cauchy problem from the hypotenuse back to the axes. Returns Z (same layout as forward)."""
    Q, P = np.asarray(Q, float), np.asarray(P, float)
    n = len(Q) - 1
    h = (1 - eps) / n
    Z = np.full((n + 1, n + 1, 2), np.nan)
    i = np.arange(n + 1)
    Z[i, n - i] = Q
    dQ = np.gradient(Q, h, axis=0, edge_order=2)
    normal = hyp.raise_index(Q[:, 0], P) / (eps**2 * kappa)   # (∂_r + ∂_l) Z
    dr = 0.5 * (normal + dQ)
    dl = 0.5 * (normal - dQ)
    drl = (dr + dl) / eps - hyp.gamma(Q[:, 0], dr, dl)        # (A.44) at w = ε
    dll = drl - np.gradient(dl, h, axis=0, edge_order=2)      # ∂_l² Z from the tangential derivative
    k = np.arange(n)
    Z[k, n - 1 - k] = Q[:n] - h * dl[:n] + 0.5 * h * h * dll[:n]
    for s in range(n - 1, 0, -1):          # fill anti-diagonal s - 1 from s and s + 1
        ii = np.arange(0, s)
        jj = s - 1 - ii
        wc = 1 - (ii + 0.5) * h - (jj + 0.5) * h
        Z[ii, jj] = _cell_update(Z[ii + 1, jj + 1], Z[ii + 1, jj], Z[ii, jj + 1], wc, h, False)
    return Z


def cell_derivatives(Z, eps):
    """Cell-centred (Z_c, ∂_r Z, ∂_l Z, w_c) on every interior cell of the triangle."""
    n = Z.shape[0] - 1
    h = (1 - eps) / n
    out = []
    for s in range(2, n + 1):
        i = np.arange(1, s)
        j = s - i
        A, B, C, D = Z[i - 1, j - 1], Z[i, j - 1], Z[i - 1, j], Z[i, j]
        out.append((0.25 * (A + B + C + D), (B - A + D - C) / (2 * h), (C - A + D - B) / (2 * h),
                    1 - (i - 0.5) * h - (j - 0.5) * h, (i - 0.5 + j - 0.5) * h))
    return [np.concatenate(c) for c in zip(*out)]


def onshell_action(Z, eps):
    """∫_T w² g(∂_r Z, ∂_l Z) dr dl (the integral in (A.43)): cell midpoints plus the half cells on w = ε."""
    n = Z.shape[0] - 1
    h = (1 - eps) / n
    zc, dr, dl, wc, _ = cell_derivatives(Z, eps)
    total = np.sum(wc**2 * hyp.inner(zc[:, 0], dr, dl)) * h * h
    i = np.arange(1, n + 1)
    j = n + 1 - i
    A, B, C = Z[i - 1, j - 1], Z[i, j - 1], Z[i - 1, j]
    zt = (A + B + C) / 3
    wt = 1 - (i - 1 + 1 / 3) * h - (j - 1 + 1 / 3) * h
    total += np.sum(wt**2 * hyp.inner(zt[:, 0], (B - A) / h, (C - A) / h)) * h * h / 2
    return float(total)


def trapezoid(y, h):
    return h * (np.sum(y, axis=0) - 0.5 * (y[0] + y[-1]))


def richardson(coarse, fine):
    return (4 * fine - coarse) / 3
