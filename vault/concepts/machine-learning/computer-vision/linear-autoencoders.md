---
title: Linear Autoencoders
type: concept
created: 2026-08-29
updated: 2026-12-30
tags: [linear-algebra, embeddings, theory, math]
status: draft
sources: ["src:1bdf5336f0"]
---

# Linear Autoencoders

The general [[autoencoders|autoencoder]] is something of a black box. It compresses through a bottleneck, but with arbitrary non-linear maps it is hard to say what representation it actually learns. The simplest case, where encoder and decoder are linear, has an exact answer, and it is a striking one: **the optimal linear autoencoder is the orthogonal projection onto the subspace of maximal variance, which is exactly [[principal-component-analysis|principal component analysis]]**.

This page derives that from scratch. The route runs through a rank constraint, splits into two subproblems, and ends at the PCA theorem.

## Linear encoder and decoder

Take the encoder and decoder to be linear maps,

$$
g_\phi: \mathbb{R}^D \to \mathbb{R}^d, \quad \mathbf{z} = \mathbf{W}\mathbf{x}
\qquad\qquad
f_\theta: \mathbb{R}^d \to \mathbb{R}^D, \quad \hat{\mathbf{x}} = \mathbf{V}\mathbf{z}
$$

with weight matrices $\mathbf{W} \in \mathbb{R}^{d \times D}$ and $\mathbf{V} \in \mathbb{R}^{D \times d}$ the only parameters. Their composition is again a single matrix $\mathbf{P}$, the **reconstruction matrix**:

$$
(f_\theta \circ g_\phi)(\mathbf{x}) = \mathbf{V}(\mathbf{W}\mathbf{x}) = (\mathbf{V}\mathbf{W})\mathbf{x} = \mathbf{P}\mathbf{x},
\qquad \mathbf{P} = \mathbf{V}\mathbf{W} \in \mathbb{R}^{D \times D}
$$

With the quadratic loss the objective is the expected risk

$$
R(\mathbf{W},\mathbf{V}) = R(\mathbf{P}) = \mathbb{E}_{\mathbf{x} \sim p}\left[\frac{1}{2}\lVert\mathbf{x} - \mathbf{P}\mathbf{x}\rVert^2\right]
$$

Working with the single matrix $\mathbf{P}$ is convenient, and it also explains why stacking several linear layers buys nothing. A two-layer linear encoder is itself a matrix $\mathbf{W}_2\mathbf{W}_1$ and a two-layer decoder a matrix $\mathbf{V}_1\mathbf{V}_2$, so by associativity the whole reconstruction map collapses:

$$
\underbrace{(\mathbf{V}_1\mathbf{V}_2)}_{\text{decoder }\mathbf{V}}\underbrace{(\mathbf{W}_2\mathbf{W}_1)}_{\text{encoder }\mathbf{W}} = \underbrace{\mathbf{V}_1\mathbf{V}_2\mathbf{W}_2\mathbf{W}_1}_{\mathbf{P}}
$$

Depth adds no expressivity in the linear case, so nothing is lost by using a single layer.

## Affine versus linear maps

The maps above carry no constant term. Is anything given up by using purely linear maps rather than **affine** ones, $\mathbf{z} = \mathbf{W}\mathbf{x} + \mathbf{a}$ and $\hat{\mathbf{x}} = \mathbf{V}\mathbf{z} + \mathbf{b}$, with bias terms? For **centered** data under the quadratic loss, no.

Centering means subtracting the sample mean, replacing each $\mathbf{x}$ by $\mathbf{x} - \mathbb{E}[\mathbf{x}]$, so that $\mathbb{E}[\mathbf{x}] = \mathbf{0}$ and the data sits around the origin.

:::proof Affine reconstruction maps reduce to linear
Let the affine encoder and decoder be $\mathbf{z} = \mathbf{W}\mathbf{x} + \mathbf{a}$ and $\hat{\mathbf{x}} = \mathbf{V}\mathbf{z} + \mathbf{b}$. Their composition is affine,

$$
\hat{\mathbf{x}} = \mathbf{V}(\mathbf{W}\mathbf{x} + \mathbf{a}) + \mathbf{b} = \underbrace{\mathbf{V}\mathbf{W}}_{\mathbf{P}}\mathbf{x} + \mathbf{c}, \qquad \mathbf{c} = \mathbf{b} + \mathbf{V}\mathbf{a}
$$

a linear map plus a constant offset. Expand the squared error, grouping as $(\mathbf{x} - \mathbf{P}\mathbf{x}) - \mathbf{c}$:

$$
\begin{aligned}
\lVert\mathbf{x} - (\mathbf{P}\mathbf{x} + \mathbf{c})\rVert^2 &= \lVert(\mathbf{x} - \mathbf{P}\mathbf{x}) - \mathbf{c}\rVert^2 \\
&= \lVert\mathbf{x} - \mathbf{P}\mathbf{x}\rVert^2 - 2\,\mathbf{c}^\top(\mathbf{x} - \mathbf{P}\mathbf{x}) + \lVert\mathbf{c}\rVert^2
\end{aligned}
$$

Now take the expectation. Both $\mathbf{c}$ and $\mathbf{P}$ are fixed, so linearity of expectation moves $\mathbf{P}$ outside, $\mathbb{E}[\mathbf{P}\mathbf{x}] = \mathbf{P}\,\mathbb{E}[\mathbf{x}]$, and the cross term becomes $-2\,\mathbf{c}^\top(\mathbb{E}[\mathbf{x}] - \mathbf{P}\,\mathbb{E}[\mathbf{x}])$:

$$
\mathbb{E}\big[\lVert\mathbf{x} - (\mathbf{P}\mathbf{x}+\mathbf{c})\rVert^2\big] = \mathbb{E}\big[\lVert\mathbf{x}-\mathbf{P}\mathbf{x}\rVert^2\big] + \lVert\mathbf{c}\rVert^2 - 2\,\mathbf{c}^\top\big(\mathbb{E}[\mathbf{x}] - \mathbf{P}\,\mathbb{E}[\mathbf{x}]\big)
$$

For centered data $\mathbb{E}[\mathbf{x}] = \mathbf{0}$, the cross term vanishes entirely, and

$$
\mathbb{E}\big[\lVert\mathbf{x} - (\mathbf{P}\mathbf{x}+\mathbf{c})\rVert^2\big] = \mathbb{E}\big[\lVert\mathbf{x}-\mathbf{P}\mathbf{x}\rVert^2\big] + \lVert\mathbf{c}\rVert^2
$$

Since $\lVert\mathbf{c}\rVert^2 \geq 0$, the affine risk is at least the linear risk, with equality if and only if $\mathbf{c} = \mathbf{0}$. The optimal offset is zero.
:::

So once the data is centered the biases are redundant, and we can work with $\mathbf{P}$ alone.

It is worth being careful about what that says. The result is about the **optimum**: for centered data and squared loss the best affine reconstruction has zero offset. It is not a claim that affine and linear maps are the same thing.

An affine map in $D$ dimensions is strictly more general than a linear map in $D$ dimensions, since it carries the extra bias. Any affine map can be rewritten as a linear one by **homogeneous coordinates**, augmenting the input with a constant coordinate and appending the bias as an extra column:

$$
\tilde{\mathbf{x}} = \begin{bmatrix}\mathbf{x} \\ 1\end{bmatrix}
\qquad
\tilde{\mathbf{W}} = \begin{bmatrix}\mathbf{W} & \mathbf{a}\end{bmatrix}
\qquad
\tilde{\mathbf{W}}\tilde{\mathbf{x}} = \mathbf{W}\mathbf{x} + \mathbf{a}
$$

so an affine map in $D$ dimensions becomes a linear map in $D+1$. That is a transformation, not an equivalence of power: the extra dimension is precisely what carries the bias, so a linear map in $D+1$ dimensions does strictly more than one in $D$. It is the same trick used to fold biases into weight matrices in neural networks.

## Uniqueness of the solution

Minimizing $R(\mathbf{P})$ over reconstruction matrices $\mathbf{P} = \mathbf{V}\mathbf{W}$ raises two questions.

1. Is the optimal reconstruction matrix $\mathbf{P}$ unique?
2. Is the factorization of $\mathbf{P}$ into $\mathbf{W}$ and $\mathbf{V}$ unique?

The first has to wait for the [PCA theorem](#the-pca-theorem) to identify the optimum, and the answer will be that $\mathbf{P}$ is unique whenever the $d$-th and $(d+1)$-th largest variances differ.

The second is answered immediately, and the answer is no. For any invertible $\mathbf{A} \in \mathbb{R}^{d \times d}$, insert $\mathbf{A}\mathbf{A}^{-1} = \mathbf{I}$ in the middle of the product:

$$
\mathbf{V}\mathbf{W} = \mathbf{V}(\mathbf{A}\mathbf{A}^{-1})\mathbf{W} = \underbrace{(\mathbf{V}\mathbf{A})}_{\mathbf{V}'}\underbrace{(\mathbf{A}^{-1}\mathbf{W})}_{\mathbf{W}'}
$$

The new matrices give exactly the same reconstruction matrix. So the weights are **not unique**, and the individual columns of $\mathbf{V}$ or rows of $\mathbf{W}$ that a trained autoencoder produces should not be over-interpreted. They are one arbitrary representative from a whole family.

## The rank constraint

What can a linear autoencoder actually reconstruct? Every reconstruction $\hat{\mathbf{x}} = \mathbf{P}\mathbf{x}$ lies in the image of $\mathbf{P}$, whose dimension is the [[matrix-rank|rank]] of $\mathbf{P}$. The rank therefore measures how large a slice of the input space can be reproduced, and the bottleneck caps it.

Recall that the rank is the dimension of the image, $\mathrm{rank}(\mathbf{A}) = \dim(\mathrm{im}(\mathbf{A}))$, and that row rank equals [[fundamental-subspaces|column rank]]. Since $\mathbf{P} = \mathbf{V}\mathbf{W}$ with $\mathbf{W} \in \mathbb{R}^{d \times D}$ and $\mathbf{V} \in \mathbb{R}^{D \times d}$, each factor has rank at most $d$, and the product cannot exceed the inner dimension:

$$
\mathrm{rank}(\mathbf{P}) \leq \min\{\mathrm{rank}(\mathbf{V}), \mathrm{rank}(\mathbf{W})\} \leq \min\{D,d\} = d
$$

The bottleneck is exactly a rank constraint. So the optimization over weight matrices can be rewritten as one over reconstruction matrices with the constraint made explicit:

$$
\min_{\mathbf{P}:\ \mathrm{rank}(\mathbf{P}) \leq d} R(\mathbf{P}), \qquad R(\mathbf{P}) = \frac{1}{2}\mathbb{E}\big[\lVert\mathbf{x} - \mathbf{P}\mathbf{x}\rVert^2\big]
$$

Since $\mathbf{P}$ is linear of rank at most $d$, its image $U = \mathrm{im}(\mathbf{P})$ is a subspace of dimension at most $d$, and every reconstruction lands in $U$. That splits the problem in two:

1. **The best map for a fixed subspace.** Given $U$, which map with image $U$ reconstructs best?
2. **The best subspace.** Which $U$ should we project onto?

## The best map for a fixed subspace

Fix $U \subseteq \mathbb{R}^D$ with $\dim(U) \leq d$. The risk averages $\lVert\mathbf{x} - \mathbf{P}\mathbf{x}\rVert^2$, and since $\mathbf{P}\mathbf{x}$ may be any point of $U$, the best choice for each $\mathbf{x}$ is the point of $U$ closest to it, written $\Pi_U(\mathbf{x})$. That is the [[orthogonal-projections|projection]] of $\mathbf{x}$ onto $U$ in the least-squares sense:

$$
\Pi_U(\mathbf{x}) = \arg\min_{\mathbf{x}' \in U}\lVert\mathbf{x} - \mathbf{x}'\rVert
$$

:::note Projection
A linear map $\mathbf{P}: \mathbb{R}^D \to \mathbb{R}^D$ is a **projection** onto $U$ if for every $\mathbf{x}$:

1. **Projection property:** $\mathbf{P}\mathbf{x} \in U$, the output lands in $U$.
2. **Idempotency:** $\mathbf{P}(\mathbf{P}\mathbf{x}) = \mathbf{P}\mathbf{x}$, projecting an already-projected point does nothing.

It is an **orthogonal** projection if in addition the error $\mathbf{x} - \mathbf{P}\mathbf{x}$ is perpendicular to $U$ for every $\mathbf{x}$. Otherwise it is **oblique**.
:::

The closest-point map meets the first two conditions already: its output lies in $U$ by construction, and applying it again changes nothing, since a point of $U$ is its own closest point. Two things remain.

**Existence and uniqueness.** Because $U$ is a subspace, the closest point exists and is unique, so $\Pi_U$ is a well-defined function.

:::proof The closest point exists and is unique
**Existence.** $U$ is closed, and $\mathbf{x}' \mapsto \lVert\mathbf{x}-\mathbf{x}'\rVert^2$ is continuous and grows without bound as $\lVert\mathbf{x}'\rVert \to \infty$. A continuous function growing without bound attains its minimum over a closed set.

**Uniqueness.** Suppose $\mathbf{x}_1', \mathbf{x}_2' \in U$ both achieve the minimum distance $r$. Their midpoint lies in $U$ too, since $U$ is a subspace, and expanding the squared distance to it,

$$
\left\lVert\mathbf{x} - \frac{\mathbf{x}_1' + \mathbf{x}_2'}{2}\right\rVert^2 = r^2 - \frac{1}{4}\lVert\mathbf{x}_1' - \mathbf{x}_2'\rVert^2
$$

If $\mathbf{x}_1' \neq \mathbf{x}_2'$ the right side is strictly below $r^2$, so the midpoint would be strictly closer, contradicting minimality. Hence $\mathbf{x}_1' = \mathbf{x}_2'$.
:::

**Orthogonality.** What singles this projection out among all maps with image $U$ is where the error points.

:::proof The error is perpendicular to the subspace
By contradiction. Every vector splits uniquely into a part in $U$ and a part in $U^\perp$, the orthogonal decomposition $\mathbb{R}^D = U \oplus U^\perp$. Apply it to the error $\mathbf{e} = \Pi_U(\mathbf{x}) - \mathbf{x}$,

$$
\mathbf{e} = \mathbf{u} + \mathbf{u}^\perp, \qquad \mathbf{u} \in U, \quad \mathbf{u}^\perp \in U^\perp
$$

and suppose the in-subspace part is non-zero, $\mathbf{u} \neq \mathbf{0}$, which is exactly the statement that the error is not perpendicular to $U$. Consider $\Pi_U(\mathbf{x}) - \mathbf{u}$, still in $U$. Its error against $\mathbf{x}$ is

$$
(\Pi_U(\mathbf{x}) - \mathbf{u}) - \mathbf{x} = \mathbf{e} - \mathbf{u} = \mathbf{u}^\perp
$$

and by Pythagoras the original error is strictly longer,

$$
\lVert\mathbf{e}\rVert^2 = \lVert\mathbf{u}\rVert^2 + \lVert\mathbf{u}^\perp\rVert^2 > \lVert\mathbf{u}^\perp\rVert^2
$$

so $\Pi_U(\mathbf{x}) - \mathbf{u}$ is strictly closer to $\mathbf{x}$, contradicting minimality. Hence $\mathbf{u} = \mathbf{0}$.
:::

**Linearity** is what lets $\Pi_U$ be represented by a matrix, and needs homogeneity and additivity. Homogeneity is immediate, since scaling the input scales its closest point:

$$
\Pi_U(\alpha\mathbf{x}) = \arg\min_{\mathbf{x}' \in U}\lVert\alpha\mathbf{x}-\mathbf{x}'\rVert = \alpha\arg\min_{\mathbf{x}'' \in U}\lVert\mathbf{x}-\mathbf{x}''\rVert = \alpha\,\Pi_U(\mathbf{x})
$$

Additivity is where orthogonality earns its keep. The candidate $\Pi_U(\mathbf{x}) + \Pi_U(\mathbf{y})$ lies in $U$, and its error against $\mathbf{x}+\mathbf{y}$,

$$
(\mathbf{x}+\mathbf{y}) - \big(\Pi_U(\mathbf{x}) + \Pi_U(\mathbf{y})\big) = \big(\mathbf{x}-\Pi_U(\mathbf{x})\big) + \big(\mathbf{y}-\Pi_U(\mathbf{y})\big)
$$

is a sum of two vectors perpendicular to $U$, hence perpendicular to $U$. A point of $U$ whose error is perpendicular to $U$ is the closest point, by the same Pythagorean argument, so $\Pi_U(\mathbf{x}+\mathbf{y}) = \Pi_U(\mathbf{x}) + \Pi_U(\mathbf{y})$.

Being linear, $\Pi_U(\mathbf{x}) = \mathbf{P}\mathbf{x}$ for a matrix $\mathbf{P}$, idempotent with image $U$. Orthogonality adds one more property: a projection is orthogonal **if and only if** its matrix is symmetric.

:::proof A projection is orthogonal exactly when it is symmetric
$\mathbf{P}$ is orthogonal when the error is perpendicular to $U = \mathrm{im}(\mathbf{P})$ for every $\mathbf{x}$. Since every vector of $U$ has the form $\mathbf{P}\mathbf{y}$, that is

$$
(\mathbf{x} - \mathbf{P}\mathbf{x})^\top\mathbf{P}\mathbf{y} = 0 \qquad \text{for all } \mathbf{x},\mathbf{y}
$$

**Orthogonal implies symmetric.** Multiply out and pull $\mathbf{x}$ and $\mathbf{y}$ outside:

$$
0 = (\mathbf{x}-\mathbf{P}\mathbf{x})^\top\mathbf{P}\mathbf{y} = \mathbf{x}^\top\mathbf{P}\mathbf{y} - \mathbf{x}^\top\mathbf{P}^\top\mathbf{P}\mathbf{y} = \mathbf{x}^\top(\mathbf{P} - \mathbf{P}^\top\mathbf{P})\mathbf{y}
$$

Vanishing for every $\mathbf{x}$ and $\mathbf{y}$ forces $\mathbf{P} = \mathbf{P}^\top\mathbf{P}$. The right side is symmetric, since $(\mathbf{P}^\top\mathbf{P})^\top = \mathbf{P}^\top\mathbf{P}$, so $\mathbf{P} = \mathbf{P}^\top$.

**Symmetric implies orthogonal.** Assume $\mathbf{P}^2 = \mathbf{P}$ and $\mathbf{P} = \mathbf{P}^\top$. Then

$$
(\mathbf{x}-\mathbf{P}\mathbf{x})^\top\mathbf{P}\mathbf{y} = \mathbf{x}^\top(\mathbf{I}-\mathbf{P})^\top\mathbf{P}\mathbf{y} = \mathbf{x}^\top(\mathbf{I}-\mathbf{P})\mathbf{P}\mathbf{y} = \mathbf{x}^\top(\mathbf{P}-\mathbf{P}^2)\mathbf{y} = 0
$$
:::

So the best map for a fixed subspace is the orthogonal projection onto it, a matrix of rank $\dim(U)$ that is both

$$
\mathbf{P}^2 = \mathbf{P} \quad (\text{idempotent}), \qquad \mathbf{P} = \mathbf{P}^\top \quad (\text{symmetric})
$$

All that remains is to write the matrix down, building up from the simplest case.

### A single line

The orthogonal projection of $\mathbf{x}$ onto the line spanned by a non-zero $\mathbf{a}$ is

$$
\mathbf{P}\mathbf{x} = \frac{\mathbf{a}\mathbf{a}^\top}{\mathbf{a}^\top\mathbf{a}}\mathbf{x}, \qquad \mathbf{P} = \frac{\mathbf{a}\mathbf{a}^\top}{\mathbf{a}^\top\mathbf{a}}
$$

![A vector projected onto a line, the projection landing at the foot of a perpendicular dropped from the vector's tip.](../../../assets/linear-autoencoders/vector-projection.png)

Rescaling the direction to a unit vector $\mathbf{u}$ removes the normalization, since $\mathbf{u}^\top\mathbf{u} = 1$, leaving a clean outer product:

$$
\mathbf{P} = \mathbf{u}\mathbf{u}^\top, \qquad \mathbf{P}\mathbf{x} = \mathbf{u}\mathbf{u}^\top\mathbf{x} = (\mathbf{u}^\top\mathbf{x})\,\mathbf{u}
$$

The coefficient $\mathbf{u}^\top\mathbf{x}$ is the signed length of $\mathbf{x}$ along $\mathbf{u}$, and $\lVert\mathbf{P}\mathbf{x}\rVert = |\mathbf{u}^\top\mathbf{x}| \leq \lVert\mathbf{x}\rVert$, so a projection never lengthens a vector.

### A general basis

A $d$-dimensional subspace works the same way, with the normalization becoming a matrix. Collect a basis of $U$ as the columns of $\mathbf{V}$, so $U = \mathrm{span}(\mathbf{V})$ and every point of $U$ is $\mathbf{V}\mathbf{c}$ for coordinates $\mathbf{c} \in \mathbb{R}^d$. The projection is the $\mathbf{V}\mathbf{c}$ closest to $\mathbf{x}$, so $\mathbf{c}$ minimizes $\lVert\mathbf{x}-\mathbf{V}\mathbf{c}\rVert^2$, and setting the gradient to zero gives the [[least-squares|normal equations]]:

$$
\begin{aligned}
\mathbf{V}^\top(\mathbf{x} - \mathbf{V}\mathbf{c}) = \mathbf{0}
&\implies \mathbf{V}^\top\mathbf{V}\mathbf{c} = \mathbf{V}^\top\mathbf{x} \\
&\implies \mathbf{c} = (\mathbf{V}^\top\mathbf{V})^{-1}\mathbf{V}^\top\mathbf{x}
\end{aligned}
$$

The decoder maps those coordinates back, $\mathbf{P}\mathbf{x} = \mathbf{V}\mathbf{c}$, giving

$$
\mathbf{P} = \mathbf{V}(\mathbf{V}^\top\mathbf{V})^{-1}\mathbf{V}^\top = \mathbf{V}\mathbf{V}^+, \qquad \mathbf{V}^+ = (\mathbf{V}^\top\mathbf{V})^{-1}\mathbf{V}^\top
$$

For an autoencoder this is $\mathbf{P} = \mathbf{V}\mathbf{W}$ again, with encoder $\mathbf{W} = \mathbf{V}^+$ reading off coordinates and decoder $\mathbf{V}$ rebuilding. The matrix $\mathbf{V}^+$ is the left [[moore-penrose-pseudoinverse|Moore-Penrose pseudoinverse]] of $\mathbf{V}$, generalizing the line's $\frac{\mathbf{a}^\top}{\mathbf{a}^\top\mathbf{a}}$ to more than one direction.

:::proof The pseudoinverse form is the orthogonal projection onto U
First, $\mathbf{V}^+$ is well defined: the columns of $\mathbf{V}$ are independent, so $\mathrm{rank}(\mathbf{V}^\top\mathbf{V}) = \mathrm{rank}(\mathbf{V}) = d$ and the $d \times d$ matrix $\mathbf{V}^\top\mathbf{V}$ is invertible. Now check the three properties.

**Projects onto $U$:** applying $\mathbf{P}$ to $\mathbf{V}$ fixes its columns,

$$
\mathbf{P}\mathbf{V} = \mathbf{V}(\mathbf{V}^\top\mathbf{V})^{-1}\mathbf{V}^\top\mathbf{V} = \mathbf{V}
$$

so by linearity $\mathbf{P}$ fixes every vector of $U$.

**Idempotency:** the inner factors collapse,

$$
\mathbf{P}^2 = \mathbf{V}(\mathbf{V}^\top\mathbf{V})^{-1}\underbrace{(\mathbf{V}^\top\mathbf{V})(\mathbf{V}^\top\mathbf{V})^{-1}}_{\mathbf{I}_d}\mathbf{V}^\top = \mathbf{P}
$$

**Symmetry:** transposing leaves it unchanged, using that $\mathbf{V}^\top\mathbf{V}$ is symmetric so its inverse is too,

$$
\mathbf{P}^\top = \mathbf{V}\big((\mathbf{V}^\top\mathbf{V})^{-1}\big)^\top\mathbf{V}^\top = \mathbf{V}(\mathbf{V}^\top\mathbf{V})^{-1}\mathbf{V}^\top = \mathbf{P}
$$
:::

### An orthonormal basis

Just as the unit vector tidied the line, an orthonormal basis tidies the general formula. Write $\mathbf{U}$ for the matrix whose columns are an orthonormal basis of $U$, so [[orthogonality|orthonormality]] means $\mathbf{U}^\top\mathbf{U} = \mathbf{I}_d$ and the inverse disappears:

$$
\mathbf{P} = \mathbf{U}(\mathbf{U}^\top\mathbf{U})^{-1}\mathbf{U}^\top = \mathbf{U}\mathbf{I}_d^{-1}\mathbf{U}^\top = \mathbf{U}\mathbf{U}^\top
$$

The encoder is then just $\mathbf{W} = \mathbf{U}^\top$, the coordinates are $\mathbf{U}^\top\mathbf{x}$, and

$$
\mathbf{P}\mathbf{x} = \sum_{i=1}^{d}(\mathbf{u}_i^\top\mathbf{x})\,\mathbf{u}_i
$$

is the sum of the line projections onto each basis direction.

The two products of $\mathbf{U}$ are worth pausing on. We have $\mathbf{U}^\top\mathbf{U} = \mathbf{I}_d$ because the columns are orthonormal, the $(i,j)$ entry being $\mathbf{u}_i^\top\mathbf{u}_j = \delta_{ij}$. The other product $\mathbf{U}\mathbf{U}^\top$ is **not** the identity: $\mathbf{U}$ is $D \times d$ with $d \leq D$, so $\mathbf{U}\mathbf{U}^\top$ has rank only $d$, and it is precisely the projection onto $U$. The two coincide only when $d = D$.

:::proof The orthonormal form is the orthogonal projection onto U
Each property follows from $\mathbf{U}^\top\mathbf{U} = \mathbf{I}_d$:

$$
\mathbf{P}\mathbf{U} = \mathbf{U}\mathbf{U}^\top\mathbf{U} = \mathbf{U}
\qquad
\mathbf{P}^2 = \mathbf{U}\underbrace{\mathbf{U}^\top\mathbf{U}}_{\mathbf{I}_d}\mathbf{U}^\top = \mathbf{P}
\qquad
\mathbf{P}^\top = (\mathbf{U}\mathbf{U}^\top)^\top = \mathbf{P}
$$
:::

### Tied versus untied weights

The two forms, $\mathbf{V}\mathbf{V}^+$ for a general basis and $\mathbf{U}\mathbf{U}^\top$ for an orthonormal one, are the two ways an autoencoder can carry the same projection. Which one it gets comes down to whether encoder and decoder keep independent parameters. Either way $\mathbf{P}$ is the same, only its split changes.

- **Untied weights.** With independent parameters the decoder $\mathbf{V}$ is some basis of $U$, and the risk-minimizing encoder is forced to be its pseudoinverse,

$$
\mathbf{W} = \mathbf{V}^+ = \arg\min_{\mathbf{W}} R(\mathbf{W},\mathbf{V}), \qquad R(\mathbf{W},\mathbf{V}) = \frac{1}{2}\mathbb{E}\big[\lVert\mathbf{x}-\mathbf{V}\mathbf{W}\mathbf{x}\rVert^2\big]
$$

  giving $\mathbf{P} = \mathbf{V}\mathbf{V}^+$. Once the basis is chosen the encoder is determined, so the remaining freedom is the subspace and the basis within it.

- **Tied weights.** Forcing $\mathbf{V} = \mathbf{W}^\top$ means that for $\mathbf{P} = \mathbf{V}\mathbf{V}^\top$ to be a projection the shared matrix must have orthonormal columns, $\mathbf{V}^\top\mathbf{V} = \mathbf{I}_d$, landing back on $\mathbf{P} = \mathbf{U}\mathbf{U}^\top$. A non-square matrix with orthonormal columns is called **semi-orthogonal**, so tying builds orthonormality in by hand.

## The best subspace

So far the data has not entered beyond centering. Which subspace gives the smallest risk?

Since $\mathbf{P}$ is an orthogonal projection, the reconstruction and the error are perpendicular for every point, so splitting $\mathbf{x} = \mathbf{P}\mathbf{x} + (\mathbf{x}-\mathbf{P}\mathbf{x})$ and applying Pythagoras:

$$
\lVert\mathbf{x}\rVert^2 = \lVert\mathbf{P}\mathbf{x}\rVert^2 + \lVert\mathbf{x}-\mathbf{P}\mathbf{x}\rVert^2
\qquad\Longrightarrow\qquad
\lVert\mathbf{x}-\mathbf{P}\mathbf{x}\rVert^2 = \lVert\mathbf{x}\rVert^2 - \lVert\mathbf{P}\mathbf{x}\rVert^2
$$

The input length is fixed, so reconstructing well means keeping the projection as long as possible. Averaging:

$$
R(\mathbf{P}) = \frac{1}{2}\mathbb{E}\big[\lVert\mathbf{x}\rVert^2\big] - \frac{1}{2}\mathbb{E}\big[\lVert\mathbf{P}\mathbf{x}\rVert^2\big]
$$

Both expected squared lengths are **variances**. The [[variance|variance]] of a random vector is $\mathrm{Var}[\mathbf{z}] = \mathbb{E}\big[\lVert\mathbf{z}-\mathbb{E}[\mathbf{z}]\rVert^2\big]$, the average squared distance from its mean. For centered data the first term is the variance of the data,

$$
\mathrm{Var}[\mathbf{x}] = \mathbb{E}\big[\lVert\mathbf{x}-\mathbb{E}[\mathbf{x}]\rVert^2\big] = \mathbb{E}\big[\lVert\mathbf{x}\rVert^2\big]
$$

and the second is the variance of the projected data, since $\mathbf{P}$ moves outside the expectation:

$$
\mathrm{Var}[\mathbf{P}\mathbf{x}] = \mathbb{E}\big[\lVert\mathbf{P}\mathbf{x}-\mathbf{P}\,\mathbb{E}[\mathbf{x}]\rVert^2\big] = \mathbb{E}\big[\lVert\mathbf{P}\mathbf{x}\rVert^2\big]
$$

So

$$
R(\mathbf{P}) = \frac{1}{2}\Big(\underbrace{\mathrm{Var}[\mathbf{x}]}_{\text{const}} - \mathrm{Var}[\mathbf{P}\mathbf{x}]\Big)
$$

The first term does not depend on $\mathbf{P}$, so **minimizing the reconstruction loss is exactly maximizing the variance of the projected data**. This is why autoencoders do PCA: PCA is defined as the projection maximizing projected variance, and minimizing reconstruction error has just been shown to amount to the same thing. The projection losing the least information is the one keeping the data most spread out.

![Two-dimensional data projected onto a low-variance direction, collapsing two clusters together, beside the same data projected onto the maximum-variance direction, which keeps them apart.](../../../assets/linear-autoencoders/pca-variance.webp)

### Reduction to the covariance matrix

Maximizing $\mathrm{Var}[\mathbf{P}\mathbf{x}]$ still looks as though it could depend on the data in complicated ways. It does not. Writing the squared norm as a dot product and using that $\mathbf{P}$ is symmetric and idempotent, so $\mathbf{P}^\top\mathbf{P} = \mathbf{P}$:

$$
\mathrm{Var}[\mathbf{P}\mathbf{x}] = \mathbb{E}\big[(\mathbf{P}\mathbf{x})^\top(\mathbf{P}\mathbf{x})\big] = \mathbb{E}\big[\mathbf{x}^\top\mathbf{P}^\top\mathbf{P}\mathbf{x}\big] = \mathbb{E}\big[\mathbf{x}^\top\mathbf{P}\mathbf{x}\big]
$$

The scalar $\mathbf{x}^\top\mathbf{P}\mathbf{x}$ tangles projection and data together, and two small tricks separate them. A scalar equals its own trace, and the trace can be cycled, $\mathrm{tr}(\mathbf{A}\mathbf{B}) = \mathrm{tr}(\mathbf{B}\mathbf{A})$:

$$
\mathbf{x}^\top\mathbf{P}\mathbf{x} = \mathrm{tr}(\mathbf{x}^\top\mathbf{P}\mathbf{x}) = \mathrm{tr}(\mathbf{P}\,\mathbf{x}\mathbf{x}^\top)
$$

Now the data appears only in the outer product. The trace is linear, so it commutes with expectation, and $\mathbf{P}$ moves outside:

$$
\mathrm{Var}[\mathbf{P}\mathbf{x}] = \mathbb{E}\big[\mathrm{tr}(\mathbf{P}\,\mathbf{x}\mathbf{x}^\top)\big] = \mathrm{tr}\big(\mathbf{P}\,\mathbb{E}[\mathbf{x}\mathbf{x}^\top]\big)
$$

The projected variance depends on the data through the single matrix $\mathbb{E}[\mathbf{x}\mathbf{x}^\top]$, which is exactly the [[covariance|covariance matrix]] $\boldsymbol{\Sigma}$. In general

$$
\boldsymbol{\Sigma} = \mathbb{E}\big[(\mathbf{x}-\mathbb{E}[\mathbf{x}])(\mathbf{x}-\mathbb{E}[\mathbf{x}])^\top\big]
$$

whose $(j,k)$ entry is the covariance between coordinates $j$ and $k$, recording how the data varies and co-varies along every pair of directions. For centered data the subtractions vanish:

$$
\boldsymbol{\Sigma} = \mathbb{E}[\mathbf{x}\mathbf{x}^\top] \in \mathbb{R}^{D \times D}
$$

estimated from the sample as $\hat{\boldsymbol{\Sigma}} = \frac{1}{n}\sum_{i=1}^{n}\mathbf{x}_i\mathbf{x}_i^\top$, or with the unbiased $\frac{1}{n-1}$. It is symmetric, which is clear from the outer product, and [[matrix-definiteness|positive semi-definite]].

:::proof The covariance matrix is positive semi-definite
We need $\mathbf{v}^\top\boldsymbol{\Sigma}\mathbf{v} \geq 0$ for every $\mathbf{v}$. Substituting and pulling the fixed vector inside the expectation,

$$
\mathbf{v}^\top\boldsymbol{\Sigma}\mathbf{v} = \mathbf{v}^\top\mathbb{E}[\mathbf{x}\mathbf{x}^\top]\mathbf{v} = \mathbb{E}\big[\mathbf{v}^\top\mathbf{x}\,\mathbf{x}^\top\mathbf{v}\big] = \mathbb{E}\big[(\mathbf{v}^\top\mathbf{x})^2\big] \geq 0
$$

the expectation of a square. The quantity $\mathbf{v}^\top\boldsymbol{\Sigma}\mathbf{v} = \mathrm{Var}[\mathbf{v}^\top\mathbf{x}]$ is the variance of the data along $\mathbf{v}$, so this just says a variance cannot be negative.

Two other routes reach the same place. Each rank-one term $\mathbf{x}\mathbf{x}^\top$ is itself positive semi-definite and $\boldsymbol{\Sigma}$ is an average of them, and any non-negative combination of PSD matrices is PSD. Or the sample estimate $\hat{\boldsymbol{\Sigma}} = \frac{1}{n}\mathbf{X}^\top\mathbf{X}$ is a Gram matrix, and every Gram matrix is PSD by $\mathbf{v}^\top\mathbf{A}^\top\mathbf{A}\mathbf{v} = \lVert\mathbf{A}\mathbf{v}\rVert^2 \geq 0$.

Symmetric and PSD means all eigenvalues are real and non-negative, which is what we rely on below when they turn out to be the retained variances.
:::

Substituting back gives the risk in terms of $\boldsymbol{\Sigma}$ alone:

$$
R(\mathbf{P}) = \frac{1}{2}\mathrm{Var}[\mathbf{x}] - \frac{1}{2}\mathrm{tr}(\mathbf{P}\boldsymbol{\Sigma}) = -\frac{1}{2}\mathrm{tr}(\mathbf{P}\boldsymbol{\Sigma}) + \text{const}
$$

So the optimal projection depends on the data only through $\boldsymbol{\Sigma}$, together with the mean used for centering. In statistical language $\boldsymbol{\Sigma}$ is a **sufficient statistic** for the problem: it captures everything needed to evaluate and minimize the risk, and nothing else about the distribution matters.

## The PCA theorem

The problem is now a single optimization: maximize $\mathrm{tr}(\mathbf{P}\boldsymbol{\Sigma})$ over rank-$d$ orthogonal projections $\mathbf{P} = \mathbf{U}\mathbf{U}^\top$. The answer is built from the [[eigenvalues-and-eigenvectors|eigenvectors]] of $\boldsymbol{\Sigma}$, and looking at the eigenstructure of both matrices shows why they appear at all.

**The projection side.** A rank-$d$ orthogonal projection leaves every direction of $U$ untouched, $\mathbf{P}\mathbf{u}_i = \mathbf{u}_i$, and annihilates everything orthogonal to it. Its eigenvalues are $1$ on the subspace it keeps and $0$ on the complement, so choosing the projection is choosing which $d$-dimensional subspace receives the eigenvalue $1$.

:::proof The eigenvalues of a projection are 0 or 1
Suppose $\mathbf{P}\mathbf{v} = \lambda\mathbf{v}$ with $\mathbf{v} \neq \mathbf{0}$. Applying $\mathbf{P}$ again and using idempotency,

$$
\lambda\mathbf{v} = \mathbf{P}\mathbf{v} = \mathbf{P}^2\mathbf{v} = \mathbf{P}(\lambda\mathbf{v}) = \lambda\mathbf{P}\mathbf{v} = \lambda^2\mathbf{v}
$$

so $\lambda^2 = \lambda$, forcing $\lambda \in \{0,1\}$. The eigenvectors with eigenvalue $1$ span the image that $\mathbf{P}$ keeps, and those with eigenvalue $0$ span the kernel it discards.
:::

**The covariance side.** Which subspace should get the eigenvalue $1$? It may seem odd that the eigenvectors of $\boldsymbol{\Sigma}$ answer this, since variance maximization never mentioned them. Two facts explain it.

First, take the simplest case of a single unit direction $\mathbf{v}$. The variance retained is

$$
\mathrm{Var}[\mathbf{P}\mathbf{x}] = \mathrm{tr}(\mathbf{v}\mathbf{v}^\top\boldsymbol{\Sigma}) = \mathbf{v}^\top\boldsymbol{\Sigma}\mathbf{v}
$$

the [[eigendecomposition|Rayleigh quotient]] of $\boldsymbol{\Sigma}$. Among unit vectors it is maximized by the leading eigenvector, where it equals the largest eigenvalue. So the single best direction is the top eigenvector of $\boldsymbol{\Sigma}$.

Second, eigenvectors of a symmetric matrix belonging to distinct eigenvalues are orthogonal, so the leading eigenvectors automatically form the orthonormal basis needed for higher-dimensional projections.

:::proof Eigenvectors of a symmetric matrix are orthogonal
Let $\boldsymbol{\Sigma}\mathbf{u} = \lambda\mathbf{u}$ and $\boldsymbol{\Sigma}\mathbf{u}' = \lambda'\mathbf{u}'$ with $\lambda \neq \lambda'$. Symmetry gives $(\boldsymbol{\Sigma}\mathbf{u})^\top\mathbf{u}' = \mathbf{u}^\top\boldsymbol{\Sigma}\mathbf{u}'$, so evaluating from both sides,

$$
\lambda\,\mathbf{u}^\top\mathbf{u}' = (\boldsymbol{\Sigma}\mathbf{u})^\top\mathbf{u}' = \mathbf{u}^\top\boldsymbol{\Sigma}\mathbf{u}' = \lambda'\,\mathbf{u}^\top\mathbf{u}'
$$

Hence $(\lambda-\lambda')\mathbf{u}^\top\mathbf{u}' = 0$, and since $\lambda \neq \lambda'$, $\mathbf{u}^\top\mathbf{u}' = 0$.
:::

:::theorem PCA theorem
The rank-$d$ projection minimizing the squared reconstruction loss on centered data is the orthogonal projection onto the span of the $d$ principal eigenvectors of the covariance matrix $\boldsymbol{\Sigma} = \mathbb{E}[\mathbf{x}\mathbf{x}^\top]$. That is, the optimal $\mathbf{P} = \mathbf{U}\mathbf{U}^\top$ where the columns of $\mathbf{U}$ are $d$ orthonormal eigenvectors of $\boldsymbol{\Sigma}$ belonging to its $d$ largest eigenvalues.
:::

The single-direction argument is only a heuristic for the full problem, so here is the proof, in two steps.

### The diagonal case

Suppose the covariance is already diagonal,

$$
\boldsymbol{\Sigma} = \boldsymbol{\Lambda} = \mathrm{diag}(\lambda_1,\dots,\lambda_D), \qquad \lambda_1 \geq \lambda_2 \geq \cdots \geq \lambda_D \geq 0
$$

which means the coordinates are uncorrelated and $\lambda_j$ is the variance of coordinate $j$. The answer is intuitive: project onto the $d$ axes with the largest variances,

$$
\mathbf{P} = \sum_{i=1}^{d}\mathbf{e}_i\mathbf{e}_i^\top = \begin{bmatrix}\mathbf{I}_d & 0 \\ 0 & 0\end{bmatrix}
$$

:::proof The diagonal case
The standard basis vectors are eigenvectors of any diagonal matrix and are orthonormal, and ordering the diagonal decreasingly orders them by principality. It remains to show that the first $d$ maximize the variance. Maximizing over $\mathbf{U}$ with $\mathbf{U}^\top\mathbf{U} = \mathbf{I}_d$:

$$
\mathrm{Var}[\mathbf{P}\mathbf{x}] = \mathrm{tr}(\mathbf{U}\mathbf{U}^\top\boldsymbol{\Lambda}) = \sum_{i=1}^{D}\lambda_i\underbrace{\sum_{j=1}^{d}u_{ij}^2}_{\gamma_i}
$$

Two facts pin the weights down. First $\gamma_i \leq 1$, because $\gamma_i = \lVert\mathbf{P}\mathbf{e}_i\rVert^2$ and a projection is non-expansive. Second the total is fixed,

$$
\sum_{i=1}^{D}\gamma_i = \sum_{i,j}u_{ij}^2 = \lVert\mathbf{U}\rVert_F^2 = \mathrm{tr}(\mathbf{U}^\top\mathbf{U}) = \mathrm{tr}(\mathbf{I}_d) = d
$$

So we are spreading a total weight of $d$ across $\gamma_i \in [0,1]$ to maximize $\sum_i\lambda_i\gamma_i$ with the $\lambda_i$ sorted decreasingly. The maximum puts all the weight on the largest eigenvalues, $\gamma_1 = \cdots = \gamma_d = 1$ and the rest zero, achieved by taking the first $d$ standard basis vectors.
:::

The maximum attained is $\sum_{i=1}^{d}\lambda_i$, the sum of the $d$ largest variances. For a single line, $d = 1$, it is the largest eigenvalue.

If some eigenvalues are equal, the choice of axes within that tied block is not unique: any orthonormal basis of the corresponding eigenspace does equally well. That is the first hint that the solution determines a **subspace** rather than a basis.

### The general case via the spectral theorem

For a general covariance the [[eigendecomposition|spectral theorem]] reduces to the diagonal case. Since $\boldsymbol{\Sigma}$ is symmetric and positive semi-definite it is diagonalized by an orthogonal matrix,

$$
\boldsymbol{\Sigma} = \mathbf{Q}\boldsymbol{\Lambda}\mathbf{Q}^\top, \qquad \boldsymbol{\Lambda} = \mathrm{diag}(\lambda_1,\dots,\lambda_D), \quad \lambda_1 \geq \cdots \geq \lambda_D \geq 0
$$

whose columns are the orthonormal eigenvectors of $\boldsymbol{\Sigma}$ ordered by decreasing eigenvalue. In this eigenbasis the action of $\boldsymbol{\Sigma}$ is a coordinate-wise scaling: the coordinates of $\boldsymbol{\Sigma}\mathbf{x}$ are $\mathbf{Q}^\top\boldsymbol{\Sigma}\mathbf{x} = \boldsymbol{\Lambda}\mathbf{Q}^\top\mathbf{x}$, so the $i$-th is $\lambda_i(\mathbf{q}_i^\top\mathbf{x})$. The optimal projection is

$$
\mathbf{P} = \mathbf{U}\mathbf{U}^\top, \qquad \mathbf{U} = \mathbf{Q}\begin{bmatrix}\mathbf{I}_d \\ 0\end{bmatrix}
$$

the first $d$ columns of $\mathbf{Q}$, the principal eigenvectors of $\boldsymbol{\Sigma}$.

:::proof The general case
Substitute the decomposition and cycle the trace,

$$
\mathrm{Var}[\mathbf{P}\mathbf{x}] = \mathrm{tr}\big(\mathbf{U}\mathbf{U}^\top\mathbf{Q}\boldsymbol{\Lambda}\mathbf{Q}^\top\big) = \mathrm{tr}\big((\mathbf{Q}^\top\mathbf{U})(\mathbf{Q}^\top\mathbf{U})^\top\boldsymbol{\Lambda}\big)
$$

Setting $\tilde{\mathbf{U}} = \mathbf{Q}^\top\mathbf{U}$ this is exactly the diagonal problem, and $\tilde{\mathbf{U}}$ still has orthonormal columns since $\tilde{\mathbf{U}}^\top\tilde{\mathbf{U}} = \mathbf{U}^\top\mathbf{Q}\mathbf{Q}^\top\mathbf{U} = \mathbf{I}_d$. Its maximizer is $\tilde{\mathbf{U}} = \begin{bmatrix}\mathbf{I}_d \\ 0\end{bmatrix}$, and multiplying by $\mathbf{Q}$ gives the first $d$ eigenvectors of $\boldsymbol{\Sigma}$.
:::

### Subspace, not basis

There is an important subtlety. The linear autoencoder recovers the principal **subspace**, but not necessarily the PCA **basis**, the individual principal eigenvectors. The optimal $\mathbf{P} = \mathbf{V}\mathbf{V}^+$ can use any basis of the subspace, and the factorization $\mathbf{P} = \mathbf{V}\mathbf{W}$ is not identifiable. So a trained linear autoencoder gives the right subspace but generally a rotated, non-orthonormal basis inside it, not the ordered principal components. Recovering those needs a further diagonalization, for example an eigendecomposition of the covariance.

This also settles the [earlier question](#uniqueness-of-the-solution) about uniqueness. The projection, and with it the principal subspace, is unique exactly when there is a strict gap $\lambda_d > \lambda_{d+1}$ at the cutoff. If the two are equal, any $d$-dimensional subspace inside that tied block retains the same variance and the optimal $\mathbf{P}$ is no longer unique.

## Learning algorithms

The optimum is built from the principal eigenvectors of the covariance. There are several ways to compute it, trading accuracy, scalability, and how much of the spectrum is needed.

### Eigendecomposition

The direct approach forms the covariance and diagonalizes it, at a cost of $O(nD^2)$ to estimate the covariance plus $O(D^3)$ for the eigendecomposition. The cubic term is the bottleneck and becomes prohibitive for large $D$. It is also wasteful when only $d \ll D$ components are wanted, since the whole spectrum is computed and most of it thrown away.

### Power method

The **power method** computes just the principal eigenvector, the direction of largest variance. It rests on what multiplying by $\boldsymbol{\Sigma}$ does to a vector: in the eigenbasis, multiplication scales each component by its eigenvalue, so components along large-variance directions grow fastest. Repeating amplifies the dominant direction, and renormalizing keeps the vector at unit length so it neither blows up nor vanishes. From a random unit start,

$$
\mathbf{v}^{(t+1)} = \frac{\boldsymbol{\Sigma}\mathbf{v}^{(t)}}{\lVert\boldsymbol{\Sigma}\mathbf{v}^{(t)}\rVert}
$$

and after enough steps the direction settles on the top eigenvector. This is not Gram-Schmidt, which orthogonalizes a set of vectors; here a single direction is amplified. Orthogonalization enters only later, at deflation.

:::proof Convergence of the power method
Let $\boldsymbol{\Sigma}$ have eigenvalues $\lambda_1 > \lambda_2 \geq \cdots \geq \lambda_D \geq 0$ with orthonormal eigenvectors, assuming a strict gap so the top direction is unique. Expand the start vector in the eigenbasis, $\mathbf{v}^{(0)} = \sum_i \alpha_i\mathbf{u}_i$, with $\alpha_1 \neq 0$, true with probability one for a random start.

Renormalization only rescales, so the direction can be tracked by applying $\boldsymbol{\Sigma}^k$ alone. Each application scales the $i$-th component by $\lambda_i^k$:

$$
\boldsymbol{\Sigma}^k\mathbf{v}^{(0)} = \sum_i \alpha_i\lambda_i^k\mathbf{u}_i = \lambda_1^k\left(\alpha_1\mathbf{u}_1 + \sum_{i>1}\alpha_i\left(\frac{\lambda_i}{\lambda_1}\right)^k\mathbf{u}_i\right)
$$

Because $\lambda_i/\lambda_1 < 1$ for every $i > 1$, each ratio raised to the $k$ tends to zero, so every term but the first dies away and the bracket converges to $\alpha_1\mathbf{u}_1$. The closer $\lambda_2/\lambda_1$ is to one, the slower the decay, so the separation of the top eigenvalue decides how many iterations are needed.
:::

Once converged, the eigenvalue is cheap: it is the Rayleigh quotient $\lambda_1 = \mathbf{u}_1^\top\boldsymbol{\Sigma}\mathbf{u}_1$, or the norm just before the last renormalization, one extra matrix-vector product at $O(D^2)$ rather than a cubic decomposition. Further eigenvectors come from **deflation**, subtracting the contribution just found and rerunning on

$$
\boldsymbol{\Sigma}_2 = \boldsymbol{\Sigma} - \lambda_1\mathbf{u}_1\mathbf{u}_1^\top
$$

which zeroes the top eigenvalue and leaves the rest untouched, since in the eigenbasis $\mathrm{diag}(\lambda_1,\lambda_2,\dots) \mapsto \mathrm{diag}(0,\lambda_2,\dots)$, so the new principal eigenvector is the old second one.

Each matrix-vector product costs $O(D^2)$, so $T$ iterations for one component cost $O(TD^2)$ and the top $d$ components $O(TdD^2)$, plus $O(nD^2)$ to form the covariance. Against the $O(D^3)$ of a full eigendecomposition this wins exactly when $Td \ll D$, meaning few components and fast convergence. The iteration count is set by a tolerance rather than fixed in advance, stopping once the vector barely moves. A well-separated top eigenvalue needs tens of iterations, a small gap many more.

### Gradient descent

The most generic approach treats the autoencoder as a neural network and trains it by [[gradient-descent|gradient descent]]. We need the gradient of the single-example loss $L(\mathbf{x};\mathbf{P}) = \frac{1}{2}\lVert\mathbf{x}-\mathbf{P}\mathbf{x}\rVert^2$. Expanding as a trace,

$$
L(\mathbf{x};\mathbf{P}) = \frac{1}{2}\lVert\mathbf{x}\rVert^2 - \mathrm{tr}(\mathbf{P}\mathbf{x}\mathbf{x}^\top) + \frac{1}{2}\mathrm{tr}(\mathbf{P}^\top\mathbf{P}\mathbf{x}\mathbf{x}^\top)
$$

Differentiating term by term with the matrix rules $\frac{\partial}{\partial\mathbf{A}}\mathrm{tr}(\mathbf{A}\mathbf{B}) = \mathbf{B}^\top$ and $\frac{\partial}{\partial\mathbf{A}}\mathrm{tr}(\mathbf{A}^\top\mathbf{A}\mathbf{B}) = \mathbf{A}(\mathbf{B}+\mathbf{B}^\top)$: the first term is constant, the second gives $\mathbf{x}\mathbf{x}^\top$, and the third, with $\mathbf{B} = \mathbf{x}\mathbf{x}^\top$ symmetric so $\mathbf{B}+\mathbf{B}^\top = 2\mathbf{x}\mathbf{x}^\top$, gives $\mathbf{P}\mathbf{x}\mathbf{x}^\top$. Together,

$$
\nabla_{\mathbf{P}}L(\mathbf{x};\mathbf{P}) = -\mathbf{x}\mathbf{x}^\top + \mathbf{P}\mathbf{x}\mathbf{x}^\top = (\mathbf{P}-\mathbf{I})\mathbf{x}\mathbf{x}^\top
$$

But the updates act on $\mathbf{W}$ and $\mathbf{V}$, not on $\mathbf{P} = \mathbf{V}\mathbf{W}$. The chain rule propagates the gradient through the product, multiplying on the left by $\mathbf{V}^\top$ for $\mathbf{W}$ and on the right by $\mathbf{W}^\top$ for $\mathbf{V}$:

$$
\nabla_{\mathbf{W}}L = \mathbf{V}^\top(\mathbf{P}-\mathbf{I})\mathbf{x}\mathbf{x}^\top,
\qquad
\nabla_{\mathbf{V}}L = (\mathbf{P}-\mathbf{I})\mathbf{x}\mathbf{x}^\top\mathbf{W}^\top
$$

A dimension check confirms each gradient matches the matrix it updates: $\nabla_{\mathbf{W}}L$ is $d \times D$ and $\nabla_{\mathbf{V}}L$ is $D \times d$.

Full-batch gradient descent averages over all $n$ points and steps against it with learning rate $\eta > 0$:

$$
\mathbf{W} \leftarrow \mathbf{W} - \eta\frac{1}{n}\sum_{i=1}^{n}\nabla_{\mathbf{W}}L(\mathbf{x}_i),
\qquad
\mathbf{V} \leftarrow \mathbf{V} - \eta\frac{1}{n}\sum_{i=1}^{n}\nabla_{\mathbf{V}}L(\mathbf{x}_i)
$$

Each step sweeps the dataset, so the cost grows with $n$. [[gradient-descent#stochastic-gradient-descent|Stochastic gradient descent]] estimates the gradient from a single point or a small batch of size $k$ instead, at a per-step cost of $O((d+k)D^2)$, now independent of $n$. That scales, and it lets all the tooling of deep learning be reused, at the price of the usual caveats about step sizes and convergence.
