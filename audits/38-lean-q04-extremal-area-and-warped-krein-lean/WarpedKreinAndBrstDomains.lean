-- SPDX-License-Identifier: MIT
import Init.Data.Rat.Lemmas
import Init.Grind.Ordered.Rat

/-! Core Lean 4.36.0 (Init-only) formalization for Q04 (C09 / T07):
1. Exact warped Schwarzschild centrifugal curvature expansion and 4D Liouville
   potential `V_L(0) = 2 / (3 b^2)`.
2. Exact Bessel moments and corrected single-channel warped Krein-vs-Friedrichs
   `a_4` jump `E_0 * nu - s * sigma * nu - (2/3) * nu^3`, linear `O(nu)` ghost
   decoupling (`1/3 - 2/3 + 1/3 = 0`), and finite-angle counterexample at
   `nu = 1/2, s = 1, E_0 = 0` (`-1/3` and `+1/6`, both distinct from `-1/24`).
3. Exact absolute sharp-cone Friedrichs cusp theorem
   `K_{4,F}(s, E_0; d) = 1/45 - s^2/6 + E_0*(1/6 - d*s/2)`, summing over all 7
   gravity+ghost blocks to `2*d - 58/45` (`32/45` on deficit `d = +1` vs.
   `-148/45` on excess `d = -1`, restored by `+8 - 4 = +4` smoothing flips).
4. Signed `n > 1` BRST `L^2` vs. Friedrichs `H^1` form-domain obstruction,
   opposite-branch exponent separation, unconditional Krein ghost non-`L^2`
   Ch.A image, and `k = s = 2` limit-point failure for integer `n >= 2`.
5. Explicit coupled Ch.A excised-tube boundary counterexample (`B_c = -v = 0`
   kills every nonzero pure-helicity ansatz `v = -u, c = 0`) and opposite-
   helicity Ch.B harmonic residual diffeomorphism check.

Scope: This module certifies exact rational algebra and exponent inequalities.
Continuum spectral realization, uniform coupled-channel heat-trace limits,
full nonzero-momentum metric-ghost boundary conditions, strong ellipticity,
and complete BRST domain compatibility remain separate analytic obligations.
-/

namespace WarpedKreinAndBrstDomains

-- ============================================================================
-- Part I: Exact Rational Helpers
-- ============================================================================

private theorem rat_sq (x : Rat) : x ^ 2 = x * x := by
  rw [Rat.pow_succ, Rat.pow_succ, Rat.pow_zero, Rat.one_mul]

private theorem rat_cube (x : Rat) : x ^ 3 = x * x * x := by
  rw [Rat.pow_succ, rat_sq]

private theorem rat_div_pos {a b : Rat} (ha : 0 < a) (hb : 0 < b) : 0 < a / b := by
  rw [Rat.div_def]
  exact Rat.mul_pos ha (Rat.inv_pos.mpr hb)

-- ============================================================================
-- Part II: Warped Centrifugal Expansion & 4D Liouville Potential
-- ============================================================================

/-- Exact algebraic expansion of the warped Schwarzschild centrifugal term
`(k - s f'(r))^2 / f(r)^2` for `f(r) = alpha * r * (1 - r^2 / (6 b^2))`,
`f'(r) = alpha * (1 - r^2 / (2 b^2))`, and `sigma = k / alpha - s`:
clearing `f(r)^2`, the exact difference from `sigma^2 / r^2 + (s*sigma + sigma^2/3) / b^2`
starts at `O(r^2)` (zero `1/r^2` and zero `O(1)` remainder). -/
theorem warped_centrifugal_exact_expansion
    (k s alpha r b : Rat) (halpha : alpha ≠ 0) (hr : r ≠ 0) (hb : b ≠ 0) :
    let sigma : Rat := k / alpha - s
    let f : Rat := alpha * r * (1 - r ^ 2 / (6 * b ^ 2))
    let fP : Rat := alpha * (1 - r ^ 2 / (2 * b ^ 2))
    let lead : Rat := sigma ^ 2 / r ^ 2 + (s * sigma + sigma ^ 2 / 3) / b ^ 2
    let remCoeff : Rat :=
      ((9 * s ^ 2 + 12 * s * sigma + 3 * sigma ^ 2) / (36 * b ^ 4) -
        (s * sigma + sigma ^ 2 / 3) * r ^ 2 / (36 * b ^ 6))
    (k - s * fP) ^ 2 = f ^ 2 * lead + alpha ^ 2 * r ^ 4 * remCoeff := by
  have hia : alpha⁻¹ * alpha = 1 := Rat.inv_mul_cancel alpha halpha
  have hir : r⁻¹ * r = 1 := Rat.inv_mul_cancel r hr
  have hib : b⁻¹ * b = 1 := Rat.inv_mul_cancel b hb
  have h2b2 : 2 * (b * b) ≠ 0 := by
    intro hz
    rcases Rat.mul_eq_zero.mp hz with h0 | h1
    · grind
    · rcases Rat.mul_eq_zero.mp h1 with hb0 | hb0 <;> exact hb hb0
  have h6b2 : 6 * (b * b) ≠ 0 := by
    intro hz
    rcases Rat.mul_eq_zero.mp hz with h0 | h1
    · grind
    · rcases Rat.mul_eq_zero.mp h1 with hb0 | hb0 <;> exact hb hb0
  have hr2 : r * r ≠ 0 := by
    intro hz; rcases Rat.mul_eq_zero.mp hz with h0 | h0 <;> exact hr h0
  have hb2 : b * b ≠ 0 := by
    intro hz; rcases Rat.mul_eq_zero.mp hz with h0 | h0 <;> exact hb h0
  have hb4 : b * b * b * b ≠ 0 := by
    intro hz
    rcases Rat.mul_eq_zero.mp hz with h1 | h0
    · rcases Rat.mul_eq_zero.mp h1 with h2 | h0'
      · rcases Rat.mul_eq_zero.mp h2 with h0'' | h0'' <;> exact hb h0''
      · exact hb h0'
    · exact hb h0
  have h36b4 : 36 * (b * b * b * b) ≠ 0 := by
    intro hz
    rcases Rat.mul_eq_zero.mp hz with h0 | h1
    · grind
    · exact hb4 h1
  have h36b6 : 36 * (b * b * b * b * b * b) ≠ 0 := by
    intro hz
    rcases Rat.mul_eq_zero.mp hz with h0 | h1
    · grind
    · rcases Rat.mul_eq_zero.mp h1 with h2 | h0'
      · rcases Rat.mul_eq_zero.mp h2 with h3 | h0''
        · exact hb4 h3
        · exact hb h0''
      · exact hb h0'
  have hi2b2 : (2 * (b * b))⁻¹ * (2 * (b * b)) = 1 := Rat.inv_mul_cancel _ h2b2
  have hi6b2 : (6 * (b * b))⁻¹ * (6 * (b * b)) = 1 := Rat.inv_mul_cancel _ h6b2
  have hir2 : (r * r)⁻¹ * (r * r) = 1 := Rat.inv_mul_cancel _ hr2
  have hib2 : (b * b)⁻¹ * (b * b) = 1 := Rat.inv_mul_cancel _ hb2
  have hi36b4 : (36 * (b * b * b * b))⁻¹ * (36 * (b * b * b * b)) = 1 := Rat.inv_mul_cancel _ h36b4
  have hi36b6 : (36 * (b * b * b * b * b * b))⁻¹ * (36 * (b * b * b * b * b * b)) = 1 := Rat.inv_mul_cancel _ h36b6
  have hpow4 : r ^ 4 = r * r * r * r := by
    rw [Rat.pow_succ, rat_cube]
  have hpow6 : b ^ 6 = b * b * b * b * b * b := by
    rw [Rat.pow_succ, Rat.pow_succ, Rat.pow_succ, rat_cube]
  have hpow4b : b ^ 4 = b * b * b * b := by
    rw [Rat.pow_succ, rat_cube]
  simp only [rat_sq, hpow4, hpow4b, hpow6, Rat.div_def]
  grind

/-- Exact quartic coefficient of `R_s^2 = b^2 + r^2/2 + r^4/(48 b^2) + O(r^6)`
from `R_s = b + r^2/(4 b) - r^4/(48 b^3)` (correcting the sign of the `r^4` term),
and the 4D Schwarzschild volume-element Liouville potential `V_L(0) = 2 / (3 b^2)`
from `g'/g = 1/r + 2 r / (3 b^2)`. -/
theorem schwarzschild_rs_sq_and_liouville_potential
    (r b : Rat) (hr : r ≠ 0) (hb : b ≠ 0) :
    let gRatio : Rat := 1 / r + 2 * r / (3 * b ^ 2)
    let gRatioP : Rat := -(1 / r ^ 2) + 2 / (3 * b ^ 2)
    (((1 : Rat) / 16 - (1 : Rat) / 24) = (1 : Rat) / 48) ∧
    (1 / 2 * gRatioP + 1 / 4 * gRatio ^ 2 =
      -(1 / (4 * r ^ 2)) + 2 / (3 * b ^ 2) + r ^ 2 / (9 * b ^ 4)) := by
  have hir : r⁻¹ * r = 1 := Rat.inv_mul_cancel r hr
  have hib : b⁻¹ * b = 1 := Rat.inv_mul_cancel b hb
  have hpow4b : b ^ 4 = b * b * b * b := by
    rw [Rat.pow_succ, rat_cube]
  refine ⟨by grind, ?_⟩
  simp only [rat_sq, hpow4b, Rat.div_def]
  grind

-- ============================================================================
-- Part III: Bessel Moments & Corrected Warped Krein-vs-Friedrichs a_4 Jump
-- ============================================================================

/-- Zeroth Bessel moment `M_0(nu) = nu`. -/
def besselM0 (nu : Rat) : Rat :=
  nu

/-- First Bessel moment `M_1(nu) = (2/3) * nu * (1 - nu^2)`. -/
def besselM1 (nu : Rat) : Rat :=
  ((2 : Rat) / 3) * nu * (1 - nu ^ 2)

/-- Corrected single-channel warped Schwarzschild Krein-minus-Friedrichs `a_4`
contribution: `E_0 * nu - s * sigma * nu - (2/3) * nu^3` (for `sigma^2 = nu^2`). -/
def deltaA4WarpedKrein (nu s sigma E0 : Rat) : Rat :=
  E0 * nu - s * sigma * nu - ((2 : Rat) / 3) * nu ^ 3

/-- Erroneous formula omitting the centrifugal curvature term:
`E_0 * nu - (1/3) * nu^3`. Retained strictly to certify the counterexample. -/
def buggyDeltaA4WarpedKrein (nu E0 : Rat) : Rat :=
  E0 * nu - ((1 : Rat) / 3) * nu ^ 3

/-- Exact assembly of the four warped single-channel contributions under
`sigma^2 = nu^2`:
- Intrinsic sphere curvature + endomorphism: `(1/3 + E_0) * M_0(nu)`
- Liouville potential: `-(2/3) * M_0(nu)`
- Sphere metric warping: `+(1/2) * M_1(nu) = +(1/3) * nu * (1 - nu^2)`
- Centrifugal curvature: `-M_0(nu) * (s * sigma + sigma^2 / 3)`
Their sum equals `E_0 * nu - s * sigma * nu - (2/3) * nu^3` identically, with
linear `O(nu)` coefficient `E_0` (exact cancellation `1/3 - 2/3 + 1/3 = 0`). -/
theorem deltaA4_warped_krein_exact
    (nu s sigma E0 r4 : Rat) (hsq : sigma ^ 2 = nu ^ 2) :
    let intrinsic : Rat := ((1 : Rat) / 3 + E0) * besselM0 nu
    let liouville : Rat := -((2 : Rat) / 3) * besselM0 nu
    let metricWarp : Rat := ((1 : Rat) / 2) * besselM1 nu
    let centrifugal : Rat := -(besselM0 nu) * (s * sigma + sigma ^ 2 / 3)
    (intrinsic + liouville + metricWarp + centrifugal =
      deltaA4WarpedKrein nu s sigma E0) ∧
    ((1 : Rat) / 3 - (2 : Rat) / 3 + (1 : Rat) / 3 = 0) ∧
    ((1 : Rat) / 3 - (2 : Rat) / 3 + (1 : Rat) / 3 + r4 / 6 + E0 = r4 / 6 + E0) := by
  refine ⟨?_, by grind, by grind⟩
  unfold besselM0 besselM1 deltaA4WarpedKrein
  have hsq' : sigma * sigma = nu * nu := by
    simpa [rat_sq] using hsq
  simp only [rat_sq, rat_cube, Rat.div_def]
  grind

/-- Linearized ghost Krein decoupling (`E_0 = 0`) and concrete finite-angle
counterexample refuting the buggy `E_0 * nu - (1/3) * nu^3` formula:
1. When `E_0 = 0` and `sigma^2 = nu^2`, `deltaA4WarpedKrein = nu * (-s*sigma - (2/3)*nu^2)`
   has zero linear `O(nu)` coefficient (and for `sigma = ±nu`, factors out `nu^2`).
2. At `nu = 1/2, s = 1, E_0 = 0`:
   - `sigma = +1/2` gives `-1/3`,
   - `sigma = -1/2` gives `+1/6`,
   - the buggy formula gives `-1/24` (refuted on both helicities). -/
theorem ghost_linear_decoupling_and_counterexample (nu s : Rat) :
    (deltaA4WarpedKrein nu s nu 0 = nu ^ 2 * (-s - ((2 : Rat) / 3) * nu)) ∧
    (deltaA4WarpedKrein nu s (-nu) 0 = nu ^ 2 * (s - ((2 : Rat) / 3) * nu)) ∧
    (deltaA4WarpedKrein ((1 : Rat) / 2) 1 ((1 : Rat) / 2) 0 = -(1 : Rat) / 3) ∧
    (deltaA4WarpedKrein ((1 : Rat) / 2) 1 (-(1 : Rat) / 2) 0 = (1 : Rat) / 6) ∧
    (buggyDeltaA4WarpedKrein ((1 : Rat) / 2) 0 = -(1 : Rat) / 24) ∧
    (deltaA4WarpedKrein ((1 : Rat) / 2) 1 ((1 : Rat) / 2) 0 ≠
      buggyDeltaA4WarpedKrein ((1 : Rat) / 2) 0) ∧
    (deltaA4WarpedKrein ((1 : Rat) / 2) 1 (-(1 : Rat) / 2) 0 ≠
      buggyDeltaA4WarpedKrein ((1 : Rat) / 2) 0) := by
  unfold deltaA4WarpedKrein buggyDeltaA4WarpedKrein
  simp only [rat_sq, rat_cube, Rat.div_def]
  grind

-- ============================================================================
-- Part IV: Absolute Sharp-Cone Friedrichs Cusp Theorem
-- ============================================================================

/-- First-order sharp-cone Friedrichs contribution per real component:
`K_{4,F}(s, E_0; d) = 1/45 - s^2/6 + E_0 * (1/6 - d * s / 2)`, where `d = +1` on
the deficit side (`alpha < 1`) and `d = -1` on the excess side (`alpha > 1`). -/
def k4FriedrichsChannel (s E0 d : Rat) : Rat :=
  (1 : Rat) / 45 - s ^ 2 / 6 + E0 * ((1 : Rat) / 6 - d * s / 2)

/-- Weighted 7-block gravity+ghost sum of `k4FriedrichsChannel`:
Ch.A (`2, s=2, E_0=-2`), Ch.B (`4, s=1, E_0=+1`), Ch.C (`2, s=0, E_0=-2`),
Ch.D traceless (`1, s=0, E_0=+4`), Ch.D pure trace (`1, s=0, E_0=0`),
cone ghosts (`-4, s=1, E_0=0`), and sphere ghosts (`-4, s=0, E_0=0`). -/
def totalK4Friedrichs (d : Rat) : Rat :=
  2 * k4FriedrichsChannel 2 (-2) d +
  4 * k4FriedrichsChannel 1 1 d +
  2 * k4FriedrichsChannel 0 (-2) d +
  1 * k4FriedrichsChannel 0 4 d +
  1 * k4FriedrichsChannel 0 0 d +
  (-4) * k4FriedrichsChannel 1 0 d +
  (-4) * k4FriedrichsChannel 0 0 d

/-- Exact absolute sharp-cone Friedrichs cusp theorem:
1. `totalK4Friedrichs d = 2 * d - 58 / 45` identically.
2. Deficit side (`d = +1`, `alpha < 1`): `32/45`.
3. Excess side (`d = -1`, `alpha > 1`): `-148/45`.
4. Excess-side smoothing-selected Ch.A (`+8`) and Ch.B (`-4`) Krein flips sum
   to `+4`, restoring `-148/45 + 4 = 32/45`.
5. Each channel's one-sided flip equals `k4FriedrichsChannel s E_0 (+1) - k4FriedrichsChannel s E_0 (-1) = -E_0 * s`. -/
theorem sharp_cone_friedrichs_cusp_theorem (s E0 d : Rat) :
    (totalK4Friedrichs d = 2 * d - (58 : Rat) / 45) ∧
    (totalK4Friedrichs 1 = (32 : Rat) / 45) ∧
    (totalK4Friedrichs (-1) = -(148 : Rat) / 45) ∧
    (k4FriedrichsChannel s E0 1 - k4FriedrichsChannel s E0 (-1) = -(E0 * s)) ∧
    ((2 : Rat) * (-((-2) * 2)) = 8 ∧
      (4 : Rat) * (-(1 * 1)) = -4 ∧
      totalK4Friedrichs (-1) + (8 + (-4)) = (32 : Rat) / 45) := by
  unfold totalK4Friedrichs k4FriedrichsChannel
  simp only [rat_sq, Rat.div_def]
  grind

-- ============================================================================
-- Part V: Signed n > 1 BRST L^2 vs. Friedrichs H^1 Form-Domain Obstruction
-- ============================================================================

/-- Replica-cover indicial index `nuTilde(n) = 1 - 1 / n` for `k = s = 1, alpha = n`. -/
def nuTilde (n : Rat) : Rat :=
  1 - 1 / n

/-- Action coefficient of `A_{1,1} = d_r - nuTilde / r` on power `r^p`. -/
def radialACoeff (p nuT : Rat) : Rat :=
  p - nuT

/-- Action coefficient of `B_{1,1} = -d_r - nuTilde / r` on power `r^p`. -/
def radialBCoeff (p nuT : Rat) : Rat :=
  -p - nuT

/-- Radial `L^2(r dr)` integrand exponent for `r^p`: `int_0^eps r * |r^p|^2 dr`. -/
def radialL2Exp (p : Rat) : Rat :=
  2 * p + 1

/-- Radial `H^1(r dr)` gradient integrand exponent for `r^p`: `int_0^eps r * |d_r r^p|^2 dr`. -/
def radialH1Exp (p : Rat) : Rat :=
  2 * (p - 1) + 1

/-- Signed `n > 1` indicial table and BRST `L^2` vs. Friedrichs `H^1` obstruction:
1. `nuTilde(n) = 1 - 1/n > 0`.
2. Friedrichs ghost `u_F = r^{nuTilde}` has `A_{1,1}` coeff `0`, `B_{1,1}` coeff
   `-2 * nuTilde < 0`, and `2 div(xi) = -B_{1,1} u_F` carries positive amplitude
   `+2 * nuTilde > 0` and radial exponent `-1/n`.
3. Its `L^2(r dr)` integrand exponent is `1 - 2/n > -1` (strictly `L^2` for all `n > 1`).
4. Yet its `H^1(r dr)` gradient exponent is `-1 - 2/n < -1` (strictly non-`H^1`,
   failing ordinary Friedrichs form-domain membership for ALL `n > 1`!).
5. The `k = 1, s = 0` metric Friedrichs exponent is `+1/n > 0` (strictly distinct
   from `-1/n < 0`) and lies in `H^1` (`2/n - 1 > -1`).
6. Unconditionally (independent of boundary conditions), the Krein ghost
   `u_K = r^{-nuTilde}` has `B_{1,1}` coeff `0` and Ch.A image exponent `-2 + 1/n`,
   whose `L^2(r dr)` exponent `-3 + 2/n < -1` fails `L^2` for EVERY `n > 1`. -/
theorem replica_brst_l2_vs_h1_obstruction {n : Rat} (hn : 1 < n) :
    let nuT := nuTilde n
    let pGhostImg := nuT - 1
    let pMetricF := 1 / n
    let pKreinChA := -nuT - 1
    (0 < nuT) ∧
    (radialACoeff nuT nuT = 0 ∧ radialBCoeff nuT nuT = -2 * nuT ∧ 0 < -radialBCoeff nuT nuT) ∧
    (pGhostImg = -(1 / n)) ∧
    (radialL2Exp pGhostImg = 1 - 2 / n ∧ -1 < radialL2Exp pGhostImg) ∧
    (radialH1Exp pGhostImg = -1 - 2 / n ∧ radialH1Exp pGhostImg < -1) ∧
    (pGhostImg < 0 ∧ 0 < pMetricF ∧ -1 < radialH1Exp pMetricF) ∧
    (radialBCoeff (-nuT) nuT = 0 ∧
      pKreinChA = -2 + 1 / n ∧
      radialL2Exp pKreinChA = -3 + 2 / n ∧
      radialL2Exp pKreinChA < -1) := by
  have hn_pos : 0 < n := by grind
  have hn_ne : n ≠ 0 := Rat.ne_of_gt hn_pos
  have hinv_pos : 0 < 1 / n := rat_div_pos (by grind) hn_pos
  have hinv_lt_one : 1 / n < 1 := by
    rw [Rat.div_def, Rat.one_mul]
    have hmul := Rat.mul_lt_mul_of_pos_right hn (Rat.inv_pos.mpr hn_pos)
    rw [Rat.one_mul, Rat.mul_inv_cancel n hn_ne] at hmul
    exact hmul
  have h2div_pos : 0 < 2 / n := rat_div_pos (by grind) hn_pos
  have h2div_lt_2 : 2 / n < 2 := by
    simp only [Rat.div_def]
    grind
  have hnu_pos : 0 < nuTilde n := by
    unfold nuTilde
    grind
  unfold nuTilde radialACoeff radialBCoeff radialL2Exp radialH1Exp
  refine ⟨by grind, ⟨by grind, by grind, by grind⟩, by grind,
    ⟨by simp only [Rat.div_def]; grind, by simp only [Rat.div_def]; grind⟩,
    ⟨by simp only [Rat.div_def]; grind, by simp only [Rat.div_def]; grind⟩,
    ⟨by grind, hinv_pos, by simp only [Rat.div_def]; grind⟩,
    ⟨by grind, by grind, by simp only [Rat.div_def]; grind,
      by simp only [Rat.div_def]; grind⟩⟩

/-- The `k = s = 2` irregular indicial index `nu_2(n) = 2 * (1 - 1 / n)` leaves the
Weyl limit-circle regime for every `n ≥ 2` (`nu_2(2) = 1`, `nu_2(n) ≥ 1`, and
`L^2` exponent `≤ -1`; strictly `< -1` for `n > 2`). -/
theorem susy_s2_irregular_limit_point_ge_two {n : Rat} (hn : 2 ≤ n) :
    let nu2 : Rat := 2 * (1 - 1 / n)
    (2 * (1 - (1 : Rat) / 2) = 1) ∧
    (1 ≤ nu2) ∧
    (radialL2Exp (-nu2) ≤ -1) ∧
    (2 < n → radialL2Exp (-nu2) < -1) := by
  have hn_pos : 0 < n := by grind
  have hn_ne : n ≠ 0 := Rat.ne_of_gt hn_pos
  have hinv_le : 1 / n ≤ (1 : Rat) / 2 := by
    apply Rat.le_of_mul_le_mul_right (c := 2 * n) _ (by grind)
    have h1 : (1 / n) * (2 * n) = 2 := by
      rw [Rat.div_def, Rat.one_mul]
      have h := Rat.inv_mul_cancel n hn_ne
      grind
    have h2 : ((1 : Rat) / 2) * (2 * n) = n := by
      simp only [Rat.div_def]
      grind
    rw [h1, h2]
    exact hn
  unfold radialL2Exp
  refine ⟨by grind, by grind, by grind, ?_⟩
  intro hgt
  have hinv_lt : 1 / n < (1 : Rat) / 2 := by
    apply Rat.lt_of_mul_lt_mul_right (c := 2 * n) _ (by grind)
    have h1 : (1 / n) * (2 * n) = 2 := by
      rw [Rat.div_def, Rat.one_mul]
      have h := Rat.inv_mul_cancel n hn_ne
      grind
    have h2 : ((1 : Rat) / 2) * (2 * n) = n := by
      simp only [Rat.div_def]
      grind
    rw [h1, h2]
    exact hgt
  grind

/-- Non-vanishing of the `k = 0` projected Ch.B boundary residual amplitude
`4 * nuTilde(n) > 0` for all `n > 1`. Note: conditional strictly on the `k = 0`
Ch.B boundary condition; uncomputed nonzero tangential-momentum boundary terms
remain untested. -/
theorem chB_k0_projected_residual_nonzero {n : Rat} (hn : 1 < n) :
    0 < 4 * nuTilde n ∧ 4 * nuTilde n ≠ 0 := by
  have h := (replica_brst_l2_vs_h1_obstruction hn).1
  grind

-- ============================================================================
-- Part VI: Coupled Ch.A Excised-Tube Boundary Counterexample & Ch.B Mode
-- ============================================================================

/-- Coupled Ch.A boundary residual `B_u = -(alpha * r / 2) * u' - alpha * u - v`. -/
def chABu (alpha r u uP v : Rat) : Rat :=
  -(alpha * r / 2) * uP - alpha * u - v

/-- Coupled Ch.A boundary residual `B_v = -(alpha * r / 2) * v' - alpha * v - u - c`. -/
def chABv (alpha r v vP u c : Rat) : Rat :=
  -(alpha * r / 2) * vP - alpha * v - u - c

/-- Missing coupled Ch.A transverse-trace boundary residual `B_c = -v`. -/
def chABc (v : Rat) : Rat :=
  -v

/-- Explicit coupled Ch.A excised-tube boundary counterexample:
for ANY pure-helicity ansatz `(v = -u, c = 0)` (and `v' = -u'`), the projected
pair satisfies `B_v = -B_u`, yet the third variational equation `B_c = 0` holds
iff `u = 0` — so EVERY nonzero amplitude `u ≠ 0` violates the coupled natural
boundary equation `B_c = 0`. -/
theorem chA_pure_helicity_violates_coupled_bc (alpha r u uP : Rat) :
    let v : Rat := -u
    let vP : Rat := -uP
    let c : Rat := 0
    (chABv alpha r v vP u c = -chABu alpha r u uP v) ∧
    (chABc v = 0 ↔ u = 0) ∧
    (u ≠ 0 → chABc v ≠ 0) := by
  unfold chABu chABv chABc
  refine ⟨by grind, by grind, ?_⟩
  intro hu hz
  exact hu (by grind)

/-- Opposite-helicity Ch.B decaying mode `u_-(r) = r^{-(1 + k/alpha)}` satisfies
both the projected boundary equation `u' + ((1 + k/alpha)/r) * u = 0` and the
flat radial zero-energy indicial equation `p^2 - (k/alpha + 1)^2 = 0`. -/
theorem chB_opposite_helicity_harmonic_mode (k alpha : Rat) :
    let p : Rat := -(1 + k / alpha)
    (p + (1 + k / alpha) = 0) ∧
    (p ^ 2 - (k / alpha + 1) ^ 2 = 0) := by
  simp only [rat_sq]
  grind

end WarpedKreinAndBrstDomains
