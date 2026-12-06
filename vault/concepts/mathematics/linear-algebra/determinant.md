---
title: Determinant
type: concept
created: 2026-07-18
updated: 2026-07-18
tags: [linear-algebra, math, theory]
status: mature
sources: ["src:7f3a7a121f"]
---

# Determinant

The **determinant** assigns a scalar to a square matrix:

$$
\det:\mathbb{R}^{n\times n}\to\mathbb{R}.
$$

Its magnitude is the factor by which the associated [[linear-transformations|linear transformation]] scales $n$-dimensional volume. Its sign records orientation:

- $\det(\mathbf{A})>0$ preserves orientation
- $\det(\mathbf{A})<0$ reverses orientation
- $\det(\mathbf{A})=0$ collapses at least one dimension, so every $n$-dimensional volume becomes zero

![A matrix maps the unit square to a parallelogram whose signed area is its determinant.|620](../../../assets/determinant/transformation.png)

The last case ties the determinant to [[matrix-rank]] and [[matrix-inverse]]. For $\mathbf{A}\in\mathbb{R}^{n\times n}$,

$$
\det(\mathbf{A})\ne0
\quad\Longleftrightarrow\quad
\operatorname{rank}(\mathbf{A})=n
\quad\Longleftrightarrow\quad
\mathbf{A}^{-1}\text{ exists}.
$$

A zero determinant means that $\mathbf{A}\mathbf{x}=\mathbf{b}$ cannot have one unique solution for every $\mathbf{b}$. Depending on $\mathbf{b}$, the system has either no solution or infinitely many.

## Two dimensions

For

$$
\mathbf{A}
=\begin{bmatrix}a&b\\c&d\end{bmatrix},
$$

the determinant is

$$
\det(\mathbf{A})=ad-bc.
$$

The columns $\mathbf{a}_1=(a,c)^\top$ and $\mathbf{a}_2=(b,d)^\top$ span a parallelogram. Its ordinary area is

$$
|ad-bc|,
$$

while $ad-bc$ is the signed area. Swapping the columns reverses orientation and changes the sign.

![The 2 by 2 formula can be read by subtracting the oppositely oriented area contribution.|620](../../../assets/determinant/derivation.png)

:::example Area and orientation
Let

$$
\mathbf{A}=\begin{bmatrix}3&1\\1&2\end{bmatrix}.
$$

Then

$$
\det(\mathbf{A})=3\cdot2-1\cdot1=5.
$$

The unit square becomes a parallelogram of area $5$. Swapping the columns produces determinant $-5$, the same area with reversed orientation.
:::

If the two columns are dependent, one is a multiple of the other and the parallelogram collapses to a line. Algebraically, if $(b,d)=t(a,c)$, then

$$
ad-bc=a(tc)-(ta)c=0.
$$

## Three dimensions

For columns $\mathbf{a},\mathbf{b},\mathbf{c}\in\mathbb{R}^3$, the determinant is the scalar triple product:

$$
\det\begin{bmatrix}\mathbf{a}&\mathbf{b}&\mathbf{c}\end{bmatrix}
=\mathbf{a}\cdot(\mathbf{b}\times\mathbf{c}).
$$

Its magnitude is the volume of the parallelepiped spanned by the columns. The cross product gives an oriented base-area vector, and the dot product extracts the signed height contribution.

For

$$
\mathbf{A}
=\begin{bmatrix}
a&b&c\\
d&e&f\\
g&h&i
\end{bmatrix},
$$

cofactor expansion along the first row gives

$$
\det(\mathbf{A})
=a(ei-fh)-b(di-fg)+c(dh-eg).
$$

This is equivalent to

$$
aei+bfg+cdh-ceg-bdi-afh.
$$

The rule of Sarrus is a memory aid for this $3\times3$ expression, but it does not generalize to larger matrices.

## The defining behavior

The determinant is the unique function on square matrices that is

1. linear in each row separately while the other rows are held fixed
2. alternating, so equal rows give determinant zero
3. normalized by $\det(\mathbf{I})=1$

These conditions explain the familiar row-operation rules.

### Adding a multiple of another row

Replacing row $i$ by

$$
\mathbf{r}_i+c\mathbf{r}_j
\quad(i\ne j)
$$

does not change the determinant. Multilinearity splits the result into the old determinant plus $c$ times a determinant with two equal rows. The second term is zero.

### Scaling a row

Multiplying one row by $c$ multiplies the determinant by $c$. Scaling all $n$ rows gives

$$
\det(c\mathbf{A})=c^n\det(\mathbf{A}).
$$

The exponent is $n$ because an $n$-dimensional volume is scaled once along each row direction.

### Swapping rows

Swapping two rows changes the sign:

$$
\det(\mathbf{P}_{ij}\mathbf{A})=-\det(\mathbf{A}).
$$

More generally, a row permutation $\boldsymbol{\Pi}$ changes the determinant by the sign of the permutation:

$$
\det(\boldsymbol{\Pi}\mathbf{A})
=\operatorname{sgn}(\boldsymbol{\Pi})\det(\mathbf{A}).
$$

### Adding whole matrices

The determinant is **not** a linear function of the whole matrix:

$$
\det(\mathbf{A}+\mathbf{B})
\ne\det(\mathbf{A})+\det(\mathbf{B})
$$

in general. It is linear in one row or column at a time. If a single row is written as a sum, the determinant splits across that row while every other row remains fixed.

![Multilinearity expands a determinant by splitting one row or column at a time.|620](../../../assets/determinant/augmentation.png)

## Computing by elimination

[[gaussian-elimination]] turns a matrix into an upper triangular matrix. The determinant of a triangular matrix is the product of its diagonal entries:

$$
\det(\mathbf{U})=\prod_{i=1}^n u_{ii}.
$$

Track the effect of every row operation:

- row addition leaves the determinant unchanged
- a row swap multiplies it by $-1$
- scaling a row by $c$ multiplies it by $c$

If elimination uses only row additions and $s$ swaps, then

$$
\det(\mathbf{A})=(-1)^s\prod_{i=1}^n u_{ii}.
$$

A zero pivot that cannot be repaired by swapping reveals a zero diagonal entry and therefore a zero determinant.

With a pivoted [[lu-decomposition]]

$$
\mathbf{P}\mathbf{A}=\mathbf{L}\mathbf{U},
$$

where $\mathbf{L}$ has a unit diagonal,

$$
\det(\mathbf{P})\det(\mathbf{A})
=\det(\mathbf{L})\det(\mathbf{U})
=\prod_{i=1}^n u_{ii}.
$$

Since $\det(\mathbf{P})=\pm1$ and equals its own reciprocal,

$$
\det(\mathbf{A})
=\det(\mathbf{P})\prod_{i=1}^n u_{ii}.
$$

This costs $O(n^3)$ through elimination, far less than enumerating all $n!$ permutation terms.

## Core identities

### Transpose

Rows and columns play symmetric roles:

$$
\det(\mathbf{A}^\top)=\det(\mathbf{A}).
$$

Every row-operation statement therefore has a matching column-operation statement.

### Products

For square matrices of equal size,

$$
\det(\mathbf{A}\mathbf{B})
=\det(\mathbf{A})\det(\mathbf{B}).
$$

Geometrically, volume is first scaled by one transformation and then by the other. The formula also shows that a product is invertible exactly when both factors are invertible.

### Inverses

If $\mathbf{A}$ is invertible,

$$
1=\det(\mathbf{I})
=\det(\mathbf{A}\mathbf{A}^{-1})
=\det(\mathbf{A})\det(\mathbf{A}^{-1}),
$$

so

$$
\det(\mathbf{A}^{-1})
=\frac{1}{\det(\mathbf{A})}.
$$

### Orthogonal matrices

If $\mathbf{Q}^\top\mathbf{Q}=\mathbf{I}$, then

$$
\det(\mathbf{Q})^2=1
$$

and therefore

$$
\det(\mathbf{Q})\in\{-1,1\}.
$$

Rotations have determinant $1$. Reflections reverse orientation and have determinant $-1$.

### Similar matrices

If $\mathbf{B}=\mathbf{S}^{-1}\mathbf{A}\mathbf{S}$, then

$$
\det(\mathbf{B})
=\det(\mathbf{S})^{-1}\det(\mathbf{A})\det(\mathbf{S})
=\det(\mathbf{A}).
$$

Changing basis does not change the transformation's volume-scaling factor.

## Block triangular matrices

For square diagonal blocks,

$$
\mathbf{M}
=\begin{bmatrix}
\mathbf{A}&\mathbf{B}\\
\mathbf{0}&\mathbf{C}
\end{bmatrix},
$$

the determinant is

$$
\det(\mathbf{M})=\det(\mathbf{A})\det(\mathbf{C}).
$$

The same holds for block lower triangular matrices. The off-diagonal block may be nonzero and the diagonal blocks need not be invertible. This is the block version of multiplying the diagonal entries of an ordinary triangular matrix.

For a general block matrix

$$
\begin{bmatrix}\mathbf{A}&\mathbf{B}\\\mathbf{C}&\mathbf{D}\end{bmatrix},
$$

one cannot simply multiply the block determinants. If $\mathbf{A}$ is invertible, the Schur-complement identity is

$$
\det\begin{bmatrix}\mathbf{A}&\mathbf{B}\\\mathbf{C}&\mathbf{D}\end{bmatrix}
=\det(\mathbf{A})
\det(\mathbf{D}-\mathbf{C}\mathbf{A}^{-1}\mathbf{B}).
$$

## Permutation formula

A permutation $\sigma$ rearranges $\{1,\ldots,n\}$. Its sign is $1$ for an even number of pair swaps and $-1$ for an odd number. Equivalently,

$$
\operatorname{sgn}(\sigma)=(-1)^{\operatorname{inv}(\sigma)},
$$

where $\operatorname{inv}(\sigma)$ counts inversions, pairs $i<j$ for which $\sigma(i)>\sigma(j)$.

![The sign of a permutation tracks whether its reordering requires an even or odd number of swaps.|520](../../../assets/determinant/permutations.png)

The Leibniz formula is

$$
\det(\mathbf{A})
=\sum_{\sigma\in S_n}
\operatorname{sgn}(\sigma)
\prod_{i=1}^n a_{i,\sigma(i)}.
$$

Each term chooses one entry from every row and every column. The sign makes terms cancel when rows or columns become dependent. This formula defines the determinant directly but has $n!$ terms, so it is mainly theoretical rather than computational.

## Minors and cofactor expansion

Let $\mathbf{A}_{-i,-j}$ denote the matrix obtained by deleting row $i$ and column $j$. Its determinant is the **minor**

$$
M_{ij}=\det(\mathbf{A}_{-i,-j}),
$$

and the corresponding **cofactor** is

$$
C_{ij}=(-1)^{i+j}M_{ij}.
$$

The signs form the checkerboard pattern

$$
\begin{bmatrix}
+&-&+&\cdots\\
-&+&-&\cdots\\
+&-&+&\cdots\\
\vdots&\vdots&\vdots&\ddots
\end{bmatrix}.
$$

Expanding along any chosen row $i$ gives

$$
\det(\mathbf{A})=\sum_{j=1}^n a_{ij}C_{ij},
$$

and expanding along any column $j$ gives

$$
\det(\mathbf{A})=\sum_{i=1}^n a_{ij}C_{ij}.
$$

![Cofactor expansion reduces a determinant to signed determinants of smaller matrices.|620](../../../assets/determinant/cofactor.png)

Choose a row or column containing many zeros, since its zero terms need not be evaluated. Recursive cofactor expansion is valuable for symbolic work and small matrices, but its factorial growth makes elimination preferable for large numerical matrices.

## Adjugate and inverse

Let $\mathbf{C}$ be the matrix of cofactors. The **adjugate** is

$$
\operatorname{adj}(\mathbf{A})=\mathbf{C}^\top.
$$

Cofactor expansion gives

$$
\mathbf{A}\operatorname{adj}(\mathbf{A})
=\operatorname{adj}(\mathbf{A})\mathbf{A}
=\det(\mathbf{A})\mathbf{I}.
$$

Therefore, if $\det(\mathbf{A})\ne0$,

$$
\mathbf{A}^{-1}
=\frac{1}{\det(\mathbf{A})}
\operatorname{adj}(\mathbf{A}).
$$

For a $2\times2$ matrix this becomes

$$
\begin{bmatrix}a&b\\c&d\end{bmatrix}^{-1}
=\frac{1}{ad-bc}
\begin{bmatrix}d&-b\\-c&a\end{bmatrix}.
$$

The formula is exact and conceptually important, but factorization-based methods are usually faster and more stable in computation.

## Cramer's rule

For an invertible $\mathbf{A}\in\mathbb{R}^{n\times n}$, let $\mathbf{A}_i(\mathbf{b})$ be the matrix obtained by replacing column $i$ of $\mathbf{A}$ with $\mathbf{b}$. The unique solution of

$$
\mathbf{A}\mathbf{x}=\mathbf{b}
$$

has components

$$
x_i=\frac{\det(\mathbf{A}_i(\mathbf{b}))}{\det(\mathbf{A})}.
$$

Cramer's rule exposes how a solution depends on the right-hand side and is useful in proofs and very small symbolic systems. It is not an efficient general solver because it asks for many determinants.

## Eigenvalues, singular values, and volume

Over $\mathbb{C}$, the determinant is the product of the [[eigenvalues-and-eigenvectors|eigenvalues]], counted with algebraic multiplicity:

$$
\det(\mathbf{A})=\prod_{i=1}^n\lambda_i.
$$

For a real or complex square matrix, the magnitude is also the product of the [[singular-value-decomposition|singular values]]:

$$
|\det(\mathbf{A})|=\prod_{i=1}^n\sigma_i.
$$

Singular values measure unsigned stretching, so they recover volume magnitude but not orientation. A single zero eigenvalue or singular value makes the determinant zero and reveals a lost dimension.
