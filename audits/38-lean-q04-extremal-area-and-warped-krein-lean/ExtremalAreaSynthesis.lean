-- SPDX-License-Identifier: MIT
import ExtremalAreaSchurGauge
import WarpedKreinAndBrstDomains

/-! Core Lean 4.36.0 (Init-only) synthesis module for Q04 (C09 / T07):
1. Clean `ExtremalAreaAnalyticBridge` interface (modeled on `arXiv:2612.30255`
   App. F) separating continuum analytic hypotheses (invertible normal Jacobi
   operator, uniform off-diagonal heat-kernel moments, Ricci-flat ghost
   endomorphism, and smooth-bolt prescription) from machine-certified rational
   consequences, with an explicit non-vacuity witness on Euclidean Schwarzschild
   (`chi = 2`).
2. Master Q04 `v0.13.0` Synthesis Theorem
   (`q04_extremal_area_and_warped_krein_master_synthesis`) uniting two-parameter
   gauge invariance, conditional `122/45` bare extremal-area accounting, the
   exact residual `+2` target, corrected warped Krein jump & linear ghost
   decoupling, absolute sharp-cone Friedrichs cusp (`32/45` vs. `-148/45`),
   signed `n > 1` BRST `H^1` form-domain obstruction, coupled Ch.A tube
   boundary counterexample, exact `S^2` CKV zero-mode count, and the blind Sen
   fixed-mass identity.

Scope: Lean certifies exact rational identities, order inequalities, and
conditional implications over the named hypotheses. It does NOT certify a
closed physical derivation of the remaining closure target
(`X_unresolved(1) - X_unresolved'(1) = +2`, or `X_remaining(1) = 0` and
`X_remaining'(1) = -4` with unchanged smooth baseline), uniqueness of `122/45`,
regulator equivalence, or full BRST/Lopatinskii-Shapiro well-posedness.
-/

namespace ExtremalAreaSynthesis

open ExtremalAreaSchurGauge
open WarpedKreinAndBrstDomains

-- ============================================================================
-- Part I: Analytic-vs-Algebraic Bridge Interface (arXiv:2612.30255 App. F)
-- ============================================================================

/-- Explicit interface separating continuum smooth-bolt analytic hypotheses
from exact rational heat-kernel and gauge-invariance bookkeeping. Every
continuum input (strict positivity of the lowest normal Jacobi eigenvalue,
which excludes flat `T^2` translation zero modes; coincident moments `1/3` and
`2/3`; Ricci-flat bolt baseline; and `E_0^{gh} = 0` linear-order ghost
decoupling) is explicitly fielded rather than proved inside Lean. -/
structure ExtremalAreaAnalyticBridge where
  chi : Rat
  radius : Rat
  radius_ne_zero : radius ≠ 0
  jacobiLowestEig : Rat
  jacobiLowestEig_eq : jacobiLowestEig = jacobiEig 0 radius
  dK4FrozenAlpha : Rat
  dK4EmbAlpha : Rat
  dK4FrozenAlpha_eq : dK4FrozenAlpha = -chi
  dK4EmbAlpha_eq : dK4EmbAlpha = chi
  c1EmbMoment0 : Rat
  c1EmbMoment1 : Rat
  c1Emb_moments : c1EmbMoment0 = (1 : Rat) / 3 ∧ c1EmbMoment1 = (2 : Rat) / 3
  k4Bare : Rat
  k4Bare_eq : k4Bare = ((106 : Rat) / 45) * chi
  deltaK4Frozen : Rat
  deltaK4Frozen_eq : deltaK4Frozen = -2 * chi
  deltaK4Emb : Rat
  deltaK4Emb_eq : deltaK4Emb = chi * (c1EmbMoment0 + c1EmbMoment1)
  ghostE0 : Rat
  ghostE0_zero : ghostE0 = 0

/-- Conditional consequences of any `ExtremalAreaAnalyticBridge` instance:
strictly positive lowest normal Jacobi eigenvalue, exact `alpha_gf` logarithmic
gauge cancellation, `c_1^{emb} = 1` and `Delta K_4^{emb} = +chi`, bare
extremal-area accounting `K_4^{ext,bare} = (61/45) * chi`, and universal
`O(nu^2)` linear ghost Krein decoupling on both helicity branches (`sigma = ±nu`). -/
theorem extremalBridge_consequences (B : ExtremalAreaAnalyticBridge) :
    (0 < B.jacobiLowestEig) ∧
    (B.dK4FrozenAlpha + B.dK4EmbAlpha = 0) ∧
    (B.c1EmbMoment0 + B.c1EmbMoment1 = 1) ∧
    (B.deltaK4Emb = B.chi) ∧
    (B.k4Bare + B.deltaK4Frozen + B.deltaK4Emb = ((61 : Rat) / 45) * B.chi) ∧
    ((∀ nu s : Rat,
        deltaA4WarpedKrein nu s nu B.ghostE0 = nu ^ 2 * (-s - ((2 : Rat) / 3) * nu) ∧
        deltaA4WarpedKrein nu s (-nu) B.ghostE0 = nu ^ 2 * (s - ((2 : Rat) / 3) * nu)) ∧
      B.ghostE0 = 0) := by
  have hjpos : 0 < B.jacobiLowestEig := by
    rw [B.jacobiLowestEig_eq]
    exact (jacobi_eig_schwarzschild_pos (L := 0) (b := B.radius) (by grind) B.radius_ne_zero).2
  have hgauge : B.dK4FrozenAlpha + B.dK4EmbAlpha = 0 := by
    rw [B.dK4FrozenAlpha_eq, B.dK4EmbAlpha_eq]
    grind
  have hc1 : B.c1EmbMoment0 + B.c1EmbMoment1 = 1 := by
    rw [B.c1Emb_moments.1, B.c1Emb_moments.2]
    grind
  have hemb : B.deltaK4Emb = B.chi := by
    rw [B.deltaK4Emb_eq, hc1]
    grind
  have hk4 : B.k4Bare + B.deltaK4Frozen + B.deltaK4Emb = ((61 : Rat) / 45) * B.chi := by
    rw [B.k4Bare_eq, B.deltaK4Frozen_eq, hemb]
    grind
  have hgh :
      (∀ nu s : Rat,
        deltaA4WarpedKrein nu s nu B.ghostE0 = nu ^ 2 * (-s - ((2 : Rat) / 3) * nu) ∧
        deltaA4WarpedKrein nu s (-nu) B.ghostE0 = nu ^ 2 * (s - ((2 : Rat) / 3) * nu)) ∧
      B.ghostE0 = 0 := by
    refine ⟨?_, B.ghostE0_zero⟩
    intro nu s
    rw [B.ghostE0_zero]
    have hg := ghost_linear_decoupling_and_counterexample nu s
    exact ⟨hg.1, hg.2.1⟩
  exact ⟨hjpos, hgauge, hc1, hemb, hk4, hgh⟩

/-- Non-vacuity witness: Euclidean Schwarzschild `S^2` bolt (`chi = 2`, `b = 1`),
reproducing `-2 + 2 = 0`, `Delta K_4^{emb} = +2`, and `K_4^{ext,bare} = 122/45`
under the specified smooth-bolt prescription. -/
def schwarzschildExtremalBridgeWitness : ExtremalAreaAnalyticBridge where
  chi := 2
  radius := 1
  radius_ne_zero := by grind
  jacobiLowestEig := 1
  jacobiLowestEig_eq := by
    unfold jacobiEig
    simp only [Rat.pow_succ, Rat.pow_zero, Rat.div_def]
    grind
  dK4FrozenAlpha := -2
  dK4EmbAlpha := 2
  dK4FrozenAlpha_eq := rfl
  dK4EmbAlpha_eq := rfl
  c1EmbMoment0 := (1 : Rat) / 3
  c1EmbMoment1 := (2 : Rat) / 3
  c1Emb_moments := ⟨rfl, rfl⟩
  k4Bare := (212 : Rat) / 45
  k4Bare_eq := by grind
  deltaK4Frozen := -4
  deltaK4Frozen_eq := by grind
  deltaK4Emb := 2
  deltaK4Emb_eq := by grind
  ghostE0 := 0
  ghostE0_zero := rfl

/-- Instantiation check confirming that `schwarzschildExtremalBridgeWitness`
yields `K_4^{ext,bare} = 122/45`, `dK4Frozen + dK4Emb = 0`, and `deltaK4Emb = 2`. -/
theorem schwarzschild_witness_yields_122_45 :
    0 < schwarzschildExtremalBridgeWitness.jacobiLowestEig ∧
    schwarzschildExtremalBridgeWitness.dK4FrozenAlpha +
      schwarzschildExtremalBridgeWitness.dK4EmbAlpha = 0 ∧
    schwarzschildExtremalBridgeWitness.deltaK4Emb = 2 ∧
    schwarzschildExtremalBridgeWitness.k4Bare +
      schwarzschildExtremalBridgeWitness.deltaK4Frozen +
      schwarzschildExtremalBridgeWitness.deltaK4Emb = (122 : Rat) / 45 := by
  have hc := extremalBridge_consequences schwarzschildExtremalBridgeWitness
  refine ⟨hc.1, hc.2.1, hc.2.2.2.1, ?_⟩
  rw [hc.2.2.2.2.1]
  change ((61 : Rat) / 45) * 2 = (122 : Rat) / 45
  grind

-- ============================================================================
-- Part II: Master Q04 v0.13.0 Synthesis Theorem
-- ============================================================================

/-- Master Q04 (`C09 / T07`, `v0.13.0`) formal synthesis theorem uniting:
1. Two-parameter logarithmic gauge cancellation (`-2 + 2 = 0` for `alpha_gf`,
   `+(16/3) lambda^2 - (16/3) lambda^2 = 0` for `G_beta` with `beta ≠ 1/2`).
2. Coincident heat-kernel moment sum (`1/3 + 2/3 = 1`) and conditional bare
   extremal-area accounting (`212/45 - 4 + 2 = 122/45`, `c_M = 61/45`).
3. Exact residual target (`X_unresolved(1) - X_unresolved'(1) = +2` to restore
   `212/45`; `X_unresolved'(1) = -2 ∧ X_unresolved(1) = 0` for simultaneous
   flatness and unchanged smooth `n = 1` baseline).
4. Corrected warped Krein jump (`E_0 nu - s sigma nu - (2/3) nu^3`), linear
   ghost decoupling (`1/3 - 2/3 + 1/3 = 0`, `E_0 = 0`), and finite-angle
   counterexample (`-1/3` and `+1/6` vs. buggy `-1/24` at `nu = 1/2, s = 1`).
5. Absolute sharp-cone Friedrichs cusp (`32/45` deficit, `-148/45` excess,
   `+8 - 4 = +4` excess-side smoothing restoration).
6. Signed `n > 1` BRST `L^2` (`1 - 2/n > -1`) vs. Friedrichs `H^1`
   (`-1 - 2/n < -1`) obstruction and unconditional Krein Ch.A non-`L^2` image
   (`-3 + 2/n < -1`).
7. Explicit coupled Ch.A excised-tube boundary counterexample (`B_c = 0 ↔ u = 0`).
8. Exact `S^2` CKV zero-mode count (`8/3 - 6 = -10/3`).
9. Blind Sen fixed-mass identity (`a` cancels identically, leaving `m_p / (2 m_1)`). -/
theorem q04_extremal_area_and_warped_krein_master_synthesis :
    ((-(2 : Rat)) + 2 = 0 ∧
      ∀ beta : Rat, beta ≠ (1 : Rat) / 2 →
        deltaK4BetaFrozen beta + deltaK4BetaEmb beta = 0) ∧
    (((1 : Rat) / 3 + (2 : Rat) / 3 = 1) ∧
      ((212 : Rat) / 45 - 4 + 2 = (122 : Rat) / 45) ∧
      ((122 : Rat) / 45 / 2 = (61 : Rat) / 45)) ∧
    (∀ xVal xPrime : Rat,
      (((122 : Rat) / 45 + (xVal - xPrime) = (212 : Rat) / 45) ↔ xVal - xPrime = 2) ∧
      ((xVal = 0 ∧ (212 : Rat) / 45 - (32 : Rat) / 45 + (-2 + xPrime) = 0) ↔
        (xPrime = -2 ∧ xVal = 0))) ∧
    ((∀ nu s sigma E0 : Rat, sigma ^ 2 = nu ^ 2 →
        ((1 : Rat) / 3 + E0) * besselM0 nu +
          (-((2 : Rat) / 3) * besselM0 nu) +
          (((1 : Rat) / 2) * besselM1 nu) +
          (-(besselM0 nu) * (s * sigma + sigma ^ 2 / 3)) =
          deltaA4WarpedKrein nu s sigma E0) ∧
      ((1 : Rat) / 3 - (2 : Rat) / 3 + (1 : Rat) / 3 = 0) ∧
      (∀ nu s : Rat,
        deltaA4WarpedKrein nu s nu 0 = nu ^ 2 * (-s - ((2 : Rat) / 3) * nu) ∧
        deltaA4WarpedKrein nu s (-nu) 0 = nu ^ 2 * (s - ((2 : Rat) / 3) * nu)) ∧
      deltaA4WarpedKrein ((1 : Rat) / 2) 1 ((1 : Rat) / 2) 0 = -(1 : Rat) / 3 ∧
      deltaA4WarpedKrein ((1 : Rat) / 2) 1 (-(1 : Rat) / 2) 0 = (1 : Rat) / 6 ∧
      buggyDeltaA4WarpedKrein ((1 : Rat) / 2) 0 = -(1 : Rat) / 24) ∧
    (totalK4Friedrichs 1 = (32 : Rat) / 45 ∧
      totalK4Friedrichs (-1) = -(148 : Rat) / 45 ∧
      totalK4Friedrichs (-1) + (8 + (-4)) = (32 : Rat) / 45) ∧
    (∀ n : Rat, 1 < n →
      -1 < radialL2Exp (nuTilde n - 1) ∧
      radialH1Exp (nuTilde n - 1) < -1 ∧
      radialL2Exp (-nuTilde n - 1) < -1) ∧
    (∀ u : Rat, chABc (-u) = 0 ↔ u = 0) ∧
    ((8 : Rat) / 3 - 6 = -(10 : Rat) / 3) ∧
    (∀ logZ1 sM mp a m1 : Rat, m1 ≠ 0 →
      senReplicaEntropy logZ1 (sM + a / (2 * m1)) mp a m1 =
        logZ1 + sM + mp / (2 * m1)) := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · refine ⟨(alpha_gf_gauge_cancellation 2).2.1, ?_⟩
    intro beta hbeta
    exact (two_parameter_gauge_cancellation beta hbeta).2.1
  · have hm := emb_heat_kernel_moment_assembly 2
    have hc := conditional_extremal_area_122_45 2
    have hcM : (122 : Rat) / 45 / 2 = (61 : Rat) / 45 := by
      rw [← hc.2.1]
      exact hc.2.2.2.2.2.2.2
    exact ⟨hm.1, hc.2.1, hcM⟩
  · intro xVal xPrime
    have hr := extremal_area_residual_target xVal xPrime
    exact ⟨hr.1, by simpa [Rat.zero_add] using hr.2.2.1⟩
  · refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩
    · intro nu s sigma E0 hsq
      exact (deltaA4_warped_krein_exact nu s sigma E0 0 hsq).1
    · exact (deltaA4_warped_krein_exact 0 1 0 0 0 (by grind)).2.1
    · intro nu s
      have hg := ghost_linear_decoupling_and_counterexample nu s
      exact ⟨hg.1, hg.2.1⟩
    · exact (ghost_linear_decoupling_and_counterexample 0 1).2.2.1
    · exact (ghost_linear_decoupling_and_counterexample 0 1).2.2.2.1
    · exact (ghost_linear_decoupling_and_counterexample 0 1).2.2.2.2.1
  · have hf := sharp_cone_friedrichs_cusp_theorem 0 0 1
    exact ⟨hf.2.1, hf.2.2.1, hf.2.2.2.2.2.2⟩
  · intro n hn
    rcases replica_brst_l2_vs_h1_obstruction hn with ⟨_, _, _, ⟨_, hL2⟩, ⟨_, hH1⟩, _, ⟨_, _, _, hK⟩⟩
    exact ⟨hL2, hH1, hK⟩
  · intro u
    exact (chA_pure_helicity_violates_coupled_bc 1 1 u 0).2.1
  · exact (ckv_s2_zero_modes_and_primed_a2).2.2.2.1
  · intro logZ1 sM mp a m1 hm1
    exact (sen_fixed_mass_blind_and_mp_countertest logZ1 sM mp a 0 0 m1 hm1).1

end ExtremalAreaSynthesis
