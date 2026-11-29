# Audit 06 — First-principles audit of the one-loop logarithm in Sec. 5.3 (C09 / T07)

**Target:** claim `C09`, task `T07`. V. Chandrasekaran, *An algebraic quantization of gravity from the null cone*, arXiv:2611.34924v1. The audit covers Sec. 5.3, pp. 45–49:
- Eqs. (5.51), (5.54b–c), (5.56)–(5.58), (5.59), (5.61) (footnote 23), (5.63) (footnote 24), (5.65)–(5.69);
- App. D.3, Eq. (D.48);
- refs. [34] (Sen), [71] (Bastianelli–Bonezzi–Melis) and [73] (Fursaev–Patrushev–Solodukhin).

**Comparison source:** A. Sen, arXiv:1205.0971v2. The equations used are (1.1), (1.2), (1.4), (1.5), (2.21)–(2.22) and (4.5).

**Layer 1:** `test_sen_log_heat_kernel.py` contains 10 flat pytest witnesses. They use SymPy, exact `Fraction`/`Rational` arithmetic and mpmath, and the library is `sen_log_heat_kernel.py`. The numbers 53/45, 106/45, 212/45, 257/302 and 257/90 are never inputs. They appear only on the right-hand side of assertions. A scratch mutation run confirmed that the suite is sensitive to its inputs. Each of four seeded errors made 1–5 of the 10 tests fail:
- the Lichnerowicz E normalisation;
- the ghost multiplicity;
- the sign of the Θ(ℓ)Θ(n) term in (5.67b);
- the Gauss–Bonnet potential.

## What is computed (Layer 1)

| # | Statement | Paper anchor | Witness |
|---|---|---|---|
| 1 | Euclidean Schwarzschild is Ricci-flat with Kretschmann scalar 48M²/r⁶. Its smooth period is β = 4π/f′(r_h) = 8πM. With period n·8πM, (1/32π²)∫√g E₄ = 2n, so χ = 2 at n = 1. Everything is computed from the metric. | (5.67a) | `test_euclidean_schwarzschild_euler_number` |
| 2 | Take ds² = dρ² + F(ρ)²dτ² + R(ρ)²γ_k with *arbitrary* F and R. Then √g E₄ = s_k(θ) dW/dρ exactly, with W = −8F′(k − R′²), for k = 1, 0, −1. So ∫E₄ depends only on F′ at the tip. The opening-angle (corner) term is therefore exactly 8π(1−n)∫_S R[q] dA. Applied to Schwarzschild, W reproduces 64π²n from route 1 independently. | (5.67a–c), ref. [73] at first order | `test_opening_angle_corner_term_gauss_bonnet` |
| 3 | On spherical cuts of Schwarzschild in ingoing Eddington–Finkelstein coordinates (ℓ·n = −1), Eq. (5.67b) holds *identically in r*. The null extrinsic curvatures come from Christoffel symbols. Θ(ℓ)Θ(n) = −2/(27M²) ≠ 0 at r = 3M, and Θ(ℓ) = 0 exactly at r = 2M (Eq. 5.51). Also ∫_S R[q] dA = 8π and R(ℓ,n,ℓ,n) = −2M/r³. | (5.51), (5.67b) | `test_gauss_identity_567b_on_schwarzschild_cuts` |
| 4 | The Gilkey/Vassilevich b₄ formula, including its R·E, E² and Ω² terms, is checked against exact spectra on the unit S⁴. ζ(0) is computed via Hurwitz zeta. The scalar gives 29/90 = ζ(0) + 1 zero mode. The Hodge Laplacian on 1-forms (exact plus coexact spectrum) gives −2/45. | normalisation of ref. [71] input | `test_heat_kernel_b4_formula_matches_exact_s4_spectra` |
| 5 | Explicit bundle traces on the *computed* Schwarzschild Riemann tensor. The symmetric-tensor (de Donder) operator gives 190, the vector operator −11, and graviton − 2×ghost gives 212 (all in units of Riem²/180). Without ghosts the result is 190 ≠ 212. The same code gives Sen Eq. (1.2)'s pattern in units of 1/90: scalar 2, Maxwell with ghosts −26, Dirac 7 (explicit Euclidean γ-matrices), graviton 424. | 53/(45(4π)²) prefactor in (5.67c); Sen (1.2) | `test_graviton_ghost_b4_on_schwarzschild_and_sen_controls` |
| 6 | The same 212 appears on five random *exact rational* algebraic Weyl tensors (10 free components). So the coefficient is pointwise algebraic on any Ricci-flat background, not a Schwarzschild coincidence. | (5.67c) | `test_graviton_ghost_b4_on_random_exact_weyl_tensors` |
| 7 | Assembling the computed pieces gives [212/180/(4π)²]·8π∫_S R[q]·log s^{1/2} = (106/45) log s. This equals half of the smooth-bulk C_local = [212/180/(4π)²]∫Riem² = 212/45 (Sen Eq. 2.22). | (5.67c) | `test_eq_567c_assembled_and_equal_to_half_smooth_bulk_c_local` |
| 8 | Start from Tr(C_b†C_b) ∝ s^a, the measure ds/(4πs)^{1/2} of (5.66), and s_* ∝ ℓ² (footnote 24). Then (5.57b) gives q = (2a+1)/(2a+2). This is consistent with (5.58), (5.63) and footnote-23's (5.61), with ⟨s⟩/s_* = (2a+1)/(2a+3). The −½ in (5.69) is *the same factor* as the (5.66) measure read as dM, so the fixed-mass coefficient is exactly a. | (5.56)–(5.69) | `test_clock_power_counting_eqs_558_to_569_symbolic` |
| 9 | At the computed a = 106/45: q = 257/302, the (5.65) coefficient is 257/90, the fixed-mass coefficient is 106/45, and ⟨s⟩/s_* = 257/347. | (5.65), (5.68), (5.69) | `test_clock_power_counting_at_computed_exponent_and_ratio_pinning` |
| 10 | Summing exp S_BH(M, J₃) over integer J₃ with the Kerr entropy 2π(M² + √(M⁴−J²)) shifts the fixed-J₃ log coefficient by +1·ln a. The singlet count n(0) − n(1) shifts it by −2·ln a. These are measured numerically as slopes at M = 16…128 and match the differences between Sen (1.1), (1.4) and (1.5). The comparison uses Sen's mixed ensemble, (1/2)(212/45) = 106/45 = Eq. (5.69). | (5.69); Sen (1.1)–(1.5) | `test_ensemble_shifts_from_kerr_entropy_vs_sen` |

## Findings

**F1. The agreement with Sen is structural; it is not an independent cross-check.** Both routes use the same local graviton+ghost coefficient 212/180, from ref. [71] (Bastianelli–Bonezzi–Melis) in the paper, and from Sen Eq. (1.2), which cites Solodukhin, arXiv:1104.3712 (Sen ref. [27]).
- The paper's opening-angle term is 8π∫_S R[q] dA = 64π².
- Sen's smooth Euclidean bulk is ∫Riem² = 32π²χ(M_E) = 64π².

These are equal because χ(M_E) = χ(S²) = 2 for the cigar × S² (rows 1, 2 and 7). Given the shared Seeley–DeWitt input, Eq. (5.69) agrees with Sen's mixed ensemble by Gauss–Bonnet. This audit therefore confirms the *arithmetic and geometry* of (5.67a–c). It does not confirm that the Lorentzian clock construction independently reproduces a Euclidean result.

**F2. q carries no information beyond a = C_local/2 (row 8).** The map a ↦ q = (2a+1)/(2a+2) is invertible bookkeeping. The −½ in Eq. (5.69) is exactly the (5.66) measure ds/s^{1/2} ∝ dM. So in the fixed-mass ensemble the clock fraction drops out: the coefficient is the exponent of Tr(C_b†C_b) itself. The intermediate values 257/302 and 257/90 are consequences of 106/45, not extra checks.

**F3. At one loop, ℓ(D)/r_h is pinned rather than free (row 9).** Page 47 (and prior pre-v0.7.0 ledger wording) allowed any "fixed ℓ(D)/r_h > 1 − ε". But the paper's own footnote 24 gives (5.63), the density on [0, s_*]. Footnote 23 gives (5.61), q = 2x²/(1+x²) with x = (1−ε)r_h/ℓ(D). Together with (5.59) these force x² = ⟨s⟩/s_* = 257/347, i.e. ℓ(D)/r_h = (1−ε)·(347/257)^{1/2} ≈ 1.162(1−ε).
- At this value the bounds (5.54b–c), x² ≤ q ≤ x, hold.
- For a generic choice they fail. For example, ℓ(D)/r_h = 2(1−ε) gives x = ½ < q = 257/302, which violates (5.54b), and (5.61) would then give q = 2/5.

The ratio is an output of the one-loop ensemble, through ⟨Â⟩ = 4πr_h², not an independent input. This is not an inconsistency in the paper's numbers. It is a restriction on how the family in (5.65) may be parametrised.

**F4. Ensemble precision (row 10).** Eq. (5.69) matches specifically Sen's *mixed* ensemble (1.4): fixed M, summed over J₃ eigenvalues, coefficient C_local·ln a. The other two ensembles differ:
- fixed J₃ (Sen 1.1): (167/45) ln a = (167/90) ln A;
- singlet (Sen 1.5/4.5): (77/45) ln a = (77/90) ln A.

The paper's remark that rotational fluctuations shift s by O(1) at fixed M is consistent with the Kerr Gaussian, ΔS ≈ πJ²/M² = O(1) for J ~ M.

**F5 (Layer 2 question, not resolved here).** The cancellation argument on p. 48 compares cyclic and separate gluing of n copies. That comparison determines (1 − n∂_n) log Tr[(C_b†C_b)ⁿ] at n → 1, an entropy-type quantity. Eq. (5.67c) assigns the resulting coefficient to log Tr(C_b†C_b) itself. For the smooth Euclidean saddle both have log coefficient C_local·ln a (by F1), so the number is unaffected here. The identification step, and its interplay with the e^s disk factor of (D.48), is not verified by this audit.

## What this audit does NOT show (scope)

- **Imports are not re-derived.**
  - The general Gilkey b₄ formula is spectrally validated on S⁴ but not proved.
  - The de Donder graviton and vector-ghost operators are taken as standard.
  - The squashed-cone formula of ref. [73] is used only to first order in (1 − n). There it agrees with the E₄ route, because the (4Ric² − R²) difference is quadratic in the regularised Ricci tensor. Note also the primary spin-2 conical-heat-kernel caveats outside this audit's scope: Fursaev & Miele ([hep-th/9605153](https://arxiv.org/abs/hep-th/9605153), Sec. 5.1) proved that for spin-2 Lichnerowicz operators the singular-cone heat kernel can differ from substituting distributional cone curvature into smooth ("blunt cone") bulk coefficients, Solodukhin ([arXiv:1502.03758](https://arxiv.org/abs/1502.03758), Secs. 6–7) highlighted spin-2 contact-term gauge dependence, Bastianelli–Bonezzi–Melis ([arXiv:2206.13287](https://arxiv.org/abs/2206.13287), Sec. 3) note off-shell gauge dependence of the $R_{\mu\nu}^2$ and $R^2$ terms, and ref. [73] shows $O((1-n)^2)$ regularization dependence plus Weyl extrinsic-shear terms on non-umbilic trapped surfaces.
  - Sen's zero-mode analysis is not re-derived. `sen_ensemble_coefficients` *transcribes* Sen (1.1), (1.4) and (1.5), and only their *differences* are tested against the Kerr computation.
- **No physical equivalence is checked** between the paper's Lorentzian replica/clock construction and Sen's Euclidean saddle (F1, F5).
- **No finite-dimensionality or trace-class result.** Nothing here addresses C07, on which C09 depends, so C09 remains `open_or_blocked` (blocked upstream on C07).
- **Nothing beyond one loop.** No matter fields beyond the controls, no non-Ricci-flat backgrounds, no Kerr–Newman, no higher loops.
- **The Kerr J₃ sums use the classical entropy only.** They support the ensemble *shifts* (+1, −2 in units of ln a), not Sen's absolute C_local − 1.

## Reproduce

```bash
cd audits/06-sec53-sen-log-heat-kernel
PYTHONDONTWRITEBYTECODE=1 python -B -m pytest -q -p no:cacheprovider test_sen_log_heat_kernel.py
```
The run takes about 8 s on an Apple-silicon laptop with the pinned `requirements.txt`.
