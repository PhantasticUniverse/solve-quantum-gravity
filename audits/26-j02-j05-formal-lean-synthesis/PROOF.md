# Audit 26. Formal algebra behind J02 and J05

A finite window, a uniformly bounded positive cut trace and cofinal spectral capture are equivalent under Audit 24's standing hypotheses. Open gluing can still converge at infinite rank. On the J05 side, an energy bound controls leakage, and a separate measurement on the retained space controls how dark an accepted state can be. These results constrain possible models of C06 and C07. Applying them to the gravitational clock requires physical comparison, gluing and brightness estimates on the same states.

## J02. The twenty directed pairs

Each entry names a theorem in the `J02` namespace. Rows give hypotheses and columns give conclusions. A starred entry certifies a failed implication by proving both the hypothesis and the negation of the conclusion on a specified model.

| From / to | F | A01(i) | A01(ii) | A02 | A03 |
|---|---|---|---|---|---|
| F | — | f_to_i | f_to_ii | f_to_a02 | f_not_a03* |
| A01(i) | i_to_f | — | i_to_ii | i_to_a02 | i_not_a03* |
| A01(ii) | ii_not_f* | ii_not_i* | — | ii_not_a02* | ii_not_a03* |
| A02 | a02_to_f | a02_to_i | a02_to_ii | — | a02_not_a03* |
| A03 | a03_to_f | a03_to_i | a03_to_ii | a03_to_a02 | — |

`Model` records the finite-section ranks and four readings on a prefix of complete cycles with an arbitrary finite tail mask. Its standing hypotheses include a strict positive floor on weights, exact-compression moment bounds, a nonzero regular sector, stabilization on identical projections, and the canonical uncut identification when the rank stabilizes. A01(ii) tests convergence to that specified value on **all** finite extensions of a sufficiently large prefix. A02 tests both normalized moment and capture floors on a cofinal family. A03 supplies a lower-bounded nondecreasing eigenvalue ladder escaping to infinity and its min–max comparison at every retained index. The Lean interface starts at those finite-cut consequences of the operator hypotheses. Audit 24 supplies their operator interpretation and explains the extra physical replica identifications.

Two models certify the seven starred cells, as in Audit 24. At threshold one, the clock with levels 0,2,2,… has rank one, weight 1/2 and second moment 1/4. At threshold two its ranks grow without bound, excluding A03. The infinite model groups weights 1 and 1/4 into cycles. Its signed insertion has limit 23/36 and gives −47/512 on the second cycle alone, while its three-cycle trace is 15/4. The theorem `signed_net_error` bounds the error on arbitrary tail masks. The clock with levels 0,2,3,… supplies a positive A03 control. [Audit 24, Part II](../24-j02-c07-routes-equivalence-and-v2-gluing/PROOF.md)

**Identity subtraction.** A positive floor forces the identity trace to escape along the cut net at infinite rank. Subtracting a positive multiple of it sends an eventually upper-bounded insertion to minus infinity. The negative multiple gives the opposite divergence for an eventually lower-bounded insertion. Separately, a cofinal signed margin together with a lower bound on the signed amplitude forces finite rank. The direction of this last bound matters because the margin itself is an upper bound. See `identity_subtraction_precludes_limit`, `identity_trace_escapes`, `identity_subtraction_pos`, `identity_subtraction_neg` and `uniform_margin_forces_finite_rank`.

**Appendix F.3.** The theorem `exterior_markov_sharp` supplies a rational exterior-point sequence with squared error at most $1/(n+1)$. The Markov energy step clears to $4uL\le(u+L)^2$, with equality at $u=L$. Its norm coefficient is 1/2. For the complete estimate, put $x=\ell/L$ and $s=\sqrt{x/(1+x)}$. The squared gain is $s^2(1-s)/(1+s)$. Comparing it with $(5\sqrt5-11)/2$ gives the polynomial inequality in `golden_sharp_envelope`. The gap factors as $4(1+4s-s^2)(s^2+s-1)^2$. Rational coefficient pairs in the basis $1,\sqrt5$ evaluate the optimizer $g=(\sqrt5-1)/2$ and the squared gain $g^5$ exactly. The strict comparison with 1/4 clears to $500<529$. Thus the full norm coefficient is $g^{5/2}$. Sharpness for the closed window is a supremum approached by a spectral point just above the cut. Lean checks the algebraic optimum and Markov step. Audit 24 derives the inequality for the closed spectral window. [Audit 24, Part I.A](../24-j02-c07-routes-equivalence-and-v2-gluing/PROOF.md).

## J05. The sharp escape estimate

`compact_tail_and_floor` sums nonnegative rational spectral contributions for one normalized vector. For the closed cut at $L>E$, $L>0$, the tail has mass $u\le E/L$ and the retained mass is at least $1-E/L>0$. Coordinates with level exactly $L$ stay in the head. Independent of that mass, let $a$ be a lower bound on the signal brightness of the normalized head. A lower bound on the whole head subspace implies the tested condition on the projected vector.

In the real rational coordinates of `spectral_vector_pincer`, an effect is tested by $0\le\langle z,Az\rangle\le\|z\|^2$ for every vector. Compression to the head and tail yields two determinant inequalities for the cross term, one from each outcome. Let $t=u$ or any upper bound on $u$, with $t<a\le1$. Write $x=a(1-t)$, $y=(1-a)t$, and $d=x+y-\varepsilon$. For a measured signal at most $\varepsilon$, Lean proves

$$
d\le0 \quad\text{or}\quad d^2\le4xy .
$$

Since $x>y\ge0$, this is exactly $\varepsilon\ge(\sqrt{x}-\sqrt{y})^2$. Retaining the first disjunct is essential when the measured signal is large. `sharp_escape_of_tail_cap` also proves the bound after replacing the actual leakage by a ceiling, and `compactness_escape_pincer` gives the end-to-end result at $t=E/L$. Real and imaginary parts may be represented by separate real coordinates. The formal matrix statement ranges over rational entries in the chosen spectral basis.

The equality witness uses energies 0 and 2, cut 1, amplitudes $(4,3)/5$ and the bright projector onto $(4,-3)/5$. Its energy is 18/25, actual leakage 9/25, brightness 16/25 and measured signal 49/625. The polynomial equality has $d>0$. Equality here concerns the sharp geometry at actual leakage. The coarser spectral cap $E/L=18/25$ is slack on this state. Compact-resolvent existence, convergence of regulator forms and persistence of physical windows are analytic inputs discussed in [Audit 25, Parts I–II](../25-j05-compactness-vs-spectral-escape/PROOF.md).

## Fibonacci collapse of unsubtracted clocks

`occupied` enumerates all nonempty occupation lists under a budget. A ground mode at the front costs one unit. Raising an existing first mode costs two. The two branches are disjoint, and the singleton ground list accounts for the empty tail. After including the empty tuple once, the resulting totals obey the Fibonacci recurrence with initial values 1 and 2. `occupied_spec`, `tuples_nodup` and `tuple_representation` tie the enumeration to the unique functions on `Fin n`. The count uses inclusive budgets.

| Theorem | Conclusion |
|---|---|
| `oddCount_eq_zero_of_lt` | $N>B$ leaves no tuple, including the vacuum, in the unsubtracted window. |
| `sum_oddCount_eq_fib` | The sum over $0\le N\le B$, including the empty tuple, is $F_{B+2}$. |
| `oddCount_le_fib_sub_one` | Every single positive mode count contributes at most $F_{B+2}-1$. |
| `weighted_tuple_spec`, `weighted_gap`, `weighted_fib_bound`, `weighted_collapse` | For integer weights at least $c\ge1$ on the active modes, weighted tuples inject by identity into the unweighted list at $B=\lfloor\Lambda/c\rfloor$. The positive-mode bound and the empty-window cutoff follow. |

At fixed budget and gap, every cutoff beyond the threshold is already empty. This is the finite-count mechanism for C06 collapse. It applies to unsubtracted energies $\nu_k(2n_k+1)$. Subtracting the zero-point contribution changes the counting problem. [Audit 27, §I.6](../27-j05-exact-clock-jensen-minorant-and-two-cone-bessel/PROOF.md)

## Two functional-analysis obstructions

**Diagonal summability.** Take the paired sequence $+1/k,-1/k$, starting at $k=1$. The even prefixes cancel and the odd remainder tends to zero. A telescoping envelope $1/k^2\le2(1/k-1/(k+1))$ gives a uniform bound of four on the sum of squared entries. Absolute prefixes at $2^m$ exceed or equal $1+m/2$. The dyadic block permutation puts the positive entries of each block first. Every block ends at zero and reaches at least 1/2 in its interior. `conditional_sum_zero`, `hilbert_schmidt_prefix`, `absolute_sums_unbounded` and `grouped_prefixes_have_no_limit` certify these statements, including the epsilon and unboundedness quantifiers. This diagonal example isolates the failure of absolute spectral summability in the A01/A04/G01 setting. The full MathOverflow question asks about realizing a conditional diagonal trace by *some* eigenvalue ordering.

**Trace equality.** The code multiplies Gaussian-integer matrices and computes both complex traces. It proves they are real and twice their difference is the sum of squared moduli of the entries of $[A,B^2]$. For Hermitian $2\times2$ matrices, $[A,B^2]=(\operatorname{Tr}B)[A,B]$. Under the trace/determinant PSD test, a trace-zero $B$ is zero. This yields `alt_trace_le` and `alt_equality_iff`, with arbitrary Hermitian $A$ and PSD $B$ for the biconditional. A noncommuting PSD pair gives traces four and eight. Replacing $B$ by the sign-indefinite Pauli $\sigma_z$ allows equality without commutation. The proof covers the two-dimensional $r=2$ specialization relevant to Appendix D.3.

## Commutators and domains

`WW.inner` is conjugate-linear in its first argument on `Fin n → CQ`. For self-adjoint $A,B$, the two inner products in the commutator expectation are conjugate. Its real part vanishes identically and its imaginary part equals twice the imaginary part of $\langle A\psi,B\psi\rangle$. A nonnegative norm quadratic gives the squared Cauchy–Schwarz bound. Evaluating it at both signs gives the sum-of-squares bound on the absolute imaginary part. Pauli $X,Y$ on spin up give imaginary part 2 with both squared norms one. These are uncentered vector inequalities. Centered observables recover the corresponding variance bound. [Robertson (1929)](https://doi.org/10.1103/PhysRev.34.163)

For arbitrary square matrices over rational complex pairs, summing the diagonal in the two orders proves `trace_commutator_zero`. A scalar identity has trace $n\alpha$, so a scalar commutator is zero for $n\ge1$. In the abstract norm argument, the Leibniz identity gives $[x,y^{k+1}]=(k+1)\alpha y^k$. Under a nonzero scalar hypothesis, the unshortened inequality proves $\|y^k\|>0$ by induction from the positive norm of the unit. Only then can this factor be cancelled. The resulting uniform upper bound on $(k+1)|\alpha|$ contradicts Archimedean growth. For norm values in an abstract Archimedean ordered ring, `unit_commutator_impossible` proves the unit obstruction. Multiplication by the central scalar’s inverse reduces any invertible central commutator to this case. This covers a nonzero scalar $i\hbar I$ when the usual operator-norm laws are supplied. The rational absolute-value norm instantiates both interfaces. On finite-support polynomial coefficients, `polynomial_commutator` instead computes $[D,X]p=p$ at every coefficient, with a nonzero check on the constant polynomial. This explains why the choice between bounded algebra elements and operators on a common polynomial domain changes the consistency of a nonzero canonical commutation relation. [Wintner (1947)](https://doi.org/10.1103/PhysRev.71.738.2) · [Wielandt](https://doi.org/10.1515/9783110873825-010)

## Sources and provenance

| Source | Material used and credit |
|---|---|
| Campaign 001, Audits [24](../24-j02-c07-routes-equivalence-and-v2-gluing/PROOF.md), [25](../25-j05-compactness-vs-spectral-escape/PROOF.md) and [27](../27-j05-exact-clock-jensen-minorant-and-two-cone-bessel/PROOF.md) | Standing hypotheses, separators and F.3 comparison, two-subspace escape problem, and finite-mode collapse interpretation, respectively. The F.16 Markov estimate is due to Chandrasekaran. [v2, Appendix F.3](https://arxiv.org/pdf/2611.34924v2#page=96) |
| Sascha, “Lidskii's theorem for non trace-class operators” and @unbowedgod | MathOverflow problem statement under CC BY-SA 4.0. The Left to Solve contribution is credited under its repository's Apache-2.0 license. This audit gives its own paired-diagonal construction. [Question](https://mathoverflow.net/q/375301) · [PR 132943](https://github.com/lefttosolve2/open-math-agents/pull/132943) |
| MarcO, “Equality condition for Araki–Lieb–Thirring inequality” and @Genbox | MathOverflow problem statement under CC BY-SA 4.0. The Left to Solve contribution is credited under Apache-2.0. This audit derives the two-dimensional equality criterion from explicit matrix products. [Question](https://mathoverflow.net/q/323234) · [PR 27034](https://github.com/lefttosolve2/open-math-agents/pull/27034) |
| D. Bhattacharjee, *Quantization of the Polarized Null Sector of Four-Dimensional Gravity* | Theorem B, §8 and the `AreaLaw` theorem inventory motivate the unsubtracted Fibonacci count. The MIT project’s `Oscillator` formulation motivates checking bounded canonical commutators. [Author’s theorem inventory](https://github.com/anaxia-research/Quant-Grav/blob/5ef28c36bc9773e9ef00532af95456f632016620/README.md) |
| Team Astra, Audit 26 | Independently written Lean statements, constructions, proofs and witnesses under the repository MIT license. The real-part diagnostic attributed to the ecosystem sweep was derived from self-adjointness alone. The sweep’s attribution to `OneDayOneApp/null-cone-gravity-lean` serves only to identify the motivating question. Its unlicensed source was neither opened nor used. [Repository license](../../LICENSE) |

## Kernel inventory

| Module | Authored public theorems |
|---|---:|
| `J02Lattice` | 37 |
| `J05Pincer` | 11 |
| `FibonacciCollapse` | 14 |
| `ObstructionBlueprints` | 18 |
| `CommutatorAndWielandtWintner` | 16 |
| **Total** | **96** |

The stdin report lists four theorems with no axiom dependencies, three using `propext` and `Quot.sound`, and 89 using those two plus `Classical.choice`. The isolated kernel gate found zero custom axioms across all package declarations, including helpers.

## Replay

Use the Lean toolchain named in `lean-toolchain`. The five mathematical libraries import only Lean core. From this directory, run

```sh
lake build
awk '/^import / || /^#print axioms /' VerifyAxioms.lean | lake env lean --stdin
```

`VerifyAxioms.lean` imports the five modules and carries one query per public theorem. Audit 17 and the repository policy reserve diagnostic commands for stdin. From the repository root, the independent verification entry points are

```sh
PYTHONDONTWRITEBYTECODE=1 python3 scripts/check_lean_policy.py
PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_claims.py
PYTHONDONTWRITEBYTECODE=1 ./scripts/run_all_audits.sh --metadata-only
```

The policy rebuilds each package, inspects its compiled environment in isolation and replays every module with the pinned `leanchecker`. Independent scientific review is pending.
