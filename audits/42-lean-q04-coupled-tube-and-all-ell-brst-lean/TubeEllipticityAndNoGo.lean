-- SPDX-License-Identifier: MIT
import Init.Data.Rat.Lemmas
import Init.Grind.Ordered.Rat

/-! Core Lean 4.36.0 (Init-only) formalization for Q04 (C09 / T07):
Coupled excised-tube strong-ellipticity classification, `alpha_gf = 1`
non-harmonic `beta_gf` bulk parameter-ellipticity failure plus two-parameter
`(alpha_gf, beta_gf) = (2, 1/4)` positive control, Type I / II / III
Lopatinskii-Shapiro determinants and Jordan nullmodes, excised-tube affine
geometric boundary-condition replica-slope no-go, bulk Euler vs. codimension-2
defect closure accounting, general genus-`g` Riemann-Roch surface determinant
identity, horizon MOTS-vs-extremal Schur equivalence and non-bifurcate
`V_0 * h_VV` departure, consistent-sign Gaussian replica expectation identity,
and fixed-mass power-law width scaling.

All proofs operate directly over Lean 4.36.0's exact rational field `Rat`
(`Init.Data.Rat.Lemmas`, `Init.Grind.Ordered.Rat`) with zero external
dependencies and zero custom axioms.

Scope: This file certifies exact rational polynomial identities, cleared-
denominator matrix determinants, order inequalities, explicit counterexamples,
and finite-dimensional Schur reductions. Continuum PDE/spectral realization,
functional-measure equivalence, higher-genus curved-bulk determinant assembly,
and nonlinear non-Gaussian gravitational measure effects remain separate
analytic obligations.
-/

namespace TubeEllipticityAndNoGo

-- ============================================================================
-- Part I: Exact Rational Helpers & Small Matrix Determinants
-- ============================================================================

private theorem rat_sq (x : Rat) : x ^ 2 = x * x := by
  rw [Rat.pow_succ, Rat.pow_succ, Rat.pow_zero, Rat.one_mul]

private theorem rat_cube (x : Rat) : x ^ 3 = x * x * x := by
  rw [Rat.pow_succ, rat_sq]

private theorem rat_pow4 (x : Rat) : x ^ 4 = x * x * x * x := by
  rw [Rat.pow_succ, rat_cube]

private theorem rat_sq_nonneg (x : Rat) : 0 ≤ x ^ 2 := by
  rw [rat_sq]
  by_cases hx : 0 ≤ x
  · exact Rat.mul_nonneg hx hx
  · have hn : 0 ≤ -x := by grind
    have h := Rat.mul_nonneg hn hn
    grind

private theorem rat_sq_eq_zero_iff (x : Rat) : x ^ 2 = 0 ↔ x = 0 := by
  rw [rat_sq]
  constructor
  · intro h
    by_cases hx : x = 0
    · exact hx
    · have hne : x * x ≠ 0 := fun hz =>
        match Rat.mul_eq_zero.mp hz with
        | Or.inl h0 => hx h0
        | Or.inr h0 => hx h0
      exact absurd h hne
  · intro h
    rw [h]
    grind

private theorem rat_sq_pos_of_ne_zero {x : Rat} (hx : x ≠ 0) : 0 < x ^ 2 := by
  have hnn : 0 ≤ x ^ 2 := rat_sq_nonneg x
  have hne : x ^ 2 ≠ 0 := mt (rat_sq_eq_zero_iff x).mp hx
  grind

private theorem rat_div_pos {a b : Rat} (ha : 0 < a) (hb : 0 < b) : 0 < a / b := by
  rw [Rat.div_def]
  exact Rat.mul_pos ha (Rat.inv_pos.mpr hb)

private theorem rat_mul_ne_zero {a b : Rat} (ha : a ≠ 0) (hb : b ≠ 0) : a * b ≠ 0 := by
  intro hz
  rcases Rat.mul_eq_zero.mp hz with h0 | h0
  · exact ha h0
  · exact hb h0

/-- Exact `2x2` matrix determinant over `Rat`. -/
def det2 (a11 a12 a21 a22 : Rat) : Rat :=
  a11 * a22 - a12 * a21

/-- Exact `3x3` matrix determinant over `Rat`. -/
def det3
    (a11 a12 a13
     a21 a22 a23
     a31 a32 a33 : Rat) : Rat :=
  a11 * det2 a22 a23 a32 a33
    - a12 * det2 a21 a23 a31 a33
    + a13 * det2 a21 a22 a31 a32

/-- Exact `4x4` matrix determinant over `Rat` via cofactor expansion along row 1. -/
def det4
    (a11 a12 a13 a14
     a21 a22 a23 a24
     a31 a32 a33 a34
     a41 a42 a43 a44 : Rat) : Rat :=
  a11 * det3 a22 a23 a24 a32 a33 a34 a42 a43 a44
    - a12 * det3 a21 a23 a24 a31 a33 a34 a41 a43 a44
    + a13 * det3 a21 a22 a24 a31 a32 a34 a41 a42 a44
    - a14 * det3 a21 a22 a23 a31 a32 a33 a41 a42 a43

-- ============================================================================
-- Part II: Bulk `beta_gf` Parameter-Ellipticity Failure
-- ============================================================================

/-- Bulk scalar-sector characteristic quadratic factor `Q_beta(X, mu)` of
`K_{1, beta} - mu k^2 G_DW` in `X = s^2 - 1` and spectral parameter `mu`:
`(1 - 2 b)^2 X^2 + 2 (1 - 2 b - 4 b^2) X mu + mu^2`. -/
def betaBulkPoly (b X mu : Rat) : Rat :=
  (1 - 2 * b) ^ 2 * X ^ 2 + 2 * (1 - 2 * b - 4 * b ^ 2) * X * mu + mu ^ 2

/-- Bulk eigenvalue quadratic polynomial `bulkPolyR(b, r)` for
`r = lambda / p^2 = -mu / X` (with real Euclidean bulk momentum `X = -p^2 < 0`):
`r^2 + 2 (4 b^2 + 2 b - 1) r + (1 - 2 b)^2 = Q_beta(b, -1, r)`. -/
def bulkPolyR (b r : Rat) : Rat :=
  r ^ 2 + 2 * (4 * b ^ 2 + 2 * b - 1) * r + (1 - 2 * b) ^ 2

/-- Reduced discriminant `(B/2)^2 - A C` of `Q_beta(X, mu)` with respect to `mu/X`:
`8 b^2 (2 b^2 + 2 b - 1)`. -/
def betaBulkDisc (b : Rat) : Rat :=
  8 * b ^ 2 * (2 * b ^ 2 + 2 * b - 1)

/-- Exact discriminant and completed-square identities for the bulk non-harmonic
gauge-fixing polynomial `Q_beta(X, mu)` and eigenvalue polynomial `bulkPolyR(b, r)`:
1. Reduced discriminant `(1 - 2 b - 4 b^2)^2 - (1 - 2 b)^2 = 8 b^2 (2 b^2 + 2 b - 1)`.
2. Full quadratic discriminant `(2(1 - 2 b - 4 b^2))^2 - 4(1 - 2 b)^2 = 32 b^2 (2 b^2 + 2 b - 1)`.
3. Completed-square identity:
   `Q_beta(X, mu) = (mu + (1 - 2 b - 4 b^2) X)^2 - betaBulkDisc(b) * X^2`.
4. Eigenvalue reduction `Q_beta(b, X, -r X) = X^2 * bulkPolyR(b, r)` and
   `bulkPolyR(b, r) = (r + (4 b^2 + 2 b - 1))^2 - betaBulkDisc(b)`. -/
theorem beta_bulk_disc_formula (b X mu r : Rat) :
    ((1 - 2 * b - 4 * b ^ 2) ^ 2 - (1 - 2 * b) ^ 2 = betaBulkDisc b) ∧
    ((2 * (1 - 2 * b - 4 * b ^ 2)) ^ 2 - 4 * (1 - 2 * b) ^ 2 = 4 * betaBulkDisc b) ∧
    (betaBulkPoly b X mu =
      (mu + (1 - 2 * b - 4 * b ^ 2) * X) ^ 2 - betaBulkDisc b * X ^ 2) ∧
    (betaBulkPoly b X (-(r * X)) = X ^ 2 * bulkPolyR b r ∧
      bulkPolyR b r = (r + (4 * b ^ 2 + 2 * b - 1)) ^ 2 - betaBulkDisc b) := by
  unfold betaBulkPoly bulkPolyR betaBulkDisc
  simp only [rat_sq]
  refine ⟨by grind, by grind, by grind, by grind, by grind⟩

/-- Exact sign witnesses and strict-positivity obstruction for `betaBulkDisc`:
- Strictly negative at `b = 1/4` (`-3/16`), `b = -1/4` (`-11/16`), and `b = -1` (`-8`),
- Strictly positive at `b = 1/2` (`1`) and `b = 1` (`24`),
- Zero at `b = 0`.
Moreover, for every `b ≠ 0` with `2 b^2 + 2 b - 1 < 0`, `betaBulkDisc b < 0`
and `Q_beta(X, mu) > 0` for every nonzero real (rational) pair `(X, mu) ≠ (0, 0)`,
so the bulk characteristic polynomial admits zero real roots (complex-conjugate
bulk eigenvalues violating parameter-ellipticity). -/
theorem beta_bulk_disc_neg_witnesses :
    (betaBulkDisc ((1 : Rat) / 4) = -(3 : Rat) / 16 ∧ betaBulkDisc ((1 : Rat) / 4) < 0) ∧
    (betaBulkDisc (-(1 : Rat) / 4) = -(11 : Rat) / 16 ∧ betaBulkDisc (-(1 : Rat) / 4) < 0) ∧
    (betaBulkDisc (-1) = -8 ∧ betaBulkDisc (-1) < 0) ∧
    (betaBulkDisc ((1 : Rat) / 2) = 1 ∧ 0 < betaBulkDisc ((1 : Rat) / 2)) ∧
    (betaBulkDisc 1 = 24 ∧ 0 < betaBulkDisc 1) ∧
    (betaBulkDisc 0 = 0) ∧
    (∀ b X mu : Rat, b ≠ 0 → 2 * b ^ 2 + 2 * b - 1 < 0 →
      betaBulkDisc b < 0 ∧
      ((X ≠ 0 ∨ mu ≠ 0) → 0 < betaBulkPoly b X mu)) := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · unfold betaBulkDisc; simp only [rat_sq, Rat.div_def]; grind
  · unfold betaBulkDisc; simp only [rat_sq, Rat.div_def]; grind
  · unfold betaBulkDisc; simp only [rat_sq]; grind
  · unfold betaBulkDisc; simp only [rat_sq, Rat.div_def]; grind
  · unfold betaBulkDisc; simp only [rat_sq]; grind
  · unfold betaBulkDisc; simp only [rat_sq]; grind
  · intro b X mu hb hneg
    have hb2 : 0 < b ^ 2 := rat_sq_pos_of_ne_zero hb
    have hdisc : betaBulkDisc b < 0 := by
      unfold betaBulkDisc
      have h1 : 0 < 8 * b ^ 2 := by grind
      have h2 : 0 < -(2 * b ^ 2 + 2 * b - 1) := by grind
      have h3 : 0 < (8 * b ^ 2) * (-(2 * b ^ 2 + 2 * b - 1)) := Rat.mul_pos h1 h2
      grind
    refine ⟨hdisc, ?_⟩
    intro hne
    rw [(beta_bulk_disc_formula b X mu 0).2.2.1]
    have hsq1 : 0 ≤ (mu + (1 - 2 * b - 4 * b ^ 2) * X) ^ 2 := rat_sq_nonneg _
    by_cases hX : X = 0
    · rcases hne with hX' | hmu
      · exact absurd hX hX'
      · rw [hX]
        have hmu2 : 0 < mu ^ 2 := rat_sq_pos_of_ne_zero hmu
        simp only [rat_sq] at hmu2 ⊢
        grind
    · have hX2 : 0 < X ^ 2 := rat_sq_pos_of_ne_zero hX
      have hpos : 0 < (-betaBulkDisc b) * X ^ 2 := Rat.mul_pos (by grind) hX2
      grind

/-- Cleared factorizations of `Q_beta(X, mu)` at `b = 0` and `b = 1/2`, plus the
explicit sum-of-squares complex-conjugate witness at `b = 1/4`:
1. `Q_0(X, mu) = (X + mu)^2` (harmonic double root `mu = -X`).
2. `Q_{1/2}(X, mu) = mu * (mu - 2 X)` (degenerate zero eigenvalue `mu = 0`).
3. `4 * Q_{1/4}(X, mu) = (X + mu)^2 + 3 mu^2`, strictly positive for every
   nonzero `(X, mu) ≠ (0, 0)`, directly certifying zero real roots at `b = 1/4`. -/
theorem beta_bulk_factorizations_and_complex_witness (X mu : Rat) :
    (betaBulkPoly 0 X mu = (X + mu) ^ 2) ∧
    (betaBulkPoly ((1 : Rat) / 2) X mu = mu * (mu - 2 * X)) ∧
    (4 * betaBulkPoly ((1 : Rat) / 4) X mu = (X + mu) ^ 2 + 3 * mu ^ 2) ∧
    ((X ≠ 0 ∨ mu ≠ 0) →
      0 < 4 * betaBulkPoly ((1 : Rat) / 4) X mu ∧
      betaBulkPoly ((1 : Rat) / 4) X mu ≠ 0) := by
  have hf0 : betaBulkPoly 0 X mu = (X + mu) ^ 2 := by
    unfold betaBulkPoly; simp only [rat_sq]; grind
  have hf12 : betaBulkPoly ((1 : Rat) / 2) X mu = mu * (mu - 2 * X) := by
    unfold betaBulkPoly; simp only [rat_sq, Rat.div_def]; grind
  have hf14 : 4 * betaBulkPoly ((1 : Rat) / 4) X mu = (X + mu) ^ 2 + 3 * mu ^ 2 := by
    unfold betaBulkPoly; simp only [rat_sq, Rat.div_def]; grind
  refine ⟨hf0, hf12, hf14, ?_⟩
  intro hne
  rw [hf14]
  have h1 : 0 ≤ (X + mu) ^ 2 := rat_sq_nonneg _
  have h2 : 0 ≤ mu ^ 2 := rat_sq_nonneg _
  have hpos : 0 < (X + mu) ^ 2 + 3 * mu ^ 2 := by
    by_cases hmu : mu = 0
    · rcases hne with hX | hmu'
      · rw [hmu]
        have hX2 : 0 < X ^ 2 := rat_sq_pos_of_ne_zero hX
        simp only [rat_sq] at hX2 ⊢
        grind
      · exact absurd hmu hmu'
    · have hmu2 : 0 < mu ^ 2 := rat_sq_pos_of_ne_zero hmu
      grind
  refine ⟨hpos, ?_⟩
  intro hz
  have h4z : 4 * betaBulkPoly ((1 : Rat) / 4) X mu = 0 := by rw [hz]; grind
  rw [hf14] at h4z
  grind

/-- All-`beta ≠ 0` bulk parameter-ellipticity failure theorem at `alpha_gf = 1`
for `G_DW^{-1} K_{1, beta}` on `C \ (0, oo)`:
1. Exact algebraic decomposition `4 b^2 + 2 b - 1 = 2 b^2 + (2 b^2 + 2 b - 1)`.
2. Exterior real-root regime (`b ≠ 0`, `2 b^2 + 2 b - 1 ≥ 0`):
   - Strictly positive linear half-coefficient `0 < 4 b^2 + 2 b - 1`, so the
     Vieta root sum `-2 (4 b^2 + 2 b - 1) < 0` while product `(1 - 2 b)^2 ≥ 0`.
   - Every real root `r` of `bulkPolyR b r = 0` satisfies `r ≤ 0`, and strictly
     `r < 0` whenever `b ≠ 1/2` (while at `b = 1/2`, `bulkPolyR (1/2) r = r (r + 2)`,
     giving degenerate `{0, -2}`).
3. Complex-conjugate regime (`b ≠ 0`, `2 b^2 + 2 b - 1 < 0`):
   - `betaBulkDisc b < 0` and `0 < bulkPolyR b r` for every `r : Rat` (zero real roots).
4. Unified `alpha_gf = 1`, all-`b ≠ 0` obstruction: for EVERY `b ≠ 0` and EVERY
   positive `r > 0`, `0 < bulkPolyR b r` (no positive real bulk eigenvalue exists
   for `K_{1, beta}` at any `b ≠ 0`), whereas at `b = 0`, `bulkPolyR 0 r = (r - 1)^2`
   has double positive root `r = 1`. Note: strictly restricted to `alpha_gf = 1`
   (see `beta_bulk_2param_positive_control` for `(alpha_gf, beta) = (2, 1/4)`). -/
theorem beta_bulk_fails_for_every_nonzero_beta (b r : Rat) :
    (4 * b ^ 2 + 2 * b - 1 = 2 * b ^ 2 + (2 * b ^ 2 + 2 * b - 1)) ∧
    (bulkPolyR 0 r = (r - 1) ^ 2 ∧ bulkPolyR 0 1 = 0) ∧
    (bulkPolyR ((1 : Rat) / 2) r = r * (r + 2) ∧
      bulkPolyR ((1 : Rat) / 2) 0 = 0 ∧
      bulkPolyR ((1 : Rat) / 2) (-2) = 0) ∧
    (b ≠ 0 → 0 ≤ 2 * b ^ 2 + 2 * b - 1 →
      0 < 4 * b ^ 2 + 2 * b - 1 ∧
      (-2 * (4 * b ^ 2 + 2 * b - 1) < 0 ∧ 0 ≤ (1 - 2 * b) ^ 2) ∧
      (bulkPolyR b r = 0 → r ≤ 0) ∧
      (b ≠ (1 : Rat) / 2 → bulkPolyR b r = 0 → r < 0)) ∧
    (b ≠ 0 → 2 * b ^ 2 + 2 * b - 1 < 0 →
      betaBulkDisc b < 0 ∧ 0 < bulkPolyR b r) ∧
    (b ≠ 0 → 0 < r → 0 < bulkPolyR b r) := by
  have hdecomp : 4 * b ^ 2 + 2 * b - 1 = 2 * b ^ 2 + (2 * b ^ 2 + 2 * b - 1) := by
    simp only [rat_sq]; grind
  have hb0 : bulkPolyR 0 r = (r - 1) ^ 2 ∧ bulkPolyR 0 1 = 0 := by
    unfold bulkPolyR; simp only [rat_sq]; grind
  have hb12 : bulkPolyR ((1 : Rat) / 2) r = r * (r + 2) ∧
      bulkPolyR ((1 : Rat) / 2) 0 = 0 ∧
      bulkPolyR ((1 : Rat) / 2) (-2) = 0 := by
    unfold bulkPolyR; simp only [rat_sq, Rat.div_def]; grind
  have hext : b ≠ 0 → 0 ≤ 2 * b ^ 2 + 2 * b - 1 →
      0 < 4 * b ^ 2 + 2 * b - 1 ∧
      (-2 * (4 * b ^ 2 + 2 * b - 1) < 0 ∧ 0 ≤ (1 - 2 * b) ^ 2) ∧
      (bulkPolyR b r = 0 → r ≤ 0) ∧
      (b ≠ (1 : Rat) / 2 → bulkPolyR b r = 0 → r < 0) := by
    intro hb hge
    have hb2 : 0 < b ^ 2 := rat_sq_pos_of_ne_zero hb
    have hcoeff : 0 < 4 * b ^ 2 + 2 * b - 1 := by grind
    have hprod : 0 ≤ (1 - 2 * b) ^ 2 := rat_sq_nonneg _
    have hle0 : bulkPolyR b r = 0 → r ≤ 0 := by
      intro hroot
      by_cases hrpos : 0 < r
      · have hr2 : 0 < r ^ 2 := rat_sq_pos_of_ne_zero (by grind)
        have hlin : 0 < 2 * (4 * b ^ 2 + 2 * b - 1) * r :=
          Rat.mul_pos (by grind) hrpos
        unfold bulkPolyR at hroot
        grind
      · grind
    have hlt0 : b ≠ (1 : Rat) / 2 → bulkPolyR b r = 0 → r < 0 := by
      intro hbne hroot
      have hle : r ≤ 0 := hle0 hroot
      have hconst : 0 < (1 - 2 * b) ^ 2 := rat_sq_pos_of_ne_zero (by grind)
      by_cases hr0 : r = 0
      · rw [hr0] at hroot
        unfold bulkPolyR at hroot
        simp only [rat_sq] at hroot hconst
        grind
      · grind
    exact ⟨hcoeff, ⟨by grind, hprod⟩, hle0, hlt0⟩
  have hcmp : b ≠ 0 → 2 * b ^ 2 + 2 * b - 1 < 0 →
      betaBulkDisc b < 0 ∧ 0 < bulkPolyR b r := by
    intro hb hlt
    have hdisc : betaBulkDisc b < 0 :=
      (beta_bulk_disc_neg_witnesses.2.2.2.2.2.2 b 1 0 hb hlt).1
    refine ⟨hdisc, ?_⟩
    rw [(beta_bulk_disc_formula b 1 0 r).2.2.2.2]
    have hsq : 0 ≤ (r + (4 * b ^ 2 + 2 * b - 1)) ^ 2 := rat_sq_nonneg _
    grind
  have hall : b ≠ 0 → 0 < r → 0 < bulkPolyR b r := by
    intro hb hrpos
    by_cases hlt : 2 * b ^ 2 + 2 * b - 1 < 0
    · exact (hcmp hb hlt).2
    · have hge : 0 ≤ 2 * b ^ 2 + 2 * b - 1 := by grind
      have hcoeff : 0 < 4 * b ^ 2 + 2 * b - 1 := (hext hb hge).1
      have hr2 : 0 < r ^ 2 := rat_sq_pos_of_ne_zero (by grind)
      have hlin : 0 < 2 * (4 * b ^ 2 + 2 * b - 1) * r :=
        Rat.mul_pos (by grind) hrpos
      have hprod : 0 ≤ (1 - 2 * b) ^ 2 := rat_sq_nonneg _
      unfold bulkPolyR
      grind
  exact ⟨hdecomp, hb0, hb12, hext, hcmp, hall⟩

/-- Full two-parameter `(alpha_gf, beta_gf)` scalar-sector bulk eigenvalue
quadratic factor `bulkPoly2Param(a, b, r)` of `G_DW^{-1} K_{a, b} - r I` at
unit Euclidean bulk momentum `p^2 = 1`:
`a r^2 + (8 b^2 + 4 b - a - 1) r + (1 - 2 b)^2`. -/
def bulkPoly2Param (a b r : Rat) : Rat :=
  a * r ^ 2 + (8 * b ^ 2 + 4 * b - a - 1) * r + (1 - 2 * b) ^ 2

/-- Two-parameter `(alpha_gf, beta_gf)` bulk positive control:
1. At `a = 1`, `bulkPoly2Param 1 b r = bulkPolyR b r` identically.
2. At `(a, b) = (2, 1/4)`, `bulkPoly2Param 2 (1/4) r = 2 (r - 1/4) (r - 1/2)`,
   so both nontrivial scalar bulk roots `r = 1/4 > 0` and `r = 1/2 > 0` are
   strictly positive real (together with the remaining eigenvalues `1` and `1/2`,
   all 10 bulk eigenvalues of `G_DW^{-1} K_{2, 1/4}` are strictly positive real).
   Hence `alpha_gf = 1` bulk parameter-ellipticity failure does NOT rule out
   bulk ellipticity for general `(alpha_gf ≠ 1, beta ≠ 0)`. -/
theorem beta_bulk_2param_positive_control (b r : Rat) :
    (bulkPoly2Param 1 b r = bulkPolyR b r) ∧
    (bulkPoly2Param 2 ((1 : Rat) / 4) r = 2 * (r - (1 : Rat) / 4) * (r - (1 : Rat) / 2)) ∧
    (bulkPoly2Param 2 ((1 : Rat) / 4) ((1 : Rat) / 4) = 0 ∧ (0 : Rat) < (1 : Rat) / 4) ∧
    (bulkPoly2Param 2 ((1 : Rat) / 4) ((1 : Rat) / 2) = 0 ∧ (0 : Rat) < (1 : Rat) / 2) := by
  unfold bulkPoly2Param bulkPolyR
  refine ⟨?_, ?_, ?_, ?_⟩
  · simp only [rat_sq]; grind
  · simp only [rat_sq, Rat.div_def]; grind
  · simp only [rat_sq, Rat.div_def]; grind
  · simp only [rat_sq, Rat.div_def]; grind

-- ============================================================================
-- Part III: Type I / II / III Lopatinskii-Shapiro Classification & Tube Slope
-- ============================================================================

/-- Bulk scalar `a * K_alpha` ODE residual coefficients `(r^1, r^0)` for the
real decaying Jordan ansatz `u_j(r) = (a_j + c_j r) e^{-r}` at `k = 1, mu = 0`,
`beta = 0` (cleared of `1/a` and `e^{-r}`). -/
def scalarBulk00R1 (a cT : Rat) : Rat := -2 * cT * (a - 1)
def scalarBulk00R0 (a aT c0 c2 cT : Rat) : Rat := -2 * a * aT + 2 * aT + c0 - c2 - 2 * cT
def scalarBulk01R1 (a cT : Rat) : Rat := -2 * cT * (a - 1)
def scalarBulk01R0 (a aT c1 cT : Rat) : Rat := -2 * a * aT + 2 * a * cT + 2 * aT + 2 * c1 - 2 * cT
def scalarBulk11R1 (a cT : Rat) : Rat := 2 * cT * (a - 1)
def scalarBulk11R0 (a aT c0 c2 cT : Rat) : Rat := 2 * a * aT - 4 * a * cT - 2 * aT - c0 + c2 + 2 * cT
def scalarBulkTTR1 (a c0 c1 c2 : Rat) : Rat := -(a - 1) * (c0 - 2 * c1 - c2)
def scalarBulkTTR0 (a a0 a1 a2 c0 c1 c2 cT : Rat) : Rat :=
  -a * a0 + 2 * a * a1 + a * a2 - 2 * a * c1 - 2 * a * c2 - 2 * a * cT
    + a0 - 2 * a1 - a2 - c0 + 2 * c1 + c2 + 2 * cT

/-- Predicate stating that a real scalar decaying Jordan tuple
`(a0, a1, a2, aT, c0, c1, c2, cT)` solves `a * K_alpha h = 0` at `k = 1, mu = 0`. -/
def SolvesScalarBulk (a a0 a1 a2 aT c0 c1 c2 cT : Rat) : Prop :=
  scalarBulk00R1 a cT = 0 ∧
  scalarBulk00R0 a aT c0 c2 cT = 0 ∧
  scalarBulk01R1 a cT = 0 ∧
  scalarBulk01R0 a aT c1 cT = 0 ∧
  scalarBulk11R1 a cT = 0 ∧
  scalarBulk11R0 a aT c0 c2 cT = 0 ∧
  scalarBulkTTR1 a c0 c1 c2 = 0 ∧
  scalarBulkTTR0 a a0 a1 a2 c0 c1 c2 cT = 0

/-- Exact `r = 0` boundary values `(n00, n01, n11, nT)` of the Type III natural
boundary conditions of `I_EH + I_GHY + I_gf` at `k = 1, beta = 0` for a decaying
real scalar Jordan mode `u_j(r) = (a_j + c_j r) e^{-r}` (where `u_j(0) = a_j`
and `u_j'(0) = c_j - a_j`). -/
def nat00At0 (a a0 a1 a2 aT c0 c2 cT : Rat) : Rat :=
  let d0 := c0 - a0
  let d2 := c2 - a2
  let dT := cT - aT
  (-d0 + d2 + 2 * dT - 2 * a1) / (4 * a)

def nat01At0 (a a0 a1 a2 aT c1 : Rat) : Rat :=
  let d1 := c1 - a1
  (-2 * d1 - a0 + a2 - 2 * aT) / (2 * a)

def nat11At0 (a a0 a1 a2 aT c0 c2 cT : Rat) : Rat :=
  let d0 := c0 - a0
  let d2 := c2 - a2
  let dT := cT - aT
  (d0 - d2 + (4 * a - 2) * dT + 2 * a1) / (4 * a)

def natTAt0 (a a0 a1 a2 aT c0 c2 cT : Rat) : Rat :=
  let d0 := c0 - a0
  let d2 := c2 - a2
  let dT := cT - aT
  (d0 + (2 * a - 1) * d2 + (2 * a - 2) * dT + (2 - 4 * a) * a1) / (2 * a)

/-- Exact `r = 0` de Donder gauge components `(G_0, G_1)` at `k = 1, beta = 0`
for a real scalar Jordan mode `u_j(r) = (a_j + c_j r) e^{-r}`. -/
def deDonderG0At0 (a0 a1 a2 aT c0 c2 cT : Rat) : Rat :=
  let d0 := c0 - a0
  let d2 := c2 - a2
  let dT := cT - aT
  d0 + a1 - ((1 : Rat) / 2) * (d0 + d2 + 2 * dT)

def deDonderG1At0 (a0 a1 a2 aT c1 : Rat) : Rat :=
  let d1 := c1 - a1
  a2 - d1 - ((1 : Rat) / 2) * (a0 + a2 + 2 * aT)

/-- Explicit normal-diffeomorphism nullmode `v_0 = -(1/k) e^{-k r} cos(k x^1)`
of Type I (`h_{ij} = 0, G_mu = 0`) at `mu = 0` for all `k ≠ 0` and all `alpha ≠ 0`:
1. Metric components `h00 = 2, h01 = 1, h11 = hT = 0` (all tangential `h_{ij} = 0`).
2. `(-d_r^2 + k^2)` annihilates `e^{-k r}` identically (`-k^2 + k^2 = 0`).
3. For general `beta`, `G_0 = (-k/2 + beta*k)*2 + k*1 = 2*beta*k` and
   `G_1 = -k*1 + (k/2 + beta*k)*2 = 2*beta*k`, both vanishing iff `beta = 0`.
4. At `beta = 0, k = 1`, the mode solves `a * K_alpha h = 0` for ALL `alpha`,
   satisfies `h11 = hT = G_0 = G_1 = 0`, yet fails Type III natural BCs since
   `natTAt0 1 2 1 0 0 0 0 0 = -2 ≠ 0`. -/
theorem typeI_normal_diff_nullmode (k a b : Rat) (hk : k ≠ 0) :
    let h00 : Rat := 2
    let h01 : Rat := 1
    let h11 : Rat := 0
    let hT : Rat := 0
    let trH : Rat := h00 + h11 + 2 * hT
    let G0b : Rat := -k * h00 + k * h01 + ((1 : Rat) / 2 + b) * k * trH
    let G1b : Rat := -k * h01 - k * h11 + ((1 : Rat) / 2 + b) * k * trH
    (-(k ^ 2) + k ^ 2 = 0) ∧
    (G0b = 2 * b * k ∧ G1b = 2 * b * k) ∧
    ((G0b = 0 ∧ G1b = 0) ↔ b = 0) ∧
    SolvesScalarBulk a 2 1 0 0 0 0 0 0 ∧
    (deDonderG0At0 2 1 0 0 0 0 0 = 0 ∧ deDonderG1At0 2 1 0 0 0 = 0) ∧
    (nat00At0 1 2 1 0 0 0 0 0 = 0 ∧
      nat01At0 1 2 1 0 0 0 = 0 ∧
      nat11At0 1 2 1 0 0 0 0 0 = 0 ∧
      natTAt0 1 2 1 0 0 0 0 0 = -2) := by
  refine ⟨by grind, ?_, ?_, ?_, ?_, ?_⟩
  · simp only [Rat.div_def]; grind
  · constructor
    · rintro ⟨h0, _⟩
      have h2bk : 2 * b * k = 0 := by simp only [Rat.div_def] at h0; grind
      rcases Rat.mul_eq_zero.mp h2bk with h2b | hk0
      · grind
      · exact absurd hk0 hk
    · intro hb; rw [hb]; simp only [Rat.div_def]; grind
  · unfold SolvesScalarBulk scalarBulk00R1 scalarBulk00R0 scalarBulk01R1 scalarBulk01R0
      scalarBulk11R1 scalarBulk11R0 scalarBulkTTR1 scalarBulkTTR0
    grind
  · unfold deDonderG0At0 deDonderG1At0; simp only [Rat.div_def]; grind
  · unfold nat00At0 nat01At0 nat11At0 natTAt0; simp only [Rat.div_def]; grind

/-- Exact `mu = 0` scalar Jordan-basis classification of Type I, Type II, and
Type III boundary conditions for every `alpha ≠ 0, alpha ≠ 1` (`beta = 0, k = 1`):
1. All 4 linearly independent decaying modes (`m0, m1, m2, m3`, with `(a1,a2,c1,c2)`
   forming `I_4`) solve `a * K_alpha h = 0` identically.
2. Type I (`u11, uT, G0, G1`) has exact `4x4` determinant `0` (Column 0 vanishes
   on the normal diffeomorphism `m0`).
3. Type III (`n00, n01, n11, nT`) has exact `4x4` determinant `0` (explicit
   tangential diffeomorphism `(0, -1, 2, 0) e^{-r} = -m0 + 2 m1` solves bulk
   `K_alpha h = 0` and annihilates all four natural BCs).
4. Type II natural (`u01, n00, n11, nT`) and literal LMP (`u01, u11', uT', G0`)
   have strictly nonzero scalar determinants `1 / (2 (a - 1)^2)` and
   `a / (a - 1)^2` for `a ≠ 0, 1`, while at `a = 1` the Jordan-free Type II LMP
   scalar determinant is `s^3 / 4` (`1/4` at `s = 1`). -/
theorem typeI_typeIII_mu0_scalar_det_zero (a s : Rat) (ha0 : a ≠ 0) (ha1 : a ≠ 1) :
    let m2a0 : Rat := -(2 * a) / (a - 1)
    let m2aT : Rat := 1 / (a - 1)
    let m3a0 : Rat := -(2 * a) / (a - 1)
    (SolvesScalarBulk a 2 1 0 0 0 0 0 0 ∧
      SolvesScalarBulk a 1 0 1 0 0 0 0 0 ∧
      SolvesScalarBulk a m2a0 0 0 m2aT 2 1 0 0 ∧
      SolvesScalarBulk a m3a0 0 0 0 1 0 1 0) ∧
    (det4
      0 1 0 0
      0 0 (1 / (a - 1)) 0
      (deDonderG0At0 2 1 0 0 0 0 0)
        (deDonderG0At0 1 0 1 0 0 0 0)
        (deDonderG0At0 m2a0 0 0 m2aT 2 0 0)
        (deDonderG0At0 m3a0 0 0 0 1 1 0)
      (deDonderG1At0 2 1 0 0 0)
        (deDonderG1At0 1 0 1 0 0)
        (deDonderG1At0 m2a0 0 0 m2aT 1)
        (deDonderG1At0 m3a0 0 0 0 0) = 0) ∧
    (SolvesScalarBulk a 0 (-1) 2 0 0 0 0 0 ∧
      nat00At0 a 0 (-1) 2 0 0 0 0 = 0 ∧
      nat01At0 a 0 (-1) 2 0 0 = 0 ∧
      nat11At0 a 0 (-1) 2 0 0 0 0 = 0 ∧
      natTAt0 a 0 (-1) 2 0 0 0 0 = 0 ∧
      det4
        (nat00At0 a 2 1 0 0 0 0 0) (nat00At0 a 1 0 1 0 0 0 0)
          (nat00At0 a m2a0 0 0 m2aT 2 0 0) (nat00At0 a m3a0 0 0 0 1 1 0)
        (nat01At0 a 2 1 0 0 0) (nat01At0 a 1 0 1 0 0)
          (nat01At0 a m2a0 0 0 m2aT 1) (nat01At0 a m3a0 0 0 0 0)
        (nat11At0 a 2 1 0 0 0 0 0) (nat11At0 a 1 0 1 0 0 0 0)
          (nat11At0 a m2a0 0 0 m2aT 2 0 0) (nat11At0 a m3a0 0 0 0 1 1 0)
        (natTAt0 a 2 1 0 0 0 0 0) (natTAt0 a 1 0 1 0 0 0 0)
          (natTAt0 a m2a0 0 0 m2aT 2 0 0) (natTAt0 a m3a0 0 0 0 1 1 0) = 0) ∧
    (det4
      1 0 0 0
      (nat00At0 a 2 1 0 0 0 0 0) (nat00At0 a 1 0 1 0 0 0 0)
        (nat00At0 a m2a0 0 0 m2aT 2 0 0) (nat00At0 a m3a0 0 0 0 1 1 0)
      (nat11At0 a 2 1 0 0 0 0 0) (nat11At0 a 1 0 1 0 0 0 0)
        (nat11At0 a m2a0 0 0 m2aT 2 0 0) (nat11At0 a m3a0 0 0 0 1 1 0)
      (natTAt0 a 2 1 0 0 0 0 0) (natTAt0 a 1 0 1 0 0 0 0)
        (natTAt0 a m2a0 0 0 m2aT 2 0 0) (natTAt0 a m3a0 0 0 0 1 1 0) =
      1 / (2 * (a - 1) ^ 2) ∧
      det4
        1 0 0 0
        0 (-1) 0 1
        0 0 (-(1 / (a - 1))) 0
        (deDonderG0At0 2 1 0 0 0 0 0)
          (deDonderG0At0 1 0 1 0 0 0 0)
          (deDonderG0At0 m2a0 0 0 m2aT 2 0 0)
          (deDonderG0At0 m3a0 0 0 0 1 1 0) =
        a / (a - 1) ^ 2 ∧
      det4
        0 1 0 0
        (s / 4) 0 (-(s / 4)) (-(s / 2))
        (-(s / 4)) 0 (s / 4) (-(s / 2))
        (-(s / 2)) 0 (-(s / 2)) 0 = s ^ 3 / 4 ∧
      det4
        0 1 0 0
        0 0 (-s) 0
        0 0 0 (-s)
        (-(s / 2)) 0 (s / 2) s = s ^ 3 / 2) := by
  have ham1 : a - 1 ≠ 0 := by grind
  have hia : a⁻¹ * a = 1 := Rat.inv_mul_cancel a ha0
  have hiam1 : (a - 1)⁻¹ * (a - 1) = 1 := Rat.inv_mul_cancel (a - 1) ham1
  have h2a : 2 * a ≠ 0 := rat_mul_ne_zero (by grind) ha0
  have h4a : 4 * a ≠ 0 := rat_mul_ne_zero (by grind) ha0
  have hi2a : (2 * a)⁻¹ * (2 * a) = 1 := Rat.inv_mul_cancel _ h2a
  have hi4a : (4 * a)⁻¹ * (4 * a) = 1 := Rat.inv_mul_cancel _ h4a
  have ham1sq : (a - 1) * (a - 1) ≠ 0 := rat_mul_ne_zero ham1 ham1
  have h2am1sq : 2 * ((a - 1) * (a - 1)) ≠ 0 := rat_mul_ne_zero (by grind) ham1sq
  have hiam1sq : ((a - 1) * (a - 1))⁻¹ * ((a - 1) * (a - 1)) = 1 :=
    Rat.inv_mul_cancel _ ham1sq
  have hi2am1sq : (2 * ((a - 1) * (a - 1)))⁻¹ * (2 * ((a - 1) * (a - 1))) = 1 :=
    Rat.inv_mul_cancel _ h2am1sq
  refine ⟨?_, ?_, ?_, ?_⟩
  · unfold SolvesScalarBulk scalarBulk00R1 scalarBulk00R0 scalarBulk01R1 scalarBulk01R0
      scalarBulk11R1 scalarBulk11R0 scalarBulkTTR1 scalarBulkTTR0
    simp only [Rat.div_def]
    grind
  · unfold det4 det3 det2 deDonderG0At0 deDonderG1At0
    simp only [Rat.div_def]
    grind
  · refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩
    · unfold SolvesScalarBulk scalarBulk00R1 scalarBulk00R0 scalarBulk01R1 scalarBulk01R0
        scalarBulk11R1 scalarBulk11R0 scalarBulkTTR1 scalarBulkTTR0
      grind
    · unfold nat00At0; simp only [Rat.div_def]; grind
    · unfold nat01At0; simp only [Rat.div_def]; grind
    · unfold nat11At0; simp only [Rat.div_def]; grind
    · unfold natTAt0; simp only [Rat.div_def]; grind
    · unfold det4 det3 det2 nat00At0 nat01At0 nat11At0 natTAt0
      simp only [Rat.div_def]
      grind
  · refine ⟨?_, ?_, ?_, ?_⟩
    · unfold det4 det3 det2 nat00At0 nat11At0 natTAt0
      simp only [rat_sq, Rat.div_def]
      grind
    · unfold det4 det3 det2 deDonderG0At0
      simp only [rat_sq, Rat.div_def]
      grind
    · unfold det4 det3 det2
      simp only [rat_cube, Rat.div_def]
      grind
    · unfold det4 det3 det2
      simp only [rat_cube, Rat.div_def]
      grind

/-- First-principles variational bulk vector `a * EL` ODE residual coefficients
`(r^1, r^0)` of `I_EH + I_GHY + I_gf` for the real decaying Jordan ansatz
`u02(r) = (a0 + c0 r) e^{-r}`, `u12(r) = (a1 + c1 r) e^{-r}` at `k = 1, mu = 0,
beta = 0` (matching the exact `O(e^2)` Euler-Lagrange equations). -/
def vecBulk02R1 (a c0 c1 : Rat) : Rat := (a - 1) * (c0 + c1)
def vecBulk02R0 (a a0 a1 c0 c1 : Rat) : Rat :=
  a * a0 - a0 + a * a1 - a1 - a * c1 + 2 * c0 + c1
def vecBulk12R1 (a c0 c1 : Rat) : Rat := -(a - 1) * (c0 + c1)
def vecBulk12R0 (a a0 a1 c0 c1 : Rat) : Rat :=
  -a * a0 + a0 - a * a1 + a1 + a * c0 + 2 * a * c1 - c0

/-- Predicate stating that `(a0, a1, c0, c1)` solves the first-principles vector
bulk ODE `a * EL = 0` at `k = 1, mu = 0, beta = 0`. -/
def SolvesVecBulk (a a0 a1 c0 c1 : Rat) : Prop :=
  vecBulk02R1 a c0 c1 = 0 ∧
  vecBulk02R0 a a0 a1 c0 c1 = 0 ∧
  vecBulk12R1 a c0 c1 = 0 ∧
  vecBulk12R0 a a0 a1 c0 c1 = 0

/-- Exact flat-space Lopatinskii-Shapiro & Jordan-chain verification for Type II
(Luckock-Moss-Poletti) and Type III (full natural `I_EH + I_GHY + I_gf`) across
all `alpha > 0` (`beta = 0`):
1. True first-principles decaying vector Jordan modes `v0 = (-1, 1, 0, 0)` and
   `v1 = ((a + 1)/(a - 1), 0, -1, 1)` solve `a * EL = 0` for all `a ≠ 1`.
2. Exact `mu = 0` vector Jordan determinants (`a ≠ 0, a ≠ 1`):
   - Type I: `-2 a / (a - 1) ≠ 0`,
   - Type II literal LMP: `+2 / (a - 1) ≠ 0` (`+2` at `a = 2`),
   - Type II natural LMP: `-2 / (a - 1) ≠ 0` (`-2` at `a = 2`),
   - Type III (natural `nat02, nat12`): `0` identically, annihilated by the
     tangential diffeomorphism `v0 = (-1, 1) e^{-r}` for all `a ≠ 0` (which
     fails Type II because `u02(0) = -1 ≠ 0`).
3. Exact `mu ≠ 0` basis-invariant vector rational cancellation under
   `s1^2 = 1 - mu`, `s2^2 = 1 - a * mu` (`s1 * s2 - 1 ≠ 0`, `1 + a - a * mu ≠ 0`):
   - Type II natural ratio `s2 (s1^2 - 1) / (s1 s2 - 1) = s2 (s1 s2 + 1) / (1 + a - a mu)`,
   - Type II literal ratio `-s2 (s1^2 - 1) / (s1 s2 - 1) = -s2 (s1 s2 + 1) / (1 + a - a mu)`,
   - Type I ratio `s1 (s2^2 - 1) / (s1 s2 - 1) = a s1 (s1 s2 + 1) / (1 + a - a mu)`,
   - Type III ratio `(s1^2 - 1)(s2^2 - 1) / (a (s1 s2 - 1)) = -mu (s1 s2 + 1) / (1 + a - a mu)`.
4. Exact `mu -> 0` (`s1 = s2 = 1, mu = 0`) normalized limits for ALL `a > 0`:
   - Type II vector limits `± 2 / (1 + a) ≠ 0` (`± 2/3` at `a = 2`),
   - Type I vector limit `2 a / (1 + a) > 0` (`4/3` at `a = 2`),
   - Type III vector limit `0`,
   - Type II scalar limits `1 / (4 a) > 0` (natural, `1/8` at `a = 2`) and
     `1 / 2 > 0` (literal).
Scope note: this Lean theorem proves the exact `mu = 0` vector Jordan
determinants, the exact `mu ≠ 0` vector rational identities, and positivity of
the `mu -> 0` scalar limits (`1/(4 a) > 0, 1/2 > 0`); the full `4x4` `mu ≠ 0`
scalar Lopatinskii-Shapiro determinant assembly is proved symbolically and at
35 dps in Audit 41. -/
theorem typeII_lmp_passes_all_alpha_pos
    (a s1 s2 mu : Rat) (haPos : 0 < a) :
    (a ≠ 1 →
      let v1a0 : Rat := (a + 1) / (a - 1)
      let v0G2 : Rat := (0 - (-1)) - 1
      let v1G2 : Rat := (-1 - v1a0) - 0
      let v0Nat02 : Rat := (1 - (0 - (-1))) / a
      let v1Nat02 : Rat := (0 - (-1 - v1a0)) / a
      let v0Nat12 : Rat := (-1) - (0 - 1)
      let v1Nat12 : Rat := v1a0 - (1 - 0)
      (SolvesVecBulk a (-1) 1 0 0 ∧ SolvesVecBulk a v1a0 0 (-1) 1) ∧
      (det2 1 0 v0G2 v1G2 = -(2 * a) / (a - 1)) ∧
      (det2 (-1) v1a0 (-1) 1 = 2 / (a - 1) ∧ (2 : Rat) / (a - 1) ≠ 0) ∧
      (det2 (-1) v1a0 v0Nat12 v1Nat12 = -(2 : Rat) / (a - 1) ∧ -(2 : Rat) / (a - 1) ≠ 0) ∧
      (v0Nat02 = 0 ∧ v0Nat12 = 0 ∧ (-1 : Rat) ≠ 0 ∧
        det2 v0Nat02 v1Nat02 v0Nat12 v1Nat12 = 0)) ∧
    (s1 ^ 2 = 1 - mu → s2 ^ 2 = 1 - a * mu →
      s1 * s2 - 1 ≠ 0 → 1 + a - a * mu ≠ 0 →
      (s2 * (s1 ^ 2 - 1) / (s1 * s2 - 1) = s2 * (s1 * s2 + 1) / (1 + a - a * mu)) ∧
      (-(s2 * (s1 ^ 2 - 1)) / (s1 * s2 - 1) = -(s2 * (s1 * s2 + 1)) / (1 + a - a * mu)) ∧
      (s1 * (s2 ^ 2 - 1) / (s1 * s2 - 1) = a * s1 * (s1 * s2 + 1) / (1 + a - a * mu)) ∧
      ((s1 ^ 2 - 1) * (s2 ^ 2 - 1) / (a * (s1 * s2 - 1)) =
        -(mu * (s1 * s2 + 1)) / (1 + a - a * mu))) ∧
    ((0 < 2 / (1 + a) ∧ (2 : Rat) / (1 + a) ≠ 0) ∧
      (-(2 : Rat) / (1 + a) < 0 ∧ -(2 : Rat) / (1 + a) ≠ 0) ∧
      (0 < (2 * a) / (1 + a)) ∧
      (0 < 1 / (4 * a) ∧ (1 : Rat) / (4 * a) ≠ 0) ∧
      (0 < (1 : Rat) / 2)) ∧
    ((2 : Rat) / (1 + 2) = (2 : Rat) / 3 ∧
      -(2 : Rat) / (1 + 2) = -(2 : Rat) / 3 ∧
      (2 * (2 : Rat)) / (1 + 2) = (4 : Rat) / 3 ∧
      (1 : Rat) / (4 * 2) = (1 : Rat) / 8) := by
  have ha0 : a ≠ 0 := by grind
  have hia : a⁻¹ * a = 1 := Rat.inv_mul_cancel a ha0
  have h1paPos : 0 < 1 + a := by grind
  have h4aPos : 0 < 4 * a := by grind
  refine ⟨?_, ?_, ?_, ?_⟩
  · intro ha1
    have ham1 : a - 1 ≠ 0 := by grind
    have hiam1 : (a - 1)⁻¹ * (a - 1) = 1 := Rat.inv_mul_cancel (a - 1) ham1
    have h2ne : (2 : Rat) / (a - 1) ≠ 0 := by
      intro hz
      have hm := congrArg (fun z => z * (a - 1)) hz
      simp only [Rat.div_def] at hm
      grind
    have hm2ne : -(2 : Rat) / (a - 1) ≠ 0 := by
      intro hz
      have hm := congrArg (fun z => z * (a - 1)) hz
      simp only [Rat.div_def] at hm
      grind
    refine ⟨?_, ?_, ⟨?_, h2ne⟩, ⟨?_, hm2ne⟩, ?_⟩
    · unfold SolvesVecBulk vecBulk02R1 vecBulk02R0 vecBulk12R1 vecBulk12R0
      simp only [Rat.div_def]
      grind
    · unfold det2; simp only [Rat.div_def]; grind
    · unfold det2; simp only [Rat.div_def]; grind
    · unfold det2; simp only [Rat.div_def]; grind
    · unfold det2; simp only [Rat.div_def]; grind
  · intro hs1 hs2 hden1 hden2
    have hprod : (s1 * s2 - 1) * (s1 * s2 + 1) = -(mu * (1 + a - a * mu)) := by
      have hsq : (s1 * s2) * (s1 * s2) = (1 - mu) * (1 - a * mu) := by
        simp only [rat_sq] at hs1 hs2
        grind
      grind
    have hiden1 : (s1 * s2 - 1)⁻¹ * (s1 * s2 - 1) = 1 := Rat.inv_mul_cancel _ hden1
    have hiden2 : (1 + a - a * mu)⁻¹ * (1 + a - a * mu) = 1 := Rat.inv_mul_cancel _ hden2
    have haden1 : a * (s1 * s2 - 1) ≠ 0 := rat_mul_ne_zero ha0 hden1
    have hiaden1 : (a * (s1 * s2 - 1))⁻¹ * (a * (s1 * s2 - 1)) = 1 :=
      Rat.inv_mul_cancel _ haden1
    have hs1m1 : s1 ^ 2 - 1 = -mu := by grind
    have hs2m1 : s2 ^ 2 - 1 = -(a * mu) := by grind
    refine ⟨?_, ?_, ?_, ?_⟩
    · rw [hs1m1]
      have hcl : s2 * (-mu) * (1 + a - a * mu) = s2 * (s1 * s2 + 1) * (s1 * s2 - 1) := by
        grind
      have hm := congrArg (fun z => (s1 * s2 - 1)⁻¹ * (1 + a - a * mu)⁻¹ * z) hcl
      simp only [Rat.div_def]
      grind
    · rw [hs1m1]
      have hcl : -(s2 * (-mu)) * (1 + a - a * mu) = -(s2 * (s1 * s2 + 1)) * (s1 * s2 - 1) := by
        grind
      have hm := congrArg (fun z => (s1 * s2 - 1)⁻¹ * (1 + a - a * mu)⁻¹ * z) hcl
      simp only [Rat.div_def]
      grind
    · rw [hs2m1]
      have hcl : s1 * (-(a * mu)) * (1 + a - a * mu) =
          a * s1 * (s1 * s2 + 1) * (s1 * s2 - 1) := by
        grind
      have hm := congrArg (fun z => (s1 * s2 - 1)⁻¹ * (1 + a - a * mu)⁻¹ * z) hcl
      simp only [Rat.div_def]
      grind
    · rw [hs1m1, hs2m1]
      have hcl : (-mu) * (-(a * mu)) * (1 + a - a * mu) =
          -(mu * (s1 * s2 + 1)) * (a * (s1 * s2 - 1)) := by
        grind
      have hm := congrArg (fun z => (a * (s1 * s2 - 1))⁻¹ * (1 + a - a * mu)⁻¹ * z) hcl
      simp only [Rat.div_def]
      grind
  · have hp1 : 0 < (2 : Rat) / (1 + a) := rat_div_pos (by grind) h1paPos
    have hm1 : -(2 : Rat) / (1 + a) < 0 := by
      simp only [Rat.div_def] at hp1 ⊢
      grind
    have hp2 : 0 < (2 * a) / (1 + a) := rat_div_pos (by grind) h1paPos
    have hp3 : 0 < (1 : Rat) / (4 * a) := rat_div_pos (by grind) h4aPos
    exact ⟨⟨hp1, by grind⟩, ⟨hm1, by grind⟩, hp2, ⟨hp3, by grind⟩, by grind⟩
  · simp only [Rat.div_def]; grind

/-- Exact Type I oblique tangential-derivative determinant and eigenvalue
relation for the **minimal Laplacian** (`beta_bulk = 0, alpha_gf = 1, k = 1`,
NOT for the non-harmonic bulk operator `K_{1, beta}`), with general boundary
parameter `b ≠ 1/2`:
1. `det_I(b, s) = (1/2 - b) s^2 - (1/2 + b) = -((2 b - 1) s^2 + 2 b + 1) / 2`.
2. Matching `det(-s I + i Gamma^1) = ((2 b - 1) s^2 + 2 b + 1) / (2 b - 1)`,
   with squared oblique eigenvalue `eigSq(b) = (2 b + 1) / (1 - 2 b)`.
3. Substituting the minimal-Laplacian decay relation `s^2 = 1 - mu` gives
   `det_I(b, s) = -2 b - (1/2 - b) mu`, whose unique root
   `mu_*(b) = -4 b / (1 - 2 b)` satisfies:
   - `mu_*(0) = 0`,
   - `mu_*(b) < 0` (strong-ellipticity failure on the negative real axis for
     the minimal Laplacian) for every `0 < b < 1/2`, witnessed by
     `mu_*(1/4) = -2 < 0` (`eigSq(1/4) = 3`). -/
theorem typeI_oblique_det_and_eigenvalues (b s mu : Rat) (hb : b ≠ (1 : Rat) / 2) :
    let detObliqueNum : Rat := (2 * b - 1) * s ^ 2 + 2 * b + 1
    let detI : Rat := ((1 : Rat) / 2 - b) * s ^ 2 - ((1 : Rat) / 2 + b)
    let detI_mu : Rat := ((1 : Rat) / 2 - b) * (1 - mu) - ((1 : Rat) / 2 + b)
    let muStar : Rat := -(4 * b) / (1 - 2 * b)
    let eigSq : Rat := (2 * b + 1) / (1 - 2 * b)
    (detI = -detObliqueNum / 2) ∧
    (detObliqueNum / (2 * b - 1) = s ^ 2 - eigSq) ∧
    (detI_mu = -2 * b - ((1 : Rat) / 2 - b) * mu) ∧
    (detI_mu = 0 ↔ mu = muStar) ∧
    (0 < b → b < (1 : Rat) / 2 → muStar < 0) ∧
    (-(4 * ((1 : Rat) / 4)) / (1 - 2 * ((1 : Rat) / 4)) = -2 ∧
      (2 * ((1 : Rat) / 4) + 1) / (1 - 2 * ((1 : Rat) / 4)) = 3) := by
  have h1m2b : 1 - 2 * b ≠ 0 := by grind
  have h2bm1 : 2 * b - 1 ≠ 0 := by grind
  have hi1m2b : (1 - 2 * b)⁻¹ * (1 - 2 * b) = 1 := Rat.inv_mul_cancel _ h1m2b
  have hi2bm1 : (2 * b - 1)⁻¹ * (2 * b - 1) = 1 := Rat.inv_mul_cancel _ h2bm1
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩
  · simp only [rat_sq, Rat.div_def]; grind
  · simp only [rat_sq, Rat.div_def]; grind
  · simp only [Rat.div_def]; grind
  · constructor
    · intro hz
      have hlin : (1 - 2 * b) * mu = -(4 * b) := by
        simp only [Rat.div_def] at hz
        grind
      have hmul := congrArg (fun z => (1 - 2 * b)⁻¹ * z) hlin
      simp only [Rat.div_def]
      grind
    · intro hmu
      rw [hmu]
      simp only [Rat.div_def]
      grind
  · intro hb0 hb12
    have hden : 0 < 1 - 2 * b := by grind
    have hpos : 0 < (4 * b) / (1 - 2 * b) := rat_div_pos (by grind) hden
    simp only [Rat.div_def] at hpos ⊢
    grind
  · simp only [Rat.div_def]; grind

/-- Replica-slope operator `(1 - alpha * d/d_alpha)` evaluated on an affine
function `f(alpha) = c0 + c1 * alpha`: equals `c0` identically. -/
def affineReplicaSlope (c0 c1 alpha : Rat) : Rat :=
  (c0 + c1 * alpha) - alpha * c1

/-- Excised-tube geometric boundary-condition replica-slope no-go and Ch.A/B/C
`720 * S * E` brane-variation comparison:
1. For any affine boundary functional `F_bdy(alpha) = c0 + c1 * alpha`,
   `affineReplicaSlope c0 c1 alpha = c0`, which vanishes iff `c0 = 0`
   (purely linear circumference scaling `c1 * alpha`).
2. Helicity-summed geometric Robin traces in Ch.A (`(2 - k/alpha) + (2 + k/alpha) = 4`)
   and Ch.B (`(1 - k/alpha) + (1 + k/alpha) = 2`) are strictly `alpha`-independent,
   so `alpha * (tr S) * E` is purely linear in `alpha` (`c0 = 0`), yielding zero
   replica slope identically.
3. For Ch.C (`tr E_C = -4` on Schwarzschild, `a4(alpha) = -4 * alpha * (r * S_C)`):
   - Bare (`B_brane = 0`, `r S_C = 2`): `a4(alpha) = -8 alpha` (`c0 = 0`), response `0`.
   - Consistent fixed-area brane (`-2 alpha sqrt(q)`, `r S_C = 0`): `a4 = 0` (`c0 = 0`), response `0`.
   - Inconsistent `nu`-only brane (`+2 (1 - alpha) sqrt(q)`, `r S_C = 2/alpha`):
     `a4(alpha) = -8` (`c0 = -8, c1 = 0`), response `-8 ≠ 2`.
   - Inconsistent `-s`-only brane (`-2 sqrt(q)`, `r S_C = 2(alpha - 1)/alpha`):
     `a4(alpha) = 8 - 8 alpha` (`c0 = 8, c1 = -8`), response `+8 ≠ 2`. -/
theorem geometric_tube_bc_zero_replica_slope (alpha k c0 c1 : Rat) (halpha : alpha ≠ 0) :
    let a4Bare : Rat := -4 * alpha * 2
    let a4Consistent : Rat := -4 * alpha * 0
    let a4NuOnly : Rat := -4 * alpha * (2 / alpha)
    let a4MinusS : Rat := -4 * alpha * (2 * (alpha - 1) / alpha)
    (affineReplicaSlope c0 c1 alpha = c0 ∧ (affineReplicaSlope c0 c1 alpha = 0 ↔ c0 = 0)) ∧
    (((2 - k / alpha) + (2 + k / alpha) = 4) ∧ ((1 - k / alpha) + (1 + k / alpha) = 2)) ∧
    (a4Bare = 0 + (-8) * alpha ∧ affineReplicaSlope 0 (-8) alpha = 0) ∧
    (a4Consistent = 0 + 0 * alpha ∧ affineReplicaSlope 0 0 alpha = 0) ∧
    (a4NuOnly = -8 + 0 * alpha ∧ affineReplicaSlope (-8) 0 alpha = -8 ∧ (-8 : Rat) ≠ 2) ∧
    (a4MinusS = 8 + (-8) * alpha ∧ affineReplicaSlope 8 (-8) alpha = 8 ∧ (8 : Rat) ≠ 2) := by
  have hia : alpha⁻¹ * alpha = 1 := Rat.inv_mul_cancel alpha halpha
  unfold affineReplicaSlope
  refine ⟨by grind, ?_, ⟨by grind, by grind⟩, ⟨by grind, by grind⟩, ?_, ?_⟩
  · simp only [Rat.div_def]; grind
  · simp only [Rat.div_def]; grind
  · simp only [Rat.div_def]; grind

-- ============================================================================
-- Part IV: Bulk Euler No-Go & Genus-g Surface Determinant Identity
-- ============================================================================

/-- Bulk Euler counterterm `c_3 E_4` no-go theorem:
Adding `Delta a_4(M_n) = c_3 (n * chi_{M_1} + (1 - n) * chi_S)` shifts
`B -> B + c_3 chi_{M_1}`, `K_4 -> K_4 + c_3 chi_S`, and the replica slope
`a_4'(1) -> B - K_4 + c_3 (chi_{M_1} - chi_S)`.
Whenever `chi_{M_1} = chi_S = chi` (as on Euclidean Schwarzschild `chi = 2`):
1. `(B + c_3 chi) - (K_4 + c_3 chi) = B - K_4` is strictly invariant for all `c_3`.
2. At `B = 212/45, K_4 = 122/45, chi = 2`, shifting `K_4` to `212/45` forces
   `c_3 = 1`, which shifts the smooth baseline to `B_bulk = 302/45 ≠ 212/45`
   (`c_M = 151/45 ≠ 106/45`) and leaves the replica slope unchanged at `+2 ≠ 0`. -/
theorem bulk_euler_preserves_B_minus_K4 (B K4 c3 chiM1 chiS chi : Rat) :
    let Bbulk : Rat := B + c3 * chiM1
    let K4bulk : Rat := K4 + c3 * chiS
    let slopeBulk : Rat := Bbulk - K4bulk
    (slopeBulk = B - K4 + c3 * (chiM1 - chiS)) ∧
    ((B + c3 * chi) - (K4 + c3 * chi) = B - K4) ∧
    (((122 : Rat) / 45 + c3 * 2 = (212 : Rat) / 45) ↔ c3 = 1) ∧
    ((212 : Rat) / 45 + (1 : Rat) * 2 = (302 : Rat) / 45 ∧
      ((302 : Rat) / 45) ≠ (212 : Rat) / 45 ∧
      ((302 : Rat) / 45) / 2 = (151 : Rat) / 45 ∧
      ((151 : Rat) / 45) ≠ (106 : Rat) / 45) := by
  refine ⟨by grind, by grind, ?_, ?_⟩
  · simp only [Rat.div_def]; grind
  · simp only [Rat.div_def]; grind

/-- Unique codimension-2 closure theorem preserving the smooth `n = 1` baseline:
Adding a remaining contribution `X(n)` with `(X1, Xp1) = (X(1), X'(1))` to the
bare extremal-area baseline `(B_0, K_4_0) = (212/45, 122/45)` yields
`B_tot = 212/45 + X1`, `K4_tot = 122/45 + X1 - Xp1`, and `a4'(1) = 2 + Xp1`.
1. Simultaneous preservation of `B_tot = 212/45`, restoration of
   `K4_tot = 212/45`, and flatness `a4'(1) = 0` holds iff `X1 = 0 ∧ Xp1 = -2`.
2. For a pure codimension-2 conical/Hayward defect `c_S (1 - n) chi_S`
   (`X1 = 0, Xp1 = -c_S * chi_S`), this holds iff `c_S * chi_S = 2` (`c_S = 1`
   on `S^2` with `chi_S = 2`). -/
theorem codim2_defect_uniquely_closes_preserving_B (X1 Xp1 cS chiS : Rat) :
    let Btot : Rat := (212 : Rat) / 45 + X1
    let K4tot : Rat := (122 : Rat) / 45 + X1 - Xp1
    let a4Prime : Rat := 2 + Xp1
    ((Btot = (212 : Rat) / 45 ∧ K4tot = (212 : Rat) / 45 ∧ a4Prime = 0) ↔
      (X1 = 0 ∧ Xp1 = -2)) ∧
    (((212 : Rat) / 45 + 0 = (212 : Rat) / 45 ∧
      (122 : Rat) / 45 + 0 - (-(cS * chiS)) = (212 : Rat) / 45 ∧
      2 + (-(cS * chiS)) = 0) ↔ cS * chiS = 2) ∧
    ((cS * 2 = 2) ↔ cS = 1) := by
  refine ⟨?_, ?_, by grind⟩
  · simp only [Rat.div_def]; grind
  · simp only [Rat.div_def]; grind

/-- General genus-`g` 2D surface heat-kernel and Riemann-Roch determinant
identity:
On any compact oriented surface `S` of genus `g` with Euler characteristic
`chi = 2 - 2 g`:
1. Unprimed `a_2` values: `a_2(S, -Delta) = chi/6`, `a_2(S, J) = -(2/3) chi`,
   `a_2(S, D_CKV) = (4/3) chi`, `a_2(S, D_C) = -(5/3) chi`.
2. Universal unprimed determinant identity for ALL genus `g`:
   `a_2(S, J) - a_2(S, D_C) = chi`.
3. Exact Riemann-Roch primed identity: whenever `nCKV - nQD = 3 chi`
   (`dim ker P_CKV - dim ker P_CKV^dag = 3 chi`), the primed CKV coefficient
   satisfies `a_2'(D_CKV) := a_2(D_CKV) - nCKV = a_2(D_C) - nQD` (so
   `a_2(J) - a_2'(D_CKV) = chi + nQD`, matching `a_2(D_C)` and `chi` iff
   `nQD = 0`).
4. Explicit genus witnesses:
   - `g = 0` (`S^2`, `chi = 2, nCKV = 6, nQD = 0`): `a_2'(D_CKV) = -10/3 = a_2(D_C)`,
   - `g = 1` (`T^2`, `chi = 0, nCKV = 2, nQD = 2`): `a_2'(D_CKV) = -2 ≠ 0 = a_2(D_C)`,
   - `g = 2` (`chi = -2, nCKV = 0, nQD = 6`): `a_2'(D_CKV) = -8/3 ≠ 10/3 = a_2(D_C)`.
5. Obstruction at `g = 0`: inserting this once-per-tube (`n`-independent)
   factor on `S^2` gives `(X(1), X'(1)) = (2, 0)`, which reaches `K_4 = 212/45`
   ONLY by breaking both `B = 212/45` (`302/45 ≠ 212/45`) and flatness
   (`a_4'(1) = 2 ≠ 0`). -/
theorem genus_g_surface_determinant_identity (g nCKV nQD : Rat) :
    let chi : Rat := 2 - 2 * g
    let a2Scalar : Rat := chi / 6
    let a2J : Rat := -((2 : Rat) / 3) * chi
    let a2DCKV : Rat := ((4 : Rat) / 3) * chi
    let a2DC : Rat := -((5 : Rat) / 3) * chi
    (a2J - a2DC = chi ∧ a2Scalar = (1 - g) / 3) ∧
    (nCKV - nQD = 3 * chi →
      a2DCKV - nCKV = a2DC - nQD ∧
      a2J - (a2DCKV - nCKV) = chi + nQD) ∧
    (((6 : Rat) - 0 = 3 * (2 - 2 * 0) ∧
        ((4 : Rat) / 3) * 2 - 6 = -(10 : Rat) / 3 ∧
        -((5 : Rat) / 3) * 2 = -(10 : Rat) / 3) ∧
      ((2 : Rat) - 2 = 3 * (2 - 2 * 1) ∧
        ((4 : Rat) / 3) * 0 - 2 = -2 ∧
        -((5 : Rat) / 3) * 0 = 0 ∧ (-2 : Rat) ≠ 0) ∧
      ((0 : Rat) - 6 = 3 * (2 - 2 * 2) ∧
        ((4 : Rat) / 3) * (-2) - 0 = -(8 : Rat) / 3 ∧
        -((5 : Rat) / 3) * (-2) = (10 : Rat) / 3 ∧
        (-(8 : Rat) / 3) ≠ (10 : Rat) / 3)) ∧
    ((122 : Rat) / 45 + 2 - 0 = (212 : Rat) / 45 ∧
      (212 : Rat) / 45 + 2 = (302 : Rat) / 45 ∧
      (302 : Rat) / 45 ≠ (212 : Rat) / 45 ∧
      (2 : Rat) + 0 ≠ 0) := by
  refine ⟨?_, ?_, ?_, ?_⟩
  · simp only [Rat.div_def]; grind
  · intro hrr; simp only [Rat.div_def]; grind
  · simp only [Rat.div_def]; grind
  · simp only [Rat.div_def]; grind

-- ============================================================================
-- Part V: Horizon MOTS Schur Equivalence & Fixed-Mass Scaling
-- ============================================================================

/-- Negated double-null horizon second-order area displacement functional
`-A_Kruskal^(2)(xiU, xiV)` on a general future-horizon cut `U = 0, V = V0`
with exact Raychaudhuri curvature `-(1/4) Theta_n^2 = -V0^2 / (4 b^4)` in
`+A_Kruskal^(2)` (hence `+V0^2 / (4 b^4)` in `-A_Kruskal^(2)`):
`horizonAreaQuadNeg = J * xiU * xiV + (V0^2 / (4 b^4)) * xiU^2 - PU * xiU - PV * xiV`. -/
def horizonAreaQuadNeg (J V0 b PU PV xiU xiV : Rat) : Rat :=
  J * xiU * xiV + (V0 ^ 2 / (4 * b ^ 4)) * xiU ^ 2 - PU * xiU - PV * xiV

/-- Horizon MOTS (`Theta_{(l)}^(1) = 0`) vs. full extremal (`H_U = H_V = 0`)
Schur equivalence and non-bifurcate `V_0 * h_VV` departure theorem:
1. Exact Raychaudhuri identity: `-(1/4) (-V0 / b^2)^2 = -V0^2 / (4 b^4)`.
2. Exact extremal elimination for `-A^(2)` (`horizonAreaQuadNeg`) and `+A^(2)`
   (`-horizonAreaQuadNeg`): setting `xiU_ext = PV / J` makes `-A^(2)` strictly
   independent of `xiV` and equal to `-PU * PV / J + (V0^2 / (4 b^4)) * (PV / J)^2`
   (matching full two-equation extremality with `xiV_ext = (PU - (V0^2/(2 b^4)) xiU_ext)/J`),
   and equivalently `+A^(2)_ext = +PU * PV / J - (V0^2 / (4 b^4)) * (PV / J)^2`.
3. Exact perturbed null-normal MOTS equation (`delta l^U = +(1/2) h_VV`,
   `Theta_n = -V0 / b^2`):
   `Theta_{(l)}^(1) = (-J * xiU + PV) - (V0 / (2 b^2)) * h_VV = 0`,
   giving `xiU_MOTS = (PV - (V0 / (2 b^2)) * h_VV) / J`:
   - When `V0 = 0` (bifurcation sphere) OR `h_VV = 0` (null gauge):
     `xiU_MOTS = xiU_ext` and `A_MOTS = A_ext` identically (independent of `xiV`).
   - For general `(V0, h_VV)`: the exact departure
     `(-horizonAreaQuadNeg ... xiU_MOTS xiV) - (-horizonAreaQuadNeg ... xiU_ext xiV)`
     equals
     `+(V0/(2 b^2))*h_VV*xiV - (V0/(2 b^2))*PU*h_VV/J + (V0^3/(4 b^6))*PV*h_VV/J^2 - (V0^4/(16 b^8))*h_VV^2/J^2`,
     exhibiting both explicit `xiV`-dependence and the boost-weight-0 linear
     shift `-(V0 / (2 b^2)) * PU * h_VV / J` (nonzero whenever `V0 ≠ 0, h_VV ≠ 0`). -/
theorem mots_schur_equiv_extremal
    (J V0 b PU PV hVV xiV : Rat) (hJ : J ≠ 0) (hb : b ≠ 0) :
    let xiUext : Rat := PV / J
    let xiVext : Rat := (PU - (V0 ^ 2 / (2 * b ^ 4)) * xiUext) / J
    let xiUmots : Rat := (PV - (V0 / (2 * b ^ 2)) * hVV) / J
    let schurNeg : Rat := -(PU * PV) / J + (V0 ^ 2 / (4 * b ^ 4)) * (PV / J) ^ 2
    let schurPos : Rat := (PU * PV) / J - (V0 ^ 2 / (4 * b ^ 4)) * (PV / J) ^ 2
    let motsDiffPos : Rat :=
      (V0 / (2 * b ^ 2)) * hVV * xiV
        - (V0 / (2 * b ^ 2)) * (PU * hVV / J)
        + (V0 ^ 3 / (4 * b ^ 6)) * (PV * hVV / J ^ 2)
        - (V0 ^ 4 / (16 * b ^ 8)) * (hVV ^ 2 / J ^ 2)
    (-((1 : Rat) / 4) * (-V0 / b ^ 2) ^ 2 = -(V0 ^ 2) / (4 * b ^ 4)) ∧
    (J * xiUext - PV = 0 ∧ J * xiVext + (V0 ^ 2 / (2 * b ^ 4)) * xiUext - PU = 0) ∧
    (horizonAreaQuadNeg J V0 b PU PV xiUext xiV = schurNeg ∧
      horizonAreaQuadNeg J V0 b PU PV xiUext xiVext = schurNeg ∧
      -(horizonAreaQuadNeg J V0 b PU PV xiUext xiV) = schurPos) ∧
    ((-J * xiUmots + PV) - (V0 / (2 * b ^ 2)) * hVV = 0) ∧
    ((V0 = 0 ∨ hVV = 0) →
      xiUmots = xiUext ∧
      -(horizonAreaQuadNeg J V0 b PU PV xiUmots xiV) = schurPos) ∧
    (-(horizonAreaQuadNeg J V0 b PU PV xiUmots xiV) - schurPos = motsDiffPos) ∧
    (V0 ≠ 0 → hVV ≠ 0 → xiUmots ≠ xiUext) := by
  have hiJ : J⁻¹ * J = 1 := Rat.inv_mul_cancel J hJ
  have hib : b⁻¹ * b = 1 := Rat.inv_mul_cancel b hb
  have hJ2 : J * J ≠ 0 := rat_mul_ne_zero hJ hJ
  have hiJ2 : (J * J)⁻¹ * (J * J) = 1 := Rat.inv_mul_cancel _ hJ2
  have hb2 : b * b ≠ 0 := rat_mul_ne_zero hb hb
  have hb3 : b * b * b ≠ 0 := rat_mul_ne_zero hb2 hb
  have hb4 : b * b * b * b ≠ 0 := rat_mul_ne_zero hb3 hb
  have hb5 : b * b * b * b * b ≠ 0 := rat_mul_ne_zero hb4 hb
  have hb6 : b * b * b * b * b * b ≠ 0 := rat_mul_ne_zero hb5 hb
  have hb7 : b * b * b * b * b * b * b ≠ 0 := rat_mul_ne_zero hb6 hb
  have hb8 : b * b * b * b * b * b * b * b ≠ 0 := rat_mul_ne_zero hb7 hb
  have h2b2 : 2 * (b * b) ≠ 0 := rat_mul_ne_zero (by grind) hb2
  have h2b4 : 2 * (b * b * b * b) ≠ 0 := rat_mul_ne_zero (by grind) hb4
  have h4b4 : 4 * (b * b * b * b) ≠ 0 := rat_mul_ne_zero (by grind) hb4
  have h4b6 : 4 * (b * b * b * b * b * b) ≠ 0 := rat_mul_ne_zero (by grind) hb6
  have h16b8 : 16 * (b * b * b * b * b * b * b * b) ≠ 0 := rat_mul_ne_zero (by grind) hb8
  have hib2 : (b * b)⁻¹ * (b * b) = 1 := Rat.inv_mul_cancel _ hb2
  have hi2b2 : (2 * (b * b))⁻¹ * (2 * (b * b)) = 1 := Rat.inv_mul_cancel _ h2b2
  have hi2b4 : (2 * (b * b * b * b))⁻¹ * (2 * (b * b * b * b)) = 1 := Rat.inv_mul_cancel _ h2b4
  have hi4b4 : (4 * (b * b * b * b))⁻¹ * (4 * (b * b * b * b)) = 1 := Rat.inv_mul_cancel _ h4b4
  have hi4b6 : (4 * (b * b * b * b * b * b))⁻¹ * (4 * (b * b * b * b * b * b)) = 1 :=
    Rat.inv_mul_cancel _ h4b6
  have hi16b8 :
      (16 * (b * b * b * b * b * b * b * b))⁻¹ * (16 * (b * b * b * b * b * b * b * b)) = 1 :=
    Rat.inv_mul_cancel _ h16b8
  have hpow6 : b ^ 6 = b * b * b * b * b * b := by
    rw [Rat.pow_succ, Rat.pow_succ, rat_pow4]
  have hpow8 : b ^ 8 = b * b * b * b * b * b * b * b := by
    rw [Rat.pow_succ, Rat.pow_succ, hpow6]
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · simp only [rat_sq, rat_pow4, Rat.div_def]; grind
  · simp only [rat_sq, rat_pow4, Rat.div_def]; grind
  · unfold horizonAreaQuadNeg
    simp only [rat_sq, rat_pow4, Rat.div_def]
    grind
  · simp only [rat_sq, Rat.div_def]; grind
  · rintro (hV0 | hhVV)
    · rw [hV0]
      unfold horizonAreaQuadNeg
      simp only [rat_sq, rat_pow4, Rat.div_def]
      grind
    · rw [hhVV]
      unfold horizonAreaQuadNeg
      simp only [rat_sq, rat_pow4, Rat.div_def]
      grind
  · unfold horizonAreaQuadNeg
    simp only [rat_sq, rat_cube, rat_pow4, hpow6, hpow8, Rat.div_def]
    grind
  · intro hV0 hhVV heq
    have hmul := congrArg (fun z => z * J) heq
    have hzero : (V0 / (2 * b ^ 2)) * hVV = 0 := by
      simp only [rat_sq, Rat.div_def] at hmul ⊢
      grind
    have hmul2 := congrArg (fun z => z * (2 * (b * b))) hzero
    have hprod0 : V0 * hVV = 0 := by
      simp only [rat_sq, Rat.div_def] at hmul2
      grind
    rcases Rat.mul_eq_zero.mp hprod0 with h0 | h0
    · exact hV0 h0
    · exact hhVV h0

/-- Exact 1D Gaussian replica expectation-value identity (consistent sign
convention), 2D cone `a_1` uniform `+2` ladder, and 4D Ricci-flat `S^2` `a_4`
assembly table:
1. With consistent area perturbation `s[h] = s0 + (1/2) c_q h^2` (`<s^(2)>_1 = c_q / (2 k_h)`
   under `e^{-(1/2) k_h h^2}`) and `log Z_n = -(n - 1) s0 - (1/2) log(k_h + (n - 1) c_q) + const`,
   we have `L'(1) = -s0 - c_q / (2 k_h)` and
   `(1 - n d_n) log Z_n|_{n=1} = logZ1 - L'(1) = logZ1 + s0 + c_q / (2 k_h) = logZ1 + <s[h]>_1`
   identically (zero doubling; exact residual `= 0`).
2. The 2D cone `a_1` ladder `(-23/3, -17/3, -11/3, -5/3)` steps by `+2` at
   each stage.
3. On a 4D Ricci-flat `S^2` bolt (`chi = 2`), `a_4 = (360 b_4) * 2 / 180` gives
   `1/45` (scalar), `-13/45` (Maxwell), `22/45` (ghost), `38/9` (Lichnerowicz),
   and `38/9 + 22/45 = 212/45` (total graviton). -/
theorem gaussian_replica_consistent_expectation_identity (s0 logZ1 cq kh : Rat) (hkh : kh ≠ 0) :
    let s2Avg : Rat := cq / (2 * kh)
    let sHatAvg : Rat := s0 + s2Avg
    let logZDeriv1 : Rat := -s0 - cq / (2 * kh)
    let Srep : Rat := logZ1 - logZDeriv1
    (Srep = logZ1 + s0 + cq / (2 * kh)) ∧
    (Srep = logZ1 + sHatAvg ∧ Srep - (logZ1 + sHatAvg) = 0) ∧
    (-((17 : Rat) / 3) - (-((23 : Rat) / 3)) = 2 ∧
      -((11 : Rat) / 3) - (-((17 : Rat) / 3)) = 2 ∧
      -((5 : Rat) / 3) - (-((11 : Rat) / 3)) = 2) ∧
    (((2 : Rat) * 2 / 180 = (1 : Rat) / 45) ∧
      (((-26 : Rat) * 2) / 180 = -(13 : Rat) / 45) ∧
      (((44 : Rat) * 2) / 180 = (22 : Rat) / 45) ∧
      (((380 : Rat) * 2) / 180 = (38 : Rat) / 9) ∧
      ((38 : Rat) / 9 + (22 : Rat) / 45 = (212 : Rat) / 45)) := by
  have h2kh : 2 * kh ≠ 0 := rat_mul_ne_zero (by grind) hkh
  have hikh : kh⁻¹ * kh = 1 := Rat.inv_mul_cancel kh hkh
  have hi2kh : (2 * kh)⁻¹ * (2 * kh) = 1 := Rat.inv_mul_cancel _ h2kh
  refine ⟨?_, ?_, ?_, ?_⟩
  · simp only [Rat.div_def]; grind
  · simp only [Rat.div_def]; grind
  · simp only [Rat.div_def]; grind
  · simp only [Rat.div_def]; grind

/-- Exact `K_4 -> (w_4, c_D, q, c_M)` parameter map from `arXiv:2611.34924v5`. -/
def w4OfK4 (K4 : Rat) : Rat := (K4 - 1) / 2
def cDOfK4 (K4 : Rat) : Rat := w4OfK4 K4 + 1
def qOfK4 (K4 : Rat) : Rat := (2 * cDOfK4 K4) / (1 + 2 * cDOfK4 K4)
def cMOfK4 (K4 : Rat) : Rat := cDOfK4 K4 - 1 + (1 : Rat) / 2

/-- Exact `K_4 -> (w_4, c_D, q, c_M)` table across all three benchmarks
(`bare_fps = 212/45`, `ext_bare = 122/45`, `frozen = 32/45`) and power-law
replica width scaling:
1. For all `K4 : Rat`, `cMOfK4 K4 = K4 / 2`.
2. Benchmark table:
   - `212/45 -> (167/90, 257/90, 257/302, 106/45)`,
   - `122/45 -> (77/90, 167/90, 167/212, 61/45)`,
   - `32/45 -> (-13/90, 77/90, 77/122, 16/45)`.
3. For a power-law replica width `m_n = C_n * s^{-(gamma_0 + (n - 1) gamma_1)}`,
   the logarithmic entropy shift coefficient `-gamma_1 / 2` closes the gap
   `106/45 - 61/45 = 1` iff `-gamma_1 / 2 = 1 ↔ gamma_1 = -2` (whereas
   `gamma_1 = 0` yields `0 ≠ 1`). -/
theorem power_law_mn_requires_gamma1_neg2 (K4 gamma1 : Rat) :
    (cMOfK4 K4 = K4 / 2) ∧
    (w4OfK4 ((212 : Rat) / 45) = (167 : Rat) / 90 ∧
      cDOfK4 ((212 : Rat) / 45) = (257 : Rat) / 90 ∧
      qOfK4 ((212 : Rat) / 45) = (257 : Rat) / 302 ∧
      cMOfK4 ((212 : Rat) / 45) = (106 : Rat) / 45) ∧
    (w4OfK4 ((122 : Rat) / 45) = (77 : Rat) / 90 ∧
      cDOfK4 ((122 : Rat) / 45) = (167 : Rat) / 90 ∧
      qOfK4 ((122 : Rat) / 45) = (167 : Rat) / 212 ∧
      cMOfK4 ((122 : Rat) / 45) = (61 : Rat) / 45) ∧
    (w4OfK4 ((32 : Rat) / 45) = -(13 : Rat) / 90 ∧
      cDOfK4 ((32 : Rat) / 45) = (77 : Rat) / 90 ∧
      qOfK4 ((32 : Rat) / 45) = (77 : Rat) / 122 ∧
      cMOfK4 ((32 : Rat) / 45) = (16 : Rat) / 45) ∧
    ((106 : Rat) / 45 - (61 : Rat) / 45 = 1) ∧
    ((-(gamma1 / 2) = 1) ↔ gamma1 = -2) ∧
    (-((0 : Rat) / 2) = 0 ∧ (0 : Rat) ≠ 1) := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · simp only [cMOfK4, cDOfK4, w4OfK4, Rat.div_def]; grind
  · simp only [cMOfK4, qOfK4, cDOfK4, w4OfK4, Rat.div_def]; grind
  · simp only [cMOfK4, qOfK4, cDOfK4, w4OfK4, Rat.div_def]; grind
  · simp only [cMOfK4, qOfK4, cDOfK4, w4OfK4, Rat.div_def]; grind
  · simp only [Rat.div_def]; grind
  · simp only [Rat.div_def]; grind
  · simp only [Rat.div_def]; grind

end TubeEllipticityAndNoGo
