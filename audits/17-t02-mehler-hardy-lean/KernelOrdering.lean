import Init

/-!
Exact scalar identities underlying the weighted Mehler kernel and the ordered
one-mode quadratic symbols. All variables have rational values. Hyperbolic
identities, Gaussian integration, and operator interpretations enter only when
these identities are applied to the corresponding analytic model.
-/

namespace MehlerHardy

/-- In the parameter T = exp t > 1 the hyperbolic relation and the signs
needed for the kernel identity are exact rational identities. -/
theorem mehler_exponential_coordinates (T : Rat) (ht : 1 < T) :
    let C := (T + 1/T)/2
    let S := (T - 1/T)/2
    0 < C ∧ 0 < S ∧ C*C - S*S = 1 := by
  dsimp only
  have ht₀ : 0 < T := by grind
  have invpos : 0 < 1/T := (Rat.lt_div_iff ht₀).mpr (by grind)
  have invlt : 1/T < 1 := (Rat.div_lt_iff ht₀).mpr (by grind)
  have inv := Rat.div_mul_cancel (a := (1 : Rat)) (Rat.ne_of_gt ht₀)
  have hc := Rat.div_mul_cancel (a := T+1/T) (by decide : (2 : Rat) ≠ 0)
  have hs := Rat.div_mul_cancel (a := T-1/T) (by decide : (2 : Rat) ≠ 0)
  grind

/-- With C = cosh t and S = sinh t, complete the square in the Mehler exponent. -/
theorem mehler_complete_square (C S x y : Rat) (hc : 0 < C) (hs : 0 < S)
    (hyp : C*C - S*S = 1) :
    ((x*x + y*y)*C - 2*x*y)/(2*S) =
      C/(2*S)*(y-x/C)*(y-x/C) + S/(2*C)*x*x := by
  have a := Rat.div_mul_cancel (a := x) (Rat.ne_of_gt hc)
  have b := Rat.div_mul_cancel (a := (x*x + y*y)*C - 2*x*y)
    (show 2*S ≠ 0 by grind)
  have d := Rat.div_mul_cancel (a := C) (show 2*S ≠ 0 by grind)
  have e := Rat.div_mul_cancel (a := S) (show 2*C ≠ 0 by grind)
  grind

/-- The row variance is S/C and the column variance is S*C. The kernel has
common amplitude 1/√(2πS), so Gaussian integration gives squared masses
equal to the corresponding variance divided by S. -/
theorem mehler_schur_variance_factors (C S x y : Rat) (hc : 0 < C) (hs : 0 < S) :
    C/(2*S)*(y-x/C)*(y-x/C) = (x-C*y)*(x-C*y)/(2*(S*C)) ∧
    (S/C)/S = 1/C ∧ (S*C)/S = C ∧ ((S/C)/S)*((S*C)/S) = 1 := by
  have h0 := Rat.ne_of_gt hc
  have s0 := Rat.ne_of_gt hs
  have cs : 2*(S*C) ≠ 0 := Rat.ne_of_gt (Rat.mul_pos (by decide) (Rat.mul_pos hs hc))
  have a := Rat.div_mul_cancel (a := x) h0
  have b := Rat.div_mul_cancel (a := C) (show 2*S ≠ 0 by grind)
  have d := Rat.div_mul_cancel (a := (x-C*y)*(x-C*y)) cs
  have e := Rat.div_mul_cancel (a := S) h0
  have f := Rat.div_mul_cancel (a := S/C) s0
  have g := Rat.div_mul_cancel (a := S*C) s0
  have h := Rat.div_mul_cancel (a := (1 : Rat)) h0
  constructor
  · grind
  · grind

/-- If positive row and column masses have the normalized Gaussian squares,
the Schur product bound is exactly one. -/
theorem mehler_positive_masses_product (C row col : Rat) (hc : 0 < C)
    (hr : 0 < row) (hl : 0 < col) (hr2 : row*row = 1/C) (hl2 : col*col = C) :
    row * col = 1 := by
  have hu := Rat.div_mul_cancel (a := (1 : Rat)) (Rat.ne_of_gt hc)
  have hp := Rat.mul_pos hr hl
  have sq : (row*col - 1)*(row*col + 1) = 0 := by grind
  rcases Rat.mul_eq_zero.mp sq with h | h <;> grind

/-- The difference of the two squeezed energy symbols, multiplied by 2s. -/
def scaledEnergyDifference (s w₁ w₂ q p : Rat) : Rat :=
  (w₂-w₁*s*s)*q*q + (w₂*s*s-w₁)*p*p

theorem scaledEnergyDifference_eq (s w₁ w₂ q p : Rat) (hs : 0 < s) :
    scaledEnergyDifference s w₁ w₂ q p =
    (2*s)*((w₂/2)*(q*q/s + s*p*p) - (w₁/2)*(s*q*q + p*p/s)) := by
  have a := Rat.div_mul_cancel (a := q*q) (Rat.ne_of_gt hs)
  have b := Rat.div_mul_cancel (a := p*p) (Rat.ne_of_gt hs)
  have c := Rat.div_mul_cancel (a := w₁) (by decide : (2 : Rat) ≠ 0)
  have d := Rat.div_mul_cancel (a := w₂) (by decide : (2 : Rat) ≠ 0)
  unfold scaledEnergyDifference
  grind

private theorem square_nonnegative (t : Rat) : 0 ≤ t*t := by
  by_cases h : 0 ≤ t
  · exact Rat.mul_nonneg h h
  · have := Rat.mul_nonneg (show 0 ≤ -t by grind) (show 0 ≤ -t by grind)
    grind

private theorem square_positive (t : Rat) (h : t ≠ 0) : 0 < t*t := by
  by_cases hp : 0 < t
  · exact Rat.mul_pos hp hp
  · have hn : 0 < -t := by grind
    have := Rat.mul_pos hn hn
    grind

/-- For s >= 1, strict ordering of the classical quadratic symbols in every
nonzero direction is equivalent to the first diagonal gap being positive. -/
theorem scaledEnergyDifference_positive_iff (s w₁ w₂ : Rat) (hs : 1 ≤ s) (hw : 0 < w₁) :
    (∀ q p : Rat, (q ≠ 0 ∨ p ≠ 0) → 0 < scaledEnergyDifference s w₁ w₂ q p) ↔
    w₁*s*s < w₂ := by
  constructor
  · intro h
    have axis := h 1 0 (Or.inl (by decide))
    unfold scaledEnergyDifference at axis
    grind
  · intro h q p hn
    have hs2 : 1 ≤ s*s := by
      have := Rat.mul_le_mul_of_nonneg_left hs (show 0 ≤ s by grind)
      grind
    have aux := Rat.mul_le_mul_of_nonneg_left hs2 (Rat.le_of_lt hw)
    have wpos : 0 < w₂ := by grind
    have aux' := Rat.mul_le_mul_of_nonneg_left hs2 (Rat.le_of_lt wpos)
    have qgap : 0 < w₂ - w₁*s*s := by grind
    have pgap : 0 < w₂*s*s - w₁ := by grind
    have qa := Rat.mul_nonneg (Rat.le_of_lt qgap) (square_nonnegative q)
    have pa := Rat.mul_nonneg (Rat.le_of_lt pgap) (square_nonnegative p)
    unfold scaledEnergyDifference
    rcases hn with hn | hn
    · have := Rat.mul_pos qgap (square_positive q hn)
      grind
    · have := Rat.mul_pos pgap (square_positive p hn)
      grind

/-- Exponential-coordinate encoding of tanh(log E/2). -/
def halfLogRatio (E : Rat) : Rat := (E-1)/(E+1)

/-- Exponential-coordinate encoding of tanh(r - rho) for positive s = exp(2r),
x = exp(2rho). -/
def relativeSqueeze (s x : Rat) : Rat := (s-x)/(s+x)

/-- The opposite squeeze encodes tanh(r + rho). -/
def oppositeSqueeze (s x : Rat) : Rat := (s*x-1)/(s*x+1)

/-- Rational parameters for the ordered asymmetric critical example. The
exponential-data inequality (9/5)^4 < 15 translates to 4w₁ < w₂ by strict
monotonicity of the real logarithm. -/
theorem ordered_critical_example :
    (9/5 : Rat)^4 < 15 ∧
    (2 : Rat)^2 * halfLogRatio (9/5) * halfLogRatio 15 = 1 ∧
    2 * halfLogRatio (9/5) = 4/7 ∧ halfLogRatio (4/7) = -3/11 ∧
    (9/5) * relativeSqueeze 2 (4/7) = 1 ∧ 15 * oppositeSqueeze 2 (4/7) = 1 ∧
    15 * oppositeSqueeze 2 1 = 5 := by
  grind [halfLogRatio, relativeSqueeze, oppositeSqueeze, Rat.pow_succ]

/-- Increasing the second exponential frequency to 16 gives a strictly
supercritical product (120/119) while preserving strict exponential order. -/
theorem ordered_supercritical_example :
    (9/5 : Rat)^4 < 16 ∧
    (2 : Rat)^2 * halfLogRatio (9/5) * halfLogRatio 16 = 120/119 ∧
    (1 : Rat) < 120/119 := by
  grind [halfLogRatio, relativeSqueeze, oppositeSqueeze, Rat.pow_succ]

/-- The unswapped squeezed quadratic energy. The opposite squeeze is obtained
by interchanging q and p. -/
def squeezedEnergy (s w q p : Rat) : Rat := (w/2)*(s*q*q+p*p/s)

/-- For a frequency ratio larger than s², both the first original energy and
the difference to the oppositely squeezed second energy are strictly positive
on nonzero rational phase-space points. -/
theorem positive_ordered_squeezed_energies (s w₁ w₂ q p : Rat) (hs : 1 ≤ s)
    (hw : 0 < w₁) (hgap : w₁*s*s < w₂) (hne : q ≠ 0 ∨ p ≠ 0) :
    0 < squeezedEnergy s w₁ q p ∧ squeezedEnergy s w₁ q p < squeezedEnergy s w₂ p q := by
  have hs₀ : 0 < s := by grind
  have hd := (scaledEnergyDifference_positive_iff s w₁ w₂ hs hw).mpr hgap q p hne
  rw [scaledEnergyDifference_eq s w₁ w₂ q p hs₀] at hd
  have factor : 0 < w₁/2 := (Rat.lt_div_iff (by decide)).mpr (by grind)
  have qa := Rat.mul_nonneg (Rat.le_of_lt hs₀) (square_nonnegative q)
  have pa := Rat.div_mul_cancel (a := p*p) (Rat.ne_of_gt hs₀)
  have ps : 0 ≤ p*p/s := by
    by_cases bad : p*p/s < 0
    · have := (Rat.div_lt_iff hs₀).mp bad
      have := square_nonnegative p
      grind
    · grind
  unfold squeezedEnergy
  constructor
  · apply Rat.mul_pos factor
    rcases hne with h | h
    · have := Rat.mul_pos hs₀ (square_positive q h)
      grind
    · have := (Rat.lt_div_iff hs₀).mpr (show 0*s < p*p by
        have := square_positive p h
        grind)
      grind
  · have pos : 0 < (w₂/2)*(q*q/s+s*p*p) - (w₁/2)*(s*q*q+p*p/s) :=
      Rat.lt_of_mul_lt_mul_left (by simpa only [Rat.mul_zero] using hd)
        (show 0 ≤ 2*s by grind)
    grind

/-- At the critical product, the width x = s tanh(w₁/2) cancels the
exponential growth for both relative squeezes simultaneously. -/
theorem critical_width_unit_gains {s E₁ E₂ : Rat} (hs : 0 < s) (ha : 1 < E₁)
    (hb : 1 < E₂) (critical : s*s*halfLogRatio E₁*halfLogRatio E₂ = 1) :
    let x := s*halfLogRatio E₁
    E₁ * relativeSqueeze s x = 1 ∧ E₂ * oppositeSqueeze s x = 1 := by
  dsimp only
  have da : 0 < E₁+1 := by grind
  have db : 0 < E₂+1 := by grind
  have ua : 0 < halfLogRatio E₁ :=
    (Rat.lt_div_iff da).mpr (by grind)
  have xpos := Rat.mul_pos hs ua
  have spos := Rat.mul_pos hs xpos
  have ua_id := Rat.div_mul_cancel (a := E₁-1) (Rat.ne_of_gt da)
  have ub_id := Rat.div_mul_cancel (a := E₂-1) (Rat.ne_of_gt db)
  change halfLogRatio E₁ * (E₁+1) = E₁-1 at ua_id
  change halfLogRatio E₂ * (E₂+1) = E₂-1 at ub_id
  have d₁ := Rat.div_mul_cancel (a := s-s*halfLogRatio E₁)
    (show s+s*halfLogRatio E₁ ≠ 0 by grind)
  have d₂ := Rat.div_mul_cancel (a := s*(s*halfLogRatio E₁)-1)
    (show s*(s*halfLogRatio E₁)+1 ≠ 0 by grind)
  unfold relativeSqueeze oppositeSqueeze
  grind

private theorem powers_cancel {a b : Rat} (h : a*b = 1) (k : Nat) : a^k*b^k = 1 := by
  induction k with
  | zero => simp only [Rat.pow_zero, Rat.mul_one]
  | succ k ih =>
    rw [Rat.pow_succ, Rat.pow_succ]
    grind

/-- For every even spectral index 2n, each of the two energy exponentials
cancels its squeezed probability factor on the critical curve. -/
theorem critical_even_spectral_cancellation {s E₁ E₂ : Rat} (hs : 0 < s) (ha : 1 < E₁)
    (hb : 1 < E₂) (critical : s*s*halfLogRatio E₁*halfLogRatio E₂ = 1) (n : Nat) :
    let x := s*halfLogRatio E₁
    E₁^(2*n)*(relativeSqueeze s x)^(2*n) = 1 ∧
    E₂^(2*n)*(oppositeSqueeze s x)^(2*n) = 1 := by
  obtain ⟨a, b⟩ := critical_width_unit_gains hs ha hb critical
  exact ⟨powers_cancel a _, powers_cancel b _⟩

/-- The first m terms strictly after N, with their original geometric powers. -/
def spectralTail (b : Nat → Rat) (q : Rat) (N : Nat) : Nat → Rat
  | 0 => 0
  | m+1 => spectralTail b q N m + b (N+1+m)*q^(N+1+m)

/-- A decreasing nonnegative envelope and a geometric spectral factor give a
tail bound uniform in the terminal cutoff m; cap*q^(N+1) is bounded by K. -/
theorem capped_spectral_tail_bound {b : Nat → Rat} {q cap K : Rat}
    (hq : 0 ≤ q) (hq' : q < 1) (hcap : 0 ≤ cap)
    (hn : ∀ k, 0 ≤ b k) (hdec : ∀ i j, i ≤ j → b j ≤ b i)
    (N : Nat) (hK : cap*q^(N+1) ≤ K) (m : Nat) :
    cap * spectralTail b q N m ≤ K*b (N+1)/(1-q) := by
  have pos : 0 < 1-q := by grind
  have geom (j : Nat) : (1-q)*spectralTail b q N j ≤
      b (N+1)*(q^(N+1)-q^(N+1+j)) := by
    induction j with
    | zero => simp only [spectralTail, Nat.add_zero, Rat.mul_zero]; grind
    | succ j ih =>
      have step := hdec (N+1) (N+1+j) (by omega)
      have mult := Rat.mul_nonneg (Rat.le_of_lt pos) (Rat.pow_nonneg (n := N+1+j) hq)
      have term := Rat.mul_le_mul_of_nonneg_right step mult
      rw [spectralTail, show N+1+(j+1) = (N+1+j)+1 by omega, Rat.pow_succ q (N+1+j)]
      grind
  have lhs := Rat.mul_le_mul_of_nonneg_left (geom m) hcap
  have rhs := Rat.mul_le_mul_of_nonneg_right hK (hn (N+1))
  have rem := Rat.mul_nonneg (Rat.mul_nonneg hcap (hn (N+1))) (Rat.pow_nonneg (n := N+1+m) hq)
  have div := Rat.div_mul_cancel (a := K*b (N+1)) (Rat.ne_of_gt pos)
  apply Rat.le_of_mul_le_mul_right (c := 1-q) _ pos
  grind

/-- For orthogonal projections P and Q and a unit vector ψ, a and b represent
the squared norms of Pψ and Qψ. The two hypotheses bound the real mixed
product t by the overlap c, and apply Cauchy–Schwarz to Pψ+Qψ. They give the
two-projection bound on the total mass for each such vector. -/
theorem slepian_two_projection_mass_le {a b c t : Rat} (ha : 0 ≤ a) (hb : 0 ≤ b)
    (hc : 0 ≤ c) (hoverlap : t*t ≤ c*c*a*b)
    (hunit : (a+b)*(a+b) ≤ a+b+2*t) : a+b ≤ 1+c := by
  have s0 : 0 ≤ a+b := by grind
  have c0 := Rat.mul_nonneg hc s0
  have gram := Rat.mul_nonneg (square_nonnegative c) (square_nonnegative (a-b))
  have double : 2*t ≤ c*(a+b) := by
    apply Classical.byContradiction
    intro h
    have hlt : c*(a+b) < 2*t := by grind
    have plus : 0 < 2*t + c*(a+b) := by grind
    have minus : 0 < 2*t - c*(a+b) := by grind
    have contra := Rat.mul_pos plus minus
    grind
  apply Classical.byContradiction
  intro h
  have diff : 0 < (a+b)-(1+c) := by grind
  have sp : 0 < a+b := by grind
  have contra := Rat.mul_pos sp diff
  grind

/-- If each of two cutoff energies charges its complementary mass at least
cap, their sum is bounded below by cap*(1-c). The spectral input determining
c is separate from these rational inequalities. -/
theorem slepian_cutoff_energy_lower_bound {a b c t cap E₁ E₂ : Rat}
    (ha : 0 ≤ a) (hb : 0 ≤ b) (hc : 0 ≤ c) (hoverlap : t*t ≤ c*c*a*b)
    (hunit : (a+b)*(a+b) ≤ a+b+2*t) (hcap : 0 ≤ cap)
    (h₁ : cap*(1-a) ≤ E₁) (h₂ : cap*(1-b) ≤ E₂) : cap*(1-c) ≤ E₁+E₂ := by
  have h := slepian_two_projection_mass_le ha hb hc hoverlap hunit
  have hw := Rat.mul_le_mul_of_nonneg_left h hcap
  grind

/-- For a scalar spectral value of the clock and normalized input in the
projected subspace, the resolvent multiplier r obeys both statements of C.14
before integration against a spectral measure. -/
theorem scalar_resolvent_norm_form_identity (u L : Rat) (hu : 0 ≤ u) (hL : 0 < L) :
    let r := L/(L+u)
    (1-r)*(1-r) + u*r*r/L = 1-r ∧ u*r*r ≤ L/4 := by
  dsimp only
  have hden : 0 < L+u := by grind
  have r := Rat.div_mul_cancel (a := L) (Rat.ne_of_gt hden)
  have f := Rat.div_mul_cancel (a := u*(L/(L+u))*(L/(L+u))) (Rat.ne_of_gt hL)
  have four := Rat.div_mul_cancel (a := L) (by decide : (4 : Rat) ≠ 0)
  constructor
  · grind
  · let z := L/(L+u)
    have rz : z*(L+u) = L := r
    have gap : L - 4*(u*z*z) = L*((1-2*z)*(1-2*z)) := by grind
    have bound := Rat.mul_nonneg (Rat.le_of_lt hL) (square_nonnegative (1-2*z))
    change u*z*z ≤ L/4
    grind

end MehlerHardy
