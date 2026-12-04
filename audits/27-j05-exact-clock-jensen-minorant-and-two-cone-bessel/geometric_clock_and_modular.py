"""Part III: two-tip optical clocks on exact plane waves, and the linearized modular split.

III.1 uses g = -2 du dV + dx^T dx + x^T H(u) x du^2, H = h(u) diag(1, -1),
h = a + b u (1 - u) + c (2u - 1), tips p = 0 and q = (U, D, 0) with U = D = 1
(the family of Zenodo 10.5281/zenodo.24626767, Sec. 6).  Jacobi fields
B'' = H B decouple into beta'' = +-h beta.  A ray from p with transverse slope
a meets the edge where sum_i m_i beta_i^2 a_i^2 = 2D, m_i = beta_i'/beta_i -
gamma_i'/gamma_i.  With f = sqrt(beta_+ beta_-), E = (1 + |a|^2 / 2) / sqrt(2),
the cap f(z) = eps f(u) and c_ray = E f'(z)(u - z):
A = int f(u)^2 d^2a,  C_p = int f(u) f'(z)(u - z) d^2a / int f(u) / E d^2a,
and C_q is C_p of the reversed profile h(1 - u).  Y = (A / 2pi, C_p / C_*, C_q / C_*)
with C_* = (1 - eps) / sqrt(2).

III.2 checks the algebra behind Zenodo 10.5281/zenodo.24706813, Thm. 4.1 and
Cor. 5.1, with kappa = 1 / (16 pi G) and N = (R^2 - r^2) / (2R).
"""

import numpy as np
import sympy as sp

U_, W_, T_, EPS, C2 = sp.symbols('u w t epsilon C2')


# ------------------------------------------------ exact second-order map

def _average_c2(expr):
    """Average over the ray angle of a polynomial in C2 = cos(2 theta)."""
    poly = sp.Poly(sp.expand(expr), C2)
    return sum(co * [1, 0, sp.Rational(1, 2)][k] for (k,), co in poly.terms())


def second_order_readings(coeffs):
    """eta^2 coefficients (Y_A2, Y_p2) of Y for the wave eta * (a, b, c), exact in eps."""
    a, b, c = [sp.Rational(x) for x in coeffs]
    u, w, t, e = U_, W_, T_, EPS
    h = sp.expand(a + b * u * (1 - u) + c * (2 * u - 1))
    hw = h.subs(u, w)
    phi1 = sp.expand(sp.integrate((u - w) * w * hw, (w, 0, u)))
    phi2 = sp.expand(sp.integrate((u - w) * hw * phi1.subs(u, w), (w, 0, u)))
    psi1 = sp.expand(sp.integrate((u - w) * hw * (w - 1), (w, 1, u)))
    psi2 = sp.expand(sp.integrate((u - w) * hw * psi1.subs(u, w), (w, 1, u)))
    g1_even, g2 = sp.cancel(psi1 / (u - 1)), sp.cancel(psi2 / (u - 1))
    k1 = k2 = 0
    for sign, share in ((1, (1 + C2) / 2), (-1, (1 - C2) / 2)):
        b1, g1 = sign * phi1, sign * g1_even
        # F = beta beta' - beta^2 gamma'/gamma with gamma = (u - 1)(1 + eta g1 + eta^2 g2)
        f1 = sp.diff(u * b1, u) - 2 * u * b1 / (u - 1) - u**2 * sp.diff(g1, u)
        f2 = (b1 * sp.diff(b1, u) + sp.diff(u * phi2, u) - (b1**2 + 2 * u * phi2) / (u - 1)
              - 2 * u * b1 * sp.diff(g1, u) - u**2 * (sp.diff(g2, u) - g1 * sp.diff(g1, u)))
        k1, k2 = k1 + share * f1, k2 + share * f2
    # Edge K(u_S) = t / (1 - t) with K0 = u / (1 - u); u_S = t + eta d1 + eta^2 d2.
    k0p, k0pp = 1 / (1 - u) ** 2, 2 / (1 - u) ** 3
    d1 = sp.cancel((-k1 / k0p).subs(u, t))
    d2 = sp.cancel(-(k0pp * d1**2 / 2 + sp.diff(k1, u) * d1 + k2).subs(u, t) / k0p.subs(u, t))
    g = sp.cancel(phi2 - phi1**2 / (2 * u))  # f = u + eta^2 g
    g_t, g_slope = g.subs(u, t), sp.diff(g, u).subs(u, e * t)
    f2_edge = d2 + g_t
    z2 = e * d2 + e * g_t - g.subs(u, e * t)
    area = _average_c2(2 * t * f2_edge + d1**2)
    clock = _average_c2(f2_edge * (1 - e) * t + (1 - e) * d1**2 + t * (d2 - z2)
                        + (1 - e) * t * t * g_slope)
    radius = _average_c2(f2_edge)
    ya = sp.integrate(sp.cancel(area / t**2), (t, 0, 1))
    yp = sp.integrate(sp.cancel(clock / t**2), (t, 0, 1)) / (1 - e) \
        - sp.integrate(sp.cancel(radius / t), (t, 0, 1))
    return sp.expand(ya), sp.factor(sp.cancel(yp))


def jacobian_at_constant_wave():
    """J_eps with det DY(eta, 0, 0) = eta^3 det J + O(eta^5), by polarization."""
    basis = {'a': (1, 0, 0), 'b': (0, 1, 0), 'c': (0, 0, 1), 'ab': (1, 1, 0), 'ac': (1, 0, 1)}
    q = {k: second_order_readings(v) for k, v in basis.items()}
    rows = []
    for idx in (0, 1):
        rows.append([2 * q['a'][idx], q['ab'][idx] - q['a'][idx] - q['b'][idx],
                     q['ac'][idx] - q['a'][idx] - q['c'][idx]])
    # C_q is C_p of the reversed profile (a, b, -c).
    rows.append([rows[1][0], rows[1][1], -rows[1][2]])
    return sp.Matrix(rows).applyfunc(sp.factor)


# ------------------------------------------- nonperturbative ray solver

def _jacobi_series(h_coeffs, sign, terms=70):
    """Taylor coefficients of y'' = sign h y, y(0) = 0, y'(0) = 1 (h a polynomial in x)."""
    y = np.zeros(terms)
    y[1] = 1.0
    for k in range(terms - 2):
        conv = sum(h_coeffs[j] * y[k - j] for j in range(len(h_coeffs)) if k - j >= 0)
        y[k + 2] = sign * conv / ((k + 2) * (k + 1))
    return y


def _evaluate(series, x):
    powers = np.arange(len(series))
    value = np.polynomial.polynomial.polyval(x, series)
    slope = np.polynomial.polynomial.polyval(x, series[1:] * powers[1:])
    return value, slope


class PlaneWaveDiamond:
    """Exact (non-perturbative) readings of the U = D = 1 diamond for one profile."""

    def __init__(self, a, b, c):
        # h(u) = a - c + (b + 2c) u - b u^2 ; around u = 1 with x = u - 1:
        # h = a + c + (2c - b) x - b x^2
        self.p = [_jacobi_series([a - c, b + 2 * c, -b], s) for s in (1, -1)]
        self.q = [_jacobi_series([a + c, 2 * c - b, -b], s) for s in (1, -1)]

    def beta(self, u):
        return [_evaluate(s, u) for s in self.p]

    def edge_weight(self, u):
        """m_i beta_i^2 for i = +, - (the edge ellipsoid coefficients in the ray slope)."""
        out = []
        for sp_, sq in zip(self.p, self.q):
            bv, bd = _evaluate(sp_, u)
            gv, gd = _evaluate(sq, u - 1)
            out.append(bv * bd - bv * bv * gd / gv)
        return out

    def radius(self, u):
        (bp, dp), (bm, dm) = self.beta(u)
        f = np.sqrt(bp * bm)
        return f, (dp * bm + bp * dm) / (2 * f)


def _newton(fun, start, steps=40):
    x = start.copy()
    for _ in range(steps):
        value, slope = fun(x)
        x = x - value / slope
    return x


def diamond_readings(coeffs, eps, radial=48, angular=16, both_areas=False):
    """(A / 2pi, C_p / C_*, C_q / C_*) for the wave (a, b, c), by ray-by-ray root finding.

    The area is integrated over the rays of p; with both_areas it is also
    integrated over the rays of q (the reversed profile) and returned last.
    """
    out = []
    for a, b, c in [coeffs, (coeffs[0], coeffs[1], -coeffs[2])]:
        wave = PlaneWaveDiamond(a, b, c)
        x, wx = np.polynomial.legendre.leggauss(radial)
        t, wt = 0.5 * (1 + x), 0.5 * wx
        theta = np.pi * (np.arange(angular) + 0.5) / (2 * angular)  # quarter period suffices
        tt, th = np.meshgrid(t, theta, indexing='ij')
        slope2 = 2 * (1 - tt) / tt
        cos2, sin2 = np.cos(th) ** 2, np.sin(th) ** 2

        def edge(u):
            kp, km = wave.edge_weight(u)
            h = 1e-7
            kp2, km2 = wave.edge_weight(u + h)
            value = slope2 * (cos2 * kp + sin2 * km) - 2
            return value, (slope2 * (cos2 * kp2 + sin2 * km2) - 2 - value) / h
        u_edge = _newton(edge, tt.copy())
        f_edge, _ = wave.radius(u_edge)

        def cap(z):
            f, df = wave.radius(z)
            return f - eps * f_edge, df
        z = _newton(cap, eps * u_edge)
        _, df_cap = wave.radius(z)
        weight = wt[:, None] / tt**2 * (np.pi / (2 * angular)) * 4
        area = np.sum(weight * f_edge**2)
        clock = np.sum(weight * f_edge * df_cap * (u_edge - z))
        norm = np.sum(weight * f_edge * np.sqrt(2) * tt)
        out.append((area / (2 * np.pi), np.sqrt(2) * clock / norm / (1 - eps)))
    readings = np.array([out[0][0], out[0][1], out[1][1]])
    return (readings, out[1][0]) if both_areas else readings


def matched_pair(base, eps, shift, steps=6):
    """Solve Y(x) = Y(base) + (shift, 0, 0) by Newton with central differences."""
    target = diamond_readings(base, eps) + np.array([shift, 0.0, 0.0])
    x = np.array(base, dtype=float)
    for _ in range(steps):
        value = diamond_readings(tuple(x), eps) - target
        jac = np.empty((3, 3))
        for j in range(3):
            step = np.zeros(3)
            step[j] = 1e-4
            jac[:, j] = (diamond_readings(tuple(x + step), eps)
                         - diamond_readings(tuple(x - step), eps)) / 2e-4
        x = x - np.linalg.solve(jac, value)
    return x, target


# ------------------------------------------------ linearized modular split

def tt_projector(k):
    """Pi_{ij,kl} = (P_ik P_jl + P_il P_jk - P_ij P_kl) / 2 with P = 1 - k k^T / k^2."""
    p = sp.eye(3) - k * k.T / (k.T * k)[0]
    return lambda i, j, m, n: sp.simplify((p[i, m] * p[j, n] + p[i, n] * p[j, m] - p[i, j] * p[m, n]) / 2)


def separated_commutator(radius, distance):
    """[E-dot^Ein_11(f), E_11(g)] / (i G hbar) = (1 / R) 4 pi d_1^4 Delta^{-1} at d e_1."""
    x, y, z = sp.symbols('x y z', real=True)
    inverse_laplacian = -1 / (4 * sp.pi * sp.sqrt(x**2 + y**2 + z**2))
    kernel = sp.diff(inverse_laplacian, x, 4).subs({x: distance, y: 0, z: 0})
    return 4 * sp.pi * kernel / radius


def spectral_modular_split(n=48, box=16.0, radius=1.7, seed=3):
    """Integrated identity int N (|grad Z|^2 - |curl Z|^2) = -||Z||^2 / R on a periodic grid.

    P is the TT projection of (-Delta)^3 Y for a Gaussian symmetric tensor Y.
    Since k^4 Pi(k) is polynomial, P and Z = curl^{-1} P = (curl P) / k^2 are local
    differential images of Y and decay like Y, so the periodic box is harmless.
    Returns (lhs, rhs, <P, Delta^{-1} P> + ||Z||^2, max |curl Z - P|,
    max |tr P| / max |P|, max |div P| / max |P|).  The identity needs only
    div P = 0, so the trace is what certifies the TT projection.
    """
    rng = np.random.default_rng(seed)
    axis = (np.arange(n) - n // 2) * box / n
    grid = np.meshgrid(axis, axis, axis, indexing='ij')
    raw = np.zeros((3, 3) + grid[0].shape)
    for centre in rng.uniform(-1.0, 1.0, size=(3, 3)):
        sym = rng.normal(size=(3, 3))
        bump = np.exp(-sum((g - c) ** 2 for g, c in zip(grid, centre)) / 1.5)
        raw += (sym + sym.T)[:, :, None, None, None] * bump
    freq = 2 * np.pi * np.fft.fftfreq(n, d=box / n)
    k = np.array(np.meshgrid(freq, freq, freq, indexing='ij'))
    k2 = np.sum(k * k, axis=0)
    k2[0, 0, 0] = 1.0
    proj = np.eye(3)[:, :, None, None, None] - k[:, None] * k[None, :] / k2
    proj[:, :, 0, 0, 0] = 0.0
    hat = np.fft.fftn(raw, axes=(2, 3, 4)) * k2**3
    tt = (np.einsum('ikxyz,jlxyz,klxyz->ijxyz', proj, proj, hat)
          - 0.5 * np.einsum('ijxyz,klxyz,klxyz->ijxyz', proj, proj, hat))
    levi = np.zeros((3, 3, 3))
    for i, j, m in [(0, 1, 2), (1, 2, 0), (2, 0, 1)]:
        levi[i, j, m], levi[i, m, j] = 1, -1
    curl = lambda t_hat: 1j * np.einsum('iab,axyz,bjxyz->ijxyz', levi, k, t_hat)
    z_hat = curl(tt) / k2
    real = lambda t_hat: np.fft.ifftn(t_hat, axes=(-3, -2, -1)).real
    p_field, z_field = real(tt), real(z_hat)
    grad_z = real(1j * k[:, None, None] * z_hat[None])
    lapse = (radius**2 - sum(g * g for g in grid)) / (2 * radius)
    cell = (box / n) ** 3
    lhs = cell * np.sum(lapse * (np.sum(grad_z**2, axis=(0, 1, 2)) - np.sum(p_field**2, axis=(0, 1))))
    rhs = -cell * np.sum(z_field**2) / radius
    nonlocal_pairing = -cell * np.sum(np.abs(tt) ** 2 / k2) / n**3
    scale = np.max(np.abs(p_field))
    max_trace = np.max(np.abs(np.einsum('iixyz->xyz', p_field))) / scale
    max_div = np.max(np.abs(real(1j * np.einsum('axyz,aixyz->ixyz', k, tt)))) / scale
    return (lhs, rhs, nonlocal_pairing + cell * np.sum(z_field**2),
            np.max(np.abs(real(curl(z_hat)) - p_field)), max_trace, max_div)
