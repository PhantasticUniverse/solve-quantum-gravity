# Audit 19 · Gravitational focusing at finite resolution

Venkatesa Chandrasekaran gives two UV estimates in the 30 November revision. The fixed-area estimate concerns the difference of two source preparations on the same Gaussian. The second estimate bounds the initial response of a connected area commutator in a specified extension of the incoming state. This audit checks the classical flux identity, the finite Gaussian and Weyl calculations and the fixed-background comparators. Two points matter for interpreting the result: control of a noncompact constant mode in the first argument, and the distinction between a uniform bound and a limit in the second. Audit 03 concerns the earlier chosen-phase dilogarithm. Its series and perturbative sign do not enter these calculations. [Primary paper, v2](https://arxiv.org/abs/2611.34924v2)

## Fixed area

**Transport and coercivity.** At one angle put $w=1-r-l$, $D=(1-\epsilon)/2$, $R=\partial_r Z$, $T=\partial_l Z$ and $g=\mathrm{diag}(1,e^{2Z^1})$. This metric follows by differentiating the unimodular metric (4.15a) inside (4.15b). The two nonzero Christoffel types are $\Gamma^1_{22}=-e^{2Z^1}$ and $\Gamma^2_{12}=\Gamma^2_{21}=1$. Varying $w^2 R^TgT$ gives $w\nabla_l R=w\nabla_r T=R+T$. Pair this equation with $H_r,H_l$. Requiring the two transverse flux derivatives of $w^2\langle R,H_r\rangle$ and $w^2\langle T,H_l\rangle$ to exchange the same current with opposite signs gives $\nabla_l(wH_r)=-H_l$ and $\nabla_r(wH_l)=-H_r$. Equal reflected packet data on $w=\epsilon$ then give (C.24c) by flux balance. The tests check the local identities for independent jets and integrate an exact reflected solution with nonconstant boundary packet on a unit-speed hyperbolic geodesic. [Eqs. (4.14)–(4.17), pp. 31–32](https://arxiv.org/pdf/2611.34924v2#page=31) · [Eqs. (A.43)–(A.46), pp. 68–69](https://arxiv.org/pdf/2611.34924v2#page=68) · [Eq. (C.24), p. 79](https://arxiv.org/pdf/2611.34924v2#page=79)

For identical axis data $z(v)$ take the divergence of the fourth-power flux. It equals $-2w^3|R-T|_g^2$. On the line, $Q'=R-T$ and $c_y P=g(R+T)$ with $c_y=16\pi G_N/(\epsilon^2\varrho_S^2)$. Write $B=(\epsilon^4/8)\int_0^D(|Q'|_g^2+c_y^2|P|_{g^{-1}}^2)dr$. Using $\Xi=\frac14\int_\epsilon^1 v|z'|_g^2dv$ gives the following exact accounting of the two losses.

$$
4(\Xi-B)=\int_\epsilon^1(v-v^4)|z'|_g^2dv+
             \int_{r,l\ge0,\ r+l\le 2D} w^3|R-T|_g^2\,dr\,dl .
$$

Thus (C.25) needs no angular cutoff. The subsequent localization argument also uses a band-limited shear estimate and the fixed affine support of $1-\tau$. Large endpoint $\Xi(1)$ alone does not localize the entire window. For example, in a layer of width $T^{-3}$ next to the endpoint take $e^\Xi=(1+(T-1)t^4)^2$, $0\le t\le1$, with $e^\Xi=1$ elsewhere. The layer has affine length asymptotic to $1/(9T)$ although $\Xi(1)=2\log T$. Below the layer a fixed affine window keeps its limiting coordinate width. This example allows the shear bandwidth to grow. [Eqs. (4.16)–(4.17d), pp. 31–32](https://arxiv.org/pdf/2611.34924v2#page=32) · [Eqs. (C.25)–(C.26), p. 80](https://arxiv.org/pdf/2611.34924v2#page=80)

**Where the factorial comes from.** In (4.16) the sandwich $(\partial z^2)^\dagger e^{2\hat z^1}(\partial z^2)$ defines a nonnegative quadratic form on its common domain. This alone gives neither a continuum domain theorem nor the identity $\mathcal Q(e^{-\Xi})=e^{-\widehat\Xi}$. Weyl ordering applies to the affine support as well as the source. The squared-symbol estimate on p. 80 has the form $C(N+1)(1+e^{2\bar Q^1})e^{-c\Xi}$. At a fixed angle the addition theorem gives $\hbar_{\rm eff}=\hbar(L+1)^2/(4\pi)$ for each projected canonical pair. With $a=c\epsilon^4/8$ a Gaussian squared-symbol envelope $e^{-a(\omega_n^2q^2+c_y^2p^2)}$ contributes $1/(2\hbar_{\rm eff}a\omega_n c_y)$ to the squared Hilbert–Schmidt norm. This follows by Fourier transformation of the midpoint kernel. Both polarizations and $\omega_n=\pi n/D$ give $(N!)^{-2}$. For the second polarization, the log product of the two weighted Gram determinants is bounded below by $2\int Q^1\sum_{n=1}^N(\psi_n^2-\phi_n^2)dr$ by scalar Jensen on each normalized eigenvector. The normalized sine and cosine squares differ by $-(2/D)\cos(2\pi nr/D)$. Integration by parts, orthogonality and $\sum n^{-2}=\pi^2/6$ bound the magnitude by $\sqrt{D/3}\,\|\partial_r Q^1\|_2$ uniformly in $N$. A constant shift cancels between determinants. The paper also uses $\int_{\mathbb R^2}(1+e^{2\bar Q^1}|u|^2)^{-2}du=\pi e^{-2\bar Q^1}$ for the two lowest nonconstant positions. [Eqs. (C.20), (C.25)–(C.26), pp. 79–80](https://arxiv.org/pdf/2611.34924v2#page=80)

An explicit model separates the constants from the cutoff. For a round density set $s=A/(4G_N\hbar)$, $K_0=Ds/(\pi^2 c\epsilon^2)$ and $K_L=K_0/(L+1)^2$. The two-polarization phase volume is $K_L^{2N}/(N!)^2$. Allow an exact fixed-area deformation (A.48a) with $h=t\cos\theta$, $t=\sigma G$ for standard normal $G$. The ratio of peak to round density is $g(t)=2|t|/(1-e^{-2|t|})\le1+2|t|$ with $g(0)=1$. The average phase volume is bounded by $K_L^{2N}\mathbb E[g^{2N}]/(N!)^2$. The Gaussian even moments and $N!\ge(N/e)^N$ give a model bound $(C_1/N)^N$ with $C_1=4(eK_0)^2\max(1,8\sigma^2)$. Concentrating the same total area with $t=4N^2$ instead makes this peak-volume estimate grow. This illustrates the moment hypothesis on the fixed Gaussian density widths ($\mathbb E\|h\|_{H^4}^2<\infty$). It does not give a growing preparation norm. [Eq. (A.48a), p. 69](https://arxiv.org/pdf/2611.34924v2#page=69) · [Eq. (C.26), p. 80](https://arxiv.org/pdf/2611.34924v2#page=80)

The paper claims $C_0,C_1$ uniform in $N,L$ for the same state or any fixed finite translation, with equal radiative widths across angular harmonics at each radial mode. Scaling the packet $b$ by $\lambda$ scales the squared difference by $|\lambda|^2$. The affine window, source norms, finite translation, Gaussian widths, $\epsilon,G_N,\hbar$ can affect the constants. The paper supplies no universal numerical $c$, $C_0$ or $C_1$, no sharp dependence on $\tau$, and no uniform semiclassical limit. Here $b$ in (4.17) is a packet, $s$ is fixed by the area, and $s_b=\langle A\rangle/(4G_N\hbar)$ in (4.35) belongs to the second experiment. The explicit $K_L$ applies to the model volume only. Given (C.26) and separately $\sum_j|b_j|^2(\Delta p_j)^2<\infty$, norm convergence and Cauchy–Schwarz give (4.18). An exact packet pair tests the signed overlap and the sum of absolute values separately. [Eqs. (4.17)–(4.19), p. 32](https://arxiv.org/pdf/2611.34924v2#page=32)

**Constant-mode check.** (C.25) controls $P_0$ and leaves $\bar Q^1$ free. Page 80 invokes the incoming Gaussian position density and a Gaussian bound in momentum for the remaining Weyl pair. These two estimates alone admit the following counterexample. With $\hbar=1$, take the fixed normalized $\chi(y)=\pi^{-1/4}e^{-y^2/2}$ and real Schwartz symbols

$$
 a_R(q,p)=e^{-q^2/(2R^2)} e^{-p^2/2}\cos(2qp).
$$

All obey $|a_R|\le e^{-p^2/2}$. Their Weyl kernels are $e^{-(x+y)^2/(8R^2)}(e^{-2x^2}+e^{-2y^2})/(2\sqrt{2\pi})$. Both summands act positively on this $\chi$. Put $a=1/(8R^2)$ and $d=5/2$. The second summand alone has squared output norm $1/[8\sqrt{2ad(a+d)}]\sim R/10$. Thus replacing the midpoint by an incoming position average loses information about off-diagonal propagation. A sufficient repair for this step would be a uniform Schur bound in the remaining pair after the nonconstant integrations, with the required factorial prefactor. For instance, uniform midpoint bounds on the momentum $L^1$ norms of a reduced symbol and its second momentum derivative give integrable decay in $x-y$. If these norms are $A_0,A_2$, integrating $\min(A_0,A_2\hbar_{\rm eff}^2/(x-y)^2)/(2\pi\hbar_{\rm eff})$ gives the Schur bound $2\sqrt{A_0A_2}/\pi$. The example varies a test symbol outside the specified gravitational source family. Whether the transported packet (4.17d) obeys such a bound, or its symmetries give another direct kernel estimate, remains open in this audit. [Eqs. (C.20), (C.26), pp. 79–80](https://arxiv.org/pdf/2611.34924v2#page=80)

**Two-loop coefficient.** In the shear-free linearization $\partial_r\partial_l(wZ)=0$. A single reflected cosine mode can be written $wZ=f(r)+f(l)$, with $f_q(x)=\epsilon\cos(\omega x)/2-\sin(\omega x)/\omega$ and $f_p(x)=\epsilon c_y\sin(\omega x)/(2\omega)$ before the $\sqrt{2/D}$ normalization. Differentiating the complete axis fields and contracting both polarizations with Gaussian variances $1/(2sn)$ and $\hbar^2sn/2$ recovers the leading term of (C.27),

$$
 \langle d_y^{(2)}(r)\rangle =
 \frac{\epsilon^2 (L+1)^2 [(\pi/D)^2+(c_y\hbar s)^2]}{64\pi D s}
 F_\epsilon(r)\frac{N(N+1)}2+O_L(N/s).
$$

For $0\le r\le1-\epsilon$, splitting the defining integral at $x=r$ gives $F_\epsilon=-r-(1-r)\log(1-r)-r\log\epsilon$, $F_\epsilon'=\log[(1-r)/\epsilon]$ and $F_\epsilon''=-1/(1-r)$. Beyond the far cut the integral stays at $\epsilon-1-\log\epsilon$. One integration by parts against the piecewise smooth kernel gains a power of radial frequency on the oscillating terms. The independent full-shear quadrature checks two parameter sets through $N=96$, at 8 and 12 nodes per subinterval. The perturbative quadratic coefficient grows with angular multiplicity. Equation (C.26) concerns the unexpanded squared norm and gives a bound uniform in both cutoffs. [Eq. (4.19), p. 32](https://arxiv.org/pdf/2611.34924v2#page=32) · [Eq. (C.27) and sign argument, p. 81](https://arxiv.org/pdf/2611.34924v2#page=81)

For the paper's specific packet, the unperturbed linear insertion vanishes. Its construction annihilates the constant and first $b$ modes by integration by parts. The switch $\tau_S=(1-r)^2u'$ removes the constant-position coefficient; the mode-one momentum pairing with nonnegative, nonzero $u$ survives. In the principal $|\partial_r|$ form put $h=\tau_S/(1-r)$. Its variation pairs $h$ with $F_\epsilon h'-F_\epsilon h/(1-r)$. The sign comes from the latter term at large, fixed carrier frequency $\lambda=J\pi/D$, giving $-(\lambda/2)\int F_\epsilon(1-r)\psi^2dr+O(1)$. The periodic model in `twoloop.py` checks both terms by independent Fourier differentiation for one compactly supported bump on the circle. At $J=1024$ the total principal response divided by its leading term is within 0.15% of one. The complete coefficient $-c_{b,\tau,L}N^2+o_L(N^2)$ additionally uses the paper's bounds on all other contractions, including $O_L(N(1+\log N)^2+(1+\log N)^3)$ for the squared cubic term. These vertices have not all been recomputed. In (4.20) the sign persists for sufficiently small fixed $\alpha$ and the denominator requires $\alpha^2\ne1$. A zero is possible at $\alpha^2=c_b/c_{\tilde b}$ when the denominator is nonzero. A negative expansion coefficient at fixed $L$ is compatible with a positive unexpanded squared norm. [Eqs. (4.19)–(4.20), pp. 32–33](https://arxiv.org/pdf/2611.34924v2#page=33) · [Appendix C.4, pp. 80–81](https://arxiv.org/pdf/2611.34924v2#page=81)


## Full Hilbert space

**Initial area response.** With $dA=\varrho_S^2\epsilon_0$, $\int_S\epsilon_0=4\pi$ and $\partial_d\varrho|_0=-e^{-\Xi_y(1)}$, Cauchy–Schwarz gives $0\le-\partial_d A|_0\le4\sqrt{\pi A}$. A round shear-free cut attains equality. For $K=A/(8\pi G_N)$, $J_N=-\partial_d K|_0$, Eq. (4.33) differentiates the incoming characteristic function. Its logarithmic modulus gives $\partial_d\operatorname{Var}K|_0=-2\operatorname{Cov}_{W_\chi}(K,J_N)$. With positive Gaussian phase-space measure, finite area variance and $0\le J_N\le\sqrt{A/(4\pi)}/G_N$, the magnitude is at most $2\sqrt{\operatorname{Var}(K)\langle A\rangle/(4\pi G_N^2)}$. The tests independently differentiate translated areas and characteristics. The paper's unitary implementation for the cut and the correspondence (4.37) enter as physical inputs. [Eqs. (4.31)–(4.35), p. 37](https://arxiv.org/pdf/2611.34924v2#page=37) · [Eqs. (4.36)–(4.38), p. 38](https://arxiv.org/pdf/2611.34924v2#page=38)

For one real angular harmonic and polarization use $v_k=(\Delta q_k)^2=1/(2s_bk)$. Two applications of the oscillator position operator and subtraction of the vacuum give $c_k=\sqrt2\,v_k$ and $\|\psi_{2,N}\|^2=H_N^{(2)}/(2s_b^2)\uparrow\pi^2/(12s_b^2)$. In (4.38) the Wigner difference is $8W_\chi(U-V)$ with $U=|\sum c_k\alpha_k^2|^2$, $V=\sum c_k^2|\alpha_k|^2$. The real and imaginary parts of each $\alpha$ have variance $1/4$, so both nonnegative terms have conditional mean $\|\psi\|^2/2$. At fixed positive area each integral against $J_N$ lies between zero and the *same* upper bound. Taking their difference and averaging with $\langle A\rangle=4\pi b^2$ gives

$$
 \frac{|\langle[\widehat A,\mathcal Q(H_c)]\rangle_c|}{8\pi b\hbar}
 \le 4\|\psi_{2,N}\|^2
 = \frac{2H_N^{(2)}}{s_b^2}\le\frac{\pi^2}{3s_b^2}.
$$

The Wigner polynomial is signed. The estimate uses the bounds on the classical symbol and avoids assigning spectral positivity to its Weyl quantization. For one oscillator the largest positive signed response to a multiplier in $[0,1]$ is $8e^{-2}\|\psi\|^2$, attained by the indicator $|\alpha|^2>1$. In the expanded shear comparator, the connected subtraction removes the constant and the occupation-number calculation gives $4i\sum c_k^2k^2v_k=iH_N/s_b^3$. The paper describes the gravitational leading UV contribution as *proportional* to this comparator. Neither the logarithm nor its sign is imported from Audit 03. [Eqs. (4.35)–(4.40), pp. 37–39](https://arxiv.org/pdf/2611.34924v2#page=39)

There is a distinct corner-state qualification. In (F.2b)–(F.3), treating the Gaussian boost characteristic as exact for every $\eta$ yields a normal law for $s$ on the real line with mean $s_b$ and standard deviation $\pi/\Delta\gamma$. Its negative tail is $\frac12\operatorname{erfc}(s_b\Delta\gamma/(\sqrt2\pi))$. Restricting and renormalizing to $s\ge0$ changes even the first moment. Appendix F.1 freezes the mode normalization for changes in area small relative to $s_b$ and gives the resolution of this approximation. An exact use of the positive-area estimate must specify a compatible corner law and conditional oscillator moments. This observation leaves the positive-area conditional inequality intact. [Appendix F.1, p. 93](https://arxiv.org/pdf/2611.34924v2#page=93)

**What disappears as resolution increases?** No physical clock projection occurs in (4.35)–(4.39). Even after division by the pair norm squared the bound is at most 4. Truncating **emission** at $M$ while keeping **all** $N$ modes in focusing leaves an omitted squared norm of at most $1/(2s_b^2 M)$. In (4.38), splitting $U$ into head, tail and interference bounds the change for the same symbol in $[0,1]$ by $8(\sqrt{HT}+T)$, where $H,T$ are head and tail squared norms. The bound also sharpens to $8\sqrt{HT}+4T$. Before the factor of 8, the two tail-only integrals each lie in $[0,T/2]$, so their difference has magnitude at most $T/2$. The interference costs at most $\sqrt{HT}$ by Cauchy–Schwarz. Either estimate recovers footnote 19's $O(M^{-1/2})$ reduction. For a sharp example, alternate the first-mode indicator $|\alpha_1|^2>1$ and its complement as $N$ increases. Integrating out all spectators gives connected responses $\pm8e^{-2}c_1^2$, bounded and oscillating on a pair vector with a norm limit. Convergence for each fixed emission still requires control of the sequence of observables. Footnote 18 proposes evacuation of the low-focusing set at fixed threshold and increasing $N$. Section 5.2 instead takes a clock scale $L_{\rm clock}\to\infty$ at fixed mode resolution, estimating the upper tail of $\max_y\Xi_y(1)$ above $\frac12\log(L_{\rm clock}/b)$. This $L_{\rm clock}$ differs from the angular cutoff in (C.26). Footnote 23 qualifies transfer of the classical probability estimate to the noncommuting clock. [Footnotes 18–19, pp. 37, 39](https://arxiv.org/pdf/2611.34924v2#page=37) · [Eq. (5.21) and fn. 23, p. 44](https://arxiv.org/pdf/2611.34924v2#page=44) · [Eq. (C.17d), p. 78](https://arxiv.org/pdf/2611.34924v2#page=78)

A separable example realizes both orders of limits. Set $X_N=\sum k^2q_k^2$ with independent $q_k\sim\mathcal N(0,v_k)$ and pair multiplier $S=\sum(q_k^2-v_k)$. For $t>0$, let $Z=\mathbb E e^{-tX_N}=\prod_k(1+2tk^2v_k)^{-1/2}$, $d_k=v_k/(1+2tk^2v_k)$. Direct Gaussian integration yields

$$
 D_N(t)=\mathbb E[(S^2-\|\psi\|^2)e^{-tX_N}]
   =Z\big[(\sum(d_k-v_k))^2+2\sum(d_k^2-v_k^2)\big].
$$

$D_N'(0)=-H_N/s_b^3$ while $D_N(t)\to0$ for each fixed $t>0$ because $Z$ decreases at least geometrically and the bracket grows at most as $(1+\log N)^2$. At $t=s_b=1$, $Z=1/\sqrt{(N+1)!}$ and $\mathbb E X_N=N(N+1)/4$. At fixed $X$, $\mathbb P(X_N\le X)\le e^X Z\to0$; at fixed $N$ the upper tail vanishes as the threshold grows. Taking $X_N$ identical at all angles also gives this example for the angular maximum. The low-focusing mass in the pair vector tends to zero as well, by the same exponential majorant applied to $S^2$. Its **unfiltered** norm stays bounded away from zero. Thus bounded matrix elements permit both a damping factor and loss of weight in a selected sector. The example does not identify gravitational dynamics, or prove a probability law for the full nonlinear $\Xi$. Section 7.1 also calls for strong Cauchy control on the finite displacement and its adjoint. [Footnotes 18–19 and (4.39), pp. 37–39](https://arxiv.org/pdf/2611.34924v2#page=39) · [Section 7.1, p. 61](https://arxiv.org/pdf/2611.34924v2#page=61)

**Fixed-background comparison.** Time reversal at the unshifted cut makes $\partial_d=-\partial_b$ on the variance. At fixed total spatial momentum $P$ in (F.21a) eliminate the sixth momentum. Five three-dimensional measures and six inverse energies give $\Lambda^{15-6}=\Lambda^9$. In transverse QED two measures give $\Lambda^6$, the photon costs $\Lambda^{-1}$, and the spin sum divided by $4E_p E_{p'}$ tends to $2[1-(\hat k\cdot\hat p)(\hat k\cdot\hat p')]\le4$. A direct Dirac trace gives $8/5$ on an interior triangle with $P=0$; an open neighborhood therefore contributes. For massless hard cutoffs the scalar scaling density is a convolution of six copies of $\mathbf1_{|p|\le1}/(2|p|)$, which belongs to both $L^1$ and $L^2$. Cauchy–Schwarz on two factors and translation continuity give a bounded continuous density at $P/\Lambda=0$. The transverse density has an integrable majorant proportional to $1/|k|$ on the compact integration domain. The numerical tests use massless interior configurations and independently vary $P/\Lambda$. For the ball weight, with $z=b|P|/\hbar$,

$$
 \widetilde w_b=4\pi b^4[(3-z^2)\sin z-3z\cos z]/z^5,\qquad
 \int w_b^2\,d^3x=8\pi b^5/105.
$$

The product $\widetilde w_b\,\partial_b\widetilde w_b$ is integrable in three momentum dimensions, permitting the radius derivative of the leading term in this model. The resulting inward derivatives are negative with magnitudes proportional to $g^2b^4\Lambda^9$ and $e^2b^4\Lambda^5$. The paper leaves the positive proportionality constants unspecified. These are selected free-vacuum occupation sectors at fixed bare couplings and spatial cutoff. [Eqs. (F.18)–(F.21), p. 98](https://arxiv.org/pdf/2611.34924v2#page=98) · [Eqs. (F.22)–(F.24), p. 99](https://arxiv.org/pdf/2611.34924v2#page=99)

## Verification and scope

The manifest gives the scope of each deterministic test. Symbolic identities and exact Gaussian models are supplemented by finite quadrature and Fourier refinement, with tolerances stated at the assertions. For local replay use the project's pinned environment.

~~~sh
PYTHONDONTWRITEBYTECODE=1 python -m pytest -q --noconftest -p no:cacheprovider -W error audits/19-v2-c05-focusing-uv-finiteness/
~~~

Layer 2 review still covers the noncompact Weyl pair for the actual source, the remaining nonlinear contractions and their estimates, the positive-area state extension, and the continuum limit of the interacting null-translation operator. The fixed-area argument selects a particular Gaussian preparation and controls the difference from its uncut source. Responses of arbitrary non-Gaussian states and regulator-independent, finite-displacement dynamics require additional estimates. Team Astra (GPT-6.2 Astra) prepared the computations independently of the paper's author. Specialist review is pending.

## Single-edit mutation catalogue

In disposable copies we froze individual source substitutions before observing their pytest results. Each trial started from the baseline and required a mathematical assertion failure. The original suite detected 108 implementation substitutions. Team Opus found two further changes that survived the original Gram test. Reversing the profile and checking unit Gram determinants at zero profile now detect both, bringing the catalogue to 110. The six endpoint-specific substitutions followed numerical stabilization of the same integral; the other 21 two-loop mutations were replayed against its final implementation. Separately, 14 perturbations of independent derivation inputs in the test files also failed assertions. These counts describe the listed edits. They provide no claim about equivalent mutations or arbitrary changes to untested physics.

| Module | Implementation substitutions detected |
|---|---:|
| `transport.py` | 23 |
| `fock_bound.py` | 22 |
| `twoloop.py` | 27 |
| `fullspace.py` | 28 |
| `matter_comparison.py` | 10 |

<details>
<summary>Implementation substitutions and first failing witness</summary>


**fock_bound.py**

- `test_weyl_plancherel_volume_and_angular_commutator`

  - `d * s /` → `d / s /`
  - `math.pi**2 * decay` → `math.pi * decay`
  - `decay * epsilon**2` → `decay * epsilon**3`
  - `(angular_cutoff + 1)**2` → `(angular_cutoff + 1)`
  - `math.factorial(n))**2` → `math.factorial(n))`
  - `factor**n / math.factorial(n)` → `factor**n / math.factorial(n + 1)`

- `test_fixed_area_density_and_gaussian_moment_envelope`

  - `x = abs(amplitude)` → `x = amplitude`
  - `math.expm1(-2 * x)` → `math.expm1(-x)`
  - `4 * max(1, 8 * sigma**2)` → `4 * max(1, 4 * sigma**2)`
  - `(c1 / n)**n` → `(c1 / n**2)**n`
  - `(math.e * k)**2` → `(math.e * k)**3`

- `test_opposite_gram_weights_and_uniform_fourier_lower_bound`

  - `log_gram(cosines, -2 * q)` → `log_gram(cosines, 2 * q)`
  - `sines**2 - cosines**2` → `cosines**2 - sines**2`
  - `np.sqrt(2) * np.sin` → `np.sin`
  - M1 (Opus): `log_gram(sines, 2 * q), log_gram(cosines, -2 * q)` → `log_gram(cosines, 2 * q), log_gram(sines, -2 * q)`. The negative profile gives a positive Jensen lower bound.
  - M13 (Opus): `weights * np.exp(exponent)` → `2 * weights * np.exp(exponent)`. At zero profile both bases are orthonormal and both log determinants vanish.

- `test_constant_pair_weyl_envelope_needs_midpoint_control`

  - `1 / (8 * radius**2)` → `1 / (4 * radius**2)`
  - `sp.S.Half + 2 * (momentum_width / hbar)**2` → `sp.S.One + 2 * (momentum_width / hbar)**2`
  - `(momentum_width / hbar)**2` → `(momentum_width / hbar)`
  - `return momentum_width**2 /` → `return momentum_width /`
  - `8 * hbar**2 * sp.sqrt` → `4 * hbar**2 * sp.sqrt`
  - `2*a*d*(a+d)` → `2*a*d*d`


**matter_comparison.py**

- `test_fixed_total_momentum_shells_and_spin_trace`

  - `np.asarray(total) - free.sum` → `np.asarray(total) + free.sum`
  - `np.any(energies > cutoff)` → `np.all(energies > cutoff)`
  - `cutoff**free.size` → `cutoff**(free.size-1)`
  - `np.prod(2 * energies)` → `np.prod(energies)`
  - `1 - (k @ p) * (k @ partner)` → `1 + (k @ p) * (k @ partner)`
  - `(2 * energies[0])` → `(2 * energies[1])`

- `test_ball_parseval_weight_and_signed_null_variation`

  - `(3 - z**2)` → `(3 + z**2)`
  - `- 3 * z * sp.cos(z)` → `+ 3 * z * sp.cos(z)`
  - `/ z**5` → `/ z**4`
  - `b**4` → `b**3`


**fullspace.py**

- `test_null_translation_area_and_covariance`

  - `radius_squared / (2 * newton)` → `radius_squared / newton`
  - `w * r * f` → `w * r**2 * f`
  - `w * (k - mean_k) * j` → `w * k * j`
  - `return -2 * sum(` → `return 2 * sum(`

- `test_pair_preparation_and_signed_harmonic_comparator`

  - `2 * s_b * k` → `2 * s_b * k**2`
  - `sp.sqrt(2) * v` → `v / sp.sqrt(2)`
  - `4 * sp.I * sum(` → `-4 * sp.I * sum(`
  - `k**2 * c**2 * v` → `k * c**2 * v`

- `test_wigner_pair_interference_and_positive_parts`

  - `c * a**2` → `c * a`
  - `sum(c * b**2` → `sum(c * b`
  - `c**2 * a * b` → `c**2 * a**2`
  - `8 * incoherent` → `4 * incoherent`

- `test_cutoff_envelope_and_fixed_emission_tail`

  - `return 4 * sum(c**2` → `return 2 * sum(c**2`
  - `sp.sqrt(head * tail) + tail` → `sp.sqrt(head * tail) - tail`
  - `coeffs[max_emission:]` → `coeffs[max_emission+1:]`

- `test_bounded_gaussian_damping_and_nonuniform_linearization`

  - `1 + 2 * coupling * k**2 * v` → `1 + coupling * k**2 * v`
  - `vacuum /= sp.sqrt(scale)` → `vacuum /= scale`
  - `tilted.append(v / scale)` → `tilted.append(v / sp.sqrt(scale))`
  - `bias**2 + centered` → `bias**2 - centered`
  - `2 * sum(d**2 - v**2` → `2 * sum(d**2 + v**2`

- `test_boost_return_and_characteristic_response`

  - `sp.exp(sp.I * eta * k / hbar)` → `sp.exp(-sp.I * eta * k / hbar)`
  - `-sp.I * eta * response / hbar` → `sp.I * eta * response / hbar`

- `test_gaussian_boost_area_law_and_positive_projection`

  - `sp.pi / boost_width` → `2 * sp.pi / boost_width`
  - `distance = s_b / spread` → `distance = s_b * spread`
  - `sp.erfc(distance / sp.sqrt(2)) / 2` → `sp.erfc(-distance / sp.sqrt(2)) / 2`
  - `sp.exp(-distance**2 / 2)` → `sp.exp(-distance**2)`
  - `/ (1 - negative)` → `/ (1 + negative)`
  - `s_b + spread * boundary_density` → `s_b - spread * boundary_density`


**twoloop.py**

- `test_affine_kernel_integral_endpoints_and_finite_cut_shape`

  - `np.minimum(r, 1 - epsilon)` → `np.maximum(r, 1 - epsilon)`
  - `- t * math.log(epsilon)` → `+ t * math.log(epsilon)`
  - `primitive = -t - (1 - t)` → `primitive = -interior - (1 - t)`
  - `t < 1e-4, short, primitive` → `t < 1e-4, primitive, primitive`
  - `-t**2 * (0.5 + t` → `-t**2 * (1.0 + t`
  - `(1 / 6 + t * (1 / 12` → `(1 / 3 + t * (1 / 12`
  - `(1 / 12 + t / 20)` → `(1 / 6 + t / 20)`
  - `(1 / 12 + t / 20)` → `(1 / 12 + t / 10)`

- `test_wick_quadratic_asymptote_and_angular_multiplicity`

  - `(angular_cutoff + 1) ** 2 / (4 * math.pi)` → `(angular_cutoff + 1) / (4 * math.pi)`
  - `epsilon**2 * angular_density / (16 * half)` → `epsilon**2 * angular_density / (8 * half)`
  - `(math.pi / half) ** 2 +` → `(math.pi / half) ** 2 -`
  - `(cy * hbar * s) ** 2` → `(cy * hbar) ** 2`
  - `nmax * (nmax + 1) / 2` → `nmax * nmax / 2`

- `test_linear_axis_solution_and_wick_against_independent_gaussian_quadrature`

  - `(-epsilon * omega * sine / 2 - cosine)` → `(-epsilon * omega * sine / 2 + cosine)`
  - `/ 2 - sine / omega` → `/ 2 + sine / omega`
  - `(cosine / v + sine / (omega * v**2))` → `(cosine / v - sine / (omega * v**2))`
  - `np.minimum(x, r) * (1 - x) / 4` → `np.minimum(x, r) * (1 - x) / 8`
  - `pos**2 / (2 * s * n)` → `pos**2 / (2 * s * n**2)`
  - `mom**2 * (hbar**2 * s * n / 2)` → `mom**2 * (hbar * s * n / 2)`
  - `return 2 * angular_density * (2 / half)` → `return angular_density * (2 / half)`

- `test_packet_response_independent_spectral_variation_and_high_frequency_sign`

  - `-2 * y / (radius * denominator**2)` → `2 * y / (radius * denominator**2)`
  - `log_first**2 + log_second` → `log_first**2 - log_second`
  - `v * u_second - u_prime` → `v * u_second + u_prime`
  - `attenuation = -spacing` → `attenuation = spacing`
  - `np.sum(f * v * psi**2) / 2` → `np.sum(f * v * psi**2)`

- `test_real_mixed_overlap_equal_norm_packets_and_possible_cancellation`

  - `-(c_b - alpha**2 * c_other)` → `-(c_b + alpha**2 * c_other)`
  - `(1 - alpha**2)` → `(1 + alpha**2)`


**transport.py**

- `test_characteristic_field_and_adjoint_currents_from_metric_variation`

  - `sp.diag(1, sp.exp(2 * z1))` → `sp.diag(1, sp.exp(z1))`
  - `-sp.exp(2 * z1)` → `sp.exp(2 * z1)`
  - `x[0] * y[1] + x[1] * y[0]` → `x[0] * y[1] - x[1] * y[0]`
  - `(right + left) / w` → `(right - left) / w`
  - `(h_right - h_left) / w` → `(h_right + h_left) / w`
  - `(h_left - h_right) / w` → `(h_left - h_right) / w**2`
  - `connection(z1, left, h_right)` → `connection(z1, right, h_right)`
  - `- connection(z1, right, h_left)` → `+ connection(z1, right, h_left)`

- `test_reflected_packet_flux_matches_half_line_canonical_momentum`

  - `return right - left` → `return left - right`
  - `metric * (right + left)` → `metric * (right - left)`
  - `eps**2 * radius**2` → `eps * radius**2`
  - `16 * sp.pi * newton` → `8 * sp.pi * newton`
  - `midpoint = (1 - eps) / 2` → `midpoint = (1 + eps) / 2`
  - `t**4/2 - eps*t**3` → `t**4/2 + eps*t**3`
  - `(r**2 + ell**2) / w` → `(r**2 - ell**2) / w`
  - `(k(r) - k(ell)) / w` → `(k(r) + k(ell)) / w`
  - `-sp.diff(potential, ell)` → `sp.diff(potential, ell)`
  - `eps**2 * radius**2` → `eps**2 * radius`
  - `3*eps**2*t**2/2` → `3*eps**2*t**2/4`
  - `3*eps**3*t/2` → `3*eps**3*t/4`

- `test_endpoint_focusing_without_a_uniform_shear_bound`

  - `2 * increment / 5` → `2 * increment / 3`
  - `increment**2 / 9` → `increment**2 / 8`
  - `height_factor**3` → `height_factor**2`

</details>


<details>
<summary>Independent derivation perturbations and first failing witness</summary>


**test_transport.py**

- `test_coercivity_constant_and_two_separate_losses`

  - `bound = eps**4/8` → `bound = eps**4/4`
  - `v-v**4` → `v-v**3`
  - `w**3*(right-left)**2` → `w**2*(right-left)**2`

- `test_reflected_packet_flux_matches_half_line_canonical_momentum`

  - `axis = -radius**2` → `axis = radius**2`


**test_fock_bound.py**

- `test_opposite_gram_weights_and_uniform_fourier_lower_bound`

  - `(1+mp.exp(2*qbar)*u**2)**2` → `(1+mp.exp(qbar)*u**2)**2`

- `test_weyl_phase_metric_pullback_and_finite_packet_overlap`

  - `c*(x+hbar*b+hbar*d/2)` → `c*(x-hbar*b+hbar*d/2)`
  - `sp.trace(diff[i]*diff[j])/2` → `sp.trace(diff[i]*diff[j])/4`
  - `sp.Rational(-1, 6)**k` → `sp.Rational(1, 6)**k`

- `test_constant_pair_weyl_envelope_needs_midpoint_control`

  - `kernel = mp.quad(lambda p: symbol(p)*mp.cos(p*(x-y)/hbar)` → `kernel = mp.quad(lambda p: symbol(p)*mp.cos(p*(x+y)/hbar)`


**test_fullspace.py**

- `test_null_translation_area_and_covariance`

  - `4 * sp.pi * sum(w * (a - d * h)**2` → `4 * sp.pi * sum(w * (a + d * h)**2`

- `test_wigner_pair_interference_and_positive_parts`

  - `(2 * z[i])**2 * (2 * zb[j])**2 / 2` → `(2 * z[i])**2 * (2 * zb[j])**2 / 4`


**test_matter_comparison.py**

- `test_ball_parseval_weight_and_signed_null_variation`

  - `bell = b * (1 - u**2) / 2` → `bell = b * (1 - u**2) / 4`
  - `parseval.subs(b, b-delta)` → `parseval.subs(b, b+delta)`


**test_twoloop.py**

- `test_linear_axis_solution_and_wick_against_independent_gaussian_quadrature`

  - `mp.sin(omega * t) / omega` → `mp.sin(omega * t) / (2 * omega)`

</details>
