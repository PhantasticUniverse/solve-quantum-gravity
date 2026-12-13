# Audit 30 (`arXiv:2611.34924v4`). Radiation cost, endpoint conditions and the incoming Fock representation

**Target claims / questions / assumptions:** `C05`, `C06`, `C07` (`Q01`, `A01`, `A02`, `A06`).  
**Paper version audited:** Venkatesa Chandrasekaran, *An algebraic quantization of gravity from the null cone*, `arXiv:2611.34924v4` (9 December 2026), specifically the new **Sec. 5.3** (`5.26`–`5.29`), rewritten **App. D.3** (`D.37a`–`D.49`, with silent deletion of `v3` `D.50`–`D.55`), and unpacked **App. C.4** (`C.24`–`C.34`).  
**Companion primary sources verified:**
- Dmitry S. Ageev, *On the Null-Cone Description of Gravity with Matter in Higher Dimensions*, `arXiv:2612.15375v1` (9 December 2026), Eqs. `(197)`–`(201)` and App. D pp. 104–107.
- abelest, *Diagonalization of the null-cone radiation cost: an obstruction to implementation in the original Fock representation with all radial and angular modes*, Zenodo `10.5281/zenodo.24905601` (7 December 2026, `P11`, DataCite metadata & abstract).
- Hongsen Qiu and Xiao Xiong, *Noncommutative sharp Hausdorff–Young inequalities*, `arXiv:2609.10424v3` (3 November 2026), Eq. `(1)`–`(2)` & Theorem 1.1 (https://arxiv.org/pdf/2609.10424v3.pdf).
- Hongsen Qiu and Xiao Xiong, *Quantum sharp Young inequality*, `arXiv:2612.16469v1` (10 December 2026), Eq. `(1.2)` & Theorem 1.1 (https://arxiv.org/pdf/2612.16469v1.pdf).
- Repository Audit 19 (`audits/19-v2-c05-focusing-uv-finiteness/`) for the `A06` chirp family conventions and Audit 25 for the `J05` dark-sector pincer.

All symbolic checks use SymPy; all certified numerical bounds use rigorous `mpmath.iv` composite midpoint 2-jet quadrature (`iv_quad.py`, zero heuristic error pads) and exact Parseval $L^2$ tail enclosures, using only Python `stdlib`, `numpy`, `sympy`, `mpmath`, and `pytest` (zero `scipy`). All **21 witnesses pass** and all **72/72 blind single-edit mutants are killed by assertions** (`MUTATION_AUDIT.md`).

---

## Main results and limits

| Audited item | Verdict | Quantitative / certified witness |
|---|---|---|
| `v4` non-affine derivation `(D.37a–d)`–`(D.42b)` on flat cone with $h(\epsilon)=h(1)=\varpi(\epsilon)=0$ | **Exact algebra confirmed.** Direct $S^2$ covariant derivatives give $t_j^2 = (j-1)(j+2)/2 = 2, 5, 9$ for even & odd harmonics ($j=2,3,4$); Gauss–Bonnet gives $8\pi$; $\frac{1}{8\pi}\delta^2$ reproduces $Q[h]$ in `(D.40)` and factor $2/t_j$ in `(D.42b)`. | `test_s2_tensor_harmonic_tj_squared_even_and_odd`, `test_v4_nonaffine_derivation_d37_to_d42b` |
| Endpoint conditions in `(D.42b)` and `(D.42c)` | Freeing the corner introduces a signed boundary term. A constant profile requires relaxing both endpoint values. These examples change the domain. For the fixed-endpoint sine profile, the affine clock bound is independent of angular degree while the radiation cost grows. | `test_free_endpoint_boundary_term_breaks_d42b_with_arbitrary_sign`, `test_free_cap_constant_mode_breaks_d42c_symplectic_bound`, `test_affine_clock_decouples_from_qh_across_angular_degree` |
| Ageev Schwarzschild–Tangherlini horizon breakdown (`2612.15375v1`, App. D) | **Confirmed in $D = 4, 5, 6$.** Radial weight $\frac{R^{m-2}}{8}v(v^{m-1}-a_0)|h'|^2$ ($a_0=(b/R)^{m-1}$) changes sign at $v = b/R$ and is strictly negative on $(\epsilon, 1)$ at the horizon $R = b$. Dirichlet modes $h_{10}(v) = \sin(10\pi(v-\epsilon)/(1-\epsilon))$ yield `mpmath.iv`-certified $Q_{\mathrm{ST}} \in [-14.173, -14.169]$ ($D=4$), $[-22.017, -22.011]$ ($D=5$), $[-26.814, -26.807]$ ($D=6$), unbounded below as $k \to \infty$. | `test_ageev_tangherlini_horizon_sign_change_and_negative_q_witness` |
| Vacuum energy and the regular-sector fraction `A02` | In the cubic counting model the unsubtracted zero-point sum diverges. A positive regular-sector ratio alone can coexist with a small full ratio in a model with decaying weights. The transfer to the gravitational weights remains open. | `test_vacuum_zpe_divergence_bose_saddle_and_a02_nonregular_floor_gap` |
| `P11` and the Shale criterion | In the chosen incoming representation, the analytic tail argument and interval estimates yield positive lower bounds at $\epsilon=0.2$ and $0.5$. The operator-domain argument below is an additional analytic step. The comparison uses the published abstract of `P11`. | `test_continuum_mpmath_iv_shale_lower_bound_uniform_in_j` |
| `v4` unpacked App. C.4 (`C.28`, `C.29`, `C.33`, `C.34`) | **Algebraic/asymptotic steps confirmed; `(C.28)`–`(C.30)` mixing step unclosed (`A06`).** `(C.28)` gives $\pi e^{-2\bar{Q}^1}$, `(C.29)` has sharp constant $\sqrt{D/3}$, `(C.33)` closes to $F_\epsilon(r) = -r - (1-r)\ln(1-r) - r\ln\epsilon$, and `(C.34)` matches $-\frac{\lambda}{2}\int_0^D F_\epsilon v \psi^2\,\mathrm{d}r$ to ratio `1.00066` at $J = 2048$ with derivative term $< 10^{-6}$. However, mixing Plancherel with incoming density $|\chi_0(\bar{Q}^1)|^2$ misses an exact $\exp(\alpha^2\hbar^2/(4\sigma^2))$ factor on separable symbols and is violated by $> 350\times$ at $R = 1000$ on Audit 19's chirp $a_R$. | `test_v4_c28_c29_c33_exact_identities_and_iv_quadrature`, `test_v4_c34_sign_and_minus_lambda_over_two_coefficient`, `test_v4_c28_c30_separable_midpoint_amplification_vs_naive_density`, `test_v4_c28_c30_chirp_family_refutes_naive_plancherel_density_mixing` |
| Qiu–Xiong sharp Weyl Hausdorff–Young (`2609.10424v3`) & Quantum Sharp Young (`2612.16469v1`) applied to `C05`/`A06` | **Tightens localized $n \ge 1$ modes; does NOT rescue unlocalized `A06`.** Certified in `mpmath.iv` on Gaussian symbols $a_\gamma(q,p) = e^{-\frac{\gamma}{2}(q^2+p^2)}$ (saturating $C_p^2$ as $\gamma \to 0^+$ and beating Plancherel by `7.75x` at $\gamma = 0.001, p = 1.25$) and on beam-splitter thermal states (saturating `2612.16469v1` Eq. `(1.2)` to $> 0.9999999$). On Audit 19's unlocalized constant-mode chirp $a_R$, $\|f_R\|_{L^p(\mathbb{C},\mu_\hbar)} = \Theta(R^{1/p}) \to +\infty$ for every $1 \le p \le 2$ and $\|\operatorname{Op}_W(a_R)\|_{\mathrm{op}} = \Omega(\sqrt{R}) \to +\infty$ despite $\|a_R\|_{L^\infty} = 1$, proving $L^p$ Weyl bounds cannot close `A06` without additional midpoint-oscillation/derivative control. | `test_qiu_xiong_weyl_hausdorff_young_gaussian_control_and_saturation`, `test_qiu_xiong_quantum_sharp_young_beam_splitter_saturation`, `test_qiu_xiong_lp_weyl_bounds_cannot_rescue_a06_chirp_obstruction` |

---

## Part I. Calculation of `v4` Sec. 5.3 & App. D.3 (`5.26`–`5.29`, `D.37a`–`D.49`)

### I.1 Exact Non-Affine Derivation & $S^2$ Tensor Harmonics
In `v4`, App. D.3 replaces `v3`'s affine-cut formulation with constant-$v$ cuts $C_v$ ($v = \varrho/b \in [\epsilon, 1]$), normalizing the transverse null normal by $n \cdot \partial_v = -1$ and using the non-affinity $\kappa = \frac{v}{8}(\partial_v \bar{q})^{AB}\partial_v\bar{q}_{AB}$ (`D.37a`). On the flat Minkowski background $q_{AB} = b^2 v^2 \gamma_{AB}$ (`D.39`), $R[q] = 2/(b^2 v^2)$, $\Theta_{(n)} = -1/(b^2 v)$, and $\mathrm{d}A = b^2 v^2 \epsilon_0$ with $\int_{S^2} \epsilon_0 = 4\pi$:
- Background cross-focusing `(D.37c)` holds identically: $\partial_v(v^2 \Theta_{(n)}) = -b^{-2} = v^2(-\frac{1}{2}R[q])$.
- Gauss–Bonnet `(D.37d)` gives $\int_{C_v} R[q]\,\mathrm{d}A = 8\pi$, yielding `(D.38)`:
  $$\partial_v \int_{C_v} \Theta_{(n)}\,\mathrm{d}A = -4\pi + \Lambda\mathcal{A}(C_v) + \int_{C_v}\left(\varpi_A\varpi^A - \kappa\Theta_{(n)}\right)\mathrm{d}A.$$
- With $\delta\bar{q}_{AB} = \sum_I h_I T_{AB}^I$ and $\delta\varpi_A = \sum_I \varpi_I V_A^I$ unit-normalized in $\epsilon_0/(4\pi)$, the quadratic perturbation density in `(D.38)` is $4\pi\sum_I(|\varpi_I|^2 + \frac{v^2}{8}|\partial_v h_I|^2)$. Under the standard second-variation definition $\delta^2 f = \left.\frac{\mathrm{d}^2}{\mathrm{d}\lambda^2}\right|_0 f(\lambda)$, the prefactor $\frac{1}{8\pi}\delta^2$ in `(D.40)` cancels $2 \cdot 4\pi = 8\pi$ exactly and yields `v4` `(5.27)`:
  $$Q[h] = \sum_I \int_\epsilon^1 \left(|\varpi_I|^2 + \frac{v^2}{8}|\partial_v h_I|^2\right)\mathrm{d}v.$$
- Computing covariant divergences directly on the unit 2-sphere metric $\gamma = \mathrm{d}\theta^2 + \sin^2\theta\,\mathrm{d}\phi^2$ for both electric ($E_{AB} = \nabla_A\nabla_B P_j + \frac{j(j+1)}{2}\gamma_{AB} P_j$) and magnetic ($B_{AB} = \epsilon_{(A}{}^C E_{B)C}$) trace-free zonal harmonics confirms $\operatorname{Tr}_\gamma E = \operatorname{Tr}_\gamma B = 0$ and $\|\nabla\cdot T\|_{L^2}^2 / \|T\|_{L^2}^2 = (j-1)(j+2)/2 = 2, 5, 9$ for $j = 2, 3, 4$.

### I.2 Free-Endpoint Boundary-Term Obstructions & Affine Clock Decoupling
Integrating `(5.26)` $\partial_v(v^2\varpi_I) = -\frac{t_j}{2} v^2 \partial_v h_I$ by parts against $g$ gives the exact identity
$$\int_\epsilon^1 v^2 (\partial_v h) g\,\mathrm{d}v = \frac{2}{t_j}\int_\epsilon^1 v^2 \varpi_I[h] (\partial_v g)\,\mathrm{d}v + \left[-\frac{2}{t_j} v^2 \varpi_I[h](v)\, g(v)\right]_{v=\epsilon}^{v=1}.$$
- **Corner/cap boundary defect:** Taking $h(v) = v - \epsilon$, $g(v) = \pm(v - \epsilon)^2$ (vanishing at $v = \epsilon$ with $\varpi_I(\epsilon) = 0$, but unclamped at the corner $v = 1$) at $\epsilon = 1/5$ yields $\text{LHS} = +\frac{5312}{46875}$, $\text{RHS} = -\frac{1536}{15625}$ (opposite sign!), and surviving boundary term $+\frac{1984}{9375}$, completely independent of $j$, flipping sign under $g \mapsto -g$, and shifting linearly when $\varpi_I(\epsilon) \neq 0$.
- **Changing the domain of `(D.42c)`.** Releasing both $h(\epsilon)=0$ and $h(1)=0$ admits the shear-free constant mode $h(v) = 1$, which has $\partial_v h \equiv 0$, $\varpi_I \equiv 0$, $\Xi[h] \equiv 0$, and $Q[h] = 0$, while pairing with $g(v) = v - \epsilon$ yields finite $Q[g] > 0$ and exact $\int_\epsilon^1 v^2(h' g - g' h)\,\mathrm{d}v = -\frac{1-\epsilon^3}{3} \neq 0$, violating `(D.42c)` for every finite $C_\epsilon$.
- **Decoupling from the affine clock $\bar{u}_* \le \ell(\mathscr{D})$ alone:** On the smooth Dirichlet profile $h(v) = a\sin\!\left(\frac{\pi(v-\epsilon)}{1-\epsilon}\right)$ ($h(\epsilon) = h(1) = \varpi_I(\epsilon) = 0$, $\epsilon = 0.2, a = 0.05$), the radial focusing $\Xi_{\mathrm{avg}}(1) \in [0.00115659, 0.00115660]$ and affine clock bound $\bar{u}_*/b \le (1-\epsilon)e^{\Xi_{\mathrm{avg}}(1)} \in [0.80092580, 0.80092582]$ are **strictly independent of $j$**, whereas $Q_j[h] = Q_{\mathrm{shear}} + t_j^2 I_\varpi$ grows from $[9.6498, 9.6502]\times 10^{-4}$ at $j = 2$ to $[1.06337, 1.06354]$ at $j = 200$ ($> 1100\times$). Hence $Q[h] \le Q_*$ is not enforced by $\bar{u}_* \le \ell(\mathscr{D})$ alone; it requires additionally prescribing $\int_S \Theta_{(n)}\,\mathrm{d}A$ at the corner $S$.

### I.3 Ageev's Schwarzschild–Tangherlini Horizon Breakdown (`arXiv:2612.15375v1`)
For the $D = m + 2$ Schwarzschild–Tangherlini metric $\mathrm{d}s^2 = -f(r)\,\mathrm{d}w^2 + 2\,\mathrm{d}w\,\mathrm{d}r + r^2\mathrm{d}\Omega_m^2$ with $f(r) = 1 - (b/r)^{m-1}$ (`arXiv:2612.15375v1`, Eq. `197`), the expanding areal frame $\partial_v = R\partial_r$ ($r = Rv$) and transverse null normal $n = -\frac{1}{R}(\partial_w + \frac{f(r)}{2}\partial_r)$ satisfy $n\cdot\partial_v = -1$ and $\Theta_{(n)} = -\frac{m f(Rv)}{2 R^2 v}$. Combining with $\kappa = \frac{v}{4m}|h'|^2$ and $\mathrm{d}A = R^m v^m \mathrm{d}\Omega_m$ yields Ageev's exact radial term (App. D, p. 107):
$$-\kappa\Theta_{(n)}\,\mathrm{d}A = \frac{R^{m-2}}{8}\, v\left(v^{m-1} - a_0\right)|h'|^2\,\mathrm{d}\Omega_m, \qquad a_0 = \left(\frac{b}{R}\right)^{m-1}.$$
At the horizon cut $R = b$ ($a_0 = 1$), $v(v^{m-1} - 1) < 0$ everywhere on $(\epsilon, 1)$. For Dirichlet sine modes $h_k(v) = \sin\!\left(\frac{k\pi(v-\epsilon)}{1-\epsilon}\right)$ at $\epsilon = 0.2, j = 2, k = 10$ (with $V_Y = 0$ in $D=4$ by Gauss–Bonnet and in the vector-derived sector for $D = 5, 6$), `mpmath.iv` certifies strict negativity (while flat space $a_0 = 0$ is strictly positive):

| $D$ ($m$) | Radial weight at $R=b$ | $Q_{\mathrm{radial}}[h_{10}]$ (`mpmath.iv`) | $Q_{\mathrm{angular}}[h_{10}]$ (`mpmath.iv`) | $Q_{\mathrm{ST}}[h_{10}]$ (`mpmath.iv`) |
|---|---|---|---|---|
| 4 (2) | $v(v - 1)$ | $[-14.3699, -14.3664]$ | $[0.19736, 0.19742]$ | **$[-14.1725, -14.1690] < 0$** |
| 5 (3) | $v(v^2 - 1)$ | $[-22.1643, -22.1590]$ | $[0.14763, 0.14769]$ | **$[-22.0166, -22.0113] < 0$** |
| 6 (4) | $v(v^3 - 1)$ | $[-26.9346, -26.9282]$ | $[0.12115, 0.12119]$ | **$[-26.8135, -26.8070] < 0$** |

For the three tested dimensions, increasing $k$ from 10 to 20 multiplies the magnitude of the negative cost by more than 3.5. The negative values exclude positivity for these horizon examples.

### I.4 Vacuum Zero-Point Divergence, `(5.29)` Saddle, and `A02` Gap
To model the upper bound in `(D.45)`, use the smooth counting envelope $C(s\nu)^3$.
- The Laplace–Stieltjes integral in `(D.46a)` gives $\sum_{m\ge 1}\frac{1}{m}\int_0^\infty e^{-m\beta\nu}\,\mathrm{d}(C(s\nu)^3) = 6 C\zeta(4)(s/\beta)^3 = \frac{\pi^4}{15}C(s/\beta)^3$; optimizing $\beta Q_* + \frac{\pi^4}{15}C(s/\beta)^3$ recovers $\beta_* = \left(\frac{\pi^4 C}{5}\right)^{1/4}(s^3/Q_*)^{1/4}$ and the $(s Q_*)^{3/4}$ exponent in `(5.29)`.
- If $N(\nu)\le C(s\nu)^3$ for all positive frequencies counted with multiplicity, then $\nu_i\ge (i/C)^{1/3}/s$. Integration gives $\frac12\sum_{i=1}^M\nu_i \ge \frac{3 M^{4/3}}{8 C^{1/3}s}$. Equation `(5.29)` counts excitations above the vacuum. The unsubtracted energy is a separate observable.
- Adding $n$ orthogonal states of weight $1/\sqrt n$ dilutes the share of the fixed regular block. The additional total weight is $\sqrt n$ but their total squared weight is one. Thus full purity tends to zero in this model. The individual weights violate a uniform positive floor as $n$ grows. This tests transfer from the regular block alone and leaves the gravitational case open.

**A fixed lower weight in a separate comparison.** One can avoid that last limitation at the level of a diagonal model. Keep a finite regular block with total weight $z>0$ and squared-weight sum $h>0$. Give each additional state the same weight $c>0$, no larger than the smallest regular weight. Then
$$f_n=\frac{z}{z+nc},\qquad R_n(2)=\frac{h+nc^2}{(z+nc)^2}.$$
Both tend to zero while the regular purity $h/z^2$ stays fixed. This algebraic comparison preserves the individual weight floor but supplies no gravitational gluing law. It supplements the registered numerical example.

---

## Part II. A conditional Shale obstruction in the Darboux model (`P11`)

The calculation below tests the obstruction described in the abstract by abelest (`10.5281/zenodo.24905601`, `P11`) on the exact `v4` Sec. 5.3 / App. D.3 quadratic form $Q_I[h]$ and symplectic form $\Omega_I(h, g) = \alpha_s \int_\epsilon^1 v^2[(\partial_v h) g - (\partial_v g) h]\,\mathrm{d}v$ ($\alpha_s = \frac{s}{8\pi}$ in `v4` `(3.42b)`–`(3.42c)`, or $\alpha_s = \frac{s}{2}$ in unit conventions).

### II.1 Exact $x = v h$ Reduction, Darboux Basis, and $s$-Invariance
Under $x(v) = v h(v)$ on $H_0^1([\epsilon, 1])$ ($L = 1 - \epsilon$, $u = (v - \epsilon)/L \in [0, 1]$):
1. $v^2[(\partial_v h)g - (\partial_v g)h] = x' y - y' x$ identically, and $\int_\epsilon^1 v^2(h')^2\,\mathrm{d}v = \int_\epsilon^1 (x')^2\,\mathrm{d}v - [x^2/v]_\epsilon^1 = \int_\epsilon^1 (x')^2\,\mathrm{d}v$ identically.
2. In the complete Dirichlet basis $e_{2n-1}(u) = (4\pi n \alpha_s)^{-1/2}\sqrt{2}(\cos(2\pi n u) - 1)$, $e_{2n}(u) = (4\pi n \alpha_s)^{-1/2}\sqrt{2}\sin(2\pi n u)$ ($n \ge 1$):
   - Every basis vector vanishes at both endpoints $u = 0, 1$.
   - The symplectic form is **exact block-diagonal Darboux**: $\omega = \mathbb{J} = \bigoplus_{n\ge 1}\begin{pmatrix} 0 & -1 \\ 1 & 0 \end{pmatrix}$, with incoming chiral Fock complex structure $J_{\mathrm{in}} = -\mathbb{J}$ ($g_{\mathrm{in}} = \mathbb{J} J_{\mathrm{in}} = I$).
   - The shear term $D_0 = \bigoplus_{n\ge 1} \frac{\pi n}{8 L \alpha_s} I_2$ is **strictly diagonal and $J_{\mathrm{in}}$-invariant**.
   - The normal-connection operator $(T x)(v) = -\frac{x(v)}{2v} + \frac{1}{v^2}\int_\epsilon^v x(w)\,\mathrm{d}w$ produces a **non-oscillatory endpoint piece** strictly in the cosine modes:
     $$(T\psi_n^{(c)})(v) = \sqrt{2}\left(\frac{2\epsilon - v}{2v^2} - \frac{\cos(2\pi n u)}{2v} + \frac{L}{2\pi n v^2}\sin(2\pi n u)\right), \quad (T\psi_n^{(s)})(v) = \sqrt{2}\left(-\frac{\sin(2\pi n u)}{2v} + \frac{L}{2\pi n v^2}(1 - \cos(2\pi n u))\right).$$
3. Writing $M_j = D_0 + t_j^2 W = \alpha_s^{-1}(\tilde{D}_0 + t_j^2 \tilde{W})$, the $Q_j$-diagonalizing complex structure $J_{Q_j}$ and covariance ratio $K_j = -J_{\mathrm{in}} J_{Q_j} = M_j^{1/2}|M_j^{-1/2}\mathbb{J}M_j^{-1/2}|M_j^{1/2}$ satisfy $K_j(J_{\mathrm{in}}^T M_j J_{\mathrm{in}})K_j = M_j$, oscillator frequencies scale exactly as $\nu_{j,k} = 2/\sigma_{j,k} \propto \alpha_s^{-1} \propto s^{-1}$, and **$K_j$ and $\|B_j\|_{\mathrm{HS}}^2$ are algebraically independent of $s$ and $\alpha_s$**!

### II.2 Operator assumptions and numerical bounds
Assume a bounded invertible real symplectic diagonalizer $S$ of $Q$ preserving the relevant form domain with complex structure $J_Q = S J_{\mathrm{in}} S^{-1}$, $Q$-skewness $Q(u, J_Q u) = 0$ implies $\langle M u, J_Q u \rangle = 0$ for every $u \in \operatorname{Dom}(M)$, hence
$$\langle M_I u_I, J_{\mathrm{in}} u_I \rangle = \langle M_I u_I, (J_{\mathrm{in}} - J_Q) u_I \rangle \le \|M_I u_I\| \, \|(J_{\mathrm{in}} - J_Q) u_I\|_{\mathcal{H}}.$$
Because $\langle D_0 u, J_{\mathrm{in}} u \rangle = 0$ identically, choosing the single 2-component unit vector $u^* \in \operatorname{span}(e_1, e_2)$ solving the exact non-oscillatory cancellation condition $C(u^*) := \int_\epsilon^1 \frac{2\epsilon - v}{2v^2}(T u^*)(v)\,\mathrm{d}v = 0$ places $u^* \in \operatorname{Dom}(M_j)$ in the continuum ($N = \infty$) and gives, for **every** $j \ge 2$ ($t_j^2 \ge 2$):
$$\|(J_{\mathrm{in}} - J_Q) u_I^*\|_{\mathcal{H}} \ge \frac{|\langle W u^*, J_{\mathrm{in}} u^* \rangle|}{\frac{1}{2}\|D_0 u^*\| + \|W u^*\|_{\mathcal{H}}} =: \delta_{\min}(\epsilon) > 0, \qquad \|B_j\|_{\mathrm{HS},\mathbb{C}}^2 \ge \sinh^2\!\left(\frac{1}{2}\ln(1 + \delta_{\min})\right) = \frac{\delta_{\min}^2}{4(1 + \delta_{\min})}.$$
The analytic argument assumes the stated form domains, a compatible complex structure and the Parseval estimate for the remaining modes. The interval code encloses the scalar inputs and the tail estimate. For the first row use `certify_continuum_shale_lower_bound(eps=0.2, n_explicit=12, n_sub=96, dps=35)`. The registered test instead uses ten modes and 80 panels. Its lower bound exceeds $4.0\times10^{-4}$. The second row uses the registered settings at $\epsilon=0.5$. The per-harmonic $B_j$ columns apply to blockwise diagonalization.

| Cut $\epsilon$ | Certified $\delta_{\min}(\epsilon)$ ($\forall j \ge 2$) | Certified $\|B_j\|_{\mathrm{HS},\mathbb{C}}^2$ ($\forall j \ge 2, N=\infty$) | Certified $\|B_j\|_{\mathrm{HS},\mathbb{R}}^2$ ($\forall j \ge 2, N=\infty$) | Asymptotic $j\to\infty$ $\|B_j\|_{\mathrm{HS},\mathbb{C}}^2$ lower bound |
|---|---|---|---|---|
| `0.2` | $[0.04175, 0.04305]$ | $\ge 4.183 \times 10^{-4}$ | $\ge 8.367 \times 10^{-4}$ | $\ge 1.391 \times 10^{-2}$ |
| `0.5` | $> 4.5 \times 10^{-3}$ | $\ge 5.0 \times 10^{-6}$ | $\ge 1.0 \times 10^{-5}$ | $\ge 2.5 \times 10^{-3}$ |

For a diagonalizer that mixes angular modes, use the bound on $(J_{\mathrm{in}}-J_Q)u_I^*$ directly. Under the stated hypotheses, the images of an orthonormal sequence have norms bounded below by the same positive number. The difference is therefore noncompact and fails the Hilbert–Schmidt criterion. The finite Williamson spectra sample three radial cutoffs for $j=2$ and six angular degrees at fixed cutoff. They illustrate the estimates. The alternative Dirichlet-sine vacuum comparison is also finite.

---

## Part III. `v4` Unpacked App. C.4 (`C.24`–`C.34`) & Qiu–Xiong Weyl Bounds (`C05`/`A06`)

### III.1 Verification of `(C.28)`, `(C.29)`, `(C.33)`, and `(C.34)`
- `(C.28)`: $\int_{\mathbb{R}^2} (1 + e^{2\bar{Q}^1}|u|^2)^{-2}\,\mathrm{d}^2 u = \pi e^{-2\bar{Q}^1}$ (exact).
- `(C.29)`: Opposite-weight sine/cosine Gram log-determinants obey $\log(\det G_+\det G_-) \ge 2\int_0^D Q^1 \sum_{n=1}^N(\psi_n^2 - \varphi_n^2)\,\mathrm{d}r \ge -\sqrt{D/3}\,\|\partial_r Q^1\|_2$ (exact sharp Cauchy–Schwarz constant).
- `(C.33)`: $F_\epsilon(r) = \int_0^{1-\epsilon}\frac{\min(r, x)}{1-x}\,\mathrm{d}x = -r - (1-r)\ln(1-r) - r\ln\epsilon$ (verified symbolically and in `mpmath.iv`).
- `(C.34)`: With $v = 1 - r$ and $h_S = \tau_S/v$, $\delta\tau_S = F_\epsilon\partial_r\tau_S$ gives $\delta h_S = F_\epsilon(\partial_r h_S - h_S/v)$. The symmetrized Fourier kernel $|k|k' - k|k'|$ of $\operatorname{Re}\langle h_S, |\partial_r|(F_\epsilon\partial_r h_S)\rangle$ vanishes identically on same-sign frequencies. On the smooth compact bump $\psi(r) = \sin^4(\pi(r-a)/(b-a))$ ($\epsilon = 0.2$, $D = 0.4$, $\delta = D/5$, $[a, b] = [\delta/4, \delta/2]$):

| $J$ ($\lambda = \pi J/D$) | Derivative term | Total $\operatorname{Re}\langle h_S, |\partial_r| F_\epsilon(h_S' - h_S/v)\rangle$ | Leading $-\frac{\lambda}{2}\int_0^D F_\epsilon v\psi^2\,\mathrm{d}r$ (`mpmath.iv`) | Ratio | Remainder |
|---|---|---|---|---|---|
| 128 | $< 10^{-6}$ | $-0.157313$ | $-0.127506$ | `1.23377` | $-0.02981$ |
| 512 | $< 10^{-6}$ | $-0.515685$ | $-0.510024$ | `1.01110` | $-0.00566$ |
| 2048 | $< 10^{-6}$ | $-2.041446$ | $-2.040097$ | `1.00066` | $-0.00135$ |

Thus `v4`'s sign and coefficient $-\frac{\lambda}{2}$ in `(C.34)` are exact.

### III.2 Failure of Naive Plancherel + $\bar{Q}^1$-Density Mixing (`C.28`–`C.30`)
In `(C.25)`, constant shifts of $\bar{Q}^1$ vanish from $|\partial_r Q|^2$, leaving no Gaussian $q$-localization in the constant mode. `v4` attempts to close the constant mode by combining Plancherel (which acts at the Weyl midpoint $q = (x+y)/2$) with the incoming density $|\chi_0(\bar{Q}^1)|^2$ (which acts at $y$):
1. Even on the separable symbol $a(q,p) = e^{\alpha q - p^2/(2\sigma^2)}$ acting on $\chi_0(y) = \pi^{-1/4} e^{-y^2/2}$, exact Weyl quantization gives $\|\operatorname{Op}_W(a)\chi_0\|_2^2 = \frac{\sigma}{\sqrt{\sigma^2+\hbar^2}}\exp\!\left(\alpha^2(1 + \frac{\hbar^2}{4\sigma^2})\right)$, carrying an exact **Weyl-midpoint amplification factor** $\exp(\alpha^2\hbar^2/(4\sigma^2)) > 1$ missed by naive $|\chi_0(q)|^2$ averaging.
2. On Audit 19's real constant-mode chirp symbol $a_R(q, p) = e^{-q^2/(2R^2) - p^2/(2\sigma^2)}\cos(2qp/\hbar)$ (obeying $|a_R| \le e^{-p^2/(2\sigma^2)}$ uniformly in $q, R$), `v4`'s naive Plancherel + $\bar{Q}^1$-density recipe predicts the $R$-independent ceiling $\frac{\sigma}{2\sqrt{\pi}\hbar} \approx 0.282095$, whereas the true full Weyl norm (both strictly positive branches + positive cross term, certified in `mpmath.iv` and verified to `1e-12` by 2D quadrature) grows linearly as $R/10 + O(1)$ (`10.283` at $R = 100$; `> 100.2` at $R = 1000$, violating the naive ceiling by $> 350\times$).

### III.3 Sharp Qiu–Xiong Weyl Hausdorff–Young (`2609.10424v3`) & Quantum Young (`2612.16469v1`) Test of `A06`
With symplectic Fourier transform $f(u+iv) = (2\pi\hbar)^{-n}\iint a(q,p) e^{-\frac{i}{\hbar}(v\cdot q + u\cdot p)}\,\mathrm{d}q\,\mathrm{d}p$ and $\mathrm{d}\mu_\hbar = \mathrm{d}u\,\mathrm{d}v/(2\pi\hbar)^n$, $\operatorname{Op}_W(a) = \rho_\hbar(f)$ satisfies Qiu–Xiong's sharp noncommutative Hausdorff–Young inequality (`arXiv:2609.10424v3`, Eq. `2`, Thm. 1.1):
$$\|\operatorname{Op}_W(a)\|_{\mathcal{S}_{p'}} \le C_p^{2n}\|f\|_{L^p(\mathbb{C}^n,\mu_\hbar)}, \qquad C_p = \sqrt{\frac{p^{1/p}}{(p')^{1/p'}}}, \qquad 1 \le p \le 2,\; \frac{1}{p} + \frac{1}{p'} = 1.$$
- **Positive half (Gaussian-localized modes $n \ge 1$):** For $a_\gamma(q,p) = e^{-\frac{\gamma}{2}(q^2+p^2)}$ ($\hbar = 1$), $\operatorname{Op}_W(a_\gamma)$ has exact eigenvalues $\frac{2}{2+\gamma}\left(\frac{2-\gamma}{2+\gamma}\right)^k$ and Qiu–Xiong bound $(p'\gamma)^{-1/p'}$. For $p = 1.25$, the interval calculation verifies strict inequality at $\gamma = 1, 0.1, 0.01, 0.001$. The saturation ratios increase across these samples and exceed $0.99999$ at the final sample. At $\gamma = 0.001$, the bound improves on Plancherel ($p = 2$) by a factor of about $7.75$. Similarly, 1-mode thermal Gaussians through a beam splitter $\mathcal{B}_\eta(\rho_1, \rho_2)$ saturate Qiu–Xiong's Quantum Sharp Young constant (`arXiv:2612.16469v1`, Eq. `1.2`, with $C_a^{\mathrm{Y}} = (C_a^{\mathrm{HY}})^2$) to $> 0.9999999$ at $\bar{n} \sim 10^6$.
- **Negative half (`A06` obstruction):** For Audit 19's chirp family $a_R$, its exact symplectic Fourier transform (verified to `< 1e-13` against 96×96 2D Gauss–Hermite quadrature) is
  $$f_R(u+iv) = \frac{1}{\hbar\sqrt{D_R}}\exp\!\left(-\frac{v^2/\sigma^2 + u^2/R^2}{2\hbar^2 D_R}\right)\cos\!\left(\frac{2 u v}{\hbar^3 D_R}\right), \qquad D_R = \frac{1}{R^2\sigma^2} + \frac{4}{\hbar^2}.$$
  For **every** $1 \le p \le 2$, the branch norm $\|f_R^{(\pm)}\|_{L^p(\mathbb{C},\mu_\hbar)} = \Theta(R^{1/p}) \to +\infty$ (matching $R\sigma/\hbar = 1000$ at $p = 1, R = 1000$ and $\|f_R\|_{L^2} \approx \sqrt{R}/2$ at $p = 2$), and even the true operator norm satisfies $\|\operatorname{Op}_W(a_R)\|_{\mathrm{op}} \ge \|\operatorname{Op}_W(a_R)\chi_0\|_2 = \Omega(\sqrt{R}) \to +\infty$ (`> 10.0` at $R = 1000$) despite $\|a_R\|_{L^\infty} = 1$. The momentum envelope alone gives no uniform control for this family. A bound using midpoint derivatives or phase information for the physical symbol could still establish `A06`.

---

## Scope and Limitations
1. The tests cover specific quadratic forms, symbols and comparison models. Nonlinear nonperturbative realizations of $H_{\mathscr D}$ and alternative representations remain specialist questions.
2. No campaign ledger statuses in `campaigns/` are edited by this audit.
