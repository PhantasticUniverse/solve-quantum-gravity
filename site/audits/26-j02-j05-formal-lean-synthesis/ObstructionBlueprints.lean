-- SPDX-License-Identifier: MIT
import Init.Data.Rat.Lemmas
import Init.Grind.Ordered.Rat

/-! Diagonal series with explicit finite sums and two-dimensional trace inequalities.
All sums, including traces, are computed in exact arithmetic. -/
namespace Blueprint

/-- The two entries of pair k have opposite signs and magnitude 1/(k+1). -/
def term (k : Nat) : Rat := 1 / ((k : Rat) + 1)
def diag (i : Nat) : Rat := if i % 2 = 0 then term (i/2) else -term (i/2)

def sumFirst (f : Nat → Rat) : Nat → Rat
  | 0 => 0
  | n+1 => sumFirst f n + f n

private theorem even_entry (k : Nat) : diag (2*k) = term k := by
  simp [diag, show 2*k%2=0 by omega, show 2*k/2=k by omega]

private theorem odd_entry (k : Nat) : diag (2*k+1) = -term k := by
  simp [diag, show (2*k+1)%2=1 by omega, show (2*k+1)/2=k by omega]

private theorem term_pos (k : Nat) : 0 < term k := by
  have := Rat.natCast_nonneg (a := k)
  apply Rat.lt_of_mul_lt_mul_right (c := (k : Rat)+1) _ (by grind)
  rw [Rat.zero_mul, term, Rat.div_mul_cancel (by grind)]
  decide

private theorem term_cancel (k : Nat) : term k * ((k : Rat)+1) = 1 := by
  have := Rat.natCast_nonneg (a := k)
  exact Rat.div_mul_cancel (by grind)

private theorem term_anti {i j : Nat} (h : i ≤ j) : term j ≤ term i := by
  have hcast := Rat.natCast_le_natCast.mpr h
  have hi := Rat.natCast_nonneg (a := i)
  apply Rat.le_of_mul_le_mul_right (c := (i : Rat)+1) _ (by grind)
  have hm := Rat.mul_le_mul_of_nonneg_left hcast (Rat.le_of_lt (term_pos j))
  have := term_cancel j
  rw [term_cancel]
  grind

private theorem pair_step (f : Nat → Rat) (n : Nat) :
    sumFirst f (2*(n+1)) = sumFirst f (2*n) + f (2*n) + f (2*n+1) := by
  rw [show 2*(n+1)=2*n+1+1 by omega]
  rfl

theorem signed_prefixes (k : Nat) :
    sumFirst diag (2*k) = 0 ∧ sumFirst diag (2*k+1) = term k := by
  have pairs (m : Nat) : sumFirst diag (2*m) = 0 := by
    induction m with
    | zero => rfl
    | succ m ih => rw [pair_step, even_entry, odd_entry, ih]; grind
  exact ⟨pairs k, by rw [sumFirst, pairs, even_entry]; grind⟩

/-- Exact rational epsilon criterion, including odd cutoffs. -/
theorem conditional_sum_zero (e : Rat) (he : 0 < e) :
    ∃ M : Nat, ∀ n ≥ M, -e < sumFirst diag n ∧ sumFirst diag n < e := by
  let K := (1/e).ceil.toNat
  have hk : 1/e ≤ (K : Rat) := by
    have ht : (1/e).ceil ≤ (Int.toNat (1/e).ceil : Int) := by omega
    have hh := Rat.intCast_le_intCast.mpr ht
    rw [Rat.intCast_natCast] at hh
    exact Rat.le_trans Rat.le_ceil hh
  refine ⟨2*K, fun n hn => ?_⟩
  let k := n/2
  have hkn : K ≤ k := by dsimp [k]; omega
  have hx := Rat.natCast_le_natCast.mpr hkn
  have hgt : 1/e < (k : Rat)+1 := by grind
  have hprod := Rat.mul_lt_mul_of_pos_right hgt he
  rw [Rat.div_mul_cancel (Rat.ne_of_gt he)] at hprod
  have hk0 := Rat.natCast_nonneg (a := k)
  have ht : term k < e := by
    apply Rat.lt_of_mul_lt_mul_right (c := (k : Rat)+1) _ (by grind)
    rw [term_cancel]; grind
  have hp := term_pos k
  have casesN : n = 2*k ∨ n=2*k+1 := by dsimp [k]; omega
  rcases casesN with h|h
  · rw [h, (signed_prefixes k).1]; grind
  · rw [h, (signed_prefixes k).2]; grind

/-- A telescoping HS envelope: 1/(k+1)^2 ≤ 2(1/(k+1)−1/(k+2)). -/
theorem square_envelope (k : Nat) :
    term k * term k ≤ 2*(term k - term (k+1)) := by
  have hk := Rat.natCast_nonneg (a := k)
  have h0 := term_cancel k
  have h1 := term_cancel (k+1)
  rw [Rat.natCast_add, Rat.natCast_ofNat] at h1
  apply Rat.le_of_mul_le_mul_right (c := (k : Rat)+1) _ (by grind)
  apply Rat.le_of_mul_le_mul_right (c := (k : Rat)+2) _ (by grind)
  have hle := term_anti (i := 0) (j := k) (Nat.zero_le _)
  have hone : term 0 = 1 := by simp [term, Rat.zero_add]; grind
  rw [hone] at hle
  calc
    _ = 1 + term k := by grind
    _ ≤ 2 := by grind
    _ = _ := by grind

theorem hilbert_schmidt_prefix (n : Nat) :
    sumFirst (fun i => diag i * diag i) n ≤ 4 := by
  let sq := fun i => diag i * diag i
  have pairs (m : Nat) : sumFirst sq (2*m) ≤ 4*(1-term m) := by
    induction m with
    | zero => change 0 ≤ 4*(1-term 0); simp [term, Rat.zero_add]; grind
    | succ m ih =>
      rw [pair_step]
      simp only [sq, even_entry, odd_entry]
      have := square_envelope m
      grind
  let k := n/2
  have h : n=2*k ∨ n=2*k+1 := by dsimp [k]; omega
  change sumFirst sq n ≤ 4
  rcases h with h|h
  · rw [h]; have := pairs k; have := term_pos k; grind
  · rw [h, sumFirst]
    simp only [sq, even_entry]
    have hh := pairs k
    dsimp [sq] at hh
    have := square_envelope k
    have := term_pos k
    have := term_pos (k+1)
    grind

def magnitude (i : Nat) : Rat := (diag i).abs

private theorem mag_eq (i : Nat) : magnitude i = term (i/2) := by
  have hp := term_pos (i/2)
  simp only [magnitude, diag]
  split <;> simp_all [Rat.abs_of_nonneg (Rat.le_of_lt hp), Rat.abs_neg]

private theorem prefix_interval (f : Nat → Rat) (s len : Nat) (v : Rat)
    (h : ∀ i, s ≤ i → i < s+len → v ≤ f i) :
    sumFirst f s + (len : Rat)*v ≤ sumFirst f (s+len) := by
  induction len with
  | zero => simp [Rat.zero_mul, Rat.add_zero]
  | succ len ih =>
    have hh := ih (fun i hi hj => h i hi (by omega))
    have hl := h (s+len) (by omega) (by omega)
    rw [show s+len.succ=(s+len)+1 by omega, sumFirst.eq_2, Rat.natCast_add, Rat.natCast_ofNat]
    grind

private theorem block_mass (s : Nat) (hs : 0 < s) :
    (1:Rat)/2 ≤ (s : Rat)*term (2*s-1) := by
  have hp := term_cancel (2*s-1)
  have hc : ((2*s-1 : Nat) : Rat)+1 = 2*(s : Rat) := by
    rw [← Rat.natCast_ofNat (a := 1), ← Rat.natCast_add,
      show 2*s-1+1 = 2*s by omega, Rat.natCast_mul, Rat.natCast_ofNat]
  rw [hc] at hp
  grind

/-- Absolute sums at the dyadic cutoffs diverge at least linearly in m. -/
theorem dyadic_absolute_lower (m : Nat) :
    1+(m : Rat)/2 ≤ sumFirst magnitude (2^m) := by
  induction m with
  | zero => change 1+(0:Rat)/2 ≤ 0+magnitude 0; rw [mag_eq]; simp [term, Rat.zero_add]; grind
  | succ m ih =>
    let s := 2^m
    have hs : 0<s := Nat.pow_pos (by decide)
    have hm := block_mass s hs
    have hh := prefix_interval magnitude s s (term (2*s-1)) (by
      intro i _ hi
      rw [mag_eq]
      apply term_anti
      omega)
    rw [Nat.pow_succ, show 2^m*2=s+s by dsimp [s]; omega, Rat.natCast_add, Rat.natCast_ofNat]
    change 1+(m : Rat)/2 ≤ sumFirst magnitude s at ih
    grind

/-- Group s consecutive pairs starting at pair s−1. The order first lists
all even indices and then all odd indices. Dyadic choices s=1,2,4,... tile
the entire diagonal. -/
def blockIndex (s j : Nat) : Nat :=
  if j < s then 2*(s-1+j) else 2*(s-1+(j-s))+1

theorem blockIndex_permutation (s : Nat) (hs : 0 < s) (i : Nat) :
    (2*(s-1) ≤ i ∧ i < 2*(s-1+s)) ↔
      ∃ j, j < 2*s ∧ blockIndex s j = i ∧
        ∀ l, l < 2*s → blockIndex s l = i → l = j := by
  constructor
  · intro h
    let j := if i%2=0 then i/2-(s-1) else s+(i/2-(s-1))
    refine ⟨j, ?_, ?_, ?_⟩
    · dsimp [j]; split <;> omega
    · dsimp [j, blockIndex]; split <;> split <;> omega
    · intro l hl he
      dsimp [j]; split <;> simp only [blockIndex] at he <;> split at he <;> omega
  · rintro ⟨j,hj,he,_⟩
    simp only [blockIndex] at he
    split at he <;> omega

private theorem prefix_split (f : Nat → Rat) (s n : Nat) :
    sumFirst f (s+n) = sumFirst f s + sumFirst (fun i => f (s+i)) n := by
  induction n with
  | zero => simp [sumFirst, Rat.add_zero]
  | succ n ih => rw [Nat.add_succ, sumFirst, ih, sumFirst]; grind

/-- Reordering each dyadic block gives a zero endpoint and a midpoint at
least 1/2 above it. Consequently these reordered sums oscillate. -/
theorem reordered_block_excursion (s : Nat) (hs : 0<s) :
    (1:Rat)/2 ≤ sumFirst (fun j => diag (blockIndex s j)) s ∧
    sumFirst (fun j => diag (blockIndex s j)) (2*s) = 0 := by
  let f := fun j => diag (blockIndex s j)
  have first (j : Nat) (hj : j<s) : f j = term (s-1+j) := by
    simp [f, blockIndex, hj, even_entry]
  have last (j : Nat) : f (s+j) = -term (s-1+j) := by
    simp [f, blockIndex, show ¬s+j<s by omega, odd_entry]
  constructor
  · have hh := prefix_interval f 0 s (term (2*s-1)) (by
      intro i _ hi
      rw [first i (by omega)]
      apply term_anti; omega)
    simp only [sumFirst, Nat.zero_add, Rat.zero_add] at hh
    exact Rat.le_trans (block_mass s hs) hh
  · change sumFirst f (2*s)=0
    have cancel (n : Nat) (hn : n ≤ s) :
        sumFirst f n + sumFirst (fun j => f (s+j)) n = 0 := by
      induction n with
      | zero => simp [sumFirst, Rat.zero_add]
      | succ n ih =>
        have hh := ih (by omega)
        simp only [sumFirst, first n (by omega), last]
        grind
    rw [show 2*s=s+s by omega, prefix_split]
    exact cancel s (Nat.le_refl _)

/-- No rational bound controls the absolute prefixes. -/
theorem absolute_sums_unbounded (C : Rat) :
    ∃ n, C < sumFirst magnitude n := by
  let m := (2*C).ceil.toNat
  have ht : (2*C).ceil ≤ (Int.toNat (2*C).ceil : Int) := by omega
  have hh := Rat.intCast_le_intCast.mpr ht
  rw [Rat.intCast_natCast] at hh
  have hc : 2*C ≤ (m : Rat) := Rat.le_trans Rat.le_ceil hh
  exact ⟨2^m, by have := dyadic_absolute_lower m; grind⟩

/-- Sum of all completed rearranged dyadic blocks indexed strictly below m. -/
def completedBlocks : Nat → Rat
  | 0 => 0
  | m+1 => completedBlocks m + sumFirst (fun j => diag (blockIndex (2^m) j)) (2*2^m)

def groupedPrefix (m j : Nat) : Rat :=
  completedBlocks m + sumFirst (fun i => diag (blockIndex (2^m) i)) j

theorem dyadic_grouped_oscillation (m : Nat) :
    groupedPrefix m 0=0 ∧ (1:Rat)/2 ≤ groupedPrefix m (2^m) ∧
    groupedPrefix m (2*2^m)=0 ∧
    2*((2^m:Nat)-1+2^m)=2*(2^(m+1)-1) := by
  have hz (k : Nat) : completedBlocks k=0 := by
    induction k with
    | zero => rfl
    | succ k ih =>
      rw [completedBlocks, ih, (reordered_block_excursion (2^k) (Nat.pow_pos (by decide))).2]
      grind
  have hs := reordered_block_excursion (2^m) (Nat.pow_pos (by decide))
  have hp : 0<2^m := Nat.pow_pos (by decide)
  simp only [groupedPrefix, hz, sumFirst.eq_1, Rat.zero_add, Nat.pow_succ]
  exact ⟨True.intro, hs.1, hs.2, by omega⟩

/-- Start and midpoint of every late block are separated by at least 1/2,
so there is no common limit of these rearranged partial sums. -/
theorem grouped_prefixes_have_no_limit :
    ¬∃ l : Rat, ∀ e : Rat, 0<e → ∃ K : Nat, ∀ m ≥ K, ∀ j ≤ 2*2^m,
      -e < groupedPrefix m j-l ∧ groupedPrefix m j-l < e := by
  rintro ⟨l,hl⟩
  obtain ⟨m,hm⟩ := hl (1/8) (by grind)
  have h0 := hm m (Nat.le_refl _) 0 (Nat.zero_le _)
  have hmid := hm m (Nat.le_refl _) (2^m) (by omega)
  obtain ⟨hz,hp,_,_⟩ := dyadic_grouped_oscillation m
  rw [hz] at h0
  grind

/-- Gaussian integer pairs (real part, imaginary part). -/
abbrev G := Int × Int
def plus (u v : G) : G := (u.1+v.1,u.2+v.2)
def minus (u v : G) : G := (u.1-v.1,u.2-v.2)
def times (u v : G) : G := (u.1*v.1-u.2*v.2,u.1*v.2+u.2*v.1)
def scale (c : Int) (u : G) : G := (c*u.1,c*u.2)
def lengthSq (u : G) : Int := u.1*u.1+u.2*u.2

abbrev M2 := (G × G) × (G × G)
def product (a b : M2) : M2 :=
  ((plus (times a.1.1 b.1.1) (times a.1.2 b.2.1),
    plus (times a.1.1 b.1.2) (times a.1.2 b.2.2)),
   (plus (times a.2.1 b.1.1) (times a.2.2 b.2.1),
    plus (times a.2.1 b.1.2) (times a.2.2 b.2.2)))
def trace (a : M2) : G := plus a.1.1 a.2.2
def comm (a b : M2) : M2 :=
  let ab := product a b
  let ba := product b a
  ((minus ab.1.1 ba.1.1,minus ab.1.2 ba.1.2),
   (minus ab.2.1 ba.2.1,minus ab.2.2 ba.2.2))
def hsSq (a : M2) : Int :=
  lengthSq a.1.1+lengthSq a.1.2+lengthSq a.2.1+lengthSq a.2.2

/-- Four integer coordinates parametrize every Hermitian two by two matrix. -/
structure H2 where
  top : Int
  bot : Int
  re : Int
  im : Int

def matrix (h : H2) : M2 :=
  (((h.top,0),(h.re,h.im)),((h.re,-h.im),(h.bot,0)))

def Hermitian (a : M2) : Prop :=
  a.1.1.2=0 ∧ a.2.2.2=0 ∧ a.2.1=(a.1.2.1,-a.1.2.2)

theorem hermitian_parametrization (a : M2) :
    Hermitian a ↔ ∃ h, matrix h=a := by
  constructor
  · rintro ⟨ht,hb,ho⟩
    exact ⟨⟨a.1.1.1,a.2.2.1,a.1.2.1,a.1.2.2⟩, by
      apply Prod.ext <;> apply Prod.ext
      · exact Prod.ext rfl ht.symm
      · rfl
      · exact ho.symm
      · exact Prod.ext rfl hb.symm⟩
  · rintro ⟨h,rfl⟩
    exact ⟨rfl,rfl,rfl⟩

def psd (h : H2) : Prop :=
  0 ≤ h.top+h.bot ∧ 0 ≤ h.top*h.bot-h.re*h.re-h.im*h.im

def leftWord (a b : M2) : G :=
  let t := product (product b a) b
  trace (product t t)

def rightWord (a b : M2) : G :=
  let s := product b b
  trace (product (product s (product a a)) s)

theorem trace_words_real (a b : H2) :
    (leftWord (matrix a) (matrix b)).2 = 0 ∧
    (rightWord (matrix a) (matrix b)).2 = 0 := by
  simp only [leftWord, rightWord, product, times, matrix, trace, plus]
  constructor <;> grind only

theorem trace_difference_hs (a b : H2) :
    2*((rightWord (matrix a) (matrix b)).1-(leftWord (matrix a) (matrix b)).1)
      = hsSq (comm (matrix a) (product (matrix b) (matrix b))) := by
  simp only [leftWord, rightWord, product, times, matrix, trace, plus, comm, hsSq, lengthSq, minus]
  grind only

private theorem sq_ge_zero (x : Int) : 0 ≤ x*x := by
  rcases Int.le_total 0 x with h|h
  · exact Int.mul_nonneg h h
  · exact Int.mul_nonneg_of_nonpos_of_nonpos h h
private theorem sq_eq_zero {x : Int} (h : x*x=0) : x=0 := by
  rcases Int.mul_eq_zero.mp h with hx|hx <;> exact hx

private theorem length_nonneg (u : G) : 0 ≤ lengthSq u := by
  exact Int.add_nonneg (sq_ge_zero _) (sq_ge_zero _)

private theorem length_zero (u : G) (h : lengthSq u=0) : u=(0,0) := by
  have := sq_ge_zero u.1
  have := sq_ge_zero u.2
  unfold lengthSq at h
  exact Prod.ext (sq_eq_zero (by omega)) (sq_eq_zero (by omega))

private theorem hs_nonneg (a : M2) : 0 ≤ hsSq a :=
  Int.add_nonneg (Int.add_nonneg (Int.add_nonneg (length_nonneg _) (length_nonneg _))
    (length_nonneg _)) (length_nonneg _)

theorem alt_trace_le (a b : H2) :
    (leftWord (matrix a) (matrix b)).1 ≤ (rightWord (matrix a) (matrix b)).1 := by
  have h := trace_difference_hs a b
  have hn := hs_nonneg (comm (matrix a) (product (matrix b) (matrix b)))
  omega

def zeroM : M2 := (((0,0),(0,0)),((0,0),(0,0)))
def scaleM (t : Int) (a : M2) : M2 :=
  ((scale t a.1.1,scale t a.1.2),(scale t a.2.1,scale t a.2.2))

private theorem hs_zero (a : M2) (h : hsSq a=0) : a=zeroM := by
  have := length_nonneg a.1.1
  have := length_nonneg a.1.2
  have := length_nonneg a.2.1
  have := length_nonneg a.2.2
  unfold hsSq at h
  exact Prod.ext (Prod.ext (length_zero _ (by omega)) (length_zero _ (by omega)))
    (Prod.ext (length_zero _ (by omega)) (length_zero _ (by omega)))

/-- Cayley-Hamilton cancels the determinant term in the commutator. -/
theorem commutator_of_square (a b : H2) :
    comm (matrix a) (product (matrix b) (matrix b)) =
      scaleM (b.top+b.bot) (comm (matrix a) (matrix b)) := by
  apply Prod.ext <;> apply Prod.ext <;> apply Prod.ext <;>
    simp only [comm, matrix, product, scaleM, scale, plus, times, minus] <;> grind only

private theorem psd_trace_zero {b : H2} (hb : psd b) (ht : b.top+b.bot=0) :
    matrix b=zeroM := by
  have hbot : b.bot = -b.top := by omega
  obtain ⟨_,hd⟩ := hb
  rw [hbot, Int.mul_neg] at hd
  have := sq_ge_zero b.top
  have := sq_ge_zero b.re
  have := sq_ge_zero b.im
  have hx := sq_eq_zero (x := b.top) (by omega)
  have hy := sq_eq_zero (x := b.re) (by omega)
  have hz := sq_eq_zero (x := b.im) (by omega)
  simp [matrix, hbot, hx, hy, hz, zeroM]

private theorem zero_scale_entry {t : Int} {x : G} (ht : t ≠ 0)
    (h : scale t x=(0,0)) : x=(0,0) := by
  have hr := congrArg Prod.fst h
  have hi := congrArg Prod.snd h
  exact Prod.ext ((Int.mul_eq_zero.mp hr).resolve_left ht)
    ((Int.mul_eq_zero.mp hi).resolve_left ht)

private theorem zero_scale_matrix {t : Int} {x : M2} (ht : t ≠ 0)
    (h : scaleM t x=zeroM) : x=zeroM := by
  exact Prod.ext
    (Prod.ext (zero_scale_entry ht (congrArg (fun m : M2 => m.1.1) h))
      (zero_scale_entry ht (congrArg (fun m : M2 => m.1.2) h)))
    (Prod.ext (zero_scale_entry ht (congrArg (fun m : M2 => m.2.1) h))
      (zero_scale_entry ht (congrArg (fun m : M2 => m.2.2) h)))

private theorem minus_zero (x y : G) : minus x y=(0,0) ↔ x=y := by
  constructor
  · intro h
    have hr : x.1-y.1=0 := congrArg Prod.fst h
    have hi : x.2-y.2=0 := congrArg Prod.snd h
    exact Prod.ext (by omega) (by omega)
  · rintro rfl
    simp [minus]

private theorem comm_zero (a b : M2) :
    comm a b=zeroM ↔ product a b=product b a := by
  constructor
  · intro h
    exact Prod.ext
      (Prod.ext ((minus_zero _ _).mp (congrArg (fun m : M2 => m.1.1) h))
        ((minus_zero _ _).mp (congrArg (fun m : M2 => m.1.2) h)))
      (Prod.ext ((minus_zero _ _).mp (congrArg (fun m : M2 => m.2.1) h))
        ((minus_zero _ _).mp (congrArg (fun m : M2 => m.2.2) h)))
  · intro h
    simp [comm, h, minus, zeroM]

/-- Equality for PSD B; the derivation works for arbitrary Hermitian A. -/
theorem alt_equality_iff (a b : H2) (hb : psd b) :
    leftWord (matrix a) (matrix b) = rightWord (matrix a) (matrix b) ↔
    product (matrix a) (matrix b) = product (matrix b) (matrix a) := by
  have hd := trace_difference_hs a b
  have hc := commutator_of_square a b
  constructor
  · intro he
    rw [he] at hd
    have hz := hs_zero (comm (matrix a) (product (matrix b) (matrix b))) (by omega)
    rw [hc] at hz
    by_cases ht : b.top+b.bot=0
    · rw [psd_trace_zero hb ht]
      simp [zeroM, product, times, plus]
    · exact (comm_zero _ _).mp (zero_scale_matrix ht hz)
  · intro he
    rw [(comm_zero _ _).mpr he] at hc
    rw [hc] at hd
    have hz (t : Int) : hsSq (scaleM t zeroM) = 0 := by
      simp [scaleM, zeroM, hsSq, scale, lengthSq]
    rw [hz] at hd
    have hi := trace_words_real a b
    exact Prod.ext (by omega) (by grind)

def rankOne : H2 := ⟨1,0,0,0⟩
def tilted : H2 := ⟨1,1,0,1⟩
def signFlip : H2 := ⟨1,-1,0,0⟩

theorem strict_psd_example :
    psd rankOne ∧ psd tilted ∧
    product (matrix rankOne) (matrix tilted) ≠ product (matrix tilted) (matrix rankOne) ∧
    leftWord (matrix rankOne) (matrix tilted) = (4,0) ∧
    rightWord (matrix rankOne) (matrix tilted) = (8,0) := by unfold psd; decide

theorem indefinite_equality_example :
    psd tilted ∧ ¬psd signFlip ∧
    product (matrix tilted) (matrix signFlip) ≠ product (matrix signFlip) (matrix tilted) ∧
    leftWord (matrix tilted) (matrix signFlip) = rightWord (matrix tilted) (matrix signFlip) := by
  unfold psd; decide

end Blueprint
