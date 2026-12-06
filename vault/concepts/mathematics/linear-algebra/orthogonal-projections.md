---
title: Orthogonal projections
type: concept
created: 2026-07-18
updated: 2026-07-18
tags: [linear-algebra, math, theory]
status: mature
sources: ["src:94a7e04a88"]
---

# Orthogonal projections

An **orthogonal projection** finds the point in a subspace that is closest to a given vector. If $S\subseteq\mathbb{R}^m$ is a subspace and $\mathbf{b}\in\mathbb{R}^m$, then

$$
\mathbf{p}=\operatorname{proj}_S(\mathbf{b})
$$

is characterized by two facts:

$$
\mathbf{p}\in S,
\qquad
\mathbf{b}-\mathbf{p}\in S^\perp.
$$

The vector $\mathbf{b}$ splits into a component in the subspace and an orthogonal residual:

$$
\mathbf{b}=\mathbf{p}+\mathbf{e},
\qquad
\mathbf{p}\perp\mathbf{e}.
$$

![The projection lies in the target subspace while the residual meets it at a right angle.|460](../../../assets/orthogonal-projections/vector-projection.png)

This decomposition is unique. For any other $\mathbf{s}\in S$,

$$
\mathbf{b}-\mathbf{s}
=(\mathbf{b}-\mathbf{p})+(\mathbf{p}-\mathbf{s}),
$$

where the two terms are orthogonal. The Pythagorean theorem gives

$$
\lVert\mathbf{b}-\mathbf{s}\rVert_2^2
=\lVert\mathbf{b}-\mathbf{p}\rVert_2^2
+\lVert\mathbf{p}-\mathbf{s}\rVert_2^2
\geq\lVert\mathbf{b}-\mathbf{p}\rVert_2^2.
$$

So $\mathbf{p}$ really is the unique closest vector in $S$.

## Projecting onto one vector

To project $\mathbf{b}$ onto the line spanned by a nonzero vector $\mathbf{a}$, write the projection as $c\mathbf{a}$. The residual must be orthogonal to $\mathbf{a}$:

$$
\mathbf{a}^\top(\mathbf{b}-c\mathbf{a})=0.
$$

Solving for $c$ gives

$$
c=\frac{\mathbf{a}^\top\mathbf{b}}{\mathbf{a}^\top\mathbf{a}},
$$

and therefore

$$
\operatorname{proj}_{\mathbf{a}}(\mathbf{b})
=\frac{\mathbf{a}^\top\mathbf{b}}{\mathbf{a}^\top\mathbf{a}}\mathbf{a}.
$$

If $\mathbf{q}$ is a unit vector, this simplifies to

$$
\operatorname{proj}_{\mathbf{q}}(\mathbf{b})
=(\mathbf{q}^\top\mathbf{b})\mathbf{q}.
$$

The scalar $\mathbf{q}^\top\mathbf{b}$ is the signed coordinate of $\mathbf{b}$ along the line. The vector formula multiplies that coordinate by the basis direction.

:::example Projection onto a line
Let $\mathbf{a}=(1,2)^\top$ and $\mathbf{b}=(3,1)^\top$. Then

$$
c=\frac{1\cdot3+2\cdot1}{1^2+2^2}=1,
\qquad
\mathbf{p}=\begin{bmatrix}1\\2\end{bmatrix}.
$$

The residual is $\mathbf{e}=(2,-1)^\top$, and

$$
\mathbf{a}^\top\mathbf{e}=1\cdot2+2\cdot(-1)=0.
$$
:::

## Projecting onto a column space

Let $\mathbf{A}\in\mathbb{R}^{m\times n}$ have linearly independent columns. Every point in its column space has the form $\mathbf{A}\mathbf{x}$. We want the coefficients $\hat{\mathbf{x}}$ for which

$$
\mathbf{p}=\mathbf{A}\hat{\mathbf{x}}
$$

is closest to $\mathbf{b}$. The residual must be orthogonal to every column of $\mathbf{A}$:

$$
\mathbf{A}^\top(\mathbf{b}-\mathbf{A}\hat{\mathbf{x}})=\mathbf{0}.
$$

This gives the normal equations

$$
\mathbf{A}^\top\mathbf{A}\hat{\mathbf{x}}
=\mathbf{A}^\top\mathbf{b}.
$$

Full column rank makes $\mathbf{A}^\top\mathbf{A}$ invertible, so

$$
\hat{\mathbf{x}}
=(\mathbf{A}^\top\mathbf{A})^{-1}\mathbf{A}^\top\mathbf{b}
$$

and

$$
\mathbf{p}
=\mathbf{A}(\mathbf{A}^\top\mathbf{A})^{-1}\mathbf{A}^\top\mathbf{b}.
$$

The associated projection matrix is

$$
\mathbf{P}
=\mathbf{A}(\mathbf{A}^\top\mathbf{A})^{-1}\mathbf{A}^\top
\in\mathbb{R}^{m\times m}.
$$

It acts on vectors in the **output space** $\mathbb{R}^m$ and projects them onto $C(\mathbf{A})$. Changing the basis matrix $\mathbf{A}$ without changing its column space leaves $\mathbf{P}$ unchanged.

For a rank-deficient basis matrix, the inverse formula is unavailable but the projection remains unique. The general formula is

$$
\mathbf{P}=\mathbf{A}\mathbf{A}^\dagger,
$$

where $\mathbf{A}^\dagger$ is the [[moore-penrose-pseudoinverse]]. The projected vector is still unique even when its coefficient vector is not.

## Orthonormal bases make projection simple

If $\mathbf{Q}\in\mathbb{R}^{m\times r}$ has orthonormal columns spanning $S$, then $\mathbf{Q}^\top\mathbf{Q}=\mathbf{I}$ and the formula collapses to

$$
\operatorname{proj}_S(\mathbf{b})
=\mathbf{Q}\mathbf{Q}^\top\mathbf{b}
=\sum_{i=1}^r(\mathbf{q}_i^\top\mathbf{b})\mathbf{q}_i.
$$

First, $\mathbf{Q}^\top\mathbf{b}$ reads the coordinates along the orthonormal basis. Then $\mathbf{Q}$ reconstructs the component in the subspace. This is one reason [[qr-decomposition]] is useful: it turns an arbitrary independent basis into an orthonormal one without changing the column space.

## Projection matrices

An orthogonal projection matrix has two defining properties:

$$
\mathbf{P}^2=\mathbf{P}
\qquad\text{and}\qquad
\mathbf{P}^\top=\mathbf{P}.
$$

Idempotence says that projecting a vector already in the subspace changes nothing. Symmetry distinguishes an orthogonal projection from an oblique projection, which may be idempotent but projects along a direction that is not perpendicular to the target.

The column space and null space reveal exactly what $\mathbf{P}$ keeps and removes:

$$
C(\mathbf{P})=S,
\qquad
N(\mathbf{P})=S^\perp.
$$

Vectors in $S$ are eigenvectors with eigenvalue $1$, while vectors in $S^\perp$ are eigenvectors with eigenvalue $0$. Thus every orthogonal projection has only eigenvalues zero and one, and

$$
\operatorname{rank}(\mathbf{P})
=\operatorname{tr}(\mathbf{P})
=\dim S.
$$

## Projecting onto the orthogonal complement

Since every vector splits as $\mathbf{b}=\mathbf{P}\mathbf{b}+(\mathbf{I}-\mathbf{P})\mathbf{b}$, the complementary projection is

$$
\mathbf{P}_{S^\perp}=\mathbf{I}-\mathbf{P}_S.
$$

It is also symmetric and idempotent. For a matrix $\mathbf{A}$,

$$
\mathbf{A}\mathbf{A}^\dagger
$$

projects $\mathbb{R}^m$ onto $C(\mathbf{A})$, while

$$
\mathbf{I}_m-\mathbf{A}\mathbf{A}^\dagger
$$

projects onto $N(\mathbf{A}^\top)$. In the input space,

$$
\mathbf{A}^\dagger\mathbf{A}
$$

projects onto $R(\mathbf{A})$, and $\mathbf{I}_n-\mathbf{A}^\dagger\mathbf{A}$ projects onto $N(\mathbf{A})$. These are the two orthogonal-complement pairs from [[fundamental-subspaces]].

## Projection can mean something else

When a set in $\mathbb{R}^{n+k}$ is projected onto a subset of its coordinate axes, the word *projection* means forgetting or eliminating coordinates:

$$
\pi(\mathbf{x},\mathbf{y})=\mathbf{x}.
$$

This operation appears when a polyhedron described by linear inequalities has auxiliary variables eliminated. It is not an orthogonal projection onto a linear subspace, even though the same word is used.

The Farkas lemma is closely related to such feasibility questions. For a matrix $\mathbf{A}$ and vector $\mathbf{b}$, exactly one of the following can hold:

$$
\mathbf{A}\mathbf{x}=\mathbf{b},\quad \mathbf{x}\geq\mathbf{0},
$$

or

$$
\mathbf{A}^\top\mathbf{y}\geq\mathbf{0},
\quad
\mathbf{b}^\top\mathbf{y}<0.
$$

The second vector is a certificate that the first system is impossible. The connection is through convex geometry and separation, not through the perpendicular-residual formula developed above.
