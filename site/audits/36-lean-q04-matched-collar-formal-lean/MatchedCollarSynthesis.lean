-- SPDX-License-Identifier: MIT
import IndicialLimitCircle
import CollarHeatKernelBookkeeping

/-! Core Lean 4.36.0 (Init-only) synthesis module for Q04 (C09 / A09):
1. Explicit Analytic-vs-Algebraic Boundary Interface (`MatchedCollarAnalyticBridge`),
   modeled on arXiv:2612.30255 Appendix F, cleanly separating analytic PDE /
   spectral-geometry hypotheses from machine-certified algebraic/indicial theorems,
   with explicit non-vacuity witness instances on both orbifolds and replica covers.
2. Unified completed-square pointwise integrand identity and channel sign
   dichotomy (`completed_square_integrand_identity`,
   `completed_square_channel_sign_dichotomy`) for arbitrary `(s, c, phi, phiP,
   phiPP, u, uP : Rat)` (`phi ≠ 0`), proving `s^2 - c^2 = 0` on every
   SUSY-protected channel (`|c| = |s|`) and `s^2 - c^2 < 0` (`-4` on bare
   `O_EH + O_gf` Ch.C, `-12` on `Delta_L` Ch.A) on every non-SUSY channel
   `c > |s|`.
3. Exact integrated excess-potential sign dichotomy for non-SUSY channels (`c_curv > |s|`),
   proving strict repulsivity on orbifolds (`alpha < 1`) vs. strict attractivity on
   replica covers (`alpha > 1`) vs. exact vanishing on brane-stabilized SUSY channels.
4. End-to-end Master Q04 Synthesis Theorem (`q04_matched_collar_master_synthesis`)
   combining the indicial limit-circle classification, SUSY Krein/Friedrichs flip,
   anomaly conservation, 2D `C_alpha x R^2` unification table, and 4D `K_4 / c_M`
   parametric dichotomy into one kernel-verified theorem.

Scope: Lean certifies exact rational bookkeeping and conditional algebraic
implications. Continuum PDE/spectral realization (regular positive smooth
profile, asymptotic derivative control for semiboundedness, essential-spectrum
threshold, self-adjoint Friedrichs/Krein domain convergence, BRST domain
preservation beyond Ch.A, warped 4D Schwarzschild ghost tip contributions,
edge/embedding determinants, and full warped operator spectral lower bounds)
remains a separate analytic obligation.
-/

namespace MatchedCollarSynthesis

open IndicialLimitCircle
open CollarHeatKernelBookkeeping

-- ============================================================================
-- Part I: Non-SUSY Collar Potential Sign & Instability Dichotomy
-- ============================================================================

/-- Integrated excess collar potential `(c_curv - |s|)_+ * (1 - alpha)` derived from
Gauss-Bonnet `int_0^infty K_delta f_delta dr = 1 - alpha`. -/
def integratedExcessPotential (ch : ChannelSpec) (alpha : Rat) : Rat :=
  (channelNonSusyExcess ch : Rat) * (1 - alpha)

/-- Exact sign dichotomy of the integrated non-SUSY collar potential across `alpha = 1`:
for any channel with `c_curv > |s|` (e.g. `Delta_L` Ch.A or bare `O_EH + O_gf` Ch.C):
- Orbifold (`alpha < 1`, `int K = 1 - alpha > 0`): strictly positive (repulsive excess).
- Smooth (`alpha = 1`): identically zero.
- Replica cover (`alpha > 1`, `int K = 1 - alpha < 0`): strictly negative (attractive
  `delta^{-2}` collar potential well driving negative eigenvalues). -/
theorem nonSusy_collar_potential_sign_dichotomy (ch : ChannelSpec)
    (hex : (ch.absSpin : Int) < ch.cCurv) (alpha : Rat) :
    (alpha < 1 → 0 < integratedExcessPotential ch alpha) ∧
    (alpha = 1 → integratedExcessPotential ch alpha = 0) ∧
    (1 < alpha → integratedExcessPotential ch alpha < 0) := by
  have hex_pos : (0 : Rat) < (channelNonSusyExcess ch : Rat) := by
    unfold channelNonSusyExcess
    rw [ite_eq_left hex]
    have hsub : (0 : Int) < ch.cCurv - (ch.absSpin : Int) := by omega
    exact Rat.intCast_lt_intCast.mpr hsub
  refine ⟨?_, ?_, ?_⟩
  · intro hlt
    unfold integratedExcessPotential
    have h1 : (0 : Rat) < 1 - alpha := by grind
    exact Rat.mul_pos hex_pos h1
  · intro heq
    subst heq
    unfold integratedExcessPotential
    grind
  · intro hgt
    unfold integratedExcessPotential
    have h1 : (0 : Rat) < alpha - 1 := by grind
    have hp := Rat.mul_pos hex_pos h1
    grind

/-- Exact cancellation of the excess collar potential on every SUSY-protected channel
(including all 6 channels of `braneStabilizedOp`) for EVERY cone angle `alpha`. -/
theorem susy_channel_zero_excess_potential (ch : ChannelSpec)
    (hsusy : channelIsSusyProtected ch) (alpha : Rat) :
    integratedExcessPotential ch alpha = 0 := by
  unfold integratedExcessPotential
  rw [susy_protected_implies_zero_excess ch hsusy]
  grind

/-- Concrete instantiation: on any replica cover `alpha > 1`, `Delta_L` Ch.A and bare
`O_EH + O_gf` Ch.C each carry an identical strictly negative integrated excess potential
`2 * (1 - alpha) < 0`, whereas `braneStabilizedOp` has identically zero excess potential
on both Ch.A and Ch.C. -/
theorem replica_cover_excess_potential_comparison {alpha : Rat} (hgt : 1 < alpha) :
    integratedExcessPotential lichnerowiczOp.chA alpha < 0 ∧
    integratedExcessPotential offShellEhGfOp.chC alpha < 0 ∧
    integratedExcessPotential lichnerowiczOp.chA alpha =
      integratedExcessPotential offShellEhGfOp.chC alpha ∧
    integratedExcessPotential braneStabilizedOp.chA alpha = 0 ∧
    integratedExcessPotential braneStabilizedOp.chC alpha = 0 := by
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · exact ((nonSusy_collar_potential_sign_dichotomy lichnerowiczOp.chA (by decide) alpha).2.2 hgt)
  · exact ((nonSusy_collar_potential_sign_dichotomy offShellEhGfOp.chC (by decide) alpha).2.2 hgt)
  · unfold integratedExcessPotential channelNonSusyExcess lichnerowiczOp offShellEhGfOp
    grind
  · exact susy_channel_zero_excess_potential braneStabilizedOp.chA (Or.inl rfl) alpha
  · exact susy_channel_zero_excess_potential braneStabilizedOp.chC (Or.inl rfl) alpha

private theorem rat_sq (x : Rat) : x ^ 2 = x * x := by
  rw [Rat.pow_succ, Rat.pow_succ, Rat.pow_zero, Rat.one_mul]

/-- Unified completed-square pointwise integrand identity for the smoothed-cone
radial quadratic form at `k = s`, valid for arbitrary rational values
`(s, c, phi, phiP, phiPP, u, uP)` with `phi ≠ 0`:
`phi * uP^2 + ((s - s * phiP)^2 / phi) * u^2 - c * phiPP * u^2
  = phi * (uP + c * ((phiP - 1) / phi) * u)^2
    + (s^2 - c^2) * (((phiP - 1)^2) / phi) * u^2
    + (-c * (phiPP * u^2 + 2 * (phiP - 1) * u * uP))`.
The final term is the exact algebraic total derivative
`-c * d/drho ((Phi' - 1) * u^2)`, eliminating any global curvature-sign
hypothesis (`K_Phi <= 0`) on compactly supported regular trial functions.

Analytic caveat: promoting this pointwise identity to a discrete negative
eigenvalue requires separate continuum hypotheses (regular positive smooth
profile `Phi`, `Phi = alpha * rho + O(1)` with `alpha > 1`, asymptotic
derivative control such as `Phi' = O(1)` to ensure semiboundedness and
nonnegative essential-spectrum threshold, and the regular Friedrichs form
domain). Variational Rayleigh-Ritz yields only an upper bound
`lambda_min(H_delta) <= -mu_trial / delta^2`, not an asymptotic equality for
the full warped 4D operator. -/
theorem completed_square_integrand_identity
    (s c phi phiP phiPP u uP : Rat) (hphi : phi ≠ 0) :
    phi * uP ^ 2 + ((s - s * phiP) ^ 2 / phi) * u ^ 2 - c * phiPP * u ^ 2 =
      phi * (uP + c * ((phiP - 1) / phi) * u) ^ 2 +
        (s ^ 2 - c ^ 2) * (((phiP - 1) ^ 2) / phi) * u ^ 2 +
        (-c * (phiPP * u ^ 2 + 2 * (phiP - 1) * u * uP)) := by
  have hinv : phi⁻¹ * phi = 1 := Rat.inv_mul_cancel phi hphi
  simp only [rat_sq, Rat.div_def]
  grind

/-- Exact completed-square channel sign dichotomy:
1. For arbitrary rationals `(s, c)` with `|c| = |s|`, `s^2 - c^2 = 0` (exact
   nonnegativity of the completed-square quadratic form), and for every
   `c > |s|`, `s^2 - c^2 < 0` (strictly negative excess coefficient).
2. For every `ChannelSpec`, `channelIsSusyProtected ch` implies
   `s^2 - c^2 = 0`, while `(ch.absSpin : Int) < ch.cCurv` implies
   `s^2 - c^2 < 0`.
3. Concrete values: `s^2 - c^2 = -4` for bare `O_EH + O_gf` Ch.C (`s = 0, c = 2`)
   and `s^2 - c^2 = -12` for pure Lichnerowicz `Delta_L` Ch.A (`s = 2, c = 4`). -/
theorem completed_square_channel_sign_dichotomy (ch : ChannelSpec) :
    (∀ s c : Rat, ratAbs c = ratAbs s → s ^ 2 - c ^ 2 = 0) ∧
    (∀ s c : Rat, ratAbs s < c → s ^ 2 - c ^ 2 < 0) ∧
    (channelIsSusyProtected ch → (ch.absSpin : Rat) ^ 2 - (ch.cCurv : Rat) ^ 2 = 0) ∧
    ((ch.absSpin : Int) < ch.cCurv → (ch.absSpin : Rat) ^ 2 - (ch.cCurv : Rat) ^ 2 < 0) ∧
    ((offShellEhGfOp.chC.absSpin : Rat) ^ 2 - (offShellEhGfOp.chC.cCurv : Rat) ^ 2 = -4) ∧
    ((lichnerowiczOp.chA.absSpin : Rat) ^ 2 - (lichnerowiczOp.chA.cCurv : Rat) ^ 2 = -12) := by
  have habs_sq : ∀ x : Rat, ratAbs x * ratAbs x = x * x := by
    intro x
    unfold ratAbs
    split <;> grind
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩
  · intro s c heq
    rw [rat_sq s, rat_sq c, ← habs_sq s, ← habs_sq c, heq]
    grind
  · intro s c hlt
    rw [rat_sq s, rat_sq c, ← habs_sq s]
    have hs_nonneg : 0 ≤ ratAbs s := by
      unfold ratAbs
      split <;> grind
    have hdiff_pos : 0 < c - ratAbs s := by grind
    have hsum_pos : 0 < c + ratAbs s := by grind
    have hprod : 0 < (c - ratAbs s) * (c + ratAbs s) := Rat.mul_pos hdiff_pos hsum_pos
    grind
  · intro hsusy
    rw [rat_sq, rat_sq]
    rcases hsusy with hpos | hneg
    · rw [hpos, Rat.intCast_natCast]
      grind
    · rw [hneg, Rat.intCast_neg, Rat.intCast_natCast]
      grind
  · intro hex
    rw [rat_sq, rat_sq]
    have hs_nonneg : (0 : Rat) ≤ (ch.absSpin : Rat) := Rat.natCast_nonneg
    have hlt : (ch.absSpin : Rat) < (ch.cCurv : Rat) := by
      have hi : ((ch.absSpin : Int) : Rat) < (ch.cCurv : Rat) := Rat.intCast_lt_intCast.mpr hex
      simpa [Rat.intCast_natCast] using hi
    have hdiff_pos : (0 : Rat) < (ch.cCurv : Rat) - (ch.absSpin : Rat) := by grind
    have hsum_pos : (0 : Rat) < (ch.cCurv : Rat) + (ch.absSpin : Rat) := by grind
    have hprod : 0 < ((ch.cCurv : Rat) - (ch.absSpin : Rat)) *
        ((ch.cCurv : Rat) + (ch.absSpin : Rat)) := Rat.mul_pos hdiff_pos hsum_pos
    grind
  · simp only [rat_sq, offShellEhGfOp]
    grind
  · simp only [rat_sq, lichnerowiczOp]
    grind

-- ============================================================================
-- Part II: Analytic-vs-Algebraic Boundary Interface (arXiv:2612.30255 App. F)
-- ============================================================================

/-- Explicit interface separating analytic spectral-geometry hypotheses on a smooth
collar family `f_delta(r) = delta * Phi(r / delta)` from the machine-proved algebraic
bookkeeping. Every analytic hypothesis (`gaussBonnet_eq`, `ghost_selection_matches`,
`a2CrossTerm_eq`, and the operator's limit-circle membership) is explicitly fielded
rather than derived inside Lean, and certified non-vacuous below. -/
structure MatchedCollarAnalyticBridge where
  alpha : Rat
  alpha_pos : 0 < alpha
  op : GravityOperatorSpec
  gaussBonnetIntegral : Rat
  gaussBonnet_eq : gaussBonnetIntegral = 1 - alpha
  ghost_couplings : op.ghCone.cCurv = -1 ∧ op.ghTrans.cCurv = 0
  ghost_in_limit_circle : InLimitCircle 1 1 alpha
  selectedGhostExt : BoundaryExtension
  ghost_selection_matches : selectedGhostExt = selectSusyExtension .minusSpin 1 alpha
  background : BackgroundChannelFactor
  a2CrossTerm : Rat
  a2CrossTerm_eq : a2CrossTerm = deltaA2Over16Pi2 background

/-- Any orbifold instance (`0 < alpha < 1`) of `MatchedCollarAnalyticBridge` necessarily
has `alpha > 1/2`, positive Gauss-Bonnet integral, Krein boundary extension on the cone
vector ghost (`D_gh`), and exact `-4` 2D ghost Krein jump. -/
theorem analyticBridge_orbifold_consequences (B : MatchedCollarAnalyticBridge)
    (hlt : B.alpha < 1) :
    (1 : Rat) / 2 < B.alpha ∧
    0 < B.gaussBonnetIntegral ∧
    B.selectedGhostExt = .krein ∧
    ghostSectorSlope B.op channelMatchedCollarOrbifoldSlope -
      ghostSectorSlope B.op channelFriedrichsSlope = -4 := by
  have hhalf : (1 : Rat) / 2 < B.alpha :=
    (susy_s1_limit_circle_iff B.alpha_pos).mp B.ghost_in_limit_circle
  have hgb : 0 < B.gaussBonnetIntegral := by
    rw [B.gaussBonnet_eq]
    grind
  have hflip := susy_extension_flip_across_one (s := 1) (by omega) B.alpha_pos B.ghost_in_limit_circle
  have hext : B.selectedGhostExt = .krein := by
    rw [B.ghost_selection_matches]
    exact (hflip.1 hlt).1
  have hjump := (unification_2d_ghost_krein_jump B.op B.ghost_couplings.1 B.ghost_couplings.2).2.2
  exact ⟨hhalf, hgb, hext, hjump⟩

/-- Any replica-cover instance (`alpha > 1`) of `MatchedCollarAnalyticBridge` necessarily
has negative Gauss-Bonnet integral, Friedrichs boundary extension on the cone vector ghost,
and strictly non-normalizable Fursaev-Miele dipole (`2 / alpha - 3 < -1`, limit-point). -/
theorem analyticBridge_replica_consequences (B : MatchedCollarAnalyticBridge)
    (hgt : 1 < B.alpha) :
    B.gaussBonnetIntegral < 0 ∧
    B.selectedGhostExt = .friedrichs ∧
    fmDipoleL2Exponent B.alpha ≤ -1 ∧
    InLimitPoint 1 2 B.alpha := by
  have hgb : B.gaussBonnetIntegral < 0 := by
    rw [B.gaussBonnet_eq]
    grind
  have hflip := susy_extension_flip_across_one (s := 1) (by omega) B.alpha_pos B.ghost_in_limit_circle
  have hext : B.selectedGhostExt = .friedrichs := by
    rw [B.ghost_selection_matches]
    exact (hflip.2.2 hgt).1
  have hfm := fm_dipole_fails_ge_one (Rat.le_of_lt hgt)
  exact ⟨hgb, hext, hfm.1, hfm.2⟩

/-- Non-vacuity witness 1: Orbifold (`alpha = 3/4`) matched collar on 4D Ricci-flat
Schwarzschild with `offShellEhGfOp` (`Delta K_4 = -4`). -/
def orbifoldSchwarzschildBridgeWitness : MatchedCollarAnalyticBridge where
  alpha := (3 : Rat) / 4
  alpha_pos := by grind
  op := offShellEhGfOp
  gaussBonnetIntegral := (1 : Rat) / 4
  gaussBonnet_eq := by grind
  ghost_couplings := ⟨rfl, rfl⟩
  ghost_in_limit_circle := by
    rw [susy_s1_limit_circle_iff (by grind)]
    grind
  selectedGhostExt := .krein
  ghost_selection_matches := by
    have hlc : InLimitCircle 1 1 ((3 : Rat) / 4) := by
      rw [susy_s1_limit_circle_iff (by grind)]
      grind
    have h := (susy_extension_flip_across_one (s := 1) (by omega) (by grind) hlc).1 (by grind)
    exact h.1.symm
  background := schwarzschildNonSusyFactor
  a2CrossTerm := -4
  a2CrossTerm_eq := by
    unfold schwarzschildNonSusyFactor deltaA2Over16Pi2 bgFactor
    grind

/-- Non-vacuity witness 2: Integer replica cover (`alpha = 2`) matched collar on 4D
Ricci-flat Schwarzschild with `braneStabilizedOp`. Setting `a2CrossTerm = 0` via
`bulkProductZeroBgFactor` encodes the unproved naive bulk-product zero-background
hypothesis explicitly as a witness field — it does NOT prove that a warped 4D
Schwarzschild ghost tip boundary condition yields zero `a_4` contribution. -/
def replicaSchwarzschildBridgeWitness : MatchedCollarAnalyticBridge where
  alpha := 2
  alpha_pos := by grind
  op := braneStabilizedOp
  gaussBonnetIntegral := -1
  gaussBonnet_eq := by grind
  ghost_couplings := ⟨rfl, rfl⟩
  ghost_in_limit_circle := susy_s1_replica_limit_circle (n := 2) (by omega)
  selectedGhostExt := .friedrichs
  ghost_selection_matches := by
    have hlc := susy_s1_replica_limit_circle (n := 2) (by omega)
    have h := (susy_extension_flip_across_one (s := 1) (by omega) (by grind) hlc).2.2 (by grind)
    exact h.1.symm
  background := bulkProductZeroBgFactor
  a2CrossTerm := 0
  a2CrossTerm_eq := by
    unfold bulkProductZeroBgFactor deltaA2Over16Pi2 bgFactor
    grind

-- ============================================================================
-- Part III: Master Q04 Synthesis Theorem
-- ============================================================================

/-- Master Q04 (C09 / A09) formal synthesis theorem assembling:
1. Exact dipole limit-circle window (`1/3 < alpha < 1`) and replica `L^2` failure (`<= -2` for `n >= 2`).
2. Exact SUSY `k = s` windows (`alpha > 1/2` for `s = 1`; `2/3 < alpha < 2` for `s = 2`) and
   Krein/Friedrichs flip across `alpha = 1`.
3. Anomaly conservation (`totalNonSusyExcess = 4` for both `Delta_L` and `O_EH + O_gf`, `0` for
   `O_EH + O_gf + O_brane`).
4. 2D `C_alpha x R^2` unification (`-5/3` Friedrichs, `-17/3` matched-collar / brane-stabilized,
   `-23/3` bare FPS, and spin-2-only `-13/3 -> -7/3`).
5. 4D parametric dichotomy (`+2/3` on `C_alpha x S^2` vs. `-4` first-order frozen-embedding
   metric Hessian shift on 4D Ricci-flat Schwarzschild under H1-H5: `K_4: 212/45 -> 32/45`,
   `c_M: 106/45 -> 16/45`) plus ghost FPS-equals-Krein non-double-counting.
Open analytic items NOT proved here include warped 4D Schwarzschild ghost tip
`R[q]`/`R_{0101}` contributions, edge/embedding determinants, and full BRST
domain preservation beyond Ch.A. -/
theorem q04_matched_collar_master_synthesis :
    (∀ alpha : Rat, 0 < alpha → (InLimitCircle 1 2 alpha ↔ ((1 : Rat) / 3 < alpha ∧ alpha < 1))) ∧
    (∀ n : Nat, 2 ≤ n → fmDipoleL2Exponent (n : Rat) ≤ -2) ∧
    (∀ alpha : Rat, 0 < alpha → (InLimitCircle 1 1 alpha ↔ (1 : Rat) / 2 < alpha)) ∧
    (∀ alpha : Rat, 0 < alpha → (InLimitCircle 2 2 alpha ↔ ((2 : Rat) / 3 < alpha ∧ alpha < 2))) ∧
    (totalNonSusyExcess lichnerowiczOp = 4 ∧
     totalNonSusyExcess offShellEhGfOp = 4 ∧
     totalNonSusyExcess braneStabilizedOp = 0) ∧
    (totalSectorSlope lichnerowiczOp channelFriedrichsSlope = -(5 : Rat) / 3 ∧
     totalSectorSlope lichnerowiczOp channelMatchedCollarOrbifoldSlope = -(17 : Rat) / 3 ∧
     totalSectorSlope braneStabilizedOp channelFpsSlope = -(17 : Rat) / 3 ∧
     totalSectorSlope lichnerowiczOp channelFpsSlope = -(23 : Rat) / 3 ∧
     gravitonSectorSlope lichnerowiczOp channelFriedrichsSlope -
       gravitonSectorSlope lichnerowiczOp channelFpsSlope = 2) ∧
    (deltaA2Over16Pi2 cAlphaS2ChAFactor = (2 : Rat) / 3 ∧
     deltaA2Over16Pi2 schwarzschildNonSusyFactor = -4 ∧
     schwarzschildNonSusyAccounting.k4Eff = (32 : Rat) / 45 ∧
     schwarzschildNonSusyAccounting.cM = (16 : Rat) / 45 ∧
     ghostSectorSlope braneStabilizedOp channelMatchedCollarOrbifoldSlope =
       ghostSectorSlope braneStabilizedOp channelFpsSlope) := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · intro alpha hpos
    exact dipole_limit_circle_global_iff hpos
  · intro n hn
    exact fm_dipole_l2_replica_le_neg_two hn
  · intro alpha hpos
    exact susy_s1_limit_circle_iff hpos
  · intro alpha hpos
    exact susy_s2_limit_circle_global_iff hpos
  · exact ⟨nonSusyExcess_lichnerowicz.1, nonSusyExcess_offShellEhGf.1,
      braneStabilized_fully_susy_protected.1⟩
  · exact ⟨unification_2d_full_table.1, unification_2d_full_table.2.1,
      unification_2d_full_table.2.2.2.1, unification_2d_full_table.2.2.2.2.1,
      unification_2d_spin2_fursaev_miele_jump.2.2.2.2.2.2⟩
  · exact ⟨cAlphaS2_lichnerowicz_four_channel_shift.2.1,
      schwarzschild_nonSusy_drop_shift.2.1,
      schwarzschild_nonSusy_drop_shift.2.2.1,
      schwarzschild_nonSusy_drop_shift.2.2.2.2.2.2.1,
      (ghost_fps_equals_krein_no_double_count braneStabilizedOp rfl rfl).2.1⟩

end MatchedCollarSynthesis
