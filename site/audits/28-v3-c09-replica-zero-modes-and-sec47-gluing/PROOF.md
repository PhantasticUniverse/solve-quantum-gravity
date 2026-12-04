# Audit 28. The v3 one-loop replica trick (zero modes, DeWitt sign, spin), finite energy under gluing, and the graviton S matrix

**First audit of arXiv:2611.34924v3 (C09, with C05 and C02).** v3 appeared on 4 December 2026. It adds three pieces of text that v2 did not have. Sec. 4.7 (Eqs. 4.41–4.51) bounds the energy flux through a glued null cone. Sec. 5.5 (Eqs. 5.71–5.104) and App. D.4 (Eqs. D.56–D.78) replace v2's one-paragraph log-coefficient argument with a Lorentzian replica calculation. That calculation has a Lagrange multiplier for the area, a rescaling zero mode, SO(3) frame integrals and a fixed-mass spin average. Sec. 7.5 (Eqs. 7.5–7.9) sketches the 2 → 2 graviton amplitude.

This audit re-derives the algebra of all four pieces and tests each one against an independent route. It then asks what the stated assumptions carry:

- the boundary conditions and measure for the SO(3) ghost zero modes on the finite-volume interiors D_n;
- the sign of the DeWitt norm of the rescaling mode;
- the spin variance at fixed area;
- positivity of the quantized flux;
- tightness of the glued area law;
- operator ordering in the step Hamiltonian.

Every result is either an identity checked to stated precision, or a statement about an explicit model. None changes a ledger status.

## Verdicts on the assignment's claims

| Assignment claim | Verdict | Where |
|---|---|---|
| Chain +½ log s_b, (5.82), 212/45(1−n) → 106/45, −½ → 167/90, +1 → c_D = 257/90, q = 257/302, c_M = 106/45 | **Holds**, computed from Gauss–Bonnet, (5.92) and the band integral, with only 53/45 imported. The +½ log s_b of (5.78) is the width term of S(ρ_b) and the (D.70)–(D.71) sampling. It is **not** a link in the c_D chain. | I.1 |
| Pr(ŝ/s_* ≤ a) = a^{257/90}, clock law x^{257/45}, joint law, mean 257/347 | **Holds.** The clock law's mean is q = 257/302, an independent route to (5.95). | I.2 |
| Δ𝒜/⟨𝒜⟩ = √(90/(257·437)) ≈ 0.26863 | **The formula is wrong** (it equals 0.02831). The exact value is 90/√112309 = 0.2685562. The O(1) spread does not need the sharp edge: an exponential edge gives 1/√c_D = 0.592. v3 itself says the area fluctuates at fixed ℓ, so this is a prediction of the fixed-clock ensemble, not an inconsistency. | I.2 |
| SO(3) (and ∂_t) satisfy Killing, divergence-free and ghost equations on Ricci-flat Schwarzschild | **Holds** symbolically. A Ricci-commutator identity checks the ghost operator on two non-Killing controls. The Ricci-term signs, invisible when Ric = 0, are checked on Schwarzschild–de Sitter (I.5). | I.3 |
| ‖X_i‖² ∝ b⁶ on finite-volume D_n | **Holds** when the group parameter is held fixed (β = 3). It is b² if the lower components are held fixed (β = 1), so β is a measure convention. On Sen's infinite cigar ‖X₃‖² ∝ R⁵ → ∞, so the modes are not L² there. | I.3 |
| N_zero(D_n) vs n·N_zero(D₁) | Cyclic matching with R_n⋯R₁ = 1 leaves **3** shared rotations, against **3n** for separate closures (1 if the holonomy is not trivial). | I.3 |
| X_i vanish on ∂D_n? | **No.** They are tangent to caps and null cones and nonzero there. ∂_t is not tangent to the null cones, so it is not an isometry of D. | I.3 |
| Shift of log W and c_M under each boundary condition | **Computed.** Dirichlet (ξ\|∂D = 0): 0, so c_M = 106/45, Sen's mixed ensemble (1.4). Tangent (absolute) conditions with the L² group measure: −3/2 log s, so c_M = 77/90, Sen's singlet ensemble (1.5). In general the shift is (3/2)(2 − β). v3 does not state which applies. | I.4 |
| h = g/s is de Donder and Δ_L h = 0 on Ricci-flat; DeWitt norm −4/s² | **Holds**. Δ_L g = 0 holds on every metric, not only Ricci-flat ones. **v3 already puts \|·\| around the DeWitt integral in (D.62).** | I.5 |
| Negative mode vs (D.63)–(D.65) | **The δ(δs) projection is sign-blind, because z has zero Hessian (D.60).** With a ±a z² term, the limit is J e^{∓aJ²c²}, and the wrong sign converges only if the multiplier is integrated first. A signed norm makes J_n imaginary and adds the constant iπ/2 to log W, with no log s. | I.5 |
| v_n violates fixed-clock data | **Not as v3 is written.** ū_* = ℓ√(s/s_*) moves along v_n, but (D.57) imposes only ū_* ≤ ℓ, with slack ℓ(1 − √a₂) in the band. | I.5 |
| s_M − s = 4π²j²/s + 16π⁴j⁴/s³ + … | **Wrong variable.** (5.101) gives s_M − s = 4π²j²/s **exactly**. The series 4π²j²/s_M + 16π⁴j⁴/s_M³ + 128π⁶j⁶/s_M⁵ holds in s_M. The coefficient 4π² is confirmed, and so is the extremality bound \|j\| = s/(2π). | I.6 |
| (D.78) −½ log det(1 + 8π²C) | **Holds**, by Hermite quadrature to 1e-13 and by the Sylvester identity. | I.6 |
| Flat-J measure gives −3/2 log s, so c_M = 77/90; general γ | **Holds**: the shift is −3(γ−1)/2 for γ > 1 and O(1) for γ ≤ 1. 77/90 is Sen's singlet coefficient. v3's 106/45 therefore rests on its stated proviso (D.76) that the cap action is nondegenerate (γ = 1). | I.6 |
| Bracket ∈ [0, 1], saturating 1 "as Ξ → ∞ on (v, 1] with Ξ(v) = 0" | **The bounds hold.** The saturation claim is wrong: that profile gives B → v. The supremum is approached with Ξ = 0 up to w → 1 followed by a large rise. | II.1 |
| Quantized (4.44) is not PSD | **Holds**, with a fixed witness: λ_min = −0.1136 for monotone, noncommuting Ξ̂ with ‖B̂‖ ≤ 1. **v3 claims only the norm bound (4.45)–(4.46)**, so this shows the absolute value in (4.46) is necessary. | II.2 |
| (4.46) blind to spectral escape | **Holds**: ‖B̂‖ ≤ e^{−Λ} → 0 while the bound stays at √(⟨𝒜⟩/4π). | II.2 |
| (4.51) for every positive measure; countermodel to the "we expect" sentence | **Both hold.** (4.51) is sharp (equality for a point mass at s₀ = 1/λ). With a matching weight (s/s_ref)^{αN}, a fixed 1.55% packet change leaves Pr(s ≤ 12) falling to 7e-124 and ⟨s⟩ rising to 33.7 at αN = 400. Tightness needs control of the N-mode weight. | II.3 |
| (7.6)–(7.9) to < 1e-12; ordering shifts S_{34,12} at O(ħ) | **Hold.** (7.6) needs the rotation symmetry; without it the right side is ½(S_{34,12} + S_{12,34}). Weyl and normal ordering of one dressed exchange give couplings g and g(1 + 4μħ), so the amplitude difference is −4iμθ cos θ·ħ + O(ħ²). Both orderings satisfy (7.6)–(7.9). | II.4 |

`scipy` is not in `requirements.txt`, so the suite uses numpy, mpmath and sympy only.

## Sources, attribution and scope

| Source | What is used | Use here |
|---|---|---|
| Chandrasekaran, arXiv:2611.34924v3, Sec. 4.7 pp. 39–40, Sec. 5.5 pp. 57–62, Sec. 7.3 and 7.5 pp. 68–69, App. D.4 pp. 96–98 | Eqs. (4.41)–(4.51), (5.71)–(5.104), (7.3), (7.5)–(7.9), (D.56)–(D.78) | Audited. Equation numbers are read from the v3 PDF and formulas from the v3 LaTeX source |
| arXiv:2611.34924v2, Sec. 5.4 | Eqs. (5.65)–(5.69) of v2 (the old log-coefficient paragraph) | v2 → v3 bookkeeping map, I.1 |
| A. Sen, arXiv:1205.0971v2 | Eqs. (1.1), (1.2), (1.4), (1.5); Sec. 2.4 and Eqs. (2.21), (2.38)–(2.41) on *metric* zero modes (translational, non-normalizable parameters; rotational ones lifted by Euclidean periodicity). Ghost zero modes along unbroken Killing vectors are not discussed there | Ensemble coefficients 167/90, 106/45, 77/90; zero-mode removal (2.21); measure normalisation by analogy with (2.38) |
| Audit 06 (this repository) | Row 5: graviton − 2×ghost Seeley–DeWitt coefficient 212/180, re-derived on Schwarzschild and on random Weyl tensors | The one imported number, 53/(45(4π)²) |
| Audits 07, 22 | Replica ratio conventions (07); spectral escape Ξ̂ → ∞ (22) | Context for I and II.2 |

No external code was read, run or copied. The suite never takes 257/90, 257/302, 106/45, 167/90 or 77/90 as an input. Each appears only on the right-hand side of an assertion. The two exceptions are the Sen coefficients, which are quoted constants (212/45 with shifts 0, −1, −3) and are labelled as such.

### Equation map v2 → v3 (Sec. 5)

| Quantity | v2 | v3 |
|---|---|---|
| Opening-angle curvature term | (5.67a–c), coefficient (106/45) log s_b | (5.85)–(5.87), the 53/45 term in (5.93) |
| Path to c_D = 257/90 | 106/45 + ½ from the measure ds_b/s_b^{1/2} | 106/45 − ½ (zero mode, D.68) + 1 (band, 5.94) |
| q = 257/302 | (5.68) | (5.95) |
| Fixed-mass coefficient 106/45 | (5.69), q/(2(1−q)) − ½ | (5.104), c_D − 1 + ½ |
| Width term | stated O(1) | (5.78), ½ log(2πeσ_s²); (D.70)–(D.71) |
| Zero modes, SO(3) frames, spin | absent | (5.88)–(5.92), (D.56)–(D.68), (5.101)–(5.103), (D.72)–(D.78) |
| Clock and area laws | absent | (5.96)–(5.98) |

Both routes land on 257/90 and 106/45 (`test_replica_chain_exact_rationals_and_v2_v3_bookkeeping`), but the intermediate terms moved. Audit 06 F5 asked whether the cyclic-versus-separate comparison fixes log Tr(C_b†C_b) itself. v3 answers through (5.82), assuming W_{ℓ,n}(s) = e^{−(n−1)s}W_ℓ(s), i.e. that "each additional copy in the cyclic trace carries the boost weight of the same state". Given that assumption, (5.82) is an identity: −∂_n log(W_n/Wⁿ)\|_{n=1} = s + log W. A different weight per copy, e^{−(n−1)s/2}, would change the classical term to s/2. The content of the step is therefore that assumption, which this audit records but does not test.

## Part I. Sec. 5.5 and App. D.4

### I.1 Bookkeeping

The tests compute each link of the chain. A round two-sphere gives ∫_S R[q] dA = 8π, so 8π∫R = 64π² (5.87). This matches (4πr_h)(4π)∫_{r_h}^∞ 12r_h²/r⁴ dr = 64π² (5.99), using the Kretschmann scalar 12b²/r⁶ computed from the metric. A period of 2πb instead of 4πb would give 32π².

Next, k_n − nk₁ = (53/45)(4π)^{−2}·8π(1−n)·8π + n − 1 (5.92), and log W = −½∂_n(k_n − nk₁) per log s. This splits as +106/45 from curvature and −1/2 from the removed zero mode, totalling 167/90 (5.93).

The band integral (5.94) is s_*∫_{a₁}^{a₂}(ys_*)^{167/90} dy ∝ s_*^{257/90}, so c_D = 257/90. Solving q/(2(1−q)) = c_D gives q = 257/302. Dividing by Δs ∝ s_* contributes −1, and ds_M/dM ∝ s_M^{1/2} contributes +½, so c_M = 106/45.

c_M − 106/45 = (zero-mode term) + ½. The match with Sen therefore needs the zero-mode term to be exactly −½. That is why I.4 matters.

The width term (5.78) is −∂_n log[(2πσ²/n)^{1/2}/(2πσ²)^{n/2}]\|_{n=1} = ½ log(2πeσ²), which is ½ log s_b + O(1) for σ² = λs_b. Completing the square in (5.76) is verified symbolically for symbolic n and for n = 3. *Witnesses* `test_schwarzschild_curvature_and_both_64pi2_routes`, `test_replica_chain_exact_rationals_and_v2_v3_bookkeeping`, `test_width_term_completed_square_and_replica_identity`.

### I.2 The area and clock laws (5.96)–(5.98)

For Pr(ŝ/s_* ≤ a) = a^c with c = 257/90, exact Fractions give:

- ⟨ŝ/s_*⟩ = 257/347 = 0.7406 (Audit 06 F3's x²);
- ⟨(ŝ/s_*)²⟩ = 257/437;
- (Δs/⟨s⟩)² = 1/(c(c+2)) = 8100/112309, so Δ𝒜/⟨𝒜⟩ = 90/√112309 = **0.2685562**.

The assignment's √(90/(257·437)) drops a factor √90.

The clock law x^{2c} has mean 2c/(2c+1) = 257/302 = q, as v3 says below (5.97). The joint law min(x², a)^c = [min(x, √a)]^{257/45} matches a direct quadrature of the area density over {√y ≤ x, y ≤ a} to 1e-14.

The spread does not need the sharp edge. For the density y^{c−1}e^{−y^m}, the relative spread is √(Γ((c+2)/m)Γ(c/m)/Γ((c+1)/m)² − 1). That equals 1/√c = 0.592 at m = 1 and tends to the Beta value as m → ∞. No edge shape gives the O(s_*^{−1/2}) spread of a Gaussian saddle with σ² = λs. At s_* = 10⁸ and λ = 2 the Beta law is 1899 times wider than that saddle.

This is not a contradiction. v3 states after (5.98) that "both the clock reading and the horizon area fluctuate at fixed ℓ". It is a sharp, testable prediction of the fixed-clock ensemble, and it differs from the fixed-mass ensemble of (5.104). *Witness* `test_beta_law_moments_clock_mean_and_relative_area_fluctuation`.

### I.3 Killing fields as ghost zero modes on finite-volume D_n

The metric is g = diag(−f, 1/f, r², r² sin²θ) with f = 1 − b/r. For r < b this is the interior, where t is spacelike. The checks:

- **Curvature.** Christoffels and Riemann are computed from the metric. Ricci vanishes.
- **Killing fields.** X₁ = −sin φ ∂_θ − cot θ cos φ ∂_φ, X₂ = cos φ ∂_θ − cot θ sin φ ∂_φ, X₃ = ∂_φ and X₀ = ∂_t each satisfy ∇_(aX_b) = 0, ∇·X = 0 and (Δ_gh X)_a = −∇²X_a − R_abX^b = 0, with [X_i, X_j] = −ε_ijk X_k.
- **Controls.** A radial dilation and ∂_θ fail all three. The identity −(Δ_gh X)_b = ∇^aK_ab − ∇_b(∇·X), with K the Killing form, holds for both. This checks the second covariant derivatives by an independent contraction.
- **Boundaries.** X₁–X₃ annihilate r − b/2, t + r_* and t − r_*, so they are tangent to caps and to both null cones, and they are nonzero there. X₀(t + r_*) = 1, so ∂_t moves the null boundary and is not an isometry of D.

Hence Dirichlet ghost conditions (ξ\|∂D = 0) exclude X₁–X₃. The tangent ("absolute") conditions ξ^n = 0 with (£_ξg)\|_∂ = 0 admit them.

On the region ρ₁ < r/b < ρ₂, 0 < t/b < t̄ of g = b²ḡ, the exact integrals are Vol = (4π t̄ (ρ₂³ − ρ₁³)/3) b⁴ and ‖X₃‖² = (8π t̄ (ρ₂⁵ − ρ₁⁵)/15) b⁶. If the barred covector is held fixed instead, ‖X₃‖² ∝ b². β = 3 is therefore the exponent for the isometry-group parameter. It parallels Sen's metric normalisation d(a^{(D−4)/2}h_μν) in (2.38), and the analogy is ours, not Sen's. On the Euclidean exterior b < r < R the norm is (32π²/15)(R⁵ − 1) → ∞. So these ghost modes are not L² on Sen's infinite-volume background; that divergence is our computation. Sen's Sec. 2.4 treats metric zero modes, finding only translational ones for a non-rotating hole, and does not discuss ghost zero modes along unbroken Killing vectors.

Cyclic gluing with frame maps R_i and R_n⋯R₁ = 1, the constraint of (5.89), leaves a 3-dimensional space of matched so(3) fields for every n ≤ 6. With a nontrivial holonomy it leaves 1. Separate closures give 3n. *Witnesses* `test_killing_fields_solve_killing_divergence_and_ghost_equations`, `test_rotations_tangent_to_every_boundary_but_nonvanishing`, `test_norm_scalings_ghost_exponent_and_exterior_divergence`, `test_cyclic_gluing_shares_three_rotations_not_3n`.

### I.4 What the ghost zero modes would do

Two contributions enter, in v3's normalisation (log Z ⊃ (k const)·log(b/ℓ_P), eigenvalues ∝ b^{−2}). v3 calls k_n the "combined trace" without stating weights. The weight −2 for the vector ghost is the standard one, and it reproduces 212 = graviton − 2×ghost in Audit 06 row 5.

- Removing a ghost zero mode from det′ adds +2 log b.
- Dividing by the isometry-group volume in the L² measure adds −β log b.

With 3 shared modes in the cyclic trace and 3 per separate copy, the shift of log W is −½∂_n[(2−β)(3 − 3n)] = (3/2)(2 − β) per log s. The paper's own metric zero mode gives −½ log s ((D.66)–(D.68), J_n b-independent) and is reproduced.

| Ghost boundary condition | Shift of log W | c_M | Sen (arXiv:1205.0971v2) |
|---|---|---|---|
| Dirichlet, ξ\|∂D = 0 (no ghost zero modes) | 0 | 106/45 | mixed ensemble (1.4): M fixed, J summed |
| tangent, L² measure (β = 3) | −3/2 | 77/90 | singlet ensemble (1.5) |
| tangent, β = 2 | 0 | 106/45 | — |

For comparison, Sen's fixed-J⃗ ensemble (1.1) gives 167/90.

v3 integrates over SO(3)ⁿ with normalized Haar measure in (5.89) and does not remove ghost zero modes from k_n. That is consistent with the first row. However, (5.89) treats a simultaneous frame rotation as gauge, and (D.75) says only that H̄_⊥ "includes the boundary terms on the cap". The ghost boundary conditions on ∂D_n are not stated, so **this audit leaves the question open.** It records that the alternative gives exactly Sen's singlet coefficient: dividing by the rotation-group volume acts like projecting onto singlets. *Witness* `test_zero_mode_bookkeeping_boundary_conditions_and_sen_ensembles`.

### I.5 The rescaling mode (D.57)–(D.68)

For h = g/s on Schwarzschild, the de Donder vector ∇^ah_ab − ½∇_bh and Δ_Lh_ab = −□h_ab − 2R_acbdh^cd + R_ach^c_b + R_bch^c_a vanish identically. The latter holds on every metric, because R_acbd g^{cd} = R_ab. The DeWitt density is h_abh^ab − ½(h^a_a)² = 4/s² − 8/s² = **−4/s²**, and D(2−D)/(2s²) in D dimensions.

v3's (D.62) takes the absolute value: J_n² = (4ℓ_P⁴)^{−1}\|∫(−4/s²)dV\| = Vol(D_n)/(ℓ_P⁴s²), which is b-independent. As a control, h = φ(r)g has de Donder vector −dφ and Δ_Lh = −(□φ)g, checked exactly for φ = r/(bs). A conformal mode cannot see the curvature term R_acbd h^cd on a Ricci-flat background, because R_acbd g^cd = R_ab = 0. The Lichnerowicz operator is therefore also checked through Δ_L(£_X g) = £_{Δ_gh X} g for two non-Killing fields X, exactly.

Both Ricci terms, −R_abX^b in Δ_gh and +R_ach^c_b + R_bch^c_a in Δ_L, vanish on Schwarzschild, so a sign error in either would pass every check above. They are therefore also checked on Schwarzschild–de Sitter, f = 1 − b/r − Λr²/3, where Ric = Λg exactly. There Δ_L g = −2R_ab + 2R_ab = 0, Δ_gh ∂_φ = 0 (because □X_b = −R_bcX^c for a Killing field), and the radial field X = r∂_r, with R_bcX^c = ΛX_b ≠ 0, obeys −(Δ_gh X)_b = ∇^aK_ab − ∇_b(∇·X).

**The multiplier integral.** With a nascent delta e^{−εβ²}, ∫dz∫dβ/2π e^{−σaz² − iβ(z/J + c)} equals J for every ε, every c = Lh_⊥ and both signs σ when a = 0. The closed form and an mpmath quadrature agree to 1e-12. a = 0 is v3's case, since H_n v_n = 0 (D.60).

For a ≠ 0 the limit is J e^{−σaJ²c²}. The wrong sign σ = −1 converges only for ε < 1/(4aJ²), i.e. only if the multiplier is integrated first. So the δ(δs) projection removes the negative direction cleanly only because that direction has zero Hessian. The sign problem sits entirely in the measure normalisation: a signed norm gives J_n = i\|J_n\|, so J_n/J₁ⁿ ∝ i^{1−n}, which adds the constant iπ/2 to log W and nothing to its log s coefficient.

**The clock along v_n.** ū_* = (1−ε)b = ℓ√(s/s_*), with d log ū_*/d log s = ½. The rescaling therefore does change the cap clock, but (D.57) imposes only ū_* ≤ ℓ√a₂ < ℓ, with slack ℓ(1 − √a₂). The family stays inside P_ℓ, and the assignment's fixed-clock objection does not apply to v3 as written. *Witnesses* `test_rescaling_mode_de_donder_lichnerowicz_and_negative_dewitt`, `test_ricci_signs_on_schwarzschild_de_sitter`, `test_multiplier_contour_projects_sign_blind_only_at_zero_hessian`, `test_rescaling_mode_moves_the_clock_but_stays_inside_the_projector`.

### I.6 Spin at fixed mass (5.101)–(5.103), (D.72)–(D.78)

**Christodoulou (5.101).** M² = A/(16πG²) + 4πJ²/A agrees with the Kerr area 8πG²(M² + √(M⁴ − J²/G²)). It gives s_M − s = 4π²(J/ħ)²/s with no remainder. The extremal case s_M = 2s is \|J\| = ħs/(2π).

**Gaussian spin (D.78).** For ⟨j_ij_k⟩ = sC_ik, ⟨e^{−4π²j²/s}⟩ = det(1 + 8π²C)^{−1/2}. This is checked by 64³-point Hermite quadrature to 1e-13 at s = 5 and 400, and through det H̄/det(H̄ + 8π²BᵀB) = det(1 + 8π²BH̄^{−1}Bᵀ). The second variation in (D.77) is 8π²/s.

**Broad spin.** If instead ⟨J²⟩ ∝ s^γ, a uniform ball of radius ∝ s^{γ/2} gives d log⟨e^{−(s_M−s)}⟩/d log s → −3(γ−1)/2 (checked at γ = 3/2, 2, 3 to 1e-4), and an s-independent value for γ = 1. A Gaussian with C ∝ s gives the same −3/2. The Kerr ball \|j\| ≤ s/(2π) is γ = 2, which gives c_M = 106/45 − 3/2 = 77/90, Sen's singlet value again. v3 states the needed input itself: "(5.102) thus follows provided the quadratic action for fluctuations of these three components of the angular momentum on the cap is nondegenerate." *Witnesses* `test_christodoulou_relation_is_exact_and_series_is_in_s_mass`, `test_gaussian_spin_average_reproduces_D78`, `test_broad_spin_measure_shifts_c_m_by_three_halves_gamma_minus_one`.

## Part II. Sec. 4.7 and Sec. 7.5

### II.1 The classical bracket

Integrating (4.43) by parts gives B(v) = v e^{−Ξ(v)} + ∫_v^1 e^{−Ξ} − e^{−Ξ(1)}, checked symbolically and for Ξ = 1.3w³ to 1e-14. For non-decreasing Ξ ≥ 0, 0 ≤ B ≤ e^{−Ξ(v)} − e^{−Ξ(1)} ≤ 1. This holds on 40 random piecewise-linear profiles, whose exact bracket matches mpmath quadrature to 1e-13.

- A linear rise of K on [1 − η, 1] gives exactly B = 1 − e^{−K} − η(1 − (1 − e^{−K})/K). The supremum 1 is approached only this way and is not attained.
- A rise just after v gives B → v.
- A decreasing Ξ gives B < 0, so monotonicity is what the classical sign uses.

The chain (4.46) holds: (4π)^{−1}∫ϱ ε₀ < √(𝒜/4π) for 20 random positive ϱ, with equality for a round cut. *Witnesses* `test_classical_bracket_identity_bounds_and_where_the_sup_lives`, `test_flux_bound_cauchy_schwarz_chain`.

### II.2 The quantized bracket (4.44)

v3 says that "the difference in brackets in (4.44) has norm at most one". It claims only the norm bound, not positivity. The test shows the norm bound is the most one can claim.

Take A = diag(4, 0) and D = 3(3, 1)ᵀ(3, 1) ≥ 0. Then Ξ̂(w) = A + ((w−v)/(1−v))^p D is Loewner non-decreasing, checked on a grid. At v = 0.3, B̂ has λ_min = −0.0976, −0.1092 and −0.1127 at p = 10, 40, 200, approaching λ_min(e^{−A} − e^{−A−D}) = −0.1136145. mpmath's expm agrees to 1e-14. ‖B̂‖ ≤ 1 holds throughout, and so do both halves of (4.45). The sandwich ϱ̂^{1/2}B̂ϱ̂^{1/2} has a negative expectation for an invertible, non-diagonal ϱ̂. Commuting families stay positive. The cause is that t ↦ e^{−t} is not operator monotone. The classical positivity of the flux in (4.43) thus fails for this ordering, and the absolute value in (4.46) is needed.

**Spectral escape.** Raising Ξ̂ by Λ·1 for w > 0.2 gives ‖B̂(0.5)‖ ≤ e^{−Λ}. At Λ = 80 the test's bound is √(𝒜/4π) = 3, so the guaranteed ratio is e^{−80}/3 ≈ 6.0e-36; the computed ratio ‖B̂(0.5)‖/3 is 1.56e-37. The bound √(⟨𝒜⟩/4π) in (4.46) is unchanged, so it cannot detect escape (Audit 22). *Witnesses* `test_quantum_bracket_is_not_positive_for_a_monotone_noncommuting_family`, `test_spectral_escape_sends_the_flux_to_zero_while_the_bound_stays_fixed`.

### II.3 The glued area law (4.50)–(4.51)

The tilt e^{δs/[2(Δs)²]} of (4.50) shifts the centre by exactly δ only when \|χ\|² has variance (Δs)², which fixes the convention. For χ ∝ e^{−(s−s_b)²/(4Δs²)} on s ≥ 0, the exact half-line overlap gives 1 − \|⟨χ\|χ_δ⟩\|² = 6.920e-3 at (s_b, Δs, δ) = (50, 3, 0.5), against quadrature to 1e-13. It equals 1 − e^{−δ²/(4Δs²)} up to erfc corrections, and δ²/(36) to 1e-9 at δ = 1e-6.

(4.51) holds for 200 random positive discrete laws (the tilt e^{λs} plays Ψ_{N,δ}). It is sharp: a point mass at s = s₀ = 1/λ gives equality.

**Countermodel.** The glued law is p_N(s) ∝ χ(s)⁴(s/s_ref)^{αN}, because χ enters the amplitude twice. The weight (s/s_ref)^{αN} stands for the N-mode matching factor, and it is the same in Ψ_N and Ψ_{N,δ} because "at each s we keep the wavefunction of all other modes fixed".

At s_b = 10, Δs = 2 and δ = 0.5, the packet change is fixed at 1.55% and λ = 1/4. Then:

| αN | 0 | 25 | 50 | 100 | 200 | 400 |
|---|---|---|---|---|---|---|
| Pr_{N,δ}(s ≤ 12) | 0.856 | 0.0484 | 5.1e-5 | 1.0e-14 | 1.1e-43 | 7.0e-124 |
| ⟨s⟩_{Ψ_N} | 10.0 | 13.69 | 16.21 | 20.02 | 25.63 | 33.74 |

The probabilities sit under the exact bound (s₀/s₁)^{αN}G(0,s₀)/G(s₁,∞). The means are within 1% of the saddle s_b/2 + √(s_b²/4 + αNΔs²/2) for αN ≥ 100.

(4.51) still holds, with right side 4e124. So "we can make the change in either incoming state arbitrarily small, independently of N" does not by itself give the expectation that "for some finite s₀ the probability in (4.51) stays bounded away from zero". What is needed is control of how the N-mode matching weight depends on s. The model does not claim that gravity's weight grows like s^{αN}. It shows that the argument needs that input. *Witnesses* `test_packet_infidelity_is_order_delta_squared_and_n_independent`, `test_eq451_bound_holds_for_every_positive_measure`, `test_positive_matching_weight_drives_glued_area_to_infinity`.

### II.4 The S-matrix algebra (7.5)–(7.9) and ordering

**Displacements.** The checks:

- ⟨m\|D(z)\|n⟩ from Laguerre polynomials agrees with the truncated exponential of za† − z̄a (70 levels) to 1e-13.
- Σ_j⟨m\|D(z)\|j⟩⟨j\|D(w)\|n⟩ = e^{i Im(z w̄)}⟨m\|D(z+w)\|n⟩ to 1e-14, and with two modes the phase is e^{i Im Σ z_j w̄_j}.
- For U_i = Σ D(·) ⊗ F with noncommuting 2×2 F's on a spectator, the truncated product U₂U₁ equals the discrete form of (7.8), Σ e^{i Im(z w̄)} D(z+w) ⊗ F₂F₁, to 1e-12. Swapping the order to F₁F₂ or flipping the phase sign fails.
- A polar Gauss–Laguerre rule confirms ∫d²z π^{−1}Tr[D(z)†\|m⟩⟨n\|]⟨m′\|D(z)\|n′⟩ = δ_mm′δ_nn′. Hence (7.7) holds with F̂_U = π^{−4}Tr_4[D(z)†U], and the π^{−4} is absorbed into F̂_U.

**The matrix element.** ⟨34\|D(z)\|12⟩ = z̄₁z̄₂z₃z₄e^{−\|z\|²/2}: the two factors ⟨0\|D\|1⟩ = −z̄e^{−\|z\|²/2} cancel in sign. This is checked against truncated matrices to 1e-14. Feeding the per-mode coefficients of U = \|34⟩⟨12\| into (7.9) returns 1, and U = \|12⟩⟨34\| returns 0.

**(7.6).** On the ten-state two-graviton sector, with R the π/2 rotation (1 → 3, 2 → 4, 3 → 2, 4 → 1), (7.6) holds to 1e-13 for R-symmetrised random Hamiltonians and fails by more than 1e-3 otherwise. In general its right side is ½(S_{34,12} + S_{12,34}).

**Ordering.** Quantize the classical step Hamiltonian H_c = gX(1 + μΣ_j\|z_j\|²) + κΣ_j\|z_j\|⁴, with X = z̄₃z̄₄z₁z₂ + c.c. and z = √ħ a, once by Weyl symmetrisation and once by normal ordering. Both orderings are Hermitian and R-invariant, and both satisfy (7.6).

- ⟨34\|H_W − H_N\|12⟩ = 4gμħ³. The coefficient 4 comes from the general symmetrisation code, not from hand input.
- At fixed θ = ħgT, S_N = −i sin θ and S_W = −i sin(θ(1 + 4μħ)), so (S_W − S_N)/ħ → −4iμθ cos θ.
- The quartic self-coupling only re-phases the sector, by e^{−6iκħT}.

(7.7)–(7.9) are kinematic identities and cannot remove the ordering freedom that v3 Sec. 7.3 itself raises ("It remains to determine whether gluing and diffeomorphism invariance imply (7.3)"). *Witnesses* `test_displacement_elements_bch_phase_and_moyal_composition`, `test_fourier_completeness_and_four_graviton_matrix_element`, `test_rotation_reduction_eq76_needs_the_symmetry`, `test_operator_ordering_shifts_the_two_to_two_amplitude_at_order_hbar`.

## Scope and limits

1. The graviton+ghost coefficient 53/45 is imported (re-derived in Audit 06), not recomputed here. The conical-singularity caveats for spin-2 heat kernels listed in Audit 06 apply unchanged.
2. I.4 is a conditional table. It does not decide which ghost boundary conditions v3's D_n carry, and it does not compute det′ on D_n. The b-exponent β = 3 comes from the L² norm of the group generator. Other measure normalisations give (3/2)(2 − β).
3. I.6 and II.3 are sensitivity results for stated models (a broad J law; a power-law matching weight). Neither is claimed to be the gravitational answer.
4. II.2 uses a 2×2 operator family with the stated monotonicity and positivity, and ϱ̂_S is an arbitrary positive matrix. It does not use the focusing operator (4.16) itself.
5. II.4 uses a finite-mode toy Hamiltonian. It shows the ordering freedom is real at O(ħ) and not fixed by (7.7)–(7.9). It does not evaluate the gravitational (7.9).
6. No ledger status changes.

## Verification

Run `PYTHONDONTWRITEBYTECODE=1 python3 -I -B -m pytest -v --noconftest -p no:cacheprovider -W error audits/28-v3-c09-replica-zero-modes-and-sec47-gluing/` from the repository root. The 27 tests pass in about 8 s. The single-edit fault catalogue (129 edits, all assertion-killed, reproducible script included) is in [MUTATION_AUDIT.md](MUTATION_AUDIT.md).
