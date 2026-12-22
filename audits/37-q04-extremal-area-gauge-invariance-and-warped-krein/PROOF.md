# Audit 37 (`arXiv:2611.34924v5`): Co-Moving Extremal Area, Two-Parameter Gauge Invariance, Corrected Warped Krein Theorem & BRST/Tube Obstructions

- **Target:** V. Chandrasekaran, *An algebraic quantization of gravity from the null cone*, `arXiv:2611.34924v5` (14 Dec 2026), Sec. 5.6 Eqs. `(5.67)`, `(5.94)`–`(5.116)` and App. D.4 Eqs. `(D.75)`–`(D.97)`.
- **Claim / Task:** `C09` / `T07` (question `Q04` / assumption `A09`), extending Audit 35 (`35-q04-matched-collar-conical-spin2-determinant`) and cross-referenced against Dong–Harlow–Marolf (`1811.05382`), Dong–Marolf (`1910.06329`), Bastianelli–Bonezzi–Melis (`2206.13287`), Avramidi–Esposito (`hep-th/9708163`), Vassilevich (`hep-th/0306138`), Solodukhin (`1502.03758`), and Sen (`1205.0971`).
- **Date:** `2026-12-22T18:00Z`
- **Stack:** Python 3.12 (`stdlib`, `sympy`, `numpy`, `mpmath`, `pytest`; zero `scipy`).
- **Epistemic Boundary:** Automated Layer 1 symbolic, 35-dps `mpmath`, and numerical convergence checks under explicit smooth-background, linearized-replica hypotheses; this audit **halves** the Audit 35 discrepancy from `+4` to `+2` (`K_4^{ext,bare} = 122/45`) and **explicitly does NOT close Q04** or establish that an area redefinition rescues `arXiv:2611.34924v5` (see Section 4, Gates G1–G7).

---

## 1. Conditional Main Result & Honest Q04 Accounting

Audit 35 showed that, on a smooth 4D Euclidean Schwarzschild bolt ($\chi(S^2) = 2$, smooth cigar baseline $B = 212/45$), freezing the codimension-2 surface position $X = \bar X$ shifts the linear replica curvature coefficient by $\Delta K_4^{\rm frozen} = -4$ ($212/45 \to 32/45$, leaving a $+4$ discrepancy). Audit 37 proves that the frozen-embedding prescription violates normal diffeomorphism invariance and is explicitly gauge-dependent in two independent gauge families, whereas promoting $S$ to a co-moving extremal surface $H_a[g, X_{\rm ext}] = 0$ restores exact two-parameter gauge invariance of the logarithmic insertion coefficient and supplies **exactly half** of the Audit 35 deficit:

$$
\Delta K_4^{\rm frozen} = -4, \qquad
\Delta K_4^{\rm emb} = +2, \qquad
\Delta K_4^{\rm ext} = -2, \qquad
K_4^{\rm ext,\,bare} = \frac{212}{45} - 4 + 2 = \frac{122}{45}, \qquad
\left.\partial_n a_4^{\rm ext,\,bare}\right|_{n=1} = +2.
$$

In the notation of Audit 35, $X_{\rm remaining}(n) = X_{\rm emb}(n) + X_{\rm unresolved}(n)$ with $(X_{\rm emb}(1), X_{\rm emb}'(1)) = (0, -2)$. Recovering the $212/45$ curvature target therefore leaves an **open** physical obligation:

$$
X_{\rm unresolved}(1) - X_{\rm unresolved}'(1) = +2
\qquad\big(\text{reducing to } X_{\rm unresolved}'(1) = -2 \text{ if the smooth } n=1 \text{ baseline is preserved}\big).
$$

| Prescription on 4D Euclidean Schwarzschild ($S^2$, $\chi = 2$) | $\Delta K_4$ | $K_4$ | $\partial_n a_4\vert_{n=1}$ | $\partial_{\alpha_{\rm gf}} K_4\vert_{1}$ | $\delta_\beta K_4$ ($\lambda = \frac{\beta}{1-2\beta}$) | Status |
|---|---:|---:|---:|---:|---:|---|
| Bare off-shell FPS ($O_{\rm EH} + O_{\rm gf}$, $t \ll \delta^2$) | $0$ | $\frac{212}{45}$ | $0$ | $0$ *(linear $O(n-1)$)* | $0$ *(linear $O(n-1)$)* | Tachyonic on $n > 1$; sharp-cone Friedrichs limit is $\frac{32}{45}$ |
| Frozen-embedding brane (Audit 35, $X = \bar X$) | $-4$ | $\frac{32}{45}$ | $+4$ | $-2$ | $+\frac{16}{3}\lambda^2$ | **Gauge-dependent** (breaks normal diffs $v^\perp\vert_S \neq 0$) |
| **Co-moving extremal surface** ($H_a[g, X_{\rm ext}] = 0$, bare area) | **$-2$** | **$\frac{122}{45}$** | **$+2$** | **$0$** | **$0$** | **Two-parameter gauge-invariant**; leaves $+2$ **OPEN** |

**Why the fixed-mass Legendre check does NOT close Q04:** In the restricted Gaussian model with $n$-independent kernel $m_n = m_1$, the fixed-mass entropy $S_{\rm rep}(s_M + \Delta s) = \log Z_1 + s_M/\hbar$ is **structurally blind** to the brane coefficient $a$ (reflecting the tautology $Z(\beta) = \int dA\,Z_1(A; \beta)$), so it cannot distinguish frozen from extremal sectors or rescue `arXiv:2611.34924v5` (which defines $s$ as bare geometric area $A/(4 G_N \hbar)$, not a renormalized operator). Allowing $m_n = m_1 + (n-1) m_p$ immediately produces the nonzero residual $m_p/(2 m_1) \neq 0$.

---

## 2. Four-Tier Epistemic Provenance Table

| Tier | Method & Guarantee | Certified Results in Audit 37 | Witness Anchor(s) |
|---|---|---|---|
| **Tier 1** | Machine-proved exact symbolic algebra (`sympy`, rational arithmetic) | ODE-verified Schwarzschild metric $R_s^2 = b^2 + r^2/2 + r^4/(48 b^2)$ (positive $+1/48$, rejecting $-1/48$), Fermi $A^{(2)}[h,\xi]$ with 2D trace cancellation and $J = (-\Delta_{S^2}+1/b^2)I_2$, curved Ward identity $P = G - \operatorname{div}_\perp P_A$, $P L v = -J v^\perp\vert_S$, exact 6-zero-mode $S^2$ CKV ($a_2'(S^2, D_{\rm CKV}) = 8/3 - 6 = -10/3$), slaved-extremal ($\det J$ cancels) vs. integrated-brane ($-\frac{4}{3}\log(b/\ell_P) + \frac{2}{3}\log(1-n)$ branch point), exact **two-parameter gauge invariance** ($\alpha_{\rm gf}: -2+2=0$ and $\beta: +\frac{16}{3}\lambda^2 - \frac{16}{3}\lambda^2 = 0$) plus Bastianelli–Bonezzi–Melis off-shell bulk identity, 3 independent analytic derivations of $F_{\rm emb} = b^2/t^2 + 1/t$ ($\Delta K_4^{\rm emb} = +2$) + flat $T^2$ zero-mode caveat, bare quadratic contraction ($-2 b^2/\epsilon_{\rm UV}^2 + 2\log(b/\epsilon_{\rm UV})$), structural blind-identity theorem + nonzero $m_p/(2 m_1)$ countertest + $G_N$ ($-23/6$ vs. $-2$) & Euler ($-32\pi^2 c_3\chi(S)$) accounting, warped ghost FPS ($+22/45$), exact warped centrifugal shift $(s\sigma + \sigma^2/3)/b^2$, **corrected** single-channel Krein jump $\Delta a_4^{\rm K-F} = E_0\nu - s\sigma\nu - \frac{2}{3}\nu^3$ & linearized ghost decoupling ($\Delta K_4^{\rm gh,K-F} = 0$), first-principles Bernoulli derivation of the absolute Friedrichs cusp $K_{4,F}(s,E_0;d) = \frac{1}{45} - \frac{s^2}{6} + E_0(\frac{1}{6} - \frac{ds}{2}) \to 2d - \frac{58}{45}$ ($32/45$ vs. $-148/45$) & excess Krein restoration ($+8-4=+4$), $n > 1$ BRST Friedrichs $H^1$ form-domain obstruction & unconditional Krein $L^2$ obstruction, **coupled Ch.A + transverse-trace tube BC counterexample** ($\mathcal{B}_c = -v$), projected Ch.C/Ch.B BCs, unequal-smearing FPS density, and 2D vanishing-capacity integral $\int_\delta^R r\lvert\chi'\rvert^2 dr = 1/\log(R/\delta)$. | `test_fermi_schwarzschild_...`, `test_slaved_extremal_...`, `test_two_parameter_gauge_...`, `test_independent_F_emb_...`, `test_bare_contraction_...`, `test_warped_ghost_fps_...`, `test_absolute_sharp_cone_...`, `test_n_gt_1_brst_...`, `test_coupled_cha_tube_...` |
| **Tier 2** | 35-dps `mpmath` quadrature | Bessel–Mellin moments $M_0(\nu) = \nu$ (max err $2.26 \times 10^{-36}$) and $M_1(\nu) = \frac{2}{3}\nu(1-\nu^2)$ (max err $5.64 \times 10^{-37}$) verified across $\nu \in \{1/5, 1/2, 4/5\}$. | `test_35dps_bessel_moments_and_coupled_3x3_krein_spectral_verification` |
| **Tier 3** | High-precision numerical convergence & spectral verification | **3-grid radial convergence** of exact $7\times 7$ coupled Schwarzschild $F_{\rm emb}(t)$ on $N \in \{72, 144, 216\}$ at $t \in \{0.016, 0.008, 0.004\}$ via vectorized block-Schur Talbot contour (matched to dense `eigh` within $3\times 10^{-9}$ across BLAS backends: $2.78 \times 10^{-10}$ on Apple Accelerate, $2.98 \times 10^{-9}$ on Linux OpenBLAS; $< 10^{-12}$ relative), yielding $t\to 0$ continuum $c_1 = 0.998985$ (`t + t log t` fit) / $0.995767$ (linear fit); **full coupled $3\times 3$ warped ghost half-integral Bessel spectral solver** ($M=80$, cancellation-free geometry, orth err $1.10\times 10^{-14}$) at $\nu = 1/2$ confirming $-0.333340$ (exact $-1/3$, err $6.36\times 10^{-6}$) for $\sigma = +1/2$ and $+0.166664$ (exact $+1/6$, err $2.26\times 10^{-6}$) for $\sigma = -1/2$, decisively refuting the omitted-centrifugal $-1/24 = -0.041667$. | `test_3grid_radial_convergence_F_emb_numerical`, `test_35dps_bessel_moments_and_coupled_3x3_krein_spectral_verification` |
| **Tier 4** | Open physical & continuum obligations | Gates **G1–G7** (Section 4): derivation of $X_{\rm ext}[g]$ from `v5`'s fluctuating marginally trapped cut ($\Theta_\ell = 0, \Theta_n < 0$ vs. $\mathrm{II} = 0$); functional measure & regulator consistency; resolution of the $n > 1$ $r^{-1/n}$ trace-channel BRST $H^1$ obstruction; full coupled metric+ghost excised-tube BCs and Avramidi–Esposito strong-ellipticity analysis; sharp-cone domain definition of nonlocal $P^\dagger J^{-1} P$; complete composite-operator renormalization ($G_N$, Euler, surface tadpoles); constrained fixed-mass Hessian & reweighting. | Open (not closed by Layer 1) |

---

## 3. Summary of Certified Results

### 3.1 Co-Moving Extremal Area, Slaved vs. Fluctuating Brane & 6-Zero-Mode CKV (`extremal_area_schur_and_gauge.py`)

1. **Corrected Quartic Schwarzschild Metric Expansion:** Solving $R_s'(r)^2 = 1 - b/R_s(r)$, $R_s(0) = b$, $f = 2 b R_s'$ directly yields
   $$R_s(r) = b + \frac{r^2}{4 b} - \frac{r^4}{48 b^3} + \frac{11 r^6}{2880 b^5} + O(r^8), \qquad R_s(r)^2 = b^2 + \frac{r^2}{2} + \frac{r^4}{48 b^2} + O(r^6), \qquad f(r) = r - \frac{r^3}{6 b^2} + \frac{11 r^5}{240 b^4} + O(r^7),$$
   confirming the positive $+r^4/(48 b^2)$ coefficient in $R_s^2$ (negative control: $-r^4/(48 b^2)$ leaves a nonzero ODE residual).
2. **Exact Second Variation, Ward Identity & Schur Complement:** Expanding $\mathrm{Area}[\bar g + \varepsilon h, \bar X + \varepsilon\xi]$ in Fermi coordinates around the Ricci-flat totally geodesic bolt $S$ (verified `Ric0 == 0` and orthonormal sectionals $(k_{01}, k_{02}, k_{12}, k_{23}) = (1, -1/2, -1/2, 1)/b^2$) gives exact 2D trace cancellation and
   $$A^{(2)}[h, \xi] = -\frac{1}{4}\|\hat h_T\|^2 - \langle\xi, P h\rangle + \frac{1}{2}\langle\xi, J\xi\rangle, \qquad (P h)_a = D^A h_{aA} - \frac{1}{2}\nabla_a h_T, \qquad J = \left(-\Delta_{S^2} + \frac{1}{b^2}\right) I_2.$$
   At $S$, direct covariant differentiation verifies the curved Ward identity $P_a[h] = G_a[h] - \nabla^b \hat h_{ab}^{\rm (Ch.A)}$, and finite normal diffeomorphisms satisfy $h_{AB}|_S = 0$ and $P L v = -J v^\perp|_S$. Completing the square yields $A_{\rm ext}^{(2)}[h] = -\frac{1}{4}\|\hat h_T\|^2 - \frac{1}{2}\langle P h, J^{-1} P h\rangle$, giving the quadratic-form insertion $\Delta(\mathcal{G} O)_{\rm emb} = -8\pi(1 - n)\,P^\dagger J^{-1} P$.
3. **Slaved Extremal Surface vs. Integrated Fluctuating Brane:**
   - **Slaved extremal surface:** Under the finite-dimensional delta-functional insertion $1 = \int \mathcal{D}X\,\delta(H_a[g, X])\,|\det J|$ with a common regulator and inner product, the Jacobian cancels identically (zero net $\det J$ factor).
   - **Integrated fluctuating brane:** Performing the Gaussian integral $\int \mathcal{D}\xi\,\exp(-\nu(-\langle\xi, P h\rangle + \frac{1}{2}\langle\xi, J\xi\rangle))$ ($\nu = \frac{1-n}{4 G_N} > 0$ for $n < 1$) generates the **identical** graviton Schur shift **plus** $(\det(\nu J))^{-1/2}$. From $\operatorname{Tr}(e^{-t J}) = \frac{2 b^2}{t} - \frac{4}{3} + O(t)$ ($\ker J = \{0\}$), $\zeta_J(0) = a_2(S^2, J) = -\frac{4}{3}$, so $\log[(\det(\nu J))^{-1/2}]$ carries both $-\frac{4}{3}\log(b/\ell_P)$ and the **non-analytic branch point** $-\frac{1}{2}\zeta_J(0)\log(1-n) = +\frac{2}{3}\log(1 - n)$ at $n = 1$.
4. **Exact 6-Zero-Mode $S^2$ CKV Operator:** Direct covariant computation verifies $P_{\rm CKV}^\dagger P_{\rm CKV} = 2 D_{\rm CKV}$ with $D_{\rm CKV} = -\nabla_{S^2}^2 - \mathrm{Ric}_{S^2}$. Both polar ($\ell=1$, 3 modes) and axial ($\ell=1$, 3 modes) vector harmonics lie in $\ker D_{\rm CKV}$ (verified directly on $v_A = D_A\cos\theta$ and $v = \sin^2\theta\,d\phi = \partial_\phi^\flat$; $\ell=2$ has eigenvalue $4$). Thus $N_{\rm zero} = 6$ (not $3$), giving $a_2(S^2, D_{\rm CKV}) = \frac{8}{3}$ and $a_2'(S^2, D_{\rm CKV}) = \frac{8}{3} - 6 = -\frac{10}{3}$ (explicitly rejecting $-1/3$).

### 3.2 Two-Parameter Gauge Invariance & Independent Evaluations of $F_{\rm emb}(t)$ (`extremal_area_schur_and_gauge.py`)

1. **Family 1 — de Donder Weight $\alpha_{\rm gf}$:** Formally on a smooth 4D Ricci-flat manifold (on the complement of zero modes with compatible operator domains, using the Ricci-flat intertwining $H_1 L = L D$), $K_\alpha = K_1 + 2(\alpha^{-1}-1) G^\dagger G$ satisfies $K_\alpha^{-1} = K_1^{-1} + \frac{\alpha-1}{2} L D^{-2} L^\dagger$; the underlying $10\times 10$ algebraic symbol identity is verified polynomially in flat momentum space. With $L^\dagger P_C L = 2 J_T$ ($J_T = -\nabla_{S^2}^2 - \mathrm{Ric}_{S^2}$) and $L^\dagger P^\dagger J^{-1} P L = J_N$ ($J_N = -\Delta_{S^2} + 1/b^2$), both curved-Schwarzschild Duhamel perturbation and the local Ricci-flat coincident ghost kernel yield:
   $$\partial_{\alpha_{\rm gf}} F_{\rm frozen}(t) = \frac{b^2}{t^2} - \frac{1}{t} + O(1), \qquad \partial_{\alpha_{\rm gf}} F_{\rm emb}(t) = \frac{b^2}{t^2} + \frac{1}{t} + O(1), \qquad \partial_{\alpha_{\rm gf}}(\Delta K_4^{\rm frozen} + \Delta K_4^{\rm emb}) = -2 + 2 = 0.$$
2. **Family 2 — Non-Harmonic Functional $G_\beta h = G h - \beta\,d\operatorname{tr}(h)$ ($\lambda = \frac{\beta}{1-2\beta}$):** The longitudinal ghost operator scales by $1 - 2\beta$, and the linear shift $S = I - \lambda L d \Delta_0^{-1} T$ satisfies exact congruence $S^\dagger K_\beta S = K_1$ with $T G_{\rm DW}^{-1} = -T$ and $T G_{\rm DW}^{-1} T^\dagger = -4$. On curved Schwarzschild, the pure-scalar ($D_+$) Duhamel shifts $d_{{\rm sc},m=0}(\tau) = \frac{\tau-2}{6}e^{-\tau}$ and $d_{{\rm sc},m=1}(\tau) = \frac{2\tau-3}{6\tau}e^{-\tau}$ give zero linear-in-$\lambda$ $1/t$ cross term ($\frac{1}{6} + \int_0^\infty \tau d_{{\rm sc},m=1}\,d\tau = 0$) and exact opposite quadratic shifts:
   $$\delta_\beta \Delta K_4^{\rm frozen} = +\frac{16}{3}\lambda^2, \qquad \delta_\beta \Delta K_4^{\rm emb} = -\frac{16}{3}\lambda^2, \qquad \delta_\beta(\Delta K_4^{\rm frozen} + \Delta K_4^{\rm emb}) = 0.$$
   (Note: these propagator-level smooth-background checks establish gauge dependence of the unrestricted frozen insertion prescription and cancellation in the extremal logarithmic coefficient, not a full regulated-replica BRST theorem with boundaries.)
3. **Three Independent Analytic Routes + 3-Grid Numerical Verification of $\Delta K_4^{\rm emb} = +2$:**
   - **Local off-diagonal coincident heat kernel on $S$:** Combining `B-B` ($L[1 + t(4 + tL)/3]$), `B-tr` ($-tL$), and `tr-tr` ($+1$) gives $L + 1 + \frac{1}{3} t L(1 + t L)$, dividing cleanly by $J = L + 1$ to yield $c_1 = \frac{1}{3} + \frac{1}{3}\int_0^\infty (1+x)e^{-x}\,dx = \frac{1}{3} + \frac{2}{3} = 1 \implies \Delta K_4^{\rm emb} = +2$.
   - **Curved $7\times 7$ Schwarzschild Duhamel & independent `(D_gh, Ch.A)` Ward-identity Duhamel:** Exact $D_+$ decoupling leaves $f_1^{\rm 7\times 7}(\tau) = f_0(\tau) + \frac{\tau+1}{6}e^{-\tau}$, matched identically (`ward_minus_7x7 == 0`) by the three Ward pieces (`Piece I G-G`, `Piece II -2 G-divA`, `Piece III divA-divA` using $(\operatorname{div}\hat h_{\rm tf})_0 = (\nabla_\perp^2 + K_{01}) v_0$).
   - **Flat $T^2$ zero-mode caveat:** On $\mathbb{R}^2 \times T^2$ ($\chi(T^2) = 0$), $\ker J \neq \{0\}$ and $\frac{1}{t}\operatorname{Tr}' e^{t\Delta_{T^2}} = \frac{A}{4\pi t^2} - \frac{1}{t} + O(e^{-c/t})$ (up to exponentially small Jacobi-theta winding terms), proving the $\Delta K_4^{\rm emb} = +\chi(S)$ extension requires an invertible normal Jacobi operator ($\ker J = \{0\}$) and totally geodesic / flat-normal-bundle hypotheses.
   - **3-Grid Radial Convergence Table (`t*(F_emb(t) - 1/t^2)`, vectorized block-Schur Talbot contour verified against dense `eigh` to $< 3\times 10^{-9}$ across BLAS backends — $2.78 \times 10^{-10}$ Apple Accelerate, $2.98 \times 10^{-9}$ Linux OpenBLAS):**

| Grid $N$ | $t = 0.016$ | $t = 0.008$ | $t = 0.004$ |
|---|---:|---:|---:|
| $72$ | `0.980842` | `1.049095` | `1.216457` |
| $144$ | `0.960625` | `0.991867` | `1.041423` |
| $216$ | `0.956979` | `0.981529` | `1.009732` |
| **3-grid $1/N^2$ continuum** | **`0.954085`** ($\pm 2.2\times 10^{-5}$) | **`0.973317`** ($\pm 5.8\times 10^{-5}$) | **`0.984542`** ($\pm 1.6\times 10^{-4}$) |

   Extrapolating the 3-grid continuum sequence to $t \to 0$ yields **$c_1 = 0.998985$** (`1 + a*t + b*t*log(t)` fit) and **$c_1 = 0.995767$** (linear fit on `t = 0.008, 0.004`, spread `0.003218`), confirming $c_1 = +1$ ($\Delta K_4^{\rm emb} = +2$) to $0.1\%$ while decisively ruling out $0$ and $+2$.

4. **Bare Quadratic Contraction, Blind-Identity Theorem & Counterterms:**
   - $F_{\rm ext}(t) = \frac{2 b^2}{t^2} - \frac{1}{t} + O(\log t) \implies \Delta s_{\rm quad} = -\int_{\epsilon_{\rm UV}^2}^{b^2} F_{\rm ext}(t)\,dt = -\frac{2 b^2}{\epsilon_{\rm UV}^2} + 2\log\frac{b}{\epsilon_{\rm UV}} + O(1)$.
   - **Structural blind-identity theorem & countertest:** For $m_n = m_1 + (n-1) m_p$, $S_{\rm rep}(s_M + \frac{a\hbar}{2 m_1}) - (\log Z_1 + \frac{s_M}{\hbar}) = \frac{m_p}{2 m_1}$, which vanishes identically when $m_p = 0$ independently of $a$ (blind to ANY brane sector) and is nonzero whenever $m_p \neq 0$.
   - **Counterterm separation:** Bulk $1/G_N$ renormalization (Bastianelli–Bonezzi–Melis `2206.13287` Eq. 35; Solodukhin `1502.03758` Eqs. 5.27–5.28) gives $a_{1,\rm tot} = -\frac{23}{3} R \implies \frac{A}{4}(\frac{1}{G_R\hbar} - \frac{1}{G_B\hbar}) = -\frac{23}{6}\frac{b^2}{\epsilon_{\rm UV}^2} \neq -2\frac{b^2}{\epsilon_{\rm UV}^2}$ (difference $-11/6$, and $|\Delta s_{\rm quad,power}|/s_{\rm cl} = 2/\pi$ at $\epsilon_{\rm UV} = \ell_P$). Curvature-squared counterterms $c_1 R^2 + c_2 R_{\mu\nu}^2 + c_3 E_4$ yield zero ordinary Wald shift from $c_1, c_2$ on Ricci-flat bolts and $\Delta S_{\rm Euler} = -32\pi^2 c_3\chi(S)$.

### 3.3 Corrected Warped Krein Theorem, Sharp-Cone Cusp, BRST $H^1$ Obstruction & Coupled Tube BCs (`warped_krein_brst_and_tube_obstructions.py`)

1. **Warped Ghost FPS & Exact Centrifugal Expansion:** Direct collar computation confirms $360\,b_4^{\rm gh}(K_{\rm exc}, \eta) = 576 K_{\rm exc}^2 - 216 K_{\rm exc}\eta - 176 K_{\rm exc} + 134\eta^2 - \frac{616}{3}\eta - 264$ ($-2 K_4^{\rm gh} = +22/45$). On the warped Schwarzschild sharp cone $f(r) = \alpha r(1 - r^2/(6 b^2) + \dots)$ with $\sigma = k/\alpha - s$ and $\nu = |\sigma|$, exact expansion gives
   $$\frac{(k - s f')^2}{f^2} = \frac{\sigma^2}{r^2} + \frac{s\sigma + \sigma^2/3}{b^2} + O(r^2).$$
2. **Corrected Single-Channel Warped Krein-vs-Friedrichs $a_4$ Theorem & Coupled $3\times 3$ Spectral Verification:** Including the centrifugal potential $-\nu(s\sigma + \sigma^2/3)$ alongside intrinsic $S^2$ curvature $(\frac{1}{3}+E_0)\nu$, Liouville potential $-\frac{2}{3}\nu$, and sphere warping $+\frac{1}{3}\nu(1-\nu^2)$ (using 35-dps verified $M_0 = \nu$, $M_1 = \frac{2}{3}\nu(1-\nu^2)$) yields:
   $$\Delta a_4^{\rm K-F}(\nu, s, \sigma, E_0) = E_0\,\nu - s\sigma\nu - \frac{2}{3}\nu^3 = E_0\,\nu + O(\nu^2).$$
   Because the centrifugal correction is $O(\nu^2)$, the linear cancellation $-\frac{2}{3} + \frac{1}{3} + \frac{1}{3} = 0$ (and general curved-bolt $\frac{R_4}{6} + E_0$) **survives**, establishing linearized ghost decoupling $\Delta K_4^{\rm gh,K-F} = 0$ on Ricci-flat Schwarzschild ($E_0 = 0$). However, the finite-$\nu$ formula differs sharply from the omitted-centrifugal expression $-\nu^3/3$, as confirmed to within $6.4\times 10^{-6}$ ($\sigma = +1/2$) and $2.3\times 10^{-6}$ ($\sigma = -1/2$) by our independent **full coupled $3\times 3$ warped vector ghost** `(v_+, v_-, v_S)` half-integral Bessel spectral solver ($M=80$, 240 Gauss–Legendre points, cancellation-free Schwarzschild geometry agreeing with 70-digit reference geometry to $< 10^{-9}$, max orthonormality error $1.10\times 10^{-14}$):

| Warped Coupled $3\times 3$ Ghost ($\nu = 1/2$, $s = 1$, $E_0 = 0$) | $t = 0.030$ | $t = 0.015$ | $t = 0.0075$ | Linear $t\to 0$ extrap. | **Corrected exact** | Omitted-centrifugal ($-\nu^3/3$) |
|---|---:|---:|---:|---:|---:|---:|
| $\sigma = +1/2$ ($\alpha = 2/3$) | `-0.331580` | `-0.332469` | `-0.332904` | **`-0.333340`** (err $6.4\times 10^{-6}$) | **`-1/3 = -0.333333`** | `-1/24 = -0.041667` (refuted) |
| $\sigma = -1/2$ ($\alpha = 2$) | `+0.165419` | `+0.166038` | `+0.166351` | **`+0.166664`** (err $2.3\times 10^{-6}$) | **`+1/6 = +0.166667`** | `-1/24 = -0.041667` (refuted) |

3. **Absolute Sharp-Cone Friedrichs Cusp Theorem:** Direct Bernoulli-polynomial expansion of the volume-subtracted Bessel generating functions $T_0, T_1, T_2$ ($z = \cosh a - 1$, bulk terms $\alpha/(2z), 0, \alpha/(2z^2)$) proves from first principles that on side $d = +1$ (deficit $\alpha < 1$) and $d = -1$ (excess $\alpha > 1$),
   $$K_{4,F}(s, E_0; d) = \frac{1}{45} - \frac{s^2}{6} + E_0\!\left(\frac{1}{6} - \frac{d s}{2}\right) \implies K_{4,F}^{\rm total}(d) = 2 d - \frac{58}{45} = \begin{cases} +\frac{32}{45} & (\alpha < 1), \\ -\frac{148}{45} & (\alpha > 1). \end{cases}$$
   Excess-side smoothing-selected Krein flips in Ch.A ($+8$) and Ch.B ($-4$) add $+4$, restoring $32/45$ at linear order.
4. **$n > 1$ BRST Domain Obstructions:** On the sharp excess cone $f(r) = n r$ ($n > 1$, $k = s = 1$, $\tilde\nu = 1 - 1/n > 0$):
   - **Friedrichs ghost $H^1$ form-domain obstruction:** $u_F = r^{\tilde\nu}$ satisfies $A_{1,1} u_F = 0$ and $2\operatorname{div}\xi = -B_{1,1} u_F = 2\tilde\nu r^{-1/n} \in L^2(r\,dr)$ (exponent $2 - 2/n > 0$), **yet** fails the ordinary Friedrichs $H^1$ metric form domain because $\int_0^\epsilon r |\partial_r r^{-1/n}|^2 dr \propto \int_0^\epsilon r^{-1 - 2/n} dr = \infty$ (occupying the irregular branch opposite to the $k = 1, s = 0$ Friedrichs metric branch $r^{+1/n}$).
   - **Unconditional Krein ghost $L^2$ obstruction:** $u_K = r^{-\tilde\nu}$ gives $A_{1,1} u_K = -2\tilde\nu r^{-2 + 1/n}$ with $L^2(r\,dr)$ integrand exponent $-3 + 2/n < -1$ for ALL $n > 1$ (non-$L^2$ regardless of boundary conditions).
   - **Finite-$n$ limit-circle threshold:** The $k = s = 2$ irregular exponent $\nu_2 = 2(1 - 1/n)$ leaves $L^2(r\,dr)$ for all $n \ge 2$ (integrand exponent $-3 + 4/n \le -1$), blocking uniform extrapolation of near-$n=1$ limit-circle arguments to integer replicas $n \ge 2$.
5. **Coupled Ch.A Excised-Tube Counterexample & Order-of-Limits Obstruction:**
   - Extending the Ch.A variation on $r \ge \epsilon$ with transverse trace $h_{22} = h_{33} = c(r)\cos(2\tau)$ alongside $h_{rr} = u\cos(2\tau), h_{\tau\tau} = -f^2 u\cos(2\tau), h_{r\tau} = f v\sin(2\tau)$ gives zero $\delta q'$ residuals and exact coupled boundary residuals
     $$\mathcal{B}_u = -\frac{\alpha r}{2} u' - \alpha u - v, \qquad \mathcal{B}_v = -\frac{\alpha r}{2} v' - \alpha v - u - c, \qquad \mathcal{B}_c = -v.$$
     Setting $c = 0$ and pure-helicity $v = -u \neq 0$ leaves $\mathcal{B}_c = +u \neq 0$, refuting the claim that the projected Ch.A Robin equation is a complete 10-component natural BC.
   - The projected Ch.C ($k=0$: $u_C' = 0$ with $-ns$ vs. $u_C' + \frac{2}{r}u_C = 0$ without) and Ch.B ($k=1$: $B_{1,1} u_+ = 0$) BCs hold only in their restricted zero-transverse-momentum sectors; moreover, the opposite-helicity Ch.B condition annihilates $r^{-1 - 1/\alpha}$, highlighting residual-diffeomorphism, ghost-BC, and Avramidi–Esposito (`hep-th/9708163`) strong-ellipticity obligations.
   - **Order-of-limits non-commutativity:** For the 2D logarithmic cutoff $\chi(r) = \log(r/\delta)/\log(R/\delta)$, $\int_\delta^R r|\chi'(r)|^2 dr = 1/\log(R/\delta) \to 0$ as $\delta \to 0$. For positive scalar core potentials this illustrates why taking $\delta \to 0$ first at fixed $n \neq 1$ decouples repulsive point-supported cores (consistent with the sharp-cone Friedrichs deficit coefficient $32/45$, whereas proving the complete coupled spin-2 determinant limit $\delta \to 0$ remains a continuum analytic obligation beyond this scalar capacity estimate); by contrast, differentiating in $n$ at $n = 1$ at finite $\delta$ retains the smooth-background first-order coefficients ($212/45$ bare, $122/45$ bare extremal).

---

## 4. Open Physical & Continuum Obligations (Closure Gates G1–G7)

Because Audit 37 establishes only the smooth-background, linearized-replica shift $\Delta K_4^{\rm emb} = +2$ ($K_4^{\rm ext,bare} = 122/45$), Q04 remains **open** pending seven independent gates:

- **G1 (Physical embedding vs. marginally trapped cut):** Derive whether Chandrasekaran `v5`'s fluctuating marginally trapped cut ($\Theta_{(\ell)} = 0, \Theta_{(n)} < 0$, Eq. `(5.67)`) and reduced gluing variables (Eq. `(5.96)`, App. D.4 Eq. `(D.78)`) reduce to the totally geodesic Euclidean extremal constraint $H_a[g, X_{\rm ext}] = 0$ or to a distinct boundary functional.
- **G2 (Functional measure & regulator):** Establish the reduced path-integral measure, Jacobian, and zero-mode factors of that reduction under a single consistent regulator.
- **G3 (BRST domains on $n > 1$):** Resolve the explicit $r^{-1/n}$ trace-channel $H^1$ form-domain obstruction and prove full operator-domain compatibility $L\,\mathcal{D}(D_{\rm gh}) \subseteq \mathcal{D}(H_2)$ (including nonzero tangential momentum).
- **G4 (Coupled tube regulator & ellipticity):** Derive the full coupled metric + ghost boundary complex on $r \ge \epsilon$, establish spectral well-posedness / address Avramidi–Esposito strong-ellipticity failures, and compare its $\epsilon \to 0$ limit with collar smoothing.
- **G5 (Sharp-cone nonlocal Schur operator):** Define and control $P^\dagger J^{-1} P$ on the limiting singular sharp-cone domain where $P h|_S$ can fail to exist as an ordinary trace on irregular modes.
- **G6 (Composite-operator & charge renormalization):** Match the bare extremal area operator to a renormalized boost charge through an explicit RG calculation incorporating bulk $G_N$ renormalization ($-23/6$ vs. $-2$), Euler counterterms ($-32\pi^2 c_3\chi(S)$), and surface tadpoles (as emphasized in Dong–Marolf `1910.06329`).
- **G7 (Fixed-mass conversion):** Derive the constrained fixed-ADM-mass Hessian, area-distribution reweighting beyond Gaussian mean-vs.-mode assumptions, and collective-coordinate Jacobian against Sen's fixed-mass ensemble (`1205.0971`).
