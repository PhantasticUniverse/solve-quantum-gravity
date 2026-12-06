import Init

/-! Cutoff and complement arguments for Audit 02, Steps A2 and C. A rational
bound on the sublevel predicates can bound a real-valued functional. No topology,
operator, integral or rate of spectral concentration is inferred from the predicates. -/

namespace MehlerHardy

/-- Local analytic inputs for a family of cutoff forms. `sublevel n B v` means
`Q_n[v] ≤ B`, and `conv v x` denotes convergence in the chosen state topology.
Compactness is required only of unit trajectories with bounded diagonal energy. -/
structure CutoffSublevels (V : Type) where
  unit : V → Prop
  sublevel : Nat → Rat → V → Prop
  conv : (Nat → V) → V → Prop
  monotone {m n B v} : m ≤ n → sublevel n B v → sublevel m B v
  unitClosed {v x} : conv v x → (∀ i, unit (v i)) → unit x
  cutoffClosed {v x} (n B) : conv v x →
    (∃ i₀, ∀ i, i₀ ≤ i → sublevel n B (v i)) → sublevel n B x
  subsequence (v : Nat → V) (B : Rat) : (∀ i, unit (v i)) → (∀ i, sublevel i B (v i)) →
    ∃ j : Nat → Nat, ∃ x : V, (∀ i, j i < j (i+1)) ∧ conv (fun i => v (j i)) x

/-- A uniform bound on a moving-cut unit sequence passes to every fixed-cut
sublevel of one unit limit. The quantifiers put that same state and bound at all cuts. -/
theorem bounded_cutoff_sequence_has_bounded_unit_limit {V : Type} (D : CutoffSublevels V)
    (v : Nat → V) (B : Rat) (hv : ∀ i, D.unit (v i)) (hB : ∀ i, D.sublevel i B (v i)) :
    ∃ x : V, D.unit x ∧ ∀ n, D.sublevel n B x := by
  obtain ⟨j, x, hj, hx⟩ := D.subsequence v B hv hB
  have above (i : Nat) : i ≤ j i := by
    induction i with
    | zero => exact Nat.zero_le _
    | succ i ih => have := hj i; omega
  refine ⟨x, D.unitClosed hx (fun i => hv (j i)), fun n => D.cutoffClosed n B hx ?_⟩
  exact ⟨n, fun i hni => D.monotone (Nat.le_trans hni (above i)) (hB (j i))⟩

/-- Each rational bound is eventually exceeded by every unit trial state if no
unit state lies in the bounded form domain. This is the variational statement;
identifying it with a self-adjoint spectral bottom requires the variational principle. -/
theorem cutoff_uniform_above_of_no_bounded_unit {V : Type} (D : CutoffSublevels V)
    (htrivial : ∀ x, D.unit x → ¬ ∃ B : Rat, ∀ n, D.sublevel n B x) :
    ∀ B : Rat, ∃ N, ∀ n, N ≤ n → ∀ x, D.unit x → ¬ D.sublevel n B x := by
  intro B
  apply Classical.byContradiction
  intro h
  have low (k : Nat) : ∃ v, D.unit v ∧ D.sublevel k B v := by
    apply Classical.byContradiction
    intro hn
    apply h
    exact ⟨k, fun n hkn x hx hbx => hn ⟨x, hx, D.monotone hkn hbx⟩⟩
  let v (k : Nat) := Classical.choose (low k)
  have spec (k : Nat) : D.unit (v k) ∧ D.sublevel k B (v k) := Classical.choose_spec (low k)
  obtain ⟨x, hu, hb⟩ := bounded_cutoff_sequence_has_bounded_unit_limit D v B
    (fun k => (spec k).1) (fun k => (spec k).2)
  exact htrivial x hu ⟨B, hb⟩

/-- Discrete trial energies illustrating failure without compactness. All fixed
trial energies eventually exceed each integer bound, yet at every cutoff a moving
basis state has energy zero. The energies increase with cutoff for every state. -/
def escapingBasisEnergy (n i : Nat) : Nat := if i < n then n else 0

theorem escaping_basis_energy_separates_pointwise_uniform :
    (∀ m n i, m ≤ n → escapingBasisEnergy m i ≤ escapingBasisEnergy n i) ∧
    (∀ i B, ∃ N, ∀ n, N ≤ n → B < escapingBasisEnergy n i) ∧
    (∀ n, escapingBasisEnergy n n = 0) := by
  refine ⟨?_, ?_, ?_⟩
  · intro m n i h; simp only [escapingBasisEnergy]; split <;> split <;> omega
  · intro i B; refine ⟨i+B+1, ?_⟩; intro n h
    have hi : i<n := by omega
    simp only [escapingBasisEnergy, ite_eq_left hi]; omega
  · intro n; simp [escapingBasisEnergy]

/-- Positive scalar complementary resolvent at parameter `L`. -/
def classicalFraction (L u : Rat) : Rat := u/(L+u)

/-- Threshold-free cutoff control at a single phase-space point: the complement
lies in [0,1) and is bounded by u/L. -/
theorem classical_fraction_bounds {L u : Rat} (hL : 0<L) (hu : 0≤u) :
    0 ≤ classicalFraction L u ∧ classicalFraction L u < 1 ∧ classicalFraction L u ≤ u/L := by
  have hden : 0<L+u := by grind
  have hz : 0 ≤ u/(L+u) := by
    by_cases h : u=0
    · subst u; rw [Rat.div_def]; grind
    · exact Rat.le_of_lt ((Rat.lt_div_iff hden).mpr (by grind))
  have he := Rat.div_mul_cancel (a := u) (Rat.ne_of_gt hden)
  have hprod := Rat.mul_le_mul_of_nonneg_left hu hz
  refine ⟨hz, (Rat.div_lt_iff hden).mpr (by grind), ?_⟩
  change u/(L+u) ≤ u/L
  by_cases h : u/L < u/(L+u)
  · have hbad := (Rat.div_lt_iff hL).mp h; grind
  · grind

/-- Scalar pointwise convergence with an explicit large-L cutoff. -/
theorem classical_fraction_eventually_small (u : Rat) (hu : 0≤u) {ε : Rat} (hε : 0<ε) :
    ∀ L, u/ε+1 ≤ L → 0 ≤ classicalFraction L u ∧ classicalFraction L u < ε := by
  intro L hL
  have hpos : 0 ≤ u/ε := by
    by_cases h : u=0
    · subst u; rw [Rat.div_def]; grind
    · exact Rat.le_of_lt ((Rat.lt_div_iff hε).mpr (by grind))
  have posL : 0<L := by grind
  have hi := (Rat.div_lt_iff hε).mp (by grind : u/ε < L)
  have hr : u/L < ε := (Rat.div_lt_iff posL).mpr (by grind)
  obtain ⟨hl, _, hh⟩ := classical_fraction_bounds posL hu
  exact ⟨hl, by grind⟩

/-- With L=y² and a cap contributing `2y`, the scalar term in the cutoff-plus-tail
estimate is exactly 2/(y+2). -/
theorem classical_square_cut_fraction {y : Rat} (hy : 0<y) :
    classicalFraction (y*y) (2*y) = 2/(y+2) := by
  have hp := Rat.mul_pos hy (by grind : 0<y+2)
  have hden : y*y+2*y ≠ 0 := by grind
  have halg := Rat.div_mul_cancel (a := (2 : Rat)) (by grind : y+2 ≠ 0)
  have hmul : (2/(y+2))*(y*y+2*y) = 2*y := by
    calc
      _ = (2/(y+2)*(y+2))*y := by grind
      _ = _ := by rw [halg]
  calc
    classicalFraction (y*y) (2*y) = (2/(y+2)*(y*y+2*y))/(y*y+2*y) :=
      congrArg (fun z => z/(y*y+2*y)) hmul.symm
    _ = _ := Rat.mul_div_cancel hden

/-- Quantified decay of the classical cutoff plus tail. `rate` is a supplied
positive diverging denominator and the tail estimate is separate input. This
includes estimates C L^(−c) at L=y² without defining real powers in core Lean. -/
theorem classical_cut_plus_tail_eventually_small (tail rate : Rat → Rat) {C : Rat}
    (hbound : ∀ y, 1 ≤ y → 0 ≤ tail y ∧ tail y ≤ C / rate y)
    (hrate : ∀ A : Rat, ∃ Y, ∀ y, Y ≤ y → A < rate y) {ε : Rat} (hε : 0<ε) :
    ∃ Y, ∀ y, Y ≤ y → 0 ≤ classicalFraction (y*y) (2*y) + tail y ∧
      classicalFraction (y*y) (2*y) + tail y < ε := by
  have hhalf : 0 < ε/2 := (Rat.lt_div_iff (by decide : (0:Rat)<2)).mpr (by grind)
  have hdouble := Rat.div_mul_cancel (a := ε) (by decide : (2:Rat) ≠ 0)
  obtain ⟨Y, hY⟩ := hrate (max 0 (C/(ε/2)))
  refine ⟨max 1 (max Y (2/(ε/2)+1)), ?_⟩
  intro y hy
  have hy' : 0<y := by grind
  have htail := hbound y (by grind)
  have hrate' := hY y (by grind)
  have hpos : 0<rate y := by grind
  have hC' := (Rat.div_lt_iff hhalf).mp (by grind : C/(ε/2) < rate y)
  have ht : C/rate y < ε/2 := (Rat.div_lt_iff hpos).mpr (by grind)
  have hgg := (Rat.div_lt_iff hhalf).mp (by grind : (2:Rat)/(ε/2) < y+2)
  have hc : (2:Rat)/(y+2) < ε/2 := (Rat.div_lt_iff (by grind : 0<y+2)).mpr (by grind)
  have hnon := (classical_fraction_bounds (Rat.mul_pos hy' hy') (by grind : 0≤2*y)).1
  have hsq := classical_square_cut_fraction hy'
  grind

/-- Only the exponent sign in the supplied Fuchs–Slepian rate is an algebraic
question. The asymptotic estimate itself is a separate continuum result. -/
theorem slepian_rate_sign {α : Rat} (ha : 0<α) :
    (0 < 1-1/α ↔ 1 < α) ∧ (1-1/α = 0 ↔ α = 1) ∧ (1-1/α < 0 ↔ α < 1) := by
  have hlt := Rat.div_lt_iff (a := 1) (c := 1) ha
  have hgt := Rat.lt_div_iff (a := 1) (b := 1) ha
  grind

/-- Algebraic hypotheses for the formal-series sign reversal. In Weyl calculus,
reversing the sign of ℏ reverses the product of scalar symbols. This structure
assumes that identity; it does not construct the Moyal product. -/
structure ReversingProduct (A : Type) where
  prod : A → A → A
  one : A
  rev : A → A
  assoc (a b c) : prod (prod a b) c = prod a (prod b c)
  oneLeft (a) : prod one a = a
  oneRight (a) : prod a one = a
  revOne : rev one = one
  revProd (a b) : rev (prod a b) = prod (rev b) (rev a)

/-- Reversal fixes an inverse of an even denominator. In fact a one-sided
inverse suffices: reversal provides the other-sided inverse. -/
theorem reversal_fixes_inverse {A : Type} (D : ReversingProduct A) {den inv : A}
    (heven : D.rev den = den) (hr : D.prod den inv = D.one) : D.rev inv = inv := by
  have hl : D.prod (D.rev inv) den = D.one := by
    rw [← heven, ← D.revProd, hr, D.revOne]
  calc
    D.rev inv = D.prod (D.rev inv) D.one := (D.oneRight _).symm
    _ = D.prod (D.rev inv) (D.prod den inv) := congrArg (D.prod (D.rev inv)) hr.symm
    _ = D.prod (D.prod (D.rev inv) den) inv := (D.assoc _ _ _).symm
    _ = inv := by rw [hl, D.oneLeft]

/-- Odd-order inverse coefficients vanish pointwise under the ℏ-sign rule. The
odd coefficient of the formal complement `1 − L inv` then vanishes as well. -/
theorem odd_resolvent_coefficients_vanish {A : Type} (D : ReversingProduct A)
    {den inv : A} (heven : D.rev den = den) (hr : D.prod den inv = D.one)
    (coeff : Nat → A → Rat) (hodd : ∀ k a, coeff (2*k+1) (D.rev a) = -coeff (2*k+1) a)
    (L : Rat) (k : Nat) : coeff (2*k+1) inv = 0 ∧ -L * coeff (2*k+1) inv = 0 := by
  have h := hodd k inv
  rw [reversal_fixes_inverse D heven hr] at h
  grind

private theorem signed_product_envelope {v C : Rat} (a : Rat) (lo : -C ≤ v) (hi : v ≤ C) :
    -(max a (-a)*C) ≤ a*v ∧ a*v ≤ max a (-a)*C := by
  have mul (d : Rat) (hd : 0 ≤ d) : -(d*C) ≤ d*v ∧ d*v ≤ d*C := by
    have := Rat.mul_le_mul_of_nonneg_left lo hd
    have := Rat.mul_le_mul_of_nonneg_left hi hd
    grind
  by_cases h : 0 ≤ a
  · rw [show max a (-a) = a by grind]
    exact mul a h
  · rw [show max a (-a) = -a by grind]
    have := mul (-a) (by grind); grind

/-- A finite signed derivative combination inherits its local O(1/L) bounds.
The constants and local bounds on individual derivatives are independent inputs;
this gives no bound on integrals over an unbounded phase space. -/
theorem finite_derivative_sum_cutoff_bound {ι : Type} (terms : List ι)
    (a value C : ι → Rat) (L : Rat) (h : ∀ i ∈ terms, -C i ≤ L*value i ∧ L*value i ≤ C i) :
    let total := (terms.map (fun i => a i * value i)).sum;
    let envelope := (terms.map (fun i => max (a i) (-a i) * C i)).sum;
    -envelope ≤ L*total ∧ L*total ≤ envelope := by
  induction terms with
  | nil => simp
  | cons i l ih =>
    have ⟨hl, hr⟩ := h i (by simp)
    have ht := ih (fun j hj => h j (by simp [hj]))
    have hterm := signed_product_envelope (a i) hl hr
    dsimp only at ht ⊢
    simp only [List.map_cons, List.sum_cons]
    grind

end MehlerHardy
