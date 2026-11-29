import Init.Data.Rat.Lemmas
import Init.Grind.Ordered.Rat

/-!
# AdS thermal weights on a disjoint joint cut

Finite-subset proofs for Chandrasekaran (5.41)–(5.46). Boundary labels may
have arbitrary cardinality. An exhaustive finite area basis and rational
weights isolate the signed gluing test from the physical sewing hypothesis.
PROOF.md gives the operator interpretation, primary sources and prior proofs.
-/

namespace AdSThermalAudit.Joint

/-- A rational sum over a finite enumeration. -/
def total (xs : List α) (f : α → Rat) : Rat :=
  match xs with
  | [] => 0
  | a :: as => f a + total as f

private theorem total_eq_map_sum (xs : List α) (f : α → Rat) : total xs f = (xs.map f).sum := by
  induction xs with
  | nil => rfl
  | cons a xs ih => simp [total, ih, List.sum_cons]

private theorem total_congr (xs : List α) {f g : α → Rat} (h : ∀ a, f a = g a) :
    total xs f = total xs g := by rw [funext h]

private theorem total_add (xs : List α) (f g : α → Rat) :
    total xs (fun a => f a + g a) = total xs f + total xs g := by
  induction xs with
  | nil => change (0 : Rat) = 0 + 0; exact (Rat.zero_add _).symm
  | cons a xs ih => simp only [total, ih]; grind

private theorem total_scale (xs : List α) (k : Rat) (f : α → Rat) :
    total xs (fun a => k * f a) = k * total xs f := by
  induction xs with
  | nil => simp [total]
  | cons a xs ih => simp only [total, ih]; grind

private theorem total_nonneg (xs : List α) (f : α → Rat) (h : ∀ a, 0 ≤ f a) :
    0 ≤ total xs f := by
  induction xs with
  | nil => exact Rat.le_refl
  | cons a xs ih => exact Rat.add_nonneg (h a) ih

private theorem total_append (xs ys : List α) (f : α → Rat) :
    total (xs ++ ys) f = total xs f + total ys f := by
  induction xs with
  | nil => simp [total, Rat.zero_add]
  | cons a xs ih => simp only [List.cons_append, total, ih]; grind

private theorem total_map (xs : List α) (k : α → β) (f : β → Rat) :
    total (xs.map k) f = total xs (fun a => f (k a)) := by
  induction xs <;> simp_all [total]

/-- Finite area eigenbasis, normalized diagonal probability and band membership. -/
structure Profile (α : Type) where
  carrier : List α
  nodup : carrier.Nodup
  complete : ∀ a, a ∈ carrier
  weight : α → Rat
  nonneg : ∀ a, 0 ≤ weight a
  normalized : total carrier weight = 1
  band : α → Bool

def magnitude (x : Rat) : Rat := if 0 ≤ x then x else -x

private theorem magnitude_nonneg (x : Rat) : 0 ≤ magnitude x := by
  unfold magnitude; split <;> grind

def ThermalBounded (w : ι → Rat) : Prop := ∃ B : Rat, ∀ J : List ι, J.Nodup → total J w ≤ B

namespace Profile

variable {α ι : Type}

def mass (P : Profile α) : Rat := total P.carrier (fun a => if P.band a then P.weight a else 0)

def entry (P : Profile α) (w : Rat) (a : α) : Rat :=
  w * P.weight a * ((if P.band a then 1 else 0) - P.mass)

def signedCut (P : Profile α) (w : ι → Rat) (F : List (ι × α)) : Rat :=
  total F (fun x => P.entry (w x.1) x.2)

def absCut (P : Profile α) (w : ι → Rat) (F : List (ι × α)) : Rat :=
  total F (fun x => magnitude (P.entry (w x.1) x.2))

private def inside (P : Profile α) (a : α) := if P.band a then P.weight a else 0
private def outside (P : Profile α) (a : α) := if P.band a then 0 else P.weight a

private theorem split_mass (P : Profile α) : total P.carrier P.outside = 1 - P.mass := by
  have h := total_add P.carrier P.inside P.outside
  have hp : (fun a => P.inside a + P.outside a) = P.weight := by
    funext a
    cases h : P.band a <;> simp [inside, outside, h, Rat.add_zero, Rat.zero_add]
  rw [hp, P.normalized] at h
  change total P.carrier P.outside = 1 - total P.carrier P.inside
  grind

private theorem inside_nonneg (P : Profile α) (a : α) : 0 ≤ P.inside a := by
  cases h : P.band a <;> simp [inside, h, P.nonneg]

private theorem outside_nonneg (P : Profile α) (a : α) : 0 ≤ P.outside a := by
  cases h : P.band a <;> simp [outside, h, P.nonneg]

private theorem mass_bounds (P : Profile α) : 0 ≤ P.mass ∧ P.mass ≤ 1 := by
  have ho := total_nonneg P.carrier P.outside P.outside_nonneg
  rw [P.split_mass] at ho
  exact ⟨total_nonneg _ _ P.inside_nonneg, by grind⟩

theorem complete_row_sum (P : Profile α) (w : Rat) : total P.carrier (P.entry w) = 0 := by
  have h (a : α) : P.entry w a =
      (w * (1 - P.mass)) * P.inside a + (-(w * P.mass)) * P.outside a := by
    cases hb : P.band a <;> simp [entry, inside, outside, hb] <;> grind
  rw [total_congr P.carrier h, total_add, total_scale, total_scale, P.split_mass]
  change (w * (1 - P.mass)) * P.mass + (-(w * P.mass)) * (1 - P.mass) = 0
  grind

theorem complete_row_variation (P : Profile α) {w : Rat} (hw : 0 ≤ w) :
    total P.carrier (fun a => magnitude (P.entry w a)) = (2 * P.mass * (1 - P.mass)) * w := by
  have h (a : α) : magnitude (P.entry w a) =
      (w * (1 - P.mass)) * P.inside a + (w * P.mass) * P.outside a := by
    have h0 := Rat.mul_nonneg hw (P.nonneg a)
    have hp := P.mass_bounds
    cases hb : P.band a with
    | false =>
      have h1 := Rat.mul_nonneg h0 hp.1
      simp [entry, inside, outside, hb, magnitude]
      split <;> grind
    | true =>
      have h1 := Rat.mul_nonneg h0 (show 0 ≤ 1-P.mass by grind)
      simp [entry, inside, outside, hb, magnitude, h1]
      grind
  rw [total_congr P.carrier h, total_add, total_scale, total_scale, P.split_mass]
  change (w * (1 - P.mass)) * P.mass + (w * P.mass) * (1 - P.mass) = _
  grind

theorem append_outside_column (P : Profile α) (w : ι → Rat) (F : List (ι × α))
    (J : List ι) (a₀ : α) (hout : P.band a₀ = false) :
    P.signedCut w (F ++ J.map (fun i => (i,a₀))) =
      P.signedCut w F - (P.mass * P.weight a₀) * total J w := by
  unfold signedCut
  rw [total_append, total_map]
  have he (i : ι) : P.entry (w i) a₀ = (-(P.mass * P.weight a₀)) * w i := by
    simp [entry, hout]; grind
  rw [total_congr J he, total_scale]
  grind

end Profile
end AdSThermalAudit.Joint

namespace AdSThermalAudit.Joint

private theorem total_perm {F G : List α} (p : F.Perm G) (f : α → Rat) :
    total F f = total G f := by
  induction p with
  | nil => rfl
  | cons a _ ih => simp only [total, ih]
  | swap a b r => simp only [total]; grind
  | trans _ _ h₁ h₂ => exact h₁.trans h₂

/-- Monotonicity for actual subset inclusion; the smaller list has no repeats. -/
private theorem total_le_of_subset {F G : List α} (hF : F.Nodup) (hFG : F ⊆ G)
    (f : α → Rat) (hf : ∀ a, 0 ≤ f a) : total F f ≤ total G f := by
  classical
  induction F generalizing G with
  | nil => exact total_nonneg G f hf
  | cons a xs ih =>
    obtain ⟨hax, hd⟩ := List.nodup_cons.mp hF
    have ha : a ∈ G := hFG (List.mem_cons_self ..)
    have hsub : xs ⊆ G.erase a := by
      intro x hx
      have hxa : x ≠ a := fun h => hax (h ▸ hx)
      exact (List.mem_erase_of_ne hxa).mpr (hFG (List.mem_cons_of_mem _ hx))
    have hle := ih hd hsub
    rw [total_perm (List.perm_cons_erase ha) f]
    change f a + total xs f ≤ f a + total (G.erase a) f
    grind

private theorem exists_nodup_cover (xs : List α) : ∃ J : List α, J.Nodup ∧ xs ⊆ J := by
  induction xs with
  | nil => exact ⟨[], by simp, fun _ h => h⟩
  | cons a xs ih =>
    obtain ⟨J, hd, hs⟩ := ih
    by_cases h : a ∈ J
    · exact ⟨J, hd, List.cons_subset.mpr ⟨h, hs⟩⟩
    · exact ⟨a :: J, List.nodup_cons.mpr ⟨h, hd⟩, List.cons_subset_cons a hs⟩

namespace Profile

variable {α ι : Type}

def fullRows (P : Profile α) (J : List ι) : List (ι × α) :=
  J.flatMap (fun i => P.carrier.map (fun a => (i,a)))

private theorem full_rows_nodup (P : Profile α) {J : List ι} (hd : J.Nodup) :
    (P.fullRows J).Nodup := by
  apply List.pairwise_flatMap.mpr
  constructor
  · intro i _
    exact List.pairwise_map.mpr (P.nodup.imp (fun h e => h (congrArg Prod.snd e)))
  · apply hd.imp
    intro i j hij pair hp other ho e
    obtain ⟨a, _, rfl⟩ := List.mem_map.mp hp
    obtain ⟨b, _, rfl⟩ := List.mem_map.mp ho
    exact hij (congrArg Prod.fst e)

private theorem total_full_rows (P : Profile α) (J : List ι) (f : ι × α → Rat) :
    total (P.fullRows J) f = total J (fun i => total P.carrier (fun a => f (i,a))) := by
  induction J with
  | nil => rfl
  | cons i J ih =>
    change total (P.carrier.map (fun a => (i,a)) ++ P.fullRows J) f = _
    rw [total_append, total_map, ih]
    rfl

theorem full_rows_signed (P : Profile α) (w : ι → Rat) (J : List ι) :
    P.signedCut w (P.fullRows J) = 0 := by
  unfold signedCut
  rw [total_full_rows]
  induction J with
  | nil => rfl
  | cons i J ih =>
    change total P.carrier (P.entry (w i)) + _ = _
    rw [P.complete_row_sum, ih, Rat.zero_add]

theorem full_rows_variation (P : Profile α) (w : ι → Rat) (hw : ∀ i, 0 ≤ w i) (J : List ι) :
    P.absCut w (P.fullRows J) = (2 * P.mass * (1 - P.mass)) * total J w := by
  unfold absCut
  rw [total_full_rows]
  change total J (fun i => total P.carrier (fun a => magnitude (P.entry (w i) a))) = _
  simpa only [P.complete_row_variation (hw _)] using
    (total_scale J (2 * P.mass * (1 - P.mass)) w)

private theorem exists_rectangular_cover (P : Profile α) (F : List (ι × α)) :
    ∃ J : List ι, J.Nodup ∧ F ⊆ P.fullRows J := by
  obtain ⟨J, hd, hs⟩ := exists_nodup_cover (F.map Prod.fst)
  refine ⟨J, hd, ?_⟩
  intro pair hp
  rcases pair with ⟨i,a⟩
  exact List.mem_flatMap.mpr ⟨i, hs (List.mem_map.mpr ⟨(i,a), hp, rfl⟩),
    List.mem_map.mpr ⟨a, P.complete a, rfl⟩⟩

/-- Absolute diagonal sums on every duplicate-free list of pairs, including
    lists that meet a different part of the area basis on each AdS row. -/
def AbsoluteBounded (P : Profile α) (w : ι → Rat) : Prop :=
  ∃ B : Rat, ∀ F : List (ι × α), F.Nodup → P.absCut w F ≤ B

theorem absolute_bounded_iff_thermal (P : Profile α) (w : ι → Rat)
    (hw : ∀ i, 0 ≤ w i) (hp : 0 < P.mass) (hq : P.mass < 1) :
    P.AbsoluteBounded w ↔ ThermalBounded w := by
  let K := 2 * P.mass * (1 - P.mass)
  have hk : 0 < K := Rat.mul_pos (Rat.mul_pos (by grind) hp) (by grind)
  constructor
  · rintro ⟨B, h⟩
    refine ⟨B / K, fun J hd => ?_⟩
    have hs := h (P.fullRows J) (P.full_rows_nodup hd)
    rw [P.full_rows_variation w hw] at hs
    have he := Rat.div_mul_cancel (a := B) (Rat.ne_of_lt hk).symm
    change K * total J w ≤ B at hs
    by_cases hle : total J w ≤ B / K
    · exact hle
    · have hgt : B / K < total J w := by grind
      have := Rat.mul_lt_mul_of_pos_right hgt hk
      grind
  · rintro ⟨M, h⟩
    refine ⟨K * M, fun F hd => ?_⟩
    obtain ⟨J, hJ, hsub⟩ := P.exists_rectangular_cover F
    have hs := total_le_of_subset hd hsub
      (fun x => magnitude (P.entry (w x.1) x.2)) (fun x => magnitude_nonneg _)
    change P.absCut w F ≤ P.absCut w (P.fullRows J) at hs
    rw [P.full_rows_variation w hw] at hs
    exact Rat.le_trans hs (Rat.mul_le_mul_of_nonneg_left (h J hJ) (Rat.le_of_lt hk))

/-- All finite selections in one fixed outside column, starting from the empty cut. -/
def ColumnBoundedBelow (P : Profile α) (w : ι → Rat) (a₀ : α) : Prop :=
  ∃ L : Rat, ∀ J : List ι, J.Nodup → L ≤ P.signedCut w (J.map (fun i => (i,a₀)))

theorem outside_column_bounded_iff_thermal (P : Profile α) (w : ι → Rat) (a₀ : α)
    (hout : P.band a₀ = false) (hp : 0 < P.mass) (hv : 0 < P.weight a₀) :
    P.ColumnBoundedBelow w a₀ ↔ ThermalBounded w := by
  let K := P.mass * P.weight a₀
  have hk : 0 < K := Rat.mul_pos hp hv
  have shift (J : List ι) : P.signedCut w (J.map (fun i => (i,a₀))) = -(K * total J w) := by
    have he := P.append_outside_column w [] J a₀ hout
    change P.signedCut w (J.map (fun i => (i,a₀))) = 0 - K * total J w at he
    grind
  constructor
  · rintro ⟨L, h⟩
    refine ⟨-L / K, fun J hd => ?_⟩
    have hs := h J hd
    rw [shift] at hs
    have he := Rat.div_mul_cancel (a := -L) (Rat.ne_of_lt hk).symm
    by_cases hle : total J w ≤ -L / K
    · exact hle
    · have hgt : -L / K < total J w := by grind
      have := Rat.mul_lt_mul_of_pos_right hgt hk
      grind
  · rintro ⟨B, h⟩
    refine ⟨-(K*B), fun J hd => ?_⟩
    rw [shift]
    have := Rat.mul_le_mul_of_nonneg_left (h J hd) (Rat.le_of_lt hk)
    grind

end Profile
end AdSThermalAudit.Joint

namespace AdSThermalAudit.Joint

private theorem positive_total_iff_positive_member (xs : List α) (f : α → Rat)
    (hn : ∀ x, 0 ≤ f x) : 0 < total xs f ↔ ∃ x ∈ xs, 0 < f x := by
  constructor
  · induction xs with
    | nil => intro h; change 0 < (0 : Rat) at h; grind
    | cons x xs ih =>
      intro h
      change 0 < f x + total xs f at h
      by_cases hx : 0 < f x
      · exact ⟨x, List.mem_cons_self .., hx⟩
      · obtain ⟨y, hy, hpos⟩ := ih (by grind)
        exact ⟨y, List.mem_cons_of_mem _ hy, hpos⟩
  · rintro ⟨x, hx, h⟩
    have hle := total_le_of_subset (F := [x]) (G := xs) (by simp)
      (by
        intro y hy
        have e : y = x := by simpa using hy
        simpa only [e] using hx) f hn
    change f x + 0 ≤ total xs f at hle
    grind

namespace Profile

/-- Both sides of the band carry positive weight exactly when its mass lies
strictly between zero and one. This constructs the area labels used by the shift. -/
theorem split_mass_iff_positive_labels (P : Profile α) :
    (0 < P.mass ∧ P.mass < 1) ↔
      (∃ a, P.band a = true ∧ 0 < P.weight a) ∧
      (∃ a, P.band a = false ∧ 0 < P.weight a) := by
  have hi := positive_total_iff_positive_member P.carrier P.inside P.inside_nonneg
  have ho := positive_total_iff_positive_member P.carrier P.outside P.outside_nonneg
  rw [P.split_mass] at ho
  change 0 < P.mass ↔ _ at hi
  constructor
  · rintro ⟨hp, hq⟩
    obtain ⟨a, _, ha⟩ := hi.mp hp
    obtain ⟨b, _, hb⟩ := ho.mp (by grind)
    exact ⟨⟨a, by cases h : P.band a <;> simp_all [inside] <;> grind⟩,
      ⟨b, by cases h : P.band b <;> simp_all [outside] <;> grind⟩⟩
  · rintro ⟨⟨a, ha, hp⟩, ⟨b, hb, hq⟩⟩
    have h₁ := hi.mpr ⟨a, P.complete a, by simpa [inside, ha] using hp⟩
    have h₂ := ho.mpr ⟨b, P.complete b, by simpa [outside, hb] using hq⟩
    grind

end Profile
end AdSThermalAudit.Joint

namespace AdSThermalAudit.Joint.Profile

variable {α ι : Type}

/-- The net is directed by inclusion of finite sets of distinct product labels. -/
def CutTendsToZero (P : Profile α) (w : ι → Rat) : Prop :=
  ∀ ε : Rat, 0 < ε → ∃ anchor : List (ι × α), anchor.Nodup ∧
    ∀ F : List (ι × α), F.Nodup → anchor ⊆ F → magnitude (P.signedCut w F) < ε

private theorem split_boundary_sum [DecidableEq ι] (J seen : List ι) (w : ι → Rat) :
    total J w = total (J.filter (fun i => decide (i ∈ seen))) w +
      total (J.filter (fun i => decide (i ∉ seen))) w := by
  induction J with
  | nil => exact (Rat.zero_add 0).symm
  | cons i J ih =>
    by_cases h : i ∈ seen <;> simp [total, h] <;> grind

/-- A lower bound on all extensions of one anchor controls the thermal mass. -/
theorem thermalBounded_of_eventual_lower (P : Profile α) (w : ι → Rat)
    (hw : ∀ i, 0 ≤ w i) (a₀ : α) (hout : P.band a₀ = false)
    (hk : 0 < P.mass * P.weight a₀) (L : Rat) (anchor : List (ι × α))
    (ha : anchor.Nodup)
    (hlower : ∀ F : List (ι × α), F.Nodup → anchor ⊆ F → L ≤ P.signedCut w F) :
    ThermalBounded w := by
  classical
  let seen := anchor.map Prod.fst
  let k := P.mass * P.weight a₀
  let budget := (P.signedCut w anchor - L) / k
  refine ⟨total seen w + budget, ?_⟩
  intro J hJ
  let old := J.filter (fun i => decide (i ∈ seen))
  let fresh := J.filter (fun i => decide (i ∉ seen))
  have ho : old.Nodup := List.Pairwise.filter _ hJ
  have hf : fresh.Nodup := List.Pairwise.filter _ hJ
  have hold : total old w ≤ total seen w := by
    apply total_le_of_subset ho _ w hw
    intro i hi
    exact of_decide_eq_true (List.mem_filter.mp hi).2
  let column := fresh.map (fun i => (i,a₀))
  have hc : column.Nodup :=
    List.Pairwise.map _ (fun _ _ h e => h (congrArg Prod.fst e)) hf
  have hd : (anchor ++ column).Nodup := by
    refine List.nodup_append.mpr ⟨ha, hc, ?_⟩
    intro x hx y hy eq
    rcases List.mem_map.mp hy with ⟨i, hi, rfl⟩
    have hn : i ∉ seen := of_decide_eq_true (List.mem_filter.mp hi).2
    subst x
    exact hn (List.mem_map_of_mem hx)
  have h := hlower (anchor ++ column) hd (fun _ hx => List.mem_append_left _ hx)
  change L ≤ P.signedCut w (anchor ++ fresh.map (fun i => (i,a₀))) at h
  rw [P.append_outside_column w anchor fresh a₀ hout] at h
  have hb : budget * k = P.signedCut w anchor - L := Rat.div_mul_cancel (Rat.ne_of_gt hk)
  have hr : total fresh w ≤ budget := by
    apply Classical.byContradiction
    intro hn
    have hlt : budget < total fresh w := by grind
    have hh := Rat.mul_lt_mul_of_pos_left hlt hk
    change L ≤ P.signedCut w anchor - k * total fresh w at h
    change k * budget < k * total fresh w at hh
    grind
  have hs : total J w = total old w + total fresh w := split_boundary_sum J seen w
  grind

/-- A limit on all finite extensions gives the lower bound at tolerance one. -/
private theorem thermalBounded_of_cutTendsToZero (P : Profile α) (w : ι → Rat)
    (hw : ∀ i, 0 ≤ w i) (a₀ : α) (hout : P.band a₀ = false)
    (hk : 0 < P.mass * P.weight a₀) (hlim : P.CutTendsToZero w) : ThermalBounded w := by
  obtain ⟨anchor, ha, htail⟩ := hlim 1 (by decide)
  apply P.thermalBounded_of_eventual_lower w hw a₀ hout hk (-1) anchor ha
  intro F hF hext
  have h := htail F hF hext
  unfold magnitude at h
  split at h <;> grind

end AdSThermalAudit.Joint.Profile

namespace AdSThermalAudit.Joint

/-- A uniform upper budget rules out indefinitely adding disjoint blocks of
    mass at least ε. For positive weights this controls the whole omitted tail. -/
theorem small_disjoint_thermal_tails {ι : Type} (w : ι → Rat) (hb : ThermalBounded w)
    {ε : Rat} (hε : 0 < ε) :
    ∃ I : List ι, I.Nodup ∧ ∀ J : List ι, J.Nodup → (∀ i ∈ J, i ∉ I) → total J w < ε := by
  obtain ⟨B, hB⟩ := hb
  classical
  apply Classical.byContradiction
  intro hno
  have block (I : List ι) (hd : I.Nodup) :
      ∃ J : List ι, J.Nodup ∧ (∀ i ∈ J, i ∉ I) ∧ ε ≤ total J w := by
    apply Classical.byContradiction
    intro hb
    apply hno
    refine ⟨I, hd, ?_⟩
    intro J hj haway
    apply Classical.byContradiction
    intro hn
    exact hb ⟨J, hj, haway, by grind⟩
  have grow (n : Nat) : ∃ I : List ι, I.Nodup ∧ (n : Rat) * ε ≤ total I w := by
    induction n with
    | zero => exact ⟨[], List.nodup_nil, by simp [total]⟩
    | succ n ih =>
      obtain ⟨I, hd, hi⟩ := ih
      obtain ⟨J, he, haway, hj⟩ := block I hd
      refine ⟨I ++ J, ?_, ?_⟩
      · exact List.pairwise_append.mpr ⟨hd, he, fun i hi j hj heq => haway j hj (heq ▸ hi)⟩
      · rw [total_append, Rat.natCast_add]; grind
  let N := ((B/ε).floor + 1).toNat
  have ht := Rat.lt_floor_add_one (B/ε)
  have hi : (B/ε).floor + 1 ≤ (N : Int) := by dsimp [N]; omega
  have hn := Rat.intCast_le_intCast.mpr hi
  rw [Rat.intCast_natCast, Rat.intCast_add] at hn
  have hN : B/ε < (N : Rat) := by grind
  have huge := (Rat.div_lt_iff hε).mp hN
  obtain ⟨I, hd, hi⟩ := grow N
  have hbound := hB I hd
  grind

end AdSThermalAudit.Joint

namespace AdSThermalAudit.Joint.Profile

variable {α ι : Type}

private theorem magnitude_add_le (x y : Rat) :
    magnitude (x + y) ≤ magnitude x + magnitude y := by
  unfold magnitude
  split <;> split <;> split <;> grind

private theorem signed_le_variation (P : Profile α) (w : ι → Rat) (F : List (ι × α)) :
    magnitude (P.signedCut w F) ≤ P.absCut w F := by
  induction F with
  | nil => change magnitude 0 ≤ 0; unfold magnitude; split <;> grind
  | cons a xs ih =>
    change magnitude (P.entry (w a.1) a.2 + P.signedCut w xs) ≤
      magnitude (P.entry (w a.1) a.2) + P.absCut w xs
    have ht := magnitude_add_le (P.entry (w a.1) a.2) (P.signedCut w xs)
    grind

private theorem cell_mem_rectangle (P : Profile α) (I : List ι) (x : ι × α) :
    x ∈ P.fullRows I ↔ x.1 ∈ I := by
  rcases x with ⟨i,a⟩
  constructor
  · intro hx
    obtain ⟨j,hj,hm⟩ := List.mem_flatMap.mp hx
    obtain ⟨a',_,he⟩ := List.mem_map.mp hm
    cases he
    exact hj
  · intro hi
    exact List.mem_flatMap.mpr ⟨i,hi,List.mem_map.mpr ⟨a,P.complete a,rfl⟩⟩

/-- Removing every cell of the anchor rectangle leaves exactly the signed tail.
The other cells lie over a finite set of boundary indices disjoint from the anchor. -/
private theorem signed_tail_rectangle (P : Profile α) (w : ι → Rat) (hw : ∀ i, 0 ≤ w i)
    (I : List ι) (hi : I.Nodup) (F : List (ι × α)) (hf : F.Nodup) (ha : P.fullRows I ⊆ F) :
    ∃ J : List ι, J.Nodup ∧ (∀ i ∈ J, i ∉ I) ∧
      magnitude (P.signedCut w F) ≤ (2 * P.mass * (1-P.mass)) * total J w := by
  classical
  let keep := fun x : ι × α => decide (x.1 ∈ I)
  let core := F.filter keep
  let rest := F.filter (fun x => !keep x)
  have hcore : core.Perm (P.fullRows I) := by
    apply (List.perm_ext_iff_of_nodup (hf.filter _) (P.full_rows_nodup hi)).mpr
    intro x
    simp only [keep, List.mem_filter, decide_eq_true_eq, P.cell_mem_rectangle]
    exact ⟨And.right, fun h => ⟨ha ((P.cell_mem_rectangle _ _).mpr h),h⟩⟩
  have hzero : P.signedCut w core = 0 :=
    (total_perm hcore _).trans (P.full_rows_signed w I)
  have eq : P.signedCut w F = P.signedCut w rest := calc
    P.signedCut w F = P.signedCut w (core ++ rest) := total_perm (List.filter_append_perm keep F).symm _
    _ = P.signedCut w core + P.signedCut w rest := total_append _ _ _
    _ = P.signedCut w rest := by rw [hzero, Rat.zero_add]
  obtain ⟨R,hR,hcover⟩ := P.exists_rectangular_cover rest
  let J := R.filter (fun i => decide (i ∉ I))
  have hsub : rest ⊆ P.fullRows J := by
    intro x hx
    apply (P.cell_mem_rectangle _ _).mpr
    have hr := (P.cell_mem_rectangle _ _).mp (hcover hx)
    have hout : x.1 ∉ I := by
      simpa [rest, keep, List.mem_filter] using (List.mem_filter.mp hx).2
    exact List.mem_filter.mpr ⟨hr, decide_eq_true hout⟩
  refine ⟨J,hR.filter _,fun i h => of_decide_eq_true (List.mem_filter.mp h).2, ?_⟩
  have ht := total_le_of_subset (hf.filter _) hsub
    (fun x => magnitude (P.entry (w x.1) x.2)) (fun _ => magnitude_nonneg _)
  calc magnitude (P.signedCut w F) = magnitude (P.signedCut w rest) := congrArg magnitude eq
       _ ≤ P.absCut w rest := P.signed_le_variation w rest
       _ ≤ P.absCut w (P.fullRows J) := ht
       _ = _ := P.full_rows_variation w hw J

/-- With nonnegative thermal weights and a uniform finite-subset budget, the full
directed net of signed joint cuts converges to zero, for every finite normalized profile. -/
theorem cut_tends_to_zero_of_thermal_bounded (P : Profile α) (w : ι → Rat)
    (hw : ∀ i, 0 ≤ w i) (hb : ThermalBounded w) : P.CutTendsToZero w := by
  intro ε hε
  have hhalf : 0 < ε/2 := (Rat.lt_div_iff (by decide : (0 : Rat) < 2)).mpr (by grind)
  obtain ⟨I,hi,htail⟩ := small_disjoint_thermal_tails w hb hhalf
  refine ⟨P.fullRows I, P.full_rows_nodup hi, ?_⟩
  intro F hf ha
  obtain ⟨J,hj,hout,hbound⟩ := P.signed_tail_rectangle w hw I hi F hf ha
  have hJ := htail J hj hout
  have hp := P.mass_bounds
  have hm := Rat.mul_le_mul_of_nonneg_left (show 1-P.mass ≤ 1 by grind) hp.1
  have hK : 2*P.mass*(1-P.mass) ≤ 2 := by grind
  have hcoeff := Rat.mul_le_mul_of_nonneg_right hK (total_nonneg J w hw)
  have htwo := (Rat.lt_div_iff (by decide : (0 : Rat) < 2)).mp hJ
  grind

end AdSThermalAudit.Joint.Profile

namespace AdSThermalAudit.Joint.Profile

/-- For a band carrying positive mass on both sides, convergence of the full signed
net to zero is equivalent to a uniform bound on all finite thermal sums. -/
theorem cut_tends_to_zero_iff_thermal (P : Profile α) (w : ι → Rat)
    (hw : ∀ i, 0 ≤ w i) (hp : 0 < P.mass) (h1 : P.mass < 1) :
    P.CutTendsToZero w ↔ ThermalBounded w := by
  obtain ⟨a, hout, hv⟩ := ((P.split_mass_iff_positive_labels).mp ⟨hp, h1⟩).2
  exact ⟨P.thermalBounded_of_cutTendsToZero w hw a hout (Rat.mul_pos hp hv),
    P.cut_tends_to_zero_of_thermal_bounded w hw⟩

end AdSThermalAudit.Joint.Profile

namespace AdSThermalAudit.Examples

open AdSThermalAudit.Joint

/-- A single area value with unit probability. The band either contains it or misses it. -/
def oneArea (inside : Bool) : Profile Unit where
  carrier := [()]
  nodup := by simp
  complete := by intro a; cases a; simp
  weight := fun _ => 1
  nonneg := by intro _; decide
  normalized := by simp [total, Rat.add_zero]
  band := fun _ => inside

private theorem unit_sum (xs : List α) : total xs (fun _ => 1) = (xs.length : Rat) := by
  induction xs with
  | nil => rfl
  | cons x xs ih => simp [total, ih, Rat.natCast_add]; grind

private theorem larger_natural (b : Rat) : ∃ k : Nat, b < (k : Rat) := by
  refine ⟨(b.floor + 1).toNat, ?_⟩
  have h := Rat.lt_floor_add_one b
  have hi : b.floor + 1 ≤ (((b.floor + 1).toNat : Nat) : Int) := by omega
  have := Rat.intCast_le_intCast.mpr hi
  rw [Rat.intCast_natCast] at this
  grind

private theorem total_zero (xs : List α) (f : α → Rat) (hf : ∀ x, f x = 0) :
    total xs f = 0 := by
  induction xs with
  | nil => rfl
  | cons x xs ih => simp [total, ih, hf, Rat.add_zero]

/-- The one-area test has identically vanishing signed and absolute cuts at either band
endpoint, despite unbounded finite sums of the unit thermal weight. -/
theorem singleton_area_invisible_unit_trace (inside : Bool) :
    (oneArea inside).mass = (if inside then 1 else 0) ∧
    (∀ F : List (Nat × Unit), (oneArea inside).signedCut (fun _ => 1) F = 0 ∧
      total F (fun x => magnitude ((oneArea inside).entry 1 x.2)) = 0) ∧
    (∀ B : Rat, ∃ J : List Nat, J.Nodup ∧ B < total J (fun _ => 1)) := by
  have hz (a : Unit) : (oneArea inside).entry 1 a = 0 := by
    cases inside <;> simp [oneArea, Profile.entry, Profile.mass, total] <;> grind
  refine ⟨by cases inside <;> simp [oneArea, Profile.mass, total, Rat.add_zero], ?_, ?_⟩
  · intro F
    exact ⟨total_zero _ _ (fun x => hz x.2), total_zero _ _ (by
      intro x; rw [hz]; decide)⟩
  · intro B
    obtain ⟨n, hn⟩ := larger_natural B
    exact ⟨List.range n, List.nodup_range, by simpa [unit_sum] using hn⟩

/-- Two distinct area labels, with probability p in the band (true), 1-p outside. -/
def twoAreas (p : Rat) (h0 : 0 < p) (h1 : p < 1) : Profile Bool where
  carrier := [true, false]
  nodup := by decide
  complete := by intro a; cases a <;> decide
  weight := fun a => if a then p else 1 - p
  nonneg := by intro a; cases a <;> simp <;> grind
  normalized := by simp [total]; grind
  band := id

private theorem two_entries (p : Rat) (h0 : 0 < p) (h1 : p < 1) :
    (twoAreas p h0 h1).entry 1 true = p*(1-p) ∧
    (twoAreas p h0 h1).entry 1 false = -(p*(1-p)) := by
  simp [twoAreas, Profile.entry, Profile.mass, total]
  grind

/-- Keep the first m in-band and first n out-of-band states of the same unit-weight
AdS basis. Complete rows correspond to m=n. -/
def twoColumnCut (m n : Nat) : List (Nat × Bool) :=
  (List.range m).map (fun i => (i, true)) ++ (List.range n).map (fun i => (i, false))

private theorem mem_two_columns (i m n : Nat) (a : Bool) :
    (i,a) ∈ twoColumnCut m n ↔ if a then i < m else i < n := by
  cases a <;> simp [twoColumnCut, List.mem_map, List.mem_range]

private theorem columns_nodup (m n : Nat) : (twoColumnCut m n).Nodup := by
  apply List.nodup_append.mpr
  refine ⟨List.nodup_range.map _ (by grind), List.nodup_range.map _ (by grind), ?_⟩
  intro x hx y hy
  obtain ⟨i, _, rfl⟩ := List.mem_map.mp hx
  obtain ⟨j, _, rfl⟩ := List.mem_map.mp hy
  simp

private theorem total_column (xs : List Nat) (a : Bool) (f : Nat × Bool → Rat) (v : Rat)
    (hf : ∀ i, f (i,a) = v) :
    total (xs.map (fun i => (i,a))) f = (xs.length : Rat)*v := by
  induction xs with
  | nil => simp [total]
  | cons x xs ih => simp [total, ih, hf, Rat.natCast_add]; grind

/-- Exact signed cut with arbitrary column lengths for the zero-Hamiltonian model. -/
theorem two_area_unit_weight_cut (p : Rat) (h0 : 0 < p) (h1 : p < 1) (m n : Nat) :
    (twoColumnCut m n).Nodup ∧
    (twoAreas p h0 h1).signedCut (fun _ => 1) (twoColumnCut m n) =
      ((m : Rat) - (n : Rat)) * (p*(1-p)) := by
  refine ⟨columns_nodup m n, ?_⟩
  have e := two_entries p h0 h1
  unfold Profile.signedCut twoColumnCut
  rw [total_append, total_column _ true _ _ (fun _ => e.1),
    total_column _ false _ _ (fun _ => e.2)]
  simp [List.length_range]
  grind

private theorem finite_rows_covered (F : List (Nat × Bool)) :
    ∃ n : Nat, ∀ x ∈ F, x.1 < n := by
  induction F with
  | nil => exact ⟨0, by simp⟩
  | cons x xs ih =>
    obtain ⟨n, hn⟩ := ih
    refine ⟨max (x.1+1) n, ?_⟩
    intro y hy
    rcases List.mem_cons.mp hy with rfl | ht
    · omega
    · have := hn y ht; omega

/-- From *any* finite initial cut one can reach a superset of complete rows (sum zero)
and then append k fresh out-of-band pairs, driving the signed sum below any rational target. -/
theorem zero_energy_arbitrarily_negative_extensions (p : Rat) (h0 : 0 < p) (h1 : p < 1)
    (F : List (Nat × Bool)) (target : Rat) :
    ∃ n k : Nat, F ⊆ twoColumnCut n n ∧ twoColumnCut n n ⊆ twoColumnCut n (n+k) ∧
      (twoAreas p h0 h1).signedCut (fun _ => 1) (twoColumnCut n n) = 0 ∧
      (twoAreas p h0 h1).signedCut (fun _ => 1) (twoColumnCut n (n+k)) =
        -(k : Rat)*(p*(1-p)) ∧ -(k : Rat)*(p*(1-p)) < target := by
  have hpos : 0 < p*(1-p) := Rat.mul_pos h0 (by grind)
  obtain ⟨n, hn⟩ := finite_rows_covered F
  obtain ⟨k, hk⟩ := larger_natural ((-target)/(p*(1-p)))
  have hk' := (Rat.div_lt_iff hpos).mp hk
  refine ⟨n, k, ?_, ?_, ?_, ?_, ?_⟩
  · intro x hx
    obtain ⟨i,a⟩ := x
    apply (mem_two_columns _ _ _ _).mpr
    cases a <;> exact hn _ hx
  · rintro ⟨i,a⟩ hx
    apply (mem_two_columns _ _ _ _).mpr
    have hi := (mem_two_columns _ _ _ _).mp hx
    cases a <;> simp_all <;> omega
  · rw [(two_area_unit_weight_cut p h0 h1 n n).2]; grind
  · rw [(two_area_unit_weight_cut p h0 h1 n (n+k)).2, Rat.natCast_add]; grind
  · grind

end AdSThermalAudit.Examples

namespace AdSThermalAudit.Thermal

/-- Finite diagonal trace on distinct labels. -/
def mass (w : ι → Rat) (F : List ι) : Rat := (F.map w).sum

/-- The first N levels of the unit-spaced ladder have weights q^j. -/
def ladder (q : Rat) (N : Nat) := mass (fun j => q ^ j) (List.range N)

private theorem ladder_step (q : Rat) (N : Nat) :
    ladder q (N+1) = ladder q N + q^N := by
  simp [ladder, mass, List.range_succ, List.sum_append, Rat.add_zero]

private theorem ladder_telescopes (q : Rat) (N : Nat) :
    ladder q N * (1-q) = 1-q^N := by
  induction N with
  | zero => simp [ladder, mass, Rat.sub_self]
  | succ n ih => rw [ladder_step, Rat.pow_succ]; grind

theorem ladder_closed_form {q : Rat} (h : q < 1) (N : Nat) :
    ladder q N = (1-q^N)/(1-q) := by
  rw [← ladder_telescopes, Rat.mul_div_cancel (by grind)]

theorem ladder_strict_growth {q : Rat} (h : 0 < q) {n m : Nat} (hnm : n < m) :
    ladder q n < ladder q m := by
  induction m with
  | zero => omega
  | succ m ih =>
    have hs : ladder q m < ladder q (m+1) := by
      rw [ladder_step]
      have hp := Rat.pow_pos (n := m) h
      grind
    by_cases heq : n = m
    · simpa [heq] using hs
    · have hprev := ih (by omega)
      grind

/-- The positive cylinder is uniformly bounded even on nonconsecutive level selections. -/
theorem ladder_any_cut_lt {q : Rat} (h0 : 0 < q) (h1 : q < 1) (F : List Nat)
    (hd : F.Nodup) : mass (fun j => q ^ j) F < 1 / (1-q) := by
  obtain ⟨N, hF⟩ : ∃ N : Nat, ∀ i ∈ F, i < N := by
    cases F with
    | nil => exact ⟨0, by simp⟩
    | cons j js =>
      have hn : j :: js ≠ [] := by simp
      exact ⟨(j :: js).max hn + 1, fun i hi => Nat.lt_succ_of_le (List.le_max_of_mem hi)⟩
  have hle := Joint.total_le_of_subset hd (G := List.range N)
    (fun {i} hi => List.mem_range.mpr (hF i hi))
    (fun j => q ^ j) (fun _ => Rat.le_of_lt (Rat.pow_pos h0))
  rw [Joint.total_eq_map_sum, Joint.total_eq_map_sum] at hle
  change mass (fun j => q ^ j) F ≤ ladder q N at hle
  have hstrict : ladder q N < 1 / (1-q) := by
    apply (Rat.lt_div_iff (by grind : 0 < 1-q)).mpr
    rw [ladder_telescopes]
    have hp := Rat.pow_pos (n := N) h0
    grind
  grind

theorem ladder_identity_count (N : Nat) : ladder 1 N = (N : Rat) := by
  induction N with
  | zero => rfl
  | succ n ih =>
    rw [ladder_step, ih, Rat.natCast_add]
    have hunit (k : Nat) : (1 : Rat)^k = 1 := by
      induction k with
      | zero => rfl
      | succ k ih => rw [Rat.pow_succ, ih, Rat.mul_one]
    rw [hunit]
    rfl

/-- A single infinite ladder has a uniform finite-cut thermal budget at q,
    while identity-weight prefixes exceed every rational bound. -/
theorem thermal_bounded_identity_unbounded {q : Rat} (h0 : 0 < q) (h1 : q < 1) :
    (∀ F : List Nat, F.Nodup → mass (fun j => q^j) F < 1/(1-q)) ∧
    (∀ B : Rat, ∃ N : Nat, B < ladder 1 N) := by
  refine ⟨ladder_any_cut_lt h0 h1, ?_⟩
  intro B
  let N := (B.floor + 1).toNat
  refine ⟨N, ?_⟩
  rw [ladder_identity_count]
  have hlt := Rat.lt_floor_add_one B
  have hi : B.floor + 1 ≤ (N : Int) := by dsimp [N]; omega
  have h := Rat.intCast_le_intCast.mpr hi
  rw [Rat.intCast_natCast, Rat.intCast_add] at h
  grind

/-- Uniform thermal mass plus a positive per-state floor bounds a list of
    distinct states in a bounded-energy window by the integer part of Z/c. -/
theorem energy_band_card_le {ι : Type} (E w : ι → Rat) (upper c Z : Rat)
    (hc : 0 < c) (hfloor : ∀ i, E i ≤ upper → c ≤ w i)
    (htrace : ∀ F : List ι, F.Nodup → mass w F ≤ Z)
    (F : List ι) (hd : F.Nodup) (hband : ∀ i ∈ F, E i ≤ upper) :
    F.length ≤ (Z/c).floor.toNat := by
  have lower (G : List ι) (hg : ∀ i ∈ G, E i ≤ upper) :
      (G.length : Rat) * c ≤ mass w G := by
    induction G with
    | nil => simp [mass]
    | cons i is ih =>
      have he := hfloor i (hg i (by simp))
      have ht := ih (fun j hj => hg j (by simp [hj]))
      change ((is.length+1 : Nat) : Rat) * c ≤ w i + mass w is
      rw [Rat.natCast_add]
      grind
  have hbound := Rat.le_trans (lower F hband) (htrace F hd)
  have hr : (F.length : Rat) ≤ Z/c := Rat.le_of_mul_le_mul_right (c := c) (by
    rw [Rat.div_mul_cancel (Rat.ne_of_gt hc)]
    exact hbound) hc
  have hi : (F.length : Int) ≤ (Z/c).floor := Rat.le_floor_iff.mpr (by
    simpa only [Rat.intCast_natCast] using hr)
  omega

/-- In classical logic the uniform bound gives a single exhaustive list of
    the band, even if the ambient labels have no prior enumeration. -/
theorem energy_band_has_finite_listing {ι : Type} (E w : ι → Rat) (upper c Z : Rat)
    (hc : 0 < c) (hfloor : ∀ i, E i ≤ upper → c ≤ w i)
    (htrace : ∀ F : List ι, F.Nodup → mass w F ≤ Z) :
    ∃ F : List ι, F.Nodup ∧ F.length ≤ (Z/c).floor.toNat ∧
      ∀ i, i ∈ F ↔ E i ≤ upper := by
  classical
  apply Classical.byContradiction
  intro missing
  have extend (F : List ι) (hd : F.Nodup) (hf : ∀ i ∈ F, E i ≤ upper) :
      ∃ i, E i ≤ upper ∧ i ∉ F := by
    apply Classical.byContradiction
    intro h
    apply missing
    refine ⟨F, hd, energy_band_card_le E w upper c Z hc hfloor htrace F hd hf, ?_⟩
    intro i
    exact ⟨hf i, fun hi => Classical.byContradiction fun hmem => h ⟨i, hi, hmem⟩⟩
  have build (n : Nat) :
      ∃ F : List ι, F.length = n ∧ F.Nodup ∧ ∀ i ∈ F, E i ≤ upper := by
    induction n with
    | zero => exact ⟨[], rfl, List.nodup_nil, by simp⟩
    | succ n ih =>
      obtain ⟨F, hl, hd, hband⟩ := ih
      obtain ⟨i, hi, hnew⟩ := extend F hd hband
      exact ⟨i :: F, by simp [hl], List.nodup_cons.mpr ⟨hnew, hd⟩,
        fun j hj => (List.mem_cons.mp hj).elim (fun h => h ▸ hi) (hband j)⟩
  obtain ⟨F, hl, hd, hband⟩ := build ((Z/c).floor.toNat+1)
  have h := energy_band_card_le E w upper c Z hc hfloor htrace F hd hband
  omega

/-- An infinite sequence of distinct band labels contradicts the thermal budget. -/
theorem no_injective_band_sequence {ι : Type} (E w : ι → Rat) (upper c Z : Rat)
    (hc : 0 < c) (hfloor : ∀ i, E i ≤ upper → c ≤ w i)
    (htrace : ∀ F : List ι, F.Nodup → mass w F ≤ Z)
    (f : Nat → ι) (hf : ∀ n, E (f n) ≤ upper) :
    ¬ (∀ i j, f i = f j → i = j) := by
  intro hinj
  let N := (Z/c).floor.toNat + 1
  let F := (List.range N).map f
  have hd : F.Nodup := List.pairwise_map.mpr
    ((List.nodup_range (n := N)).imp (fun {a b} h => fun hab => h (hinj a b hab)))
  have hg : ∀ i ∈ F, E i ≤ upper := by
    intro i hi
    obtain ⟨n, _, rfl⟩ := List.mem_map.mp hi
    exact hf n
  have h := energy_band_card_le E w upper c Z hc hfloor htrace F hd hg
  simp [F, N] at h
  omega

end AdSThermalAudit.Thermal

namespace AdSThermalAudit.Thermal

/-- Compose the joint-cut implication with the cardinality estimate using the
same weights. The energy condition supplies a positive floor only on the band. -/
theorem finite_band_of_joint_cut_limit (P : Joint.Profile α) (E w : ι → Rat)
    (hw : ∀ i, 0 ≤ w i) (hp : 0 < P.mass) (h1 : P.mass < 1)
    (hlim : P.CutTendsToZero w) (upper c : Rat)
    (hc : 0 < c) (hfloor : ∀ i, E i ≤ upper → c ≤ w i) :
    ∃ Z : Rat, (∀ F : List ι, F.Nodup → mass w F ≤ Z) ∧
      ∃ band : List ι, band.Nodup ∧ band.length ≤ (Z/c).floor.toNat ∧
        ∀ i, i ∈ band ↔ E i ≤ upper := by
  obtain ⟨Z, hZ⟩ := (P.cut_tends_to_zero_iff_thermal w hw hp h1).mp hlim
  have htrace (F : List ι) (hd : F.Nodup) : mass w F ≤ Z := by
    simpa only [mass, Joint.total_eq_map_sum] using hZ F hd
  exact ⟨Z, htrace, energy_band_has_finite_listing E w upper c Z hc hfloor htrace⟩

end AdSThermalAudit.Thermal
