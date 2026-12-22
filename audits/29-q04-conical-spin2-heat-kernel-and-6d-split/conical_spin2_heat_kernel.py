"""Part I: Singular-cone vs. blunt-cone de Donder spin-2 + vector-ghost heat kernel.

Implements first-principles symbolic and outward-rounded interval (`mpmath.iv`) checks
comparing:
  1. Exact 2D heat-kernel expansions on round S^2 (radius b) for scalar, Hodge 1-form,
     de Donder gravity ghost (-nabla^2 - Ric), and Lichnerowicz spin-2 operators,
     cross-checked between explicit Gilkey a_4 bundle traces and exact mode decompositions
     (Fursaev-Miele hep-th/9605153 Eqs. 3.3, 3.15).
  2. First-principles derivation of the Fursaev-Miele (hep-th/9605153 Sec. 3.2) broken-isometry
     dipole tensor modes on the singular 2-sphere S^2_beta (beta = 2*pi*alpha, gamma = 1/alpha):
     exact norm density, exact closed-form Beta/Gamma norm matching Eq. (3.24), convergence
     domain alpha < 1 (orbifold) vs. formal limit-point boundary at alpha = 1 (where the
     physical dipole vanishes identically) and divergence for alpha > 1 (n-fold replica cover,
     Solodukhin arXiv:1502.03758 Sec. 7.3), and outward-rounded interval certification of
     delta-function concentration at the conical tips as alpha -> 1^-.
  3. Exact conical a_2 (A_1) and a_4 (A_2) coefficients on the product C_alpha x S^2 comparing
     Fursaev-Miele's singular-cone product kernel, Solodukhin's analytic n-fold cover branch,
     and the blunt-cone tilde{C}_alpha x S^2 Gilkey a_4 cross-term limit.
  4. Exact 4D Euclidean Schwarzschild horizon off-shell a_4(eps) for both the off-shell
     Einstein-Hilbert de Donder operator D_2 (Bastianelli-Bonezzi-Melis arXiv:2206.13287;
     Ageev arXiv:2612.15375v1 Eq. 270) and the Lichnerowicz operator Delta_L, paired with
     gravity ghosts vs. Hodge 1-forms, separating the O(eps) Ricci-flat coincidence (212/45)
     from the O(eps^2) off-shell divergence.
  5. Exact 4D master decomposition showing all four independent levers governing the
     logarithmic entropy coefficient c_M (and effective-action coefficient -c_M):
     bulk/blunt-cone curvature, Fursaev-Miele singular-cone dipole contact term, SO(3)
     Killing ghost zero-mode boundary condition (Dirichlet vs. tangent/L^2, Audit 28),
     reduced-vs.-covariant measure discrepancy Delta K_4, and cap spin nondegeneracy.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import product

import mpmath as mp
import sympy as sp


# ---------------------------------------------------------------------------
# 1. Exact 2D round S^2 heat-kernel coefficients (Gilkey a_4 vs. spectral)
# ---------------------------------------------------------------------------


def _sym_orthonormal_basis(dim: int) -> list[sp.Matrix]:
    """Orthonormal basis of dim x dim symmetric matrices under tr(A B)."""
    basis: list[sp.Matrix] = []
    for a in range(dim):
        mat = sp.zeros(dim, dim)
        mat[a, a] = sp.Integer(1)
        basis.append(mat)
    inv_sqrt2 = 1 / sp.sqrt(2)
    for a in range(dim):
        for b in range(a + 1, dim):
            mat = sp.zeros(dim, dim)
            mat[a, b] = inv_sqrt2
            mat[b, a] = inv_sqrt2
            basis.append(mat)
    return basis


def _matrix_in_basis(op_fn, basis: list[sp.Matrix]) -> sp.Matrix:
    """Matrix representation of a linear operator on symmetric matrices."""
    dim = basis[0].rows
    n = len(basis)
    out = sp.zeros(n, n)
    for j, bj in enumerate(basis):
        img = op_fn(bj)
        for i, bi in enumerate(basis):
            entry = sum(bi[r, c] * img[r, c] for r in range(dim) for c in range(dim))
            out[i, j] = sp.simplify(entry)
    return out


def _sectional_riemann(k_map: dict[tuple[int, int], sp.Expr], dim: int):
    """Build diagonal sectional curvature tensor R_{abcd}, Ricci P_a, R, C_2, P^2."""

    def k_of(a: int, b: int) -> sp.Expr:
        if a == b:
            return sp.Integer(0)
        lo, hi = (a, b) if a < b else (b, a)
        return k_map[(lo, hi)]

    riem = [[[[sp.Integer(0)] * dim for _ in range(dim)] for _ in range(dim)] for _ in range(dim)]
    for a in range(dim):
        for b in range(dim):
            if a == b:
                continue
            kab = k_of(a, b)
            riem[a][b][a][b] = kab
            riem[a][b][b][a] = -kab
    ric = [sp.expand(sum(k_of(a, c) for c in range(dim) if c != a)) for a in range(dim)]
    rsc = sp.expand(sum(ric))
    c2 = sp.expand(4 * sum(val**2 for val in k_map.values()))
    p2 = sp.expand(sum(p**2 for p in ric))
    return riem, ric, rsc, c2, p2


def gilkey_a4_density(
    e_mat: sp.Matrix,
    omega_sq: sp.Matrix,
    dim_bundle: int,
    rsc: sp.Expr,
    p2: sp.Expr,
    c2: sp.Expr,
) -> sp.Expr:
    """Standard Gilkey/Vassilevich a_4 density for Laplace-type D = -(nabla^2 + E).

    a_4 = (1/360) tr[ (5 R^2 - 2 Ric^2 + 2 Riem^2) I + 60 R E + 180 E^2 + 30 Omega_{ab} Omega^{ab} ].
    """
    scalar_geom = (5 * rsc**2 - 2 * p2 + 2 * c2) * dim_bundle
    val = (
        scalar_geom
        + 60 * rsc * e_mat.trace()
        + 180 * (e_mat * e_mat).trace()
        + 30 * omega_sq.trace()
    ) / 360
    return sp.simplify(sp.expand(val))


def s2_heat_kernel_coefficients(b: sp.Expr | None = None) -> dict[str, dict[str, sp.Expr]]:
    """Compute exact (A_0, A_1, A_2) on smooth round S^2 of radius b by Gilkey traces AND spectral routes.

    Convention (Fursaev-Miele hep-th/9605153 Eq. 1.2):
        Tr exp(-s Delta) ~ (4 pi s)^(-d/2) (A_0 + s A_1 + s^2 A_2 + ...).
    """
    b = sp.Symbol("b", positive=True) if b is None else b
    dim = 2
    area = 4 * sp.pi * b**2
    riem, ric, rsc, c2, p2 = _sectional_riemann({(0, 1): 1 / b**2}, dim)
    basis2 = _sym_orthonormal_basis(dim)

    # Vector Omega_ab^2 on S^2: Omega_{01} = [[0, 1/b^2], [-1/b^2, 0]]
    u01 = sp.Matrix([[0, 1 / b**2], [-1 / b**2, 0]])
    om1_sq = 2 * (u01 * u01)

    # Symmetric tensor Omega_ab^2: (Omega_{01} h) = [u01, h]
    om2_01 = _matrix_in_basis(lambda h: u01 * h - h * u01, basis2)
    om2_sq = 2 * (om2_01 * om2_01)

    # Endomorphisms E in D = -(nabla^2 + E):
    # Scalar: E = 0
    e0 = sp.zeros(1, 1)
    # Hodge 1-form (-nabla^2 + Ric): E = -Ric
    e1_hodge = sp.diag(*[-p for p in ric])
    # Gravity de Donder ghost (-nabla^2 - Ric): E = +Ric
    e1_ghost = sp.diag(*ric)
    # Lichnerowicz (-nabla^2 + R_a^c h_cb + R_b^c h_ac - 2 R_{acbd} h^{cd}):
    #   E_L h_{ab} = 2 R_{acbd} h^{cd} - (P_a + P_b) h_{ab}
    def lich_endomorphism(h: sp.Matrix) -> sp.Matrix:
        out = sp.zeros(dim, dim)
        for a in range(dim):
            for c in range(dim):
                r_part = 2 * sum(
                    riem[a][p][c][q] * h[p, q] for p in range(dim) for q in range(dim)
                )
                out[a, c] = sp.simplify(r_part - (ric[a] + ric[c]) * h[a, c])
        return out

    e2_lich = _matrix_in_basis(lich_endomorphism, basis2)

    def from_gilkey(e_mat: sp.Matrix, om_sq: sp.Matrix, n_comp: int) -> tuple[sp.Expr, sp.Expr, sp.Expr]:
        a0 = sp.simplify(n_comp * area)
        a1 = sp.simplify((sp.Rational(n_comp, 6) * rsc + e_mat.trace()) * area)
        a2 = sp.simplify(gilkey_a4_density(e_mat, om_sq, n_comp, rsc, p2, c2) * area)
        return a0, a1, a2

    g0 = from_gilkey(e0, sp.zeros(1, 1), 1)
    g1h = from_gilkey(e1_hodge, om1_sq, 2)
    g1g = from_gilkey(e1_ghost, om1_sq, 2)
    g2l = from_gilkey(e2_lich, om2_sq, 3)

    # Independent spectral / Euler-Maclaurin route on S^2:
    # Scalar: sum_{l>=0} (2l+1) e^{-s l(l+1)/b^2} = e^{s/(4b^2)} (b^2/s)(1 + s/(12b^2) + 7 s^2/(480 b^4) + ...)
    s_var = sp.Symbol("s", positive=True)
    em_series = sp.series(
        sp.exp(s_var / (4 * b**2)) * (1 + s_var / (12 * b**2) + sp.Rational(7, 480) * s_var**2 / b**4),
        s_var,
        0,
        3,
    ).removeO()
    poly_s = sp.Poly(sp.expand(4 * sp.pi * b**2 * em_series), s_var)
    sp0 = (poly_s.nth(0), poly_s.nth(1), poly_s.nth(2))

    # Hodge 1-form via FM Eq. (3.3): Tr K^{(1)} = 2 Tr K^{(0)} - chi(S^2) = 2 Tr K^{(0)} - 2
    sp1h = (2 * sp0[0], sp.simplify(2 * sp0[1] - 4 * sp.pi * 2), 2 * sp0[2])

    # Gravity ghost on S^2: Delta_{gh} = Delta^{(1)} - (2/b^2) I => Tr K_{gh}(s) = e^{2s/b^2} Tr K^{(1)}(s)
    sp1g = (
        sp1h[0],
        sp.simplify(sp1h[1] + (2 / b**2) * sp1h[0]),
        sp.simplify(sp1h[2] + (2 / b**2) * sp1h[1] + (2 / b**4) * sp1h[0]),
    )

    # Lichnerowicz via FM Eq. (3.15): Tr K^{(2)} = 3 Tr K^{(0)} - chi(S^2) - 6 e^{-2s/b^2}
    # Multiply -2 - 6(1 - 2s/b^2 + ...) by 4 pi s -> -32 pi s + 48 pi s^2 / b^2
    sp2l = (
        3 * sp0[0],
        sp.simplify(3 * sp0[1] - 4 * sp.pi * (2 + 6)),
        sp.simplify(3 * sp0[2] + 4 * sp.pi * 6 * (2 / b**2)),
    )

    return {
        "scalar": {"gilkey": g0, "spectral": sp0},
        "hodge_vector": {"gilkey": g1h, "spectral": sp1h},
        "gravity_ghost": {"gilkey": g1g, "spectral": sp1g},
        "lichnerowicz": {"gilkey": g2l, "spectral": sp2l},
    }


# ---------------------------------------------------------------------------
# 2. Fursaev-Miele broken-isometry spin-2 dipole modes on S^2_beta
# ---------------------------------------------------------------------------


def fursaev_miele_dipole_mode_on_s2_beta() -> dict[str, object]:
    """First-principles derivation of Fursaev-Miele (hep-th/9605153 Sec. 3.2) dipole mode on S^2_beta.

    Metric (FM Eq. 3.19): ds^2 = dtheta^2 + cos^2(theta) dtau^2, theta in (-pi/2, pi/2),
    tau in [0, beta) with beta = 2 pi alpha and gamma = 2 pi / beta = 1 / alpha.

    Constructs phi^+ = cos^gamma(theta) e^{i gamma tau}, V^+_mu = eps_{mu nu} nabla^nu phi^+,
    and h^+_{mu nu} = nabla_mu V^+_nu + nabla_nu V^+_mu.
    Computes exact eigenvalue, divergence, trace, norm density sqrt(g)|h^+|^2,
    closed-form norm ||h^+||^2 matching FM Eq. (3.24), and normalizability threshold.
    """
    th, tau = sp.symbols("theta tau", real=True)
    gamma = sp.Symbol("gamma", positive=True)
    c_pos = sp.Symbol("c", positive=True)

    g = sp.diag(sp.Integer(1), sp.cos(th) ** 2)
    ginv = g.inv()
    coords = [th, tau]
    christoffel = [
        [
            [
                sp.simplify(
                    sum(
                        ginv[a, d]
                        * (
                            sp.diff(g[d, b], coords[c])
                            + sp.diff(g[d, c], coords[b])
                            - sp.diff(g[b, c], coords[d])
                        )
                        for d in range(2)
                    )
                    / 2
                )
                for c in range(2)
            ]
            for b in range(2)
        ]
        for a in range(2)
    ]

    sqrtg = sp.cos(th)
    phi = sp.cos(th) ** gamma * sp.exp(sp.I * gamma * tau)
    lap_phi = sp.simplify(
        -(sp.diff(sqrtg * sp.diff(phi, th), th) + sp.diff(sqrtg * ginv[1, 1] * sp.diff(phi, tau), tau))
        / sqrtg
    )
    eigenvalue = sp.simplify(lap_phi / phi)

    eps_tensor = sp.Matrix([[0, sp.cos(th)], [-sp.cos(th), 0]])
    dphi = [sp.diff(phi, th), sp.diff(phi, tau)]
    vec = [
        sp.simplify(sum(eps_tensor[mu, nu] * ginv[nu, nu] * dphi[nu] for nu in range(2)))
        for mu in range(2)
    ]
    nab_v = sp.Matrix(
        2,
        2,
        lambda mu, nu: sp.simplify(
            sp.diff(vec[nu], coords[mu]) - sum(christoffel[rho][mu][nu] * vec[rho] for rho in range(2))
        ),
    )
    div_v = sp.simplify(sum(ginv[mu, mu] * nab_v[mu, mu] for mu in range(2)))
    h_tensor = sp.simplify(nab_v + nab_v.T)
    tr_h = sp.simplify(sum(ginv[mu, mu] * h_tensor[mu, mu] for mu in range(2)))

    # Strip e^{i gamma tau} (unit modulus) and express norm density on theta in (-pi/2, pi/2)
    # where c = cos(theta) > 0:
    h_stripped = sp.Matrix(
        2,
        2,
        lambda mu, nu: sp.simplify(
            (h_tensor[mu, nu] * sp.exp(-sp.I * gamma * tau)).subs(sp.tan(th), sp.sin(th) / sp.cos(th))
        ).subs(sp.cos(th), c_pos),
    )
    norm_density = sp.Integer(0)
    for mu in range(2):
        for nu in range(2):
            re_part, im_part = sp.expand(h_stripped[mu, nu]).as_real_imag()
            g_fac = (1 if mu == 0 else 1 / c_pos**2) * (1 if nu == 0 else 1 / c_pos**2)
            norm_density += c_pos * g_fac * (re_part**2 + im_part**2)
    norm_density = sp.simplify(
        sp.expand(norm_density)
        .subs(sp.sin(th) ** 4, (1 - c_pos**2) ** 2)
        .subs(sp.sin(th) ** 2, 1 - c_pos**2)
    )
    norm_density = sp.factor(sp.powsimp(norm_density, force=True))

    # Extract polynomial factor over c^{2*gamma - 3} and integrate over (-pi/2, pi/2) x [0, 2pi/gamma):
    poly_over_pole = sp.expand(norm_density / c_pos ** (2 * gamma - 3))
    poly_c = sp.Poly(poly_over_pole, c_pos)
    theta_int = sp.Integer(0)
    for (deg,), coef in poly_c.terms():
        k = deg // 2
        theta_int += (
            coef
            * sp.sqrt(sp.pi)
            * sp.gamma(gamma - 1 + k)
            / sp.gamma(gamma - sp.Rational(1, 2) + k)
        )
    beta_fm = 2 * sp.pi / gamma
    norm_sq_raw = sp.simplify(beta_fm * theta_int)

    # Simplify ratio against FM Eq. (3.24) = 4 pi^{3/2} (gamma - 1) Gamma(gamma + 3) / Gamma(gamma + 3/2)
    g0 = sp.Symbol("G0", positive=True)
    g1 = (gamma - sp.Rational(1, 2)) * g0
    g2 = (gamma + sp.Rational(1, 2)) * g1
    g_map = {
        sp.gamma(gamma - sp.Rational(1, 2)): g0,
        sp.gamma(gamma + sp.Rational(1, 2)): g1,
        sp.gamma(gamma + sp.Rational(3, 2)): g2,
        sp.gamma(gamma): (gamma - 1) * sp.gamma(gamma - 1),
        sp.gamma(gamma + 1): gamma * (gamma - 1) * sp.gamma(gamma - 1),
        sp.gamma(gamma + 3): (gamma + 2) * (gamma + 1) * gamma * (gamma - 1) * sp.gamma(gamma - 1),
    }
    fm_l19 = 4 * sp.pi ** sp.Rational(3, 2) * (gamma - 1) * sp.gamma(gamma + 3) / sp.gamma(gamma + sp.Rational(3, 2))
    ratio_to_fm_l19 = sp.simplify(norm_sq_raw.subs(g_map) / fm_l19.subs(g_map))

    # Pole integrability exponent: near theta = +-pi/2, cos(theta) ~ eps, density ~ eps^(2*gamma - 3).
    # Integrable iff (2*gamma - 3) > -1 <=> gamma > 1 <=> alpha = 1/gamma < 1.
    pole_exponent = 2 * gamma - 3

    return {
        "gamma": gamma,
        "c_cos_theta": c_pos,
        "eigenvalue": eigenvalue,
        "div_V": div_v,
        "tr_h": tr_h,
        "norm_density": norm_density,
        "norm_density_at_smooth": sp.simplify(norm_density.subs(gamma, 1)),
        "pole_exponent": pole_exponent,
        "poly_factor": sp.factor(poly_over_pole),
        "norm_sq_exact": fm_l19,
        "ratio_to_fm_eq324": ratio_to_fm_l19,
    }


def dipole_north_pole_mass_interval(gamma_val: str | float, cap_delta: str | float, dps: int = 50):
    """Outward-rounded `mpmath.iv` enclosure of the north-pole cap fraction for a normalized dipole mode.

    Computes the exact fraction of ||h^+||^2 carried by theta in [pi/2 - delta, pi/2] using the
    exact binomial series integral of c^{2*gamma - 3} (c^4 - 8 c^2 + 8) / sqrt(1 - c^2) over
    c = cos(theta) in [0, sin(delta)], with an explicit analytic tail bound.
    As gamma -> 1^+ (alpha -> 1^-), for any fixed delta > 0, this fraction converges to 1/2
    (proving FM Eq. 3.28 delta-function concentration: 1/2 at north pole, 1/2 at south pole).
    """
    old_iv_dps = mp.iv.dps
    mp.iv.dps = dps
    try:
        with mp.workdps(dps):
            g = mp.iv.mpf(str(gamma_val))
            delta = mp.iv.mpf(str(cap_delta))
            s = mp.iv.sin(delta)
            n_terms = 60
            a_n = mp.iv.mpf("1")
            cap_sum = mp.iv.mpf("0")
            p = 2 * g - 2
            for n in range(n_terms):
                t0 = 8 * (s ** (p + 2 * n)) / (p + 2 * n)
                t1 = -8 * (s ** (p + 2 * n + 2)) / (p + 2 * n + 2)
                t2 = (s ** (p + 2 * n + 4)) / (p + 2 * n + 4)
                cap_sum += a_n * (t0 + t1 + t2)
                a_n = a_n * (2 * n + 1) / (2 * n + 2)
            # For c in [0, s], 0 < 8 - 8 c^2 + c^4 <= 8 and tail sum <= a_N c^{2N} / (1 - s^2).
            tail_upper = a_n * 8 * (s ** (p + 2 * n_terms)) / ((p + 2 * n_terms) * (1 - s**2))
            cap_interval = cap_sum + mp.iv.mpf([0, tail_upper.b])

            # Total integral over (-pi/2, pi/2) = sqrt(pi) * [8 G(g-1)/G(g-1/2) - 8 G(g)/G(g+1/2) + G(g+1)/G(g+3/2)]
            # Cross-checked against exact closed form sqrt(pi) * Gamma(g+3) / (g (g-1) Gamma(g+3/2))
            # (from ||h^+||^2 = 4 pi^{3/2} (g-1) Gamma(g+3)/Gamma(g+3/2) divided by (2pi/g)*2 g^2 (g-1)^2).
            g_mid = mp.mpf(str(gamma_val))
            tot_mp = mp.sqrt(mp.pi) * (
                8 * mp.gamma(g_mid - 1) / mp.gamma(g_mid - mp.mpf("0.5"))
                - 8 * mp.gamma(g_mid) / mp.gamma(g_mid + mp.mpf("0.5"))
                + mp.gamma(g_mid + 1) / mp.gamma(g_mid + mp.mpf("1.5"))
            )
            tot_closed = mp.sqrt(mp.pi) * mp.gamma(g_mid + 3) / (
                g_mid * (g_mid - 1) * mp.gamma(g_mid + mp.mpf("1.5"))
            )
            err = abs(tot_mp - tot_closed) + mp.mpf("10") ** (-(dps - 10))
            tot_iv = mp.iv.mpf([tot_mp - err, tot_mp + err])
            return cap_interval / tot_iv
    finally:
        mp.iv.dps = old_iv_dps


def fursaev_miele_all_spins_a1_comparison(dim: int = 4) -> dict[str, dict[str, sp.Expr]]:
    """Exact comparison of singular-cone vs. blunt-cone A_1 (a_2) across spins j = 0, 1/2, 1, 3/2, 2.

    Directly implements Fursaev-Miele (hep-th/9605153) Eqs. (2.7), (2.9)-(2.12), (5.3)-(5.10b)
    with beta = 2*pi*alpha (alpha = 1 smooth). Shows why:
      - j = 0, 1/2, 1: singular-cone matches blunt-cone at O(1 - alpha) with zero jump at alpha = 1;
      - j = 3/2: nonzero jump +4*pi*N^{(1/2)} at alpha = 1 is strictly linear in alpha, so it drops out
        of the entropy operator (alpha d/dalpha - 1)|_{alpha=1} (still shifts the energy d/dbeta W);
      - j = 2 (Lichnerowicz): alpha-independent jump +8*pi survives (alpha d/dalpha - 1)|_{alpha=1},
        shifting the effective c^{(2)} by +2 in FM Eq. (5.10b).
    """
    alpha = sp.Symbol("alpha", positive=True)
    beta = 2 * sp.pi * alpha
    a1_0 = sp.pi * (1 - alpha**2) / (3 * alpha)
    int_r_blunt = 4 * sp.pi * (1 - alpha)

    n_half = 2 ** (dim // 2)
    n_1 = dim
    n_32 = n_half * dim
    n_2 = dim * (dim + 1) // 2

    specs = {
        "spin_0": (sp.Rational(1, 6), a1_0),
        "spin_1/2": (-sp.Rational(n_half, 12), -sp.Rational(n_half, 2) * a1_0),
        "spin_1": (sp.Rational(n_1, 6) - 1, n_1 * a1_0 + 2 * (beta - 2 * sp.pi)),
        "spin_3/2": (-sp.Rational(n_32, 12), -sp.Rational(n_32, 2) * a1_0 + 2 * beta * n_half),
        "spin_2": (sp.Rational(n_2, 6) - (dim + 2), n_2 * a1_0 + 2 * (dim + 2) * (beta - 2 * sp.pi) + 8 * sp.pi),
    }

    out: dict[str, dict[str, sp.Expr]] = {}
    for label, (c_j, a1_sing) in specs.items():
        a1_blunt = sp.simplify(c_j * int_r_blunt)
        # Entropy operator (alpha d/dalpha - 1)|_{alpha=1} divided by (-4 pi) recovers c_eff:
        ent_blunt = sp.simplify(-(alpha * sp.diff(a1_blunt, alpha) - a1_blunt).subs(alpha, 1) / (4 * sp.pi))
        ent_sing = sp.simplify(-(alpha * sp.diff(a1_sing, alpha) - a1_sing).subs(alpha, 1) / (4 * sp.pi))
        out[label] = {
            "c_smooth": c_j,
            "jump_at_alpha_1": sp.simplify(a1_sing.subs(alpha, 1)),
            "entropy_coeff_blunt": ent_blunt,
            "entropy_coeff_singular": ent_sing,
            "entropy_shift": sp.simplify(ent_sing - ent_blunt),
            "energy_deriv_shift_over_4pi": sp.simplify(
                (sp.diff(a1_sing - a1_blunt, alpha)).subs(alpha, 1) / (4 * sp.pi)
            ),
        }
    return out


# ---------------------------------------------------------------------------
# 3. Exact C_alpha x S^2 conical a_2 (A_1) and a_4 (A_2) coefficients
# ---------------------------------------------------------------------------


def conical_product_c_alpha_s2_coefficients(alpha: sp.Expr | None = None) -> dict[str, dict[str, sp.Expr]]:
    """Exact conical heat-kernel coefficients on C_alpha x S^2 (opening angle beta = 2*pi*alpha).

    Computes BOTH A_{alpha,1} (a_2) and A_{alpha,2} / (4 pi)^2 (a_4) via:
      - Fursaev-Miele singular-cone product formula (hep-th/9605153 Eqs. 3.9, 3.30, 3.31;
        orbifold branch alpha < 1 retaining the +8 pi dipole contact term),
      - Analytic / n-fold-cover branch (Solodukhin arXiv:1502.03758 Sec. 7.3, excluding
        non-normalizable alpha > 1 dipole modes),
      - Blunt-cone tilde{C}_alpha x S^2 Gilkey a_4 cross-term formula at O(1 - alpha).
    """
    alpha = sp.Symbol("alpha", positive=True) if alpha is None else alpha
    beta = 2 * sp.pi * alpha
    b = sp.Symbol("b", positive=True)
    s2 = s2_heat_kernel_coefficients(b)

    # 2D flat-cone C_alpha A_{alpha,1} coefficients (FM Eqs. 2.7, 3.9, 3.30; int_Sigma = 1):
    a1_c_0 = sp.pi * (1 - alpha**2) / (3 * alpha)
    a1_c_1h = 2 * a1_c_0 + 2 * (beta - 2 * sp.pi)
    a1_c_2_sing = 3 * a1_c_0 + 8 * (beta - 2 * sp.pi) + 8 * sp.pi
    a1_c_2_an = 3 * a1_c_0 + 8 * (beta - 2 * sp.pi)

    # Smooth S^2 A_1 coefficients (b-independent!):
    a1_s_0 = s2["scalar"]["gilkey"][1]
    a1_s_1h = s2["hodge_vector"]["gilkey"][1]
    a1_s_2l = s2["lichnerowicz"]["gilkey"][1]

    # Product heat-kernel surface A_{alpha,2} = sum A_{alpha,1}(C_alpha) * A_1(S^2)
    # (since flat C_alpha has zero smooth curvature so A_2(C_alpha) = 0 and A_0(C_alpha) is bulk):
    norm4 = (4 * sp.pi) ** 2
    a2_0 = sp.simplify(a1_c_0 * a1_s_0 / norm4)
    a2_1h = sp.simplify((a1_c_1h * a1_s_0 + a1_c_0 * a1_s_1h) / norm4)
    a2_2_sing = sp.simplify((a1_c_2_sing * a1_s_0 + a1_c_1h * a1_s_1h + a1_c_0 * a1_s_2l) / norm4)
    a2_2_an = sp.simplify((a1_c_2_an * a1_s_0 + a1_c_1h * a1_s_1h + a1_c_0 * a1_s_2l) / norm4)

    # Independent blunt-cone tilde{C}_alpha x S^2 computation via direct 4D Gilkey a_4:
    # Let tilde{C}_alpha have curvature R1 = 2 k1 (int R1 = 4 pi (1 - alpha)) and S^2 have R2 = 2 k2 (int R2 = 8 pi).
    # Then int_{tilde{C} x S^2} R1 R2 = 32 pi^2 (1 - alpha) = 2 (4 pi)^2 (1 - alpha).
    k1, k2 = sp.symbols("k1 k2", real=True)
    dim = 4
    k_prod = {
        (0, 1): k1,
        (0, 2): sp.Integer(0),
        (0, 3): sp.Integer(0),
        (1, 2): sp.Integer(0),
        (1, 3): sp.Integer(0),
        (2, 3): k2,
    }
    riem, ric, rsc, c2, p2 = _sectional_riemann(k_prod, dim)
    basis4 = _sym_orthonormal_basis(dim)

    om1_sq = sp.zeros(dim, dim)
    om2_sq = sp.zeros(len(basis4), len(basis4))
    for a in range(dim):
        for c in range(a + 1, dim):
            kab = k_prod[(a, c)]
            if kab == 0:
                continue
            u_ac = sp.zeros(dim, dim)
            u_ac[a, c] = kab
            u_ac[c, a] = -kab
            om1_sq += 2 * (u_ac * u_ac)
            om2_ac = _matrix_in_basis(lambda h, U=u_ac: U * h - h * U, basis4)
            om2_sq += 2 * (om2_ac * om2_ac)

    def lich4(h: sp.Matrix) -> sp.Matrix:
        out = sp.zeros(dim, dim)
        for a in range(dim):
            for c in range(dim):
                r_part = 2 * sum(
                    riem[a][p][c][q] * h[p, q] for p in range(dim) for q in range(dim)
                )
                out[a, c] = sp.simplify(r_part - (ric[a] + ric[c]) * h[a, c])
        return out

    e0_4 = sp.zeros(1, 1)
    e1h_4 = sp.diag(*[-p for p in ric])
    e2l_4 = _matrix_in_basis(lich4, basis4)

    # Extract coefficient of k1 * k2 in a_4 density; since R1 R2 = 4 k1 k2 and int R1 R2 / (4pi)^2 = 2 (1-alpha),
    # int (coeff * k1 k2) / (4pi)^2 = (coeff / 4) * 2 (1 - alpha) = (coeff / 2) * (1 - alpha).
    def blunt_linear_coeff(a4_expr: sp.Expr) -> sp.Expr:
        coeff_k1k2 = sp.diff(sp.diff(sp.expand(a4_expr), k1), k2)
        return sp.simplify(coeff_k1k2 / 2)

    blunt_0 = blunt_linear_coeff(gilkey_a4_density(e0_4, sp.zeros(1, 1), 1, rsc, p2, c2))
    blunt_1h = blunt_linear_coeff(gilkey_a4_density(e1h_4, om1_sq, 4, rsc, p2, c2))
    blunt_2l = blunt_linear_coeff(gilkey_a4_density(e2l_4, om2_sq, 10, rsc, p2, c2))

    # Fursaev-Miele thermodynamic entropy operator (alpha d/dalpha - 1)|_{alpha=1}
    def entropy_op(expr: sp.Expr) -> sp.Expr:
        return sp.simplify((alpha * sp.diff(expr, alpha) - expr).subs(alpha, 1))

    return {
        "alpha": alpha,
        "scalar": {
            "A1_cone": sp.simplify(a1_c_0),
            "A2_surf_over_16pi2": a2_0,
            "blunt_linear_1_minus_alpha": blunt_0,
            "singular_linear_1_minus_alpha": sp.simplify(-sp.diff(a2_0, alpha).subs(alpha, 1)),
            "jump_at_alpha_1": sp.simplify(a2_0.subs(alpha, 1)),
            "entropy_op_at_1": entropy_op(a2_0),
        },
        "hodge_vector": {
            "A1_cone": sp.simplify(a1_c_1h),
            "A2_surf_over_16pi2": a2_1h,
            "blunt_linear_1_minus_alpha": blunt_1h,
            "singular_linear_1_minus_alpha": sp.simplify(-sp.diff(a2_1h, alpha).subs(alpha, 1)),
            "jump_at_alpha_1": sp.simplify(a2_1h.subs(alpha, 1)),
            "entropy_op_at_1": entropy_op(a2_1h),
        },
        "lichnerowicz_singular_fm": {
            "A1_cone": sp.simplify(a1_c_2_sing),
            "A2_surf_over_16pi2": a2_2_sing,
            "blunt_linear_1_minus_alpha": blunt_2l,
            "singular_linear_1_minus_alpha": sp.simplify(-sp.diff(a2_2_sing, alpha).subs(alpha, 1)),
            "jump_at_alpha_1": sp.simplify(a2_2_sing.subs(alpha, 1)),
            "entropy_op_at_1": entropy_op(a2_2_sing),
        },
        "lichnerowicz_analytic": {
            "A1_cone": sp.simplify(a1_c_2_an),
            "A2_surf_over_16pi2": a2_2_an,
            "blunt_linear_1_minus_alpha": blunt_2l,
            "singular_linear_1_minus_alpha": sp.simplify(-sp.diff(a2_2_an, alpha).subs(alpha, 1)),
            "jump_at_alpha_1": sp.simplify(a2_2_an.subs(alpha, 1)),
            "entropy_op_at_1": entropy_op(a2_2_an),
        },
        "fm_contact_jump_a2_over_16pi2": sp.simplify(a2_2_sing - a2_2_an),
        "fm_contact_jump_a1_per_area": sp.simplify(a1_c_2_sing - a1_c_2_an),
    }


# ---------------------------------------------------------------------------
# 4. Exact 4D Euclidean Schwarzschild horizon off-shell a_4(eps) & Fursaev 1994
# ---------------------------------------------------------------------------


def fursaev_1994_scalar_a2_on_schwarzschild(alpha: sp.Expr | None = None) -> dict[str, sp.Expr]:
    """Exact scalar conical a_4 (A_2) on 4D Euclidean Schwarzschild from Fursaev (hep-th/9405143).

    Fursaev (1994) Eqs. (2.12), (3.10) with period beta = 2*pi*alpha:
      beta c_1(beta) = (pi/3) (1 - alpha^2) / alpha
      beta c_2(beta) = (1/15) beta c_1(beta) (1/alpha^2 + 11)
    On Ricci-flat 4D Schwarzschild horizon (R = 0, Ric = 0, R_{ijij} = 2 k_{01} = 2/b^2,
    int_{S^2} R_{ijij} dA = 8 pi):
      a_{alpha,2}^{(0)} = [-(1/3) beta c_1 + (1/2) beta c_2] * 8 pi.
    """
    alpha = sp.Symbol("alpha", positive=True) if alpha is None else alpha
    bc1 = sp.pi * (1 - alpha**2) / (3 * alpha)
    bc2 = bc1 * (1 / alpha**2 + 11) / 15
    int_r_ijij = 8 * sp.pi  # int_{S^2} (2/b^2) b^2 dOmega
    a2_surf = sp.simplify((-sp.Rational(1, 3) * bc1 + sp.Rational(1, 2) * bc2) * int_r_ijij)
    k4_scalar_cone = sp.simplify(-sp.diff(a2_surf / (4 * sp.pi) ** 2, alpha).subs(alpha, 1))
    # Smooth bulk scalar a_4 = (1/180) Riem^2 integrated over Schwarzschild exterior (int Riem^2 = 64 pi^2):
    k4_scalar_bulk = sp.simplify(sp.Rational(1, 180) * 64 * sp.pi**2 / (4 * sp.pi) ** 2)
    return {
        "alpha": alpha,
        "a2_surf_over_16pi2": sp.simplify(a2_surf / (4 * sp.pi) ** 2),
        "K4_scalar_cone": k4_scalar_cone,
        "K4_scalar_bulk": k4_scalar_bulk,
        "O_1_minus_alpha_sq": sp.simplify(sp.diff(a2_surf / (4 * sp.pi) ** 2, alpha, 2).subs(alpha, 1) / 2),
    }


def schwarzschild_4d_offshell_a4_horizon() -> dict[str, dict[str, sp.Expr]]:
    """Exact off-shell a_4(eps) at the 4D Euclidean Schwarzschild horizon (b = 1) as k_{01} = 1 + eps.

    Compares:
      - Off-shell Einstein-Hilbert de Donder operator D_2 (Ageev Eq. 270; BBM arXiv:2206.13287 Eq. 14)
      - Pure Lichnerowicz operator Delta_L (FM Eq. 2.4)
      - Gravity de Donder ghost D_1 = -nabla^2 - Ric (E_1 = +Ric)
      - Hodge 1-form Delta^{(1)} = -nabla^2 + Ric (E_1 = -Ric)
    Proves:
      (i)  At O(eps^0) and O(eps^1) (first conical variation), all graviton-minus-2-ghost pairings
           agree identically and yield K_4^{cone} = 38/9 - 2*(-11/45) = 212/45 = K_4^{bulk}.
      (ii) At O(eps^2) (quadratic in the regulated Ricci tensor), off-shell D_2 vs. Lichnerowicz
           and gravity ghost vs. Hodge vector differ explicitly.
    """
    eps = sp.Symbol("eps")
    dim = 4
    k_sch = {
        (0, 1): 1 + eps,
        (0, 2): -sp.Rational(1, 2),
        (0, 3): -sp.Rational(1, 2),
        (1, 2): -sp.Rational(1, 2),
        (1, 3): -sp.Rational(1, 2),
        (2, 3): sp.Integer(1),
    }
    riem, ric, rsc, c2, p2 = _sectional_riemann(k_sch, dim)
    basis4 = _sym_orthonormal_basis(dim)

    def e2_offshell_op(gamma: sp.Matrix) -> sp.Matrix:
        tr_g = sum(gamma[c, c] for c in range(dim))
        tr_pg = sum(ric[c] * gamma[c, c] for c in range(dim))
        out = sp.zeros(dim, dim)
        for a in range(dim):
            for c in range(dim):
                val = 2 * sum(riem[a][p][c][q] * gamma[p, q] for p in range(dim) for q in range(dim))
                val += (ric[a] + ric[c] - rsc) * gamma[a, c]
                if a == c:
                    val += -ric[a] * tr_g + (rsc * tr_g - 2 * tr_pg) / (dim - 2)
                out[a, c] = sp.simplify(val)
        return out

    def e2_lich_op(gamma: sp.Matrix) -> sp.Matrix:
        out = sp.zeros(dim, dim)
        for a in range(dim):
            for c in range(dim):
                val = 2 * sum(riem[a][p][c][q] * gamma[p, q] for p in range(dim) for q in range(dim))
                val -= (ric[a] + ric[c]) * gamma[a, c]
                out[a, c] = sp.simplify(val)
        return out

    e2_off = _matrix_in_basis(e2_offshell_op, basis4)
    e2_lich = _matrix_in_basis(e2_lich_op, basis4)
    e1_ghost = sp.diag(*ric)
    e1_hodge = sp.diag(*[-p for p in ric])

    om1_sq = sp.zeros(dim, dim)
    om2_sq = sp.zeros(len(basis4), len(basis4))
    for a in range(dim):
        for c in range(a + 1, dim):
            kab = k_sch[(a, c)]
            u_ac = sp.zeros(dim, dim)
            u_ac[a, c] = kab
            u_ac[c, a] = -kab
            om1_sq += 2 * (u_ac * u_ac)
            om2_ac = _matrix_in_basis(lambda h, U=u_ac: U * h - h * U, basis4)
            om2_sq += 2 * (om2_ac * om2_ac)

    a4_2_off = gilkey_a4_density(e2_off, om2_sq, 10, rsc, p2, c2)
    a4_2_lich = gilkey_a4_density(e2_lich, om2_sq, 10, rsc, p2, c2)
    a4_1_gh = gilkey_a4_density(e1_ghost, om1_sq, 4, rsc, p2, c2)
    a4_1_h = gilkey_a4_density(e1_hodge, om1_sq, 4, rsc, p2, c2)

    # K_4^{cone} = (2 pi * Area(S^2) / (4 pi)^2) * d(a_4)/d(k01)|_{eps=0} = (1/2) * d(a_4)/d(eps)|_{eps=0}
    def summarize(expr: sp.Expr) -> dict[str, sp.Expr]:
        poly = sp.Poly(sp.expand(expr), eps)
        c0 = poly.nth(0)
        c1 = poly.nth(1)
        c2_eps = poly.nth(2)
        return {
            "a4_poly": sp.expand(expr),
            "a4_at_0": c0,
            "da4_dk01": c1,
            "d2a4_dk01_sq_half": c2_eps,
            "K4_cone": sp.simplify(c1 / 2),
        }

    # Smooth exterior bulk integral: int_{ext} Riem^2 = (4 pi b)(4 pi) int_b^oo (12 b^2/r^4) dr = 64 pi^2
    # At r = b = 1, Riem^2 = 12, so bulk K_4 = (a_4(0) / 12) * 64 pi^2 / (4 pi)^2 = a_4(0) / 3.
    comb_off_gh = sp.simplify(a4_2_off - 2 * a4_1_gh)
    comb_lich_gh = sp.simplify(a4_2_lich - 2 * a4_1_gh)
    comb_lich_h = sp.simplify(a4_2_lich - 2 * a4_1_h)

    return {
        "eps": eps,
        "D2_offshell": summarize(a4_2_off),
        "D2_lichnerowicz": summarize(a4_2_lich),
        "D1_gravity_ghost": summarize(a4_1_gh),
        "D1_hodge_vector": summarize(a4_1_h),
        "graviton_minus_2ghosts_offshell": {
            **summarize(comb_off_gh),
            "K4_bulk": sp.simplify(comb_off_gh.subs(eps, 0) / 3),
        },
        "graviton_minus_2ghosts_lichnerowicz": summarize(comb_lich_gh),
        "graviton_minus_2hodge_lichnerowicz": summarize(comb_lich_h),
    }


# ---------------------------------------------------------------------------
# 5. Unified 4D algebraic decomposition & four-lever Sen matching theorem
# ---------------------------------------------------------------------------


def four_lever_sen_decomposition(
    k4_blunt: Fraction | sp.Rational,
    fm_contact_jump: Fraction | sp.Rational = Fraction(0),
    n_ghost_zero_modes: int = 0,
    ghost_beta: Fraction | sp.Rational = Fraction(3),
    delta_k4_measure: Fraction | sp.Rational = Fraction(0),
    spin_variance_gamma: Fraction | sp.Rational = Fraction(1),
    n_degenerate_spin_dirs: int = 3,
) -> dict[str, sp.Rational]:
    """Exact rational decomposition of 4D c_D, q, c_M (entropy) and W_log = -c_M (effective action).

    All inputs default to the blunt-cone / Dirichlet / matched-measure / nondegenerate-spin branch
    that recovers Sen's mixed-ensemble c_M = +106/45 (and Delta W_log = -(106/45) log(A/G_N)):
      - k4_blunt: blunt-cone local curvature response K_4^{cone} (computed = 212/45)
      - fm_contact_jump: Fursaev-Miele singular-cone non-analytic jump Delta A_{alpha,2}/(4pi)^2
        (0 on blunt-cone / n-fold cover; +2/3 if the C_alpha x S^2 orbifold dipole jump is
        algebraically continued as f(alpha) = alpha*B + C*(1-alpha) + J, for which
        (1 - alpha d_alpha) f|_{alpha=1} = C + J shifts K_4 by +fm_contact_jump and c_M by
        +fm_contact_jump/2; see 2026-12-22 erratum in PROOF.md and Audits 35-36 for the
        sign-convention correction vs. the original subtraction and for the distinct 4D
        Ricci-flat Schwarzschild shift Delta K_4 = -4)
      - n_ghost_zero_modes & ghost_beta: SO(3) Killing ghost zero-mode shift (Audit 28):
        (n_ghost / 2) * (2 - ghost_beta) in log s (0 for Dirichlet n_ghost=0; -3/2 for tangent L^2 n_ghost=3, beta=3)
      - delta_k4_measure: reduced-vs.-covariant measure discrepancy Delta K_4 (Ageev Eq. 281-282)
      - spin_variance_gamma & n_degenerate_spin_dirs: cap spin scaling <J^2> ~ s^gamma
        shifts c_M by -(n_deg / 2) * (gamma - 1) (0 when gamma = 1 per v4 App. D.4 Eq. D.70)
    """
    k4_b = sp.Rational(k4_blunt)
    fm_j = sp.Rational(fm_contact_jump)
    beta_g = sp.Rational(ghost_beta)
    dk4 = sp.Rational(delta_k4_measure)
    gam_s = sp.Rational(spin_variance_gamma)

    # Effective K_4 entering log(b/l_P) under sign-consistent (1 - alpha d_alpha):
    k4_eff = k4_b + fm_j + dk4
    # Convert log(b/l_P) = (1/2) log s; collective radius mode contributes -1/2 log s (v4 Eq. D.62):
    curv_log_s = k4_eff / 2
    radius_log_s = sp.Rational(-1, 2)
    ghost_log_s = sp.Rational(n_ghost_zero_modes, 2) * (2 - beta_g)
    w4 = curv_log_s + radius_log_s + ghost_log_s
    c_d = w4 + 1  # band integral Delta s ~ s_*
    q_val = sp.simplify(2 * c_d / (2 * c_d + 1)) if (2 * c_d + 1) != 0 else sp.zoo
    # Fixed-mass conversion: -1 (divide by Delta s) + 1/2 (Jacobian ds_M/dM ~ sqrt(s_M)) + spin shift:
    spin_log_s = -sp.Rational(n_degenerate_spin_dirs, 2) * (gam_s - 1)
    c_m = c_d - 1 + sp.Rational(1, 2) + spin_log_s
    w_eff_action_log = -c_m  # W = -log Z has coefficient -c_M of log(A/G_N)

    return {
        "K4_eff": k4_eff,
        "curv_log_s": curv_log_s,
        "radius_log_s": radius_log_s,
        "ghost_log_s": ghost_log_s,
        "spin_log_s": spin_log_s,
        "w4": w4,
        "c_D": c_d,
        "q": q_val,
        "c_M": c_m,
        "W_eff_action_log": w_eff_action_log,
    }
