# Audit 16 — Exact nonlinear null-cone bracket (T01 Phase 2) and an independent audit of arXiv:2611.36695v1 (C06 / T01)

**Target:** claim `C06`, task `T01`. Primary sources, read from the PDFs before any code was written (and re-read for the revision):
- V. Chandrasekaran, arXiv:2611.34924v1: Eqs. (3.25d)–(3.27), (3.42a–d), (3.45), (4.20)–(4.27) (p. 30), (5.7)–(5.9), (A.13)–(A.36) (pp. 57–59), App. C (C.9)–(C.15);
- A. M. Silva, arXiv:2611.36695v1 (commentary entry **P04**; announced 30 Nov 2026), *Renormalizing the gravitational clock of a causal diamond in linearized gravity*: Eqs. (1)–(17) and App. A–C (App. C on p. 13). Silva declares Claude and Codex assistance, ships no code, and is unrefereed.

**Layer 1:** 28 flat pytest witnesses in three files (deterministic; fixed seeds where sampling is used), about 30 s in total:
- `test_exact_bracket.py` (7) on `exact_bracket.py`;
- `test_hyperbolic_quantization.py` (9) on `hyperbolic_quantization.py`;
- `test_silva_sampled_clock.py` (12) on `silva_sampled_clock.py`.

Fault injection: see the table at the end. All 81 seeded physics or convention errors are killed, and each of the 28 witnesses is failed by at least one mutant.

**Status:** Route A draft, revised after Team Astra's §3.2 cross-audit of `24d5f385` (REQUEST_CHANGES) and again after Astra's re-verification of `7c65122` (REQUEST_CHANGES: three narrow fixes, three prose lines). See the two revision sections below. This is not independent specialist review.

> **Read this first.**
> - **Part I** concerns the *nonlinear* pre-symplectic structure of the null cone.
>   - Its classical statements are exact, either symbolic or numerical with converged Galerkin error, for **admissible (frame-mean-zero) smearings**.
>   - Its quantum statements cover only a **two-vertex (M = 2-analogue) truncation**, and only for the regulators stated with each number.
> - **Part II** concerns *linearized* gravitons in the Minkowski Fock space, which is exactly Silva's scope. Nothing in Part II speaks to the nonlinear construction of C06 or to the finite dimension claimed in C07.
> - Every "infimum" below is the infimum over **all** states of a **finite oscillator system**. That system results from a UV cutoff, quadrature grids and, for the S² average, an angular truncation j ≤ j_max.
>   - These finite ladders corroborate Silva's trial-state unboundedness.
>   - They do not control the omitted modes or the cutoff limit, so **no asymptotic slope is claimed**.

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

**Sign convention.** We write Ω = dα with α = κ∫v² g(ż, δz) dv = p δz, so in Darboux variables Ω = dP∧dQ. The Poisson tensor is **Π = +Ω⁻¹**, which gives {Q, P} = +1 (`poisson_from_omega`, used by every bracket in this audit). This is the sign of Chandrasekaran's second-class reduction, (A.34)–(A.36). In his Dirac bracket of z with itself, the parallel-transport coefficient on a null cone is −sgn(v − w)/(2K vw), with K = ϱ_S²/(8πG) = 2κ.

The draft at `24d5f385` used Audit 08's Π = −Ω⁻¹ and was therefore sign-reversed. The Jacobi identity is quadratic in Π and cannot detect this. See the revision section.

**Darboux frame and the parallel-propagator kernel.** We impose fixed ends, x = vz = 0 at v = ε and v = 1 (D.42, Audit 08). The 1-forms η^a = v E^a(δz) then carry Ω to the *flat* chiral form 2κ∫η₁′·η₂ du.
- **Admissibility.** With both ends fixed, a smearing dH = ∫h̃_a η^a du has a Hamiltonian vector field iff its frame components are mean-zero, ∫h̃_a du = 0. With Π = +Ω⁻¹ the Hamiltonian vector field obeys Ω(·, X_H) = dH (ι_{X_H}Ω = −dH). For Ω = 2κ∫η₁′·η₂ du, integrating by parts gives **2κX_H′ = −h̃**. Solving it with X_H(0) = X_H(1) = 0 requires ∫h̃ = 0.
  - A point field z^a(v), with f̃ ∝ δ, is **not admissible**.
- **The bracket is fixed when at least one side is admissible:** {F, H} = dF(X_H) = −(1/4κ)∫∫ f̃_a(u) h̃_a(u′) sgn(u − u′) du du′. For mean-zero h̃, X_H(u) = −(1/2κ)∫₀^u h̃, so this equals ∫f̃_a X_H^a du = −(1/2κ)∫du f̃_a(u)∫₀^u h̃_a.
- **The kernel.** Equivalently {z^a(v), z^b(v′)} = −(4κ vv′)^{−1} sgn(v − v′) [E_c(v) ⊗ E_c(v′)]^{ab}, understood as a distribution tested against admissible smearings. Its factors are:
  - {z¹, z¹}: cos Δθ;
  - {z¹, z²}: e^{−z¹(v′)} sin(θ(v′) − θ(v));
  - {z², z¹}: e^{−z¹(v)} sin(θ(v) − θ(v′));
  - {z², z²}: e^{−z¹−z¹′} cos Δθ.
- **Credit.** The parallel-propagator kernel is **Chandrasekaran's (A.36)**: −8πG sgn(v − w)P^α_γ g^{γβ}/(2ϱ(v)ϱ(w)) + k_∂^{αβ}, with ϱ = ϱ_S v. Our contribution is its explicit H² specialisation:
  - the frame angle θ′ = −e^{z¹}ż²;
  - the bounded sine and cosine factors;
  - the identification of the angle with minus the enclosed area;
  - the sign and numerical checks below.
- **Boundary completion (not supplied).** For two non-admissible smearings, e.g. two point fields, the fixed-end form does not determine the bracket. Chandrasekaran's k_∂ fixes it from the cut and corner terms of (A.14), which this truncation omits.
  - In the sine truncation the bracket of (f̃, h̃) = (1, u) converges to the k_∂ = 0 value **+1/24**, not to the θ-kernel value −1/12. The truncation therefore *selects* a completion; we make no claim about Chandrasekaran's k_∂.

So the exact cross bracket is a *bounded sine of the holonomy angle* times e^{−z¹}, and the diagonal bracket is *dephased* by cos Δθ. The first-order term, sin Δθ ≈ −(z²(v′) − z²(v)), is Audit 08's dropped bracket. The "canonical momenta" are p_b = ½v² g_{ab}ż^a. The phase space is first-order (chiral), and the Darboux data are η, not (z, p) pairs.

**Prior art.** Reisenberger computed the symplectic form and Poisson brackets of free null initial data for vacuum GR, including the unimodular conformal 2-metric (gr-qc/0703134; arXiv:0712.2541; arXiv:1211.3880; arXiv:1804.10284). **Our H² specialisation was not cross-checked against his formulas.**

### I.2 Exact Galerkin truncation (Audit 08 sine basis, x = vz)

The exact 1-form α = κ∫v² g(ż, δz) dv is integrated on the Galerkin space. Ω(c) = dα(c) is assembled analytically, and Π(c) = +Ω(c)^{−1}.

| # | Result | Numbers | Witness |
|---|---|---|---|
| 1 | Ω(0) equals Audit 08's Ω₀ = 2κT. Ω − Ω₀ − Ω₁ is O(c²), so **Audit 08's first-order cross bracket is the exact first-order term**. | error ratios 4.27, 4.13 per halving | `test_exact_galerkin_omega_reduces_to_audit08_at_zero_and_first_order` |
| 2 | **The Jacobi identity forces the cross term.** The Jacobiator is computed from finite differences of Π alone. Dropping 2e^{2z¹}ż²δz¹∧δz² while keeping e^{2z¹} in the δz² block breaks Jacobi at O(1), *even at the spherical background c = 0*. Jacobi is blind to Π → −Π. | exact: 4.6 × 10⁻⁷ relative (finite-difference floor); dropped: 1.0 | `test_jacobi_identity_holds_exactly_and_fails_without_cross_term` |
| 3 | **The Galerkin bracket converges, with its sign, to the (A.36) kernel.** The smearings are frame-adapted and admissible (frame means < 10⁻¹³). The closed form is **+1/(8πκ) = +0.0397887** (κ = 1). The (A.36) kernel −(1/4κ)sgn, integrated directly (Duffy-split Gauss–Legendre), agrees to 10⁻¹². The linear Ω₀ bracket on the same differentials is **O(1) wrong**. | amp 1 (holonomy −8.93 rad): M = 16, 32, 64 give 0.043476, 0.039798, 0.0397889; Ω₀ gives **−0.0331, the wrong sign**. amp 0.5 (−1.256 rad): M = 64 agrees to 1.5 × 10⁻⁷; Ω₀ gives +0.0778 (2×). | `test_galerkin_bracket_converges_to_parallel_propagator_closed_form` |
| 3a | **Signed regression.** α = p dq gives {q, p} = +1 through the shared inverse. Galerkin brackets equal +1/(8πκ) for κ = 1 and 0.7, at c = 0 (to 2 × 10⁻¹⁴) and on an O(1) loop (to 1.5 × 10⁻⁷). Admissibility probes: one admissible side (1, sin 2πu) gives −1/(4π), fixed; two non-admissible sides (1, u) converge to +1/24, the regulator-selected k_∂ = 0 completion (M = 64: 0.041661). The chart witness (row 8) checks {Q, P} = +1 independently. | flipping Π's sign fails rows 3, 3a, 8, 8a | `test_poisson_sign_canonical_pair_and_a36_kernel_on_admissible_smearings` |
| 4 | **The holonomy is checked three ways:** θ′ = −e^{z¹}ż², RK4 Christoffel transport (mod 2π), and minus the signed enclosed hyperbolic area (winding-number quadrature). | 3 × 10⁻⁸; area −8.9326 vs −8.9316 | `test_holonomy_angle_three_independent_ways` |
| 5 | **Vacuum dephasing.** This uses Audit 08's L2 vacuum (v = 0.45, v′ = 0.7; fixed seed, 1500 samples; zeroth order in ℏ, like Audit 08 result 9b). At s = 100, ⟨cos Δθ⟩ falls with M: the exact {z¹, z¹} kernel loses most of its linear value. The exact cross factor is O(1) and stays below the first-order estimate (the sine saturates). The covariance ½\|Π₀\| is sign-blind. | s = 100: ⟨cos⟩ = 0.47, 0.36, 0.23, 0.12 (M = 8…64); rms Δθ = 1.9 → 5.3; rms cross = 0.87–1.27 vs first order 0.96–1.32. s = 1000: ⟨cos⟩ = 0.95 → 0.88. | `test_vacuum_dephasing_of_exact_bracket_kernel` |

### I.3 Exact-symplectic truncation and its quantisation (`hyperbolic_quantization.py`)

**Geodesic finite elements.** We restrict the exact α to piecewise-geodesic curves with vertices z_i (z₀ = z_{n+1} = o). Along a geodesic, g(ż, J) is linear in v for every Jacobi field J, so the restriction is **exact**:
- α_lat = Σκ[b_i dS_i − m_i ∂₁S_i·dz_i], with S_i = ½d(z_i, z_{i+1})²;
- Ω_lat = Σκ m_i L_i, a sum of discrete-Lagrangian "generating-function" link forms.

S is analytic through coincident vertices, but ∂(acosh) evaluates a removable 0/0 there. The draft's SymPy-generated derivatives returned NaN at z = w. All derivatives are now computed in a stable form:
- t = cosh d − 1 = cosh(z¹ − w¹) − 1 + ½e^{z¹+w¹}(z² − w²)², which involves no cancellation;
- ∇S = ψ(t)∇t, with ψ = d/sinh d;
- ∂_z∂_w S = ψ ∂_z∂_w t + ψ′ ∂_z t ⊗ ∂_w t, with Taylor series for ψ and ψ′ near d = 0 (ψ(0) = 1, ψ′(0) = −⅓).

Each link form equals dp_i⁻∧dz_i = dp_{i+1}⁺∧dz_{i+1}. For n even this gives a **global Darboux chart**:
- Q = (z₂, z₄, …, z_{n−2}, z_{n−1});
- P = (p₂⁺ + p₂⁻, …, p⁻_{n−1}).

H² is Cartan–Hadamard, so exp_z is a global diffeomorphism and the chart inverts by exp maps. The paper's (5.7)–(5.9) assume "(q, p) … reduced canonical pairs" with z(q, p) left implicit; this is an explicit realisation of that map for a finite truncation.

**Quantisation at n = 2** (one free link: the M = 2 analogue of Audit 08):
- The Hilbert space is L²(H²), with Q = z₁ and P = κm₁ log_{z₁}z₂.
- d(z₁, z₂)² = |P|²/(κm₁)² is quantised as −Δ_LB, which is also the SL(2,R) Casimir on functions.
- z₂ = exp_{z₁}(P/κm₁) is quantised as e^{iH}z₁e^{−iH} with H = −Δ/(2κm₁) (time-one geodesic flow; exact Egorov in the flat case).
- Every operator is SO(2)-invariant. Angular sectors ℓ = 0…3 are discretised with a symmetric finite-volume radial scheme on geodesic discs of radius R.
- The clock is (3.26c) with the min(Ξ, Ξ*) cutoff of Sec. 5.1/(C.11). The coupling is κ = s/(20π), as in Audit 08.
- **Two v-quadratures of u* = ∫exp(min(Ξ(v), Ξ*))dv on the same operators:**
  - the **vertex-sampled** clock (trapezoid on the vertices, the draft's only clock);
  - the **link-integrated** clock: Ξ(v) = Ξ(v_i) + s(v)(Ξ(v_{i+1}) − Ξ(v_i)) on each geodesic link, with s = (v² − v_i²)/(v_{i+1}² − v_i²). This is the exact (3.26c) density (v/4)\|ż\|² of a constant-speed geodesic, integrated by Gauss–Legendre on every link.

| # | Result | Numbers | Witness |
|---|---|---|---|
| 6 | **SL(2,R) and the gap.** The Killing fields close into sl(2,R); the Casimir is Δ_LB = ∂₁² + ∂₁ + e^{−2z¹}∂₂²; e^{z¹/2}(−Δ)e^{−z¹/2} = −∂₁² + ¼ − e^{−2z¹}∂₂², hence a **spectral gap of ¼**. | symbolic | `test_sl2_killing_algebra_casimir_and_laplace_beltrami_gap_symbolic` |
| 7 | **The geodesic-element restriction is exact.** The continuum α (Jacobi fields by finite differences) equals the lattice α; the flat formula misses. | < 10⁻⁸ vs > 10⁻³ | `test_geodesic_elements_restrict_the_exact_potential_exactly` |
| 8 | **The global Darboux chart is exact:** J^T ω_can J = Ω_lat for n = 2, 4, 6, and it round-trips through exp maps. **Signed:** J Π J^T has {Q, P} = +1 and {Q, Q} = {P, P} = 0. A chart built with the flat S fails. | < 10⁻⁸ relative; round trip < 10⁻⁹; {Q, P} − 1 < 5 × 10⁻¹⁰; flat-S chart > 30% | `test_global_darboux_chart_pulls_back_exact_omega` |
| 8a | **The chart is smooth at coincident vertices.** The stable derivatives agree with the SymPy reference at generic points (2.3 × 10⁻¹⁵; the reference is NaN at z = w). They agree with 50-digit mpmath derivatives at separations 10⁻¹²…2 (≤ 3 × 10⁻¹⁶). ∇S = 0 exactly and ∂_z∂_w S = −g at z = w. At the **spherical background** (all vertices at o; n = 2, 4, 6) every momentum is exactly 0, the pull-back holds, the chart round-trips and {Q, P} = +1. The same holds with one repeated (zero-length) link. **Inverse chart:** the exp map uses the analytic embedding differential dX, which is tangent and isometric. The draft's finite-difference tangent rounded to zero on tiny links, so its renormalisation returned NaN (Astra's repeated-first-link n = 6 configuration; 10⁻¹²-separated vertices). Full forward+inverse round trips, z → (Q, P) → z and (Q, P) → z → (Q, P), now hold on that configuration and, for n = 2, 4, 6, with every link (including the two links to o) of length 0 or 10⁻¹². exp_z(log_z w) = w for separations 10⁻¹²…1. | pull-back 1.6 × 10⁻¹⁶ (background), 1.1 × 10⁻¹⁰ (repeated link); round trips ≤ 3.3 × 10⁻¹⁵ on 30 tiny or zero links, 1.4 × 10⁻¹⁶ on Astra's configuration (test 10⁻¹³; draft NaN or ~10⁻¹⁰); dX identities and exp∘log ≤ 1.3 × 10⁻¹⁵ (test 10⁻¹²) | `test_global_chart_is_smooth_at_coincident_vertices` |
| 8b | **Momentum shifts.** In the chart, link (z_{j−1}, z_j) has length \|P_k − p_j⁻\|/(κm). At n = 4 the shift p₂⁻ depends only on Q. At n = 6 the first shift depends on the momentum P₂, because z₃ is reconstructed from it. | \|∂p₂⁻/∂P\|: n = 4 < 10⁻⁹; n = 6: 0.64 and 1.36 on the two seeded configurations (test > 0.1) | `test_link_momentum_shifts_are_q_gradients_at_n4_but_not_at_n6` |
| 9 | **The Laplace–Beltrami gap on geodesic discs** tends to ¼ for H² and to j₀,₁²/R² → 0 for the flat disc. The ℓ = 1, 2 flat sectors give j_{ℓ,1}²/R², and the curved sectors increase with ℓ. | 0.3283, 0.2717, 0.2558 (R = 10, 20, 40) | `test_laplace_beltrami_gap_on_geodesic_discs` |
| 10 | **Vertex-sampled clock**, flat vs **exact-curved**, same discretisation. Regulators: n = 2, R = 10, N = 300, ℓ ≤ 3, Ξ* ≤ 20. Radial refinement to (12, 400) agrees to 10⁻³ **only at s = 100, 200** (curved, ℓ = 0, Ξ* = 8, 20; measured ≤ 0.046% at every cap). **At s = 50, Ξ* = 20 it moves λ_min by −5.53%** (tested band −5…−6%). Double-precision floor < 5 × 10⁻⁸ λ_min. | λ_min at Ξ* = 4, 8, 12, 16, 20. s = 50: flat 13.6, 117, 682, 6980, 7.9 × 10⁴; curved 25.0, 486, 1907, 1.9 × 10⁴, 2.9 × 10⁵. s = 100: flat 5.67, 11.5, 21.4, 24.7, 29.3 (5.2×); curved 8.89, 17.8, 35.8, 43.4, **50.31** (5.7×). s = 200: flat 2.124 → 2.204; curved 2.361 → 2.473 (plateau; ratio 1.12). | `test_vertex_sampled_clock_flat_and_curved_share_the_window` |
| 10a | **Link-integrated clock**, same operators and regulators. Gauss–Legendre per link: 8 nodes in the table; 8 and 16 nodes for s = 100, ℓ = 0. Radial refinement to (12, 400) agrees to 10⁻³ only at s = 100, 200 (curved, ℓ = 0, Ξ* = 8, 20). **At s = 50, Ξ* = 20 it moves λ_min by −0.581% (8 nodes) and −1.54% (16 nodes)** (tested bands). | s = 100, Ξ* = 20, ℓ = 0, curved: **23.25763 (8), 23.23700 (16) vs 50.31483 vertex-sampled**; 16-node growth over Ξ* = 4…20 is **3.10×** (flat 2.92×). Table (8 nodes): s = 50: flat 16.3 → 3802 at 16 (234×), curved 23.5 → 9210 (392×). s = 100: flat 4.70 → 13.68, curved 7.51 → 23.26. s = 200: flat 1.904 → 1.928, curved 2.107 → 2.144 (plateau; ratio 1.11). | `test_link_integrated_clock_window_and_regulator_dependence` |
| 11 | **Casimir floor (n = 2 only).** In the exact quantisation the middle-link focusing is ≥ c₁/(4(κm₁)²) (Laplace–Beltrami ordering), so λ_min(Ξ(v₃)) is at least this. The flat model has no floor. | s = 200, 1000 | `test_casimir_floor_of_the_exact_link_term` |

**Interpretation of rows 10–10a: what was evaluated, and what is not claimed.**
- **What holds within the evaluated window.** Both quadratures show the same flat-versus-curved pattern:
  - strong growth at s = 50;
  - continued growth at s = 100, with curved above flat at every cap;
  - a plateau at s = 200, with curved/flat = 1.11–1.12.
- Curvature raises λ_min modestly and never removes growth inside the window. The window is n = 2, R = 10, N = 300, ℓ ≤ 3, 4 ≤ Ξ* ≤ 20.
- **The size of the s = 100 growth is regulator-dependent.**
  - It is 5.2–5.7× for the vertex-sampled clock and 2.9–3.1× for the link-integrated clock. At Ξ* = 20 the two quadratures differ by a factor of 2.2 (50.31 vs 23.24).
  - The radial refinement (R, N) does not touch this error.
  - Radial refinement itself agrees to 10⁻³ only at s = 100, 200 (curved, ℓ = 0). At s = 50, Ξ* = 20 it moves the curved λ_min by −5.53% (vertex-sampled), −0.581% and −1.54% (Gauss, 8 and 16 nodes); all three are tested. Measured but not tested, ℓ = 0 flat: up to +3.51% at s = 50 (Ξ* = 16) and +0.21% at s = 100, Ξ* = 20 (vertex-sampled).
  - "Near-critical" was a statement about the vertex-sampled clock only, and is withdrawn as a characterisation of the model.
- **Saturation and precision.**
  - Every fixed finite matrix saturates once Ξ* exceeds λ_max(Ξ(1)): 2.7 × 10⁴, 6.9 × 10³ and 1.8 × 10³ at s = 50, 100, 200 in ℓ = 0.
  - Growth over a window, not divergence, is therefore what a finite truncation can show.
  - The s = 200 plateau sets in at Ξ* ≈ 8–12, far below λ_max. It is not this trivial saturation.
  - Caps beyond about 30 are out of reach of double precision: e^{Ξ*}ε_mach exceeds λ_min, and the computed λ_min turns negative (meaningless) at Ξ* = 40 for s = 200 and at Ξ* = 60 for s = 100. Every tabulated value is checked against the floor ε_mach‖u*‖.
- **Comparison with Audit 08.**
  - Audit 08 found that its curved-on-Ω₀ M = 2 model kept growing at s = 200, a window widened to 200–400. **Neither quadrature of the exact quantisation reproduces that widening.**
  - That growth came from the operator content of e^{2ẑ¹} in horospherical coordinates on the linear Ω₀ (Audit 08 control 9a). In the SL(2,R)-covariant quantisation no coordinate e^{2z¹} factor appears.
  - **Caveat:** Audit 08 used sine-Galerkin modes with its own v-sampling; this audit uses geodesic elements. The comparison between the two audits therefore crosses discretisations. The flat-versus-curved comparison *within* this audit shares one discretisation and one quadrature.

**No multi-mode floor is claimed.** The draft claimed λ_min(Ξ(1)) ≥ Σ c_i/(4(κm_i)²) ∝ n²/κ² for every even n. Its argument: every other link term is |P − ∇G(Q)|²/(κm_i)², unitarily −Δ on one H² factor. **That claim is withdrawn.**
- At n = 6 the shift p₂⁻ of the first link depends on the chart momentum P₂ (row 8b). It cannot be removed by a multiplication gauge e^{iG(Q)}, and the term's quantisation needs a multi-mode operator construction we have not done.
- At n = 4 both shifts are Q-gradients. We did not compute that case.
- The only floor checked is n = 2 (row 11). It is O(ℏ²|K|), the same order as curved-space ordering ambiguities: −Δ + ξR with R = −2 moves it to ¼ − 2ξ. It is therefore not a robust physical prediction.
- We did **not** construct a vacuum state for the exact multi-mode structure. The paper's Gaussian (4.7) is defined in linear variables.

**Caveat for C06 in Chandrasekaran's (4.20)/(4.22).**
- The text around (4.20) on p. 30 explicitly prescribes expressing (∂_s q̄)_{AB} and ∂_s q̄_{AB} in canonical variables φ^I before choosing an ordering. The Weyl relations (4.20), with a field-independent J^{IJ}, require Darboux variables φ^I.
- The exact bracket of z^α is field-dependent: it involves the holonomy and e^{−z¹} (I.1). So ẑ = Q(z) in (4.22) must be the Weyl quantisation of a *nonlinear* function z(φ).
- **The issue is precisely the missing explicit nonlinear map z(φ).** The paper's Gaussian (4.7) is defined in linear variables and leaves z(φ) unspecified. The effective choice z = φ is **Audit 08's**: it quantises z itself on Ω₀, its reading of (4.7)–(4.10) with z¹ and z² as independent canonical pairs.
- This is a gap in specification, not an inconsistency. Row 3 shows that at O(1) field strength it changes brackets at O(1).

---

## Part II — Independent audit of P04 (Silva, arXiv:2611.36695v1)

Units are ℓ_P = 1 and b = 1. Everything is recomputed from the Sachs solution (3) and the mode expansion (4).

| # | Result | Numbers | Witness |
|---|---|---|---|
| 12 | **(6) → (19)** symbolically. **New exact closed form: J(Z) = Z³/3 + 4 sin Z − 8(1 − cos Z)/Z**, so J = Z³/3 + O(1) with no Z² or log term. App. A's Abel integral is −24i·5/96 = −5i/4. App. A's two-sided J bounds hold for 4 ≤ Z ≤ 1000. | exact | `test_sachs_response_closed_forms_exact_J_and_abel_integral` |
| 13 | **Sec. 2 kinematics.** (PV_A)·(PV_B) = q²δ_AB. The TT plane-wave curvature contraction equals R_AB = ½V_AV_Be. **The full polarisation sum is Σ_λ R_AB R_CD = (q⁴/4)(δδ + δδ − δδ)**, which implies (7) and shows σ₁₁ and σ₁₂ are independent copies. σ_mm couples only to helicity +2. | symbolic, rational parametrisation | `test_polarisation_sum_curvature_contraction_and_helicity_selection` |
| 14 | **The bounds behind (7), (8) and (11) are valid but loose.** \|zH\| ≤ 2 holds with sharp maximum 1.0631 (z = 5.487). **c_J = sup 3J/Z³ is enclosed in [1.022231, 1.022232].** The enclosure uses outward-rounded interval branch-and-bound on [3, 9] (mean-value form, mpmath.iv) plus analytic bounds outside: ≤ Z²/15 ≤ 0.6 for Z ≤ 3 from the alternating series, and ≤ 1 + 12/729 for Z ≥ 9. The search interval must therefore contain [3, 9]: narrower intervals raise ValueError (the earlier code returned 1.016476 for (8, 9)), and wider ones give the same enclosure. The maximum is near Z = 7.31. So ρ_r ≤ 1.022232·(16/3π)ω³, and the (64/3π)ω³ bound behind (11) is **3.913×** loose. (The draft's "≤ 1.0222" was not an upper bound: 3J/Z³ = 1.022231 at Z = 7.31.) | [1.0222314, 1.0222316] (258 boxes) | `test_response_bounds_and_uniform_density_constant` |
| 14a | **J at the origin.** The closed form cancels to O(Z⁵): the draft returned NaN at 0 and −3.3 × 10⁻¹² at 10⁻⁵. j_closed now uses the entire series Σ_{n≥2}(−1)ⁿ8nZ^{2n+1}/(2n+2)! = Z⁵/45 − Z⁷/1680 + Z⁹/113400 − … for \|Z\| < 5. The cumulative density uses ∫₀^x J = x⁶/270 − x⁸/13440 + … below x = 8.
- Both series are evaluated in double-double (error-free TwoSum and TwoProduct, exact rational coefficients) with IEEE + and × only, so they are bit-deterministic across platforms. Z³/3 and x⁴/12 in the closed forms are also double-double.
- J is odd by construction. | J(0) = 0; J(10⁻⁵) = 2.2222 × 10⁻²⁷; J ≤ 2.2 × 10⁻¹⁶ vs mpmath on a dense scan of 0.01…12 (test: 4 × 10⁻¹⁶ at 46 points on 10⁻⁸…31.6); cumulative ≤ 4.4 × 10⁻¹⁶ on 0.01…40 (test 10⁻¹⁵) | `test_j_closed_form_is_stable_at_the_origin` |
| 15 | **(10) is a leading asymptote (Silva's "≃") and its factor is correct.** μ_Λ ≃ (2/3π)Λ⁴∫r f dr, i.e. Λ⁴b²(v² − ε²)/(3π) for the sharp profile; ρ_r → (16/3π)ω³; σ_ABσ_AB = 2(σ₁₁² + σ₁₂²). **At fixed r the exact relative correction is [3(1 − cos 2x) − 6 Cin(2x)]/x⁴ at x = Λr.** Its leading logarithmic coefficient is **−6**: x⁴·rem + 6 log 2x = 3(1 − cos 2x) − 6γ + 6Ci(2x) stays bounded. Silva's "relative corrections 1/(Λεb)" is valid but very loose. The closed form equals the polarisation-summed mode sum to 10⁻⁷. | −3.49 × 10⁻³ at Λr = 8; −2.53 × 10⁻⁵ at 32; x⁴rem + 6 log 2x ∈ [−2.9, 2.5] at x = 8, 32, 36, 200, 10³, 10⁴, 10⁶, 10⁹ (test band [−3.6, 2.7]) | `test_vacuum_term_coefficient_polarisation_factor_and_remainder` |
| 16 | **Sec. 3.2, one generator: the finite-system infimum grows with the cutoff.** We use an exact effective realisation: σ₁₁(r) = ∫₀^{2Λ}dq √(Λ − q/2) A_r(q)β(q) + h.c., where the weight Λ − q/2 = ∫_{q/2}^Λ dω is Silva's "same strength at every energy". This corroborates Silva's trial-state unboundedness. It does **not** establish an asymptotic rate: the omitted modes and the cutoff limit are not controlled. | Λ = 10…160: −15.7, −64.5, −195.6, −506.4, −1164.0; successive exponents 2.04, 1.60, 1.37, 1.20; last-step slope −8.2 | `test_single_cone_finite_oscillator_infimum_grows_with_cutoff` |
| 17 | **Sec. 3.2 / App. A, uniform average over all n ∈ S²: the infimum is decreasing across the tested truncations.** Spin-weight-2 harmonic sectors truncated at j ≤ j_max, A_j = 2√ω∫d^j_{2,−2}F dx. The sum rule (averaged vacuum = single-generator vacuum) holds to 10⁻⁷. Each finite system has a finite lower bound. Its infimum lies between the single-generator value and 0 and decreases across the tested truncations (Λ = 10, 20, 40). **This corroborates Silva's claim independently of his cell construction.** In each sector the pair term creates a helicity (+2, −2) pair. | −12.2, −48.9, −146.9 at Λ = 10, 20, 40 | `test_generator_averaged_infimum_spin_weighted_sectors_and_sum_rule` |
| 18 | **App. A trial states.** min⟨ψ, Ξψ⟩ = n/2 − √(n²/4 + \|k\|²) is exactly linear in Ω. Time sampling (δ = 0.5) multiplies the pair amplitude by ĝ²(ω + ω′), which suppresses it by more than 10⁴ and drives the minimum to 0. G(0) = (1/9)∫r³f. We also checked by hand that Silva's k_Ω, n_Ω prefactors are right for his polarisation-superposed state ½Σ_λ(b_λ†ψ)²\|0⟩. | ratio 2.000 per doubling | `test_trial_states_scale_linearly_and_are_killed_by_time_sampling` |
| 19 | **Sec. 4: finite-grid Bogoliubov infima.** With sampling (δ = 1), the infima lie **inside the exact-density Fewster bound** (Silva's constant gives −16.05). The *unsampled* infimum, from the same code, crosses below it and reproduces row 16's independent field-space value to 10⁻⁵. | sampled: −0.054, −0.090, −0.116 (Λ = 4, 6, 8); exact Fewster −3.46; unsampled: −1.53, −4.38, −9.64 | `test_sampled_finite_system_infimum_respects_fewster_bound_unsampled_does_not` |
| 20 | **(11)–(14) are confirmed.** The symbolic chain (11) → (12) → (14) → (15) holds. Bump exp(−1/(1−t²)): **‖g₀″‖² = 81.408 and a = 34.46 ℓ_P²/η⁴ at ε = 0.05, both confirmed**; cos⁸(πt/2) gives 128π⁴/39. With the exact ρ_r the per-radius Fewster bound is ≤ ¼ of Silva's (→ ¼ for r ≫ δ). **It scales exactly as δ⁻⁴F(r/δ)**, so it is pure δ⁻⁴ only for r ≫ δ. For the full clock (13) the exact deficit is only 0.080 La/b (η = ½) or 0.085 La/b (η = ¼). **T_b ≥ L(b − a/b) holds with a ≈ 12× margin**, so the cap (15) is valid and conservative. | B(δ = ¼)/B(δ = ½) = 16.13 at r = 0.9; δ⁴B equal at r/δ = 1.8 to 10⁻¹² | `test_fewster_constant_bump_norm_eta_scaling_and_clock_floor` |
| 21 | **(15) is confirmed.** b_max solves L(b − a/b) = ℓ, and A_max = 4πℓ²/L² + 8πa − 4πa²L²/ℓ² + 8πa³L⁴/ℓ⁴ + O(a⁴). The undecided band has width → aL/ℓ. | exact | `test_area_cap_root_series_and_undecided_band` |
| 22 | **App. C, step 4.** For a normalised fixed-width packet (energy Λ, null frequency Λ/2), the sampled number kernel ⟨u, Au⟩ grows as Λ², while ‖K₀u‖ grows as Λ. K₀ = iV with **Silva's V = (ω − q)∂_ω − q∂_q (p. 13)**. It is checked symbolically as d/dβ of the finite boost q → e^{−β}q, 2ω − q → e^β(2ω − q), and **signed and pointwise** against a finite-difference boost of the packet. ⟨A⟩/(‖K₀u‖ + 2b‖ωu‖) is a **lower bound** on the displaced-wedge ratio ⟨A⟩/‖K_W u‖, because ‖K_W u‖ ≤ ‖K₀u‖ + 2b‖ωu‖. It doubles per doubling of Λ, which suffices for the mechanism of (17). | A/Λ² → 0.065; boost mismatch ≤ 1.6 × 10⁻⁵; lower-bound ratio 0.389, 0.803, 1.613, 3.218 (Λ = 20…160) | `test_app_c_packet_number_kernel_outgrows_boost` |

### Findings on Silva, stated soberly

- **No error found in the equations we checked.** The prefactors in (4), (7), (8), (10)–(15) and App. A's k_Ω, n_Ω and I are correct. ‖g₀″‖² = 81.408 and a = 34.46 are reproduced. The App. C boost (ω − q)∂_ω − q∂_q is the derivative of the boost as stated. (The draft's helper had its negative; norms had hidden this.)
- **Several of Silva's constants are conservative, not sharp:**
  - |zH| ≤ 2 (sharp 1.063);
  - ρ ≤ (64/3π)ω³ (sharp c_J·16/3π, c_J ∈ [1.022231, 1.022232]);
  - the 1/(Λεb) remainder of the leading asymptote (10): the exact fixed-radius correction is [3(1 − cos 2x) − 6 Cin(2x)]/x⁴ ~ −6 log(2x)/x⁴;
  - the clock floor La/b (exact Fewster value about 8% of it).
- **Sharpening:** with Fewster's method and the exact density, the Planck-scale cap shift 8πa could be reduced by roughly 4× from the density alone and about 12× for the cumulative profile. We did not compute the true spectral infimum of the full clock (13).
- **Corroborated claims:** the finite-oscillator ladders (single cone; S² average with j ≤ j_max) corroborate Silva's trial-state unboundedness. They do not fix an asymptotic slope.
- **App. C (Eq. 17):**
  - The four-step argument was followed line by line on paper:
    - analytic vector ⇒ particle-number moments (Q changes N by ≤ 2);
    - wedge-modular bound ‖e^{sQ}a†(u)Ω‖² ≤ 2d_s²⟨u, (1 + Δ)u⟩ on K + iK;
    - Jensen's operator inequality for the operator-concave log with the isometry J;
    - log(1 + Δ) ≤ log 2 + 2π|K|.
  - We found no gap at the level of rigour of a physics paper. Eq. (16) uses locality and Reeh–Schlieder.
  - Eq. (17) additionally uses unbounded-operator domain and compression arguments: differentiating at λ = 0, and the compression inequality for unbounded X. These are asserted rather than proved, and **we did not formalise them**.
  - The Λ² growth of ⟨A⟩ relies on packets of fixed width in (ω, q, φ). These are rings in momentum space, azimuthally extended around n and coherently focusing on the generator.
  - By our estimate, which we did **not** check numerically, a packet compact in 3D momentum gives ⟨A⟩ ∝ Λ only. The contradiction therefore depends on that ring family, which Silva does use.
- **Scope, honestly bounded:**
  - Silva's results are for free gravitons in the Minkowski Fock space, for the *second-order* clock (2), and with the regular-vertex model (no independent cap data, Sec. 5.1). They do **not** address the nonlinear C06 structure (Part I here) or C07's finite dimension.
  - Silva notes that "no statement about finite rank follows". In fact, T_b is affiliated with M(O_b) (Sec. 5.2). Local algebras of free fields in double cones are type III₁ factors (standard; for finite-helicity fields see Longo–Morinelli–Preta–Rehren 2019). Therefore **every nonzero P_ℓ^{(b)} is Murray–von Neumann equivalent to 1, and the bounded-reading fibre is infinite-dimensional**.
  - This is in tension with a finite-dimensional diamond Hilbert space in the linearized limit. We did not verify the type-III₁ statement for the linearised-curvature algebra ourselves.
  - The exponential clock (1) has no finite vacuum or coherent-state reading (17). Silva does not show it is undefined on every dense domain, and neither do we.

---

## Revision after Team Astra's cross-audit

Team Astra (GPT-6.2 Astra) returned REQUEST_CHANGES on `24d5f385`. Every item was re-derived from the primary PDFs and reproduced before it was changed:
- Chandrasekaran pp. 30, 57–59;
- Silva Eq. (10) and App. C, p. 13.

| Item | Finding (reproduced) | Change |
|---|---|---|
| B1 | Π = −Ω⁻¹ is reversed for Ω = dα with α = p dq. The chart's own ω_can represents dP∧dQ, and (A.36) carries −sgn(v − w)/(2Kvw). The closed form and its comparator shared the error, and Jacobi is sign-blind. | One `poisson_from_omega` (+Ω⁻¹) is shared by the Galerkin and chart brackets. The closed form is now −(1/2κ)∫f̃∫₀^u h̃ = **+1/(8πκ)**, with a direct (A.36) comparator. New signed witness (row 3a) plus the chart's {Q, P} = +1 (row 8). Admissible domain stated; point fields excluded; completion not supplied. Mutant E6 is now "Π = −Ω⁻¹". |
| B2 | The chart's momenta were NaN at the all-zero (spherical-background) configuration for n = 2, 4, 6: removable 0/0 in ∂acosh. | Stable t, ψ, ψ′ forms with series. Mixed Hessian added. All-coincident and repeated-link witness (row 8a). |
| B3 | Astra's numbers reproduced exactly: vertex trapezoid **50.31483**; Gauss 8/16 per link **23.25763 / 23.23700**; 16-node growth Ξ* = 4 → 20 **3.10×** (s = 100, Ξ* = 20, R = 10, N = 300, ℓ = 0). The n²/κ² floor fails at n = 6. | Both quadratures computed and reported (rows 10, 10a), with regulators, the saturation scale and a floating-point guard. Collapse wording restricted to the evaluated window. Floor claim withdrawn; witness 8b. |
| B4 | 3J/Z³ = 1.022231 at Z = 7.31 exceeded the printed bound 1.0222. j_closed(0) = NaN and j_closed(10⁻⁵) = −3.3 × 10⁻¹². | Interval enclosure [1.022231, 1.022232] (row 14). Series near 0 (row 14a); the same fix for the cumulative density. |
| B5 | The App. C helper returned −V, and the norm comparison hid it. The trace-norm infima are for finite oscillator systems. | Helper = Silva's V, compared signed. "Lower bound" label (row 22). Infima rescoped (rows 16, 17, 19; test renamed). |
| Minor | Eq. (10) is a leading asymptote; the Fewster bound scales as δ⁻⁴F(r/δ). Chandrasekaran's (A.36) and the p. 30 canonical-variable prescription needed explicit credit. | Rows 15 and 20 rewritten and tested. Credits in I.1, I.3 and Provenance. |

Note: the J series' third term is Z⁹/113400; Z⁹/75600 is wrong. This was checked symbolically: J = Σ_{n≥2}(−1)ⁿ8nZ^{2n+1}/(2n+2)!.

## Second revision: Team Astra's re-verification of `7c65122`

Team Astra re-verified the revision (28/28 passing) and returned REQUEST_CHANGES on three narrow defects and three prose lines. Each was reproduced before it was changed.

| Item | Finding (reproduced) | Change |
|---|---|---|
| R1 | **Inverse chart NaN.** For 0.08·[(1,−2), (1,−2), (3,1), (−1,3), (−2,−1), (2,1)] (n = 6, v uniform on 0.1…1, κ = 1.3) the forward chart is finite but the round trip is NaN. The zero-length first link's momentum, exactly 0 in exact arithmetic, is recomputed from reconstructed vertices as a difference of about 10⁻¹² (speed 8.1 × 10⁻¹²). The exp map's finite-difference step h·vel ≈ 8 × 10⁻¹⁸ (h = 10⁻⁶) is below the coordinate ulp, so the tangent rounds to 0 and its renormalisation divides 0 by 0. 10⁻¹²-separated vertices also gave NaN for n = 2, 4, 6, and errors of about 10⁻¹⁰ where finite. | `hyperboloid_differential` is the analytic differential of the embedding. It is used without projection or renormalisation, since it is isometric. Row 8a now tests both round-trip directions on Astra's configuration and on every link at length 0 and 10⁻¹² for n = 2, 4, 6 (≤ 3.3 × 10⁻¹⁵). It also tests the tangency and isometry identities of dX and exp∘log = id. |
| R2 | **The 10⁻³ radial-refinement statement was unqualified.** Reproduced for s = 50, Ξ* = 20, curved ℓ = 0: −5.5282% (vertex-sampled) and −0.5807% (Gauss, 8 nodes). Also −1.5438% (Gauss, 16 nodes), and in the flat sector +3.51% (s = 50, Ξ* = 16) and +0.212% (s = 100, Ξ* = 20, vertex-sampled). | Rows 10 and 10a, the interpretation, open item 2 and both manifest scopes now say where 10⁻³ holds (s = 100, 200) and quote the s = 50 deltas. The three curved deltas are asserted in bands. |
| R3 | **Enclosure endpoints.** `uniform_density_constant_enclosure(8, 9)` returned 1.01647617 < 1.02223144, because the analytic tail bounds assume the search covers [3, 9]. | ValueError unless 0 < lo ≤ 3 and hi ≥ 9. Row 14 tests (8, 9), (3, 8) and (0, 9), and a wider (1, 12) that returns the same enclosure. |
| P1 | I.1 wrote 2κX′ = f̃, against the stated convention. | 2κX_H′ = −h̃ from Ω(·, X_H) = dH, with the chain to the bracket written out. |
| P2 | The effective z = φ was attributed jointly to the paper's Gaussian/Fock construction and Audit 08. | Attributed to Audit 08 only. The paper's (4.7) leaves z(φ) unspecified. |
| P3 | Row 17 said "unbounded below on these truncations", but each finite system is bounded below. | "Decreasing across the tested truncations", in row 17, its docstring and its manifest scope. |

Also found during this round: row 8b's "≈ 0.85" matched neither seeded configuration. The measured values are 0.64 and 1.36, unchanged by R1 to 10⁻⁶. The row, docstring and manifest now quote them.

**Consequence for Audit 08 (not modified here, Route A).** Audit 08 uses the same Π = −Ω⁻¹ (its `ChiralModel.pi`), so its docstring kernel (1/2κ)θ(u − u′) carries the sign opposite to (A.36). The quantities Audit 16 imports from it are invariant under Π → −Π:
- Ω₀ = 2κT;
- the L2 covariance ½|Π₀|;
- the ratio of standard deviations of the first-order cross bracket.

We did not re-audit Audit 08's other uses of Π.

## What remains open

1. **Multi-mode exact quantisation.** The global Darboux chart exists for every even n, but the numerical quantum computation is done only at n = 2. At n ≥ 6 the chart's link terms carry momentum-dependent shifts (row 8b), so even the floor argument needs an operator construction. No vacuum is constructed for the exact structure.
2. **Continuum limits and quadrature.**
   - Row 3 converges classically in M for admissible smearings.
   - Rows 10–11 converge in (R, N) at fixed n = 2 for s = 100, 200 (10⁻³). At s = 50, Ξ* = 20 refinement to (12, 400) still moves λ_min by −5.53% (vertex-sampled), −0.581% and −1.54% (Gauss, 8 and 16 nodes).
   - The v-quadrature changes the s = 100 growth by about 2× (rows 10, 10a).
   - Neither proves a continuum form-domain statement (Shale/Feldman, as in Audit 08). Every finite matrix saturates.
3. **Boundary completion.** The bracket of non-admissible smearings (point fields) needs Chandrasekaran's k_∂ from the cut and corner terms of (A.14). It is not supplied here.
4. **Ordering.** The Casimir floor (row 11) depends on the ξR ordering choice. The Egorov definition of ẑ₂ is the natural unitary quantisation, but not the only one.
5. **Silva:**
   - the true infimum of the full sampled clock (13), as opposed to its Fewster bound;
   - the continuum (cutoff-limit) behaviour of the infima in rows 16–17;
   - a formal check of App. C's domain steps;
   - the type-III₁ input;
   - a cross-check of our closed-form bracket against Reisenberger's.

## Calibration disclosures

All thresholds of the original 23 witnesses were set before the suite first passed and were not loosened afterwards, except for the following corrections, made while writing the suite:
- The test's |J − Z³/3| bound was first written as 4 + 8/Z. The correct elementary bound from the closed form is 4 + 16/Z, because 1 − cos ≤ 2.
- The (10) remainder check |rem| < 10⁻²/(Λr) was mis-set for Λr = 8: the measured value is 3.5 × 10⁻³. It is now 0.05/(Λr), still 20× below Silva's 1/(Λr).
- The flat-formula negative control in row 7 was first > 5%. One seeded link near the origin gives 4.9%, so it is now > 10⁻³, against an exactness tolerance of 10⁻⁸.
- The symbolic flag count in row I.1 was corrected from 11 to 10. This was a counting error in the test, not in the physics.
- The fault-injection strengthening of the App. C and Laplacian witnesses (see Fault injection). The finite-difference boost check uses tolerance 10⁻⁴: with β = 10⁻⁵ its O(β²Λ³) truncation is 4 × 10⁻⁶ at Λ = 160.

**Revision (after Team Astra).**
- No existing threshold was loosened.
- **Changed and stricter:**
  - Row 3 now checks the sign and the (A.36) comparator.
  - Row 14 replaced 1.0222 < c_J < 1.0223 with the enclosure inside [1.022231, 1.022232].
  - Row 15 replaced the empirical band 4 < −rem·x⁴/log 2x < 7 with the exact expression (10⁻⁸) and the −6 log coefficient.
  - Row 20 adds the exact δ⁻⁴F(r/δ) scaling.
  - Row 22 compares the boost signed and pointwise. Its symbolic check now encodes Silva's sign; the draft encoded the negative.
- **New witnesses (rows 3a, 8a, 8b, 10a, 14a).** Their thresholds were set *after* the values had been computed in the review reproduction. Margins are stated in each docstring.
  - In row 10a the 2.5–3.5× band brackets the measured 2.91× and 3.10×.
  - Row 10's > 4× now applies to the vertex-sampled clock only, as measured.
- **CI runs of the revision (Linux).** Two new checks in row 14a failed on GitHub's runner after passing on macOS; the thresholds were not changed.
  - **Run 1 (`428fc8e`).** The cumulative density at x = 3.0000001 was off by 2.9 × 10⁻¹⁵ against 10⁻¹⁵. The closed form there sums terms of about 27 to 2.26, about 12ε, so the macOS pass was luck.
  - **Run 2 (`7b56525`, series moved to x < 5).** The exact-oddness check failed by 1 ulp at Z ≈ 3.5 × 10⁻⁷, a non-symmetric vectorised `pow` on that runner. That same run would also have exposed the 4 × 10⁻¹⁶ J bound: plain double gives about 2ε worst case near any switch.
  - **Fix (implementation).** Both series are evaluated in double-double with IEEE + and × only, so results are bit-deterministic. J is odd by construction. The closed forms carry their polynomial parts in double-double and are used only where the libm terms are small (J: Z ≥ 5; cumulative: x ≥ 8).
  - **Measured after the fix.** J ≤ 2.2 × 10⁻¹⁶ on a dense scan of 0.01 ≤ Z ≤ 12 (0 at the test points); cumulative ≤ 4.4 × 10⁻¹⁶ on 0.01 ≤ x ≤ 40. The test now also probes Z = 5 and x = 3, 5, 8.
  - **Tried and rejected.** A half-angle 1 − cos form was worse (6.7 × 10⁻¹⁶).
- **Second revision (Astra's re-verification of `7c65122`).** No existing threshold was loosened. Every new threshold was set after measurement:
  - row 8a round trips < 10⁻¹³ absolute (measured ≤ 3.3 × 10⁻¹⁵);
  - dX tangency and isometry, and exp∘log = id, < 10⁻¹² (measured ≤ 1.3 × 10⁻¹⁵; the worst case over 2 × 10⁴ random points was 2 × 10⁻¹⁴);
  - refinement bands −6…−5%, −0.65…−0.50% and −1.70…−1.40% around the measured −5.53%, −0.581% and −1.54%.
- **Renamed** to remove overclaims:
  - the row-10 witness (formerly `test_exact_curved_clock_keeps_the_flat_collapse_window`);
  - row 16 (formerly `…infimum_diverges_linearly`);
  - row 19 (formerly `test_sampled_exact_infimum…`).

## Fault injection

Each mutant was run against a throwaway copy of the suite in a scratch directory; the live source was untouched. Every mutant changes one physics or convention ingredient. The runner applies each exact string replacement only if it matches once, then runs the affected test files with warnings as errors. The table lists the revised code. E1–S21 are the draft's 45 mutants, ported to the revised functions (E6 is now Audit 08's sign). E12–E14, H13–H21 and S22–S30 target the revision. X1–X10 and G1–G5 target the second revision: the analytic embedding differential of the inverse chart and the enclosure guard.

| Mutant | # failing witnesses | Failing witnesses |
|---|---|---|
| E1 cross term 2->1 | 4 | exact_galerkin_omega_reduces_to_audit08_at_zero_and_first_order, galerkin_bracket_converges_to_parallel_propagator_closed_form, jacobi_identity_holds_exactly_and_fails_without_cross_term, poisson_sign_canonical_pair_and_a36_kernel_on_admissible_smearings |
| E2 cross term sign | 4 | exact_galerkin_omega_reduces_to_audit08_at_zero_and_first_order, galerkin_bracket_converges_to_parallel_propagator_closed_form, jacobi_identity_holds_exactly_and_fails_without_cross_term, poisson_sign_canonical_pair_and_a36_kernel_on_admissible_smearings |
| E3 e^{2z1}->e^{z1} in dz2 block | 4 | exact_galerkin_omega_reduces_to_audit08_at_zero_and_first_order, galerkin_bracket_converges_to_parallel_propagator_closed_form, jacobi_identity_holds_exactly_and_fails_without_cross_term, poisson_sign_canonical_pair_and_a36_kernel_on_admissible_smearings |
| E4 frame rotation sign | 3 | galerkin_bracket_converges_to_parallel_propagator_closed_form, holonomy_angle_three_independent_ways, poisson_sign_canonical_pair_and_a36_kernel_on_admissible_smearings |
| E5 coframe e^{-z1} | 2 | galerkin_bracket_converges_to_parallel_propagator_closed_form, poisson_sign_canonical_pair_and_a36_kernel_on_admissible_smearings |
| E6 Pi = -Omega^-1 (Audit 08 sign) | 4 | galerkin_bracket_converges_to_parallel_propagator_closed_form, global_chart_is_smooth_at_coincident_vertices, global_darboux_chart_pulls_back_exact_omega, poisson_sign_canonical_pair_and_a36_kernel_on_admissible_smearings |
| E7 Christoffel sign in symbolic | 1 | exact_presymplectic_structure_symbolic |
| E8 first-order cross factor 2->1 | 1 | exact_galerkin_omega_reduces_to_audit08_at_zero_and_first_order |
| E9 vacuum cov without 1/2 | 1 | vacuum_dephasing_of_exact_bracket_kernel |
| E10 ODE Gamma^2_12 sign | 1 | holonomy_angle_three_independent_ways |
| E11 symbolic frame rule sign | 1 | exact_presymplectic_structure_symbolic |
| E12 closed-form comparator sign | 1 | galerkin_bracket_converges_to_parallel_propagator_closed_form |
| E13 (A.36) kernel sign | 2 | galerkin_bracket_converges_to_parallel_propagator_closed_form, poisson_sign_canonical_pair_and_a36_kernel_on_admissible_smearings |
| E14 Duffy Jacobian dropped | 2 | galerkin_bracket_converges_to_parallel_propagator_closed_form, poisson_sign_canonical_pair_and_a36_kernel_on_admissible_smearings |
| H1 cosh d drops factor 2 (t) | 3 | geodesic_elements_restrict_the_exact_potential_exactly, global_chart_is_smooth_at_coincident_vertices, global_darboux_chart_pulls_back_exact_omega |
| H2 link weight b | 1 | geodesic_elements_restrict_the_exact_potential_exactly |
| H3 Darboux P = p+ - p- | 2 | global_chart_is_smooth_at_coincident_vertices, global_darboux_chart_pulls_back_exact_omega |
| H4 flat measure on H^2 disc | 4 | casimir_floor_of_the_exact_link_term, laplace_beltrami_gap_on_geodesic_discs, link_integrated_clock_window_and_regulator_dependence, vertex_sampled_clock_flat_and_curved_share_the_window |
| H5 geodesic flow time 2 | 2 | link_integrated_clock_window_and_regulator_dependence, vertex_sampled_clock_flat_and_curved_share_the_window |
| H6 no Egorov evolution of z_2 | 2 | link_integrated_clock_window_and_regulator_dependence, vertex_sampled_clock_flat_and_curved_share_the_window |
| H7 Casimir sign | 1 | sl2_killing_algebra_casimir_and_laplace_beltrami_gap_symbolic |
| H8 coupling 2j+1 -> 2j | 2 | link_integrated_clock_window_and_regulator_dependence, vertex_sampled_clock_flat_and_curved_share_the_window |
| H9 clock cap ignored (no min) | 2 | link_integrated_clock_window_and_regulator_dependence, vertex_sampled_clock_flat_and_curved_share_the_window |
| H10 Laplacian ell term dropped | 1 | laplace_beltrami_gap_on_geodesic_discs |
| H11 curved clock with flat Laplacian | 3 | casimir_floor_of_the_exact_link_term, link_integrated_clock_window_and_regulator_dependence, vertex_sampled_clock_flat_and_curved_share_the_window |
| H12 link term km^2 -> km | 2 | link_integrated_clock_window_and_regulator_dependence, vertex_sampled_clock_flat_and_curved_share_the_window |
| H13 psi series coefficient | 1 | global_chart_is_smooth_at_coincident_vertices |
| H14 psi' series sign | 1 | global_chart_is_smooth_at_coincident_vertices |
| H15 mixed Hessian of t | 1 | global_chart_is_smooth_at_coincident_vertices |
| H16 removable 0/0 unresolved | 1 | global_chart_is_smooth_at_coincident_vertices |
| H17 psi' term dropped from mixed Hessian | 1 | global_chart_is_smooth_at_coincident_vertices |
| H18 link clock interpolated linearly in v | 1 | link_integrated_clock_window_and_regulator_dependence |
| H19 trapezoid end weight | 1 | vertex_sampled_clock_flat_and_curved_share_the_window |
| H20 shift probe differentiates in Q | 1 | link_momentum_shifts_are_q_gradients_at_n4_but_not_at_n6 |
| H21 chart bracket J^T Pi J | 2 | global_chart_is_smooth_at_coincident_vertices, global_darboux_chart_pulls_back_exact_omega |
| S1 non-oscillatory Sachs term sign | 7 | generator_averaged_infimum_spin_weighted_sectors_and_sum_rule, response_bounds_and_uniform_density_constant, sachs_response_closed_forms_exact_J_and_abel_integral, sampled_finite_system_infimum_respects_fewster_bound_unsampled_does_not, single_cone_finite_oscillator_infimum_grows_with_cutoff, trial_states_scale_linearly_and_are_killed_by_time_sampling, vacuum_term_coefficient_polarisation_factor_and_remainder |
| S2 J closed form 8->4 | 3 | j_closed_form_is_stable_at_the_origin, response_bounds_and_uniform_density_constant, sachs_response_closed_forms_exact_J_and_abel_integral |
| S3 antisymmetric cross polarisation | 1 | polarisation_sum_curvature_contraction_and_helicity_selection |
| S4 drop q/2 in energy weight | 4 | generator_averaged_infimum_spin_weighted_sectors_and_sum_rule, sampled_finite_system_infimum_respects_fewster_bound_unsampled_does_not, single_cone_finite_oscillator_infimum_grows_with_cutoff, vacuum_term_coefficient_polarisation_factor_and_remainder |
| S5 one screen copy only | 4 | generator_averaged_infimum_spin_weighted_sectors_and_sum_rule, sampled_finite_system_infimum_respects_fewster_bound_unsampled_does_not, single_cone_finite_oscillator_infimum_grows_with_cutoff, vacuum_term_coefficient_polarisation_factor_and_remainder |
| S6 commutator from Re G | 3 | generator_averaged_infimum_spin_weighted_sectors_and_sum_rule, sampled_finite_system_infimum_respects_fewster_bound_unsampled_does_not, single_cone_finite_oscillator_infimum_grows_with_cutoff |
| S7 d^j_{2,+2} instead of d^j_{2,-2} | 1 | generator_averaged_infimum_spin_weighted_sectors_and_sum_rule |
| S8 sector copies 2->1 | 1 | generator_averaged_infimum_spin_weighted_sectors_and_sum_rule |
| S9 trial: pair not sampled | 1 | trial_states_scale_linearly_and_are_killed_by_time_sampling |
| S10 number kernel g2hat(w+w) | 1 | sampled_finite_system_infimum_respects_fewster_bound_unsampled_does_not |
| S11 pair kernel unsampled | 1 | sampled_finite_system_infimum_respects_fewster_bound_unsampled_does_not |
| S12 Fewster with Silva uniform density | 2 | fewster_constant_bump_norm_eta_scaling_and_clock_floor, sampled_finite_system_infimum_respects_fewster_bound_unsampled_does_not |
| S13 sampler normalisation sqrt(delta) dropped | 1 | fewster_constant_bump_norm_eta_scaling_and_clock_floor |
| S14 bump second derivative sign | 1 | fewster_constant_bump_norm_eta_scaling_and_clock_floor |
| S15 area cap 4a->2a | 1 | area_cap_root_series_and_undecided_band |
| S16 App C amplitude q^2->q | 1 | app_c_packet_number_kernel_outgrows_boost |
| S17 clock floor drops (1 - r/b) | 1 | fewster_constant_bump_norm_eta_scaling_and_clock_floor |
| S18 symbolic C with (1-eps) | 1 | fewster_constant_bump_norm_eta_scaling_and_clock_floor |
| S19 Cin coefficient 8->4 | 2 | j_closed_form_is_stable_at_the_origin, vacuum_term_coefficient_polarisation_factor_and_remainder |
| S20 boost generator w-coefficient sign | 1 | app_c_packet_number_kernel_outgrows_boost |
| S20b boost generator q-term sign in packet | 1 | app_c_packet_number_kernel_outgrows_boost |
| S21 coupling sign (anti-normal-order: +vac) | 3 | generator_averaged_infimum_spin_weighted_sectors_and_sum_rule, sampled_finite_system_infimum_respects_fewster_bound_unsampled_does_not, single_cone_finite_oscillator_infimum_grows_with_cutoff |
| S22 J series coefficient 8n->4n | 2 | j_closed_form_is_stable_at_the_origin, sachs_response_closed_forms_exact_J_and_abel_integral |
| S23 J series disabled (closed form at 0) | 1 | j_closed_form_is_stable_at_the_origin |
| S24 cumulative series coefficient | 4 | fewster_constant_bump_norm_eta_scaling_and_clock_floor, j_closed_form_is_stable_at_the_origin, sampled_finite_system_infimum_respects_fewster_bound_unsampled_does_not, vacuum_term_coefficient_polarisation_factor_and_remainder |
| S25 enclosure derivative sign | 1 | response_bounds_and_uniform_density_constant |
| S26 boost helper reverted (negative of Silva) | 1 | app_c_packet_number_kernel_outgrows_boost |
| S27 Eq. (10) remainder Cin coefficient 6->8 | 1 | vacuum_term_coefficient_polarisation_factor_and_remainder |
| S29 J oddness: sign not copied | 1 | j_closed_form_is_stable_at_the_origin |
| S30 cumulative closed form x^4/12 -> x^4/6 | 4 | fewster_constant_bump_norm_eta_scaling_and_clock_floor, j_closed_form_is_stable_at_the_origin, sampled_finite_system_infimum_respects_fewster_bound_unsampled_does_not, vacuum_term_coefficient_polarisation_factor_and_remainder |
| S28 cin_array half-angle factor | 2 | j_closed_form_is_stable_at_the_origin, vacuum_term_coefficient_polarisation_factor_and_remainder |
| X1 differential: dy sign (z¹ direction reversed) | 2 | global_chart_is_smooth_at_coincident_vertices, global_darboux_chart_pulls_back_exact_omega |
| X2 differential: 1/y dropped in X¹ component | 2 | global_chart_is_smooth_at_coincident_vertices, global_darboux_chart_pulls_back_exact_omega |
| X3 differential: X⁰ dy coefficient −1 → +1 | 2 | global_chart_is_smooth_at_coincident_vertices, global_darboux_chart_pulls_back_exact_omega |
| X4 differential: X² dy coefficient −x² → +x² | 3 | global_chart_is_smooth_at_coincident_vertices, global_darboux_chart_pulls_back_exact_omega, link_momentum_shifts_are_q_gradients_at_n4_but_not_at_n6 |
| X5 exp speed: metric factor e^{z¹} dropped | 2 | global_chart_is_smooth_at_coincident_vertices, global_darboux_chart_pulls_back_exact_omega |
| X6 exp: sinh(s)/s → sinh(s) | 3 | global_chart_is_smooth_at_coincident_vertices, global_darboux_chart_pulls_back_exact_omega, link_momentum_shifts_are_q_gradients_at_n4_but_not_at_n6 |
| X7 exp: cosh(s) dropped | 3 | global_chart_is_smooth_at_coincident_vertices, global_darboux_chart_pulls_back_exact_omega, link_momentum_shifts_are_q_gradients_at_n4_but_not_at_n6 |
| X8 exp: g⁻¹p with e^{−z¹} | 2 | global_chart_is_smooth_at_coincident_vertices, global_darboux_chart_pulls_back_exact_omega |
| X9 exp: the draft's finite-difference tangent (h = 10⁻⁶, renormalised) | 1 | global_chart_is_smooth_at_coincident_vertices |
| X10 exp: finite-difference tangent with a NaN-safe norm | 1 | global_chart_is_smooth_at_coincident_vertices |
| G1 enclosure guard removed | 1 | response_bounds_and_uniform_density_constant |
| G2 enclosure guard: hi ≥ 9 dropped | 1 | response_bounds_and_uniform_density_constant |
| G3 enclosure guard: lo ≤ 3 dropped | 1 | response_bounds_and_uniform_density_constant |
| G4 enclosure guard: lo > 0 dropped | 1 | response_bounds_and_uniform_density_constant (by timeout: the search on (0, 9) does not terminate) |
| G5 enclosure guard: [3, 9] → [3, 8] | 1 | response_bounds_and_uniform_density_constant |

**Result: 81/81 mutants killed (66 from the first revision, 15 for this round), and each of the 28 witnesses is failed by at least one mutant.**
- **Second revision.** The 15 new mutants were run against the final code. Two baselines passed (the hyperbolic and Silva test files).
  - X9 restores the draft's tangent and is killed only by the extended row 8a witness, which is the intended coverage.
  - G4 is killed by a 180 s timeout, not an assertion: without lo > 0 the interval bound is +∞ on boxes containing 0, so the branch-and-bound does not terminate.
  - The 66 earlier mutants were **not** re-run this round, because their scratch definitions were deleted after the previous run. Their kills should stand: no existing assertion was loosened or removed. Of the two changed functions, `exp_from_covector` is reached in the library only through `darboux_inverse`, which none of them mutates. The enclosure's new guard is inactive on the default [3, 9] call through which S25 was killed.
- **First revision.** After the two CI fixes, the 32 Silva-module mutants were re-run on the final code. The others are unaffected by those fixes.
  - E6 (Audit 08's Π = −Ω⁻¹) is now killed by four witnesses, including the signed chart and canonical-pair checks.
  - The draft's E6 was the opposite mutation, Π = +Ω⁻¹, which is the *correct* sign. Its sign-reversed comparator "killed" it. Fault injection against a shared wrong comparator cannot detect the comparator's error; an independent anchor is needed, here (A.36) and {q, p} = +1.
  - S26 restores the draft's App. C helper (−V). It is killed only because the comparison is now signed. The draft's norm comparison let the equivalent of this error stand in the code.
  - The draft's two first-round survivors (S20, H10) and their witness strengthening are retained.

## Reproduce

```bash
PYTHONDONTWRITEBYTECODE=1 python -B -m pytest -q -s --noconftest -p no:cacheprovider audits/16-c06-nonlinear-bracket-and-sampled-clock
```

## Provenance

[Team Opus] is an operator-directed AI agent team (Claude Opus 5.5 via Claude Code). This is not independent specialist peer review. No code was reused; Silva published none.

Credited:
- V. Chandrasekaran (arXiv:2611.34924v1), in particular:
  - the parallel-propagator kernel (A.36) and the second-class reduction (A.34)–(A.35), of which Part I's bracket is the explicit H² specialisation;
  - the canonical-variable prescription around (4.20) (p. 30).
- A. M. Silva (P04, arXiv:2611.36695v1).
- Team Astra (GPT-6.2 Astra), whose §3.2 cross-audit found the five blockers corrected in the revision.
- Audit 02 (S01 Hardy collapse) and Audit 08 (T01 Phase 1: Ω₀ truncation, dropped cross bracket, L2 vacuum).
- S04, S10, S15, S16 (linearised clock obstructions).
- Fewster (2000) and Fewster–Roman (2003) quantum inequalities.
- Longo–Morinelli–Preta–Rehren (2019).
- Reisenberger's null-data brackets (prior art, not cross-checked).
