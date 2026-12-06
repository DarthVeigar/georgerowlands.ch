---
title: Matrix norms
type: concept
created: 2026-07-18
updated: 2026-07-18
tags: [linear-algebra, math, optimization]
status: mature
sources: ["src:3f641a5d5a", "src:1fdfe24f55"]
---

# Matrix norms

A **matrix norm** measures the size of a matrix, but different norms answer different questions. For $\mathbf{A}\in\mathbb{R}^{m\times n}$:

- the **spectral norm** measures the greatest Euclidean stretching
- the **Frobenius norm** measures the root-sum-square of all entries or singular values
- the **nuclear norm** measures the sum of singular values and promotes low-rank structure

These are distinct from [[matrix-rank]]. Rank counts how many singular directions are nonzero, while norms measure the sizes of those directions.

![The same singular values determine three norms and rank through a maximum, root-sum-square, sum, and nonzero count.|760](../../../assets/matrix-norms/singular-value-lenses.svg)

## Norm requirements

A function $\lVert\cdot\rVert$ is a matrix norm when it satisfies

$$
\lVert\mathbf{A}\rVert\geq0,
\qquad
\lVert\mathbf{A}\rVert=0
\Longleftrightarrow
\mathbf{A}=\mathbf{0},
$$

$$
\lVert c\mathbf{A}\rVert
=|c|\lVert\mathbf{A}\rVert,
$$

and

$$
\lVert\mathbf{A}+\mathbf{B}\rVert
\leq
\lVert\mathbf{A}\rVert+\lVert\mathbf{B}\rVert.
$$

Submultiplicative norms also satisfy

$$
\lVert\mathbf{A}\mathbf{B}\rVert
\leq
\lVert\mathbf{A}\rVert\lVert\mathbf{B}\rVert.
$$

The spectral and Frobenius norms are submultiplicative. The nuclear norm obeys useful mixed inequalities such as

$$
\lVert\mathbf{A}\mathbf{B}\rVert_*
\leq
\lVert\mathbf{A}\rVert_2\lVert\mathbf{B}\rVert_*.
$$

## Induced norms

Given a vector norm, the associated **induced**, or **operator**, matrix norm is

$$
\lVert\mathbf{A}\rVert
=\max_{\mathbf{x}\ne\mathbf{0}}
\frac{\lVert\mathbf{A}\mathbf{x}\rVert}
{\lVert\mathbf{x}\rVert}.
$$

It measures the largest factor by which $\mathbf{A}$ can stretch a vector in that norm.

For the vector 1-norm,

$$
\lVert\mathbf{A}\rVert_1
=\max_j\sum_i|a_{ij}|,
$$

the maximum absolute column sum. For the vector infinity norm,

$$
\lVert\mathbf{A}\rVert_\infty
=\max_i\sum_j|a_{ij}|,
$$

the maximum absolute row sum.

## Spectral norm

The induced Euclidean norm is the **spectral norm**:

$$
\lVert\mathbf{A}\rVert_2
=\max_{\lVert\mathbf{x}\rVert_2=1}
\lVert\mathbf{A}\mathbf{x}\rVert_2.
$$

Using the [[singular-value-decomposition]],

$$
\lVert\mathbf{A}\rVert_2=\sigma_1.
$$

The maximizing input is a leading right singular vector $\mathbf{v}_1$, and

$$
\mathbf{A}\mathbf{v}_1
=\sigma_1\mathbf{u}_1.
$$

Equivalently,

$$
\lVert\mathbf{A}\rVert_2
=\sqrt{\lambda_{\max}(\mathbf{A}^\top\mathbf{A})}.
$$

For a real symmetric matrix,

$$
\lVert\mathbf{A}\rVert_2
=\max_i|\lambda_i|.
$$

The absolute value matters. A large negative eigenvalue produces just as much stretching as a positive one.

The spectral norm is unitarily invariant:

$$
\lVert\mathbf{U}\mathbf{A}\mathbf{V}^\top\rVert_2
=\lVert\mathbf{A}\rVert_2
$$

for orthogonal $\mathbf{U}$ and $\mathbf{V}$. Rotating input or output coordinates does not change the maximum stretching.

## Frobenius norm

The **Frobenius norm** is the Euclidean norm of all entries:

$$
\lVert\mathbf{A}\rVert_F
=\sqrt{\sum_{i=1}^m\sum_{j=1}^n a_{ij}^2}.
$$

It can also be written as

$$
\lVert\mathbf{A}\rVert_F
=\sqrt{\operatorname{tr}(\mathbf{A}^\top\mathbf{A})}
=\sqrt{\sum_{i=1}^r\sigma_i^2}.
$$

Unlike the spectral norm, it is not induced by a vector norm on the input and output spaces. It measures total squared energy across every singular direction rather than the worst direction.

It is also unitarily invariant:

$$
\lVert\mathbf{U}\mathbf{A}\mathbf{V}^\top\rVert_F
=\lVert\mathbf{A}\rVert_F.
$$

The Frobenius inner product

$$
\langle\mathbf{A},\mathbf{B}\rangle_F
=\operatorname{tr}(\mathbf{A}^\top\mathbf{B})
$$

induces this norm and treats matrices as vectors of entries.

## Nuclear norm

The **nuclear norm**, also called the trace norm, is

$$
\lVert\mathbf{A}\rVert_*
=\sum_{i=1}^r\sigma_i.
$$

It measures the total strength of all singular components. The name *trace norm* does not mean $\operatorname{tr}(\mathbf{A})$ for a general matrix. It is

$$
\operatorname{tr}\sqrt{\mathbf{A}^\top\mathbf{A}}.
$$

For a positive-semidefinite square matrix, singular values equal eigenvalues, so

$$
\lVert\mathbf{A}\rVert_*
=\operatorname{tr}(\mathbf{A}).
$$

The nuclear norm is dual to the spectral norm:

$$
\lVert\mathbf{A}\rVert_*
=\max_{\lVert\mathbf{B}\rVert_2\leq1}
\langle\mathbf{A},\mathbf{B}\rangle_F,
$$

and

$$
\lVert\mathbf{A}\rVert_2
=\max_{\lVert\mathbf{B}\rVert_*\leq1}
\langle\mathbf{A},\mathbf{B}\rangle_F.
$$

This worst-case pairing explains why spectral-norm constraints and nuclear-norm penalties naturally appear together.

## Atomic norms and rank-one atoms

An **atomic norm** is a general construction, not one specific matrix formula. Given a centrally symmetric set of atoms $\mathcal{A}$ whose span covers the space, define

$$
\lVert\mathbf{X}\rVert_{\mathcal{A}}
=\inf\left\{
\sum_k c_k
\mathrel{\Big|}
\mathbf{X}=\sum_k c_k\mathbf{A}_k,
\ c_k\geq0,
\ \mathbf{A}_k\in\mathcal{A}
\right\}.
$$

Choose the matrix atoms

$$
\mathcal{A}
=\left\{
\mathbf{u}\mathbf{v}^\top
\mathrel{\Big|}
\lVert\mathbf{u}\rVert_2=1,
\ \lVert\mathbf{v}\rVert_2=1
\right\}
$$

together with their negatives. These are unit spectral-norm rank-one matrices. The resulting atomic norm is exactly the nuclear norm:

$$
\lVert\mathbf{A}\rVert_{\mathcal{A}}
=\lVert\mathbf{A}\rVert_*.
$$

The compact SVD gives one atomic decomposition:

$$
\mathbf{A}
=\sum_{i=1}^r\sigma_i
\mathbf{u}_i\mathbf{v}_i^\top,
$$

whose coefficient sum is $\sum_i\sigma_i$.

Other atom sets produce other atomic norms. For example, signed coordinate vectors produce the vector 1-norm. It is therefore precise to say that the nuclear norm is **the atomic norm generated by unit rank-one matrices**, not that every atomic norm is a nuclear norm.

## Rank, nuclear norm, and convex relaxation

The same SVD shows two parallel quantities:

$$
\operatorname{rank}(\mathbf{A})
=\sum_i\mathbf{1}[\sigma_i>0],
$$

$$
\lVert\mathbf{A}\rVert_*
=\sum_i\sigma_i.
$$

Rank charges one unit for every active singular direction, regardless of size. The nuclear norm charges in proportion to magnitude. Rank is nonconvex and discontinuous, while the nuclear norm is convex.

On the spectral-norm unit ball

$$
\{\mathbf{A}:\lVert\mathbf{A}\rVert_2\leq1\},
$$

the nuclear norm is the convex envelope of rank. This makes it a principled convex surrogate in problems such as matrix completion:

$$
\operatorname*{minimize}_{\mathbf{X}}
\lVert\mathbf{X}\rVert_*
\quad\text{subject to observed-entry constraints}.
$$

Nuclear-norm regularization encourages low rank, but it does not guarantee a particular rank without assumptions on the data and measurement process. It also shrinks singular values, which introduces bias just as an 1-norm penalty shrinks scalar coefficients.

## Inequalities controlled by rank

Let $r=\operatorname{rank}(\mathbf{A})$. Since the norms are the infinity, 2, and 1 norms of the nonzero singular-value vector,

$$
\lVert\mathbf{A}\rVert_2
\leq
\lVert\mathbf{A}\rVert_F
\leq
\lVert\mathbf{A}\rVert_*.
$$

Cauchy-Schwarz gives the rank-dependent bounds

$$
\lVert\mathbf{A}\rVert_F
\leq
\sqrt{r}\lVert\mathbf{A}\rVert_2,
$$

and

$$
\lVert\mathbf{A}\rVert_*
\leq
\sqrt{r}\lVert\mathbf{A}\rVert_F
\leq
r\lVert\mathbf{A}\rVert_2.
$$

Together,

$$
\lVert\mathbf{A}\rVert_2
\leq
\lVert\mathbf{A}\rVert_F
\leq
\lVert\mathbf{A}\rVert_*
\leq
\sqrt{r}\lVert\mathbf{A}\rVert_F
\leq
r\lVert\mathbf{A}\rVert_2.
$$

For rank one, all three norms are equal to the single positive singular value. The gaps grow when energy is spread over many singular directions.

## Stable rank

The **stable rank** is

$$
\operatorname{srank}(\mathbf{A})
=\frac{\lVert\mathbf{A}\rVert_F^2}
{\lVert\mathbf{A}\rVert_2^2}
=\frac{\sum_i\sigma_i^2}{\sigma_1^2}
$$

for $\mathbf{A}\ne\mathbf{0}$. It satisfies

$$
1\leq\operatorname{srank}(\mathbf{A})
\leq\operatorname{rank}(\mathbf{A}).
$$

Unlike ordinary rank, stable rank changes continuously under small perturbations. A matrix can have full algebraic rank because of many tiny singular values while having a small stable rank because most energy lies in a few dominant directions.

Stable rank is not a norm and need not be an integer. It is an effective-dimension summary.

## Schatten norms

The spectral, Frobenius, and nuclear norms belong to one family. For $p\geq1$, the **Schatten $p$-norm** is the vector $p$-norm of the singular values:

$$
\lVert\mathbf{A}\rVert_{S_p}
=\left(\sum_i\sigma_i^p\right)^{1/p}.
$$

Special cases are

$$
\lVert\mathbf{A}\rVert_{S_1}=\lVert\mathbf{A}\rVert_*,
\qquad
\lVert\mathbf{A}\rVert_{S_2}=\lVert\mathbf{A}\rVert_F,
\qquad
\lVert\mathbf{A}\rVert_{S_\infty}=\lVert\mathbf{A}\rVert_2.
$$

The rank is analogous to counting nonzero singular values, sometimes informally called the Schatten 0 quantity, but it is not a norm.

## Approximation and regularization

For the best rank-$k$ approximation $\mathbf{A}_k$,

$$
\lVert\mathbf{A}-\mathbf{A}_k\rVert_2
=\sigma_{k+1},
$$

$$
\lVert\mathbf{A}-\mathbf{A}_k\rVert_F
=\sqrt{\sum_{i>k}\sigma_i^2},
$$

and

$$
\lVert\mathbf{A}-\mathbf{A}_k\rVert_*
=\sum_{i>k}\sigma_i.
$$

Each norm emphasizes a different error notion: the worst lost direction, total squared energy, or total lost singular mass.
