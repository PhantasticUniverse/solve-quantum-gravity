-- SPDX-License-Identifier: MIT
import Init

/-! Finite spectral coordinates and the compression of a signal to the
orthogonal head and tail of one accepted vector. All masses are rational. -/
namespace J05Pincer

private theorem sq_nonneg (x : Rat) : 0 ≤ x*x := by
  by_cases h : 0 ≤ x
  · exact Rat.mul_nonneg h h
  · have := Rat.mul_nonneg (show 0 ≤ -x by grind) (show 0 ≤ -x by grind)
    grind

/-- Each spectral coordinate stores its eigenvalue and its real amplitude.
Complex coordinates may be split into their two real coordinates. -/
structure Mode where
  level : Rat
  amp : Rat

def mass (v : List Mode) := (v.map fun x => x.amp*x.amp).sum

def energy (v : List Mode) := (v.map fun x => x.level*(x.amp*x.amp)).sum

def head (L : Rat) (v : List Mode) := v.filter fun x => decide (x.level ≤ L)

def tail (L : Rat) (v : List Mode) := v.filter fun x => decide (L < x.level)

theorem spectral_split (v : List Mode) (L : Rat) (h : ∀ x ∈ v, 0 ≤ x.level) :
    mass (head L v) + mass (tail L v) = mass v ∧
    L * mass (tail L v) ≤ energy v := by
  induction v with
  | nil => simp [head, tail, mass, energy]; grind
  | cons x v ih =>
    obtain ⟨he, hb⟩ := ih (by intro a ha; exact h a (by simp [ha]))
    have hx := h x (by simp)
    have hs := sq_nonneg x.amp
    have hp := Rat.mul_nonneg hx hs
    by_cases hh : x.level ≤ L
    · have h' : ¬L < x.level := by grind
      simp only [head, tail, mass, energy] at *
      simp [hh, h']; grind
    · have h' : L < x.level := by grind
      have := Rat.mul_le_mul_of_nonneg_right (Rat.le_of_lt h') hs
      simp only [head, tail, mass, energy] at *
      simp [hh, h']; grind

theorem compact_tail_and_floor (v : List Mode) (E L : Rat)
    (hn : ∀ x ∈ v, 0 ≤ x.level) (hu : mass v = 1)
    (hE : energy v ≤ E) (hL : E < L) (hpos : 0 < L) :
    mass (tail L v) ≤ E/L ∧ 1-E/L ≤ mass (head L v) ∧ 0 < 1-E/L := by
  obtain ⟨he,hb⟩ := spectral_split v L hn
  have hd := Rat.div_mul_cancel (a := E) (Rat.ne_of_gt hpos)
  have ht : mass (tail L v) ≤ E/L := Rat.le_of_mul_le_mul_right (by grind) hpos
  have := (Rat.div_lt_iff hpos).mpr (show E < 1*L by grind)
  grind

/-- Compression in the two (unnormalized) orthogonal directions. The head
has mass s, the tail t. Their measured diagonal masses are x and w; k is
the real off-diagonal matrix element. -/
def Effect (s t x w k : Rat) : Prop := ∀ r q : Rat,
  0 ≤ x*r*r+2*k*r*q+w*q*q ∧ x*r*r+2*k*r*q+w*q*q ≤ s*r*r+t*q*q

private theorem quadratic_cs (x w k : Rat)
    (h : ∀ r q : Rat, 0 ≤ x*r*r+2*k*r*q+w*q*q) : k*k ≤ x*w := by
  have hx := h 1 0
  have hw := h 0 1
  by_cases hp : 0 < x
  · have test := h (-k) x
    apply Classical.byContradiction
    intro hn
    have bad := Rat.mul_pos hp (show 0 < k*k-x*w by grind)
    grind
  · have test := h (-(w+1)) k
    have hzero : x = 0 := by grind
    subst x
    have hs := sq_nonneg k
    have := Rat.mul_nonneg (show 0 ≤ w by grind) hs
    grind

theorem effect_cs {s t x w k : Rat} (h : Effect s t x w k) :
    k*k ≤ x*w ∧ k*k ≤ (s-x)*(t-w) := by
  constructor
  · exact quadratic_cs x w k (fun r q => (h r q).1)
  · have c := quadratic_cs (s-x) (t-w) (-k) (by
      intro r q
      have := (h r q).2
      grind)
    grind

/-- Radical-free epigraph for α>t. The first disjunct preserves the sign
lost by squaring the radical inequality. -/
def pincer (a t p : Rat) : Prop :=
  let d := a*(1-t)+(1-a)*t-p
  d ≤ 0 ∨ d*d ≤ 4*(a*(1-t))*((1-a)*t)

private theorem sq_mono {d e : Rat} (hd : 0 ≤ d) (h : d ≤ e) :
    d*d ≤ e*e := by
  have := Rat.mul_nonneg (show 0 ≤ e-d by grind) (show 0 ≤ e+d by grind)
  grind

private theorem pincer_mono_signal {a t p e : Rat} (hp : pincer a t p)
    (h : p ≤ e) : pincer a t e := by
  unfold pincer at *
  dsimp only at *
  rcases hp with hp | hp
  · left; grind
  · by_cases hd : a*(1-t)+(1-a)*t-e ≤ 0
    · exact Or.inl hd
    · right
      have := sq_mono (show 0 ≤ a*(1-t)+(1-a)*t-e by grind)
        (show a*(1-t)+(1-a)*t-e ≤ a*(1-t)+(1-a)*t-p by grind)
      grind

/-- Solve the two determinant inequalities without selecting square roots.
The threshold w=(1-a)t separates the active constraint of the effect
from that of its complement. -/
private theorem sharp_compression (a t w k : Rat) (ht : 0 ≤ t) (ha : t < a)
    (hu : a ≤ 1) (h : Effect (1-t) t (a*(1-t)) w k) :
    pincer a t (a*(1-t)+2*k+w) := by
  let x := a*(1-t)
  let y := (1-a)*t
  change Effect (1-t) t x w k at h
  change x+y-(x+2*k+w) ≤ 0 ∨ (x+y-(x+2*k+w))*(x+y-(x+2*k+w)) ≤ 4*x*y
  have hx : 0 ≤ x := Rat.mul_nonneg (by grind) (by grind)
  have hy : 0 ≤ y := Rat.mul_nonneg (by grind) ht
  have hyx : y ≤ x := by dsimp [y,x]; grind
  obtain ⟨h₁,h₂⟩ := effect_cs h
  have hab := (h 1 1).1
  have hw := (h 0 1).1
  by_cases hd : x+y-(x+2*k+w) ≤ 0
  · exact Or.inl hd
  right
  by_cases hw' : w ≤ y
  · have prod := Rat.mul_nonneg (show 0 ≤ y-w by grind)
      (show 0 ≤ 4*x - (y-w) + 4*k by grind)
    grind
  · have hh : 0 ≤ (1-t)-x := (by have := (h 1 0).2; grind)
    have prod := Rat.mul_le_mul_of_nonneg_left (show t-w ≤ t-y by grind) hh
    have id : ((1-t)-x)*(t-y)=x*y := by dsimp [x,y]; grind
    have := sq_mono (show 0 ≤ x+y-(x+2*k+w) by grind)
      (show x+y-(x+2*k+w) ≤ -2*k by grind)
    grind

/-- The actual head brightness can exceed its stated lower bound. Scaling
the effect down attains that lower bound while decreasing the signal. -/
theorem sharp_escape_pincer {a t x w k ε : Rat} (ht : 0 ≤ t) (ha : t < a)
    (hu : a ≤ 1) (h : Effect (1-t) t x w k) (hb : a*(1-t) ≤ x)
    (he : x+2*k+w ≤ ε) : pincer a t ε := by
  have half := h 1 1
  have htarget := Rat.mul_pos (show 0 < a by grind) (show 0 < 1-t by grind)
  have hx : 0 < x := by grind
  let f := (a*(1-t))/x
  have hf : f*x = a*(1-t) := Rat.div_mul_cancel (Rat.ne_of_gt hx)
  have f₀ : 0 ≤ f := Rat.le_of_mul_le_mul_right (by grind) hx
  have f₁ : f ≤ 1 := Rat.le_of_mul_le_mul_right (by grind) hx
  have hs : Effect (1-t) t (a*(1-t)) (f*w) (f*k) := by
    intro r q
    obtain ⟨hl,hr⟩ := h r q
    have hn := Rat.mul_nonneg f₀ hl
    have hm := Rat.mul_le_mul_of_nonneg_right f₁ hl
    rw [← hf]
    constructor <;> grind
  have hm := Rat.mul_le_mul_of_nonneg_right f₁ half.1
  apply pincer_mono_signal (sharp_compression a t (f*w) (f*k) ht ha hu hs)
  grind


/-- A leakage ceiling T can replace the actual leakage u. Take a fraction g
of the original two-direction compression and put a copy of the full state
in the tail of the remaining fraction. This preserves the measured signal. -/
theorem sharp_escape_of_tail_cap {a u T x w k ε : Rat}
    (hu : 0 ≤ u) (hT : u ≤ T) (ha : T < a) (ha₁ : a ≤ 1)
    (h : Effect (1-u) u x w k) (hb : a*(1-u) ≤ x)
    (he : x+2*k+w ≤ ε) : pincer a T ε := by
  let g := (1-T)/(1-u)
  let p := x+2*k+w
  have hs : 0 < 1-u := by grind
  have hg : g*(1-u) = 1-T := Rat.div_mul_cancel (Rat.ne_of_gt hs)
  have g₀ : 0 ≤ g := Rat.le_of_mul_le_mul_right (by grind) hs
  have g₁ : g ≤ 1 := Rat.le_of_mul_le_mul_right (by grind) hs
  have hp := h 1 1
  have px : 0 ≤ p := by dsimp [p]; grind
  have py : p ≤ 1 := by dsimp [p]; grind
  have hh : Effect (1-T) T (g*x) (g*w+(1-g)*p) (g*k) := by
    intro r q
    obtain ⟨lo,hi⟩ := h r q
    have h₁ := Rat.mul_nonneg g₀ lo
    have h₂ := Rat.mul_le_mul_of_nonneg_left hi g₀
    have hq := Rat.mul_nonneg (show 0 ≤ 1-g by grind) (sq_nonneg q)
    have h₃ := Rat.mul_nonneg px hq
    have h₄ := Rat.mul_le_mul_of_nonneg_right py hq
    have hhead := congrArg (fun z : Rat => z*r*r) hg
    have htail := congrArg (fun z : Rat => z*q*q) hg
    constructor <;> grind
  apply sharp_escape_pincer (by grind) ha ha₁ hh
  · have := Rat.mul_le_mul_of_nonneg_left hb g₀
    have hhead := congrArg (fun z : Rat => a*z) hg
    grind
  · dsimp [p]
    grind

/-- Coordinates in the confiner's spectral basis; indices distinguish
different vectors at the same eigenvalue. -/
def coordSum {ι : Type} (indices : List ι) (f : ι → Rat) : Rat :=
  (indices.map f).sum

def bilinear {ι : Type} (idx : List ι) (A : ι → ι → Rat) (u v : ι → Rat) :=
  coordSum idx (fun i => coordSum idx (fun j => u i * A i j * v j))

def normSq {ι : Type} (idx : List ι) (v : ι → Rat) :=
  coordSum idx (fun i => v i * v i)

def UpperEffect {ι : Type} (idx : List ι) (A : ι → ι → Rat) : Prop :=
  ∀ v, 0 ≤ bilinear idx A v v ∧ bilinear idx A v v ≤ normSq idx v

def lowCoord {ι : Type} (level amp : ι → Rat) (L : Rat) (i : ι) : Rat :=
  if level i ≤ L then amp i else 0

def highCoord {ι : Type} (level amp : ι → Rat) (L : Rat) (i : ι) : Rat :=
  if level i ≤ L then 0 else amp i

def modes {ι : Type} (idx : List ι) (level amp : ι → Rat) : List Mode :=
  idx.map fun i => ⟨level i,amp i⟩

private theorem sum_linear_two {ι : Type} (idx : List ι) (f g : ι → Rat) (r q : Rat) :
    coordSum idx (fun i => r*f i+q*g i) = r*coordSum idx f+q*coordSum idx g := by
  induction idx with
  | nil => simp [coordSum]; grind
  | cons i idx ih =>
    simp only [coordSum, List.map_cons, List.sum_cons] at *
    grind

private theorem form_linear_left {ι : Type} (idx : List ι) (A : ι → ι → Rat)
    (u v z : ι → Rat) (r q : Rat) :
    bilinear idx A (fun i => r*u i+q*v i) z = r*bilinear idx A u z + q*bilinear idx A v z := by
  unfold bilinear
  have ht (i : ι) : (fun j => (r*u i+q*v i)*A i j*z j) =
      (fun j => r*(u i*A i j*z j)+q*(v i*A i j*z j)) := by funext j; grind only
  simp only [ht, sum_linear_two]

private theorem form_linear_right {ι : Type} (idx : List ι) (A : ι → ι → Rat)
    (u v z : ι → Rat) (r q : Rat) :
    bilinear idx A z (fun i => r*u i+q*v i) = r*bilinear idx A z u + q*bilinear idx A z v := by
  unfold bilinear
  have ht (i : ι) : (fun j => z i*A i j*(r*u j+q*v j)) =
      (fun j => r*(z i*A i j*u j)+q*(z i*A i j*v j)) := by funext j; grind only
  simp only [ht, sum_linear_two]

private theorem orthogonal_cut_norm {ι : Type} (idx : List ι) (level amp : ι → Rat)
    (L r q : Rat) :
    normSq idx (fun i => r*lowCoord level amp L i+q*highCoord level amp L i) =
      mass (head L (modes idx level amp))*r*r+mass (tail L (modes idx level amp))*q*q := by
  induction idx with
  | nil => simp [normSq, coordSum, modes, head, tail, mass]; grind
  | cons i idx ih =>
    simp only [normSq, coordSum, modes, head, tail, mass, List.map_cons, List.sum_cons] at *
    simp only [lowCoord,highCoord] at ih
    by_cases h : level i ≤ L
    · have hn : ¬L < level i := by grind
      simp [h,hn,lowCoord,highCoord]; grind
    · have hh : L < level i := by grind
      simp [h,hh,lowCoord,highCoord]; grind

/-- Every finite rational signal with quadratic form between zero and the
identity induces the compressed effect on the actual head and tail. The
symmetric cross coefficient also covers real parts in realified coordinates. -/
theorem compress_coordinate_effect {ι : Type} (idx : List ι) (level amp : ι → Rat) (L : Rat)
    (A : ι → ι → Rat) (hA : UpperEffect idx A) :
    let u := lowCoord level amp L
    let v := highCoord level amp L
    Effect (mass (head L (modes idx level amp))) (mass (tail L (modes idx level amp)))
      (bilinear idx A u u) (bilinear idx A v v)
      ((bilinear idx A u v+bilinear idx A v u)/2) := by
  intro u v r q
  have hh := hA (fun i => r*u i+q*v i)
  rw [form_linear_left, form_linear_right, form_linear_right] at hh
  have hn := orthogonal_cut_norm idx level amp L r q
  change normSq idx (fun i => r*u i+q*v i) = _ at hn
  rw [hn] at hh
  constructor <;> grind

def planeLevel (i : Bool) : Rat := if i then 2 else 0
def planeAmp (i : Bool) : Rat := if i then 3/5 else 4/5
def brightAmp (i : Bool) : Rat := if i then -3/5 else 4/5
def brightProjector (i j : Bool) := brightAmp i * brightAmp j

theorem plane_positive_contraction : UpperEffect [false,true] brightProjector := by
  intro v
  simp [bilinear, normSq, coordSum, brightProjector, brightAmp]
  have := sq_nonneg (4*v false-3*v true)
  have := sq_nonneg (3*v false+4*v true)
  grind

/-- L=1, E=18/25, actual leakage t=9/25 and head brightness α=16/25.
The accepted real state (4,3)/5 and the bright line (4,−3)/5 make the
positive branch attain p=49/625. Both sides of the squared test coincide. -/
theorem sharp_planar_witness :
    let idx := [false,true]
    let y := modes idx planeLevel planeAmp
    let u := lowCoord planeLevel planeAmp 1
    let v := highCoord planeLevel planeAmp 1
    let a : Rat := 16/25
    let t := mass (tail 1 y)
    let p := bilinear idx brightProjector planeAmp planeAmp
    let d := a*(1-t)+(1-a)*t-p
    mass y=1 ∧ energy y=18/25 ∧ energy y<1 ∧ t=9/25 ∧
      mass (head 1 y)=1-t ∧ t<a ∧ a<energy y ∧
      bilinear idx brightProjector u u = a*(1-t) ∧
      Effect (1-t) t (bilinear idx brightProjector u u) (bilinear idx brightProjector v v)
        ((bilinear idx brightProjector u v+bilinear idx brightProjector v u)/2) ∧
      p=49/625 ∧ 0<d ∧ d*d=4*(a*(1-t))*((1-a)*t) := by
  have h := compress_coordinate_effect [false,true] planeLevel planeAmp 1 brightProjector
    plane_positive_contraction
  dsimp only at *
  have hmass : mass (head 1 (modes [false,true] planeLevel planeAmp)) =
      1-mass (tail 1 (modes [false,true] planeLevel planeAmp)) := by
    simp [mass,head,tail,modes,planeLevel,planeAmp, show ¬(2:Rat) ≤ 1 by decide, show ¬(1:Rat)<0 by decide, show (1:Rat)<2 by decide,show (0:Rat)≤1 by decide]; grind
  rw [hmass] at h
  refine ⟨?_,?_,?_,?_,hmass,?_,?_,?_,h,?_,?_,?_⟩ <;>
    simp +decide [mass, energy, tail, modes, planeLevel, planeAmp, bilinear, brightProjector,
      brightAmp, lowCoord, coordSum] <;> grind


/-- Moving the tail level to 1+η preserves both the cut and the measured
signal. The energy ceiling then exceeds the leakage by 9η/25. The strict
slack in the squared pincer at the energy ceiling is smaller than η. -/
theorem planar_energy_cap_gap (η : Rat) (hη : 0 < η) (hsmall : η < 7/9) :
    let y := modes [false,true] (fun i => if i then 1+η else 0) planeAmp
    let T := energy y
    let p := bilinear [false,true] brightProjector planeAmp planeAmp
    let x := (16/25)*(1-T)
    let w := (9/25)*T
    let d := x+w-p
    mass (tail 1 y) = 9/25 ∧ T = (1+η)*(9/25) ∧ T < 16/25 ∧
      p = 49/625 ∧ 0 < d ∧ 0 < 4*x*w-d*d ∧ 4*x*w-d*d < η := by
  have high : (1:Rat) < 1+η := by grind
  have factor := Rat.mul_pos hη (show 0 < 896-625*η by grind)
  have hs := sq_nonneg η
  dsimp only
  simp +decide [modes, energy, tail, mass, planeAmp, bilinear, coordSum,
    brightProjector, brightAmp, high]
  grind

/-- End-to-end signal bound on the same coordinates used by the spectral
cut. Brightness is tested on the projected accepted vector. A uniform
brightness lower bound on the entire head implies this test. -/
theorem spectral_vector_pincer_of_cap {ι : Type} (idx : List ι) (level amp : ι → Rat) (L a ε T : Rat)
    (A : ι → ι → Rat) (hA : UpperEffect idx A)
    (hn : ∀ i ∈ idx, 0 ≤ level i) (hnorm : mass (modes idx level amp)=1)
    (hT : mass (tail L (modes idx level amp)) ≤ T) (ha : T < a) (hu : a ≤ 1)
    (hb : a*mass (head L (modes idx level amp)) ≤
      bilinear idx A (lowCoord level amp L) (lowCoord level amp L))
    (hε : bilinear idx A amp amp ≤ ε) :
    pincer a T ε := by
  let y := modes idx level amp
  let u := lowCoord level amp L
  let v := highCoord level amp L
  have hn' : ∀ x ∈ y, 0 ≤ x.level := by
    intro x hx
    obtain ⟨i,hi,rfl⟩ := List.mem_map.mp hx
    exact hn i hi
  have hsum := (spectral_split y L hn').1
  change mass y = 1 at hnorm
  have hmass : mass (head L y)=1-mass (tail L y) := by grind
  have hpos (l : List Mode) : 0 ≤ mass l := by
    induction l with
    | nil => simp [mass]
    | cons x xs ih =>
      exact Rat.add_nonneg (sq_nonneg x.amp) ih
  have he := compress_coordinate_effect idx level amp L A hA
  change Effect (mass (head L y)) (mass (tail L y)) (bilinear idx A u u)
    (bilinear idx A v v) ((bilinear idx A u v+bilinear idx A v u)/2) at he
  change a*mass (head L y) ≤ bilinear idx A u u at hb
  rw [hmass] at he hb
  apply sharp_escape_of_tail_cap (hpos _) hT ha hu he hb
  have hs : amp = fun i => 1*u i+1*v i := by
    funext i
    simp [u,v,lowCoord,highCoord]
    split <;> grind
  have hm := hε
  rw [hs,form_linear_left,form_linear_right,form_linear_right] at hm
  grind


theorem spectral_vector_pincer {ι : Type} (idx : List ι) (level amp : ι → Rat) (L a ε : Rat)
    (A : ι → ι → Rat) (hA : UpperEffect idx A)
    (hn : ∀ i ∈ idx, 0 ≤ level i) (hnorm : mass (modes idx level amp)=1)
    (ha : mass (tail L (modes idx level amp))<a) (hu : a ≤ 1)
    (hb : a*mass (head L (modes idx level amp)) ≤
      bilinear idx A (lowCoord level amp L) (lowCoord level amp L))
    (hε : bilinear idx A amp amp ≤ ε) :
    pincer a (mass (tail L (modes idx level amp))) ε :=
  spectral_vector_pincer_of_cap idx level amp L a ε _ A hA hn hnorm Rat.le_refl ha hu hb hε

/-- Common energy and brightness hypotheses yield the bound using only the
ceiling E/L, even when the actual leakage is unknown. -/
theorem compactness_escape_pincer {ι : Type} (idx : List ι) (level amp : ι → Rat)
    (E L a ε : Rat) (A : ι → ι → Rat) (hA : UpperEffect idx A)
    (hn : ∀ i ∈ idx, 0 ≤ level i) (hL : 0 < L) (hE : E < L)
    (hnorm : mass (modes idx level amp) = 1) (henergy : energy (modes idx level amp) ≤ E)
    (ha : E/L < a) (hu : a ≤ 1)
    (hb : a*mass (head L (modes idx level amp)) ≤
      bilinear idx A (lowCoord level amp L) (lowCoord level amp L))
    (hε : bilinear idx A amp amp ≤ ε) :
    0 < 1-E/L ∧ 1-E/L ≤ mass (head L (modes idx level amp)) ∧ pincer a (E/L) ε := by
  have h : ∀ x ∈ modes idx level amp, 0 ≤ x.level := by
    intro x hx
    obtain ⟨i,hi,rfl⟩ := List.mem_map.mp hx
    exact hn i hi
  obtain ⟨ht,hhead,hpos⟩ := compact_tail_and_floor _ E L h hnorm henergy hE hL
  exact ⟨hpos,hhead,spectral_vector_pincer_of_cap idx level amp L a ε _ A hA hn hnorm ht ha hu hb hε⟩

end J05Pincer
