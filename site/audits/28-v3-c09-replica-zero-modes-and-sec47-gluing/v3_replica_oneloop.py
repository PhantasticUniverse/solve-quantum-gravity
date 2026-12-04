"""Part I: the one-loop Lorentzian replica trick of arXiv:2611.34924v3 Sec. 5.5 and App. D.4.

Equation numbers are those printed in the v3 PDF.  Units: G_N = hbar = 1 unless a
symbol says otherwise, l_P^2 = G_N hbar, s = A/(4 G_N hbar) = pi b^2 / l_P^2.
The only imported number is the graviton+ghost Seeley-DeWitt coefficient
53/(45 (4 pi)^2) of [147, 148]; Audit 06 (row 5) re-derived it as 212/180.
Everything else is computed here.  See PROOF.md for the derivations.
"""

from fractions import Fraction
from itertools import product

import mpmath as mp
import numpy as np
import sympy as sp

A4_GRAVITON_GHOST = sp.Rational(53, 45)  # times (4 pi)^-2 int Riem^2, Ricci-flat

n_rep = sp.Symbol('n', positive=True)
log_b = sp.Symbol('logb', real=True)


# ----------------------------------------------------------- tensor calculus
def schwarzschild(b=None):
    """Coordinates (t, r, theta, phi) and g = diag(-f, 1/f, r^2, r^2 sin^2) with f = 1 - b/r.

    For r < b this is the interior, where t is spacelike and r is time.
    """
    t, r, th, ph = sp.symbols('t r theta phi', real=True)
    b = sp.Symbol('b', positive=True) if b is None else b
    f = 1 - b / r
    g = sp.diag(-f, 1 / f, r**2, r**2 * sp.sin(th) ** 2)
    return (t, r, th, ph), g, b


def simplify_trig(expr):
    """Simplify trigonometric rational expressions to a canonical form."""
    return sp.simplify(sp.trigsimp(sp.expand_trig(sp.simplify(expr))))


def christoffel(x, g):
    ginv = g.inv()
    dim = len(x)
    return [[[sp.simplify(sum(ginv[a, d] * (sp.diff(g[d, b], x[c]) + sp.diff(g[d, c], x[b])
                                              - sp.diff(g[b, c], x[d])) for d in range(dim)) / 2)
              for c in range(dim)] for b in range(dim)] for a in range(dim)]


def riemann(x, gam):
    """R^a_{bcd} = d_c Gam^a_{db} - d_d Gam^a_{cb} + Gam^a_{ce} Gam^e_{db} - Gam^a_{de} Gam^e_{cb}."""
    dim = len(x)
    out = {}
    for a, b, c, d in product(range(dim), repeat=4):
        out[a, b, c, d] = sp.simplify(
            sp.diff(gam[a][d][b], x[c]) - sp.diff(gam[a][c][b], x[d])
            + sum(gam[a][c][e] * gam[e][d][b] - gam[a][d][e] * gam[e][c][b] for e in range(dim)))
    return out


def ricci(riem, dim=4):
    return sp.Matrix(dim, dim, lambda b, d: sp.simplify(sum(riem[a, b, a, d] for a in range(dim))))


def kretschmann(g, riem, dim=4):
    ginv = g.inv()
    low = {k: sum(g[k[0], e] * riem[e, k[1], k[2], k[3]] for e in range(dim)) for k in riem}
    total = 0
    for a, b, c, d in product(range(dim), repeat=4):
        if low[a, b, c, d] == 0:
            continue
        up = ginv[a, a] * ginv[b, b] * ginv[c, c] * ginv[d, d]  # diagonal metric
        total += low[a, b, c, d] ** 2 * up
    return sp.simplify(total)


def cov_vector(x, gam, X):
    """nabla_a X_b for a covector X_b."""
    dim = len(x)
    return sp.Matrix(dim, dim, lambda a, b: sp.diff(X[b], x[a])
                     - sum(gam[c][a][b] * X[c] for c in range(dim)))


def cov_tensor2(x, gam, T):
    """nabla_c T_ab as a dict keyed (c, a, b)."""
    dim = len(x)
    return {(c, a, b): sp.diff(T[a, b], x[c])
            - sum(gam[e][c][a] * T[e, b] + gam[e][c][b] * T[a, e] for e in range(dim))
            for c, a, b in product(range(dim), repeat=3)}


def killing_fields(x):
    """Upper components of the so(3) rotations and of d_t."""
    t, r, th, ph = x
    X1 = [0, 0, -sp.sin(ph), -sp.cot(th) * sp.cos(ph)]
    X2 = [0, 0, sp.cos(ph), -sp.cot(th) * sp.sin(ph)]
    X3 = [0, 0, 0, 1]
    X0 = [1, 0, 0, 0]
    return {'X1': X1, 'X2': X2, 'X3': X3, 'X0': X0}


def lie_bracket(x, X, Y):
    return [sp.simplify(sum(X[b] * sp.diff(Y[a], x[b]) - Y[b] * sp.diff(X[a], x[b])
                            for b in range(len(x)))) for a in range(len(x))]


def killing_data(x, g, gam, ric, Xup):
    """Return (Killing form, divergence, ghost operator) for an upper-index field X^a.

    The de Donder ghost operator is (Delta_gh X)_a = -nabla^c nabla_c X_a - R_ab X^b.
    """
    dim = len(x)
    ginv = g.inv()
    Xlow = [sp.simplify(sum(g[a, b] * Xup[b] for b in range(dim))) for a in range(dim)]
    nab = cov_vector(x, gam, Xlow)
    killing = sp.simplify(nab + nab.T)
    div = sp.simplify(sum(ginv[a, b] * nab[a, b] for a in range(dim) for b in range(dim)))
    second = cov_tensor2(x, gam, nab)  # nabla_c nabla_a X_b
    box = [sp.simplify(sum(ginv[c, a] * second[c, a, b] for c in range(dim) for a in range(dim)))
           for b in range(dim)]
    ghost = [sp.simplify(-box[b] - sum(ric[b, c] * Xup[c] for c in range(dim))) for b in range(dim)]
    return killing, div, ghost


def lichnerowicz(x, g, gam, riem, ric, h):
    """Delta_L h_ab = -box h_ab - 2 R_acbd h^cd + R_ac h^c_b + R_bc h^c_a for a symmetric h."""
    dim = len(x)
    ginv = g.inv()
    nh = cov_tensor2(x, gam, h)
    raised = ginv * h * ginv
    nnh = {}
    for d, c, a, b in product(range(dim), repeat=4):
        nnh[d, c, a, b] = sp.diff(nh[c, a, b], x[d]) - sum(
            gam[e][d][c] * nh[e, a, b] + gam[e][d][a] * nh[c, e, b] + gam[e][d][b] * nh[c, a, e]
            for e in range(dim))
    low = {k: sum(g[k[0], e] * riem[e, k[1], k[2], k[3]] for e in range(dim)) for k in riem}
    lich = sp.zeros(dim, dim)
    for a, b in product(range(dim), repeat=2):
        box = sum(ginv[c, d] * nnh[d, c, a, b] for c in range(dim) for d in range(dim))
        rterm = sum(low[a, c, b, d] * raised[c, d] for c in range(dim) for d in range(dim))
        mixed = sum(ric[a, c] * sum(ginv[c, e] * h[e, b] for e in range(dim))
                    + ric[b, c] * sum(ginv[c, e] * h[e, a] for e in range(dim)) for c in range(dim))
        lich[a, b] = simplify_trig(-box - 2 * rterm + mixed)
    return lich


def conformal_mode(x, g, gam, riem, ric, phi):
    """For h_ab = phi g_ab: de Donder vector, Lichnerowicz Delta_L h and the DeWitt density.

    de Donder: nabla^a h_ab - (1/2) nabla_b h.  DeWitt: h_ab h^ab - (1/2)(h^a_a)^2.
    """
    dim = len(x)
    ginv = g.inv()
    h = phi * g
    nh = cov_tensor2(x, gam, h)
    trace = sp.simplify(sum(ginv[a, b] * h[a, b] for a in range(dim) for b in range(dim)))
    donder = [simplify_trig(sum(ginv[a, c] * nh[c, a, b] for a in range(dim) for c in range(dim))
                 - sp.diff(trace, x[b]) / 2) for b in range(dim)]
    hup = ginv * h * ginv
    hh = sp.simplify(sum(h[a, b] * hup[a, b] for a in range(dim) for b in range(dim)))
    dewitt = sp.simplify(hh - trace**2 / 2)
    return donder, lichnerowicz(x, g, gam, riem, ric, h), dewitt, trace


# -------------------------------------------------------- scaling of the norms
def scaled_region_norms(rho1, rho2, tbar):
    """Norms on the region rho1 < r/b < rho2, 0 < t/b < tbar of g = b^2 gbar (exact).

    Returns Vol, ||X_3||^2 with fixed upper components (the group generator)
    and ||X_3||^2 with fixed lower components, all as functions of b.
    """
    b = sp.Symbol('b', positive=True)
    tb, rb, th = sp.symbols('tbar rbar theta', positive=True)
    sqrtg = b**4 * rb**2 * sp.sin(th)  # |det(b^2 gbar)|^(1/2), since |gbar_tt gbar_rr| = 1
    gphph = b**2 * rb**2 * sp.sin(th) ** 2
    xi_low = rb**2 * sp.sin(th) ** 2   # gbar_{phi phi} X^phi: the barred covector, b-independent
    lims = [(th, 0, sp.pi), (rb, rho1, rho2), (tb, 0, tbar)]
    vol = 2 * sp.pi * sp.integrate(sqrtg, *lims)
    upper = 2 * sp.pi * sp.integrate(sqrtg * gphph, *lims)          # X^phi = 1
    lower = 2 * sp.pi * sp.integrate(sqrtg * xi_low**2 / gphph, *lims)
    return b, sp.simplify(vol), sp.simplify(upper), sp.simplify(lower)


def log_exponent(expr, b):
    """d log(expr) / d log(b), required to be a constant."""
    return sp.simplify(b * sp.diff(sp.log(expr), b))


def exterior_rotation_norm(R):
    """||X_3||^2 on the Euclidean Schwarzschild exterior b < r < R (period 4 pi b), b = 1."""
    r, th = sp.symbols('r theta', positive=True)
    return sp.simplify(4 * sp.pi * 2 * sp.pi * sp.integrate(r**2 * sp.sin(th) * r**2 * sp.sin(th) ** 2,
                                                            (th, 0, sp.pi), (r, 1, R)))


# ------------------------------------------------- replica bookkeeping (5.85)-(5.104)
def gauss_bonnet_round_sphere():
    """int_S R[q] dA for a round two-sphere of radius b (exact, b-independent)."""
    b, th, ph = sp.symbols('b theta phi', positive=True)
    return sp.simplify(sp.integrate(sp.integrate(2 / b**2 * b**2 * sp.sin(th), (th, 0, sp.pi)), (ph, 0, 2 * sp.pi)))


def replica_chain():
    """Exact chain (5.85)-(5.104).  Returns a dict of sympy rationals."""
    gb = gauss_bonnet_round_sphere()
    i_diff = 8 * sp.pi * (1 - n_rep) * gb                                     # (5.85)-(5.87)
    k_const = A4_GRAVITON_GHOST * i_diff / (4 * sp.pi) ** 2 + n_rep - 1       # (5.92)
    curvature_only = A4_GRAVITON_GHOST * i_diff / (4 * sp.pi) ** 2
    # (5.82)/(5.93): log W = -d_n[k_n - n k_1] log(b/l_P), and log(b/l_P) = (1/2) log s + O(1)
    per_log_b = sp.simplify(-sp.diff(k_const, n_rep))
    curv_log_b = sp.simplify(-sp.diff(curvature_only, n_rep))
    log_w = per_log_b / 2
    # (5.94): Z_band = int_{a1 s*}^{a2 s*} s^p ds ~ s*^{p+1}
    s_star, y, a1, a2 = sp.symbols('s_star y a1 a2', positive=True)
    z_band = sp.integrate((y * s_star) ** log_w, (y, a1, a2)) * s_star
    c_d = log_exponent(z_band, s_star)
    q = sp.Symbol('q')
    q_val = sp.solve(sp.Eq(q / (2 * (1 - q)), c_d), q)[0]                     # (5.95)
    # (5.100), (5.103): divide by Delta s ~ s*, multiply by d s_M / dM with s_M = 4 pi G M^2
    M, G = sp.symbols('M G', positive=True)
    s_m = 4 * sp.pi * G * M**2
    jac = log_exponent(sp.diff(s_m, M), M) / log_exponent(s_m, M)            # exponent of s_M
    c_m = c_d + log_exponent(1 / s_star, s_star) + jac
    return {'gauss_bonnet': gb, 'curvature_log_s': curv_log_b / 2, 'zero_mode_log_s': (per_log_b - curv_log_b) / 2,
            'log_w': log_w, 'c_d': c_d, 'q': q_val, 'c_m': c_m, 'jacobian_power': jac}


def completed_square(n=n_rep):
    """(5.76): returns the difference between the two sides, which must simplify to 0."""
    s, sb, sig = sp.symbols('s s_b sigma', positive=True)
    lhs = -(n - 1) * s - n * (s - sb) ** 2 / (2 * sig**2)
    sn = sb - (n - 1) * sig**2 / n
    rhs = -(n - 1) * sb + (n - 1) ** 2 * sig**2 / (2 * n) - n * (s - sn) ** 2 / (2 * sig**2)
    return sp.simplify(sp.expand(lhs - rhs))


def width_entropy_term():
    """(5.78): -d_n log[(2 pi sigma^2/n)^(1/2) / (2 pi sigma^2)^(n/2)] at n = 1."""
    sig = sp.Symbol('sigma', positive=True)
    expr = sp.log(sp.sqrt(2 * sp.pi * sig**2 / n_rep)) - n_rep / 2 * sp.log(2 * sp.pi * sig**2)
    return sig, sp.simplify(-sp.diff(expr, n_rep).subs(n_rep, 1))


def replica_identity():
    """(5.82) given W_{l,n} = exp[-(n-1)s] W_l: returns -d_n log(W_n / W^n) at n = 1."""
    s = sp.Symbol('s', positive=True)
    W = sp.Function('W')(s)
    ratio = sp.exp(-(n_rep - 1) * s) * W / W**n_rep
    return s, W, sp.simplify(-sp.diff(sp.expand_log(sp.log(ratio), force=True), n_rep).subs(n_rep, 1))


# ------------------------------------------------------- Beta law (5.96)-(5.98)
def beta_moments(c):
    """Exact moments of the law Pr(s/s* <= a) = a^c on [0, 1]."""
    c = Fraction(c)
    m1 = c / (c + 1)
    m2 = c / (c + 2)
    var = m2 - m1 * m1
    return m1, m2, var, var / (m1 * m1)


def clock_law_mean(c):
    """Mean of x with Pr(x <= t) = t^(2c): the clock reading fraction, equal to q."""
    c = Fraction(c)
    return 2 * c / (2 * c + 1)


def soft_edge_relative_fluctuation(c, m):
    """Relative spread of s/s* for the density y^(c-1) exp(-y^m) on y > 0 (m -> infinity: sharp edge)."""
    c, m = mp.mpf(c), mp.mpf(m)
    mom = lambda k: mp.gamma((c + k) / m)
    return mp.sqrt(mom(2) * mom(0) / mom(1) ** 2 - 1)


def joint_cdf(x, a, c):
    """Joint law (5.98) of (clock/l, s/s*) from u/l = sqrt(s/s*) (5.96)."""
    return min(x * x, a) ** c


def joint_cdf_quadrature(x, a, c):
    """Independent route: integrate the area density c y^(c-1) over {sqrt(y) <= x, y <= a}."""
    top = min(mp.mpf(x) ** 2, mp.mpf(a))
    return mp.quad(lambda y: c * y ** (c - 1), [0, top])


# --------------------------------------------------- zero modes and the replica
def zero_mode_shift(beta, shared, per_copy):
    """Shift of log W (coefficient of log s) from ghost zero modes along Killing fields.

    Removing a ghost zero mode from det' adds +2 log b per mode (the ghost enters k
    with weight -2 and eigenvalues scale as b^-2); dividing by the isometry-group
    volume in the L2-induced measure gives -beta log b per mode.  The cyclic trace
    has `shared` modes and each separately closed copy `per_copy`.
    """
    count = shared - n_rep * per_copy
    log_ratio = (2 - beta) * count  # coefficient of log(b/l_P) in log(W_n / W^n)
    return sp.Rational(1, 2) * sp.simplify(-sp.diff(log_ratio, n_rep))


def metric_zero_mode_shift():
    """(D.66)-(D.68): -d_n[(n-1) log(b/l_P) + log(J_n/J_1^n)] in units of log s.

    J_n^2 = Vol(D_n)/(l_P^4 s^2) with Vol(D_n) = n c_V b^4 and s = pi b^2/l_P^2.
    """
    b, cv, lp = sp.symbols('b c_V l_P', positive=True)
    s = sp.pi * b**2 / lp**2
    jn = sp.sqrt(n_rep * cv * b**4 / (lp**4 * s**2))
    j1 = jn.subs(n_rep, 1)
    expr = (n_rep - 1) * sp.log(b / lp) + sp.log(jn) - n_rep * sp.log(j1)
    shift = sp.simplify(-sp.diff(sp.expand_log(expr, force=True), n_rep).subs(n_rep, 1))
    # coefficient of log s = 2 log b + const
    return sp.simplify(b * sp.diff(shift, b) / 2), sp.simplify(sp.diff(jn, b))


def cyclic_killing_dimension(rotations):
    """dim of {X_i in so(3)} with X_{i+1} = R_i X_i R_i^T cyclically (adjoint matching at S)."""
    n = len(rotations)
    basis = [np.array([[0, 0, 0], [0, 0, -1], [0, 1, 0]], float),
             np.array([[0, 0, 1], [0, 0, 0], [-1, 0, 0]], float),
             np.array([[0, -1, 0], [1, 0, 0], [0, 0, 0]], float)]

    def coords(m):
        return np.array([m[2, 1], m[0, 2], m[1, 0]])

    ad = [np.column_stack([coords(R @ e @ R.T) for e in basis]) for R in rotations]
    rows = np.zeros((3 * n, 3 * n))
    for i in range(n):
        j = (i + 1) % n
        rows[3 * i:3 * i + 3, 3 * j:3 * j + 3] += np.eye(3)
        rows[3 * i:3 * i + 3, 3 * i:3 * i + 3] -= ad[i]
    sv = np.linalg.svd(rows, compute_uv=False)
    return int(np.sum(sv < 1e-10))


def rotation(axis, angle):
    axis = np.asarray(axis, float) / np.linalg.norm(axis)
    k = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + np.sin(angle) * k + (1 - np.cos(angle)) * k @ k


# ------------------------------------------------ multiplier contour (D.63)-(D.65)
def multiplier_integral(J, c, a, sign, eps):
    """int dz int dbeta/(2 pi) exp(-eps beta^2) exp(-sign a z^2 - i beta (z/J + c)), closed form.

    The beta integral gives exp(-u^2/(4 eps))/sqrt(4 pi eps), u = z/J + c.  Returns
    None if the remaining z Gaussian diverges.
    """
    J, c, a, eps = (mp.mpf(v) for v in (J, c, a, eps))
    alpha = sign * a * J**2 + 1 / (4 * eps)
    if alpha <= 0:
        return None
    gamma = sign * a * J**2
    return J / mp.sqrt(4 * mp.pi * eps) * mp.sqrt(mp.pi / alpha) * mp.exp(-gamma * c**2 / (4 * eps * alpha))


def multiplier_integral_quadrature(J, c, a, sign, eps):
    """Independent route: integrate the nascent delta against the z weight numerically."""
    J, c, a, eps = (mp.mpf(v) for v in (J, c, a, eps))
    width = mp.sqrt(eps) * J * 40
    centre = -c * J
    f = lambda z: mp.exp(-sign * a * z**2) * mp.exp(-(z / J + c) ** 2 / (4 * eps)) / mp.sqrt(4 * mp.pi * eps)
    return mp.quad(f, [centre - width, centre, centre + width])


# ------------------------------------------------------------- Kerr and spin
def kerr_relations():
    """Christodoulou (5.101) in terms of s, s_M and j = J/hbar (G, hbar explicit)."""
    M, A, J, G, hb = sp.symbols('M A J G hbar', positive=True)
    christodoulou = A / (16 * sp.pi * G**2) + 4 * sp.pi * J**2 / A
    s = A / (4 * G * hb)
    s_m = 4 * sp.pi * G * M**2 / hb
    exact = sp.simplify((s_m - s).subs(M**2, christodoulou) - 4 * sp.pi**2 * (J / hb) ** 2 / s)
    kerr_area = 8 * sp.pi * G**2 * (M**2 + sp.sqrt(M**4 - J**2 / G**2))
    consistency = sp.simplify(christodoulou.subs(A, kerr_area) - M**2)
    # expansion in j at fixed s_M: s solves s^2 - s_M s + 4 pi^2 j^2 = 0 (Schwarzschild branch)
    sm, j = sp.symbols('s_M j', positive=True)
    s_branch = (sm + sp.sqrt(sm**2 - 16 * sp.pi**2 * j**2)) / 2
    series = sp.series(sm - s_branch, j, 0, 7).removeO()
    return exact, consistency, sp.expand(series), (sm, j)


def gaussian_spin_factor(C):
    """<exp(-4 pi^2 j.j / s)> for j ~ N(0, s C): (D.78) closed form det(1 + 8 pi^2 C)^(-1/2)."""
    return 1 / np.sqrt(np.linalg.det(np.eye(3) + 8 * np.pi**2 * np.asarray(C)))


def gaussian_spin_factor_hermite(C, s, order=40):
    """Independent route: tensor Gauss-Hermite quadrature of the same average."""
    x, w = np.polynomial.hermite.hermgauss(order)
    L = np.linalg.cholesky(s * np.asarray(C))
    grid = np.stack(np.meshgrid(x, x, x, indexing='ij'), axis=-1).reshape(-1, 3)
    weight = np.prod(np.stack(np.meshgrid(w, w, w, indexing='ij'), axis=-1).reshape(-1, 3), axis=1)
    jv = np.sqrt(2) * grid @ L.T
    return np.sum(weight * np.exp(-4 * np.pi**2 * np.sum(jv * jv, axis=1) / s)) / np.pi**1.5


def ball_spin_factor(s, radius):
    """<exp(-4 pi^2 |j|^2 / s)> for j uniform on the ball |j| <= radius (exact, mpmath)."""
    s, R = mp.mpf(s), mp.mpf(radius)
    a = 4 * mp.pi**2 / s
    inner = (mp.pi / a) ** 1.5 * mp.erf(mp.sqrt(a) * R) - 2 * mp.pi * R / a * mp.exp(-a * R**2)
    return inner / (4 * mp.pi * R**3 / 3)


def log_slope(f, s, h=mp.mpf('1e-6')):
    """d log f / d log s by a central difference in log s."""
    s = mp.mpf(s)
    return (mp.log(f(s * mp.e**h)) - mp.log(f(s * mp.e ** (-h)))) / (2 * h)


def clock_of_area(s, s_star, ell):
    """(D.57): classical clock reading u* = (1 - eps) b = ell sqrt(s/s*)."""
    return ell * sp.sqrt(s / s_star)


SEN_LN_A = {  # coefficients of ln a in arXiv:1205.0971v2 for D = 4 pure gravity
    'fixed_J_vector': (sp.Rational(212, 45), -1),   # (1.1): C_local - N_C, N_C = 1
    'mixed': (sp.Rational(212, 45), 0),             # (1.4)
    'singlet': (sp.Rational(212, 45), -3),          # (1.5): N_R = 3
}


def sen_ln_area(ensemble):
    """Sen's coefficient of ln A_H (A_H ~ a^2)."""
    local, shift = SEN_LN_A[ensemble]
    return (local + shift) / 2
