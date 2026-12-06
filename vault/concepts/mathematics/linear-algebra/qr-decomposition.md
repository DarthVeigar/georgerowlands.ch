---
title: QR decomposition
type: concept
created: 2026-07-18
updated: 2026-07-18
tags: [linear-algebra, math, theory]
status: mature
sources: ["src:a4cd605045"]
---

# QR decomposition

The **QR decomposition** rewrites a matrix as

$$
\mathbf{A}=\mathbf{Q}\mathbf{R},
$$

where $\mathbf{Q}$ has [[orthogonality|orthonormal]] columns and $\mathbf{R}$ is upper triangular. It separates the subspace spanned by the columns from the coordinates needed to reconstruct the original columns.

For $\mathbf{A}\in\mathbb{R}^{m\times n}$ with $m\geq n$ and full column rank, the reduced factorization has shapes

$$
\mathbf{Q}\in\mathbb{R}^{m\times n},
\qquad
\mathbf{R}\in\mathbb{R}^{n\times n},
$$

with

$$
\mathbf{Q}^\top\mathbf{Q}=\mathbf{I}_n.
$$

The columns of $\mathbf{Q}$ form an orthonormal basis for $C(\mathbf{A})$. Since $\mathbf{R}$ is invertible in the full-column-rank case,

$$
C(\mathbf{A})=C(\mathbf{Q}),
\qquad
N(\mathbf{A})=N(\mathbf{R})=\{\mathbf{0}\}.
$$

## Gram-Schmidt process

The Gram-Schmidt process constructs $\mathbf{Q}$ from the independent columns

$$
\mathbf{A}
=\begin{bmatrix}\mathbf{a}_1&\cdots&\mathbf{a}_n\end{bmatrix}.
$$

Keep the part of each new column that is orthogonal to the directions already found, then normalize it.

For the first column,

$$
\mathbf{u}_1=\mathbf{a}_1,
\qquad
\mathbf{q}_1=\frac{\mathbf{u}_1}{\lVert\mathbf{u}_1\rVert_2}.
$$

For $k=2,\ldots,n$,

$$
\mathbf{u}_k
=\mathbf{a}_k
-\sum_{j=1}^{k-1}
(\mathbf{q}_j^\top\mathbf{a}_k)\mathbf{q}_j,
\qquad
\mathbf{q}_k
=\frac{\mathbf{u}_k}{\lVert\mathbf{u}_k\rVert_2}.
$$

The subtraction removes the [[orthogonal-projections|projection]] of $\mathbf{a}_k$ onto the span of the preceding $\mathbf{q}_j$. Full column rank ensures $\mathbf{u}_k\ne\mathbf{0}$ at every step.

![In two dimensions, Gram-Schmidt removes the component of the second vector along the first.|500](../../../assets/qr-decomposition/gram-schmidt-2d.png)

![The same projection-and-normalization process builds an orthonormal basis in three dimensions.|500](../../../assets/qr-decomposition/gram-schmidt-3d.gif)

:::example Two columns
Let

$$
\mathbf{A}
=\begin{bmatrix}
1&1\\
1&0\\
0&1
\end{bmatrix}.
$$

The first direction is

$$
\mathbf{q}_1
=\frac{1}{\sqrt2}\begin{bmatrix}1\\1\\0\end{bmatrix}.
$$

Remove its component from the second column:

$$
\begin{aligned}
\mathbf{u}_2
&=\begin{bmatrix}1\\0\\1\end{bmatrix}
-(\mathbf{q}_1^\top\mathbf{a}_2)\mathbf{q}_1\\
&=\begin{bmatrix}1/2\\-1/2\\1\end{bmatrix},
\end{aligned}
$$

whose norm is $\sqrt{3/2}$. Hence

$$
\mathbf{q}_2
=\frac{1}{\sqrt6}\begin{bmatrix}1\\-1\\2\end{bmatrix}.
$$
:::

## Where the triangular factor comes from

Each original column is a combination of the orthonormal directions available by that step:

$$
\mathbf{a}_k
=r_{1k}\mathbf{q}_1+\cdots+r_{kk}\mathbf{q}_k,
$$

with

$$
r_{jk}=\mathbf{q}_j^\top\mathbf{a}_k
\quad(j<k),
\qquad
r_{kk}=\lVert\mathbf{u}_k\rVert_2.
$$

No later direction $\mathbf{q}_i$ with $i>k$ is needed to reconstruct $\mathbf{a}_k$. Therefore $r_{ik}=0$ below the diagonal, where $i>k$:

$$
\mathbf{R}
=\begin{bmatrix}
r_{11}&r_{12}&\cdots&r_{1n}\\
0&r_{22}&\cdots&r_{2n}\\
\vdots&\ddots&\ddots&\vdots\\
0&\cdots&0&r_{nn}
\end{bmatrix}.
$$

Since $\mathbf{Q}^\top\mathbf{Q}=\mathbf{I}$,

$$
\mathbf{R}=\mathbf{Q}^\top\mathbf{A}.
$$

The diagonal entries are nonzero for independent columns, so $\mathbf{R}$ is invertible. Choosing every $r_{kk}>0$ makes the reduced QR factorization unique. Without a sign convention, a column of $\mathbf{Q}$ and the matching row of $\mathbf{R}$ may both be multiplied by $-1$.

## Reduced and full QR

The reduced factorization stores only the $n$ orthonormal vectors needed for $C(\mathbf{A})$. A **full QR decomposition** extends them to an orthonormal basis of $\mathbb{R}^m$:

$$
\mathbf{Q}_{\mathrm{full}}
\in\mathbb{R}^{m\times m},
\qquad
\mathbf{R}_{\mathrm{full}}
\in\mathbb{R}^{m\times n}.
$$

Then

$$
\mathbf{Q}_{\mathrm{full}}^\top
\mathbf{Q}_{\mathrm{full}}
=\mathbf{I}_m.
$$

The reduced form is usually sufficient for [[least-squares]] and saves storage. The full form is useful when the orthogonal complement of the column space is also needed.

Rank-deficient and wide matrices also have QR factorizations, but zero diagonal entries and column pivoting must be handled carefully. A rank-revealing version factors

$$
\mathbf{A}\boldsymbol{\Pi}=\mathbf{Q}\mathbf{R},
$$

where the permutation $\boldsymbol{\Pi}$ moves more informative columns forward.

## Solving square systems

For a square invertible matrix,

$$
\mathbf{A}\mathbf{x}=\mathbf{b}
\quad\Longleftrightarrow\quad
\mathbf{Q}\mathbf{R}\mathbf{x}=\mathbf{b}.
$$

Multiplying by $\mathbf{Q}^\top$ gives

$$
\mathbf{R}\mathbf{x}=\mathbf{Q}^\top\mathbf{b},
$$

which is solved by back substitution. The inverse identity is

$$
\mathbf{A}^{-1}
=(\mathbf{Q}\mathbf{R})^{-1}
=\mathbf{R}^{-1}\mathbf{Q}^\top.
$$

The order cannot be reversed. In practice one solves triangular systems rather than explicitly forming $\mathbf{R}^{-1}$.

## Least squares with QR

For a tall full-column-rank matrix, write $\mathbf{A}=\mathbf{Q}\mathbf{R}$. The least-squares fit is in $C(\mathbf{Q})$, so

$$
\mathbf{A}\hat{\mathbf{x}}
=\mathbf{Q}\mathbf{Q}^\top\mathbf{b}.
$$

Substituting $\mathbf{A}=\mathbf{Q}\mathbf{R}$ and multiplying by $\mathbf{Q}^\top$ gives

$$
\mathbf{R}\hat{\mathbf{x}}
=\mathbf{Q}^\top\mathbf{b}.
$$

This is again one triangular solve. The same equation follows from the normal equations:

$$
\begin{aligned}
\mathbf{A}^\top\mathbf{A}\hat{\mathbf{x}}
&=\mathbf{A}^\top\mathbf{b}\\
\mathbf{R}^\top\mathbf{R}\hat{\mathbf{x}}
&=\mathbf{R}^\top\mathbf{Q}^\top\mathbf{b}\\
\mathbf{R}\hat{\mathbf{x}}
&=\mathbf{Q}^\top\mathbf{b}.
\end{aligned}
$$

Computationally, applying QR directly is preferable to first forming $\mathbf{A}^\top\mathbf{A}$ because it avoids squaring the condition number.

## How QR is computed in practice

Classical Gram-Schmidt explains the geometry clearly, but finite-precision subtraction can erode orthogonality when columns are nearly dependent. Modified Gram-Schmidt is more stable because it updates the remaining vectors one projection at a time. High-quality dense numerical libraries usually use Householder reflections, which transform whole column tails and preserve orthogonality more reliably. Givens rotations are useful when zeros must be introduced selectively or a factorization is updated incrementally.

All these methods produce the same mathematical object: an orthonormal basis $\mathbf{Q}$ and triangular coordinates $\mathbf{R}$. They differ in numerical stability and computational structure.
