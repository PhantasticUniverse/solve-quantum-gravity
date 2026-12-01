import Init.Data.Rat.Lemmas
import Init.Grind.Ordered.Rat

/-!
Exact rational even-level coefficients for the squeezed Gaussian series of
Audit 02, Step A2(2). Indices in the sums below include both endpoints.
-/

namespace MehlerHardy

/-- Factorial in natural numbers. -/
def wallisFactorial : Nat → Nat
  | 0 => 1
  | n + 1 => (n + 1) * wallisFactorial n

/-- Central binomial coefficient divided by four to the index. -/
def wallisWeight : Nat → Rat
  | 0 => 1
  | n + 1 => wallisWeight n * (2 * (n : Rat) + 1) / (2 * (n : Rat) + 2)

private theorem weight_step (n : Nat) :
    wallisWeight (n+1) * (2*(n : Rat)+2) = wallisWeight n * (2*(n : Rat)+1) := by
  have hn := Rat.natCast_nonneg (a := n)
  exact Rat.div_mul_cancel (by grind)

/-- The recurrence computes (2n)!/[4^n(n!)²], expressed without division. -/
theorem wallis_weight_factorial (n : Nat) :
    wallisWeight n * (4 : Rat)^n * (wallisFactorial n : Rat)^2 =
      (wallisFactorial (2*n) : Rat) := by
  induction n with
  | zero => simp [wallisWeight, wallisFactorial, Rat.pow_succ]
  | succ n ih =>
    rw [show 2*(n+1) = (2*n+1)+1 by omega]
    simp only [wallisFactorial, Rat.natCast_mul, Rat.natCast_add, Rat.natCast_ofNat,
        Rat.pow_succ] at *
    have h := weight_step n
    grind

theorem wallis_weight_positive (n : Nat) : 0 < wallisWeight n := by
  induction n with
  | zero => decide
  | succ n ih =>
    have hn := Rat.natCast_nonneg (a := n)
    have hr := Rat.mul_pos ih (show 0 < 2*(n : Rat)+1 by grind)
    have hd : 0 ≤ 2*(n : Rat)+2 := by grind
    exact Rat.lt_of_mul_lt_mul_right (by rw [Rat.zero_mul, weight_step]; exact hr) hd

/-- One-step Wallis inequalities: n b_n² increases, (2n+1)b_n² decreases. -/
theorem wallis_weight_square_steps (n : Nat) :
    (n : Rat) * wallisWeight n^2 < ((n : Rat)+1) * wallisWeight (n+1)^2 ∧
    (2*(n : Rat)+3) * wallisWeight (n+1)^2 < (2*(n : Rat)+1) * wallisWeight n^2 := by
  have h := weight_step n
  have hsq := congrArg (fun x : Rat => x*x) h
  have hx := Rat.pow_pos (n := 2) (wallis_weight_positive n)
  have hn := Rat.natCast_nonneg (a := n)
  have hd := Rat.pow_nonneg (n := 2) (show 0 ≤ 2*(n : Rat)+2 by grind)
  constructor
  · apply Rat.lt_of_mul_lt_mul_right (c := (2*(n : Rat)+2)^2) _ hd
    have hx' := Rat.mul_pos hx (show 0 < (n : Rat)+1 by grind)
    apply (Rat.lt_iff_sub_pos _ _).mpr
    have he : ((n : Rat)+1)*wallisWeight (n+1)^2*(2*(n : Rat)+2)^2 -
        (n : Rat)*wallisWeight n^2*(2*(n : Rat)+2)^2 = wallisWeight n^2*((n : Rat)+1) := by grind
    rw [he]
    exact hx'
  · apply Rat.lt_of_mul_lt_mul_right (c := (2*(n : Rat)+2)^2) _ hd
    have hx' := Rat.mul_pos hx (show 0 < 2*(n : Rat)+1 by grind)
    apply (Rat.lt_iff_sub_pos _ _).mpr
    have he : (2*(n : Rat)+1)*wallisWeight n^2*(2*(n : Rat)+2)^2 -
        (2*(n : Rat)+3)*wallisWeight (n+1)^2*(2*(n : Rat)+2)^2 = wallisWeight n^2*(2*(n : Rat)+1) := by grind
    rw [he]
    exact hx'

/-- Sum of b_j q^j including the term j = n. -/
def wallisWeightedSum (q : Rat) : Nat → Rat
  | 0 => 1
  | n + 1 => wallisWeightedSum q n + wallisWeight (n+1) * q^(n+1)

/-- At the critical ratio the finite sum telescopes exactly. -/
theorem wallis_unit_sum_exact (n : Nat) :
    wallisWeightedSum 1 n = (2*(n : Rat)+1) * wallisWeight n := by
  induction n with
  | zero => simp [wallisWeightedSum, wallisWeight, Rat.zero_add]
  | succ n ih =>
    simp only [wallisWeightedSum, Rat.natCast_add, Rat.natCast_ofNat, ih]
    have hh (k : Nat) : (1 : Rat)^k = 1 := by induction k <;> simp_all [Rat.pow_succ]
    rw [hh]
    have h := weight_step n
    grind

private theorem weight_sq_bounds (n : Nat) :
    (2*(n : Rat)+1)*wallisWeight n^2 ≤ 1 ∧
    (0 < n → 1 ≤ 4*(n : Rat)*wallisWeight n^2) := by
  induction n with
  | zero => simp [wallisWeight, Rat.zero_add, Rat.pow_succ]
  | succ n ih =>
    have hs := wallis_weight_square_steps n
    rw [Rat.natCast_add, Rat.natCast_ofNat]
    constructor
    · grind
    · intro _
      cases n with
      | zero => have hw := weight_step 0; simp [wallisWeight] at hw; simp [wallisWeight, Rat.pow_succ]; grind
      | succ m =>
        have h := ih.2 (Nat.zero_lt_succ _)
        grind

/-- Uniform two-sided square-root growth for every inclusive cutoff. -/
theorem wallis_unit_sum_squared_bounds (n : Nat) :
    (n : Rat)+1 ≤ wallisWeightedSum 1 n ^ 2 ∧
    wallisWeightedSum 1 n ^ 2 ≤ 2*(n : Rat)+1 := by
  rw [wallis_unit_sum_exact]
  have hs := weight_sq_bounds n
  have hn := Rat.natCast_nonneg (a := n)
  constructor
  · cases n with
    | zero => simp [wallisWeight, Rat.zero_add, Rat.pow_succ]
    | succ m =>
      have hl := hs.2 (Nat.zero_lt_succ m)
      have hp := Rat.pow_nonneg (n := 2) (Rat.le_of_lt (wallis_weight_positive (m+1)))
      have hh := Rat.mul_le_mul_of_nonneg_right hl (show 0 ≤ ((m+1 : Nat) : Rat)+1 by grind)
      grind
  · have hh := Rat.mul_le_mul_of_nonneg_right hs.1 (show 0 ≤ 2*(n : Rat)+1 by grind)
    grind

private theorem weight_decreases (n : Nat) : wallisWeight (n+1) ≤ wallisWeight n := by
  have hn := Rat.natCast_nonneg (a := n)
  apply Rat.le_of_mul_le_mul_right (c := 2*(n : Rat)+2) _ (by grind)
  rw [weight_step]
  have hp := wallis_weight_positive n
  grind

private theorem weight_le_one (n : Nat) : wallisWeight n ≤ 1 := by
  induction n with
  | zero => exact Rat.le_refl
  | succ n ih => exact Rat.le_trans (weight_decreases n) ih

private theorem rat_nat_above (x : Rat) : ∃ n : Nat, x < (n : Rat) := by
  refine ⟨(x.floor+1).toNat, ?_⟩
  have h := Rat.lt_floor_add_one x
  have hc : x.floor+1 ≤ (((x.floor+1).toNat : Nat) : Int) := by omega
  have hr := Rat.intCast_le_intCast.mpr hc
  rw [Rat.intCast_natCast] at hr
  grind

private theorem weight_sum_pos {q : Rat} (hq : 0 ≤ q) (n : Nat) :
    0 < wallisWeightedSum q n := by
  induction n with
  | zero => change (0 : Rat) < 1; decide
  | succ n ih =>
    have h := Rat.mul_nonneg (Rat.le_of_lt (wallis_weight_positive (n+1))) (Rat.pow_nonneg (n := n+1) hq)
    change 0 < wallisWeightedSum q n + wallisWeight (n+1) * q^(n+1)
    grind

private theorem unit_sum_le_weighted {q : Rat} (hq : 1 ≤ q) (n : Nat) :
    wallisWeightedSum 1 n ≤ wallisWeightedSum q n := by
  have hp (k : Nat) : (1 : Rat)^k ≤ q^k := by
    induction k with
    | zero => simp
    | succ k ih =>
      rw [Rat.pow_succ, Rat.pow_succ, Rat.mul_one]
      have h := Rat.mul_le_mul_of_nonneg_left hq (Rat.pow_nonneg (n := k) (show 0 ≤ q by grind))
      grind
  induction n with
  | zero => exact Rat.le_refl
  | succ n ih =>
    have h := Rat.mul_le_mul_of_nonneg_left (hp (n+1)) (Rat.le_of_lt (wallis_weight_positive (n+1)))
    simp only [wallisWeightedSum]
    grind

/-- Uniform bound with a geometric remainder when the ratio is subunit. -/
theorem wallis_subunit_partial_bound {q : Rat} (hq : 0 ≤ q) (h1 : q < 1) (n : Nat) :
    (1-q) * wallisWeightedSum q n + q^(n+1) ≤ 1 := by
  induction n with
  | zero => simp [wallisWeightedSum]; grind
  | succ n ih =>
    have hqpow := Rat.pow_nonneg (n := n+1) hq
    have hweight := Rat.mul_le_mul_of_nonneg_right (weight_le_one (n+1)) hqpow
    have hdelta := Rat.mul_le_mul_of_nonneg_left hweight (show 0 ≤ 1-q by grind)
    simp only [wallisWeightedSum, Rat.pow_succ q (n+1)]
    grind

/-- A uniform finite-expectation criterion for the rational spectral weights. -/
theorem wallis_weighted_prefixes_bounded_iff {q : Rat} (hq : 0 ≤ q) :
    (∃ B : Rat, ∀ n, wallisWeightedSum q n ≤ B) ↔ q < 1 := by
  constructor
  · intro ⟨B, hB⟩
    apply Classical.byContradiction
    intro h
    have h1 : 1 ≤ q := by grind
    obtain ⟨n, hn⟩ := rat_nat_above (B^2)
    have hs := (wallis_unit_sum_squared_bounds n).1
    have hsmall := Rat.le_trans (unit_sum_le_weighted h1 n) (hB n)
    have hp := weight_sum_pos (q := 1) (by decide) n
    have hb : 0 ≤ B := by grind
    have hsq₁ := Rat.mul_le_mul_of_nonneg_left hsmall (Rat.le_of_lt hp)
    have hsq₂ := Rat.mul_le_mul_of_nonneg_right hsmall hb
    grind
  · intro h1
    refine ⟨1/(1-q), fun n => ?_⟩
    apply Rat.le_of_mul_le_mul_right (c := 1-q) _ (by grind)
    rw [Rat.div_mul_cancel (by grind)]
    have hs := wallis_subunit_partial_bound hq h1 n
    have hp := Rat.pow_nonneg (n := n+1) hq
    grind

/-- Once the exact ratio of successive weighted coefficients exceeds r, it
continues to exceed r. For every rate strictly between one and q this gives
a positive constant times r^k as a lower bound beyond a finite index. -/
theorem wallis_superunit_geometric_lower {q r : Rat} (hr : 1 < r) (hrq : r < q) :
    ∃ N : Nat, ∀ k : Nat,
      wallisWeight N * q^N * r^k ≤ wallisWeight (N+k) * q^(N+k) := by
  have hd : 0 < q-r := by grind
  have hq : 0 ≤ q := by grind
  obtain ⟨N, hN⟩ := rat_nat_above (q/(q-r))
  have hlarge := (Rat.div_lt_iff hd).mp hN
  have step (m : Nat) (hm : N ≤ m) :
      (wallisWeight m * q^m) * r ≤ wallisWeight (m+1)*q^(m+1) := by
    have hc := Rat.natCast_le_natCast.mpr hm
    have hm0 := Rat.natCast_nonneg (a := m)
    have hg := Rat.mul_le_mul_of_nonneg_right
      (show (N : Rat) ≤ 2*(m : Rat)+2 by grind) (Rat.le_of_lt hd)
    have hwidth : r * (2*(m : Rat)+2) ≤ q*(2*(m : Rat)+1) := by grind
    have hb := Rat.mul_le_mul_of_nonneg_left hwidth (Rat.le_of_lt (wallis_weight_positive m))
    have hlink := weight_step m
    have hrati : wallisWeight m * r ≤ wallisWeight (m+1) * q := by
      apply Rat.le_of_mul_le_mul_right (c := 2*(m : Rat)+2) _ (by grind)
      calc
        _ = wallisWeight m * (r * (2*(m : Rat)+2)) := by grind
        _ ≤ wallisWeight m * (q * (2*(m : Rat)+1)) := hb
        _ = _ := by grind
    have h := Rat.mul_le_mul_of_nonneg_right hrati (Rat.pow_nonneg (n := m) hq)
    rw [Rat.pow_succ]
    grind
  refine ⟨N, ?_⟩
  intro k
  induction k with
  | zero => simp [Rat.mul_one]
  | succ k ih =>
    rw [Nat.add_succ, Rat.pow_succ r]
    have ht := Rat.mul_le_mul_of_nonneg_right ih (Rat.le_of_lt (show 0 < r by grind))
    have hs := step (N+k) (by omega)
    grind

/-- The first k terms strictly above level n, with the geometric decay
measured relative to that level. -/
def wallisTail (q : Rat) (n : Nat) : Nat → Rat
  | 0 => 0
  | k+1 => q * (wallisWeight (n+1) + wallisTail q (n+1) k)

/-- Finite, uniform geometric majorant for the critical capped tail. -/
theorem wallis_tail_envelope {q : Rat} (hq : 0 ≤ q) (n k : Nat) :
    0 ≤ wallisTail q n k ∧ (1-q)*wallisTail q n k ≤ q*wallisWeight (n+1) := by
  induction k generalizing n with
  | zero =>
    have hh := Rat.mul_nonneg hq (Rat.le_of_lt (wallis_weight_positive (n+1)))
    simpa [wallisTail] using And.intro (Rat.le_refl (a := (0 : Rat))) hh
  | succ k ih =>
    obtain ⟨ht, he⟩ := ih (n+1)
    have hdec := Rat.mul_le_mul_of_nonneg_left (weight_decreases (n+1)) hq
    have hcomb := Rat.mul_le_mul_of_nonneg_left (Rat.le_trans he hdec) hq
    constructor
    · exact Rat.mul_nonneg hq (Rat.add_nonneg (Rat.le_of_lt (wallis_weight_positive _)) ht)
    · change (1-q)*(q*(wallisWeight (n+1) + wallisTail q (n+1) k)) ≤ _
      grind

/-- The capped tail decays at least as 1/sqrt(2n+3), uniformly in its length. -/
theorem wallis_tail_squared_bound {q : Rat} (hq : 0 ≤ q) (h1 : q < 1) (n k : Nat) :
    (2*(n : Rat)+3) * ((1-q)*wallisTail q n k)^2 ≤ q^2 := by
  obtain ⟨ht, he⟩ := wallis_tail_envelope hq n k
  have h0 := Rat.mul_nonneg (show 0 ≤ 1-q by grind) ht
  have hb := Rat.mul_nonneg hq (Rat.le_of_lt (wallis_weight_positive (n+1)))
  have hs₁ := Rat.mul_le_mul_of_nonneg_left he h0
  have hs₂ := Rat.mul_le_mul_of_nonneg_right he hb
  have hs : ((1-q)*wallisTail q n k)^2 ≤ (q*wallisWeight (n+1))^2 := by grind
  have hn := Rat.natCast_nonneg (a := n)
  have hh := Rat.mul_le_mul_of_nonneg_left hs (show 0 ≤ 2*(n : Rat)+3 by grind)
  have hw := (weight_sq_bounds (n+1)).1
  rw [Rat.natCast_add, Rat.natCast_ofNat] at hw
  have hu := Rat.mul_le_mul_of_nonneg_right hw (Rat.pow_nonneg (n := 2) hq)
  grind

end MehlerHardy
