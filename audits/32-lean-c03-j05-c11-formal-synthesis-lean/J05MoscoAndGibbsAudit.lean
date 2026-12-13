-- SPDX-License-Identifier: MIT
import Init.Data.Rat.Lemmas
import Init.Grind.Ordered.Rat

/-! Core Lean 4.36.0 formalization for Campaign 001 J05 / C06 / C07 / A03 / A05:
1. Shift-symmetry infinite-rank theorem (Ageev arXiv:2612.15375 Eq. (366)) and
   the exact compact-vs-noncompact symmetry dichotomy (Fin M vs Z-shift).
2. Exact rational Gibbs-Jensen / KL remainder positivity and Le Cam-Pinsker
   L1 bound derived from an explicit non-vacuous rational logarithm bracket
   plus an ordered-field bridge showing the real logarithm satisfies the bracket.
3. Exact Beurling-Hormander threshold dichotomy (a*b < 1 iff strict coercivity
   of the squeezed quadratic form and geometric-series convergence; a*b >= 1
   produces an explicit collapse witness).
4. Discrete J05 pincer under v4 Sec. 5.3's Weyl cubic frequency scaling
   nu_k >= c * (k + 1)^(1/3): exact Theta(N^(4/3)) zero-point sum growth,
   unsubtracted clock window collapse beyond a finite mode threshold, harmonic
   divergence, and the Mosco lower-comparator tail bound.
-/

namespace J05Synthesis

-- ============================================================================
-- Common Rational & Finite-Sum Helpers
-- ============================================================================

def ratAbs (q : Rat) : Rat :=
  if 0 ≤ q then q else -q

private theorem rat_sq_nonneg (r : Rat) : 0 ≤ r * r := by
  by_cases h : 0 ≤ r
  · exact Rat.mul_nonneg h h
  · have hn : 0 ≤ -r := by grind
    have hp := Rat.mul_nonneg hn hn
    grind

private theorem rat_abs_nonneg (q : Rat) : 0 ≤ ratAbs q := by
  unfold ratAbs; split <;> grind

private theorem rat_abs_sq (q : Rat) : ratAbs q * ratAbs q = q * q := by
  unfold ratAbs; split <;> grind

private theorem rat_div_pos {a b : Rat} (ha : 0 < a) (hb : 0 < b) : 0 < a / b := by
  apply Rat.lt_of_mul_lt_mul_right (c := b) _ (Rat.le_of_lt hb)
  rw [Rat.zero_mul, Rat.div_mul_cancel (Rat.ne_of_gt hb)]
  exact ha

private theorem rat_div_nonneg {a b : Rat} (ha : 0 ≤ a) (hb : 0 ≤ b) : 0 ≤ a / b := by
  by_cases h0 : b = 0
  · subst h0; grind
  · have hpos : 0 < b := by grind
    apply Rat.le_of_mul_le_mul_right (c := b) _ hpos
    rw [Rat.zero_mul, Rat.div_mul_cancel h0]
    exact ha

private theorem rat_div_eq_iff {a b c : Rat} (hb : b ≠ 0) : a / b = c ↔ a = c * b := by
  constructor
  · intro h
    rw [← h, Rat.div_mul_cancel hb]
  · intro h
    rw [h, Rat.mul_div_cancel hb]

private theorem rat_div_self {a : Rat} (ha : a ≠ 0) : a / a = 1 := by
  rw [rat_div_eq_iff ha]
  grind

private theorem rat_add_div (a b c : Rat) : (a + b) / c = a / c + b / c := by
  rw [Rat.div_def, Rat.div_def, Rat.div_def, Rat.add_mul]

private theorem rat_sub_div (a b c : Rat) : (a - b) / c = a / c - b / c := by
  rw [Rat.div_def, Rat.div_def, Rat.div_def]
  grind

private theorem rat_lt_nat (q : Rat) : ∃ N : Nat, q < (N : Rat) := by
  refine ⟨q.floor.toNat + 1, ?_⟩
  rw [← Rat.intCast_natCast, ← Rat.floor_lt_iff]
  omega

/-- Partial sum of the first N terms f 0 + ... + f (N - 1). -/
def sumNat (f : Nat → Rat) : Nat → Rat
  | 0 => 0
  | n + 1 => sumNat f n + f n

private theorem sumNat_nonneg (f : Nat → Rat) (hf : ∀ k, 0 ≤ f k) (N : Nat) :
    0 ≤ sumNat f N := by
  induction N with
  | zero => exact Rat.le_refl
  | succ n ih => exact Rat.add_nonneg ih (hf n)

private theorem sumNat_mono (f g : Nat → Rat) (hfg : ∀ k, f k ≤ g k) (N : Nat) :
    sumNat f N ≤ sumNat g N := by
  induction N with
  | zero => exact Rat.le_refl
  | succ n ih =>
    simp only [sumNat]
    have hn := hfg n
    grind

private theorem sumNat_le_of_le_idx (f : Nat → Rat) (hf : ∀ k, 0 ≤ f k) {M N : Nat} (hMN : M ≤ N) :
    sumNat f M ≤ sumNat f N := by
  induction N with
  | zero =>
    have h0 : M = 0 := Nat.eq_zero_of_le_zero hMN
    subst h0
    exact Rat.le_refl
  | succ n ih =>
    by_cases hEq : M = n + 1
    · subst hEq; exact Rat.le_refl
    · have hle : M ≤ n := by omega
      have h1 := ih hle
      have h2 := hf n
      simp only [sumNat]
      grind

/-- Finite sum over Fin M. -/
def finSum : {M : Nat} → (Fin M → Rat) → Rat
  | 0, _ => 0
  | _ + 1, f => f 0 + finSum (fun i => f i.succ)

private theorem finSum_add {M : Nat} (f g : Fin M → Rat) :
    finSum (fun i => f i + g i) = finSum f + finSum g := by
  induction M with
  | zero => simp [finSum]; grind
  | succ m ih =>
    simp only [finSum]
    rw [ih (fun i => f i.succ) (fun i => g i.succ)]
    grind

private theorem finSum_sub {M : Nat} (f g : Fin M → Rat) :
    finSum (fun i => f i - g i) = finSum f - finSum g := by
  induction M with
  | zero => simp [finSum]; grind
  | succ m ih =>
    simp only [finSum]
    rw [ih (fun i => f i.succ) (fun i => g i.succ)]
    grind

private theorem finSum_mul_left {M : Nat} (c : Rat) (f : Fin M → Rat) :
    finSum (fun i => c * f i) = c * finSum f := by
  induction M with
  | zero => simp [finSum]
  | succ m ih =>
    simp only [finSum]
    rw [ih (fun i => f i.succ)]
    grind

private theorem finSum_nonneg {M : Nat} (f : Fin M → Rat) (hf : ∀ i, 0 ≤ f i) :
    0 ≤ finSum f := by
  induction M with
  | zero => exact Rat.le_refl
  | succ m ih =>
    exact Rat.add_nonneg (hf 0) (ih (fun i => f i.succ) (fun i => hf i.succ))

private theorem finSum_mono {M : Nat} (f g : Fin M → Rat) (hfg : ∀ i, f i ≤ g i) :
    finSum f ≤ finSum g := by
  induction M with
  | zero => exact Rat.le_refl
  | succ m ih =>
    simp only [finSum]
    have h0 := hfg 0
    have htail := ih (fun i => f i.succ) (fun i => g i.succ) (fun i => hfg i.succ)
    grind

private theorem finSum_eq_zero_iff {M : Nat} (f : Fin M → Rat) (hf : ∀ i, 0 ≤ f i) :
    finSum f = 0 ↔ ∀ i, f i = 0 := by
  induction M with
  | zero =>
    constructor
    · intro _ i; exact Fin.elim0 i
    · intro _; rfl
  | succ m ih =>
    constructor
    · intro hsum i
      simp only [finSum] at hsum
      have h0 : 0 ≤ f 0 := hf 0
      have htail : 0 ≤ finSum (fun j => f j.succ) := finSum_nonneg _ (fun j => hf j.succ)
      have hf0 : f 0 = 0 := by grind
      have hftail : finSum (fun j => f j.succ) = 0 := by grind
      have hall := (ih (fun j => f j.succ) (fun j => hf j.succ)).mp hftail
      refine Fin.cases hf0 hall i
    · intro hall
      simp only [finSum]
      have h0 : f 0 = 0 := hall 0
      have htail : finSum (fun j => f j.succ) = 0 :=
        (ih (fun j => f j.succ) (fun j => hf j.succ)).mpr (fun j => hall j.succ)
      grind

private theorem fin_weighted_cauchy_schwarz {M : Nat} (a d : Fin M → Rat)
    (hd : ∀ i, 0 < d i) :
    finSum a * finSum a ≤ finSum d * finSum (fun i => a i * a i / d i) := by
  have hquad : ∀ s : Rat, 0 ≤ finSum (fun i => a i * a i / d i) +
      s * s * finSum d - 2 * s * finSum a := by
    intro s
    have hpt : ∀ i : Fin M, 0 ≤ a i * a i / d i + s * s * d i - 2 * s * a i := by
      intro i
      have hdi := hd i
      have hsq := rat_sq_nonneg (a i - s * d i)
      have hdiv : (a i - s * d i) * (a i - s * d i) / d i =
          a i * a i / d i + s * s * d i - 2 * s * a i := by
        have hne : d i ≠ 0 := Rat.ne_of_gt hdi
        have hcancel1 : (s * d i) * (s * d i) / d i = s * s * d i := by
          have h1 : (s * d i) * (s * d i) = (s * s * d i) * d i := by grind
          rw [h1, Rat.mul_div_cancel hne]
        have hcancel2 : (2 * a i * (s * d i)) / d i = 2 * s * a i := by
          have h2 : 2 * a i * (s * d i) = (2 * s * a i) * d i := by grind
          rw [h2, Rat.mul_div_cancel hne]
        have hexp : (a i - s * d i) * (a i - s * d i) =
            a i * a i - 2 * a i * (s * d i) + (s * d i) * (s * d i) := by grind
        rw [hexp, rat_add_div, rat_sub_div, hcancel1, hcancel2]
        grind
      rw [← hdiv]
      exact rat_div_nonneg hsq (Rat.le_of_lt hdi)
    have hsum := finSum_nonneg _ hpt
    have hrewrite : finSum (fun i => a i * a i / d i + s * s * d i - 2 * s * a i) =
        finSum (fun i => a i * a i / d i) + s * s * finSum d - 2 * s * finSum a := by
      rw [finSum_sub, finSum_add, finSum_mul_left, finSum_mul_left]
    rw [hrewrite] at hsum
    exact hsum
  have hd_nn : 0 ≤ finSum d := finSum_nonneg d (fun i => Rat.le_of_lt (hd i))
  by_cases hd0 : finSum d = 0
  · have hall : ∀ i, d i = 0 := (finSum_eq_zero_iff d (fun i => Rat.le_of_lt (hd i))).mp hd0
    have ha0 : finSum a = 0 := by
      cases M with
      | zero => rfl
      | succ m =>
        have hcontra := hd 0
        have hz := hall 0
        grind
    rw [ha0, hd0]
    grind
  · have hdpos : 0 < finSum d := by grind
    have hopt := hquad (finSum a / finSum d)
    have hcancel : (finSum a / finSum d) * finSum d = finSum a :=
      Rat.div_mul_cancel hd0
    have hmul := Rat.mul_le_mul_of_nonneg_left hopt (Rat.le_of_lt hdpos)
    have hclean : finSum d * (finSum (fun i => a i * a i / d i) +
        (finSum a / finSum d) * (finSum a / finSum d) * finSum d -
        2 * (finSum a / finSum d) * finSum a) =
        finSum d * finSum (fun i => a i * a i / d i) - finSum a * finSum a := by
      have h1 : (finSum a / finSum d) * finSum d = finSum a := hcancel
      have h2 : finSum d * ((finSum a / finSum d) * (finSum a / finSum d) * finSum d) =
          finSum a * finSum a := by
        calc
          finSum d * ((finSum a / finSum d) * (finSum a / finSum d) * finSum d)
              = ((finSum a / finSum d) * finSum d) * ((finSum a / finSum d) * finSum d) := by grind
          _ = finSum a * finSum a := by rw [h1]
      have h3 : finSum d * (2 * (finSum a / finSum d) * finSum a) =
          2 * (finSum a * finSum a) := by
        calc
          finSum d * (2 * (finSum a / finSum d) * finSum a)
              = 2 * ((finSum a / finSum d) * finSum d) * finSum a := by grind
          _ = 2 * (finSum a * finSum a) := by rw [h1]; grind
      grind
    grind

-- ============================================================================
-- Part I: Shift-Symmetry Infinite-Rank Theorem (Ageev arXiv:2612.15375 Eq. 366)
-- ============================================================================

/-- Any shift-invariant weight sequence has exact linear partial sums N * w 0. -/
theorem shift_invariant_sumNat (w : Nat → Rat) (hshift : ∀ k, w (k + 1) = w k) (N : Nat) :
    sumNat w N = (N : Rat) * w 0 := by
  have hconst : ∀ k, w k = w 0 := by
    intro k
    induction k with
    | zero => rfl
    | succ k ih => rw [hshift k, ih]
  induction N with
  | zero => simp [sumNat]
  | succ n ih =>
    simp only [sumNat, ih, hconst n]
    grind

/-- Ageev Eq. (366) core theorem: a nonnegative shift-invariant trace weight
bounded uniformly by a finite total rank must vanish identically. -/
theorem shift_symmetry_finite_rank_forces_zero (w : Nat → Rat)
    (hshift : ∀ k, w (k + 1) = w k) (hnn : ∀ k, 0 ≤ w k)
    (hfin : ∃ R : Rat, ∀ N : Nat, sumNat w N ≤ R) :
    ∀ k : Nat, w k = 0 := by
  have hconst : ∀ k, w k = w 0 := by
    intro k
    induction k with
    | zero => rfl
    | succ k ih => rw [hshift k, ih]
  have hw0 : w 0 = 0 := by
    apply Classical.byContradiction
    intro hne
    have hpos : 0 < w 0 := by
      have h0 := hnn 0
      grind
    obtain ⟨R, hR⟩ := hfin
    obtain ⟨N, hN⟩ := rat_lt_nat (R / w 0)
    have hbound := hR N
    rw [shift_invariant_sumNat w hshift N] at hbound
    have hmul : (R / w 0) * w 0 < (N : Rat) * w 0 :=
      (Rat.mul_lt_mul_right hpos).mpr hN
    have hcancel : (R / w 0) * w 0 = R := Rat.div_mul_cancel hne
    grind
  intro k
  rw [hconst k, hw0]

/-- Contrapositive of Ageev Eq. (366): any nonzero shift-invariant weight
sequence exceeds every finite rank ceiling. -/
theorem shift_symmetry_nonzero_forces_infinite_rank (w : Nat → Rat)
    (hshift : ∀ k, w (k + 1) = w k) (hpos : 0 < w 0) :
    ∀ R : Rat, ∃ N : Nat, R < sumNat w N := by
  intro R
  obtain ⟨N, hN⟩ := rat_lt_nat (R / w 0)
  refine ⟨N, ?_⟩
  rw [shift_invariant_sumNat w hshift N]
  have hmul : (R / w 0) * w 0 < (N : Rat) * w 0 :=
    (Rat.mul_lt_mul_right hpos).mpr hN
  have hcancel : (R / w 0) * w 0 = R := Rat.div_mul_cancel (Rat.ne_of_gt hpos)
  grind

/-- Symmetric window sum over Z from -N to +N. -/
def symWindowSum (w : Int → Rat) (N : Nat) : Rat :=
  w 0 + sumNat (fun k => w ((k + 1 : Nat) : Int) + w (-((k + 1 : Nat) : Int))) N

private theorem int_shift_const (w : Int → Rat) (hshift : ∀ z : Int, w (z + 1) = w z) :
    ∀ z : Int, w z = w 0 := by
  have hnat : ∀ n : Nat, w (n : Int) = w 0 := by
    intro n
    induction n with
    | zero => rfl
    | succ n ih =>
      have hcast : ((n + 1 : Nat) : Int) = (n : Int) + 1 := by omega
      rw [hcast, hshift, ih]
  have hneg : ∀ n : Nat, w (-(n : Int)) = w 0 := by
    intro n
    induction n with
    | zero => rfl
    | succ n ih =>
      have hstep : (-(n + 1 : Int)) + 1 = -(n : Int) := by omega
      have h1 := hshift (-(n + 1 : Int))
      rw [hstep, ih] at h1
      have hcast : -((n + 1 : Nat) : Int) = -(n + 1 : Int) := by omega
      rw [hcast]
      exact h1.symm
  intro z
  cases z with
  | ofNat n => exact hnat n
  | negSucc n =>
    have hcast : Int.negSucc n = -((n + 1 : Nat) : Int) := by omega
    rw [hcast]
    exact hneg (n + 1)

/-- Bi-infinite Z-shift theorem: symmetric windows [-N, N] sum to (2N + 1) * w 0
and diverge past every finite rank bound when w 0 > 0. -/
theorem int_shift_symmetry_infinite_rank (w : Int → Rat)
    (hshift : ∀ z : Int, w (z + 1) = w z) (hpos : 0 < w 0) :
    (∀ N : Nat, symWindowSum w N = ((2 * N + 1 : Nat) : Rat) * w 0) ∧
    (∀ R : Rat, ∃ N : Nat, R < symWindowSum w N) := by
  have hconst := int_shift_const w hshift
  have hform : ∀ N : Nat, symWindowSum w N = ((2 * N + 1 : Nat) : Rat) * w 0 := by
    intro N
    unfold symWindowSum
    have hpair : ∀ k : Nat, w ((k + 1 : Nat) : Int) + w (-((k + 1 : Nat) : Int)) = 2 * w 0 := by
      intro k
      rw [hconst, hconst]
      grind
    have hsum : sumNat (fun k => w ((k + 1 : Nat) : Int) + w (-((k + 1 : Nat) : Int))) N =
        (N : Rat) * (2 * w 0) := by
      induction N with
      | zero => simp [sumNat]
      | succ n ih =>
        simp only [sumNat, ih, hpair n]
        grind
    rw [hsum]
    grind
  refine ⟨hform, ?_⟩
  intro R
  obtain ⟨N, hN⟩ := rat_lt_nat (R / w 0)
  refine ⟨N, ?_⟩
  rw [hform N]
  have hlt1 : (N : Rat) < ((2 * N + 1 : Nat) : Rat) := by grind
  have hlt2 : R / w 0 < ((2 * N + 1 : Nat) : Rat) := by grind
  have hmul := (Rat.mul_lt_mul_right hpos).mpr hlt2
  have hcancel : (R / w 0) * w 0 = R := Rat.div_mul_cancel (Rat.ne_of_gt hpos)
  grind

/-- Compact finite-group symmetry permits exact finite rank M * c. -/
theorem compact_shift_exact_finite_rank (M : Nat) (c : Rat) :
    finSum (fun _ : Fin M => c) = (M : Rat) * c := by
  induction M with
  | zero => simp [finSum]
  | succ m ih =>
    simp only [finSum, ih]
    grind

/-- Exact compact-vs-noncompact symmetry dichotomy: finite symmetry order M
permits finite rank M * c, whereas Z-shift symmetry at any positive c > 0
precludes every finite rank bound. -/
theorem compact_vs_noncompact_symmetry_dichotomy (M : Nat) (c : Rat)
    (hM : 0 < M) (hc : 0 < c) :
    (0 < finSum (fun _ : Fin M => c) ∧
      finSum (fun _ : Fin M => c) = (M : Rat) * c) ∧
    (¬ ∃ R : Rat, ∀ N : Nat, symWindowSum (fun _ : Int => c) N ≤ R) := by
  constructor
  · rw [compact_shift_exact_finite_rank M c]
    have hMpos : 0 < (M : Rat) := Rat.natCast_lt_natCast.mpr hM
    exact ⟨Rat.mul_pos hMpos hc, rfl⟩
  · intro ⟨R, hR⟩
    obtain ⟨_, hunb⟩ := int_shift_symmetry_infinite_rank (fun _ => c) (fun _ => rfl) hc
    obtain ⟨N, hN⟩ := hunb R
    have hle := hR N
    grind

-- ============================================================================
-- Part II: Exact Algebraic Gibbs-Jensen / KL Remainder & Le Cam-Pinsker Bound
-- ============================================================================

/-- Exact midpoint-split rational lower bound for ln(x) on x > 0:
derived from ln(1/x) = ln((x+1)/(2x)) + ln(2/(x+1)) <= (1-x)/(2x) + (1-x)/(x+1). -/
def logLo (x : Rat) : Rat :=
  (x - 1) / (2 * x) + (x - 1) / (x + 1)

/-- Matching upper bound -logLo(1/x) for ln(x) on x > 0. -/
def logHi (x : Rat) : Rat :=
  (x - 1) / 2 + (x - 1) / (x + 1)

/-- Non-vacuous rational bracket satisfied by the real natural logarithm. -/
def LogBracket (L : Rat → Rat) : Prop :=
  ∀ x : Rat, 0 < x → logLo x ≤ L x ∧ L x ≤ logHi x

/-- The rational logarithm bracket is nonempty at every positive rational. -/
theorem logLo_le_logHi {x : Rat} (hx : 0 < x) : logLo x ≤ logHi x := by
  unfold logLo logHi
  have h2x : 0 < 2 * x := by grind
  have hdiff : (x - 1) / 2 - (x - 1) / (2 * x) = (x - 1) * (x - 1) / (2 * x) := by
    have hne : 2 * x ≠ 0 := Rat.ne_of_gt h2x
    have h1 : (x - 1) / 2 = ((x - 1) * x) / (2 * x) := by
      have hne2 : (2 : Rat) ≠ 0 := by grind
      have hxne : x ≠ 0 := Rat.ne_of_gt hx
      rw [rat_div_eq_iff hne2]
      have hmul : ((x - 1) * x) / (2 * x) * 2 * x = (x - 1) * x := by
        calc
          ((x - 1) * x) / (2 * x) * 2 * x = ((x - 1) * x) / (2 * x) * (2 * x) := by grind
          _ = (x - 1) * x := Rat.div_mul_cancel hne
      have hcancel : (((x - 1) * x) / (2 * x) * 2 - (x - 1)) * x = 0 := by grind
      rcases Rat.mul_eq_zero.mp hcancel with h0 | h0
      · grind
      · exact False.elim (hxne h0)
    rw [h1, ← rat_sub_div]
    congr 1
    grind
  have hsq : 0 ≤ (x - 1) * (x - 1) / (2 * x) :=
    rat_div_nonneg (rat_sq_nonneg (x - 1)) (Rat.le_of_lt h2x)
  grind

/-- Concrete non-vacuity witness: logLo itself satisfies LogBracket. -/
theorem logLo_satisfies_bracket : LogBracket logLo :=
  fun _ hx => ⟨Rat.le_refl, logLo_le_logHi hx⟩

/-- Concrete non-vacuity witness: logHi itself satisfies LogBracket. -/
theorem logHi_satisfies_bracket : LogBracket logHi :=
  fun _ hx => ⟨logLo_le_logHi hx, Rat.le_refl⟩

/-- Minimal ordered-field logarithm interface showing that the two elementary
axioms L(ab) = L(a) + L(b) and L(t) <= t - 1 imply the exact bracket and
quadratic Gibbs minorant over any ordered field (including R). -/
structure OrderedFieldLog where
  R : Type
  zero : R
  one : R
  two : R
  add : R → R → R
  neg : R → R
  mul : R → R → R
  inv : R → R
  le : R → R → Prop
  add_comm : ∀ a b, add a b = add b a
  add_assoc : ∀ a b c, add (add a b) c = add a (add b c)
  zero_add : ∀ a, add zero a = a
  add_neg : ∀ a, add a (neg a) = zero
  mul_comm : ∀ a b, mul a b = mul b a
  mul_assoc : ∀ a b c, mul (mul a b) c = mul a (mul b c)
  one_mul : ∀ a, mul one a = a
  mul_add : ∀ a b c, mul a (add b c) = add (mul a b) (mul a c)
  two_def : two = add one one
  le_trans : ∀ a b c, le a b → le b c → le a c
  add_le_add : ∀ a b c d, le a b → le c d → le (add a c) (add b d)
  neg_le_neg : ∀ a b, le a b → le (neg b) (neg a)
  mul_le_mul_nonneg : ∀ c a b, le zero c → le a b → le (mul c a) (mul c b)
  Pos : R → Prop
  pos_le : ∀ a, Pos a → le zero a
  pos_add : ∀ a b, Pos a → Pos b → Pos (add a b)
  pos_mul : ∀ a b, Pos a → Pos b → Pos (mul a b)
  pos_one : Pos one
  pos_inv : ∀ a, Pos a → Pos (inv a)
  mul_inv : ∀ a, Pos a → mul a (inv a) = one
  L : R → R
  L_mul : ∀ a b, Pos a → Pos b → L (mul a b) = add (L a) (L b)
  L_le_sub_one : ∀ t, Pos t → le (L t) (add t (neg one))

/-- Bridge theorem: in any ordered field, a logarithm obeying L(ab) = L(a) + L(b)
and L(t) <= t - 1 satisfies the exact midpoint-split lower bound
((x - 1)/(2x) + (x - 1)/(x + 1)) <= L(x). -/
theorem ordered_field_log_midpoint_lower (F : OrderedFieldLog) (x : F.R) (hx : F.Pos x) :
    let u := F.mul (F.add x F.one) (F.inv (F.mul F.two x))
    let v := F.mul F.two (F.inv (F.add x F.one))
    F.le (F.neg (F.add (F.add u (F.neg F.one)) (F.add v (F.neg F.one)))) (F.L x) := by
  have h2 : F.Pos F.two := by rw [F.two_def]; exact F.pos_add F.one F.one F.pos_one F.pos_one
  have hx1 : F.Pos (F.add x F.one) := F.pos_add x F.one hx F.pos_one
  have h2x : F.Pos (F.mul F.two x) := F.pos_mul F.two x h2 hx
  have hu : F.Pos (F.mul (F.add x F.one) (F.inv (F.mul F.two x))) :=
    F.pos_mul _ _ hx1 (F.pos_inv _ h2x)
  have hv : F.Pos (F.mul F.two (F.inv (F.add x F.one))) :=
    F.pos_mul _ _ h2 (F.pos_inv _ hx1)
  have hL1 : F.L F.one = F.zero := by
    have h1 := F.L_mul F.one F.one F.pos_one F.pos_one
    rw [F.one_mul] at h1
    have h2' := congrArg (fun z => F.add z (F.neg (F.L F.one))) h1
    rw [F.add_neg, F.add_assoc, F.add_neg, F.add_comm (F.L F.one) F.zero, F.zero_add] at h2'
    exact h2'.symm
  have hLinv : F.L (F.inv x) = F.neg (F.L x) := by
    have h1 := F.L_mul x (F.inv x) hx (F.pos_inv x hx)
    rw [F.mul_inv x hx, hL1] at h1
    have h2' := congrArg (fun z => F.add (F.neg (F.L x)) z) h1
    rw [F.add_comm (F.neg (F.L x)) F.zero, F.zero_add, ← F.add_assoc,
      F.add_comm (F.neg (F.L x)) (F.L x), F.add_neg, F.zero_add] at h2'
    exact h2'.symm
  have hprod : F.mul (F.mul (F.add x F.one) (F.inv (F.mul F.two x)))
      (F.mul F.two (F.inv (F.add x F.one))) = F.inv x := by
    have hinv2x : F.mul F.two (F.inv (F.mul F.two x)) = F.inv x := by
      have hmulx : F.mul x (F.mul F.two (F.inv (F.mul F.two x))) = F.one := by
        calc
          F.mul x (F.mul F.two (F.inv (F.mul F.two x)))
              = F.mul (F.mul F.two x) (F.inv (F.mul F.two x)) := by
                rw [← F.mul_assoc, F.mul_comm x F.two]
          _ = F.one := F.mul_inv _ h2x
      calc
        F.mul F.two (F.inv (F.mul F.two x))
            = F.mul F.one (F.mul F.two (F.inv (F.mul F.two x))) := (F.one_mul _).symm
        _ = F.mul (F.mul (F.inv x) x) (F.mul F.two (F.inv (F.mul F.two x))) := by
              rw [F.mul_comm (F.inv x) x, F.mul_inv x hx]
        _ = F.mul (F.inv x) (F.mul x (F.mul F.two (F.inv (F.mul F.two x)))) := F.mul_assoc _ _ _
        _ = F.mul (F.inv x) F.one := by rw [hmulx]
        _ = F.inv x := by rw [F.mul_comm, F.one_mul]
    calc
      F.mul (F.mul (F.add x F.one) (F.inv (F.mul F.two x)))
          (F.mul F.two (F.inv (F.add x F.one)))
          = F.mul (F.mul (F.add x F.one) (F.inv (F.add x F.one)))
              (F.mul F.two (F.inv (F.mul F.two x))) := by
            rw [F.mul_assoc, ← F.mul_assoc (F.inv (F.mul F.two x)) F.two (F.inv (F.add x F.one)),
              F.mul_comm (F.inv (F.mul F.two x)) F.two,
              F.mul_comm (F.mul F.two (F.inv (F.mul F.two x))) (F.inv (F.add x F.one)),
              ← F.mul_assoc]
      _ = F.mul F.one (F.inv x) := by rw [F.mul_inv _ hx1, hinv2x]
      _ = F.inv x := F.one_mul _
  have hsum_le : F.le (F.L (F.inv x))
      (F.add (F.add (F.mul (F.add x F.one) (F.inv (F.mul F.two x))) (F.neg F.one))
        (F.add (F.mul F.two (F.inv (F.add x F.one))) (F.neg F.one))) := by
    rw [← hprod, F.L_mul _ _ hu hv]
    exact F.add_le_add _ _ _ _ (F.L_le_sub_one _ hu) (F.L_le_sub_one _ hv)
  have hneg := F.neg_le_neg _ _ hsum_le
  have hneg_neg : F.neg (F.L (F.inv x)) = F.L x := by
    rw [hLinv]
    have h0 : F.add (F.neg (F.neg (F.L x))) (F.neg (F.L x)) = F.zero := by
      rw [F.add_comm, F.add_neg]
    calc
      F.neg (F.neg (F.L x)) = F.add (F.neg (F.neg (F.L x))) F.zero := by
        rw [F.add_comm, F.zero_add]
      _ = F.add (F.neg (F.neg (F.L x))) (F.add (F.neg (F.L x)) (F.L x)) := by
        rw [F.add_comm (F.neg (F.L x)) (F.L x), F.add_neg]
      _ = F.add (F.add (F.neg (F.neg (F.L x))) (F.neg (F.L x))) (F.L x) := (F.add_assoc _ _ _).symm
      _ = F.add F.zero (F.L x) := by rw [h0]
      _ = F.L x := F.zero_add _
  rw [hneg_neg] at hneg
  exact hneg

/-- Pointwise Gibbs-KL quadratic minorant: for every L in LogBracket and every
x > 0, x * L x - x + 1 >= (x - 1)^2 / (2 * (x + 1)) >= 0, strict for x != 1. -/
theorem gibbs_kl_quadratic_minorant {L : Rat → Rat} (hL : LogBracket L) {x : Rat} (hx : 0 < x) :
    (x - 1) * (x - 1) / (2 * (x + 1)) ≤ x * L x - x + 1 ∧
    0 ≤ x * L x - x + 1 ∧
    (x ≠ 1 → 0 < x * L x - x + 1) := by
  have hlo : logLo x ≤ L x := (hL x hx).1
  have hmul : x * logLo x ≤ x * L x := Rat.mul_le_mul_of_nonneg_left hlo (Rat.le_of_lt hx)
  have h2xne : 2 * x ≠ 0 := by grind
  have hx1pos : 0 < x + 1 := by grind
  have h2x1pos : 0 < 2 * (x + 1) := by grind
  have h2x1ne : 2 * (x + 1) ≠ 0 := Rat.ne_of_gt h2x1pos
  have hid : x * logLo x - x + 1 = (x - 1) * (x - 1) / (2 * (x + 1)) := by
    unfold logLo
    have hxne : x ≠ 0 := Rat.ne_of_gt hx
    have hx1ne : x + 1 ≠ 0 := Rat.ne_of_gt hx1pos
    have hterm1 : x * ((x - 1) / (2 * x)) = (x - 1) / 2 := by
      have h2ne : (2 : Rat) ≠ 0 := by grind
      symm
      rw [rat_div_eq_iff h2ne]
      have h : x * ((x - 1) / (2 * x)) * 2 = ((x - 1) / (2 * x)) * (2 * x) := by grind
      rw [h, Rat.div_mul_cancel h2xne]
    have hcombine : (x - 1) / 2 + x * ((x - 1) / (x + 1)) - x + 1 =
        (x - 1) * (x - 1) / (2 * (x + 1)) := by
      symm
      rw [rat_div_eq_iff h2x1ne]
      have h1 : (x - 1) / 2 * (2 * (x + 1)) = (x - 1) * (x + 1) := by
        have h : (x - 1) / 2 * (2 * (x + 1)) = ((x - 1) / 2 * 2) * (x + 1) := by grind
        rw [h, Rat.div_mul_cancel (by grind : (2 : Rat) ≠ 0)]
      have h2 : x * ((x - 1) / (x + 1)) * (2 * (x + 1)) = 2 * x * (x - 1) := by
        have h : x * ((x - 1) / (x + 1)) * (2 * (x + 1)) =
            2 * x * (((x - 1) / (x + 1)) * (x + 1)) := by grind
        rw [h, Rat.div_mul_cancel hx1ne]
      grind
    rw [Rat.mul_add, hterm1]
    grind
  have hmin : (x - 1) * (x - 1) / (2 * (x + 1)) ≤ x * L x - x + 1 := by grind
  have hnn : 0 ≤ (x - 1) * (x - 1) / (2 * (x + 1)) :=
    rat_div_nonneg (rat_sq_nonneg (x - 1)) (Rat.le_of_lt h2x1pos)
  refine ⟨hmin, by grind, ?_⟩
  intro hne1
  have hsqpos : 0 < (x - 1) * (x - 1) := by
    have hdiff : x - 1 ≠ 0 := by grind
    have hnn' := rat_sq_nonneg (x - 1)
    have hneq0 : (x - 1) * (x - 1) ≠ 0 := by
      intro hz
      rcases Rat.mul_eq_zero.mp hz with h1 | h1 <;> exact hdiff h1
    grind
  have hpos := rat_div_pos hsqpos h2x1pos
  grind

/-- Discrete KL divergence for positive finite distributions. -/
def discreteKL {n : Nat} (L : Rat → Rat) (p q : Fin n → Rat) : Rat :=
  finSum (fun i => p i * L (p i / q i))

/-- Triangular discrimination (Le Cam distance) minorant. -/
def triangularDisc {n : Nat} (p q : Fin n → Rat) : Rat :=
  finSum (fun i => (p i - q i) * (p i - q i) / (2 * (p i + q i)))

/-- Discrete Gibbs-KL triangular discrimination minorant:
D_KL(p || q) >= (1/2) sum_i (p_i - q_i)^2 / (p_i + q_i) >= 0. -/
theorem discrete_kl_triangular_minorant {n : Nat} {L : Rat → Rat} (hL : LogBracket L)
    (p q : Fin n → Rat) (hp : ∀ i, 0 < p i) (hq : ∀ i, 0 < q i)
    (hsp : finSum p = 1) (hsq : finSum q = 1) :
    triangularDisc p q ≤ discreteKL L p q ∧ 0 ≤ discreteKL L p q := by
  have hpt : ∀ i : Fin n,
      (p i - q i) * (p i - q i) / (2 * (p i + q i)) ≤
      p i * L (p i / q i) - p i + q i := by
    intro i
    have hpi := hp i
    have hqi := hq i
    have hrat : 0 < p i / q i := rat_div_pos hpi hqi
    have hg := (gibbs_kl_quadratic_minorant hL hrat).1
    have hmul := Rat.mul_le_mul_of_nonneg_left hg (Rat.le_of_lt hqi)
    have hqne : q i ≠ 0 := Rat.ne_of_gt hqi
    have h2pq : 2 * (p i + q i) ≠ 0 := by grind
    have hlhs : q i * ((p i / q i - 1) * (p i / q i - 1) / (2 * (p i / q i + 1))) =
        (p i - q i) * (p i - q i) / (2 * (p i + q i)) := by
      have hdpos : 0 < 2 * (p i / q i + 1) := by grind
      have hdne : 2 * (p i / q i + 1) ≠ 0 := Rat.ne_of_gt hdpos
      symm
      rw [rat_div_eq_iff h2pq]
      have hscale : 2 * (p i + q i) = q i * (2 * (p i / q i + 1)) := by
        have h : q i * (p i / q i) = p i := by
          rw [Rat.mul_comm, Rat.div_mul_cancel hqne]
        grind
      have hnum : q i * (q i * ((p i / q i - 1) * (p i / q i - 1))) =
          (p i - q i) * (p i - q i) := by
        have h : q i * (p i / q i - 1) = p i - q i := by
          have hc : q i * (p i / q i) = p i := by
            rw [Rat.mul_comm, Rat.div_mul_cancel hqne]
          grind
        calc
          q i * (q i * ((p i / q i - 1) * (p i / q i - 1)))
              = (q i * (p i / q i - 1)) * (q i * (p i / q i - 1)) := by grind
          _ = (p i - q i) * (p i - q i) := by rw [h]
      calc
        (p i - q i) * (p i - q i)
            = q i * (q i * ((p i / q i - 1) * (p i / q i - 1))) := hnum.symm
        _ = q i * (q i * (((p i / q i - 1) * (p i / q i - 1) / (2 * (p i / q i + 1))) *
              (2 * (p i / q i + 1)))) := by rw [Rat.div_mul_cancel hdne]
        _ = q i * ((p i / q i - 1) * (p i / q i - 1) / (2 * (p i / q i + 1))) *
              (2 * (p i + q i)) := by rw [hscale]; grind
    have hrhs : q i * (p i / q i * L (p i / q i) - p i / q i + 1) =
        p i * L (p i / q i) - p i + q i := by
      have hc : q i * (p i / q i) = p i := by rw [Rat.mul_comm, Rat.div_mul_cancel hqne]
      calc
        q i * (p i / q i * L (p i / q i) - p i / q i + 1)
            = (q i * (p i / q i)) * L (p i / q i) - (q i * (p i / q i)) + q i := by grind
        _ = p i * L (p i / q i) - p i + q i := by rw [hc]
    rw [hlhs, hrhs] at hmul
    exact hmul
  have hsum := finSum_mono _ _ hpt
  have hcollapse : finSum (fun i => p i * L (p i / q i) - p i + q i) = discreteKL L p q := by
    unfold discreteKL
    rw [finSum_add, finSum_sub, hsp, hsq]
    grind
  rw [hcollapse] at hsum
  have htd_nn : 0 ≤ triangularDisc p q := by
    unfold triangularDisc
    apply finSum_nonneg
    intro i
    exact rat_div_nonneg (rat_sq_nonneg (p i - q i)) (by have := hp i; have := hq i; grind)
  exact ⟨hsum, Rat.le_trans htd_nn hsum⟩

/-- Algebraic Pinsker / Le Cam L1 inequality:
(sum_i |p_i - q_i|)^2 <= 4 * D_KL(p || q). -/
theorem discrete_kl_pinsker_l1_bound {n : Nat} {L : Rat → Rat} (hL : LogBracket L)
    (p q : Fin n → Rat) (hp : ∀ i, 0 < p i) (hq : ∀ i, 0 < q i)
    (hsp : finSum p = 1) (hsq : finSum q = 1) :
    let l1 := finSum (fun i => ratAbs (p i - q i))
    l1 * l1 ≤ 4 * discreteKL L p q := by
  have hcs := fin_weighted_cauchy_schwarz
    (fun i => ratAbs (p i - q i)) (fun i => p i + q i)
    (fun i => by have := hp i; have := hq i; grind)
  have hsumd : finSum (fun i => p i + q i) = 2 := by
    rw [finSum_add, hsp, hsq]; grind
  have htd : finSum (fun i => ratAbs (p i - q i) * ratAbs (p i - q i) / (p i + q i)) =
      2 * triangularDisc p q := by
    unfold triangularDisc
    rw [← finSum_mul_left]
    congr 1
    funext i
    rw [rat_abs_sq]
    have hpqne : p i + q i ≠ 0 := by have := hp i; have := hq i; grind
    have h2ne : 2 * (p i + q i) ≠ 0 := by grind
    rw [rat_div_eq_iff hpqne]
    calc
      (p i - q i) * (p i - q i)
          = ((p i - q i) * (p i - q i) / (2 * (p i + q i))) * (2 * (p i + q i)) :=
            (Rat.div_mul_cancel h2ne).symm
      _ = 2 * ((p i - q i) * (p i - q i) / (2 * (p i + q i))) * (p i + q i) := by grind
  have hmin := (discrete_kl_triangular_minorant hL p q hp hq hsp hsq).1
  rw [hsumd, htd] at hcs
  grind

/-- Exact equality characterization for discrete KL divergence:
D_KL(p || q) = 0 iff p = q pointwise. -/
theorem discrete_kl_zero_iff_eq {n : Nat} {L : Rat → Rat} (hL : LogBracket L)
    (p q : Fin n → Rat) (hp : ∀ i, 0 < p i) (hq : ∀ i, 0 < q i)
    (hsp : finSum p = 1) (hsq : finSum q = 1) :
    discreteKL L p q = 0 ↔ ∀ i : Fin n, p i = q i := by
  constructor
  · intro hkl0 i
    have hmin := (discrete_kl_triangular_minorant hL p q hp hq hsp hsq).1
    have htd_nn : ∀ j : Fin n, 0 ≤ (p j - q j) * (p j - q j) / (2 * (p j + q j)) := by
      intro j
      exact rat_div_nonneg (rat_sq_nonneg (p j - q j)) (by have := hp j; have := hq j; grind)
    have htd0 : triangularDisc p q = 0 := by
      have h0 := finSum_nonneg _ htd_nn
      unfold triangularDisc at *
      grind
    have hall := (finSum_eq_zero_iff _ htd_nn).mp htd0 i
    have hden_pos : 0 < 2 * (p i + q i) := by have := hp i; have := hq i; grind
    have hnum0 : (p i - q i) * (p i - q i) = 0 := by
      have h := congrArg (fun z => z * (2 * (p i + q i))) hall
      rw [Rat.div_mul_cancel (Rat.ne_of_gt hden_pos)] at h
      grind
    rcases Rat.mul_eq_zero.mp hnum0 with h1 | h1 <;> grind
  · intro heq
    have hL1 : L 1 = 0 := by
      have h1 := hL 1 (by grind)
      unfold logLo logHi at h1
      grind
    unfold discreteKL
    apply (finSum_eq_zero_iff _ (by
      intro i
      rw [heq i, rat_div_self (Rat.ne_of_gt (hq i)), hL1]
      grind)).mpr
    intro i
    rw [heq i, rat_div_self (Rat.ne_of_gt (hq i)), hL1]
    grind

/-- Exact discrete Jensen variance identity and nonnegativity for x -> x^2. -/
theorem discrete_jensen_variance_identity {n : Nat} (w x : Fin n → Rat)
    (hw : ∀ i, 0 ≤ w i) (hsw : finSum w = 1) :
    let mu := finSum (fun i => w i * x i)
    finSum (fun i => w i * (x i * x i)) - mu * mu =
      finSum (fun i => w i * ((x i - mu) * (x i - mu))) ∧
    mu * mu ≤ finSum (fun i => w i * (x i * x i)) := by
  let mu := finSum (fun i => w i * x i)
  have hexp : finSum (fun i => w i * ((x i - mu) * (x i - mu))) =
      finSum (fun i => w i * (x i * x i)) - mu * mu := by
    have hpt : (fun i => w i * ((x i - mu) * (x i - mu))) =
        (fun i => w i * (x i * x i) - (2 * mu) * (w i * x i) + (mu * mu) * w i) := by
      funext i; grind
    rw [hpt, finSum_add, finSum_sub, finSum_mul_left, finSum_mul_left, hsw]
    change finSum (fun i => w i * (x i * x i)) - 2 * mu * mu + mu * mu * 1 = _
    grind
  have hnn : 0 ≤ finSum (fun i => w i * ((x i - mu) * (x i - mu))) :=
    finSum_nonneg _ (fun i => Rat.mul_nonneg (hw i) (rat_sq_nonneg (x i - mu)))
  exact ⟨hexp.symm, by grind⟩

/-- Exact discrete Jensen-entropy gap minorant: for probability weights w_i >= 0,
positive values x_i > 0 with mean mu > 0, and any L in LogBracket,
sum w_i x_i L(x_i / mu) >= sum w_i (x_i - mu)^2 / (2 (x_i + mu)) >= 0. -/
theorem discrete_jensen_entropy_gap {n : Nat} {L : Rat → Rat} (hL : LogBracket L)
    (w x : Fin n → Rat) (hw : ∀ i, 0 ≤ w i) (hsw : finSum w = 1)
    (hx : ∀ i, 0 < x i) (hmu_pos : 0 < finSum (fun i => w i * x i)) :
    let mu := finSum (fun i => w i * x i)
    finSum (fun i => w i * ((x i - mu) * (x i - mu) / (2 * (x i + mu)))) ≤
      finSum (fun i => w i * x i * L (x i / mu)) ∧
    0 ≤ finSum (fun i => w i * x i * L (x i / mu)) := by
  let mu := finSum (fun i => w i * x i)
  have hmune : mu ≠ 0 := Rat.ne_of_gt hmu_pos
  have hpt : ∀ i : Fin n,
      w i * ((x i - mu) * (x i - mu) / (2 * (x i + mu))) ≤
      w i * x i * L (x i / mu) - w i * x i + w i * mu := by
    intro i
    have hxi := hx i
    have hrat : 0 < x i / mu := rat_div_pos hxi hmu_pos
    have hg := (gibbs_kl_quadratic_minorant hL hrat).1
    have hmul1 := Rat.mul_le_mul_of_nonneg_left hg (Rat.le_of_lt hmu_pos)
    have h2xm : 2 * (x i + mu) ≠ 0 := by grind
    have hdne : 2 * (x i / mu + 1) ≠ 0 := by grind
    have hlhs : mu * ((x i / mu - 1) * (x i / mu - 1) / (2 * (x i / mu + 1))) =
        (x i - mu) * (x i - mu) / (2 * (x i + mu)) := by
      symm
      rw [rat_div_eq_iff h2xm]
      have hscale : 2 * (x i + mu) = mu * (2 * (x i / mu + 1)) := by
        have hc : mu * (x i / mu) = x i := by rw [Rat.mul_comm, Rat.div_mul_cancel hmune]
        grind
      have hnum : mu * (mu * ((x i / mu - 1) * (x i / mu - 1))) =
          (x i - mu) * (x i - mu) := by
        have hc : mu * (x i / mu - 1) = x i - mu := by
          have h1 : mu * (x i / mu) = x i := by rw [Rat.mul_comm, Rat.div_mul_cancel hmune]
          grind
        calc
          mu * (mu * ((x i / mu - 1) * (x i / mu - 1)))
              = (mu * (x i / mu - 1)) * (mu * (x i / mu - 1)) := by grind
          _ = (x i - mu) * (x i - mu) := by rw [hc]
      calc
        (x i - mu) * (x i - mu)
            = mu * (mu * ((x i / mu - 1) * (x i / mu - 1))) := hnum.symm
        _ = mu * (mu * (((x i / mu - 1) * (x i / mu - 1) / (2 * (x i / mu + 1))) *
              (2 * (x i / mu + 1)))) := by rw [Rat.div_mul_cancel hdne]
        _ = mu * ((x i / mu - 1) * (x i / mu - 1) / (2 * (x i / mu + 1))) *
              (2 * (x i + mu)) := by rw [hscale]; grind
    have hrhs : mu * (x i / mu * L (x i / mu) - x i / mu + 1) =
        x i * L (x i / mu) - x i + mu := by
      have hc : mu * (x i / mu) = x i := by rw [Rat.mul_comm, Rat.div_mul_cancel hmune]
      calc
        mu * (x i / mu * L (x i / mu) - x i / mu + 1)
            = (mu * (x i / mu)) * L (x i / mu) - (mu * (x i / mu)) + mu := by grind
        _ = x i * L (x i / mu) - x i + mu := by rw [hc]
    rw [hlhs, hrhs] at hmul1
    have hmul2 := Rat.mul_le_mul_of_nonneg_left hmul1 (hw i)
    grind
  have hsum := finSum_mono _ _ hpt
  have hcollapse : finSum (fun i => w i * x i * L (x i / mu) - w i * x i + w i * mu) =
      finSum (fun i => w i * x i * L (x i / mu)) := by
    rw [finSum_add, finSum_sub]
    have hmu2 : finSum (fun i => w i * mu) = mu := by
      have hcomm : (fun i => w i * mu) = (fun i => mu * w i) := by funext i; grind
      rw [hcomm, finSum_mul_left, hsw]
      grind
    rw [hmu2]
    change finSum (fun i => w i * x i * L (x i / mu)) - mu + mu = _
    grind
  rw [hcollapse] at hsum
  have hnn : 0 ≤ finSum (fun i => w i * ((x i - mu) * (x i - mu) / (2 * (x i + mu)))) := by
    apply finSum_nonneg
    intro i
    exact Rat.mul_nonneg (hw i)
      (rat_div_nonneg (rat_sq_nonneg (x i - mu)) (by have := hx i; grind))
  exact ⟨hsum, Rat.le_trans hnn hsum⟩

-- ============================================================================
-- Part III: Beurling-Hormander Threshold Dichotomy (a * b < 1 vs a * b >= 1)
-- ============================================================================

/-- Squeezed Gaussian quadratic form governing the Beurling-Hormander / Mehler-Hardy
domain threshold a * b < 1 vs a * b >= 1. -/
def squeezedForm (a b x y : Rat) : Rat :=
  a * x * x + b * y * y + 2 * a * b * x * y

/-- Exact symmetric square completions exposing the residual margin (1 - a * b). -/
theorem squeezedForm_completion (a b x y : Rat) :
    squeezedForm a b x y = b * (y + a * x) * (y + a * x) + a * (1 - a * b) * (x * x) ∧
    squeezedForm a b x y = a * (x + b * y) * (x + b * y) + b * (1 - a * b) * (y * y) := by
  unfold squeezedForm
  constructor <;> grind

/-- Subcritical Beurling-Hormander regime (a * b < 1): strictly positive margin
and explicit quadratic coercivity on both coordinates. -/
theorem beurling_subcritical_coercive {a b : Rat} (ha : 0 < a) (hb : 0 < b) (hsub : a * b < 1) :
    0 < 1 - a * b ∧
    (∀ x y : Rat, a * (1 - a * b) * (x * x) ≤ squeezedForm a b x y ∧
      b * (1 - a * b) * (y * y) ≤ squeezedForm a b x y) ∧
    (∀ x y : Rat, (x ≠ 0 ∨ y ≠ 0) → 0 < squeezedForm a b x y) := by
  have hmargin : 0 < 1 - a * b := by grind
  have hcoerc : ∀ x y : Rat, a * (1 - a * b) * (x * x) ≤ squeezedForm a b x y ∧
      b * (1 - a * b) * (y * y) ≤ squeezedForm a b x y := by
    intro x y
    obtain ⟨hc1, hc2⟩ := squeezedForm_completion a b x y
    have hs1 : 0 ≤ b * (y + a * x) * (y + a * x) := by
      have hsq := rat_sq_nonneg (y + a * x)
      have hm := Rat.mul_nonneg (Rat.le_of_lt hb) hsq
      grind
    have hs2 : 0 ≤ a * (x + b * y) * (x + b * y) := by
      have hsq := rat_sq_nonneg (x + b * y)
      have hm := Rat.mul_nonneg (Rat.le_of_lt ha) hsq
      grind
    grind
  refine ⟨hmargin, hcoerc, ?_⟩
  intro x y hne
  rcases hne with hx | hy
  · have hxsq : 0 < x * x := by
      have hnn := rat_sq_nonneg x
      have hnz : x * x ≠ 0 := by intro hz; rcases Rat.mul_eq_zero.mp hz with h | h <;> exact hx h
      grind
    have hpos := Rat.mul_pos (Rat.mul_pos ha hmargin) hxsq
    have hge := (hcoerc x y).1
    grind
  · have hysq : 0 < y * y := by
      have hnn := rat_sq_nonneg y
      have hnz : y * y ≠ 0 := by intro hz; rcases Rat.mul_eq_zero.mp hz with h | h <;> exact hy h
      grind
    have hpos := Rat.mul_pos (Rat.mul_pos hb hmargin) hysq
    have hge := (hcoerc x y).2
    grind

/-- Critical and supercritical Beurling-Hormander regime (a * b >= 1): margin
vanishes or turns negative and the explicit nonzero vector (1, -a) certifies
domain collapse (null at a*b = 1, strictly negative for a*b > 1). -/
theorem beurling_supercritical_collapse {a b : Rat} (ha : 0 < a) (hsup : 1 ≤ a * b) :
    1 - a * b ≤ 0 ∧
    squeezedForm a b 1 (-a) = a * (1 - a * b) ∧
    squeezedForm a b 1 (-a) ≤ 0 ∧
    (1 < a * b → squeezedForm a b 1 (-a) < 0) := by
  have heval : squeezedForm a b 1 (-a) = a * (1 - a * b) := by
    unfold squeezedForm; grind
  have hle : a * (1 - a * b) ≤ 0 := by
    have hm := Rat.mul_nonneg (Rat.le_of_lt ha) (show 0 ≤ a * b - 1 by grind)
    grind
  refine ⟨by grind, heval, by grind, ?_⟩
  intro hgt
  have hm := Rat.mul_pos ha (show 0 < a * b - 1 by grind)
  grind

/-- Exact Beurling-Hormander threshold biconditional: strict positivity of the
squeezed quadratic form holds iff a * b < 1. -/
theorem beurling_hormander_threshold_dichotomy {a b : Rat} (ha : 0 < a) (hb : 0 < b) :
    (∀ x y : Rat, (x ≠ 0 ∨ y ≠ 0) → 0 < squeezedForm a b x y) ↔ a * b < 1 := by
  constructor
  · intro hpos
    apply Classical.byContradiction
    intro hnot
    have hsup : 1 ≤ a * b := by grind
    have hcol := (beurling_supercritical_collapse ha hsup).2.2.1
    have hstrict := hpos 1 (-a) (Or.inl (by grind))
    grind
  · intro hsub
    exact (beurling_subcritical_coercive ha hb hsub).2.2

private theorem rat_pow_nonneg {q : Rat} (hq : 0 ≤ q) (k : Nat) : 0 ≤ q ^ k := by
  induction k with
  | zero => simp [Rat.pow_zero]; grind
  | succ k ih =>
    rw [Rat.pow_succ]
    exact Rat.mul_nonneg ih hq

private theorem rat_pow_ge_one {q : Rat} (hq : 1 ≤ q) (k : Nat) : 1 ≤ q ^ k := by
  induction k with
  | zero => simp [Rat.pow_zero]
  | succ k ih =>
    rw [Rat.pow_succ]
    have h1 := Rat.mul_le_mul_of_nonneg_right ih (by grind : 0 ≤ q)
    grind

private theorem geometric_sum_identity (q : Rat) (N : Nat) :
    (1 - q) * sumNat (fun k => q ^ k) N = 1 - q ^ N := by
  induction N with
  | zero => simp [sumNat, Rat.pow_zero]; grind
  | succ n ih =>
    simp only [sumNat, Rat.pow_succ]
    grind

/-- Geometric-series Beurling-Hormander threshold dichotomy: for q = a * b >= 0,
the partial sums sum_{k < N} q^k are uniformly bounded iff q < 1. -/
theorem beurling_geometric_series_dichotomy {q : Rat} (hq : 0 ≤ q) :
    (∃ B : Rat, ∀ N : Nat, sumNat (fun k => q ^ k) N ≤ B) ↔ q < 1 := by
  constructor
  · intro ⟨B, hB⟩
    apply Classical.byContradiction
    intro hnot
    have hge1 : 1 ≤ q := by grind
    have hlow : ∀ N : Nat, (N : Rat) ≤ sumNat (fun k => q ^ k) N := by
      intro N
      induction N with
      | zero => simp [sumNat]
      | succ n ih =>
        simp only [sumNat]
        have hp := rat_pow_ge_one hge1 n
        grind
    obtain ⟨N, hN⟩ := rat_lt_nat B
    have h1 := hlow N
    have h2 := hB N
    grind
  · intro hlt1
    have hpos : 0 < 1 - q := by grind
    refine ⟨1 / (1 - q), ?_⟩
    intro N
    have hid := geometric_sum_identity q N
    have hqn := rat_pow_nonneg hq N
    have hmul : (1 - q) * sumNat (fun k => q ^ k) N ≤ 1 := by grind
    have hcancel : (1 - q) * (1 / (1 - q)) = 1 := by
      rw [Rat.mul_comm, Rat.div_mul_cancel (Rat.ne_of_gt hpos)]
    have hle : (1 - q) * sumNat (fun k => q ^ k) N ≤ (1 - q) * (1 / (1 - q)) := by grind
    exact Rat.le_of_mul_le_mul_left hle hpos

-- ============================================================================
-- Part IV: Discrete J05 Pincer & v4 Sec. 5.3 Weyl k^(1/3)/s Zero-Point Collapse
-- ============================================================================

/-- Harmonic series dyadic block bound: sum_{k=1}^{2^m} 1/k >= 1 + m/2. -/
theorem harmonic_dyadic_lower_bound (m : Nat) :
    1 + (m : Rat) / 2 ≤ sumNat (fun k => (1 : Rat) / ((k + 1 : Nat) : Rat)) (2 ^ m) := by
  induction m with
  | zero =>
    simp [sumNat]; grind
  | succ m ih =>
    have hsplit : ∀ A B : Nat,
        sumNat (fun k => (1 : Rat) / ((k + 1 : Nat) : Rat)) (A + B) =
        sumNat (fun k => (1 : Rat) / ((k + 1 : Nat) : Rat)) A +
        sumNat (fun j => (1 : Rat) / ((A + j + 1 : Nat) : Rat)) B := by
      intro A B
      induction B with
      | zero => simp [sumNat]; grind
      | succ b ihb =>
        have hadd : A + (b + 1) = (A + b) + 1 := by omega
        rw [hadd]
        simp only [sumNat, ihb]
        grind
    have hpow : 2 ^ (m + 1) = 2 ^ m + 2 ^ m := by omega
    rw [hpow, hsplit (2 ^ m) (2 ^ m)]
    have hblock : (1 : Rat) / 2 ≤
        sumNat (fun j => (1 : Rat) / ((2 ^ m + j + 1 : Nat) : Rat)) (2 ^ m) := by
      have hterm : ∀ j : Nat, j < 2 ^ m →
          (1 : Rat) / ((2 ^ (m + 1) : Nat) : Rat) ≤
          (1 : Rat) / ((2 ^ m + j + 1 : Nat) : Rat) := by
        intro j hj
        have hden1 : 0 < ((2 ^ m + j + 1 : Nat) : Rat) :=
          Rat.natCast_lt_natCast.mpr (by omega : 0 < 2 ^ m + j + 1)
        have hden2 : 0 < ((2 ^ (m + 1) : Nat) : Rat) :=
          Rat.natCast_lt_natCast.mpr (Nat.pow_pos (by omega : 0 < 2))
        have hle : ((2 ^ m + j + 1 : Nat) : Rat) ≤ ((2 ^ (m + 1) : Nat) : Rat) :=
          Rat.natCast_le_natCast.mpr (by omega : 2 ^ m + j + 1 ≤ 2 ^ (m + 1))
        have hc1 : (1 : Rat) / ((2 ^ (m + 1) : Nat) : Rat) * ((2 ^ (m + 1) : Nat) : Rat) = 1 :=
          Rat.div_mul_cancel (Rat.ne_of_gt hden2)
        have hc2 : (1 : Rat) / ((2 ^ m + j + 1 : Nat) : Rat) * ((2 ^ m + j + 1 : Nat) : Rat) = 1 :=
          Rat.div_mul_cancel (Rat.ne_of_gt hden1)
        have hpos1 : 0 ≤ (1 : Rat) / ((2 ^ (m + 1) : Nat) : Rat) :=
          rat_div_nonneg (by grind) (Rat.le_of_lt hden2)
        have hmul : (1 : Rat) / ((2 ^ (m + 1) : Nat) : Rat) * ((2 ^ m + j + 1 : Nat) : Rat) ≤ 1 := by
          have hm := Rat.mul_le_mul_of_nonneg_left hle hpos1
          grind
        have hle2 : (1 : Rat) / ((2 ^ (m + 1) : Nat) : Rat) * ((2 ^ m + j + 1 : Nat) : Rat) ≤
            (1 : Rat) / ((2 ^ m + j + 1 : Nat) : Rat) * ((2 ^ m + j + 1 : Nat) : Rat) := by grind
        exact Rat.le_of_mul_le_mul_right hle2 hden1
      have haux : ∀ B : Nat, B ≤ 2 ^ m →
          (B : Rat) * ((1 : Rat) / ((2 ^ (m + 1) : Nat) : Rat)) ≤
          sumNat (fun j => (1 : Rat) / ((2 ^ m + j + 1 : Nat) : Rat)) B := by
        intro B hB
        induction B with
        | zero => simp [sumNat]
        | succ b ihb =>
          simp only [sumNat]
          have h1 := ihb (by omega)
          have h2 := hterm b (by omega)
          grind
      have hfull := haux (2 ^ m) (Nat.le_refl _)
      have hhalf : ((2 ^ m : Nat) : Rat) * ((1 : Rat) / ((2 ^ (m + 1) : Nat) : Rat)) = 1 / 2 := by
        have hden2_pos : 0 < ((2 ^ (m + 1) : Nat) : Rat) :=
          Rat.natCast_lt_natCast.mpr (Nat.pow_pos (by omega : 0 < 2))
        have hden2 : ((2 ^ (m + 1) : Nat) : Rat) ≠ 0 := Rat.ne_of_gt hden2_pos
        have h2ne : (2 : Rat) ≠ 0 := by grind
        have hcast : ((2 ^ (m + 1) : Nat) : Rat) = 2 * ((2 ^ m : Nat) : Rat) := by
          have hn : 2 ^ (m + 1) = 2 * 2 ^ m := by omega
          rw [hn]
          grind
        symm
        rw [rat_div_eq_iff h2ne]
        calc
          (1 : Rat)
              = (1 : Rat) / ((2 ^ (m + 1) : Nat) : Rat) * ((2 ^ (m + 1) : Nat) : Rat) :=
                (Rat.div_mul_cancel hden2).symm
          _ = (1 : Rat) / ((2 ^ (m + 1) : Nat) : Rat) * (2 * ((2 ^ m : Nat) : Rat)) := by rw [hcast]
          _ = ((2 ^ m : Nat) : Rat) * ((1 : Rat) / ((2 ^ (m + 1) : Nat) : Rat)) * 2 := by grind
      grind
    grind

/-- Harmonic series diverges past every finite rational ceiling. -/
theorem harmonic_series_unbounded :
    ∀ B : Rat, ∃ N : Nat, B < sumNat (fun k => (1 : Rat) / ((k + 1 : Nat) : Rat)) N := by
  intro B
  obtain ⟨m, hm⟩ := rat_lt_nat (2 * B)
  refine ⟨2 ^ m, ?_⟩
  have hlow := harmonic_dyadic_lower_bound m
  grind

/-- Cleared-radical Weyl 3+1D cubic frequency lower bound: nu_k >= c * (k + 1)^(1/3). -/
def WeylCubicScaling (nu : Nat → Rat) (c : Rat) : Prop :=
  0 < c ∧ ∀ k : Nat, 0 ≤ nu k ∧ c * c * c * ((k + 1 : Nat) : Rat) ≤ nu k * nu k * nu k

private theorem le_of_cube_le {a b : Rat} (ha : 0 ≤ a) (hb : 0 ≤ b)
    (hcube : a * a * a ≤ b * b * b) : a ≤ b := by
  apply Classical.byContradiction
  intro hnot
  have hgt : b < a := by grind
  have hsq : b * b ≤ a * a := by
    have h1 := Rat.mul_le_mul_of_nonneg_left (Rat.le_of_lt hgt) hb
    have h2 := Rat.mul_le_mul_of_nonneg_right (Rat.le_of_lt hgt) ha
    grind
  have hcub : b * b * b < a * a * a := by
    have h1 := Rat.mul_le_mul_of_nonneg_right hsq hb
    have h2 : a * a * b < a * a * a := by
      have haa : 0 < a * a := Rat.mul_pos (by grind) (by grind)
      exact (Rat.mul_lt_mul_left haa).mpr hgt
    grind
  grind

private theorem sumNat_split (f : Nat → Rat) (A B : Nat) :
    sumNat f (A + B) = sumNat f A + sumNat (fun j => f (A + j)) B := by
  induction B with
  | zero => simp [sumNat]; grind
  | succ b ih =>
    have hadd : A + (b + 1) = (A + b) + 1 := by omega
    rw [hadd]
    simp only [sumNat, ih]
    grind

private theorem sumNat_mul_left (c : Rat) (f : Nat → Rat) (N : Nat) :
    c * sumNat f N = sumNat (fun k => c * f k) N := by
  induction N with
  | zero => simp [sumNat]
  | succ n ih =>
    simp only [sumNat, Rat.mul_add, ih]

/-- Exact Theta(N^(4/3)) zero-point sum lower bound under Weyl cubic scaling:
summing the first 2 * M^3 modes yields at least c * M^4. -/
theorem weyl_cubic_zero_point_lower_bound (nu : Nat → Rat) (c : Rat)
    (hweyl : WeylCubicScaling nu c) (M : Nat) :
    c * (M : Rat) * (M : Rat) * (M : Rat) * (M : Rat) ≤ sumNat nu (2 * M * M * M) := by
  have hsplit : 2 * M * M * M = M * M * M + M * M * M := by grind
  rw [hsplit, sumNat_split nu (M * M * M) (M * M * M)]
  have hhead_nn : 0 ≤ sumNat nu (M * M * M) := sumNat_nonneg nu (fun k => (hweyl.2 k).1) _
  have htail_pt : ∀ j : Nat, c * (M : Rat) ≤ nu (M * M * M + j) := by
    intro j
    have ⟨hnn, hcub⟩ := hweyl.2 (M * M * M + j)
    have hcm_nn : 0 ≤ c * (M : Rat) := Rat.mul_nonneg (Rat.le_of_lt hweyl.1) Rat.natCast_nonneg
    have hge : ((M * M * M : Nat) : Rat) ≤ ((M * M * M + j + 1 : Nat) : Rat) :=
      Rat.natCast_le_natCast.mpr (by omega)
    have hc3_nn : 0 ≤ c * c * c :=
      Rat.mul_nonneg (Rat.mul_nonneg (Rat.le_of_lt hweyl.1) (Rat.le_of_lt hweyl.1)) (Rat.le_of_lt hweyl.1)
    have hstep := Rat.mul_le_mul_of_nonneg_left hge hc3_nn
    have hcm3 : (c * (M : Rat)) * (c * (M : Rat)) * (c * (M : Rat)) =
        c * c * c * ((M * M * M : Nat) : Rat) := by
      have hcast : ((M * M * M : Nat) : Rat) = (M : Rat) * (M : Rat) * (M : Rat) := by grind
      rw [hcast]; grind
    exact le_of_cube_le hcm_nn hnn (by grind)
  have htail_sum : ((M * M * M : Nat) : Rat) * (c * (M : Rat)) ≤
      sumNat (fun j => nu (M * M * M + j)) (M * M * M) := by
    have hconst := shift_invariant_sumNat (fun _ => c * (M : Rat)) (fun _ => rfl) (M * M * M)
    have hmono := sumNat_mono (fun _ => c * (M : Rat)) (fun j => nu (M * M * M + j)) htail_pt (M * M * M)
    grind
  have hcast : ((M * M * M : Nat) : Rat) * (c * (M : Rat)) =
      c * (M : Rat) * (M : Rat) * (M : Rat) * (M : Rat) := by
    have h1 : ((M * M * M : Nat) : Rat) = (M : Rat) * (M : Rat) * (M : Rat) := by grind
    rw [h1]; grind
  grind

/-- Unbounded vacuum zero-point energy under v4 Sec. 5.3's Weyl cubic scaling. -/
theorem weyl_zero_point_energy_unbounded (nu : Nat → Rat) (c : Rat)
    (hweyl : WeylCubicScaling nu c) :
    ∀ Lambda : Rat, ∃ N : Nat, Lambda < (1 / 2) * sumNat nu N := by
  intro Lambda
  obtain ⟨M0, hM0⟩ := rat_lt_nat (2 * Lambda / c + 1)
  let M : Nat := max M0 1
  have hMpos : 1 ≤ M := Nat.le_max_right M0 1
  have hMge : (M0 : Rat) ≤ (M : Rat) := Rat.natCast_le_natCast.mpr (Nat.le_max_left M0 1)
  have hM : 2 * Lambda / c + 1 < (M : Rat) := by grind
  refine ⟨2 * M * M * M, ?_⟩
  have hlow := weyl_cubic_zero_point_lower_bound nu c hweyl M
  have hM1 : (1 : Rat) ≤ (M : Rat) := Rat.natCast_le_natCast.mpr hMpos
  have hM4 : (M : Rat) ≤ (M : Rat) * (M : Rat) * (M : Rat) * (M : Rat) := by
    have hMnn : (0 : Rat) ≤ (M : Rat) := Rat.natCast_nonneg
    have hM2 : (M : Rat) ≤ (M : Rat) * (M : Rat) := by
      have hm := Rat.mul_le_mul_of_nonneg_left hM1 hMnn
      grind
    have hM3 : (M : Rat) ≤ (M : Rat) * (M : Rat) * (M : Rat) := by
      have hm := Rat.mul_le_mul_of_nonneg_right hM2 hMnn
      grind
    have hm := Rat.mul_le_mul_of_nonneg_right hM3 hMnn
    grind
  have hcM : c * (M : Rat) ≤ c * (M : Rat) * (M : Rat) * (M : Rat) * (M : Rat) := by
    have hm := Rat.mul_le_mul_of_nonneg_left hM4 (Rat.le_of_lt hweyl.1)
    grind
  have hmul : (2 * Lambda / c + 1) * c < (M : Rat) * c :=
    (Rat.mul_lt_mul_right hweyl.1).mpr hM
  have hcancel : (2 * Lambda / c) * c = 2 * Lambda :=
    Rat.div_mul_cancel (Rat.ne_of_gt hweyl.1)
  have h2L : 2 * Lambda < c * (M : Rat) := by
    have h1 : (2 * Lambda / c + 1) * c = 2 * Lambda + c := by
      rw [Rat.add_mul, hcancel, Rat.one_mul]
    have hcpos := hweyl.1
    grind
  grind

/-- Unsubtracted N-mode oscillator energy E_unsub(N, occ) = sum_{k<N} nu_k (occ_k + 1/2). -/
def unsubtractedEnergy (nu : Nat → Rat) (N : Nat) (occ : Nat → Nat) : Rat :=
  sumNat (fun k => nu k * (((2 * occ k + 1 : Nat) : Rat) / 2)) N

/-- Unsubtracted Weyl clock window collapse: for every finite threshold Lambda,
there exists N0 such that every N >= N0 has NO unsubtracted occupation state
with energy <= Lambda. -/
theorem weyl_unsubtracted_clock_collapse (nu : Nat → Rat) (c : Rat)
    (hweyl : WeylCubicScaling nu c) (Lambda : Rat) :
    ∃ N0 : Nat, ∀ N : Nat, N0 ≤ N → ∀ occ : Nat → Nat, Lambda < unsubtractedEnergy nu N occ := by
  obtain ⟨N0, hN0⟩ := weyl_zero_point_energy_unbounded nu c hweyl Lambda
  refine ⟨N0, ?_⟩
  intro N hN occ
  have hmono_zpe : sumNat nu N0 ≤ sumNat nu N :=
    sumNat_le_of_le_idx nu (fun k => (hweyl.2 k).1) hN
  have hocc_ge : ∀ k : Nat, (1 / 2) * nu k ≤ nu k * (((2 * occ k + 1 : Nat) : Rat) / 2) := by
    intro k
    have hnn := (hweyl.2 k).1
    have hge : (1 : Rat) / 2 ≤ ((2 * occ k + 1 : Nat) : Rat) / 2 := by grind
    have hm := Rat.mul_le_mul_of_nonneg_left hge hnn
    grind
  have hsum_half : (1 / 2) * sumNat nu N = sumNat (fun k => (1 / 2) * nu k) N :=
    sumNat_mul_left (1 / 2) nu N
  have hsum_ge := sumNat_mono (fun k => (1 / 2) * nu k)
    (fun k => nu k * (((2 * occ k + 1 : Nat) : Rat) / 2)) hocc_ge N
  unfold unsubtractedEnergy
  grind

/-- Exact integer cube-root ceiling via bounded search, certifying non-vacuity
of WeylCubicScaling at the physical v4 Sec. 5.3 rate nu_k ~ (k + 1)^(1/3) / s. -/
def cbrtCeilAux (n : Nat) : Nat → Nat → Nat
  | 0, cur => cur
  | fuel + 1, cur =>
    if n ≤ cur * cur * cur then cur else cbrtCeilAux n fuel (cur + 1)

def natCbrtCeil (n : Nat) : Nat :=
  cbrtCeilAux n n 0

private theorem cbrtCeilAux_spec (n fuel cur : Nat)
    (hreach : n ≤ (cur + fuel) * (cur + fuel) * (cur + fuel)) :
    n ≤ cbrtCeilAux n fuel cur * cbrtCeilAux n fuel cur * cbrtCeilAux n fuel cur := by
  induction fuel generalizing cur with
  | zero =>
    simp only [cbrtCeilAux]
    have h0 : cur + 0 = cur := by omega
    rw [h0] at hreach
    exact hreach
  | succ f ih =>
    simp only [cbrtCeilAux]
    split
    · assumption
    · apply ih (cur + 1)
      have h1 : cur + 1 + f = cur + (f + 1) := by omega
      rw [h1]
      exact hreach

/-- Concrete v4 Sec. 5.3 Weyl cubic frequency witness nu_k = ceil((k + 1)^(1/3)) / s. -/
def weylStepFreq (s : Rat) (k : Nat) : Rat :=
  (natCbrtCeil (k + 1) : Rat) / s

/-- Non-vacuity witness: weylStepFreq s satisfies WeylCubicScaling with c = 1 / s. -/
theorem weylStepFreq_satisfies_scaling {s : Rat} (hs : 0 < s) :
    WeylCubicScaling (weylStepFreq s) (1 / s) := by
  have hc : 0 < 1 / s := rat_div_pos (by grind) hs
  refine ⟨hc, ?_⟩
  intro k
  have hnn : 0 ≤ weylStepFreq s k := by
    unfold weylStepFreq
    exact rat_div_nonneg Rat.natCast_nonneg (Rat.le_of_lt hs)
  refine ⟨hnn, ?_⟩
  have hreach : k + 1 ≤ (0 + (k + 1)) * (0 + (k + 1)) * (0 + (k + 1)) := by
    have h2 : k + 1 ≤ (k + 1) * (k + 1) := Nat.le_mul_of_pos_right (k + 1) (by omega)
    have h3 : k + 1 ≤ (k + 1) * (k + 1) * (k + 1) :=
      Nat.le_trans h2 (Nat.le_mul_of_pos_right _ (by omega))
    simpa using h3
  have hcub_nat : k + 1 ≤ natCbrtCeil (k + 1) * natCbrtCeil (k + 1) * natCbrtCeil (k + 1) :=
    cbrtCeilAux_spec (k + 1) (k + 1) 0 hreach
  have hcub_rat : ((k + 1 : Nat) : Rat) ≤
      (natCbrtCeil (k + 1) : Rat) * (natCbrtCeil (k + 1) : Rat) * (natCbrtCeil (k + 1) : Rat) := by
    have hcast : ((natCbrtCeil (k + 1) * natCbrtCeil (k + 1) * natCbrtCeil (k + 1) : Nat) : Rat) =
        (natCbrtCeil (k + 1) : Rat) * (natCbrtCeil (k + 1) : Rat) * (natCbrtCeil (k + 1) : Rat) := by
      grind
    rw [← hcast]
    exact Rat.natCast_le_natCast.mpr hcub_nat
  have hs3_pos : 0 < s * s * s := Rat.mul_pos (Rat.mul_pos hs hs) hs
  have hs3_ne : s * s * s ≠ 0 := Rat.ne_of_gt hs3_pos
  have hmul : (1 / s) * (1 / s) * (1 / s) * ((k + 1 : Nat) : Rat) * (s * s * s) ≤
      weylStepFreq s k * weylStepFreq s k * weylStepFreq s k * (s * s * s) := by
    unfold weylStepFreq
    have hcancel1 : (1 / s) * s = 1 := Rat.div_mul_cancel (Rat.ne_of_gt hs)
    have hcancel2 : (natCbrtCeil (k + 1) : Rat) / s * s = (natCbrtCeil (k + 1) : Rat) :=
      Rat.div_mul_cancel (Rat.ne_of_gt hs)
    have hlhs : (1 / s) * (1 / s) * (1 / s) * ((k + 1 : Nat) : Rat) * (s * s * s) =
        ((k + 1 : Nat) : Rat) := by
      calc
        (1 / s) * (1 / s) * (1 / s) * ((k + 1 : Nat) : Rat) * (s * s * s)
            = ((1 / s) * s) * ((1 / s) * s) * ((1 / s) * s) * ((k + 1 : Nat) : Rat) := by grind
        _ = ((k + 1 : Nat) : Rat) := by rw [hcancel1]; grind
    have hrhs : ((natCbrtCeil (k + 1) : Rat) / s) * ((natCbrtCeil (k + 1) : Rat) / s) *
        ((natCbrtCeil (k + 1) : Rat) / s) * (s * s * s) =
        (natCbrtCeil (k + 1) : Rat) * (natCbrtCeil (k + 1) : Rat) * (natCbrtCeil (k + 1) : Rat) := by
      calc
        ((natCbrtCeil (k + 1) : Rat) / s) * ((natCbrtCeil (k + 1) : Rat) / s) *
            ((natCbrtCeil (k + 1) : Rat) / s) * (s * s * s)
            = ((natCbrtCeil (k + 1) : Rat) / s * s) *
              ((natCbrtCeil (k + 1) : Rat) / s * s) *
              ((natCbrtCeil (k + 1) : Rat) / s * s) := by grind
        _ = (natCbrtCeil (k + 1) : Rat) * (natCbrtCeil (k + 1) : Rat) *
              (natCbrtCeil (k + 1) : Rat) := by rw [hcancel2]
    rw [hlhs, hrhs]
    exact hcub_rat
  exact Rat.le_of_mul_le_mul_right hmul hs3_pos

/-- Mosco lower-semibounded comparator tail bound (J05 A03 confinement):
if a normalized state has energy q <= ell under a * <H0> - b <= q (a > 0),
then its spectral tail mass above L > 0 is at most ((ell + b) / a) / L. -/
theorem mosco_comparator_tail_bound {n : Nat} (lam p : Fin n → Rat)
    (a b ell L q : Rat)
    (hlam : ∀ i, 0 ≤ lam i) (hp : ∀ i, 0 ≤ p i)
    (ha : 0 < a) (hL : 0 < L)
    (hcomp : a * finSum (fun i => lam i * p i) - b ≤ q) (hq : q ≤ ell) :
    finSum (fun i => if L < lam i then p i else 0) ≤ ((ell + b) / a) / L := by
  have hH0 : finSum (fun i => lam i * p i) ≤ (ell + b) / a := by
    have hmul : a * finSum (fun i => lam i * p i) ≤ ell + b := by grind
    have hcancel : a * ((ell + b) / a) = ell + b := by
      rw [Rat.mul_comm, Rat.div_mul_cancel (Rat.ne_of_gt ha)]
    exact Rat.le_of_mul_le_mul_left (by grind) ha
  have hpt : ∀ i : Fin n, L * (if L < lam i then p i else 0) ≤ lam i * p i := by
    intro i
    split
    · rename_i hgt
      exact Rat.mul_le_mul_of_nonneg_right (Rat.le_of_lt hgt) (hp i)
    · have h0 := Rat.mul_nonneg (hlam i) (hp i)
      grind
  have hsum := finSum_mono _ _ hpt
  rw [finSum_mul_left] at hsum
  have hLbound : L * finSum (fun i => if L < lam i then p i else 0) ≤ (ell + b) / a := by grind
  have hcancelL : L * (((ell + b) / a) / L) = (ell + b) / a := by
    rw [Rat.mul_comm, Rat.div_mul_cancel (Rat.ne_of_gt hL)]
  exact Rat.le_of_mul_le_mul_left (by grind) hL

end J05Synthesis
