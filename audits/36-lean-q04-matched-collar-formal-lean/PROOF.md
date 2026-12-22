# Audit 36 (Lean 4). Indicial limit-circle windows, matched-collar heat-kernel bookkeeping, completed-square identity, and first-order replica flatness sum rule

*Timestamp: `2026-12-22T14:25Z` · Target campaign: Campaign 001 (`arXiv:2611.34924v5`) · Scope: `C09` / `T07`.*

The Lean `4.36.0` package uses core `Init` libraries only (zero Mathlib, zero external dependencies, zero custom axioms). All **71** authored public theorems (`37 + 26 + 8`) compile with `-DwarningAsError=true`; **41** key theorems are registered as Layer 1 witnesses in `audit.json`.

**Scope separation (modeled on `arXiv:2612.30255`, App. F).** Lean certifies exact rational algebra, order classifications, and conditional implications over the structures defined in these files. Continuum PDE/spectral realization — including self-adjoint Friedrichs/Krein domain convergence, asymptotic collar matching, regulator-level equivalence between an unsmeared area Hessian and a smooth collar potential, full BRST domain preservation beyond Ch.A, warped 4D Schwarzschild ghost tip contributions (`R[q]` / `R_{0101}`), edge/embedding determinants, finite-angle `O((n - 1)^2)` behavior, full warped 4D spectral lower bounds, and ensemble/measure identification with Sen's mixed-ensemble path integral — remains an external analytic obligation.

---

## 1. `IndicialLimitCircle.lean` (37 public theorems)

Exact rational analysis on `Rat` (`Init.Data.Rat.Lemmas`, `Init.Grind.Ordered.Rat`) of conical indicial indices $\nu_{k,s}(\alpha) = |k/\alpha - s|$:

- **General Weyl limit-circle window & integer covers (`indicialNu_neg_helicity`, `limit_circle_iff_cleared`, `limit_circle_iff_both_l2_normalizable`, `limit_circle_iff_not_limit_point`, `limit_circle_replica_integer_iff`, `replica_limit_circle_mode_count`):** For $\alpha > 0$, $\nu_{k,s}(\alpha) < 1 \iff (s-1)\alpha < k < (s+1)\alpha$, equivalently both indicial branches $r^{\pm\mu}$ lie in $L^2(r\,dr)$; on every integer cover $\alpha = n \ge 1$, exactly $2n - 1$ azimuthal modes are limit-circle.
- **Spin-by-spin classification (`limit_circle_s0_*`, `limit_circle_s1_*`, `limit_circle_s2_*`):** Complete `s = 0, 1, 2` classification across orbifolds ($0 < \alpha < 1$), smooth space ($\alpha = 1$), and integer replica covers ($n \ge 2$).
- **Fursaev–Miele dipole threshold (`dipole_limit_circle_global_iff`, `dipole_limit_circle_orbifold_iff`, `fmDipoleL2Exponent_eq_l2ExponentPlus`, `fm_dipole_l2_normalizable_iff`, `fm_dipole_fails_ge_one`, `fm_dipole_l2_replica_le_neg_two`):** The formal $(s = 2, k = 1)$ dipole indicial branch is limit-circle iff $1/3 < \alpha < 1$ and $L^2$-normalizable iff $\alpha < 1$. For $\alpha \ge 1$ it sits in the Weyl limit-point regime with exponent $\le -1$ (note: at the smooth endpoint $\alpha = 1$ the physical Fursaev–Miele dipole tensor vanishes identically per Audit 29, whereas on replica covers $\alpha > 1$ it is strictly non-$L^2$ with exponent $\le -2$ for every integer $n \ge 2$).
- **SUSY $k = s$ windows & Krein/Friedrichs flip (`susy_s1_limit_circle_iff`, `susy_s1_replica_limit_circle`, `susy_s2_limit_circle_global_iff`, `susy_s2_limit_circle_orbifold_iff`, `susy_s2_replica_ge_two_limit_point`, `susy_s2_at_two_eq_one`, `susy_exponents_abs_eq_nu`, `susy_exponent_sign_flip_across_one`, `susy_extension_flip_across_one`):** Exact windows $\alpha > 1/2$ ($s = 1$) and $2/3 < \alpha < 2$ ($s = 2$, hitting $\nu_{2,2}(2) = 1$). Inside the window, $c = -s$ (de Donder ghost) flips from Krein ($\alpha < 1$) to Friedrichs ($\alpha > 1$), while $c = +s$ flips oppositely.
- **Rational analyticity of $a_1(\alpha)$ across $\alpha = 1$ (`susy_s1_plus_analytic_across_one`, `susy_s1_minus_analytic_across_one`, `susy_s2_plus_analytic_across_one`, `susy_s2_minus_analytic_across_one`):** Exact cusp cancellation turning Friedrichs/Krein-shifted piecewise rational branches into single smooth rational functions across $\alpha = 1$.
- **Interface & non-vacuity witnesses (`SusyCollarChannel`, `susyCollarChannel_selection_dichotomy`, `witness_extension_flips`):** Explicit witnesses for $s = 1, c = -1$ at $\alpha = 3/4, 2$ and $s = 2, c = +2$ at $\alpha = 3/4, 3/2$.
- **Krein-ghost Ch.D BRST domain obstruction (`krein_ghost_chD_non_l2_vs_friedrichs_l2`):** On the exact sharp cone $f(r) = \alpha r$ ($k = s = 1$, $\nu = (1 - \alpha)/\alpha > 0$), the Krein ghost mode $u_K = r^{-\nu}$ lies in the tip $L^2(r\,dr)$ domain **only inside the limit-circle window $1/2 < \alpha < 1$** (for $0 < \alpha \le 1/2$, $u_K$ is already non-$L^2$). For all $0 < \alpha < 1$ (in particular throughout $1/2 < \alpha < 1$), $u_K$ has vanishing Ch.A image ($A_{1,1} u_K = 0$) yet its cone-trace Ch.D image $2\operatorname{div}\xi = -B_{1,1} u_K = -2\nu r^{-\nu - 1}$ carries $L^2(r\,dr)$ integrand exponent $1 - 2/\alpha < -1$ (non-$L^2$ at the tip). By contrast, the Friedrichs ghost mode $u_F = r^{+\nu}$ has $B_{1,1} u_F = 0$ and Ch.A image $2\nu r^{\nu - 1}$ with exponent $2/\alpha - 3 > -1$ ($L^2$-normalizable). Exact helicity normalizations and full BRST domain compatibility $Q(D_{\mathrm{ghost}}) \subseteq D_{\mathrm{graviton}}$ across every channel remain open analytic obligations.

---

## 2. `CollarHeatKernelBookkeeping.lean` (26 public theorems)

- **Degrees of freedom & non-SUSY excess conservation (`net_physical_dof_eq_two`, `nonSusyExcess_lichnerowicz`, `nonSusyExcess_offShellEhGf`, `anomaly_conservation_lichnerowicz_vs_offShell`, `braneStabilized_fully_susy_protected`, `susy_protected_implies_zero_excess`):** Every 6-block de Donder operator has net DOF $10 - 8 = 2$. Pure Lichnerowicz $\Delta_L$ and bare off-shell $\mathcal{O}_{\mathrm{EH}} + \mathcal{O}_{\mathrm{gf}}$ share total non-SUSY excess $\sum_i m_i(c_i - |s_i|)_+ = 4$ (migrated from Ch.A to Ch.C); brane-stabilized $\mathcal{O}_{\mathrm{EH}} + \mathcal{O}_{\mathrm{gf}} + \mathcal{O}_{\mathrm{brane}}$ has excess $0$ and all 6 channels SUSY-protected. Adding surface-localized defect invariants distinguishes bulk curvature invariants from allowed embedded-defect invariants rather than breaking 4D diffeomorphism covariance.
- **2D $\mathcal{C}_\alpha \times \mathbb{R}^2$ unification table (`susy_channel_matched_equals_fps`, `nonSusy_channel_drop_shift`, `unification_2d_tip_removed_friedrichs`, `unification_2d_ghost_krein_jump`, `unification_2d_full_table`, `unification_2d_spin2_fursaev_miele_jump`):** Exact slope accounting reconciling tip-removed Friedrichs ($-5/3$, Blommaert–Colin–Ellerin Eq. 4.27), matched-collar orbifold / brane-stabilized ($-17/3$, ghost Krein jump $-4$), bare FPS ($-23/3$, extra jump $-2$), and the spin-2-only Fursaev–Miele jump ($-13/3 \to -7/3$, shift $+2$).
- **Continued-branch entropy operator (`replica_entropy_op_linear_and_jump`):** Smooth $\alpha = 1$ satisfies $f(1) = f_{\mathrm{bulk}}$, and the physical Krein shift $\nu = |1 - \alpha|/\alpha$ enters linearly in $C$ with $J = 0$ at $\alpha = 1$. On the algebraic *continued* branch $f_{\mathrm{cont}}(\alpha) = \alpha f_{\mathrm{bulk}} + C(1-\alpha) + J$ (setting $f_{\mathrm{cont}}(1) = f_{\mathrm{bulk}} + J$ and slope $f_{\mathrm{bulk}} - C$), the heat-trace $\log Z$ operator $(1 - \alpha\partial_\alpha)$ yields $C + J$, whereas the effective-action ($W_{\mathrm{eff}} = -\log Z$) operator $(\alpha\partial_\alpha - 1)$ yields $-(C + J)$. When $J \ne 0$, a genuinely discontinuous function with $f(1) = f_{\mathrm{bulk}}$ and left limit $f_{\mathrm{bulk}} + J$ is not differentiable at $\alpha = 1$; the nonzero $J$ term is strictly the algebraic continued-branch diagnostic for Audit 29's `121/45` vs. `91/45` counterfactual, never a physical Schwarzschild value.
- **4D $K_4 / w_4 / c_D / q / c_M$ parametric accounting (`matchedCollar_cD_and_cM_identities`, `matchedCollar_cM_shift`, `baseline_schwarzschild_values`, `cAlphaS2_lichnerowicz_four_channel_shift`, `cAlphaS2_consistent_vs_audit29_sign`, `schwarzschild_nonSusy_drop_shift`, `bulk_product_ansatz_zero_bg_factor_vanishes`, `ghost_fps_equals_krein_no_double_count`, `dichotomy_schwarzschild_vs_cAlphaS2`):**
  - Baseline arithmetic reproduces $K_4 = 212/45$, $w_4 = 167/90$, $c_D = 257/90$, $q = 257/302$, $c_M = 106/45$ (equality of Euler integrals alone does not identify the clock fluctuation space or measure with Sen's mixed-ensemble calculation).
  - On $\mathcal{C}_\alpha \times S^2$, $\Delta A_2/(4\pi)^2 = +2/3$. Grafting $+2/3$ onto $212/45$ is a **counterfactual continued-branch grafting diagnostic** (not a physical Schwarzschild value): additive continuation gives $K_4 = 242/45, c_M = 121/45$, whereas Audit 29's subtracted formula gives $182/45, c_M = 91/45$ (gap $2/3$).
  - Under H1–H5 (Ricci-flat near $S$, totally geodesic $S$, FPS ordering $t \ll \delta^2$ at linear order in $1 - n$, metric sector only, and quasi-Euclidean section for Kerr), the frozen-embedding metric Hessian on 4D Schwarzschild gives $\Delta A_2/(4\pi)^2 = -4$: $K_4: 212/45 \to 32/45$, $w_4: 167/90 \to -13/90$, $c_D: 257/90 \to 77/90$, $q: 257/302 \to 77/122$, $c_M: 106/45 \to 16/45$ (assuming nondegenerate spin covariance $c_M = K_4/2$).
  - **Ghost sector caveats (`bulk_product_ansatz_zero_bg_factor_vanishes`, `ghost_fps_equals_krein_no_double_count`):** `rBg` represents $R[q] = 2$ on $\mathcal{C}_\alpha \times S^2$ versus the 4D bulk $R_4 = 0$ *only* under the unproved bulk-product ansatz; `bulk_product_ansatz_zero_bg_factor_vanishes` verifies only $\Delta a_1 \cdot (0/6 - 0) = 0$ when `rBg = 0, vBg = 0` are assumed, and does **not** prove that a warped 4D Schwarzschild ghost tip boundary condition cannot generate an $R[q]$ or $R_{0101}$ term in $a_4$ (OPEN). Moreover, `ghost_fps_equals_krein_no_double_count` shows that the smooth ghost FPS slope ($-10/3$) already equals the Krein-shifted value, so adding a Krein-minus-Friedrichs jump ($-4$) onto the `212/45` FPS baseline double-counts it.
- **First-order replica flatness sum rule & general-$\chi$ bolt theorems (`fixed_area_first_order_flatness_sum_rule`, `shared_area_zero_mode_preserves_shift`, `totally_geodesic_bolt_k4_shift`, `gauss_bolt_extrinsic_defect`):**
  - For $A(n) = nB + (1 - n)C$ (modeling first order in $n - 1$; quadratic defect terms $\int K_{\mathrm{exc}}^2\,dA \sim (n-1)^2/\delta^2$ obstruct claiming an exact finite-$n$ affine identity), `fixed_area_first_order_flatness_sum_rule` formally certifies over `(n, B, C, xVal, xPrime : Rat)` all three conditional regimes under H1–H5 on the Schwarzschild $S^2$ bolt ($\chi = 2$, assuming smooth baseline $B = 212/45$, metric Hessian $C = 32/45$, $A'(1) = +4$): first-order flatness alone holds iff $X'(1) = -4$, replica entropy restoration alone holds iff $X(1) - X'(1) = +4$ (with an explicit formal witness `xVal = 4, xPrime = 0` restoring entropy without restoring flatness), and simultaneous flatness plus unchanged-$n=1$-baseline entropy restoration holds iff both $X'(1) = -4$ and $X(1) = 0$. Subtracting one shared scale-independent area zero mode $(B, C) \mapsto (B - 1, C - 1)$ preserves $B - C = +4$ identically.
  - For arbitrary Euler characteristic $\chi$, a smooth compact boundaryless **totally geodesic** Ricci-flat bolt ($|H|^2 = |\mathrm{II}|^2 = 0$) satisfies $K_4^{\mathrm{bare}}(\chi) = (106/45)\chi$, $K_4^{\mathrm{brane}}(\chi) = (16/45)\chi$, and $\Delta K_4(\chi) = -2\chi$ (giving $212/45, 32/45, -4$ at $\chi = 2$). By the Gauss equation $\Delta K_4 = -2\chi + \frac{1}{2\pi}\int_S (|H|^2 - |\mathrm{II}|^2)\,dA$, minimality ($H = 0$) alone does not suffice when $|\mathrm{II}|^2 > 0$.

---

## 3. `MatchedCollarSynthesis.lean` (8 public theorems)

- **Integrated excess potential dichotomy (`nonSusy_collar_potential_sign_dichotomy`, `susy_channel_zero_excess_potential`, `replica_cover_excess_potential_comparison`):** $(c - |s|)_+(1 - \alpha)$ is strictly positive for $\alpha < 1$, zero at $\alpha = 1$, strictly negative for $\alpha > 1$, and identically zero on SUSY-protected channels.
- **Unified completed-square identity & sign dichotomy (`completed_square_integrand_identity`, `completed_square_channel_sign_dichotomy`):** For arbitrary rationals $(s, c, \Phi, \Phi', \Phi'', u, u')$ with $\Phi \ne 0$,
  $$
  \Phi u'^2 + \frac{(s - s\Phi')^2}{\Phi}u^2 - c\Phi'' u^2
  = \Phi\!\left(u' + c\frac{\Phi' - 1}{\Phi}u\right)^2
  + (s^2 - c^2)\frac{(\Phi' - 1)^2}{\Phi}u^2
  - c\bigl(\Phi'' u^2 + 2(\Phi' - 1)uu'\bigr),
  $$
  where the final term is the exact algebraic total derivative $-c\frac{d}{d\rho}[(\Phi' - 1)u^2]$. The excess coefficient $s^2 - c^2$ vanishes identically whenever $|c| = |s|$ (every SUSY-protected channel) and is strictly negative whenever $c > |s|$ (`-4` on bare $\mathcal{O}_{\mathrm{EH}} + \mathcal{O}_{\mathrm{gf}}$ Ch.C, `-12` on $\Delta_L$ Ch.A). Promoting this algebraic identity to a discrete negative eigenvalue requires separate continuum hypotheses (regular positive smooth profile, $\Phi = \alpha\rho + O(1)$ with $\alpha > 1$, asymptotic derivative control such as $\Phi' = O(1)$ for semiboundedness, and the regular Friedrichs form domain); Rayleigh–Ritz gives only a variational upper bound $\lambda_{\min}(H_\delta) \le -\mu_{\mathrm{trial}}/\delta^2$.
- **Analytic-vs-algebraic bridge & synthesis (`MatchedCollarAnalyticBridge`, `analyticBridge_orbifold_consequences`, `analyticBridge_replica_consequences`, `q04_matched_collar_master_synthesis`):** Explicit non-vacuity witnesses on $\alpha = 3/4$ (orbifold) and $\alpha = 2$ (replica cover, where `a2CrossTerm = 0` encodes the unproved bulk-product zero-background hypothesis explicitly as a field), plus the end-to-end master synthesis theorem assembling the indicial windows, anomaly conservation, 2D slope unification, 4D parametric dichotomy, and ghost FPS-equals-Krein non-double-counting (without asserting warped ghost decoupling or BRST preservation).

---

## 4. Sources, provenance, and AI-assistance disclosure

| Source | Role |
|---|---|
| V. Chandrasekaran, `arXiv:2611.34924v5` (Eqs. 5.106–5.116) | Target paper for Campaign 001 claim `C09` / task `T07`. |
| D. S. Ageev, `arXiv:2612.15375v1` (Eq. 270; Eqs. E.3–E.4) | Bare $\mathcal{O}_{\mathrm{EH}}+\mathcal{O}_{\mathrm{gf}}$ couplings and Ricci-flat $\Delta K_4 = -4$ comparison. |
| A. Sen, `arXiv:1205.0971` (Eqs. 1.2–1.4) | Mixed-ensemble $212/45$ local coefficient reference. |
| D. V. Fursaev, A. Patrushev, S. N. Solodukhin, `arXiv:1306.4000` (Eqs. 1.4–1.6, 3.16) | Conical heat-trace sign convention verification. |
| D. V. Fursaev, G. Miele, `arXiv:hep-th/9605153` (Eq. 3.47, §5) | Spin-2 singular term and effective-action entropy sign convention. |
| D. V. Vassilevich, `arXiv:hep-th/0306138` (Eq. 5.33) | Heat-kernel boundary convention reference. |
| X. Dong, `arXiv:1601.06788` (Eqs. 5–7, 13–15) | Deficit-quotient vs. excess-cover context. |
| Audit 29 (`conical_spin2_heat_kernel.py`) | Sign-convention diagnostic (`91/45` vs. conditional continued-branch `121/45`). |
| `arXiv:2612.30255`, App. F | Analytic-vs-algebraic interface structure template. |

**AI-assistance disclosure:** Definitions, proofs, witnesses, and documentation in this audit were authored clean-room with AI engineering assistance under the repository MIT license, tightened following independent adversarial referee review, and typechecked by the pinned Lean `4.36.0` kernel and `leanchecker`. Independent specialist physics review is pending.

---

## 5. Kernel inventory and replay

| Module | Authored public theorems | Registered Layer 1 witnesses |
|---|---:|---:|
| `IndicialLimitCircle` | 37 | 15 |
| `CollarHeatKernelBookkeeping` | 26 | 20 |
| `MatchedCollarSynthesis` | 8 | 6 |
| **Total** | **71** | **41** |

Axiom replay (`VerifyAxioms.lean`) certifies **5** theorems with zero axiom dependencies, **1** theorem using `[propext, Quot.sound]`, and **65** theorems using `[propext, Classical.choice, Quot.sound]` (zero `sorryAx`, zero custom axioms, zero compiler-trust axioms).

From this directory:

```sh
lake build
awk '/^import / || /^#print axioms /' VerifyAxioms.lean | lake env lean --stdin
```

From the repository root:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 scripts/check_lean_policy.py
PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_claims.py
```
