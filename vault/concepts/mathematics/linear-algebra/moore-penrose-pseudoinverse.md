---
title: Moore-Penrose pseudoinverse
type: concept
created: 2026-07-18
updated: 2026-07-18
tags: [linear-algebra, math, theory]
status: mature
sources: ["src:8a3531d263", "src:1fdfe24f55"]
---

# Moore-Penrose pseudoinverse

The [[matrix-inverse|ordinary inverse]] solves

$$
\mathbf{A}\mathbf{x}=\mathbf{b}
$$

only when $\mathbf{A}$ is square and nonsingular. The **Moore-Penrose pseudoinverse**

$$
\mathbf{A}^\dagger
$$

extends the inverse to every rectangular or rank-deficient matrix. For any $\mathbf{A}\in\mathbb{R}^{m\times n}$,

$$
\hat{\mathbf{x}}=\mathbf{A}^\dagger\mathbf{b}
$$

is the unique vector with two nested optimality properties:

1. it minimizes the residual $\lVert\mathbf{A}\mathbf{x}-\mathbf{b}\rVert_2$
2. among all residual-minimizing vectors, it has the smallest $\lVert\mathbf{x}\rVert_2$

Thus one formula covers exact, inconsistent, overdetermined, underdetermined, and rank-deficient systems.

## Definition through the SVD

Let

$$
\mathbf{A}
=\mathbf{U}\boldsymbol{\Sigma}\mathbf{V}^\top
$$

be a [[singular-value-decomposition]]. Construct $\boldsymbol{\Sigma}^\dagger$ by transposing the rectangular diagonal shape and replacing every positive singular value by its reciprocal:

$$
(\boldsymbol{\Sigma}^\dagger)_{ii}
=
\begin{cases}
1/\sigma_i&\sigma_i>0\\
0&\sigma_i=0.
\end{cases}
$$

Then

$$
\mathbf{A}^\dagger
=\mathbf{V}\boldsymbol{\Sigma}^\dagger\mathbf{U}^\top
\in\mathbb{R}^{n\times m}.
$$

Using the compact SVD,

$$
\mathbf{A}^\dagger
=\mathbf{V}_r\boldsymbol{\Sigma}_r^{-1}\mathbf{U}_r^\top
=\sum_{i=1}^r
\frac{1}{\sigma_i}\mathbf{v}_i\mathbf{u}_i^\top.
$$

The solution is therefore

$$
\mathbf{A}^\dagger\mathbf{b}
=\sum_{i=1}^r
\frac{\mathbf{u}_i^\top\mathbf{b}}{\sigma_i}\mathbf{v}_i.
$$

First project $\mathbf{b}$ onto each reachable output direction $\mathbf{u}_i$, undo the stretching by dividing by $\sigma_i$, and return along the matching input direction $\mathbf{v}_i$. Components in the left null space cannot be reached and are discarded.

## Moore-Penrose conditions

The pseudoinverse is the unique matrix satisfying

$$
\mathbf{A}\mathbf{A}^\dagger\mathbf{A}
=\mathbf{A},
$$

$$
\mathbf{A}^\dagger\mathbf{A}\mathbf{A}^\dagger
=\mathbf{A}^\dagger,
$$

$$
(\mathbf{A}\mathbf{A}^\dagger)^\top
=\mathbf{A}\mathbf{A}^\dagger,
$$

and

$$
(\mathbf{A}^\dagger\mathbf{A})^\top
=\mathbf{A}^\dagger\mathbf{A}.
$$

The first two say that applying the map, its pseudoinverse, and the map again reproduces the meaningful action. The last two make the associated projections orthogonal rather than oblique.

If $\mathbf{A}$ is square and invertible, every singular value is positive and

$$
\mathbf{A}^\dagger=\mathbf{A}^{-1}.
$$

## The four projection matrices

The products $\mathbf{A}\mathbf{A}^\dagger$ and $\mathbf{A}^\dagger\mathbf{A}$ are [[orthogonal-projections|orthogonal projectors]]. They are symmetric and idempotent:

$$
\mathbf{A}\mathbf{A}^\dagger
=\mathbf{U}_r\mathbf{U}_r^\top,
$$

$$
\mathbf{A}^\dagger\mathbf{A}
=\mathbf{V}_r\mathbf{V}_r^\top.
$$

They expose the [[fundamental-subspaces|four fundamental subspaces]]:

$$
\begin{array}{c|c}
\text{Projector}&\text{Target subspace}\\ \hline
\mathbf{A}\mathbf{A}^\dagger&C(\mathbf{A})\\
\mathbf{I}_m-\mathbf{A}\mathbf{A}^\dagger&N(\mathbf{A}^\top)\\
\mathbf{A}^\dagger\mathbf{A}&R(\mathbf{A})\\
\mathbf{I}_n-\mathbf{A}^\dagger\mathbf{A}&N(\mathbf{A})
\end{array}
$$

This is the clearest difference from an ordinary inverse. Unless $\mathbf{A}$ has full rank in the relevant space, the products are projections rather than identity matrices.

## Full column rank

Suppose $\mathbf{A}\in\mathbb{R}^{m\times n}$ has rank $n$, so necessarily $m\geq n$. This is the typical tall, overdetermined setting. The Gram matrix $\mathbf{A}^\top\mathbf{A}$ is invertible and

$$
\mathbf{A}^\dagger
=(\mathbf{A}^\top\mathbf{A})^{-1}\mathbf{A}^\top.
$$

It is a left inverse:

$$
\mathbf{A}^\dagger\mathbf{A}=\mathbf{I}_n.
$$

The reverse product

$$
\mathbf{A}\mathbf{A}^\dagger
=\mathbf{A}(\mathbf{A}^\top\mathbf{A})^{-1}\mathbf{A}^\top
$$

is the orthogonal projector onto $C(\mathbf{A})$. Therefore

$$
\hat{\mathbf{x}}
=(\mathbf{A}^\top\mathbf{A})^{-1}\mathbf{A}^\top\mathbf{b}
$$

is the unique [[least-squares]] minimizer. If $\mathbf{b}$ is in the column space, it is the unique exact solution. Otherwise, $\mathbf{A}\hat{\mathbf{x}}$ is the closest reachable vector.

## Full row rank

Suppose $\mathbf{A}\in\mathbb{R}^{m\times n}$ has rank $m$, so necessarily $m\leq n$. This is the typical wide, underdetermined setting. The matrix $\mathbf{A}\mathbf{A}^\top$ is invertible and

$$
\mathbf{A}^\dagger
=\mathbf{A}^\top
(\mathbf{A}\mathbf{A}^\top)^{-1}.
$$

It is a right inverse:

$$
\mathbf{A}\mathbf{A}^\dagger=\mathbf{I}_m.
$$

Every right-hand side has at least one exact solution. The pseudoinverse selects the unique exact solution in the row space:

$$
\hat{\mathbf{x}}
=\mathbf{A}^\top
(\mathbf{A}\mathbf{A}^\top)^{-1}\mathbf{b}.
$$

Every other solution is

$$
\mathbf{x}=\hat{\mathbf{x}}+\mathbf{z},
\qquad
\mathbf{z}\in N(\mathbf{A}).
$$

Since $\hat{\mathbf{x}}\in R(\mathbf{A})$ and $R(\mathbf{A})\perp N(\mathbf{A})$,

$$
\lVert\mathbf{x}\rVert_2^2
=\lVert\hat{\mathbf{x}}\rVert_2^2
+\lVert\mathbf{z}\rVert_2^2.
$$

This proves the minimum-norm property.

:::example A minimum-norm underdetermined solution
The equation

$$
\begin{bmatrix}1&1\end{bmatrix}
\begin{bmatrix}x_1\\x_2\end{bmatrix}
=2
$$

has solutions $(t,2-t)$. Here

$$
\mathbf{A}^\dagger
=\begin{bmatrix}1\\1\end{bmatrix}
\frac{1}{2}
=\begin{bmatrix}1/2\\1/2\end{bmatrix},
$$

so

$$
\hat{\mathbf{x}}
=\mathbf{A}^\dagger(2)
=\begin{bmatrix}1\\1\end{bmatrix}.
$$

This is the point on the solution line closest to the origin.
:::

## General rank

For any matrix and right-hand side, the complete set of least-squares minimizers is

$$
\mathbf{x}
=\mathbf{A}^\dagger\mathbf{b}
+(\mathbf{I}_n-\mathbf{A}^\dagger\mathbf{A})\mathbf{z},
\qquad
\mathbf{z}\in\mathbb{R}^n.
$$

The second term ranges over $N(\mathbf{A})$. The pseudoinverse solution sets that null-space component to zero.

The fitted output and residual are

$$
\hat{\mathbf{b}}
=\mathbf{A}\mathbf{A}^\dagger\mathbf{b},
$$

$$
\mathbf{e}
=(\mathbf{I}_m-\mathbf{A}\mathbf{A}^\dagger)\mathbf{b}.
$$

Thus $\hat{\mathbf{b}}\in C(\mathbf{A})$ and $\mathbf{e}\in N(\mathbf{A}^\top)$, exactly the least-squares orthogonality condition.

If a rank-$r$ matrix has a full-rank factorization

$$
\mathbf{A}=\mathbf{C}\mathbf{R},
$$

where $\mathbf{C}\in\mathbb{R}^{m\times r}$ has full column rank and $\mathbf{R}\in\mathbb{R}^{r\times n}$ has full row rank, then

$$
\mathbf{A}^\dagger
=\mathbf{R}^\dagger\mathbf{C}^\dagger
$$

with

$$
\mathbf{C}^\dagger
=(\mathbf{C}^\top\mathbf{C})^{-1}\mathbf{C}^\top,
$$

$$
\mathbf{R}^\dagger
=\mathbf{R}^\top(\mathbf{R}\mathbf{R}^\top)^{-1}.
$$

The reverse-order formula is valid here because the factors have these specific full-rank properties. It is not true for arbitrary products.

## Useful identities

The pseudoinverse satisfies

$$
(\mathbf{A}^\dagger)^\dagger=\mathbf{A},
$$

$$
(\mathbf{A}^\top)^\dagger
=(\mathbf{A}^\dagger)^\top,
$$

and, for nonzero $c$,

$$
(c\mathbf{A})^\dagger
=\frac{1}{c}\mathbf{A}^\dagger.
$$

Orthogonal factors pass through cleanly:

$$
(\mathbf{Q}_1\mathbf{A}\mathbf{Q}_2)^\dagger
=\mathbf{Q}_2^\top\mathbf{A}^\dagger\mathbf{Q}_1^\top.
$$

In general,

$$
(\mathbf{A}\mathbf{B})^\dagger
\ne
\mathbf{B}^\dagger\mathbf{A}^\dagger.
$$

Additional range or rank conditions are needed.

## Small singular values and regularization

The pseudoinverse distinguishes zero from nonzero singular values exactly. Numerically, a very small positive $\sigma_i$ creates a large $1/\sigma_i$, which can amplify noise:

$$
\mathbf{A}^\dagger\mathbf{b}
=\sum_{i=1}^r
\frac{\mathbf{u}_i^\top\mathbf{b}}{\sigma_i}\mathbf{v}_i.
$$

This is why numerical rank uses a tolerance relative to matrix scale and precision.

Two common regularized alternatives are:

- truncated SVD, which sets reciprocals below a threshold to zero
- ridge regularization, which replaces $1/\sigma_i$ by

$$
\frac{\sigma_i}{\sigma_i^2+\lambda}
$$

The pseudoinverse is the zero-regularization limit:

$$
\mathbf{A}^\dagger
=\lim_{\lambda\downarrow0}
(\mathbf{A}^\top\mathbf{A}+\lambda\mathbf{I})^{-1}
\mathbf{A}^\top.
$$

The limit exists even when the ordinary inverse of $\mathbf{A}^\top\mathbf{A}$ does not.
