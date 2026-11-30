# Spatial topology and null states

Chandrasekaran’s Section 5.4 asks when two different fillings prepare the same physical state; in the Introduction, the paper summarizes Section 5.4 as showing *"that a state prepared on a connected slice can also be represented by an entangled superposition on two disconnected spatial components, realizing the algebraic criterion for ER = EPR derived by [35]"* (McNamara–Wang, `arXiv:2607.01322`). Equation (5.70) uses a finite dimension to force a dependence. Equations (5.71)–(5.74) instead compare a connected filling with independently prepared products. In a finite rational model—an algebraic analogue conditional on C11 that does not formalize the [35] ER = EPR criterion itself—the latter comparison goes both ways: once the product overlaps are fixed, zero squared norm of the projection residual for **every** preparation is equivalent to the full two-state trace gluing law. [Introduction, p. 4](https://arxiv.org/pdf/2611.34924v1#page=4) · [Section 5.4, pp. 49–51](https://arxiv.org/pdf/2611.34924v1#page=49)

## One boundary

For `Gram`, take $m$ columns $v_i$ in $\mathbb Q^d$, with positive-definite Euclidean inner product, Gram matrix $G_{ij}=v_i^T v_j$ and synthesis $Vc=\sum_i c_i v_i$. Lean proves $c^TGc=\|Vc\|^2$ and characterizes its zero set. If $m>d$, eliminate a nonzero coordinate of the first column from all others, recurse in dimension $d-1$, then lift the relation. A zero first column already supplies a relation. The resulting $c\ne0$ satisfies $Vc=Gc=0$. Applied to an arbitrary selection of Gram columns, this bounds every independent selection by $d$. This is the rank statement in (5.70), conditional on C07 supplying the dimension in gravity. [Eq. (5.70), p. 50](https://arxiv.org/pdf/2611.34924v1#page=50)

In a single countable rational coordinate space, the finite-support unit vectors $e_k$ have Kronecker overlaps. For every finite injection of handle labels, evaluating a superposition at the selected coordinates reads back its coefficients. Any nonzero coefficient gives strictly positive Gram norm. These vectors embed in $\ell^2$; Lean needs only the algebraic finite-support model. Handle counts alone cannot force a null relation.

## Two boundaries

`Gluing` uses an abstract space of preparation labels, a symmetric rational pairing, finite linear combinations in that pairing, and orthonormal products $q_{ij}$ for **every** pair of boundary basis labels. The measured coefficients are $A_{ij}=\langle q_{ij},x\rangle$. The matrix calculation starts with the ordinary diagonal trace of a transpose times a matrix and proves $\operatorname{Tr}(A^TB)=\sum_{ij}A_{ij}B_{ij}$. Actual matrix units return the overlaps in (5.72). For $S(A)=\sum_{ij} A_{ij}q_{ij}$, synthesis recovers every entry. With $r_x=x-S(A)$ and $B$ the coefficients of $y$, the algebra gives

$$
\langle r_x,r_y\rangle=\langle x,y\rangle-\operatorname{Tr}(A^T B),
\qquad \langle r_x,S(B)\rangle=0.
$$

The diagonal trace law for $x$ therefore gives (5.73). Conversely, for symmetric real/rational pairings, testing zero residual norm on $x,y,x+y$ recovers every cross overlap by polarization (the complex Hermitian case also tests $x+iy$). Under this law, two labels have null difference exactly when their matrices coincide. Explicit mutually inverse maps identify the quotient by null difference with all rational $d\times d$ matrices as a set-level bijection (linearity and transported inner product are not separately formalized), the finite coefficient version of (5.74). Setting $\alpha=0$ in `extended` gives a machine-checked model of exact trace gluing (`extended_zero_glue`) in which distinct original labels $(A,0)\ne(A,1)$ have zero-norm difference and map to the same quotient class (`extended_zero_distinct_labels_null_diff`). [Eqs. (5.71)–(5.74), p. 50](https://arxiv.org/pdf/2611.34924v1#page=50)

| Premise varied | Computed consequence |
|---|---|
| Trace gluing dropped (excess $\alpha$), all products available | Extend matrices by a rational coordinate with pairing $\operatorname{Tr}(A^TB)+\alpha s t$. This is positive semidefinite for $\alpha\ge0$. Products have last coordinate zero. For $(A,1)$ the residual is orthogonal to every synthesized product combination and has squared norm exactly $\alpha$. |
| Boundary access, exact trace gluing retained | On two levels, the diagonal source algebra contains a nonscalar central projection. From seed $e_0$ on each side, independent products are exactly the multiples of $E_{00}$. The filling represented by $sE_{00}+E_{11}$ has unit residual squared norm after projection. Its squared distance to $aE_{00}$ is $(s-a)^2+1$. With seed $e_0+e_1$ the same algebra reaches every single-boundary column. The seed restriction matters in addition to the center. |

Harlow and Jafferis [26] discuss the two-boundary factorization question in JT gravity. Marolf and Maxfield [74] obtain a minimized residual $Z_\alpha-r$ in a fixed sector of their model. The extra-coordinate example isolates the possibility of a positive excess. Its $\alpha$ denotes an adjustable excess weight, distinct from their sector label. [Harlow–Jafferis](https://arxiv.org/abs/1804.01081) · [Marolf–Maxfield, Eqs. (3.52)–(3.55)](https://arxiv.org/pdf/2002.08950#page=41)

## Fixed-area and thermal pairs

For a rational orthogonal $U$, the coefficient matrix $C=cU$ has both unnormalized marginals $c^2 I$. In the adapted basis $C_{ij}=c\delta_{ij}$, the squared norm is $dc^2$. At $d>0$, $c\ne0$, tracing the opposite cap gives the normalized entries $\delta_{ik}/d$. The logarithmic entropy is the paper’s interpretation of those probabilities. [Fixed-area paragraph, p. 50](https://arxiv.org/pdf/2611.34924v1#page=50)

For the paired levels $0,\ldots,N$, let $0<t<1$ be rational, $Z_N=\sum_{n=0}^N t^{2n}$ and $L_N=\sum_{n=1}^N n t^{2n-1}$. The factor $n$ comes from lowering the matched pair of occupation numbers. Lean proves $Z_N=(1-t^{2(N+1)})/(1-t^2)$ and

$$
0<\frac{t}{1-t^2}-\frac{L_N}{Z_N}
=\frac{(N+1)t^{2N+1}}{(1-t^2)Z_N}
\le \frac{t}{(1-t^2)(1-t)^2(N+1)}.
$$

This gives rational epsilon convergence at each fixed $t$. In the physical notation of Section 5.4 (p. 50), $b=\hbar\beta_R/2$ (half the inverse wall temperature times $\hbar$) and $t=e^{-b\omega}$, so the limiting expression equals $1/[2\sinh(b\omega)]$. The real exponential identification and the choice of paired mode are external inputs. The paper cites Maldacena–Susskind [75] for the geometric example, Hartle–Hawking and Louko–Whiting [76,77] for black-hole thermodynamics, and Moncrief [78] for the perturbation theory. [Eq. (5.75), p. 51](https://arxiv.org/pdf/2611.34924v1#page=51) · [References 74–78, p. 82](https://arxiv.org/pdf/2611.34924v1#page=82)

## Physical scope

The proofs use rational amplitudes, where adjoint is transpose. Physical finite-dimensionality (C07), gravitational Lorentzian trace gluing (C11), completeness of gravitational boundary preparations, and the algebraic ER = EPR criterion of McNamara–Wang [35] remain external to this formalization. Appendix E.3 uses a bounded-energy restriction and a finite-rank approximation to obtain Hilbert–Schmidt control at an AdS boundary. The rational oscillator limit above concerns a single prescribed pair and supplies no such operator estimate. The audit also leaves open the reduced Hamiltonian $H_c$, its dynamical odd-parity quadrupole expansion, and the subsequent shear and focusing calculation (5.76)–(5.77b). [Appendix E.3, pp. 79–80](https://arxiv.org/pdf/2611.34924v1#page=79) · [Section 5.4, p. 51](https://arxiv.org/pdf/2611.34924v1#page=51)
