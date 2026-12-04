-- SPDX-License-Identifier: MIT
import Init.Data.Rat.Lemmas
import Init.Grind.Ordered.Rat

/-! Exact finite-dimensional uncertainty and the bounded commutator obstruction.
-/

namespace WW

structure CQ where
  re : Rat
  im : Rat
deriving DecidableEq

abbrev Vec (n : Nat) := Fin n → CQ

def total : (n : Nat) → (Fin n → Rat) → Rat
  | 0, _ => 0
  | n+1, f => f 0 + total n (fun i => f i.succ)

private theorem total_lin (n : Nat) (a b : Rat) (f g : Fin n → Rat) :
    total n (fun i => a*f i + b*g i) = a*total n f + b*total n g := by
  induction n with
  | zero => simp [total, Rat.zero_add]
  | succ n ih =>
    simp only [total]
    rw [ih (fun i => f i.succ) (fun i => g i.succ)]
    grind

private theorem total_neg (n : Nat) (f : Fin n → Rat) :
    total n (fun i => - f i) = -total n f := by
  induction n with
  | zero => change (0 : Rat) = -0; decide
  | succ n ih => simp only [total]; rw [ih]; grind

private theorem total_nonneg (n : Nat) (f : Fin n → Rat) (h : ∀ i, 0 ≤ f i) :
    0 ≤ total n f := by
  induction n with
  | zero => exact Rat.le_refl
  | succ n ih =>
    exact Rat.add_nonneg (h 0) (ih _ (fun i => h i.succ))

def inner {n} (v w : Vec n) : CQ :=
  ⟨total n (fun i => (v i).re*(w i).re + (v i).im*(w i).im),
   total n (fun i => (v i).re*(w i).im - (v i).im*(w i).re)⟩

def sqNorm {n} (v : Vec n) := (inner v v).re

def minus {n} (v w : Vec n) : Vec n :=
  fun i => ⟨(v i).re - (w i).re, (v i).im - (w i).im⟩

/-- Self-adjointness in its sesquilinear definition, applicable to any matrix action. -/
def SelfAdjoint {n} (A : Vec n → Vec n) := ∀ v w, inner v (A w) = inner (A v) w

def comm {n} (A B : Vec n → Vec n) (v : Vec n) := minus (A (B v)) (B (A v))

private theorem inner_sub {n} (v x y : Vec n) :
    inner v (minus x y) =
    ⟨(inner v x).re - (inner v y).re, (inner v x).im - (inner v y).im⟩ := by
  apply (CQ.mk.injEq ..).mpr
  constructor <;> simp only [inner, minus]
  all_goals
    rw [show ∀ a b : Rat, a-b = 1*a + (-1)*b by intros; grind, ← total_lin]
    apply congrArg (total n)
    funext i
    grind

private theorem inner_star {n} (v w : Vec n) :
    inner w v = ⟨(inner v w).re, -(inner v w).im⟩ := by
  apply (CQ.mk.injEq ..).mpr
  constructor <;> simp only [inner]
  · apply congrArg (total n); funext i; grind
  · rw [← total_neg]; apply congrArg (total n); funext i; grind

theorem re_inner_commutator_eq_zero {n} {A B : Vec n → Vec n}
    (hA : SelfAdjoint A) (hB : SelfAdjoint B) (v : Vec n) :
    (inner v (comm A B v)).re = 0 := by
  rw [comm, inner_sub, hA v (B v), hB v (A v), inner_star (A v) (B v)]
  grind

theorem im_inner_commutator_eq {n} {A B : Vec n → Vec n}
    (hA : SelfAdjoint A) (hB : SelfAdjoint B) (v : Vec n) :
    (inner v (comm A B v)).im = 2 * (inner (A v) (B v)).im := by
  rw [comm, inner_sub, hA v (B v), hB v (A v), inner_star (A v) (B v)]
  grind

private theorem square_nonneg (r : Rat) : 0 ≤ r*r := by
  by_cases h : 0 ≤ r
  · exact Rat.mul_nonneg h h
  · have hn : 0 ≤ -r := by grind
    have := Rat.mul_nonneg hn hn
    grind

/-- Squaring the norm of w − s i v gives this nonnegative quadratic. -/
private theorem uncertainty_quadratic {n} (v w : Vec n) (s : Rat) :
    0 ≤ sqNorm w + s*s*sqNorm v - 2*s*(inner v w).im := by
  simp only [sqNorm, inner]
  induction n with
  | zero => simp [total]; grind
  | succ n ih =>
    simp only [total]
    have ht := ih (fun i => v i.succ) (fun i => w i.succ)
    have hr := square_nonneg ((w 0).re + s*(v 0).im)
    have hi := square_nonneg ((w 0).im - s*(v 0).re)
    grind

private theorem im_cauchy_schwarz {n} (v w : Vec n) :
    (inner v w).im^2 ≤ sqNorm v * sqNorm w := by
  let d := (inner v w).im
  let p := sqNorm v
  let q := sqNorm w
  change d^2 ≤ p*q
  have h (s : Rat) : 0 ≤ q + s*s*p - 2*s*d := uncertainty_quadratic v w s
  have hp : 0 ≤ p := uncertainty_quadratic w v 0 |> fun e => by dsimp [p]; grind
  by_cases hz : p = 0
  · by_cases hd : d = 0
    · simp [hz, hd, Rat.pow_succ]
    · have e := h ((q+1)/d)
      have he := Rat.div_mul_cancel (a := q+1) hd
      have hq := h 0
      rw [hz, Rat.mul_zero, Rat.add_zero, Rat.mul_assoc, he] at e
      grind
  · have he := Rat.div_mul_cancel (a := d) hz
    have hq := Rat.mul_nonneg (h (d/p)) hp
    have poly (x : Rat) : (q+x*x*p-2*x*d)*p = q*p+(x*p)*(x*p)-2*(x*p)*d := by grind
    rw [poly, he] at hq
    grind

theorem uncertainty_bounds {n} {A B : Vec n → Vec n} (hA : SelfAdjoint A)
    (hB : SelfAdjoint B) (v : Vec n) :
    (inner v (comm A B v)).im^2 ≤ 4*sqNorm (A v)*sqNorm (B v) ∧
    (inner v (comm A B v)).im.abs ≤ sqNorm (A v) + sqNorm (B v) := by
  rw [im_inner_commutator_eq hA hB]
  have h := im_cauchy_schwarz (A v) (B v)
  have h₁ := uncertainty_quadratic (A v) (B v) 1
  have h₂ := uncertainty_quadratic (A v) (B v) (-1)
  by_cases hs : 0 ≤ 2 * (inner (A v) (B v)).im
  · rw [Rat.abs_of_nonneg hs]; grind
  · rw [Rat.abs_of_nonpos (by grind)]; grind


def pauliX (v : Vec 2) : Vec 2 := fun i => if i = 0 then v 1 else v 0

def pauliY (v : Vec 2) : Vec 2 := fun i =>
  if i = 0 then ⟨(v 1).im, -(v 1).re⟩ else ⟨-(v 0).im, (v 0).re⟩

def spinUp : Vec 2 := fun i => if i = 0 then ⟨1,0⟩ else ⟨0,0⟩

private theorem inner_two (v w : Vec 2) : inner v w =
    ⟨(v 0).re*(w 0).re + (v 0).im*(w 0).im +
      ((v 1).re*(w 1).re + (v 1).im*(w 1).im + 0),
     (v 0).re*(w 0).im - (v 0).im*(w 0).re +
      ((v 1).re*(w 1).im - (v 1).im*(w 1).re + 0)⟩ := rfl

private theorem px0 (v : Vec 2) : pauliX v 0 = v 1 := rfl
private theorem px1 (v : Vec 2) : pauliX v 1 = v 0 := rfl
private theorem py0 (v : Vec 2) : pauliY v 0 = ⟨(v 1).im, -(v 1).re⟩ := rfl
private theorem py1 (v : Vec 2) : pauliY v 1 = ⟨-(v 0).im, (v 0).re⟩ := rfl

theorem pauli_selfAdjoint : SelfAdjoint pauliX ∧ SelfAdjoint pauliY := by
  constructor <;> intro v w
  · simp only [inner_two, px0, px1, CQ.mk.injEq]; grind
  · simp only [inner_two, py0, py1, CQ.mk.injEq]; grind

theorem pauli_sharpness :
    (inner spinUp (comm pauliX pauliY spinUp)).im = 2 ∧
    sqNorm (pauliX spinUp) = 1 ∧ sqNorm (pauliY spinUp) = 1 := by
  rw [im_inner_commutator_eq pauli_selfAdjoint.1 pauli_selfAdjoint.2]
  simp only [sqNorm, inner_two, px0, px1, py0, py1,
    show spinUp 0 = ⟨1,0⟩ by rfl, show spinUp 1 = ⟨0,0⟩ by rfl]
  grind

abbrev Matrix (n : Nat) := Fin n → Fin n → CQ

def cmul (x y : CQ) : CQ := ⟨x.re*y.re-x.im*y.im, x.re*y.im+x.im*y.re⟩

def matrixMul {n} (A B : Matrix n) : Matrix n := fun i j =>
  ⟨total n (fun k => (cmul (A i k) (B k j)).re),
   total n (fun k => (cmul (A i k) (B k j)).im)⟩

def matrixComm {n} (A B : Matrix n) : Matrix n := fun i => minus (matrixMul A B i) (matrixMul B A i)

def trace {n} (A : Matrix n) : CQ :=
  ⟨total n (fun i => (A i i).re), total n (fun i => (A i i).im)⟩

private theorem total_add (n : Nat) (f g : Fin n → Rat) :
    total n (fun i => f i + g i) = total n f + total n g := by
  simpa only [Rat.one_mul] using total_lin n 1 1 f g

private theorem swap_total (m n : Nat) (f : Fin m → Fin n → Rat) :
    total m (fun i => total n (f i)) = total n (fun j => total m (fun i => f i j)) := by
  induction m with
  | zero =>
    simp only [total]
    induction n with
    | zero => rfl
    | succ n ih => simp [total, Rat.zero_add, ← ih (fun i j => f i j.succ)]
  | succ m ih =>
    simp only [total]
    rw [total_add, ih]

private theorem total_sub (n : Nat) (f g : Fin n → Rat) :
    total n (fun i => f i - g i) = total n f - total n g := by
  induction n with
  | zero => simp only [total]; grind
  | succ n ih =>
    simp only [total]
    rw [ih]
    grind

theorem trace_commutator_zero {n} (A B : Matrix n) : trace (matrixComm A B) = ⟨0,0⟩ := by
  apply (CQ.mk.injEq ..).mpr
  constructor <;> simp only [matrixComm, matrixMul, minus, total_sub]
  all_goals
    rw [swap_total]
    apply (show ∀ a b : Rat, a=b → a-b=0 by intros; grind) _ _
    apply congrArg (total n)
    funext i
    apply congrArg (total n)
    funext j
    simp only [cmul]
    grind

def scalarIdentity (n : Nat) (c : CQ) : Matrix n := fun i j => if i = j then c else ⟨0,0⟩

private theorem total_const (n : Nat) (r : Rat) : total n (fun _ => r) = (n : Rat)*r := by
  induction n with
  | zero => simp [total]
  | succ n ih => simp only [total, ih, Rat.natCast_add, Rat.natCast_ofNat]; grind

theorem finite_scalar_zero {n} (hn : 1 ≤ n) {A B : Matrix n} {c : CQ}
    (h : matrixComm A B = scalarIdentity n c) : c = ⟨0,0⟩ := by
  have ht := trace_commutator_zero A B
  rw [h] at ht
  have hn' : (0 : Rat) < (n : Rat) := Rat.natCast_pos.mpr (by omega)
  cases c with
  | mk x y =>
    simp only [trace, scalarIdentity, total_const, CQ.mk.injEq] at *
    obtain ⟨hx, hy⟩ := ht
    rw [Rat.mul_eq_zero] at hx hy
    grind

open Lean.Grind

/-- A rational-valued algebra seminorm with positive unit. These laws suffice
even without completeness or definiteness away from the unit. -/
structure NormedAlg (D : Type) [Ring D] where
  scale : Rat → D → D
  scale_add : ∀ a b x, scale (a+b) x = scale a x + scale b x
  scale_left : ∀ a x y, (scale a x)*y = scale a (x*y)
  scale_right : ∀ a x y, x*(scale a y) = scale a (x*y)
  neg_one : ∀ x, scale (-1) x = -x
  norm : D → Rat
  nonneg : ∀ x, 0 ≤ norm x
  unit_pos : 0 < norm 1
  triangle : ∀ x y, norm (x+y) ≤ norm x + norm y
  product : ∀ x y, norm (x*y) ≤ norm x * norm y
  homogeneous : ∀ a x, norm (scale a x) = a.abs * norm x

private theorem leibniz {D : Type} [Ring D] (x y z : D) :
    x*(y*z)-(y*z)*x = (x*y-y*x)*z + y*(x*z-z*x) := by
  grind

theorem commutator_power {D : Type} [Ring D] (S : NormedAlg D) (x y : D) (a : Rat)
    (h : x*y-y*x = S.scale a 1) (k : Nat) :
    x*y^(k+1)-y^(k+1)*x = S.scale (((k:Rat)+1)*a) (y^k) := by
  induction k with
  | zero =>
    simp only [Semiring.pow_succ, Semiring.pow_zero, Semiring.one_mul, show ((0:Nat):Rat) = 0 by rfl,
      Rat.zero_add, h]
  | succ k ih =>
    rw [Semiring.pow_succ y (k+1), leibniz, ih, h, S.scale_left, S.scale_right,
      Semiring.mul_one, ← Semiring.pow_succ, ← S.scale_add]
    congr 2
    simp only [Rat.natCast_add, Rat.natCast_ofNat]
    grind

private theorem norm_comm {D : Type} [Ring D] (S : NormedAlg D) (x z : D) :
    S.norm (x*z-z*x) ≤ 2*S.norm x*S.norm z := by
  rw [Ring.sub_eq_add_neg, ← S.neg_one]
  have h := S.triangle (x*z) (S.scale (-1) (z*x))
  rw [S.homogeneous, Rat.abs_of_nonpos (show (-1 : Rat) ≤ 0 by decide)] at h
  have h₁ := S.product x z
  have h₂ := S.product z x
  grind

private theorem power_estimate {D : Type} [Ring D] (S : NormedAlg D) (x y : D) (a : Rat)
    (h : x*y-y*x = S.scale a 1) (k : Nat) :
    ((k:Rat)+1)*a.abs*S.norm (y^k) ≤ 2*S.norm x*S.norm (y^(k+1)) := by
  have hc := norm_comm S x (y^(k+1))
  rw [commutator_power S x y a h, S.homogeneous] at hc
  have hk := Rat.natCast_nonneg (a := k)
  have hk' : 0 ≤ (k:Rat)+1 := by grind
  by_cases ha : 0 ≤ a
  · rw [Rat.abs_of_nonneg (Rat.mul_nonneg hk' ha)] at hc
    rwa [Rat.abs_of_nonneg ha]
  · have ha' : a ≤ 0 := by grind
    have hn : 0 ≤ -a := by grind
    have hn' := Rat.mul_nonneg hk' hn
    rw [Rat.abs_of_nonpos (by grind)] at hc
    rw [Rat.abs_of_nonpos ha']
    grind

theorem power_norm_inequality {D : Type} [Ring D] (S : NormedAlg D) (x y : D) (a : Rat)
    (h : x*y-y*x = S.scale a 1) (k : Nat) :
    ((k:Rat)+1)*a.abs*S.norm (y^k) ≤ 2*S.norm x*S.norm y*S.norm (y^k) := by
  have h₁ := power_estimate S x y a h k
  rw [Semiring.pow_succ] at h₁
  have hn := S.nonneg x
  have h₂ := Rat.mul_le_mul_of_nonneg_left (S.product (y^k) y) (show 0 ≤ 2*S.norm x by grind)
  grind

private theorem powers_positive {D : Type} [Ring D] (S : NormedAlg D) (x y : D) (a : Rat)
    (h : x*y-y*x = S.scale a 1) (ha : a ≠ 0) (k : Nat) : 0 < S.norm (y^k) := by
  induction k with
  | zero => rw [Semiring.pow_zero]; exact S.unit_pos
  | succ k ih =>
    have h₁ := power_estimate S x y a h k
    have hk := Rat.natCast_nonneg (a := k)
    have h₂ := Rat.mul_pos (Rat.mul_pos (show 0 < (k:Rat)+1 by grind) (Rat.abs_pos_iff.mpr ha)) ih
    have hn := S.nonneg (y^(k+1))
    apply Classical.byContradiction
    intro neg
    have hz : S.norm (y^(k+1)) = 0 := by grind
    rw [hz, Rat.mul_zero] at h₁
    grind

theorem wielandt_wintner {D : Type} [Ring D] (S : NormedAlg D) (x y : D) (a : Rat)
    (h : x*y-y*x = S.scale a 1) : a = 0 := by
  apply Classical.byContradiction
  intro ha
  let q := 2*S.norm x*S.norm y / a.abs
  let k := (q.floor+1).toNat
  have hk : q < (k:Rat) := by
    have e := Rat.lt_floor_add_one q
    have ei : q.floor+1 ≤ (k:Int) := by dsimp [k]; omega
    have hr := Rat.intCast_le_intCast.mpr ei
    rw [Rat.intCast_natCast] at hr
    grind
  have ha' := Rat.abs_pos_iff.mpr ha
  have he := Rat.div_lt_iff ha' |>.mp hk
  have hb := power_norm_inequality S x y a h k
  have hp := powers_positive S x y a h ha k
  have hc := Rat.le_of_mul_le_mul_right hb hp
  grind

/-- Finite-support coefficient representation of a formal polynomial over Q. -/
structure Polynomial where
  coeff : Nat → Rat
  finite : ∃ N, ∀ i, N ≤ i → coeff i = 0

def timesX (p : Polynomial) : Polynomial where
  coeff := fun i => match i with
    | 0 => 0
    | k+1 => p.coeff k
  finite := by
    obtain ⟨N, h⟩ := p.finite
    refine ⟨N+1, ?_⟩
    intro i hi
    cases i with
    | zero => omega
    | succ k => exact h k (by omega)

def derivative (p : Polynomial) : Polynomial where
  coeff := fun i => ((i:Rat)+1) * p.coeff (i+1)
  finite := by
    obtain ⟨N, h⟩ := p.finite
    refine ⟨N, ?_⟩
    intro i hi
    rw [h (i+1) (by omega), Rat.mul_zero]

theorem polynomial_commutator (p : Polynomial) (k : Nat) :
    (derivative (timesX p)).coeff k - (timesX (derivative p)).coeff k = p.coeff k := by
  cases k with
  | zero => simp only [timesX, derivative, show ((0:Nat):Rat) = 0 by rfl]; grind
  | succ k => simp only [timesX, derivative, Rat.natCast_add, Rat.natCast_ofNat]; grind

private theorem abs_cases (x : Rat) :
    (0 ≤ x ∧ x.abs = x) ∨ (x ≤ 0 ∧ x.abs = -x) := by
  by_cases hx : 0 ≤ x
  · exact Or.inl ⟨hx, Rat.abs_of_nonneg hx⟩
  · have hx' : x ≤ 0 := by grind
    exact Or.inr ⟨hx', Rat.abs_of_nonpos hx'⟩

private theorem abs_product (x y : Rat) : (x*y).abs = x.abs*y.abs := by
  rcases abs_cases x with ⟨hx, ex⟩ | ⟨hx, ex⟩ <;>
    rcases abs_cases y with ⟨hy, ey⟩ | ⟨hy, ey⟩ <;> rw [ex, ey]
  · rw [Rat.abs_of_nonneg (Rat.mul_nonneg hx hy)]
  · have := Rat.mul_nonneg hx (show 0 ≤ -y by grind)
    rw [Rat.abs_of_nonpos (by grind)]; grind
  · have := Rat.mul_nonneg (show 0 ≤ -x by grind) hy
    rw [Rat.abs_of_nonpos (by grind)]; grind
  · have := Rat.mul_nonneg (show 0 ≤ -x by grind) (show 0 ≤ -y by grind)
    rw [Rat.abs_of_nonneg (by grind)]; grind

/-- The rational field with its ordinary absolute value. -/
def rationalNormedAlg : NormedAlg Rat where
  scale := fun a x => a*x
  scale_add := by intros; grind
  scale_left := by intros; grind
  scale_right := by intros; grind
  neg_one := by intros; grind
  norm := Rat.abs
  nonneg := fun _ => Rat.abs_nonneg
  unit_pos := by rw [Rat.abs_of_nonneg (by decide)]; decide
  triangle := by
    intro x y
    rcases abs_cases x with ⟨_, _⟩ | ⟨_, _⟩ <;>
      rcases abs_cases y with ⟨_, _⟩ | ⟨_, _⟩ <;>
      rcases abs_cases (x+y) with ⟨_, _⟩ | ⟨_, _⟩ <;> grind
  product := by intro x y; rw [abs_product]; exact Rat.le_refl
  homogeneous := abs_product

theorem rational_zero_commutator (x y : Rat) :
    x*y-y*x = rationalNormedAlg.scale 0 1 := by change _ = 0*1; grind

def constantOne : Polynomial where
  coeff := fun i => if i = 0 then 1 else 0
  finite := ⟨1, fun i hi => by simp [show i ≠ 0 by omega]⟩

theorem polynomial_unit_witness :
    (derivative (timesX constantOne)).coeff 0 - (timesX (derivative constantOne)).coeff 0 = 1 :=
  polynomial_commutator constantOne 0

/-- Canonical natural scalar in a ring, without a separate cast instance. -/
def natural {D : Type} [Semiring D] (n : Nat) : D := Semiring.natCast.natCast n

private theorem natural_next {D : Type} [Semiring D] (n : Nat) :
    natural (D := D) (n+1) = natural n + 1 := Semiring.natCast_succ n

/-- For a unit commutator the power identity uses only natural scalars. -/
theorem unit_commutator_power {D : Type} [Ring D] (x y : D) (h : x*y-y*x = 1) (k : Nat) :
    x*y^(k+1)-y^(k+1)*x = natural (k+1)*y^k := by
  induction k with
  | zero => simp only [Semiring.pow_succ, Semiring.pow_zero, Semiring.one_mul, Semiring.mul_one, h]
            exact Semiring.natCast_one.symm
  | succ k ih =>
    rw [Semiring.pow_succ y (k+1), leibniz, ih, h, natural_next (k+1)]
    rw [Semiring.mul_one, Semiring.mul_assoc, ← Semiring.pow_succ]
    grind

/-- Norm laws needed for a real- or ordered-ring-valued operator norm. Only
homogeneity by nonnegative integral scalars enters the unit case. -/
structure OrderedNorm (D K : Type) [Ring D] [CommRing K] [LE K] [LT K] where
  norm : D → K
  nonneg : ∀ z, 0 ≤ norm z
  unit_pos : 0 < norm 1
  triangle : ∀ v w, norm (v+w) ≤ norm v + norm w
  neg_norm : ∀ v, norm (-v) = norm v
  product : ∀ v w, norm (v*w) ≤ norm v * norm w
  homogeneous : ∀ n v, norm (natural n*v) = natural n * norm v
  archimedean : ∀ b : K, ∃ k : Nat, b < natural k

section

variable {D K : Type} [Ring D] [CommRing K] [LE K] [LT K]
variable [Std.IsLinearOrder K] [Std.LawfulOrderLT K] [OrderedRing K]

theorem unit_commutator_impossible (S : OrderedNorm D K) (x y : D) : x*y-y*x ≠ 1 := by
  intro h
  have est (k : Nat) : natural (k+1)*S.norm (y^k) ≤ 2*S.norm x*S.norm (y^(k+1)) := by
    have ht := S.triangle (x*y^(k+1)) (-(y^(k+1)*x))
    rw [S.neg_norm, ← Ring.sub_eq_add_neg, unit_commutator_power x y h, S.homogeneous] at ht
    have hu := S.product x (y^(k+1))
    have hv := S.product (y^(k+1)) x
    grind
  have positive (k : Nat) : 0 < S.norm (y^k) := by
    induction k with
    | zero => rw [Semiring.pow_zero]; exact S.unit_pos
    | succ k ih =>
      have he := est k
      have hk : 0 < natural (D := K) (k+1) := OrderedRing.pos_natCast_of_pos _ (by omega)
      have hp := OrderedRing.mul_lt_mul_of_pos_right hk ih
      have hz := S.nonneg (y^(k+1))
      apply Classical.byContradiction
      intro hn
      have hn' : S.norm (y^(k+1)) = 0 := by grind
      rw [hn', Semiring.mul_zero] at he
      grind
  obtain ⟨k,hk⟩ := S.archimedean (2*S.norm x*S.norm y)
  have he := est k
  have hp := positive k
  have ht := S.product (y^k) y
  have hn := S.nonneg x
  have h₂ := OrderedRing.mul_le_mul_of_nonneg_left ht (show 0 ≤ 2*S.norm x by grind)
  have h₃ := OrderedRing.mul_lt_mul_of_pos_right hk hp
  rw [Semiring.pow_succ] at he
  rw [natural_next] at he
  grind

/-- If a central element c is invertible with inverse b, then [x,y]=c
would make [b x,y] the unit, impossible for any Archimedean norm. -/
theorem central_unit_commutator_impossible (S : OrderedNorm D K) (x y c b : D)
    (hc : ∀ z, c*z=z*c) (hbc : b*c=1) (hcb : c*b=1) : x*y-y*x ≠ c := by
  intro h
  have hy : b*y=y*b := calc
    b*y = b*(y*c)*b := by rw [Semiring.mul_assoc b, Semiring.mul_assoc y, hcb, Semiring.mul_one]
    _ = y*b := by rw [← hc y, ← Semiring.mul_assoc b c y, hbc, Semiring.one_mul]
  apply unit_commutator_impossible S (b*x) y
  calc
    (b*x)*y-y*(b*x) = b*(x*y-y*x) := by
      rw [Semiring.mul_assoc b x y, ← Semiring.mul_assoc y b x, ← hy, Semiring.mul_assoc b y x]
      grind
    _ = 1 := by rw [h, hbc]

end

/-- Rational absolute value instantiates the same ordered-norm interface. -/
def rationalOrderedNorm : OrderedNorm Rat Rat where
  norm := Rat.abs
  nonneg := rationalNormedAlg.nonneg
  unit_pos := rationalNormedAlg.unit_pos
  triangle := rationalNormedAlg.triangle
  neg_norm := fun _ => Rat.abs_neg
  product := rationalNormedAlg.product
  homogeneous := by
    intro n v
    rw [abs_product, Rat.abs_of_nonneg (show 0 ≤ natural (D := Rat) n from Rat.natCast_nonneg)]
  archimedean := by
    intro b
    refine ⟨b.floor.toNat+1, ?_⟩
    change b < ((b.floor.toNat + 1 : Nat) : Rat)
    rw [← Rat.intCast_natCast, ← Rat.floor_lt_iff]
    omega

/-- The three free entries of an upper triangular rational 2 × 2 matrix. -/
structure Triangular where
  leftDiag : Rat
  upper : Rat
  rightDiag : Rat

namespace Triangular

private theorem eq_entries {x y : Triangular} (hl : x.leftDiag = y.leftDiag)
    (hu : x.upper = y.upper) (hr : x.rightDiag = y.rightDiag) : x = y := by
  cases x; cases y; grind

def diag (r : Rat) : Triangular := ⟨r, 0, r⟩
def scale (r : Rat) (x : Triangular) : Triangular :=
  ⟨r*x.leftDiag, r*x.upper, r*x.rightDiag⟩

instance : Add Triangular := ⟨fun x y =>
  ⟨x.leftDiag+y.leftDiag, x.upper+y.upper, x.rightDiag+y.rightDiag⟩⟩

instance : Neg Triangular := ⟨scale (-1)⟩

instance : Sub Triangular := ⟨fun x y => x + -y⟩

instance : Mul Triangular := ⟨fun x y =>
  ⟨x.leftDiag*y.leftDiag, x.leftDiag*y.upper+x.upper*y.rightDiag, x.rightDiag*y.rightDiag⟩⟩

@[simp] private theorem add_leftDiag (x y : Triangular) : (x+y).leftDiag = x.leftDiag + y.leftDiag := rfl
@[simp] private theorem add_upper (x y : Triangular) : (x+y).upper = x.upper + y.upper := rfl
@[simp] private theorem add_rightDiag (x y : Triangular) : (x+y).rightDiag = x.rightDiag + y.rightDiag := rfl
@[simp] private theorem mul_leftDiag (x y : Triangular) : (x*y).leftDiag = x.leftDiag * y.leftDiag := rfl
@[simp] private theorem mul_upper (x y : Triangular) : (x*y).upper = x.leftDiag*y.upper + x.upper*y.rightDiag := rfl
@[simp] private theorem mul_rightDiag (x y : Triangular) : (x*y).rightDiag = x.rightDiag * y.rightDiag := rfl
@[simp] private theorem neg_leftDiag (x : Triangular) : (-x).leftDiag = (-1)*x.leftDiag := rfl
@[simp] private theorem neg_upper (x : Triangular) : (-x).upper = (-1)*x.upper := rfl
@[simp] private theorem neg_rightDiag (x : Triangular) : (-x).rightDiag = (-1)*x.rightDiag := rfl
@[simp] private theorem scale_leftDiag (r : Rat) (x : Triangular) : (scale r x).leftDiag = r*x.leftDiag := rfl
@[simp] private theorem scale_upper (r : Rat) (x : Triangular) : (scale r x).upper = r*x.upper := rfl
@[simp] private theorem scale_rightDiag (r : Rat) (x : Triangular) : (scale r x).rightDiag = r*x.rightDiag := rfl
@[simp] private theorem diag_leftDiag (r : Rat) : (diag r).leftDiag = r := rfl
@[simp] private theorem diag_upper (r : Rat) : (diag r).upper = 0 := rfl
@[simp] private theorem diag_rightDiag (r : Rat) : (diag r).rightDiag = r := rfl

private def power (x : Triangular) : Nat → Triangular
  | 0 => diag 1
  | k+1 => power x k * x

instance : Ring Triangular where
  natCast := ⟨fun n => diag (n : Rat)⟩
  ofNat := fun n => ⟨diag (n : Rat)⟩
  nsmul := ⟨fun n => scale (n : Rat)⟩
  npow := ⟨power⟩
  intCast := ⟨fun i => diag (i : Rat)⟩
  zsmul := ⟨fun i => scale (i : Rat)⟩
  add_zero := by intros; apply eq_entries <;> simp <;> grind
  add_comm := by intros; apply eq_entries <;> simp <;> grind
  add_assoc := by intros; apply eq_entries <;> simp <;> grind
  mul_assoc := by intros; apply eq_entries <;> simp <;> grind
  mul_one := by intros; apply eq_entries <;> simp <;> grind
  one_mul := by intros; apply eq_entries <;> simp <;> grind
  left_distrib := by intros; apply eq_entries <;> simp <;> grind
  right_distrib := by intros; apply eq_entries <;> simp <;> grind
  zero_mul := by intros; apply eq_entries <;> simp <;> grind
  mul_zero := by intros; apply eq_entries <;> simp <;> grind
  pow_zero := by intro x; rfl
  pow_succ := by intros; rfl
  ofNat_succ := by
    intro n
    change diag ((n+1:Nat):Rat) = diag (n:Rat) + diag 1
    apply eq_entries <;> simp <;> grind
  nsmul_eq_natCast_mul := by
    intro n x
    change scale (n:Rat) x = diag (n:Rat) * x
    apply eq_entries <;> simp <;> grind
  neg_add_cancel := by intro x; change -x + x = diag 0; apply eq_entries <;> simp <;> grind
  sub_eq_add_neg := by intros; rfl
  neg_zsmul := by
    intro i x
    change scale ((-i:Int):Rat) x = -(scale (i:Rat) x)
    apply eq_entries <;> simp <;> grind
  intCast_neg := by
    intro i
    change diag ((-i:Int):Rat) = -diag (i:Rat)
    apply eq_entries <;> simp <;> grind

def entryNorm (x : Triangular) : Rat := x.leftDiag.abs + x.upper.abs + x.rightDiag.abs

private theorem abs_triangle (a b : Rat) : (a+b).abs ≤ a.abs+b.abs := rationalNormedAlg.triangle a b

/-- Entrywise one-norm. Submultiplicativity follows by the scalar triangle
inequality in the upper entry and the nonnegative cross terms. -/
def normed : NormedAlg Triangular where
  scale := scale
  scale_add := by intros; apply eq_entries <;> simp <;> grind
  scale_left := by intros; apply eq_entries <;> simp <;> grind
  scale_right := by intros; apply eq_entries <;> simp <;> grind
  neg_one := by intros; rfl
  norm := entryNorm
  nonneg := by intro x; exact Rat.add_nonneg (Rat.add_nonneg Rat.abs_nonneg Rat.abs_nonneg) Rat.abs_nonneg
  unit_pos := by change 0 < (1:Rat).abs+0+1; have h := Rat.abs_nonneg (x := 1); grind
  triangle := by
    intro x y
    have hl := abs_triangle x.leftDiag y.leftDiag
    have hu := abs_triangle x.upper y.upper
    have hr := abs_triangle x.rightDiag y.rightDiag
    simp [entryNorm]
    grind
  product := by
    intro x y
    have h := abs_triangle (x.leftDiag*y.upper) (x.upper*y.rightDiag)
    simp [entryNorm]
    simp only [abs_product] at h ⊢
    have cross (a b : Rat) : 0 ≤ a.abs*b.abs := Rat.mul_nonneg Rat.abs_nonneg Rat.abs_nonneg
    have h₁ := cross x.leftDiag y.rightDiag
    have h₂ := cross x.upper y.leftDiag
    have h₃ := cross x.upper y.upper
    have h₄ := cross x.rightDiag y.leftDiag
    have h₅ := cross x.rightDiag y.upper
    grind
  homogeneous := by
    intro r x
    simp only [entryNorm, scale_leftDiag, scale_upper, scale_rightDiag]
    simp only [abs_product]
    grind

def diagonalUnit : Triangular := ⟨1, 0, 0⟩
def upperUnit : Triangular := ⟨0, 1, 0⟩

/-- E₁₁ E₁₂ = E₁₂ and E₁₂ E₁₁ = 0. The commutator has norm one. -/
theorem matrix_units_do_not_commute :
    diagonalUnit*upperUnit = upperUnit ∧ upperUnit*diagonalUnit = 0 ∧
    diagonalUnit*upperUnit ≠ upperUnit*diagonalUnit ∧
    normed.norm (diagonalUnit*upperUnit - upperUnit*diagonalUnit) = 1 := by
  have h₁ : diagonalUnit*upperUnit = upperUnit := by
    apply eq_entries <;> simp [diagonalUnit, upperUnit] <;> grind
  have h₂ : upperUnit*diagonalUnit = 0 := by
    change upperUnit*diagonalUnit = diag 0
    apply eq_entries <;> simp [diagonalUnit, upperUnit] <;> grind
  refine ⟨h₁, h₂, ?_, ?_⟩
  · rw [h₁, h₂]
    intro hz
    have hf : (1:Rat) = 0 := congrArg Triangular.upper hz
    grind
  rw [h₁, h₂, Ring.sub_eq_add_neg]
  have hz : upperUnit + -0 = upperUnit := by grind
  rw [hz]
  change (0:Rat).abs+(1:Rat).abs+(0:Rat).abs=1
  rw [Rat.abs_zero, Rat.abs_of_nonneg (by decide)]
  grind

/-- The bounded-scalar obstruction inside this noncommutative algebra. -/
theorem scalar_commutator_zero (x y : Triangular) (a : Rat) (h : x*y-y*x = normed.scale a 1) : a=0 :=
  wielandt_wintner normed x y a h

end Triangular

end WW
