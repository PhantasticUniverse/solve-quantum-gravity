-- SPDX-License-Identifier: MIT
import Init

/-! Odd oscillator energies in units of the uniform frequency floor. -/

namespace FibonacciCollapse

abbrev Occupied := Nat × List Nat

def entries (x : Occupied) := x.1 :: x.2

def addMode (x : Occupied) : Occupied := (0, entries x)

def raiseFirst (x : Occupied) : Occupied := (x.1+1, x.2)

/-- Nonempty occupation vectors of *all* lengths. The two recursive branches
prepend a ground mode (cost one) or raise the first mode (cost two). -/
def occupied : Nat → List Occupied
  | 0 => []
  | 1 => [(0, [])]
  | b+2 => (0, []) :: ((occupied (b+1)).map addMode ++ (occupied b).map raiseFirst)

def cost : List Nat → Nat
  | [] => 0
  | n :: ns => 2*n+1+cost ns

private theorem length_le_cost (v : List Nat) : v.length ≤ cost v := by
  induction v with
  | nil => decide
  | cons n v ih => simp [cost]; omega

private theorem twoStep {P : Nat → Prop} (zero : P 0) (one : P 1)
    (more : ∀ n, P n → P (n+1) → P (n+2)) : ∀ n, P n
  | 0 => zero
  | 1 => one
  | n+2 => more n (twoStep zero one more n) (twoStep zero one more (n+1))

theorem occupied_spec (b : Nat) (x : Occupied) :
    x ∈ occupied b ↔ cost (entries x) ≤ b := by
  induction b using twoStep generalizing x with
  | zero => simp [occupied, entries, cost]
  | one =>
    rcases x with ⟨n, xs⟩
    cases xs <;> simp [occupied, entries, cost] <;> omega
  | more b h₀ h₁ =>
    rcases x with ⟨n, xs⟩
    cases n with
    | zero =>
      cases xs with
      | nil => simp [occupied, entries, cost]
      | cons m ms =>
        simp [occupied, List.mem_map, addMode, entries, raiseFirst, h₁, cost]
        omega
    | succ n =>
      simp [occupied, List.mem_map, addMode, entries, raiseFirst, h₀, cost]
      omega

theorem occupied_nodup (b : Nat) : (occupied b).Nodup := by
  induction b using twoStep with
  | zero => decide
  | one => decide
  | more b h₀ h₁ =>
    rw [occupied, List.nodup_cons, List.nodup_append]
    constructor
    · simp [List.mem_map, addMode, entries, raiseFirst]
    refine ⟨?_, ?_, ?_⟩
    · exact List.pairwise_map.mpr (h₁.imp (by intro a z h e; apply h; simpa [addMode, entries, Prod.ext_iff] using e))
    · exact List.pairwise_map.mpr (h₀.imp (by intro a z h e; apply h; simpa [raiseFirst, Prod.ext_iff] using e))
    · simp [List.mem_map, addMode, raiseFirst]; omega

def vectors (b : Nat) : List (List Nat) := [] :: (occupied b).map entries

theorem vectors_spec (b : Nat) (v : List Nat) : v ∈ vectors b ↔ cost v ≤ b := by
  cases v with
  | nil => simp [vectors, cost]
  | cons n ns => simp [vectors, List.mem_map, entries, occupied_spec]

theorem vectors_nodup (b : Nat) : (vectors b).Nodup := by
  rw [vectors, List.nodup_cons]
  constructor
  · simp [List.mem_map, entries]
  · exact List.pairwise_map.mpr ((occupied_nodup b).imp (by intro a z h e; apply h; simpa [entries, Prod.ext_iff] using e))

def tuples (n b : Nat) := (vectors b).filter fun v => v.length == n

theorem tuple_spec {n b : Nat} (v : Fin n → Nat) :
    List.ofFn v ∈ tuples n b ↔ cost (List.ofFn v) ≤ b := by
  simp [tuples, vectors_spec]

/-- Conversely each enumerated list is the coordinate list of a unique tuple
of the stated arity. Equality of coordinate lists implies pointwise equality. -/
theorem tuple_representation {n b : Nat} {v : List Nat} (hv : v ∈ tuples n b) :
    ∃ f : Fin n → Nat, List.ofFn f = v ∧ ∀ g : Fin n → Nat, List.ofFn g = v → g = f := by
  have hn : v.length = n := by simpa [tuples] using (List.mem_filter.mp hv).2
  subst n
  refine ⟨fun i => v[i.val], List.ofFn_getElem, ?_⟩
  intro g hg
  funext i
  have eq := congrArg (fun l : List Nat => l[i.val]?) hg
  simpa [List.getElem?_ofFn, i.isLt] using eq

theorem tuples_nodup (n b : Nat) : (tuples n b).Nodup :=
  (vectors_nodup b).sublist List.filter_sublist

def oddCount (n b : Nat) := (tuples n b).length

theorem oddCount_eq_zero_of_lt {n b : Nat} (h : b < n) : oddCount n b = 0 := by
  suffices tuples n b = [] by simp [oddCount, this]
  apply List.eq_nil_iff_forall_not_mem.mpr
  intro v hv
  simp [tuples, vectors_spec] at hv
  have := length_le_cost v
  omega

def fib : Nat → Nat
  | 0 => 0
  | 1 => 1
  | n+2 => fib (n+1) + fib n

private theorem total (b : Nat) : (occupied b).length+1 = fib (b+2) := by
  induction b using twoStep with
  | zero => rfl
  | one => rfl
  | more n h₀ h₁ =>
    rw [fib, occupied]
    change (List.length _ + 1) = fib (n+1+2) + fib (n+2)
    simp only [List.length_cons, List.length_append, List.length_map]
    omega

def prefixSum (f : Nat → Nat) : Nat → Nat
  | 0 => 0
  | n+1 => prefixSum f n + f n

private theorem partition_length (vs : List (List Nat)) (n : Nat) :
    prefixSum (fun k => (vs.filter fun v => v.length == k).length) n =
    (vs.filter fun v => decide (v.length < n)).length := by
  induction n with
  | zero => simp only [prefixSum, Nat.not_lt_zero, decide_false]; induction vs <;> simp_all
  | succ n ih =>
    rw [prefixSum, ih]
    clear ih
    induction vs with
    | nil => simp
    | cons v vs hi =>
      by_cases h : v.length < n
      · simp [h, Nat.ne_of_lt h, Nat.lt_succ_of_lt h]; omega
      · by_cases he : v.length = n
        · simp [he]; omega
        · have hn : ¬v.length < n+1 := by omega
          simp [h, he, hn, hi]

theorem sum_oddCount_eq_fib (b : Nat) :
    prefixSum (fun n => oddCount n b) (b+1) = fib (b+2) := by
  unfold oddCount tuples
  rw [partition_length, List.filter_eq_self.mpr]
  · simpa [vectors] using total b
  · intro v hv
    have := (vectors_spec b v).mp hv
    have := length_le_cost v
    simp; omega

theorem oddCount_le_fib_sub_one {n : Nat} (hn : 1 ≤ n) (b : Nat) :
    oddCount n b ≤ fib (b+2)-1 := by
  have hn' : 0 ≠ n := by omega
  unfold oddCount tuples vectors
  simp [hn']
  have h := List.length_filter_le (fun v : List Nat => v.length == n) ((occupied b).map entries)
  simp only [List.length_map] at h
  have := total b
  omega

def weightedCost (ν : Nat → Nat) : List Nat → Nat
  | [] => 0
  | n :: ns => ν 0 * (2*n+1) + weightedCost (fun i => ν (i+1)) ns

private theorem floor_cost (v : List Nat) (c : Nat) (ν : Nat → Nat)
    (h : ∀ i < v.length, c ≤ ν i) : c * cost v ≤ weightedCost ν v := by
  induction v generalizing ν with
  | nil => simp [cost, weightedCost]
  | cons n ns ih =>
    have h₀ := h 0 (by simp)
    have h₁ := ih (fun i => ν (i+1)) (by intro i hi; apply h; simp; omega)
    rw [cost, weightedCost, Nat.mul_add]
    exact Nat.add_le_add (Nat.mul_le_mul_right _ h₀) h₁

def weightedTuples (ν : Nat → Nat) (n budget : Nat) :=
  (tuples n budget).filter fun v => decide (weightedCost ν v ≤ budget)

theorem weighted_tuple_spec (ν : Nat → Nat) {n budget : Nat} (v : Fin n → Nat)
    (hν : ∀ i < n, 1 ≤ ν i) :
    List.ofFn v ∈ weightedTuples ν n budget ↔ weightedCost ν (List.ofFn v) ≤ budget := by
  have hf := floor_cost (List.ofFn v) 1 ν (by simpa using hν)
  simp [weightedTuples, tuple_spec]
  omega

theorem weighted_gap {c n budget : Nat} (ν : Nat → Nat) (hc : 1 ≤ c)
    (hν : ∀ i < n, c ≤ ν i) :
    (weightedTuples ν n budget).length ≤ oddCount n (budget/c) := by
  apply List.Nodup.length_le_of_subset
  · exact (vectors_nodup budget).sublist (List.filter_sublist.trans List.filter_sublist)
  · intro v hv
    simp [weightedTuples, tuples, vectors_spec] at hv
    have hf := floor_cost v c ν (by simpa [hv.2.2] using hν)
    simp [tuples, vectors_spec, hv.2.2]
    apply (Nat.le_div_iff_mul_le (by omega : 0 < c)).2
    rw [Nat.mul_comm]
    omega

theorem weighted_fib_bound {c n budget : Nat} (ν : Nat → Nat) (hc : 1 ≤ c)
    (hn : 1 ≤ n) (hν : ∀ i < n, c ≤ ν i) :
    (weightedTuples ν n budget).length ≤ fib (budget/c+2)-1 :=
  Nat.le_trans (weighted_gap ν hc hν) (oddCount_le_fib_sub_one hn _)

theorem weighted_collapse {c n budget : Nat} (ν : Nat → Nat) (hc : 1 ≤ c)
    (hν : ∀ i < n, c ≤ ν i) (hn : budget/c < n) :
    (weightedTuples ν n budget).length = 0 := by
  have := weighted_gap (budget := budget) ν hc hν
  rw [oddCount_eq_zero_of_lt hn] at this
  omega

end FibonacciCollapse
