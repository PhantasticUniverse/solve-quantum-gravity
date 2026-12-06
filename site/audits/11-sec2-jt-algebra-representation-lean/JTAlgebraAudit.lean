import Init.Data.Rat.Lemmas
import Init.Grind.Ordered.Rat

/-!
# A finite first-order clock algebra

An explicit two-site time-sliced action generates signed Weyl matrices.
The compensated interior shift and ordered relative-source identities hold
for the same amplitudes. Separate finite models test matched corner phases,
clock-bin multiplicities and the effect of matter on trace closure.
The correspondence to JT gravity and its limits are described in PROOF.md.
-/

namespace JTAlgebraAudit.Weyl

/-- The three bits label displacement, momentum modulation and central sign.
The product applies the right factor first. -/
structure Label where
  shift : Bool
  modulation : Bool
  phase : Bool
  deriving DecidableEq

def mul (g h : Label) : Label :=
  ⟨g.shift ^^ h.shift, g.modulation ^^ h.modulation,
   g.phase ^^ h.phase ^^ (g.modulation && h.shift)⟩

def one : Label := ⟨false, false, false⟩

def inv (g : Label) : Label :=
  ⟨g.shift, g.modulation, g.phase ^^ (g.modulation && g.shift)⟩

/-- Associativity of the central sign is the bilinear Weyl cocycle identity. -/
private theorem compose_signs : ∀ b c d e f u w : Bool,
    (((c ^^ f ^^ (b && d)) ^^ w) ^^ ((b ^^ e) && u)) =
      ((c ^^ (f ^^ w ^^ (e && u))) ^^ (b && (d ^^ u))) := by decide

theorem mul_assoc (g h k : Label) : mul (mul g h) k = mul g (mul h k) := by
  simp only [mul, Label.mk.injEq, Bool.xor_assoc, true_and]
  simpa only [Bool.xor_assoc] using
    compose_signs g.modulation g.phase h.shift h.modulation h.phase k.shift k.phase

private theorem one_mul (g : Label) : mul one g = g := by
  cases g
  simp [mul, one]

private theorem mul_one (g : Label) : mul g one = g := by
  cases g
  simp [mul, one]

private theorem inv_mul (g : Label) : mul (inv g) g = one := by
  cases g
  simp [mul, inv, one, Bool.xor_left_comm]

private theorem mul_inv (g : Label) : mul g (inv g) = one := by
  cases g
  simp [mul, inv, one]

theorem two_sided_unit_and_inverse (g : Label) :
    mul one g = g ∧ mul g one = g ∧ mul (inv g) g = one ∧ mul g (inv g) = one :=
  ⟨one_mul g, mul_one g, inv_mul g, mul_inv g⟩

def signed (phase : Bool) (x : Rat) : Rat := if phase then -x else x

/-- On a basis vector at y this is (-1)^(phase + modulation*y) times
the basis vector at y + shift, with bit arithmetic modulo two. -/
def act (g : Label) (v : Bool → Rat) (x : Bool) : Rat :=
  signed (g.phase ^^ (g.modulation && (x ^^ g.shift))) (v (x ^^ g.shift))

private theorem signed_xor (a b : Bool) (t : Rat) :
    signed (a ^^ b) t = signed a (signed b t) := by
  cases a <;> cases b <;> simp [signed]

private theorem composite_phase : ∀ a b c d e f x : Bool,
    ((c ^^ f ^^ (b && d)) ^^ ((b ^^ e) && (x ^^ (a ^^ d)))) =
      ((c ^^ (b && (x ^^ a))) ^^ (f ^^ (e && ((x ^^ a) ^^ d)))) := by decide

theorem act_mul (g h : Label) (v : Bool → Rat) :
    act (mul g h) v = act g (act h v) := by
  funext x
  simp only [act, mul]
  rw [composite_phase, signed_xor, Bool.xor_assoc]

def dot (v w : Bool → Rat) : Rat := v false * w false + v true * w true

private theorem act_preserves_dot (g : Label) (v w : Bool → Rat) :
    dot (act g v) (act g w) = dot v w := by
  obtain ⟨a, b, c⟩ := g
  cases a <;> cases b <;> cases c <;> simp [dot, act, signed, Rat.neg_mul, Rat.mul_neg, Rat.add_comm]

/-- Two rational coordinates for each complex wavefunction coordinate.
The two terms below are the real and imaginary parts of its Hermitian pairing. -/
abbrev GaussianWave := (Bool → Rat) × (Bool → Rat)

def complexAct (g : Label) (v : GaussianWave) : GaussianWave :=
  (act g v.1, act g v.2)

def hermitian (v w : GaussianWave) : Rat × Rat :=
  (dot v.1 w.1 + dot v.2 w.2, dot v.1 w.2 - dot v.2 w.1)

theorem complexAct_inverse_and_pairing (g : Label) (v w : GaussianWave) :
    complexAct (inv g) (complexAct g v) = v ∧
      hermitian (complexAct g v) (complexAct g w) = hermitian v w := by
  constructor
  · simp only [complexAct, ← act_mul, inv_mul]
    have unit (p : Bool → Rat) : act one p = p := by funext x; simp [act, one, signed]
    simp [unit]
  · simp only [hermitian, complexAct, act_preserves_dot]

private def probe (x : Bool) : Rat := if x then 2 else 1

private theorem probe_separates :
    ∀ a b c d e f : Bool,
      act ⟨a,b,c⟩ probe false = act ⟨d,e,f⟩ probe false →
      act ⟨a,b,c⟩ probe true = act ⟨d,e,f⟩ probe true →
        (⟨a,b,c⟩ : Label) = ⟨d,e,f⟩ := by decide

theorem act_injective (g h : Label) (eqAction : ∀ v, act g v = act h v) : g = h := by
  obtain ⟨a,b,c⟩ := g
  obtain ⟨d,e,f⟩ := h
  exact probe_separates a b c d e f (congrFun (eqAction probe) false)
    (congrFun (eqAction probe) true)

def shift : Label := ⟨true, false, false⟩
def modulation : Label := ⟨false, true, false⟩

theorem modulation_shift_anticommute (v : Bool → Rat) (x : Bool) :
    act modulation (act shift v) x = -act shift (act modulation v) x := by
  cases x <;> simp [act, shift, modulation, signed]

/-- Squared-norm witness for a nonzero universal seminorm in the finite presentation. -/
theorem shift_modulation_commutator_mass (v : Bool → Rat) :
    let comm := fun x => act modulation (act shift v) x - act shift (act modulation v) x
    dot comm comm = 4 * dot v v := by
  have h0 := modulation_shift_anticommute v false
  have h1 := modulation_shift_anticommute v true
  have hs := (act_preserves_dot shift (act modulation v) (act modulation v)).trans
    (act_preserves_dot modulation v v)
  unfold dot at hs ⊢
  dsimp only
  grind

def basis (y x : Bool) : Rat := if x = y then 1 else 0

/-- Coefficients of I, X, Z and XZ. -/
structure Coeff where
  ident : Rat
  move : Rat
  clock : Rat
  mixed : Rat

def matrix (c : Coeff) (row col : Bool) : Rat :=
  c.ident * act one (basis col) row
  + c.move * act shift (basis col) row
  + c.clock * act modulation (basis col) row
  + c.mixed * act (mul shift modulation) (basis col) row

def recover (m : Bool → Bool → Rat) : Coeff :=
  ⟨(m false false + m true true) / 2, (m true false + m false true) / 2,
   (m false false - m true true) / 2, (m true false - m false true) / 2⟩

theorem matrix_recover_inverses (c : Coeff) (m : Bool → Bool → Rat) :
    recover (matrix c) = c ∧ matrix (recover m) = m := by
  constructor
  · obtain ⟨a,b,e,f⟩ := c
    simp [recover, matrix, act, one, shift, modulation, mul, signed, basis]
    grind
  · funext i j
    cases i <;> cases j <;> simp [recover, matrix, act, one, shift, modulation, mul, signed, basis] <;>
      grind

abbrev Matrix := Bool → Bool → Rat

def product (m n : Matrix) (i j : Bool) : Rat :=
  m i false * n false j + m i true * n true j

/-- The twisted product in the ordered basis I, X, Z, XZ, where ZX = -XZ. -/
def twisted (g h : Coeff) : Coeff :=
  ⟨g.ident*h.ident + g.move*h.move + g.clock*h.clock - g.mixed*h.mixed,
   g.ident*h.move + g.move*h.ident - g.clock*h.mixed + g.mixed*h.clock,
   g.ident*h.clock + g.clock*h.ident + g.move*h.mixed - g.mixed*h.move,
   g.ident*h.mixed + g.mixed*h.ident + g.move*h.clock - g.clock*h.move⟩

def adjointCoeffs (c : Coeff) : Coeff := ⟨c.ident, c.move, c.clock, -c.mixed⟩

theorem matrix_twisted_and_transpose (g h : Coeff) :
    matrix (twisted g h) = product (matrix g) (matrix h) ∧
      matrix (adjointCoeffs g) = (fun i j => matrix g j i) := by
  constructor <;> funext i j <;> cases i <;> cases j <;>
    simp [matrix, product, twisted, adjointCoeffs, act, one, shift, modulation, mul, signed, basis] <;>
    grind

/-- Real and imaginary parts of Gaussian-rational matrix multiplication. -/
def gaussianProduct (m n : Matrix × Matrix) (i j : Bool) : Rat × Rat :=
  (product m.1 n.1 i j - product m.2 n.2 i j,
   product m.1 n.2 i j + product m.2 n.1 i j)

private theorem trace_product (m n : Matrix) :
    product m n false false + product m n true true =
      product n m false false + product n m true true := by
  unfold product
  grind

/-- Even equality of just the two diagonal entries of a commutator to one
scalar forces that scalar to vanish. Thus no finite clock here realizes a
nonzero infinitesimal canonical commutator. -/
theorem gaussian_commutator_constant_diagonal (m n : Matrix × Matrix) (r s : Rat)
    (diag : ∀ i, (gaussianProduct m n i i).1 - (gaussianProduct n m i i).1 = r ∧
      (gaussianProduct m n i i).2 - (gaussianProduct n m i i).2 = s) :
    r = 0 ∧ s = 0 := by
  have h0 := diag false
  have h1 := diag true
  simp only [gaussianProduct] at h0 h1
  have rr := trace_product m.1 n.1
  have ii := trace_product m.2 n.2
  have ri := trace_product m.1 n.2
  have ir := trace_product m.2 n.1
  grind

def adjoint (a : Matrix × Matrix) : Matrix × Matrix :=
  (fun i j => a.1 j i, fun i j => -a.2 j i)

def meanDiagonal (a : Bool → Bool → Rat × Rat) : Rat × Rat :=
  (((a false false).1 + (a true true).1) / 2, ((a false false).2 + (a true true).2) / 2)

private def columnMass (a : Matrix × Matrix) (j : Bool) : Rat :=
  (a.1 false j)^2 + (a.2 false j)^2 + (a.1 true j)^2 + (a.2 true j)^2

private theorem squareFacts (x : Rat) : 0 ≤ x^2 ∧ (x^2 = 0 → x = 0) := by
  rw [Rat.pow_succ]
  have h := Rat.nonneg_total x
  rcases h with h | h
  · have := Rat.mul_nonneg h h
    grind
  · have := Rat.mul_nonneg h h
    grind

private theorem columnMass_nonneg (a : Matrix × Matrix) (j : Bool) : 0 ≤ columnMass a j := by
  have := (squareFacts (a.1 false j)).1
  have := (squareFacts (a.2 false j)).1
  have := (squareFacts (a.1 true j)).1
  have := (squareFacts (a.2 true j)).1
  unfold columnMass
  grind

private theorem zero_column (a : Matrix × Matrix) (j : Bool) (h : columnMass a j = 0) :
    ∀ i, a.1 i j = 0 ∧ a.2 i j = 0 := by
  have := squareFacts (a.1 false j)
  have := squareFacts (a.2 false j)
  have := squareFacts (a.1 true j)
  have := squareFacts (a.2 true j)
  unfold columnMass at h
  intro i
  cases i <;> grind

/-- The ordinary normalized matrix trace evaluated on A* A is a faithful positive form. -/
theorem mean_trace_adjoint_square (a : Matrix × Matrix) :
    let τ := meanDiagonal (gaussianProduct (adjoint a) a)
    0 ≤ τ.1 ∧ τ.2 = 0 ∧ (τ.1 = 0 ↔ ∀ i j, a.1 i j = 0 ∧ a.2 i j = 0) := by
  have hdiag : meanDiagonal (gaussianProduct (adjoint a) a) =
      ((columnMass a false + columnMass a true)/2, 0) := by
    apply Prod.ext <;> simp [meanDiagonal, gaussianProduct, adjoint, product, columnMass,
      Rat.pow_succ] <;> grind
  rw [hdiag]
  dsimp
  have h0 := columnMass_nonneg a false
  have h1 := columnMass_nonneg a true
  refine ⟨by grind, rfl, ?_⟩
  constructor
  · intro h i j
    cases j
    · exact zero_column a false (by grind) i
    · exact zero_column a true (by grind) i
  · intro h
    have hf (i j) := (h i j).1
    have hi (i j) := (h i j).2
    simp [columnMass, hf, hi, Rat.pow_succ] <;> grind

end JTAlgebraAudit.Weyl

namespace JTAlgebraAudit.Sources

open JTAlgebraAudit.Weyl

/-- An affine source on a first-order clock link, with one independent bit
each for momentum, the two endpoint coordinates and the constant action. -/
structure Edge where
  momentum : Bool
  incoming : Bool
  outgoing : Bool
  constant : Bool
  deriving DecidableEq

def kinetic (x y p : Bool) : Bool := p && (y ^^ x)

def deformation (e : Edge) (x y p : Bool) : Bool :=
  (e.momentum && p) ^^ (e.incoming && x) ^^ (e.outgoing && y) ^^ e.constant

def phase (e : Edge) (x y p : Bool) : Bool := kinetic x y p ^^ deformation e x y p

def label (e : Edge) : Label :=
  ⟨e.momentum, e.incoming ^^ e.outgoing, e.constant ^^ (e.outgoing && e.momentum)⟩

/-- Exact momentum sum on a link, normalized by its two momentum labels. -/
theorem momentum_sum_twice_weyl_entry (e : Edge) (x y : Bool) :
    signed (phase e x y false) 1 + signed (phase e x y true) 1 =
      act (label e) (Weyl.basis x) y + act (label e) (Weyl.basis x) y := by
  obtain ⟨a,b,c,k⟩ := e
  cases a <;> cases b <;> cases c <;> cases k <;> cases x <;> cases y <;>
    simp [act, Weyl.basis, label, phase, kinetic, deformation, signed] <;> grind

/-- An endpoint coordinate translation and a scalar choice of boundary phase. -/
structure Frame where
  offset : Bool
  phaseBit : Bool
  deriving DecidableEq

def fixedFrame : Frame := ⟨false, false⟩

def frameLabel (f : Frame) : Label := ⟨f.offset, false, f.phaseBit⟩

/-- Pullback by q-translation at each node and an independent momentum
translation on the link, with the phase difference of the two boundary frames. -/
def change (e : Edge) (l r : Frame) (t : Bool) : Edge :=
  let a := e.momentum ^^ l.offset ^^ r.offset
  ⟨a, e.incoming ^^ t, e.outgoing ^^ t,
   e.constant ^^ (e.incoming && l.offset) ^^ (e.outgoing && r.offset) ^^
     (t && a) ^^ l.phaseBit ^^ r.phaseBit⟩

theorem shifted_link_action (e : Edge) (l r : Frame) (t x y p : Bool) :
    phase (change e l r t) x y p =
      (phase e (x ^^ l.offset) (y ^^ r.offset) (p ^^ t) ^^ l.phaseBit ^^ r.phaseBit) := by
  obtain ⟨a, b, d, c⟩ := e
  obtain ⟨u, v⟩ := l
  obtain ⟨w, z⟩ := r
  revert a b d c u v w z t x y p
  decide

/-- With coordinate and momentum shifts, the compensating source changes by
the pulled-back deformation plus the difference of the two kinetic actions. -/
theorem shifted_deformation_difference (e : Edge) (l r : Frame) (t x y p : Bool) :
    deformation (change e l r t) x y p =
      (deformation e (x ^^ l.offset) (y ^^ r.offset) (p ^^ t) ^^
       kinetic (x ^^ l.offset) (y ^^ r.offset) (p ^^ t) ^^ kinetic x y p ^^
       l.phaseBit ^^ r.phaseBit) := by
  have h := shifted_link_action e l r t x y p
  simp only [phase] at h
  grind

private theorem changed_label (e : Edge) (l r : Frame) (t : Bool) :
    label (change e l r t) = mul (frameLabel r) (mul (label e) (frameLabel l)) := by
  obtain ⟨a, b, d, c⟩ := e
  obtain ⟨u, v⟩ := l
  obtain ⟨w, z⟩ := r
  revert a b d c u v w z t
  decide

private theorem undo_frame (f : Frame) (k : Label) :
    mul (frameLabel f) (mul (frameLabel f) k) = k := by
  rw [← mul_assoc]
  have hf : mul (frameLabel f) (frameLabel f) = one := by
    obtain ⟨x, c⟩ := f
    cases x <;> cases c <;> decide
  rw [hf, one_mul]

def evolve : List Edge → Label
  | [] => one
  | e :: es => mul (evolve es) (label e)

def relative (reference : Label) (es : List Edge) : Label :=
  mul (inv reference) (evolve es)

/-- A one-link source realizes each element of the signed Weyl image. -/
theorem one_link_realizes_label (g : Label) : ∃ e : Edge, evolve [e] = g := by
  refine ⟨⟨g.shift, g.modulation, false, g.phase⟩, ?_⟩
  cases g
  simp [evolve, one_mul, label]

private theorem evolve_join (xs ys : List Edge) :
    evolve (xs ++ ys) = mul (evolve ys) (evolve xs) := by
  induction xs with
  | nil => simp [evolve, mul_one]
  | cons e es ih => simp [evolve, ih, mul_assoc]

/-- A time slice carries its physical source, right frame and momentum shift.
The left frame comes from its predecessor, so the shared cut matches exactly. -/
structure Slice where
  edge : Edge
  right : Frame
  pShift : Bool

def changedEdges : Frame → List Slice → List Edge
  | _, [] => []
  | l, h :: rest => change h.edge l h.right h.pShift :: changedEdges h.right rest

def lastFrame : Frame → List Slice → Frame
  | l, [] => l
  | _, h :: rest => lastFrame h.right rest

theorem endpoint_covariance (ss : List Slice) (l : Frame) :
    evolve (changedEdges l ss) =
      mul (frameLabel (lastFrame l ss)) (mul (evolve (ss.map Slice.edge)) (frameLabel l)) := by
  induction ss generalizing l with
  | nil =>
    simp only [changedEdges, lastFrame, List.map_nil, evolve, one_mul]
    obtain ⟨x, c⟩ := l
    cases x <;> cases c <;> decide
  | cons h tail ih =>
    simp only [changedEdges, lastFrame, List.map_cons, evolve, ih h.right, changed_label,
      mul_assoc, undo_frame]

theorem fixed_endpoint_field_shift (reference : Label) (ss : List Slice)
    (h : lastFrame fixedFrame ss = fixedFrame) :
    act (relative reference (changedEdges fixedFrame ss)) =
      act (relative reference (ss.map Slice.edge)) := by
  simp only [relative, endpoint_covariance, h]
  change act (mul (inv reference) (mul one (mul _ one))) = _
  rw [mul_one, one_mul]

def add (e f : Edge) : Edge :=
  ⟨e.momentum ^^ f.momentum, e.incoming ^^ f.incoming,
   e.outgoing ^^ f.outgoing, e.constant ^^ f.constant⟩

theorem deformation_add (e f : Edge) (x y p : Bool) :
    deformation (add e f) x y p = (deformation e x y p ^^ deformation f x y p) := by
  obtain ⟨a, b, d, c⟩ := e
  obtain ⟨a₂, b₂, d₂, c₂⟩ := f
  revert a b d c a₂ b₂ d₂ c₂ x y p
  decide

/-- Each list holds a background and its source perturbation on the same mesh. -/
abbrev Block := List (Edge × Edge)

def background (b : Block) : List Edge := b.map Prod.fst

def perturbed (b : Block) : List Edge := b.map fun z => add z.1 z.2

private theorem inv_product (g h : Label) : inv (mul g h) = mul (inv h) (inv g) := by
  obtain ⟨a, b, c⟩ := g
  obtain ⟨d, e, f⟩ := h
  revert a b c d e f
  decide

private theorem inverse_inverse (g : Label) : inv (inv g) = g := by
  obtain ⟨a, b, c⟩ := g
  revert a b c
  decide

private theorem cancel_right_pair (g h : Label) : mul g (mul (inv g) h) = h := by
  rw [← mul_assoc, mul_inv, one_mul]

private theorem cancel_left_pair (g h : Label) : mul (inv g) (mul g h) = h := by
  rw [← mul_assoc, inv_mul, one_mul]

/-- Arbitrary backgrounds before and after the cut; F is supported after it
and G before it. The reference evolution can itself be a deformed history. -/
theorem ordered_relative_factorization (ref : Label) (early late : Block) :
    mul (relative ref (background early ++ perturbed late))
      (mul (inv (relative ref (background early ++ background late)))
        (relative ref (perturbed early ++ background late))) =
      relative ref (perturbed early ++ perturbed late) := by
  simp only [relative, evolve_join, inv_product, inverse_inverse, mul_assoc,
    cancel_right_pair, cancel_left_pair]

/-- Two adjacent idle links acquire two actual translations under a change at
their common vertex. The nonzero link changes cancel in the total amplitude. -/
theorem internal_translation_of_idle_pair :
    let idle : Edge := ⟨false, false, false, false⟩
    let moved : Frame := ⟨true, false⟩
    let links := changedEdges fixedFrame [⟨idle, moved, false⟩, ⟨idle, fixedFrame, false⟩]
    links.map label = [shift, shift] ∧ evolve links = one ∧ shift ≠ one := by
  decide

/-- The two time orders of a shift and a modulation give opposite amplitudes
between the very same initial and final basis states. -/
theorem two_link_order_changes_amplitude :
    let x : Edge := ⟨true, false, false, false⟩
    let z : Edge := ⟨false, true, false, false⟩
    act (evolve [x,z]) (Weyl.basis false) true = -1 ∧
      act (evolve [z,x]) (Weyl.basis false) true = 1 := by
  decide

end JTAlgebraAudit.Sources

namespace JTAlgebraAudit.Corner

/-- Real and imaginary coordinates over the rationals. -/
abbrev Amplitude := Rat × Rat

private def turn (z : Amplitude) : Amplitude := (-z.2, z.1)
private def unturn (z : Amplitude) : Amplitude := (z.2, -z.1)

/-- A quarter-turn applied to a shared corner. The two charges are independent
before matching and the two orientations are opposite. -/
def shared (left right : Bool) (z : Amplitude) : Amplitude :=
  let incoming := if left then unturn z else z
  if right then turn incoming else incoming

/-- Average over four orientations of the finite boost character. -/
def average (left right : Bool) (z : Amplitude) : Amplitude :=
  let u := shared left right
  let w := u z
  let v := u w
  let t := u v
  ((z.1 + w.1 + v.1 + t.1) / 4, (z.2 + w.2 + v.2 + t.2) / 4)

theorem shared_average_selects_equal_charges (left right : Bool) (z : Amplitude) :
    average left right z = if left = right then z else (0, 0) := by
  obtain ⟨r, i⟩ := z
  cases left <;> cases right <;> apply Prod.ext <;>
    simp [average, shared, turn, unturn] <;> grind

/-- Charge matching is equivalent to invariance of a whole two-leg wavefunction. -/
theorem shared_fixed_iff_off_diagonal_zero (ψ : Bool → Bool → Amplitude) :
    (∀ l r, shared l r (ψ l r) = ψ l r) ↔
    (∀ l r, l ≠ r → ψ l r = (0, 0)) := by
  constructor
  · intro h l r hlr
    have hfix := h l r
    have hav : average l r (ψ l r) = ψ l r := by
      simp only [average, hfix]
      apply Prod.ext <;> dsimp <;> grind
    rw [shared_average_selects_equal_charges, ite_eq_right hlr] at hav
    exact hav.symm
  · intro h l r
    by_cases heq : l = r
    · subst r
      cases l <;> simp [shared, turn, unturn]
    · rw [h l r heq]
      cases l <;> cases r <;> simp [shared, turn, unturn]

/-- The right leg by itself still acts on a nonzero matched charge. -/
theorem matched_and_relative_quarter_turn :
    shared true true (1, 0) = (1, 0) ∧ shared false true (1, 0) = (0, 1) := by
  decide

end JTAlgebraAudit.Corner

namespace JTAlgebraAudit.Clock

/-- The two equal subdivisions at each refinement of a single clock window. -/
def Grid : Nat → Type
  | 0 => Unit
  | n+1 => Bool × Grid n

instance gridDecEq : (n : Nat) → DecidableEq (Grid n)
  | 0 => inferInstanceAs (DecidableEq Unit)
  | n+1 =>
    letI : DecidableEq (Grid n) := gridDecEq n
    inferInstanceAs (DecidableEq (Bool × Grid n))

private def sign (b : Bool) : Int := if b then -1 else 1

/-- A real phase on equally weighted clock bins (Walsh characters). -/
def wave : (n : Nat) → Grid n → Grid n → Int
  | 0, _, _ => 1
  | n+1, a, x => sign (a.1 && x.1) * wave n a.2 x.2

def binSum : (n : Nat) → (Grid n → Int) → Int
  | 0, f => f ()
  | n+1, f => binSum n (fun x => f (false, x)) + binSum n (fun x => f (true, x))

private theorem binSum_scale (n : Nat) (c : Int) (f : Grid n → Int) :
    binSum n (fun x => c * f x) = c * binSum n f := by
  induction n with
  | zero => rfl
  | succ n ih =>
    simp only [binSum]
    rw [ih, ih, Int.mul_add]

theorem wave_pointwise_square (n : Nat) (a x : Grid n) : wave n a x * wave n a x = 1 := by
  induction n with
  | zero => rfl
  | succ n ih =>
    obtain ⟨b, bs⟩ := a
    obtain ⟨d, ds⟩ := x
    have hs := ih bs ds
    cases b <;> cases d <;> simp [wave, sign] <;> grind

theorem wave_bin_overlap (n : Nat) (a b : Grid n) :
    binSum n (fun x => wave n a x * wave n b x) = if a = b then (2 : Int)^n else 0 := by
  induction n with
  | zero => cases a; cases b; decide
  | succ n ih =>
    obtain ⟨p, a⟩ := a
    obtain ⟨q, b⟩ := b
    have first : binSum n (fun x => wave (n+1) (p, a) (false, x) * wave (n+1) (q, b) (false, x)) =
        binSum n (fun x => wave n a x * wave n b x) := by simp [wave, sign]
    have second : binSum n (fun x => wave (n+1) (p, a) (true, x) * wave (n+1) (q, b) (true, x)) =
        (sign p * sign q) * binSum n (fun x => wave n a x * wave n b x) := by
      rw [← binSum_scale]
      congr 1
      funext x
      simp only [wave, Bool.and_true]
      grind
    change _ + _ = _
    rw [first, second, ih]
    cases p <;> cases q <;> by_cases h : a = b <;>
      simp [h, sign, Int.pow_succ] <;> grind

end JTAlgebraAudit.Clock

namespace JTAlgebraAudit.Joint

open JTAlgebraAudit.Weyl JTAlgebraAudit.Corner

/-- A fixed pair of charge labels, carrying the two clock coordinates. -/
abbrev Packet := Bool → Amplitude

def clockOp (g : Label) (v : Packet) (x : Bool) : Amplitude :=
  (act g (fun y => (v y).1) x, act g (fun y => (v y).2) x)

def boost (charges : Bool × Bool) (v : Packet) (x : Bool) : Amplitude :=
  shared charges.1 charges.2 (v x)

private theorem clockOp_mul (g h : Label) (v : Packet) :
    clockOp g (clockOp h v) = clockOp (mul g h) v := by
  funext x
  simp [clockOp, act_mul]

theorem clock_commutes_with_corner_turn (g : Label) (lr : Bool × Bool) (v : Packet) :
    clockOp g (boost lr v) = boost lr (clockOp g v) := by
  obtain ⟨l,r⟩ := lr
  funext x
  cases l <;> cases r <;> simp [clockOp, boost, shared, act, signed, turn, unturn] <;>
    split <;> simp

private theorem undo_boost (c : Bool × Bool) (v : Packet) :
    boost c.swap (boost c v) = v := by
  obtain ⟨l,r⟩ := c
  funext x
  cases l <;> cases r <;> simp [boost, shared, turn, unturn]

/-- Express a clock history in the two exterior corner frames. -/
def framed (i o : Bool × Bool) (g : Label) (v : Packet) : Packet :=
  boost o (clockOp g (boost i.swap v))

theorem framed_histories_sew (i mid o : Bool × Bool) (early late : Label) (v : Packet) :
    framed mid o late (framed i mid early v) = framed i o (mul late early) v := by
  simp only [framed, undo_boost, clockOp_mul]

end JTAlgebraAudit.Joint

namespace JTAlgebraAudit.Modes

/-- Column functions on the same two boundary configurations as the signed Weyl action. -/
abbrev Wave := Bool → Rat

def traceTwo (T : Wave → Wave) : Rat := T (Weyl.basis false) false + T (Weyl.basis true) true

/-- Energies 0 and 1, cylinder parameter q, and diagonal boundary filter g. -/
def filterCylinder (g : Bool → Rat) (q : Rat) (v : Wave) (x : Bool) : Rat :=
  g x * (if x then q else 1) * v x

theorem two_level_cylinder_sewing (g h : Bool → Rat) (q r : Rat) (v : Wave) :
    filterCylinder g q (filterCylinder h r v) =
      filterCylinder (fun x => g x * h x) (q*r) v := by
  funext x
  cases x <;> simp only [filterCylinder, Bool.false_eq_true, ↓reduceIte] <;> grind

private theorem traceTwo_entries (g : Bool → Rat) (q : Rat) (T : Wave → Wave) :
    traceTwo (fun v => filterCylinder g q (T v)) =
      g false * T (Weyl.basis false) false + g true * q * T (Weyl.basis true) true := by
  simp [traceTwo, filterCylinder]

/-- Closing after any insertion with diagonal coefficients in [-1,1] is
    bounded on both sides by the identity closure with the same filter. -/
theorem two_level_filtered_closure_bound (g : Bool → Rat) (q : Rat) (T : Wave → Wave)
    (hg : ∀ i, 0 ≤ g i) (hq : 0 ≤ q)
    (hd : ∀ i, -1 ≤ T (Weyl.basis i) i ∧ T (Weyl.basis i) i ≤ 1) :
    let closed := traceTwo (fun v => filterCylinder g q (T v))
    let z := traceTwo (filterCylinder g q)
    (-z ≤ closed ∧ closed ≤ z ∧ z = g false + q * g true) := by
  dsimp only
  rw [traceTwo_entries g q T]
  have hz : traceTwo (filterCylinder g q) = g false + q * g true := by
    simp [traceTwo, Weyl.basis, filterCylinder, Rat.mul_comm]
  rw [hz]
  have p := hg false
  have h := Rat.mul_nonneg (hg true) hq
  have h₁ := Rat.mul_le_mul_of_nonneg_left (hd false).1 p
  have h₂ := Rat.mul_le_mul_of_nonneg_left (hd false).2 p
  have h₃ := Rat.mul_le_mul_of_nonneg_left (hd true).1 h
  have h₄ := Rat.mul_le_mul_of_nonneg_left (hd true).2 h
  grind

/-- Extend an operator without changing the spectator label. -/
def onCopies {ι : Type} (T : Wave → Wave) (v : ι → Wave) (j : ι) : Wave := T (v j)

theorem copy_action_composition_and_injectivity (ι : Type) (w : ι)
    (S T : Wave → Wave) :
    onCopies (ι := ι) (fun v => S (T v)) = (fun v => onCopies S (onCopies T v)) ∧
    (onCopies (ι := ι) S = onCopies T ↔ S = T) := by
  constructor
  · rfl
  · constructor
    · intro h
      funext v
      exact congrArg (fun op => op (fun _ => v) w) h
    · intro h
      rw [h]

/-- Sum diagonal entries over all binary occupation vectors, using both
    alternatives at each mode, and the two possible states of the boundary.
    The filter and Boltzmann weight are applied at the resulting total energy. -/
def cutTrace (g : Nat → Rat) (q : Rat) : List Nat → Nat → Rat
  | [], e => g e * q^e + g (e+1) * q^(e+1)
  | d :: ds, e => cutTrace g q ds e + cutTrace g q ds (e+d)

def modeProduct (q : Rat) : List Nat → Rat
  | [] => 1
  | d :: ds => (1 + q^d) * modeProduct q ds

private theorem rat_pow_add (q : Rat) (k l : Nat) : q^(k+l) = q^k*q^l := by
  induction l with
  | zero => simp
  | succ l ih =>
    rw [Nat.add_succ, Rat.pow_succ, Rat.pow_succ q l, ih, Rat.mul_assoc]

theorem occupation_sum_factors (q : Rat) (costs : List Nat) (e : Nat) :
    cutTrace (fun _ => 1) q costs e = q^e * (1+q) * modeProduct q costs := by
  induction costs generalizing e with
  | nil => simp [cutTrace, modeProduct, Rat.pow_succ, Rat.mul_add]
  | cons d ds ih =>
    simp only [cutTrace, modeProduct, ih, rat_pow_add]
    grind

/-- The energy-zero filter still includes both occupations of every zero-cost mode. -/
theorem zero_cost_filtered_trace (g : Nat → Rat) (q : Rat) (n : Nat) :
    cutTrace g q (List.replicate n 0) 0 = (2:Rat)^n * (g 0 + g 1*q) := by
  induction n with
  | zero => simp [cutTrace, Rat.mul_one]
  | succ n ih =>
    rw [List.replicate_succ, cutTrace, Nat.add_zero, ih, Rat.pow_succ]
    grind

private theorem nat_lt_rat_two_pow (n : Nat) : (n : Rat) < (2:Rat)^n := by
  have h := Rat.natCast_lt_natCast.mpr (Nat.lt_two_pow_self (n := n))
  have two : ((2 : Nat) : Rat) = 2 := by grind
  simpa only [Rat.natCast_pow, two] using h

theorem zero_energy_filter_exceeds_cutoff (q : Rat) (n : Nat) :
    (n:Rat) < cutTrace (fun e => if e = 0 then 1 else 0) q (List.replicate n 0) 0 := by
  rw [zero_cost_filtered_trace]
  simpa [Rat.add_zero] using nat_lt_rat_two_pow n

/-- Each subsequent binary spectator costs twice the preceding one. -/
def dyadicCosts : Nat → List Nat
  | 0 => []
  | n+1 => 2^n :: dyadicCosts n

private theorem dyadic_product_telescopes (q : Rat) (n : Nat) :
    (1-q) * modeProduct q (dyadicCosts n) = 1 - q^(2^n) := by
  induction n with
  | zero => simp [modeProduct, dyadicCosts]
  | succ n ih =>
    have hpow : 2^(n+1) = 2^n + 2^n := by rw [Nat.pow_succ]; omega
    rw [hpow, rat_pow_add]
    simp only [dyadicCosts, modeProduct]
    grind

/-- Uniform positive-length heat bound and exact cutoff error after clearing
    the positive factor 1-q. At zero length each of the 2^(n+1) joint states counts. -/
theorem dyadic_heat_bound_and_remainder (q : Rat) (hq : 0 < q) (h1 : q < 1) (n : Nat) :
    let z := cutTrace (fun _ => 1) q (dyadicCosts n) 0
    z < (1+q)/(1-q) ∧ (1+q) - (1-q)*z = (1+q)*q^(2^n) := by
  dsimp only
  rw [occupation_sum_factors]
  have ht := dyadic_product_telescopes q n
  have hp := Rat.pow_pos (n := 2^n) hq
  have hprod := Rat.mul_pos (show 0 < 1+q by grind) hp
  have hex : ((1+q) * modeProduct q (dyadicCosts n))*(1-q) = (1+q)*(1 - q^(2^n)) := by
    rw [← ht]
    grind
  constructor
  · apply (Rat.lt_div_iff (by grind : 0 < 1-q)).mpr
    grind
  · grind

private theorem ones_occupations (costs : List Nat) : modeProduct 1 costs = (2:Rat)^costs.length := by
  induction costs with
  | nil => simp [modeProduct]
  | cons d ds ih =>
    have h : (1:Rat)^d = 1 := by induction d with
      | zero => rfl
      | succ d ih => rw [Rat.pow_succ, ih]; simp
    simp [modeProduct, h, ih, Rat.pow_succ, Rat.mul_comm] <;> grind

theorem unfiltered_unit_trace_counts_all_occupations (costs : List Nat) :
    cutTrace (fun _ => 1) 1 costs 0 = (2:Rat)^(costs.length+1) := by
  rw [occupation_sum_factors, ones_occupations, Rat.pow_succ]
  grind

/-- Discrete positive cell masses of b db on b in [2^(-j-1),2^(-j)]. -/
def collarMass (j : Nat) : Rat := (3/8)*(1/4:Rat)^j

def collarSum (D : Nat → Rat) : Nat → Rat
  | 0 => 0
  | k+1 => collarSum D k + collarMass k * D k

theorem constant_collar_mass_remainder (n : Nat) :
    (1/2:Rat) - collarSum (fun _ => 1) n = (1/2:Rat)*(1/4:Rat)^n := by
  induction n with
  | zero => simp [collarSum] <;> grind
  | succ n ih => rw [collarSum, collarMass, Rat.pow_succ]; grind

private theorem reciprocal_four_powers (n : Nat) : (1/4:Rat)^n * (4:Rat)^n = 1 := by
  induction n with
  | zero => simp
  | succ k ih => rw [Rat.pow_succ, Rat.pow_succ]; grind

theorem collar_mass_lower_bound (D : Nat → Rat) (hg : ∀ j, (4:Rat)^j ≤ D j) (n : Nat) :
    (3/8:Rat)*(n:Rat) ≤ collarSum D n := by
  induction n with
  | zero => simp [collarSum] <;> grind
  | succ n ih =>
    have hcancel := reciprocal_four_powers n
    have hpos : 0 ≤ (1/4:Rat)^n := Rat.pow_nonneg (by grind)
    have hm := Rat.mul_le_mul_of_nonneg_left (hg n) hpos
    rw [Rat.natCast_add, collarSum, collarMass]
    grind

/-- A flip transfers a wave between two different spectator labels. -/
def flipCopy (v : Bool → Wave) (i : Bool) : Wave := v (!i)

theorem copy_flip_commutes_but_is_outside_lift :
    (∀ T : Wave → Wave, ∀ v, flipCopy (onCopies T v) = onCopies T (flipCopy v)) ∧
    (∀ T : Wave → Wave, flipCopy ≠ onCopies T) := by
  constructor
  · intro T v
    rfl
  · intro T h
    let z : Wave := fun _ => 0
    let u : Bool → Wave := fun i _ => if i then 1 else 0
    have null := congrArg (fun op => op (fun _ => z) false false) h
    have occupied := congrArg (fun op => op u false false) h
    change 0 = T z false at null
    change 1 = T z false at occupied
    grind

end JTAlgebraAudit.Modes
