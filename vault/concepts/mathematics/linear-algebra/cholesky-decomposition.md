---
title: Cholesky decomposition
type: concept
created: 2026-07-18
updated: 2026-07-28
tags: [linear-algebra, math, theory]
status: mature
sources: ["src:1fdfe24f55"]
---

# Cholesky decomposition

Every real symmetric [[matrix-definiteness|positive-definite]] matrix has a factorization

$$
\mathbf{A}=\mathbf{L}\mathbf{L}^\top,
$$

where $\mathbf{L}$ is lower triangular with a positive diagonal. This is the **Cholesky decomposition**.

Equivalently,

$$
\mathbf{A}=\mathbf{R}^\top\mathbf{R},
$$

where $\mathbf{R}=\mathbf{L}^\top$ is upper triangular. The positive-diagonal convention makes the factor unique.

Cholesky is a specialized form of elimination that uses symmetry and positive definiteness. It stores roughly half as much as a general [[lu-decomposition]] and needs about half the arithmetic.

## Why positive definiteness is the right condition

If $\mathbf{A}=\mathbf{L}\mathbf{L}^\top$ with nonsingular $\mathbf{L}$, then for every nonzero $\mathbf{x}$,

$$
\mathbf{x}^\top\mathbf{A}\mathbf{x}
=\mathbf{x}^\top\mathbf{L}\mathbf{L}^\top\mathbf{x}
=\lVert\mathbf{L}^\top\mathbf{x}\rVert_2^2
>0.
$$

Thus the factorization implies positive definiteness. Conversely, positive definiteness guarantees that each pivot appearing in the construction is positive, so its square root is real and nonzero.

This also gives a geometric reading:

$$
\mathbf{x}^\top\mathbf{A}\mathbf{x}
=\lVert\mathbf{L}^\top\mathbf{x}\rVert_2^2.
$$

A positive-definite [[quadratic-forms|quadratic form]] is an ordinary squared Euclidean length after a linear change of coordinates.

## The 2 by 2 case

Let

$$
\mathbf{A}
=\begin{bmatrix}a&b\\b&c\end{bmatrix}
$$

and seek

$$
\mathbf{L}
=\begin{bmatrix}\ell_{11}&0\\\ell_{21}&\ell_{22}\end{bmatrix}.
$$

Multiplication gives

$$
\mathbf{L}\mathbf{L}^\top
=\begin{bmatrix}
\ell_{11}^2&\ell_{11}\ell_{21}\\
\ell_{11}\ell_{21}&\ell_{21}^2+\ell_{22}^2
\end{bmatrix}.
$$

Matching entries yields

$$
\ell_{11}=\sqrt{a},
\qquad
\ell_{21}=\frac{b}{\ell_{11}},
\qquad
\ell_{22}=\sqrt{c-\ell_{21}^2}.
$$

Positive definiteness gives $a>0$ and $ac-b^2>0$, which ensure both square roots are positive.

:::example
For

$$
\mathbf{A}
=\begin{bmatrix}4&2\\2&3\end{bmatrix},
$$

$$
\ell_{11}=2,
\qquad
\ell_{21}=1,
\qquad
\ell_{22}=\sqrt2.
$$

Therefore

$$
\mathbf{A}
=
\begin{bmatrix}2&0\\1&\sqrt2\end{bmatrix}
\begin{bmatrix}2&1\\0&\sqrt2\end{bmatrix}.
$$
:::

## General construction

For $i\geq j$, matching entry $(i,j)$ in

$$
a_{ij}=\sum_{k=1}^j\ell_{ik}\ell_{jk}
$$

gives the recursive formulas

$$
\ell_{jj}
=\sqrt{
a_{jj}-\sum_{k=1}^{j-1}\ell_{jk}^2
}
$$

for a diagonal entry, and

$$
\ell_{ij}
=\frac{
a_{ij}-\sum_{k=1}^{j-1}\ell_{ik}\ell_{jk}
}{\ell_{jj}}
\qquad(i>j)
$$

for entries below it.

The algorithm proceeds one column at a time. At step $j$, earlier columns have already explained part of the $j$-th diagonal and column. What remains is a smaller positive-definite Schur complement, so the next pivot stays positive.

## Solving linear systems

To solve

$$
\mathbf{A}\mathbf{x}=\mathbf{b}
$$

with $\mathbf{A}=\mathbf{L}\mathbf{L}^\top$, solve two triangular systems:

$$
\mathbf{L}\mathbf{y}=\mathbf{b}
$$

by forward substitution, then

$$
\mathbf{L}^\top\mathbf{x}=\mathbf{y}
$$

by back substitution.

When many right-hand sides share the same matrix, factor $\mathbf{A}$ once and reuse $\mathbf{L}$. As with LU and QR, one should solve the triangular systems instead of explicitly constructing $\mathbf{A}^{-1}$.

## Determinant and log determinant

Because the determinant of a triangular matrix is the product of its diagonal,

$$
\det(\mathbf{A})
=\det(\mathbf{L})\det(\mathbf{L}^\top)
=\left(\prod_{i=1}^n\ell_{ii}\right)^2.
$$

Positive definiteness guarantees a positive determinant. For numerical work, the log determinant is often more stable:

$$
\log\det(\mathbf{A})
=2\sum_{i=1}^n\log\ell_{ii}.
$$

This calculation appears in [[multivariate-gaussian|multivariate Gaussian]] likelihoods and covariance models.

## Gram matrices and least squares

A full-column-rank matrix $\mathbf{B}$ produces the positive-definite Gram matrix

$$
\mathbf{B}^\top\mathbf{B}.
$$

It can therefore be factored with Cholesky to solve the [[least-squares|normal equations]]. However, this route inherits the conditioning problem

$$
\kappa_2(\mathbf{B}^\top\mathbf{B})
=\kappa_2(\mathbf{B})^2.
$$

For a well-conditioned problem this may be acceptable and fast. When columns are nearly dependent, [[qr-decomposition]] or [[singular-value-decomposition]] is safer.

[[covariance|Covariance]] and kernel matrices are also Gram-like and positive semidefinite. Adding a small diagonal term

$$
\mathbf{K}+\varepsilon\mathbf{I}
$$

can make the matrix positive definite when $\varepsilon>0$, though this changes the modeled problem and should not be treated as a purely numerical identity.

## Semidefinite and indefinite matrices

A positive-semidefinite matrix has a factorization

$$
\mathbf{A}=\mathbf{B}\mathbf{B}^\top,
$$

but zero eigenvalues mean the factor is rank deficient. Standard unpivoted Cholesky may encounter a zero pivot, and roundoff can turn a theoretically zero remainder slightly negative. Pivoted Cholesky or an eigenvalue decomposition is more appropriate when rank must be exposed.

An indefinite symmetric matrix cannot equal $\mathbf{L}\mathbf{L}^\top$, since every such product is positive semidefinite. Symmetric-indefinite systems instead use factorizations such as

$$
\mathbf{P}^\top\mathbf{A}\mathbf{P}
=\mathbf{L}\mathbf{D}\mathbf{L}^\top,
$$

where the block-diagonal $\mathbf{D}$ is allowed to contain negative directions.
