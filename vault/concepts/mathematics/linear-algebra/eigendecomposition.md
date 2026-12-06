---
title: Eigendecomposition
type: concept
created: 2026-07-18
updated: 2026-07-18
tags: [linear-algebra, math, theory]
status: mature
sources: ["src:1fdfe24f55", "src:29d389f401"]
---

# Eigendecomposition

If a square matrix has enough independent [[eigenvalues-and-eigenvectors|eigenvectors]] to form a basis, the matrix can be factored into a change of basis, independent scaling along the eigenvector directions, and a change back:

$$
\mathbf{A}
=\mathbf{V}\boldsymbol{\Lambda}\mathbf{V}^{-1}.
$$

Here

$$
\mathbf{V}
=\begin{bmatrix}\mathbf{v}_1&\cdots&\mathbf{v}_n\end{bmatrix}
$$

contains eigenvectors as columns, and

$$
\boldsymbol{\Lambda}
=\operatorname{diag}(\lambda_1,\ldots,\lambda_n)
$$

contains their matching eigenvalues. The order must match: column $\mathbf{v}_i$ corresponds to diagonal entry $\lambda_i$.

This factorization is the **eigendecomposition**, also called diagonalization. It does not exist for every matrix.

## From separate eigenpairs to one equation

The equations

$$
\mathbf{A}\mathbf{v}_i=\lambda_i\mathbf{v}_i
$$

can be placed side by side:

$$
\mathbf{A}
\begin{bmatrix}\mathbf{v}_1&\cdots&\mathbf{v}_n\end{bmatrix}
=
\begin{bmatrix}
\lambda_1\mathbf{v}_1&\cdots&\lambda_n\mathbf{v}_n
\end{bmatrix}.
$$

Therefore

$$
\mathbf{A}\mathbf{V}
=\mathbf{V}\boldsymbol{\Lambda}.
$$

If the eigenvectors are independent, $\mathbf{V}$ is invertible and

$$
\mathbf{V}^{-1}\mathbf{A}\mathbf{V}
=\boldsymbol{\Lambda},
$$

which is equivalent to the factorization above.

## The basis-change view

For a vector $\mathbf{x}$, the product

$$
\mathbf{V}^{-1}\mathbf{x}
$$

gives its coordinates in the eigenvector basis. The diagonal matrix then scales coordinate $i$ by $\lambda_i$, and $\mathbf{V}$ converts the result back to the original coordinates:

$$
\mathbf{A}\mathbf{x}
=\mathbf{V}
\boldsymbol{\Lambda}
\mathbf{V}^{-1}\mathbf{x}.
$$

![A vector moves into eigenbasis coordinates, is scaled there, and returns to the original basis.|700](../../../assets/eigendecomposition/basis-change.svg)

This is why diagonalization is useful. A dense-looking transformation becomes a set of independent one-dimensional transformations in the right basis.

:::example A complete eigendecomposition
Let

$$
\mathbf{A}
=\begin{bmatrix}3&1\\0&2\end{bmatrix}.
$$

The eigenvalues are $3$ and $2$. Corresponding eigenvectors are

$$
\mathbf{v}_1=\begin{bmatrix}1\\0\end{bmatrix},
\qquad
\mathbf{v}_2=\begin{bmatrix}-1\\1\end{bmatrix}.
$$

Thus

$$
\mathbf{V}
=\begin{bmatrix}1&-1\\0&1\end{bmatrix},
\qquad
\boldsymbol{\Lambda}
=\begin{bmatrix}3&0\\0&2\end{bmatrix},
$$

and direct multiplication verifies

$$
\mathbf{A}
=\mathbf{V}\boldsymbol{\Lambda}\mathbf{V}^{-1}.
$$
:::

## When diagonalization is possible

A matrix $\mathbf{A}\in\mathbb{C}^{n\times n}$ is diagonalizable exactly when it has $n$ linearly independent eigenvectors. Equivalently, for every eigenvalue,

$$
\operatorname{geomult}(\lambda)
=\operatorname{algmult}(\lambda).
$$

Useful sufficient conditions include

- $\mathbf{A}$ has $n$ distinct eigenvalues
- $\mathbf{A}$ is real symmetric
- $\mathbf{A}$ is complex Hermitian
- more generally, $\mathbf{A}$ is normal over $\mathbb{C}$, meaning $\mathbf{A}^H\mathbf{A}=\mathbf{A}\mathbf{A}^H$

A matrix that lacks enough eigenvectors is **defective**. For example,

$$
\mathbf{J}
=\begin{bmatrix}1&1\\0&1\end{bmatrix}
$$

has one eigenvalue of algebraic multiplicity two but only one eigenvector direction. No invertible $\mathbf{V}$ of eigenvectors exists. Jordan form extends diagonalization by allowing small nondiagonal blocks, but the ordinary eigendecomposition does not apply.

Diagonalizable is also field-dependent. A real rotation by an angle other than $0$ or $\pi$ is not diagonalizable over $\mathbb{R}$, but is diagonalizable over $\mathbb{C}$ when its two complex eigenvalues are distinct.

## Powers, inverses, and matrix functions

The middle factors cancel when a diagonalizable matrix is multiplied by itself:

$$
\begin{aligned}
\mathbf{A}^2
&=(\mathbf{V}\boldsymbol{\Lambda}\mathbf{V}^{-1})
(\mathbf{V}\boldsymbol{\Lambda}\mathbf{V}^{-1})\\
&=\mathbf{V}\boldsymbol{\Lambda}^2\mathbf{V}^{-1}.
\end{aligned}
$$

Therefore

$$
\mathbf{A}^k
=\mathbf{V}\boldsymbol{\Lambda}^k\mathbf{V}^{-1},
$$

and raising a diagonal matrix to a power only raises its diagonal entries:

$$
\boldsymbol{\Lambda}^k
=\operatorname{diag}(\lambda_1^k,\ldots,\lambda_n^k).
$$

If no eigenvalue is zero,

$$
\mathbf{A}^{-1}
=\mathbf{V}\boldsymbol{\Lambda}^{-1}\mathbf{V}^{-1}.
$$

More generally, for a function defined on the eigenvalues,

$$
f(\mathbf{A})
=\mathbf{V}f(\boldsymbol{\Lambda})\mathbf{V}^{-1},
$$

where

$$
f(\boldsymbol{\Lambda})
=\operatorname{diag}(f(\lambda_1),\ldots,f(\lambda_n)).
$$

This defines matrix exponentials, square roots, and many other matrix functions in the diagonalizable case.

:::example Fibonacci recurrence
The Fibonacci update is

$$
\begin{bmatrix}F_{k+1}\\F_k\end{bmatrix}
=
\begin{bmatrix}1&1\\1&0\end{bmatrix}
\begin{bmatrix}F_k\\F_{k-1}\end{bmatrix}.
$$

The update matrix has eigenvalues

$$
\varphi=\frac{1+\sqrt5}{2}
\quad\text{and}\quad
\psi=\frac{1-\sqrt5}{2}.
$$

Diagonalizing it turns repeated updates into powers $\varphi^k$ and $\psi^k$, leading to Binet's formula

$$
F_k=\frac{\varphi^k-\psi^k}{\sqrt5}.
$$
:::

## Similarity and change of basis

Matrices

$$
\mathbf{A}
\quad\text{and}\quad
\mathbf{B}=\mathbf{S}^{-1}\mathbf{A}\mathbf{S}
$$

are **similar**. They represent the same linear transformation in different bases. Similar matrices share

- characteristic polynomial
- eigenvalues with multiplicity
- determinant
- trace
- rank

Their coordinate eigenvectors differ. If $\mathbf{A}\mathbf{v}=\lambda\mathbf{v}$, then

$$
\mathbf{B}(\mathbf{S}^{-1}\mathbf{v})
=\lambda(\mathbf{S}^{-1}\mathbf{v}).
$$

Diagonalization says that $\mathbf{A}$ is similar to the diagonal matrix $\boldsymbol{\Lambda}$. This is fundamentally different from row reduction, which multiplies on only one side and generally changes the eigenvalues.

## Spectral theorem

The general eigendecomposition may use a badly conditioned, nonorthogonal matrix $\mathbf{V}$. Symmetric and Hermitian matrices are much better behaved.

### Real symmetric matrices

If $\mathbf{A}=\mathbf{A}^\top$, then

- every eigenvalue is real
- eigenspaces for distinct eigenvalues are orthogonal
- an orthonormal eigenbasis exists

Therefore

$$
\mathbf{A}
=\mathbf{Q}\boldsymbol{\Lambda}\mathbf{Q}^\top,
$$

where $\mathbf{Q}$ is orthogonal and $\boldsymbol{\Lambda}$ is real diagonal.

To see the orthogonality, let

$$
\mathbf{A}\mathbf{v}=\lambda\mathbf{v},
\qquad
\mathbf{A}\mathbf{w}=\mu\mathbf{w}.
$$

Symmetry gives

$$
\lambda\mathbf{v}^\top\mathbf{w}
=(\mathbf{A}\mathbf{v})^\top\mathbf{w}
=\mathbf{v}^\top\mathbf{A}\mathbf{w}
=\mu\mathbf{v}^\top\mathbf{w}.
$$

If $\lambda\ne\mu$, then $\mathbf{v}^\top\mathbf{w}=0$.

### Complex Hermitian matrices

If $\mathbf{A}=\mathbf{A}^H$, then

$$
\mathbf{A}
=\mathbf{U}\boldsymbol{\Lambda}\mathbf{U}^H,
$$

with unitary $\mathbf{U}$ and real $\boldsymbol{\Lambda}$. This is the complex spectral theorem described in [[complex-linear-algebra]].

### Spectral sum

For the symmetric or Hermitian case, the factorization can be expanded into rank-one terms:

$$
\mathbf{A}
=\sum_{i=1}^n\lambda_i\mathbf{q}_i\mathbf{q}_i^\top
$$

over $\mathbb{R}$, or

$$
\mathbf{A}
=\sum_{i=1}^n\lambda_i\mathbf{u}_i\mathbf{u}_i^H
$$

over $\mathbb{C}$. Each outer product is the projection onto one eigenvector direction. The matrix scales that projected component by its eigenvalue.

This clean orthogonal expansion is special. For a general diagonalizable matrix, the correct rank-one expansion pairs right eigenvectors with dual left eigenvectors rather than simply using $\mathbf{v}_i\mathbf{v}_i^\top$.

## Projection matrices as an example

An orthogonal projector onto a subspace $S$ acts as identity on $S$ and as zero on $S^\perp$. In an orthonormal basis adapted to this split,

$$
\mathbf{P}
=\mathbf{Q}
\begin{bmatrix}
\mathbf{I}_r&\mathbf{0}\\
\mathbf{0}&\mathbf{0}
\end{bmatrix}
\mathbf{Q}^\top.
$$

Its eigenvalues are $r$ ones and $n-r$ zeros. The decomposition makes

$$
\mathbf{P}^2=\mathbf{P}
$$

immediate because squaring zero and one changes neither.

## Rayleigh quotient

For a real symmetric matrix, the **Rayleigh quotient** of a nonzero vector is

$$
R_{\mathbf{A}}(\mathbf{x})
=\frac{\mathbf{x}^\top\mathbf{A}\mathbf{x}}
{\mathbf{x}^\top\mathbf{x}}.
$$

Write $\mathbf{x}=\mathbf{Q}\mathbf{c}$ in the orthonormal eigenbasis. Then

$$
R_{\mathbf{A}}(\mathbf{x})
=\frac{\sum_i\lambda_i c_i^2}
{\sum_i c_i^2}.
$$

This is a weighted average of the eigenvalues, with nonnegative weights $c_i^2/\sum_jc_j^2$. Therefore

$$
\lambda_{\min}
\leq R_{\mathbf{A}}(\mathbf{x})
\leq\lambda_{\max}.
$$

The bounds are attained by eigenvectors:

$$
\lambda_{\min}
=\min_{\mathbf{x}\ne\mathbf{0}}R_{\mathbf{A}}(\mathbf{x}),
\qquad
\lambda_{\max}
=\max_{\mathbf{x}\ne\mathbf{0}}R_{\mathbf{A}}(\mathbf{x}).
$$

This connects eigendecomposition to [[quadratic-forms]], [[matrix-definiteness]], optimization, and the spectral norm.

## Numerical perspective

The characteristic polynomial explains eigenvalues but is not how large numerical problems are usually solved. Polynomial roots can be sensitive, and explicitly forming the polynomial loses structure. Practical eigensolvers first reduce the matrix with orthogonal similarity transformations, then apply iterative methods such as the QR algorithm. When only a few extreme eigenvalues are needed, Krylov methods such as power iteration or Lanczos can be much cheaper.

Even if a matrix is mathematically diagonalizable, a nearly singular eigenvector matrix $\mathbf{V}$ can make the decomposition numerically sensitive. Symmetric and Hermitian matrices avoid this problem because their eigenvector matrix is orthogonal or unitary and has condition number one.
