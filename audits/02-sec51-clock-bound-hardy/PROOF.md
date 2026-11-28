# Analytical Derivation for Audit 02: Noncommuting Clock-Operator Domain Collapse

**Target:** V. Chandrasekaran, *An algebraic quantization of gravity from the null cone* (`arXiv:2611.34924v1`), Section 5.1 (pp. 35–38, Eqs. 5.9, 5.16 & Footnote 18) and Appendix C.2 (pp. 65–67, Eqs. C.11–C.16).

## 1. Exact Reformulation via Appendix C.2 (Eqs. C.13–C.14)

Let $Q_{\Xi_*}[\psi] = \langle\psi | \hat{U}(\Xi_*) | \psi\rangle$ be an increasing family of closed positive quadratic forms with monotone limit $Q[\psi] = \sup_{\Xi_* > 0} Q_{\Xi_*}[\psi]$ and form domain $\operatorname{Dom}(Q) = \{\psi \in \mathcal{H} : Q[\psi] < \infty\}$. Denote $\mathcal{M} = \overline{\operatorname{Dom}(Q)}$ and $P_{\mathcal{M}}$ the orthogonal projection onto $\mathcal{M}$. By monotone convergence of closed quadratic forms (Kato–Simon; Behrndt–Hassi–de Snoo–Wietsma, Ref. [82, Thm. 4.2] cited in App. C.2, Eq. C.13), taking $\Xi_* \to \infty$ at fixed $L > 0$ gives the **resolvent limit**:

$$\lim_{\Xi_* \to \infty} L\big(L + \hat{U}(\Xi_*)\big)^{-1} |\Omega\rangle = L\big(L + \hat{U}\big)^{-1} P_{\mathcal{M}} |\Omega\rangle =: |\Psi_L\rangle,$$

and therefore (App. C.2, Eq. C.14 and the following sentence, p. 66), for any unit vector $|\Omega\rangle$ ($\|\Omega\| = 1$), the **complementary resolvent expectation** obeys:

$$R(\Xi_*, L) := \left\langle \Omega \left| \frac{\hat{U}(\Xi_*)}{L + \hat{U}(\Xi_*)} \right| \Omega \right\rangle = 1 - \left\langle \Omega \left| \frac{L}{L + \hat{U}(\Xi_*)} \right| \Omega \right\rangle, \qquad \lim_{L \to \infty} \lim_{\Xi_* \to \infty} R(\Xi_*, L) = \lim_{L \to \infty} \big(1 - \langle\Omega|\Psi_L\rangle\big) = \|(1 - P_{\mathcal{M}})|\Omega\rangle\|^2.$$

In particular, **if $\operatorname{Dom}(Q) = \{0\}$**, then $P_{\mathcal{M}} = 0$: the resolvent $L(L + \hat{U}(\Xi_*))^{-1}|\Omega\rangle \to 0$, and the complementary expectation $R(\Xi_*, L)$ equals **$1$ identically for every $L > 0$** (after taking $\Xi_* \to \infty$ first).

## 2. Models and Sharp Mehler–Hardy Collapse Criterion

Work on $L^2(\mathbb{R})$ with $[\hat{q}, \hat{p}] = i$ ($\hbar = 1$) and the unitary Fourier convention $\widehat{\psi}(p) = (2\pi)^{-1/2} \int_{\mathbb{R}} e^{-ipq} \psi(q)\,dq$ (so $\widehat{e^{-Aq^2}}(p) = (2A)^{-1/2} e^{-p^2/(4A)}$). We analyze two canonical noncommuting 1-mode clock models:

1. **Hardy benchmark ($\alpha > 0$):**
   $$\hat{U}_{\mathrm{Hardy}}(\Xi_*) = e^{\min(2\alpha \hat{q}^2, \Xi_*)} + e^{\min(2\alpha \hat{p}^2, \Xi_*)}, \qquad Q_{\mathrm{Hardy}}[\psi] = \|e^{\alpha \hat{q}^2}\psi\|^2 + \|e^{\alpha \hat{p}^2}\psi\|^2.$$
2. **Two strictly positive squeezed harmonic-oscillator operators ($w_1, w_2 > 0$, $r > 0$):**
   $$\hat{H}_1 = \frac{w_1}{2}\big(e^{2r}\hat{q}^2 + e^{-2r}\hat{p}^2\big), \qquad \hat{H}_2 = \frac{w_2}{2}\big(e^{-2r}\hat{q}^2 + e^{2r}\hat{p}^2\big),$$
   with cutoff clock operator and limiting quadratic form:
   $$\hat{U}(\Xi_*) = e^{\min(\hat{H}_1, \Xi_*)} + e^{\min(\hat{H}_2, \Xi_*)}, \qquad Q[\psi] = \|e^{\hat{H}_1/2}\psi\|^2 + \|e^{\hat{H}_2/2}\psi\|^2.$$

*(Restoring $\hbar$ via $[\hat{q}, \hat{p}] = i\hbar$ rescales the dimensionless harmonic energies by $\hbar$, replacing $w_j \mapsto \hbar w_j$ in the collapse threshold $e^{4r}\tanh(\hbar w_1/2)\tanh(\hbar w_2/2) \ge 1$ below. At any fixed classical parameters $(w_1, w_2, r)$, collapse sets in as a non-analytic transition at a finite critical $\hbar_c > 0$, so no formal power series in $\hbar$ around $\hbar = 0$ (such as Eq. C.15e) can detect it.)*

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

(For the Hardy benchmark, $Q_{\mathrm{Hardy}}[\psi] < \infty$ directly yields $e^{\alpha q^2}\psi \in L^2$ and $e^{\alpha p^2}\widehat{\psi} \in L^2$, so by the $L^2$ Hardy theorem of Cowling–Price (1983), which includes the equality case, $\operatorname{Dom}(Q_{\mathrm{Hardy}}) = \{0\}$ whenever $\alpha \ge 1/2$.) In the symmetric squeezed case $w_1 = w_2 = w$, the threshold simplifies via $\tanh(w/2)e^{2r} = 1 \iff e^w \tanh r = 1$ to:

$$w \ge w_{\mathrm{crit}}(r) := \ln(\coth r).$$

### Step A2 (Divergence of $\lambda_{\min}(\hat{U}(\Xi_*))$ and exact criticality upper bound)

1. **Spectral-tail precompactness ($\lambda_{\min}(\hat{U}(\Xi_*)) \to \infty$ whenever $\operatorname{Dom}(Q) = \{0\}$):**
   Suppose for contradiction that a sequence of unit vectors $\psi_k \in L^2(\mathbb{R})$ and cutoffs $\Xi_k \to \infty$ satisfied $Q_{\Xi_k}[\psi_k] \le C < \infty$.
   - *Squeezed model:* For any spectral cutoff $R > 0$ and all $k$ with $\Xi_k \ge R$ (discarding the finitely many earlier indices $\Xi_k < R$, which cannot affect precompactness), the spectral theorem for $\hat{H}_1$ gives $\hat{U}(\Xi_k) \ge e^{\min(\hat{H}_1, \Xi_k)} \ge e^R \mathbf{1}_{\hat{H}_1 \ge R}$, hence $\|\mathbf{1}_{\hat{H}_1 \ge R}\psi_k\|^2 \le C e^{-R} \to 0$ uniformly over all large $k$. Because $\hat{H}_1$ is a harmonic oscillator with purely discrete spectrum, $\mathbf{1}_{\hat{H}_1 < R}$ has finite rank, so $\{\psi_k\}$ is totally bounded (precompact) in $L^2(\mathbb{R})$.
   - *Hardy benchmark:* Likewise, for any $R > 0$ and all $k$ with $\Xi_k \ge 2\alpha R^2$ (again ignoring the finitely many earlier indices), $\hat{U}_{\mathrm{Hardy}}(\Xi_k) \ge e^{2\alpha R^2}\mathbf{1}_{|q| \ge R}$ and $\hat{U}_{\mathrm{Hardy}}(\Xi_k) \ge e^{2\alpha R^2}\mathbf{1}_{|p| \ge R}$, giving uniform simultaneous position- and momentum-tail bounds $\int_{|q|\ge R}|\psi_k(q)|^2\,dq \le C e^{-2\alpha R^2}$ and $\int_{|p|\ge R}|\widehat{\psi}_k(p)|^2\,dp \le C e^{-2\alpha R^2}$; by Pego's compactness criterion (1985; equivalently via Kolmogorov–Riesz–Fréchet once uniform momentum tails yield $L^2$-equicontinuity), $\{\psi_k\}$ is precompact in $L^2(\mathbb{R})$.
   Passing to a norm-convergent subsequence $\psi_{k_j} \to \psi$ with $\|\psi\| = 1$, for every fixed $M > 0$ the boundedness of $\hat{U}(M)$ and monotonicity $\Xi_{k_j} \ge M$ (for $j$ large) give
   $$Q_M[\psi] = \lim_{j \to \infty} Q_M[\psi_{k_j}] \le \liminf_{j \to \infty} Q_{\Xi_{k_j}}[\psi_{k_j}] \le C.$$
   Taking $\sup_{M > 0}$ yields $Q[\psi] = \sup_{M > 0} Q_M[\psi] \le C < \infty$, contradicting $\operatorname{Dom}(Q) = \{0\}$. Thus $\lambda_{\min}(\hat{U}(\Xi_*)) \to \infty$ as $\Xi_* \to \infty$.

2. **Exact $\Theta(\sqrt{\Xi_*})$ upper bound on the critical curve ($4AB = 1$):**
   On the critical curve $e^{4r}\tanh(w_1/2)\tanh(w_2/2) = 1$ (equivalently $2r = \operatorname{artanh}(e^{-w_1}) + \operatorname{artanh}(e^{-w_2})$), define the **critically squeezed Gaussian trial state** $\psi_{\rho_*}(q) = \pi^{-1/4} e^{\rho_*/2} \exp(-\frac{1}{2} e^{2\rho_*} q^2)$ with
   $$\rho_* := r - \operatorname{artanh}(e^{-w_1}) = \operatorname{artanh}(e^{-w_2}) - r.$$
   Then $\delta_1 := r - \rho_* = \operatorname{artanh}(e^{-w_1})$ satisfies $e^{w_1}\tanh\delta_1 = 1$, and $\delta_2 := r + \rho_* = \operatorname{artanh}(e^{-w_2})$ satisfies $e^{w_2}\tanh\delta_2 = 1$ simultaneously. Expanding $\langle \psi_{\rho_*} | e^{\min(\hat{H}_j, \Xi_*)} | \psi_{\rho_*} \rangle$ in the eigenbasis of $\hat{H}_j$ (eigenvalues $w_j(2n + 1/2)$ on even states), every term below cutoff $N_j = \lfloor \Xi_*/(2w_j) - 1/4 \rfloor$ has $e^{2n w_j}\tanh^{2n}\delta_j = 1$, while the geometric tail $n > N_j$ is $O(\Xi_*^{-1/2})$. Using $\operatorname{sech}\delta_j = \sqrt{1 - e^{-2w_j}}$ (hence $e^{w_j/2}\operatorname{sech}\delta_j = \sqrt{2\sinh w_j}$) and $\sum_{n=0}^{N_j} \frac{(2n)!}{4^n(n!)^2} = \frac{2}{\sqrt{\pi}}\sqrt{N_j} + O(1)$, we obtain:
   $$\lambda_{\min}(\hat{U}(\Xi_*)) \le \langle \psi_{\rho_*} | \hat{U}(\Xi_*) | \psi_{\rho_*} \rangle = \frac{2}{\sqrt{\pi}} \left(\sqrt{\frac{\sinh w_1}{w_1}} + \sqrt{\frac{\sinh w_2}{w_2}}\right)\sqrt{\Xi_*} + O(1) = \Theta(\sqrt{\Xi_*}).$$
   - **Important distinction for unequal frequencies ($w_1 \ne w_2$):** The critically squeezed state $\psi_{\rho_*}$ reduces to the ordinary vacuum $|0\rangle$ ($\rho_* = 0$) **only in the symmetric case $w_1 = w_2$** (and the Hardy benchmark $\alpha = 1/2$, where $\langle 0 | \hat{U}_{\mathrm{Hardy}}(\Xi_*) | 0 \rangle = \frac{4}{\sqrt{\pi}}\sqrt{\Xi_*} + O(\Xi_*^{-1/2})$ matches the $w_1, w_2 \to 0$ limit above). When $w_1 < w_2$ on the critical curve, $\rho_* < 0$ and $e^{w_2}\tanh r > 1$, so the **unsqueezed** vacuum expectation $\langle 0 | \hat{U}(\Xi_*) | 0 \rangle$ grows **exponentially** in $\Xi_*$ (e.g., at $r = \frac{1}{2}\ln 2, w_1 = \ln(9/5), w_2 = \ln 15$, $e^{w_2}\tanh r = 5$ and $\langle 0 | \hat{U}(\Xi_*) | 0 \rangle$ reaches $\approx 157, 3.99\times 10^4, 1.40\times 10^7$ at $\Xi_* = 10, 20, 30$, while $\langle \psi_{\rho_*} | \hat{U}(\Xi_*) | \psi_{\rho_*} \rangle$ stays $\Theta(\sqrt{\Xi_*})$).

3. **Strictly supercritical regime ($4AB > 1$):**
   For the Hardy benchmark, the Slepian time-bandlimiting inequality $\lambda_{\min}(\hat{U}_{\mathrm{Hardy}}(\Xi_*)) \ge e^{\Xi_*}(1 - \|P_R Q_R\|)$ with $R = \sqrt{\Xi_*/(2\alpha)}$ holds for every $\alpha > 0$. By the Fuchs–Slepian asymptotic $1 - \|P_R Q_R\| \sim 2\sqrt{\pi R^2}\, e^{-2R^2} = \sqrt{2\pi \Xi_*/\alpha}\, e^{-\Xi_*/\alpha}$, this lower bound diverges for **$\alpha \ge 1$** ($\Theta(\sqrt{\Xi_*})$ at $\alpha = 1$ and exponentially $\sim \sqrt{\Xi_*}\,e^{(1 - 1/\alpha)\Xi_*}$ for $\alpha > 1$, tested numerically at $\alpha = 1.50$ in `clock_domain_audit.py`), whereas it decays to $0$ on the intermediate supercritical strip $\alpha \in (1/2, 1)$ (where $\lambda_{\min} \to \infty$ is still guaranteed by Step A2(1)'s precompactness proof). For supercritical squeezed models ($4AB > 1$), Step A2(1) proves $\lambda_{\min}(\hat{U}(\Xi_*)) \to \infty$ analytically and `clock_domain_audit.py` reports the measured rapid growth across finite cutoffs $\Xi_* \in \{10, 20, 30\}$ (without claiming an unproved uniform exponential lower-rate constant across all $(w_1, w_2, r)$).

### Step B (Sufficiency below threshold via squeezed-vacuum Gaussians)

For a general centered Gaussian $\psi_\rho(q) \propto \exp(-\frac{1}{2} e^{2\rho} q^2)$ (squeezing parameter $\rho \in \mathbb{R}$), expanding in the eigenbasis of $\hat{H}_1$ (relative squeezing $r - \rho$) yields the standard squeezed-vacuum photon distribution $|\langle 2n | r-\rho \rangle|^2 = \operatorname{sech}(r-\rho) \frac{(2n)!}{4^n (n!)^2} \tanh^{2n}(r-\rho)$, hence

$$\langle \psi_\rho | e^{\hat{H}_1} | \psi_\rho \rangle = \frac{e^{w_1/2}}{\cosh(r - \rho) \sqrt{1 - e^{2w_1}\tanh^2(r - \rho)}},$$

which is finite if and only if $e^{w_1} |\tanh(r - \rho)| < 1 \iff |r - \rho| < \operatorname{artanh}(e^{-w_1})$. Similarly, $\langle \psi_\rho | e^{\hat{H}_2} | \psi_\rho \rangle < \infty \iff |r + \rho| < \operatorname{artanh}(e^{-w_2})$. A real $\rho$ satisfying both inequalities exists if and only if

$$2r < \operatorname{artanh}(e^{-w_1}) + \operatorname{artanh}(e^{-w_2}) \iff \tanh(2r) < \frac{e^{-w_1} + e^{-w_2}}{1 + e^{-(w_1+w_2)}} \iff e^{4r}\tanh\!\Big(\frac{w_1}{2}\Big)\tanh\!\Big(\frac{w_2}{2}\Big) < 1.$$

Whenever strict inequality holds, choose any $\rho$ in the open interval satisfying both $|r - \rho| < \operatorname{artanh}(e^{-w_1})$ and $|r + \rho| < \operatorname{artanh}(e^{-w_2})$. For every squeezed number state $\psi_{\rho,n} = S(\rho)|n\rangle$ ($n \ge 0$), for $\delta \ne 0$ the Bogoliubov overlap $|\langle k | S(\delta) | n\rangle|^2$ is bounded by a polynomial in $k$ times $|\tanh(\delta)|^k$ (and at $\delta = 0$ is supported solely on $k = n$), so $\langle \psi_{\rho,n} | e^{\hat{H}_j} | \psi_{\rho,n}\rangle < \infty$ under the same strict inequality $e^{w_j}|\tanh(r \mp \rho)| < 1$. Because $\{S(\rho)|n\rangle\}_{n \ge 0}$ is an orthonormal basis of $L^2(\mathbb{R})$, $\operatorname{Dom}(Q)$ is dense in $L^2(\mathbb{R})$ and $P_{\mathcal{M}} = \hat{1}$.

### Step C (Contrast with classical Wigner & perturbative $\hbar^n$ diagnostics)

1. **Classical Wigner complementary expectation (Eq. 5.9 / Eq. C.15b — classical diagnostic):** For every $(q, p) \in \mathbb{R}^2$, $u_{\mathrm{cl}}(q, p) = e^{H_1(q,p)} + e^{H_2(q,p)} < \infty$. By dominated convergence against $W_{|0\rangle}(q, p) = \frac{1}{\pi} e^{-(q^2+p^2)}$, $\int W_{|0\rangle} \frac{u_{\mathrm{cl}}}{L + u_{\mathrm{cl}}} \, dq\, dp \to 0$ as $L \to \infty$ for **all** $w_1, w_2, r > 0$—completely blind to the threshold $e^{4r}\tanh(w_1/2)\tanh(w_2/2) = 1$.
2. **Cutoff-plus-focusing-tail heuristic (Eq. 5.16 / Eq. C.16c–d, flagged heuristic in fn. 18):** In Footnote 18 (p. 37), Chandrasekaran notes that integrating `(C.16c)` against $W_{\Omega_{\mathscr{A}}}$ bounds the change in the classical expectation value of $\bar{u}_*/(L+\bar{u}_*)$ as $\Xi_*$ increases from $\frac{1}{2}\log(L/b)$ to $\infty$ at fixed $L$, and writes verbatim that *"using it to estimate the increase of the exact matrix element (5.7) is a heuristic for the noncommuting operators in (4.26)"* (note `(C.16a)` is an operator-monotonicity bound, not a Wigner integral; p. 37 also frames the overall argument as *"strong evidence"* rather than a proof). Setting $\Xi_* = \frac{1}{2}\log L$ in the 1-mode analogue gives $\frac{2\sqrt{L}}{L + 2\sqrt{L}} + \int_{\max(H_1, H_2) > \frac{1}{2}\log L} W_{|0\rangle}(q, p)\,dq\,dp = O(L^{-1/2}) + O(L^{-c}) \to 0$ as $L \to \infty$ for **all** $w_1, w_2, r > 0$, failing to detect the noncommuting form-domain collapse (where taking $\Xi_* \to \infty$ first drives $R(\Xi_*, L)$ to $1$ for every $L > 0$).
3. **All-orders $\hbar^n$ diagnostic (Eqs. C.15d–C.15e — author notes insufficiency at finite $\hbar$, p. 37):** Chandrasekaran notes on p. 37 that *"derivatives at $\phi_0$ suffice order by order, but at finite $\hbar$ the desired overlap also depends on the probability of time delays in the incoming state itself."* Consistent with that caveat, because $u_0(q, p) \equiv u_{\mathrm{cl}}(q, p)$ is smooth on every compact ball around $(0, 0)$, the local Taylor expansion of $W_{\Omega_{\mathscr{A}}}$ around $\phi = \phi_0$ in Eq. (C.15e) evaluates derivatives at $\phi = \phi_0$ and is $O(L^{-1})$ at every fixed order in $\hbar$, while integrating each Moyal coefficient $f_n$ from Eq. (C.15d) globally against the unexpanded fixed-width Gaussian $W_{|0\rangle}$ gives $o(1) \to 0$ as $L \to \infty$ (odd-order coefficients vanish identically whenever all odd $u_{2k+1} \equiv 0$, e.g. $f_1 = L u_1/(L+u_0)^2 \equiv 0$ in Eq. C.15c for both models and $f_{2k+1} \equiv 0$ in the separable Hardy model where $u_n \equiv 0$ for all $n \ge 1$, whereas even-order Moyal terms $f_2, f_4, \dots$ remain nonzero via $[u_0 \star f_0]_{\hbar^2}$ in Eq. 5.12; the leading $n=0$ integral decays slower than $O(L^{-1})$ whenever $\frac{1}{2}\max(w_1, w_2) e^{2r} \ge 1$ or $\alpha \ge 1/2$, while nonzero higher-order Moyal integrals can decay either faster or slower than $O(L^{-1})$—for instance, for $\alpha > 1/2$, Hardy's $\int W_{|0\rangle} f_2\,dq\,dp = \Theta((\ln L)\,L^{-1/\alpha})$ is $o(L^{-1})$ on $\alpha \in (1/2, 1)$ and slower than $O(L^{-1})$ for $\alpha \ge 1$—yet every fixed-order term still vanishes as $L \to \infty$)—even in the supercritical regime where the exact nonperturbative complementary expectation equals $1$ identically for all $L > 0$.
4. **Asymmetric monotone ordering ($0 < \hat{H}_1 < \hat{H}_2$):** Choosing $w_2 / w_1 > e^{4r}$ guarantees $\hat{H}_2 - \hat{H}_1 > 0$ strictly (mimicking monotonicity of $\hat{\Xi}_y(v)$ along a null generator), yet $e^{4r}\tanh(w_1/2)\tanh(w_2/2) \ge 1$ is still achievable (e.g., $r = 0.2, w_1 = 2.0, w_2 = 5.0$ supercritical, or $r = \frac{1}{2}\ln 2, w_1 = \ln(9/5), w_2 = \ln 15$ critical) because $x \mapsto e^x$ is not operator monotone.

## 3. Explicit Scope Boundary

This derivation provides a rigorous 1-mode counterexample to the **heuristic transfer flagged in Footnote 18** (using the integrated classical focusing bound `(C.16c)` in Eq. `5.16` to estimate the exact noncommuting matrix element `5.7` and conclude `5.19`) and to the **form-domain density claim closing Appendix C.2** (p. 67), while confirming that classical Wigner diagnostics (`5.9`/`C.15b`) and fixed-order $O(\hbar^n)$ expansions (`C.15e`) are blind to the transition. It does **not** prove that Chandrasekaran's full multi-mode nonlinear gravitational clock operator Eq. (4.26) has trivial form domain; determining whether the nonlinear physical null-cone modes avoid or cross such UV obstructions remains open research task `T01` (with linearized round-cone Fock UV obstructions independently analyzed in external Siphon repos `S04` and `S15`).
