import Init

/-! Rational tests of continuum bounds. State spaces, Fourier profiles, and
    cutoffs are abstract so importing this file does not assert their existence. -/
namespace MehlerHardy

private def cellSum (a : Nat → Rat) : Nat → Rat
  | 0 => 0
  | n + 1 => cellSum a n + a n

private theorem constant_cellSum (c : Rat) (n : Nat) :
    cellSum (fun _ => c) n = (n : Rat) * c := by
  induction n with
  | zero => simp [cellSum]
  | succ n ih => simp only [cellSum, ih, Rat.natCast_add]; grind

private theorem exists_nat_multiple_above (B c : Rat) (hc : 0 < c) :
    ∃ n : Nat, B < (n : Rat) * c := by
  let n := ((B/c).floor + 1).toNat
  have h := Rat.lt_floor_add_one (B/c)
  have hi : (B/c).floor + 1 ≤ (n : Int) := by dsimp [n]; omega
  have hr := Rat.intCast_le_intCast.mpr hi
  rw [Rat.intCast_natCast, Rat.intCast_add] at hr
  have hn : B/c < (n : Rat) := by grind
  exact ⟨n, (Rat.div_lt_iff hc).mp hn⟩

/-- A cell predicate records certified rational lower bounds on integrals
    of |exp(A x²) ψ|² on [i,i+1]. The real masses need not be rational. -/
def BoundedCellMass (cell : Nat → Rat → Prop) : Prop :=
  ∃ B : Rat, ∀ n (a : Nat → Rat),
    (∀ i, i < n → 0 ≤ a i ∧ cell i (a i)) → cellSum a n ≤ B

/-- On the positive half-line a nonzero constant weighted density is
    incompatible with finite weighted L² mass. -/
theorem uniform_cell_mass_excludes_bounded_mass {cell : Nat → Rat → Prop}
    {c : Rat} (hc : 0 < c) (hflat : ∀ i, cell i c) :
    ¬ BoundedCellMass cell := by
  rintro ⟨B, hb⟩
  obtain ⟨n, hn⟩ := exists_nat_multiple_above B c hc
  have h := hb n (fun _ => c) (fun i _ => ⟨Rat.le_of_lt hc, hflat i⟩)
  rw [constant_cellSum] at h
  exact (Rat.not_lt.mpr h) hn

/-- Scalar widths are rational; the state type may be a continuum L²
    space. The two domain predicates denote the two exponential form domains.
    A pointwiseGaussian bound permits a state-dependent finite prefactor. -/
structure OscillatorPair (V : Type) where
  zero : V
  leftDomain : V → Prop
  rightDomain : V → Prop
  zero_left : leftDomain zero
  zero_right : rightDomain zero
  fourier : V → V
  pointwiseGaussian : V → Rat → Prop
  cellMass : V → Rat → Nat → Rat → Prop

def CommonDomain {V : Type} (M : OscillatorPair V) (ψ : V) : Prop :=
  M.leftDomain ψ ∧ M.rightDomain ψ

/-- Only the two analytical inputs of the collapse argument.
    At equality the nonzero branch of the Hardy classification is a Gaussian:
    its position density after weighting has the same positive lower mass on
    each unit cell. Only this consequence of classification is needed here. -/
structure HardyAnalyticPackage {V : Type} (M : OscillatorPair V) (s u₁ u₂ : Rat) : Prop where
  mehler :
    (∀ ψ, M.leftDomain ψ →
      M.pointwiseGaussian ψ (s*u₁/2) ∧ BoundedCellMass (M.cellMass ψ (s*u₁/2))) ∧
    (∀ ψ, M.rightDomain ψ →
      M.pointwiseGaussian (M.fourier ψ) (s*u₂/2) ∧
      BoundedCellMass (M.cellMass (M.fourier ψ) (s*u₂/2)))
  hardy : ∀ ψ A B, 0 < A → 0 < B → M.pointwiseGaussian ψ A →
    M.pointwiseGaussian (M.fourier ψ) B → 1 ≤ 4*A*B →
    ψ = M.zero ∨ (4*A*B = 1 ∧ ∃ c : Rat, 0 < c ∧ ∀ i, M.cellMass ψ A i c)

/-- From the two named analytic premises, both strict supercritical and
    critical common domains equal the singleton consisting of the zero state. -/
theorem common_domain_eq_zero_of_mehler_hardy {V : Type} {M : OscillatorPair V}
    {s u₁ u₂ : Rat} (hs : 0 < s) (h₁ : 0 < u₁) (h₂ : 0 < u₂)
    (pkg : HardyAnalyticPackage M s u₁ u₂) (hc : 1 ≤ s*s*u₁*u₂) (ψ : V) :
    CommonDomain M ψ ↔ ψ = M.zero := by
  constructor
  · rintro ⟨hl, hr⟩
    obtain ⟨hp, hmass⟩ := pkg.mehler.1 ψ hl
    obtain ⟨hf, _⟩ := pkg.mehler.2 ψ hr
    have ha : 0 < s*u₁/2 := by have := Rat.mul_pos hs h₁; grind
    have hb : 0 < s*u₂/2 := by have := Rat.mul_pos hs h₂; grind
    have he : 4*(s*u₁/2)*(s*u₂/2) = s*s*u₁*u₂ := by grind
    rcases pkg.hardy ψ _ _ ha hb hp hf (he ▸ hc) with hz | ⟨_, c, hpos, hflat⟩
    · exact hz
    · exact False.elim (uniform_cell_mass_excludes_bounded_mass hpos hflat hmass)
  · rintro rfl
    exact ⟨M.zero_left, M.zero_right⟩

/-- Membership in the closure by neighborhoods, usable with actual open balls. -/
def InClosure {V : Type} (neighborhood : V → (V → Prop) → Prop)
    (D : V → Prop) (x : V) : Prop :=
  ∀ U, neighborhood x U → ∃ y, D y ∧ U y

/-- The projection maps into the closure. Separation from zero away from zero
    (satisfied in a normed space) then makes the entire projection zero. -/
theorem projection_zero_of_singleton_domain {V : Type} {z : V} {D : V → Prop}
    {near : V → (V → Prop) → Prop} {P : V → V}
    (single : ∀ x, D x ↔ x = z)
    (separates : ∀ x, x ≠ z → ∃ U, near x U ∧ ¬ U z)
    (range : ∀ x, InClosure near D (P x)) : P = fun _ => z := by
  funext x
  apply Classical.byContradiction
  intro hx
  obtain ⟨U, hU, hz⟩ := separates (P x) hx
  obtain ⟨y, hy, hUy⟩ := range x U hU
  exact hz ((single y).mp hy ▸ hUy)

/-- Epsilon definition for arbitrary ordered cutoff indices. Rational positive
    error tolerances are cofinal in the positive real tolerances. -/
def AtInfinity {I X : Type} [LE I] (ball : X → X → Rat → Prop)
    (f : I → X) (x : X) : Prop :=
  ∀ ε : Rat, 0 < ε → ∃ i₀, ∀ i, i₀ ≤ i → ball (f i) x ε

/-- The scalar observable is defined by the unit-vector identity
    R = 1 - ⟨Ω, L(L+U_cut)⁻¹Ω⟩. The field 'cutLimit' is the strong-limit
    input (C.13), not a consequence of Hardy uncertainty. L ranges over
    positive regularizers; the cutoff and L can have different index types. -/
structure ResolventData (I L V S : Type) [LE I] [Sub S] [OfNat S 0] [OfNat S 1] where
  zero : V
  vacuum : V
  project : V → V
  scaledInverse : L → V → V
  cutoffVacuum : L → I → V
  overlap : V → S
  vectorBall : V → V → Rat → Prop
  scalarBall : S → S → Rat → Prop
  inverseZero : ∀ l, scaledInverse l zero = zero
  cutLimit : ∀ l, AtInfinity vectorBall (cutoffVacuum l) (scaledInverse l (project vacuum))
  overlapBound : ∀ x ε, 0 < ε → vectorBall x zero ε → scalarBall (overlap x) 0 ε
  complementBound : ∀ a ε, 0 < ε → scalarBall a 0 ε → scalarBall (1-a) 1 ε
  oneNear : ∀ ε, 0 < ε → scalarBall 1 1 ε

def complementaryReading {I L V S : Type} [LE I] [Sub S] [OfNat S 0] [OfNat S 1]
    (r : ResolventData I L V S) (l : L) (i : I) : S :=
  1 - r.overlap (r.cutoffVacuum l i)

/-- At each fixed positive L the cutoff limit is one; the outer L-limit of
    those inner values is one. No exchange of limiting parameters is used. -/
theorem iterated_complement_of_zero_projection {I L V S : Type} [LE I] [LE L]
    [Nonempty L] [Sub S] [OfNat S 0] [OfNat S 1] (r : ResolventData I L V S)
    (h : r.project = fun _ => r.zero) :
    (∀ l, AtInfinity r.scalarBall (complementaryReading r l) 1) ∧
    AtInfinity r.scalarBall (fun _ : L => (1 : S)) 1 := by
  constructor
  · intro l ε hε
    have lim := r.cutLimit l
    rw [h, r.inverseZero] at lim
    obtain ⟨i₀, hi⟩ := lim ε hε
    exact ⟨i₀, fun i hle => r.complementBound _ _ hε (r.overlapBound _ _ hε (hi i hle))⟩
  · exact fun ε hε => ⟨Classical.choice (inferInstance : Nonempty L), fun _ _ => r.oneNear ε hε⟩

/-- For a nonnegative spectral value u the scalar behind (C.14) obeys
    the sharp L/4 bound, with equality exactly at u=L. -/
theorem scalar_resolvent_quarter_bound {u L : Rat} (hu : 0 ≤ u) (hL : 0 < L) :
    u*(L/(L+u))^2 ≤ L/4 ∧ (u*(L/(L+u))^2 = L/4 ↔ u = L) := by
  have hd : 0 < L+u := by grind
  have hm := Rat.div_mul_cancel (a := L) (Rat.ne_of_gt hd)
  have hs : 0 ≤ (L-u)*(L-u) := by
    by_cases h : 0 ≤ L-u
    · exact Rat.mul_nonneg h h
    · have h' : 0 ≤ u-L := by grind
      have := Rat.mul_nonneg h' h'
      grind
  have hrs : (L/(L+u))^2*(L+u)^2 = L*L := by
    rw [Rat.pow_succ, Rat.pow_succ (L+u)]
    grind [Rat.pow_succ]
  have hpow : 0 < (L+u)^2 := by
    have := Rat.mul_pos hd hd
    grind [Rat.pow_succ]
  have e : (L/4 - u*(L/(L+u))^2)*(L+u)^2 = L/4*((L-u)*(L-u)) := by
    calc
      _ = (L/4)*(L+u)^2 - u*((L/(L+u))^2*(L+u)^2) := by grind
      _ = _ := by rw [hrs]; grind [Rat.pow_succ]
  have hquarter : 0 < L/4 := (Rat.lt_div_iff (by decide : (0:Rat)<4)).mpr (by grind)
  have hz := Rat.mul_nonneg (Rat.le_of_lt hquarter) hs
  have hnon := Rat.le_of_mul_le_mul_right (c := (L+u)^2)
    (a := 0) (b := L/4 - u*(L/(L+u))^2) (by grind) hpow
  refine ⟨by grind, ?_⟩
  constructor
  · intro h
    have he : L/4*((L-u)*(L-u)) = 0 := by grind
    by_cases hl : L < u
    · have hg : 0 < u-L := by grind
      have hpos := Rat.mul_pos hquarter (Rat.mul_pos hg hg)
      grind
    · by_cases hr : u < L
      · have hg : 0 < L-u := by grind
        have hpos := Rat.mul_pos hquarter (Rat.mul_pos hg hg)
        grind
      · grind
  · intro heq
    subst u
    have ze : (L/4 - L*(L/(L+L))^2)*(L+L)^2 = 0 := by grind
    have he := Rat.le_of_mul_le_mul_right (c := (L+L)^2)
      (a := L/4 - L*(L/(L+L))^2) (b := 0) (by grind) hpow
    grind

end MehlerHardy
