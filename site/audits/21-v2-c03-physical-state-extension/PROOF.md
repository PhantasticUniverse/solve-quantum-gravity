# Audit 21 · Selecting a state from reflected overlaps

Venkatesa Chandrasekaran’s v2 prescription compares two source histories evolving from the **same** incoming state. It fixes a complex cross amplitude in addition to the two preparation norms. At finite resolution it produces a positive Gram kernel. Two further steps have different hypotheses: realizing the data by a pure state on the physical algebra, and showing that every compatible realization gives the same observables on the clock range. Section 7.2 and footnote 25 explicitly leave the uniqueness question open. This audit checks exact finite models, a linearized reflection calculation and the particular UV shell estimated in Appendix F.2. [v2 §4.5, pp. 33–36](https://arxiv.org/pdf/2611.34924v2#page=33) · [fn. 25, p. 45](https://arxiv.org/pdf/2611.34924v2#page=45) · [§7.2, p. 61](https://arxiv.org/pdf/2611.34924v2#page=61)

## 1. What the overlap measures

In Fig. 18 the right source lies near $u=d$ and its reflection near $u=-d$. The trace identifies the two copies of the corner. A relative boost moves the right source to $e^\eta d$. Write $U=S_{I^{(2)}}(V)$, $U_F=S_{I^{(2)}}(V+F)$ and $R_F=U^\dagger U_F$. For unitary evolutions at one resolution, (4.22) and (F.8c,d) specify $G_{LR}=\langle R_L\chi,R_R\chi\rangle=\langle U_L\chi,U_R\chi\rangle$. A pulse before the interaction gives $U_F=UF$ and $R_F=F$ in the finite time-slice model. A later pulse gives $U_F=FU$ and $R_F=U^\dagger F U$. The tests distinguish these orders using noncommuting matrices and recover the imaginary part of a cross amplitude. [Fig. 18 and (4.21)–(4.22), p. 34](https://arxiv.org/pdf/2611.34924v2#page=34) · [(F.8c,d), p. 95](https://arxiv.org/pdf/2611.34924v2#page=95)

* **Positivity.** For arbitrary complex coefficients, $c^\dagger Gc=\|\sum_i c_i R_i\chi\|^2$. This gives all Gram inequalities, Cauchy–Schwarz, and the null space for the quotient in (4.27). A common later unitary preserves that null space, as in (4.29); inserting an effect gives the Born probability (4.30) on normalized inputs. The test checks gluing and an effect on a complex preparation. For an algebraic state, different words representing the same observable must also receive the same matrix elements. An exact unit-diagonal positive Gram kernel on misassigned Pauli-word labels can give squared norm 4 to $XZ+ZX=0$. The paper takes relative matrices of the same algebra; transporting that property to a limit requires compatible source relations. [(4.27)–(4.30), pp. 35–36](https://arxiv.org/pdf/2611.34924v2#page=35)
* **Which final areas?** With $s=A/(4G_N\hbar)$ the frequency of $i\to j$ is $\nu_{ji}=(s_j-s_i)/(2\pi)$. Conjugation by the boost gives $e^{+i\eta\nu_{ji}}$. For a source acting on an initial area eigenvector, a bounded frequency multiplier tending pointwise to the desired indicator converges on that vector by dominated convergence in its spectral measure (with the specified endpoint values). Unitarity then gives (4.26) on summing over a partition. Four discrete boost samples exactly resolve the three frequencies $-1,0,1$ in the test. The two nonzero projected Gram matrices have opposite imaginary off-diagonals which cancel only after summing. Strong convergence of spectral filters differs from operator-norm tomography of the source algebra. [(4.23)–(4.26), p. 35](https://arxiv.org/pdf/2611.34924v2#page=35)

**Selection beyond the v1 extension.** Audit 10 proves finite algebraic decoupling for a pure incoming vector, classification through the relative commutant in its matrix model, and central-support separation of two pure representations even on a common clock projection. Audit 21 adds measured *area-changing* sources. In $\mathcal A=M_4\oplus M_4\oplus M_4$, use the same incoming $M_2\otimes D_2$ in each summand ($D_2$ is diagonal in the two areas). The pure fixed-area input restricts any compatible positive block density to $\lambda_j|\chi\rangle\langle\chi|$, with $\lambda_j\ge0$, $\sum\lambda_j=1$: the complement of the support has expectation zero, and positivity eliminates its rows and columns. The final-area-resolved cross amplitudes in the test are
$$
 \frac1{25}\begin{pmatrix}9&9&9\\16&16&16i\end{pmatrix}
 \begin{pmatrix}\lambda_1\\\lambda_2\\\lambda_3\end{pmatrix}.
$$
All three summands have the same individual preparation norms. Measurement of the complex overlap determines $\lambda_3$ and $\lambda_1+\lambda_2$. When $\lambda_3=0$, the two endpoint pure states agree on every product of the chosen source generators (their first two block actions are identical). A hidden central projection acts as identity in one summand and zero in the other. Its intertwining equation forces $T=0$, even after a common nonzero clock compression. Conversely a complex basis rotation within one matrix block gives distinct vector expectations in equivalent representations. These are possible algebraic mechanisms; identifying the actual gravitational algebra and its accessible clock sector is a separate problem. [Audit 10, Part III–V](../10-sec42-pure-extension-inequivalence-lean/PROOF.md) · [Core Lean source](../10-sec42-pure-extension-inequivalence-lean/PureExtensionAudit.lean) · [§7.2, p. 61](https://arxiv.org/pdf/2611.34924v2#page=61)

For two states agreeing on a measured product span $D$, $|\omega_1(a)-\omega_2(a)|\le2\inf_{d\in D}\|a-d\|$. Norm density therefore suffices. It is unnecessary for particular data: even on a proper qubit span, unit probability for a rank-one projection fixes the state by positivity. With probability $1-\delta$ the trace distance to that pure state is at most $\sqrt{\delta}$, attained by a pure tilt. Conversely, in $c\oplus c$ (convergent sequences) the subalgebra of pairs with equal limits is strongly dense in the faithful diagonal representation: match finitely many coordinates and take a common scalar tail. Two endpoint characters still agree there and disagree on $(1,0)$, whose distance to the subalgebra is exactly $1/2$. The tests check both operator and vector errors for these truncations. Finite experimental resolution alone supplies neither norm density nor stable reconstruction of arbitrary products.

**Purity at fixed area and at finite area resolution.** Equation (4.13) is at fixed $A$. In (F.2b)–(F.3), boosts translate the full-line corner packet. Setting the radiative displacement to zero gives
$$
 \phi(B_\eta)=\exp\!\left(\frac{i\eta s_b}{2\pi}-\frac{\eta^2}{8(\Delta\gamma)^2}\right),
 \qquad 1-|\phi(B_\eta)|^2=1-e^{-\eta^2/(4(\Delta\gamma)^2)} .
$$
If the incoming algebra literally consists of the boosts and area-preserving observables commuting with them, each $B_\eta$ is central in that algebra. A pure state restricts to a character on the center, so this variance must vanish. At finite $\Delta\gamma$ it is strictly positive for $\eta\ne0$. Thus fixed-area radiative purity does not automatically give purity on that enlarged incoming algebra. A pure state on a *larger*, area-changing algebra can have exactly such a mixed restriction. Two pure, coherent two-area vectors in the test agree on every area-preserving block and give opposite expectations for an area-changing operator. Appendix F.1 freezes normalization for area changes small compared with $s_b$; a literal Gaussian characteristic also has the full-line support discussed in Audit 19. A continuum construction needs a precise choice of incoming algebra, corner state and interpretation of the stated resolution. [Fixed-fibre (4.13), p. 30](https://arxiv.org/pdf/2611.34924v2#page=30) · [Incoming algebra and (4.28), p. 35](https://arxiv.org/pdf/2611.34924v2#page=35) · [(F.2)–(F.3), p. 93](https://arxiv.org/pdf/2611.34924v2#page=93) · [Audit 19](../19-v2-c05-focusing-uv-finiteness/PROOF.md)

There is a sufficient existence route even with a proper measured algebra. Suppose the overlap limits define a *pure* state on a unital C*-subalgebra containing every prescribed product. The set of its state extensions is nonempty by positive extension and weak-* compact. It is a face: restricting any convex decomposition of a member gives a decomposition of the pure marginal, forcing both summands to have that same marginal. An extreme point of this face is then pure on the full algebra and satisfies the prescriptions. Extra moment constraints on an operator span need not define such a face.

If a compatible full state is pure, its GNS representation is irreducible. The commutant is scalar and the bicommutant is $B(\mathcal H_\omega)$, giving the Type I conclusion (4.28) for that representation. Compatible positive overlap constraints need not have a pure solution on an arbitrary algebra. In a model with pure incoming marginal on $M_2\otimes1$, hidden Pauli sources with Gram $I_4$ fix all three Bloch moments to zero. The only full density on $M_2\otimes M_2$ with those conditions is $|0\rangle\langle0|\otimes I_2/2$. A purification in a still larger Hilbert space realizes the Gram, while its restriction has rank two. Even convergence of all fixed local Gram entries from pure finite states can produce a mixed limit: a coherent superposition of the all-zero and all-one strings restricts to the same classical mixture on every proper initial subsystem. These examples distinguish existence of a state, purity, and unitary equivalence. They make no prediction that the gravitational overlaps force a mixture. [Eq. (4.28), p. 35](https://arxiv.org/pdf/2611.34924v2#page=35) · [§7.2, p. 61](https://arxiv.org/pdf/2611.34924v2#page=61)

## 2. Reflection, including the sign and the area filter

On a shear-free background of area $4\pi b^2$, $\sigma^{(1)}_{AB}=\partial_u h_{AB}/2$ and $\lambda_I$ is the integral of this derivative for the unit canonical variation $\delta_Ih$, paired with the parallel-transported transverse smearing. The boost replaces $p_R(u)$ by $p_R(e^{-\gamma}u)$ without an extra amplitude in that argument. Differentiating the metric covariance at both insertions multiplies the variance $1/(2s_bk)$ by $(k\omega_1)^2/4$. The resulting shear spectral weight is $k\omega_1^2/(8s_b)$ before the transverse normalization. For a minimum-uncertainty oscillator the complex cross expectation of two Weyl displacements has phase $+\hbar(ad-bc)/2$ for labels $(a,b),(c,d)$; the sign is for $D(a,b)^\dagger D(c,d)$. The tests independently integrate the position-space displacements, the boost-angle packet and the linear source. The paper takes $\ell_P\ll\Delta u\ll d\ll b$, with small background curvature on scale $b$, and restricts the boost-angle width relative to $\log(b/d)$ and $\log(\Delta u/\ell_P)$. Its dimensionless-area resolution is $\Delta s=\pi/\Delta\gamma$. [(4.14), p. 31](https://arxiv.org/pdf/2611.34924v2#page=31) · [(4.21), p. 34](https://arxiv.org/pdf/2611.34924v2#page=34) · [Appendix F.1, (F.1)–(F.3), p. 93](https://arxiv.org/pdf/2611.34924v2#page=93)

Use a real normalized gamma packet $p_R(u)=u^{h-1}e^{-u/\ell}/[\Gamma(h)\ell^h]$ on $u>0$, with $h>1$, center $d=h\ell$, standard deviation $d/\sqrt h$, and $p_L(-u)=p_R(u)$. These explicit packets have exponential tails. The affine-frequency amplitudes are $\sqrt{c_\perp\omega}(1\mp i\ell\omega)^{-h}$; the boosted right wave is $e^{\eta/2}\psi_R(e^\eta\omega)$. The transform in (F.5) is ordinary unitary Fourier transformation in $\log(\omega/\omega_1)$ with the square-root Jacobian. It sends this dilation to $e^{+i\nu\eta}$. Integrating first with an Abel factor $e^{-\tau\omega}$ and using the two boundary values at $\tau\downarrow0$ gives
$$
 m_R(\nu)=i\sqrt{\frac{c_\perp}{2\pi}}\,e^{\pi\nu/2}\Gamma(1-i\nu)
 (\omega_1\ell)^{i\nu}\frac{\Gamma(h-1+i\nu)}{\ell\Gamma(h)},\qquad
 m_L(\nu)=-e^{-\pi\nu}m_R(\nu).
$$
The checks include negative, zero and positive $\nu$, complex phases, and normalization $\int|m_R|^2d\nu=c_\perp/[2\ell^2(h-1)]$. In (F.6) the normalized same-side characteristic multiplies the corner characteristic by the Fourier transform of $|m_R|^2/\|m_R\|^2$. This implements resolution in area; the reflected cross amplitude in (F.8a) has a different sign and weight. [(F.4)–(F.8b), p. 94](https://arxiv.org/pdf/2611.34924v2#page=94)

For independent gamma variables $U,V$ the finite-packet cross amplitude is $-c_\perp e^\eta\,\mathbb E[(U+e^\eta V)^{-2}]$. This follows by integrating the damped affine-frequency kernel, or by a Laplace integral. Independent quadratures in affine frequency, boost frequency and position agree for the tested packet. At fixed $d$ the narrow-packet limit is $-c_\perp/[4d^2\cosh^2(\eta/2)]$, consistent with the freely falling two-point kernel in (4.21). At $\eta=\log 3$ the ratios to the zero-boost cross amplitude are about 0.78547, 0.75882, 0.75220 and 0.75055 at $h=8,32,128,512$. The quarter reduction is a limiting result. The same-side norm squared grows as $c_\perp h/(2d^2)$, so the delta-packet substitution in the reflected integral is not convergence of the emitted vectors in norm. Sending $h$ indefinitely upward at fixed $d,\ell_P$ also eventually leaves the stated width hierarchy. [(4.21) and Fig. 18, p. 34](https://arxiv.org/pdf/2611.34924v2#page=34) · [(F.6)–(F.8b), p. 94](https://arxiv.org/pdf/2611.34924v2#page=94)

**Weighted area transitions.** For real, unnormalized corner weights $w_i=e^{-s_i/2}\sqrt{f_b(s_i)}$, set $|C\rangle=\sum_i w_i|i,i\rangle$. A Hermitian shear on the first factor gives $m_{R,ji}=w_i\sigma_{ji}$; its reflected negative transpose on the other factor gives $m_{L,ji}=-w_j\sigma_{ji}$. Their complex inner product, followed by the real part, gives (F.9b). Positivity applies to the full Gram, not the sign of a cross contraction. Reversing the transition changes the sign of $\nu$. Degenerate transitions drop out of $G(\eta)-G(0)$. For $f_b(s)=e^{-(s-s_b)^2/(2\sigma_s^2)}$, the ratio in (F.9a) is $-e^{-\pi\nu}\sqrt{f_b(s_j)/f_b(s_i)}$. Starting at $s_i=s_b$ the extra factor is $e^{-\pi^2\nu^2/\sigma_s^2}$; away from the center it also contains $e^{-(s_i-s_b)\pi\nu/\sigma_s^2}$. Dropping the band factor requires a width adequate for the populated transitions, with $2\pi|\nu|\ll\sigma_s\ll s_b$ in the paper’s centered example. [(5.30), p. 47](https://arxiv.org/pdf/2611.34924v2#page=47) · [(F.7b), p. 94](https://arxiv.org/pdf/2611.34924v2#page=94) · [(F.9a,b), p. 95](https://arxiv.org/pdf/2611.34924v2#page=95)

With the boost weight alone, the coefficient of the right-sided commutator at a given transition is $(w_i^2-w_j^2)|\sigma_{ji}|^2$; the reflected coefficient is $-w_iw_j|\sigma_{ji}|^2$. Their ratio gives the signed multiplier $-1/[2\sinh(\pi\nu)]$ in (F.9c) for $\nu\ne0$. In a three-level model the test obtains both signs at all six nonzero gap lines by discrete Fourier extraction from the matrix commutator. The finite-band qualification is essential. With levels $s=1,3$, $s_b=3$, $\sigma_s=1$, both weights equal $e^{-3/2}$. The trace of the commutator vanishes for every boost, yet a shear with squared off-diagonal amplitude 5 has reflected line weight $-5e^{-3}$. This example verifies the reason the paper restores $f_b$ in (F.9b); it does not challenge the boost-weight-only formula. [(F.9a–c), p. 95](https://arxiv.org/pdf/2611.34924v2#page=95)

## 3. Which UV estimate is uniform?

For the explicit gamma source the Fourier modulus is $(1+\ell^2\Omega^2)^{-h/2}$. Direct creation of adjacent positive-frequency modes probes $\Omega=(2k+1)\omega_1$, giving decay of order $k^{-h}$. Their difference probes $\omega_1$ at every cutoff. The same smearing therefore permits the slow beat in the virtual-pair estimate. [§4.5, p. 34](https://arxiv.org/pdf/2611.34924v2#page=34) · [Appendix F.2, p. 95](https://arxiv.org/pdf/2611.34924v2#page=95)

In a parallel frame at short wavelength, keep $\delta\sigma_{AB}=h'_{AB}/2$ and the slowly varying expansion contribution $\delta\eta_{AB}=-\vartheta h_{AB}/4$ to leading order. Contraction gives $-\vartheta (h^{AB}h_{AB})'/16$. Integration by parts gives both cut terms and a bulk $\vartheta'$ term, finite as the beat frequency tends to zero. A scalar component of (B.5b) with the angular forcing omitted retains $\eta/v$ and $-\vartheta h'/4$. With matching lower-end data its exact upper-end correction to $-\vartheta h/4$ is $(v/4)\int (\vartheta/u)'h(u)\,du$. At fixed smooth expansion the tested correction falls as the inverse frequency. Allowing the expansion itself to oscillate at the tested frequency produces a resonant correction proportional to frequency. The latter varies the input and isolates why the slow-variation assumption matters. [(B.4a), (B.5b), p. 71](https://arxiv.org/pdf/2611.34924v2#page=71) · [(F.10)–(F.12), p. 96](https://arxiv.org/pdf/2611.34924v2#page=96)

Let $S_N(r)$ be the *both-indices-new* sum in (F.12), including $s_b^{-2}$, with $d=|r|$. Symmetry under exchanging the two radial indices makes it even. When $0<d<N$, partial fractions give
$$
 s_b^2 S_N(r)=\frac{H_{N+d}-H_N-H_{2N}+H_{2N-d}}{d}.
$$
At zero lag it is the sum of $k^{-2}$ from $N+1$ through $2N$, divided by $s_b^2$. It vanishes for $d\ge N$. For every lag,
$$
 0\le S_N(r)\le S_N(0)<\frac1{2s_b^2 N}.
$$
The last inequality follows by integrating $x^{-2}$ over $[N,2N]$. For fixed $d$, expansion of the two finite harmonic differences (or the endpoint expansion of the zero-lag sum) gives $s_b^2 S_N=1/(2N)-(3+5d)/(8N^2)+O_d(N^{-3})$. More directly the zero-lag deficit is at most $3/(4N^2)$ by the monotone rectangle bound. Removing the last $d$ terms and replacing $k^{-2}$ by $1/[k(k+d)]$ costs at most $d/N^2+d\int_N^{2N}x^{-3}dx=11d/(8N^2)$ for $d<N$. This recovers the claimed lag dependence and makes the cutoff-independent constant explicit.

Three controls delimit that result.

- With $d/N\to\alpha\in(0,1)$, the Riemann limit of $Ns_b^2S_N$ is $\alpha^{-1}\log[(1+\alpha)(2-\alpha)/2]$. The fixed-lag coefficient $1/2$ is not uniform in that scaling. A full increase from cutoff $N$ to $2N$ can also include pairs straddling the old cutoff; these cost $O(d/N^2)$ at fixed $d$. At $d=N$ their unscaled sum is $(2H_N-H_{2N})/N$ while the both-new sum is empty.
- The signed angular trace-free contraction has zero Gaussian mean with isotropic orientations. In a two-orientation model, quadrature over eight independent real Gaussian components gives the connected variance $S_N(r)/2$ for the tested two-mode shell; unequal orientation variances produce a nonzero mean. The transverse coefficient in gravity is left unspecified in (F.12). Summing $N$ independent, equally weighted angular channels changes an $O(1/N)$ shell into an $O(1)$ shell. This countermodel measures the additional angular summability needed before removing a transverse regulator.
- For fixed transverse factors and a fixed source with absolutely summable lag coefficients, the uniform bound dominates the convolution by $\|\widehat f\|_1/(2s_b^2N)$. The dyadic sum from $N$ onward is at most $\|\widehat f\|_1/(s_b^2N)$. A Poisson-profile test compares this convolution to a position-space integral. Fixed nonzero $s_b$ is essential to this constant. The paper holds the sources, strengths, boost, incoming state, $G_N$ and $\hbar$ fixed. Its estimate for the displayed Gaussian contraction does not bound contributions of every other vertex, the cutoff-dependence of low-mode amplitudes dressed by virtual pairs, or the sum of all perturbative orders. The last paragraph of F.2 describes the extension to the remaining vertices as an expectation. [(F.8d)–(F.9), p. 95](https://arxiv.org/pdf/2611.34924v2#page=95) · [(F.10)–(F.12), p. 96](https://arxiv.org/pdf/2611.34924v2#page=96)

An explicit low-mode control combines both effects on a single square-summable, boost-weighted cut. Use one low doublet with areas $1,2$ in dimensionless units and a bare Pauli $Z$ insertion. Dress it by real rotations of angles $\theta_k=\lambda\log[k/(k-1)]$ for $2\le k\le N$, keeping $\lambda=\pi/(4\log2)$ fixed. The cumulative angle is $\lambda\log N$. At $N=2^m$ the squared off-diagonal shear is $\sin^2(m\pi/2)$. Higher independent doublets have areas $2+2\log k,\ 3+2\log k$, with a fixed unit flip. At $\eta=2\pi^2$ their contribution to $G(\eta)-G(0)$ through $N$ is $4e^{-5/2}\sum_{k\le N}k^{-2}$, whose increments are exactly a constant times (F.12) at zero lag and $s_b=1$ in the radial sum. The low line adds $4e^{-3/2}\sin^2(m\pi/2)$, so the total has two different dyadic limits. The rotations model a change in an existing transition. They supply a counterexample to inferring convergence from the both-new estimate alone, outside the gravitational equations for those rotations.

## Review boundary and replay

Layer 1 covers finite complex matrices, exact rational sums, the stated Gaussian and linearized packet integrals, and numerical refinement in the specified regimes. A continuum state construction needs joint limits on a common product domain, compatible with the algebraic relations and its norm, positive on every square and normalized on the identity. Pointwise limits of compatible, uniformly bounded states preserve those properties on a dense algebra and extend by continuity. Purity need not pass to that limit. Identifying a compatible pure state and determining which physical observables distinguish two such states remain separate Layer 2 questions. The paper and the v1 Lean results are credited above. Team Astra (GPT-6.2 Astra) authored the present witnesses. Independent specialist review is pending.

~~~sh
PYTHONDONTWRITEBYTECODE=1 python -m pytest -q --noconftest -p no:cacheprovider -W error audits/21-v2-c03-physical-state-extension/
~~~

## Single-edit mutation replay

A second reader selected changes to the implementation without using the test assertions to design them. Each edit ran against a fresh baseline in scratch. Across the five modules, **139 of 139 non-equivalent edits failed a mathematical assertion**: 16 in the overlap operators, 26 in the extension models, 43 in the radiative insertion, 28 in the reflected transitions and 26 in the UV shell. Two symmetry-preserving edits in the insertion module passed as expected and are listed separately.

The first pass exposed blind spots. Taking the adjoint of each block survived tests on real expectations. Three changes to the complex reflected pairing survived a same-packet test because that pairing is real. A signed non-Hermitian word and independent complex superpositions of left preparations now distinguish those operations. The counts cover the substitutions below.

<details>
<summary>Substitutions and failing witnesses, by module</summary>

**overlap.py**

| Change (one per run) | First failing test |
|---|---|
| `reference.H * sourced` → `sourced * reference.H` | `test_chronological_relative_operators_gram_and_gluing` |
| `reference.H * sourced` → `reference.T * sourced` | `test_chronological_relative_operators_gram_and_gluing` |
| `reference.H * sourced` → `sourced.H * reference` | `test_chronological_relative_operators_gram_and_gluing` |
| `u * incoming for u` → `u.H * incoming for u` | `test_chronological_relative_operators_gram_and_gluing` |
| `columns.H * columns` → `columns.T * columns` | `test_chronological_relative_operators_gram_and_gluing` |
| `columns.H * columns` → `(columns.H * columns).T` | `test_chronological_relative_operators_gram_and_gluing` |
| `columns.H * columns` → `columns.H * columns / len(preparations)` | `test_chronological_relative_operators_gram_and_gluing` |
| `1 - sp.exp` → `-sp.exp` | `test_central_boost_and_distinct_coherences_of_one_block_restriction` |
| `4 * spread**2` → `8 * spread**2` | `test_central_boost_and_distinct_coherences_of_one_block_restriction` |
| `-eta**2` → `eta**2` | `test_central_boost_and_distinct_coherences_of_one_block_restriction` |
| `w * (incoming.H` → `w**2 * (incoming.H` | `test_central_boost_and_distinct_coherences_of_one_block_restriction` |
| `zip(weights, blocks` → `zip(reversed(weights), blocks` | `test_central_boost_and_distinct_coherences_of_one_block_restriction` |
| `incoming.H * a * incoming` → `incoming.H * a.H * incoming` | `test_central_boost_and_distinct_coherences_of_one_block_restriction` |
| `x-sp.I*y], [x+sp.I*y` → `x+sp.I*y], [x-sp.I*y` | `test_compatible_positive_overlap_data_can_force_a_mixed_extension` |
| `[[1+z,` → `[[1-z,` | `test_compatible_positive_overlap_data_can_force_a_mixed_extension` |
| `1-z]]) / 2` → `1-z]])` | `test_compatible_positive_overlap_data_can_force_a_mixed_extension` |

**extension.py**

| Change (one per run) | First failing test |
|---|---|
| `8 * sp.pi * newton * hbar` → `4 * sp.pi * newton * hbar` | `test_signed_boost_filter_and_coherent_partition_of_area` |
| `newton * hbar` → `newton / hbar` | `test_signed_boost_filter_and_coherent_partition_of_area` |
| `range(4)` → `range(3)` | `test_signed_boost_filter_and_coherent_partition_of_area` |
| `sp.I**(j * a)` → `sp.I**(-j * a)` | `test_signed_boost_filter_and_coherent_partition_of_area` |
| `sp.I**(-j * frequency)` → `sp.I**(j * frequency)` | `test_signed_boost_filter_and_coherent_partition_of_area` |
| `boost * operator * boost.H` → `boost.H * operator * boost` | `test_signed_boost_filter_and_coherent_partition_of_area` |
| `result / 4` → `result / 2` | `test_signed_boost_filter_and_coherent_partition_of_area` |
| `c, -s * sp.conjugate(phase)` → `c, s * sp.conjugate(phase)` | `test_area_changing_grams_resolve_one_central_weight_and_leave_two_sectors` |
| `sp.conjugate(phase)` → `phase` | `test_area_changing_grams_resolve_one_central_weight_and_leave_two_sectors` |
| `[s * phase, c]` → `[s * sp.conjugate(phase), c]` | `test_area_changing_grams_resolve_one_central_weight_and_leave_two_sectors` |
| `sp.Matrix([[c, -s], [s, c]])` → `sp.Matrix([[c, s], [-s, c]])` | `test_area_changing_grams_resolve_one_central_weight_and_leave_two_sectors` |
| `kronecker_product(radiation, rotation)` → `kronecker_product(rotation, radiation)` | `test_area_changing_grams_resolve_one_central_weight_and_leave_two_sectors` |
| `left.H * final_projection * right` → `right.H * final_projection * left` | `test_area_changing_grams_resolve_one_central_weight_and_leave_two_sectors` |
| `left.H * final_projection * right` → `left.H * right * final_projection` | `test_area_changing_grams_resolve_one_central_weight_and_leave_two_sectors` |
| `left.H * final_projection * right` → `left.H * right` | `test_area_changing_grams_resolve_one_central_weight_and_leave_two_sectors` |
| `op.T, sp.eye(b)` → `op.H, sp.eye(b)` | `test_central_support_intertwiners_and_fixed_clock_compression` |
| `sp.eye(b)) - sp.kronecker_product` → `sp.eye(b)) + sp.kronecker_product` | `test_central_support_intertwiners_and_fixed_clock_compression` |
| `v.reshape(a, b).T` → `v.reshape(b, a)` | `test_central_support_intertwiners_and_fixed_clock_compression` |
| `weight**2 + sp.Abs(coherence)**2` → `weight**2 + 2 * sp.Abs(coherence)**2` | `test_saturation_identifies_a_pure_qubit_on_a_proper_measured_span` |
| `sp.sqrt(weight**2 + sp.Abs(coherence)**2)` → `weight**2 + sp.Abs(coherence)**2` | `test_saturation_identifies_a_pure_qubit_on_a_proper_measured_span` |
| `2 * n)` → `2 * (n + 1))` | `test_strong_cutoff_approximation_and_separated_endpoint_characters` |
| `sp.sqrt(sp.Max(left, right))` → `sp.sqrt(sp.Min(left, right))` | `test_strong_cutoff_approximation_and_separated_endpoint_characters` |
| `sp.Abs(value - common)**2` → `sp.Abs(value + common)**2` | `test_strong_cutoff_approximation_and_separated_endpoint_characters` |
| `share*left + (1-share)*right` → `share*right + (1-share)*left` | `test_strong_cutoff_approximation_and_separated_endpoint_characters` |
| `share*left + (1-share)*right` → `share*left - (1-share)*right` | `test_strong_cutoff_approximation_and_separated_endpoint_characters` |
| `sp.sqrt(sp.Max(left, right))` → `sp.Max(left, right)` | `test_strong_cutoff_approximation_and_separated_endpoint_characters` |

**shells.py**

| Change (one per run) | First failing test |
|---|---|
| `return dh / 2` → `return dh / 4` | `test_transverse_coefficients_flux_and_coincident_frequency` |
| `-expansion * h / 4` → `expansion * h / 4` | `test_transverse_coefficients_flux_and_coincident_frequency` |
| `expansion(upper) * metric_square(upper) - expansion(lower)` → `expansion(upper) * metric_square(upper) + expansion(lower)` | `test_transverse_coefficients_flux_and_coincident_frequency` |
| `expansion(upper) * metric_square(upper)` → `expansion(lower) * metric_square(upper)` | `test_transverse_coefficients_flux_and_coincident_frequency` |
| `return (bulk - endpoints) / 16` → `return (bulk + endpoints) / 16` | `test_transverse_coefficients_flux_and_coincident_frequency` |
| `return (bulk - endpoints) / 16` → `return -endpoints / 16` | `test_transverse_coefficients_flux_and_coincident_frequency` |
| `return (bulk - endpoints) / 16` → `return (bulk - endpoints) / 8` | `test_transverse_coefficients_flux_and_coincident_frequency` |
| `expansion_slope(v) / v - expansion(v) / v**2` → `expansion_slope(v) / v + expansion(v) / v**2` | `test_slow_expansion_transport_and_resonant_control` |
| `expansion_slope(v) / v - expansion(v) / v**2` → `expansion_slope(v) - expansion(v) / v**2` | `test_slow_expansion_transport_and_resonant_control` |
| `upper * remainder) / 4` → `lower * remainder) / 4` | `test_slow_expansion_transport_and_resonant_control` |
| `-expansion(upper) * wave(upper)` → `expansion(upper) * wave(upper)` | `test_slow_expansion_transport_and_resonant_control` |
| `d = abs(lag) ⏎     if d >= n` → `d = lag ⏎     if d >= n` | `test_shell_literal_window_uniform_bound_and_fixed_lag_correction` |
| `if d >= n:` → `if d >= n-1:` | `test_shell_literal_window_uniform_bound_and_fixed_lag_correction` |
| `Fraction(1, k**2)` → `Fraction(1, k)` | `test_shell_literal_window_uniform_bound_and_fixed_lag_correction` |
| `range(n + 1, 2*n + 1)` → `range(n, 2*n)` | `test_shell_literal_window_uniform_bound_and_fixed_lag_correction` |
| `Fraction(1, n + j)` → `Fraction(1, n + j - 1)` | `test_shell_literal_window_uniform_bound_and_fixed_lag_correction` |
| `Fraction(1, 2*n - d + j)` → `Fraction(1, 2*n + j)` | `test_shell_literal_window_uniform_bound_and_fixed_lag_correction` |
| `(lower_edge - upper_edge) / d` → `(upper_edge - lower_edge) / d` | `test_shell_literal_window_uniform_bound_and_fixed_lag_correction` |
| `(lower_edge - upper_edge) / d` → `(lower_edge - upper_edge) / (d+1)` | `test_shell_literal_window_uniform_bound_and_fixed_lag_correction` |
| `return radial / s_b**2` → `return radial / s_b` | `test_shell_literal_window_uniform_bound_and_fixed_lag_correction` |
| `d = abs(lag) ⏎     lower =` → `d = lag ⏎     lower =` | `test_lag_scaling_straddling_pairs_and_angular_multiplicity` |
| `max(1, n + 1 - d)` → `max(1, n - d)` | `test_lag_scaling_straddling_pairs_and_angular_multiplicity` |
| `min(n, 2*n - d)` → `n` | `test_lag_scaling_straddling_pairs_and_angular_multiplicity` |
| `range(lower, upper + 1)` → `range(lower, upper)` | `test_lag_scaling_straddling_pairs_and_angular_multiplicity` |
| `k*(k+d)` → `k*(k+d+1)` | `test_lag_scaling_straddling_pairs_and_angular_multiplicity` |
| `Fraction(0)) / s_b**2` → `Fraction(0)) / s_b` | `test_lag_scaling_straddling_pairs_and_angular_multiplicity` |

**reflection.py**

| Edit | Substitution | First failing test |
|---|---|---|
| R01 | `-s / 2` → `s / 2` | `test_purified_transition_vectors_and_finite_band_reflection_ratio` |
| R02 | `-s / 2` → `-s` | `test_purified_transition_vectors_and_finite_band_reflection_ratio` |
| R03 | `exponent - (s - center)` → `exponent + (s - center)` | `test_purified_transition_vectors_and_finite_band_reflection_ratio` |
| R04 | `(s - center)**2` → `s**2` | `test_purified_transition_vectors_and_finite_band_reflection_ratio` |
| R05 | `(s - center)**2` → `(s + center)**2` | `test_purified_transition_vectors_and_finite_band_reflection_ratio` |
| R06 | `4 * width**2` → `2 * width**2` | `test_purified_transition_vectors_and_finite_band_reflection_ratio` |
| R07 | `4 * width**2` → `4 * width` | `test_purified_transition_vectors_and_finite_band_reflection_ratio` |
| R08 | `return np.exp(exponent)` → `return np.exp(exponent) / np.linalg.norm(np.exp(exponent))` | `test_purified_transition_vectors_and_finite_band_reflection_ratio` |
| R09 | `if width is not None:` → `if width is not None and False:` | `test_purified_transition_vectors_and_finite_band_reflection_ratio` |
| R10 | `(s[:, None] - s[None, :])` → `(s[None, :] - s[:, None])` | `test_purified_transition_vectors_and_finite_band_reflection_ratio` |
| R11 | `(2 * np.pi)` → `np.pi` | `test_purified_transition_vectors_and_finite_band_reflection_ratio` |
| R12 | `s[None, :]) / (2 * np.pi)` → `s[None, :]) * (2 * np.pi)` | `test_purified_transition_vectors_and_finite_band_reflection_ratio` |
| R13 | `shear * weights[None, :]` → `shear * weights[:, None]` | `test_purified_transition_vectors_and_finite_band_reflection_ratio` |
| R14 | `-shear * weights[:, None]` → `-shear * weights[None, :]` | `test_purified_transition_vectors_and_finite_band_reflection_ratio` |
| R15 | `left = -shear` → `left = shear` | `test_purified_transition_vectors_and_finite_band_reflection_ratio` |
| R16 | `left = -shear` → `left = -shear.T` | `test_purified_transition_vectors_and_finite_band_reflection_ratio` |
| R17 | `right = shear` → `right = shear.conj()` | `test_purified_transition_vectors_and_finite_band_reflection_ratio` |
| R18 | `left = -shear * weights[:, None]` → `left = -shear * weights[:, None] * (nu != 0)` | `test_purified_transition_vectors_and_finite_band_reflection_ratio` |
| R19 | `1j * eta * nu` → `-1j * eta * nu` | `test_purified_transition_vectors_and_finite_band_reflection_ratio` |
| R20 | `1j * eta * nu` → `1j * nu` | `test_purified_transition_vectors_and_finite_band_reflection_ratio` |
| R21 | `np.vdot(left, phase * right)` → `np.dot(left.ravel(), (phase * right).ravel())` | `test_purified_transition_vectors_and_finite_band_reflection_ratio` |
| R22 | `np.vdot(left, phase * right)` → `np.vdot(phase * right, left)` | `test_purified_transition_vectors_and_finite_band_reflection_ratio` |
| R23 | `np.vdot(left, phase * right)` → `np.vdot(right, phase * left)` | `test_purified_transition_vectors_and_finite_band_reflection_ratio` |
| R24 | `np.vdot(right, phase * right)` → `np.vdot(right, phase * left)` | `test_purified_transition_vectors_and_finite_band_reflection_ratio` |
| R25 | `np.vdot(right, phase * right)` → `np.vdot(phase * right, right)` | `test_purified_transition_vectors_and_finite_band_reflection_ratio` |
| R26 | `np.vdot(right, phase * right)` → `np.vdot(right, phase * right).real` | `test_purified_transition_vectors_and_finite_band_reflection_ratio` |
| R27 | `np.vdot(left, phase * right)` → `np.vdot(left, phase * right).real` | `test_purified_transition_vectors_and_finite_band_reflection_ratio` |
| R28 | `return nu, left, right` → `return nu, right, left` | `test_purified_transition_vectors_and_finite_band_reflection_ratio` |

**insertion.py**

| Edit | Function | Substitution | First failing test |
|---|---|---|---|
| I01 | linear_source | `mp.exp(gamma)` → `mp.exp(-gamma)` | `test_linearized_shear_and_boosted_smearing_on_two_quadratures` |
| I02 | linear_source | `transform = dilation * (` → `transform = (` | `test_linearized_shear_and_boosted_smearing_on_two_quadratures` |
| I03 | linear_source | `1 - 1j` → `1 + 1j` | `test_linearized_shear_and_boosted_smearing_on_two_quadratures` |
| I04 | linear_source | `ell * frequency * dilation` → `ell * frequency / dilation` | `test_linearized_shear_and_boosted_smearing_on_two_quadratures` |
| I05 | linear_source | `**(-h)` → `**(-h-1)` | `test_linearized_shear_and_boosted_smearing_on_two_quadratures` |
| I06 | linear_source | `-frequency * transform.imag` → `frequency * transform.imag` | `test_linearized_shear_and_boosted_smearing_on_two_quadratures` |
| I07 | linear_source | `frequency * transform.real / 2` → `frequency * transform.real` | `test_linearized_shear_and_boosted_smearing_on_two_quadratures` |
| I08 | linear_source | `-frequency * transform.imag / 2, frequency * transform.real / 2` → `frequency * transform.real / 2, -frequency * transform.imag / 2` | `test_linearized_shear_and_boosted_smearing_on_two_quadratures` |
| I09 | weyl_cross | `a * d - b * c` → `b * c - a * d` | `test_weyl_word_and_gaussian_boost_signed_phases` |
| I10 | weyl_cross | `a * d - b * c` → `a * d + b * c` | `test_weyl_word_and_gaussian_boost_signed_phases` |
| I11 | weyl_cross | `(a * d - b * c) / 2` → `(a * d - b * c)` | `test_weyl_word_and_gaussian_boost_signed_phases` |
| I12 | weyl_cross | `hbar**2 / (4 * q_variance)` → `hbar / (4 * q_variance)` | `test_weyl_word_and_gaussian_boost_signed_phases` |
| I13 | weyl_cross | `4 * q_variance` → `2 * q_variance` | `test_weyl_word_and_gaussian_boost_signed_phases` |
| I14 | weyl_cross | `q_variance * (c - a)**2 + p_variance * (d - b)**2` → `p_variance * (c - a)**2 + q_variance * (d - b)**2` | `test_weyl_word_and_gaussian_boost_signed_phases` |
| I15 | weyl_cross | `(c - a)**2` → `(c + a)**2` | `test_weyl_word_and_gaussian_boost_signed_phases` |
| I16 | weyl_cross | `(d - b)**2` → `(d + b)**2` | `test_weyl_word_and_gaussian_boost_signed_phases` |
| I17 | weyl_cross | `phase - variance / 2` → `phase - variance` | `test_weyl_word_and_gaussian_boost_signed_phases` |
| I18 | corner_characteristic | `1j * eta * s_b` → `-1j * eta * s_b` | `test_weyl_word_and_gaussian_boost_signed_phases` |
| I19 | corner_characteristic | `(2 * mp.pi)` → `mp.pi` | `test_weyl_word_and_gaussian_boost_signed_phases` |
| I20 | corner_characteristic | `8 * boost_width**2` → `4 * boost_width**2` | `test_weyl_word_and_gaussian_boost_signed_phases` |
| I21 | corner_characteristic | `8 * boost_width**2` → `8 / boost_width**2` | `test_weyl_word_and_gaussian_boost_signed_phases` |
| I22 | dilated_wave | `mp.exp(eta)` → `mp.exp(-eta)` | `test_abel_mellin_reflection_branches_and_boost_sign` |
| I23 | dilated_wave | `return dilation *` → `return mp.sqrt(dilation) *` | `test_abel_mellin_reflection_branches_and_boost_sign` |
| I24 | dilated_wave | `mp.sqrt(c * omega)` → `mp.sqrt(c / omega)` | `test_abel_mellin_reflection_branches_and_boost_sign` |
| I25 | dilated_wave | `1 - side * 1j` → `1 + side * 1j` | `test_abel_mellin_reflection_branches_and_boost_sign` |
| I26 | dilated_wave | `ell * dilation * omega` → `ell * omega` | `test_abel_mellin_reflection_branches_and_boost_sign` |
| I27 | mellin_wave | `1 - 1j * nu` → `1 + 1j * nu` | `test_abel_mellin_reflection_branches_and_boost_sign` |
| I28 | mellin_wave | `h - 1 + 1j * nu` → `h + 1j * nu` | `test_abel_mellin_reflection_branches_and_boost_sign` |
| I29 | mellin_wave | `h - 1 + 1j * nu` → `h - 1 - 1j * nu` | `test_abel_mellin_reflection_branches_and_boost_sign` |
| I30 | mellin_wave | `mp.gamma(h)` → `mp.gamma(h-1)` | `test_abel_mellin_reflection_branches_and_boost_sign` |
| I31 | mellin_wave | `(omega1 * ell)**(1j * nu)` → `(omega1 * ell)**(-1j * nu)` | `test_abel_mellin_reflection_branches_and_boost_sign` |
| I32 | mellin_wave | `(omega1 * ell)` → `(ell / omega1)` | `test_abel_mellin_reflection_branches_and_boost_sign` |
| I33 | mellin_wave | `return (side * 1j` → `return (1j` | `test_abel_mellin_reflection_branches_and_boost_sign` |
| I34 | mellin_wave | `(2 * mp.pi)` → `mp.pi` | `test_abel_mellin_reflection_branches_and_boost_sign` |
| I35 | mellin_wave | `mp.exp(side * mp.pi * nu / 2)` → `mp.exp(-side * mp.pi * nu / 2)` | `test_abel_mellin_reflection_branches_and_boost_sign` |
| I36 | mellin_wave | `mp.pi * nu / 2` → `mp.pi * nu` | `test_abel_mellin_reflection_branches_and_boost_sign` |
| I37 | mellin_wave | `phase / ell` → `phase` | `test_abel_mellin_reflection_branches_and_boost_sign` |
| I38 | reflected_overlap | `return t * (` → `return (` | `test_characteristic_and_reflected_overlap_in_three_representations` |
| I39 | reflected_overlap | `ell*dilation*t` → `ell*t` | `test_characteristic_and_reflected_overlap_in_three_representations` |
| I40 | reflected_overlap | `**(-h)` → `**(-h-1)` | `test_characteristic_and_reflected_overlap_in_three_representations` |
| I41 | reflected_overlap | `-c * dilation` → `c * dilation` | `test_characteristic_and_reflected_overlap_in_three_representations` |
| I42 | reflected_overlap | `-c * dilation` → `-c` | `test_characteristic_and_reflected_overlap_in_three_representations` |
| I43 | reflected_overlap | `[0, 1, mp.inf]` → `[0, 1]` | `test_characteristic_and_reflected_overlap_in_three_representations` |

Equivalent controls in the same-packet reflected integral and the squared real displacement:

| Edit | Function | Substitution | Outcome |
|---|---|---|---|
| E1 | reflected_overlap | `mp.exp(eta)` → `mp.exp(-eta)` | `EQUIVALENT` |
| E2 | weyl_cross | `(c - a)**2` → `(a - c)**2` | `EQUIVALENT` |

</details>
