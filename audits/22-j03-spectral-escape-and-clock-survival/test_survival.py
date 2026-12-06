"""Part I.2: the survival / escape dichotomy under generalised strong resolvent convergence, and its sharpness."""

import math

import numpy as np

from spectral_escape import (
    basis,
    compressed_projection,
    endpoint_family,
    escaping_basis_clock,
    generalized_resolvent,
    mode_shift_clock,
    pollution_compression,
    spectral_projection,
    weak_limit_countermodel,
)


def _phi(dim):
    v = 1.0 / np.arange(1, dim + 1)
    return v / np.linalg.norm(v)


def test_strong_resolvent_portmanteau_bounds_and_gap_pollution():
    """Theorem I.2 (a)-(b) on exact models.  Galerkin compressions of T = diag(0, 2, 0, 2, ...) converge in the
    generalised strong resolvent sense, yet carry a spurious eigenvalue 1 in the gap (0, 2) at every cutoff; for the
    compact window F = [1/2, 3/2], ||V 1_F(T_n) V* phi||^2 = (phi_2n + phi_2n+1)^2 / 2 -> 0 = ||1_F(T) phi||^2, while
    on the open window G = [0, 1/2) the liminf equals ||1_G(T) phi||^2.  A survival + escape hybrid
    T_N = diag(0.3, 2, 2, ...) - 2 |e_N><e_N| keeps exactly the mass that the limit T keeps: ||P_N phi||^2 =
    phi_1^2 + phi_N^2 -> phi_1^2 = ||1_[0,1](T) phi||^2."""
    dim = 201
    phi = _phi(dim)
    T, _ = pollution_compression(1, dim)
    resolvent = np.linalg.inv(T + np.eye(dim))
    gap_mass, res_err, open_mass = [], [], []
    for n in (2, 5, 10, 25, 50, 100):
        T, V = pollution_compression(n, dim)
        Tn = V.T @ T @ V
        w = np.linalg.eigvalsh(Tn)
        in_gap = w[(w > 0.5) & (w < 1.5)]
        assert len(in_gap) == 1 and math.isclose(in_gap[0], 1.0, rel_tol=1e-12)
        PF = compressed_projection(T, V, 0.5, 1.5)
        chi = (basis(dim, 2 * n) + basis(dim, 2 * n + 1)) / math.sqrt(2)
        assert np.allclose(PF, np.outer(chi, chi), atol=1e-12)
        gap_mass.append(float(phi @ PF @ phi))
        assert math.isclose(gap_mass[-1], (phi[2 * n - 1] + phi[2 * n]) ** 2 / 2, rel_tol=1e-10)
        Rn = V @ np.linalg.inv(Tn + np.eye(2 * n)) @ V.T
        res_err.append(float(np.linalg.norm((Rn - resolvent) @ phi)))
        PG = compressed_projection(T, V, 0.0, 0.5 - 1e-9)
        open_mass.append(float(phi @ PG @ phi))
    limit_open = float(np.sum(phi[0::2] ** 2))  # 1_G(T): the eigenvalue-0 coordinates e_1, e_3, ...
    assert all(b < a for a, b in zip(gap_mass, gap_mass[1:])) and gap_mass[-1] < 1e-4
    assert all(b < a for a, b in zip(res_err, res_err[1:])) and res_err[-1] < 0.01
    assert all(b >= a for a, b in zip(open_mass, open_mass[1:])) and open_mass[-1] <= limit_open + 1e-15
    assert limit_open - open_mass[-1] < 1e-3
    # survival + escape hybrid
    base = np.diag([0.3] + [2.0] * (dim - 1))
    keep = phi[0] ** 2
    for n in (5, 20, 80, 160):
        Tn = base - 2.0 * np.outer(basis(dim, n), basis(dim, n))
        P = spectral_projection(Tn, 0.0, 1.0)
        assert round(np.trace(P)) == 2
        assert math.isclose(float(phi @ P @ phi), keep + phi[n - 1] ** 2, rel_tol=1e-12)
        assert float(np.linalg.norm((Tn - base) @ phi)) == 2.0 * phi[n - 1]
    assert float(phi @ spectral_projection(base, 0, 1) @ phi) == keep


def test_weak_limit_without_lower_semicontinuity_reads_above_threshold():
    """Sharpness (drop lower semicontinuity): psi_N = (e_1 + e_N)/sqrt 2, T_N = L (I - |psi_N><psi_N|), l = 1 < L/2.
    The overlap ||P_N e_1||^2 = 1/2 is uniform in N (no escape) and psi_N -> e_1/sqrt 2 weakly, but T_N converges only
    weakly, to T_w = L (I - |e_1><e_1|/2), whose spectrum {L/2, L} misses [0, l]: the normalised weak limit e_1 reads
    L/2 > l, and with L_N = N the reading diverges while the overlap stays 1/2.  Lower semicontinuity fails:
    q_N(psi_N) = 0 < q_w(e_1/sqrt 2) = L/4.  The survival bound limsup ||P_N phi||^2 <= ||1_[0,l](T_w) phi||^2 = 0 fails,
    so weak (form) convergence cannot replace strong resolvent convergence in Theorem I.2."""
    dim, big, ell = 64, 6.0, 1.0
    e1 = basis(dim, 1)
    Tw = big * (np.eye(dim) - 0.5 * np.outer(e1, e1))
    assert np.allclose(np.unique(np.round(np.linalg.eigvalsh(Tw), 12)), [big / 2, big])
    assert float(np.trace(spectral_projection(Tw, 0, ell))) == 0.0
    for n in range(2, dim + 1, 7):
        Tn = weak_limit_countermodel(n, big, dim)
        P = spectral_projection(Tn, 0, ell)
        psi = (e1 + basis(dim, n)) / math.sqrt(2)
        assert round(np.trace(P)) == 1 and np.allclose(P, np.outer(psi, psi), atol=1e-12)
        assert math.isclose(float(e1 @ P @ e1), 0.5, rel_tol=1e-12)
        assert abs(float(psi @ Tn @ psi)) < 1e-12  # q_N(psi_N) = 0
        if n > 4:  # matrix elements on fixed labels already equal the weak limit
            assert np.allclose(Tn[:4, :4], Tw[:4, :4], atol=1e-12)
        assert math.isclose(float(np.linalg.norm((Tn - Tw) @ e1)), big / 2, rel_tol=1e-12)  # no strong limit
        Tg = weak_limit_countermodel(n, float(n), dim)  # L_N = N
        assert math.isclose(float(e1 @ Tg @ e1), n / 2, rel_tol=1e-12)
        assert math.isclose(float(e1 @ spectral_projection(Tg, 0, ell) @ e1), 0.5 if n > 1 else 0.0, rel_tol=1e-12)
    w_lim = e1 / math.sqrt(2)
    assert math.isclose(float(w_lim @ Tw @ w_lim), big / 4) and float(e1 @ Tw @ e1) == big / 2 > ell
    # contrast: under norm (hence strong resolvent) convergence T_N = T + S/N the accepted eigenvectors converge to
    # a vector accepted by the limit T (Theorem I.2 (iii))
    rng = np.random.default_rng(22)
    G = rng.standard_normal((dim, dim))
    S = G @ G.T / dim
    base = np.diag([0.3] + [2.0] * (dim - 1))
    for n in (4, 16, 64, 256):
        P = spectral_projection(base + S / n, 0, ell)
        assert round(np.trace(P)) == 1
        acc = np.linalg.eigh(base + S / n)[1][:, 0]
        assert abs(float(acc @ e1)) > 1 - 2.0 / n and float(e1 @ spectral_projection(base, 0, ell) @ e1) == 1.0


def test_endpoint_threshold_and_finite_rank_reference_projection():
    """Theorem I.2 (ii)-(iv).  Endpoint: T_N = (l + 1/N) I -> l I gives P_N = 0 at every N although 1_[0,l](l I) = I,
    so survival implies overlap only at thresholds l' > l (there P_N = I once 1/N < l' - l).  Finite-rank reference
    projection Q: Tr(Q P_N) = sum_i ||P_N q_i||^2 is the overlap criterion in trace form; it vanishes in the limit for
    the mode shift and for Audit 17's monotone escaping basis at every threshold (their generalised resolvents tend
    to 0 on fixed vectors: empty limiting form domain, (iv)).  On varying spaces H_N = span(e_1..e_2N) the generalised
    resolvent V_N (T_N + 1)^{-1} V_N^* is exactly zero on H_N^perp."""
    dim, ell = 50, 1.0
    for n in (1, 3, 10, 100, 1000):
        T = endpoint_family(n, ell, dim)
        assert float(np.trace(spectral_projection(T, 0, ell))) == 0.0
        lp = ell + 0.01
        expected = dim if 1 / n <= 0.01 else 0
        assert round(np.trace(spectral_projection(T, 0, lp))) == expected
    assert round(np.trace(spectral_projection(ell * np.eye(dim), 0, ell))) == dim
    # finite-rank reference projection onto span(e_1, e_2, e_3)
    dim = 300
    Q = np.zeros((dim, dim))
    Q[:3, :3] = np.eye(3)
    for n in (8, 32, 128):
        P = spectral_projection(mode_shift_clock(n, dim), 0, 0.5)
        assert math.isclose(float(np.trace(Q @ P)), sum(float(np.linalg.norm(P @ basis(dim, i)) ** 2) for i in (1, 2, 3)),
                            abs_tol=1e-14)
        assert float(np.trace(Q @ P)) == 0.0  # the escaping eigenvector e_N has left span(e_1, e_2, e_3)
    phi = _phi(dim)
    for thr in (0.5, 5.0, 50.0):
        masses = []
        for n in (16, 64, 128, 256):
            E = escaping_basis_clock(n, dim)
            masses.append(float(phi @ spectral_projection(E, 0, thr) @ phi))
            R = generalized_resolvent(E, dim)
            exact = math.sqrt(float(np.sum(phi[:n] ** 2)) / (n + 1) ** 2 + float(np.sum(phi[n:] ** 2)))
            assert math.isclose(float(np.linalg.norm(R @ phi)), exact, rel_tol=1e-12)
            assert np.allclose(R @ (E + np.eye(dim)), np.eye(dim), atol=1e-12)  # (E + 1)^{-1}, no other shift
        assert masses[-1] < masses[1] and masses[-1] < 0.06
        if thr < 16:
            assert all(b < a for a, b in zip(masses, masses[1:]))
    # varying spaces H_N = span(e_1..e_2n) inside C^dim: R_N = V_N (E_N + 1)^{-1} V_N^* vanishes on H_N^perp
    for n in (16, 64, 128):
        m = 2 * n
        E_small = escaping_basis_clock(n, m)
        R = generalized_resolvent(E_small, dim)
        assert not np.any(R[m:, :]) and not np.any(R[:, m:])  # identically zero on the orthogonal complement
        assert np.allclose(R[:m, :m] @ (E_small + np.eye(m)), np.eye(m), atol=1e-12)
        exact = math.sqrt(float(np.sum(phi[:n] ** 2)) / (n + 1) ** 2 + float(np.sum(phi[n:m] ** 2)))
        assert math.isclose(float(np.linalg.norm(R @ phi)), exact, rel_tol=1e-12)
