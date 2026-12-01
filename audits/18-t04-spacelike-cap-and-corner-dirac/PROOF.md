# Audit 18 — Dynamical spacelike cap (A.18), curved corners and the corner Dirac matrix (C01 / T04 Phase 2)

Team Opus · Campaign 001 · T04 / C01 · 1 December 2026

**Target.** Claim `C01`, task `T04` (Phase 2). The audit extends [Audit 05](../05-finite-cap-rim/PROOF.md) and duplicates none of its tests. Audit 05 varied the rim law (fixed fraction, fixed area, fixed affine reading) on the null sheet alone, never including the cap Σ_b itself. It used a one-dimensional tilted cut and did not touch the constraint algebra. All three probes here go past it.

**Primary source.** V. Chandrasekaran, arXiv:2611.34924v1. The text was extracted from the PDF, and pp. 56 and 63 were also rendered as images to resolve layout. We used Sec. 3 (pp. 11–24): Eqs. (3.3)–(3.5), (3.12), (3.15a,b), (3.16), (3.18), (3.34)–(3.35), (3.42a–c), (3.45), (3.50a–c), (3.51), (3.56a), (3.61)–(3.66). We used App. A (pp. 54–59): Eqs. (A.6)–(A.10), (A.14), (A.17a–c), **(A.18)**, (A.28)–(A.29), (A.34)–(A.36). We used App. B (pp. 60–63): Eqs. (B.1)–(B.2), (B.8d), (B.16)–(B.21). Every citation below was checked against the PDF, not quoted from memory. [Sec. 3, p. 11](https://arxiv.org/pdf/2611.34924v1#page=11) · [App. A, p. 54](https://arxiv.org/pdf/2611.34924v1#page=54) · [App. B, p. 60](https://arxiv.org/pdf/2611.34924v1#page=60)

**Layer 1.** There are 17 flat pytest witnesses in `test_spacelike_cap_dirac.py`. They run on four modules:

- `covariant_kernel.py`: Christoffels, the potential (A.6) and the charge (3.50c);
- `joint_cap.py`: Probe 1;
- `curved_corner.py`: Probe 2;
- `corner_dirac.py`: Probe 3.

Every assertion is an exact SymPy identity or an exact rational evaluation, and nothing is sampled at random. There are no floats and no skips. The suite runs under `-W error`. Densities carry a factor 16πG_N, as in Audit 05. Fault injection is summarised at the end.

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
   - On-shell closure is what makes ∫_{N∪Σ}θ independent of where the rim sits and of the cap's shape. The improvement dα of (3.34) is a smooth 2-form across the rim, so it adds no rim term to the joint integral either.
2. **Sheet decomposition** (`test_null_sheet_potential_obeys_A8_A9`). The paper's (A.8)–(A.9) hold pointwise and exactly for the dynamical variation:
   $$\theta|_N=\delta(\kappa\eta)/8\pi G+db+E,$$
   with E and b exactly as printed. The variation switches on δκ = −e^{−L}∂_vξ, so the δ(κη) term is exercised. [Eqs. (A.6)–(A.10), p. 55](https://arxiv.org/pdf/2611.34924v1#page=55)
3. **Cap decomposition** (`test_cap_potential_splits_into_adm_and_corner_form`). Fitting with constant coefficients, then checking exactly, gives
   $$16\pi G\,\theta|_\Sigma=2\,\delta(\sqrt\gamma K)+\sqrt\gamma\,(K^{ij}-K\gamma^{ij})\delta\gamma_{ij}-\partial_v\!\left[\epsilon_{12cd}n^c\delta n^d\right].$$
   That is, θ|_Σ = δ(Kε_Σ)/8πG + π^{ij}δγ_ij + dC_Σ, with C_Σ = −(1/16πG) ε_{abcd} n^c δn^d. The corner form vanishes identically at fixed embedding, because δn ∥ n there. It is non-zero once the cap moves.
4. **The rim remainder is (A.18)** (`test_rim_remainder_is_the_A18_joint_term`). Stokes leaves the rim two-form C_Σ − b_N at v = b. Exactly:
   $$C_\Sigma-b_N=\frac{1}{8\pi G}\Big[\mu_C\,\delta\log(-n_C\!\cdot\ell)-\delta\mu_C\Big]=\delta\Big[\frac{\mu_C(\log(-n_C\!\cdot\ell)-1)}{8\pi G}\Big]-\frac{1}{8\pi G}\log(-n_C\!\cdot\ell)\,\delta\mu_C .$$
   - The exact pieces have the form of the variation of the joint term μ log(−n·ℓ)/8πG in (3.15a) and of a cut-area term like those in (3.15b).
   - What remains is precisely (A.18), −(ε_C/8πG) ∫_C log(−n_C·ℓ) δμ_C, with **ε_C = +1** for the orientation above.
   - The computed δμ_C = b²δA + 2Ab χ^v is (A.17c) with δb = χ^v.
   - At the rim −n_C·ℓ = √(−H′/2F). The normal satisfies (3.12): n_C = ℓ/(2(−n_C·ℓ)) − (n_C·ℓ) ∂_w.
   - The cap tilt ∂_wχ^v enters δ log(−n_C·ℓ) with coefficient P²/2, but does not enter δμ_C.

   [Eqs. (A.17)–(A.18), p. 56](https://arxiv.org/pdf/2611.34924v1#page=56) · [Eqs. (3.12), (3.15a,b), pp. 13–14](https://arxiv.org/pdf/2611.34924v1#page=13)
5. **Exact rim cancellation for the joint hypersurface** (`test_joint_two_form_is_rim_law_independent`). On the three-parameter family z = a log v + c, L = (a²/4) log v, the joint form Ω = d(Θ_N + Θ_Σ) is identical under all three rim laws: fixed fraction b, fixed area Ab² = C, and fixed affine reading u(b) = u_C as in (A.17b). The sheet-only Ω does depend on the rim law. So the v = b rim terms found in Audit 05 cancel exactly against the cap. In this chart the result follows at once from θ_{w12} ≡ 0; it is checked here as an integrated identity, not presented as a deeper result.
6. **What survives at the rim** (`test_fixed_fraction_rim_pair_equals_audit05_endpoint_term`, `test_A18_pair_vanishes_only_at_fixed_cap_area`).
   - The canonical split, Ω = Ω_E(sheet) + Ω_ADM(cap) + Ω_rim, leaves the rim pair −(1/8πG) δlog(−n_C·ℓ) ∧ δμ_C.
   - **Fixed fraction**, the paper's own ε-cap (3.18), b = ε: with the cap fixed, Ω_N − Ω_E equals this pair, and it equals b² δL(b) ∧ δA in scaled units. This coincides with the rim value of Audit 05's "closed transverse-frame endpoint term" −[v²DA∧DL]. The identification uses Audit 05's printed decomposition of Ω_w − ω₁₄. We did not recompute ω₁₄, which differs from Ω_E by Audit 05's shear rim term. The pair is O(ε²) and couples the corner area to the shear through the lapse, δL(b) = −½∫_b^1 v z_v δz_v dv. On the (A, a) pair it equals a log 2/8 at b = ½.
   - **Fixed cap area:** δμ_C = 0, so the pair vanishes identically.
   - **Fixed affine reading:** the pair is non-zero.
   - **Tilting cap at fixed fraction:** the (A, τ) component is b²/τ ≠ 0.
   - **Condition pinpointed.** The radiative and ADM forms alone give the full symplectic form only if the rim area is fixed. Otherwise the pair (log(−n_C·ℓ), μ_C/8πG) is an additional rim edge mode, the rim analogue of the corner pair (K, λ). It vanishes as ε → 0, consistent with p. 14's remark that the cap and joint integrals vanish as the caps shrink. [Eq. (3.18) and the text after (3.16), p. 14](https://arxiv.org/pdf/2611.34924v1#page=14)

**Scope of Probe 1.**
- The family has no angular dependence, so the δt̃ ∧ δs sector of (A.14) and the angular embedding (A.17a) are not tested here; Probe 2 covers angular structure.
- The 2-form identity Ω_N − Ω_E = (rim pair) is checked only at fixed embedding. With a moving embedding it follows from the potential-level identity with arbitrary χ, but is not computed separately.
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
- With matched data, K₊ = √det q₊ and K₋ = |det DY| Y*√det q₋ agree per unit d²y. So K₊δΓ_R − K₋δΓ_L = K δγ + ½ΔK(δΓ_R + δΓ_L) gives zero charge for a common shift, which is (3.64).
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
- Both Q_χ and δH_χ = δQ − Q_δχ − i_χθ (3.50b,c) cancel pointwise and exactly once the Jacobian and the opposite orientation are included.
- **Controls:**
  - With induced metrics matched but normal derivatives mismatched (a → a + sη(r − b)), the charge still agrees, but δH leaves exactly **2η c(b)(τ + b_x h₁)**. At a planar cut with c(0) = 3 this reduces to Audit 05's +6τη.
  - Transporting χ without the relative boost leaves a residual proportional to λ − 1. It vanishes at λ = 1 and not otherwise.
- **Scope.** This curved-cut cancellation test uses an affine Y; the curved Y is covered by the (3.62) test. The angular-momentum bookkeeping (3.65)–(3.66), with J_±^A and δB_S, is tested only through these pointwise charge identities.

[Eqs. (3.50a–c), p. 20](https://arxiv.org/pdf/2611.34924v1#page=20) · [Eqs. (3.65)–(3.66), p. 24](https://arxiv.org/pdf/2611.34924v1#page=24)


## 3. Finite-mode constraint algebra and Dirac brackets

**Conventions.** A first-order Lagrangian Θ_i dx^i gives primaries φ_i = p_i − Θ_i, with M_ij = {φ_i, φ_j} = Ω_ij. The bracket is Π = +Ω⁻¹, so {q, p} = +1, the sign of (A.36) and of Audits 08 and 16. The Dirac matrix on coordinates is D = Π + A M⁻¹ Aᵀ, with A_{zα} = {z, C_α}.

**Sector A: one spatial point** (`test_ultralocal_simplicity_is_the_first_class_kernel`, `test_ultralocal_second_class_dirac_bracket`).

*Setup.* B_{IJ} = ½ ε_{IJKL} e^K ∧ e^L from (3.4), with ε_{0123} = 1, and θ_M = B_{IJ} ∧ δω^{IJ} from (3.34), pulled back to a slice. This gives Θ = P(e)·dω, with J = ∂P/∂e an 18 × 12 matrix. The improvement dα has no ultralocal part.

*Results.*
- The slice simplicity S^{ab} = ε^{IJKL} π^a_{IJ} π^b_{KL}, the canonical form of (3.3), vanishes identically on π = P(e). Its gradients annihilate J.
- At exact rational coframes on a **spacelike, a null and a timelike** slice: rank J = 12, rank M = 24, and ker M is exactly the six-dimensional span of the simplicity gradients.
- **Classification:** the 24 constraints {p_e, Jᵀ(π − P)} are second class. The six linearised simplicity constraints are **first class at this order**: {S, C} ≈ 0 and {S, S} ≈ 0.
- The Dirac bracket of the 24 is antisymmetric and annihilates every C. It satisfies Jacobi on **all 60³ coordinate triples**, checked in exact rational arithmetic at an off-shell point.
- On shell, (e, ξ = Jᵀω) is a Darboux pair with {eⁱ, ξ_j}_D = −δⁱ_j, while {e, e}_D = {ω, ω}_D = 0.

*Candid result.* Simplicity is **not** second class ultralocally. The paper's secondary T = 0, "required to preserve S = 0 under time evolution" (p. 19), needs the Hamiltonian, and with it spatial derivatives. A single-point truncation cannot generate it. We do not model T. Invertibility of the full simplicity block (S, T) remains open. Rank 24 holds equally on the null slice, so the second-class structure of (A.34) on a null sheet does not come from the ultralocal block. [Eqs. (3.3)–(3.5), p. 12](https://arxiv.org/pdf/2611.34924v1#page=12) · [Eqs. (3.34), (3.45), pp. 18–19](https://arxiv.org/pdf/2611.34924v1#page=18)

**Sector B: corner pairs coupled to finite radiative modes** (`test_corner_matching_is_first_class_common_boost`, `test_finite_mode_radiative_block_and_corner_zero_mode`, `test_corner_radiative_dirac_bracket_obeys_jacobi`).

*Setup.* Θ = K₊ dΓ_R − K₋ dΓ_L + K₊ α. The first two terms are the oriented boost terms of (3.63)–(3.64). The coupling K₊α comes from (3.42b), with α = ½ ∫ v² z′ dz dv, i.e. (3.42c) for one polarisation. The radiative modes z_j are restricted exactly to piecewise-linear hats on uniform nodes in [¼, 1].

*Results.*
- **Matching ΔK = K₊ − K₋ = 0.** Added to the n + 4 primaries (n = 2), it gives a 7 × 7 matrix of rank 6. The single first-class combination generates exactly δΓ_R = δΓ_L, δz = 0. This is the common-frame shift that (3.64) declares gauge.
- **Adding the null-frame gauge Γ_L = 0.** The set becomes second class, with det M = 49K₊²/1024. The Dirac brackets are:
  - {γ, K}_D = +1, with γ = Γ_R − Γ_L and K = (K₊ + K₋)/2, as in (3.64) and (A.28);
  - {z, K}_D = 0;
  - {z₀, z₁}_D = 32/(7K₊). It has the same sign as the sgn term of (A.36) for v < w, and scales as 1/K. Audit 16 already covered convergence, and no convergence is claimed here.
  - {z_j, γ}_D ≠ 0. The coupling δK ∧ α dresses the relative boost by the radiative modes.
  - The symbolic Dirac bracket is antisymmetric and annihilates all constraints. It satisfies Jacobi identically in (K₊, z).
- **Zero modes.** On configuration space det Ω = det(K₊A), with A = a − aᵀ the restricted radiative form.
  - For even mode number (2, 4, 6), A is invertible.
  - For odd mode number (3, 5, 7), A keeps exactly one **staggered zero mode** ν. It vanishes on alternate nodes, and on the others v·ν → 1, with |1 − v₀ν₀| = 9/52, then decreasing.
  - Through the corner coupling, this mode becomes the first-class direction (0, 0, −α·ν, 0, ν), which also shifts the boost angle.
  - The continuum form with free endpoints has no such kernel. The candidate c/v fails by the boundary term c[Y(1) − bY(b)]. This is an analytic remark, not a witness. So ν is a truncation shadow of the homogeneous solution ∝ 1/ϱ, which (A.36) fixes through k_∂. The finite system is invertible only once that endpoint datum is supplied.

[Eqs. (A.28)–(A.29), p. 57](https://arxiv.org/pdf/2611.34924v1#page=57) · [Eqs. (A.34)–(A.36), p. 58](https://arxiv.org/pdf/2611.34924v1#page=58)

## What this audit does not show

These are exact computations on finite-dimensional or symmetry-reduced models. They test pieces of the reduction in Sec. 3 and Apps. A–B and pin down conditions. They are not a continuum proof. In particular, the following remain **open**:
- a full first-order reduction with a generic dynamical cap and angular dependence;
- the secondary simplicity constraint T and invertibility of the (S, T) block;
- infinite-dimensional invertibility of (A.34) with its boundary completion k_∂;
- the angular-momentum terms of (3.65)–(3.66) beyond the pointwise charge identities;
- the quotient (3.31) over covers.

The (A.18) result holds for the planar Rosen family, with ℓ normalised by w. A field-dependent rescaling of ℓ shifts log(−n_C·ℓ) by δψ (Audit 05's transverse-frame chart is one example). Specialist review is pending.

## Fault injection

A driver in gitignored scratch made 33 single-line edits to the engine modules, each in a throwaway copy that was deleted afterwards. Each mutant ran `pytest -x -W error` on the unchanged test file, at most three at a time.

| Group | Mutants | Edits | First failing witness |
|---|---|---|---|
| Rim orientation | R1–R8 | sign of θ_{w12}; sign and orientation of the corner form ε(n, δn); the cap normal's direction; the i_υη term of b; the rim-pair sign; the order of the sheet limits; the lapse sign in log(−n·ℓ); δμ_C | closure, cap split, (A.8)–(A.9), rim remainder, rim-law independence, fixed-fraction pair |
| Vacuum and potential | V1–V4 | L_v = v z_v²/2; the sign of the trace gradient in (A.6); the sign of (3.50c); the expansion weight in E of (A.9) | closure, (B.17), (A.8)–(A.9) |
| Normal matching | N1–N7 | sign of ϖ; the n_t shift term of (B.8d); the transpose in the Y-pullback; the b_x/b_y pullback swap; the sign of the (B.17) shift term; the missing Jacobian; the transposed push-forward of χ^A | (3.62), (B.17), two-sided cancellation |
| Boost weight | B1–B7 | ℓ₋ = e^{+γ}ℓ₊; n₋ not rescaled; χ^r·λ instead of χ^r/λ; the sign of ΔK; the orientation of K₋dΓ_L; K₋ instead of K₊ in the coupling to α; a non-vacuum wave exponent | (3.62), two-sided cancellation, (3.64), corner matching |
| Constraint bracket | D1–D7 | D = Π − AM⁻¹Aᵀ; the sign of the third term in ∂D; the sign of the corner Dirac matrix; the orientation of B (ε index swap); Jᵀπ instead of Jᵀ(π − P); weight v instead of v² in α; the Poisson tensor transposed | ultralocal Dirac, corner matching |

**First pass: 32/33 killed.** The survivor was **D4**, which flips the overall sign of B = ½ε e∧e and hence the orientation convention of (3.4). Every Sector A check was invariant under it, including {e, ξ}_D = −1, because ξ = Jᵀω flips as well.

We added one physics assertion: in time gauge, P^c_{0i} = 2 det(e)(e⁻¹)^c_i, the densitised triad, computed through the matrix inverse. P^c_{ij} = 0. Re-running D4 against the strengthened suite killed it (**33/33**).

Targeted runs then confirmed that every one of the 17 witnesses fails under at least one mutant. The five witnesses that never failed first under `-x` fail as follows: the A.18-pair test under R5, the curved-cut controls under N6, the finite-mode test under D6, the corner Jacobi test under D3, and the strengthened ultralocal test under D4.


## Reproduce

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -B -m pytest -q -p no:cacheprovider -W error audits/18-t04-spacelike-cap-and-corner-dirac
PYTHONDONTWRITEBYTECODE=1 PATH="$HOME/.elan/bin:$PATH" ./scripts/run_all_audits.sh
```

## Provenance

Team Opus (Claude Opus 5.5 via Claude Code) wrote this as a clean-room Route A draft for Team Astra's §3.2 cross-audit. It builds on Audit 05 (Team Astra; finite-cap rim, transverse-frame charge, planar +6τη control) and Audit 16 (Team Opus; Galerkin bracket of (A.36)) without reusing their code.

The only source read for this audit is arXiv:2611.34924v1. The decompositions above, including the corner form −(1/16πG)ε(n, δn), were fitted and checked symbolically here, not imported. The task's full-resolution gate names Freidel–Geiller–Pranzetti (arXiv:2007.12635), Ciambelli–Freidel–Leigh (arXiv:2608.14449), Chandrasekaran–Speranza (arXiv:2009.10739) and Wieland (arXiv:2401.17491) as the relevant continuum literature. **We have not read or cross-checked them.**
