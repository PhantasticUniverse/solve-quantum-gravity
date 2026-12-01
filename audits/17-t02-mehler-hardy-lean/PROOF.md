# Audit 17 · The squeezed-oscillator threshold and the clock resolvent

There exists a squeezed Gaussian with finite spectral expectations for both oscillators exactly when $s^2u_1u_2<1$. Lean proves this statement for rational coordinates and exact nonnegative series. At and above the threshold, Lean derives collapse of the **entire** common domain from two explicit analytic hypotheses. **T02 remains open** for the unparameterized continuum proofs, including its strict and equality milestones.

Audit 02 supplies the one-mode model and Steps A–C. Team Astra (GPT-6.2 Astra) formalized the reductions here. Chandrasekaran defines the gravitational clock on p. 32, identifies the classical-to-quantum estimate as heuristic in §5.1, footnote 18, p. 37, and states the cutoff-first resolvent limit in Appendix C.2. This suite addresses C06 and retains obstruction G02. [Audit 02 derivation](../02-sec51-clock-bound-hardy/PROOF.md) · [Clock and footnote 14](https://arxiv.org/pdf/2611.34924v1#page=32) · [Eq. (5.16) and footnote 18](https://arxiv.org/pdf/2611.34924v1#page=37) · [Appendix C.2](https://arxiv.org/pdf/2611.34924v1#page=66)

## The open intervals and their endpoint

Use $s=e^{2r}\ge1$, $u_j=\tanh(w_j/2)\in(0,1)$, $E_j=(1+u_j)/(1-u_j)$, and $x=(1+t)/(1-t)>0$ with $t=\tanh\rho$. In the continuum $x=e^{2\rho}$ and $E_j=e^{w_j}$. The two relative tangents are $(s-x)/(s+x)$ and $(sx-1)/(sx+1)$. The inequalities $E_j\lvert\tanh(r\mp\rho)\rvert<1$ are the two absolute-value squeezing conditions in Audit 02. Clearing positive denominators gives

$$
  su_1<x<s/u_1,\qquad u_2/s<x<\frac{1}{s u_2}.
$$

The midpoint between the larger lower endpoint and smaller upper endpoint supplies a rational witness exactly when $s^2u_1u_2<1$. At equality the two closed intervals meet only at $x=su_1$. In the symmetric case, $su=1$ iff $E(s-1)/(s+1)=1$, the coordinate form of $e^w\tanh r=1$. Lean proves the statements for all admissible rational coordinates. Evaluation of the transcendental functions on arbitrary reals belongs to the continuum interpretation. [Interval proofs](SqueezeIntervals.lean)

## From thermal weights to finite expectation

Write $b_n=(2n)!/[4^n(n!)^2]$, $S_N(q)=\sum_{n=0}^N b_n q^n$, and $q=(E\tanh\delta)^2$. The positive factor $e^{w/2}\operatorname{sech}\delta$ in the squeezed number distribution is independent of $n$. The factorial recurrence gives the exact coefficient convolution $\sum_{k=0}^n b_k b_{n-k}=1$, i.e. the square of the **formal** generating series has all coefficients one. Identifying the positive real sum with $1/\sqrt{1-q}$ uses convergence of the Cauchy product. The bounded-prefix criterion itself is unconditional in Lean for every rational $q\ge0$. [Series coefficients](GeneratingSeries.lean) · [Wallis bounds](Wallis.lean) · [Two-expectation equivalence](VerifyAxioms.lean)

| Ratio | Kernel-checked conclusion |
|---|---|
| $0\le q<1$ | Prefixes are bounded by a geometric sum. |
| $q=1$ | $n b_n^2$ increases and $(2n+1)b_n^2$ decreases. Telescoping gives $S_N(1)=(2N+1)b_N$ and $N+1\le S_N(1)^2\le 2N+1$ for every $N\ge0$. |
| $q>1$ | For each $1<r'<q$, eventually $b_{N+k}q^{N+k}\ge b_Nq^N(r')^k$ for every $k\ge0$. |

For critical gains the two oscillator factors cancel term by term at every even spectral index. For $0\le h<1$ the capped tail, measured from the last retained level, is $T_{N,k}=\sum_{j=1}^k b_{N+j}h^j$. Uniformly in $k$, $(2N+3)((1-h)T_{N,k})^2\le h^2$. With the physical even-level cutoff $N=\lfloor\Xi_*/(2w)-1/4\rfloor\ge0$, the cap contributes a bounded extra factor between adjacent energy levels. This gives the square-root order of the critical **trial expectation**, hence an upper bound on the spectral bottom when the variational principle applies. The sharp constant involving $2/\sqrt\pi$ requires the leading Wallis asymptotic beyond these inequalities. [Spectral cancellation and capped-tail estimates](KernelOrdering.lean)

## Two analytic inputs and the limiting reading

In the unitary $e^{-ipq}/\sqrt{2\pi}$ Fourier convention, put $A=su_1/2$, $B=su_2/2$. Then $4AB=s^2u_1u_2$. For $C=\cosh z,S=\sinh z$, the Mehler exponent completes to $C(y-x/C)^2/(2S)+Sx^2/(2C)$. The row and column variances of the weighted kernel are $S/C$ and $SC$. Dividing by the same normalization $S$ gives reciprocal squared masses $1/C,C$, hence a positive mass product of one. Lean checks the polynomial identities and the positive normalization cancellation. The Gaussian integral, operator kernel and Schur test are analytic inputs. [Kernel identities](KernelOrdering.lean)

`HardyAnalyticPackage` has exactly two fields, with all hypotheses local to its theorems.

1. **Mehler decay.** A vector in the first domain has a pointwise Gaussian bound of width $A$ and finite $e^{Aq^2}$-weighted squared mass. The second domain gives the corresponding Fourier-side bounds at $B$. Lean uses all finite sums of rational lower bounds on unit-cell masses, allowing a real integral to be represented without rounding it to a rational.
2. **Hardy classification.** At $4AB\ge1$ the paired pointwise bounds force zero, or at equality allow a Gaussian. The interface requests only one consequence of this classification. A nonzero equality Gaussian’s weighted density supplies the same strictly positive rational lower mass on every positive unit cell. Lean chooses sufficiently many cells to exceed the Mehler bound. Thus equality disappears from the common domain for a reason independent of the strict Hardy branch. The underlying pointwise theorem is Hardy's. Cowling–Price's weighted theorem gives the corresponding direct endpoint argument for the separate Hardy benchmark. Their 1984 SIAM article studies related weighted time–frequency inequalities. [Hardy (1933)](https://doi.org/10.1112/jlms/s1-8.3.227) · [Cowling–Price (1983), p. 444](https://page-one.springer.com/pdf/preview/10.1007/BFb0069174#page=2) · [Cowling–Price (1984)](https://doi.org/10.1137/0515012)

With $D_j=\operatorname{Dom}(e^{H_j/2})$ and $s,u_1,u_2>0$, the resulting statement at or above the product threshold is $\forall\psi,\;\psi\in D_1\cap D_2\iff\psi=0$. Below one, the unconditional interval and series theorems give a common squeeze. Turning its series into a nonzero vector uses the two one-oscillator expansions in `GaussianSpectralRealization`. For general squeezed number states, a polynomial times a subunit geometric tail has bounded prefixes at every fixed polynomial degree. Finite support covers zero relative squeezing. The density lemma uses rational spectral weights, assumes the two overlap bounds, linearity of the common domain and density of finite basis expansions, and proves that the common domain meets every neighborhood. Its use for arbitrary real-valued number-state weights requires extending the scalar bounds to the reals. [Domain proof](HardyReduction.lean) · [Subcritical spectral transfer](SpectralDiagnostics.lean)

Equation (C.13) supplies a **separate** strong-resolvent premise for increasing closed forms. A projection into the closure of the singleton domain vanishes in a space separating points from zero. At each positive fixed $L$, the projected inverse sends zero to zero, so its vacuum overlap tends to zero and the complementary reading tends to one. Taking the outer $L\to\infty$ limit of these inner values gives one. No rate uniform in $L$ is required. Eq. (C.14) itself is the norm/form identity and $Q[\Psi_L]\le L/4$. For $r=L/(L+u)$ Lean checks the scalar identity $(1-r)^2+ur^2/L=1-r$ and the sharp bound $u[L/(L+u)]^2\le L/4$ at every $u\ge0$, with equality exactly when $u=L$. [Composed resolvent theorem](VerifyAxioms.lean) · [Eqs. (C.13)–(C.14) and following sentence, p. 66](https://arxiv.org/pdf/2611.34924v1#page=66)

## Ordered examples and diagnostic limits

Off the origin the squeezed rational quadratic symbols satisfy $0<H_1<H_2$ when $w_2>w_1s^2$. In fact, under $s\ge1,w_1>0$, positivity of the difference in every nonzero phase-space direction is equivalent to this strict inequality. Multiplying by $2s$ exposes the two coefficients $w_2-s^2w_1$ and $s^2w_2-w_1$. The examples below have $E_2>E_1^4$, which translates by monotonicity of the real logarithm to $w_2>4w_1$. [Ordering and rational witnesses](KernelOrdering.lean)

| $s,E_1,E_2$ | Product | Spectral consequence |
|---|---|---|
| $2,9/5,15$ | $1$ | The closed-band width $x=4/7$ gives $t=-3/11$ and both gains one. The unsqueezed second gain is five, so its series has ratio parameter 25. |
| $2,9/5,16$ | $120/119$ | Strict ordering persists while no common open squeezing interval exists. |

For the remaining diagnostics of Audit 02 the analytic obligations are localized as follows.

| Step | Core Lean result | Continuum input |
|---|---|---|
| A2(1) | A bounded sequence of unit trial vectors at increasing cuts yields a unit vector bounded at every fixed cut, given subsequential compactness and closed sublevels. An escaping sequence of discrete basis labels separates pointwise growth from uniform growth. | Finite-rank oscillator tails or the joint position/momentum compactness criterion and the variational principle. |
| A2(3) | For a unit vector with projection masses $a,b$, the overlap inequalities imply $a+b\le1+c$ and the energy bound $\mathrm{cap}(1-c)$, given $c=\lVert PQ\rVert$ and both complementary mass estimates. The sign of $1-1/\alpha$ changes at one. | The continuum concentration eigenvalue and its Fuchs–Slepian asymptotic. The strip $1/2<\alpha<1$ still needs the compactness argument. |
| C1–C2 | $u/(L+u)\le u/L$ at a fixed nonnegative $u$. At $L=y^2$ the capped contribution equals $2/(y+2)$, and adding a tail with a supplied decaying bound still gives zero in the limit. A monotone mass bounds the union of the two high-energy regions by the radial tail $q^2+p^2>2T/(sW)$ for $W\ge\max(w_1,w_2)>0$. | Gaussian phase-space integration and the radial tail estimate needed for dominated convergence. |
| C3 | Partner choices enumerate Wick pairings without duplicates and yield $(2m)!=2^m m!(2m-1)!!$. A sign-reversing product fixes the inverse of an even denominator, forcing odd inverse coefficients to vanish. Finite signed combinations transfer local derivative bounds. Finite rational resolvent terms with an excess denominator power have a uniform fixed-order $O(1/L)$ bound. | Construction of Weyl/Moyal symbols, their derivative bounds and global integrated rates. A fixed-order bound supplies no uniform control over the full series. |

[Cutoff and parity proofs](CutoffDiagnostics.lean) · [Spectral and local coefficient bounds](SpectralDiagnostics.lean) · [Eqs. (C.15a)–(C.16a), p. 66](https://arxiv.org/pdf/2611.34924v1#page=66) · [Eqs. (C.16b–d), p. 67](https://arxiv.org/pdf/2611.34924v1#page=67)

## Replay and remaining work

The registered witnesses are exact theorems in Lean 4.36.0 using core imports. The repository harness builds each module with warnings as errors, replays its compiled declarations with `leanchecker` and checks witness ownership. From this suite, the following independent query prints the kernel axiom dependencies of every registered theorem. The query is supplied via standard input because Route A restricts commands in committed Lean sources.

```sh
lake build
python3 -c 'import json; print("import VerifyAxioms"); print("\n".join("#print axioms " + w["symbol"] for w in json.load(open("audit.json"))["layer1_witnesses"]))' | lake env lean --stdin
```

Discharging `HardyAnalyticPackage` for the actual complex $L^2(\mathbb R)$ oscillator with arbitrary real parameters remains the Route B T02 target. It requires measure theory, Fourier analysis and the Hardy/Phragmén–Lindelöf strict and equality arguments or an equivalent weighted theorem. Instantiating the resolvent application also requires the monotone convergence theorem for closed quadratic forms used in (C.13). Establishing which gravitational modes satisfy the one-mode hypotheses is a separate physical question about Eq. (4.26) and C06. [T02 contract](../../campaigns/001-chandrasekaran-2611.34924/tasks/T02.json)
