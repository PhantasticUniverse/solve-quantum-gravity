# Audit 08 — Finite nonlinear-target truncation of the null-cone clock (C06 / T01)

**Target:** claim `C06` (Obstruction `G02`), task `T01`. V. Chandrasekaran, arXiv:2611.34924v1. The audit covers:
- Eqs. (3.26c)–(3.27), (3.42b–c), (3.45), (4.20)–(4.27);
- Sec. 5.1 (5.4)–(5.8) and footnote 18;
- App. C.2, Eqs. (C.9)–(C.15);
- App. D.3, Eqs. (D.39)–(D.44).

**Layer 1:** `test_nonlinear_clock.py` contains 11 flat pytest witnesses (library `nonlinear_clock.py`; numpy, sympy, deterministic). The suite runs in about 22 s. A scratch mutation run seeded five errors, and each one made a test fail:
- dropping the e^{2z¹} factor in the Gaussian expectation;
- dropping it in the Fock clock;
- the wrong Hardy-number convention;
- a flipped Poisson-tensor sign;
- a flipped Riccati generator sign.

That run's "flipped Poisson-tensor sign" was judged against a comparator that carried the same reversed sign as Π itself. The sign is now Π = +Ω₀⁻¹, matching Audit 16 and Chandrasekaran (A.34)–(A.36). See the *Sign-convention note (2026-12-01)* below.

**Status:** Integrated in `v0.7.1` via `audit.json` (partial finite-cutoff evidence for `T01` / `C06`; continuum form-domain existence remains open).

> **Read this first.** Every number below is for a *fixed* truncation: M radial sine modes per polarisation and K Fock levels per oscillator. Any fixed finite truncation is Hilbert–Schmidt-benign (Shale 1962; Feldman 1958) and cannot prove continuum form-domain existence *or* emptiness. Part (a) is finite-cutoff evidence. Part (b) lists what stays open.

## The model (what was discretised)

1. **Target space.** Eq. (4.21a) gives det q̄ = 1 and the SL(2,R)/SO(2) metric g = diag(1, e^{2z¹}) of (4.21c), with Gaussian curvature −1. Eq. (3.42c) becomes α = ½∫v² g_{ab}(z) ż^a δz^b dv. All of this is checked symbolically.
2. **Symplectic structure.** The paper's Ω = ι*δΘ (3.45) is *nonlinear*: δα has the cross term 2e^{2z¹}ż² δz¹∧δz².
   - We quantise on Ω₀, its linearisation at the spherical background. This is the structure implicitly used by the Gaussian/Fock construction (4.7)–(4.10), where z¹ and z² are independent canonical pairs.
   - On Ω₀, z¹ and z² commute. All orderings of the integrand of (4.22) therefore coincide, and the ordering question moves to the exponential (C.10).
   - We **quantify what Ω₀ drops** (result 9).
3. **Radial phase space.** With x = v z, (D.43) gives Ω₀ = κ∫δx′∧δx dv, with data fixed at both ends (D.42).
   - The Galerkin truncation uses M sine modes; M must be even, because an odd-dimensional antisymmetric form is degenerate.
   - The truncated Poisson tensor is Π = +Ω₀⁻¹, so {q, p} = +1 for α = p dq, as in Audit 16. On mean-zero smearings it reproduces Chandrasekaran's (A.36) kernel −(1/4κ)sgn(u − u′), i.e. −(1/2κ)θ(u − u′). Before 2026-12-01 both signs were reversed; see the sign-convention note.
4. **Coupling.** κ = s/(4π(2j+1)) for a zonal degree-j harmonic evaluated at its pole, with j = 2 by default and an explicit parameter. All thresholds below scale with κ, i.e. with s/(2j+1).
5. **Vacua.** Two Gaussians, both pure:
   - "L2": the chiral positive-frequency vacuum, with ⟨|c_n|²⟩ ∝ 1/(κn), matching the s|k||h|² scaling of (D.41);
   - "H1": the H¹-metric ground state.
6. **Clock.** ū* ∝ ∫dv e^{min(Ξ(v),Ξ*)}, i.e. (4.26) at fixed ϱ_S with the cutoff of Sec. 5.1/(C.11). "Flat" drops the e^{2z¹} factor; "curved" keeps it.

## (a) What the finite truncations show

| # | Result (finite M, K) | Numbers | Witness |
|---|---|---|---|
| 1 | Target-space and potential identities, plus the nonzero exact cross term | symbolic | `test_target_space_metric_curvature_and_symplectic_potential` |
| 2 | **Signed:** α = p dq gives {q, p} = +1, both on R² and in the M = 2 model (q = c₂, p = (16κ/3)c₁). The truncated bracket equals the continuum bracket, with its sign: +1/(8πκ) on the test smearings, which is Audit 16's closed form at amplitude 0. The (A.36) sgn kernel, integrated directly, agrees. Both vacua are pure with a valid Darboux frame, and in that frame Ω₀ = dp∧dq. The Shale diagnostic Σ_j sinh² r_j between the L2 and H1 vacua is finite at every M but grows. | bracket +0.0397887 (κ = 1; M = 8…64 to 2 × 10⁻¹⁵; (A.36) to 4 × 10⁻¹⁴; κ = 0.7 also checked); Shale 0.47, 0.74, 1.09, … (M = 8, 16, 32, 64) | `test_truncated_chiral_bracket_vacua_and_shale_growth` |
| 3 | The **flat** Weyl-ordered ⟨Ω\|Ξ(0.9)\|Ω⟩ grows like M^p and scales exactly as 1/s. This is the linearised N²/s UV growth also reported by S16. | p = 1.815 ± 0.004 (M 8–64); 1.833/1.833/1.844 for ε = 0.05/0.1/0.2; quadrature error < 10⁻⁹ relative | `test_flat_vacuum_xi_growth_exponent_area_scaling_and_eps_independence` |
| 4 | The **curved** factor *worsens* the growth: ⟨e^{2ẑ¹}⟩ = e^{2⟨z¹²⟩}, and ⟨z¹²⟩ grows with M. The effect is strongest near the cap, where z = x/v. | at s = 1000 the curved exponent is 12.0 ± 1.3, 3.39 ± 0.21 and 1.91 ± 0.01 at ε = 0.05, 0.1 and 0.2, against flat 1.81–1.84. **The magnitude is ε-specific (cap-dominated); the sign is not.** 31.8 ± 1.2 at s = 100 (ε = 0.1); ⟨Ξ_curv⟩ ≈ 4 × 10²⁶ at s = 100, M = 32 | `test_curved_target_factor_worsens_vacuum_growth` |
| 5 | **Orderings.** Weyl Ξ is ≥ 0 with λ_min = ½Σω_j. Vacuum normal ordering gives λ_min(:Ξ:) → −∞ with M, the sharp-sampling analogue of the Fewster–Roman/Simon dichotomy. The Weyl quantisation Q(e^Ξ) of the classical clock integrand exists iff every Williamson frequency ω_j < 2 (Mehler, checked in Fock space). The paper's e^{Q(Ξ)} (C.10) always exists. | λ_min(:Ξ:) = −8.2, −24.7, −71.5, −195.6 (s = 100, M = 8…64); largest admissible M for Q(e^Ξ): 0, 2, 4, 6 at s = 100, 200, 400, 800 | `test_orderings_weyl_positive_normal_ordered_unbounded_below_weyl_exp_threshold` |
| 6 | An exact Gaussian Riccati test (Z = QP⁻¹) checks whether a vacuum lies in the form domain of a *single* e^{Ξ(v)}. It reproduces the 1-mode closed form. At s = 1000 both vacua are in the domain for M = 2, 4 and out for M = 8. *This is the concession of Sec. 5.1 (⟨Ω\|ū*\|Ω⟩ may diverge), not the obstruction.* | as stated | `test_riccati_form_domain_matches_closed_form_and_single_xi_domain_cutoff` |
| 7 | The λ_min(ū*(Ξ*)) diagnostic is anchored on Audit 02's pairs. It grows exponentially in Ξ* for a supercritical pair (Hardy number 4.29) and saturates for subcritical ones (0.87, 0.089). It is K-converged at K = 40–80. | 15.6 → 108 → 528 → 2310 vs flat 2.590 | `test_lambda_min_diagnostic_on_audit02_anchor_pairs` |
| 8 | **M = 2 flat clock** (one canonical pair per polarisation). Audit 02's pairwise Hardy number over the v-family crosses 1 at s ≈ 95. Fock λ_min agrees: it grows at s = 50 and saturates at s = 200. **Near-critical flat controls decelerate:** at s = 100 (F = 0.94) the ratio is 1.10, with slopes 0.013 → 0.004; at s = 120 (F = 0.74) it is 1.02 (K = 32, Ξ* = 8…20). | F_max = 1.69 (s = 50), 0.94 (100), 0.74 (120), 0.16 (300); λ_min 13.8 → 34.8 → 178 at s = 50 (K = 24); 1.74734 → 1.74744 at s = 200 (K = 32) | `test_m2_flat_clock_hardy_threshold_and_lambda_min` |
| 8b | **The onset rises with M** (single polarisation, flat). M = 2 saturates by s ≈ 100; M = 4 (two oscillators) still grows by more than 3× over Ξ* = 4…16 at s = 150, and decelerates at s = 200. Evidence covers M ∈ {2, 4} only. | M = 2 slopes at s = 75: 0.11 → 0.03; M = 4 at s = 150: 0.11, 0.25, 0.13 (K = 18) | `test_flat_onset_moves_up_with_radial_cutoff_m4_vs_m2` |
| 9a | **M = 2 curved clock.** At s = 200, where the flat model saturates, the curved λ_min keeps rising, with an *accelerating* slope (0.028 → 0.059 → 0.072). Near-critical flat cases instead decelerate (row 8). Agreement checks: K = 24/32 and both e^{2ẑ¹} truncations (P e^{2q}P and e^{2PqP}) agree within about 4%, and doubling the s/v quadrature changes λ_min by under 3%. **Controls:** the curved path with e^{2ẑ¹} → 1 reproduces the flat values to 10⁻⁸; replacing it by the c-number e^{2⟨z¹²⟩} saturates (ratio 1.012). So the growth comes from the operator content of e^{2ẑ¹}. At s = 400 the result is inconclusive (the slope falls with K); at s = 800 and 1600 the model saturates. *Within M = 2, curvature moves the collapse onset from s ≈ 50–100 to between 200 and 400.* | 1.959 → 2.195 → 2.78 → 3.70–3.91 (Ξ* = 8…20; spread over K and quadrature) | `test_m2_curved_clock_widens_collapse_window` |
| 9b | **What Ω₀ drops.** The exact first-order field-dependent bracket {z¹(s₁), z²(s₂)} has vacuum standard deviation / \|{z¹(s₁), z¹(s₂)}\|₀ of order 1 at every M. It scales as s^{-1/2} and grows only weakly with M (slope 0.17 ± 0.06). Its signed linear functional (δΠ = −Π₀Ω₁Π₀) matches a central difference of the exact inverse +Ω⁻¹. | 1.8–3.0 (s = 100), 0.57–0.96 (s = 1000), M = 8…128; signed functional to 3 × 10⁻¹¹ (M = 8, 16) | `test_dropped_nonlinear_cross_bracket_is_order_one` |

### Interpretation (finite-cutoff, scope-bounded)

- **Mitigate, preserve or worsen? Worsen, at two strengths of evidence. It never mitigates in this model.**
  - **Solid:** curvature worsens the vacuum UV growth of ⟨Ξ⟩ (result 4, at every ε tested; the magnitude is cap-dominated).
  - **M = 2 evidence only:** curvature widens the finite-cutoff collapse window (result 9a, with controls).
  - Normal ordering removes the vacuum divergence only by losing positivity (result 5).
- **Reachability.** The thresholds behave as follows:
  - The Weyl-exp cutoff and single-Ξ domain loss scale with κ ∝ s/(2j+1) at every M tested (results 5–6).
  - The *discriminating* collapse onset (results 8, 8b, 9a) is measured only at M = 2 and M = 4. It rises with M, from s ≈ 50–100 to s ≈ 150–200.
  - This is consistent with, but does not establish, strong effects needing radial resolution of order s (trans-Planckian for s ≫ 1), as in the Issue #7 reachability note.
  - The discriminating observable is **not yet multi-mode** beyond two oscillators per polarisation.
- **K direction is not used as a signature.** In the flat s = 50 case λ_min rises with K; in the curved s = 200 case it falls with K (5.81 → 3.84 → 3.70 at Ξ* = 20, K = 16/24/32) and converges. The signature used is growth in Ξ* of the K-converged value, within the stated spread.
- **Self-consistency caveat (result 9b).** Where the effects are large, the dropped nonlinear bracket is O(1). The linear-canonical (Fock) quantisation that both the paper's Sec. 4.2 and this model use is therefore *not self-consistent* there. A faithful test needs a quantisation of the exact Ω = ι*δΘ. That is beyond this draft.

## (b) What remains open (continuum, not shown here)

1. **No continuum statement.** The finite-M/K results neither prove nor refute that Ω_A ∈ closure of Dom(Q) (C.13) as M → ∞. The Shale diagnostic (result 2) shows that the choice of Gaussian in (4.7) becomes inequivalent in the limit.
2. **No multi-mode collapse criterion.** Audit 02's Hardy theorem, imported here, covers 1-mode pairs only (M = 2). For M ≥ 4 there is only the λ_min diagnostic, which cannot certify emptiness at finite K.
3. **Exact nonlinear Ω is not quantised.** Result 9b sizes the error; it does not correct it.
4. **One generator, one harmonic, fixed ϱ_S.** The model omits the angular coupling, the ρ̂ and â^{-1/2} factors of (4.26), edge modes, many generators, and summing harmonics in e^{2z¹(y)}, which a point value requires.
5. **Fock truncation.** e^{2ẑ¹} is unbounded. Its two truncations agree only to about 4% at K = 24–32. Small-K plateaus are not used as evidence; see S10 v1.1.0's K = 300/400 lesson.

## Calibration disclosures

These thresholds were set or corrected while the suite was being written, before it first passed. None was loosened after it passed.
- A planned "K = 16 vs 20 agree to 5%" assertion for the flat s = 50 case was dropped. That regime is not K-converged at small K, so the test now asserts growth at each K.
- "Curved ⟨Ξ⟩ > 10³⁰ at s = 100, M = 32" was corrected to > 10²⁵. The measured value is 4.2 × 10²⁶; the original threshold was a misremembered number.
- The flat saturation check runs at K = 32 with the strict bound < 1.001 (measured 1.00006). At K = 24 a truncation creep of 1.0011 appears.
- The identity control's tolerance is 10⁻⁶ relative, because the two code paths use different s-quadratures (measured agreement 4.5 × 10⁻⁹).
- The c-number control runs at K = 24, where it was measured. At K = 16 the same Ξ* = 20 truncation creep appears.

## Sign-convention note (2026-12-01)

**Change.** `ChiralModel.pi` is now Π = +Ω₀⁻¹. It is computed by `poisson_from_omega`, a self-contained copy of Audit 16's helper (suites do not import each other). It was previously −Ω₀⁻¹. The new sign agrees with Audit 16 and with Chandrasekaran (A.34)–(A.36).

**Why +Ω₀⁻¹.**
- Ω₀ = dα with α = κ∫v² ż·δz dv. Up to an exact term this is p dq, so Faddeev–Jackiw gives Π = +Ω⁻¹ and {q, p} = +1.
- In the continuum, Ω₀ = κ∫δx′∧δx is the operator −2κ∂. Its inverse is −sgn(v − w)/(4κ) for x, i.e. −sgn(v − w)/(2Kvw) for z = x/v with K = 2κ. That is the (A.36) coefficient on a null cone (p. 58, anchor checked in the PDF).
- The old docstring applied ω(X_F, ·) = dF to ω = +dα. That convention belongs to ω = −dα = dq∧dp, so it gave {q, p} = −1.
- The old comparator (1/2κ)∫f∫₀ᵘg carried the same reversed sign. The suite was therefore self-consistent but (A.36)-reversed.

**What flips** (signed quantities only):
- Π itself;
- `bracket_vs_continuum`: −1/(8πκ) becomes +1/(8πκ), and the reversed order flips with it;
- the p-columns of every Darboux frame: S_new = S_old·diag(I, −I), bitwise at M = 2 and 16;
- the signed first-order cross-bracket functional `lvec`, now δΠ = −Π₀Ω₁Π₀ (code and comment both changed).

**What is invariant.** Every number in rows 1 and 3–9b, and the Shale numbers in row 2, is unchanged. A scratch before/after run recorded 188 quantities (scalars, vectors and matrix rows) from every Π-dependent function at the tested configurations. Outside the four signed groups above, the maximum relative change is 3.6 × 10⁻¹⁵. The reasons:
- covariances use |Π| = (ΠᵀΠ)^{1/2}, which feeds ⟨Ξ⟩ flat and curved (rows 3–4) and the vacuum term of row 5;
- Williamson and symplectic eigenvalues are taken in absolute value (rows 5–6);
- the Shale γ becomes DγD with D = diag(I, −I), so its trace and eigenvalues are unchanged (row 2);
- in the Riccati test, D flips only A_qp, which conjugates the generator and leaves Re Z unchanged (row 6);
- Hardy numbers use det and tr(g₁⁻¹g₂) (row 8);
- every Fock λ_min (rows 8, 8b, 9a, including the controls): p → −p is elementwise complex conjugation of the Fock matrices, because q is real and p imaginary, so the spectrum is unchanged;
- the 9b ratio has two factors of Π over an absolute value;
- rows 1 and 7 do not use Π.

**Regression and fault injection.**
- Row 2's witness now asserts, in addition:
  - {q, p} = +1 for the shared helper;
  - the M = 2 canonical pair;
  - +1/(8πκ) against both the θ-form and the direct (A.36) sgn kernel, for κ = 1 and 0.7;
  - Ω₀ = dp∧dq in both Darboux frames.
- Row 9b's witness asserts the signed functional against a finite difference of the exact inverse.
- Seven throwaway sign mutants were all killed (scratch runner, `-W error`):
  - Π flipped inside the helper: rows 2 and 9b fail;
  - `self.pi = −poisson_from_omega(…)`: row 2 fails;
  - the old inline `−inv(Ω₀)`: row 2 fails;
  - the θ comparator alone at its old sign: row 2 fails;
  - the (A.36) comparator's sign flipped: row 2 fails;
  - `lvec` at its old sign: row 9b fails;
  - the R² pair written as dq∧dp: row 2 fails.
- The witness count is unchanged (11).

**Cross-audit check** (scratch only, not a witness):
- Audit 08's signed first-order {z¹(0.45), z²(0.7)} equals a central difference of Audit 16's exact Galerkin Π(c) = +Ω(c)⁻¹ to 10⁻¹¹ (M = 8, 16, s = 100).
- {z¹, z¹}₀ agrees with its sign.

**Audit 16's text.** Audit 16 states that "Audit 08 uses −Ω⁻¹" (its PROOF.md *Consequence for Audit 08*, the `exact_bracket.py` docstrings and the test header). Those statements describe Audit 08 before this note. They are outside this Route A change and are left for a follow-up. The quantities Audit 16 imports from Audit 08 (Ω₀ = 2κT, the covariance ½|Π₀| and the 9b ratio) are unchanged.

## Reproduce

```bash
PYTHONDONTWRITEBYTECODE=1 python -B -m pytest -q -s --noconftest -p no:cacheprovider audits/08-nonlinear-clock-operator
```

## Provenance

[Team Opus] is an operator-directed AI agent team (Claude Opus 5.5 via Claude Code). This is not independent specialist peer review.

Lineage credited:
- Audit 02 (S01): the 1-mode Hardy collapse theorem, imported;
- S04, S10 v1.1.0, S15, S16: the linearised clock obstructions;
- Shale (1962) and Feldman (1958);
- Fewster–Roman (gr-qc/0209036) and Simon (1978): the singular quadratic-form context.

No external code was reused.
