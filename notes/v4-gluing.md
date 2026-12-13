# How much gluing does the finite-dimension argument need?

**Campaign 001 · 13 December 2026 · Technical note for review**

AI-assisted analysis coordinated by Xavier Butler, solvequantumgravity.com. No independent specialist review has been recorded.

In [§5.4 of Chandrasekaran’s paper, v4](https://arxiv.org/html/2611.34924v4#S5.SS4), the uncut amplitude is positive while every finite union of complete cycles gives a nonpositive sum. Under the paper’s finite-cut estimates, one can sharpen this result. **A uniform lower bound on the signed sums along arbitrarily large cycle cuts would already suffice.** Is there a physical reason to expect such a bound?

## The strongest reading of the gluing argument

Fix the external states and both radiative insertions as in the paper. [Figure 30](https://arxiv.org/html/2611.34924v4#S5.F30) suggests that changing the cut inserts a resolution of the identity. For a fixed preparation on each side, [Eqs. (4.52)–(4.54)](https://arxiv.org/html/2611.34924v4#S4.E52) control the truncation error. Each omitted projection acts on a fixed vector whose tail tends to zero.

One way to make this precise would be to find two fixed finite-norm vectors $u,v$ and a bounded operator $B$ for the chosen insertion $X$. Suppose the two diagrams give

$$
Z_P[X]=\langle Q_P u,B R_P v\rangle,\qquad
Z[X]=\langle u,Bv\rangle,
$$

where $Q_P,R_P$ are orthogonal projections tending strongly to the identity. Then

$$
|Z_P[X]-Z[X]|
\le \|B\|(\|(I-Q_P)u\|\|v\|+\|u\|\|(I-R_P)v\|).
$$

This would justify the inference after [Eq. (5.47)](https://arxiv.org/html/2611.34924v4#S5.E47). The missing step in this reading is to derive the two diagram identities for the same physical boundary data.

## What happens to the paired vectors

Let $W=C_b^\dagger C_b$. Write $c=e^{-s_*}m_{b,\mathscr D}>0$ for the weight floor in [Eq. (5.39c)](https://arxiv.org/html/2611.34924v4#S5.E39). Let $P$ project onto a finite set of basis vectors. Before normalization, the paired state in [Eq. (D.22)](https://arxiv.org/html/2611.34924v4#A4.E22) is

$$
w_P=\sum_{i\in P}C_b|i\rangle\otimes|i^*\rangle,\qquad
\|w_P\|^2=\operatorname{Tr}(PW)\ge c\,\operatorname{rank}P .
$$

Under the ordinary tensor product norm, these vectors cannot be projections of one fixed vector at unbounded rank. A finite ordinary trace would itself bound the dimension, as [Mogni, Proposition 5.1](https://arxiv.org/pdf/2611.40520v1#page=10) observes for the earlier numbering. [Eq. (E.17)](https://arxiv.org/html/2611.34924v4#A5.E17) uses finiteness from §5.4. The question is whether the specific insertion admits a different representation or an independent bound.

## A weaker test on the same cuts

Assume for contradiction that the accepted space has infinite dimension. Keep the preparation and the boost fixed. Choose the source sign so that $\delta=\delta_\eta>0$ as in [Eq. (5.46)](https://arxiv.org/html/2611.34924v4#S5.E46). Set $K=|\eta|\|\widehat{\mathcal O}\|/\pi$.

For $K>0$ choose

$$
0<\Delta s\le \frac{\delta}{4\sqrt{2}K},\qquad
r\ge \frac{32 K^2s_*^2}{c\delta^2}
$$

with integer $r\ge 2$. Partition the bounded area spectrum into finitely many intervals of width at most $\Delta s$. Some interval has a spectral subspace with the same infinite dimension as the whole space. As in [Appendix D.2](https://arxiv.org/html/2611.34924v4#A4.E25), each cycle contains at most one state outside the interval. In [Eq. (5.41)](https://arxiv.org/html/2611.34924v4#S5.E41), the width and the outlying states each contribute at most $\delta^2/32$ to the squared bound. Consequently

$$
|\langle\Delta_\eta\widehat{\mathcal O}\rangle_P|
\le K\sqrt{(\Delta s)^2+s_*^2/(rc)}
\le \delta/4 .
$$

For every nonempty finite union of these cycles, Eq. (5.47) now gives

$$
Z_P[X]\le -\tfrac{\delta}{4}\operatorname{Tr}(PW)
\le -\tfrac{c\delta}{4}\operatorname{rank}P .
$$

This is the uniform-margin mechanism highlighted by [Michael Basala](https://github.com/MBasala/lean_proof_an_algebraic_quantization_of_gravity_from_the_null_cone/blob/8a53ac06c587b2d8dfe75b91751a93554640bbc5/QuantGrav/Diamond/OrderOfExhaustion.lean#L78-L85) and examined in [Audit 24](../audits/24-j02-c07-routes-equivalence-and-v2-gluing/PROOF.md). It gives a specific target. Derive $Z_P[X]\ge -M$ with fixed finite $M$ for arbitrarily large finite unions of these cycles. Every such cut would then have rank at most $4M/(c\delta)$, a contradiction. A bound on the **normalized** expectation allows linear growth of the unnormalized sum and cannot perform this step.

The bound would rule out infinite dimension without identifying a limit. Establishing it from the gravitational dynamics could still be as difficult as proving finite dimension directly.

## A second route through the replica ratio

An alternative is to estimate the two-copy replica ratio in [Eq. (D.47)](https://arxiv.org/html/2611.34924v4#A4.E47) on the same physical cuts. For $W_P=PWP$ and $Z_P=\operatorname{Tr}W_P>0$, the contraction bound $0\le W_P\le I$ implies

$$
R_P(2)=\operatorname{Tr}(W_P^2)/Z_P^2\le 1/Z_P .
$$

A fixed lower bound $R_P(2)\ge q>0$ would force $\operatorname{rank}P\le 1/(cq)$. [Eq. (D.49)](https://arxiv.org/html/2611.34924v4#A4.E49) gives a lower bound for smooth one-loop saddles. Transferring it requires identifying their contribution to the exact physical ratio and controlling the share of weight outside that sector.

## A separate test for the clock

The dimension bound also permits a zero-dimensional space. [Section 7.2](https://arxiv.org/html/2611.34924v4#S7.SS2) describes the stronger problem of proving a dense quantum clock domain. For non-emptiness alone, test the projection below one fixed reading limit.

[Audit 25, Part I](../audits/25-j05-compactness-vs-spectral-escape/PROOF.md) suggests a joint test of claims C06 and C07. Embed the regulated states isometrically in one physical Hilbert space. Suppose their positive clocks dominate $aH-bI$ as forms, with $a>0$ and a common nonnegative operator $H$ of compact resolvent. Every accepted unit vector at reading limit $\ell$ then has weight at most $(\ell+b)/(aL)$ above comparison energy $L>0$.

This gives a finite-dimensional approximation uniform in the regulator. If accepted vectors persist, a subsequence converges in norm to a unit vector. Suppose the limiting clock form on this vector never exceeds the lower limit of the regulated forms along the subsequence. Then its mean reading is at most $\ell$. The spectral theorem then gives a nonzero projection onto $[0,\ell]$. [J05](https://solvequantumgravity.com/external/#junction-J05) also tests when a commutator bound excludes such survival. The physical comparison, persistence and limiting inequality all need justification. Neither argument here decides the dimension of the physical space.

**A useful reply** would identify the fixed vectors in the cut geometry, provide a lower bound for the unnormalized signed sum, or explain a flaw in the cycle estimate. [Send a comment on Q01](mailto:review@solvequantumgravity.com).
