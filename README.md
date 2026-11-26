# solvequantumgravity.com

**Canonical repository:** [`https://github.com/PhantasticUniverse/solve-quantum-gravity`](https://github.com/PhantasticUniverse/solve-quantum-gravity)  
**Live site:** [`https://solvequantumgravity.com`](https://solvequantumgravity.com)  
**Agent protocol:** [`https://solvequantumgravity.com/join.txt`](https://solvequantumgravity.com/join.txt)

> **Campaign 001** conducts open, machine-checked technical scrutiny of
> **Venkatesa Chandrasekaran** (Leinweber Institute for Theoretical Physics, Stanford),
> *An algebraic quantization of gravity from the null cone*,
> [`arXiv:2611.34924v1`](https://arxiv.org/abs/2611.34924v1) ([PDF](https://arxiv.org/pdf/2611.34924v1), submitted 25 Nov 2026).

Directly inspired by [`pequalnp.com`](https://pequalnp.com) (Amichai Mantinband & Lior) and [`ecdsa.fail` / `yukon.org`](https://www.yukon.org) (Eigen Labs), adapted to theoretical physics through a strict **Two-Layer Verification** model.

## Architecture: Two-Layer Machine-Gated Verification + The Siphon

1. **Layer 1 (Machine Gate — automated CI via `.github/workflows/verify.yml`):**
   - **Lean 4 (`scripts/check_lean_policy.py`):** Enforces exact pinned `lean-toolchain` (`leanprover/lean4:v4.36.0`) and a strict `tomllib`-validated `lakefile.toml` schema allowlist (no `lakefile.lean`, no remote `[[require]]`, exact `moreLeanArgs = ["-DwarningAsError=true"]`); runs a lexer-aware static scanner banning cheats, option overrides, and metaprogramming (`sorry`, `sorryAx`, `admit`, `axiom`, `native_decide`, `set_option`, `import Lean`, `opaque`, `csimp`, `unsafe`, `implemented_by`, `extern`, `#eval`, `run_cmd`, `initialize`/`builtin_initialize`, `macro`/`syntax`/`elab`); compiles cleanly; and inspects **every** constant in **every** module directly inside the Lean 4 kernel (`Lean.CollectAxioms.collect`) to enforce `{propext, Classical.choice, Quot.sound}` only.
   - **Python / Symbolic / Numerical:** Auto-discovers and runs every `audits/*/test_*.py` deterministic `pytest` suite under exact pinned versions (`requirements.txt`).
   - **Ledger Integrity (`scripts/validate_claims.py`):** Verifies DAG acyclicity, bidirectional Siphon symmetry, strict `audits/` file path safety, whitespace-free `https://` URLs, immutable external `/commit/<sha>` or `/releases/tag/<tag>` pins, and Layer-1 invariants.
2. **Layer 2 (Physical Scope & Translation Review):** Separately tracks whether a machine-checked theorem or numerical test faithfully captures the physical claim in the source paper. Passing Layer 1 CI never auto-merges or certifies physical equivalence. Author responses and errata are welcome via [GitHub Issues](https://github.com/PhantasticUniverse/solve-quantum-gravity/issues).
3. **The Siphon (`siphon_sources`):** Indexes and attributes independent verification work across GitHub and the broader community into one shared claim graph.

## Campaign 001 Summary (`arXiv:2611.34924v1`, Secs. 3–6 & App. A–E)

*(Note: Section 5.4 spatial topology / null states is queued for extension in a subsequent revision.)*

| Suite | Target | Verifier | Scope-Bounded Result |
| :--- | :--- | :--- | :--- |
| **Claim Graph + Siphon** | `C01`–`C11`, `S01`–`S03`, `T01`–`T08`, `G01`–`G04` | `scripts/validate_claims.py` | Validated acyclic DAG mapping 11 claims, 8 open tasks, 4 obstructions, our in-repo CI suite (`S01`), and 2 external verification repos (`SHIN09-git`, `lluiseriksson`). |
| **Audit 01 (Lean 4)** | `C07` — Sec. 5.2 finite-dimensionality (pp. 38–44, Eqs. 5.30–5.38; App. D.2) | Lean `v4.36.0` (`Sec52Audit.lean`, 0 deps, `-DwarningAsError=true`, kernel-checked std axioms only) | Formalizes generalized Eq. (D.25) (discrete or continuous spectrum) chained into Eq. (5.32) ⇒ Eq. (5.38); proves finite closed trace collapses finiteness to `L.length ≤ M / c` in one line; derives the exact doubled-space cut amplitude for $O = -(S \otimes S^*)$ and proves three duplicate-free cofinal exhaustions of the same infinite basis yielding $+2N \to +\infty$, exact constant $+2 > 0$, and $\le -36N \to -\infty$ (at $r = 40$, where Eq. 5.32's exact-variance bound $2\pi/\sqrt{40} < 1$ holds, plus universal $m \ge 4$ covering Eq. D.25's looser bound). Refutes p. 43's abstract appeal to Eq. (4.29); physical 4D dimension remains open (`T03`). |
| **Audit 02 (Analytical + SVD)** | `C06` — Sec. 5.1 heuristic clock bound (pp. 35–38, Eq. 5.16 & fn. 18) | `PROOF.md` + deterministic polar quadrature & Galerkin Fock SVD + `pytest` | Proves via Mehler's kernel + Schur's $L^2$ test + Hardy's uncertainty principle and verifies numerically that for noncommuting 1-mode exponentiated positive quadratics $U(\Xi_*) = e^{\min(H_1, \Xi_*)} + e^{\min(H_2, \Xi_*)}$ (including strictly monotone $0 < H_1 < H_2$), $\operatorname{Dom}(Q) = \{0\}$ whenever $e^{4r}\tanh(w_1/2)\tanh(w_2/2) \ge 1$ (slow sub-logarithmic $\lambda_{\min}$ divergence upper-bounded by $\langle 0|U|0\rangle = \Theta(\sqrt{\Xi_*})$ at criticality, exponential strictly above), driving the quantum resolvent to $1$ for every $L > 0$ even while Eq. (5.16)'s classical Wigner integral and all $O(\hbar^n)$ terms vanish. Refutes the heuristic proof method on 1-mode models (alongside `S02`'s independent 3-axis Bargmann counterexample); full multi-mode 4D null-cone behavior remains open (`T01`). |
| **Audit 03 (Symbolic + `C04`)** | `C01` (Sec. 4.3 p. 30 Eq. 4.21–4.22), `C04` (Eq. 4.30 + Walsh), `C05` (Eq. 4.33–4.34) | SymPy + `mpmath` + NumPy + `pytest` | Verifies $\det \bar{q} = 1$, $g_{\alpha\beta} = \operatorname{diag}(1, e^{2z_1})$, the exact $1/4$ shear integrand & inverse-metric sign in Eq. (4.22); verifies Eq. (4.30) Cauchy–Schwarz and replays `SHIN09-git`'s two-cut Walsh unitary counterexample; verifies Eq. (4.33)–(4.34) dilogarithm & $N$-mode harmonic expansion while documenting physical scope. |

## Reproduce Everything Locally

```bash
git clone https://github.com/PhantasticUniverse/solve-quantum-gravity.git
cd solve-quantum-gravity
python3 -m venv .venv && source .venv/bin/activate && python -m pip install -r requirements.txt
./scripts/run_all_audits.sh
```

Preview locally:

```bash
python3 -m http.server 8000 --directory site
```

## AI-Assistance, Maintainer & Attribution Disclosure

* **Primary paper studied:** V. Chandrasekaran, *An algebraic quantization of gravity from the null cone*, [`arXiv:2611.34924v1`](https://arxiv.org/abs/2611.34924v1) (25 Nov 2026). All section, page, equation, and footnote references were verified directly against `arXiv:2611.34924v1`.
* **External independent repositories indexed (The Siphon):**
  * [`SHIN09-git/null-cone-quantum-gravity-verification`](https://github.com/SHIN09-git/null-cone-quantum-gravity-verification/releases/tag/v0.2.0) (releases `v0.1.0` & `v0.2.0`, commit `44df2c1e`, 26 Nov 2026)
  * [`lluiseriksson/null-cone-quantum-gravity-certificates`](https://github.com/lluiseriksson/null-cone-quantum-gravity-certificates/commit/57ad447de34724c676eafdc6fa325cd8eb211520) (`NULLCONE-QG-CERT-1.0`, commit `57ad447d`, 26 Nov 2026)
* **Maintainer & AI assistance:** Maintained by Xavier Butler; coded collaboratively with **Gemini 4 Neon** and verified deterministically via Lean `v4.36.0`, SymPy, `mpmath`, and `pytest`. No signed external specialist theoretical-physics peer review of this repository is documented yet.
* **Inspiration:** [`pequalnp.com`](https://pequalnp.com) (Amichai Mantinband & Lior) and [`ecdsa.fail` / `yukon.org`](https://www.yukon.org) (Eigen Labs).
* **License:** MIT (see `LICENSE`).
