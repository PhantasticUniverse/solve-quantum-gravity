/-!
# Audit 04 (Lean 4): Section 4.4 Open-Cut Cauchy-Schwarz Bound for arXiv:2611.34924v1

Target claim: `C04` — V. Chandrasekaran, *An algebraic quantization of gravity from the null cone*,
arXiv:2611.34924v1 (25 Nov 2026), Section 4.4 (pp. 31-33, Eq. 4.30).

## Scope (Layer 1 vs. Layer 2)
This standalone Lean 4.36.0 module (zero external dependencies, zero `sorry`, `-DwarningAsError=true`,
standard core axioms only) formalizes the exact finite-sum Cauchy-Schwarz inequality of arbitrary
length `N` in both nonnegative integer form and arbitrary integer form:

  `(sum_{i=1}^N a_i * b_i)^2 <= (sum_{i=1}^N a_i^2) * (sum_{i=1}^N b_i^2)`.

Applying this bound to the nonnegative real moduli `a_i = |<phi | U_2 | i>|` and
`b_i = |<i | U_1 | psi>|` (after rational approximation and passage to the supremum over finite
subsets) yields Chandrasekaran's Eq. (4.30):
  `sum_i |<phi | U_2 | i><i | U_1 | psi>| <= ||phi|| * ||psi||`,
establishing absolute convergence of single-cut open vector transition amplitudes between fixed
normalizable states `|phi>, |psi> in H_omega`.

**Layer 2 boundary:** Eq. (4.30) applies strictly to open-cut vector inner products between fixed
normalizable external states. It does NOT establish convergence of closed-cut traces (see Audit 01)
or joint absolute path summability across multiple cuts (see Audit 03 Walsh counterexample).
-/

namespace OpenCutAudit

def dotInt : List (Int × Int) → Int
  | [] => 0
  | (a, b) :: rest => a * b + dotInt rest

def sumSqLeft : List (Int × Int) → Int
  | [] => 0
  | (a, _) :: rest => a * a + sumSqLeft rest

def sumSqRight : List (Int × Int) → Int
  | [] => 0
  | (_, b) :: rest => b * b + sumSqRight rest

def lagrangeRest (a b : Int) : List (Int × Int) → Int
  | [] => 0
  | (x, y) :: rest => (a * y - b * x) * (a * y - b * x) + lagrangeRest a b rest

theorem sq_nonneg (z : Int) : 0 ≤ z * z := by
  rcases Int.le_total 0 z with h | h
  · exact Int.mul_nonneg h h
  · have hneg : 0 ≤ -z := by omega
    have hprod : 0 ≤ (-z) * (-z) := Int.mul_nonneg hneg hneg
    simpa [Int.neg_mul_neg] using hprod

theorem lagrangeRest_nonneg (a b : Int) : ∀ (L : List (Int × Int)), 0 ≤ lagrangeRest a b L
  | [] => by simp [lagrangeRest]
  | (x, y) :: rest => by
    have hhead := sq_nonneg (a * y - b * x)
    have htail := lagrangeRest_nonneg a b rest
    simp only [lagrangeRest]
    omega

theorem lagrange_step (a b : Int) :
    ∀ (L : List (Int × Int)),
      (a * a) * sumSqRight L + (b * b) * sumSqLeft L
        = 2 * (a * b) * dotInt L + lagrangeRest a b L
  | [] => by simp [sumSqRight, sumSqLeft, dotInt, lagrangeRest]
  | (x, y) :: rest => by
    have ih := lagrange_step a b rest
    simp only [sumSqRight, sumSqLeft, dotInt, lagrangeRest]
    have h1 : (a * a) * (y * y) + (b * b) * (x * x) =
        2 * (a * b) * (x * y) + (a * y - b * x) * (a * y - b * x) := by
      have e_sub : (a * y - b * x) * (a * y - b * x) =
          (a * y) * (a * y) - (a * y) * (b * x) - (b * x) * (a * y) + (b * x) * (b * x) := by
        rw [Int.sub_mul, Int.mul_sub, Int.mul_sub]
        omega
      have e_ay : (a * y) * (a * y) = (a * a) * (y * y) := by
        calc
          (a * y) * (a * y) = a * (y * (a * y)) := Int.mul_assoc _ _ _
          _ = a * ((a * y) * y) := by rw [Int.mul_comm y (a * y)]
          _ = a * (a * (y * y)) := by rw [Int.mul_assoc a y y]
          _ = (a * a) * (y * y) := (Int.mul_assoc a a (y * y)).symm
      have e_bx : (b * x) * (b * x) = (b * b) * (x * x) := by
        calc
          (b * x) * (b * x) = b * (x * (b * x)) := Int.mul_assoc _ _ _
          _ = b * ((b * x) * x) := by rw [Int.mul_comm x (b * x)]
          _ = b * (b * (x * x)) := by rw [Int.mul_assoc b x x]
          _ = (b * b) * (x * x) := (Int.mul_assoc b b (x * x)).symm
      have e_cross1 : (a * y) * (b * x) = (a * b) * (x * y) := by
        calc
          (a * y) * (b * x) = a * (y * (b * x)) := Int.mul_assoc _ _ _
          _ = a * ((b * x) * y) := by rw [Int.mul_comm y (b * x)]
          _ = a * (b * (x * y)) := by rw [Int.mul_assoc b x y]
          _ = (a * b) * (x * y) := (Int.mul_assoc a b (x * y)).symm
      have e_cross2 : (b * x) * (a * y) = (a * b) * (x * y) := by
        rw [Int.mul_comm (b * x) (a * y), e_cross1]
      rw [e_sub, e_ay, e_bx, e_cross1, e_cross2, Int.mul_assoc 2 (a * b) (x * y)]
      omega
    rw [Int.mul_add, Int.mul_add, Int.mul_add]
    omega

/-- **Theorem 1 (Arbitrary-Length Finite-Sum Cauchy-Schwarz Inequality, Eq. 4.30 core):**
    For every finite list of paired amplitudes `L`, `(sum a_i b_i)^2 <= (sum a_i^2)(sum b_i^2)`. -/
theorem cauchy_schwarz_int_list :
    ∀ (L : List (Int × Int)),
      dotInt L * dotInt L ≤ sumSqLeft L * sumSqRight L
  | [] => by simp [dotInt, sumSqLeft, sumSqRight]
  | (a, b) :: rest => by
    have ih := cauchy_schwarz_int_list rest
    have hlag := lagrange_step a b rest
    have hnn := lagrangeRest_nonneg a b rest
    simp only [dotInt, sumSqLeft, sumSqRight]
    have h_lhs : (a * b + dotInt rest) * (a * b + dotInt rest) =
        (a * a) * (b * b) + 2 * (a * b) * dotInt rest + dotInt rest * dotInt rest := by
      have e_ab : (a * b) * (a * b) = (a * a) * (b * b) := by
        calc
          (a * b) * (a * b) = a * (b * (a * b)) := Int.mul_assoc _ _ _
          _ = a * ((a * b) * b) := by rw [Int.mul_comm b (a * b)]
          _ = a * (a * (b * b)) := by rw [Int.mul_assoc a b b]
          _ = (a * a) * (b * b) := (Int.mul_assoc a a (b * b)).symm
      have e_mid : (a * b) * dotInt rest + dotInt rest * (a * b) = 2 * (a * b) * dotInt rest := by
        rw [Int.mul_comm (dotInt rest) (a * b)]
        have h2 : 2 * (a * b) = (a * b) + (a * b) := by omega
        rw [h2, Int.add_mul]
      rw [Int.add_mul, Int.mul_add, Int.mul_add, e_ab]
      omega
    have h_rhs : (a * a + sumSqLeft rest) * (b * b + sumSqRight rest) =
        (a * a) * (b * b) + ((a * a) * sumSqRight rest + (b * b) * sumSqLeft rest) +
        sumSqLeft rest * sumSqRight rest := by
      rw [Int.add_mul, Int.mul_add, Int.mul_add, Int.mul_comm (sumSqLeft rest) (b * b)]
      omega
    rw [h_lhs, h_rhs, hlag]
    omega

theorem sumSqLeft_nonneg : ∀ (L : List (Int × Int)), 0 ≤ sumSqLeft L
  | [] => by simp [sumSqLeft]
  | (x, _) :: ps => by
    have hx := sq_nonneg x
    have hps := sumSqLeft_nonneg ps
    simp only [sumSqLeft]
    omega

/-- **Theorem 2 (Cleared-Denominator Rational Cauchy-Schwarz for Open-Cut Partial Sums):**
    If finite rational moduli `a_i / D, b_i / D` satisfy `sum a_i^2 <= A_sq` and
    `sum b_i^2 <= B_sq` (representing `||phi||^2` and `||psi||^2`), then the open-cut partial sum
    obeys `(sum a_i b_i)^2 <= A_sq * B_sq` independently of the cut truncation size `L.length`. -/
theorem open_cut_partial_sum_bounded
    (L : List (Int × Int)) (A_sq B_sq : Int)
    (hA : sumSqLeft L ≤ A_sq) (hB : sumSqRight L ≤ B_sq)
    (hB_nn : 0 ≤ B_sq) :
    dotInt L * dotInt L ≤ A_sq * B_sq := by
  have hcs := cauchy_schwarz_int_list L
  have hL_nn : 0 ≤ sumSqLeft L := sumSqLeft_nonneg L
  have h1 : sumSqLeft L * sumSqRight L ≤ sumSqLeft L * B_sq :=
    Int.mul_le_mul_of_nonneg_left hB hL_nn
  have h2 : sumSqLeft L * B_sq ≤ A_sq * B_sq :=
    Int.mul_le_mul_of_nonneg_right hA hB_nn
  exact Int.le_trans hcs (Int.le_trans h1 h2)

end OpenCutAudit
