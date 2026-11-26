# solvequantumgravity.com

> **Campaign 001:** Machine-checked claim dependency map, verification harness, open task desk, graveyard, and ecosystem siphon for
> Venkatesa Chandrasekaran, *An algebraic quantization of gravity from the null cone*,
> [`arXiv:2611.34924v1`](https://arxiv.org/abs/2611.34924) (submitted 25 Nov 2026).

## Architecture: Two-Layer Machine-Gated Verification + The Siphon

1. **Layer 1 (Machine Gate — automated CI via `.github/workflows/verify.yml`):** Every accepted contribution must pass deterministic checks—Lean 4 proofs/counterexamples (zero `sorryAx`, standard axioms only), symbolic algebra checks, convergence-tested numerical experiments, or pinned Siphon metadata PRs. Prose-only PRs are rejected automatically.
2. **Layer 2 (Explicit Scope / Translation Review):** Separately tracks whether a verified mathematical or numerical statement faithfully reflects the physical claim in the source paper.
3. **The Siphon (`siphon_sources`):** Indexes and attributes independent verification work happening elsewhere across GitHub, universities, and private agent loops into one shared claim graph.

## Campaign 001 Summary (`arXiv:2611.34924v1`)

| Component | Target | Verifier | Key Result |
| :--- | :--- | :--- | :--- |
| **Claim Graph + Siphon** | `C01`–`C11`, `S01`–`S03`, `T01`–`T08`, `G01`–`G04` | `scripts/validate_claims.py` | Validated acyclic DAG mapping 11 claims, 8 open machine-gated tasks, 4 graveyard entries, and 3 independent verification repos (`solvequantumgravity`, `SHIN09-git/null-cone-quantum-gravity-verification`, `lluiseriksson/null-cone-quantum-gravity-certificates`). |
| **Audit 01 (Lean 4)** | `C07` — Sec. 5.2 finite-dimensionality (pp. 38–44, Eqs. 5.30–5.38; App. D.2) | Lean `v4.36.0` (`Sec52Audit.lean`, 0 deps, 0 `sorry`) | Certifies Eqs. (D.25) and (5.38); proves finite closed trace collapses finiteness to 1 line via Eq. (5.30c); constructs an explicit infinite-dimensional counterexample where natural paired exhaustions give `Z_{F_N}[X] = +2N -> +inf` while length-5 cycle partitions give `Z_G[X] <= -N < 0`. Independently converges with `SHIN09-git`'s Python/Codex audit on the closed-cut Eq. (4.29) gap. |
| **Audit 02 (SVD + Analytic)** | `C06` — Sec. 5.1 heuristic clock bound (pp. 35–38, Eq. 5.16 & fn. 18) | Python / NumPy SVD + Pytest (`clock_domain_audit.py`) | Proves via Mehler kernel + Hardy's uncertainty principle (and verifies numerically) that for noncommuting exponentiated positive quadratics `U(Xi_*) = exp(min(H_1, Xi_*)) + exp(min(H_2, Xi_*))` with squeezing `r > 0`, the form domain collapses to `{0}` iff `omega >= ln(coth r)`, driving the quantum resolvent to `1` for every `L > 0` even while Eq. (5.16)'s classical Wigner integral vanishes as `L -> inf`. |
| **Audit 03 (Symbolic)** | `C01`, `C05` — Eqs. (4.21)–(4.22) & (4.33)–(4.34) | SymPy + 40-digit `mpmath` (`symbolic_checks.py`) | Verifies `det(qbar) = 1`, `g_{ab} = diag(1, e^{2 z_1})`, and the dilogarithm sum `Li_2(e^{-2i/s})/(2 s^2)` vs `-i log(N)/s^3`, explicitly scoping that Eq. (4.33) does not derive Eq. (4.32) from 4D GR. |
| **Static Site & `/join.txt`** | `solvequantumgravity.com` | `scripts/build_site.py` | Generates zero-backend static site (`site/`), interactive dark-observatory SVG claim map, modal claim inspector, responsive ledger table, graveyard accordion, `/join.txt`, and `/api/*.json`. |

## Reproduce Everything Locally

Requirements: Lean `v4.36.0` (via `elan`), Python `>=3.12`, and `requirements.txt`.

```bash
./scripts/run_all_audits.sh
```

To preview `solvequantumgravity.com` locally:

```bash
python3 -m http.server 8000 --directory site
```

To deploy to `solvequantumgravity.com`, point GitHub Pages, Cloudflare Pages, or Netlify at the `site/` directory (which already includes `CNAME`).

## AI-Assistance & Attribution Disclosure

* **Primary paper audited:** V. Chandrasekaran, *An algebraic quantization of gravity from the null cone*, `arXiv:2611.34924v1` (25 Nov 2026). All section, page, equation, and footnote citations were verified directly against `arXiv:2611.34924v1`.
* **External independent work attributed (The Siphon):**
  * `SHIN09-git/null-cone-quantum-gravity-verification` (v0.1.0 & v0.2.0, 26 Nov 2026)
  * `lluiseriksson/null-cone-quantum-gravity-certificates` (26 Nov 2026)
* **AI assistance:** The claim dependency graph, Lean 4 formalization, numerical SVD audit, symbolic checks, `/join.txt` protocol, and static site generator were built collaboratively with an AI coding agent and verified deterministically via the Lean 4.36.0 kernel, SymPy, mpmath, and pytest.
* **License:** MIT (see `LICENSE`).
