-- SPDX-License-Identifier: MIT
import Init.Data.Rat.Lemmas
import Init.Grind.Ordered.Rat

/-! Core Lean 4.36.0 (Init-only) formalization for Q04 (C09 / A09):
1. Exact SUSY-protection and anomaly-conservation identities across all
   10 symmetric-tensor graviton modes and (-2 x 4) Faddeev-Popov vector-ghost
   modes for pure Lichnerowicz `Delta_L`, bare off-shell `O_EH + O_gf`, and
   brane-stabilized `O_EH + O_gf + O_brane`.
2. Exact 2D `C_alpha x R^2` heat-kernel `a_1 / eps` unification table
   reconciling tip-removed Friedrichs (`-5/3`, Blommaert-Colin-Ellerin Eq. 4.27),
   ghost-Krein-shifted / brane-stabilized (`-17/3`, jump `-4`), bare FPS
   (`-23/3`, extra jump `-2`), and the spin-2-only Fursaev-Miele jump
   (`-13/3 -> -7/3`, shift `+2`).
3. Exact 4D `K_4`, `c_D`, `q`, and `c_M` parametric dichotomy structure
   (`MatchedCollarAccounting`) separating `C_alpha x S^2` (`+2/3` local
   cross-term shift, plus counterfactual continued-branch grafting diagnostic for
   Audit 29's `91/45` vs. sign-consistent `121/45`, NOT a physical Schwarzschild
   prediction), first-order 4D Ricci-flat Schwarzschild frozen-embedding metric
   Hessian response (`-4` shift: `212/45 -> 32/45`, `c_M: 106/45 -> 16/45` under
   H1-H5), first-order replica flatness sum rule (`A'(1) = 4`, so first-order
   flatness `(5.96)/(D.80)` holds iff an omitted edge/embedding/BRST/measure
   sector supplies `X'(1) = -4`, replica entropy `(5.97)/(D.88)` shifts by
   `X(1) - X'(1)` — restored alone iff `X(1) - X'(1) = +4`, e.g. constant
   `X(n) = 4` without flatness — and simultaneous flatness plus unchanged-`n=1`-
   baseline entropy restoration holds iff `X'(1) = -4` and `X(1) = 0`, invariant
   under shared area zero-mode subtraction), general totally-geodesic bolt scaling in Euler characteristic
   `chi` (with Gauss-equation extrinsic defect), naive bulk-product
   zero-background algebraic cancellation (explicitly NOT a proof of ghost
   decoupling on warped 4D Schwarzschild), and ghost FPS-equals-Krein
   non-double-counting.

Scope: Lean certifies exact rational bookkeeping and conditional algebraic
implications only. Continuum PDE/spectral realization, regulator-level
area-Hessian matching, BRST/gauge-domain compatibility (note the Ch.D Krein
ghost `L^2` obstruction in `IndicialLimitCircle`), warped 4D Schwarzschild
ghost tip contributions (`R[q]` / `R_{0101}`), edge/embedding determinants,
finite-angle (`O((n-1)^2)`) behavior, and ensemble/measure identification with
Sen's mixed-ensemble entropy remain separate analytic obligations.
-/

namespace CollarHeatKernelBookkeeping

-- ============================================================================
-- Part I: Decoupled Helicity Channel & Operator Structures
-- ============================================================================

/-- One decoupled helicity block of a Laplace-type operator `D = -nabla^2 + c_curv K_delta`
on a smoothed 2D cone `C_{alpha,delta} x R^2`.
- `mult`: number of real component modes in the block.
- `statSign`: `+1` for bosonic metric modes, `-2` for paired Grassmann vector ghosts.
- `absSpin`: absolute helicity `|s| in {0, 1, 2}` on the cone plane.
- `cCurv`: dimensionless curvature coupling multiplying the cone Gaussian curvature `K_delta`. -/
structure ChannelSpec where
  mult : Nat
  statSign : Int
  absSpin : Nat
  cCurv : Int
  deriving DecidableEq, Repr

/-- Complete 6-block helicity decomposition of 4D Euclidean quantum gravity in
de Donder gauge (10 metric modes + (-2 x 4) vector-ghost modes = net +2 physical DOF). -/
structure GravityOperatorSpec where
  chA : ChannelSpec
  chB : ChannelSpec
  chC : ChannelSpec
  chD : ChannelSpec
  ghCone : ChannelSpec
  ghTrans : ChannelSpec
  chA_shape : chA.mult = 2 ∧ chA.statSign = 1 ∧ chA.absSpin = 2
  chB_shape : chB.mult = 4 ∧ chB.statSign = 1 ∧ chB.absSpin = 1
  chC_shape : chC.mult = 2 ∧ chC.statSign = 1 ∧ chC.absSpin = 0
  chD_shape : chD.mult = 2 ∧ chD.statSign = 1 ∧ chD.absSpin = 0
  ghCone_shape : ghCone.mult = 2 ∧ ghCone.statSign = -2 ∧ ghCone.absSpin = 1
  ghTrans_shape : ghTrans.mult = 2 ∧ ghTrans.statSign = -2 ∧ ghTrans.absSpin = 0

/-- Pure Lichnerowicz operator `Delta_L` (`c = 4, 1, 0, 0`; ghost `-1, 0`). -/
def lichnerowiczOp : GravityOperatorSpec where
  chA := { mult := 2, statSign := 1, absSpin := 2, cCurv := 4 }
  chB := { mult := 4, statSign := 1, absSpin := 1, cCurv := 1 }
  chC := { mult := 2, statSign := 1, absSpin := 0, cCurv := 0 }
  chD := { mult := 2, statSign := 1, absSpin := 0, cCurv := 0 }
  ghCone := { mult := 2, statSign := -2, absSpin := 1, cCurv := -1 }
  ghTrans := { mult := 2, statSign := -2, absSpin := 0, cCurv := 0 }
  chA_shape := ⟨rfl, rfl, rfl⟩
  chB_shape := ⟨rfl, rfl, rfl⟩
  chC_shape := ⟨rfl, rfl, rfl⟩
  chD_shape := ⟨rfl, rfl, rfl⟩
  ghCone_shape := ⟨rfl, rfl, rfl⟩
  ghTrans_shape := ⟨rfl, rfl, rfl⟩

/-- Bare off-shell Einstein-Hilbert + de Donder gauge-fixed operator `O_EH + O_gf`
(`c = 2, 1, 2, 0`; ghost `-1, 0`; Ageev `2612.15375v1` Eq. 270). -/
def offShellEhGfOp : GravityOperatorSpec where
  chA := { mult := 2, statSign := 1, absSpin := 2, cCurv := 2 }
  chB := { mult := 4, statSign := 1, absSpin := 1, cCurv := 1 }
  chC := { mult := 2, statSign := 1, absSpin := 0, cCurv := 2 }
  chD := { mult := 2, statSign := 1, absSpin := 0, cCurv := 0 }
  ghCone := { mult := 2, statSign := -2, absSpin := 1, cCurv := -1 }
  ghTrans := { mult := 2, statSign := -2, absSpin := 0, cCurv := 0 }
  chA_shape := ⟨rfl, rfl, rfl⟩
  chB_shape := ⟨rfl, rfl, rfl⟩
  chC_shape := ⟨rfl, rfl, rfl⟩
  chD_shape := ⟨rfl, rfl, rfl⟩
  ghCone_shape := ⟨rfl, rfl, rfl⟩
  ghTrans_shape := ⟨rfl, rfl, rfl⟩

/-- Brane-stabilized on-shell operator `O_EH + O_gf + O_brane`
(`c = 2, 1, 0, 0`; ghost `-1, 0`), canceling `G_{22} = G_{33} = -K_delta` on Ch.C.
The embedded brane term adds surface-localized defect invariants rather than
breaking 4D diffeomorphism covariance; regulator-level matching between an
unsmeared area Hessian and a smooth collar potential remains an analytic
obligation. -/
def braneStabilizedOp : GravityOperatorSpec where
  chA := { mult := 2, statSign := 1, absSpin := 2, cCurv := 2 }
  chB := { mult := 4, statSign := 1, absSpin := 1, cCurv := 1 }
  chC := { mult := 2, statSign := 1, absSpin := 0, cCurv := 0 }
  chD := { mult := 2, statSign := 1, absSpin := 0, cCurv := 0 }
  ghCone := { mult := 2, statSign := -2, absSpin := 1, cCurv := -1 }
  ghTrans := { mult := 2, statSign := -2, absSpin := 0, cCurv := 0 }
  chA_shape := ⟨rfl, rfl, rfl⟩
  chB_shape := ⟨rfl, rfl, rfl⟩
  chC_shape := ⟨rfl, rfl, rfl⟩
  chD_shape := ⟨rfl, rfl, rfl⟩
  ghCone_shape := ⟨rfl, rfl, rfl⟩
  ghTrans_shape := ⟨rfl, rfl, rfl⟩

-- ============================================================================
-- Part II: SUSY Protection & Non-SUSY Excess Anomaly-Conservation Theorems
-- ============================================================================

/-- Positive part `(c_i - |s_i|)_+` measuring the excess curvature coupling beyond
the SUSY-factorizable threshold `c_i = |s_i|`. -/
def channelNonSusyExcess (ch : ChannelSpec) : Int :=
  if (ch.absSpin : Int) < ch.cCurv then ch.cCurv - (ch.absSpin : Int) else 0

/-- Multiplicity-weighted non-SUSY excess `m_i * (c_i - |s_i|)_+` for one channel. -/
def channelWeightedExcess (ch : ChannelSpec) : Int :=
  (ch.mult : Int) * channelNonSusyExcess ch

/-- Exact SUSY-factorizability predicate: `c_curv = +|s|` (`B^dag B`) or `c_curv = -|s|` (`A^dag A`). -/
def channelIsSusyProtected (ch : ChannelSpec) : Prop :=
  ch.cCurv = (ch.absSpin : Int) ∨ ch.cCurv = -(ch.absSpin : Int)

/-- Total weighted non-SUSY excess across all 6 channels (graviton + ghost). -/
def totalNonSusyExcess (op : GravityOperatorSpec) : Int :=
  channelWeightedExcess op.chA + channelWeightedExcess op.chB +
  channelWeightedExcess op.chC + channelWeightedExcess op.chD +
  channelWeightedExcess op.ghCone + channelWeightedExcess op.ghTrans

/-- Total net physical degrees of freedom `sum_i eta_i * m_i`. -/
def totalNetDof (op : GravityOperatorSpec) : Int :=
  op.chA.statSign * (op.chA.mult : Int) + op.chB.statSign * (op.chB.mult : Int) +
  op.chC.statSign * (op.chC.mult : Int) + op.chD.statSign * (op.chD.mult : Int) +
  op.ghCone.statSign * (op.ghCone.mult : Int) + op.ghTrans.statSign * (op.ghTrans.mult : Int)

/-- Every 4D de Donder gravity operator specification has exactly 2 net physical DOF (`10 - 8 = 2`). -/
theorem net_physical_dof_eq_two (op : GravityOperatorSpec) :
    totalNetDof op = 2 := by
  unfold totalNetDof
  rcases op.chA_shape with ⟨ha1, ha2, _⟩
  rcases op.chB_shape with ⟨hb1, hb2, _⟩
  rcases op.chC_shape with ⟨hc1, hc2, _⟩
  rcases op.chD_shape with ⟨hd1, hd2, _⟩
  rcases op.ghCone_shape with ⟨hg1, hg2, _⟩
  rcases op.ghTrans_shape with ⟨ht1, ht2, _⟩
  rw [ha1, ha2, hb1, hb2, hc1, hc2, hd1, hd2, hg1, hg2, ht1, ht2]
  decide

/-- Pure Lichnerowicz `Delta_L` has total non-SUSY excess `4`, concentrated entirely
in Ch.A (`2 modes x excess 2 = 4`, with Ch.C excess `0`). -/
theorem nonSusyExcess_lichnerowicz :
    totalNonSusyExcess lichnerowiczOp = 4 ∧
    channelWeightedExcess lichnerowiczOp.chA = 4 ∧
    channelWeightedExcess lichnerowiczOp.chC = 0 := by
  unfold totalNonSusyExcess channelWeightedExcess channelNonSusyExcess lichnerowiczOp
  decide

/-- Bare off-shell `O_EH + O_gf` has the EXACT SAME total non-SUSY excess `4`,
migrated completely from Ch.A (`0`) into Ch.C (`2 modes x excess 2 = 4`). -/
theorem nonSusyExcess_offShellEhGf :
    totalNonSusyExcess offShellEhGfOp = 4 ∧
    channelWeightedExcess offShellEhGfOp.chA = 0 ∧
    channelWeightedExcess offShellEhGfOp.chC = 4 := by
  unfold totalNonSusyExcess channelWeightedExcess channelNonSusyExcess offShellEhGfOp
  decide

/-- Exact anomaly-conservation identity between `Delta_L` and bare `O_EH + O_gf`:
the total non-SUSY excess `sum m_i (c_i - |s_i|)_+` is conserved identically at `4`. -/
theorem anomaly_conservation_lichnerowicz_vs_offShell :
    totalNonSusyExcess lichnerowiczOp = totalNonSusyExcess offShellEhGfOp := by
  rw [nonSusyExcess_lichnerowicz.1, nonSusyExcess_offShellEhGf.1]

/-- Brane-stabilized `O_EH + O_gf + O_brane` has ZERO non-SUSY excess (`0`), and every
single one of the 6 channels (all 10 graviton + 4 ghost modes) is SUSY-protected. -/
theorem braneStabilized_fully_susy_protected :
    totalNonSusyExcess braneStabilizedOp = 0 ∧
    channelIsSusyProtected braneStabilizedOp.chA ∧
    channelIsSusyProtected braneStabilizedOp.chB ∧
    channelIsSusyProtected braneStabilizedOp.chC ∧
    channelIsSusyProtected braneStabilizedOp.chD ∧
    channelIsSusyProtected braneStabilizedOp.ghCone ∧
    channelIsSusyProtected braneStabilizedOp.ghTrans := by
  refine ⟨by decide, Or.inl rfl, Or.inl rfl, Or.inl rfl, Or.inl rfl, Or.inr rfl, Or.inl rfl⟩

/-- Any SUSY-protected channel has zero non-SUSY excess. -/
theorem susy_protected_implies_zero_excess (ch : ChannelSpec)
    (hsusy : channelIsSusyProtected ch) :
    channelNonSusyExcess ch = 0 := by
  unfold channelNonSusyExcess
  rcases hsusy with hpos | hneg
  · rw [hpos]
    have hlt : ¬ ((ch.absSpin : Int) < (ch.absSpin : Int)) := by omega
    rw [ite_eq_right hlt]
  · rw [hneg]
    have hlt : ¬ ((ch.absSpin : Int) < -(ch.absSpin : Int)) := by omega
    rw [ite_eq_right hlt]

-- ============================================================================
-- Part III: Exact 2D C_alpha x R^2 Unification Table (a_1 / eps as alpha -> 1^-)
-- ============================================================================

/-- Smooth / bare FPS linear slope `a_1^{FPS} / (1 - alpha) = 1/6 - c_curv / 2` per mode. -/
def channelFpsSlope (ch : ChannelSpec) : Rat :=
  (1 : Rat) / 6 - (ch.cCurv : Rat) / 2

/-- Tip-removed sharp-cone Friedrichs linear slope `a_1^F / (1 - alpha) = 1/6 - |s| / 2` per mode. -/
def channelFriedrichsSlope (ch : ChannelSpec) : Rat :=
  (1 : Rat) / 6 - (ch.absSpin : Rat) / 2

/-- Matched-collar `delta -> 0` linear slope on the orbifold side (`alpha = 1 - eps < 1`) per mode:
- For `c_curv = -|s|` with `|s| > 0` (ghost `D_gh`): Krein jump `+|s|` shifts Friedrichs
  `1/6 - |s|/2` to `1/6 + |s|/2 = 1/6 - c_curv/2`.
- For `c_curv = +|s|` (SUSY Friedrichs) or `c_curv > |s|` (repulsive non-SUSY excess decoupling
  as `delta -> 0`): leaves the sharp-cone Friedrichs slope `1/6 - |s|/2`. -/
def channelMatchedCollarOrbifoldSlope (ch : ChannelSpec) : Rat :=
  if ch.cCurv = -(ch.absSpin : Int) ∧ 0 < ch.absSpin then
    channelFriedrichsSlope ch + (ch.absSpin : Rat)
  else
    channelFriedrichsSlope ch

/-- Statistical-sign- and multiplicity-weighted contribution `eta_i * m_i * slope_i`. -/
def weightedSlope (ch : ChannelSpec) (slope : ChannelSpec → Rat) : Rat :=
  (ch.statSign : Rat) * (ch.mult : Rat) * slope ch

/-- Sum of graviton-sector slopes (Ch.A + Ch.B + Ch.C + Ch.D). -/
def gravitonSectorSlope (op : GravityOperatorSpec) (slope : ChannelSpec → Rat) : Rat :=
  weightedSlope op.chA slope + weightedSlope op.chB slope +
  weightedSlope op.chC slope + weightedSlope op.chD slope

/-- Sum of ghost-sector slopes (Gh.Cone + Gh.Trans, including `-2` statistical factor). -/
def ghostSectorSlope (op : GravityOperatorSpec) (slope : ChannelSpec → Rat) : Rat :=
  weightedSlope op.ghCone slope + weightedSlope op.ghTrans slope

/-- Total graviton + ghost 2D `a_1 / eps` slope. -/
def totalSectorSlope (op : GravityOperatorSpec) (slope : ChannelSpec → Rat) : Rat :=
  gravitonSectorSlope op slope + ghostSectorSlope op slope

/-- Exact limit commutation for every SUSY-protected channel (`c_curv = +- |s|`):
the matched-collar `delta -> 0` orbifold slope equals the smooth FPS slope identically. -/
theorem susy_channel_matched_equals_fps (ch : ChannelSpec)
    (hsusy : channelIsSusyProtected ch) :
    channelMatchedCollarOrbifoldSlope ch = channelFpsSlope ch := by
  unfold channelMatchedCollarOrbifoldSlope channelFriedrichsSlope channelFpsSlope
  rcases hsusy with hpos | hneg
  · by_cases hcond : ch.cCurv = -(ch.absSpin : Int) ∧ 0 < ch.absSpin
    · omega
    · rw [ite_eq_right hcond, hpos, Rat.intCast_natCast]
  · by_cases hzero : ch.absSpin = 0
    · have hcond : ¬ (ch.cCurv = -(ch.absSpin : Int) ∧ 0 < ch.absSpin) := by omega
      rw [ite_eq_right hcond, hneg, hzero]
      grind
    · have hcond : ch.cCurv = -(ch.absSpin : Int) ∧ 0 < ch.absSpin := ⟨hneg, by omega⟩
      rw [ite_eq_left hcond, hneg, Rat.intCast_neg, Rat.intCast_natCast]
      grind

/-- Dropping a non-SUSY excess (`c_curv > |s|`) in the `delta -> 0` orbifold limit shifts
the per-mode 2D slope by `+(c_curv - |s|) / 2 = +channelNonSusyExcess / 2`. -/
theorem nonSusy_channel_drop_shift (ch : ChannelSpec)
    (hex : (ch.absSpin : Int) < ch.cCurv) :
    channelMatchedCollarOrbifoldSlope ch - channelFpsSlope ch =
      (channelNonSusyExcess ch : Rat) / 2 := by
  unfold channelMatchedCollarOrbifoldSlope channelFriedrichsSlope channelFpsSlope channelNonSusyExcess
  have hcond : ¬ (ch.cCurv = -(ch.absSpin : Int) ∧ 0 < ch.absSpin) := by omega
  rw [ite_eq_right hcond, ite_eq_left hex, Rat.intCast_sub, Rat.intCast_natCast]
  grind

/-- Tip-removed pure Friedrichs unification theorem (Blommaert-Colin-Ellerin Eq. 4.27):
for ANY `GravityOperatorSpec`, graviton Friedrichs = `-7/3`, ghost Friedrichs = `+2/3`,
and total tip-removed Friedrichs = `-5/3`. -/
theorem unification_2d_tip_removed_friedrichs (op : GravityOperatorSpec) :
    gravitonSectorSlope op channelFriedrichsSlope = -(7 : Rat) / 3 ∧
    ghostSectorSlope op channelFriedrichsSlope = (2 : Rat) / 3 ∧
    totalSectorSlope op channelFriedrichsSlope = -(5 : Rat) / 3 := by
  unfold totalSectorSlope gravitonSectorSlope ghostSectorSlope weightedSlope channelFriedrichsSlope
  rcases op.chA_shape with ⟨ha1, ha2, ha3⟩
  rcases op.chB_shape with ⟨hb1, hb2, hb3⟩
  rcases op.chC_shape with ⟨hc1, hc2, hc3⟩
  rcases op.chD_shape with ⟨hd1, hd2, hd3⟩
  rcases op.ghCone_shape with ⟨hg1, hg2, hg3⟩
  rcases op.ghTrans_shape with ⟨ht1, ht2, ht3⟩
  rw [ha1, ha2, ha3, hb1, hb2, hb3, hc1, hc2, hc3, hd1, hd2, hd3, hg1, hg2, hg3, ht1, ht2, ht3]
  grind

/-- Ghost Krein jump theorem on `C_alpha x R^2` (`alpha < 1`):
for any operator with de Donder ghost couplings (`ghCone.cCurv = -1, ghTrans.cCurv = 0`),
the Krein flip in `Gh.Cone` shifts the ghost sector from `+2/3` to `-10/3`, an exact jump of `-4`. -/
theorem unification_2d_ghost_krein_jump (op : GravityOperatorSpec)
    (hghCone : op.ghCone.cCurv = -1) (hghTrans : op.ghTrans.cCurv = 0) :
    ghostSectorSlope op channelMatchedCollarOrbifoldSlope = -(10 : Rat) / 3 ∧
    ghostSectorSlope op channelFpsSlope = -(10 : Rat) / 3 ∧
    ghostSectorSlope op channelMatchedCollarOrbifoldSlope -
      ghostSectorSlope op channelFriedrichsSlope = -4 := by
  unfold ghostSectorSlope weightedSlope channelMatchedCollarOrbifoldSlope
    channelFriedrichsSlope channelFpsSlope
  rcases op.ghCone_shape with ⟨hg1, hg2, hg3⟩
  rcases op.ghTrans_shape with ⟨ht1, ht2, ht3⟩
  rw [hg1, hg2, hg3, ht1, ht2, ht3, hghCone, hghTrans]
  grind

/-- Exact 2D `C_alpha x R^2` unification table:
1. Tip-removed Friedrichs = `-5/3` (Blommaert-Colin-Ellerin Eq. 4.27).
2. Matched-collar `delta -> 0` (`alpha < 1`) of `Delta_L` and `O_EH + O_gf`, AND smooth FPS
   of brane-stabilized `O_EH + O_gf + O_brane`, ALL equal `-17/3` (exact jump `-4` from `-5/3`).
3. Bare FPS (`t << delta^2`) of `Delta_L` and `O_EH + O_gf` BOTH equal `-23/3`
   (exact extra jump `-2` from `-17/3`, total jump `-6` from `-5/3`). -/
theorem unification_2d_full_table :
    totalSectorSlope lichnerowiczOp channelFriedrichsSlope = -(5 : Rat) / 3 ∧
    totalSectorSlope lichnerowiczOp channelMatchedCollarOrbifoldSlope = -(17 : Rat) / 3 ∧
    totalSectorSlope offShellEhGfOp channelMatchedCollarOrbifoldSlope = -(17 : Rat) / 3 ∧
    totalSectorSlope braneStabilizedOp channelFpsSlope = -(17 : Rat) / 3 ∧
    totalSectorSlope lichnerowiczOp channelFpsSlope = -(23 : Rat) / 3 ∧
    totalSectorSlope offShellEhGfOp channelFpsSlope = -(23 : Rat) / 3 ∧
    totalSectorSlope lichnerowiczOp channelMatchedCollarOrbifoldSlope -
      totalSectorSlope lichnerowiczOp channelFriedrichsSlope = -4 ∧
    totalSectorSlope lichnerowiczOp channelFpsSlope -
      totalSectorSlope braneStabilizedOp channelFpsSlope = -2 := by
  simp only [totalSectorSlope, gravitonSectorSlope, ghostSectorSlope, weightedSlope,
    channelMatchedCollarOrbifoldSlope, channelFriedrichsSlope, channelFpsSlope,
    lichnerowiczOp, offShellEhGfOp, braneStabilizedOp]
  grind

/-- Exact spin-2 graviton-only Fursaev-Miele jump on `C_alpha x R^2`:
bare FPS (`-13/3`, for both `Delta_L` and `O_EH + O_gf`) jumps by exactly `+2` to
`-7/3` (Friedrichs / matched-collar `alpha < 1` / brane-stabilized). -/
theorem unification_2d_spin2_fursaev_miele_jump :
    gravitonSectorSlope lichnerowiczOp channelFpsSlope = -(13 : Rat) / 3 ∧
    gravitonSectorSlope offShellEhGfOp channelFpsSlope = -(13 : Rat) / 3 ∧
    gravitonSectorSlope lichnerowiczOp channelFriedrichsSlope = -(7 : Rat) / 3 ∧
    gravitonSectorSlope lichnerowiczOp channelMatchedCollarOrbifoldSlope = -(7 : Rat) / 3 ∧
    gravitonSectorSlope offShellEhGfOp channelMatchedCollarOrbifoldSlope = -(7 : Rat) / 3 ∧
    gravitonSectorSlope braneStabilizedOp channelFpsSlope = -(7 : Rat) / 3 ∧
    gravitonSectorSlope lichnerowiczOp channelFriedrichsSlope -
      gravitonSectorSlope lichnerowiczOp channelFpsSlope = 2 := by
  simp only [gravitonSectorSlope, weightedSlope, channelMatchedCollarOrbifoldSlope,
    channelFpsSlope, channelFriedrichsSlope, lichnerowiczOp, offShellEhGfOp, braneStabilizedOp]
  grind

-- ============================================================================
-- Part IV: Exact 4D K_4 & c_M Parametric Dichotomy (`MatchedCollarAccounting`)
-- ============================================================================

/-- Exact algebraic operator theorem for the **continued** affine-plus-jump
branch `f_cont(alpha) = alpha * f_bulk + C * (1 - alpha) + J`, which assigns the
continued endpoint value `f_cont(1) = f_bulk + J` and smooth slope
`f_cont'(1) = f_bulk - C`: under the heat-trace `log Z` convention,
`(1 - alpha * d/dalpha) f_cont` at `alpha = 1` evaluates to `C + J` (both the
linear `(1 - alpha)` coefficient `C` and the constant jump `J` carry the SAME
`+` sign), whereas the effective-action (`W_eff = -log Z`) operator
`(alpha * d/dalpha - 1) f_cont` evaluates to `-(C + J)`.

Important scope distinction: smooth `alpha = 1` has `f(1) = f_bulk`, and the
physical Krein shift `nu = |1 - alpha| / alpha` enters linearly in `C` with
`J = 0` at `alpha = 1`. A genuinely discontinuous coefficient with
`f(1) = f_bulk` and left limit `lim_{alpha -> 1^-} f(alpha) = f_bulk + J`
(`J ≠ 0`) is NOT differentiable at `alpha = 1` (the difference quotient contains
`J / (alpha - 1)`). The nonzero `J` term is strictly the algebraic
continued-branch diagnostic for Audit 29's `121/45` vs. `91/45` counterfactual,
never a physical Schwarzschild value. -/
theorem replica_entropy_op_linear_and_jump (fBulk C J : Rat) :
    let fAt1 : Rat := 1 * fBulk + C * (1 - 1) + J
    let dfAt1 : Rat := fBulk - C
    (fAt1 - 1 * dfAt1 = C + J) ∧ (1 * dfAt1 - fAt1 = -(C + J)) := by
  grind

/-- Transverse 2D background cross-term data `(rBg, vBg, deltaA1)` feeding into
the algebraic cross-term `(1/6 * rBg - vBg) * deltaA1`.

Important naming clarification: `rBg` represents the effective transverse scalar
factor entering a specific model ansatz — specifically the 2-sphere Ricci scalar
`R[q] = 2` on the product geometry `C_alpha x S^2`, versus the 4D bulk Ricci
scalar `R_4 = 0` ONLY under the unproved bulk-product ansatz. Whether a
codimension-2 tip boundary-condition jump on warped 4D Schwarzschild induces an
`R[q]/6` or `R_{0101} = R[q]/2` term in `a_4` is NOT captured by setting
`rBg = 0` and remains an OPEN analytic question. -/
structure BackgroundChannelFactor where
  rBg : Rat
  vBg : Rat
  deltaA1 : Rat
  deriving DecidableEq, Repr

/-- Transverse background multiplier `1/6 * R_bg - V_bg` in `b_4`. -/
def bgFactor (b : BackgroundChannelFactor) : Rat :=
  b.rBg / 6 - b.vBg

/-- Exact 4D cross-term shift `Delta(A_2 / (4pi)^2) = deltaA1 * (1/6 R_bg - V_bg)`. -/
def deltaA2Over16Pi2 (b : BackgroundChannelFactor) : Rat :=
  b.deltaA1 * bgFactor b

/-- Parametric 4D matched-collar accounting structure mapping a bare `K_4` baseline
and a 4D cross-term shift into `(K_4^{eff}, w_4, c_D, q, c_M)` under Chandrasekaran
`arXiv:2611.34924v5` Eqs. `(5.106)-(5.116)`. -/
structure MatchedCollarAccounting where
  k4Bare : Rat
  shift : BackgroundChannelFactor
  deriving DecidableEq, Repr

/-- Effective 4D `K_4` after applying the sign-consistent shift `k4Bare + Delta A_2/(4pi)^2`. -/
def MatchedCollarAccounting.k4Eff (m : MatchedCollarAccounting) : Rat :=
  m.k4Bare + deltaA2Over16Pi2 m.shift

/-- Fixed-area log-density exponent `w_4 = (K_4^{eff} - 1) / 2` (v5 Eq. 5.106). -/
def MatchedCollarAccounting.w4 (m : MatchedCollarAccounting) : Rat :=
  (m.k4Eff - 1) / 2

/-- Band-integrated clock entropy coefficient `c_D = w_4 + 1` (v5 Eq. 5.108). -/
def MatchedCollarAccounting.cD (m : MatchedCollarAccounting) : Rat :=
  m.w4 + 1

/-- Fixed-mass Sen logarithmic entropy coefficient `c_M = c_D - 1 + 1/2` (v5 Eq. 5.116). -/
def MatchedCollarAccounting.cM (m : MatchedCollarAccounting) : Rat :=
  m.cD - 1 + (1 : Rat) / 2

/-- Clock-reading first moment `q = 2 * c_D / (2 * c_D + 1)` (v5 Eq. 5.108). -/
def MatchedCollarAccounting.qParam (m : MatchedCollarAccounting) : Rat :=
  (2 * m.cD) / (2 * m.cD + 1)

/-- Algebraic identities linking `c_D` and `c_M` directly to `k4Eff`:
`c_D = (k4Eff + 1) / 2` and `c_M = k4Eff / 2`. -/
theorem matchedCollar_cD_and_cM_identities (m : MatchedCollarAccounting) :
    m.cD = (m.k4Eff + 1) / 2 ∧ m.cM = m.k4Eff / 2 := by
  unfold MatchedCollarAccounting.cM MatchedCollarAccounting.cD MatchedCollarAccounting.w4
  rw [Rat.div_def, Rat.div_def, Rat.div_def]
  grind

/-- Exact linear sensitivity of `c_M` to the 4D cross-term shift:
`c_M - k4Bare / 2 = deltaA2Over16Pi2 shift / 2`. -/
theorem matchedCollar_cM_shift (m : MatchedCollarAccounting) :
    m.cM - m.k4Bare / 2 = deltaA2Over16Pi2 m.shift / 2 := by
  rw [(matchedCollar_cD_and_cM_identities m).2]
  unfold MatchedCollarAccounting.k4Eff
  rw [Rat.div_def, Rat.div_def, Rat.div_def]
  grind

-- ============================================================================
-- Part V: Concrete Non-Vacuity Witnesses & Dichotomy Theorems
-- ============================================================================

/-- Non-vacuity witness 1: Smooth / bare FPS 4D Schwarzschild baseline (`K_4 = 212/45`,
no collar shift), reproducing the rational arithmetic of Chandrasekaran v5
Eqs. `(5.106)-(5.116)` and Sen `1205.0971`. Numerical equality of Euler
integrals alone does not identify the interior clock fluctuation space or
measure with Sen's asymptotically flat mixed-ensemble path integral. -/
def baselineSchwarzschild : MatchedCollarAccounting where
  k4Bare := (212 : Rat) / 45
  shift := { rBg := 0, vBg := 2, deltaA1 := 0 }

/-- Baseline Schwarzschild verification: `K_4 = 212/45`, `w_4 = 167/90`, `c_D = 257/90`,
`q = 257/302`, `c_M = 106/45`. -/
theorem baseline_schwarzschild_values :
    baselineSchwarzschild.k4Eff = (212 : Rat) / 45 ∧
    baselineSchwarzschild.w4 = (167 : Rat) / 90 ∧
    baselineSchwarzschild.cD = (257 : Rat) / 90 ∧
    baselineSchwarzschild.qParam = (257 : Rat) / 302 ∧
    baselineSchwarzschild.cM = (106 : Rat) / 45 := by
  simp only [baselineSchwarzschild, MatchedCollarAccounting.qParam, MatchedCollarAccounting.cM,
    MatchedCollarAccounting.cD, MatchedCollarAccounting.w4, MatchedCollarAccounting.k4Eff,
    deltaA2Over16Pi2, bgFactor]
  grind

/-- Concrete `C_alpha x S^2` Ch.A background factor (`R_bg = 2, V_bg = 0, deltaA1 = +2`). -/
def cAlphaS2ChAFactor : BackgroundChannelFactor where
  rBg := 2
  vBg := 0
  deltaA1 := 2

/-- Non-vacuity witness 2: Lichnerowicz `Delta_L` directly on `C_alpha x S^2`
(`K_4^{Lich, bare} = -13/9`, shifted by `+2/3` to `-7/9`). -/
def cAlphaS2LichnerowiczAccounting : MatchedCollarAccounting where
  k4Bare := -(13 : Rat) / 9
  shift := cAlphaS2ChAFactor

/-- Full 4-channel Lichnerowicz `C_alpha x S^2` decomposition (`R_bg = 2`;
`V_bg = (0, 1, 4, 0)` on Ch.A, B, C, D) and exact `+2/3` shift upon dropping Ch.A excess `2`:
bare sum `(-11/9) + (8/9) + (-11/9) + (1/9) = -13/9` shifts to
`(-5/9) + (8/9) + (-11/9) + (1/9) = -7/9`. -/
theorem cAlphaS2_lichnerowicz_four_channel_shift :
    bgFactor cAlphaS2ChAFactor = (1 : Rat) / 3 ∧
    deltaA2Over16Pi2 cAlphaS2ChAFactor = (2 : Rat) / 3 ∧
    cAlphaS2LichnerowiczAccounting.k4Eff = -(7 : Rat) / 9 ∧
    (-(11 : Rat) / 9 + 8 / 9 - 11 / 9 + 1 / 9 = -(13 : Rat) / 9) ∧
    (-(5 : Rat) / 9 + 8 / 9 - 11 / 9 + 1 / 9 = -(7 : Rat) / 9) := by
  unfold cAlphaS2LichnerowiczAccounting cAlphaS2ChAFactor MatchedCollarAccounting.k4Eff
    deltaA2Over16Pi2 bgFactor
  grind

/-- Non-vacuity witness 3: **Counterfactual continued-branch grafting diagnostic**
adding `C_alpha x S^2`'s `+2/3` product-space shift onto the `212/45` baseline
(`K_4 + 2/3 = 242/45`, `c_M = 121/45`). This is strictly a counterfactual
diagnostic, NOT a physical Schwarzschild prediction: transplanting the
product-space jump to Schwarzschild requires separate justification. -/
def cAlphaS2GraftedConsistent : MatchedCollarAccounting where
  k4Bare := (212 : Rat) / 45
  shift := cAlphaS2ChAFactor

/-- Counterfactual continued-branch grafting diagnostic comparing Audit 29's sign
convention with the additive heat-trace continuation on `K_4 = 212/45`:
- Under the continued-branch `(1 - alpha d/dalpha)` operator
  (`K_4 + Delta A_2/(4pi)^2`): `Delta A_2/(4pi)^2 = +2/3` shifts `K_4: 212/45 -> 242/45`
  and `c_M: 106/45 -> 121/45` (`+1/3`). This is a counterfactual continued-branch
  diagnostic (`J ≠ 0` at `alpha = 1`), NOT a physical Schwarzschild value.
- Under Audit 29's subtracted formula `K_4 - Delta_FM` (which conflates
  `(alpha d/dalpha - 1)` for `W_eff = -log Z` with `(1 - alpha d/dalpha)` for
  `log Z`): `212/45 - 2/3 = 182/45`, `c_D = 227/90`, `q = 227/272`,
  `c_M = 91/45` (`-1/3`).
- The exact sign-inversion gap in `c_M` is `121/45 - 91/45 = 2/3`.
Lean certifies only the exact rational arithmetic on the algebraic continued
branch; whether the physical replica entropy admits that continuation or
whether the product-space jump transfers to Schwarzschild remains open. -/
theorem cAlphaS2_consistent_vs_audit29_sign :
    cAlphaS2GraftedConsistent.k4Eff = (242 : Rat) / 45 ∧
    cAlphaS2GraftedConsistent.cM = (121 : Rat) / 45 ∧
    ((212 : Rat) / 45 - deltaA2Over16Pi2 cAlphaS2ChAFactor = (182 : Rat) / 45) ∧
    (((182 : Rat) / 45 + 1) / 2 = (227 : Rat) / 90) ∧
    ((2 * ((227 : Rat) / 90)) / (2 * ((227 : Rat) / 90) + 1) = (227 : Rat) / 272) ∧
    (((182 : Rat) / 45) / 2 = (91 : Rat) / 45) ∧
    (cAlphaS2GraftedConsistent.cM - (91 : Rat) / 45 = (2 : Rat) / 3) := by
  simp only [cAlphaS2GraftedConsistent, cAlphaS2ChAFactor, MatchedCollarAccounting.cM,
    MatchedCollarAccounting.cD, MatchedCollarAccounting.w4, MatchedCollarAccounting.k4Eff,
    deltaA2Over16Pi2, bgFactor]
  grind

/-- Concrete 4D Ricci-flat Schwarzschild non-SUSY channel factor (`R_bg = 0, V_bg = +2`
on BOTH Ch.A in `Delta_L` and Ch.C in `O_EH + O_gf`, with `deltaA1 = +2`). -/
def schwarzschildNonSusyFactor : BackgroundChannelFactor where
  rBg := 0
  vBg := 2
  deltaA1 := 2

/-- Non-vacuity witness 4: 4D Ricci-flat Schwarzschild metric sector after dropping
non-SUSY excess `2` (equivalently adding `O_brane` on Ch.C, matching Ageev
`2612.15375v1` Eqs. E.3-E.4 `delta K_4 = -4` at first order in `n - 1`).
Because `int K_exc^2 dA ~ (n - 1)^2 / delta^2` enters at `O((n - 1)^2)`, this
captures the linear `n = 1` derivative response rather than an exact finite-`n`
affine formula. -/
def schwarzschildNonSusyAccounting : MatchedCollarAccounting where
  k4Bare := (212 : Rat) / 45
  shift := schwarzschildNonSusyFactor

/-- Exact 4D Ricci-flat Schwarzschild first-order `Delta K_4 = -4` theorem
(metric/ghost sector on a totally geodesic bolt, conditional on the
nondegenerate spin-covariance relation `c_M = K_4 / 2`):
`bgFactor = -2`, `Delta K_4 = (+2) * (-2) = -4`, shifting `K_4: 212/45 -> 32/45`,
`w_4: 167/90 -> -13/90`, `c_D: 257/90 -> 77/90`, `q: 257/302 -> 77/122`,
and `c_M: 106/45 -> 16/45` (`Delta c_M = -2`). -/
theorem schwarzschild_nonSusy_drop_shift :
    bgFactor schwarzschildNonSusyFactor = -2 ∧
    deltaA2Over16Pi2 schwarzschildNonSusyFactor = -4 ∧
    schwarzschildNonSusyAccounting.k4Eff = (32 : Rat) / 45 ∧
    schwarzschildNonSusyAccounting.w4 = -(13 : Rat) / 90 ∧
    schwarzschildNonSusyAccounting.cD = (77 : Rat) / 90 ∧
    schwarzschildNonSusyAccounting.qParam = (77 : Rat) / 122 ∧
    schwarzschildNonSusyAccounting.cM = (16 : Rat) / 45 ∧
    schwarzschildNonSusyAccounting.cM - baselineSchwarzschild.cM = -2 := by
  simp only [schwarzschildNonSusyAccounting, schwarzschildNonSusyFactor, baselineSchwarzschild,
    MatchedCollarAccounting.qParam, MatchedCollarAccounting.cM, MatchedCollarAccounting.cD,
    MatchedCollarAccounting.w4, MatchedCollarAccounting.k4Eff, deltaA2Over16Pi2, bgFactor]
  grind

/-- Zero-background-factor placeholder under the naive 4D bulk-product ansatz
(`rBg = R_4 = 0, vBg = 0`, illustrative `deltaA1 = -4`). This does NOT encode a
proved ghost decoupling on warped 4D Schwarzschild, and must NOT be added on top
of a `212/45` FPS baseline (which already contains the ghost Krein value). -/
def bulkProductZeroBgFactor : BackgroundChannelFactor where
  rBg := 0
  vBg := 0
  deltaA1 := -4

/-- Naive bulk-product ansatz algebraic identity: whenever `rBg = 0` and `vBg = 0`
are *assumed*, `bgFactor = 0` and `deltaA2Over16Pi2 = 0` for any `deltaA1`.

Scope warning: this does NOT prove that a codimension-2 ghost tip boundary-condition
shift vanishes on warped 4D Schwarzschild, where `R[q]` or `R_{0101} = R[q]/2 ≠ 0`
can enter `a_4` (cf. Fursaev's sharp-cone curvature terms). Whether the warped
4D Schwarzschild ghost sector generates an additional `chi(S)` contribution
remains an OPEN analytic question. -/
theorem bulk_product_ansatz_zero_bg_factor_vanishes (deltaA1 : Rat) :
    let b : BackgroundChannelFactor := { rBg := 0, vBg := 0, deltaA1 := deltaA1 }
    bgFactor b = 0 ∧ deltaA2Over16Pi2 b = 0 := by
  dsimp only
  unfold deltaA2Over16Pi2 bgFactor
  dsimp only
  grind

/-- Non-double-counting theorem for the de Donder vector ghost
(`ghCone.cCurv = -1, ghTrans.cCurv = 0`): because the smooth FPS value already
equals the Krein-shifted matched-collar orbifold slope (`-10/3` across the ghost
sector), adding a Krein-minus-Friedrichs jump (`-4`) on top of an FPS baseline
(`212/45`) double-counts the ghost Krein shift. -/
theorem ghost_fps_equals_krein_no_double_count (op : GravityOperatorSpec)
    (hghCone : op.ghCone.cCurv = -1) (hghTrans : op.ghTrans.cCurv = 0) :
    channelMatchedCollarOrbifoldSlope op.ghCone = channelFpsSlope op.ghCone ∧
    ghostSectorSlope op channelMatchedCollarOrbifoldSlope =
      ghostSectorSlope op channelFpsSlope ∧
    ghostSectorSlope op channelFpsSlope = -(10 : Rat) / 3 ∧
    ghostSectorSlope op channelMatchedCollarOrbifoldSlope -
      ghostSectorSlope op channelFriedrichsSlope = -4 := by
  have hcone_susy : channelIsSusyProtected op.ghCone := by
    unfold channelIsSusyProtected
    rcases op.ghCone_shape with ⟨_, _, hg3⟩
    right
    omega
  have hcone_eq := susy_channel_matched_equals_fps op.ghCone hcone_susy
  have hgh := unification_2d_ghost_krein_jump op hghCone hghTrans
  have hfps_eq : ghostSectorSlope op channelMatchedCollarOrbifoldSlope =
      ghostSectorSlope op channelFpsSlope := by
    rw [hgh.1, hgh.2.1]
  exact ⟨hcone_eq, hfps_eq, hgh.2.1, hgh.2.2⟩

/-- Parametric background dichotomy theorem: the IDENTICAL 2D non-SUSY drop `deltaA1 = +2`
produces opposite-sign 4D `A_2` cross-term shifts (`+2/3 > 0` on `C_alpha x S^2` vs.
`-4 < 0` on 4D Ricci-flat Schwarzschild, exact ratio `-6`), because `(1/6 R_bg - V_bg)`
changes sign from `+1/3` to `-2`. -/
theorem dichotomy_schwarzschild_vs_cAlphaS2 :
    cAlphaS2ChAFactor.deltaA1 = schwarzschildNonSusyFactor.deltaA1 ∧
    0 < deltaA2Over16Pi2 cAlphaS2ChAFactor ∧
    deltaA2Over16Pi2 schwarzschildNonSusyFactor < 0 ∧
    deltaA2Over16Pi2 schwarzschildNonSusyFactor =
      (-6 : Rat) * deltaA2Over16Pi2 cAlphaS2ChAFactor := by
  unfold cAlphaS2ChAFactor schwarzschildNonSusyFactor deltaA2Over16Pi2 bgFactor
  grind

-- ============================================================================
-- Part VI: First-Order Replica Flatness Sum Rule & General-chi Bolt Theorems
-- ============================================================================

/-- First-order replica flatness and entropy restoration sum rule for the local
affine expansion `A(n) = n * B + (1 - n) * C` (modelling
`A(n) = n * B + (1 - n) * C + O((n - 1)^2)` in the `log Z` heat-trace convention;
NOT an exact finite-`n` identity because quadratic curvature terms
`int K_exc^2 dA` enter at `O((n - 1)^2)`), together with an omitted sector
`X(n)` parameterized by its single-copy normalization `xVal = X(1)` and
first-order slope `xPrime = X'(1)`:
1. `n * B + (1 - n) * C = B + (B - C) * (n - 1)`, so the first-order slope
   `A'(1)` equals `B - C`.
2. **First-order flatness alone** (`(B - C) + xPrime = 0`) holds iff
   `xPrime = -(B - C)` (`-4` on `(212/45, 32/45)`).
3. **Replica entropy restoration alone** (`C + (xVal - xPrime) = B`, since
   `(1 - n d_n) X|_{n=1} = X(1) - X'(1)`) holds iff `xVal - xPrime = B - C`
   (`+4` on `(212/45, 32/45)`). This does NOT require flatness: explicitly
   witnessed by `xVal = 4, xPrime = 0`, which restores `32/45 + (4 - 0) = 212/45`
   while leaving `(212/45 - 32/45) + 0 ≠ 0`.
4. **Simultaneous first-order flatness and unchanged-`n=1`-baseline entropy
   restoration** holds iff BOTH `xPrime = -(B - C)` (`-4`) AND `xVal = 0`.
Conditionally: under H1-H5 (Ricci-flat near `S`, totally geodesic `S`, FPS
ordering `t << delta^2` at linear order in `1 - n`, metric sector only, and
quasi-Euclidean section for Kerr, assuming the smooth baseline `B = 212/45`),
the frozen-embedding metric Hessian gives `K_4 = 32/45`. This is a conditional
sum rule, NOT a proof that `X(n) = 0` or that v5 is unconditionally inconsistent. -/
theorem fixed_area_first_order_flatness_sum_rule (n B C xVal xPrime : Rat) :
    (n * B + (1 - n) * C = B + (B - C) * (n - 1)) ∧
    ((B - C) + xPrime = 0 ↔ xPrime = -(B - C)) ∧
    (C + (xVal - xPrime) = B ↔ xVal - xPrime = B - C) ∧
    (((B - C) + xPrime = 0 ∧ C + (xVal - xPrime) = B) ↔
      (xPrime = -(B - C) ∧ xVal = 0)) ∧
    ((212 : Rat) / 45 - (32 : Rat) / 45 = 4) ∧
    (((212 : Rat) / 45 - (32 : Rat) / 45) + xPrime = 0 ↔ xPrime = -4) ∧
    (((32 : Rat) / 45) + (xVal - xPrime) = (212 : Rat) / 45 ↔ xVal - xPrime = 4) ∧
    ((((212 : Rat) / 45 - (32 : Rat) / 45) + xPrime = 0 ∧
      ((32 : Rat) / 45) + (xVal - xPrime) = (212 : Rat) / 45) ↔
        (xPrime = -4 ∧ xVal = 0)) ∧
    (((32 : Rat) / 45) + ((4 : Rat) - (0 : Rat)) = (212 : Rat) / 45 ∧
      ((212 : Rat) / 45 - (32 : Rat) / 45) + (0 : Rat) ≠ 0) := by
  grind

/-- Subtracting one shared scale-independent area zero mode (`B -> B - 1`,
`C -> C - 1`, corresponding to `k_{n,perp} - n * k_{1,perp} = k_n - n * k_1 + n - 1`)
preserves the first-order replica slope `B - C` identically; on the
Schwarzschild pair `(212/45, 32/45)` it shifts to `(167/45, -13/45)` while
keeping `B - C = +4`. -/
theorem shared_area_zero_mode_preserves_shift (B C : Rat) :
    (B - 1) - (C - 1) = B - C ∧
    (((212 : Rat) / 45 - 1) = (167 : Rat) / 45) ∧
    (((32 : Rat) / 45 - 1) = -(13 : Rat) / 45) ∧
    (((212 : Rat) / 45 - 1) - ((32 : Rat) / 45 - 1) = 4) := by
  grind

/-- General Euler-characteristic `chi` scaling for a smooth compact boundaryless
**totally geodesic** Ricci-flat bolt (`H = 0` and `II = 0`, where the Gauss
equation yields `R_parallel = R[q]`):
`K_4^{bare}(chi) = (106/45) * chi`, `K_4^{brane}(chi) = (16/45) * chi`,
and `Delta K_4(chi) = K_4^{brane}(chi) - K_4^{bare}(chi) = -2 * chi`,
specializing at `chi = 2` (`S^2`) to `212/45`, `32/45`, and `-4`. -/
theorem totally_geodesic_bolt_k4_shift (chi : Rat) :
    let k4BareChi : Rat := (106 : Rat) / 45 * chi
    let k4BraneChi : Rat := (16 : Rat) / 45 * chi
    (k4BraneChi - k4BareChi = -2 * chi) ∧
    ((106 : Rat) / 45 * 2 = (212 : Rat) / 45) ∧
    ((16 : Rat) / 45 * 2 = (32 : Rat) / 45) ∧
    ((16 : Rat) / 45 * 2 - (106 : Rat) / 45 * 2 = -4) := by
  grind

/-- Gauss-equation extrinsic-curvature qualification for a general smooth compact
boundaryless Ricci-flat surface `S` with Euler characteristic `chi`, normalized
integrated mean-curvature squared `intH2 = (1 / (2*pi)) * int_S |H|^2 dA`, and
normalized second-fundamental-form squared `intII2 = (1 / (2*pi)) * int_S |II|^2 dA`:
`Delta K_4 = -2 * chi + (intH2 - intII2)`.
The topological value `-2 * chi` holds when `S` is totally geodesic
(`intH2 = 0 ∧ intII2 = 0`), whereas minimality alone (`intH2 = 0`) with nonzero
second fundamental form (`0 < intII2`) strictly shifts `Delta K_4` below `-2 * chi`. -/
theorem gauss_bolt_extrinsic_defect (chi intH2 intII2 : Rat) :
    let deltaK4 : Rat := -2 * chi + (intH2 - intII2)
    (intH2 = 0 ∧ intII2 = 0 → deltaK4 = -2 * chi) ∧
    (intH2 = 0 ∧ 0 < intII2 → deltaK4 < -2 * chi) ∧
    (deltaK4 = -2 * chi ↔ intH2 = intII2) := by
  grind

end CollarHeatKernelBookkeeping
