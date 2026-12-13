# Audit 33 — Corner Dirac Locus, Certified $\mathbb{H}^2$ Darboux PDE CAP, and General-$D$ Two-Corner Superselection (`Q02` / `A08`)

**Campaign:** `001-chandrasekaran-2611.34924` · **Claims:** `C01`, `C02` (`Q02`, `A08`, `T04`) · **Date:** `2026-12-13T10:00Z` · **Contract tier:** `certified_computation` · **AI-assistance disclosure:** Authored with AI assistance (Antigravity / Gemini) and verified end-to-end by exact symbolic algebra, division-free integer Bareiss elimination, and certified interval arithmetic.

## Primary Sources & Scope

Every equation, sign, and structural statement below was read directly from the primary texts prior to coding:

1. **V. Chandrasekaran**, `arXiv:2611.34924v4` (*An algebraic quantization of gravity from the null cone*): Sec. 3 Eqs. `(3.3)–(3.5)`, `(3.15a)–(3.18)`, `(3.34)`, `(3.42a)–(3.45)`, `(3.62)–(3.64)`; App. A.2 Eqs. `(A.14)–(A.18)`; App. A.4 Eqs. `(A.43)–(A.48b)` (pp. 76–77); App. B.1 Eq. `(B.1)`. All cited `v2` App. A.4 equations match `v4` tag-for-tag.
2. **D. S. Ageev**, `arXiv:2612.15375v1` (*On the Null-Cone Description of Gravity with Matter in Higher Dimensions*): App. B.1–B.3 Eqs. `(B.1)–(B.20)` (pp. 95–98).
3. **O. Hrytseniak, L. Mrini, A. Riello, and M. Schiavina**, `arXiv:2612.10036v1` (*Reduction and Superselection of General Relativity on a Null Surface with Boundary*): Main Theorems A & B, Sec. 6.1–6.4 Eqs. `(73)–(82)`, and Sec. 7.1–7.3 Prop. 7.3, Def. 7.5, Prop. 7.8, Remark 7.9.
4. **J. E. Santos**, `arXiv:2612.00157v1` (*Symmetric hyperbolicity for Bondi–Sachs cone–worldtube evolution*): verified abstract/main theorem regarding second radial derivatives and full angular gradients required for 4D Bondi–Sachs cone–worldtube symmetric hyperbolicity on general smooth backgrounds.
5. **In-repo baselines:** [Audit 05](../05-finite-cap-rim/PROOF.md), [Audit 18](../18-t04-spacelike-cap-and-corner-dirac/PROOF.md), and [Audit 20](../20-v2-c01-c02-darboux-pde-and-cocycle/PROOF.md) for 1:1 convention and symbol matching.

**Layer 1 witnesses:** 20 flat top-level `pytest` functions across `test_corner_dirac_locus.py` (7), `test_darboux_pde_cap.py` (7), and `test_cap_superselection.py` (6), built on four modular Python engines (`bareiss_int.py`, `corner_dirac_locus.py`, `darboux_pde_cap.py`, `cap_superselection.py`). Dependencies are strictly Python `stdlib`, `numpy`, `sympy`, `mpmath`, and `pytest` (**zero `scipy`**). Every suite witness passes under `-W error`, and blind mutation testing achieves **50/50 assertion kills** (see [MUTATION_AUDIT.md](./MUTATION_AUDIT.md)).

---

## Part I — Global Semialgebraic & Exact-Integer Bareiss Classification of the Corner Dirac Locus

### 1.1 Sector A: Exact Global $O(4)\times O(3)$ Invariant Factorization

In first-order gravity (`v4` Eqs. `(3.4), (3.34)` and Audit 18 Sector A), pulling back $\theta_M = B_{IJ} \wedge \delta \omega^{IJ}$ to a 3D slice with $4\times 3$ coframe matrix $e = (e^I_a)$ yields $\Theta = P(e)\cdot d\omega$ with $P^c_{IJ} = \epsilon^{abc} \epsilon_{IJKL} e^K_a e^L_b$ (18 components) and $18\times 12$ Jacobian $J(e) = \partial P / \partial e$. The 24 second-class constraints $C = (p_e, \Phi = J^T(\pi - P(e)))$ have $24\times 24$ skew-symmetric bracket matrix
$$M(e, \pi) = \{C, C\} = \begin{pmatrix} 0 & -D^T \\ D & 0 \end{pmatrix}, \qquad D(e, \pi) := \partial_e \Phi, \qquad D\big|_{\pi = P(e)} = -J(e)^T J(e),$$
so $\operatorname{Pf}(M) = \pm \det(D)$ and $\det(M) = (\det D)^2$.

Because $B_{IJ} \mapsto \Lambda^2 U \cdot B$ and $V$ act orthogonally under $O(4)\times O(3)$, the singular value decomposition $e = U \Sigma V^T$ with $\Sigma = \begin{pmatrix} 0 \\ \operatorname{diag}(s_1, s_2, s_3) \end{pmatrix}$ determines $\det(J^T J)$ globally in terms of the three Gram invariants of $G_e = e^T e$:
$$I_1 = \operatorname{tr}(G_e), \qquad I_2 = \operatorname{tr}(\operatorname{adj} G_e), \qquad I_3 = \det(G_e) = \sum_{I=0}^3 N_I(e)^2,$$
where $N_I(e) = (-1)^I \det(e_{\hat I})$ is the Plücker normal covector (Cauchy–Binet identity). Exact symbolic computation (`test_ultralocal_gram_determinant_global_o4_o3_invariant_factorization`) proves the global identity on all of $\mathbb{R}^{4\times 3}$:
$$\det\!\big(J(e)^T J(e)\big) = 2^{26}\, I_3^3\, (I_1 I_2 - I_3) \ge 2^{29}\, I_3^4 \ge 0,$$
where the lower bound follows from AM–GM ($I_1 I_2 - 9 I_3 \ge 0$, with equality iff $e$ is isotropic $s_1 = s_2 = s_3$). Consequently, **on shell ($\pi = P(e)$), $\mathrm{rank}\, J(e) = 12$ and $\mathrm{rank}\, M = 24$ globally if and only if $\det(e^T e) > 0$, i.e., $\mathrm{rank}(e) = 3$, independent of Lorentzian signature** (spacelike, null, or timelike).

### 1.2 Physical Null-Cone Coframe Stratification (Exact Integer Bareiss)

Parameterizing a null-cone slice coframe with null generator $\ell = (\beta, \beta, 0, 0)^T$ ($\eta(\ell, \ell) = 0$, boost pairing $\rho_{n\ell} := -n_0\cdot \ell = \sqrt{2}\beta$ against $n_0 = (1,-1,0,0)^T/\sqrt{2}$) and transverse 2-sphere metric $q_{AB}$ ($\det q = a^2 c^2$, $\operatorname{tr} q = a^2 + b^2 + c^2$) yields (`test_null_cone_coframe_factorization_and_on_shell_rank_drop_strata`):
$$\det(J^T J) = 2^{26}\, \rho_{n\ell}^6\, (\det q)^3\, (\operatorname{tr} q)\, \Big(\rho_{n\ell}^4 + \rho_{n\ell}^2 \operatorname{tr} q + \det q\Big).$$

Every stratum is certified via our exact division-free integer Bareiss kernel (`bareiss_int.py`: zero floats, exact Sylvester divisibility checks, certified $r\times r$ minor determinants, and exact skew-Bareiss Pfaffian satisfying $\operatorname{Pf}(M)^2 = \det(M)$):

| Coframe configuration / stratum | $\mathrm{rank}(e)$ | $\mathrm{rank}(J)$ | $\mathrm{rank}(D)$ | $\mathrm{rank}(M)$ | Physical interpretation |
|---|---|---|---|---|---|
| Spacelike, null, timelike, isotropic, dense integer | 3 | 12 | 12 | 24 | Regular non-degenerate physical slice |
| Null bifurcation / marginally trapped ($\theta_{(\ell)}=0, q>0, \ell\neq 0$) | 3 | 12 | 12 | 24 | **Regular ultralocally** (chart breaks only in areal $v$, not $J$) |
| Null-generator collapse ($\rho_{n\ell} = 0$, $q > 0$) | 2 | 9 | 9 | 18 | Unphysical generator degeneracy |
| 1D caustic / transverse pinch ($\sqrt{q} = 0$, $\operatorname{tr} q > 0$) | 2 | 9 | 9 | 18 | Unphysical caustic collapse |
| Isotropic apex / vertex collapse ($\sqrt{q} = \operatorname{tr} q = 0$, $\ell \neq 0$) | 1 | 6 | 6 | 12 | Unphysical vertex pinch (removed by finite cap $v = \epsilon > 0$) |
| Total coframe collapse ($e = 0$) | 0 | 0 | 0 | 0 | Unphysical zero coframe |

### 1.3 Complete Off-Shell Rank-Drop Hypersurfaces ($\pi = \lambda P(e)$)

Audit 18 identified a single off-shell rank-drop locus ($\lambda = 3$, the Euler dilatation locus where $\mathrm{rank}\, M = 22$) and observed full rank 24 at $\lambda = 2$ on its three anisotropic rational coframes. Computing the exact symbolic determinant $\det(D(e, \lambda P(e)))$ on the SVD normal form uncovers **all four off-shell rank-drop families** (`test_off_shell_dirac_locus_complete_factorization_and_isotropic_coalescence`, `test_off_shell_anisotropic_shear_and_quadratic_hypersurfaces_bareiss`):
$$\det\!\big(D(e, \lambda P(e))\big) = 2^{24}\, (\lambda - 3)\, (I_1 I_2 - I_3)\, \prod_{\{i,j,k\}=\{1,2,3\}}\!\Big((\lambda - 1)^2 s_i^2 s_j^2 - s_k^4\Big)\, \Big[2 I_3 \lambda^2 + (\lambda - 1)(I_1 I_2 - 9 I_3)\Big].$$

1. **Universal Euler dilatation locus:** $\lambda = 3$ ($\mathrm{rank}\, D = 11$, $\mathrm{rank}\, M = 22$ for every rank-3 coframe).
2. **Six anisotropic shear hypersurfaces:** $\lambda = 1 \pm s_k^2 / (s_i s_j)$. On any **isotropic** coframe ($s_1 = s_2 = s_3 = s > 0$), $\det D = 2^{28} s^{24} \lambda^5 (\lambda - 3)(\lambda - 2)^3$, so the shear hypersurfaces coalesce at **$\lambda = 2$ ($\mathrm{rank}\, D = 9$, $\mathrm{rank}\, M = 18$)** and **$\lambda = 0$ ($\mathrm{rank}\, D = 7$, $\mathrm{rank}\, M = 14$)** — a rank drop at $\lambda = 2$ invisible to Audit 18's anisotropic rational samples.
3. **Quadratic hypersurface $Q(\lambda) = 2 I_3 \lambda^2 + (\lambda - 1)(I_1 I_2 - 9 I_3) = 0$:** For every anisotropic rank-3 coframe ($I_1 I_2 > 9 I_3$), $Q(\lambda) = 0$ has one real root inside $(0, 1)$ and one negative root. On the exact rational coframe $\operatorname{diag}(2, 1, 1)$, $Q(\lambda) = 2(4\lambda - 3)(\lambda + 3)$ gives exact Bareiss-certified rank drops at $\lambda = 3/4 \in (0, 1)$ ($\mathrm{rank}\, M = 22$), shear roots $\lambda \in \{1/2, 3/2\}$ ($\mathrm{rank}\, M = 20$) and $\lambda = 5$ ($\mathrm{rank}\, M = 22$), and the shear–quadratic intersection $\lambda = -3$ ($\mathrm{rank}\, M = 20$).
4. **Strict separation from on-shell $\lambda = 1$:** Whenever $\mathrm{rank}(e) = 3$, every off-shell degeneracy lies at strictly positive distance from $\lambda = 1$, approaching $\lambda = 1$ only as the coframe pinches ($s_{\min}/\sqrt{s_{\mathrm{mid}} s_{\max}} \to 0$).

### 1.4 Sector B: Exact $12\times 12$ Corner + Radiative Dirac Pfaffian & Positivity

For Audit 18's Sector B ($\Theta = K_+ d\Gamma_R - K_- d\Gamma_L + K_+(\alpha - 2 dJ)$ on $n$ uniform hat modes in $[b, 1]$, plus $\Delta K = 0$ and $\Gamma_L = 0$), the $(n+6)\times(n+6)$ skew-symmetric constraint bracket matrix $M_B$ is **$12\times 12$ at $n = 6$**. Exact symbolic factorization (`test_sector_b_12x12_corner_radiative_pfaffian_and_real_positivity`) yields:
$$\det M_B^{(2)} = \frac{K_+^2 (b^2 + b + 1)^2}{36}, \qquad \det M_B^{(4)} = \frac{K_+^4 (b^2 + 7b + 19)^2 (19b^2 + 7b + 1)^2}{8{,}503{,}056},$$
$$\det M_B^{(6)} = \frac{K_+^6 (b^2 + 13b + 61)^2 (19b^2 + 37b + 19)^2 (61b^2 + 13b + 1)^2}{11{,}390{,}625{,}000{,}000}.$$
Every quadratic factor in $b$ has strictly negative discriminant ($\Delta = -3, -27, -75 < 0$) and explicit sum-of-squares positivity over all $b \in \mathbb{R}$. Exact Bareiss verification (`test_sector_b_bareiss_rank_drop_at_area_collapse_and_odd_mode_staggered_kernel`) certifies that:
- For even $n \in \{2, 4, 6\}$, **$K_+ = \varrho_S^2/(8\pi G_N) = 0$ (corner area collapse $\sqrt{q} = 0$) is the unique real rank-drop locus**, dropping $\mathrm{rank}(M_B)$ from $8, 10, 12$ down to $6$ (radiative block decouples).
- For odd $n \in \{3, 5\}$, $\det M_B \equiv 0$ identically ($\mathrm{rank}\, M_B = 8, 10$, dropping by $1$ from $9, 11$) due to the staggered zero mode $\nu$ approximating $1/v$, the finite-element shadow of the continuum boundary-completion datum $k_\partial$ in `(A.36)`.

---

## Part II — Certified `mpmath.iv` Banach-Ball CAP of `v2`/`v4` App. A.4's Nonlinear $\mathbb{H}^2$ Darboux PDE

### 2.1 Simplex-Weighted Wiener Algebra $\mathcal{A}_\nu$ & Exact Cubic Reformulation

On the characteristic triangle $T_\varepsilon = \{r, l \ge 0,\; r + l \le a = 1 - \varepsilon\}$ with $w = 1 - r - l \in [\varepsilon, 1]$ and $\mathbb{H}^2$ metric `Eq. (4.15c)` $g = \operatorname{diag}(1, e^{2 Z^1})$, Chandrasekaran's `Eq. (A.44)` reads
$$\partial_r \partial_l Z^1 - e^{2 Z^1} (\partial_r Z^2)(\partial_l Z^2) = \frac{\partial_r Z^1 + \partial_l Z^1}{w}, \qquad \partial_r \partial_l Z^2 + (\partial_r Z^1)(\partial_l Z^2) + (\partial_l Z^1)(\partial_r Z^2) = \frac{\partial_r Z^2 + \partial_l Z^2}{w}.$$

Rescaling $\tilde r = r/a$, $\tilde l = l/a$ ($\tilde r + \tilde l \le 1$) and introducing $u^\alpha = \partial_{\tilde r} Z^\alpha$, $v^\alpha = \partial_{\tilde l} Z^\alpha$, $E = e^{2 Z^1}$, and $W(\tilde r, \tilde l) = a / (1 - a(\tilde r + \tilde l))$, `Eq. (A.44)` converts without approximation into the exact cubic integral fixed-point operator $F(x) = x - x_0 - \mathcal{T}(x) = 0$ on $X = \mathcal{A}_\nu^5$:
$$\begin{aligned}
F_1(x) &= u^1 - u_0^1 - I_{\tilde l}\big[W(u^1 + v^1) + E u^2 v^2\big], &
F_3(x) &= v^1 - v_0^1 - I_{\tilde r}\big[W(u^1 + v^1) + E u^2 v^2\big], \\
F_2(x) &= u^2 - u_0^2 - I_{\tilde l}\big[W(u^2 + v^2) - u^1 v^2 - u^2 v^1\big], &
F_4(x) &= v^2 - v_0^2 - I_{\tilde r}\big[W(u^2 + v^2) - u^1 v^2 - u^2 v^1\big], \\
F_5(x) &= E - E_0 - I_{\tilde r}\big[2 E u^1\big],
\end{aligned}$$
where $\mathcal{A}_\nu$ is the simplex-weighted Wiener Banach algebra (`test_simplex_wiener_algebra_and_bit_exact_radix_int64_matmul`):
$$\|f\|_\nu := \sum_{m, n \ge 0} |f_{m, n}|\, \frac{\nu^{m+n}}{\binom{m+n}{m}} \qquad (\nu > 1,\; a\nu < 1), \qquad \|x\|_X := \sum_{c=1}^4 \|x_c\|_\nu + \gamma_5 \|x_5\|_\nu.$$

Key exact properties proved and verified:
- **Banach algebra:** Vandermonde's identity $\binom{m_1+m_2+n_1+n_2}{m_1+m_2} \ge \binom{m_1+n_1}{m_1}\binom{m_2+n_2}{m_2}$ implies $\|fg\|_\nu \le \|f\|_\nu \|g\|_\nu$.
- **Uniform real-analytic triangle control:** $\sup_{(r, l) \in T_\varepsilon} |f(r/a, l/a)| \le \|f\|_\nu$ by the binomial theorem.
- **Exact pole norm & tail:** $\|W\|_\nu = a / (1 - a\nu)^2$ (capturing the sharp $\varepsilon^{-2}$ scaling of `(A.47)` as $\nu \to 1^+$), with exact closed-form tail $\|W_{>M}\|_\nu$.
- **Exact integral compactness & causality:** $\|I_{\tilde r} \pi_{\ge k}\| = \|I_{\tilde l} \pi_{\ge k}\| = \nu/(k + 1)$, and $\Pi_N D\mathcal{T}(\bar x)\Pi_\infty \equiv 0$ identically!
- **Zero-heuristic rigor for $Z_0$:** Choosing $A_N = 2^{-28} A_{\mathrm{int}}$ as an exact dyadic rational matrix and enclosing the exact `mpmath.iv` Jacobian $J_N \subset 2^{-28} J_{\mathrm{int}} \pm 2^{-40} R_{\mathrm{int}}$, both $2^{56} I - A_{\mathrm{int}} J_{\mathrm{int}}$ and $|A_{\mathrm{int}}| R_{\mathrm{int}}$ are computed **bit-exactly** in `int64` via radix-$2^{18}$ limb arithmetic with pre-matmul overflow guards, eliminating all floating-point BLAS assumptions.

### 2.2 Certified Banach-Ball Enclosures & Large-Shear Breakdown

All runs below use $\varepsilon = 0.5$, $\nu = 1.01$, $\gamma_5 = 0.25$, 30-digit `mpmath.iv`, and verify $Z_0 < 1$, $1 - Z_1^{\mathrm{tot}} > 0$, and $p(r_*) = Y_0 + (Z_1^{\mathrm{tot}} - 1) r_* + Z_2(r_*) r_*^2 < 0$:

| Case (Goursat data on $T_{0.5}$) | $N$ | $Y_0$ | $Z_0$ (bit-exact) | $Z_1^{\mathrm{tot}}$ | $Z_2(r_*)$ | Certified $r_*$ | $p(r_*)$ | Status |
|---|---|---|---|---|---|---|---|---|
| Asymmetric curved, $\delta = 0.15$ | 14 | $1.01\times 10^{-3}$ | $5.28\times 10^{-7}$ | $0.3278$ | $44.83$ | $3.00\times 10^{-3}$ | $-6.05\times 10^{-4}$ | **CERTIFIED** |
| Asymmetric curved, $\delta = 0.15$ | 16 | $3.22\times 10^{-4}$ | $5.94\times 10^{-7}$ | $0.2914$ | $44.75$ | $9.10\times 10^{-4}$ | $-2.85\times 10^{-4}$ | **CERTIFIED** |
| Exact $\mathbb{H}^2$ geodesic, $\delta = 0.15$ | 14 | $1.29\times 10^{-3}$ | $5.74\times 10^{-7}$ | $0.3445$ | $72.69$ | $3.93\times 10^{-3}$ | $-1.65\times 10^{-4}$ | **CERTIFIED** |
| Asymmetric curved, $\delta = 0.30$ | 16 | $6.69\times 10^{-4}$ | $6.62\times 10^{-7}$ | $0.3619$ | $67.47$ | $2.10\times 10^{-3}$ | $-3.72\times 10^{-4}$ | **CERTIFIED** |
| Asymmetric curved, $\delta = 0.65$ | 14 | $5.19\times 10^{-3}$ | $6.55\times 10^{-7}$ | $0.6474$ | $148.52$ | — | $> 0$ | Breakdown ($4 Y_0 Z_2 > (1-Z_1)^2$) |

- **Exact closed-form geodesic containment** (`test_darboux_pde_cap_encloses_exact_curved_hyperbolic_geodesic_solution`): For the exact curved 2D solution $Z = (\log\cosh U, \tanh U)$ with $w U = \delta(r(1-r) + l(1-l))$, all 7 exact fields $(Z^1, Z^2, u^1, u^2, v^1, v^2, E)$ lie strictly inside the certified `mpmath.iv` boxes at 5 interior and hypotenuse points.
- **Certified hypotenuse canonical pair & `(A.47)` bounds** (`test_darboux_pde_cap_hypotenuse_canonical_pair_and_a47_derivative_bounds`): Verifies outer-cut matching $Q(0) = z_R(\varepsilon)$, $Q(a) = z_L(\varepsilon)$, single-cone reflection symmetry, the forward bound $|\partial_r Z|_g, |\partial_l Z|_g \le M_0/\varepsilon^2$, and strict separation of curved $\mathbb{H}^2$ momentum $P_2$ and norm $|\partial_r Z|_g$ from flat-metric formulas at $\delta = 0.30$.

### 2.3 Regularity Contrast with Santos (`arXiv:2612.00157v1`)

App. A.4's Darboux PDE `(A.44)` is strictly **ultralocal in angle $y \in S^2$** (zero angular derivatives $\partial_A$), closing on first radial derivatives $(\partial_r Z, \partial_l Z)$ per generator. In contrast, symbolic Ricci computation on Chandrasekaran's full 4D Bondi–Sachs metric `App. B.1 Eq. (B.1)` ($ds^2 = -F dt^2 - 2 dt dr + q_{AB}(dy^A + V^A dt)(dy^B + V^B dt)$ with $N = 1$, $V^2 = 0$, $q = \operatorname{diag}(q_{11}, q_{22})$) proves (`test_santos_bondi_sachs_second_radial_and_angular_regularity_obstruction`):
- Principal second-derivative terms in $R_{xx}$ carry exact coefficients $+1$ on $\partial_t \partial_r q_{11}$, $-F/2$ on $\partial_r^2 q_{11}$, $-V^1$ on $\partial_r \partial_x q_{11}$, $-1/(2 q_{22})$ on $\partial_x^2 q_{22}$ and $\partial_y^2 q_{11}$, and $-q_{11}$ on $\partial_r \partial_x V^1$.
- Commuting $\partial_x$ with the radial characteristic operator $L = \partial_t - (F/2)\partial_r - V^1 \partial_x$ acting on $\partial_r q_{11}$ generates exact source terms $-(\partial_x F / 2)\partial_r^2 q_{11} - (\partial_x V^1)\partial_r \partial_x q_{11}$.

Thus, on general non-axisymmetric smooth backgrounds ($\partial_A F \neq 0$ or $\partial_A V^B \neq 0$), closing a symmetric-hyperbolic cone–worldtube evolution requires evolving a **second radial derivative** ($\partial_r^2 q_{AB}$) together with **full angular gradients** — matching **Santos `arXiv:2612.00157v1`** and showing concretely that App. A.4's ultralocal shear-only regularity is strictly weaker than 4D characteristic-evolution regularity.

---

## Part III — General-$D$ Finite-Cap Admissibility & Two-Corner Superselection Reconciliation

### 3.1 General-$D$ ($D = n + 2$) Rim Two-Form & Admissibility Criterion (`Ageev App. B.1`)

Across $D = 4, 5, 6$ ($n = 2, 3, 4$) on a curved $\mathbb{H}^2$ target (`test_ageev_general_d_b2_b3_identity_and_fixed_area_rim_annihilation`, `test_general_d_closure_defect_and_audit05_1_over_256_specialization`, `test_general_d_a18_rim_two_form_admissibility_and_cutoff_scaling`):
1. **Exact Ageev `(B.1)–(B.4)` identity:** $\delta\Theta_N$ reproduces `(B.3)` identically for both fixed physical cap area ($a_S b_-^n = C_{\mathrm{cap}} \implies \delta b_- = -(b_-/n)\delta\log a_S$), fixed fractional radius ($b_- = \epsilon$), and a shear-dependent moving rim ($b_- = \tfrac{1}{2} + c_1/10$, pinning $\mu = (n-1)/v + \kappa$ via exact zero-shear bracket value $+1/10$ at $n = 3$).
2. **Fixed physical area annihilates the rim obstruction; free fractional radius leaves an exact defect:**
   - Under $a_S b_-^n = C_{\mathrm{cap}}$, the lower-cap bracket vanishes identically and $d\Omega_{\mathrm{literal}}^{(n)} = 0$ for every $n \ge 2$.
   - Under fixed fractional radius $b_- = \epsilon$, Audit 05's polynomial shear family has exact closure defect
     $$d\Omega_{\mathrm{literal}}^{(n)} = -d R_{\mathrm{frac}}^{(n)} = \frac{\epsilon^{n+1}(\epsilon - 1)^4}{n} \neq 0, \qquad d\big(\Omega_{\mathrm{literal}}^{(n)} + R_{\mathrm{frac}}^{(n)}\big) = 0,$$
     evaluating at $\epsilon = \tfrac{1}{2}$ to **$+1/256$ ($D=4$, Audit 05)**, **$+1/768$ ($D=5$)**, and **$+1/2048$ ($D=6$)**.
3. **General-$D$ Eq. `(A.18)` rim two-form:** On the vacuum log family $L = \frac{\alpha^2}{2n}\log v$, $-2\, d\log(-n_C\cdot\ell) \wedge d\mu_C$ has fixed-fraction $(A, \alpha)$ component $-\frac{\alpha}{n} b^n \log b = \Theta(b^n |\log b|)$ (not $O(b^n)$) and tilting component $b^n/\tau$, vanishing **if and only if** $d\log(-n_C\cdot\ell) \wedge d\mu_C = 0$ (satisfied by either fixed physical cap area $A b^n = C_{\mathrm{cap}}$ or fixed boost tilt $\tau = 2 e^{L(b)}$).

### 3.2 Two-Corner Coadjoint Superselection (`Hrytseniak–Mrini–Riello–Schiavina arXiv:2612.10036v1`)

1. **Exact ADM-compatible reconciliation of `Eq. (A.18)`** (`test_adm_compatible_corner_form_reconciles_a18_and_superselection_leaves`): Gluing a bounded null surface $N$ to spacelike caps (`Prop. 7.3`, `Def. 7.5(c)`) adds the corner two-form $-\oint_{\partial N} \delta \varepsilon_C \wedge \delta\lambda$ with $\lambda = \log(-\sqrt{2}\, n_\mu \ell^\mu)$ — identical to Chandrasekaran `Eq. (A.18)` up to the constant $\log\sqrt{2}$. Under boost-shift transformations (`Prop. 7.8`), the bulk shift $+\delta\varepsilon_C\wedge\delta\alpha_g$ cancels the corner shift identically. Imposing $d\lambda_{C^-}\wedge d\varepsilon_{C^-} = 0$ at the cap rim (either fixed physical cap area $\delta\varepsilon_{C^-} = 0$, pinning the $C^-$ coadjoint-orbit area label, or frozen cap normal $\delta\lambda_{C^-} = 0$, `Remark 7.9`) eliminates the extraneous cap-rim edge mode and isolates a cleanly defined symplectic leaf.
2. **Flux algebra, coadjoint orbits, vorticity, and KKS two-form** (`test_hrytseniak_flux_algebra_coadjoint_action_vorticity_and_kks_form`): Verified symbolically on $S^2$: semidirect Jacobi identity of $\mathfrak{diff}(S^2) \ltimes C^\infty(S^2)$, coadjoint representation `Eq. (73)`, exact boost-invariance of vorticity $F_\pi = d\pi / \varepsilon_C$, exact divergence identity proving stabilizer invariance of the KKS two-form `Eq. (82)`, vanishing total vorticity on $S^2$, and exact Arnold–Khesin restriction $\int_{S^2} P([X_\psi, X_\chi]) = -\int_{S^2} F_\pi \{\psi, \chi\}_{E_0} E_0 = -\pi^2/2$.
3. **Two-corner Damour decoupling & Raychaudhuri BVP** (`test_hrytseniak_damour_two_corner_orbit_decoupling_and_raychaudhuri_bvp`): Verified the zero-shear Damour orbit decoupling (`Sec. 6.3`: $\pi^+ = 0$ and $\pi^+ = df$ lie in the same $\mathcal{O}_+$ with $F_{\pi^+} = 0$, yet map for $r = 2 + \cos\theta$ to $F_{\pi^-} = 0$ vs. $F_{\pi^-} = \sin\theta\sin\phi \neq 0$ in distinct $\mathcal{O}_-$), and the exact positive-shear Raychaudhuri two-point BVP `Eqs. (74)–(77)` ($m = \omega^2$, Wronskian identity, both integral balance laws, stationary-corner area gain $E^+/E^- = \sec\omega$, and non-existence of simultaneous $\theta|_{C^-} = \theta|_{C^+} = 0$ for $\omega > 0$, $\det = \omega^2$).

---

## Honest Scope & Remaining Open Obligations for `Q02` / `C01`

1. **Secondary simplicity constraint $T$:** Part I globally classifies the primary ultralocal second-class block $C = (p_e, \Phi)$ and Sector B corner-radiative block $M_B$. Invertibility of the full continuum first-order simplicity block $(S, T)$ (requiring spatial derivatives and the Hamiltonian) remains open.
2. **Continuum infinite-dimensional inverse-chart stability & angular Dirac invertibility:** Part II proves certified existence, uniqueness, and real-analyticity of the forward Goursat map on $T_\varepsilon$ at fixed angle $y$ in the small/moderate shear regime (and explicitly exhibits the large-shear contraction boundary and the Santos 4D Bondi–Sachs angular–radial derivative gap). Global large-data inverse-chart stability $(Q, P) \mapsto (z_L, z_R)$ in Sobolev spaces coupled to angular diffeomorphisms $Y \in \mathrm{Diff}(S^2)$ remains open.
3. **Status of `Q02` / `A08`:** This audit confirms that $d\log(-n_C\cdot\ell) \wedge d\mu_C = 0$ (satisfied by fixed physical cap area $C = a_S b^n$ in every dimension $D = n + 2$, or frozen cap normal) is the exact covariant rim admissibility condition reconciling Chandrasekaran `Eq. (A.18)`, Ageev `App. B.1`, and Hrytseniak–Mrini–Riello–Schiavina `Prop. 7.3 / Prop. 7.8 / Remark 7.9`, and proves that the regular corner Dirac locus $\mathrm{rank}\, J = 12$ covers all non-degenerate physical slice coframes globally on shell.

## Reproduce

```bash
PYTHONDONTWRITEBYTECODE=1 pytest -q --noconftest -p no:cacheprovider -W error audits/33-q02-corner-dirac-locus-and-darboux-pde/
PYTHONDONTWRITEBYTECODE=1 python3 scripts/run_pytest_witnesses.py
PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_claims.py
```
