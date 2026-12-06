# Audit 23 · Quantum radial tests with fluctuating corner area

**J03, Phase 2 · C06 / T01 / A05.** At a resolved angular patch, coupling every radiative pair to the same positive area operator gives an exactly solvable test of spectral escape. A cap on patch area leaves a commutator floor of order $\hbar N^2$. A cap on integrated area alone gives no ceiling for an unsmeared continuum density. Two other calculations locate the limits of this result. Independent Weyl reordering can cancel the entire bracket if its coefficients grow with resolution. At zero vacuum adjustment a normally ordered quadratic clock with a nonzero pair block has a squeezed ground state below the geometric floor even with the filter switched off. Local filtering changes the size of the gap. The coherent readings still concentrate in the stated classical limit.

### Source and normalization

For $N/2$ oriented radial pairs, write $C_k=[X_k,Y_k]/i$ as a form on a common domain. Mogni's Eq. (10) gives a lower bound of order $N^2$ for $\Lambda_N=\sum_k\lambda_k$ at fixed positive reference coefficient. Prop. A.1 gives $\sum_k|\lambda_k+r_k(\psi)|\le4q_\psi$ on every normalized finite-focusing candidate. Assumption 1, Eq. (15), bounds $\sum_k|r_k(\psi)|$ by $\gamma_y(c_2\sqrt N+c_3)q_\psi+B_\psi$. The weaker $o(\Lambda_N)$ condition also suffices for Thm. 4.2. Neither the vector-dependent constants nor a finite-resolution symbol estimate gives a uniform bound on a moving spectral window. Eq. (14) separately bounds the angular integral of the absolute pair contributions on the corner-weighted state. [arXiv:2611.40520v1, §§3–4, Apps. A.1–A.3, pp. 4–9, 14–17](https://arxiv.org/pdf/2611.40520v1#page=9)

The source clock is the ordered positive form in Eqs. (5.4)–(5.5). Its geometric floor is $(1-\epsilon)\sqrt{A/(4\pi)}$ on a sector of total area $A$. Section 4.4 studies fixed-area Fock preparations, §4.5 prescribes a pure extension $\omega$ of the incoming Gaussian state using reflected overlaps and §4.6 studies a connected boost response. Audit 19 distinguishes the UV limit of those estimates from Eq. (5.21), where the clock scale grows at fixed resolution. Appendix C.2, Eqs. (C.12)–(C.15) and (C.17)–(C.18), discusses increasing capped forms, their domain closure and coherent probes. Section 7.3 leaves density with all canonical modes open. Parts I–III concern the focusing and bracket inputs to that construction. Part IV tests a possible inference about a modified clock at fixed area. [arXiv:2611.34924v2, §§4.4–4.6, 5.1–5.3, 7.3, pp. 31–39, 41–46, 62 and App. C.2, pp. 76–78](https://arxiv.org/pdf/2611.34924v2#page=41)

Mogni’s reference [1] gives arXiv:2611.34924 without a version. His equation numbers are those of v1. Its metric (4.21c) and clock (4.26)–(4.27) become v2 (4.15c) and (5.4)–(5.5). The radiative transport inverse retains the number (A.36). Audit 16 gives its explicit hyperbolic specialization on admissible smearings. Audit 20 computes the two-branch corner shift and a cross-chart Weyl difference. Audit 22, Prop. II.1b and Thm. II.3, supplies the disjoint-cell transport bound and the implication from a commutator floor to a spectral-window estimate. Proposition II.1 restores $\hbar$ to Audit 16’s Laplace–Beltrami identity (Part I.3, row 6). We use it to compute the weighted focusing shift. [arXiv:2611.34924v1, §§4.3, App. A, Eqs. (4.21c), (4.26)–(4.27), (A.36)](https://arxiv.org/pdf/2611.34924v1#page=58) · [arXiv:2611.34924v2, Eq. (A.36), p. 67, App. A.4, pp. 68–70](https://arxiv.org/pdf/2611.34924v2#page=67)

## I. Fluctuating area on one resolved angular patch

At fixed angular identification set $16\pi G_N=1$. Write $\rho=\varrho_S^2$ and $K=2\rho$ for the **local** boost-charge density, as in Audit 20. Keep the patch solid angle $\Delta\Omega>0$ fixed in the radial limit. Mogni's coefficient is $\gamma_y^{\rm lat}=\hbar/(2K\Delta\Omega)$. His normalized packet profiles supply additional, cell-dependent strengths growing linearly in $N$. We use equal strengths of exactly $N$ as a solvable realization of that growth. [arXiv:2611.40520v1, Eqs. (8)–(10), (19)–(20)](https://arxiv.org/pdf/2611.40520v1)

**Corner and radiation.** Let $m=N/2$, $N$ even. Use the direct integral $L^2(J,dk;L^2(\mathbb R^m))$, where $J=(0,K_{\max})$ or $J=(0,\infty)$. Here $K$ multiplies by $k$, $\lambda=i\hbar\partial_k$, and $p_j=-i\hbar\partial_{q_j}$. On compactly supported smooth functions $[\lambda,K]=i\hbar I$. This is a symmetric interior derivative. A self-adjoint angle implementing all Weyl translations would give $K\sim K+tI$ for all real $t$, incompatible with positive spectrum. A finite matrix commutator also has trace zero. The numerical area fibres below discretize a multiplication operator only.

In Audit 20's fixed-$v$ rim convention the two-branch identity is $d\lambda\wedge dK+dF\wedge d\rho=d(\lambda+F/2)\wedge dK$, with the relative boost offset absorbed. There is a sign convention in using this formula. In the orientation of (A.14), opposite to that of (A.36) as explained in Audit 20, $\Pi=+\Omega^{-1}$ and $\Omega_{\rm corner}=d\lambda_{\rm src}\wedge dK$ give $\{\lambda_{\rm src},K\}=-1$. To implement the specified $+i\hbar$ commutator we orient the model angle as $\lambda=-(\lambda_{\rm src}-\gamma)$ and write $F=-F_{\rm src}$ for the corresponding orientation of the shift. The shifted angle is then $\lambda+F/2$. Model its normalization by any smooth real $F(q)$, for instance $F=c\sum_j q_j^2$. For $U=\exp(i K F/(2\hbar))$, direct differentiation gives
$$
 U\lambda U^*=\lambda+F/2,\qquad U p_j U^*=p_j-K\partial_jF/2,\qquad UKU^*=K .
$$
Thus the shifted corner variable commutes with the transformed Darboux $q_j,Up_jU^*$. The inverse-density factors in physical shear observables still depend on the corner. This realizes the half shift and its accompanying momentum change exactly for a model $F$. Chandrasekaran shifts the corner momentum $\pi\mapsto\pi+A(x,z)$ by the coefficient of the corner one-form. The inverse subtracts $A$ after reconstructing the profiles (p. 70). Audit 20 identifies the $K$-conjugate shift $F_{\rm src}/2$ in its two-branch sector. [arXiv:2611.34924v2, App. A.4, Eqs. (A.43)–(A.48) and p. 70](https://arxiv.org/pdf/2611.34924v2#page=70)

Put $s_j>0$, $X_j=\sqrt{s_j/K}\,q_j$, $Y_j=\sqrt{s_j/K}\,Up_jU^*$. The coordinate commutator on the interior domain and the oscillator form yield
$$
 C_N=\sum_j[X_j,Y_j]/i=\Lambda_N^{(0)}K^{-1},\qquad
 T_N=\tfrac14\sum_j (X_j^2+Y_j^2)\ \ge\ \tfrac14 C_N,
 \qquad \Lambda_N^{(0)}=\hbar\sum_j s_j .
$$
The form inequality extends by closure. Indeed $T_N$ is the unitary conjugate of the positive direct integral of scaled harmonic oscillators. Its fibre ground energy is exactly $E_0(k)=\Lambda_N^{(0)}/(4k)$. The equal-strength choice $s_j=N/(2\Delta\Omega)$ gives $\Lambda_N^{(0)}=\hbar N^2/(4\Delta\Omega)$. This oscillator measures unsubtracted focusing in the normalization of Mogni's Eq. (7).

Area fluctuations can also evolve. On the interior core let $D_v=\{v(K),\lambda+F/2\}_+/2$, with the braces denoting an anticommutator. Then $[D_v,K]/(i\hbar)=v(K)$. With $v(k)=k$ on the half-line, the flow is $\phi_t(k)=e^tk$. With $v(k)=k(1-k/K_{\max})$ on the capped interval it is the logistic flow, with
$$
 1/\phi_t(k)-1/K_{\max}=e^{-t}(1/k-1/K_{\max}).
$$
Both flows are complete. Before conjugation by $U$, the unitary pullback of half-densities is $f(k)\mapsto\sqrt{\phi_t'(k)}\, f(\phi_t(k))$. Conjugation by $U$ adds the corner shift to its generator (the group convention is $\exp[-it D_v/\hbar]$). This evolution sends the area observable to $\phi_t(K)$ and the commutator to $\Lambda_N^{(0)}\phi_t(K)^{-1}$. In the uncapped model its adjoint sends a ground packet on $[1,2]$ to one on $[N^3,2N^3]$ at $t=3\log N$. The capped flow preserves the floor for every time. These are choices of area dynamics within the comparator.

**Area-ceiling dichotomy.**

1. With $K\le K_{\max}I$, $C_N\ge(\Lambda_N^{(0)}/K_{\max})I$. Spectral integration gives $\langle C_N\rangle=\Lambda_N^{(0)}\int k^{-1}\|\psi(k)\|^2 dk$ even for coherent, entangled states. The constant is sharp by concentrating fibre ground states just below the ceiling. A fixed reading window of $T_N$ is empty when $\Lambda_N^{(0)}>4\ell K_{\max}$. For the positive-rank version, take the oriented signal $\Lambda_N^{(0)} B_N^{1/2}K^{-1}B_N^{1/2}$, $0\le B_N\le I$, on a capped sector where this form is defined. It dominates $(\Lambda_N^{(0)}/K_{\max})B_N$ by congruence. Audit 22 II.3 states (H2) as a two-sided expectation bound. Its proof step (i) needs only $\langle\psi,R_N\psi\rangle\ge-r_N\|\psi\|^2$ on the accepted window. With (H1), Robertson's inequality then gives $P_NB_NP_N\le K_{\max}(\beta\ell+r_N)P_N/\Lambda_N^{(0)}$. If the cap is imposed by restricting the Hilbert space, this congruence uses $B_N^{1/2}$ in that space. This bounds the surviving positive signal. Relative to a scalar reference $K_{\rm ref}=1$, a fibre at $k=2$ already gives a signed correction $-\Lambda_N^{(0)}/2$. Hence bounded area can supply an order-$\Lambda_N^{(0)}$ *partial* cancellation. It cannot cancel down to bounded focusing in the pure inverse-area model. Mogni's absolute-remainder condition (15) is stronger. [Mogni, Prop. A.1 and Eq. (25), p. 16](https://arxiv.org/pdf/2611.40520v1#page=16) · [Comparison with (15), p. 17](https://arxiv.org/pdf/2611.40520v1#page=17)

2. On the uncapped direct integral, put a normalized constant envelope on $[N^3,N^3+1]$, multiplying the fibre ground vector $U(k)|0\rangle$. On its support $C_N\le\hbar/(4\Delta\Omega N)$ and $E_0\le\hbar/(16\Delta\Omega N)$. The entire vector is accepted for every fixed $\ell>0$ eventually. More generally, the accepted mass of a uniform ground-state band $[a,b]$ is exactly $[b-\max\{a,\Lambda_N^{(0)}/(4\ell)\}]_+/(b-a)$. This mass tests an actual spectral projection. Mere $k_N\to\infty$ leaves the growth rate undecided. Decay of $C_N$ on a narrow migrating band requires $k_N/\Lambda_N^{(0)}\to\infty$. Along the escaping bands $1/k$ tends to zero. Theorem II.3 of Audit 22 takes $\Lambda_N>0$ and $0\le A_N\le I$. The uniform positive coefficient lost here is the $\gamma$ in $\Lambda_N\ge c_1\gamma N^2$ in its subsequent rate estimate. The accepted packets escape in the corner coordinate and have vanishing overlap with any fixed square-integrable corner envelope. Indeed $P_N\le {\bf1}_{K\ge\Lambda_N^{(0)}/(4\ell)}$ for this model. At fixed $\Delta\Omega$, area migration also entails $A\ge K\Delta\Omega/2$. If the full clock satisfies (5.26c), such packets cannot stay in a fixed reading window of that clock.

**What the diamond bounds.** Equation (5.26d) bounds the integrated area. At a fixed angular lattice, a positive patch of average density obeys $K\Delta\Omega/2\le A_0$ on an area-capped sector. Consequently $\hbar/(2K\Delta\Omega)\ge\hbar/(4A_0)$, Mogni's Eq. (20) in these units. Keeping the patch normalization preserves this coefficient bound even if the angular cell narrows. In the continuum, the area cap supplies no pointwise $K_{\max}$. On normalized spherical measure, $u=(1+\cos\theta)/2$ is uniform on $[0,1]$. The smooth strictly positive densities $dA/d\mu=A_0[1+(r+1)u^r]/2$, $r\in\mathbb N$, integrate to $A_0$ while their north-pole values diverge. They have the normalized exponential form of (5.1). A continuum local theorem needs angular smearing or a separate local ceiling. [arXiv:2611.34924v2, Eqs. (5.1)–(5.3), (5.26a)–(5.26d), (A.48a)](https://arxiv.org/pdf/2611.34924v2) [Mogni, Eq. (19), p. 14](https://arxiv.org/pdf/2611.40520v1#page=14) · [Eq. (20), p. 15](https://arxiv.org/pdf/2611.40520v1#page=15)

**Finite check.** In eight oscillator levels the truncated bracket has one negative top eigenvalue. Compression to the chirp-transformed low space at each area node gives the positive scalar bracket. On the direct sum of three such fibres the witness builds the block-diagonal $C$ and the normalized 24-component state $\psi=\bigoplus_i a_i U(k_i)|0\rangle$. The matrix element $\langle\psi,C\psi\rangle$ agrees with $\Lambda_N^{(0)}\sum_i|a_i|^2/k_i$ for the product-ground pair sum. An eight-node Gauss–Hermite spectral sum independently predicts every reduced area-density matrix element, including the relative chirp phases in the off-diagonal overlaps. Symbolic differentiation checks the interior commutators. Exact rational bands test full, partial and zero spectral acceptance.

## II. Target curvature and chart dependence at fixed Planck constant

The target is the hyperbolic plane with coordinates $(x,y)=(z^1,z^2)$. Here $y$ labels the second target coordinate only. The paper contracts *radial derivatives* with $g_{ab}$ in its positive focusing form. Its physical shear is a nonlinear function of the radiative Darboux data. We use two specified quantizations to isolate the effects of the target measure and of reordering the shear. The first is the cotangent kinetic energy of the exact target metric. Identifying $\pi_a=g_{ab}\dot z^b$ gives the classical norm of a velocity, but quantizing $T^*H^2$ at each site introduces independent momenta. Audit 16, Parts I.1–I.2, computes the chiral Dirac bracket. Part I.3 constructs a discrete Darboux chart with link momenta and quantizes its one-free-link Hamiltonian as $-\Delta_{LB}$. The present cotangent model introduces a momentum pair at each site. The second calculation uses independent packet cells with prescribed principal commutators. [arXiv:2611.34924v2, Eqs. (4.14)–(4.16), p. 31 and App. A.4, pp. 68–70](https://arxiv.org/pdf/2611.34924v2#page=31)

**Proposition II.1 (Audit 16, Part I.3, row 6, with $\hbar$ restored).** For the unit coefficient kinetic symbol $H=p_x^2+e^{-2x}p_y^2$, coordinate Weyl quantization on flat measure gives $H_W=-\hbar^2(\partial_x^2+e^{-2x}\partial_y^2)$. The coefficient commutes with $p_y$. The metric $dx^2+f(x)^2dy^2$, $f=e^x$, has Gaussian curvature $-f''/f=-1$ and volume density $f$. Integration by parts in the Dirichlet form $\hbar^2\int g^{ab}\overline{\partial_a u}\partial_b u\,f\,dx\,dy$ gives
$$
 H_{LB}=-\hbar^2 f^{-1}\partial_a(fg^{ab}\partial_b)
        =-\hbar^2(\partial_x^2+\partial_x+e^{-2x}\partial_y^2).
$$
Multiplication by $U=f^{1/2}$ takes hyperbolic measure unitarily to flat measure. Substitution of $U\partial_x U^{-1}=\partial_x-1/2$ gives $UH_{LB}U^{-1}=H_W+\hbar^2/4$. The equality on compactly supported smooth functions extends to the Friedrichs realizations. The shift here comes from the volume density in these coordinates. Audit 16 also records how a curvature coupling changes this result. Adding $\xi R$ to $-\Delta$ with $R=-2$ moves the unit gap to $1/4-2\xi$. [Audit 16, Part I.3, row 6](https://github.com/PhantasticUniverse/solve-quantum-gravity/blob/9ade8cb333b31893f7d33e9efc646ddc238c51a1/audits/16-c06-nonlinear-bracket-and-sampled-clock/PROOF.md?plain=1#L109) · [Curvature coupling](https://github.com/PhantasticUniverse/solve-quantum-gravity/blob/9ade8cb333b31893f7d33e9efc646ddc238c51a1/audits/16-c06-nonlinear-bracket-and-sampled-clock/PROOF.md?plain=1#L143)

For nonnegative scalar weights $w_k$ in a tensor sum of $N/2$ such energies, the shift in focusing is exactly $c=\hbar^2\sum_k w_k/4$. It is positive for positive total weight. Unit weights give $N\hbar^2/8$, and quadrature weights with bounded sum give $O(\hbar^2)$. At fixed endpoint the model exponential gains the factor $e^c$, since the addition is scalar. Thus the same corner sandwich as in (5.4)–(5.5) preserves the direction of the form inequality. No shear commutator changes when a scalar is added to the energy with the shear operators held fixed. For an explicit radial-pair realization on the target, take $X_k=\sqrt{d_k}\,x_k$ and $Y_k=\sqrt{d_k}\,\pi_{x,k}$ with the symmetric momentum $\pi_x=-i\hbar(\partial_x+1/2)$ in hyperbolic measure. Under $U$ it becomes the flat $p_x$, so the full pair sum in either measure is exactly $\hbar\sum_k d_k$. The other frame momentum $\pi_2=-i\hbar e^{-x}\partial_y$ satisfies $[\pi_x,\pi_2]/i=\hbar\pi_2$, and $H_{LB}=\pi_x^2+\pi_2^2+\hbar^2/4$. The placement of the exponential matters for a general operator correction. [arXiv:2611.34924v2, Eqs. (5.4)–(5.5), p. 41 and (C.10)–(C.11), p. 76](https://arxiv.org/pdf/2611.34924v2#page=76)

**Proposition II.2.** A nonlinear chart admits either sign in a shear commutator even when its classical bracket is exactly constant. On one real canonical line let $P=p+g(q)$, $X=dq+tP^3$, $Y=P$, $d>0$. Then $\{X,Y\}=d$. Transporting the new-chart Weyl action gives $X_T=d\hat q+t\hat P^3$ with $\hat P=-i\hbar\partial_q+g(q)$. Independently ordering the same symbol in the old chart gives
$$
 X_W-X_T=t\hbar^2g''(q)/4,\qquad
 [X_W,Y]/i=\hbar d+t\hbar^3g'''(q)/4 .
$$
Indeed, for a term $a(q)p^m$ the midpoint Weyl action on $u$ is $(-i\hbar)^m\sum_{j=0}^m {m\choose j}2^{-j}a^{(j)}u^{(m-j)}$. Expanding the cube gives Audit 20's shift. Commuting it with $\hat P$ differentiates it once more. Both identities hold on smooth compact supports, and on Schwartz functions for polynomial $g$. They contain every order in $\hbar$ for these symbols. The same rule applied to $P^2$ agrees exactly with $\hat P^2$, so this momentum translation produces no chart correction to the quadratic kinetic term in Proposition II.1 when applied in its $x$ direction.

Take $g=bq^3/6$ with $b\ne0$. Then $X_W=Dq+t\hat P^3$, $D=d+t\hbar^2 b/4$. For the positive pair focusing $(X_W^2+Y^2)/4$, the **exact infimum** is $\hbar|D|/4$. Removing the momentum translation by unitary conjugation and passing to momentum space gives $X_W=i\hbar D\partial_p+tp^3$, $Y=p$. For $D\ne0$, multiplication by $\exp(itp^4/(4\hbar D))$ takes the ordinary oscillator with coefficient $D$ to this pair. For $D=0$, the energy is multiplication by $(t^2p^6+p^2)/4$, whose infimum is zero. This also specifies the closed positive operators. The transported chart has the same calculation with $D=d$. Thus the sign of the *change* in its floor is determined by $|D|-d$, although both energies remain nonnegative.

Use one such pair per radial cell and set $\hbar d_k=\lambda_k>0$ with the packet strengths of Mogni (10), or simply $d_k\asymp N$ at fixed patch parameters. Independent tensor factors add both commutators and ground infima. For the latter the exact result is $\hbar\sum_k|d_k+t_k\hbar^2 b/4|/4$, including continuous spectral bottoms. In the commutator the sum of absolute ordering remainders is
$$
 \sum_{k\le N/2}|r_k|=\frac{|b|\hbar^3}{4}\sum_{k\le N/2}|t_k|.
$$
Bounded weights yield $O(\hbar^3 N)$ and a change in the focusing floor bounded in magnitude by one quarter of this. The leading sum grows as $\Theta(\hbar N^2)$ for the indicated packet scaling. Uniform bounded weights therefore give Mogni's weaker subleading rate at fixed $\hbar$. His literal (15) has a $\sqrt N$ term on finite-focusing candidates. A fixed nonzero weight gives a linear sum here. Taking $\sum |t_k|=O(\sqrt N)$ gives the square-root rate. Neither comparison establishes (15) for the gravitational operators. [arXiv:2611.40520v1, Eqs. (8)–(10), pp. 5–6, Assumption 1 and Thm. 4.2, p. 9 and Prop. A.1, p. 16](https://arxiv.org/pdf/2611.40520v1#page=9)

At any specified physical $\hbar_*>0$, choose $t_k=-4d_k/(b\hbar_*^2)$. At $\hbar=\hbar_*$ the classical bracket is still $d_k$, while the independently ordered pair commutes exactly. Its finite-cutoff focusing floor vanishes. The reordering coefficient now grows with the UV packet strength. This construction exhibits the missing uniformity in using a power of $\hbar$ to discard a term at fixed $\hbar$. It gives no identification of the physical packet symbols with these cubics and no continuum gravitational state. The field-dependent gravitational shear products, their domains and the cut matching needed for the full nonperturbative cancellation test remain open. [arXiv:2611.40520v1, App. A.1–A.3, pp. 14–17](https://arxiv.org/pdf/2611.40520v1#page=15)

## III. The boundary bracket on unrestricted radial packets

Fix one null branch, one angular cell of positive area, and an interior interval $I=[a,b]$, $0<a<b<1$. All norms use $dw$. Chandrasekaran gives the transport inverse in (A.34)–(A.36) and specifies that the cut and corner conditions fix $k_\partial$ (v1, pp. 58–59 and v2, p. 67). In Mogni’s App. A.1 immediately after (19), the boundary term solves the source-free transport equation in both arguments. Mogni, arXiv:2611.40520v1, (13), (19), (21)–(22), pp. 8, 14–15, gives the bulk coefficient $-\gamma_y^{\rm lat}/\hbar$ multiplying the sign kernel. His App. A.2, p. 16, already factors the boundary term and proves a bound independent of $N$ by Bessel's inequality. We retain the cut matrix and compute the exact cell optimum. This goes beyond the frame-mean-zero domain in Audit 16, Part I.

**Rank and its degeneracies.** Transport $w$ times the field back to a reference cut and choose an oriented orthonormal polarization frame there. The homogeneous solution is constant in each transported argument. Antisymmetry of the real Poisson bracket makes this constant matrix $cJ$, where $J_{12}=1$, $J_{21}=-1$ and $J_{11}=J_{22}=0$. Thus the full transported two-component boundary operator has rank two for $c\ne0$ and zero for $c=0$. Multiplication by the transported frame divided by $w$ embeds both reference vectors injectively. The principal sign solution is already antisymmetric. This is the same-branch block. Joint left/right matching can introduce off-diagonal branch blocks. Eq. (A.36) leaves $c$ implicit in the cut data, so a universal assertion of rank exactly two would require more information. For example, for the model inverse of $d/dw$ with kernel $\tfrac12\operatorname{sgn}(w-t)1+C$, the endpoint relation $G(b,t)=J G(a,t)$ gives $C=-J/2$. This exhibits a realizable nonzero homogeneous term for a first-order inverse.

Up to the orientation of $c$, set $\theta(w)=\int_{w_*}^w m(s)\,ds$, $m=e^{z^1}\partial_w z^2$. The row for polarization 1 and its shear row are
$$
 U(w)=w^{-1}(\cos\theta,\sin\theta),\qquad
 V(w)=\sqrt w\,U'(w)
 =-w^{-3/2}(\cos\theta,\sin\theta)+m w^{-1/2}(-\sin\theta,\cos\theta).
$$
For either row $D=U,V$ write $B_D(w,t)=cD(w)J D(t)^T$. Then $B_U=k_\partial^{11}$ and $B_V=\sqrt{wt}\,\partial_w\partial_t k_\partial^{11}$, in Poisson units. The corresponding scalar commutator coefficient under the classical-to-central-bracket prescription is $\hbar B_V$. We absorb any cut normalization in $c$. Both columns of $V$ belong to $L^2(I)$ when $\Xi^{(2)}=\tfrac14\int w m^2\,dw$ is finite.

Set $G_I(D)=\int_I D^TD\,dw$. The scalar rank equals two precisely when $c\ne0$ and $\det G_I>0$. Otherwise it is zero. Indeed the column map from $\mathbb R^2$ has two independent images exactly when $G_I>0$, and its skew product vanishes when the images are dependent. On their span, the kernel matrix is unitarily equivalent to $cG_I^{1/2}JG_I^{1/2}=c\sqrt{\det G_I}\,J$. For the field row, a constant phase modulo $\pi$ kills the scalar kernel. The differentiated rank can drop even when the field rank is two. Taking $\theta=\arccos w$ makes the field's first column the constant one and its first shear column zero. Here an arbitrary constant in $\theta$ rotates both columns without changing the result.

**Exact disjoint-cell supremum.** Let $I_k$ be disjoint and take one real unit pair supported in each. For either row,
$$
 \sup_{a_k,b_k}\sum_{k=1}^{N/2}|\langle a_k,B_D b_k\rangle|
   = |c|\sum_k\sqrt{\det G_{I_k}(D)}
   \ \le\ \frac{|c|}{2}\int_I |D(w)|^2\,dw.
$$
The norm calculation above on each cell gives equality in the supremum: take orthogonal singular pairs on its two-dimensional range and extend by zero. Consequently the same optimum holds when all $N$ packets are orthonormal. On positive-rank cells both vectors have nonzero projections onto the transported profiles. Smooth compactly supported tests approximate the optimum by density and two-vector orthonormalization. The last inequality is twice the geometric mean bounded by the trace. For $D=V$ the integrand is exactly $w^{-3}+m^2/w$. Hence bounded $|c|$ and bounded focusing suffice for uniform $O(1)$ at fixed $a>0$.

**Sharp rates on shrinking cells.** Suppose the cells partition $I$ with maximum length $h$. In a cell of length $d$, rotate $U$ by the phase at its left endpoint. Its two component norms are bounded by $\sqrt d/a$ and $d\|m\|_{2,I_k}/a$, since $|\sin\Delta\theta|\le\sqrt d\|m\|_{2,I_k}$. The sum of the Gram areas is at most $h\sqrt{b-a}\|m\|_2/a^2$ by Cauchy–Schwarz. Thus the **undifferentiated** field sum is $O(h)$ even uniformly on bounded-focusing data.

For any *fixed* $V\in L^2$, align the first axis in each cell with its row average. The local Gram area is bounded by $\|V\|_{2,I_k}\|V-\overline V_k\|_{2,I_k}$. Cell averages converge in $L^2$ as $h\to0$ by density of continuous rows, so summing gives $o(1)$. On equal cells with a fixed $C^1$ row $D$, expansion of the exact identity
$$
 \det G_{I_k}=\tfrac12\iint_{I_k^2} \det[D(s);D(t)]^2\,ds\,dt
$$
gives $h^{-1}\sum_k\sqrt{\det G_{I_k}}\to\int_I|\det[D;D']|\,dw/\sqrt{12}$. The coefficient follows from $\int_0^h\!\int_0^h(t-s)^2\,ds\,dt=h^4/6$. For $\theta=s\log w$, $s\ne0$, the determinants are $s w^{-3}$ for $U$ and $s(1+s^2) w^{-4}$ for $V$. Both sums attain order $h$ on this smooth curve.

The shear sum has a different **uniform** optimum. In each equal cell start $\theta$ at zero and take $m=+s,-s$ on its first and second halves, $s>0$. These profiles have fixed $\int w m^2$ and can be realized by $z^1=0$, $z^2=\theta$. At a cell starting at $r$, $V=(-r^{-3/2},\pm s r^{-1/2})+O(h)$ uniformly, hence $G/h=\mathrm{diag}(r^{-3},s^2/r)+O(h)$. The sum converges to $|c|s(1/a-1/b)>0$ for $c\ne0$. This establishes the sharp $O(1)$ exponent over bounded-focusing configurations with fixed cut coefficient. Here the background varies with resolution.

On a fixed interval adjacent to a resolved cut, overlapping packets may reuse an optimizing non-admissible pair. A nonzero local Gram area then yields a constant per pair and a sum linear in its repetition count. Such repetitions violate (7)'s orthonormal-family hypothesis. If the packets overlap but remain orthonormal, Mogni's Bessel bound still applies. For genuine disjoint shrinking tests the boundary sum above is $o(N^2)$ against Mogni's (10) bulk scale. This estimate assumes control of the cut coefficient and radial profile norms. It gives no bound for a growing operator-valued cut matrix, for the vertex limit $a\downarrow0$, or for the area variation $\delta_U(\varrho^2)$ and reparametrization terms in (A.37)–(A.42).

On this fixed branch the bulk transport and the boundary term can be bounded together. Put $\tau_*=\max_k\log(r_k/l_k)$ for cell endpoints $l_k,r_k$. In commutator units the sum of their absolute classical-to-central contributions is bounded by
$$
 \gamma_y^{\rm lat}a^{-2}(4+8\tau_*+2\tau_*^2)\Xi^{(2)}
 +\frac{\hbar |c|}{2}\int_a^b (w^{-3}+m^2/w)\,dw .
$$
The first summand follows by the disjoint-cell argument of Audit 22, Prop. II.1b, with the lower endpoint $a$ in place of $\epsilon$ and the factor $\gamma_y^{\rm lat}$ restored from Audit 22 §II.1, row 1. Mogni’s whole-interval estimate has coefficient $\epsilon^{-2}(\tau+4\sqrt{2\tau}+4)$ (App. A.1, p. 15). The second follows from the exact supremum above. This bound is uniform in $N$ at fixed area coefficient, bounded focusing and bounded $c$. At fixed $\hbar$, Part II's bounded-weight cubic model would add only $O(N)$ if introduced as an additive remainder with those same bounds. Arbitrary coupled quantum transport does not follow from addition of these separate estimates.

## IV. A local chiral filter, its squeezed ground state and the geometric floor

Fix a round corner of area $A>0$ and write $g=(1-\epsilon)\sqrt{A/(4\pi)}$. The two-frequency model below retains a quadratic focusing energy and the constant geometric reading. Its regulator and all its spectral estimates are specified here. Chandrasekaran’s (5.4) integrates an exponential. Its geometric lower bound (5.26c) is the comparison in this section, and §7.3 records the open domain question with all modes. [arXiv:2611.34924v2, (5.4)–(5.5), p. 41 and (5.26a)–(5.26d), p. 46](https://arxiv.org/pdf/2611.34924v2#page=46) · [§7.3, p. 62](https://arxiv.org/pdf/2611.34924v2#page=62)

A related construction by Tomás Mariano Romero distinguishes occupation and pair kernels and specifies the local covariances. For an interval-filtered Wick exponential, his §10.3 derives a vacuum-to-two-particle obstruction at the level of quadratic forms. The two-mode criterion below follows directly by oscillator diagonalization. [Romero, Eqs. (5), (8), pp. 4–5 and §10.3, pp. 27–28](https://doi.org/10.5281/zenodo.24733337)

**Local filter.** Use positive radial frequencies $j=1,2$ on a circle. On the arc $|u|<a$, $0<a<\pi$, set $f_j(u)=\sqrt j\,e^{iju}$ and use the probability measure $du/(2a)$. The normalized first Dirichlet mode on this arc is $\phi(u)=\sqrt2\cos(\pi u/(2a))$. With $\Pi$ its orthogonal projection, put $F_\eta=\Pi+e^{-\eta}(I-\Pi)$, $0\le\eta<\infty$. The readout only samples the arc. Define the real symmetric matrices
$$
 D_{ij}=\int\bar f_i f_j,\qquad (B_0)_{ij}=\int f_i f_j,\qquad
 (B_\eta)_{ij}=\int(F_\eta f_i)(F_\eta f_j).
$$
Evenness of the arc gives real entries. Writing $v_i=\int\phi f_i$ gives $B_\eta=e^{-2\eta}B_0+(1-e^{-2\eta})vv^T$. In the two-mode Fock representation the clock is
$$
 T=gI+\hbar\left[cI+a^\dagger D a+\tfrac12(a^T B_\eta a+\mathrm{h.c.})\right].
$$
Here $a$ in the operator expression is the column of annihilators. Every coefficient of $a_i^\dagger a_j$ is unchanged, including the off-diagonal occupation coefficient. Pair terms connect sectors differing by two particles. The parameter $c\ge0$ represents a finite adjustment of the vacuum reading. For a positive clock it suffices to take $g>\hbar\,\mathrm{tr}(D)/2$. The exact positivity threshold follows below.

**Spectrum.** Set $M=D-B_\eta$ and $V=D+B_\eta$. The matrices $D\pm B_0$ are twice the real sine and cosine Gramians, respectively for the minus and plus signs. Each is positive definite since both frequencies are independent on an open arc. By projection, $D-vv^T\ge0$ and $D+vv^T>0$. The convex combination gives $M,V>0$. For dimensionless canonical quadratures the quadratic term becomes $(p^TMp+q^TVq-\mathrm{tr}D)/2$. Take $M=LL^T$, and change variables $q=LQ$, $p=L^{-T}P$. Orthogonal diagonalization of $L^TVL$ gives two oscillators with frequencies $\nu_j=\sqrt{\lambda_j(L^TVL)}>0$. The positive oscillator realization is self-adjoint on the unitary image of the two-oscillator domain. Its eigenvalues, including multiplicities, are
$$
 E_{nm}=E_{00}+\hbar(\nu_1 n+\nu_2 m),\qquad
 E_{00}=g+\hbar(c-\delta_\eta),\qquad
 \delta_\eta=\tfrac12(\mathrm{tr}D-\nu_1-\nu_2).
$$
Thus the exact condition for the geometric bound is $c\ge\delta_\eta$. At $c=0$ the vacuum expectation is $g$. If $B_\eta\ne0$, the vacuum has a nonzero matrix element to the two-particle sector, and hence cannot minimize $T$. This proves $\delta_\eta>0$. The lowest eigenvector is the transformed oscillator vacuum. At $B_\eta=0$ the threshold is exactly zero.

At fixed $\hbar$ the resolvent is compact. Put $t=(E-E_{00})/\hbar\ge0$. The union of unit lattice squares anchored at accepted $(n,m)$ contains the positive-quadrant triangle of intercepts $t/\nu_1,t/\nu_2$. It lies inside the corresponding triangle for $t+\nu_1+\nu_2$. Comparing areas gives
$$
 \#\{E_{nm}\le E\}=\frac{(E-E_{00})^2}{2\hbar^2\nu_1\nu_2}+O(E)
 \qquad(E\to\infty).
$$
The exponent here counts both oscillator occupations at **two fixed radial frequencies**. This argument gives no counting law after adding infinitely many radial frequencies.

**Coherent readings.** Displace the annihilators by a complex vector $\alpha$. Acting on the vacuum after displacement produces mutually orthogonal vacuum, one-quantum and two-quantum terms. Their coefficients give the exact expectation and variance
$$
 \langle T\rangle=g+\hbar(c+\alpha^\dagger D\alpha+
                  \operatorname{Re}\alpha^TB_\eta\alpha),\qquad
 \operatorname{Var}T=\hbar^2\left(\|D\alpha+B_\eta\bar\alpha\|^2+
                  \tfrac12\mathrm{tr}(B_\eta^2)\right).
$$
The two real quadratures are controlled by $V$ and $M$. Consequently every coherent mean is at least $g$ for $c\ge0$. Put $\alpha=z/\sqrt{\hbar}$ at fixed complex classical amplitude $z$. If $\eta\to0$ with $\hbar\to0$, the mean tends to $g+2\int [\mathrm{Re}\sum z_j f_j]^2$ and the variance is $O(\hbar)$. Chebyshev's inequality gives concentration of the spectral measures. A fixed filter gives the analogous limit with its filtered classical quadratic form.

**Example.** At $a=\pi/2$ and $\eta=(\log 2)/2$,
$$
 D=\begin{pmatrix}1&2\sqrt2/\pi\\2\sqrt2/\pi&2\end{pmatrix},
 \qquad B_\eta=\mathrm{diag}\bigl(1/4,\,8/(9\pi^2)\bigr).
$$
In two dimensions $\nu_1+\nu_2=\sqrt{\mathrm{tr}(MV)+2\sqrt{\det M\det V}}$. For the half-circle the dimensionless gaps are $\delta_0\simeq0.0546804$, $\delta_{(\log 2)/2}\simeq0.0279493$ and $\lim_{\eta\to\infty}\delta_\eta\simeq0.0713618$. At $c=0$ the vacuum reads $g$ in expectation and the squeezed ground state reads $g-\hbar\delta_\eta$. Normal ordering with $B_0\ne0$ already gives a gap at $\eta=0$. Local filtering changes its size. In Chandrasekaran’s (5.4) the ordering places the area factors on either side of the operator exponential, $\widehat{\varrho}_S e^{\widehat\Xi}\widehat{\varrho}_S$. Equation (C.11) gives the Weyl star-exponential. Nonnegative focusing gives $e^{\widehat\Xi}\ge I$, and angular Cauchy–Schwarz gives (5.26c).

## Verification

Eighteen flat pytest witnesses exercise the four constructions. They compare differential actions on arbitrary jets, Hermite integrals, conjugated oscillator matrices, signed kernels and their mixed derivatives, packet singular values, and the spectrum and coherent moments of the chiral clock. Exact rational lattice counts include degenerate thresholds. The counting oracle requires an exact rational energy, ground energy and both oscillator spacings. Random draws use seeds 2301, 2302 and 2303.

**Blind fault injection.** Team members designed single-expression replacements from another member's helper code before inspecting that helper's tests. Each mutation ran alone in a throwaway copy against the original witnesses after the unmodified baseline passed. Only a failed mathematical assertion counted as a kill.

| Helper | Independent check targeted | First blind round |
|---|---|---:|
| Fluctuating area | Corner orientation and half shift, fibre scaling and spectral acceptance | 16/16 |
| Ordering | Half-density flux, midpoint derivative weights, signed commutator and absolute floor | 15/15 |
| Boundary kernel | Field and shear weights, orientation, normalization and disjoint-cell extremum | 12/12 |
| Chiral clock | Arc integral, unchanged occupation block, pair filter, squeezed spectrum, coherent variance and counting | 26/26 |

Astra’s 69 internal mutants each failed a mathematical assertion. In its independent blind review of the submitted tests, Opus killed 36 of 39. Three survived. M06 removed the lower clamp on accepted band mass, M34 admitted floating-point ground energy and M35 admitted floating-point spacings. The revised witnesses exercise a band entirely below threshold and each exact-rational input. On replay the strengthened tests killed all 69 Astra and all 39 Opus mutants, including those three. These first 108 trials include 17 shared syntax-tree edits. In Round 2, F4 and F5 each checked only one of the two spacings. Testing a float in each position separately killed both, bringing the catalogue to 110/110. The catalogue gives the single edits and replay procedure. [Mutation audit](MUTATION_AUDIT.md)
