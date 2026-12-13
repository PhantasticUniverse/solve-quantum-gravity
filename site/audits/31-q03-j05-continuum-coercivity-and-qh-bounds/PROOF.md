# Audit 31: True $N = \infty$ Continuum Coercivity, Multi-Mode Strong GPI Vacuum-Escape Pincer, and Sharp Continuum Clock Obstructions

**Target Claims / Questions / Assumptions / Junctions:** `C06`, `C07` (`Q03`, `A03`, `A05`, `J03`, `J05`), `arXiv:2611.34924v4` Sec. 5.3 & Sec. 7.2, `arXiv:2612.15375v1` (Ageev) Sec. 5 & App. D, `arXiv:2609.20234v1` (Ouimet & Greaves), `arXiv:2612.15727v1` (Longo), and `P06` (Romero, Zenodo `10.5281/zenodo.24733337`).

**Verification Contract Tier:** `certified_computation` — every continuum lower bound is proved for the full infinite-dimensional operator ($N = \infty$) via dual-engine finite-block certification (outward-rounded `mpmath.iv` interval Cholesky + exact-rational `fractions.Fraction` $LDL^\top$ and Bareiss leading principal minors), backed by rigorous 5th-order `TaylorIV` Lagrange-remainder quadrature, exact rational Bernstein / Sylvester-inertia bounds, and overflow-guarded `int64` Ozaki-split Gram certificates. Dependencies: Python `stdlib`, `numpy`, `sympy`, `mpmath`, `pytest` (zero `scipy`).

---

## Part I — True $N = \infty$ Continuum Coercivity & Exact-Rational Certificates

### Theorem I.1 (Infinite-Dimensional Resolved–Tail Schur-Complement Coercivity)

Let $A$ be a symmetric (self-adjoint) operator on a separable Hilbert space $\mathcal{H} = \mathcal{H}_R \oplus \mathcal{H}_T$, where $\mathcal{H}_R = \operatorname{span}\{e_1, \dots, e_{N_0}\}$ is finite-dimensional and $\mathcal{H}_T = \mathcal{H}_R^\perp$ is infinite-dimensional:
$$A = \begin{pmatrix} A_{RR} & B_{RT} \\ B_{RT}^\dagger & A_{TT} \end{pmatrix}.$$
Suppose we possess certified analytic bounds:
1. **Tail coercivity floor:** $\langle x_T, A_{TT} x_T \rangle \ge \tau_{\mathrm{tail}} \|x_T\|^2$ for all $x_T \in \operatorname{Dom}(A_{TT})$,
2. **Cross-coupling norm bound:** $\|B_{RT}\|_{\mathcal{H}_T \to \mathcal{H}_R} \le \beta$ (with $\beta \ge 0$).

**Proof.** For any shift $\lambda < \tau_{\mathrm{tail}}$ and any $x = (x_R, x_T) \in \mathcal{H}_R \oplus \operatorname{Dom}(A_{TT})$, Cauchy–Schwarz gives
$$\langle x, (A - \lambda I) x \rangle \ge \langle x_R, (A_{RR} - \lambda I_R) x_R \rangle - 2\beta \|x_R\|\,\|x_T\| + (\tau_{\mathrm{tail}} - \lambda)\|x_T\|^2.$$
Completing the square in $\|x_T\|$ yields
$$\langle x, (A - \lambda I) x \rangle \ge \left\langle x_R, \left(A_{RR} - \left(\lambda + \frac{\beta^2}{\tau_{\mathrm{tail}} - \lambda}\right) I_R\right) x_R \right\rangle + (\tau_{\mathrm{tail}} - \lambda)\left(\|x_T\| - \frac{\beta}{\tau_{\mathrm{tail}} - \lambda}\|x_R\|\right)^2.$$
Hence strict positive definiteness of the finite $N_0 \times N_0$ reduced Schur complement
$$S(\lambda) := A_{RR} - \left(\lambda + \frac{\beta^2}{\tau_{\mathrm{tail}} - \lambda}\right) I_R \succ 0$$
implies $\langle x, A x \rangle \ge \lambda \|x\|^2$ for **every** $x \in \mathcal{H}_R \oplus \operatorname{Dom}(A_{TT})$ (true $N = \infty$ continuum coercivity). $\square$

**Dual-Engine Finite-Block Certification (`certified_linalg.py`):**
- **Engine A (`mpmath.iv` Interval Cholesky):** By the Alefeld–Mayer / Rump interval Cholesky theorem, if outward-rounded interval elimination produces strictly positive lower radicand bounds $\inf([r_i]) > 0$ for every $i = 1, \dots, N_0$, then every real symmetric matrix $M \in [S(\lambda)]$ is strictly positive definite.
- **Engine B (Exact Rational $LDL^\top$ & Bareiss Leading Minors):** Rounding the symmetric interval midpoint to dyadic rationals $S_{\mathrm{mid}} \in \mathbb{Q}^{N_0 \times N_0}$ and subtracting a rational Frobenius upper bound $\delta_{\mathrm{rad}} \ge \sup_{M \in [S(\lambda)]} \|M - S_{\mathrm{mid}}\|_F$ gives an exact rational operator lower bound $S_{\mathbb{Q}} = S_{\mathrm{mid}} - \delta_{\mathrm{rad}} I_R \preceq M$. Exact `Fraction` $LDL^\top$ factorization (with bit-for-bit verification $L D L^\top = S_{\mathbb{Q}}$) and fraction-free integer Bareiss elimination verify $D_k > 0$, $\Delta_k > 0$, and $\prod_{k=1}^{N_0} D_k = \Delta_{N_0}$.
- **Rigorous 5th-Order Quadrature (`TaylorIV`):** Every smooth integral over $[a, b]$ is evaluated on subintervals $[x_j - h/2, x_j + h/2]$ using order-4 interval Taylor jets $(c_0, c_1, c_2, c_3, c_4)$ via Taylor's Lagrange remainder theorem:
  $$\int_{x_j - h/2}^{x_j + h/2} f(t)\,\mathrm{d}t \in h c_0(x_j) + \frac{h^3}{12} c_2(x_j) + \frac{h^5}{80} c_4\bigl([x_j - h/2, x_j + h/2]\bigr).$$

---

### Theorem I.2 (True $N = \infty$ Continuum Symplectic Gap of Audit 27's Gibbs–Jensen Minorant $q_{1/2}$)

Recall Audit 27's corner-weighted Gibbs–Jensen focusing minorant on $H_0^1([\epsilon, 1])$ for $\lambda = 1/2$:
$$q_{1/2}[h] = \int_\epsilon^1 v W_{1/2}(v) (h'(v))^2\,\mathrm{d}v, \qquad W_{1/2}(v) = \sqrt{\frac{1 - v}{1 - \epsilon}}, \qquad \Omega(h, g) = \int_\epsilon^1 v^2 (h' g - g' h)\,\mathrm{d}v.$$
Audit 27 established the cut-independent analytic floor $\nu_1(q_{1/2}, \Omega) \ge \pi\epsilon / \tau_{1/2} = 15\pi / 88 \approx 0.5355$ at $\epsilon = 1/5$ and observed a finite-Galerkin numerical plateau near $4.535$.

**Liouville Normal Form (`continuum_coercivity.py`):** Introduce the exact Liouville coordinate
$$x(v) := \int_\epsilon^v \frac{\mathrm{d}u}{u W_{1/2}(u)} \in [0, L_{1/2}], \qquad a := \sqrt{1 - \epsilon}, \qquad L_{1/2} = 2 a \operatorname{artanh}(a).$$
Inverting $x(v)$ gives the smooth, singularity-free closed form
$$v(x) = \operatorname{sech}^2\!\left(\frac{L_{1/2} - x}{2 a}\right), \qquad \rho(x) := v(x)^2 = \operatorname{sech}^4\!\left(\frac{L_{1/2} - x}{2 a}\right) \in [\epsilon^2, 1].$$
In the $x$-coordinate, the kinetic form is **identically unweighted**:
$$q_{1/2}[h] = \int_0^{L_{1/2}} (h_x)^2\,\mathrm{d}x, \qquad \Omega(h, g) = \int_0^{L_{1/2}} \rho(x)(h_x g - g_x h)\,\mathrm{d}x.$$
Passing to complex $u = h + i g \in H_0^1([0, L_{1/2}]; \mathbb{C})$ in the $H_0^1$-orthonormal sine basis $\psi_n(x) = \frac{\sqrt{2 L_{1/2}}}{n\pi}\sin(n\pi x / L_{1/2})$ ($\psi_n' = c_n$ orthonormal in $L^2$), the kinetic operator is $K = I$ identically ($K_{RT} = 0$, eliminating all $O(1)$ Toeplitz cross-coupling!) while the compact symplectic operator $W = i A$ ($A = -A^\top$ real skew-symmetric) satisfies:
1. Tail norm bound: $|\langle x_T, W_{TT} x_T \rangle| \le \frac{L_{1/2}}{(N_0 + 1)\pi} \|x_T\|^2$, giving $\tau_{\mathrm{tail}}(\nu) = 1 - \frac{\nu L_{1/2}}{(N_0 + 1)\pi}$.
2. Exact Parseval Hilbert–Schmidt cross-coupling bound $\beta_W \ge \|W_{RT}\|_{\mathrm{HS}}$ computed rigorously from finite `TaylorIV` integrals of $\|\rho c_m\|_2^2$, $\|\rho s_m\|_2^2$, $\langle \rho c_m, s_n \rangle$, and $\langle \rho s_m, c_0 \rangle$.
3. Exact complex-to-real reduction: for $c = 1 - \gamma(\nu) > 0$ with $\gamma(\nu) = \frac{\nu^2 \beta_W^2}{\tau_{\mathrm{tail}}(\nu)}$, $c I_R - i\nu A_{RR} \succ 0 \iff M_R(\nu) := c^2 I_R - \nu^2 A_{RR}^\top A_{RR} \succ 0$.

**Certified Result ($\epsilon = 1/5$, $N_0 = 12$):** Both `mpmath.iv` Cholesky and exact-rational $LDL^\top$/Bareiss certify $M_R(42/10) \succ 0$, while a concrete Rayleigh–Ritz trial pair in $\operatorname{span}\{\psi_1, \dots, \psi_{12}\}$ gives a certified upper enclosure, proving for all $N = \infty$:
$$4.20 \;\le\; \nu_1^{\mathrm{cont}}(q_{1/2}, \Omega) \;\le\; 4.5383,$$
an **$> 7.84\times$ rigorous improvement** over Audit 27's $0.5355$ analytic floor.

---

### Theorem I.3 (`arXiv:2611.34924v4` Sec. 5.3 $Q_j[h]$ Coercivity, Ageev App. D Factorization, Volterra Inverse & Pure Exact-Rational Bracket)

In Chandrasekaran `arXiv:2611.34924v4` Sec. 5.3 Eqs. `(eq:collar-angular)`–`(eq:collar-radiative-cost)` and App. D.3 Eq. `(bfapp:graviton-connection-integral)`, a graviton tensor-harmonic mode $I = (j, m, p)$ ($j \ge 2$, $t_j^2 = (j-1)(j+2)/2$) carries radiative quadratic cost
$$Q_j[h] = \int_\epsilon^1 \left(|\varpi_j[h](v)|^2 + \frac{v^2}{8}|h'(v)|^2\right)\mathrm{d}v, \qquad \varpi_j[h](v) = -\frac{t_j}{2} h(v) + \frac{t_j}{v^2}\int_\epsilon^v w h(w)\,\mathrm{d}w.$$

1. **Exact-Rational Completed-Square Bound (Fixed Endpoint $\varpi_j(1) = 0$):**
   Setting $x = \log v \in [\log\epsilon, 0]$ and $Z(x) = e^{-3x/2}\int_\epsilon^{e^x} w h(w)\,\mathrm{d}w$ gives $e^{x/2} h = (\partial_x + \frac{3}{2}) Z$ and $e^{x/2}\varpi_j = -\frac{t_j}{2}(\partial_x - \frac{1}{2}) Z$. The exact algebraic density identity
   $$\left(Z' - \frac{1}{2} Z\right)^2 - \frac{1}{9}\left(Z' + \frac{3}{2} Z\right)^2 = \frac{8}{9} (Z')^2 - \frac{2}{3}\frac{\mathrm{d}}{\mathrm{d}x}(Z^2)$$
   integrates (when $Z(\log\epsilon) = Z(0) = 0$, i.e. $h(\epsilon) = h(1) = \varpi_j(1) = 0$) to
   $$\int_\epsilon^1 |\varpi_j[h](v)|^2\,\mathrm{d}v - \frac{t_j^2}{36}\int_\epsilon^1 |h(v)|^2\,\mathrm{d}v = \frac{2 t_j^2}{9}\int_{\log\epsilon}^0 |Z'(x)|^2\,\mathrm{d}x \ge 0,$$
   hence $Q_j[h] \ge \frac{1}{8}\|v h'\|_2^2 + \frac{t_j^2}{36}\|h\|_2^2$ and $\nu_1(Q_j, \Omega) \ge \frac{t_j}{6\sqrt{2}}$.
   In higher dimensions $D = m + 2$ ($m \ge 2$), we verify symbolically Ageev `arXiv:2612.15375v1` App. D Eq. `(bh:scalar-factorization)` for general $m$ and $m \in \{2, 3, 4, 5\}$ ($p = (m-1)/2$, $q = (m+1)/2$, $c = (m-3)/2$):
   $$(\xi^2+p^2)(\xi^2+q^2) + \frac{2(m-1)(\lambda-m)}{m}(\xi^2+p^2) - \frac{(m-2)\lambda}{m}(\xi^2+q^2) = (\xi^2 + p^2 + \lambda)(\xi^2 + c^2) \ge 0,$$
   proving positivity of the scalar-derived sector despite the negative intrinsic-curvature Hessian $V_Y = -\frac{(m-2)\lambda}{8m} < 0$ for $m \ge 3$.

2. **Exact Closed-Form Volterra Inverse (General $H_0^1([\epsilon, 1])$, NO $\varpi_j(1) = 0$ Required):**
   Let $g(v) := -\frac{2}{t_j}\varpi_j[h](v) = h(v) - \frac{2}{v^2}\int_\epsilon^v w h(w)\,\mathrm{d}w$ and $F(v) := \int_\epsilon^v w h(w)\,\mathrm{d}w$. Since $v \frac{\mathrm{d}}{\mathrm{d}v}(F(v)/v^2) = g(v)$ with $F(\epsilon) = 0$, integrating yields the **exact inverse**
   $$h(v) = g(v) + 2\int_\epsilon^v \frac{g(w)}{w}\,\mathrm{d}w = \bigl((I + 2\widetilde{K}) g\bigr)(v).$$
   By Hilbert–Schmidt bound $\|\widetilde{K}\|_{\mathrm{op}} \le \|\widetilde{K}\|_{\mathrm{HS}} = \sqrt{\frac{1}{\epsilon} - 1 - \ln(1/\epsilon)}$, setting $C_{\mathrm{inv}}(\epsilon) := 1 + 2\sqrt{\frac{1}{\epsilon} - 1 - \ln(1/\epsilon)}$ yields on **all** of $H_0^1([\epsilon, 1])$:
   $$Q_j[h] \ge \frac{1}{8}\|v h'\|_2^2 + \frac{t_j^2}{4 C_{\mathrm{inv}}(\epsilon)^2}\|h\|_2^2, \qquad \nu_1(Q_j, \Omega) \ge \frac{t_j}{2\sqrt{2}\, C_{\mathrm{inv}}(\epsilon)}.$$
   Passing to the Liouville coordinate $x(v) = 8(1/\epsilon - 1/v) \in [0, L_\epsilon]$ and applying Theorem I.1 to the $2N_0 \times 2N_0$ real symmetric representation of $(I + \widetilde{R}_j) - i\nu \widetilde{A}$ certifies true $N = \infty$ symplectic gaps growing with $j$ in both endpoint regimes ($\epsilon = 1/2$, $j = 2 \to 12$: $\nu_1 \ge 1.2 \to 1.8$ fixed-endpoint, exceeding the AM–GM analytic floor $1/6$ by $7.2\times$ at $j=2$; $\nu_1 \ge 1.2 \to 2.0$ free-endpoint).

3. **Pure Exact-Rational Two-Sided Continuum Bracket (Weighted Completed Square + Negative-Index Inertia):**
   On the radial Sturm–Liouville operator $L_2[h] = -\frac{\mathrm{d}}{\mathrm{d}v}(\frac{v^2}{8} h') + \frac{1}{18} h$ ($h(1/5)=h(1)=0$) with weight $\rho(v) = v^2$:
   - **Lower bound (Agmon–Allegretto–Piepenbrink completed square):** Writing $W(v) = Q(u)/v > 0$ ($u = \frac{v - \epsilon}{1 - \epsilon} \in [0, 1]$) uses the exact identity $-\frac{\mathrm{d}}{\mathrm{d}v}(v^2(Q/v)') = -v Q''$ to express $\langle h, (L_2 - \mu_0 \rho) h\rangle$ as a positive square plus $\int [P_{\mathrm{num}}(u)/(v^2 Q(u))] v^2 h^2\,\mathrm{d}v$. Certifying strict positivity of all degree-elevated Bernstein coefficients of $Q(u)$ and non-negativity of all degree-elevated Bernstein coefficients of $P_{\mathrm{num}}(u)$ in pure `fractions.Fraction` proves $\lambda_1(L_2; \rho) \ge \frac{197}{100}$ (strictly exceeding the bare kinetic ground state $\frac{25\pi^2}{128} \approx 1.9277$).
   - **Upper bounds (weighted-residual negative-index inertia):** Exact rational $LDL^\top$ on the $5 \times 5$ polynomial Rayleigh matrices $R(\mu) = A - \mu B$ certifies Sylvester negative indices $n_- \ge 1, 2, 3$ at $\mu = \frac{212}{100}, 8, 18$, proving in pure $\mathbb{Q}$:
     $$\frac{197}{100} \;\le\; \lambda_1(L_2; \rho) \;<\; \frac{212}{100}, \qquad \lambda_2(L_2; \rho) < 8, \qquad \lambda_3(L_2; \rho) < 18.$$

---

### Theorem I.4 (Romero `P06` Filtered Chiral Clock — Unfiltered Divergence vs. True $N = \infty$ Coercivity)

On $\ell^2(\mathbb{N})$ with occupation operator $D_{mn} = n\delta_{mn} + \frac{\kappa}{2}\sqrt{mn}(\delta_{m,n+1} + \delta_{m+1,n})$ ($0 < \kappa < 1$) and Dirichlet–Poisson filtered pair kernel $(B_\eta)_{mn} = \gamma_p \sqrt{mn}\,e^{-\eta(m+n)}\mathrm{sinc}((m+n)/2)$:
1. **Unfiltered ($\eta = 0$) Shale–Stinespring obstruction:** After rescaling by $M = \operatorname{diag}(\sqrt{n})$, the Hilbert–Schmidt norm squared satisfies
   $$\sum_{1 \le m, n \le N} |(\widetilde{B}_0)_{mn}|^2 > \frac{2\gamma_p^2}{\pi^2}\ln\!\left(\frac{2\lfloor N/2 \rfloor + 5}{5}\right) \;\longrightarrow\; +\infty,$$
   confirming non-closability / non-Hilbert–Schmidt pair creation at $\eta = 0$ (Romero `P06` Sec. 2).
2. **Filtered ($\eta > 0$) true $N = \infty$ coercivity & compact resolvent:** At $\kappa = 1/2, \gamma_p = 1/2, \eta = 1/4, N_0 = 10$, exact geometric-series bounds on $\|(\widetilde{B}_\eta)_{TT}\|_{\mathrm{HS}}$ and $\|(\widetilde{B}_\eta)_{RT}\|_{\mathrm{HS}}$ combined with Theorem I.1 (dual `mpmath.iv` Cholesky + exact-rational $LDL^\top$/Bareiss) certify BOTH $\widetilde{D} - \widetilde{B}_\eta \ge \frac{1}{4} I$ and $\widetilde{D} + \widetilde{B}_\eta \ge \frac{1}{4} I$ on all of $\ell^2(\mathbb{N})$, hence $D \pm B_\eta \ge \frac{1}{4}\operatorname{diag}(1, 2, 3, \dots)$ (strict positive definiteness and compact resolvent).
3. **Concentration scaling:** The Bogoliubov vacuum shift $\Delta E_0(c, \eta) = \frac{c}{2}\sum_k (D_{kk} - \nu_k)$ scales as $\Theta(c/\eta)$, diverging at $\eta \sim c$ and vanishing iff $c/\eta(c) \to 0$ (`P06` Sec. 8).

---

### Theorem I.5 (Overflow-Guarded `int64` Ozaki-Split Gram Certificate on Finite-Block `J05` Pincer)

Naive `np.int64` matrix multiplication wraps silently modulo $2^{64}$ on wide-dynamic-range integer factors (e.g., entries $\sim 3\times 10^9$ produce negative diagonal Gram entries). Decomposing $X = \sum_{p=0}^{K-1} B^p X^{(p)}$ with $B = 2^{20}$ under the enforced overflow guard $m(B - 1)^2 < 2^{63} - 1$ computes $G = X^\top X$ bit-for-bit identically in arbitrary-precision integer arithmetic. Applied to Audit 25's rational `J05` pincer dual ($\alpha = 16/25, t = 25/169$, multiplier $\lambda = 154/169$, using Lagrange's four-square split $55 = 7^2 + 2^2 + 1^2 + 1^2$) on both $d = 2$ and a multi-slice $d = 4$ (`head_rank = 2`) embedding certifies $M_- = U^\top U \succeq 0$, $M_+ = x x^\top - \lambda P_h + M_- \succeq 0$, and the sharp exact reading bound $\langle x, A x \rangle \ge \lambda \alpha - \operatorname{Tr}(M_-) = 1089/4225$ for every contraction $0 \le A \le I$ with $Q A Q \succeq \alpha Q$.

---

## Part II — Multi-Mode Strong GPI (`arXiv:2609.20234v1`) & `J05` Vacuum-Escape Pincer

### Theorem II.1 (Ouimet–Greaves Strong GPI & Correlated Exponential Focusing Amplification)

By Ouimet & Greaves `arXiv:2609.20234v1` Thm. 1, for any centered Gaussian vector $X \sim \mathcal{N}(0, \Sigma)$ and exponents $\alpha_1, \dots, \alpha_n > 0$,
$$\mathbb{E}\!\left[\prod_{i=1}^n |X_i|^{\alpha_i}\right] \;\ge\; \prod_{i=1}^n \mathbb{E}\!\left[|X_i|^{\alpha_i}\right],$$
with equality (for positive variances) iff $\Sigma$ is diagonal. In `strong_gpi_and_pincer.py` we certify:
1. **Core determinantal orthogonal matrix (`2609.20234v1` Eqs. 173, 186, 198):** Solving all $2^n$ orthant branches $c_i/d_{b,i} - (R d_b)_i = y_i$ verifies $U U^\top = U^\top U = I_{2^n}$, $\sum_b w_b = 1$, $\sum_b w_b d_b d_b^\top = \operatorname{diag}(c)$ to $< 10^{-30}$ ($n = 2, 3$), with strict pointwise Jensen excess on $K_R(c) > e^{-\sum c_i}$ iff $R \neq I$.
2. **Exact-rational Hafnian (`Cor. 4`), Rényi-$D_2$ (`Cor. 6`), fractional Nabeya ${}_2F_1$, and logarithmic variance (`Cor. 5`):** Exact `Fraction` Hafnian matchings certify equality iff $\Sigma$ is diagonal and strict inequality on correlated null-cone covariances ($n = 2, 3, 4$, including signed off-diagonal correlations), strictly positive Rényi-$D_2$ total-correlation lower bounds, `mpmath.iv` fractional-exponent lower bounds via Euler's positive-coefficient ${}_2F_1$ series, and `mpmath.iv` logarithmic variance bounds $\operatorname{Var}(\sum a_i \log|X_i|) \ge \frac{\pi^2}{8}\sum a_i^2$ (cross-checked via 18-digit polar quadrature of $\operatorname{Cov}(\log|X_1|, \log|X_2|) = \frac{1}{2}\arcsin^2(\rho)$).
3. **Exponential focusing amplification:** Expanding $\exp(\sum c_i X_i^2)$ term-by-term (or applying Hadamard's determinant inequality to $M = I - 2 C^{1/2}\Sigma C^{1/2} \succ 0$) gives
   $$\mathbb{E}\!\left[\exp\!\left(\sum_{i=1}^n c_i X_i^2\right)\right] = \det(I - 2 C^{1/2}\Sigma C^{1/2})^{-1/2} \;\ge\; \prod_{i=1}^n (1 - 2 c_i \Sigma_{ii})^{-1/2},$$
   with strict inequality iff $\Sigma$ is non-diagonal. **Physical implication for `Q03` / `C06`:** cross-mode Gaussian correlations strictly **amplify** unsubtracted multi-mode product and exponential focusing expectations rather than canceling independent-mode UV growth.

### Theorem II.2 (`v4` Sec. 5.3 Weyl Growth Zero-Point Divergence & Quantitative `J05` Pincer Lock)

Under Chandrasekaran `arXiv:2611.34924v4` App. D.3 Eq. `(eq:collar-occupation)` ($m = 2$, $D = 4$) and Ageev `arXiv:2612.15375v1` Eq. `(bh:radiative-summary)` (general $D = m + 2 \ge 4$), the radiative mode count obeys $N_{\mathrm{rad}}(\nu) \le C_{m,\epsilon}(s\nu)^{m+1}$, equivalently $\nu_i \ge (c_m / s)\, i^{1/(m+1)}$ with $c_m = C_{m,\epsilon}^{-1/(m+1)}$.

1. **Normal-ordered finite entropy (`v4` line 4872):** Optimizing the Gibbs weight over $\sum_i n_i \nu_i \le Q_*$ gives the certified `mpmath.iv` upper bound $\log d(s) \le K_m (s Q_*)^{(m+1)/(m+2)}$ with exact exponents $3/4$ ($D=4$), $4/5$ ($D=5$), and $5/6$ ($D=6$) (and exact 4D constant $K_2 = \frac{4}{3}(\pi^4/5)^{1/4} C_\epsilon^{1/4}$).
2. **Unsubtracted zero-point divergence:** Because $x \mapsto x^{1/(m+1)}$ is strictly increasing,
   $$E_{\mathrm{vac}}^{(m)}(N) = \frac{1}{2}\sum_{i=1}^N \nu_i \;\ge\; \frac{c_m}{2s}\sum_{i=1}^N i^{1/(m+1)} \;>\; \frac{m+1}{2(m+2)}\frac{c_m}{s}\, N^{(m+2)/(m+1)} \;\longrightarrow\; +\infty.$$
   In 4D ($m = 2$), $E_{\mathrm{vac}}(N) > \frac{3 c_0}{8 s} N^{4/3} \to +\infty$ (forcing empty unsubtracted windows for all $N \ge N_{\mathrm{empty}} = \lceil (8 s Q_* / (3 c_0))^{3/4} \rceil$, e.g. $N_{\mathrm{empty}} = 372$ at $s = 100, Q_* = 10, c_0 = 1$).
3. **Locking in the `J05` pincer (`A03` vs. `A05`):** Any unsubtracted positive clock dominating a compact-resolvent confiner $T_N \ge a H_{\mathrm{conf}} - b I$ with Weyl growth $\nu_i \gtrsim i^{1/3}/s$ and fixed shift $b$ collapses to $P_N = 0$ for $N \ge N_{\mathrm{empty}}$, while restoring survival requires a divergent subtraction shift $b_N \ge a E_{\mathrm{vac}}(N) - \ell = \Omega(N^{4/3}) \to +\infty$. Under Audit 25's certified `mpmath.iv` pincer $F(\alpha, t) = [\sqrt{\alpha(1-t)} - \sqrt{(1-\alpha)t}]_+^2$, any common compact-resolvent comparator with vanishing accepted-window signal $\varepsilon_N \to 0$ forces either bright collapse $P_N = 0$ (when $\alpha_L > E/L$) or a persistent dark defect $\ge 1 - E/L$ on the low-energy comparator head.

---

## Part III — Sharp Continuum Clock Obstructions

### Theorem III.1 (Ageev's 1-Mode Beurling–Hörmander Collapse, `arXiv:2612.15375v1` Sec. 5)

Consider on $L^2(\mathbb{R})$ with $[Q, P] = i\hbar I$ and $u, v, \alpha, \beta > 0$ the closed quadratic form
$$q_{\alpha,\beta}[\psi] = u\left\|e^{\alpha Q^2 / 2}\psi\right\|^2 + v\left\|e^{\beta P^2 / 2}\psi\right\|^2, \qquad \gamma := \hbar^2 \alpha \beta, \qquad r := \sqrt{\gamma}.$$
1. **Subcritical regime ($\gamma < 1$):** Scaled Hermite functions $\{\psi_n^{(\sigma)}\}_{n\ge 0}$ lie in $\operatorname{Dom}(q_{\alpha,\beta})$ iff $\sigma^2 \in (\hbar^2\beta, 1/\alpha)$ (non-empty iff $\gamma < 1$), supplying a dense core. By $e^x \ge 1 + x$, $q_{\alpha,\beta}[\psi] \ge (u+v)\|\psi\|^2 + \langle \psi, (u\alpha Q^2 + v\beta P^2)\psi\rangle$, whose discrete oscillator spectrum $u + v + (2n + 1)\hbar\sqrt{uv\alpha\beta} \to +\infty$ guarantees compact resolvent. Unitary dilation $x = \sigma_* \tilde{x}$ ($\sigma_*^2 = \hbar\sqrt{\beta/\alpha}$) reduces $q_{\alpha,\beta}$ to $u e^{r\tilde{Q}^2} + v e^{r\tilde{P}^2}$. Using Bazley–Fox + exact Parseval $\Pi_0$ Schur-complement `mpmath.iv` Cholesky on $\mathcal{H}_0$ combined with the exact sum-of-squares floor $2 + r(2n+1) + \frac{r^2}{4}(2n+1)^2$ on $\mathcal{H}_1, \mathcal{H}_2, \mathcal{H}_3$ yields global true $N = \infty$ two-sided brackets (e.g., $\lambda_0 \in [2.750, 2.778]$ at $r = 1/2$, $[3.550, 4.062]$ at $r = 4/5$, $[3.900, 5.464]$ at $r = 9/10$).
2. **Sharp collapse as $\gamma \to 1^-$ and trivial domain for $\gamma \ge 1$:** By Cowling–Price (1984) / Beurling–Hörmander (1991), $\int e^{x^2}|\psi|^2 < \infty$ and $\int e^{p^2}|\widehat{\psi}|^2 < \infty$ force $\psi \equiv 0$, so $\operatorname{Dom}(q_{\alpha,\beta}) = \{0\}$ for all $\gamma \ge 1$. Moreover $\lim_{\gamma \to 1^-} \lambda_0(q_{\alpha,\beta}) = +\infty$: if $\lambda_0(r_k) \le M < \infty$ along $r_k \uparrow 1$, unit ground states $\psi_k$ obey a uniform harmonic-oscillator bound $\langle \psi_k, (\tilde{Q}^2 + \tilde{P}^2)\psi_k\rangle \le 2M$, hence by Rellich precompactness a subsequence converges strongly in $L^2(\mathbb{R})$ to a unit vector $\psi_\infty$, and Fatou's lemma in both $x$ and $p$ gives $q_{1,1}[\psi_\infty] \le M < \infty$, contradicting $\operatorname{Dom}(q_{1,1}) = \{0\}$. Certified `mpmath.iv` calculations verify $\lambda_0(r)$ growing past $16$ at $r = 0.99$, exact critical ($r = 1$) monotone-cutoff divergence $\langle h_0, H_1(\Xi_*) h_0\rangle = \frac{4}{\sqrt{\pi}}\sqrt{\Xi_*} + 2 e^{\Xi_*}\operatorname{erfc}(\sqrt{\Xi_*}) \to +\infty$, and supercritical ($r = 3/2$) exponential cutoff divergence.

### Theorem III.2 (Glue-Point Weight-Jump Unboundedness Below, `S33` Mechanism)

For a chiral null current $J(v) = \partial_v\phi(v) = \int_0^\infty \sqrt{\frac{\omega}{2\pi}}(a_\omega e^{-i\omega v} + a_\omega^\dagger e^{i\omega v})\,\mathrm{d}\omega$ and normal-ordered clock $\widehat{T}_g = \int_{\mathbb{R}} g(v) :\!J(v)^2\!:\,\mathrm{d}v$:
1. **Smooth QEI lower bound:** When $g(v) = f(v)^2$ with $f \in H^1(\mathbb{R})$, Wick's decomposition of $B_f = \int_0^\infty \frac{\mathrm{d}k}{2\pi} J[f e^{ik\cdot}]^\dagger J[f e^{ik\cdot}] \ge 0$ gives the exact Fewster–Eveson lower bound $\langle \Psi | \widehat{T}_g | \Psi \rangle \ge -\frac{1}{4\pi}\|f'\|_{L^2}^2$ for every state $\Psi$ (e.g., $-\frac{64}{105\pi} \approx -0.1940$ for $g_{\mathrm{smooth}}(x) = (1 - x^2)^4 \mathbf{1}_{[-1, 1]}$, and $-\frac{1}{16\pi\delta}$ for the smooth ramp $g_\delta(x) = \frac{1}{2}(1 + \tanh(x/\delta))$).
2. **Unboundedness below at any step jump $\Delta g = g_R - g_L \neq 0$:** Taking the normalized localized mode $u_k(\omega) = \sqrt{2/k}\,e^{-\omega/k + i\omega v_*}$ ($a = 1/k$, wavepacket $F_k(v_* + x) = \frac{\sqrt{a}}{2(a + ix)^{3/2}}$) yields exact integrals $D_k = \frac{g_L + g_R}{2} k$ and $P_k = -\frac{i\Delta g}{8} k$. In the optimal single-mode Bogoliubov squeezed state $|\Psi_k\rangle = S_k(r_* e^{i\phi_*})|0\rangle$,
   $$\langle \Psi_k | \widehat{T}_{g_{\mathrm{step}}} | \Psi_k \rangle = -\frac{g_L + g_R}{4}\left(1 - \sqrt{1 - \frac{(\Delta g)^2}{4(g_L + g_R)^2}}\right)\, k \;\longrightarrow\; -\infty$$
   linearly as $k \to \infty$ (even when $g(v) \ge 1 > 0$ everywhere, e.g. $g_L = 1, g_R = 2$!). The same linear divergence to $-\infty$ (with identical asymptotic slope $-\frac{2-\sqrt{3}}{8} \approx -0.03349$) is certified in `mpmath.iv` on the compactly supported $C^2$-right single-jump weight $g_{\mathrm{comp}}(x) = (1 - x/L)^3 \mathbf{1}_{[0, L]}(x)$ and verified to $< 10^{-12}$ against direct truncated Fock-matrix diagonalization.

### Theorem III.3 (Longo's Continuous Lax–Phillips Half-Sided Modular Inclusion Comparator, `arXiv:2612.15727v1`)

In Longo `arXiv:2612.15727v1` Thm. 1 and Secs. 4, 6–7, the outgoing part of any half-sided modular inclusion $K \subset H$ is unitarily equivalent to copies of the scalar model on $\mathcal{H}_* = L^2(\mathbb{R}, \mathrm{d}\theta)$ with $B = -i\partial_\theta$ ($\operatorname{Dom} B = H^1(\mathbb{R})$), $A_{H_*} = 2\pi B$, $m_a(\theta) = e^{i a e^\theta}$, and $K_* = m_1 H_*$, so
$$P_0 := \frac{\log\Delta_{K_*} - \log\Delta_{H_*}}{2\pi} = B - m_1 B m_1^* = M_{e^\theta} \qquad \text{on } \operatorname{Dom} A_{H_*} \cap \operatorname{Dom} A_{K_*} = H^1(\mathbb{R}) \cap \operatorname{Dom} M_{e^\theta}.$$
We certify symbolically and in `mpmath.iv`:
1. **Essential self-adjointness / dense domain ($M = \mathcal{H}_*$):** $C_c^\infty(\mathbb{R})$ is a core for both $B$ and $M_{e^\theta}$ (trivial deficiency spaces $\ker(B^* \pm i) = \ker(M_{e^\theta} \pm i) = \{0\}$), satisfying `v4` Sec. 7.2's domain-density property $M = \mathcal{H}_*$.
2. **Purely continuous spectrum & non-compact resolvent:** Exact Borchers–Wiesbrock affine covariance $D_s M_{e^\theta} D_{-s} = e^s M_{e^\theta}$ forces $\sigma(\overline{P_0}) = [0, \infty)$ purely continuous. Explicit certified `mpmath.iv` normalized Weyl sequences prove $\|(B - \lambda)\psi_n\| \to 0$, $\psi_n \rightharpoonup 0$ and $\|(M_{e^\theta} - \lambda)\phi_n\| \to 0$, $\phi_n \rightharpoonup 0$ with resolvent image norms bounded strictly away from zero.
3. **Infinite bounded-window rank:** For every $\ell > 0$ (checked down to $\ell = 1/1000$), the disjoint orthonormal bumps $e_k(\theta) = \sqrt{2}\sin(\pi(\theta - a_k))\mathbf{1}_{[a_k, a_k + 1]}(\theta)$ ($a_k = \log\ell - k$, $k \ge 1$) lie in $H^1(\mathbb{R}) \cap \operatorname{Dom} M_{e^\theta}$, satisfy $\mathbf{1}_{[0, \ell]}(\overline{P_0}) e_k = e_k$, and have exact expectation $\ell e^{-k} \frac{4\pi^2(e-1)}{1+4\pi^2} < \ell$. Thus $\operatorname{rank}\mathbf{1}_{[0, \ell]}(\overline{P_0}) = \infty$, directly separating `v4` Sec. 7.2 domain density (`C06`) from `A03` compactness / finite rank (`C07`).

---

## Scope Boundaries

- All certificates in Audit 31 establish rigorous infinite-dimensional operator bounds, exact-rational identities, and explicit countermodels on specified reduced, linearized, chiral, one-mode, and modular-inclusion realizations.
- They do **not** settle whether Chandrasekaran's full nonlinear 4D quantum gravitational clock (`arXiv:2611.34924v4` Secs. 5.1–5.3 & 7.2) admits a non-trivial continuum bounded-clock sector (`A05` / `C06`) or finite-dimensional causal-diamond Hilbert space (`C07`), and make no campaign ledger status changes.
