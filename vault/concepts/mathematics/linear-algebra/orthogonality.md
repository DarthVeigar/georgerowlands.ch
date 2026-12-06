---
title: Orthogonality
type: concept
created: 2026-07-18
updated: 2026-07-18
tags: [linear-algebra, math, theory]
status: mature
sources: ["src:640cdd004e"]
---

# Orthogonality

Two vectors are **orthogonal** when their [[inner-product|inner product]] is zero:

$$
\mathbf{x}\perp\mathbf{y}
\quad\Longleftrightarrow\quad
\mathbf{x}^\top\mathbf{y}=0.
$$

For nonzero real vectors this means the angle between them is $90^\circ$, because

$$
\mathbf{x}^\top\mathbf{y}
=\lVert\mathbf{x}\rVert_2\lVert\mathbf{y}\rVert_2\cos\theta.
$$

The zero vector has zero inner product with every vector, so it is orthogonal to every vector. Its angle is undefined, however, because it has no direction.

![Orthogonal vectors meet at a right angle and have zero inner product.|420](../../../assets/orthogonality/orthogonal-vectors.png)

Orthogonality is the algebraic form of independent geometric directions. It gives clean coordinate systems, separates a vector into noninterfering components, and makes lengths obey the Pythagorean theorem.

## Orthogonal and orthonormal sets

A set $\{\mathbf{v}_1,\ldots,\mathbf{v}_k\}$ is **orthogonal** when every distinct pair has zero inner product:

$$
\mathbf{v}_i^\top\mathbf{v}_j=0
\quad\text{for }i\ne j.
$$

It is **orthonormal** when each vector also has unit length:

$$
\mathbf{v}_i^\top\mathbf{v}_j=\delta_{ij}
=
\begin{cases}
1&i=j\\
0&i\ne j.
\end{cases}
$$

Every orthogonal set of **nonzero** vectors is [[vector-spaces#linear-independence|linearly independent]]. To see why, suppose

$$
c_1\mathbf{v}_1+\cdots+c_k\mathbf{v}_k=\mathbf{0}.
$$

Taking the inner product with $\mathbf{v}_j$ removes every term except one:

$$
c_j\lVert\mathbf{v}_j\rVert_2^2=0.
$$

Since $\mathbf{v}_j\ne\mathbf{0}$, its squared norm is positive and $c_j=0$. Repeating this for every $j$ proves independence. The nonzero condition is essential because any set containing the zero vector is dependent.

If an orthonormal set forms a basis, coordinates are obtained by inner products instead of solving a system. For

$$
\mathbf{x}=c_1\mathbf{q}_1+\cdots+c_n\mathbf{q}_n,
$$

taking the inner product with $\mathbf{q}_j$ gives

$$
c_j=\mathbf{q}_j^\top\mathbf{x}.
$$

Thus

$$
\mathbf{x}=\sum_{j=1}^n(\mathbf{q}_j^\top\mathbf{x})\mathbf{q}_j.
$$

## Pythagorean theorem

When $\mathbf{x}\perp\mathbf{y}$,

$$
\begin{aligned}
\lVert\mathbf{x}+\mathbf{y}\rVert_2^2
&=(\mathbf{x}+\mathbf{y})^\top(\mathbf{x}+\mathbf{y})\\
&=\lVert\mathbf{x}\rVert_2^2+2\mathbf{x}^\top\mathbf{y}+\lVert\mathbf{y}\rVert_2^2\\
&=\lVert\mathbf{x}\rVert_2^2+\lVert\mathbf{y}\rVert_2^2.
\end{aligned}
$$

More generally, for mutually orthogonal vectors,

$$
\left\lVert\sum_{i=1}^k\mathbf{v}_i\right\rVert_2^2
=\sum_{i=1}^k\lVert\mathbf{v}_i\rVert_2^2.
$$

This additivity of squared lengths is what later makes projection errors, least squares, QR decomposition, and singular-value components easy to analyze.

## Orthogonal subspaces

Two [[vector-spaces|subspaces]] $S,T\subseteq\mathbb{R}^n$ are orthogonal when every vector in one is orthogonal to every vector in the other:

$$
S\perp T
\quad\Longleftrightarrow\quad
\mathbf{s}^\top\mathbf{t}=0
\quad\text{for all }\mathbf{s}\in S,\ \mathbf{t}\in T.
$$

Their intersection can contain only the zero vector. If $\mathbf{x}\in S\cap T$, then orthogonality gives $\mathbf{x}^\top\mathbf{x}=0$, hence $\mathbf{x}=\mathbf{0}$.

The **orthogonal complement** of a subspace $S$ is

$$
S^\perp
=\{\mathbf{x}\in\mathbb{R}^n\mid\mathbf{x}^\top\mathbf{s}=0
\text{ for every }\mathbf{s}\in S\}.
$$

It is itself a subspace, and in finite-dimensional Euclidean space

$$
\dim S+\dim S^\perp=n,
\qquad
(S^\perp)^\perp=S.
$$

Every vector has one and only one decomposition

$$
\mathbf{x}=\mathbf{s}+\mathbf{t},
\qquad
\mathbf{s}\in S,
\quad
\mathbf{t}\in S^\perp.
$$

This is written $\mathbb{R}^n=S\oplus S^\perp$. The component $\mathbf{s}$ is the [[orthogonal-projections|orthogonal projection]] of $\mathbf{x}$ onto $S$, and $\mathbf{t}$ is the perpendicular residual.

## The four fundamental subspaces

For $\mathbf{A}\in\mathbb{R}^{m\times n}$, the [[fundamental-subspaces|four fundamental subspaces]] form two orthogonal-complement pairs:

$$
R(\mathbf{A})^\perp=N(\mathbf{A}),
\qquad
C(\mathbf{A})^\perp=N(\mathbf{A}^\top).
$$

The first identity follows directly from matrix multiplication. A vector $\mathbf{x}$ is in $N(\mathbf{A})$ exactly when every row of $\mathbf{A}$ has zero inner product with $\mathbf{x}$. Therefore it is orthogonal to the entire row space. The dimensions add to $n$ by rank-nullity, so there are no further directions.

The transpose gives the second pair in the output space $\mathbb{R}^m$. Consequently,

$$
\mathbb{R}^n=R(\mathbf{A})\oplus N(\mathbf{A}),
\qquad
\mathbb{R}^m=C(\mathbf{A})\oplus N(\mathbf{A}^\top).
$$

One important consequence concerns nonunique linear systems. If $\mathbf{A}\mathbf{x}=\mathbf{b}$ is consistent, every solution is $\mathbf{x}_p+\mathbf{z}$ with $\mathbf{z}\in N(\mathbf{A})$. There is a unique solution in $R(\mathbf{A})$, and it is the solution with minimum Euclidean norm. An arbitrary particular solution need not itself lie in the row space.

## Matrices with orthonormal columns

Let

$$
\mathbf{Q}=\begin{bmatrix}\mathbf{q}_1&\cdots&\mathbf{q}_k\end{bmatrix}
\in\mathbb{R}^{m\times k}
$$

have orthonormal columns. Then

$$
\mathbf{Q}^\top\mathbf{Q}=\mathbf{I}_k,
$$

because entry $(i,j)$ is $\mathbf{q}_i^\top\mathbf{q}_j=\delta_{ij}$. The reverse product has a different role:

$$
\mathbf{Q}\mathbf{Q}^\top
$$

is the orthogonal projection onto $C(\mathbf{Q})$. It equals $\mathbf{I}_m$ only when $\mathbf{Q}$ is square. This distinction is easy to lose when moving between a full orthonormal basis and a rectangular matrix containing only some basis vectors.

## Orthogonal matrices

A square real matrix $\mathbf{Q}\in\mathbb{R}^{n\times n}$ is **orthogonal** when

$$
\mathbf{Q}^\top\mathbf{Q}
=\mathbf{Q}\mathbf{Q}^\top
=\mathbf{I}.
$$

Equivalently, its columns form an orthonormal basis, its rows form an orthonormal basis, and

$$
\mathbf{Q}^{-1}=\mathbf{Q}^\top.
$$

Orthogonal transformations preserve inner products:

$$
(\mathbf{Q}\mathbf{x})^\top(\mathbf{Q}\mathbf{y})
=\mathbf{x}^\top\mathbf{Q}^\top\mathbf{Q}\mathbf{y}
=\mathbf{x}^\top\mathbf{y}.
$$

They therefore preserve lengths, distances, and angles. Geometrically they are rotations, reflections, and compositions of the two. Their determinant is $1$ or $-1$, since

$$
1=\det(\mathbf{Q}^\top\mathbf{Q})=\det(\mathbf{Q})^2.
$$

Orthogonal matrices are also perfectly conditioned in the Euclidean norm. Their singular values are all one, so applying them neither amplifies nor suppresses perturbations. This numerical stability is why orthonormal bases are used throughout [[qr-decomposition]], [[least-squares]], [[eigendecomposition]], and [[singular-value-decomposition]].
