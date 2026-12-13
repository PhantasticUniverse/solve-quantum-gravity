"""Exact division-free integer Bareiss linear algebra (determinant, rank, Pfaffian check).

All core routines operate strictly on arbitrary-precision Python ``int`` objects with zero
floating-point arithmetic, zero ``fractions.Fraction`` overhead, and exact divisibility
assertions at every Bareiss elimination step.

Mathematical basis:
  - Standard Bareiss (1968) fraction-free Gaussian elimination on an ``n x n`` integer matrix
    computes ``det(A)`` in ``O(n^3)`` exact integer operations via
      a^(k)_{ij} = (a^(k-1)_{kk} a^(k-1)_{ij} - a^(k-1)_{ik} a^(k-1)_{kj}) // a^(k-2)_{k-1,k-1},
    where the division is guaranteed exact (remainder 0) by Sylvester's determinant identity.
  - Complete-pivoting Bareiss computes the exact rank ``r`` of any rectangular ``m x n`` integer
    matrix together with a certified nonzero ``r x r`` minor (exact determinant of the pivoted
    leading ``r x r`` submatrix) and verifies that all remaining entries vanish identically.
  - For rational SymPy matrices, ``rational_matrix_to_scaled_int`` clears denominators via the
    exact LCM of each row (or global LCM), returning an integer matrix ``M_int`` and exact
    positive integer scale factor ``scale`` such that ``M_int = scale * M``.
"""

from __future__ import annotations

import math
from typing import Sequence

import sympy as sp


def _copy_int_matrix(matrix: Sequence[Sequence[int]]) -> list[list[int]]:
    rows = len(matrix)
    if rows == 0:
        return []
    cols = len(matrix[0])
    out: list[list[int]] = []
    for row in matrix:
        if len(row) != cols:
            raise ValueError("Matrix must be rectangular.")
        int_row: list[int] = []
        for entry in row:
            if isinstance(entry, bool) or not isinstance(entry, int):
                raise TypeError(f"Bareiss kernel requires exact Python int entries, got {type(entry).__name__}.")
            int_row.append(entry)
        out.append(int_row)
    return out


def bareiss_det_int(matrix: Sequence[Sequence[int]]) -> int:
    """Compute the exact determinant of a square integer matrix via division-free Bareiss elimination."""
    a = _copy_int_matrix(matrix)
    n = len(a)
    if n == 0:
        return 1
    if len(a[0]) != n:
        raise ValueError(f"bareiss_det_int requires a square matrix, got {n}x{len(a[0])}.")

    sign = 1
    prev_pivot = 1

    for k in range(n - 1):
        pivot_row = None
        for i in range(k, n):
            if a[i][k] != 0:
                pivot_row = i
                break
        if pivot_row is None:
            return 0
        if pivot_row != k:
            a[k], a[pivot_row] = a[pivot_row], a[k]
            sign = -sign

        pivot = a[k][k]
        for i in range(k + 1, n):
            aik = a[i][k]
            for j in range(k + 1, n):
                num = pivot * a[i][j] - aik * a[k][j]
                if num % prev_pivot != 0:
                    raise ArithmeticError("Sylvester exact-divisibility invariant violated in Bareiss step.")
                a[i][j] = num // prev_pivot
            a[i][k] = 0
        prev_pivot = pivot

    return sign * a[n - 1][n - 1]


def bareiss_rank_and_minor_int(matrix: Sequence[Sequence[int]]) -> dict[str, object]:
    """Compute exact rank and a certified nonzero ``r x r`` minor via complete-pivoting Bareiss.

    Returns a dictionary containing:
      - ``rank``: exact rank ``r`` over Q.
      - ``row_pivots``: tuple of ``r`` original row indices forming a full-rank submatrix.
      - ``col_pivots``: tuple of ``r`` original column indices forming a full-rank submatrix.
      - ``minor_det``: exact nonzero determinant of the ``r x r`` submatrix indexed by
        ``(row_pivots, col_pivots)`` (signed according to the original row/col pivot order).
      - ``last_pivot``: exact final Bareiss pivot (equals ``+/- minor_det``).
    """
    a = _copy_int_matrix(matrix)
    m = len(a)
    if m == 0:
        return {"rank": 0, "row_pivots": (), "col_pivots": (), "minor_det": 1, "last_pivot": 1}
    n = len(a[0])
    row_perm = list(range(m))
    col_perm = list(range(n))

    prev_pivot = 1
    rank = 0
    max_rank = min(m, n)

    for k in range(max_rank):
        best_pos = None
        best_abs = None
        for i in range(k, m):
            for j in range(k, n):
                val = a[i][j]
                if val != 0:
                    av = abs(val)
                    if best_abs is None or av < best_abs:
                        best_abs = av
                        best_pos = (i, j)
        if best_pos is None:
            break

        pi, pj = best_pos
        if pi != k:
            a[k], a[pi] = a[pi], a[k]
            row_perm[k], row_perm[pi] = row_perm[pi], row_perm[k]
        if pj != k:
            for row in a:
                row[k], row[pj] = row[pj], row[k]
            col_perm[k], col_perm[pj] = col_perm[pj], col_perm[k]

        pivot = a[k][k]
        for i in range(k + 1, m):
            aik = a[i][k]
            for j in range(k + 1, n):
                num = pivot * a[i][j] - aik * a[k][j]
                if num % prev_pivot != 0:
                    raise ArithmeticError("Sylvester exact-divisibility invariant violated in Bareiss rank step.")
                a[i][j] = num // prev_pivot
            a[i][k] = 0
        prev_pivot = pivot
        rank += 1

    # Verify all remaining trailing entries are identically zero.
    for i in range(rank, m):
        for j in range(rank, n):
            if a[i][j] != 0:
                raise ArithmeticError("Nonzero trailing entry after Bareiss rank termination.")

    row_pivots = tuple(row_perm[:rank])
    col_pivots = tuple(col_perm[:rank])
    if rank == 0:
        minor_det = 1
    else:
        sub = [[matrix[i][j] for j in col_pivots] for i in row_pivots]
        minor_det = bareiss_det_int(sub)
        if abs(minor_det) != abs(prev_pivot):
            raise ArithmeticError("Certified minor determinant magnitude does not match Bareiss final pivot.")

    return {
        "rank": rank,
        "row_pivots": row_pivots,
        "col_pivots": col_pivots,
        "minor_det": minor_det,
        "last_pivot": prev_pivot,
    }


def bareiss_pfaffian_int(skew_matrix: Sequence[Sequence[int]]) -> int:
    """Compute the exact integer Pfaffian of an even-dimensional skew-symmetric integer matrix.

    Uses the Parlett-Reid / exact integer Schur-complement recursion (equivalently
    fraction-free skew Bareiss elimination) and cross-checks ``pf**2 == bareiss_det_int(A)``.
    """
    a = _copy_int_matrix(skew_matrix)
    n = len(a)
    if n == 0:
        return 1
    if len(a[0]) != n:
        raise ValueError("Pfaffian requires a square matrix.")
    for i in range(n):
        if a[i][i] != 0:
            raise ValueError("Pfaffian requires zero diagonal entries.")
        for j in range(i + 1, n):
            if a[i][j] != -a[j][i]:
                raise ValueError("Pfaffian requires a skew-symmetric matrix.")
    if n % 2 == 1:
        return 0

    sign = 1
    prev_pivot = 1
    for k in range(0, n, 2):
        # Find a nonzero entry a[k][j] for j > k
        piv_j = None
        for j in range(k + 1, n):
            if a[k][j] != 0:
                piv_j = j
                break
        if piv_j is None:
            return 0
        if piv_j != k + 1:
            # Simultaneous row and column swap (k+1 <-> piv_j) preserves skew-symmetry and flips Pfaffian sign
            a[k + 1], a[piv_j] = a[piv_j], a[k + 1]
            for row in a:
                row[k + 1], row[piv_j] = row[piv_j], row[k + 1]
            sign = -sign

        pivot = a[k][k + 1]
        for i in range(k + 2, n):
            aki = a[k][i]
            ak1i = a[k + 1][i]
            for j in range(i + 1, n):
                akj = a[k][j]
                ak1j = a[k + 1][j]
                # Exact skew-symmetric Bareiss update (2x2 Pfaffian identity):
                # a_new[i][j] = (pivot * a[i][j] - aki * ak1j + ak1i * akj) // prev_pivot
                num = pivot * a[i][j] - aki * ak1j + ak1i * akj
                if num % prev_pivot != 0:
                    raise ArithmeticError("Skew-Bareiss exact-divisibility invariant violated.")
                val = num // prev_pivot
                a[i][j] = val
                a[j][i] = -val
        prev_pivot = pivot

    pf = sign * prev_pivot
    det = bareiss_det_int(skew_matrix)
    if pf * pf != det:
        raise ArithmeticError(f"Pfaffian identity violated: pf^2={pf * pf} != det={det}.")
    return pf


def rational_matrix_to_scaled_int(matrix: sp.Matrix) -> tuple[list[list[int]], int]:
    """Scale a rational SymPy matrix by the global LCM of denominators into an exact integer matrix."""
    lcm_den = 1
    entries: list[list[sp.Rational]] = []
    for i in range(matrix.rows):
        row_rats: list[sp.Rational] = []
        for j in range(matrix.cols):
            val = sp.Rational(matrix[i, j])
            lcm_den = math.lcm(lcm_den, int(val.q))
            row_rats.append(val)
        entries.append(row_rats)
    scaled = [[int(val.p) * (lcm_den // int(val.q)) for val in row] for row in entries]
    return scaled, lcm_den
