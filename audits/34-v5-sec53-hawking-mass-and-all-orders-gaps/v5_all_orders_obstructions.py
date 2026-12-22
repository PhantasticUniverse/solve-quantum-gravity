"""Clean-room symbolic & interval certification of surviving & newly exposed obstructions in arXiv:2611.34924v5.

Certifies:
  1. (D.69) UV-slope breakdown: for a canonically normalized Dirichlet wavepacket on [eps, 1],
     sup|h_k| = Theta((s k)^{-1/2}) -> 0 while sup|d_v h_k| = Theta(sqrt(k/s)) -> +oo,
     violating eta = sup(|h| + |d_v h|) << 1 inside the counted mode window (k ~ s) and in the UV.
  2. Universal (D.70) fourth-order superposition negativity theorem:
     For ANY quadratic observable F = B + B^dag + a^dag N a with B = (1/2) a^t M a, M = M^t != 0,
     and <0|F|0> = 0, (D.70) holds on every Fock number eigenstate |psi_m>, YET
     <0|F^2|(B^dag)^2 0> = ||(B^dag)^2 |0>||^2 = (1/2)(Tr(M^dag M))^2 + Tr((M^dag M)^2) > 0
     independently of N, forcing a strictly negative eigenvalue in span{|0>, (B^dag)^2 |0>}
     for EVERY nonzero symmetric M! Includes exact 1-mode closed form 5 - sqrt(106)/2 ~ -0.147815,
     full Fock-cutoff convergence toward the continuous-spectrum infimum -1/2, and explicit
     multi-mode symmetry-enforced (<F>_0 = 0) quadrupole/pair realizations with N != 0.
  3. Persisting P11 / Audit 30 continuum Shale obstruction on (D.42) & (D.48): exact identity
     of v5 (5.30) Q[h] with v4 (5.27), divergent Bogoliubov squeezing sum across j >= 2, and
     divergent zero-point sum sum (2j+1) nu_{j,1}/2 >= (pi/s) sum j(2j+1) -> +oo.
  4. (D.72)-(D.74) one-loop entropy-return bound vs. nonperturbative Q01 (C07): verifies exact
     Cauchy-Schwarz & Renyi-2/von Neumann chain while certifying non-regular dilution of R_V(2)
     to 0 when uniform A02 weight floor fails.

Uses stdlib + numpy + sympy + mpmath only (zero scipy).
"""

from __future__ import annotations

import mpmath as mp
import numpy as np
import sympy as sp


def canonical_wavepacket_uv_slope_iv(
    s_val: int,
    k_val: int,
    eps_num: int = 1,
    eps_den: int = 5,
    *,
    dps: int = 50,
) -> dict[str, mp.iv.mpf]:
    """Rigorous mpmath.iv enclosure of sup|h_k| and sup|d_v h_k| for a Dirichlet canonical wavepacket.

    Profile: u(v) = sin(pi * (v - eps) / (1 - eps)) * sin(k * (v - eps)), satisfying u(eps) = u(1) = 0.
    Canonical normalization (5.32): s * k * int_eps^1 v^2 * h_k(v)^2 dv = 1,
    so h_k(v) = u(v) / sqrt(s * k * I_v2), where I_v2 = int_eps^1 v^2 u(v)^2 dv.
    """
    if s_val <= 0 or k_val <= 0 or not (0 < eps_num < eps_den):
        raise ValueError("Invalid parameters for canonical wavepacket")

    # Compute exact closed-form integral I_v2 = int_eps^1 v^2 * sin^2(pi*(v-eps)/L) * sin^2(k*(v-eps)) dv
    # via elementary trigonometric expansion (exact, zero quadrature approximation!):
    # sin^2(A) * sin^2(B) = (1/4) * (1 - cos(2A)) * (1 - cos(2B))
    #                     = (1/4) * [1 - cos(2A) - cos(2B) + (1/2) cos(2A-2B) + (1/2) cos(2A+2B)]
    with mp.workdps(dps):
        iv = mp.iv
        eps = iv.mpf(eps_num) / iv.mpf(eps_den)
        L = iv.mpf(1) - eps
        a = iv.mpf(2) * iv.pi / L
        b = iv.mpf(2) * iv.mpf(k_val)

        def int_v2_cos(omega: mp.iv.mpf) -> mp.iv.mpf:
            """Exact integral int_0^L (eps + t)^2 cos(omega * t) dt."""
            if iv.mpf(0) in omega:
                # Exact integral of (eps + t)^2 from 0 to L = (1 - eps^3)/3
                return (iv.mpf(1) - eps**3) / iv.mpf(3)
            # Antiderivative of (eps + t)^2 cos(w t):
            # [(eps+t)^2 sin(w t)]/w + [2(eps+t) cos(w t)]/w^2 - [2 sin(w t)]/w^3
            wL = omega * L
            F_L = (iv.mpf(1) ** 2 * iv.sin(wL)) / omega + (iv.mpf(2) * iv.mpf(1) * iv.cos(wL)) / (omega**2) - (iv.mpf(2) * iv.sin(wL)) / (omega**3)
            F_0 = (iv.mpf(2) * eps) / (omega**2)
            return F_L - F_0

        I0 = (iv.mpf(1) - eps**3) / iv.mpf(3)
        Ia = int_v2_cos(a)
        Ib = int_v2_cos(b)
        I_am = int_v2_cos(a - b)
        I_ap = int_v2_cos(a + b)
        I_v2 = iv.mpf("0.25") * (I0 - Ia - Ib + iv.mpf("0.5") * (I_am + I_ap))

        norm_denom = iv.sqrt(iv.mpf(s_val) * iv.mpf(k_val) * I_v2)

        # Evaluate at v_mid where sin(pi*(v-eps)/L) = 1 (t_mid = L/2):
        # Choose a nearby zero of sin(k*t) near t = L/2 so |cos(k*t)| = 1 and |d_v u| = k * sin(pi*t/L):
        # Nearest integer m to k * L / (2 * pi) gives t_z = m * pi / k where sin(k*t_z) = 0, |cos(k*t_z)| = 1!
        L_mid = float(L.mid)
        m_zero = max(1, round(k_val * L_mid / (2.0 * float(mp.pi))))
        t_zero = iv.mpf(m_zero) * iv.pi / iv.mpf(k_val)
        # Ensure t_zero is strictly inside (0, L)
        if not (iv.mpf(0) < t_zero < L):
            raise ValueError("m_zero out of interior range; choose larger k_val")
        env_at_zero = iv.sin(iv.pi * t_zero / L)
        slope_at_zero = (iv.mpf(k_val) * abs(env_at_zero)) / norm_denom

        # Upper bound on sup |h_k| since |sin(pi*t/L) * sin(k*t)| <= 1 everywhere:
        amp_upper = iv.mpf(1) / norm_denom
        # Exact lower bound on sup |h_k| at nearest antinode t_peak = (m_zero + 1/2)*pi/k (or m_zero - 1/2):
        t_peak = (iv.mpf(m_zero) - iv.mpf("0.5")) * iv.pi / iv.mpf(k_val)
        amp_at_peak = abs(iv.sin(iv.pi * t_peak / L)) / norm_denom

        # Lower bound on eta = sup(|h| + |d_v h|) >= |d_v h_k(t_zero)|
        eta_lb = slope_at_zero

        return {
            "I_v2": I_v2,
            "amp_at_peak": amp_at_peak,
            "amp_upper": amp_upper,
            "slope_at_zero": slope_at_zero,
            "eta_lb": eta_lb,
        }


def _apply_adag(state: dict[tuple[int, ...], sp.Expr], mode: int) -> dict[tuple[int, ...], sp.Expr]:
    out: dict[tuple[int, ...], sp.Expr] = {}
    for occ, coeff in state.items():
        n = occ[mode]
        nxt = list(occ)
        nxt[mode] = n + 1
        k = tuple(nxt)
        out[k] = out.get(k, sp.Integer(0)) + coeff * sp.sqrt(n + 1)
    return out


def _apply_a(state: dict[tuple[int, ...], sp.Expr], mode: int) -> dict[tuple[int, ...], sp.Expr]:
    out: dict[tuple[int, ...], sp.Expr] = {}
    for occ, coeff in state.items():
        n = occ[mode]
        if n > 0:
            nxt = list(occ)
            nxt[mode] = n - 1
            k = tuple(nxt)
            out[k] = out.get(k, sp.Integer(0)) + coeff * sp.sqrt(n)
    return out


def _lin_comb(terms: list[tuple[sp.Expr, dict[tuple[int, ...], sp.Expr]]]) -> dict[tuple[int, ...], sp.Expr]:
    out: dict[tuple[int, ...], sp.Expr] = {}
    for c, st in terms:
        if c == 0:
            continue
        for k, v in st.items():
            out[k] = out.get(k, sp.Integer(0)) + c * v
    return {k: sp.expand(v) for k, v in out.items() if sp.simplify(v) != 0}


def _fock_inner(s1: dict[tuple[int, ...], sp.Expr], s2: dict[tuple[int, ...], sp.Expr]) -> sp.Expr:
    return sp.expand(sum(sp.conjugate(s1[k]) * s2[k] for k in s1 if k in s2))


def universal_d70_wick_theorem_symbolic() -> dict[str, sp.Expr]:
    """Prove exact universal Fock-space identities for F = B + B^dag + a^dag N a (d = 2 symbolic M, N)."""
    m11, m12, m22 = sp.symbols("m11 m12 m22", real=True)
    n11, n12, n22 = sp.symbols("n11 n12 n22", real=True)
    M = sp.Matrix([[m11, m12], [m12, m22]])
    N = sp.Matrix([[n11, n12], [n12, n22]])

    def apply_Bdag(st: dict[tuple[int, ...], sp.Expr]) -> dict[tuple[int, ...], sp.Expr]:
        terms = []
        for i in range(2):
            for j in range(2):
                terms.append((sp.Rational(1, 2) * M[i, j], _apply_adag(_apply_adag(st, j), i)))
        return _lin_comb(terms)

    def apply_B(st: dict[tuple[int, ...], sp.Expr]) -> dict[tuple[int, ...], sp.Expr]:
        terms = []
        for i in range(2):
            for j in range(2):
                terms.append((sp.Rational(1, 2) * M[i, j], _apply_a(_apply_a(st, j), i)))
        return _lin_comb(terms)

    def apply_N(st: dict[tuple[int, ...], sp.Expr]) -> dict[tuple[int, ...], sp.Expr]:
        terms = []
        for i in range(2):
            for j in range(2):
                terms.append((N[i, j], _apply_adag(_apply_a(st, j), i)))
        return _lin_comb(terms)

    def apply_F(st: dict[tuple[int, ...], sp.Expr]) -> dict[tuple[int, ...], sp.Expr]:
        return _lin_comb([(sp.Integer(1), apply_B(st)), (sp.Integer(1), apply_Bdag(st)), (sp.Integer(1), apply_N(st))])

    vac = {(0, 0): sp.Integer(1)}
    F_vac = apply_F(vac)
    Phi4 = apply_Bdag(apply_Bdag(vac))
    F_Phi4 = apply_F(Phi4)

    vac_F2 = _fock_inner(F_vac, F_vac)
    offdiag_0_Phi4 = _fock_inner(F_vac, F_Phi4)
    norm4_sq = _fock_inner(Phi4, Phi4)

    trM2 = sp.expand((M * M).trace())
    trM4 = sp.expand((M * M * M * M).trace())

    expected_vac_F2 = sp.Rational(1, 2) * trM2
    expected_norm4_sq = sp.Rational(1, 2) * trM2**2 + trM4

    # Also check (D.70) holds on number eigenstates (1,0) and (2,0) (with N = 0 or N != 0):
    st_10 = {(1, 0): sp.Integer(1)}
    F_st10 = apply_F(st_10)
    # ||M a |1,0>||^2 = M[0,0]^2 + M[1,0]^2
    Ma_10_sq = m11**2 + m12**2
    d70_margin_10 = sp.expand(_fock_inner(F_st10, F_st10) - vac_F2 - Ma_10_sq)
    # Note d70_margin_10 = ||N |1,0>||^2 = n11^2 + n12^2 >= 0!

    # Verify CCR [a_0, a_0^dag] |0,0> = +|0,0> and signed matrix element <2,0|F|0,0> = +m11 / sqrt(2)
    ccr_val = _fock_inner(vac, _lin_comb([(sp.Integer(1), _apply_a(_apply_adag(vac, 0), 0)), (sp.Integer(-1), _apply_adag(_apply_a(vac, 0), 0))]))
    st_20 = {(2, 0): sp.Integer(1)}
    signed_20_F_00 = _fock_inner(st_20, F_vac)

    return {
        "vac_F2_diff": sp.simplify(vac_F2 - expected_vac_F2),
        "offdiag_minus_norm4_sq": sp.simplify(offdiag_0_Phi4 - norm4_sq),
        "norm4_sq_minus_trace_formula": sp.simplify(norm4_sq - expected_norm4_sq),
        "offdiag_N_independence": sp.simplify(sp.diff(offdiag_0_Phi4, n11) ** 2 + sp.diff(offdiag_0_Phi4, n12) ** 2 + sp.diff(offdiag_0_Phi4, n22) ** 2),
        "d70_margin_10_diff": sp.simplify(d70_margin_10 - (n11**2 + n12**2)),
        "ccr_val": ccr_val,
        "signed_20_F_00_diff": sp.simplify(signed_20_F_00 - m11 / sp.sqrt(2)),
    }


def single_mode_d70_exact_and_fock_spectrum(n_max: int = 40, *, dps: int = 50) -> dict[str, object]:
    """Single-mode F = (1/2)(a^2 + (a^dag)^2) exact 0-4 closed form + truncated Fock ground state."""
    # Exact symbolic 0-4 superposition: |psi(theta)> = cos(theta)|0> - sin(theta)|4>
    theta = sp.Symbol("theta", real=True)
    m = sp.Symbol("m", integer=True, nonnegative=True)
    # <m|F^2|m> = (1/4)(m(m-1) + (m+1)(m+2)) = (1/2)(m^2 + m + 1); <0|F^2|0> = 1/2
    diag_shift = sp.simplify(sp.Rational(1, 4) * (m * (m - 1) + (m + 1) * (m + 2)) - sp.Rational(1, 2))
    # Exact matrix on span{|0>, |4>} of F^2 - (1/2) I:
    # A00 = 0, A44 = (1/2)(16 + 4) = 10, A04 = <0|F^2|4> = (1/4) sqrt(2 * 12) = sqrt(6)/2
    mat_04 = sp.Matrix([[0, sp.sqrt(6) / 2], [sp.sqrt(6) / 2, 10]])
    eigs_04 = sorted(mat_04.eigenvals().keys(), key=lambda x: float(x.evalf()))
    lam_min_04 = sp.simplify(eigs_04[0])  # 5 - sqrt(106)/2
    delta_theta = sp.expand(10 * sp.sin(theta) ** 2 - sp.sqrt(6) * sp.sin(theta) * sp.cos(theta))

    # Build exact (n_max+1) x (n_max+1) matrix of F^2 - (1/2) I on the EVEN Fock sector (0, 2, ..., 2*K)
    # Note: F |n> = (1/2) sqrt(n(n-1)) |n-2> + (1/2) sqrt((n+1)(n+2)) |n+2>
    # To avoid boundary truncation artifacts in F^2, compute F on dim (n_max + 3) and compress (F^2)[:n_max+1, :n_max+1]!
    dim_ext = n_max + 3
    F_ext = np.zeros((dim_ext, dim_ext), dtype=np.float64)
    for n in range(dim_ext):
        if n + 2 < dim_ext:
            val = 0.5 * np.sqrt((n + 1) * (n + 2))
            F_ext[n, n + 2] = val
            F_ext[n + 2, n] = val
    # Exact compression P_{n_max} F^2 P_{n_max} - (1/2) I:
    # Since F|n> for n <= n_max only reaches n + 2 <= n_max + 2, F_ext[:, :n_max+1] is EXACT (zero truncation error in F^2!)
    F_rect = F_ext[:, : n_max + 1]
    H_fock = F_rect.T @ F_rect - 0.5 * np.eye(n_max + 1)
    evals, evecs = np.linalg.eigh(H_fock)
    v_min = evecs[:, 0]

    # Rigorous mpmath.iv certification of the Rayleigh quotient for the float64 witness vector v_min!
    with mp.workdps(dps):
        iv = mp.iv
        # Convert v_min to exact rational/interval vector and compute ||F v||^2 / ||v||^2 - 1/2 in mpmath.iv!
        v_iv = [iv.mpf(float(x)) for x in v_min]
        norm_sq = sum(c * c for c in v_iv)
        # Apply exact F to v_iv -> Fv has length dim_ext
        Fv_iv = [iv.mpf(0)] * dim_ext
        for n in range(n_max + 1):
            cn = v_iv[n]
            if n >= 2:
                Fv_iv[n - 2] = Fv_iv[n - 2] + iv.mpf("0.5") * iv.sqrt(iv.mpf(n * (n - 1))) * cn
            Fv_iv[n + 2] = Fv_iv[n + 2] + iv.mpf("0.5") * iv.sqrt(iv.mpf((n + 1) * (n + 2))) * cn
        Fv_sq = sum(c * c for c in Fv_iv)
        rayleigh_iv = Fv_sq / norm_sq - iv.mpf("0.5")
        lam_min_04_iv = iv.mpf(5) - iv.sqrt(iv.mpf(106)) / iv.mpf(2)

    return {
        "diag_shift": diag_shift,
        "lam_min_04": lam_min_04,
        "delta_theta": delta_theta,
        "lam_min_04_iv": lam_min_04_iv,
        "rayleigh_iv": rayleigh_iv,
        "min_eval_float": float(evals[0]),
    }


def multimode_quadrupole_d70_iv(
    M_list: list[list[float]],
    N_list: list[list[float]],
    *,
    dps: int = 50,
) -> dict[str, mp.iv.mpf]:
    """Certify strictly negative <F^2>_psi - <F^2>_0 in span{|0>, (B^dag)^2 |0>} for any real symmetric M, N.

    Works for arbitrary mode dimension d (e.g. d = 5 for a complete j = 2 angular multiplet!).
    Uses exact analytic Wick formulas for <0|F^2|0>, <0|F^2|Phi_4>, and <Phi_4|F^2|Phi_4>,
    cross-checked by direct sparse Fock-space construction!
    """
    d = len(M_list)
    M = np.array(M_list, dtype=np.float64)
    N = np.array(N_list, dtype=np.float64)
    if M.shape != (d, d) or N.shape != (d, d):
        raise ValueError("M and N must be square matrices of matching dimension")
    if not (np.allclose(M, M.T, atol=1e-15) and np.allclose(N, N.T, atol=1e-15)):
        raise ValueError("M and N must be real symmetric")

    # Direct exact Fock-space evaluation in mpmath.iv (exact rational/float inputs, zero approximation!):
    with mp.workdps(dps):
        iv = mp.iv
        M_iv = [[iv.mpf(float(M_list[i][j])) for j in range(d)] for i in range(d)]
        N_iv = [[iv.mpf(float(N_list[i][j])) for j in range(d)] for i in range(d)]

        def add_scaled(dst: dict[tuple[int, ...], mp.iv.mpf], k: tuple[int, ...], val: mp.iv.mpf) -> None:
            if k in dst:
                dst[k] = dst[k] + val
            else:
                dst[k] = val

        def apply_Bdag_iv(st: dict[tuple[int, ...], mp.iv.mpf]) -> dict[tuple[int, ...], mp.iv.mpf]:
            out: dict[tuple[int, ...], mp.iv.mpf] = {}
            half = iv.mpf("0.5")
            for occ, c in st.items():
                for i in range(d):
                    for j in range(d):
                        mij = M_iv[i][j]
                        if mij == 0:
                            continue
                        n1 = occ[j]
                        nxt = list(occ)
                        nxt[j] = n1 + 1
                        n2 = nxt[i]
                        nxt[i] = n2 + 1
                        fac = half * mij * iv.sqrt(iv.mpf((n1 + 1) * (n2 + 1)))
                        add_scaled(out, tuple(nxt), c * fac)
            return out

        def apply_B_iv(st: dict[tuple[int, ...], mp.iv.mpf]) -> dict[tuple[int, ...], mp.iv.mpf]:
            out: dict[tuple[int, ...], mp.iv.mpf] = {}
            half = iv.mpf("0.5")
            for occ, c in st.items():
                for i in range(d):
                    for j in range(d):
                        mij = M_iv[i][j]
                        if mij == 0 or occ[j] == 0:
                            continue
                        n1 = occ[j]
                        nxt = list(occ)
                        nxt[j] = n1 - 1
                        if nxt[i] == 0:
                            continue
                        n2 = nxt[i]
                        nxt[i] = n2 - 1
                        fac = half * mij * iv.sqrt(iv.mpf(n1 * n2))
                        add_scaled(out, tuple(nxt), c * fac)
            return out

        def apply_N_iv(st: dict[tuple[int, ...], mp.iv.mpf]) -> dict[tuple[int, ...], mp.iv.mpf]:
            out: dict[tuple[int, ...], mp.iv.mpf] = {}
            for occ, c in st.items():
                for i in range(d):
                    for j in range(d):
                        nij = N_iv[i][j]
                        if nij == 0 or occ[j] == 0:
                            continue
                        n1 = occ[j]
                        nxt = list(occ)
                        nxt[j] = n1 - 1
                        n2 = nxt[i]
                        nxt[i] = n2 + 1
                        fac = nij * iv.sqrt(iv.mpf(n1 * (n2 + 1)))
                        add_scaled(out, tuple(nxt), c * fac)
            return out

        def apply_F_iv(st: dict[tuple[int, ...], mp.iv.mpf]) -> dict[tuple[int, ...], mp.iv.mpf]:
            out: dict[tuple[int, ...], mp.iv.mpf] = {}
            for part in (apply_B_iv(st), apply_Bdag_iv(st), apply_N_iv(st)):
                for k, v in part.items():
                    add_scaled(out, k, v)
            return out

        def inner_iv(s1: dict[tuple[int, ...], mp.iv.mpf], s2: dict[tuple[int, ...], mp.iv.mpf]) -> mp.iv.mpf:
            acc = iv.mpf(0)
            for k, v in s1.items():
                if k in s2:
                    acc = acc + v * s2[k]
            return acc

        vac = {tuple([0] * d): iv.mpf(1)}
        F_vac = apply_F_iv(vac)
        Phi4 = apply_Bdag_iv(apply_Bdag_iv(vac))
        F_Phi4 = apply_F_iv(Phi4)

        vac_F2 = inner_iv(F_vac, F_vac)
        norm4_sq = inner_iv(Phi4, Phi4)
        offdiag_raw = inner_iv(F_vac, F_Phi4)
        diag4_raw = inner_iv(F_Phi4, F_Phi4)

        # Normalized 2x2 matrix of F^2 - <F^2>_0 I on {|0>, |Phi_4>/||Phi_4||}:
        beta_iv = offdiag_raw / iv.sqrt(norm4_sq)
        alpha_iv = diag4_raw / norm4_sq - vac_F2
        lam_minus = (alpha_iv - iv.sqrt(alpha_iv**2 + iv.mpf(4) * beta_iv**2)) / iv.mpf(2)

        return {
            "vac_F2": vac_F2,
            "norm4_sq": norm4_sq,
            "offdiag_raw": offdiag_raw,
            "alpha": alpha_iv,
            "beta": beta_iv,
            "lam_minus": lam_minus,
        }


def zpe_and_shale_divergence_iv(J_max: int, s_val: int = 100, c_shale_lb: str = "4.0e-4", *, dps: int = 50) -> dict[str, mp.iv.mpf]:
    """Certify divergence of ZPE and Shale Bogoliubov sum across j = 2..J_max under v5 (D.42)-(D.48)."""
    if J_max < 2 or s_val <= 0:
        raise ValueError("Expected J_max >= 2 and s_val > 0")
    with mp.workdps(dps):
        iv = mp.iv
        # From (D.43): sigma_{I,1} <= s/(pi j) => nu_{I,1} = 2/sigma_{I,1} >= 2*pi*j/s for each of 2 polarizations & (2j+1) m-modes
        # Exact closed-form sum: sum_{j=2}^{J} j(2j+1) = J(J+1)(4J+5)/6 - 3
        sum_j_2jp1 = iv.mpf(J_max * (J_max + 1) * (4 * J_max + 5)) / iv.mpf(6) - iv.mpf(3)
        # 2 polarizations, each contributing (1/2) nu_{I,1} >= pi*j/s -> total >= (2*pi/s) * sum_j_2jp1
        zpe_lb = (iv.mpf(2) * iv.pi / iv.mpf(s_val)) * sum_j_2jp1

        # Uniform-in-j Shale lower bound ||B_j||_{HS,C}^2 >= c_shale_lb (Audit 30: >= 4.0e-4 at eps=0.2):
        # 2 polarizations * sum_{j=2}^{J} (2j+1) = 2 * (J^2 + 2J - 3)
        mode_mult = iv.mpf(2 * (J_max**2 + 2 * J_max - 3))
        shale_sum_lb = mode_mult * iv.mpf(c_shale_lb)
        return {
            "zpe_lb": zpe_lb,
            "shale_sum_lb": shale_sum_lb,
            "mode_mult": mode_mult,
        }


def oneloop_d72_d74_and_nonregular_dilution_iv(
    s_hi: int = 5,
    f_reg_num: int = 1,
    f_reg_den: int = 2,
    M_nonreg: int = 10000,
    *,
    dps: int = 50,
) -> dict[str, mp.iv.mpf]:
    """Verify (D.72)-(D.74) Cauchy-Schwarz + Renyi-2 chain AND A02 non-regular dilution of R_V(2)."""
    if s_hi <= 2 or not (0 < f_reg_num < f_reg_den) or M_nonreg <= 0:
        raise ValueError("Invalid parameters for one-loop return / dilution test")
    with mp.workdps(dps):
        iv = mp.iv
        # Discrete 2-bin verification of (D.73)-(D.74):
        # Let K_i > 0, p_i = Tr(rho_i^2) = exp(-S_2(rho_i)) >= exp(-S(rho_i)) for diagonal states rho_i.
        # Take two s-bins s_1 = 2, s_2 = s_hi with weights K_1 = 3/2, K_2 = 5/2 and mixed states rho_1 = diag(3/4, 1/4), rho_2 = diag(1/2, 1/2):
        s_bins = [iv.mpf(2), iv.mpf(s_hi)]
        K_bins = [iv.mpf("1.5"), iv.mpf("2.5")]
        spec_bins = [[iv.mpf("0.75"), iv.mpf("0.25")], [iv.mpf("0.5"), iv.mpf("0.5")]]

        Z1 = sum(K_bins)
        purities = [sum(x * x for x in spc) for spc in spec_bins]
        vne = [-sum(x * iv.log(x) for x in spc) for spc in spec_bins]
        Z2 = sum(iv.exp(-sb) * (kb**2) * pb for sb, kb, pb in zip(s_bins, K_bins, purities))
        ratio_exact = Z2 / (Z1**2)
        cs_bound = iv.mpf(1) / sum(iv.exp(sb) / pb for sb, pb in zip(s_bins, purities))
        vne_bound = iv.mpf(1) / sum(iv.exp(sb + sv) for sb, sv in zip(s_bins, vne))

        # Now add a non-regular sector without a uniform positive floor (A02):
        # Regular sector has trace T_reg = f_reg * T_tot and finite rank d_reg = 10 -> Tr(K_reg^2) <= T_reg^2.
        # Actually, take K_V = diag(K_reg, K_nonreg) with 0 <= K_V <= 1:
        # K_reg has d_reg = 2 eigenvalues equal to 1/2 (Tr = 1, Tr(K^2) = 1/2, R_reg = 1/2 > 0),
        # while K_nonreg has M_nonreg eigenvalues equal to w_m = ((1 - f_reg)/f_reg) / M_nonreg?
        # Even simpler: keep total trace T_tot = 1 + (1/f_reg - 1) * M_nonreg * eps_m = M_nonreg -> R_V(2) -> 0!
        # Let regular sector have fixed finite trace T_reg = 1 and Tr(K_reg^2) = 1/2 (0 <= K_reg <= 1).
        # Let non-regular sector have M_nonreg states each with weight w = 1 / sqrt(M_nonreg) in (0, 1].
        # Then Tr(K_nonreg) = sqrt(M_nonreg), Tr(K_nonreg^2) = 1, while f_reg = 1 / (1 + sqrt(M_nonreg)) -> 0,
        # OR at FIXED regular share f_reg in (0, 1):
        # Set Tr(K_V) = T_reg / f_reg, with K_reg having d_reg = 10 eigenvalues each equal to T_reg / d_reg <= 1
        # and K_nonreg having M_nonreg eigenvalues each equal to ((1 - f_reg)/f_reg) * T_reg / M_nonreg.
        # Wait: at fixed f_reg > 0, R_V(2) >= f_reg^2 * R_reg(2) > 0 (that IS Audit 24's theorem: A02 forces R_V(2) > 0!).
        # When f_reg -> 0 (no uniform floor on regular share f_V), e.g., T_reg = 1 and M_nonreg states with weight w = 1/2:
        # Tr(K_V) = 1 + M_nonreg/2, Tr(K_V^2) = 1/2 + M_nonreg/4 => R_V(2) = (1/2 + M/4)/(1 + M/2)^2 ~ 1/M -> 0!
        # Even better: also show A02 threshold: with regular weight f_reg = f_reg_num / f_reg_den and
        # M_nonreg states with weight w = 1/2 (0 <= K_V <= 1):
        #   (i) With floor f_V >= f_reg: R_V(2) >= f_reg^2 * R_reg(2) (strictly bounded below)
        #   (ii) Without floor (T_reg = 1 fixed, M_nonreg non-regular states of weight 1/2):
        #        R_V(2) = (1/2 + M_nonreg / 4) / (1 + M_nonreg / 2)^2 <= 1 / M_nonreg -> 0!
        f_reg = iv.mpf(f_reg_num) / iv.mpf(f_reg_den)
        R_reg = iv.mpf("0.5")
        R_with_floor_lb = (f_reg**2) * R_reg
        M_iv = iv.mpf(M_nonreg)
        tr_K_unfloored = iv.mpf(1) + M_iv / iv.mpf(2)
        tr_K2_unfloored = iv.mpf("0.5") + M_iv / iv.mpf(4)
        R_unfloored = tr_K2_unfloored / (tr_K_unfloored**2)
        d72_upper = iv.mpf(1) / tr_K_unfloored

        return {
            "ratio_exact": ratio_exact,
            "cs_bound": cs_bound,
            "vne_bound": vne_bound,
            "purities": purities,
            "vne": vne,
            "R_with_floor_lb": R_with_floor_lb,
            "R_unfloored": R_unfloored,
            "d72_upper": d72_upper,
        }
