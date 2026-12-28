-- SPDX-License-Identifier: MIT
import TubeEllipticityAndNoGo
import AllEllBrstAndSharpConeTrace

/-! Core Lean 4.36.0 (Init-only) synthesis module for Q04 (C09 / T07):
1. Clean `Q04NoGoAnalyticBridge` interface (modeled on `arXiv:2612.30255`,
   App. F) explicitly separating continuum analytic/spectral hypotheses
   (smooth `n = 1` Ricci-flat baseline `B = 212/45`, bare extremal-area
   accounting `K_4 = 122/45`, equal bulk/bolt Euler characteristics
   `chi_{M_1} = chi_S = 2`, local excised-tube geometric affine boundary
   coefficients `(c_0, c_1)` with `c_0 = 0`, horizon Raychaudhuri curvature
   `-V_0^2 / (4 b^4)`, and all-`ell` warped Frobenius asymptotic matching)
   from machine-certified rational consequences, instantiated on Schwarzschild
   (`chi = 2`, `b = 1`, `J = 7`, `V_0 = 2`, `n = 2`, `L = 6`, `beta = 1/4`).
2. Master Q04 Formal Synthesis Theorem
   (`q04_coupled_tube_and_all_ell_brst_master_synthesis`) uniting:
   - `alpha_gf = 1`, all-`beta ≠ 0` bulk parameter-ellipticity failure plus the
     two-parameter `(alpha_gf, beta) = (2, 1/4)` strictly-positive-real bulk
     positive control,
   - Type I/II/III Lopatinskii-Shapiro classification (Type I scalar failure
     and minimal-Laplacian oblique root `mu_*(1/4) = -2 < 0` at
     `beta_bulk = 0, alpha_gf = 1`; Type III scalar and vector failures;
     Type II vector rational identities and positive `mu -> 0` scalar/vector
     limits for all `alpha > 0`, with full `4x4` `mu ≠ 0` scalar assembly in
     Audit 41),
   - Geometric excised-tube affine zero-slope no-go (`c_0 = 0` vs. inconsistent
     Ch.C branes `c_0 = -8, +8 ≠ 2`),
   - Bulk Euler invariance of `B - K_4`, unique codimension-2 closure
     `(X(1), X'(1)) = (0, -2)`, exact genus-`g` Riemann-Roch relation
     `a_2'(D_CKV) = a_2(D_C) - N_QD` (`g = 0, 1, 2`), and consistent-sign
     Gaussian replica expectation identity `S_rep = log Z_1 + <s[h]>_1`,
   - Horizon MOTS-extremal Schur equivalence at `V_0 = 0` or `h_VV = 0` with
     corrected sign `-A^(2)_ext = -P_U P_V / J + (V_0^2/(4 b^4))(P_V/J)^2` and
     exact non-bifurcate `V_0 * h_VV` departure when `V_0 ≠ 0, h_VV ≠ 0`,
   - Fixed-mass power-law scaling `-gamma_1 / 2 = 1 ↔ gamma_1 = -2`,
   - All-`ell` warped ghost coupled `3x3` Frobenius solution with `L`-independent
     2D normal-plane divergence `2 (1 - 1/n) r^{-1/n}` and diverging radial `H^1`
     exponent `-1 - 2/n < -1` vs. finite tangential `S^2` `H^1` exponent
     `1 - 2/n > -1`,
   - Gate G5 genuine Ch.D trace divergence `(1 - n)/n < 0` contrasted with
     pure-gauge `P(L v_F) = O(r^{1 - 1/n}) -> 0 = -J v_F|_S` survival.

Scope: Lean certifies exact rational identities, determinants, order
inequalities, explicit counterexamples, and conditional implications over the
named hypotheses. Still-open continuum obligations — including full nonlinear
non-Gaussian gravitational measure effects, curved-bulk all-channel coupled
excised-tube strong-ellipticity classification beyond flat-space principal
symbols, distributional redefinition of `P^\dagger J^{-1} P` on singular
replica limits, and an ab initio derivation (or refutation) of a pure
codimension-2 `(X(1), X'(1)) = (0, -2)` defect — remain explicitly separated
and unproved inside Lean.
-/

namespace Q04NoGoSynthesis

open TubeEllipticityAndNoGo
open AllEllBrstAndSharpConeTrace

-- ============================================================================
-- Part I: Analytic-vs-Algebraic Bridge Interface (arXiv:2612.30255 App. F)
-- ============================================================================

/-- Explicit interface separating continuum analytic/spectral assumptions from
exact rational Q04 theorems. Every continuum input (smooth baseline `B`, bare
extremal accounting `K_4`, bolt Euler characteristic `chi`, replica index
`n > 1`, angular eigenvalue `L >= 0`, non-harmonic parameter `beta`, horizon
cut `V_0`, Schwarzschild radius `b ≠ 0`, invertible Jacobi eigenvalue `J ≠ 0`,
and geometric local excised-tube affine coefficients `c0 = 0, c1`) is recorded
explicitly as a structure field rather than claimed as a theorem of Lean. -/
structure Q04NoGoAnalyticBridge where
  chi : Rat
  chi_eq : chi = 2
  bSmooth : Rat
  bSmooth_eq : bSmooth = (212 : Rat) / 45
  k4ExtBare : Rat
  k4ExtBare_eq : k4ExtBare = (122 : Rat) / 45
  radius : Rat
  radius_ne_zero : radius ≠ 0
  jacobiEigVal : Rat
  jacobiEigVal_ne_zero : jacobiEigVal ≠ 0
  horizonV0 : Rat
  replicaN : Rat
  replicaN_gt_one : 1 < replicaN
  angL : Rat
  angL_nonneg : 0 ≤ angL
  betaVal : Rat
  betaVal_pos : 0 < betaVal
  betaVal_lt_half : betaVal < (1 : Rat) / 2
  betaVal_disc_neg : 2 * betaVal ^ 2 + 2 * betaVal - 1 < 0
  tubeAffineC0 : Rat
  tubeAffineC1 : Rat
  tubeAffineC0_zero : tubeAffineC0 = 0

/-- Conditional consequences of any `Q04NoGoAnalyticBridge` instance:
1. At `alpha_gf = 1`, `betaBulkDisc B.betaVal < 0` and `0 < bulkPolyR B.betaVal r`
   for all `r > 0`, while for the minimal Laplacian (`beta_bulk = 0, alpha_gf = 1`),
   the Type I oblique boundary root `mu_* = -4 beta / (1 - 2 beta) < 0`.
2. Any geometric excised-tube boundary functional `c0 + c1 * alpha` with
   `c0 = 0` has zero replica slope `affineReplicaSlope c0 c1 alpha = 0` for all
   `alpha ≠ 0`.
3. Bulk Euler shifts preserve `B - K_4 = 2` for every `c_3`; closing `K_4` to
   `212/45` while keeping `B = 212/45` and flatness holds iff
   `(X(1), X'(1)) = (0, -2)`.
4. On the horizon cut, `horizonAreaQuadNeg` evaluated at `xiU_ext = PV / J`
   equals `-PU * PV / J + (V_0^2 / (4 b^4)) * (PV / J)^2` identically for all
   `xiV` (matching MOTS when `V_0 = 0` or `h_VV = 0`, and departing when
   `V_0 ≠ 0 ∧ h_VV ≠ 0`).
5. All-`ell` warped ghost Frobenius solution `(solA2, solC3Coeff, solB4Vm)`
   uniquely solves the coupled `3x3` leading system, with diverging radial `H^1`
   exponent `-1 - 2/n < -1` and finite tangential `S^2` `H^1` exponent
   `1 - 2/n > -1`.
6. Gate G5 sharp-cone genuine Ch.D trace diverges (`(1 - n)/n < 0`), while the
   pure-gauge `S^2`-trace image `P(L v_F)` has positive exponent `nuTilde n > 0`
   (matching `-J v_F|_S = 0`). -/
theorem noGoBridge_consequences (B : Q04NoGoAnalyticBridge) :
    (betaBulkDisc B.betaVal < 0 ∧
      (∀ r : Rat, 0 < r → 0 < bulkPolyR B.betaVal r) ∧
      (-(4 * B.betaVal) / (1 - 2 * B.betaVal) < 0)) ∧
    (∀ alpha : Rat, alpha ≠ 0 →
      affineReplicaSlope B.tubeAffineC0 B.tubeAffineC1 alpha = 0) ∧
    ((∀ c3 : Rat,
        (B.bSmooth + c3 * B.chi) - (B.k4ExtBare + c3 * B.chi) = 2) ∧
      (∀ X1 Xp1 : Rat,
        (B.bSmooth + X1 = (212 : Rat) / 45 ∧
          B.k4ExtBare + X1 - Xp1 = (212 : Rat) / 45 ∧
          2 + Xp1 = 0) ↔ (X1 = 0 ∧ Xp1 = -2))) ∧
    (∀ PU PV xiV : Rat,
      horizonAreaQuadNeg B.jacobiEigVal B.horizonV0 B.radius PU PV (PV / B.jacobiEigVal) xiV =
        -(PU * PV) / B.jacobiEigVal +
          (B.horizonV0 ^ 2 / (4 * B.radius ^ 4)) * (PV / B.jacobiEigVal) ^ 2) ∧
    (frobResP B.replicaN B.angL (solA2 B.replicaN B.angL) = 0 ∧
      frobResS B.replicaN (solC3Coeff B.replicaN) = 0 ∧
      frobResM B.replicaN (solB4Vm B.replicaN) = 0 ∧
      radialH1Exp (-(1 / B.replicaN)) < -1 ∧
      -1 < radialL2Exp (-(1 / B.replicaN))) ∧
    ((1 - B.replicaN) / B.replicaN < 0 ∧
      0 < nuTilde B.replicaN ∧
      1 < 2 - 1 / B.replicaN) := by
  have hbp := B.betaVal_pos
  have hblt := B.betaVal_lt_half
  have hbne : B.betaVal ≠ 0 := by grind
  have hb12 : B.betaVal ≠ (1 : Rat) / 2 := by grind
  have hdisc := (beta_bulk_disc_neg_witnesses.2.2.2.2.2.2 B.betaVal 1 0 hbne B.betaVal_disc_neg).1
  have hmustar := (typeI_oblique_det_and_eigenvalues B.betaVal 1 0 hb12).2.2.2.2.1 hbp hblt
  have hfrob := (warped_ghost_frobenius_sol_verified B.angL B.replicaN_gt_one).1
  have hdiv := all_ell_two_div_lead_independent_of_L B.angL B.replicaN_gt_one
  have hg5 := sharp_cone_PLvF_survives_vs_2d_trace_h1_obstruction B.replicaN B.replicaN_gt_one
  refine ⟨⟨hdisc, ?_, hmustar⟩, ?_, ?_, ?_, ?_, ?_⟩
  · intro r hr
    exact (beta_bulk_fails_for_every_nonzero_beta B.betaVal r).2.2.2.2.2 hbne hr
  · intro alpha halpha
    rw [B.tubeAffineC0_zero]
    exact ((geometric_tube_bc_zero_replica_slope alpha 0 0 B.tubeAffineC1 halpha).1.2).mpr rfl
  · refine ⟨?_, ?_⟩
    · intro c3
      rw [B.bSmooth_eq, B.k4ExtBare_eq, B.chi_eq]
      simp only [Rat.div_def]
      grind
    · intro X1 Xp1
      rw [B.bSmooth_eq, B.k4ExtBare_eq]
      exact (codim2_defect_uniquely_closes_preserving_B X1 Xp1 0 0).1
  · intro PU PV xiV
    exact (mots_schur_equiv_extremal B.jacobiEigVal B.horizonV0 B.radius PU PV 0 xiV
      B.jacobiEigVal_ne_zero B.radius_ne_zero).2.2.1.1
  · exact ⟨hfrob.1, hfrob.2.1, hfrob.2.2, hdiv.2.2.1.2, hdiv.2.2.2.1.2⟩
  · exact ⟨hg5.2.2.2.2.1, hg5.1.1, hg5.1.2⟩

/-- Concrete non-vacuity witness on Schwarzschild (`chi = 2`, `b = 1`,
`J = 7` for `ell = 2` (`L = 6`), `V_0 = 2`, `n = 2`, `beta = 1/4`, bare Ch.C
geometric affine coefficients `c0 = 0, c1 = -8`). -/
def schwarzschildNoGoBridgeWitness : Q04NoGoAnalyticBridge where
  chi := 2
  chi_eq := rfl
  bSmooth := (212 : Rat) / 45
  bSmooth_eq := rfl
  k4ExtBare := (122 : Rat) / 45
  k4ExtBare_eq := rfl
  radius := 1
  radius_ne_zero := by grind
  jacobiEigVal := 7
  jacobiEigVal_ne_zero := by grind
  horizonV0 := 2
  replicaN := 2
  replicaN_gt_one := by grind
  angL := 6
  angL_nonneg := by grind
  betaVal := (1 : Rat) / 4
  betaVal_pos := by grind
  betaVal_lt_half := by grind
  betaVal_disc_neg := by
    rw [Rat.pow_succ, Rat.pow_succ, Rat.pow_zero, Rat.one_mul]
    simp only [Rat.div_def]
    grind
  tubeAffineC0 := 0
  tubeAffineC1 := -8
  tubeAffineC0_zero := rfl

/-- Instantiation certification directly applying `noGoBridge_consequences` to
`schwarzschildNoGoBridgeWitness`, confirming both the bridge inequalities and
concrete rational benchmark values across all Q04 tracks:
- `betaBulkDisc(1/4) = -3/16 < 0`, minimal-Laplacian `mu_*(1/4) = -2 < 0`,
- `affineReplicaSlope 0 (-8) 1 = 0`, `B_bulk(c_3 = 1) = 302/45`, `c_M(122/45) = 61/45`,
- `solA2 2 6 = 7/8`, `solC3Coeff 2 = -1/24`, `solB4Vm 2 = 1/72`,
- `radialH1Exp(-1/2) = -2 < -1`, `radialL2Exp(-1/2) = 0 > -1`,
- Gate G5 Ch.D trace exponent `-1/2 < 0` vs. pure-gauge `P(L v_F)` exponent
  `nuTilde 2 = 1/2 > 0` (`h_T` exponent `3/2 > 1`). -/
theorem schwarzschild_noGo_witness_certified :
    (betaBulkDisc schwarzschildNoGoBridgeWitness.betaVal = -(3 : Rat) / 16 ∧
      betaBulkDisc schwarzschildNoGoBridgeWitness.betaVal < 0 ∧
      -(4 * schwarzschildNoGoBridgeWitness.betaVal) /
        (1 - 2 * schwarzschildNoGoBridgeWitness.betaVal) = -2) ∧
    (affineReplicaSlope schwarzschildNoGoBridgeWitness.tubeAffineC0
        schwarzschildNoGoBridgeWitness.tubeAffineC1 1 = 0 ∧
      schwarzschildNoGoBridgeWitness.bSmooth + 1 * schwarzschildNoGoBridgeWitness.chi =
        (302 : Rat) / 45 ∧
      cMOfK4 schwarzschildNoGoBridgeWitness.k4ExtBare = (61 : Rat) / 45) ∧
    (frobResP schwarzschildNoGoBridgeWitness.replicaN schwarzschildNoGoBridgeWitness.angL
        (solA2 schwarzschildNoGoBridgeWitness.replicaN schwarzschildNoGoBridgeWitness.angL) = 0 ∧
      solA2 schwarzschildNoGoBridgeWitness.replicaN schwarzschildNoGoBridgeWitness.angL =
        (7 : Rat) / 8 ∧
      solC3Coeff schwarzschildNoGoBridgeWitness.replicaN = -(1 : Rat) / 24 ∧
      solB4Vm schwarzschildNoGoBridgeWitness.replicaN = (1 : Rat) / 72) ∧
    (radialH1Exp (-(1 / schwarzschildNoGoBridgeWitness.replicaN)) = -2 ∧
      radialH1Exp (-(1 / schwarzschildNoGoBridgeWitness.replicaN)) < -1 ∧
      radialL2Exp (-(1 / schwarzschildNoGoBridgeWitness.replicaN)) = 0 ∧
      -1 < radialL2Exp (-(1 / schwarzschildNoGoBridgeWitness.replicaN)) ∧
      (1 - schwarzschildNoGoBridgeWitness.replicaN) /
        schwarzschildNoGoBridgeWitness.replicaN < 0 ∧
      0 < nuTilde schwarzschildNoGoBridgeWitness.replicaN ∧
      nuTilde schwarzschildNoGoBridgeWitness.replicaN = (1 : Rat) / 2) := by
  have hc := noGoBridge_consequences schwarzschildNoGoBridgeWitness
  have hw := warped_ghost_frobenius_ell_witnesses
  refine ⟨?_, ?_, ?_, ?_⟩
  · refine ⟨beta_bulk_disc_neg_witnesses.1.1, hc.1.1, ?_⟩
    exact (typeI_oblique_det_and_eigenvalues ((1 : Rat) / 4) 1 0 (by grind)).2.2.2.2.2.1
  · refine ⟨hc.2.1 1 (by grind), ?_, ?_⟩
    · exact (bulk_euler_preserves_B_minus_K4 ((212 : Rat) / 45) ((122 : Rat) / 45) 1 2 2 2).2.2.2.1
    · exact (power_law_mn_requires_gamma1_neg2 ((122 : Rat) / 45) (-2)).2.2.1.2.2.2
  · exact ⟨hc.2.2.2.2.1.1, hw.1.2.2, hw.2.1.1, hw.2.1.2⟩
  · refine ⟨?_, hc.2.2.2.2.1.2.2.2.1, ?_, hc.2.2.2.2.1.2.2.2.2,
      hc.2.2.2.2.2.1, hc.2.2.2.2.2.2.1, ?_⟩
    · unfold radialH1Exp schwarzschildNoGoBridgeWitness
      simp only [Rat.div_def]
      grind
    · unfold radialL2Exp schwarzschildNoGoBridgeWitness
      simp only [Rat.div_def]
      grind
    · unfold nuTilde schwarzschildNoGoBridgeWitness
      simp only [Rat.div_def]
      grind

-- ============================================================================
-- Part II: Master Q04 Formal Synthesis Theorem
-- ============================================================================

/-- Master Q04 (`C09 / T07`) formal synthesis theorem uniting:
1. `alpha_gf = 1`, all-`beta ≠ 0` bulk parameter-ellipticity failure
   (`0 < bulkPolyR b r` for every `b ≠ 0, r > 0`; complex-conjugate witness
   at `b = 1/4`) together with the two-parameter `(alpha_gf, beta) = (2, 1/4)`
   strictly-positive-real bulk positive control `2 (r - 1/4) (r - 1/2)`.
2. Type I/II/III Lopatinskii-Shapiro classification: Type I normal-diff nullmode
   `v_0` and minimal-Laplacian (`beta_bulk = 0, alpha_gf = 1`) oblique root
   `mu_*(1/4) = -2 < 0`; Type III failing at `mu = 0` in both scalar (`v_1`)
   and vector (`v_2, v_3`) blocks for all `alpha > 0`; Type II vector rational
   identities and strictly nonzero `mu -> 0` limits (`±2/(1+alpha)`, `1/(4 alpha)`,
   `1/2`) for all `alpha > 0` (full `4x4` `mu ≠ 0` scalar assembly in Audit 41).
3. Geometric excised-tube affine zero-slope no-go (`affineReplicaSlope 0 c1 alpha = 0`)
   vs. inconsistent Ch.C branes (`-8 ≠ 2` and `+8 ≠ 2`).
4. Bulk Euler invariance of `B - K_4`, unique codimension-2 closure
   `(X(1), X'(1)) = (0, -2)`, universal genus-`g` unprimed identity
   `a_2(J) - a_2(D_C) = chi(S)` with exact Riemann-Roch primed relation
   `a_2'(D_CKV) = a_2(D_C) - N_QD`, and consistent-sign Gaussian replica
   expectation identity `S_rep = log Z_1 + <s[h]>_1`.
5. Horizon MOTS-extremal Schur equivalence at `V_0 = 0` or `h_VV = 0` with
   corrected sign `-A^(2)_ext = -P_U P_V / J + (V_0^2/(4 b^4))(P_V/J)^2` and
   exact non-bifurcate `V_0 * h_VV` departure when `V_0 ≠ 0, h_VV ≠ 0`, plus
   fixed-mass power-law scaling `-gamma_1 / 2 = 1 ↔ gamma_1 = -2`.
6. All-`ell` warped ghost coupled `3x3` Frobenius solution for all `n > 1, L`,
   with diverging radial `H^1` exponent `-1 - 2/n < -1` and finite tangential
   `S^2` `H^1` exponent `1 - 2/n > -1`.
7. Gate G5 genuine Ch.D trace divergence `(1 - n)/n < 0` (vs. `0` for cyclic
   `k = n`) sharply contrasted with pure-gauge `P(L v_F)` survival (`nuTilde n > 0`,
   `2 - 1/n > 1`). -/
theorem q04_coupled_tube_and_all_ell_brst_master_synthesis :
    (∀ b X mu : Rat,
      betaBulkPoly b X mu =
        (mu + (1 - 2 * b - 4 * b ^ 2) * X) ^ 2 - betaBulkDisc b * X ^ 2) ∧
    (betaBulkDisc ((1 : Rat) / 4) = -(3 : Rat) / 16 ∧
      (∀ X mu : Rat, (X ≠ 0 ∨ mu ≠ 0) → betaBulkPoly ((1 : Rat) / 4) X mu ≠ 0) ∧
      (∀ b r : Rat, b ≠ 0 → 0 < r → 0 < bulkPolyR b r) ∧
      (∀ r : Rat, bulkPoly2Param 2 ((1 : Rat) / 4) r =
        2 * (r - (1 : Rat) / 4) * (r - (1 : Rat) / 2))) ∧
    ((∀ a : Rat, SolvesScalarBulk a 2 1 0 0 0 0 0 0) ∧
      (∀ a : Rat, 0 < a →
        (2 : Rat) / (1 + a) ≠ 0 ∧ -(2 : Rat) / (1 + a) ≠ 0 ∧
        (1 : Rat) / (4 * a) ≠ 0 ∧ (0 : Rat) < (1 : Rat) / 2) ∧
      (∀ a : Rat, 0 < a → a ≠ 1 →
        det2 ((1 - (0 - (-1))) / a) ((0 - (-1 - (a + 1) / (a - 1))) / a)
          ((-1) - (0 - 1)) ((a + 1) / (a - 1) - (1 - 0)) = 0) ∧
      -(4 * ((1 : Rat) / 4)) / (1 - 2 * ((1 : Rat) / 4)) = -2) ∧
    (∀ alpha c0 c1 : Rat, alpha ≠ 0 →
      (affineReplicaSlope c0 c1 alpha = 0 ↔ c0 = 0) ∧
      (-8 : Rat) ≠ 2 ∧ (8 : Rat) ≠ 2) ∧
    ((∀ B K4 c3 chi : Rat, (B + c3 * chi) - (K4 + c3 * chi) = B - K4) ∧
      (∀ X1 Xp1 : Rat,
        ((212 : Rat) / 45 + X1 = (212 : Rat) / 45 ∧
          (122 : Rat) / 45 + X1 - Xp1 = (212 : Rat) / 45 ∧
          2 + Xp1 = 0) ↔ (X1 = 0 ∧ Xp1 = -2)) ∧
      (∀ g nCKV nQD : Rat, nCKV - nQD = 3 * (2 - 2 * g) →
        ((4 : Rat) / 3) * (2 - 2 * g) - nCKV = -((5 : Rat) / 3) * (2 - 2 * g) - nQD) ∧
      (∀ s0 logZ1 cq kh : Rat, kh ≠ 0 →
        (logZ1 - (-s0 - cq / (2 * kh))) - (logZ1 + (s0 + cq / (2 * kh))) = 0)) ∧
    ((∀ J V0 b PU PV hVV xiV : Rat, J ≠ 0 → b ≠ 0 →
        ((V0 = 0 ∨ hVV = 0) →
          -(horizonAreaQuadNeg J V0 b PU PV ((PV - (V0 / (2 * b ^ 2)) * hVV) / J) xiV) =
            (PU * PV) / J - (V0 ^ 2 / (4 * b ^ 4)) * (PV / J) ^ 2) ∧
        (V0 ≠ 0 → hVV ≠ 0 → (PV - (V0 / (2 * b ^ 2)) * hVV) / J ≠ PV / J)) ∧
      (∀ gamma1 : Rat, (-(gamma1 / 2) = 1) ↔ gamma1 = -2)) ∧
    (∀ n L : Rat, 1 < n →
      frobResP n L (solA2 n L) = 0 ∧
      frobResS n (solC3Coeff n) = 0 ∧
      frobResM n (solB4Vm n) = 0 ∧
      radialH1Exp (-(1 / n)) < -1 ∧
      -1 < radialL2Exp (-(1 / n))) ∧
    (∀ n : Rat, 1 < n →
      (1 - n) / n < 0 ∧
      n / n - 1 = 0 ∧
      0 < nuTilde n ∧
      1 < 2 - 1 / n) := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · intro b X mu
    exact (beta_bulk_disc_formula b X mu 0).2.2.1
  · refine ⟨beta_bulk_disc_neg_witnesses.1.1, ?_, ?_, ?_⟩
    · intro X mu hne
      exact ((beta_bulk_factorizations_and_complex_witness X mu).2.2.2 hne).2
    · intro b r hb hr
      exact (beta_bulk_fails_for_every_nonzero_beta b r).2.2.2.2.2 hb hr
    · intro r
      exact (beta_bulk_2param_positive_control 0 r).2.1
  · refine ⟨?_, ?_, ?_, ?_⟩
    · intro a
      exact (typeI_normal_diff_nullmode 1 a 0 (by grind)).2.2.2.1
    · intro a ha
      have ht := (typeII_lmp_passes_all_alpha_pos a 1 1 0 ha).2.2.1
      exact ⟨ht.1.2, ht.2.1.2, ht.2.2.2.1.2, ht.2.2.2.2⟩
    · intro a ha ha1
      exact ((typeII_lmp_passes_all_alpha_pos a 1 1 0 ha).1 ha1).2.2.2.2.2.2.2
    · exact (typeI_oblique_det_and_eigenvalues ((1 : Rat) / 4) 1 0 (by grind)).2.2.2.2.2.1
  · intro alpha c0 c1 halpha
    have hg := geometric_tube_bc_zero_replica_slope alpha 0 c0 c1 halpha
    exact ⟨hg.1.2, hg.2.2.2.2.1.2.2, hg.2.2.2.2.2.2.2⟩
  · refine ⟨?_, ?_, ?_, ?_⟩
    · intro B K4 c3 chi
      exact (bulk_euler_preserves_B_minus_K4 B K4 c3 chi chi chi).2.1
    · intro X1 Xp1
      exact (codim2_defect_uniquely_closes_preserving_B X1 Xp1 0 0).1
    · intro g nCKV nQD hrr
      exact ((genus_g_surface_determinant_identity g nCKV nQD).2.1 hrr).1
    · intro s0 logZ1 cq kh hkh
      exact (gaussian_replica_consistent_expectation_identity s0 logZ1 cq kh hkh).2.1.2
  · refine ⟨?_, ?_⟩
    · intro J V0 b PU PV hVV xiV hJ hb
      have hm := mots_schur_equiv_extremal J V0 b PU PV hVV xiV hJ hb
      exact ⟨fun h0 => (hm.2.2.2.2.1 h0).2, hm.2.2.2.2.2.2⟩
    · intro gamma1
      exact (power_law_mn_requires_gamma1_neg2 ((122 : Rat) / 45) gamma1).2.2.2.2.2.1
  · intro n L hn
    have hf := (warped_ghost_frobenius_sol_verified L hn).1
    have hd := all_ell_two_div_lead_independent_of_L L hn
    exact ⟨hf.1, hf.2.1, hf.2.2, hd.2.2.1.2, hd.2.2.2.1.2⟩
  · intro n hn
    have hd := sharp_cone_PhD_diverges_for_all_n_gt_1.1 n hn
    have hg := sharp_cone_PLvF_survives_vs_2d_trace_h1_obstruction n hn
    exact ⟨hd.2.1, hd.2.2.2.2, hg.1.1, hg.1.2⟩

end Q04NoGoSynthesis
