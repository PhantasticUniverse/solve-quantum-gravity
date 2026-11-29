import Init.Data.Rat.Lemmas
import Init.Grind.Ordered.Rat

/-!
# Filtered cylinders, finite spectral reconstruction and gluing weights

Exact rational witnesses for Appendix E of arXiv:2611.34924v1 and the
finite pairing algebra in arXiv:2310.02189v3. The four namespaces separate
diagonal spectra, conditional energy-window bounds, reconstruction on a
finite grid, and multiplicities from many-boundary positivity. PROOF.md
specifies the links to the analytic and gravitational claims.
-/

namespace AppEAudit

private theorem rational_square_nonnegative (r : Rat) : 0 ≤ r * r := by
  rcases Rat.nonneg_total r with h | h
  · exact Rat.mul_nonneg h h
  · have hp := Rat.mul_nonneg h h
    grind

end AppEAudit

namespace AppEAudit.Cylinder

/-- Finite trace over the first N integer energy shells. -/
def partialTrace (f : Nat → Rat) : Nat → Rat
  | 0 => 0
  | n + 1 => partialTrace f n + f n

/-- Exponential cylinder on the unit-spacing ladder, q = exp(-s/hbar). -/
def ladder (q : Rat) (n : Nat) : Rat := partialTrace (fun j => q ^ j) n

private theorem ladder_telescopes (q : Rat) (n : Nat) :
    (1-q) * ladder q n + q^n = 1 := by
  induction n with
  | zero => simp [ladder, partialTrace, Rat.zero_add]
  | succ n ih =>
    change (1-q) * (ladder q n + q^n) + q^(n+1) = 1
    rw [Rat.pow_succ]
    grind

theorem cylinder_exact_remainder {q : Rat} (h : q < 1) (n : Nat) :
    1 / (1-q) - ladder q n = q^n / (1-q) := by
  have hn : 1-q ≠ 0 := by grind
  have h1 := Rat.div_mul_cancel (a := 1) hn
  have h2 := Rat.div_mul_cancel (a := q^n) hn
  have ht := ladder_telescopes q n
  grind

private theorem ladder_bounds_last {q : Rat} (hq : 0 < q) (h1 : q < 1) (n : Nat) :
    (n : Rat) * q^n ≤ ladder q n := by
  induction n with
  | zero => simp [ladder, partialTrace]
  | succ n ih =>
    change ((n+1 : Nat) : Rat) * q^(n+1) ≤ ladder q n + q^n
    rw [Rat.natCast_add, Rat.pow_succ]
    have hp := Rat.pow_nonneg (n := n) (Rat.le_of_lt hq)
    have hstep := Rat.mul_le_mul_of_nonneg_left (Rat.le_of_lt h1) hp
    have hcoeff : 0 ≤ (n : Rat)+1 := by have := Rat.natCast_nonneg (a := n); grind
    have := Rat.mul_le_mul_of_nonneg_left hstep hcoeff
    grind

private theorem rat_below_natural (x : Rat) : ∃ n : Nat, x < (n : Rat) := by
  refine ⟨(x.floor + 1).toNat, ?_⟩
  have h := Rat.lt_floor_add_one x
  have h' : x.floor + 1 ≤ (((x.floor+1).toNat : Nat) : Int) := by omega
  have := Rat.intCast_le_intCast.mpr h'
  rw [Rat.intCast_natCast] at this
  grind

/-- Quantified rational convergence without importing real analysis. -/
theorem ladder_trace_converges {q : Rat} (hq : 0 < q) (h1 : q < 1) :
    ∀ ε : Rat, 0 < ε → ∃ N : Nat, ∀ n ≥ N,
      0 ≤ 1 / (1-q) - ladder q n ∧ 1 / (1-q) - ladder q n < ε := by
  intro ε hε
  have hd : 0 < 1-q := by grind
  have hfactor := Rat.mul_pos (Rat.mul_pos hε hd) hd
  obtain ⟨N, hN⟩ := rat_below_natural (1 / (ε * (1-q) * (1-q)))
  refine ⟨N, ?_⟩
  intro n hn
  have hnn := Rat.natCast_le_natCast.mpr hn
  have hcut : 1 / (ε * (1-q) * (1-q)) < (n : Rat) := by grind
  have hbig := (Rat.div_lt_iff hfactor).mp hcut
  have hlast := ladder_bounds_last hq h1 n
  have hmul := Rat.mul_le_mul_of_nonneg_right hlast (Rat.le_of_lt hd)
  have htel := ladder_telescopes q n
  have hp := Rat.pow_pos (n := n) hq
  rw [cylinder_exact_remainder h1 n]
  constructor
  · exact Rat.le_of_lt ((Rat.lt_div_iff hd).mpr (by grind))
  · apply (Rat.div_lt_iff hd).mpr
    apply Rat.lt_of_mul_lt_mul_right (c := (n : Rat)*(1-q)) ?_ (Rat.mul_nonneg (Rat.natCast_nonneg) (Rat.le_of_lt hd))
    grind

/-- Divergence as positive lengths decrease to zero, q increasing to one. -/
theorem ladder_limit_unbounded_near_one (bound : Nat) :
    ∃ q₀ : Rat, 0 < q₀ ∧ q₀ < 1 ∧
      ∀ q : Rat, q₀ ≤ q → q < 1 → (bound : Rat) < 1 / (1-q) := by
  let b : Rat := bound
  have hb : 0 ≤ b := Rat.natCast_nonneg
  have hd : 0 < b+2 := by grind
  let q₀ := (b+1)/(b+2)
  have hcut : q₀*(b+2) = b+1 := Rat.div_mul_cancel (Rat.ne_of_lt hd).symm
  refine ⟨q₀, (Rat.lt_div_iff hd).mpr (by grind), (Rat.div_lt_iff hd).mpr (by grind), ?_⟩
  intro q hq h1
  have hstep := Rat.mul_le_mul_of_nonneg_right hq (Rat.le_of_lt hd)
  apply (Rat.lt_div_iff (by grind : 0 < 1-q)).mpr
  change b*(1-q) < 1
  grind

theorem unit_weight_count (n : Nat) : partialTrace (fun _ => 1) n = (n : Rat) := by
  induction n with
  | zero => rfl
  | succ n ih => simp [partialTrace, ih, Rat.natCast_add]

/-- A sampled compact-energy filter on E_j=j gives exact stabilization,
even with arbitrary finite shell multiplicities and a diagonal insertion. -/
theorem energy_filter_stabilizes (q : Rat) (mult : Nat → Nat) (g a : Nat → Rat)
    (K : Nat) (hs : ∀ j ≥ K, g j = 0) (n : Nat) (hn : K ≤ n) :
    partialTrace (fun j => (mult j : Rat) * a j * g j * q^j) n =
    partialTrace (fun j => (mult j : Rat) * a j * g j * q^j) K := by
  obtain ⟨d, rfl⟩ := Nat.exists_eq_add_of_le hn
  induction d with
  | zero => rfl
  | succ d ih =>
    change partialTrace _ (K+d) + _ = _
    rw [ih (by omega)]
    change _ + (mult (K+d) : Rat) * a (K+d) * g (K+d) * q^(K+d) = _
    rw [hs (K+d) (by omega)]
    simp [Rat.add_zero]

/-- On an infinitely degenerate zero-energy eigenspace even an energy filter
with g(0)=1 leaves unit weight on every vector, for any cylinder length. -/
theorem zero_energy_filtered_trace (g : Nat → Rat) (h : g 0 = 1) (q : Rat) (n : Nat) :
    partialTrace (fun _ => g 0 * q^(0 : Nat)) n = (n : Rat) := by
  simpa [h] using unit_weight_count n

/-- Multiplicity 2^j at energy j reduces the trace to the unit ladder at
2q. This is one fixed Hamiltonian at every cylinder length. -/
private theorem growing_degeneracy_reduction (q : Rat) (n : Nat) :
    partialTrace (fun j => ((2^j : Nat) : Rat) * q^j) n = ladder (2*q) n := by
  have hs (j : Nat) : ((2^j : Nat) : Rat) * q^j = (2*q)^j := by
    induction j with
    | zero => simp
    | succ j ih =>
      rw [Nat.pow_succ, Rat.natCast_mul, Rat.pow_succ, Rat.pow_succ]
      grind
  simp only [hs, ladder]

theorem doubling_shell_convergence {q : Rat} (hq : 0 < q) (h : q < 1/2) :
    ∀ ε : Rat, 0 < ε → ∃ N : Nat, ∀ n ≥ N,
      0 ≤ 1 / (1-2*q) - partialTrace (fun j => ((2^j : Nat) : Rat) * q^j) n ∧
      1 / (1-2*q) - partialTrace (fun j => ((2^j : Nat) : Rat) * q^j) n < ε := by
  simp only [growing_degeneracy_reduction]
  exact ladder_trace_converges (by grind) (by grind)

/-- At q=1/2 every shell carries total weight one, despite exact energy
filter stabilization. -/
theorem doubling_shell_critical_trace (n : Nat) :
    partialTrace (fun j => ((2^j : Nat) : Rat) * ((1:Rat)/2)^j) n = (n : Rat) := by
  rw [growing_degeneracy_reduction]
  have h : 2*((1:Rat)/2) = 1 := by grind
  have hp (j : Nat) : (1 : Rat)^j = 1 := by
    induction j with
    | zero => simp
    | succ j ih => simp [Rat.pow_succ, ih]
  simpa only [h, ladder, hp] using unit_weight_count n

theorem doubling_shell_lower_bound {q : Rat} (h : 1/2 ≤ q) (n : Nat) :
    (n : Rat) ≤ partialTrace (fun j => ((2^j : Nat) : Rat) * q^j) n := by
  have hq : (1 : Rat) ≤ 2*q := by grind
  have hs (j : Nat) : (1 : Rat) ≤ (2*q)^j := by
    induction j with
    | zero => simp
    | succ j ih =>
      rw [Rat.pow_succ]
      have hx := Rat.mul_le_mul_of_nonneg_right ih (c := 2*q) (by grind)
      grind
  rw [growing_degeneracy_reduction]
  induction n with
  | zero => simp [ladder, partialTrace]
  | succ n ih =>
    change ((n+1 : Nat) : Rat) ≤ ladder (2*q) n + (2*q)^n
    rw [Rat.natCast_add]
    have := hs n
    grind

end AppEAudit.Cylinder

namespace AppEAudit.Bands

/-- Each pair records an energy and its integer multiplicity. -/
def windowMass (R : Nat) (s : List (Nat × Nat)) : Nat :=
  (s.map fun (E, m) => if E ≤ R then m else 0).sum

def heat (q : Rat) (s : List (Nat × Nat)) : Rat :=
  (s.map fun (E, m) => (m : Rat) * q^E).sum

private theorem power_antitone {q : Rat} (hq : 0 < q) (h1 : q ≤ 1)
    {E R : Nat} (h : E ≤ R) : q^R ≤ q^E := by
  obtain ⟨k, rfl⟩ := Nat.exists_eq_add_of_le h
  induction k with
  | zero => exact Rat.le_refl
  | succ k ih =>
    rw [Nat.add_succ, Rat.pow_succ]
    have step := Rat.mul_le_mul_of_nonneg_left h1 (Rat.le_of_lt (Rat.pow_pos (n := E+k) hq))
    exact Rat.le_trans (by simpa using step) (ih (by omega))

/-- The total multiplicity in a bounded energy window is controlled by any
positive-length heat trace on the same sampled levels, as in (E.12). -/
private theorem heat_bounds_window {q : Rat} (hq : 0 < q) (h1 : q ≤ 1) (R : Nat)
    (s : List (Nat × Nat)) : (windowMass R s : Rat) * q^R ≤ heat q s := by
  induction s with
  | nil => simp [windowMass, heat, Rat.zero_mul]
  | cons item rest ih =>
    obtain ⟨E,m⟩ := item
    have nonneg : 0 ≤ (m : Rat) := Rat.natCast_nonneg
    simp only [windowMass, heat, List.map_cons, List.sum_cons] at ih ⊢
    by_cases hit : E ≤ R
    · have term := Rat.mul_le_mul_of_nonneg_left (power_antitone hq h1 hit) nonneg
      simp only [ite_eq_left hit, Rat.natCast_add, Rat.add_mul]
      grind
    · have term := Rat.mul_nonneg nonneg (Rat.le_of_lt (Rat.pow_pos (n := E) hq))
      simp only [ite_eq_right hit, Nat.zero_add]
      grind

/-- A cutoff-independent bound at one heat parameter gives a cutoff-independent
bound for every fixed window. No existence of that heat bound is assumed elsewhere. -/
theorem uniform_window_of_heat_bound {ι : Type} (samples : ι → List (Nat × Nat))
    {q B : Rat} (hq : 0 < q) (h1 : q ≤ 1) (hB : ∀ i, heat q (samples i) ≤ B)
    (R : Nat) (i : ι) : (windowMass R (samples i) : Rat) ≤ B / q^R := by
  have hp := Rat.pow_pos (n := R) hq
  apply Rat.le_of_mul_le_mul_right (c := q^R) _ hp
  rw [Rat.div_mul_cancel (Rat.ne_of_lt hp).symm]
  exact Rat.le_trans (heat_bounds_window hq h1 R (samples i)) (hB i)

/-- Positive integer multiplicities make the weighted window count an upper
bound on the number of sampled entries inside it. -/
theorem positive_shell_count_le_mass (R : Nat) (s : List (Nat × Nat))
    (hm : ∀ x ∈ s, 0 < x.2) :
    (s.filter (fun x => x.1 ≤ R)).length ≤ windowMass R s := by
  induction s with
  | nil => simp [windowMass]
  | cons x xs ih =>
    have hx := hm x (by simp)
    have ht := ih (fun y hy => hm y (by simp [hy]))
    by_cases h : x.1 ≤ R <;> simp [h, windowMass] at ht ⊢ <;> omega

/-- Given a finite list, summing its signed rational diagonal entries is bounded
on both sides by dimension times a uniform bound on their magnitudes (E.17). -/
theorem finite_diagonal_trace_bound (entries : List Rat) (B : Rat)
    (h : ∀ x ∈ entries, -B ≤ x ∧ x ≤ B) :
    -(entries.length : Rat)*B ≤ entries.sum ∧ entries.sum ≤ (entries.length : Rat)*B := by
  induction entries with
  | nil => simp [Rat.zero_mul]
  | cons x xs ih =>
    have hx := h x (by simp)
    have tail := ih (fun y hy => h y (by simp [hy]))
    simp only [List.length_cons, List.sum_cons, Rat.natCast_add, Rat.natCast_ofNat]
    grind

end AppEAudit.Bands

namespace AppEAudit.Filtered

/-- Polynomials in one cylinder step, written as finite rational preparations. -/
inductive Prep where
  | scalar : Rat → Prep
  | step : Prep
  | plus : Prep → Prep → Prep
  | times : Prep → Prep → Prep

def eval (x : Rat) : Prep → Rat
  | .scalar c => c
  | .step => x
  | .plus a b => eval x a + eval x b
  | .times a b => eval x a * eval x b

/-- A Lagrange preparation equal to one at a and zero at the other sampled nodes. -/
def selector (a : Rat) : List Rat → Prep
  | [] => .scalar 1
  | b :: rest =>
    if b = a then selector a rest
    else .times (.times (.plus .step (.scalar (-b))) (.scalar (a - b)⁻¹)) (selector a rest)

private theorem eval_selector (nodes : List Rat) (x a : Rat) (hx : x ∈ nodes ∨ x = a) :
    eval x (selector a nodes) = if x = a then 1 else 0 := by
  induction nodes with
  | nil => simp_all [selector, eval]
  | cons b bs ih =>
    by_cases hba : b = a
    · subst b
      simp only [selector, ↓reduceIte]
      apply ih
      grind
    · simp only [selector, ite_eq_right hba, eval, ← Rat.sub_eq_add_neg]
      by_cases hxa : x = a
      · subst x
        have hne : a - b ≠ 0 := by grind
        simp [Rat.mul_inv_cancel _ hne, ih (Or.inr rfl)]
      · by_cases hxb : x = b
        · subst x
          simp [hxa, Rat.sub_self]
        · have hmem : x ∈ bs := by simpa [hxa, hxb] using hx
          simp [ih (Or.inl hmem), hxa]

/-- Sum preparations for each desired coordinate, keeping a fixed interpolation grid. -/
def synth (nodes : List Rat) (v : Rat → Rat) : List Rat → Prep
  | [] => .scalar 0
  | a :: rest => .plus (.times (.scalar (v a)) (selector a nodes)) (synth nodes v rest)

private theorem eval_synth (nodes selected : List Rat) (v : Rat → Rat) (x : Rat)
    (hx : x ∈ nodes) (h : selected.Nodup) :
    eval x (synth nodes v selected) = if x ∈ selected then v x else 0 := by
  induction selected with
  | nil => simp [synth, eval]
  | cons a rest ih =>
    obtain ⟨ha, hr⟩ := List.nodup_cons.mp h
    simp only [synth, eval, eval_selector nodes x a (Or.inl hx), ih hr, List.mem_cons]
    by_cases hxa : x = a
    · subst x
      simp [ha, Rat.add_zero]
    · simp [hxa, Rat.zero_add]

/-- Reflected gluing form on a finite set of cylinder eigenvalues. -/
def pair (w : Rat → Rat) (p q : Prep) : List Rat → Rat
  | [] => 0
  | x :: xs => w x * (eval x p * eval x q) + pair w p q xs

private theorem pair_self_nonneg (nodes : List Rat) (w : Rat → Rat) (p : Prep)
    (hw : ∀ x ∈ nodes, 0 < w x) : 0 ≤ pair w p p nodes := by
  induction nodes with
  | nil => exact Rat.le_refl
  | cons x xs ih =>
    have htail := ih (fun y hy => hw y (List.mem_cons_of_mem _ hy))
    have hwx := hw x (List.mem_cons_self)
    simp only [pair]
    apply Rat.add_nonneg _ htail
    apply Rat.mul_nonneg (Rat.le_of_lt hwx)
    exact rational_square_nonnegative _

private theorem null_preparations_iff_zero_on_nodes (nodes : List Rat) (w : Rat → Rat) (p : Prep)
    (hw : ∀ x ∈ nodes, 0 < w x) :
    pair w p p nodes = 0 ↔ ∀ x ∈ nodes, eval x p = 0 := by
  induction nodes with
  | nil => simp [pair]
  | cons x xs ih =>
    have ht : ∀ y ∈ xs, 0 < w y := fun y hy => hw y (List.mem_cons_of_mem _ hy)
    have htail := pair_self_nonneg xs w p ht
    have hwx := hw x List.mem_cons_self
    constructor
    · intro h
      simp only [pair] at h
      have hsq : 0 ≤ eval x p * eval x p := rational_square_nonnegative _
      have hpiece := Rat.mul_nonneg (Rat.le_of_lt hwx) hsq
      have hzero : w x * (eval x p * eval x p) = 0 := by grind
      have htailzero : pair w p p xs = 0 := by grind
      have hex : eval x p = 0 := by
        rcases Rat.mul_eq_zero.mp hzero with hz | hz
        · exact False.elim (Rat.ne_of_gt hwx hz)
        · rcases Rat.mul_eq_zero.mp hz with h | h <;> exact h
      exact List.forall_mem_cons.mpr ⟨hex, (ih ht).mp htailzero⟩
    · intro h
      obtain ⟨h0, hrest⟩ := List.forall_mem_cons.mp h
      simp [pair, h0, (ih ht).mpr hrest, Rat.zero_add]

private theorem pair_selector (nodes selected : List Rat) (w : Rat → Rat) (a : Rat)
    (hsub : ∀ x ∈ selected, x ∈ nodes) (h : selected.Nodup) :
    pair w (selector a nodes) (selector a nodes) selected = if a ∈ selected then w a else 0 := by
  induction selected with
  | nil => simp [pair]
  | cons x xs ih =>
    obtain ⟨hx, hr⟩ := List.nodup_cons.mp h
    have hs : ∀ y ∈ xs, y ∈ nodes := fun y hy => hsub y (List.mem_cons_of_mem _ hy)
    simp only [pair, eval_selector nodes x a (Or.inl (hsub x List.mem_cons_self)), ih hs hr, List.mem_cons]
    by_cases hxa : x = a
    · subst x
      simp [hx, Rat.add_zero]
    · simp [hxa, Ne.symm hxa, Rat.zero_add]

/-- Equal diagonal reflected pairings determine every weight on a common finite grid. -/
private theorem equal_polynomial_norms_identify_weights (nodes : List Rat) (h : nodes.Nodup)
    (u w : Rat → Rat) (hm : ∀ p : Prep, pair u p p nodes = pair w p p nodes) :
    ∀ x ∈ nodes, u x = w x := by
  intro x hx
  have he := hm (selector x nodes)
  simpa only [pair_selector nodes nodes _ x (fun _ hmem => hmem) h, ite_eq_left hx] using he

/-- On the grid, inserting two cylinder steps is a reflected product of single steps. -/
theorem pair_after_two_steps (nodes : List Rat) (w : Rat → Rat) (p q : Prep) :
    pair w p (.times .step (.times .step q)) nodes =
      pair w (.times .step p) (.times .step q) nodes := by
  induction nodes with
  | nil => rfl
  | cons x xs ih =>
    simp only [pair, eval, ih]
    grind

private theorem pair_after_step (nodes : List Rat) (w : Rat → Rat) (p q : Prep) :
    pair w p (.times .step q) nodes = pair (fun x => x * w x) p q nodes := by
  induction nodes with
  | nil => rfl
  | cons x xs ih =>
    simp only [pair, eval, ih]
    grind

/-- Matching reflected polynomial data with one positive-length step determines
the undamped weights, even if one description assigns zero weight to a grid point. -/
theorem equal_step_pairings_identify_weights (nodes : List Rat) (h : nodes.Nodup)
    (hpos : ∀ x ∈ nodes, 0 < x) (u w : Rat → Rat)
    (hm : ∀ p : Prep, pair u p (.times .step p) nodes = pair w p (.times .step p) nodes) :
    ∀ x ∈ nodes, u x = w x := by
  have hdamped : ∀ p : Prep, pair (fun x => x * u x) p p nodes =
      pair (fun x => x * w x) p p nodes := fun p => by
    simpa only [pair_after_step] using hm p
  intro x hx
  have he := equal_polynomial_norms_identify_weights nodes h _ _ hdamped x hx
  have hn := Rat.ne_of_gt (hpos x hx)
  change x * u x = x * w x at he
  calc
    u x = (x⁻¹ * x) * u x := by rw [Rat.inv_mul_cancel _ hn, Rat.one_mul]
    _ = (x⁻¹ * x) * w x := by rw [Rat.mul_assoc, he, ← Rat.mul_assoc]
    _ = w x := by rw [Rat.inv_mul_cancel _ hn, Rat.one_mul]

/-- Quotient by equality at the sampled energies; the theorem below identifies
this relation with null differences for a positive reflected pairing. -/
def gridRelation (nodes : List Rat) : Setoid Prep where
  r p q := ∀ x ∈ nodes, eval x p = eval x q
  iseqv := ⟨fun _ _ _ => rfl, fun h x hx => (h x hx).symm,
    fun h₁ h₂ x hx => (h₁ x hx).trans (h₂ x hx)⟩

def difference (p q : Prep) : Prep := .plus p (.times (.scalar (-1)) q)

theorem grid_classes_equal_iff_null_difference (nodes : List Rat) (w : Rat → Rat)
    (hw : ∀ x ∈ nodes, 0 < w x) (p q : Prep) :
    Quotient.mk (gridRelation nodes) p = Quotient.mk _ q ↔
      pair w (difference p q) (difference p q) nodes = 0 := by
  rw [null_preparations_iff_zero_on_nodes _ _ _ hw]
  constructor
  · intro h x hx
    have he : eval x p = eval x q := (Quotient.exact h) x hx
    simp only [difference, eval]
    grind
  · intro h
    apply Quotient.sound
    intro x hx
    have he := h x hx
    simp only [difference, eval] at he
    grind

abbrev Coordinates (nodes : List Rat) := {x : Rat // x ∈ nodes} → Rat

def readCoordinates (nodes : List Rat) : Quotient (gridRelation nodes) → Coordinates nodes :=
  Quotient.lift (fun p x => eval x.val p)
    (fun _ _ h => funext (fun x => h x.val x.property))

def prepareCoordinates (nodes : List Rat) (v : Coordinates nodes) : Quotient (gridRelation nodes) :=
  let extend := fun x => if hx : x ∈ nodes then v ⟨x, hx⟩ else 0
  Quotient.mk _ (synth nodes extend nodes)

def stepOnClasses (nodes : List Rat) : Quotient (gridRelation nodes) → Quotient (gridRelation nodes) :=
  Quotient.lift (fun p => Quotient.mk _ (.times .step p)) (fun _ _ h =>
    Quotient.sound (fun x hx => congrArg (fun v => x*v) (h x hx)))

/-- Explicit inverse maps for the finite null quotient and its diagonal cylinder action. -/
theorem grid_interpolation_inverse_and_step (nodes : List Rat) (hd : nodes.Nodup) :
    (∀ v, readCoordinates nodes (prepareCoordinates nodes v) = v) ∧
    (∀ z, prepareCoordinates nodes (readCoordinates nodes z) = z) ∧
    (∀ z (x : {x : Rat // x ∈ nodes}),
      readCoordinates nodes (stepOnClasses nodes z) x = x.val * readCoordinates nodes z x) := by
  have hj (v : Coordinates nodes) : readCoordinates nodes (prepareCoordinates nodes v) = v := by
    funext x
    unfold prepareCoordinates readCoordinates
    change eval x.val (synth nodes _ nodes) = v x
    rw [eval_synth nodes nodes _ x.val x.property hd]
    simp [x.property]
  refine ⟨hj, ?_, ?_⟩
  · intro z
    induction z using Quotient.inductionOn with
    | _ p =>
      apply Quotient.sound
      intro x hx
      exact congrFun (hj (readCoordinates nodes (Quotient.mk _ p))) ⟨x, hx⟩
  · intro z x
    induction z using Quotient.inductionOn with
    | _ p => rfl

end AppEAudit.Filtered

namespace AppEAudit.Weights

/- A relative permutation of n pairings is encoded by building its disjoint
cycles in order of increasing label. The last label is either a singleton
or inserted immediately after one of the n old labels. Erasing that last
label reverses the construction. -/
inductive Pairing : Nat → Type where
  | empty : Pairing 0
  | singleton {n : Nat} (p : Pairing n) : Pairing (n+1)
  | splice {n : Nat} (afterLabel : Fin n) (p : Pairing n) : Pairing (n+1)

def extensions {n : Nat} (p : Pairing n) : List (Pairing (n+1)) :=
  .singleton p :: (List.finRange n).map (fun i => .splice i p)

def pairings : (n : Nat) → List (Pairing n)
  | 0 => [.empty]
  | n+1 => (pairings n).flatMap extensions

private theorem every_pairing_enumerated {n : Nat} (p : Pairing n) : p ∈ pairings n := by
  induction p with
  | empty => simp [pairings]
  | singleton p ih =>
    apply List.mem_flatMap.mpr
    exact ⟨p, ih, by simp [extensions]⟩
  | splice i p ih =>
    apply List.mem_flatMap.mpr
    exact ⟨p, ih, by simp [extensions]⟩

def eraseLast {n : Nat} : Pairing (n+1) → Pairing n
  | .singleton p => p
  | .splice _ p => p

private theorem erase_extension {n : Nat} {p : Pairing n} {q : Pairing (n+1)}
    (h : q ∈ extensions p) : eraseLast q = p := by
  simp [extensions] at h
  rcases h with rfl | ⟨i, rfl⟩ <;> rfl

private theorem pairings_without_repetitions (n : Nat) : (pairings n).Nodup := by
  induction n with
  | zero => simp [pairings]
  | succ n ih =>
    apply List.pairwise_flatMap.mpr
    constructor
    · intro p _
      apply List.nodup_cons.mpr
      refine ⟨by simp, ?_⟩
      exact (List.nodup_finRange n).map (fun i => Pairing.splice i p) (by grind)
    · apply ih.imp
      intro a b hab x hx y hy hxy
      subst y
      exact hab ((erase_extension hx).symm.trans (erase_extension hy))

/-- Factorization gives one factor c per closed cycle. Splicing does not
change the cycle count, and reverses permutation parity. -/
def signedWeight (c : Rat) {n : Nat} : Pairing n → Rat
  | .empty => 1
  | .singleton p => c * signedWeight c p
  | .splice _ p => -signedWeight c p

/-- One relative permutation sum equals the antisymmetrizer norm divided by
the positive number n! of choices of the bra permutation (CDMW 4.32-4.35). -/
def signedSum (c : Rat) (n : Nat) : Rat :=
  ((pairings n).map (signedWeight c)).sum

private theorem constant_sum {α : Type} (xs : List α) (x : Rat) :
    (xs.map (fun _ => x)).sum = (xs.length : Rat)*x := by
  induction xs with
  | nil => simp
  | cons a t ih => simp [ih, Rat.natCast_add]; grind

private theorem extension_sum (c : Rat) {n : Nat} (p : Pairing n) :
    ((extensions p).map (signedWeight c)).sum = (c - (n : Rat))*signedWeight c p := by
  simp only [extensions, List.map_cons, signedWeight, List.sum_cons, List.map_map]
  change c * signedWeight c p + ((List.finRange n).map (fun _ => -signedWeight c p)).sum = _
  rw [constant_sum, List.length_finRange]
  grind

private theorem extension_sum_list (c : Rat) {n : Nat} (xs : List (Pairing n)) :
    (((xs.flatMap extensions).map (signedWeight c)).sum) =
      (c - (n : Rat))*(xs.map (signedWeight c)).sum := by
  induction xs with
  | nil => simp
  | cons p t ih =>
    simp only [List.flatMap_cons, List.map_append, List.sum_append, List.map_cons, List.sum_cons]
    rw [extension_sum, ih]
    grind

theorem signed_sum_recurrence (c : Rat) (n : Nat) :
    signedSum c (n+1) = (c - (n : Rat))*signedSum c n :=
  extension_sum_list c (pairings n)

private theorem positive_through (c : Rat) (k : Nat) (lo : (k : Rat) < c)
    (n : Nat) (hn : n ≤ k+1) : 0 < signedSum c n := by
  induction n with
  | zero => change (0 : Rat) < 1 + 0; grind
  | succ n ih =>
    have h : (n : Rat) ≤ k := Rat.natCast_le_natCast.mpr (by omega)
    rw [signed_sum_recurrence]
    exact Rat.mul_pos (by grind) (ih (by omega))

theorem first_negative (c : Rat) (k : Nat) (lo : (k : Rat) < c)
    (hi : c < (k+1 : Nat)) :
    (∀ n, n ≤ k+1 → 0 < signedSum c n) ∧ signedSum c (k+2) < 0 := by
  refine ⟨positive_through c k lo, ?_⟩
  rw [signed_sum_recurrence]
  have hp := positive_through c k lo (k+1) (Nat.le_refl _)
  have hf : 0 < ((k+1 : Nat) : Rat) - c := by grind
  have hm := Rat.mul_pos hf hp
  grind

private theorem all_orders_nonnegative_forces_integer (c : Rat) (hc : 0 < c)
    (positive : ∀ n, 0 ≤ signedSum c n) : ∃ k : Nat, 0 < k ∧ c = k := by
  have floorNonnegative : 0 ≤ c.floor := Rat.le_floor_iff.mpr (by grind)
  let k := c.floor.toNat
  have hcast : (k : Rat) = (c.floor : Rat) := by
    rw [← Rat.intCast_natCast, Int.toNat_of_nonneg floorNonnegative]
  have hlo : (k : Rat) ≤ c := by rw [hcast]; exact Rat.floor_le _
  have hhi : c < ((k+1 : Nat) : Rat) := by
    have := Rat.lt_floor_add_one c
    simpa [Rat.natCast_add, hcast] using this
  by_cases heq : c = (k : Rat)
  · exact ⟨k, Rat.natCast_lt_natCast.mp (by simpa [heq] using hc), heq⟩
  · have hneg := (first_negative c k (by grind) hhi).2
    have hpos := positive (k+2)
    grind

/-- The closure functional is arbitrary until singleton factorization and
idempotent splicing are imposed. Positivity is a separate hypothesis on
the signed sums of these very amplitudes. -/
theorem factorized_positive_closures_force_integer
    (c : Rat) (hc : 0 < c) (A : (n : Nat) → Pairing n → Rat)
    (empty : A 0 .empty = 1)
    (factorize : ∀ n (p : Pairing n), A (n+1) (.singleton p) = c*A n p)
    (idempotent : ∀ n (p : Pairing n) (i : Fin n), A (n+1) (.splice i p) = A n p)
    (positive : ∀ n, 0 ≤ ((pairings n).map (fun p => signedWeight 1 p * A n p)).sum) :
    ∃ k : Nat, 0 < k ∧ c = k := by
  have weight : ∀ {n} (p : Pairing n), signedWeight 1 p * A n p = signedWeight c p := by
    intro n p
    induction p with
    | empty => simp [signedWeight, empty]
    | singleton p ih => simp only [signedWeight, factorize]; grind
    | splice i p ih => simp only [signedWeight, idempotent]; grind
  apply all_orders_nonnegative_forces_integer c hc
  intro n
  simpa only [weight, signedSum] using (positive n)

theorem integer_weight_has_nonnegative_sums (k n : Nat) :
    0 ≤ signedSum k n ∧ (k < n → signedSum k n = 0) := by
  induction n with
  | zero =>
    change (0 : Rat) ≤ 1+0 ∧ (k < 0 → 1+0 = (0 : Rat))
    grind
  | succ n ih =>
    rw [signed_sum_recurrence]
    by_cases h : n < k
    · have := Rat.natCast_lt_natCast.mpr h
      exact ⟨Rat.mul_nonneg (by grind) ih.1, by omega⟩
    · by_cases eq : n = k
      · subst n; grind
      · have hz := ih.2 (by omega)
        simp [hz]

/-- Gram form of the identity and swapped pairings with two copies: equal
pairings close two cycles; opposite pairings close one. Coefficients here
are rational; real and imaginary parts give separate copies of this form. -/
def fourBoundaryGram (c x y : Rat) : Rat :=
  c*c*x*x + c*x*y + c*y*x + c*c*y*y

/-- Drop multiplicativity on disjoint nonempty components. Every gluing in
a nonempty sector then has the same amplitude, including the diagonal. -/
def unfactoredClosure (c : Rat) : (n : Nat) → Pairing n → Rat
  | 0, _ => 1
  | _+1, _ => c

private theorem sum_scaled {ι : Type} (xs : List ι) (a : Rat) (w : ι → Rat) :
    (xs.map (fun i => a*w i)).sum = a*(xs.map w).sum := by
  induction xs with
  | nil => simp
  | cons i xs ih => simp only [List.map_cons, List.sum_cons, ih]; grind

/-- For any labelling and gluing map, the nonempty-sector Gram form with
constant amplitudes is half the square of the coefficient sum. Yet two
disconnected singleton loops have amplitude 1/2 instead of (1/2)^2. -/
theorem nonfactorizing_half_has_positive_grams :
    (∀ {ι : Type} (n : Nat) (xs : List ι) (w : ι → Rat)
        (glue : ι → ι → Pairing (n+1)),
        0 ≤ (xs.map (fun i => (xs.map (fun j =>
          (w i * unfactoredClosure (1/2) (n+1) (glue i j)) * w j)).sum)).sum) ∧
    (unfactoredClosure (1/2) 2 (.singleton (.singleton .empty)) ≠
      (unfactoredClosure (1/2) 1 (.singleton .empty))^2) := by
  constructor
  · intro ι n xs w glue
    simp only [unfactoredClosure, sum_scaled]
    have form : (fun i => (w i * (1/2 : Rat)) * (xs.map w).sum) =
        (fun i => ((1/2 : Rat)*(xs.map w).sum) * w i) := by funext i; grind
    rw [form, sum_scaled]
    have sq := rational_square_nonnegative (xs.map w).sum
    grind
  · unfold unfactoredClosure
    grind

/-- On the single scalar sector the closed norm of u+i v is c(u²+v²),
so ordinary two-boundary positivity alone permits every c>0. -/
theorem scalar_two_boundary_positive (c : Rat) (hc : 0 < c) (u v : Rat) :
    0 ≤ c*(u*u+v*v) :=
  Rat.mul_nonneg (by grind) (Rat.add_nonneg (rational_square_nonnegative u) (rational_square_nonnegative v))

/-- All coefficient pairs for the two possible gluings are nonnegative
exactly above the four-boundary threshold, for positive c. -/
theorem four_boundary_threshold (c : Rat) (hc : 0 < c) :
    (∀ x y, 0 ≤ fourBoundaryGram c x y) ↔ 1 ≤ c := by
  constructor
  · intro pos
    have h := pos 1 (-1)
    unfold fourBoundaryGram at h
    by_cases hlow : c < 1
    · have hp := Rat.mul_pos hc (show 0 < 1-c by grind)
      grind
    · grind
  · intro h x y
    have heq : fourBoundaryGram c x y =
        (c*(c-1))*(x*x+y*y) + c*((x+y)*(x+y)) := by unfold fourBoundaryGram; grind
    rw [heq]
    have hn : 0 ≤ c := by grind
    exact Rat.add_nonneg
      (Rat.mul_nonneg (Rat.mul_nonneg hn (by grind))
        (Rat.add_nonneg (rational_square_nonnegative x) (rational_square_nonnegative y)))
      (Rat.mul_nonneg hn (rational_square_nonnegative (x+y)))

theorem half_and_three_halves_distinguished :
    fourBoundaryGram (1/2) 1 (-1) = -1/2 ∧
    (∀ x y, 0 ≤ fourBoundaryGram (3/2) x y) ∧
    signedSum (3/2) 3 = -3/8 := by
  refine ⟨by unfold fourBoundaryGram; grind, ?_, ?_⟩
  rotate_left
  · change signedSum (3/2) (2+1) = -3/8
    rw [signed_sum_recurrence, signed_sum_recurrence, signed_sum_recurrence]
    change (3/2 - (2:Nat)) * ((3/2 - (1:Nat)) * ((3/2 - (0:Nat))*(1+0))) = (-3/8 : Rat)
    grind
  exact (four_boundary_threshold (3/2) (by grind)).mpr (by grind)

end AppEAudit.Weights
