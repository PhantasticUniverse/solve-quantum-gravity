# Audit 22 — Junction J03: spectral escape versus survival of regulated bounded-clock projections, and a cross-lineage composition of Audit 16, Mogni (P05), Audits 17, 19 and 21 (C06 / T01)

**Target:** claim `C06`, task `T01`, junction `J03` (`campaigns/001-chandrasekaran-2611.34924/junctions/J03.json`, "composable_gap").

**Primary sources read before any code was written.** No code was imported from another suite. Every reused formula was re-derived or re-implemented, and every borrowed number is reproduced by a witness.
- **P05**: C. J. Mogni, *Comment on "An algebraic quantization of gravity from the null cone"*, arXiv:2611.40520v1. We read the text extracted from the arXiv v1 PDF. Used: Secs. 3–4, Thm 3.1, Eqs. (7)–(10), Cor. 3.2, Cor. 4.1, Eq. (13) (displayed in Sec. 4, p. 8, and derived in App. A.1), Eq. (14), Assumption 1 (15) and Thm 4.2. From App. A.1 (pp. 14–15) we used Eqs. (16)–(24); there (13) is (19) at α = β = 1 with the rotation angle (21). From App. A.3 we used Prop. A.1 and the proof of Thm 4.2.
- **Audit 16**: `PROOF.md` §I.1–I.2 and `exact_bracket.py`.
  - θ′ = −e^{z¹}ż², the coframe, and the kernel −(4κvv′)⁻¹ sgn(v − v′)[E_c ⊗ E_c].
  - Admissible (frame-mean-zero) smearings and Π = +Ω⁻¹.
  - The demo loop coefficients and the L2-vacuum sampler (seed 16, 1500 samples, κ = s/(20π)), which give ⟨cos Δθ⟩ = 0.12 on [0.45, 0.70].
- **Audit 17**:
  - `CutoffDiagnostics.lean`: `escaping_basis_energy_separates_pointwise_uniform`, `bounded_cutoff_sequence_has_bounded_unit_limit` and `cutoff_uniform_above_of_no_bounded_unit`.
  - `HardyReduction.lean`: `projection_zero_of_singleton_domain` and `common_domain_eq_zero_of_mehler_hardy`.
  - The Wallis identities: `wallis_weight_factorial`, `wallis_cauchy_square_one` and `wallis_unit_sum_exact`.
- **Audit 19**:
  - `fullspace.py::damped_shear`, with v_k = 1/(2s_b k) and Z = ∏(1 + 2tk²v_k)^{−1/2}.
  - `test_fullspace.py::test_fixed_resolution_and_uv_tail_orders_separate`.
  - The `PROOF.md` paragraph on v2 footnote 18 (N → ∞ at fixed threshold) versus §5.2 Eq. (5.21) (L_clock → ∞ at fixed resolution).
- **Audit 21**:
  - `test_reflection.py::test_summable_new_channel_can_coexist_with_running_low_transition`, with increments θ_k = λ log(k/(k−1)), λ = π/(4 log 2) and cumulative angle λ log N.
  - `shells.py::shell_weight`, whose zero-lag branch is Σ_{N<k≤2N} k⁻².

**Equation numbering.** Mogni's equation numbers are his own. His "[1]" equations use the **v1** numbering of Chandrasekaran's arXiv:2611.34924; for example, his "Eq. (4.21c) of [1]" is v1's field-space metric, which is (4.15c) in v2.
- **v1 numbers.** Except for the v2 numbers listed last, every Chandrasekaran equation number in this file is a v1 number. These are Audit 16's (A.36), (4.21) and (3.42c), and the quantum clock (4.26)–(4.27) named in the I.3 scope note and in Scope item 4.
- **Checked against the text extracted from the v1 and v2 PDFs:**
  - (A.36) and (3.42c) keep their numbers in v2.
  - v1 (4.21) is v2 (4.15).
  - v1's clock (4.26)–(4.27) is v2's (5.4)–(5.5), in §5.1.
  - v2 reuses (4.26) in §4.5 for the boost-filtered Gram partition Σ_J ⟨m\|a† 1_J(Â) a\|n⟩ = δ_mn, and (4.27) for the GNS inner product. Neither is the clock.
- **v2 numbers.** Audits 19 and 21 and this audit's `paper_version` use v2: footnote 18, (5.21) and (F.12).

**Layer 1:** 18 flat pytest witnesses in six files. Five are symbolic (SymPy- or rational-exact at the core, some with numerical cross-checks) and 13 are numerical. They are deterministic (fixed seeds) and take about 7 s on the pinned environment (numpy 2.5.2, sympy 1.13.2, mpmath 1.3.0).

**Fault injection.** 76 single-edit mutants of the four modules were run in throwaway copies; the runner and logs live in gitignored `scratch/`.
- The mutants cover signs, bounds, normalisations, hypotheses and model data.
- Our 65 were designed from the module code with the tests already written. The other 11 come from an external clean-room review (Gemini 4 Neon, on PR #49 at `40374ba`).
- **Round 1 killed 60/65.** The five survivors were S17 (resolvent point), H12 (‖d‖ bound), H13 (block constant), B02 (oscillator ladder) and B06 (compression norm).
- They were killed by **adding independent exact checks**, never by loosening a threshold:
  - the exact generalised resolvent;
  - Mogni's per-term bounds summing exactly to his total;
  - per-cell asymptotic sharpness of the block bound;
  - the ladder against a truncated-oscillator diagonalisation;
  - the compression against ‖A^{1/2}P‖².
- **Round 2 killed 65/65.**
- **Round 3 (external review).** The reviewer reported 11 further non-equivalent survivors, under their IDs M01–M07, M09, M10, M12 and M15 (the gaps in the numbering—M08, M11, M13, M14 and M16—were non-equivalent mutants already killed on `40374ba`). We re-ran all 11 on an untouched copy of `40374ba` and **all 11 survived**. Each was a parameter or branch that no witness exercised:
  - M01: s_b ≠ 1 in the (F.12) weight;
  - M02: the old-shell half at λ = ½, where ψ is uniform;
  - M03: the embedding's orthogonal complement;
  - M04 and M05: t ≠ 1 in the Laplace weight, and s_b ≠ 1 in Audit 19's Z;
  - M06 and M07: τ² and cross terms hidden at τ* ≈ 0.003;
  - M09 and M10: the prompt form, which was checked only from below;
  - M12 and M15: the remainder and dark-term weights, which were tested only with inequalities.
- **Round 3 kills used exact checks only:**
  - the λ = ¼ closed form;
  - S_N(0)/s_b² as in Audit 21's `shell_weight`;
  - the varying-space generalised resolvent, zero on H_N^⊥;
  - Z(½)²/Z(1) = F_N in floating point, and Z_N at s_b = 3;
  - the block constant re-derived symbolically at τ = 0.5 and 2;
  - the prompt form against an independent quadrature, plus its near-saturation (≤ b/a) on a z¹ ≡ 0 curve;
  - exact attainment of (i) through the remainder, and of the dark term in (ii).
- **Final tree: 76/76 killed. Each of the 18 witnesses is failed by at least one mutant** (1–15 per witness).

> **Read this first: what is whose.**
> - **Mogni (P05) proved:**
>   - Thm 3.1: the linearised focusing form has domain {0}.
>   - Cor. 3.2: the regulated P_{ℓ,R} is eventually zero under a uniform scalar floor; this includes the corner-weighted clock (3).
>   - Cor. 4.1: the local cancellation test.
>   - Eq. (14): the background-independent commutator bound on accepted states.
>   - Thm 4.2 and Prop. A.1: the conditional nonlinear no-go and the necessary cancellation.
>   - Eq. (13), the closed-form z¹–z¹ bracket: displayed in Sec. 4 (p. 8) and derived in App. A.1.
>   - App. A.1: the four-term remainder kernel (23), ‖T‖_HS ≤ ε⁻²(τ + 4√(2τ) + 4)Ξ⁽²⁾ ≤ C_εΞ⁽²⁾, and the pair-sum estimate (24).
>   - He also discusses the limit-order example N/(L+N).
> - **Reconciled / cross-verified here (not new mathematics):** Mogni's (13) equals Audit 16's exact H² kernel; (23) follows by differentiation; the HS bound and its constant hold on large-holonomy loops; the exact Galerkin bracket converges to (13).
> - **New composed results (this audit):**
>   - Theorems I.1, II.1b, II.2 and II.3, and Theorem I.3 rows 7–8 (the Audit 19 filtered-vacuum fidelity Z(½)²/Z(1) and the Σa_k versus Σa_k² boundaries).
>   - Theorem I.3 rows 1–3 are classical facts applied to this clock: squeezed-vacuum number statistics, Kakutani's product criterion and Shale's condition. Rows 4–6 apply standard arguments: the second Borel–Cantelli lemma and Mogni's limit-order example.
>   - Theorem I.2 is **standard functional analysis**: the Portmanteau theorem for spectral measures under (generalised) strong resolvent convergence. What is ours there is the packaging into a survival test, the sharp countermodels, and the applications in this corpus.
> - **Classical versus quantum:** II.1b and II.2 are statements about classical configurations at fixed local area density. Mogni's quantum Assumption 1 (ordering, boundary and edge-mode terms at fixed ℏ) is **not** touched.

---

## Part I — Spectral escape versus survival of P_N = 1_[0,ℓ](T_N)

**Lemma 0 (infinite products; classical).** For F_k ∈ (0, 1], inf_N ∏_{k≤N} F_k > 0 if and only if Σ(1 − F_k) < ∞. It is used three times below: for Givens chains, for Fock squeezing and for filtered Gaussians.

### Theorem I.1 — Escape at every cutoff despite rank P_N ≥ 1 and λ_min(T_N) = 0

| | Model | Exact statement | Witness |
|---|---|---|---|
| (a) | Mode shift: T_N = I − \|e_N⟩⟨e_N\| on ℓ²(ℕ) | rank P_N = 1 and λ_min = 0 at every N. ‖P_Nφ‖ = \|φ_N\| → 0 for every φ, while T_N → I strongly, so the limit has no spectrum in [0, ℓ] for ℓ < 1. | `test_mode_shift_and_audit17_basis_escape_with_rank_one_zero_eigenvalue` |
| (a′) | Audit 17's `escapingBasisEnergy` as a clock: diag(N, …, N, 0, 0, …) | The forms *increase* with N and label N has energy 0, yet ‖P_Nφ‖² is the φ-tail beyond N. The generalised resolvent equals diag(1/(N+1), …, 1, …) **exactly**. Monotonicity alone does not prevent escape. | same |
| (b) | **Composed with Audit 21.** ψ_N = N^{−λ} Σ_{k≤N} √(k^{2λ} − (k−1)^{2λ}) e_k (unit norm by telescoping, symbolic at λ = ½, ¼), T_N = Λ(I − \|ψ_N⟩⟨ψ_N\|) | ψ_N is the product of Givens rotations in the planes (ψ_{k−1}, e_k) with cos t_k = ((k−1)/k)^λ. Its cumulative log-fidelity −log⟨e_1, ψ_N⟩ = λ log N is Audit 21's running, read as a fidelity. At every dyadic N = 2^m: rank P_N = 1 with eigenvalue 0, and ‖P_N e_j‖² = N^{−2λ}(j^{2λ} − (j−1)^{2λ}), which decays geometrically (×2^{−2λ} per dyadic step). The both-new (F.12)-weighted shell increment Σ_{N<k≤2N} \|⟨e_k, ψ_{2N}⟩\|²/k² is ≤ S_N(0) = Σ_{N<k≤2N} k⁻² (= S_N(0)/(2N) at λ = ½). Here S_N(0) is an exact rational equal to ψ′(N+1) − ψ′(2N+1), with S_N N ∈ [¼, 1] and Σ_m S_{2^m} < 1: **summable**. At λ = ¼ the increment equals its closed form (2N)^{−1/2} Σ_{N<k≤2N} (√k − √(k−1))/k² to 10⁻¹². The s_b-dependence S_N(0)/s_b² of Audit 21's `shell_weight` is reproduced exactly. The unweighted new-shell occupancy is the constant 1 − 2^{−2λ}: **not summable**. | `test_dyadic_running_chain_escapes_with_summable_f12_shells` |
| (c) | Givens dichotomy | ⟨e_1, ψ_N⟩ = ∏cos t_k tends to a positive limit iff Σ sin² t_k < ∞ (Lemma 0). Used as mixing angles into new modes, **Audit 21's literal increments t_k = λ log(k/(k−1)) are square-summable**: ψ_N is norm-Cauchy (‖ψ_{2M} − ψ_M‖ = λ/√(2M) to 1%) and ‖P_N e_1‖ → 0.51116 (rigorous lower bound 0.511). The *same* λ log N running, read as a log-fidelity, escapes as N^{−λ} exactly. | `test_givens_chain_survival_iff_square_summable_angles` |

**Lesson.** Audit 21 showed that summable both-new (F.12) shells do not imply convergence of a response. Theorem I.1(b) shows that they do not imply survival of the accepted sector either. A 1/k²-weighted shell functional cannot see weight migrating to the UV at a constant rate per dyadic shell.

### Theorem I.2 — Survival tightness under generalised strong resolvent convergence (standard; packaged and sharpened)

**Setting.** V_N : H_N → H are isometries and T_N ≥ 0 is self-adjoint on H_N. Assume (GSR): R_N := V_N(T_N + 1)⁻¹V_N* → R strongly.
- Then 0 ≤ R ≤ 1. On H₀ = closure(ran R), T := R⁻¹ − 1 ≥ 0 is self-adjoint. Write 1_F(T) for 1_F(T) ⊕ 0 on H₀ ⊕ H₀^⊥.
- On a common space (V_N = 1), an increasing sequence of closed forms q_N ≤ q_{N+1} satisfies (GSR); this is the monotone convergence theorem for forms. (GSR) is also equivalent to Mosco convergence of the closed forms.

**Claims.** For every φ ∈ H, every compact F ⊂ [0, ∞) and every bounded relatively open G ⊂ [0, ∞):

  (a) limsup_N ‖V_N 1_F(T_N) V_N* φ‖² ≤ ‖1_F(T)φ‖²,  (b) liminf_N ‖V_N 1_G(T_N) V_N* φ‖² ≥ ‖1_G(T)φ‖².

Hence, with P_N = V_N 1_[0,ℓ](T_N) V_N*:
- **(i) Overlap ⇒ survival.** If limsup‖P_Nφ‖ ≥ δ > 0 for one fixed φ, then ‖1_[0,ℓ](T)φ‖ ≥ δ. With a finite-rank reference projection Q, limsup Tr(QP_N) ≤ Tr(Q 1_[0,ℓ](T)).
- **(ii) Survival ⇒ full overlap just above ℓ.** If 1_[0,ℓ](T) ≠ 0, then every unit φ ∈ ran 1_[0,ℓ](T) has liminf_N ‖V_N 1_[0,ℓ′)(T_N) V_N* φ‖ = 1 for every ℓ′ > ℓ.
- **(iii) Weak-limit closure.** Weak limits of accepted vectors V_N x_N are accepted by T: ψ ∈ ran 1_[0,ℓ](T). A non-escaping limit (ψ ≠ 0) therefore reads ≤ ℓ after normalisation.
- **(iv) Dichotomy.** P_N^{(ℓ)} → 0 strongly for every ℓ if and only if H₀ = {0}, that is, the limiting form has domain {0}.

**Proof.**
1. **Functional calculus converges.** For polynomials p with p(0) = 0, V_N p((1+T_N)⁻¹) V_N* = p(R_N) → p(R), using V_N*V_N = 1. These are dense in C₀([0, ∞)) by Stone–Weierstrass, since r = (1 + x)⁻¹ separates the points of [0, ∞]. With ‖f(T_N)‖ ≤ ‖f‖_∞, this gives V_N f(T_N) V_N* → f(T) strongly for every f ∈ C₀.
2. **The measures converge vaguely.** μ_N(B) = ‖V_N 1_B(T_N) V_N*φ‖² is a sub-probability measure on [0, ∞). It converges vaguely to the spectral measure of the H₀-part of φ.
3. **(a) and (b).** Sandwich 1_F ≤ f ∈ C_c for (a), and 1_K ≤ f ≤ 1_G with inner regularity for (b).
4. **(iii).** Take f ∈ C_c with f = 1 on [0, ℓ]. Then V_N f(T_N) V_N* ψ_N = ψ_N, and pairing with fixed χ (strong × weak) gives ψ = f(T)ψ. Let f ↓ 1_[0,ℓ].
5. **(iv).** (⇐) follows from (a). (⇒) follows from (b) with G = [0, ℓ).

**Remark (lsc half only).** If only the Mosco liminf inequality q(x) ≤ liminf q_N(x_N) holds (for V_N x_N ⇀ x), a non-escaping weak limit ψ of accepted unit vectors still gives q(ψ/‖ψ‖) ≤ ℓ/‖ψ‖² < ∞. The limit clock then has a non-zero finite-reading sector, but at threshold ℓ/‖ψ‖² rather than ℓ. This is proved in the text only; it has no separate witness.

**Sharpness, every case exact.**

| Dropped hypothesis | Countermodel | Witness |
|---|---|---|
| Overlap; (GSR) holds | Mode shift; Audit 17's basis; **gap pollution**, i.e. Galerkin compressions of T = diag(0, 2, 0, 2, …) onto span(e₁…e_{2n−1}, (e_{2n} + e_{2n+1})/√2). The latter carry a spurious eigenvalue 1 in the gap at every n, and ‖V1_{[½,³⁄₂]}(T_n)V*φ‖² = (φ_{2n} + φ_{2n+1})²/2 → 0 = ‖1_F(T)φ‖². The open-window liminf equals ‖1_G(T)φ‖². A survival + escape hybrid diag(0.3, 2, 2, …) − 2\|e_N⟩⟨e_N\| keeps exactly φ₁². | `test_strong_resolvent_portmanteau_bounds_and_gap_pollution` |
| Lower semicontinuity / strong convergence | ψ_N = (e₁ + e_N)/√2 and T_N = L(I − \|ψ_N⟩⟨ψ_N\|) with ℓ = 1 < L/2 = 3. The overlap ‖P_N e₁‖² = ½ is uniform (no escape) and ψ_N ⇀ e₁/√2. But T_N converges only weakly, to T_w = L(I − ½\|e₁⟩⟨e₁\|), with σ(T_w) = {L/2, L} and ‖(T_N − T_w)e₁‖ = L/2 for every N. The normalised weak limit e₁ reads L/2 > ℓ; with L_N = N it reads N/2 → ∞ while the overlap stays ½. lsc fails: q_N(ψ_N) = 0 < q_w(e₁/√2) = L/4. Contrast: under norm convergence T + S/N, accepted vectors converge to an accepted vector. | `test_weak_limit_without_lower_semicontinuity_reads_above_threshold` |
| ℓ′ > ℓ in (ii) | T_N = (ℓ + 1/N)I: P_N = 0 at every N although 1_[0,ℓ](ℓI) = I. At ℓ′ = ℓ + 0.01, P_N = I once 1/N ≤ 0.01. For (iv) on varying spaces H_N = span(e₁…e_{2N}) ⊂ ℂ^dim, the generalised resolvent V_N(T_N + 1)⁻¹V_N* of Audit 17's basis is identically zero on H_N^⊥, and its action on φ is exact. | `test_endpoint_threshold_and_finite_rank_reference_projection` |

Audit 17's `bounded_cutoff_sequence_has_bounded_unit_limit` and `cutoff_uniform_above_of_no_bounded_unit` are the compactness version of the same dichotomy. Its `escaping_basis_energy_separates_pointwise_uniform` is countermodel (a′).

### Theorem I.3 — Kakutani-type phase boundary for multi-mode Gaussian clocks (composed with Audits 17 and 19)

Modes k = 1, 2, …; reference vacuum Ω₀; ω_k ≥ ω_* > 0.
- **(B) Squeezed-number clock.** T_N = Σ_{k≤N} ω_k S(r_k) n_k S(r_k)†, with per-mode kernel ξ_k = S(r_k)\|0⟩ and Δ_k := 1 − \|⟨0\|ξ_k⟩\|² = 1 − sech r_k.
- **(A) Multiplication clock.** X_N = Σ a_k g_k² (Audit 19's model has a_k = t k² v_k = tk/(2s_b)).

| # | Statement | Witness |
|---|---|---|
| 1 | One mode: Ω₀'s clock law is P(n = 2m) = sech r · b_m tanh^{2m} r, with Audit 17's Wallis weights b_m = (2m)!/(4^m m!²). This is checked against an independent truncated-Fock construction of S(r)\|0⟩ (signed amplitudes (−tanh r)^m). Normalisation is Σ b_m q^m = (1 − q)^{−1/2}, and Audit 17's antidiagonal identity Σ_j b_j b_{n−j} = 1 and Σ_{j≤n} b_j = (2n+1)b_n hold exactly (n < 30). | `test_squeezed_clock_wallis_law_and_exact_survival_amplitude` |
| 2 | For **ℓ < 2 min ω_k**, ‖P_NΩ₀‖² = ∏_{k≤N} sech r_k **exactly**. Odd levels lie in P_N once ℓ ≥ ω but carry zero Ω₀ amplitude. Above that threshold the exact dynamic programme over the Wallis laws agrees with brute-force enumeration. | same |
| 3 | **Phase boundary.** inf_N ‖P_NΩ₀‖ > 0 ⟺ Σ Δ_k < ∞ ⟺ Σ r_k² < ∞ (the Shale condition), with exp(−Σr²/2) ≤ ∏sech r_k ≤ exp(−Σ(r²/2 − r⁴/12)). The survival family r_k = 0.8/k gives a limit > e^{−0.32π²/6} ≈ 0.59. The escape family r_k = 0.8/√k decays as N^{−0.32} (observed slope 0.32 ± 1%). | `test_kakutani_phase_boundary_and_borel_cantelli_escape` |
| 4 | **Collective escape at every threshold** when ΣΔ_k = ∞. For φ = φ_{≤K} ⊗ Ω_{>K}, P_N^{(ℓ)} ≤ 1 ⊗ 1(Σ_{K<k≤N} ω_k ñ_k ≤ ℓ), so ‖P_N^{(ℓ)}φ‖² ≤ ‖φ‖² P(#excited modes in (K, N] ≤ ℓ/(2ω_*)) → 0 by the second Borel–Cantelli lemma. Density then gives P_N → 0 strongly. Checked for ℓ = 6 with ω = 1: at most 3 excitations, and the tail is < 10⁻⁹ by N = 256 for constant r = ½. | same |
| 5 | **Limit-order split** (Audit 19; Mogni's N/(L+N)). At fixed N = 64, ℓ = 2, 40, 400 gives 0.0036, 0.9985 and 1 (clock-scale order, §5.2 / (5.21)). At fixed ℓ = 40, N = 64, 512, 4096 gives 0.9985, 1.4·10⁻¹⁰ and < 10⁻¹⁰⁰ (resolution order, footnote 18). | same |
| 6 | **Migrating the squeezing to mode N.** Define the migrated clock T̃_N = Σ_{k<N} ω_k n_k + ω_N S(R_N) n_N S(R_N)†, with cosh R_N = ∏_{k≤N} cosh r_k. It is a *different* operator from T_N: all the squeezing of modes 1…N is moved onto mode N. Its kernel Ω_{<N} ⊗ S(R_N)\|0⟩_N reads 0, so it is accepted at every ℓ ≥ 0. Its vacuum overlap is sech R_N = ∏ sech r_k, the same as for T_N's kernel ⊗_k S(r_k)\|0⟩. It is weakly null iff R_N → ∞ iff ΣΔ = ∞. Such *artificial* finite-cutoff accepted states exist at every N in both phases. | same |
| 7 | **Audit 19 composition.** Z_N(1)·√((N+1)!) = 1 exactly at t = s_b = 1 (SymPy, N ≤ 12), and again at t = s_b = 3, since Z depends on t/s_b only (a_k = tk/(2s_b)). The float Laplace weight at t = ½ matches the exact product. The normalised low-focusing filter χ_N = e^{−X_N/2}Ω₀/‖·‖ is the squeezed vacuum with e^{2r_k} = 1 + 2a_k, and \|⟨Ω₀, χ_N⟩\|² = Z_N(½)²/Z_N(1) = ∏√(1+2a_k)/(1+a_k) = ∏sech r_k. This is checked symbolically and by direct mpmath quadrature of Gaussian wavefunctions. | `test_audit19_filtered_vacuum_and_classical_quantum_boundaries` |
| 8 | **Two different boundaries, for two different clocks with the same weights a_k.** *Clock (A), the multiplication clock X_N:* P(X_N ≤ x) has a positive limit for some x iff Σa_k < ∞ (Kolmogorov 0–1; E e^{−X_∞} = ∏(1+2a_k)^{−1/2}). *The filtered state χ_N is not a Clock (A) state.* It is the kernel ⊗_k S(r_k)\|0⟩ of the Clock (B) with e^{2r_k} = 1 + 2a_k (row 7), and its fidelity obeys e^{−Σa²/2} ≤ F_N ≤ e^{−Σ min(a²,1)/8}, so it survives iff Σa_k² < ∞. The upper bound comes from h(a) = log(1+a) − ½log(1+2a) ≥ min(a², 1)/8: h′ = a/((1+a)(1+2a)) ≥ 0, and g = h − a²/8 has 4(1+a)(1+2a)g′ = a(3 − 3a − 2a²), g(0) = 0, g(1) > 0.018 (symbolic + grid). **The window a_k = 1/k separates the two clocks.** Clock (A)'s low-reading mass evacuates (Z_N = √(2/((N+1)(N+2))) exactly, e²Z_N → 0, footnote 18). The Clock (B) kernel χ_N, with r_k = ½ log(1 + 2/k) ~ 1/k and so Σr_k² < ∞, keeps F_N > e^{−π²/12}. Audit 19's own weights give F_16 = 3.9·10⁻⁴ and F_64 < 10⁻²⁷. | same |

**Scope.** Clock (B) is a model, chosen so that its finite-N kernel is the normalised Laplace filter of Audit 19's Gaussian. It is not derived from Chandrasekaran's quantum clock, v1 (4.26)–(4.27) (v2 (5.4)–(5.5)).

---

## Part II — Audit 16 (exact H² transport) and Mogni App. A: reconciliation, then new composed bounds

### II.1 Reconciliation (cross-verified source lemmas)

| # | Result | Numbers | Witness |
|---|---|---|---|
| 1 | **Audit 16's kernel is Mogni's Eq. (13).** The frame dual to Audit 16's coframe is g-orthonormal, and it is parallel exactly when θ′ = −e^{z¹}ż² (Christoffels Γ¹₂₂ = −e^{2z¹}, Γ²₁₂ = 1). Σ_c E_c(v) ⊗ E_c(v′) has {z¹, z¹} factor cos(θ − θ′) = cos Φ with Φ(w, w′) = Θ(w) − Θ(w′), Θ = −θ, Θ′ = m = e^{z¹}∂z². It reproduces Audit 16's cross factors e^{−z¹′} sin(θ′ − θ). The coefficients agree: 1/(4κ) = 1/(2K) (K = 2κ) equals Mogni's γ^lat/ℏ = 1/(2KΔΩ) per unit cell, where γ^lat = 4πℓ_P²/(ϱ_S²ΔΩ). **Eq. (23)** is ∂_w∂_{w′}[cos Φ/(ww′)] − 1/(w²w′²), exactly. cos Φ − 1 = O((w − w′)²) (exactly second order) and its first derivatives are O(w − w′), so the δ′ and δ coefficients are the linearised ones. √(ww′)ρ splits into the four (a, d) terms, and ε²C_ε − (τ + 4√(2τ) + 4) = log(1/ε) at τ = log(1/ε). | symbolic | `test_audit16_kernel_is_mogni_eq13_and_eq23_symbolic` |
| 2 | **The exact Galerkin bracket converges to Eq. (13).** We re-derive Ω = dα with α = κ∫v²g(ż, dz) independently on Audit 16's sine basis and take Π = +Ω⁻¹. The test smearings are two z¹-smearings projected to be frame-mean-zero (admissible, so Mogni's k_∂ drops out). Eq. (13) is evaluated in its separable form −(1/2κ)∫(f/v)[cos Θ ∫_ε^v h cos Θ/v′ + sin Θ ∫_ε^v h sin Θ/v′], with no quadrature across the sgn jump. | Relative error at M = 32, 64, 96, 128 modes. Amplitude 0.5 (holonomy 1.26 rad): 5.2·10⁻⁴, 3.9·10⁻⁵, 8.0·10⁻⁶, 2.5·10⁻⁶. Amplitude 1 (8.93 rad): 2.4·10⁻², 1.3·10⁻³, 2.6·10⁻⁴, 8.3·10⁻⁵. **Observed** order ≈ 4.0 (from the last two points; not proved). Putting Θ → 0 in the kernel on the *same projected* smearings misses by ×1.89 (amplitude 1) and ×1.15 (0.5). The bracket scales as 1/κ. | `test_exact_galerkin_bracket_converges_to_eq13_on_admissible_z1_smearings` |
| 3 | **Mogni's HS bound holds on large-holonomy loops.** ‖T‖_HS from (23) literally equals the four-term sum. Each term is below its App. A bound, the per-term bounds add up exactly to ε⁻²(τ + 4√(2τ) + 4)Ξ⁽²⁾, and that is ≤ C_εΞ⁽²⁾ (C_ε(0.1) = 1718.9). The quadrature is converged (48 vs 96 panels, 10⁻¹⁰). A derivative-free integration-by-parts form of ⟨F_h, T G_h⟩, ∫∫(F_h√w)′(G_h√w′)′ sgn (cos Φ − 1)/(ww′), uses cos Φ only and matches to 10⁻⁷. | Audit 16 loops at amplitudes 0.5, 1, 1.5: holonomy 1.2557, 8.9316, 38.875 rad; max \|Φ\| up to 54.7 rad. At v = 1: ‖T‖_HS = 133.6, 1716, 20627 against the bound 7217, 132725, 1772040. The bound/value ratio is 44–86 over v ∈ {0.7, 1}, and the d ⊗ d term dominates. | `test_mogni_hs_bound_and_four_terms_on_large_holonomy_loops` |

### II.1b New: a cell-diagonal transport bound that is uniform in N

**Proposition.** Let I_k = [l_k, r_k] ⊂ [ε, v] be pairwise disjoint, with τ_k = log(r_k/l_k), τ* = max τ_k and Ξ_k = ¼∫_{I_k} w m². Then

  ‖T|_{I_k×I_k}‖_HS ≤ l_k⁻²(4 + 8τ_k + 2τ_k²) Ξ_k, so Σ_k ‖T|_{I_k×I_k}‖_HS ≤ ε⁻²(4 + 8τ* + 2τ*²) Ξ⁽²⁾(v).

For unit a_k, b_k supported in I_k (one Mogni pair per cell), Σ_k \|⟨a_k, T b_k⟩\| is bounded by the same quantity, **uniformly in the number of cells**.

*Proof.* Apply Mogni's four-term argument on each block, with the block's own data in place of the whole interval:
- \|Φ\| ≤ (∫_{I_k}\|m\|) ≤ 2√(τ_kΞ_k);
- ∫_{I_k} w⁻³ ≤ τ_k/l_k²;
- ∫_{I_k} m²/w ≤ 4Ξ_k/l_k².
Sum over the disjoint blocks, using Σ_k Ξ_k ≤ Ξ⁽²⁾ and l_k ≥ ε. ∎

**Scope.** This removes the √(N/2) factor from Mogni's **classical transport estimate (24)** for cell-disjoint pair families; at leading classical order the analogue of c₂ is 0. It does *not* bound the ordering, boundary and edge-mode terms that Assumption 1 also absorbs.

| Numbers on the 8.93-rad loop, cells in [0.2, 0.9] | Witness |
|---|---|
| Σ\|⟨a_k, Tb_k⟩\| for N/2 = 4, 16, 64, 128 pairs: 187.0, 559.3, 734.8, 744.5 (**saturates**). Mogni's majorant √(N/2)‖T‖_HS: 2342, 4684, 9369, 13250 (grows as √N). Block-HS sums: 1205 → 1629. Every pair is ≤ its block HS norm. The constant 4 + 8τ + 2τ² is re-derived symbolically from the three per-block inputs of the proof and matches `block_constant` exactly at τ = 0.5 and 2.0. **Per-cell sharpness:** at 128 cells, ‖T_kk‖_HS divided by the *lower-endpoint* form l_k⁻²(4 + 8τ_k + 2τ_k²)Ξ_k lies in [0.92, 0.98] (median 0.966). The bound is asymptotically attained through the d ⊗ d term, since cos Φ → 1 on shrinking cells. The ε-form is looser by about (l_k/ε)². | `test_pair_sum_is_uniform_in_n_block_bound_versus_eq24` |

### II.2 New: scale separation of the holonomy dephasing

**Theorem II.2.** Let z : [a, b] → H² (0 < a < b) be absolutely continuous with ∫ w g(ż, ż) < ∞, and let m = e^{z¹}ż² (so θ′ = −m). For pairwise disjoint I_k = [l_k, r_k] ⊂ [a, b], k = 1…M, of length ≤ δ:

  D_M := Σ_k (1 − cos Δθ(I_k)) ≤ ½ Σ_k Δθ(I_k)² ≤ ½ Σ_k (∫_{I_k} w m²) log(r_k/l_k) ≤ (δ/2a) ∫_a^b w m² = (2δ/a) Ξ⁽²⁾[a, b].

The steps use (θ′)² = e^{2z¹}(ż²)² = g(ż, ż) − (ż¹)² ≤ g(ż, ż), then 1 − cos x ≤ x²/2, then Cauchy–Schwarz on each cell, then log(r/l) ≤ (r − l)/l.

**Consequences.**
- **(a) The stated form.** D_M ≤ (δ/2a²)∫_a^b w² g(ż, ż), since w g − a m² = (w − a)m² + w(ż¹)² ≥ 0. On [ε, 1] with M equal cells this is ((1 − ε)/(2Mε²))∫v² g(ż, ż), which is weaker than the Ξ⁽²⁾ form.
- **(b) Uniformity.** The bound depends on the configuration only through Ξ⁽²⁾: sup{D_M : Ξ⁽²⁾[a, b] ≤ X} ≤ 2δX/a → 0.
- **(c) Exact rate.** For C¹ curves and M equal cells, M·D_M → ((b − a)/2)∫_a^b m². This is a Riemann sum of ½(m δ)²; the Cauchy–Schwarz step is asymptotically sharp. The O(1/M) rate is therefore attained whenever m ≢ 0.

**Macroscopic holonomy remains free.** \|Δθ(a, b)\| ≤ 2√(log(b/a)·Ξ⁽²⁾) (Cauchy–Schwarz) still allows several turns at bounded focusing. On the row-5 ensemble the ratio to this ceiling is 0.87–0.93.

| # | Result | Numbers | Witness |
|---|---|---|---|
| 4 | Symbolic chain, and the exact rate | 8.93-rad loop on [0.45, 0.70]: M·D_M = 20.5, 48.0, 50.64, 50.80, 50.815 for M = 4…1024, against the limit 50.815 (10⁻⁴). On [0.1, 1], 3·10⁻³ at M = 1024. The Cauchy–Schwarz bound matches D_M to 2·10⁻³. The stated (ε-) form (a) agrees with an independent 200-node Gauss–Legendre evaluation to 10⁻¹⁰. On a z¹ ≡ 0 curve it is within the factor b/a of the Ξ⁽²⁾ form, at 1.011 on [0.45, 0.46], so step (a) is nearly saturated on short intervals. | `test_scale_separation_inequality_symbolic_and_exact_rate` |
| 5 | Large holonomy, and an ensemble with ⟨cos⟩ ≈ 0 | The macroscopic rotation on [0.45, 0.70] is 8.937 rad (cos = −0.883) while D_1024 = 0.0496. A 64-member family (loop amplitudes 1–1.5) has unwrapped rotations 8.937–28.540 rad, increasing in the amplitude, with **⟨cos Δθ_macro⟩ = −0.070** and Ξ⁽²⁾ ≤ 605.4. The end members agree with the single-loop cumulative holonomy to 10⁻¹⁰, and every rotation is within 0.87–0.93 of the ceiling 2√(log(b/a)Ξ⁽²⁾). Every member obeys D_M ≤ 2δΞ_max/a; the ensemble mean is 1.07 (M = 1), 0.446 (512) and 0.0558 (4096), i.e. exactly ∝ 1/M. | `test_large_holonomy_loop_and_bounded_focusing_ensemble` |
| 6 | **Reconciliation with Audit 16's 0.12** | Audit 16's L2 vacuum, re-implemented, reproduces ⟨cos Δθ⟩ = 0.469, 0.355, 0.225, 0.124 (M = 8…64, s = 100; rms 5.273) and 0.948 → 0.884 at s = 1000. Each sample has finite focusing at fixed M, but there is **no focusing bound uniform in M**: mean Ξ⁽²⁾[0.45, 0.70] = 9.76, 38.7, 186, 889, i.e. ×4–5 per doubling (Mogni §3). D_M ≤ (2δ/a)Ξ⁽²⁾ holds sample by sample. The fine-cell defect at 256 cells rises with M (0.035, 0.140, 0.670, 2.84); at M = 64 it falls with the cell count (2.84 → 0.203 at 4096). | `test_audit16_vacuum_dephasing_reconciled_by_divergent_focusing` |

**Reading.**
- Audit 16's dephasing at fixed separation and Mogni's short-distance non-cancellation are compatible. They are two orders of limits:
  - non-dephasing on shrinking cells holds uniformly on every bounded-focusing set;
  - the macroscopic dephasing at fixed separation is driven by focusing that grows without a bound uniform in M.
- II.1b uses the same mechanism. Its first three kernel terms shrink with the cell log-length τ_k.

### II.3 New: quantitative escape of fixed-window states in the positive-rank regime

**Theorem II.3.** Let T_N ≥ 0, P_N = 1_[0,ℓ](T_N), and let X_k, Y_k be symmetric with

  (H1) Σ_k ‖X_kψ‖² + ‖Y_kψ‖² ≤ β q_N(ψ) (Mogni (7): β = 4),
  (H2) Σ_k [X_k, Y_k]/i = Λ_N A_N + R_N with Λ_N > 0, 0 ≤ A_N ≤ 1 and \|⟨ψ, R_Nψ⟩\| ≤ r_N‖ψ‖² on ran P_N.

(H2) is the *no Ω(Λ) cancellation on the projected states* hypothesis. No scalar floor T_N ≥ b·1 is assumed, and rank P_N ≥ 1 is allowed. Then:

  (i) P_N A_N P_N ≤ ε_N P_N, ε_N = (βℓ + r_N)/Λ_N;  (ii) ‖P_Nφ‖ ≤ √(min(ε_N, 1)) ‖A_N^{1/2}φ‖ + ‖(1 − A_N)φ‖ for every φ;
  (iii) if A_N ≥ W for a fixed projection W, then ‖P_N W‖ ≤ √ε_N;  (iv) if A_N = 1, R_N = 0 and Λ_N > βℓ, then P_N = 0.

*Proof.*
1. **(i)** For ψ ∈ ran P_N, Robertson's inequality and (H1) give Λ_N⟨ψ, Aψ⟩ − r_N‖ψ‖² ≤ \|⟨ψ, Cψ⟩\| ≤ Σ 2‖X_kψ‖‖Y_kψ‖ ≤ β q_N(ψ) ≤ βℓ‖ψ‖².
2. **(ii)** Write ‖P_Nφ‖² = ⟨P_Nφ, Aφ⟩ + ⟨P_Nφ, (1 − A)φ⟩. Bound the first term by ‖A^{1/2}P_Nφ‖‖A^{1/2}φ‖ ≤ √ε‖P_Nφ‖‖A^{1/2}φ‖, using (i), and divide by ‖P_Nφ‖.
3. **(iii)** From A ≥ W we get (1 − A)φ = 0 for φ ∈ ran W.
4. **(iv)** follows from (i). ∎

**What it generalises.**
- Mogni's (14) is the commutator-on-accepted-states step behind (i), for the corner-weighted clock.
- (iv) is the **mechanism** of Cor. 3.2 (c-number linearised brackets). Cor. 3.2 also covers corner averaging of the clock (3), which is not redone here.
- Prop. A.1 is why (H2) cannot be dropped.

**Composition with Mogni's rates.** Here N counts radial tests, so there are N/2 pairs. Suppose Λ_N ≥ c₁γN² (his (10)) and Assumption 1 holds on ran P_N with uniform constants, so that r_N ≤ γ(c₂√N + c₃)ℓ + B. Then ε_N = O(N^{−3/2}). If the classical transport remainder is the only remainder, II.1b gives c₂ = 0 and ε_N = O(N^{−2}). **Fixed-window states then escape at rate ‖P_N W‖² = O(N⁻²).** This is conditional on quantum control that is open.

| # | Result | Witness |
|---|---|---|
| 7 | 40 random finite instances with T = (1/β)Σ(X² + Y²) + S, so that (H1) holds, and arbitrary A, Λ and R = C − ΛA: (i) and (ii) hold, and the compression equals ‖A^{1/2}P‖². Both are **attained** in 2D (P = \|p⟩⟨p\|, A = \|b⟩⟨b\|, \|⟨p, b⟩\|² = ε, φ = b). (i) is also attained with ε carried entirely by the remainder: X = Y = 0, ℓ = 0 and T = 3(1 − \|p⟩⟨p\|) give R = −ΛA, r = Λ\|⟨p, b⟩\|² and ε = r/Λ = the compression, exactly. The dark term of (ii) is attained by P = \|d⟩⟨d\| and φ = d: ‖Pφ‖ = 1 = ‖(1 − A)φ‖. A = 1, R = 0 forces P = 0 below Λ/4 (bright sector frozen). **Remainder control is necessary:** X = Y = 0 and T = 0 give C = 0 = ΛA + R with r = Λ, so the window survives for every Λ. | `test_window_escape_bound_abstract_saturation_and_cor32` |
| 8 | **Explicit positive-rank regulated clock.** The space is C² (bright b, dark d) ⊗ oscillators, with X_k = B ⊗ x_k, Y_k = B ⊗ p_k, [x_k, p_k] = iλ_k, and Mogni's leading pair strengths λ_k = 2γ‖F′‖/(w_k h), so Λ_N grows ×(3.9–4.1) per doubling. The clock is B ⊗ ¼Σ(x² + p²) + g\|u⟩⟨u\| ⊗ 1. The levels (λ/2)(n + ½) are checked against a truncated oscillator. At g = 1 there is one tilted-dark accepted state per oscillator level (rank 1 + N/2, then 1 + N/2 + (N/2)(N/2 + 1)/2 with two quanta retained). The bright window obeys ‖P_N(b ⊗ 0)‖² ≤ 4ℓ/Λ_N, and the **dark window survives** (overlap → 1 − 10⁻⁸), so the dark term in (ii) is needed. **The rate is attained.** Tilt sin²α = ℓ₀/E₀ with the nominal window ℓ₀ = 1, where E₀ = Λ_N/4 is the oscillator ground level. The threshold is ℓ = μ₋(E₀), the lower eigenvalue of the ground-level block. So ℓ < ℓ₀, with ℓ₀ − ℓ = ℓ₀(E₀ − ℓ₀)/g + O(g⁻²); the closed form and this rate are checked. For g = 10², 10⁴, 10⁸ the ratio overlap/ε_N(ℓ) rises to ≥ 0.9998 at rank 1. The exponents use Mogni's literal Assumption-1 remainder r_N = c₂√N with c₂ = C_ε/√2 and N = 2 × (number of pairs), i.e. C_ε√(pairs). With it the slope is −1.50 ± 0.05; with the block constant it is −2.00 ± 0.01. | `test_positive_rank_bright_flag_model_rate_sharpness_and_dark_survival` |

**Classical link (heuristic, not a theorem).** In the transport picture, A_N plays the role of the cell-averaged dephasing factor cos Φ. By II.2 it is 1 − O(τ_cell Ξ⁽²⁾) on bounded-focusing classical configurations. A large dark sector therefore needs focusing that is unbounded at the cell scale. Making this quantum is Mogni's open problem.

---

## Scope, open questions and what is not claimed

1. **Classical only.** II.1, II.1b and II.2 are classical, at fixed local area density (Mogni App. A.1; Audit 16 Part I). The following are not treated:
   - area-density fluctuations;
   - the boundary kernel k_∂, which drops out on admissible smearings;
   - embedding terms;
   - operator ordering at fixed ℏ.

   Mogni's Assumption 1 and his conjecture for the coupled sector remain open.
2. **II.3 is conditional on (H1) and (H2).** Verifying (H2), the absence of order-Λ cancellation on projected states, for the coupled quantum clock *is* the open problem. The bright-flag model shows only that the bound is consistent and sharp.
3. **Theorem I.2 is standard.** The functional analysis below is cited by author, year and title. **Theorem numbers and pages were not re-checked against the originals.**
   - Reed–Simon, *Methods of Modern Mathematical Physics I* (spectral projections under strong resolvent convergence).
   - B. Simon (1978), *A canonical decomposition for quadratic forms with applications to monotone convergence theorems*, J. Funct. Anal. (monotone forms).
   - U. Mosco (1994), *Composite media and asymptotic Dirichlet forms*, J. Funct. Anal. (Mosco convergence ⇔ strong resolvent convergence).
   - K. Kuwae and T. Shioya (2003), *Convergence of spectral structures*, Comm. Anal. Geom. (varying Hilbert spaces).
   - M. Levitin and E. Shargorodsky (2004), *Spectral pollution and second-order relative spectra for self-adjoint operators*, IMA J. Numer. Anal.
   - S. Kakutani (1948), *On equivalence of infinite product measures*, Ann. of Math.
   - D. Shale (1962), *Linear symmetries of free boson fields*, Trans. AMS.
4. **Models, not the gravitational clock.** The Fock clocks of I.3, the dyadic chain of I.1(b) and the bright-flag clock of II.3 are models chosen to compose the lineages named. None is derived from Chandrasekaran's quantum clock, v1 (4.26)–(4.27) (v2 (5.4)–(5.5); v2's own (4.26) is the §4.5 Gram partition).
5. **J03 sources not composed here.** P04's (Silva) Fewster vertex-averaging QEI and siphons S04, S10 and S15 are listed in J03 but are not used.
6. **Numerical claims are bounded by their windows.** Galerkin convergence is observed up to M = 128, with an observed (not proved) M⁻⁴ rate. Pair sums are computed up to 128 pairs, the vacuum ensembles at M ≤ 64, and the oscillator levels with at most two quanta.
7. **No independent specialist review yet.** This is Layer 1 (Route A, Team Opus). An external cross-model clean-room falsification audit (Gemini 4 Neon, on PR #49 at `40374ba`) reported that I.1, I.2, I.3, II.1b, II.2, II.3 and the Audit 16 × Mogni App. A reconciliation withstood its checks. Its test and citation findings are addressed in this revision. It is not a specialist review.

## Fault-injection summary (76 mutants; logs in gitignored `scratch/`)

| Module | Mutants | Examples |
|---|---|---|
| `spectral_escape.py` | 20 | closed → open window at 0; telescoping exponent; Givens plane off-by-one; Audit 21 angles made non-square-summable; (F.12) range/weight/s_b power; weighted shell on the old half; pollution gap; non-isometric embedding; embedding complement; endpoint side; resolvent point |
| `fock_clock.py` | 15 | Wallis 4^m → 2^m; law prefactor/power; squeeze generator; even-level cost; Borel–Cantelli count; Audit 19 v_k and its s_b power; filter fidelity; Laplace weight ignoring t; Chernoff sign |
| `h2_transport.py` | 31 | chain-rule sign; coframe e^{z¹} → e^{2z¹}; metric; loop data; cumulative integral; Ξ⁽²⁾ normalisation; each sign/argument of Eq. (23); Mogni's bound, C_ε and ‖d‖; block constant (three variants); packet norm; sgn orientation; IBP kernel; cross-term factor 2; dz² block metric; Poisson sign; cos addition; κ; covariance; polarisation swap; endpoint of both bounds; the a and w powers of the prompt form; defect definition; cell log-length |
| `bright_window.py` | 10 | bright flag; oscillator ladder; closed window; dropped or doubled remainder; √ε → ε; doubled dark term; compression max → min; Eq. (8) weight; β factor |

Round 1: 60/65 killed. Round 2, after the five independent checks listed above: 65/65 killed. Round 3 added the reviewer's 11 survivors, confirmed to survive on `40374ba`. After the exact checks listed above: **76/76 killed**, and every witness is failed by at least one mutant.
