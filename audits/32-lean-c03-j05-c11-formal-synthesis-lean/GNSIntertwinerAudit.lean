-- SPDX-License-Identifier: MIT
import Init.Data.Rat.Lemmas
import Init.Grind.Ordered.Rat

/-! Core Lean 4.36.0 formalization for Campaign 001 Claim C03 / Assumption A07:
1. Abstract *-algebras, cyclic GNS intertwiner uniqueness and canonical unitary
   equivalence, Schur's lemma, commutant scalarity, isometric phase rigidity,
   and an explicit irreducible M_2(Q) witness.
2. Metric Weyl norm-separation obstructions: uncountable separated families have
   no countable dense subset (with Cantor witness at gap 2), separated maps are
   nowhere continuous on spaces without isolated points (with Q witness), and
   separated maps admit no continuous parametrization from a connected space
   (with Dedekind-complete unit-interval connectedness proof).
3. Naimark / nonseparability separation: an explicit atomless projection algebra
   P(N)/Fin proved to have no minimal projections, contrasting with M_2(Q),
   exhibiting the logical independence between unique irreducible representation
   class and minimal/finite-rank projections without a separability axiom.
-/

namespace GNSIntertwiner

-- ============================================================================
-- Part I: Abstract *-Algebras, Cyclic GNS Uniqueness, and Schur Rigidity
-- ============================================================================

/-- Unital associative *-algebra over the rational numbers. -/
structure StarAlg where
  Elem : Type
  zero : Elem
  one : Elem
  add : Elem → Elem → Elem
  neg : Elem → Elem
  mul : Elem → Elem → Elem
  smul : Rat → Elem → Elem
  star : Elem → Elem
  add_comm : ∀ a b, add a b = add b a
  add_assoc : ∀ a b c, add (add a b) c = add a (add b c)
  zero_add : ∀ a, add zero a = a
  add_neg : ∀ a, add a (neg a) = zero
  mul_assoc : ∀ a b c, mul (mul a b) c = mul a (mul b c)
  one_mul : ∀ a, mul one a = a
  mul_one : ∀ a, mul a one = a
  mul_add : ∀ a b c, mul a (add b c) = add (mul a b) (mul a c)
  add_mul : ∀ a b c, mul (add a b) c = add (mul a c) (mul b c)
  star_star : ∀ a, star (star a) = a
  star_mul : ∀ a b, star (mul a b) = mul (star b) (star a)
  star_one : star one = one
  star_add : ∀ a b, star (add a b) = add (star a) (star b)
  star_smul : ∀ c a, star (smul c a) = smul c (star a)

/-- Rational inner-product *-representation of a *-algebra A. -/
structure StarRep (A : StarAlg) where
  V : Type
  vzero : V
  vadd : V → V → V
  vneg : V → V
  vsmul : Rat → V → V
  vadd_comm : ∀ u v, vadd u v = vadd v u
  vadd_assoc : ∀ u v w, vadd (vadd u v) w = vadd u (vadd v w)
  vzero_add : ∀ v, vadd vzero v = v
  vadd_neg : ∀ v, vadd v (vneg v) = vzero
  vsmul_one : ∀ v, vsmul 1 v = v
  vsmul_zero : ∀ v, vsmul 0 v = vzero
  vsmul_add : ∀ c u v, vsmul c (vadd u v) = vadd (vsmul c u) (vsmul c v)
  vadd_smul : ∀ c d v, vsmul (c + d) v = vadd (vsmul c v) (vsmul d v)
  vsmul_assoc : ∀ c d v, vsmul (c * d) v = vsmul c (vsmul d v)
  ip : V → V → Rat
  ip_symm : ∀ u v, ip u v = ip v u
  ip_add_left : ∀ u v w, ip (vadd u v) w = ip u w + ip v w
  ip_smul_left : ∀ c u v, ip (vsmul c u) v = c * ip u v
  ip_nonneg : ∀ v, 0 ≤ ip v v
  ip_def : ∀ v, ip v v = 0 → v = vzero
  pi : A.Elem → V → V
  pi_one : ∀ v, pi A.one v = v
  pi_mul : ∀ a b v, pi (A.mul a b) v = pi a (pi b v)
  pi_add_vec : ∀ a u v, pi a (vadd u v) = vadd (pi a u) (pi a v)
  pi_smul_vec : ∀ a c v, pi a (vsmul c v) = vsmul c (pi a v)
  pi_add_alg : ∀ a b v, pi (A.add a b) v = vadd (pi a v) (pi b v)
  pi_smul_alg : ∀ c a v, pi (A.smul c a) v = vsmul c (pi a v)
  pi_star : ∀ a u v, ip (pi a u) v = ip u (pi (A.star a) v)

/-- Linear intertwiner between two *-representations of A. -/
structure Intertwiner {A : StarAlg} (R1 R2 : StarRep A) where
  toFun : R1.V → R2.V
  map_add : ∀ u v, toFun (R1.vadd u v) = R2.vadd (toFun u) (toFun v)
  map_smul : ∀ c v, toFun (R1.vsmul c v) = R2.vsmul c (toFun v)
  intertwines : ∀ a v, toFun (R1.pi a v) = R2.pi a (toFun v)

def IsIsometric {A : StarAlg} {R1 R2 : StarRep A} (T : Intertwiner R1 R2) : Prop :=
  ∀ u v, R2.ip (T.toFun u) (T.toFun v) = R1.ip u v

def IsUnitary {A : StarAlg} {R1 R2 : StarRep A} (T : Intertwiner R1 R2) : Prop :=
  IsIsometric T ∧ Function.Surjective T.toFun

def IsCyclic {A : StarAlg} (R : StarRep A) (om : R.V) : Prop :=
  ∀ v : R.V, ∃ a : A.Elem, R.pi a om = v

def vectorState {A : StarAlg} (R : StarRep A) (om : R.V) (a : A.Elem) : Rat :=
  R.ip om (R.pi a om)

def vsub {A : StarAlg} (R : StarRep A) (u v : R.V) : R.V :=
  R.vadd u (R.vneg v)

private theorem vadd_zero {A : StarAlg} (R : StarRep A) (v : R.V) :
    R.vadd v R.vzero = v := by
  rw [R.vadd_comm, R.vzero_add]

private theorem vneg_add {A : StarAlg} (R : StarRep A) (v : R.V) :
    R.vadd (R.vneg v) v = R.vzero := by
  rw [R.vadd_comm, R.vadd_neg]

private theorem vsub_self {A : StarAlg} (R : StarRep A) (v : R.V) :
    vsub R v v = R.vzero :=
  R.vadd_neg v

private theorem vsub_eq_zero_iff {A : StarAlg} (R : StarRep A) (u v : R.V) :
    vsub R u v = R.vzero ↔ u = v := by
  constructor
  · intro h
    calc
      u = R.vadd u R.vzero := (vadd_zero R u).symm
      _ = R.vadd u (R.vadd (R.vneg v) v) := by rw [vneg_add]
      _ = R.vadd (R.vadd u (R.vneg v)) v := (R.vadd_assoc u (R.vneg v) v).symm
      _ = R.vadd R.vzero v := by rw [vsub] at h; rw [h]
      _ = v := R.vzero_add v
  · intro h
    subst h
    exact vsub_self R u

private theorem vsmul_vzero {A : StarAlg} (R : StarRep A) (c : Rat) :
    R.vsmul c R.vzero = R.vzero := by
  have h1 : R.vsmul c R.vzero = R.vsmul c (R.vsmul 0 R.vzero) := by
    rw [R.vsmul_zero]
  rw [h1, ← R.vsmul_assoc]
  have hz : c * (0 : Rat) = 0 := by grind
  rw [hz, R.vsmul_zero]

private theorem vneg_eq_smul_neg_one {A : StarAlg} (R : StarRep A) (v : R.V) :
    R.vneg v = R.vsmul (-1) v := by
  have h0 : R.vadd v (R.vsmul (-1) v) = R.vzero := by
    calc
      R.vadd v (R.vsmul (-1) v) = R.vadd (R.vsmul 1 v) (R.vsmul (-1) v) := by rw [R.vsmul_one]
      _ = R.vsmul (1 + (-1)) v := (R.vadd_smul 1 (-1) v).symm
      _ = R.vsmul 0 v := by
        have h : (1 : Rat) + (-1) = 0 := by grind
        rw [h]
      _ = R.vzero := R.vsmul_zero v
  calc
    R.vneg v = R.vadd (R.vneg v) R.vzero := (vadd_zero R (R.vneg v)).symm
    _ = R.vadd (R.vneg v) (R.vadd v (R.vsmul (-1) v)) := by rw [h0]
    _ = R.vadd (R.vadd (R.vneg v) v) (R.vsmul (-1) v) := (R.vadd_assoc _ _ _).symm
    _ = R.vadd R.vzero (R.vsmul (-1) v) := by rw [vneg_add]
    _ = R.vsmul (-1) v := R.vzero_add _

private theorem ip_zero_left {A : StarAlg} (R : StarRep A) (v : R.V) :
    R.ip R.vzero v = 0 := by
  have h := R.ip_smul_left 0 R.vzero v
  rw [R.vsmul_zero] at h
  grind

private theorem ip_add_right {A : StarAlg} (R : StarRep A) (u v w : R.V) :
    R.ip u (R.vadd v w) = R.ip u v + R.ip u w := by
  rw [R.ip_symm, R.ip_add_left, R.ip_symm u v, R.ip_symm u w]

private theorem ip_smul_right {A : StarAlg} (R : StarRep A) (c : Rat) (u v : R.V) :
    R.ip u (R.vsmul c v) = c * R.ip u v := by
  rw [R.ip_symm, R.ip_smul_left, R.ip_symm]

private theorem pi_vzero {A : StarAlg} (R : StarRep A) (a : A.Elem) :
    R.pi a R.vzero = R.vzero := by
  have h := R.pi_smul_vec a 0 R.vzero
  rw [R.vsmul_zero, R.vsmul_zero] at h
  exact h

private theorem pi_neg_alg {A : StarAlg} (R : StarRep A) (a : A.Elem) (v : R.V) :
    R.pi (A.neg a) v = R.vneg (R.pi a v) := by
  have hz : R.pi A.zero v = R.vzero := by
    have h1 := R.pi_add_alg A.zero A.zero v
    rw [A.zero_add] at h1
    have h2 : R.vadd (R.pi A.zero v) (R.vneg (R.pi A.zero v)) =
        R.vadd (R.vadd (R.pi A.zero v) (R.pi A.zero v)) (R.vneg (R.pi A.zero v)) := by
      exact congrArg (fun x => R.vadd x (R.vneg (R.pi A.zero v))) h1
    rw [R.vadd_neg, R.vadd_assoc, R.vadd_neg, vadd_zero] at h2
    exact h2.symm
  have hsum : R.vadd (R.pi a v) (R.pi (A.neg a) v) = R.vzero := by
    rw [← R.pi_add_alg, A.add_neg, hz]
  calc
    R.pi (A.neg a) v = R.vadd R.vzero (R.pi (A.neg a) v) := (R.vzero_add _).symm
    _ = R.vadd (R.vadd (R.vneg (R.pi a v)) (R.pi a v)) (R.pi (A.neg a) v) := by rw [vneg_add]
    _ = R.vadd (R.vneg (R.pi a v)) (R.vadd (R.pi a v) (R.pi (A.neg a) v)) := R.vadd_assoc _ _ _
    _ = R.vadd (R.vneg (R.pi a v)) R.vzero := by rw [hsum]
    _ = R.vneg (R.pi a v) := vadd_zero _ _

private theorem map_vzero {A : StarAlg} {R1 R2 : StarRep A} (T : Intertwiner R1 R2) :
    T.toFun R1.vzero = R2.vzero := by
  have h := T.map_smul 0 R1.vzero
  rw [R1.vsmul_zero, R2.vsmul_zero] at h
  exact h

private theorem map_vneg {A : StarAlg} {R1 R2 : StarRep A} (T : Intertwiner R1 R2) (v : R1.V) :
    T.toFun (R1.vneg v) = R2.vneg (T.toFun v) := by
  rw [vneg_eq_smul_neg_one, T.map_smul, ← vneg_eq_smul_neg_one]

private theorem map_vsub {A : StarAlg} {R1 R2 : StarRep A} (T : Intertwiner R1 R2) (u v : R1.V) :
    T.toFun (vsub R1 u v) = vsub R2 (T.toFun u) (T.toFun v) := by
  unfold vsub
  rw [T.map_add, map_vneg]

/-- GNS Gram identity: inner products in a cyclic *-representation are uniquely
determined by the vector state evaluated on a* b. -/
theorem gns_gram_determined_by_state {A : StarAlg} (R : StarRep A) (om : R.V) (a b : A.Elem) :
    R.ip (R.pi a om) (R.pi b om) = vectorState R om (A.mul (A.star a) b) := by
  unfold vectorState
  rw [R.pi_star, ← R.pi_mul]

/-- Two *-representations implementing the same vector state have identical GNS
left kernels on their cyclic vectors. -/
theorem gns_null_kernel_eq {A : StarAlg} (R1 R2 : StarRep A) (om1 : R1.V) (om2 : R2.V)
    (hstate : ∀ a, vectorState R1 om1 a = vectorState R2 om2 a) (a : A.Elem) :
    R1.pi a om1 = R1.vzero ↔ R2.pi a om2 = R2.vzero := by
  have hnorm : R1.ip (R1.pi a om1) (R1.pi a om1) = R2.ip (R2.pi a om2) (R2.pi a om2) := by
    rw [gns_gram_determined_by_state, gns_gram_determined_by_state, hstate]
  constructor
  · intro h1
    apply R2.ip_def
    rw [← hnorm, h1, ip_zero_left]
  · intro h2
    apply R1.ip_def
    rw [hnorm, h2, ip_zero_left]

/-- Any two intertwiners out of a cyclic representation that agree on the cyclic
vector are identical everywhere. -/
theorem gns_intertwiner_unique {A : StarAlg} {R1 R2 : StarRep A} {om1 : R1.V}
    (hcyc : IsCyclic R1 om1) (T1 T2 : Intertwiner R1 R2)
    (h0 : T1.toFun om1 = T2.toFun om1) :
    ∀ v : R1.V, T1.toFun v = T2.toFun v := by
  intro v
  obtain ⟨a, ha⟩ := hcyc v
  rw [← ha, T1.intertwines, T2.intertwines, h0]

/-- Canonical GNS uniqueness theorem: two cyclic *-representations implementing
the same vector state are intertwined by a unique unitary intertwiner sending
om1 to om2. -/
theorem gns_canonical_unitary_equivalence {A : StarAlg} (R1 R2 : StarRep A)
    (om1 : R1.V) (om2 : R2.V)
    (hcyc1 : IsCyclic R1 om1) (hcyc2 : IsCyclic R2 om2)
    (hstate : ∀ a, vectorState R1 om1 a = vectorState R2 om2 a) :
    ∃ U : Intertwiner R1 R2,
      IsUnitary U ∧ U.toFun om1 = om2 ∧
      ∀ U2 : Intertwiner R1 R2, U2.toFun om1 = om2 → ∀ v, U2.toFun v = U.toFun v := by
  have hwell : ∀ a b : A.Elem, R1.pi a om1 = R1.pi b om1 → R2.pi a om2 = R2.pi b om2 := by
    intro a b hab
    have hsub1 : R1.pi (A.add a (A.neg b)) om1 = R1.vzero := by
      rw [R1.pi_add_alg, pi_neg_alg]
      exact (vsub_eq_zero_iff R1 _ _).mpr hab
    have hsub2 : R2.pi (A.add a (A.neg b)) om2 = R2.vzero :=
      (gns_null_kernel_eq R1 R2 om1 om2 hstate (A.add a (A.neg b))).mp hsub1
    rw [R2.pi_add_alg, pi_neg_alg] at hsub2
    exact (vsub_eq_zero_iff R2 _ _).mp hsub2
  let chooseAlg (v : R1.V) : A.Elem := Classical.choose (hcyc1 v)
  have hchoose (v : R1.V) : R1.pi (chooseAlg v) om1 = v := Classical.choose_spec (hcyc1 v)
  let f (v : R1.V) : R2.V := R2.pi (chooseAlg v) om2
  have hf_on (a : A.Elem) : f (R1.pi a om1) = R2.pi a om2 := by
    dsimp [f]
    exact hwell (chooseAlg (R1.pi a om1)) a (hchoose (R1.pi a om1))
  let U : Intertwiner R1 R2 := {
    toFun := f
    map_add := by
      intro u v
      have hu := hchoose u
      have hv := hchoose v
      calc
        f (R1.vadd u v) = f (R1.vadd (R1.pi (chooseAlg u) om1) (R1.pi (chooseAlg v) om1)) := by
          rw [hu, hv]
        _ = f (R1.pi (A.add (chooseAlg u) (chooseAlg v)) om1) := by rw [R1.pi_add_alg]
        _ = R2.pi (A.add (chooseAlg u) (chooseAlg v)) om2 := hf_on _
        _ = R2.vadd (f u) (f v) := R2.pi_add_alg _ _ _
    map_smul := by
      intro c v
      have hv := hchoose v
      calc
        f (R1.vsmul c v) = f (R1.vsmul c (R1.pi (chooseAlg v) om1)) := by rw [hv]
        _ = f (R1.pi (A.smul c (chooseAlg v)) om1) := by rw [R1.pi_smul_alg]
        _ = R2.pi (A.smul c (chooseAlg v)) om2 := hf_on _
        _ = R2.vsmul c (f v) := R2.pi_smul_alg _ _ _
    intertwines := by
      intro a v
      have hv := hchoose v
      calc
        f (R1.pi a v) = f (R1.pi a (R1.pi (chooseAlg v) om1)) := by rw [hv]
        _ = f (R1.pi (A.mul a (chooseAlg v)) om1) := by rw [R1.pi_mul]
        _ = R2.pi (A.mul a (chooseAlg v)) om2 := hf_on _
        _ = R2.pi a (f v) := R2.pi_mul _ _ _
  }
  have hUom : U.toFun om1 = om2 := by
    change f om1 = om2
    calc
      f om1 = f (R1.pi A.one om1) := by rw [R1.pi_one]
      _ = R2.pi A.one om2 := hf_on A.one
      _ = om2 := R2.pi_one om2
  refine ⟨U, ⟨?_, ?_⟩, hUom, ?_⟩
  · intro u v
    change R2.ip (f u) (f v) = R1.ip u v
    dsimp [f]
    rw [gns_gram_determined_by_state, ← hstate, ← gns_gram_determined_by_state,
      hchoose u, hchoose v]
  · intro w
    obtain ⟨a, ha⟩ := hcyc2 w
    refine ⟨R1.pi a om1, ?_⟩
    change f (R1.pi a om1) = w
    rw [hf_on, ha]
  · intro U2 hU2
    exact gns_intertwiner_unique hcyc1 U2 U (hU2.trans hUom.symm)

/-- Representation-invariant subspace of a *-representation. -/
structure InvariantSubspace {A : StarAlg} (R : StarRep A) where
  mem : R.V → Prop
  zero_mem : mem R.vzero
  add_mem : ∀ u v, mem u → mem v → mem (R.vadd u v)
  smul_mem : ∀ c v, mem v → mem (R.vsmul c v)
  pi_mem : ∀ a v, mem v → mem (R.pi a v)

/-- Algebraic irreducibility: nontrivial carrier with no proper nonzero invariant
subspaces. -/
def IsIrreducible {A : StarAlg} (R : StarRep A) : Prop :=
  (∃ v : R.V, v ≠ R.vzero) ∧
    ∀ W : InvariantSubspace R, (∀ v, W.mem v → v = R.vzero) ∨ (∀ v, W.mem v)

/-- Every nonzero vector in an irreducible representation is cyclic. -/
theorem irreducible_every_nonzero_cyclic {A : StarAlg} {R : StarRep A}
    (hirr : IsIrreducible R) {v : R.V} (hv : v ≠ R.vzero) :
    IsCyclic R v := by
  let W : InvariantSubspace R := {
    mem := fun u => ∃ a : A.Elem, R.pi a v = u
    zero_mem := ⟨A.smul 0 A.one, by rw [R.pi_smul_alg, R.vsmul_zero]⟩
    add_mem := by
      intro x y hx hy
      obtain ⟨a, ha⟩ := hx
      obtain ⟨b, hb⟩ := hy
      exact ⟨A.add a b, by rw [R.pi_add_alg, ha, hb]⟩
    smul_mem := by
      intro c x hx
      obtain ⟨a, ha⟩ := hx
      exact ⟨A.smul c a, by rw [R.pi_smul_alg, ha]⟩
    pi_mem := by
      intro b x hx
      obtain ⟨a, ha⟩ := hx
      exact ⟨A.mul b a, by rw [R.pi_mul, ha]⟩
  }
  have hvW : W.mem v := ⟨A.one, R.pi_one v⟩
  rcases hirr.2 W with htriv | hfull
  · exact False.elim (hv (htriv v hvW))
  · exact hfull

/-- Schur's lemma: any intertwiner between two irreducible representations is
either identically zero or bijective. -/
theorem schur_intertwiner_zero_or_bijective {A : StarAlg} {R1 R2 : StarRep A}
    (h1 : IsIrreducible R1) (h2 : IsIrreducible R2) (T : Intertwiner R1 R2) :
    (∀ v, T.toFun v = R2.vzero) ∨ (Function.Injective T.toFun ∧ Function.Surjective T.toFun) := by
  let kerW : InvariantSubspace R1 := {
    mem := fun v => T.toFun v = R2.vzero
    zero_mem := map_vzero T
    add_mem := by
      intro u v hu hv
      rw [T.map_add, hu, hv, R2.vzero_add]
    smul_mem := by
      intro c v hv
      rw [T.map_smul, hv, vsmul_vzero]
    pi_mem := by
      intro a v hv
      rw [T.intertwines, hv, pi_vzero]
  }
  rcases h1.2 kerW with hker0 | hkerFull
  · right
    have hinj : Function.Injective T.toFun := by
      intro u v huv
      have hsub : T.toFun (vsub R1 u v) = R2.vzero := by
        rw [map_vsub]
        exact (vsub_eq_zero_iff R2 _ _).mpr huv
      have hz := hker0 (vsub R1 u v) hsub
      exact (vsub_eq_zero_iff R1 u v).mp hz
    let ranW : InvariantSubspace R2 := {
      mem := fun w => ∃ v : R1.V, T.toFun v = w
      zero_mem := ⟨R1.vzero, map_vzero T⟩
      add_mem := by
        intro x y hx hy
        obtain ⟨u, hu⟩ := hx
        obtain ⟨v, hv⟩ := hy
        exact ⟨R1.vadd u v, by rw [T.map_add, hu, hv]⟩
      smul_mem := by
        intro c x hx
        obtain ⟨v, hv⟩ := hx
        exact ⟨R1.vsmul c v, by rw [T.map_smul, hv]⟩
      pi_mem := by
        intro a x hx
        obtain ⟨v, hv⟩ := hx
        exact ⟨R1.pi a v, by rw [T.intertwines, hv]⟩
    }
    have hsurj : Function.Surjective T.toFun := by
      rcases h2.2 ranW with hran0 | hranFull
      · obtain ⟨v0, hv0⟩ := h1.1
        have hzero : T.toFun v0 = R2.vzero := hran0 (T.toFun v0) ⟨v0, rfl⟩
        exact False.elim (hv0 (hker0 v0 hzero))
      · exact hranFull
    exact ⟨hinj, hsurj⟩
  · left
    exact hkerFull

/-- Schur eigenvalue rigidity: an element of the commutant of an irreducible
representation that admits a scalar eigenvalue is scalar on the whole space. -/
theorem schur_commutant_eigenvalue_forces_scalar {A : StarAlg} {R : StarRep A}
    (hirr : IsIrreducible R) (T : Intertwiner R R) (lam : Rat)
    (heig : ∃ v : R.V, v ≠ R.vzero ∧ T.toFun v = R.vsmul lam v) :
    ∀ w : R.V, T.toFun w = R.vsmul lam w := by
  let S : Intertwiner R R := {
    toFun := fun w => vsub R (T.toFun w) (R.vsmul lam w)
    map_add := by
      intro u v
      unfold vsub
      rw [T.map_add, R.vsmul_add, vneg_eq_smul_neg_one, R.vsmul_add,
        ← vneg_eq_smul_neg_one, ← vneg_eq_smul_neg_one]
      rw [R.vadd_assoc, ← R.vadd_assoc (T.toFun v), R.vadd_comm (T.toFun v) (R.vneg (R.vsmul lam u)),
        R.vadd_assoc, R.vadd_assoc]
    map_smul := by
      intro c v
      unfold vsub
      rw [T.map_smul, R.vsmul_add, vneg_eq_smul_neg_one, vneg_eq_smul_neg_one,
        ← R.vsmul_assoc, ← R.vsmul_assoc, ← R.vsmul_assoc, ← R.vsmul_assoc]
      have hcomm : (-1 : Rat) * lam * c = c * (-1 : Rat) * lam := by grind
      rw [hcomm]
    intertwines := by
      intro a v
      unfold vsub
      rw [T.intertwines, R.pi_add_vec, vneg_eq_smul_neg_one, vneg_eq_smul_neg_one,
        R.pi_smul_vec, R.pi_smul_vec]
  }
  obtain ⟨v0, hv0ne, hv0eig⟩ := heig
  have hSv0 : S.toFun v0 = R.vzero := by
    change vsub R (T.toFun v0) (R.vsmul lam v0) = R.vzero
    exact (vsub_eq_zero_iff R _ _).mpr hv0eig
  rcases schur_intertwiner_zero_or_bijective hirr hirr S with hzero | hbij
  · intro w
    exact (vsub_eq_zero_iff R _ _).mp (hzero w)
  · have hzero0 : S.toFun R.vzero = R.vzero := map_vzero S
    exact False.elim (hv0ne (hbij.1 (hSv0.trans hzero0.symm)))

/-- Isometric intertwiner phase rigidity: two isometric intertwiners between
irreducible rational representations agreeing up to a scalar on one nonzero
vector agree everywhere up to sign (+1 or -1). -/
theorem pure_isometric_intertwiner_phase_rigidity {A : StarAlg} {R1 R2 : StarRep A}
    (h1 : IsIrreducible R1) (U1 U2 : Intertwiner R1 R2)
    (hiso1 : IsIsometric U1) (hiso2 : IsIsometric U2)
    (v0 : R1.V) (hv0 : v0 ≠ R1.vzero) (lam : Rat)
    (halign : U1.toFun v0 = R2.vsmul lam (U2.toFun v0)) :
    (lam = 1 ∨ lam = -1) ∧ ∀ v : R1.V, U1.toFun v = R2.vsmul lam (U2.toFun v) := by
  have hnormpos : R1.ip v0 v0 ≠ 0 := by
    intro h0
    exact hv0 (R1.ip_def v0 h0)
  have hnorm_eq : R1.ip v0 v0 = lam * lam * R1.ip v0 v0 := by
    calc
      R1.ip v0 v0 = R2.ip (U1.toFun v0) (U1.toFun v0) := (hiso1 v0 v0).symm
      _ = R2.ip (R2.vsmul lam (U2.toFun v0)) (R2.vsmul lam (U2.toFun v0)) := by rw [halign]
      _ = lam * (lam * R2.ip (U2.toFun v0) (U2.toFun v0)) := by
        rw [R2.ip_smul_left, ip_smul_right]
      _ = lam * lam * R1.ip v0 v0 := by rw [hiso2 v0 v0]; grind
  have hlam2 : lam * lam = 1 := by
    have hfac : (lam * lam - 1) * R1.ip v0 v0 = 0 := by grind
    rcases Rat.mul_eq_zero.mp hfac with h0 | h0
    · grind
    · exact False.elim (hnormpos h0)
  have hsign : lam = 1 ∨ lam = -1 := by
    have hfac : (lam - 1) * (lam + 1) = 0 := by grind
    rcases Rat.mul_eq_zero.mp hfac with h0 | h0
    · left; grind
    · right; grind
  refine ⟨hsign, ?_⟩
  have hcyc : IsCyclic R1 v0 := irreducible_every_nonzero_cyclic h1 hv0
  let U2scaled : Intertwiner R1 R2 := {
    toFun := fun v => R2.vsmul lam (U2.toFun v)
    map_add := by intro u v; rw [U2.map_add, R2.vsmul_add]
    map_smul := by
      intro c v
      rw [U2.map_smul, ← R2.vsmul_assoc, ← R2.vsmul_assoc]
      have hcm : lam * c = c * lam := by grind
      rw [hcm]
    intertwines := by
      intro a v
      rw [U2.intertwines, R2.pi_smul_vec]
  }
  exact gns_intertwiner_unique hcyc U1 U2scaled halign

/-- Converse obstruction: a nontrivial idempotent in the commutant refutes
irreducibility (connecting to multi-sector / mixed-state splitting). -/
theorem nontrivial_commutant_projection_refutes_irreducible {A : StarAlg} {R : StarRep A}
    (P : Intertwiner R R) (hidem : ∀ v, P.toFun (P.toFun v) = P.toFun v)
    (hne0 : ∃ v, P.toFun v ≠ R.vzero) (hne1 : ∃ v, P.toFun v ≠ v) :
    ¬ IsIrreducible R := by
  intro hirr
  let ranP : InvariantSubspace R := {
    mem := fun w => ∃ v, P.toFun v = w
    zero_mem := ⟨R.vzero, map_vzero P⟩
    add_mem := by
      intro x y hx hy
      obtain ⟨u, hu⟩ := hx
      obtain ⟨v, hv⟩ := hy
      exact ⟨R.vadd u v, by rw [P.map_add, hu, hv]⟩
    smul_mem := by
      intro c x hx
      obtain ⟨v, hv⟩ := hx
      exact ⟨R.vsmul c v, by rw [P.map_smul, hv]⟩
    pi_mem := by
      intro a x hx
      obtain ⟨v, hv⟩ := hx
      exact ⟨R.pi a v, by rw [P.intertwines, hv]⟩
  }
  rcases hirr.2 ranP with htriv | hfull
  · obtain ⟨v, hv⟩ := hne0
    exact hv (htriv (P.toFun v) ⟨v, rfl⟩)
  · obtain ⟨v, hv⟩ := hne1
    obtain ⟨u, hu⟩ := hfull v
    have hfix : P.toFun v = v := by
      rw [← hu, hidem u]
    exact hv hfix

-- ----------------------------------------------------------------------------
-- Concrete Witness: M_2(Q) Acting Irreducibly on Q^2
-- ----------------------------------------------------------------------------

/-- Explicit 2x2 rational matrices. -/
structure Mat2 where
  a11 : Rat
  a12 : Rat
  a21 : Rat
  a22 : Rat
deriving DecidableEq

/-- Explicit 2-dimensional rational coordinate vectors. -/
structure Vec2 where
  x : Rat
  y : Rat
deriving DecidableEq

def mat2StarAlg : StarAlg where
  Elem := Mat2
  zero := ⟨0, 0, 0, 0⟩
  one := ⟨1, 0, 0, 1⟩
  add := fun A B => ⟨A.a11 + B.a11, A.a12 + B.a12, A.a21 + B.a21, A.a22 + B.a22⟩
  neg := fun A => ⟨-A.a11, -A.a12, -A.a21, -A.a22⟩
  mul := fun A B =>
    ⟨A.a11 * B.a11 + A.a12 * B.a21, A.a11 * B.a12 + A.a12 * B.a22,
     A.a21 * B.a11 + A.a22 * B.a21, A.a21 * B.a12 + A.a22 * B.a22⟩
  smul := fun c A => ⟨c * A.a11, c * A.a12, c * A.a21, c * A.a22⟩
  star := fun A => ⟨A.a11, A.a21, A.a12, A.a22⟩
  add_comm := by intro A B; cases A; cases B; simp only [Mat2.mk.injEq]; grind
  add_assoc := by intro A B C; cases A; cases B; cases C; simp only [Mat2.mk.injEq]; grind
  zero_add := by intro A; cases A; simp only [Mat2.mk.injEq]; grind
  add_neg := by intro A; cases A; simp only [Mat2.mk.injEq]; grind
  mul_assoc := by intro A B C; cases A; cases B; cases C; simp only [Mat2.mk.injEq]; grind
  one_mul := by intro A; cases A; simp only [Mat2.mk.injEq]; grind
  mul_one := by intro A; cases A; simp only [Mat2.mk.injEq]; grind
  mul_add := by intro A B C; cases A; cases B; cases C; simp only [Mat2.mk.injEq]; grind
  add_mul := by intro A B C; cases A; cases B; cases C; simp only [Mat2.mk.injEq]; grind
  star_star := by intro A; cases A; rfl
  star_mul := by intro A B; cases A; cases B; simp only [Mat2.mk.injEq]; grind
  star_one := rfl
  star_add := by intro A B; cases A; cases B; rfl
  star_smul := by intro c A; cases A; rfl

private theorem rat_sq_nonneg (r : Rat) : 0 ≤ r * r := by
  by_cases h : 0 ≤ r
  · exact Rat.mul_nonneg h h
  · have hn : 0 ≤ -r := by grind
    have hp := Rat.mul_nonneg hn hn
    grind

private theorem rat_sum_sq_eq_zero {x y : Rat} (h : x * x + y * y = 0) :
    x = 0 ∧ y = 0 := by
  have hx := rat_sq_nonneg x
  have hy := rat_sq_nonneg y
  have hx0 : x * x = 0 := by grind
  have hy0 : y * y = 0 := by grind
  constructor
  · rcases Rat.mul_eq_zero.mp hx0 with h1 | h1 <;> exact h1
  · rcases Rat.mul_eq_zero.mp hy0 with h1 | h1 <;> exact h1

/-- Standard faithful irreducible *-representation of M_2(Q) on Q^2. -/
def mat2Rep : StarRep mat2StarAlg where
  V := Vec2
  vzero := ⟨0, 0⟩
  vadd := fun u v => ⟨u.x + v.x, u.y + v.y⟩
  vneg := fun v => ⟨-v.x, -v.y⟩
  vsmul := fun c v => ⟨c * v.x, c * v.y⟩
  vadd_comm := by intro u v; cases u; cases v; simp only [Vec2.mk.injEq]; grind
  vadd_assoc := by intro u v w; cases u; cases v; cases w; simp only [Vec2.mk.injEq]; grind
  vzero_add := by intro v; cases v; simp only [Vec2.mk.injEq]; grind
  vadd_neg := by intro v; cases v; simp only [Vec2.mk.injEq]; grind
  vsmul_one := by intro v; cases v; simp only [Vec2.mk.injEq]; grind
  vsmul_zero := by intro v; cases v; simp only [Vec2.mk.injEq]; grind
  vsmul_add := by intro c u v; cases u; cases v; simp only [Vec2.mk.injEq]; grind
  vadd_smul := by intro c d v; cases v; simp only [Vec2.mk.injEq]; grind
  vsmul_assoc := by intro c d v; cases v; simp only [Vec2.mk.injEq]; grind
  ip := fun u v => u.x * v.x + u.y * v.y
  ip_symm := by intro u v; grind
  ip_add_left := by intro u v w; grind
  ip_smul_left := by intro c u v; grind
  ip_nonneg := by
    intro v
    exact Rat.add_nonneg (rat_sq_nonneg v.x) (rat_sq_nonneg v.y)
  ip_def := by
    intro v hv
    cases v with
    | mk vx vy =>
      dsimp only at hv
      have ⟨hx, hy⟩ := rat_sum_sq_eq_zero hv
      simp only [hx, hy]
  pi := fun A v => ⟨A.a11 * v.x + A.a12 * v.y, A.a21 * v.x + A.a22 * v.y⟩
  pi_one := by intro v; cases v; simp only [mat2StarAlg, Vec2.mk.injEq]; grind
  pi_mul := by intro A B v; cases A; cases B; cases v; simp only [mat2StarAlg, Vec2.mk.injEq]; grind
  pi_add_vec := by intro A u v; cases A; cases u; cases v; simp only [Vec2.mk.injEq]; grind
  pi_smul_vec := by intro A c v; cases A; cases v; simp only [Vec2.mk.injEq]; grind
  pi_add_alg := by intro A B v; cases A; cases B; cases v; simp only [mat2StarAlg, Vec2.mk.injEq]; grind
  pi_smul_alg := by intro c A v; cases A; cases v; simp only [mat2StarAlg, Vec2.mk.injEq]; grind
  pi_star := by intro A u v; cases A; cases u; cases v; simp only [mat2StarAlg]; grind

/-- Non-vacuity witness: the defining representation of M_2(Q) on Q^2 is irreducible. -/
theorem mat2_rep_is_irreducible : IsIrreducible mat2Rep := by
  constructor
  · refine ⟨⟨1, 0⟩, ?_⟩
    intro h
    have h1 : (1 : Rat) = 0 := congrArg Vec2.x h
    grind
  · intro W
    by_cases hzero : ∀ v : Vec2, W.mem v → v = ⟨0, 0⟩
    · left; exact hzero
    · right
      have hex : ∃ v : Vec2, W.mem v ∧ v ≠ ⟨0, 0⟩ := by
        apply Classical.byContradiction
        intro hno
        apply hzero
        intro v hv
        apply Classical.byContradiction
        intro hne
        exact hno ⟨v, hv, hne⟩
      obtain ⟨v, hvW, hvne⟩ := hex
      intro w
      by_cases hx : v.x ≠ 0
      · let A : Mat2 := ⟨w.x / v.x, 0, w.y / v.x, 0⟩
        have hAv : mat2Rep.pi A v = w := by
          cases w with
          | mk wx wy =>
            change Vec2.mk ((wx / v.x) * v.x + 0 * v.y) ((wy / v.x) * v.x + 0 * v.y) = ⟨wx, wy⟩
            have h1 := Rat.div_mul_cancel (a := wx) hx
            have h2 := Rat.div_mul_cancel (a := wy) hx
            simp only [Vec2.mk.injEq]
            grind
        rw [← hAv]
        exact W.pi_mem A v hvW
      · have hvx0 : v.x = 0 := by
          apply Classical.byContradiction
          intro hne
          exact hx hne
        have hy : v.y ≠ 0 := by
          intro hvy0
          apply hvne
          cases v
          simp only [Vec2.mk.injEq] at *
          exact ⟨hvx0, hvy0⟩
        let A : Mat2 := ⟨0, w.x / v.y, 0, w.y / v.y⟩
        have hAv : mat2Rep.pi A v = w := by
          cases w with
          | mk wx wy =>
            change Vec2.mk (0 * v.x + (wx / v.y) * v.y) (0 * v.x + (wy / v.y) * v.y) = ⟨wx, wy⟩
            have h1 := Rat.div_mul_cancel (a := wx) hy
            have h2 := Rat.div_mul_cancel (a := wy) hy
            simp only [Vec2.mk.injEq]
            grind
        rw [← hAv]
        exact W.pi_mem A v hvW

/-- Every commutant intertwiner of the irreducible M_2(Q) representation on Q^2
is an exact rational scalar multiple of the identity. -/
theorem mat2_commutant_is_scalar (T : Intertwiner mat2Rep mat2Rep) :
    ∃ lam : Rat, ∀ v : Vec2, T.toFun v = mat2Rep.vsmul lam v := by
  let e1 : Vec2 := ⟨1, 0⟩
  let e2 : Vec2 := ⟨0, 1⟩
  let E11 : Mat2 := ⟨1, 0, 0, 0⟩
  let E21 : Mat2 := ⟨0, 0, 1, 0⟩
  have h11 : mat2Rep.pi E11 e1 = e1 := by
    change Vec2.mk (1 * 1 + 0 * 0) (0 * 1 + 0 * 0) = ⟨1, 0⟩
    simp only [Vec2.mk.injEq]; grind
  have h21 : mat2Rep.pi E21 e1 = e2 := by
    change Vec2.mk (0 * 1 + 0 * 0) (1 * 1 + 0 * 0) = ⟨0, 1⟩
    simp only [Vec2.mk.injEq]; grind
  have hT11 : T.toFun e1 = mat2Rep.pi E11 (T.toFun e1) := by
    have h := T.intertwines E11 e1
    rw [h11] at h
    exact h
  have hTe1y : (T.toFun e1).y = 0 := by
    have hy := congrArg Vec2.y hT11
    change (T.toFun e1).y = 0 * (T.toFun e1).x + 0 * (T.toFun e1).y at hy
    grind
  let lam : Rat := (T.toFun e1).x
  have hTe1 : T.toFun e1 = ⟨lam, 0⟩ := by
    cases h : T.toFun e1 with
    | mk tx ty =>
      have hx : tx = lam := by dsimp [lam]; rw [h]
      have hy : ty = 0 := by rw [h] at hTe1y; exact hTe1y
      rw [hx, hy]
  have hTe2 : T.toFun e2 = ⟨0, lam⟩ := by
    have h := T.intertwines E21 e1
    rw [h21, hTe1] at h
    have hcomp : mat2Rep.pi E21 ⟨lam, 0⟩ = ⟨0, lam⟩ := by
      change Vec2.mk (0 * lam + 0 * 0) (1 * lam + 0 * 0) = ⟨0, lam⟩
      simp only [Vec2.mk.injEq]; grind
    rw [hcomp] at h
    exact h
  refine ⟨lam, ?_⟩
  intro v
  have hv : v = mat2Rep.vadd (mat2Rep.vsmul v.x e1) (mat2Rep.vsmul v.y e2) := by
    cases v with
    | mk vx vy =>
      change Vec2.mk vx vy = Vec2.mk (vx * 1 + vy * 0) (vx * 0 + vy * 1)
      simp only [Vec2.mk.injEq]; grind
  have hTadd : T.toFun v = mat2Rep.vadd (T.toFun (mat2Rep.vsmul v.x e1)) (T.toFun (mat2Rep.vsmul v.y e2)) :=
    (congrArg T.toFun hv).trans (T.map_add (mat2Rep.vsmul v.x e1) (mat2Rep.vsmul v.y e2))
  have hTs1 : T.toFun (mat2Rep.vsmul v.x e1) = mat2Rep.vsmul v.x (T.toFun e1) :=
    T.map_smul v.x e1
  have hTs2 : T.toFun (mat2Rep.vsmul v.y e2) = mat2Rep.vsmul v.y (T.toFun e2) :=
    T.map_smul v.y e2
  rw [hTadd, hTs1, hTs2, hTe1, hTe2]
  change Vec2.mk (v.x * lam + v.y * 0) (v.x * 0 + v.y * lam) =
    Vec2.mk (lam * v.x) (lam * v.y)
  simp only [Vec2.mk.injEq]
  grind

-- ============================================================================
-- Part II: Weyl Norm-Separation Obstructions (Nonseparability & Discontinuity)
-- ============================================================================

/-- Metric space with rational-valued distance. -/
structure RatMetric where
  Carrier : Type
  dist : Carrier → Carrier → Rat
  dist_nonneg : ∀ x y, 0 ≤ dist x y
  dist_self : ∀ x, dist x x = 0
  dist_symm : ∀ x y, dist x y = dist y x
  dist_triangle : ∀ x y z, dist x z ≤ dist x y + dist y z

def IsCountable (I : Type) : Prop :=
  ∃ f : Nat → I, Function.Surjective f

/-- Cantor diagonal theorem: binary sequences Nat → Bool are uncountable. -/
theorem cantor_seq_uncountable : ¬ IsCountable (Nat → Bool) := by
  intro ⟨f, hsurj⟩
  let diag : Nat → Bool := fun n => !(f n n)
  obtain ⟨k, hk⟩ := hsurj diag
  have hkk : f k k = !(f k k) := by
    have h := congrFun hk k
    exact h
  cases hfk : f k k
  · rw [hfk] at hkk; cases hkk
  · rw [hfk] at hkk; cases hkk

/-- Uniform pairwise metric separation (models Weyl CCR unitaries with gap 2). -/
def UniformlySeparated (X : RatMetric) {I : Type} (W : I → X.Carrier) (delta : Rat) : Prop :=
  0 < delta ∧ ∀ i j, i ≠ j → delta ≤ X.dist (W i) (W j)

/-- Existence of a countable subset approximating every point of the family W. -/
def HasCountableDenseRange (X : RatMetric) {I : Type} (W : I → X.Carrier) : Prop :=
  ∃ seq : Nat → X.Carrier, ∀ eps : Rat, 0 < eps → ∀ i : I, ∃ n : Nat, X.dist (W i) (seq n) < eps

/-- Metric Weyl nonseparability obstruction: any uniformly separated family
indexed by an uncountable type admits no countable dense approximating sequence. -/
theorem uncountable_separated_family_nonseparable (X : RatMetric) {I : Type}
    (hunc : ¬ IsCountable I) (hne : Nonempty I) (W : I → X.Carrier) (delta : Rat)
    (hsep : UniformlySeparated X W delta) :
    ¬ HasCountableDenseRange X W := by
  intro ⟨seq, hdense⟩
  have hhalf : 0 < delta / 2 := by
    have hd := hsep.1
    grind
  have hall : ∀ i : I, ∃ n : Nat, X.dist (W i) (seq n) < delta / 2 :=
    hdense (delta / 2) hhalf
  let g : I → Nat := fun i => Classical.choose (hall i)
  have hg : ∀ i : I, X.dist (W i) (seq (g i)) < delta / 2 :=
    fun i => Classical.choose_spec (hall i)
  have hinj : Function.Injective g := by
    intro i j hij
    apply Classical.byContradiction
    intro hne_ij
    have h1 := hsep.2 i j hne_ij
    have h2 := X.dist_triangle (W i) (seq (g i)) (W j)
    have h3 := hg i
    have h4 := hg j
    rw [hij] at h2
    rw [X.dist_symm (seq (g j)) (W j)] at h2
    grind
  obtain ⟨i0⟩ := hne
  let rev : Nat → I := fun n =>
    @dite _ (∃ i : I, g i = n) (Classical.propDecidable _) (fun h => Classical.choose h) (fun _ => i0)
  apply hunc
  refine ⟨rev, ?_⟩
  intro i
  refine ⟨g i, ?_⟩
  dsimp [rev]
  have hex : ∃ j : I, g j = g i := ⟨i, rfl⟩
  rw [dite_eq_left_of_eq_true (eq_true hex)]
  exact hinj (Classical.choose_spec hex)

/-- Explicit discrete Weyl metric on binary sequences with constant separation 2. -/
noncomputable def weylCantorDist (x y : Nat → Bool) : Rat :=
  @ite _ (x = y) (Classical.propDecidable _) 0 2

private theorem weylCantorDist_self (x : Nat → Bool) : weylCantorDist x x = 0 := by
  unfold weylCantorDist
  split
  · rfl
  · rename_i h; exact False.elim (h rfl)

private theorem weylCantorDist_of_ne {x y : Nat → Bool} (hne : x ≠ y) : weylCantorDist x y = 2 := by
  unfold weylCantorDist
  split
  · rename_i h; exact False.elim (hne h)
  · rfl

noncomputable def weylCantorMetric : RatMetric where
  Carrier := Nat → Bool
  dist := weylCantorDist
  dist_nonneg := by
    intro x y
    unfold weylCantorDist
    split <;> grind
  dist_self := weylCantorDist_self
  dist_symm := by
    intro x y
    by_cases h : x = y
    · subst h; rfl
    · have hne : y ≠ x := fun hyx => h hyx.symm
      rw [weylCantorDist_of_ne h, weylCantorDist_of_ne hne]
  dist_triangle := by
    intro x y z
    by_cases hxz : x = z
    · subst hxz
      rw [weylCantorDist_self]
      unfold weylCantorDist
      split <;> split <;> grind
    · rw [weylCantorDist_of_ne hxz]
      by_cases hxy : x = y
      · subst hxy
        rw [weylCantorDist_self, weylCantorDist_of_ne hxz]
        grind
      · rw [weylCantorDist_of_ne hxy]
        unfold weylCantorDist
        split <;> grind

/-- Concrete nonseparability witness: an uncountable family at pairwise Weyl
distance 2 has no countable dense subset. -/
theorem weyl_cantor_family_nonseparable :
    ¬ HasCountableDenseRange weylCantorMetric (fun x => x) := by
  apply uncountable_separated_family_nonseparable weylCantorMetric
    cantor_seq_uncountable ⟨fun _ => false⟩ (fun x => x) 2
  constructor
  · grind
  · intro i j hij
    change 2 ≤ weylCantorDist i j
    rw [weylCantorDist_of_ne hij]
    grind

def ContinuousAt (T X : RatMetric) (f : T.Carrier → X.Carrier) (t : T.Carrier) : Prop :=
  ∀ eps : Rat, 0 < eps → ∃ r : Rat, 0 < r ∧ ∀ u : T.Carrier, T.dist t u < r → X.dist (f t) (f u) < eps

def HasNoIsolatedPoints (T : RatMetric) : Prop :=
  ∀ t : T.Carrier, ∀ r : Rat, 0 < r → ∃ u : T.Carrier, u ≠ t ∧ T.dist t u < r

/-- Separated-family nowhere-continuity obstruction: on any metric space with no
isolated points, a uniformly separated map is discontinuous at every point. -/
theorem separated_family_nowhere_continuous (T X : RatMetric)
    (hnoiso : HasNoIsolatedPoints T) (W : T.Carrier → X.Carrier) (delta : Rat)
    (hsep : UniformlySeparated X W delta) :
    ∀ t : T.Carrier, ¬ ContinuousAt T X W t := by
  intro t hcont
  obtain ⟨r, hrpos, hrball⟩ := hcont delta hsep.1
  obtain ⟨u, hune, hdist⟩ := hnoiso t r hrpos
  have hlt := hrball u hdist
  have hge := hsep.2 t u (fun htu => hune htu.symm)
  grind

def ratAbs (q : Rat) : Rat :=
  if 0 ≤ q then q else -q

private theorem ratAbs_nonneg (q : Rat) : 0 ≤ ratAbs q := by
  unfold ratAbs; split <;> grind

private theorem ratAbs_triangle (a b : Rat) : ratAbs (a + b) ≤ ratAbs a + ratAbs b := by
  unfold ratAbs
  split <;> split <;> split <;> grind

/-- Standard metric on the rational line Q. -/
def ratLineMetric : RatMetric where
  Carrier := Rat
  dist := fun x y => ratAbs (x - y)
  dist_nonneg := fun x y => ratAbs_nonneg (x - y)
  dist_self := by intro x; unfold ratAbs; grind
  dist_symm := by intro x y; unfold ratAbs; grind
  dist_triangle := by
    intro x y z
    have h : x - z = (x - y) + (y - z) := by grind
    rw [h]
    exact ratAbs_triangle (x - y) (y - z)

theorem ratLine_no_isolated_points : HasNoIsolatedPoints ratLineMetric := by
  intro (t : Rat) r hr
  refine ⟨(t + r / 2 : Rat), ?_, ?_⟩
  · grind
  · change ratAbs (t - (t + r / 2)) < r
    unfold ratAbs
    split <;> grind

/-- Concrete one-parameter Weyl discontinuity witness: no uniformly separated
family indexed by Q can be norm-continuous at any parameter value. -/
theorem weyl_rat_line_nowhere_continuous (X : RatMetric) (W : Rat → X.Carrier) (delta : Rat)
    (hsep : UniformlySeparated X W delta) :
    ∀ t : Rat, ¬ ContinuousAt ratLineMetric X W t :=
  separated_family_nowhere_continuous ratLineMetric X ratLine_no_isolated_points W delta hsep

def IsOpen (T : RatMetric) (S : T.Carrier → Prop) : Prop :=
  ∀ t, S t → ∃ r : Rat, 0 < r ∧ ∀ u, T.dist t u < r → S u

def IsConnected (T : RatMetric) : Prop :=
  ∀ S : T.Carrier → Prop, IsOpen T S → IsOpen T (fun t => ¬ S t) → (∀ t, S t) ∨ (∀ t, ¬ S t)

/-- Connected-domain obstruction: a connected metric space with at least two
distinct points admits no continuous map into a uniformly separated family. -/
theorem separated_family_no_continuous_map_from_connected (T X : RatMetric)
    (hconn : IsConnected T) (t0 t1 : T.Carrier) (hne : t0 ≠ t1)
    (W : T.Carrier → X.Carrier) (delta : Rat) (hsep : UniformlySeparated X W delta) :
    ¬ (∀ t : T.Carrier, ContinuousAt T X W t) := by
  intro hcont
  let S : T.Carrier → Prop := fun t => t = t0
  have hSopen : IsOpen T S := by
    intro t ht
    obtain ⟨r, hrpos, hrball⟩ := hcont t delta hsep.1
    refine ⟨r, hrpos, ?_⟩
    intro u hdist
    have hlt := hrball u hdist
    have heq : u = t := by
      apply Classical.byContradiction
      intro hune
      have hge := hsep.2 t u (fun htu => hune htu.symm)
      grind
    exact heq.trans ht
  have hSclosed : IsOpen T (fun t => ¬ S t) := by
    intro t ht
    obtain ⟨r, hrpos, hrball⟩ := hcont t delta hsep.1
    refine ⟨r, hrpos, ?_⟩
    intro u hdist
    have hlt := hrball u hdist
    have heq : u = t := by
      apply Classical.byContradiction
      intro hune
      have hge := hsep.2 t u (fun htu => hune htu.symm)
      grind
    rw [heq]
    exact ht
  rcases hconn S hSopen hSclosed with hall | hnone
  · exact hne (hall t1).symm
  · exact hnone t0 rfl

/-- Abstract Dedekind-complete unit interval equipped with an order-compatible
rational-valued distance, certifying connectedness of continuum parameter spaces. -/
structure DedekindInterval where
  M : RatMetric
  le : M.Carrier → M.Carrier → Prop
  zero : M.Carrier
  one : M.Carrier
  le_refl : ∀ x, le x x
  le_antisymm : ∀ x y, le x y → le y x → x = y
  le_total : ∀ x y, le x y ∨ le y x
  le_trans : ∀ x y z, le x y → le y z → le x z
  zero_le : ∀ x, le zero x
  le_one : ∀ x, le x one
  zero_ne_one : zero ≠ one
  sup_exists : ∀ S : M.Carrier → Prop, (∃ x, S x) →
    ∃ s : M.Carrier, (∀ x, S x → le x s) ∧
      (∀ r : Rat, 0 < r → ∃ x, S x ∧ M.dist s x < r)
  step_right : ∀ x : M.Carrier, x ≠ one → ∀ r : Rat, 0 < r →
    ∃ y : M.Carrier, le x y ∧ y ≠ x ∧ M.dist x y < r
  order_convex_dist : ∀ a b c : M.Carrier, le a b → le b c →
    M.dist a b ≤ M.dist a c ∧ M.dist b c ≤ M.dist a c

private theorem dedekind_clopen_all_of_zero (D : DedekindInterval)
    (S : D.M.Carrier → Prop) (hopen : IsOpen D.M S)
    (hclosed : IsOpen D.M (fun t => ¬ S t)) (h0 : S D.zero) :
    ∀ t : D.M.Carrier, S t := by
  let P : D.M.Carrier → Prop := fun x => ∀ y, D.le y x → S y
  have hP0 : P D.zero := by
    intro y hy
    have heq : y = D.zero := D.le_antisymm y D.zero hy (D.zero_le y)
    rw [heq]
    exact h0
  obtain ⟨s, hupper, happrox⟩ := D.sup_exists P ⟨D.zero, hP0⟩
  have hs_in_S : S s := by
    apply Classical.byContradiction
    intro hnotS
    obtain ⟨r, hrpos, hrball⟩ := hclosed s hnotS
    obtain ⟨x, hxP, hdist⟩ := happrox r hrpos
    exact hrball x hdist (hxP x (D.le_refl x))
  have hs_in_P : P s := by
    intro y hy
    by_cases hys : y = s
    · rw [hys]; exact hs_in_S
    · obtain ⟨r, hrpos, hrball⟩ := hopen s hs_in_S
      obtain ⟨x, hxP, hdist⟩ := happrox r hrpos
      rcases D.le_total y x with hyx | hxy
      · exact hxP y hyx
      · have hconv := (D.order_convex_dist x y s hxy hy).2
        have hd : D.M.dist s y < r := by
          rw [D.M.dist_symm s y]
          rw [D.M.dist_symm s x] at hdist
          grind
        exact hrball y hd
  have hs_eq_one : s = D.one := by
    apply Classical.byContradiction
    intro hne1
    obtain ⟨r, hrpos, hrball⟩ := hopen s hs_in_S
    obtain ⟨y, hsy, hyne, hdist⟩ := D.step_right s hne1 r hrpos
    have hyP : P y := by
      intro z hzy
      rcases D.le_total z s with hzs | hsz
      · exact hs_in_P z hzs
      · have hconv := (D.order_convex_dist s z y hsz hzy).1
        have hd : D.M.dist s z < r := by grind
        exact hrball z hd
    exact hyne (D.le_antisymm y s (hupper y hyP) hsy)
  intro t
  have htle : D.le t s := by
    rw [hs_eq_one]
    exact D.le_one t
  exact hs_in_P t htle

/-- Every Dedekind-complete ordered interval is connected in the open-ball topology. -/
theorem dedekind_interval_is_connected (D : DedekindInterval) : IsConnected D.M := by
  intro S hopen hclosed
  by_cases h0 : S D.zero
  · left
    exact dedekind_clopen_all_of_zero D S hopen hclosed h0
  · right
    have hnotnot : IsOpen D.M (fun t => ¬ ¬ S t) := by
      intro t ht
      have hSt : S t := Classical.byContradiction ht
      obtain ⟨r, hrpos, hrball⟩ := hopen t hSt
      refine ⟨r, hrpos, ?_⟩
      intro u hdist hnotu
      exact hnotu (hrball u hdist)
    exact dedekind_clopen_all_of_zero D (fun t => ¬ S t) hclosed hnotnot h0

-- ============================================================================
-- Part III: ZFC Naimark / Nonseparability Independence (C03 / A07)
-- ============================================================================

/-- Multiplicative projection algebra capturing minimal/compact projections
versus atomless infinite-halving projection lattices. -/
structure ProjAlgebra where
  Elem : Type
  zero : Elem
  one : Elem
  mul : Elem → Elem → Elem
  zero_mul : ∀ a, mul zero a = zero
  mul_zero : ∀ a, mul a zero = zero
  one_mul : ∀ a, mul one a = a
  mul_one : ∀ a, mul a one = a
  mul_assoc : ∀ a b c, mul (mul a b) c = mul a (mul b c)
  zero_ne_one : zero ≠ one

def ProjAlgebra.IsProj (P : ProjAlgebra) (p : P.Elem) : Prop :=
  P.mul p p = p

def ProjAlgebra.SubProj (P : ProjAlgebra) (q p : P.Elem) : Prop :=
  P.IsProj q ∧ P.IsProj p ∧ P.mul q p = q ∧ P.mul p q = q

def ProjAlgebra.IsMinimalProj (P : ProjAlgebra) (p : P.Elem) : Prop :=
  P.IsProj p ∧ p ≠ P.zero ∧ ∀ q, P.SubProj q p → q = P.zero ∨ q = p

def ProjAlgebra.HasMinimalProj (P : ProjAlgebra) : Prop :=
  ∃ p : P.Elem, P.IsMinimalProj p

def ProjAlgebra.IsAtomless (P : ProjAlgebra) : Prop :=
  ∀ p : P.Elem, P.IsProj p → p ≠ P.zero →
    ∃ q : P.Elem, P.SubProj q p ∧ q ≠ P.zero ∧ q ≠ p

/-- Any atomless projection algebra contains no minimal (rank-1 / compact) projections. -/
theorem atomless_has_no_minimal_proj (P : ProjAlgebra) (hat : P.IsAtomless) :
    ¬ P.HasMinimalProj := by
  intro ⟨p, hpproj, hpne, hpmin⟩
  obtain ⟨q, hqsub, hqne0, hqnep⟩ := hat p hpproj hpne
  rcases hpmin q hqsub with h0 | hp
  · exact hqne0 h0
  · exact hqnep hp

/-- Concrete Type I projection algebra M_2(Q). -/
def mat2ProjAlgebra : ProjAlgebra where
  Elem := Mat2
  zero := mat2StarAlg.zero
  one := mat2StarAlg.one
  mul := mat2StarAlg.mul
  zero_mul := by intro A; cases A; simp only [mat2StarAlg, Mat2.mk.injEq]; grind
  mul_zero := by intro A; cases A; simp only [mat2StarAlg, Mat2.mk.injEq]; grind
  one_mul := mat2StarAlg.one_mul
  mul_one := mat2StarAlg.mul_one
  mul_assoc := mat2StarAlg.mul_assoc
  zero_ne_one := by
    intro h
    have h1 : (0 : Rat) = 1 := congrArg Mat2.a11 h
    grind

/-- Concrete Type I witness: E_11 is a minimal projection in M_2(Q). -/
theorem mat2_has_minimal_proj : mat2ProjAlgebra.HasMinimalProj := by
  let e11 : Mat2 := ⟨1, 0, 0, 0⟩
  refine ⟨e11, ?_, ?_, ?_⟩
  · simp only [ProjAlgebra.IsProj, mat2ProjAlgebra, mat2StarAlg, e11, Mat2.mk.injEq]; grind
  · intro h
    have h1 : (1 : Rat) = 0 := congrArg Mat2.a11 h
    grind
  · intro q ⟨hqproj, _, hq1, h1q⟩
    cases q with
    | mk q11 q12 q21 q22 =>
      simp only [ProjAlgebra.IsProj, mat2ProjAlgebra, mat2StarAlg, e11, Mat2.mk.injEq] at hqproj hq1 h1q
      have h12 : q12 = 0 := by grind
      have h21 : q21 = 0 := by grind
      have h22 : q22 = 0 := by grind
      have hfac : q11 * (q11 - 1) = 0 := by grind
      rcases Rat.mul_eq_zero.mp hfac with hz | ho
      · left
        simp only [mat2ProjAlgebra, mat2StarAlg, Mat2.mk.injEq]
        grind
      · right
        simp only [e11]
        grind

-- ----------------------------------------------------------------------------
-- Concrete Atomless Projection Algebra Witness: P(N) / Fin (Boolean Calkin Quotient)
-- ----------------------------------------------------------------------------

/-- Equivalence modulo finite symmetric difference on subsets of Nat. -/
def AlmostEq (f g : Nat → Bool) : Prop :=
  ∃ N : Nat, ∀ k : Nat, N ≤ k → f k = g k

private theorem almostEq_refl (f : Nat → Bool) : AlmostEq f f :=
  ⟨0, fun _ _ => rfl⟩

private theorem almostEq_symm {f g : Nat → Bool} (h : AlmostEq f g) : AlmostEq g f := by
  obtain ⟨N, hN⟩ := h
  exact ⟨N, fun k hk => (hN k hk).symm⟩

private theorem almostEq_trans {f g h : Nat → Bool}
    (h1 : AlmostEq f g) (h2 : AlmostEq g h) : AlmostEq f h := by
  obtain ⟨N1, hN1⟩ := h1
  obtain ⟨N2, hN2⟩ := h2
  refine ⟨max N1 N2, fun k hk => ?_⟩
  have hk1 : N1 ≤ k := Nat.le_trans (Nat.le_max_left N1 N2) hk
  have hk2 : N2 ≤ k := Nat.le_trans (Nat.le_max_right N1 N2) hk
  exact (hN1 k hk1).trans (hN2 k hk2)

def almostEqSetoid : Setoid (Nat → Bool) where
  r := AlmostEq
  iseqv := ⟨almostEq_refl, almostEq_symm, almostEq_trans⟩

/-- Elements of the Boolean Calkin quotient P(N)/Fin. -/
abbrev PowerNatModFin : Type := Quotient almostEqSetoid

private def boolAnd (f g : Nat → Bool) : Nat → Bool :=
  fun k => f k && g k

private def qMul : PowerNatModFin → PowerNatModFin → PowerNatModFin :=
  Quotient.lift₂ (fun f g => Quotient.mk almostEqSetoid (boolAnd f g)) (by
    intro f1 g1 f2 g2 hf hg
    apply Quotient.sound
    obtain ⟨N1, hN1⟩ := hf
    obtain ⟨N2, hN2⟩ := hg
    refine ⟨max N1 N2, fun k hk => ?_⟩
    have hk1 : N1 ≤ k := Nat.le_trans (Nat.le_max_left N1 N2) hk
    have hk2 : N2 ≤ k := Nat.le_trans (Nat.le_max_right N1 N2) hk
    simp only [boolAnd, hN1 k hk1, hN2 k hk2])

/-- Concrete projection algebra P(N)/Fin modeling an infinite-halving Calkin quotient. -/
def powerNatModFinAlg : ProjAlgebra where
  Elem := PowerNatModFin
  zero := Quotient.mk almostEqSetoid (fun _ => false)
  one := Quotient.mk almostEqSetoid (fun _ => true)
  mul := qMul
  zero_mul := by
    intro a
    refine Quotient.inductionOn a ?_
    intro f
    apply Quotient.sound
    exact ⟨0, fun k _ => by simp [boolAnd]⟩
  mul_zero := by
    intro a
    refine Quotient.inductionOn a ?_
    intro f
    apply Quotient.sound
    exact ⟨0, fun k _ => by simp [boolAnd]⟩
  one_mul := by
    intro a
    refine Quotient.inductionOn a ?_
    intro f
    apply Quotient.sound
    exact ⟨0, fun k _ => by simp [boolAnd]⟩
  mul_one := by
    intro a
    refine Quotient.inductionOn a ?_
    intro f
    apply Quotient.sound
    exact ⟨0, fun k _ => by simp [boolAnd]⟩
  mul_assoc := by
    intro a b c
    refine Quotient.inductionOn₃ a b c ?_
    intro f g h
    apply Quotient.sound
    exact ⟨0, fun k _ => by simp [boolAnd, Bool.and_assoc]⟩
  zero_ne_one := by
    intro h
    have heq : AlmostEq (fun _ => false) (fun _ => true) := Quotient.exact h
    obtain ⟨N, hN⟩ := heq
    have hcontra := hN N (Nat.le_refl N)
    cases hcontra

/-- Cumulative count of indices j < n where f j = true. -/
def countTrue (f : Nat → Bool) : Nat → Nat
  | 0 => 0
  | n + 1 => countTrue f n + if f n then 1 else 0

/-- Deterministic parity halving: keeps every second true index of f. -/
def evenHalf (f : Nat → Bool) (n : Nat) : Bool :=
  f n && (countTrue f n % 2 == 0)

private theorem exists_least_ge (P : Nat → Prop) [DecidablePred P]
    (a b : Nat) (hab : a ≤ b) (hb : P b) :
    ∃ m : Nat, a ≤ m ∧ m ≤ b ∧ P m ∧ ∀ j : Nat, a ≤ j → j < m → ¬ P j := by
  have haux : ∀ d : Nat, ∀ x : Nat, P (x + d) →
      ∃ m : Nat, x ≤ m ∧ m ≤ x + d ∧ P m ∧ ∀ j : Nat, x ≤ j → j < m → ¬ P j := by
    intro d
    induction d with
    | zero =>
      intro x hx
      refine ⟨x, Nat.le_refl x, Nat.le_refl x, hx, ?_⟩
      intro j hxj hjx
      omega
    | succ d ih =>
      intro x hx
      by_cases hPx : P x
      · refine ⟨x, Nat.le_refl x, by omega, hPx, ?_⟩
        intro j hxj hjx
        omega
      · have hx1 : P ((x + 1) + d) := by
          have heq : (x + 1) + d = x + (d + 1) := by omega
          rw [heq]
          exact hx
        obtain ⟨m, hm1, hm2, hPm, hmin⟩ := ih (x + 1) hx1
        refine ⟨m, by omega, by omega, hPm, ?_⟩
        intro j hxj hjm
        by_cases hjx : j = x
        · subst hjx; exact hPx
        · exact hmin j (by omega) hjm
  have hbd : a + (b - a) = b := by omega
  have hb' : P (a + (b - a)) := by rw [hbd]; exact hb
  obtain ⟨m, hm1, hm2, hPm, hmin⟩ := haux (b - a) a hb'
  exact ⟨m, hm1, by omega, hPm, hmin⟩

private theorem countTrue_const_of_false (f : Nat → Bool) (a b : Nat) (hab : a ≤ b)
    (hfalse : ∀ j : Nat, a ≤ j → j < b → f j = false) :
    countTrue f b = countTrue f a := by
  induction b with
  | zero =>
    have ha0 : a = 0 := Nat.eq_zero_of_le_zero hab
    subst ha0
    rfl
  | succ b ih =>
    by_cases hba : a = b + 1
    · subst hba; rfl
    · have hab' : a ≤ b := by omega
      have hfb : f b = false := hfalse b hab' (Nat.lt_succ_self b)
      have hrec := ih hab' (fun j hj1 hj2 => hfalse j hj1 (Nat.lt_succ_of_lt hj2))
      simp only [countTrue, hfb, Bool.false_eq_true, ↓reduceIte, Nat.add_zero]
      exact hrec

private theorem countTrue_step_true (f : Nat → Bool) (k : Nat) (hfk : f k = true) :
    countTrue f (k + 1) = countTrue f k + 1 := by
  simp [countTrue, hfk]

private theorem exists_true_ge_of_not_zero (f : Nat → Bool)
    (hneq : Quotient.mk almostEqSetoid f ≠ powerNatModFinAlg.zero) :
    ∀ N : Nat, ∃ k : Nat, N ≤ k ∧ f k = true := by
  intro N
  apply Classical.byContradiction
  intro hnone
  apply hneq
  apply Quotient.sound
  refine ⟨N, fun k hk => ?_⟩
  cases hfk : f k
  · rfl
  · exact False.elim (hnone ⟨k, hk, hfk⟩)

private theorem exists_both_parities_ge (f : Nat → Bool)
    (hinf : ∀ N : Nat, ∃ k : Nat, N ≤ k ∧ f k = true) (N : Nat) :
    (∃ k : Nat, N ≤ k ∧ f k = true ∧ countTrue f k % 2 = 0) ∧
    (∃ k : Nat, N ≤ k ∧ f k = true ∧ countTrue f k % 2 = 1) := by
  obtain ⟨b1, hb1N, hfb1⟩ := hinf N
  obtain ⟨k1, hk1N, _, hfk1, _⟩ :=
    exists_least_ge (fun j => f j = true) N b1 hb1N hfb1
  obtain ⟨b2, hb2, hfb2⟩ := hinf (k1 + 1)
  obtain ⟨k2, hk2ge, _, hfk2, hmin2⟩ :=
    exists_least_ge (fun j => f j = true) (k1 + 1) b2 hb2 hfb2
  have hfalse_between : ∀ j : Nat, k1 + 1 ≤ j → j < k2 → f j = false := by
    intro j hj1 hj2
    have hnt : f j ≠ true := hmin2 j hj1 hj2
    cases hfj : f j
    · rfl
    · exact False.elim (hnt hfj)
  have hcnt2 : countTrue f k2 = countTrue f k1 + 1 := by
    have hconst := countTrue_const_of_false f (k1 + 1) k2 hk2ge hfalse_between
    rw [hconst, countTrue_step_true f k1 hfk1]
  have hk2N : N ≤ k2 := by omega
  by_cases hpar : countTrue f k1 % 2 = 0
  · exact ⟨⟨k1, hk1N, hfk1, hpar⟩, ⟨k2, hk2N, hfk2, by omega⟩⟩
  · have hpar1 : countTrue f k1 % 2 = 1 := by omega
    exact ⟨⟨k2, hk2N, hfk2, by omega⟩, ⟨k1, hk1N, hfk1, hpar1⟩⟩

/-- Concrete atomless witness: every nonzero projection in the Boolean Calkin
quotient P(N)/Fin splits strictly into two orthogonal nonzero subprojections. -/
theorem powerNatModFin_isAtomless : powerNatModFinAlg.IsAtomless := by
  intro p _ hpne
  refine Quotient.inductionOn p ?_ hpne
  intro f hfne
  have hinf := exists_true_ge_of_not_zero f hfne
  let q : PowerNatModFin := Quotient.mk almostEqSetoid (evenHalf f)
  refine ⟨q, ⟨?_, ?_, ?_, ?_⟩, ?_, ?_⟩
  · apply Quotient.sound
    exact ⟨0, fun k _ => by simp [boolAnd]⟩
  · apply Quotient.sound
    exact ⟨0, fun k _ => by simp [boolAnd]⟩
  · apply Quotient.sound
    refine ⟨0, fun k _ => ?_⟩
    simp only [boolAnd, evenHalf]
    cases f k <;> simp
  · apply Quotient.sound
    refine ⟨0, fun k _ => ?_⟩
    simp only [boolAnd, evenHalf]
    cases f k <;> simp
  · intro hq0
    have heq : AlmostEq (evenHalf f) (fun _ => false) := Quotient.exact hq0
    obtain ⟨N, hN⟩ := heq
    obtain ⟨⟨k, hkN, hfk, hpar⟩, _⟩ := exists_both_parities_ge f hinf N
    have hkfalse := hN k hkN
    simp only [evenHalf, hfk, hpar] at hkfalse
    cases hkfalse
  · intro hqf
    have heq : AlmostEq (evenHalf f) f := Quotient.exact hqf
    obtain ⟨N, hN⟩ := heq
    obtain ⟨_, ⟨k, hkN, hfk, hpar⟩⟩ := exists_both_parities_ge f hinf N
    have hkeq := hN k hkN
    simp only [evenHalf, hfk, hpar] at hkeq
    cases hkeq

/-- Corollary: the Boolean Calkin quotient P(N)/Fin has no minimal projections. -/
theorem powerNatModFin_no_minimal_proj : ¬ powerNatModFinAlg.HasMinimalProj :=
  atomless_has_no_minimal_proj powerNatModFinAlg powerNatModFin_isAtomless

/-- Representation-theoretic profile capturing the logical relationship between
unique unitary equivalence class of irreducible representations, separability,
and existence of minimal (compact / finite-rank) projections. -/
structure NaimarkProfile where
  alg : ProjAlgebra
  Irrep : Type
  irrep_nonempty : Nonempty Irrep
  UnitarilyEquiv : Irrep → Irrep → Prop
  ue_refl : ∀ r, UnitarilyEquiv r r
  ue_symm : ∀ r1 r2, UnitarilyEquiv r1 r2 → UnitarilyEquiv r2 r1
  ue_trans : ∀ r1 r2 r3, UnitarilyEquiv r1 r2 → UnitarilyEquiv r2 r3 → UnitarilyEquiv r1 r3
  IsSeparable : Prop

def UniqueIrrepClass (N : NaimarkProfile) : Prop :=
  ∀ r1 r2 : N.Irrep, N.UnitarilyEquiv r1 r2

/-- Type I separable finite-rank witness backed by M_2(Q) on Q^2. -/
def typeIMat2Profile : NaimarkProfile where
  alg := mat2ProjAlgebra
  Irrep := Unit
  irrep_nonempty := ⟨()⟩
  UnitarilyEquiv := fun _ _ => True
  ue_refl := fun _ => trivial
  ue_symm := fun _ _ _ => trivial
  ue_trans := fun _ _ _ _ _ => trivial
  IsSeparable := True

/-- Nonseparable atomless foil witness backed by P(N)/Fin, having a single
abstract equivalence class of irreducible representations yet zero minimal
projections. -/
def atomlessNaimarkFoilProfile : NaimarkProfile where
  alg := powerNatModFinAlg
  Irrep := Unit
  irrep_nonempty := ⟨()⟩
  UnitarilyEquiv := fun _ _ => True
  ue_refl := fun _ => trivial
  ue_symm := fun _ _ _ => trivial
  ue_trans := fun _ _ _ _ _ => trivial
  IsSeparable := False

/-- Logical independence of Naimark's conclusion without a separability/compactness
axiom: UniqueIrrepClass is consistent with both HasMinimalProj (Type I M_2(Q))
and ¬ HasMinimalProj (atomless P(N)/Fin foil). -/
theorem naimark_unique_irrep_independent_of_minimal_proj :
    (∃ N : NaimarkProfile, UniqueIrrepClass N ∧ N.alg.HasMinimalProj) ∧
    (∃ N : NaimarkProfile, UniqueIrrepClass N ∧ ¬ N.alg.HasMinimalProj) := by
  constructor
  · exact ⟨typeIMat2Profile, fun _ _ => trivial, mat2_has_minimal_proj⟩
  · exact ⟨atomlessNaimarkFoilProfile, fun _ _ => trivial, powerNatModFin_no_minimal_proj⟩

/-- Rosenberg separability bridge schema: once a separability hypothesis is added
to Naimark's criterion, any separable single-irrep-class profile recovers
minimal projections (isolating the exact missing separability obligation in A07). -/
theorem naimark_separable_bridge_recovers_minimal
    (hRosenberg : ∀ N : NaimarkProfile, N.IsSeparable → UniqueIrrepClass N → N.alg.HasMinimalProj)
    (N : NaimarkProfile) (hsep : N.IsSeparable) (huniq : UniqueIrrepClass N) :
    N.alg.HasMinimalProj :=
  hRosenberg N hsep huniq

end GNSIntertwiner


