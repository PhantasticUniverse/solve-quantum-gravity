# Audit 16 — Exact nonlinear null-cone bracket (T01 Phase 2) and an independent audit of arXiv:2611.36695v1 (C06 / T01)

**Target:** claim `C06`, task `T01`. Primary sources, read from the PDFs before any code was written:
- V. Chandrasekaran, arXiv:2611.34924v1: Eqs. (3.25d)–(3.27), (3.42a–d), (3.45), (4.20)–(4.27), (5.7)–(5.9), (A.13)–(A.27), App. C (C.9)–(C.15);
- A. M. Silva, arXiv:2611.36695v1 (commentary entry **P04**; announced 30 Nov 2026), *Renormalizing the gravitational clock of a causal diamond in linearized gravity*: Eqs. (1)–(17) and App. A–C. Silva declares Claude and Codex assistance, ships no code, and is unrefereed.

**Layer 1:** 23 flat pytest witnesses in three files (deterministic; fixed seeds where sampling is used), about 20 s in total:
- `test_exact_bracket.py` (6) on `exact_bracket.py`;
- `test_hyperbolic_quantization.py` (6) on `hyperbolic_quantization.py`;
- `test_silva_sampled_clock.py` (11) on `silva_sampled_clock.py`.

Fault injection: see the table at the end. Each of the 45 seeded physics errors made at least one witness fail, and each of the 23 witnesses is failed by at least one mutant. Two first-round survivors exposed weak witnesses; those witnesses were strengthened, as disclosed below.

**Status:** Route A draft for Team Astra's §3.2 cross-audit. This is not independent specialist review.

> **Read this first.**
> - **Part I** concerns the *nonlinear* pre-symplectic structure of the null cone. Its classical statements are exact: symbolic, or numerical with converged Galerkin error. Its quantum statements cover only a **two-vertex (M = 2-analogue) truncation**.
> - **Part II** concerns *linearized* gravitons in the Minkowski Fock space, which is exactly Silva's scope. Nothing in Part II speaks to the nonlinear construction of C06 or to the finite dimension claimed in C07.
> - Every "infimum" below is the exact infimum over **all** states of a cutoff or truncated quadratic form. It is not a trial-state value.

---

## Part I — The exact Ω = ι*δΘ on SL(2,R)/SO(2)

### I.1 Symbolic structure (`test_exact_presymplectic_structure_symbolic`)

The following hold symbolically:
- (4.21a) has det q̄ = 1; (4.21c) gives g = diag(1, e^{2z¹}) with curvature K = −1, Γ¹₂₂ = −e^{2z¹} and Γ²₁₂ = 1.
- The (3.42c) integrand ¼(∂_v q̄)^{AB}δq̄_{AB} equals ½ g(ż, δz).
- Varying it literally gives **exactly the covariant integrand of (A.14)/(A.15)**: v²[g(∇_v δ₁z, δ₂z) − (1↔2)]. This holds pointwise in v, with no integration by parts.
  - With (3.42a)'s prefactor ϱ_S²/(8πG) and α's ¼, both equations carry ϱ_S²/(16πG). **(3.42c) and (A.14) are mutually consistent; we found no discrepancy.**
  - One bookkeeping difference: (A.14) integrates ∫₁^{b_j} (outside S), while (3.42c) integrates ∫₀¹.
- In components the integrand is v²[δż¹∧δz¹ + e^{2z¹}δż²∧δz² + **2e^{2z¹}ż² δz¹∧δz²**], the cross term Audit 08 identified.
- With Y = v δz the integrand equals g(∇Y₁, Y₂) − (1↔2).
- The orthonormal frame E_a obtained by rotating (∂₁, e^{−z¹}∂₂) through θ with **θ′ = −e^{z¹}ż²** is parallel along z(v).
- d(e^{z¹}dz²) = √det g dz¹∧dz², so the holonomy around a loop is minus the enclosed hyperbolic area (K = −1).

**Darboux frame and closed-form exact bracket.** We impose fixed ends, x = vz = 0 at v = ε and v = 1 (D.42, Audit 08). The 1-forms η^a = v E^a(δz) then carry Ω to the *flat* chiral form 2κ∫η₁′·η₂. The bracket therefore follows by inverting the flat form:
- On smearings whose frame components are mean-zero, {F, H} = (1/2κ)∫du f̃_a(u)∫₀^u h̃_a.
- Equivalently, {z^a(v), z^b(v′)} = (vv′)^{−1}[E_c(v) ⊗ E_c(v′)]^{ab} Π_flat(v, v′).
- The kernel factors are:
  - {z¹, z¹}: cos Δθ;
  - {z¹, z²}: e^{−z¹(v′)} sin(θ(v′) − θ(v));
  - {z², z¹}: e^{−z¹(v)} sin(θ(v) − θ(v′));
  - {z², z²}: e^{−z¹−z¹′} cos Δθ.

So the exact cross bracket is a *bounded sine of the holonomy angle* times e^{−z¹}, and the diagonal bracket is *dephased* by cos Δθ. The first-order term, sin Δθ ≈ −(z²(v′) − z²(v)), is Audit 08's dropped bracket. The "canonical momenta" are p_b = ½v² g_{ab}ż^a. The phase space is first-order (chiral), and the Darboux data are η, not (z, p) pairs.

**Prior art.** Reisenberger computed the symplectic form and Poisson brackets of free null initial data for vacuum GR, including the unimodular conformal 2-metric (gr-qc/0703134; arXiv:0712.2541; arXiv:1211.3880; arXiv:1804.10284). Our single-generator, fixed-area-density closed form was derived independently and **was not cross-checked against his formulas**.

### I.2 Exact Galerkin truncation (Audit 08 sine basis, x = vz)

The exact 1-form α = κ∫v² g(ż, δz) dv is integrated on the Galerkin space. Ω(c) = dα(c) is assembled analytically, and Π(c) = −Ω(c)^{−1} (Audit 08's sign).

| # | Result | Numbers | Witness |
|---|---|---|---|
| 1 | Ω(0) equals Audit 08's Ω₀ = 2κT. Ω − Ω₀ − Ω₁ is O(c²), so **Audit 08's first-order cross bracket is the exact first-order term**. | error ratios 4.27, 4.13 per halving | `test_exact_galerkin_omega_reduces_to_audit08_at_zero_and_first_order` |
| 2 | **The Jacobi identity forces the cross term.** The Jacobiator is computed from finite differences of Π alone. Dropping 2e^{2z¹}ż²δz¹∧δz² while keeping e^{2z¹} in the δz² block breaks Jacobi at O(1), *even at the spherical background c = 0*. | exact: 4.6 × 10⁻⁷ relative (finite-difference floor); dropped: 1.0 | `test_jacobi_identity_holds_exactly_and_fails_without_cross_term` |
| 3 | **The Galerkin bracket converges to the closed form.** The smearings are frame-adapted and mean-zero; the closed form is −0.0397887 (κ = 1). The linear Ω₀ bracket on the same differentials is **O(1) wrong**. | amp 1 (holonomy −8.93 rad): M = 16, 32, 64 give −0.04348, −0.039798, −0.0397889; Ω₀ gives **+0.0331, the wrong sign**. amp 0.5 (−1.256 rad): M = 64 agrees to 2 × 10⁻⁷; Ω₀ gives −0.0778 (2×). | `test_galerkin_bracket_converges_to_parallel_propagator_closed_form` |
| 4 | **The holonomy is checked three ways:** θ′ = −e^{z¹}ż², RK4 Christoffel transport (mod 2π), and minus the signed enclosed hyperbolic area (winding-number quadrature). | 3 × 10⁻⁸; area −8.9326 vs −8.9316 | `test_holonomy_angle_three_independent_ways` |
| 5 | **Vacuum dephasing.** In Audit 08's L2 vacuum (v = 0.45, v′ = 0.7; fixed seed, 1500 samples; zeroth order in ℏ, like Audit 08 result 9b), ⟨cos Δθ⟩ falls with M at s = 100: the exact {z¹, z¹} kernel loses most of its linear value. The exact cross factor is O(1) and stays below the first-order estimate (the sine saturates). | s = 100: ⟨cos⟩ = 0.47, 0.36, 0.23, 0.12 (M = 8…64); rms Δθ = 1.9 → 5.3; rms cross = 0.87–1.27 vs first order 0.96–1.32. s = 1000: ⟨cos⟩ = 0.95 → 0.88. | `test_vacuum_dephasing_of_exact_bracket_kernel` |

### I.3 Exact-symplectic truncation and its quantisation (`hyperbolic_quantization.py`)

**Geodesic finite elements.** We restrict the exact α to piecewise-geodesic curves with vertices z_i (z₀ = z_{n+1} = o). Along a geodesic g(ż, J) is linear in v for every Jacobi field J, so the restriction is **exact**:
- α_lat = Σκ[b_i dS_i − m_i ∂₁S_i·dz_i], with S_i = ½d(z_i, z_{i+1})²;
- Ω_lat = Σκ m_i L_i, a sum of discrete-Lagrangian "generating-function" link forms.

Each link form equals dp_i⁻∧dz_i = dp_{i+1}⁺∧dz_{i+1}. For n even this gives a **global Darboux chart**:
- Q = (z₂, z₄, …, z_{n−2}, z_{n−1});
- P = (p₂⁺ + p₂⁻, …, p⁻_{n−1}).

H² is Cartan–Hadamard, so exp_z is a global diffeomorphism and the chart inverts by exp maps. The paper's (5.7)–(5.9) assume "(q, p) … reduced canonical pairs" with z(q, p) left implicit; this is an explicit realisation of that map for a finite truncation.

**Quantisation at n = 2** (one free link: the M = 2 analogue of Audit 08):
- The Hilbert space is L²(H²), with Q = z₁ and P = κm₁ log_{z₁}z₂.
- d(z₁, z₂)² = |P|²/(κm₁)² is quantised as −Δ_LB, which is also the SL(2,R) Casimir on functions.
- z₂ = exp_{z₁}(P/κm₁) is quantised as e^{iH}z₁e^{−iH} with H = −Δ/(2κm₁) (time-one geodesic flow; exact Egorov in the flat case).
- Every operator is SO(2)-invariant. Angular sectors ℓ = 0…3 are discretised with a symmetric finite-volume radial scheme on geodesic discs of radius R. The clock is (3.26c) on the links with the min(Ξ, Ξ*) cutoff of Sec. 5.1/(C.11). The coupling is κ = s/(20π), as in Audit 08.

| # | Result | Numbers | Witness |
|---|---|---|---|
| 6 | **SL(2,R) and the gap.** The Killing fields close into sl(2,R); the Casimir is Δ_LB = ∂₁² + ∂₁ + e^{−2z¹}∂₂²; e^{z¹/2}(−Δ)e^{−z¹/2} = −∂₁² + ¼ − e^{−2z¹}∂₂², hence a **spectral gap of ¼**. | symbolic | `test_sl2_killing_algebra_casimir_and_laplace_beltrami_gap_symbolic` |
| 7 | **The geodesic-element restriction is exact.** The continuum α (Jacobi fields by finite differences) equals the lattice α; the flat formula misses. | < 10⁻⁸ vs > 10⁻³ | `test_geodesic_elements_restrict_the_exact_potential_exactly` |
| 8 | **The global Darboux chart is exact:** J^T ω_can J = Ω_lat for n = 2, 4, 6, and it round-trips through exp maps. A chart built with the flat S fails. | < 10⁻⁸ relative; round trip < 10⁻⁹; flat-S chart > 30% | `test_global_darboux_chart_pulls_back_exact_omega` |
| 9 | **The Laplace–Beltrami gap on geodesic discs** tends to ¼ for H² and to j₀,₁²/R² → 0 for the flat disc. The ℓ = 1, 2 flat sectors give j_{ℓ,1}²/R², and the curved sectors increase with ℓ. | 0.3283, 0.2717, 0.2558 (R = 10, 20, 40) | `test_laplace_beltrami_gap_on_geodesic_discs` |
| 10 | **The collapse window is unchanged.** λ_min(u*(Ξ*)) is computed for flat and **exact-curved** models with the same discretisation, and converged: (R, N) = (12, 400) matches (10, 300) to 10⁻³ at s = 100 and 200. | s = 50: flat 13.6 → 7.0 × 10³, curved 25.0 → 1.9 × 10⁴ (Ξ* = 4 → 16). s = 100: flat 5.67 → 29.3, curved 8.89 → 50.3 (Ξ* = 4 → 20). s = 200: flat 2.204, curved 2.473 (saturated, ratio 1.12). | `test_exact_curved_clock_keeps_the_flat_collapse_window` |
| 11 | **Casimir floor.** In the exact quantisation the middle-link focusing is ≥ c₁/(4(κm₁)²) (Laplace–Beltrami ordering), so λ_min(Ξ(v₃)) is at least this. The flat model has no floor. | s = 200, 1000 | `test_casimir_floor_of_the_exact_link_term` |

**Interpretation of row 10: does the exact structure rescue the collapse or leave it intact? It leaves it intact.**
- With the exact symplectic structure and covariant quantisation, the M = 2 collapse window is that of the flat model:
  - both models collapse at s = 50;
  - both grow near-critically at s = 100;
  - both saturate at s = 200.
- Curvature raises λ_min modestly: by 12% at s = 200 and by 2% at s = 400. It never removes growth.
- Audit 08 found that its curved-on-Ω₀ M = 2 model *kept growing at s = 200*, a window widened to 200–400. **The exact quantisation does not reproduce that widening.** That growth came from the operator content of e^{2ẑ¹} in horospherical coordinates on the linear Ω₀ (Audit 08 control 9a); in the SL(2,R)-covariant quantisation, no coordinate e^{2z¹} factor appears.
- **Caveat:** Audit 08 used sine-Galerkin modes and this audit uses geodesic elements, so the comparison between the two audits crosses discretisations. The flat-versus-curved comparison *within* this audit shares one discretisation.

**Vacuum UV growth.** For n vertices the chart puts every other link term in the form |P − ∇G|²/(κm_i)², which is unitarily −Δ on one H² factor. So, in the Laplace–Beltrami ordering, λ_min(Ξ(1)) ≥ Σ_{those links} c_i/(4(κm_i)²), which grows like n²/κ². The exact structure therefore **does not remove** UV growth; it adds a curvature floor.
- This floor is O(ℏ²|K|). That is the same order as curved-space ordering ambiguities: −Δ + ξR with R = −2 moves it to ¼ − 2ξ.
- It is therefore not a robust physical prediction. Only the n = 2 case is checked numerically (row 11).
- We did **not** construct a vacuum state for the exact multi-mode structure. The paper's Gaussian (4.7) is defined in linear variables.

**Caveat for C06 in Chandrasekaran's (4.20)/(4.22).**
- The Weyl relations (4.20), with a field-independent J^{IJ}, require Darboux variables φ^I.
- The exact bracket of z^α is field-dependent: it involves the holonomy and e^{−z¹}.
- So ẑ = Q(z) in (4.22) must be the Weyl quantisation of a *nonlinear* function z(φ). The paper does not give that map, and the Gaussian/Fock construction (and Audit 08) effectively set z = φ.
- This is a gap in specification, not an inconsistency. Row 3 shows that at O(1) field strength it changes brackets at O(1).

---

## Part II — Independent audit of P04 (Silva, arXiv:2611.36695v1)

Units are ℓ_P = 1 and b = 1. Everything is recomputed from the Sachs solution (3) and the mode expansion (4).

| # | Result | Numbers | Witness |
|---|---|---|---|
| 12 | **(6) → (19)** symbolically. **New exact closed form: J(Z) = Z³/3 + 4 sin Z − 8(1 − cos Z)/Z**, so J = Z³/3 + O(1) with no Z² or log term. App. A's Abel integral is −24i·5/96 = −5i/4. App. A's two-sided J bounds hold for 4 ≤ Z ≤ 1000. | exact | `test_sachs_response_closed_forms_exact_J_and_abel_integral` |
| 13 | **Sec. 2 kinematics.** (PV_A)·(PV_B) = q²δ_AB. The TT plane-wave curvature contraction equals R_AB = ½V_AV_Be. **The full polarisation sum is Σ_λ R_AB R_CD = (q⁴/4)(δδ + δδ − δδ)**, which implies (7) and shows σ₁₁ and σ₁₂ are independent copies. σ_mm couples only to helicity +2. | symbolic, rational parametrisation | `test_polarisation_sum_curvature_contraction_and_helicity_selection` |
| 14 | **The bounds behind (7), (8) and (11) are valid but loose.** \|zH\| ≤ 2 holds with sharp maximum 1.0631 (z = 5.487). sup 3J/Z³ = 1.0222, so ρ_r ≤ 1.0222·(16/3π)ω³ and the (64/3π)ω³ bound behind (11) is 3.91× loose. | exact | `test_response_bounds_and_uniform_density_constant` |
| 15 | **(10) factor check: correct.** μ_Λ = (2/3π)Λ⁴∫r f dr, i.e. Λ⁴b²(v² − ε²)/(3π) for the sharp profile; ρ_r → (16/3π)ω³; σ_ABσ_AB = 2(σ₁₁² + σ₁₂²). **Silva's "relative corrections 1/(Λεb)" is a valid but very loose bound:** the exact remainder is −(4–7)·log(2Λr)/(Λr)⁴. The closed form equals the polarisation-summed mode sum to 10⁻⁷. | −3.5 × 10⁻³ at Λr = 8; −2.5 × 10⁻⁵ at Λr = 32 | `test_vacuum_term_coefficient_polarisation_factor_and_remainder` |
| 16 | **Sec. 3.2, one generator: the exact infimum diverges linearly.** We use an exact effective realisation: σ₁₁(r) = ∫₀^{2Λ}dq √(Λ − q/2) A_r(q)β(q) + h.c., where the weight Λ − q/2 = ∫_{q/2}^Λ dω is Silva's "same strength at every energy". The successive exponents fall toward 1, so **Silva's linear rate appears to be the true asymptotic rate**, not only a bound. | Λ = 10…160: −15.7, −64.5, −195.6, −506.4, −1164.0; exponents 2.04, 1.60, 1.37, 1.20 (1.09 at Λ = 320 in scratch); slope −8.2 | `test_single_cone_normal_ordered_infimum_diverges_linearly` |
| 17 | **Sec. 3.2 / App. A, uniform average over all n ∈ S²: still unbounded below.** Computed exactly with spin-weight-2 harmonic sectors, A_j = 2√ω∫d^j_{2,−2}F dx. The sum rule (averaged vacuum = single-generator vacuum) holds to 10⁻⁷. The infimum lies between the single-generator value and 0 and diverges. **This confirms Silva's claim independently of his cell construction.** In each sector the pair term creates a helicity (+2, −2) pair. | −12.2, −48.9, −146.9 at Λ = 10, 20, 40 (−369.3, −819.0 at 80, 160 in scratch; exponents 2.01, 1.59, 1.33, 1.15) | `test_generator_averaged_infimum_spin_weighted_sectors_and_sum_rule` |
| 18 | **App. A trial states.** min⟨ψ, Ξψ⟩ = n/2 − √(n²/4 + \|k\|²) is exactly linear in Ω. Time sampling (δ = 0.5) multiplies the pair amplitude by ĝ²(ω + ω′), which suppresses it by more than 10⁴ and drives the minimum to 0. G(0) = (1/9)∫r³f. We also checked by hand that Silva's k_Ω, n_Ω prefactors are right for his polarisation-superposed state ½Σ_λ(b_λ†ψ)²\|0⟩. | ratio 2.000 per doubling | `test_trial_states_scale_linearly_and_are_killed_by_time_sampling` |
| 19 | **Sec. 4: exact Bogoliubov infima.** With sampling (δ = 1), the infima lie **inside the exact-density Fewster bound** (Silva's constant gives −16.05). The *unsampled* infimum, from the same code, crosses below it and reproduces row 16's independent field-space value to 10⁻⁵. | sampled: −0.054, −0.090, −0.116 (Λ = 4, 6, 8); exact Fewster −3.46; unsampled: −1.53, −4.38, −9.64 | `test_sampled_exact_infimum_respects_fewster_bound_unsampled_does_not` |
| 20 | **(11)–(14) are confirmed.** The symbolic chain (11) → (12) → (14) → (15) holds. Bump exp(−1/(1−t²)): **‖g₀″‖² = 81.408 and a = 34.46 ℓ_P²/η⁴ at ε = 0.05, both confirmed**; cos⁸(πt/2) gives 128π⁴/39. With the exact ρ_r the per-radius Fewster bound is ≤ ¼ of Silva's (→ ¼ for r ≫ δ) and scales as δ⁻⁴. For the full clock (13) the exact deficit is only 0.080 La/b (η = ½) or 0.085 La/b (η = ¼). **T_b ≥ L(b − a/b) holds with a ≈ 12× margin**, so the cap (15) is valid and conservative. | B(δ = ¼)/B(δ = ½) = 16.1 | `test_fewster_constant_bump_norm_eta_scaling_and_clock_floor` |
| 21 | **(15) is confirmed.** b_max solves L(b − a/b) = ℓ, and A_max = 4πℓ²/L² + 8πa − 4πa²L²/ℓ² + 8πa³L⁴/ℓ⁴ + O(a⁴). The undecided band has width → aL/ℓ. | exact | `test_area_cap_root_series_and_undecided_band` |
| 22 | **App. C, step 4.** For a normalised fixed-width packet (energy Λ, null frequency Λ/2), the sampled number kernel ⟨u, Au⟩ grows as Λ² while ‖K₀u‖ and the displaced-wedge bound ‖K₀u‖ + 2b‖ωu‖ grow as Λ, so ⟨A⟩/‖K_W u‖ doubles per doubling of Λ. This is the mechanism of (17). K₀ = i[(q − ω)∂_ω + q∂_q] is checked as the boost generator (symbolic, plus a finite-difference boost). | A/Λ² → 0.065 | `test_app_c_packet_number_kernel_outgrows_boost` |

### Findings on Silva, stated soberly

- **No error found in the equations we checked.** The prefactors in (4), (7), (8), (10)–(15) and App. A's k_Ω, n_Ω and I are correct. ‖g₀″‖² = 81.408 and a = 34.46 are reproduced.
- **Several of Silva's constants are conservative, not sharp:**
  - |zH| ≤ 2 (sharp 1.063);
  - ρ ≤ (64/3π)ω³ (sharp 1.0222·16/3π);
  - the 1/(Λεb) remainder (sharp O(log(Λr)/(Λr)⁴));
  - the clock floor La/b (exact Fewster value about 8% of it).
- **Sharpening:** with Fewster's method and the exact density, the Planck-scale cap shift 8πa could be reduced by roughly 4× from the density alone and about 12× for the cumulative profile. We did not compute the true spectral infimum of the full clock (13).
- **Strengthened claims:** the single-cone and generator-averaged unboundedness are confirmed by *exact infima* rather than trial states, and the linear rate appears asymptotically sharp.
- **App. C (Eq. 17):**
  - The four-step argument was followed line by line on paper:
    - analytic vector ⇒ particle-number moments (Q changes N by ≤ 2);
    - wedge-modular bound ‖e^{sQ}a†(u)Ω‖² ≤ 2d_s²⟨u, (1 + Δ)u⟩ on K + iK;
    - Jensen's operator inequality for the operator-concave log with the isometry J;
    - log(1 + Δ) ≤ log 2 + 2π|K|.
  - We found no gap at the level of rigour of a physics paper. The domain and closure steps (differentiating at λ = 0; the compression inequality for unbounded X) are asserted rather than proved, and **we did not formalise them**.
  - The Λ² growth of ⟨A⟩ relies on packets of fixed width in (ω, q, φ). These are rings in momentum space, azimuthally extended around n and coherently focusing on the generator.
  - By our estimate, which we did **not** check numerically, a packet compact in 3D momentum gives ⟨A⟩ ∝ Λ only. The contradiction therefore depends on that ring family, which Silva does use.
- **Scope, honestly bounded:**
  - Silva's results are for free gravitons in the Minkowski Fock space, for the *second-order* clock (2), and with the regular-vertex model (no independent cap data, Sec. 5.1). They do **not** address the nonlinear C06 structure (Part I here) or C07's finite dimension.
  - Silva notes that "no statement about finite rank follows". In fact, T_b is affiliated with M(O_b) (Sec. 5.2). Local algebras of free fields in double cones are type III₁ factors (standard; for finite-helicity fields see Longo–Morinelli–Preta–Rehren 2019). Therefore **every nonzero P_ℓ^{(b)} is Murray–von Neumann equivalent to 1, and the bounded-reading fibre is infinite-dimensional**.
  - This is in tension with a finite-dimensional diamond Hilbert space in the linearized limit. We did not verify the type-III₁ statement for the linearised-curvature algebra ourselves.
  - The exponential clock (1) has no finite vacuum or coherent-state reading (17). Silva does not show it is undefined on every dense domain, and neither do we.

---

## What remains open

1. **Multi-mode exact quantisation.** The global Darboux chart exists for every even n. The numerical quantum computation is done only at n = 2: L²(H²)^{⊗n/2} with non-commuting exponentials is out of reach of dense linear algebra here. No vacuum is constructed for the exact structure.
2. **Continuum limits.** Row 3 converges classically in M. Rows 10–11 converge in (R, N) at fixed n = 2. Neither proves a continuum form-domain statement (Shale/Feldman, as in Audit 08).
3. **Ordering.** The Casimir floor (row 11) depends on the ξR ordering choice. The Egorov definition of ẑ₂ is the natural unitary quantisation, but not the only one.
4. **Silva:**
   - the true infimum of the full sampled clock (13), as opposed to its Fewster bound;
   - a formal check of App. C's domain steps;
   - the type-III₁ input;
   - a cross-check of our closed-form bracket against Reisenberger's.

## Calibration disclosures

All thresholds were set before the suite first passed and were not loosened afterwards, except for the following corrections, made while writing the suite:
- The test's |J − Z³/3| bound was first written as 4 + 8/Z. The correct elementary bound from the closed form is 4 + 16/Z, because 1 − cos ≤ 2.
- The (10) remainder check |rem| < 10⁻²/(Λr) was mis-set for Λr = 8: the measured value is 3.5 × 10⁻³, consistent with 6 log(2Λr)/(Λr)⁴. It is now 0.05/(Λr), still 20× below Silva's 1/(Λr).
- The flat-formula negative control in row 7 was first > 5%. One seeded link near the origin gives 4.9%, so it is now > 10⁻³, against an exactness tolerance of 10⁻⁸.
- The symbolic flag count in row I.1 was corrected from 11 to 10. This was a counting error in the test, not in the physics.
- The fault-injection strengthening of the App. C and Laplacian witnesses (see Fault injection). The finite-difference boost check uses tolerance 10⁻⁴: with β = 10⁻⁵ its O(β²Λ³) truncation is 4 × 10⁻⁶ at Λ = 160.

## Fault injection

Each mutant was run against a throwaway copy of the suite in /tmp; the live source was untouched. Every mutant changes one physics or convention ingredient. The table lists the final code; S20 and H10 were re-run after the witness strengthening.

| Mutant | # failing witnesses | Failing witnesses |
|---|---|---|
| E1 cross term 2->1 | 3 | exact_galerkin_omega_reduces_to_audit08_at_zero_and_first_order, jacobi_identity_holds_exactly_and_fails_without_cross_term, galerkin_bracket_converges_to_parallel_propagator_closed_form |
| E2 cross term sign | 3 | exact_galerkin_omega_reduces_to_audit08_at_zero_and_first_order, jacobi_identity_holds_exactly_and_fails_without_cross_term, galerkin_bracket_converges_to_parallel_propagator_closed_form |
| E3 e^{2z1}->e^{z1} in dz2 block | 3 | exact_galerkin_omega_reduces_to_audit08_at_zero_and_first_order, jacobi_identity_holds_exactly_and_fails_without_cross_term, galerkin_bracket_converges_to_parallel_propagator_closed_form |
| E4 frame rotation sign | 2 | galerkin_bracket_converges_to_parallel_propagator_closed_form, holonomy_angle_three_independent_ways |
| E5 coframe e^{-z1} | 1 | galerkin_bracket_converges_to_parallel_propagator_closed_form |
| E6 Pi = +Omega^-1 | 1 | galerkin_bracket_converges_to_parallel_propagator_closed_form |
| E7 Christoffel sign in symbolic | 1 | exact_presymplectic_structure_symbolic |
| E8 first-order cross factor 2->1 | 1 | exact_galerkin_omega_reduces_to_audit08_at_zero_and_first_order |
| E9 vacuum cov without 1/2 | 1 | vacuum_dephasing_of_exact_bracket_kernel |
| E10 ODE Gamma^2_12 sign | 1 | holonomy_angle_three_independent_ways |
| E11 symbolic frame rule sign | 1 | exact_presymplectic_structure_symbolic |
| H1 cosh d drops factor 2 | 2 | geodesic_elements_restrict_the_exact_potential_exactly, global_darboux_chart_pulls_back_exact_omega |
| H2 link weight b | 1 | geodesic_elements_restrict_the_exact_potential_exactly |
| H3 Darboux P = p+ - p- | 1 | global_darboux_chart_pulls_back_exact_omega |
| H4 flat measure on H^2 disc | 2 | laplace_beltrami_gap_on_geodesic_discs, exact_curved_clock_keeps_the_flat_collapse_window |
| H5 geodesic flow time 2 | 1 | exact_curved_clock_keeps_the_flat_collapse_window |
| H6 no Egorov evolution of z_2 | 1 | exact_curved_clock_keeps_the_flat_collapse_window |
| H7 Casimir sign | 1 | sl2_killing_algebra_casimir_and_laplace_beltrami_gap_symbolic |
| H8 coupling 2j+1 -> 2j | 1 | exact_curved_clock_keeps_the_flat_collapse_window |
| H9 clock cap ignored (no min) | 1 | exact_curved_clock_keeps_the_flat_collapse_window |
| H10 Laplacian ell term dropped | 1 | laplace_beltrami_gap_on_geodesic_discs |
| H11 curved clock with flat Laplacian | 2 | exact_curved_clock_keeps_the_flat_collapse_window, casimir_floor_of_the_exact_link_term |
| H12 link term km^2 -> km | 1 | exact_curved_clock_keeps_the_flat_collapse_window |
| S1 non-oscillatory Sachs term sign | 7 | sachs_response_closed_forms_exact_J_and_abel_integral, response_bounds_and_uniform_density_constant, vacuum_term_coefficient_polarisation_factor_and_remainder, single_cone_normal_ordered_infimum_diverges_linearly, generator_averaged_infimum_spin_weighted_sectors_and_sum_rule, trial_states_scale_linearly_and_are_killed_by_time_sampling, sampled_exact_infimum_respects_fewster_bound_unsampled_does_not |
| S2 J closed form 8->4 | 2 | sachs_response_closed_forms_exact_J_and_abel_integral, response_bounds_and_uniform_density_constant |
| S3 antisymmetric cross polarisation | 1 | polarisation_sum_curvature_contraction_and_helicity_selection |
| S4 drop q/2 in energy weight | 4 | vacuum_term_coefficient_polarisation_factor_and_remainder, single_cone_normal_ordered_infimum_diverges_linearly, generator_averaged_infimum_spin_weighted_sectors_and_sum_rule, sampled_exact_infimum_respects_fewster_bound_unsampled_does_not |
| S5 one screen copy only | 4 | vacuum_term_coefficient_polarisation_factor_and_remainder, single_cone_normal_ordered_infimum_diverges_linearly, generator_averaged_infimum_spin_weighted_sectors_and_sum_rule, sampled_exact_infimum_respects_fewster_bound_unsampled_does_not |
| S6 commutator from Re G | 3 | single_cone_normal_ordered_infimum_diverges_linearly, generator_averaged_infimum_spin_weighted_sectors_and_sum_rule, sampled_exact_infimum_respects_fewster_bound_unsampled_does_not |
| S7 d^j_{2,+2} instead of d^j_{2,-2} | 1 | generator_averaged_infimum_spin_weighted_sectors_and_sum_rule |
| S8 sector copies 2->1 | 1 | generator_averaged_infimum_spin_weighted_sectors_and_sum_rule |
| S9 trial: pair not sampled | 1 | trial_states_scale_linearly_and_are_killed_by_time_sampling |
| S10 number kernel g2hat(w+w) | 1 | sampled_exact_infimum_respects_fewster_bound_unsampled_does_not |
| S11 pair kernel unsampled | 1 | sampled_exact_infimum_respects_fewster_bound_unsampled_does_not |
| S12 Fewster with Silva uniform density | 2 | sampled_exact_infimum_respects_fewster_bound_unsampled_does_not, fewster_constant_bump_norm_eta_scaling_and_clock_floor |
| S13 sampler normalisation sqrt(delta) dropped | 1 | fewster_constant_bump_norm_eta_scaling_and_clock_floor |
| S14 bump second derivative sign | 1 | fewster_constant_bump_norm_eta_scaling_and_clock_floor |
| S15 area cap 4a->2a | 1 | area_cap_root_series_and_undecided_band |
| S16 App C amplitude q^2->q | 1 | app_c_packet_number_kernel_outgrows_boost |
| S17 clock floor drops (1 - r/b) | 1 | fewster_constant_bump_norm_eta_scaling_and_clock_floor |
| S18 symbolic C with (1-eps) | 1 | fewster_constant_bump_norm_eta_scaling_and_clock_floor |
| S19 Cin coefficient 8->4 | 3 | vacuum_term_coefficient_polarisation_factor_and_remainder, sampled_exact_infimum_respects_fewster_bound_unsampled_does_not, fewster_constant_bump_norm_eta_scaling_and_clock_floor |
| S20 boost generator w-coefficient sign | 1 | app_c_packet_number_kernel_outgrows_boost |
| S20b boost generator q-term sign in packet | 1 | app_c_packet_number_kernel_outgrows_boost |
| S21 coupling sign (anti-normal-order: +vac) | 3 | single_cone_normal_ordered_infimum_diverges_linearly, generator_averaged_infimum_spin_weighted_sectors_and_sum_rule, sampled_exact_infimum_respects_fewster_bound_unsampled_does_not |

Two mutants **survived the first round**, and both exposed witnesses that were too weak:
- **S20** flipped the sign of the App. C boost coefficient. The original App. C witness checked only the O(Λ) scaling of ‖K₀u‖. It now checks symbolically that the generator satisfies V(q) = q and V(2ω − q) = −(2ω − q) and is divergence-free, and it compares ‖K₀u‖ with a finite-difference boost of the packet (10⁻⁴).
- **H10** dropped the centrifugal ℓ² term. The clock minimum sits in ℓ = 0, so the term was invisible. The Laplacian witness now checks the flat ℓ = 1, 2 sectors against j_{ℓ,1}² and requires the curved sector energies to increase with ℓ.

Both survivors were killed on re-run, as were the targeted mutants H11 (flat Laplacian in the curved clock) and H12 (wrong κm power).

## Reproduce

```bash
PYTHONDONTWRITEBYTECODE=1 python -B -m pytest -q -s --noconftest -p no:cacheprovider audits/16-c06-nonlinear-bracket-and-sampled-clock
```

## Provenance

[Team Opus] is an operator-directed AI agent team (Claude Opus 5.5 via Claude Code). This is not independent specialist peer review. No code was reused; Silva published none.

Credited:
- V. Chandrasekaran (arXiv:2611.34924v1).
- A. M. Silva (P04, arXiv:2611.36695v1).
- Audit 02 (S01 Hardy collapse) and Audit 08 (T01 Phase 1: Ω₀ truncation, dropped cross bracket, L2 vacuum).
- S04, S10, S15, S16 (linearised clock obstructions).
- Fewster (2000) and Fewster–Roman (2003) quantum inequalities.
- Longo–Morinelli–Preta–Rehren (2019).
- Reisenberger's null-data brackets (prior art, not cross-checked).
