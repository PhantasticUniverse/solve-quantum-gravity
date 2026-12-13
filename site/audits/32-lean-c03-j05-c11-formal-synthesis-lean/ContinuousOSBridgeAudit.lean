-- SPDX-License-Identifier: MIT
import Init.Data.Rat.Lemmas
import Init.Grind.Ordered.Rat

/-! Core Lean 4.36.0 formalization for Campaign 001 Claim C11 / Task T08 / Q01:
1. Abstract Reflection-Positive Euclidean Time-Translation System (OSSystem)
   over an arbitrary additive time monoid (covering both continuous rational
   time Q_{>=0} with halving and discrete slab time N): OS Cauchy-Schwarz,
   OS null-space invariance and quotient descent, halving positivity, and the
   iterated dyadic Cauchy-Schwarz contraction engine proving contractivity from
   bounded orbits, polynomial slab growth of arbitrary degree d, and spectral
   semiboundedness from exponential growth.
2. Constructive-QFT Continuous-Time Foil (cauchyQFTSystem): exact finitely
   supported spacetime-insertion algebra over N x Q_{>=0} with Hankel/Cauchy
   reflection kernel K((k1, x1), (k2, x2)) = delta_{k1,k2} / (1 + x1 + x2).
   Reflection positivity is proved from scratch via an exact algebraic
   Schur-complement Cholesky induction. The system is continuous-time
   reflection positive, positive-contractive, and satisfies strict polynomial
   thin-slab decay 1/(1 + 2t), yet fails both closed-cut trace-class
   summability (A01) and compact resolvent (A03) at every Euclidean time t >= 0.
3. Discrete Exponential Mass-Gap Foil (massGapQFTSystem): strict mass-gap
   contraction (1/4)^n with accumulating massive spectrum lambda_k in [1/3, 1/2),
   likewise failing closed-cut trace finiteness and compact resolvent at every n.
-/

namespace ContinuousOS

-- ============================================================================
-- Common Rational Helpers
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

private theorem rat_le_abs (q : Rat) : q ≤ ratAbs q := by
  unfold ratAbs; split <;> grind

private theorem rat_abs_mul (a b : Rat) : ratAbs (a * b) = ratAbs a * ratAbs b := by
  unfold ratAbs
  by_cases ha : 0 ≤ a
  · by_cases hb : 0 ≤ b
    · have hab := Rat.mul_nonneg ha hb
      simp [ha, hb, hab]
    · have hnb : 0 ≤ -b := by grind
      have hnab := Rat.mul_nonneg ha hnb
      by_cases hab : 0 ≤ a * b
      · have h0 : a * b = 0 := by grind
        simp [ha, hb, hab]; grind
      · simp [ha, hb, hab]; grind
  · have hna : 0 ≤ -a := by grind
    by_cases hb : 0 ≤ b
    · have hnab := Rat.mul_nonneg hna hb
      by_cases hab : 0 ≤ a * b
      · have h0 : a * b = 0 := by grind
        simp [ha, hb, hab]; grind
      · simp [ha, hb, hab]; grind
    · have hnb : 0 ≤ -b := by grind
      have hpos := Rat.mul_nonneg hna hnb
      have hab : 0 ≤ a * b := by grind
      simp [ha, hb, hab]; grind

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
  · intro h; rw [← h, Rat.div_mul_cancel hb]
  · intro h; rw [h, Rat.mul_div_cancel hb]

private theorem rat_lt_nat (q : Rat) : ∃ N : Nat, q < (N : Rat) := by
  refine ⟨q.floor.toNat + 1, ?_⟩
  rw [← Rat.intCast_natCast, ← Rat.floor_lt_iff]
  omega

private theorem rat_pow_nonneg {q : Rat} (hq : 0 ≤ q) (k : Nat) : 0 ≤ q ^ k := by
  induction k with
  | zero => simp [Rat.pow_zero]; grind
  | succ k ih => rw [Rat.pow_succ]; exact Rat.mul_nonneg ih hq

private theorem rat_pow_pos {q : Rat} (hq : 0 < q) (k : Nat) : 0 < q ^ k := by
  induction k with
  | zero => simp [Rat.pow_zero]; grind
  | succ k ih => rw [Rat.pow_succ]; exact Rat.mul_pos ih hq

private theorem rat_pow_add (q : Rat) (a b : Nat) : q ^ (a + b) = q ^ a * q ^ b := by
  induction b with
  | zero => simp [Rat.pow_zero]
  | succ b ih =>
    have hadd : a + (b + 1) = (a + b) + 1 := by omega
    rw [hadd, Rat.pow_succ, Rat.pow_succ, ih]
    grind

private theorem rat_pow_mul (q : Rat) (a b : Nat) : q ^ (a * b) = (q ^ a) ^ b := by
  induction b with
  | zero => simp [Rat.pow_zero]
  | succ b ih =>
    have hmul : a * (b + 1) = a * b + a := by grind
    rw [hmul, rat_pow_add, Rat.pow_succ, ih]

private theorem rat_pow_mono_base {a b : Rat} (ha : 0 ≤ a) (hab : a ≤ b) (k : Nat) :
    a ^ k ≤ b ^ k := by
  induction k with
  | zero => simp [Rat.pow_zero]
  | succ k ih =>
    rw [Rat.pow_succ, Rat.pow_succ]
    have h1 := Rat.mul_le_mul_of_nonneg_right ih ha
    have h2 := Rat.mul_le_mul_of_nonneg_left hab (rat_pow_nonneg (Rat.le_trans ha hab) k)
    exact Rat.le_trans h1 h2

private theorem rat_pow_mono_exp {a : Rat} (ha : 1 ≤ a) {m n : Nat} (hmn : m ≤ n) :
    a ^ m ≤ a ^ n := by
  have hd : n = m + (n - m) := by omega
  rw [hd, rat_pow_add]
  have hge1 : 1 ≤ a ^ (n - m) := by
    have h1 := rat_pow_mono_base (by grind : (0 : Rat) ≤ 1) ha (n - m)
    have hone : (1 : Rat) ^ (n - m) = 1 := by
      induction (n - m) with
      | zero => simp [Rat.pow_zero]
      | succ k ih => rw [Rat.pow_succ, ih]; grind
    grind
  have hnn := rat_pow_nonneg (by grind : 0 ≤ a) m
  have hm := Rat.mul_le_mul_of_nonneg_left hge1 hnn
  grind

private theorem rat_mul_pow (a b : Rat) (k : Nat) : (a * b) ^ k = a ^ k * b ^ k := by
  induction k with
  | zero => simp [Rat.pow_zero]
  | succ k ih => rw [Rat.pow_succ, Rat.pow_succ, Rat.pow_succ, ih]; grind

private theorem rat_div_pow (a b : Rat) (k : Nat) (hb : b ≠ 0) :
    (a / b) ^ k = a ^ k / b ^ k := by
  have hbk : b ^ k ≠ 0 := by
    induction k with
    | zero => simp [Rat.pow_zero]
    | succ k ih =>
      rw [Rat.pow_succ]
      intro hz
      rcases Rat.mul_eq_zero.mp hz with h1 | h2
      · exact ih h1
      · exact hb h2
  symm
  rw [rat_div_eq_iff hbk, ← rat_mul_pow, Rat.div_mul_cancel hb]

private theorem bernoulli_ineq {d : Rat} (hd : 0 ≤ d) (n : Nat) :
    1 + (n : Rat) * d ≤ (1 + d) ^ n := by
  induction n with
  | zero => simp [Rat.pow_zero]; grind
  | succ n ih =>
    rw [Rat.pow_succ]
    have hmul := Rat.mul_le_mul_of_nonneg_right ih (by grind : 0 ≤ 1 + d)
    have hnd : 0 ≤ (n : Rat) * (d * d) :=
      Rat.mul_nonneg Rat.natCast_nonneg (rat_sq_nonneg d)
    have hcast : ((n + 1 : Nat) : Rat) = (n : Rat) + 1 := by grind
    rw [hcast]
    grind

private theorem nat_le_two_pow (k : Nat) : k ≤ 2 ^ k := by
  induction k with
  | zero => omega
  | succ k ih =>
    have h1 : 1 ≤ 2 ^ k := Nat.pow_pos (by omega : 0 < 2)
    have h2 : 2 ^ (k + 1) = 2 ^ k + 2 ^ k := by omega
    omega

/-- Partial sum over indices 0 .. N - 1. -/
def sumNat (f : Nat → Rat) : Nat → Rat
  | 0 => 0
  | n + 1 => sumNat f n + f n

private theorem sumNat_const (c : Rat) (N : Nat) : sumNat (fun _ => c) N = (N : Rat) * c := by
  induction N with
  | zero => simp [sumNat]
  | succ n ih => simp only [sumNat, ih]; grind

private theorem sumNat_mono (f g : Nat → Rat) (hfg : ∀ k, f k ≤ g k) (N : Nat) :
    sumNat f N ≤ sumNat g N := by
  induction N with
  | zero => exact Rat.le_refl
  | succ n ih =>
    simp only [sumNat]
    have hn := hfg n
    grind

-- ============================================================================
-- Part I: Abstract Reflection-Positive OS Time-Translation System
-- ============================================================================

/-- Abstract Reflection-Positive Euclidean Time-Translation System over an
arbitrary additive time monoid Tau and rational vector space V. -/
structure OSSystem where
  Tau : Type
  tzero : Tau
  tadd : Tau → Tau → Tau
  tzero_add : ∀ t, tadd tzero t = t
  tadd_zero : ∀ t, tadd t tzero = t
  tadd_assoc : ∀ r s t, tadd (tadd r s) t = tadd r (tadd s t)
  V : Type
  vzero : V
  vadd : V → V → V
  vneg : V → V
  vsmul : Rat → V → V
  vadd_comm : ∀ u v, vadd u v = vadd v u
  vadd_assoc : ∀ u v w, vadd (vadd u v) w = vadd u (vadd v w)
  vzero_add : ∀ v, vadd vzero v = v
  vadd_neg : ∀ v, vadd v (vneg v) = vzero
  vsmul_one : ∀ v, vsmul 1 v = v
  vsmul_zero : ∀ v, vsmul 0 v = vzero
  vsmul_add : ∀ c u v, vsmul c (vadd u v) = vadd (vsmul c u) (vsmul c v)
  vadd_smul : ∀ c d v, vsmul (c + d) v = vadd (vsmul c v) (vsmul d v)
  vsmul_assoc : ∀ c d v, vsmul (c * d) v = vsmul c (vsmul d v)
  osForm : V → V → Rat
  os_symm : ∀ u v, osForm u v = osForm v u
  os_add_left : ∀ u v w, osForm (vadd u v) w = osForm u w + osForm v w
  os_smul_left : ∀ c u v, osForm (vsmul c u) v = c * osForm u v
  os_rp : ∀ f, 0 ≤ osForm f f
  T : Tau → V → V
  T_zero : ∀ f, T tzero f = f
  T_comp : ∀ s t f, T s (T t f) = T (tadd s t) f
  T_add : ∀ t u v, T t (vadd u v) = vadd (T t u) (T t v)
  T_smul : ∀ t c v, T t (vsmul c v) = vsmul c (T t v)
  T_symm : ∀ t u v, osForm (T t u) v = osForm u (T t v)

def osNormSq (S : OSSystem) (f : S.V) : Rat :=
  S.osForm f f

/-- Dyadic time doubling pow2Time S k t = 2^k * t. -/
def pow2Time (S : OSSystem) : Nat → S.Tau → S.Tau
  | 0, t => t
  | k + 1, t => S.tadd (pow2Time S k t) (pow2Time S k t)

def OSEquiv (S : OSSystem) (f g : S.V) : Prop :=
  osNormSq S (S.vadd f (S.vneg g)) = 0

private theorem os_add_right (S : OSSystem) (u v w : S.V) :
    S.osForm u (S.vadd v w) = S.osForm u v + S.osForm u w := by
  rw [S.os_symm, S.os_add_left, S.os_symm u v, S.os_symm u w]

private theorem os_smul_right (S : OSSystem) (c : Rat) (u v : S.V) :
    S.osForm u (S.vsmul c v) = c * S.osForm u v := by
  rw [S.os_symm, S.os_smul_left, S.os_symm]

private theorem os_vneg_eq (S : OSSystem) (v : S.V) :
    S.vneg v = S.vsmul (-1) v := by
  have h0 : S.vadd v (S.vsmul (-1) v) = S.vzero := by
    calc
      S.vadd v (S.vsmul (-1) v) = S.vadd (S.vsmul 1 v) (S.vsmul (-1) v) := by rw [S.vsmul_one]
      _ = S.vsmul (1 + (-1)) v := (S.vadd_smul 1 (-1) v).symm
      _ = S.vsmul 0 v := by
        have h : (1 : Rat) + (-1) = 0 := by grind
        rw [h]
      _ = S.vzero := S.vsmul_zero v
  have hvadd_zero : ∀ x : S.V, S.vadd x S.vzero = x := fun x => by rw [S.vadd_comm, S.vzero_add]
  have hvneg_add : S.vadd (S.vneg v) v = S.vzero := by rw [S.vadd_comm, S.vadd_neg]
  calc
    S.vneg v = S.vadd (S.vneg v) S.vzero := (hvadd_zero _).symm
    _ = S.vadd (S.vneg v) (S.vadd v (S.vsmul (-1) v)) := by rw [h0]
    _ = S.vadd (S.vadd (S.vneg v) v) (S.vsmul (-1) v) := (S.vadd_assoc _ _ _).symm
    _ = S.vadd S.vzero (S.vsmul (-1) v) := by rw [hvneg_add]
    _ = S.vsmul (-1) v := S.vzero_add _

private theorem os_neg_left (S : OSSystem) (u v : S.V) :
    S.osForm (S.vneg u) v = -S.osForm u v := by
  rw [os_vneg_eq, S.os_smul_left]; grind

private theorem os_neg_right (S : OSSystem) (u v : S.V) :
    S.osForm u (S.vneg v) = -S.osForm u v := by
  rw [S.os_symm, os_neg_left, S.os_symm]

private theorem os_zero_left (S : OSSystem) (v : S.V) : S.osForm S.vzero v = 0 := by
  have h := S.os_smul_left 0 S.vzero v
  rw [S.vsmul_zero] at h
  grind

/-- OS Cauchy-Schwarz inequality for any reflection-positive bilinear form. -/
theorem os_cauchy_schwarz (S : OSSystem) (u v : S.V) :
    S.osForm u v * S.osForm u v ≤ osNormSq S u * osNormSq S v := by
  have hquad : ∀ r q : Rat, 0 ≤ r * r * osNormSq S u + 2 * r * q * S.osForm u v + q * q * osNormSq S v := by
    intro r q
    have hrp := S.os_rp (S.vadd (S.vsmul r u) (S.vsmul q v))
    rw [S.os_add_left, os_add_right, os_add_right,
      S.os_smul_left, os_smul_right, S.os_smul_left, os_smul_right,
      S.os_smul_left, os_smul_right, S.os_smul_left, os_smul_right,
      S.os_symm v u] at hrp
    unfold osNormSq
    grind
  have hu := S.os_rp u
  have hv := S.os_rp v
  unfold osNormSq at *
  by_cases hup : 0 < S.osForm u u
  · have test := hquad (-(S.osForm u v)) (S.osForm u u)
    apply Classical.byContradiction
    intro hnot
    have hbad := Rat.mul_pos hup (show 0 < S.osForm u v * S.osForm u v - S.osForm u u * S.osForm v v by grind)
    grind
  · have hu0 : S.osForm u u = 0 := by grind
    have test := hquad (-(S.osForm v v + 1)) (S.osForm u v)
    rw [hu0] at test
    have hsq := rat_sq_nonneg (S.osForm u v)
    have hprod := Rat.mul_nonneg hv hsq
    grind

/-- OS null vectors are orthogonal to every vector. -/
theorem os_null_orthogonal (S : OSSystem) {u : S.V} (hu : osNormSq S u = 0) (v : S.V) :
    S.osForm u v = 0 := by
  have hcs := os_cauchy_schwarz S u v
  rw [hu] at hcs
  have hsq := rat_sq_nonneg (S.osForm u v)
  have h0 : S.osForm u v * S.osForm u v = 0 := by grind
  rcases Rat.mul_eq_zero.mp h0 with h | h <;> exact h

/-- Single dyadic OS Cauchy-Schwarz step: ||T_t f||^4 <= ||f||^2 * ||T_{2t} f||^2. -/
theorem os_contraction_step (S : OSSystem) (t : S.Tau) (f : S.V) :
    osNormSq S (S.T t f) * osNormSq S (S.T t f) ≤
      osNormSq S f * osNormSq S (S.T (S.tadd t t) f) := by
  have hsym : osNormSq S (S.T t f) = S.osForm f (S.T (S.tadd t t) f) := by
    unfold osNormSq
    rw [S.T_symm, S.T_comp]
  rw [hsym]
  exact os_cauchy_schwarz S f (S.T (S.tadd t t) f)

/-- Time-translation semigroup preserves the OS null subspace (enabling quotient descent). -/
theorem os_semigroup_preserves_null (S : OSSystem) {f : S.V} (hf : osNormSq S f = 0) (t : S.Tau) :
    osNormSq S (S.T t f) = 0 := by
  have hstep := os_contraction_step S t f
  rw [hf] at hstep
  have hsq := rat_sq_nonneg (osNormSq S (S.T t f))
  have h0 : osNormSq S (S.T t f) * osNormSq S (S.T t f) = 0 := by grind
  rcases Rat.mul_eq_zero.mp h0 with h | h <;> exact h

/-- Quotient descent: OS-equivalent preparations remain OS-equivalent under every T_t. -/
theorem os_semigroup_respects_quotient (S : OSSystem) {f g : S.V} (heq : OSEquiv S f g) (t : S.Tau) :
    OSEquiv S (S.T t f) (S.T t g) := by
  unfold OSEquiv at *
  have hlin : S.vadd (S.T t f) (S.vneg (S.T t g)) = S.T t (S.vadd f (S.vneg g)) := by
    rw [S.T_add, os_vneg_eq, os_vneg_eq, S.T_smul]
  rw [hlin]
  exact os_semigroup_preserves_null S heq t

/-- Iterated dyadic OS Cauchy-Schwarz inequality:
(||T_t f||^2)^(2^k) <= (||f||^2)^(2^k - 1) * ||T_{2^k t} f||^2. -/
theorem os_dyadic_cauchy_schwarz (S : OSSystem) (t : S.Tau) (f : S.V) (k : Nat) :
    (osNormSq S (S.T t f)) ^ (2 ^ k) ≤
      (osNormSq S f) ^ (2 ^ k - 1) * osNormSq S (S.T (pow2Time S k t) f) := by
  induction k with
  | zero =>
    simp [pow2Time, Rat.pow_zero, Rat.pow_succ]
  | succ k ih =>
    have hpow_split : 2 ^ (k + 1) = 2 ^ k + 2 ^ k := by omega
    have hnn_lhs : 0 ≤ (osNormSq S (S.T t f)) ^ (2 ^ k) := rat_pow_nonneg (S.os_rp _) _
    have hsq := Rat.mul_le_mul_of_nonneg_left ih hnn_lhs
    have hnn_rhs : 0 ≤ (osNormSq S f) ^ (2 ^ k - 1) * osNormSq S (S.T (pow2Time S k t) f) :=
      Rat.mul_nonneg (rat_pow_nonneg (S.os_rp _) _) (S.os_rp _)
    have hsq2 := Rat.mul_le_mul_of_nonneg_right ih hnn_rhs
    have hcomb : (osNormSq S (S.T t f)) ^ (2 ^ (k + 1)) ≤
        ((osNormSq S f) ^ (2 ^ k - 1) * (osNormSq S f) ^ (2 ^ k - 1)) *
        (osNormSq S (S.T (pow2Time S k t) f) * osNormSq S (S.T (pow2Time S k t) f)) := by
      rw [hpow_split, rat_pow_add]
      have htr := Rat.le_trans hsq hsq2
      grind
    have hstep := os_contraction_step S (pow2Time S k t) f
    have hfac_nn : 0 ≤ (osNormSq S f) ^ (2 ^ k - 1) * (osNormSq S f) ^ (2 ^ k - 1) :=
      Rat.mul_nonneg (rat_pow_nonneg (S.os_rp _) _) (rat_pow_nonneg (S.os_rp _) _)
    have hsub := Rat.mul_le_mul_of_nonneg_left hstep hfac_nn
    have htr := Rat.le_trans hcomb hsub
    have hexp : 2 ^ (k + 1) - 1 = (2 ^ k - 1) + (2 ^ k - 1) + 1 := by
      have hpos : 1 ≤ 2 ^ k := Nat.pow_pos (by omega : 0 < 2)
      omega
    have hpow_f : ((osNormSq S f) ^ (2 ^ k - 1) * (osNormSq S f) ^ (2 ^ k - 1)) * osNormSq S f =
        (osNormSq S f) ^ (2 ^ (k + 1) - 1) := by
      rw [hexp, rat_pow_add, rat_pow_add, Rat.pow_succ, Rat.pow_zero]
      grind
    change _ ≤ _ * osNormSq S (S.T (S.tadd (pow2Time S k t) (pow2Time S k t)) f)
    grind

/-- OS Semigroup Contractivity under uniformly bounded dyadic orbit. -/
theorem os_contraction_of_bounded_orbit (S : OSSystem) (t : S.Tau) (f : S.V)
    (M : Rat) (hbound : ∀ k : Nat, osNormSq S (S.T (pow2Time S k t) f) ≤ M) :
    osNormSq S (S.T t f) ≤ osNormSq S f := by
  by_cases hf0 : osNormSq S f = 0
  · rw [os_semigroup_preserves_null S hf0 t, hf0]; exact Rat.le_refl
  · have hfnn : 0 ≤ osNormSq S f := S.os_rp f
    have hfpos : 0 < osNormSq S f := by grind
    apply Classical.byContradiction
    intro hnot
    have hgt : osNormSq S f < osNormSq S (S.T t f) := by grind
    let r : Rat := osNormSq S (S.T t f) / osNormSq S f
    have hr_gt1 : 1 < r := by
      apply Rat.lt_of_mul_lt_mul_right (c := osNormSq S f) _ (Rat.le_of_lt hfpos)
      rw [Rat.one_mul, Rat.div_mul_cancel hf0]
      exact hgt
    let delta : Rat := r - 1
    have hdelta : 0 < delta := by grind
    have hupper : ∀ k : Nat, r ^ (2 ^ k) ≤ M / osNormSq S f := by
      intro k
      have hdy := os_dyadic_cauchy_schwarz S t f k
      have hbk := hbound k
      have hfn := rat_pow_nonneg (S.os_rp f) (2 ^ k - 1)
      have h1 := Rat.le_trans hdy (Rat.mul_le_mul_of_nonneg_left hbk hfn)
      have hfk_pos : 0 < (osNormSq S f) ^ (2 ^ k) := rat_pow_pos hfpos _
      have hfk_ne : (osNormSq S f) ^ (2 ^ k) ≠ 0 := Rat.ne_of_gt hfk_pos
      have hlhs : r ^ (2 ^ k) * (osNormSq S f) ^ (2 ^ k) = (osNormSq S (S.T t f)) ^ (2 ^ k) := by
        rw [← rat_mul_pow, Rat.div_mul_cancel hf0]
      have hpow_step : (osNormSq S f) ^ (2 ^ k - 1) * osNormSq S f = (osNormSq S f) ^ (2 ^ k) := by
        have hpos : 1 ≤ 2 ^ k := Nat.pow_pos (by omega : 0 < 2)
        have hsplit : 2 ^ k = (2 ^ k - 1) + 1 := by omega
        have h1' : (osNormSq S f) ^ (2 ^ k) = (osNormSq S f) ^ ((2 ^ k - 1) + 1) := by rw [← hsplit]
        rw [h1', Rat.pow_succ]
      have hrhs : (M / osNormSq S f) * (osNormSq S f) ^ (2 ^ k) =
          (osNormSq S f) ^ (2 ^ k - 1) * M := by
        calc
          (M / osNormSq S f) * (osNormSq S f) ^ (2 ^ k)
              = (M / osNormSq S f) * ((osNormSq S f) ^ (2 ^ k - 1) * osNormSq S f) := by
                rw [hpow_step]
          _ = (osNormSq S f) ^ (2 ^ k - 1) * ((M / osNormSq S f) * osNormSq S f) := by grind
          _ = (osNormSq S f) ^ (2 ^ k - 1) * M := by rw [Rat.div_mul_cancel hf0]
      apply Rat.le_of_mul_le_mul_right _ hfk_pos
      rw [hlhs, hrhs]
      exact h1
    obtain ⟨K, hK⟩ := rat_lt_nat ((M / osNormSq S f) / delta + 1)
    have hbern := bernoulli_ineq (Rat.le_of_lt hdelta) (2 ^ K)
    have hr_eq : 1 + delta = r := by grind
    rw [hr_eq] at hbern
    have hle2 : (K : Rat) ≤ ((2 ^ K : Nat) : Rat) := Rat.natCast_le_natCast.mpr (nat_le_two_pow K)
    have hmul_k := Rat.mul_le_mul_of_nonneg_right hle2 (Rat.le_of_lt hdelta)
    have hmul_K : ((M / osNormSq S f) / delta + 1) * delta < (K : Rat) * delta :=
      (Rat.mul_lt_mul_right hdelta).mpr hK
    have hcancel : ((M / osNormSq S f) / delta) * delta = M / osNormSq S f :=
      Rat.div_mul_cancel (Rat.ne_of_gt hdelta)
    have hstep1 : M / osNormSq S f < (K : Rat) * delta := by
      have h1 : ((M / osNormSq S f) / delta + 1) * delta = M / osNormSq S f + delta := by
        rw [Rat.add_mul, hcancel, Rat.one_mul]
      grind
    have hup := hupper K
    grind

/-- OS Semigroup Contractivity under arbitrary polynomial slab growth
||T_{2^k t} f||^2 <= C * (1 + 2^k * s)^d (core engine of continuous OS reconstruction). -/
theorem os_contraction_of_poly_growth (S : OSSystem) (t : S.Tau) (f : S.V)
    (C s : Rat) (d : Nat) (hC : 0 ≤ C) (hs : 0 ≤ s)
    (hbound : ∀ k : Nat, osNormSq S (S.T (pow2Time S k t) f) ≤ C * (1 + ((2 ^ k : Nat) : Rat) * s) ^ d) :
    osNormSq S (S.T t f) ≤ osNormSq S f := by
  by_cases hf0 : osNormSq S f = 0
  · rw [os_semigroup_preserves_null S hf0 t, hf0]; exact Rat.le_refl
  · have hfnn : 0 ≤ osNormSq S f := S.os_rp f
    have hfpos : 0 < osNormSq S f := by grind
    apply Classical.byContradiction
    intro hnot
    have hgt : osNormSq S f < osNormSq S (S.T t f) := by grind
    let r : Rat := osNormSq S (S.T t f) / osNormSq S f
    have hr_gt1 : 1 < r := by
      apply Rat.lt_of_mul_lt_mul_right (c := osNormSq S f) _ (Rat.le_of_lt hfpos)
      rw [Rat.one_mul, Rat.div_mul_cancel hf0]
      exact hgt
    let delta : Rat := r - 1
    have hdelta : 0 < delta := by grind
    have hr_eq : 1 + delta = r := by grind
    let Kcoef : Rat := (C / osNormSq S f) * (1 + s) ^ d
    have hKnn : 0 ≤ Kcoef :=
      Rat.mul_nonneg (rat_div_nonneg hC (Rat.le_of_lt hfpos)) (rat_pow_nonneg (by grind) d)
    have hupper : ∀ k : Nat, r ^ (2 ^ k) ≤ Kcoef * (((2 ^ k : Nat) : Rat) ^ d) := by
      intro k
      have hdy := os_dyadic_cauchy_schwarz S t f k
      have hbk := hbound k
      have hfn := rat_pow_nonneg (S.os_rp f) (2 ^ k - 1)
      have h1 := Rat.le_trans hdy (Rat.mul_le_mul_of_nonneg_left hbk hfn)
      have hfk_pos : 0 < (osNormSq S f) ^ (2 ^ k) := rat_pow_pos hfpos _
      have hlhs : r ^ (2 ^ k) * (osNormSq S f) ^ (2 ^ k) = (osNormSq S (S.T t f)) ^ (2 ^ k) := by
        rw [← rat_mul_pow, Rat.div_mul_cancel hf0]
      have hpow_step : (osNormSq S f) ^ (2 ^ k - 1) * osNormSq S f = (osNormSq S f) ^ (2 ^ k) := by
        have hpos : 1 ≤ 2 ^ k := Nat.pow_pos (by omega : 0 < 2)
        have hsplit : 2 ^ k = (2 ^ k - 1) + 1 := by omega
        have h1' : (osNormSq S f) ^ (2 ^ k) = (osNormSq S f) ^ ((2 ^ k - 1) + 1) := by rw [← hsplit]
        rw [h1', Rat.pow_succ]
      have h2k_ge1 : (1 : Rat) ≤ ((2 ^ k : Nat) : Rat) :=
        Rat.natCast_le_natCast.mpr (Nat.pow_pos (by omega : 0 < 2))
      have hbase_le : 1 + ((2 ^ k : Nat) : Rat) * s ≤ (1 + s) * ((2 ^ k : Nat) : Rat) := by grind
      have hpow_le : (1 + ((2 ^ k : Nat) : Rat) * s) ^ d ≤ ((1 + s) * ((2 ^ k : Nat) : Rat)) ^ d :=
        rat_pow_mono_base (by have : 0 ≤ ((2 ^ k : Nat) : Rat) * s := Rat.mul_nonneg Rat.natCast_nonneg hs; grind) hbase_le d
      rw [rat_mul_pow] at hpow_le
      have hC_step : C * (1 + ((2 ^ k : Nat) : Rat) * s) ^ d ≤
          C * ((1 + s) ^ d * ((2 ^ k : Nat) : Rat) ^ d) :=
        Rat.mul_le_mul_of_nonneg_left hpow_le hC
      have h2 := Rat.le_trans h1 (Rat.mul_le_mul_of_nonneg_left hC_step hfn)
      have hrhs : (Kcoef * ((2 ^ k : Nat) : Rat) ^ d) * (osNormSq S f) ^ (2 ^ k) =
          (osNormSq S f) ^ (2 ^ k - 1) * (C * ((1 + s) ^ d * ((2 ^ k : Nat) : Rat) ^ d)) := by
        dsimp [Kcoef]
        calc
          ((C / osNormSq S f) * (1 + s) ^ d * ((2 ^ k : Nat) : Rat) ^ d) * (osNormSq S f) ^ (2 ^ k)
              = ((C / osNormSq S f) * (1 + s) ^ d * ((2 ^ k : Nat) : Rat) ^ d) *
                ((osNormSq S f) ^ (2 ^ k - 1) * osNormSq S f) := by rw [hpow_step]
          _ = (osNormSq S f) ^ (2 ^ k - 1) *
              (((C / osNormSq S f) * osNormSq S f) * ((1 + s) ^ d * ((2 ^ k : Nat) : Rat) ^ d)) := by grind
          _ = (osNormSq S f) ^ (2 ^ k - 1) * (C * ((1 + s) ^ d * ((2 ^ k : Nat) : Rat) ^ d)) := by
              rw [Rat.div_mul_cancel hf0]
      apply Rat.le_of_mul_le_mul_right _ hfk_pos
      rw [hlhs, hrhs]
      exact h2
    -- Compare r^(2^k) >= (q * delta)^(d+1) against Kcoef * (2*(d+1)*q)^d
    let coeff : Rat := Kcoef * (2 * ((d + 1 : Nat) : Rat)) ^ d
    have hdelta_pow_pos : 0 < delta ^ (d + 1) := rat_pow_pos hdelta (d + 1)
    obtain ⟨Q0, hQ0⟩ := rat_lt_nat (coeff / (delta ^ (d + 1)) + 1)
    let Q : Nat := max Q0 1
    have hQpos : 1 ≤ Q := Nat.le_max_right Q0 1
    have hQge : (Q0 : Rat) ≤ (Q : Rat) := Rat.natCast_le_natCast.mpr (Nat.le_max_left Q0 1)
    have hQgt : coeff / (delta ^ (d + 1)) + 1 < (Q : Rat) := by grind
    let k : Nat := (d + 1) * Q
    have h2k_ge : (d + 1) * Q ≤ 2 ^ k := nat_le_two_pow k
    let q : Nat := (2 ^ k) / (d + 1)
    have hd1_pos : 0 < d + 1 := by omega
    have hq_ge_Q : Q ≤ q := by
      have hdiv : ((d + 1) * Q) / (d + 1) ≤ (2 ^ k) / (d + 1) := Nat.div_le_div_right h2k_ge
      rw [Nat.mul_div_cancel_left Q hd1_pos] at hdiv
      exact hdiv
    have hq_pos : 1 ≤ q := Nat.le_trans hQpos hq_ge_Q
    have hmul_le : (d + 1) * q ≤ 2 ^ k := Nat.mul_div_le (2 ^ k) (d + 1)
    have h2k_lt : 2 ^ k < (d + 1) * (q + 1) := by
      have hrem : (d + 1) * q + 2 ^ k % (d + 1) = 2 ^ k := Nat.div_add_mod (2 ^ k) (d + 1)
      have hmod : 2 ^ k % (d + 1) < d + 1 := Nat.mod_lt (2 ^ k) hd1_pos
      have hstep : (d + 1) * (q + 1) = (d + 1) * q + (d + 1) := by grind
      omega
    have h2k_le_2 : 2 ^ k ≤ 2 * (d + 1) * q := by
      have h1 : q + 1 ≤ 2 * q := by omega
      have h2 : (d + 1) * (q + 1) ≤ (d + 1) * (2 * q) := Nat.mul_le_mul_left (d + 1) h1
      have h3 : (d + 1) * (2 * q) = 2 * (d + 1) * q := by grind
      omega
    -- Lower bound: r^(2^k) >= ((r^q))^(d+1) >= (q * delta)^(d+1)
    have hr_low1 : r ^ ((d + 1) * q) ≤ r ^ (2 ^ k) := rat_pow_mono_exp (Rat.le_of_lt hr_gt1) hmul_le
    have hq_mul_comm : (d + 1) * q = q * (d + 1) := Nat.mul_comm (d + 1) q
    rw [hq_mul_comm, rat_pow_mul] at hr_low1
    have hbern_q : (q : Rat) * delta ≤ r ^ q := by
      have hb := bernoulli_ineq (Rat.le_of_lt hdelta) q
      rw [hr_eq] at hb
      grind
    have hr_low2 : ((q : Rat) * delta) ^ (d + 1) ≤ (r ^ q) ^ (d + 1) :=
      rat_pow_mono_base (Rat.mul_nonneg Rat.natCast_nonneg (Rat.le_of_lt hdelta)) hbern_q (d + 1)
    have hr_low : (q : Rat) ^ (d + 1) * delta ^ (d + 1) ≤ r ^ (2 ^ k) := by
      rw [rat_mul_pow] at hr_low2
      exact Rat.le_trans hr_low2 hr_low1
    -- Upper bound: r^(2^k) <= Kcoef * (2^k)^d <= coeff * q^d
    have h2k_rat : ((2 ^ k : Nat) : Rat) ≤ (2 * ((d + 1 : Nat) : Rat)) * (q : Rat) := by
      have h1 : ((2 ^ k : Nat) : Rat) ≤ ((2 * (d + 1) * q : Nat) : Rat) :=
        Rat.natCast_le_natCast.mpr h2k_le_2
      have hcast : ((2 * (d + 1) * q : Nat) : Rat) = (2 * ((d + 1 : Nat) : Rat)) * (q : Rat) := by
        grind
      rw [hcast] at h1
      exact h1
    have h2k_pow : ((2 ^ k : Nat) : Rat) ^ d ≤ (2 * ((d + 1 : Nat) : Rat)) ^ d * (q : Rat) ^ d := by
      have hp := rat_pow_mono_base Rat.natCast_nonneg h2k_rat d
      rw [rat_mul_pow] at hp
      exact hp
    have hr_up : r ^ (2 ^ k) ≤ coeff * (q : Rat) ^ d := by
      have hu := hupper k
      have hmul := Rat.mul_le_mul_of_nonneg_left h2k_pow hKnn
      dsimp [coeff]
      grind
    have hq_rat_ge : (Q : Rat) ≤ (q : Rat) := Rat.natCast_le_natCast.mpr hq_ge_Q
    have hq_rat_gt : coeff / (delta ^ (d + 1)) + 1 < (q : Rat) := by grind
    have hmul_strict : (coeff / (delta ^ (d + 1)) + 1) * delta ^ (d + 1) < (q : Rat) * delta ^ (d + 1) :=
      (Rat.mul_lt_mul_right hdelta_pow_pos).mpr hq_rat_gt
    have hcancel : (coeff / (delta ^ (d + 1))) * delta ^ (d + 1) = coeff :=
      Rat.div_mul_cancel (Rat.ne_of_gt hdelta_pow_pos)
    have hcoeff_lt : coeff < (q : Rat) * delta ^ (d + 1) := by
      have h1 : (coeff / (delta ^ (d + 1)) + 1) * delta ^ (d + 1) = coeff + delta ^ (d + 1) := by
        rw [Rat.add_mul, hcancel, Rat.one_mul]
      grind
    have hqd_pos : 0 < (q : Rat) ^ d := rat_pow_pos (Rat.natCast_lt_natCast.mpr (by omega : 0 < q)) d
    have hfinal_lt : coeff * (q : Rat) ^ d < ((q : Rat) * delta ^ (d + 1)) * (q : Rat) ^ d :=
      (Rat.mul_lt_mul_right hqd_pos).mpr hcoeff_lt
    have hq_pow_succ : ((q : Rat) * delta ^ (d + 1)) * (q : Rat) ^ d =
        (q : Rat) ^ (d + 1) * delta ^ (d + 1) := by
      rw [Rat.pow_succ]; grind
    rw [hq_pow_succ] at hfinal_lt
    grind

/-- OS Hamiltonian spectral semiboundedness from exponential growth:
if ||T_{2^k t} f||^2 <= C * M^(2^k) (M > 0), then ||T_t f||^2 <= M * ||f||^2. -/
theorem os_semibounded_of_exp_growth (S : OSSystem) (t : S.Tau) (f : S.V)
    (C M : Rat) (hM : 0 < M)
    (hbound : ∀ k : Nat, osNormSq S (S.T (pow2Time S k t) f) ≤ C * M ^ (2 ^ k)) :
    osNormSq S (S.T t f) ≤ M * osNormSq S f := by
  by_cases hf0 : osNormSq S f = 0
  · rw [os_semigroup_preserves_null S hf0 t, hf0]; grind
  · have hfnn : 0 ≤ osNormSq S f := S.os_rp f
    have hfpos : 0 < osNormSq S f := by grind
    apply Classical.byContradiction
    intro hnot
    have hgt : M * osNormSq S f < osNormSq S (S.T t f) := by grind
    have hMf_pos : 0 < M * osNormSq S f := Rat.mul_pos hM hfpos
    have hMf_ne : M * osNormSq S f ≠ 0 := Rat.ne_of_gt hMf_pos
    let r : Rat := osNormSq S (S.T t f) / (M * osNormSq S f)
    have hr_gt1 : 1 < r := by
      apply Rat.lt_of_mul_lt_mul_right (c := M * osNormSq S f) _ (Rat.le_of_lt hMf_pos)
      rw [Rat.one_mul, Rat.div_mul_cancel hMf_ne]
      exact hgt
    let delta : Rat := r - 1
    have hdelta : 0 < delta := by grind
    have hupper : ∀ k : Nat, r ^ (2 ^ k) ≤ C / osNormSq S f := by
      intro k
      have hdy := os_dyadic_cauchy_schwarz S t f k
      have hbk := hbound k
      have hfn := rat_pow_nonneg (S.os_rp f) (2 ^ k - 1)
      have h1 := Rat.le_trans hdy (Rat.mul_le_mul_of_nonneg_left hbk hfn)
      have hMfk_pos : 0 < (M * osNormSq S f) ^ (2 ^ k) := rat_pow_pos hMf_pos _
      have hlhs : r ^ (2 ^ k) * (M * osNormSq S f) ^ (2 ^ k) = (osNormSq S (S.T t f)) ^ (2 ^ k) := by
        rw [← rat_mul_pow, Rat.div_mul_cancel hMf_ne]
      have hpow_step : (osNormSq S f) ^ (2 ^ k - 1) * osNormSq S f = (osNormSq S f) ^ (2 ^ k) := by
        have hpos : 1 ≤ 2 ^ k := Nat.pow_pos (by omega : 0 < 2)
        have hsplit : 2 ^ k = (2 ^ k - 1) + 1 := by omega
        have h1' : (osNormSq S f) ^ (2 ^ k) = (osNormSq S f) ^ ((2 ^ k - 1) + 1) := by rw [← hsplit]
        rw [h1', Rat.pow_succ]
      have hrhs : (C / osNormSq S f) * (M * osNormSq S f) ^ (2 ^ k) =
          (osNormSq S f) ^ (2 ^ k - 1) * (C * M ^ (2 ^ k)) := by
        rw [rat_mul_pow]
        calc
          (C / osNormSq S f) * (M ^ (2 ^ k) * (osNormSq S f) ^ (2 ^ k))
              = (C / osNormSq S f) * (M ^ (2 ^ k) * ((osNormSq S f) ^ (2 ^ k - 1) * osNormSq S f)) := by
                rw [hpow_step]
          _ = (osNormSq S f) ^ (2 ^ k - 1) * (((C / osNormSq S f) * osNormSq S f) * M ^ (2 ^ k)) := by grind
          _ = (osNormSq S f) ^ (2 ^ k - 1) * (C * M ^ (2 ^ k)) := by rw [Rat.div_mul_cancel hf0]
      apply Rat.le_of_mul_le_mul_right _ hMfk_pos
      rw [hlhs, hrhs]
      exact h1
    obtain ⟨K, hK⟩ := rat_lt_nat ((C / osNormSq S f) / delta + 1)
    have hbern := bernoulli_ineq (Rat.le_of_lt hdelta) (2 ^ K)
    have hr_eq : 1 + delta = r := by grind
    rw [hr_eq] at hbern
    have hle2 : (K : Rat) ≤ ((2 ^ K : Nat) : Rat) := Rat.natCast_le_natCast.mpr (nat_le_two_pow K)
    have hmul_k := Rat.mul_le_mul_of_nonneg_right hle2 (Rat.le_of_lt hdelta)
    have hmul_K : ((C / osNormSq S f) / delta + 1) * delta < (K : Rat) * delta :=
      (Rat.mul_lt_mul_right hdelta).mpr hK
    have hcancel : ((C / osNormSq S f) / delta) * delta = C / osNormSq S f :=
      Rat.div_mul_cancel (Rat.ne_of_gt hdelta)
    have hstep1 : C / osNormSq S f < (K : Rat) * delta := by
      have h1 : ((C / osNormSq S f) / delta + 1) * delta = C / osNormSq S f + delta := by
        rw [Rat.add_mul, hcancel, Rat.one_mul]
      grind
    have hup := hupper K
    grind

/-- Continuous-time halving positivity: whenever t = h + h in Tau, T_t is a
positive symmetric operator in the OS inner product. -/
theorem os_positive_of_halving (S : OSSystem) (t h : S.Tau) (hh : S.tadd h h = t) (f : S.V) :
    S.osForm f (S.T t f) = osNormSq S (S.T h f) ∧ 0 ≤ S.osForm f (S.T t f) := by
  have heq : S.osForm f (S.T t f) = osNormSq S (S.T h f) := by
    unfold osNormSq
    rw [← hh, ← S.T_comp, S.T_symm]
  exact ⟨heq, by rw [heq]; exact S.os_rp _⟩

-- ============================================================================
-- Trace-Class Closed-Cut & Compact-Resolvent Predicates
-- ============================================================================

def OrthonormalFamily (S : OSSystem) (e : Nat → S.V) : Prop :=
  ∀ i j : Nat, S.osForm (e i) (e j) = if i = j then 1 else 0

/-- Closed-cut trace finiteness (A01 / finite cylinder trace at Euclidean time t):
every orthonormal basis has uniformly bounded diagonal trace sum of T_t. -/
def TraceClassClosedCut (S : OSSystem) (t : S.Tau) : Prop :=
  ∀ e : Nat → S.V, OrthonormalFamily S e →
    ∃ B : Rat, ∀ N : Nat, sumNat (fun k => S.osForm (e k) (S.T t (e k))) N ≤ B

/-- Compact resolvent / compact transfer criterion at Euclidean time t (A03):
diagonal matrix elements <e_k, T_t e_k> along every orthonormal sequence
drop below every positive tolerance eps > 0. -/
def CompactResolventAt (S : OSSystem) (t : S.Tau) : Prop :=
  ∀ eps : Rat, 0 < eps → ∀ e : Nat → S.V, OrthonormalFamily S e →
    ∃ k : Nat, S.osForm (e k) (S.T t (e k)) < eps

/-- Structural hierarchy: for any positive time step T_t, closed-cut trace
finiteness implies compact resolvent. -/
theorem trace_class_implies_compact_resolvent (S : OSSystem) (t : S.Tau)
    (hpos : ∀ f : S.V, 0 ≤ S.osForm f (S.T t f))
    (htr : TraceClassClosedCut S t) :
    CompactResolventAt S t := by
  intro eps heps e hon
  obtain ⟨B, hB⟩ := htr e hon
  apply Classical.byContradiction
  intro hno
  have hge : ∀ k : Nat, eps ≤ S.osForm (e k) (S.T t (e k)) := by
    intro k
    apply Classical.byContradiction
    intro hlt
    exact hno ⟨k, by grind⟩
  obtain ⟨N, hN⟩ := rat_lt_nat (B / eps + 1)
  have hlow : (N : Rat) * eps ≤ sumNat (fun k => S.osForm (e k) (S.T t (e k))) N := by
    rw [← sumNat_const eps N]
    exact sumNat_mono (fun _ => eps) (fun k => S.osForm (e k) (S.T t (e k))) hge N
  have hmul : (B / eps + 1) * eps < (N : Rat) * eps := (Rat.mul_lt_mul_right heps).mpr hN
  have hcancel : (B / eps) * eps = B := Rat.div_mul_cancel (Rat.ne_of_gt heps)
  have h1 : (B / eps + 1) * eps = B + eps := by rw [Rat.add_mul, hcancel, Rat.one_mul]
  have hle := hB N
  have _ := hpos (e 0)
  grind

-- ============================================================================
-- Part II: Schur-Complement Reflection Positivity for Cauchy/Hankel Kernels
-- ============================================================================

/-- Bilinear Cauchy quadratic form sum_{i,j} c_i c_j / (a_i + a_j) on a finite list
of pairs (a_i, c_i). -/
def cauchyBilin (xs ys : List (Rat × Rat)) : Rat :=
  (xs.map fun p => (ys.map fun q => p.2 * q.2 / (p.1 + q.1)).sum).sum

private theorem list_sum_map_add {α : Type} (xs : List α) (f g : α → Rat) :
    (xs.map fun x => f x + g x).sum = (xs.map f).sum + (xs.map g).sum := by
  induction xs with
  | nil => simp; grind
  | cons x rest ih => simp only [List.map_cons, List.sum_cons, ih]; grind

private theorem list_sum_map_mul_left {α : Type} (xs : List α) (c : Rat) (f : α → Rat) :
    (xs.map fun x => c * f x).sum = c * (xs.map f).sum := by
  induction xs with
  | nil => simp
  | cons x rest ih => simp only [List.map_cons, List.sum_cons, ih]; grind

private theorem list_sum_map_mul_right {α : Type} (xs : List α) (c : Rat) (f : α → Rat) :
    (xs.map fun x => f x * c).sum = (xs.map f).sum * c := by
  induction xs with
  | nil => simp
  | cons x rest ih => simp only [List.map_cons, List.sum_cons, ih]; grind

private theorem cauchy_schur_identity (a0 c0 : Rat) (ha0 : 0 < a0)
    (rest : List (Rat × Rat)) (hrest : ∀ p ∈ rest, 0 < p.1) :
    let S := (rest.map fun p => (2 * a0) * p.2 / (a0 + p.1)).sum
    let scaled := rest.map fun p => (p.1, ((p.1 - a0) / (p.1 + a0)) * p.2)
    cauchyBilin ((a0, c0) :: rest) ((a0, c0) :: rest) =
      (1 / (2 * a0)) * ((c0 + S) * (c0 + S)) + cauchyBilin scaled scaled := by
  have h2a0_pos : 0 < 2 * a0 := by grind
  have h2a0_ne : 2 * a0 ≠ 0 := Rat.ne_of_gt h2a0_pos
  -- Expand LHS into (0,0) + 2*(0,rest) + (rest,rest)
  have hlhs_exp : cauchyBilin ((a0, c0) :: rest) ((a0, c0) :: rest) =
      c0 * c0 / (2 * a0) +
      2 * c0 * (rest.map fun p => p.2 / (a0 + p.1)).sum +
      cauchyBilin rest rest := by
    unfold cauchyBilin
    simp only [List.map_cons, List.sum_cons]
    have hrow0 : (rest.map fun q => c0 * q.2 / (a0 + q.1)).sum =
        c0 * (rest.map fun q => q.2 / (a0 + q.1)).sum := by
      rw [← list_sum_map_mul_left]
      congr 1
      apply List.map_congr_left
      intro q _
      rw [Rat.div_def, Rat.div_def]; grind
    have hcol0 : (rest.map fun p => p.2 * c0 / (p.1 + a0) +
        (rest.map fun q => p.2 * q.2 / (p.1 + q.1)).sum).sum =
        c0 * (rest.map fun p => p.2 / (a0 + p.1)).sum +
        (rest.map fun p => (rest.map fun q => p.2 * q.2 / (p.1 + q.1)).sum).sum := by
      rw [list_sum_map_add, ← list_sum_map_mul_left]
      congr 1
      congr 1
      apply List.map_congr_left
      intro p _
      have hcomm : p.1 + a0 = a0 + p.1 := by grind
      rw [hcomm, Rat.div_def, Rat.div_def]; grind
    have h2a : a0 + a0 = 2 * a0 := by grind
    rw [h2a, hrow0, hcol0]
    grind
  -- Express S = (2 * a0) * sum(p.2 / (a0 + p.1))
  let Rsum := (rest.map fun p => p.2 / (a0 + p.1)).sum
  have hS_eq : (rest.map fun p => (2 * a0) * p.2 / (a0 + p.1)).sum = (2 * a0) * Rsum := by
    dsimp [Rsum]
    rw [← list_sum_map_mul_left]
    congr 1
    apply List.map_congr_left
    intro p _
    rw [Rat.div_def, Rat.div_def]; grind
  -- Expand (1 / (2*a0)) * (c0 + S)^2
  have hsq_exp : (1 / (2 * a0)) * ((c0 + (2 * a0) * Rsum) * (c0 + (2 * a0) * Rsum)) =
      c0 * c0 / (2 * a0) + 2 * c0 * Rsum + (2 * a0) * (Rsum * Rsum) := by
    have hcancel : (1 / (2 * a0)) * (2 * a0) = 1 := Rat.div_mul_cancel h2a0_ne
    have h1 : (1 / (2 * a0)) * (c0 * c0) = c0 * c0 / (2 * a0) := by
      rw [Rat.div_def, Rat.div_def]; grind
    have h2 : (1 / (2 * a0)) * (2 * c0 * ((2 * a0) * Rsum)) = 2 * c0 * Rsum := by
      calc
        (1 / (2 * a0)) * (2 * c0 * ((2 * a0) * Rsum))
            = ((1 / (2 * a0)) * (2 * a0)) * (2 * c0 * Rsum) := by grind
        _ = 2 * c0 * Rsum := by rw [hcancel]; grind
    have h3 : (1 / (2 * a0)) * (((2 * a0) * Rsum) * ((2 * a0) * Rsum)) =
        (2 * a0) * (Rsum * Rsum) := by
      calc
        (1 / (2 * a0)) * (((2 * a0) * Rsum) * ((2 * a0) * Rsum))
            = ((1 / (2 * a0)) * (2 * a0)) * ((2 * a0) * (Rsum * Rsum)) := by grind
        _ = (2 * a0) * (Rsum * Rsum) := by rw [hcancel]; grind
    grind
  -- Pointwise Schur identity on rest x rest:
  -- c_i c_j / (a_i + a_j) = 2 a0 * (c_i / (a0 + a_i)) * (c_j / (a0 + a_j))
  --   + ((a_i - a0)/(a_i + a0)) * c_i * ((a_j - a0)/(a_j + a0)) * c_j / (a_i + a_j)
  have hpt : ∀ p ∈ rest, ∀ q ∈ rest,
      p.2 * q.2 / (p.1 + q.1) =
      (2 * a0) * (p.2 / (a0 + p.1)) * (q.2 / (a0 + q.1)) +
      ((((p.1 - a0) / (p.1 + a0)) * p.2) * (((q.1 - a0) / (q.1 + a0)) * q.2)) / (p.1 + q.1) := by
    intro p hp q hq
    have hp_pos : 0 < p.1 := hrest p hp
    have hq_pos : 0 < q.1 := hrest q hq
    have hpq_ne : p.1 + q.1 ≠ 0 := by grind
    have hpa_ne : p.1 + a0 ≠ 0 := by grind
    have hqa_ne : q.1 + a0 ≠ 0 := by grind
    have hap_ne : a0 + p.1 ≠ 0 := by grind
    have haq_ne : a0 + q.1 ≠ 0 := by grind
    have hden_ne : (p.1 + q.1) * (p.1 + a0) * (q.1 + a0) ≠ 0 := by
      intro hz
      rcases Rat.mul_eq_zero.mp hz with h1 | h2
      · rcases Rat.mul_eq_zero.mp h1 with h3 | h4
        · exact hpq_ne h3
        · exact hpa_ne h4
      · exact hqa_ne h2
    -- Multiply both sides by (p.1 + q.1) * (p.1 + a0) * (q.1 + a0)
    have hscale : p.2 * q.2 / (p.1 + q.1) * ((p.1 + q.1) * (p.1 + a0) * (q.1 + a0)) =
        ((2 * a0) * (p.2 / (a0 + p.1)) * (q.2 / (a0 + q.1)) +
        ((((p.1 - a0) / (p.1 + a0)) * p.2) * (((q.1 - a0) / (q.1 + a0)) * q.2)) / (p.1 + q.1)) *
        ((p.1 + q.1) * (p.1 + a0) * (q.1 + a0)) := by
      have hc1 : p.2 * q.2 / (p.1 + q.1) * (p.1 + q.1) = p.2 * q.2 := Rat.div_mul_cancel hpq_ne
      have hc2 : p.2 / (a0 + p.1) * (p.1 + a0) = p.2 := by
        have h : p.1 + a0 = a0 + p.1 := by grind
        rw [h, Rat.div_mul_cancel hap_ne]
      have hc3 : q.2 / (a0 + q.1) * (q.1 + a0) = q.2 := by
        have h : q.1 + a0 = a0 + q.1 := by grind
        rw [h, Rat.div_mul_cancel haq_ne]
      have hc4 : (p.1 - a0) / (p.1 + a0) * (p.1 + a0) = p.1 - a0 := Rat.div_mul_cancel hpa_ne
      have hc5 : (q.1 - a0) / (q.1 + a0) * (q.1 + a0) = q.1 - a0 := Rat.div_mul_cancel hqa_ne
      have hc6 : ((((p.1 - a0) / (p.1 + a0)) * p.2) * (((q.1 - a0) / (q.1 + a0)) * q.2)) /
          (p.1 + q.1) * (p.1 + q.1) =
          (((p.1 - a0) / (p.1 + a0)) * p.2) * (((q.1 - a0) / (q.1 + a0)) * q.2) :=
        Rat.div_mul_cancel hpq_ne
      have hl : p.2 * q.2 / (p.1 + q.1) * ((p.1 + q.1) * (p.1 + a0) * (q.1 + a0)) =
          p.2 * q.2 * (p.1 + a0) * (q.1 + a0) := by
        calc
          p.2 * q.2 / (p.1 + q.1) * ((p.1 + q.1) * (p.1 + a0) * (q.1 + a0))
              = (p.2 * q.2 / (p.1 + q.1) * (p.1 + q.1)) * (p.1 + a0) * (q.1 + a0) := by grind
          _ = p.2 * q.2 * (p.1 + a0) * (q.1 + a0) := by rw [hc1]
      have hr1 : (2 * a0) * (p.2 / (a0 + p.1)) * (q.2 / (a0 + q.1)) *
          ((p.1 + q.1) * (p.1 + a0) * (q.1 + a0)) =
          (2 * a0) * p.2 * q.2 * (p.1 + q.1) := by
        calc
          (2 * a0) * (p.2 / (a0 + p.1)) * (q.2 / (a0 + q.1)) *
              ((p.1 + q.1) * (p.1 + a0) * (q.1 + a0))
              = (2 * a0) * (p.2 / (a0 + p.1) * (p.1 + a0)) * (q.2 / (a0 + q.1) * (q.1 + a0)) *
                (p.1 + q.1) := by grind
          _ = (2 * a0) * p.2 * q.2 * (p.1 + q.1) := by rw [hc2, hc3]
      have hr2 : ((((p.1 - a0) / (p.1 + a0)) * p.2) * (((q.1 - a0) / (q.1 + a0)) * q.2)) /
          (p.1 + q.1) * ((p.1 + q.1) * (p.1 + a0) * (q.1 + a0)) =
          p.2 * q.2 * (p.1 - a0) * (q.1 - a0) := by
        calc
          ((((p.1 - a0) / (p.1 + a0)) * p.2) * (((q.1 - a0) / (q.1 + a0)) * q.2)) / (p.1 + q.1) *
              ((p.1 + q.1) * (p.1 + a0) * (q.1 + a0))
              = (((((p.1 - a0) / (p.1 + a0)) * p.2) * (((q.1 - a0) / (q.1 + a0)) * q.2)) /
                (p.1 + q.1) * (p.1 + q.1)) * (p.1 + a0) * (q.1 + a0) := by grind
          _ = (((p.1 - a0) / (p.1 + a0) * (p.1 + a0)) * p.2) *
              (((q.1 - a0) / (q.1 + a0) * (q.1 + a0)) * q.2) := by rw [hc6]; grind
          _ = p.2 * q.2 * (p.1 - a0) * (q.1 - a0) := by rw [hc4, hc5]; grind
      rw [hl, Rat.add_mul, hr1, hr2]
      grind
    have hdiff : (p.2 * q.2 / (p.1 + q.1) -
        ((2 * a0) * (p.2 / (a0 + p.1)) * (q.2 / (a0 + q.1)) +
        ((((p.1 - a0) / (p.1 + a0)) * p.2) * (((q.1 - a0) / (q.1 + a0)) * q.2)) / (p.1 + q.1))) *
        ((p.1 + q.1) * (p.1 + a0) * (q.1 + a0)) = 0 := by grind
    rcases Rat.mul_eq_zero.mp hdiff with h0 | h0
    · grind
    · exact False.elim (hden_ne h0)
  -- Sum hpt over rest x rest
  have hsum_rest : cauchyBilin rest rest =
      (2 * a0) * (Rsum * Rsum) +
      cauchyBilin (rest.map fun p => (p.1, ((p.1 - a0) / (p.1 + a0)) * p.2))
                  (rest.map fun p => (p.1, ((p.1 - a0) / (p.1 + a0)) * p.2)) := by
    have hrow : ∀ p ∈ rest,
        (rest.map fun q => p.2 * q.2 / (p.1 + q.1)).sum =
        (2 * a0) * (p.2 / (a0 + p.1)) * Rsum +
        (rest.map fun q =>
          ((((p.1 - a0) / (p.1 + a0)) * p.2) * (((q.1 - a0) / (q.1 + a0)) * q.2)) / (p.1 + q.1)).sum := by
      intro p hp
      have heq_list : rest.map (fun q => p.2 * q.2 / (p.1 + q.1)) =
          rest.map (fun q => (2 * a0) * (p.2 / (a0 + p.1)) * (q.2 / (a0 + q.1)) +
            ((((p.1 - a0) / (p.1 + a0)) * p.2) * (((q.1 - a0) / (q.1 + a0)) * q.2)) / (p.1 + q.1)) :=
        List.map_congr_left (fun q hq => hpt p hp q hq)
      rw [heq_list, list_sum_map_add, list_sum_map_mul_left]
    unfold cauchyBilin
    have heq_outer : rest.map (fun p => (rest.map fun q => p.2 * q.2 / (p.1 + q.1)).sum) =
        rest.map (fun p => (2 * a0) * (p.2 / (a0 + p.1)) * Rsum +
          (rest.map fun q =>
            ((((p.1 - a0) / (p.1 + a0)) * p.2) * (((q.1 - a0) / (q.1 + a0)) * q.2)) / (p.1 + q.1)).sum) :=
      List.map_congr_left hrow
    rw [heq_outer, list_sum_map_add]
    have hfirst : (rest.map fun p => (2 * a0) * (p.2 / (a0 + p.1)) * Rsum).sum =
        (2 * a0) * (Rsum * Rsum) := by
      rw [list_sum_map_mul_right, list_sum_map_mul_left]
      dsimp [Rsum]; grind
    have hsecond : (rest.map fun p => (rest.map fun q =>
          ((((p.1 - a0) / (p.1 + a0)) * p.2) * (((q.1 - a0) / (q.1 + a0)) * q.2)) / (p.1 + q.1)).sum).sum =
        ((rest.map fun p => (p.1, ((p.1 - a0) / (p.1 + a0)) * p.2)).map fun p =>
          ((rest.map fun q => (q.1, ((q.1 - a0) / (q.1 + a0)) * q.2)).map fun q =>
            p.2 * q.2 / (p.1 + q.1)).sum).sum := by
      simp only [List.map_map, Function.comp_def]
    rw [hfirst, hsecond]
  dsimp only
  rw [hlhs_exp, hS_eq, hsq_exp, hsum_rest]
  grind

/-- Exact rational reflection positivity of the Cauchy/Hankel kernel 1/(a_i + a_j)
for arbitrary finite lists of positive poles a_i > 0, proved by Schur-complement
length induction. -/
theorem cauchy_kernel_psd (xs : List (Rat × Rat)) (hpos : ∀ p ∈ xs, 0 < p.1) :
    0 ≤ cauchyBilin xs xs := by
  have hlen : ∀ n : Nat, ∀ ys : List (Rat × Rat), ys.length = n →
      (∀ p ∈ ys, 0 < p.1) → 0 ≤ cauchyBilin ys ys := by
    intro n
    induction n with
    | zero =>
      intro ys hys _
      cases ys with
      | nil => simp [cauchyBilin]
      | cons _ _ => simp at hys
    | succ n ih =>
      intro ys hys hp
      cases ys with
      | nil => simp at hys
      | cons p rest =>
        cases p with
        | mk a0 c0 =>
          have ha0 : 0 < a0 := hp (a0, c0) (by simp)
          have hrest : ∀ q ∈ rest, 0 < q.1 := fun q hq => hp q (by simp [hq])
          rw [cauchy_schur_identity a0 c0 ha0 rest hrest]
          have hterm1 : 0 ≤ (1 / (2 * a0)) *
              ((c0 + (rest.map fun q => 2 * a0 * q.2 / (a0 + q.1)).sum) *
               (c0 + (rest.map fun q => 2 * a0 * q.2 / (a0 + q.1)).sum)) :=
            Rat.mul_nonneg (rat_div_nonneg (by grind) (by grind)) (rat_sq_nonneg _)
          let scaled := rest.map fun q => (q.1, ((q.1 - a0) / (q.1 + a0)) * q.2)
          have hsc_len : scaled.length = n := by
            dsimp [scaled]
            simp only [List.length_map]
            simp only [List.length_cons] at hys
            omega
          have hsc_pos : ∀ q ∈ scaled, 0 < q.1 := by
            intro q hq
            dsimp [scaled] at hq
            obtain ⟨r, hr, rfl⟩ := List.mem_map.mp hq
            exact hrest r hr
          have hterm2 : 0 ≤ cauchyBilin scaled scaled := ih scaled hsc_len hsc_pos
          exact Rat.add_nonneg hterm1 hterm2
  exact hlen xs.length xs rfl hpos

-- ============================================================================
-- Generic Finitely Supported Vector Space over Any Decidable Index Type
-- ============================================================================

def linearEval {ι : Type} (g : ι → Rat) : List (ι × Rat) → Rat
  | [] => 0
  | (j, c) :: rest => c * g j + linearEval g rest

private theorem linearEval_append {ι : Type} (g : ι → Rat) (xs ys : List (ι × Rat)) :
    linearEval g (xs ++ ys) = linearEval g xs + linearEval g ys := by
  induction xs with
  | nil => simp [linearEval]; grind
  | cons p rest ih =>
    cases p with
    | mk j c => simp only [List.cons_append, linearEval, ih]; grind

private theorem linearEval_map_smul {ι : Type} (g : ι → Rat) (a : Rat) (xs : List (ι × Rat)) :
    linearEval g (xs.map fun p => (p.1, a * p.2)) = a * linearEval g xs := by
  induction xs with
  | nil => simp [linearEval]
  | cons p rest ih =>
    cases p with
    | mk j c => simp only [List.map_cons, linearEval, ih]; grind

private theorem linearEval_eq_zero_of_all_zero {ι : Type} (g : ι → Rat) (xs : List (ι × Rat))
    (h : ∀ p ∈ xs, g p.1 = 0) : linearEval g xs = 0 := by
  induction xs with
  | nil => rfl
  | cons p rest ih =>
    cases p with
    | mk j c =>
      have hj : g j = 0 := h (j, c) (by simp)
      have hrest : linearEval g rest = 0 := ih (fun q hq => h q (by simp [hq]))
      simp only [linearEval, hj, hrest]
      grind

private theorem list_sum_map_eq_zero {α : Type} (xs : List α) (f : α → Rat)
    (h : ∀ x ∈ xs, f x = 0) : (xs.map f).sum = 0 := by
  induction xs with
  | nil => rfl
  | cons x rest ih =>
    simp only [List.map_cons, List.sum_cons, h x (by simp), ih (fun y hy => h y (by simp [hy]))]
    grind

def bilinEval {ι : Type} (K : ι → ι → Rat) (xs ys : List (ι × Rat)) : Rat :=
  linearEval (fun i => linearEval (fun j => K i j) ys) xs

private theorem bilinEval_symm {ι : Type} (K : ι → ι → Rat) (hK : ∀ i j, K i j = K j i)
    (xs ys : List (ι × Rat)) : bilinEval K xs ys = bilinEval K ys xs := by
  unfold bilinEval
  induction xs with
  | nil =>
    change 0 = linearEval (fun i => 0) ys
    symm
    exact linearEval_eq_zero_of_all_zero _ ys (fun _ _ => rfl)
  | cons p rest ih =>
    cases p with
    | mk i c =>
      change c * linearEval (fun j => K i j) ys +
          linearEval (fun a => linearEval (fun j => K a j) ys) rest =
        linearEval (fun b => c * K b i + linearEval (fun j => K b j) rest) ys
      rw [ih]
      clear ih
      induction ys with
      | nil => simp only [linearEval]; grind
      | cons q ys ihys =>
        cases q with
        | mk j d =>
          simp only [linearEval]
          rw [hK j i]
          grind

section FinsuppCore

variable {ι : Type} [DecidableEq ι]

def lookupSum : List (ι × Rat) → ι → Rat
  | [], _ => 0
  | (j, c) :: rest, i => (if j = i then c else 0) + lookupSum rest i

private theorem lookupSum_append (xs ys : List (ι × Rat)) (i : ι) :
    lookupSum (xs ++ ys) i = lookupSum xs i + lookupSum ys i := by
  induction xs with
  | nil => simp [lookupSum]; grind
  | cons p rest ih =>
    cases p with
    | mk j c =>
      simp only [List.cons_append, lookupSum, ih]
      grind

private theorem lookupSum_map_smul (c : Rat) (xs : List (ι × Rat)) (i : ι) :
    lookupSum (xs.map fun p => (p.1, c * p.2)) i = c * lookupSum xs i := by
  induction xs with
  | nil => simp [lookupSum]
  | cons p rest ih =>
    cases p with
    | mk j d =>
      simp only [List.map_cons, lookupSum, ih]
      split <;> grind

def ListEquiv (xs ys : List (ι × Rat)) : Prop :=
  ∀ i : ι, lookupSum xs i = lookupSum ys i

def finsuppSetoid (ι : Type) [DecidableEq ι] : Setoid (List (ι × Rat)) where
  r := ListEquiv
  iseqv := ⟨fun _ _ => rfl, fun h i => (h i).symm, fun h1 h2 i => (h1 i).trans (h2 i)⟩

abbrev Finsupp (ι : Type) [DecidableEq ι] : Type := Quotient (finsuppSetoid ι)

private def dedupKeys : List ι → List ι
  | [] => []
  | x :: rest => if x ∈ dedupKeys rest then dedupKeys rest else x :: dedupKeys rest

private theorem mem_dedupKeys_iff (xs : List ι) (a : ι) :
    a ∈ dedupKeys xs ↔ a ∈ xs := by
  induction xs with
  | nil => simp [dedupKeys]
  | cons x rest ih =>
    simp only [dedupKeys]
    split
    · rename_i hmem
      rw [ih]
      constructor
      · intro ha; exact List.mem_cons_of_mem x ha
      · intro ha
        rcases List.mem_cons.mp ha with rfl | hr
        · exact ih.mp hmem
        · exact hr
    · simp only [List.mem_cons, ih]

private theorem nodup_dedupKeys (xs : List ι) : (dedupKeys xs).Nodup := by
  induction xs with
  | nil => simp [dedupKeys]
  | cons x rest ih =>
    simp only [dedupKeys]
    split
    · exact ih
    · rename_i hnot
      exact List.nodup_cons.mpr ⟨hnot, ih⟩

private theorem sum_indicator_nodup (supp : List ι) (hnodup : supp.Nodup) (j : ι) (hj : j ∈ supp)
    (c : Rat) (g : ι → Rat) :
    (supp.map fun i => (if j = i then c else 0) * g i).sum = c * g j := by
  induction supp with
  | nil => cases hj
  | cons x rest ih =>
    have ⟨hxnot, hrest_nd⟩ := List.nodup_cons.mp hnodup
    simp only [List.map_cons, List.sum_cons]
    by_cases hxj : j = x
    · subst hxj
      have hrest_zero : (rest.map fun i => (if j = i then c else 0) * g i).sum = 0 := by
        apply list_sum_map_eq_zero
        intro i hi
        have hne : j ≠ i := fun h => hxnot (h ▸ hi)
        simp only [hne, ↓reduceIte]; grind
      simp only [↓reduceIte, hrest_zero]
      grind
    · have hjrest : j ∈ rest := by
        rcases List.mem_cons.mp hj with h | h
        · exact False.elim (hxj h)
        · exact h
      have htail := ih hrest_nd hjrest
      simp only [hxj, ↓reduceIte, htail]
      grind

private theorem linearEval_eq_support_sum (g : ι → Rat) (xs : List (ι × Rat))
    (supp : List ι) (hnodup : supp.Nodup) (hcov : ∀ p ∈ xs, p.1 ∈ supp) :
    linearEval g xs = (supp.map fun i => lookupSum xs i * g i).sum := by
  induction xs with
  | nil =>
    simp only [linearEval, lookupSum]
    symm
    apply list_sum_map_eq_zero
    intro i _
    grind
  | cons p rest ih =>
    cases p with
    | mk j c =>
      have hj : j ∈ supp := hcov (j, c) (by simp)
      have hrest_cov : ∀ q ∈ rest, q.1 ∈ supp := fun q hq => hcov q (by simp [hq])
      simp only [linearEval, ih hrest_cov]
      have hsplit : (supp.map fun i => lookupSum ((j, c) :: rest) i * g i).sum =
          (supp.map fun i => (if j = i then c else 0) * g i).sum +
          (supp.map fun i => lookupSum rest i * g i).sum := by
        rw [← list_sum_map_add]
        congr 1
        apply List.map_congr_left
        intro i _
        simp only [lookupSum]
        grind
      rw [hsplit, sum_indicator_nodup supp hnodup j hj c g]

private theorem linearEval_respects_equiv (g : ι → Rat) {xs ys : List (ι × Rat)}
    (h : ListEquiv xs ys) : linearEval g xs = linearEval g ys := by
  let supp := dedupKeys (xs.map Prod.fst ++ ys.map Prod.fst)
  have hnd : supp.Nodup := nodup_dedupKeys _
  have hcx : ∀ p ∈ xs, p.1 ∈ supp := by
    intro p hp
    apply (mem_dedupKeys_iff _ _).mpr
    exact List.mem_append_left _ (List.mem_map_of_mem hp)
  have hcy : ∀ p ∈ ys, p.1 ∈ supp := by
    intro p hp
    apply (mem_dedupKeys_iff _ _).mpr
    exact List.mem_append_right _ (List.mem_map_of_mem hp)
  rw [linearEval_eq_support_sum g xs supp hnd hcx, linearEval_eq_support_sum g ys supp hnd hcy]
  congr 1
  apply List.map_congr_left
  intro i _
  rw [h i]

private theorem bilinEval_respects_equiv (K : ι → ι → Rat)
    {xs1 xs2 ys1 ys2 : List (ι × Rat)} (hx : ListEquiv xs1 xs2) (hy : ListEquiv ys1 ys2) :
    bilinEval K xs1 ys1 = bilinEval K xs2 ys2 := by
  unfold bilinEval
  have hinner : (fun i => linearEval (fun j => K i j) ys1) =
      (fun i => linearEval (fun j => K i j) ys2) := by
    funext i
    exact linearEval_respects_equiv (fun j => K i j) hy
  rw [hinner]
  exact linearEval_respects_equiv _ hx

def fsZero : Finsupp ι := Quotient.mk (finsuppSetoid ι) []

def fsAdd : Finsupp ι → Finsupp ι → Finsupp ι :=
  Quotient.lift₂ (fun xs ys => Quotient.mk (finsuppSetoid ι) (xs ++ ys)) (by
    intro x1 y1 x2 y2 hx hy
    apply Quotient.sound
    intro i
    rw [lookupSum_append, lookupSum_append, hx i, hy i])

def fsSmul (c : Rat) : Finsupp ι → Finsupp ι :=
  Quotient.lift (fun xs => Quotient.mk (finsuppSetoid ι) (xs.map fun p => (p.1, c * p.2))) (by
    intro x1 x2 hx
    apply Quotient.sound
    intro i
    rw [lookupSum_map_smul, lookupSum_map_smul, hx i])

def fsNeg : Finsupp ι → Finsupp ι := fsSmul (-1)

def fsBasis (i : ι) : Finsupp ι := Quotient.mk (finsuppSetoid ι) [(i, 1)]

def fsBilin (K : ι → ι → Rat) : Finsupp ι → Finsupp ι → Rat :=
  Quotient.lift₂ (bilinEval K) (fun _ _ _ _ hx hy => bilinEval_respects_equiv K hx hy)

private theorem fsAdd_comm (u v : Finsupp ι) : fsAdd u v = fsAdd v u := by
  refine Quotient.inductionOn₂ u v ?_
  intro xs ys
  apply Quotient.sound
  intro i
  rw [lookupSum_append, lookupSum_append]; grind

private theorem fsAdd_assoc (u v w : Finsupp ι) : fsAdd (fsAdd u v) w = fsAdd u (fsAdd v w) := by
  refine Quotient.inductionOn₃ u v w ?_
  intro xs ys zs
  apply Quotient.sound
  intro i
  rw [lookupSum_append, lookupSum_append, lookupSum_append, lookupSum_append]; grind

private theorem fsZero_add (v : Finsupp ι) : fsAdd fsZero v = v := by
  refine Quotient.inductionOn v ?_
  intro xs
  apply Quotient.sound
  intro i
  change lookupSum ([] ++ xs) i = lookupSum xs i
  rfl

private theorem fsAdd_neg (v : Finsupp ι) : fsAdd v (fsNeg v) = fsZero := by
  refine Quotient.inductionOn v ?_
  intro xs
  apply Quotient.sound
  intro i
  change lookupSum (xs ++ xs.map fun p => (p.1, -1 * p.2)) i = lookupSum [] i
  rw [lookupSum_append, lookupSum_map_smul]
  simp only [lookupSum]
  grind

private theorem fsSmul_one (v : Finsupp ι) : fsSmul 1 v = v := by
  refine Quotient.inductionOn v ?_
  intro xs
  apply Quotient.sound
  intro i
  rw [lookupSum_map_smul]; grind

private theorem fsSmul_zero (v : Finsupp ι) : fsSmul 0 v = fsZero := by
  refine Quotient.inductionOn v ?_
  intro xs
  apply Quotient.sound
  intro i
  rw [lookupSum_map_smul]; simp [lookupSum]

private theorem fsSmul_add (c : Rat) (u v : Finsupp ι) :
    fsSmul c (fsAdd u v) = fsAdd (fsSmul c u) (fsSmul c v) := by
  refine Quotient.inductionOn₂ u v ?_
  intro xs ys
  apply Quotient.sound
  intro i
  rw [lookupSum_map_smul, lookupSum_append, lookupSum_append, lookupSum_map_smul, lookupSum_map_smul]
  grind

private theorem fsAdd_smul (c d : Rat) (v : Finsupp ι) :
    fsSmul (c + d) v = fsAdd (fsSmul c v) (fsSmul d v) := by
  refine Quotient.inductionOn v ?_
  intro xs
  apply Quotient.sound
  intro i
  rw [lookupSum_map_smul, lookupSum_append, lookupSum_map_smul, lookupSum_map_smul]
  grind

private theorem fsSmul_assoc (c d : Rat) (v : Finsupp ι) :
    fsSmul (c * d) v = fsSmul c (fsSmul d v) := by
  refine Quotient.inductionOn v ?_
  intro xs
  apply Quotient.sound
  intro i
  rw [lookupSum_map_smul, lookupSum_map_smul, lookupSum_map_smul]
  grind

private theorem fsBilin_symm (K : ι → ι → Rat) (hK : ∀ i j, K i j = K j i) (u v : Finsupp ι) :
    fsBilin K u v = fsBilin K v u := by
  refine Quotient.inductionOn₂ u v ?_
  intro xs ys
  exact bilinEval_symm K hK xs ys

private theorem fsBilin_add_left (K : ι → ι → Rat) (u v w : Finsupp ι) :
    fsBilin K (fsAdd u v) w = fsBilin K u w + fsBilin K v w := by
  refine Quotient.inductionOn₃ u v w ?_
  intro xs ys zs
  exact linearEval_append _ xs ys

private theorem fsBilin_smul_left (K : ι → ι → Rat) (c : Rat) (u v : Finsupp ι) :
    fsBilin K (fsSmul c u) v = c * fsBilin K u v := by
  refine Quotient.inductionOn₂ u v ?_
  intro xs ys
  exact linearEval_map_smul _ c xs

end FinsuppCore

-- ============================================================================
-- Part III: Continuous-Time Constructive-QFT Foil (C11 / T08 / Q01)
-- ============================================================================

/-- Nonnegative rational Euclidean time parameter. -/
structure NonnegRat where
  val : Rat
  nonneg : 0 ≤ val
deriving DecidableEq

private theorem nonnegRat_ext {a b : NonnegRat} (h : a.val = b.val) : a = b := by
  cases a; cases b; cases h; rfl

def nnZero : NonnegRat := ⟨0, Rat.le_refl⟩

def nnAdd (a b : NonnegRat) : NonnegRat := ⟨a.val + b.val, Rat.add_nonneg a.nonneg b.nonneg⟩

def nnHalf (a : NonnegRat) : NonnegRat := ⟨a.val / 2, rat_div_nonneg a.nonneg (by grind)⟩

/-- Spacetime insertion index: infinite spatial sector k in Nat x Euclidean time t >= 0. -/
structure SpaceTimePt where
  sector : Nat
  time : NonnegRat
deriving DecidableEq

/-- Continuous-time Hankel/Cauchy OS reflection kernel across infinitely many
independent spatial sectors. -/
def cauchySTKernel (p q : SpaceTimePt) : Rat :=
  if p.sector = q.sector then 1 / (1 + p.time.val + q.time.val) else 0

private theorem cauchySTKernel_symm (p q : SpaceTimePt) :
    cauchySTKernel p q = cauchySTKernel q p := by
  unfold cauchySTKernel
  split
  · rename_i h
    have h' : q.sector = p.sector := h.symm
    split
    · have hadd : 1 + p.time.val + q.time.val = 1 + q.time.val + p.time.val := by grind
      rw [hadd]
    · rename_i hno; exact False.elim (hno h')
  · rename_i h
    split
    · rename_i hq; exact False.elim (h hq.symm)
    · rfl

private theorem cauchyST_sector_split (k0 : Nat) (xs : List (SpaceTimePt × Rat)) :
    let same := xs.filter (fun p => p.1.sector == k0)
    let other := xs.filter (fun p => p.1.sector != k0)
    bilinEval cauchySTKernel xs xs =
      bilinEval cauchySTKernel same same + bilinEval cauchySTKernel other other := by
  have hlin_split : ∀ g : SpaceTimePt → Rat, ∀ ys : List (SpaceTimePt × Rat),
      linearEval g ys =
        linearEval g (ys.filter (fun p => p.1.sector == k0)) +
        linearEval g (ys.filter (fun p => p.1.sector != k0)) := by
    intro g ys
    induction ys with
    | nil => simp only [List.filter_nil, linearEval]; grind
    | cons p rest ih =>
      cases p with
      | mk pt c =>
        by_cases hk : pt.sector = k0
        · have heq : (pt.sector == k0) = true := beq_iff_eq.mpr hk
          have hne : (pt.sector != k0) = false := by simp [bne, heq]
          simp only [List.filter_cons, heq, hne, ↓reduceIte, Bool.false_eq_true]
          simp only [linearEval]
          rw [ih]
          grind
        · have heq : (pt.sector == k0) = false := beq_false_of_ne hk
          have hne : (pt.sector != k0) = true := by simp [bne, heq]
          simp only [List.filter_cons, heq, hne, ↓reduceIte, Bool.false_eq_true]
          simp only [linearEval]
          rw [ih]
          grind
  let same := xs.filter (fun p => p.1.sector == k0)
  let other := xs.filter (fun p => p.1.sector != k0)
  have hcross1 : bilinEval cauchySTKernel same other = 0 := by
    unfold bilinEval
    apply linearEval_eq_zero_of_all_zero
    intro p hp
    have hp_eq : p.1.sector = k0 := beq_iff_eq.mp (List.mem_filter.mp hp).2
    apply linearEval_eq_zero_of_all_zero
    intro q hq
    have hq_ne : q.1.sector ≠ k0 := by
      have hb := (List.mem_filter.mp hq).2
      intro heq
      have htrue : (q.1.sector == k0) = true := beq_iff_eq.mpr heq
      simp [bne, htrue] at hb
    unfold cauchySTKernel
    have hne : p.1.sector ≠ q.1.sector := by rw [hp_eq]; exact fun h => hq_ne h.symm
    simp only [hne, ↓reduceIte]
  have hcross2 : bilinEval cauchySTKernel other same = 0 := by
    rw [bilinEval_symm cauchySTKernel cauchySTKernel_symm, hcross1]
  unfold bilinEval at *
  have hinner : (fun i => linearEval (fun j => cauchySTKernel i j) xs) =
      (fun i => linearEval (fun j => cauchySTKernel i j) same +
        linearEval (fun j => cauchySTKernel i j) other) := by
    funext i
    exact hlin_split (fun j => cauchySTKernel i j) xs
  have hlin_add : ∀ (g1 g2 : SpaceTimePt → Rat) (ys : List (SpaceTimePt × Rat)),
      linearEval (fun i => g1 i + g2 i) ys = linearEval g1 ys + linearEval g2 ys := by
    intro g1 g2 ys
    induction ys with
    | nil => simp only [linearEval]; grind
    | cons p rest ih => cases p; simp only [linearEval, ih]; grind
  rw [hinner, hlin_add, hlin_split _ xs, hlin_split _ xs]
  dsimp only [same, other] at hcross1 hcross2
  grind

private theorem cauchyST_same_sector_eq (k0 : Nat) (ys : List (SpaceTimePt × Rat))
    (hsame : ∀ p ∈ ys, p.1.sector = k0) :
    bilinEval cauchySTKernel ys ys =
      cauchyBilin (ys.map fun p => (p.1.time.val + 1 / 2, p.2))
                  (ys.map fun p => (p.1.time.val + 1 / 2, p.2)) := by
  have haux : ∀ xs zs : List (SpaceTimePt × Rat),
      (∀ p ∈ xs, p.1.sector = k0) → (∀ q ∈ zs, q.1.sector = k0) →
      bilinEval cauchySTKernel xs zs =
        cauchyBilin (xs.map fun p => (p.1.time.val + 1 / 2, p.2))
                    (zs.map fun p => (p.1.time.val + 1 / 2, p.2)) := by
    intro xs zs hxs hzs
    unfold bilinEval cauchyBilin
    induction xs with
    | nil => simp [linearEval]
    | cons p rest ih =>
      cases p with
      | mk pt c =>
        have hpt : pt.sector = k0 := hxs (pt, c) (by simp)
        simp only [linearEval, List.map_cons, List.sum_cons,
          ih (fun r hr => hxs r (by simp [hr]))]
        congr 1
        clear ih hxs
        induction zs with
        | nil => simp [linearEval]
        | cons q restz ihz =>
          cases q with
          | mk qt d =>
            have hqt : qt.sector = k0 := hzs (qt, d) (by simp)
            simp only [linearEval, List.map_cons, List.sum_cons]
            rw [Rat.mul_add, ihz (fun r hr => hzs r (by simp [hr]))]
            congr 1
            unfold cauchySTKernel
            have hsec : pt.sector = qt.sector := hpt.trans hqt.symm
            have hden : 1 + pt.time.val + qt.time.val = (pt.time.val + 1 / 2) + (qt.time.val + 1 / 2) := by
              grind
            simp only [hsec, ↓reduceIte, hden]
            rw [Rat.div_def, Rat.div_def]
            grind
  exact haux ys ys hsame hsame

/-- Exact reflection positivity of the multi-sector continuous-time Cauchy kernel. -/
theorem cauchyST_psd (xs : List (SpaceTimePt × Rat)) :
    0 ≤ bilinEval cauchySTKernel xs xs := by
  have hstrong : ∀ n : Nat, ∀ ys : List (SpaceTimePt × Rat), ys.length ≤ n →
      0 ≤ bilinEval cauchySTKernel ys ys := by
    intro n
    induction n with
    | zero =>
      intro ys hys
      cases ys with
      | nil => simp [bilinEval, linearEval]
      | cons _ _ => simp at hys
    | succ n ih =>
      intro ys hys
      cases ys with
      | nil => simp [bilinEval, linearEval]
      | cons p rest =>
        cases p with
        | mk pt0 c0 =>
          rw [cauchyST_sector_split pt0.sector ((pt0, c0) :: rest)]
          let same := ((pt0, c0) :: rest).filter (fun q => q.1.sector == pt0.sector)
          let other := ((pt0, c0) :: rest).filter (fun q => q.1.sector != pt0.sector)
          have hsame_mem : ∀ q ∈ same, q.1.sector = pt0.sector := by
            intro q hq
            exact beq_iff_eq.mp (List.mem_filter.mp hq).2
          have hsame_nn : 0 ≤ bilinEval cauchySTKernel same same := by
            rw [cauchyST_same_sector_eq pt0.sector same hsame_mem]
            apply cauchy_kernel_psd
            intro r hr
            obtain ⟨q, _, rfl⟩ := List.mem_map.mp hr
            have hnn := q.1.time.nonneg
            grind
          have hother_eq : other = rest.filter (fun q => q.1.sector != pt0.sector) := by
            dsimp [other]
            simp only [List.filter_cons, bne_self_eq_false, Bool.false_eq_true, ↓reduceIte]
          have hother_len : other.length ≤ n := by
            rw [hother_eq]
            have hf := List.length_filter_le (fun q : SpaceTimePt × Rat => q.1.sector != pt0.sector) rest
            simp only [List.length_cons] at hys
            omega
          have hother_nn : 0 ≤ bilinEval cauchySTKernel other other := ih other hother_len
          exact Rat.add_nonneg hsame_nn hother_nn
  exact hstrong xs.length xs (Nat.le_refl _)

private def shiftList (t : NonnegRat) (xs : List (SpaceTimePt × Rat)) : List (SpaceTimePt × Rat) :=
  xs.map fun p => (⟨p.1.sector, nnAdd t p.1.time⟩, p.2)

private theorem shift_inj (t : NonnegRat) {p q : SpaceTimePt}
    (h : SpaceTimePt.mk p.sector (nnAdd t p.time) = SpaceTimePt.mk q.sector (nnAdd t q.time)) :
    p = q := by
  cases p with
  | mk sp tp =>
    cases q with
    | mk sq tq =>
      simp only [SpaceTimePt.mk.injEq] at h
      have hs : sp = sq := h.1
      have htv : t.val + tp.val = t.val + tq.val := congrArg NonnegRat.val h.2
      have ht : tp = tq := nonnegRat_ext (by grind)
      rw [hs, ht]

private theorem lookupSum_shift_respects (t : NonnegRat) {xs ys : List (SpaceTimePt × Rat)}
    (h : ListEquiv xs ys) : ListEquiv (shiftList t xs) (shiftList t ys) := by
  intro i
  have haux : ∀ zs : List (SpaceTimePt × Rat),
      lookupSum (shiftList t zs) i =
        linearEval (fun p => if SpaceTimePt.mk p.sector (nnAdd t p.time) = i then 1 else 0) zs := by
    intro zs
    induction zs with
    | nil => rfl
    | cons q rest ih =>
      cases q with
      | mk pt c =>
        simp only [shiftList] at ih
        simp only [shiftList, List.map_cons, lookupSum, linearEval]
        rw [ih]
        split <;> grind
  rw [haux xs, haux ys]
  exact linearEval_respects_equiv _ h

def fsShift (t : NonnegRat) : Finsupp SpaceTimePt → Finsupp SpaceTimePt :=
  Quotient.lift (fun xs => Quotient.mk (finsuppSetoid SpaceTimePt) (shiftList t xs)) (by
    intro xs ys h
    apply Quotient.sound
    exact lookupSum_shift_respects t h)

/-- Concrete continuous-time constructive-QFT reflection-positive OS system over
N x Q_{>=0} with Hankel/Cauchy kernel 1/(1 + x + y). -/
def cauchyQFTSystem : OSSystem where
  Tau := NonnegRat
  tzero := nnZero
  tadd := nnAdd
  tzero_add := by intro t; apply nonnegRat_ext; simp only [nnAdd, nnZero]; grind
  tadd_zero := by intro t; apply nonnegRat_ext; simp only [nnAdd, nnZero]; grind
  tadd_assoc := by intro r s t; apply nonnegRat_ext; simp only [nnAdd]; grind
  V := Finsupp SpaceTimePt
  vzero := fsZero
  vadd := fsAdd
  vneg := fsNeg
  vsmul := fsSmul
  vadd_comm := fsAdd_comm
  vadd_assoc := fsAdd_assoc
  vzero_add := fsZero_add
  vadd_neg := fsAdd_neg
  vsmul_one := fsSmul_one
  vsmul_zero := fsSmul_zero
  vsmul_add := fsSmul_add
  vadd_smul := fsAdd_smul
  vsmul_assoc := fsSmul_assoc
  osForm := fsBilin cauchySTKernel
  os_symm := fsBilin_symm cauchySTKernel cauchySTKernel_symm
  os_add_left := fsBilin_add_left cauchySTKernel
  os_smul_left := fsBilin_smul_left cauchySTKernel
  os_rp := by
    intro f
    refine Quotient.inductionOn f ?_
    intro xs
    exact cauchyST_psd xs
  T := fsShift
  T_zero := by
    intro f
    refine Quotient.inductionOn f ?_
    intro xs
    apply Quotient.sound
    intro i
    change lookupSum (shiftList nnZero xs) i = lookupSum xs i
    induction xs with
    | nil => rfl
    | cons p rest ih =>
      cases p with
      | mk pt c =>
        have hpt : SpaceTimePt.mk pt.sector (nnAdd nnZero pt.time) = pt := by
          cases pt with
          | mk s tm =>
            have htm : nnAdd nnZero tm = tm := nonnegRat_ext (by simp only [nnAdd, nnZero]; grind)
            rw [htm]
        simp only [shiftList] at ih
        simp only [shiftList, List.map_cons, lookupSum, hpt]
        rw [ih]
  T_comp := by
    intro s t f
    refine Quotient.inductionOn f ?_
    intro xs
    apply Quotient.sound
    intro i
    change lookupSum (shiftList s (shiftList t xs)) i = lookupSum (shiftList (nnAdd s t) xs) i
    induction xs with
    | nil => rfl
    | cons p rest ih =>
      cases p with
      | mk pt c =>
        have hadd : nnAdd s (nnAdd t pt.time) = nnAdd (nnAdd s t) pt.time :=
          nonnegRat_ext (by simp only [nnAdd]; grind)
        simp only [shiftList] at ih
        simp only [shiftList, List.map_cons, lookupSum, hadd]
        rw [ih]
  T_add := by
    intro t u v
    refine Quotient.inductionOn₂ u v ?_
    intro xs ys
    apply Quotient.sound
    intro i
    change lookupSum (shiftList t (xs ++ ys)) i = lookupSum (shiftList t xs ++ shiftList t ys) i
    simp only [shiftList, List.map_append]
  T_smul := by
    intro t c v
    refine Quotient.inductionOn v ?_
    intro xs
    apply Quotient.sound
    intro i
    change lookupSum (shiftList t (xs.map fun p => (p.1, c * p.2))) i =
      lookupSum ((shiftList t xs).map fun p => (p.1, c * p.2)) i
    simp only [shiftList, List.map_map]
    rfl
  T_symm := by
    intro t u v
    refine Quotient.inductionOn₂ u v ?_
    intro xs ys
    change bilinEval cauchySTKernel (shiftList t xs) ys =
      bilinEval cauchySTKernel xs (shiftList t ys)
    unfold bilinEval
    induction xs with
    | nil => simp [shiftList, linearEval]
    | cons p rest ih =>
      cases p with
      | mk pt c =>
        simp only [shiftList] at ih
        simp only [shiftList, List.map_cons, linearEval]
        rw [ih]
        congr 1
        congr 1
        clear ih
        induction ys with
        | nil => simp [linearEval]
        | cons q resty ihy =>
          cases q with
          | mk qt d =>
            simp only [List.map_cons, linearEval]
            rw [ihy]
            congr 1
            congr 1
            unfold cauchySTKernel
            have hsum : 1 + (nnAdd t pt.time).val + qt.time.val =
                1 + pt.time.val + (nnAdd t qt.time).val := by
              simp only [nnAdd]; grind
            simp only [hsum]

private def listAbsSum {α : Type} : List (α × Rat) → Rat
  | [] => 0
  | (_, c) :: rest => ratAbs c + listAbsSum rest

private theorem listAbsSum_nonneg {α : Type} (xs : List (α × Rat)) : 0 ≤ listAbsSum xs := by
  induction xs with
  | nil => exact Rat.le_refl
  | cons p rest ih => cases p; exact Rat.add_nonneg (rat_abs_nonneg _) ih

private theorem cauchySTKernel_le_one (p q : SpaceTimePt) :
    0 ≤ cauchySTKernel p q ∧ cauchySTKernel p q ≤ 1 := by
  unfold cauchySTKernel
  split
  · have hp := p.time.nonneg
    have hq := q.time.nonneg
    have hden_ge1 : (1 : Rat) ≤ 1 + p.time.val + q.time.val := by grind
    have hden_pos : 0 < 1 + p.time.val + q.time.val := by grind
    constructor
    · exact rat_div_nonneg (by grind) (Rat.le_of_lt hden_pos)
    · apply Rat.le_of_mul_le_mul_right (c := 1 + p.time.val + q.time.val) _ hden_pos
      rw [Rat.div_mul_cancel (Rat.ne_of_gt hden_pos), Rat.one_mul]
      exact hden_ge1
  · constructor <;> grind

private theorem cauchyST_uniform_bound (xs : List (SpaceTimePt × Rat)) (t : NonnegRat) :
    bilinEval cauchySTKernel (shiftList t xs) (shiftList t xs) ≤
      listAbsSum xs * listAbsSum xs := by
  have haux : ∀ ys zs : List (SpaceTimePt × Rat),
      bilinEval cauchySTKernel (shiftList t ys) (shiftList t zs) ≤
        listAbsSum ys * listAbsSum zs := by
    intro ys zs
    unfold bilinEval
    induction ys with
    | nil => simp [shiftList, linearEval, listAbsSum]
    | cons p rest ih =>
      cases p with
      | mk pt c =>
        simp only [shiftList, List.map_cons, linearEval, listAbsSum]
        have hinner : c * linearEval (fun j => cauchySTKernel ⟨pt.sector, nnAdd t pt.time⟩ j)
            (shiftList t zs) ≤ ratAbs c * listAbsSum zs := by
          have hrow : ∀ ws : List (SpaceTimePt × Rat),
              ratAbs (linearEval (fun j => cauchySTKernel ⟨pt.sector, nnAdd t pt.time⟩ j) (shiftList t ws)) ≤
                listAbsSum ws := by
            intro ws
            induction ws with
            | nil => simp [shiftList, linearEval, listAbsSum, ratAbs]
            | cons q rws ihw =>
              cases q with
              | mk qt d =>
                simp only [shiftList, List.map_cons, linearEval, listAbsSum]
                have ⟨hk0, hk1⟩ := cauchySTKernel_le_one ⟨pt.sector, nnAdd t pt.time⟩ ⟨qt.sector, nnAdd t qt.time⟩
                have hterm : ratAbs (d * cauchySTKernel ⟨pt.sector, nnAdd t pt.time⟩ ⟨qt.sector, nnAdd t qt.time⟩) ≤ ratAbs d := by
                  rw [rat_abs_mul]
                  have habs_k : ratAbs (cauchySTKernel ⟨pt.sector, nnAdd t pt.time⟩ ⟨qt.sector, nnAdd t qt.time⟩) =
                      cauchySTKernel ⟨pt.sector, nnAdd t pt.time⟩ ⟨qt.sector, nnAdd t qt.time⟩ := by
                    unfold ratAbs; simp [hk0]
                  rw [habs_k]
                  have hm := Rat.mul_le_mul_of_nonneg_left hk1 (rat_abs_nonneg d)
                  grind
                have htri : ∀ a b : Rat, ratAbs (a + b) ≤ ratAbs a + ratAbs b := by
                  intro a b; unfold ratAbs; split <;> split <;> split <;> grind
                have ht := htri (d * cauchySTKernel ⟨pt.sector, nnAdd t pt.time⟩ ⟨qt.sector, nnAdd t qt.time⟩)
                  (linearEval (fun j => cauchySTKernel ⟨pt.sector, nnAdd t pt.time⟩ j) (shiftList t rws))
                have hadd_le : ratAbs (d * cauchySTKernel ⟨pt.sector, nnAdd t pt.time⟩ ⟨qt.sector, nnAdd t qt.time⟩) +
                    ratAbs (linearEval (fun j => cauchySTKernel ⟨pt.sector, nnAdd t pt.time⟩ j) (shiftList t rws)) ≤
                    ratAbs d + listAbsSum rws := by grind
                exact Rat.le_trans ht hadd_le
          have h1 := rat_le_abs (c * linearEval (fun j => cauchySTKernel ⟨pt.sector, nnAdd t pt.time⟩ j) (shiftList t zs))
          rw [rat_abs_mul] at h1
          have h2 := Rat.mul_le_mul_of_nonneg_left (hrow zs) (rat_abs_nonneg c)
          exact Rat.le_trans h1 h2
        have hsum : c * linearEval (fun j => cauchySTKernel ⟨pt.sector, nnAdd t pt.time⟩ j) (shiftList t zs) +
            linearEval (fun i => linearEval (fun j => cauchySTKernel i j) (shiftList t zs)) (shiftList t rest) ≤
            ratAbs c * listAbsSum zs + listAbsSum rest * listAbsSum zs := by grind
        have hdist : ratAbs c * listAbsSum zs + listAbsSum rest * listAbsSum zs =
            (ratAbs c + listAbsSum rest) * listAbsSum zs := by grind
        rw [hdist] at hsum
        exact hsum
  exact haux xs xs

/-- The continuous-time Cauchy QFT system is universally contractive and positive
at every Euclidean time t >= 0, certified directly via our abstract OS theorems. -/
theorem cauchyQFT_positive_and_contractive (t : NonnegRat) (f : cauchyQFTSystem.V) :
    0 ≤ cauchyQFTSystem.osForm f (cauchyQFTSystem.T t f) ∧
    osNormSq cauchyQFTSystem (cauchyQFTSystem.T t f) ≤ osNormSq cauchyQFTSystem f := by
  constructor
  · have hhalf : cauchyQFTSystem.tadd (nnHalf t) (nnHalf t) = t := by
      apply nonnegRat_ext
      change t.val / 2 + t.val / 2 = t.val
      grind
    exact (os_positive_of_halving cauchyQFTSystem t (nnHalf t) hhalf f).2
  · refine Quotient.inductionOn f ?_
    intro xs
    apply os_contraction_of_bounded_orbit cauchyQFTSystem t
      (Quotient.mk (finsuppSetoid SpaceTimePt) xs) (listAbsSum xs * listAbsSum xs)
    intro k
    exact cauchyST_uniform_bound xs (pow2Time cauchyQFTSystem k t)

/-- Orthonormal spatial-sector basis e_k = delta_{(k, 0)} in cauchyQFTSystem. -/
def cauchyBasis (k : Nat) : cauchyQFTSystem.V :=
  fsBasis ⟨k, nnZero⟩

theorem cauchyBasis_orthonormal : OrthonormalFamily cauchyQFTSystem cauchyBasis := by
  intro i j
  change bilinEval cauchySTKernel [(⟨i, nnZero⟩, 1)] [(⟨j, nnZero⟩, 1)] = if i = j then 1 else 0
  simp only [bilinEval, linearEval, cauchySTKernel, nnZero]
  split <;> grind

/-- Strict polynomial thin-slab decay on every sector mode:
||T_t e_k||^2 = 1 / (1 + 2t) and <e_k, T_t e_k> = 1 / (1 + t). -/
theorem cauchyBasis_slab_decay (t : NonnegRat) (k : Nat) :
    osNormSq cauchyQFTSystem (cauchyQFTSystem.T t (cauchyBasis k)) = 1 / (1 + 2 * t.val) ∧
    cauchyQFTSystem.osForm (cauchyBasis k) (cauchyQFTSystem.T t (cauchyBasis k)) = 1 / (1 + t.val) := by
  constructor
  · change bilinEval cauchySTKernel [(⟨k, nnAdd t nnZero⟩, 1)] [(⟨k, nnAdd t nnZero⟩, 1)] =
      1 / (1 + 2 * t.val)
    simp only [bilinEval, linearEval, cauchySTKernel, nnAdd, nnZero, ↓reduceIte]
    have hden : 1 + (t.val + 0) + (t.val + 0) = 1 + 2 * t.val := by grind
    rw [hden]
    grind
  · change bilinEval cauchySTKernel [(⟨k, nnZero⟩, 1)] [(⟨k, nnAdd t nnZero⟩, 1)] =
      1 / (1 + t.val)
    simp only [bilinEval, linearEval, cauchySTKernel, nnAdd, nnZero, ↓reduceIte]
    have hden : 1 + 0 + (t.val + 0) = 1 + t.val := by grind
    rw [hden]
    grind

/-- Constructive-QFT Foil Theorem (C11 / T08 / Q01):
Continuous reflection-positive OS semigroup contractivity + strict polynomial
thin-slab decay 1/(1 + 2t) does NOT entail closed-cut trace finiteness (A01)
nor compact resolvent (A03) at any Euclidean time t >= 0. -/
theorem os_plus_slab_not_trace_class (t : NonnegRat) :
    (∀ f, 0 ≤ cauchyQFTSystem.osForm f (cauchyQFTSystem.T t f) ∧
      osNormSq cauchyQFTSystem (cauchyQFTSystem.T t f) ≤ osNormSq cauchyQFTSystem f) ∧
    (∀ k, osNormSq cauchyQFTSystem (cauchyQFTSystem.T t (cauchyBasis k)) = 1 / (1 + 2 * t.val)) ∧
    ¬ TraceClassClosedCut cauchyQFTSystem t ∧
    ¬ CompactResolventAt cauchyQFTSystem t := by
  have hdiag : ∀ k : Nat,
      cauchyQFTSystem.osForm (cauchyBasis k) (cauchyQFTSystem.T t (cauchyBasis k)) = 1 / (1 + t.val) :=
    fun k => (cauchyBasis_slab_decay t k).2
  have hden_pos : 0 < 1 + t.val := by have := t.nonneg; grind
  have hval_pos : 0 < 1 / (1 + t.val) := rat_div_pos (by grind) hden_pos
  have hnot_comp : ¬ CompactResolventAt cauchyQFTSystem t := by
    intro hcomp
    obtain ⟨k, hk⟩ := hcomp (1 / (1 + t.val)) hval_pos cauchyBasis cauchyBasis_orthonormal
    rw [hdiag k] at hk
    grind
  have hnot_tr : ¬ TraceClassClosedCut cauchyQFTSystem t := by
    intro htr
    exact hnot_comp (trace_class_implies_compact_resolvent cauchyQFTSystem t
      (fun f => (cauchyQFT_positive_and_contractive t f).1) htr)
  refine ⟨cauchyQFT_positive_and_contractive t, fun k => (cauchyBasis_slab_decay t k).1, hnot_tr, hnot_comp⟩

-- ============================================================================
-- Part IV: Discrete-Time Strict Mass-Gap QFT Foil (Accumulating Spectrum)
-- ============================================================================

/-- Accumulating massive transfer eigenvalues lambda_k = (k + 1) / (2k + 3) in [1/3, 1/2). -/
def massGapEig (k : Nat) : Rat :=
  ((k + 1 : Nat) : Rat) / ((2 * k + 3 : Nat) : Rat)

private theorem massGapEig_bounds (k : Nat) :
    (1 : Rat) / 3 ≤ massGapEig k ∧ massGapEig k ≤ 1 / 2 := by
  unfold massGapEig
  have hden_pos : 0 < ((2 * k + 3 : Nat) : Rat) := Rat.natCast_lt_natCast.mpr (by omega : 0 < 2 * k + 3)
  have hden_ne : ((2 * k + 3 : Nat) : Rat) ≠ 0 := Rat.ne_of_gt hden_pos
  have hcast : ((2 * k + 3 : Nat) : Rat) = 2 * (k : Rat) + 3 := by grind
  have hcast1 : ((k + 1 : Nat) : Rat) = (k : Rat) + 1 := by grind
  constructor
  · apply Rat.le_of_mul_le_mul_right (c := ((2 * k + 3 : Nat) : Rat)) _ hden_pos
    rw [Rat.div_mul_cancel hden_ne]
    rw [hcast, hcast1]
    have hnn : (0 : Rat) ≤ (k : Rat) := Rat.natCast_nonneg
    grind
  · apply Rat.le_of_mul_le_mul_right (c := ((2 * k + 3 : Nat) : Rat)) _ hden_pos
    rw [Rat.div_mul_cancel hden_ne]
    rw [hcast, hcast1]
    have hnn : (0 : Rat) ≤ (k : Rat) := Rat.natCast_nonneg
    grind

def diagKernel (i j : Nat) : Rat :=
  if i = j then 1 else 0

private theorem diagKernel_symm (i j : Nat) : diagKernel i j = diagKernel j i := by
  unfold diagKernel
  by_cases h : i = j
  · subst h; simp
  · have h' : j ≠ i := fun hji => h hji.symm
    simp [h, h']

private theorem diag_bilin_eq_sum_sq (xs : List (Nat × Rat)) :
    let supp := dedupKeys (xs.map Prod.fst)
    bilinEval diagKernel xs xs = (supp.map fun i => lookupSum xs i * lookupSum xs i).sum := by
  let supp := dedupKeys (xs.map Prod.fst)
  have hnd : supp.Nodup := nodup_dedupKeys _
  have hcov : ∀ p ∈ xs, p.1 ∈ supp := by
    intro p hp
    apply (mem_dedupKeys_iff _ _).mpr
    exact List.mem_map_of_mem hp
  unfold bilinEval
  rw [linearEval_eq_support_sum _ xs supp hnd hcov]
  congr 1
  apply List.map_congr_left
  intro i hi
  rw [linearEval_eq_support_sum _ xs supp hnd hcov]
  have hpick : (supp.map fun j => lookupSum xs j * diagKernel i j).sum = lookupSum xs i := by
    have hrew : supp.map (fun j => lookupSum xs j * diagKernel i j) =
        supp.map (fun j => (if i = j then 1 else 0) * lookupSum xs j) := by
      apply List.map_congr_left
      intro j _
      unfold diagKernel
      split <;> grind
    rw [hrew, sum_indicator_nodup supp hnd i hi 1 (lookupSum xs)]
    grind
  rw [hpick]

private theorem diag_bilin_psd (xs : List (Nat × Rat)) : 0 ≤ bilinEval diagKernel xs xs := by
  rw [diag_bilin_eq_sum_sq xs]
  have haux : ∀ l : List Nat, 0 ≤ (l.map fun i => lookupSum xs i * lookupSum xs i).sum := by
    intro l
    induction l with
    | nil => exact Rat.le_refl
    | cons x rest ih =>
      simp only [List.map_cons, List.sum_cons]
      exact Rat.add_nonneg (rat_sq_nonneg _) ih
  exact haux _

private def massGapScaleList (n : Nat) (xs : List (Nat × Rat)) : List (Nat × Rat) :=
  xs.map fun p => (p.1, massGapEig p.1 ^ n * p.2)

private theorem lookupSum_massGapScale (n : Nat) (xs : List (Nat × Rat)) (i : Nat) :
    lookupSum (massGapScaleList n xs) i = massGapEig i ^ n * lookupSum xs i := by
  induction xs with
  | nil => simp [massGapScaleList, lookupSum]
  | cons p rest ih =>
    cases p with
    | mk j c =>
      simp only [massGapScaleList] at ih
      simp only [massGapScaleList, List.map_cons, lookupSum]
      rw [ih]
      by_cases h : j = i
      · subst h; simp only [↓reduceIte]; grind
      · simp only [h, ↓reduceIte]; grind

def massGapShift (n : Nat) : Finsupp Nat → Finsupp Nat :=
  Quotient.lift (fun xs => Quotient.mk (finsuppSetoid Nat) (massGapScaleList n xs)) (by
    intro xs ys h
    apply Quotient.sound
    intro i
    rw [lookupSum_massGapScale, lookupSum_massGapScale, h i])

/-- Discrete-time massive QFT foil with strict mass gap m >= ln 2 and accumulating
massive spectrum lambda_k in [1/3, 1/2). -/
def massGapQFTSystem : OSSystem where
  Tau := Nat
  tzero := 0
  tadd := Nat.add
  tzero_add := Nat.zero_add
  tadd_zero := Nat.add_zero
  tadd_assoc := Nat.add_assoc
  V := Finsupp Nat
  vzero := fsZero
  vadd := fsAdd
  vneg := fsNeg
  vsmul := fsSmul
  vadd_comm := fsAdd_comm
  vadd_assoc := fsAdd_assoc
  vzero_add := fsZero_add
  vadd_neg := fsAdd_neg
  vsmul_one := fsSmul_one
  vsmul_zero := fsSmul_zero
  vsmul_add := fsSmul_add
  vadd_smul := fsAdd_smul
  vsmul_assoc := fsSmul_assoc
  osForm := fsBilin diagKernel
  os_symm := fsBilin_symm diagKernel diagKernel_symm
  os_add_left := fsBilin_add_left diagKernel
  os_smul_left := fsBilin_smul_left diagKernel
  os_rp := by
    intro f
    refine Quotient.inductionOn f ?_
    intro xs
    exact diag_bilin_psd xs
  T := massGapShift
  T_zero := by
    intro f
    refine Quotient.inductionOn f ?_
    intro xs
    apply Quotient.sound
    intro i
    rw [lookupSum_massGapScale, Rat.pow_zero]; grind
  T_comp := by
    intro s t f
    refine Quotient.inductionOn f ?_
    intro xs
    apply Quotient.sound
    intro i
    change lookupSum (massGapScaleList s (massGapScaleList t xs)) i =
      lookupSum (massGapScaleList (s + t) xs) i
    rw [lookupSum_massGapScale, lookupSum_massGapScale, lookupSum_massGapScale, rat_pow_add]
    grind
  T_add := by
    intro n u v
    refine Quotient.inductionOn₂ u v ?_
    intro xs ys
    apply Quotient.sound
    intro i
    rw [lookupSum_massGapScale, lookupSum_append, lookupSum_append,
      lookupSum_massGapScale, lookupSum_massGapScale]
    grind
  T_smul := by
    intro n c v
    refine Quotient.inductionOn v ?_
    intro xs
    apply Quotient.sound
    intro i
    rw [lookupSum_massGapScale, lookupSum_map_smul, lookupSum_map_smul, lookupSum_massGapScale]
    grind
  T_symm := by
    intro n u v
    refine Quotient.inductionOn₂ u v ?_
    intro xs ys
    change bilinEval diagKernel (massGapScaleList n xs) ys =
      bilinEval diagKernel xs (massGapScaleList n ys)
    unfold bilinEval
    induction xs with
    | nil => simp [massGapScaleList, linearEval]
    | cons p rest ih =>
      cases p with
      | mk j c =>
        simp only [massGapScaleList] at ih
        simp only [massGapScaleList, List.map_cons, linearEval]
        rw [ih]
        congr 1
        clear ih
        induction ys with
        | nil => simp [linearEval]
        | cons q resty ihy =>
          cases q with
          | mk k d =>
            simp only [List.map_cons, linearEval]
            rw [Rat.mul_add, Rat.mul_add, ihy]
            congr 1
            unfold diagKernel
            by_cases hjk : j = k
            · subst hjk; simp only [↓reduceIte]; grind
            · simp only [hjk, ↓reduceIte]; grind

/-- Strict exponential mass-gap contraction: ||T_n f||^2 <= (1/4)^n ||f||^2. -/
theorem massGap_exponential_contraction (n : Nat) (f : massGapQFTSystem.V) :
    osNormSq massGapQFTSystem (massGapQFTSystem.T n f) ≤
      ((1 : Rat) / 4) ^ n * osNormSq massGapQFTSystem f := by
  refine Quotient.inductionOn f ?_
  intro xs
  change bilinEval diagKernel (massGapScaleList n xs) (massGapScaleList n xs) ≤
    ((1 : Rat) / 4) ^ n * bilinEval diagKernel xs xs
  have hkeys : (massGapScaleList n xs).map Prod.fst = xs.map Prod.fst := by
    unfold massGapScaleList
    rw [List.map_map]
    rfl
  rw [diag_bilin_eq_sum_sq (massGapScaleList n xs), diag_bilin_eq_sum_sq xs, hkeys]
  rw [← list_sum_map_mul_left]
  let supp := dedupKeys (xs.map Prod.fst)
  have hmono : ∀ l : List Nat,
      (l.map fun i => lookupSum (massGapScaleList n xs) i * lookupSum (massGapScaleList n xs) i).sum ≤
      (l.map fun i => ((1 : Rat) / 4) ^ n * (lookupSum xs i * lookupSum xs i)).sum := by
    intro l
    induction l with
    | nil => exact Rat.le_refl
    | cons i rest ih =>
      simp only [List.map_cons, List.sum_cons]
      have hterm : lookupSum (massGapScaleList n xs) i * lookupSum (massGapScaleList n xs) i ≤
          ((1 : Rat) / 4) ^ n * (lookupSum xs i * lookupSum xs i) := by
        rw [lookupSum_massGapScale]
        have ⟨hlo, hhi⟩ := massGapEig_bounds i
        have hnn : 0 ≤ massGapEig i := by grind
        have hpow_le : massGapEig i ^ n ≤ ((1 : Rat) / 2) ^ n := rat_pow_mono_base hnn hhi n
        have hpow_nn : 0 ≤ massGapEig i ^ n := rat_pow_nonneg hnn n
        have hsq_le : massGapEig i ^ n * massGapEig i ^ n ≤ ((1 : Rat) / 2) ^ n * ((1 : Rat) / 2) ^ n :=
          Rat.le_trans (Rat.mul_le_mul_of_nonneg_left hpow_le hpow_nn)
            (Rat.mul_le_mul_of_nonneg_right hpow_le (rat_pow_nonneg (by grind) n))
        have hquarter : ((1 : Rat) / 2) ^ n * ((1 : Rat) / 2) ^ n = ((1 : Rat) / 4) ^ n := by
          rw [← rat_mul_pow]
          have h : ((1 : Rat) / 2) * ((1 : Rat) / 2) = 1 / 4 := by grind
          rw [h]
        rw [hquarter] at hsq_le
        have hmul := Rat.mul_le_mul_of_nonneg_right hsq_le (rat_sq_nonneg (lookupSum xs i))
        grind
      grind
  exact hmono supp

/-- Discrete mass-gap QFT foil theorem: even a strict exponential mass-gap
contraction (1/4)^n fails closed-cut trace finiteness (A01) and compact
resolvent (A03) at every Euclidean cylinder length n >= 0. -/
theorem massGap_foil_not_trace_class_or_compact (n : Nat) :
    (∀ f, osNormSq massGapQFTSystem (massGapQFTSystem.T n f) ≤
      ((1 : Rat) / 4) ^ n * osNormSq massGapQFTSystem f) ∧
    ¬ TraceClassClosedCut massGapQFTSystem n ∧
    ¬ CompactResolventAt massGapQFTSystem n := by
  have hon : OrthonormalFamily massGapQFTSystem fsBasis := by
    intro i j
    change bilinEval diagKernel [(i, 1)] [(j, 1)] = if i = j then 1 else 0
    simp only [bilinEval, linearEval, diagKernel]
    split <;> grind
  have hdiag : ∀ k : Nat,
      massGapQFTSystem.osForm (fsBasis k) (massGapQFTSystem.T n (fsBasis k)) = massGapEig k ^ n := by
    intro k
    change bilinEval diagKernel [(k, 1)] [(k, massGapEig k ^ n * 1)] = massGapEig k ^ n
    simp only [bilinEval, linearEval, diagKernel, ↓reduceIte]
    grind
  have hpos_eps : 0 < ((1 : Rat) / 3) ^ n := rat_pow_pos (by grind) n
  have hnot_comp : ¬ CompactResolventAt massGapQFTSystem n := by
    intro hcomp
    obtain ⟨k, hk⟩ := hcomp (((1 : Rat) / 3) ^ n) hpos_eps fsBasis hon
    rw [hdiag k] at hk
    have hge : ((1 : Rat) / 3) ^ n ≤ massGapEig k ^ n :=
      rat_pow_mono_base (by grind) (massGapEig_bounds k).1 n
    grind
  have hnot_tr : ¬ TraceClassClosedCut massGapQFTSystem n := by
    intro htr
    have hpos_op : ∀ f : massGapQFTSystem.V, 0 ≤ massGapQFTSystem.osForm f (massGapQFTSystem.T n f) := by
      intro f
      refine Quotient.inductionOn f ?_
      intro xs
      change 0 ≤ bilinEval diagKernel xs (massGapScaleList n xs)
      let supp := dedupKeys (xs.map Prod.fst)
      have hnd : supp.Nodup := nodup_dedupKeys _
      have hcov : ∀ p ∈ xs, p.1 ∈ supp := by
        intro p hp
        apply (mem_dedupKeys_iff _ _).mpr
        exact List.mem_map_of_mem hp
      have hcov2 : ∀ p ∈ massGapScaleList n xs, p.1 ∈ supp := by
        intro p hp
        obtain ⟨q, hq, rfl⟩ := List.mem_map.mp hp
        exact hcov q hq
      have hval : bilinEval diagKernel xs (massGapScaleList n xs) =
          (supp.map fun i => massGapEig i ^ n * (lookupSum xs i * lookupSum xs i)).sum := by
        unfold bilinEval
        rw [linearEval_eq_support_sum _ xs supp hnd hcov]
        congr 1
        apply List.map_congr_left
        intro i hi
        rw [linearEval_eq_support_sum _ (massGapScaleList n xs) supp hnd hcov2]
        have hrew : supp.map (fun j => lookupSum (massGapScaleList n xs) j * diagKernel i j) =
            supp.map (fun j => (if i = j then 1 else 0) * lookupSum (massGapScaleList n xs) j) := by
          apply List.map_congr_left
          intro j _
          unfold diagKernel
          split <;> grind
        rw [hrew, sum_indicator_nodup supp hnd i hi 1 (lookupSum (massGapScaleList n xs)),
          lookupSum_massGapScale]
        grind
      rw [hval]
      have haux : ∀ l : List Nat,
          0 ≤ (l.map fun i => massGapEig i ^ n * (lookupSum xs i * lookupSum xs i)).sum := by
        intro l
        induction l with
        | nil => exact Rat.le_refl
        | cons i rest ih =>
          simp only [List.map_cons, List.sum_cons]
          have hnn := rat_pow_nonneg (by have := (massGapEig_bounds i).1; grind : 0 ≤ massGapEig i) n
          exact Rat.add_nonneg (Rat.mul_nonneg hnn (rat_sq_nonneg _)) ih
      exact haux supp
    exact hnot_comp (trace_class_implies_compact_resolvent massGapQFTSystem n hpos_op htr)
  exact ⟨massGap_exponential_contraction n, hnot_tr, hnot_comp⟩

end ContinuousOS

