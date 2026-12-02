# Audit 24 — Junction J02: implication lattice of the C07 routes A01(i), A01(ii), A02, A03; an audit of v2 Sec. 7.3 and App. F.3; and Mogni P05 Thm. 6.1 versus finite rank (C06 / C07 / C11 · T03)

**Target:** junction `J02` (`campaigns/001-chandrasekaran-2611.34924/junctions/J02.json`), claims `C07` (with `C06` and `C11` where stated), task `T03`, question `Q01`, assumptions `A01`–`A04`.

**Primary sources read before any code was written.** No code was imported from another suite.
- **arXiv:2611.34924v2** (text extracted from the PDF): Sec. 5.3, pp. 45–50, Eqs. (5.26a)–(5.46); Sec. 7.3, p. 62; p. 40, Eqs. (4.41)–(4.42); App. C, pp. 76–77, Eqs. (C.13)–(C.16); App. D.2–D.3, pp. 84–88, Eqs. (D.16)–(D.52); App. E, pp. 89–93, Eqs. (E.15a)–(E.17); App. F.3, pp. 96–98, Eqs. (F.13)–(F.17f); p. 51, Eqs. (5.47)–(5.51).
- **arXiv:2611.34924v1**, for numbering only.
- **Mogni P05, arXiv:2611.40520v1**: Sec. 5 (Prop. 5.1, Cor. 5.2), Sec. 6 (Thm. 6.1) and App. C (Eqs. (27)–(31) and the proof of Thm. 6.1).
- **In-repo:** `J02.json`, `A01.json`–`A04.json`, `Q01.json`, and the `PROOF.md` of Audits 07, 12 and 22.

**Equation numbering.** Chandrasekaran numbers are **v2** unless marked v1. Sec. 7.3 and App. F are new in v2; v1 has neither. The map was checked against the text of both PDFs:

| v1 | v2 | content |
|---|---|---|
| (4.29)–(4.30) | (4.41)–(4.42) | composition law; open-cut Cauchy–Schwarz |
| (5.30c) | (5.35c) | floor `e^{-s_*} m_{b,D} 1 ≤ C_b†C_b ≤ 1` |
| (5.31), (5.32), (5.33) | (5.36), (5.37), (5.38) | cut expectation; boost bound; `O = sin(j_L σ_L) sin(j_R σ_R)` |
| (5.38) | (5.43) | `Z_P[X] ≤ 0 < Z[X]` |
| (5.39c) | (5.44c) | `d_D = dim H_D < ∞` |

App. D keeps its numbers: (D.20)–(D.25) on pp. 84–85, (D.36) on p. 86, (D.39)–(D.45) on p. 87 and (D.47)–(D.49) on p. 88. (E.15b) and (E.17) are on p. 92. Mogni's "[1]" equations use v1 numbering.

**Layer 1:** 19 flat pytest witnesses in four files: 14 symbolic (SymPy or exact `Fraction` arithmetic at the core) and 5 numerical. They use fixed seeds and run in about 7 s on the pinned environment (numpy 2.5.2, sympy 1.13.2, mpmath 1.3.0).

> **Read this first: what is whose.**
> - **Chandrasekaran (v2)** derived everything in the Part I.A table. We re-derive and credit each step.
> - **Mogni (P05)** proved:
>   - Prop. 5.1: `c dim H_D ≤ Tr(C_b†C_b) ≤ dim H_D`;
>   - Cor. 5.2: normalised cut probabilities vanish on finite-rank tests at infinite dimension, and `w_χ/p_χ ≤ d ≤ w_χ/(c p_χ)`;
>   - Thm. 6.1 and its proof (gap compression and determinants), with the packets (27)–(28) and the displacement identity (29).
> - **Audit 12** (Team Astra) gave:
>   - R1, the min–max comparator count;
>   - R2, the capture certificate `Z ≤ h^{-1/(n-1)}/f`;
>   - R3, the margin reductio, the nuclear gluing law, and a convergent signed insertion at infinite identity trace.
> - **Audit 07** gave the replica criterion (D.47), the transfer `R ≥ f^n Tr σ^n`, hidden-weight controls and a saturating-potential window with a scattering band.
> - **Audit 13** (Lean) proved the C08 exhaustion dichotomy.
> - **S16** formalised "a commuting orthonormal orbit forces infinite rank".
> - **Standard:** min–max (Courant–Fischer), Fatou for positive sums, the bathtub (Neyman–Pearson) principle, BCH for Weyl operators, clock and shift matrices.
> - **New here:**
>   - the sharp (F.15) envelope and (F.16) Markov constant;
>   - Models A and B and the bridge theorem I.2 with its two readings;
>   - the 20-pair lattice table with separating models, including two strongly exhaustive nets with different capture;
>   - the identity-subtraction divergence lemma;
>   - the exact reproduction of Mogni's (28) with the (D.40) blow-up on the same packets;
>   - the capacity theorem and the C06/C07 trade-off for free clocks, with exact escape counts.
> - **Scope:** every model is an operator model. None is derived from the gravitational theory, and no gravitational dimension is decided here.

---

## Standing hypotheses and notation

`H = H_D = P_D H_ω` with `P_D` a clock projection, and `W = C_b†C_b` with **(SH)** `c 1 ≤ W ≤ 1`, `c > 0` (v2 (5.35c)).

Finite cuts are basis-adapted finite-rank projections `P`, written `Z_P = Tr(PW)`. In the doubled space `H ⊗ H̄`, the cut vector of (5.36)/(D.22) is

  `Φ_P = Σ_{i∈P} C_b e_i ⊗ ē_i`,  `‖Φ_P‖² = Z_P`,  `Ψ_P = Φ_P/‖Φ_P‖`,  `Z_P[X] = ⟨Φ_P, XΦ_P⟩`.

The boost acts on the conjugate copy by `e^{iηŝ*/(2π)}` (D.23). The insertion is `X = Δ_η Ô − (δ_η/2)1` (5.42a) with `‖Ô‖ ≤ 1`.

The uncut amplitude is `Z[X] = N_unc ⟨X⟩_{C_b}` ("gluing `C_b` to its time reflection multiplies `⟨X⟩_{C_b}` by its squared norm", p. 50).

---

## Part I — v2 Sec. 7.3 (p. 62) and App. F.3 (pp. 96–98)

Sec. 7.3 states: "At fixed sources we can therefore choose B and b so that Z[X] > 0 … On the cut, (5.43) already gives Z_P[X] ≤ 0 for every finite union of cycles. Gluing compares these unnormalized amplitudes."

App. F.3 ends: "sufficiently weak, fixed sources on this one uncut preparation suffice for the right hand inequality in (5.42b)". So F.3 is the support for `δ_η/2 < ⟨Δ_η Ô⟩_{C_b}`, that is, `Z[X] > 0`.

### I.A — What App. F.3 proves validly (credit table)

| Step | Status | Witness |
|---|---|---|
| (F.14b) `W_1 = (4\|α\|² − 1)W_{Ω_{A'}}` | **Exact.** SymPy Wigner transform of `a†ψ_0`; the Gaussian is (C.16a). | `test_f14_wigner_constant_five_and_f15_sharp_envelope` |
| (F.14b) `∫W_Ω(4\|α\|²−1)² = 5`, "independent of the coefficients v_j" | **Exact.** For (F.14a) with two modes and symbolic `Δq_j, ħ, v_j`, the moment is `8\|v\|⁴ − 4\|v\|² + 1`, which is 5 at `\|v\| = 1`. Both quadratures of α have variance 1/4 and are uncorrelated. | same |
| (F.15) `\|∫W_1 f_0\| ≤ (5∫W_Ω f_0)^{1/2}` for `0 ≤ f_0 ≤ 1` | **Valid** (it uses `W_Ω ≥ 0` and `f_0² ≤ f_0`). **Sharpened:** with `m = ∫W_Ω f_0`, the exact supremum is `m(1 + 2 log(1/m))`. It is attained by the indicator of `{2\|α\|² ≥ log(1/m)}` (under `W_Ω`, `2\|α\|²` is Exp(1)). It is at most `4e^{−3/4}/√5 < 0.846` times the printed bound and is `o(√m)`; the infimum is `m + 2(1−m) log(1−m)`. | same |
| (C.15) → (F.16) | **Valid, and the constant improves.** `‖ψ−Ψ_L‖² + Q[Ψ_L]/L = 1 − ⟨ψ\|Ψ_L⟩` and `Q[Ψ_L] ≤ L/4` (equality at `u = L`) hold exactly. Markov gives `‖(1−P_D)Ψ_L‖² ≤ L/(4ℓ)`, so (F.16) holds with the printed `(L/(2ℓ))^{1/2}` and with `(L/(4ℓ))^{1/2}`. The constant 1/4 is sharp: a point mass at `L(1+1/n)` with `ℓ = L` gives `(n/(2n+1))² → 1/4`. **Hypothesis:** (F.16) needs `\|1⟩` to lie in the closed form domain `M` of the clock. That is the `C06`/`J03` issue (Mogni Thm. 3.1, Audit 22); it is granted here. | `test_c15_identity_and_f16_markov_constant_quarter_is_sharp` |
| (F.17a) | **Exact identity.** For a unitary `B` with `[B, P_D] = 0`, `⟨ψ\|B\|ψ⟩ − ⟨ψ\|P_D B P_D\|ψ⟩ = ⟨(1−P_D)ψ\|B\|(1−P_D)ψ⟩`. Equality holds in the bound when `B = 1` off the window. | `test_f17a_f17d_excluded_component_bounds_exact_and_attained` |
| (F.17d) | **Valid and attained.** Cauchy–Schwarz gives `≤ 2p‖ψ_L‖‖ψ_R‖`. | same |
| (5.34), (D.21), (F.17c) | **Exact.** The boost ratio is `4e^η/(1+e^η)² = sech²(η/2)`, which is 3/4 at `η = log 3`. (D.21)'s vacuum side is `c_⊥ tanh²(η/2)/4`. The one-loop change is `e^η G_0(−d, e^η d) − G_0(−d, d) = c_⊥/(16d²)` at `η = log 3`, as in (F.17c). | `test_one_loop_boost_ratio_d21_and_f17c_value` |
| (D.20), (F.17f) | **Exact.** `E sin(j_L X) sin(j_R Y) = e^{−(j_L²G_LL + j_R²G_RR)/2} sinh(j_L j_R G_LR)` follows from the characteristic function and agrees with 80-point Gauss–Hermite to 1e-13. It is odd in `j_L`. `⟨Ô⟩/j² → G_LR` by dominated convergence (`\|sin a sin b\| ≤ \|ab\|`, finite second moments), as (F.17f) states. | `test_d20_sin_sin_closed_form_f17f_limit_and_d49_cauchy_schwarz` |
| (D.49) | **Exact.** Cauchy–Schwarz gives `Z_2cyc/Z_1² ≥ 1/∫e^s d(s)`, with equality iff `k_a(s) ∝ e^s`. | same |
| (D.36), (F.17e), footnotes 34–35 | **Order-of-magnitude estimates** (`≲`, "up to logarithms"). They are credited as heuristics, not verified. | — |

**Conclusion of I.A.** Modulo the stated hypotheses (one-loop saddle, `\|1⟩ ∈ M`, renormalised moments of order one), App. F.3 supports `⟨Δ_ηÔ⟩_{C_b} > δ_η/2`. It establishes neither:
- (i) finiteness of the squared norm `N_unc` that turns this into a finite `Z[X] > 0`; nor
- (ii) any relation between `Z[X]` and the cut amplitudes `Z_P[X]`.

### I.B — Theorem I.1: (a) + (b) + (c) are consistent with `dim H_D = ∞`

There are Hilbert-space models with `dim H_D = ∞` that satisfy all of:
- (a) `Z[X] > 0` (App. F.3);
- (b) `Z_P[X] ≤ −γ Z_P` with `γ > 0` on every finite union of cycles (5.43), with a uniform margin;
- (c) the floor (5.35c) and open-cut Cauchy–Schwarz (4.41)–(4.42).

In them `Z_P[X] → −∞`, so `lim_P Z_P[X] = Z[X]` fails.

- **Model A (exact).** Areas are `s_0 = 0`, `s_1 = π/2`, and `π/4` otherwise; `w_i ∈ {1, 1/4}`; `η = 2π`. Take `Ψ_unc = (e_0⊗ē_1 + e_1⊗ē_0)/√2` and `Ô = 1 − 2\|Ψ_unc⟩⟨Ψ_unc\|`.
  - Then `δ_η = 2(1 − cos²(π/4)) = 1` and, with `N_unc = 1`, `Z[X] = 1/2`.
  - `Ψ_unc` is orthogonal to the diagonal sector `span{e_i ⊗ ē_i}`, which contains both `Ψ_P` and its boost.
  - Hence `⟨Δ_ηÔ⟩_P = 0` and `Z_P[X] = −Z_P/2` exactly on **every** finite cut; `Z_P = 5n/4` on `n` cycles of length 2.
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

**Setting.** `C` is bounded with `W = C†C`, and `P` runs over a directed family of basis-adapted finite cuts with `P → 1` strongly (for example the (D.24)–(D.25) cycle unions).

**(i) The open-cut limit always exists.** `⟨χ⊗ω̄, Φ_P⟩ = ⟨χ, CPω⟩ → ⟨χ, Cω⟩` and `\|⟨χ, CPω⟩\| ≤ ‖C‖‖χ‖‖ω‖`. This is (4.41)–(4.42).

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

**(iv) Margin version.** Suppose `Z_P[X] ≤ −γ Z_P` on a cofinal subfamily and `inf Z_P[X] ≥ −b` there. Then `Tr W ≤ b/γ` and `dim H ≤ b/(γc)`. This is Audit 12's R3 and S05; it is restated here, not new.

*Witnesses:* `test_open_cut_limit_exists_but_no_normalisable_uncut_vector` (symbolic: the pairing is eventually constant on two different exhaustions while `Φ_P` is not Cauchy; trace-class contrast with an exact tail) and `test_a01ii_convergent_signed_sum_margin_reductio_and_identity_subtraction` (margin bound, sharp).

**What exactly is missing between F.3 and Sec. 7.3.** The bridge is "`lim_P Z_P[X] = Z[X]` along the cycle net". Whenever `dim H_D = ∞`, the floor and the margin that (D.25) supplies give `Z_P[X] ≤ −γ c rank P → −∞`. So the bridge, even in the weak form `inf_P Z_P[X] > −∞`, fails in **every** infinite-dimensional model: by (iv) and Prop. 5.1 it would give `Tr W < ∞` and hence `dim H_D < ∞`. Proving the bridge is therefore the same task as excluding `dim H_D = ∞`.

So no estimate on the uncut preparation alone can supply it. It has to come from a gluing axiom (Sec. 3.6, "diffeomorphism invariance", p. 49) or an independent trace bound. App. F.3 contains neither.

There are two readings of the uncut norm `N_unc`.
- **Reading A ((E.15b), p. 92).** `⟨a\|b⟩_Σ = Tr_{H_Σ}(â†b̂)` identifies `N_unc` with `Tr(C_b†C_b)`. A finite positive `Z[X]` then already assumes A01(i), and Prop. 5.1 gives `dim H_D < ∞` with no boost (Mogni's point).
  - F.3 itself says (p. 97): "Closing `C_b` sums over every state admitted by the clock … The focusing bound (D.35) applies also to a mixed state of the polarization common to both insertions". A normal state proportional to `W` exists on `B(H_D)` iff `Tr W < ∞` (a theorem). It is an interpretation, not a quotation, that this mixed state is the normalised closure: **if** the mixed state meant is the normalised closure `W/Tr W` on `B(H_D)`, then that step presupposes A01(i).
- **Reading B (an independently normalised uncut saddle).** The identity `lim Z_P[X] = Z[X]` is an additional axiom, and Theorem I.1 shows that everything else is consistent with `dim H_D = ∞` without it.

**C11 composition.** (E.17) verifies Condition 5 through `\|Tr_{H_D} â\| ≤ d_D‖â‖`, which is sharp at `â = ±1` and uses (5.44c).
- Under (SH), the closed contraction of the allowed operator `W` (`‖W‖ ≤ 1`) is finite iff `Tr W < ∞` iff `dim H_D < ∞`. So Condition 5 for the diamond is A01(i) itself.
- *Witness:* `test_e15b_uncut_norm_and_e17_closed_contraction_are_a01i` (`claim_id` C11). This composes with Audit 09's circularity finding.

---

## Part II — The exact implication lattice

**Nodes** (under (SH)):
- **F** := `dim H_D < ∞`.
- **A01(i)** := `Tr_{H_D} W < ∞`.
- **A01(ii)** := for the fixed insertion `X` and the (D.24)–(D.25) cycle permutation `V`:
  - *(ii-conv):* the net `P ↦ Z_P[X]` over finite unions of complete `V`-cycles, directed by inclusion, converges;
  - *(ii-id):* the limit is the uncut amplitude. When `C_b` is Hilbert–Schmidt, the uncut amplitude is `⟨vec C_b, X vec C_b⟩`.
  - The uniform margin `M_γ`, `Z_P[X] ≤ −γZ_P` cofinally, is a modifier and not a node.
- **A02** := for a **fixed nonzero** regular projection `S ≤ H_D`, an order `n > 1` and a **strongly exhaustive** net `(P_V)`: `f_V = Tr(SW_VS)/Tr W_V ≥ f_0 > 0` and `h_V = Tr((SW_VS)^n)/(Tr SW_VS)^n ≥ h_0 > 0` on a cofinal subfamily. Here `W_V = P_VWP_V`; (D.47)–(D.49) are on p. 88.
- **A03** := there are `a > 0`, `b` and a self-adjoint `H_conf` with compact resolvent on the gauge-reduced `H_ω` such that `T ≥ aH_conf − b`.

### Theorem II.1 — the 13 valid arrows

1. **A01(i) ⇔ F.** This is P05 Prop. 5.1: `c dim ≤ Tr W ≤ dim`, with both ends attained (at `W = c1` and `W = 1`). Cor. 5.2's bounds are attained too.
2. **A02 ⇒ F.** `A = SW_VS` satisfies `0 ≤ A ≤ 1`, so `Tr A^n ≤ Tr A` and `Tr A ≤ h^{−1/(n−1)}`. Hence `Z_V ≤ h_0^{−1/(n−1)}/f_0`, with equality for projection blocks (Audit 12's R2 certificate). Fatou on `Tr W = Σ_k ‖P_V W^{1/2} e_k‖²` along the cofinal subnet gives `Tr W ≤ liminf Z_V`. Compression contracts Schatten norms even with coherence, so `R_V(n) ≥ f^n h` (Audit 07).
3. **F ⇒ A02 (S ≠ 0).** In finite dimension strong convergence is norm convergence, and `‖P − 1‖ ∈ {0, 1}`, so every strongly exhaustive net is eventually `1`. Once `S ≤ P_V`:
   - **exact transfer:** `f_V = Tr(SWS)/Tr(P_VW) ≥ Tr(SWS)/Tr W`, with equality at `P_V = 1`;
   - `h_V` is constant and `≥ rank(S)^{1−n}`.

   *Corollary:* if two strongly exhaustive nets give different `liminf f_V`, then `dim H_D = ∞`.
4. **A03 ⇒ F.** By min–max, `λ_k(T) ≥ aλ_k(H_conf) − b`, so `rank 1_{(−∞,ℓ]}(T) ≤ rank 1_{(−∞,(ℓ+b)/a]}(H_conf) < ∞`. Equality holds when `T = aH_conf − b` (Audit 12 R1).
5. **A01(i) ⇒ A01(ii).** By Theorem I.2(ii). **F ⇒ A01(ii)**: the cycle net has the largest element `1`.

By composition: A01(i) ⇔ A02 ⇔ F; A03 ⇒ {F, A01(i), A02, A01(ii)}; and {F, A01(i), A02} ⇒ A01(ii).

### Theorem II.2 — the 7 non-arrows, each separated exactly

- **`{F, A01(i), A02, A01(ii)} ⇏ A03` (model FIN_NO_A03).** Take `T = diag(0, 2, 2, …)` and `ℓ = 1`.
  - The window `H_D = span(e_0)` has rank 1, and `W = 1/2` on it. So F, A01(i), A01(ii) and A02 (`f = h = 1`) all hold.
  - But `λ_k(T) = 2` for all `k ≥ 1`, while any comparator has `λ_k(H_conf) → ∞`. Min–max then forbids `T ≥ aH_conf − b`. The witness checks a grid of comparator spectra and finds a violation at every later index.
- **`A01(ii) ⇏ {F, A01(i), A02}` (model INF_CONV).** Take `W = diag(1, 1/4, 1, …)` (floor 1/4) and cycles `(2j, 2j+1)`. Let `X = A⊗B̄` with `A = \|u⟩⟨u\|`, `B = 2\|u⟩⟨u\| − 1` and `u_i² = 2^{−i−1}`.
  - Then `Z_P[X] = 2s_P² − m_P → 23/36`, with an exact bound on every superset of the first `k` labels. The uncut value `⟨Cu, BCu⟩` is realised by the normalisable `u ⊗ \overline{Cu}`.
  - The sums are genuinely signed: `Z_{\{1\}} = −1/32`, and cuts that omit label 0 stay negative.
  - `Tr W = ∞`, `f_N = 4/(5N) → 0` for `S = span(e_0)`, and `T = 0` on the infinite window.
  - This sharpens Audit 12's R3 model 1 (which has `C = 1`) to a strict floor `c = 1/4`, an exact rational limit and an exact superset bound.

*Witness:* `test_twenty_arrow_lattice_certificates` checks all 20 ordered pairs: 13 arrows, each consistent with every certified model, and 7 separations.

```
A03  ==>  [ F <=> A01(i) <=> A02(S != 0) ]  ==>  A01(ii)
     <=/=  (FIN_NO_A03)                     <=/=  (INF_CONV)
```

A03 (compact resolvent of `T`) is strictly stronger than the middle class, and A01(ii) without a margin is strictly weaker.

### The sharp boundaries asked for in J02

- **A03 is a statement about every threshold.** For self-adjoint `T` bounded below:
  - A03 ⇔ `T` has compact resolvent ⇔ `dim 1_{(−∞,ℓ']}(T) < ∞` for **every** `ℓ'` (take `H_conf = T` for ⇐; use min–max for ⇒);
  - whereas F at the paper's single `ℓ(D)` ⇔ `ℓ(D) < inf σ_ess(T)`.
  - A finite window below a band (FIN_NO_A03; Audit 07's saturating potential), or a window selected by a gauge quotient (Part III.6), is F without A03.
- **A02 sub-cases** (`W = diag(1, 1/4, …)`, `dim = ∞`; all exact, witness `test_a02_transfer_two_nets_and_floor_sharpness`):

  | Case | Values | Conclusion |
  |---|---|---|
  | `h` only (`S = span e_0`) | `f = 4/(5N) → 0`, `h = 1` | no floor on `f` |
  | `f` only (`S` = even labels) | `f = 4/5`, `h = 1/N → 0` | no floor on `h` |
  | Second strongly exhaustive net for the same `S` (even labels `< 2N`, odd labels `< 2N²`) | `f = 4/(4 + N) → 0` | `f` depends on the net |
  | Non-exhaustive constant net `span(e_0, e_1)` | `f = 4/5`, `h = 1`, `R(2) = 17/25` | finite-looking certificate at `dim = ∞` |

  Because `f, h ≤ 1`, `liminf f_V^n h_V > 0` is **equivalent** to both floors. On one strongly exhaustive net it forces F, and with `h_V → 0` it does not.
- **A01(ii) sub-cases** (witness `test_a01ii_convergent_signed_sum_margin_reductio_and_identity_subtraction`):
  - (ii-conv) with `M_γ` forces `Tr W ≤ −Z/γ` and `dim ≤ −Z/(γc)`. `Z[X] > 0` is not needed for this. The bound is sharp on `X = −γ1` in finite dimension.
  - Without a margin, convergent **nonpositive** sums (`X' = −A⊗Ā`, limit `−25/36`) coexist with `dim = ∞`.
  - **Identity-subtraction lemma (new):** if `Z_P[Y]` converges (for example under Audit 12's nuclear gluing law), then `Z_P[Y − t1] = Z_P[Y] − tZ_P` diverges for every `t ≠ 0` at `dim = ∞` under the floor. So the paper's `X = Δ_ηÔ − (δ_η/2)1` can satisfy A01(ii) at infinite dimension only if `⟨Δ_ηÔ⟩_P − δ_η/2 ~ Z/Z_P`. When the limit `Z > 0` this requires `⟨Δ_ηÔ⟩_P > δ_η/2` on large cuts, which (5.42b)'s left side excludes.
  - **Reductio form:** `{M_γ cofinally, (ii-conv), Z[X] > 0}` is inconsistent in every dimension. The paper's argument is valid in the form `[¬F ⇒ M_γ] ∧ A01(ii) ∧ Z[X] > 0 ⇒ F`, and its only open input is A01(ii).

### Is the menu "A01 ∨ A02 ∨ A03" exhaustive? (precise answer)

As **propositions** under (SH) with `S ≠ 0`, A01(i) ⇔ F and A02 ⇔ F, so the disjunction is equivalent to F **trivially**. A01(i) and A02 are restatements of the conclusion and are not independent routes; they are routes only as calculational strategies (trace estimates; (D.47)–(D.49)).

Of the menu items that are **not** equivalent to F:
- A03 is strictly stronger (F ⇏ A03);
- A01(ii) without a margin is strictly weaker (A01(ii) ⇏ F).

In FIN_NO_A03, and in the gauge-reduced tower of III.6, F holds while the only item of the menu that is a property of the clock alone (A03) fails. F holds there for reasons outside that route: a gap below `σ_ess`, or a gauge quotient. That is the exact sense in which J02's menu is "not an exhaustive characterization".

**C08 composition (cited, no witness).** v2 (5.49)–(5.50) (p. 51) has the same structure. Complete-row sums vanish for any boundary weights, and the step needs the net over **all** finite pair sets to converge. Audit 13 (Lean) proved that this is equivalent to the uniform budget `Z_β < ∞`. It is the same bridge as Theorem I.2.

---

## Part III — J02 × J03: Mogni P05 Thm. 6.1 versus A03 and A01(i)

**Conventions** (ħ = 1). `W(f) = exp(a†(f) − a(f))`, so `W(f)†a_kW(f) = a_k + f_k` and `W(f)W(g) = e^{−iΩ(f,g)}W(g)W(f)` with `Ω(f,g) = 2 Im⟨f, g⟩`.

### III.1 — Mogni's packets, exactly, and the (D.40) blow-up

**Setup.** Take P05 (27) in `t = −log(1−v)`: `q(h) = a∫v\|∂_t h\|²dt` and `Ω(h,g) = b∫v²(∂_t h g − ∂_t g h)dt`. Use the C² bump `F = τ³(1−τ)³` with `G = F'`, on three disjoint packets, with `c ∥ m^F × m^G`.

**Results** at `L = 2, 4, 8, 16`, from exact integrals by a recurrence, evaluated at 60 digits and checked against mpmath quadrature:
- both endpoint moments vanish **exactly**;
- `L(q(h_L) + q(g_L)) − 9/154 ∈ [−(9/154)e^{−2L}, 0]`;
- `\|Ω(h_L, g_L) − 1/385\| ≤ 2e^{−2L}∫(F'² + \|F''F\|)`.

This is P05 (28), with limits `∫(F'² + F''²) = 9/154` and `2∫F'² = 1/385`.

**The (D.40) blow-up.** On the **same** packets the radial term of (D.40), `(1/8)∫v²\|∂_v h\|²dv = (1/8)∫v²e^t\|∂_t h\|²dt`, is at least `(1−e^{−2L})² e^{2L}∫F'²/(8L)`. So `q/Q_rad` falls by more than a factor of 100 at each step.

**Consequence.** No bound `q ≥ aQ − b` with `a > 0` holds. Chandrasekaran's mode count (D.45a), `#{i: ν_i ≤ ν} ≤ C_ε(sν)³`, is a compact-resolvent statement for `Q` (D.40) and does not transfer to the quadratic delay. Within the quadratic clock, the route to A03 through (D.45) is blocked exactly on the packets that drive Thm. 6.1. Mogni remarks this growth in his App. C.2; here it is quantified.

**Scope.** This is a statement about the quadratic (renormalised) delay `q` only. For the exact nonlinear reading, Mogni's (30)–(31) show that the same packets are penalised: the reading diverges at fixed amplitude, and rescaling the amplitudes to keep it bounded sends `Ω` to 0. So this obstruction is specific to the quadratic approximation, as Mogni states. Whether a comparison `T ≥ aQ − b` holds for the exact or renormalised nonlinear clock is not decided here.

*Witness:* `test_mogni_packets_vanishing_delay_fixed_pairing_and_d40_blowup`.

### III.2 — Thm. 6.1 on a normal-ordered clock

**Displacement identity.** For `U_0 = Σε_k a_k†a_k`,

  `W(f)†U_0W(f) = U_0 + Σε_k(f_k a_k† + f̄_k a_k) + q(f)`, with `q(f) = Σε_k\|f_k\|²`,

so the second difference is `2q(f)‖ψ‖²`. This is Mogni's (29): state-independent subtractions cancel. A canonical pair `(re_k, ire_k)` has `Ω = 2r²` and `q(h) + q(g) = ε_kΩ`.

**Proof steps of Thm. 6.1, reproduced:**
- *Gap compression:* `‖(1−P_0)W(±f)P_0‖² ≤ 2q(f)/Δ`. In a gapped free clock the value is exactly `1 − e^{−‖f‖²}`.
- *Determinant obstruction:* `AB = e^{iθ}BA` on `ℂ^d` forces `e^{iθd} = 1`. Clock and shift matrices realise `θ = 2π/d`; `θ/2π = √2 − 1` fails for all `d ≤ 400`.

*Witnesses:* `test_displacement_identity_weyl_relation_and_gap_compression` and `test_weyl_determinant_obstruction`.

**Lemma III.3 (weakly null orbit; generalises S16's commuting orthonormal orbit).** Let `U ≥ E_0` be self-adjoint, and let `ψ_k` be unit vectors with `ψ_k ⇀ 0` and `u[ψ_k] ≤ λ`. Then `dim 1_{(−∞,ℓ]}(U) = ∞` for every `ℓ > λ`.

*Proof.* If `P = 1_{U≤ℓ}` had finite rank, then `‖Pψ_k‖ → 0` and `u[ψ_k] ≥ E_0‖Pψ_k‖² + ℓ‖(1−P)ψ_k‖² → ℓ > λ`, a contradiction. ∎

Clock-preserving or bounded-shift unitaries `V_k` (`u[V_kφ] ≤ u[φ] + β`) with `V_kψ ⇀ 0` therefore give infinite rank above `u[ψ] + β`. In the free clock, the one-quantum states `a_k†\|0⟩` are such a family when `ε_k → 0`.

### III.4 — Theorem (capacity criterion for free clocks)

**Setting.** `U_0 = Σε_k n_k` with all `ε_k > 0`.
- `rank 1_{U_0≤ℓ} < ∞` iff only finitely many `ε_k ≤ ℓ`.
- Define the cofinite symplectic capacity `κ_∞` as the supremum, over finite mode sets `F`, of the infimum of `(q(h)+q(g))/\|Ω(h,g)\|` over pairs supported off `F`. By AM–GM, with equality on canonical pairs, `κ_∞ = liminf ε_k`. Then:
  - the window is finite for `ℓ < κ_∞`;
  - it is infinite for `ℓ > κ_∞`;
  - at `ℓ = κ_∞` both outcomes occur (`ε_k = 1 + 1/k` versus `1 − 1/(k+1)`).

**Mogni's corner weight** `v(1−v) → 0` gives `κ_∞ = 0`, hence infinite rank at every `ℓ > 0`. This is Thm. 6.1's conclusion, here with the converse.

**Composition with J02.** When `κ_∞ ≤ ℓ`:
- A01(i) fails under any floor `c > 0` (P05 Prop. 5.1);
- A02 fails on every strongly exhaustive net;
- A03 fails.

When `κ_∞ > ℓ`, F, A01(i) and A02 (`S ≠ 0`) hold; A03 holds iff `ε_k → ∞`. So bounded costs with `liminf > ℓ` give a further F-without-A03 model.

### III.5 — Theorem (C06/C07 trade-off for free clocks with infinitely many modes)

**Unsubtracted clock** `U_1 = Σε_k(n_k + 1/2)`, with bottom `E_0 = Σε_k/2`:
- if `Σε_k = ∞`, every nonzero vector has infinite form, so `H_D(ℓ) = {0}` at every finite `ℓ` (the C06 collapse; the free-clock analogue of Mogni Thm. 3.1 and Audit 22);
- if `Σε_k < ∞`, then `ε_k → 0`, so `rank 1_{U_1≤ℓ} = ∞` for every `ℓ > E_0`, and the window is the vacuum alone at `ℓ = E_0`.

Hence "nonempty with slack" (C06 at `ℓ > E_0`) and "finite rank" (C07) are **incompatible** for `U_1`.

**Normal ordering** (Mogni Sec. 6) restores C06 for free: the vacuum is accepted at every `ℓ ≥ 0`. C07 at a threshold `ℓ > 0` then holds iff `κ_∞ > ℓ` (up to the boundary case `ℓ = κ_∞`), which forces `Σε_k = ∞`, the regime in which `U_1` collapses.

*Witness:* `test_capacity_phase_diagram_and_c06_c07_tradeoff` (`claim_id` C06). Corner costs give `E_0 = 1/3`, only the vacuum at `ℓ = E_0`, and growing windows at `E_0 + 1/100`.

### III.6 — Escape criteria (sharp positive contrast)

The setting is a spectator tower `ℓ²(ℤ) ⊗ ℂ³` with `t = (0, 1/2, 2)` and `ℓ = 1`.

| Mechanism | Window rank | A03 |
|---|---|---|
| Translation-invariant `1 ⊗ t` (the shift commutes; the orbit is orthonormal) | `2(2M + 1)` on `\|x\| ≤ M` → ∞ | fails on the kinematic space |
| Confining symmetry breaking `+ μX²` (the shift now moves the clock by `μ(2x+1)`, unboundedly) | `Σ_{t_j≤ℓ}(2⌊√((ℓ−t_j)/μ)⌋ + 1)`: 8 at `μ = 1/4`, 342 at `μ = 10⁻⁴` | holds (`H_conf = T_μ`) |
| Gauge quotient by `ℤ` | 2 | trivial on the reduced space; fails on the kinematic space |
| Finite orbit `ℤ_N` | `2N` | holds |

*Witness:* `test_symmetry_breaking_gauge_quotient_and_finite_orbit_escapes`.

**The exact J02 × J03 trade-off.** Positivity of the unsubtracted clock is what preserves the area ceiling (5.26), and it is what makes the clock empty when `Σε = ∞` (C06). Subtracting the vacuum restores C06. Finite rank (C07) then needs a **cost floor on symplectically non-trivial displacements above `ℓ`**, which for free clocks is exactly `κ_∞ > ℓ`. Mogni's corner packets violate this, and the (D.40) form satisfies it only because of its `v²/8` weight at `v = 1`, a weight the quadratic delay lacks.

---

## Scope and limits

1. **Models.** Every model is an operator model. Models A and B do not implement the gravitational shear; the free clocks and the tower are quadratic models; nothing is derived from Chandrasekaran's quantum clock (v2 (5.4)–(5.5)). The result is that the cited inputs **do not decide** `dim H_D`. That `dim H_D = ∞` in gravity is not claimed.
2. **F.3 estimates.** The heuristic estimates (D.36), (F.17e) and footnotes 34–35 are not verified. (F.16) is granted the hypothesis `\|1⟩ ∈ M`, which is disputed in J03.
3. **Mogni's work.** Mogni's exact nonlinear readings (30)–(31) are not reproduced. Neither are his quantum hypotheses for Thm. 6.1 on the actual clock (lower boundedness; (29) on the form domain).
4. **Lattice dependence on hypotheses.** The lattice is under (SH) with a fixed nonzero `S`. Without the floor, A01(i) no longer implies F (a trace-class `W` on an infinite-dimensional `H_D`), and with `S = 0` the arrow F ⇒ A02 fails trivially.

## Fault injection

**Setup.** We ran 108 single-edit mutants: 27 in `f3_steps.py`, 23 in `gluing_bridge.py`, 27 in `route_lattice.py` and 31 in `displacement_clock.py`.
- Each mutant was run against its module's test file in a throwaway copy. The runner and logs stay in gitignored `scratch/` and are not committed.
- The mutants cover signs, factors and exponents in every closed form; `≤` versus `<` thresholds; model data (areas, weights, `η`, cycle placement); hypotheses (the floor, which copy the boost acts on, normal ordering); and the lattice bookkeeping.

**Round 1 killed 95/108.** Two of the 13 survivors were **equivalent** and were replaced by non-equivalent edits at the same sites:
- **D11:** `m^F × (m^G + m^F) = m^F × m^G`. Replaced by mixture weights `\|c_i\|/Σ\|c\|`.
- **D13:** `numpy.linalg.eigh` reads only the lower triangle, so the sign-flipped generator gives the same unitary. Replaced by `W(f̄)`.

The other 11 were branches that no witness exercised:
- **G02:** the boost on the wrong copy, invisible to a symmetric probe.
- **G18, G20:** the (D.25) bound and the certified constant were used only as inequalities.
- **G22:** the `1/(c rank P)` overlap bound was never shown to be tight.
- **R08:** the weak capture certificate was only compared with the strong one.
- **R15:** the comparator-violation index was not checked for minimality.
- **R21:** the superset error bound was used only as an inequality.
- **D07, D08:** `Ω` and `m^F` had no independent quadrature.
- **D14:** a vacuum constant added to the clock, which the displacement identity cannot see (that is Mogni's point).
- **D21:** the vacuum term `+1`.

They were killed by **adding independent exact checks**, never by loosening a tolerance:
- asymmetric probes;
- the closed-form values of the (D.25) bound and of the certified constant;
- exact asymptotic tightness `n/(n+3)` of the overlap bound;
- the exact weak certificate;
- minimality of the violation index;
- the hand values `41/36` and `2(25/36 − 25/64) + 3/16`;
- mpmath quadratures of `Ω`, `m^F` and the whole pair at `L = 3` (with `c` built from independent moments);
- the vacuum reading 0 and the spectrum of the normal-ordered clock;
- the exact single-excitation count 8.

**Round 2 killed 108/108**, with no timeouts. Each of the 19 witnesses is failed by between 1 and 13 mutants. The runner counts any nonzero pytest exit as a kill, so a kill means either a failed assertion or an exception raised inside a witness.

## Reproduction

From the repository root:

`PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B -m pytest -q -p no:cacheprovider --noconftest audits/24-j02-c07-routes-equivalence-and-v2-gluing`

or the full gate: `PYTHONDONTWRITEBYTECODE=1 ./scripts/run_all_audits.sh --python-only`.
