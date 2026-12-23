# Audit 40 (Lean 4). Quantitative corner-phase resolvent-tail rank budgets, replica incompatibility, and isospectral focusing thresholds

*Timestamp: `2026-12-23T01:34Z` · Target campaign: Campaign 001 (`arXiv:2611.34924v5`) · Scope: `C06`, `C07` (acknowledging `G01`, `G02`).*

This Lean `4.36.0` package uses core `Init` libraries only (zero Mathlib, zero external dependencies, zero custom axioms, `-DwarningAsError=true`). All **15** authored public theorems (`11 + 4`) are registered as Layer 1 witnesses in `audit.json` and depend strictly on the standard axioms `[propext, Classical.choice, Quot.sound]`.

## Scope separation: kernel-checked theorems vs. external analytic inputs

Lean certifies exact rational (`Rat`), integer (`Int`), finite-sum (`Fin n`), and `2×2` matrix theorems over the explicit hypotheses written in each file. The following continuum and computational inputs remain **external** to the Lean kernel:

1. **Spectral theorem & functional calculus:** deriving `B_N² ≤ τ² I + (1 − τ²) P_N` for `B_N = L(L + T_N)⁻¹ P_{M_N}`, `P_N = 1_{[0,ℓ]}(T_N) P_{M_N}`, and `τ = L / (L + ℓ)` (Chandrasekaran v5 Eq. (C.14)), as well as Kato's first representation theorem on nondense closed forms and zero extension on `M^⊥`.
2. **Riemann–Lebesgue & Hilbert-space frame bounds:** constructing shifted observer probes `Ω_j = U_{js} Ω` whose synthesis Gram matrix satisfies `‖G‖ ≤ 1 + η` (for fixed `k, η`, or uniformly in `k` for Gaussian packets with spacing `s ≥ √(2 log(1 + 2/η)) / σ`), and proving `∑_a |⟨e_a, Ω_j⟩|² = ‖P_N Ω_j‖²`.
3. **Physical gravitational chart & domain matching:** separating the real log-area coordinate `h_j` in `K_A`, accounting for the fixed-fraction cap symplectic rim defect (`dΩ_literal ≠ 0` at fixed `v = ε`, Audits 20 and 33; requiring a corrected mixed-term chart hypothesis), establishing fibrewise closure without `x`-coupling self-adjoint extensions, resolving the incoming-vs-outgoing/gauge-reduced domain (including the conditional sister-mode `ξ_k` observation), and linking v5 footnote 24 and §7.2.
4. **Analytic bounds for the focusing family:** the Taylor inequality `cos θ ≤ 1 − θ²/2 + θ⁴/24`, blockwise absolute continuity of `Ξ_n(t)`, matrix exponential integration over the two length-`1/6` plateaux, smooth switching bound `|g'| ≤ 9`, and the interval-certified `65`-state vs. infinite-rank computation (sibling companion Audit 39).
5. **Signed cycle reality & replica ensemble identification:** applying the quarter-gap bound to `Re Z_P[X]` (since radiative insertions need not commute), distinguishing the vacuum signal `δ_η` (Eq. (5.50)) from the uncut response (Eq. (5.53b)), separating exact fixed-area compression `R_V(2)` from the regulated one-loop ensemble (Eq. (D.73)), requiring positive finite rank `0 < d_N < ∞` for replica ratios, and supplying a nonvanishing replica ratio, a uniform positive weight floor, and arbitrarily large admissible fixed probe families with controlled Gram bounds to turn L5b into an asymptotic contradiction.

---

## 1. `ClockProbes.lean` (11 public theorems)

| ID | Theorem | Formalized content |
|---|---|---|
| L1 | `one_probe_resolvent_lower_bound` | From `0 ≤ τ ≤ 1`, `0 ≤ p ≤ 1`, and `(b − e)_+² ≤ τ² + (1 − τ²) p`, proves `0 ≤ ((b − e)_+² − τ²)_+ ≤ (1 − τ²) p ≤ 1 − τ²`. |
| L2 | `frame_mass_sum_bound` | Exact finite double-sum interchange `∑_j ∑_a M_{a,j} = ∑_a ∑_j M_{a,j}` and Bessel frame bound `≤ (1 + η) d` when each row sums to at most `1 + η`. |
| L3 | `sharp_projection_rank_budget` | Sharp-projection specialization (`τ = 0`): `(b − e_j)_+² ≤ p_j` and `∑ p_j ≤ (1 + η) d` give `∑ (b − e_j)_+² ≤ (1 + η) d`. |
| L4 | `resolvent_tail_rank_budget` | Chains L1 and L2 to prove `S := ∑_j ((b − e_j)_+² − τ²)_+ ≤ (1 + η)(1 − τ²) d`. |
| L4b | `resolvent_threshold_strict_necessity` | Countermodel to the scalar inequalities showing strict excess `b > τ` is a **sufficient margin** whose weakening to equality `b = τ` does not guarantee rank growth via L4: at `b = τ`, `e_j = 0`, `p_j = 0`, `S = 0` and `d = 0` satisfies L4 for every `k`; for any `b > τ` at zero commutator error `e_0 = 0` (with `0 ≤ τ < 1`, `η ≥ 0`), `(1 + η)(1 − τ²) > 0` and the single-probe excess is strictly positive, ruling out `d = 0`. Does **not** prove strict excess is necessary for rank growth in general (symbol retained for reference stability). |
| L5a | `replica_ratio_two_sided_bounds` | For `N ≥ 1` weights `0 < c ≤ w_i ≤ 1`, proves `1/N ≤ R ≤ 1/(c N)` (Cauchy–Schwarz on the left, `w_i² ≤ w_i` and `∑ w_i ≥ c N` on the right) and exact equality `R = 1/N` when all `w_i = w_0 > 0`. |
| L5b | `resolvent_replica_incompatibility` | Requires positive finite rank `0 < d < ∞` (`d : Nat`, `d ≥ 1`). Chains L4 and L5a (with Gram-bound slack `η ≥ 0`, per-probe commutator errors `e_j`, and weights `0 < c ≤ w_i ≤ 1`) to prove `c R d ≤ 1` and `c R S ≤ (1 + η)(1 − τ²)`. Turning this into an asymptotic contradiction additionally requires a nonvanishing replica ratio, a uniform positive weight floor, and arbitrarily large admissible fixed probe families with controlled Gram bounds. |
| L6 | `fixed_observer_survival_unbounded_rank` | For any proposed uniform rank cap `D : Nat`, `η ≥ 0`, `0 ≤ τ < 1`, and margin `τ < b − ε` (valid for any `ε : Rat`, in particular `ε ≥ 0`), explicitly constructs `k > 0` such that `e_j ≤ ε` forces `(1 + η)(1 − τ²) D < S` and contradicts every frame of rank `d ≤ D`. |
| L7 | `bessel_cdf_leakage_lower_bound` | For `N ≥ 1` weights `0 ≤ p_j ≤ 1` with `∑ p_j ≤ d`, proves `N − d ≤ ∑ (1 − p_j)`, `1 − d/N ≤ (∑ (1 − p_j))/N`, and nonnegativity of average leakage. |
| L9 | `signed_cycle_variance_and_quarter_gap` | v5 Appendix D.2, Eqs. (D.24)–(D.25), with Candler's (S17) quarter-gap refinement: for `m ≥ 1` weights `0 < c ≤ w_i ≤ 1` (`D = ∑ w_i`), `r ≥ 1`, `trOut ≤ m/r`, and `num ≤ w² D + s_*² trOut`, proves `D ≥ c m > 0`, `num / D ≤ w² + s_*² / (r c)`, and `D (Δ − δ_η/2) ≤ −(δ_η/4) c m` whenever `δ_η > 0` and `Δ ≤ δ_η/4`. |
| L10 | `circle_kinetic_rank_count_identity` | Exact bijection `idxToMode : Fin (1 + 2 K) → {m : Int \| m² ≤ K²}` (proving `m² ≤ K² ↔ −K ≤ m ≤ K`, image bound, injectivity, and surjectivity), plus the conditional rational cutoff equivalence `1 + piSq4 · ε · m² ≤ ℓ ↔ m² ≤ K²` for any positive rationals `piSq4, ε` satisfying `piSq4 · ε · K² ≤ ℓ − 1 < piSq4 · ε · (K + 1)²` (substituting the real constant `4π²` for `piSq4` is **external**). |

---

## 2. `FocusingThreshold.lean` (4 public theorems)

| ID | Theorem | Formalized content |
|---|---|---|
| L8a | `focusing_rotation_derivative_floor` | For `m ≥ 0` and `0 < s ≤ 1` (representing `n^{-d}`), setting `θ = s / (8(1 + m))` guarantees `0 < θ ≤ 1/8`, `9 m θ ≤ 9/8`, and `2 − 9 m θ ≥ 7/8`. |
| L8b | `rank_one_projection_sum_spectrum` | Under `c² + s² = 1`, proves idempotence of `P_0` and `P_θ`, `trace(P_0 + P_θ) = 2`, `det(P_0 + P_θ) = s² = (1 − c)(1 + c)`, characteristic polynomial `(λ − (1 − c))(λ − (1 + c))` with roots exactly `1 ± c`, and commutator `[P_0, P_θ] = [[0, c s], [−c s, 0]]` (nonzero whenever `c s ≠ 0`). |
| L8c | `cos_lower_bound_polynomial` | For `0 ≤ θ ≤ 1/8` and `c ≤ 1 − θ²/2 + θ⁴/24`, proves `θ²(12 − θ²)/24 ≤ 1 − c`, `(12 − θ²)/24 ≥ 767/1536`, and `θ²/4 ≤ 1 − c`. |
| L8d | `focusing_two_plateau_and_threshold` | Given the analytic lower and upper plateau estimates and a rational cosine upper estimate (for `m ≥ 0`, `w ≥ 0`, `0 < s ≤ 1`, `em1 ≥ 0`), derives the explicit rational denominator constants `1536` and `64` (`w · em1 · s² / (1536 (1 + m)²) ≤ L_min ≤ w (e1 − 1) + w · e1 · em1 · s² / (64 (1 + m)²)`). Lean establishes no exponential identity, cosine realization, matrix integral, or minimum-eigenvalue characterization. |

---

## 3. Prior-art attribution, sources, and AI-assistance disclosure

The abstract gravitational corner phase obstruction and CDF-phase argument are **direct prior art** and are credited explicitly as the starting point for this quantitative formalization:

| Source | Role |
|---|---|
| **S31** — OpenPhysicsForum, *What does a clock bound count?*, `OpenPhysicsForum/null-cone-QG` @ `ed3339a2946021c04096b65ffa1b424ab3b6f462` (`docs/diamond/clock.tex`, `docs/diamond/Window.lean`) | Direct predecessor for the `L²(ℝ, dx; F)` corner-mode clock obstruction, v5 application, CDF phases, finite-cutoff bounds, and standalone Lean `Window.lean`. |
| **S16** — S. Chaurasia, *Is the Hilbert space of a causal diamond finite?*, `shankch/null-cone-gravity-finiteness` @ `162cd57abb7e53d94b74db96c8f9699277074760` (`manuscript/sec4_edge.tex`) | Gravitational area-density dichotomy, CDF orthonormal construction, and stronger finite-focusing-cutoff infinite-rank theorem. |
| **S05** — M. Basala, `MBasala/lean_proof_an_algebraic_quantization_of_gravity_from_the_null_cone` @ `8a53ac06c587b2d8dfe75b91751a93554640bbc5` (`FIDELITY.md` F14–F15, `QuantGrav/Diamond/ConfigurationOnly.lean`) | Absent area-density conjugate, Weyl-pair obstruction, coordinate dependence, and finite-cap symplectic defect. |
| **S17** — J. Candler, *Finite Closure in Null-Cone Quantization of Gravity*, `nousentllc/chandrasekaran-section-5-2-review` @ `d6027fde66c60fcdf4cabf3518311fa5563d220a` (`reviews/v1.5-final/Finite_closure_v1.5_final.tex#L226`) | Quarter-gap refinement including the real-part version for complex amplitudes. |
| **P13** — D. S. Ageev, `arXiv:2612.15375v1` (Eq. (366)) | General shift-symmetry infinite-rank theorem (rational weights also formalized in Audit 32). |
| **Kusaka** — `doi:10.5281/zenodo.25419779` (§9.1–§9.3, Eqs. (38)–(40), Table 8; §11.1, Eqs. (51)–(52)) | Open-vs-closed sewing obstruction and discrete-vs-infinite focusing comparison. |
| **V. Chandrasekaran**, `arXiv:2611.34924v5` (Eqs. (2.14a)–(2.14c), (4.57)–(4.59), (5.34d), (5.36a–b), (5.37)–(5.38), (5.46a–c), (5.48), (5.50), (5.53a), (C.14), (D.22)–(D.25), footnote 24, §7.2) | Target paper for Campaign 001 (`C06`, `C07`); source of the JT CDF device (Eqs. (2.14a)–(2.14c)) and resolvent family (Eq. (C.14)). |

**AI-assistance disclosure:** Definitions, Lean `4.36.0` proofs, witness manifests, and documentation in this suite were authored with AI engineering assistance under the repository MIT license and verified by the pinned Lean `4.36.0` kernel, `leanchecker`, and the repository Lean policy gate (`scripts/check_lean_policy.py`). Independent specialist physics review is pending.

---

## 4. Kernel inventory and replay

| Module | Authored public theorems | Registered Layer 1 witnesses |
|---|---:|---:|
| `ClockProbes` | 11 | 11 |
| `FocusingThreshold` | 4 | 4 |
| **Total** | **15** | **15** |

From this directory:

```sh
lake build --no-cache
awk '/^import / || /^#print axioms /' VerifyAxioms.lean | lake env lean --stdin
```

From the repository root:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 scripts/check_lean_policy.py
```
