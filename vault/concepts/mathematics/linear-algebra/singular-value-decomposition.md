---
title: Singular value decomposition
type: concept
created: 2026-07-18
updated: 2026-07-18
tags: [linear-algebra, math, theory]
status: mature
sources: ["src:3f641a5d5a", "src:1fdfe24f55"]
---

# Singular value decomposition

Every real matrix $\mathbf{A}\in\mathbb{R}^{m\times n}$ has a **singular value decomposition**

$$
\mathbf{A}=\mathbf{U}\boldsymbol{\Sigma}\mathbf{V}^\top,
$$

where

$$
\mathbf{U}\in\mathbb{R}^{m\times m},
\qquad
\boldsymbol{\Sigma}\in\mathbb{R}^{m\times n},
\qquad
\mathbf{V}\in\mathbb{R}^{n\times n}.
$$

The matrices $\mathbf{U}$ and $\mathbf{V}$ are orthogonal. The rectangular diagonal matrix $\boldsymbol{\Sigma}$ contains nonnegative **singular values**

$$
\sigma_1\geq\sigma_2\geq\cdots\geq\sigma_p\geq0,
\qquad
p=\min(m,n).
$$

The columns $\mathbf{u}_i$ of $\mathbf{U}$ are **left singular vectors**, and the columns $\mathbf{v}_i$ of $\mathbf{V}$ are **right singular vectors**. Over $\mathbb{C}$, the same factorization uses unitary matrices and $\mathbf{V}^H$.

Unlike the [[eigendecomposition]], the SVD exists for every matrix, including rectangular, singular, and defective matrices.

## Geometry: rotate, scale, rotate

Applying $\mathbf{A}$ to an input gives

$$
\mathbf{A}\mathbf{x}
=\mathbf{U}\boldsymbol{\Sigma}\mathbf{V}^\top\mathbf{x}.
$$

Read from right to left:

1. $\mathbf{V}^\top$ rotates or reflects the input into the right-singular-vector coordinates.
2. $\boldsymbol{\Sigma}$ scales coordinate $i$ by $\sigma_i$, possibly removes directions with $\sigma_i=0$, and changes dimension when $m\ne n$.
3. $\mathbf{U}$ rotates or reflects the result into the output coordinates.

The unit sphere in $\mathbb{R}^n$ is mapped to an ellipsoid in the column space. Its principal output axes are the $\mathbf{u}_i$, and their lengths are the singular values. The right singular vectors identify the input directions that produce those axes.

![After the right singular basis aligns the input, Sigma stretches the unit circle into an ellipse and U rotates it into the output coordinates.|760](../../../assets/singular-value-decomposition/rotate-scale-rotate.png)

## Singular triplets

The decomposition gives the paired relations

$$
\mathbf{A}\mathbf{v}_i=\sigma_i\mathbf{u}_i
$$

and, for every positive singular value,

$$
\mathbf{A}^\top\mathbf{u}_i=\sigma_i\mathbf{v}_i.
$$

Consequently,

$$
\mathbf{A}^\top\mathbf{A}\mathbf{v}_i
=\sigma_i^2\mathbf{v}_i,
$$

and

$$
\mathbf{A}\mathbf{A}^\top\mathbf{u}_i
=\sigma_i^2\mathbf{u}_i.
$$

Thus the right singular vectors are orthonormal eigenvectors of $\mathbf{A}^\top\mathbf{A}$, the left singular vectors are orthonormal eigenvectors of $\mathbf{A}\mathbf{A}^\top$, and the singular values are square roots of the shared nonzero eigenvalues:

$$
\sigma_i=\sqrt{\lambda_i(\mathbf{A}^\top\mathbf{A})}.
$$

Both Gram matrices are positive semidefinite, so these eigenvalues are real and nonnegative. This is why singular values never need signs or complex phases.

## Constructing an SVD

One conceptual construction is:

1. eigendecompose $\mathbf{A}^\top\mathbf{A}=\mathbf{V}\boldsymbol{\Lambda}\mathbf{V}^\top$
2. set $\sigma_i=\sqrt{\lambda_i}$
3. for $\sigma_i>0$, set $\mathbf{u}_i=\mathbf{A}\mathbf{v}_i/\sigma_i$
4. complete the left and right singular vectors to orthonormal bases of their ambient spaces

This proves existence, but numerical SVD algorithms do not normally form $\mathbf{A}^\top\mathbf{A}$ because doing so squares the condition number and can lose information about small singular values. Practical methods first reduce $\mathbf{A}$ to bidiagonal form using orthogonal transformations.

:::example A rectangular matrix
Let

$$
\mathbf{A}
=\begin{bmatrix}
0&1\\
2&0\\
0&0
\end{bmatrix}.
$$

Then

$$
\mathbf{A}^\top\mathbf{A}
=\begin{bmatrix}4&0\\0&1\end{bmatrix},
$$

so the ordered singular values are $2$ and $1$, with right singular vectors $\mathbf{e}_1$ and $\mathbf{e}_2$. Their images give

$$
\mathbf{u}_1=\frac{\mathbf{A}\mathbf{e}_1}{2}
=\begin{bmatrix}0\\1\\0\end{bmatrix},
\qquad
\mathbf{u}_2=\mathbf{A}\mathbf{e}_2
=\begin{bmatrix}1\\0\\0\end{bmatrix}.
$$

Complete these with $\mathbf{u}_3=(0,0,1)^\top$. One full SVD is

$$
\mathbf{A}
=
\begin{bmatrix}
0&1&0\\
1&0&0\\
0&0&1
\end{bmatrix}
\begin{bmatrix}
2&0\\
0&1\\
0&0
\end{bmatrix}
\begin{bmatrix}
1&0\\
0&1
\end{bmatrix}^\top.
$$
:::

## Full, compact, and truncated forms

Let $r$ be the [[matrix-rank|rank]] of $\mathbf{A}$:

$$
r=\operatorname{rank}(\mathbf{A}).
$$

Exactly $r$ singular values are positive. Keeping only those singular triplets gives the **compact SVD**:

$$
\mathbf{A}
=\mathbf{U}_r\boldsymbol{\Sigma}_r\mathbf{V}_r^\top,
$$

with shapes

$$
\mathbf{U}_r\in\mathbb{R}^{m\times r},
\qquad
\boldsymbol{\Sigma}_r\in\mathbb{R}^{r\times r},
\qquad
\mathbf{V}_r\in\mathbb{R}^{n\times r}.
$$

Equivalently,

$$
\mathbf{A}
=\sum_{i=1}^r
\sigma_i\mathbf{u}_i\mathbf{v}_i^\top.
$$

Each term is rank one. The rank of $\mathbf{A}$ is the number of nonzero singular components:

$$
\operatorname{rank}(\mathbf{A})
=|\{i:\sigma_i>0\}|.
$$

Keeping only the first $k<r$ components gives the **truncated SVD**

$$
\mathbf{A}_k
=\sum_{i=1}^k
\sigma_i\mathbf{u}_i\mathbf{v}_i^\top,
$$

which has rank at most $k$.

## The four fundamental subspaces

The SVD gives orthonormal bases for all [[fundamental-subspaces|four fundamental subspaces]]:

$$
C(\mathbf{A})
=\operatorname{span}\{\mathbf{u}_1,\ldots,\mathbf{u}_r\},
$$

$$
N(\mathbf{A}^\top)
=\operatorname{span}\{\mathbf{u}_{r+1},\ldots,\mathbf{u}_m\},
$$

$$
R(\mathbf{A})
=\operatorname{span}\{\mathbf{v}_1,\ldots,\mathbf{v}_r\},
$$

$$
N(\mathbf{A})
=\operatorname{span}\{\mathbf{v}_{r+1},\ldots,\mathbf{v}_n\}.
$$

For $i\leq r$, $\mathbf{A}\mathbf{v}_i=\sigma_i\mathbf{u}_i$ maps a row-space basis direction to a column-space basis direction. For $i>r$, $\mathbf{A}\mathbf{v}_i=\mathbf{0}$, so the remaining right singular vectors span the null space.

![The full SVD supplies orthonormal bases for the row, null, column, and left-null spaces.|640](../../../assets/singular-value-decomposition/fundamental-subspaces.png)

The first $r$ left singular vectors and the remaining $m-r$ left singular vectors are orthogonal because $\mathbf{U}$ is orthogonal. This visually realizes

$$
\mathbb{R}^m
=C(\mathbf{A})\oplus N(\mathbf{A}^\top).
$$

The columns of $\mathbf{V}$ similarly realize

$$
\mathbb{R}^n
=R(\mathbf{A})\oplus N(\mathbf{A}).
$$

## Best low-rank approximation

The Eckart-Young-Mirsky theorem says that $\mathbf{A}_k$ is a best rank-at-most-$k$ approximation to $\mathbf{A}$ for every unitarily invariant norm. In particular,

$$
\min_{\operatorname{rank}(\mathbf{B})\leq k}
\lVert\mathbf{A}-\mathbf{B}\rVert_2
=\lVert\mathbf{A}-\mathbf{A}_k\rVert_2
=\sigma_{k+1},
$$

and

$$
\min_{\operatorname{rank}(\mathbf{B})\leq k}
\lVert\mathbf{A}-\mathbf{B}\rVert_F
=\lVert\mathbf{A}-\mathbf{A}_k\rVert_F
=\sqrt{\sum_{i=k+1}^r\sigma_i^2}.
$$

The spectral-norm error is the largest discarded singular value. The Frobenius-norm error combines the energy in all discarded components.

If a grayscale image is stored as a matrix, $\mathbf{A}_k$ stores its dominant row-column patterns with only

$$
k(m+n+1)
$$

numbers rather than $mn$. Compression is useful when the singular values decay quickly.

![Truncated SVD trades visual detail for a lower-rank representation.|620](../../../assets/singular-value-decomposition/image-compression.png)

An elbow in a singular-value plot can be a heuristic choice of $k$, but it is not a universal rule. A task-specific error tolerance or validation criterion is often more meaningful.

## Norms and conditioning

The singular values control the most common [[matrix-norms]]:

$$
\lVert\mathbf{A}\rVert_2=\sigma_1,
$$

$$
\lVert\mathbf{A}\rVert_F
=\sqrt{\sum_{i=1}^r\sigma_i^2},
$$

$$
\lVert\mathbf{A}\rVert_*
=\sum_{i=1}^r\sigma_i.
$$

For a full-rank matrix, the smallest relevant singular value measures the least stretching. For an invertible square matrix,

$$
\kappa_2(\mathbf{A})
=\frac{\sigma_1}{\sigma_n}.
$$

A very small $\sigma_n$ means some input direction is almost collapsed, so inversion strongly amplifies perturbations.

## Pseudoinverse and linear systems

Invert every positive singular value and leave zero directions at zero:

$$
\boldsymbol{\Sigma}^\dagger_{ii}
=
\begin{cases}
1/\sigma_i&\sigma_i>0\\
0&\sigma_i=0.
\end{cases}
$$

After transposing the rectangular shape, the [[moore-penrose-pseudoinverse]] is

$$
\mathbf{A}^\dagger
=\mathbf{V}\boldsymbol{\Sigma}^\dagger\mathbf{U}^\top.
$$

For any right-hand side,

$$
\hat{\mathbf{x}}
=\mathbf{A}^\dagger\mathbf{b}
$$

is the minimum-norm vector among all least-squares minimizers. The formula shows what the solution does in each singular direction:

$$
\hat{\mathbf{x}}
=\sum_{i=1}^r
\frac{\mathbf{u}_i^\top\mathbf{b}}{\sigma_i}
\mathbf{v}_i.
$$

Small singular values create large reciprocals and therefore instability. Truncated SVD and ridge regularization control this effect by suppressing those directions rather than inverting them fully.

## Relation to eigenvalues

For a symmetric positive-semidefinite matrix, eigenvalues and singular values coincide. For a general symmetric matrix,

$$
\sigma_i=|\lambda_i|
$$

after appropriate ordering, so singular values discard eigenvalue signs. For a general nonsymmetric matrix, eigenvalues and singular values describe different geometry:

- eigenvectors are invariant directions in one space
- singular vectors are paired orthonormal input and output directions
- eigenvalues may be negative or complex
- singular values are always nonnegative and measure stretching

For a square matrix,

$$
|\det(\mathbf{A})|
=\prod_{i=1}^n\sigma_i.
$$

The SVD recovers the magnitude of volume scaling but not its orientation.

## Nonuniqueness

The singular values are unique. Individual singular vectors need not be:

- a pair $(\mathbf{u}_i,\mathbf{v}_i)$ may both be multiplied by $-1$
- within a repeated singular-value subspace, matching orthonormal bases may be rotated together
- zero-singular-value vectors can be any orthonormal bases of the corresponding null spaces

The subspaces and the reconstructed matrix remain unchanged.
