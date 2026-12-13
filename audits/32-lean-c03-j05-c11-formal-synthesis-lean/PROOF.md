# Audit 32 (Lean 4). GNS intertwiner rigidity, Weyl/Naimark obstructions, J05 shift/Gibbs/Beurling/cubic-Weyl synthesis, and the continuous OS bridge

*Timestamp: `2026-12-13T09:36Z` · Target campaign: Campaign 001 (`arXiv:2611.34924v4`) · Scope: `C03`, `C06`, `C07`, `C11` (`A01`, `A03`, `A05`, `A07`, `J05`, `T08`, `Q01`).*

This zero-dependency core Lean `4.36.0` package (`Init` / `Init.*` only, zero Mathlib, zero `sorry`, zero custom axioms) formalizes **72 authored public theorems** (33 registered Layer 1 witnesses) across three independent mathematical libraries plus `VerifyAxioms.lean`. Every abstract interface is paired with explicit non-vacuous concrete witnesses, and every negative separation is certified by an explicit countermodel constructed from scratch inside core Lean.

---

## 1. `GNSIntertwinerAudit.lean` (`C03` / `A07`)

### 1.1 Cyclic GNS uniqueness and Schur rigidity

`StarAlg` and `StarRep` formalize unital rational `*-`algebras and positive-definite rational inner-product `*-`representations.

- **Canonical GNS uniqueness (`gns_gram_determined_by_state`, `gns_null_kernel_eq`, `gns_intertwiner_unique`, `gns_canonical_unitary_equivalence`):** Inner products $\langle \pi(a)\Omega, \pi(b)\Omega \rangle = \omega(a^* b)$ are fixed by the vector state $\omega$, so two cyclic `*-`representations implementing the same state have identical left GNS kernels and admit a **unique unitary intertwiner** $U$ with $U\Omega_1 = \Omega_2$.
- **Schur's lemma and phase rigidity (`irreducible_every_nonzero_cyclic`, `schur_intertwiner_zero_or_bijective`, `schur_commutant_eigenvalue_forces_scalar`, `pure_isometric_intertwiner_phase_rigidity`):** Every nonzero vector in an algebraically irreducible representation is cyclic; every intertwiner between irreducible representations is either zero or bijective; any commutant intertwiner with an eigenvalue $\lambda$ equals $\lambda \cdot \mathrm{id}$ globally; and two isometric intertwiners aligned up to scalar $\lambda$ on one nonzero vector agree everywhere up to $\lambda \in \{+1, -1\}$. Conversely, any nontrivial idempotent in the commutant refutes irreducibility (`nontrivial_commutant_projection_refutes_irreducible`).
- **Concrete Type I witness (`mat2_rep_is_irreducible`, `mat2_commutant_is_scalar`):** The defining representation of $M_2(\mathbb{Q})$ on $\mathbb{Q}^2$ is explicitly proved irreducible with strictly scalar commutant.

### 1.2 Weyl norm-separation obstructions

Continuum Weyl source algebras carry families of unitaries $\{W_x\}$ separated by $\|W_x - W_y\| = 2$ for $x \neq y$. `RatMetric` formalizes these norm-topology obstructions directly:

- **Nonseparability (`cantor_seq_uncountable`, `uncountable_separated_family_nonseparable`, `weyl_cantor_family_nonseparable`):** Any uniformly $\delta$-separated family ($\delta > 0$) indexed by an uncountable type admits no countable subset approximating every element within $\delta / 2$ (hence no countable dense subset). `weyl_cantor_family_nonseparable` instantiates this concretely on $\mathbb{N} \to \mathrm{Bool}$ at pairwise distance $2$.
- **Nowhere continuity and connected-domain obstruction (`separated_family_nowhere_continuous`, `ratLine_no_isolated_points`, `weyl_rat_line_nowhere_continuous`, `separated_family_no_continuous_map_from_connected`, `dedekind_interval_is_connected`):** On any metric space without isolated points (concretely $\mathbb{Q}$), a uniformly separated map is discontinuous at every point; on any connected metric space with two distinct points (and every Dedekind-complete ordered interval is proved connected), no continuous separated map exists. Thus continuum Weyl generators cannot be integrated in operator norm.

### 1.3 Naimark / nonseparability independence (`A07` narrowing)

`ProjAlgebra` separates algebras with minimal (rank-1 / compact) projections from atomless projection lattices (`atomless_has_no_minimal_proj`).

- **Concrete contrasting projection algebras (`mat2_has_minimal_proj`, `powerNatModFin_isAtomless`, `powerNatModFin_no_minimal_proj`):** $M_2(\mathbb{Q})$ has minimal projection $E_{11}$, whereas the Boolean Calkin quotient $\mathcal{P}(\mathbb{N}) / \mathrm{Fin}$ (constructed via `Quotient` modulo finite symmetric difference and halved deterministically by cumulative-count parity `evenHalf`) is proved atomless with zero minimal projections.
- **Logical independence (`naimark_unique_irrep_independent_of_minimal_proj`, `naimark_separable_bridge_recovers_minimal`):** Over `NaimarkProfile`, having a unique unitary equivalence class of irreducible representations (`UniqueIrrepClass`) is consistent with both `HasMinimalProj` (Type I $M_2(\mathbb{Q})$) and `¬ HasMinimalProj` (atomless $\mathcal{P}(\mathbb{N})/\mathrm{Fin}$ foil) unless a separability/compactness bridge is supplied.

**Scope boundary for Section 1:** The Lean proof certifies abstract GNS/Schur rigidity, metric Weyl nonseparability/discontinuity, atomlessness of $\mathcal{P}(\mathbb{N})/\mathrm{Fin}$, and model-theoretic independence between `UniqueIrrepClass` and `HasMinimalProj` without a separability hypothesis. Constructing a simple, unital, separably representable nonseparable $C^*$-algebra countering Naimark's problem in ZFC is an external theorem due to Ryotaro Tanaka (`arXiv:2609.26930`), not formalized here, and the physical identification of Chandrasekaran's continuum algebra and norm-density in `C03` / `A07` (`T06`) remains open.

---

## 2. `J05MoscoAndGibbsAudit.lean` (`J05` / `C06` / `C07` / `A03` / `A05`)

### 2.1 Shift-symmetry infinite-rank theorem (Ageev `arXiv:2612.15375`)

- **Shift-invariant rank obstruction (`shift_invariant_sumNat`, `shift_symmetry_finite_rank_forces_zero`, `shift_symmetry_nonzero_forces_infinite_rank`, `int_shift_symmetry_infinite_rank`):** If a nonnegative weight sequence $w_k \ge 0$ (modeling $w_k = \operatorname{Tr}(P E_k P)$ under a commuting shift symmetry) satisfies $w_{k+1} = w_k$ and has uniformly bounded partial sums $\sum_{k<N} w_k \le R$, then $w_k = 0$ identically. Conversely, any $w_0 > 0$ drives both one-sided sums $N w_0$ and symmetric $\mathbb{Z}$-windows $(2N+1) w_0$ above every finite ceiling $R$.
- **Compact vs. noncompact dichotomy (`compact_shift_exact_finite_rank`, `compact_vs_noncompact_symmetry_dichotomy`):** A finite symmetry group of order $M > 0$ permits exact finite total rank $M c > 0$, whereas noncompact $\mathbb{Z}$-shift symmetry at the same $c > 0$ excludes every finite rank bound.

### 2.2 Algebraic Gibbs–Jensen / KL remainder and Le Cam–Pinsker minorant

Define the rational midpoint-split bracket on $x > 0$:

$$
\mathrm{logLo}(x) := \frac{x - 1}{2x} + \frac{x - 1}{x + 1}, \qquad
\mathrm{logHi}(x) := \frac{x - 1}{2} + \frac{x - 1}{x + 1}.
$$

- **Non-vacuity and ordered-field bridge (`logLo_le_logHi`, `logLo_satisfies_bracket`, `logHi_satisfies_bracket`, `ordered_field_log_midpoint_lower`):** For all $x > 0$, $\mathrm{logHi}(x) - \mathrm{logLo}(x) = (x - 1)^2 / (2x) \ge 0$, so `LogBracket` has explicit rational witnesses (`logLo`, `logHi`). In any ordered field (`OrderedFieldLog`, including $\mathbb{R}$), the two standard logarithm axioms $L(ab) = L(a) + L(b)$ and $L(t) \le t - 1$ entail $\mathrm{logLo}(x) \le L(x)$ by splitting $1/x = \frac{x+1}{2x} \cdot \frac{2}{x+1}$.
- **Gibbs–KL quadratic minorant, Le Cam–Pinsker bound, and Jensen gaps (`gibbs_kl_quadratic_minorant`, `discrete_kl_triangular_minorant`, `discrete_kl_pinsker_l1_bound`, `discrete_kl_zero_iff_eq`, `discrete_jensen_variance_identity`, `discrete_jensen_entropy_gap`):** For every $L$ satisfying `LogBracket L`:
  1. $x L(x) - x + 1 \ge \frac{(x - 1)^2}{2(x + 1)} \ge 0$ for all $x > 0$, strictly positive for $x \neq 1$;
  2. For finite positive probability distributions $p, q$, $D_{\mathrm{KL}}(p \| q) \ge \frac{1}{2}\sum_i \frac{(p_i - q_i)^2}{p_i + q_i} \ge 0$ and $\left(\sum_i |p_i - q_i|\right)^2 \le 4 D_{\mathrm{KL}}(p \| q)$, with $D_{\mathrm{KL}}(p \| q) = 0 \iff p = q$;
  3. Discrete probability-weighted variance equals $\sum w_i (x_i - \mu)^2 \ge 0$, and the relative-entropy Jensen gap satisfies $\sum w_i x_i L(x_i / \mu) \ge \sum w_i \frac{(x_i - \mu)^2}{2(x_i + \mu)} \ge 0$.

### 2.3 Beurling–Hörmander threshold dichotomy (`a * b < 1` vs. `a * b >= 1`)

- **Exact coercivity biconditional (`squeezedForm_completion`, `beurling_subcritical_coercive`, `beurling_supercritical_collapse`, `beurling_hormander_threshold_dichotomy`):** For $a, b > 0$, the squeezed quadratic form $Q_{a,b}(x, y) = a x^2 + b y^2 + 2 a b x y$ completes symmetrically to $b(y + ax)^2 + a(1 - ab)x^2 = a(x + by)^2 + b(1 - ab)y^2$. Hence $Q_{a,b}$ is strictly positive definite on $\mathbb{Q}^2 \setminus \{0\}$ **if and only if** $ab < 1$; whenever $ab \ge 1$, the nonzero vector $(1, -a)$ evaluates to $a(1 - ab) \le 0$ (null at $ab = 1$, strictly negative for $ab > 1$).
- **Geometric-series threshold (`beurling_geometric_series_dichotomy`):** For $q = ab \ge 0$, $\sum_{k < N} q^k$ is uniformly bounded iff $q < 1$.

### 2.4 Discrete `J05` pincer under `v4` Sec. 5.3's $\nu_k \sim k^{1/3} / s$ scaling

- **Harmonic and cubic-Weyl zero-point divergence (`harmonic_dyadic_lower_bound`, `harmonic_series_unbounded`, `weyl_cubic_zero_point_lower_bound`, `weyl_zero_point_energy_unbounded`):** Any nonnegative frequency sequence satisfying the cleared-radical 3+1D Weyl lower bound $\nu_k^3 \ge c^3 (k + 1)$ ($c > 0$) satisfies $\sum_{k < 2 M^3} \nu_k \ge c M^4$ (exact $\Theta(N^{4/3})$ growth at $N = 2 M^3$), driving the unsubtracted vacuum energy $\frac{1}{2}\sum_{k < N} \nu_k$ above every finite budget $\Lambda$.
- **Unsubtracted window collapse and concrete witness (`weyl_unsubtracted_clock_collapse`, `weylStepFreq_satisfies_scaling`, `mosco_comparator_tail_bound`):** Beyond an explicit $N_0$, every unsubtracted occupation state $\sum_{k < N} \nu_k (n_k + 1/2)$ exceeds $\Lambda$, emptying the fixed-budget window. `weylStepFreq s k := natCbrtCeil (k + 1) / s` explicitly witnesses `WeylCubicScaling` with $c = 1/s$. Separately, `mosco_comparator_tail_bound` certifies the `A03` confinement tail estimate $\sum_{\lambda_i > L} p_i \le ((\ell + b)/a)/L$ under a common lower-semibounded comparator $a\langle H_0 \rangle - b \le q \le \ell$.

---

## 3. `ContinuousOSBridgeAudit.lean` (`C11` / `T08` / `Q01`)

### 3.1 Abstract reflection-positive OS semigroup engine

`OSSystem` packages a rational vector space with a reflection-positive symmetric bilinear form $\langle \theta f, g \rangle$ and a symmetric additive semigroup $T_t$ over an arbitrary additive time monoid $(\tau, 0, +)$ (covering both continuous rational time $\mathbb{Q}_{\ge 0}$ and discrete steps $\mathbb{N}$).

- **Quotient descent (`os_cauchy_schwarz`, `os_null_orthogonal`, `os_contraction_step`, `os_semigroup_preserves_null`, `os_semigroup_respects_quotient`):** From $\|T_t f\|_{\mathrm{OS}}^4 \le \|f\|_{\mathrm{OS}}^2 \|T_{2t} f\|_{\mathrm{OS}}^2$, the OS null subspace is $T_t$-invariant and $T_t$ descends cleanly to the OS quotient.
- **Iterated dyadic Cauchy–Schwarz and contractivity (`os_dyadic_cauchy_schwarz`, `os_contraction_of_bounded_orbit`, `os_contraction_of_poly_growth`, `os_semibounded_of_exp_growth`, `os_positive_of_halving`):** By dyadic induction,
  $$
  \left(\|T_t f\|_{\mathrm{OS}}^2\right)^{2^k} \le \left(\|f\|_{\mathrm{OS}}^2\right)^{2^k - 1} \|T_{2^k t} f\|_{\mathrm{OS}}^2.
  $$
  Using Bernoulli's inequality and Archimedean exhaustion in $\mathbb{Q}$, this implies exact contractivity $\|T_t f\|_{\mathrm{OS}}^2 \le \|f\|_{\mathrm{OS}}^2$ under **both** bounded dyadic orbits and **arbitrary-degree polynomial slab growth** $C(1 + 2^k s)^d$, spectral semiboundedness $\|T_t f\|_{\mathrm{OS}}^2 \le M \|f\|_{\mathrm{OS}}^2$ under exponential growth $C M^{2^k}$, and positivity $\langle f, T_t f \rangle_{\mathrm{OS}} \ge 0$ whenever $t$ admits a half-step $t = h + h$.
- **Trace-class vs. compact-resolvent hierarchy (`trace_class_implies_compact_resolvent`):** For any positive $T_t$, closed-cut trace finiteness (`TraceClassClosedCut`) implies `CompactResolventAt`.

### 3.2 Constructive-QFT foils: continuous OS + slab decay does NOT entail `A01` or `A03`

- **Continuous-time Cauchy/Hankel QFT foil (`cauchy_kernel_psd`, `cauchyST_psd`, `cauchyQFT_positive_and_contractive`, `cauchyBasis_orthonormal`, `cauchyBasis_slab_decay`, `os_plus_slab_not_trace_class`):** On finitely supported spacetime insertions over $\mathbb{N} \times \mathbb{Q}_{\ge 0}$ with kernel $K((k_1, x_1), (k_2, x_2)) = \delta_{k_1, k_2} / (1 + x_1 + x_2)$, reflection positivity is proved from scratch via the exact algebraic Schur-complement identity
  $$
  \sum_{i,j=0}^n \frac{c_i c_j}{a_i + a_j}
  = \frac{1}{2 a_0}\left(c_0 + \sum_{i=1}^n \frac{2 a_0 c_i}{a_0 + a_i}\right)^2
  + \sum_{i,j=1}^n \frac{d_i d_j c_i c_j}{a_i + a_j}, \qquad d_i = \frac{a_i - a_0}{a_i + a_0}.
  $$
  Invoking our own abstract OS theorems (`os_positive_of_halving` with $t/2$ and `os_contraction_of_bounded_orbit`), `cauchyQFTSystem` is universally positive and contractive for every continuous rational time $t \ge 0$ and satisfies strict polynomial thin-slab decay $\|T_t e_k\|_{\mathrm{OS}}^2 = 1/(1 + 2t)$ on an orthonormal basis $\{e_k\}$. Yet at **every** $t \ge 0$, $\langle e_k, T_t e_k \rangle_{\mathrm{OS}} = 1/(1 + t) > 0$ uniformly in $k$, refuting both `TraceClassClosedCut` (`A01`) and `CompactResolventAt` (`A03`).
- **Discrete exponential mass-gap foil (`massGap_exponential_contraction`, `massGap_foil_not_trace_class_or_compact`):** Even with strict exponential mass-gap contraction $\|T_n f\|_{\mathrm{OS}}^2 \le (1/4)^n \|f\|_{\mathrm{OS}}^2$ (eigenvalues $\lambda_k = (k+1)/(2k+3) \in [1/3, 1/2)$), both `TraceClassClosedCut` and `CompactResolventAt` still fail at every Euclidean length $n \ge 0$.

**Scope boundary for Section 3:** These theorems formalize the algebraic/dyadic OS contraction engine and prove that continuous OS reconstruction plus thin-slab or mass-gap decay does not discharge `A01` or `A03` (`Q01` / `C07`). Full real-analytic continuation to Lorentzian Wightman distributions, Hilbert-space completion, and CDMW operator-algebra classification in `T08` remain open beyond this rational-core bridge.

---

## 4. Sources, provenance, and AI-assistance disclosure

| Source | Role and verification basis |
|---|---|
| V. Chandrasekaran, *An algebraic quantization of gravity from the null cone*, `arXiv:2611.34924v4` (submitted 2026-12-09) | Target paper for Campaign 001 claims `C03`, `C06`, `C07`, `C11` and `v4` Sec. 5.3 cubic frequency scaling. |
| R. Tanaka, *A separably representable counterexample to Naimark's problem in ZFC*, `arXiv:2609.26930` | Motivates separating `UniqueIrrepClass` from minimal/compact projections without a separability hypothesis (`A07`). |
| D. S. Ageev, *On the Null-Cone Description of Gravity with Matter in Higher Dimensions*, `arXiv:2612.15375` | Motivates the shift-symmetry infinite-rank obstruction and compact-vs-noncompact target dichotomy (`J05` / `C07`). |
| M. R. Douglas, S. Hoback, A. Mei, and R. Nissim, *Formalization of QFT*, `arXiv:2603.15770`; `yang-mills-group/OpenAI-YM-20261028` | Motivate the continuous Osterwalder–Schrader dyadic contraction architecture and infinite-volume constructive-QFT foil (`C11` / `T08` / `Q01`). |
| Campaign 001 Audits [09](../09-app-e-lorentzian-euclidean-lean/PROOF.md), [10](../10-sec42-pure-extension-inequivalence-lean/PROOF.md), [24](../24-j02-c07-routes-equivalence-and-v2-gluing/PROOF.md), [25](../25-j05-compactness-vs-spectral-escape/PROOF.md), [26](../26-j02-j05-formal-lean-synthesis/PROOF.md), and [27](../27-j05-exact-clock-jensen-minorant-and-two-cone-bessel/PROOF.md) | Prior in-repo Lean and analytical results complemented by this synthesis. |

**AI-assistance disclosure:** All Lean 4 definitions, proofs, witnesses, and documentation in this audit were authored clean-room with AI engineering assistance (Antigravity / Gemini) under the repository MIT license and independently typechecked by the pinned Lean `4.36.0` kernel and `leanchecker`. Independent specialist physics review is pending.

---

## 5. Kernel inventory and replay

| Module | Authored public theorems | Registered Layer 1 witnesses |
|---|---:|---:|
| `GNSIntertwinerAudit` | 25 | 11 (`C03`) |
| `J05MoscoAndGibbsAudit` | 28 | 13 (`C06`: 9, `C07`: 4) |
| `ContinuousOSBridgeAudit` | 19 | 9 (`C07`: 1, `C11`: 8) |
| **Total** | **72** | **33** |

Stdin axiom replay (`VerifyAxioms.lean`) certifies **4** theorems with zero axiom dependencies and **68** theorems using only the three standard Lean axioms `[propext, Classical.choice, Quot.sound]` (zero `sorryAx`, zero custom axioms, zero compiler-trust axioms).

From this directory:

```sh
lake build
awk '/^import / || /^#print axioms /' VerifyAxioms.lean | lake env lean --stdin
```

From the repository root:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 scripts/check_lean_policy.py
PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_claims.py
```
