"""Part II: Multi-mode Strong Gaussian Product Inequality (arXiv:2609.20234v1) and J05 pincer.

Certifies:
  1. The Ouimet-Greaves (arXiv:2609.20234v1, Thm. 1) orthant-branch orthogonal matrix
     U_{b, S} = sqrt(w_b) sqrt(det(R_SS) / c_S) prod_{i in S} d_{b, i}, verifying
     U U^T = U^T U = I_{2^n}, sum_b w_b = 1, sum_b w_b d_b d_b^T = diag(c), and strict
     Jensen excess on the inverse-square Gaussian kernel K_R(c) > exp(-sum c_i) iff R != I.
  2. Exact-rational Hafnian / Wick certification (2609.20234v1 Cor. 4) on correlated
     null-cone covariance matrices (exact equality iff diagonal, strict inequality when
     correlated), plus Rényi-D_2 total-correlation certificates (Cor. 6).
  3. Fractional-exponent Strong GPI via Nabeya's exact _2F_1 formula in mpmath,
     multi-mode logarithmic variance inequality Var(sum a_i log|X_i|) >= (pi^2/8) sum a_i^2
     (Cor. 5), and the correlated exponential focusing product inequality
       E[exp(sum c_i X_i^2)] = det(I - 2 C^{1/2} Sigma C^{1/2})^{-1/2}
                              >= prod_i (1 - 2 c_i Sigma_{ii})^{-1/2}.
  4. Quantitative J05 compactness-vs-escape pincer under arXiv:2611.34924v4 Sec. 5.3 /
     App. D.3 Weyl growth nu_i >= c_0 i^{1/3} / s (and Ageev arXiv:2612.15375v1 D = 4,5,6
     exponents 3/4, 4/5, 5/6): normal-ordered finite entropy vs. divergent unsubtracted
     zero-point energy E_vac(N) > (3 c_0 / (8 s)) N^{4/3} -> +infinity, exact empty-window
     cutoff N_empty(Q_*, s), and sharp mpmath.iv J05 pincer coupling locking A03 vs A05.
"""

from __future__ import annotations

from fractions import Fraction
import itertools
import math
from typing import Sequence

import mpmath as mp


# ---------------------------------------------------------------------------
# 1. Ouimet-Greaves (arXiv:2609.20234v1 Thm. 1) orthant-branch engine
# ---------------------------------------------------------------------------

def _mp_det(mat: mp.matrix) -> mp.mpf:
    """High-precision determinant of a small mpmath matrix (0x0 -> 1)."""
    n = mat.rows
    if n == 0:
        return mp.mpf(1)
    return mp.det(mat)


def _solve_orthant_branch(
    R: mp.matrix,
    c_vec: Sequence[mp.mpf],
    y_vec: Sequence[mp.mpf],
    signs: Sequence[int],
    max_iter: int = 80,
) -> mp.matrix:
    """Solve c_i / d_i - (R d)_i = y_i inside the open orthant sign(d_i) = signs[i].

    Minimizes the strictly convex objective
      W_y(d) = (1/2) d^T R d + y^T d - sum_i c_i log(|d_i|)
    using damped Newton steps that preserve the open orthant strictly.
    """
    n = len(c_vec)
    d = mp.matrix([mp.mpf(s) * mp.sqrt(c_vec[i]) for i, s in enumerate(signs)])

    def obj(dv: mp.matrix) -> mp.mpf:
        Rd = R * dv
        val = mp.mpf(0)
        for i in range(n):
            val += mp.mpf("0.5") * dv[i] * Rd[i] + y_vec[i] * dv[i] - c_vec[i] * mp.log(abs(dv[i]))
        return val

    for _ in range(max_iter):
        Rd = R * d
        grad = mp.matrix([Rd[i] + y_vec[i] - c_vec[i] / d[i] for i in range(n)])
        if max(abs(grad[i]) for i in range(n)) < mp.mpf("1e-42"):
            break
        H = R.copy()
        for i in range(n):
            H[i, i] += c_vec[i] / (d[i] * d[i])
        step = -mp.lu_solve(H, grad)
        # Backtracking line search keeping sign(d_i + alpha * step_i) == signs[i].
        alpha = mp.mpf(1)
        cur_val = obj(d)
        while True:
            cand = d + alpha * step
            in_orthant = all(cand[i] * signs[i] > 0 for i in range(n))
            if in_orthant and obj(cand) <= cur_val:
                d = cand
                break
            alpha *= mp.mpf("0.5")
            if alpha < mp.mpf("1e-35"):
                break
    return d


def ouimet_greaves_orthant_certificate(
    R_rows: Sequence[Sequence[Fraction]],
    c_vals: Sequence[Fraction],
    y_vals: Sequence[Fraction],
    dps: int = 55,
) -> dict[str, object]:
    """Certify Ouimet-Greaves 2^n x 2^n orthogonal matrix U and strict Jensen kernel excess.

    For positive-definite correlation matrix R (R_ii = 1), c > 0, y in R^n:
      - Solves all 2^n orthant branches d_b(y) of c_i / d_{b,i} - (R d_b)_i = y_i,
      - Computes Jacobian weights w_b = det(I + R diag(d_{b,i}^2 / c_i))^{-1},
      - Forms U_{b, S} = sqrt(w_b) sqrt(det(R_SS) / c_S) prod_{i in S} d_{b, i},
      - Verifies ||U U^T - I||_inf, ||U^T U - I||_inf, sum_b w_b == 1,
        sum_b w_b d_b d_b^T == diag(c), and the pointwise Jensen integrand
        J(y) = sum_b w_b exp(-(1/2) d_b^T (I - R) d_b) >= 1 (strictly > 1 when R != I).
    """
    with mp.workdps(dps):
        n = len(R_rows)
        R = mp.matrix([[mp.mpf(v.numerator) / mp.mpf(v.denominator) for v in row] for row in R_rows])
        c_vec = [mp.mpf(v.numerator) / mp.mpf(v.denominator) for v in c_vals]
        y_vec = [mp.mpf(v.numerator) / mp.mpf(v.denominator) for v in y_vals]
        # Verify unit diagonal and strict positive definiteness via exact rational LDL^T!
        from certified_linalg import certify_rational_spd

        for i in range(n):
            if R_rows[i][i] != 1:
                raise ValueError("Correlation matrix R must have unit diagonal")
        try:
            spd_r = certify_rational_spd(R_rows)
        except ValueError as exc:
            raise ValueError("Correlation matrix R must be strictly positive definite") from exc
        if not spd_r["certified"]:
            raise ValueError("Correlation matrix R must be strictly positive definite")

        orthants = list(itertools.product((-1, 1), repeat=n))
        subsets: list[tuple[int, ...]] = []
        for k in range(n + 1):
            subsets.extend(itertools.combinations(range(n), k))
        dim = 1 << n
        assert len(orthants) == dim and len(subsets) == dim

        # Precompute sqrt(det(R_SS) / c_S) for every subset S.
        sub_factor: list[mp.mpf] = []
        for S in subsets:
            if not S:
                sub_factor.append(mp.mpf(1))
            else:
                R_SS = mp.matrix([[R[i, j] for j in S] for i in S])
                c_S = mp.mpf(1)
                for i in S:
                    c_S *= c_vec[i]
                sub_factor.append(mp.sqrt(_mp_det(R_SS) / c_S))

        branches: list[mp.matrix] = []
        weights: list[mp.mpf] = []
        max_branch_res = mp.mpf(0)
        I_n = mp.eye(n)
        for signs in orthants:
            db = _solve_orthant_branch(R, c_vec, y_vec, signs)
            Rd = R * db
            res = max(abs(c_vec[i] / db[i] - Rd[i] - y_vec[i]) for i in range(n))
            if res > max_branch_res:
                max_branch_res = res
            M = I_n.copy()
            for i in range(n):
                for j in range(n):
                    M[i, j] += R[i, j] * (db[j] * db[j] / c_vec[j])
            wb = mp.mpf(1) / _mp_det(M)
            branches.append(db)
            weights.append(wb)

        # Assemble 2^n x 2^n matrix U_{b, S}.
        U = mp.matrix(dim, dim)
        for bi, (db, wb) in enumerate(zip(branches, weights)):
            sw = mp.sqrt(wb)
            for si, S in enumerate(subsets):
                prod_d = mp.mpf(1)
                for i in S:
                    prod_d *= db[i]
                U[bi, si] = sw * sub_factor[si] * prod_d

        UUt = U * U.T
        UtU = U.T * U
        I_dim = mp.eye(dim)
        orth_err_rows = max(abs(UUt[i, j] - I_dim[i, j]) for i in range(dim) for j in range(dim))
        orth_err_cols = max(abs(UtU[i, j] - I_dim[i, j]) for i in range(dim) for j in range(dim))

        sum_w = sum(weights, mp.mpf(0))
        cov_err = mp.mpf(0)
        for i in range(n):
            for j in range(n):
                entry = sum(weights[bi] * branches[bi][i] * branches[bi][j] for bi in range(dim))
                target = c_vec[i] if i == j else mp.mpf(0)
                err = abs(entry - target)
                if err > cov_err:
                    cov_err = err

        # Pointwise Jensen integrand J(y) = sum_b w_b exp(-(1/2) d_b^T (I - R) d_b).
        I_minus_R = I_n - R
        weighted_quad = mp.mpf(0)
        jensen_lhs = mp.mpf(0)
        for bi, (db, wb) in enumerate(zip(branches, weights)):
            quad = (db.T * (I_minus_R * db))[0]
            weighted_quad += wb * quad
            jensen_lhs += wb * mp.exp(-mp.mpf("0.5") * quad)
        jensen_rhs = mp.exp(-mp.mpf("0.5") * weighted_quad)

        return {
            "dim_U": dim,
            "max_branch_residual": float(max_branch_res),
            "orth_err_rows": float(orth_err_rows),
            "orth_err_cols": float(orth_err_cols),
            "sum_weights_err": float(abs(sum_w - 1)),
            "branch_cov_err": float(cov_err),
            "weighted_quad_err": float(abs(weighted_quad)),
            "jensen_lhs": float(jensen_lhs),
            "jensen_rhs": float(jensen_rhs),
            "jensen_excess": float(jensen_lhs - jensen_rhs),
            "all_weights_positive": all(w > 0 for w in weights),
        }


# ---------------------------------------------------------------------------
# 2. Exact-rational Hafnian / Wick engine & Renyi-D_2 certificate
# ---------------------------------------------------------------------------

def exact_hafnian_rational(matrix: Sequence[Sequence[Fraction]]) -> Fraction:
    """Compute exact Hafnian of an even-dimensional symmetric rational matrix.

    Uses exact memoized bitmask recursion over perfect matchings (always pairing the
    lowest unset vertex i with each unset vertex j > i), with zero rounding error.
    """
    n = len(matrix)
    if n == 0:
        return Fraction(1)
    if n % 2 != 0:
        raise ValueError("Hafnian requires an even-dimensional symmetric matrix")
    A = [[v if isinstance(v, Fraction) else Fraction(v) for v in row] for row in matrix]
    memo: dict[int, Fraction] = {0: Fraction(1)}

    def solve(mask: int) -> Fraction:
        if mask in memo:
            return memo[mask]
        # Lowest set bit index i:
        lsb = mask & -mask
        i = lsb.bit_length() - 1
        rem = mask ^ lsb
        total = Fraction(0)
        cur = rem
        while cur:
            bit_j = cur & -cur
            j = bit_j.bit_length() - 1
            cur ^= bit_j
            w = A[i][j]
            if w != 0:
                total += w * solve(rem ^ bit_j)
        memo[mask] = total
        return total

    return solve((1 << n) - 1)


def _double_factorial_odd(m: int) -> int:
    """Return (2m - 1)!! for integer m >= 0 (with (-1)!! = 1)."""
    prod = 1
    for k in range(1, 2 * m, 2):
        prod *= k
    return prod


def certify_strong_gpi_hafnian(
    sigma: Sequence[Sequence[Fraction]],
    half_exponents: Sequence[int],
) -> dict[str, object]:
    """Certify Strong GPI Cor. 4 (2609.20234v1) and Cor. 6 (Renyi D_2) in exact rationals.

    Computes:
      E[prod_{i=1}^n X_i^{2 m_i}] = haf(Sigma[2m])   vs.   prod_{i=1}^n (2 m_i - 1)!! Sigma_{ii}^{m_i},
    and the exact Strong-GPI ratio M_R(2m) = LHS / RHS >= 1 (strictly > 1 iff Sigma is
    non-diagonal with positive variances), plus the Renyi-2 total-correlation lower bound
      D_2(P || Q) >= log(1 + (M_R - 1)^2 / (prod_i [(4 m_i - 1)!! / ((2 m_i - 1)!!)^2] - 1)).
    """
    n = len(sigma)
    if len(half_exponents) != n:
        raise ValueError("half_exponents length must match covariance dimension")
    S = [[v if isinstance(v, Fraction) else Fraction(v) for v in row] for row in sigma]
    indices: list[int] = []
    for i, mi in enumerate(half_exponents):
        if mi < 1:
            raise ValueError("Each half-exponent m_i must be >= 1")
        indices.extend([i] * (2 * mi))
    rep_mat = [[S[a][b] for b in indices] for a in indices]
    lhs = exact_hafnian_rational(rep_mat)
    rhs = Fraction(1)
    var_denom_prod = Fraction(1)
    for i, mi in enumerate(half_exponents):
        df_m = _double_factorial_odd(mi)
        df_2m = _double_factorial_odd(2 * mi)
        rhs *= Fraction(df_m) * (S[i][i] ** mi)
        var_denom_prod *= Fraction(df_2m, df_m * df_m)
    is_diag = all(S[i][j] == 0 for i in range(n) for j in range(n) if i != j)
    ratio = lhs / rhs if rhs > 0 else Fraction(0)
    excess = lhs - rhs
    # Renyi-2 total-correlation bound (Cor. 6 of 2609.20234v1):
    # Note: E[|Z|^{4 m_i}] / E[|Z|^{2 m_i}]^2 = (4 m_i - 1)!! / ((2 m_i - 1)!!)^2.
    renyi_arg_q = Fraction(1) + ((ratio - Fraction(1)) ** 2) / (var_denom_prod - Fraction(1))
    renyi_d2_lower_iv = mp.iv.log(mp.iv.mpf(renyi_arg_q.numerator) / mp.iv.mpf(renyi_arg_q.denominator))
    return {
        "lhs_exact": lhs,
        "rhs_exact": rhs,
        "excess_exact": excess,
        "ratio_exact": ratio,
        "is_diagonal": is_diag,
        "gpi_holds": excess >= 0,
        "strict_inequality": excess > 0,
        "equality_matches_independence": (excess == 0) == is_diag,
        "renyi_d2_arg_exact": renyi_arg_q,
        "renyi_d2_lower_iv": renyi_d2_lower_iv,
    }


# ---------------------------------------------------------------------------
# 3. Fractional-exponent GPI, Exponential Focusing GPI & Log-Variance (Cor. 5)
# ---------------------------------------------------------------------------

def certify_fractional_gpi_bivariate_iv(
    alpha1: Fraction,
    alpha2: Fraction,
    rho: Fraction,
    dps: int = 45,
) -> dict[str, object]:
    """Certify bivariate Strong GPI for arbitrary positive real exponents alpha1, alpha2 > 0.

    By Nabeya's exact hypergeometric identity and Euler's transformation:
      M_rho(alpha1, alpha2) = E[|X_1|^{alpha1} |X_2|^{alpha2}] / (E[|X_1|^{alpha1}] E[|X_2|^{alpha2}])
                            = _2F_1(-alpha1/2, -alpha2/2; 1/2; rho^2)
                            = (1 - rho^2)^{(alpha1 + alpha2 + 1)/2}
                              * _2F_1((alpha1 + 1)/2, (alpha2 + 1)/2; 1/2; rho^2).
    In the second form EVERY Taylor coefficient in rho^2 is STRICTLY POSITIVE for
    alpha1, alpha2 > 0! Also checks the exact power series term-by-term in mpmath.iv
    to give a rigorous lower enclosure M_rho >= 1 (strictly > 1 when rho != 0).
    """
    if alpha1 <= 0 or alpha2 <= 0:
        raise ValueError("Exponents alpha1, alpha2 must be positive")
    if abs(rho) >= 1:
        raise ValueError("Correlation rho must satisfy |rho| < 1")
    with mp.workdps(dps):
        a1 = mp.mpf(alpha1.numerator) / mp.mpf(alpha1.denominator)
        a2 = mp.mpf(alpha2.numerator) / mp.mpf(alpha2.denominator)
        r = mp.mpf(rho.numerator) / mp.mpf(rho.denominator)
        r2 = r * r
        m_euler1 = mp.hyp2f1(-a1 / 2, -a2 / 2, mp.mpf("0.5"), r2)
        m_euler2 = ((1 - r2) ** ((a1 + a2 + 1) / 2)) * mp.hyp2f1(
            (a1 + 1) / 2, (a2 + 1) / 2, mp.mpf("0.5"), r2
        )
        euler_diff = abs(m_euler1 - m_euler2)
    # Rigorous mpmath.iv lower bound from the strictly positive series for _2F_1((a1+1)/2,(a2+1)/2;1/2;r^2)
    # truncated at K terms (since all dropped terms are nonnegative!).
    a1_iv = mp.iv.mpf(alpha1.numerator) / mp.iv.mpf(alpha1.denominator)
    a2_iv = mp.iv.mpf(alpha2.numerator) / mp.iv.mpf(alpha2.denominator)
    r_iv = mp.iv.mpf(rho.numerator) / mp.iv.mpf(rho.denominator)
    r2_iv = r_iv * r_iv
    p1 = (a1_iv + 1) / 2
    p2 = (a2_iv + 1) / 2
    half_iv = mp.iv.mpf("0.5")
    term = mp.iv.mpf(1)
    partial = term
    for k in range(1, 50):
        term = term * (p1 + k - 1) * (p2 + k - 1) / ((half_iv + k - 1) * k) * r2_iv
        partial = partial + term
    pref = (mp.iv.mpf(1) - r2_iv) ** ((a1_iv + a2_iv + 1) / 2)
    # Exact remainder bound: tail <= last_term * r^2 * ((p1+50)(p2+50)/((50.5)*50)) / (1 - ...) is >= 0,
    # so pref * partial is a guaranteed LOWER enclosure of M_rho!
    m_lower_iv = pref * partial
    return {
        "m_ratio_mpf": float(m_euler1),
        "euler_identity_err": float(euler_diff),
        "m_lower_iv": m_lower_iv,
        "strictly_gt_one": bool(m_lower_iv.a > 1),
        "equals_one_at_zero": bool(rho == 0 and m_euler1 == 1),
    }


def certify_exponential_focusing_gpi_iv(
    sigma: Sequence[Sequence[Fraction]],
    c_weights: Sequence[Fraction],
) -> dict[str, object]:
    """Certify correlated exponential focusing inequality E[exp(sum c_i X_i^2)] >= prod E[exp(c_i X_i^2)].

    By Taylor-expanding exp(sum c_i X_i^2) and applying Strong GPI term-by-term (or
    equivalently Hadamard's determinant inequality on M = I - 2 C^{1/2} Sigma C^{1/2} > 0):
      det(I - 2 C^{1/2} Sigma C^{1/2})^{-1/2} >= prod_i (1 - 2 c_i Sigma_{ii})^{-1/2},
    with equality iff Sigma is diagonal. Shows Gaussian mode correlations strictly AMPLIFY
    unsubtracted exponential focusing expectations rather than suppressing them.
    """
    n = len(sigma)
    S = [[v if isinstance(v, Fraction) else Fraction(v) for v in row] for row in sigma]
    cw = [v if isinstance(v, Fraction) else Fraction(v) for v in c_weights]
    if any(c <= 0 for c in cw):
        raise ValueError("Focusing weights c_i must be strictly positive")
    # Build exact rational matrix M_tilde = I - 2 C Sigma (same determinant as symmetric
    # I - 2 C^{1/2} Sigma C^{1/2} by similarity!). Better: build exact symmetric matrix
    # C^{-1} - 2 Sigma, whose determinant equals det(C)^{-1} det(I - 2 C^{1/2} Sigma C^{1/2})!
    from certified_linalg import certify_rational_spd

    sym_mat = [
        [
            (Fraction(1) / cw[i] if i == j else Fraction(0)) - 2 * S[i][j]
            for j in range(n)
        ]
        for i in range(n)
    ]
    try:
        spd_cert = certify_rational_spd(sym_mat)
    except ValueError:
        return {"convergent": False, "spd_cert": {"certified": False, "reason": "zero_pivot"}}
    if not spd_cert["certified"]:
        return {"convergent": False, "spd_cert": spd_cert}
    det_C = Fraction(1)
    for c in cw:
        det_C *= c
    det_M = det_C * spd_cert["leading_minors"][-1]
    diag_prod = Fraction(1)
    for i in range(n):
        diag_prod *= Fraction(1) - 2 * cw[i] * S[i][i]
    # Exact rational Hadamard ratio: diag_prod / det_M = (LHS / RHS)^2 >= 1!
    sq_ratio_exact = diag_prod / det_M
    lhs_iv = mp.iv.mpf(1) / mp.iv.sqrt(mp.iv.mpf(det_M.numerator) / mp.iv.mpf(det_M.denominator))
    rhs_iv = mp.iv.mpf(1) / mp.iv.sqrt(mp.iv.mpf(diag_prod.numerator) / mp.iv.mpf(diag_prod.denominator))
    is_diag = all(S[i][j] == 0 for i in range(n) for j in range(n) if i != j)
    return {
        "convergent": True,
        "det_M_exact": det_M,
        "diag_prod_exact": diag_prod,
        "sq_ratio_exact": sq_ratio_exact,
        "lhs_iv": lhs_iv,
        "rhs_iv": rhs_iv,
        "is_diagonal": is_diag,
        "amplification_holds": sq_ratio_exact >= 1,
        "strict_amplification": sq_ratio_exact > 1,
        "equality_matches_independence": (sq_ratio_exact == 1) == is_diag,
    }


def certify_log_variance_gpi_iv(
    corr_matrix: Sequence[Sequence[Fraction]],
    weights: Sequence[Fraction],
) -> dict[str, object]:
    """Certify Ouimet-Greaves Cor. 5: Var(sum a_i log|X_i|) >= (pi^2 / 8) sum a_i^2.

    Uses the exact bivariate identity (Cor. 5 Remark of 2609.20234v1):
      Cov(log|X_i|, log|X_j|) = (1/2) arcsin^2(R_{ij}) >= 0   (and = pi^2/8 when i == j),
    evaluated rigorously in mpmath.iv!
    """
    n = len(corr_matrix)
    a_iv = [mp.iv.mpf(w.numerator) / mp.iv.mpf(w.denominator) for w in weights]
    if any(w < 0 for w in weights):
        raise ValueError("Weights a_i in Cor. 5 must be nonnegative")
    pi2_over_8 = (mp.iv.pi * mp.iv.pi) / 8
    indep_floor = mp.iv.mpf(0)
    excess = mp.iv.mpf(0)
    for i in range(n):
        indep_floor = indep_floor + pi2_over_8 * a_iv[i] * a_iv[i]
        for j in range(i + 1, n):
            if corr_matrix[i][j] == 0:
                continue
            rij = mp.iv.mpf(corr_matrix[i][j].numerator) / mp.iv.mpf(corr_matrix[i][j].denominator)
            # arcsin(r) = atan2(r, sqrt(1 - r^2)) in mpmath.iv
            asin_r = mp.iv.atan2(rij, mp.iv.sqrt(mp.iv.mpf(1) - rij * rij))
            cov_ij = (asin_r * asin_r) / 2
            excess = excess + 2 * a_iv[i] * a_iv[j] * cov_ij
    var_total = indep_floor + excess
    return {
        "var_total_iv": var_total,
        "indep_floor_iv": indep_floor,
        "excess_iv": excess,
        "bound_holds": bool(excess.a >= 0),
        "strict_excess": bool(excess.a > 0),
    }


# ---------------------------------------------------------------------------
# 4. v4 Sec. 5.3 Weyl growth nu_i ~ i^{1/3}/s & J05 Vacuum-Escape Pincer
# ---------------------------------------------------------------------------

def j05_pincer_minimum_reading_iv(alpha: Fraction, leakage: Fraction) -> mp.iv.mpf:
    """Exact mpmath.iv evaluation of Audit 25's sharp J05 pincer F(alpha, t).

    F(alpha, t) = [sqrt(alpha (1 - t)) - sqrt((1 - alpha) t)]_+^2
                = ((alpha - t) / (sqrt(alpha(1-t)) + sqrt((1-alpha)t)))^2   for alpha > t.
    """
    if not (0 <= alpha <= 1 and 0 <= leakage <= 1):
        raise ValueError("alpha and leakage must lie in [0, 1]")
    if alpha <= leakage:
        return mp.iv.mpf(0)
    a = mp.iv.mpf(alpha.numerator) / mp.iv.mpf(alpha.denominator)
    t = mp.iv.mpf(leakage.numerator) / mp.iv.mpf(leakage.denominator)
    denom = mp.iv.sqrt(a * (1 - t)) + mp.iv.sqrt((1 - a) * t)
    ratio = (a - t) / denom
    return ratio * ratio


def certify_v4_weyl_zero_point_pincer(
    s_area: Fraction = Fraction(100, 1),
    q_budget: Fraction = Fraction(10, 1),
    c_weyl: Fraction = Fraction(1, 1),
    spatial_sphere_dim: int = 2,
    n_modes_check: Sequence[int] = (10, 100, 1000, 5000),
) -> dict[str, object]:
    """Certify normal-ordered finite entropy vs. unsubtracted zero-point divergence & J05 pincer.

    Under Chandrasekaran arXiv:2611.34924v4 App. D.3 Eq. (eq:collar-occupation) (m = 2, D = 4)
    and Ageev arXiv:2612.15375v1 Eq. (bh:radiative-summary) (general m >= 2, D = m + 2):
      N_rad(nu) <= C_eps (s nu)^{m+1}  <=>  nu_i >= (c_m / s) * i^{1 / (m + 1)},
    where c_m = C_eps^{-1 / (m + 1)}.
    1. Normal-ordered counting (sum nu_i n_i <= Q_*):
       Optimal Gibbs upper bound yields
         log d(s) <= K_m * (s Q_*)^{(m + 1) / (m + 2)},
       with exponents 3/4 (D=4), 4/5 (D=5), 5/6 (D=6) and certified constant K_m in mpmath.iv.
    2. Unsubtracted zero-point energy (sum_{i=1}^N nu_i / 2):
       Because x -> x^{1/(m+1)} is strictly increasing on [0, infinity),
         E_vac(N) = (1/2) sum_{i=1}^N nu_i
                  >= (c_m / (2 s)) sum_{i=1}^N i^{1/(m+1)}
                  >  [(m + 1) / (2 (m + 2))] * (c_m / s) * N^{(m + 2) / (m + 1)} -> +infinity!
       In 4D (m = 2), E_vac(N) > (3 c_0 / (8 s)) N^{4/3} -> +infinity.
    3. Exact empty-window cutoff N_empty(Q_*, s):
       For every N >= N_empty = ceil( (2 (m + 2) s Q_* / ((m + 1) c_m))^{(m + 1)/(m + 2)} ),
       E_vac(N) > Q_*, forcing the unsubtracted spectral window rank(1_{[0, Q_*]}(H_N)) == 0
       and requiring any non-empty survival to supply a divergent subtraction shift
       b_N >= E_vac(N) - Q_* growing as Omega(N^{(m+2)/(m+1)}).
    """
    m = spatial_sphere_dim
    if m < 2:
        raise ValueError("Spatial sphere dimension m must be >= 2 (D = m + 2 >= 4)")
    s_iv = mp.iv.mpf(s_area.numerator) / mp.iv.mpf(s_area.denominator)
    q_iv = mp.iv.mpf(q_budget.numerator) / mp.iv.mpf(q_budget.denominator)
    c_iv = mp.iv.mpf(c_weyl.numerator) / mp.iv.mpf(c_weyl.denominator)
    # C_eps = c_m^{-(m+1)}
    C_eps_iv = c_iv ** (-(m + 1))

    # Normal-ordered Gibbs entropy bound:
    # beta Q_* + A_m (s / beta)^{m+1}, where A_m = C_eps * Gamma(m + 2) * zeta(m + 2).
    # Compute zeta(m + 2) rigorously in mpmath.iv via exact formulas / enclosed tail!
    # For m = 2: zeta(4) = pi^4 / 90; for general m: sum_{k=1}^M k^{-(m+2)} + integral remainder!
    if m == 2:
        zeta_iv = (mp.iv.pi ** 4) / 90
    else:
        M_z = 200
        s_z = mp.iv.mpf(0)
        for k in range(1, M_z + 1):
            s_z = s_z + mp.iv.mpf(1) / (mp.iv.mpf(k) ** (m + 2))
        rem_lo = mp.iv.mpf(1) / ((m + 1) * (mp.iv.mpf(M_z + 1) ** (m + 1)))
        rem_hi = mp.iv.mpf(1) / ((m + 1) * (mp.iv.mpf(M_z) ** (m + 1)))
        zeta_iv = s_z + mp.iv.mpf([rem_lo.a, rem_hi.b])
    gamma_val = mp.iv.mpf(math.factorial(m + 1))  # Gamma(m + 2) = (m + 1)!
    A_m = C_eps_iv * gamma_val * zeta_iv
    # Optimize f(beta) = beta Q + A_m (s / beta)^{m+1}:
    # f'(beta) = 0 => beta_*^{m+2} = (m + 1) A_m s^{m+1} / Q
    # f(beta_*) = [(m + 2) / (m + 1)] * ((m + 1) A_m)^{1/(m+2)} * (s Q)^{(m+1)/(m+2)}.
    entropy_exp = Fraction(m + 1, m + 2)
    vac_exp = Fraction(m + 2, m + 1)
    inv_m2 = mp.iv.mpf(1) / mp.iv.mpf(m + 2)
    K_m = (mp.iv.mpf(m + 2) / mp.iv.mpf(m + 1)) * (((m + 1) * A_m) ** inv_m2)
    log_d_bound_iv = K_m * ((s_iv * q_iv) ** (mp.iv.mpf(m + 1) / mp.iv.mpf(m + 2)))

    # Integral lower bound prefactor on E_vac(N): [(m+1) / (2(m+2))] * (c_m / s).
    vac_pref = (mp.iv.mpf(m + 1) / mp.iv.mpf(2 * (m + 2))) * (c_iv / s_iv)
    inv_m1 = mp.iv.mpf(1) / mp.iv.mpf(m + 1)
    vac_power_iv = mp.iv.mpf(m + 2) / mp.iv.mpf(m + 1)

    # Exact empty-window threshold N_empty where integral lower bound strictly exceeds Q_*:
    n_thresh_iv = (q_iv / vac_pref) ** (mp.iv.mpf(m + 1) / mp.iv.mpf(m + 2))
    n_empty = int(mp.ceil(n_thresh_iv.b))
    # Verify strictly greater at n_empty:
    if not ((vac_pref * (mp.iv.mpf(n_empty) ** vac_power_iv)).a > q_iv.b):
        n_empty += 1

    # Direct certified partial sums E_vac_exact(N) = (c_m / (2 s)) sum_{i=1}^N i^{1/(m+1)}
    # vs. integral lower bound across n_modes_check (plus n_empty itself!).
    checked_ns = sorted(set(list(n_modes_check) + [n_empty]))
    max_n = max(checked_ns)
    running = mp.iv.mpf(0)
    direct_sums: dict[int, mp.iv.mpf] = {}
    targets_set = set(checked_ns)
    for i in range(1, max_n + 1):
        running = running + (mp.iv.mpf(i) ** inv_m1)
        if i in targets_set:
            direct_sums[i] = (c_iv / (2 * s_iv)) * running

    vac_records: list[dict[str, object]] = []
    for N in checked_ns:
        int_lb = vac_pref * (mp.iv.mpf(N) ** vac_power_iv)
        exact_e = direct_sums[N]
        vac_records.append(
            {
                "N": N,
                "e_vac_exact_iv": exact_e,
                "e_vac_integral_lb_iv": int_lb,
                "exact_exceeds_integral_lb": bool(exact_e.a > int_lb.b),
                "window_empty": bool(exact_e.a > q_iv.b),
                "required_shift_lb": max(mp.mpf(0), (exact_e - q_iv).a),
            }
        )

    return {
        "spatial_sphere_dim": m,
        "spacetime_dim": m + 2,
        "entropy_exponent": entropy_exp,
        "zero_point_exponent": vac_exp,
        "entropy_constant_iv": K_m,
        "log_d_bound_iv": log_d_bound_iv,
        "n_empty": n_empty,
        "e_vac_at_n_empty_lb": (vac_pref * (mp.iv.mpf(n_empty) ** vac_power_iv)).a,
        "vac_records": vac_records,
    }


def certify_j05_compactness_escape_pincer_iv(
    clock_threshold: Fraction,
    slope_a: Fraction,
    shift_b: Fraction,
    head_cutoff_L: Fraction,
    head_brightness_alpha: Fraction,
    signal_cap_eps_N: Fraction,
) -> dict[str, object]:
    """Certify Audit 25 / J05 pincer trichotomy in mpmath.iv for A03 vs A05.

    Given form comparison T_N >= a H_conf - b I (budget E = (ell + b) / a) and head
    cutoff L > E (tail leakage ceiling t = E / L in (0, 1)):
      1. Any accepted unit vector satisfies ||(I - Q_L) x||^2 <= t = E / L.
      2. If Q_L A_N Q_L >= alpha Q_L, every accepted state obeys <x, A_N x> >= F(alpha, t).
      3. Bright collapse: if F(alpha, t) > eps_N, then P_N = 0 (empty window!).
      4. Dark defect floor: if P_N != 0 with signal <= eps_N, then any low-energy head
         must have dark defect ||Q_L (I - A_N) Q_L|| >= min_dark(t, eps_N) -> 1 - E/L as eps_N -> 0.
    """
    if slope_a <= 0:
        raise ValueError("Comparison slope a must be positive")
    E = (clock_threshold + shift_b) / slope_a
    if not (0 <= E < head_cutoff_L):
        raise ValueError(f"Need 0 <= E = {E} < head_cutoff_L = {head_cutoff_L}")
    t = E / head_cutoff_L
    f_iv = j05_pincer_minimum_reading_iv(head_brightness_alpha, t)
    eps_iv = mp.iv.mpf(signal_cap_eps_N.numerator) / mp.iv.mpf(signal_cap_eps_N.denominator)
    window_forced_empty = bool(f_iv.a > eps_iv.b)
    # Sharp minimum dark defect floor from Audit 25 pincer.py:
    # min_dark(t, r) = (((1 - t) - r) / (sqrt((1-t)(1-r)) + sqrt(t r)))^2  for r < 1 - t.
    t_iv = mp.iv.mpf(t.numerator) / mp.iv.mpf(t.denominator)
    if signal_cap_eps_N < Fraction(1) - t:
        num = (mp.iv.mpf(1) - t_iv) - eps_iv
        den = mp.iv.sqrt((1 - t_iv) * (1 - eps_iv)) + mp.iv.sqrt(t_iv * eps_iv)
        dark_defect_floor_iv = (num / den) ** 2
    else:
        dark_defect_floor_iv = mp.iv.mpf(0)
    asymptotic_dark_floor = Fraction(1) - t
    return {
        "energy_budget_E": E,
        "tail_leakage_t": t,
        "pincer_reading_floor_iv": f_iv,
        "signal_cap_eps_N": signal_cap_eps_N,
        "window_forced_empty": window_forced_empty,
        "dark_defect_floor_iv": dark_defect_floor_iv,
        "asymptotic_dark_floor": asymptotic_dark_floor,
    }
