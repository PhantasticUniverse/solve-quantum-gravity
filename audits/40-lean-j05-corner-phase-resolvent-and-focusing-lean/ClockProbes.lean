-- SPDX-License-Identifier: MIT
import Init.Data.Rat.Lemmas
import Init.Grind.Ordered.Rat

/-! Core Lean 4.36.0 (Init-only) formalization for Audit 40 (C06 / C07 / J05):
Quantitative corner-phase resolvent-tail rank budgets, sharpness of the
sufficient margin `b > tau` (with an equality countermodel to the scalar
inequalities), two-sided replica-ratio bounds and incompatibility (requiring
positive finite rank `0 < d < ∞`), fixed-observer unbounded-rank forcing,
Bessel CDF leakage, signed cycle variance and quarter-gap bound (v5 Appendix
D.2, Eqs. (D.24)–(D.25), with Candler's (S17) quarter-gap refinement), and the
exact circle kinetic eigenvalue lattice count (with a conditional rational
cutoff equivalence).

Prior-art attribution: the abstract gravitational corner phase obstruction and
CDF construction originate in S31 (OpenPhysicsForum/null-cone-QG, ed3339a294),
S16 (Chaurasia, sec4_edge.tex), S05 (Basala, F14-F15), Ageev P13
(arXiv:2612.15375v1 Eq. (366)), and Chandrasekaran JT Eqs. (2.14a)-(2.14c); the
quarter-gap refinement also appears in S17 (Candler). This module formalizes
the quantitative finite-probe rational/algebraic bounds over `Rat` and `Int`.

Scope: Spectral theorem realization, continuum Riemann-Lebesgue convergence,
Hilbert-space frame/Gram bounds, fixed-fraction rim chart correction, and
physical domain matching remain external analytic obligations.
-/

namespace ClockProbes

-- ============================================================================
-- Common Rational & Finite-Sum Helpers
-- ============================================================================

/-- Positive part `max x 0` on exact rationals. -/
def posPart (x : Rat) : Rat :=
  if 0 ≤ x then x else 0

/-- Finite sum over `Fin n`. -/
def finSum : {n : Nat} → (Fin n → Rat) → Rat
  | 0, _ => 0
  | _ + 1, f => f 0 + finSum (fun i => f i.succ)

/-- Exact second-Renyi replica ratio `(sum w_i^2) / (sum w_i)^2` on `Fin n`. -/
def replicaRatio {n : Nat} (w : Fin n → Rat) : Rat :=
  finSum (fun i => w i * w i) / (finSum w * finSum w)

/-- Canonical integer mode index `i - K` mapping `Fin (1 + 2 * K)` onto `[-K, K]`. -/
def idxToMode (K : Nat) (i : Fin (1 + 2 * K)) : Int :=
  (i.val : Int) - (K : Int)

private theorem rat_sq_nonneg (x : Rat) : 0 ≤ x * x := by
  by_cases h : 0 ≤ x
  · exact Rat.mul_nonneg h h
  · have hn : 0 ≤ -x := by grind
    have hp := Rat.mul_nonneg hn hn
    grind

private theorem posPart_nonneg (x : Rat) : 0 ≤ posPart x := by
  unfold posPart
  split <;> grind

private theorem posPart_le_of_le {x y : Rat} (hy : 0 ≤ y) (hxy : x ≤ y) :
    posPart x ≤ y := by
  unfold posPart
  split <;> grind

private theorem posPart_eq_self_of_nonneg {x : Rat} (hx : 0 ≤ x) :
    posPart x = x := by
  unfold posPart
  exact ite_eq_left hx

private theorem posPart_eq_zero_of_nonpos {x : Rat} (hx : x ≤ 0) :
    posPart x = 0 := by
  unfold posPart
  split
  · grind
  · rfl

private theorem posPart_mono {x y : Rat} (hxy : x ≤ y) :
    posPart x ≤ posPart y := by
  unfold posPart
  split <;> split <;> grind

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

private theorem rat_le_div_iff {a b c : Rat} (hc : 0 < c) : a ≤ b / c ↔ a * c ≤ b := by
  constructor
  · intro h
    have hmul := Rat.mul_le_mul_of_nonneg_right h (Rat.le_of_lt hc)
    rwa [Rat.div_mul_cancel (Rat.ne_of_gt hc)] at hmul
  · intro h
    apply Rat.le_of_mul_le_mul_right (c := c) _ hc
    rwa [Rat.div_mul_cancel (Rat.ne_of_gt hc)]

private theorem rat_div_eq_iff {a b c : Rat} (hb : b ≠ 0) : a / b = c ↔ a = c * b := by
  constructor
  · intro h
    rw [← h, Rat.div_mul_cancel hb]
  · intro h
    rw [h, Rat.mul_div_cancel hb]

private theorem rat_sub_div (a b c : Rat) : (a - b) / c = a / c - b / c := by
  rw [Rat.div_def, Rat.div_def, Rat.div_def]
  grind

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

private theorem finSum_sub {n : Nat} (f g : Fin n → Rat) :
    finSum (fun i => f i - g i) = finSum f - finSum g := by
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

private theorem finSum_nonneg {n : Nat} (f : Fin n → Rat) (hf : ∀ i, 0 ≤ f i) :
    0 ≤ finSum f := by
  induction n with
  | zero => exact Rat.le_refl
  | succ m ih =>
    exact Rat.add_nonneg (hf 0) (ih (fun i => f i.succ) (fun i => hf i.succ))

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

private theorem finSum_cauchy_schwarz_ones {n : Nat} (w : Fin n → Rat) :
    finSum w * finSum w ≤ (n : Rat) * finSum (fun i => w i * w i) := by
  cases n with
  | zero => simp [finSum]
  | succ m =>
    have hnpos : 0 < ((m + 1 : Nat) : Rat) := by grind
    have hnne : ((m + 1 : Nat) : Rat) ≠ 0 := Rat.ne_of_gt hnpos
    let mu := finSum w / ((m + 1 : Nat) : Rat)
    have hsq_nn : 0 ≤ finSum (fun i => (w i - mu) * (w i - mu)) :=
      finSum_nonneg _ (fun i => rat_sq_nonneg (w i - mu))
    have hexp : finSum (fun i => (w i - mu) * (w i - mu)) =
        finSum (fun i => w i * w i) - 2 * mu * finSum w +
          mu * mu * ((m + 1 : Nat) : Rat) := by
      have hpt : (fun i => (w i - mu) * (w i - mu)) =
          (fun i => w i * w i - (2 * mu) * w i + mu * mu) := by
        funext i
        grind
      rw [hpt, finSum_add, finSum_sub, finSum_mul_left, finSum_const]
    have hmul_id : mu * ((m + 1 : Nat) : Rat) = finSum w :=
      Rat.div_mul_cancel hnne
    have hmul := Rat.mul_le_mul_of_nonneg_left (hexp ▸ hsq_nn) (Rat.le_of_lt hnpos)
    have h1 : ((m + 1 : Nat) : Rat) * (2 * mu * finSum w) = 2 * (finSum w * finSum w) := by
      calc
        ((m + 1 : Nat) : Rat) * (2 * mu * finSum w)
            = 2 * (mu * ((m + 1 : Nat) : Rat)) * finSum w := by grind
        _ = 2 * (finSum w * finSum w) := by rw [hmul_id]; grind
    have h2 : ((m + 1 : Nat) : Rat) * (mu * mu * ((m + 1 : Nat) : Rat)) =
        finSum w * finSum w := by
      calc
        ((m + 1 : Nat) : Rat) * (mu * mu * ((m + 1 : Nat) : Rat))
            = (mu * ((m + 1 : Nat) : Rat)) * (mu * ((m + 1 : Nat) : Rat)) := by grind
        _ = finSum w * finSum w := by rw [hmul_id]
    grind

-- ============================================================================
-- L1-L4b: Resolvent-Tail Rank Budgets and Threshold-Margin Sharpness
-- ============================================================================

/-- L1: One-probe resolvent-tail positive-part lower bound.
From `0 <= tau <= 1`, `0 <= p <= 1`, and the spectral/commutator inequality
`posPart (b - e)^2 <= tau^2 + (1 - tau^2) * p`, the excess above the tail
threshold `tau^2` is bounded by `(1 - tau^2) * p <= 1 - tau^2`. -/
theorem one_probe_resolvent_lower_bound
    (b e p tau : Rat)
    (htau0 : 0 ≤ tau) (htau1 : tau ≤ 1)
    (hp0 : 0 ≤ p) (hp1 : p ≤ 1)
    (hbound : posPart (b - e) * posPart (b - e) ≤ tau * tau + (1 - tau * tau) * p) :
    0 ≤ posPart (posPart (b - e) * posPart (b - e) - tau * tau) ∧
    posPart (posPart (b - e) * posPart (b - e) - tau * tau) ≤ (1 - tau * tau) * p ∧
    (1 - tau * tau) * p ≤ 1 - tau * tau := by
  have htau_sq_le : tau * tau ≤ 1 := by
    have h1 := Rat.mul_le_mul_of_nonneg_left htau1 htau0
    have h2 := Rat.mul_le_mul_of_nonneg_right htau1 (by grind : (0 : Rat) ≤ 1)
    grind
  have hgap_nn : 0 ≤ 1 - tau * tau := by grind
  have hprod_nn : 0 ≤ (1 - tau * tau) * p := Rat.mul_nonneg hgap_nn hp0
  have hdiff : posPart (b - e) * posPart (b - e) - tau * tau ≤ (1 - tau * tau) * p := by
    grind
  refine ⟨posPart_nonneg _, posPart_le_of_le hprod_nn hdiff, ?_⟩
  have hcap := Rat.mul_le_mul_of_nonneg_left hp1 hgap_nn
  grind

/-- L2: Finite summation interchange and Bessel frame-mass bound.
For any rank-`d` basis matrix `M : Fin d -> Fin k -> Rat` whose rows each sum
to at most `1 + eta`, summing across probes yields at most `(1 + eta) * d`. -/
theorem frame_mass_sum_bound {d k : Nat} (M : Fin d → Fin k → Rat) (eta : Rat)
    (hrow : ∀ a : Fin d, finSum (fun j => M a j) ≤ 1 + eta) :
    finSum (fun j => finSum (fun a => M a j)) =
      finSum (fun a => finSum (fun j => M a j)) ∧
    finSum (fun j => finSum (fun a => M a j)) ≤ (1 + eta) * (d : Rat) := by
  have hswap := finSum_comm M
  have hmono := finSum_mono (fun a : Fin d => finSum (fun j => M a j))
    (fun _ : Fin d => 1 + eta) hrow
  rw [finSum_const] at hmono
  exact ⟨hswap, by rw [hswap]; exact hmono⟩

/-- L3: Sharp-projection rank budget (corresponding to `tau = 0`).
Summing per-probe survival bounds `posPart (b - e_j)^2 <= p_j` against a frame
total `sum p_j <= (1 + eta) * d` bounds the total survival sum by `(1 + eta) * d`. -/
theorem sharp_projection_rank_budget {d k : Nat} (b eta : Rat) (e p : Fin k → Rat)
    (hprobe : ∀ j : Fin k, posPart (b - e j) * posPart (b - e j) ≤ p j)
    (hframe : finSum p ≤ (1 + eta) * (d : Rat)) :
    finSum (fun j => posPart (b - e j) * posPart (b - e j)) ≤ (1 + eta) * (d : Rat) := by
  have hsum := finSum_mono (fun j => posPart (b - e j) * posPart (b - e j)) p hprobe
  exact Rat.le_trans hsum hframe

/-- L4: Resolvent-tail rank budget combining L1 and L2.
For `k` probes with accepted masses `p_j = sum_a M_{a,j}` in `[0, 1]` and row
Gram bounds `sum_j M_{a,j} <= 1 + eta`, the resolvent-tail excess sum satisfies
`S <= (1 + eta) * (1 - tau^2) * d`. -/
theorem resolvent_tail_rank_budget {d k : Nat}
    (b eta tau : Rat) (e p : Fin k → Rat) (M : Fin d → Fin k → Rat)
    (htau0 : 0 ≤ tau) (htau1 : tau ≤ 1)
    (hp0 : ∀ j : Fin k, 0 ≤ p j) (hp1 : ∀ j : Fin k, p j ≤ 1)
    (hp_eq : ∀ j : Fin k, p j = finSum (fun a => M a j))
    (hrow : ∀ a : Fin d, finSum (fun j => M a j) ≤ 1 + eta)
    (hspec : ∀ j : Fin k,
      posPart (b - e j) * posPart (b - e j) ≤ tau * tau + (1 - tau * tau) * p j) :
    finSum (fun j => posPart (posPart (b - e j) * posPart (b - e j) - tau * tau)) ≤
      (1 + eta) * (1 - tau * tau) * (d : Rat) := by
  have htau_sq_le : tau * tau ≤ 1 := by
    have h1 := Rat.mul_le_mul_of_nonneg_left htau1 htau0
    have h2 := Rat.mul_le_mul_of_nonneg_right htau1 (by grind : (0 : Rat) ≤ 1)
    grind
  have hgap_nn : 0 ≤ 1 - tau * tau := by grind
  have hpt : ∀ j : Fin k,
      posPart (posPart (b - e j) * posPart (b - e j) - tau * tau) ≤ (1 - tau * tau) * p j :=
    fun j => (one_probe_resolvent_lower_bound b (e j) (p j) tau htau0 htau1
      (hp0 j) (hp1 j) (hspec j)).2.1
  have hsum1 := finSum_mono _ (fun j => (1 - tau * tau) * p j) hpt
  rw [finSum_mul_left] at hsum1
  have hp_sum_eq : finSum p = finSum (fun j => finSum (fun a => M a j)) := by
    congr 1
    funext j
    exact hp_eq j
  have hframe := (frame_mass_sum_bound M eta hrow).2
  rw [← hp_sum_eq] at hframe
  have hmul := Rat.mul_le_mul_of_nonneg_left hframe hgap_nn
  have hrhs : (1 - tau * tau) * ((1 + eta) * (d : Rat)) =
      (1 + eta) * (1 - tau * tau) * (d : Rat) := by grind
  rw [hrhs] at hmul
  exact Rat.le_trans hsum1 hmul

/-- L4b: Sharpness of the sufficient margin `b > tau` (equality countermodel to the scalar inequalities).
Strict excess `b > tau` is a sufficient margin whose weakening to equality `b = tau`
does not guarantee rank growth through the L4 budget argument: at `b = tau` with zero
commutator error `e_j = 0`, the spectral bound holds with `p_j = 0`, the excess sum `S`
vanishes identically, and `d = 0` is permitted for every probe count `k`. Conversely,
any strict excess `b > tau` (even at `k = 1`, `e_0 = 0`) makes `S > 0` and rules out
`d = 0`. Note: this `d = 0` construction is a countermodel to the abstract scalar
inequalities, NOT a proof that strict excess is necessary for rank growth in general
(for an actual resolvent with normalized observer, `L > 0`, and zero physical accepted
rank, `b < tau` holds at every finite regulator; equality can occur in the limit).
The theorem symbol name is retained for reference stability. -/
theorem resolvent_threshold_strict_necessity
    (k : Nat) (eta tau : Rat)
    (htau0 : 0 ≤ tau) (htau1 : tau < 1) (heta : 0 ≤ eta) :
    ((∀ _ : Fin k,
        posPart (tau - 0) * posPart (tau - 0) ≤ tau * tau + (1 - tau * tau) * 0) ∧
      finSum (fun _ : Fin k => posPart (posPart (tau - 0) * posPart (tau - 0) - tau * tau)) = 0 ∧
      finSum (fun _ : Fin k => posPart (posPart (tau - 0) * posPart (tau - 0) - tau * tau)) ≤
        (1 + eta) * (1 - tau * tau) * (0 : Rat)) ∧
    (0 < (1 + eta) * (1 - tau * tau) ∧
      ∀ b : Rat, tau < b →
        0 < posPart (posPart (b - 0) * posPart (b - 0) - tau * tau) ∧
        (1 + eta) * (1 - tau * tau) * (0 : Rat) <
          posPart (posPart (b - 0) * posPart (b - 0) - tau * tau)) := by
  have hpp_tau : posPart (tau - 0) = tau := by
    have hsub : tau - 0 = tau := by grind
    rw [hsub, posPart_eq_self_of_nonneg htau0]
  have hzero_term : posPart (posPart (tau - 0) * posPart (tau - 0) - tau * tau) = 0 := by
    rw [hpp_tau]
    have hd : tau * tau - tau * tau = 0 := by grind
    rw [hd, posPart_eq_zero_of_nonpos Rat.le_refl]
  have htau_lt_1 : tau * tau < 1 := by
    have h1 := Rat.mul_le_mul_of_nonneg_left (Rat.le_of_lt htau1) htau0
    have h2 := Rat.mul_lt_mul_of_pos_right htau1 (by grind : (0 : Rat) < 1)
    have h3 : tau * tau ≤ tau := by grind
    grind
  have hcoef_pos : 0 < (1 + eta) * (1 - tau * tau) :=
    Rat.mul_pos (by grind) (by grind)
  refine ⟨⟨?_, ?_, ?_⟩, hcoef_pos, ?_⟩
  · intro _
    rw [hpp_tau]
    grind
  · have hfn : (fun _ : Fin k => posPart (posPart (tau - 0) * posPart (tau - 0) - tau * tau)) =
        (fun _ : Fin k => (0 : Rat)) := by
      funext _
      exact hzero_term
    rw [hfn, finSum_zero]
  · have hfn : (fun _ : Fin k => posPart (posPart (tau - 0) * posPart (tau - 0) - tau * tau)) =
        (fun _ : Fin k => (0 : Rat)) := by
      funext _
      exact hzero_term
    rw [hfn, finSum_zero]
    grind
  · intro b hb
    have hb0 : 0 ≤ b := by grind
    have hsub : b - 0 = b := by grind
    have hpp_b : posPart (b - 0) = b := by
      rw [hsub, posPart_eq_self_of_nonneg hb0]
    have hdiff_pos : 0 < b * b - tau * tau := by
      have hfac : b * b - tau * tau = (b - tau) * (b + tau) := by grind
      rw [hfac]
      exact Rat.mul_pos (by grind) (by grind)
    have hpos : 0 < posPart (posPart (b - 0) * posPart (b - 0) - tau * tau) := by
      rw [hpp_b, posPart_eq_self_of_nonneg (Rat.le_of_lt hdiff_pos)]
      exact hdiff_pos
    have hrhs_zero : (1 + eta) * (1 - tau * tau) * (0 : Rat) = 0 := by grind
    refine ⟨hpos, ?_⟩
    rw [hrhs_zero]
    exact hpos

-- ============================================================================
-- L5a-L6: Replica Ratios, Incompatibility, and Unbounded-Rank Forcing
-- ============================================================================

/-- L5a: Two-sided bounds and equal-weight saturation for the exact replica ratio
`R = (sum w_i^2) / (sum w_i)^2` when `0 < c <= w_i <= 1` on `N >= 1` states:
`1 / N <= R <= 1 / (c * N)`, with exact equality `R = 1 / N` when all `w_i = w0 > 0`. -/
theorem replica_ratio_two_sided_bounds {N : Nat} (hN : 0 < N) (c : Rat) (hc : 0 < c)
    (w : Fin N → Rat) (hw : ∀ i : Fin N, c ≤ w i ∧ w i ≤ 1) :
    1 / (N : Rat) ≤ replicaRatio w ∧
    replicaRatio w ≤ 1 / (c * (N : Rat)) ∧
    (∀ w0 : Rat, 0 < w0 → (∀ i : Fin N, w i = w0) → replicaRatio w = 1 / (N : Rat)) := by
  have hNpos : 0 < (N : Rat) := Rat.natCast_lt_natCast.mpr hN
  have hcNpos : 0 < c * (N : Rat) := Rat.mul_pos hc hNpos
  have hsum_lo : c * (N : Rat) ≤ finSum w := by
    have h := finSum_mono (fun _ : Fin N => c) w (fun i => (hw i).1)
    rwa [finSum_const] at h
  have hsum_pos : 0 < finSum w := by grind
  have hsum_sq_pos : 0 < finSum w * finSum w := Rat.mul_pos hsum_pos hsum_pos
  have hlower : 1 / (N : Rat) ≤ replicaRatio w := by
    unfold replicaRatio
    rw [rat_le_div_iff hsum_sq_pos]
    have hcs : finSum w * finSum w ≤ finSum (fun i => w i * w i) * (N : Rat) := by
      have h := finSum_cauchy_schwarz_ones w
      rwa [Rat.mul_comm (N : Rat)] at h
    have hdiv := (rat_div_le_iff hNpos).mpr hcs
    have hcomm : 1 / (N : Rat) * (finSum w * finSum w) =
        (finSum w * finSum w) / (N : Rat) := by
      rw [Rat.div_def, Rat.div_def]
      grind
    rw [hcomm]
    exact hdiv
  have hupper : replicaRatio w ≤ 1 / (c * (N : Rat)) := by
    unfold replicaRatio
    rw [rat_div_le_iff hsum_sq_pos]
    have hw_sq_le : ∀ i : Fin N, w i * w i ≤ w i := by
      intro i
      have hwi0 : 0 ≤ w i := by have := (hw i).1; grind
      have h1 := Rat.mul_le_mul_of_nonneg_left (hw i).2 hwi0
      grind
    have hsq_le_sum : finSum (fun i => w i * w i) ≤ finSum w :=
      finSum_mono _ _ hw_sq_le
    have hmul_sum : finSum w ≤ (1 / (c * (N : Rat))) * (finSum w * finSum w) := by
      have hcle : finSum w * (c * (N : Rat)) ≤ finSum w * finSum w :=
        Rat.mul_le_mul_of_nonneg_left hsum_lo (Rat.le_of_lt hsum_pos)
      have hstep := (rat_le_div_iff hcNpos).mpr hcle
      have hre : (finSum w * finSum w) / (c * (N : Rat)) =
          1 / (c * (N : Rat)) * (finSum w * finSum w) := by
        rw [Rat.div_def, Rat.div_def]
        grind
      rwa [hre] at hstep
    exact Rat.le_trans hsq_le_sum hmul_sum
  refine ⟨hlower, hupper, ?_⟩
  intro w0 hw0 hconst
  unfold replicaRatio
  have h1 : finSum (fun i : Fin N => w i * w i) = (w0 * w0) * (N : Rat) := by
    have hfn : (fun i : Fin N => w i * w i) = (fun _ : Fin N => w0 * w0) := by
      funext i
      rw [hconst i]
    rw [hfn, finSum_const]
  have h2 : finSum w = w0 * (N : Rat) := by
    have hfn : w = (fun _ : Fin N => w0) := by
      funext i
      exact hconst i
    rw [hfn, finSum_const]
  rw [h1, h2]
  have hNne : (N : Rat) ≠ 0 := Rat.ne_of_gt hNpos
  have hw0ne : w0 ≠ 0 := Rat.ne_of_gt hw0
  have hden_ne : (w0 * (N : Rat)) * (w0 * (N : Rat)) ≠ 0 := by
    intro hz
    rcases Rat.mul_eq_zero.mp hz with h0 | h0 <;>
      rcases Rat.mul_eq_zero.mp h0 with ha | hb <;>
      first | exact hw0ne ha | exact hNne hb
  rw [rat_div_eq_iff hden_ne]
  have hcancel : 1 / (N : Rat) * ((w0 * (N : Rat)) * (w0 * (N : Rat))) =
      (w0 * w0) * (N : Rat) := by
    calc
      1 / (N : Rat) * ((w0 * (N : Rat)) * (w0 * (N : Rat)))
          = (1 / (N : Rat) * (N : Rat)) * ((w0 * w0) * (N : Rat)) := by grind
      _ = (w0 * w0) * (N : Rat) := by
            rw [Rat.div_mul_cancel hNne]
            grind
  exact hcancel.symm

/-- L5b: Quantitative incompatibility among resolvent survival `S`, probe-frame
Gram-bound slack `eta` (with per-probe commutator errors `e j`), and a uniform
positive replica weight floor `0 < c <= w_i <= 1` on a positive finite rank
`0 < d < ∞` (`hd : 0 < d`, `d : Nat`):
`c * R * d <= 1` and `c * R * S <= (1 + eta) * (1 - tau^2)`.
Positive finite rank `0 < d < ∞` is required (replica ratios are undefined at `d = 0`
and require finite `d`), and an asymptotic contradiction additionally requires a
nonvanishing replica ratio, a uniform positive weight floor, and arbitrarily large
admissible fixed probe families with controlled Gram bounds. -/
theorem resolvent_replica_incompatibility {d k : Nat}
    (hd : 0 < d) (c b eta tau : Rat) (hc : 0 < c) (heta : 0 ≤ eta)
    (w : Fin d → Rat) (hw : ∀ i : Fin d, c ≤ w i ∧ w i ≤ 1)
    (e p : Fin k → Rat) (M : Fin d → Fin k → Rat)
    (htau0 : 0 ≤ tau) (htau1 : tau ≤ 1)
    (hp0 : ∀ j : Fin k, 0 ≤ p j) (hp1 : ∀ j : Fin k, p j ≤ 1)
    (hp_eq : ∀ j : Fin k, p j = finSum (fun a => M a j))
    (hrow : ∀ a : Fin d, finSum (fun j => M a j) ≤ 1 + eta)
    (hspec : ∀ j : Fin k,
      posPart (b - e j) * posPart (b - e j) ≤ tau * tau + (1 - tau * tau) * p j) :
    let S := finSum (fun j => posPart (posPart (b - e j) * posPart (b - e j) - tau * tau))
    let R := replicaRatio w
    c * R * (d : Rat) ≤ 1 ∧ c * R * S ≤ (1 + eta) * (1 - tau * tau) := by
  have hdpos : 0 < (d : Rat) := Rat.natCast_lt_natCast.mpr hd
  have hcdpos : 0 < c * (d : Rat) := Rat.mul_pos hc hdpos
  have hR_upper : replicaRatio w ≤ 1 / (c * (d : Rat)) :=
    (replica_ratio_two_sided_bounds hd c hc w hw).2.1
  have hR_nn : 0 ≤ replicaRatio w := by
    have hlow := (replica_ratio_two_sided_bounds hd c hc w hw).1
    have hinv_pos : 0 < 1 / (d : Rat) := rat_div_pos (by grind) hdpos
    grind
  have hcRd_le : c * replicaRatio w * (d : Rat) ≤ 1 := by
    have hmul := Rat.mul_le_mul_of_nonneg_left hR_upper (Rat.le_of_lt hcdpos)
    have hcancel : c * (d : Rat) * (1 / (c * (d : Rat))) = 1 := by
      rw [Rat.mul_comm, Rat.div_mul_cancel (Rat.ne_of_gt hcdpos)]
    grind
  have hbudget := resolvent_tail_rank_budget b eta tau e p M htau0 htau1 hp0 hp1 hp_eq hrow hspec
  have htau_sq_le : tau * tau ≤ 1 := by
    have h1 := Rat.mul_le_mul_of_nonneg_left htau1 htau0
    have h2 := Rat.mul_le_mul_of_nonneg_right htau1 (by grind : (0 : Rat) ≤ 1)
    grind
  have hcR_nn : 0 ≤ c * replicaRatio w := Rat.mul_nonneg (Rat.le_of_lt hc) hR_nn
  have hcoef_nn : 0 ≤ (1 + eta) * (1 - tau * tau) :=
    Rat.mul_nonneg (by grind) (by grind)
  have hstep1 := Rat.mul_le_mul_of_nonneg_left hbudget hcR_nn
  have hstep2 := Rat.mul_le_mul_of_nonneg_right hcRd_le hcoef_nn
  refine ⟨hcRd_le, ?_⟩
  grind

/-- L6: Fixed-observer survival forces unbounded rank.
For any proposed finite rank ceiling `D : Nat`, `eta >= 0`, `0 <= tau < 1`,
and margin `eps >= 0` with `tau < b - eps`, there exists an explicit probe count
`k > 0` such that any `k` probes with commutator error `e_j <= eps` violate
the rank budget at every `d <= D`. -/
theorem fixed_observer_survival_unbounded_rank
    (D : Nat) (eta tau b eps : Rat)
    (heta : 0 ≤ eta) (htau0 : 0 ≤ tau) (htau1 : tau < 1)
    (hmargin : tau < b - eps) :
    ∃ k : Nat, 0 < k ∧
      ∀ (e : Fin k → Rat), (∀ j : Fin k, e j ≤ eps) →
        (1 + eta) * (1 - tau * tau) * (D : Rat) <
          finSum (fun j => posPart (posPart (b - e j) * posPart (b - e j) - tau * tau)) ∧
        ∀ (d : Nat), d ≤ D →
          ∀ (p : Fin k → Rat) (M : Fin d → Fin k → Rat),
            (∀ j : Fin k, 0 ≤ p j ∧ p j ≤ 1) →
            (∀ j : Fin k, p j = finSum (fun a => M a j)) →
            (∀ a : Fin d, finSum (fun j => M a j) ≤ 1 + eta) →
            (∀ j : Fin k,
              posPart (b - e j) * posPart (b - e j) ≤ tau * tau + (1 - tau * tau) * p j) →
            False := by
  let bmin := b - eps
  let delta := bmin * bmin - tau * tau
  have hdelta_pos : 0 < delta := by
    have hfac : delta = (bmin - tau) * (bmin + tau) := by grind
    rw [hfac]
    exact Rat.mul_pos (by grind) (by grind)
  let B := (1 + eta) * (1 - tau * tau) * (D : Rat)
  obtain ⟨k0, hk0⟩ := rat_lt_nat (B / delta)
  refine ⟨k0 + 1, Nat.succ_pos k0, ?_⟩
  intro e he
  have htau_sq_le : tau * tau ≤ 1 := by
    have h1 := Rat.mul_le_mul_of_nonneg_left (Rat.le_of_lt htau1) htau0
    have h2 := Rat.mul_le_mul_of_nonneg_right (Rat.le_of_lt htau1) (by grind : (0 : Rat) ≤ 1)
    grind
  have hgap_nn : 0 ≤ 1 - tau * tau := by grind
  have hpt_lo : ∀ j : Fin (k0 + 1),
      delta ≤ posPart (posPart (b - e j) * posPart (b - e j) - tau * tau) := by
    intro j
    have hbm_le : bmin ≤ b - e j := by have := he j; grind
    have hbm0 : 0 ≤ bmin := by grind
    have hpp_ge : bmin ≤ posPart (b - e j) := by
      have h1 : posPart bmin = bmin := posPart_eq_self_of_nonneg hbm0
      rw [← h1]
      exact posPart_mono hbm_le
    have hsq_ge : bmin * bmin ≤ posPart (b - e j) * posPart (b - e j) := by
      have h1 := Rat.mul_le_mul_of_nonneg_left hpp_ge hbm0
      have h2 := Rat.mul_le_mul_of_nonneg_right hpp_ge (posPart_nonneg (b - e j))
      exact Rat.le_trans h1 h2
    have hdiff_ge : delta ≤ posPart (b - e j) * posPart (b - e j) - tau * tau := by
      grind
    have hpp_delta : posPart delta = delta := posPart_eq_self_of_nonneg (Rat.le_of_lt hdelta_pos)
    rw [← hpp_delta]
    exact posPart_mono hdiff_ge
  have hsum_lo : delta * ((k0 + 1 : Nat) : Rat) ≤
      finSum (fun j => posPart (posPart (b - e j) * posPart (b - e j) - tau * tau)) := by
    have h := finSum_mono (fun _ : Fin (k0 + 1) => delta) _ hpt_lo
    rwa [finSum_const] at h
  have hk_gt : B / delta < ((k0 + 1 : Nat) : Rat) := by grind
  have hB_lt : B < delta * ((k0 + 1 : Nat) : Rat) := by
    have hmul := Rat.mul_lt_mul_of_pos_left hk_gt hdelta_pos
    have hcancel : delta * (B / delta) = B := by
      rw [Rat.mul_comm, Rat.div_mul_cancel (Rat.ne_of_gt hdelta_pos)]
    grind
  have hS_gt : B < finSum (fun j => posPart (posPart (b - e j) * posPart (b - e j) - tau * tau)) :=
    by grind
  refine ⟨hS_gt, ?_⟩
  intro d hd p M hp hp_eq hrow hspec
  have hbud := resolvent_tail_rank_budget b eta tau e p M htau0 (Rat.le_of_lt htau1)
    (fun j => (hp j).1) (fun j => (hp j).2) hp_eq hrow hspec
  have hd_le_D : (d : Rat) ≤ (D : Rat) := Rat.natCast_le_natCast.mpr hd
  have hcoef_nn : 0 ≤ (1 + eta) * (1 - tau * tau) := Rat.mul_nonneg (by grind) hgap_nn
  have hbud_D : (1 + eta) * (1 - tau * tau) * (d : Rat) ≤ B :=
    Rat.mul_le_mul_of_nonneg_left hd_le_D hcoef_nn
  grind

-- ============================================================================
-- L7, L9, L10: Bessel CDF Leakage, Signed Cycle Bound, and Circle Rank Count
-- ============================================================================

/-- L7: Bessel CDF mean-squared leakage lower bound.
For `N >= 1` probes with accepted weights `0 <= p_j <= 1` and total mass
`sum p_j <= d`, the average leakage satisfies `(sum (1 - p_j)) / N >= 1 - d / N`. -/
theorem bessel_cdf_leakage_lower_bound {N : Nat} (hN : 0 < N) (d : Rat) (p : Fin N → Rat)
    (hp : ∀ j : Fin N, 0 ≤ p j ∧ p j ≤ 1)
    (hmass : finSum p ≤ d) :
    (N : Rat) - d ≤ finSum (fun j => 1 - p j) ∧
    1 - d / (N : Rat) ≤ finSum (fun j => 1 - p j) / (N : Rat) ∧
    0 ≤ finSum (fun j => 1 - p j) / (N : Rat) := by
  have hNpos : 0 < (N : Rat) := Rat.natCast_lt_natCast.mpr hN
  have hNne : (N : Rat) ≠ 0 := Rat.ne_of_gt hNpos
  have hsum_leak : finSum (fun j => 1 - p j) = (N : Rat) - finSum p := by
    rw [finSum_sub, finSum_const]
    grind
  have hcleared : (N : Rat) - d ≤ finSum (fun j => 1 - p j) := by
    rw [hsum_leak]
    grind
  have havg : 1 - d / (N : Rat) ≤ finSum (fun j => 1 - p j) / (N : Rat) := by
    have hrewrite : 1 - d / (N : Rat) = ((N : Rat) - d) / (N : Rat) := by
      rw [rat_sub_div]
      have hself : (N : Rat) / (N : Rat) = 1 := by
        rw [rat_div_eq_iff hNne]
        grind
      rw [hself]
    rw [hrewrite, rat_div_le_iff hNpos]
    have hcancel : finSum (fun j => 1 - p j) / (N : Rat) * (N : Rat) =
        finSum (fun j => 1 - p j) := Rat.div_mul_cancel hNne
    rwa [hcancel]
  have hnn_terms : 0 ≤ finSum (fun j => 1 - p j) :=
    finSum_nonneg _ (fun j => by have := (hp j).2; grind)
  exact ⟨hcleared, havg, rat_div_nonneg hnn_terms (Rat.le_of_lt hNpos)⟩

/-- L9: Signed cycle variance estimate and quarter-gap bound (v5 Appendix D.2,
Eqs. (D.24)–(D.25), with Candler's (S17) quarter-gap refinement; also v5 Eqs.
(5.48), (5.53a); applies to `Re Z_P[X]` when insertions need not commute).
For `m >= 1` weights `0 < c <= weights_i <= 1` with `D = sum weights_i`,
tail trace `trOut <= m / r` (`r >= 1`), and numerator `num <= w^2 * D + sStar^2 * trOut`,
we obtain `num / D <= w^2 + sStar^2 / (r * c)` and the negative linear rank bound
`D * (delta - deltaEta / 2) <= -(deltaEta / 4) * c * m` whenever `delta <= deltaEta / 4`. -/
theorem signed_cycle_variance_and_quarter_gap {m r : Nat}
    (hm : 0 < m) (hr : 0 < r)
    (c w sStar trOut num delta deltaEta : Rat)
    (hc : 0 < c)
    (weights : Fin m → Rat) (hw : ∀ i : Fin m, c ≤ weights i ∧ weights i ≤ 1)
    (htrOut : trOut ≤ (m : Rat) / (r : Rat))
    (hnum : num ≤ w * w * finSum weights + sStar * sStar * trOut) :
    let D := finSum weights
    0 < D ∧
    c * (m : Rat) ≤ D ∧
    num / D ≤ w * w + sStar * sStar / ((r : Rat) * c) ∧
    (0 < deltaEta → delta ≤ deltaEta / 4 →
      D * (delta - deltaEta / 2) ≤ -(deltaEta / 4) * c * (m : Rat)) := by
  have hmpos : 0 < (m : Rat) := Rat.natCast_lt_natCast.mpr hm
  have hrpos : 0 < (r : Rat) := Rat.natCast_lt_natCast.mpr hr
  have hrcpos : 0 < (r : Rat) * c := Rat.mul_pos hrpos hc
  have hcm_le_D : c * (m : Rat) ≤ finSum weights := by
    have h := finSum_mono (fun _ : Fin m => c) weights (fun i => (hw i).1)
    rwa [finSum_const] at h
  have hDpos : 0 < finSum weights := by
    have hcm_pos : 0 < c * (m : Rat) := Rat.mul_pos hc hmpos
    grind
  have hvar : num / finSum weights ≤ w * w + sStar * sStar / ((r : Rat) * c) := by
    rw [rat_div_le_iff hDpos]
    have hs_nn : 0 ≤ sStar * sStar := rat_sq_nonneg sStar
    have hterm1 : sStar * sStar * trOut ≤ sStar * sStar * ((m : Rat) / (r : Rat)) :=
      Rat.mul_le_mul_of_nonneg_left htrOut hs_nn
    have hterm2 : sStar * sStar * ((m : Rat) / (r : Rat)) ≤
        (sStar * sStar / ((r : Rat) * c)) * finSum weights := by
      have hmul := Rat.mul_le_mul_of_nonneg_left hcm_le_D
        (rat_div_nonneg hs_nn (Rat.le_of_lt hrcpos))
      have heq : (sStar * sStar / ((r : Rat) * c)) * (c * (m : Rat)) =
          sStar * sStar * ((m : Rat) / (r : Rat)) := by
        have hrne : (r : Rat) ≠ 0 := Rat.ne_of_gt hrpos
        have hrcne : (r : Rat) * c ≠ 0 := Rat.ne_of_gt hrcpos
        have hleft : (sStar * sStar / ((r : Rat) * c)) * (c * (m : Rat)) * (r : Rat) =
            sStar * sStar * (m : Rat) := by
          calc
            (sStar * sStar / ((r : Rat) * c)) * (c * (m : Rat)) * (r : Rat)
                = ((sStar * sStar / ((r : Rat) * c)) * ((r : Rat) * c)) * (m : Rat) := by grind
            _ = sStar * sStar * (m : Rat) := by rw [Rat.div_mul_cancel hrcne]
        have hright : sStar * sStar * ((m : Rat) / (r : Rat)) * (r : Rat) =
            sStar * sStar * (m : Rat) := by
          calc
            sStar * sStar * ((m : Rat) / (r : Rat)) * (r : Rat)
                = sStar * sStar * (((m : Rat) / (r : Rat)) * (r : Rat)) := by grind
            _ = sStar * sStar * (m : Rat) := by rw [Rat.div_mul_cancel hrne]
        have hcancel : ((sStar * sStar / ((r : Rat) * c)) * (c * (m : Rat)) -
            sStar * sStar * ((m : Rat) / (r : Rat))) * (r : Rat) = 0 := by grind
        rcases Rat.mul_eq_zero.mp hcancel with h0 | h0
        · grind
        · exact False.elim (hrne h0)
      grind
    grind
  refine ⟨hDpos, hcm_le_D, hvar, ?_⟩
  intro hde_pos hdel
  have hmargin : delta - deltaEta / 2 ≤ -(deltaEta / 4) := by grind
  have h1 := Rat.mul_le_mul_of_nonneg_left hmargin (Rat.le_of_lt hDpos)
  have h2 := Rat.mul_le_mul_of_nonneg_right hcm_le_D (by grind : 0 ≤ deltaEta / 4)
  grind

/-- L10: Exact integer lattice count `1 + 2 * K` for `{m : Int | m^2 <= K^2}`
and its conditional rational cutoff equivalence
`1 + piSq4 * eps * m^2 <= ell <-> m^2 <= K^2` for any positive rationals
`piSq4` and `eps` satisfying `piSq4 * eps * K^2 <= ell - 1 < piSq4 * eps * (K + 1)^2`
(substituting the real constant `4 * pi^2` for `piSq4` is external). -/
theorem circle_kinetic_rank_count_identity (K : Nat) :
    (∀ m : Int, m * m ≤ (K : Int) * (K : Int) ↔ -(K : Int) ≤ m ∧ m ≤ (K : Int)) ∧
    (∀ i : Fin (1 + 2 * K), idxToMode K i * idxToMode K i ≤ (K : Int) * (K : Int)) ∧
    (∀ i j : Fin (1 + 2 * K), idxToMode K i = idxToMode K j → i = j) ∧
    (∀ m : Int, m * m ≤ (K : Int) * (K : Int) →
      ∃ i : Fin (1 + 2 * K), idxToMode K i = m) ∧
    (∀ (piSq4 eps ell : Rat),
      0 < piSq4 → 0 < eps →
      piSq4 * eps * ((K : Rat) * (K : Rat)) ≤ ell - 1 →
      ell - 1 < piSq4 * eps * (((K + 1 : Nat) : Rat) * ((K + 1 : Nat) : Rat)) →
      ∀ m : Int,
        1 + piSq4 * eps * (m : Rat) * (m : Rat) ≤ ell ↔
          m * m ≤ (K : Int) * (K : Int)) := by
  have hbound : ∀ m : Int, m * m ≤ (K : Int) * (K : Int) ↔
      -(K : Int) ≤ m ∧ m ≤ (K : Int) := by
    intro m
    constructor
    · intro hsq
      have hlo : -(K : Int) ≤ m := by
        apply Classical.byContradiction
        intro hnot
        have hlt : m < -(K : Int) := by omega
        have h1 : (K : Int) < -m := by omega
        have h2 : (K : Int) * (K : Int) < (-m) * (-m) := by
          have ha : (K : Int) * (K : Int) ≤ (K : Int) * (-m) :=
            Int.mul_le_mul_of_nonneg_left (by omega) (by omega)
          have hb : (K : Int) * (-m) < (-m) * (-m) :=
            Int.mul_lt_mul_of_pos_right h1 (by omega)
          omega
        have heq : (-m) * (-m) = m * m := by grind
        omega
      have hhi : m ≤ (K : Int) := by
        apply Classical.byContradiction
        intro hnot
        have hgt : (K : Int) < m := by omega
        have ha : (K : Int) * (K : Int) ≤ (K : Int) * m :=
          Int.mul_le_mul_of_nonneg_left (by omega) (by omega)
        have hb : (K : Int) * m < m * m :=
          Int.mul_lt_mul_of_pos_right hgt (by omega)
        omega
      exact ⟨hlo, hhi⟩
    · intro ⟨hlo, hhi⟩
      by_cases hm : 0 ≤ m
      · have ha : m * m ≤ m * (K : Int) := Int.mul_le_mul_of_nonneg_left hhi hm
        have hb : m * (K : Int) ≤ (K : Int) * (K : Int) :=
          Int.mul_le_mul_of_nonneg_right hhi (by omega)
        omega
      · have hnm : 0 ≤ -m := by omega
        have hnm_le : -m ≤ (K : Int) := by omega
        have ha : (-m) * (-m) ≤ (-m) * (K : Int) :=
          Int.mul_le_mul_of_nonneg_left hnm_le hnm
        have hb : (-m) * (K : Int) ≤ (K : Int) * (K : Int) :=
          Int.mul_le_mul_of_nonneg_right hnm_le (by omega)
        have heq : (-m) * (-m) = m * m := by grind
        omega
  refine ⟨hbound, ?_, ?_, ?_, ?_⟩
  · intro i
    rw [hbound]
    unfold idxToMode
    omega
  · intro i j hij
    unfold idxToMode at hij
    exact Fin.ext (by omega)
  · intro m hm
    have ⟨hlo, hhi⟩ := (hbound m).mp hm
    refine ⟨⟨(m + (K : Int)).toNat, by omega⟩, ?_⟩
    simp only [idxToMode]
    omega
  · intro piSq4 eps ell hpi heps hK_le hK1_gt m
    have hcpos : 0 < piSq4 * eps := Rat.mul_pos hpi heps
    have hcast_sq : (m : Rat) * (m : Rat) = ((m * m : Int) : Rat) :=
      (Rat.intCast_mul m m).symm
    have hK_sq : (K : Rat) * (K : Rat) = (((K : Int) * (K : Int) : Int) : Rat) := by
      have h1 : (((K : Int) * (K : Int) : Int) : Rat) = ((K : Int) : Rat) * ((K : Int) : Rat) :=
        Rat.intCast_mul (K : Int) (K : Int)
      rw [h1, Rat.intCast_natCast]
    have hK1_sq : ((K + 1 : Nat) : Rat) * ((K + 1 : Nat) : Rat) =
        ((((K + 1 : Nat) : Int) * ((K + 1 : Nat) : Int) : Int) : Rat) := by
      have h1 : ((((K + 1 : Nat) : Int) * ((K + 1 : Nat) : Int) : Int) : Rat) =
          (((K + 1 : Nat) : Int) : Rat) * (((K + 1 : Nat) : Int) : Rat) :=
        Rat.intCast_mul ((K + 1 : Nat) : Int) ((K + 1 : Nat) : Int)
      rw [h1, Rat.intCast_natCast]
    constructor
    · intro hle
      apply Classical.byContradiction
      intro hnot
      have hnot_range : ¬ (-(K : Int) ≤ m ∧ m ≤ (K : Int)) := by
        intro hr
        exact hnot ((hbound m).mpr hr)
      have hsq_ge : ((K + 1 : Nat) : Int) * ((K + 1 : Nat) : Int) ≤ m * m := by
        by_cases hm : 0 ≤ m
        · have hm' : ((K + 1 : Nat) : Int) ≤ m := by omega
          have ha := Int.mul_le_mul_of_nonneg_left hm' (by omega : (0 : Int) ≤ (K + 1 : Nat))
          have hb := Int.mul_le_mul_of_nonneg_right hm' hm
          omega
        · have hm' : ((K + 1 : Nat) : Int) ≤ -m := by omega
          have ha := Int.mul_le_mul_of_nonneg_left hm' (by omega : (0 : Int) ≤ (K + 1 : Nat))
          have hb := Int.mul_le_mul_of_nonneg_right hm' (by omega : (0 : Int) ≤ -m)
          have heq : (-m) * (-m) = m * m := by grind
          omega
      have hsq_ge_rat : (((K + 1 : Nat) : Rat) * ((K + 1 : Nat) : Rat)) ≤
          (m : Rat) * (m : Rat) := by
        rw [hK1_sq, hcast_sq]
        exact Rat.intCast_le_intCast.mpr hsq_ge
      have hmul := Rat.mul_le_mul_of_nonneg_left hsq_ge_rat (Rat.le_of_lt hcpos)
      grind
    · intro hm
      have hm_rat : (m : Rat) * (m : Rat) ≤ (K : Rat) * (K : Rat) := by
        rw [hcast_sq, hK_sq]
        exact Rat.intCast_le_intCast.mpr hm
      have hmul := Rat.mul_le_mul_of_nonneg_left hm_rat (Rat.le_of_lt hcpos)
      grind

end ClockProbes
