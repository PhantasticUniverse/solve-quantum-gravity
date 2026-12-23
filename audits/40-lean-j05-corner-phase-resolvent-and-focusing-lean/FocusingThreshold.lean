-- SPDX-License-Identifier: MIT
import Init.Data.Rat.Lemmas
import Init.Grind.Ordered.Rat

/-! Core Lean 4.36.0 (Init-only) formalization for Audit 40 (C06 / C07 / J05):
Noncommuting isospectral focusing-family derivative floor, exact 2x2 spectrum
and commutator of `P_0 + P_theta`, rational Taylor cosine lower bound, and,
given the analytic lower and upper plateau estimates and a rational cosine
upper estimate, the explicit rational denominator constants `1536` and `64`.

Scope: This module proves exact rational/algebraic identities and inequalities.
The analytic Taylor upper bound `cos theta <= 1 - theta^2/2 + theta^4/24`,
smooth switching profiles, blockwise absolute continuity, integral matrix
ordering, and the certified 65-state vs. infinite-rank computation are external
analytic and interval-arithmetic components (Audit 39); no exponential identity,
cosine realization, matrix integral, or minimum-eigenvalue characterization is
formalized here.
-/

namespace FocusingThreshold

/-- Symmetric/general 2x2 rational matrix `(a, b; c, d)`. -/
structure Mat2 where
  a : Rat
  b : Rat
  c : Rat
  d : Rat

/-- Trace of a 2x2 matrix. -/
def mat2Trace (M : Mat2) : Rat :=
  M.a + M.d

/-- Determinant of a 2x2 matrix. -/
def mat2Det (M : Mat2) : Rat :=
  M.a * M.d - M.b * M.c

/-- Characteristic polynomial `det(lam * I - M)`. -/
def mat2CharPoly (M : Mat2) (lam : Rat) : Rat :=
  lam * lam - mat2Trace M * lam + mat2Det M

/-- Entrywise addition of 2x2 matrices. -/
def mat2Add (M N : Mat2) : Mat2 :=
  ⟨M.a + N.a, M.b + N.b, M.c + N.c, M.d + N.d⟩

/-- Entrywise subtraction of 2x2 matrices. -/
def mat2Sub (M N : Mat2) : Mat2 :=
  ⟨M.a - N.a, M.b - N.b, M.c - N.c, M.d - N.d⟩

/-- Matrix multiplication of 2x2 matrices. -/
def mat2Mul (M N : Mat2) : Mat2 :=
  ⟨M.a * N.a + M.b * N.c, M.a * N.b + M.b * N.d,
   M.c * N.a + M.d * N.c, M.c * N.b + M.d * N.d⟩

/-- Matrix commutator `[M, N] = M N - N M`. -/
def mat2Comm (M N : Mat2) : Mat2 :=
  mat2Sub (mat2Mul M N) (mat2Mul N M)

/-- Rank-one projection `P_0 = [[1, 0], [0, 0]]`. -/
def proj0 : Mat2 :=
  ⟨1, 0, 0, 0⟩

/-- Rank-one projection `P_theta = [[c^2, c*s], [c*s, s^2]]`. -/
def projTheta (c s : Rat) : Mat2 :=
  ⟨c * c, c * s, c * s, s * s⟩

private theorem rat_div_pos {a b : Rat} (ha : 0 < a) (hb : 0 < b) : 0 < a / b := by
  apply Rat.lt_of_mul_lt_mul_right (c := b) _ (Rat.le_of_lt hb)
  rw [Rat.zero_mul, Rat.div_mul_cancel (Rat.ne_of_gt hb)]
  exact ha

private theorem rat_div_le_iff {a b c : Rat} (hb : 0 < b) : a / b ≤ c ↔ a ≤ c * b := by
  constructor
  · intro h
    have hmul := Rat.mul_le_mul_of_nonneg_right h (Rat.le_of_lt hb)
    rwa [Rat.div_mul_cancel (Rat.ne_of_gt hb)] at hmul
  · intro h
    apply Rat.le_of_mul_le_mul_right (c := b) _ hb
    rwa [Rat.div_mul_cancel (Rat.ne_of_gt hb)]

private theorem rat_le_div_iff {a b c : Rat} (hc : 0 < c) : a ≤ b / c ↔ a * c ≤ b := by
  constructor
  · intro h
    have hmul := Rat.mul_le_mul_of_nonneg_right h (Rat.le_of_lt hc)
    rwa [Rat.div_mul_cancel (Rat.ne_of_gt hc)] at hmul
  · intro h
    apply Rat.le_of_mul_le_mul_right (c := c) _ hc
    rwa [Rat.div_mul_cancel (Rat.ne_of_gt hc)]

private theorem rat_sq_nonneg (x : Rat) : 0 ≤ x * x := by
  by_cases h : 0 ≤ x
  · exact Rat.mul_nonneg h h
  · have hn : 0 ≤ -x := by grind
    have hp := Rat.mul_nonneg hn hn
    grind

-- ============================================================================
-- L8a-L8d: Rotating Focusing Family Floor, Spectrum, Cosine Bound & Threshold
-- ============================================================================

/-- L8a: Exact positive focusing derivative floor during eigendirection rotation.
For every rational `m >= 0` and `0 < s <= 1` (representing `n^{-d}`), setting
`theta = s / (8 * (1 + m))` guarantees `0 < theta <= 1/8`, `9 * m * theta <= 9/8`,
and the uniform strict positivity floor `2 - 9 * m * theta >= 7/8`. -/
theorem focusing_rotation_derivative_floor (m s : Rat)
    (hm : 0 ≤ m) (hs0 : 0 < s) (hs1 : s ≤ 1) :
    let theta := s / (8 * (1 + m))
    0 < theta ∧
    theta ≤ 1 / 8 ∧
    9 * m * theta ≤ 9 / 8 ∧
    (7 : Rat) / 8 ≤ 2 - 9 * m * theta := by
  have hden_pos : 0 < 8 * (1 + m) := by grind
  have htheta_pos : 0 < s / (8 * (1 + m)) := rat_div_pos hs0 hden_pos
  have htheta_le : s / (8 * (1 + m)) ≤ 1 / 8 := by
    rw [rat_div_le_iff hden_pos]
    grind
  have h9m_le : 9 * m * (s / (8 * (1 + m))) ≤ 9 / 8 := by
    have hms_le : m * s ≤ 1 + m := by
      have h1 := Rat.mul_le_mul_of_nonneg_left hs1 hm
      grind
    have hprod_le : 9 * m * s ≤ (9 / 8) * (8 * (1 + m)) := by
      grind
    have hlhs : 9 * m * (s / (8 * (1 + m))) = (9 * m * s) / (8 * (1 + m)) := by
      rw [Rat.div_def, Rat.div_def]
      grind
    rw [hlhs, rat_div_le_iff hden_pos]
    exact hprod_le
  refine ⟨htheta_pos, htheta_le, h9m_le, by grind⟩

/-- L8b: Exact 2x2 spectrum, idempotence, and commutator of `P_0 + P_theta`.
Under `c^2 + s^2 = 1`, both `P_0` and `P_theta` are idempotent, their sum has
trace `2`, determinant `s^2 = (1 - c) * (1 + c)`, exact characteristic polynomial
`(lam - (1 - c)) * (lam - (1 + c))` (with roots exactly `1 - c` and `1 + c`),
and commutator `[[0, c*s], [-c*s, 0]]` (nonzero whenever `c * s != 0`). -/
theorem rank_one_projection_sum_spectrum (c s : Rat) (hunit : c * c + s * s = 1) :
    let sumP := mat2Add proj0 (projTheta c s)
    mat2Mul proj0 proj0 = proj0 ∧
    mat2Mul (projTheta c s) (projTheta c s) = projTheta c s ∧
    mat2Trace sumP = 2 ∧
    mat2Det sumP = s * s ∧
    s * s = (1 - c) * (1 + c) ∧
    (∀ lam : Rat, mat2CharPoly sumP lam = (lam - (1 - c)) * (lam - (1 + c))) ∧
    (∀ lam : Rat, mat2CharPoly sumP lam = 0 ↔ lam = 1 - c ∨ lam = 1 + c) ∧
    mat2Comm proj0 (projTheta c s) = ⟨0, c * s, -(c * s), 0⟩ ∧
    (c * s ≠ 0 → mat2Comm proj0 (projTheta c s) ≠ ⟨0, 0, 0, 0⟩) := by
  have hid0 : mat2Mul proj0 proj0 = proj0 := by
    unfold mat2Mul proj0
    congr 1 <;> grind
  have hidT : mat2Mul (projTheta c s) (projTheta c s) = projTheta c s := by
    unfold mat2Mul projTheta
    have ha : c * c * (c * c) + c * s * (c * s) = c * c := by
      calc
        c * c * (c * c) + c * s * (c * s) = c * c * (c * c + s * s) := by grind
        _ = c * c := by rw [hunit]; grind
    have hb : c * c * (c * s) + c * s * (s * s) = c * s := by
      calc
        c * c * (c * s) + c * s * (s * s) = c * s * (c * c + s * s) := by grind
        _ = c * s := by rw [hunit]; grind
    have hc : c * s * (c * c) + s * s * (c * s) = c * s := by
      calc
        c * s * (c * c) + s * s * (c * s) = c * s * (c * c + s * s) := by grind
        _ = c * s := by rw [hunit]; grind
    have hd : c * s * (c * s) + s * s * (s * s) = s * s := by
      calc
        c * s * (c * s) + s * s * (s * s) = s * s * (c * c + s * s) := by grind
        _ = s * s := by rw [hunit]; grind
    simp only [ha, hb, hc, hd]
  have htr : mat2Trace (mat2Add proj0 (projTheta c s)) = 2 := by
    unfold mat2Trace mat2Add proj0 projTheta
    grind
  have hdet : mat2Det (mat2Add proj0 (projTheta c s)) = s * s := by
    unfold mat2Det mat2Add proj0 projTheta
    grind
  have hfac_det : s * s = (1 - c) * (1 + c) := by grind
  have hchar : ∀ lam : Rat,
      mat2CharPoly (mat2Add proj0 (projTheta c s)) lam =
        (lam - (1 - c)) * (lam - (1 + c)) := by
    intro lam
    unfold mat2CharPoly
    rw [htr, hdet, hfac_det]
    grind
  have hroots : ∀ lam : Rat,
      mat2CharPoly (mat2Add proj0 (projTheta c s)) lam = 0 ↔
        lam = 1 - c ∨ lam = 1 + c := by
    intro lam
    rw [hchar lam]
    constructor
    · intro h
      rcases Rat.mul_eq_zero.mp h with h1 | h2
      · exact Or.inl (by grind)
      · exact Or.inr (by grind)
    · intro h
      rcases h with h1 | h2
      · subst h1; grind
      · subst h2; grind
  have hcomm : mat2Comm proj0 (projTheta c s) = ⟨0, c * s, -(c * s), 0⟩ := by
    unfold mat2Comm mat2Sub mat2Mul proj0 projTheta
    congr 1 <;> grind
  refine ⟨hid0, hidT, htr, hdet, hfac_det, hchar, hroots, hcomm, ?_⟩
  intro hne heq
  rw [hcomm] at heq
  have hb0 : c * s = 0 := congrArg Mat2.b heq
  exact hne hb0

/-- L8c: Rational Taylor cosine lower bound on `[0, 1/8]`.
Given the elementary upper bound `c <= 1 - theta^2 / 2 + theta^4 / 24`, we obtain
`theta^2 * (12 - theta^2) / 24 <= 1 - c`, with coefficient `(12 - theta^2) / 24 >= 767 / 1536 > 1 / 4`,
hence `theta^2 / 4 <= 1 - c` with substantial headroom. -/
theorem cos_lower_bound_polynomial (theta c : Rat)
    (hth0 : 0 ≤ theta) (hth1 : theta ≤ 1 / 8)
    (hcos : c ≤ 1 - (theta * theta) / 2 + (theta * theta) * (theta * theta) / 24) :
    (theta * theta) * (12 - theta * theta) / 24 ≤ 1 - c ∧
    (767 : Rat) / 1536 ≤ (12 - theta * theta) / 24 ∧
    (theta * theta) / 4 ≤ 1 - c := by
  have hsq_nn : 0 ≤ theta * theta := rat_sq_nonneg theta
  have hsq_le : theta * theta ≤ 1 / 64 := by
    have h1 := Rat.mul_le_mul_of_nonneg_left hth1 hth0
    have h2 := Rat.mul_le_mul_of_nonneg_right hth1 (by grind : (0 : Rat) ≤ 1 / 8)
    grind
  have hstep : (theta * theta) * (12 - theta * theta) / 24 ≤ 1 - c := by
    have hid : (theta * theta) / 2 - (theta * theta) * (theta * theta) / 24 =
        (theta * theta) * (12 - theta * theta) / 24 := by
      rw [Rat.div_def, Rat.div_def, Rat.div_def]
      grind
    grind
  have hcoef : (767 : Rat) / 1536 ≤ (12 - theta * theta) / 24 := by
    rw [rat_le_div_iff (by grind : (0 : Rat) < 24)]
    grind
  have hquarter : (theta * theta) / 4 ≤ 1 - c := by
    have hcmp : (theta * theta) / 4 ≤ (theta * theta) * (12 - theta * theta) / 24 := by
      rw [rat_le_div_iff (by grind : (0 : Rat) < 24)]
      have hmul := Rat.mul_le_mul_of_nonneg_left (by grind : (6 : Rat) ≤ 12 - theta * theta) hsq_nn
      grind
    exact Rat.le_trans hcmp hstep
  exact ⟨hstep, hcoef, hquarter⟩

/-- L8d: Given the analytic lower and upper plateau estimates and a rational cosine
upper estimate, derives the explicit rational denominator constants `1536` and `64`.
Combining L8a (`theta = s / (8 * (1 + m))`), L8c (`1 - c >= theta^2 / 4`), the analytic
plateau bounds (`hL_lo`, `hL_hi`), and the rational cosine upper estimate (`hcos`)
yields `1536 = 6 * 4 * 64` and `64 = 8^2` (matching Audit 39 PROOF.md §2.1).
The inputs `e1`, `em1`, `c`, and `Lmin` are arbitrary rationals; Lean establishes no
exponential identity, cosine realization, matrix integral, or minimum-eigenvalue
characterization here. -/
theorem focusing_two_plateau_and_threshold
    (m w s c e1 em1 Lmin : Rat)
    (hm : 0 ≤ m) (hw : 0 ≤ w) (hs0 : 0 < s) (hs1 : s ≤ 1)
    (hem1 : 0 ≤ em1)
    (hcos : let theta := s / (8 * (1 + m))
      c ≤ 1 - (theta * theta) / 2 + (theta * theta) * (theta * theta) / 24)
    (hL_lo : w * em1 / 6 * (1 - c) ≤ Lmin)
    (hL_hi : let theta := s / (8 * (1 + m))
      Lmin ≤ w * (e1 - 1) + w * e1 * em1 * (theta * theta)) :
    w * em1 * (s * s) / (1536 * (1 + m) * (1 + m)) ≤ Lmin ∧
    Lmin ≤ w * (e1 - 1) + w * e1 * em1 * (s * s) / (64 * (1 + m) * (1 + m)) := by
  let theta := s / (8 * (1 + m))
  have hfl := focusing_rotation_derivative_floor m s hm hs0 hs1
  have hth0 : 0 ≤ theta := Rat.le_of_lt hfl.1
  have hth1 : theta ≤ 1 / 8 := hfl.2.1
  have hden1_pos : 0 < 1 + m := by grind
  have h8_ne : (8 * (1 + m)) ≠ 0 := by grind
  have hcb := (cos_lower_bound_polynomial theta c hth0 hth1 hcos).2.2
  have htheta_sq : theta * theta = (s * s) / (64 * (1 + m) * (1 + m)) := by
    have h64_pos : 0 < 64 * (1 + m) * (1 + m) :=
      Rat.mul_pos (Rat.mul_pos (by grind : (0 : Rat) < 64) hden1_pos) hden1_pos
    have h64_ne : 64 * (1 + m) * (1 + m) ≠ 0 := Rat.ne_of_gt h64_pos
    symm
    have hmul : theta * (8 * (1 + m)) = s := Rat.div_mul_cancel h8_ne
    have hsq_eq : (theta * theta) * (64 * (1 + m) * (1 + m)) = s * s := by
      calc
        (theta * theta) * (64 * (1 + m) * (1 + m))
            = (theta * (8 * (1 + m))) * (theta * (8 * (1 + m))) := by grind
        _ = s * s := by rw [hmul]
    have hsub_mul : ((s * s) / (64 * (1 + m) * (1 + m)) - theta * theta) *
        (64 * (1 + m) * (1 + m)) =
        (s * s) / (64 * (1 + m) * (1 + m)) * (64 * (1 + m) * (1 + m)) -
          (theta * theta) * (64 * (1 + m) * (1 + m)) := by grind
    have hcancel : ((s * s) / (64 * (1 + m) * (1 + m)) - theta * theta) *
        (64 * (1 + m) * (1 + m)) = 0 := by
      rw [hsub_mul, Rat.div_mul_cancel h64_ne, hsq_eq]
      grind
    rcases Rat.mul_eq_zero.mp hcancel with h0 | h0
    · grind
    · exact False.elim (h64_ne h0)
  have hlo : w * em1 * (s * s) / (1536 * (1 + m) * (1 + m)) ≤ Lmin := by
    have hcoef_nn : 0 ≤ w * em1 / 6 := by
      rw [Rat.div_def]
      exact Rat.mul_nonneg (Rat.mul_nonneg hw hem1) (by grind)
    have hstep := Rat.mul_le_mul_of_nonneg_left hcb hcoef_nn
    have heq : w * em1 / 6 * (theta * theta / 4) =
        w * em1 * (s * s) / (1536 * (1 + m) * (1 + m)) := by
      rw [htheta_sq, Rat.div_def, Rat.div_def, Rat.div_def, Rat.div_def]
      grind
    rw [heq] at hstep
    exact Rat.le_trans hstep hL_lo
  have hhi : Lmin ≤ w * (e1 - 1) + w * e1 * em1 * (s * s) / (64 * (1 + m) * (1 + m)) := by
    have heq : w * e1 * em1 * (theta * theta) =
        w * e1 * em1 * (s * s) / (64 * (1 + m) * (1 + m)) := by
      rw [htheta_sq, Rat.div_def, Rat.div_def]
      grind
    have hL_hi' : Lmin ≤ w * (e1 - 1) + w * e1 * em1 * (theta * theta) := hL_hi
    rw [heq] at hL_hi'
    exact hL_hi'
  exact ⟨hlo, hhi⟩

end FocusingThreshold
