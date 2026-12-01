# Audit 20 · Canonical pairs on the expanding null cone (A.4) and the foliation cocycle (Sec. 4.2)

The 30 November revision of Chandrasekaran's paper adds two constructions. Appendix A.4 turns the conformal metric on an incoming null cone into canonical pairs (Q, P) through a characteristic boundary value problem on a triangle. It then shifts the corner momenta so that the area density K(y) decouples. Section 4.2 compares two foliations and shows that their reduced Hamiltonians differ by a c-number ċ(t), whose phase cancels against the boundary phase. Section 7.4 concedes that operator ordering can still change amplitudes. This audit checks both constructions at Layer 1: signs, constants, boundary terms, bounds and hypotheses. It uses exact SymPy identities, a second-order characteristic solver on the hyperbolic plane, and finite quantum models. [Primary paper, v2](https://arxiv.org/abs/2611.34924v2)

**Primary source.** V. Chandrasekaran, arXiv:2611.34924v2. The text was extracted from the PDF, and pp. 28, 29, 31, 62, 64–70, 78 and 79 were rendered as images to resolve layout. Every equation below was checked against those pages. We used:

- Sec. 3: (3.52), (3.53a), (3.53b);
- Sec. 4: (4.4)–(4.6), (4.7a), (4.7b), (4.8a)–(4.8c), (4.9), (4.11), (4.15a)–(4.15c);
- Sec. 7.4, p. 62;
- App. A: (A.13), (A.14), (A.17a)–(A.17c), (A.18), (A.28), (A.30a), (A.30b), (A.34)–(A.36), (A.43)–(A.48b) and Fig. 36;
- App. C.3: (C.19a)–(C.20c).

[Sec. 4.2, pp. 28–29](https://arxiv.org/pdf/2611.34924v2#page=28) · [Eqs. (4.15a)–(4.15c), p. 31](https://arxiv.org/pdf/2611.34924v2#page=31) · [Sec. 7.4, p. 62](https://arxiv.org/pdf/2611.34924v2#page=62) · [App. A.2, p. 64](https://arxiv.org/pdf/2611.34924v2#page=64) · [App. A.4, pp. 68–70](https://arxiv.org/pdf/2611.34924v2#page=68) · [App. C.3, pp. 78–79, with (C.20a)–(C.20c) on p. 79](https://arxiv.org/pdf/2611.34924v2#page=78)

**Conventions.**

- Everything is per angle y.
- κ = ϱ_S²/(16πG_N), ρ = ϱ_S² and K = ϱ_S²/(8πG_N) = 2κ.
- On the triangle, w = 1 − r − l and a = 1 − ε, with fibre metric g = diag(1, e^{2z¹}) from (4.15c).
- The closure and shift tests set 16πG_N = 1, so κ = ρ and K = 2ρ.
- (A.14) carries ε₀δλ ∧ δ(ϱ_S²)/(16πG_N) on each branch j = L, R. Their sum is the single ε₀δλ ∧ δK of (A.16).
- We write Ω₊ for the radiative two-form with the positive measure ∫_ε^1 dv on the generator. This is the orientation of the potential (A.30a), whose Dirac reduction is (A.34)–(A.36).
- (A.14) instead integrates ∫_1^{b_j}. For the incoming cone of A.4, b_j = ε < 1, so (A.14)'s radiative block equals −Ω₊.
- The Poisson tensor is Π = +Ω⁻¹, so Ω = dp∧dq gives {q, p} = +1. This is the convention of Audits 08, 16 and 18, under which Ω₊ reproduces (A.36).

## Findings

1. **(A.43)–(A.47) are correct as printed.**
   - The variation of (A.43) gives (A.44). The outward boundary fluxes are (A.45a) on w = ε and (A.45c) on the two axes, with the printed signs and the orientation v: 1 → ε.
   - The hypotenuse form ∫δP∧δQ equals the radiative part of (A.14) on a curved, two-polarization nonlinear family, to 4 × 10⁻⁵.
   - The derivative bounds (A.47) hold. For ε ≤ ½ the ε⁻² rate in the forward bound is attained within a factor of 2, so the rate is sharp as ε → 0.
2. **Orientation: A.4's P is minus the momentum conjugate to Q under the paper's own bracket (A.36).**
   - Exactly, {Q_f, P_g} = −∫fg dr from the (A.36) kernel, with {Q, Q} = {P, P} = 0.
   - A.4 inherits the ∫_1^ε orientation of (A.14), which is opposite to that of (A.30a)/(A.36).
   - With (A.36), the canonical pair is (Q, −P). The canonical p_j of (4.11) should be the mode coefficient of −P, with the centers p_j⁰ of (4.9) transformed with it.
   - Reversing (A.45c) alone is not a remedy. (A.45a) + (A.45c) = δS_on-shell is Stokes' identity for the printed action (A.43), and flipping one flux breaks it.
3. **Closedness.** A.4 keeps the outer cuts at v_j = ε while x varies, and states that subtracting closed forms from (A.14) leaves a closed two-form.
   - In the K sector (Y fixed), (A.14) is closed only for outer cuts at fixed *physical area*.
   - At fixed v = ε it is not closed. With the rim term R = (ε³/4) δK ∧ g(∂_v z, δz)|_{v=ε}, dΩ_literal = −dR ≠ 0 and d(Ω_literal + R) = 0. R is the S05 F15 term; Audit 05 found the same defect for v1's cap (3.18).
   - With the rim term included, the remainder is closed and A.4's conclusion stands. The term is of the form δx∧(·), so the momentum shift absorbs it.
4. **The momentum shift is explicit in the K sector.** The remainder is R = δF ∧ δρ (16πG_N = 1), with F = S_on-shell[Z] + Σ_j J₊[z_j] and J₊ = ½∫_ε^1 v³|∂_v z|²_g dv.
   - The momentum conjugate to ρ shifts by F. Because (A.16) has δλ ∧ δK with K = 2ρ, the corner angle conjugate to K shifts by **F/2**: it becomes λ − γ + F/2 with (A.28). The paper's A(x, z) is F/2 in this sector.
   - The paper's geodesic-homotopy recipe reproduces F to 4 × 10⁻⁷.
   - Any other contraction gives the same F, so the geodesic is a convenient choice, not an essential one.
5. **Half side.** For a single cone, Q and P are even about r = a/2, and half the side carries one copy. Recovering a C¹ profile from half-side data also requires Q′(a/2) = 0, and P′(a/2) = 0 for C². That is a parity condition the text leaves implicit.
6. **(A.48) and C.3 are correct.** The algebraic compactification (A.48b) is what makes the C.3 cutoff extension work: an exponential compactification fails for the Schwartz function sech ξ.
7. **Sec. 4.2 is correct classically.** H′_c − H_c = ċ(t) is φ-independent, and (4.8b)–(4.8c) cancel. The derivation uses one canonical chart for both foliations and foliations that agree at the corner.
8. **Quantization.**
   - Any linear ordering with Q(1) = 1 cancels the cocycle exactly.
   - Ordering changes the amplitude on each foliation by more than a phase.
   - Weyl quantization in two charts related by a nonlinear canonical map differs by an O(ℏ²) *operator*, (ℏ²/4)g″(q̂).
   - This is the distinction Sec. 7.4 draws. If both foliations are quantized in one common chart, even a nonlinear one, their difference stays the scalar ċ. If they are reordered independently in different charts, the difference can be noncentral.
   - A foliation change that reaches the corner contributes ∫η K, which is a phase only for uniform η at fixed area.
   - The constraint-first comparator, the Virasoro central term (m³ − m)/12, is not a coboundary.

## Revision after Team Astra's cross-audit

Team Astra's §3.2 cross-audit of `71dcd78` returned REVISE. It independently confirmed the {Q_f, P_g} = −∫fg sign, the fixed-v closure defect, the classical shift, the Virasoro (m³ − m)/12 and the App. C.3 compactification. This revision answers each point.

1. **Corner shift normalization (Sec. 6).** The remainder is δF ∧ δρ with F = S_on-shell + Σ_j J₊; the numerical F is unchanged. The momentum conjugate to ρ shifts by F, and the corner angle conjugate to K shifts by F/2 (λ − γ + F/2). Witness 10 now checks the two-branch normalization.
2. **Sign label of the closure defect (Sec. 5).** dΩ_literal = −dR and d(Ω_literal + R) = 0. The code was right; the table, the manifest and the test comment had the sign of the label wrong. Witness 9 now measures dR directly and checks Team Astra's flat profile (+1/64, −1/64).
3. **Remedy for the bracket sign (Sec. 2).** The finding stands. The remedy is to take p_j in (4.11) as the mode coefficient of −P. The earlier alternative, reversing (A.45c), is withdrawn, because it breaks Stokes' identity for (A.43).
4. **Sharpness (Sec. 3).** (1 + 2ε²)/(2ε²) is the supremum only for ε ≤ ½. For ε > ½ it is 2/ε − 1, which witness 7 now checks at ε = ¾ (5/3). The inverse-chart Lipschitz remark is withdrawn.
5. **Weyl comparison and Sec. 7.4 (Sec. 9).** The identity is now labeled correctly: the second term on the left is the new-chart quantization of P³. The text now states the distinction Sec. 7.4 draws between one common chart and independent reordering in different charts.
6. **Four surviving mutants.** A1–A4 survived on the `71dcd78` tests (re-run here) and are killed now; see the catalogue.
7. **Page citations.** (4.15c) is on p. 31 and (C.20a)–(C.20c) on p. 79. `hyperbolic.py` had cited p. 30.
8. **Self-comparison.** The tautological `Zc[0, 0] == Zc[0, 0]` assertion in witness 5 is removed. Its endpoint checks are kept.

We also found and fixed a stale comment in witness 9, which quoted |pred| = 9.4 × 10⁻³ instead of the measured 0.065. Its non-vacuity threshold was raised from 5 × 10⁻³ to 3 × 10⁻².

## Part I · App. A.4 (claim C01)

### 1. Field equation and boundary variation (witness 1)

These checks are symbolic.

- **(4.15) and the connection.** (4.15a) has unit determinant, and (4.15b) gives exactly diag(1, e^{2z¹}), with Gauss curvature −1. The nonzero Christoffel symbols are Γ¹₂₂ = −e^{2z¹} and Γ²₁₂ = Γ²₂₁ = 1.
- **Field equation.** For general Z(r, l), SymPy's `euler_equations` applied to the integrand w² g(∂_r Z, ∂_l Z) of (A.43) gives E = −2w² g [∇_r ∂_l Z − (∂_r Z + ∂_l Z)/w]. This is (A.44).
- **Divergence identity.** δL − E·δZ = ∂_r F^r + ∂_l F^l holds pointwise, with F^r = w² g(δZ, ∂_l Z) and F^l = w² g(∂_r Z, δZ).
- **(A.46).** ∇_l(w∂_r Z) − ∂_l Z = w × (A.44 residual), and likewise ∇_r(w∂_l Z) − ∂_r Z. Both use the symmetry of Γ, i.e. zero torsion.
- **Stokes split.** With polynomial fields and a constant metric at ε = 1/4, the triangle integral splits exactly into three outward fluxes:
  - +ε² ∫ g((∂_r + ∂_l)Z, δZ) on l = a − r, which is (A.45a);
  - −∫(1 − r)² g(∂_r Z, δZ) on l = 0, which equals −∫_1^ε v² g(∂_v z_L, δz_L) dv after v = 1 − r. This is (A.45c), sign and orientation included;
  - the same for the r = 0 side.
- **(A.45b) and Fig. 36.** P is the normal derivative along the orange arrow ∂_r + ∂_l, with prefactor ε²ϱ_S²/(16πG_N). Audit 19 also derived (A.44) from (A.43); this derivation is independent. [Eqs. (A.43)–(A.46), pp. 68–69](https://arxiv.org/pdf/2611.34924v2#page=68)

**Solver.** A box scheme solves both directions.

- **Forward (Goursat).** Axis data give Z on the triangle.
- **Backward (Cauchy).** (Q, P) on w = ε give Z. The scheme starts from a second-order Taylor line that uses (A.44) at w = ε.
- **Accuracy.** Each cell is solved by 12 fixed-point iterations of an implicit midpoint rule. On the exact curved solution Z = γ(U), with γ the unit-speed geodesic x = tanh U, y = sech U and wU = F(r) + G(l), the field error is 4.0 × 10⁻⁵ → 9.9 × 10⁻⁶ (ratio 4.0), and P converges with ratio 3.97 (witness 2).
- **Round trips (witness 5).** Both directions round-trip at second order, including large data. The outer-cut identities z_R(ε) = Q(0) and z_L(ε) = Q(a) hold.

### 2. The hypotenuse form is (A.14), and it is −Ω₊ (witnesses 3, 4)

**Nonlinear test.** Take two-parameter families of two-polarization profiles z_L, z_R with a common value at S, ε = 0.35, κ = 1.3.

- Richardson extrapolation from N = 128 and 256 gives ∫_0^a(δ₁P·δ₂Q − δ₂P·δ₁Q) dr = 0.408712.
- (A.14)'s radiative block is 0.408730 (Gauss–Legendre on the analytic axis data), so the relative difference is 4 × 10⁻⁵.
- The ratio to Ω₊ is −1 to 2 × 10⁻⁴.
- Dropping Γ from ∇_v changes the axis form by more than 5%. The curvature of (4.15c) is used, not just the flat part.

**Exact test.** Take the flat, linear, single-cone line, with x = vz and the (A.36) kernel {x(v), x(w)} = −sgn(v − w)/(4κ).

- The line data are εQ(r) = x(1 − r) + x(ε + r) − x(1) and P = κε[2Q − x′(1 − r) − x′(ε + r)]. The test re-derives these from the closed-form symmetric solution wZ = x(1 − r) + x(1 − l) − x(1).
- Smear with polynomial bumps supported in (1/12, 1/4) ⊂ (0, a/2), at ε = 1/3.
- Then {Q_f, P_g} = −∫fg (= −163/4469659729920), {Q_f, Q_g} = 0 and {P_f, P_g} = 0, all exactly, for symbolic κ.
- The boundary completion k_∂ of (A.36) does not affect the sign. In this one-polarization model a homogeneous antisymmetric completion has the form c(w)/v = −c(v)/w, which forces it to vanish. The point term x(1) also cancels in all three brackets, which is why mutant D3 below survived round 1.

**Why.** By Stokes on the triangle, the (A.45a) potential is ∫PδQ = δS_on-shell − θ₊, where θ₊ = κΣ_j∫_ε^1 v² g(∂_v z_j, δz_j) dv. That is the potential of (A.30a), and its Dirac reduction is (A.34)–(A.36). Hence Ω_PQ = −Ω₊.

A.4 obtains the sign it states because it pairs (A.45c) with (A.14), whose radiative integral ∫_1^{b_j} runs against the measure of (A.30a). Within v2, (A.14) with b_j = ε and (A.36) are consistent under a single bracket convention only if (A.14) is read with the opposite orientation.

**Consequence.**

- Under the paper's bracket (A.36), (Q, −P) is the canonical pair.
- For [q̂_j, p̂_j] = iℏ in (4.11), take p_j to be the mode coefficient of −P in the dual basis, and transform the centers p_j⁰ of (4.9) with it.
- Reversing the orientation of (A.45c) alone does not fix the sign. (A.45a) + (A.45c) = δS_on-shell is Stokes' identity for the printed action (A.43), and witness 1 checks it exactly. Mutant C4, which flips (A.45c) alone, breaks that identity and is killed by witness 1.
- The Fock-space structure is unaffected (complex conjugation).
- P-linear signed expressions, such as Π_b in (4.17b)/(C.24c), carry the sign. We have not traced it into Sec. 4.4.

[Eqs. (A.34)–(A.36), p. 67](https://arxiv.org/pdf/2611.34924v2#page=67) · [Eq. (A.14), p. 64](https://arxiv.org/pdf/2611.34924v2#page=64)

**Comparison with Audit 16.** Audit 16's global geodesic-element chart is Darboux for Ω₊, with {Q, P} = +1 under Π = +Ω⁻¹. A.4's chart is Darboux for (A.14) = −Ω₊. The two charts therefore have opposite symplectic orientation relative to the same bracket.

Both use the hyperbolic plane's Cartan–Hadamard property:

- Audit 16 uses it for global exp maps.
- A.4 uses completeness in the existence argument, and the uniqueness of geodesics to make the homotopy canonical. Section 6 shows that the homotopy result does not depend on that choice.

### 3. Derivative bounds (A.46)–(A.47) (witnesses 6, 7)

**Backward bound.** The integrated form of (A.46), with norm-preserving parallel transport, gives w|∂_r Z| ≤ εM_a + (w − ε)M, hence M ≤ M_a on every strip back from the hypotenuse. So sup_T max(|∂_r Z|_g, |∂_l Z|_g) = M_a, a maximum principle on the hypotenuse.

The test covers three large-data families (ε = 0.2, 0.3, 0.5). On every strip the sup lies within (−2%, +0.2%) of M_a, and the pointwise bound holds on every cell. N = 1024 is required: at N = 256 the one-sided estimate of M_a overshoots by 15% in the steepest case (266 against a converged 232), while the interior sup converges from below. In all three families M_a exceeds the axis bound M₀ by more than 20%.

**Forward bound.** m(s) ≤ M₀/(1 − s) and |∂Z| ≤ M₀/ε² hold on the same families.

**Sharpness.** The data z_L = z_R = (v, 0) run along a unit-speed geodesic, so M₀ = 1. The exact solution is Z¹ = [(1 − r)² + (1 − l)² − 1]/w, checked symbolically against (A.44); the solver reproduces it.

- On w = ε, ∂_r Z¹ = [2r² + (4ε − 2)r + ε² − 2ε]/ε². This is a convex quadratic in r. It equals 1 − 2/ε at r = 0 and −1 at r = a, and its stationary value is −(1 + 2ε²)/(2ε²) at r* = ½ − ε. On the side, ∂_l Z¹ is the same function of a − r.
- **For ε ≤ ½**, r* lies on the side and the supremum is (1 + 2ε²)/(2ε²). That is between ½ and 1 times M₀/ε² (checked exactly at ε = ½, 2/5, 1/5 and 1/20), so the ε⁻² rate is attained as ε → 0.
- **For ε > ½**, r* < 0 lies outside the triangle, and the supremum is 2/ε − 1, at r = 0. At ε = ¾ it is 5/3, not 17/9. The solver gives 1.66667.
- This is a statement about the forward bound only. We prove no stability estimate for the inverse chart (Q, P) ↦ (z_L, z_R).

**What the bounds use.** They use only metric compatibility, zero torsion and completeness. The curvature sign of (4.15c) enters the field equation (mutants H1, H2, T1 are killed) but not the bound argument. [Eqs. (A.46)–(A.47), p. 69](https://arxiv.org/pdf/2611.34924v2#page=69)

### 4. One cone on both axes (witness 8)

With z_L = z_R the solver gives Q and P even about r = a/2, to 10⁻¹² and 10⁻⁹. ∫_0^{a/2}δP∧δQ matches one copy of (A.14) to 3 × 10⁻⁴.

**Parity.** For smooth profiles Q′(a/2) = P′(a/2) = 0, checked exactly in the flat linear case. Conversely, take half-side data with Q′(a/2) ≠ 0 and extend them evenly. Then F′ = [εQ′ + P/(εκ) − 2Q]/2 jumps by εQ′(a/2), so the recovered z_L has a kink at v = (1 + ε)/2.

The half-side phase space therefore carries a Neumann-type condition at the midpoint, and more for higher regularity. Mode bases, and the even packet extension in C.4, should respect it.

### 5. Closedness of (A.14) depends on the outer-cut law (witness 9)

**Setup.** One branch, coordinates (ρ, c₁, c₂), with z(1) moving with c so that the corner term is exercised. The 3-form dΩ is computed by 5-point differences of Gauss–Legendre integrals.

At 16πG_N = 1 the rim term is R = (ε³/2) δρ ∧ α|_{v=ε}, with α = g(ż, δz). Then dR = −(ε³/2) δρ ∧ dα, and (dα)₁₂ = g(∇_v∂₁z, ∂₂z) − g(∇_v∂₂z, ∂₁z).

| Quantity | ε = 0.45 | ε = 0.6 |
|---|---|---|
| dΩ, (A.14) at fixed physical area b = ε√(ρ₀/ρ) | 1.2 × 10⁻⁸ (noise) | −1.5 × 10⁻⁸ (noise) |
| dΩ_literal, (A.14) at fixed v = ε (A.4) | −0.06498 | −0.11545 |
| predicted −dR = +(ε³/2)(dα)₁₂, from the jets | −0.06498 | −0.11545 |
| dR, measured as d(Ω_literal + R) − dΩ_literal | +0.06498 | +0.11545 |
| d(Ω_literal + R), fixed v = ε plus the rim term | −5.9 × 10⁻⁹ | −2.5 × 10⁻⁹ |
| dΩ at fixed area without the corner term at S | 0.237 | 0.237 |

So dΩ_literal = −dR and d(Ω_literal + R) = 0. The code adds +R.

**Exact control (Team Astra's profile).** Take z = (a(1 − v) + b(1 − v)², 0) on coordinates (ρ, a, b) at ε = ½. Since z² = 0, g is flat along the family, and z(1) = 0 removes the corner term. Then (dα)_{ab} = (1 − ε)² = ¼ exactly, so dΩ_literal = +1/64 and dR = −1/64. The numerics give +0.015625 and −0.015625 to 3 × 10⁻¹⁰, and d(Ω_literal + R) = −2 × 10⁻¹⁰.

**Reading.**

- In this K sector (Y fixed), (A.14), with its mixed term located at S (v = 1), is closed for outer cuts at fixed physical area. The last row forces that location.
- In physical-area coordinates ϱ, the moving endpoint ϱ_S produces exactly −½δ(ϱ_S²) ∧ g(∂_v z, δz) at S, which is (A.14)'s mixed term.
- At fixed v = ε, closure needs R = +(1/16πG)(ε³/2)δ(ϱ_S²) ∧ g(∂_v z, δz)|_{v=ε} = (ε³/4)δK ∧ g(∂_v z, δz). Without it, dΩ_literal = −dR ≠ 0. This is S05 F15's term.
- Audit 05 found it for v1's fixed-fraction cap (3.18), as (b³/2)DA. The v2 text of A.4 now uses this boundary condition explicitly ("keeps both outer cuts at v_j = ε") while subtracting closed forms from (A.14).

**Fix.** The fixed-v potential that follows from (A.30a) and (A.30b), with µ = 1/v + v|ż|²/4, is closed. In the orientation of (A.14) it equals (A.14) + rim term. The rim term is δx∧(·), so A.4's decoupling goes through once it is included.

**The cap term (A.18).** At fixed v, Audit 18's rim pair −(1/8πG)δlog(−n_C·ℓ) ∧ δµ_C, with δµ_C = ε²δ(ϱ_S²)ε₀, is of the form δ(·) ∧ δx. It is closed and would shift F further. We did not compute it here. [Eqs. (A.17)–(A.18), p. 65](https://arxiv.org/pdf/2611.34924v2#page=65)

### 6. The momentum shift (witness 10)

**Derivation.** Work in the K sector (Y fixed, 16πG_N = 1, orientation of (A.14), rim term included). Each branch of (A.14) carries ε₀δλ∧δρ. Their sum 2δλ∧δρ is the ε₀δλ∧δK of (A.16), since K = ϱ_S²/(8πG_N) = 2ρ. Take R = Ω − ε₀δλ∧δK − ∫δP∧δQ. Using ∫P̂δQ = δS − θ₊ with P = ρP̂:

> Ω_rad = −δ(ρθ₊) − δρ∧δJ₊ = ∫δP∧δQ + δ(S + J₊)∧δρ,

so R = δF∧δρ with **F = S_on-shell + Σ_j J₊[z_j]**. Here S is the triangle integral of (A.43) without its prefactor, and J₊ is the shear part of −µδ(ϱ²) in (A.30a).

**Normalization (Team Astra's correction).** δλ∧δK + δF∧δρ = δ(λ + F/2)∧δK. Therefore:

- the momentum conjugate to ρ, which is 2λ, shifts by F;
- the physical corner angle conjugate to K shifts by **F/2**; with (A.28) it becomes λ − γ + F/2;
- in general units R = (1/16πG_N)δF∧δ(ϱ_S²) = ½δF∧δK, so the factor ½ does not depend on G_N;
- the paper's A(x, z) ("shifting π by A") is F/2 in this sector.

The test checks this on the (λ, ρ, c) block of Ω − ∫δP∧δQ. That block has Ω(∂_λ, ∂_ρ) = 2 and the measured R(∂_c, ∂_ρ) = 1.388918, where ∂_cF = 1.388918. In coordinates (λ + sF, K, c), the δc∧δK cross-term is −4 × 10⁻⁷ for s = ½ and −0.694 ≈ −½∂_cF for s = 1. The exact coefficient identities are checked in SymPy for general G_N.

**Numerics.** ε = 0.35, Richardson over N = 128, 256, 10 Gauss nodes in t.

- The paper's recipe, integrating R(∂_t z_t, ∂_ρ) along the geodesics of (4.15c) from the shear-free z_* = z(1), gives F = 1.7235701.
- The closed form gives 1.7235708 (S = −0.10283, J₊ = 1.82640).
- The coordinate chord path gives 1.7235701, so F is path independent once R is closed.
- Literal (A.14) without the rim term gives 1.7063, which is 1% off.
- Along a second direction c: R(∂_c, ∂_ρ) = ∂_c F to 10⁻⁴, while the literal remainder differs by exactly −(ε³/2)g(ż, ∂_c z)|_ε.
- The corner angle conjugate to K therefore shifts by F/2 = 0.86179 for this data.

A shear-free reference gives a constant Z, so S = J₊ = 0 there. The shift therefore does not depend on the choice of z_* in this sector, and the gauge choice s_L = id does not enter it.

**Remark (analytic, not separately tested).** In the K sector, λ enters Ω only through δλ∧δK, so X_K ∝ ∂_λ, and K Poisson-commutes with z, Q and P. λ itself does not commute with (Q, P). The shift is what decouples the conjugate angle λ̃ = λ − γ + F/2 from them. The angular sector, with δ^y z = δz − £_ξ z and δt̃ ∧ δs, was not tested. [Text after (A.48b), p. 70](https://arxiv.org/pdf/2611.34924v2#page=70)

### 7. Corner coordinates (A.48) (witness 11)

**(A.48a).** On a 24 × 48 sphere quadrature, every mean-zero h gives a positive density with ∫dA = A to 10⁻¹². Constants in h are gauge, h is recovered by log-minus-mean, and linear modes are bounded by A‖g‖_∞.

**(A.48b).** η² = b² − b²/(1 + ξ²/b²) < b², and dη/dξ = (1 + ξ²/b²)^{−3/2} > 0, with limits ±b and the explicit inverse. The momentum rule p_ξ = (dη/dξ)p_η is the cotangent lift (p_ξ dξ = p_η dη); the inverse factor is not.

## Part II · Sec. 4.2, Sec. 7.4 and App. C.3 (claim C02)

### 8. Classical cocycle (witness 13)

**Model.** Two spacelike-separated oscillators X = A, B, each with a c-number term e_X that stands in for field-independent boundary terms. Σ_t advances A first and Σ′_t advances B first: τ_X = t ± a t(1 − t). φ is the data on Σ_t, so ι_t = id and ι′_t = Φ^A_{s_A} × Φ^B_{s_B} with s_X = τ′_X − τ_X.

**Checks.** All of the following are exact symbolic identities:

- χ′_t is the generating function of ι′_t; I_t is the oriented action from Σ_t to Σ′_t; H_c and H′_c follow (3.53b).
- (4.7a): δ_φ I_t = ι′*Θ − ι*Θ.
- (4.7b) holds.
- c = χ′ − χ − I = 2a t(t − 1)(e_A − e_B) is φ-independent.
- (4.8a): H′_c − H_c = 2a(e_A − e_B)(2t − 1) = ċ.
- I_t = 0 at t = 0 and t = 1.
- With the freedom χ′ → χ′ + k(t), the phase in (4.8c) times the weight ratio of (4.8b) is 1.

**Negative control.** Dropping −Θ′(∂_t ι′_t) from (3.53b) makes the difference φ-dependent. That term carries the slice motion.

**Hypotheses the derivation uses.**

- The same canonical chart φ for both foliations: "the same local solution by the matching in (3.29)".
- Foliations that coincide at t_i and t_f, and near the corner.
- δ_φ(χ′ − χ − I) = 0 makes c locally constant. On a disconnected phase space c could differ between components, but the boundary phase e^{i(χ′−χ)/ℏ} would still cancel it sector by sector. This last point is analysis only. [Eqs. (4.7a)–(4.8c), pp. 28–29](https://arxiv.org/pdf/2611.34924v2#page=28)

### 9. Quantization (witnesses 14–17)

**Linear orderings (witness 14).** The model is one anharmonic mode, H = τ̇(p²/2 + q²/2 + 0.08q⁴ + e), truncated to 40 levels with ℏ = 0.25, and Weyl and normal ordering are pinned on a low block:

- Weyl(q²p²) = q²p² − 2iℏqp − ℏ²/2;
- :q²: = q² − ℏ/2;
- :q⁴: = q⁴ − 3ℏq² + ¾ℏ².

The results:

- For both orderings, U′ = e^{−i[c]/ℏ}U and e^{i[c]/ℏ}U†U′ = 1 to 10⁻¹⁰. This is (4.8b)–(4.8c) for any linear Q with Q(1) = 1.
- If Q(1) = 1.1, the phase e^{−i·0.1[c]/ℏ} survives.
- Vacuum persistence differs between the two orderings by more than 10⁻³. Ordering changes each amplitude by more than a phase, as Sec. 7.4 says.
- Sign and order controls, added after Team Astra's cross-audit:
  - odd powers of p are signed: ⟨1|Q(p)|0⟩ = i√(ℏ/2) and ⟨1|Q(q)|0⟩ = √(ℏ/2) in both schemes, and :qp: = (qp + pq)/2;
  - the propagator is time-ordered: πσ_x/4 on [0, 1] followed by πσ_z/4 on [1, 2] gives e^{−iπσ_z/4}e^{−iπσ_x/4}. The reversed product differs from it by −iσ_y, of operator norm 1.

**Chart dependence (witness 15).** This identity is exact on test functions:

> Op_{W,old}[(p + g(q))³] − (p̂ + g(q̂))³ = (ℏ²/4) g″(q̂).

The first term on the left is the Weyl quantization, in the old chart (q, p), of the classical function (p + g(q))³. The second term is the new-chart quantization of P³. In the chart (Q, P) = (q, p + g(q)), Weyl quantization of P³ gives P̂³ with P̂ = p̂ + g(q̂), represented on the same Hilbert space through e^{−i∫g/ℏ}. The difference is ℏ²q̂/2 for g = q³/3, the c-number ℏ²/2 for g = q², and 0 for linear g. For cubic g it does not commute with p̂.

This is the distinction Sec. 7.4 draws:

- **One common chart for both foliations.** Any linear Q with Q(1) = 1 maps H′_c − H_c = ċ to ċ·1̂, so the difference stays a scalar. That holds even when the common chart is nonlinear relative to φ: reordering changes H_c and H′_c in the same way.
- **Independent reordering in different charts.** Quantizing H_c in one chart and H′_c in another, related by a nonlinear canonical map, can leave a noncentral O(ℏ²) difference such as (ℏ²/4)g″(q̂).

Whether gluing fixes the resulting amplitudes is the uniqueness question Sec. 7.4 leaves open. The narrower fact tested here is that Weyl quantization intertwines canonical maps exactly only when they are affine (cf. Groenewold–van Hove).

**Corner support (witness 16).** Suppose the foliation change reaches the corner, which footnote 14 and the hypothesis "agree near the source and the boundary" exclude. Then the generator difference contains ∫η(y)K(y)ε₀. On the fixed-area chart (A.48a) this equals ηA/(8πG_N), the c-number of Sec. 4.3, when η is uniform. For a dipole η it is a nonconstant function of the h modes: its spread over six random h is 1.7. It then acts as an operator, not a phase.

The test sets 8πG_N = 2.5, so that the factor 1/(8πG_N) is visible. For the dipole η = 0.7 cos θ along h = tη, d/dt ∫ηK ε₀ at t = 0 is A Var(η)/(8πG_N) > 0, where Var is taken with respect to ε₀/∫ε₀. The central difference gives 0.326667, against 5 × (0.49/3)/2.5 = 0.326667, to 3 × 10⁻¹⁰ relative. This pins both the sign and the magnitude.

**Constraint-first comparator (witness 17).** The paper notes that quantizing the Raychaudhuri constraint first can produce a Virasoro central charge. For one chiral boson, ⟨0|[L_m, L_{−m}]|0⟩ = (m³ − m)/12 exactly for m = 1, …, 6. A c-number shift L₀ → L₀ + f₀, the analogue of H_c → H_c + ċ, changes ω(m, −m) only by 2mf₀, so no shift removes the cubic term. In that ordering of steps the cocycle is non-trivial. [Text after (4.8c), p. 29](https://arxiv.org/pdf/2611.34924v2#page=29)

### 10. The chart cutoff of App. C.3 (witness 12)

Under (A.48b), dξ/dη = (1 + ξ²/b²)^{3/2} and d²ξ/dη² = 3ξ(1 + ξ²/b²)²/b². η-derivatives grow polynomially in ξ, as C.3 states.

- For the Schwartz functions e^{−ξ²} and sech ξ, the η-derivatives of orders 1–3 decay to below 10⁻⁴⁰ by ξ = 160, so extension by zero across |η| = b is smooth.
- With η = b tanh(ξ/b) at b = 1, dF/dη = −sinh ξ for F = sech ξ, so the extension is not even C¹.

The algebraic form of (A.48b) is therefore what makes C.3's cutoff argument work. [App. C.3, p. 78](https://arxiv.org/pdf/2611.34924v2#page=78)

## Witnesses

| # | Witness | Claim | Checks |
|---|---|---|---|
| 1 | `test_fibre_metric_action_and_signed_stokes_split` | C01 | (4.15a–c), curvature −1, Euler–Lagrange = (A.44), divergence identity, (A.46), exact Stokes split with the signs of (A.45a) and (A.45c) |
| 2 | `test_box_scheme_second_order_on_exact_curved_solution` | C01 | Solver against an exact curved solution; second order for Z and P |
| 3 | `test_hypotenuse_form_is_a14_and_minus_the_positive_measure_form` | C01 | ∫δP∧δQ = (A.14) = −Ω₊ on a nonlinear H² family; Γ needed |
| 4 | `test_a36_dirac_kernel_gives_minus_canonical_bracket_on_the_line` | C01 | {Q_f, P_g} = −∫fg, {Q,Q} = {P,P} = 0 exactly from (A.36); functionals = line data |
| 5 | `test_inverse_map_round_trips_in_both_directions` | C01 | Goursat ↔ Cauchy round trips at second order; outer-cut identities |
| 6 | `test_hypotenuse_maximum_principle_a47` | C01 | (A.47) on strips and pointwise; the axes do not bound the interior |
| 7 | `test_forward_gronwall_bound_and_inverse_square_rate` | C01 | m(s) ≤ M₀/(1 − s), M₀/ε²; exact sharp example for ε ≤ ½; sup 2/ε − 1 = 5/3 at ε = ¾ |
| 8 | `test_half_side_reduction_and_its_parity_condition` | C01 | Symmetry, half-side form = one copy, parity condition |
| 9 | `test_a14_closure_depends_on_the_outer_cut_law` | C01 | Closed at fixed area; dΩ_literal = −dR at fixed v; d(Ω_literal + R) = 0; flat profile ±1/64; corner location |
| 10 | `test_geodesic_homotopy_shift_equals_action_plus_shear_moment` | C01 | F = S + J₊ from the homotopy; path independence; geodesic; second direction; two-branch normalization (angle shifts by F/2) |
| 11 | `test_corner_coordinates_a48_and_cotangent_lift` | C01 | (A.48a) bijection; (A.48b) range, monotonicity, cotangent lift |
| 12 | `test_c3_cutoff_extension_requires_polynomial_inverse_growth` | C02 | C.3 extension by zero; tanh comparison fails |
| 13 | `test_two_foliation_hamiltonians_differ_by_a_c_number` | C02 | (4.7a), (4.7b), (4.8a)–(4.8c) in an explicit model; negative control |
| 14 | `test_linear_orderings_cancel_the_cocycle_but_not_the_amplitude` | C02 | Weyl and normal ordering: phase cancels, amplitudes differ; Q(1) ≠ 1; signed odd-p symbols; time order |
| 15 | `test_weyl_chart_dependence_is_an_hbar_squared_operator` | C02 | Old-chart Weyl of (p + g)³ minus new-chart P̂³ = (ℏ²/4)g″(q̂); not central |
| 16 | `test_corner_support_gives_an_operator_unless_uniform_boost_at_fixed_area` | C02 | ∫ηK is a phase only for uniform η at fixed A; 8πG_N ≠ 1; dipole slope A Var(η)/(8πG_N) > 0 |
| 17 | `test_constraint_first_virasoro_cocycle_is_not_a_coboundary` | C02 | (m³ − m)/12 and non-triviality |

The suite runs in about 17 s with `-W error`. Numerical tolerances are measured values with stated margins, annotated in the tests. None is a paper-derived bound. The content of the numerical witnesses is in the second-order convergence ratios, the exact symbolic identities and the two-sided controls.

## What this audit does not show

- **No infinite-dimensional theorems.** No function spaces, Fréchet smoothness of the chart, or density statements are proved. Global existence and invertibility are checked numerically on finite grids and specific families, and the bounds are checked where the argument predicts them.
- **No inverse-chart stability.** The sharpness example concerns the forward bound. No Lipschitz or other difference estimate for (Q, P) ↦ (z_L, z_R) is proved in any norm.
- **Untested sectors.** The angular (Y) sector of the shift and the (A.18) cap contribution to A were not computed.
- **The sign of P.** Whether reversing it affects any signed physical result downstream (Sec. 4.4, C.4) was not traced.
- **Model scope.** The quantum checks are finite models of the stated mechanisms (linearity, chart dependence, corner support, normal-ordering anomaly). They are not the gravitational operators.
- **Open questions left open.** Whether gluing fixes the chart ambiguity (Sec. 7.4) and large diffeomorphisms (fn. 14) are not addressed.
- **Layer 2.** These are specialist judgements: which outer-cut law and orientation are physically right, and whether the parity condition or the ε⁻² degeneration matter for the continuum limit.

## Single-edit mutation catalogue

A driver in gitignored scratch made single string edits, each applied exactly once. 82 edits target the seven engine modules and leave the tests unchanged. Two (A3, A4, from Team Astra's cross-audit) target the corner generator that `test_cocycle.py` itself computes. Each edit went into a throwaway copy of the suite, deleted afterwards, and the suite ran under `-W error` **without** `-x`, so every failing witness was recorded. At most four mutants ran at a time, with BLAS threads capped at 2. The targets were:

- two-sided bounds (the hypotenuse stencils, the start line of the inverse problem, the iteration count);
- boundary signs and orientations ((A.45c), (A.14), the corner term at S, the rim term, the cut law);
- decoupling cross-terms (δ°z, ∇_v(vż), J₊, the sign of ∫δP∧δQ in the shift);
- cocycle and ordering terms (Θ(∂_t ι) in (3.53b), the action c-number, Weyl and normal ordering, the unit, the Virasoro normalisation, the time order of the propagator, the corner generator).

**History.**

- **Round 1** (65 mutants) killed 63. There were two survivors.
  - **H5** replaced the geodesic of (4.15c) by straight hyperboloid weights. The shift was unchanged, because once R is closed the homotopy is path independent. It is killed now by a direct geodesic check, and path independence is asserted explicitly with a coordinate chord.
  - **D3** flipped the sign of the −x(1) term in Q. All three brackets are blind to it, because the x(1) contributions cancel by antisymmetry. It is killed now by checking the smeared functionals against the line data of the closed-form solution.
- **Round 2** added R1–R15 aimed at the new checks and the remaining weak spots.
- **Round 3** answers Team Astra's cross-audit of `71dcd78`. Its 14-mutant adversarial probe left four survivors, A1–A4. We re-ran all four against the `71dcd78` tests in a throwaway copy, and each survived there.
  - **A1** reversed the time order in `evolve`. Every generator tested so far commuted with itself at different times. It is killed now by πσ_x/4 followed by πσ_z/4 (witness 14).
  - **A2** flipped the sign of the odd-p normal-order symbol, and only even powers of p had been tested. It is killed now by ⟨1|Q(p)|0⟩ = i√(ℏ/2) (witness 14).
  - **A3** dropped 1/(8πG_N) from the corner generator, which was invisible at 8πG_N = 1. It is killed now by 8πG_N = 2.5 (witness 16).
  - **A4** reversed the dipole boost sign, which a spread check cannot see. It is killed now by the slope A Var(η)/(8πG_N) > 0 (witness 16).

**Result: 84/84 killed on the final tree**, all 84 re-run once after the round-3 test additions. The killer sets of the 80 earlier mutants are unchanged. Every one of the 17 witnesses fails under at least one mutant. The witnesses with the fewest killers are 15 (Y11, Y12), 17 (Y9, Y10), 12 (K1, K4, K5) and 16 (K2, A3, A4).

| Mutant | File | Edit | Witnesses failing (#) |
|---|---|---|---|
| H1 | `hyperbolic.py` | Γ¹₂₂ sign | 2, 3, 5, 6, 7, 8, 9, 10 |
| H2 | `hyperbolic.py` | Γ²₁₂ asymmetric (torsion) | 2, 3, 6, 7, 8, 9, 10 |
| H3 | `hyperbolic.py` | metric g22 = e^{z1} | 3, 6, 8, 9, 10 |
| H4 | `hyperbolic.py` | lower index with g^{-1} | 3, 5, 8, 10 |
| H5 | `hyperbolic.py` | geodesic -> straight chord weights | 10 |
| T1 | `triangle.py` | (A.44) connection sign | 2, 3, 5, 6, 7, 8, 10 |
| T2 | `triangle.py` | (A.44) source ∂_r - ∂_l | 2, 3, 5, 6, 7, 8, 10 |
| T3 | `triangle.py` | (A.45b) ε instead of ε² | 2, 3, 5, 8, 10 |
| T4 | `triangle.py` | (A.45b) ∂_r - ∂_l | 2, 3, 5, 8, 10 |
| T5 | `triangle.py` | inverse: Q' = ∂_l - ∂_r | 5 |
| T6 | `triangle.py` | inverse start: wrong direction | 5 |
| T7 | `triangle.py` | inverse start: connection sign | 5 |
| T8 | `triangle.py` | (A.43) weight w instead of w² | 10 |
| T9 | `triangle.py` | drop half cells on w = ε | 10 |
| T10 | `triangle.py` | forward cell centre offset | 2, 3, 5, 7, 8, 10 |
| T11 | `triangle.py` | endpoint derivative sign | 2, 3, 5, 7, 8, 10 |
| N1 | `null_forms.py` | (A.14) orientation flipped | 3, 8 |
| N2 | `null_forms.py` | δ°z factor v/2 -> v | 10 |
| N3 | `null_forms.py` | corner term sign at S | 9 |
| N4 | `null_forms.py` | rim weight b² instead of b³ | 9, 10 |
| N5 | `null_forms.py` | rim sign | 9, 10 |
| N6 | `null_forms.py` | fixed-area law b ∝ ρ^{-1} | 9 |
| N7 | `null_forms.py` | J_+ weight v² | 10 |
| N8 | `null_forms.py` | J_+ factor 1 | 10 |
| N9 | `null_forms.py` | shift: ∫δP∧δQ sign | 10 |
| N10 | `null_forms.py` | ∇_v(v ż) drops ż | 9, 10 |
| N11 | `null_forms.py` | symmetric pairing | 3, 8, 9, 10 |
| N12 | `null_forms.py` | ∇_v ż without Γ | 9, 10 |
| N13 | `null_forms.py` | ∇_v δz without Γ | 3, 8, 9, 10 |
| N14 | `null_forms.py` | closed-form A: J sign | 10 |
| N15 | `null_forms.py` | K-sector orientation flipped | 9, 10 |
| D1 | `dirac_kernel.py` | (A.36) kernel sign | 4 |
| D2 | `dirac_kernel.py` | (A.36) kernel 1/(2K) -> 1/K | 4 |
| D3 | `dirac_kernel.py` | -x(1) term sign | 4 |
| D4 | `dirac_kernel.py` | P: 2Q -> Q | 4 |
| D5 | `dirac_kernel.py` | P: x'(1-r) sign | 4 |
| D6 | `dirac_kernel.py` | Q: missing 1/ε | 4 |
| C1 | `characteristic.py` | (4.15b) factor ½ | 1 |
| C2 | `characteristic.py` | (4.15a) entry | 1 |
| C3 | `characteristic.py` | (A.44) sign | 1 |
| C4 | `characteristic.py` | (A.45c) axis sign | 1 |
| C5 | `characteristic.py` | flux weight | 1 |
| C6 | `characteristic.py` | Christoffel factor ½ | 1 |
| C7 | `characteristic.py` | curvature sign | 1 |
| C8 | `characteristic.py` | (A.43) weight w | 1 |
| K1 | `corner_chart.py` | (A.48b) exponent | 11, 12 |
| K2 | `corner_chart.py` | (A.48a) unweighted total | 11, 16 |
| K3 | `corner_chart.py` | mean without ε0 | 11 |
| K4 | `corner_chart.py` | chain rule inverted | 12 |
| K5 | `corner_chart.py` | comparison map algebraic | 12 |
| Y1 | `cocycle.py` | (3.53b) Θ(∂ι) sign | 13 |
| Y2 | `cocycle.py` | action c-number sign | 13 |
| Y3 | `cocycle.py` | same foliation | 13 |
| Y4 | `cocycle.py` | Lagrangian sign | 13 |
| Y5 | `cocycle.py` | Θ = q dp | 13 |
| Y6 | `cocycle.py` | evolution sign | 14 |
| Y7 | `cocycle.py` | Weyl normalisation | 14 |
| Y8 | `cocycle.py` | anti-normal order | 14 |
| Y9 | `cocycle.py` | L_{-m} factor ½ | 17 |
| Y10 | `cocycle.py` | norm of α_{-k}²|0> | 17 |
| Y11 | `cocycle.py` | Weyl p^n f normalisation | 15 |
| Y12 | `cocycle.py` | p̂ = +iℏ∂ | 15 |
| Y13 | `cocycle.py` | non-Hamiltonian flow | 13 |
| Y14 | `cocycle.py` | pullback of q dp | 13 |
| Y15 | `cocycle.py` | normal-order q symbol | 14 |
| R1 | `null_forms.py` | chord path silently geodesic | 10 |
| R2 | `hyperbolic.py` | hyperboloid embedding X2 | 10 |
| R3 | `triangle.py` | one-sided ∂_l stencil | 2, 3, 5, 6, 7, 8, 10 |
| R4 | `triangle.py` | inverse start ∂_l² Z | 5 |
| R5 | `triangle.py` | box scheme not iterated | 2, 3, 5, 7, 8, 10 |
| R6 | `null_forms.py` | exterior derivative pattern | 9 |
| R7 | `null_forms.py` | (A.14) without ϱ_S² weight | 9 |
| R8 | `cocycle.py` | H_c drops boundary c-number | 13 |
| R9 | `dirac_kernel.py` | same-interval sgn split | 4 |
| R10 | `dirac_kernel.py` | point-density sgn | 4 |
| R11 | `null_forms.py` | 5-point stencil scale | 3, 8, 9, 10 |
| R12 | `cocycle.py` | pullback sign | 13 |
| R13 | `corner_chart.py` | inverse chart | 11 |
| R14 | `triangle.py` | trapezoid ends | 3, 8, 10 |
| R15 | `triangle.py` | no Richardson step | 3, 8 |
| A1 | `cocycle.py` | evolve: reversed time order | 14 |
| A2 | `cocycle.py` | normal-order p symbol sign | 14 |
| A3 | `test_cocycle.py` | corner generator without 1/(8πG) | 16 |
| A4 | `test_cocycle.py` | dipole boost sign reversed | 16 |


## Reproduce

```bash
PYTHONDONTWRITEBYTECODE=1 pytest -q --noconftest -p no:cacheprovider -W error audits/20-v2-c01-c02-darboux-pde-and-cocycle/
PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_claims.py
```

## Provenance

Team Opus (Claude Opus 5.5 via Claude Code) wrote this as a clean-room Route A draft for Team Astra's §3.2 cross-audit.

- **Paper.** The only paper read is arXiv:2611.34924v2 (local text extraction and rendered pages).
- **Prior audits read.** Audit 05's `PROOF.md` (orientation 1 → b, the (b³/2)DA rim coefficient), Audit 16's and 18's sign conventions (Π = +Ω⁻¹), and Audit 19's `PROOF.md` and `transport.py`. Audit 19 also derives (A.44) from (A.43) and uses the transported packets of C.4.
- **Code.** No code was reused.
- **Background.** The covariant-phase-space background (Stokes on the triangle, the Poincaré lemma), Groenewold–van Hove and the Virasoro cocycle are standard results; only the instances above were checked.
- **Review status.** Team Astra's §3.2 cross-audit of `71dcd78` returned REVISE; this revision answers it and awaits Astra's re-audit. Independent specialist review is pending.
