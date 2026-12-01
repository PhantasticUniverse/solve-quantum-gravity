import Wallis

/-!
Formal Cauchy square of the squeezed-vacuum coefficients. The finite
antidiagonal in degree n contains the pairs (0,n), (1,n−1), …, (n,0).
No convergence or evaluation of a real infinite series is used.
-/

namespace MehlerHardy

/-- Sum of the products of the coefficients on an antidiagonal, starting
at (i,j) and ending at (i+j,0). -/
def cauchySlice (a b : Nat → Rat) (i : Nat) : Nat → Rat
  | 0 => a i * b 0
  | j+1 => a i * b (j+1) + cauchySlice a b (i+1) j

/-- The coefficient of degree n of the formal product of two sequences. -/
def cauchyCoefficient (a b : Nat → Rat) (n : Nat) : Rat := cauchySlice a b 0 n

private theorem wallis_balance (i j : Nat) :
    ((i : Rat)+j+1)*wallisWeight i*wallisWeight j =
      ((i : Rat)+1)*wallisWeight (i+1)*wallisWeight j +
      ((j : Rat)+1)*wallisWeight i*wallisWeight (j+1) := by
  have step (k : Nat) : wallisWeight (k+1) * (2*(k : Rat)+2) =
      wallisWeight k * (2*(k : Rat)+1) := by
    have hk := Rat.natCast_nonneg (a := k)
    exact Rat.div_mul_cancel (by grind)
  have a := step i
  have b := step j
  grind

/-- Multiplying the difference of adjacent antidiagonal slices by their
degree makes all interior terms cancel, leaving one boundary contribution. -/
private theorem adjacent_slices (i j : Nat) :
    ((i : Rat)+j+1) *
      (cauchySlice wallisWeight wallisWeight i (j+1) -
       cauchySlice wallisWeight wallisWeight i j) =
      (i : Rat)*wallisWeight i*wallisWeight (j+1) := by
  induction j generalizing i with
  | zero =>
    have a := wallis_balance i 0
    simp only [Nat.zero_add, Rat.natCast_ofNat, cauchySlice]
    grind
  | succ j ih =>
    have a := wallis_balance i (j+1)
    have b := ih (i+1)
    simp only [Rat.natCast_add, Rat.natCast_ofNat] at a b ⊢
    simp only [cauchySlice] at b ⊢
    grind

/-- Every Cauchy-square coefficient equals one. This is the coefficientwise
identity (Σ bₙXⁿ)² = Σ Xⁿ, i.e. the geometric series 1/(1-X). -/
theorem wallis_cauchy_square_one (n : Nat) :
    cauchyCoefficient wallisWeight wallisWeight n = 1 := by
  unfold cauchyCoefficient
  induction n with
  | zero => simp [cauchySlice, wallisWeight]
  | succ n ih =>
    have a := adjacent_slices 0 n
    have hn := Rat.natCast_nonneg (a := n)
    have hpos : (n : Rat)+1 ≠ 0 := by grind
    have hprod : ((n : Rat)+1) *
        (cauchySlice wallisWeight wallisWeight 0 (n+1) - 1) = 0 := by
      simp only [Rat.natCast_ofNat, Rat.zero_add, Rat.zero_mul] at a
      grind
    rcases Rat.mul_eq_zero.mp hprod with h | h
    · contradiction
    · grind

/-- At unit gain E*d = 1, the squared normalization with d = tanh δ
satisfies E sech² δ = E - E⁻¹. The hyperbolic identity sech² δ = 1-d²
supplies the analytic interpretation. -/
theorem unit_gain_squared_normalization (E d : Rat) (h : E*d = 1) :
    E*(1-d*d) = E-1/E := by
  have hn : E ≠ 0 := by
    intro hn
    rw [hn, Rat.zero_mul] at h
    contradiction
  have inv := Rat.div_mul_cancel (a := (1 : Rat)) hn
  grind

end MehlerHardy
