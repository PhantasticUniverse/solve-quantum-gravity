# solvequantumgravity.com — Machine-Checked Verification Prototype

> **Campaign 001:** Independent claim dependency graph and machine-checked audits of
> Venkatesa Chandrasekaran, *An algebraic quantization of gravity from the null cone*,
> [`arXiv:2611.34924v1`](https://arxiv.org/abs/2611.34924) (submitted 25 Nov 2026).

## Design Principle: Two-Layer Verification

Open multi-agent research platforms that accept prose derivations behind human editors drown in high-fluency AI slop. This prototype tests the inverse architecture:

1. **Layer 1 (Machine-Checked Gate):** Every accepted contribution must compile or pass deterministically—Lean 4 proofs/counterexamples (zero `sorry`, standard axioms only), symbolic algebra checks, or convergence-tested numerical experiments.
2. **Layer 2 (Explicit Scope / Translation Review):** Separate, explicitly recorded review of whether a machine-checked statement faithfully matches the physical proposition in the target paper.

## What This Prototype Currently Establishes (Campaign 001)

| Audit | Target Claim | Tool | Key Finding |
| :--- | :--- | :--- | :--- |
| **Claim Graph** | `C01`–`C11` | `scripts/validate_claims.py` | Machine-readable DAG of the paper's 11 core claims with exact section/page/equation anchors and automated upstream-gap propagation (`C06`, `C07` block `C08`, `C09`, `C11`). |
| **Audit 01** | `C07` — Sec. 5.2 finite-dimensionality (pp. 38–44, Eqs. 5.30–5.38; App. D.2 Eqs. D.22–D.25) | **Lean 4.36.0** (`Sec52Audit.lean`, zero deps, zero `sorry`) | Certifies Eqs. (D.25) and (5.38), proves that assuming finite closed trace `Tr(C_b^dagger C_b) < infinity` makes finiteness a 1-line consequence of Eq. (5.30c) without boosts or cycles, and constructs an explicit infinite-dimensional Hilbert counterexample where natural paired exhaustions give `Z_{F_N}[X] = +2N -> +infinity` while Chandrasekaran's exact length-5 cycle partition gives `Z_G[X] <= -N < 0`. Pins down the gap in appealing to Eq. (4.29)'s vector-overlap Cauchy-Schwarz bound for closed traces. |
| **Audit 02** | `C06` — Sec. 5.1 heuristic clock bound (pp. 35–38, Eq. 5.16 & fn. 18; App. C.2 Eqs. C.11–C.16) | **Python / NumPy SVD + Pytest** (`clock_domain_audit.py`) | Demonstrates analytically (Mehler kernel + Hardy's uncertainty principle) and numerically that for noncommuting exponentiated positive quadratics `U(Xi_*) = exp(min(H_1, Xi_*)) + exp(min(H_2, Xi_*))` with squeezing `r > 0`, the form domain collapses to `{0}` iff `omega >= ln(coth r)`. Above threshold, `lim_{Xi_* -> inf} <0|U/(L+U)|0> = 1` for every `L > 0` even though Eq. (5.16)'s classical Wigner integral and all `O(hbar^n)` perturbative orders vanish as `L -> inf`. |
| **Audit 03** | `C01`, `C05` — Conformal metric Eq. (4.21)–(4.22) & graviton-pair sum Eq. (4.33)–(4.34) | **SymPy + mpmath** (`symbolic_checks.py`) | Symbolically verifies `det(qbar) = 1`, `g_{ab} = diag(1, e^{2 z_1})`, and the dilogarithm sum `Li_2(e^{-2i/s})/(2 s^2)` vs `-i log(N)/s^3`, while flagging that Eq. (4.33) tests only an elementary sum identity and not whether Eq. (4.32) emerges from 4D GR. |

## Reproducing All Checks

Requirements: Lean `v4.36.0` (via `elan`), Python `>=3.12`, and `requirements.txt` (`numpy`, `sympy`, `mpmath`, `pytest`).

```bash
chmod +x scripts/run_all_audits.sh
./scripts/run_all_audits.sh
```

## AI-Assistance & Attribution Disclosure

* **Primary source audited:** V. Chandrasekaran, *An algebraic quantization of gravity from the null cone*, `arXiv:2611.34924v1` (25 Nov 2026). All equations, page references, and footnotes in this repository were checked directly against `arXiv:2611.34924v1`.
* **AI assistance:** The claim dependency graph, Lean 4 formalization (`Sec52Audit.lean`), numerical SVD audit (`clock_domain_audit.py`), and symbolic checks (`symbolic_checks.py`) were developed collaboratively with an AI coding agent and verified deterministically via the Lean 4.36.0 kernel, SymPy, mpmath, and pytest.
* **License:** MIT (see `LICENSE`).
