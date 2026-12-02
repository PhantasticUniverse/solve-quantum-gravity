# Audit 24 — Junction J02: implication lattice of the C07 routes A01(i), A01(ii), A02, A03; an audit of v2 Sec. 7.3 and App. F.3; and Mogni P05 Thm. 6.1 versus finite rank (C06 / C07 / C11 · T03)

**Target:** junction `J02` (`campaigns/001-chandrasekaran-2611.34924/junctions/J02.json`), claims `C07` (with `C06` and `C11` where stated), task `T03`, question `Q01`, assumptions `A01`–`A04`.

**Primary sources read before any code was written.** No code was imported from another suite. Equations whose typography carries the content (overbars, fractions) were checked on the rendered PDF pages, since plain-text extraction drops overbars.
- **arXiv:2611.34924v2:**
  - Sec. 5.3, pp. 45–52, Eqs. (5.26a)–(5.51): (5.42a)–(5.45) on p. 50, (5.46)–(5.51) on p. 51;
  - Sec. 7.3, p. 62; p. 40, Eqs. (4.41)–(4.42);
  - App. C: (C.13)–(C.14) on p. 76, (C.15)–(C.16) on p. 77;
  - App. D.2 (from p. 83) and D.3 (pp. 86–89): (D.16)–(D.23) p. 84, (D.24)–(D.31) p. 85, (D.32)–(D.38) p. 86, (D.39)–(D.45) p. 87, (D.46)–(D.52) p. 88;
  - App. E (from p. 89): Condition 5, (E.4)–(E.5), p. 90; (E.15a)–(E.17), p. 92;
  - App. F.3: (F.13)–(F.15) p. 96; (F.16)–(F.17d) and footnote 34 p. 97; (F.17e)–(F.17f) and footnote 35 p. 98.
- **arXiv:2611.34924v1**, for numbering only.
- **Mogni P05, arXiv:2611.40520v1:** Sec. 5 (Prop. 5.1, p. 10; Cor. 5.2, pp. 10–11); Sec. 6 (Thm. 6.1, p. 12); App. C ((27) p. 18; (28)–(29) and the gap compression p. 19; the determinant step and (30)–(31) p. 20). His reference [1] is unversioned; the equation numbers he cites are v1's.
- **In-repo:** `J02.json`, `A01.json`–`A04.json`, `Q01.json`; Audits 01 (`Sec52Audit.lean`), 07, 09, 12, 13, 15 and 22.

**Equation numbering.** Chandrasekaran numbers are **v2** unless marked v1. Sec. 7.3 and App. F are new in v2; v1 has neither. The map was checked against the text of both PDFs:

| v1 | v2 | content |
|---|---|---|
| (4.29)–(4.30) | (4.41)–(4.42) | composition law; open-cut Cauchy–Schwarz |
| (5.30c) | (5.35c) | floor `e^{-s_*} m_{b,D} 1 ≤ C_b†C_b ≤ 1` |
| (5.31), (5.32), (5.33) | (5.36), (5.37), (5.38) | cut expectation; boost bound; `O = sin(j_L σ_L) sin(j_R σ_R)` |
| (5.38) | (5.43) | `Z_P[X] ≤ 0 < Z[X]` |
| (5.39c) | (5.44c) | `d_D = dim H_D < ∞` |

App. D keeps its numbers. (E.15b) and (E.17) move from v1 p. 79 to v2 p. 92.

**Layer 1:** 22 flat pytest witnesses in four files: 15 symbolic (SymPy or exact `Fraction` arithmetic at the core) and 7 numerical. They use fixed seeds and run in about 11 s on the pinned environment (numpy 2.5.2, sympy 1.13.2, mpmath 1.3.0). Mutation testing is reported in [MUTATION_AUDIT.md](MUTATION_AUDIT.md).

> **Read this first: what is whose.**
> - **Chandrasekaran (v2)** derived everything in the Part I.A table, including the coefficient ½ in (F.16), which gives the sharp Markov subestimate for the projected resolvent vector, and the replica criterion (D.47). We re-derive and credit each step.
> - **Mogni (P05)** proved:
>   - Prop. 5.1: `c dim H_D ≤ Tr(C_b†C_b) ≤ dim H_D`;
>   - Cor. 5.2: normalised cut probabilities vanish on finite-rank tests at infinite dimension, and `w_χ/p_χ ≤ d ≤ w_χ/(c p_χ)`;
>   - Thm. 6.1 and its proof (gap compression and determinants), with the packets (27)–(28) and the displacement identity (29);
>   - on the same packets, that the (D.40) radial term is bounded below by a constant times `e^{2L}/L` (p. 20), and the exact readings (30)–(31).
> - **Audit 01** (Lean) separated cut signs from cut convergence, derived the rank bound from a trace ceiling and the floor, and exhibited exhaustion dependence.
> - **Audit 07** gave the transfer `R ≥ f^n Tr σ^n` (compression contracts Schatten norms), hidden-weight controls and a saturating-potential window with a scattering band.
> - **Audit 09** separated the energy filters of Condition 5 from the ordinary trace.
> - **Audit 12** (Team Astra) gave:
>   - R1, the min–max comparator count;
>   - R2, the capture certificate `Z ≤ h^{-1/(n-1)}/f`;
>   - R3: the margin reductio and the nuclear gluing law; a convergent signed insertion at infinite identity trace; an **infinite-rank model with an independent positive uncut reference, open gluing and a uniform negative cut margin** (the existence half of Theorem I.1 below); and a shifted-subtraction example of identity-subtraction divergence;
>   - the spectator-tower orbit that any finite-rank argument must lift, remove as gauge, or break.
> - **Audit 13** (Lean) proved the C08 exhaustion dichotomy for a nondegenerate area profile.
> - **Audit 15** treated the finite matrix trace pairing and conditional excess (finite dimension).
> - **Audit 22** supplied the unsubtracted-clock escape context.
> - **Team Astra (referee, Round 2)** observed that the full-domain inclusion in A03 already forces finite windows (closed graph theorem and compact embedding), so the negative ladder falsifies only a common-core comparison, and computed the optimal coefficient `((√5−1)/2)^{5/2}` of the complete (F.16) inequality. Both are restated and checked here.
> - **S16** formalised "a commuting orthonormal orbit forces infinite rank".
> - **Standard:** min–max (Courant–Fischer) for closed forms, Fatou for positive sums, the bathtub (Neyman–Pearson) principle, BCH for Weyl operators, clock and shift matrices, spectral calculus, and the identification of Hilbert–Schmidt operators with `H ⊗ H̄`.
> - **New here:**
>   - the sharp (F.15) envelopes (upper and lower) and the checks of the (F.14a) conjugation, the (F.17b) connected derivative and the operator form of (F.17f);
>   - two further realizations of Theorem I.1: an exact Model A and a Model B that runs the paper's own (D.23)–(D.25), (5.37) chain with the weight (5.30);
>   - the application of the Hilbert–Schmidt bridge to the cut vectors of (5.36)/(D.22), and its two readings of the uncut norm;
>   - the 20-pair lattice table under the repaired definitions, with two separating models, including two strongly exhaustive nets with different capture;
>   - the general identity-subtraction lemma, extending Audit 12's shifted subtraction;
>   - an explicit polynomial-packet computation of Mogni's (28), with error estimates and quadratures, and the explicit constant in the (D.40) lower bound;
>   - the free-clock capacity criterion and the C06/C07 trade-off with exact escape counts.
> - **Scope:** every model is an operator model. None is derived from the gravitational theory, and no gravitational dimension is decided here.

---

## Standing hypotheses and notation

`H = H_D = P_D H_ω` with `P_D` a clock projection, and `W = C_b†C_b` with **(SH)** `c 1 ≤ W ≤ 1`, `c > 0` (v2 (5.35c)).

Finite cuts are basis-adapted finite-rank projections `P`, written `Z_P = Tr(PW)`. In the doubled space `H ⊗ H̄`, the cut vector of (5.36)/(D.22) is

  `Φ_P = Σ_{i∈P} C_b e_i ⊗ ē_i`,  `‖Φ_P‖² = Z_P`,  `Ψ_P = Φ_P/‖Φ_P‖`,  `Z_P[X] = ⟨Φ_P, XΦ_P⟩`.

The boost acts on the conjugate copy by `e^{iηŝ*/(2π)}` (D.23). The insertion is `X = Δ_η Ô − (δ_η/2)1` (5.42a) with `‖Ô‖ ≤ 1`.

The uncut amplitude is `Z[X] = N_unc ⟨X⟩_{C_b}` ("gluing `C_b` to its time reflection multiplies `⟨X⟩_{C_b}` by its squared norm", p. 50). It has two readings (Part I.C): **A**, the canonical `⟨vec C_b, X vec C_b⟩` when `C_b` is Hilbert–Schmidt; **B**, an independently prepared normalisable uncut vector.

---

## Part I — v2 Sec. 7.3 (p. 62) and App. F.3 (pp. 96–98)

Sec. 7.3 states: "At fixed sources we can therefore choose B and b so that Z[X] > 0 … On the cut, (5.43) already gives Z_P[X] ≤ 0 for every finite union of cycles. Gluing compares these unnormalized amplitudes."

App. F.3 ends: "sufficiently weak, fixed sources on this one uncut preparation suffice for the right hand inequality in (5.42b)". So F.3 is the support for `δ_η/2 < ⟨Δ_η Ô⟩_{C_b}`, that is, `Z[X] > 0`.

### I.A — What App. F.3 proves validly (credit table)

| Step | Status | Witness |
|---|---|---|
| (F.13)–(F.14a) | **Exact, with the printed conjugation.** (F.13) has plain `v_j`; (F.14a) has conjugated `v̄_j` (rendered p. 96). The two-mode Wigner function of `Σ_j v_j a_j†\|Ω⟩`, computed directly from the wavefunction, is `(4\|α\|² − 1)W_Ω` with `α = Σ_j v̄_j z_j`, `z_j = (q_j−q_j^0)/(2Δq_j) + iΔq_j(p_j−p_j^0)/ħ`. At `v = (1, i)/√2`, `Δq_j = ħ = 1`, `q = (2, 0)`, `p = (0, 1)` this gives `W_1/W_0 = 7`; the unconjugated coordinate would give −1. The transform's convention is fixed first (`e^{ikx}ψ_0` peaks at `p = +ħk`). | `test_f13_f14a_conjugated_coefficients_pointwise_two_mode_wigner` |
| (F.14b) `W_1 = (4\|α\|² − 1)W_{Ω_{A'}}` | **Exact.** SymPy Wigner transform of `a†ψ_0`; the Gaussian is (C.16a). | `test_f14_wigner_constant_five_and_f15_sharp_envelope` |
| (F.14b) `∫W_Ω(4\|α\|²−1)² = 5`, "independent of the coefficients v_j" | **Exact.** For (F.14a) with one or two modes and symbolic `Δq_j, ħ, v_j`, the moment is `8\|v\|⁴ − 4\|v\|² + 1`, which is 5 at `\|v\| = 1`. Both quadratures of α have variance 1/4 and are uncorrelated; conjugating `v_j` does not change this. | same |
| (F.15) `\|∫W_1 f_0\| ≤ (5∫W_Ω f_0)^{1/2}` for `0 ≤ f_0 ≤ 1` | **Valid** (it uses `W_Ω ≥ 0` and `f_0² ≤ f_0`). **Sharpened:** with `m = ∫W_Ω f_0`, the exact supremum of `∫W_1 f_0` is `m(1 − 2 log m)`, attained by the upper-tail indicator of `{2\|α\|² ≥ −log m}` (under `W_Ω`, `2\|α\|²` is Exp(1)); the infimum is `m + 2(1−m) log(1−m)`, attained by the lower-tail indicator. The constant filters give the endpoint values 0 and 1. Since `W_1/W_Ω ≥ −1`, the negative part is at most `m`, so the upper envelope also bounds `\|∫W_1 f_0\|`. It is at most `4e^{−3/4}/√5 < 0.846` times the printed bound and is `o(√m)`. | same |
| (C.14)–(C.15) → (F.16) | **Valid as printed. The printed ½ gives the sharp Markov subestimate for the projected resolvent vector.** With `M` the closure of the clock form domain and `Ψ_L = L(L + û)^{−1}P_Mψ` ((C.14), p. 76), `‖ψ−Ψ_L‖² + Q[Ψ_L]/L = 1 − ⟨ψ\|Ψ_L⟩` and `Q[Ψ_L] ≤ L/4` (equality at `u = L`) hold exactly. Markov gives `‖(1−P_D)Ψ_L‖² ≤ L/(4ℓ)`, the square of the coefficient `½(L/ℓ(D))^{1/2}` printed in (F.16) (p. 97). Point masses at `L(1+1/n)` with `ℓ = L` give `(n/(2n+1))² → 1/4`, so this Markov subestimate is sharp. The complete inequality has a smaller optimal coefficient: with `p = ‖(1−P_D)ψ‖²`, `d = 1 − ⟨ψ\|Ψ_L⟩` and `x = ℓ/L`, spectral calculus (including `M^⊥`) gives `d ≥ px/(1+x)`, so `√p ≤ √d + C(L/ℓ)^{1/2}` with `C = sup_x √x(1 − √(x/(1+x))) = ((√5−1)/2)^{5/2} ≈ 0.3002831` (Team Astra, Round 2). A point mass just above `ℓ` at `x = (√5−1)/2` approaches `C`; it is not attained. The window projection is extended by zero on `M^⊥` (p. 77), so (F.16) holds for every normalised input, including `ψ ∈ M^⊥`. Membership `\|1⟩ ∈ M` is what makes the overlap loss `1 − ⟨1\|Ψ_L⟩ → ‖(1−P_M)\|1⟩‖²` vanish as `L` grows; F.3 argues it on p. 97 through displaced Gaussians and (C.18). Its status is the `C06`/`J03` issue (Mogni Thm. 3.1, Audit 22) and it is granted here. The window is closed: a reading `u = ℓ` is accepted. | `test_c15_identity_f16_printed_coefficient_sharp_and_projected_domain` |
| (F.17a) | **Exact identity.** For a unitary `B` with `[B, P_D] = 0`, `⟨ψ\|B\|ψ⟩ − ⟨ψ\|P_D B P_D\|ψ⟩ = ⟨(1−P_D)ψ\|B\|(1−P_D)ψ⟩`. Equality holds in the bound when `B = 1` off the window. | `test_f17a_f17d_excluded_component_bounds_exact_and_attained` |
| (F.17d) | **Valid and attained**, in the normalised-vector form: Cauchy–Schwarz gives `≤ 2p‖ψ_L‖‖ψ_R‖`, and the signed value is `+2p` for opposite right components. The printed `G`-weighted form for the (F.4) wavefunctions is not checked separately. | same |
| (F.17b) | **The definition checks.** `−Re ∂_{j_L}∂_{j_R} log(Z_η/Z_0)\|_0` is the change of the *connected* covariance: the normalisation of the unnormalised `Z` drops out and disconnected means are removed (checked on finite source distributions with nonzero means, and on a Gaussian with means). The sine quotient of (F.17f) tends instead to the change of the uncentred moment `E[XY]`. The two agree when the product of single-insertion means is boost-invariant, for example when single insertions have zero expectation, as F.3 arranges on p. 97. | `test_f17b_connected_source_derivative_and_f17f_operator_limit` |
| (5.34), (D.21), (F.17c) | **Leading term exact.** The boost ratio is `4e^η/(1+e^η)² = sech²(η/2)`, which is 3/4 at `η = log 3`. (D.21)'s vacuum side is `c_⊥ tanh²(η/2)/4`. The point-insertion one-loop change is `e^η G_0(−d, e^η d) − G_0(−d, d) = c_⊥/(16d²)` at `η = log 3`, the leading term of (F.17c). The printed factor `1 + O((Δu/d)² + d²/b²)` (insertion width; regular part of the correlator on `g_0`, (D.21)) is **not** checked. | `test_one_loop_boost_ratio_d21_and_f17c_value` |
| (D.20) | **Exact.** `E sin(j_L X) sin(j_R Y) = e^{−(j_L²G_LL + j_R²G_RR)/2} sinh(j_L j_R G_LR)` follows from the characteristic function and agrees with 80-point Gauss–Hermite to 1e-13. It is odd in `j_L`. | `test_d20_sin_sin_closed_form_f17f_limit_and_d49_cauchy_schwarz` |
| (F.17f) | **Valid under the stated second-moment hypotheses.** Commuting (Gaussian) form: `⟨Ô⟩/j² → G_LR` by dominated convergence (`\|sin a sin b\| ≤ \|ab\|`). Operator form: for self-adjoint `A` and `ψ` with finite second moment, `sin(jA)ψ/j → Aψ` in norm by spectral calculus (error `≤ j²‖A³ψ‖/6` on the test data), so `Re⟨ψ, sin(jA) sin(jB)ψ⟩/j² → Re⟨Aψ, Bψ⟩` for the boosted and the unboosted vector separately, hence for their difference. This is checked with non-commuting `A, B`. | the (D.20) witness and the (F.17b) witness |
| (D.49) | **Exact.** Cauchy–Schwarz gives `Z_2cyc/Z_1² ≥ 1/∫e^s d(s)`, with equality iff `k_a(s) ∝ e^s`. | the (D.20) witness |
| (D.36), (F.17e), footnotes 34–35 | **Order-of-magnitude estimates** (`≲`, "up to logarithms"). They are credited as heuristics, not verified. | — |

**Conclusion of I.A.** Modulo the stated hypotheses (one-loop saddle, `\|1⟩ ∈ M` for the vanishing of the overlap loss, renormalised moments of order one, the unchecked (F.17c) corrections), App. F.3 supports `⟨Δ_ηÔ⟩_{C_b} > δ_η/2`. It establishes neither:
- (i) finiteness of the squared norm `N_unc` that turns this into a finite `Z[X] > 0`; nor
- (ii) any relation between `Z[X]` and the cut amplitudes `Z_P[X]`.

### I.B — Theorem I.1: (a) + (b) + (c) are consistent with `dim H_D = ∞` for an independently prepared uncut vector

There are Hilbert-space models with `dim H_D = ∞` and an independently prepared, normalisable uncut vector that satisfy all of:
- (a) `Z[X] > 0` (App. F.3);
- (b) `Z_P[X] ≤ −γ Z_P` with `γ > 0` on every finite union of cycles (5.43), with a uniform margin;
- (c) the floor (5.35c) and open-cut Cauchy–Schwarz (4.41)–(4.42).

In them `Z_P[X] → −∞`, so `lim_P Z_P[X] = Z[X]` fails.

**Credit.** Audit 12 (R3, its second complete-cycle model) already gave such a model: an infinite-rank model with an independent positive uncut reference, open gluing and a uniform negative cut margin. Models A and B are two further realizations. Both use reflections `Ô = 1 − 2\|Ψ_unc⟩⟨Ψ_unc\|` chosen together with the uncut vector; neither synthesizes the physical shear insertion of (5.38) and (5.42a).

- **Model A (exact).** Areas are `s_0 = 0`, `s_1 = π/2`, and `π/4` otherwise; `w_i ∈ {1, 1/4}`; `η = 2π`. Take `Ψ_unc = (e_0⊗ē_1 + e_1⊗ē_0)/√2` and `Ô = 1 − 2\|Ψ_unc⟩⟨Ψ_unc\|`.
  - Then `δ_η = 2(1 − cos²(π/4)) = 1` and, with `N_unc = 1`, `Z[X] = 1/2`.
  - `Ψ_unc` is orthogonal to the diagonal sector `span{e_i ⊗ ē_i}`, which contains both `Ψ_P` and its boost.
  - Hence `⟨Δ_ηÔ⟩_P = 0` and `Z_P[X] = −Z_P/2` exactly on **every basis-adapted** finite cut (an arbitrary subspace projection may mix the diagonal and off-diagonal sectors); `Z_P = 5n/4` on `n` cycles of length 2.
  - *Finite rank.* Restricted to its first two states, the net has the terminal cut `P = 1` with `Z_P = 5/4` and `Z_P[X] = −5/8 = ⟨vec C, X vec C⟩`. The margin and convergence hold, while the independently prepared uncut amplitude is `+1/2`. At finite rank the canonical limit exists and differs from the independent uncut amplitude, so identifying them, (ii-id) in Part II, is a separate input.
- **Model B (the paper's own chain).** `W = f_b(ŝ)e^{−ŝ}` (5.30) with `s_b = 1/4` and `σ_s = 1`, so `c = e^{−s_*}m_b` with `s_* = 1/2`. Each cycle has length `r = 160` and holds one vector outside `I = [1/4, 3/10]`; `η = 2π²`. `Ψ_unc = (e_α⊗ē_α + e_β⊗ē_β)/√2` sits on the areas 0 and 1/2, so `δ_η = 2 sin²(π/4) = 1`. On every sampled finite cycle union:
  - (D.23) holds: `‖(e^{iη(ŝ*−s_0)/2π} − 1)Ψ_P‖² ≤ η²/(4π²) Tr ρ_P(ŝ−s_0)²`;
  - (5.37) holds;
  - (D.24)–(D.25) hold: one outside vector per cycle, and spread `≤ (Δs)² + s_*²/(rc)`;
  - together these certify `\|⟨Δ_ηÔ⟩_P\| ≤ δ_η/2 − γ` with `γ > 0.048`. This is (5.42b) with a uniform margin.

  The exact value follows from `⟨Δ_ηÔ⟩_φ = 2(\|⟨Ψ_unc, φ⟩\|² − \|⟨Ψ_unc, Uφ⟩\|²)`:

    `Z_P[X] = δ_η (2√(w_α w_β)·1[α, β ∈ P] − Z_P/2) → −∞`.

  The uncut vector on the same two areas has `Z[X] = 1/2`.

Witnesses: `test_model_a_uncut_positive_and_exact_cut_margin_at_infinite_dimension` (symbolic) and `test_model_b_paper_chain_certifies_margin_while_cut_sums_diverge` (numerical).

### I.C — Theorem I.2: the missing bridge

**Setting.** `C` is bounded with `W = C†C`, and `P` runs over a directed family of basis-adapted finite cuts with `P → 1` strongly (for example the (D.24)–(D.25) cycle unions). The functional analysis is standard; what is used here is its application to the cut vectors of (5.36)/(D.22).

**(i) The open-cut limit always exists.** `⟨χ⊗ω̄, Φ_P⟩ = ⟨χ, CPω⟩ → ⟨χ, Cω⟩`, and (4.42) holds in its absolute-sum form, `Σ_{i∈P} \|⟨C†χ, e_i⟩⟨e_i, ω⟩\| ≤ ‖C†χ‖‖ω‖`, which bounds `\|⟨χ, CPω⟩\|`.

**(ii) Equivalent conditions.** The following are equivalent:
- (a) `sup_P ‖Φ_P‖ < ∞`;
- (b) `Φ_P` converges in norm;
- (c) the form `(χ, ω) ↦ ⟨χ, Cω⟩` is represented by a vector `Φ ∈ H ⊗ H̄`;
- (d) `C` is Hilbert–Schmidt, that is `Tr W < ∞` (**A01(i)**).

When they hold, `Φ = vec C` and `Z_P[X] → ⟨Φ, XΦ⟩` for every bounded `X`, with error at most `‖X‖(2‖Φ‖ε_P + ε_P²)` where `ε_P² = Tr((1−P)W)`.

*Proof of (ii).*
- `‖Φ_P‖² = Σ_{i∈P}⟨e_i, We_i⟩` is monotone in `P` and its supremum is `Tr W`. This gives (a) ⇔ (d).
- (d) ⇒ (b): the tail `Σ_{i∉P}⟨e_i, We_i⟩` tends to 0.
- (b) ⇒ (a): a convergent net is eventually bounded, and monotonicity then bounds it everywhere.
- (c) ⇔ (d): `⟨e_i⊗ē_j, Φ⟩ = C_ij`, so `‖Φ‖² = Σ\|C_ij\|² = Tr W`. ∎

**(iii) Under (SH) with `dim H = ∞`.** None of (a)–(d) holds: `‖Φ_P‖² ≥ c rank P`. The normalised cut states tend weakly to 0, since `\|⟨χ⊗ω̄, Ψ_P⟩\|² ≤ ‖χ‖²‖ω‖²/(c rank P)` on a total set and `‖Ψ_P‖ = 1`. This is Mogni's Cor. 5.2 in the doubled space.

**(iv) Margin version.** Suppose `Z_P[X] ≤ −γ Z_P` and `Z_P[X] ≥ −b` on a cofinal subfamily. Then `Tr W ≤ b/γ` and `dim H ≤ b/(γc)`. If moreover `Z_P[X] → Z`, then `Tr W ≤ −Z/γ` and `dim H ≤ −Z/(γc)`. This is Audit 12's R3 and S05; it is restated here, not new.

*Witnesses:* `test_open_cut_limit_exists_but_no_normalisable_uncut_vector` (symbolic: the signed pairing is eventually constant on two different exhaustions and obeys the absolute-sum bound, while `Φ_P` is not Cauchy; trace-class contrast with an exact tail) and `test_a01ii_convergent_signed_sum_margin_reductio_and_identity_subtraction` (margin bound, sharp).

**What exactly is missing between F.3 and Sec. 7.3.** The bridge is "`Z_P[X]` converges along the cycle net (ii-conv) **and** the limit is the uncut amplitude `Z[X]` (ii-id)". Under the margin `M_γ`, which (D.25) supplies when `dim H_D = ∞`, even boundedness `inf_P Z_P[X] > −∞` is equivalent to `Tr W < ∞`: (iv) gives one direction, and `\|Z_P[X]\| ≤ ‖X‖ Tr W` the other. With Prop. 5.1 it is therefore equivalent to F. Without the margin, convergence alone can hold at `dim H_D = ∞` (Part II, INF_CONV).

So under the margin no estimate on the uncut preparation alone can supply the bridge. It has to come from a gluing axiom (Sec. 3.6, "diffeomorphism invariance", p. 49) or an independent trace bound. App. F.3 contains neither.

There are two readings of the uncut norm `N_unc`.
- **Reading A ((E.15b), p. 92).** `⟨a\|b⟩_Σ = Tr_{H_Σ}(â†b̂)` identifies `N_unc` with `Tr(C_b†C_b)`. A finite positive `Z[X]` then already assumes A01(i), and Prop. 5.1 gives `dim H_D < ∞` with no boost (Mogni's point).
  - F.3 itself says (p. 97): "Closing `C_b` sums over every state admitted by the clock … The focusing bound (D.35) applies also to a mixed state of the polarization common to both insertions". A normal state proportional to `W` exists on `B(H_D)` iff `Tr W < ∞` (a theorem). It is an interpretation, not a quotation, that this mixed state is the normalised closure: **if** the mixed state meant is the normalised closure `W/Tr W` on `B(H_D)`, then that step presupposes A01(i).
- **Reading B (an independently normalised uncut saddle).** The identity `lim Z_P[X] = Z[X]` is an additional axiom, (ii-id). Theorem I.1 shows that (a)–(c) are consistent with `dim H_D = ∞` for an independently prepared uncut vector, and the two-state Model A shows that (ii-id) can fail even at finite rank.

**C11 composition.** (E.17) verifies Condition 5 through `\|Tr_{H_D} â\| ≤ d_D‖â‖`, which is sharp at `â = ±1` and uses (5.44c).
- Condition 5 (p. 90) restricts energies with smooth, compactly supported filters and asks that filtered closures be finite. Once the closure is specified as ordinary trace gluing ((E.15b)) and `W = C_b†C_b` is among the admissible filtered operators, the finite-trace part of Condition 5 for `W` is A01(i): under (SH), the closed contraction of `W` (`‖W‖ ≤ 1`) is finite iff `Tr W < ∞` iff `dim H_D < ∞`. Audit 09 keeps the filters and the ordinary trace apart; this is the ordinary-trace case.
- *Witness:* `test_e15b_uncut_norm_and_e17_closed_contraction_are_a01i` (`claim_id` C11). This composes with Audit 09's circularity finding.

---

## Part II — The implication lattice

**Nodes** (under (SH)):
- **F** := `dim H_D < ∞`.
- **A01(i)** := `Tr_{H_D} W < ∞`.
- **A01(ii)** := for a fixed bounded insertion `X` and the (D.24)–(D.25) cycle permutation `V`:
  - *(ii-conv):* the net `P ↦ Z_P[X]` over finite unions of complete `V`-cycles, directed by inclusion, converges;
  - *(ii-id):* the limit is the uncut amplitude `Z[X]`.
  - The uniform margin `M_γ`, `Z_P[X] ≤ −γZ_P` cofinally, is a modifier and not a node.
- **A02 (exact compression, cofinal)** := for a **fixed nonzero** regular projection `S ≤ H_D`, an order `n > 1` and a **strongly exhaustive** net `(P_V)`: `f_V = Tr(SW_VS)/Tr W_V ≥ f_0 > 0` and `h_V = Tr((SW_VS)^n)/(Tr SW_VS)^n ≥ h_0 > 0` on a cofinal subfamily. Here `W_V = P_VWP_V`; (D.47)–(D.49) are on p. 88.
  - This is a conditional criterion on exact operator compressions. The campaign ledger `A02` asks more: the floor on **all** `V`, and the identification of the two one-loop closures (D.47) and (D.49) with the same physical operator trace. To apply the node physically one must establish that the path-integral replica closures equal `Tr((SW_VS)^n)` and `Tr W_V^n` on the cuts used, and that the floors hold on a cofinal family. Finite rank does not identify the two closures.
- **A03** := there are `a > 0`, `b` and a self-adjoint `H_conf` on the gauge-reduced `H_ω`, **bounded below and with compact resolvent**, such that `T ≥ aH_conf − b` as closed quadratic forms (the form domain of `T` lies in that of `H_conf`, and the inequality holds there). Equivalently, for a comparator bounded below: every lower sublevel `1_{(−∞,λ]}(H_conf)` has finite rank.
  - *What the domain inclusion and the lower bound each do* (Team Astra, Round 2). The full-domain inclusion `D(q_T) ⊂ D(\|H_conf\|^{1/2})` alone prevents infinite-rank windows. By the closed graph theorem it is continuous in the form norms, and compact resolvent makes `D(\|H_conf\|^{1/2})` compactly embedded in `H_ω`. So for `T` bounded below the unit ball of each window `1_{(−∞,ℓ]}(T)`, which is bounded in the `q_T` form norm, is compact in `H_ω`: every window is finite and `T` has compact resolvent. The lower bound matters for the weaker **common-core comparison**: the inequality only on a core of `q_T` (for example the finitely supported vectors) lying inside `D(\|H_conf\|^{1/2})`. If `H_conf` is bounded below, its closed form is lower semicontinuous, so the inequality extends from the core to all of `D(q_T)` together with the inclusion, and the common-core comparison implies A03.
  - *Negative control (common-core comparison only).* Without the lower bound the common-core comparison certifies nothing. On `ℓ²` take `T = 0`, `H_conf e_j = −j e_j`, `W = 1`, `ℓ = 1`. Then `H_conf` has compact resolvent and `T − H_conf = diag(j) ≥ 0` on every finite section and on finitely supported vectors, yet every state is in the window. The same comparator gives `diag(0, 2, 2, …) − H_conf ≥ 0` there. Neither clock satisfies the full-domain inclusion, so neither satisfies A03: `x_j = 1/(j+1)` lies in `D(q_T) = ℓ²`, but `Σ_{j<n} j\|x_j\|² = H_n − H_n^{(2)}` (harmonic numbers) diverges, so `x ∉ D(\|H_conf\|^{1/2})`. Witness: `test_a03_requires_lower_semibounded_comparator_negative_control`.

**The repaired abstract theorem.** The arrows below hold under: (SH); a fixed nonzero `S`; cofinal exact compression on a strongly exhaustive net; a lower-semibounded comparator; an arbitrary fixed bounded insertion; and the **stipulated** canonical uncut amplitude `Z[X] := ⟨vec C_b, X vec C_b⟩` whenever `C_b` is Hilbert–Schmidt (Reading A). Without that stipulation (Reading B), (ii-id) is an independent input and the arrows into A01(ii) fail even at finite rank (two-state Model A).

### Theorem II.1 — the 13 valid arrows

1. **A01(i) ⇔ F.** This is P05 Prop. 5.1: `c dim ≤ Tr W ≤ dim`, with both ends attained (at `W = c1` and `W = 1`). Cor. 5.2's bounds are attained too.
2. **A02 ⇒ F.** `A = SW_VS` satisfies `0 ≤ A ≤ 1`, so `Tr A^n ≤ Tr A` and `Tr A ≤ h^{−1/(n−1)}`. Hence `Z_V ≤ h_0^{−1/(n−1)}/f_0` on the cofinal subfamily, with equality for projection blocks (Audit 12's R2 certificate, from Chandrasekaran's (D.47)). Now `Z_V = Σ_k ‖P_V W^{1/2} e_k‖²`, and since `P_V → 1` strongly, Fatou along the cofinal subnet gives `Tr W = Σ_k ‖W^{1/2}e_k‖² ≤ liminf Z_V`. Compression contracts Schatten norms even with coherence, so `R_V(n) ≥ f^n h` (Audit 07).
3. **F ⇒ A02 (S ≠ 0).** In finite dimension strong convergence is norm convergence, and `‖P − 1‖ ∈ {0, 1}`, so every strongly exhaustive net is eventually `1`. Once `S ≤ P_V`:
   - **exact transfer:** `f_V = Tr(SWS)/Tr(P_VW) ≥ Tr(SWS)/Tr W`, with equality at `P_V = 1`;
   - `h_V` is constant and `≥ rank(S)^{1−n}`.

   The floors can fail on early cuts, which is why the node is cofinal: with `W = 1` on `ℂ²` and `S = P_{e_0}`, the cut `P_{e_1}` gives `f = 0` (and `h` undefined), and the cut `1` gives `f = 1/2`, `h = 1`.

   *Corollary:* if two strongly exhaustive nets give different `liminf f_V`, then `dim H_D = ∞`.
4. **A03 ⇒ F.** Min–max for closed forms gives `λ_k(T) ≥ aλ_k(H_conf) − b`. Since `H_conf` is bounded below with compact resolvent, `λ_k(H_conf) → ∞`, so `rank 1_{(−∞,ℓ]}(T) ≤ rank 1_{(−∞,(ℓ+b)/a]}(H_conf) < ∞`. Equality holds when `T = aH_conf − b` (Audit 12 R1).
5. **A01(i) ⇒ A01(ii).** By Theorem I.2(ii) (ii-conv), and by the stipulation (ii-id). **F ⇒ A01(ii)**: the cycle net has the largest element `1`.

By composition: A01(i) ⇔ A02 ⇔ F; A03 ⇒ {F, A01(i), A02, A01(ii)}; and {F, A01(i), A02} ⇒ A01(ii).

### Theorem II.2 — the 7 non-arrows, each separated

- **`{F, A01(i), A02, A01(ii)} ⇏ A03` (model FIN_NO_A03).** Take `T = diag(0, 2, 2, …)` and `ℓ = 1`.
  - The window `H_D = span(e_0)` has rank 1, and `W = 1/2` on it. So F, A01(i), A01(ii) and A02 (`f = h = 1`) all hold.
  - But `λ_k(T) = 2` for all `k ≥ 1`, while any admissible comparator has `λ_k(H_conf) → ∞`. Min–max then forbids `T ≥ aH_conf − b`. On a grid of comparator spectra the witness checks the first violation and the start of the persistent violated tail separately (they differ: `a = 1`, `b = 0`, `h_k = √(k+1)` gives first violation 0 and tail from 4).
- **`A01(ii) ⇏ {F, A01(i), A02}` (model INF_CONV).** This is a statement about an arbitrary fixed bounded insertion. Take `W = diag(1, 1/4, 1, …)` (floor 1/4) and cycles `(2j, 2j+1)`. Let `X = A⊗B̄` with `A = \|u⟩⟨u\|`, `B = 2\|u⟩⟨u\| − 1` and `u_i² = 2^{−i−1}`. This generic `X` does not realize the paper's `X = Δ_ηÔ − (δ_η/2)1` on tuned cycles.
  - Then `Z_P[X] = 2s_P² − m_P → 23/36`, with an exact bound on every superset of the first `k` labels. The uncut value `⟨Cu, BCu⟩ = 23/36` is realised by the normalisable `u ⊗ \overline{Cu}`, so (ii-id) holds.
  - The sums are genuinely signed on complete cycles: `Z_{\{2,3\}} = −47/512` (`s = 5/32`, `m = 9/64`), and unions of complete cycles that omit cycle 0 stay negative. (The singleton `\{1\}`, not a cycle, gives `−1/32`.)
  - `Tr W = ∞`, `f_N = 4/(5N) → 0` for `S = span(e_0)`, and `T = 0` on the infinite window.
  - This sharpens Audit 12's R3 model 1 (which has `C = 1`) to a strict floor `c = 1/4`, an exact rational limit and an exact superset bound.

*Witness:* `test_twenty_pair_lattice_table_consistency` checks **model-table consistency** over the 20 ordered pairs: the 13 arrows hold in every declared model, and each of the 7 non-arrows has a declared separating model. The truth values are the analytic certificates stated above. Their computable ingredients are verified in the other witnesses (min–max counts and comparator violations, superset bounds, Prop. 5.1, capture values); the table itself is not a proof.

```
A03 (comparator bounded below)  ==>  [ F <=> A01(i) <=> A02 (exact compression, cofinal; S != 0) ]  ==>  A01(ii) (ii-conv + ii-id)
                               <=/=  (FIN_NO_A03)                                                  <=/=  (INF_CONV)
```

A03 (compact resolvent of `T`) is strictly stronger than the middle class, and A01(ii) without a margin is strictly weaker.

### The sharp boundaries asked for in J02

- **A03 is a statement about every threshold.** For self-adjoint `T` bounded below:
  - A03 ⇔ `T` has compact resolvent ⇔ `dim 1_{(−∞,ℓ']}(T) < ∞` for **every** `ℓ'` (take `H_conf = T` for ⇐; use min–max for ⇒);
  - whereas F at the paper's single `ℓ(D)` holds iff the spectral projection `1_{(−∞,ℓ]}(T)` has finite rank, that is, iff the spectral measure of `(−∞, ℓ]` is supported on finitely many eigenvalues of finite multiplicity. Equivalently, `σ(T) ∩ (−∞, ℓ)` is a finite set of eigenvalues of finite multiplicity and `ker(T − ℓ)` is finite-dimensional; a spectral point at `ℓ` that is not an eigenvalue carries no mass. This holds if `ℓ < inf σ_ess(T)` and fails if `ℓ > inf σ_ess(T)`. At `ℓ = inf σ_ess(T)` both occur: `T = diag(0, 1 + 1/j)` has rank 1 at `ℓ = 1`, although `1 ∈ σ(T)` is not an eigenvalue, and `T = diag(0, 1 − 1/(j+1))` has infinite rank.
  - F without A03: FIN_NO_A03, Audit 07's saturating potential, and free clocks with bounded costs of which only finitely many are `≤ ℓ` (Part III.4). The gauge-quotient window of Part III.6 is **not** such an example: on the reduced space `ℂ³`, A03 holds with `H_conf = T`.
- **A02 sub-cases** (`W = diag(1, 1/4, …)`, `dim = ∞`; all exact, witness `test_a02_transfer_two_nets_and_floor_sharpness`):

  | Case | Values | Conclusion |
  |---|---|---|
  | `h` only (`S = span e_0`) | `f = 4/(5N) → 0`, `h = 1` | no floor on `f` |
  | `f` only (`S` = even labels) | `f = 4/5`, `h = 1/N → 0` | no floor on `h` |
  | Second strongly exhaustive net for the same `S` (even labels `< 2N`, odd labels `< 2N²`) | `f = 4/(4 + N) → 0` | `f` depends on the net |
  | Non-exhaustive constant net `span(e_0, e_1)` | `f = 4/5`, `h = 1`, `R(2) = 17/25` | finite-looking certificate at `dim = ∞` |

  Because `f, h ≤ 1`, `liminf f_V^n h_V > 0` is **equivalent** to both floors (on the `h`-only and `f`-only nets `f²h = 16/(25N²)` and `16/(25N)`). On one strongly exhaustive net it forces F, and with `h_V → 0` it does not.
- **A01(ii) sub-cases** (witness `test_a01ii_convergent_signed_sum_margin_reductio_and_identity_subtraction`):
  - With `M_γ`, a lower bound `Z_P[X] ≥ −b` forces `Tr W ≤ b/γ` and `dim ≤ b/(γc)`; a convergent net gives `−Z/γ` and `−Z/(γc)`. Neither `Z[X] > 0` nor (ii-id) is needed for this. The bound is sharp on `X = −γ1` in finite dimension.
  - Without a margin, convergent **nonpositive** sums (`X' = −A⊗Ā`, limit `−25/36`) coexist with `dim = ∞`.
  - **Identity-subtraction lemma** (extends Audit 12 R3's shifted-subtraction example): if `Z_P[Y]` converges (for example under Audit 12's nuclear gluing law), then `Z_P[Y − t1] = Z_P[Y] − tZ_P` diverges for every `t ≠ 0` at `dim = ∞` under the floor. So the paper's `X = Δ_ηÔ − (δ_η/2)1` can satisfy (ii-conv) at infinite dimension only if `⟨Δ_ηÔ⟩_P − δ_η/2 = (Z + o(1))/Z_P`, which also covers `Z = 0`. When `Z > 0` this requires `⟨Δ_ηÔ⟩_P > δ_η/2` on large cuts, which (5.42b)'s left side excludes.
  - **Reductio form:** `{M_γ cofinally, (ii-conv), (ii-id), Z[X] > 0}` is inconsistent in every dimension. Without (ii-id) the set is consistent (two-state Model A). The paper's argument is valid in the form `[¬F ⇒ M_γ] ∧ (ii-conv) ∧ (ii-id) ∧ Z[X] > 0 ⇒ F`, and its open inputs are (ii-conv) and (ii-id), that is, A01(ii).

### Is the menu "A01 ∨ A02 ∨ A03" exhaustive? (precise answer)

As **propositions** under (SH) with `S ≠ 0`, A01(i) ⇔ F and A02 ⇔ F, so the disjunction is equivalent to F **trivially**. A01(i) and A02 are restatements of the conclusion and are not independent routes; they are routes only as calculational strategies (trace estimates; (D.47)–(D.49)), and A02 needs the physical identifications listed under its node.

Of the menu items that are **not** equivalent to F:
- A03 is strictly stronger (F ⇏ A03);
- A01(ii) without a margin is strictly weaker (A01(ii) ⇏ F).

In FIN_NO_A03, in Audit 07's saturating potential and in bounded free clocks, F holds while the only item of the menu that is a property of the clock alone (A03) fails. F holds there because of a gap below `σ_ess`, or because only finitely many costs lie at or below `ℓ`. That is the exact sense in which J02's menu is "not an exhaustive characterization".

**C08 composition (cited, no witness).** v2 (5.49)–(5.50) (p. 51) has the same structure. Complete-row sums vanish for any boundary weights, and the step needs the net over **all** finite pair sets to converge. For an area profile with nondegenerate in-band and out-of-band weight (probability strictly between 0 and 1 in the band), Audit 13 (Lean) proved that this is equivalent to the uniform budget `Z_β < ∞`. With a degenerate profile (`p = 1`, `w_i = 1`) every centred contribution vanishes while `Z_β = ∞`. It is the same bridge as Theorem I.2.

---

## Part III — J02 × J03: Mogni P05 Thm. 6.1 versus A03 and A01(i)

**Conventions** (ħ = 1). `W(f) = exp(a†(f) − a(f))`, so `W(f)†a_kW(f) = a_k + f_k` and `W(f)W(g) = e^{−iΩ(f,g)}W(g)W(f)` with `Ω(f,g) = 2 Im⟨f, g⟩`.

### III.1 — Mogni's packets, explicitly, and the (D.40) radial term

**Setup.** Take P05 (27) in `t = −log(1−v)` with **`a = b = 1`**: `q(h) = ∫v\|∂_t h\|²dt` and `Ω(h,g) = ∫v²(∂_t h g − ∂_t g h)dt`. Use the zero-extended polynomial bump `F = τ³(1−τ)³` with `G = F'`, on three disjoint packets, with `c ∥ m^F × m^G`. Mogni takes `F` smooth with compact support; `F` here is `C²` and `G` is `C¹`. Every quantity used depends on `F` only through integrals of `F, F', F''` and is continuous in the `H²` norm, and `F` lies in `H²_0(0,1)`, the closure of `C_c^∞(0,1)` in that norm. So the computation is a specialisation, and a mollified smooth bump approximates it.

**Results** at `L = 2, 4, 8, 16`, from exact integrals by a recurrence, evaluated at 60 digits and checked against mpmath quadrature:
- both endpoint moments vanish **exactly**;
- `L(q(h_L) + q(g_L)) − 9/154 ∈ [−(9/154)e^{−2L}, 0]`;
- `\|Ω(h_L, g_L) − 1/385\| ≤ 2e^{−2L}∫(F'² + \|F''F\|)`.

This is P05 (28), with limits `∫(F'² + F''²) = 9/154` and `2∫F'² = 1/385` (in general `9a/154` and `b/385`).

**The (D.40) radial term on the same packets.** Mogni (p. 20) shows that `∫v\|h_L'\|²dv`, and with it the radial term of (D.40) (weight `v²/8`, positive at `v = 1`), is bounded below by a constant times `e^{2L}/L` on these packets. Here the explicit bound `(1/8)∫v²\|∂_v h\|²dv = (1/8)∫v²e^t\|∂_t h\|²dt ≥ (1−e^{−2L})² e^{2L}∫F'²/(8L)` is checked, with quadratures. So `q/Q_rad` falls by more than a factor of 100 at each step.

**Consequence.** Along this family no bound `q ≥ aQ_rad − b` with `a > 0` holds. Chandrasekaran's mode count (D.45a), `#{i: ν_i ≤ ν} ≤ C_ε(sν)³`, is a compact-resolvent statement for the (D.40) form `Q`, and it cannot be transferred to the quadratic delay by such a form comparison. The calculation isolates the radial weight of one fixed harmonic. It is a lower bound along one family, not a uniform coercive estimate over all modes, and (D.45a) also uses angular control, which a fixed-harmonic calculation does not test.

**Scope.** This is a statement about the quadratic (renormalised) delay `q` only. For the exact nonlinear reading, Mogni's (30)–(31) show that the same packets are penalised: the reading diverges at fixed amplitude, and rescaling the amplitudes to keep it bounded sends `Ω` to 0. So this obstruction is specific to the quadratic approximation, as Mogni states. Whether a comparison `T ≥ aQ − b` holds for the exact or renormalised nonlinear clock is not decided here.

*Witness:* `test_mogni_packets_vanishing_delay_fixed_pairing_and_d40_blowup`.

### III.2 — Thm. 6.1 on a normal-ordered clock

**Displacement identity.** For `U_0 = Σε_k a_k†a_k`,

  `W(f)†U_0W(f) = U_0 + Σε_k(f_k a_k† + f̄_k a_k) + q(f)`, with `q(f) = Σε_k\|f_k\|²`,

so the second difference is `2q(f)‖ψ‖²`. This is Mogni's (29): state-independent subtractions cancel. A canonical pair `(re_k, ire_k)` has `Ω = 2r²` and `q(h) + q(g) = ε_kΩ`.

**Proof steps of Thm. 6.1, reproduced:**
- *Gap compression* (p. 19): `‖(1−P_0)W(±f)P_0‖² ≤ 2q(f)/Δ`. In a gapped free clock the value is exactly `1 − e^{−‖f‖²}`.
- *Determinant obstruction* (p. 20): `AB = e^{iθ}BA` on `ℂ^d` forces `e^{iθd} = 1`. Clock and shift matrices realise `θ = 2π/d`, and their products `A^kB^m` are trace-orthogonal; `θ/2π = √2 − 1` fails for all `d ≤ 400`.

*Witnesses:* `test_displacement_identity_weyl_relation_and_gap_compression` and `test_weyl_determinant_obstruction`.

**Lemma III.3 (weakly null orbit; generalises S16's commuting orthonormal orbit).** Let `U ≥ E_0` be self-adjoint, and let `ψ_k` be unit vectors with `ψ_k ⇀ 0` and `u[ψ_k] ≤ λ`. Then `dim 1_{(−∞,ℓ]}(U) = ∞` for every `ℓ > λ`.

*Proof.* If `P = 1_{U≤ℓ}` had finite rank, then `‖Pψ_k‖ → 0` and `u[ψ_k] ≥ E_0‖Pψ_k‖² + ℓ‖(1−P)ψ_k‖² → ℓ > λ`, a contradiction. ∎

Clock-preserving or bounded-shift unitaries `V_k` (`u[V_kφ] ≤ u[φ] + β`) with `V_kψ ⇀ 0` therefore give infinite rank above `u[ψ] + β`. In the free clock the one-quantum states `a_k†\|0⟩` are directly a weakly null (orthonormal) family with `u = ε_k`, which suffices when `ε_k → 0`. If a bounded-shift unitary is wanted, take `V_k` to swap occupation numbers 0 and 1 in mode `k`; the creation operator itself is unbounded.

### III.4 — Theorem (capacity criterion for free clocks)

**Setting.** `U_0 = Σε_k n_k` with all `ε_k > 0`.
- `rank 1_{U_0≤ℓ} < ∞` iff only finitely many `ε_k ≤ ℓ`. This is the exact criterion, also at equality.
- Define the cofinite symplectic capacity `κ_∞` as the supremum, over finite mode sets `F`, of the infimum of `(q(h)+q(g))/\|Ω(h,g)\|` over pairs supported off `F`. By AM–GM, with equality on canonical pairs, `κ_∞ = liminf ε_k`. Then:
  - the window is finite for `ℓ < κ_∞`;
  - it is infinite for `ℓ > κ_∞`;
  - at `ℓ = κ_∞` both outcomes occur (`ε_k = 1 + 1/k`: only the vacuum at `ℓ = 1`; `ε_k = 1 − 1/(k+1)`: infinite).

**Mogni's corner weight** `v(1−v) → 0` gives `κ_∞ = 0`, hence infinite rank at every `ℓ > 0`. This is Thm. 6.1's conclusion (a threshold strictly above the infimum 0), here with the converse.

**Composition with J02.**
- When infinitely many `ε_k ≤ ℓ` (in particular when `κ_∞ < ℓ`): A01(i) fails under any floor `c > 0` (P05 Prop. 5.1), A02 fails on every strongly exhaustive net, and A03 fails.
- When only finitely many `ε_k ≤ ℓ` (in particular when `κ_∞ > ℓ`): F, A01(i) and A02 (`S ≠ 0`) hold; A03 holds iff `ε_k → ∞`. At `ℓ = κ_∞` with `ε_k = 1 + 1/k` the window is the vacuum alone, and `S = W = 1` on it gives a finite trace and capture. So bounded costs with only finitely many `ε_k ≤ ℓ` give a further F-without-A03 model.

### III.5 — Theorem (C06/C07 trade-off for free clocks with infinitely many modes)

**Unsubtracted clock** `U_1 = Σε_k(n_k + 1/2)`, with bottom `E_0 = Σε_k/2`:
- if `Σε_k = ∞`, every nonzero vector has infinite form, so `H_D(ℓ) = {0}` at every finite `ℓ` (the C06 collapse; the free-clock analogue of Mogni Thm. 3.1 and Audit 22);
- if `Σε_k < ∞`, then `ε_k → 0`, so `rank 1_{U_1≤ℓ} = ∞` for every `ℓ > E_0`, and the window is the vacuum alone at `ℓ = E_0`.

Hence "nonempty with slack" (C06 at `ℓ > E_0`) and "finite rank" (C07) are **incompatible** for `U_1`.

**Normal ordering** (Mogni Sec. 6) restores C06 for free: the vacuum is accepted at every `ℓ ≥ 0`. C07 at a threshold `ℓ > 0` then holds iff only finitely many `ε_k ≤ ℓ` (so it holds if `κ_∞ > ℓ` and fails if `κ_∞ < ℓ`). That forces `Σε_k = ∞`, the regime in which `U_1` collapses.

*Witness:* `test_capacity_phase_diagram_and_c06_c07_tradeoff` (`claim_id` C06). Corner costs give `E_0 = 1/3`, only the vacuum at `ℓ = E_0`, and growing windows at `E_0 + 1/100`.

### III.6 — Escape criteria (sharp positive contrast)

The setting is Audit 12's spectator tower, here `ℓ²(ℤ) ⊗ ℂ³` with `t = (0, 1/2, 2)` and `ℓ = 1`. The shift is applied to vectors, not read off from basis rows.

| Mechanism | Window rank | A03 |
|---|---|---|
| Translation-invariant `1 ⊗ t` (the shift commutes with `T`; the orbit `S^kψ` is orthonormal) | `2(2M + 1)` on `\|x\| ≤ M` → ∞ | fails on the kinematic space |
| Confining symmetry breaking `+ μX²` (the shift now moves the clock by `μ(2x+1)`, unbounded in both directions) | `Σ_{t_j≤ℓ}(2⌊√((ℓ−t_j)/μ)⌋ + 1)`: 8 at `μ = 1/4`, 342 at `μ = 10⁻⁴` | holds (`H_conf = T_μ`) |
| Gauge quotient by `ℤ`, by group averaging on finitely supported data, `⟨η(u), η(v)⟩ = Σ_n⟨u, S^n v⟩ = Σ_j \overline{Σ_x u(x,j)} Σ_y v(y,j)`, sesquilinear (antilinear in `u`; checked on complex data) (the `ℤ`-invariant subspace of `ℓ²(ℤ)` is `{0}`) | 2 (the reduced space is `ℂ³` with clock `t`) | holds on the reduced space (`H_conf = t`) |
| Finite orbit `ℤ_N` | `2N` | holds |

Windows are closed: an internal level exactly at `ℓ` is accepted on the ring and on the quotient.

*Witness:* `test_symmetry_breaking_gauge_quotient_and_finite_orbit_escapes`.

**The exact J02 × J03 trade-off for free clocks.** Without subtraction, nonempty windows with slack need `Σε < ∞`, and then every window above `E_0` has infinite rank. With normal ordering C06 is automatic, and C07 needs only finitely many costs at or below `ℓ`, a cost floor on symplectically non-trivial displacements. Mogni's corner packets violate this, and the (D.40) form avoids it on those packets only through its `v²/8` weight at `v = 1`. In the paper, the area ceiling (5.26) uses positivity of the focusing inside the exponential of (5.5), the ordering of the area factor and angular Cauchy–Schwarz on `S`. The free-clock models carry no area, and positivity of an abstract number operator gives no geometric area bound, so nothing here bears on (5.26).

---

## Scope and limits

1. **Models.** Every model is an operator model. Models A and B use reflections chosen together with an independently prepared uncut vector, and INF_CONV uses a generic `X = A ⊗ B̄`; the separations are statements about arbitrary fixed bounded insertions, not about the physical shear insertion. The free clocks and the tower are quadratic models; nothing is derived from Chandrasekaran's quantum clock (v2 (5.4)–(5.5)). The result is that the cited inputs **do not decide** `dim H_D`. That `dim H_D = ∞` in gravity is not claimed.
2. **F.3 estimates.** The heuristic estimates (D.36), (F.17e) and footnotes 34–35 are not verified, nor are the (F.17c) corrections or the `G`-weighted form of (F.17d). The vanishing of the (F.16) overlap loss is granted the hypothesis `\|1⟩ ∈ M`, which is disputed in J03.
3. **Mogni's work.** Mogni's exact nonlinear readings (30)–(31) are not reproduced. Neither are his quantum hypotheses for Thm. 6.1 on the actual clock (lower boundedness; form-domain-compatible Weyl displacements; (29) on the form domain). The packet computation uses `a = b = 1`, one fixed harmonic and a `C²` polynomial bump.
4. **Lattice dependence on hypotheses.** The lattice is under (SH) with a fixed nonzero `S`, the cofinal compression reading of A02, a lower-semibounded comparator in A03, and the stipulated canonical uncut amplitude for (ii-id). Without the floor, A01(i) no longer implies F (a trace-class `W` on an infinite-dimensional `H_D`); with `S = 0` the arrow F ⇒ A02 fails trivially; without the stipulation the arrows into A01(ii) fail. The lower bound in A03 is what lets a common-core comparison imply A03: without it, `T = 0 ≥ diag(−j)` on finitely supported vectors certifies nothing, while the full-domain inclusion alone already forces finite windows.

## Fault injection

Five slates of single-edit mutants were replayed on the Round 3 sources, each in a throwaway copy, and classified as assertion kills, exception kills, collection errors, timeouts or survivors. Two pairs of rows from different slates give byte-identical programs (M05/F10 and M30/R27), so the 188 trials are 186 distinct programs, all killed. Details, the full catalogue and the replay recipe are in [MUTATION_AUDIT.md](MUTATION_AUDIT.md).

| Slate | Mutants | Assertion kills | Exception kills | Collection errors | Timeouts | Survivors |
|---|---|---|---|---|---|---|
| Team Astra, Round 1 referee slate (18 survivors and one timeout on the Round 1 sources) | 41 | 41 | 0 | 0 | 0 | 0 |
| Team Opus, Round 1 | 108 | 108 | 0 | 0 | 0 | 0 |
| Team Opus, Round 2 additions (new helpers) | 24 | 23 | 1 | 0 | 0 | 0 |
| Team Astra, Round 2 fresh slate X1–X8 (five survivors on the Round 2 sources, reproduced) | 8 | 8 | 0 | 0 | 0 | 0 |
| Team Opus, Round 3 additions (lines rewritten for R1, R3, R4) | 7 | 7 | 0 | 0 | 0 | 0 |

## Reproduction

From the repository root:

`PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B -m pytest -q -p no:cacheprovider --noconftest -W error audits/24-j02-c07-routes-equivalence-and-v2-gluing`

or the full gate: `PYTHONDONTWRITEBYTECODE=1 ./scripts/run_all_audits.sh --python-only`.
