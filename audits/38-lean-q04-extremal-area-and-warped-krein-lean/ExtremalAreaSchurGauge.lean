-- SPDX-License-Identifier: MIT
import Init.Data.Rat.Lemmas
import Init.Grind.Ordered.Rat

/-! Core Lean 4.36.0 (Init-only) formalization for Q04 (C09 / T07):
Smooth-background extremal-area second variation, Schur-complement reduction,
two-parameter gauge-invariance cancellation, coincident heat-kernel moment
assembly, conditional `122/45` bare extremal-area accounting, `S^2` CKV
zero-mode count, and the blind Sen fixed-mass Legendre identity.

All proofs operate directly over Lean 4.36.0's exact rational field `Rat`
(`Init.Data.Rat.Lemmas`, `Init.Grind.Ordered.Rat`) with zero external
dependencies and zero custom axioms.

Scope: This module certifies exact rational algebra, order inequalities, and
conditional operator/moment implications. Continuum PDE/spectral realization,
functional-measure equivalence between the co-moving extremal surface and the
fluctuating Lorentzian cut, regulator-level matching, uniform off-diagonal
heat-kernel remainder estimates, and physical renormalization of the area
operator remain separate analytic obligations.
-/

namespace ExtremalAreaSchurGauge

-- ============================================================================
-- Part I: Exact Rational Helpers
-- ============================================================================

/-- Exact absolute value on `Rat`. -/
def ratAbs (q : Rat) : Rat :=
  if 0 ≤ q then q else -q

private theorem rat_sq (x : Rat) : x ^ 2 = x * x := by
  rw [Rat.pow_succ, Rat.pow_succ, Rat.pow_zero, Rat.one_mul]

private theorem rat_sq_nonneg (x : Rat) : 0 ≤ x ^ 2 := by
  rw [rat_sq]
  by_cases hx : 0 ≤ x
  · exact Rat.mul_nonneg hx hx
  · have hn : 0 ≤ -x := by grind
    have h := Rat.mul_nonneg hn hn
    grind

private theorem rat_sq_eq_zero_iff (x : Rat) : x ^ 2 = 0 ↔ x = 0 := by
  rw [rat_sq]
  constructor
  · intro h
    by_cases hx : x = 0
    · exact hx
    · have hne : x * x ≠ 0 := fun hz =>
        match Rat.mul_eq_zero.mp hz with
        | Or.inl h0 => hx h0
        | Or.inr h0 => hx h0
      exact absurd h hne
  · intro h
    rw [h]
    grind

private theorem rat_sq_pos_of_ne_zero {x : Rat} (hx : x ≠ 0) : 0 < x ^ 2 := by
  have hnn : 0 ≤ x ^ 2 := rat_sq_nonneg x
  have hne : x ^ 2 ≠ 0 := mt (rat_sq_eq_zero_iff x).mp hx
  grind

private theorem rat_div_pos {a b : Rat} (ha : 0 < a) (hb : 0 < b) : 0 < a / b := by
  rw [Rat.div_def]
  exact Rat.mul_pos ha (Rat.inv_pos.mpr hb)

private theorem rat_div_nonneg {a b : Rat} (ha : 0 ≤ a) (hb : 0 < b) : 0 ≤ a / b := by
  rw [Rat.div_def]
  exact Rat.mul_nonneg ha (Rat.le_of_lt (Rat.inv_pos.mpr hb))

-- ============================================================================
-- Part II: 2D Determinant Expansion & Exact Metric-Trace Cancellation
-- ============================================================================

/-- Trace `h_T = h_11 + h_22` of a symmetric `2x2` metric perturbation in an
orthonormal tangent frame on a 2D surface (`d = 2`). -/
def surfTrace (h11 h22 : Rat) : Rat :=
  h11 + h22

/-- Squared Frobenius norm `h_AB h^{AB} = h_11^2 + 2 h_12^2 + h_22^2`. -/
def surfFrobSq (h11 h12 h22 : Rat) : Rat :=
  h11 ^ 2 + 2 * h12 ^ 2 + h22 ^ 2

/-- Squared Frobenius norm of the traceless part `hHat = h - (h_T / 2) q` in `d = 2`. -/
def surfTracelessSq (h11 h12 h22 : Rat) : Rat :=
  let hT := surfTrace h11 h22
  (h11 - hT / 2) ^ 2 + 2 * h12 ^ 2 + (h22 - hT / 2) ^ 2

/-- Squared Frobenius norm of the traceless part is nonnegative and vanishes iff
the perturbation is pure trace (`h_11 = h_22` and `h_12 = 0`). -/
theorem surfTracelessSq_nonneg_and_zero_iff (h11 h12 h22 : Rat) :
    0 ≤ surfTracelessSq h11 h12 h22 ∧
    (surfTracelessSq h11 h12 h22 = 0 ↔ h11 = h22 ∧ h12 = 0) := by
  unfold surfTracelessSq surfTrace
  have h1 : 0 ≤ (h11 - (h11 + h22) / 2) ^ 2 := rat_sq_nonneg _
  have h2 : 0 ≤ h12 ^ 2 := rat_sq_nonneg _
  have h3 : 0 ≤ (h22 - (h11 + h22) / 2) ^ 2 := rat_sq_nonneg _
  have hnn : 0 ≤ (h11 - (h11 + h22) / 2) ^ 2 + 2 * h12 ^ 2 +
      (h22 - (h11 + h22) / 2) ^ 2 := by
    grind
  refine ⟨hnn, ?_⟩
  constructor
  · intro hz
    have hs1 : (h11 - (h11 + h22) / 2) ^ 2 = 0 := by grind
    have hs2 : h12 ^ 2 = 0 := by grind
    have he1 : h11 - (h11 + h22) / 2 = 0 := (rat_sq_eq_zero_iff _).mp hs1
    have he2 : h12 = 0 := (rat_sq_eq_zero_iff _).mp hs2
    refine ⟨?_, he2⟩
    grind
  · rintro ⟨hdiag, hoff⟩
    rw [hdiag, hoff]
    simp only [rat_sq, Rat.div_def]
    grind

/-- Exact 2D (`d = 2`) orthogonal trace-traceless decomposition and exact trace
cancellation in the second-order area element `sqrt(det(q + eps h))`:
1. `h_11^2 + 2 h_12^2 + h_22^2 = hHat_sq + (1/2) h_T^2`.
2. `(1/8) h_T^2 - (1/4) (h_11^2 + 2 h_12^2 + h_22^2) = -(1/4) hHat_sq`.
3. Equivalent determinant-expansion coefficient `(1/2)(h_11 h_22 - h_12^2) - (1/8) h_T^2`
   also equals `-(1/4) hHat_sq` (independent of `h_T`).
4. The resulting metric-only area Hessian term is nonpositive (`≤ 0`). -/
theorem det2_expansion_trace_cancel (h11 h12 h22 : Rat) :
    let hT := surfTrace h11 h22
    (surfFrobSq h11 h12 h22 = surfTracelessSq h11 h12 h22 + ((1 : Rat) / 2) * hT ^ 2) ∧
    (((1 : Rat) / 8) * hT ^ 2 - ((1 : Rat) / 4) * surfFrobSq h11 h12 h22 =
      -((1 : Rat) / 4) * surfTracelessSq h11 h12 h22) ∧
    (((1 : Rat) / 2) * (h11 * h22 - h12 ^ 2) - ((1 : Rat) / 8) * hT ^ 2 =
      -((1 : Rat) / 4) * surfTracelessSq h11 h12 h22) ∧
    (-((1 : Rat) / 4) * surfTracelessSq h11 h12 h22 ≤ 0) := by
  have hnn : 0 ≤ surfTracelessSq h11 h12 h22 :=
    (surfTracelessSq_nonneg_and_zero_iff h11 h12 h22).1
  refine ⟨?_, ?_, ?_, by grind⟩
  · simp only [surfTrace, surfFrobSq, surfTracelessSq, rat_sq, Rat.div_def]
    grind
  · simp only [surfTrace, surfFrobSq, surfTracelessSq, rat_sq, Rat.div_def]
    grind
  · simp only [surfTrace, surfTracelessSq, rat_sq, Rat.div_def]
    grind

-- ============================================================================
-- Part III: Jacobi Quadratic Form & Schur-Complement Reduction
-- ============================================================================

/-- Eigenvalue `L + 1 / b^2` of the normal Jacobi operator
`J = (-Delta_{S^2} + 1 / b^2) I_2` on the Euclidean Schwarzschild bolt. -/
def jacobiEig (L b : Rat) : Rat :=
  L + 1 / b ^ 2

/-- For every spherical harmonic eigenvalue `L ≥ 0` and radius `b ≠ 0`,
`jacobiEig L b ≥ 1 / b^2 > 0`, so the normal Jacobi operator is strictly
positive and invertible. -/
theorem jacobi_eig_schwarzschild_pos {L b : Rat} (hL : 0 ≤ L) (hb : b ≠ 0) :
    1 / b ^ 2 ≤ jacobiEig L b ∧ 0 < jacobiEig L b := by
  have hb2 : 0 < b ^ 2 := rat_sq_pos_of_ne_zero hb
  have hinv : 0 < 1 / b ^ 2 := rat_div_pos (by grind) hb2
  unfold jacobiEig
  grind

/-- Normal-displacement part `(1/2) j xi^2 - p xi` of the second-order area
variation `A^{(2)}[h, xi]`, where `j` represents a Jacobi eigenvalue and
`p = (P h)` represents the mean-curvature metric coupling. -/
def jacobiAreaSecondVar (j xi p : Rat) : Rat :=
  ((1 : Rat) / 2) * j * xi ^ 2 - p * xi

/-- Exact completed-square Schur-complement identity for any invertible `j ≠ 0`:
`(1/2) j xi^2 - p xi = (1/2) j (xi - p / j)^2 - p^2 / (2 j)`. -/
theorem jacobi_schur_completed_square (j xi p : Rat) (hj : j ≠ 0) :
    jacobiAreaSecondVar j xi p =
      ((1 : Rat) / 2) * j * (xi - p / j) ^ 2 - p ^ 2 / (2 * j) := by
  have hinv : j⁻¹ * j = 1 := Rat.inv_mul_cancel j hj
  unfold jacobiAreaSecondVar
  simp only [rat_sq, Rat.div_def]
  grind

/-- For every positive Jacobi eigenvalue `j > 0`:
1. `xi* = p / j` achieves the exact Schur-complement value `-p^2 / (2 j)`.
2. `xi* = p / j` is the unique global minimizer over all `xi`.
3. The Schur-complement value is always nonpositive (`≤ 0`) and strictly
   negative whenever `p ≠ 0`. -/
theorem jacobi_schur_unique_minimizer {j xi p : Rat} (hj : 0 < j) :
    jacobiAreaSecondVar j (p / j) p = -(p ^ 2 / (2 * j)) ∧
    jacobiAreaSecondVar j (p / j) p ≤ jacobiAreaSecondVar j xi p ∧
    (jacobiAreaSecondVar j xi p = -(p ^ 2 / (2 * j)) ↔ xi = p / j) ∧
    -(p ^ 2 / (2 * j)) ≤ 0 ∧
    (p ≠ 0 → -(p ^ 2 / (2 * j)) < 0) := by
  have hjne : j ≠ 0 := Rat.ne_of_gt hj
  have h2j : 0 < 2 * j := by grind
  have hcs_star := jacobi_schur_completed_square j (p / j) p hjne
  have hstar : jacobiAreaSecondVar j (p / j) p = -(p ^ 2 / (2 * j)) := by
    rw [hcs_star]
    simp only [rat_sq]
    grind
  have hcs := jacobi_schur_completed_square j xi p hjne
  have hhalf_pos : 0 < ((1 : Rat) / 2) * j := by grind
  have hterm_nn : 0 ≤ ((1 : Rat) / 2) * j * (xi - p / j) ^ 2 :=
    Rat.mul_nonneg (Rat.le_of_lt hhalf_pos) (rat_sq_nonneg _)
  have hmin : jacobiAreaSecondVar j (p / j) p ≤ jacobiAreaSecondVar j xi p := by
    rw [hstar, hcs]
    grind
  have huniq : jacobiAreaSecondVar j xi p = -(p ^ 2 / (2 * j)) ↔ xi = p / j := by
    rw [hcs]
    constructor
    · intro heq
      have hz : ((1 : Rat) / 2) * j * (xi - p / j) ^ 2 = 0 := by grind
      have hsqz : (xi - p / j) ^ 2 = 0 :=
        match Rat.mul_eq_zero.mp hz with
        | Or.inl h0 => absurd h0 (Rat.ne_of_gt hhalf_pos)
        | Or.inr h0 => h0
      have hdiffz : xi - p / j = 0 := (rat_sq_eq_zero_iff _).mp hsqz
      grind
    · intro heq
      rw [heq]
      simp only [rat_sq]
      grind
  have hschur_nn : 0 ≤ p ^ 2 / (2 * j) := rat_div_nonneg (rat_sq_nonneg p) h2j
  refine ⟨hstar, hmin, huniq, by grind, ?_⟩
  intro hp
  have hschur_pos : 0 < p ^ 2 / (2 * j) := rat_div_pos (rat_sq_pos_of_ne_zero hp) h2j
  grind

/-- Combined 2D surface + single-mode Jacobi extremal-area reduction: substituting
`xi = p / j` eliminates the metric trace `h_T` identically and yields
`-(1/4) hHat_sq - p^2 / (2 j) ≤ 0`. -/
theorem full_extremal_area_schur_reduction (h11 h12 h22 j p : Rat) (hj : 0 < j) :
    let hT := surfTrace h11 h22
    ((1 : Rat) / 8) * hT ^ 2 - ((1 : Rat) / 4) * surfFrobSq h11 h12 h22 +
      jacobiAreaSecondVar j (p / j) p =
        -((1 : Rat) / 4) * surfTracelessSq h11 h12 h22 - p ^ 2 / (2 * j) ∧
    -((1 : Rat) / 4) * surfTracelessSq h11 h12 h22 - p ^ 2 / (2 * j) ≤ 0 := by
  have hdet := det2_expansion_trace_cancel h11 h12 h22
  have hjac := jacobi_schur_unique_minimizer (j := j) (xi := p / j) (p := p) hj
  refine ⟨?_, ?_⟩
  · rw [hdet.2.1, hjac.1]
    grind
  · have h1 := hdet.2.2.2
    have h2 := hjac.2.2.2.1
    grind

-- ============================================================================
-- Part IV: Finite-Dimensional Delta-Functional Jacobian Identity
-- ============================================================================

/-- Finite-dimensional delta-functional Jacobian cancellation under invertibility
(`j ≠ 0`): `(1 / |j|) * |j| = 1`, contrasted with the integrated Gaussian brane
exponent factor `nu * j`, which remains strictly positive for `nu > 0` and
strictly negative (wrong-sign) for `nu < 0` when `j > 0`. -/
theorem delta_jacobian_vs_gaussian_factor {j nu : Rat} (hj : j ≠ 0) :
    (1 / ratAbs j) * ratAbs j = 1 ∧
    (0 < j → nu < 0 → nu * j < 0) ∧
    (0 < j → 0 < nu → 0 < nu * j) := by
  have habs_ne : ratAbs j ≠ 0 := by
    unfold ratAbs
    split <;> grind
  have hcancel : (1 / ratAbs j) * ratAbs j = 1 := by
    rw [Rat.div_def, Rat.one_mul]
    exact Rat.inv_mul_cancel (ratAbs j) habs_ne
  refine ⟨hcancel, ?_, ?_⟩
  · intro hjpos hnuneg
    have hpos := Rat.mul_pos (show 0 < -nu by grind) hjpos
    grind
  · intro hjpos hnupos
    exact Rat.mul_pos hnupos hjpos

-- ============================================================================
-- Part V: Two-Parameter Gauge-Invariance Cancellation & Ward Identity
-- ============================================================================

/-- Abstract Ward-identity bridge linking exact linearized gauge annihilation of
the co-moving extremal functional (`extGaugeResidual = 0`, representing
`A_ext^{(2)}[L v] = 0`) to exact cancellation between the frozen-embedding and
embedding gauge variations `dK4Frozen + dK4Emb = 0`. -/
structure ExtremalGaugeWardBridge where
  dK4Frozen : Rat
  dK4Emb : Rat
  extGaugeResidual : Rat
  ward_implies_sum_zero : extGaugeResidual = 0 → dK4Frozen + dK4Emb = 0
  gauge_annihilated : extGaugeResidual = 0

/-- Under `ExtremalGaugeWardBridge`, the net logarithmic gauge variation vanishes
identically and `dK4Emb = -dK4Frozen`. -/
theorem extremal_gauge_ward_zero_derivative (B : ExtremalGaugeWardBridge) :
    B.dK4Frozen + B.dK4Emb = 0 ∧ B.dK4Emb = -B.dK4Frozen := by
  have hsum : B.dK4Frozen + B.dK4Emb = 0 := B.ward_implies_sum_zero B.gauge_annihilated
  exact ⟨hsum, by grind⟩

/-- Scalar/longitudinal propagator identity for the multiplicative de Donder
gauge-fixing family `K_alpha = K_1 + 2 (alpha^{-1} - 1) G^dag G`, where
`G L = -D`, `G^dag = -(1/2) G L`, and `L^dag L = 2 D`:
1. On pure-gauge modes, `K_alpha` rescales `D` by `1 / alpha`.
2. `(K_alpha^{-1} - K_1^{-1})` carries the exact coefficient `(alpha - 1) / 2`
   multiplying `L D^{-2} L^dag`, yielding `(alpha - 1) / d` on eigenvalue `d`. -/
theorem propagator_alpha_longitudinal_identity {alpha d : Rat}
    (ha : alpha ≠ 0) (hd : d ≠ 0) :
    (1 + 2 * (1 / alpha - 1) * ((1 : Rat) / 2) = 1 / alpha) ∧
    (((alpha - 1) / 2) * (2 / d) = (alpha - 1) / d) ∧
    (alpha - 1 = (1 / alpha)⁻¹ - 1) := by
  have hia : alpha⁻¹ * alpha = 1 := Rat.inv_mul_cancel alpha ha
  have hid : d⁻¹ * d = 1 := Rat.inv_mul_cancel d hd
  simp only [Rat.div_def]
  grind

/-- Multiplicative de Donder `alpha_gf` derivative on a bolt of Euler
characteristic `chi`: frozen insertion gives `-chi` (`-2` on `S^2`), embedding
insertion gives `+chi` (`+2` on `S^2`), summing identically to `0`. -/
theorem alpha_gf_gauge_cancellation (chi : Rat) :
    let dK4Frozen := -chi
    let dK4Emb := chi
    (dK4Frozen + dK4Emb = 0) ∧
    ((-(2 : Rat)) + 2 = 0) ∧
    ((2 : Rat) * (-1) = -2) ∧
    ((2 : Rat) * 1 = 2) := by
  grind

/-- Non-harmonic gauge parameter `lambda = beta / (1 - 2 beta)` associated with
the two-parameter gauge functional `G_beta = G - beta d tr(h)` (`beta ≠ 1/2`). -/
def betaLambda (beta : Rat) : Rat :=
  beta / (1 - 2 * beta)

/-- Frozen-embedding logarithmic shift in the `G_beta` gauge family:
`delta_beta K_4^{frozen} = +(16/3) lambda^2`. -/
def deltaK4BetaFrozen (beta : Rat) : Rat :=
  ((16 : Rat) / 3) * (betaLambda beta) ^ 2

/-- Embedding logarithmic shift in the `G_beta` gauge family:
`delta_beta K_4^{emb} = -(16/3) lambda^2`. -/
def deltaK4BetaEmb (beta : Rat) : Rat :=
  -((16 : Rat) / 3) * (betaLambda beta) ^ 2

/-- Exact two-parameter (`alpha_gf`, `beta`) logarithmic gauge cancellation:
1. For every `beta`, `deltaK4BetaFrozen beta + deltaK4BetaEmb beta = 0`.
2. At de Donder gauge `beta = 0`, `lambda = 0` and both shifts vanish.
3. For `beta ≠ 1/2`, `lambda` satisfies the exact relation
   `lambda * (1 - 2 beta) = beta`, and at `beta = 1/4`, `lambda = 1/2` gives
   `deltaK4BetaFrozen = +4/3` and `deltaK4BetaEmb = -4/3`.
4. Combining both gauge families (`alpha_gf` and `beta`) preserves exact
   cancellation `(-2 + deltaK4BetaFrozen) + (2 + deltaK4BetaEmb) = 0`. -/
theorem two_parameter_gauge_cancellation (beta : Rat)
    (hbeta : beta ≠ (1 : Rat) / 2) :
    (betaLambda beta * (1 - 2 * beta) = beta) ∧
    (deltaK4BetaFrozen beta + deltaK4BetaEmb beta = 0) ∧
    (betaLambda 0 = 0 ∧ deltaK4BetaFrozen 0 = 0 ∧ deltaK4BetaEmb 0 = 0) ∧
    (betaLambda ((1 : Rat) / 4) = (1 : Rat) / 2 ∧
      deltaK4BetaFrozen ((1 : Rat) / 4) = (4 : Rat) / 3 ∧
      deltaK4BetaEmb ((1 : Rat) / 4) = -(4 : Rat) / 3) ∧
    ((-2 + deltaK4BetaFrozen beta) + (2 + deltaK4BetaEmb beta) = 0) := by
  have hden_ne : 1 - 2 * beta ≠ 0 := by grind
  have hrel : betaLambda beta * (1 - 2 * beta) = beta := by
    unfold betaLambda
    exact Rat.div_mul_cancel hden_ne
  refine ⟨hrel, ?_, ?_, ?_, ?_⟩
  · unfold deltaK4BetaFrozen deltaK4BetaEmb
    grind
  · simp only [deltaK4BetaFrozen, deltaK4BetaEmb, betaLambda, rat_sq, Rat.div_def]
    grind
  · simp only [deltaK4BetaFrozen, deltaK4BetaEmb, betaLambda, rat_sq, Rat.div_def]
    grind
  · unfold deltaK4BetaFrozen deltaK4BetaEmb
    grind

/-- Concrete non-vacuity witness for `ExtremalGaugeWardBridge` on the
Schwarzschild `S^2` bolt (`dK4Frozen = -2`, `dK4Emb = +2`). -/
def schwarzschildAlphaWardWitness : ExtremalGaugeWardBridge where
  dK4Frozen := -2
  dK4Emb := 2
  extGaugeResidual := 0
  ward_implies_sum_zero := fun _ => by grind
  gauge_annihilated := rfl

-- ============================================================================
-- Part VI: Coincident Heat-Kernel Moments & Conditional 122/45 Accounting
-- ============================================================================

/-- Exact off-diagonal harmonic numerator sum on the unit `S^2` bolt:
`B-B` mixed metric `L * (1 + t*(4 + t*L)/3)`, mixed metric-trace `-t*L`, and
tangential trace-trace `+1` sum identically to `L + 1 + t*L*(1 + t*L)/3`. -/
theorem emb_harmonic_numerator_sum (L t : Rat) :
    let tau := t * L
    L * (1 + t * (4 + tau) / 3) + (-(t * L)) + 1 =
      L + 1 + t * L * (1 + tau) / 3 ∧
    (L + 1 ≠ 0 →
      (L + 1 + t * L * (1 + tau) / 3) / (L + 1) =
        1 + t * L * (1 + tau) / (3 * (L + 1))) := by
  refine ⟨?_, ?_⟩
  · simp only [Rat.div_def]
    grind
  · intro hne
    have hinv : (L + 1)⁻¹ * (L + 1) = 1 := Rat.inv_mul_cancel (L + 1) hne
    simp only [Rat.div_def]
    grind

/-- Coincident heat-kernel moment assembly yielding `c_1^{emb} = 1/3 + 2/3 = 1`,
`Delta K_4^{emb} = +2` on `S^2` (and `+chi` for invertible-Jacobi totally
geodesic bolts), and `(X_emb(1), X_emb'(1)) = (0, -2)`. -/
theorem emb_heat_kernel_moment_assembly (chi : Rat) :
    let m0 : Rat := (1 : Rat) / 3
    let m1 : Rat := (2 : Rat) / 3
    let c1 : Rat := m0 + m1
    let xEmbVal : Rat := 0
    let xEmbPrime : Rat := -2
    (c1 = 1) ∧
    (chi * c1 = chi) ∧
    ((2 : Rat) * c1 = 2) ∧
    (xEmbVal - xEmbPrime = 2) := by
  grind

/-- Exact conditional bare extremal-area accounting (`212/45 - 4 + 2 = 122/45`,
`(61/45) * chi` at `chi = 2`), derived KPI tuple `(w_4, c_D, q, c_M)`, and
first-order replica slope `a_4'(1) = +2`. -/
theorem conditional_extremal_area_122_45 (chi : Rat) :
    let k4Bare : Rat := (212 : Rat) / 45
    let k4Ext : Rat := k4Bare - 4 + 2
    let w4 : Rat := k4Ext / 2 - (1 : Rat) / 2
    let cD : Rat := w4 + 1
    let q : Rat := cD / (cD + (1 : Rat) / 2)
    let cM : Rat := k4Ext / 2
    let a4Prime1 : Rat := k4Bare - k4Ext
    (((106 : Rat) / 45) * chi - 2 * chi + chi = ((61 : Rat) / 45) * chi) ∧
    (k4Ext = (122 : Rat) / 45) ∧
    (((61 : Rat) / 45) * 2 = (122 : Rat) / 45) ∧
    (a4Prime1 = 2) ∧
    (w4 = (77 : Rat) / 90) ∧
    (cD = (167 : Rat) / 90) ∧
    (q = (167 : Rat) / 212) ∧
    (cM = (61 : Rat) / 45) := by
  simp only [Rat.div_def]
  grind

/-- Exact residual accounting for `X_remaining = X_emb + X_unresolved` with
`(X_emb(1), X_emb'(1)) = (0, -2)`:
1. Restoring `212/45` alone holds iff `X_unresolved(1) - X_unresolved'(1) = +2`
   (explicitly witnessed by `(2, 0)` restoring `212/45` without flatness).
2. First-order flatness alone holds iff `X_unresolved'(1) = -2`.
3. Simultaneous flatness and unchanged smooth `n = 1` baseline holds iff
   `X_unresolved'(1) = -2 ∧ X_unresolved(1) = 0`. -/
theorem extremal_area_residual_target (xUnresVal xUnresPrime : Rat) :
    let xRemVal : Rat := 0 + xUnresVal
    let xRemPrime : Rat := -2 + xUnresPrime
    (((122 : Rat) / 45 + (xUnresVal - xUnresPrime) = (212 : Rat) / 45) ↔
      xUnresVal - xUnresPrime = 2) ∧
    (((212 : Rat) / 45 - (122 : Rat) / 45) + xUnresPrime = 0 ↔
      xUnresPrime = -2) ∧
    ((xRemVal = 0 ∧ (212 : Rat) / 45 - (32 : Rat) / 45 + xRemPrime = 0) ↔
      (xUnresPrime = -2 ∧ xUnresVal = 0)) ∧
    (((122 : Rat) / 45 + ((2 : Rat) - (0 : Rat)) = (212 : Rat) / 45) ∧
      ((212 : Rat) / 45 - (122 : Rat) / 45) + (0 : Rat) ≠ 0) := by
  grind

-- ============================================================================
-- Part VII: Exact CKV Zero-Mode Count on S^2
-- ============================================================================

/-- Algebraic conformal-Killing-vector operator `D_CKV = -nabla_{S^2}^2 - Ric_{S^2}`
zero-mode accounting on the unit 2-sphere: given the eigenvalue formula
`l(l + 1) - 2` and supplied polar and axial multiplicities `2*1 + 1 = 3` each
at `l = 1` (covariant vector-harmonic verification is performed in Audit 37),
proves `1*(1 + 1) - 2 = 0`, positivity for all `l ≥ 2`, total zero-mode count
`3 + 3 = 6`, and `a_2'(S^2, D_CKV) = 8/3 - 6 = -10/3` (refuting `-1/3`). -/
theorem ckv_s2_zero_modes_and_primed_a2 :
    let a2Ckv : Rat := (8 : Rat) / 3
    let polarL1 : Nat := 2 * 1 + 1
    let axialL1 : Nat := 2 * 1 + 1
    let totalZeroModes : Nat := polarL1 + axialL1
    let a2Prime : Rat := a2Ckv - (totalZeroModes : Rat)
    (1 * (1 + 1) - (2 : Int) = 0) ∧
    (∀ l : Nat, 2 ≤ l → (0 : Int) < (l : Int) * ((l : Int) + 1) - 2) ∧
    (totalZeroModes = 6) ∧
    (a2Prime = -(10 : Rat) / 3) ∧
    (a2Ckv - 3 = -(1 : Rat) / 3) ∧
    (a2Ckv - 3 ≠ a2Prime) := by
  refine ⟨by omega, ?_, by omega, by grind, by grind, by grind⟩
  intro l hl
  have h1 : (2 : Int) ≤ (l : Int) := by omega
  have h2 : (3 : Int) ≤ (l : Int) + 1 := by omega
  have hprod : (6 : Int) ≤ (l : Int) * ((l : Int) + 1) := by
    have ha : (0 : Int) ≤ (l : Int) - 2 := by omega
    have hb : (0 : Int) ≤ ((l : Int) + 1) - 3 := by omega
    have hc : (0 : Int) ≤ ((l : Int) - 2) * (((l : Int) + 1) - 3) := Int.mul_nonneg ha hb
    grind
  omega

-- ============================================================================
-- Part VIII: Blind Sen Fixed-Mass Identity & Nonzero m_p Countertest
-- ============================================================================

/-- Toy fixed-mass Gaussian replica entropy `S_rep(s) = logZ1 + s + (m_p - a)/(2 m_1)`
(in `hbar = 1` units) for `m_n = m_1 + (n - 1) m_p`. -/
def senReplicaEntropy (logZ1 s mp a m1 : Rat) : Rat :=
  logZ1 + s + (mp - a) / (2 * m1)

/-- Blindness of the Sen fixed-mass cancellation and nonzero `m_p` countertest:
1. Substituting `s = s_M + a / (2 m_1)` cancels `a` identically for EVERY `a`
   (leaving exact residual `m_p / (2 m_1)`).
2. Consequently, `S_rep(s_M + a_1 / (2 m_1)) = S_rep(s_M + a_2 / (2 m_1))` for
   all `a_1, a_2`, so the check cannot distinguish brane sectors.
3. The residual vanishes iff `m_p = 0`.
4. Explicit nonzero `m_p` countertest (`m_1 = 1, m_p = 2, a = 10`) leaves
   residual `1 ≠ 0`. -/
theorem sen_fixed_mass_blind_and_mp_countertest
    (logZ1 sM mp a a1 a2 m1 : Rat) (hm1 : m1 ≠ 0) :
    (senReplicaEntropy logZ1 (sM + a / (2 * m1)) mp a m1 =
      logZ1 + sM + mp / (2 * m1)) ∧
    (senReplicaEntropy logZ1 (sM + a1 / (2 * m1)) mp a1 m1 =
      senReplicaEntropy logZ1 (sM + a2 / (2 * m1)) mp a2 m1) ∧
    (senReplicaEntropy logZ1 (sM + a / (2 * m1)) mp a m1 - (logZ1 + sM) = 0 ↔
      mp = 0) ∧
    (senReplicaEntropy 0 (0 + (10 : Rat) / (2 * 1)) 2 10 1 = 1 ∧
      senReplicaEntropy 0 (0 + (10 : Rat) / (2 * 1)) 2 10 1 ≠ 0) := by
  have h2m1 : 2 * m1 ≠ 0 := by grind
  have hinv : (2 * m1)⁻¹ * (2 * m1) = 1 := Rat.inv_mul_cancel (2 * m1) h2m1
  have hsimp : ∀ x : Rat,
      senReplicaEntropy logZ1 (sM + x / (2 * m1)) mp x m1 =
        logZ1 + sM + mp / (2 * m1) := by
    intro x
    unfold senReplicaEntropy
    simp only [Rat.div_def]
    grind
  refine ⟨hsimp a, by rw [hsimp a1, hsimp a2], ?_, ?_⟩
  · rw [hsimp a]
    constructor
    · intro hz
      have hdivz : mp / (2 * m1) = 0 := by grind
      have hmul : mp = 0 * (2 * m1) := by
        rw [← hdivz, Rat.div_mul_cancel h2m1]
      grind
    · intro hmp
      rw [hmp]
      simp only [Rat.div_def]
      grind
  · unfold senReplicaEntropy
    simp only [Rat.div_def]
    grind

end ExtremalAreaSchurGauge
