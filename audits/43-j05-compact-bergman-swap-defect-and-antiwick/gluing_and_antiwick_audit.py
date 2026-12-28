"""Layer 1 verification module 2 for Audit 43 (`43-j05-compact-bergman-swap-defect-and-antiwick`):

1. Closed-cut two-copy SWAP & multi-step cycle defect vs. open-cut gluing
   (v5 Eqs. (4.57)-(4.59), (5.46c)-(5.55c), (D.72); C07 / Q01):
   - Exact 9x9 SWAP trace identity, Hilbert-Schmidt / commutator defect identity,
     exact replica-ratio gap identity, multi-step telescoping identity, and Q K^r P
     induction identity for the (m(m-1)/2) ||(I - P) K P||_HS^2 upper bound.
   - Open-convergent / closed-divergent L^2(S^1) Fourier step countermodel W_step,
     plus commuting floor and non-diagonal trace-class negative controls, and direct
     Hilbert-Schmidt C_b P non-Cauchy separation.
2. Anti-Wick / Berezin-Toeplitz non-operator-convexity mechanism (C06 / Q03;
   S32 mik-tf/anti-wick-clock-bound & S34 mik-tf/anti-wick-operator-clock-counterexample):
   - Pure-rational 3 -> 2 POVM witness separating Kadison-Schwarz (p = 2) and
     Berezin-Lieb trace dominance (p = 2..6) from individual-state reversal via
     the indefinite anticommutator {T_f^2, D_2} (exact rationals p = 3..6 plus
     60-dps mpmath.iv exponential reversal at c = 1/2).
   - Clean-room 45-dps mpmath check on the 0 (mod 4) vacuum sector of
     phi(Q) + phi(P) at K = 160, cross-checked against S34 Lemma 2's exact
     untruncated Gamma matrix elements, order-2 Kadison-Schwarz, outward-rounded
     vacuum clock bound, and interior Gaussian-tail crossover.

Clean-room symbolic (SymPy), outward-rounded interval (mpmath.iv), and numerical
(NumPy) verification using pinned repository dependencies only (stdlib, sympy,
mpmath, numpy; zero scipy).
"""

from __future__ import annotations

import math
from typing import Any

import mpmath as mp
import numpy as np
import sympy as sp


def _iv_lo(x_iv: Any) -> mp.mpf:
    """Losslessly extract the lower endpoint of an mpmath.iv interval."""
    bits = max(mp.mp.prec, mp.iv.prec, x_iv._mpi_[0][3], x_iv._mpi_[1][3]) + 16
    with mp.workprec(bits):
        return mp.mpf(x_iv.a)


def _iv_hi(x_iv: Any) -> mp.mpf:
    """Losslessly extract the upper endpoint of an mpmath.iv interval."""
    bits = max(mp.mp.prec, mp.iv.prec, x_iv._mpi_[0][3], x_iv._mpi_[1][3]) + 16
    with mp.workprec(bits):
        return mp.mpf(x_iv.b)


# ---------------------------------------------------------------------------
# 1. Closed-Cut Two-Copy SWAP & Multi-Step Cycle Defect vs. Open-Cut Gluing
# ---------------------------------------------------------------------------


def closed_cut_swap_and_cycle_symbolic() -> dict[str, Any]:
    """Symbolically verify the exact closed-cut two-copy SWAP / commutator /
    replica-ratio identities, multi-step telescoping identity, and Q K^r P
    induction identity on a rank-2 projection P in C^3:
      1. Tr((P otimes P) SWAP (K otimes K)) = Tr((P K P)^2).
      2. For K = K^*: Tr(P K^2 P) - Tr((P K P)^2) = ||(I - P) K P||_HS^2 = (1/2) ||[P, K]||_HS^2.
      3. Exact replica-ratio gap: R_tilde_P(2) - R_P(2) = ||(I - P) K P||_HS^2 / (Tr(P K P))^2.
      4. Telescoping for general K (m = 2, 3, 4):
         P K^m P - (P K P)^m = sum_{j=1}^{m-1} (P K P)^{j-1} P K Q K^{m-j} P.
      5. Induction step for Q K^r P (r = 2, 3, 4):
         Q K^r P = (Q K P)(P K^{r-1} P) + (Q K Q)(Q K^{r-1} P).
    """
    k00, k01, k02, k11, k12, k22 = sp.symbols("k00 k01 k02 k11 k12 k22", real=True)
    K_sym = sp.Matrix([[k00, k01, k02], [k01, k11, k12], [k02, k12, k22]])
    P = sp.diag(1, 1, 0)
    Q = sp.eye(3) - P
    PKP = P * K_sym * P
    comm = P * K_sym - K_sym * P

    # Explicit 9x9 SWAP operator S on C^3 otimes C^3
    SWAP = sp.zeros(9, 9)
    for i in range(3):
        for j in range(3):
            SWAP[3 * j + i, 3 * i + j] = 1
    P_ten_P = sp.kronecker_product(P, P)
    K_ten_K = sp.kronecker_product(K_sym, K_sym)
    swap_trace = sp.simplify((P_ten_P * SWAP * K_ten_K).trace())
    pkp_sq_trace = sp.simplify((PKP**2).trace())
    swap_identity_diff = sp.simplify(swap_trace - pkp_sq_trace)

    # Exact HS / commutator / replica-ratio identities
    tr_pkp = sp.simplify(PKP.trace())
    tr_pk2p = sp.simplify((P * K_sym**2 * P).trace())
    tr_diff_2 = sp.simplify(tr_pk2p - pkp_sq_trace)
    hs_leak = sp.simplify(((Q * K_sym * P).T * (Q * K_sym * P)).trace())
    hs_comm_half = sp.Rational(1, 2) * sp.simplify((comm.T * comm).trace())
    hs_identity_diff = sp.simplify(tr_diff_2 - hs_leak)
    comm_identity_diff = sp.simplify(tr_diff_2 - hs_comm_half)
    R_P_sym = pkp_sq_trace / (tr_pkp**2)
    R_tilde_sym = tr_pk2p / (tr_pkp**2)
    replica_gap_diff = sp.simplify((R_tilde_sym - R_P_sym) - hs_leak / (tr_pkp**2))

    # Telescoping and Q K^r P induction identities for general non-symmetric 3x3 K_gen
    a_vars = sp.symbols("a:9", real=True)
    K_gen = sp.Matrix(3, 3, a_vars)
    telescope_diffs: dict[int, sp.Matrix] = {}
    qkrp_induction_diffs: dict[int, sp.Matrix] = {}
    for m in (2, 3, 4):
        lhs = P * (K_gen**m) * P - (P * K_gen * P) ** m
        rhs = sp.zeros(3, 3)
        for j in range(1, m):
            rhs += ((P * K_gen * P) ** (j - 1)) * P * K_gen * Q * (K_gen ** (m - j)) * P
        telescope_diffs[m] = sp.simplify(lhs - rhs)

        lhs_q = Q * (K_gen**m) * P
        rhs_q = (Q * K_gen * P) * (P * (K_gen ** (m - 1)) * P) + (Q * K_gen * Q) * (
            Q * (K_gen ** (m - 1)) * P
        )
        qkrp_induction_diffs[m] = sp.simplify(lhs_q - rhs_q)

    return {
        "swap_identity_diff": swap_identity_diff,
        "hs_identity_diff": hs_identity_diff,
        "comm_identity_diff": comm_identity_diff,
        "replica_gap_diff": replica_gap_diff,
        "telescope_diffs": telescope_diffs,
        "qkrp_induction_diffs": qkrp_induction_diffs,
    }


def open_convergent_closed_divergent_step_witness() -> dict[str, Any]:
    """Verify the open-convergent / closed-divergent Fourier step countermodel
    W_step = c I + (1 - c) 1_{[0, pi]} on L^2(S^1) (c = 0.2) under Fourier
    projections P_N (|n| <= N, rank 2N + 1), together with two negative controls
    (commuting floor W_comm = c I; non-diagonal trace-class K_tc) and the direct
    Hilbert-Schmidt C_b P non-Cauchy separation.
    """
    c = 0.2
    M_big = 2048
    idx_big = np.arange(-M_big, M_big + 1)

    step_records = []
    PWP_32 = None
    for N in (8, 16, 32, 64, 128, 256):
        rk = 2 * N + 1
        ms_odd_head = np.arange(1, 2 * N + 2, 2, dtype=float)
        head = float(np.sum(2.0 * ms_odd_head / (ms_odd_head**2)))
        tail_inv_sq = float((np.pi**2 / 8.0) - np.sum(1.0 / (ms_odd_head**2)))
        tail = 2.0 * rk * tail_inv_sq
        exact_hs2 = ((1.0 - c) ** 2 / (np.pi**2)) * (head + tail)

        # Analytic upper bound on the finite-M_big truncation deficit of ||(I - P_N) W P_N||_HS^2:
        # every omitted entry has |k| > M_big and |n| <= N, so |k - n| > M_big - N
        m_cut = M_big - N
        ms_odd_upto = np.arange(1, m_cut + 1, 2, dtype=float)
        omitted_inv_sq = float((np.pi**2 / 8.0) - np.sum(1.0 / (ms_odd_upto**2)))
        trunc_tail_ub = 2.0 * rk * ((1.0 - c) ** 2 / (np.pi**2)) * omitted_inv_sq

        keep = np.abs(idx_big) <= N
        idx_in = np.arange(-N, N + 1)
        diff_col = idx_big[:, None] - idx_in[None, :]
        W_col = np.zeros((2 * M_big + 1, rk), dtype=complex)
        for j_loc, n_val in enumerate(idx_in):
            W_col[n_val + M_big, j_loc] = 0.5 * (1.0 + c)
        odd_col = (diff_col != 0) & (np.abs(diff_col) % 2 == 1)
        W_col[odd_col] = (1.0 - c) / (1j * np.pi * diff_col[odd_col])

        PWP = W_col[keep, :]
        if N == 32:
            PWP_32 = PWP.copy()
        PWP2 = PWP @ PWP
        tr_PWP = float(np.real(np.trace(PWP)))
        tr_PWP2 = float(np.real(np.trace(PWP2)))
        tr_PW2P_trunc = float(np.real(np.sum(np.abs(W_col) ** 2)))
        hs2_trunc = float(np.sum(np.abs(W_col[~keep, :]) ** 2))

        # Exact infinite-dimensional W_step^m = c^m I + (1 - c^m) 1_{[0, pi]} => Tr(P_N W^m P_N) = rk * (1 + c^m)/2
        tr_PW3P = rk * 0.5 * (1.0 + c**3)
        tr_PWP3 = float(np.real(np.trace(PWP2 @ PWP)))
        defect_m3 = tr_PW3P - tr_PWP3

        tr_PW4P = rk * 0.5 * (1.0 + c**4)
        tr_PWP4 = float(np.real(np.trace(PWP2 @ PWP2)))
        defect_m4 = tr_PW4P - tr_PWP4

        R_P_2 = tr_PWP2 / (tr_PWP**2)
        R_tilde_2 = tr_PW2P_trunc / (tr_PWP**2)

        step_records.append(
            {
                "N": N,
                "rank": rk,
                "exact_hs2": exact_hs2,
                "hs2_trunc": hs2_trunc,
                "trunc_tail_ub": trunc_tail_ub,
                "tr_PW2P_minus_tr_PWP2": tr_PW2P_trunc - tr_PWP2,
                "tr_PWP": tr_PWP,
                "defect_m3": defect_m3,
                "m3_bound": 3.0 * exact_hs2,
                "defect_m4": defect_m4,
                "m4_bound": 6.0 * exact_hs2,
                "R_P_2": R_P_2,
                "R_tilde_2": R_tilde_2,
                "gap_ratio": (R_tilde_2 - R_P_2) - hs2_trunc / (tr_PWP**2),
            }
        )

    # Open-cut 3-step convergence <phi, (P_N W P_N)^3 psi> -> <phi, W^3 psi> on [-240, 240]
    M_op = 240
    idx_op = np.arange(-M_op, M_op + 1)
    diff_op = idx_op[:, None] - idx_op[None, :]
    W_op = np.zeros((2 * M_op + 1, 2 * M_op + 1), dtype=complex)
    np.fill_diagonal(W_op, 0.5 * (1.0 + c))
    odd_op = (diff_op != 0) & (np.abs(diff_op) % 2 == 1)
    W_op[odd_op] = (1.0 - c) / (1j * np.pi * diff_op[odd_op])
    psi_op = np.exp(-0.08 * (idx_op**2))
    psi_op = psi_op / np.linalg.norm(psi_op)
    phi_op = (0.1 * idx_op + 1.0) * np.exp(-0.1 * (idx_op**2))
    phi_op = phi_op / np.linalg.norm(phi_op)
    W_psi = W_op @ psi_op
    W2_psi = W_op @ W_psi
    exact_m3_amp = complex(phi_op.conj() @ (W_op @ W2_psi))
    open_m3_errs: dict[int, float] = {}
    open_m3_v5_bounds: dict[int, float] = {}
    for N in (4, 8, 16, 32, 64, 128):
        keep_op = np.abs(idx_op) <= N
        P_op = np.diag(keep_op.astype(float))
        PWmP = P_op @ W_op @ P_op
        approx_amp = complex(phi_op.conj() @ (PWmP @ PWmP @ PWmP @ psi_op))
        open_m3_errs[N] = float(abs(approx_amp - exact_m3_amp))
        open_m3_v5_bounds[N] = float(
            np.linalg.norm(phi_op[~keep_op])
            + np.linalg.norm(W2_psi[~keep_op])
            + np.linalg.norm(W_psi[~keep_op])
            + np.linalg.norm(psi_op[~keep_op])
        )

    # Negative Control 1: commuting floor W_comm = c I
    comm_records = []
    for N in (8, 32, 128):
        rk = 2 * N + 1
        W_c = c * np.eye(rk, dtype=float)
        tr_c = float(np.trace(W_c))
        tr_c2 = float(np.trace(W_c @ W_c))
        comm_records.append(
            {
                "N": N,
                "delta_ex": 0.0,
                "tr_PWP": tr_c,
                "R_P_2": tr_c2 / (tr_c**2),
            }
        )

    # Negative Control 2: non-diagonal trace-class operator K_tc (eigs 2^{-|n|} on [-80, 80])
    M_tc = 80
    idx_tc = np.arange(-M_tc, M_tc + 1)
    dim_tc = 2 * M_tc + 1
    eigs_tc = 2.0 ** (-np.abs(idx_tc).astype(float))
    B_sk = np.zeros((dim_tc, dim_tc), dtype=float)
    for k_i in range(dim_tc - 1):
        val = 0.25 * math.exp(-0.05 * abs(idx_tc[k_i]))
        B_sk[k_i, k_i + 1] = val
        B_sk[k_i + 1, k_i] = -val
    U_tc = (np.eye(dim_tc) - B_sk) @ np.linalg.inv(np.eye(dim_tc) + B_sk)
    K_tc = U_tc @ np.diag(eigs_tc) @ U_tc.T
    tr_K_tc = float(np.trace(K_tc))
    tr_K_tc2 = float(np.trace(K_tc @ K_tc))
    tc_records = []
    for N in (8, 24, 48):
        keep_tc = np.abs(idx_tc) <= N
        P_K_P = K_tc[np.ix_(keep_tc, keep_tc)]
        hs2_tc = float(np.sum(np.abs(K_tc[np.ix_(~keep_tc, keep_tc)]) ** 2))
        tc_records.append(
            {
                "N": N,
                "hs2_tc": hs2_tc,
                "tr_PKP": float(np.trace(P_K_P)),
                "tr_PKP2": float(np.trace(P_K_P @ P_K_P)),
            }
        )

    # Direct Hilbert-Schmidt non-Cauchy separation ||C_b(P_32 - P_16)||_HS^2 = Tr((P_32 - P_16) W_step (P_32 - P_16))
    assert PWP_32 is not None
    idx_32 = np.arange(-32, 33)
    diff_mask = np.abs(idx_32) > 16
    rank_diff_32_16 = int(np.sum(diff_mask))
    phi_non_cauchy_sq = float(np.real(np.trace(PWP_32[np.ix_(diff_mask, diff_mask)])))

    return {
        "c": c,
        "step_records": step_records,
        "open_m3_errs": open_m3_errs,
        "open_m3_v5_bounds": open_m3_v5_bounds,
        "comm_records": comm_records,
        "tr_K_tc": tr_K_tc,
        "tr_K_tc2": tr_K_tc2,
        "tc_records": tc_records,
        "rank_diff_32_16": rank_diff_32_16,
        "phi_non_cauchy_sq": phi_non_cauchy_sq,
    }


# ---------------------------------------------------------------------------
# 2. Anti-Wick / Berezin-Toeplitz Non-Operator-Convexity (S32 & S34 / C06 / Q03)
# ---------------------------------------------------------------------------


def pure_rational_povm_jensen_reversal() -> dict[str, Any]:
    """Verify the universal non-operator-convexity mechanism behind anti-Wick
    functional-calculus failure (S32 mik-tf/anti-wick-clock-bound & S34
    mik-tf/anti-wick-operator-clock-counterexample):
      - Pure rational 3 -> 2 isometry V = (1/3) [[2, -1], [2, 2], [1, -2]],
        M_f = diag(0, 2, 9), T_f = V^T M_f V, state psi = (2, 1)^T (V psi = (1, 2, 0)^T).
      - Kadison-Schwarz holds: D_2 = T_{f^2} - T_f^2 is rank-1 PSD (det = 0, Tr > 0).
      - Berezin-Lieb trace dominance holds: Tr(T_{f^p}) > Tr(T_f^p) for p = 2..6.
      - Exact degree-4 decomposition T_{f^4} - T_f^4 = V^T M_f^2 Q_V M_f^2 V + {T_f^2, D_2} + D_2^2
        with [T_f^2, D_2] != 0 and <psi, {T_f^2, D_2} psi> < 0 overwhelming both positive terms.
      - Strict reversal <psi, T_f^p psi> > <psi, T_{f^p} psi> for p = 3, 4, 5, 6 (exact rationals)
        and <psi, exp(0.5 T_f^2) psi> > <psi, T_{exp(0.5 f^2)} psi> certified in 60-dps mpmath.iv.
    """
    V = sp.Matrix(
        [
            [sp.Rational(2, 3), sp.Rational(-1, 3)],
            [sp.Rational(2, 3), sp.Rational(2, 3)],
            [sp.Rational(1, 3), sp.Rational(-2, 3)],
        ]
    )
    isom_diff = sp.simplify(V.T * V - sp.eye(2))
    M = sp.diag(0, 2, 9)
    P_V = V * V.T
    Q_V = sp.eye(3) - P_V
    Tf = sp.simplify(V.T * M * V)
    D2 = sp.simplify(V.T * (M**2) * V - Tf**2)
    psi = sp.Matrix([2, 1])
    V_psi = sp.simplify(V * psi)

    # Noncommutativity [T_f^2, D_2] != 0 and exact anticommutator decomposition at degree 4
    comm_Tf2_D2 = sp.simplify((Tf**2) * D2 - D2 * (Tf**2))
    D4 = sp.simplify(V.T * (M**4) * V - Tf**4)
    term_q = sp.simplify(V.T * (M**2) * Q_V * (M**2) * V)
    term_ac = sp.simplify((Tf**2) * D2 + D2 * (Tf**2))
    term_d2sq = sp.simplify(D2**2)
    decomp_diff = sp.simplify(D4 - (term_q + term_ac + term_d2sq))

    psi_term_q = sp.simplify((psi.T * term_q * psi)[0, 0])
    psi_term_ac = sp.simplify((psi.T * term_ac * psi)[0, 0])
    psi_term_d2sq = sp.simplify((psi.T * term_d2sq * psi)[0, 0])

    # Exact rational traces and expectations on psi for p = 2..6
    pow_records: dict[int, dict[str, sp.Expr]] = {}
    for p in (2, 3, 4, 5, 6):
        Dp = sp.simplify(V.T * (M**p) * V - Tf**p)
        pow_records[p] = {
            "trace_diff": sp.simplify(Dp.trace()),
            "psi_gap": sp.simplify((psi.T * Dp * psi)[0, 0]),
            "lhs_Tfp": sp.simplify((psi.T * (Tf**p) * psi)[0, 0]),
            "rhs_T_fp": sp.simplify((psi.T * (V.T * (M**p) * V) * psi)[0, 0]),
        }

    # Exponential reversal at c = 1/2 certified in 60-dps mpmath.iv
    old_iv_dps = mp.iv.dps
    try:
        with mp.workdps(60):
            mp.iv.dps = 60
            c_iv = mp.iv.mpf(1) / mp.iv.mpf(2)
            # Since V psi = (1, 2, 0)^T and M = diag(0, 2, 9): <psi, T_{exp(c f^2)} psi> = 1 + 4 exp(4 c)
            exp_cl_iv = mp.iv.mpf(1) + mp.iv.mpf(4) * mp.iv.exp(c_iv * mp.iv.mpf(4))
            # Exact eigenvalues of Tf = [[17/9, -10/9], [-10/9, 44/9]]: (61 +- sqrt(1129)) / 18
            sqrt_disc = mp.iv.sqrt(mp.iv.mpf(1129))
            lam_plus = (mp.iv.mpf(61) + sqrt_disc) / mp.iv.mpf(18)
            lam_minus = (mp.iv.mpf(61) - sqrt_disc) / mp.iv.mpf(18)
            # Spectral projector weights from exact <psi, psi> = 5 and <psi, Tf psi> = 8
            w_plus_iv = (mp.iv.mpf(8) - mp.iv.mpf(5) * lam_minus) / (lam_plus - lam_minus)
            w_minus_iv = (mp.iv.mpf(5) * lam_plus - mp.iv.mpf(8)) / (lam_plus - lam_minus)
            exp_Tf2_iv = w_plus_iv * mp.iv.exp(c_iv * lam_plus**2) + w_minus_iv * mp.iv.exp(
                c_iv * lam_minus**2
            )
            exp_cl_hi = float(_iv_hi(exp_cl_iv))
            exp_Tf2_lo = float(_iv_lo(exp_Tf2_iv))
    finally:
        mp.iv.dps = old_iv_dps

    return {
        "isom_diff": isom_diff,
        "V_psi": V_psi,
        "Tf": Tf,
        "D2": D2,
        "D2_det": sp.simplify(D2.det()),
        "D2_tr": sp.simplify(D2.trace()),
        "comm_Tf2_D2": comm_Tf2_D2,
        "decomp_diff": decomp_diff,
        "psi_term_q": psi_term_q,
        "psi_term_ac": psi_term_ac,
        "psi_term_d2sq": psi_term_d2sq,
        "pow_records": pow_records,
        "exp_cl_hi": exp_cl_hi,
        "exp_Tf2_lo": exp_Tf2_lo,
    }


def _phi_of_sqrt(w: mp.mpf) -> mp.mpf:
    """Evaluate phi(sqrt(w)) = x erf(x) + exp(-x^2) / sqrt(pi) for w >= 0."""
    x = mp.sqrt(max(w, mp.mpf(0)))
    return x * mp.erf(x) + mp.exp(-x * x) / mp.sqrt(mp.pi)


def s32_s34_antiwick_tail_crossover_check(K: int = 160, dps: int = 45) -> dict[str, Any]:
    """Clean-room 45-dps mpmath verification on the one-mode anti-Wick operator
    H = phi(Q) + phi(P) (S32 K = 160 truncated model & S34 untruncated Lemma 2
    / Lemma 5 cross-check):
      1. Direct full (Q_2, P_2) parity-4 decoupling check at K_check = 24 verifying
         P_2 = D Q_2 D (D = diag((-1)^a)) and A[a, b] == 0 for odd (a - b).
      2. Full K = 160 (dim = 81) diagonalization of Q_2 and exact 0 (mod 4) sector
         A_4 = 2 phi(Q_2)|_{0 mod 4} (dim4 = 41), cross-checked against S34 Lemma 2's
         exact untruncated Gamma formula on n, m in {0, 4, ..., 40}.
      3. Order-2 Kadison-Schwarz on vacuum: <0|H_K^2|0> < <0|T_{(|q|+|p|)^2}|0> = 2 + 4/pi.
      4. Outward-rounded mpmath.iv vacuum clock bound <0|T_tau|0> <= 3.28 at eps = 0.1,
         kappa = 8.0 (s / Lambda ~= 0.8611 in S34's [0.42, 1 - 10^{-150}] theorem band),
         verified below S34 Lemma 5's analytic ceiling (1 - eps) / (1 - s / Lambda).
      5. Interior 0 (mod 4) spectral tail crossover: pre-crossover modes (E in [14, 17])
         sit below exp(-E^2/4), while modes E >= 17.5 overtake exp(-E^2/4) with
         -ln(w_j) / E_j in [3.5, 5.0].
    """
    old_iv_dps = mp.iv.dps
    try:
        with mp.workdps(dps):
            mp.iv.dps = dps

            # --- 1. Direct full (Q2, P2) parity-4 decoupling check at K_check = 24 ---
            K_chk = 24
            dim_chk = K_chk // 2 + 1
            Q2_chk = mp.zeros(dim_chk, dim_chk)
            P2_chk = mp.zeros(dim_chk, dim_chk)
            for idx in range(dim_chk):
                n = 2 * idx
                dv = mp.mpf(K_chk) / 2 if n == K_chk else mp.mpf(n) + mp.mpf("0.5")
                Q2_chk[idx, idx] = dv
                P2_chk[idx, idx] = dv
                if idx + 1 < dim_chk:
                    ov = mp.sqrt(mp.mpf((n + 1) * (n + 2))) / 2
                    Q2_chk[idx, idx + 1] = ov
                    Q2_chk[idx + 1, idx] = ov
                    P2_chk[idx, idx + 1] = -ov
                    P2_chk[idx + 1, idx] = -ov
            # Verify P2_chk == D Q2_chk D explicitly
            conj_err = max(
                abs(P2_chk[a, b] - ((-1) ** (a - b)) * Q2_chk[a, b])
                for a in range(dim_chk)
                for b in range(dim_chk)
            )
            wq_c, Uq_c = mp.eigh(Q2_chk)
            wp_c, Up_c = mp.eigh(P2_chk)
            A_chk = (
                Uq_c * mp.diag([_phi_of_sqrt(v) for v in wq_c]) * Uq_c.T
                + Up_c * mp.diag([_phi_of_sqrt(v) for v in wp_c]) * Up_c.T
            )
            odd_diff_max = max(
                abs(A_chk[a, b])
                for a in range(dim_chk)
                for b in range(dim_chk)
                if (a - b) % 2 == 1
            )

            # --- 2. Full K = 160 even-Fock Q2 diagonalization and exact 0 (mod 4) block A4 ---
            dim = K // 2 + 1
            Q2 = mp.zeros(dim, dim)
            for idx in range(dim):
                n = 2 * idx
                Q2[idx, idx] = mp.mpf(K) / 2 if n == K else mp.mpf(n) + mp.mpf("0.5")
                if idx + 1 < dim:
                    ov = mp.sqrt(mp.mpf((n + 1) * (n + 2))) / 2
                    Q2[idx, idx + 1] = ov
                    Q2[idx + 1, idx] = ov
            wq, Uq = mp.eigh(Q2)
            phi_vals = [_phi_of_sqrt(v) for v in wq]

            # Since P2 = D Q2 D (D = diag((-1)^a)), A[a, b] = (1 + (-1)^{a-b}) phi(Q2)[a, b],
            # so on the invariant 0 (mod 4) sector (a = 2 i4, b = 2 j4), A4[i4, j4] = 2 phi(Q2)[a, b].
            idx4 = list(range(0, dim, 2))
            dim4 = len(idx4)
            A4 = mp.zeros(dim4, dim4)
            for i4, a in enumerate(idx4):
                for j4 in range(i4, dim4):
                    b = idx4[j4]
                    val = 2 * mp.fsum(Uq[a, k] * phi_vals[k] * Uq[b, k] for k in range(dim))
                    A4[i4, j4] = val
                    A4[j4, i4] = val

            # Cross-check interior block n, m in {0, 4, ..., 40} against S34 Lemma 2 exact formula
            s34_lemma2_max_err = mp.mpf(0)
            for i4 in range(11):
                n = 4 * i4
                for j4 in range(11):
                    m = 4 * j4
                    exact_nm = (
                        -4
                        * mp.sqrt(2)
                        / mp.pi
                        * mp.gamma(mp.mpf(n + m + 3) / 2)
                        / (mp.mpf((n - m) ** 2 - 1) * mp.sqrt(mp.factorial(n) * mp.factorial(m)))
                    )
                    err = abs(A4[i4, j4] - exact_nm)
                    if err > s34_lemma2_max_err:
                        s34_lemma2_max_err = err

            # --- 3. Kadison-Schwarz on vacuum |0> ---
            vac_A2 = mp.fsum(A4[0, j4] ** 2 for j4 in range(dim4))
            cl_ell2 = mp.mpf(2) + mp.mpf(4) / mp.pi

            # --- 4. Interior spectral tail crossover w_j vs exp(-E_j^2 / 4) ---
            evals, evecs = mp.eigh(A4)
            tail_modes = []
            for j in range(dim4):
                E_j = evals[j]
                w_j = evecs[0, j] ** 2
                if mp.mpf(14) <= E_j <= mp.mpf(24) and w_j > 0:
                    neg_ln_w = float(-mp.log(w_j))
                    gauss_exp = float((E_j**2) / 4)
                    tail_modes.append(
                        {
                            "j": j,
                            "E": float(E_j),
                            "neg_ln_w": neg_ln_w,
                            "gauss_E2_over_4": gauss_exp,
                            "neg_ln_w_over_E": float(neg_ln_w / float(E_j)),
                            "exceeds_gauss": neg_ln_w < gauss_exp,
                        }
                    )

            # --- 5. Outward-rounded mpmath.iv vacuum clock bound at eps = 0.1, kappa = 8.0 ---
            eps_iv = mp.iv.mpf(1) / mp.iv.mpf(10)
            kap_iv = mp.iv.mpf(8)
            Lam_iv = mp.iv.log(mp.iv.mpf(1) / eps_iv)
            h_iv = Lam_iv / mp.iv.mpf(2)
            s_iv = kap_iv * (mp.iv.sqrt(eps_iv) - eps_iv + eps_iv * mp.iv.sqrt(eps_iv))
            sigma_iv = s_iv / Lam_iv
            c_full = s_iv / (mp.iv.mpf(4) * h_iv)
            M_sub = 200
            dt = h_iv / mp.iv.mpf(M_sub)
            tau_tot = mp.iv.mpf(0)
            for k_sub in range(1, M_sub + 1):
                t_hi = mp.iv.mpf(k_sub) * dt
                c1 = s_iv * t_hi / (mp.iv.mpf(4) * h_iv * h_iv)
                f0 = mp.iv.exp(t_hi) / mp.iv.sqrt(mp.iv.mpf(1) - mp.iv.mpf(2) * c1)
                f1 = mp.iv.exp(h_iv + t_hi) / mp.iv.sqrt(
                    (mp.iv.mpf(1) - mp.iv.mpf(2) * c_full) * (mp.iv.mpf(1) - mp.iv.mpf(2) * c1)
                )
                tau_tot += eps_iv * dt * (f0 + f1)
            lemma5_ceiling_iv = (mp.iv.mpf(1) - eps_iv) / (mp.iv.mpf(1) - sigma_iv)

            conj_err_f = float(conj_err)
            odd_diff_max_f = float(odd_diff_max)
            s34_err_f = float(s34_lemma2_max_err)
            vac_A2_f = float(vac_A2)
            cl_ell2_f = float(cl_ell2)
            sigma_lo = float(_iv_lo(sigma_iv))
            sigma_ub = float(_iv_hi(sigma_iv))
            vac_tau_ub = float(_iv_hi(tau_tot))
            lemma5_ub = float(_iv_hi(lemma5_ceiling_iv))
    finally:
        mp.iv.dps = old_iv_dps

    return {
        "K": K,
        "conj_err": conj_err_f,
        "odd_diff_max": odd_diff_max_f,
        "s34_lemma2_max_err": s34_err_f,
        "vac_A2": vac_A2_f,
        "cl_ell2": cl_ell2_f,
        "tail_modes": tail_modes,
        "s_over_Lam_lo": sigma_lo,
        "s_over_Lam_ub": sigma_ub,
        "vac_tau_ub": vac_tau_ub,
        "s34_lemma5_ceiling_ub": lemma5_ub,
    }
