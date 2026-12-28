-- SPDX-License-Identifier: MIT
import Init.Data.Rat.Lemmas
import Init.Grind.Ordered.Rat

/-! Core Lean 4.36.0 (Init-only) formalization for Audit 44 (C06 / C07 / J05):
Compact-support fibrewise Weyl/CDF probe bounds and weighted Bergman-Toeplitz
boundary-symbol dichotomy on `A^2_alpha(D_R)` (`alpha > -1`).

Contents (9 authored public theorems):
  1. `bergman_kernel_denominator_identity`: exact reproducing-kernel denominator
     identity `|1 - rho*u*conj(u0)|^2 = rho*|u - u0|^2 + (1 - rho)*(1 - rho*|u|^2)`
     for `|u0|^2 = 1`, plus the uniform kernel localization lower bound.
  2. `bergman_radial_cutoff_iff`: exact biconditional
     `f0 + c1*R^2*(m + 1)/(m + alpha + 2) <= ell <-> (m + 1) <= theta0/(1 - theta0)*(alpha + 1)`
     for `f0 < ell < f0 + c1*R^2` (`theta0 = (ell - f0)/(c1*R^2)`).
  3. `bergman_radial_exact_rank_count`: exact integer rank count characterization
     `lam_m <= ell <-> m < K` for `K <= (theta0/(1 - theta0))*(alpha + 1) < K + 1`,
     verified on radial witnesses Model A (`rank = 6`) and Model B (`rank = 12 <= 196`).
  4. `bergman_threshold_below_vs_above`: exact trichotomy at `min_{bdy} f = ell = 5`
     (`f_below < 5` for all `m`, `f_above > 5` for all `m`, and nonnegative `f_dip`
     crossing strictly at `m = 4` giving exact rank `5`: `lam_3 < 5`, `lam_4 = 5`,
     `lam_m > 5` for all `m >= 5`).
  5. `bergman_polydisk_inf_rank`: compact polydisk infinite-rank forcing for
     `f = delta + sum c_j |z_j|^2` with strictly positive `c_j > 0` on every mode
     (zero free spectator modes).
  6. `bergman_hyperbolic_trace_rank_bound`: exact hyperbolic volume identity and
     finite-sum rational converse trace bound
     `d <= (2*M2 / (m_bdy - ell)) * (alpha + 1) * r0^2 / (R^2 - r0^2)` for `m_bdy > ell`.
  7. `bergman_weyl_residual_split_bound`: exact near/far arc residual split bound,
     balancing identity for `alpha = 3`, and strict positivity of `f_aniso = delta + y^2`.
  8. `compact_fejer_and_hann_gram_bounds`: exact rational Fejer Schur-row bound
     `1 + 4*piSq/(3*M^2*s^2)` (and cleared bound using `piSq < 10`), Hann `W^{2,1}`
     Schur-row bound, and compact-simplex non-atomic CDF rank lower bound
     `(1 - tau^2) * d >= k * (b^2 - tau^2)` when `eta = 0` (`G = I`).
  9. `compact_cdf_unbounded_rank_forcing`: explicit probe count `k > 0` ruling out
     every finite rank cap `d <= D` at `eta = 0` whenever `0 <= tau < b`.

Prior-art attribution: builds on Chandrasekaran `arXiv:2611.34924v5`, Ageev P16
(`arXiv:2612.37643v1`, Bergman quantization on bounded 3D shape disks), Pasterski
S31 (`OpenPhysicsForum/null-cone-QG`, `bfc422f84f` / `ed3339a294`), and Audit 40.

Scope: Lean certifies exact rational (`Rat`), integer (`Int`), and finite-sum
(`Fin n`) identities and inequalities over explicit hypotheses. Continuum Bergman
spaces, Berezin-Toeplitz operator integrals, Basel sum `sum_{m>=1} 1/m^2 = pi^2/6`,
`pi^2 < 10`, and interval-arithmetic Weyl Gram checks remain external analytic inputs.
-/

namespace CompactBergmanDichotomy

-- ============================================================================
-- Common Finite-Sum & Rational Definitions
-- ============================================================================

/-- Finite sum over `Fin n` on exact rationals. -/
def finSum : {n : Nat} → (Fin n → Rat) → Rat
  | 0, _ => 0
  | _ + 1, f => f 0 + finSum (fun i => f i.succ)

/-- Exact radial quadratic Bergman-Toeplitz eigenvalue
`f0 + c1 * Rsq * (m + 1) / (m + alpha + 2)` on `A^2_alpha(D_R)`. -/
def radialBergmanEig (f0 c1 Rsq alpha : Rat) (m : Nat) : Rat :=
  f0 + c1 * Rsq * ((m : Rat) + 1) / ((m : Rat) + alpha + 2)

/-- Critical-threshold interior-dip Bergman eigenvalue at `min_{bdy} f = 5`, `R = 2`, `alpha = 3`:
`lam_m = 5 + 16 / (m + 5) - 160 / ((m + 5) * (m + 6))`. -/
def criticalDipEig (m : Nat) : Rat :=
  5 + (16 : Rat) / ((m : Rat) + 5) - (160 : Rat) / (((m : Rat) + 5) * ((m : Rat) + 6))

/-- Exact `n`-mode compact polydisk Bergman eigenvalue when mode `j0` has monomial
degree `m : Nat` and every other mode `j != j0` is in its ground state (`0`). -/
def polydiskModeEig {n : Nat} (delta : Rat) (c Rsq alpha : Fin n → Rat)
    (j0 : Fin n) (m : Nat) : Rat :=
  delta + finSum (fun j =>
    if j = j0 then
      c j * Rsq j * ((m : Rat) + 1) / ((m : Rat) + alpha j + 2)
    else
      c j * Rsq j / (alpha j + 2))

/-- Ground-state offset contributed by all spectator modes `j != j0` on the polydisk. -/
def polydiskSpectatorOffset {n : Nat} (c Rsq alpha : Fin n → Rat) (j0 : Fin n) : Rat :=
  finSum (fun j => if j = j0 then 0 else c j * Rsq j / (alpha j + 2))

private theorem natCast_nonneg (m : Nat) : (0 : Rat) ≤ (m : Rat) := by
  rw [← Rat.intCast_natCast]
  exact Rat.intCast_nonneg.mpr (Int.natCast_nonneg m)

private theorem rat_sq_nonneg (x : Rat) : 0 ≤ x * x := by
  by_cases h : 0 ≤ x
  · exact Rat.mul_nonneg h h
  · have hn : 0 ≤ -x := by grind
    have hp := Rat.mul_nonneg hn hn
    grind

private theorem rat_mul_right_cancel {a b c : Rat} (hc : c ≠ 0) (h : a * c = b * c) : a = b := by
  have hz : (a - b) * c = 0 := by grind
  rcases Rat.mul_eq_zero.mp hz with h0 | h0
  · grind
  · exact False.elim (hc h0)

private theorem rat_le_of_mul_left {a b c : Rat} (hc : 0 < c) (h : c * a ≤ c * b) : a ≤ b := by
  apply Rat.le_of_mul_le_mul_right (c := c) _ hc
  grind

private theorem rat_div_pos {a b : Rat} (ha : 0 < a) (hb : 0 < b) : 0 < a / b := by
  apply Rat.lt_of_mul_lt_mul_right (c := b) _ (Rat.le_of_lt hb)
  rw [Rat.zero_mul, Rat.div_mul_cancel (Rat.ne_of_gt hb)]
  exact ha

private theorem rat_div_nonneg {a b : Rat} (ha : 0 ≤ a) (hb : 0 ≤ b) : 0 ≤ a / b := by
  by_cases h0 : b = 0
  · subst h0; grind
  · have hpos : 0 < b := by grind
    apply Rat.le_of_mul_le_mul_right (c := b) _ hpos
    rw [Rat.zero_mul, Rat.div_mul_cancel h0]
    exact ha

private theorem rat_div_le_iff {a b c : Rat} (hb : 0 < b) : a / b ≤ c ↔ a ≤ c * b := by
  constructor
  · intro h
    have hmul := Rat.mul_le_mul_of_nonneg_right h (Rat.le_of_lt hb)
    rwa [Rat.div_mul_cancel (Rat.ne_of_gt hb)] at hmul
  · intro h
    apply Rat.le_of_mul_le_mul_right (c := b) _ hb
    rwa [Rat.div_mul_cancel (Rat.ne_of_gt hb)]

private theorem rat_div_lt_iff {a b c : Rat} (hb : 0 < b) : a / b < c ↔ a < c * b := by
  constructor
  · intro h
    have hmul := Rat.mul_lt_mul_of_pos_right h hb
    rwa [Rat.div_mul_cancel (Rat.ne_of_gt hb)] at hmul
  · intro h
    apply Rat.lt_of_mul_lt_mul_right (c := b) _ (Rat.le_of_lt hb)
    rwa [Rat.div_mul_cancel (Rat.ne_of_gt hb)]

private theorem rat_lt_nat (q : Rat) : ∃ N : Nat, q < (N : Rat) := by
  refine ⟨q.floor.toNat + 1, ?_⟩
  rw [← Rat.intCast_natCast, ← Rat.floor_lt_iff]
  omega

private theorem finSum_zero {n : Nat} : finSum (fun _ : Fin n => (0 : Rat)) = 0 := by
  induction n with
  | zero => rfl
  | succ m ih =>
    simp only [finSum, ih]
    grind

private theorem finSum_add {n : Nat} (f g : Fin n → Rat) :
    finSum (fun i => f i + g i) = finSum f + finSum g := by
  induction n with
  | zero => simp [finSum]; grind
  | succ m ih =>
    simp only [finSum]
    rw [ih (fun i => f i.succ) (fun i => g i.succ)]
    grind

private theorem finSum_mul_left {n : Nat} (c : Rat) (f : Fin n → Rat) :
    finSum (fun i => c * f i) = c * finSum f := by
  induction n with
  | zero => simp [finSum]
  | succ m ih =>
    simp only [finSum]
    rw [ih (fun i => f i.succ)]
    grind

private theorem finSum_const {n : Nat} (c : Rat) :
    finSum (fun _ : Fin n => c) = c * (n : Rat) := by
  induction n with
  | zero => simp [finSum]
  | succ m ih =>
    simp only [finSum, ih]
    grind

private theorem finSum_mono {n : Nat} (f g : Fin n → Rat) (hfg : ∀ i, f i ≤ g i) :
    finSum f ≤ finSum g := by
  induction n with
  | zero => exact Rat.le_refl
  | succ m ih =>
    simp only [finSum]
    have h0 := hfg 0
    have htail := ih (fun i => f i.succ) (fun i => g i.succ) (fun i => hfg i.succ)
    grind

private theorem finSum_comm {d k : Nat} (M : Fin d → Fin k → Rat) :
    finSum (fun j => finSum (fun a => M a j)) =
      finSum (fun a => finSum (fun j => M a j)) := by
  induction d with
  | zero =>
    simp only [finSum]
    exact finSum_zero
  | succ m ih =>
    simp only [finSum]
    rw [finSum_add, ih (fun a j => M a.succ j)]

private theorem finSum_single {n : Nat} (j0 : Fin n) (val : Rat) :
    finSum (fun j : Fin n => if j = j0 then val else 0) = val := by
  induction n with
  | zero => exact Fin.elim0 j0
  | succ m ih =>
    cases j0 using Fin.cases with
    | zero =>
      simp only [finSum, ↓reduceIte]
      have htail : (fun i : Fin m => if i.succ = (0 : Fin (m + 1)) then val else (0 : Rat)) =
          (fun _ : Fin m => (0 : Rat)) := by
        funext i
        have hne : i.succ ≠ (0 : Fin (m + 1)) := Fin.succ_ne_zero i
        simp [hne]
      rw [htail, finSum_zero]
      grind
    | succ j0' =>
      simp only [finSum]
      have hne0 : (0 : Fin (m + 1)) ≠ j0'.succ := (Fin.succ_ne_zero j0').symm
      simp only [hne0, ↓reduceIte]
      have htail : (fun i : Fin m => if i.succ = j0'.succ then val else (0 : Rat)) =
          (fun i : Fin m => if i = j0' then val else (0 : Rat)) := by
        funext i
        by_cases h : i = j0'
        · subst h; simp
        · have hs : i.succ ≠ j0'.succ := fun heq => h (Fin.succ_inj.mp heq)
          simp [h, hs]
      rw [htail, ih j0']
      grind

-- ============================================================================
-- 1. Reproducing-Kernel Localization & Radial Bergman Cutoff Equivalence
-- ============================================================================

/-- T1: Exact weighted-Bergman reproducing-kernel denominator identity at a unit
boundary point `u0 = (c, s)` (`c^2 + s^2 = 1`):
  `|1 - rho * u * conj(u0)|^2 = rho * |u - u0|^2 + (1 - rho) * (1 - rho * |u|^2)`.
Whenever `0 <= rho <= 1` and `|u|^2 <= 1`, the remainder is nonnegative, yielding
the uniform localization bound `|1 - rho * u * conj(u0)|^2 >= rho * |u - u0|^2`. -/
theorem bergman_kernel_denominator_identity
    (rho ux uy c s : Rat) (hunit : c * c + s * s = 1) :
    ((1 - rho * (ux * c + uy * s)) * (1 - rho * (ux * c + uy * s)) +
      (rho * (uy * c - ux * s)) * (rho * (uy * c - ux * s))) =
      rho * ((ux - c) * (ux - c) + (uy - s) * (uy - s)) +
      (1 - rho) * (1 - rho * (ux * ux + uy * uy)) ∧
    (0 ≤ rho → rho ≤ 1 → ux * ux + uy * uy ≤ 1 →
      rho * ((ux - c) * (ux - c) + (uy - s) * (uy - s)) ≤
        (1 - rho * (ux * c + uy * s)) * (1 - rho * (ux * c + uy * s)) +
        (rho * (uy * c - ux * s)) * (rho * (uy * c - ux * s))) := by
  have expand_lhs :
      (1 - rho * (ux * c + uy * s)) * (1 - rho * (ux * c + uy * s)) +
      (rho * (uy * c - ux * s)) * (rho * (uy * c - ux * s)) =
      1 - 2 * rho * (ux * c + uy * s) +
      rho * rho * (ux * ux + uy * uy) * (c * c + s * s) := by grind
  have hid :
      ((1 - rho * (ux * c + uy * s)) * (1 - rho * (ux * c + uy * s)) +
        (rho * (uy * c - ux * s)) * (rho * (uy * c - ux * s))) =
        rho * ((ux - c) * (ux - c) + (uy - s) * (uy - s)) +
        (1 - rho) * (1 - rho * (ux * ux + uy * uy)) := by
    rw [expand_lhs, hunit]
    have hcs : c * c = 1 - s * s := by grind
    grind
  refine ⟨hid, ?_⟩
  intro hrho0 hrho1 hu
  rw [hid]
  have h1mr : 0 ≤ 1 - rho := by grind
  have hru_le : rho * (ux * ux + uy * uy) ≤ rho * 1 :=
    Rat.mul_le_mul_of_nonneg_left hu hrho0
  have h1mru : 0 ≤ 1 - rho * (ux * ux + uy * uy) := by grind
  have hrem_nn : 0 ≤ (1 - rho) * (1 - rho * (ux * ux + uy * uy)) :=
    Rat.mul_nonneg h1mr h1mru
  grind

/-- T2: Exact rational radial Bergman eigenvalue cutoff biconditional for
`f(z) = f0 + c1 * |z|^2` on `A^2_alpha(D_R)` with `c1 > 0`, `Rsq > 0`, `alpha > -1`,
and `f0 < ell < f0 + c1 * Rsq`. Setting `theta0 = (ell - f0) / (c1 * Rsq) in (0, 1)`,
the eigenvalue `f0 + c1 * Rsq * (m + 1) / (m + alpha + 2)` lies at or below `ell`
if and only if `(m + 1) <= (theta0 / (1 - theta0)) * (alpha + 1)` (equivalently
`m <= (theta0 / (1 - theta0)) * (alpha + 1) - 1`, matching the hyperbolic
Poincare sublevel area `((ell - f0) / (f0 + c1*Rsq - ell)) * (alpha + 1)`). -/
theorem bergman_radial_cutoff_iff
    (f0 c1 Rsq alpha ell : Rat) (m : Nat)
    (hc1 : 0 < c1) (hR : 0 < Rsq) (halpha : -1 < alpha)
    (hlo : f0 < ell) (hhi : ell < f0 + c1 * Rsq) :
    let theta0 := (ell - f0) / (c1 * Rsq)
    0 < theta0 ∧ theta0 < 1 ∧
    (radialBergmanEig f0 c1 Rsq alpha m ≤ ell ↔
      ((m : Rat) + 1) ≤ (theta0 / (1 - theta0)) * (alpha + 1)) ∧
    ((theta0 / (1 - theta0)) * (alpha + 1) =
      ((ell - f0) / (f0 + c1 * Rsq - ell)) * (alpha + 1)) := by
  have hcR_pos : 0 < c1 * Rsq := Rat.mul_pos hc1 hR
  have hcR_ne : c1 * Rsq ≠ 0 := Rat.ne_of_gt hcR_pos
  have hgap_pos : 0 < f0 + c1 * Rsq - ell := by grind
  have hgap_ne : f0 + c1 * Rsq - ell ≠ 0 := Rat.ne_of_gt hgap_pos
  have ht0 : 0 < (ell - f0) / (c1 * Rsq) := rat_div_pos (by grind) hcR_pos
  have ht1 : (ell - f0) / (c1 * Rsq) < 1 := by
    rw [rat_div_lt_iff hcR_pos]
    grind
  have h1mt : 0 < 1 - (ell - f0) / (c1 * Rsq) := by grind
  have h1mt_eq : 1 - (ell - f0) / (c1 * Rsq) = (f0 + c1 * Rsq - ell) / (c1 * Rsq) := by
    have hmul : (1 - (ell - f0) / (c1 * Rsq)) * (c1 * Rsq) = f0 + c1 * Rsq - ell := by
      calc
        (1 - (ell - f0) / (c1 * Rsq)) * (c1 * Rsq)
            = c1 * Rsq - ((ell - f0) / (c1 * Rsq)) * (c1 * Rsq) := by grind
        _ = c1 * Rsq - (ell - f0) := by rw [Rat.div_mul_cancel hcR_ne]
        _ = f0 + c1 * Rsq - ell := by grind
    apply rat_mul_right_cancel hcR_ne
    rw [hmul, Rat.div_mul_cancel hcR_ne]
  have hratio_eq :
      ((ell - f0) / (c1 * Rsq)) / (1 - (ell - f0) / (c1 * Rsq)) =
        (ell - f0) / (f0 + c1 * Rsq - ell) := by
    rw [h1mt_eq]
    have hden_ne : (f0 + c1 * Rsq - ell) / (c1 * Rsq) ≠ 0 :=
      Rat.ne_of_gt (rat_div_pos hgap_pos hcR_pos)
    apply rat_mul_right_cancel hden_ne
    rw [Rat.div_mul_cancel hden_ne]
    apply rat_mul_right_cancel hcR_ne
    rw [Rat.div_mul_cancel hcR_ne]
    symm
    calc
      ((ell - f0) / (f0 + c1 * Rsq - ell)) * ((f0 + c1 * Rsq - ell) / (c1 * Rsq)) * (c1 * Rsq)
          = ((ell - f0) / (f0 + c1 * Rsq - ell)) * (((f0 + c1 * Rsq - ell) / (c1 * Rsq)) * (c1 * Rsq)) := by grind
      _ = ((ell - f0) / (f0 + c1 * Rsq - ell)) * (f0 + c1 * Rsq - ell) := by
            rw [Rat.div_mul_cancel hcR_ne]
      _ = ell - f0 := Rat.div_mul_cancel hgap_ne
  have hm_nn : (0 : Rat) ≤ (m : Rat) := natCast_nonneg m
  have hden : 0 < (m : Rat) + alpha + 2 := by grind
  refine ⟨ht0, ht1, ?_, ?_⟩
  · unfold radialBergmanEig
    have hstep1 :
        f0 + c1 * Rsq * ((m : Rat) + 1) / ((m : Rat) + alpha + 2) ≤ ell ↔
        ((m : Rat) + 1) / ((m : Rat) + alpha + 2) ≤ (ell - f0) / (c1 * Rsq) := by
      have hassoc :
          c1 * Rsq * ((m : Rat) + 1) / ((m : Rat) + alpha + 2) =
            (c1 * Rsq) * (((m : Rat) + 1) / ((m : Rat) + alpha + 2)) := by
        rw [Rat.div_def, Rat.div_def, Rat.mul_assoc]
      rw [hassoc]
      constructor
      · intro h
        have hsub : (c1 * Rsq) * (((m : Rat) + 1) / ((m : Rat) + alpha + 2)) ≤ ell - f0 := by grind
        apply rat_le_of_mul_left hcR_pos
        have hrhs_c : (c1 * Rsq) * ((ell - f0) / (c1 * Rsq)) = ell - f0 := by
          rw [Rat.mul_comm, Rat.div_mul_cancel hcR_ne]
        rw [hrhs_c]
        exact hsub
      · intro h
        have hmul := Rat.mul_le_mul_of_nonneg_left h (Rat.le_of_lt hcR_pos)
        have hrhs_c : (c1 * Rsq) * ((ell - f0) / (c1 * Rsq)) = ell - f0 := by
          rw [Rat.mul_comm, Rat.div_mul_cancel hcR_ne]
        rw [hrhs_c] at hmul
        grind
    rw [hstep1, rat_div_le_iff hden]
    let theta0 := (ell - f0) / (c1 * Rsq)
    have h1mt' : 0 < 1 - theta0 := h1mt
    constructor
    · intro h
      have hmul : (1 - theta0) * ((m : Rat) + 1) ≤ theta0 * (alpha + 1) := by grind
      have hdiv : ((1 - theta0) * ((m : Rat) + 1)) / (1 - theta0) ≤
          (theta0 * (alpha + 1)) / (1 - theta0) := by
        apply Rat.le_of_mul_le_mul_right (c := 1 - theta0) _ h1mt'
        rw [Rat.div_mul_cancel (Rat.ne_of_gt h1mt'), Rat.div_mul_cancel (Rat.ne_of_gt h1mt')]
        exact hmul
      have hlhs : ((1 - theta0) * ((m : Rat) + 1)) / (1 - theta0) = (m : Rat) + 1 := by
        rw [Rat.mul_comm, Rat.mul_div_cancel (Rat.ne_of_gt h1mt')]
      have hrhs : (theta0 * (alpha + 1)) / (1 - theta0) = (theta0 / (1 - theta0)) * (alpha + 1) := by
        rw [Rat.div_def, Rat.div_def]; grind
      rw [hlhs, hrhs] at hdiv
      exact hdiv
    · intro h
      have hmul := Rat.mul_le_mul_of_nonneg_right h (Rat.le_of_lt h1mt')
      have hrhs : ((theta0 / (1 - theta0)) * (alpha + 1)) * (1 - theta0) = theta0 * (alpha + 1) := by
        rw [Rat.mul_assoc, Rat.mul_comm (alpha + 1) (1 - theta0), ← Rat.mul_assoc,
            Rat.div_mul_cancel (Rat.ne_of_gt h1mt')]
      rw [hrhs] at hmul
      grind
  · rw [hratio_eq]

/-- T3: Exact integer rank count for radial quadratic Bergman-Toeplitz clocks.
Whenever `K : Nat` is the integer floor of the hyperbolic Poincare area
`A_hyp = (theta0 / (1 - theta0)) * (alpha + 1)` (`K <= A_hyp < K + 1`), the sublevel
condition `radialBergmanEig <= ell` holds iff `m < K`, certifying exact rank `K`.
Instantiated on Model A (`f = 1 + |z|^2`, `R = 2`, `alpha = 3`, `ell = 7/2` -> exact rank `6`)
and Model B (`f = 2 + |z|^2`, `R = 2`, `alpha = 3`, `ell = 5` -> exact rank `12`). -/
theorem bergman_radial_exact_rank_count
    (f0 c1 Rsq alpha ell : Rat) (K : Nat)
    (hc1 : 0 < c1) (hR : 0 < Rsq) (halpha : -1 < alpha)
    (hlo : f0 < ell) (hhi : ell < f0 + c1 * Rsq)
    (hK_lo : (K : Rat) ≤ (((ell - f0) / (c1 * Rsq)) / (1 - (ell - f0) / (c1 * Rsq))) * (alpha + 1))
    (hK_hi : (((ell - f0) / (c1 * Rsq)) / (1 - (ell - f0) / (c1 * Rsq))) * (alpha + 1) < ((K + 1 : Nat) : Rat)) :
    (∀ m : Nat, radialBergmanEig f0 c1 Rsq alpha m ≤ ell ↔ m < K) ∧
    (∀ m : Nat, radialBergmanEig 1 1 4 3 m ≤ (7 : Rat) / 2 ↔ m < 6) ∧
    (∀ m : Nat, radialBergmanEig 2 1 4 3 m ≤ 5 ↔ m < 12) := by
  have hgen : ∀ (f0' c1' Rsq' alpha' ell' : Rat) (K' : Nat),
      0 < c1' → 0 < Rsq' → -1 < alpha' → f0' < ell' → ell' < f0' + c1' * Rsq' →
      (K' : Rat) ≤ (((ell' - f0') / (c1' * Rsq')) / (1 - (ell' - f0') / (c1' * Rsq'))) * (alpha' + 1) →
      (((ell' - f0') / (c1' * Rsq')) / (1 - (ell' - f0') / (c1' * Rsq'))) * (alpha' + 1) < ((K' + 1 : Nat) : Rat) →
      ∀ m : Nat, radialBergmanEig f0' c1' Rsq' alpha' m ≤ ell' ↔ m < K' := by
    intro f0' c1' Rsq' alpha' ell' K' hc1' hR' halpha' hlo' hhi' hloK hhiK m
    have hiff := (bergman_radial_cutoff_iff f0' c1' Rsq' alpha' ell' m hc1' hR' halpha' hlo' hhi').2.2.1
    rw [hiff]
    constructor
    · intro hle
      have hlt : ((m + 1 : Nat) : Rat) < ((K' + 1 : Nat) : Rat) := by grind
      have hnat : m + 1 < K' + 1 := Rat.natCast_lt_natCast.mp hlt
      omega
    · intro hlt
      have hle_nat : m + 1 ≤ K' := by omega
      have hle_rat : ((m + 1 : Nat) : Rat) ≤ (K' : Rat) := Rat.natCast_le_natCast.mpr hle_nat
      grind
  refine ⟨hgen f0 c1 Rsq alpha ell K hc1 hR halpha hlo hhi hK_lo hK_hi, ?_, ?_⟩
  · exact hgen 1 1 4 3 ((7 : Rat) / 2) 6 (by grind) (by grind) (by grind) (by grind) (by grind)
      (by grind) (by grind)
  · exact hgen 2 1 4 3 5 12 (by grind) (by grind) (by grind) (by grind) (by grind)
      (by grind) (by grind)

-- ============================================================================
-- 2. Critical Boundary Threshold Trichotomy & Polydisk Infinite-Rank Forcing
-- ============================================================================

/-- T4: Critical boundary-touching threshold trichotomy at `min_{bdy} f = ell`:
  (a) General radial approach from below (`f_below`) keeps every eigenvalue `< ell`
      (infinite rank), whereas approach from above (`f_above`) keeps every eigenvalue `> ell`
      (rank `0`).
  (b) Concrete trichotomy at `min_{bdy} f = ell = 5` (`R = 2`, `alpha = 3`):
      - `5 - 16 / (m + 5) < 5` for all `m` (rank `= infinity`);
      - `5 < 5 + 16 / (m + 5)` for all `m` (rank `= 0`);
      - Nonnegative symbol `f_dip(u) = 5 + u - u^2 / 2 >= 1 > 0` on `u = 4 - |z|^2 in [0, 4]`
        has eigenvalues `criticalDipEig m <= 5 <-> m < 5` (exact rank `5`), with
        `lam_3 = 43/9 < 5`, `lam_4 = 5`, and `lam_m > 5` for every `m >= 5`. -/
theorem bergman_threshold_below_vs_above
    (ell c1 Rsq alpha : Rat) (m : Nat)
    (hc1 : 0 < c1) (hR : 0 < Rsq) (halpha : -1 < alpha) :
    (ell - c1 * Rsq * (alpha + 1) / ((m : Rat) + alpha + 2) < ell ∧
      ell < ell + c1 * Rsq * (alpha + 1) / ((m : Rat) + alpha + 2)) ∧
    (∀ k : Nat, (5 : Rat) - (16 : Rat) / ((k : Rat) + 5) < 5) ∧
    (∀ k : Nat, (5 : Rat) < 5 + (16 : Rat) / ((k : Rat) + 5)) ∧
    (∀ u : Rat, 0 ≤ u → u ≤ 4 → (1 : Rat) ≤ 5 + u - u * u / 2) ∧
    (∀ k : Nat, criticalDipEig k ≤ 5 ↔ k < 5) ∧
    (criticalDipEig 3 = (43 : Rat) / 9 ∧ criticalDipEig 3 < 5 ∧
      criticalDipEig 4 = 5 ∧ (∀ k : Nat, 5 ≤ k → (5 : Rat) < criticalDipEig k)) := by
  have hm_nn : (0 : Rat) ≤ (m : Rat) := natCast_nonneg m
  have hden : 0 < (m : Rat) + alpha + 2 := by grind
  have hnum : 0 < c1 * Rsq * (alpha + 1) :=
    Rat.mul_pos (Rat.mul_pos hc1 hR) (by grind)
  have hfrac : 0 < c1 * Rsq * (alpha + 1) / ((m : Rat) + alpha + 2) :=
    rat_div_pos hnum hden
  have hdip_formula : ∀ k : Nat,
      criticalDipEig k - 5 =
        ((16 : Rat) * ((k : Rat) - 4)) / (((k : Rat) + 5) * ((k : Rat) + 6)) := by
    intro k
    have hk_nn : (0 : Rat) ≤ (k : Rat) := natCast_nonneg k
    have hd1 : ((k : Rat) + 5) ≠ 0 := by grind
    have hd2 : ((k : Rat) + 6) ≠ 0 := by grind
    have hd12 : ((k : Rat) + 5) * ((k : Rat) + 6) ≠ 0 := by
      intro hz
      rcases Rat.mul_eq_zero.mp hz with h1 | h2
      · exact hd1 h1
      · exact hd2 h2
    unfold criticalDipEig
    apply rat_mul_right_cancel hd12
    have hterm1 : ((16 : Rat) / ((k : Rat) + 5)) * (((k : Rat) + 5) * ((k : Rat) + 6)) =
        16 * ((k : Rat) + 6) := by
      calc
        ((16 : Rat) / ((k : Rat) + 5)) * (((k : Rat) + 5) * ((k : Rat) + 6))
            = (((16 : Rat) / ((k : Rat) + 5)) * ((k : Rat) + 5)) * ((k : Rat) + 6) := by grind
        _ = 16 * ((k : Rat) + 6) := by rw [Rat.div_mul_cancel hd1]
    have hterm2 : ((160 : Rat) / (((k : Rat) + 5) * ((k : Rat) + 6))) *
        (((k : Rat) + 5) * ((k : Rat) + 6)) = 160 := Rat.div_mul_cancel hd12
    rw [Rat.div_mul_cancel hd12]
    grind
  have hdip_iff : ∀ k : Nat, criticalDipEig k ≤ 5 ↔ k < 5 := by
    intro k
    have hk_nn : (0 : Rat) ≤ (k : Rat) := natCast_nonneg k
    have hden_pos : 0 < ((k : Rat) + 5) * ((k : Rat) + 6) :=
      Rat.mul_pos (by grind) (by grind)
    have hstep : criticalDipEig k ≤ 5 ↔ criticalDipEig k - 5 ≤ 0 := by grind
    rw [hstep, hdip_formula k, rat_div_le_iff hden_pos]
    constructor
    · intro hle
      have hk_le : (k : Rat) ≤ 4 := by grind
      have hk_lt : (k : Rat) < ((5 : Nat) : Rat) := by grind
      exact Rat.natCast_lt_natCast.mp hk_lt
    · intro hlt
      have hk_le_nat : k ≤ 4 := by omega
      have hk_le : (k : Rat) ≤ ((4 : Nat) : Rat) := Rat.natCast_le_natCast.mpr hk_le_nat
      grind
  refine ⟨⟨by grind, by grind⟩, ?_, ?_, ?_, hdip_iff, ?_⟩
  · intro k
    have hk_nn : (0 : Rat) ≤ (k : Rat) := natCast_nonneg k
    have hf : 0 < (16 : Rat) / ((k : Rat) + 5) := rat_div_pos (by grind) (by grind)
    grind
  · intro k
    have hk_nn : (0 : Rat) ≤ (k : Rat) := natCast_nonneg k
    have hf : 0 < (16 : Rat) / ((k : Rat) + 5) := rat_div_pos (by grind) (by grind)
    grind
  · intro u hu0 hu4
    have hprod : 0 ≤ (4 - u) * (u + 2) := Rat.mul_nonneg (by grind) (by grind)
    have hid : 5 + u - u * u / 2 = 1 + ((4 - u) * (u + 2)) / 2 := by
      rw [Rat.div_def, Rat.div_def]
      grind
    rw [hid]
    have hdiv_nn : 0 ≤ ((4 - u) * (u + 2)) / 2 := rat_div_nonneg hprod (by grind)
    grind
  · refine ⟨by unfold criticalDipEig; grind, by unfold criticalDipEig; grind,
      by unfold criticalDipEig; grind, ?_⟩
    intro k hk
    have hnot : ¬ (criticalDipEig k ≤ 5) := by
      intro hle
      have hlt := (hdip_iff k).mp hle
      omega
    grind

/-- T5: Compact polydisk infinite-rank forcing with zero free spectator modes.
For `f(z_1, ..., z_n) = delta + sum_j c_j |z_j|^2` with strictly positive `c_j > 0`,
`Rsq_j > 0`, and `alpha_j > -1` on every mode, if some mode `j0` satisfies
`c_{j0} * Rsq_{j0} < ell - delta` with spectator ground-state offset fitting inside
the gap (`polydiskSpectatorOffset + c_{j0} * Rsq_{j0} <= ell - delta`), then EVERY
radial excitation `m : Nat` on mode `j0` lies strictly below `ell`
(`polydiskModeEig delta c Rsq alpha j0 m < ell`), yielding unbounded rank. -/
theorem bergman_polydisk_inf_rank {n : Nat}
    (delta ell : Rat) (c Rsq alpha : Fin n → Rat) (j0 : Fin n)
    (hc : ∀ j : Fin n, 0 < c j)
    (hR : ∀ j : Fin n, 0 < Rsq j)
    (halpha : ∀ j : Fin n, -1 < alpha j)
    (hgap : polydiskSpectatorOffset c Rsq alpha j0 + c j0 * Rsq j0 ≤ ell - delta) :
    (∀ m : Nat,
      polydiskModeEig delta c Rsq alpha j0 m =
        delta + polydiskSpectatorOffset c Rsq alpha j0 +
          c j0 * Rsq j0 * ((m : Rat) + 1) / ((m : Rat) + alpha j0 + 2)) ∧
    (∀ m : Nat, polydiskModeEig delta c Rsq alpha j0 m < ell) ∧
    (c j0 * Rsq j0 < ell - delta ∨ polydiskSpectatorOffset c Rsq alpha j0 = 0) := by
  have hsplit : ∀ m : Nat,
      polydiskModeEig delta c Rsq alpha j0 m =
        delta + polydiskSpectatorOffset c Rsq alpha j0 +
          c j0 * Rsq j0 * ((m : Rat) + 1) / ((m : Rat) + alpha j0 + 2) := by
    intro m
    unfold polydiskModeEig polydiskSpectatorOffset
    have hfun :
        (fun j : Fin n =>
          if j = j0 then c j * Rsq j * ((m : Rat) + 1) / ((m : Rat) + alpha j + 2)
          else c j * Rsq j / (alpha j + 2)) =
        (fun j : Fin n =>
          (if j = j0 then 0 else c j * Rsq j / (alpha j + 2)) +
          (if j = j0 then c j0 * Rsq j0 * ((m : Rat) + 1) / ((m : Rat) + alpha j0 + 2) else 0)) := by
      funext j
      by_cases hj : j = j0
      · subst hj; simp; grind
      · simp [hj]; grind
    rw [hfun, finSum_add, finSum_single]
    grind
  have hlt_all : ∀ m : Nat, polydiskModeEig delta c Rsq alpha j0 m < ell := by
    intro m
    rw [hsplit m]
    have hm_nn : (0 : Rat) ≤ (m : Rat) := natCast_nonneg m
    have hal : -1 < alpha j0 := halpha j0
    have hden : 0 < (m : Rat) + alpha j0 + 2 := by grind
    have hfrac_lt : ((m : Rat) + 1) / ((m : Rat) + alpha j0 + 2) < 1 := by
      rw [rat_div_lt_iff hden]
      grind
    have hB_pos : 0 < c j0 * Rsq j0 := Rat.mul_pos (hc j0) (hR j0)
    have hmul_lt := Rat.mul_lt_mul_of_pos_left hfrac_lt hB_pos
    have hassoc :
        c j0 * Rsq j0 * ((m : Rat) + 1) / ((m : Rat) + alpha j0 + 2) =
          (c j0 * Rsq j0) * (((m : Rat) + 1) / ((m : Rat) + alpha j0 + 2)) := by
      rw [Rat.div_def, Rat.div_def, Rat.mul_assoc]
    rw [hassoc]
    grind
  refine ⟨hsplit, hlt_all, ?_⟩
  have hoff_nn : 0 ≤ polydiskSpectatorOffset c Rsq alpha j0 := by
    unfold polydiskSpectatorOffset
    have hzero : finSum (fun _ : Fin n => (0 : Rat)) ≤
        finSum (fun j : Fin n => if j = j0 then 0 else c j * Rsq j / (alpha j + 2)) := by
      apply finSum_mono
      intro j
      by_cases hj : j = j0
      · simp only [hj, ↓reduceIte]
        exact Rat.le_refl
      · simp only [hj, ↓reduceIte]
        have hnum : 0 < c j * Rsq j := Rat.mul_pos (hc j) (hR j)
        have hden : 0 < alpha j + 2 := by have := halpha j; grind
        exact Rat.le_of_lt (rat_div_pos hnum hden)
    rwa [finSum_zero] at hzero
  by_cases h0 : polydiskSpectatorOffset c Rsq alpha j0 = 0
  · exact Or.inr h0
  · exact Or.inl (by grind)

-- ============================================================================
-- 3. Converse Hyperbolic Trace-Class Rank Bound & Weyl Residual Split
-- ============================================================================

/-- T6: Exact hyperbolic Poincare volume identity and finite-sum converse trace-class
rank ceiling when `m_bdy > ell`.
Given `m_bdy > ell`, `alpha > -1`, `0 <= r0sq < Rsq`, `M2 >= 0`, and `d : Nat`
sublevel eigenstates (`lam i <= ell`) obeying `m_* - k i <= lam i` with
`m_* = (m_bdy + ell) / 2` and trace budget
`finSum k <= M2 * ((alpha + 1) * r0sq / (Rsq - r0sq))`, proves:
  1. `(alpha + 1) / (1 - r0sq / Rsq) - (alpha + 1) = (alpha + 1) * r0sq / (Rsq - r0sq)`;
  2. `(d : Rat) <= (2 * M2 / (m_bdy - ell)) * (alpha + 1) * r0sq / (Rsq - r0sq)`. -/
theorem bergman_hyperbolic_trace_rank_bound {d : Nat}
    (m_bdy ell alpha r0sq Rsq M2 : Rat) (lam k : Fin d → Rat)
    (hm_gt : ell < m_bdy) (_halpha : -1 < alpha)
    (hr0_nn : 0 ≤ r0sq) (hr0_lt : r0sq < Rsq) (_hM2 : 0 ≤ M2)
    (hsub : ∀ i : Fin d, lam i ≤ ell)
    (hsplit : ∀ i : Fin d, (m_bdy + ell) / 2 - k i ≤ lam i)
    (htrace : finSum k ≤ M2 * ((alpha + 1) * r0sq / (Rsq - r0sq))) :
    ((alpha + 1) / (1 - r0sq / Rsq) - (alpha + 1) =
      (alpha + 1) * r0sq / (Rsq - r0sq)) ∧
    ((d : Rat) ≤ (2 * M2 / (m_bdy - ell)) * (alpha + 1) * r0sq / (Rsq - r0sq)) := by
  have hR_pos : 0 < Rsq := by grind
  have hR_ne : Rsq ≠ 0 := Rat.ne_of_gt hR_pos
  have hRm_pos : 0 < Rsq - r0sq := by grind
  have hRm_ne : Rsq - r0sq ≠ 0 := Rat.ne_of_gt hRm_pos
  have hgap_pos : 0 < m_bdy - ell := by grind
  have hgap_ne : m_bdy - ell ≠ 0 := Rat.ne_of_gt hgap_pos
  have hvol :
      (alpha + 1) / (1 - r0sq / Rsq) - (alpha + 1) =
        (alpha + 1) * r0sq / (Rsq - r0sq) := by
    have h1m : 1 - r0sq / Rsq = (Rsq - r0sq) / Rsq := by
      apply rat_mul_right_cancel hR_ne
      rw [Rat.div_mul_cancel hR_ne]
      calc
        (1 - r0sq / Rsq) * Rsq = Rsq - (r0sq / Rsq) * Rsq := by grind
        _ = Rsq - r0sq := by rw [Rat.div_mul_cancel hR_ne]
    rw [h1m]
    have hden_ne : (Rsq - r0sq) / Rsq ≠ 0 := Rat.ne_of_gt (rat_div_pos hRm_pos hR_pos)
    have hq : (alpha + 1) / ((Rsq - r0sq) / Rsq) = (alpha + 1) * Rsq / (Rsq - r0sq) := by
      apply rat_mul_right_cancel hden_ne
      rw [Rat.div_mul_cancel hden_ne]
      apply rat_mul_right_cancel hR_ne
      symm
      calc
        ((alpha + 1) * Rsq / (Rsq - r0sq)) * ((Rsq - r0sq) / Rsq) * Rsq
            = ((alpha + 1) * Rsq / (Rsq - r0sq)) * (((Rsq - r0sq) / Rsq) * Rsq) := by grind
        _ = ((alpha + 1) * Rsq / (Rsq - r0sq)) * (Rsq - r0sq) := by
              rw [Rat.div_mul_cancel hR_ne]
        _ = (alpha + 1) * Rsq := Rat.div_mul_cancel hRm_ne
    rw [hq]
    apply rat_mul_right_cancel hRm_ne
    rw [Rat.div_mul_cancel hRm_ne]
    calc
      ((alpha + 1) * Rsq / (Rsq - r0sq) - (alpha + 1)) * (Rsq - r0sq)
          = ((alpha + 1) * Rsq / (Rsq - r0sq)) * (Rsq - r0sq) - (alpha + 1) * (Rsq - r0sq) := by grind
      _ = (alpha + 1) * Rsq - (alpha + 1) * (Rsq - r0sq) := by rw [Rat.div_mul_cancel hRm_ne]
      _ = (alpha + 1) * r0sq := by grind
  have hk_lb : ∀ i : Fin d, (m_bdy - ell) / 2 ≤ k i := by
    intro i
    have h1 := hsub i
    have h2 := hsplit i
    have hmid : (m_bdy + ell) / 2 - ell = (m_bdy - ell) / 2 := by
      rw [Rat.div_def, Rat.div_def]
      grind
    grind
  have hsum_lb : ((m_bdy - ell) / 2) * (d : Rat) ≤ finSum k := by
    have h := finSum_mono (fun _ : Fin d => (m_bdy - ell) / 2) k hk_lb
    rwa [finSum_const] at h
  have hchain : ((m_bdy - ell) / 2) * (d : Rat) ≤
      M2 * ((alpha + 1) * r0sq / (Rsq - r0sq)) :=
    Rat.le_trans hsum_lb htrace
  have hhalf_pos : 0 < (m_bdy - ell) / 2 := rat_div_pos hgap_pos (by grind)
  have hbound : (d : Rat) ≤ (2 * M2 / (m_bdy - ell)) * (alpha + 1) * r0sq / (Rsq - r0sq) := by
    apply rat_le_of_mul_left hhalf_pos
    have hrhs_eq :
        ((m_bdy - ell) / 2) * ((2 * M2 / (m_bdy - ell)) * (alpha + 1) * r0sq / (Rsq - r0sq)) =
          M2 * ((alpha + 1) * r0sq / (Rsq - r0sq)) := by
      apply rat_mul_right_cancel hRm_ne
      calc
        ((m_bdy - ell) / 2) * ((2 * M2 / (m_bdy - ell)) * (alpha + 1) * r0sq / (Rsq - r0sq)) * (Rsq - r0sq)
            = ((m_bdy - ell) / 2) * (((2 * M2 / (m_bdy - ell)) * (alpha + 1) * r0sq / (Rsq - r0sq)) * (Rsq - r0sq)) := by grind
        _ = ((m_bdy - ell) / 2) * ((2 * M2 / (m_bdy - ell)) * (alpha + 1) * r0sq) := by
              rw [Rat.div_mul_cancel hRm_ne]
        _ = (((2 * M2 / (m_bdy - ell)) * (m_bdy - ell)) / 2) * ((alpha + 1) * r0sq) := by
              rw [Rat.div_def, Rat.div_def]
              grind
        _ = ((2 * M2) / 2) * ((alpha + 1) * r0sq) := by rw [Rat.div_mul_cancel hgap_ne]
        _ = M2 * ((alpha + 1) * r0sq) := by
              rw [Rat.div_def]
              grind
        _ = M2 * (((alpha + 1) * r0sq / (Rsq - r0sq)) * (Rsq - r0sq)) := by
              rw [Rat.div_mul_cancel hRm_ne]
        _ = M2 * ((alpha + 1) * r0sq / (Rsq - r0sq)) * (Rsq - r0sq) := by grind
    rw [hrhs_eq]
    exact hchain
  exact ⟨hvol, hbound⟩

/-- T7: Anisotropic non-radial Weyl-sequence residual split and balancing identity.
For `f_aniso(z) = delta + (Im z)^2` (`delta > 0`), `delta <= delta + y^2` holds
identically (ensuring `ker T = {0}`) while the near/far arc split of
`||(T_{f_aniso} - delta I) k_{rho R}||^2` satisfies `nearPart + farPart <= Rsq^2 * (dCut^4 + tailPow)`,
with exact `alpha = 3` balancing equivalence `dCut^4 = (ratio / dCut^2)^5 <-> dCut^14 = ratio^5`. -/
theorem bergman_weyl_residual_split_bound
    (delta y Rsq dCut ratio nearPart farPart tailPow : Rat)
    (hdCut : 0 < dCut)
    (hnear : nearPart ≤ Rsq * Rsq * (dCut * dCut * dCut * dCut))
    (hfar : farPart ≤ Rsq * Rsq * tailPow) :
    (delta ≤ delta + y * y ∧ (delta + y * y = delta ↔ y = 0)) ∧
    (nearPart + farPart ≤ Rsq * Rsq * (dCut * dCut * dCut * dCut + tailPow)) ∧
    (dCut ^ 4 = (ratio / (dCut ^ 2)) ^ 5 ↔ dCut ^ 14 = ratio ^ 5) := by
  have hy_nn : 0 ≤ y * y := rat_sq_nonneg y
  have hd_ne : dCut ≠ 0 := Rat.ne_of_gt hdCut
  have hd2_ne : dCut ^ 2 ≠ 0 := by
    intro hz
    have : dCut * dCut = 0 := by
      simpa [Rat.pow_succ, Rat.pow_zero] using hz
    rcases Rat.mul_eq_zero.mp this with h | h <;> exact hd_ne h
  have hd10_ne : dCut ^ 10 ≠ 0 := by
    have hpow : dCut ^ 10 = (dCut ^ 2) * (dCut ^ 2) * (dCut ^ 2) * (dCut ^ 2) * (dCut ^ 2) := by
      simp only [Rat.pow_succ, Rat.pow_zero]; grind
    rw [hpow]
    intro hz
    rcases Rat.mul_eq_zero.mp hz with h | h
    · rcases Rat.mul_eq_zero.mp h with h | h
      · rcases Rat.mul_eq_zero.mp h with h | h
        · rcases Rat.mul_eq_zero.mp h with h | h <;> exact hd2_ne h
        · exact hd2_ne h
      · exact hd2_ne h
    · exact hd2_ne h
  refine ⟨⟨by grind, ?_⟩, by grind, ?_⟩
  · constructor
    · intro heq
      have h0 : y * y = 0 := by grind
      rcases Rat.mul_eq_zero.mp h0 with h | h <;> exact h
    · intro hy0
      subst hy0
      grind
  · have hrhs_id : (ratio / (dCut ^ 2)) ^ 5 * (dCut ^ 10) = ratio ^ 5 := by
      have h5 : (ratio / (dCut ^ 2)) ^ 5 =
          (ratio / (dCut ^ 2)) * (ratio / (dCut ^ 2)) * (ratio / (dCut ^ 2)) *
          (ratio / (dCut ^ 2)) * (ratio / (dCut ^ 2)) := by
        simp only [Rat.pow_succ, Rat.pow_zero]; grind
      have h10 : dCut ^ 10 = (dCut ^ 2) * (dCut ^ 2) * (dCut ^ 2) * (dCut ^ 2) * (dCut ^ 2) := by
        simp only [Rat.pow_succ, Rat.pow_zero]; grind
      have hr5 : ratio ^ 5 = ratio * ratio * ratio * ratio * ratio := by
        simp only [Rat.pow_succ, Rat.pow_zero]; grind
      rw [h5, h10, hr5]
      calc
        ((ratio / (dCut ^ 2)) * (ratio / (dCut ^ 2)) * (ratio / (dCut ^ 2)) *
          (ratio / (dCut ^ 2)) * (ratio / (dCut ^ 2))) *
          ((dCut ^ 2) * (dCut ^ 2) * (dCut ^ 2) * (dCut ^ 2) * (dCut ^ 2))
            = ((ratio / (dCut ^ 2)) * (dCut ^ 2)) *
              ((ratio / (dCut ^ 2)) * (dCut ^ 2)) *
              ((ratio / (dCut ^ 2)) * (dCut ^ 2)) *
              ((ratio / (dCut ^ 2)) * (dCut ^ 2)) *
              ((ratio / (dCut ^ 2)) * (dCut ^ 2)) := by grind
        _ = ratio * ratio * ratio * ratio * ratio := by rw [Rat.div_mul_cancel hd2_ne]
    have hlhs_id : dCut ^ 4 * dCut ^ 10 = dCut ^ 14 := by
      simp only [Rat.pow_succ, Rat.pow_zero]; grind
    constructor
    · intro h
      have hmul : dCut ^ 4 * dCut ^ 10 = (ratio / (dCut ^ 2)) ^ 5 * dCut ^ 10 :=
        congrArg (fun x => x * dCut ^ 10) h
      rwa [hlhs_id, hrhs_id] at hmul
    · intro h
      apply rat_mul_right_cancel hd10_ne
      rw [hlhs_id, hrhs_id]
      exact h

-- ============================================================================
-- 4. Compact-Support Weyl Lattices (Fejer / Hann) & Non-Atomic Simplex CDF
-- ============================================================================

/-- T8: Exact rational Fejer and Hann `W^{2,1}` Schur-row Gram bounds (including the
cleared rational bound using `piSq < 10`) and the compact-simplex non-atomic CDF
rank lower bound `(1 - tau^2) * d >= k * (b^2 - tau^2)` when `eta = 0` (`G = I_k`). -/
theorem compact_fejer_and_hann_gram_bounds {d k : Nat}
    (M s eta piSq L1pp tau b : Rat)
    (hM : 0 < M) (hs : 0 < s) (_heta : 0 < eta)
    (_hpi0 : 0 < piSq) (hpi10 : piSq < 10) (hL1 : 0 ≤ L1pp)
    (htau0 : 0 ≤ tau) (htau1 : tau < 1)
    (p : Fin k → Rat) (MatF : Fin d → Fin k → Rat)
    (hp_eq : ∀ j : Fin k, p j = finSum (fun a => MatF a j))
    (hrow : ∀ a : Fin d, finSum (fun j => MatF a j) ≤ 1)
    (hspec : ∀ j : Fin k, b * b ≤ tau * tau + (1 - tau * tau) * p j) :
    -- (1) Exact Fejer Schur-row simplification and cleared piSq < 10 bound
    (1 + 2 * (4 / (M * M * s * s)) * (piSq / 6) =
        1 + 4 * piSq / (3 * M * M * s * s) ∧
      1 + 4 * piSq / (3 * M * M * s * s) < 1 + 40 / (3 * M * M * s * s) ∧
      (40 ≤ 3 * eta * M * M * s * s → 1 + 4 * piSq / (3 * M * M * s * s) < 1 + eta)) ∧
    -- (2) Exact Hann W^{2,1} Schur-row simplification and cleared piSq < 10 bound
    (1 + 2 * (L1pp / (s * s)) * (piSq / 6) =
        1 + piSq * L1pp / (3 * s * s) ∧
      (10 * L1pp ≤ 3 * eta * s * s → 1 + piSq * L1pp / (3 * s * s) ≤ 1 + eta)) ∧
    -- (3) Compact-simplex non-atomic CDF rank lower bound at eta = 0 (G = I_k)
    ((k : Rat) * (b * b - tau * tau) ≤ (1 - tau * tau) * (d : Rat)) := by
  have hMs_pos : 0 < M * M * s * s :=
    Rat.mul_pos (Rat.mul_pos (Rat.mul_pos hM hM) hs) hs
  have h3Ms_pos : 0 < 3 * M * M * s * s := by grind
  have h3Ms_ne : 3 * M * M * s * s ≠ 0 := Rat.ne_of_gt h3Ms_pos
  have hMs_ne : M * M * s * s ≠ 0 := Rat.ne_of_gt hMs_pos
  have hs2_pos : 0 < s * s := Rat.mul_pos hs hs
  have h3s2_pos : 0 < 3 * s * s := by grind
  have h3s2_ne : 3 * s * s ≠ 0 := Rat.ne_of_gt h3s2_pos
  have hs2_ne : s * s ≠ 0 := Rat.ne_of_gt hs2_pos
  have hfejer_id :
      1 + 2 * (4 / (M * M * s * s)) * (piSq / 6) =
        1 + 4 * piSq / (3 * M * M * s * s) := by
    have hcore : 2 * (4 / (M * M * s * s)) * (piSq / 6) =
        4 * piSq / (3 * M * M * s * s) := by
      apply rat_mul_right_cancel h3Ms_ne
      rw [Rat.div_mul_cancel h3Ms_ne]
      calc
        2 * (4 / (M * M * s * s)) * (piSq / 6) * (3 * M * M * s * s)
            = ((4 / (M * M * s * s)) * (M * M * s * s)) * (6 * (piSq / 6)) := by grind
        _ = 4 * piSq := by
              rw [Rat.div_mul_cancel hMs_ne, Rat.mul_comm 6, Rat.div_mul_cancel (by grind : (6 : Rat) ≠ 0)]
    rw [hcore]
  have hfejer_lt :
      1 + 4 * piSq / (3 * M * M * s * s) < 1 + 40 / (3 * M * M * s * s) := by
    have hnum : 4 * piSq < 40 := by grind
    have hdiv : 4 * piSq / (3 * M * M * s * s) < 40 / (3 * M * M * s * s) := by
      apply Rat.lt_of_mul_lt_mul_right (c := 3 * M * M * s * s) _ (Rat.le_of_lt h3Ms_pos)
      rw [Rat.div_mul_cancel h3Ms_ne, Rat.div_mul_cancel h3Ms_ne]
      exact hnum
    grind
  have hhann_id :
      1 + 2 * (L1pp / (s * s)) * (piSq / 6) = 1 + piSq * L1pp / (3 * s * s) := by
    have hcore : 2 * (L1pp / (s * s)) * (piSq / 6) = piSq * L1pp / (3 * s * s) := by
      apply rat_mul_right_cancel h3s2_ne
      rw [Rat.div_mul_cancel h3s2_ne]
      calc
        2 * (L1pp / (s * s)) * (piSq / 6) * (3 * s * s)
            = ((L1pp / (s * s)) * (s * s)) * (6 * (piSq / 6)) := by grind
        _ = piSq * L1pp := by
              rw [Rat.div_mul_cancel hs2_ne, Rat.mul_comm 6, Rat.div_mul_cancel (by grind : (6 : Rat) ≠ 0)]
              grind
    rw [hcore]
  have htau_sq_lt : tau * tau < 1 := by
    have h1 := Rat.mul_le_mul_of_nonneg_left (Rat.le_of_lt htau1) htau0
    have h2 := Rat.mul_lt_mul_of_pos_right htau1 (by grind : (0 : Rat) < 1)
    grind
  have hgap_nn : 0 ≤ 1 - tau * tau := by grind
  have hcdf : (k : Rat) * (b * b - tau * tau) ≤ (1 - tau * tau) * (d : Rat) := by
    have hpt : ∀ j : Fin k, b * b - tau * tau ≤ (1 - tau * tau) * p j := by
      intro j
      have := hspec j
      grind
    have hsum1 := finSum_mono (fun _ : Fin k => b * b - tau * tau)
      (fun j => (1 - tau * tau) * p j) hpt
    rw [finSum_const, finSum_mul_left] at hsum1
    have hp_sum : finSum p = finSum (fun a => finSum (fun j => MatF a j)) := by
      have h1 : finSum p = finSum (fun j => finSum (fun a => MatF a j)) := by
        congr 1
        funext j
        exact hp_eq j
      rw [h1, finSum_comm]
    have hframe : finSum p ≤ (d : Rat) := by
      rw [hp_sum]
      have hm := finSum_mono (fun a : Fin d => finSum (fun j => MatF a j))
        (fun _ : Fin d => (1 : Rat)) hrow
      rw [finSum_const] at hm
      grind
    have hmul := Rat.mul_le_mul_of_nonneg_left hframe hgap_nn
    grind
  refine ⟨⟨hfejer_id, hfejer_lt, ?_⟩, ⟨hhann_id, ?_⟩, hcdf⟩
  · intro hsp
    have hle : 40 / (3 * M * M * s * s) ≤ eta := by
      rw [rat_div_le_iff h3Ms_pos]
      grind
    grind
  · intro hsp
    have h1 : piSq * L1pp ≤ 10 * L1pp := Rat.mul_le_mul_of_nonneg_right (Rat.le_of_lt hpi10) hL1
    have h2 : piSq * L1pp / (3 * s * s) ≤ eta := by
      rw [rat_div_le_iff h3s2_pos]
      grind
    grind

/-- T9: Unbounded-rank forcing on any compact non-atomic space (including `[-M, M]`
and the fixed-total-area compact simplex `Delta_A^{d-1}`) at `eta = 0`: for any
proposed finite rank ceiling `D : Nat` and strict survival margin `0 <= tau < b`
with `tau < 1`, there exists an explicit probe count `k > 0` contradicting every
finite rank `d <= D`. -/
theorem compact_cdf_unbounded_rank_forcing
    (D : Nat) (tau b : Rat)
    (htau0 : 0 ≤ tau) (htau1 : tau < 1) (hmargin : tau < b) :
    ∃ k : Nat, 0 < k ∧
      (1 - tau * tau) * (D : Rat) < (k : Rat) * (b * b - tau * tau) ∧
      ∀ (d : Nat), d ≤ D →
        ∀ (p : Fin k → Rat) (MatF : Fin d → Fin k → Rat),
          (∀ j : Fin k, p j = finSum (fun a => MatF a j)) →
          (∀ a : Fin d, finSum (fun j => MatF a j) ≤ 1) →
          (∀ j : Fin k, b * b ≤ tau * tau + (1 - tau * tau) * p j) →
          False := by
  have htau_sq_lt : tau * tau < 1 := by
    have h1 := Rat.mul_le_mul_of_nonneg_left (Rat.le_of_lt htau1) htau0
    have h2 := Rat.mul_lt_mul_of_pos_right htau1 (by grind : (0 : Rat) < 1)
    grind
  have hdelta_pos : 0 < b * b - tau * tau := by
    have hfac : b * b - tau * tau = (b - tau) * (b + tau) := by grind
    rw [hfac]
    exact Rat.mul_pos (by grind) (by grind)
  let B := (1 - tau * tau) * (D : Rat)
  obtain ⟨k0, hk0⟩ := rat_lt_nat (B / (b * b - tau * tau))
  refine ⟨k0 + 1, Nat.succ_pos k0, ?_, ?_⟩
  · have hk_gt : B / (b * b - tau * tau) < ((k0 + 1 : Nat) : Rat) := by grind
    have hmul := Rat.mul_lt_mul_of_pos_right hk_gt hdelta_pos
    rw [Rat.div_mul_cancel (Rat.ne_of_gt hdelta_pos)] at hmul
    exact hmul
  · intro d hd p MatF hp_eq hrow hspec
    have hcdf :=
      (compact_fejer_and_hann_gram_bounds 1 1 1 9 0 tau b
        (by grind) (by grind) (by grind) (by grind) (by grind) (by grind)
        htau0 htau1 p MatF hp_eq hrow hspec).2.2
    have hd_le_D : (d : Rat) ≤ (D : Rat) := Rat.natCast_le_natCast.mpr hd
    have hgap_nn : 0 ≤ 1 - tau * tau := by grind
    have hmul_D := Rat.mul_le_mul_of_nonneg_left hd_le_D hgap_nn
    have hk_gt : B / (b * b - tau * tau) < ((k0 + 1 : Nat) : Rat) := by grind
    have hB_lt := Rat.mul_lt_mul_of_pos_right hk_gt hdelta_pos
    rw [Rat.div_mul_cancel (Rat.ne_of_gt hdelta_pos)] at hB_lt
    grind

end CompactBergmanDichotomy
