import Init

/-!
Finite rational models for Chandrasekaran, Section 5.4, Eqs. (5.70)–(5.75).
Gram proves finite dependence and its countable separation. Gluing treats
source product states inside an independent preparation space. Preparation
restricts the allowed sources, and Pairing computes reduced and thermal weights.
-/

namespace SpatialTopologyAudit

/-- Rational coordinate sum, with the empty boundary admitted. -/
def sumFin : {n : Nat} → (Fin n → Rat) → Rat
  | 0, _ => 0
  | _ + 1, f => f 0 + sumFin (fun i => f i.succ)

private theorem sum_zero (n : Nat) : sumFin (fun _ : Fin n => (0 : Rat)) = 0 := by
  induction n with
  | zero => rfl
  | succ n ih => simp [sumFin, ih, Rat.zero_add]

private theorem sum_add {n : Nat} (f g : Fin n → Rat) :
    sumFin (fun i => f i + g i) = sumFin f + sumFin g := by
  induction n with
  | zero => exact (Rat.zero_add 0).symm
  | succ n ih =>
    simp only [sumFin]
    rw [ih (fun i => f i.succ) (fun i => g i.succ)]
    grind

private theorem mul_sum {n : Nat} (c : Rat) (f : Fin n → Rat) :
    c * sumFin f = sumFin (fun i => c * f i) := by
  induction n with
  | zero => simp [sumFin]
  | succ n ih => simp only [sumFin, Rat.mul_add, ih]

private theorem sum_mul {n : Nat} (f : Fin n → Rat) (c : Rat) :
    sumFin f * c = sumFin (fun i => f i * c) := by
  simpa only [Rat.mul_comm c] using mul_sum c f

private theorem commute_sums {m n : Nat} (f : Fin m → Fin n → Rat) :
    sumFin (fun i => sumFin (f i)) = sumFin (fun j => sumFin (fun i => f i j)) := by
  induction m with
  | zero => simp [sumFin, sum_zero]
  | succ m ih =>
    simp only [sumFin, sum_add]
    rw [ih (fun i j => f i.succ j)]

private theorem sum_pick {n : Nat} (a : Fin n) (f : Fin n → Rat) :
    sumFin (fun j => if j = a then f j else 0) = f a := by
  induction n with
  | zero => exact Fin.elim0 a
  | succ n ih =>
    refine Fin.cases ?_ (fun i => ?_) a
    · simp [sumFin, Fin.succ_ne_zero, sum_zero, Rat.add_zero]
    · simp only [sumFin, Ne.symm (Fin.succ_ne_zero i), Fin.succ_inj, ite_false, Rat.zero_add]
      exact ih i (fun t => f t.succ)

end SpatialTopologyAudit

namespace SpatialTopologyAudit.Gram

abbrev Vec (d : Nat) := Fin d → Rat

def inner {d : Nat} (x y : Vec d) : Rat := sumFin (fun k => x k * y k)

def combine {m d : Nat} (v : Fin m → Vec d) (c : Vec m) : Vec d :=
  fun k => sumFin (fun i => c i * v i k)

def gram {m d : Nat} (v : Fin m → Vec d) (i j : Fin m) : Rat := inner (v i) (v j)

private theorem inner_combine {m d : Nat} (u : Vec d) (v : Fin m → Vec d) (c : Vec m) :
    sumFin (fun j => c j * inner u (v j)) = inner u (combine v c) := by
  simp only [inner, combine, mul_sum]
  rw [commute_sums]
  congr 1
  funext k
  congr 1
  funext j
  grind

/-- Each row of the Gram matrix acts by inner product against the synthesized vector. -/
theorem gram_row_combination {m d : Nat} (v : Fin m → Vec d) (c : Vec m) (i : Fin m) :
    sumFin (fun j => c j * gram v i j) = inner (v i) (combine v c) :=
  inner_combine (v i) v c

/-- The rational Gram quadratic form is the squared Euclidean norm of the superposition. -/
theorem gram_quadratic_norm {m d : Nat} (v : Fin m → Vec d) (c : Vec m) :
    sumFin (fun i => c i * sumFin (fun j => c j * gram v i j)) =
      inner (combine v c) (combine v c) := by
  simp only [gram_row_combination, inner, mul_sum]
  rw [commute_sums]
  unfold combine
  simp only [sum_mul]
  congr 1
  funext k
  congr 1
  funext i
  exact (Rat.mul_assoc ..).symm

private theorem square_nonneg (x : Rat) : 0 ≤ x * x := by
  by_cases h : 0 ≤ x
  · exact Rat.mul_nonneg h h
  · have h' : 0 ≤ -x := by grind
    simpa only [Rat.neg_mul, Rat.mul_neg, Rat.neg_neg] using Rat.mul_nonneg h' h'

private theorem norm_nonneg {d : Nat} (x : Vec d) : 0 ≤ inner x x := by
  induction d with
  | zero => exact Rat.le_refl
  | succ d ih => exact Rat.add_nonneg (square_nonneg (x 0)) (ih (fun k => x k.succ))

private theorem norm_zero_iff {d : Nat} (x : Vec d) : inner x x = 0 ↔ ∀ i, x i = 0 := by
  constructor
  · induction d with
    | zero => exact fun _ i => Fin.elim0 i
    | succ d ih =>
      intro eq
      change x 0 * x 0 + inner (fun k => x k.succ) (fun k => x k.succ) = 0 at eq
      have hs := square_nonneg (x 0)
      have ht := norm_nonneg (fun k => x k.succ)
      have hz : x 0 * x 0 = 0 := by grind
      have square_zero (y : Rat) : y*y = 0 → y = 0 := by grind
      have h0 := square_zero (x 0) hz
      have tail : inner (fun k => x k.succ) (fun k => x k.succ) = 0 := by grind
      exact Fin.cases h0 (ih _ tail)
  · intro h
    simp [inner, h, sum_zero]

/-- A rational Gram-null superposition is exactly a vector relation. -/
theorem gram_quadratic_zero_iff {m d : Nat} (v : Fin m → Vec d) (c : Vec m) :
    sumFin (fun i => c i * sumFin (fun j => c j * gram v i j)) = 0 ↔
    ∀ k, combine v c k = 0 := by
  rw [gram_quadratic_norm, norm_zero_iff]

/-- Swap the pivot coordinate into slot zero before deleting it. -/
private def pivotSwap {d : Nat} (k j : Fin (d + 1)) :=
  if j = 0 then k else if j = k then 0 else j

private theorem pivotSwap_twice {d : Nat} (k j : Fin (d + 1)) :
    pivotSwap k (pivotSwap k j) = j := by
  by_cases h : j = 0 <;> by_cases t : j = k <;> simp_all [pivotSwap]

private theorem nonzero_relation {d m : Nat} (h : d < m) (v : Fin m → Vec d) :
    ∃ c : Vec m, (∃ i, c i ≠ 0) ∧ ∀ k, combine v c k = 0 := by
  induction d generalizing m with
  | zero =>
    cases m with
    | zero => omega
    | succ n => exact ⟨fun _ => 1, ⟨0, by change (1 : Rat) ≠ 0; decide⟩, fun k => Fin.elim0 k⟩
  | succ d ih =>
    cases m with
    | zero => omega
    | succ m =>
      by_cases hasPivot : ∃ k, v 0 k ≠ 0
      · obtain ⟨k, hk⟩ := hasPivot
        let ratio (i : Fin m) := v i.succ k / v 0 k
        let reduced (i : Fin m) (j : Fin d) :=
          v i.succ (pivotSwap k j.succ) - ratio i * v 0 (pivotSwap k j.succ)
        obtain ⟨b, nonzero, ker⟩ := ih (by omega : d < m) reduced
        let c : Vec (m + 1) := Fin.cases (-(sumFin (fun i => b i * ratio i))) b
        refine ⟨c, ?_, ?_⟩
        · obtain ⟨i, hi⟩ := nonzero
          exact ⟨i.succ, hi⟩
        · intro j
          have elim (j' : Fin (d + 1)) :
              combine v c j' = sumFin (fun i => b i * (v i.succ j' - ratio i * v 0 j')) := by
            simp only [combine, c, sumFin, Fin.cases_zero, Fin.cases_succ]
            rw [Rat.neg_mul, sum_mul]
            have linear (i : Fin m) : b i * (v i.succ j' - ratio i * v 0 j') =
                -(b i * ratio i * v 0 j') + b i * v i.succ j' := by grind
            simp only [linear, sum_add]
            have neg_sum (f : Fin m → Rat) :
                sumFin (fun i => -f i) = -sumFin f := by
              simpa only [Rat.neg_mul, Rat.one_mul] using (mul_sum (-1) f).symm
            rw [neg_sum]
          rw [elim]
          have zero_at_pivot : sumFin (fun i => b i * (v i.succ k - ratio i * v 0 k)) = 0 := by
            simp only [ratio, Rat.div_mul_cancel hk, Rat.sub_self, Rat.mul_zero, sum_zero]
          have all_swapped (s : Fin (d + 1)) :
              sumFin (fun i => b i * (v i.succ (pivotSwap k s) - ratio i * v 0 (pivotSwap k s))) = 0 := by
            refine Fin.cases ?_ (fun t => ker t) s
            simpa [pivotSwap] using zero_at_pivot
          simpa only [pivotSwap_twice] using all_swapped (pivotSwap k j)
      · refine ⟨Fin.cases 1 (fun _ => 0), ⟨0, by change (1 : Rat) ≠ 0; decide⟩, ?_⟩
        intro k
        have hz : v 0 k = 0 := by
          exact Decidable.byContradiction fun bad => hasPivot ⟨k, bad⟩
        simp [combine, sumFin, hz, sum_zero, Rat.zero_add, Rat.zero_mul]

/-- An overfull family has one and the same nonzero coefficient vector in the
    synthesis kernel and the Gram kernel, with exactly zero squared norm. -/
theorem excess_fillings_null_relation {m d : Nat} (h : d < m) (v : Fin m → Vec d) :
    ∃ c : Vec m, (∃ i, c i ≠ 0) ∧ (∀ k, combine v c k = 0) ∧
      (∀ i, sumFin (fun j => c j * gram v i j) = 0) ∧
      sumFin (fun i => c i * sumFin (fun j => c j * gram v i j)) = 0 := by
  obtain ⟨c, hc, hv⟩ := nonzero_relation h v
  have hg (i : Fin m) : sumFin (fun j => c j * gram v i j) = 0 := by
    simp [gram_row_combination, inner, hv, sum_zero]
  exact ⟨c, hc, hv, hg, by simp [hg, sum_zero]⟩

/-- Column-rank formulation: the size of every independent selection of Gram
    columns is bounded by the coordinate dimension. -/
theorem independent_gram_columns_bound {m n d : Nat} (v : Fin n → Vec d) (pick : Fin m → Fin n)
    (independent : ∀ c : Vec m,
      (∀ i, sumFin (fun j => c j * gram v i (pick j)) = 0) → ∀ j, c j = 0) : m ≤ d := by
  apply Decidable.byContradiction
  intro contrary
  obtain ⟨c, ⟨j, hj⟩, hv⟩ := nonzero_relation (by omega : d < m) (fun t => v (pick t))
  apply hj
  apply independent c _ j
  intro i
  change sumFin (fun t => c t * inner (v i) ((fun a => v (pick a)) t)) = 0
  rw [inner_combine]
  simp [inner, hv, sum_zero]

/-- An algebraic vector in the countable coordinate space, with a certified
    finite support bound. The cutoff is only used to compute scalar products. -/
structure FiniteSupport where
  cutoff : Nat
  entry : Nat → Rat
  vanishesAbove : ∀ k, cutoff ≤ k → entry k = 0

def finiteSupportInner (u v : FiniteSupport) : Rat :=
  sumFin (fun k : Fin u.cutoff => u.entry k * v.entry k)

def handle (i : Nat) : FiniteSupport where
  cutoff := i + 1
  entry k := if k = i then 1 else 0
  vanishesAbove k h := by
    have hk : k ≠ i := by omega
    simp [hk]

/-- Distinct labels of the unbounded handle sequence have zero overlap, and each
    label has unit norm under the actual finite-support dot product. -/
theorem countable_handle_orthonormal (i j : Nat) :
    finiteSupportInner (handle i) (handle j) = if i = j then 1 else 0 := by
  let top : Fin (i + 1) := ⟨i, by omega⟩
  have h (k : Fin (i + 1)) : (handle i).entry k * (handle j).entry k =
      (if k = top then (handle j).entry k else 0) := by
    by_cases hk : k = top
    · subst k; simp [top, handle, Rat.one_mul]
    · have hv : k.val ≠ i := fun he => hk (Fin.ext he)
      simp [handle, hk, hv, Rat.zero_mul]
  change sumFin (fun k : Fin (i + 1) => (handle i).entry k * (handle j).entry k) = _
  simp only [h, sum_pick]
  rfl

/-- For any finite injection into the countable labels, the synthesized vector
    reads back each coefficient at its own support coordinate. -/
theorem finite_handle_coordinates {m : Nat} (label : Fin m → Nat)
    (distinct : ∀ i j, label i = label j → i = j) (c : Vec m) (j : Fin m) :
    sumFin (fun i => c i * (handle (label i)).entry (label j)) = c j := by
  have h (i : Fin m) : c i * (handle (label i)).entry (label j) =
      (if i = j then c i else 0) := by
    by_cases he : i = j
    · subst i; simp [handle, Rat.mul_one]
    · have hl : label j ≠ label i := fun p => he (distinct i j p.symm)
      simp [handle, he, hl, Rat.mul_zero]
  simp only [h, sum_pick]

/-- Arbitrarily long finite selections from the same countable space have no
    nonzero null relation. -/
theorem countable_handles_no_finite_relation {m : Nat} (c : Vec m)
    (zeroCombination : ∀ k, sumFin (fun i => c i * (handle i.val).entry k) = 0) :
    ∀ i, c i = 0 := by
  intro i
  rw [← finite_handle_coordinates (fun j : Fin m => j.val) (fun _ _ h => Fin.ext h) c i]
  exact zeroCombination i.val

/-- In the countable finite-support model, every nonzero superposition on any
    finite set of distinct labels has strictly positive Gram squared norm. -/
theorem finite_handle_gram_positive {m : Nat} (label : Fin m → Nat)
    (distinct : ∀ i j, label i = label j → i = j) (c : Vec m) (nonzero : ∃ i, c i ≠ 0) :
    0 < sumFin (fun i => c i * sumFin (fun j =>
      c j * finiteSupportInner (handle (label i)) (handle (label j)))) := by
  have row (i : Fin m) : sumFin (fun j =>
      c j * finiteSupportInner (handle (label i)) (handle (label j))) = c i := by
    have entries (j : Fin m) : c j * finiteSupportInner (handle (label i)) (handle (label j)) =
        (if j = i then c j else 0) := by
      rw [countable_handle_orthonormal]
      by_cases h : j = i
      · subst j; simp [Rat.mul_one]
      · have hj : label i ≠ label j := fun e => h (distinct j i e.symm)
        simp [h, hj, Rat.mul_zero]
    simp only [entries, sum_pick]
  simp only [row]
  change 0 < inner c c
  have hn := norm_nonneg c
  obtain ⟨i, hi⟩ := nonzero
  have hnz : inner c c ≠ 0 := fun h => hi ((norm_zero_iff c).mp h i)
  grind

end SpatialTopologyAudit.Gram

namespace SpatialTopologyAudit.Gluing

abbrev Matrix (d : Nat) := Fin d → Fin d → Rat

def foldFin {S : Type} (empty : S) (add : S → S → S) :
    {n : Nat} → (Fin n → S) → S
  | 0, _ => empty
  | _ + 1, f => add (f 0) (foldFin empty add (fun i => f i.succ))

def transpose {d : Nat} (A : Matrix d) : Matrix d := fun i j => A j i
def mul {d : Nat} (A B : Matrix d) : Matrix d := fun i j => sumFin (fun k => A i k * B k j)
def trace {d : Nat} (A : Matrix d) : Rat := sumFin (fun i => A i i)
def tracePair {d : Nat} (A B : Matrix d) : Rat := trace (mul (transpose A) B)
def entryPair {d : Nat} (A B : Matrix d) : Rat := sumFin (fun i => sumFin (fun j => A i j * B i j))
def unitMatrix {d : Nat} (i j : Fin d) : Matrix d :=
  fun k l => if k = i then (if l = j then 1 else 0) else 0

theorem tracePair_eq_entryPair {d : Nat} (A B : Matrix d) : tracePair A B = entryPair A B :=
  commute_sums (fun j i => A i j * B i j)

private theorem entry_symm {d : Nat} (A B : Matrix d) : entryPair A B = entryPair B A := by
  simp only [entryPair, Rat.mul_comm]

private theorem entry_add {d : Nat} (A B C : Matrix d) :
    entryPair (fun i j => A i j + B i j) C = entryPair A C + entryPair B C := by
  simp only [entryPair, Rat.add_mul, sum_add]

private theorem entry_scale {d : Nat} (c : Rat) (A B : Matrix d) :
    entryPair (fun i j => c * A i j) B = c * entryPair A B := by
  simp only [entryPair, Rat.mul_assoc, ← mul_sum]

private theorem entry_sub {d : Nat} (A B C : Matrix d) :
    entryPair (fun i j => A i j - B i j) C = entryPair A C - entryPair B C := by
  have h : (fun i j => A i j - B i j) = (fun i j => A i j + (-1) * B i j) := by
    funext i j; grind
  rw [h, entry_add, entry_scale]
  grind

private theorem entry_zero {d : Nat} (B : Matrix d) :
    entryPair (fun _ _ => 0) B = 0 := by simp [entryPair, sum_zero]

private theorem entry_unit {d : Nat} (a b : Fin d) (B : Matrix d) :
    entryPair (unitMatrix a b) B = B a b := by
  unfold entryPair unitMatrix
  have row (i : Fin d) : sumFin (fun j => (if i = a then (if j = b then (1 : Rat) else 0) else 0) * B i j) =
      if i = a then B i b else 0 := by
    by_cases hi : i = a
    · simp only [hi, ite_true]
      have h (j : Fin d) : (if j = b then (1 : Rat) else 0) * B a j = (if j = b then B a j else 0) := by
        split <;> simp
      simp only [h, sum_pick]
    · simp [hi, sum_zero]
  simp only [row, sum_pick]

theorem matrix_unit_trace_overlap {d : Nat} (a b : Fin d) (B : Matrix d) :
    tracePair (unitMatrix a b) B = B a b :=
  (tracePair_eq_entryPair _ _).trans (entry_unit a b B)

/-- Only the overlap laws needed for finite contractions. No trace rule, completeness of
    the physical preparation space, or positive definiteness is assumed. -/
structure Preparations (d : Nat) (S : Type) where
  inner : S → S → Rat
  zero : S
  add : S → S → S
  sub : S → S → S
  scale : Rat → S → S
  symmetric : ∀ x y, inner x y = inner y x
  zero_left : ∀ y, inner zero y = 0
  add_left : ∀ x y z, inner (add x y) z = inner x z + inner y z
  sub_left : ∀ x y z, inner (sub x y) z = inner x z - inner y z
  scale_left : ∀ c x y, inner (scale c x) y = c * inner x y
  product : Fin d → Fin d → S
  orthonormal : ∀ i j k l, inner (product i j) (product k l) = unitMatrix i j k l

namespace Preparations
variable {d : Nat} {S : Type} (P : Preparations d S)

def entries (x : S) : Matrix d := fun i j => P.inner (P.product i j) x

def synthesize (A : Matrix d) : S :=
  foldFin P.zero P.add (fun i => foldFin P.zero P.add (fun j => P.scale (A i j) (P.product i j)))

def residual (x : S) : S := P.sub x (P.synthesize (P.entries x))

private theorem inner_fold {n : Nat} (f : Fin n → S) (y : S) :
    P.inner (foldFin P.zero P.add f) y = sumFin (fun i => P.inner (f i) y) := by
  induction n with
  | zero => exact P.zero_left y
  | succ n ih =>
    change P.inner (P.add (f 0) (foldFin P.zero P.add (fun i => f i.succ))) y =
      P.inner (f 0) y + sumFin (fun i : Fin n => P.inner (f i.succ) y)
    rw [P.add_left, ih]

private theorem synth_inner (A : Matrix d) (y : S) :
    P.inner (P.synthesize A) y = entryPair A (P.entries y) := by
  simp only [synthesize, inner_fold, P.scale_left, entries, entryPair]

private theorem entries_product (a b : Fin d) : P.entries (P.product a b) = unitMatrix a b := by
  funext i j
  exact (P.symmetric _ _).trans (P.orthonormal a b i j)

theorem synthesis_entries (A : Matrix d) : P.entries (P.synthesize A) = A := by
  funext i j
  change P.inner (P.product i j) (P.synthesize A) = _
  rw [P.symmetric, P.synth_inner, P.entries_product, entry_symm, entry_unit]

private theorem residual_inner (x y : S) :
    P.inner (P.residual x) y = P.inner x y - entryPair (P.entries x) (P.entries y) := by
  rw [residual, P.sub_left, P.synth_inner]

theorem residual_orthogonal_to_product_span (x : S) (A : Matrix d) :
    P.inner (P.residual x) (P.synthesize A) = 0 := by
  rw [P.residual_inner, P.synthesis_entries, P.symmetric x _, P.synth_inner, entry_symm A]
  grind

private theorem residual_pair (x y : S) :
    P.inner (P.residual x) (P.residual y) = P.inner x y - entryPair (P.entries x) (P.entries y) := by
  change P.inner (P.residual x) (P.sub y (P.synthesize (P.entries y))) = _
  rw [P.symmetric, P.sub_left, P.symmetric y, P.symmetric (P.synthesize _),
      P.residual_orthogonal_to_product_span, P.residual_inner]
  grind

theorem residual_norm_of_trace_gluing (x : S)
    (glue : P.inner x x = tracePair (P.entries x) (P.entries x)) :
    P.inner (P.residual x) (P.residual x) =
      tracePair (P.entries x) (P.entries x) - entryPair (P.entries x) (P.entries x) ∧
    P.inner (P.residual x) (P.residual x) = 0 := by
  rw [P.residual_pair, glue, tracePair_eq_entryPair]
  exact ⟨rfl, by grind⟩

private theorem inner_add_right (x y z : S) :
    P.inner x (P.add y z) = P.inner x y + P.inner x z := by
  rw [P.symmetric x, P.add_left, P.symmetric y, P.symmetric z]

private theorem read_add (x y : S) :
    P.entries (P.add x y) = (fun i j => P.entries x i j + P.entries y i j) := by
  funext i j
  exact P.inner_add_right _ _ _

private theorem entry_add_right (A B C : Matrix d) :
    entryPair A (fun i j => B i j + C i j) = entryPair A B + entryPair A C := by
  rw [entry_symm, entry_add, entry_symm B, entry_symm C]

/-- Polarization over the rationals recovers all cross overlaps from the diagonal tests. -/
theorem all_residual_norms_zero_iff_trace_gluing :
    (∀ x, P.inner (P.residual x) (P.residual x) = 0) ↔
    (∀ x y, P.inner x y = tracePair (P.entries x) (P.entries y)) := by
  constructor
  · intro h x y
    have hx := h x
    have hy := h y
    have hxy := h (P.add x y)
    rw [P.residual_pair] at hx hy hxy
    rw [P.add_left, P.inner_add_right, P.inner_add_right, P.symmetric y x, P.read_add,
        entry_add, entry_add_right, entry_add_right, entry_symm (P.entries y) (P.entries x)] at hxy
    rw [tracePair_eq_entryPair]
    grind
  · intro h x
    exact (P.residual_norm_of_trace_gluing x (h x x)).2

end Preparations
/-- An independent connected coordinate; disconnected products have coordinate zero. -/
def extended (d : Nat) (α : Rat) : Preparations d (Matrix d × Rat) where
  inner x y := entryPair x.1 y.1 + α * x.2 * y.2
  zero := (fun _ _ => 0, 0)
  add x y := (fun i j => x.1 i j + y.1 i j, x.2 + y.2)
  sub x y := (fun i j => x.1 i j - y.1 i j, x.2 - y.2)
  scale c x := (fun i j => c * x.1 i j, c * x.2)
  symmetric x y := by rw [entry_symm x.1 y.1]; grind
  zero_left y := by rw [entry_zero]; grind
  add_left x y z := by rw [entry_add]; grind
  sub_left x y z := by rw [entry_sub]; grind
  scale_left c x y := by rw [entry_scale]; grind
  product i j := (unitMatrix i j, 0)
  orthonormal i j k l := by rw [entry_unit]; simp [unitMatrix, eq_comm, Rat.add_zero]

private theorem extended_read {d : Nat} (α : Rat) (x : Matrix d × Rat) :
    (extended d α).entries x = x.1 := by
  funext i j
  change entryPair (unitMatrix i j) x.1 + α * 0 * x.2 = x.1 i j
  rw [entry_unit]
  grind

private theorem square_nonnegative (a : Rat) : 0 ≤ a * a := by
  by_cases h : 0 ≤ a
  · exact Rat.mul_nonneg h h
  · have hn : 0 ≤ -a := by grind
    have hs := Rat.mul_nonneg hn hn
    grind

private theorem sum_nonnegative {n : Nat} (f : Fin n → Rat) (h : ∀ i, 0 ≤ f i) : 0 ≤ sumFin f := by
  induction n with
  | zero => exact Rat.le_refl
  | succ n ih => exact Rat.add_nonneg (h 0) (ih (fun i => f i.succ) (fun i => h i.succ))

theorem extended_norm_nonnegative {d : Nat} {α : Rat} (h : 0 ≤ α) (x : Matrix d × Rat) :
    0 ≤ (extended d α).inner x x := by
  change 0 ≤ entryPair x.1 x.1 + α * x.2 * x.2
  rw [Rat.mul_assoc]
  exact Rat.add_nonneg (sum_nonnegative _ (fun i => sum_nonnegative _ (fun j =>
    square_nonnegative (x.1 i j)))) (Rat.mul_nonneg h (square_nonnegative x.2))

theorem connected_pair_excess {d : Nat} (α : Rat) (A B : Matrix d) :
    (extended d α).inner (A, 1) (B, 1) = tracePair A B + α := by
  change entryPair A B + α * 1 * 1 = _
  rw [tracePair_eq_entryPair, Rat.mul_one, Rat.mul_one]

theorem connected_residual_positive {d : Nat} {α : Rat} (h : 0 < α) (A : Matrix d) :
    let P := extended d α
    P.entries (A, 1) = A ∧
    (∀ B, P.inner (P.residual (A, 1)) (P.synthesize B) = 0) ∧
    P.inner (P.residual (A, 1)) (P.residual (A, 1)) = α ∧
    0 < P.inner (P.residual (A, 1)) (P.residual (A, 1)) := by
  dsimp only
  refine ⟨extended_read _ _, (extended d α).residual_orthogonal_to_product_span _, ?_⟩
  rw [Preparations.residual_pair, extended_read, connected_pair_excess, tracePair_eq_entryPair]
  exact ⟨by grind, by grind⟩

private theorem sum_zero_component {n : Nat} (f : Fin n → Rat) (nonneg : ∀ i, 0 ≤ f i)
    (zero : sumFin f = 0) (i : Fin n) : f i = 0 := by
  induction n with
  | zero => exact i.elim0
  | succ n ih =>
    change f 0 + sumFin (fun k : Fin n => f k.succ) = 0 at zero
    have hhead := nonneg 0
    have htail := sum_nonnegative _ (fun k : Fin n => nonneg k.succ)
    refine Fin.cases (by grind) (fun k => ?_) i
    exact ih (fun k => f k.succ) (fun k => nonneg k.succ) (by grind) k

private theorem square_sum_zero_iff {d : Nat} (A : Matrix d) :
    entryPair A A = 0 ↔ ∀ i j, A i j = 0 := by
  constructor
  · intro h i j
    have row := sum_zero_component _ (fun i => sum_nonnegative _ (fun j =>
      square_nonnegative (A i j))) h i
    have term := sum_zero_component _ (fun j => square_nonnegative (A i j)) row j
    exact (Rat.mul_eq_zero.mp term).elim id id
  · intro h
    simp [entryPair, h, sum_zero]

namespace Preparations
variable {d : Nat} {S : Type} (P : Preparations d S)

def NullDifference (x y : S) : Prop := P.inner (P.sub x y) (P.sub x y) = 0

private theorem read_sub (x y : S) :
    P.entries (P.sub x y) = (fun i j => P.entries x i j - P.entries y i j) := by
  funext i j
  change P.inner (P.product i j) (P.sub x y) = P.inner (P.product i j) x - P.inner (P.product i j) y
  rw [P.symmetric (P.product i j) _, P.sub_left, P.symmetric x, P.symmetric y]

theorem null_difference_iff_entries_eq
    (glue : ∀ x y, P.inner x y = tracePair (P.entries x) (P.entries y)) (x y : S) :
    P.NullDifference x y ↔ P.entries x = P.entries y := by
  unfold NullDifference
  rw [glue, tracePair_eq_entryPair, square_sum_zero_iff, P.read_sub]
  constructor
  · intro h
    funext i j
    have hij := h i j
    grind
  · intro h i j
    rw [h]
    grind

def physicalEntries (glue : ∀ x y, P.inner x y = tracePair (P.entries x) (P.entries y)) :
    Quot P.NullDifference → Matrix d :=
  Quot.lift P.entries (fun x y h => (P.null_difference_iff_entries_eq glue x y).mp h)

def classOfMatrix (A : Matrix d) : Quot P.NullDifference :=
  Quot.mk _ (P.synthesize A)

/-- In the finite rational-amplitude analogue of (5.74), the two explicit maps between
    preparations modulo null difference and two-index rational arrays are mutual inverses. -/
theorem quotient_matrix_inverse_laws
    (glue : ∀ x y, P.inner x y = tracePair (P.entries x) (P.entries y)) :
    (∀ k, P.classOfMatrix (P.physicalEntries glue k) = k) ∧
    (∀ A, P.physicalEntries glue (P.classOfMatrix A) = A) := by
  constructor
  · intro k
    refine Quot.inductionOn k (fun x => ?_)
    apply Quot.sound
    exact (P.null_difference_iff_entries_eq glue _ _).mpr (P.synthesis_entries _)
  · exact P.synthesis_entries

end Preparations

/-- At α = 0, the extended preparation model satisfies exact two-state trace gluing. -/
theorem extended_zero_glue {d : Nat} (x y : Matrix d × Rat) :
    (extended d 0).inner x y = tracePair ((extended d 0).entries x) ((extended d 0).entries y) := by
  rw [extended_read, extended_read, tracePair_eq_entryPair]
  change entryPair x.1 y.1 + 0 * x.2 * y.2 = entryPair x.1 y.1
  grind

/-- At α = 0, distinct preparation labels `(A, 0)` and `(A, 1)` have zero-norm difference and
    identify to the same class in the null quotient. -/
theorem extended_zero_distinct_labels_null_diff {d : Nat} (A : Matrix d) :
    ((A, (0 : Rat)) ≠ (A, (1 : Rat))) ∧
    (extended d 0).NullDifference (A, 0) (A, 1) ∧
    Quot.mk (extended d 0).NullDifference (A, 0) = Quot.mk (extended d 0).NullDifference (A, 1) := by
  have hneq : ((A, (0 : Rat)) ≠ (A, (1 : Rat))) := by
    intro h
    have h2 : (0 : Rat) = 1 := congrArg Prod.snd h
    exact absurd h2 (by decide)
  have hnull : (extended d 0).NullDifference (A, 0) (A, 1) := by
    rw [(extended d 0).null_difference_iff_entries_eq extended_zero_glue, extended_read, extended_read]
  exact ⟨hneq, hnull, Quot.sound hnull⟩

end SpatialTopologyAudit.Gluing

namespace SpatialTopologyAudit.Preparation

/-- A two-level boundary. Both copies start in the first charge sector. -/
abbrev Column := Fin 2 → Rat
abbrev Operator := Gluing.Matrix 2

def diag (x y : Rat) : Operator := fun i j =>
  if i = j then (if i = 0 then x else y) else 0

def diagonal (A : Operator) : Prop := ∃ x y : Rat, A = diag x y

def times (A B : Operator) : Operator := fun i j =>
  A i 0 * B 0 j + A i 1 * B 1 j

def applyTo (A : Operator) (v : Column) : Column := fun i =>
  A i 0 * v 0 + A i 1 * v 1

def ket (x y : Rat) : Column := fun i => if i = 0 then x else y
def outer (u v : Column) : Operator := fun i j => u i * v j

private theorem two (i : Fin 2) : i = 0 ∨ i = 1 := by omega

private theorem diag_add (a b c d : Rat) :
    (fun i j => diag a b i j + diag c d i j) = diag (a+c) (b+d) := by
  funext i j
  rcases two i with rfl | rfl <;> rcases two j with rfl | rfl <;> simp [diag] <;> grind

private theorem diag_mul (a b c d : Rat) :
    times (diag a b) (diag c d) = diag (a*c) (b*d) := by
  funext i j
  rcases two i with rfl | rfl <;> rcases two j with rfl | rfl <;> simp [times, diag] <;> grind

/-- The diagonal range contains the identity and is closed under the rational star-algebra operations. -/
theorem diagonal_algebra_closed (A B : Operator) (hA : diagonal A) (hB : diagonal B) (r : Rat) :
    diagonal (diag 1 1) ∧ diagonal (fun i j => A i j + B i j) ∧
    diagonal (fun i j => r * A i j) ∧ diagonal (times A B) ∧ diagonal (fun i j => A j i) := by
  obtain ⟨a,b,rfl⟩ := hA
  obtain ⟨c,d,rfl⟩ := hB
  refine ⟨⟨1,1,rfl⟩, ⟨_,_,diag_add ..⟩, ⟨r*a,r*b,?_⟩, ⟨_,_,diag_mul ..⟩, ⟨a,b,?_⟩⟩ <;>
    funext i j <;> rcases two i with rfl | rfl <;> rcases two j with rfl | rfl <;> simp [diag] <;> grind

/-- The projector onto level 0 is central in the preparation algebra and is not a scalar.
    The transition from level 1 to level 0 lies outside the algebra. -/
theorem proper_diagonal_algebra_has_nonscalar_central_projection :
    (fun i j => diag 1 0 j i) = diag 1 0 ∧ times (diag 1 0) (diag 1 0) = diag 1 0 ∧
    (∀ A, diagonal A → times (diag 1 0) A = times A (diag 1 0)) ∧
    (∀ c, diag 1 0 ≠ diag c c) ∧ ¬ diagonal (outer (ket 1 0) (ket 0 1)) := by
  refine ⟨?_, by simp [diag_mul], ?_, ?_, ?_⟩
  · funext i j
    rcases two i with rfl | rfl <;> rcases two j with rfl | rfl <;> rfl
  · intro A ⟨a,b,h⟩
    simp [h, diag_mul] <;> grind
  · intro c h
    have h0 := congrFun (congrFun h 0) 0
    have h1 := congrFun (congrFun h 1) 1
    simp [diag] at h0 h1
    grind
  · intro ⟨a,b,h⟩
    have := congrFun (congrFun h 0) 1
    simp [diag, outer, ket] at this

/-- Independent action on two copies of the first seed prepares a scalar multiple of E00. -/
private theorem product_in_sector (A B : Operator)
    (hA : diagonal A) (hB : diagonal B) :
    ∃ c, outer (applyTo A (ket 1 0)) (applyTo B (ket 1 0)) = diag c 0 := by
  obtain ⟨a,b,rfl⟩ := hA
  obtain ⟨c,d,rfl⟩ := hB
  refine ⟨a*c, ?_⟩
  funext i j
  rcases two i with rfl | rfl <;> rcases two j with rfl | rfl <;> simp [outer, applyTo, diag, ket] <;> grind

/-- Two independently prepared caps from the first seed give precisely the multiples of E00. -/
theorem first_sector_product_iff (T : Operator) :
    (∃ A B, diagonal A ∧ diagonal B ∧
      T = outer (applyTo A (ket 1 0)) (applyTo B (ket 1 0))) ↔ ∃ c, T = diag c 0 := by
  constructor
  · rintro ⟨A,B,hA,hB,rfl⟩
    exact product_in_sector A B hA hB
  · rintro ⟨c,rfl⟩
    refine ⟨diag c 0, diag 1 1, ⟨_,_,rfl⟩, ⟨_,_,rfl⟩, ?_⟩
    funext i j
    rcases two i with rfl | rfl <;> rcases two j with rfl | rfl <;> simp [outer, applyTo, diag, ket] <;> grind

/-- A finite sum of accessible product amplitudes, including arbitrary scalar weights. -/
def preparedSum (cs : List Rat) : Operator :=
  cs.foldr (fun c B i j => diag c 0 i j + B i j) (diag 0 0)

private theorem sum_diag (cs : List Rat) : preparedSum cs = diag cs.sum 0 := by
  induction cs with
  | nil => rfl
  | cons c cs ih =>
    change (fun i j => diag c 0 i j + preparedSum cs i j) = _
    rw [ih, diag_add]
    simp <;> grind

/-- A filling with overlap s on the accessible sector and unit amplitude in the other
    has residual E11 of norm squared one. Every finite preparable sum is orthogonal to E11. -/
theorem missing_sector_orthogonal_residual (s : Rat) (cs : List Rat) :
    (fun i j => diag s 1 i j - diag s 0 i j) = diag 0 1 ∧
    Gluing.tracePair (diag 0 1) (preparedSum cs) = 0 ∧ Gluing.tracePair (diag 0 1) (diag 0 1) = 1 ∧
    Gluing.tracePair (fun i j => diag s 1 i j - preparedSum cs i j)
       (fun i j => diag s 1 i j - preparedSum cs i j) = (s - cs.sum)^2 + 1 := by
  rw [sum_diag]
  refine ⟨?_, ?_, ?_, ?_⟩
  · funext i j
    rcases two i with rfl | rfl <;> rcases two j with rfl | rfl <;> simp [diag] <;> grind
  · simp [Gluing.tracePair, Gluing.trace, Gluing.mul, Gluing.transpose, sumFin, diag] <;> grind
  · simp [Gluing.tracePair, Gluing.trace, Gluing.mul, Gluing.transpose, sumFin, diag] <;> grind
  · simp [Gluing.tracePair, Gluing.trace, Gluing.mul, Gluing.transpose, sumFin, diag, Rat.pow_succ] <;> grind

/-- With a cyclic seed the very same proper algebra prepares every column at one boundary. -/
theorem diagonal_cyclic_seed_prepares_every_column (v : Column) :
    applyTo (diag (v 0) (v 1)) (ket 1 1) = v := by
  funext i
  rcases two i with rfl | rfl <;> simp [applyTo, diag, ket] <;> grind

end SpatialTopologyAudit.Preparation

namespace SpatialTopologyAudit.Pairing

/-- Sum over the levels numbered from zero up to, and excluding, the cutoff. -/
def sumBelow (f : Nat → Rat) : Nat → Rat
  | 0 => 0
  | n+1 => sumBelow f n + f n

private theorem sum_congr {n : Nat} {f g : Nat → Rat} (h : ∀ i, i < n → f i = g i) :
    sumBelow f n = sumBelow g n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    simp only [sumBelow, ih (fun i hi => h i (by omega)), h n (by omega)]

private theorem sum_constant (a : Rat) (n : Nat) :
    sumBelow (fun _ => a) n = (n : Rat) * a := by
  induction n with
  | zero => simp [sumBelow]
  | succ n ih => simp only [sumBelow, ih, Rat.natCast_add]; grind

private theorem sum_single (i d : Nat) (c : Rat) :
    sumBelow (fun j => if i = j then c else 0) d = if i < d then c else 0 := by
  induction d with
  | zero => simp [sumBelow]
  | succ d ih =>
    simp only [sumBelow, ih]
    split <;> split <;> split <;> first | grind | omega

private theorem cancel_right {x y z : Rat} (hz : z ≠ 0) (h : x*z = y*z) : x=y := by
  simpa only [Rat.mul_div_cancel hz] using congrArg (· / z) h

/-- Scaling both factors of a boundary contraction multiplies it by c². -/
private theorem scaled_product {d : Nat} (c : Rat) (A B : Gluing.Matrix d) (i j : Fin d) :
    Gluing.mul (fun r k => c * A r k) (fun k s => c * B k s) i j =
      (c*c) * Gluing.mul A B i j := by
  unfold Gluing.mul
  rw [mul_sum]
  congr 1
  funext k
  grind

/-- Both reduced matrices for cU in any rational orthonormal basis, assuming
    the row and column orthogonality equations for U. -/
theorem scaled_orthogonal_cap_marginals {d : Nat} (U : Gluing.Matrix d) (c : Rat)
    (rows : ∀ i j, Gluing.mul U (Gluing.transpose U) i j = if i = j then 1 else 0)
    (cols : ∀ i j, Gluing.mul (Gluing.transpose U) U i j = if i = j then 1 else 0) :
    let C : Gluing.Matrix d := fun i j => c * U i j
    ∀ i j, Gluing.mul C (Gluing.transpose C) i j = (if i = j then c*c else 0) ∧
      Gluing.mul (Gluing.transpose C) C i j = (if i = j then c*c else 0) := by
  intro C i j
  change Gluing.mul (fun r k => c * U r k) (fun k s => c * Gluing.transpose U k s) i j = _ ∧
    Gluing.mul (fun r k => c * Gluing.transpose U r k) (fun k s => c * U k s) i j = _
  rw [scaled_product, scaled_product, rows, cols]
  by_cases h : i = j <;> simp [h]

/-- Coefficients of c U after using the U-transformed basis on one cap. -/
def areaEntry (c : Rat) (i j : Nat) : Rat := if i = j then c else 0

/-- The unnormalized matrix of the marginal obtained by tracing the other cap. -/
def marginal (d : Nat) (c : Rat) (i k : Nat) : Rat :=
  sumBelow (fun j => areaEntry c i j * areaEntry c k j) d

/-- Entrywise contraction gives the full marginal, including vanishing off-diagonal entries. -/
theorem area_marginal_entries (d : Nat) (c : Rat) {i : Nat} (hi : i < d) (k : Nat) :
    marginal d c i k = if i = k then c * c else 0 := by
  unfold marginal
  have h : sumBelow (fun j => areaEntry c i j * areaEntry c k j) d =
      sumBelow (fun j => if i = j then (if i = k then c*c else 0) else 0) d := by
    apply sum_congr
    intro j _
    by_cases hij : i = j <;> by_cases hik : i = k <;> simp_all [areaEntry] <;> grind
  simp [h, sum_single, hi]

def areaNorm (d : Nat) (c : Rat) : Rat := sumBelow (fun i => marginal d c i i) d

theorem area_squared_norm (d : Nat) (c : Rat) : areaNorm d c = (d : Rat) * (c * c) := by
  unfold areaNorm
  rw [← sum_constant (c*c) d]
  apply sum_congr
  intro i hi
  simp [area_marginal_entries d c hi]

theorem normalized_area_marginal (d : Nat) {c : Rat} (hc : c ≠ 0) {i : Nat} (hi : i < d)
    (k : Nat) : marginal d c i k / areaNorm d c = if i = k then 1 / (d : Rat) else 0 := by
  have hd : 0 < (d : Rat) := Rat.natCast_pos.mpr (by omega)
  have hcc : c*c ≠ 0 := by simp [Rat.mul_eq_zero, hc]
  have hnorm : (d : Rat) * (c*c) ≠ 0 := by simp [Rat.mul_eq_zero, Rat.ne_of_gt hd, hc]
  rw [area_squared_norm, area_marginal_entries d c hi]
  split
  · have hu := Rat.div_mul_cancel (a := (1 : Rat)) (Rat.ne_of_gt hd)
    have hv := Rat.div_mul_cancel (a := c*c) hnorm
    apply cancel_right hnorm
    rw [hv, ← Rat.mul_assoc, hu, Rat.one_mul]
  · simp [Rat.div_def]

/-- Diagonal amplitude, with t standing for exp(-b omega), where b = hbar beta_R / 2 (Sec. 5.4, p. 50). -/
def amplitude (t : Rat) (n : Nat) : Rat := t^n

/-- Squared norm on the levels 0,...,N. -/
def thermalNorm (t : Rat) (N : Nat) : Rat :=
  sumBelow (fun k => amplitude t k * amplitude t k) (N+1)

/-- Matrix element of the pair annihilator on the same truncated state:
    |k+1,k+1> maps to (k+1)|k,k>. -/
def pairNumerator (t : Rat) (N : Nat) : Rat :=
  sumBelow (fun k => ((k+1 : Nat) : Rat) * amplitude t k * amplitude t (k+1)) N

private theorem amplitude_square (t : Rat) (n : Nat) :
    amplitude t n * amplitude t n = (t*t)^n := by
  induction n with
  | zero => simp [amplitude]
  | succ n ih =>
    change (t^(n+1))*(t^(n+1)) = (t*t)^(n+1)
    rw [Rat.pow_succ, Rat.pow_succ]
    change t^n * t^n = (t*t)^n at ih
    grind

theorem adjacent_squared_weights (t : Rat) (n : Nat) :
    amplitude t (n+1) * amplitude t (n+1) =
      (t*t) * (amplitude t n * amplitude t n) := by
  rw [amplitude_square, amplitude_square, Rat.pow_succ]
  grind

private theorem norm_step (t : Rat) (n : Nat) :
    thermalNorm t (n+1) = thermalNorm t n + (t*t)^(n+1) := by
  exact congrArg (_ + ·) (amplitude_square t (n+1))

private theorem pair_step (t : Rat) (n : Nat) :
    pairNumerator t (n+1) = pairNumerator t n + ((n : Rat)+1)*t*(t*t)^n := by
  have h := amplitude_square t n
  change t^n*t^n = (t*t)^n at h
  simp only [pairNumerator, sumBelow, amplitude, Rat.pow_succ, Rat.natCast_add]
  grind

private theorem thermal_norm_telescopes (t : Rat) (n : Nat) :
    thermalNorm t n * (1-t*t) = 1 - (t*t)^(n+1) := by
  induction n with
  | zero => simp [thermalNorm, sumBelow, amplitude, Rat.pow_succ]; grind
  | succ n ih => rw [norm_step, Rat.pow_succ (t*t) (n+1)]; grind

theorem thermal_norm_closed_form {t : Rat} (ht : t*t < 1) (n : Nat) :
    thermalNorm t n = (1-(t*t)^(n+1)) / (1-t*t) := by
  rw [← thermal_norm_telescopes, Rat.mul_div_cancel (by grind)]

private theorem norm_ge_one (t : Rat) (ht : 0 < t) (n : Nat) : 1 ≤ thermalNorm t n := by
  induction n with
  | zero => simp [thermalNorm, sumBelow, amplitude]; grind
  | succ n ih =>
    rw [norm_step]
    have hp := Rat.pow_pos (n := n+1) (Rat.mul_pos ht ht)
    grind

private theorem pair_telescopes (t : Rat) (n : Nat) :
    (1-t*t)*pairNumerator t n = t*thermalNorm t n - ((n : Rat)+1)*t*(t*t)^n := by
  induction n with
  | zero => simp [pairNumerator, thermalNorm, sumBelow, amplitude]; grind
  | succ n ih =>
    rw [pair_step, norm_step, Rat.pow_succ, Rat.natCast_add]
    grind

/-- Difference from the infinite geometric ratio is an explicit last-level term. -/
theorem cutoff_pair_ratio_defect {t : Rat} (ht : 0 < t) (ht1 : t < 1) (N : Nat) :
    t/(1-t*t) - pairNumerator t N / thermalNorm t N =
      ((N : Rat)+1)*t*(t*t)^N / ((1-t*t)*thermalNorm t N) := by
  have hr := Rat.mul_lt_mul_of_pos_left ht1 ht
  have ha : 0 < 1-t*t := by grind
  have hb := norm_ge_one t ht N
  have hc := Rat.mul_pos ha (show 0 < thermalNorm t N by grind)
  have h1 := Rat.div_mul_cancel (a := t) (Rat.ne_of_gt ha)
  have h2 := Rat.div_mul_cancel (a := pairNumerator t N) (Rat.ne_of_gt (show 0 < thermalNorm t N by grind))
  have h3 := Rat.div_mul_cancel (a := ((N : Rat)+1)*t*(t*t)^N) (Rat.ne_of_gt hc)
  have h4 := pair_telescopes t N
  apply cancel_right (Rat.ne_of_gt hc)
  rw [h3]
  calc
    _ = (t/(1-t*t)*(1-t*t))*thermalNorm t N - (1-t*t)*(pairNumerator t N / thermalNorm t N * thermalNorm t N) := by grind
    _ = _ := by rw [h1,h2]; grind

/-- Bound the last geometric weight by the mean of the preceding weights. -/
private theorem last_weight (t : Rat) (ht : 0 < t) (h1 : t < 1) (n : Nat) :
    ((n : Rat)+1)*t^n*(1-t) ≤ 1 - t^(n+1) := by
  induction n with
  | zero => simp [Rat.pow_succ]; grind
  | succ n ih =>
    have hn : 0 < (n : Rat)+1 := by have := Rat.natCast_nonneg (a := n); grind
    have hA := Rat.mul_pos (Rat.mul_pos hn (Rat.pow_pos (n := n) ht)) (show 0 < 1-t by grind)
    have hscale := Rat.mul_lt_mul_of_pos_left h1 hA
    rw [Rat.natCast_add, Rat.pow_succ t (n+1), Rat.pow_succ]
    rw [Rat.pow_succ] at ih
    grind

/-- On 0 < t < 1 the omitted top-level term is positive, with an explicit O(1/(N+1))
    rational error bound. -/
theorem cutoff_pair_error_bound {t : Rat} (ht : 0 < t) (h1 : t < 1) (N : Nat) :
    let err := t/(1-t*t) - pairNumerator t N / thermalNorm t N
    0 < err ∧ err ≤ (t / ((1-t*t)*(1-t)*(1-t))) / ((N : Rat)+1) := by
  dsimp only
  rw [cutoff_pair_ratio_defect ht h1]
  let A := ((N : Rat)+1)*t^N*(1-t)
  have hn : 0 < (N : Rat)+1 := by have := Rat.natCast_nonneg (a := N); grind
  have hton : 0 < t^N := Rat.pow_pos ht
  have hdiff : 0 < 1-t := by grind
  have hapos : 0 < A := Rat.mul_pos (Rat.mul_pos hn hton) hdiff
  have hlast := last_weight t ht h1 N
  have hp := Rat.pow_pos (n := N+1) ht
  have halt : A < 1 := by dsimp [A]; grind
  have hsq := Rat.mul_lt_mul_of_pos_left halt hapos
  have hsq1 : A*A ≤ 1 := by grind
  have hsqt := Rat.mul_le_mul_of_nonneg_left hsq1 (Rat.le_of_lt ht)
  have hr := Rat.mul_lt_mul_of_pos_left h1 ht
  have hroom : 0 < 1-t*t := by grind
  have hz := norm_ge_one t ht N
  have hzpos : 0 < thermalNorm t N := by grind
  have hden := Rat.mul_pos hroom hzpos
  have hp2 := Rat.pow_pos (n := N) (Rat.mul_pos ht ht)
  have width := Rat.mul_pos (Rat.mul_pos hroom hdiff) hdiff
  constructor
  · apply (Rat.lt_div_iff hden).mpr
    have := Rat.mul_pos (Rat.mul_pos hn ht) hp2
    grind
  · let v := ((N : Rat)+1)*t*(t*t)^N / ((1-t*t)*thermalNorm t N)
    have heq : v * ((1-t*t)*thermalNorm t N) = ((N : Rat)+1)*t*(t*t)^N :=
      Rat.div_mul_cancel (Rat.ne_of_gt hden)
    have hvpos : 0 < v := (Rat.lt_div_iff hden).mpr (by
      have := Rat.mul_pos (Rat.mul_pos hn ht) hp2
      grind)
    change v ≤ _
    apply Rat.le_of_mul_le_mul_right (c := ((N : Rat)+1)) (hc := hn)
    rw [Rat.div_mul_cancel (Rat.ne_of_gt hn)]
    apply Rat.le_of_mul_le_mul_right (c := ((1-t*t)*(1-t)*(1-t))) (hc := width)
    rw [Rat.div_mul_cancel (Rat.ne_of_gt width)]
    have heq2 := congrArg (· * (((N : Rat)+1)*(1-t)*(1-t))) heq
    have hpow := amplitude_square t N
    change t^N * t^N = (t*t)^N at hpow
    have heq3 : v * ((N : Rat)+1) * ((1-t*t)*(1-t)*(1-t)) * thermalNorm t N = t*(A*A) := by
      dsimp only [A]
      rw [← hpow] at heq2
      grind
    have hvscale := Rat.mul_pos (Rat.mul_pos hvpos hn) width
    have hmon := Rat.mul_le_mul_of_nonneg_left hz (Rat.le_of_lt hvscale)
    grind

/-- Rational epsilon convergence of the normalized pair-annihilation expectation.
    No operator limits or real exponential functions enter the statement. -/
theorem cutoff_pair_ratio_converges {t : Rat} (ht : 0 < t) (h1 : t < 1) :
    ∀ ε : Rat, 0 < ε → ∃ K : Nat, ∀ N : Nat, K ≤ N →
      0 < t/(1-t*t) - pairNumerator t N / thermalNorm t N ∧
      t/(1-t*t) - pairNumerator t N / thermalNorm t N < ε := by
  intro ε hε
  let C := t / ((1-t*t)*(1-t)*(1-t))
  let K := ((C/ε).floor + 1).toNat
  have hf := Rat.lt_floor_add_one (C/ε)
  have hk : (C/ε).floor + 1 ≤ (K : Int) := by dsimp [K]; omega
  have hkr := Rat.intCast_le_intCast.mpr hk
  rw [Rat.intCast_natCast, Rat.intCast_add] at hkr
  refine ⟨K, ?_⟩
  intro N hN
  have hcmp := Rat.natCast_le_natCast.mpr hN
  have hcut : C/ε < (N : Rat)+1 := by grind
  have hsmall := (Rat.div_lt_iff hε).mp hcut
  have hpos : 0 < (N : Rat)+1 := by have := Rat.natCast_nonneg (a := N); grind
  have htarget : C/((N : Rat)+1) < ε := (Rat.div_lt_iff hpos).mpr (by grind)
  obtain ⟨hlo,hup⟩ := cutoff_pair_error_bound ht h1 N
  exact ⟨hlo, by dsimp only [C] at htarget; grind⟩

end SpatialTopologyAudit.Pairing
