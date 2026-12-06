import Init

/-! Rational squeeze parameters for the two strict thermal inequalities of Audit 02,
Step B. The parameters are s = exp(2r), uⱼ = tanh(wⱼ/2), t = tanh(ρ).
The arguments use only ordered-field arithmetic on their rational representatives. -/

namespace MehlerHardy

/-- Width corresponding to the rational squeeze parameter `t`. -/
def cayleyWidth (t : Rat) : Rat := (1 + t) / (1 - t)

/-- Relative hyperbolic tangent when the two positive widths are `a` and `b`. -/
def squeezeTilt (a b : Rat) : Rat := (a - b) / (a + b)

/-- `|tanh(relative squeeze)| < exp(-w)` with `u = tanh(w/2)`. -/
def thermalFits (u a b : Rat) : Prop :=
  max (squeezeTilt a b) (-(squeezeTilt a b)) < (1-u)/(1+u)

/-- The first and the second oscillator's width intervals, respectively. -/
def widthBands (s u₁ u₂ x : Rat) : Prop :=
  (s*u₁ < x ∧ x < s/u₁) ∧ (u₂/s < x ∧ x < 1/(s*u₂))

private theorem ratLtTrans {a b c : Rat} (hab : a < b) (hbc : b < c) : a < c := by grind

private theorem fraction_lt_cross {a b c d : Rat} (hb : 0 < b) (hd : 0 < d) :
    a/b < c/d ↔ a*d < c*b := by
  rw [Rat.lt_div_iff hd, ← Rat.mul_lt_mul_right (a := a / b * d) (b := c) hb]
  have h := Rat.div_mul_cancel (a := a) (Rat.ne_of_gt hb)
  rw [show a/b*d*b = (a/b*b)*d by grind, h]

/-- Removing the absolute value and clearing the positive denominators gives two
linear bounds in the two widths. -/
theorem thermalFits_iff {a b u : Rat} (ha : 0 < a) (hb : 0 < b) (hu : 0 < u) :
    thermalFits u a b ↔ a*u < b ∧ b*u < a := by
  unfold thermalFits squeezeTilt
  have hs : 0 < a+b := by grind
  have ht : 0 < 1+u := by grind
  have hneg : -((a-b)/(a+b)) = (b-a)/(a+b) := by simp only [Rat.div_def]; grind
  rw [hneg]
  have hm (i j k : Rat) : max i j < k ↔ i < k ∧ j < k := by grind
  rw [hm, fraction_lt_cross hs ht, fraction_lt_cross hs ht]
  grind

/-- Substitution into the two thermal inequalities yields the two explicit open
intervals, with no existential parameter elimination yet. -/
theorem thermalFits_pair_iff_widthBands {s u₁ u₂ x : Rat} (hs : 0 < s)
    (h₁ : 0 < u₁) (h₂ : 0 < u₂) (hx : 0 < x) :
    (thermalFits u₁ s x ∧ thermalFits u₂ (s*x) 1) ↔ widthBands s u₁ u₂ x := by
  rw [thermalFits_iff hs hx h₁, thermalFits_iff (Rat.mul_pos hs hx) (by decide) h₂]
  unfold widthBands
  rw [Rat.lt_div_iff h₁, Rat.div_lt_iff hs, Rat.lt_div_iff (Rat.mul_pos hs h₂)]
  grind

/-- The inverse width change maps every positive rational width back to a
rational `t` strictly between −1 and 1. -/
theorem cayleyWidth_inverse {x : Rat} (hx : 0 < x) :
    -1 < squeezeTilt x 1 ∧ squeezeTilt x 1 < 1 ∧ cayleyWidth (squeezeTilt x 1) = x := by
  let t := squeezeTilt x 1
  have hp : 0 < x+1 := by grind
  have hlow : -1 < t := (Rat.lt_div_iff hp).mpr (by grind)
  have hhi : t < 1 := (Rat.div_lt_iff hp).mpr (by grind)
  have he : t*(x+1) = x-1 := Rat.div_mul_cancel (Rat.ne_of_gt hp)
  have hn : 1-t ≠ 0 := by grind
  refine ⟨hlow, hhi, ?_⟩
  change (1+t)/(1-t) = x
  rw [show 1+t = x*(1-t) by grind, Rat.mul_div_cancel hn]

private theorem side_bounds {s u₁ u₂ : Rat} (hs : 1 ≤ s)
    (h₁ : 0 < u₁) (h₁Upper : u₁ < 1) (h₂ : 0 < u₂) (h₂Upper : u₂ < 1) :
    s*u₁ < s/u₁ ∧ u₂/s < s/u₁ ∧ u₂/s < 1/(s*u₂) := by
  have hs' : 0 < s := by grind
  have hleft : s*u₁ < s := by have := Rat.mul_lt_mul_of_pos_left h₁Upper hs'; grind
  have hright : s < s/u₁ := (Rat.lt_div_iff h₁).mpr hleft
  have hsmall : u₂/s < 1 := (Rat.div_lt_iff hs').mpr (by grind)
  have hsquare := Rat.mul_lt_mul_of_pos_right h₂Upper h₂
  have hcancel := Rat.div_mul_cancel (a := u₂) (Rat.ne_of_gt hs')
  refine ⟨ratLtTrans hleft hright, by grind, (Rat.lt_div_iff (Rat.mul_pos hs' h₂)).mpr ?_⟩
  rw [show u₂/s*(s*u₂) = (u₂/s*s)*u₂ by grind, hcancel]
  grind

/-- Four strict pairwise endpoint comparisons suffice: the midpoint between the
larger lower endpoint and the smaller upper endpoint belongs to both intervals. -/
private theorem midpoint_between {a b c d : Rat}
    (hac : a<c) (had : a<d) (hbc : b<c) (hbd : b<d) :
    let x := (max a b + min c d)/2
    (a<x ∧ x<c) ∧ (b<x ∧ x<d) := by
  dsimp only
  have hp : (0 : Rat) < 2 := by decide
  rw [Rat.lt_div_iff hp, Rat.div_lt_iff hp, Rat.lt_div_iff hp, Rat.div_lt_iff hp]
  grind

/-- Exact overlap criterion for a positive width. The constructive direction
chooses the midpoint of the intersection endpoints. -/
theorem exists_widthBands_iff {s u₁ u₂ : Rat} (hs : 1 ≤ s)
    (h₁ : 0 < u₁) (h₁Upper : u₁ < 1) (h₂ : 0 < u₂) (h₂Upper : u₂ < 1) :
    (∃ x, widthBands s u₁ u₂ x) ↔ s*s*u₁*u₂ < 1 := by
  have hs' : 0 < s := by grind
  have hpos := Rat.mul_pos hs' h₂
  have hcross : s*u₁ < 1/(s*u₂) ↔ s*s*u₁*u₂ < 1 := by rw [Rat.lt_div_iff hpos]; grind
  constructor
  · rintro ⟨x, h⟩
    exact hcross.mp (ratLtTrans h.1.1 h.2.2)
  · intro h
    obtain ⟨hac, hbc, hbd⟩ := side_bounds hs h₁ h₁Upper h₂ h₂Upper
    exact ⟨_, midpoint_between hac (hcross.mpr h) hbc hbd⟩

/-- Eliminating the physical squeeze coordinate `t`: the existence of a common
strict thermal window is equivalent to the product threshold. -/
theorem exists_thermal_squeeze_iff {s u₁ u₂ : Rat} (hs : 1 ≤ s)
    (h₁ : 0 < u₁) (h₁Upper : u₁ < 1) (h₂ : 0 < u₂) (h₂Upper : u₂ < 1) :
    (∃ t : Rat, -1<t ∧ t<1 ∧ thermalFits u₁ s (cayleyWidth t) ∧
      thermalFits u₂ (s*cayleyWidth t) 1) ↔ s*s*u₁*u₂ < 1 := by
  rw [← exists_widthBands_iff hs h₁ h₁Upper h₂ h₂Upper]
  have hs' : 0 < s := by grind
  constructor
  · rintro ⟨t, ht, ht', hfit⟩
    have hx : 0 < cayleyWidth t := (Rat.lt_div_iff (by grind : 0 < 1-t)).mpr (by grind)
    exact ⟨_, (thermalFits_pair_iff_widthBands hs' h₁ h₂ hx).mp hfit⟩
  · rintro ⟨x, h⟩
    have hx := ratLtTrans (Rat.mul_pos hs' h₁) h.1.1
    obtain ⟨hl, hu, he⟩ := cayleyWidth_inverse hx
    refine ⟨squeezeTilt x 1, hl, hu, ?_⟩
    rw [he]
    exact (thermalFits_pair_iff_widthBands hs' h₁ h₂ hx).mpr h

/-- A real-order calculation specialized to rationals, including signed gains. -/
theorem gain_sq_lt_one_iff {g : Rat} : g^2 < 1 ↔ -1 < g ∧ g < 1 := by
  have hsq : g^2 = g*g := by grind
  have bound (y : Rat) (hy : 1 ≤ y) : 1 ≤ y*y := by
    have h := Rat.mul_le_mul_of_nonneg_left hy (by grind : 0 ≤ y)
    grind
  constructor
  · intro h
    by_cases hl : -1 < g
    · by_cases hr : g < 1
      · exact ⟨hl, hr⟩
      · have := bound g (by grind); grind
    · have := bound (-g) (by grind); grind
  · rintro ⟨hl, hr⟩
    have := Rat.mul_pos (by grind : 0 < 1-g) (by grind : 0 < 1+g)
    grind

/-- The same absolute-value window in the squared-gain form used by the
central-binomial sum. No assumption on the sign of the relative tilt is needed. -/
theorem thermalFits_iff_gain_sq_lt_one {u a b : Rat} (hu : 0 < u) (hu' : u < 1) :
    thermalFits u a b ↔ ((1+u)/(1-u)*squeezeTilt a b)^2 < 1 := by
  let k := (1+u)/(1-u)
  let cap := (1-u)/(1+u)
  have hm : 0 < 1-u := by grind
  have hp : 0 < 1+u := by grind
  have hk : 0 < k := (Rat.lt_div_iff hm).mpr (by grind)
  have hc : k*cap = 1 := by
    calc
      k*cap = ((1+u)*(1+u)⁻¹)*((1-u)*(1-u)⁻¹) := by dsimp only [k, cap, Rat.div_def]; grind
      _ = 1 := by rw [Rat.mul_inv_cancel _ (Rat.ne_of_gt hp), Rat.mul_inv_cancel _ (Rat.ne_of_gt hm)]; grind
  have cmp (y : Rat) : y < cap ↔ k*y < 1 := by
    rw [← hc, Rat.mul_lt_mul_left hk]
  rw [gain_sq_lt_one_iff]
  change max (squeezeTilt a b) (-squeezeTilt a b) < cap ↔ -1 < k*squeezeTilt a b ∧ k*squeezeTilt a b < 1
  have habs (y : Rat) : max y (-y) < cap ↔ y < cap ∧ -y < cap := by grind
  rw [habs, cmp, cmp]
  grind

/-- Equal oscillator energies: the squared product threshold is equivalent to
`exp(w) tanh(r) < 1` in rational width variables. -/
theorem symmetric_product_iff_gain_below_one {s u : Rat} (hs : 1 ≤ s)
    (hu : 0 < u) (hu' : u < 1) :
    s*s*u*u < 1 ↔ (1+u)/(1-u)*squeezeTilt s 1 < 1 := by
  have hs' : 0 < s := by grind
  have hsu := Rat.mul_pos hs' hu
  have hsquare : (s*u)^2 = s*s*u*u := by grind
  have hfit := thermalFits_iff (a := s) (b := 1) hs' (by decide) hu
  have hgain := thermalFits_iff_gain_sq_lt_one (a := s) (b := 1) hu hu'
  have hk : 0 < (1+u)/(1-u) := (Rat.lt_div_iff (by grind : 0 < 1-u)).mpr (by grind)
  have ht : 0 ≤ squeezeTilt s 1 := by
    by_cases he : s = 1
    · subst s; unfold squeezeTilt; rw [Rat.div_def]; grind
    · have hp : 0 < squeezeTilt s 1 := (Rat.lt_div_iff (by grind : 0 < s+1)).mpr (by grind)
      grind
  have hn := Rat.mul_le_mul_of_nonneg_left ht (Rat.le_of_lt hk)
  rw [gain_sq_lt_one_iff] at hgain
  rw [← hsquare, gain_sq_lt_one_iff]
  grind

/-- At the critical product, the two crossing endpoints coincide. The only width
in both closed bands is their shared endpoint; no strict width can qualify. -/
theorem critical_closed_widthBands_iff {s u₁ u₂ x : Rat} (hs : 1 ≤ s)
    (h₁ : 0 < u₁) (h₁Upper : u₁ < 1) (h₂ : 0 < u₂) (h₂Upper : u₂ < 1)
    (hc : s*s*u₁*u₂ = 1) :
    ((s*u₁ ≤ x ∧ x ≤ s/u₁) ∧ (u₂/s ≤ x ∧ x ≤ 1/(s*u₂))) ↔ x = s*u₁ := by
  have hpos := Rat.mul_pos (by grind : 0 < s) h₂
  have he : s*u₁ = 1/(s*u₂) := by
    have hm : s*u₁*(s*u₂) = 1 := by grind
    calc
      s*u₁ = (s*u₁*(s*u₂))/(s*u₂) := (Rat.mul_div_cancel (Rat.ne_of_gt hpos)).symm
      _ = 1/(s*u₂) := by rw [hm]
  obtain ⟨hlo, _, hhi⟩ := side_bounds hs h₁ h₁Upper h₂ h₂Upper
  grind

/-- The critical equality in the symmetric case, with the positive denominators
retained: `s*u = 1` exactly when `exp(w) tanh(r) = 1`. -/
theorem symmetric_product_eq_one_iff_gain_eq_one {s u : Rat} (hs : 1 ≤ s)
    (_hu : 0 < u) (hu' : u < 1) :
    s*u = 1 ↔ (1+u)/(1-u)*squeezeTilt s 1 = 1 := by
  let k := (1+u)/(1-u)
  let t := squeezeTilt s 1
  have hu₀ : 1-u ≠ 0 := by grind
  have hs₀ : s+1 ≠ 0 := by grind
  have hk : k*(1-u) = 1+u := Rat.div_mul_cancel hu₀
  have ht : t*(s+1) = s-1 := Rat.div_mul_cancel hs₀
  have hscale : (k*t)*((1-u)*(s+1)) = (1+u)*(s-1) := by
    calc
      _ = (k*(1-u))*(t*(s+1)) := by grind
      _ = _ := by rw [hk, ht]
  have hpos := Rat.mul_pos (by grind : 0 < 1-u) (by grind : 0 < s+1)
  change s*u = 1 ↔ k*t = 1
  constructor
  · intro h
    have he : (k*t)*((1-u)*(s+1)) = (1-u)*(s+1) := by grind
    calc
      k*t = k*t*((1-u)*(s+1))/((1-u)*(s+1)) := (Rat.mul_div_cancel (Rat.ne_of_gt hpos)).symm
      _ = 1 := by rw [he]; simp [Rat.div_def, Rat.mul_inv_cancel _ (Rat.ne_of_gt hpos)]
  · intro h
    rw [h] at hscale
    grind

end MehlerHardy
