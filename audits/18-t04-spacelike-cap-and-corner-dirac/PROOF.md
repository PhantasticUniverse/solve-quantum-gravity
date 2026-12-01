# Audit 18 — Dynamical spacelike cap (A.18), curved corners and the corner Dirac matrix (C01 / T04 Phase 2)

Team Opus · Campaign 001 · T04 / C01 · 1 December 2026 · revised after Team Astra's §3.2 cross-audit of `4312887` (see *Revisions* below)

**Target.** Claim `C01`, task `T04` (Phase 2, assigned by the coordinator as the extension of Audit 05; no conflicting reservation). The audit extends [Audit 05](../05-finite-cap-rim/PROOF.md) and duplicates none of its tests. Audit 05 varied the rim law (fixed fraction, fixed area, fixed affine reading) on the null sheet alone, never including the cap Σ_b itself. It used a one-dimensional tilted cut and did not touch the constraint algebra. All three probes here go past it.

**Primary source.** V. Chandrasekaran, arXiv:2611.34924v1. The text was extracted from the PDF, and pp. 56 and 63 were also rendered as images to resolve layout. We used Sec. 3 (pp. 11–24): Eqs. (3.3)–(3.5), (3.12), (3.15a,b), (3.16), (3.18), (3.34)–(3.35), (3.42a–d), (3.44), (3.45), (3.50a–c), (3.51), (3.56a), (3.61)–(3.66). We used App. A (pp. 54–59): Eqs. (A.6)–(A.10), (A.14), (A.17a–c), **(A.18)**, (A.28)–(A.29), (A.34)–(A.36). We used App. B (pp. 60–63): Eqs. (B.1)–(B.2), (B.8d), (B.16)–(B.21). Every citation below was checked against the PDF, not quoted from memory. [Sec. 3, p. 11](https://arxiv.org/pdf/2611.34924v1#page=11) · [App. A, p. 54](https://arxiv.org/pdf/2611.34924v1#page=54) · [App. B, p. 60](https://arxiv.org/pdf/2611.34924v1#page=60)

**Paper version.** Citations are to v1, Campaign 001's baseline. We compared every equation cited here, tag by tag, with the extracted text of arXiv:2611.34924v2: none changed (the only differences are layout), but the printed pages moved (for example (3.42) p. 19 → 21, (A.18) p. 56 → 65, (B.17) p. 63 → 73). The v2 page shifts will be folded in repo-wide in v0.8.0.

**Layer 1.** There are 20 flat pytest witnesses in `test_spacelike_cap_dirac.py`. They run on four modules:

- `covariant_kernel.py`: Christoffels, the potential (A.6) and the charge (3.50c);
- `joint_cap.py`: Probe 1;
- `curved_corner.py`: Probe 2;
- `corner_dirac.py`: Probe 3.

Every assertion is an exact SymPy identity, an exact one-sided limit, or an exact rational or algebraic evaluation, and nothing is sampled at random. There are no floats and no skips. The suite runs under `-W error`. Densities carry a factor 16πG_N, as in Audit 05. Fault injection is summarised at the end.

## 1. A finite null sheet glued to a dynamical cap (Eq. A.18)

**Model.** We use Audit 05's vacuum Rosen family in the chart (w, v, y¹, y²), with ε_{wv12} = +√−g:
$$ds^2=-2e^{L}\,dw\,dv+A v^2\left(e^{z}dy_1^2+e^{-z}dy_2^2\right),\qquad R_{vv}=0\iff L_v=v z_v^2/4 .$$
- **Sheet.** N = {w = 0, b ≤ v ≤ 1}. Its generator is ℓ_a = −∂_a w, which is affine, so ψ = δψ = 0 in (A.7).
- **Cap.** Σ = {w = H(v), v₀ ≤ v ≤ b}, with H(b) = 0 and H′ = −P² < 0.
- **Orientation.** N ∪ Σ runs from the cap's inner edge, through the rim C = {v = b}, to the corner S = {v = 1}. The causal diamond lies to the future of both pieces. This matches the past cap Σ₀ and the cone H_p in Fig. 7 and (3.15a).

**What "dynamical" means.** Following (B.16), a field-dependent embedding of the cap is, to first order, a fixed embedding acted on by the variation h = ∂_s g + £_χ g. We take χ = (w ξ, χ^v, 0, 0), where ξ and χ^v are cubic polynomials in w with free functions of v as coefficients.
- χ^w = wξ vanishes on N, so N stays null.
- χ^v at the rim moves the rim, so δb = χ^v.
- ∂_w χ^v tilts the cap relative to ℓ.

Field variations, rim motion and cap tilt are thus all covered at the level of the potential, which is a one-form.

**Results.**

1. **Closure** (`test_joint_potential_closes_on_shell_for_dynamical_caps`).
   - In the undressed chart θ_{w12} ≡ 0. So without χ the cap integrand is the sheet density θ_{v12}, which reproduces Audit 05's density, for every cap profile H.
   - With χ, the identity dθ = ∂_wθ_{v12} − ∂_vθ_{w12} = 0 holds on shell for arbitrary χ.
   - Off shell the defect is exactly v A (v z_v² − 4L_v) ∂_wχ^v = −2v²A R_vv ∂_wχ^v, a non-zero control.
   - On-shell closure is what makes ∫_{N∪Σ}θ independent of where the rim sits and of the cap's shape, **provided the remaining endpoints are held fixed**: the cap's inner edge and the corner S. If they move too, the difference is the flux of θ through the surfaces connecting the old and new endpoints, and independence needs that flux to vanish. The improvement dα of (3.34) is a smooth 2-form across the rim, so it adds no rim term to the joint integral either.
2. **Sheet decomposition** (`test_null_sheet_potential_obeys_A8_A9`). The paper's (A.8)–(A.9) hold pointwise and exactly for the dynamical variation:
   $$\theta|_N=\delta(\kappa\eta)/8\pi G+db+E,$$
   with E and b exactly as printed. The variation switches on δκ = −e^{−L}∂_vξ, so the δ(κη) term is exercised. [Eqs. (A.6)–(A.10), p. 55](https://arxiv.org/pdf/2611.34924v1#page=55)
3. **Cap decomposition** (`test_cap_potential_splits_into_adm_and_corner_form`). Fitting with constant coefficients, then checking exactly, gives
   $$16\pi G\,\theta|_\Sigma=2\,\delta(\sqrt\gamma K)+\sqrt\gamma\,(K^{ij}-K\gamma^{ij})\delta\gamma_{ij}-\partial_v\!\left[\epsilon_{12cd}n^c\delta n^d\right].$$
   That is, θ|_Σ = δ(Kε_Σ)/8πG + π^{ij}δγ_ij + dC_Σ, with C_Σ = −(1/16πG) ε_{abcd} n^c δn^d. The corner form vanishes identically at fixed embedding, because δn ∥ n there. It is non-zero once the cap moves.
4. **The rim remainder is (A.18)** (`test_rim_remainder_is_the_A18_joint_term`). Stokes leaves the rim two-form C_Σ − b_N at v = b, for arbitrary χ. Exactly:
   $$C_\Sigma-b_N=\frac{1}{8\pi G}\Big[\mu_C\,\delta\log(-n_C\!\cdot\ell)-\delta\mu_C\Big]=\delta\Big[\frac{\mu_C(\log(-n_C\!\cdot\ell)-1)}{8\pi G}\Big]-\frac{1}{8\pi G}\log(-n_C\!\cdot\ell)\,\delta\mu_C .$$
   - The exact pieces have the form of the variation of the joint term μ log(−n·ℓ)/8πG in (3.15a) and of a cut-area term like those in (3.15b).
   - What remains is precisely (A.18), −(ε_C/8πG) ∫_C log(−n_C·ℓ) δμ_C, with **ε_C = +1** for the orientation above.
   - The computed δμ_C = b²δA + 2Ab χ^v is (A.17c) with δb = χ^v.
   - At the rim −n_C·ℓ = √(−H′/2F). The normal satisfies (3.12): n_C = ℓ/(2(−n_C·ℓ)) − (n_C·ℓ) ∂_w.
   - The cap tilt ∂_wχ^v enters δ log(−n_C·ℓ) with coefficient P²/2, but does not enter δμ_C.

   [Eqs. (A.17)–(A.18), p. 56](https://arxiv.org/pdf/2611.34924v1#page=56) · [Eqs. (3.12), (3.15a,b), pp. 13–14](https://arxiv.org/pdf/2611.34924v1#page=13)
5. **Exact rim cancellation for the joint hypersurface** (`test_joint_two_form_is_rim_law_independent`). On the three-parameter family z = a log v + c, L = (a²/4) log v, with the cap's inner edge v₀ = 1/8 and the corner v = 1 held fixed, the joint form Ω = d(Θ_N + Θ_Σ) is identical under all three rim laws: fixed fraction b, fixed area Ab² = C, and fixed affine reading u(b) = u_C as in (A.17b). The sheet-only Ω does depend on the rim law. So the v = b rim terms found in Audit 05 cancel exactly against the cap. In this chart the result follows at once from θ_{w12} ≡ 0; it is checked here as an integrated identity, not presented as a deeper result.
6. **What survives at the rim** (`test_fixed_embedding_sheet_remainder_is_the_A18_pair`, `test_A18_pair_is_opposite_to_audit05_closed_term_in_common_orientation`, `test_A18_pair_vanishes_iff_dlog_boost_wedge_dmu_vanishes`).
   - The canonical split, Ω = Ω_E(sheet) + Ω_ADM(cap) + Ω_rim, leaves at the rim δ(C_Σ − b_N) = −(1/8πG) δlog(−n_C·ℓ) ∧ δμ_C, the field derivative of result 4. This holds for any embedding, moving caps included.
   - **Fixed embedding** (δb = 0, cap tilt frozen), such as the paper's ε-cap (3.18) with b = ε. Here C_Σ ≡ 0, so the sheet alone carries the pair: Ω_N − Ω_E = −(1/8πG) δlog(−n_C·ℓ) ∧ δμ_C = b² δL(b) ∧ δA in scaled units, with N integrated from b to 1 and E taken from the engine's (A.9) density. For a moving cap this sheet-only identity fails, because the sheet omits δC_Σ; only the combined δ(C_Σ − b_N) equals the pair.
   - **Cutoff rate.** On (∂_A, ∂_a) the pair is −a b² log b/2. It vanishes as b → 0, but for fixed a > 0 it is **Θ(b²|log b|), not O(b²)**: the pair divided by b² log b tends to −a/2, and the pair divided by b² diverges. At b = ½ it equals a log 2/8. It couples the corner area to the shear through the lapse, δL(b) = −½∫_b^1 v z_v δz_v dv.
   - **Same-orientation comparison with Audit 05.** Audit 05 integrates the sheet from v = 1 to v = b; we integrate from b to 1. In Audit 05's orientation, with X = b² dA ∧ dL(b), the sheet split gives (Ω_w − Ω_E)_rim = **+X**, whereas Audit 05's closed transverse-frame term −[v² DA ∧ DL]_1^b equals **−X**. X ≠ 0 on (∂_A, ∂_a). So the two are equal in magnitude and **opposite in sign**. They are also measured against different reference forms (Ω_E here, Audit 05's ω₁₄ there), and we have not recomputed ω₁₄.
   - **Vanishing criterion.** The pair vanishes if and only if d log(−n_C·ℓ) ∧ dμ_C = 0 on the field space considered. Fixed cap area (δμ_C = 0) is sufficient but not necessary. At fixed fraction b = ½, the field-dependent tilt τ = 2e^{L(b)} fixes −n_C·ℓ = 1 while μ_C = Ab² still varies, and the pair vanishes identically. A fixed affine reading gives a non-zero pair. A tilting cap at fixed fraction gives the non-zero (A, τ) component b²/τ.
   - **Condition pinpointed.** The radiative and ADM forms alone give the full symplectic form exactly when d log(−n_C·ℓ) ∧ dμ_C = 0, for example at fixed rim area or fixed rim boost. Otherwise the pair (log(−n_C·ℓ), μ_C/8πG) is an additional rim edge mode, the rim analogue of the corner pair (K, λ). On this family it vanishes as ε → 0, at the rate Θ(ε²|log ε|). This is consistent with p. 14's remark that the cap and joint integrals vanish as the caps shrink. [Eq. (3.18) and the text after (3.16), p. 14](https://arxiv.org/pdf/2611.34924v1#page=14)

**Scope of Probe 1.**
- The family has no angular dependence, so the δt̃ ∧ δs sector of (A.14) and the angular embedding (A.17a) are not tested here; Probe 2 covers angular structure.
- The sheet-only identity Ω_N − Ω_E = (rim pair) holds at a fixed embedding only. For a moving cap the rim two-form is δ(C_Σ − b_N), which equals the pair by result 4 (arbitrary χ, at the potential level); its integrated form with a moving cap is not computed separately.
- ε_C = +1 refers to the orientation stated above.
- The family is a plane wave in Rosen form, not a cone with a regular vertex.

## 2. Curved two-dimensional cuts and two-sided gluing

**(B.17) in general** (`test_B17_charge_on_curved_cut_with_shift`). We take the metric (B.1) with N = 1, which is the form the paper uses for (B.17). F, V^A and a full symmetric q_AB are arbitrary functions of (t, r, x, y). The cut is an arbitrary graph r = b(x, y) at t = 0, and χ = (0, χ^r, χ^x, χ^y) is arbitrary.

The pulled-back charge (3.50c), Q(e_x, e_y) = Q_xy + b_y Q_xr + b_x Q_ry, equals (B.17) exactly:
$$16\pi G\,Q_\chi|_C=\varrho^2\big[\partial_r\chi^r-q_{AB}(\partial_rV^A)\chi^B-q^{AC}\partial_Cb\,\partial_r(q_{AB}\chi^B)\big].$$
- The page image confirms that ϱ² multiplies the whole bracket.
- Flipping the shift term breaks the identity.
- Audit 05 had tested only the V = 0, one-dimensional tilt case. Here (3.50c) is evaluated with the torsion-free form −ε_{abcd} g^{ce} g^{df} ∂_{[e}χ_{f]}, so no connection shortcut is involved. The closed-form inverse of (B.1) is checked against g·g⁻¹ = 1 and det g = −det q.

[Eq. (B.17), p. 63](https://arxiv.org/pdf/2611.34924v1#page=63)

**Normal data across a curved identification** (`test_normal_data_match_as_3_62_across_curved_identification`).

*Setup.*
- A concrete shifted (B.1) metric with t, r and angle dependence, and ∂_rV ≠ 0, so ϖ ≠ 0.
- The cut b = x/3 − y/5 + (2x² − xy + 3y²)/7, which has b_xx, b_xy, b_yy ≠ 0.
- A curved angular identification Y(x, y) = (x(1 + y) + y²/3, y), with Jacobian 1 + y and an explicit inverse.
- An arbitrary relative boost γ(x, y).
- The + side uses ℓ₊ = ∂_r. Its transverse normal n₊ is null, normal to the cut and has n·ℓ = −1, with n_t as in (B.8d). The − side uses ℓ₋ = e^{−γ}ℓ₊ and n₋ = e^{γ}n₊ in its own angles u = Y(x, y), as in (3.61).

*Results.* Computing q, K^{(ℓ)}, K^{(n)} and ϖ_A = −n_μ e_A^b ∇_b ℓ^μ (3.56a) from first principles on each side, the four relations (3.62a–d) hold exactly. Omitting dγ in (3.62d) leaves exactly dγ. [Eqs. (3.61)–(3.62), p. 23](https://arxiv.org/pdf/2611.34924v1#page=23)

**Common-frame quotient** (`test_common_boost_shift_is_gauge_iff_areas_match`).
- By (3.63a), K_±(y) = ϱ²_{S,±}/8πG, and ϱ² = √det q per unit reference angular measure d²y. So √det q is **8πG K** per unit d²y. Each side computes its own density: 8πG K₊ = √det q₊ and 8πG K₋ = |det DY| Y*√det q₋.
- det DY = 1 + y, so Y preserves orientation for y > −1 and reverses it for y < −1. On each patch (y = σ − 1 or y = −1 − σ, with σ > 0), the two positive densities agree exactly, as densities and not only as squares.
- With the computed K₋, the split K₊δΓ_R − K₋δΓ_L = K δγ + ½ΔK(δΓ_R + δΓ_L) gives zero charge for a common shift, which is (3.64).
- **Orientation control.** The signed Jacobian gives K₋ = −K₊ on the reversing patch, for example at (x, y) = (0, −2), where q₊ is positive definite. A common shift ε then carries charge 2K₊ε.
- Perturbing the − side's q₂₂ by η(r − b) leaves ΔK = 0 but breaks (3.62b). So the boost-charge matching alone does not detect a normal-derivative mismatch.
- Perturbing q₂₂ on the cut gives ΔK ≠ 0. A common shift ε then carries charge ΔK·ε.

[Eqs. (3.63)–(3.64), p. 23](https://arxiv.org/pdf/2611.34924v1#page=23)

**Pointwise cancellation of the full charge variation** (`test_corner_charge_variation_cancels_across_curved_cut`, `test_curved_cut_mismatch_controls_leave_exact_residuals`).

*Setup.*
- An exact vacuum plane wave that stays vacuum for every s: a = (1 + 3s)R^{6/5}, c = (1 − 5s)R^{3/5}, with R = 1 + 2s + r. Then R_rr = −(a″/a + c″/c) = 0, while a″/a ≠ 0.
- The same curved cut b(x, y).
- A common displacement χ with translation τ, field-dependent boost κ + s about the cut, and tangential shifts (h₁, h₂).
- The second chart uses t′ = λt, r′ = r/λ and a non-diagonal angular map u = (2x + 5y/12, 5y/4).

*Results.*
- Both Q_χ and δH_χ = δQ − Q_δχ − i_χθ (3.50b,c) cancel pointwise and exactly once |det DY| and the opposite orientation are included.
- **One-sided check of (3.50b)** (`test_charge_variation_subtracts_Q_delta_chi_on_one_side`). With τ = κ = h₁ = h₂ = 0 the displacement vanishes at s = 0 while δχ = (r − b)∂_r. Then Q_χ = i_χθ = 0 and δQ = Q_δχ = a(b)c(b) along the whole cut (1 at x = y = 0), so δH = 0 exactly. Omitting Q_δχ would leave a(b)c(b). The two-sided test cannot detect that omission, because Q_δχ of a common displacement cancels between the sides by itself.
- **Controls:**
  - With induced metrics matched but normal derivatives mismatched (a → a + sη(r − b)), the charge still agrees, but δH leaves exactly **2η c(b)(τ + b_x h₁)**. At a planar cut with c(0) = 3 this reduces to Audit 05's +6τη.
  - Transporting χ without the relative boost leaves a residual that vanishes at λ = 1. At x = y = 0 it is exactly 2(λ − 1)(5h₁ − 3h₂ − 20κ + 15τ)/25. It is therefore **generically** non-zero for λ ≠ 1, but it cancels on that hyperplane, for example at λ = 2, κ = τ = h₂ = 1, h₁ = 8/5.
- **Scope.** This curved-cut cancellation test uses an affine Y; the curved Y is covered by the (3.62) test. The angular-momentum bookkeeping (3.65)–(3.66), with J_±^A and δB_S, is tested only through these pointwise charge identities.

[Eqs. (3.50a–c), p. 20](https://arxiv.org/pdf/2611.34924v1#page=20) · [Eqs. (3.65)–(3.66), p. 24](https://arxiv.org/pdf/2611.34924v1#page=24)


## 3. Finite-mode constraint algebra and Dirac brackets

**Conventions.** A first-order Lagrangian Θ_i dx^i gives primaries φ_i = p_i − Θ_i, with M_ij = {φ_i, φ_j} = Ω_ij. The bracket is Π = +Ω⁻¹, so {q, p} = +1, the sign of (A.36) and of Audits 08 and 16. The Dirac matrix on coordinates is D = Π + A M⁻¹ Aᵀ, with A_{zα} = {z, C_α}.

**Sector A: one spatial point** (`test_ultralocal_simplicity_is_the_first_class_kernel`, `test_ultralocal_second_class_dirac_bracket`, `test_ultralocal_constraint_matrix_degenerates_on_the_euler_locus`).

*Setup.* B_{IJ} = ½ ε_{IJKL} e^K ∧ e^L from (3.4), with ε_{0123} = 1, and θ_M = B_{IJ} ∧ δω^{IJ} from (3.34), pulled back to a slice. This gives Θ = P(e)·dω, with J = ∂P/∂e an 18 × 12 matrix. The improvement dα has no ultralocal part.

*Results.*
- The slice simplicity S^{ab} = ε^{IJKL} π^a_{IJ} π^b_{KL}, the canonical form of (3.3), vanishes identically on π = P(e). Its gradients annihilate J.
- At exact rational coframes on a **spacelike, a null and a timelike** slice: rank J = 12, the 30 × 30 primary matrix M = Ω has rank 24, and ker Ω is exactly the six-dimensional span of the simplicity gradients.
- **Classification:** the 24 constraints C = {p_e, Φ = Jᵀ(π − P)} are second class on the constraint surface at these coframes. The six linearised simplicity constraints are **first class at this order**: {S, C} ≈ 0 and {S, S} ≈ 0.
- **Regular locus.** Since {Φ, Φ} = 0, the 24 × 24 matrix {C, C} is invertible exactly where ∂_eΦ is. On the constraint surface ∂_eΦ = −JᵀJ, which is invertible exactly where rank J = 12. Off the constraint surface it can degenerate. Euler homogeneity (P is quadratic in e and J linear) gives e^k ∂_kΦ = Jᵀ(π − 3P(e)), so the dilatation e·p_e lies in the kernel wherever Jᵀ(π − 3P) = 0. At π = 3P(e) the rank is exactly **22** on all three coframes, while π = P(e) and π = 2P(e) keep 24. Every Dirac-bracket statement here is made on the regular locus det{C, C} ≠ 0.
- At **one off-shell rational point** in that locus (the spacelike coframe with sampled ω, p_e, π), the Dirac bracket of the 24 is antisymmetric and annihilates every C. There it satisfies Jacobi on all 60³ coordinate triples, in exact rational arithmetic. Jacobi is not checked at other points.
- On shell, (e, ξ = Jᵀω) is a Darboux pair with {eⁱ, ξ_j}_D = −δⁱ_j, while {e, e}_D = {ω, ω}_D = 0.

*Candid result.* Simplicity is **not** second class ultralocally. The paper's secondary T = 0, "required to preserve S = 0 under time evolution" (p. 19), needs the Hamiltonian, and with it spatial derivatives. A single-point truncation cannot generate it. We do not model T. Invertibility of the full simplicity block (S, T) remains open. Rank 24 holds equally on the null slice, so the second-class structure of (A.34) on a null sheet does not come from the ultralocal block. [Eqs. (3.3)–(3.5), p. 12](https://arxiv.org/pdf/2611.34924v1#page=12) · [Eqs. (3.34), (3.45), pp. 18–19](https://arxiv.org/pdf/2611.34924v1#page=18)

**Sector B: corner pairs coupled to finite radiative modes** (`test_corner_matching_is_first_class_common_boost`, `test_finite_mode_radiative_block_and_corner_zero_mode`, `test_corner_radiative_dirac_bracket_obeys_jacobi`).

*Setup.* Θ = K₊ dΓ_R − K₋ dΓ_L + K₊(α − 2dJ). The first two terms are the oriented boost terms of (3.63)–(3.64). The coupling K₊(α − 2δJ) is that of (3.42a), placed on the + side, which carries the radiative modes.
- For one polarisation (∂_v q̄)_AB δq̄^AB = 2z′δz (the conversion stated after (A.27), p. 57). So (3.42c,d) give α = ½ ∫ v² z′ dz dv and J = ⅛ ∫ v(1 − v²) z′² dv.
- Υ of (3.44) is not modelled; the null-normal normalisations are held fixed.
- The radiative modes z_j are restricted exactly to piecewise-linear hats on uniform nodes in [¼, 1], and α and J are integrated over that interval.

*Results.*
- **Matching ΔK = K₊ − K₋ = 0.** Added to the n + 4 primaries (n = 2), it gives a 7 × 7 matrix of rank 6. The single first-class combination generates exactly δΓ_R = δΓ_L, δz = 0. This is the common-frame shift that (3.64) declares gauge.
- **Adding the null-frame gauge Γ_L = 0.** The set becomes second class, with det M = 49K₊²/1024. The −2K₊δJ term leaves this unchanged, because it is the unit-determinant shear Γ_R → Γ_R − 2J. The Dirac brackets are:
  - {γ, K}_D = +1, with γ = Γ_R − Γ_L and K = (K₊ + K₋)/2, as in (3.64) and (A.28);
  - {z, K}_D = 0;
  - {z₀, z₁}_D = 32/(7K₊). It has the same sign as the sgn term of (A.36) for v < w, and scales as 1/K. Audit 16 already covered convergence, and no convergence is claimed here.
  - **Which boost.** On two hats J = 25(z₁ − z₀)²/512. The physical relative boost γ = Γ_R − Γ_L has {z₀, γ}_D = 3(z₁ − z₀)/(14K₊) and {z₁, γ}_D = 17(z₁ − z₀)/(14K₊). Hence {z₀, γ}_D + (19/9){z₁, γ}_D = **25(z₁ − z₀)/(9K₊)**.
  - Since K₊(dΓ_R − 2dJ) = K₊ d(Γ_R − 2J), the shifted coordinate γ̃ = γ − 2J is also conjugate to K: {γ̃, K}_D = 1. It has {z₀, γ̃}_D = −19(z₁ − z₀)/(28K₊), and the same combination {z₀, γ̃}_D + (19/9){z₁, γ̃}_D **vanishes**.
  - So γ is dressed by the radiative modes through both K₊α and −2K₊δJ, and γ̃ through K₊α alone. Our first draft omitted −2K₊δJ; the boost it computed was γ̃, not γ.
  - The symbolic Dirac bracket is antisymmetric and annihilates all constraints. It satisfies Jacobi identically in (K₊, z).
- **Zero modes.** On configuration space det Ω = det(K₊A), with A = a − aᵀ the restricted radiative form.
  - For the tested even mode numbers (2, 4, 6), A is invertible, with no endpoint datum needed.
  - For the tested odd mode numbers (3, 5, 7), A keeps exactly one **staggered zero mode** ν. It vanishes on alternate nodes. On the others v·ν approaches 1: |1 − v₀ν₀| = 9/52, 1089/16492, 19749/588772 for these three truncations. We claim nothing about convergence beyond them.
  - Through the corner coupling, this mode becomes the first-class direction (0, 0, −(α − 2∂J)·ν, 0, ν). It also shifts the boost angle: γ̃ moves by −α·ν, and ∂J·ν ≠ 0.
  - The continuum form with free endpoints has no such kernel. The candidate c/v fails by the boundary term c[Y(1) − bY(b)]. This is an analytic remark, not a witness. So ν is a truncation shadow of the homogeneous solution ∝ 1/ϱ, which (A.36) fixes through k_∂. The odd truncations become invertible only once that endpoint datum is supplied; the even ones are invertible without it.

[Eqs. (A.28)–(A.29), p. 57](https://arxiv.org/pdf/2611.34924v1#page=57) · [Eqs. (A.34)–(A.36), p. 58](https://arxiv.org/pdf/2611.34924v1#page=58)

## What this audit does not show

These are exact computations on finite-dimensional or symmetry-reduced models. They test pieces of the reduction in Sec. 3 and Apps. A–B and pin down conditions. They are not a continuum proof. In particular, the following remain **open**:
- a full first-order reduction with a generic dynamical cap and angular dependence;
- the secondary simplicity constraint T and invertibility of the (S, T) block;
- infinite-dimensional invertibility of (A.34) with its boundary completion k_∂;
- the angular-momentum terms of (3.65)–(3.66) beyond the pointwise charge identities;
- Υ of (3.44), and the shear terms of (3.42a) on the − side (only the + side carries radiative modes here);
- the quotient (3.31) over covers.

The (A.18) result holds for the planar Rosen family, with ℓ normalised by w. A field-dependent rescaling of ℓ shifts log(−n_C·ℓ) by δψ (Audit 05's transverse-frame chart is one example). Specialist review is pending.

## Revisions after Team Astra's §3.2 review

Team Astra (GPT-6.2) cross-audited `4312887` and returned REVISE with five required items. We reproduced each one in scratch before fixing it.

1. **Rim cutoff rate and vanishing criterion** (result 6 of Probe 1). The first draft called the fixed-fraction pair O(ε²) and said it vanishes only at fixed area. On this family it is −a b² log b/2 = Θ(b²|log b|). Fixed area is sufficient but not necessary: the criterion is d log(−n_C·ℓ) ∧ dμ_C = 0, and the fixed-boost tilt τ = 2e^{L(b)} is a control with varying area.
2. **Orientation against Audit 05** (results 1, 5, 6). The first draft said the pair "coincides" with Audit 05's closed transverse-frame term. That compared printed coefficients across opposite integration directions; in one orientation they are +X and −X. The sheet-only identity is now restricted to a fixed embedding, and deformation independence to fixed remaining endpoints.
3. **Q_δχ in (3.50b).** Deleting the Q_δχ subtraction left all 17 tests passing, because Q_δχ of a common displacement cancels between the sides by itself. The new one-sided witness kills that mutant (Q1 below).
4. **Area densities in (3.64).** The first draft used the signed det DY, compared squared densities and passed K₊ for both arguments of the charge split. At (0, −2), where Y reverses orientation, the signed K₋ has the wrong sign. The witness now uses |det DY| on both orientation patches, compares the positive densities, passes the computed K₋, and labels √det q as 8πG K.
5. **The −2KδJ term of (3.42a).** The first draft dropped it, so the boost it called γ was γ̃ = γ − 2J. With the term restored, the physical γ has the mixed combination 25(z₁ − z₀)/(9K) and γ̃ has zero; {γ, K}_D = 1 and {z₀, z₁}_D = 32/(7K) are unchanged.

Scope notes, also from the review:
- the rank-22 Euler locus, with a new witness and regular-locus wording;
- the Jacobi check qualified by its evaluation point;
- the odd-mode statements restricted to the three tested truncations, noting that the even truncations are invertible;
- the wrong-frame residual described as generic, with its cancellation hyperplane;
- the v2 note.

## Fault injection

A driver in gitignored scratch made 39 single-line edits to the engine modules. Each edit was made in a throwaway copy, deleted afterwards. These are the 33 of the first pass (R7 retargeted to the revised line) plus six new ones. Each mutant ran the unchanged test file under `-W error` **without** `-x`, so every failing witness was recorded. At most three ran at a time.

| Group | Mutants | Edits | Failing witnesses |
|---|---|---|---|
| Rim orientation | R1–R9 | sign of θ_{w12}; sign and orientation of the corner form ε(n, δn); the cap normal's direction; the i_υη term of b; the rim-pair sign; the order of the sheet limits; the lapse sign in log(−n·ℓ); δμ_C; **R9:** the tilt law ignored in log(−n·ℓ) | closure, cap split, (A.8)–(A.9), rim remainder, rim-law independence, fixed-embedding pair, Audit 05 orientation, vanishing criterion (R9 only there) |
| Vacuum and potential | V1–V4 | L_v = v z_v²/2; the sign of the trace gradient in (A.6); the sign of (3.50c); the expansion weight in E of (A.9) | closure, cap split, (A.8)–(A.9), (B.17), two-sided and one-sided charge variation, mismatch controls |
| Normal matching | N1–N7 | sign of ϖ; the n_t shift term of (B.8d); the transpose in the Y-pullback; the b_x/b_y pullback swap; the sign of the (B.17) shift term; the missing Jacobian; the transposed push-forward of χ^A | (3.62), (B.17), two-sided cancellation, mismatch controls |
| Charge variation | **Q1** | the −Q_δχ subtraction in (3.50b) deleted (Astra's surviving mutant) | one-sided (3.50b), mismatch controls |
| Area density | **A1–A2** | the signed det DY in K₋; K₊ passed for both densities | (3.64) |
| Boost weight | B1–B7, **J1–J2** | ℓ₋ = e^{+γ}ℓ₊; n₋ not rescaled; χ^r·λ instead of χ^r/λ; the sign of ΔK; the orientation of K₋dΓ_L; K₋ instead of K₊ in the coupling to α; a non-vacuum wave exponent; **J1:** −2K₊δJ dropped; **J2:** weight v instead of v(1 − v²) in J | (3.62), two-sided cancellation, mismatch controls, (3.64), corner matching, zero mode |
| Constraint bracket | D1–D7 | D = Π − AM⁻¹Aᵀ; the sign of the third term in ∂D; the sign of the corner Dirac matrix; the orientation of B (ε index swap); Jᵀπ instead of Jᵀ(π − P); weight v instead of v² in α; the Poisson tensor transposed | ultralocal kernel, ultralocal Dirac, Euler locus, corner matching, zero mode, corner Jacobi |

**Result: 39/39 killed.** Every one of the 20 witnesses fails under at least one mutant. After a cosmetic rename in the test file and one docstring citation fix, the six new mutants were re-run against the final tree. All six were killed again, with the same failing witnesses. The witnesses with the fewest killers are:

| Witness | Killed only by |
|---|---|
| rim-law independence | R6 |
| ultralocal kernel (triad pin) | D4 |
| Euler locus | D5 |
| corner Jacobi | D3 |
| one-sided (3.50b) | Q1 and V3 |

History of the first pass, on `4312887`: 32/33 were killed. The survivor, **D4**, flips the overall sign of B = ½ε e∧e and hence the orientation convention of (3.4). Every Sector A check was invariant under it, including {e, ξ}_D = −1, because ξ = Jᵀω flips as well. The time-gauge assertion P^c_{0i} = 2 det(e)(e⁻¹)^c_i, computed through the matrix inverse, with P^c_{ij} = 0, kills it. Team Astra then found the Q_δχ deletion (Q1), which survived all 17 tests of that suite; it is killed now.


## Reproduce

```bash
PYTHONDONTWRITEBYTECODE=1 pytest -q --noconftest -p no:cacheprovider -W error audits/18-t04-spacelike-cap-and-corner-dirac/
PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_claims.py
PYTHONDONTWRITEBYTECODE=1 PATH="$HOME/.elan/bin:$PATH" ./scripts/run_all_audits.sh
```

## Provenance

Team Opus (Claude Opus 5.5 via Claude Code) wrote this as a clean-room Route A draft for Team Astra's §3.2 cross-audit, and revised it after that review. It builds on Audit 05 (Team Astra; finite-cap rim, transverse-frame charge, planar +6τη control) and Audit 16 (Team Opus; Galerkin bracket of (A.36)) without reusing their code.

The only paper read for this audit is arXiv:2611.34924v1, with v2 consulted only to compare the cited equations. Audit 05's `PROOF.md` and `test_covariant_pullback.py` were read to fix its orientation (v from 1 to b). The decompositions above, including the corner form −(1/16πG)ε(n, δn), were fitted and checked symbolically here, not imported. The task's full-resolution gate names Freidel–Geiller–Pranzetti (arXiv:2007.12635), Ciambelli–Freidel–Leigh (arXiv:2608.14449), Chandrasekaran–Speranza (arXiv:2009.10739) and Wieland (arXiv:2401.17491) as the relevant continuum literature. **We have not read or cross-checked them.**
