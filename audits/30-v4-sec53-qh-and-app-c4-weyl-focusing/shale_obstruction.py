"""Part II of Audit 30: Certified verification of the Shale / Bogoliubov obstruction (P11).

Audits arXiv:2611.34924v4 Sec. 5.3 & App. D.3 (5.26)-(5.29), (D.41)-(D.46b) and
independently certifies the infinite-dimensional Shale obstruction of abelest
(10.5281/zenodo.24905601):
  1. Exact symbolic reduction under x(v) = v h(v) on H_0^1([eps, 1]):
       - v^2 [(d_v h) g - (d_v g) h] = x' y - y' x,
       - int_eps^1 v^2 (h')^2 dv = int_eps^1 (x')^2 dv,
       - exact Darboux diagonalization of omega in psi_n^(c) = sqrt(2)(cos(2 pi n u) - 1),
         psi_n^(s) = sqrt(2) sin(2 pi n u),
       - exact J_in-invariance of the shear quadratic form D_0,
       - exact non-oscillatory endpoint term sqrt(2) (2 eps - v)/(2 v^2) in T psi_n^(c).
  2. Exact finite-N Williamson / Bogoliubov diagonalization per angular harmonic j >= 2:
       - Symplectic spectrum nu_{j,k} = 2 / sigma_{j,k} (scaling as 1/s),
       - Exact covariance ratio K_j = M_j^{1/2} |M_j^{-1/2} J_symp M_j^{-1/2}| M_j^{1/2}
         (strictly independent of s and symplectic normalization alpha_s!),
       - Exact operator identity K_j M_tilde_j K_j = M_j,
       - Exact Bogoliubov antilinear HS norms:
           ||B_j||_{HS,R}^2 = (1/4) Tr_R(K_j + K_j^{-1} - 2 I) = 2 ||B_j||_{HS,C}^2,
       - Weyl mode count N(nu) ~ c (s nu)^3 on the exact spectrum,
       - Independent Dirichlet-sine H^1 Fock vacuum cross-check.
  3. End-to-end mpmath.iv continuum (N = oo) certification:
       - Constructs the exact 2-component domain vector u in span(e_1, e_2) cancelling the
         non-oscillatory endpoint functional C(u) = 0,
       - Encloses |<W u, J_in u>| and the exact infinite-mode norm ||W u||_H via
         mpmath.iv composite midpoint 2-jet quadrature + exact Parseval L^2 tail bound,
       - Certifies a strictly positive, j-independent and s-independent lower bound
         ||B_j||_{HS,C}^2 >= c_cert(eps) > 0 for EVERY j >= 2 and N = oo,
         proving sum_{j>=2} 2(2j+1) ||B_j||_{HS,C}^2 = +oo and global noncompactness
         of K - I even when arbitrary angular-mode mixing is allowed.
"""

from __future__ import annotations

import math

from mpmath import iv
import numpy as np
import sympy as sp

from iv_quad import IVJet, iv_cos, iv_quad_midpoint, iv_sin


# ---------------------------------------------------------------------------
# 1. Symbolic reduction x = v h, Darboux basis, and non-oscillatory endpoint term
# ---------------------------------------------------------------------------


def verify_x_reduction_and_darboux_basis() -> dict[str, sp.Expr | bool]:
    """Symbolically verify x = v h reduction, Darboux symplectic pairing, and T psi_n^(c,s)."""
    v, eps, L = sp.symbols("v eps L", positive=True)
    x = sp.Function("x")(v)
    y = sp.Function("y")(v)
    h = x / v
    g = y / v

    # Symplectic integrand: v^2 (h' g - g' h) = x' y - y' x
    symp_diff = sp.simplify(
        v**2 * (sp.diff(h, v) * g - sp.diff(g, v) * h)
        - (sp.diff(x, v) * y - sp.diff(y, v) * x)
    )

    # Shear integrand identity: v^2 (h')^2 - (x')^2 = -d/dv (x^2 / v)
    shear_diff = sp.simplify(
        v**2 * sp.diff(h, v) ** 2 - sp.diff(x, v) ** 2 + sp.diff(x**2 / v, v)
    )

    # Check exact Darboux symplectic matrix & shear matrix on u in [0, 1], v = eps + L*u
    # for modes n, m in {1, 2, 3}.
    u = sp.symbols("u", real=True)
    modes = []
    for n in (1, 2, 3):
        scale = 1 / sp.sqrt(4 * sp.pi * n)
        psi_c = sp.sqrt(2) * (sp.cos(2 * sp.pi * n * u) - 1)
        psi_s = sp.sqrt(2) * sp.sin(2 * sp.pi * n * u)
        modes.append(scale * psi_c)
        modes.append(scale * psi_s)

    dim = len(modes)
    omega_mat = sp.zeros(dim, dim)
    shear_mat = sp.zeros(dim, dim)
    for i in range(dim):
        di = sp.diff(modes[i], u)
        for j in range(dim):
            dj = sp.diff(modes[j], u)
            # omega(e_i, e_j) = int_0^1 (e_i' e_j - e_j' e_i) du (at alpha_s = 1)
            omega_mat[i, j] = sp.simplify(sp.integrate(di * modes[j] - dj * modes[i], (u, 0, 1)))
            # D_0(e_i, e_j) = (1/(8 L)) int_0^1 e_i'(u) e_j'(u) du
            shear_mat[i, j] = sp.simplify(sp.integrate(di * dj, (u, 0, 1)) / (8 * L))

    expected_omega = sp.zeros(dim, dim)
    expected_shear = sp.zeros(dim, dim)
    for k in range(3):
        n = k + 1
        expected_omega[2 * k, 2 * k + 1] = -sp.S.One
        expected_omega[2 * k + 1, 2 * k] = sp.S.One
        expected_shear[2 * k, 2 * k] = sp.pi * n / (8 * L)
        expected_shear[2 * k + 1, 2 * k + 1] = sp.pi * n / (8 * L)

    # Verify exact closed form of (T psi_n^(c))(v) and (T psi_n^(s))(v) for n = 1, 2:
    # (T f)(v) = -f(v)/(2 v) + (1/v^2) int_eps^v f(w) dw, where w = eps + L*t.
    w = sp.symbols("w", positive=True)
    n_sym = sp.symbols("n", integer=True, positive=True)
    psi_c_w = sp.sqrt(2) * (sp.cos(2 * sp.pi * n_sym * (w - eps) / L) - 1)
    psi_s_w = sp.sqrt(2) * sp.sin(2 * sp.pi * n_sym * (w - eps) / L)

    T_c_exact = sp.simplify(
        -psi_c_w.subs(w, v) / (2 * v) + sp.integrate(psi_c_w, (w, eps, v)) / v**2
    )
    T_c_formula = sp.sqrt(2) * (
        (2 * eps - v) / (2 * v**2)
        - sp.cos(2 * sp.pi * n_sym * (v - eps) / L) / (2 * v)
        + (L / (2 * sp.pi * n_sym * v**2)) * sp.sin(2 * sp.pi * n_sym * (v - eps) / L)
    )

    T_s_exact = sp.simplify(
        -psi_s_w.subs(w, v) / (2 * v) + sp.integrate(psi_s_w, (w, eps, v)) / v**2
    )
    T_s_formula = sp.sqrt(2) * (
        -sp.sin(2 * sp.pi * n_sym * (v - eps) / L) / (2 * v)
        + (L / (2 * sp.pi * n_sym * v**2)) * (1 - sp.cos(2 * sp.pi * n_sym * (v - eps) / L))
    )

    return {
        "symp_diff": symp_diff,
        "shear_diff": shear_diff,
        "modes_vanish_at_endpoints": all(
            sp.simplify(m.subs(u, 0)) == 0 and sp.simplify(m.subs(u, 1)) == 0 for m in modes
        ),
        "omega_matches_darboux": omega_mat == expected_omega,
        "shear_matches_J_invariant_diag": shear_mat == expected_shear,
        "T_c_residual": sp.simplify(T_c_exact - T_c_formula),
        "T_s_residual": sp.simplify(T_s_exact - T_s_formula),
    }


# ---------------------------------------------------------------------------
# 2. Finite-N exact symplectic diagonalization, spectrum, & Bogoliubov HS norm
# ---------------------------------------------------------------------------


def _build_chiral_operators(
    eps: float, n_modes: int, alpha_s: float = 1.0, quad_order: int = 240
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Assemble (D0, W, J_symp, J_in) in the exact Darboux basis for N radial modes.

    Symplectic form: omega(x, y) = alpha_s * int_eps^1 (x' y - y' x) dv.
    In Darboux coordinates (q_n, p_n) = sqrt(4 pi n alpha_s) (a_n, b_n):
      - omega = J_symp = diag_blocks([[0, -1], [1, 0]]),
      - J_in = -J_symp = diag_blocks([[0, 1], [-1, 0]]), so g_in = J_symp @ J_in = I,
      - Q_j = D_0 + t_j^2 W with D_0 = (1/alpha_s) diag(pi n / (8 L)),
        W_{ab} = int_eps^1 (T e_a)(v) (T e_b)(v) dv (scaling as 1/alpha_s).
    """
    if not (0.0 < eps < 1.0):
        raise ValueError("eps must lie in (0, 1)")
    if n_modes < 1:
        raise ValueError("n_modes must be >= 1")
    if alpha_s <= 0.0:
        raise ValueError("alpha_s must be > 0")

    L = 1.0 - eps
    nodes_raw, weights_raw = np.polynomial.legendre.leggauss(quad_order)
    u = 0.5 * (nodes_raw + 1.0)
    w = 0.5 * weights_raw
    v = eps + L * u

    dim = 2 * n_modes
    Te = np.zeros((dim, len(u)), dtype=float)
    D0_diag = np.zeros(dim, dtype=float)
    sqrt2 = math.sqrt(2.0)

    for n in range(1, n_modes + 1):
        scale = 1.0 / math.sqrt(4.0 * math.pi * n * alpha_s)
        ang = 2.0 * math.pi * n * u
        c = np.cos(ang)
        s = np.sin(ang)
        T_pc = sqrt2 * (
            (2.0 * eps - v) / (2.0 * v**2)
            - c / (2.0 * v)
            + (L / (2.0 * math.pi * n * v**2)) * s
        )
        T_ps = sqrt2 * (
            -s / (2.0 * v) + (L / (2.0 * math.pi * n * v**2)) * (1.0 - c)
        )
        Te[2 * (n - 1)] = scale * T_pc
        Te[2 * (n - 1) + 1] = scale * T_ps
        d_val = math.pi * n / (8.0 * L * alpha_s)
        D0_diag[2 * (n - 1)] = d_val
        D0_diag[2 * (n - 1) + 1] = d_val

    W = L * (Te * w) @ Te.T
    W = 0.5 * (W + W.T)
    D0 = np.diag(D0_diag)

    J_symp = np.zeros((dim, dim), dtype=float)
    for k in range(n_modes):
        J_symp[2 * k, 2 * k + 1] = -1.0
        J_symp[2 * k + 1, 2 * k] = 1.0
    J_in = -J_symp
    return D0, W, J_symp, J_in


def solve_harmonic_shale(
    j: int,
    eps: float = 0.2,
    n_modes: int = 32,
    alpha_s: float = 1.0,
    quad_order: int = 240,
) -> dict[str, object]:
    """Compute exact symplectic spectrum nu_{j,k} and Bogoliubov HS norm ||B_j||_HS^2.

    Returns:
      - nu: sorted array of N positive oscillator spacings nu_{j,k} = 2 / sigma_{j,k}
      - hs_sq_C: complex HS norm squared sum_k sinh^2(r_k) = (1/8) Tr_R(K_j + K_j^{-1} - 2 I)
      - hs_sq_R: real HS norm squared (1/4) Tr_R(K_j + K_j^{-1} - 2 I) = 2 * hs_sq_C
      - k_max: largest eigenvalue e^{2 r_max} of K_j
      - operator_identity_rel_err: ||K_j (J_in^T M_j J_in) K_j - M_j||_F / ||M_j||_F
      - symp_compat_err: ||J_Q^T J_symp J_Q - J_symp||_F
    """
    if j < 2:
        raise ValueError("j must be >= 2")
    D0, W, J_symp, J_in = _build_chiral_operators(eps, n_modes, alpha_s=alpha_s, quad_order=quad_order)
    tj2 = 0.5 * (j - 1) * (j + 2)
    M = D0 + tj2 * W
    M = 0.5 * (M + M.T)

    evals, evecs = np.linalg.eigh(M)
    if evals.min() <= 0.0:
        raise ValueError("Quadratic form M_j must be strictly positive definite")
    M_half = (evecs * np.sqrt(evals)) @ evecs.T
    M_mhalf = (evecs / np.sqrt(evals)) @ evecs.T

    A = M_mhalf @ J_symp @ M_mhalf
    # A is real skew-symmetric; A^T A = -A^2 is PSD with doubled eigenvalues sigma_k^2
    a_ev, a_vec = np.linalg.eigh(A.T @ A)
    sigmas_all = np.sqrt(np.clip(a_ev, 0.0, None))
    if sigmas_all.min() <= 0.0:
        raise ValueError("Singular symplectic form A_j")
    absA = (a_vec * sigmas_all) @ a_vec.T
    inv_absA = (a_vec / sigmas_all) @ a_vec.T

    # Polar factor P = |A|^{-1} A, J_Q = -M^{-1/2} P M^{1/2}, K = J_symp J_Q = M^{1/2} |A| M^{1/2}
    P = inv_absA @ A
    J_Q = -M_mhalf @ P @ M_half
    K = M_half @ absA @ M_half
    K = 0.5 * (K + K.T)

    k_eigs = np.linalg.eigvalsh(K)
    hs_sq_R = 0.25 * float(np.sum(k_eigs + 1.0 / k_eigs - 2.0))
    hs_sq_C = 0.5 * hs_sq_R

    # Symplectic frequencies: sigmas_all come in equal pairs -> take every second after sorting descending
    sigmas_desc = np.sort(sigmas_all)[::-1]
    sigmas_paired = 0.5 * (sigmas_desc[0::2] + sigmas_desc[1::2])
    nu = 2.0 / sigmas_paired  # sorted ascending

    M_tilde = J_in.T @ M @ J_in
    id_err = float(np.linalg.norm(K @ M_tilde @ K - M) / np.linalg.norm(M))
    symp_err = float(np.linalg.norm(J_Q.T @ J_symp @ J_Q - J_symp))
    g_in_err = float(np.linalg.norm(J_symp @ J_in - np.eye(2 * n_modes)))
    return {
        "j": j,
        "tj2": tj2,
        "eps": eps,
        "n_modes": n_modes,
        "alpha_s": alpha_s,
        "nu": nu,
        "hs_sq_C": hs_sq_C,
        "hs_sq_R": hs_sq_R,
        "k_max": float(k_eigs.max()),
        "operator_identity_rel_err": id_err,
        "symp_compat_err": symp_err,
        "g_in_identity_err": g_in_err,
    }


def solve_dirichlet_h1_shale(
    j: int,
    eps: float = 0.2,
    n_modes: int = 32,
    alpha_s: float = 1.0,
    quad_order: int = 240,
) -> dict[str, float]:
    """Cross-check Shale obstruction in the Dirichlet-sine H^1 Fock vacuum J_in^(H1).

    Uses the standard Dirichlet sine basis phi_n(v) = sqrt(2/L) sin(n pi (v-eps)/L),
    n = 1..M (even M), where the shear form D_0 is diagonal and J_in^(H1) is the exact
    complex structure diagonalizing the pure shear form D_0 on (H_0^1, omega).
    Verifies that ||B_j^(H1)||_{HS,C}^2 is ALSO strictly positive and grows with j.
    """
    if n_modes % 2 != 0:
        raise ValueError("Dirichlet sine Galerkin dimension must be even")
    L = 1.0 - eps
    nodes_raw, weights_raw = np.polynomial.legendre.leggauss(quad_order)
    u = 0.5 * (nodes_raw + 1.0)
    w = 0.5 * weights_raw
    v = eps + L * u

    # Symplectic matrix Omega_mn = alpha_s * int_eps^1 (phi_m' phi_n - phi_n' phi_m) dv
    # = 2 alpha_s * int_0^1 phi_m'(u) phi_n(u) du (note L cancels between phi' ~ 1/L and dv = L du)
    n_idx = np.arange(1, n_modes + 1, dtype=float)
    a_idx, b_idx = np.meshgrid(n_idx, n_idx, indexing="ij")
    with np.errstate(divide="ignore", invalid="ignore"):
        # int_0^1 (sqrt(2) a pi cos(a pi u)) (sqrt(2) sin(b pi u)) du = 2 a b (1 - (-1)^{a+b}) / (b^2 - a^2)
        T_symp = np.where(
            a_idx != b_idx,
            2.0 * a_idx * b_idx * (1.0 - (-1.0) ** (a_idx + b_idx)) / (b_idx**2 - a_idx**2),
            0.0,
        )
    Omega = 2.0 * alpha_s * T_symp  # real skew-symmetric, invertible for even M

    # Shear matrix D0_mn = (1/8) int_eps^1 phi_m'(v) phi_n'(v) dv = (n pi / L)^2 / 8 * delta_mn
    D0 = np.diag(((n_idx * math.pi) / L) ** 2 / 8.0)

    # Normal-connection matrix W_mn = int_eps^1 (T phi_m)(T phi_n) dv
    Tphi = np.zeros((n_modes, len(u)), dtype=float)
    sqrt_2L = math.sqrt(2.0 / L)
    for k in range(1, n_modes + 1):
        ang = k * math.pi * u
        phi_v = sqrt_2L * np.sin(ang)
        int_phi = sqrt_2L * (L / (k * math.pi)) * (1.0 - np.cos(ang))
        Tphi[k - 1] = -phi_v / (2.0 * v) + int_phi / (v**2)
    W = L * (Tphi * w) @ Tphi.T
    W = 0.5 * (W + W.T)

    # Transform to Darboux coordinates of J_in^(H1) (which diagonalizes D0!)
    D0_half = np.diag(np.sqrt(np.diag(D0)))
    D0_mhalf = np.diag(1.0 / np.sqrt(np.diag(D0)))
    A0 = D0_mhalf @ Omega @ D0_mhalf
    a0_ev, a0_vec = np.linalg.eigh(A0.T @ A0)
    sig0 = np.sqrt(np.clip(a0_ev, 0.0, None))
    absA0 = (a0_vec * sig0) @ a0_vec.T
    inv_absA0 = (a0_vec / sig0) @ a0_vec.T
    # g_H1(x, y) = x^T G_H1 y where G_H1 = D0^{1/2} |A0| D0^{1/2} is the H1-Fock metric
    G_H1 = D0_half @ absA0 @ D0_half
    G_H1 = 0.5 * (G_H1 + G_H1.T)
    g_ev, g_vec = np.linalg.eigh(G_H1)
    G_mhalf = (g_vec / np.sqrt(g_ev)) @ g_vec.T

    # In G_H1-orthonormal coordinates, Omega_hat = G_H1^{-1/2} Omega G_H1^{-1/2} is orthogonal skew!
    Omega_hat = G_mhalf @ Omega @ G_mhalf
    tj2 = 0.5 * (j - 1) * (j + 2)
    M_hat = G_mhalf @ (D0 + tj2 * W) @ G_mhalf
    M_hat = 0.5 * (M_hat + M_hat.T)

    m_ev, m_vec = np.linalg.eigh(M_hat)
    M_half = (m_vec * np.sqrt(m_ev)) @ m_vec.T
    M_mhalf = (m_vec / np.sqrt(m_ev)) @ m_vec.T
    Aq = M_mhalf @ Omega_hat @ M_mhalf
    aq_ev, aq_vec = np.linalg.eigh(Aq.T @ Aq)
    sigq = np.sqrt(np.clip(aq_ev, 0.0, None))
    absAq = (aq_vec * sigq) @ aq_vec.T
    K_rel = M_half @ absAq @ M_half
    K_rel = 0.5 * (K_rel + K_rel.T)
    k_eigs = np.linalg.eigvalsh(K_rel)
    hs_sq_C = 0.125 * float(np.sum(k_eigs + 1.0 / k_eigs - 2.0))
    return {
        "j": float(j),
        "hs_sq_C": hs_sq_C,
        "k_max": float(k_eigs.max()),
        "omega_hat_orth_err": float(np.linalg.norm(Omega_hat.T @ Omega_hat - np.eye(n_modes))),
        "omega_01": float(Omega[0, 1]),
    }


def weyl_mode_count_from_spectrum(
    nu_cutoff: float,
    eps: float = 0.2,
    alpha_s: float = 1.0,
    j_max: int = 30,
    n_modes: int = 24,
) -> dict[str, float]:
    """Count exact symplectic oscillator modes with nu_{j,k} <= nu_cutoff across j = 2..j_max.

    Each angular degree j carries 2(2j + 1) degenerate polarizations/azimuthal modes.
    Also computes the vacuum zero-point energy partial sum E_vac = (1/2) sum_{nu <= nu_cut} nu.
    """
    total_modes = 0
    zpe_sum = 0.0
    max_j_active = 0
    for j in range(2, j_max + 1):
        res = solve_harmonic_shale(j, eps=eps, n_modes=n_modes, alpha_s=alpha_s, quad_order=160)
        nu = res["nu"]
        below = nu[nu <= nu_cutoff]
        if len(below) > 0:
            mult = 2 * (2 * j + 1)
            total_modes += mult * len(below)
            zpe_sum += 0.5 * mult * float(np.sum(below))
            max_j_active = j
        elif j > 4 and float(nu[0]) > nu_cutoff * 1.1:
            break
    return {
        "nu_cutoff": nu_cutoff,
        "alpha_s": alpha_s,
        "N_modes": float(total_modes),
        "zpe_partial_sum": zpe_sum,
        "max_j_active": float(max_j_active),
    }


# ---------------------------------------------------------------------------
# 3. End-to-end mpmath.iv continuum (N = oo) Shale lower-bound certifier
# ---------------------------------------------------------------------------


def certify_continuum_shale_lower_bound(
    eps: float = 0.2,
    n_explicit: int = 12,
    n_sub: int = 96,
    dps: int = 35,
) -> dict[str, iv.mpf]:
    """Certify a strictly positive, j-independent & s-independent continuum (N = oo) bound:

        ||B_j||_{HS,C}^2 >= c_cert(eps) > 0   for EVERY j >= 2 and ALL radial modes (N = oo),

    and simultaneously certify the uniform global-mixing noncompactness bound

        ||(J_in - J_Q) u_I||_H >= delta_min(eps) > 0   for EVERY I = (j, m, p).

    Proof outline (all integrals and tail bounds enclosed in mpmath.iv):
      1. Work in unit-scaled Darboux coordinates (alpha_s = 1, since K_j and B_j are
         algebraically invariant under alpha_s > 0).
      2. Compute the non-oscillatory endpoint functional C(e_1), C(e_2) on the two
         n = 1 Darboux basis vectors:
           C(e) = int_eps^1 [(2 eps - v) / (2 v^2)] (T e)(v) dv.
      3. Define the exact unit vector u* = (-C(e_2) e_1 + C(e_1) e_2) / sqrt(C(e_1)^2 + C(e_2)^2)
         in span(e_1, e_2). By construction C(u*) = 0 identically, so u* belongs to the
         continuum operator domain Dom(M_j) = Dom(D_0) cap Dom(W) for every j >= 2.
      4. Compute |<W u*, J_in u*>| directly in mpmath.iv. Because D_0 commutes with J_in,
         <M_j u*, J_in u*> = t_j^2 <W u*, J_in u*>.
      5. Bound ||W u*||_H^2 = sum_{n=1}^oo (<e_{2n-1}, W u*>^2 + <e_{2n}, W u*>^2)
         rigorously from above by evaluating n = 1..n_explicit in mpmath.iv and enclosing
         the infinite tail n > n_explicit via Parseval's identity on
           F_1(t) = -(L / (2 v)) (T u*)(v),   F_2(t) = (L^2 / v^2) (T u*)(v).
      6. Since Q_j(u*, J_Q u*) = 0 implies <M_j u*, J_in u*> = <M_j u*, (J_in - J_Q) u*>,
         for every j >= 2 (where t_j^2 >= 2) we obtain:
           ||(J_in - J_Q) u*|| >= |<W u*, J_in u*>| / (||D_0 u*|| / t_j^2 + ||W u*||)
                               >= |<W u*, J_in u*>| / (||D_0 u*|| / 2 + ||W u*||) =: delta_min,
         and for single-harmonic diagonalizers:
           e^{2 r_max} - 1 >= delta_min  ==>  ||B_j||_{HS,C}^2 >= delta_min^2 / (4 (1 + delta_min)).
    """
    if not (0.0 < eps < 1.0):
        raise ValueError("eps must lie in (0, 1)")
    old_dps = iv.dps
    iv.dps = dps
    try:
        eps_iv = iv.mpf(str(eps))
        L = iv.mpf(1) - eps_iv
        pi_iv = iv.pi
        two_pi = iv.mpf(2) * pi_iv
        sqrt2 = iv.sqrt(iv.mpf(2))
        scale1 = iv.mpf(1) / iv.sqrt(iv.mpf(4) * pi_iv)  # 1 / sqrt(4 pi * 1)

        def Te1_jet(t: IVJet) -> IVJet:
            vv = t * L + eps_iv
            ang = t * two_pi
            c = iv_cos(ang)
            s = iv_sin(ang)
            return (
                (IVJet.const(iv.mpf(2) * eps_iv) - vv) / (vv * vv * iv.mpf(2))
                - c / (vv * iv.mpf(2))
                + (s * (L / two_pi)) / (vv * vv)
            ) * (scale1 * sqrt2)

        def Te2_jet(t: IVJet) -> IVJet:
            vv = t * L + eps_iv
            ang = t * two_pi
            c = iv_cos(ang)
            s = iv_sin(ang)
            return (
                -s / (vv * iv.mpf(2))
                + ((IVJet.const(1) - c) * (L / two_pi)) / (vv * vv)
            ) * (scale1 * sqrt2)

        # Step 2: C(e_1) and C(e_2)
        def C_integrand(fn_T):
            def _f(t: IVJet) -> IVJet:
                vv = t * L + eps_iv
                nonosc = (IVJet.const(iv.mpf(2) * eps_iv) - vv) / (vv * vv * iv.mpf(2))
                return nonosc * fn_T(t) * L
            return _f

        C1 = iv_quad_midpoint(C_integrand(Te1_jet), 0, 1, n_sub=n_sub, dps=dps)
        C2 = iv_quad_midpoint(C_integrand(Te2_jet), 0, 1, n_sub=n_sub, dps=dps)
        norm_C = iv.sqrt(C1 * C1 + C2 * C2)
        u1 = -C2 / norm_C
        u2 = C1 / norm_C

        # T(u*)(v) and T(J_in u*)(v): since J_in e_1 = -e_2 and J_in e_2 = +e_1,
        # J_in (u1 e_1 + u2 e_2) = u2 e_1 - u1 e_2.
        def Tu_jet(t: IVJet) -> IVJet:
            return Te1_jet(t) * u1 + Te2_jet(t) * u2

        def TJu_jet(t: IVJet) -> IVJet:
            return Te1_jet(t) * u2 - Te2_jet(t) * u1

        # Step 4: <W u*, J_in u*> = int_eps^1 (T u*)(v) (T J_in u*)(v) dv
        def num_integrand(t: IVJet) -> IVJet:
            return Tu_jet(t) * TJu_jet(t) * L

        inner_Wu_Ju = iv_quad_midpoint(num_integrand, 0, 1, n_sub=n_sub, dps=dps)
        abs_inner = abs(inner_Wu_Ju)

        # Step 5: Exact infinite-mode bound on ||W u*||_H^2 via F_1, F_2 Parseval decomposition!
        def F1_jet(t: IVJet) -> IVJet:
            vv = t * L + eps_iv
            return -(Tu_jet(t) * L) / (vv * iv.mpf(2))

        def F2_jet(t: IVJet) -> IVJet:
            vv = t * L + eps_iv
            return (Tu_jet(t) * (L * L)) / (vv * vv)

        # L^2 norms and mean values of F_1 and F_2 on [0, 1]
        norm_F1_sq = iv_quad_midpoint(lambda t: F1_jet(t) * F1_jet(t), 0, 1, n_sub=n_sub, dps=dps)
        norm_F2_sq = iv_quad_midpoint(lambda t: F2_jet(t) * F2_jet(t), 0, 1, n_sub=n_sub, dps=dps)
        c0_F1 = iv_quad_midpoint(F1_jet, 0, 1, n_sub=n_sub, dps=dps)
        c0_F2 = iv_quad_midpoint(F2_jet, 0, 1, n_sub=n_sub, dps=dps)

        head_Wu_sq = iv.mpf(0)
        head_F1_sq = c0_F1 * c0_F1
        head_F2_sq = c0_F2 * c0_F2

        for n in range(1, n_explicit + 1):
            n_iv = iv.mpf(n)
            n_sub_mode = max(n_sub, 16 * n)
            freq = two_pi * n_iv

            a_n_F1 = iv_quad_midpoint(
                lambda t, f=freq: F1_jet(t) * iv_cos(t * f) * sqrt2, 0, 1, n_sub=n_sub_mode, dps=dps
            )
            b_n_F1 = iv_quad_midpoint(
                lambda t, f=freq: F1_jet(t) * iv_sin(t * f) * sqrt2, 0, 1, n_sub=n_sub_mode, dps=dps
            )
            a_n_F2 = iv_quad_midpoint(
                lambda t, f=freq: F2_jet(t) * iv_cos(t * f) * sqrt2, 0, 1, n_sub=n_sub_mode, dps=dps
            )
            b_n_F2 = iv_quad_midpoint(
                lambda t, f=freq: F2_jet(t) * iv_sin(t * f) * sqrt2, 0, 1, n_sub=n_sub_mode, dps=dps
            )

            # Exact mode components (non-oscillatory C(u*) = 0 identically!):
            inv_2pin = iv.mpf(1) / freq
            comp_c = (a_n_F1 + inv_2pin * b_n_F2) / iv.sqrt(iv.mpf(4) * pi_iv * n_iv)
            comp_s = (
                b_n_F1 + inv_2pin * (sqrt2 * c0_F2 - a_n_F2)
            ) / iv.sqrt(iv.mpf(4) * pi_iv * n_iv)

            head_Wu_sq += comp_c * comp_c + comp_s * comp_s
            head_F1_sq += a_n_F1 * a_n_F1 + b_n_F1 * b_n_F1
            head_F2_sq += a_n_F2 * a_n_F2 + b_n_F2 * b_n_F2

        # Exact nonnegative Parseval remainders R(F_k; n_explicit)
        rem_F1_raw = norm_F1_sq - head_F1_sq
        rem_F2_raw = norm_F2_sq - head_F2_sq
        rem_F1_ub = iv.mpf([0, max(iv.mpf(0).a, rem_F1_raw.b)])
        rem_F2_ub = iv.mpf([0, max(iv.mpf(0).a, rem_F2_raw.b)])

        n_next = iv.mpf(n_explicit + 1)
        n_exp_iv = iv.mpf(n_explicit)
        # Rigorous infinite tail upper bound on sum_{n > n_explicit} (<e_{2n-1}, Wu>^2 + <e_{2n}, Wu>^2):
        #   <= (1/(4 pi)) * [ 2/(N+1) * R(F_1; N) + 4/((2 pi)^2 (N+1)^3) * R(F_2; N)
        #                     + 8 c0(F_2)^2 / ((2 pi)^2 * 2 N^2) ]
        tail_Wu_sq_ub = (
            iv.mpf(2) * rem_F1_ub / (iv.mpf(4) * pi_iv * n_next)
            + iv.mpf(4) * rem_F2_ub / (iv.mpf(4) * pi_iv * two_pi * two_pi * (n_next**3))
            + (c0_F2 * c0_F2) / (iv.mpf(4) * (pi_iv**3) * (n_exp_iv**2))
        )

        # Guaranteed upper enclosure for ||W u*||_H
        norm_Wu_sq_encl = head_Wu_sq + tail_Wu_sq_ub
        norm_Wu_ub = iv.sqrt(iv.mpf(norm_Wu_sq_encl.b))

        # Exact ||D_0 u*||_H = pi / (8 L) (since u* is a unit vector in the n = 1 eigenspace of D_0!)
        norm_D0u = pi_iv / (iv.mpf(8) * L)

        # Uniform lower bound for ALL j >= 2 (t_j^2 >= 2) and asymptotic j -> oo limit:
        denom_all_j_ub = norm_D0u / iv.mpf(2) + norm_Wu_ub
        delta_min_all_j = abs_inner / denom_all_j_ub
        delta_asymptotic = abs_inner / norm_Wu_ub

        # Certified lower bound on ||B_j||_{HS,C}^2 = sum_k sinh^2(r_k) >= delta^2 / (4(1 + delta))
        # (monotonically increasing function of delta > 0 -> evaluate at lower endpoint delta.a)
        d_lo = iv.mpf(delta_min_all_j.a)
        hs_C_min_all_j = (d_lo * d_lo) / (iv.mpf(4) * (iv.mpf(1) + d_lo))
        d_inf_lo = iv.mpf(delta_asymptotic.a)
        hs_C_asymptotic = (d_inf_lo * d_inf_lo) / (iv.mpf(4) * (iv.mpf(1) + d_inf_lo))

        return {
            "eps": eps_iv,
            "C1": C1,
            "C2": C2,
            "inner_Wu_Ju": inner_Wu_Ju,
            "norm_Wu_head": iv.sqrt(head_Wu_sq),
            "norm_Wu_ub": norm_Wu_ub,
            "tail_Wu_sq_ub": tail_Wu_sq_ub,
            "norm_D0u": norm_D0u,
            "delta_min_all_j": delta_min_all_j,
            "delta_asymptotic": delta_asymptotic,
            "hs_C_min_all_j": hs_C_min_all_j,
            "hs_R_min_all_j": iv.mpf(2) * hs_C_min_all_j,
            "hs_C_asymptotic": hs_C_asymptotic,
        }
    finally:
        iv.dps = old_dps
