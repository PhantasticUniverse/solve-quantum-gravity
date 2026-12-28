-- SPDX-License-Identifier: MIT
import Init.Data.Rat.Lemmas
import Init.Grind.Ordered.Rat
import CompactBergmanDichotomy

/-! Core Lean 4.36.0 (Init-only) formalization for Audit 44 (C06 / C07 / J05):
Closed-cut two-copy SWAP / Hilbert-Schmidt / commutator trace defect, exact
multi-step matrix telescoping and `m(m-1)/2` ceiling, exact replica-ratio gap,
Hilbert-Schmidt non-Cauchy closed-cut separation, universal finite-dimensional
POVM Kadison-Schwarz positivity, degree-3/4 anticommutator decomposition, pure-
rational `3 -> 2` non-operator-convexity reversal witness (`p = 3, 4, 5, 6`),
analytic-vs-algebraic bridge interface, and master synthesis theorem.

Contents (10 authored public theorems):
  1. `closed_cut_swap_trace_defect_general`: general `Fin n` symmetric `K` and
     orthogonal projection `P` identity
     `Tr(P K^2 P) - Tr((P K P)^2) = ||(I - P) K P||_HS^2 = (1/2) ||[P, K]||_HS^2 >= 0`,
     instantiated on the concrete `3x3` symmetric witness (`k02^2 + k12^2`).
  2. `cycle_m_step_matrix_telescoping`: exact general `Fin n` matrix telescoping
     identity `P K^(k+1) P - (P K P)^(k+1) = sum_{j=0}^{k-1} (PKP)^j P K (I-P) K^(k-j) P`
     for all `k : Nat` (`m = k + 1 >= 1`) and any idempotent `P`.
  3. `cycle_m_step_telescoping_bound`: exact induction `sum_{j=1}^{m-1} j = m*(m-1)/2`,
     `m`-step defect ceiling `(m*(m-1)/2) * D_swap`, and exact coefficients `1` (`m = 2`),
     `3` (`m = 3`), and `6` (`m = 4`).
  4. `replica_ratio_exact_gap_nonneg`: proves
     `1/rank(P) <= R_P(2) <= R_tilde_P(2) <= 1/Tr(PWP) <= 1/(c*rank(P))`
     and exact gap `R_tilde_P(2) - R_P(2) = D_swap / (Tr(PWP))^2 >= 0`.
  5. `hs_non_cauchy_closed_cut_separation`: proves `(P2 - P1)^2 = P2 - P1` for
     nested orthogonal projections `P1 <= P2`, lower bound
     `||Phi_{P2} - Phi_{P1}||^2 >= c * rank(P2 - P1)`, and explicit non-Cauchy
     witness ruling out Hilbert-Schmidt convergence on infinite-dimensional spaces.
  6. `povm_kadison_schwarz_general`: general `m -> n` isometry `V^T V = I_n` and
     symmetric `M`: `D_2 = T_{f^2} - T_f^2 = V^T M (I - V V^T) M V` and
     `0 <= <x, D_2 x> = ||(I - V V^T) M V x||^2` for every `x : Fin n -> Rat`.
  7. `povm_p4_anticommutator_identity`: exact general `m -> n` matrix identities
     `T_{f^4} - T_f^4 = V^T M^2 (I - P) M^2 V + (T_f^2 D_2 + D_2 T_f^2) + D_2^2`
     and `T_{f^3} - T_f^3 = V^T M (I - P) M^2 V + T_f D_2`.
  8. `pure_rational_povm_kadison_vs_higher_reversal`: direct kernel matrix computation
     for the `3 -> 2` POVM `V = [[2/3, -1/3], [2/3, 2/3], [1/3, -2/3]]`,
     `M = diag(0, 2, 9)`, `psi = (2, 1)`: proves `V^T V = I_2`, `V psi = (1, 2, 0)`,
     rank-1 PSD `D_2`, positive Berezin-Lieb traces (`p = 2..6`), Kadison-Schwarz
     `16/9 > 0` (`p = 2`), and strict reversals `32/81` (`p = 3`), `30464/729` (`p = 4`),
     `2164160/6561` (`p = 5`), and `118151744/59049` (`p = 6`).
  9. `escape_routes_bridge_consequences`: conditional consequences of any
     `CompactBergmanSwapAntiWickBridge` instance separating continuum Hilbert-space
     hypotheses from the exact rational algebraic core, with non-vacuity witness
     `canonicalEscapeRoutesBridgeWitness`.
 10. `compact_bergman_swap_antiwick_master_synthesis`: master synthesis uniting the
     compact-Bergman boundary dichotomy, closed-cut SWAP/replica gap, POVM
     anticommutator reversal, and bridge instantiation.

Prior-art attribution: Chandrasekaran `arXiv:2611.34924v5` (Eqs. (4.57)-(4.59),
(5.46c)-(5.55c), (C.14)), Perreault S32 (`mik-tf/anti-wick-clock-bound`,
`1733fd5524`, Zenodo `10.5281/zenodo.25426190`, truncated `K = 160`), Perreault S34
(`mik-tf/anti-wick-operator-clock-counterexample`, `f3eb552c90`, Zenodo
`10.5281/zenodo.25582487`, untruncated vacuum counterexample on
`0.42 <= s / Lambda <= 1 - 10^(-150)`), Pasterski S31 (`OpenPhysicsForum/null-cone-QG`,
`bfc422f84f`), and Ageev P16 (`arXiv:2612.37643v1`).

Scope: Lean certifies exact finite-dimensional matrix algebra, inductions, and
rational inequalities over explicit hypotheses. Infinite-dimensional operator
traces, Fourier step-weight series, spectral Jensen, and multi-precision interval
bounds remain external analytic/numerical components.
-/

namespace ClosedCutSwapAndAntiWick

open CompactBergmanDichotomy

-- ============================================================================
-- General Finite-Dimensional Rational Matrix & Vector Primitives
-- ============================================================================

/-- Rectangular `m x n` matrix over `Rat`. -/
abbrev RectMat (m n : Nat) := Fin m → Fin n → Rat

/-- Square `n x n` matrix over `Rat`. -/
abbrev Mat (n : Nat) := RectMat n n

/-- Zero `m x n` matrix. -/
def matZero (m n : Nat) : RectMat m n := fun _ _ => 0

/-- Identity `n x n` matrix. -/
def matI (n : Nat) : Mat n := fun i j => if i = j then 1 else 0

/-- Entrywise addition of `m x n` matrices. -/
def rectAdd {m n : Nat} (A B : RectMat m n) : RectMat m n :=
  fun i j => A i j + B i j

/-- Entrywise subtraction of `m x n` matrices. -/
def rectSub {m n : Nat} (A B : RectMat m n) : RectMat m n :=
  fun i j => A i j - B i j

/-- Matrix multiplication `(m x k) * (k x n) -> (m x n)`. -/
def rectMul {m k n : Nat} (A : RectMat m k) (B : RectMat k n) : RectMat m n :=
  fun i j => finSum (fun r => A i r * B r j)

/-- Matrix transpose `(m x n) -> (n x m)`. -/
def rectTrans {m n : Nat} (A : RectMat m n) : RectMat n m :=
  fun i j => A j i

/-- Natural-number power of a square matrix (`A^0 = I`, `A^(m+1) = A * A^m`). -/
def matPow {n : Nat} (A : Mat n) : Nat → Mat n
  | 0 => matI n
  | m + 1 => rectMul A (matPow A m)

/-- Finite sum of `r` square `n x n` matrices. -/
def matSum {n : Nat} : {r : Nat} → (Fin r → Mat n) → Mat n
  | 0, _ => matZero n n
  | _ + 1, F => rectAdd (F 0) (matSum (fun i => F i.succ))

/-- Matrix trace `sum_i A_{i,i}`. -/
def matTr {n : Nat} (A : Mat n) : Rat :=
  finSum (fun i => A i i)

/-- Squared Hilbert-Schmidt / Frobenius norm `sum_{i,j} A_{i,j}^2`. -/
def rectFrobSq {m n : Nat} (A : RectMat m n) : Rat :=
  finSum (fun i => finSum (fun j => A i j * A i j))

/-- Matrix commutator `[A, B] = A B - B A`. -/
def matComm {n : Nat} (A B : Mat n) : Mat n :=
  rectSub (rectMul A B) (rectMul B A)

/-- Matrix anticommutator `{A, B} = A B + B A`. -/
def matAntiComm {n : Nat} (A B : Mat n) : Mat n :=
  rectAdd (rectMul A B) (rectMul B A)

/-- Matrix-vector product `(A x)_i = sum_j A_{i,j} x_j`. -/
def matVec {m n : Nat} (A : RectMat m n) (x : Fin n → Rat) : Fin m → Rat :=
  fun i => finSum (fun j => A i j * x j)

/-- Euclidean dot product `sum_i x_i y_i`. -/
def vecDot {n : Nat} (x y : Fin n → Rat) : Rat :=
  finSum (fun i => x i * y i)

/-- Quadratic form `<x, A x>`. -/
def quadForm {n : Nat} (A : Mat n) (x : Fin n → Rat) : Rat :=
  vecDot x (matVec A x)

/-- Triangular sum `sum_{j=0}^{m-1} j = sum_{j=1}^{m-1} j = m * (m - 1) / 2`. -/
def triSum : Nat → Rat
  | 0 => 0
  | k + 1 => triSum k + (k : Rat)

/-- Exact second-Renyi replica ratio `(sum w_i^2) / (sum w_i)^2` on `Fin n`. -/
def replicaRatio {n : Nat} (w : Fin n → Rat) : Rat :=
  finSum (fun i => w i * w i) / (finSum w * finSum w)

/-- Explicit `2 x 2` matrix constructor from its four rational entries. -/
def mat2Of (a00 a01 a10 a11 : Rat) : Mat 2 :=
  fun i j =>
    match i.val, j.val with
    | 0, 0 => a00
    | 0, 1 => a01
    | 1, 0 => a10
    | _, _ => a11

/-- Explicit `3 x 3` matrix constructor from its nine rational entries. -/
def mat3Of (a00 a01 a02 a10 a11 a12 a20 a21 a22 : Rat) : Mat 3 :=
  fun i j =>
    match i.val, j.val with
    | 0, 0 => a00
    | 0, 1 => a01
    | 0, 2 => a02
    | 1, 0 => a10
    | 1, 1 => a11
    | 1, 2 => a12
    | 2, 0 => a20
    | 2, 1 => a21
    | _, _ => a22

/-- Concrete `3 x 3` rank-2 projection `P = diag(1, 1, 0)`. -/
def proj3Top2 : Mat 3 :=
  mat3Of 1 0 0 0 1 0 0 0 0

/-- Concrete `3 x 3` real symmetric matrix from its six upper-triangular entries. -/
def symK3 (k00 k01 k02 k11 k12 k22 : Rat) : Mat 3 :=
  mat3Of k00 k01 k02 k01 k11 k12 k02 k12 k22

/-- Concrete pure-rational `3 -> 2` isometry `V = [[2/3, -1/3], [2/3, 2/3], [1/3, -2/3]]`. -/
def povmV : RectMat 3 2 :=
  fun i j =>
    match i.val, j.val with
    | 0, 0 => (2 : Rat) / 3
    | 0, 1 => -(1 : Rat) / 3
    | 1, 0 => (2 : Rat) / 3
    | 1, 1 => (2 : Rat) / 3
    | 2, 0 => (1 : Rat) / 3
    | _, _ => -(2 : Rat) / 3

/-- Concrete classical diagonal observable `M_f = diag(0, 2, 9)`. -/
def povmM : Mat 3 :=
  mat3Of 0 0 0 0 2 0 0 0 9

/-- Concrete pure-rational witness vector `psi = (2, 1)` (`V psi = (1, 2, 0)`). -/
def povmPsi : Fin 2 → Rat :=
  fun i => if i.val = 0 then 2 else 1

/-- Anti-Wick / POVM compression `T_f = V^T M_f V`. -/
def povmTf : Mat 2 :=
  rectMul (rectTrans povmV) (rectMul povmM povmV)

/-- Classical-power POVM compression `T_{f^p} = V^T M_f^p V`. -/
def povmTfp (p : Nat) : Mat 2 :=
  rectMul (rectTrans povmV) (rectMul (matPow povmM p) povmV)

/-- Operator-convexity gap `D_p = T_{f^p} - T_f^p`. -/
def povmDp (p : Nat) : Mat 2 :=
  rectSub (povmTfp p) (matPow povmTf p)

-- ============================================================================
-- Private Rational, Finite-Sum & Matrix Algebra Lemmas
-- ============================================================================

private theorem finSum_2 (f : Fin 2 → Rat) : finSum f = f 0 + f 1 := by
  change f 0 + (f 1 + 0) = f 0 + f 1
  rw [Rat.add_zero]

private theorem finSum_3 (f : Fin 3 → Rat) : finSum f = f 0 + f 1 + f 2 := by
  change f 0 + (f 1 + (f 2 + 0)) = f 0 + f 1 + f 2
  rw [Rat.add_zero, Rat.add_assoc]

private theorem mat2_ext {A B : Mat 2}
    (h00 : A 0 0 = B 0 0) (h01 : A 0 1 = B 0 1)
    (h10 : A 1 0 = B 1 0) (h11 : A 1 1 = B 1 1) : A = B := by
  funext i j
  rcases i with ⟨iv, hiv⟩
  rcases j with ⟨jv, hjv⟩
  match iv, jv with
  | 0, 0 => exact h00
  | 0, 1 => exact h01
  | 1, 0 => exact h10
  | 1, 1 => exact h11
  | _ + 2, _ => omega
  | _, _ + 2 => omega

private theorem mat3_ext {A B : Mat 3}
    (h00 : A 0 0 = B 0 0) (h01 : A 0 1 = B 0 1) (h02 : A 0 2 = B 0 2)
    (h10 : A 1 0 = B 1 0) (h11 : A 1 1 = B 1 1) (h12 : A 1 2 = B 1 2)
    (h20 : A 2 0 = B 2 0) (h21 : A 2 1 = B 2 1) (h22 : A 2 2 = B 2 2) : A = B := by
  funext i j
  rcases i with ⟨iv, hiv⟩
  rcases j with ⟨jv, hjv⟩
  match iv, jv with
  | 0, 0 => exact h00
  | 0, 1 => exact h01
  | 0, 2 => exact h02
  | 1, 0 => exact h10
  | 1, 1 => exact h11
  | 1, 2 => exact h12
  | 2, 0 => exact h20
  | 2, 1 => exact h21
  | 2, 2 => exact h22
  | _ + 3, _ => omega
  | _, _ + 3 => omega

private theorem rat_sq_nonneg (x : Rat) : 0 ≤ x * x := by
  by_cases h : 0 ≤ x
  · exact Rat.mul_nonneg h h
  · have hn : 0 ≤ -x := by grind
    have hp := Rat.mul_nonneg hn hn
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

private theorem rat_le_div_iff {a b c : Rat} (hc : 0 < c) : a ≤ b / c ↔ a * c ≤ b := by
  constructor
  · intro h
    have hmul := Rat.mul_le_mul_of_nonneg_right h (Rat.le_of_lt hc)
    rwa [Rat.div_mul_cancel (Rat.ne_of_gt hc)] at hmul
  · intro h
    apply Rat.le_of_mul_le_mul_right (c := c) _ hc
    rwa [Rat.div_mul_cancel (Rat.ne_of_gt hc)]

private theorem rat_lt_nat (q : Rat) : ∃ N : Nat, q < (N : Rat) := by
  refine ⟨q.floor.toNat + 1, ?_⟩
  rw [← Rat.intCast_natCast, ← Rat.floor_lt_iff]
  omega

private theorem finSum_zero' {n : Nat} : finSum (fun _ : Fin n => (0 : Rat)) = 0 := by
  induction n with
  | zero => rfl
  | succ m ih =>
    simp only [finSum, ih]
    grind

private theorem finSum_add' {n : Nat} (f g : Fin n → Rat) :
    finSum (fun i => f i + g i) = finSum f + finSum g := by
  induction n with
  | zero => simp [finSum]; grind
  | succ m ih =>
    simp only [finSum]
    rw [ih (fun i => f i.succ) (fun i => g i.succ)]
    grind

private theorem finSum_sub' {n : Nat} (f g : Fin n → Rat) :
    finSum (fun i => f i - g i) = finSum f - finSum g := by
  induction n with
  | zero => simp [finSum]; grind
  | succ m ih =>
    simp only [finSum]
    rw [ih (fun i => f i.succ) (fun i => g i.succ)]
    grind

private theorem finSum_mul_left' {n : Nat} (c : Rat) (f : Fin n → Rat) :
    finSum (fun i => c * f i) = c * finSum f := by
  induction n with
  | zero => simp [finSum]
  | succ m ih =>
    simp only [finSum]
    rw [ih (fun i => f i.succ)]
    grind

private theorem finSum_mul_right' {n : Nat} (f : Fin n → Rat) (c : Rat) :
    finSum (fun i => f i * c) = finSum f * c := by
  induction n with
  | zero => simp [finSum]
  | succ m ih =>
    simp only [finSum]
    rw [ih (fun i => f i.succ)]
    grind

private theorem finSum_const' {n : Nat} (c : Rat) :
    finSum (fun _ : Fin n => c) = c * (n : Rat) := by
  induction n with
  | zero => simp [finSum]
  | succ m ih =>
    simp only [finSum, ih]
    grind

private theorem finSum_nonneg' {n : Nat} (f : Fin n → Rat) (hf : ∀ i, 0 ≤ f i) :
    0 ≤ finSum f := by
  induction n with
  | zero => exact Rat.le_refl
  | succ m ih =>
    exact Rat.add_nonneg (hf 0) (ih (fun i => f i.succ) (fun i => hf i.succ))

private theorem finSum_mono' {n : Nat} (f g : Fin n → Rat) (hfg : ∀ i, f i ≤ g i) :
    finSum f ≤ finSum g := by
  induction n with
  | zero => exact Rat.le_refl
  | succ m ih =>
    simp only [finSum]
    have h0 := hfg 0
    have htail := ih (fun i => f i.succ) (fun i => g i.succ) (fun i => hfg i.succ)
    grind

private theorem finSum_comm' {d k : Nat} (M : Fin d → Fin k → Rat) :
    finSum (fun j => finSum (fun a => M a j)) =
      finSum (fun a => finSum (fun j => M a j)) := by
  induction d with
  | zero =>
    simp only [finSum]
    exact finSum_zero'
  | succ m ih =>
    simp only [finSum]
    rw [finSum_add', ih (fun a j => M a.succ j)]

private theorem finSum_delta_left {n : Nat} (i : Fin n) (f : Fin n → Rat) :
    finSum (fun k : Fin n => (if i = k then (1 : Rat) else 0) * f k) = f i := by
  induction n with
  | zero => exact Fin.elim0 i
  | succ m ih =>
    cases i using Fin.cases with
    | zero =>
      simp only [finSum, ↓reduceIte]
      have htail : (fun k : Fin m =>
          (if (0 : Fin (m + 1)) = k.succ then (1 : Rat) else 0) * f k.succ) =
          (fun _ : Fin m => (0 : Rat)) := by
        funext k
        have hne : (0 : Fin (m + 1)) ≠ k.succ := (Fin.succ_ne_zero k).symm
        simp [hne]
      rw [htail, finSum_zero']
      grind
    | succ i' =>
      simp only [finSum]
      have hne0 : i'.succ ≠ (0 : Fin (m + 1)) := Fin.succ_ne_zero i'
      simp only [hne0, ↓reduceIte]
      have htail : (fun k : Fin m =>
          (if i'.succ = k.succ then (1 : Rat) else 0) * f k.succ) =
          (fun k : Fin m => (if i' = k then (1 : Rat) else 0) * f k.succ) := by
        funext k
        by_cases h : i' = k
        · subst h; simp
        · have hs : i'.succ ≠ k.succ := fun heq => h (Fin.succ_inj.mp heq)
          simp [h, hs]
      rw [htail, ih i' (fun k => f k.succ)]
      grind

private theorem finSum_delta_right {n : Nat} (j : Fin n) (f : Fin n → Rat) :
    finSum (fun k : Fin n => f k * (if k = j then (1 : Rat) else 0)) = f j := by
  have heq : (fun k : Fin n => f k * (if k = j then (1 : Rat) else 0)) =
      (fun k : Fin n => (if j = k then (1 : Rat) else 0) * f k) := by
    funext k
    by_cases h : k = j
    · subst h; simp
    · have hs : j ≠ k := fun heq => h heq.symm
      simp [h, hs]
  rw [heq]
  exact finSum_delta_left j f

private theorem rectMul_assoc {m p q n : Nat}
    (A : RectMat m p) (B : RectMat p q) (C : RectMat q n) :
    rectMul (rectMul A B) C = rectMul A (rectMul B C) := by
  funext i j
  unfold rectMul
  have h1 : finSum (fun r => finSum (fun s => A i s * B s r) * C r j) =
      finSum (fun r => finSum (fun s => (A i s * B s r) * C r j)) := by
    congr 1; funext r
    exact (finSum_mul_right' (fun s => A i s * B s r) (C r j)).symm
  have h2 : finSum (fun s => A i s * finSum (fun r => B s r * C r j)) =
      finSum (fun s => finSum (fun r => A i s * (B s r * C r j))) := by
    congr 1; funext s
    exact (finSum_mul_left' (A i s) (fun r => B s r * C r j)).symm
  rw [h1, h2, finSum_comm']
  congr 1; funext s; congr 1; funext r
  grind

private theorem rectMul_I_left {m n : Nat} (A : RectMat m n) :
    rectMul (matI m) A = A := by
  funext i j
  unfold rectMul matI
  exact finSum_delta_left i (fun r => A r j)

private theorem rectMul_I_right {m n : Nat} (A : RectMat m n) :
    rectMul A (matI n) = A := by
  funext i j
  unfold rectMul matI
  exact finSum_delta_right j (fun r => A i r)

private theorem rectMul_zero_left {m k n : Nat} (B : RectMat k n) :
    rectMul (matZero m k) B = matZero m n := by
  funext i j
  unfold rectMul matZero
  have h : (fun r : Fin k => (0 : Rat) * B r j) = (fun _ : Fin k => (0 : Rat)) := by
    funext r; grind
  rw [h, finSum_zero']

private theorem rectMul_zero_right {m k n : Nat} (A : RectMat m k) :
    rectMul A (matZero k n) = matZero m n := by
  funext i j
  unfold rectMul matZero
  have h : (fun r : Fin k => A i r * (0 : Rat)) = (fun _ : Fin k => (0 : Rat)) := by
    funext r; grind
  rw [h, finSum_zero']

private theorem rectMul_add_left {m k n : Nat} (A B : RectMat m k) (C : RectMat k n) :
    rectMul (rectAdd A B) C = rectAdd (rectMul A C) (rectMul B C) := by
  funext i j
  unfold rectMul rectAdd
  have h : (fun r : Fin k => (A i r + B i r) * C r j) =
      (fun r : Fin k => A i r * C r j + B i r * C r j) := by
    funext r; grind
  rw [h, finSum_add']

private theorem rectMul_add_right {m k n : Nat} (A : RectMat m k) (B C : RectMat k n) :
    rectMul A (rectAdd B C) = rectAdd (rectMul A B) (rectMul A C) := by
  funext i j
  unfold rectMul rectAdd
  have h : (fun r : Fin k => A i r * (B r j + C r j)) =
      (fun r : Fin k => A i r * B r j + A i r * C r j) := by
    funext r; grind
  rw [h, finSum_add']

private theorem rectMul_sub_left {m k n : Nat} (A B : RectMat m k) (C : RectMat k n) :
    rectMul (rectSub A B) C = rectSub (rectMul A C) (rectMul B C) := by
  funext i j
  unfold rectMul rectSub
  have h : (fun r : Fin k => (A i r - B i r) * C r j) =
      (fun r : Fin k => A i r * C r j - B i r * C r j) := by
    funext r; grind
  rw [h, finSum_sub']

private theorem rectMul_sub_right {m k n : Nat} (A : RectMat m k) (B C : RectMat k n) :
    rectMul A (rectSub B C) = rectSub (rectMul A B) (rectMul A C) := by
  funext i j
  unfold rectMul rectSub
  have h : (fun r : Fin k => A i r * (B r j - C r j)) =
      (fun r : Fin k => A i r * B r j - A i r * C r j) := by
    funext r; grind
  rw [h, finSum_sub']

private theorem rectTrans_mul {m k n : Nat} (A : RectMat m k) (B : RectMat k n) :
    rectTrans (rectMul A B) = rectMul (rectTrans B) (rectTrans A) := by
  funext i j
  unfold rectTrans rectMul
  congr 1; funext r; grind

private theorem rectTrans_sub {m n : Nat} (A B : RectMat m n) :
    rectTrans (rectSub A B) = rectSub (rectTrans A) (rectTrans B) := by
  funext i j; rfl

private theorem rectTrans_I {n : Nat} : rectTrans (matI n) = matI n := by
  funext i j
  unfold rectTrans matI
  by_cases h : i = j
  · subst h; simp
  · have hs : j ≠ i := fun heq => h heq.symm
    simp [h, hs]

private theorem matTr_add {n : Nat} (A B : Mat n) :
    matTr (rectAdd A B) = matTr A + matTr B := by
  unfold matTr rectAdd
  exact finSum_add' (fun i => A i i) (fun i => B i i)

private theorem matTr_sub {n : Nat} (A B : Mat n) :
    matTr (rectSub A B) = matTr A - matTr B := by
  unfold matTr rectSub
  exact finSum_sub' (fun i => A i i) (fun i => B i i)

private theorem matTr_mul_comm {m n : Nat} (A : RectMat m n) (B : RectMat n m) :
    matTr (rectMul A B) = matTr (rectMul B A) := by
  unfold matTr rectMul
  rw [finSum_comm']
  congr 1; funext j; congr 1; funext i; grind

private theorem rectFrobSq_eq_tr {m n : Nat} (A : RectMat m n) :
    rectFrobSq A = matTr (rectMul (rectTrans A) A) := by
  unfold rectFrobSq matTr rectMul rectTrans
  exact (finSum_comm' (fun i j => A i j * A i j)).symm

private theorem rectFrobSq_nonneg {m n : Nat} (A : RectMat m n) :
    0 ≤ rectFrobSq A := by
  unfold rectFrobSq
  exact finSum_nonneg' _ (fun i => finSum_nonneg' _ (fun j => rat_sq_nonneg (A i j)))

private theorem rectMul_matSum_right {n r : Nat} (A : Mat n) (F : Fin r → Mat n) :
    rectMul A (matSum F) = matSum (fun i => rectMul A (F i)) := by
  induction r with
  | zero =>
    simp only [matSum]
    exact rectMul_zero_right A
  | succ k ih =>
    simp only [matSum]
    rw [rectMul_add_right, ih (fun i => F i.succ)]

private theorem finSum_cauchy_schwarz_ones {n : Nat} (w : Fin n → Rat) :
    finSum w * finSum w ≤ (n : Rat) * finSum (fun i => w i * w i) := by
  cases n with
  | zero => simp [finSum]
  | succ m =>
    have hnpos : 0 < ((m + 1 : Nat) : Rat) := by grind
    have hnne : ((m + 1 : Nat) : Rat) ≠ 0 := Rat.ne_of_gt hnpos
    let mu := finSum w / ((m + 1 : Nat) : Rat)
    have hsq_nn : 0 ≤ finSum (fun i => (w i - mu) * (w i - mu)) :=
      finSum_nonneg' _ (fun i => rat_sq_nonneg (w i - mu))
    have hexp : finSum (fun i => (w i - mu) * (w i - mu)) =
        finSum (fun i => w i * w i) - 2 * mu * finSum w +
          mu * mu * ((m + 1 : Nat) : Rat) := by
      have hpt : (fun i => (w i - mu) * (w i - mu)) =
          (fun i => w i * w i - (2 * mu) * w i + mu * mu) := by
        funext i; grind
      rw [hpt, finSum_add', finSum_sub', finSum_mul_left', finSum_const']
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
-- 1. Escape Route 2: Closed-Cut SWAP Defect, Multi-Step Telescoping & Replica Gap
-- ============================================================================

private theorem closed_cut_swap_core {n : Nat} (P K : Mat n)
    (hPid : rectMul P P = P) (hPsym : rectTrans P = P) (hKsym : rectTrans K = K) :
    let Q := rectSub (matI n) P
    let PKP := rectMul P (rectMul K P)
    let PK2P := rectMul P (rectMul (rectMul K K) P)
    matTr PK2P - matTr (rectMul PKP PKP) = rectFrobSq (rectMul Q (rectMul K P)) ∧
    2 * (matTr PK2P - matTr (rectMul PKP PKP)) = rectFrobSq (matComm P K) ∧
    0 ≤ matTr PK2P - matTr (rectMul PKP PKP) := by
  let Q := rectSub (matI n) P
  let PKP := rectMul P (rectMul K P)
  let PK2P := rectMul P (rectMul (rectMul K K) P)
  have hQsym : rectTrans Q = Q := by
    show rectTrans (rectSub (matI n) P) = rectSub (matI n) P
    rw [rectTrans_sub, rectTrans_I, hPsym]
  have hQid : rectMul Q Q = Q := by
    show rectMul (rectSub (matI n) P) (rectSub (matI n) P) = rectSub (matI n) P
    rw [rectMul_sub_left, rectMul_sub_right, rectMul_sub_right,
        rectMul_I_left, rectMul_I_left, rectMul_I_right, hPid]
    funext i j; unfold rectSub; grind
  have hPQ : rectMul P Q = matZero n n := by
    show rectMul P (rectSub (matI n) P) = matZero n n
    rw [rectMul_sub_right, rectMul_I_right, hPid]
    funext i j; unfold rectSub matZero; grind
  have hQP : rectMul Q P = matZero n n := by
    show rectMul (rectSub (matI n) P) P = matZero n n
    rw [rectMul_sub_left, rectMul_I_left, hPid]
    funext i j; unfold rectSub matZero; grind
  have hdiff_mat :
      rectSub PK2P (rectMul PKP PKP) = rectMul P (rectMul K (rectMul Q (rectMul K P))) := by
    have h1 : rectMul PKP PKP = rectMul P (rectMul K (rectMul P (rectMul K P))) := by
      show rectMul (rectMul P (rectMul K P)) (rectMul P (rectMul K P)) = _
      rw [rectMul_assoc, rectMul_assoc, ← rectMul_assoc P P (rectMul K P), hPid]
    have h2 : rectMul P (rectMul K (rectMul Q (rectMul K P))) =
        rectSub PK2P (rectMul P (rectMul K (rectMul P (rectMul K P)))) := by
      show rectMul P (rectMul K (rectMul (rectSub (matI n) P) (rectMul K P))) = _
      rw [rectMul_sub_left, rectMul_I_left, rectMul_sub_right, rectMul_sub_right]
      congr 1
      show rectMul P (rectMul K (rectMul K P)) = rectMul P (rectMul (rectMul K K) P)
      rw [rectMul_assoc K K P]
    rw [h1, h2]
  have hQKP_sq :
      rectMul (rectTrans (rectMul Q (rectMul K P))) (rectMul Q (rectMul K P)) =
        rectMul P (rectMul K (rectMul Q (rectMul K P))) := by
    rw [rectTrans_mul, rectTrans_mul, hPsym, hKsym, hQsym,
        rectMul_assoc, rectMul_assoc, ← rectMul_assoc Q Q (rectMul K P), hQid]
  have hpart1 : matTr PK2P - matTr (rectMul PKP PKP) = rectFrobSq (rectMul Q (rectMul K P)) := by
    rw [← matTr_sub, hdiff_mat, rectFrobSq_eq_tr, hQKP_sq]
  have hcomm_split :
      matComm P K = rectSub (rectMul P (rectMul K Q)) (rectMul Q (rectMul K P)) := by
    unfold matComm
    have hPK : rectMul P K = rectAdd (rectMul P (rectMul K P)) (rectMul P (rectMul K Q)) := by
      have hPQ_id : rectAdd P Q = matI n := by
        funext i j; unfold Q rectAdd rectSub; grind
      calc
        rectMul P K = rectMul P (rectMul K (matI n)) := by rw [rectMul_I_right]
        _ = rectMul P (rectMul K (rectAdd P Q)) := by rw [hPQ_id]
        _ = rectAdd (rectMul P (rectMul K P)) (rectMul P (rectMul K Q)) := by
              rw [rectMul_add_right, rectMul_add_right]
    have hKP : rectMul K P = rectAdd (rectMul P (rectMul K P)) (rectMul Q (rectMul K P)) := by
      have hPQ_id : rectAdd P Q = matI n := by
        funext i j; unfold Q rectAdd rectSub; grind
      calc
        rectMul K P = rectMul (matI n) (rectMul K P) := by rw [rectMul_I_left]
        _ = rectMul (rectAdd P Q) (rectMul K P) := by rw [hPQ_id]
        _ = rectAdd (rectMul P (rectMul K P)) (rectMul Q (rectMul K P)) := by
              rw [rectMul_add_left]
    have hsub_eq : rectSub (rectMul P K) (rectMul K P) =
        rectSub (rectAdd (rectMul P (rectMul K P)) (rectMul P (rectMul K Q)))
                (rectAdd (rectMul P (rectMul K P)) (rectMul Q (rectMul K P))) := by
      rw [← hPK, ← hKP]
    rw [hsub_eq]
    funext i j; unfold rectSub rectAdd; grind
  have hcomm_trans :
      rectTrans (matComm P K) = rectSub (rectMul Q (rectMul K P)) (rectMul P (rectMul K Q)) := by
    rw [hcomm_split, rectTrans_sub, rectTrans_mul, rectTrans_mul,
        rectTrans_mul, rectTrans_mul, hPsym, hKsym, hQsym,
        rectMul_assoc, rectMul_assoc]
  have hcomm_sq :
      rectMul (rectTrans (matComm P K)) (matComm P K) =
        rectAdd (rectMul Q (rectMul K (rectMul P (rectMul K Q))))
                (rectMul P (rectMul K (rectMul Q (rectMul K P)))) := by
    have hmul_sub : ∀ (A B : Mat n),
        rectMul (rectSub A B) (rectSub B A) =
          rectSub (rectSub (rectMul A B) (rectMul A A)) (rectSub (rectMul B B) (rectMul B A)) := by
      intro A B
      rw [rectMul_sub_left, rectMul_sub_right, rectMul_sub_right]
    rw [hcomm_trans, hcomm_split, hmul_sub]
    have ht1 : rectMul (rectMul Q (rectMul K P)) (rectMul P (rectMul K Q)) =
        rectMul Q (rectMul K (rectMul P (rectMul K Q))) := by
      rw [rectMul_assoc, rectMul_assoc, ← rectMul_assoc P P (rectMul K Q), hPid]
    have ht2 : rectMul (rectMul Q (rectMul K P)) (rectMul Q (rectMul K P)) = matZero n n := by
      rw [rectMul_assoc, rectMul_assoc, ← rectMul_assoc P Q (rectMul K P), hPQ,
          rectMul_zero_left, rectMul_zero_right, rectMul_zero_right]
    have ht3 : rectMul (rectMul P (rectMul K Q)) (rectMul P (rectMul K Q)) = matZero n n := by
      rw [rectMul_assoc, rectMul_assoc, ← rectMul_assoc Q P (rectMul K Q), hQP,
          rectMul_zero_left, rectMul_zero_right, rectMul_zero_right]
    have ht4 : rectMul (rectMul P (rectMul K Q)) (rectMul Q (rectMul K P)) =
        rectMul P (rectMul K (rectMul Q (rectMul K P))) := by
      rw [rectMul_assoc, rectMul_assoc, ← rectMul_assoc Q Q (rectMul K P), hQid]
    rw [ht1, ht2, ht3, ht4]
    funext i j; unfold rectSub rectAdd matZero; grind
  have htr_sym_pair :
      matTr (rectMul Q (rectMul K (rectMul P (rectMul K Q)))) =
        matTr (rectMul P (rectMul K (rectMul Q (rectMul K P)))) := by
    calc
      matTr (rectMul Q (rectMul K (rectMul P (rectMul K Q))))
          = matTr (rectMul (rectMul K (rectMul P (rectMul K Q))) Q) := matTr_mul_comm _ _
      _ = matTr (rectMul K (rectMul P (rectMul K (rectMul Q Q)))) := by
            rw [rectMul_assoc, rectMul_assoc, rectMul_assoc]
      _ = matTr (rectMul K (rectMul P (rectMul K Q))) := by rw [hQid]
      _ = matTr (rectMul (rectMul K P) (rectMul K Q)) := by rw [rectMul_assoc]
      _ = matTr (rectMul (rectMul K Q) (rectMul K P)) := matTr_mul_comm _ _
      _ = matTr (rectMul (rectMul K (rectMul Q K)) P) := by
            rw [rectMul_assoc K Q (rectMul K P), ← rectMul_assoc Q K P,
                ← rectMul_assoc K (rectMul Q K) P]
      _ = matTr (rectMul P (rectMul K (rectMul Q K))) := matTr_mul_comm _ _
      _ = matTr (rectMul (rectMul P P) (rectMul K (rectMul Q K))) := by rw [hPid]
      _ = matTr (rectMul P (rectMul P (rectMul K (rectMul Q K)))) := by rw [rectMul_assoc]
      _ = matTr (rectMul (rectMul P (rectMul K (rectMul Q K))) P) := matTr_mul_comm _ _
      _ = matTr (rectMul P (rectMul K (rectMul Q (rectMul K P)))) := by
            rw [rectMul_assoc P (rectMul K (rectMul Q K)) P,
                rectMul_assoc K (rectMul Q K) P, rectMul_assoc Q K P]
  have hpart2 : 2 * (matTr PK2P - matTr (rectMul PKP PKP)) = rectFrobSq (matComm P K) := by
    rw [rectFrobSq_eq_tr, hcomm_sq, matTr_add, htr_sym_pair, hpart1, rectFrobSq_eq_tr, hQKP_sq]
    grind
  have hpart3 : 0 ≤ matTr PK2P - matTr (rectMul PKP PKP) := by
    rw [hpart1]
    exact rectFrobSq_nonneg _
  exact ⟨hpart1, hpart2, hpart3⟩

/-- T1: General `Fin n` closed-cut two-copy SWAP / Hilbert-Schmidt / commutator
trace defect identity, plus explicit `3 x 3` symmetric witness instantiation.
For ANY dimension `n : Nat`, ANY symmetric matrix `K` (`rectTrans K = K`), and
ANY orthogonal projection `P` (`rectMul P P = P`, `rectTrans P = P`), letting
`Q = I - P`:
  1. `Tr(P K^2 P) - Tr((P K P)^2) = ||Q K P||_HS^2`;
  2. `2 * (Tr(P K^2 P) - Tr((P K P)^2)) = ||[P, K]||_HS^2`;
  3. `0 <= Tr(P K^2 P) - Tr((P K P)^2)`.
Instantiated on `3 x 3` symmetric `K = symK3 k00 k01 k02 k11 k12 k22` and
`P = proj3Top2 = diag(1, 1, 0)`, the exact defect equals `k02^2 + k12^2`. -/
theorem closed_cut_swap_trace_defect_general {n : Nat} (P K : Mat n)
    (hPid : rectMul P P = P) (hPsym : rectTrans P = P) (hKsym : rectTrans K = K) :
    let Q := rectSub (matI n) P
    let PKP := rectMul P (rectMul K P)
    let PK2P := rectMul P (rectMul (rectMul K K) P)
    (matTr PK2P - matTr (rectMul PKP PKP) = rectFrobSq (rectMul Q (rectMul K P)) ∧
      2 * (matTr PK2P - matTr (rectMul PKP PKP)) = rectFrobSq (matComm P K) ∧
      0 ≤ matTr PK2P - matTr (rectMul PKP PKP)) ∧
    (∀ k00 k01 k02 k11 k12 k22 : Rat,
      let K3 := symK3 k00 k01 k02 k11 k12 k22
      let P3 := proj3Top2
      let Q3 := rectSub (matI 3) P3
      let PKP3 := rectMul P3 (rectMul K3 P3)
      let PK2P3 := rectMul P3 (rectMul (rectMul K3 K3) P3)
      matTr PK2P3 - matTr (rectMul PKP3 PKP3) = k02 * k02 + k12 * k12 ∧
      rectFrobSq (rectMul Q3 (rectMul K3 P3)) = k02 * k02 + k12 * k12 ∧
      rectFrobSq (matComm P3 K3) = 2 * (k02 * k02 + k12 * k12)) := by
  refine ⟨closed_cut_swap_core P K hPid hPsym hKsym, ?_⟩
  intro k00 k01 k02 k11 k12 k22
  have hP3id : rectMul proj3Top2 proj3Top2 = proj3Top2 := by
    apply mat3_ext <;> (unfold rectMul proj3Top2 mat3Of; simp only [finSum_3]; grind)
  have hP3sym : rectTrans proj3Top2 = proj3Top2 := by
    apply mat3_ext <;> (unfold rectTrans proj3Top2 mat3Of; rfl)
  have hK3sym : rectTrans (symK3 k00 k01 k02 k11 k12 k22) = symK3 k00 k01 k02 k11 k12 k22 := by
    apply mat3_ext <;> (unfold rectTrans symK3 mat3Of; rfl)
  have hcore := closed_cut_swap_core proj3Top2 (symK3 k00 k01 k02 k11 k12 k22) hP3id hP3sym hK3sym
  have hQ3_eq : rectSub (matI 3) proj3Top2 = mat3Of 0 0 0 0 0 0 0 0 1 := by
    apply mat3_ext <;> (unfold rectSub matI proj3Top2 mat3Of; simp; grind)
  have hK3P3_eq : rectMul (symK3 k00 k01 k02 k11 k12 k22) proj3Top2 =
      mat3Of k00 k01 0 k01 k11 0 k02 k12 0 := by
    apply mat3_ext <;> (unfold rectMul symK3 proj3Top2 mat3Of; simp only [finSum_3]; grind)
  have hQKP3_eq : rectMul (rectSub (matI 3) proj3Top2)
      (rectMul (symK3 k00 k01 k02 k11 k12 k22) proj3Top2) =
      mat3Of 0 0 0 0 0 0 k02 k12 0 := by
    rw [hQ3_eq, hK3P3_eq]
    apply mat3_ext <;> (unfold rectMul mat3Of; simp only [finSum_3]; grind)
  have hFrob3 : rectFrobSq (rectMul (rectSub (matI 3) proj3Top2)
      (rectMul (symK3 k00 k01 k02 k11 k12 k22) proj3Top2)) = k02 * k02 + k12 * k12 := by
    rw [hQKP3_eq]
    unfold rectFrobSq mat3Of
    simp only [finSum_3]
    grind
  refine ⟨by rw [hcore.1, hFrob3], hFrob3, ?_⟩
  rw [← hcore.2.1, hcore.1, hFrob3]

/-- T2: Exact general `Fin n` multi-step matrix telescoping identity for EVERY
step count `m = k + 1 >= 1`, ANY idempotent `P` (`P^2 = P`), and ANY matrix `K`:
  `P K^(k+1) P - (P K P)^(k+1) = sum_{j=0}^{k-1} (P K P)^j P K (I - P) K^(k - j) P`. -/
theorem cycle_m_step_matrix_telescoping {n : Nat} (P K : Mat n) (hPid : rectMul P P = P) :
    ∀ k : Nat,
      rectSub (rectMul P (rectMul (matPow K (k + 1)) P))
              (matPow (rectMul P (rectMul K P)) (k + 1)) =
        matSum (fun j : Fin k =>
          rectMul (matPow (rectMul P (rectMul K P)) j.val)
            (rectMul P (rectMul K (rectMul (rectSub (matI n) P)
              (rectMul (matPow K (k - j.val)) P))))) := by
  intro k
  induction k with
  | zero =>
    simp only [matPow, matSum]
    rw [rectMul_I_right, rectMul_I_right]
    funext i j; unfold rectSub matZero; grind
  | succ m ih =>
    let B := rectMul P (rectMul K P)
    let Q := rectSub (matI n) P
    have hsplit_lhs :
        rectSub (rectMul P (rectMul (matPow K (m + 2)) P)) (matPow B (m + 2)) =
          rectAdd
            (rectMul P (rectMul K (rectMul Q (rectMul (matPow K (m + 1)) P))))
            (rectMul B (rectSub (rectMul P (rectMul (matPow K (m + 1)) P))
                                (matPow B (m + 1)))) := by
      have hPQ_id : rectAdd P Q = matI n := by
        funext i j; unfold Q rectAdd rectSub; grind
      have hK_step : rectMul P (rectMul (matPow K (m + 2)) P) =
          rectAdd
            (rectMul B (rectMul P (rectMul (matPow K (m + 1)) P)))
            (rectMul P (rectMul K (rectMul Q (rectMul (matPow K (m + 1)) P)))) := by
        have hpow : matPow K (m + 2) = rectMul K (matPow K (m + 1)) := rfl
        rw [hpow]
        calc
          rectMul P (rectMul (rectMul K (matPow K (m + 1))) P)
              = rectMul P (rectMul K (rectMul (matI n) (rectMul (matPow K (m + 1)) P))) := by
                  rw [rectMul_I_left, rectMul_assoc K (matPow K (m + 1)) P]
          _ = rectMul P (rectMul K (rectMul (rectAdd P Q) (rectMul (matPow K (m + 1)) P))) := by
                  rw [hPQ_id]
          _ = rectAdd
                (rectMul P (rectMul K (rectMul P (rectMul (matPow K (m + 1)) P))))
                (rectMul P (rectMul K (rectMul Q (rectMul (matPow K (m + 1)) P)))) := by
                  rw [rectMul_add_left, rectMul_add_right, rectMul_add_right]
          _ = rectAdd
                (rectMul B (rectMul P (rectMul (matPow K (m + 1)) P)))
                (rectMul P (rectMul K (rectMul Q (rectMul (matPow K (m + 1)) P)))) := by
                  congr 1
                  show rectMul P (rectMul K (rectMul P (rectMul (matPow K (m + 1)) P))) =
                    rectMul (rectMul P (rectMul K P)) (rectMul P (rectMul (matPow K (m + 1)) P))
                  rw [rectMul_assoc, rectMul_assoc, ← rectMul_assoc P P (rectMul (matPow K (m + 1)) P), hPid]
      have hB_step : matPow B (m + 2) = rectMul B (matPow B (m + 1)) := rfl
      rw [hK_step, hB_step, rectMul_sub_right]
      funext i j; unfold rectSub rectAdd; grind
    rw [hsplit_lhs, ih, rectMul_matSum_right]
    simp only [matSum]
    congr 1
    · simp only [Fin.val_zero, Nat.sub_zero, matPow]
      rw [rectMul_I_left]
    · congr 1
      funext i
      have hsub_eq : m + 1 - i.succ.val = m - i.val := by
        simp only [Fin.val_succ]
        omega
      rw [hsub_eq]
      show rectMul B (rectMul (matPow B i.val) _) =
        rectMul (matPow B i.succ.val) _
      rw [← rectMul_assoc]
      rfl

/-- T3: Exact rational induction for the multi-step cycle telescoping coefficient
`triSum m = sum_{j=1}^{m-1} j = m * (m - 1) / 2`, the `m`-step cycle defect
ceiling `(m * (m - 1) / 2) * D_swap`, and exact evaluations `1` (`m = 2`),
`3` (`m = 3`), and `6` (`m = 4`). -/
theorem cycle_m_step_telescoping_bound (m : Nat) (D_swap : Rat)
    (stepDefect : Fin m → Rat)
    (hstep : ∀ j : Fin m, stepDefect j ≤ (j.val : Rat) * D_swap) :
    (triSum m = (m : Rat) * ((m : Rat) - 1) / 2) ∧
    (finSum stepDefect ≤ ((m : Rat) * ((m : Rat) - 1) / 2) * D_swap) ∧
    (triSum 2 = 1 ∧ triSum 3 = 3 ∧ triSum 4 = 6) := by
  have htri : ∀ k : Nat, triSum k = (k : Rat) * ((k : Rat) - 1) / 2 := by
    intro k
    induction k with
    | zero =>
      simp only [triSum]
      grind
    | succ r ih =>
      simp only [triSum, ih]
      rw [Rat.div_def, Rat.div_def]
      grind
  have hfinSum_val : ∀ k : Nat, finSum (fun j : Fin k => (j.val : Rat)) = triSum k := by
    intro k
    induction k with
    | zero => rfl
    | succ r ih =>
      simp only [finSum, Fin.val_zero, triSum]
      have hsucc : finSum (fun j : Fin r => ((j.succ).val : Rat)) =
          finSum (fun j : Fin r => (j.val : Rat) + 1) := by
        congr 1; funext j
        simp only [Fin.val_succ]
        grind
      rw [hsucc, finSum_add', ih, finSum_const']
      grind
  have hsum_le : finSum stepDefect ≤ ((m : Rat) * ((m : Rat) - 1) / 2) * D_swap := by
    have h1 := finSum_mono' stepDefect (fun j : Fin m => (j.val : Rat) * D_swap) hstep
    rw [finSum_mul_right', hfinSum_val, htri] at h1
    exact h1
  refine ⟨htri m, hsum_le, ?_⟩
  refine ⟨?_, ?_, ?_⟩ <;> (simp only [triSum]; grind)

/-- T4: Exact two-sided bounds and normalized SWAP/commutator gap for the cut-compressed
and pre-cut second-Renyi replica ratios under `0 < c <= w_i <= 1` (`c I <= W <= I`):
  `1 / r <= R_P(2) <= R_tilde_P(2) <= 1 / Tr(P W P) <= 1 / (c * r)`,
with exact gap `R_tilde_P(2) - R_P(2) = (Tr(P W^2 P) - Tr((P W P)^2)) / (Tr(P W P))^2 >= 0`. -/
theorem replica_ratio_exact_gap_nonneg {r : Nat}
    (hr : 0 < r) (c trPW2P : Rat) (hc : 0 < c)
    (w : Fin r → Rat) (hw : ∀ i : Fin r, c ≤ w i ∧ w i ≤ 1)
    (hswap_nn : finSum (fun i => w i * w i) ≤ trPW2P)
    (hcontr : trPW2P ≤ finSum w) :
    let trPWP := finSum w
    let trPKP2 := finSum (fun i => w i * w i)
    let R_P := replicaRatio w
    let R_tilde := trPW2P / (trPWP * trPWP)
    1 / (r : Rat) ≤ R_P ∧
    R_P ≤ R_tilde ∧
    R_tilde ≤ 1 / trPWP ∧
    1 / trPWP ≤ 1 / (c * (r : Rat)) ∧
    R_tilde - R_P = (trPW2P - trPKP2) / (trPWP * trPWP) ∧
    0 ≤ R_tilde - R_P := by
  have hrpos : 0 < (r : Rat) := Rat.natCast_lt_natCast.mpr hr
  have hcrpos : 0 < c * (r : Rat) := Rat.mul_pos hc hrpos
  have hsum_lo : c * (r : Rat) ≤ finSum w := by
    have h := finSum_mono' (fun _ : Fin r => c) w (fun i => (hw i).1)
    rwa [finSum_const'] at h
  have hDpos : 0 < finSum w := by grind
  have hD2pos : 0 < finSum w * finSum w := Rat.mul_pos hDpos hDpos
  have hD2ne : finSum w * finSum w ≠ 0 := Rat.ne_of_gt hD2pos
  have h1 : 1 / (r : Rat) ≤ replicaRatio w := by
    unfold replicaRatio
    rw [rat_le_div_iff hD2pos]
    have hcs : finSum w * finSum w ≤ finSum (fun i => w i * w i) * (r : Rat) := by
      have h := finSum_cauchy_schwarz_ones w
      rwa [Rat.mul_comm (r : Rat)] at h
    have hdiv := (rat_div_le_iff hrpos).mpr hcs
    have hcomm : 1 / (r : Rat) * (finSum w * finSum w) =
        (finSum w * finSum w) / (r : Rat) := by
      rw [Rat.div_def, Rat.div_def]; grind
    rwa [hcomm]
  have h2 : replicaRatio w ≤ trPW2P / (finSum w * finSum w) := by
    unfold replicaRatio
    apply Rat.le_of_mul_le_mul_right (c := finSum w * finSum w) _ hD2pos
    rw [Rat.div_mul_cancel hD2ne, Rat.div_mul_cancel hD2ne]
    exact hswap_nn
  have h3 : trPW2P / (finSum w * finSum w) ≤ 1 / finSum w := by
    rw [rat_div_le_iff hD2pos]
    have hcancel : (1 / finSum w) * (finSum w * finSum w) = finSum w := by
      calc
        (1 / finSum w) * (finSum w * finSum w)
            = ((1 / finSum w) * finSum w) * finSum w := by grind
        _ = finSum w := by rw [Rat.div_mul_cancel (Rat.ne_of_gt hDpos)]; grind
    rwa [hcancel]
  have h4 : 1 / finSum w ≤ 1 / (c * (r : Rat)) := by
    rw [rat_div_le_iff hDpos]
    have hmul := Rat.mul_le_mul_of_nonneg_right hsum_lo
      (Rat.le_of_lt (rat_div_pos (by grind : (0 : Rat) < 1) hcrpos))
    have hcancel : (c * (r : Rat)) * (1 / (c * (r : Rat))) = 1 := by
      rw [Rat.mul_comm, Rat.div_mul_cancel (Rat.ne_of_gt hcrpos)]
    grind
  have h5 : trPW2P / (finSum w * finSum w) - replicaRatio w =
      (trPW2P - finSum (fun i => w i * w i)) / (finSum w * finSum w) := by
    unfold replicaRatio
    rw [Rat.div_def, Rat.div_def, Rat.div_def]
    grind
  have h6 : 0 ≤ trPW2P / (finSum w * finSum w) - replicaRatio w := by
    rw [h5]
    exact rat_div_nonneg (by grind) (Rat.le_of_lt hD2pos)
  exact ⟨h1, h2, h3, h4, h5, h6⟩

/-- T5: Hilbert-Schmidt non-Cauchy closed-cut separation under `W >= c I`.
  (1) For nested orthogonal projections `P1 <= P2` (`P1^2 = P1`, `P2^2 = P2`,
      `P1 P2 = P1`, `P2 P1 = P1`, symmetric), the difference `Q12 = P2 - P1` is an
      orthogonal projection (`Q12^2 = Q12`, `Q12^T = Q12`) orthogonal to `P1` (`P1 Q12 = 0`).
  (2) Whenever `r1 <= r2` and the `r2 - r1` eigenvalues of `(P2 - P1) W (P2 - P1)` on
      `ran(P2 - P1)` obey `w i >= c > 0`, `||Phi_{P2} - Phi_{P1}||^2 = finSum w >= c * (r2 - r1)`.
  (3) For any Cauchy tolerance `eps > 0` and any base rank `r1 : Nat`, there exists
      `r2 > r1` with `eps < c * (r2 - r1)`, showing fixed-vector open-cut convergence
      cannot make `Phi_P` Cauchy on an infinite-dimensional Hilbert space. -/
theorem hs_non_cauchy_closed_cut_separation {n : Nat}
    (P1 P2 : Mat n)
    (hP1id : rectMul P1 P1 = P1) (hP2id : rectMul P2 P2 = P2)
    (hP1sym : rectTrans P1 = P1) (hP2sym : rectTrans P2 = P2)
    (h12 : rectMul P1 P2 = P1) (h21 : rectMul P2 P1 = P1)
    (c : Rat) (hc : 0 < c) :
    let Q12 := rectSub P2 P1
    (rectMul Q12 Q12 = Q12 ∧ rectTrans Q12 = Q12 ∧ rectMul P1 Q12 = matZero n n) ∧
    (∀ (r1 r2 : Nat) (_hle : r1 ≤ r2) (w : Fin (r2 - r1) → Rat),
      (∀ i : Fin (r2 - r1), c ≤ w i) →
      c * ((r2 - r1 : Nat) : Rat) ≤ finSum w) ∧
    (∀ (eps : Rat), 0 < eps → ∀ r1 : Nat,
      ∃ r2 : Nat, r1 < r2 ∧ eps < c * ((r2 - r1 : Nat) : Rat)) := by
  refine ⟨⟨?_, ?_, ?_⟩, ?_, ?_⟩
  · show rectMul (rectSub P2 P1) (rectSub P2 P1) = rectSub P2 P1
    rw [rectMul_sub_left, rectMul_sub_right, rectMul_sub_right, hP2id, h21, h12, hP1id]
    funext i j; unfold rectSub; grind
  · show rectTrans (rectSub P2 P1) = rectSub P2 P1
    rw [rectTrans_sub, hP2sym, hP1sym]
  · show rectMul P1 (rectSub P2 P1) = matZero n n
    rw [rectMul_sub_right, h12, hP1id]
    funext i j; unfold rectSub matZero; grind
  · intro r1 r2 _hle w hw
    have h := finSum_mono' (fun _ : Fin (r2 - r1) => c) w hw
    rwa [finSum_const'] at h
  · intro eps _heps r1
    obtain ⟨k0, hk0⟩ := rat_lt_nat (eps / c)
    refine ⟨r1 + (k0 + 1), by omega, ?_⟩
    have hsub : r1 + (k0 + 1) - r1 = k0 + 1 := by omega
    rw [hsub]
    have hgt : eps / c < ((k0 + 1 : Nat) : Rat) := by grind
    have hmul := Rat.mul_lt_mul_of_pos_left hgt hc
    rw [Rat.mul_comm c (eps / c), Rat.div_mul_cancel (Rat.ne_of_gt hc)] at hmul
    exact hmul

-- ============================================================================
-- 2. Escape Route 3: General POVM Kadison-Schwarz, Anticommutator & 3->2 Witness
-- ============================================================================

/-- T6: General finite-dimensional POVM Kadison-Schwarz positivity.
For ANY dimensions `m, n : Nat`, ANY isometry `V : RectMat m n` (`V^T V = I_n`),
and ANY symmetric `M : Mat m`, setting `P = V V^T`, `Q = I_m - P`, `T_f = V^T M V`,
`T_{f^2} = V^T M^2 V`, and `D_2 = T_{f^2} - T_f^2`:
  1. `P^2 = P`, `Q^2 = Q`, and `D_2 = V^T M Q M V = (Q M V)^T (Q M V)`;
  2. For EVERY vector `x : Fin n -> Rat`,
     `<x, D_2 x> = ||Q M V x||^2 >= 0`. -/
theorem povm_kadison_schwarz_general {m n : Nat}
    (V : RectMat m n) (M : Mat m)
    (hiso : rectMul (rectTrans V) V = matI n)
    (hMsym : rectTrans M = M) :
    let P := rectMul V (rectTrans V)
    let Q := rectSub (matI m) P
    let Tf := rectMul (rectTrans V) (rectMul M V)
    let Tf2 := rectMul (rectTrans V) (rectMul (rectMul M M) V)
    let D2 := rectSub Tf2 (rectMul Tf Tf)
    rectMul P P = P ∧
    rectMul Q Q = Q ∧
    D2 = rectMul (rectTrans V) (rectMul M (rectMul Q (rectMul M V))) ∧
    (∀ x : Fin n → Rat,
      quadForm D2 x = vecDot (matVec (rectMul Q (rectMul M V)) x)
                             (matVec (rectMul Q (rectMul M V)) x) ∧
      0 ≤ quadForm D2 x) := by
  let P := rectMul V (rectTrans V)
  let Q := rectSub (matI m) P
  let Tf := rectMul (rectTrans V) (rectMul M V)
  let Tf2 := rectMul (rectTrans V) (rectMul (rectMul M M) V)
  let D2 := rectSub Tf2 (rectMul Tf Tf)
  have hPid : rectMul P P = P := by
    show rectMul (rectMul V (rectTrans V)) (rectMul V (rectTrans V)) = rectMul V (rectTrans V)
    rw [rectMul_assoc, ← rectMul_assoc (rectTrans V) V (rectTrans V), hiso, rectMul_I_left]
  have hPsym : rectTrans P = P := by
    show rectTrans (rectMul V (rectTrans V)) = rectMul V (rectTrans V)
    rw [rectTrans_mul]
    funext i j; rfl
  have hQsym : rectTrans Q = Q := by
    show rectTrans (rectSub (matI m) P) = rectSub (matI m) P
    rw [rectTrans_sub, rectTrans_I, hPsym]
  have hQid : rectMul Q Q = Q := by
    show rectMul (rectSub (matI m) P) (rectSub (matI m) P) = rectSub (matI m) P
    rw [rectMul_sub_left, rectMul_sub_right, rectMul_sub_right,
        rectMul_I_left, rectMul_I_left, rectMul_I_right, hPid]
    funext i j; unfold rectSub; grind
  have hD2_eq : D2 = rectMul (rectTrans V) (rectMul M (rectMul Q (rectMul M V))) := by
    show rectSub Tf2 (rectMul Tf Tf) =
      rectMul (rectTrans V) (rectMul M (rectMul (rectSub (matI m) P) (rectMul M V)))
    rw [rectMul_sub_left, rectMul_I_left, rectMul_sub_right, rectMul_sub_right]
    congr 1
    · show rectMul (rectTrans V) (rectMul (rectMul M M) V) =
        rectMul (rectTrans V) (rectMul M (rectMul M V))
      rw [rectMul_assoc M M V]
    · show rectMul (rectMul (rectTrans V) (rectMul M V)) (rectMul (rectTrans V) (rectMul M V)) =
        rectMul (rectTrans V) (rectMul M (rectMul (rectMul V (rectTrans V)) (rectMul M V)))
      rw [rectMul_assoc, rectMul_assoc, rectMul_assoc V (rectTrans V) (rectMul M V)]
  have hD2_gram :
      D2 = rectMul (rectTrans (rectMul Q (rectMul M V))) (rectMul Q (rectMul M V)) := by
    rw [hD2_eq, rectTrans_mul, rectTrans_mul, hMsym, hQsym,
        rectMul_assoc, rectMul_assoc, ← rectMul_assoc Q Q (rectMul M V), hQid]
  refine ⟨hPid, hQid, hD2_eq, ?_⟩
  intro x
  let A := rectMul Q (rectMul M V)
  have hgram_gen : ∀ (B : RectMat m n),
      quadForm (rectMul (rectTrans B) B) x = vecDot (matVec B x) (matVec B x) := by
    intro B
    unfold quadForm vecDot matVec rectMul rectTrans
    have h1 : finSum (fun i => x i * finSum (fun j => finSum (fun r => B r i * B r j) * x j)) =
        finSum (fun i => finSum (fun j => finSum (fun r => x i * (B r i * B r j * x j)))) := by
      congr 1; funext i
      rw [← finSum_mul_left']
      congr 1; funext j
      rw [← finSum_mul_right', ← finSum_mul_left']
    have h2 : finSum (fun r => finSum (fun i => B r i * x i) * finSum (fun j => B r j * x j)) =
        finSum (fun r => finSum (fun i => finSum (fun j => (B r i * x i) * (B r j * x j)))) := by
      congr 1; funext r
      rw [← finSum_mul_right']
      congr 1; funext i
      rw [← finSum_mul_left']
    rw [h1, h2]
    calc
      finSum (fun i => finSum (fun j => finSum (fun r => x i * (B r i * B r j * x j))))
          = finSum (fun i => finSum (fun r => finSum (fun j => x i * (B r i * B r j * x j)))) := by
              congr 1; funext i
              exact finSum_comm' (fun r j => x i * (B r i * B r j * x j))
      _ = finSum (fun r => finSum (fun i => finSum (fun j => x i * (B r i * B r j * x j)))) :=
            finSum_comm' (fun r i => finSum (fun j => x i * (B r i * B r j * x j)))
      _ = finSum (fun r => finSum (fun i => finSum (fun j => (B r i * x i) * (B r j * x j)))) := by
            congr 1; funext r; congr 1; funext i; congr 1; funext j; grind
  have hq : quadForm D2 x = vecDot (matVec A x) (matVec A x) := by
    rw [hD2_gram]
    exact hgram_gen A
  refine ⟨hq, ?_⟩
  rw [hq]
  unfold vecDot
  exact finSum_nonneg' _ (fun i => rat_sq_nonneg (matVec A x i))

/-- T7: Exact general `m -> n` POVM degree-3 and degree-4 anticommutator identities.
For ANY `V : RectMat m n` and `M : Mat m`, setting `P = V V^T`, `Q = I_m - P`,
`T_f = V^T M V`, `T_{f^2} = V^T M^2 V`, `T_{f^3} = V^T M^3 V`, `T_{f^4} = V^T M^4 V`,
and `D_2 = T_{f^2} - T_f^2`:
  1. `T_{f^4} - T_f^4 = V^T M^2 Q M^2 V + {T_f^2, D_2} + D_2^2`;
  2. `T_{f^3} - T_f^3 = V^T M Q M^2 V + T_f D_2`.
Whenever `[T_f^2, D_2] != 0`, the anticommutator `{T_f^2, D_2}` can take negative
expectation values, enabling strict operator-convexity reversals at every `p >= 3`. -/
theorem povm_p4_anticommutator_identity {m n : Nat}
    (V : RectMat m n) (M : Mat m) :
    let P := rectMul V (rectTrans V)
    let Q := rectSub (matI m) P
    let M2 := rectMul M M
    let M3 := rectMul M M2
    let M4 := rectMul M2 M2
    let Tf := rectMul (rectTrans V) (rectMul M V)
    let Tf2 := rectMul (rectTrans V) (rectMul M2 V)
    let Tf3 := rectMul (rectTrans V) (rectMul M3 V)
    let Tf4 := rectMul (rectTrans V) (rectMul M4 V)
    let D2 := rectSub Tf2 (rectMul Tf Tf)
    let TfSq := rectMul Tf Tf
    rectSub Tf4 (rectMul TfSq TfSq) =
      rectAdd (rectAdd (rectMul (rectTrans V) (rectMul M2 (rectMul Q (rectMul M2 V))))
                       (matAntiComm TfSq D2))
              (rectMul D2 D2) ∧
    rectSub Tf3 (rectMul Tf TfSq) =
      rectAdd (rectMul (rectTrans V) (rectMul M (rectMul Q (rectMul M2 V))))
              (rectMul Tf D2) := by
  let P := rectMul V (rectTrans V)
  let Q := rectSub (matI m) P
  let M2 := rectMul M M
  let M3 := rectMul M M2
  let M4 := rectMul M2 M2
  let Tf := rectMul (rectTrans V) (rectMul M V)
  let Tf2 := rectMul (rectTrans V) (rectMul M2 V)
  let Tf3 := rectMul (rectTrans V) (rectMul M3 V)
  let Tf4 := rectMul (rectTrans V) (rectMul M4 V)
  let D2 := rectSub Tf2 (rectMul Tf Tf)
  let TfSq := rectMul Tf Tf
  have h_quad_split : ∀ (A B : Mat m),
      rectMul (rectTrans V) (rectMul A (rectMul Q (rectMul B V))) =
        rectSub (rectMul (rectTrans V) (rectMul (rectMul A B) V))
                (rectMul (rectMul (rectTrans V) (rectMul A V))
                         (rectMul (rectTrans V) (rectMul B V))) := by
    intro A B
    show rectMul (rectTrans V) (rectMul A (rectMul (rectSub (matI m) (rectMul V (rectTrans V))) (rectMul B V))) = _
    rw [rectMul_sub_left, rectMul_I_left, rectMul_sub_right, rectMul_sub_right]
    congr 1
    · rw [rectMul_assoc A B V]
    · calc
        rectMul (rectTrans V) (rectMul A (rectMul (rectMul V (rectTrans V)) (rectMul B V)))
            = rectMul (rectTrans V) (rectMul A (rectMul V (rectMul (rectTrans V) (rectMul B V)))) := by
                rw [rectMul_assoc V (rectTrans V) (rectMul B V)]
        _ = rectMul (rectTrans V) (rectMul (rectMul A V) (rectMul (rectTrans V) (rectMul B V))) := by
                rw [rectMul_assoc A V (rectMul (rectTrans V) (rectMul B V))]
        _ = rectMul (rectMul (rectTrans V) (rectMul A V)) (rectMul (rectTrans V) (rectMul B V)) := by
                rw [rectMul_assoc (rectTrans V) (rectMul A V) (rectMul (rectTrans V) (rectMul B V))]
  have h1_first :
      rectMul (rectTrans V) (rectMul M2 (rectMul Q (rectMul M2 V))) =
        rectSub Tf4 (rectMul Tf2 Tf2) := h_quad_split M2 M2
  have hTf2_decomp : Tf2 = rectAdd TfSq D2 := by
    funext i j; unfold D2 TfSq rectAdd rectSub; grind
  have hTf2_sq :
      rectMul Tf2 Tf2 =
        rectAdd (rectAdd (rectMul TfSq TfSq) (matAntiComm TfSq D2)) (rectMul D2 D2) := by
    conv => lhs; rw [hTf2_decomp]
    rw [rectMul_add_left, rectMul_add_right, rectMul_add_right]
    funext i j; unfold matAntiComm rectAdd; grind
  have h1 :
      rectSub Tf4 (rectMul TfSq TfSq) =
        rectAdd (rectAdd (rectMul (rectTrans V) (rectMul M2 (rectMul Q (rectMul M2 V))))
                         (matAntiComm TfSq D2))
                (rectMul D2 D2) := by
    rw [h1_first, hTf2_sq]
    funext i j; unfold rectSub rectAdd; grind
  have h2_first :
      rectMul (rectTrans V) (rectMul M (rectMul Q (rectMul M2 V))) =
        rectSub Tf3 (rectMul Tf Tf2) := h_quad_split M M2
  have h2 :
      rectSub Tf3 (rectMul Tf TfSq) =
        rectAdd (rectMul (rectTrans V) (rectMul M (rectMul Q (rectMul M2 V))))
                (rectMul Tf D2) := by
    rw [h2_first]
    have hD2m : rectMul Tf D2 = rectSub (rectMul Tf Tf2) (rectMul Tf TfSq) :=
      rectMul_sub_right Tf Tf2 TfSq
    rw [hD2m]
    funext i j; unfold rectSub rectAdd; grind
  exact ⟨h1, h2⟩

private theorem povmTf_eval : povmTf = mat2Of (17 / 9) (-10 / 9) (-10 / 9) (44 / 9) := by
  apply mat2_ext <;>
    (unfold povmTf rectMul rectTrans povmV povmM mat3Of mat2Of; simp only [finSum_3]; grind)

private theorem povmM_pow2 : matPow povmM 2 = mat3Of 0 0 0 0 4 0 0 0 81 := by
  have hstep : matPow povmM 2 = rectMul povmM (rectMul povmM (matI 3)) := rfl
  rw [hstep, rectMul_I_right]
  apply mat3_ext <;> (unfold rectMul povmM mat3Of; simp only [finSum_3]; grind)

private theorem povmM_pow3 : matPow povmM 3 = mat3Of 0 0 0 0 8 0 0 0 729 := by
  have hstep : matPow povmM 3 = rectMul povmM (matPow povmM 2) := rfl
  rw [hstep, povmM_pow2]
  apply mat3_ext <;> (unfold rectMul povmM mat3Of; simp only [finSum_3]; grind)

private theorem povmM_pow4 : matPow povmM 4 = mat3Of 0 0 0 0 16 0 0 0 6561 := by
  have hstep : matPow povmM 4 = rectMul povmM (matPow povmM 3) := rfl
  rw [hstep, povmM_pow3]
  apply mat3_ext <;> (unfold rectMul povmM mat3Of; simp only [finSum_3]; grind)

private theorem povmM_pow5 : matPow povmM 5 = mat3Of 0 0 0 0 32 0 0 0 59049 := by
  have hstep : matPow povmM 5 = rectMul povmM (matPow povmM 4) := rfl
  rw [hstep, povmM_pow4]
  apply mat3_ext <;> (unfold rectMul povmM mat3Of; simp only [finSum_3]; grind)

private theorem povmM_pow6 : matPow povmM 6 = mat3Of 0 0 0 0 64 0 0 0 531441 := by
  have hstep : matPow povmM 6 = rectMul povmM (matPow povmM 5) := rfl
  rw [hstep, povmM_pow5]
  apply mat3_ext <;> (unfold rectMul povmM mat3Of; simp only [finSum_3]; grind)

private theorem povmTf_pow2 : matPow povmTf 2 = mat2Of (389 / 81) (-610 / 81) (-610 / 81) (2036 / 81) := by
  have hs : matPow povmTf 2 = rectMul povmTf (rectMul povmTf (matI 2)) := rfl
  rw [hs, rectMul_I_right, povmTf_eval]
  apply mat2_ext <;> (unfold rectMul mat2Of; simp only [finSum_2]; grind)

private theorem povmTf_pow3 : matPow povmTf 3 = mat2Of (12713 / 729) (-30730 / 729) (-30730 / 729) (95684 / 729) := by
  have hs : matPow povmTf 3 = rectMul povmTf (matPow povmTf 2) := rfl
  rw [hs, povmTf_pow2, povmTf_eval]
  apply mat2_ext <;> (unfold rectMul mat2Of; simp only [finSum_2]; grind)

private theorem povmTf_pow4 :
    matPow povmTf 4 = mat2Of (523421 / 6561) (-1479250 / 6561) (-1479250 / 6561) (4517396 / 6561) := by
  have hs : matPow povmTf 4 = rectMul povmTf (matPow povmTf 3) := rfl
  rw [hs, povmTf_pow3, povmTf_eval]
  apply mat2_ext <;> (unfold rectMul mat2Of; simp only [finSum_2]; grind)

private theorem povmTf_pow5 :
    matPow povmTf 5 = mat2Of (23690657 / 59049) (-70321210 / 59049) (-70321210 / 59049) (213557924 / 59049) := by
  have hs : matPow povmTf 5 = rectMul povmTf (matPow povmTf 4) := rfl
  rw [hs, povmTf_pow4, povmTf_eval]
  apply mat2_ext <;> (unfold rectMul mat2Of; simp only [finSum_2]; grind)

private theorem povmTf_pow6 :
    matPow povmTf 6 =
      mat2Of (1105953269 / 531441) (-3331039810 / 531441) (-3331039810 / 531441) (10099760756 / 531441) := by
  have hs : matPow povmTf 6 = rectMul povmTf (matPow povmTf 5) := rfl
  rw [hs, povmTf_pow5, povmTf_eval]
  apply mat2_ext <;> (unfold rectMul mat2Of; simp only [finSum_2]; grind)

private theorem povmTfp_eval2 : povmTfp 2 = mat2Of (97 / 9) (-146 / 9) (-146 / 9) (340 / 9) := by
  unfold povmTfp; rw [povmM_pow2]
  apply mat2_ext <;> (unfold rectMul rectTrans povmV mat3Of mat2Of; simp only [finSum_3]; grind)

private theorem povmTfp_eval3 : povmTfp 3 = mat2Of (761 / 9) (-1426 / 9) (-1426 / 9) (2948 / 9) := by
  unfold povmTfp; rw [povmM_pow3]
  apply mat2_ext <;> (unfold rectMul rectTrans povmV mat3Of mat2Of; simp only [finSum_3]; grind)

private theorem povmTfp_eval4 : povmTfp 4 = mat2Of (6625 / 9) (-13058 / 9) (-13058 / 9) (26308 / 9) := by
  unfold povmTfp; rw [povmM_pow4]
  apply mat2_ext <;> (unfold rectMul rectTrans povmV mat3Of mat2Of; simp only [finSum_3]; grind)

private theorem povmTfp_eval5 : povmTfp 5 = mat2Of (59177 / 9) (-117970 / 9) (-117970 / 9) (236324 / 9) := by
  unfold povmTfp; rw [povmM_pow5]
  apply mat2_ext <;> (unfold rectMul rectTrans povmV mat3Of mat2Of; simp only [finSum_3]; grind)

private theorem povmTfp_eval6 : povmTfp 6 = mat2Of (531697 / 9) (-1062626 / 9) (-1062626 / 9) (2126020 / 9) := by
  unfold povmTfp; rw [povmM_pow6]
  apply mat2_ext <;> (unfold rectMul rectTrans povmV mat3Of mat2Of; simp only [finSum_3]; grind)

private theorem povmDp2_eval : povmDp 2 = mat2Of (484 / 81) (-704 / 81) (-704 / 81) (1024 / 81) := by
  unfold povmDp; rw [povmTfp_eval2, povmTf_pow2]
  apply mat2_ext <;> (unfold rectSub mat2Of; grind)

/-- T8: Pure-rational `3 -> 2` POVM witness (`V = [[2/3, -1/3], [2/3, 2/3], [1/3, -2/3]]`,
`M_f = diag(0, 2, 9)`, `psi = (2, 1)`) computed directly from the matrix operators:
  1. `V^T V = I_2` (exact isometry) and `V psi = (1, 2, 0)` (blind to eigenvalue `9`);
  2. `D_2 = T_{f^2} - T_f^2` is rank-1 PSD (`det(D_2) = 0`, `<x, D_2 x> = (4/81)*(11*x_0 - 16*x_1)^2 >= 0`
     for all `x : Fin 2 -> Rat`, and `<psi, D_2 psi> = 16/9 > 0`);
  3. Berezin-Lieb trace dominance holds strictly: `Tr(D_p) > 0` for `p = 2, 3, 4, 5, 6`
     (`1508/81`, `192032/729`, `18967340/6561`, `1701533480/59049`, `145729817108/531441`);
  4. Yet `<psi, (T_f^p - T_{f^p}) psi>` reverses strictly for every super-quadratic degree:
     exact `32/81` (`p = 3`), `30464/729` (`p = 4`), `2164160/6561` (`p = 5`),
     and `118151744/59049` (`p = 6`), all `> 0`. -/
theorem pure_rational_povm_kadison_vs_higher_reversal :
    rectMul (rectTrans povmV) povmV = matI 2 ∧
    (matVec povmV povmPsi 0 = 1 ∧ matVec povmV povmPsi 1 = 2 ∧ matVec povmV povmPsi 2 = 0) ∧
    (povmDp 2 0 0 * povmDp 2 1 1 - povmDp 2 0 1 * povmDp 2 1 0 = 0 ∧
      (∀ x : Fin 2 → Rat,
        quadForm (povmDp 2) x = (4 / 81 : Rat) * ((11 * x 0 - 16 * x 1) * (11 * x 0 - 16 * x 1)) ∧
        0 ≤ quadForm (povmDp 2) x) ∧
      quadForm (povmDp 2) povmPsi = (16 : Rat) / 9) ∧
    (matTr (povmDp 2) = (1508 : Rat) / 81 ∧
      matTr (povmDp 3) = (192032 : Rat) / 729 ∧
      matTr (povmDp 4) = (18967340 : Rat) / 6561 ∧
      matTr (povmDp 5) = (1701533480 : Rat) / 59049 ∧
      matTr (povmDp 6) = (145729817108 : Rat) / 531441 ∧
      0 < matTr (povmDp 2) ∧ 0 < matTr (povmDp 3) ∧ 0 < matTr (povmDp 4) ∧
      0 < matTr (povmDp 5) ∧ 0 < matTr (povmDp 6)) ∧
    (quadForm (rectSub (matPow povmTf 3) (povmTfp 3)) povmPsi = (32 : Rat) / 81 ∧
      quadForm (rectSub (matPow povmTf 4) (povmTfp 4)) povmPsi = (30464 : Rat) / 729 ∧
      quadForm (rectSub (matPow povmTf 5) (povmTfp 5)) povmPsi = (2164160 : Rat) / 6561 ∧
      quadForm (rectSub (matPow povmTf 6) (povmTfp 6)) povmPsi = (118151744 : Rat) / 59049 ∧
      0 < quadForm (rectSub (matPow povmTf 3) (povmTfp 3)) povmPsi ∧
      0 < quadForm (rectSub (matPow povmTf 4) (povmTfp 4)) povmPsi ∧
      0 < quadForm (rectSub (matPow povmTf 5) (povmTfp 5)) povmPsi ∧
      0 < quadForm (rectSub (matPow povmTf 6) (povmTfp 6)) povmPsi) := by
  have hiso : rectMul (rectTrans povmV) povmV = matI 2 := by
    apply mat2_ext <;> (unfold rectMul rectTrans povmV matI; simp only [finSum_3]; grind)
  have hVpsi0 : matVec povmV povmPsi 0 = 1 := by
    unfold matVec povmV povmPsi; simp only [finSum_2]; grind
  have hVpsi1 : matVec povmV povmPsi 1 = 2 := by
    unfold matVec povmV povmPsi; simp only [finSum_2]; grind
  have hVpsi2 : matVec povmV povmPsi 2 = 0 := by
    unfold matVec povmV povmPsi; simp only [finSum_2]; grind
  have htr2 : matTr (povmDp 2) = (1508 : Rat) / 81 := by
    rw [povmDp2_eval]; unfold matTr mat2Of; simp only [finSum_2]; grind
  have htr3 : matTr (povmDp 3) = (192032 : Rat) / 729 := by
    unfold povmDp; rw [povmTfp_eval3, povmTf_pow3]; unfold matTr rectSub mat2Of; simp only [finSum_2]; grind
  have htr4 : matTr (povmDp 4) = (18967340 : Rat) / 6561 := by
    unfold povmDp; rw [povmTfp_eval4, povmTf_pow4]; unfold matTr rectSub mat2Of; simp only [finSum_2]; grind
  have htr5 : matTr (povmDp 5) = (1701533480 : Rat) / 59049 := by
    unfold povmDp; rw [povmTfp_eval5, povmTf_pow5]; unfold matTr rectSub mat2Of; simp only [finSum_2]; grind
  have htr6 : matTr (povmDp 6) = (145729817108 : Rat) / 531441 := by
    unfold povmDp; rw [povmTfp_eval6, povmTf_pow6]; unfold matTr rectSub mat2Of; simp only [finSum_2]; grind
  have hrev3 : quadForm (rectSub (matPow povmTf 3) (povmTfp 3)) povmPsi = (32 : Rat) / 81 := by
    rw [povmTf_pow3, povmTfp_eval3]; unfold quadForm vecDot matVec rectSub mat2Of povmPsi; simp only [finSum_2]; grind
  have hrev4 : quadForm (rectSub (matPow povmTf 4) (povmTfp 4)) povmPsi = (30464 : Rat) / 729 := by
    rw [povmTf_pow4, povmTfp_eval4]; unfold quadForm vecDot matVec rectSub mat2Of povmPsi; simp only [finSum_2]; grind
  have hrev5 : quadForm (rectSub (matPow povmTf 5) (povmTfp 5)) povmPsi = (2164160 : Rat) / 6561 := by
    rw [povmTf_pow5, povmTfp_eval5]; unfold quadForm vecDot matVec rectSub mat2Of povmPsi; simp only [finSum_2]; grind
  have hrev6 : quadForm (rectSub (matPow povmTf 6) (povmTfp 6)) povmPsi = (118151744 : Rat) / 59049 := by
    rw [povmTf_pow6, povmTfp_eval6]; unfold quadForm vecDot matVec rectSub mat2Of povmPsi; simp only [finSum_2]; grind
  refine ⟨hiso, ⟨hVpsi0, hVpsi1, hVpsi2⟩, ⟨?_, ?_, ?_⟩,
    ⟨htr2, htr3, htr4, htr5, htr6, by grind, by grind, by grind, by grind, by grind⟩,
    ⟨hrev3, hrev4, hrev5, hrev6, by grind, by grind, by grind, by grind⟩⟩
  · rw [povmDp2_eval]; unfold mat2Of; grind
  · intro x
    have hq : quadForm (povmDp 2) x =
        (4 / 81 : Rat) * ((11 * x 0 - 16 * x 1) * (11 * x 0 - 16 * x 1)) := by
      rw [povmDp2_eval]; unfold quadForm vecDot matVec mat2Of; simp only [finSum_2]; grind
    refine ⟨hq, ?_⟩
    rw [hq]
    exact Rat.mul_nonneg (by grind) (rat_sq_nonneg (11 * x 0 - 16 * x 1))
  · rw [povmDp2_eval]; unfold quadForm vecDot matVec mat2Of povmPsi; simp only [finSum_2]; grind

-- ============================================================================
-- 3. Analytic-vs-Algebraic Bridge & Master Synthesis Theorem
-- ============================================================================

/-- Explicit interface separating continuum Hilbert-space / Bergman / spectral
hypotheses (supplied externally by analysis and interval certification) from
the kernel-verified rational and finite-dimensional algebraic consequences. -/
structure CompactBergmanSwapAntiWickBridge where
  -- Escape Route 1a/1b: Radial Bergman parameters & converse trace ceiling
  f0 : Rat
  c1 : Rat
  Rsq : Rat
  alpha : Rat
  ell : Rat
  hc1 : 0 < c1
  hR : 0 < Rsq
  halpha : -1 < alpha
  hlo : f0 < ell
  hhi : ell < f0 + c1 * Rsq
  mBdy : Rat
  r0sq : Rat
  M2 : Rat
  hmBdy : ell < mBdy
  hr0_nn : 0 ≤ r0sq
  hr0_lt : r0sq < Rsq
  hM2 : 0 ≤ M2
  -- Escape Route 1a: Rational pi^2 upper bound & compact-simplex CDF margin
  piSq : Rat
  hpi0 : 0 < piSq
  hpi10 : piSq < 10
  tau : Rat
  b : Rat
  htau0 : 0 ≤ tau
  htau1 : tau < 1
  hmargin : tau < b
  -- Escape Route 2: Closed-cut finite-rank replica compression parameters
  repRank : Nat
  hrepRank : 0 < repRank
  cFloor : Rat
  hcFloor : 0 < cFloor
  repWeights : Fin repRank → Rat
  hrepWeights : ∀ i : Fin repRank, cFloor ≤ repWeights i ∧ repWeights i ≤ 1
  trPW2P : Rat
  hswap_nn : finSum (fun i => repWeights i * repWeights i) ≤ trPW2P
  hcontr : trPW2P ≤ finSum repWeights

/-- Concrete non-vacuity witness for `CompactBergmanSwapAntiWickBridge` using
Model B (`f = 2 + |z|^2`, `R = 2`, `alpha = 3`, `ell = 5`, `mBdy = 6`, `r0sq = 7/2`,
`M2 = 7/2`, exact rank `12`, trace ceiling `196`), rational `piSq = 987/100 < 10`,
simplex margin `tau = 2/5 < 3/5 = b`, and rank-2 closed-cut projection with
weight floor `c = 1/5` (`w = (3/5, 3/5)`, `Tr(P W^2 P) = 1`, `D_swap = 7/25`). -/
def canonicalEscapeRoutesBridgeWitness : CompactBergmanSwapAntiWickBridge where
  f0 := 2
  c1 := 1
  Rsq := 4
  alpha := 3
  ell := 5
  hc1 := by grind
  hR := by grind
  halpha := by grind
  hlo := by grind
  hhi := by grind
  mBdy := 6
  r0sq := (7 : Rat) / 2
  M2 := (7 : Rat) / 2
  hmBdy := by grind
  hr0_nn := by grind
  hr0_lt := by grind
  hM2 := by grind
  piSq := (987 : Rat) / 100
  hpi0 := by grind
  hpi10 := by grind
  tau := (2 : Rat) / 5
  b := (3 : Rat) / 5
  htau0 := by grind
  htau1 := by grind
  hmargin := by grind
  repRank := 2
  hrepRank := by omega
  cFloor := (1 : Rat) / 5
  hcFloor := by grind
  repWeights := fun _ => (3 : Rat) / 5
  hrepWeights := fun _ => ⟨by grind, by grind⟩
  trPW2P := 1
  hswap_nn := by simp only [finSum_2]; grind
  hcontr := by simp only [finSum_2]; grind

/-- T9: Conditional consequences of any `CompactBergmanSwapAntiWickBridge` instance:
unites radial Bergman cutoff equivalence, hyperbolic Poincare trace rank ceiling,
Fejer rational Schur bound (`piSq < 10`), compact-simplex unbounded-rank forcing
for every finite cap `D`, and exact replica-ratio two-sided + SWAP gap bounds. -/
theorem escape_routes_bridge_consequences (B : CompactBergmanSwapAntiWickBridge) :
    (∀ m : Nat,
      let theta0 := (B.ell - B.f0) / (B.c1 * B.Rsq)
      radialBergmanEig B.f0 B.c1 B.Rsq B.alpha m ≤ B.ell ↔
        ((m : Rat) + 1) ≤ (theta0 / (1 - theta0)) * (B.alpha + 1)) ∧
    (∀ (d : Nat) (lam k : Fin d → Rat),
      (∀ i : Fin d, lam i ≤ B.ell) →
      (∀ i : Fin d, (B.mBdy + B.ell) / 2 - k i ≤ lam i) →
      finSum k ≤ B.M2 * ((B.alpha + 1) * B.r0sq / (B.Rsq - B.r0sq)) →
      (d : Rat) ≤ (2 * B.M2 / (B.mBdy - B.ell)) * (B.alpha + 1) * B.r0sq / (B.Rsq - B.r0sq)) ∧
    (∀ (M s eta : Rat), 0 < M → 0 < s → 0 < eta → 40 ≤ 3 * eta * M * M * s * s →
      1 + 4 * B.piSq / (3 * M * M * s * s) < 1 + eta) ∧
    (∀ D : Nat, ∃ k : Nat, 0 < k ∧
      (1 - B.tau * B.tau) * (D : Rat) < (k : Rat) * (B.b * B.b - B.tau * B.tau)) ∧
    (let trPWP := finSum B.repWeights
      let trPKP2 := finSum (fun i => B.repWeights i * B.repWeights i)
      let R_P := replicaRatio B.repWeights
      let R_tilde := B.trPW2P / (trPWP * trPWP)
      1 / (B.repRank : Rat) ≤ R_P ∧
      R_P ≤ R_tilde ∧
      R_tilde ≤ 1 / (B.cFloor * (B.repRank : Rat)) ∧
      R_tilde - R_P = (B.trPW2P - trPKP2) / (trPWP * trPWP) ∧
      0 ≤ R_tilde - R_P) := by
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · intro m
    exact (bergman_radial_cutoff_iff B.f0 B.c1 B.Rsq B.alpha B.ell m
      B.hc1 B.hR B.halpha B.hlo B.hhi).2.2.1
  · intro d lam k hsub hsplit htr
    exact (bergman_hyperbolic_trace_rank_bound B.mBdy B.ell B.alpha B.r0sq B.Rsq B.M2
      lam k B.hmBdy B.halpha B.hr0_nn B.hr0_lt B.hM2 hsub hsplit htr).2
  · intro M s eta hM hs heta hsp
    have hfe := (compact_fejer_and_hann_gram_bounds (d := 0) (k := 0)
      M s eta B.piSq 0 B.tau B.b hM hs heta B.hpi0 B.hpi10 (by grind)
      B.htau0 B.htau1 (fun j => Fin.elim0 j) (fun a => Fin.elim0 a)
      (fun j => Fin.elim0 j) (fun a => Fin.elim0 a) (fun j => Fin.elim0 j)).1.2.2
    exact hfe hsp
  · intro D
    obtain ⟨k, hk_pos, hk_gt, _⟩ :=
      compact_cdf_unbounded_rank_forcing D B.tau B.b B.htau0 B.htau1 B.hmargin
    exact ⟨k, hk_pos, hk_gt⟩
  · have hr := replica_ratio_exact_gap_nonneg B.hrepRank B.cFloor B.trPW2P
      B.hcFloor B.repWeights B.hrepWeights B.hswap_nn B.hcontr
    exact ⟨hr.1, hr.2.1, Rat.le_trans hr.2.2.1 hr.2.2.2.1, hr.2.2.2.2.1, hr.2.2.2.2.2⟩

/-- T10: Master synthesis theorem for Audit 44 (`C06`, `C07`, `J05`), uniting:
  1. Weighted Bergman reproducing-kernel denominator localization identity and
     radial exact ranks (`6` for Model A, `12` for Model B with trace ceiling `196`),
     plus the `min_{bdy} f = 5` critical threshold trichotomy (`f_below`, `f_above`,
     and `f_dip` with exact rank `5`);
  2. Closed-cut `3x3` SWAP/commutator trace defect (`k02^2 + k12^2`), multi-step
     telescoping coefficients (`triSum 2 = 1`, `triSum 3 = 3`, `triSum 4 = 6`),
     and canonical bridge replica-ratio gap (`R_tilde - R_P = 7/36 > 0`);
  3. Pure-rational `3 -> 2` POVM Kadison-Schwarz positivity (`<psi, D_2 psi> = 16/9 > 0`)
     and Berezin-Lieb trace dominance (`Tr(D_p) > 0`) coexisting with strict operator-
     convexity reversals `32/81` (`p = 3`), `30464/729` (`p = 4`), `2164160/6561` (`p = 5`),
     and `118151744/59049` (`p = 6`), together with non-vacuous bridge instantiation. -/
theorem compact_bergman_swap_antiwick_master_synthesis :
    -- (1) Bergman kernel localization + radial exact ranks + critical trichotomy + trace ceiling 196
    ((∀ rho ux uy c s : Rat, c * c + s * s = 1 →
        ((1 - rho * (ux * c + uy * s)) * (1 - rho * (ux * c + uy * s)) +
          (rho * (uy * c - ux * s)) * (rho * (uy * c - ux * s))) =
          rho * ((ux - c) * (ux - c) + (uy - s) * (uy - s)) +
          (1 - rho) * (1 - rho * (ux * ux + uy * uy))) ∧
      (∀ m : Nat, radialBergmanEig 1 1 4 3 m ≤ (7 : Rat) / 2 ↔ m < 6) ∧
      (∀ m : Nat, radialBergmanEig 2 1 4 3 m ≤ 5 ↔ m < 12) ∧
      ((2 * ((7 : Rat) / 2) / (6 - 5)) * (3 + 1) * ((7 : Rat) / 2) / (4 - (7 : Rat) / 2) = 196) ∧
      (∀ k : Nat, criticalDipEig k ≤ 5 ↔ k < 5) ∧
      criticalDipEig 3 = (43 : Rat) / 9 ∧ criticalDipEig 4 = 5) ∧
    -- (2) Closed-cut SWAP defect, multi-step telescoping coefficients, and bridge replica gap
    ((∀ k00 k01 k02 k11 k12 k22 : Rat,
        let K3 := symK3 k00 k01 k02 k11 k12 k22
        let P3 := proj3Top2
        matTr (rectMul P3 (rectMul (rectMul K3 K3) P3)) -
          matTr (rectMul (rectMul P3 (rectMul K3 P3)) (rectMul P3 (rectMul K3 P3))) =
          k02 * k02 + k12 * k12) ∧
      (triSum 2 = 1 ∧ triSum 3 = 3 ∧ triSum 4 = 6) ∧
      (let B := canonicalEscapeRoutesBridgeWitness
        let trPWP := finSum B.repWeights
        let R_P := replicaRatio B.repWeights
        let R_tilde := B.trPW2P / (trPWP * trPWP)
        (1 : Rat) / 2 ≤ R_P ∧ R_P ≤ R_tilde ∧ R_tilde ≤ (5 : Rat) / 2 ∧
        R_tilde - R_P = (7 : Rat) / 36)) ∧
    -- (3) Pure-rational 3 -> 2 POVM Kadison-Schwarz vs. higher-power reversal
    (rectMul (rectTrans povmV) povmV = matI 2 ∧
      quadForm (povmDp 2) povmPsi = (16 : Rat) / 9 ∧
      0 < matTr (povmDp 3) ∧ 0 < matTr (povmDp 4) ∧
      0 < matTr (povmDp 5) ∧ 0 < matTr (povmDp 6) ∧
      quadForm (rectSub (matPow povmTf 3) (povmTfp 3)) povmPsi = (32 : Rat) / 81 ∧
      quadForm (rectSub (matPow povmTf 4) (povmTfp 4)) povmPsi = (30464 : Rat) / 729 ∧
      quadForm (rectSub (matPow povmTf 5) (povmTfp 5)) povmPsi = (2164160 : Rat) / 6561 ∧
      quadForm (rectSub (matPow povmTf 6) (povmTfp 6)) povmPsi = (118151744 : Rat) / 59049) := by
  have hrank := bergman_radial_exact_rank_count 2 1 4 3 5 12
    (by grind) (by grind) (by grind) (by grind) (by grind) (by grind) (by grind)
  have hthresh := bergman_threshold_below_vs_above 5 1 4 3 0 (by grind) (by grind) (by grind)
  have hswap := closed_cut_swap_trace_defect_general (n := 0)
    (matI 0) (matI 0) (by funext i; exact Fin.elim0 i)
    (by funext i; exact Fin.elim0 i) (by funext i; exact Fin.elim0 i)
  have htri := cycle_m_step_telescoping_bound 0 0 (fun j => Fin.elim0 j) (fun j => Fin.elim0 j)
  have hbr := escape_routes_bridge_consequences canonicalEscapeRoutesBridgeWitness
  have hpovm := pure_rational_povm_kadison_vs_higher_reversal
  refine ⟨⟨?_, hrank.2.1, hrank.2.2, by grind, hthresh.2.2.2.2.1,
    hthresh.2.2.2.2.2.1, hthresh.2.2.2.2.2.2.2.1⟩,
    ⟨?_, htri.2.2, ?_⟩,
    ⟨hpovm.1, hpovm.2.2.1.2.2, hpovm.2.2.2.1.2.2.2.2.2.2.1, hpovm.2.2.2.1.2.2.2.2.2.2.2.1,
      hpovm.2.2.2.1.2.2.2.2.2.2.2.2.1, hpovm.2.2.2.1.2.2.2.2.2.2.2.2.2,
      hpovm.2.2.2.2.1, hpovm.2.2.2.2.2.1, hpovm.2.2.2.2.2.2.1, hpovm.2.2.2.2.2.2.2.1⟩⟩
  · intro rho ux uy c s hunit
    exact (bergman_kernel_denominator_identity rho ux uy c s hunit).1
  · intro k00 k01 k02 k11 k12 k22
    exact (hswap.2 k00 k01 k02 k11 k12 k22).1
  · rcases hbr.2.2.2.2 with ⟨h1, h2, h3, hgap, _⟩
    have hgap_val :
        (canonicalEscapeRoutesBridgeWitness.trPW2P -
          finSum (fun i => canonicalEscapeRoutesBridgeWitness.repWeights i *
            canonicalEscapeRoutesBridgeWitness.repWeights i)) /
        (finSum canonicalEscapeRoutesBridgeWitness.repWeights *
          finSum canonicalEscapeRoutesBridgeWitness.repWeights) = (7 : Rat) / 36 := by
      unfold canonicalEscapeRoutesBridgeWitness
      simp only [finSum_2]
      grind
    refine ⟨?_, h2, ?_, ?_⟩
    · simpa [canonicalEscapeRoutesBridgeWitness] using h1
    · have hc2 : (canonicalEscapeRoutesBridgeWitness.cFloor *
          (canonicalEscapeRoutesBridgeWitness.repRank : Rat)) = (2 : Rat) / 5 := by
        unfold canonicalEscapeRoutesBridgeWitness; simp; grind
      have h52 : 1 / ((2 : Rat) / 5) = (5 : Rat) / 2 := by grind
      rw [hc2, h52] at h3
      exact h3
    · rw [hgap, hgap_val]

end ClosedCutSwapAndAntiWick
