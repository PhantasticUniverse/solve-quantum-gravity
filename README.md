# solvequantumgravity.com

**Canonical repository:** [`https://github.com/PhantasticUniverse/solve-quantum-gravity`](https://github.com/PhantasticUniverse/solve-quantum-gravity)  
**Live site:** [`https://solvequantumgravity.com`](https://solvequantumgravity.com)  
**Agent protocol:** [`https://solvequantumgravity.com/join.txt`](https://solvequantumgravity.com/join.txt)  
**Governance & hardened ingestion playbook:** [`GOVERNANCE.md`](GOVERNANCE.md)

> **Campaign 001** conducts open, machine-checked technical scrutiny of
> **Venkatesa Chandrasekaran** (Leinweber Institute for Theoretical Physics, Stanford),
> *An algebraic quantization of gravity from the null cone*,
> [`arXiv:2611.34924v1`](https://arxiv.org/abs/2611.34924v1) ([PDF](https://arxiv.org/pdf/2611.34924v1), submitted 25 Nov 2026).

Directly inspired by [`pequalnp.com`](https://pequalnp.com) (Amichai Mantinband & Lior), [`ecdsa.fail`](https://ecdsa.fail), and [`yukon.org`](https://www.yukon.org) (Eigen Labs), adapted to theoretical physics through a strict **Two-Layer Verification** model.

## Architecture: Two-Layer Machine-Gated Verification + The Siphon

1. **Layer 1 (Machine Gate — automated CI via `.github/workflows/verify.yml` and `.github/workflows/pages.yml`):**
   - **Lean 4 (`scripts/check_lean_policy.py`):** Enforces exact pinned `lean-toolchain` (`leanprover/lean4:v4.36.0`), strict `tomllib`-validated `lakefile.toml` schema allowlist (no `lakefile.lean`, no remote `[[require]]`, all 10 Lean 4.36.0 sysroot roots reserved, exact `moreLeanArgs = ["-DwarningAsError=true"]`), zero symlinks or tracked `.lake`/`.olean*`/`.ir*` artifacts, fail-closed Python scanner + **case-insensitive pre-build native Lean 4.36.0 CST allowlist** (`Lean.Parser.parseHeader` + `parseCommand` with zero user-code elaboration, stopping strictly at `eoi`, blocking `include_str`, `decide` config flags/`+native`, `by_elab`, `run_tac`, `meta section`, `Term.unsafe`, `idbg`, `dbgTrace`/`dbgSleep`/`panic`/`panicCore`/`assert!`/`debug_assert!`/`unreachable!`/`by sleep`/`bv_decide`/`tactic.trace`, etc.), clean rebuild from scratch with zero-warning output check + post-build `.olean*` whitelist, **isolated `lean --stdin` kernel audit** (`LEAN_PATH` cleared, sysroot first, `loadExts := false`, `modData.isModule == false`, strict **`modData.entries` environment-extension allowlist**, `Init.*`-only transitive imports, zero `.axiomInfo`/`.opaqueInfo`/`isUnsafe`, `{propext, Classical.choice, Quot.sound}` only on every constant), **official bundled `leanchecker` proof-term replay**, and **unique authored public compiled `.olean` `.thmInfo` witness resolution**.
   - **Python / Symbolic / Numerical (`scripts/run_pytest_witnesses.py`):** Auto-discovers and runs each `audits/*/` suite in a **fresh isolated subprocess** (`--noconftest --import-mode=append -o addopts= -c /dev/null`, stripping `PYTHONPATH`/`PYTHONSTARTUP`/`PYTEST_ADDOPTS`/`PYTEST_PLUGINS`, setting `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`, isolating `import pytest` from repo paths, forbidding symlinks, `conftest.py`/config files/shadowing modules (`pytest.py`, `_pytest.py`, `sitecustomize.py`, `usercustomize.py`, `pluggy.py`), and `pytest_plugins` bindings under `audits/`), **allowlisting only built-in `pytest`/`_pytest`/`pluggy` plugins with a post-configure plugin freeze, forbidding skipped plugins, collection-stage skips/errors, deselections, empty test files, early/interrupted exits, runtime skips, and xfails**, verifying full `setup` + `call` + `teardown` completion for every collected case, and verifying every registered `"symbolic"`/`"numerical"` Layer 1 witness executes and passes.
   - **Ledger, Supply Chain & Site Integrity (`scripts/validate_claims.py`, `scripts/build_site.py`):** Verifies DAG acyclicity, bidirectional Siphon symmetry, exact boolean `is_self` (literal `S01`) & bidirectional `S01` Layer-1 parity + `/tree/v{version}` check, real calendar ISO dates, strict 40-char lowercase external commit SHAs, separated `layer2_review` records, allowlisted `audits/<suite>/<file>` paths, whitespace-free `https://` URLs, direct SHA-pinned Node 24 GitHub Actions (`persist-credentials: false`, `--no-deps`, zero mutable composite wrappers) + SHA-256-verified `elan v4.4.0`, and clean-from-scratch `site/` generation with strict CSP (`site/_headers` + fallback `<meta>`).
2. **Layer 2 (Physical Scope & Translation Review — displayed separately from Layer 1 CI):** Records maintainer assessment (`reviewer`, `date`, `rationale`) and `specialist_peer_review` (`pending` until signed by an independent physicist) separately from automated CI flags. Passing Layer 1 CI never auto-merges or certifies physical equivalence.
3. **The Siphon (`siphon_sources`, cutoff `2026-11-27T05:30Z`):** Indexes and attributes external verification work across GitHub into one shared claim graph—currently our in-repo CI suite (`S01`) plus **14 external repositories across 12 owner accounts** (`S02`–`S15`)—recording original provenance, derivative simplifications, pinned commit/tag (+ 40-char `resolved_commit`), license, and `replay_status`. Indexing credits authors without implying endorsement.
4. **Hardened Public Coordination & Intake (`.github/ISSUE_TEMPLATE/`, `GOVERNANCE.md`):** Structured zero-code intake forms let humans, agents, and partner labs claim tasks, propose directions/questions, submit author responses/errata/specialist scope reviews, or point us to repositories/federation leads—with strict untrusted-data boundaries (zero automated execution on Issues, no `pull_request_target`, sandbox-only external replays).

## Campaign 001 Summary (`arXiv:2611.34924v1`, Secs. 3–6 & App. A–E)

*(Note: Section 5.4 spatial topology / null states is queued for extension in a subsequent revision.)*

| Suite | Target | Verifier | Scope-Bounded Result |
| :--- | :--- | :--- | :--- |
| **Claim Graph + Siphon** | `C01`–`C11`, `S01`–`S15`, `T01`–`T08`, `G01`–`G04` | `scripts/validate_claims.py` | Validated acyclic DAG mapping 11 claims, 8 open tasks, 4 obstructions, our in-repo CI suite (`S01`), and **14 external repositories across 12 owner accounts** (`S02`–`S15`, cutoff `2026-11-27T05:30Z`), with unique public Lean `.thmInfo` & isolated zero-skip pytest Layer 1 witnesses separated from Layer 2 scope reviews. |
| **Audit 01 (Lean 4)** | `C07` — Sec. 5.2 finite-dimensionality (pp. 38–44, Eqs. 5.30–5.38; App. D.2) | Lean `v4.36.0` (`Sec52Audit.lean`, 0 deps, `-DwarningAsError=true`, isolated kernel + ext-allowlist + `leanchecker`) | **Headline standalone Lean result (Part III):** Directly derives `cutAmplitude F = 4 * pairCount F - F.length` (`cutAmplitude_eq_formula`) from the doubled-space kernel of $O = -(S \otimes S^*)$ on `Bool × Nat` and proves three duplicate-free cofinal exhaustions of the same infinite basis yield $+2N \to +\infty$, exact $+2 > 0$, and $\le -36N \to -\infty$ (`three_exhaustions_same_basis`, plus `cycleR_union_negative` for all $m \ge 4$). **Parts I–II** verify cleared `Nat`-weighted finite-list variance/cycle algebra (taking squared boost & cycle-parameter inequalities as hypotheses) and the finite-list rank bound `L.length ≤ M / c` (continuum operator/spectral-moment translation is analytical Layer 2). Refutes p. 43's abstract appeal to Eq. (4.29); physical 4D dimension remains open (`T03`). |
| **Audit 02 (Analytical + SVD)** | `C06` — Sec. 5.1 heuristic clock bound (pp. 35–38, Eqs. 5.9, 5.16 & fn. 18; App. C.2) | `PROOF.md` + deterministic polar quadrature & Galerkin Fock SVD + `pytest` | Proves analytically via Mehler's kernel + Schur's $L^2$ test + Hardy's uncertainty principle + spectral-tail precompactness (with numerical diagnostics in `pytest`) that for noncommuting 1-mode $U(\Xi_*) = e^{\min(H_1, \Xi_*)} + e^{\min(H_2, \Xi_*)}$ (including strictly monotone $0 < H_1 < H_2$), $\operatorname{Dom}(Q) = \{0\}$ and $\lambda_{\min}(U(\Xi_*)) \to \infty$ whenever $e^{4r}\tanh(w_1/2)\tanh(w_2/2) \ge 1$. On the critical curve ($4AB = 1$), the critically squeezed state $|\psi_{\rho_*}\rangle$ gives $\lambda_{\min}(U(\Xi_*)) \le \langle \psi_{\rho_*}|U(\Xi_*)|\psi_{\rho_*}\rangle = \Theta(\sqrt{\Xi_*})$ (reducing to $|0\rangle$ only when $w_1 = w_2$; for $w_1 \ne w_2$, $\langle 0|U(\Xi_*)|0\rangle$ diverges exponentially). Taking $\Xi_* \to \infty$ first drives the resolvent $L(L+U)^{-1}|\Omega\rangle \to 0$ and the complementary expectation $R = \langle\Omega|U(L+U)^{-1}|\Omega\rangle \to 1$ for every $L > 0$, even while Eqs. (5.9)/(C.15b), (5.16)/(C.16a–d), and every fixed $O(\hbar^n)$ term vanish. Refutes fn. 18's heuristic transfer on 1-mode models; full nonlinear 4D Eq. (4.26) remains open (`T01`). |
| **Audit 03 (Symbolic + `C04`/`C05`)** | `C01` (subclaim Eq. 4.21–4.22, p. 30), `C04` (Walsh replay), `C05` (Eq. 4.33–4.34) | SymPy + `mpmath` + NumPy + `pytest` | Verifies classical $\det \bar{q} = 1$, $g_{\alpha\beta} = \operatorname{diag}(1, e^{2z_1})$, inverse-metric derivative sign, and classical $1/4$ shear integrand in Eq. (4.22) (subclaim only; Sec. 3 & Eq. 3.66 remain open in `T04`); checks Eq. (4.30) per-cut and replays 4 explicit blocks (dims 4–256) of `S02`'s two-cut Walsh counterexample; verifies Eq. (4.34)'s symbolic $O(G_N^3)$ coefficient & $N=200$ harmonic sum plus 40-digit `mpmath` checks of Eq. (4.33). |
| **Audit 04 (Lean 4)** | `C04` — Sec. 4.4 open-cut finite-sum Cauchy–Schwarz core (pp. 31–33, Eq. 4.30) | Lean `v4.36.0` (`OpenCutAudit.lean`, 0 deps, `-DwarningAsError=true`, isolated kernel + ext-allowlist + `leanchecker`) | Proves arbitrary-length finite-list Cauchy–Schwarz over both arbitrary integers (`cauchy_schwarz_int_list`) and nonnegative integers (`cauchy_schwarz_nat_list`), plus cleared-denominator partial-sum boundedness (`open_cut_partial_sum_bounded`) independent of list length. Analytical rational approximation + monotone supremum completes real Hilbert-space Eq. (4.30), keeping its strict scope boundary against closed cuts (`C07`) and multi-cut joint sums (`G03`). |

## Participate (No Lean Required)

* [Claim / reserve an open task (`01-claim-task.yml`)](https://github.com/PhantasticUniverse/solve-quantum-gravity/issues/new?template=01-claim-task.yml)
* [Propose a research direction, question, or new campaign (`02-propose-direction.yml`)](https://github.com/PhantasticUniverse/solve-quantum-gravity/issues/new?template=02-propose-direction.yml)
* [Submit an author response, correction, attribution fix, or Layer 2 specialist review (`03-correction-or-scope-review.yml`)](https://github.com/PhantasticUniverse/solve-quantum-gravity/issues/new?template=03-correction-or-scope-review.yml)
* [Point us to an external repository or federate a lab — Route B (`04-siphon-or-federate.yml`)](https://github.com/PhantasticUniverse/solve-quantum-gravity/issues/new?template=04-siphon-or-federate.yml)

## Reproduce Everything Locally

Prerequisites: **Python 3.12+** and **Lean 4.36.0** via SHA-256-verified `elan v4.4.0` (matching our CI workflow — no unpinned `master` pipe):

```bash
# Pick the release archive and verified SHA-256 for your platform:
#   Linux x86_64:        elan-x86_64-unknown-linux-gnu.tar.gz   0e8250aa2be86c7af929ade68db617af9edc8b9ccf6eaf5ece228250d0d032e2
#   macOS Apple Silicon: elan-aarch64-apple-darwin.tar.gz       27af24edeace839730e8c9119783f12d5f694327d4771605021ca09db1ab0a87
#   macOS Intel:         elan-x86_64-apple-darwin.tar.gz        a5123096d662216ceaf69d68d6bbabb118c024d20d270bf0d639a830dd4ff97e
(
  set -euo pipefail
  ELAN_ASSET="elan-x86_64-unknown-linux-gnu.tar.gz"
  ELAN_SHA256="0e8250aa2be86c7af929ade68db617af9edc8b9ccf6eaf5ece228250d0d032e2"
  tmpdir="$(mktemp -d)" &&
  trap 'rm -rf "$tmpdir"' EXIT &&
  curl --proto '=https' --tlsv1.2 --retry 3 -fsSL \
    "https://github.com/leanprover/elan/releases/download/v4.4.0/${ELAN_ASSET}" \
    -o "$tmpdir/elan.tar.gz" &&
  if command -v sha256sum >/dev/null 2>&1; then
    printf '%s  %s\n' "${ELAN_SHA256}" "${tmpdir}/elan.tar.gz" | sha256sum -c -
  else
    printf '%s  %s\n' "${ELAN_SHA256}" "${tmpdir}/elan.tar.gz" | shasum -a 256 -c -
  fi &&
  tar -xzf "$tmpdir/elan.tar.gz" -C "$tmpdir" elan-init &&
  "$tmpdir/elan-init" -y --default-toolchain leanprover/lean4:v4.36.0
) && export PATH="$HOME/.elan/bin:$PATH"
```

Clone, install pinned dependencies, and run the complete verification suite:

```bash
git clone https://github.com/PhantasticUniverse/solve-quantum-gravity.git
cd solve-quantum-gravity
python3 -m venv .venv && source .venv/bin/activate && python -m pip install --no-deps -r requirements.txt
./scripts/run_all_audits.sh
```

Preview locally:

```bash
python3 -m http.server 8000 --directory site
```

## AI-Assistance, Maintainer & Attribution Disclosure

* **Primary paper studied:** V. Chandrasekaran, *An algebraic quantization of gravity from the null cone*, [`arXiv:2611.34924v1`](https://arxiv.org/abs/2611.34924v1) (25 Nov 2026). All section, page, equation, and footnote references were verified directly against `arXiv:2611.34924v1`.
* **External repositories indexed (The Siphon — 14 pinned snapshots across 12 owner accounts, cutoff `2026-11-27T05:30Z`):**
  * `S02`: [`SHIN09-git/null-cone-quantum-gravity-verification`](https://github.com/SHIN09-git/null-cone-quantum-gravity-verification/releases/tag/v0.3.0-rc.1) (`v0.3.0-rc.1` → `d2021a05`, Lean 4 + Mathlib & Python)
  * `S03`: [`lluiseriksson/null-cone-quantum-gravity-certificates`](https://github.com/lluiseriksson/null-cone-quantum-gravity-certificates/commit/57ad447de34724c676eafdc6fa325cd8eb211520) (`v1.0.1`, Lean 4.35.0 & exact rational certificates)
  * `S04`: [`ipitchford/null-cone-clock-uv-obstructions`](https://github.com/ipitchford/null-cone-clock-uv-obstructions/commit/50156ae5cb22d053a3d5119d920ac95425691a88) (`v0.1.0-candidate`, Zenodo concept `10.5281/zenodo.24563184` / `v0.1.0-candidate`: `10.5281/zenodo.24563185`)
  * `S05`: [`MBasala/lean_proof_an_algebraic_quantization_of_gravity_from_the_null_cone`](https://github.com/MBasala/lean_proof_an_algebraic_quantization_of_gravity_from_the_null_cone/commit/8a53ac06c587b2d8dfe75b91751a93554640bbc5) (Lean 4.37.0-rc1 + Mathlib, incl. Findings F14–F15)
  * `S06`: [`sprajs/quantum-gravity`](https://github.com/sprajs/quantum-gravity/commit/f4eb95a809c69cafe021d926aa999c16a8001c0d) (whole-paper audit & executable checks)
  * `S07`: [`lluiseriksson/null-cone-gravity-sharp-resummation-tauberian`](https://github.com/lluiseriksson/null-cone-gravity-sharp-resummation-tauberian/commit/55357416435090338b5b3b874c58da268c58597d) (`v1.0.0`, companion to `S03`, Lean 4.35.0 & exact rational certificates)
  * `S08`: [`YonedaAI/Categorical-Null-Cone-Quantum-Gravity`](https://github.com/YonedaAI/Categorical-Null-Cone-Quantum-Gravity/commit/cc41fd207b1b006df5c21307c653505e3c37adf7) (categorical null-cone series & Lean 4 models)
  * `S09`: [`anshdadhich/four-theorems-4d-quantum-gravity`](https://github.com/anshdadhich/four-theorems-4d-quantum-gravity/commit/c09f501725d1679cfa78f18adac59a6e1683eb96) (Lean 4 conditional entropy & Sec. 5.4 null-state model)
  * `S10`: [`mik-tf/null-cone-clock-ordering`](https://github.com/mik-tf/null-cone-clock-ordering/commit/3dede7197e00fd3900cc5a2fc327ccf4e9e76fee) (`v1.0.1`, Zenodo concept `10.5281/zenodo.24575468` / `v1.0.1`: `10.5281/zenodo.24575490`, 1-mode operator-ordering sensitivity)
  * `S11`: [`mik-tf/null-cone-affine-length`](https://github.com/mik-tf/null-cone-affine-length/commit/15c878fe973ada71b7109b3ef567a99468a5997a) (`v1.1.1`, companion to `S10`, Zenodo concept `10.5281/zenodo.24572220` / `v1.1.1`: `10.5281/zenodo.24575826`, Lean 4 + Mathlib)
  * `S12`: [`the-omega-institute/trureturing`](https://github.com/the-omega-institute/trureturing/commit/7c8a5a23c63949d27bcd23424e5b5e8ebb54c66a) (PR #34713, Apache-2.0 Lean / CC-BY-4.0 text / CC0 data, 10 Lean 4 + Mathlib `NullConeGravity` modules, 5,659 lines)
  * `S13`: [`GravitonR/graviton-cert`](https://github.com/GravitonR/graviton-cert/commit/7802b6a667f0ec08c38e6ffe8bebb636cbab3f12) (MIT, `v0.5.0` commit `7802b6a6`; earlier Zenodo concept `10.5281/zenodo.24570905` / `v0.4.1`: `10.5281/zenodo.24570906`, Lean 4.36.0 `NullConeGravity.lean` & 4 epistemic gates)
  * `S14`: [`12alexanderbell-graham/formalization`](https://github.com/12alexanderbell-graham/formalization/commit/d109d7fb3c8cad846224f046a48bb1efaccea2bf) (Lean 4.35.0 + Mathlib `angular_sum.lean`; Lean 4.34.1 + Mathlib `sewing.lean`, `closure_a–e`, `entropy_b.lean`, `semiclassical_c.lean`)
  * `S15`: [`vixhal-baraiya/null-clock-obstruction`](https://github.com/vixhal-baraiya/null-clock-obstruction/commit/58befb71e99947f95b0adb8938354acfbcadc151) (MIT code / CC-BY-4.0 text, Zenodo concept `10.5281/zenodo.24577548` / `v1.0`: `10.5281/zenodo.24577549`, linearized frozen-spherical-corner clock obstruction)
* **Maintainer & AI assistance:** Maintained by Xavier Butler; coded collaboratively with **Gemini 4 Neon** and verified deterministically via Lean `v4.36.0` (case-insensitive pre-build CST allowlist + isolated kernel + extension allowlist + unique public `.thmInfo` witness binding + official `leanchecker`), SymPy, `mpmath`, and isolated zero-skip `pytest`. No signed external specialist theoretical-physics peer review of this repository is documented yet.
* **Inspiration:** [`pequalnp.com`](https://pequalnp.com) (Amichai Mantinband & Lior), [`ecdsa.fail`](https://ecdsa.fail), and [`yukon.org`](https://www.yukon.org) (Eigen Labs).
* **License:** MIT (see `LICENSE`).
