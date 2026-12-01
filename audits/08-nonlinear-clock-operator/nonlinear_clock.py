"""Audit 08 (T01 / C06): a finite, nonlinear-target truncation of the null-cone clock operator.

arXiv:2611.34924v1, Eqs. (3.26c), (3.42b-c), (3.45), (4.20)-(4.27), Sec. 5.1 (5.4-5.8, fn. 18), App. C.2
(C.9-C.15), App. D.3 (D.39-D.44).

Model (one null generator y, one angular harmonic, both polarizations, radial interval v in [eps, 1]):

  * Target space.  q_bar(z^1, z^2) of Eq. (4.21a) gives the SL(2,R)/SO(2) metric g = diag(1, e^{2 z^1})
    of Eq. (4.21c) (Gaussian curvature -1).  Eq. (3.42c) becomes alpha = (1/2) int v^2 g_ab(z) zdot^a dz^b dv.
  * Symplectic structure.  The paper's Omega = iota^* dTheta (3.45) is NONLINEAR in z (cross term
    ~ e^{2z^1} zdot^2 dz^1 ^ dz^2).  We quantize on Omega_0, its linearization at the spherical background
    (z = 0), which is what the Gaussian / Fock construction of Eqs. (4.7)-(4.10) uses; the dropped
    first-order field-dependent bracket {z^1, z^2} is quantified separately (Section G).
    Omega_0 = kappa int v^2 dzdot ^ dz dv = kappa int dx' ^ dx dv with x = v z (Eq. D.43), with fixed data
    at both ends (D.42).  Galerkin: x = sum_{n<=M} c_n sqrt(2) sin(n pi u), u = (v - eps)/(1 - eps).
    Sign: Pi = +Omega_0^{-1}, {q, p} = +1, as in Chandrasekaran (A.34)-(A.36) and Audit 16 (unified 2026-12-01).
  * Coupling.  kappa = s / (4 pi (2j + 1)) for a zonal harmonic of degree j evaluated at its pole
    (s = A / (4 G hbar)); the harmonic j is an explicit parameter (default j = 2).
  * Clock.  Xi(v) = (1/4) int_eps^v s' [ (d z^1)^2 + e^{2 z^1} (d z^2)^2 ] ds'   (Eq. 4.22);
    flat comparison drops the e^{2 z^1} factor.  u_* proportional to int dv e^{Xi(v)} (Eq. 4.26 at fixed
    rho_S), with the focusing cutoff min(Xi, Xi_*) of Sec. 5.1 / Eq. (C.11).

Nothing here proves a continuum statement: every fixed (M, K) truncation is Hilbert-Schmidt benign
(Shale 1962), so finite-cutoff numbers are evidence about trends only (see PROOF.md).
"""

from __future__ import annotations

import math

import numpy as np
import sympy as sp

# ---------------------------------------------------------------------------
# A. Symbolic: Eq. (4.21) target space and Eq. (3.42c) reduction
# ---------------------------------------------------------------------------


def verify_target_space_symbolic() -> dict:
    """det q_bar = 1; (1/2) q^{AC} q^{BD} dq_AB d'q_CD = dz1 d'z1 + e^{2 z1} dz2 d'z2 (4.21b-c);
    Gaussian curvature of g is -1; (1/4) (dq)^{AB} dq_AB  = (1/2) g_ab zdot^a dz^b (3.42c integrand);
    and v^2 (zdot_1 z_2 - zdot_2 z_1) = x_1' x_2 - x_2' x_1 for x = v z (D.43)."""
    z1, z2, v = sp.symbols("z1 z2 v", real=True)
    a1, a2, b1, b2 = sp.symbols("a1 a2 b1 b2", real=True)  # two variations
    q = sp.Matrix([[sp.exp(z1), sp.exp(z1) * z2], [sp.exp(z1) * z2, sp.exp(-z1) + sp.exp(z1) * z2**2]])
    qi = q.inv()
    det_ok = sp.simplify(q.det() - 1) == 0

    def var(d1, d2):
        return q.diff(z1) * d1 + q.diff(z2) * d2

    dq, dq2 = var(a1, a2), var(b1, b2)
    pairing = sp.simplify(sp.Rational(1, 2) * (qi * dq * qi * dq2).trace())
    g = sp.diag(1, sp.exp(2 * z1))
    metric_ok = sp.simplify(pairing - (a1 * b1 + sp.exp(2 * z1) * a2 * b2)) == 0
    # Gaussian curvature of dz1^2 + e^{2 z1} dz2^2: K = -(1/sqrt(G)) d^2 sqrt(G)/dz1^2 with sqrt(G) = e^{z1}
    kcurv = sp.simplify(-sp.diff(sp.exp(z1), z1, 2) / sp.exp(z1))
    # alpha integrand: (1/4) (d_v q)^{AB} dq_AB with d_v q = var(zdot1, zdot2)
    zd1, zd2 = sp.symbols("zd1 zd2", real=True)
    dvq = var(zd1, zd2)
    alpha_int = sp.simplify(sp.Rational(1, 4) * (qi * dvq * qi * dq).trace())
    alpha_ok = sp.simplify(alpha_int - sp.Rational(1, 2) * (zd1 * a1 + sp.exp(2 * z1) * zd2 * a2)) == 0
    # D.43: with x = v z, v^2 (z1' z2 - z2' z1) = x1' x2 - x2' x1
    f1, f2 = sp.Function("f1")(v), sp.Function("f2")(v)
    zz1, zz2 = f1 / v, f2 / v
    lhs = v**2 * (sp.diff(zz1, v) * zz2 - sp.diff(zz2, v) * zz1)
    rhs = sp.diff(f1, v) * f2 - sp.diff(f2, v) * f1
    d43_ok = sp.simplify(lhs - rhs) == 0
    # cross term of the exact form d(alpha): coefficient of dz1 ^ dz2 from d(e^{2 z1} zdot2 dz2)
    cross = sp.diff(sp.exp(2 * z1) * zd2, z1)
    return {
        "det_q_is_1": det_ok,
        "metric_4_21c": metric_ok,
        "g": g,
        "gaussian_curvature": kcurv,
        "alpha_integrand_3_42c": alpha_ok,
        "eq_D43_identity": d43_ok,
        "exact_form_cross_coefficient": sp.simplify(cross),
    }


# ---------------------------------------------------------------------------
# B. Chiral Galerkin phase space, vacua, Darboux frames
# ---------------------------------------------------------------------------


def _abs_antisym(x: np.ndarray) -> np.ndarray:
    """sqrt(X^T X) for real antisymmetric X."""
    w, u = np.linalg.eigh(x.T @ x)
    w = np.clip(w, 0.0, None)
    return (u * np.sqrt(w)) @ u.T


def _sqrtm_psd(c: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    w, u = np.linalg.eigh(c)
    if w.min() <= 0:
        raise ValueError("matrix not positive definite")
    return (u * np.sqrt(w)) @ u.T, (u / np.sqrt(w)) @ u.T


def poisson_from_omega(omega: np.ndarray) -> np.ndarray:
    """Poisson tensor of a nondegenerate Omega_ij = (d alpha)(d_i, d_j): Pi = +Omega^{-1}, antisymmetrised.  With
    alpha = p dq, Omega = dp ^ dq and {q, p} = Pi^{qp} = +1 (Faddeev-Jackiw); this is the sign of Chandrasekaran
    (A.34)-(A.36) and of Audit 16's poisson_from_omega (suites do not import each other)."""
    p = np.linalg.inv(omega)
    return 0.5 * (p - p.T)


def canonical_pair_bracket() -> float:
    """{q, p} for alpha = p dq on R^2 (coordinates (q, p)): Omega = dp ^ dq = [[0, -1], [1, 0]]."""
    return float(poisson_from_omega(np.array([[0.0, -1.0], [1.0, 0.0]]))[0, 1])


def kappa_from_area(s_area: float, j: int = 2) -> float:
    """Symplectic coefficient per unit field for a zonal degree-j harmonic at its pole (see module doc)."""
    return s_area / (4.0 * math.pi * (2 * j + 1))


class ChiralModel:
    """M sine modes per polarization on u in [0,1]; Omega_0 = 2 kappa T with T_mn = int phi_m' phi_n du.

    Omega_0 = d alpha with alpha = kappa c^T T dc (= p dq up to an exact term), so the Poisson tensor is
    Pi = +Omega_0^{-1} (poisson_from_omega): {q, p} = +1, the sign of Chandrasekaran (A.34)-(A.36) and Audit 16.  On
    mean-zero smearings it reproduces the (A.36) kernel -(1/(4 kappa)) sgn(u - u'), i.e. -(1/(2 kappa)) theta(u - u').
    (Before 2026-12-01 this was -Omega_0^{-1}: omega(X_F, .) = dF applied to omega = +d alpha; see PROOF.md.)"""

    def __init__(self, m_modes: int, kappa: float, eps: float = 0.1, vacuum: str = "L2"):
        if m_modes % 2:
            raise ValueError("M must be even (odd-dimensional antisymmetric forms are degenerate)")
        self.m = m_modes
        self.kappa = kappa
        self.eps = eps
        n = np.arange(1, m_modes + 1, dtype=float)
        self.n = n
        a, b = np.meshgrid(n, n, indexing="ij")
        with np.errstate(divide="ignore", invalid="ignore"):
            t = np.where(a != b, 2 * a * b * (1 - (-1.0) ** (a + b)) / (b * b - a * a), 0.0)
        self.t = t
        self.omega0 = 2 * kappa * t
        self.pi = poisson_from_omega(self.omega0)
        self.cov = self.vacuum_covariance(vacuum)
        self.s_frame = self.darboux_frame(self.cov)

    # vacua -----------------------------------------------------------------
    def vacuum_covariance(self, kind: str) -> np.ndarray:
        """Symmetric covariance of the ground state of (1/2) c^T G c: L2 metric G = 1 (chiral positive-frequency
        vacuum) or H1 metric G = diag((n pi)^2)."""
        if kind == "L2":
            gmat = np.eye(self.m)
        elif kind == "H1":
            gmat = np.diag((self.n * np.pi) ** 2)
        else:
            raise ValueError(kind)
        gh, ghi = _sqrtm_psd(gmat)
        return 0.5 * ghi @ _abs_antisym(gh @ self.pi @ gh) @ ghi

    def darboux_frame(self, cov: np.ndarray) -> np.ndarray:
        """Symplectic S with S J S^T = Pi and S S^T = 2 cov (cov pure): xi = S^{-1} c are canonical (q, p)
        in which the Gaussian with covariance cov is the Fock vacuum."""
        ch, chi = _sqrtm_psd(cov)
        kmat = chi @ self.pi @ chi
        w, vecs = np.linalg.eigh(1j * kmat)
        pos = vecs[:, w > 0]
        half = self.m // 2
        if pos.shape[1] != half or not np.allclose(w[w > 0], 2.0, atol=1e-7):
            raise ValueError("covariance is not a pure Gaussian for this Poisson tensor")
        a_vec = math.sqrt(2) * pos.real
        b_vec = math.sqrt(2) * pos.imag
        o = np.hstack([a_vec, -b_vec])
        return math.sqrt(2) * ch @ o

    def symplectic_eigenvalues(self, cov: np.ndarray) -> np.ndarray:
        """Williamson eigenvalues of cov w.r.t. Pi (all 1/2 for a pure state)."""
        w = np.linalg.eigvals(1j * np.linalg.inv(self.pi) @ cov)
        return np.sort(np.abs(w.real))[::2]

    # mode functions ----------------------------------------------------------
    def _u(self, s):
        return (np.asarray(s) - self.eps) / (1 - self.eps)

    def field_rows(self, s) -> np.ndarray:
        """F_n(s): z(s) = sum_n F_n(s) c_n with z = x / s."""
        s = np.atleast_1d(np.asarray(s, dtype=float))
        u = self._u(s)
        return math.sqrt(2) * np.sin(np.pi * np.outer(u, self.n)) / s[:, None]

    def deriv_rows(self, s) -> np.ndarray:
        """G_n(s): dz/ds = sum_n G_n(s) c_n."""
        s = np.atleast_1d(np.asarray(s, dtype=float))
        u = self._u(s)
        phi = math.sqrt(2) * np.sin(np.pi * np.outer(u, self.n))
        dphi = math.sqrt(2) * np.pi * self.n * np.cos(np.pi * np.outer(u, self.n)) / (1 - self.eps)
        return dphi / s[:, None] - phi / s[:, None] ** 2

    def quad(self, v: float, nodes: int):
        x, w = np.polynomial.legendre.leggauss(nodes)
        s = self.eps + (v - self.eps) * (x + 1) / 2
        return s, w * (v - self.eps) / 2

    def xi_matrix(self, v: float, nodes: int | None = None) -> np.ndarray:
        """A(v) with Xi_flat^{(one polarization)}(v) = (1/2) c^T A c, A = (1/2) int_eps^v s G G^T ds."""
        nodes = nodes or (4 * self.m + 64)
        s, w = self.quad(v, nodes)
        g = self.deriv_rows(s)
        return 0.5 * (g.T * (w * s)) @ g


# ---------------------------------------------------------------------------
# C. Continuum check of the truncated bracket (D.42 end conditions)
# ---------------------------------------------------------------------------


def sgn_kernel_pairing(f, g, nodes: int = 48) -> float:
    """int int f(u) g(u') sgn(u - u') du du' over [0, 1]^2 for scalar callables, split at the diagonal (u' = u t,
    Gauss-Legendre in (u, t)).  Independent of the int_0^u form used for the closed form."""
    x, w = np.polynomial.legendre.leggauss(nodes)
    t, wt = (x + 1) / 2, w / 2
    uu, tt = np.meshgrid(t, t, indexing="ij")
    ww = np.outer(wt, wt) * uu
    return float(np.sum(ww * (f(uu) * g(uu * tt) - g(uu) * f(uu * tt))))


def bracket_vs_continuum(m_values=(8, 16, 32, 64), kappa: float = 1.0) -> dict:
    """Mean-zero smearings f = cos(2 pi u), g = sin(2 pi u) + 0.3 sin(4 pi u): compare f^T Pi_M g
    (f_n = int f phi_n) with the continuum -(1/(2 kappa)) int du f(u) int_0^u g(u') du' (= +1/(8 pi kappa) here, Audit
    16's closed form at amplitude 0) and with Chandrasekaran's (A.36) kernel -(1/(4 kappa)) sgn(u - u') integrated
    directly."""
    uq, wq = np.polynomial.legendre.leggauss(400)
    uq = (uq + 1) / 2
    wq = wq / 2

    def f_of(u):
        return np.cos(2 * np.pi * u)

    def g_of(u):
        return np.sin(2 * np.pi * u) + 0.3 * np.sin(4 * np.pi * u)

    f, g = f_of(uq), g_of(uq)
    gint = (1 - np.cos(2 * np.pi * uq)) / (2 * np.pi) + 0.3 * (1 - np.cos(4 * np.pi * uq)) / (4 * np.pi)
    fint = np.sin(2 * np.pi * uq) / (2 * np.pi)
    exact = -float(np.sum(wq * f * gint) / (2 * kappa))
    exact_rev = -float(np.sum(wq * g * fint) / (2 * kappa))
    out = {"exact": exact, "exact_rev": exact_rev, "galerkin": [], "galerkin_rev": [],
           "a36_kernel": -sgn_kernel_pairing(f_of, g_of) / (4 * kappa),
           "a36_kernel_rev": -sgn_kernel_pairing(g_of, f_of) / (4 * kappa)}
    for m in m_values:
        mod = ChiralModel(m, kappa)
        phi = math.sqrt(2) * np.sin(np.pi * np.outer(uq, mod.n))
        fc = (phi.T * wq) @ f
        gc = (phi.T * wq) @ g
        out["galerkin"].append(float(fc @ mod.pi @ gc))
        out["galerkin_rev"].append(float(gc @ mod.pi @ fc))
    return out


# ---------------------------------------------------------------------------
# D. Exact Gaussian observables vs cutoff M (no Fock truncation)
# ---------------------------------------------------------------------------


def gaussian_xi_expectations(m_modes: int, s_area: float, v: float = 0.9, eps: float = 0.1, j: int = 2,
                             nodes: int | None = None, vacuum: str = "L2") -> dict:
    """Vacuum expectations of the Weyl-ordered Xi(v): flat (both polarizations) and curved (e^{2 z1} factor),
    using <e^{2 z}> = e^{2 <z^2>} for a centred Gaussian and independence of the two polarizations under Omega_0."""
    mod = ChiralModel(m_modes, kappa_from_area(s_area, j), eps, vacuum)
    nodes = nodes or (4 * m_modes + 64)
    s, w = mod.quad(v, nodes)
    fr, gr = mod.field_rows(s), mod.deriv_rows(s)
    sig2 = np.einsum("ij,jk,ik->i", fr, mod.cov, fr)
    tau = np.einsum("ij,jk,ik->i", gr, mod.cov, gr)
    flat = 0.25 * np.sum(w * s * 2 * tau)
    curved = 0.25 * np.sum(w * s * (tau + np.exp(2 * sig2) * tau))
    return {"flat": float(flat), "curved": float(curved), "max_sigma2": float(sig2.max()),
            "sigma2_mid": float(np.interp(0.5 * (eps + v), s, sig2))}


def with_quadrature_error(func, **kw) -> dict:
    """Evaluate at nodes N and 2N; error bar = |difference|."""
    m = kw["m_modes"]
    n1 = 4 * m + 64
    a = func(nodes=n1, **kw)
    b = func(nodes=2 * n1, **kw)
    return {k: (b[k], abs(b[k] - a[k])) for k in ("flat", "curved")}


def loglog_slope(xs, ys) -> tuple[float, float]:
    """Least-squares slope of log y vs log x with its standard error."""
    lx, ly = np.log(np.asarray(xs, float)), np.log(np.asarray(ys, float))
    a = np.vstack([lx, np.ones_like(lx)]).T
    coef, res, *_ = np.linalg.lstsq(a, ly, rcond=None)
    dof = max(len(xs) - 2, 1)
    resid = ly - a @ coef
    s2 = float(resid @ resid) / dof
    cov = s2 * np.linalg.inv(a.T @ a)
    return float(coef[0]), float(math.sqrt(max(cov[0, 0], 0.0)))


def williamson_frequencies(mod: ChiralModel, amat: np.ndarray) -> np.ndarray:
    """Symplectic eigenvalues omega_j of the quadratic form (1/2) c^T A c w.r.t. Pi (A >= 0)."""
    ev = np.linalg.eigvals(1j * mod.pi @ amat)
    return np.sort(np.abs(ev.real))[::2]


def normal_ordering_spectrum(m_modes: int, kappa: float, v: float = 0.9, eps: float = 0.1) -> dict:
    """Weyl-ordered Xi_flat (one polarization) has lambda_min = (1/2) sum omega_j >= 0; the vacuum-normal-ordered
    :Xi: = Xi - <Xi> has lambda_min = (1/2) sum omega_j - (1/2) tr(A C) <= 0."""
    mod = ChiralModel(m_modes, kappa, eps)
    amat = mod.xi_matrix(v)
    om = williamson_frequencies(mod, amat)
    weyl_min = 0.5 * float(om.sum())
    vac = 0.5 * float(np.trace(amat @ mod.cov))
    return {"weyl_lambda_min": weyl_min, "vacuum_expectation": vac, "normal_lambda_min": weyl_min - vac,
            "omega_max": float(om.max())}


# ---------------------------------------------------------------------------
# E. Orderings of the exponential and exact Gaussian form-domain test (Riccati)
# ---------------------------------------------------------------------------


def weyl_symbol_of_exp_threshold(m_modes: int, kappa: float, v: float = 0.9, eps: float = 0.1) -> dict:
    """e^{Q(x)} always exists (positive, unbounded).  The Weyl quantization Q(e^{x}) of the classical integrand
    factorizes over Williamson modes into Q(e^{(w/2)(q^2+p^2)}) = cosh(atanh(w/2)) e^{2 atanh(w/2) h}, which
    exists only if every w_j < 2."""
    mod = ChiralModel(m_modes, kappa, eps)
    om = williamson_frequencies(mod, mod.xi_matrix(v))
    return {"omega_max": float(om.max()), "weyl_exp_defined": bool(om.max() < 2.0)}


def weyl_symbol_fock(beta: float, q0: float, k: int = 400) -> float:
    """Weyl symbol of e^{-beta h} (h = N + 1/2) at (q0, 0) from Fock space: symbol(z) = 2 Tr[A D(z) (-1)^N D(z)^dag]."""
    a = _ladder(k)
    p = (a - a.T) / (1j * math.sqrt(2))
    disp = _expmh_general(-1j * q0 * p)  # D(q0) = exp(-i q0 p) translates q by q0
    par = np.diag((-1.0) ** np.arange(k))
    op = np.diag(np.exp(-beta * (np.arange(k) + 0.5)))
    return float((2 * np.trace(op @ disp @ par @ disp.conj().T)).real)


def mehler_weyl_symbol(beta: float, q0: float) -> float:
    """sech(beta/2) exp(-tanh(beta/2) q0^2): continuing beta = -2 atanh(c) gives symbol e^{c q^2} for |c| < 1 only."""
    return math.exp(-math.tanh(beta / 2) * q0**2) / math.cosh(beta / 2)


def _expmh_general(x: np.ndarray) -> np.ndarray:
    """exp of an anti-Hermitian matrix via eigh of the Hermitian matrix i x."""
    w, u = np.linalg.eigh(0.5 * (1j * x + (1j * x).conj().T))
    return (u * np.exp(-1j * w)) @ u.conj().T


def _expm(mat: np.ndarray) -> np.ndarray:
    """Matrix exponential by scaling and squaring with a degree-20 Taylor polynomial (numpy only)."""
    norm = np.linalg.norm(mat, 1)
    k = max(0, int(math.ceil(math.log2(norm))) + 1) if norm > 0.5 else 0
    a = mat / (2**k)
    out = np.eye(mat.shape[0], dtype=complex)
    term = np.eye(mat.shape[0], dtype=complex)
    for i in range(1, 21):
        term = term @ a / i
        out = out + term
    for _ in range(k):
        out = out @ out
    return out


def riccati_form_domain(a_canon: np.ndarray, z0: np.ndarray, t_final: float = 0.5, steps: int = 200) -> dict:
    """Exact test whether exp(t H) psi_0 stays normalizable for 0 <= t <= t_final, H = (1/2) xi^T A xi Weyl-ordered
    and psi_0 ~ exp(-(1/2) q^T Z0 q).  Z(t) = Q P^{-1} with d/dt [P; Q] = [[i B^T, -A_pp], [-A_qq, -i B]] [P; Q],
    B = A_qp.  Normalizable iff Re Z(t) > 0 (P invertible) along the path.  t_final = 1/2 tests psi_0 in the
    form domain of e^{H}."""
    n = a_canon.shape[0] // 2
    aqq, aqp, app = a_canon[:n, :n], a_canon[:n, n:], a_canon[n:, n:]
    gen = np.block([[1j * aqp.T, -app], [-aqq, -1j * aqp]])
    min_eig = float("inf")
    ok = True
    for t in np.linspace(0.0, t_final, steps + 1)[1:]:
        evo = _expm(t * gen)
        pq = evo @ np.vstack([np.eye(n), z0])
        pm, qm = pq[:n], pq[n:]
        if np.linalg.cond(pm) > 1e12:
            ok = False
            min_eig = -float("inf")
            break
        z = qm @ np.linalg.inv(pm)
        zr = 0.5 * ((z + z.T) / 2 + np.conj((z + z.T) / 2)).real
        e = float(np.linalg.eigvalsh(zr).min())
        min_eig = min(min_eig, e)
        if e <= 0:
            ok = False
            break
    return {"normalizable": ok, "min_re_z_eig": min_eig}


def vacuum_in_form_domain(m_modes: int, kappa: float, v: float, eps: float = 0.1, vacuum: str = "L2") -> dict:
    """Is the chosen Gaussian vacuum in the form domain of e^{Xi_flat(v)} (one polarization) at cutoff M?"""
    mod = ChiralModel(m_modes, kappa, eps, vacuum)
    s = mod.s_frame
    a_can = s.T @ mod.xi_matrix(v) @ s
    a_can = 0.5 * (a_can + a_can.T)
    res = riccati_form_domain(a_can, np.eye(m_modes // 2))
    res["omega_max"] = float(williamson_frequencies(mod, mod.xi_matrix(v)).max())
    return res


def single_mode_domain_closed_form(w: float, r: float) -> bool:
    """1-mode check: e^{(w/2)(q^2+p^2)/2} psi_r normalizable iff w/2 < atanh(e^{-2|r|}) (psi_r squeezed by r)."""
    return w / 2 < math.atanh(math.exp(-2 * abs(r)))


def relative_squeezing(m_modes: int, kappa: float = 1.0) -> dict:
    """Shale diagnostic between the L2 and H1 vacua: sum_j sinh^2 r_j = (tr Gamma - M)/4 with
    Gamma = S_H^{-1} (2 C_L) S_H^{-T}; and the overlap |<L2|H1>|^2 = prod 1/cosh r_j."""
    mod = ChiralModel(m_modes, kappa, vacuum="L2")
    c_l = mod.cov
    c_h = mod.vacuum_covariance("H1")
    s_h = mod.darboux_frame(c_h)
    s_hi = np.linalg.inv(s_h)
    gam = s_hi @ (2 * c_l) @ s_hi.T
    ev = np.linalg.eigvalsh(0.5 * (gam + gam.T))
    rj = 0.5 * np.log(np.clip(ev, 1e-300, None))
    rj = np.sort(np.abs(rj))[::2]
    return {"sum_sinh2": float((np.trace(gam) - m_modes) / 4), "log_overlap_sq": float(-np.sum(np.log(np.cosh(rj))))}


# ---------------------------------------------------------------------------
# F. Fock-truncated clock: lambda_min(u_*(Xi_*)) diagnostics (flat vs curved, anchored on Audit 02 pairs)
# ---------------------------------------------------------------------------


def _ladder(k: int) -> np.ndarray:
    return np.diag(np.sqrt(np.arange(1, k)), 1)


def fock_qp(k: int) -> tuple[np.ndarray, np.ndarray]:
    a = _ladder(k)
    return (a + a.T) / math.sqrt(2), (a - a.T) / (1j * math.sqrt(2))


def compressed_quadratic(a2: np.ndarray, k: int) -> np.ndarray:
    """P (1/2) xi^T A xi P for one oscillator (xi = (q, p)) built in K+2 levels then compressed (exact)."""
    q, p = fock_qp(k + 2)
    ops = [q, p]
    h = sum(0.5 * a2[i, j] * 0.5 * (ops[i] @ ops[j] + ops[j] @ ops[i]) for i in range(2) for j in range(2))
    return h[:k, :k]


def _expmh(h: np.ndarray, cap: float | None = None) -> np.ndarray:
    w, u = np.linalg.eigh(0.5 * (h + h.conj().T))
    if cap is not None:
        w = np.minimum(w, cap)
    return (u * np.exp(w)) @ u.conj().T


def squeezed_pair_lambda_min(w: float, r: float, k: int, xi_star: float) -> float:
    """Audit 02 anchor: U = e^{min(H1, Xi*)} + e^{min(H2, Xi*)}, H_{1,2} = (w/2)(e^{+-2r} q^2 + e^{-+2r} p^2)."""
    h1 = compressed_quadratic(np.diag([w * math.exp(2 * r), w * math.exp(-2 * r)]), k)
    h2 = compressed_quadratic(np.diag([w * math.exp(-2 * r), w * math.exp(2 * r)]), k)
    u = _expmh(h1, xi_star) + _expmh(h2, xi_star)
    return float(np.linalg.eigvalsh(0.5 * (u + u.conj().T)).min())


def pairwise_hardy_max(kappa: float, eps: float = 0.1, v_nodes: int = 12) -> dict:
    """M = 2 (one canonical pair per polarization): each Xi_flat(v) is a 1-mode positive quadratic with Williamson
    frequency w(v); for every pair (v1, v2) compute the relative squeezing r and Audit 02's Hardy number
    F = e^{4r} tanh(w1/2) tanh(w2/2) (collapse of Dom(e^{H1/2}) cap Dom(e^{H2/2}) iff F >= 1, imported theorem)."""
    mod = ChiralModel(2, kappa, eps)
    s = mod.s_frame
    x, _ = np.polynomial.legendre.leggauss(v_nodes)
    vs = eps + (1 - eps) * (x + 1) / 2
    forms = []
    for vv in vs:
        a = s.T @ mod.xi_matrix(vv) @ s
        a = 0.5 * (a + a.T)
        w = math.sqrt(max(np.linalg.det(a), 0.0))  # 1-mode symplectic eigenvalue
        forms.append((w, a / w))  # a = w * (unit-determinant positive form)
    best = 0.0
    for i in range(len(forms)):
        for jj in range(i + 1, len(forms)):
            w1, g1 = forms[i]
            w2, g2 = forms[jj]
            # relative squeezing between unit-determinant forms: cosh(2 r_rel) = tr(g1^{-1} g2)/2; in Audit 02's
            # symmetric normal form g = diag(e^{+-2r}, e^{-+2r}) one has r_rel = 2r, so F = e^{2 r_rel} tanh tanh
            ch = 0.5 * float(np.trace(np.linalg.inv(g1) @ g2))
            r_rel = 0.5 * math.acosh(max(ch, 1.0))
            best = max(best, math.exp(2 * r_rel) * math.tanh(w1 / 2) * math.tanh(w2 / 2))
    return {"max_hardy_number": best, "w_range": (min(f[0] for f in forms), max(f[0] for f in forms))}


def clock_lambda_min(kappa: float, k: int, xi_star: float, curved: bool, eps: float = 0.1, v_nodes: int = 8,
                     s_nodes: int = 16, exp_mode: str = "compress", k_pad: int = 40) -> float:
    """Fock-truncated lambda_min of u_*(Xi_*) proportional to sum_v w_v e^{min(Xi(v), Xi_*)} for the M = 2 model
    (one oscillator per polarization, K levels each, dim K^2).  Curved adds e^{2 z1(s)} to the z^2 term:
    exp_mode 'compress' uses P e^{2 q_hat} P (built in K + k_pad levels), 'truncate' uses e^{2 P q P}; controls:
    'identity' (e^{2 z1} -> 1) and 'cnumber' (e^{2 z1} -> e^{2 <z1^2>})."""
    mod = ChiralModel(2, kappa, eps)
    sfr = mod.s_frame
    eye = np.eye(k)
    xv, wv = np.polynomial.legendre.leggauss(v_nodes)
    vs = eps + (1 - eps) * (xv + 1) / 2
    wv = wv * (1 - eps) / 2
    kb = k + k_pad
    qb, pb = fock_qp(kb)
    u_op = np.zeros((k * k, k * k), dtype=complex)
    for vv, ww in zip(vs, wv):
        a1 = sfr.T @ mod.xi_matrix(vv) @ sfr
        a1 = 0.5 * (a1 + a1.T)
        xi1 = np.kron(compressed_quadratic(a1, k), eye)
        if not curved:
            xi2 = np.kron(eye, compressed_quadratic(a1, k))
        else:
            ss, ws = mod.quad(vv, s_nodes)
            f_c = mod.field_rows(ss) @ sfr  # z(s) = f_c . xi
            g_c = mod.deriv_rows(ss) @ sfr
            xi2 = np.zeros_like(xi1)
            for idx in range(len(ss)):
                fz = f_c[idx]
                gz = g_c[idx]
                if exp_mode == "compress":
                    zb = fz[0] * qb + fz[1] * pb
                    ez = _expmh(2 * zb)[:k, :k]
                elif exp_mode == "truncate":
                    qk, pk = fock_qp(k)
                    ez = _expmh(2 * (fz[0] * qk + fz[1] * pk))
                elif exp_mode == "identity":  # control: curved code path with e^{2 z1} -> 1
                    ez = np.eye(k)
                elif exp_mode == "cnumber":  # control: e^{2 z1} -> its vacuum mean e^{2 <z1^2>} (no operator content)
                    ez = math.exp(float(fz @ fz)) * np.eye(k)  # <z^2> = |f|^2 / 2 in the Fock frame
                else:
                    raise ValueError(exp_mode)
                d2 = compressed_quadratic(2 * np.outer(gz, gz), k)  # (dz)^2 = (1/2) xi^T (2 g g^T) xi
                xi2 += 0.25 * ws[idx] * ss[idx] * np.kron(ez, d2)
        xi_tot = xi1 + xi2
        u_op += ww * _expmh(xi_tot, xi_star)
    return float(np.linalg.eigvalsh(0.5 * (u_op + u_op.conj().T)).min())


def multimode_quadratic(a_canon: np.ndarray, k: int) -> np.ndarray:
    """Weyl-ordered (1/2) xi^T A xi on n oscillators, each truncated to K levels: built from per-mode (q, p) in
    K + 2 levels, then compressed onto the product of the first K levels (exact compression of a quadratic)."""
    n = a_canon.shape[0] // 2
    kb = k + 2
    q, p = fock_qp(kb)
    eye = np.eye(kb)

    def embed(op, i):
        out = np.array([[1.0]])
        for jdx in range(n):
            out = np.kron(out, op if jdx == i else eye)
        return out

    ops = [embed(q, i) for i in range(n)] + [embed(p, i) for i in range(n)]
    h = np.zeros_like(ops[0], dtype=complex)
    for i in range(2 * n):
        for jj in range(2 * n):
            if a_canon[i, jj] != 0:
                h += 0.5 * a_canon[i, jj] * 0.5 * (ops[i] @ ops[jj] + ops[jj] @ ops[i])
    idx = np.array([0])
    for _ in range(n):
        idx = (idx[:, None] * kb + np.arange(k)[None, :]).ravel()
    return h[np.ix_(idx, idx)]


def flat_multimode_lambda_min(kappa: float, m_modes: int, k: int, xi_star: float, eps: float = 0.1,
                              v_nodes: int = 8) -> float:
    """Single-polarization flat clock with M modes (M/2 oscillators, K levels each): lambda_min of
    sum_v w_v e^{min(Xi(v), Xi_*)}."""
    mod = ChiralModel(m_modes, kappa, eps)
    sfr = mod.s_frame
    xv, wv = np.polynomial.legendre.leggauss(v_nodes)
    vs = eps + (1 - eps) * (xv + 1) / 2
    wv = wv * (1 - eps) / 2
    u_op = None
    for vv, ww in zip(vs, wv):
        a = sfr.T @ mod.xi_matrix(vv) @ sfr
        h = multimode_quadratic(0.5 * (a + a.T), k)
        term = ww * _expmh(h, xi_star)
        u_op = term if u_op is None else u_op + term
    return float(np.linalg.eigvalsh(0.5 * (u_op + u_op.conj().T)).min())


# ---------------------------------------------------------------------------
# G. Dropped nonlinearity: first-order field-dependent bracket {z1(s), z2(s')}
# ---------------------------------------------------------------------------


def cross_bracket_ratio(m_modes: int, s_area: float, s1: float = 0.45, s2: float = 0.7, eps: float = 0.1,
                        j: int = 2, nodes: int | None = None) -> dict:
    """Exact Omega = Omega_0 + Omega_1(c) + O(c^2).  From alpha = kappa int v^2 g_ab zdot^a dz^b dv (matching
    Omega_0 = d alpha|_{z=0} = kappa int v^2 dzdot ^ dz dv, i.e. 2 kappa times the unnormalized (1/2) Eq. (3.42c)
    integrand) with g_22 = e^{2 z1} ~ 1 + 2 z1, d alpha contains 2 kappa int v^2 (z1 dzdot2 ^ dz2 + zdot2 dz1 ^ dz2) dv.
    To first order Pi(c) = Pi_0 - Pi_0 Omega_1(c) Pi_0 (from Pi = +Omega^{-1}), so {z1(s1), z2(s2)} is linear in
    the fields.  Return its exact vacuum standard deviation relative to |{z1(s1), z1(s2)}|_0 (both carry two factors
    of Pi, or an absolute value, so the ratio is invariant under Pi -> -Pi; the signed functional is "lvec")."""
    kappa = kappa_from_area(s_area, j)
    mod = ChiralModel(m_modes, kappa, eps)
    m = m_modes
    nodes = nodes or (4 * m + 64)
    x, w = np.polynomial.legendre.leggauss(nodes)
    uu = (x + 1) / 2
    wu = w / 2
    vv = eps + (1 - eps) * uu
    phi = math.sqrt(2) * np.sin(np.pi * np.outer(uu, mod.n))  # x-basis in u
    zrow = phi / vv[:, None]  # z = x/v
    dzrow = (math.sqrt(2) * np.pi * mod.n * np.cos(np.pi * np.outer(uu, mod.n)) / (1 - eps)) / vv[:, None] - phi / vv[:, None] ** 2
    dv = (1 - eps) * wu
    f1 = mod.field_rows(np.array([s1]))[0]
    f2 = mod.field_rows(np.array([s2]))[0]
    # first-order cross bracket -(Pi0 Om1 Pi0)^{12} (Pi = +Omega^{-1} => delta Pi = -Pi0 Om1 Pi0), linear in c2:
    # value = sum_k c2_k L_k with L_k = -f1^T Pi X^{(k)} Pi f2, X^{(k)} = 2 kappa int v^2 dzrow_k zrow zrow^T dv
    left = zrow @ (mod.pi.T @ f1)
    right = zrow @ (mod.pi @ f2)
    lvec = -2 * kappa * dzrow.T @ (dv * vv**2 * left * right)
    std_cross = float(math.sqrt(max(lvec @ mod.cov @ lvec, 0.0)))
    base = abs(float(f1 @ mod.pi @ f2))
    return {"std_cross_bracket": std_cross, "flat_bracket_z1z1": base, "ratio": std_cross / base, "lvec": lvec}


def cross_bracket_first_order_fd(m_modes: int, s_area: float, c2: np.ndarray, s1: float = 0.45, s2: float = 0.7,
                                 eps: float = 0.1, j: int = 2, h: float = 1e-6, nodes: int | None = None) -> float:
    """Signed check of cross_bracket_ratio's lvec by exact inversion: with c1 = 0 only the cross block
    Omega_1^{12}(c2) = 2 kappa int v^2 zdot2 F F^T dv is first order, so the central difference in t of
    f1^T [poisson_from_omega([[Omega_0, t O12], [-t O12^T, Omega_0]])]^{12} f2 must equal lvec . c2."""
    kappa = kappa_from_area(s_area, j)
    mod = ChiralModel(m_modes, kappa, eps)
    m = m_modes
    s, w = mod.quad(1.0, nodes or (4 * m + 64))
    fr = mod.field_rows(s)
    o12 = 2 * kappa * (fr.T * (w * s**2 * (mod.deriv_rows(s) @ c2))) @ fr
    f1 = mod.field_rows(np.array([s1]))[0]
    f2 = mod.field_rows(np.array([s2]))[0]

    def cross(t):
        om = np.block([[mod.omega0, t * o12], [-t * o12.T, mod.omega0]])
        return float(f1 @ poisson_from_omega(om)[:m, m:] @ f2)

    return (cross(h) - cross(-h)) / (2 * h)
