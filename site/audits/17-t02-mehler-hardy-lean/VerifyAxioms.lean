import SqueezeIntervals
import Wallis
import KernelOrdering
import HardyReduction
import CutoffDiagnostics
import SpectralDiagnostics
import GeneratingSeries

/-! Composition of the spectral series, the interval theorem and the two
analytic inputs. Kernel axiom reports for these declarations can be obtained
with `#print axioms` through standard input as described in PROOF.md. -/
namespace MehlerHardy

/-- A normalized Gaussian energy series, dropping the positive common factor
    exp(w/2) / cosh(δ) which does not affect boundedness of its prefixes. -/
def BoundedGaussianEnergy (u a b : Rat) : Prop :=
  ∃ B : Rat, ∀ n, wallisWeightedSum (((1+u)/(1-u)*squeezeTilt a b)^2) n ≤ B

/-- The central-binomial series is bounded exactly on the open thermal band. -/
theorem boundedGaussianEnergy_iff {u a b : Rat} (hu : 0 < u) (hu' : u < 1) :
    BoundedGaussianEnergy u a b ↔ thermalFits u a b := by
  have sq (x : Rat) : 0 ≤ x^2 := by
    by_cases hx : 0 ≤ x
    · have := Rat.mul_nonneg hx hx
      grind [Rat.pow_succ]
    · have hn : 0 ≤ -x := by grind
      have := Rat.mul_nonneg hn hn
      grind [Rat.pow_succ]
  exact (wallis_weighted_prefixes_bounded_iff (sq _)).trans
    (thermalFits_iff_gain_sq_lt_one hu hu').symm

/-- A single rational squeeze gives finite normalized spectral expectations
    for both oscillators exactly below the product threshold. -/
theorem exists_bounded_squeezed_expectations_iff {s u₁ u₂ : Rat}
    (hs : 1 ≤ s) (h₁ : 0 < u₁) (h₁Upper : u₁ < 1) (h₂ : 0 < u₂) (h₂Upper : u₂ < 1) :
    (∃ t : Rat, -1 < t ∧ t < 1 ∧ BoundedGaussianEnergy u₁ s (cayleyWidth t) ∧
      BoundedGaussianEnergy u₂ (s*cayleyWidth t) 1) ↔ s*s*u₁*u₂ < 1 := by
  simp only [boundedGaussianEnergy_iff h₁ h₁Upper, boundedGaussianEnergy_iff h₂ h₂Upper]
  exact exists_thermal_squeeze_iff hs h₁ h₁Upper h₂ h₂Upper

/-- Interface for realizing the two independent number expansions in a common
    Hilbert state. This premise is needed only to interpret the subcritical
    spectral witness in that state space. -/
structure GaussianSpectralRealization {V : Type} (M : OscillatorPair V) (s u₁ u₂ : Rat) where
  state : Rat → V
  nonzero : ∀ t, -1 < t → t < 1 → state t ≠ M.zero
  leftExpansion : ∀ t, -1 < t → t < 1 →
    (M.leftDomain (state t) ↔ BoundedGaussianEnergy u₁ s (cayleyWidth t))
  rightExpansion : ∀ t, -1 < t → t < 1 →
    (M.rightDomain (state t) ↔ BoundedGaussianEnergy u₂ (s*cayleyWidth t) 1)

/-- With the two analytic inputs and the oscillator's Gaussian spectral
    realization, a nonzero common-domain state exists iff the product is < 1. -/
theorem nonzero_common_state_iff_subcritical {V : Type} {M : OscillatorPair V}
    {s u₁ u₂ : Rat} (hs : 1 ≤ s) (h₁ : 0 < u₁) (h₁Upper : u₁ < 1)
    (h₂ : 0 < u₂) (h₂Upper : u₂ < 1) (pkg : HardyAnalyticPackage M s u₁ u₂)
    (spec : GaussianSpectralRealization M s u₁ u₂) :
    (∃ ψ, ψ ≠ M.zero ∧ CommonDomain M ψ) ↔ s*s*u₁*u₂ < 1 := by
  constructor
  · rintro ⟨ψ, hn, hd⟩
    apply Classical.byContradiction
    intro h
    exact hn ((common_domain_eq_zero_of_mehler_hardy (by grind) h₁ h₂ pkg (by grind) ψ).mp hd)
  · intro h
    obtain ⟨t, ht, ht', hL, hR⟩ :=
      (exists_bounded_squeezed_expectations_iff hs h₁ h₁Upper h₂ h₂Upper).mpr h
    exact ⟨spec.state t, spec.nonzero t ht ht',
      (spec.leftExpansion t ht ht').mpr hL, (spec.rightExpansion t ht ht').mpr hR⟩

/-- At the asymmetric critical point, each squeezed prefix is bounded between
    the stated squared Wallis bounds, whereas the second unsqueezed summand
    eventually grows at least geometrically with base two. -/
theorem critical_squeezed_prefixes_and_vacuum_growth (n : Nat) :
    (let q₁ := ((9/5 : Rat)*relativeSqueeze 2 (4/7))^2
     let q₂ := (15*oppositeSqueeze 2 (4/7))^2
     (n : Rat)+1 ≤ (wallisWeightedSum q₁ n)^2 ∧
       (wallisWeightedSum q₁ n)^2 ≤ 2*(n : Rat)+1 ∧
       wallisWeightedSum q₁ n = wallisWeightedSum q₂ n) ∧
    (let q := (15*oppositeSqueeze 2 1)^2
     ∃ N : Nat, ∀ k : Nat, wallisWeight N*q^N*2^k ≤ wallisWeight (N+k)*q^(N+k)) := by
  have h₁ : ((9/5 : Rat)*relativeSqueeze 2 (4/7))^2 = 1 := by grind [relativeSqueeze, oppositeSqueeze, Rat.pow_succ]
  have h₂ : (15*oppositeSqueeze 2 (4/7))^2 = 1 := by grind [relativeSqueeze, oppositeSqueeze, Rat.pow_succ]
  have h₃ : (15*oppositeSqueeze 2 1)^2 = 25 := by grind [relativeSqueeze, oppositeSqueeze, Rat.pow_succ]
  dsimp only
  rw [h₁, h₂, h₃]
  obtain ⟨lo, hi⟩ := wallis_unit_sum_squared_bounds n
  exact ⟨⟨lo, hi, rfl⟩, wallis_superunit_geometric_lower (by decide) (by decide)⟩

/-- Applying the singleton-domain theorem to a separated closure and (C.13)
    gives the vacuum reading one in the prescribed iterated order. -/
theorem collapsed_pair_resolvent_reading {I L V S : Type} [LE I] [LE L] [Nonempty L]
    [Sub S] [OfNat S 0] [OfNat S 1] (M : OscillatorPair V) (r : ResolventData I L V S)
    {near : V → (V → Prop) → Prop} {s u₁ u₂ : Rat} (hs : 0 < s)
    (h₁ : 0 < u₁) (h₂ : 0 < u₂) (pkg : HardyAnalyticPackage M s u₁ u₂)
    (hc : 1 ≤ s*s*u₁*u₂) (hz : M.zero = r.zero)
    (sep : ∀ x, x ≠ M.zero → ∃ U, near x U ∧ ¬ U M.zero)
    (range : ∀ x, InClosure near (CommonDomain M) (r.project x)) :
    (∀ l, AtInfinity r.scalarBall (complementaryReading r l) 1) ∧
      AtInfinity r.scalarBall (fun _ : L => (1 : S)) 1 := by
  have hp := projection_zero_of_singleton_domain
    (common_domain_eq_zero_of_mehler_hardy hs h₁ h₂ pkg hc) sep range
  rw [hz] at hp
  exact iterated_complement_of_zero_projection r hp

end MehlerHardy
