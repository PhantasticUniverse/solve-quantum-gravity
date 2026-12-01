import Init.Data.Rat.Lemmas
import Init.Grind.Ordered.Rat
import Wallis
import KernelOrdering

/-!
Rational comparison estimates for Audit 02, Step B. A spectral weight
denotes the squared overlap. The bounds on oscillator overlaps, and
completeness of the squeezed number states, are external analytic inputs.
-/

namespace MehlerHardy

/-- Sum of the first N energy levels, starting at 0. -/
def spectralPrefix (f : Nat → Rat) : Nat → Rat
  | 0 => 0
  | n+1 => spectralPrefix f n + f n

private theorem prefix_mono {f g : Nat → Rat} (h : ∀ k, f k ≤ g k) (N : Nat) :
    spectralPrefix f N ≤ spectralPrefix g N := by
  induction N with
  | zero => exact Rat.le_refl
  | succ n ih => simp only [spectralPrefix]; have hn := h n; grind

private theorem power_product (x y : Rat) (k : Nat) : (x*y)^k = x^k*y^k := by
  induction k with
  | zero => simp
  | succ k ih => simp only [Rat.pow_succ, ih]; grind

private theorem damp_one_power {x : Rat} (hx : 0 ≤ x) (hx1 : x < 1) (n : Nat) :
    (1-x)*(((n : Rat)+1)*x^n) + x^(n+1) ≤ 1 := by
  induction n with
  | zero => simp; grind
  | succ n ih =>
    have hcoef := Rat.natCast_nonneg (a := n)
    have hscalar := Rat.mul_nonneg (show 0 ≤ (n : Rat)+1 by grind) (Rat.pow_nonneg (n := n) hx)
    have h := Rat.mul_nonneg (Rat.pow_nonneg (n := 2) (show 0 ≤ 1-x by grind)) hscalar
    rw [Rat.natCast_add, Rat.natCast_ofNat]
    simp only [Rat.pow_succ x (n+1), Rat.pow_succ x n] at *
    grind

/-- Every polynomial power can be absorbed into any strictly slower geometric
decay. No summability of oscillator overlaps is assumed. -/
theorem polynomial_geometric_pointwise (d : Nat) {q r : Rat} (hq : 0 ≤ q)
    (hqr : q < r) (hr : r < 1) :
    ∃ C : Rat, 0 ≤ C ∧ ∀ n : Nat, ((n : Rat)+1)^d*q^n ≤ C*r^n := by
  induction d generalizing q r with
  | zero =>
    refine ⟨1, by decide, fun n => ?_⟩
    simp only [Rat.pow_zero, Rat.one_mul]
    induction n with
    | zero => simp
    | succ n ih =>
      rw [Rat.pow_succ, Rat.pow_succ]
      have ha := Rat.mul_le_mul_of_nonneg_right ih hq
      have hb := Rat.mul_le_mul_of_nonneg_left (Rat.le_of_lt hqr) (Rat.pow_nonneg (n := n) (show 0 ≤ r by grind))
      exact Rat.le_trans ha hb
  | succ d ih =>
    let s := (q+r)/2
    have hmid : s*2 = q+r := Rat.div_mul_cancel (by decide)
    have hs : 0 < s := by grind
    have hqs : q < s := by grind
    have hsr : s < r := by grind
    let x := q/s
    have hxs : x*s = q := Rat.div_mul_cancel (Rat.ne_of_gt hs)
    have hx : 0 ≤ x := Rat.le_of_mul_le_mul_right (c := s) (by grind) hs
    have hx1 : x < 1 := (Rat.div_lt_iff hs).mpr (by grind)
    obtain ⟨D, hD, hb⟩ := ih (Rat.le_of_lt hs) hsr hr
    let C := D/(1-x)
    have hp : 0 < 1-x := by grind
    have hC : C*(1-x) = D := Rat.div_mul_cancel (Rat.ne_of_gt hp)
    refine ⟨C, Rat.le_of_mul_le_mul_right (c := 1-x) (by grind) hp, ?_⟩
    intro n
    have hdec := damp_one_power hx hx1 n
    have hxpow := Rat.pow_nonneg (n := n+1) hx
    have hsmall : (1-x)*(((n : Rat)+1)*x^n) ≤ 1 := by grind
    have hn := Rat.natCast_nonneg (a := n)
    have hrest := Rat.mul_nonneg (Rat.pow_nonneg (n := d) (show 0 ≤ (n : Rat)+1 by grind))
      (Rat.pow_nonneg (n := n) (Rat.le_of_lt hs))
    have hbound := Rat.mul_le_mul_of_nonneg_right hsmall hrest
    have hIH := hb n
    rw [Rat.pow_succ, ← hxs, power_product]
    apply Rat.le_of_mul_le_mul_right (c := 1-x) _ hp
    calc
      _ = ((1-x)*(((n : Rat)+1)*x^n)) * (((n : Rat)+1)^d*s^n) := by grind only
      _ ≤ ((n : Rat)+1)^d*s^n := by simpa using hbound
      _ ≤ D*r^n := hIH
      _ = _ := by rw [← hC]; grind only

private theorem geometric_prefix_balance (C r : Rat) (N : Nat) :
    (1-r)*spectralPrefix (fun n => C*r^n) N + C*r^N = C := by
  induction N with
  | zero => simp [spectralPrefix, Rat.zero_add]
  | succ n ih =>
    simp only [spectralPrefix, Rat.pow_succ]
    grind

/-- Estimates also allow a nonnegative multiplicative overlap prefactor. -/
theorem polynomial_geometric_prefixes_bounded (d : Nat) {A q : Rat}
    (hA : 0 ≤ A) (hq : 0 ≤ q) (hq1 : q < 1) :
    ∃ B : Rat, ∀ N, spectralPrefix (fun n => A*((n : Rat)+1)^d*q^n) N ≤ B := by
  let r := (q+1)/2
  have hm : r*2 = q+1 := Rat.div_mul_cancel (by decide)
  have hr : q < r := by grind
  have hr1 : r < 1 := by grind
  obtain ⟨C, hC, h⟩ := polynomial_geometric_pointwise d hq hr hr1
  have hp : 0 < 1-r := by grind
  refine ⟨(A*C)/(1-r), fun N => ?_⟩
  have hpoint (n : Nat) : A*((n : Rat)+1)^d*q^n ≤ (A*C)*r^n := by
    have hmul := Rat.mul_le_mul_of_nonneg_left (h n) hA
    grind
  have hprefix := prefix_mono hpoint N
  have hbal := geometric_prefix_balance (A*C) r N
  have hnonneg := Rat.mul_nonneg (Rat.mul_nonneg hA hC) (Rat.pow_nonneg (n := N) (show 0 ≤ r by grind))
  have hu := Rat.mul_le_mul_of_nonneg_right hprefix (Rat.le_of_lt hp)
  apply Rat.le_of_mul_le_mul_right (c := 1-r) _ hp
  rw [Rat.div_mul_cancel (Rat.ne_of_gt hp)]
  grind

/-- Finite expectation here means uniform boundedness of nonnegative spectral
partial sums. A constant positive oscillator zero-point factor can be absorbed
in the bound. -/
def spectralExpectationBounded (gain : Rat) (weight : Nat → Rat) : Prop :=
  ∃ B : Rat, ∀ N, spectralPrefix (fun k => gain^k*weight k) N ≤ B

/-- Spectral input for a single squeezed number state: polynomial times a
decaying geometric weight, or finite support (including zero relative squeeze). -/
inductive SpectralMajorant (gain : Rat) (weight : Nat → Rat) : Prop where
  | decaying (A t : Rat) (d : Nat) (hA : 0 ≤ A) (ht : 0 ≤ t) (hgt : gain*t < 1)
      (upper : ∀ n : Nat, weight n ≤ A*((n : Rat)+1)^d*t^n)
  | finiteSupport (K : Nat) (hK : ∀ n, K ≤ n → weight n = 0)

private theorem finite_support_prefix_bound (f : Nat → Rat) (hf : ∀ n, 0 ≤ f n)
    (K : Nat) (hs : ∀ n, K ≤ n → f n = 0) (N : Nat) :
    spectralPrefix f N ≤ spectralPrefix f K := by
  have mono (i j : Nat) (h : i ≤ j) : spectralPrefix f i ≤ spectralPrefix f j := by
    obtain ⟨k, rfl⟩ := Nat.exists_eq_add_of_le h
    induction k with
    | zero => exact Rat.le_refl
    | succ k ih =>
      rw [Nat.add_succ, spectralPrefix]
      have hh := hf (i+k)
      grind
  by_cases hd : N ≤ K
  · exact mono _ _ hd
  · obtain ⟨k, rfl⟩ := Nat.exists_eq_add_of_le (Nat.le_of_not_ge hd)
    induction k with
    | zero => exact Rat.le_refl
    | succ k ih =>
      rw [Nat.add_succ, spectralPrefix, hs (K+k) (by omega), Rat.add_zero]
      by_cases hz : k = 0
      · subst k; exact Rat.le_refl
      · exact ih (by omega)

/-- Step B's finite spectral expectation, at every strictly admissible gain
and for arbitrary polynomial degree or finite support. -/
theorem spectral_majorant_bounds_expectation {gain : Rat} {weight : Nat → Rat}
    (hg : 0 ≤ gain) (hw : ∀ n, 0 ≤ weight n) (h : SpectralMajorant gain weight) :
    spectralExpectationBounded gain weight := by
  cases h with
  | decaying A t d hA ht hgt upper =>
    obtain ⟨B, hB⟩ := polynomial_geometric_prefixes_bounded d hA (Rat.mul_nonneg hg ht) hgt
    refine ⟨B, fun N => Rat.le_trans (prefix_mono (g := fun n => A*((n : Rat)+1)^d*(gain*t)^n) ?_ N) (hB N)⟩
    intro n
    have hn := Rat.mul_le_mul_of_nonneg_left (upper n) (Rat.pow_nonneg (n := n) hg)
    rw [power_product]
    grind
  | finiteSupport K hK =>
    let f (n : Nat) := gain^n * weight n
    refine ⟨spectralPrefix f K, fun N => finite_support_prefix_bound f ?_ K ?_ N⟩
    · intro n; exact Rat.mul_nonneg (Rat.pow_nonneg hg) (hw n)
    · intro n hn; simp [f, hK n hn]

/-- Finite linear combinations of the chosen family, with arbitrary scalar
type (in particular complex scalars may be used). -/
def numberStateExpansion {V K : Type} (z : V) (add : V → V → V) (scale : K → V → V)
    (basis : Nat → V) : List (K × Nat) → V
  | [] => z
  | (a,n)::rest => add (scale a (basis n)) (numberStateExpansion z add scale basis rest)

/-- The finite overlap bounds place every basis vector, and hence every
finite expansion, in the common spectral domain. If finite expansions meet
every neighborhood, the common domain does too. -/
theorem common_spectral_domain_dense_of_number_state_bounds {V K : Type}
    (z : V) (add : V → V → V) (scale : K → V → V) (basis : Nat → V)
    (g₁ g₂ : Rat) (hg₁ : 0 ≤ g₁) (hg₂ : 0 ≤ g₂)
    (p₁ p₂ : V → Nat → Rat) (nonneg₁ : ∀ n k, 0 ≤ p₁ (basis n) k)
    (nonneg₂ : ∀ n k, 0 ≤ p₂ (basis n) k)
    (overlap₁ : ∀ n, SpectralMajorant g₁ (p₁ (basis n)))
    (overlap₂ : ∀ n, SpectralMajorant g₂ (p₂ (basis n)))
    (near : V → (V → Prop) → Prop)
    (complete : ∀ x U, near x U → ∃ cs, U (numberStateExpansion z add scale basis cs)) :
    let D := fun x => spectralExpectationBounded g₁ (p₁ x) ∧ spectralExpectationBounded g₂ (p₂ x)
    D z → (∀ x y, D x → D y → D (add x y)) → (∀ a x, D x → D (scale a x)) →
    ∀ x U, near x U → ∃ y, D y ∧ U y := by
  intro D hz hadd hscale x U hU
  obtain ⟨cs, hc⟩ := complete x U hU
  refine ⟨_, ?_, hc⟩
  clear hc
  induction cs with
  | nil => exact hz
  | cons cn cs ih =>
    obtain ⟨a,n⟩ := cn
    apply hadd
    · apply hscale
      exact ⟨spectral_majorant_bounds_expectation hg₁ (nonneg₁ n) (overlap₁ n),
        spectral_majorant_bounds_expectation hg₂ (nonneg₂ n) (overlap₂ n)⟩
    · exact ih

/-- A scalar monomial with more denominator powers than numerator powers,
as in a local resolvent coefficient at fixed order and base point. -/
structure ResolventJetTerm where
  coefficient : Rat
  numeratorDegree : Nat
  extraDenominatorDegree : Nat

def ResolventJetTerm.value (t : ResolventJetTerm) (L u : Rat) : Rat :=
  t.coefficient * L^t.numeratorDegree / (L+u)^(t.numeratorDegree+1+t.extraDenominatorDegree)

private theorem positive_base_power_mono {a b : Rat} (ha : 0 ≤ a) (hab : a ≤ b) (k : Nat) :
    a^k ≤ b^k := by
  induction k with
  | zero => simp
  | succ k ih =>
    rw [Rat.pow_succ, Rat.pow_succ]
    have hl := Rat.mul_le_mul_of_nonneg_right ih ha
    have hr := Rat.mul_le_mul_of_nonneg_left hab (Rat.pow_nonneg (n := k) (show 0 ≤ b by grind))
    exact Rat.le_trans hl hr

private theorem power_grows_with_degree {a : Rat} (ha : 1 ≤ a) (i j : Nat) :
    a^i ≤ a^(i+j) := by
  induction j with
  | zero => exact Rat.le_refl
  | succ j ih =>
    rw [Nat.add_succ, Rat.pow_succ]
    have hh := Rat.mul_le_mul_of_nonneg_left ha (Rat.pow_nonneg (n := i+j) (show 0 ≤ a by grind))
    exact Rat.le_trans ih (by simpa using hh)

/-- The denominator surplus of each fixed local term supplies one uniform
power of 1/L, independent of u ≥ 0. -/
theorem resolvent_jet_term_scaled_bound (t : ResolventJetTerm) {L u : Rat}
    (hL : 1 ≤ L) (hu : 0 ≤ u) :
    -t.coefficient.abs ≤ L*t.value L u ∧ L*t.value L u ≤ t.coefficient.abs := by
  let d := t.numeratorDegree
  let e := t.extraDenominatorDegree
  let den := (L+u)^(d+1+e)
  have hpos : 0 < den := Rat.pow_pos (by grind)
  let ratio := L^(d+1)/den
  have hprod : ratio*den = L^(d+1) := Rat.div_mul_cancel (Rat.ne_of_gt hpos)
  have hL0 : 0 ≤ L := by grind
  have hr0 : 0 ≤ ratio := Rat.le_of_mul_le_mul_right (c := den) (by have := Rat.pow_nonneg (n := d+1) hL0; grind) hpos
  have hb := positive_base_power_mono hL0 (show L ≤ L+u by grind) (d+1)
  have htop : L^(d+1) ≤ den := Rat.le_trans hb (power_grows_with_degree (by grind) _ _)
  have hr1 : ratio ≤ 1 := Rat.le_of_mul_le_mul_right (c := den) (by grind) hpos
  have cancel : t.value L u * den = t.coefficient * L^d := Rat.div_mul_cancel (Rat.ne_of_gt hpos)
  have hv : L*t.value L u = t.coefficient*ratio := by
    rw [Rat.pow_succ] at hprod
    have hzero : (L*t.value L u-t.coefficient*ratio)*den = 0 := by grind
    rcases Rat.mul_eq_zero.mp hzero with z | z <;> grind
  rw [hv]
  by_cases ha : 0 ≤ t.coefficient
  · rw [Rat.abs_of_nonneg ha]
    have hz := Rat.mul_nonneg ha hr0
    have hh := Rat.mul_le_mul_of_nonneg_left hr1 ha
    grind
  · have hneg : t.coefficient ≤ 0 := by grind
    rw [Rat.abs_of_nonpos hneg]
    have hh := Rat.mul_le_mul_of_nonneg_left hr1 (show 0 ≤ -t.coefficient by grind)
    have hz := Rat.mul_nonneg (show 0 ≤ -t.coefficient by grind) hr0
    grind

/-- Explicit O(1/L) bound on any finite sum of the displayed local rational
terms. No Moyal coefficient or continuum asymptotic is assumed equal to that sum. -/
theorem resolvent_finite_jet_scaled_bound (ts : List ResolventJetTerm) {L u : Rat}
    (hL : 1 ≤ L) (hu : 0 ≤ u) :
    let C := (ts.map (fun t => t.coefficient.abs)).sum
    let v := (ts.map (fun t => t.value L u)).sum
    (-C ≤ L*v ∧ L*v ≤ C) := by
  dsimp only
  induction ts with
  | nil => simp
  | cons t ts ih =>
    have h := resolvent_jet_term_scaled_bound t hL hu
    simp only [List.map_cons, List.sum_cons]
    grind

/-- Encoding of a Wick pairing of 2m labelled factors. Take the first
remaining label, select its partner by rank among the remaining candidates,
and remove both while preserving the order of the residual labels. -/
inductive WickPairing : Nat → Type where
  | empty : WickPairing 0
  | pair {m : Nat} (partner : Fin (2*m+1)) (remaining : WickPairing m) : WickPairing (m+1)

/-- Enumerates every successive choice of partner for the least remaining
label, with the odd number of candidates decreasing by two. -/
def wickPairings : (m : Nat) → List (WickPairing m)
  | 0 => [.empty]
  | m+1 => (List.finRange (2*m+1)).flatMap (fun j => (wickPairings m).map (.pair j))

theorem wick_pairings_enumerate_once (m : Nat) :
    (∀ p : WickPairing m, p ∈ wickPairings m) ∧ (wickPairings m).Nodup := by
  induction m with
  | zero =>
    constructor
    · intro p; cases p; simp [wickPairings]
    · simp [wickPairings]
  | succ m ih =>
    constructor
    · intro p
      cases p with
      | pair j rest =>
        apply List.mem_flatMap.mpr
        exact ⟨j, List.mem_finRange _, List.mem_map.mpr ⟨rest, ih.1 rest, rfl⟩⟩
    · apply List.pairwise_flatMap.mpr
      constructor
      · intro j _
        exact ih.2.map _ (by intro a b hab eq; cases eq; exact hab rfl)
      · apply (List.nodup_finRange (2*m+1)).imp
        intro a b hab x hx y hy hxy
        obtain ⟨u, _, rfl⟩ := List.mem_map.mp hx
        obtain ⟨v, _, rfl⟩ := List.mem_map.mp hy
        cases hxy
        exact hab rfl

private theorem block_list_length (ls : List α) (f : α → List β) (k : Nat)
    (h : ∀ a, (f a).length = k) : (ls.flatMap f).length = ls.length*k := by
  induction ls with
  | nil => simp
  | cons a ls ih => simp [h, ih, Nat.succ_mul, Nat.add_comm]

theorem wick_partner_count_succ (m : Nat) :
    (wickPairings (m+1)).length = (2*m+1) * (wickPairings m).length := by
  rw [wickPairings]
  rw [block_list_length _ _ (wickPairings m).length (by intro j; simp)]
  simp

/-- The Gaussian/Wick multiplicity is the enumerated odd double factorial.
Ordering each of m pairs and then ordering the m pairs yields (2m)!. -/
theorem wick_pair_count_factorial (m : Nat) :
    wallisFactorial (2*m) = 2^m * wallisFactorial m * (wickPairings m).length := by
  induction m with
  | zero => rfl
  | succ m ih =>
    rw [show 2*(m+1) = (2*m+1)+1 by omega, wick_partner_count_succ, Nat.pow_succ]
    simp only [wallisFactorial]
    rw [ih]
    grind

private theorem squeezed_energy_radial_ceiling {s w W : Rat} (q p : Rat) (hs : 1 ≤ s)
    (hw : 0 ≤ w) (hW : w ≤ W) :
    2*squeezedEnergy s w q p ≤ (s*W)*(q*q+p*p) := by
  have hs0 : 0 < s := by grind
  have sq (x : Rat) : 0 ≤ x*x := by
    by_cases hx : 0 ≤ x
    · exact Rat.mul_nonneg hx hx
    · have hn : 0 ≤ -x := by grind
      have hh := Rat.mul_nonneg hn hn
      grind
  have hp := sq p
  have hq := sq q
  have hps := Rat.div_mul_cancel (a := p*p) (Rat.ne_of_gt hs0)
  have hle₁ := Rat.mul_le_mul_of_nonneg_right hs hp
  have hle₂ := Rat.mul_le_mul_of_nonneg_right hs (Rat.mul_nonneg hp (Rat.le_of_lt hs0))
  have hpp : p*p/s ≤ s*(p*p) := by
    apply Rat.le_of_mul_le_mul_right (c := s) _ hs0
    grind
  have hone := Rat.mul_le_mul_of_nonneg_left hpp hw
  have htwo := Rat.mul_le_mul_of_nonneg_right hW (Rat.mul_nonneg (Rat.le_of_lt hs0) (Rat.add_nonneg hq hp))
  unfold squeezedEnergy
  have hw2 := Rat.div_mul_cancel (a := w) (by decide : (2 : Rat) ≠ 0)
  grind

/-- For any monotone mass on rational phase space, the upper tail of either
squeezed energy is bounded by the same radial tail. The Gaussian radial law
used to evaluate the analogous continuum bound in Step C(2) is external. -/
theorem squeezed_energy_tail_le_radial_tail {s w₁ w₂ W T : Rat}
    (hs : 1 ≤ s) (hw₁ : 0 ≤ w₁) (hw₂ : 0 ≤ w₂)
    (hW : 0 < W) (h₁ : w₁ ≤ W) (h₂ : w₂ ≤ W)
    (mass : (Rat → Rat → Prop) → Rat)
    (hmono : ∀ E F, (∀ q p, E q p → F q p) → mass E ≤ mass F) :
    mass (fun q p => T < squeezedEnergy s w₁ q p ∨ T < squeezedEnergy s w₂ p q) ≤
      mass (fun q p => (2*T)/(s*W) < q*q+p*p) := by
  apply hmono
  intro q p h
  apply (Rat.div_lt_iff (Rat.mul_pos (show 0 < s by grind) hW)).mpr
  rcases h with h | h
  · have he := squeezed_energy_radial_ceiling q p hs hw₁ h₁
    grind
  · have he := squeezed_energy_radial_ceiling p q hs hw₂ h₂
    grind

end MehlerHardy
