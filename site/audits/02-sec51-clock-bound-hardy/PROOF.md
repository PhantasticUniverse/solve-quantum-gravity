# Analytical Derivation for Audit 02: Noncommuting Clock-Operator Domain Collapse

**Target:** V. Chandrasekaran, *An algebraic quantization of gravity from the null cone* (`arXiv:2611.34924v1`), Section 5.1 (pp. 35–38, Eqs. 5.9, 5.16 & Footnote 18) and Appendix C.2 (pp. 65–67, Eqs. C.11–C.16).

## 1. Exact Reformulation via Appendix C.2 (Eqs. C.13–C.14)

Let $Q_{\Xi_*}[\psi] = \langle\psi | \hat{U}(\Xi_*) | \psi\rangle$ be an increasing family of closed positive quadratic forms with monotone limit $Q[\psi] = \sup_{\Xi_* > 0} Q_{\Xi_*}[\psi]$ and form domain $\operatorname{Dom}(Q) = \{\psi \in \mathcal{H} : Q[\psi] < \infty\}$. Denote $\mathcal{M} = \overline{\operatorname{Dom}(Q)}$ and $P_{\mathcal{M}}$ the orthogonal projection onto $\mathcal{M}$. By Kato–Simon monotone convergence of closed quadratic forms (cited in App. C.2, Eq. C.13):

$$\lim_{\Xi_* \to \infty} L\big(L + \hat{U}(\Xi_*)\big)^{-1} |\Omega\rangle = L\big(L + \hat{U}\big)^{-1} P_{\mathcal{M}} |\Omega\rangle =: |\Psi_L\rangle,$$

and therefore (App. C.2, Eq. C.14):

$$\lim_{L \to \infty} \lim_{\Xi_* \to \infty} \left\langle \Omega \left| \frac{\hat{U}(\Xi_*)}{L + \hat{U}(\Xi_*)} \right| \Omega \right\rangle = \lim_{L \to \infty} \big(1 - \langle\Omega|\Psi_L\rangle\big) = \|(1 - P_{\mathcal{M}})|\Omega\rangle\|^2.$$

In particular, **if $\operatorname{Dom}(Q) = \{0\}$**, then $P_{\mathcal{M}} = 0$ and the exact quantum resolvent equals **$1$ identically for every $L > 0$** (after taking $\Xi_* \to \infty$ first).

## 2. Sharp Mehler–Hardy Criterion for Two Noncommuting Squeezed Quadratics

Work on $L^2(\mathbb{R})$ with $[\hat{q}, \hat{p}] = i$ ($\hbar = 1$) and the unitary Fourier convention $\widehat{\psi}(p) = (2\pi)^{-1/2} \int_{\mathbb{R}} e^{-ipq} \psi(q)\,dq$ (so $\widehat{e^{-Aq^2}}(p) = (2A)^{-1/2} e^{-p^2/(4A)}$). Consider two strictly positive squeezed harmonic-oscillator operators ($w_1, w_2 > 0$, $r > 0$):

$$\hat{H}_1 = \frac{w_1}{2}\big(e^{2r}\hat{q}^2 + e^{-2r}\hat{p}^2\big), \qquad \hat{H}_2 = \frac{w_2}{2}\big(e^{-2r}\hat{q}^2 + e^{2r}\hat{p}^2\big),$$

with cutoff clock operator $\hat{U}(\Xi_*) = e^{\min(\hat{H}_1, \Xi_*)} + e^{\min(\hat{H}_2, \Xi_*)}$ and limiting quadratic form:

$$Q[\psi] = \|e^{\hat{H}_1/2}\psi\|^2 + \|e^{\hat{H}_2/2}\psi\|^2.$$

### Step A (Necessary condition via Mehler's kernel + Schur's $L^2$ test + Hardy's Uncertainty Principle)

Let $\hat{N}_0 = \frac{1}{2}(\hat{q}^2 + \hat{p}^2)$ be the standard harmonic oscillator. For $t > 0$, Mehler's formula gives the integral kernel of $e^{-t\hat{N}_0}$:

$$K_t(x, y) = \frac{1}{\sqrt{2\pi \sinh t}} \exp\!\left(-\frac{(x^2 + y^2)\cosh t - 2xy}{2\sinh t}\right) = \frac{1}{\sqrt{2\pi\sinh t}} \exp\!\left(-\frac{\cosh t}{2\sinh t}\Big(y - \frac{x}{\cosh t}\Big)^2 - \frac{\tanh t}{2} x^2\right).$$

Completing the Gaussian integral over $y$ via Cauchy–Schwarz shows that every $\phi = e^{-t\hat{N}_0} f \in \operatorname{Dom}(e^{t\hat{N}_0})$ ($f \in L^2(\mathbb{R})$) obeys the pointwise Gaussian bound

$$|\phi(x)| \le C_t \|f\|_{L^2} \, e^{-\frac{1}{2}\tanh(t) x^2}, \qquad |\widehat{\phi}(\xi)| \le C_t \|f\|_{L^2} \, e^{-\frac{1}{2}\tanh(t) \xi^2}.$$

Moreover, the weighted kernel $M_t(x, y) := e^{\frac{1}{2}\tanh(t)x^2} K_t(x, y) = \frac{1}{\sqrt{2\pi\sinh t}} \exp\!\big(-\frac{\cosh t}{2\sinh t}(y - x/\cosh t)^2\big)$ satisfies $\int |M_t(x,y)|\,dy = (\cosh t)^{-1/2}$ and $\int |M_t(x,y)|\,dx = (\cosh t)^{1/2}$, so Schur's test gives the $L^2$ contraction bound $\|e^{\frac{1}{2}\tanh(t)x^2} \phi\|_{L^2} \le \|f\|_{L^2}$ (and identically for $\widehat{\phi}$).

Now let $\psi \in \operatorname{Dom}(Q) = \operatorname{Dom}(e^{\hat{H}_1/2}) \cap \operatorname{Dom}(e^{\hat{H}_2/2})$:
1. Changing to squeezed coordinates $\tilde{q} = e^r q$ diagonalizes $\hat{H}_1 = w_1 \hat{N}_1$ with $t_1 = w_1 / 2$, yielding both $|\psi(q)| \le C_1 e^{-A q^2}$ and $e^{A q^2}\psi \in L^2(\mathbb{R})$ with $A = \frac{1}{2}\tanh(w_1/2) e^{2r}$.
2. Changing to oppositely squeezed coordinates $\bar{p} = e^r p$ diagonalizes $\hat{H}_2 = w_2 \hat{N}_2$ with $t_2 = w_2 / 2$, yielding both $|\widehat{\psi}(p)| \le C_2 e^{-B p^2}$ and $e^{B p^2}\widehat{\psi} \in L^2(\mathbb{R})$ with $B = \frac{1}{2}\tanh(w_2/2) e^{2r}$.

By **Hardy's Uncertainty Principle** (1933) under our unitary Fourier convention: if $|\psi(q)| \le C_1 e^{-A q^2}$ and $|\widehat{\psi}(p)| \le C_2 e^{-B p^2}$ with $4AB > 1$, then $\psi \equiv 0$; at equality $4AB = 1$, Hardy's equality theorem forces $\psi(q) = c\, e^{-A q^2}$, which contradicts $e^{A q^2}\psi \in L^2(\mathbb{R})$ unless $c = 0$. Substituting $A$ and $B$ gives the exact collapse condition:

$$e^{4r}\tanh\!\Big(\frac{w_1}{2}\Big)\tanh\!\Big(\frac{w_2}{2}\Big) \ge 1 \quad \Longrightarrow \quad \operatorname{Dom}(Q) = \{0\}.$$

In the symmetric case $w_1 = w_2 = w$, this simplifies via $\tanh(w/2)e^{2r} = 1 \iff e^w \tanh r = 1$ to:

$$w \ge w_{\mathrm{crit}}(r) := \ln(\coth r).$$

**Consequence for $\lambda_{\min}(\hat{U}(\Xi_*))$ and criticality upper bound:** Whenever $\operatorname{Dom}(Q) = \{0\}$, necessarily $\lambda_{\min}(\hat{U}(\Xi_*)) \to \infty$ as $\Xi_* \to \infty$: if a sequence of unit vectors $\psi_k$ satisfied $Q_{\Xi_k}[\psi_k] \le C < \infty$, then $\hat{U}(\Xi_k) \ge \hat{H}_1 + \hat{H}_2$ (for $\Xi_k$ large on fixed spectral balls) keeps $\{\psi_k\}$ tight in both position and momentum (precompact in $L^2(\mathbb{R})$ by Kolmogorov–Riesz), so a norm-convergent subsequence $\psi_{k_j} \to \psi$ with $\|\psi\| = 1$ would satisfy $Q[\psi] \le \liminf Q_{\Xi_{k_j}}[\psi_{k_j}] \le C < \infty$, contradicting $\operatorname{Dom}(Q) = \{0\}$. At exact criticality ($4AB = 1$), evaluating $\langle 0 | \hat{U}(\Xi_*) | 0 \rangle$ via the Gaussian integral (Hardy $a = 1/2$: $\frac{4}{\sqrt{\pi}}\sqrt{\Xi_*} + O(\Xi_*^{-1/2})$) or Stirling's approximation on the squeezed-vacuum series ($\sum_{n \le \Xi_*/(2w)} (\pi n)^{-1/2} = \Theta(\sqrt{\Xi_*})$) yields the upper bound $\lambda_{\min}(\hat{U}(\Xi_*)) \le \langle 0 | \hat{U}(\Xi_*) | 0 \rangle = \Theta(\sqrt{\Xi_*})$, in sharp contrast to exponential divergence strictly above threshold ($4AB > 1$).

### Step B (Sufficiency below threshold via squeezed-vacuum Gaussians)

For a general centered Gaussian $\psi_\rho(q) \propto \exp(-\frac{1}{2} e^{2\rho} q^2)$ (squeezing parameter $\rho \in \mathbb{R}$), expanding in the eigenbasis of $\hat{H}_1$ (relative squeezing $r - \rho$) yields the standard squeezed-vacuum photon distribution $|\langle 2n | r-\rho \rangle|^2 = \operatorname{sech}(r-\rho) \frac{(2n)!}{4^n (n!)^2} \tanh^{2n}(r-\rho)$, hence

$$\langle \psi_\rho | e^{\hat{H}_1} | \psi_\rho \rangle = \frac{e^{w_1/2}}{\cosh(r - \rho) \sqrt{1 - e^{2w_1}\tanh^2(r - \rho)}},$$

which is finite if and only if $e^{w_1} |\tanh(r - \rho)| < 1 \iff |r - \rho| < \operatorname{artanh}(e^{-w_1})$. Similarly, $\langle \psi_\rho | e^{\hat{H}_2} | \psi_\rho \rangle < \infty \iff |r + \rho| < \operatorname{artanh}(e^{-w_2})$. A real $\rho$ satisfying both inequalities exists if and only if

$$2r < \operatorname{artanh}(e^{-w_1}) + \operatorname{artanh}(e^{-w_2}) \iff \tanh(2r) < \frac{e^{-w_1} + e^{-w_2}}{1 + e^{-(w_1+w_2)}} \iff e^{4r}\tanh\!\Big(\frac{w_1}{2}\Big)\tanh\!\Big(\frac{w_2}{2}\Big) < 1.$$

Whenever strict inequality holds, an open interval of Gaussians (and their finite polynomial excitations) lies in $\operatorname{Dom}(Q)$, so $\operatorname{Dom}(Q)$ is dense in $L^2(\mathbb{R})$ and $P_{\mathcal{M}} = \hat{1}$.

### Step C (Contrast with classical Wigner & perturbative $\hbar^n$ heuristics)

1. **Classical Wigner resolvent (Eq. 5.9 / Eq. C.15b):** For every $(q, p) \in \mathbb{R}^2$, $u_{\mathrm{cl}}(q, p) = e^{H_1(q,p)} + e^{H_2(q,p)} < \infty$. By dominated convergence against $W_{|0\rangle}(q, p) = \frac{1}{\pi} e^{-(q^2+p^2)}$, $\int W_{|0\rangle} \frac{u_{\mathrm{cl}}}{L + u_{\mathrm{cl}}} \, dq\, dp \to 0$ as $L \to \infty$ for **all** $w_1, w_2, r > 0$—completely blind to the threshold $e^{4r}\tanh(w_1/2)\tanh(w_2/2) = 1$.
2. **Cutoff-plus-Wigner-tail bound (Eq. 5.16 / Eqs. C.16a–d, flagged heuristic in fn. 18):** Setting $\Xi_* = \frac{1}{2}\log L$ in the 1-mode analogue gives $\frac{2\sqrt{L}}{L + 2\sqrt{L}} + \int_{\max(H_1, H_2) > \frac{1}{2}\log L} W_{|0\rangle}(q, p)\,dq\,dp = O(L^{-1/2}) + O(L^{-c}) \to 0$ as $L \to \infty$ for **all** $w_1, w_2, r > 0$, likewise failing to detect the noncommuting form-domain collapse (where taking $\Xi_* \to \infty$ first drives the exact resolvent to $1$ for every $L > 0$).
3. **All-orders $\hbar^n$ expansion (Eq. C.15e):** Because $u_0(q, p)$ is smooth on every compact ball around $(0, 0)$, the induction in Appendix C.2 Eqs. (C.15d)–(C.15e) makes every fixed $\hbar^n$ coefficient $O(L^{-1}) \to 0$ as $L \to \infty$—even in the supercritical regime where the exact nonperturbative resolvent equals $1$ identically for all $L > 0$.
4. **Asymmetric monotone ordering ($0 < \hat{H}_1 < \hat{H}_2$):** Choosing $w_2 / w_1 > e^{4r}$ guarantees $\hat{H}_2 - \hat{H}_1 > 0$ strictly (mimicking monotonicity of $\hat{\Xi}_y(v)$ along a null generator), yet $e^{4r}\tanh(w_1/2)\tanh(w_2/2) > 1$ is still achievable (e.g., $r = 0.2, w_1 = 2.0, w_2 = 5.0$) because $x \mapsto e^x$ is not operator monotone.

## 3. Explicit Scope Boundary

This derivation refutes the **heuristic inference method** of Eqs. (5.9)/(C.15b), Eq. (5.16)/(C.16a–d, fn. 18), and Eq. (C.15e) for general noncommuting exponentiated positive quadratics. It does **not** prove that Chandrasekaran's full multi-mode nonlinear gravitational clock operator Eq. (4.26) has trivial form domain; determining whether the nonlinear physical null-cone modes avoid or cross such UV obstructions remains open research task `T01` (with linearized round-cone Fock UV obstructions independently analyzed in external Siphon repo `S04`).
