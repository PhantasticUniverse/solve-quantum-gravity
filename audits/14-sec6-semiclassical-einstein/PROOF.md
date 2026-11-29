# Audit 14: one-loop semiclassical Einstein equations, the Eq. (D.9) contact term and the Eq. (D.10) measure variation (C10)

**Target:** claim `C10`. V. Chandrasekaran, *An algebraic quantization of gravity from the null cone*, arXiv:2611.34924v1. Every anchor below was read from the v1 PDF:

| Anchor | Page | Content used here |
|---|---|---|
| Eqs. (4.2a)–(4.2e) | p. 25 | field-shift invariance S_I(F^s + Δ_s I) = S_I(F) |
| Eq. (4.28) and the footnote 15 marker; footnote 15 text | p. 31; p. 32 | ∂_j²(U₀†U_j) = (i/ℏ)∫Ô_{2,I} − (2/ℏ²)∫_{t>s}Ô_{1,I}Ô_{1,I}, with Ô_r = −∂_j^r Ĥ[j] |
| Eqs. (6.1a)–(6.5) | p. 52 | Weyl commutator O(ℏ²), (6.2) deformation by ℏf, stationarity (6.3), Einstein equation (6.4) |
| Eqs. (6.6)–(6.13) | p. 53 | Σ^{IJ}; second-variation formulas (6.9a,b); Wightman (6.10); convention (6.11); identity (6.12); E_ab[ḡ] + ⟨E⁽²⁾_ab[h,h]⟩_G = O(ℏ²) (6.13) |
| Eqs. (6.14)–(6.16) | p. 54 | separated-point derivatives; conservation ∇^a E⁽²⁾_ab = 0 on shell (6.15); retarded solution (6.16) |
| Eqs. (D.1)–(D.3) | pp. 68–69 | SK action and Hessian K_j; W = Δ_j(I_j + (iℏ/2)Tr_C log K_j − iℏ log μ_{0,j}) + O(ℏ²) (D.2); W = −iℏ log Z, Z[j,j] = 1 |
| Eqs. (D.4)–(D.8) | p. 69 | second variation, constrained measure (D.7), "the Jacobians in the measure and determinant cancel", η elimination (D.8) |
| Eqs. (D.9)–(D.12) | p. 70 | contact term (iℏ/2)Tr_C(K_j⁻¹δ′δK_j); ⟨Δφ^I⟩ (D.10); ⟨Q(O)⟩ (D.11); δΓ_C⁽¹⁾ = (i/2)Tr_C(K⁻¹δK) − iδ log μ₀ (D.12) |

## Credits (prior work this audit builds on)

- **Venkatesa Chandrasekaran**, the paper under audit. All equations tested here are his.
- **Jonathan Oppenheim** (P01, *Has AI come for quantum gravity?*). This published commentary flags that Sec. 6 obtains its semiclassical limit from an *unconstructed* reduced Hamiltonian H_c. This audit does not close that gap; see "Open" below.
- **sprajs** (S06, `sprajs/quantum-gravity`). Its `checks/determinant.py` compares a finite two-source Hessian with a contact-term separation. This audit was written independently and copies no S06 code; S06 declares no license.
- **12alexanderbell-graham** (S14, `semiclassical_c.lean`). It proves the finite-index algebraic contraction from the second-variation identity `hvar` taken as a hypothesis. Here the analogue of `hvar`, Eq. (6.12), is *derived* from exact solution families of the full nonlinear Einstein equations rather than assumed. S14's omissions (Bianchi conservation and O(ℏ²) remainders) are what witnesses 10–19 address in model settings.
- **rajaga** (S19, NCG-012). Its C10 discussion is prose only, with no companion script.
- **Team Astra** (GPT-6.2 Astra) ran a read-only cross-model §3.2 audit of commit `512af5b`. This revision applies its five required fixes and three citation and wording tightenings. The most substantive fix: E⁽²⁾ in rows 14–15 is now taken about the classical background q₀, as (6.11) prescribes, instead of about q̄.

**Layer 1:** 19 flat pytest witnesses in three files, backed by three library modules (SymPy 1.13.2, mpmath 1.3.0, NumPy 2.5.2):
- `saddle_models.py`: finite-dimensional saddle models;
- `sk_oscillator.py`: a real-time 0+1D Schwinger–Keldysh (SK) analogue;
- `einstein_expansion.py`: the exact second-order expansion of the full Einstein tensor.

Expected numbers appear only on the right-hand side of assertions.

## Conventions

The paper's own conventions are used throughout:
- Z = ∫dφ μ(φ) e^{iI(φ)/ℏ} and W = −iℏ log Z (D.3);
- ⟨Δφ^IΔφ^J⟩ = iℏ(K⁻¹)^{IJ} + O(ℏ²) in an interacting model (as used in (D.11));
- E[g₀ + εh] = εE⁽¹⁾[h] + ε²E⁽²⁾[h,h] + O(ε³) (6.11), with E⁽²⁾[h,k] the symmetric bilinear polarisation, taken about the classical background g₀.

In the finite-dimensional models the "path integral" is an oscillatory integral, evaluated non-perturbatively on the Cauchy-rotated contour x = e^{iπ/8}y. In the sector where the quartic term decays, the asymptotic expansion is the single-saddle series; witnesses 1–2 check the decay margin. Expectation values there are complex (in-out type). The real-time SK setting, with real expectation values, is the oscillator of witnesses 10–15.

## What is computed (Layer 1)

| # | Statement | Anchor | Witness |
|---|---|---|---|
| 1 | Quadrature tests the Schwinger–Dyson identity independently. With the flat (Liouville) measure, the shift identity ⟨I′⟩ = 0 holds non-perturbatively (< 10⁻²⁰). With a field-dependent μ it becomes ⟨I′⟩ = iℏ⟨(log μ)′⟩ (residual < 10⁻²⁴), and ⟨I′⟩ ≠ 0 at O(ℏ). Also ⟨e^{if}⟩ = e^{if(x_cl)}(1 + O(ℏ)), with the modulus of the ℏ coefficient equal to \|5/12 − i/8\|, and ⟨x⟩ − x_cl = O(ℏ). Stationarity I′(x_cl) = 0 at x_cl = 0 is an input to the saddle expansion, not an output; the witness shows that the quantum mean approaches it at O(ℏ). | (4.2c,d), (6.2), (6.3) | `test_field_shift_invariance_gives_schwinger_dyson_and_classical_stationarity` |
| 2 | (D.10)/(D.11), coded literally, equal the exact Isserlis-series ℏ¹ coefficients: −i/6 in 1D; 2i/147, −29i/147 and −11i/147 for the coupled 2D model with nonflat μ and nonlinear O. Contour quadrature agrees with the series at the next order: residuals scale as ℏ⁴ (1D) and ℏ³ (2D). The exact two-loop 1D coefficient is −107/360. | (D.10), (D.11) | `test_d10_d11_one_loop_mean_and_observable_three_routes` |
| 3 | At the exact mean, the one-loop effective equation (D.12), ∂_K I + (iℏ/2)Tr(K⁻¹∂_K K) − iℏ∂_K log μ, is O(ℏ²) with exact coefficient −149/540; quadrature matches it with an ℏ⁴-scaling residual. Dropping the trace (the ⟨E⁽²⁾⟩_G analogue) leaves an O(ℏ) residual (−i/2). Dropping the measure term leaves one of i/3. | (D.12) → (6.13) | `test_d12_effective_action_stationarity_has_O_hbar2_remainder` |
| 4 | Take a 3-mode Gaussian whose K(j) has j-quadratic pieces at fixed fields. Exact ∂_a∂_bW from log det K(j) equals the Wick decomposition ⟨O_ab⟩ + (i/ℏ)⟨O_aO_b⟩_c, which equals the two (D.9) traces. Omitting the contact trace leaves the exact discrepancy 26iℏ/17, 2iℏ/17 or 48iℏ/17. With K affine in the sources the contact trace vanishes. A nonzero contact contribution needs the contracted trace Tr(K⁻¹∂_a∂_bK) ≠ 0, not just ∂_a∂_bK ≠ 0: K(j) = diag(1 + j², 1 − j²) has K″ ≠ 0 but Tr(K⁻¹K″) = 0 at j = 0, and W″ equals the bubble. | (D.9) | `test_d9_contact_term_multimode_exact_and_omission_discrepancy` |
| 5 | For K_j = I″(φ_j) with a linear source, (D.9) gives W″(0) = −1 + 2iℏ/45 + O(ℏ²): contact trace +iℏ/2, bubble −iℏ/2 and measure term +2iℏ/45, so here contact and bubble cancel. The Wick series and quadrature (residual O(ℏ²)) independently recover the total, not the split. Omitting the contact trace leaves an O(ℏ) error of modulus ℏ/2. | (D.9) | `test_d9_contact_term_for_field_dependent_kinetic_operator_vs_quadrature` |
| 6 | (4.28) on a 10-level oscillator with Ĥ[j] = Ĥ₀ − jÔ₁ − j²Ô₂/2: finite differences of U₀†U_j (64 digits) agree with the right side to < 10⁻²⁰. Without Ô₂ the mismatch equals the contact-term norm. | (4.28) | `test_eq_428_second_source_derivative_requires_contact_insertion` |
| 7 | (D.8): eliminating η gives the Schur-complement Hessian and the factor (det K_ηη)^{-1/2}. The full (φ, η) series equals the reduced series with density a(φ)^{-1/2} through ℏ². Omitting that factor leaves density 1, which changes the log density by the field-dependent amount ½ log a(φ); then naive − full = 9i/32 at ℏ¹. Under a chart change with J(ψ*) = 61/54, μ(det K)^{-1/2} is invariant at the stationary point, as stationarity guarantees for any smooth invertible chart; off shell, this nonlinear chart breaks the invariance. With the Jacobian kept in μ, ⟨O⟩ agrees between charts through ℏ²; without it, ⟨O⟩ differs at ℏ¹. | (D.7), (D.8) | `test_measure_jacobian_cancellation_d7_d8_and_reparametrisation` |
| 8 | (D.7) in finite dimensions, second-class case: on T*(ellipse), δ(χ)√\|det{χ,χ}\| d⁴z equals the Liouville measure dθdP exactly. Dropping √det leaves the density 2/(3 sin²θ + 1), which shifts ⟨θ⟩ by −6iℏ/5 at θ₀ = π/4. First-class case, L = xp_y − yp_x: {G, L} = ∂_θG for three gauges, so the Faddeev–Popov (FP) factor gives Liouville on each regular local gauge branch of each gauge (y = 0 meets every orbit of radius r > 0 twice, so the statement is per branch). Without it, ∂_r log μ is gauge dependent, so by (D.10) the O(ℏ) mean depends on the gauge. | (D.7), (D.10) | `test_constrained_measure_senjanovic_faddeev_popov_and_countermodels` |
| 9 | For a non-separable polynomial H_c, the Weyl/Moyal commutator equals the Poisson bracket + O(ℏ²), with no ℏ¹ term and an explicit ℏ² term −p/8. This is checked against truncated Fock matrices to < 10⁻¹⁰. Standard ordering has a nonzero O(ℏ) term. | (6.1a), remark after (D.3) | `test_moyal_bracket_eq_6_1a_has_no_O_hbar_term_and_standard_ordering_does` |
| 10 | Closed-time-path Z[j₊, j₋]: Z[j,j] = 1; −iℏ∂_{j₊}log Z = ∫⟨q⟩ over the source window; and ∂_{j₊}∂_{j₋}W = −(i/ℏ)∫∫⟨q(t′)q(t)⟩_c. | (D.3) | `test_sk_generating_functional_unitarity_and_source_derivatives` |
| 11 | Operator form of (4.2d) → (6.3): spectral d²⟨q⟩/dt² = −⟨V′(q)⟩ to < 10⁻¹⁰, and (⟨q⟩ − q_cl)/ℏ → q₁. | (6.1b), (6.3) | `test_ehrenfest_shift_identity_and_classical_trajectory_at_leading_order` |
| 12 | ℏq₁ = ½Σ^{IJ}∂_I∂_J q is computed from second variations, and q₁ equals the retarded solution −G_R⟨E⁽²⁾⟩_G/ℏ of E⁽¹⁾ (source per unit ℏ) to < 10⁻¹¹. The exact quantum mean satisfies ⟨q⟩ − q₀ − ℏq₁ = O(ℏ²): four-point log-log fits over ℏ = 1/20…1/160 give exponents 2.00, 2.09, 2.01, 1.98 at t = 0.75, 1.5, 2.25, 3 (asserted in (1.9, 2.1)). | (6.9a), (6.16) | `test_one_loop_mean_eq_6_9a_and_retarded_solution_eq_6_16` |
| 13 | The exact connected Wightman function equals δq(Σ + (iℏ/2)J)δq + O(ℏ²): four-point fit exponents 2.00, 2.04, 2.01 for three time pairs. Without the commutator term the error is O(ℏ) (exponents 1.00). | (6.10) | `test_connected_wightman_function_eq_6_10` |
| 14 | 0+1D analogue of (6.13), with E⁽²⁾ and G taken about the classical background q₀(t) as in (6.11): q̄″ + V′(q̄) + ½V‴(q₀)G = O(ℏ²). Four-point log-log fits over ℏ = 1/20…1/160 give exponents 2.013, 2.003, 1.984, 2.011 at t = 0.75, 1.5, 2.25, 3 (asserted in (1.9, 2.1)). Without ⟨E⁽²⁾⟩_G the residual is O(ℏ), with the predicted coefficient −V‴(q₀)G/(2ℏ) within 2ℏ. At ℏ = 1/160 and t = 1.5, 3, a 1.3× larger grid changes the residual by < 10⁻¹⁰. | (6.13) | `test_backreaction_eq_6_13_remainder_is_O_hbar2_and_quadratic_source_is_needed` |
| 15 | The O(ℏ²) remainder is predicted independently by the exact Moyal moment hierarchy (closed at third cumulants): exact − closure is O(ℏ³), with four-point log-log fit exponents 2.99, 2.96, 2.91, 3.09 at the four times (asserted > 2.8). Both residuals use the same ½V‴(q₀)G, so the difference compares the exact q̄″ + V′(q̄) with the closure's. Dropping the ℏ² Moyal term leaves an aℏ² + bℏ³ mismatch (two-term fit within 1% at all four ℏ) with \|a\| > 10⁻³. | (6.1a), (6.13) | `test_O_hbar2_remainder_matches_moyal_cumulant_closure` |
| 16 | Exact Kottler family g(M, s), with symbolic M and Λ (s is radial translation): E[g] = 0, and E⁽¹⁾[δ′δg] = −2E⁽²⁾[δg, δ′g] for the (M,M), (M,s) and (s,s) pairs, all nonzero. E⁽²⁾ equals the polarisation of the ε² coefficient. | (6.11), (6.12) | `test_eq_6_12_second_variation_identity_on_exact_kottler_family` |
| 17 | Take a Gaussian ensemble over (M, s) with covariance σ²Σ and ḡ = g₀ + σ²X (6.9a). The σ² coefficient of E[ḡ] + ⟨E⁽²⁾⟩_G vanishes exactly; the σ⁴ coefficient E⁽²⁾[X, X] ≠ 0. | (6.9a), (6.13) | `test_eq_6_13_gaussian_ensemble_backreaction_on_kottler_cancels_at_sigma2` |
| 18 | On Kottler, the ε² part of ∇_g·E[g] vanishes identically, and ∇₀·E⁽²⁾[h_I, h_J] = 0 on shell. For an off-shell h, ∇₀·E⁽²⁾ ≠ 0 and it equals minus the cross terms built from E⁽¹⁾[h]. | (6.15) | `test_eq_6_15_bianchi_conservation_on_kottler_and_offshell_countermodel` |
| 19 | Two transverse-traceless (TT) plane waves with generic cubic profiles, along z and (3/5, 0, 4/5), are on shell, and ∂^a⟨E⁽²⁾_ab⟩_Σ = 0 for a symbolic covariance Σ over the pair. A TT mode F(ωt − kz) with modified dispersion has E⁽¹⁾ and ∂^aE⁽²⁾_ab equal to nonzero multiples of ω² − k². The off-shell Brinkmann mode x²du² (u = t − z) has E⁽¹⁾ = −du du but E⁽²⁾ = 0. | (6.15) | `test_eq_6_15_tt_graviton_source_conserved_and_modified_dispersion_breaks_it` |

**Non-tautology:** two separate checks probe this.
- **Three independent routes**, (i) Isserlis/Wick moments only, (ii) non-perturbative quadrature and (iii) the paper's closed formula, are all applied only to the ℏ¹ coefficients of (D.10)/(D.11) (row 2) and to the one-loop total of W″(0) in (D.9) (row 5). Row 4 uses three exact routes instead: log det K(j), Wick moments and the (D.9) traces. Row 3 evaluates the (D.12) formula at both the Wick-series mean and the quadrature mean. Row 1 tests Schwinger–Dyson independently by quadrature; stationarity at x = 0 is an input to its saddle expansion. Rows 10–15 compare exact quantum dynamics with the classical-flow one-loop construction (and, in row 15, with the Moyal closure).
- **Scratch mutation run** (each mutation applied to a throwaway copy of this directory; the live files were not changed). At this revision each of 11 seeded errors made between 1 and 4 witnesses fail:
  - the sign of the cubic term in (D.10);
  - the ½ in the (D.9) contact trace;
  - the propagator iK⁻¹ → −iK⁻¹;
  - the sign of the (D.12) measure term;
  - the factor 2 in (4.28);
  - the Moyal ℏ²/24;
  - the ½ in (6.9a);
  - the ½ in E⁽²⁾ = V‴h²/2;
  - the retarded-Green component;
  - the sign of Λ in E_ab;
  - the ½ in the E⁽²⁾ polarisation.

## Findings

**F1. The (D.9) contact term is structurally necessary.** Whenever the contracted trace Tr_C(K_j⁻¹δ′δK_j) is nonzero, omitting (iℏ/2)Tr_C(K_j⁻¹δ′δK_j) gives exact, nonzero errors at one loop (rows 4–6). δ′δK_j ≠ 0 alone is not enough: K(j) = diag(1 + j², 1 − j²) has a vanishing contact trace at j = 0 (row 4). Two mechanisms produce it:
- source dependence of K at fixed fields, which is the Ô₂ of (4.28) (rows 4, 6);
- the background dependence of K_j = I″(φ_j) through φ_j, which brings in I⁗ and I‴δ′δφ_j (row 5).

*Precision note.* In row 5 the source is linear, so the Ô₂ of (4.28) vanishes identically, yet the trace equals iℏ/2 (cancelled there by the bubble −iℏ/2, so the total 2iℏ/45 is the measure term; Wick and quadrature test that total). The paper's sentence "(iℏ/2)Tr_C(K_j⁻¹δ′δK_j) is the contact term required by (4.28)" is therefore exact for source dependence at fixed fields. In interacting models the trace also contains seagull/tadpole pieces; in the operator language of (4.28) these come from the time-ordered Ô₁Ô₁ term. The paper does note that the j-derivatives act on φ_j, so this is a wording issue, not an error.

**F2. The (D.7)/(D.8) Jacobian cancellation is an on-shell statement.** At φ_j, where the paper evaluates it, stationarity guarantees that μ₀,ⱼ(det K_j)^{-1/2} is invariant under any smooth invertible chart change. Off shell it need not be: the nonlinear chart of row 7 breaks it. In the finite constrained models, the Senjanovic and FP factors are exactly what turns (D.7) into Liouville (row 8; for FP, per regular local gauge branch). The claim "in canonical coordinates φ this reduces to the Liouville measure" is load-bearing. Dropping any one of the factors √|det{C₂,C₂}|, |det{G,C₁}| or (det K_ηη)^{-1/2} changes log μ by a field-dependent amount (in the Schur example the correct reduced density is a^{-1/2} and omission leaves 1). By (D.10)/(D.12) that adds an O(ℏ) term −iℏ∂ log μ to the effective Einstein equation (rows 3, 7, 8).

**F3. The O(ℏ²) in (6.13) is sharp, and partly quantum.**
- In the 0+1D analogue the remainder, with E⁽²⁾ taken about q₀ as (6.11) prescribes, is a nonzero O(ℏ²) at every sampled time (row 14). Evaluating V‴ at q̄ instead agrees through one loop but shifts the residual by ½V⁗·ℏq₁·G + O(ℏ³), which is itself O(ℏ²) because G = O(ℏ). So the convention changes the exact ℏ² coefficient under study.
- It receives an O(ℏ²) contribution from the Moyal correction to (6.1a), on top of the classically propagated non-Gaussian cumulants (row 15).

This is consistent with the paper's statement that through one loop only classical evolution of the fluctuations enters. It also shows that the next order is not classical.

**F4. Weyl ordering is load-bearing for non-separable H_c.** For p²/2 + V(q), Weyl and standard ordering coincide. For a non-separable H_c (row 9), the ordering changes the commutator symbol at O(ℏ). The reduced Hamiltonian (3.53b) is expected to be non-separable, since GR's constraints are quadratic in momenta with configuration-dependent coefficients (not computed here). If so, the Weyl prescription of App. C.2 is part of the one-loop result.

**F5. On-shell modes suffice for conservation.** On the exact Kottler family of full nonlinear GR, (6.12), the σ² cancellation in (6.13) and (6.15) hold exactly (rows 16–18). The TT plane-wave pair on Minkowski checks (6.15) (row 19). A covariance over *on-shell* modes cannot break (6.15): this was tested for a symbolic covariance over two on-shell TT modes, and it extends by bilinearity to any finite sum over on-shell modes (including finite mode cutoffs). Infinite mode sums would also need the divergence and the sum to be exchanged, which is not justified here. Off shell, the tested modes break conservation through the E⁽¹⁾ cross terms (rows 18–19), for the plane wave in proportion to ω² − k². Off-shell modes need not break it in general: the Brinkmann mode εx²du² on flat space has E⁽¹⁾_uu = −1 and E⁽²⁾ = 0 (asserted in row 19).

## Open (not shown by this audit)

- **H_c (Sec. 6.1, P01).** Nothing here constructs the null-cone reduced Hamiltonian (3.53b) or its quantization Q(H_c), self-adjointness or domain. The models assume a polynomial, Weyl-quantised H_c.
- **The 4D null-cone reduced measure.** That (D.7) reduces to the Liouville measure, including the corner pairs, is not checked; rows 7–8 are finite-dimensional.
- **UV renormalisation of ⟨E⁽²⁾⟩_G.** The coincidence limits (6.14) are UV divergent in 4D, and no Hadamard/point-splitting subtraction is tested here, including whether it preserves (6.15). All mode sums here are finite.
- **Boundary and edge-mode pieces.** Solution-map regularity on the reduced phase space is not tested. Neither are the boundary terms I_∂,j and K_∂,j, the χ_j/edge-mode contributions to the contact term, or the full SK contour C with corner modes.
- **Upstream claims.** Open-cut vector transition amplitudes (C04), coherent states on K_A, and the C01/C03 inputs are not tested. **C10 remains blocked upstream on C01/C03/C04.** This audit verifies the one-loop *mechanism*: Eqs. (4.2d) → (6.3), (6.9)–(6.16) and (D.2)–(D.12), in exact finite models and exact GR solution families. It does not verify the paper's physical semiclassical limit.

## Reproduce

```
PYTHONDONTWRITEBYTECODE=1 ./scripts/run_all_audits.sh --python-only
```

Runtime is about 30–35 s on a laptop: 9 + 6 + 4 tests, with the GR suite taking about 23 s.
