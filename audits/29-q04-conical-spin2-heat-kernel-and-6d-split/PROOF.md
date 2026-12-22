# Audit 29. Conical Spin-2 Heat Kernel, Higher-D Conical-vs.-Exterior Split, and Capped-Kerr Spin Stiffness (`C09` / `Q04` / `A09`)

## Executive Summary & Scope

This audit investigates open question **`Q04`** and unestablished assumption **`A09`** under claim **`C09`** in three parts:

1. **Part I (`conical_spin2_heat_kernel.py`):** First-principles symbolic and outward-rounded interval (`mpmath.iv`) audit of the **singular-cone** (Fursaev–Miele `hep-th/9605153`) vs. **blunt-cone** (Fursaev–Patrushev–Solodukhin `arXiv:1306.4000`; Chandrasekaran `arXiv:2611.34924v4` Sec. 5.6) de Donder spin-2 + vector-ghost heat kernel on $C_\alpha \times S^2$ and 4D Euclidean Schwarzschild, quantifying the exact algebraic decomposition of Sen's mixed-ensemble logarithmic coefficient ($c_M = +\frac{106}{45}$ in entropy $S = s_M + c_M \log s_M$; equivalently $-\frac{106}{45}\log(A/G_N)$ in the Euclidean effective action $W = -\log Z$).
2. **Part II (`higher_d_conical_split.py`):** Independent first-principles exact rational verification of **Ageev** (`arXiv:2612.15375v1` Sec. 4.2–4.4 & Apps. E–F) in $D = 4, 5, 6$, re-deriving every curvature derivative from the Tangherlini spin connection and every row of Ageev's Table 3 from explicit $21 \times 21$ symmetric-tensor and $6 \times 6$ vector matrices without importing derived constants.
3. **Part III (`kerr_spin_stiffness.py`):** Exact symbolic and `mpmath.iv` certification of **capped-Kerr action spin stiffness** (`arXiv:2611.34924v4` Sec. 5.6 & App. D.4) across the full subextremal range $0 \le |a|/M < 1$, higher-$D$ Myers–Perry spin deficits, exact 4D bulk Lichnerowicz zero modes, and a structural benchmark against **Hintz** (`arXiv:2606.27658`, `arXiv:2606.28253v2`) on subextremal de Donder constraint damping.

**Layer 1 certification boundary (`certified_computation`):** Every rational identity, tensor contraction, covariant derivative, and `mpmath.iv` enclosure is certified strictly by the 22 pytest witnesses below (with 100% blind mutation assertion-kill rate in `MUTATION_AUDIT.md`). This audit does **not** prove the continuum Layer 2 obligations: reduced-vs.-covariant functional measure equality ($\Delta K_D = 0$, Ageev Eqs. `(281)–(282)`), an explicit proof of nondegenerate $O(s)$ cap boundary spin stiffness in `v4` Eq. `(D.70)`, or the upstream finite-dimensionality claim `C07`.

---

## Primary-Source Equation Mapping (`v3` $\leftrightarrow$ `v4`)

In `arXiv:2611.34924v4` (9 Dec 2026), inserting a new Sec. 5.3 (*Gravitational constraints on the null cone and the number of graviton states*) shifted Sec. 5.4–5.5 of `v3` to Sec. 5.5–5.6 of `v4`, and renumbered App. D.4 from `(D.56)–(D.78)` to `(D.50)–(D.72)`. All `v4` equation numbers below were read directly from the `v4` manuscript:

| Topic | `v4` Anchor | `v3` Anchor |
|---|---|---|
| Bounded-clock entropy & area CDF | Sec. 5.5 `(5.58)–(5.74)` | Sec. 5.4 `(5.55)–(5.70)` |
| One-loop Lorentzian replica trick | Sec. 5.6 `(5.75)–(5.108)` | Sec. 5.5 `(5.71)–(5.104)` |
| Blunt-cone squashed-cone formula (citing FPS `[149]`) | `(5.89)–(5.91)` | `(5.85)–(5.87)` |
| Angular frame matching & Haar integral | `(5.92)–(5.93)` | `(5.88)–(5.89)` |
| Radius zero mode $v_n$, $J_n$, $k_{n,\perp} - nk_{1,\perp}$ | `(5.94)–(5.96)` | `(5.90)–(5.92)` |
| $w_4 = 167/90$, $c_D = 257/90$, $q = 257/302$ | `(5.97)–(5.99)` | `(5.93)–(5.95)` |
| Smooth exterior vs. surface integral ($64\pi^2$) | `(5.103)` | `(5.99)` |
| Christodoulou mass formula & $c_M = 106/45$ | `(5.105)–(5.108)` | `(5.101)–(5.104)` |
| Boost/area constraint $\nu = 1 - n + i\beta$ & scaling family | App. D.4 `(D.50)–(D.56)` | App. D.4 `(D.56)–(D.62)` |
| Constrained Hessian, multiplier integral, $-\frac{1}{2}\log s$ | `(D.57)–(D.62)` | `(D.63)–(D.68)` |
| Euler characteristic & width check | `(D.63)–(D.65)` | `(D.69)–(D.71)` |
| Cap spin covariance $C_{ij} = B_i \bar{H}_\perp^{-1} B_j^T$ & nondegeneracy proviso | `(D.66)–(D.70)` | `(D.72)–(D.76)` |
| Second variation $\delta^2(s_M - s)$ & Sylvester ratio $\det(1 + 8\pi^2 C)^{-1/2}$ | `(D.71)–(D.72)` | `(D.77)–(D.78)` |

---

## Complete Witness Ledger (22 Witnesses)

| # | Module / Witness | Kind | Certified Result |
|---|---|---|---|
| 1 | `test_s2_gilkey_matches_exact_spectral_coefficients_all_spins` | symbolic | Exact 2D $S^2$ $(A_0, A_1, A_2)$ via Gilkey traces = spectral/FM routes for scalar, Hodge 1-form, gravity ghost, Lichnerowicz ($244\pi/5$). |
| 2 | `test_fursaev_miele_dipole_mode_norm_and_orbifold_vs_nfold_threshold` | symbolic | Metric derivation of FM (`hep-th/9605153`) $S^2_\beta$ dipole mode: exact norm density, Eq. `(3.24)` norm, $L^2$-normalizable iff $\alpha < 1$ (zero tensor at $\alpha=1$, divergent for $\alpha>1$). |
| 3 | `test_fursaev_miele_dipole_delta_concentration_certified_interval` | numerical | Interval enclosures place the mass fraction in increasing order at four sampled values of $\gamma$ for a cap of half-angle $0.25$. |
| 4 | `test_conical_product_c_alpha_s2_a2_and_a4_singular_vs_blunt` | symbolic | Exact $C_\alpha \times S^2$ $a_2, a_4$: scalar ($1/18$), Hodge ($-4/9$), Lichnerowicz analytic ($-13/9$) match blunt cone; FM singular orbifold adds $+8\pi$ in $A_1$ and $+2/3$ in $A_2/(4\pi)^2$. |
| 5 | `test_fursaev_1994_exact_scalar_conical_a4_matches_schwarzschild_bulk` | symbolic | Exact Fursaev (`hep-th/9405143`) scalar conical $a_4$ reproduces $K_4^{\text{scalar}} = 1/45$ on 4D Schwarzschild, with nonzero $O((1-\alpha)^2)$ correction. |
| 6 | `test_schwarzschild_4d_offshell_de_donder_vs_lichnerowicz_a4` | symbolic | 4D Schwarzschild off-shell $a_4(\varepsilon)$: $D_2$ and $\Delta_L$ agree at $O(\varepsilon)$ ($K_4 = 38/9 - 2(-11/45) = 212/45$) but diverge at $O(\varepsilon^2)$. |
| 7 | `test_four_lever_sen_decomposition_and_all_failure_branches` | symbolic | Exact 4-lever formula for $c_M$: $+106/45$ ($W_{\log} = -106/45$) vs. continued $C_\alpha\times S^2$ FM jump ($121/45$, corrected from $91/45$ on 2026-12-22), tangent/$L^2$ ghost ($77/90$), broad spin ($77/90$), and $\Delta K_4$ cancellation. |
| 8 | `test_fursaev_miele_all_spins_a1_uniqueness_of_spin2_entropy_shift` | symbolic | Across spins $0, 1/2, 1, 3/2, 2$ in 4D (FM Eqs. `2.9–2.12`, `5.10a–b`), only spin-2 shifts conical entropy (by $+2$, $c^{(2)} = -13/3 \to -7/3$). |
| 9 | `test_tangherlini_spin_connection_derives_6d_grad_riem_sq_and_laplacian` | symbolic | Orthonormal spin connection of 6D Tangherlini $f = 1 - (b/r)^3$ derives Eq. `(E.6)`, $|\nabla R|^2 = 8400 f X^2/r^2$ `(F.1)`, and $(\nabla^2 R)_{0101} = -90 b^6/r^{10}$ `(E.10)`. |
| 10 | `test_general_d_smooth_f4_matches_exact_bundle_traces_d4_d5_d6` | symbolic | Explicit $10\times 10$, $15\times 15$, $21\times 21$ matrices verify $\operatorname{Str} E^2 = 3 C_2$, $\operatorname{Str} \Omega^2 = -D C_2$, and Ageev Eq. `(E.5)` $F_4 = \frac{D^2 - 33D + 540}{360} C_2$ ($53/45, 10/9, 21/20$). |
| 11 | `test_isolated_area_hessian_diagnostic_eqs_e3_e4` | symbolic | Explicit matrix traces of $B = C^{-1}(|P_T\rangle\langle P_T| - 2 Q_T)$ certify Ageev Eqs. `(E.3)–(E.4)`: $\delta K_4 = -4$ and $\delta K_6 = +2$. |
| 12 | `test_six_d_table3_all_six_rows_and_k6_cone_exact_rationals` | symbolic | First-principles $21\times 21 + 6\times 6$ contractions reproduce all 6 rows of Ageev Table 3, derivative coefficient $-317/1680$, and $K_6^{\text{cone}} = -2279/1260$. |
| 13 | `test_six_d_offshell_invariant_X_and_conical_vs_exterior_split` | symbolic | Certifies $X = (P_{ab} - \frac{1}{6}Rg_{ab})T^a{}_{cde}T^{bcde}$ ($X|_{\text{on-shell}}=0$, $K_6[X] = 25/3$), smooth exterior $K_6^{\text{ext}} = -739/1260$, and split $11/9$. |
| 14 | `test_universal_collective_radius_mode_minus_half_log_s_all_d` | symbolic | Symbolic proof for all $D \ge 4$ (Ageev Eqs. `287–293`): $J_1 \propto (b/\ell_P)^{(4-D)/2}$ combines with $-\log(b/\ell_P)$ to yield $-\frac{1}{2}\log s$. |
| 15 | `test_higher_d_bounded_clock_and_adm_mass_tables_plus_6d_median_interval` | numerical | Exact Ageev Tables 1 & 2 ($D=4,5,6,7$) plus `mpmath.iv` certification of 6D median $2^{-5040/241} \in [5.0652\times 10^{-7}, 5.0653\times 10^{-7}]$ vs. mean $241/5281$. |
| 16 | `test_parametric_delta_k_measure_and_offshell_redefinition_invariance` | symbolic | Nonzero $\Delta K_D$ shifts $c_D, c_M^{\text{cl}}, c_M^{\text{ADM}}$ by $\Delta K_D/m$; off-shell $X$ shifts leave $c_M^{\text{ADM}} = -1999/5040$ invariant while shifting $c_D$. |
| 17 | `test_kerr_horizon_area_christodoulou_expansion_and_first_law` | symbolic | Exact Kerr area $8\pi M(M + \sqrt{M^2 - a^2})$, Christodoulou `(5.105)`, $O(j^8)$ series in $s_M$, and $\partial s/\partial j|_M = -\Omega_H/T_H$. |
| 18 | `test_kerr_full_subextremal_spin_stiffness_hessian_and_iv_bounds` | numerical | Exact 3D Kerr spin Hessian ($\lambda_\parallel, \lambda_\perp$) strictly PD and monotonic, certified by `mpmath.iv` up to $|\chi| = 0.999999$ with $(1-\chi^2)^{-3/2}$ blow-up. |
| 19 | `test_myers_perry_higher_d_spin_deficit_and_generating_function` | numerical | Exact $D=4,5,6$ Myers–Perry deficit $s_M - s = \frac{4\pi^2}{(m-1)s_M}\sum J_I^2$ (Ageev Eq. `354`) and Gaussian generating function `(355)` verified to $< 10^{-13}$. |
| 20 | `test_linearized_kerr_spin_and_mass_modes_are_exact_bulk_zero_modes` | symbolic | On 4D Schwarzschild: linearized Kerr spin $h^{(J)}_{t\phi} = -(b/r)\sin^2\theta$ has $\operatorname{tr}=0$, de Donder $=0$, $\Delta_L h^{(J)}=0$; mass $h^{(M)} = \partial_b g$ has $\delta R_{ab}=0$. |
| 21 | `test_v4_app_d4_sylvester_identity_and_soft_spin_mode_shifts` | numerical | `v4` Eq. `(D.72)` Sylvester identity on coupled 5D cap+spin Hessian to $< 10^{-14}$ and exact soft-mode slope $\Delta c_M^{\text{spin}} = -k(\gamma-1)/2$. |
| 22 | `test_hintz_constraint_damping_indicial_gap_preserves_4d_kerr_moduli` | symbolic | The model polynomial gives a growing gap. A block-triangular example with an invertible constraint block preserves the prescribed kernel. |

---

## Part I: Singular-Cone vs. Blunt-Cone Spin-2 + Vector-Ghost Heat Kernel

### I.1 Sign Convention Clarification (`+106/45` vs. `-106/45`)

In Sen (`arXiv:1205.0971v2` Eq. `(1.4)`), Chandrasekaran (`arXiv:2611.34924v4` Eq. `(5.108)`), Ageev (`arXiv:2612.15375v1` Table 2), and Audits 06 & 28, the black-hole entropy in the mixed ensemble (mass $M$ fixed, angular momenta summed) is
$$S_{\text{mixed}}(M) = s_M + c_M \log s_M + O(1), \qquad c_M = +\frac{106}{45}, \qquad s_M = \frac{A_M}{4 G_N \hbar} = \frac{4\pi G_N M^2}{\hbar}.$$
In the Euclidean one-loop effective action $W_{\text{1-loop}} = -\log Z_{\text{1-loop}}$, the corresponding logarithmic term carries the opposite sign:
$$\Delta W_{\text{log}} = -\frac{1}{2} K_4 \log\!\left(\frac{A}{G_N}\right) = -\frac{106}{45}\log\!\left(\frac{A}{G_N}\right), \qquad K_4 = \frac{212}{45}.$$
Both signs are tracked explicitly throughout this audit (and in `four_lever_sen_decomposition`).

### I.2 Exact 2D $S^2$ Coefficients and the Fursaev–Miele Dipole Mode Mechanism

Using the heat-trace normalization $\operatorname{Tr} e^{-s \Delta^{(j)}} \sim (4\pi s)^{-d/2}\sum_{k\ge 0} A_k^{(j)} s^k$ (Fursaev–Miele `hep-th/9605153` Eq. `(1.2)`), we compute $(A_0, A_1, A_2)$ on round $S^2$ of radius $b$ by two independent routes — direct Gilkey/Vassilevich $a_4$ bundle traces and exact spectral/mode decompositions (Euler–Maclaurin on $S^2$ plus FM Eqs. `(3.3)`, `(3.15)`):

| Operator on round $S^2$ (radius $b$) | $E$ in $-(\nabla^2 + E)$ | $A_0$ | $A_1$ | $A_2$ |
|---|---|---|---|---|
| Scalar $-\nabla^2$ | $0$ | $4\pi b^2$ | $\frac{4\pi}{3}$ | $\frac{4\pi}{15 b^2}$ |
| Hodge 1-form $-\nabla^2 + \mathrm{Ric}$ | $-\mathrm{Ric}$ | $8\pi b^2$ | $-\frac{16\pi}{3}$ | $\frac{8\pi}{15 b^2}$ |
| de Donder ghost $-\nabla^2 - \mathrm{Ric}$ | $+\mathrm{Ric}$ | $8\pi b^2$ | $+\frac{32\pi}{3}$ | $\frac{88\pi}{15 b^2}$ |
| Lichnerowicz spin-2 $\Delta_L$ | $2R_{acbd} - R_a^c - R_b^c$ | $12\pi b^2$ | $-28\pi$ | $\frac{244\pi}{5 b^2}$ |

On the singular 2-sphere $S^2_\beta$ ($ds^2 = d\theta^2 + \cos^2\theta\,d\tau^2$, $\tau \sim \tau + \beta$, $\beta = 2\pi\alpha$, $\gamma = 2\pi/\beta = 1/\alpha$), the dipole scalar eigenfunctions $\phi_\beta^\pm = \cos^\gamma\theta\,e^{\pm i\gamma\tau}$ satisfy $-\nabla^2 \phi_\beta^\pm = \gamma(\gamma + 1)\phi_\beta^\pm$. Constructing $V_\mu^+ = \epsilon_\mu{}^\nu \nabla_\nu \phi_\beta^+$ and $h_{\mu\nu}^+ = \nabla_\mu V_\nu^+ + \nabla_\nu V_\mu^+$ directly from the Christoffel symbols proves:

1. $\nabla^\mu V_\mu^+ = 0$ and $g^{\mu\nu} h_{\mu\nu}^+ = 0$.
2. The exact squared norm density is
   $$\sqrt{g}\, h_{\mu\nu}^+ (h^+)^{*\mu\nu} = 2\gamma^2 (\gamma - 1)^2 \cos^{2\gamma - 3}\theta \,(\cos^4\theta - 8\cos^2\theta + 8).$$
   At the smooth sphere $\gamma = 1$ ($\alpha = 1$), $h_{\mu\nu}^+ \equiv 0$ identically because $V^+$ becomes an $SO(3)$ Killing field.
3. Near the conical poles $\theta \to \pm \pi/2$, $\cos\theta \sim \frac{\pi}{2} - |\theta|$, so $\sqrt{g}\,|h^+|^2 \sim 16\gamma^2(\gamma - 1)^2 (\frac{\pi}{2} - |\theta|)^{2\gamma - 3}$. For the nonzero tensor ($\gamma\ne1$), the $L^2$ norm converges exactly when
   $$2\gamma - 3 > -1 \iff \gamma > 1 \iff \alpha = \frac{\beta}{2\pi} < 1 \quad (\text{orbifold / conical deficit}).$$
   For $\alpha>1$ the exponent is strictly below $-1$, so the nonzero dipole has divergent norm. The stronger inequality $2\gamma-3\le -2$ holds for replica covers $\alpha=n\ge2$. At $\alpha=1$ the prefactor vanishes and the tensor is zero.
4. Integrating over $S^2_\beta$ for $\gamma > 1$ reproduces Fursaev–Miele Eq. `(3.24)` identically:
   $$\|h_\beta^+\|^2 = 4\pi^{3/2}(\gamma - 1)\frac{\Gamma(\gamma + 3)}{\Gamma(\gamma + 3/2)}.$$
5. For cap half-angle $\delta=0.25$, the interval enclosures for the north-pole mass fraction increase at the four tested values of $\gamma$. The fraction is below $0.49$ at $\gamma=1.5$ and exceeds $0.49999$ at $\gamma=1.000001$. These samples illustrate the limit in Fursaev–Miele Eq. `(3.28)`. Analytically, outside fixed caps of radius $0<\delta<\pi/2$ the squared density integrates to $O((\gamma-1)^2)$. The total squared norm from Eq. `(3.24)` is of order $\gamma-1$. Thus the normalized mass outside the caps tends to zero from the deficit side, and reflection symmetry gives equal mass to the two poles.

### I.3 Conical $a_2$ and $a_4$ on $C_\alpha \times S^2$ and 4D Schwarzschild

On the product $C_\alpha \times S^2$, Fursaev–Miele's product heat-kernel decomposition `(3.11)`, `(3.31)` yields the exact surface $a_4$ coefficient $A_{\alpha,2}^{\text{surf}} / (4\pi)^2$ directly from $A_{\alpha,1}(C_\alpha) \cdot A_1(S^2)$:

| Field on $C_\alpha \times S^2$ | Blunt-cone $O(1-\alpha)$ in $A_2/(4\pi)^2$ | Singular $O(1-\alpha)$ | Jump at $\alpha = 1$ | $(\alpha \partial_\alpha - 1)|_{\alpha=1}$ |
|---|---|---|---|---|
| Scalar $-\nabla^2$ | $+1/18$ | $+1/18$ | $0$ | $-1/18$ |
| Hodge 1-form $-\nabla^2 + \mathrm{Ric}$ | $-4/9$ | $-4/9$ | $0$ | $+4/9$ |
| Lichnerowicz (analytic / $n$-fold cover) | $-13/9$ | $-13/9$ | $0$ | $+13/9$ |
| Lichnerowicz (FM orbifold $\alpha < 1$) | $-13/9$ | $-13/9$ | $+\mathbf{2/3}$ | $+7/9$ (**shift $-2/3$**) |

The $+8\pi$ dipole jump in $A_{\alpha,1}^{(2)}(C_\alpha)$ (which uniquely shifts $S_{\text{div},1}^{(2)}$ by $+2$ across all spins $j \in \{0, 1/2, 1, 3/2, 2\}$ in FM Eq. `(5.10b)`) feeds into $a_4$ via $(+8\pi) \cdot A_1^{(0)}(S^2)/(4\pi)^2 = (8\pi)(4\pi/3)/(16\pi^2) = +\frac{2}{3}$.

On the **4D Euclidean Schwarzschild horizon** ($k_{01} = 1 + \varepsilon$, $k_{0i} = k_{1i} = -1/2$, $k_{ij} = 1$ at $b = 1$), direct $10\times 10$ and $4\times 4$ Gilkey $a_4(\varepsilon)$ traces establish:
- **Exact $O(\varepsilon)$ coincidence (Ricci-flat degeneracy):** Both the off-shell Einstein–Hilbert de Donder operator $D_2$ (Ageev Eq. `(270)`, Bastianelli–Bonezzi–Melis `2206.13287`) and pure Lichnerowicz $\Delta_L$ give $K_4^{\text{cone}}[D_2] = K_4^{\text{cone}}[\Delta_L] = \frac{38}{9}$; both the gravity ghost $-\nabla^2 - \mathrm{Ric}$ and Hodge 1-form $-\nabla^2 + \mathrm{Ric}$ give $K_4^{\text{cone}}[D_1] = -\frac{11}{45}$. Their combination yields $K_4^{\text{cone}} = \frac{38}{9} - 2(-\frac{11}{45}) = \frac{212}{45} = K_4^{\text{bulk}}$.
- **Explicit $O(\varepsilon^2)$ off-shell split:** Quadratic Ricci terms ($R^2, R_{\mu\nu}^2$) vanish at $O(\varepsilon)$ on a Ricci-flat saddle, so $D_2$ vs. $\Delta_L$ and gravity ghost vs. Hodge 1-form differ strictly at $O(\varepsilon^2)$.

### I.4 The Four-Lever Master Decomposition of Sen's $106/45$

Combining all four independent structural levers (blunt-cone vs. algebraically continued $C_\alpha\times S^2$ FM jump $\Delta_{\text{FM}}$, $SO(3)$ Killing ghost BC $(n_{\text{gh}}, \beta_{\text{gh}})$ from Audit 28, reduced-vs.-covariant measure discrepancy $\Delta K_4$ from Ageev `(281)–(282)`, and cap spin variance $\langle J^2 \rangle \sim s^{\gamma_{\text{spin}}}$ from `v4` App. D.4 `(D.70)`):
$$c_4^{\text{ADM}} = \frac{K_4^{\text{blunt}} + \Delta_{\text{FM}} + \Delta K_4}{2} + \frac{n_{\text{gh}}(2 - \beta_{\text{gh}})}{2} - \frac{3(\gamma_{\text{spin}} - 1)}{2}.$$

> **Erratum (`2026-12-22T14:15Z`, caught by Audit 36 Lean `4.36.0` formalization & independently verified):** The original `v0.10.0` version of `four_lever_sen_decomposition` wrote $K_4^{\text{blunt}} - \Delta_{\text{FM}}$, inadvertently mixing $(\alpha\partial_\alpha - 1)$ with $(1 - \alpha\partial_\alpha)$ on the continued branch $f(\alpha) = \alpha B + C(1-\alpha) + J$ (yielding $182/45 \implies c_M = 91/45$). Under sign-consistent $(1 - \alpha\partial_\alpha)f|_1 = C + J$, adding $J = +2/3$ gives $242/45 \implies c_M = +121/45$ ($+1/3$ shift; compensating $\Delta K_4 = -2/3$). Note also that $121/45$ is strictly a conditional continued-branch arithmetic diagnostic grafting $C_\alpha\times S^2$'s $+2/3$ onto $212/45$; Audits 35 and 36 establish that on actual 4D Ricci-flat Schwarzschild the constrained metric-sector shift is instead $\Delta K_4 = -4$ ($212/45 \to 32/45$, $c_M = +16/45$).

| Branch | $(\Delta_{\text{FM}}, n_{\text{gh}}, \beta_{\text{gh}}, \Delta K_4, \gamma_{\text{spin}})$ | $c_D$ | $q$ | $c_M$ (entropy) | $W_{\log}$ (action) |
|---|---|---|---|---|---|
| Chandrasekaran `v4` / Sen mixed | $(0,\; 0,\; -,\; 0,\; 1)$ | $257/90$ | $257/302$ | **$+106/45$** | $-106/45$ |
| Continued $C_\alpha\times S^2$ FM jump (diagnostic) | $(2/3,\; 0,\; -,\; 0,\; 1)$ | $287/90$ | $287/332$ | **$+121/45$** | $-121/45$ |
| Audit 28 tangent/$L^2$ $SO(3)$ ghost BC | $(0,\; 3,\; 3,\; 0,\; 1)$ | $122/90$ | $122/167$ | **$+77/90$** | $-77/90$ |
| Broad Kerr-ball spin ($\gamma = 2$) | $(0,\; 0,\; -,\; 0,\; 2)$ | $257/90$ | $257/302$ | **$+77/90$** | $-77/90$ |
| Accidental cancellation ($\Delta K_4 = -2/3$) | $(2/3,\; 0,\; -,\; -2/3,\; 1)$ | $257/90$ | $257/302$ | $+106/45$ | $-106/45$ |

The first row gives sufficient choices for $+106/45$. The last row shows that different inputs can cancel. Matching this coefficient alone cannot identify the measure correction or settle `A09`.

---

## Part II: Higher-Dimensional ($D = 4, 5, 6$) Conical-vs.-Exterior Split (Ageev `arXiv:2612.15375v1`)

### II.1 Tangherlini Spin Connection, General-$D$ $F_4$, and Area-Hessian Diagnostic

Working directly in the orthonormal coframe $e^0 = \sqrt{f}\,d\tau$, $e^1 = f^{-1/2}\,dr$, $e^i = r\,\hat{e}^i$ of the $D$-dimensional Tangherlini metric $f(r) = 1 - (b/r)^{m-1}$ ($m = D - 2$), the Cartan connection $\omega^0{}_{10} = f'/(2\sqrt{f})$, $\omega^i{}_{1i} = \sqrt{f}/r$ derives from first principles:
- In $D = 6$ ($X = b^3/r^5$): $k_{01} = 6X$, $k_{0i} = k_{1i} = -\frac{3}{2}X$, $k_{ij} = X$ (Ageev Eq. `(E.6)`), exact Ricci flatness,
  $$|\nabla R|^2 = \frac{8400 f X^2}{r^2} \quad (\text{Ageev Eq. F.1}), \qquad (\nabla^2 R)_{0101} = -\frac{90 b^6}{r^{10}} \;\xrightarrow{r=b}\; -\frac{90}{b^4} \quad (\text{Ageev Eq. E.10}).$$
- From explicit off-shell de Donder $E_2$ and ghost $E_1$ matrices (`10x10`, `15x15`, `21x21`), $\operatorname{Str} E^2 = 3 C_2$, $\operatorname{Str} \Omega^2 = -D C_2$, reproducing Ageev Eq. `(E.5)`:
  $$F_4 = \frac{D^2 - 33D + 540}{360} C_2 \implies \begin{cases} 53/45 & (D = 4), \\ 10/9 & (D = 5), \\ 21/20 & (D = 6). \end{cases}$$
- From the explicit area-Hessian diagnostic matrix $B = C^{-1}(|P_T\rangle\langle P_T| - 2 Q_T)$ (Ageev Eqs. `(E.3)–(E.4)`): $\operatorname{tr} B = 2 - m(m+1)$, giving shifts $\delta K_4 = -4$ and $\delta K_6 = +2$ (from the four $a_2$ trace terms $-24, -120, +72, +48$). *(Note: Ageev referred to this as double counting; Audit 35 subsequently proves from the smoothed-cap vs. cut-annulus + GHY action variations that $\delta K_4 = -4$ is in fact the genuine constrained metric-sector Hessian shift of $I_{\rm EH}+\nu(s[g]-s)$ at $\nu = 1-n$, not double counting.)*

### II.2 Independent Re-Derivation of Ageev Table 3, $K_6^{\text{cone}}$, $K_6[X]$, and $K_6^{\text{ext}}$

Evaluating all six algebraic rows of Vassilevich Eq. `(4.29)` on the $21\times 21$ symmetric-tensor and $6\times 6$ vector matrices at $k_{01} = 6 + \varepsilon$ ($b = 1$) independently reproduces every entry of Ageev Table 3:

| Ageev Table 3 Term | Computed $F$ ($b=1$) | Computed $\partial_{01} F$ |
|---|---|---|
| $\frac{9}{5040}(\frac{14}{3} R C_2 - \frac{16}{3} P_{jk} T^j{}_{nli} T^{knli} + \frac{44}{9} C_3 + \frac{80}{9} J)$ | $152/7$ | $374/35$ |
| $-\frac{12}{360}\operatorname{Str}(\Omega_{ab}\Omega_{bc}\Omega_{ca})$ | $-102$ | $-54/5$ |
| $\frac{1}{360}\sum_{a,b}(12 k_{ab} - 4 P_{aa} + 5 R)\operatorname{Str}(\Omega_{ab}^2)$ | $-156$ | $-572/5$ |
| $\frac{60}{360}\operatorname{Str}(E^3)$ | $420$ | $-252$ |
| $\frac{30}{360}\operatorname{Str}(E\Omega_{ab}\Omega^{ab})$ | $390$ | $406$ |
| $\frac{1}{360}\operatorname{Str}(30 R E^2 + 2 C_2 E)$ | $0$ | $224/3$ |
| **Algebraic sum** | **$4016/7$** | **$11986/105$** |

Combining with the derivative term $F_{6,\nabla} = -\frac{317}{1680}|\nabla T|^2$ (Eq. `(E.9)`), whose conical variation is $-\frac{317}{1680}\cdot(-8)(-90) = -\frac{951}{7}$, and horizon prefactor $\frac{2\pi \Omega_4}{(4\pi)^3} = \frac{1}{12}$ gives:
$$K_6^{\text{cone}} = \frac{1}{12}\left(\frac{11986}{105} - \frac{951}{7}\right) = -\frac{2279}{1260} \qquad (\text{Ageev Eq. E.11}).$$
On the smooth exterior, $\int_b^\infty r^4 |\nabla R|^2\,dr = \frac{360}{b} = 3600 \int_b^\infty r^4 X^3\,dr$ ($3600 = C_3 + 4J = 1560 + 2040$), so the smooth integrand coefficient is $\frac{4016}{7} - \frac{317}{1680}\cdot 3600 = -\frac{739}{7}$, giving with $\beta_H = \frac{4\pi b}{3}$:
$$K_6^{\text{ext}} = \frac{\beta_H \Omega_4}{(4\pi)^3}\int_b^\infty r^4 \left(-\frac{739}{7} X^3\right) dr = -\frac{739}{1260} \qquad (\text{Ageev Eq. F.2}).$$
The **exact conical-vs.-exterior split** is generated by cubic invariants linear in Ricci such as $X = (P_{ab} - \frac{1}{6} R g_{ab}) T^a{}_{cde} T^{bcde}$, which vanishes identically on smooth Ricci-flat backgrounds ($X|_{\varepsilon=0} = 0$) yet has $\partial_{01} X = 100/b^4$ and $K_6[X] = \frac{25}{3} \neq 0$ (Eq. `(E.12)`).

### II.3 Universal Radius Mode, Tables 1–2, and Off-Shell Invariance (`A09`)

In arbitrary dimension $D \ge 4$ ($m = D - 2$), the radius zero-mode Jacobian scales as $J_1 \propto (b/\ell_P)^{(4-D)/2}$ (constant **only** in $D = 4$), yet always combines with $-\log(b/\ell_P)$ to produce the **universal** shift $\Delta S_{\text{radius}} = -\frac{D-2}{2}\log(b/\ell_P) = -\frac{1}{2}\log s$ (Ageev Eq. `(293)`).

| $D$ | $K_D^{\text{cone}}$ | $K_D^{\text{ext}}$ | $w_D$ | $c_D$ | $q_D$ | $\langle Y \rangle$ | $\delta s_{\text{geom}}|_M / \log(b/\ell_P)$ | $c_M^{\text{cl}}$ | $c_M^{\text{ADM}}$ (Sen mixed) |
|---|---|---|---|---|---|---|---|---|---|
| $4$ | $212/45$ | $212/45$ | $167/90$ | $257/90$ | $257/302$ | $257/347$ | $0$ | $106/45$ | $106/45$ |
| $5$ | $0$ | $0$ | $-1/2$ | $1/2$ | $3/5$ | $1/3$ | $0$ | $-1/6$ | $-1/6$ |
| $6$ | $-2279/1260$ | $-739/1260$ | $-4799/5040$ | $241/5040$ | $241/1501$ | $241/5281$ | $11/9$ | $-3539/5040$ | $-1999/5040$ |
| odd $\ge 5$ | $0$ | $0$ | $-1/2$ | $1/2$ | $\frac{m}{m+2}$ | $1/3$ | $0$ | $\frac{4-D}{2(D-2)}$ | $\frac{4-D}{2(D-2)}$ |

- **6D extreme quantile asymmetry (`mpmath.iv`):** $c_6 = 241/5040$ yields limiting median $2^{-5040/241} \in [5.0652\times 10^{-7}, 5.0653\times 10^{-7}]$ (rounds to Ageev's $5.07\times 10^{-7}$ at 3 digits) versus mean $241/5281 \in [0.04563, 0.04564]$ (ratio $< 1.111 \times 10^{-5}$).
- **Non-verification of `A09`:** Under a nonzero reduced-vs.-covariant measure discrepancy $\Delta K_D \neq 0$, $w_D, c_D, c_M^{\text{cl}}, c_M^{\text{ADM}}$ all shift by $+\Delta K_D / m$ (with $\Delta K_6 < -241/1260$ violating $c_6 > 0$). Under an off-shell field redefinition adding $\alpha_X X$ to $a_6$, $K_6^{\text{cone}}$ shifts by $+\frac{25}{3}\alpha_X$ and $\delta s_{\text{geom}}|_M$ shifts by $-\frac{25}{3}\alpha_X \log(b/\ell_P)$, leaving $c_M^{\text{ADM}} = -1999/5040$ **identically invariant** while altering the bounded-clock exponent $c_6$. Therefore matching Sen's fixed-ADM-mass coefficient does not settle the reduced-vs.-covariant conical measure (`A09`).

---

## Part III: Capped-Kerr Action Spin Stiffness & Constraint-Damped Zero-Mode Audit

### III.1 Exact Subextremal Kerr Spin Stiffness ($0 \le |\chi| < 1$) and Myers–Perry Generalization

From the exact Kerr horizon area $A(M, a) = 8\pi M(M + \sqrt{M^2 - a^2})$ ($G_N = 1$), Christodoulou's identity $s_M - s = 4\pi^2 j^2 / s$ (`v4` Eq. `(5.105)`) gives the spin expansion at fixed $s_M$:
$$s_M - s = \frac{4\pi^2 j^2}{s_M} + \frac{16\pi^4 j^4}{s_M^3} + \frac{128\pi^6 j^6}{s_M^5} + \frac{1280\pi^8 j^8}{s_M^7} + O(j^{10}),$$
the exact Kerr first law $\frac{\partial s}{\partial j}\big|_M = -\frac{\Omega_H \hbar}{T_H} = -\frac{2\pi\chi}{\sqrt{1-\chi^2}}$ ($\chi = 4\pi j / s_M$), and the exact 3D spin-action Hessian $H_{ab}(\vec{j}) = \frac{\partial^2(s_M - s)}{\partial j_a \partial j_b}\big|_M$ with eigenvalues:
$$\lambda_\parallel(\chi) = \frac{8\pi^2}{s_M (1 - \chi^2)^{3/2}} \quad (\text{mult. } 1), \qquad \lambda_\perp(\chi) = \frac{8\pi^2}{s_M \sqrt{1 - \chi^2}} \quad (\text{mult. } 2), \qquad \frac{\lambda_\parallel}{\lambda_\perp} = \frac{1}{1 - \chi^2}.$$
The symbolic formulas imply strict positive-definiteness ($\lambda_\parallel \ge \lambda_\perp \ge 8\pi^2/s_M > 0$) and strict monotonicity for $0\le|\chi|<1$. Interval checks sample seven points through $|\chi|=0.999999$, with exact $(1-\chi^2)^{-3/2}$ blow-up ($> 3.5\times 10^8$ times the Schwarzschild value at $|\chi| = 0.999999$) as the extremal branch point $|\chi| \to 1^-$ is approached. In higher dimensions $D = 4, 5, 6$, Myers–Perry horizon expansion independently derives $s_M - s = \frac{4\pi^2}{(m-1)s_M}\sum_I (J_I/\hbar)^2$ and $ds_M/dM = \frac{4\pi b}{(m-1)\hbar}$ (Ageev Eq. `(354)`), with the Gaussian generating function `(355)` verified against direct square completion and `mpmath` quadrature to $< 10^{-13}$.

### III.2 Bulk Zero Modes vs. `v4` App. D.4 Cap Stiffness & Hintz Constraint-Damping Benchmark

On 4D Schwarzschild, explicit Christoffel + Riemann tensor calculus proves that:
1. The exact linearized Kerr spin perturbation $h^{(J)}_{t\phi} = -\frac{b}{r}\sin^2\theta$ satisfies $\operatorname{tr}(h^{(J)}) = 0$, de Donder gauge $\nabla^a h^{(J)}_{ab} = 0$, and **$\Delta_L h^{(J)} = 0$ identically**.
2. The mass perturbation $h^{(M)} = \partial_b g_{\text{Schw}}$ satisfies the exact linearized vacuum Einstein equation $\delta R_{ab} = \frac{1}{2}(\Delta_L h_{ab} + 2\nabla_{(a}\mathcal{G}_{b)}) = 0$ (with nonzero de Donder vector $\mathcal{G}_r = \frac{1}{r(r-b)}$).

In `v4` App. D.4 `(D.69)–(D.72)`, the spin-reweighting ratio $\left[\det\bar{H}_\perp / \det(\bar{H}_\perp + 8\pi^2 B^T B)\right]^{1/2} = \det(I_3 + 8\pi^2 C)^{-1/2}$ is verified via the Sylvester identity to $< 10^{-14}$ on coupled 5D cap+spin Hessians, and $k \in \{0, 1, 2, 3\}$ soft cap spin modes with $C_i \sim s^{\gamma - 1}$ shift $c_M$ by $-\frac{k(\gamma - 1)}{2}$ ($k=3, \gamma=2 \implies c_M = 77/90$).

**Scope of the constraint-damping comparison** (`arXiv:2606.27658` and `arXiv:2606.28253v2`)
- The symbolic model uses $\Delta\nu(\gamma_c)=\sqrt{(1+\gamma_c)^2+4\ell(\ell+1)+4\gamma_c\kappa_0}$. Its gap grows linearly at large damping.
- In the block-triangular example, an invertible constraint block leaves the prescribed four-dimensional physical kernel unchanged. This models one mechanism without proving stability for the full Kerr operator.
- The calculation leaves the nondegeneracy of the cap spin covariance in Eq. `(D.70)` open. A derivation from the physical boundary problem is still required.

---

## Primary Sources Verified

- V. Chandrasekaran, *An algebraic quantization of gravity from the null cone*, `arXiv:2611.34924v4` (9 Dec 2026), Secs. 5.5–5.6 `(5.58)–(5.108)` & App. D.4 `(D.50)–(D.72)`.
- D. S. Ageev, *On the Null-Cone Description of Gravity with Matter in Higher Dimensions*, `arXiv:2612.15375v1` (9 Dec 2026), Secs. 4.2–4.4 `(248)–(364)`, Tables 1–3, Apps. E–F `(E.1)–(F.4)`.
- D. V. Fursaev and G. Miele, *Cones, Spins and Heat Kernels*, Nucl. Phys. B 484 (1997) 697–723, `hep-th/9605153`.
- D. V. Fursaev, *Spectral geometry and one-loop divergences on manifolds with conical singularities*, Phys. Lett. B 334 (1994) 53, `hep-th/9405143`.
- D. V. Fursaev and S. N. Solodukhin, *On the description of the Riemannian geometry in the presence of conical defects*, Phys. Rev. D 52 (1995) 2133, `hep-th/9501127`.
- D. V. Fursaev, A. Patrushev, and S. N. Solodukhin, *Distributional Geometry of Squashed Cones*, Phys. Rev. D 88 (2013) 044054, `arXiv:1306.4000`.
- S. N. Solodukhin, *Newton constant, contact terms and entropy*, Phys. Rev. D 91 (2015) 084028, `arXiv:1502.03758`.
- A. Sen, *Logarithmic Corrections to Schwarzschild and Other Non-extremal Black Hole Entropy in Different Dimensions*, JHEP 04 (2013) 156, `arXiv:1205.0971v2`.
- F. Bastianelli, R. Bonezzi, and M. Melis, *Gauge-invariant coefficients in perturbative quantum gravity*, Eur. Phys. J. C 82 (2022) 1139, `arXiv:2206.13287`.
- D. V. Vassilevich, *Heat kernel expansion: User's manual*, Phys. Rept. 388 (2003) 279, `hep-th/0306138`.
- P. Hintz, *Constraint damping on subextremal Kerr spacetimes*, `arXiv:2606.27658` (2026); *Nonlinear stability of subextremal Kerr black holes*, `arXiv:2606.28253v2` (2026).
