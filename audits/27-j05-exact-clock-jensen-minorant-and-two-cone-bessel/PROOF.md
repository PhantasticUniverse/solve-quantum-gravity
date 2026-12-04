# Audit 27 (J05). Jensen minorant of the exact focusing clock, the two-cone Bessel clock, and two-tip optical clocks

**Junction J05 · C06 / C07, with C01 and C09 · T01 (T03 secondary).** This audit asks what the *exact* exponential clock adds to the quadratic-clock analysis of Mogni P05 and Audits 24–25. It has three parts.

- **Part I.** A Gibbs–Jensen lower bound turns the exact clock into a weighted quadratic minorant. The minorant's first symplectic ratio stays above a cut-independent positive floor, whereas the unweighted quadratic clock's ratio vanishes like 2π/T. The same bound holds on the full two-polarization H² phase space, where curvature strictly raises the transverse quadratic form. A uniform gap still does not give C06 and C07 together in finite-N oscillator models.
- **Part II.** This is an independent check of Venkateswaran's flat s-wave two-cone clock: the spectrum 8πj₁,ₙ, the Bogoliubov matrix, its non-Hilbert–Schmidt growth, and the vertex moment criterion for window observables.
- **Part III.** This independently reproduces the plane-wave Jacobian behind the two-tip clock non-uniqueness of the anonymous causal-diamond preprint and constructs a matched pair non-perturbatively. It also checks the algebra of Iizumi's nonlocal modular charge split in linearized gravity.

Every result is a statement about a stated model. None decides C06 or C07 for the four-dimensional quantum clock.

## Verdicts on the assignment's claims

| Assignment claim | Verdict | Where |
|---|---|---|
| u_* ≥ exp(H(p_λ) + ∫p_λΞ) | **Holds**, for every real Ξ, with equality exactly at the Gibbs density e^Ξ/∫e^Ξ. | I.1 |
| corner clock time ρ^∞ ≤ (1−ε)/(2(1−λ)) | **Holds only for half the transit time.** The full transit time τ_λ = (1−ε)/(1−λ) − (1−ε)²/(2−λ) always exceeds (1−ε)/(2(1−λ)), by (1−ε)(λ+2ε(1−λ))/(2(1−λ)(2−λ)). τ_λ/2 obeys the stated bound. | I.2 |
| ν_{p_λ} ≥ πε(1−λ)/(1−ε) > 0, cut-independent | **Holds** in Mogni's normalisation, via the sharper floor πε/τ_λ. The numerical plateau is 8–9 times above πε/τ_λ and 9.8–13.5 times above the brief's constant. | I.2–I.3 |
| unweighted ν₁ ~ 2π/T → 0 | **Holds**: ν₁T = 6.261 at T = 128 (40-mode Galerkin upper bound; 6.248 with 80 modes), and ν₂/ν₁ → 2. | I.3 |
| the minorant "blocks" Mogni's O(1/L) packets | **Holds for the minorant form**: q_λ ≥ e^{(1−λ)L}q₁/(1−ε) on the packets. It is a lower bound on log u_* with an entropy offset, not on the quadratic delay, and it does not contradict Mogni Thm. 6.1. | I.4 |
| H² two-polarization validity and curved enhancement | **Validity is immediate** (Jensen needs no positivity). The enhancement is quantified exactly: sinh²r/r² per unit precession, and a curvature mass ẋ_b²y² in the transverse Hessian. | I.5 |
| Fibonacci bound, collapse for N > ⌊Λ/c⌋, growing normal-ordered multiplicity | **Holds**, with closed endpoints. The growth needs infinitely many ν_k ≤ Λ/2 (angular degeneracy), not just a gap. | I.6 |
| ω_n = 8πj₁,ₙ with chirped J₀ modes | **Holds** (Galerkin to 1e-9; symbolic ODE and boundary condition). | II.1 |
| exact antisymmetry β_mn = −β_nm | **Fails as transcribed.** The source prints β_mn = −β̄_nm, and the overline is lost in plain-text extraction. The diagonal is purely imaginary and nonzero, and max\|β+βᵀ\| = 0.163. | II.2 |
| β ≈ −(i/2)(j_m j_n)^{-1/2} near the diagonal | **Holds in the wedge** (sup \|R\| on B₃₂ is 0.144). It is not uniform: \|R\| ≈ 0.33 on m = n². | II.2 |
| Σ_{m,n≤K}\|β\|² ≥ (ln K)²/(8π²), test vectors ~ ln N/(4π) | **Holds** for K ≤ 256 and N ≤ 32, with a thin margin for the first. | II.2 |
| vertex classification Λ², (4/3)L₁² log Λ, finite iff L₀ = L₁ = 0 | **Kernel asymptotics hold.** The variance laws follow by exact integration of the leading kernels; brute-force V(Λ) was not computed. | II.3 |
| two ordered windows have L₀ = 0, L₁ < 0; three can cancel both | **Holds**, with sign pattern (+, −, +). | II.3 |
| plane-wave Jacobian, nonzero on (0, 1), matched pair | **Holds.** The source's α₁, α₂, P(ε), R(ε) are reproduced exactly. The non-perturbative matched pair agrees to 1e-12 in (C_p, C_q) while A differs. | III.1 |
| nonlocal split (16πGR)^{-1}⟨P, Δ^{-1}P⟩, ∂₁⁴(1/r) = 24/d⁵, spacelike commutator | **The algebra holds** (symbolic, and spectral to 1e-16). The spectral P is traceless and divergence-free to 1e-12 of max\|P\|. The Hislop identification of the modular generator is **not verified**. | III.2 |

`scipy` is not in `requirements.txt` (the assignment says it is), so the suite uses numpy, mpmath and sympy only. J₀ and J₁ are implemented in the module and checked against mpmath to 5e-15.

## Sources, attribution and scope

| Source | What is used | Licence | Use here |
|---|---|---|---|
| Chandrasekaran, arXiv:2611.34924v2, Sec. 3.2, p. 17 ([PDF](https://arxiv.org/pdf/2611.34924v2#page=17)); identical in v1 | Clock (3.26c)–(3.28): u_* = ϱ_S∫_ε^1 e^{Ξ}dv, Ξ(v) = ⅛∫_ε^v s(∂_s q̄)^{AB}∂_s q̄_{AB} ds; footnote 10 (v1: footnote 8), (1−ε)√(A/4π) ≤ ū_* | arXiv | Definitions; inequality tested at second order in III.1 |
| Mogni P05, arXiv:2611.40520v1 | Packets (27)–(28), Thm. 6.1, readings (30)–(31), as reproduced in Audit 24 III.1 | arXiv | Normalisation q = ∫v\|∂_t h\|²dt, Ω = ∫v²(∂_t h g − ∂_t g h)dt |
| Audits 16, 22–25 | H² conventions and Ω (Audit 16 I.1), the J05 pincer (Audit 25), the free-clock trade-off (Audit 24 III.4–III.5) | MIT (this repository) | Conventions and composition; no code imported |
| D. Bhattacharjee, `anaxia-research/Quant-Grav` (one-polarization `Darboux.lean` slice) | Named in the assignment as the one-polarization reference | MIT | **Not read for this audit.** Part I.5 checks the geodesic slice independently. No code or text used. |
| B. Venkateswaran, Zenodo 10.5281/zenodo.24744281, "Exact Bessel Spectra and Vacuum Inequivalence of Focusing Clocks on Spherical Null Cones" (v1, 2 Dec 2026) | Definitions (1)–(8), (10)–(11); Thms. 3.1, 3.4–3.8; Sec. 8 numbers | CC-BY-4.0 | Part II.1–II.2, re-derived and recomputed |
| B. Venkateswaran, Zenodo 10.5281/zenodo.24744631, "Vertex Ultraviolet Divergences and Self-Adjoint Differential Geometric Observables on Null Cones" (v1.1) | Defs. 2.1–2.6, (7), (9); the classification and the two-window proposition | CC-BY-4.0 | Part II.3, kernel re-derived from Def. 2.2 |
| Anonymous (Evidence Press), Zenodo 10.5281/zenodo.24626767 (`ipitchford/causal-diamond`, v0.1.0-candidate) | Sec. 2 edge geometry, Sec. 5 clock definitions, Sec. 6 family and Prop. 5, App. A polynomials | CC0 (paper), MIT (code) | Part III.1, derived independently, constants compared at the end |
| M. Iizumi, Zenodo 10.5281/zenodo.24706813 (`miosync-masa/graviton-modular-reproduction`) | Thm. 4.1 split, (4.6), Cor. 5.1 commutator | MIT | Part III.2, algebra re-derived |

The external PDFs and LaTeX sources were read to fix definitions. No external code was run or copied. Every equation below is derived from those definitions. The Venkateswaran results are scoped by their author to a linear, flat, s-wave scalar at fixed corner area. The vertex paper is scoped to the Minkowski s-wave Fock representation. Neither is vacuum gravity. The plane-wave results are classical and at small amplitude, and the modular split is for free transverse-traceless linearized gravity.

## Conventions

Audit 16 (I.1) gives ¼(∂_v q̄)^{AB}δq̄_{AB} = ½g(ż, δz) on the curvature −1 plane. So (3.26c) is

  Ξ(v) = ¼∫_ε^v s\|ż(s)\|²_g ds,  u_*/ϱ_S = ∫_ε^1 e^{Ξ(v)} dv.

Ξ is nondecreasing, and shear at the inner cut ε feeds every later cut. Linearising, ∫_ε^1 Ξ dv = ¼∫ s(1−s)\|ż\|² ds is Mogni's corner weight v(1−v). Quadratic forms below use Mogni's normalisation q_W(h) = ∫vW(v)h'(v)²dv with Ω(h, g) = ∫v²(h'g − g'h)dv. The paper's forms are q_W/4 for the delay of u_*/ϱ_S, that is ϱ_S q_W/4 for the delay of u_* itself, and Audit 16's Ω carries κ = ϱ_S²/(16πG). Paper-normalised symplectic ratios are therefore ϱ_S/(4κ) times the ones quoted here. The first symplectic ratio of a pair (q, Ω) is ν₁ = inf (q(h)+q(g))/\|Ω(h, g)\| over compactly supported pairs. On a canonical pair this is the oscillator cost used in Audit 24 III.4. The depth coordinate is t = log((1−ε)/(1−v)), and a cut at v₀ has depth T = log((1−ε)/(1−v₀)).

## Part I. The exact-clock Jensen minorant

### I.1 Gibbs–Jensen identity

For any probability density p > 0 a.e. on [ε, 1] and any real measurable Ξ, Jensen's inequality for the convex exponential gives

  ∫e^Ξ = ∫p·e^{Ξ − log p} ≥ exp(∫p(Ξ − log p)) = exp(H(p) + ⟨Ξ⟩_p),

with equality iff Ξ − log p is p-a.e. constant, that is, iff p = e^Ξ/∫e^Ξ. This is the Donsker–Varadhan formula with uniform reference: log(u_*/ϱ_S) = sup_p [H(p) + ⟨Ξ⟩_p]. For p_λ(v) = λ(1−v)^{λ−1}/(1−ε)^λ (0 < λ ≤ 1), the variable s = (1−v)/(1−ε) is Beta(λ, 1). Then E log s = −1/λ, and

  H(p_λ) = log(1−ε) − log λ + 1 − 1/λ,  D_λ := log(1−ε) − H(p_λ) = 1/λ − 1 + log λ ≥ 0.

Fubini gives ⟨Ξ⟩_{p_λ} = ∫Ξ'(s)W_λ(s)ds = ¼∫ sW_λ(s)\|ż\|² ds with tail weight W_λ(s) = ∫_s^1 p_λ = ((1−s)/(1−ε))^λ. Hence, for every curve z,

  **log(u_*/(ϱ_S(1−ε))) ≥ ¼q_{W_λ}[z] − D_λ.**  (I.1)

*Witness* `test_jensen_entropy_bound_and_gibbs_equality`: mpmath entropies and tails (in the quantile coordinate), strict inequality for 18 random signed profiles, and Gibbs equality to 1e-10.

The offset D_λ matters. At λ = 1 the weight is Mogni's (up to 1/(1−ε)) and D₁ = 0. For λ < 1 the minorant is weaker than the baseline at small amplitude: D_{1/2} = 0.307. So (I.1) controls large readings of the exact clock, not the small quadratic delay.

### I.2 Transit time and a cut-independent floor

In the transit coordinate τ = ∫_ε^v ρ/a with ρ = v² and a = vW, the pair becomes q = ∫ρh_τ²dτ and Ω = ∫ρ(h_τg − g_τh)dτ. For W_λ,

  τ_λ := ∫_ε^1 v((1−ε)/(1−v))^λ dv = (1−ε)/(1−λ) − (1−ε)²/(2−λ) < (1−ε)/(1−λ),

which is finite for λ < 1. For Mogni's weight v(1−v), τ(v₀) = T − (v₀ − ε) → ∞.

**Theorem I.2.** For compactly supported h, g on (ε, v₀), with any v₀ ≤ 1,

  q_λ(h) + q_λ(g) ≥ (πε/τ_λ)\|Ω(h, g)\| > (πε(1−λ)/(1−ε))\|Ω(h, g)\|.

*Proof.* |Ω| ≤ ‖√ρh_τ‖‖√ρg‖ + ‖√ρg_τ‖‖√ρh‖. Since ρ ≤ 1, Poincaré on [0, τ(v₀)] with zero ends, and ρ ≥ ε², we have ‖√ρg‖ ≤ (τ(v₀)/π)‖g_τ‖ ≤ (τ(v₀)/(πε))‖√ρg_τ‖. So |Ω| ≤ (2τ(v₀)/(πε))√(q(h)q(g)), then apply AM–GM and τ(v₀) ≤ τ_λ. ∎

The assignment's "corner clock time ≤ (1−ε)/(2(1−λ))" is the bound for τ_λ/2. The exact identity τ_λ − (1−ε)/(2(1−λ)) = (1−ε)(λ + 2ε(1−λ))/(2(1−λ)(2−λ)) > 0 shows the bound fails for the full transit time.

*Witnesses* `test_transit_time_closed_form_and_brief_constants` (sympy integrals and the exact gap identity) and `test_floor_holds_on_random_pairs_at_every_cut` (90 random pairs at depths 0.5–20, without Galerkin).

### I.3 Decay versus plateau

A sine Galerkin space in τ with fixed ends gives the generalized eigenvalues ±iμ_k of Q^{-1/2}WQ^{-1/2}, with ratios ν_k = 2/μ_k. These are upper bounds that decrease to the true values. At ε = 0.2:

| weight | T = 16 | 32 | 64 | 128 | limit |
|---|---|---|---|---|---|
| Mogni v(1−v): ν₁T | 5.957 | 6.111 | 6.215 | 6.261 | → 2π (ν₂/ν₁ = 2.0003 at T = 128) |
| W_{1/4}: ν₁ | 7.9368 | 7.9367 | 7.9367 | 7.9367 | 7.936 (floor 0.896) |
| W_{1/2}: ν₁ | 4.5389 | 4.5366 | 4.5366 | 4.5366 | 4.535 (floor 0.535) |
| W_{3/4}: ν₁ | 1.9668 | 1.9238 | 1.9230 | 1.9230 | 1.921 (floor 0.234) |

The table uses 40 sine modes. The last column refines to 48–56 modes, which lowers ν₁ by less than 5e-3. The ladders are monotone in T, as domain monotonicity requires. In every case ν₁τ_λ ∈ (5, 2π). *Witnesses* `test_unweighted_ratio_vanishes_like_two_pi_over_cut` and `test_jensen_ratio_plateau_is_cut_independent`.

### I.4 Stretched packets and the exact clock

Take F = τ³(1−τ)³, h_L = F((t−L)/L) and g_L = F'((t−L)/L) on t ∈ [L, 2L]. Exact integrals give L(q₁(h_L)+q₁(g_L)) → ∫(F'²+F''²) = 9/154 and Ω → 2∫F'² = 1/385. These are Mogni's (28) constants, recomputed with sympy and with errors bounded by e^{−L}. In the depth coordinate the two weights differ by the factor e^{(1−λ)t}/(1−ε), which is at least e^{(1−λ)L}/(1−ε) on the packet, so

  q_λ(h_L)+q_λ(g_L) ≥ e^{(1−λ)L}(q₁(h_L)+q₁(g_L))/(1−ε) ≥ (πε/τ_λ)Ω(h_L, g_L).

So the vanishing-delay, fixed-pairing family has exponentially large minorant cost. On the radial geodesic r = αh_L (exact on H²), the exact clock first shows Mogni's vanishing quadratic delay: log u_* − log(1−ε) < 2e-5 at α = 0.3, L = 4. It then diverges: log u_* = 2402 at L = 12. The Jensen bound (I.1) stays below it throughout and itself exceeds 10³ at L = 24, where log u_* ≈ 4.3·10¹². There 1 − v drops below 10⁻¹⁶, so the clock uses 1 − v = (1−ε)e^{−t} directly; forming 1 − v in float64 cancels to zero. Holding the bound at a fixed reading forces α²Ω ≲ L e^{−(1−λ)L}. The exact clock is also checked against an independent fine grid in v (log u_* to 2e-7, ⟨Ξ⟩_p to 1e-5), and shallow packets (L = 0.5, 1, where v is far from 1) match a v-coordinate quadrature of q₁, q_λ and Ω to 1e-12. This agrees with Mogni's (30)–(31): the packets are penalised by the exact reading. It does not bear on Thm. 6.1, which concerns quadratic clocks. *Witness* `test_stretched_packets_vanishing_delay_versus_exact_divergence`.

### I.5 Full two-polarization H² phase space

In geodesic polar coordinates, \|ż\|² = ṙ² + sinh²r φ̇². Jensen needs no sign condition, so (I.1) holds on every curve. The geometric content is the size of the curved term.

- **Geodesic slice (φ̇ = 0).** Ξ is the flat one-polarization functional, exactly.
- **Precession.** On a circle r = r₀, φ = ω(s−ε), Ξ(v) = ⅛sinh²r₀ω²(v²−ε²), which is sinh²r₀/r₀² times the flat polar value. On any curve the excess over the flat polar functional is ¼∫s(sinh²r − r²)φ̇² ≥ 0. Speeds are checked to be invariant under a hyperboloid boost. For the precessing spiral, Ξ at each node comes from its own Gauss–Legendre rule on [ε, y]. Its endpoint matches an independent rule to 1e-12, and the profile matches a fine trapezoid to 1e-9.
- **Holonomy dephasing.** Relative to (e_r, e_φ), a parallel vector rotates at rate −cosh r φ̇ (RK4 transport of the Christoffel equations). Around the full circle it rotates by minus the enclosed area 2π(cosh r₀ − 1). The holonomy acts on brackets (Audit 16), while Ξ depends only on speed.
- **Curvature mass.** In Fermi coordinates along a geodesic, \|ż\|² = cosh²y ẋ² + ẏ², whose second variation is ẏ² + ẋ_b²y². In the parallel frame Ω stays the flat chiral form (Audit 16). So the minorant's Hessian at any radial background is q_λ + ∫vW_λẋ_b²y² ≥ q_λ. At ε = 0.2, λ = ½, ẋ_b = 0, 1, 2, 4 gives ν₁ = 4.540, 4.707, 5.139, 6.289.

*Witnesses* `test_h2_precessing_curves_isometry_holonomy_and_jensen` and `test_curvature_mass_raises_the_transverse_gap`.

### I.6 Synthesis with the J05 pincer at finite N

Let N modes have ratios ν_k ≥ c, and let M = ⌊Λ/c⌋. All windows are closed.

- **Unsubtracted**, Σν_k(2n_k+1) ≤ Λ. A state is a composition of an integer ≤ M into N odd parts. So the count at fixed N is at most Σ_{N'}(count) = Σ_{j=1}^{M} F_j = F_{M+2} − 1, with equality of the total when all ν_k = c. It is 0 for every N > M, and the bare vacuum sits exactly on the floor at Λ = Nc. C06 fails as N → ∞.
- **Normal-ordered**, Σ2ν_kn_k ≤ Λ. For Λ < 2c the window is the vacuum alone. For Λ ≥ 2c it has dimension at least 1 + #{k : ν_k ≤ Λ/2}. Degenerate families give N + 1, while ν_k = ck gives counts that stabilise (7 at Λ = 6c). This is Audit 24 III.4's criterion at finite N.
- **Composition with I.3.** The radial ratios of q_{1/2} grow linearly (4.54, 10.08, 15.54, …). The exact clock (3.27) is a product over generators with no angular gradient, so N_ang angular cells repeat the same radial ladder. The normal-ordered count at Λ = 2ν₁ + 0.1 is then 2, 3, 5, 9 for N_ang = 1, 2, 4, 8, and the unsubtracted window is empty. A uniform gap alone gives neither C06 (unsubtracted) nor C07 (normal-ordered). Angular coupling or a growing gap would be needed, matching Audit 25's requirement that a physical construction exit the pincer.

*Witness* `test_finite_n_fibonacci_collapse_and_normal_ordered_degeneracy`.

## Part II. The two-cone s-wave Bessel clock (Venkateswaran)

### II.1 Spectrum

With χ = ρφ and τ = ρ², the forms are Ω(a, b) = ∫(ab' − a'b)dρ = ∫τ(φ_a∂_τφ_b − φ_b∂_τφ_a)dτ and H = 8π∫τ∂_τφ_a∂_τφ_b dτ. Q(b) = Ω(s, b) = φ_b(1) − ∫φ_b dτ generates the shift s = ρ. On V₀ = Q⁻¹(0)/ℝs, H(ψ, φ) = Ω(ψ, μφ) for all ψ is equivalent to two conditions:

- (τφ')' + (μ/8π)(2τφ' + φ) = 0 in the bulk,
- 8πφ'(1) + μφ(1) = 0, the natural condition.

The Q-constraint is automatic. With μ = 8πia, φ = e^{−iaτ}J₀(aτ) solves the bulk equation exactly, and the boundary residual is −8πaJ₁(a)e^{−ia}. So a = j₁,ₙ and ω_n = 8πj₁,ₙ. The Klein–Gordon norm iΩ(b̄, b) = νJ₀(ν)² > 0 holds, with (π/2)N → 1.

A polynomial Galerkin computation in τ (Legendre basis, φ(0) = 0 fixing the shift, Q = 0 imposed by an SVD null space) reproduces j₁,ₙ for n ≤ 8 to relative error 1e-9 and stays at least 0.1 away from the Dirichlet values j₀,ₙ. The weak form fails at a = j₀,₂. *Witnesses* `test_bessel_modes_solve_the_clock_with_the_natural_condition` and `test_reduced_galerkin_spectrum_is_eight_pi_j1`.

### II.2 Transport and the Bogoliubov matrix

χ = F(t+r) − F(t−r) gives (Eχ)(ρ) = χ(1) − χ(1−ρ). Exact sympy checks on random rational polynomials give E² = 1, Es = s, Q∘E = −Q, Ω(Ef, Eg) = −Ω(f, g), and the boundary-plus-integral identity Ω(a, Eb) = −A(0)b(1) + 2∫A b' with A(s) = a(1−s). With β_mn = iΩ(a_m, Eb_n)/√(N_mN_n) and a_m = b̄_m, the anti-symplectic involution gives Ω(a_m, Eb_n) = conj Ω(a_n, Eb_m), hence

  **β_mn = −β̄_nm**: Re β is antisymmetric and Im β is symmetric.

The source prints exactly this (Thm. 3.4, last line, read on the rendered page). Without the bar the identity is false. For instance β₁₁ = −0.08135i, β₁₂ = 0.00942 − 0.05936i and β₂₁ = −0.00942 − 0.05936i, so max\|β + βᵀ\| = 0.163 over K = 256, while skew-Hermiticity holds to 1e-12. Strict antisymmetry would also force ⟨x, βx⟩ = 0 for real x, contradicting the source's Thm. 3.7. Both α and β agree to 1e-12 with an independent direct pairing on sampled E-data. The column identities Σ_m(\|α_mn\|² − \|β_mn\|²) = 1 have truncation residuals −9.8e-4, −2.5e-4, −6.4e-5 at m ≤ 64, 128, 256 for n = 1, falling fourfold per doubling.

**Asymptotics.** R_mn = 2i√(κλ)β_mn − 1 has sup over B_N = I_N × I_N, I_N = {N, …, ⌊N^{3/2}⌋}, equal to 0.238, 0.196, 0.168, 0.144 at N = 4, 8, 16, 32. On the line m = n², \|R\| rises from 0.31 to 0.332 for n ≤ 16, as the source reports, so the law is not uniform. With the computed δ_N:

- The test vector x is supported exactly on I_N, and its level is L_N = Σ_{n∈I_N} 1/n.
- Thm. 3.7's two-sided bound holds, and \|⟨x, βx⟩\|/(L_N/2π) = 0.758, 0.840, 0.895, 0.930.
- Thm. 3.8.1's block bound holds.
- N(K) = Σ_{m,n≤K}\|β\|² ≥ (ln K)²/(8π²) at K = 16 … 256. The values are 0.3909 versus 0.3894 at K = 256, a thin margin. Its increments grow, consistent with log² divergence.
- nΣ_{m=n}^{2n}\|β_mn\|² increases toward ln 2/(4π²): 0.0162 at n = 128 versus 0.01756.

*Witnesses* `test_transport_is_an_antisymplectic_involution_exactly`, `test_bogoliubov_matrix_is_skew_hermitian_not_antisymmetric`, `test_joint_asymptotics_in_the_wedge_and_off_it` and `test_transport_unbounded_and_beta_not_hilbert_schmidt`.

### II.3 Vertex moments of window observables

From Def. 2.2 of 10.5281/zenodo.24744631 with z_ω = (e^{−iωs} − 1)/√(4πω), direct differentiation gives

  ∂_v f[z_ω](u, u+r) = −e^{−iωu}γ(ωr)/(r²√(4πω)), with γ(t) = e^{−it}(1+it) − 1.

Hence

  P(ω, ω') = (2/√(ωω'))∫du e^{−i(ω+ω')u}∫dr A(u, r)r^{−3}γ(ωr)γ(ω'r),

which is the source's (7), derived independently. Below \|t\| = 10⁻² γ is evaluated by its series t²/2 − it³/3 − t⁴/8 + it⁵/30, checked against 40-digit mpmath on both sides of the switch (error < 1e-14 and ≤ t⁶/100 + 1e-16). The vertex term comes from u = 0. There A(0, r) = ∫w(R)(1 − r/R)dR = L₀ − rL₁ exactly for r < R₋, with L_j = ∫wR^{−j}dR. The suite checks this identity to 1e-11 and computes P by direct quadrature on a graded (u, r) grid, with amplitude tails accumulated between merged breakpoints. For smooth bumps:

- **L₀ = 0, L₁ = −1.0801** (difference of two ordered windows): P/P⁰ → 1 with P⁰ = −2L₁√(ωω')/(ω+ω')². The ratio is within 2e-2 at (400, 400), (400, 1200), and within 3e-3 at (800, 800). It is far off at ω = 25, so the law is asymptotic.
- **L₀ ≠ 0:** after subtracting P⁰, P(ω, ω) is degree-0 homogeneous (it changes by less than 2e-3 from ω = 400 to 800). Its value, 0.193i, depends on the window only through L₀: two unit windows with different L₁ agree to 1e-3.
- **L₀ = L₁ = 0** (a three-window combination): \|P\|·4ω < 0.01 at ω = 800 and falls more than tenfold from ω = 400.

Exact sympy integration of 2\|P⁰\|² over the dyadic shell [0, 2Λ]²∖[0, Λ]² gives (4/3)L₁² ln 2, the source's coefficient, and a degree-0 kernel gives Λ² growth. For ordered disjoint positive unit windows, L₀(w₂ − w₁) = 0 and L₁ = ∫w₂/R − ∫w₁/R < 0 strictly (8 random placements). The cancelling three-window coefficients have signs (+, −, +). *Witnesses* `test_vertex_moments_control_the_pair_kernel` and `test_window_classes_and_log_coefficient`.

Not checked: brute-force V(Λ) on a frequency grid, the remainder theorem's constants, essential self-adjointness, and the coherent-state statements.

## Part III. Two-tip optical clocks and the nonlocal modular split

### III.1 Exact plane waves

The metric is g = −2du dV + dxᵀdx + xᵀH(u)x du² with H = h(u)diag(1, −1) (vacuum), h = a + bu(1−u) + c(2u−1) and U = D = 1.

**Geometry.** Null geodesics obey x'' = Hx and V = ½x·x' + const. The future cone of p and the past cone of q are therefore V = ½xᵀS₀x and V = D + ½xᵀS_Ux, with S_i = B_i'B_i^{-1}, B'' = HB, B_i(i) = 0, B_i'(i) = I. They meet on xᵀ(S₀ − S_U)x = 2D. For the diagonal H this splits into β±'' = ±hβ±, and a ray of transverse slope a hits the edge where Σ_i m_iβ_i²a_i² = 2.

**Ray parametrisation.** Label rays by t, the flat edge value (s² = \|a\|² = 2(1−t)/t). Then d²a = dt dθ/t², 1/E = √2t, f = √(β₊β₋) and ρ = Ef. This gives A = ∫f(u_S)²d²a. The cap is f(z) = εf(u_S), and c_ray = Ef'(z)(u_S − z) is (3.26d), since dρ/dλ = f'. C_p is the ρ-weighted mean of c_ray (3.28). C_q is C_p of the reversed profile, because (u, V, x) ↦ (U−u, D−V, x) is an isometry exchanging p and q. Flat space gives Y = (A/2π, C_p/C_*, C_q/C_*) = (1, 1, 1) with C_* = (1−ε)/√2.

**Second order, exactly.** Write β± = u ± ηφ₁ + η²φ₂ and γ± = (u−1)(1 ± ηG₁ + η²G₂), with φ₁'' = hu, φ₂'' = hφ₁ and similarly on the q side. The edge function K = K₀ + ηK₁ + η²K₂ with K₀ = u/(1−u) gives u_S = t + ηd₁ + η²d₂, and f = u + η²(φ₂ − φ₁²/(2u)). After averaging over θ (cos 2θ terms vanish, cos²2θ → ½), all t-integrals are rational. By polarisation this yields:

  Y_A − 1 = η²(a²/540 + ab/1260 + 43b²/504000 + c²/15120) + O(η⁴),

and the Jacobian at the constant wave (η, 0, 0) is J_ε = [[α₁, α₂, 0], [γ₁, γ₂, γ₃], [γ₁, γ₂, −γ₃]], with

- α₁ = 1/270 and α₂ = 1/1260,
- α₁γ₂ − α₂γ₁ = −P(ε)/285768000, with P(ε) = 39 + 4(ε+ε²+ε³) − 2516ε⁴ + 5380ε⁵ − 2880ε⁶,
- γ₃ = −R(ε)/10800, with R(ε) = 9 + 4(ε+ε²+ε³) − 116ε⁴ + 100ε⁵,
- det J_ε = −P(ε)R(ε)/1543147200000.

These reproduce App. A of 10.5281/zenodo.24626767 exactly, including (C_p − C_q)/C_* = −R(ε)η²/21600 for h = ηu. Sturm counting finds no root of P, R or det J in [0, 1], so det DY = η³det J_ε + O(η⁵) ≠ 0 for small η ≠ 0 and every cap fraction.

**Cross-check without perturbation theory.** Taylor-series Jacobi fields (entire, 70 terms), per-ray Newton solves for u_S and z, Gauss–Legendre in t and the midpoint rule in θ reproduce the η² coefficients with an O(η²) error. The error drops fourfold from η = 0.2 to 0.1 and is below 1e-5 at η = 0.1. Quadrature refinement changes Y by less than 1e-13, and the area integrated over q's rays equals that over p's rays to 1e-14.

**Bounds.** Both quadratic forms are checked exactly for every ε ∈ (0, 1) by Sturm counts of the leading minors of the Hessians. Y_A − 1 is positive definite, which is πT² ≤ A. 2(Y_p − 1) − (Y_A − 1) is positive definite, which is the second-order form of A ≤ 4πC_p²/(1−ε)² and of Chandrasekaran's footnote-10 inequality. Both bounds also hold non-perturbatively at (0.4, 1.1, −0.7), ε = 0.2 and 0.8.

**Matched pair.** Newton with central differences on the exact map at ε = 0.3 moves the constant wave (1, 0, 0) to (0.987156, 0.061162, 0). Both tip clocks agree to 1e-12, while A/2π changes by exactly 1e-6. The step follows the leading-order direction Δc = 0 and Δb/Δa = −γ₁/γ₂ to 5%. The area is only weakly separated from the clock pair: \|α₁γ₂ − α₂γ₁\| is about 2.1% of α₁γ₂ at ε = 0.3. The ratio tends to 3.0% as ε → 0 and peaks at 4.7% near ε ≈ 0.97. *Witnesses* `test_second_order_map_reproduces_the_source_jacobian`, `test_nonperturbative_rays_converge_to_the_exact_coefficients`, `test_area_bounds_between_the_two_clocks_at_second_order` and `test_two_waves_share_both_tip_clocks_but_not_the_area`.

### III.2 Linearized modular charge split (Iizumi)

Set κ = 1/(16πG) and N = (R² − r²)/(2R), so ∂_a∂_bN = −δ_ab/R. For TT data (h, P) with Z = curl^{-1}P (curl on the first index, curl² = −Δ on TT), Q_dual − Q_Ein = κ∫N(\|∇Z\|² − \|curl Z\|²). For any vector field V,

  N(\|∇V\|² − \|curl V\|²) = ∂_a(NV_b∂_bV_a − (V·∇N)V_a) + (∂_a∂_bN)V_aV_b + (V·∇N)div V − NV·∇(div V),

which sympy verifies identically for generic V. Z is divergence-free in its first index, so the integrated difference is −κ‖Z‖²/R = (κ/R)⟨P, Δ^{-1}P⟩. This is the claimed (16πGR)^{-1}⟨P, Δ^{-1}P⟩ term, with the sign fixed by the negative Laplacian.

On a periodic 48³ spectral grid, P is built as the TT projection of (−Δ)³Y for Gaussian Y. Since k⁴Π(k) is polynomial, P and Z are local images of Y and decay like it. The integrated identity holds to relative error 2e-16 at R = 1.7 and 0.9, together with ⟨P, Δ^{-1}P⟩ = −‖Z‖² and curl Z = P. A first attempt that projected a localized tensor directly left power-law tails and a 5% box error converging like 1/L. That is why the (−Δ)³ construction is used.

**Commutator.** Π_{11,11}(k) = ½(1 − k₁²/k²)², and −k²Π_{11,11} = (−k² + 2k₁²)/2 − k₁⁴/(2k²). Only the last term survives at separation. Take E_ij = −½Δh_ij, the on-shell TT electric curvature; a different sign convention flips the sign below. With [h, P] = iħκ^{-1}Π this gives [P₁₁(x), E₁₁(y)] = 4πiGħ∂₁⁴Δ^{-1}(x−y). With Δ^{-1}(z) = −1/(4π\|z\|), ∂₁⁴(1/r) = 24/d⁵ at de₁, and that function is harmonic. A spherical mean around de₁ reproduces it to 1e-12, so radial test functions see the point value. The omitted P/R term then gives [Ė^Ein₁₁(f), E₁₁(g)] = −24iGħ/(Rd⁵): −1.6903110665 at (R, d) = (1, 1.7) and −0.0441213885 at (1.9, 3.1), the source's values. *Witnesses* `test_modular_split_identity_symbolic_and_spectral` and `test_separated_curvature_commutator`.

Not verified: that Hislop's double-cone theorem applies to the graviton field-strength net and identifies Q_dual with the vacuum modular generator. That identification is the source's input, and this audit checks only the algebra on either side of it.

## Scope and limits

1. Part I is classical and concerns the exact clock (3.27) of one generator and its Jensen minorants. Positive ratios for the minorant do not give a quantum comparison T ≥ aQ − b for the exact clock operator (4.26)–(4.27), and they do not decide the ordering problem (Audit 23).
2. Galerkin ratios are upper bounds. The lower bound is Theorem I.2, which is not sharp (8–9 times below the plateau).
3. Part II reproduces Venkateswaran's statements numerically for K ≤ 256. The asymptotic theorems themselves (C* in Thm. 3.5, and the proof of Thm. 3.8.3) are not re-proved, and the state-level results (Thms. 3.9–3.11) are not examined.
4. Part III.1 is small-amplitude and local. The matched pair is a numerical solution of the exact map, with quadrature and root-finding error below 1e-13, not a closed form.
5. No statement here changes the ledger status of C01, C06, C07 or C09.

## Verification

Run `PYTHONDONTWRITEBYTECODE=1 python3 scripts/run_pytest_witnesses.py`, or directly `python -B -m pytest -p no:cacheprovider -W error` in this directory. The 23 tests pass in about 17 s. The single-edit fault catalogue (107 edits, all assertion-killed, reproducible script included) is in [MUTATION_AUDIT.md](MUTATION_AUDIT.md).
