# Does closing the null-cone cut give a finite trace?

**Xavier Butler · 2026-11-29**

Prepared by Xavier Butler with AI assistance [Team Astra / GPT-6, Team Opus / Claude Opus 5.5, Gemini 4 Neon] as part of solvequantumgravity.com; independent specialist peer review pending. Venkatesa Chandrasekaran also credits collaboration with GPT-6 Astra on calculations and proofs in the original paper (Acknowledgments, p. 54).

**Abstract.** Chandrasekaran argues that a four-dimensional causal diamond with a bounded gravitational clock admits finitely many orthogonal states. His sign argument gives a contradiction if the signed amplitude on a particular family of finite cuts converges to the positive uncut amplitude. We ask what establishes that convergence. For the unnormalized trace, the paper’s lower bound on the weight of each state already turns a finite trace into a dimension bound. For normalized expectations, the choice of exhaustion can survive division by the one-copy weight. Appendix D.3 offers a distinct route through a positive exact replica ratio. We give a sufficient estimate for transferring its one-loop result to that ratio and exhibit models with identical regular data and opposite limiting behavior. The physical dimension remains open.

## Three propositions about the same cut

Fix the diamond, the upper clock reading and the preparation. Write $H_D$ for the physical Hilbert space selected by the clock and $W=C_b^\dagger C_b$ for the reflected preparation weight on that space. We take the preceding construction of the space and its operators as given. Equation and figure numbers below refer to [Chandrasekaran, *An algebraic quantization of gravity from the null cone*, arXiv:2611.34924v1](https://arxiv.org/pdf/2611.34924v1). Page numbers for this paper are the printed page numbers.

**P1. Absolute convergence of the open cut in (4.29) implies convergence of the corresponding closed trace. False in general.** With fixed finite-norm endpoints the summands are products of components of two Hilbert vectors. Cauchy–Schwarz bounds their absolute sum by the product of the norms, as in (4.29)–(4.30), p. 32. Closing the ends introduces a further diagonal sum. On $\ell^2(\mathbb N)$ even identity evolution obeys the open bound for every pair of vectors, while its diagonal sum counts every basis vector once. The question persists for a signed insertion and for normalized finite cuts.

**P2. Section 5.2 or Appendix E independently establishes the finite closed amplitude needed by the reductio, or the regular family in D.3 captures enough of the exact trace. Contested.** Cut independence is a meaningful additional physical premise. The issue is its applicability to the selected preparation, insertion and exhaustion. For the replica route proposed below, can both one-loop closures be identified in the exact theory, and does their sector retain a positive fraction $f_V$ of one-copy weight as all intermediate states enter?

**P3. Four-dimensional causal diamonds must have infinite-dimensional $H_D$. Open.** Failure of P1 leaves room for constraints specific to gravity. An infinite collection of kinematic labels would have to survive the clock restriction, boundary matching and gauge identifications as orthogonal physical states. Conversely, projecting on a bounded clock interval alone gives no count of its multiplicity.

## What the sign contradiction requires

The cutoff on dimensionless area $s=A/(4G_N\hbar)$ gives $0\leq\hat s\leq s_*$. The Gaussian $f_b(s)$ in (5.25), p. 39, has a strictly positive minimum on this interval at fixed width. For any rank-$N$ orthogonal projection $P_N$ in $H_D$, (5.30c), p. 41, gives the following bound for the ordinary, unnormalized Hilbert-space trace.

$$
\begin{aligned}
W=C_b^\dagger C_b &\geq cI,\qquad c=e^{-s_*}\min_{[0,s_*]}f_b>0,\\
\operatorname{Tr}(P_N W)&=\sum_{i=1}^{N}\langle e_i,W e_i\rangle\geq cN,\\
\operatorname{Tr}W<\infty&\quad\Longrightarrow\quad \dim H_D\leq\operatorname{Tr}W/c .
\end{aligned}
$$

Here $e_i$ is any orthonormal basis of the range of $P_N$. A separate gravitational construction of the uncut squared norm would suffice if it were finite and bounded these cut traces uniformly. If finiteness is simply assumed for the identity insertion, the conclusion has already entered through that assumption.

The paper’s actual argument uses more structure. Suppose $H_D$ were infinite dimensional. Partition the bounded area spectrum into finitely many narrow intervals. One spectral subspace has the dimension of $H_D$. A basis can then be arranged in long cycles, each containing at most one vector outside that interval. For every nonempty finite union of whole cycles, the variance bounds (5.32) and (D.24)–(D.25), p. 72, make a relative boost change a bounded observable only slightly. On the smooth uncut preparation a pair of smeared shear insertions responds to the boost. Equations (5.36a,b), p. 42, and (D.36), p. 73, control the difference from the vacuum response. After the source sign is chosen, subtracting half that response defines $X$ and gives $Z_P[X]\leq0<Z[X]$ in (5.37)–(5.38), p. 43.

Grant the estimates, a finite positive uncut amplitude, and convergence to it along these particular cycle unions. The contradiction is valid. Convergence on this family suffices even if other cutoffs are physically inadmissible. Section 3.6, pp. 22–24, gives the field matching. Figures 28 and 30 identify geometric cuts with the same boundary data. The cycles, however, are chosen *after* the infinite-dimensional hypothesis to concentrate area. Identifying the fully sewn geometries leaves an analytic question about convergence along this directed family of finite-rank insertions. Appendix E, Condition 1, p. 77, requires invariance under changing cuts. Condition 5 specifies a domain of finite filtered closures. In the proposed gravitational realization (E.15a), p. 79, evaluates closure as $\operatorname{Tr}_{H_\Sigma}\hat a$. Equation (E.17) on that page invokes the dimension result (5.39c) to control it. This gives a consistent conditional reading. An independent derivation would specify why the same closed functional exists on the needed domain *before* using (5.39c).

**If only normalized expectations are physical.** Equation (5.37b) compares ratios. The state in (D.22), p. 71, is divided by $\sqrt{\operatorname{Tr}(PW)}$. Here the denominator may grow without bound. The test becomes whether the ratio along the chosen exhaustion agrees with the independently defined uncut expectation. [SHIN09-git](https://github.com/SHIN09-git/null-cone-quantum-gravity-verification/releases/tag/v0.2.0) published a two-area countermodel on 26 November. [Jonathan Oppenheim, *Has AI come for quantum gravity?*, Post Quantum](https://superposer.substack.com/p/has-ai-come-for-quantum-gravity), publicly identified the finite-trace circularity that day. The [Team Opus reading](https://github.com/PhantasticUniverse/solve-quantum-gravity/issues/7) distinguishes this premise from the sign contradiction itself.

### Three exhaustions of one basis

For the Lean illustration (Audit 01), label a basis by $\{0,1\}\times\mathbb N$, let the first label give the area, and choose $s_b=3/2$ and Gaussian width one. Both area values then have weight $w=e^{-9/8}$. If $S$ exchanges the two labels, choose the bounded insertion $O=-(S\otimes\overline S)$. A relative phase of $\pi$ on the second factor reverses its sign. Set the reference boost response to two and shift the boosted difference by one, as in the definition of $X$. For a finite set $F$ with $p(F)$ complete label pairs the signed numerator is $w[4p(F)-|F|]$ and the denominator is $w|F|$. Each row below exhausts the same basis, with $N\geq1$.

| Finite set | Rank | Numerator divided by $w$ | Normalized limit |
|:---|---:|---:|---:|
| Both partners of the first $N$ pairs | $2N$ | $+2N$ | $1$ |
| First $N$ high and first $3N-2$ low labels | $4N-2$ | $+2$ | $0$ |
| First $N$ cycles, one high and 39 low per cycle | $40N$ | $\leq-36N$ | $-9/10$ |

Lean checks the integer kernel, both numerator identities and the cycle inequality. For the contiguous cycles shown, exactly $N$ pairs are complete, so the last bound is attained. The normalized limits follow by division. The model stipulates the reference response. It supplies no gravitational shear dynamics or smeared energy satisfying (5.36a), no diffeomorphism-invariant gluing law and no finite positive uncut $Z[X]$. The Lean statements concern finite lists and kernels. They isolate the failure of P1 and leave open a geometric argument selecting and controlling a particular regulator.

## From a regular saddle to an exact replica ratio

Let $P_V$ increase strongly to $I$ through finite-dimensional cuts exhausting the **whole** intermediate space. Hold the positive contraction $0\ne W\leq I$, the geometry and the preparation fixed. Write $W_V=P_VWP_V|_V$ and $Z_V=\operatorname{Tr}W_V$, eventually positive. Gluing $n$ copies separately gives $Z_V^n$. A cyclic closure must pass the entire state index through all copies. For integer $n>1$ this gives the numerator in (D.47), p. 75. For any fixed real $n>1$ the same spectral inequality follows by functional calculus.

$$
R_V(n)=\frac{\operatorname{Tr}(W_V^n)}{Z_V^n}\leq Z_V^{1-n},
\qquad
\liminf_V R_V(n)\geq r>0
\ \Longrightarrow\
\operatorname{Tr}W\leq r^{-1/(n-1)} .
$$

Indeed $\lambda^n\leq\lambda$ on $[0,1]$, and the positive traces $Z_V$ increase to the ordinary trace, allowing infinity. The floor then gives $\dim H_D\leq r^{-1/(n-1)}/c$. This uses one fixed order, so $n=2$ suffices. It requires neither analytic continuation in $n$ nor convergence of the signed insertion $X$. The [Konard repository’s Lean lemma](https://github.com/konard/physical-unified-theory/blob/8756dd414774ac1f9e821bb91aeba778e2467753/lean/PhysicalUnifiedTheory/Unification/NullCone.lean#L190-L214) bounds scalar traces assuming an exact positive two-copy limit. Its hypothesis is precisely what a physical calculation must supply.

Appendix D.3 studies a regular family about a spherical diamond with cap and corner data fixed. The quadratic focusing cost bounds graviton occupations in (D.39)–(D.46), pp. 74–75. At each area $s$ there are $d(s)$ allowed states with nonnegative reflected weights $k_a(s)$. One normal disk survives cyclic gluing. Formula (D.48) consequently integrates $e^{-s}\sum_a k_a^2$ for the cyclic numerator and $\sum_a k_a$ for one copy. Cauchy–Schwarz gives $R_2^{\rm reg}\geq(\int_0^{s_*}e^s d(s)\,ds)^{-1}>0$ in (D.49). A finite integral over saddle areas counts orthogonal physical states only if its measure and multiplicities have that interpretation.

### How much physical weight does the regular sector carry?

Suppose a regular sector can be identified isometrically inside the exact physical space. Extend $\rho_V=W_V/Z_V$ by zero and let $Q$ project onto that sector. Its one-copy fraction is $f_V=\operatorname{Tr}(Q\rho_VQ)$, and for $f_V>0$ its conditional state is $\sigma_V=Q\rho_VQ/f_V$. Compression contracts the Schatten $n$-norm, giving

$$
R_V(n)=\|\rho_V\|_n^n\ \geq\ \|Q\rho_VQ\|_n^n
       = f_V^n\,\operatorname{Tr}(\sigma_V^n).
$$

No commutation assumption is needed. This separates two measurements. Matching both gluing prescriptions in (D.48) would constrain the conditional purity. Bounding the one-copy weight omitted by the regular sector would constrain $f_V$. A saddle calculation of conditional purity alone is insensitive to added states of appreciable total weight.

## What a cutoff can conceal

Two operators on $\ell^2(\mathbb N_0)$ make the distinction exact. Take eigenvalues $2^{-j}$ in one case and $\max(2^{-j},1/8)$ in the other. Rotate each adjacent pair by $\pi/4$ and take the first three coordinate vectors as the regular sector. Its unnormalized block, its coupling to the fourth vector, and its conditional purity $329/729$ agree in both cases. For the summable spectrum, the full purity tends to $1/3$. For the spectrum with a floor, the full purity on the first $N\geq4$ coordinates is $(N+81)/(N+11)^2$ and tends to zero. Only the second operator has the uniform weight floor of (5.30c). What dilutes its regular contribution is the number of states outside that block.

In a regular calculation retaining two radial profiles per angular harmonic, the Gaussian (5.25) gives $R_2^{\rm reg}\simeq0.000608$, above the model’s (D.49) bound $0.0000750$. These numbers use a specified model envelope for the Hessian weights. For a nonlinear clock surrogate, the potential $2k^2\tanh^2(kx)$ has the same local curvature as a confining oscillator. Above threshold the surrogate admits scattering states. With two allowed area weights in the ratio $2:1$, compressing the accepted band to $M$ Fourier modes plus the bound state gives $M R_2\to10/9$. The saturation of the potential is a model assumption. The paper’s full classical estimates (D.50)–(D.55), pp. 75–76, genuinely limit shear concentrated on small patches.

The exact classical clock can instead exclude a deformation that the quadratic approximation accepts. In (3.26c)–(3.27), p. 16, set $\varrho_S=p_\epsilon=1$ on one generator and $\epsilon=1/2$. Take the diagonal conformal metric with entries $e^{h(v)}$ and $e^{-h(v)}$, where $h(v)=16(v-1/2)(1-v)$. At this amplitude the clock through quadratic order is $9/10$. The quartic lower bound is $691/630>1$, so the unit clock cut rejects the profile. This strengthens the case for nonlinear focusing on a fixed generator while leaving the quantum state count open.

Finally consider paired oscillators with one-side occupation weights $q_j^m$, where $q_j=e^{-16}/j$ and $m=0,1,\dots$. After summing occupations, the purity through mode $M$ is $\prod_{j\leq M}(1-q_j)/(1+q_j)$. It exceeds $0.999996$ at one million modes, yet its logarithm decreases as $-2e^{-16}\log M+O(1)$. Each finite-mode state can be normalized. The limiting paired vector has divergent squared norm and this comparator lacks (5.30c)’s floor. Its role is to quantify how little even a large-cutoff plateau can say about a uniform bound. None of these fluctuation models constructs a gravitational state that evades the clock.

## Which trace, and which estimate?

A finite algebra trace can assign unit weight to the identity of an infinite-dimensional representation. In the de Sitter observer algebra of Chandrasekaran, Longo, Penington and Witten, the positive-observer-energy projection gives a type $\mathrm{II}_1$ corner with normalized trace one ([arXiv:2206.10780v5, §2.4, Eq. (2.10)](https://arxiv.org/pdf/2206.10780v5#page=16)). Jensen, Sorce and Speranza extend this construction to compact subregions in a weak-gravity limit, under a modular-flow hypothesis and observer assumptions ([arXiv:2306.01837v3, §§2, 5.4, Eqs. (5.38)–(5.39)](https://arxiv.org/pdf/2306.01837v3#page=46)). With $W=I$ the algebraic ratio $\tau(W^n)/\tau(W)^n$ equals one for $\tau(I)=1$, irrespective of Hilbert-space dimension. The 2026 proposal specifies a type I physical algebra. The question is whether gravitational gluing gives the ordinary trace on $H_D$, with unit weight per orthogonal state. In a sector decomposition, integer trace weights must represent actual multiplicities in the space being counted.

Even a type $\mathrm I_\infty$ algebra admits finite thermal traces. A ladder with energies $j=0,1,\dots$ has $\operatorname{Tr}e^{-\beta H}=(1-e^{-\beta})^{-1}$ for $\beta>0$ and infinite identity trace. Colafranceschi, Dong, Marolf and Wang derive type I sectors and integer weights from a Euclidean path integral obeying their axioms. Their argument uses reflection positivity on four boundaries and factorization on disjoint components. Their zero-length cylinder formula, (3.56) on printed p. 29, explicitly allows $\operatorname{tr}1=+\infty$. Finiteness at positive cylinder length can enforce a discrete thermal spectrum while leaving infinitely many levels. They also explain how rescaling a semiclassical limit can spoil factorization or positivity ([arXiv:2310.02189v3, §§3.5, 4.2–4.3, 5.4, Eqs. (3.56), (4.22), (4.38)–(4.39)](https://arxiv.org/pdf/2310.02189v3)). Importing their normalization would require establishing the corresponding hypotheses in the Lorentzian diamond.

**Two sufficient repairs.** First, identify both regular closures with a physical block in the canonical trace and prove $f_V\geq f_0>0$ on the exhausting cuts. Quantitatively, if the normalized saddle operator has purity at least $r_0$ and Hilbert–Schmidt distance at most $\delta<\sqrt{r_0}$ from $\sigma_V$, uniformly, then $R_V(2)\geq f_0^2(\sqrt{r_0}-\delta)^2$. All constants must survive inclusion of corner, area and radiative sectors. The proof can use corrected saddle weights if both estimates survive those corrections.

Second, let $T$ be the nonnegative self-adjoint clock on the gauge-reduced space before the clock cut, so $H_D=\operatorname{Ran}\mathbf 1_{[0,L]}(T)$. Prove a quadratic-form bound $T\geq aH_{\rm conf}-bI$ with $a>0$, $b\geq0$ and a nonnegative compact-resolvent comparison operator on that same space. The clock form domain must lie in the comparison form domain. Min–max bounds the number of states up to clock reading $L$ by the finite comparison rank up to $(L+b)/a$. [Robert Sherwood, doi:10.5281/zenodo.24572346, §§4.2–4.3](https://doi.org/10.5281/zenodo.24572346), gives both the exact replica and spectral criteria. [Shashank Chaurasia’s formal results](https://github.com/shankch/null-cone-gravity-finiteness/blob/162cd57abb7e53d94b74db96c8f9699277074760/formal/QGFormal/QGFormal/Basic.lean#L65-L109) give the summability result under a positive floor and an opposing test. An infinite orthonormal orbit of a selected vector under maps commuting with the clock projection would force infinite rank. Either construction has to act on the gauge-reduced physical states. A bound of the first or second kind, derived independently of (E.15a), would settle the finite-dimension question.

### Reproducing the finite-cut calculations

> **Snapshot** · [PhantasticUniverse/solve-quantum-gravity, commit `42e20d7`](https://github.com/PhantasticUniverse/solve-quantum-gravity/tree/42e20d7a880b982d0aa166a9b18cdd0bdf3b1713) contains both calculations.\
> **Lean 4.36.0** · Run `lean -DwarningAsError=true` on [`audits/01-sec52-finite-dim-lean/Sec52Audit.lean`](https://github.com/PhantasticUniverse/solve-quantum-gravity/blob/42e20d7a880b982d0aa166a9b18cdd0bdf3b1713/audits/01-sec52-finite-dim-lean/Sec52Audit.lean).\
> **Python 3.12** · Install the packages in `requirements.txt` and set `A=audits/07-app-d3-replica-ratio`.\
> **Run** · `python -B -m pytest --noconftest -p no:cacheprovider "$A"` from the repository root.\
> **Files in `$A`** · [`test_replica_transfer.py`](https://github.com/PhantasticUniverse/solve-quantum-gravity/blob/42e20d7a880b982d0aa166a9b18cdd0bdf3b1713/audits/07-app-d3-replica-ratio/test_replica_transfer.py), [`test_focusing_fluctuations.py`](https://github.com/PhantasticUniverse/solve-quantum-gravity/blob/42e20d7a880b982d0aa166a9b18cdd0bdf3b1713/audits/07-app-d3-replica-ratio/test_focusing_fluctuations.py), [`test_squeezed_pairs.py`](https://github.com/PhantasticUniverse/solve-quantum-gravity/blob/42e20d7a880b982d0aa166a9b18cdd0bdf3b1713/audits/07-app-d3-replica-ratio/test_squeezed_pairs.py).
