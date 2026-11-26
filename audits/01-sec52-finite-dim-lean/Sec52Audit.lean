/-!
# Audit 01 (Lean 4): Section 5.2 Finite-Dimensionality Proof in arXiv:2611.34924v1

Target claim: `C07` — Chandrasekaran, *An algebraic quantization of gravity from the null cone*,
arXiv:2611.34924v1 (25 Nov 2026), Section 5.2 (pp. 38-44, Eqs. 5.30-5.38) and
Appendix D.2 (pp. 71-72, Eqs. D.22-D.25).

This standalone Lean 4.36.0 module (zero external dependencies, zero `sorry`, zero custom axioms)
proves three complementary results:

1. **Valid algebraic core (Part I):**
   - `eq_D25_variance_bound`: exact integer-cleared form of Eq. (D.25) bounding the weighted area
     variance on any finite union of length-`r` cycles.
   - `eq_538_cycle_amplitude_nonpositive`: exact form of Eq. (5.38) showing `Z_P[X] <= 0`.
   - `conditional_finite_dim_if_unconditional_convergence`: if cycle partial sums must converge
     to a strictly positive uncut amplitude `Z[X] > 0`, contradiction follows.

2. **One-line collapse under finite closed trace (Part II):**
   - `one_line_finiteness_from_trace_bound`: if `C_b` is already assumed Hilbert-Schmidt
     (finite closed-cut normalization `sum w_i <= M`), then Eq. (5.30c)'s lower bound
     `w_i >= c > 0` forces `|F| * c <= M` in one line—without boosts, gravitons, or cycles.

3. **Explicit infinite-dimensional counterexample to rearrangement invariance (Part III):**
   - On `BasisIdx := Bool × Nat` (with bounded area `s in {0, 1}`, `C_b = 1` obeying Eq. 5.30c,
     and bounded self-adjoint observable `O` with `||O|| = 1`, `delta_eta = 2`, `X = 2O - 1`):
     * `paired_exhaustion_covers_all` & `paired_exhaustion_exact_positive`: the natural paired
       exhaustion `F_N` covers the entire infinite basis and has `Z_X(F_N) = +2N -> +infinity`.
     * `cycle5_covers_all`, `cycle5_disjoint`, & `cycle5_union_negative`: Chandrasekaran's
       exact length-5 cycle partition covers the **same** infinite basis disjointly, yet every
       nonempty finite union `G` of `N` cycles obeys `Z_X(G) <= -N < 0` (diverging to `-infinity`).

Conclusion: Eq. (4.29)'s vector-overlap Cauchy-Schwarz convergence does NOT justify
rearrangement-independent convergence of the closed-cut trace `Z_P[X]` in Eq. (5.38).
-/

namespace Sec52Audit

/-! ## Part I: Valid Core of Eqs. (D.25) and (5.38) -/

/-- A basis state carrying an area eigenvalue `s` and an unnormalized trace weight `w`
    (scaled by a common positive integer `W` so `c <= w <= W` represents `e^{-s_*} m_{b,D} <= w_i <= 1`). -/
structure BasisState where
  area : Nat
  weight : Nat
deriving Repr, DecidableEq

/-- Total unnormalized trace weight `Tr(P C_b^dagger C_b)` (scaled by `W`). -/
def traceWeight : List BasisState → Nat
  | [] => 0
  | st :: rest => st.weight + traceWeight rest

/-- Squared distance `(a - b)^2` on `Nat`. -/
def sqDiff (a b : Nat) : Nat :=
  if a ≥ b then (a - b) * (a - b) else (b - a) * (b - a)

/-- Unnormalized weighted second moment `Tr(P C_b^dagger C_b (s - s0)^2)` (scaled by `W`). -/
def weightedSqDev (s0 : Nat) : List BasisState → Nat
  | [] => 0
  | st :: rest => st.weight * sqDiff st.area s0 + weightedSqDev s0 rest

/-- Indicator predicate for lying inside the narrow area interval `[s0 - ds, s0 + ds]`. -/
def inBand (s0 ds s : Nat) : Bool :=
  decide (sqDiff s s0 ≤ ds * ds)

/-- Count of basis states lying outside the narrow area interval `I`. -/
def outCount (s0 ds : Nat) : List BasisState → Nat
  | [] => 0
  | st :: rest => (if inBand s0 ds st.area then 0 else 1) + outCount s0 ds rest

theorem sqDiff_le_max_sq {a b sMax : Nat} (ha : a ≤ sMax) (hb : b ≤ sMax) :
    sqDiff a b ≤ sMax * sMax := by
  unfold sqDiff
  split
  · have h1 : a - b ≤ sMax := by omega
    exact Nat.mul_le_mul h1 h1
  · have h1 : b - a ≤ sMax := by omega
    exact Nat.mul_le_mul h1 h1

theorem traceWeight_ge_lower {c : Nat} :
    ∀ (L : List BasisState), (∀ st ∈ L, c ≤ st.weight) → L.length * c ≤ traceWeight L
  | [], _ => by simp [traceWeight]
  | st :: rest, h => by
    have hst : c ≤ st.weight := h st (by simp)
    have hrest : rest.length * c ≤ traceWeight rest :=
      traceWeight_ge_lower rest (fun x hx => h x (by simp [hx]))
    simp only [List.length_cons, traceWeight, Nat.succ_mul]
    omega

/-- Exact unnormalized variance splitting: states inside the band contribute at most
    `w_i * ds^2`, while states outside contribute at most `W * sMax^2`. -/
theorem weightedSqDev_le_split {s0 ds sMax W : Nat} (hs0 : s0 ≤ sMax) :
    ∀ (L : List BasisState),
      (∀ st ∈ L, st.area ≤ sMax ∧ st.weight ≤ W) →
      weightedSqDev s0 L ≤ traceWeight L * (ds * ds) + outCount s0 ds L * (W * (sMax * sMax))
  | [], _ => by simp [weightedSqDev, traceWeight, outCount]
  | st :: rest, h => by
    have hst := h st (by simp)
    have ih := weightedSqDev_le_split (ds := ds) hs0 rest (fun x hx => h x (by simp [hx]))
    simp only [weightedSqDev, traceWeight, outCount]
    cases hband : inBand s0 ds st.area with
    | true =>
      have hsq : sqDiff st.area s0 ≤ ds * ds := by
        simpa [inBand] using hband
      have hterm : st.weight * sqDiff st.area s0 ≤ st.weight * (ds * ds) :=
        Nat.mul_le_mul_left st.weight hsq
      simp only [↓reduceIte, Nat.zero_add, Nat.add_mul]
      omega
    | false =>
      have hsq : sqDiff st.area s0 ≤ sMax * sMax := sqDiff_le_max_sq hst.1 hs0
      have hterm : st.weight * sqDiff st.area s0 ≤ W * (sMax * sMax) :=
        Nat.mul_le_mul hst.2 hsq
      simp only [Bool.false_eq_true, ↓reduceIte, Nat.add_mul, Nat.one_mul]
      omega

/-- **Theorem 1 (Eq. D.25, exact cleared-denominator form):**
    If every basis state has `0 <= s_i <= sMax` and `c <= w_i <= W`, and at most a `1/r`
    fraction of states lie outside the narrow band `[s0 - ds, s0 + ds]` (`r * outCount <= |L|`),
    then:
      `r * c * weightedSqDev(s0, L) <= traceWeight(L) * (r * c * ds^2 + W * sMax^2)`.
    Dividing by `r * c * traceWeight(L)` gives Eq. (D.25):
      `Tr[rho_P (s - s0)^2] <= ds^2 + sMax^2 / (r * (c / W))`. -/
theorem eq_D25_variance_bound
    {s0 ds sMax c W r : Nat}
    (hs0 : s0 ≤ sMax)
    (L : List BasisState)
    (hbounds : ∀ st ∈ L, st.area ≤ sMax ∧ c ≤ st.weight ∧ st.weight ≤ W)
    (hcycle : r * outCount s0 ds L ≤ L.length) :
    r * c * weightedSqDev s0 L ≤
      traceWeight L * (r * c * (ds * ds) + W * (sMax * sMax)) := by
  have hsplit := weightedSqDev_le_split (ds := ds) (W := W) hs0 L
    (fun st hst => ⟨(hbounds st hst).1, (hbounds st hst).2.2⟩)
  have htr : L.length * c ≤ traceWeight L :=
    traceWeight_ge_lower L (fun st hst => (hbounds st hst).2.1)
  have hout_le_tr : r * c * outCount s0 ds L ≤ traceWeight L := by
    calc
      r * c * outCount s0 ds L
          = (r * outCount s0 ds L) * c := by
            rw [Nat.mul_right_comm]
      _ ≤ L.length * c := Nat.mul_le_mul_right c hcycle
      _ ≤ traceWeight L := htr
  calc
    r * c * weightedSqDev s0 L
        ≤ r * c * (traceWeight L * (ds * ds) + outCount s0 ds L * (W * (sMax * sMax))) :=
          Nat.mul_le_mul_left (r * c) hsplit
    _ = traceWeight L * (r * c * (ds * ds)) +
        (r * c * outCount s0 ds L) * (W * (sMax * sMax)) := by
          rw [Nat.mul_add]
          have h1 : r * c * (traceWeight L * (ds * ds)) = traceWeight L * (r * c * (ds * ds)) := by
            rw [← Nat.mul_assoc, Nat.mul_comm (r * c) (traceWeight L), Nat.mul_assoc]
          have h2 : r * c * (outCount s0 ds L * (W * (sMax * sMax))) =
              (r * c * outCount s0 ds L) * (W * (sMax * sMax)) := by
            rw [← Nat.mul_assoc]
          rw [h1, h2]
    _ ≤ traceWeight L * (r * c * (ds * ds)) +
        traceWeight L * (W * (sMax * sMax)) :=
          Nat.add_le_add_left (Nat.mul_le_mul_right (W * (sMax * sMax)) hout_le_tr) _
    _ = traceWeight L * (r * c * (ds * ds) + W * (sMax * sMax)) := by
          rw [← Nat.mul_add]

/-- **Theorem 2 (Eq. 5.38):**
    If `2 * num <= delta_eta * T` (i.e. `<Delta_eta O>_P <= delta_eta / 2`),
    then the cut amplitude `Z_P[X] = 2 * num - delta_eta * T` is nonpositive. -/
theorem eq_538_cycle_amplitude_nonpositive
    (num delta_eta T : Int)
    (hbound : 2 * num ≤ delta_eta * T) :
    2 * num - delta_eta * T ≤ 0 := by
  omega

/-- **Theorem 3 (Conditional finiteness theorem of Sec. 5.2):**
    A sequence of nonpositive cycle partial sums `Z_k <= 0` cannot converge within
    tolerance `0 <= eps < Z_uncut` to a strictly positive uncut amplitude `Z_uncut > 0`. -/
theorem conditional_finite_dim_if_unconditional_convergence
    (Z : Nat → Int) (Z_uncut eps : Int)
    (hnonpos : ∀ k, Z k ≤ 0)
    (hpos : 0 < Z_uncut)
    (heps : eps < Z_uncut)
    (hconv : ∃ N, ∀ k ≥ N, Z_uncut - Z k ≤ eps) :
    False := by
  rcases hconv with ⟨N, hN⟩
  have h1 := hN N (Nat.le_refl N)
  have h2 := hnonpos N
  have _ : 0 < Z_uncut := hpos
  omega

/-! ## Part II: One-Line Collapse If Finite Closed Trace Is Assumed -/

/-- **Theorem 4 (One-line finiteness from Hilbert-Schmidt / finite closed trace):**
    If every basis state obeys Eq. (5.30c) (`w_i >= c > 0`) AND the closed-cut trace
    normalization is bounded above by `M` (`traceWeight L <= M`), then `|L| * c <= M`
    immediately—without graviton insertions, corner boosts, or cycle permutations. -/
theorem one_line_finiteness_from_trace_bound
    {c M : Nat} (L : List BasisState)
    (hlower : ∀ st ∈ L, c ≤ st.weight)
    (hfinite_trace : traceWeight L ≤ M) :
    L.length * c ≤ M := by
  exact Nat.le_trans (traceWeight_ge_lower L hlower) hfinite_trace

/-! ## Part III: Explicit Infinite-Dimensional Rearrangement Counterexample -/

/-- Basis index for `H = l^2(N) ⊕ l^2(N)`:
    `(false, n)` has area eigenvalue `s = 0` (inside narrow band `I = {0}`),
    `(true, n)` has area eigenvalue `s = 1` (outside `I`). -/
abbrev BasisIdx := Bool × Nat

/-- Number of complete `(false, n), (true, n)` channels present in a finite basis subset `F`.
    For the bounded self-adjoint swap operator `O` (`||O|| = 1`) and boost `U_eta = 1 ⊗ e^{i pi s*}`,
    we have `Delta_eta O = 2 O`, and `<Psi_F | Delta_eta O | Psi_F> = 4 * pairCount F`. -/
def pairCount (F : List BasisIdx) : Nat :=
  (F.filter (fun x => x.1 == true && F.contains (false, x.2))).length

/-- Exact unnormalized cut amplitude `Z_F[X] = <Psi_F | (Delta_eta O - (delta_eta / 2) * 1) | Psi_F>`
    with `delta_eta = 2`, `C_b = 1` (so `Tr(P C_b^dagger C_b) = |F|`). -/
def Z_X (F : List BasisIdx) : Int :=
  4 * (pairCount F : Int) - (F.length : Int)

/-- Count of `s = 1` (`fst = true`) elements in `F`. -/
def highAreaCount (F : List BasisIdx) : Nat :=
  (F.filter (fun x => x.1 == true)).length

theorem length_filter_le_filter {α : Type} (p q : α → Bool)
    (himp : ∀ x, p x = true → q x = true) :
    ∀ (L : List α), (L.filter p).length ≤ (L.filter q).length
  | [] => by simp
  | x :: xs => by
    have ih := length_filter_le_filter p q himp xs
    simp only [List.filter_cons]
    cases hp : p x with
    | false =>
      cases hq : q x with
      | false => exact ih
      | true => simp; omega
    | true =>
      have hq : q x = true := himp x hp
      simp [hq]
      omega

/-- Every complete pair in `F` requires a `fst = true` vector in `F`, so `pairCount F <= highAreaCount F`. -/
theorem pairCount_le_highAreaCount (F : List BasisIdx) :
    pairCount F ≤ highAreaCount F := by
  unfold pairCount highAreaCount
  apply length_filter_le_filter
  intro x hx
  simp only [Bool.and_eq_true] at hx
  exact hx.1

/-! ### Exhaustion 1: Natural Paired Exhaustion `F_N` -/

/-- Natural paired exhaustion: the first `N` matched pairs `{(false, n), (true, n) : n < N}`. -/
def pairedExhaustion : Nat → List BasisIdx
  | 0 => []
  | n + 1 => (false, n) :: (true, n) :: pairedExhaustion n

theorem mem_pairedExhaustion_of_lt {b : Bool} {n N : Nat} (h : n < N) :
    (b, n) ∈ pairedExhaustion N := by
  induction N with
  | zero => omega
  | succ k ih =>
    unfold pairedExhaustion
    by_cases hnk : n = k
    · subst hnk
      cases b <;> simp
    · have hlt : n < k := by omega
      have hmem := ih hlt
      simp [hmem]

/-- **Theorem 5a (Cofinality of natural paired exhaustion):**
    Every basis vector of the infinite-dimensional Hilbert space enters `pairedExhaustion`. -/
theorem paired_exhaustion_covers_all (x : BasisIdx) :
    ∃ N, x ∈ pairedExhaustion N :=
  ⟨x.2 + 1, mem_pairedExhaustion_of_lt (Nat.lt_succ_self x.2)⟩

theorem pairedExhaustion_length (N : Nat) :
    (pairedExhaustion N).length = 2 * N := by
  induction N with
  | zero => rfl
  | succ k ih =>
    simp [pairedExhaustion, ih]
    omega

theorem pairedExhaustion_highAreaCount (N : Nat) :
    highAreaCount (pairedExhaustion N) = N := by
  induction N with
  | zero => rfl
  | succ k ih =>
    simp [pairedExhaustion, highAreaCount] at ih ⊢
    omega

theorem filter_eq_of_forall_eq {α : Type} (p q : α → Bool) :
    ∀ (L : List α), (∀ x ∈ L, p x = q x) → L.filter p = L.filter q
  | [], _ => rfl
  | x :: xs, h => by
    have hx : p x = q x := h x (by simp)
    have ih := filter_eq_of_forall_eq p q xs (fun y hy => h y (by simp [hy]))
    simp [List.filter_cons, hx, ih]

theorem mem_pairedExhaustion_snd_lt {x : BasisIdx} {N : Nat} (hx : x ∈ pairedExhaustion N) :
    x.2 < N := by
  induction N with
  | zero => simp [pairedExhaustion] at hx
  | succ k ih =>
    simp only [pairedExhaustion, List.mem_cons] at hx
    rcases hx with rfl | rfl | hrest
    · simp
    · simp
    · exact Nat.lt_succ_of_lt (ih hrest)

theorem pairedExhaustion_pairCount (N : Nat) :
    pairCount (pairedExhaustion N) = N := by
  unfold pairCount
  have heq :
      (pairedExhaustion N).filter (fun x => x.1 == true && (pairedExhaustion N).contains (false, x.2))
      = (pairedExhaustion N).filter (fun x => x.1 == true) := by
    apply filter_eq_of_forall_eq
    intro x hx
    have hlt : x.2 < N := mem_pairedExhaustion_snd_lt hx
    have hmem : (false, x.2) ∈ pairedExhaustion N := mem_pairedExhaustion_of_lt hlt
    simp [hmem]
  rw [heq]
  exact pairedExhaustion_highAreaCount N

/-- **Theorem 5b (Natural paired exhaustion gives `Z_{F_N}[X] = +2N -> +infinity`):**
    On every finite truncation `F_N` (`N >= 1`), the cut amplitude is strictly positive
    and grows linearly to `+infinity`. -/
theorem paired_exhaustion_exact_positive (N : Nat) :
    Z_X (pairedExhaustion N) = 2 * (N : Int) := by
  unfold Z_X
  rw [pairedExhaustion_pairCount N, pairedExhaustion_length N]
  omega

/-! ### Exhaustion 2: Chandrasekaran's Length-5 Cycle Partition `cycle5` -/

/-- Cycle `k` of length `r = 5`: one vector outside `I = {0}` (`(true, k)`) grouped with
    four vectors inside `I = {0}` (`(false, 4k + j)` for `j = 0, 1, 2, 3`). -/
def cycle5 (k : Nat) : List BasisIdx :=
  [(true, k), (false, 4 * k), (false, 4 * k + 1), (false, 4 * k + 2), (false, 4 * k + 3)]

/-- Unique cycle index owning basis element `x`. -/
def cycleOf : BasisIdx → Nat
  | (true, k) => k
  | (false, m) => m / 4

/-- **Theorem 5c (Exact covering of the infinite basis by length-5 cycles):**
    Every basis vector `x : Bool × Nat` belongs to `cycle5 (cycleOf x)`. -/
theorem cycle5_covers_all (x : BasisIdx) :
    x ∈ cycle5 (cycleOf x) := by
  rcases x with ⟨b, m⟩
  cases b with
  | true =>
    simp [cycleOf, cycle5]
  | false =>
    simp only [cycleOf, cycle5, List.mem_cons, List.not_mem_nil, or_false]
    have hrem : m % 4 < 4 := Nat.mod_lt m (by decide)
    have hdiv : 4 * (m / 4) + m % 4 = m := Nat.div_add_mod m 4
    by_cases h0 : m % 4 = 0
    · right; left; congr 1; omega
    · by_cases h1 : m % 4 = 1
      · right; right; left; congr 1; omega
      · by_cases h2 : m % 4 = 2
        · right; right; right; left; congr 1; omega
        · right; right; right; right; congr 1; omega

/-- **Theorem 5d (Disjointness of cycles):**
    Each basis vector belongs to at most one cycle `cycle5 k`. -/
theorem cycle5_disjoint {x : BasisIdx} {k : Nat} (hx : x ∈ cycle5 k) :
    k = cycleOf x := by
  rcases x with ⟨b, m⟩
  simp only [cycle5, List.mem_cons, List.not_mem_nil, or_false] at hx
  cases b with
  | true =>
    rcases hx with h | h | h | h | h <;> simp at h
    simpa [cycleOf] using h.symm
  | false =>
    rcases hx with h | h | h | h | h <;> simp at h
    all_goals simp only [cycleOf]; omega

theorem cycle5_length (k : Nat) : (cycle5 k).length = 5 := rfl

theorem cycle5_highAreaCount (k : Nat) : highAreaCount (cycle5 k) = 1 := rfl

theorem flatMap_length_cycle5 :
    ∀ (ks : List Nat), (ks.flatMap cycle5).length = 5 * ks.length
  | [] => rfl
  | k :: rest => by
    simp [List.flatMap_cons, cycle5_length, flatMap_length_cycle5 rest]
    omega

theorem highAreaCount_append (A B : List BasisIdx) :
    highAreaCount (A ++ B) = highAreaCount A + highAreaCount B := by
  simp [highAreaCount, List.filter_append]

theorem flatMap_highAreaCount_cycle5 :
    ∀ (ks : List Nat), highAreaCount (ks.flatMap cycle5) = ks.length
  | [] => rfl
  | k :: rest => by
    simp only [List.flatMap_cons, highAreaCount_append, cycle5_highAreaCount,
      flatMap_highAreaCount_cycle5 rest, List.length_cons]
    omega

/-- **Theorem 5e (Universal nonpositivity on EVERY finite union of length-5 cycles):**
    For ANY finite list of cycle indices `ks` (of length `N`), the union `G = ks.flatMap cycle5`
    obeys `Z_X(G) <= -N`. In particular, for every nonempty finite union of cycles,
    `Z_X(G) < 0`—diverging to `-infinity` on the exact same infinite-dimensional Hilbert space
    where `pairedExhaustion` diverges to `+infinity`! -/
theorem cycle5_union_negative (ks : List Nat) :
    Z_X (ks.flatMap cycle5) ≤ -(ks.length : Int) := by
  unfold Z_X
  have hlen : (ks.flatMap cycle5).length = 5 * ks.length := flatMap_length_cycle5 ks
  have hpair : pairCount (ks.flatMap cycle5) ≤ ks.length := by
    calc
      pairCount (ks.flatMap cycle5)
          ≤ highAreaCount (ks.flatMap cycle5) := pairCount_le_highAreaCount _
      _ = ks.length := flatMap_highAreaCount_cycle5 ks
  rw [hlen]
  omega

/-- Corollary: On the same infinite basis `Bool × Nat`, for every `N >= 1`,
    the paired exhaustion gives `Z_X > 0` while the cycle exhaustion gives `Z_X < 0`. -/
theorem opposite_signs_on_same_basis (N : Nat) (hN : 1 ≤ N) :
    Z_X (pairedExhaustion N) = 2 * (N : Int) ∧
    Z_X ((List.range N).flatMap cycle5) ≤ -(N : Int) ∧
    Z_X ((List.range N).flatMap cycle5) < 0 ∧
    0 < Z_X (pairedExhaustion N) := by
  have h1 := paired_exhaustion_exact_positive N
  have h2 := cycle5_union_negative (List.range N)
  rw [List.length_range] at h2
  refine ⟨h1, h2, ?_, ?_⟩ <;> omega

end Sec52Audit
