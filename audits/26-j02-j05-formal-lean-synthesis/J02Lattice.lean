-- SPDX-License-Identifier: MIT
import Init.Data.Rat.Lemmas
import Init.Grind.Ordered.Rat

/-! Audit 24, Part II. A cut contains the first n complete cycles and a finite
Boolean mask on subsequent cycles. Prefixes form a cofinal base. The numerical
interface records the finite-cut identities used in the Hilbert-space argument. -/
namespace J02

structure Reading where
  trace : Rat
  regularMass : Rat
  moment : Rat
  amplitude : Rat

/-- rankAt counts states on the first n cycles below the closed threshold.
For a cut P, the two compression statistics are the trace and the order-r
trace moment of SPWPS. Once the prefix rank has stabilized, P is the
identity on the window. There the nonzero projection S and the weight
floor give Tr(SWS) ≥ floorWeight · rank(S) > 0. The terminality law
expresses that extending a projection without gaining rank leaves it
unchanged. The last field is the canonical uncut stipulation. -/
structure Model where
  level : Rat
  rankAt : Rat → Nat → Nat
  cut : Nat → List Bool → Reading
  uncut : Rat
  floorWeight : Rat
  order : Nat
  order_ge : 2 ≤ order
  floor_pos : 0 < floorWeight
  rank_mono : ∀ {i j}, i ≤ j → rankAt level i ≤ rankAt level j
  weight_lower : ∀ n e, floorWeight * (rankAt level n : Rat) ≤ (cut n e).trace
  weight_upper : ∀ n (e : List Bool), (cut n e).trace ≤ (rankAt level (n+e.length) : Rat)
  terminal_mass_pos : ∀ n, (∀ k, n ≤ k → rankAt level k = rankAt level n) →
    0 < (cut n []).regularMass
  moment_pos : ∀ n e, 0 < (cut n e).regularMass → 0 < (cut n e).moment
  contraction : ∀ n e, (cut n e).moment ≤ (cut n e).regularMass
  same_projection : ∀ n k (e : List Bool), n ≤ k →
    rankAt level (k+e.length) = rankAt level n → cut k e = cut n []
  canonical : ∀ n, (∀ k, n ≤ k → rankAt level k = rankAt level n) →
    (cut n []).amplitude = uncut

def F (m : Model) := ∃ d, ∀ n, m.rankAt m.level n ≤ d

def A01i (m : Model) := ∃ b : Rat, ∀ n e, (m.cut n e).trace ≤ b

def A01ii (m : Model) := ∀ ε : Rat, 0 < ε → ∃ k, ∀ n e, k ≤ n →
  -ε < (m.cut n e).amplitude - m.uncut ∧ (m.cut n e).amplitude - m.uncut < ε

/-- Positive capture and conditional moment floors on a cofinal subnet.
Positivity of the compressed mass excludes the undefined zero denominator. -/
def A02 (m : Model) := ∃ f h : Rat, 0 < f ∧ 0 < h ∧ ∀ k, ∃ n e, k ≤ n ∧
  0 < (m.cut n e).regularMass ∧ f*(m.cut n e).trace ≤ (m.cut n e).regularMass ∧
  h*(m.cut n e).regularMass^m.order ≤ (m.cut n e).moment

/-- Eigenvalue form of the lower-semibounded compact-resolvent comparator.
A sorted ladder diverges to positive infinity. Min–max bounds its kth
eigenvalue for every k below the finite-section window rank. -/
def A03 (m : Model) := ∃ (a b : Rat) (h : Nat → Rat), 0 < a ∧
  (∀ i j, i ≤ j → h i ≤ h j) ∧ (∀ t : Rat, ∃ k, ∀ j, k ≤ j → t < h j) ∧
  ∀ L n k, k < m.rankAt L n → a*h k ≤ L+b

private theorem nat_above (x : Rat) : ∃ n : Nat, x < (n : Rat) := by
  refine ⟨x.floor.toNat+1, ?_⟩
  rw [← Rat.intCast_natCast, ← Rat.floor_lt_iff]
  omega

private theorem bounded_max (r : Nat → Nat) (b : Nat) (hb : ∀ n, r n ≤ b) :
    ∃ i, ∀ j, r j ≤ r i := by
  induction b with
  | zero => exact ⟨0, fun j => by have := hb j; omega⟩
  | succ b ih =>
    by_cases ht : ∃ i, r i = b+1
    · obtain ⟨i, hi⟩ := ht
      exact ⟨i, fun j => hi ▸ hb j⟩
    · apply ih
      intro j
      have := hb j
      have hh : r j ≠ b+1 := fun h => ht ⟨j,h⟩
      omega

theorem f_to_i {m : Model} (hf : F m) : A01i m := by
  obtain ⟨d, hd⟩ := hf
  exact ⟨d, fun n e => Rat.le_trans (m.weight_upper n e) (Rat.natCast_le_natCast.mpr (hd _))⟩

theorem i_to_f {m : Model} (hi : A01i m) : F m := by
  obtain ⟨b, hb⟩ := hi
  obtain ⟨d, hd⟩ := nat_above (b/m.floorWeight)
  refine ⟨d, fun n => Rat.natCast_le_natCast.mp ?_⟩
  have h := Rat.le_trans (m.weight_lower n []) (hb n [])
  have h1 := Rat.div_mul_cancel (a := b) (Rat.ne_of_gt m.floor_pos)
  have h2 := Rat.mul_lt_mul_of_pos_right hd m.floor_pos
  apply Rat.le_of_lt
  apply Rat.lt_of_mul_lt_mul_right (c := m.floorWeight) _ (Rat.le_of_lt m.floor_pos)
  grind

theorem f_to_ii {m : Model} (hf : F m) : A01ii m := by
  obtain ⟨d, hd⟩ := hf
  obtain ⟨i, hi⟩ := bounded_max _ d hd
  have terminal : ∀ k, i ≤ k → m.rankAt m.level k = m.rankAt m.level i :=
    fun k hk => Nat.le_antisymm (hi k) (m.rank_mono hk)
  intro ε hε
  refine ⟨i, fun n e hn => ?_⟩
  rw [m.same_projection i n e hn (terminal _ (by omega)), m.canonical i terminal]
  grind

private theorem div_pos {x y : Rat} (hx : 0 < x) (hy : 0 < y) : 0 < x/y := by
  apply Rat.lt_of_mul_lt_mul_right (c := y) _ (Rat.le_of_lt hy)
  rw [Rat.zero_mul, Rat.div_mul_cancel (Rat.ne_of_gt hy)]
  exact hx

theorem f_to_a02 {m : Model} (hf : F m) : A02 m := by
  obtain ⟨d, hd⟩ := hf
  obtain ⟨s, hmax⟩ := bounded_max _ d hd
  have terminal (k : Nat) (hk : s ≤ k) : m.rankAt m.level k = m.rankAt m.level s :=
    Nat.le_antisymm (hmax k) (m.rank_mono hk)
  have hm := m.terminal_mass_pos s terminal
  have hp := m.moment_pos s [] hm
  let z := (m.cut s []).trace
  let u := (m.cut s []).regularMass
  let p := (m.cut s []).moment
  have hz : 0 ≤ z := Rat.le_trans (Rat.mul_nonneg (Rat.le_of_lt m.floor_pos) Rat.natCast_nonneg) (m.weight_lower s [])
  have hz1 : 0 < z+1 := by grind
  have hu : 0 < u^m.order := Rat.pow_pos hm
  refine ⟨u/(z+1), p/u^m.order, div_pos hm hz1, div_pos hp hu, fun k => ?_⟩
  let n := max k s
  have hs : s ≤ n := Nat.le_max_right _ _
  refine ⟨n, [], Nat.le_max_left _ _, ?_⟩
  rw [m.same_projection s n [] hs (terminal n hs)]
  refine ⟨hm, ?_, by rw [Rat.div_mul_cancel (Rat.ne_of_gt hu)]; exact Rat.le_refl⟩
  change u/(z+1)*z ≤ u
  have := Rat.div_mul_cancel (a := u) (Rat.ne_of_gt hz1)
  have := div_pos hm hz1
  grind

private theorem square_le_power (x : Rat) (hx : 1 ≤ x) (n : Nat) : x*x ≤ x^(n+2) := by
  induction n with
  | zero => simp [Rat.pow_succ, Rat.pow_zero, Rat.one_mul]
  | succ n ih =>
    rw [Rat.pow_succ]
    have hp := Rat.pow_nonneg (n := n+2) (show 0 ≤ x by grind)
    have h := Rat.mul_le_mul_of_nonneg_left hx hp
    grind

theorem a02_to_i {m : Model} (ha : A02 m) : A01i m := by
  obtain ⟨f,h,hf,hh,cof⟩ := ha
  let b := 1+1/h
  have hinv := div_pos (show (0:Rat)<1 by grind) hh
  have hb : 0 < b := by dsimp [b]; grind
  have inv_id := Rat.div_mul_cancel (a := 1) (Rat.ne_of_gt hh)
  obtain ⟨d,hd⟩ := nat_above ((b/f)/m.floorWeight)
  apply f_to_i
  refine ⟨d, fun k => Rat.natCast_le_natCast.mp ?_⟩
  obtain ⟨n,e,hn,hm,hcapture,hpurity⟩ := cof k
  let u := (m.cut n e).regularMass
  have hu : u ≤ b := by
    by_cases small : u ≤ 1
    · dsimp [b]; grind
    · have hpow := square_le_power u (by grind) (m.order-2)
      rw [show m.order - 2 + 2 = m.order by have := m.order_ge; omega] at hpow
      have h1 := Rat.mul_le_mul_of_nonneg_left hpow (Rat.le_of_lt hh)
      have h2 := m.contraction n e
      change h*u^m.order ≤ _ at hpurity
      change _ ≤ u at h2
      have h3 : h*u ≤ 1 := by
        apply Rat.not_lt.mp
        intro bad
        have hs := Rat.mul_lt_mul_of_pos_right bad hm
        change 1*u < (h*u)*u at hs
        grind
      have h4 : u ≤ 1/h := by
        apply Rat.not_lt.mp
        intro bad
        have := Rat.mul_lt_mul_of_pos_right bad hh
        grind
      dsimp [b]; grind
  have tr : (m.cut n e).trace ≤ b/f := by
    apply Rat.not_lt.mp
    intro bad
    have := Rat.mul_lt_mul_of_pos_right bad hf
    have := Rat.div_mul_cancel (a := b) (Rat.ne_of_gt hf)
    change f*_ ≤ u at hcapture
    grind
  have hlow := m.weight_lower n e
  have hinc := Rat.natCast_le_natCast.mpr (m.rank_mono hn)
  have h1 := Rat.mul_lt_mul_of_pos_right hd m.floor_pos
  have h2 := Rat.div_mul_cancel (a := b/f) (Rat.ne_of_gt m.floor_pos)
  apply Rat.le_trans hinc
  apply Rat.le_of_lt
  apply Rat.lt_of_mul_lt_mul_right (c := m.floorWeight) _ (Rat.le_of_lt m.floor_pos)
  grind

theorem comparator_window_bound {m : Model} (ha : A03 m) (L : Rat) :
    ∃ d, ∀ n, m.rankAt L n ≤ d := by
  obtain ⟨a,b,h,hpos,_,hlim,hcomp⟩ := ha
  obtain ⟨d,hd⟩ := hlim ((L+b)/a)
  refine ⟨d, fun n => ?_⟩
  by_cases hbad : d < m.rankAt L n
  · have ht := Rat.mul_lt_mul_of_pos_right (hd d (Nat.le_refl d)) hpos
    have := Rat.div_mul_cancel (a := L+b) (Rat.ne_of_gt hpos)
    have := hcomp L n d hbad
    grind
  · omega

theorem a03_to_f {m : Model} (ha : A03 m) : F m := comparator_window_bound ha m.level

theorem i_to_ii {m : Model} (h : A01i m) : A01ii m := f_to_ii (i_to_f h)
theorem i_to_a02 {m : Model} (h : A01i m) : A02 m := f_to_a02 (i_to_f h)
theorem a02_to_f {m : Model} (h : A02 m) : F m := i_to_f (a02_to_i h)
theorem a02_to_ii {m : Model} (h : A02 m) : A01ii m := f_to_ii (a02_to_f h)
theorem a03_to_i {m : Model} (h : A03 m) : A01i m := f_to_i (a03_to_f h)
theorem a03_to_ii {m : Model} (h : A03 m) : A01ii m := f_to_ii (a03_to_f h)
theorem a03_to_a02 {m : Model} (h : A03 m) : A02 m := f_to_a02 (a03_to_f h)

/-- Real rational two-by-two matrices with basis labels false and true. -/
abbrev CutMatrix := Bool → Bool → Rat

def cutMatrixMul (a b : CutMatrix) (i j : Bool) : Rat :=
  a i false*b false j + a i true*b true j

def cutMatrixTrace (a : CutMatrix) : Rat := a false false+a true true

def quadraticForm (a : CutMatrix) (x y : Rat) : Rat :=
  x*(a false false*x+a false true*y)+y*(a true false*x+a true true*y)

def compressedMass (s p w : CutMatrix) : Rat :=
  cutMatrixTrace (cutMatrixMul s (cutMatrixMul p (cutMatrixMul w (cutMatrixMul p s))))

/-- The two nested coordinate cuts are diag(1,0) and the identity. -/
def coordinateCut (full : Bool) (i j : Bool) : Rat :=
  if i = j ∧ (i = false ∨ full = true) then 1 else 0

def coherentWeight (i j : Bool) : Rat := if i = j then 5/8 else -3/8

/-- The projection onto the span of (1,1). -/
def diagonalLine (_ _ : Bool) : Rat := 1/2

/-- With a positive weight floor of 1/4, completing the cut can decrease
Tr(SPWPS). The bounds on W hold for every rational vector in the plane. -/
theorem compressed_mass_can_decrease :
    (∀ x y : Rat, (x^2+y^2)/4 ≤ quadraticForm coherentWeight x y ∧
      quadraticForm coherentWeight x y ≤ x^2+y^2) ∧
    cutMatrixMul diagonalLine diagonalLine = diagonalLine ∧
    compressedMass diagonalLine (coordinateCut false) coherentWeight = 5/16 ∧
    compressedMass diagonalLine (coordinateCut true) coherentWeight = 1/4 ∧
    compressedMass diagonalLine (coordinateCut true) coherentWeight <
      compressedMass diagonalLine (coordinateCut false) coherentWeight := by
  constructor
  · intro x y
    have := Lean.Grind.OrderedRing.sq_nonneg (a := x-y)
    have := Lean.Grind.OrderedRing.sq_nonneg (a := x+y)
    simp [quadraticForm, coherentWeight]
    grind
  refine ⟨?_, ?_, ?_, ?_⟩
  · funext i j
    simp [cutMatrixMul, diagonalLine]
    grind
  all_goals
    simp [compressedMass, cutMatrixTrace, cutMatrixMul, coordinateCut, diagonalLine, coherentWeight]
    grind

private def firstSelected (n : Nat) (e : List Bool) : Bool :=
  n != 0 || e.head? == some true

private def singleReading (n : Nat) (e : List Bool) : Reading :=
  if firstSelected n e then ⟨1/2, 1/2, 1/4, 1/2⟩ else ⟨0, 0, 0, 0⟩

private def oneRank (n : Nat) : Nat := if n = 0 then 0 else 1

private def singleModel (r : Rat → Nat → Nat) (hr : ∀ n, r 1 n = oneRank n) : Model where
  level := 1
  rankAt := r
  cut := singleReading
  uncut := 1/2
  floorWeight := 1/2
  order := 2
  order_ge := by decide
  floor_pos := by grind
  rank_mono := by intro i j hij; rw [hr, hr]; unfold oneRank; split <;> split <;> omega
  weight_lower := by
    intro n e
    cases n <;> simp [hr, oneRank, singleReading, firstSelected] <;> (try split) <;> grind
  weight_upper := by
    intro n e
    cases n <;> cases e <;> simp [hr, oneRank, singleReading, firstSelected] <;> (try split) <;> grind
  terminal_mass_pos := by
    intro n hn
    cases n with
    | zero =>
      have h := hn 1 (by decide)
      simp [hr, oneRank] at h
    | succ n =>
      change (0 : Rat) < 1/2
      grind
  moment_pos := by intro n e; unfold singleReading; split <;> grind
  contraction := by intro n e; unfold singleReading; split <;> grind
  same_projection := by
    intro n k e hk he
    rw [hr, hr] at he
    cases n with
    | zero =>
      have : k+e.length = 0 := by simpa [oneRank] using he
      have hk0 : k = 0 := by omega
      have he0 : e = [] := List.length_eq_zero_iff.mp (by omega)
      simp [hk0, he0]
    | succ n =>
      cases k <;> first | omega | simp [singleReading, firstSelected]
  canonical := by
    intro n hn
    have h := hn (n+1) (by omega)
    rw [hr,hr] at h
    cases n with
    | zero => simp [oneRank] at h
    | succ n => simp [singleReading, firstSelected]

/-- The first eigenvalue is 0, every subsequent one is 2, and the window is
closed at 1. On the one retained state W=1/2 and S is the identity. -/
def finiteSeparator : Model := singleModel
  (fun L n => if L < 0 then 0 else if L < 2 then oneRank n else n)
  (fun _ => by simp (config := { decide := true }))

theorem finite_window_evaluations :
    finiteSeparator.rankAt 1 9 = 1 ∧ finiteSeparator.rankAt 2 9 = 9 ∧
    (finiteSeparator.cut 1 []).trace = 1/2 ∧ (finiteSeparator.cut 1 []).regularMass = 1/2 ∧
    (finiteSeparator.cut 1 []).moment = 1/4 := by exact ⟨rfl, rfl, rfl, rfl, rfl⟩

private theorem finite_has_f : F finiteSeparator := by
  refine ⟨1, fun n => ?_⟩
  change oneRank n ≤ 1
  unfold oneRank; split <;> omega

private theorem finite_lacks_a03 : ¬ A03 finiteSeparator := by
  intro h
  obtain ⟨d,hd⟩ := comparator_window_bound h 2
  have hh : d+1 ≤ d := hd (d+1)
  omega

theorem f_not_a03 : F finiteSeparator ∧ ¬ A03 finiteSeparator := ⟨finite_has_f, finite_lacks_a03⟩
theorem i_not_a03 : A01i finiteSeparator ∧ ¬ A03 finiteSeparator := ⟨f_to_i finite_has_f, finite_lacks_a03⟩
theorem ii_not_a03 : A01ii finiteSeparator ∧ ¬ A03 finiteSeparator := ⟨f_to_ii finite_has_f, finite_lacks_a03⟩
theorem a02_not_a03 : A02 finiteSeparator ∧ ¬ A03 finiteSeparator := ⟨f_to_a02 finite_has_f, finite_lacks_a03⟩

/-- A positive control with eigenvalues 0,2,3,4,... and the same window. -/
def compactExample : Model := singleModel
  (fun L n => if L < 0 then 0 else if L < 2 then oneRank n else min n L.floor.toNat)
  (fun _ => by simp (config := { decide := true }))

theorem compact_has_a03 : A03 compactExample := by
  refine ⟨1,0, fun k => (k : Rat), by decide,
    fun _ _ hij => Rat.natCast_le_natCast.mpr hij, ?_, ?_⟩
  · intro t
    obtain ⟨k,hk⟩ := nat_above t
    exact ⟨k, fun j hj => by have := Rat.natCast_le_natCast.mpr hj; grind⟩
  · intro L n k hk
    change k < (if L < 0 then 0 else if L < 2 then oneRank n else min n L.floor.toNat) at hk
    rw [Rat.one_mul, Rat.add_zero]
    split at hk
    · omega
    · rename_i hL
      split at hk
      · have hk0 : k=0 := by unfold oneRank at hk; split at hk <;> omega
        rw [hk0]; exact Rat.not_lt.mp hL
      · have hh : (k:Int) ≤ L.floor := by omega
        exact (Rat.le_floor_iff.mp hh)

/-- Fraction of total geometric cycle weight in the finite tail mask. -/
def geometricMask : List Bool → Rat
  | [] => 0
  | b :: e => (if b then 3/4 else 0) + geometricMask e / 4

private theorem mask_interval (e : List Bool) : 0 ≤ geometricMask e ∧ geometricMask e ≤ 1 := by
  induction e with
  | nil => decide
  | cons b e ih =>
    have hd := Rat.div_mul_cancel (a := geometricMask e) (show (4:Rat) ≠ 0 by grind)
    cases b <;> simp only [geometricMask, Bool.false_eq_true, ite_false, ite_true] <;> grind

def missingWeight (n : Nat) (e : List Bool) : Rat :=
  (1/4 : Rat)^n * (1-geometricMask e)

def signedAmplitude (q : Rat) : Rat := 2*(5*q/6)^2-3*q/4

private def trueCount (e : List Bool) : Nat := (e.filter id).length

private def infiniteReading (n : Nat) (e : List Bool) : Reading :=
  let u : Rat := if firstSelected n e then 1 else 0
  ⟨5/4 * ((n+trueCount e : Nat) : Rat), u, u, signedAmplitude (1-missingWeight n e)⟩

/-- INF_CONV: cycle (2j,2j+1) has trace 1+1/4. S selects label 0. The
signed product insertion has s=(5/6)q and m=(3/4)q on the selected cycles. -/
def infiniteSeparator : Model where
  level := 1
  rankAt := fun L n => if L < 0 then 0 else 2*n
  cut := infiniteReading
  uncut := 23/36
  floorWeight := 1/4
  order := 2
  order_ge := by decide
  floor_pos := by grind
  rank_mono := by intro i j h; simp (config := { decide := true }); omega
  weight_lower := by
    intro n e
    simp (config := { decide := true }) only [ite_false,
      infiniteReading, Rat.natCast_mul, Rat.natCast_add, Rat.natCast_ofNat]
    have := Rat.natCast_nonneg (a := n)
    have := Rat.natCast_nonneg (a := trueCount e)
    grind
  weight_upper := by
    intro n e
    simp (config := { decide := true }) only [ite_false,
      infiniteReading, Rat.natCast_mul, Rat.natCast_add, Rat.natCast_ofNat]
    have := Rat.natCast_nonneg (a := n)
    have := Rat.natCast_nonneg (a := e.length)
    have h : trueCount e ≤ e.length := List.length_filter_le _ _
    have := Rat.natCast_le_natCast.mpr h
    grind
  terminal_mass_pos := by
    intro n hn
    have h := hn (n+1) (by omega)
    simp (config := { decide := true }) at h
    omega
  moment_pos := by intro n e; exact id
  contraction := by intro n e; exact Rat.le_refl
  same_projection := by
    intro n k e hk he
    simp (config := { decide := true }) at he
    have hkn : k = n := by omega
    have he0 : e = [] := List.length_eq_zero_iff.mp (by omega)
    rw [hkn, he0]
  canonical := by
    intro n h
    have := h (n+1) (by omega)
    simp (config := { decide := true }) at this
    omega

private theorem geometric_decay (n : Nat) : (1/4 : Rat)^n*((n:Rat)+1) ≤ 1 := by
  induction n with
  | zero => grind
  | succ n ih =>
    have h := Rat.pow_nonneg (n := n) (show (0:Rat) ≤ 1/4 by grind)
    have hn := Rat.natCast_nonneg (a := n)
    have := Rat.mul_nonneg h hn
    rw [Rat.pow_succ, Rat.natCast_add, Rat.natCast_ofNat]
    grind

theorem signed_net_error (n : Nat) (e : List Bool) :
    -(3*(1/4 : Rat)^n) ≤ (infiniteSeparator.cut n e).amplitude-23/36 ∧
    (infiniteSeparator.cut n e).amplitude-23/36 ≤ 3*(1/4 : Rat)^n := by
  change -(3*_) ≤ signedAmplitude (1-missingWeight n e)-23/36 ∧ _
  let w := (1/4 : Rat)^n
  let d := missingWeight n e
  have h0 : 0 ≤ w := Rat.pow_nonneg (by grind)
  have hm := mask_interval e
  have hd : 0 ≤ d := Rat.mul_nonneg h0 (by grind)
  have hdw : d ≤ w := by
    have := Rat.mul_le_mul_of_nonneg_left (show 1-geometricMask e ≤ 1 by grind) h0
    dsimp [d, missingWeight,w] at *; grind
  have hw1 : w ≤ 1 := by
    have h := geometric_decay n
    have := Rat.mul_nonneg h0 (Rat.natCast_nonneg (a := n))
    change w*(_+1) ≤ 1 at h
    grind
  have hs := Rat.mul_nonneg hd (show 0 ≤ 1-d by grind)
  have hs' := Rat.mul_nonneg hd hd
  change -(3*w) ≤ signedAmplitude (1-d)-23/36 ∧ signedAmplitude (1-d)-23/36 ≤ 3*w
  unfold signedAmplitude
  grind

theorem infinite_has_ii : A01ii infiniteSeparator := by
  intro ε hε
  obtain ⟨k,hk⟩ := nat_above (3/ε)
  refine ⟨k, fun n e hkn => ?_⟩
  have hn := Rat.natCast_le_natCast.mpr hkn
  have he := Rat.mul_lt_mul_of_pos_right hk hε
  have he' := Rat.div_mul_cancel (a := 3) (Rat.ne_of_gt hε)
  have hg := geometric_decay n
  have hp : 0 < (n:Rat)+1 := by have := Rat.natCast_nonneg (a := n); grind
  have hεn := Rat.mul_le_mul_of_nonneg_right hn (Rat.le_of_lt hε)
  have hs : 3*(1/4 : Rat)^n < ε := by
    apply Rat.lt_of_mul_lt_mul_right (c := (n:Rat)+1) _ (Rat.le_of_lt hp)
    grind
  have hz := signed_net_error n e
  change -ε < (infiniteSeparator.cut n e).amplitude-23/36 ∧
    (infiniteSeparator.cut n e).amplitude-23/36 < ε
  grind

theorem infinite_cut_evaluations :
    (infiniteSeparator.cut 1 []).amplitude = 7/32 ∧
    (infiniteSeparator.cut 0 [false,true]).amplitude = -47/512 ∧
    (infiniteSeparator.cut 3 []).trace = 15/4 ∧ (infiniteSeparator.cut 3 []).regularMass = 1 :=
  by
    simp [infiniteSeparator, infiniteReading, firstSelected, signedAmplitude, missingWeight, geometricMask, trueCount]
    grind

private theorem infinite_lacks_f : ¬ F infiniteSeparator := by
  intro ⟨d,h⟩
  have hh : 2*(d+1) ≤ d := h (d+1)
  omega

theorem ii_not_f : A01ii infiniteSeparator ∧ ¬ F infiniteSeparator := ⟨infinite_has_ii, infinite_lacks_f⟩
theorem ii_not_i : A01ii infiniteSeparator ∧ ¬ A01i infiniteSeparator :=
  ⟨infinite_has_ii, fun h => infinite_lacks_f (i_to_f h)⟩
theorem ii_not_a02 : A01ii infiniteSeparator ∧ ¬ A02 infiniteSeparator :=
  ⟨infinite_has_ii, fun h => infinite_lacks_f (a02_to_f h)⟩

/-- Infinite rank plus a uniform positive weight floor drives the identity
trace above each rational threshold on *every* extension of some prefix. -/
theorem identity_trace_escapes {m : Model} (hinf : ¬ F m) (b : Rat) :
    ∃ k, ∀ n e, k ≤ n → b < (m.cut n e).trace := by
  obtain ⟨d,hd⟩ := nat_above (b/m.floorWeight)
  have hlarge : ∃ k, d < m.rankAt m.level k := by
    apply Classical.byContradiction
    intro h
    apply hinf
    refine ⟨d, fun k => ?_⟩
    have h' : ¬ d < m.rankAt m.level k := fun hh => h ⟨k,hh⟩
    omega
  obtain ⟨k,hk⟩ := hlarge
  refine ⟨k, fun n e hn => ?_⟩
  have h := Rat.natCast_lt_natCast.mpr (Nat.lt_of_lt_of_le hk (m.rank_mono hn))
  have hm := Rat.mul_lt_mul_of_pos_right (show b/m.floorWeight < (m.rankAt m.level n : Rat) by grind) m.floor_pos
  have := Rat.div_mul_cancel (a := b) (Rat.ne_of_gt m.floor_pos)
  have := m.weight_lower n e
  grind

/-- Subtracting a positive multiple of the identity sends any insertion
bounded above on a tail to minus infinity. A convergent insertion supplies
such a bound using its unit-error neighborhood. -/
theorem identity_subtraction_pos {m : Model} (hi : ¬ F m) {t b : Rat} (ht : 0 < t)
    {k₀ : Nat} (hy : ∀ n e, k₀ ≤ n → (m.cut n e).amplitude ≤ b) (s : Rat) :
    ∃ k, ∀ n e, k ≤ n → (m.cut n e).amplitude-t*(m.cut n e).trace < s := by
  obtain ⟨k,hk⟩ := identity_trace_escapes hi ((b-s)/t)
  refine ⟨max k k₀, fun n e hn => ?_⟩
  have h := Rat.mul_lt_mul_of_pos_right (hk n e (by omega)) ht
  have := Rat.div_mul_cancel (a := b-s) (Rat.ne_of_gt ht)
  have := hy n e (by omega)
  grind

theorem identity_subtraction_neg {m : Model} (hi : ¬ F m) {t b : Rat} (ht : t < 0)
    {k₀ : Nat} (hy : ∀ n e, k₀ ≤ n → b ≤ (m.cut n e).amplitude) (s : Rat) :
    ∃ k, ∀ n e, k ≤ n → s < (m.cut n e).amplitude-t*(m.cut n e).trace := by
  obtain ⟨k,hk⟩ := identity_trace_escapes hi ((s-b)/(-t))
  refine ⟨max k k₀, fun n e hn => ?_⟩
  have ht' : 0 < -t := by grind
  have h := Rat.mul_lt_mul_of_pos_right (hk n e (by omega)) ht'
  have := Rat.div_mul_cancel (a := s-b) (Rat.ne_of_gt ht')
  have := hy n e (by omega)
  grind

theorem identity_subtraction_precludes_limit {m : Model} (hi : ¬ F m)
    (hy : A01ii m) {t : Rat} (ht : t ≠ 0) :
    ¬ ∃ z : Rat, ∀ ε : Rat, 0 < ε → ∃ k, ∀ n e, k ≤ n →
      let d := (m.cut n e).amplitude - t*(m.cut n e).trace - z;
      -ε < d ∧ d < ε := by
  intro ⟨z,hz⟩
  obtain ⟨k₀,h₀⟩ := hy 1 (by decide)
  obtain ⟨k₁,h₁⟩ := hz 1 (by decide)
  by_cases hp : 0 < t
  · have hup (n e) (hn : k₀ ≤ n) : (m.cut n e).amplitude ≤ m.uncut+1 := by
      have := (h₀ n e hn).2; grind
    obtain ⟨k,hk⟩ := identity_subtraction_pos hi hp hup (z-1)
    let n := max k k₁
    have he := hk n [] (Nat.le_max_left _ _)
    have := (h₁ n [] (Nat.le_max_right _ _)).1
    grind
  · have hlow (n e) (hn : k₀ ≤ n) : m.uncut-1 ≤ (m.cut n e).amplitude := by
      have := (h₀ n e hn).1; grind
    obtain ⟨k,hk⟩ := identity_subtraction_neg hi (show t<0 by grind) hlow (z+1)
    let n := max k k₁
    have he := hk n [] (Nat.le_max_left _ _)
    have := (h₁ n [] (Nat.le_max_right _ _)).2
    grind

theorem uniform_margin_forces_finite_rank {m : Model} {γ b : Rat} (hγ : 0 < γ)
    (hcof : ∀ k, ∃ n e, k ≤ n ∧ -b ≤ (m.cut n e).amplitude ∧
      (m.cut n e).amplitude ≤ -γ*(m.cut n e).trace) : F m := by
  apply Classical.byContradiction
  intro hi
  obtain ⟨k,hk⟩ := identity_trace_escapes hi (b/γ)
  obtain ⟨n,e,hn,lo,up⟩ := hcof k
  have := Rat.mul_lt_mul_of_pos_right (hk n e hn) hγ
  have := Rat.div_mul_cancel (a := b) (Rat.ne_of_gt hγ)
  grind

/-- (F.16) Markov step: u L/(u+L)² ≤ 1/4, tight precisely at u=L
when measured before imposing the strict exterior-window condition. -/
theorem markov_quarter (u L : Rat) :
    4*u*L ≤ (u+L)^2 ∧ (4*u*L = (u+L)^2 ↔ u = L) := by
  have := Lean.Grind.OrderedRing.sq_nonneg (a := u-L)
  constructor
  · grind
  · constructor
    · intro h
      have hh : (u-L)*(u-L)=0 := by grind
      rcases Rat.mul_eq_zero.mp hh with h | h <;> grind
    · intro h; grind

/-- Point masses at u=L(1+1/n) are strictly outside the closed window.
For n positive their projected squared amplitudes are (n/(2n+1))².
Their deficit from 1/4 tends to zero, including an explicit error rate. -/
theorem exterior_markov_sharp (n : Nat) :
    let x : Rat := n
    let deficit := 1/4-(x/(2*x+1))^2
    0 < deficit ∧ deficit*(x+1) ≤ 1 := by
  let x : Rat := n
  let den := 2*x+1
  let d := 1/4-(x/den)^2
  have hx : 0 ≤ x := Rat.natCast_nonneg
  have hden : 0 < den := by dsimp [den]; grind
  have hid := Rat.div_mul_cancel (a := x) (Rat.ne_of_gt hden)
  have h2 := congrArg (fun y : Rat => y*y) hid
  have hpoly : 4*d*den^2 = 4*x+1 := by dsimp [d,den] at *; grind
  have hs : 0 < den^2 := Rat.pow_pos hden
  have hx2 := Lean.Grind.OrderedRing.sq_nonneg (a := x)
  change 0 < d ∧ d*(x+1) ≤ 1
  constructor
  · apply Rat.lt_of_mul_lt_mul_right (c := den^2) _ (Rat.le_of_lt hs)
    grind
  · apply Rat.not_lt.mp
    intro bad
    have hbad := Rat.mul_lt_mul_of_pos_right bad hs
    have h := congrArg (fun y : Rat => y*(x+1)) hpoly
    dsimp [den] at hbad h
    grind

private theorem no_rational_sqrt_five (x : Rat) : x*x ≠ 5 := by
  intro h
  have hp := x.reduced.mul_left x.reduced
  have hc := hp.mul_right hp
  have hg : (x.num*x.num).natAbs.gcd (x.den*x.den)=1 := by
    rw [Int.natAbs_mul]; exact hc
  have hn := congrArg Rat.num h
  rw [Rat.num_mul, hg] at hn
  change x.num*x.num/(1:Int)=5 at hn
  rw [Int.ediv_one] at hn
  have h4 := Int.mul_nonneg (a := x.num-3) (b := x.num+3)
  have h5 := Int.mul_nonneg_of_nonpos_of_nonpos (a := x.num-3) (b := x.num+3)
  have bounds : -3 < x.num ∧ x.num < 3 := by
    constructor
    · apply Classical.byContradiction; intro bad
      have := h5 (by omega) (by omega); grind
    · apply Classical.byContradiction; intro bad
      have := h4 (by omega) (by omega); grind
  have casesN : x.num = -2 ∨ x.num = -1 ∨ x.num = 0 ∨ x.num = 1 ∨ x.num=2 := by omega
  rcases casesN with h|h|h|h|h <;> rw [h] at hn <;> contradiction

theorem golden_parameter_not_rational (s : Rat) : s^2+s ≠ 1 := by
  intro h
  apply no_rational_sqrt_five (2*s+1)
  grind

/-- Gap in the complete squared-coefficient bound with s=sqrt(x/(1+x)).
After moving the radical to the right, the inequality is
(11(1+s)+2s²(1-s))² ≤ 125(1+s)². The positive factor leaves precisely
s²+s−1 as the equality polynomial. This avoids positing a rational root. -/
theorem golden_gap_factorization (s : Rat) :
    125*(1+s)^2 - (11*(1+s)+2*s^2*(1-s))^2 =
      4*(1+4*s-s^2)*(s^2+s-1)^2 := by grind

/-- The cleared envelope is strict throughout the rational interval. The
positive-root quadratic extension contains the equality witness below. -/
theorem golden_sharp_envelope (s : Rat) (hs : 0 ≤ s) (hs' : s ≤ 1) :
    (11*(1+s)+2*s^2*(1-s))^2 < 125*(1+s)^2 := by
  have h₁ := Rat.mul_nonneg hs (show 0 ≤ 1-s by grind)
  have hp : 0 < 4*(1+4*s-s^2) := by grind
  let q := s^2+s-1
  have hn := golden_parameter_not_rational s
  have hq : q ≠ 0 := by dsimp [q]; grind
  have hsquare : 0 < q*q := by
    by_cases h : 0 < q
    · exact Rat.mul_pos h h
    · have hneg : 0 < -q := by grind
      have := Rat.mul_pos hneg hneg
      grind
  have hgap := Rat.mul_pos hp hsquare
  have he := golden_gap_factorization s
  change _ = 4*(1+4*s-s^2)*q^2 at he
  grind

/-- Coefficient pairs in the quadratic extension with basis 1, sqrt(5).
Closed computations retain the irrational optimizer without adjoining real
analysis to the package. -/
abbrev Quad5 := Rat × Rat

def qAdd (a b : Quad5) : Quad5 := (a.1+b.1, a.2+b.2)

def qSub (a b : Quad5) : Quad5 := (a.1-b.1, a.2-b.2)

def qMul (a b : Quad5) : Quad5 := (a.1*b.1+5*a.2*b.2, a.1*b.2+a.2*b.1)

def qPow (x : Quad5) : Nat → Quad5
  | 0 => (1,0)
  | n+1 => qMul (qPow x n) x

def golden : Quad5 := (-1/2,1/2)

/-- Strict sign of a+b√5 at the positive root. Opposite signs are compared
by squaring magnitudes, with the inequality directed by the sign of b. -/
def qPositive (a b : Rat) : Prop :=
  if 0 ≤ b then 0 < a ∨ a*a < 5*b*b else 0 < a ∧ 5*b*b < a*a

def qLt (x y : Quad5) : Prop := qPositive (y.1-x.1) (y.2-x.2)

/-- For a nonnegative input r, the rational map (3r+5)/(r+3)
moves strictly toward the positive root while staying on its original side. -/
private theorem refine_sqrt_five (r : Rat) (hr : 0 ≤ r) :
    ∃ m : Rat, 0 < m ∧
      (r*r<5 → r<m ∧ m*m<5) ∧ (5<r*r → m<r ∧ 5<m*m) := by
  let m := (3*r+5)/(r+3)
  have hp : 0 < r+3 := by grind
  have hm : m*(r+3)=3*r+5 := Rat.div_mul_cancel (Rat.ne_of_gt hp)
  have he : (m*m-5)*((r+3)*(r+3))=4*(r*r-5) := by grind
  have den := Rat.mul_pos hp hp
  refine ⟨m, Rat.lt_of_mul_lt_mul_right (c := r+3) (by grind) (Rat.le_of_lt hp), ?_, ?_⟩
  · intro h
    refine ⟨Rat.lt_of_mul_lt_mul_right (c := r+3) (by grind) (Rat.le_of_lt hp), ?_⟩
    exact Rat.lt_of_mul_lt_mul_right (c := (r+3)*(r+3)) (by grind) (Rat.le_of_lt den)
  · intro h
    refine ⟨Rat.lt_of_mul_lt_mul_right (c := r+3) (by grind) (Rat.le_of_lt hp), ?_⟩
    exact Rat.lt_of_mul_lt_mul_right (c := (r+3)*(r+3)) (by grind) (Rat.le_of_lt den)

private theorem square_strict {a b : Rat} (h₀ : 0 ≤ a) (h : a < b) : a*a < b*b := by
  have := Rat.mul_pos (show 0 < b-a by grind) (show 0 < b+a by grind)
  grind

/-- The exact sign test is equivalent to positivity throughout some rational
bracket of the positive root of r²=5. Affinity gives positivity between
the two certified endpoints. This characterizes the intended embedding. -/
theorem qPositive_iff_bracket (a b : Rat) :
    qPositive a b ↔ ∃ l u : Rat, 0 ≤ l ∧ l*l<5 ∧ l<u ∧ 5<u*u ∧
      0<a+b*l ∧ 0<a+b*u := by
  constructor
  · intro h
    unfold qPositive at h
    split at h
    next hpos =>
      by_cases hp : 0<a
      · refine ⟨2,3,by grind,by grind,by grind,by grind,by grind,by grind⟩
      · obtain hsq := h.resolve_left hp
        have hb : 0<b := by
          apply Classical.byContradiction; intro h'
          have : b=0 := by grind
          rw [this] at hsq
          have := Lean.Grind.OrderedRing.sq_nonneg (a := a)
          grind
        let r := -a/b
        have hrat : r*b = -a := Rat.div_mul_cancel (Rat.ne_of_gt hb)
        have hr : 0 ≤ r := Rat.le_of_mul_le_mul_right (c := b) (by grind) hb
        have hrr : r*r<5 := Rat.lt_of_mul_lt_mul_right (c := b*b)
          (by have := congrArg (fun x : Rat => x*x) hrat; grind) (Rat.le_of_lt (Rat.mul_pos hb hb))
        obtain ⟨m,hm,hl,_⟩ := refine_sqrt_five r hr
        obtain ⟨hrm,hmm⟩ := hl hrr
        have hm3 : m < 3 := by
          apply Classical.byContradiction; intro hz
          have := Rat.mul_nonneg (show 0 ≤ m-3 by grind) (show 0 ≤ m+3 by grind)
          grind
        have := Rat.mul_lt_mul_of_pos_right hrm hb
        have := Rat.mul_lt_mul_of_pos_right hm3 hb
        exact ⟨m,3,Rat.le_of_lt hm,hmm,hm3,by grind,by grind,by grind⟩
    next hneg =>
      obtain ⟨ha,hgap⟩ := h
      have hb : 0 < -b := by grind
      let r := a/(-b)
      have hrat : r*(-b) = a := Rat.div_mul_cancel (Rat.ne_of_gt hb)
      have hr : 0 ≤ r := Rat.le_of_mul_le_mul_right (c := -b) (by grind) hb
      have hrr : 5<r*r := Rat.lt_of_mul_lt_mul_right (c := (-b)*(-b))
        (by have := congrArg (fun x : Rat => x*x) hrat; grind) (Rat.le_of_lt (Rat.mul_pos hb hb))
      obtain ⟨m,hm,_,hu⟩ := refine_sqrt_five r hr
      obtain ⟨hmr,hmm⟩ := hu hrr
      have := Rat.mul_lt_mul_of_pos_right hmr hb
      exact ⟨0,m,by grind,by grind,hm,hmm,by grind,by grind⟩
  · rintro ⟨l,u,hl,hls,hlu,hus,hp,hq⟩
    unfold qPositive
    split
    next hb =>
      by_cases ha : 0 < a
      · exact Or.inl ha
      · right
        have hb' : 0<b := by
          apply Classical.byContradiction; intro h
          have : b=0 := by grind
          rw [this] at hp
          grind
        have := square_strict (show 0 ≤ -a by grind) (show -a < b*l by grind)
        have := Rat.mul_lt_mul_of_pos_right hls (Rat.mul_pos hb' hb')
        grind
    next hb =>
      have bn : 0 < -b := by grind
      have hmag := Rat.mul_pos bn (show 0 < u by grind)
      have hs := square_strict (Rat.le_of_lt hmag) (show (-b)*u < a by grind)
      have := Rat.mul_lt_mul_of_pos_right hus (Rat.mul_pos bn bn)
      exact ⟨by grind,by grind⟩


/-- Strict comparison is total on distinct coefficient pairs. Opposite signs
cannot tie when the radical coefficient is nonzero, by irrationality. -/
theorem qLt_trichotomy (x y : Quad5) : qLt x y ∨ x=y ∨ qLt y x := by
  let a := y.1-x.1
  let b := y.2-x.2
  have hr : x.1-y.1 = -a := by dsimp [a]; grind
  have hs : x.2-y.2 = -b := by dsimp [b]; grind
  unfold qLt
  rw [hr,hs]
  change qPositive a b ∨ x=y ∨ qPositive (-a) (-b)
  by_cases hb : b=0
  · rw [hb]
    by_cases ha : a=0
    · exact Or.inr (Or.inl (Prod.ext (by dsimp [a] at ha; grind) (by dsimp [b] at hb; grind)))
    · simp [qPositive]; grind
  · have hne : a*a ≠ 5*b*b := by
      intro he
      apply no_rational_sqrt_five (a/b)
      have hc := Rat.div_mul_cancel (a := a) hb
      have hsq := congrArg (fun z : Rat => z*z) hc
      have : ((a/b)*(a/b)-5)*(b*b)=0 := by grind
      rcases Rat.mul_eq_zero.mp this with hz|hz
      · grind
      · rcases Rat.mul_eq_zero.mp hz with hz|hz <;> contradiction
    have hbp : 0 < b*b := by
      by_cases h : 0 < b
      · exact Rat.mul_pos h h
      · have := Rat.mul_pos (show 0 < -b by grind) (show 0 < -b by grind); grind
    unfold qPositive
    split <;> split <;> grind

private theorem bracket_separated {l u : Rat} (hu : 0 ≤ u)
    (hl : l*l<5) (hs : 5<u*u) : l<u := by
  apply Classical.byContradiction
  intro h
  have := Rat.mul_nonneg (show 0 ≤ l-u by grind) (show 0 ≤ l+u by grind)
  grind

private theorem affine_positive_between (a b l u v : Rat) (hl : 0<a+b*l)
    (hu : 0<a+b*u) (hlv : l≤v) (hvu : v≤u) : 0<a+b*v := by
  by_cases hb : 0≤b
  · have := Rat.mul_le_mul_of_nonneg_left hlv hb; grind
  · have := Rat.mul_le_mul_of_nonneg_left hvu (show 0 ≤ -b by grind); grind

/-- Two positive differences stay positive after addition: intersect their
certified root brackets and add the affine evaluations there. -/
theorem qLt_trans {x y z : Quad5} (hxy : qLt x y) (hyz : qLt y z) : qLt x z := by
  obtain ⟨l,u,hl,hl2,hlu,hu2,h₁,h₂⟩ := (qPositive_iff_bracket _ _).1 hxy
  obtain ⟨m,v,hm,hm2,hmv,hv2,h₃,h₄⟩ := (qPositive_iff_bracket _ _).1 hyz
  have hlv := bracket_separated (show 0 ≤ v by grind) hl2 hv2
  have hmu := bracket_separated (show 0 ≤ u by grind) hm2 hu2
  let L := max l m
  let U := min u v
  have hL : L=l ∨ L=m := by dsimp [L]; rw [Rat.max_def]; split <;> simp_all
  have hU : U=u ∨ U=v := by dsimp [U]; rw [Rat.min_def]; split <;> simp_all
  have hlow : l≤L ∧ m≤L := by dsimp [L]; rw [Rat.max_def]; split <;> grind
  have hupp : U≤u ∧ U≤v := by dsimp [U]; rw [Rat.min_def]; split <;> grind
  have had : ∀ t, L≤t → t≤U → 0 < (z.1-x.1)+(z.2-x.2)*t := by
    intro t hlt htu
    have := affine_positive_between _ _ _ _ t h₁ h₂ (by grind) (by grind)
    have := affine_positive_between _ _ _ _ t h₃ h₄ (by grind) (by grind)
    grind
  have hLt : L<U := by grind
  apply (qPositive_iff_bracket _ _).2
  exact ⟨L,U,by grind,by grind,hLt,by grind,had L Rat.le_refl (Rat.le_of_lt hLt),
    had U (Rat.le_of_lt hLt) Rat.le_refl⟩

theorem qLt_irrefl (x : Quad5) : ¬qLt x x := by
  unfold qLt qPositive
  grind


/-- The squared optimal gain is strictly below the squared Markov coefficient
in the positive-root ordering of ℚ(√5). Their difference is (23−10√5)/4. -/
theorem golden_power_below_markov : qLt (qPow golden 5) (1/4,0) := by
  simp [qLt, qPositive, qPow, qMul, golden]
  grind

/-- The polynomial envelope attains equality at its interior surd optimizer.
Both sides use arithmetic in ℚ(√5), in the same expression as the rational
bound after clearing 1+s. -/
theorem golden_attains_envelope :
    let s := golden
    let d := qAdd (1,0) s
    qLt (0,0) s ∧ qLt s (1,0) ∧
      qPow (qAdd (qMul (11,0) d) (qMul (qMul (2,0) (qPow s 2)) (qSub (1,0) s))) 2 =
      qMul (125,0) (qPow d 2) := by
  refine ⟨?_,?_,?_⟩
  · simp [qLt, qPositive, golden]; grind
  · simp [qLt, qPositive, golden]; grind
  · apply Prod.ext <;> simp [qPow, qAdd, qMul, qSub, golden] <;> grind

/-- g solves the stationary equation and attains the squared gain after
clearing 1+g. The last two conjuncts recover x=g from s²=x/(1+x) and
compare the coefficient to the squared Markov value at the positive root. -/
theorem golden_optimizer_witness :
    qAdd (qPow golden 2) golden = (1,0) ∧
    qPow golden 5 = (-11/2,5/2) ∧
    qMul (qPow golden 2) (qSub (1,0) golden) =
      qMul (qAdd (1,0) golden) (qPow golden 5) ∧
    qMul (qPow golden 2) (qAdd (1,0) golden) = golden ∧
    qSub (1/4,0) (qPow golden 5) = (23/4,-10/4) := by
  refine ⟨?_, ?_, ?_, ?_, ?_⟩ <;> apply Prod.ext <;>
    simp [qAdd, qSub, qMul, qPow, golden] <;> grind

end J02
