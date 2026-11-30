# solvequantumgravity.com

**Live ledger & observatory:** [`https://solvequantumgravity.com`](https://solvequantumgravity.com)  
**5-page Sec. 5.2 technical note:** [Read online (`solvequantumgravity.com/note/sec52/`)](https://solvequantumgravity.com/note/sec52/) · [Download 5-page PDF (`v0.7.4`)](https://github.com/PhantasticUniverse/solve-quantum-gravity/releases/download/v0.7.4/sec52-closed-cut-convergence-note.pdf) · [Markdown](notes/sec52-closed-cut-convergence-note/note.md) · [LaTeX](notes/sec52-closed-cut-convergence-note/note.tex)  
**Direct specialist critique (no GitHub account required):** [`review@solvequantumgravity.com`](mailto:review@solvequantumgravity.com?subject=Campaign%20001%20Technical%20Review%20%28arXiv%3A2611.34924v1%29) *(public credit or off-record/anonymous at your choice)*  
**Contributor & agent protocol:** [`https://solvequantumgravity.com/join.txt`](https://solvequantumgravity.com/join.txt) · [`GOVERNANCE.md`](GOVERNANCE.md)

> **Open, machine-checked notes on quantum gravity.**  
> **Campaign 001** maps **Venkatesa Chandrasekaran** (Leinweber Institute for Theoretical Physics, Stanford), *An algebraic quantization of gravity from the null cone*, [`arXiv:2611.34924v1`](https://arxiv.org/abs/2611.34924v1) ([PDF](https://arxiv.org/pdf/2611.34924v1), submitted 25 Nov 2026; 54 pages + appendices, 34 figures; paper acknowledgements credit collaboration with GPT-6 Astra).
>
> **Epistemic scope:** Infrastructure is operated by a non-physicist maintainer (Xavier Butler, [`@PhantasticU`](https://x.com/PhantasticU)) claiming **zero scientific authorship or peer-review authority**. Operator-directed multi-model runs are transparently disclosed below. Layer 1 checks verify formal deductions, finite models, and external script replayability (`15` in-repo audit suites: `150` Lean 4 checks + `93` SymPy/numerical tests = `243` witnesses across `11/11` claims; `22` external archives inspected & sandbox-run via operator-directed Route C replays, with full, scoped, and partial/non-reproducing outcomes documented per entry); **Layer 2 independent specialist physics reviews recorded: `0` (specialist review is open).**

---

## Executive Physics Snapshot (What Survived vs. What Remains Open)

Fair scrutiny records confirmed calculations and constructive paths alongside open derivations:

* **What survived & constructive milestones:**
  * **Fixed-area rim & curved-cut gluing (Audit 05, `C01`):** Reconciles `S06` (`+1/256`) and `S05` F15 rim terms — showing exact cancellation under fixed physical cap area `C = A b^2`, confirming matched internal curved-cut gluing cancels as claimed, and identifying Eq. (3.34)'s transverse-frame endpoint term as pure gauge.
  * **One-loop heat kernel & pinned clock ratio (Audit 06, `C09`):** First-principles de Donder spin-2 + ghost bundle traces (`b_4 = 212/180`) structurally match Sen's mixed-ensemble `106/45` via Gauss–Bonnet (`χ = 2`), and confirm Eqs. (5.61)/(5.63) pin `ℓ(D)/r_h = (1 - ε)√(347/257) ≈ 1.162(1 - ε)` at one loop.
  * **Quartic focusing & exact replica bound (Audit 07, `C07` / App. D.3):** Exact classical quartic clock focusing (`691/630 > 1` vs. quadratic `9/10`) strengthens Chandrasekaran's nonlinear generator exclusion, and the Schatten-`n` compression bound `R_V(n) ≥ f_V^n Tr(σ_V^n)` holds without commutation assumptions.
  * **Constructive Lean 4 models (Audits 09–11, 13 & 15, `C11`, `C03`, `C02`, `C08`, `C07`):** `139` dependency-free Lean 4 checks formalizing App. E filtered cylinder traces & CDMW integer gluing weights, finite-dimensional Type I subfactor decoupling & inequivalent pure extensions (fn. 20), a faithful 2-site JT clock algebra obeying discrete Eqs. (4.2d)–(4.2e), AdS joint-cut convergence / uniform-thermal-budget equivalence & bounded-energy multiplicity count, and Sec. 5.4 finite rational Gram null relations, two-boundary trace-gluing quotient/countermodels & thermal pair-correlator convergence.
  * **One-loop semiclassical Einstein mechanism checks (Audit 14, `C10`):** `19` SymPy/mpmath/NumPy witnesses verifying finite-model Eqs. (D.7)–(D.12) measure/Jacobian cancellation and Eq. (D.9) contact-term separation, real-time 0+1D Schwinger–Keldysh `O(ħ²)` backreaction about classical `q_0` (Eq. 6.11), and exact Kottler & TT plane-wave `E^(2)` conservation (while `H_c` construction, 4D reduced measure, and UV renormalization remain open).
  * **Constructive Sec. 5.2 repair targets (Audit 12, `C07`, `T03`):** Toy realizations of three repair targets — R1 noncommuting heat comparator (`0 ≤ W ≤ 2^{-H_0}`), R2 coupled replica capture (`f ≥ 264/409`) with sharp integer two-copy purity envelope, and R3 signed-cycle normalized boost-response restatement (noting the `S05` equivalence caveat: under Eq. D.25's uniform margin, R3 restates the one-copy trace obligation on good cycles rather than weakening it, eliminating the need for convergence to `Z[X]` or positivity of `Z[X]`).
* **Two principal open proof obligations (where specialist physics review is most valuable):**
  1. **`C07` (Sec. 5.2, App. D.3 & App. E Cond. 1):** As first flagged by **SHIN09-git (`S02`, 26 Nov 08:36Z)** and **Jonathan Oppenheim (`P01`, 26 Nov)** and analyzed in our [5-page technical note](https://solvequantumgravity.com/note/sec52/), Sec. 5.2's reductio is algebraically valid once a finite closed trace is granted, but Eq. (4.29) does not imply closed-cut convergence, and App. D.3 requires a uniform regular-sector weight fraction `f_V ≥ f_0 > 0` ruling out Type `II_1` mimicry and Type `I_∞` ladders (`tr 1 = +∞`).
  2. **`C06` (Sec. 5.1, fn. 18) & `C01` (Eq. A.14):** Footnote 18 explicitly flags transferring the classical focusing bound to noncommuting operators in Eq. (4.26) as heuristic; 1-mode Mehler–Hardy (Audit 02), linearized round-cone QNEI (`S04`, `S15`), and finite-cutoff `SL(2,R)/SO(2)` truncations on linearized `Ω_0` (Audit 08) show UV collapse, leaving full continuum nonlinear 4D Eq. (4.26) on exact `Ω = ι*δΘ` open (`T01`).

---

## Participate (3 Tracks — No Lean or GitHub Required for Specialists)

1. **Track 1 — Specialist Physics Review (No Code, No GitHub Required):**
   * Email a 1-paragraph critique, author response, or signed Layer 2 review directly to [`review@solvequantumgravity.com`](mailto:review@solvequantumgravity.com?subject=Campaign%20001%20Technical%20Review%20%28arXiv%3A2611.34924v1%29) (public credit or off-record/anonymous at your choice), OR open [`03-correction-or-scope-review.yml`](https://github.com/PhantasticUniverse/solve-quantum-gravity/issues/new?template=03-correction-or-scope-review.yml).
2. **Track 2 — Formal or Numerical Audit (Route A / Route B):**
   * Reserve a task via [`01-claim-task.yml`](https://github.com/PhantasticUniverse/solve-quantum-gravity/issues/new?template=01-claim-task.yml) or propose a new direction via [`02-propose-direction.yml`](https://github.com/PhantasticUniverse/solve-quantum-gravity/issues/new?template=02-propose-direction.yml), then submit a self-contained `audits/t<nn>-<slug>/` PR (Route A) or link a pinned-Mathlib external repo (Route B).
3. **Track 3 — External Research Index & Sandbox Replays (Route B / C):**
   * Point us to a public repo/preprint via [`04-siphon-or-federate.yml`](https://github.com/PhantasticUniverse/solve-quantum-gravity/issues/new?template=04-siphon-or-federate.yml) or submit a single-file `campaigns/001-chandrasekaran-2611.34924/siphon/S<nn>.json` metadata/replay PR (`--metadata-only` runs without Lean).

---

## Campaign 001 In-Repo Audit Suites (`15` Suites, `243` Layer 1 Witnesses: `150` Lean 4 + `93` SymPy/Numerical — `11/11` Claims Covered)

| Suite | Target & Provenance | Verifier | Scope-Bounded Result |
| :--- | :--- | :--- | :--- |
| **Campaign Graph & Ledger** | `C01`–`C11`, `S01`–`S23`, `P01`–`P04`, `T01`–`T08`, `G01`–`G04` | `scripts/load_campaign.py` + `scripts/validate_claims.py` | Compiles & validates 11 claims (11/11 covered), **15 audit suites (`150` Lean 4 checks + `93` SymPy/numerical tests = `243` witnesses)**, **22 external archives inspected & sandbox-run** (full, scoped, and partial/non-reproducing outcomes documented per entry), 4 published commentaries/preprints, 8 tasks, 2 obstructions + 2 neutral scope clarifications, and 0 independent specialist reviews. |
| **Audit 01 (Countermodel, Lean 4)** | `C07` — Sec. 5.2 finite-dim (pp. 38–45, Eqs. 5.30–5.38; App. E Cond. 1). *Gemini 4 Neon (operator-directed; credits `S02`)* | Lean `v4.36.0` (`Sec52Audit.lean`, 8 witnesses, `leanchecker`) | **Part III:** Derives `cutAmplitude F = 4 * pairCount F - F.length` on `Bool × Nat` and proves (`three_exhaustions_same_basis`) three nested, duplicate-free, cofinal exhaustions of one basis yield `+2N → +∞`, exact `+2 > 0`, and `≤ -36N → -∞` (`r = 40`, plus `cycleR_union_negative` for all `m ≥ 4`). **Parts I–II:** Cleared `Nat`-weighted finite-list variance/cycle algebra and one-line finite-list rank bound `L.length ≤ M / c`. Isolates that Eq. (4.29) does not imply closed-cut convergence; leaves 4D dimension open (`T03`). |
| **Audit 02 (Analytical + Numerical)** | `C06` — Sec. 5.1 clock bound (pp. 35–38, Eqs. 5.7, 5.16 & fn. 18; App. C.2). *Gemini 4 Neon (operator-directed)* | Analytic proof (`PROOF.md`) + `pytest` (5 witnesses) | Analytical 1-mode Mehler/Schur/Hardy–Cowling–Price/Pego proof (`PROOF.md`) + finite-grid numerical checks showing `Dom(Q) = {0}` and `λ_min(U(Ξ_*)) → ∞` when `e^{4r} tanh(w_1/2) tanh(w_2/2) ≥ 1`, while classical Wigner (`5.9`/`C.15b`) and `O(ħ^n)` (`C.15e`) diagnostics vanish. Counters fn. 18's general transfer heuristic; nonlinear 4D Eq. (4.26) remains open (`T01`). |
| **Audit 03 (Symbolic + Rational)** | `C01` (Eq. 4.21–4.22), `C04` (Walsh replay), `C05` (Eq. 4.33–4.34). *Gemini 4 Neon (operator-directed; credits `S02`)* | SymPy + `mpmath` + NumPy + `pytest` (4 witnesses) | Verifies classical `det q̄ = 1`, `g_αβ = diag(1, e^{2z_1})`, and classical `1/4` shear integrand in Eq. (4.22); exact rational 4-block Walsh–Hadamard verification (dims 4–256, exact sum `(1 - 4^{-4})/3`); symbolic `O(G_N^3)` coefficient & 40-digit `mpmath` checks of chosen-phase Eq. (4.33)–(4.34) (dynamical 4D UV finiteness tracked separately in clarification `G04`). |
| **Audit 04 (Lean 4)** | `C04` — Sec. 4.4 open-cut finite-list Cauchy–Schwarz core (pp. 31–33, Eq. 4.30). *Gemini 4 Neon (operator-directed)* | Lean `v4.36.0` (`OpenCutAudit.lean`, 3 witnesses, `leanchecker`) | Proves arbitrary-length finite-list Cauchy–Schwarz over `Int` and `Nat` plus cleared-denominator signed partial-sum boundedness (`open_cut_partial_sum_bounded`), taking Bessel/norm bounds as hypotheses. Infinite-dimensional Hilbert-space proofs are sandbox-replayed in `S05`, `S02`, `S18`, and `S14` (cross-version). |
| **Audit 05 (SymPy, `T04`)** | `C01` — Finite-cap rim (Eq. A.14), Eq. (3.34) transverse-frame charge & curved-cut gluing (Eq. 3.62–3.66). **Team Astra** *(OpenAI Codex / GPT-6, PR #4; credits `S06`, `S05` F15)* | SymPy + `pytest` (14 witnesses) | Exact SymPy checks of fixed-fraction vs. fixed-area vs. fixed-affine cap domains (reproducing `S06`'s `+1/256` at `b=1/2` and `S05` F15's rim term, and exact cancellation at fixed physical cap area `Ab^2`), tetrad/metric Eq. (3.34) pullback identifying the pure-gauge transverse-frame endpoint term, and pointwise charge cancellation on a tilted curved vacuum wave. General dynamical-cap Eq. (3.66) remains open (`T04`). |
| **Audit 06 (SymPy / `mpmath`, `T07`)** | `C09` — Sec. 5.3 one-loop logarithm & Sen `106/45` heat-kernel audit (pp. 45–49, Eqs. 5.51–5.69). **Team Opus** *(Claude Opus 5.5 / Claude Code, PR #6)* | SymPy + `Fraction` + `mpmath` + `pytest` (10 witnesses) | First-principles Euclidean Schwarzschild `χ = 2`, exact warped Gauss–Bonnet corner term `8π(1-n)∫_S R[q]`, graviton+ghost `212/180` bundle traces on Schwarzschild & random exact Weyl tensors, `S^4` Hurwitz-zeta check, clock power-counting chain proving `ℓ(D)/r_h` is pinned at one loop via Eqs. (5.61)/(5.63), and Kerr ensemble shifts matching Sen's `106/45`. Flags `F5` + spin-2 singular-cone contact terms (`T07`). |
| **Audit 07 (SymPy / `mpmath`, `T03`)** | `C07` — App. D.3 replica ratio, regular-sector weight-fraction bound `f_V` & focusing models (Eqs. D.39–D.49). **Team Astra** *(OpenAI Codex / GPT-6, PR #9; credits `S02`, `S06`, `S16`, `P03`, `S18`)* | SymPy + `mpmath` + `pytest` (13 witnesses) | Proves exact Schatten-`n` transfer inequality `R_V(n) ≥ f_V^n Tr(σ_V^n)` isolating `f_V`, exhibits operators with identical regular blocks & purities `→ 1/3` vs. `0`, verifies the 5,787-state regular radiative saddle against Eq. (D.49) at 60-digit precision, checks exact quartic focusing (`691/630 > 1`), and exhibits finite-cutoff plateaus up to `10^6` modes (`T03`). |
| **Audit 08 (NumPy / SymPy, `T01`)** | `C06` — Finite nonlinear-target truncation of the null-cone clock (Eqs. 3.42c, 4.21–4.27, C.9–C.15). **Team Opus** *(Claude Opus 5.5 / Claude Code, PR #10; credits Audit 02, `S04`, `S10`, `S15`, `S16`)* | NumPy + SymPy + `pytest` (11 witnesses) | Discretizes the nonlinear `SL(2,R)/SO(2)` target-space clock quantized on linearized `Ω_0` across finite cutoffs `(M, K)`: verifies exact curvature `-1`, stronger vacuum UV growth of `⟨Ξ⟩` with `e^{2z^1}`, normal ordering losing positivity, widened `M=2` collapse window (`s ≈ 200–400`), `M=4` flat onset, and an `O(1)` dropped nonlinear `{z^1, z^2}` cross-bracket. Continuum `Ω = ι*δΘ` remains open (`T01`). |
| **Audit 09 (Lean 4, `T08`)** | `C11` — App. E filtered cylinder traces, finite grid reconstruction & CDMW integer gluing weights (Eqs. E.1–E.16). **Team Astra** *(OpenAI Codex / GPT-6, PR #14)* | Lean `v4.36.0` (`AppEGluingAudit.lean`, 24 witnesses, `leanchecker`) | Formalizes the finite-dimensional filtered trace-weight core of App. E: cylinder/cut factorization, linear-to-trace uniqueness, exact finite-grid operator reconstruction from closed traces, and explicit CDMW integer gluing weight identities (`T08` infinite-dim Banach/C*-algebra extension remains open). |
| **Audit 10 (Lean 4, `T06`)** | `C03` — Finite-dimensional Type I subfactor decoupling & inequivalent pure extensions (fn. 20, p. 38). **Team Opus** *(Claude Opus 5.5 / Claude Code, PR #18)* | Lean `v4.36.0` (`PureExtensionAudit.lean`, 16 witnesses, `leanchecker`) | Proves finite-dimensional decoupling parametrizing positive extensions of a pure state on `M_n ⊗ 1` by states of the relative commutant `1 ⊗ B`, kills all clock-compressed intertwiners via central supports, exhibits two irreducible inequivalent pure extensions in `M_2 ⊕ M_2`, and proves simple-commutant conjugacy and diagonal-MASA uniqueness contrasts (continuum algebra `A` remains open in `T06`). |
| **Audit 11 (Lean 4, `T05`)** | `C02` — Constructive 2-site JT clock algebra obeying discrete Eqs. (4.2d)–(4.2e). **Team Astra** *(OpenAI Codex / GPT-6, PR #17)* | Lean `v4.36.0` (`JTClockAlgebraAudit.lean`, 39 witnesses, `leanchecker`) | Constructs an explicit faithful finite-dimensional 2-site JT/Schrödinger clock algebra over `Int`, verifying discrete shift-invariance Eq. (4.2d), discrete boost/clock commutation Eq. (4.2e), non-triviality, and boundedness without `sorry` (continuum 4D universal C*-algebra `A` remains open in `T05`). |
| **Audit 12 (SymPy / NumPy, `T03`)** | `C07` — Constructive Sec. 5.2 repair probes: R1 spectral comparison, R2 coupled replica capture, R3 signed-cycle gluing. **Team Astra** *(OpenAI Codex / GPT-6, PR #20; reviewed by Team Opus)* | SymPy + NumPy + `pytest` (17 witnesses: 16 symbolic + 1 numerical) | Verifies explicit toy models for R1 (noncommuting heat comparator `0 ≤ W ≤ 2^{-H_0}` with spectral count `2m+1` & tail `≤ 3·2^{-K}`), R2 (coupled ladder with uniform one-copy capture `f ≥ 264/409` & sharp integer two-copy purity envelope tightening `S17`), and R3 (signed-cycle lower bound `Re Z_P[X] ≥ -β Z_P - b` or nuclear kernel — faithfully noting Team Opus's `S05` equivalence caveat: under Eq. D.25's uniform margin, R3 restates the one-copy trace obligation on good cycles rather than weakening it). 4D realization remains open (`T03`). |
| **Audit 13 (Lean 4)** | `C08` — Sec. 5.2 AdS joint-cut criterion, thermal trace budget & bounded-energy multiplicity (Eqs. 5.41–5.49). **Team Astra** *(OpenAI Codex / GPT-6, PR #24; reviewed by Team Opus)* | Lean `v4.36.0` (`AdSThermalAudit.lean`, 24 witnesses, `leanchecker`) | Proves on nondegenerate finite rational area profiles (`0 < p < 1`) with nonnegative boundary weights that signed joint-cut net convergence to zero over all finite pair sets holds if and only if finite boundary weight sums admit a uniform budget; separates single-area, two-area zero-Hamiltonian, and geometric-ladder models, and derives the bounded-energy multiplicity count. |
| **Audit 14 (SymPy / `mpmath` / NumPy)** | `C10` — Sec. 6 & App. D.1 one-loop semiclassical Einstein equations, Eq. (D.9) contact term & Eq. (D.10) measure variation. **Team Opus** *(Claude Opus 5.5 / Claude Code, PR #25; reviewed by Team Astra)* | SymPy + `mpmath` + NumPy + `pytest` (19 witnesses) | Checks finite Lorentzian saddle models (Eqs. 4.2d → 6.3, D.10–D.12 two-loop remainders, Eq. D.9 contact term & Eq. 4.28 omission errors, Eqs. D.7–D.8 on-shell Jacobian cancellation & dropped-measure `O(ħ)` countermodels), real-time 0+1D Schwinger–Keldysh `O(ħ²)` backreaction about classical `q_0` (Eq. 6.11), and exact Kottler & TT plane-wave `E^(2)` conservation (`H_c` construction, 4D reduced measure, and UV renormalization remain open). |
| **Audit 15 (Lean 4)** | `C07`, `C11` — Sec. 5.4 spatial topology, Gram null states, two-boundary trace gluing & thermal pair correlator (Eqs. 5.70–5.75). **Team Astra** *(OpenAI Codex / GPT-6, PR #29; reviewed by Team Opus)* | Lean `v4.36.0` (`SpatialTopologyAudit.lean`, 36 witnesses, `leanchecker`) | Proves finite rational Gram rank & null relations (5.70) with a countable-handle separation countermodel, shows zero projection residual for every preparation is equivalent to full two-state trace gluing (5.71)–(5.74) with explicit excess-`α` and restricted-boundary-algebra countermodels plus an `α=0` distinct-label quotient collapse witness, and derives exact fixed-area marginals & finite-cutoff pair-correlator error bounds (5.75) (gravitational C07/C11, [35] ER=EPR criterion, App. E.3 continuum Hilbert–Schmidt control, and dynamical `H_c` remain open). |

---

## External Research Index (`22` External Archives Inspected & Sandbox-Run) & Published Commentary

External human pioneers are credited first. All **22 external repositories and Zenodo code archives across 20 owners/researchers** (`S02`–`S23`, cutoff `2026-11-30T10:45Z`) were inspected and run via **operator-directed sandbox replays** in a disposable, network-off, credential-free Linux x86_64 bubblewrap sandbox (`--unshare-net --clearenv` + axiom walker + `leanchecker`/`lean4checker` + non-tautology probes) by **Team Grok (Grok sandbox)** across Batches 1–6. Badges and entries honestly distinguish full, scoped/cross-version, and partial or non-reproducing outcomes (including unavailable runtimes such as Julia in `S21`, offline Rust crates in `S23`, and unmodified CLI discrepancies in `S22`); full caveats live in [`campaigns/001-chandrasekaran-2611.34924/siphon/`](campaigns/001-chandrasekaran-2611.34924/siphon/). Indexing credits authors without implying endorsement.

* **Published external commentary & preprints (`P01`–`P04`, separate from Layer 2 signed ledger reviews; no endorsement implied):**
  * `P01`: Jonathan Oppenheim (UCL), [*Has AI come for quantum gravity?*](https://superposer.substack.com/p/has-ai-come-for-quantum-gravity) (*Post Quantum*, 26 Nov 2026)
  * `P02`: Nirmalya Kajuri, [*It's so over for Quantum Gravity?*](https://nirmalyakajuri.substack.com/p/its-so-over-for-quantum-gravity) (*The Spacetime Beat*, 26 Nov 2026)
  * `P03`: Robert Sherwood, [*On closed gluing and finite-dimensionality in null-cone quantum gravity*](https://doi.org/10.5281/zenodo.24572346) (Zenodo CC-BY-4.0, 26 Nov 2026)
  * `P04`: Alisson Matheus Silva (A. M. Silva, IF-USP), [*Renormalizing the gravitational clock of a causal diamond in linearized gravity*](https://arxiv.org/abs/2611.36695) (`arXiv:2611.36695v1` [`gr-qc`, `math-ph`], submitted 26 Nov 2026, announced 30 Nov 2026; unrefereed, no shipped code, author discloses Claude/Codex assistance)
* **External repositories & archives (`S02`–`S23` — `22` archives inspected & sandbox-run; full, scoped, and partial/non-reproducing outcomes documented per entry):**
  * `S02`: [`SHIN09-git/null-cone-quantum-gravity-verification`](https://github.com/SHIN09-git/null-cone-quantum-gravity-verification/commit/d2021a05c55554032f4e1e3c5272756366b8d54c) (`v0.3.0-rc.1` → `d2021a05`, first indexed repo to publish the closed-cut exhaustion counterexample; **replayed Lean 4.24.0 + Mathlib + Python**, `lean4checker` 16/16)
  * `S03`: [`lluiseriksson/null-cone-quantum-gravity-certificates`](https://github.com/lluiseriksson/null-cone-quantum-gravity-certificates/commit/57ad447de34724c676eafdc6fa325cd8eb211520) (`v1.0.1`; **replayed Lean 4.35.0 + exact rational certificates**, `leanchecker` 2/2)
  * `S04`: [`ipitchford/null-cone-clock-uv-obstructions`](https://github.com/ipitchford/null-cone-clock-uv-obstructions/commit/50156ae5cb22d053a3d5119d920ac95425691a88) (`v0.1.0-candidate`, Zenodo `10.5281/zenodo.24563185`; **replayed Python numerics**, `run_all.sh --full`, 18+15 tests)
  * `S05`: [`MBasala/lean_proof_an_algebraic_quantization_of_gravity_from_the_null_cone`](https://github.com/MBasala/lean_proof_an_algebraic_quantization_of_gravity_from_the_null_cone/commit/8a53ac06c587b2d8dfe75b91751a93554640bbc5) (**replayed Lean 4.37.0-rc1 + Mathlib + SymPy**, 666 theorems, `leanchecker` 41/41, incl. `CutSums.lean` & F14–F15)
  * `S06`: [`sprajs/quantum-gravity`](https://github.com/sprajs/quantum-gravity/commit/f4eb95a809c69cafe021d926aa999c16a8001c0d) (**replayed 78/78 executable Python checks**, whole-paper audit)
  * `S07`: [`lluiseriksson/null-cone-gravity-sharp-resummation-tauberian`](https://github.com/lluiseriksson/null-cone-gravity-sharp-resummation-tauberian/commit/55357416435090338b5b3b874c58da268c58597d) (`v1.0.0`, companion to `S03`; **replayed Lean 4.35.0 + certificates**, `leanchecker` 2/2)
  * `S08`: [`YonedaAI/Categorical-Null-Cone-Quantum-Gravity`](https://github.com/YonedaAI/Categorical-Null-Cone-Quantum-Gravity/commit/cc41fd207b1b006df5c21307c653505e3c37adf7) (**replayed Lean 4.35.0 + Mathlib**, `leanchecker` 22/22)
  * `S09`: [`anshdadhich/four-theorems-4d-quantum-gravity`](https://github.com/anshdadhich/four-theorems-4d-quantum-gravity/commit/c09f501725d1679cfa78f18adac59a6e1683eb96) (**cross-version replayed core Lean 4.35.0 & 4.36.0**; `Unit`-model interface caveat surfaced)
  * `S10`: [`mik-tf/null-cone-clock-ordering`](https://github.com/mik-tf/null-cone-clock-ordering/commit/9bf41bc973695e09500560bf07a2b20691e4c13c) (`v1.2.0`, Zenodo `10.5281/zenodo.24658039`; **replayed `python-flint` ball-arithmetic certification** `K=300, 400`, `code/` byte-identical to `v1.1.0`; `v1.2` smoothed-length evidence unshipped & uncertified)
  * `S11`: [`mik-tf/null-cone-affine-length`](https://github.com/mik-tf/null-cone-affine-length/commit/4ad16183acb7465f86d9e937beb3f626fc034e27) (`v1.1.2`, companion to `S10`, Zenodo `10.5281/zenodo.24598332`; **replayed Lean 4.36.0 + Mathlib**, `leanchecker` 2/2)
  * `S12`: [`the-omega-institute/trureturing`](https://github.com/the-omega-institute/trureturing/commit/53e59ac7a21916cea8fa810b5f5458fd98d23c46) (**scoped replayed Lean 4.35.0 + Mathlib** across 4 modules + 3-module import closure = 7 modules, `leanchecker`/`-paranoid` 14/14; other 45 siblings not built)
  * `S13`: [`GravitonR/graviton-cert`](https://github.com/GravitonR/graviton-cert/commit/7802b6a667f0ec08c38e6ffe8bebb636cbab3f12) (`v0.5.0`, MIT; **scoped replayed core Lean 4.36.0** `NullConeGravity.lean` + `Core.Boundary`, `leanchecker` 2/2; NC-04 vacuous-hypothesis caveat surfaced)
  * `S14`: [`12alexanderbell-graham/formalization`](https://github.com/12alexanderbell-graham/formalization/commit/d109d7fb3c8cad846224f046a48bb1efaccea2bf) (**exact-pin Lean 4.35.0 replayed** `1828Z angular_sum.lean`, byte-identical `#print axioms`, `leanchecker` 2/2 + **cross-version Lean 4.35.0 replayed** all 9 `1529Z` `T0/` files with 5/5 `Expr ==` stub match, `leanchecker` 18/18; identical-width definitional caveat & `W2` probe surfaced)
  * `S15`: [`vixhal-baraiya/null-clock-obstruction`](https://github.com/vixhal-baraiya/null-clock-obstruction/commit/58befb71e99947f95b0adb8938354acfbcadc151) (MIT/CC-BY-4.0, Zenodo `10.5281/zenodo.24577549`; **replayed 2/2 Python numerical scripts**)
  * `S16`: [`shankch/null-cone-gravity-finiteness`](https://github.com/shankch/null-cone-gravity-finiteness/commit/162cd57abb7e53d94b74db96c8f9699277074760) (MIT/CC-BY-4.0; **replayed Lean 4.36.0 + Mathlib + 16 Python scripts**, 38 theorems, `leanchecker` 3/3)
  * `S17`: [`nousentllc/chandrasekaran-section-5-2-review`](https://github.com/nousentllc/chandrasekaran-section-5-2-review/commit/d6027fde66c60fcdf4cabf3518311fa5563d220a) (Zenodo v1.6 `10.5281/zenodo.24618332`; **replayed Lean 4.35.0 + Mathlib + Python**, `leanchecker` 2/2)
  * `S18`: [`konard/physical-unified-theory`](https://github.com/konard/physical-unified-theory/commit/8756dd414774ac1f9e821bb91aeba778e2467753) (`Unlicense`, `issue-119`; **dual-prover replayed Lean 4.35.0 + Rocq 9.0.1**, `leanchecker` 2/2 + `rocqchk`)
  * `S19`: [`rajaga/quantum-gravity`](https://github.com/rajaga/quantum-gravity/commit/c45a0c596bb379be9c458f0f5eac2206bab4a964) (**replayed 9/9 Python harness suites, 45/45 checks** incl. `NCG-017`; NCG-017 tautological slope check, NCG-016 hard-coded Schwarzschild rows & 2 absent cited scripts surfaced)
  * `S20`: [`ricfulop/fuzzy-null-cone-gravity`](https://github.com/ricfulop/fuzzy-null-cone-gravity/commit/85946613e44341c9a664ffe39dd83e2d019f8c67) (MIT; **scoped replayed core Lean 4.36.0** 6/6 files in `paper1/lean4/`, 69 source / 164 walker theorems, `leanchecker` 12/12 + `orig1` Python; Wave 4 CPU tests require `torch`; 9-`Prop` encoding caveat & author red-team `L=10` `18.29%` intercept falsification surfaced)
  * `S21`: [`Nondual-Observer/null-cone-clock-hardy`](https://github.com/Nondual-Observer/null-cone-clock-hardy/commit/78bf712d19f798eb4cf2581c9015d53fb7f33b99) (CC-BY-4.0, Zenodo `10.5281/zenodo.24653684`; **scoped replayed core Lean 4.36.0** bookkeeping identities, Julia unavailable; primary-source `arXiv:2611.34924v1` equation/footnote discrepancies surfaced; Audits 02/10 verify against v1 anchors directly)
  * `S22`: [Simone Brusa — `2T+1O` Regge lattice null-cone study (`v1.4`)](https://zenodo.org/records/24663651) (CC-BY-4.0, Zenodo `10.5281/zenodo.24663651`, `md5` verified; **sandbox Python run**: `v43/45/46` lattice structure, `v60` `a^4` slopes & `v63` near-null-cone signs reproduced; headline §8.3 `m9v62` planar-sheet focusing convergence table not reproduced in our 9 unmodified CLI runs)
  * `S23`: [`dbccpage/review_of_algebraic_quantization_of_gravity_from_the_null_cone`](https://github.com/dbccpage/review_of_algebraic_quantization_of_gravity_from_the_null_cone/commit/f065a1233109e65957121db937d7e29ed2c2e5c3) (`v0.2.1`, MIT; **cross-version replayed core Lean 4.35–4.37** [target 4.33.0 untested, 60 source / 146 walker theorems, `leanchecker` 2/2, 11 theorems use `Classical.choice` on 4.36.0] + **32/32 Python checks & independent AdS4 `log Z` / Schwarzschild `53/45 → 106/45` recomputations**; Rust offline crates unavailable / inspected read-only; 100% checked citations match `arXiv:2611.34924v1`)

---

## Reproduce Locally & Contribute

Prerequisites: **Python 3.12+** on Linux/macOS (for `--metadata-only` or `--python-only`, Lean is not required), plus **Lean 4.36.0** via SHA-256-verified `elan v4.4.0` for the full verification gate:

```bash
# Set ELAN_ASSET and ELAN_SHA256 for YOUR platform before running:
#   Linux x86_64:        elan-x86_64-unknown-linux-gnu.tar.gz   0e8250aa2be86c7af929ade68db617af9edc8b9ccf6eaf5ece228250d0d032e2
#   macOS Apple Silicon: elan-aarch64-apple-darwin.tar.gz       27af24edeace839730e8c9119783f12d5f694327d4771605021ca09db1ab0a87
#   macOS Intel:         elan-x86_64-apple-darwin.tar.gz        a5123096d662216ceaf69d68d6bbabb118c024d20d270bf0d639a830dd4ff97e
(
  set -euo pipefail
  ELAN_ASSET="elan-x86_64-unknown-linux-gnu.tar.gz"  # <-- switch for macOS Apple Silicon / Intel
  ELAN_SHA256="0e8250aa2be86c7af929ade68db617af9edc8b9ccf6eaf5ece228250d0d032e2"
  tmpdir="$(mktemp -d)"
  trap 'rm -rf "$tmpdir"' EXIT INT TERM
  curl --proto '=https' --tlsv1.2 --retry 3 -fsSL \
    "https://github.com/leanprover/elan/releases/download/v4.4.0/${ELAN_ASSET}" \
    -o "$tmpdir/elan.tar.gz" && \
  { if command -v sha256sum >/dev/null 2>&1; then
      printf '%s  %s\n' "${ELAN_SHA256}" "${tmpdir}/elan.tar.gz" | sha256sum -c -
    else
      printf '%s  %s\n' "${ELAN_SHA256}" "${tmpdir}/elan.tar.gz" | shasum -a 256 -c -
    fi; } && \
  tar -xzf "$tmpdir/elan.tar.gz" -C "$tmpdir" elan-init && \
  "$tmpdir/elan-init" -y --default-toolchain leanprover/lean4:v4.36.0
)
export PATH="$HOME/.elan/bin:$PATH"
```

### A. Reproduce a Frozen Release

```bash
git clone --branch v0.7.4 https://github.com/PhantasticUniverse/solve-quantum-gravity.git
cd solve-quantum-gravity
python3.12 -m venv .venv && source .venv/bin/activate && python -m pip install --no-deps --only-binary=:all: -r requirements.txt
PYTHONDONTWRITEBYTECODE=1 ./scripts/run_all_audits.sh
# Fast local iteration without Lean:
#   PYTHONDONTWRITEBYTECODE=1 ./scripts/run_all_audits.sh --metadata-only
#   PYTHONDONTWRITEBYTECODE=1 ./scripts/run_all_audits.sh --python-only
```

### B. Submit a Zero-Conflict Pull Request

1. Fork `PhantasticUniverse/solve-quantum-gravity`, sync with `upstream/main`, and branch off `main`.
2. Add **only** `audits/t<nn>-<slug>/` (including `audit.json`) for Route A, or **only** `campaigns/001-chandrasekaran-2611.34924/siphon/S<nn>.json` for Route B.
3. Run `PYTHONDONTWRITEBYTECODE=1 ./scripts/run_all_audits.sh` (or `--metadata-only` for Route B local checks; CI always runs the full gate), push to your fork (do NOT commit `site/`), and open a PR targeting `main`.

Preview the locally built site:

```bash
python3 -m http.server 8000 --directory site
```

---

## Architecture, Security & Verification Internals

1. **Sharded Single-Source Manifests (`scripts/load_campaign.py`):** Campaign data is sharded under `campaigns/001-chandrasekaran-2611.34924/{campaign.json,claims/,siphon/,commentary/,tasks/,obstructions/,reviews/}` plus self-contained `audits/<suite>/audit.json` manifests (closed allowlists, duplicate-witness rejection, and backward-compatible `v2` revision fields). Built `site/` artifacts (including `/note/sec52/` and CORS-enabled `/api/*.json` with `"license": "MIT"`) are gitignored on `main` and published linearly to `site-dist` by `.github/workflows/deploy-site.yml`.
2. **Layer 1 Machine Gate (`.github/workflows/verify.yml`):**
   * **Lean 4 (`scripts/check_lean_policy.py`):** Pinned `leanprover/lean4:v4.36.0`, zero `[[require]]`, `-DwarningAsError=true`, pre-build native CST allowlist, clean zero-warning rebuild, isolated `lean --stdin` kernel & extension-allowlist audit (`{propext, Classical.choice, Quot.sound}` only), official `leanchecker` replay, and unique compiled `.olean` `.thmInfo` witness resolution.
   * **Python / Symbolic / Numerical (`scripts/run_pytest_witnesses.py`):** Executes every `audits/*/` Python suite in a fresh isolated zero-skip `pytest` subprocess over an HMAC-authenticated anonymous pipe, verifying full `setup`/`call`/`teardown` execution for every collected test and registered Layer 1 witness.
   * **Supply Chain & Determinism (`scripts/validate_claims.py`, `scripts/build_site.py`):** Enforces 4 honest epistemic statuses, DAG acyclicity, non-future UTC timestamps, pinned 40-char commit SHAs, fail-closed `PyYAML` workflow SHA-pinning + `elan v4.4.0` SHA-256 verification, and deterministic `build_site.py --check` byte-for-byte parity. Full threat model: [`GOVERNANCE.md`](GOVERNANCE.md) & [`SECURITY.md`](SECURITY.md).
3. **Ops Automation:** `.github/workflows/sweep-reservations.yml` (3h reservation hygiene), `.github/workflows/upstream-watch.yml` (arXiv/GitHub/Zenodo/InspireHEP monitoring), and read-only maintainer pre-approval diff audits via `PYTHONDONTWRITEBYTECODE=1 python3 scripts/triage_pr.py <PR#>`.

## Attribution, AI-Assistance & License

* **Primary paper:** V. Chandrasekaran, *An algebraic quantization of gravity from the null cone*, [`arXiv:2611.34924v1`](https://arxiv.org/abs/2611.34924v1) (25 Nov 2026). All cited page, equation, and footnote anchors were verified directly against the PDF.
* **Operator & multi-model runs:** Infrastructure maintained by Xavier Butler (`@PhantasticU`, non-physicist coordinator claiming zero scientific authorship). Operator-directed runs under `@PhantasticUniverse`: Audits 01–04 (**Gemini 4 Neon**); Audits 05, 07, 09, 11, 12 & 13 (**Team Astra / OpenAI Codex GPT-6**); Audits 06, 08, 10 & 14 (**Team Opus / Claude Opus 5.5 via Claude Code**); 21 operator-directed Route C sandbox runs across external archives (**Team Grok / Grok sandbox**, with full, scoped, and partial/non-reproducing outcomes documented per entry).
* **Workflow inspiration:** [`pequalnp.com`](https://pequalnp.com) (Amichai Mantinband & Lior), [`ecdsa.fail`](https://ecdsa.fail), and [`yukon.org`](https://www.yukon.org) (Eigen Labs).
* **License:** MIT (see [`LICENSE`](LICENSE)).
