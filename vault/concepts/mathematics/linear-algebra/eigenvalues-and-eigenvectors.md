---
title: Eigenvalues and eigenvectors
type: concept
created: 2026-07-18
updated: 2026-07-18
tags: [linear-algebra, math, theory]
status: mature
sources: ["src:29d389f401", "src:1fdfe24f55"]
---

# Eigenvalues and eigenvectors

A matrix usually changes both the length and direction of a vector. An **eigenvector** is a nonzero direction that the transformation leaves on its own line:

$$
\mathbf{A}\mathbf{v}=\lambda\mathbf{v},
\qquad
\mathbf{v}\ne\mathbf{0}.
$$

The scalar $\lambda$ is the corresponding **eigenvalue**. It tells us what happens along that direction:

- $|\lambda|>1$ stretches
- $0<|\lambda|<1$ contracts
- $\lambda<0$ also reverses direction
- $\lambda=0$ collapses the direction to zero

Eigenvectors do not have to be unit vectors. If $\mathbf{v}$ is an eigenvector, then every nonzero multiple $c\mathbf{v}$ is another eigenvector for the same eigenvalue. Normalization is a convenient choice, not part of the definition.

![A general rotation changes every real direction, so it need not have a real eigenvector.|400](../../../assets/eigenvalues-and-eigenvectors/rotation-2d.png)

![Uniform scaling leaves every nonzero direction as an eigenvector direction.|320](../../../assets/eigenvalues-and-eigenvectors/scaling-2d.png)

Only square matrices have ordinary eigenvalues because the input and output must live in the same space for $\mathbf{A}\mathbf{v}$ to be compared with $\mathbf{v}$. Rectangular matrices instead have singular values and left and right singular vectors, developed in [[singular-value-decomposition]].

## Finding eigenvalues

Rearrange the eigenvalue equation:

$$
\begin{aligned}
\mathbf{A}\mathbf{v}&=\lambda\mathbf{v}\\
(\mathbf{A}-\lambda\mathbf{I})\mathbf{v}&=\mathbf{0}.
\end{aligned}
$$

A nonzero solution exists only when $\mathbf{A}-\lambda\mathbf{I}$ is singular. Therefore

$$
\det(\mathbf{A}-\lambda\mathbf{I})=0.
$$

The left side is the **characteristic polynomial**. Its roots are the eigenvalues.

:::example Two distinct eigenvalues
Let

$$
\mathbf{A}
=\begin{bmatrix}0&1\\-2&-3\end{bmatrix}.
$$

Then

$$
\begin{aligned}
\det(\mathbf{A}-\lambda\mathbf{I})
&=\det\begin{bmatrix}-\lambda&1\\-2&-3-\lambda\end{bmatrix}\\
&=\lambda^2+3\lambda+2\\
&=(\lambda+1)(\lambda+2).
\end{aligned}
$$

Thus $\lambda_1=-1$ and $\lambda_2=-2$. For $\lambda=-1$,

$$
(\mathbf{A}+\mathbf{I})\mathbf{v}=\mathbf{0}
\quad\Longrightarrow\quad
\mathbf{v}\in\operatorname{span}
\left\{\begin{bmatrix}1\\-1\end{bmatrix}\right\}.
$$

For $\lambda=-2$,

$$
(\mathbf{A}+2\mathbf{I})\mathbf{v}=\mathbf{0}
\quad\Longrightarrow\quad
\mathbf{v}\in\operatorname{span}
\left\{\begin{bmatrix}1\\-2\end{bmatrix}\right\}.
$$
:::

Once an eigenvalue is known, its eigenvectors are the nonzero vectors in the null space

$$
E_\lambda=N(\mathbf{A}-\lambda\mathbf{I}).
$$

This subspace is the **eigenspace** for $\lambda$.

## Algebraic and geometric multiplicity

An eigenvalue's **algebraic multiplicity** is how many times it occurs as a root of the characteristic polynomial. Its **geometric multiplicity** is

$$
\dim E_\lambda
=\dim N(\mathbf{A}-\lambda\mathbf{I}).
$$

They satisfy

$$
1\leq
\operatorname{geomult}(\lambda)
\leq
\operatorname{algmult}(\lambda).
$$

Repeated eigenvalues do not automatically cause a problem. The key question is whether their eigenspaces provide enough independent vectors.

:::example A defective matrix
For

$$
\mathbf{J}=\begin{bmatrix}1&1\\0&1\end{bmatrix},
$$

the eigenvalue $1$ has algebraic multiplicity two. But

$$
N(\mathbf{J}-\mathbf{I})
=\operatorname{span}\left\{\begin{bmatrix}1\\0\end{bmatrix}\right\},
$$

so its geometric multiplicity is one. The matrix has only one independent eigenvector and cannot be diagonalized.
:::

Eigenvectors belonging to distinct eigenvalues are linearly independent. Therefore, $n$ distinct eigenvalues guarantee $n$ independent eigenvectors. Distinctness is sufficient, not necessary.

## Real and complex eigenvalues

An $n\times n$ matrix has $n$ eigenvalues over $\mathbb{C}$ when roots are counted with algebraic multiplicity. A real matrix may have fewer real eigenvalues because some roots can be complex.

For the quarter-turn matrix

$$
\mathbf{R}
=\begin{bmatrix}0&-1\\1&0\end{bmatrix},
$$

$$
\det(\mathbf{R}-\lambda\mathbf{I})
=\lambda^2+1,
$$

so $\lambda=\pm i$. This matches the geometry: no nonzero real vector keeps its line under a $90^\circ$ rotation. Complex eigenpairs occur in conjugate pairs for real matrices, as explained in [[complex-linear-algebra]].

Every real polynomial of odd degree has at least one real root. Thus every real matrix of odd dimension has at least one real eigenvalue. A real even-dimensional matrix may have none.

## Trace and determinant

The **trace** is the sum of diagonal entries:

$$
\operatorname{tr}(\mathbf{A})
=\sum_{i=1}^n a_{ii}.
$$

It is linear and cyclic:

$$
\operatorname{tr}(\mathbf{A}+\mathbf{B})
=\operatorname{tr}(\mathbf{A})+\operatorname{tr}(\mathbf{B}),
$$

$$
\operatorname{tr}(\mathbf{A}\mathbf{B})
=\operatorname{tr}(\mathbf{B}\mathbf{A}),
$$

and more generally

$$
\operatorname{tr}(\mathbf{A}\mathbf{B}\mathbf{C})
=\operatorname{tr}(\mathbf{B}\mathbf{C}\mathbf{A})
=\operatorname{tr}(\mathbf{C}\mathbf{A}\mathbf{B}).
$$

The trace and [[determinant]] summarize the eigenvalues, counted with algebraic multiplicity:

$$
\operatorname{tr}(\mathbf{A})=\sum_{i=1}^n\lambda_i,
\qquad
\det(\mathbf{A})=\prod_{i=1}^n\lambda_i.
$$

These identities come from comparing coefficients in the factored characteristic polynomial

$$
\det(\lambda\mathbf{I}-\mathbf{A})
=\prod_{i=1}^n(\lambda-\lambda_i).
$$

They imply

$$
\mathbf{A}\text{ is singular}
\quad\Longleftrightarrow\quad
0\text{ is an eigenvalue}.
$$

For a $2\times2$ matrix, the characteristic polynomial can be written immediately as

$$
\lambda^2
-\operatorname{tr}(\mathbf{A})\lambda
+\det(\mathbf{A})=0.
$$

This trace-determinant form is a useful shortcut.

## Special matrix families

### Diagonal and triangular matrices

The eigenvalues of a diagonal matrix are its diagonal entries, with standard basis vectors as eigenvectors. The eigenvalues of any upper or lower triangular matrix are also its diagonal entries because

$$
\det(\mathbf{A}-\lambda\mathbf{I})
=\prod_{i=1}^n(a_{ii}-\lambda).
$$

For a nondiagonal triangular matrix, the eigenvectors are not generally standard basis vectors.

### Symmetric and Hermitian matrices

Every real symmetric matrix has real eigenvalues and an orthonormal basis of real eigenvectors. Every complex Hermitian matrix has the analogous property with a unitary eigenbasis. This [[eigendecomposition#spectral-theorem|spectral theorem]] is much stronger than the general eigenvalue story.

### Orthogonal and unitary matrices

If $\mathbf{Q}$ is orthogonal and $\mathbf{Q}\mathbf{v}=\lambda\mathbf{v}$, norm preservation gives

$$
\lVert\mathbf{v}\rVert_2
=\lVert\mathbf{Q}\mathbf{v}\rVert_2
=|\lambda|\lVert\mathbf{v}\rVert_2,
$$

so

$$
|\lambda|=1.
$$

Real eigenvalues of a real orthogonal matrix are therefore $1$ or $-1$, but other eigenvalues may be complex points on the unit circle. A planar rotation by a general angle has eigenvalues $e^{\pm i\theta}$.

### Projection and nilpotent matrices

If $\mathbf{P}^2=\mathbf{P}$, then an eigenvalue satisfies

$$
\lambda^2=\lambda,
$$

so $\lambda\in\{0,1\}$. Orthogonal projection matrices use eigenvalue one on the target subspace and zero on its orthogonal complement.

If $\mathbf{N}^k=\mathbf{0}$, then every eigenvalue satisfies $\lambda^k=0$, so all eigenvalues are zero. A nonzero nilpotent matrix is therefore singular and defective.

## How matrix operations affect eigenpairs

If $\mathbf{A}\mathbf{v}=\lambda\mathbf{v}$, then

$$
\mathbf{A}^k\mathbf{v}=\lambda^k\mathbf{v}
$$

for every positive integer $k$. If $\mathbf{A}$ is invertible, $\lambda\ne0$ and

$$
\mathbf{A}^{-1}\mathbf{v}
=\frac{1}{\lambda}\mathbf{v}.
$$

The matrices $\mathbf{A}$ and $\mathbf{A}^\top$ have the same characteristic polynomial:

$$
\det(\mathbf{A}^\top-\lambda\mathbf{I})
=\det((\mathbf{A}-\lambda\mathbf{I})^\top)
=\det(\mathbf{A}-\lambda\mathbf{I}).
$$

They therefore have the same eigenvalues, but generally different right eigenvectors. Eigenvectors of $\mathbf{A}^\top$ are often called left eigenvectors of $\mathbf{A}$.

Row reduction does **not** preserve eigenvalues because elementary row operations are left multiplications, not changes of basis. Similarity transformations do preserve them:

$$
\mathbf{B}=\mathbf{S}^{-1}\mathbf{A}\mathbf{S}.
$$

This distinction is central to [[eigendecomposition]].

In general, eigenvalues do not add entrywise under $\mathbf{A}+\mathbf{B}$ or multiply pairwise under $\mathbf{A}\mathbf{B}$. Such rules become valid when the matrices share a suitable eigenbasis, for example when two diagonalizable matrices commute under appropriate conditions.

One useful exception is that $\mathbf{A}\mathbf{B}$ and $\mathbf{B}\mathbf{A}$ have the same nonzero eigenvalues with algebraic multiplicity, even when their sizes differ. If both are square of the same size, their full characteristic polynomials agree.

## From eigenvectors to a basis

When a matrix has $n$ independent eigenvectors, they form an **eigenbasis**. In that basis, the transformation acts by independent scalar multiplications. The matrix is then diagonalizable:

$$
\mathbf{A}
=\mathbf{V}\boldsymbol{\Lambda}\mathbf{V}^{-1}.
$$

The next page, [[eigendecomposition]], develops this factorization, states exactly when it exists, and explains why symmetric matrices are the especially well-behaved case.
