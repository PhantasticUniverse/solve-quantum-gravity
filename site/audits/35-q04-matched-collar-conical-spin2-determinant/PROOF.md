# Audit 35 (`arXiv:2611.34924v5`): Matched-Collar Conical Spin-2 Determinant, Unified Negative-Mode Theorem & 10D Weyl Obstruction

- **Target:** V. Chandrasekaran, *An algebraic quantization of gravity from the null cone*, `arXiv:2611.34924v5` (14 Dec 2026), Sec. 5.6 Eqs. `(5.94)`–`(5.116)` and App. D.4 Eqs. `(D.75)`–`(D.88)`.
- **Claim / Task:** `C09` / `T07` (question `Q04` / assumption `A09`), cross-referenced against Fursaev & Miele (`hep-th/9605153`), Vassilevich (`hep-th/0306138`), Sen (`1205.0971`), Fursaev, Patrushev & Solodukhin (`1306.4000`), Blommaert & Colin-Ellerin (`2405.12276v2`), Ageev (`2612.15375v1`), and Audit 29.
- **Stack:** Python 3.12 (`stdlib`, `sympy`, `numpy`, `mpmath`, `pytest`; zero `scipy`), exact symbolic algebra + 40-digit outward-rounded `mpmath.iv` interval arithmetic + 30-digit `mpmath` quadrature.
- **Epistemic Boundary:** Automated Layer 1 symbolic, outward-rounded interval, and projected numerical checks only; continuum Layer 2 analytic and physical obligations remain open (see Section 4).

---

## 1. Conditional Central Theorem (Hypotheses H1–H5) & Fixed-Area Flatness Sum Rule

Work on a smoothed 4D conical collar $ds_2^2 = dr^2 + f_\delta(r)^2 d\tau^2$ ($\tau \sim \tau + 2\pi$, $f_\delta(r) = \delta\,\Phi(r/\delta)$, $\Phi(0)=0$, $\Phi'(0)=1$, $\Phi(\rho) = \alpha\rho + O(1)$, Gaussian curvature $K_\delta = -f_\delta''/f_\delta$ with $\int_0^\infty K_\delta f_\delta\,dr = 1 - \alpha$) under the five explicit hypotheses:

- **H1 (Ricci-flatness):** The background 4-geometry is Ricci-flat near the codimension-2 bolt $S$.
- **H2 (Totally geodesic bolt):** $S$ is smooth, compact, boundaryless, and totally geodesic ($\mathrm{II} = 0$, as at a bifurcation surface; for a general marginally trapped cut, the Gauss equation adds shear terms $\sigma_\ell \cdot \sigma_n$).
- **H3 (FPS ordering & first order in $n - 1$):** Local heat-kernel coefficients are evaluated in the smooth-collar ordering $t \ll \delta^2$ to first (linear) order in $n - 1$.
- **H4 (Frozen-embedding metric + ghost sector):** Only the metric perturbation and ghost sector with fixed surface position $S$ are included (the trace mode drops out of the area Hessian since $\delta^2 s$ vanishes on it).
- **H5 (Quasi-Euclidean Kerr section):** When specialized to rotating horizons, Kerr is restricted to its quasi-Euclidean section.

**Conditional Theorem (under H1–H5):** Under the $\log Z$ sign convention $a_4(n) = n B + (1 - n) C + O((n - 1)^2)$ with $(1 - n\partial_n)a_4|_{n=1} = C$, for any smooth compact boundaryless totally geodesic Ricci-flat bolt $S$ (assuming the global smooth baseline $B = a_4(\mathcal{M}_1) = \frac{106}{45}\chi(S)$, which requires separate global justification beyond local H1–H5), the constrained frozen-embedding metric-sector Hessian of $I_n + (1 - n)s[\phi]$ satisfies:

$$
K_4^{\rm bare} = \frac{106}{45}\chi(S), \qquad
\Delta K_4^{\rm metric} = -2\chi(S), \qquad
K_4^{\rm brane} = \frac{16}{45}\chi(S), \qquad
\left.\partial_n a_4^{\rm brane}(n)\right|_{n=1} = +2\chi(S).
$$

Specializing to the Euclidean Schwarzschild $S^2$ bolt ($\chi(S) = 2$, smooth cigar baseline $B = \frac{212}{45}$) gives:

$$
K_4^{\rm bare} = \frac{212}{45}, \qquad
\Delta K_4^{\rm metric} = -4, \qquad
K_4^{\rm brane} = \frac{32}{45}, \qquad
\left.\partial_n a_4^{\rm brane}(n)\right|_{n=1} = +4.
$$

**Conditional Corollary (First-Order Flatness vs. Entropy Restoration):** Writing the complete one-loop logarithmic coefficient of the fixed-area cyclic replica weight $W_{\ell,n}(s)$ as

$$
\log W_{\ell,n}(s) = -(n - 1) s + \big[a_4^{\rm brane}(n) - 1 + X_{\rm remaining}(n)\big]\log(b/\ell_P) + O(1),
$$

1. **First-order flatness alone** ($\partial_n[a_4^{\rm brane}(n) + X_{\rm remaining}(n)]|_{n=1} = 0$, matching $W_{\ell,n}(s) = e^{-(n-1)s} W_\ell(s)$ at first order in $n - 1$) holds **if and only if** an omitted edge, embedding, BRST-ghost, boundary, or reduced-measure sector supplies
   $$\left.\partial_n X_{\rm remaining}(n)\right|_{n=1} = -2\chi(S) \quad (= -4 \text{ on } S^2).$$
2. **Replica entropy restoration alone** acts via $(1 - n\partial_n) X_{\rm remaining}(n)|_{n=1} = X_{\rm remaining}(1) - X_{\rm remaining}'(1)$, so recovering the $K_4 = 212/45$ curvature coefficient in Chandrasekaran `v5` Eqs. `(5.97)`/`(D.88)` holds **if and only if**
   $$X_{\rm remaining}(1) - X_{\rm remaining}'(1) = +2\chi(S) \quad (= +4 \text{ on } S^2).$$
   This does **not** by itself require flatness: for example, a once-per-tube constant determinant $X_{\rm remaining}(n) = 4$ has $X_{\rm remaining}'(1) = 0$ (no flatness restoration) yet contributes $X_{\rm remaining}(1) - X_{\rm remaining}'(1) = +4$ to entropy.
3. **Simultaneous first-order flatness and unchanged-$n=1$-baseline entropy restoration** (matching both `v5` Eq. `(5.96)`/`(D.80)` flatness and Eq. `(5.97)`/`(D.88)` entropy while preserving the $n = 1$ smooth baseline $B = 212/45$) holds **if and only if** **both** $X_{\rm remaining}'(1) = -4$ **and** $X_{\rm remaining}(1) = 0$.

This establishes an exact conditional consistency target; it does **not** prove $X_{\rm remaining} \equiv 0$, does **not** prove complete fixed-area flatness fails, and does **not** exclude every local kernel construction.

---

## 2. Four-Tier Epistemic Provenance Table

| Tier | Method & Guarantee | Certified Results in Audit 35 | Witness Anchor(s) |
|---|---|---|---|
| **Tier 1** | Machine-proved exact symbolic algebra (`sympy`, rational arithmetic) | Exact radial SUSY factorizations ($A^\dagger A = L[f;-s]$, $B^\dagger B = L[f;+s]$, $B_{k,s} = A_{k,s-1}^\dagger$), $|c|=|s|$ product-collar positivity, Ch.A formal diffeomorphism intertwining, corrected Ch.D commutator ($+2K\operatorname{div}\xi + 2K'\xi_r$), **Krein-ghost Ch.D BRST domain obstruction** ($2\operatorname{div}\xi = -B_{1,1} u_{\rm K} = -2\nu r^{-\nu-1} \notin L^2(r\,dr)$), unified completed-square identity ($k=s$), 2D $C_\alpha\times\mathbb{R}^2$ unification table (`-5/3`, `-17/3`, `-23/3`, FM `-13/3 -> -7/3`), **10D algebraic Weyl tensor theorem** ($\Delta K_4 = -\frac{1}{2\pi}\int_S R_\parallel\,dA = -2\chi(S) + \frac{1}{2\pi}\int_S(|H|^2-|\mathrm{II}|^2)dA$), first-order replica response $+4$ & sum rule $X'(1)=-4$, smooth-cap vs. cut-annulus + GHY variations (Neumann $d'(\epsilon)=0$), single-area-mode Schur complement, channel-by-channel cigar vs. cone & ghost $A_2$ product-ansatz contrast (`0` naive $R_4=0$ vs. `-4/3` intrinsic $R[q]/6$), Audit 29 continued-branch diagnostic (`91/45 -> 121/45`), isolated Nambu–Goto $D_\xi = -\Delta_{S^2}+1/b^2$ ($a_2=-4/3$), sign-locked Vassilevich Eq. `(5.33)` excised-tube lemma + **two** $\alpha$-dependent Robin counterexamples ($-8\lambda/15$ and Krein-like $720\,S\,E \to -\sigma'(1)\operatorname{tr}(E_{\rm bg})$), corrected warped Schwarzschild near-horizon expansion ($k_{01}=K_{\rm exc}+1+\frac{2}{3}\eta$, $V_C^{\rm EH}=2K_{\rm exc}+2+\frac{1}{3}\eta$), and $S^2$ $\ell=2$ rough Laplacian ($-\nabla^2 T = 2T$). | `test_exact_susy_...`, `test_cone_product_...`, `test_unified_completed_square_...`, `test_2d_cone_unification_...`, `test_general_10d_algebraic_weyl_...`, `test_smooth_cap_vs_cut_annulus_...`, `test_schur_complement_...`, `test_vassilevich_eq533_...`, `test_excised_tube_...`, `test_corrected_warped_...` |
| **Tier 2** | Outward-rounded 40-dps `mpmath.iv` enclosures & 30-dps `mpmath` quadrature | **12 certified Rayleigh–Ritz enclosures** (Rational-FPS, Hyperbolic-tanh, Gaussian-erf $\times$ $\alpha \in \{6/5, 2\}$ $\times$ $\{\Delta_L\text{ Ch.A}, \text{bare } O_{\rm EH}+O_{\rm gf}\text{ Ch.C}\}$) with exact analytic positive end bounds on $[0, 2^{-10}]$ and $[128,\infty)$ proving $\lambda_{\min}(H_\delta) \le -\mu_{\rm cert}/\delta^2 < 0$; 30-dps cross-checks ($< 10^{-28}$) of $a_1^{\rm F}(\alpha; s)$, Krein heat-trace jump $+\nu$, and Mellin $\zeta$-determinant shift $-2\nu\log(R/2)+\log(\Gamma(1+\nu)/\Gamma(1-\nu))$. | `test_12_certified_40dps_interval_rayleigh_ritz_enclosures`, `test_sharp_cone_friedrichs_and_krein_jumps_30dps` |
| **Tier 3** | Projected numerical & non-certificate evidence | Explicit sign-changing curvature profile ($\Phi''$ takes values $+4.46$ and $-4.04$) attaining strictly negative $Q[u_c\chi_L]$ in both unstable channels; corrected projected Ch.C stretched-grid solver ($N=1200$, angular $+2/R_s^2$) confirming $\alpha=0.75$ logarithmic collapse trend ($\delta=10^{-1}\to 10^{-5}$) and $\alpha=1.25$ $-\mu_0/\delta^2$ divergence ($\lambda_0 = -104.52$ at $\delta=0.0125$). | `test_unified_completed_square_...`, `test_s2_l2_rough_laplacian_and_corrected_projected_chc_numerics` |
| **Tier 4** | Open Layer 2 analytic & physical obligations | Pointwise regulator-level equivalence of codimension-2 area Hessian and smeared collar potential $-2K_{\rm exc}P_C$ ($H^1$-criticality); self-adjoint operator domains & full BRST compatibility across all channels (given the Krein-ghost Ch.D obstruction); complete $X_{\rm remaining}(n)$ (once-per-tube embedding/edge modes, ghost tip couplings to $R[q]/6$ or $R_{0101}$, reduced-measure & boundary determinants, non-local winding $t \gtrsim \epsilon^2$); renormalized finite-$n$ heat kernel beyond $O(n-1)$ (obstructed by $-432 K_{\rm exc}^2 \sim O((n-1)^2/\delta^2)$); full 4D coupled warped tensor spectrum with angular derivative cross-couplings; nondegenerate spin-covariance assumption ($c_M = K_4/2$); Lorentzian interior vs. Sen Euclidean mixed-ensemble identification. | Open (not closed by Layer 1) |

---

## 3. Summary of Certified Mathematical Results

### 3.1 Matched-Collar SUSY, BRST Domain Obstruction & Unified Completed-Square Theorem (`collar_susy_and_negmodes.py`)

1. **Exact SUSY Factorizations & Helicity Couplings:** On $ds^2 = dr^2 + f(r)^2 d\tau^2$ with weighted $L^2(f\,dr)$ adjoint $(d/dr)^\dagger = -d/dr - f'/f$, defining $A_{k,s} = \partial_r + \frac{k-sf'}{f}$ and $B_{k,s} = -\partial_r + \frac{k-sf'}{f} = A_{k,s-1}^\dagger$ yields $A_{k,s}^\dagger A_{k,s} = L_{k,s}[f;-s]$ and $B_{k,s}^\dagger B_{k,s} = L_{k,s}[f;+s]$ identically. On $C_{\alpha,\delta}\times\mathbb{R}^2$, first-principles 4D quadratic variations yield curvature couplings `(Ch.A, Ch.B, Ch.C, Ch.D; Gh.cone, Gh.trans)`:
   - Pure Lichnerowicz $\Delta_L$: `(4, 1, 0, 0; -1, 0)` (non-SUSY excess `4` in Ch.A),
   - Off-shell $O_{\rm EH} + O_{\rm gf}$: `(2, 1, 2, 0; -1, 0)` (conserved non-SUSY excess `4`, migrated to Ch.C),
   - Brane-stabilized $O_{\rm EH} + O_{\rm gf} + O_{\rm brane}$: `(2, 1, 0, 0; -1, 0)` (zero excess; all 6 channels SUSY-protected $|c|=|s|$).
2. **Formal Ch.A Intertwining, Corrected Ch.D Commutator & Krein-Ghost Ch.D BRST Obstruction:**
   - In the cone-traceless sector, $(\mathcal{L}_{\rm CT}\xi)_{++} = A_{k,1} u_+$ intertwines $D_{\rm gh}$ and $O_{\rm EH}+O_{\rm gf}$ identically on every smooth $f(r)$ (broken by $+2K_\delta$ in $\Delta_L$).
   - In the cone-trace sector Ch.D, because $D_{\rm gh} = -\nabla^2 - \mathrm{Ric} = \Delta_{\rm Hodge} - 2\mathrm{Ric}$, direct orthonormal computation gives
     $$(-\nabla^2)\operatorname{div}\xi - \operatorname{div}(D_{\rm gh}\xi) = +2K\operatorname{div}\xi + 2K'\xi_r.$$
   - **Krein-ghost Ch.D BRST domain obstruction:** For pure $s=+1$ helicity ($u_- = 0$), $2\operatorname{div}\xi = -B_{k,1} u_+$. On the exact sharp cone $f(r) = \alpha r$ ($k = s = 1$, $\nu = (1-\alpha)/\alpha > 0$), the Krein ghost mode $u_{\rm K}(r) = r^{-\nu}$ lies in the tip $L^2(r\,dr)$ domain **only inside the limit-circle window $1/2 < \alpha < 1$** (where $0 < \nu < 1$; for $0 < \alpha \le 1/2$, $\nu \ge 1$ so $u_{\rm K}$ is already non-$L^2$). For every $\alpha \in (1/2, 1)$ (and algebraically for all $0 < \alpha < 1$), $u_{\rm K}$ satisfies $A_{1,1} u_{\rm K} = 0$ (Ch.A image vanishes) **but** $2\operatorname{div}\xi = -B_{1,1} u_{\rm K} = -2\nu r^{-\nu-1}$, whose $L^2(r\,dr)$ integrand exponent is $-2\nu - 1 = 1 - 2/\alpha < -1$ (strictly **non-$L^2$** at the tip). By contrast, the Friedrichs ghost $u_{\rm F}(r) = r^{+\nu}$ lies in $L^2(r\,dr)$ for all $0 < \alpha < 1$, satisfies $B_{1,1} u_{\rm F} = 0$, and maps to $A_{1,1} u_{\rm F} = 2\nu r^{\nu-1} \in L^2(r\,dr)$ (exponent $+2\nu - 1 > -1$, finite tip norm $2\nu R^{2\nu}$). Therefore, formal Ch.A intertwining does **not** imply full BRST domain compatibility ($Q(\mathcal{D}_{\rm ghost}) \subset \mathcal{D}_{\rm graviton}$ fails in Ch.D for the Krein ghost on $1/2 < \alpha < 1$).
3. **Unified Completed-Square Theorem (`k = s`):** Setting $a(\rho) = \Phi'(\rho) - 1$,
   $$\Phi |u'|^2 + \frac{(s - s\Phi')^2}{\Phi}|u|^2 - c\Phi''|u|^2 = \Phi\left|u' + c\frac{a}{\Phi}u\right|^2 + (s^2 - c^2)\frac{a^2}{\Phi}|u|^2 + \frac{d}{d\rho}\bigl(-c a |u|^2\bigr).$$
   - **SUSY positivity (`|c| = |s|`):** All 6 channels of $O_{\rm EH} + O_{\rm gf} + O_{\rm brane}$ factor as $T^\dagger T \ge 0$ on regular product-collar Friedrichs domains (transverse momentum adds $+|p_\perp|^2 \ge 0$; global $O(b^{-2})$ Schwarzschild modes are not excluded).
   - **Unconditional collar negative modes (`c > |s|`, $\alpha > 1$):** Substituting $u_c(\rho) = \exp\bigl(-c\int_0^\rho \frac{a(t)}{\Phi(t)}\,dt\bigr) \sim C\rho^{-c(1-1/\alpha)}$ multiplied by a compact cutoff $\chi_L$ yields
     $$Q_{s,s,c}[u_c\chi_L] = \int_0^\infty \Phi u_c^2 (\chi_L')^2\,d\rho - (c^2 - s^2)\int_0^\infty \frac{a^2}{\Phi} u_c^2 \chi_L^2\,d\rho < 0$$
     for sufficiently large $L$, with **zero curvature-sign or monotonicity hypothesis** on $\Phi$ (confirmed on the sign-changing collar $\Phi(\rho) = 2\rho - \tanh\rho + 3\rho^3 e^{-\rho^2}$). Under regular smooth profile control ($\Phi = \alpha\rho + O(1)$, $\Phi' = O(1)$) and the regular Friedrichs domain, this proves a discrete negative eigenvalue $\lambda_{\min}(H_\delta) \le -\mu/\delta^2 < 0$ for bare $O_{\rm EH}+O_{\rm gf}$ Ch.C ($s^2-c^2 = -4$) and $\Delta_L$ Ch.A ($s^2-c^2 = -12$).
   - **Weak-coupling order of limits & $\zeta(0)$ invariance:** For the exact conical-tail Ch.C logarithmic trial, achieving $Q_C[\psi_L] < 0$ requires cutoff radius $L > R_0 e^{\alpha/(2(\alpha-1))}$, so fitting this trial inside the 4D Schwarzschild near-horizon collar ($L\delta \ll b$) requires $\delta \ll b\,e^{-\alpha/(2(\alpha-1))}$. Failure of a single variational trial to fit at fixed $\delta$ establishes no spectral lower bound, and this variational upper bound alone does not derive an exact weak-coupling asymptotic (exponentially small shallow-well scaling $\mu_0 \sim e^{-c/(\alpha-1)}$ is the classical 2D Simon 1976 regime under compact-well hypotheses, not proved here). Directly from the operator scaling, however, the two limits do not commute: taking $\delta \to 0$ first at fixed $n > 1$ drives the certified discrete eigenvalue $\lambda_{\min} \le -\mu_{\rm cert}/\delta^2 \to -\infty$, whereas taking $n \to 1$ first at fixed $\delta > 0$ drives the smooth bounded collar potential $V_\delta = O((n-1)/\delta^2)$ uniformly to zero on any bounded region (recovering the smooth $n=1$ operator). Moreover, at fixed $\delta \propto b$, finitely many negative modes shift $\log(-\lambda)$ and phase without altering $\zeta(0)$; thus the genuine obstruction is the **order of limits** ($n \to 1$ vs. $\delta \to 0$ vs. $t \to 0$).
   - **Ch.C logarithmic trial with affine tail:** For $\Phi = \alpha\rho + C_0$ on $[R_0, L]$, $Q_C[\psi_L] = 2(1-\alpha) + \frac{\alpha}{T} + \frac{C_0}{T^2}(\frac{1}{R_0}-\frac{1}{L})$ ($T = \log(L/R_0)$), specializing to $2(1-\alpha)+\alpha/T$ only when $C_0=0$ (a monotone-slope $\Phi''\ge 0$ collar for $\alpha>1$ necessarily has $C_0 < 0$).
4. **12 Certified 40-dps Outward-Rounded `mpmath.iv` Enclosures (3328 cells on $[2^{-10}, 128]$ + exact analytic end bounds; table strictly outward-rounded — $Q_{\rm upper}, D_{\rm upper}$ rounded upward, lower margins $\mu_{\rm cert}$ rounded downward):**

| Profile | $\alpha$ | Operator | $Q_{\rm upper}$ (ceiled) | $D_{\rm upper}$ (ceiled) | Certified $\mu_{\rm cert}$ (floored; $\lambda_{\min} \le -\mu_{\rm cert}/\delta^2$) |
|---|---:|---|---:|---:|---:|
| `rational_fps` | $6/5$ | $\Delta_L$ Ch.A | $-0.091792$ | $5.172810$ | $1.7745 \times 10^{-2}$ |
| `rational_fps` | $6/5$ | bare $O_{\rm EH}+O_{\rm gf}$ Ch.C | $-0.029070$ | $36.744731$ | $7.9115 \times 10^{-4}$ |
| `hyperbolic_tanh` | $6/5$ | $\Delta_L$ Ch.A | $-0.138670$ | $4.987468$ | $2.7803 \times 10^{-2}$ |
| `hyperbolic_tanh` | $6/5$ | bare $O_{\rm EH}+O_{\rm gf}$ Ch.C | $-0.062239$ | $36.387026$ | $1.7104 \times 10^{-3}$ |
| `gaussian_erf` | $6/5$ | $\Delta_L$ Ch.A | $-0.159993$ | $4.916498$ | $3.2542 \times 10^{-2}$ |
| `gaussian_erf` | $6/5$ | bare $O_{\rm EH}+O_{\rm gf}$ Ch.C | $-0.074646$ | $36.307294$ | $2.0559 \times 10^{-3}$ |
| `rational_fps` | $2$ | $\Delta_L$ Ch.A | $-0.817752$ | $10.027873$ | $8.1547 \times 10^{-2}$ |
| `rational_fps` | $2$ | bare $O_{\rm EH}+O_{\rm gf}$ Ch.C | $-0.778941$ | $63.602201$ | $1.2247 \times 10^{-2}$ |
| `hyperbolic_tanh` | $2$ | $\Delta_L$ Ch.A | $-0.158564$ | $8.312447$ | $1.9075 \times 10^{-2}$ |
| `hyperbolic_tanh` | $2$ | bare $O_{\rm EH}+O_{\rm gf}$ Ch.C | $-1.128115$ | $60.645043$ | $1.8601 \times 10^{-2}$ |
| `gaussian_erf` | $2$ | $\Delta_L$ Ch.A | $-0.085415$ | $7.957594$ | $1.0733 \times 10^{-2}$ |
| `gaussian_erf` | $2$ | bare $O_{\rm EH}+O_{\rm gf}$ Ch.C | $-1.190150$ | $60.246383$ | $1.9754 \times 10^{-2}$ |

### 3.2 Conical Heat Kernels, 10D Weyl Theorem & Action Variations (`collar_heat_kernel_and_weyl.py`)

1. **Sharp-Cone Friedrichs & Krein Jumps (30-dps verified to $< 10^{-28}$):** $a_1^{\rm F}(\alpha;s) = \frac{1-\alpha^2}{12\alpha} - \frac{\gamma(1-\gamma)}{2\alpha}$ ($\gamma = \{s\alpha\}$) matches Hurwitz zeta regularization; Krein minus Friedrichs shifts $\operatorname{Tr}(e^{-t H_\nu})$ by $+\nu$ and $\log\det(H_{\rm K}) - \log\det(H_{\rm F})$ on $[0, R]$ by $-2\nu\log(R/2) + \log(\Gamma(1+\nu)/\Gamma(1-\nu))$.
2. **Exact 2D $C_\alpha\times\mathbb{R}^2$ Unification Table ($\alpha = 1-\varepsilon$, $a_1/\varepsilon$):**
   - Tip-removed pure Friedrichs (Blommaert–Colin-Ellerin `2405.12276v2` Eq. 4.27): **`-5/3`**,
   - Matched-collar $\delta\to 0$ on $\alpha<1$ (ghost Krein jump `-4`) = Brane-stabilized FPS: **`-17/3`**,
   - Bare FPS ($t\ll\delta^2$) of $\Delta_L$ or $O_{\rm EH}+O_{\rm gf}$ (extra `-2` from conserved non-SUSY excess `4`): **`-23/3`**,
   - Spin-2-only Fursaev–Miele jump: **`-13/3 -> -7/3`** (`+2`).
   *(Note: $a_1$ governs the UV-cutoff-dependent area / $1/G_N$ renormalization; `-23/3`, `-17/3`, and `-5/3` differ by regulator-dependent conical-tip contact terms per Fursaev–Miele `hep-th/9605153`, Solodukhin `1502.03758`, and Blommaert–Colin-Ellerin `2405.12276v2`.)*
3. **Exact 10D General Algebraic Euclidean Weyl Tensor Theorem:** Constructing all 10 linearly independent algebraic Euclidean Weyl components $C_{abcd}$ from symmetric traceless self-dual/anti-self-dual blocks $W^\pm$ (verifying symmetries, 1st Bianchi, Ricci-flatness, and rank 10) plus $K_{\rm exc}$ in the $(0,1)$ plane proves identically:
   $$
   \begin{aligned}
   360\,b_4^{\rm bare} &= 424\,C^2 + 3392\,K_{\rm exc}\,C_{2323} + 528\,K_{\rm exc}^2,\\
   360\,b_4^{\rm brane} &= 424\,C^2 + 512\,K_{\rm exc}\,C_{2323} - 432\,K_{\rm exc}^2,\\
   360\,b_4^{\Delta_L} &= 424\,C^2 + 3392\,K_{\rm exc}\,C_{2323} + 3408\,K_{\rm exc}^2,\\
   \Delta(360\,b_4)_{\rm linear} &= 360\operatorname{tr}(E_{\rm bg}\,\Delta E) = -2880\,K_{\rm exc}\,C_{2323},
   \end{aligned}
   $$
   where $\operatorname{tr}(P_C E_{\rm bg}) = -4\,C_{2323}$ and $R_\parallel = q^{ac}q^{bd}C_{abcd} = 2 C_{2323}$ (note $q^{ac}q^{bd}C_{acbd} \equiv 0$). By the Euclidean Gauss equation $R[q] = R_\parallel + |H|^2 - |\mathrm{II}|^2$,
   $$\Delta K_4 = -\frac{1}{2\pi}\int_S R_\parallel\,dA = -2\chi(S) + \frac{1}{2\pi}\int_S\bigl(|H|^2 - |\mathrm{II}|^2\bigr)\,dA.$$
   Specializing to a smooth compact boundaryless **totally geodesic** bolt ($\mathrm{II}=0$; minimality $H=0$ alone does not suffice!) gives $\Delta K_4 = -2\chi(S)$ (`-4` on $S^2$), $K_4^{\rm bare} = \frac{106}{45}\chi(S)$ (`212/45`), and $K_4^{\rm brane} = \frac{16}{45}\chi(S)$ (`32/45`). The quadratic $-432\,K_{\rm exc}^2$ term integrates to $O((n-1)^2/\delta^2)$, obstructing any naive exact finite-$n$ equality $a_4 = 32/45 + 4n$.
4. **Action Variations, Schur Complement, Ghost Tip Caveat, Audit 29 & Embedding/Edge Modes:**
   - $I_{\rm EH}[\mathcal{M}_{n,\epsilon}] + I_{\rm GHY}[r=\epsilon] = I_{\rm EH}[\mathcal{M}_{n,\delta}] + s[g] \neq I_{\rm EH}[\mathcal{M}_{n,\delta}] + (1-n)s[g]$; enforcing stationarity at fixed area genuinely introduces $O_{\rm brane}$ (not double counting) and converts the cut-tube Ch.C natural BC from tachyonic Robin $d'(\epsilon) + \frac{2}{\epsilon}d(\epsilon) = 0$ into pure Neumann $d'(\epsilon) = 0$ (limit-circle channel BCs for Ch.A, Ch.B, and cone ghosts remain to be derived).
   - The single-shared-area-zero-mode Schur complement gives $\det\mathbb{H}_n = \mathcal{J}_n^{-2}\det H_{n,\perp}$ (independent of $L$), shifting both branches equally by $-1$ in $K_4$: bare $(K_4, w_4, c_D, q, c_M) = (212/45, 167/90, 257/90, 257/302, 106/45)$ vs. stabilized metric sector $(32/45, -13/90, 77/90, 77/122, 16/45)$.
   - Channel-by-channel smooth cigar $a_4(\mathcal{M}_1)$ equals $(37, -1, 37, 117, 22)/45$ for (Ch.A, Ch.B, Ch.C, Ch.D, $-2\times$Ghost), differing per channel from conical $K_4$ (toy scalar $D = -\nabla^2 + \lambda/r_s^3$ has $a_4(\mathcal{M}_1)=\frac{1}{45}+\frac{\lambda^2}{6} \neq K_4^{\rm sharp} = \frac{1}{45}-\frac{\lambda}{6}$).
   - **Ghost $A_2$ product-ansatz caveat (OPEN):** $\Delta a_1^{\rm gh}\cdot(\frac{1}{6}R_4 - V_{\rm bg}^{\rm gh}) = (-4)\cdot 0 = 0$ holds **only** under the naive 4D bulk-product ansatz using the 4D Ricci scalar $R_4 = 0$. A codimension-2 ghost tip boundary-condition jump can instead couple to intrinsic $R[q]/6$ (yielding $-4 \cdot \frac{1}{3} = -\frac{4}{3} \neq 0$ on $C_\alpha \times S^2$) or $R_{0101} = R[q]/2 \neq 0$, so the ghost tip sector itself remains an **open** candidate $\chi(S)$ source. Moreover, because the ghost FPS baseline already equals the matched-collar Krein branch (`-10/3`), adding a Krein-minus-Friedrichs jump onto an FPS baseline would double-count it.
   - Under Audit 29's continued-branch convention $f(\alpha) = \alpha B + C(1-\alpha) + J$, $(1 - \alpha\partial_\alpha)f|_1 = C + J$ yields $K_4^{\rm eff} = 242/45$ and $c_M = 121/45$ (`+2/3` above Audit 29's original subtraction `91/45`), remaining a non-physical $C_\alpha \times S^2$ counterfactual grafting diagnostic distinct from a genuine jump discontinuity at $\alpha = 1$.
   - **Isolated Nambu–Goto & once-per-tube edge-mode counting (OPEN):** The isolated minimally coupled two-normal Nambu–Goto Jacobi operator on the Schwarzschild bolt is $D_\xi = -\Delta_{S^2} + 1/b^2$ with $a_2(S^2, D_\xi) = -4/3$ and zero direct mixed coupling to Ch.C $\hat h_{AB}$, so it cannot by itself supply $+4$. **However**, an $n$-independent surface determinant (or flat-direction embedding/gauge-fixing Jacobian) enters **once** per tube in $Z_n$ versus **$n$ times** in $(Z_1)^n$ — giving a constant $X(n) = c$ with $X'(1) = 0$ (which does not change $\partial_n \log W_{\ell,n}|_{n=1}$) yet contributing $X(1) - X'(1) = c$ to replica entropy $(1 - n\partial_n)$ (and in the normalized ratio $Z_n / Z_1^n$ contributing $(1-n)c \propto (1-n)\chi(S)$, the Kabat / Donnelly–Wall edge-mode mechanism). Therefore $n$-independence of $D_\xi$ does **not** rule out an edge-mode contribution, and flatness ($X'(1) = -4$) must be tracked alongside single-copy normalization ($X(1)$); the complete embedding, edge, and BRST-ghost sector remains **open**.

### 3.3 Excised-Tube Lemma, Two Robin Counterexamples & Corrected Warped Checks (`warped_tube_and_bdy.py`)

1. **Sign-Locked Vassilevich `hep-th/0306138` Eq. `(5.33)`:** Verified via $B^4$ (`-1/180`, `+29/180`, `-1/180`), conformal scalar on geodesic cap $B_{\theta_0} \subset S^4$ (identically `-1/180` for all $\theta_0$, uniquely locking $R_{abab}^{\rm Vass} = -k_{ab}$), and Maxwell E–M duality (`-31/90` on $B^4$; $-\frac{16\alpha}{315\epsilon^2} + \frac{377\alpha}{945}$ on excised Schwarzschild).
2. **Sharp Excised-Tube Lemma & Two Explicit $\alpha$-Dependent Robin Counterexamples:**
   - For every **replica-independent** local geometric BC (Dirichlet, Neumann, $\alpha$-independent Robin $S_I = s_I/\epsilon$, Vector Absolute/Relative), $a_4^{\rm bdy}(\alpha,\epsilon) = \alpha F(\epsilon) \implies (1-\alpha\partial_\alpha)a_4^{\rm bdy}|_{\alpha=1} = 0$ identically (net Graviton $- 2\times$ Ghost: $-\frac{4\alpha}{315\epsilon^2}-\frac{16\alpha}{945}$ Dirichlet; $-\frac{4\alpha}{45\epsilon^2}-\frac{16\alpha}{135}$ Neumann).
   - **Critical scope limit:** In the local $t \ll \epsilon^2$ regime, this same lemma yields $K_4 = 0$ (neither $212/45$ nor $32/45$), so it does **not** rule out non-local winding modes ($t \gtrsim \epsilon^2$) or $\alpha$-dependent boundary conditions.
   - **Counterexample (a) — UV-finite $\alpha$-dependent scalar Robin:** $S_\alpha = \lambda(\alpha^2 - 1)\epsilon/b^2$ gives
     $$(1 - \alpha\partial_\alpha)a_4^{\rm bdy}\big|_{\alpha=1} = -\frac{8\lambda}{15} + O(\epsilon^2/b^2)$$
     (equal to $+4$ for $\lambda = -15/2$).
   - **Counterexample (b) — Krein-like $\alpha$-dependent Robin via $720\,S\,E$:** $S(\alpha) = \sigma(\alpha)/\epsilon$ with $\sigma(1)=0$ (e.g. $-\nu(\alpha)/\epsilon$) enters Vassilevich Eq. `(5.33)` through
     $$\frac{1}{360(4\pi)^2}\int_{\partial\mathcal{M}} 720\,\operatorname{tr}(S E)\,dA = \alpha\,\sigma(\alpha)\cdot\frac{1}{4\pi}\int_S \operatorname{tr}(E_{\rm bg})\,dA + O(\epsilon^2),$$
     whose $(1 - \alpha\partial_\alpha)|_{\alpha=1}$ response is $-\sigma'(1)\operatorname{tr}(E_{\rm bg}) \neq 0$ whenever $\sigma'(1)\operatorname{tr}(E_{\rm bg}) \neq 0$ (e.g. $+8$ for Ch.A with $\sigma(\alpha) = -2(1/\alpha - 1)$ and $\operatorname{tr}(E_{\rm bg}) = -4$).
   *(Diffeomorphism-invariant gravitational BCs with tangential derivatives also carry strong-ellipticity caveats per Avramidi–Esposito `hep-th/9708163`.)*
3. **Corrected 4D Warped Schwarzschild Expansion:** Keeping exact $f = f_\delta(1 - r^2/6 + \dots)$ gives $-f''/f = K_{\rm exc} + 1 + \frac{2}{3}\eta + O(r^2)$ ($\eta = r f_\delta'/f_\delta - 1 = O(1-\alpha)$), yielding $V_C^{\rm EH} = (2K_{\rm exc} + 2 + \frac{1}{3}\eta)I_2$, $V_C^{\rm brane} = (2 + \frac{1}{3}\eta)I_2$, Ch.D block $\begin{pmatrix}-2-\eta & 2+\eta \\ 2+\eta & -2-\eta\end{pmatrix}$ (zero $K_{\rm exc}$ entry), $V_{\rm warp} = O(r^2/b^4)$, and exact $360\,b_4^{\rm EH} = 528 K_{\rm exc}^2 + 152 K_{\rm exc}\eta + 3392 K_{\rm exc} + \frac{806}{3}\eta^2 + \frac{11872}{3}\eta + 5088$ vs. $360\,b_4^{\rm br} = -432 K_{\rm exc}^2 - 488 K_{\rm exc}\eta + 512 K_{\rm exc} + \frac{806}{3}\eta^2 + \frac{11872}{3}\eta + 5088$. Because $K_{\rm exc}\eta = O((1-\alpha)^2)$, the first-order $\Delta K_4 = -4$ is unchanged.
4. **Corrected $S^2$ $\ell=2$ Rough Laplacian & Projected Ch.C Stretched-Grid Check:** Direct covariant differentiation of $T_{AB} = \operatorname{diag}(\sin^2\theta, -\sin^4\theta)$ on unit $S^2$ proves $-\nabla^2 T = 2 T$ (eigenvalue $\ell(\ell+1)-4 = 2$, so the angular term in the projected Ch.C radial block is $+2/R_s^2$). Using $+2/R_s^2$ ($N=1200$, $R_{\max}=2$, $t=0.2$), on $\alpha=0.75$ the lowest eigenvalues reach `4.689590` (brane) and `4.784922` (bare) at $\delta=10^{-5}$ with $\Delta\operatorname{Tr}$ shrinking monotonically from `-0.06100` ($\delta=10^{-1}$) to `-0.01681` ($\delta=10^{-5}$), while on $\alpha=1.25$ $\lambda_0^{\rm brane} \approx 4.69 > 0$ and $\lambda_0^{\rm off} = -104.52$ at $\delta=0.0125$ ($\delta^2\lambda_0^{\rm off} = -0.01633$). This checks the **projected Ch.C radial block** only, not the full coupled 4D warped tensor spectrum.

---

## 4. Mandatory Caveats & Explicit Scope Limits

1. **Local heat coefficient vs. complete path integral:** Separate the local heat-kernel coefficient $a_4$, the primed determinant $\det'$, and the complete fixed-area path-integral logarithm $\log W_{\ell,n}(s)$.
2. **First-order response vs. finite angle:** $\partial_n a_4^{\rm brane}|_{n=1} = +4$ is established only through first order in $n - 1$; quadratic $-432 K_{\rm exc}^2$ terms obstruct any naive exact finite-$n$ equality $a_4 = 32/45 + 4n$.
3. **Order of limits & variational vs. weak-coupling bounds:** Always track the order of $n \to 1$, $\delta \to 0$, and $t \to 0$; the Ch.C logarithmic trial requires $L > R_0 e^{\alpha/(2(\alpha-1))}$ (and $\delta \ll b\,e^{-\alpha/(2(\alpha-1))}$ for the 4D lift, with exponentially small shallow-well scaling being the classical 2D Simon 1976 regime rather than proved by a single trial here), and finitely many negative modes at fixed $\delta \propto b$ leave $\zeta(0)$ unchanged.
4. **Regulator-level area Hessian & BRST domains:** Integrated action variations for regular perturbations do not establish pointwise equivalence between a point-supported codimension-2 area Hessian ($H^1$-critical) and a smooth collar potential $-2K_{\rm exc}P_C$, and the Krein-ghost Ch.D obstruction proves formal Ch.A intertwining does not imply full BRST domain compatibility.
5. **Collar-scale vs. global Schwarzschild modes:** Product-collar nonnegativity for $O_{\rm EH} + O_{\rm gf} + O_{\rm brane}$ rules out $O(\delta^{-2})$ collar instabilities on regular form domains, not global $O(b^{-2})$ Schwarzschild modes (e.g. Gross–Perry–Yaffe).
6. **Excess-angle covers vs. deficit-angle quotients:** Distinguish branched replica covers ($n = \alpha > 1$) from conical-deficit orbifold quotients ($0 < \alpha < 1$), which differ in variational tension sign and Krein/Friedrichs selection.
7. **Spin covariance & ensemble identification:** The conversion $c_M = K_4/2$ relies on the nondegenerate spin-covariance assumption, and numerical equality of Euclidean Euler integrals does not identify Chandrasekaran's Lorentzian interior fluctuation space with Sen's asymptotically flat mixed ensemble.
8. **Bookkeeping vs. continuum obligations:** Exact symbolic/rational theorems and finite-dimensional or projected checks do not discharge continuum spectral convergence, non-local winding ($t \gtrsim \epsilon^2$), ghost tip coupling, or once-per-tube edge/embedding path-integral obligations.

**Explicitly NOT claimed:** Complete fixed-area flatness is **not** disproved; dynamical brane embedding / once-per-tube edge modes are **not** excluded; the ghost tip sector is **not** proved to have $\Delta A_2^{\rm gh} = 0$ beyond the naive 4D $R_4=0$ product ansatz; the Krein flip is **not** claimed to preserve full BRST; $c_M = 16/45$ is **not** proved to be the unique physical answer; all local gravitational boundary conditions are **not** claimed to have zero replica response (and the local $t \ll \epsilon^2$ tube lemma yields $K_4 = 0$, not ruling out $t \gtrsim \epsilon^2$); minimality $H=0$ alone does **not** suffice for $\Delta K_4 = -2\chi(S)$; and the projected radial table does **not** verify the full 4D coupled warped tensor spectrum.
