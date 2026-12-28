-- SPDX-License-Identifier: MIT
import Init.Data.Rat.Lemmas
import Init.Grind.Ordered.Rat

/-! Core Lean 4.36.0 (Init-only) formalization for Q04 (C09 / T07):
1. All-`ell` (`L = ell(ell + 1) >= 0`) warped 4D Schwarzschild sharp-cone
   coupled `3x3` ghost Frobenius solution `(a_2, c_3_hat, b_4)` for all `n > 1`,
   exact denominator positivity `2 n - 1 > 0`, uniqueness, and `L`-independence
   of the leading Friedrichs divergence `2 div(v_F) ~ 2 (1 - 1/n) r^{-1/n}`
   with diverging radial `H^1` exponent `-1 - 2/n < -1` versus finite
   tangential `S^2` `H^1` exponent `1 - 2/n > -1`.
2. Gate G5 sharp-cone boundary-trace (`P h|_S`) divergence on genuine Ch.D
   (`S^2` surface-trace `h_T`) perturbations (`(1 - n)/n < 0` for all `n > 1`,
   contrasted with cyclic `k = n` giving `0` and deficit `0 < n < 1` giving
   `> 0`), sharply distinguished from the pure-gauge Friedrichs ghost image
   `h = L v_F`: on `L v_F`, the `S^2` surface trace `h_T(L v_F)` vanishes on
   the flat cone and enters at `r^{2 - 1/n}` on warped Schwarzschild, so
   `P(L v_F)` has exponent `1 - 1/n > 0` and vanishes at `r = 0` (matching
   `-J v_F|_S = 0` — the smooth Ward identity SURVIVES at `r = 0`), whereas
   the `r^{-1/n}` `H^1` obstruction lives in the 2D normal-plane trace
   `2 div_{2D}(v_F)` (Ch.A trace `D_0`, not `h_T`).

All proofs operate directly over Lean 4.36.0's exact rational field `Rat`
(`Init.Data.Rat.Lemmas`, `Init.Grind.Ordered.Rat`) with zero external
dependencies and zero custom axioms.

Scope: This file certifies exact rational Frobenius equations, denominator
positivity, uniqueness, leading divergence coefficients, and radial/tangential
Sobolev power-law exponents. Convergence of the full asymptotic series,
non-radial regularity away from `r = 0`, and distributional redefinitions of
`P^\dagger J^{-1} P` on singular manifolds remain separate analytic obligations.
-/

namespace AllEllBrstAndSharpConeTrace

-- ============================================================================
-- Part I: Exact Rational Helpers
-- ============================================================================

private theorem rat_sq (x : Rat) : x ^ 2 = x * x := by
  rw [Rat.pow_succ, Rat.pow_succ, Rat.pow_zero, Rat.one_mul]

private theorem rat_div_pos {a b : Rat} (ha : 0 < a) (hb : 0 < b) : 0 < a / b := by
  rw [Rat.div_def]
  exact Rat.mul_pos ha (Rat.inv_pos.mpr hb)

private theorem rat_mul_ne_zero {a b : Rat} (ha : a ≠ 0) (hb : b ≠ 0) : a * b ≠ 0 := by
  intro hz
  rcases Rat.mul_eq_zero.mp hz with h0 | h0
  · exact ha h0
  · exact hb h0

-- ============================================================================
-- Part II: All-ell Warped Ghost Coupled 3x3 Radial Frobenius System
-- ============================================================================

/-- Leading Friedrichs ghost radial index `nu_tilde(n) = 1 - 1 / n` on the
`n > 1` replica cone `f(r) = n r (1 - r^2 / 6 + ...)`. -/
def nuTilde (n : Rat) : Rat :=
  1 - 1 / n

/-- Radial `L^2(r dr)` integrand power `2 p + 1` for `r^p`. -/
def radialL2Exp (p : Rat) : Rat :=
  2 * p + 1

/-- Radial `H^1(r dr)` gradient integrand power `2 (p - 1) + 1 = 2 p - 1` for `r^p`. -/
def radialH1Exp (p : Rat) : Rat :=
  2 * (p - 1) + 1

/-- Exact rational Frobenius coefficient `a_2(n, L)` of `v_+(r) = r^{nu_tilde}(1 + a_2 r^2)`
in the coupled `3x3` warped Schwarzschild ghost system. -/
def solA2 (n L : Rat) : Rat :=
  (3 * L * n ^ 2 - 4 * n ^ 2 + 3 * n + 1) / (12 * n * (2 * n - 1))

/-- Exact rational Frobenius coefficient `c_3_hat(n)` of
`v_S(r) = sqrt(2 L) * c_3_hat * r^{nu_tilde + 3}`. -/
def solC3Coeff (n : Rat) : Rat :=
  -n / (16 * (2 * n - 1))

/-- Exact rational Frobenius coefficient `b_4(n)` of `v_-(r) = b_4 * r^{nu_tilde + 4}`. -/
def solB4Vm (n : Rat) : Rat :=
  n / (48 * (2 * n - 1))

/-- Leading coupled `3x3` radial Frobenius residual for `v_+` (coefficient of `r^{nu_tilde}`). -/
def frobResP (n L a2 : Rat) : Rat :=
  L + (-8 + 4 / n) * a2 - (4 : Rat) / 3 + 1 / n + 1 / (3 * n ^ 2)

/-- Leading coupled `3x3` radial Frobenius residual for `v_S`
(coefficient of `sqrt(2 L) * r^{nu_tilde + 1}`). -/
def frobResS (n c3 : Rat) : Rat :=
  (-16 + 8 / n) * c3 - (1 : Rat) / 2

/-- Leading coupled `3x3` radial Frobenius residual for `v_-`
(coefficient of `r^{nu_tilde + 2}`). -/
def frobResM (n b4 : Rat) : Rat :=
  (-24 + 12 / n) * b4 + (1 : Rat) / 4

/-- Strict positivity of all Frobenius denominators for every `n > 1`:
`2 n - 1 > 0`, `12 n (2 n - 1) > 0`, `16 (2 n - 1) > 0`, and `48 (2 n - 1) > 0`,
together with strict sign certification `solC3Coeff n < 0` and `0 < solB4Vm n`. -/
theorem warped_ghost_frobenius_den_pos {n : Rat} (hn : 1 < n) :
    (0 < 2 * n - 1) ∧
    (0 < 12 * n * (2 * n - 1)) ∧
    (0 < 16 * (2 * n - 1)) ∧
    (0 < 48 * (2 * n - 1)) ∧
    (solC3Coeff n < 0 ∧ 0 < solB4Vm n) := by
  have h2nm1 : 0 < 2 * n - 1 := by grind
  have hn0 : 0 < n := by grind
  have h12n : 0 < 12 * n := by grind
  have h12den : 0 < 12 * n * (2 * n - 1) := Rat.mul_pos h12n h2nm1
  have h16den : 0 < 16 * (2 * n - 1) := by grind
  have h48den : 0 < 48 * (2 * n - 1) := by grind
  refine ⟨h2nm1, h12den, h16den, h48den, ?_⟩
  unfold solC3Coeff solB4Vm
  have hc3pos : 0 < n / (16 * (2 * n - 1)) := rat_div_pos hn0 h16den
  have hb4pos : 0 < n / (48 * (2 * n - 1)) := rat_div_pos hn0 h48den
  refine ⟨?_, hb4pos⟩
  simp only [Rat.div_def] at hc3pos ⊢
  grind

/-- Exact verification and uniqueness of the coupled `3x3` warped ghost
Frobenius solution `(solA2 n L, solC3Coeff n, solB4Vm n)` for ALL `L : Rat`
and ALL `n > 1`, in both rational and cleared-denominator forms. -/
theorem warped_ghost_frobenius_sol_verified {n : Rat} (L : Rat) (hn : 1 < n) :
    (frobResP n L (solA2 n L) = 0 ∧
      frobResS n (solC3Coeff n) = 0 ∧
      frobResM n (solB4Vm n) = 0) ∧
    (3 * n ^ 2 * L + 12 * n * (1 - 2 * n) * solA2 n L - 4 * n ^ 2 + 3 * n + 1 = 0 ∧
      16 * (1 - 2 * n) * solC3Coeff n - n = 0 ∧
      48 * (1 - 2 * n) * solB4Vm n + n = 0) ∧
    (∀ a2 c3 b4 : Rat,
      frobResP n L a2 = 0 ∧ frobResS n c3 = 0 ∧ frobResM n b4 = 0 →
      a2 = solA2 n L ∧ c3 = solC3Coeff n ∧ b4 = solB4Vm n) := by
  have hden := warped_ghost_frobenius_den_pos hn
  have hn0 : n ≠ 0 := by grind
  have h2nm1 : 2 * n - 1 ≠ 0 := by grind
  have h12den : 12 * n * (2 * n - 1) ≠ 0 := by grind
  have h16den : 16 * (2 * n - 1) ≠ 0 := by grind
  have h48den : 48 * (2 * n - 1) ≠ 0 := by grind
  have h3n2 : 3 * (n * n) ≠ 0 := rat_mul_ne_zero (by grind) (rat_mul_ne_zero hn0 hn0)
  have hin : n⁻¹ * n = 1 := Rat.inv_mul_cancel n hn0
  have hi3n2 : (3 * (n * n))⁻¹ * (3 * (n * n)) = 1 := Rat.inv_mul_cancel _ h3n2
  have hi12 : (12 * n * (2 * n - 1))⁻¹ * (12 * n * (2 * n - 1)) = 1 := Rat.inv_mul_cancel _ h12den
  have hi16 : (16 * (2 * n - 1))⁻¹ * (16 * (2 * n - 1)) = 1 := Rat.inv_mul_cancel _ h16den
  have hi48 : (48 * (2 * n - 1))⁻¹ * (48 * (2 * n - 1)) = 1 := Rat.inv_mul_cancel _ h48den
  refine ⟨?_, ?_, ?_⟩
  · unfold frobResP frobResS frobResM solA2 solC3Coeff solB4Vm
    simp only [rat_sq, Rat.div_def]
    grind
  · unfold solA2 solC3Coeff solB4Vm
    simp only [rat_sq, Rat.div_def]
    grind
  · intro a2 c3 b4 ⟨hp, hS, hm⟩
    unfold frobResP at hp
    unfold frobResS at hS
    unfold frobResM at hm
    unfold solA2 solC3Coeff solB4Vm
    have hp_cl : 12 * n * (2 * n - 1) * a2 = 3 * L * (n * n) - 4 * (n * n) + 3 * n + 1 := by
      have hm1 := congrArg (fun z => 3 * (n * n) * z) hp
      simp only [rat_sq, Rat.div_def] at hm1
      grind
    have hS_cl : 16 * (2 * n - 1) * c3 = -n := by
      have hm2 := congrArg (fun z => 2 * n * z) hS
      simp only [Rat.div_def] at hm2
      grind
    have hm_cl : 48 * (2 * n - 1) * b4 = n := by
      have hm3 := congrArg (fun z => 4 * n * z) hm
      simp only [Rat.div_def] at hm3
      grind
    refine ⟨?_, ?_, ?_⟩
    · have h1 := congrArg (fun z => (12 * n * (2 * n - 1))⁻¹ * z) hp_cl
      simp only [rat_sq, Rat.div_def]
      grind
    · have h2 := congrArg (fun z => (16 * (2 * n - 1))⁻¹ * z) hS_cl
      simp only [Rat.div_def]
      grind
    · have h3 := congrArg (fun z => (48 * (2 * n - 1))⁻¹ * z) hm_cl
      simp only [Rat.div_def]
      grind

/-- All-`ell` `L`-independence of the Friedrichs ghost divergence obstruction:
1. For every `n > 1` and every `L >= 0`, the leading coefficient of `2 div(v_F)`
   at `r^{-1/n}` is `nuTilde n + (n - 1) / n = 2 (1 - 1 / n) > 0`, completely
   independent of `L`.
2. Subleading `v_+` correction enters at `r^{nu_tilde + 1}` (`+2` powers softer
   than `-1/n`), while both `v_S` (`r^{nu_tilde + 3}`) and `A_{1,-1} v_-`
   (`r^{nu_tilde + 3}`) enter `+4` powers softer than `-1/n`.
3. Radial `H^1(r dr)` gradient energy exponent of `r^{-1/n}` is
   `-1 - 2 / n < -1` (diverges for all `n > 1`), whereas the tangential `S^2`
   `H^1(r dr)` exponent (weighting `L / b^2`) is `1 - 2 / n > -1` (finite for
   all `n > 1` and all `L >= 0`). -/
theorem all_ell_two_div_lead_independent_of_L {n : Rat} (L : Rat) (hn : 1 < n) :
    let twoDivLead : Rat := nuTilde n + (n - 1) / n
    (twoDivLead = 2 * (1 - 1 / n) ∧ 0 < twoDivLead) ∧
    ((nuTilde n + 1) - (-(1 / n)) = 2 ∧
      (nuTilde n + 3) - (-(1 / n)) = 4) ∧
    (radialH1Exp (-(1 / n)) = -1 - 2 / n ∧ radialH1Exp (-(1 / n)) < -1) ∧
    (radialL2Exp (-(1 / n)) = 1 - 2 / n ∧ -1 < radialL2Exp (-(1 / n))) ∧
    (0 ≤ L → 0 ≤ L * twoDivLead) := by
  have hn0 : n ≠ 0 := by grind
  have hnpos : 0 < n := by grind
  have h1n : 0 < 1 / n := rat_div_pos (by grind) hnpos
  have h1nlt1 : 1 / n < 1 := by
    have hmul : (1 / n) * n < 1 * n := by
      have hin : n⁻¹ * n = 1 := Rat.inv_mul_cancel n hn0
      simp only [Rat.div_def]
      grind
    have hin : n⁻¹ * n = 1 := Rat.inv_mul_cancel n hn0
    have hinvpos : 0 < n⁻¹ := Rat.inv_pos.mpr hnpos
    have hlt := Rat.mul_lt_mul_of_pos_left hn hinvpos
    simp only [Rat.div_def]
    grind
  have hin : n⁻¹ * n = 1 := Rat.inv_mul_cancel n hn0
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · unfold nuTilde
    simp only [Rat.div_def] at h1nlt1 ⊢
    grind
  · unfold nuTilde
    simp only [Rat.div_def]
    grind
  · unfold radialH1Exp
    simp only [Rat.div_def] at h1n ⊢
    grind
  · unfold radialL2Exp
    simp only [Rat.div_def] at h1nlt1 ⊢
    grind
  · intro hL
    have hlead : 0 < nuTilde n + (n - 1) / n := by
      unfold nuTilde
      simp only [Rat.div_def] at h1nlt1 ⊢
      grind
    exact Rat.mul_nonneg hL (Rat.le_of_lt hlead)

/-- Concrete `n = 2` angular-momentum witnesses (`ell = 0, 1, 2`, i.e.,
`L = 0, 2, 6`):
- `solA2 2 0 = -1/8`, `solA2 2 2 = 5/24`, `solA2 2 6 = 7/8`,
- `solC3Coeff 2 = -1/24`, `solB4Vm 2 = 1/72`,
- `2 (1 - 1/2) = 1`, radial `H^1` exponent `-2 < -1`, tangential `S^2` `H^1`
  exponent `0 > -1`. -/
theorem warped_ghost_frobenius_ell_witnesses :
    (solA2 2 0 = -(1 : Rat) / 8 ∧
      solA2 2 2 = (5 : Rat) / 24 ∧
      solA2 2 6 = (7 : Rat) / 8) ∧
    (solC3Coeff 2 = -(1 : Rat) / 24 ∧ solB4Vm 2 = (1 : Rat) / 72) ∧
    (2 * (1 - (1 : Rat) / 2) = 1 ∧
      radialH1Exp (-(1 : Rat) / 2) = -2 ∧
      radialL2Exp (-(1 : Rat) / 2) = 0) := by
  unfold solA2 solC3Coeff solB4Vm radialH1Exp radialL2Exp
  simp only [rat_sq, Rat.div_def]
  grind

-- ============================================================================
-- Part III: Gate G5 Sharp-Cone Trace Divergence vs. Pure-Gauge Survival
-- ============================================================================

/-- Gate G5 sharp-cone trace divergence on Ch.D (`P h_D = -(1/2) nabla h_D`):
1. For every `n > 1`, the `k = 1, s = 0` Friedrichs mode `h_D = r^{1/n}` has
   radial and azimuthal `P h_D` coefficient `-1 / (2 n) < 0` and power-law
   exponent `1 / n - 1 = (1 - n) / n < 0` (diverging pointwise at `r = 0`, with
   `|P h_D(eps)|^2` exponent `2 (1 - n) / n < 0`).
2. On the cyclic `n`-periodic mode `k = n` (`h_D = r^{n/n} = r^1`), the
   exponent is `n / n - 1 = 0` (finite).
3. On the deficit side `0 < n < 1`, `(1 - n) / n > 0` (vanishes at `r = 0`).
4. On the Ch.D Krein branch `r^{-1/n}`, the `P h_D` exponent `-1 / n - 1 < -1`
   diverges for EVERY `n > 0`. -/
theorem sharp_cone_PhD_diverges_for_all_n_gt_1 :
    (∀ n : Rat, 1 < n →
      (1 / n - 1 = (1 - n) / n) ∧
      ((1 - n) / n < 0) ∧
      (2 * ((1 - n) / n) < 0) ∧
      (-((1 : Rat) / 2) * (1 / n) = -(1 : Rat) / (2 * n) ∧ -(1 : Rat) / (2 * n) < 0) ∧
      (n / n - 1 = 0)) ∧
    (∀ n : Rat, 0 < n → n < 1 → 0 < (1 - n) / n) ∧
    (∀ n : Rat, 0 < n → -(1 / n) - 1 < -1) := by
  refine ⟨?_, ?_, ?_⟩
  · intro n hn
    have hn0 : n ≠ 0 := by grind
    have hnpos : 0 < n := by grind
    have hin : n⁻¹ * n = 1 := Rat.inv_mul_cancel n hn0
    have h2n : 2 * n ≠ 0 := rat_mul_ne_zero (by grind) hn0
    have hi2n : (2 * n)⁻¹ * (2 * n) = 1 := Rat.inv_mul_cancel _ h2n
    have hneg : (1 - n) / n < 0 := by
      have hpos : 0 < (n - 1) / n := rat_div_pos (by grind) hnpos
      simp only [Rat.div_def] at hpos ⊢
      grind
    have hcoeff : -(1 : Rat) / (2 * n) < 0 := by
      have hpos : 0 < (1 : Rat) / (2 * n) := rat_div_pos (by grind) (by grind)
      simp only [Rat.div_def] at hpos ⊢
      grind
    refine ⟨?_, hneg, by grind, ⟨?_, hcoeff⟩, ?_⟩
    · simp only [Rat.div_def]; grind
    · simp only [Rat.div_def]; grind
    · simp only [Rat.div_def]; grind
  · intro n hn0 hn1
    exact rat_div_pos (by grind) hn0
  · intro n hn0
    have hpos : 0 < 1 / n := rat_div_pos (by grind) hn0
    grind

/-- Gate G5 pure-gauge survival vs. 2D normal-plane `H^1` obstruction and Ch.D
metric-trace divergence on the `n > 1` warped Schwarzschild cone:
1. Pure-gauge Friedrichs ghost `v_F = r^{1 - 1/n}`:
   - `v_F` has exponent `nuTilde n = 1 - 1/n > 0` (`v_F(0) = 0`, `-J v_F|_S = 0`).
   - Its `S^2` surface trace `h_T(L v_F)` vanishes identically on the flat cone
     and enters at `2 r^{2 - 1/n}` (`4 (R_s'/R_s) v_r`, exponent `2 - 1/n > 1`)
     on warped Schwarzschild.
   - Hence `(P L v_F)_r = -(1/2) d_r(2 r^{2 - 1/n}) = -(2 - 1/n) r^{1 - 1/n}`
     and `(P L v_F)_1 = -(1/n) r^{1 - 1/n}` both carry strictly positive
     exponent `1 - 1/n = nuTilde n > 0`, vanishing as `r -> 0` and matching
     `-J v_F|_S = 0` (the smooth Ward identity SURVIVES at `r = 0`).
2. 2D normal-plane trace `2 div_{2D}(v_F)` (Ch.A trace `D_0`, NOT `h_T`):
   - Carries leading coefficient `2 (1 - 1/n) > 0` at exponent `-1/n`, whose
     radial `H^1` exponent `radialH1Exp (-1/n) = -1 - 2/n < -1` diverges for
     all `n > 1` (Gate G3).
3. Genuine Ch.D metric perturbations `h_T = r^{1/n}`:
   - `P h_D` carries exponent `(1 - n)/n = -nuTilde n < 0` and coefficient
     `-1 / (2 n) < 0`, diverging as `r -> 0` for all `n > 1`. -/
theorem sharp_cone_PLvF_survives_vs_2d_trace_h1_obstruction (n : Rat) (hn : 1 < n) :
    let hTExpWarped : Rat := 2 - 1 / n
    let plvWarpedExp : Rat := hTExpWarped - 1
    let plvWarpedRCoeff : Rat := -((1 : Rat) / 2) * (2 * hTExpWarped)
    let plvWarped1Coeff : Rat := -((1 : Rat) / 2) * (1 / n) * 2
    (0 < nuTilde n ∧ 1 < hTExpWarped) ∧
    (plvWarpedExp = nuTilde n ∧ 0 < plvWarpedExp ∧
      plvWarpedRCoeff = -(2 - 1 / n) ∧ plvWarped1Coeff = -(1 / n)) ∧
    (0 < 2 * nuTilde n ∧ radialH1Exp (-(1 / n)) = -1 - 2 / n ∧ radialH1Exp (-(1 / n)) < -1) ∧
    (1 / n - 1 = -nuTilde n ∧ (1 - n) / n < 0 ∧ -(1 : Rat) / (2 * n) < 0) := by
  have hn0 : n ≠ 0 := by grind
  have hnpos : 0 < n := by grind
  have hin : n⁻¹ * n = 1 := Rat.inv_mul_cancel n hn0
  have hnuPos : 0 < nuTilde n := by
    unfold nuTilde
    have hpos : 0 < (n - 1) / n := rat_div_pos (by grind) hnpos
    simp only [Rat.div_def] at hpos ⊢
    grind
  have h1nPos : 0 < 1 / n := rat_div_pos (by grind) hnpos
  have hphd := sharp_cone_PhD_diverges_for_all_n_gt_1.1 n hn
  refine ⟨⟨hnuPos, ?_⟩, ?_, ?_, ?_⟩
  · unfold nuTilde at hnuPos
    grind
  · unfold nuTilde at hnuPos ⊢
    simp only [Rat.div_def]
    grind
  · unfold radialH1Exp
    simp only [Rat.div_def] at h1nPos ⊢
    grind
  · refine ⟨?_, hphd.2.1, hphd.2.2.2.1.2⟩
    unfold nuTilde
    grind

/-- Gate G5 channel-by-channel Ch.B vs. Ch.D boundary-trace exponent asymmetry
at `k = 1` for every `n > 1`:
- Ch.B Friedrichs (`r^{1 - 1/n}`): `D^A h_B` exponent `nuTilde n > 0` (vanishes),
- Ch.B Krein (`r^{-(1 - 1/n)}`): exponent `-nuTilde n < 0` (diverges),
- Ch.D Friedrichs (`r^{1/n}`): `nabla h_D` exponent `1 / n - 1 = -nuTilde n < 0`
  (diverges with the exact same power as Ch.B Krein),
- Ch.D Krein (`r^{-1/n}`): `nabla h_D` exponent `-1 / n - 1 < -1` (diverges). -/
theorem sharp_cone_chB_vs_chD_trace_asymmetry (n : Rat) (hn : 1 < n) :
    (0 < nuTilde n) ∧
    (-nuTilde n < 0) ∧
    (1 / n - 1 = -nuTilde n ∧ 1 / n - 1 < 0) ∧
    (-(1 / n) - 1 < -1) := by
  have h1 := (sharp_cone_PLvF_survives_vs_2d_trace_h1_obstruction n hn).1.1
  have h2 := sharp_cone_PhD_diverges_for_all_n_gt_1.2.2 n (by grind)
  refine ⟨h1, by grind, ?_, h2⟩
  unfold nuTilde at h1 ⊢
  grind

end AllEllBrstAndSharpConeTrace
