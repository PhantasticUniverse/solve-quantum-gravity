# Audit 10: pure extensions of an incoming type I subfactor (C03 / T06, footnote 20)

**Target.** Claim `C03`, task `T06`, in V. Chandrasekaran, *An algebraic quantization of gravity from the null cone*, arXiv:2611.34924v1:
- **Sec. 4.2 (pp. 26–29).** Eq. (4.11) gives M_A = B(K_A), so the Gaussian vector state is pure on the incoming subalgebra. On p. 29 the paper chooses "a pure state ω on A with ω(c) = ⟨Ω_A|c|Ω_A⟩ for every c in that subalgebra". It then forms the GNS inner product (4.16) and asserts irreducibility (4.17).
- **Footnote 20 (p. 38).** It defers "whether different choices of ω in Section 4.2 yield unitarily equivalent representations for the same range of clock readings".

**Layer 1 gate.** The witness is `PureExtensionAudit.lean`, written in dependency-free Lean 4.36.0 using core `Init` only. It contains:
- 72 authored public theorems;
- no `sorry`, `axiom`, `native_decide` or `partial`;
- only the standard axioms `propext`, `Classical.choice` and `Quot.sound`.

It passes the repository's pre-build CST allowlist, the isolated kernel and extension audit, and the `leanchecker` replay (`scripts/check_lean_policy.py`).

All arithmetic is exact over ℤ. Complex matrices are stored as pairs of integer matrices (real part, imaginary part). Positivity is tested on every Gaussian-integer vector. That is equivalent to positivity on ℂⁿ, by density of ℚ(i) and scaling; the equivalence itself is not formalized.

## (a) What is proved (finite-dimensional and abstract algebra)

| Part | Theorem | Statement |
|---|---|---|
| II | `density_zero_diag_forces_zero_row` | For a Hermitian positive semidefinite R + iS, a zero diagonal entry R_pp forces R_pq = S_pq = 0 for every q. The proof uses the test vectors t·e_p + e_q and e_q + i·t·e_p for all t ∈ ℤ. |
| III | `pure_incoming_restriction_forces_block_support` | **Decoupling.** Let ρ ≥ 0 on ℂⁿ ⊗ ℂᵐ, and suppose its restriction to M_n ⊗ 1 is N⟨e_x0, · e_x0⟩. Then ρ vanishes outside the x0-block, i.e. ρ = e_x0 e_x0* ⊗ σ. |
| III | `pure_incoming_restriction_factorizes` | Tr(ρ(a ⊗ b)) = a_(x0,x0) · Tr(σ b) for all complex a, b (real and imaginary parts). |
| III | `incoming_vector_state_extensions_iff_relative_commutant_states` | **Exact parametrization.** Positive extensions of the incoming vector state correspond one-to-one with positive functionals σ of trace N on the relative commutant 1 ⊗ M_m. |
| III | `restriction_fixes_imaginary_part` | The real-part restriction hypothesis, stated for all complex a, also fixes the imaginary part. |
| IV | `central_proj_full_weight_acts_as_identity`, `central_proj_zero_weight_acts_as_zero` | For any representation with an algebraically cyclic vector, i.e. the GNS pre-Hilbert space: ω(z) = ω(1) gives π(z) = id, and ω(z) = 0 gives π(z) = 0. Here z is a central self-adjoint idempotent. |
| IV | `central_support_separation_kills_intertwiners`, `central_support_separation_no_injective_intertwiner` | If ω₁(z) = ω₁(1) and ω₂(z) = 0, every map intertwining π₁ and π₂ at z is zero. So there is no injective intertwiner, and in particular no unitary equivalence. |
| IV | `central_support_separation_kills_compressed_intertwiners`, `compressed_space_nonzero` | For any P, for example an incoming clock projection onto the allowed readings, every map intertwining the compressed element PzP vanishes on Ran π₁(P). That range is nonzero whenever P is idempotent and ω₁(P) ≠ 0. |
| V | `twoBlock_relative_commutant_is_center` | In A = M₂ ⊕ M₂ = M₂ ⊗ (ℂ ⊕ ℂ), the relative commutant of the diagonal incoming algebra M₂ ⊗ 1 is the non-simple center ℂ ⊕ ℂ. |
| V | `twoBlock_extensions_agree_on_incoming`, `twoBlock_extensions_agree_on_incoming_clock` | ω₁ = ω₀ ⊗ ev₁ and ω₂ = ω₀ ⊗ ev₂ agree on every incoming element. That includes a clock C ⊗ 1 with readings c₀, c₁ and its spectral projection P ⊗ 1, which has weight 1 in both. |
| V | `twoBlock_rep1_commutant_scalar`, `twoBlock_rep2_commutant_scalar` | Both GNS representations have scalar commutant on integer matrices, so they are irreducible. |
| V | `twoBlock_pure_extensions_inequivalent` | **Explicit pair.** The two states agree on M₂ ⊗ 1. Every intertwiner of their GNS representations is zero, and no injective intertwiner exists. After compressing to the incoming clock projection, which is nonzero in both, every compressed intertwiner also vanishes. |
| VI | `abelian_commutant_extensions_are_point_mixtures` | For an abelian relative commutant ℂᵐ, every extension is Σ_α λ_α (ω₀ ⊗ ev_α) with λ_α ≥ 0 and Σ λ_α = N. |
| VI | `full_matrix_center_is_scalar`, `full_matrix_central_idempotent_trivial` | For a simple relative commutant, M_n ⊗ M_m = M_{nm} has scalar center, and its only central idempotents are 0 and 1. The Part IV mechanism is then unavailable. |
| VI | `simple_commutant_basis_extensions_distinct_but_conjugate` | For a simple relative commutant, ω₀ ⊗ e_α and ω₀ ⊗ e_β (α ≠ β) are distinct extensions of the same incoming state. They are related by Ad(1 ⊗ U_swap), with U_swap an orthogonal permutation matrix. |
| VII | `diagonal_point_state_forces_rank_one_support`, `diagonal_point_state_extends_uniquely` | A pure state of the diagonal MASA of M_L, i.e. a point evaluation, extends uniquely to M_L. |

### What the finite model establishes

**Extensions are classified.** For an incoming type I factor A_in = M_n ⊗ 1 with a pure vector state, the freedom in choosing an extension is exactly the state space of the relative commutant 1 ⊗ B.

**Purity alone does not fix the representation.** When B has a nontrivial central projection z, the following all hold:
- the two pure extensions agree on every incoming observable, including the incoming clock and its spectral projections;
- their GNS representations are disjoint;
- the compression to the same clock range preserves the disjointness.

This is the mechanism behind footnote 20. The question reduces to whether A has central (superselection) projections, or more generally inequivalent pure states, in the relative commutant of the incoming algebra.

**Simple commutant.** When B is simple (finite-dimensional), central separation is impossible, and the basis-vector extensions are unitarily conjugate. A full classification of unitary equivalence for an arbitrary finite-dimensional B = ⊕_r M_{k_r} is standard but not formalized here: two pure extensions are equivalent if and only if they lie in the same summand.

**MASA case.** For an abelian MASA instead of a factor, the extension is unique. This is the finite-dimensional shadow of the setting of Kadison–Singer and Marcus–Spielman–Srivastava (arXiv:1306.3969). It contains none of that theorem's infinite-dimensional content.

## (b) What remains open (not shown here)

1. **The paper's algebra.** Nothing here identifies the paper's A, its incoming C*-subalgebra, the relative commutant of that subalgebra in A, or the fixed clock range. Whether A has nontrivial central projections or inequivalent pure states commuting with the incoming algebra is the physical question. It is not addressed.
2. **The continuum.** The finite-dimensional results do not transfer automatically:
   - In infinite dimensions, a simple relative commutant can still carry unitarily inequivalent pure states. Separable non-type-I C*-algebras have many inequivalent irreducible representations (Glimm).
   - Weak closure and completion steps, the GNS completion and norm continuity of intertwiners are not formalized.
   - Part IV works on the algebraic (pre-Hilbert) cyclic space. Its extension to the completed space uses boundedness, which is not formalized.
3. **The equivalences "irreducible GNS ⇔ pure state" and "intertwiner ⇒ unitary equivalence".** These are standard GNS facts, used only in prose.
4. **The model's field.** The two-block model (Part V) uses real integer 2×2 matrices; Part III is fully complex.

## Prior work and lineage

S12 (`the-omega-institute/trureturing`, commit `53e59ac7`, `PureGNSExtensionSectors.lean`, Lean 4 + Mathlib) gives infinite-tensor-product pure product states. They are disjoint or equivalent according to a Kakutani-type tail criterion, and they agree on an **abelian** even-site diagonal incoming algebra. It was inspected as text only and not replayed.

This audit differs from S12 in four ways:
- the incoming algebra is a non-abelian type I factor, as in Eq. (4.11);
- the extension freedom is proved to be exactly the relative commutant's state space;
- the clock-compressed statement is included;
- the whole development is dependency-free and runs in this repository's CI.

## Reproduce

```bash
cd audits/10-sec42-pure-extension-inequivalence-lean
lake build   # Lean 4.36.0, -DwarningAsError=true; or ./scripts/run_all_audits.sh from the repo root
```

**Provenance.** [Team Opus] is an operator-directed AI agent team (Claude Opus 5.5 via Claude Code). Reservation: Issue #15. This is not independent specialist peer review.

**Mutation check.** Run on a scratch copy:
- replacing the central projection by the unit breaks `twoBlock_extensions_differ_on_center`;
- removing the vanishing marginal breaks the block-support theorem;
- making the MASA hypothesis vacuous breaks both MASA theorems.
