-- SPDX-License-Identifier: MIT
import Init.Data.Rat.Lemmas
import Init.Grind.Ordered.Rat

/-! Core Lean 4.36.0 (Init-only) formalization for Q04 (C09 / A09):
Indicial Weyl limit-circle classification, Fursaev-Miele dipole L^2
normalizability thresholds, SUSY k = s Krein/Friedrichs sign-flip theorems,
and exact rational analyticity of matched-collar sharp-cone a_1(alpha) across
alpha = 1.

All algebraic and order proofs operate directly over Lean 4.36.0's exact
rational field `Rat` (`Init.Data.Rat.Lemmas`, `Init.Grind.Ordered.Rat`) with
zero external dependencies and zero custom axioms.

Scope: This module certifies exact rational indicial arithmetic, Weyl
limit-circle / limit-point classification, SUSY sign-flip logic, and rational
analyticity of the sharp-cone `a_1(alpha)` expressions across `alpha = 1`.
Continuum PDE/spectral realization, asymptotic collar matching, and
self-adjoint domain convergence remain separate analytic obligations.
-/

namespace IndicialLimitCircle

-- ============================================================================
-- Part I: Exact Rational Helpers
-- ============================================================================

/-- Exact absolute value on `Rat`. -/
def ratAbs (q : Rat) : Rat :=
  if 0 ≤ q then q else -q

private theorem ratAbs_nonneg (q : Rat) : 0 ≤ ratAbs q := by
  unfold ratAbs
  split <;> grind

private theorem ratAbs_neg (q : Rat) : ratAbs (-q) = ratAbs q := by
  unfold ratAbs
  split <;> split <;> grind

private theorem ratAbs_lt_iff {q b : Rat} :
    ratAbs q < b ↔ -b < q ∧ q < b := by
  unfold ratAbs
  split <;> grind

private theorem ratAbs_ge_iff {q b : Rat} :
    b ≤ ratAbs q ↔ q ≤ -b ∨ b ≤ q := by
  unfold ratAbs
  split <;> grind

private theorem rat_div_lt_iff {a b c : Rat} (hb : 0 < b) :
    a / b < c ↔ a < c * b := by
  have hbne : b ≠ 0 := Rat.ne_of_gt hb
  constructor
  · intro h
    have hmul := Rat.mul_lt_mul_of_pos_right h hb
    rw [Rat.div_mul_cancel hbne] at hmul
    exact hmul
  · intro h
    apply Rat.lt_of_mul_lt_mul_right (c := b) _ (Rat.le_of_lt hb)
    rw [Rat.div_mul_cancel hbne]
    exact h

private theorem rat_lt_div_iff {a b c : Rat} (hb : 0 < b) :
    c < a / b ↔ c * b < a := by
  have hbne : b ≠ 0 := Rat.ne_of_gt hb
  constructor
  · intro h
    have hmul := Rat.mul_lt_mul_of_pos_right h hb
    rw [Rat.div_mul_cancel hbne] at hmul
    exact hmul
  · intro h
    apply Rat.lt_of_mul_lt_mul_right (c := b) _ (Rat.le_of_lt hb)
    rw [Rat.div_mul_cancel hbne]
    exact h

private theorem rat_div_le_iff {a b c : Rat} (hb : 0 < b) :
    a / b ≤ c ↔ a ≤ c * b := by
  have hbne : b ≠ 0 := Rat.ne_of_gt hb
  constructor
  · intro h
    have hmul := Rat.mul_le_mul_of_nonneg_right h (Rat.le_of_lt hb)
    rw [Rat.div_mul_cancel hbne] at hmul
    exact hmul
  · intro h
    apply Rat.le_of_mul_le_mul_right (c := b) _ hb
    rw [Rat.div_mul_cancel hbne]
    exact h

private theorem rat_le_div_iff {a b c : Rat} (hb : 0 < b) :
    c ≤ a / b ↔ c * b ≤ a := by
  have hbne : b ≠ 0 := Rat.ne_of_gt hb
  constructor
  · intro h
    have hmul := Rat.mul_le_mul_of_nonneg_right h (Rat.le_of_lt hb)
    rw [Rat.div_mul_cancel hbne] at hmul
    exact hmul
  · intro h
    apply Rat.le_of_mul_le_mul_right (c := b) _ hb
    rw [Rat.div_mul_cancel hbne]
    exact h

private theorem rat_div_eq_iff {a b c : Rat} (hb : b ≠ 0) :
    a / b = c ↔ a = c * b := by
  constructor
  · intro h
    rw [← h, Rat.div_mul_cancel hb]
  · intro h
    rw [h, Rat.mul_div_cancel hb]

private theorem rat_eq_div_iff {a b c : Rat} (hb : b ≠ 0) :
    c = a / b ↔ c * b = a := by
  constructor
  · intro h
    rw [h, Rat.div_mul_cancel hb]
  · intro h
    rw [← h, Rat.mul_div_cancel hb]

private theorem rat_int_lt_iff (a b : Int) :
    ((a : Rat) < (b : Rat)) ↔ a < b :=
  Rat.intCast_lt_intCast

private theorem rat_int_le_iff (a b : Int) :
    ((a : Rat) ≤ (b : Rat)) ↔ a ≤ b :=
  Rat.intCast_le_intCast

-- ============================================================================
-- Part II: Core Indicial Definitions & General Weyl Limit-Circle Window
-- ============================================================================

/-- Signed indicial shift `k / alpha - s` for azimuthal mode `k` and spin `s`
on a sharp cone `ds^2 = dr^2 + (alpha * r)^2 dtau^2`. -/
def indicialMu (k s : Int) (alpha : Rat) : Rat :=
  (k : Rat) / alpha - (s : Rat)

/-- Bessel indicial index `nu_{k,s}(alpha) = |k / alpha - s|`. -/
def indicialNu (k s : Int) (alpha : Rat) : Rat :=
  ratAbs (indicialMu k s alpha)

/-- Weyl limit-circle condition `nu_{k,s}(alpha) < 1` on `L^2((0, infty), r dr)`. -/
def InLimitCircle (k s : Int) (alpha : Rat) : Prop :=
  indicialNu k s alpha < 1

/-- Weyl limit-point condition `1 <= nu_{k,s}(alpha)` (unique self-adjoint extension). -/
def InLimitPoint (k s : Int) (alpha : Rat) : Prop :=
  1 ≤ indicialNu k s alpha

/-- `L^2(r dr)` integrand exponent `2 * (+mu) + 1` of the branch `u(r) ~ r^{+mu}`. -/
def l2ExponentPlus (k s : Int) (alpha : Rat) : Rat :=
  2 * indicialMu k s alpha + 1

/-- `L^2(r dr)` integrand exponent `2 * (-mu) + 1` of the branch `u(r) ~ r^{-mu}`. -/
def l2ExponentMinus (k s : Int) (alpha : Rat) : Rat :=
  2 * (-indicialMu k s alpha) + 1

/-- Fursaev-Miele dipole `L^2(r dr)` integrand exponent `2 / alpha - 3` (`s = 2, k = 1`). -/
def fmDipoleL2Exponent (alpha : Rat) : Rat :=
  (2 : Rat) / alpha - 3

/-- `L^2(r dr)` integrand exponent `-2 * ((1 - alpha) / alpha) - 1` of the Krein
ghost mode's cone-trace Ch.D image `2 * div(xi) = -B_{1,1}(r^{-nu}) = -2*nu * r^{-nu - 1}`
on an exact sharp cone (`k = s = 1`, `nu = (1 - alpha) / alpha`; tip-`L^2` limit-circle
domain of `r^{-nu}` is `1/2 < alpha < 1`). -/
def kreinGhostChDL2Exponent (alpha : Rat) : Rat :=
  -2 * ((1 - alpha) / alpha) - 1

/-- `L^2(r dr)` integrand exponent `2 * ((1 - alpha) / alpha) - 1` of the
Friedrichs ghost mode's Ch.A image `A_{1,1}(r^{+nu}) ~ 2*nu * r^{nu - 1}`
on an exact sharp cone (`k = s = 1`, `nu = (1 - alpha) / alpha`). -/
def friedrichsGhostChAL2Exponent (alpha : Rat) : Rat :=
  2 * ((1 - alpha) / alpha) - 1

/-- Asymptotic power exponent `s * (1 - 1 / alpha)` of the tip-regular zero-energy
solution for a SUSY channel `c_curv = -s` (`k = s`, e.g. de Donder vector ghost). -/
def susyExponentMinus (s : Int) (alpha : Rat) : Rat :=
  (s : Rat) * (1 - 1 / alpha)

/-- Asymptotic power exponent `s * (1 / alpha - 1)` of the tip-regular zero-energy
solution for a SUSY channel `c_curv = +s` (`k = s`, e.g. Ch.B or `O_EH + O_gf` Ch.A). -/
def susyExponentPlus (s : Int) (alpha : Rat) : Rat :=
  (s : Rat) * (1 / alpha - 1)

/-- Sign of the SUSY curvature coupling `c_curv = +- s`. -/
inductive SusySign where
  | minusSpin
  | plusSpin
  deriving DecidableEq, Repr

/-- Self-adjoint boundary extension selected at the cone apex `r -> 0`. -/
inductive BoundaryExtension where
  | friedrichs
  | krein
  | smoothRegular
  | limitPoint
  deriving DecidableEq, Repr

/-- Asymptotic exponent selected by a smooth collar in the SUSY channel `k = s`. -/
def susyExponent (sig : SusySign) (s : Int) (alpha : Rat) : Rat :=
  match sig with
  | .minusSpin => susyExponentMinus s alpha
  | .plusSpin => susyExponentPlus s alpha

/-- Boundary extension selected by matching the closed-form SUSY tip-regular
zero-energy solution `u_0(rho) ~ rho^{lambda}` onto `r^{+nu}` or `r^{-nu}` as `delta -> 0`. -/
def selectSusyExtension (sig : SusySign) (s : Int) (alpha : Rat) : BoundaryExtension :=
  if 1 ≤ indicialNu s s alpha then
    .limitPoint
  else
    let lam := susyExponent sig s alpha
    if lam < 0 then
      .krein
    else if 0 < lam then
      .friedrichs
    else
      .smoothRegular

/-- Helicity-flip invariance: `nu_{-k, -s}(alpha) = nu_{k, s}(alpha)`. -/
theorem indicialNu_neg_helicity (k s : Int) (alpha : Rat) :
    indicialNu (-k) (-s) alpha = indicialNu k s alpha := by
  unfold indicialNu indicialMu
  have hneg : ((-k : Int) : Rat) / alpha - ((-s : Int) : Rat) = -((k : Rat) / alpha - (s : Rat)) := by
    rw [Rat.intCast_neg, Rat.intCast_neg, Rat.div_def, Rat.div_def]
    grind
  rw [hneg, ratAbs_neg]

/-- Exact cleared-denominator characterization of the Weyl limit-circle window:
for `alpha > 0`, `|k / alpha - s| < 1` iff `(s - 1) * alpha < k < (s + 1) * alpha`. -/
theorem limit_circle_iff_cleared (k s : Int) {alpha : Rat} (halpha : 0 < alpha) :
    InLimitCircle k s alpha ↔
      (((s - 1 : Int) : Rat) * alpha < (k : Rat) ∧ (k : Rat) < ((s + 1 : Int) : Rat) * alpha) := by
  unfold InLimitCircle indicialNu indicialMu
  rw [ratAbs_lt_iff]
  have h1 : (-1 : Rat) < (k : Rat) / alpha - (s : Rat) ↔ ((s - 1 : Int) : Rat) * alpha < (k : Rat) := by
    have hsub : (-1 : Rat) < (k : Rat) / alpha - (s : Rat) ↔ ((s - 1 : Int) : Rat) < (k : Rat) / alpha := by
      grind
    rw [hsub, rat_lt_div_iff halpha]
  have h2 : (k : Rat) / alpha - (s : Rat) < 1 ↔ (k : Rat) < ((s + 1 : Int) : Rat) * alpha := by
    have hadd : (k : Rat) / alpha - (s : Rat) < 1 ↔ (k : Rat) / alpha < ((s + 1 : Int) : Rat) := by
      grind
    rw [hadd, rat_div_lt_iff halpha]
  constructor
  · intro ⟨hl, hr⟩
    exact ⟨h1.mp hl, h2.mp hr⟩
  · intro ⟨hl, hr⟩
    exact ⟨h1.mpr hl, h2.mpr hr⟩

/-- Equivalence between Weyl limit-circle (`nu < 1`) and simultaneous `L^2(r dr)`
normalizability of both indicial branches `r^{+mu}` and `r^{-mu}`. -/
theorem limit_circle_iff_both_l2_normalizable (k s : Int) (alpha : Rat) :
    InLimitCircle k s alpha ↔ (-1 < l2ExponentPlus k s alpha ∧ -1 < l2ExponentMinus k s alpha) := by
  unfold InLimitCircle indicialNu l2ExponentPlus l2ExponentMinus
  rw [ratAbs_lt_iff]
  grind

/-- Exact dichotomy: every mode is either limit-circle or limit-point, never both. -/
theorem limit_circle_iff_not_limit_point (k s : Int) (alpha : Rat) :
    InLimitCircle k s alpha ↔ ¬ InLimitPoint k s alpha := by
  unfold InLimitCircle InLimitPoint
  grind

/-- Universal integer-replica limit-circle window: for any spin `s : Int` and
integer cover `alpha = n >= 1`, `InLimitCircle k s n` holds iff
`(s - 1) * n + 1 <= k <= (s + 1) * n - 1` (exactly `2 * n - 1` modes). -/
theorem limit_circle_replica_integer_iff (k s : Int) {n : Nat} (hn : 1 ≤ n) :
    InLimitCircle k s (n : Rat) ↔
      ((s - 1) * (n : Int) + 1 ≤ k ∧ k ≤ (s + 1) * (n : Int) - 1) := by
  have hn_pos : (0 : Rat) < (n : Rat) := by
    have h0 : 0 < n := by omega
    exact Rat.natCast_lt_natCast.mpr h0
  rw [limit_circle_iff_cleared k s hn_pos]
  have hcast1 : (((s - 1 : Int) : Rat) * (n : Rat)) = (((s - 1) * (n : Int) : Int) : Rat) := by
    rw [Rat.intCast_mul, Rat.intCast_natCast]
  have hcast2 : (((s + 1 : Int) : Rat) * (n : Rat)) = (((s + 1) * (n : Int) : Int) : Rat) := by
    rw [Rat.intCast_mul, Rat.intCast_natCast]
  rw [hcast1, hcast2, rat_int_lt_iff, rat_int_lt_iff]
  omega

/-- The integer-replica limit-circle band width is `2 * n - 1` for every spin `s`. -/
theorem replica_limit_circle_mode_count (s : Int) (n : Nat) :
    ((s + 1) * (n : Int) - 1) - ((s - 1) * (n : Int) + 1) + 1 = 2 * (n : Int) - 1 := by
  grind

-- ============================================================================
-- Part III: Spin-by-Spin Classification (s = 0, 1, 2)
-- ============================================================================

/-- Spin `s = 0` on orbifolds (`0 < alpha < 1`): `k = 0` is the unique limit-circle mode. -/
theorem limit_circle_s0_orbifold_iff (k : Int) {alpha : Rat}
    (hpos : 0 < alpha) (hlt : alpha < 1) :
    InLimitCircle k 0 alpha ↔ k = 0 := by
  rw [limit_circle_iff_cleared k 0 hpos]
  constructor
  · intro ⟨h1, h2⟩
    have hlow : (-1 : Rat) < (k : Rat) := by grind
    have hhigh : (k : Rat) < 1 := by grind
    have hk1 : (-1 : Int) < k := (rat_int_lt_iff (-1) k).mp hlow
    have hk2 : k < 1 := (rat_int_lt_iff k 1).mp hhigh
    omega
  · intro hk
    subst hk
    grind

/-- Spin `s = 0` on smooth space (`alpha = 1`): `k = 0` is the unique limit-circle mode. -/
theorem limit_circle_s0_smooth_iff (k : Int) :
    InLimitCircle k 0 1 ↔ k = 0 := by
  have h := limit_circle_replica_integer_iff k 0 (n := 1) (by omega)
  simpa using (show InLimitCircle k 0 1 ↔ k = 0 by
    rw [show (1 : Rat) = ((1 : Nat) : Rat) from rfl]
    rw [h]
    omega)

/-- Spin `s = 0` on integer replica covers (`alpha = n >= 2`): `-(n - 1) <= k <= n - 1`. -/
theorem limit_circle_s0_replica_iff (k : Int) {n : Nat} (hn : 2 ≤ n) :
    InLimitCircle k 0 (n : Rat) ↔ (-(n : Int) + 1 ≤ k ∧ k ≤ (n : Int) - 1) := by
  rw [limit_circle_replica_integer_iff k 0 (by omega)]
  omega

/-- Spin `s = 1` on orbifolds (`0 < alpha < 1`): limit-circle holds iff `k = 1` and `alpha > 1/2`. -/
theorem limit_circle_s1_orbifold_iff (k : Int) {alpha : Rat}
    (hpos : 0 < alpha) (hlt : alpha < 1) :
    InLimitCircle k 1 alpha ↔ (k = 1 ∧ (1 : Rat) / 2 < alpha) := by
  rw [limit_circle_iff_cleared k 1 hpos]
  constructor
  · intro ⟨h1, h2⟩
    have hlow : (0 : Rat) < (k : Rat) := by grind
    have hhigh : (k : Rat) < 2 := by grind
    have hk1 : (0 : Int) < k := (rat_int_lt_iff 0 k).mp hlow
    have hk2 : k < 2 := (rat_int_lt_iff k 2).mp hhigh
    have hk : k = 1 := by omega
    subst hk
    refine ⟨rfl, ?_⟩
    grind
  · intro ⟨hk, hhalf⟩
    subst hk
    grind

/-- Spin `s = 1` on smooth space (`alpha = 1`): `k = 1` is the unique limit-circle mode. -/
theorem limit_circle_s1_smooth_iff (k : Int) :
    InLimitCircle k 1 1 ↔ k = 1 := by
  have h := limit_circle_replica_integer_iff k 1 (n := 1) (by omega)
  rw [show (1 : Rat) = ((1 : Nat) : Rat) from rfl, h]
  omega

/-- Spin `s = 1` on integer replica covers (`alpha = n >= 2`): `1 <= k <= 2*n - 1`. -/
theorem limit_circle_s1_replica_iff (k : Int) {n : Nat} (hn : 2 ≤ n) :
    InLimitCircle k 1 (n : Rat) ↔ (1 ≤ k ∧ k ≤ 2 * (n : Int) - 1) := by
  rw [limit_circle_replica_integer_iff k 1 (by omega)]
  omega

/-- Spin `s = 2` on orbifolds (`0 < alpha < 1`): limit-circle modes can ONLY be
`k = 1` (requiring `alpha > 1/3`) or `k = 2` (requiring `alpha > 2/3`). -/
theorem limit_circle_s2_orbifold_classification (k : Int) {alpha : Rat}
    (hpos : 0 < alpha) (hlt : alpha < 1) :
    InLimitCircle k 2 alpha ↔
      ((k = 1 ∧ (1 : Rat) / 3 < alpha) ∨ (k = 2 ∧ (2 : Rat) / 3 < alpha)) := by
  rw [limit_circle_iff_cleared k 2 hpos]
  constructor
  · intro ⟨h1, h2⟩
    have hlow : (0 : Rat) < (k : Rat) := by grind
    have hhigh : (k : Rat) < 3 := by grind
    have hk1 : (0 : Int) < k := (rat_int_lt_iff 0 k).mp hlow
    have hk2 : k < 3 := (rat_int_lt_iff k 3).mp hhigh
    have hcases : k = 1 ∨ k = 2 := by omega
    cases hcases with
    | inl hk =>
      subst hk
      left
      refine ⟨rfl, ?_⟩
      grind
    | inr hk =>
      subst hk
      right
      refine ⟨rfl, ?_⟩
      grind
  · intro h
    cases h with
    | inl h1 =>
      rcases h1 with ⟨hk, ha⟩
      subst hk
      grind
    | inr h2 =>
      rcases h2 with ⟨hk, ha⟩
      subst hk
      grind

/-- Spin `s = 2` on smooth space (`alpha = 1`): `k = 2` is the unique limit-circle mode. -/
theorem limit_circle_s2_smooth_iff (k : Int) :
    InLimitCircle k 2 1 ↔ k = 2 := by
  have h := limit_circle_replica_integer_iff k 2 (n := 1) (by omega)
  rw [show (1 : Rat) = ((1 : Nat) : Rat) from rfl, h]
  omega

/-- Spin `s = 2` on integer replica covers (`alpha = n >= 2`): `n + 1 <= k <= 3*n - 1`. -/
theorem limit_circle_s2_replica_iff (k : Int) {n : Nat} (hn : 2 ≤ n) :
    InLimitCircle k 2 (n : Rat) ↔ ((n : Int) + 1 ≤ k ∧ k ≤ 3 * (n : Int) - 1) := by
  rw [limit_circle_replica_integer_iff k 2 (by omega)]
  omega

-- ============================================================================
-- Part IV: Exact Dipole Threshold (s = 2, k = 1) & Fursaev-Miele L^2 Failure
-- ============================================================================

/-- Exact global limit-circle window for the spin-2 dipole mode (`s = 2, k = 1`):
for all `alpha > 0`, `|1 / alpha - 2| < 1` iff `1/3 < alpha < 1`. -/
theorem dipole_limit_circle_global_iff {alpha : Rat} (hpos : 0 < alpha) :
    InLimitCircle 1 2 alpha ↔ ((1 : Rat) / 3 < alpha ∧ alpha < 1) := by
  rw [limit_circle_iff_cleared 1 2 hpos]
  grind

/-- Exact orbifold dipole threshold (`0 < alpha < 1`): `|1 / alpha - 2| < 1` iff `alpha > 1/3`. -/
theorem dipole_limit_circle_orbifold_iff {alpha : Rat} (hpos : 0 < alpha) (hlt : alpha < 1) :
    InLimitCircle 1 2 alpha ↔ (1 : Rat) / 3 < alpha := by
  rw [dipole_limit_circle_global_iff hpos]
  exact ⟨fun h => h.1, fun h => ⟨h, hlt⟩⟩

/-- The Fursaev-Miele dipole `L^2` integrand exponent `2 / alpha - 3` equals
`l2ExponentPlus 1 2 alpha = 2 * (1 / alpha - 2) + 1`. -/
theorem fmDipoleL2Exponent_eq_l2ExponentPlus (alpha : Rat) :
    fmDipoleL2Exponent alpha = l2ExponentPlus 1 2 alpha := by
  unfold fmDipoleL2Exponent l2ExponentPlus indicialMu
  rw [Rat.div_def, Rat.div_def]
  grind

/-- Exact Fursaev-Miele dipole `L^2` normalizability criterion:
for `alpha > 0`, `2 / alpha - 3 > -1` iff `alpha < 1` (orbifold regime only). -/
theorem fm_dipole_l2_normalizable_iff {alpha : Rat} (hpos : 0 < alpha) :
    -1 < fmDipoleL2Exponent alpha ↔ alpha < 1 := by
  unfold fmDipoleL2Exponent
  have h1 : (-1 : Rat) < (2 : Rat) / alpha - 3 ↔ (2 : Rat) < (2 : Rat) / alpha := by grind
  rw [h1, rat_lt_div_iff hpos]
  grind

/-- For `alpha >= 1`, the formal Fursaev-Miele `(s = 2, k = 1)` radial indicial
exponent satisfies `2 / alpha - 3 <= -1` (hitting the limit-point boundary `-1`
at `alpha = 1` and strictly `< -1` on replica covers `alpha > 1`) and sits in
the Weyl limit-point regime (`|1 / alpha - 2| >= 1`). Note: at the smooth
endpoint `alpha = 1` the physical Fursaev-Miele dipole tensor vanishes
identically (prefactor `1 - alpha = 0`, verified in Audit 29); genuine non-`L^2`
dipole divergence occurs on replica covers `alpha > 1`. -/
theorem fm_dipole_fails_ge_one {alpha : Rat} (hge : 1 ≤ alpha) :
    fmDipoleL2Exponent alpha ≤ -1 ∧ InLimitPoint 1 2 alpha := by
  have hpos : 0 < alpha := by grind
  have hnot : ¬ (-1 < fmDipoleL2Exponent alpha) := by
    rw [fm_dipole_l2_normalizable_iff hpos]
    grind
  have hnlc : ¬ InLimitCircle 1 2 alpha := by
    rw [dipole_limit_circle_global_iff hpos]
    grind
  have hlp : InLimitPoint 1 2 alpha := by
    unfold InLimitCircle at hnlc
    unfold InLimitPoint
    grind
  exact ⟨by grind, hlp⟩

/-- On every integer replica cover `alpha = n >= 2`, the Fursaev-Miele dipole
integrand exponent satisfies `2 / n - 3 <= -2` (strictly non-integrable). -/
theorem fm_dipole_l2_replica_le_neg_two {n : Nat} (hn : 2 ≤ n) :
    fmDipoleL2Exponent (n : Rat) ≤ -2 := by
  unfold fmDipoleL2Exponent
  have hge2 : (2 : Rat) ≤ (n : Rat) := Rat.natCast_le_natCast.mpr hn
  have hpos : (0 : Rat) < (n : Rat) := by grind
  have h1 : (2 : Rat) / (n : Rat) - 3 ≤ -2 ↔ (2 : Rat) / (n : Rat) ≤ 1 := by grind
  rw [h1, rat_div_le_iff hpos]
  grind

-- ============================================================================
-- Part V: Exact SUSY k = s Limit-Circle Windows & Sign-Flip Theorems
-- ============================================================================

/-- Exact SUSY `s = 1, k = 1` limit-circle window:
for all `alpha > 0`, `|1 / alpha - 1| < 1` iff `alpha > 1/2`. -/
theorem susy_s1_limit_circle_iff {alpha : Rat} (hpos : 0 < alpha) :
    InLimitCircle 1 1 alpha ↔ (1 : Rat) / 2 < alpha := by
  rw [limit_circle_iff_cleared 1 1 hpos]
  grind

/-- The SUSY `s = 1, k = 1` channel remains limit-circle for every integer replica `n >= 2`. -/
theorem susy_s1_replica_limit_circle {n : Nat} (hn : 2 ≤ n) :
    InLimitCircle 1 1 (n : Rat) := by
  have hge2 : (2 : Rat) ≤ (n : Rat) := Rat.natCast_le_natCast.mpr hn
  have hpos : (0 : Rat) < (n : Rat) := by grind
  rw [susy_s1_limit_circle_iff hpos]
  grind

/-- Exact global SUSY `s = 2, k = 2` limit-circle window:
for all `alpha > 0`, `|2 / alpha - 2| < 1` iff `2/3 < alpha < 2`. -/
theorem susy_s2_limit_circle_global_iff {alpha : Rat} (hpos : 0 < alpha) :
    InLimitCircle 2 2 alpha ↔ ((2 : Rat) / 3 < alpha ∧ alpha < 2) := by
  rw [limit_circle_iff_cleared 2 2 hpos]
  grind

/-- Exact orbifold SUSY `s = 2, k = 2` threshold (`0 < alpha < 1`):
`|2 / alpha - 2| < 1` iff `alpha > 2/3`. -/
theorem susy_s2_limit_circle_orbifold_iff {alpha : Rat} (hpos : 0 < alpha) (hlt : alpha < 1) :
    InLimitCircle 2 2 alpha ↔ (2 : Rat) / 3 < alpha := by
  rw [susy_s2_limit_circle_global_iff hpos]
  exact ⟨fun h => h.1, fun h => ⟨h, by grind⟩⟩

/-- On integer replica covers `alpha = n >= 2`, the `s = 2, k = 2` mode exits the
limit-circle window (`InLimitPoint 2 2 n`), hitting the exact boundary `nu = 1` at `n = 2`. -/
theorem susy_s2_replica_ge_two_limit_point {n : Nat} (hn : 2 ≤ n) :
    InLimitPoint 2 2 (n : Rat) := by
  have hge2 : (2 : Rat) ≤ (n : Rat) := Rat.natCast_le_natCast.mpr hn
  have hpos : (0 : Rat) < (n : Rat) := by grind
  have hnot : ¬ InLimitCircle 2 2 (n : Rat) := by
    rw [susy_s2_limit_circle_global_iff hpos]
    grind
  unfold InLimitCircle at hnot
  unfold InLimitPoint
  grind

/-- Exact boundary value `nu_{2,2}(2) = 1`. -/
theorem susy_s2_at_two_eq_one : indicialNu 2 2 2 = 1 := by
  unfold indicialNu indicialMu ratAbs
  grind

/-- For `s > 0` and `alpha > 0`, both SUSY exponents `s * (1 - 1 / alpha)` and
`s * (1 / alpha - 1)` have exact absolute value equal to `nu_{s,s}(alpha)`. -/
theorem susy_exponents_abs_eq_nu {s : Int} (hs : 0 < s) {alpha : Rat} (hpos : 0 < alpha) :
    ratAbs (susyExponentMinus s alpha) = indicialNu s s alpha ∧
    ratAbs (susyExponentPlus s alpha) = indicialNu s s alpha := by
  have hplus_eq : susyExponentPlus s alpha = indicialMu s s alpha := by
    unfold susyExponentPlus indicialMu
    rw [Rat.div_def, Rat.div_def]
    grind
  have hminus_eq : susyExponentMinus s alpha = -indicialMu s s alpha := by
    unfold susyExponentMinus indicialMu
    rw [Rat.div_def, Rat.div_def]
    grind
  have _ := hs
  have _ := hpos
  unfold indicialNu
  rw [hplus_eq, hminus_eq, ratAbs_neg]
  exact ⟨rfl, rfl⟩

/-- Exact sign-flip theorem of `s * (1 - 1 / alpha)` and `s * (1 / alpha - 1)` across `alpha = 1`
for every positive spin `s > 0`:
- Orbifold (`0 < alpha < 1`): `c = -s` has negative exponent (`-nu`), `c = +s` has positive (`+nu`).
- Smooth (`alpha = 1`): both vanish.
- Replica cover (`alpha > 1`): `c = -s` has positive exponent (`+nu`), `c = +s` has negative (`-nu`). -/
theorem susy_exponent_sign_flip_across_one {s : Int} (hs : 0 < s) {alpha : Rat} (hpos : 0 < alpha) :
    (alpha < 1 →
      susyExponentMinus s alpha < 0 ∧
      0 < susyExponentPlus s alpha ∧
      susyExponentMinus s alpha = -indicialNu s s alpha ∧
      susyExponentPlus s alpha = indicialNu s s alpha) ∧
    (alpha = 1 →
      susyExponentMinus s alpha = 0 ∧ susyExponentPlus s alpha = 0) ∧
    (1 < alpha →
      0 < susyExponentMinus s alpha ∧
      susyExponentPlus s alpha < 0 ∧
      susyExponentMinus s alpha = indicialNu s s alpha ∧
      susyExponentPlus s alpha = -indicialNu s s alpha) := by
  have hs_pos : (0 : Rat) < (s : Rat) := Rat.intCast_lt_intCast.mpr hs
  have hplus_eq : susyExponentPlus s alpha = indicialMu s s alpha := by
    unfold susyExponentPlus indicialMu
    rw [Rat.div_def, Rat.div_def]
    grind
  have hminus_eq : susyExponentMinus s alpha = -susyExponentPlus s alpha := by
    unfold susyExponentMinus susyExponentPlus
    grind
  refine ⟨?_, ?_, ?_⟩
  · intro hlt
    have hinv : (1 : Rat) < 1 / alpha := by
      rw [rat_lt_div_iff hpos]
      grind
    have hsub : (0 : Rat) < 1 / alpha - 1 := by grind
    have hp : 0 < susyExponentPlus s alpha := by
      unfold susyExponentPlus
      exact Rat.mul_pos hs_pos hsub
    have hm : susyExponentMinus s alpha < 0 := by
      rw [hminus_eq]
      grind
    have hnu : indicialNu s s alpha = susyExponentPlus s alpha := by
      unfold indicialNu
      rw [← hplus_eq]
      unfold ratAbs
      have hge : 0 ≤ susyExponentPlus s alpha := Rat.le_of_lt hp
      rw [ite_eq_left hge]
    refine ⟨hm, hp, ?_, hnu.symm⟩
    rw [hminus_eq, hnu]
  · intro heq
    subst heq
    unfold susyExponentMinus susyExponentPlus
    have h1 : (1 : Rat) / 1 = 1 := by grind
    rw [h1]
    grind
  · intro hgt
    have hinv : (1 : Rat) / alpha < 1 := by
      rw [rat_div_lt_iff hpos]
      grind
    have hsub : (0 : Rat) < 1 - 1 / alpha := by grind
    have hm : 0 < susyExponentMinus s alpha := by
      unfold susyExponentMinus
      exact Rat.mul_pos hs_pos hsub
    have hp : susyExponentPlus s alpha < 0 := by
      grind
    have hnu : indicialNu s s alpha = susyExponentMinus s alpha := by
      unfold indicialNu
      rw [← hplus_eq]
      unfold ratAbs
      have hnot : ¬ (0 ≤ susyExponentPlus s alpha) := by grind
      rw [ite_eq_right hnot]
      grind
    refine ⟨hm, hp, hnu.symm, ?_⟩
    rw [hnu]
    grind

/-- Exact Krein/Friedrichs selection flip theorem inside the limit-circle window:
for `s > 0`, `alpha > 0`, and `InLimitCircle s s alpha`:
- On orbifolds (`alpha < 1`): `c = -s` (ghost) selects Krein, `c = +s` (Ch.A/Ch.B) selects Friedrichs.
- On smooth space (`alpha = 1`): both select smoothRegular.
- On replica covers (`alpha > 1`): `c = -s` selects Friedrichs, `c = +s` selects Krein. -/
theorem susy_extension_flip_across_one {s : Int} (hs : 0 < s) {alpha : Rat}
    (hpos : 0 < alpha) (hlc : InLimitCircle s s alpha) :
    (alpha < 1 →
      selectSusyExtension .minusSpin s alpha = .krein ∧
      selectSusyExtension .plusSpin s alpha = .friedrichs) ∧
    (alpha = 1 →
      selectSusyExtension .minusSpin s alpha = .smoothRegular ∧
      selectSusyExtension .plusSpin s alpha = .smoothRegular) ∧
    (1 < alpha →
      selectSusyExtension .minusSpin s alpha = .friedrichs ∧
      selectSusyExtension .plusSpin s alpha = .krein) := by
  have hnlp : ¬ (1 ≤ indicialNu s s alpha) := by
    unfold InLimitCircle at hlc
    grind
  have hsf := susy_exponent_sign_flip_across_one hs hpos
  refine ⟨?_, ?_, ?_⟩
  · intro hlt
    rcases hsf.1 hlt with ⟨hm, hp, _, _⟩
    have hnp : ¬ (susyExponentPlus s alpha < 0) := by grind
    constructor
    · unfold selectSusyExtension susyExponent
      rw [ite_eq_right hnlp, ite_eq_left hm]
    · unfold selectSusyExtension susyExponent
      rw [ite_eq_right hnlp, ite_eq_right hnp, ite_eq_left hp]
  · intro heq
    rcases hsf.2.1 heq with ⟨hm, hp⟩
    have h0lt : ¬ ((0 : Rat) < 0) := by grind
    constructor
    · unfold selectSusyExtension susyExponent
      rw [ite_eq_right hnlp, hm, ite_eq_right h0lt, ite_eq_right h0lt]
    · unfold selectSusyExtension susyExponent
      rw [ite_eq_right hnlp, hp, ite_eq_right h0lt, ite_eq_right h0lt]
  · intro hgt
    rcases hsf.2.2 hgt with ⟨hm, hp, _, _⟩
    have hnm : ¬ (susyExponentMinus s alpha < 0) := by grind
    constructor
    · unfold selectSusyExtension susyExponent
      rw [ite_eq_right hnlp, ite_eq_right hnm, ite_eq_left hm]
    · unfold selectSusyExtension susyExponent
      rw [ite_eq_right hnlp, ite_eq_left hp]

-- ============================================================================
-- Part VI: Exact Rational Analyticity of Matched-Collar a_1(alpha) Across alpha = 1
-- ============================================================================

/-- Sharp-cone Friedrichs `a_1^F(alpha; s = 0) = (1 - alpha^2) / (12 * alpha)`. -/
def a1FriedrichsS0 (alpha : Rat) : Rat :=
  (1 - alpha * alpha) / (12 * alpha)

/-- Sharp-cone Friedrichs `a_1^F(alpha; s = 1)` for `alpha in (0, 1)` where `{alpha} = alpha`. -/
def a1FriedrichsS1Below (alpha : Rat) : Rat :=
  (1 - alpha * alpha) / (12 * alpha) - alpha * (1 - alpha) / (2 * alpha)

/-- Sharp-cone Friedrichs `a_1^F(alpha; s = 1)` for `alpha in (1, 2)` where `{alpha} = alpha - 1`. -/
def a1FriedrichsS1Above (alpha : Rat) : Rat :=
  (1 - alpha * alpha) / (12 * alpha) - (alpha - 1) * (2 - alpha) / (2 * alpha)

/-- Sharp-cone Friedrichs `a_1^F(alpha; s = 2)` for `alpha in (1/2, 1)` where `{2*alpha} = 2*alpha - 1`. -/
def a1FriedrichsS2Below (alpha : Rat) : Rat :=
  (1 - alpha * alpha) / (12 * alpha) - (2 * alpha - 1) * (2 - 2 * alpha) / (2 * alpha)

/-- Sharp-cone Friedrichs `a_1^F(alpha; s = 2)` for `alpha in (1, 3/2)` where `{2*alpha} = 2*alpha - 2`. -/
def a1FriedrichsS2Above (alpha : Rat) : Rat :=
  (1 - alpha * alpha) / (12 * alpha) - (2 * alpha - 2) * (3 - 2 * alpha) / (2 * alpha)

/-- Exact cusp cancellation for `s = 1, c = +1` (Hodge / Ch.B):
orbifold Friedrichs `a_1^F(alpha < 1)` and replica Krein-shifted `a_1^F(alpha > 1) + (1 - 1/alpha)`
agree identically with the single smooth rational function `(1 - alpha)*(1 - 5*alpha)/(12*alpha)`
(linear slope `-1/3 = 1/6 - (+1)/2` at `alpha = 1`). -/
theorem susy_s1_plus_analytic_across_one {alpha : Rat} (hpos : 0 < alpha) :
    a1FriedrichsS1Below alpha = (1 - alpha) * (1 - 5 * alpha) / (12 * alpha) ∧
    a1FriedrichsS1Above alpha + (1 - 1 / alpha) = (1 - alpha) * (1 - 5 * alpha) / (12 * alpha) := by
  have hne : alpha ≠ 0 := Rat.ne_of_gt hpos
  have h12ne : 12 * alpha ≠ 0 := by grind
  have h2ne : 2 * alpha ≠ 0 := by grind
  constructor
  · unfold a1FriedrichsS1Below
    rw [rat_eq_div_iff h12ne]
    have hmul : ((1 - alpha * alpha) / (12 * alpha) - alpha * (1 - alpha) / (2 * alpha)) * (12 * alpha)
        = (1 - alpha * alpha) / (12 * alpha) * (12 * alpha)
          - 6 * (alpha * (1 - alpha) / (2 * alpha) * (2 * alpha)) := by grind
    rw [hmul, Rat.div_mul_cancel h12ne, Rat.div_mul_cancel h2ne]
    grind
  · unfold a1FriedrichsS1Above
    rw [rat_eq_div_iff h12ne]
    have hmul : ((1 - alpha * alpha) / (12 * alpha) - (alpha - 1) * (2 - alpha) / (2 * alpha) + (1 - 1 / alpha)) * (12 * alpha)
        = (1 - alpha * alpha) / (12 * alpha) * (12 * alpha)
          - 6 * ((alpha - 1) * (2 - alpha) / (2 * alpha) * (2 * alpha))
          + 12 * alpha - 12 * ((1 / alpha) * alpha) := by grind
    rw [hmul, Rat.div_mul_cancel h12ne, Rat.div_mul_cancel h2ne, Rat.div_mul_cancel hne]
    grind

/-- Exact cusp cancellation for `s = 1, c = -1` (de Donder vector ghost):
orbifold Krein-shifted `a_1^F(alpha < 1) + (1/alpha - 1)` and replica Friedrichs `a_1^F(alpha > 1)`
agree identically with `(1 - alpha)*(13 - 5*alpha)/(12*alpha)`
(linear slope `+2/3 = 1/6 - (-1)/2` at `alpha = 1`). -/
theorem susy_s1_minus_analytic_across_one {alpha : Rat} (hpos : 0 < alpha) :
    a1FriedrichsS1Below alpha + (1 / alpha - 1) = (1 - alpha) * (13 - 5 * alpha) / (12 * alpha) ∧
    a1FriedrichsS1Above alpha = (1 - alpha) * (13 - 5 * alpha) / (12 * alpha) := by
  have hne : alpha ≠ 0 := Rat.ne_of_gt hpos
  have h12ne : 12 * alpha ≠ 0 := by grind
  have h2ne : 2 * alpha ≠ 0 := by grind
  constructor
  · unfold a1FriedrichsS1Below
    rw [rat_eq_div_iff h12ne]
    have hmul : ((1 - alpha * alpha) / (12 * alpha) - alpha * (1 - alpha) / (2 * alpha) + (1 / alpha - 1)) * (12 * alpha)
        = (1 - alpha * alpha) / (12 * alpha) * (12 * alpha)
          - 6 * (alpha * (1 - alpha) / (2 * alpha) * (2 * alpha))
          + 12 * ((1 / alpha) * alpha) - 12 * alpha := by grind
    rw [hmul, Rat.div_mul_cancel h12ne, Rat.div_mul_cancel h2ne, Rat.div_mul_cancel hne]
    grind
  · unfold a1FriedrichsS1Above
    rw [rat_eq_div_iff h12ne]
    have hmul : ((1 - alpha * alpha) / (12 * alpha) - (alpha - 1) * (2 - alpha) / (2 * alpha)) * (12 * alpha)
        = (1 - alpha * alpha) / (12 * alpha) * (12 * alpha)
          - 6 * ((alpha - 1) * (2 - alpha) / (2 * alpha) * (2 * alpha)) := by grind
    rw [hmul, Rat.div_mul_cancel h12ne, Rat.div_mul_cancel h2ne]
    grind

/-- Exact cusp cancellation for `s = 2, c = +2` (`O_EH + O_gf` Ch.A):
orbifold Friedrichs `a_1^F(alpha < 1)` and replica Krein-shifted `a_1^F(alpha > 1) + (2 - 2/alpha)`
agree identically with `(1 - alpha)*(13 - 23*alpha)/(12*alpha)`
(linear slope `-5/6 = 1/6 - (+2)/2` at `alpha = 1`). -/
theorem susy_s2_plus_analytic_across_one {alpha : Rat} (hpos : 0 < alpha) :
    a1FriedrichsS2Below alpha = (1 - alpha) * (13 - 23 * alpha) / (12 * alpha) ∧
    a1FriedrichsS2Above alpha + (2 - 2 / alpha) = (1 - alpha) * (13 - 23 * alpha) / (12 * alpha) := by
  have hne : alpha ≠ 0 := Rat.ne_of_gt hpos
  have h12ne : 12 * alpha ≠ 0 := by grind
  have h2ne : 2 * alpha ≠ 0 := by grind
  constructor
  · unfold a1FriedrichsS2Below
    rw [rat_eq_div_iff h12ne]
    have hmul : ((1 - alpha * alpha) / (12 * alpha) - (2 * alpha - 1) * (2 - 2 * alpha) / (2 * alpha)) * (12 * alpha)
        = (1 - alpha * alpha) / (12 * alpha) * (12 * alpha)
          - 6 * ((2 * alpha - 1) * (2 - 2 * alpha) / (2 * alpha) * (2 * alpha)) := by grind
    rw [hmul, Rat.div_mul_cancel h12ne, Rat.div_mul_cancel h2ne]
    grind
  · unfold a1FriedrichsS2Above
    rw [rat_eq_div_iff h12ne]
    have hmul : ((1 - alpha * alpha) / (12 * alpha) - (2 * alpha - 2) * (3 - 2 * alpha) / (2 * alpha) + (2 - 2 / alpha)) * (12 * alpha)
        = (1 - alpha * alpha) / (12 * alpha) * (12 * alpha)
          - 6 * ((2 * alpha - 2) * (3 - 2 * alpha) / (2 * alpha) * (2 * alpha))
          + 24 * alpha - 12 * ((2 / alpha) * alpha) := by grind
    rw [hmul, Rat.div_mul_cancel h12ne, Rat.div_mul_cancel h2ne, Rat.div_mul_cancel hne]
    grind

/-- Exact cusp cancellation for `s = 2, c = -2`:
orbifold Krein-shifted `a_1^F(alpha < 1) + (2/alpha - 2)` and replica Friedrichs `a_1^F(alpha > 1)`
agree identically with `(1 - alpha)*(37 - 23*alpha)/(12*alpha)`
(linear slope `+7/6 = 1/6 - (-2)/2` at `alpha = 1`). -/
theorem susy_s2_minus_analytic_across_one {alpha : Rat} (hpos : 0 < alpha) :
    a1FriedrichsS2Below alpha + (2 / alpha - 2) = (1 - alpha) * (37 - 23 * alpha) / (12 * alpha) ∧
    a1FriedrichsS2Above alpha = (1 - alpha) * (37 - 23 * alpha) / (12 * alpha) := by
  have hne : alpha ≠ 0 := Rat.ne_of_gt hpos
  have h12ne : 12 * alpha ≠ 0 := by grind
  have h2ne : 2 * alpha ≠ 0 := by grind
  constructor
  · unfold a1FriedrichsS2Below
    rw [rat_eq_div_iff h12ne]
    have hmul : ((1 - alpha * alpha) / (12 * alpha) - (2 * alpha - 1) * (2 - 2 * alpha) / (2 * alpha) + (2 / alpha - 2)) * (12 * alpha)
        = (1 - alpha * alpha) / (12 * alpha) * (12 * alpha)
          - 6 * ((2 * alpha - 1) * (2 - 2 * alpha) / (2 * alpha) * (2 * alpha))
          + 12 * ((2 / alpha) * alpha) - 24 * alpha := by grind
    rw [hmul, Rat.div_mul_cancel h12ne, Rat.div_mul_cancel h2ne, Rat.div_mul_cancel hne]
    grind
  · unfold a1FriedrichsS2Above
    rw [rat_eq_div_iff h12ne]
    have hmul : ((1 - alpha * alpha) / (12 * alpha) - (2 * alpha - 2) * (3 - 2 * alpha) / (2 * alpha)) * (12 * alpha)
        = (1 - alpha * alpha) / (12 * alpha) * (12 * alpha)
          - 6 * ((2 * alpha - 2) * (3 - 2 * alpha) / (2 * alpha) * (2 * alpha)) := by grind
    rw [hmul, Rat.div_mul_cancel h12ne, Rat.div_mul_cancel h2ne]
    grind

-- ============================================================================
-- Part VII: Explicit Interface Structure & Non-Vacuity Witnesses
-- ============================================================================

/-- Explicit interface separating the algebraic indicial classification from
the analytic matched-collar hypotheses (modeled on arXiv:2612.30255 App. F).
The continuum spectral realization and matching of smooth-collar solutions
onto the indicial asymptotics are supplied externally as analytic hypotheses. -/
structure SusyCollarChannel where
  spin : Int
  susySign : SusySign
  alpha : Rat
  spin_pos : 0 < spin
  alpha_pos : 0 < alpha
  in_limit_circle : InLimitCircle spin spin alpha

/-- Concrete curvature coupling `c_curv = +- spin` associated to a SUSY collar channel. -/
def SusyCollarChannel.cCurv (ch : SusyCollarChannel) : Int :=
  match ch.susySign with
  | .minusSpin => -ch.spin
  | .plusSpin => ch.spin

/-- Any `SusyCollarChannel` with `alpha < 1` selects Krein when `c_curv = -s`
and Friedrichs when `c_curv = +s`; with `alpha > 1`, the selection strictly flips. -/
theorem susyCollarChannel_selection_dichotomy (ch : SusyCollarChannel) :
    (ch.alpha < 1 →
      selectSusyExtension ch.susySign ch.spin ch.alpha =
        match ch.susySign with | .minusSpin => .krein | .plusSpin => .friedrichs) ∧
    (1 < ch.alpha →
      selectSusyExtension ch.susySign ch.spin ch.alpha =
        match ch.susySign with | .minusSpin => .friedrichs | .plusSpin => .krein) := by
  have h := susy_extension_flip_across_one ch.spin_pos ch.alpha_pos ch.in_limit_circle
  cases hsig : ch.susySign with
  | minusSpin =>
    exact ⟨fun hlt => (h.1 hlt).1, fun hgt => (h.2.2 hgt).1⟩
  | plusSpin =>
    exact ⟨fun hlt => (h.1 hlt).2, fun hgt => (h.2.2 hgt).2⟩

/-- Non-vacuity witness 1: de Donder vector ghost (`s = 1, c = -1`) on orbifold `alpha = 3/4`. -/
def deDonderGhostOrbifoldWitness : SusyCollarChannel where
  spin := 1
  susySign := .minusSpin
  alpha := (3 : Rat) / 4
  spin_pos := by omega
  alpha_pos := by grind
  in_limit_circle := by
    rw [susy_s1_limit_circle_iff (by grind)]
    grind

/-- Non-vacuity witness 2: de Donder vector ghost (`s = 1, c = -1`) on replica cover `alpha = 2`. -/
def deDonderGhostReplicaWitness : SusyCollarChannel where
  spin := 1
  susySign := .minusSpin
  alpha := 2
  spin_pos := by omega
  alpha_pos := by grind
  in_limit_circle := susy_s1_replica_limit_circle (n := 2) (by omega)

/-- Non-vacuity witness 3: `O_EH + O_gf` graviton Ch.A (`s = 2, c = +2`) on orbifold `alpha = 3/4`. -/
def gravitonChAOrbifoldWitness : SusyCollarChannel where
  spin := 2
  susySign := .plusSpin
  alpha := (3 : Rat) / 4
  spin_pos := by omega
  alpha_pos := by grind
  in_limit_circle := by
    rw [susy_s2_limit_circle_global_iff (by grind)]
    grind

/-- Non-vacuity witness 4: `O_EH + O_gf` graviton Ch.A (`s = 2, c = +2`) on fractional replica `alpha = 3/2`. -/
def gravitonChAReplicaWitness : SusyCollarChannel where
  spin := 2
  susySign := .plusSpin
  alpha := (3 : Rat) / 2
  spin_pos := by omega
  alpha_pos := by grind
  in_limit_circle := by
    rw [susy_s2_limit_circle_global_iff (by grind)]
    grind

/-- Witness verification: de Donder ghost flips from Krein (`alpha = 3/4`) to Friedrichs (`alpha = 2`),
while `O_EH + O_gf` Ch.A flips from Friedrichs (`alpha = 3/4`) to Krein (`alpha = 3/2`). -/
theorem witness_extension_flips :
    selectSusyExtension deDonderGhostOrbifoldWitness.susySign
      deDonderGhostOrbifoldWitness.spin deDonderGhostOrbifoldWitness.alpha = .krein ∧
    selectSusyExtension deDonderGhostReplicaWitness.susySign
      deDonderGhostReplicaWitness.spin deDonderGhostReplicaWitness.alpha = .friedrichs ∧
    selectSusyExtension gravitonChAOrbifoldWitness.susySign
      gravitonChAOrbifoldWitness.spin gravitonChAOrbifoldWitness.alpha = .friedrichs ∧
    selectSusyExtension gravitonChAReplicaWitness.susySign
      gravitonChAReplicaWitness.spin gravitonChAReplicaWitness.alpha = .krein := by
  refine ⟨?_, ?_, ?_, ?_⟩
  · exact (susyCollarChannel_selection_dichotomy deDonderGhostOrbifoldWitness).1 (by grind [deDonderGhostOrbifoldWitness])
  · exact (susyCollarChannel_selection_dichotomy deDonderGhostReplicaWitness).2 (by grind [deDonderGhostReplicaWitness])
  · exact (susyCollarChannel_selection_dichotomy gravitonChAOrbifoldWitness).1 (by grind [gravitonChAOrbifoldWitness])
  · exact (susyCollarChannel_selection_dichotomy gravitonChAReplicaWitness).2 (by grind [gravitonChAReplicaWitness])

/-- Sharp-cone BRST domain obstruction for the `k = s = 1` orbifold vector ghost
(`0 < alpha < 1`, `nu = (1 - alpha) / alpha > 0`; note the Krein ghost mode `u_K = r^{-nu}`
belongs to the tip `L^2(r dr)` domain ONLY inside the limit-circle window `1/2 < alpha < 1`):
- The Krein ghost mode `u_K = r^{-nu}` satisfies `A_{1,1} u_K = 0` (vanishing Ch.A image),
  but its cone-trace Ch.D image `2 * div(xi) = -B_{1,1} u_K = -2*nu * r^{-nu - 1}` has
  `L^2(r dr)` integrand exponent `kreinGhostChDL2Exponent alpha = 1 - 2/alpha < -1` for every
  `0 < alpha < 1` (strictly non-`L^2` at the tip, in particular throughout `1/2 < alpha < 1`).
- By contrast, the Friedrichs ghost mode `u_F = r^{+nu}` has `B_{1,1} u_F = 0` and Ch.A image
  `A_{1,1} u_F = 2*nu * r^{nu - 1}` with `L^2(r dr)` integrand exponent
  `friedrichsGhostChAL2Exponent alpha = 2/alpha - 3 > -1` for every `0 < alpha < 1`
  (strictly `L^2`-normalizable).

Scope: Lean certifies the exact rational indicial exponents and strict inequalities only.
Verification of exact helicity normalizations and full BRST domain preservation
`Q(D_ghost) subseteq D_graviton` across all channels remain open analytic obligations. -/
theorem krein_ghost_chD_non_l2_vs_friedrichs_l2 {alpha : Rat}
    (hpos : 0 < alpha) (hlt : alpha < 1) :
    indicialNu 1 1 alpha = (1 - alpha) / alpha ∧
    0 < indicialNu 1 1 alpha ∧
    kreinGhostChDL2Exponent alpha = 1 - 2 / alpha ∧
    kreinGhostChDL2Exponent alpha < -1 ∧
    friedrichsGhostChAL2Exponent alpha = 2 / alpha - 3 ∧
    -1 < friedrichsGhostChAL2Exponent alpha := by
  have hne : alpha ≠ 0 := Rat.ne_of_gt hpos
  have hmu : indicialMu 1 1 alpha = (1 - alpha) / alpha := by
    unfold indicialMu
    rw [rat_eq_div_iff hne]
    have h1 : ((1 : Int) : Rat) = 1 := rfl
    rw [h1]
    have hmul : (1 / alpha - 1) * alpha = (1 / alpha) * alpha - alpha := by grind
    rw [hmul, Rat.div_mul_cancel hne]
  have hnu_pos_raw : (0 : Rat) < (1 - alpha) / alpha := by
    rw [rat_lt_div_iff hpos]
    grind
  have hnu : indicialNu 1 1 alpha = (1 - alpha) / alpha := by
    unfold indicialNu
    rw [hmu]
    unfold ratAbs
    rw [ite_eq_left (Rat.le_of_lt hnu_pos_raw)]
  have h2over : (2 : Rat) < 2 / alpha := by
    rw [rat_lt_div_iff hpos]
    grind
  have hkrein_eq : kreinGhostChDL2Exponent alpha = 1 - 2 / alpha := by
    unfold kreinGhostChDL2Exponent
    rw [Rat.div_def, Rat.div_def]
    grind
  have hfried_eq : friedrichsGhostChAL2Exponent alpha = 2 / alpha - 3 := by
    unfold friedrichsGhostChAL2Exponent
    rw [Rat.div_def, Rat.div_def]
    grind
  refine ⟨hnu, by rw [hnu]; exact hnu_pos_raw, hkrein_eq, by rw [hkrein_eq]; grind,
    hfried_eq, by rw [hfried_eq]; grind⟩

end IndicialLimitCircle
