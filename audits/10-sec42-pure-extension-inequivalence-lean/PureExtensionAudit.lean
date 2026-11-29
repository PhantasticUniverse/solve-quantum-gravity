/-!
# Audit 10: pure extensions of an incoming type I subfactor (footnote 20, arXiv:2611.34924v1)

Dependency-free Lean 4 (core `Init` only), exact integer arithmetic throughout. Footnote 20 (p. 38)
defers whether different pure extensions `ω` of the incoming Gaussian state (Sec. 4.2, Eqs. 4.11, 4.16,
4.17) give unitarily equivalent representations for the same range of clock readings. This file proves
finite-dimensional and abstract-algebraic statements that isolate the mechanism; it does not model the
paper's null-cone algebra.

* Part I    finite sums over index lists.
* Part II   Hermitian positive semidefinite matrices with Gaussian-integer entries (real part `R`
            symmetric, imaginary part `S` antisymmetric), positivity tested on every Gaussian-integer
            vector; a zero diagonal entry forces a zero row.
* Part III  decoupling on `M_n ⊗ M_m`: a positive functional restricting to the vector state of `e_x0`
            on `M_n ⊗ 1` is `e_x0 e_x0^* ⊗ σ`, factorizes as `ω_0(a) * φ(b)`, and such extensions are in
            bijection with positive functionals `φ` on the relative commutant `1 ⊗ M_m`.
* Part IV   abstract cyclic representations: a central projection with full weight in `ω₁` and zero
            weight in `ω₂` kills every intertwiner, also after compressing by any element `P` (such as an
            incoming clock projection).
* Part V    two explicit pure extensions on `M_2 ⊕ M_2 = M_2 ⊗ (ℂ ⊕ ℂ)` (real integer model) that agree
            on all of `M_2 ⊗ 1`, including an incoming clock and its spectral projection, with irreducible
            and mutually inequivalent GNS representations.
* Part VI   contrasts: abelian relative commutant (extensions are point mixtures) and simple relative
            commutant (trivial center; basis pure extensions conjugate under `1 ⊗ U`).
* Part VII  contrast: a pure state of the diagonal MASA of `M_L` extends uniquely (a finite-dimensional
            shadow of the Kadison–Singer setting, not the infinite-dimensional theorem).
-/

namespace PureExtensionAudit

/-! ## Part I: finite sums over index lists -/

/-- Sum of an integer-valued function over a list of indices. -/
def lsum {ι : Type} : List ι → (ι → Int) → Int
  | [], _ => 0
  | x :: xs, f => f x + lsum xs f

@[simp] theorem lsum_nil {ι : Type} (f : ι → Int) : lsum [] f = 0 := rfl

@[simp] theorem lsum_cons {ι : Type} (x : ι) (xs : List ι) (f : ι → Int) :
    lsum (x :: xs) f = f x + lsum xs f := rfl

theorem lsum_congr {ι : Type} (l : List ι) (f g : ι → Int) (h : ∀ i, i ∈ l → f i = g i) :
    lsum l f = lsum l g := by
  induction l with
  | nil => rfl
  | cons x xs ih =>
    simp only [lsum_cons]
    rw [h x (List.mem_cons_self), ih (fun i hi => h i (List.mem_cons_of_mem x hi))]

theorem lsum_eq_zero_of_forall {ι : Type} (l : List ι) (f : ι → Int) (h : ∀ i, i ∈ l → f i = 0) :
    lsum l f = 0 := by
  induction l with
  | nil => rfl
  | cons x xs ih =>
    simp only [lsum_cons]
    rw [h x (List.mem_cons_self), ih (fun i hi => h i (List.mem_cons_of_mem x hi))]
    rfl

theorem lsum_add {ι : Type} (l : List ι) (f g : ι → Int) :
    lsum l (fun i => f i + g i) = lsum l f + lsum l g := by
  induction l with
  | nil => rfl
  | cons x xs ih => simp only [lsum_cons, ih]; omega

theorem lsum_sub {ι : Type} (l : List ι) (f g : ι → Int) :
    lsum l (fun i => f i - g i) = lsum l f - lsum l g := by
  induction l with
  | nil => rfl
  | cons x xs ih => simp only [lsum_cons, ih]; omega

theorem lsum_mul_left {ι : Type} (l : List ι) (c : Int) (f : ι → Int) :
    lsum l (fun i => c * f i) = c * lsum l f := by
  induction l with
  | nil => simp
  | cons x xs ih => simp only [lsum_cons, ih, Int.mul_add]

theorem lsum_nonneg {ι : Type} (l : List ι) (f : ι → Int) (h : ∀ i, i ∈ l → 0 ≤ f i) :
    0 ≤ lsum l f := by
  induction l with
  | nil => simp
  | cons x xs ih =>
    simp only [lsum_cons]
    have h1 := h x (List.mem_cons_self)
    have h2 := ih (fun i hi => h i (List.mem_cons_of_mem x hi))
    omega

/-- A sum of nonnegative terms vanishes only if every term vanishes. -/
theorem lsum_eq_zero_imp_terms_zero {ι : Type} (l : List ι) (f : ι → Int)
    (h : ∀ i, i ∈ l → 0 ≤ f i) (hs : lsum l f = 0) : ∀ i, i ∈ l → f i = 0 := by
  induction l with
  | nil => intro i hi; cases hi
  | cons x xs ih =>
    simp only [lsum_cons] at hs
    have h1 := h x (List.mem_cons_self)
    have h2 := lsum_nonneg xs f (fun i hi => h i (List.mem_cons_of_mem x hi))
    intro i hi
    rcases List.mem_cons.mp hi with hix | hixs
    · subst hix; omega
    · exact ih (fun j hj => h j (List.mem_cons_of_mem x hj)) (by omega) i hixs

/-- On a duplicate-free list, a function supported at one member sums to its value there. -/
theorem lsum_single {ι : Type} [DecidableEq ι] (l : List ι) (hnd : l.Nodup) (x : ι) (hx : x ∈ l)
    (f : ι → Int) (h : ∀ i, i ∈ l → i ≠ x → f i = 0) : lsum l f = f x := by
  induction l with
  | nil => cases hx
  | cons y ys ih =>
    simp only [lsum_cons]
    have hnd' := List.nodup_cons.mp hnd
    by_cases hyx : y = x
    · subst hyx
      have hz : lsum ys f = 0 :=
        lsum_eq_zero_of_forall ys f (fun i hi => h i (List.mem_cons_of_mem y hi)
          (fun hiy => hnd'.1 (hiy ▸ hi)))
      omega
    · have hfy : f y = 0 := h y (List.mem_cons_self) hyx
      have hxs : x ∈ ys := by
        rcases List.mem_cons.mp hx with h' | h'
        · exact absurd h'.symm hyx
        · exact h'
      rw [hfy, ih hnd'.2 hxs (fun i hi hne => h i (List.mem_cons_of_mem y hi) hne)]
      omega

theorem lsum_append {ι : Type} (l₁ l₂ : List ι) (f : ι → Int) :
    lsum (l₁ ++ l₂) f = lsum l₁ f + lsum l₂ f := by
  induction l₁ with
  | nil => simp
  | cons x xs ih => simp only [List.cons_append, lsum_cons, ih]; omega

theorem lsum_map {ι κ : Type} (l : List ι) (g : ι → κ) (f : κ → Int) :
    lsum (l.map g) f = lsum l (fun i => f (g i)) := by
  induction l with
  | nil => rfl
  | cons x xs ih => simp only [List.map_cons, lsum_cons, ih]

/-! ### Product index lists -/

/-- The list of index pairs `(i, a)` with `i ∈ LI`, `a ∈ LJ` (basis of `ℂ^n ⊗ ℂ^m`). -/
def pl {I J : Type} (LI : List I) (LJ : List J) : List (I × J) :=
  LI.flatMap (fun i => LJ.map (fun a => (i, a)))

theorem mem_pl {I J : Type} (LI : List I) (LJ : List J) (i : I) (a : J) :
    (i, a) ∈ pl LI LJ ↔ i ∈ LI ∧ a ∈ LJ := by
  unfold pl
  simp only [List.mem_flatMap, List.mem_map, Prod.mk.injEq]
  constructor
  · rintro ⟨i', hi', a', ha', rfl, rfl⟩; exact ⟨hi', ha'⟩
  · rintro ⟨hi, ha⟩; exact ⟨i, hi, a, ha, rfl, rfl⟩

theorem mem_pl' {I J : Type} (LI : List I) (LJ : List J) (p : I × J) :
    p ∈ pl LI LJ ↔ p.1 ∈ LI ∧ p.2 ∈ LJ := by
  cases p; exact mem_pl LI LJ _ _

theorem nodup_map_pair {I J : Type} (i : I) (l : List J) (h : l.Nodup) :
    (l.map (fun a => (i, a))).Nodup := by
  induction l with
  | nil => exact List.nodup_nil
  | cons a as ih =>
    have h' := List.nodup_cons.mp h
    rw [List.map_cons, List.nodup_cons]
    refine ⟨?_, ih h'.2⟩
    intro hm
    rcases List.mem_map.mp hm with ⟨b, hb, hba⟩
    cases hba
    exact h'.1 hb

theorem nodup_pl {I J : Type} (LI : List I) (LJ : List J) (hI : LI.Nodup) (hJ : LJ.Nodup) :
    (pl LI LJ).Nodup := by
  induction LI with
  | nil => exact List.nodup_nil
  | cons i is ih =>
    have hI' := List.nodup_cons.mp hI
    have heq : pl (i :: is) LJ = LJ.map (fun a => (i, a)) ++ pl is LJ := by
      simp [pl, List.flatMap_cons]
    rw [heq, List.nodup_append]
    refine ⟨nodup_map_pair i LJ hJ, ih hI'.2, ?_⟩
    intro p hp q hq hpq
    subst hpq
    rcases List.mem_map.mp hp with ⟨b, _, hb⟩
    subst hb
    exact hI'.1 ((mem_pl is LJ i b).mp hq).1

theorem lsum_pl {I J : Type} (LI : List I) (LJ : List J) (f : I × J → Int) :
    lsum (pl LI LJ) f = lsum LI (fun i => lsum LJ (fun a => f (i, a))) := by
  induction LI with
  | nil => rfl
  | cons i is ih =>
    have heq : pl (i :: is) LJ = LJ.map (fun a => (i, a)) ++ pl is LJ := by
      simp [pl, List.flatMap_cons]
    rw [heq, lsum_append, lsum_map, ih]
    rfl

/-! ## Part II: Hermitian positive semidefinite forms with Gaussian-integer entries -/

/-- Real bilinear pairing `u^T M w = Σ_p Σ_q u p * M p q * w q` over the index list `L`. -/
def bil {ι : Type} (L : List ι) (M : ι → ι → Int) (u w : ι → Int) : Int :=
  lsum L (fun p => lsum L (fun q => u p * M p q * w q))

/-- Coordinate (Kronecker-delta) vector. -/
noncomputable def dlt {ι : Type} (a : ι) : ι → Int := fun p => @ite _ (p = a) (Classical.propDecidable _) 1 0

theorem bil_add_left {ι : Type} (L : List ι) (M : ι → ι → Int) (u u' w : ι → Int) :
    bil L M (fun p => u p + u' p) w = bil L M u w + bil L M u' w := by
  unfold bil
  rw [← lsum_add]
  apply lsum_congr; intro p _
  rw [← lsum_add]
  apply lsum_congr; intro q _
  grind

theorem bil_add_right {ι : Type} (L : List ι) (M : ι → ι → Int) (u w w' : ι → Int) :
    bil L M u (fun q => w q + w' q) = bil L M u w + bil L M u w' := by
  unfold bil
  rw [← lsum_add]
  apply lsum_congr; intro p _
  rw [← lsum_add]
  apply lsum_congr; intro q _
  grind

theorem bil_smul_left {ι : Type} (L : List ι) (M : ι → ι → Int) (c : Int) (u w : ι → Int) :
    bil L M (fun p => c * u p) w = c * bil L M u w := by
  unfold bil
  rw [← lsum_mul_left]
  apply lsum_congr; intro p _
  rw [← lsum_mul_left]
  apply lsum_congr; intro q _
  grind

theorem bil_smul_right {ι : Type} (L : List ι) (M : ι → ι → Int) (c : Int) (u w : ι → Int) :
    bil L M u (fun q => c * w q) = c * bil L M u w := by
  unfold bil
  rw [← lsum_mul_left]
  apply lsum_congr; intro p _
  rw [← lsum_mul_left]
  apply lsum_congr; intro q _
  grind

theorem bil_zero_left {ι : Type} (L : List ι) (M : ι → ι → Int) (w : ι → Int) :
    bil L M (fun _ => 0) w = 0 := by
  unfold bil
  apply lsum_eq_zero_of_forall; intro p _
  apply lsum_eq_zero_of_forall; intro q _
  grind

theorem bil_zero_right {ι : Type} (L : List ι) (M : ι → ι → Int) (u : ι → Int) :
    bil L M u (fun _ => 0) = 0 := by
  unfold bil
  apply lsum_eq_zero_of_forall; intro p _
  apply lsum_eq_zero_of_forall; intro q _
  grind

theorem bil_dlt_dlt {ι : Type} [DecidableEq ι] (L : List ι) (hnd : L.Nodup) (M : ι → ι → Int)
    (a b : ι) (ha : a ∈ L) (hb : b ∈ L) : bil L M (dlt a) (dlt b) = M a b := by
  unfold bil
  rw [lsum_single L hnd a ha]
  · rw [lsum_single L hnd b hb]
    · (dsimp only [dlt] <;> simp)
    · intro q _ hq; (dsimp only [dlt] <;> simp [hq])
  · intro p _ hp
    apply lsum_eq_zero_of_forall; intro q _
    (dsimp only [dlt] <;> simp [hp])

/-- Real part of `v* ρ v` for `ρ = R + i S` and `v = x + i y`. -/
def herm {ι : Type} (L : List ι) (R S : ι → ι → Int) (x y : ι → Int) : Int :=
  bil L R x x + bil L R y y - bil L S x y + bil L S y x

/-- A Hermitian positive semidefinite matrix `R + i S` with Gaussian-integer entries (an
unnormalized density matrix on the span of `L`): `R` symmetric, `S` antisymmetric, and the real
quadratic form `Re(v* ρ v)` nonnegative on every Gaussian-integer test vector `v = x + i y`. -/
structure IsDensity {ι : Type} (L : List ι) (R S : ι → ι → Int) : Prop where
  symm : ∀ p q, p ∈ L → q ∈ L → R p q = R q p
  anti : ∀ p q, p ∈ L → q ∈ L → S p q = - S q p
  pos : ∀ x y : ι → Int, 0 ≤ herm L R S x y

theorem forall_linear_nonneg_imp_slope_zero (s d : Int) (h : ∀ t : Int, 0 ≤ t * s + d) : s = 0 := by
  have hd : 0 ≤ d := by have := h 0; simpa using this
  rcases Int.lt_trichotomy s 0 with hs | hs | hs
  · have h1 := h (d + 1)
    have h2 : (d + 1) * s ≤ (d + 1) * (-1) := Int.mul_le_mul_of_nonneg_left (by omega) (by omega)
    omega
  · exact hs
  · have h1 := h (-(d + 1))
    have h2 : (d + 1) * 1 ≤ (d + 1) * s := Int.mul_le_mul_of_nonneg_left (by omega) (by omega)
    have h3 : -(d + 1) * s = -((d + 1) * s) := Int.neg_mul (d + 1) s
    omega

theorem density_diag_nonneg {ι : Type} [DecidableEq ι] (L : List ι) (hnd : L.Nodup)
    (R S : ι → ι → Int) (hD : IsDensity L R S) (p : ι) (hp : p ∈ L) : 0 ≤ R p p := by
  have h := hD.pos (dlt p) (fun _ => 0)
  unfold herm at h
  rw [bil_dlt_dlt L hnd R p p hp hp, bil_zero_left, bil_zero_right, bil_zero_left] at h
  omega

/-- Zero diagonal entry of a Hermitian positive semidefinite matrix forces a zero row
(both real and imaginary parts). -/
theorem density_zero_diag_forces_zero_row {ι : Type} [DecidableEq ι] (L : List ι) (hnd : L.Nodup)
    (R S : ι → ι → Int) (hD : IsDensity L R S) (p q : ι) (hp : p ∈ L) (hq : q ∈ L)
    (h0 : R p p = 0) : R p q = 0 ∧ S p q = 0 := by
  by_cases hpq : p = q
  · subst hpq
    refine ⟨h0, ?_⟩
    have := hD.anti p p hp hp
    omega
  · constructor
    · -- test vector x = t e_p + e_q, y = 0
      apply (fun hs => by omega : 2 * R p q = 0 → R p q = 0)
      apply forall_linear_nonneg_imp_slope_zero (2 * R p q) (R q q)
      intro t
      have h := hD.pos (fun i => t * dlt p i + dlt q i) (fun _ => 0)
      unfold herm at h
      rw [bil_zero_left, bil_zero_right, bil_zero_left] at h
      rw [bil_add_left, bil_add_right, bil_add_right, bil_smul_left, bil_smul_left,
        bil_smul_right, bil_smul_right, bil_dlt_dlt L hnd R p p hp hp, bil_dlt_dlt L hnd R p q hp hq,
        bil_dlt_dlt L hnd R q p hq hp, bil_dlt_dlt L hnd R q q hq hq, h0, hD.symm q p hq hp] at h
      have e : t * (t * 0) + t * R p q + (t * R p q + R q q) + 0 + 0 - 0 = t * (2 * R p q) + R q q := by
        grind
      omega
    · -- test vector x = e_q, y = t e_p
      apply (fun hs => by omega : 2 * S p q = 0 → S p q = 0)
      apply forall_linear_nonneg_imp_slope_zero (2 * S p q) (R q q)
      intro t
      have h := hD.pos (dlt q) (fun i => t * dlt p i)
      unfold herm at h
      rw [bil_smul_left, bil_smul_right, bil_smul_right, bil_smul_left,
        bil_dlt_dlt L hnd R q q hq hq, bil_dlt_dlt L hnd R p p hp hp,
        bil_dlt_dlt L hnd S q p hq hp, bil_dlt_dlt L hnd S p q hp hq, h0, hD.anti q p hq hp] at h
      have e : R q q + t * (t * 0) - t * -S p q + t * S p q = t * (2 * S p q) + R q q := by grind
      omega

/-! ## Part III: decoupling on `A_in ⊗ B` with `A_in = M_n` and `B = M_m` -/

/-- Real part of the trace pairing `Tr(ρ A) = Σ_p Σ_q ρ_pq A_qp` for `ρ = R + i S`, `A = AR + i AI`. -/
def trRe {ι : Type} (L : List ι) (R S AR AI : ι → ι → Int) : Int :=
  lsum L (fun p => lsum L (fun q => R p q * AR q p - S p q * AI q p))

/-- Imaginary part of the trace pairing `Tr(ρ A)`. -/
def trIm {ι : Type} (L : List ι) (R S AR AI : ι → ι → Int) : Int :=
  lsum L (fun p => lsum L (fun q => R p q * AI q p + S p q * AR q p))

/-- Real part of the tensor product `a ⊗ b` of `a = aR + i aI` on `I` and `b = bR + i bI` on `J`. -/
def tensRe {I J : Type} (aR aI : I → I → Int) (bR bI : J → J → Int) : I × J → I × J → Int :=
  fun p q => aR p.1 q.1 * bR p.2 q.2 - aI p.1 q.1 * bI p.2 q.2

/-- Imaginary part of the tensor product `a ⊗ b`. -/
def tensIm {I J : Type} (aR aI : I → I → Int) (bR bI : J → J → Int) : I × J → I × J → Int :=
  fun p q => aR p.1 q.1 * bI p.2 q.2 + aI p.1 q.1 * bR p.2 q.2

/-- Identity matrix. -/
noncomputable def idm {J : Type} : J → J → Int := fun a b => @ite _ (a = b) (Classical.propDecidable _) 1 0

/-- Zero matrix. -/
def zm {J : Type} : J → J → Int := fun _ _ => 0

/-- Diagonal matrix unit `e_ii`. -/
noncomputable def munit {I : Type} (i : I) : I → I → Int := fun p q => @ite _ (p = i ∧ q = i) (Classical.propDecidable _) 1 0

/-- The `x0`-block of a matrix on `I × J`, as a matrix on `J`. -/
def blk {I J : Type} (x0 : I) (M : I × J → I × J → Int) : J → J → Int := fun a b => M (x0, a) (x0, b)

/-- A double sum over `pl LI LJ` of a kernel supported on the `x0`-block collapses to that block. -/
theorem lsum2_pl_block {I J : Type} [DecidableEq I] (LI : List I) (LJ : List J) (hI : LI.Nodup)
    (x0 : I) (hx0 : x0 ∈ LI) (T : I × J → I × J → Int)
    (hT : ∀ p q, p ∈ pl LI LJ → q ∈ pl LI LJ → (p.1 ≠ x0 ∨ q.1 ≠ x0) → T p q = 0) :
    lsum (pl LI LJ) (fun p => lsum (pl LI LJ) (fun q => T p q)) =
      lsum LJ (fun a => lsum LJ (fun b => T (x0, a) (x0, b))) := by
  rw [lsum_pl]
  rw [lsum_single LI hI x0 hx0]
  · apply lsum_congr; intro a ha
    rw [lsum_pl, lsum_single LI hI x0 hx0]
    intro j hj hjx
    apply lsum_eq_zero_of_forall; intro b hb
    exact hT _ _ ((mem_pl LI LJ x0 a).mpr ⟨hx0, ha⟩) ((mem_pl LI LJ j b).mpr ⟨hj, hb⟩) (Or.inr hjx)
  · intro i hi hix
    apply lsum_eq_zero_of_forall; intro a ha
    apply lsum_eq_zero_of_forall; intro q hq
    exact hT _ _ ((mem_pl LI LJ i a).mpr ⟨hi, ha⟩) hq (Or.inl hix)

/-- The restriction of `Tr(ρ ·)` to `e_ii ⊗ 1` is the diagonal sum of the `i`-block. -/
theorem trRe_unit_tensor_id {I J : Type} [DecidableEq I] [DecidableEq J] (LI : List I) (LJ : List J)
    (hI : LI.Nodup) (hJ : LJ.Nodup) (R S : I × J → I × J → Int) (i : I) (hi : i ∈ LI) :
    trRe (pl LI LJ) R S (tensRe (munit i) zm idm zm) (tensIm (munit i) zm idm zm) =
      lsum LJ (fun a => R (i, a) (i, a)) := by
  unfold trRe
  rw [lsum2_pl_block LI LJ hI i hi]
  · apply lsum_congr; intro a ha
    rw [lsum_single LJ hJ a ha]
    · (dsimp only [tensRe, tensIm, munit, idm, zm] <;> simp)
    · intro b _ hba
      (dsimp only [tensRe, tensIm, munit, idm, zm] <;> simp [hba])
  · intro p q _ _ h
    have hm : munit i q.1 p.1 = 0 := by
      unfold munit
      split
      · rename_i hc
        rcases h with h | h
        · exact absurd hc.2 h
        · exact absurd hc.1 h
      · rfl
    show R p q * (munit i q.1 p.1 * idm q.2 p.2 - zm q.1 p.1 * zm q.2 p.2) -
      S p q * (munit i q.1 p.1 * zm q.2 p.2 + zm q.1 p.1 * idm q.2 p.2) = 0
    rw [hm]
    unfold zm
    grind

/-- A block-supported `ρ` factorizes the trace pairing on `a ⊗ b`: `Tr(ρ (a ⊗ b)) = a_(x0,x0) * Tr(σ b)`
with `σ` the `x0`-block (real and imaginary parts). -/
theorem block_supported_trace_factorizes {I J : Type} [DecidableEq I] (LI : List I) (LJ : List J)
    (hI : LI.Nodup) (x0 : I) (hx0 : x0 ∈ LI) (R S : I × J → I × J → Int)
    (hsupp : ∀ p q, p ∈ pl LI LJ → q ∈ pl LI LJ → (p.1 ≠ x0 ∨ q.1 ≠ x0) → R p q = 0 ∧ S p q = 0)
    (aR aI : I → I → Int) (bR bI : J → J → Int) :
    trRe (pl LI LJ) R S (tensRe aR aI bR bI) (tensIm aR aI bR bI) =
        aR x0 x0 * trRe LJ (blk x0 R) (blk x0 S) bR bI - aI x0 x0 * trIm LJ (blk x0 R) (blk x0 S) bR bI ∧
    trIm (pl LI LJ) R S (tensRe aR aI bR bI) (tensIm aR aI bR bI) =
        aR x0 x0 * trIm LJ (blk x0 R) (blk x0 S) bR bI + aI x0 x0 * trRe LJ (blk x0 R) (blk x0 S) bR bI := by
  constructor
  · unfold trRe trIm
    rw [lsum2_pl_block LI LJ hI x0 hx0]
    · rw [← lsum_mul_left, ← lsum_mul_left, ← lsum_sub]
      apply lsum_congr; intro a _
      rw [← lsum_mul_left, ← lsum_mul_left, ← lsum_sub]
      apply lsum_congr; intro b _
      simp only [tensRe, tensIm, blk]
      grind
    · intro p q hp hq h
      have hz := hsupp p q hp hq h
      rw [hz.1, hz.2]; grind
  · unfold trRe trIm
    rw [lsum2_pl_block LI LJ hI x0 hx0]
    · rw [← lsum_mul_left, ← lsum_mul_left, ← lsum_add]
      apply lsum_congr; intro a _
      rw [← lsum_mul_left, ← lsum_mul_left, ← lsum_add]
      apply lsum_congr; intro b _
      simp only [tensRe, tensIm, blk]
      grind
    · intro p q hp hq h
      have hz := hsupp p q hp hq h
      rw [hz.1, hz.2]; grind

/-- The restriction of a positive functional `Tr(ρ ·)` on `A_in ⊗ B` to `A_in ⊗ 1` equals `N` times
the vector state of the basis vector `e_x0` (stated on real parts, for every complex `a`). -/
def RestrictsToVectorState {I J : Type} (LI : List I) (LJ : List J) (x0 : I) (N : Int)
    (R S : I × J → I × J → Int) : Prop :=
  ∀ aR aI : I → I → Int,
    trRe (pl LI LJ) R S (tensRe aR aI idm zm) (tensIm aR aI idm zm) = N * aR x0 x0

/-- The real-part formulation of `RestrictsToVectorState` (for every complex `a`) also fixes the
imaginary part: `Im Tr(ρ (a ⊗ 1)) = N * Im a_(x0,x0)`, using `Re Tr(ρ (i a ⊗ 1)) = - Im Tr(ρ (a ⊗ 1))`. -/
theorem restriction_fixes_imaginary_part {I J : Type} [DecidableEq J] (LI : List I) (LJ : List J)
    (x0 : I) (N : Int) (R S : I × J → I × J → Int) (hres : RestrictsToVectorState LI LJ x0 N R S)
    (aR aI : I → I → Int) :
    trIm (pl LI LJ) R S (tensRe aR aI idm zm) (tensIm aR aI idm zm) = N * aI x0 x0 := by
  have h := hres (fun p q => - aI p q) aR
  have e : trRe (pl LI LJ) R S (tensRe (fun p q => - aI p q) aR idm zm)
        (tensIm (fun p q => - aI p q) aR idm zm) +
      trIm (pl LI LJ) R S (tensRe aR aI idm zm) (tensIm aR aI idm zm) = 0 := by
    unfold trRe trIm
    rw [← lsum_add]
    apply lsum_eq_zero_of_forall; intro p _
    rw [← lsum_add]
    apply lsum_eq_zero_of_forall; intro q _
    simp only [tensRe, tensIm, zm]
    grind
  grind

/-- **Decoupling (support).** If a Hermitian positive semidefinite `ρ` on `ℂ^n ⊗ ℂ^m` restricts on
`M_n ⊗ 1` to (a multiple of) the vector state of `e_x0`, then every entry of `ρ` outside the
`x0`-block vanishes: `ρ = e_x0 e_x0^* ⊗ σ`. -/
theorem pure_incoming_restriction_forces_block_support {I J : Type} [DecidableEq I] [DecidableEq J]
    (LI : List I) (LJ : List J) (hI : LI.Nodup) (hJ : LJ.Nodup) (x0 : I) (N : Int)
    (R S : I × J → I × J → Int) (hD : IsDensity (pl LI LJ) R S)
    (hres : RestrictsToVectorState LI LJ x0 N R S) :
    ∀ p q, p ∈ pl LI LJ → q ∈ pl LI LJ → (p.1 ≠ x0 ∨ q.1 ≠ x0) → R p q = 0 ∧ S p q = 0 := by
  have hnd := nodup_pl LI LJ hI hJ
  have hdiag : ∀ p, p ∈ pl LI LJ → p.1 ≠ x0 → R p p = 0 := by
    intro p hp hpx
    have hmem := (mem_pl' LI LJ p).mp hp
    have hm := hres (munit p.1) zm
    rw [trRe_unit_tensor_id LI LJ hI hJ R S p.1 hmem.1] at hm
    have hu : munit p.1 x0 x0 = 0 := by (dsimp only [munit] <;> simp [Ne.symm hpx])
    rw [hu, Int.mul_zero] at hm
    have hz := lsum_eq_zero_imp_terms_zero LJ (fun a => R (p.1, a) (p.1, a))
      (fun a ha => density_diag_nonneg (pl LI LJ) hnd R S hD (p.1, a)
        ((mem_pl LI LJ p.1 a).mpr ⟨hmem.1, ha⟩)) hm p.2 hmem.2
    simpa using hz
  intro p q hp hq h
  rcases h with h | h
  · exact density_zero_diag_forces_zero_row (pl LI LJ) hnd R S hD p q hp hq (hdiag p hp h)
  · have hz := density_zero_diag_forces_zero_row (pl LI LJ) hnd R S hD q p hq hp (hdiag q hq h)
    refine ⟨?_, ?_⟩
    · rw [hD.symm p q hp hq]; exact hz.1
    · rw [hD.anti p q hp hq, hz.2]; rfl

/-- **Decoupling (factorization).** Under the same hypotheses, `Tr(ρ (a ⊗ b)) = a_(x0,x0) * φ(b)` for all
complex `a`, `b`, where `φ = Tr(σ ·)` is the state of the relative commutant `1 ⊗ M_m` given by the
`x0`-block `σ` of `ρ`. -/
theorem pure_incoming_restriction_factorizes {I J : Type} [DecidableEq I] [DecidableEq J]
    (LI : List I) (LJ : List J) (hI : LI.Nodup) (hJ : LJ.Nodup) (x0 : I) (hx0 : x0 ∈ LI) (N : Int)
    (R S : I × J → I × J → Int) (hD : IsDensity (pl LI LJ) R S)
    (hres : RestrictsToVectorState LI LJ x0 N R S) (aR aI : I → I → Int) (bR bI : J → J → Int) :
    trRe (pl LI LJ) R S (tensRe aR aI bR bI) (tensIm aR aI bR bI) =
        aR x0 x0 * trRe LJ (blk x0 R) (blk x0 S) bR bI - aI x0 x0 * trIm LJ (blk x0 R) (blk x0 S) bR bI ∧
    trIm (pl LI LJ) R S (tensRe aR aI bR bI) (tensIm aR aI bR bI) =
        aR x0 x0 * trIm LJ (blk x0 R) (blk x0 S) bR bI + aI x0 x0 * trRe LJ (blk x0 R) (blk x0 S) bR bI :=
  block_supported_trace_factorizes LI LJ hI x0 hx0 R S
    (pure_incoming_restriction_forces_block_support LI LJ hI hJ x0 N R S hD hres) aR aI bR bI

/-- Embed a vector on `J` into the `x0`-block of `I × J`. -/
noncomputable def lift {I J : Type} (x0 : I) (u : J → Int) : I × J → Int :=
  fun p => @ite _ (p.1 = x0) (Classical.propDecidable _) (u p.2) 0

/-- The bilinear pairing on `I × J` of a block-supported matrix is the pairing of its block. -/
theorem bil_pl_block {I J : Type} [DecidableEq I] (LI : List I) (LJ : List J) (hI : LI.Nodup)
    (x0 : I) (hx0 : x0 ∈ LI) (M : I × J → I × J → Int)
    (hM : ∀ p q, p ∈ pl LI LJ → q ∈ pl LI LJ → (p.1 ≠ x0 ∨ q.1 ≠ x0) → M p q = 0)
    (u w : I × J → Int) :
    bil (pl LI LJ) M u w = bil LJ (blk x0 M) (fun a => u (x0, a)) (fun b => w (x0, b)) := by
  unfold bil
  rw [lsum2_pl_block LI LJ hI x0 hx0]
  · rfl
  · intro p q hp hq h
    rw [hM p q hp hq h]; grind

/-- The pairing of lifted vectors only sees the `x0`-block. -/
theorem bil_pl_lift {I J : Type} [DecidableEq I] (LI : List I) (LJ : List J) (hI : LI.Nodup)
    (x0 : I) (hx0 : x0 ∈ LI) (M : I × J → I × J → Int) (u w : J → Int) :
    bil (pl LI LJ) M (lift x0 u) (lift x0 w) = bil LJ (blk x0 M) u w := by
  unfold bil
  rw [lsum2_pl_block LI LJ hI x0 hx0]
  · apply lsum_congr; intro a _
    apply lsum_congr; intro b _
    (dsimp only [lift, blk] <;> simp)
  · intro p q _ _ h
    rcases h with h | h <;> (dsimp only [lift] <;> simp [h])

/-- **Extensions of a pure incoming vector state are exactly the states of the relative commutant.**
A Hermitian `ρ` on `ℂ^n ⊗ ℂ^m` is positive with restriction `N * ⟨e_x0, · e_x0⟩` on `M_n ⊗ 1` if and only
if its `x0`-block `σ` is positive with trace `N` and `ρ` vanishes outside that block (`ρ = e_x0 e_x0^* ⊗ σ`). -/
theorem incoming_vector_state_extensions_iff_relative_commutant_states {I J : Type} [DecidableEq I]
    [DecidableEq J] (LI : List I) (LJ : List J) (hI : LI.Nodup) (hJ : LJ.Nodup) (x0 : I) (hx0 : x0 ∈ LI)
    (N : Int) (R S : I × J → I × J → Int) :
    (IsDensity (pl LI LJ) R S ∧ RestrictsToVectorState LI LJ x0 N R S) ↔
      (IsDensity LJ (blk x0 R) (blk x0 S) ∧ lsum LJ (fun a => blk x0 R a a) = N ∧
        ∀ p q, p ∈ pl LI LJ → q ∈ pl LI LJ → (p.1 ≠ x0 ∨ q.1 ≠ x0) → R p q = 0 ∧ S p q = 0) := by
  have hmemx : ∀ a, a ∈ LJ → (x0, a) ∈ pl LI LJ := fun a ha => (mem_pl LI LJ x0 a).mpr ⟨hx0, ha⟩
  constructor
  · rintro ⟨hD, hres⟩
    have hsupp := pure_incoming_restriction_forces_block_support LI LJ hI hJ x0 N R S hD hres
    refine ⟨⟨?_, ?_, ?_⟩, ?_, hsupp⟩
    · intro a b ha hb; exact hD.symm _ _ (hmemx a ha) (hmemx b hb)
    · intro a b ha hb; exact hD.anti _ _ (hmemx a ha) (hmemx b hb)
    · intro x y
      have h := hD.pos (lift x0 x) (lift x0 y)
      unfold herm at h ⊢
      rw [bil_pl_lift LI LJ hI x0 hx0, bil_pl_lift LI LJ hI x0 hx0, bil_pl_lift LI LJ hI x0 hx0,
        bil_pl_lift LI LJ hI x0 hx0] at h
      exact h
    · have hm := hres (munit x0) zm
      rw [trRe_unit_tensor_id LI LJ hI hJ R S x0 hx0] at hm
      dsimp only [munit] at hm
      show lsum LJ (fun a => R (x0, a) (x0, a)) = N
      simpa using hm
  · rintro ⟨hB, htr, hsupp⟩
    have hRz : ∀ p q, p ∈ pl LI LJ → q ∈ pl LI LJ → (p.1 ≠ x0 ∨ q.1 ≠ x0) → R p q = 0 :=
      fun p q hp hq h => (hsupp p q hp hq h).1
    have hSz : ∀ p q, p ∈ pl LI LJ → q ∈ pl LI LJ → (p.1 ≠ x0 ∨ q.1 ≠ x0) → S p q = 0 :=
      fun p q hp hq h => (hsupp p q hp hq h).2
    refine ⟨⟨?_, ?_, ?_⟩, ?_⟩
    · intro p q hp hq
      by_cases h : p.1 ≠ x0 ∨ q.1 ≠ x0
      · rw [hRz p q hp hq h, hRz q p hq hp (h.symm)]
      · have hp1 : p.1 = x0 := Classical.byContradiction (fun hc => h (Or.inl hc))
        have hq1 : q.1 = x0 := Classical.byContradiction (fun hc => h (Or.inr hc))
        have hp2 := ((mem_pl' LI LJ p).mp hp).2
        have hq2 := ((mem_pl' LI LJ q).mp hq).2
        have e := hB.symm p.2 q.2 hp2 hq2
        cases p; cases q; simp only at hp1 hq1; subst hp1; subst hq1
        exact e
    · intro p q hp hq
      by_cases h : p.1 ≠ x0 ∨ q.1 ≠ x0
      · rw [hSz p q hp hq h, hSz q p hq hp (h.symm)]; rfl
      · have hp1 : p.1 = x0 := Classical.byContradiction (fun hc => h (Or.inl hc))
        have hq1 : q.1 = x0 := Classical.byContradiction (fun hc => h (Or.inr hc))
        have hp2 := ((mem_pl' LI LJ p).mp hp).2
        have hq2 := ((mem_pl' LI LJ q).mp hq).2
        have e := hB.anti p.2 q.2 hp2 hq2
        cases p; cases q; simp only at hp1 hq1; subst hp1; subst hq1
        exact e
    · intro x y
      have h := hB.pos (fun a => x (x0, a)) (fun a => y (x0, a))
      unfold herm at h ⊢
      rw [bil_pl_block LI LJ hI x0 hx0 R hRz, bil_pl_block LI LJ hI x0 hx0 R hRz,
        bil_pl_block LI LJ hI x0 hx0 S hSz, bil_pl_block LI LJ hI x0 hx0 S hSz]
      exact h
    · intro aR aI
      have hf := (block_supported_trace_factorizes LI LJ hI x0 hx0 R S hsupp aR aI idm zm).1
      rw [hf]
      have h1 : trRe LJ (blk x0 R) (blk x0 S) idm zm = N := by
        rw [← htr]; unfold trRe
        apply lsum_congr; intro a ha
        rw [lsum_single LJ hJ a ha]
        · (dsimp only [idm, zm] <;> simp)
        · intro b _ hba; (dsimp only [idm, zm] <;> simp [hba])
      have h2 : trIm LJ (blk x0 R) (blk x0 S) idm zm = 0 := by
        unfold trIm
        apply lsum_eq_zero_of_forall; intro a ha
        rw [lsum_single LJ hJ a ha]
        · have := hB.anti a a ha ha
          (dsimp only [idm, zm] <;> simp)
          omega
        · intro b _ hba; (dsimp only [idm, zm] <;> simp [hba])
      rw [h1, h2]
      grind

/-! ## Part IV: a central projection separates GNS representations (abstract) -/

/-- An algebra signature: multiplication, unit and involution. No axioms are assumed beyond those
stated explicitly in each theorem. -/
structure AlgSig (A : Type) where
  mul : A → A → A
  one : A
  star : A → A

/-- A representation of `A` on a real pre-inner-product space with an algebraically cyclic vector `ξ`,
as for the GNS pre-Hilbert space before completion. For a complex Hilbert space, `ip` is the real part
of the inner product, which satisfies every field below. -/
structure CyclicRep {A : Type} (sig : AlgSig A) where
  V : Type
  zero : V
  sub : V → V → V
  act : A → V → V
  ip : V → V → Int
  ξ : V
  act_mul : ∀ a b v, act (sig.mul a b) v = act a (act b v)
  act_one : ∀ v, act sig.one v = v
  act_zero : ∀ a, act a zero = zero
  ip_adj : ∀ a v w, ip (act a v) w = ip v (act (sig.star a) w)
  ip_symm : ∀ v w, ip v w = ip w v
  ip_sub_self : ∀ v w, ip (sub v w) (sub v w) = ip v v - 2 * ip v w + ip w w
  ip_zero_left : ∀ w, ip zero w = 0
  definite : ∀ v, ip v v = 0 → v = zero
  sub_eq_zero : ∀ v w, sub v w = zero → v = w
  cyclic : ∀ v, ∃ a, v = act a ξ

/-- The vector state of the cyclic vector, `a ↦ ⟨ξ, π(a) ξ⟩` (real part). -/
def CyclicRep.state {A : Type} {sig : AlgSig A} (ρ : CyclicRep sig) (a : A) : Int :=
  ρ.ip ρ.ξ (ρ.act a ρ.ξ)

/-- A self-adjoint idempotent commuting with every element. -/
structure CentralProj {A : Type} (sig : AlgSig A) (z : A) : Prop where
  self_adj : sig.star z = z
  idem : sig.mul z z = z
  central : ∀ a, sig.mul z a = sig.mul a z

theorem CyclicRep.ip_proj_self {A : Type} {sig : AlgSig A} (ρ : CyclicRep sig) (z : A)
    (hz : CentralProj sig z) : ρ.ip (ρ.act z ρ.ξ) (ρ.act z ρ.ξ) = ρ.state z := by
  unfold CyclicRep.state
  rw [ρ.ip_adj, ← ρ.act_mul, hz.self_adj, hz.idem]

/-- If the state gives a central projection full weight, the projection acts as the identity in the
cyclic representation. -/
theorem central_proj_full_weight_acts_as_identity {A : Type} {sig : AlgSig A} (ρ : CyclicRep sig)
    (z : A) (hz : CentralProj sig z) (hw : ρ.state z = ρ.state sig.one) : ∀ v, ρ.act z v = v := by
  have hxi : ρ.act z ρ.ξ = ρ.ξ := by
    have h0 : ρ.ip (ρ.sub ρ.ξ (ρ.act z ρ.ξ)) (ρ.sub ρ.ξ (ρ.act z ρ.ξ)) = 0 := by
      rw [ρ.ip_sub_self, ρ.ip_proj_self z hz]
      have h1 : ρ.ip ρ.ξ ρ.ξ = ρ.state sig.one := by
        unfold CyclicRep.state; rw [ρ.act_one]
      have h2 : ρ.ip ρ.ξ (ρ.act z ρ.ξ) = ρ.state z := rfl
      rw [h1, h2, hw]; omega
    exact (ρ.sub_eq_zero _ _ (ρ.definite _ h0)).symm
  intro v
  obtain ⟨a, rfl⟩ := ρ.cyclic v
  rw [← ρ.act_mul, hz.central, ρ.act_mul, hxi]

/-- If the state gives a central projection zero weight, the projection acts as zero. -/
theorem central_proj_zero_weight_acts_as_zero {A : Type} {sig : AlgSig A} (ρ : CyclicRep sig)
    (z : A) (hz : CentralProj sig z) (hw : ρ.state z = 0) : ∀ v, ρ.act z v = ρ.zero := by
  have hxi : ρ.act z ρ.ξ = ρ.zero := ρ.definite _ (by rw [ρ.ip_proj_self z hz, hw])
  intro v
  obtain ⟨a, rfl⟩ := ρ.cyclic v
  rw [← ρ.act_mul, hz.central, ρ.act_mul, hxi, ρ.act_zero]

/-- **Central-support separation.** If a central projection has full weight in `ω₁` and zero weight
in `ω₂`, every map intertwining the two cyclic representations (even only at `z`) is zero. -/
theorem central_support_separation_kills_intertwiners {A : Type} {sig : AlgSig A}
    (ρ₁ ρ₂ : CyclicRep sig) (z : A) (hz : CentralProj sig z)
    (h₁ : ρ₁.state z = ρ₁.state sig.one) (h₂ : ρ₂.state z = 0) (U : ρ₁.V → ρ₂.V)
    (hU : ∀ v, U (ρ₁.act z v) = ρ₂.act z (U v)) : ∀ v, U v = ρ₂.zero := by
  intro v
  rw [← central_proj_full_weight_acts_as_identity ρ₁ z hz h₁ v, hU,
    central_proj_zero_weight_acts_as_zero ρ₂ z hz h₂]

/-- Consequently there is no injective intertwiner (in particular no unitary equivalence) when the
first representation is nonzero. -/
theorem central_support_separation_no_injective_intertwiner {A : Type} {sig : AlgSig A}
    (ρ₁ ρ₂ : CyclicRep sig) (z : A) (hz : CentralProj sig z)
    (h₁ : ρ₁.state z = ρ₁.state sig.one) (h₂ : ρ₂.state z = 0) (hne : ρ₁.state sig.one ≠ 0)
    (U : ρ₁.V → ρ₂.V) (hU : ∀ a v, U (ρ₁.act a v) = ρ₂.act a (U v)) :
    ¬ (∀ v w, U v = U w → v = w) := by
  intro hinj
  have hk := central_support_separation_kills_intertwiners ρ₁ ρ₂ z hz h₁ h₂ U (hU z)
  have hxi : ρ₁.ξ = ρ₁.zero := hinj _ _ (by rw [hk, hk])
  apply hne
  unfold CyclicRep.state
  rw [ρ₁.act_one, hxi, ρ₁.ip_zero_left]

/-- **Clock-compressed version.** Let `P` be any element (e.g. the incoming clock projection onto the
allowed readings). Every map intertwining only the compressed central element `P z P` vanishes on the
range of `π₁(P)`: the compressed representations on `π₁(P) H₁` and `π₂(P) H₂` have no nonzero
intertwiner either. -/
theorem central_support_separation_kills_compressed_intertwiners {A : Type} {sig : AlgSig A}
    (ρ₁ ρ₂ : CyclicRep sig) (z P : A) (hz : CentralProj sig z)
    (h₁ : ρ₁.state z = ρ₁.state sig.one) (h₂ : ρ₂.state z = 0) (U : ρ₁.V → ρ₂.V)
    (hU : ∀ v, U (ρ₁.act (sig.mul P (sig.mul z P)) v) = ρ₂.act (sig.mul P (sig.mul z P)) (U v)) :
    ∀ v, ρ₁.act P v = v → U v = ρ₂.zero := by
  intro v hv
  have e1 : ρ₁.act (sig.mul P (sig.mul z P)) v = v := by
    rw [ρ₁.act_mul, ρ₁.act_mul, hv, central_proj_full_weight_acts_as_identity ρ₁ z hz h₁, hv]
  rw [← e1, hU, ρ₂.act_mul, ρ₂.act_mul, central_proj_zero_weight_acts_as_zero ρ₂ z hz h₂, ρ₂.act_zero]

/-- The compressed space `π₁(P) H₁` is nonzero whenever `ω₁(P) ≠ 0` for an idempotent `P`. -/
theorem compressed_space_nonzero {A : Type} {sig : AlgSig A} (ρ : CyclicRep sig) (P : A)
    (hP : sig.mul P P = P) (hw : ρ.state P ≠ 0) :
    ρ.act P (ρ.act P ρ.ξ) = ρ.act P ρ.ξ ∧ ρ.act P ρ.ξ ≠ ρ.zero := by
  refine ⟨by rw [← ρ.act_mul, hP], ?_⟩
  intro h
  apply hw
  unfold CyclicRep.state
  rw [h, ρ.ip_symm, ρ.ip_zero_left]

/-! ## Part V: two explicit pure extensions with identical incoming data (real integer model) -/

/-- A real 2×2 integer matrix `[[a, b], [c, d]]`. -/
structure M2 where
  a : Int
  b : Int
  c : Int
  d : Int

/-- A vector in `ℤ²`. -/
structure V2 where
  x : Int
  y : Int

def M2.mul (m n : M2) : M2 :=
  ⟨m.a * n.a + m.b * n.c, m.a * n.b + m.b * n.d, m.c * n.a + m.d * n.c, m.c * n.b + m.d * n.d⟩

def M2.one : M2 := ⟨1, 0, 0, 1⟩

def M2.zero : M2 := ⟨0, 0, 0, 0⟩

/-- Transpose, the adjoint for real matrices. -/
def M2.tr (m : M2) : M2 := ⟨m.a, m.c, m.b, m.d⟩

def M2.app (m : M2) (v : V2) : V2 := ⟨m.a * v.x + m.b * v.y, m.c * v.x + m.d * v.y⟩

def dot (v w : V2) : Int := v.x * w.x + v.y * w.y

def V2.sub (v w : V2) : V2 := ⟨v.x - w.x, v.y - w.y⟩

/-- `A = M_2 ⊕ M_2 = M_2 ⊗ (ℂ ⊕ ℂ)`: the incoming algebra `M_2 ⊗ 1` sits diagonally and the relative
commutant `1 ⊗ (ℂ ⊕ ℂ)` is the (non-simple) center. -/
def twoBlock : AlgSig (M2 × M2) where
  mul := fun p q => (p.1.mul q.1, p.2.mul q.2)
  one := (M2.one, M2.one)
  star := fun p => (p.1.tr, p.2.tr)

/-- Incoming embedding `a ↦ a ⊗ 1 = (a, a)`. -/
def inc (m : M2) : M2 × M2 := (m, m)

theorem sq_nonneg_int (x : Int) : 0 ≤ x * x := by
  rcases Int.le_total 0 x with h | h
  · exact Int.mul_nonneg h h
  · exact Int.mul_nonneg_of_nonpos_of_nonpos h h

theorem dot_self_eq_zero (v : V2) (h : dot v v = 0) : v = ⟨0, 0⟩ := by
  unfold dot at h
  have hx := sq_nonneg_int v.x
  have hy := sq_nonneg_int v.y
  have hx0 : v.x * v.x = 0 := by omega
  have hy0 : v.y * v.y = 0 := by omega
  have ex : v.x = 0 := (Int.mul_eq_zero.mp hx0).elim id id
  have ey : v.y = 0 := (Int.mul_eq_zero.mp hy0).elim id id
  cases v; simp only at ex ey; subst ex; subst ey; rfl

theorem M2.app_mul (m n : M2) (v : V2) : (m.mul n).app v = m.app (n.app v) := by
  cases m; cases n; cases v; simp only [M2.mul, M2.app, V2.mk.injEq]; constructor <;> grind

theorem dot_app_tr (m : M2) (v w : V2) : dot (m.app v) w = dot v (m.tr.app w) := by
  cases m; cases v; cases w; simp only [dot, M2.app, M2.tr]; grind

theorem dot_sub_self (v w : V2) : dot (v.sub w) (v.sub w) = dot v v - 2 * dot v w + dot w w := by
  cases v; cases w; simp only [dot, V2.sub]; grind

/-- GNS representation of `ω₁ = ω_0 ⊗ ev_1`: the first block acting on `ℤ²`, cyclic vector `e_0`. -/
def rep1 : CyclicRep twoBlock where
  V := V2
  zero := ⟨0, 0⟩
  sub := V2.sub
  act := fun p v => p.1.app v
  ip := dot
  ξ := ⟨1, 0⟩
  act_mul := fun a b v => M2.app_mul a.1 b.1 v
  act_one := fun v => by cases v; simp [twoBlock, M2.one, M2.app]
  act_zero := fun a => by simp [M2.app]
  ip_adj := fun a v w => dot_app_tr a.1 v w
  ip_symm := fun v w => by simp only [dot]; grind
  ip_sub_self := dot_sub_self
  ip_zero_left := fun w => by simp [dot]
  definite := dot_self_eq_zero
  sub_eq_zero := fun v w h => by
    cases v; cases w; simp only [V2.sub, V2.mk.injEq] at h ⊢; omega
  cyclic := fun v => ⟨(⟨v.x, 0, v.y, 0⟩, M2.zero), by cases v; simp [M2.app]⟩

/-- GNS representation of `ω₂ = ω_0 ⊗ ev_2`: the second block acting on `ℤ²`, cyclic vector `e_0`. -/
def rep2 : CyclicRep twoBlock where
  V := V2
  zero := ⟨0, 0⟩
  sub := V2.sub
  act := fun p v => p.2.app v
  ip := dot
  ξ := ⟨1, 0⟩
  act_mul := fun a b v => M2.app_mul a.2 b.2 v
  act_one := fun v => by cases v; simp [twoBlock, M2.one, M2.app]
  act_zero := fun a => by simp [M2.app]
  ip_adj := fun a v w => dot_app_tr a.2 v w
  ip_symm := fun v w => by simp only [dot]; grind
  ip_sub_self := dot_sub_self
  ip_zero_left := fun w => by simp [dot]
  definite := dot_self_eq_zero
  sub_eq_zero := fun v w h => by
    cases v; cases w; simp only [V2.sub, V2.mk.injEq] at h ⊢; omega
  cyclic := fun v => ⟨(M2.zero, ⟨v.x, 0, v.y, 0⟩), by cases v; simp [M2.app]⟩

/-- The central projection `1 ⊗ (1, 0)` of the relative commutant. -/
def zBlock : M2 × M2 := (M2.one, M2.zero)

theorem zBlock_central_proj : CentralProj twoBlock zBlock where
  self_adj := by simp [twoBlock, zBlock, M2.one, M2.zero, M2.tr]
  idem := by simp [twoBlock, zBlock, M2.one, M2.zero, M2.mul]
  central := fun p => by
    cases p with
    | mk m n =>
      cases m; cases n
      simp only [twoBlock, zBlock, M2.one, M2.zero, M2.mul, Prod.mk.injEq, M2.mk.injEq]
      grind

theorem rep1_state (p : M2 × M2) : rep1.state p = p.1.a := by
  simp [CyclicRep.state, rep1, M2.app, dot]

theorem rep2_state (p : M2 × M2) : rep2.state p = p.2.a := by
  simp [CyclicRep.state, rep2, M2.app, dot]

/-- Both extensions restrict to the same pure vector state `⟨e_0, · e_0⟩` on `M_2 ⊗ 1`. -/
theorem twoBlock_extensions_agree_on_incoming (m : M2) :
    rep1.state (inc m) = m.a ∧ rep2.state (inc m) = m.a := by
  simp [rep1_state, rep2_state, inc]

/-- In particular they agree on an incoming clock `C ⊗ 1` with readings `c₀ ≤ ℓ < c₁` and on its
spectral projection `P ⊗ 1` onto the allowed readings, which has weight one in both. -/
theorem twoBlock_extensions_agree_on_incoming_clock (c₀ c₁ : Int) :
    rep1.state (inc ⟨c₀, 0, 0, c₁⟩) = rep2.state (inc ⟨c₀, 0, 0, c₁⟩) ∧
    rep1.state (inc ⟨1, 0, 0, 0⟩) = 1 ∧ rep2.state (inc ⟨1, 0, 0, 0⟩) = 1 := by
  simp [rep1_state, rep2_state, inc]

/-- The two extensions are different states: they disagree on the central projection. -/
theorem twoBlock_extensions_differ_on_center :
    rep1.state zBlock = 1 ∧ rep2.state zBlock = 0 ∧ rep1.state twoBlock.one = 1 :=
  ⟨by rw [rep1_state]; rfl, by rw [rep2_state]; rfl, by rw [rep1_state]; rfl⟩

/-- The relative commutant of the incoming algebra `M_2 ⊗ 1` in `M_2 ⊕ M_2` is the center
`{(λ 1, μ 1)} ≅ ℂ ⊕ ℂ` (non-simple): any element commuting with every `inc m` has scalar blocks. -/
theorem twoBlock_relative_commutant_is_center (p : M2 × M2)
    (hp : ∀ m, twoBlock.mul p (inc m) = twoBlock.mul (inc m) p) :
    p.1.b = 0 ∧ p.1.c = 0 ∧ p.1.a = p.1.d ∧ p.2.b = 0 ∧ p.2.c = 0 ∧ p.2.a = p.2.d := by
  have h1 := hp ⟨0, 1, 0, 0⟩
  have h2 := hp ⟨0, 0, 1, 0⟩
  cases p with
  | mk m n =>
    cases m; cases n
    simp only [twoBlock, inc, M2.mul, Prod.mk.injEq, M2.mk.injEq] at h1 h2 ⊢
    omega

/-- Each GNS representation is irreducible: every integer matrix commuting with the represented algebra
is a scalar. By the standard GNS correspondence (not formalized here) the vector states are pure. -/
theorem twoBlock_rep1_commutant_scalar (T : M2) (hT : ∀ p v, T.app (rep1.act p v) = rep1.act p (T.app v)) :
    T.b = 0 ∧ T.c = 0 ∧ T.a = T.d := by
  have h1 := hT (⟨0, 1, 0, 0⟩, M2.zero) ⟨0, 1⟩
  have h2 := hT (⟨0, 0, 1, 0⟩, M2.zero) ⟨1, 0⟩
  simp only [rep1, M2.app, V2.mk.injEq] at h1 h2
  omega

theorem twoBlock_rep2_commutant_scalar (T : M2) (hT : ∀ p v, T.app (rep2.act p v) = rep2.act p (T.app v)) :
    T.b = 0 ∧ T.c = 0 ∧ T.a = T.d := by
  have h1 := hT (M2.zero, ⟨0, 1, 0, 0⟩) ⟨0, 1⟩
  have h2 := hT (M2.zero, ⟨0, 0, 1, 0⟩) ⟨1, 0⟩
  simp only [rep2, M2.app, V2.mk.injEq] at h1 h2
  omega

/-- **Unitarily inequivalent pure extensions of one incoming pure state.** `ω₁ = ω_0 ⊗ ev_1` and
`ω₂ = ω_0 ⊗ ev_2` agree on all of `M_2 ⊗ 1` (including the incoming clock), yet every intertwiner of
their GNS representations is zero, no injective intertwiner exists, and after compressing to the
allowed clock range `P ⊗ 1` (nonzero in both) every compressed intertwiner vanishes. -/
theorem twoBlock_pure_extensions_inequivalent :
    (∀ m, rep1.state (inc m) = rep2.state (inc m)) ∧
    (∀ U : V2 → V2, (∀ p v, U (rep1.act p v) = rep2.act p (U v)) → ∀ v, U v = ⟨0, 0⟩) ∧
    (∀ U : V2 → V2, (∀ p v, U (rep1.act p v) = rep2.act p (U v)) → ¬ (∀ v w, U v = U w → v = w)) ∧
    (∀ U : V2 → V2,
      (∀ v, U (rep1.act (twoBlock.mul (inc ⟨1, 0, 0, 0⟩) (twoBlock.mul zBlock (inc ⟨1, 0, 0, 0⟩))) v) =
        rep2.act (twoBlock.mul (inc ⟨1, 0, 0, 0⟩) (twoBlock.mul zBlock (inc ⟨1, 0, 0, 0⟩))) (U v)) →
      ∀ v, rep1.act (inc ⟨1, 0, 0, 0⟩) v = v → U v = ⟨0, 0⟩) ∧
    rep1.act (inc ⟨1, 0, 0, 0⟩) rep1.ξ ≠ rep1.zero := by
  have h1 : rep1.state zBlock = rep1.state twoBlock.one := by
    rw [twoBlock_extensions_differ_on_center.1, twoBlock_extensions_differ_on_center.2.2]
  have h2 : rep2.state zBlock = 0 := twoBlock_extensions_differ_on_center.2.1
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · intro m; simp [rep1_state, rep2_state, inc]
  · intro U hU
    exact central_support_separation_kills_intertwiners rep1 rep2 zBlock zBlock_central_proj h1 h2 U
      (fun v => hU zBlock v)
  · intro U hU
    exact central_support_separation_no_injective_intertwiner rep1 rep2 zBlock zBlock_central_proj h1 h2
      (by rw [twoBlock_extensions_differ_on_center.2.2]; omega) U hU
  · intro U hU
    exact central_support_separation_kills_compressed_intertwiners rep1 rep2 zBlock (inc ⟨1, 0, 0, 0⟩)
      zBlock_central_proj h1 h2 U hU
  · exact (compressed_space_nonzero rep1 (inc ⟨1, 0, 0, 0⟩)
      (by simp [twoBlock, inc, M2.mul]) (by rw [rep1_state]; simp [inc])).2

/-! ## Part VI: contrasts on `A_in ⊗ B` — abelian versus simple relative commutant -/

/-- Diagonal matrix with entries `d`. -/
noncomputable def diagm {J : Type} (d : J → Int) : J → J → Int := fun a b => @ite _ (a = b) (Classical.propDecidable _) (d a) 0

/-- **Abelian relative commutant `B = ℂ^m`.** Every extension of the pure incoming vector state is a
mixture of the product states `ω_0 ⊗ ev_α`: on `a ⊗ diag(d)` (real `a`) the functional equals
`a_(x0,x0) * Σ_α λ_α d_α` with weights `λ_α ≥ 0` summing to `N`. -/
theorem abelian_commutant_extensions_are_point_mixtures {I J : Type} [DecidableEq I] [DecidableEq J]
    (LI : List I) (LJ : List J) (hI : LI.Nodup) (hJ : LJ.Nodup) (x0 : I) (hx0 : x0 ∈ LI) (N : Int)
    (R S : I × J → I × J → Int) (hD : IsDensity (pl LI LJ) R S)
    (hres : RestrictsToVectorState LI LJ x0 N R S) (aR : I → I → Int) (d : J → Int) :
    trRe (pl LI LJ) R S (tensRe aR zm (diagm d) zm) (tensIm aR zm (diagm d) zm) =
      aR x0 x0 * lsum LJ (fun α => R (x0, α) (x0, α) * d α) ∧
    (∀ α, α ∈ LJ → 0 ≤ R (x0, α) (x0, α)) ∧ lsum LJ (fun α => R (x0, α) (x0, α)) = N := by
  have hnd := nodup_pl LI LJ hI hJ
  refine ⟨?_, ?_, ?_⟩
  · rw [(pure_incoming_restriction_factorizes LI LJ hI hJ x0 hx0 N R S hD hres aR zm (diagm d) zm).1]
    have h : trRe LJ (blk x0 R) (blk x0 S) (diagm d) zm = lsum LJ (fun α => R (x0, α) (x0, α) * d α) := by
      unfold trRe
      apply lsum_congr; intro a ha
      rw [lsum_single LJ hJ a ha]
      · (dsimp only [diagm, zm, blk] <;> simp)
      · intro b _ hba; (dsimp only [diagm, zm] <;> simp [hba])
    rw [h]; (dsimp only [zm] <;> simp)
  · intro α hα
    exact density_diag_nonneg (pl LI LJ) hnd R S hD (x0, α) ((mem_pl LI LJ x0 α).mpr ⟨hx0, hα⟩)
  · have hm := hres (munit x0) zm
    rw [trRe_unit_tensor_id LI LJ hI hJ R S x0 hx0] at hm
    dsimp only [munit] at hm
    simpa using hm

/-- Matrix product over the index list `L`. -/
def mmul {ι : Type} (L : List ι) (X Y : ι → ι → Int) : ι → ι → Int :=
  fun p q => lsum L (fun r => X p r * Y r q)

/-- Matrix unit `E_ab`. -/
noncomputable def eunit {ι : Type} (a b : ι) : ι → ι → Int := fun p q => @ite _ (p = a ∧ q = b) (Classical.propDecidable _) 1 0

theorem mmul_eunit_right {ι : Type} [DecidableEq ι] (L : List ι) (hnd : L.Nodup) (Z : ι → ι → Int)
    (a b p q : ι) (ha : a ∈ L) : mmul L Z (eunit a b) p q = Z p a * (if q = b then 1 else 0) := by
  unfold mmul
  rw [lsum_single L hnd a ha]
  · (dsimp only [eunit] <;> simp)
  · intro r _ hra; (dsimp only [eunit] <;> simp [hra])

theorem mmul_eunit_left {ι : Type} [DecidableEq ι] (L : List ι) (hnd : L.Nodup) (Z : ι → ι → Int)
    (a b p q : ι) (hb : b ∈ L) : mmul L (eunit a b) Z p q = (if p = a then 1 else 0) * Z b q := by
  unfold mmul
  rw [lsum_single L hnd b hb]
  · (dsimp only [eunit] <;> simp)
  · intro r _ hrb; (dsimp only [eunit] <;> simp [hrb])

/-- **Simple relative commutant.** In a full matrix algebra `M_L` (for `L = pl LI LJ` this is
`M_n ⊗ M_m`), an element commuting with every matrix unit is a scalar. -/
theorem full_matrix_center_is_scalar {ι : Type} [DecidableEq ι] (L : List ι) (hnd : L.Nodup)
    (Z : ι → ι → Int)
    (hZ : ∀ a b p q, a ∈ L → b ∈ L → mmul L Z (eunit a b) p q = mmul L (eunit a b) Z p q) :
    (∀ p q, p ∈ L → q ∈ L → p ≠ q → Z p q = 0) ∧ (∀ p q, p ∈ L → q ∈ L → Z p p = Z q q) := by
  constructor
  · intro p q _ hq hpq
    have h := hZ q q p q hq hq
    rw [mmul_eunit_right L hnd Z q q p q hq, mmul_eunit_left L hnd Z q q p q hq] at h
    simpa [hpq] using h
  · intro p q hp hq
    have h := hZ p q p q hp hq
    rw [mmul_eunit_right L hnd Z p q p q hp, mmul_eunit_left L hnd Z p q p q hq] at h
    simpa using h

/-- Hence a central idempotent of a full matrix algebra is `0` or `1`, so no central projection can give
two states different weights `ω₁(z) = ω₁(1)`, `ω₂(z) = 0` with both states normalized: the mechanism of
Part IV is unavailable when the relative commutant is simple. -/
theorem full_matrix_central_idempotent_trivial {ι : Type} [DecidableEq ι] (L : List ι) (hnd : L.Nodup)
    (Z : ι → ι → Int)
    (hZ : ∀ a b p q, a ∈ L → b ∈ L → mmul L Z (eunit a b) p q = mmul L (eunit a b) Z p q)
    (hidem : ∀ p q, p ∈ L → q ∈ L → mmul L Z Z p q = Z p q) (p0 : ι) (hp0 : p0 ∈ L) :
    (∀ p q, p ∈ L → q ∈ L → Z p q = 0) ∨ (∀ p q, p ∈ L → q ∈ L → Z p q = if p = q then 1 else 0) := by
  have hs := full_matrix_center_is_scalar L hnd Z hZ
  have hsq : Z p0 p0 * Z p0 p0 = Z p0 p0 := by
    have h := hidem p0 p0 hp0 hp0
    unfold mmul at h
    rw [lsum_single L hnd p0 hp0] at h
    · exact h
    · intro r hr hrp
      rw [hs.1 p0 r hp0 hr (Ne.symm hrp)]; grind
  have hcase : Z p0 p0 = 0 ∨ Z p0 p0 = 1 := by
    have h2 : Z p0 p0 * (Z p0 p0 - 1) = 0 := by grind
    rcases Int.mul_eq_zero.mp h2 with h | h
    · exact Or.inl h
    · exact Or.inr (by omega)
  rcases hcase with h0 | h1
  · left
    intro p q hp hq
    by_cases hpq : p = q
    · subst hpq; rw [hs.2 p p0 hp hp0]; exact h0
    · exact hs.1 p q hp hq hpq
  · right
    intro p q hp hq
    by_cases hpq : p = q
    · subst hpq; rw [hs.2 p p0 hp hp0, h1]; simp
    · simp only [hpq]; exact hs.1 p q hp hq hpq

/-- Rank-one real density `e_p e_p^T`. -/
noncomputable def rank1 {ι : Type} (p : ι) : ι → ι → Int := fun r s => @ite _ (r = p ∧ s = p) (Classical.propDecidable _) 1 0

theorem bil_rank1 {ι : Type} [DecidableEq ι] (L : List ι) (hnd : L.Nodup) (p : ι) (hp : p ∈ L)
    (u w : ι → Int) : bil L (rank1 p) u w = u p * w p := by
  unfold bil
  rw [lsum_single L hnd p hp]
  · rw [lsum_single L hnd p hp]
    · (dsimp only [rank1] <;> simp)
    · intro q _ hq; (dsimp only [rank1] <;> simp [hq])
  · intro r _ hr
    apply lsum_eq_zero_of_forall; intro q _
    (dsimp only [rank1] <;> simp [hr])

theorem rank1_isDensity {ι : Type} [DecidableEq ι] (L : List ι) (hnd : L.Nodup) (p : ι) (hp : p ∈ L) :
    IsDensity L (rank1 p) zm := by
  refine ⟨?_, ?_, ?_⟩
  · intro r s _ _; unfold rank1; by_cases hr : r = p <;> by_cases hs : s = p <;> simp [hr, hs]
  · intro r s _ _; (dsimp only [zm] <;> simp)
  · intro x y
    unfold herm
    rw [bil_rank1 L hnd p hp, bil_rank1 L hnd p hp]
    have hz1 : bil L zm x y = 0 := by
      unfold bil; apply lsum_eq_zero_of_forall; intro _ _; apply lsum_eq_zero_of_forall; intro _ _
      (dsimp only [zm] <;> simp)
    have hz2 : bil L zm y x = 0 := by
      unfold bil; apply lsum_eq_zero_of_forall; intro _ _; apply lsum_eq_zero_of_forall; intro _ _
      (dsimp only [zm] <;> simp)
    rw [hz1, hz2]
    have := sq_nonneg_int (x p)
    have := sq_nonneg_int (y p)
    omega

theorem trRe_rank1 {ι : Type} [DecidableEq ι] (L : List ι) (hnd : L.Nodup) (p : ι) (hp : p ∈ L)
    (AR AI : ι → ι → Int) : trRe L (rank1 p) zm AR AI = AR p p := by
  unfold trRe
  rw [lsum_single L hnd p hp]
  · rw [lsum_single L hnd p hp]
    · (dsimp only [rank1, zm] <;> simp)
    · intro q _ hq; (dsimp only [rank1, zm] <;> simp [hq])
  · intro r _ hr
    apply lsum_eq_zero_of_forall; intro q _
    (dsimp only [rank1, zm] <;> simp [hr])

/-- Permutation matrix of `τ`: `U e_s = e_(τ s)`. -/
noncomputable def permU {ι : Type} (τ : ι → ι) : ι → ι → Int := fun r s => @ite _ (r = τ s) (Classical.propDecidable _) 1 0

/-- Real part of the conjugation `U* A U` by a real matrix `U`. -/
def conjBy {ι : Type} (L : List ι) (U AR : ι → ι → Int) : ι → ι → Int :=
  fun p q => lsum L (fun r => lsum L (fun s => U r p * AR r s * U s q))

theorem conjBy_permU {ι : Type} [DecidableEq ι] (L : List ι) (hnd : L.Nodup) (τ : ι → ι)
    (AR : ι → ι → Int) (p q : ι) (hp : τ p ∈ L) (hq : τ q ∈ L) :
    conjBy L (permU τ) AR p q = AR (τ p) (τ q) := by
  unfold conjBy
  rw [lsum_single L hnd (τ p) hp]
  · rw [lsum_single L hnd (τ q) hq]
    · (dsimp only [permU] <;> simp)
    · intro s _ hs; (dsimp only [permU] <;> simp [hs])
  · intro r _ hr
    apply lsum_eq_zero_of_forall; intro s _
    (dsimp only [permU] <;> simp [hr])

/-- The permutation matrix of an involution of `L` is orthogonal: `U^T U = 1` on `L`. -/
theorem permU_orthogonal {ι : Type} [DecidableEq ι] (L : List ι) (hnd : L.Nodup) (τ : ι → ι)
    (hinv : ∀ p, τ (τ p) = p) (p q : ι) (hp : τ p ∈ L) :
    lsum L (fun r => permU τ r p * permU τ r q) = if p = q then 1 else 0 := by
  rw [lsum_single L hnd (τ p) hp]
  · by_cases hpq : p = q
    · subst hpq; (dsimp only [permU] <;> simp)
    · have hne : τ p ≠ τ q := fun h => hpq (by rw [← hinv p, h, hinv q])
      (dsimp only [permU] <;> simp [hne, hpq])
  · intro r _ hr; (dsimp only [permU] <;> simp [hr])

/-- Swap `α` and `β` in the second tensor factor (the unitary `1 ⊗ U_swap`). -/
noncomputable def swapJ {I J : Type} (α β : J) : I × J → I × J :=
  fun p => (p.1, @ite _ (p.2 = α) (Classical.propDecidable _) β (@ite _ (p.2 = β) (Classical.propDecidable _) α p.2))

theorem swapJ_invol {I J : Type} (α β : J) (p : I × J) : swapJ α β (swapJ α β p) = p := by
  cases p with
  | mk i a =>
    unfold swapJ
    by_cases ha : a = α
    · subst ha; by_cases hb : β = a <;> simp [hb]
    · by_cases hb : a = β
      · subst hb; simp [ha]
      · simp [ha, hb]

/-- **Simple relative commutant: distinct but unitarily equivalent pure extensions.** For `α ≠ β`, the
product vector states `ω_0 ⊗ e_α` and `ω_0 ⊗ e_β` are both positive extensions of the same incoming
vector state, they differ on `1 ⊗ E_αα`, and `ω_0 ⊗ e_β = (ω_0 ⊗ e_α) ∘ Ad(1 ⊗ U_swap)` with
`1 ⊗ U_swap` an orthogonal permutation matrix. -/
theorem simple_commutant_basis_extensions_distinct_but_conjugate {I J : Type} [DecidableEq I]
    [DecidableEq J] (LI : List I) (LJ : List J) (hI : LI.Nodup) (hJ : LJ.Nodup) (x0 : I) (hx0 : x0 ∈ LI)
    (α β : J) (hα : α ∈ LJ) (hβ : β ∈ LJ) (hαβ : α ≠ β) :
    IsDensity (pl LI LJ) (rank1 (x0, α)) zm ∧ IsDensity (pl LI LJ) (rank1 (x0, β)) zm ∧
    RestrictsToVectorState LI LJ x0 1 (rank1 (x0, α)) zm ∧
    RestrictsToVectorState LI LJ x0 1 (rank1 (x0, β)) zm ∧
    trRe (pl LI LJ) (rank1 (x0, α)) zm (tensRe idm zm (eunit α α) zm) (tensIm idm zm (eunit α α) zm) = 1 ∧
    trRe (pl LI LJ) (rank1 (x0, β)) zm (tensRe idm zm (eunit α α) zm) (tensIm idm zm (eunit α α) zm) = 0 ∧
    (∀ AR AI : I × J → I × J → Int,
      trRe (pl LI LJ) (rank1 (x0, β)) zm AR AI =
        trRe (pl LI LJ) (rank1 (x0, α)) zm (conjBy (pl LI LJ) (permU (swapJ α β)) AR)
          (conjBy (pl LI LJ) (permU (swapJ α β)) AI)) ∧
    (∀ p q, p ∈ pl LI LJ → lsum (pl LI LJ) (fun r => permU (swapJ α β) r p * permU (swapJ α β) r q) =
      if p = q then 1 else 0) := by
  have hnd := nodup_pl LI LJ hI hJ
  have hmα : (x0, α) ∈ pl LI LJ := (mem_pl LI LJ x0 α).mpr ⟨hx0, hα⟩
  have hmβ : (x0, β) ∈ pl LI LJ := (mem_pl LI LJ x0 β).mpr ⟨hx0, hβ⟩
  have hswap_mem : ∀ p, p ∈ pl LI LJ → swapJ α β p ∈ pl LI LJ := by
    intro p hp
    have h := (mem_pl' LI LJ p).mp hp
    apply (mem_pl' LI LJ _).mpr
    refine ⟨h.1, ?_⟩
    unfold swapJ
    by_cases h1 : p.2 = α
    · simp [h1, hβ]
    · by_cases h2 : p.2 = β
      · simp [h2, Ne.symm hαβ, hα]
      · simp [h1, h2, h.2]
  refine ⟨rank1_isDensity _ hnd _ hmα, rank1_isDensity _ hnd _ hmβ, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · intro aR aI; rw [trRe_rank1 _ hnd _ hmα]; (dsimp only [tensRe, idm, zm] <;> simp)
  · intro aR aI; rw [trRe_rank1 _ hnd _ hmβ]; (dsimp only [tensRe, idm, zm] <;> simp)
  · rw [trRe_rank1 _ hnd _ hmα]; (dsimp only [tensRe, idm, zm, eunit] <;> simp)
  · rw [trRe_rank1 _ hnd _ hmβ]; (dsimp only [tensRe, idm, zm, eunit] <;> simp [Ne.symm hαβ])
  · intro AR AI
    rw [trRe_rank1 _ hnd _ hmβ, trRe_rank1 _ hnd _ hmα,
      conjBy_permU _ hnd _ AR _ _ (hswap_mem _ hmα) (hswap_mem _ hmα)]
    (dsimp only [swapJ] <;> simp)
  · intro p q hp
    exact permU_orthogonal _ hnd _ (swapJ_invol α β) p q (hswap_mem _ hp)

/-! ## Part VII: contrast — the diagonal MASA (finite-dimensional shadow of Kadison–Singer) -/

/-- A positive functional on `M_L` whose restriction to the diagonal subalgebra is the point evaluation
at `p0` (it vanishes on every other diagonal unit) is supported at `(p0, p0)`. -/
theorem diagonal_point_state_forces_rank_one_support {ι : Type} [DecidableEq ι] (L : List ι)
    (hnd : L.Nodup) (R S : ι → ι → Int) (hD : IsDensity L R S) (p0 : ι)
    (hdiag : ∀ p, p ∈ L → p ≠ p0 → R p p = 0) :
    ∀ p q, p ∈ L → q ∈ L → (p ≠ p0 ∨ q ≠ p0) → R p q = 0 ∧ S p q = 0 := by
  intro p q hp hq h
  rcases h with h | h
  · exact density_zero_diag_forces_zero_row L hnd R S hD p q hp hq (hdiag p hp h)
  · have hz := density_zero_diag_forces_zero_row L hnd R S hD q p hq hp (hdiag q hq h)
    refine ⟨?_, ?_⟩
    · rw [hD.symm p q hp hq]; exact hz.1
    · rw [hD.anti p q hp hq, hz.2]; rfl

/-- **Unique extension from the diagonal MASA.** Such a functional is `R p0 p0` times the vector state of
`e_p0` on all of `M_L`: the pure state of the diagonal subalgebra extends uniquely. -/
theorem diagonal_point_state_extends_uniquely {ι : Type} [DecidableEq ι] (L : List ι) (hnd : L.Nodup)
    (R S : ι → ι → Int) (hD : IsDensity L R S) (p0 : ι) (hp0 : p0 ∈ L)
    (hdiag : ∀ p, p ∈ L → p ≠ p0 → R p p = 0) (AR AI : ι → ι → Int) :
    trRe L R S AR AI = R p0 p0 * AR p0 p0 ∧ trIm L R S AR AI = R p0 p0 * AI p0 p0 := by
  have hs := diagonal_point_state_forces_rank_one_support L hnd R S hD p0 hdiag
  have hS0 : S p0 p0 = 0 := by have := hD.anti p0 p0 hp0 hp0; omega
  constructor
  · unfold trRe
    rw [lsum_single L hnd p0 hp0]
    · rw [lsum_single L hnd p0 hp0]
      · rw [hS0]; grind
      · intro q hq hqp; rw [(hs p0 q hp0 hq (Or.inr hqp)).1, (hs p0 q hp0 hq (Or.inr hqp)).2]; grind
    · intro p hp hpp
      apply lsum_eq_zero_of_forall; intro q hq
      rw [(hs p q hp hq (Or.inl hpp)).1, (hs p q hp hq (Or.inl hpp)).2]; grind
  · unfold trIm
    rw [lsum_single L hnd p0 hp0]
    · rw [lsum_single L hnd p0 hp0]
      · rw [hS0]; grind
      · intro q hq hqp; rw [(hs p0 q hp0 hq (Or.inr hqp)).1, (hs p0 q hp0 hq (Or.inr hqp)).2]; grind
    · intro p hp hpp
      apply lsum_eq_zero_of_forall; intro q hq
      rw [(hs p q hp hq (Or.inl hpp)).1, (hs p q hp hq (Or.inl hpp)).2]; grind

end PureExtensionAudit
