# Audit 32 (Lean 4). Cyclic representations, projection models, clock bounds and reflection-positive semigroups

*Timestamp: `2026-12-13T09:36Z` · Target campaign: Campaign 001 (`arXiv:2611.34924v4`) · Scope: `C03`, `C06`, `C07`, `C11` (`A01`, `A03`, `A05`, `A07`, `J05`, `T08`, `Q01`).*

The Lean 4.36.0 files use only core libraries. The 33 registered checks come from a suite of 72 public theorems. The results concern the abstract structures defined in those files. The applications below distinguish proved implications from assumptions about the physical theory.

---

## 1. `GNSIntertwinerAudit.lean` (`C03` / `A07`)

### 1.1 Cyclic GNS uniqueness and Schur rigidity

`StarAlg` and `StarRep` formalize unital rational `*-`algebras and positive-definite rational inner-product `*-`representations.

- **Canonical GNS uniqueness (`gns_gram_determined_by_state`, `gns_null_kernel_eq`, `gns_intertwiner_unique`, `gns_canonical_unitary_equivalence`):** Inner products $\langle \pi(a)\Omega, \pi(b)\Omega \rangle = \omega(a^* b)$ are fixed by the vector state $\omega$, so two cyclic `*-`representations implementing the same state have identical left GNS kernels and admit a **unique unitary intertwiner** $U$ with $U\Omega_1 = \Omega_2$.
- **Schur's lemma and phase rigidity (`irreducible_every_nonzero_cyclic`, `schur_intertwiner_zero_or_bijective`, `schur_commutant_eigenvalue_forces_scalar`, `pure_isometric_intertwiner_phase_rigidity`):** Every nonzero vector in an algebraically irreducible representation is cyclic; every intertwiner between irreducible representations is either zero or bijective; any commutant intertwiner with an eigenvalue $\lambda$ equals $\lambda \cdot \mathrm{id}$ globally; and two isometric intertwiners aligned up to scalar $\lambda$ on one nonzero vector agree everywhere up to $\lambda \in \{+1, -1\}$. Conversely, any nontrivial idempotent in the commutant refutes irreducibility (`nontrivial_commutant_projection_refutes_irreducible`).
- **Concrete Type I witness (`mat2_rep_is_irreducible`, `mat2_commutant_is_scalar`):** The defining representation of $M_2(\mathbb{Q})$ on $\mathbb{Q}^2$ is explicitly proved irreducible with strictly scalar commutant.

### 1.2 Weyl norm-separation obstructions

The Lean model assumes uniform separation and tests its metric consequences. The distance-two example uses binary sequences. Identifying the family with physical Weyl operators is an extra step.

- **Nonseparability (`cantor_seq_uncountable`, `uncountable_separated_family_nonseparable`, `weyl_cantor_family_nonseparable`):** Any uniformly $\delta$-separated family ($\delta > 0$) indexed by an uncountable type admits no countable subset approximating every element within $\delta / 2$ (hence no countable dense subset). `weyl_cantor_family_nonseparable` instantiates this concretely on $\mathbb{N} \to \mathrm{Bool}$ at pairwise distance $2$.
- **Nowhere continuity and connected-domain obstruction (`separated_family_nowhere_continuous`, `ratLine_no_isolated_points`, `weyl_rat_line_nowhere_continuous`, `separated_family_no_continuous_map_from_connected`, `dedekind_interval_is_connected`):** On any metric space without isolated points (concretely $\mathbb{Q}$), a uniformly separated map is discontinuous at every point; on any connected metric space with two distinct points (and every Dedekind-complete ordered interval is proved connected), no continuous separated map exists. The result concerns continuity in the assumed metric. Operator integration requires additional hypotheses.

### 1.3 Projection models and the limits of the Naimark comparison

The projection calculations and the representation labels play different roles.

- **Projection calculations.** Lean proves that $E_{11}$ is minimal in the matrix model. In $\mathcal P(\mathbb N)/\mathrm{Fin}$, splitting an infinite representative into alternating elements gives two smaller nonzero classes. The Boolean quotient has no minimal nonzero element.
- **Assigned labels.** In both `NaimarkProfile` records, `Irrep` is `Unit` and `UnitarilyEquiv` is constantly `True`. No field relates these labels to representations of `alg`. The theorem `naimark_unique_irrep_independent_of_minimal_proj` shows that these record fields can coexist with either projection result. The separability bridge theorem takes the desired implication as a hypothesis.

**Physical scope.** The [Lean definitions](GNSIntertwinerAudit.lean#L1372-L1426) leave the representation theory of the physical algebra open. [Tanaka’s construction](https://arxiv.org/abs/2609.26930v1) of a $C^*$-algebra counterexample is external. Uniqueness for cyclic representations implementing the same state also leaves open whether the incoming data determine that state.

---

## 2. `J05MoscoAndGibbsAudit.lean` (`J05` / `C06` / `C07` / `A03` / `A05`)

### 2.1 Shift-invariant weights

- **Shift-invariant rank obstruction (`shift_invariant_sumNat`, `shift_symmetry_finite_rank_forces_zero`, `shift_symmetry_nonzero_forces_infinite_rank`, `int_shift_symmetry_infinite_rank`):** If a nonnegative weight sequence $w_k \ge 0$ (modeling $w_k = \operatorname{Tr}(P E_k P)$ under a commuting shift symmetry) satisfies $w_{k+1} = w_k$ and has uniformly bounded partial sums $\sum_{k<N} w_k \le R$, then $w_k = 0$ identically. Conversely, any $w_0 > 0$ drives both one-sided sums $N w_0$ and symmetric $\mathbb{Z}$-windows $(2N+1) w_0$ above every finite ceiling $R$.
- **Finite and infinite sums (`compact_vs_noncompact_symmetry_dichotomy`).** The same positive rational weight $c$ on each label gives a total $M c$ on $M$ labels. Sums over expanding symmetric integer windows are unbounded. The theorem concerns weights. A physical application requires an operator representation and a relation between these sums and rank.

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

### 2.3 Rational quadratic form and series thresholds

- **Exact coercivity biconditional (`squeezedForm_completion`, `beurling_subcritical_coercive`, `beurling_supercritical_collapse`, `beurling_hormander_threshold_dichotomy`):** For $a, b > 0$, the squeezed quadratic form $Q_{a,b}(x, y) = a x^2 + b y^2 + 2 a b x y$ completes symmetrically to $b(y + ax)^2 + a(1 - ab)x^2 = a(x + by)^2 + b(1 - ab)y^2$. Hence $Q_{a,b}$ is strictly positive definite on $\mathbb{Q}^2 \setminus \{0\}$ **if and only if** $ab < 1$; whenever $ab \ge 1$, the nonzero vector $(1, -a)$ evaluates to $a(1 - ab) \le 0$ (null at $ab = 1$, strictly negative for $ab > 1$).
- **Geometric-series threshold (`beurling_geometric_series_dichotomy`):** For $q = ab \ge 0$, $\sum_{k < N} q^k$ is uniformly bounded iff $q < 1$.

### 2.4 Discrete `J05` pincer under `v4` Sec. 5.3's $\nu_k \sim k^{1/3} / s$ scaling

- **Harmonic and cubic-Weyl zero-point divergence (`harmonic_dyadic_lower_bound`, `harmonic_series_unbounded`, `weyl_cubic_zero_point_lower_bound`, `weyl_zero_point_energy_unbounded`):** Any nonnegative frequency sequence satisfying the cleared-radical 3+1D Weyl lower bound $\nu_k^3 \ge c^3 (k + 1)$ ($c > 0$) satisfies $\sum_{k < 2 M^3} \nu_k \ge c M^4$ (a lower bound of order $N^{4/3}$ at $N = 2 M^3$), driving the unsubtracted vacuum energy $\frac{1}{2}\sum_{k < N} \nu_k$ above every finite budget $\Lambda$.
- **Unsubtracted window collapse and concrete witness (`weyl_unsubtracted_clock_collapse`, `weylStepFreq_satisfies_scaling`, `mosco_comparator_tail_bound`):** Beyond an explicit $N_0$, every unsubtracted occupation state $\sum_{k < N} \nu_k (n_k + 1/2)$ exceeds $\Lambda$, emptying the fixed-budget window. `weylStepFreq s k := natCbrtCeil (k + 1) / s` explicitly witnesses `WeylCubicScaling` with $c = 1/s$. Separately, `mosco_comparator_tail_bound` certifies the `A03` confinement tail estimate $\sum_{\lambda_i > L} p_i \le ((\ell + b)/a)/L$ under a common lower-semibounded comparator $a\langle H_0 \rangle - b \le q \le \ell$.

---

## 3. `ContinuousOSBridgeAudit.lean` (`C11` / `T08` / `Q01`)

### 3.1 Abstract reflection-positive OS semigroup engine

`OSSystem` packages a rational vector space with a reflection-positive symmetric bilinear form $\langle \theta f, g \rangle$ and a symmetric additive semigroup $T_t$ over an arbitrary additive time monoid $(\tau, 0, +)$ (covering both nonnegative rational time $\mathbb{Q}_{\ge 0}$ and discrete steps $\mathbb{N}$).

- **Quotient descent (`os_cauchy_schwarz`, `os_null_orthogonal`, `os_contraction_step`, `os_semigroup_preserves_null`, `os_semigroup_respects_quotient`):** From $\|T_t f\|_{\mathrm{OS}}^4 \le \|f\|_{\mathrm{OS}}^2 \|T_{2t} f\|_{\mathrm{OS}}^2$, the OS null subspace is $T_t$-invariant and $T_t$ descends cleanly to the OS quotient.
- **Iterated dyadic Cauchy–Schwarz and contractivity (`os_dyadic_cauchy_schwarz`, `os_contraction_of_bounded_orbit`, `os_contraction_of_poly_growth`, `os_semibounded_of_exp_growth`, `os_positive_of_halving`):** By dyadic induction,
  $$
  \left(\|T_t f\|_{\mathrm{OS}}^2\right)^{2^k} \le \left(\|f\|_{\mathrm{OS}}^2\right)^{2^k - 1} \|T_{2^k t} f\|_{\mathrm{OS}}^2.
  $$
  Using Bernoulli's inequality and Archimedean exhaustion in $\mathbb{Q}$, this implies exact contractivity $\|T_t f\|_{\mathrm{OS}}^2 \le \|f\|_{\mathrm{OS}}^2$ under **both** bounded dyadic orbits and **arbitrary-degree polynomial slab growth** $C(1 + 2^k s)^d$, spectral semiboundedness $\|T_t f\|_{\mathrm{OS}}^2 \le M \|f\|_{\mathrm{OS}}^2$ under exponential growth $C M^{2^k}$, and positivity $\langle f, T_t f \rangle_{\mathrm{OS}} \ge 0$ whenever $t$ admits a half-step $t = h + h$.
- **Diagonal criteria (`trace_class_implies_compact_resolvent`).** In this model, `TraceClassClosedCut` bounds diagonal partial sums along each orthonormal sequence. `CompactResolventAt` requires an entry smaller than each prescribed positive tolerance along every such sequence. The first implies the second for a positive transfer operator. Relating these predicates to a physical operator and its resolvent requires separate analysis.

### 3.2 Decay with unbounded diagonal sums

- **Rational-time Cauchy kernel example (`cauchy_kernel_psd`, `cauchyST_psd`, `cauchyQFT_positive_and_contractive`, `cauchyBasis_orthonormal`, `cauchyBasis_slab_decay`, `os_plus_slab_not_trace_class`):** On finitely supported spacetime insertions over $\mathbb{N} \times \mathbb{Q}_{\ge 0}$ with kernel $K((k_1, x_1), (k_2, x_2)) = \delta_{k_1, k_2} / (1 + x_1 + x_2)$, reflection positivity is proved from scratch via the exact algebraic Schur-complement identity
  $$
  \sum_{i,j=0}^n \frac{c_i c_j}{a_i + a_j}
  = \frac{1}{2 a_0}\left(c_0 + \sum_{i=1}^n \frac{2 a_0 c_i}{a_0 + a_i}\right)^2
  + \sum_{i,j=1}^n \frac{d_i d_j c_i c_j}{a_i + a_j}, \qquad d_i = \frac{a_i - a_0}{a_i + a_0}.
  $$
  Invoking our own abstract OS theorems (`os_positive_of_halving` with $t/2$ and `os_contraction_of_bounded_orbit`), `cauchyQFTSystem` is universally positive and contractive for every nonnegative rational time $t \ge 0$ and satisfies strict polynomial thin-slab decay $\|T_t e_k\|_{\mathrm{OS}}^2 = 1/(1 + 2t)$ on an orthonormal family $\{e_k\}$. Yet at **every** $t \ge 0$, $\langle e_k, T_t e_k \rangle_{\mathrm{OS}} = 1/(1 + t) > 0$ uniformly in $k$, violating both model predicates `TraceClassClosedCut` and `CompactResolventAt`.
- **Discrete exponential mass-gap foil (`massGap_exponential_contraction`, `massGap_foil_not_trace_class_or_compact`):** Even with strict exponential mass-gap contraction $\|T_n f\|_{\mathrm{OS}}^2 \le (1/4)^n \|f\|_{\mathrm{OS}}^2$ (eigenvalues $\lambda_k = (k+1)/(2k+3) \in [1/3, 1/2)$), both `TraceClassClosedCut` and `CompactResolventAt` still fail at every Euclidean length $n \ge 0$.

**Physical scope.** Both examples separate decay in time from summability over modes. The [two predicates](ContinuousOSBridgeAudit.lean#L673-L694) model diagonal tests. Neither example constructs the preparation in `A01` or the clock comparison in `A03`. Completion to a Hilbert space, real-time continuation and classification of the physical operator algebra remain open here.

---

## 4. Sources, provenance, and AI-assistance disclosure

| Source | Role and verification basis |
|---|---|
| V. Chandrasekaran, *An algebraic quantization of gravity from the null cone*, `arXiv:2611.34924v4` (submitted 2026-12-09) | Target paper for Campaign 001 claims `C03`, `C06`, `C07`, `C11` and `v4` Sec. 5.3 cubic frequency scaling. |
| R. Tanaka, *A separably representable counterexample to Naimark’s problem in ZFC*, `arXiv:2609.26930` | Motivates the projection examples. The physical representation theory lies outside this Lean model. |
| D. S. Ageev, *On the Null-Cone Description of Gravity with Matter in Higher Dimensions*, `arXiv:2612.15375` | Motivates the shift-symmetry infinite-rank obstruction and compact-vs-noncompact target dichotomy (`J05` / `C07`). |
| M. R. Douglas, S. Hoback, A. Mei, and R. Nissim, *Formalization of QFT*, `arXiv:2603.15770`; `yang-mills-group/OpenAI-YM-20261028` | Motivate the Osterwalder–Schrader semigroup examples (`C11` / `T08` / `Q01`). |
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
