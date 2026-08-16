---
title: Inner product
type: concept
created: 2026-07-17
updated: 2026-08-11
tags: [linear-algebra, math]
status: mature
sources: ["src:3335e81c5c", "src:4f3b39dc41"]
---

# Inner product

The [[vectors|vector]] operations seen so far, addition and scalar multiplication, never multiply two vectors together. This page introduces the dot product, the most common way to multiply vectors, and builds the geometric toolkit on top of it: lengths (norms), angles, orthogonality, and two inequalities that show up constantly in analysis and machine learning.

## The dot product

The **dot product**, also called the **inner product**, takes two vectors of the same dimension and returns a single number. Writing the first vector as a row via the transpose, it is computed exactly like a $1 \times n$ times $n \times 1$ [[matrix-multiplication|matrix product]]. For $\mathbf{x}, \mathbf{y} \in \mathbb{R}^n$:

$$
\langle \mathbf{x}, \mathbf{y} \rangle = \mathbf{x} \cdot \mathbf{y} = \mathbf{x}^\top\mathbf{y} = \begin{bmatrix} x_1 & x_2 & \dots & x_n \end{bmatrix} \begin{bmatrix} y_1 \\ y_2 \\ \vdots \\ y_n \end{bmatrix} = x_1y_1 + x_2y_2 + \dots + x_ny_n = \sum_{i=1}^n x_iy_i
$$

The notation $\langle \mathbf{x}, \mathbf{y} \rangle$ is common in more abstract settings, while $\mathbf{x} \cdot \mathbf{y}$ and $\mathbf{x}^\top\mathbf{y}$ emphasize the computational view. Because the result is a scalar, the dot product is also called the **scalar product**, not to be confused with scalar multiplication.

:::example
$$
\begin{bmatrix} 1 \\ 2 \\ 3 \end{bmatrix} \cdot \begin{bmatrix} 4 \\ 5 \\ 6 \end{bmatrix} = 1 \cdot 4 + 2 \cdot 5 + 3 \cdot 6 = 4 + 10 + 18 = 32
$$
:::

Unlike matrix multiplication in general, the dot product is commutative: the order of the two vectors does not matter.

:::note Why is the dot product commutative?
Each component pair is multiplied together, and multiplication of real numbers is commutative, so both orders produce the same sum:

$$
\mathbf{x} \cdot \mathbf{y} = \sum_{i=1}^n x_iy_i = \sum_{i=1}^n y_ix_i = \mathbf{y} \cdot \mathbf{x}
$$

In the transpose view this says $\mathbf{x}^\top\mathbf{y} = \mathbf{y}^\top\mathbf{x}$, since the two row-column products pair up exactly the same components.
:::

Two more properties are worth internalizing. Scalars can be factored out freely:

$$
s\mathbf{x} \cdot \mathbf{y} = s(\mathbf{x} \cdot \mathbf{y}) = \mathbf{x} \cdot s\mathbf{y}
$$

and the dot product distributes over addition:

$$
\mathbf{x} \cdot (\mathbf{y} + \mathbf{z}) = \mathbf{x} \cdot \mathbf{y} + \mathbf{x} \cdot \mathbf{z}
$$

:::proof
Expand the definition and split the sum:

$$
\begin{aligned}
\mathbf{x} \cdot (\mathbf{y} + \mathbf{z}) &= \sum_{i=1}^n x_i(y_i + z_i) \\
&= \sum_{i=1}^n (x_iy_i + x_iz_i) \\
&= \sum_{i=1}^n x_iy_i + \sum_{i=1}^n x_iz_i \\
&= \mathbf{x} \cdot \mathbf{y} + \mathbf{x} \cdot \mathbf{z}
\end{aligned}
$$
:::

Finally, the dot product of a vector with itself is never negative, since it is a sum of squares:

$$
\mathbf{x} \cdot \mathbf{x} = \sum_{i=1}^n x_i^2 \geq 0
$$

with equality exactly when $\mathbf{x} = \mathbf{0}$. This fact is what makes the Euclidean norm below well defined.

## Beyond the dot product

The three properties just collected, commutativity, distributing over addition with scalars pulling out, and a strictly positive self-product, are not accidents of the formula $\sum_i x_i y_i$. They are taken as the definition of an inner product on any [[vector-spaces|vector space]]. An **inner product** on a real vector space $V$ is any map $\langle \cdot, \cdot \rangle : V \times V \to \mathbb{R}$ that is

- **symmetric**: $\langle \mathbf{u}, \mathbf{v} \rangle = \langle \mathbf{v}, \mathbf{u} \rangle$;
- **linear in its first argument**: $\langle a\mathbf{u} + b\mathbf{w}, \mathbf{v} \rangle = a\langle \mathbf{u}, \mathbf{v} \rangle + b\langle \mathbf{w}, \mathbf{v} \rangle$ (symmetry carries this to the second argument too);
- **positive-definite**: $\langle \mathbf{v}, \mathbf{v} \rangle > 0$ for every $\mathbf{v} \neq \mathbf{0}$.

A vector space carrying such a map is an **inner product space**. The dot product is the standard inner product on $\mathbb{R}^n$, but it is not the only one. (Over a complex vector space the first axiom becomes *conjugate* symmetry, $\langle \mathbf{u}, \mathbf{v} \rangle = \overline{\langle \mathbf{v}, \mathbf{u} \rangle}$, precisely so that $\langle \mathbf{v}, \mathbf{v} \rangle$ stays real and positive and can still be a squared length.)

The reason to name the abstraction is that everything on the rest of this page, the induced norm $\lVert \mathbf{v} \rVert = \sqrt{\langle \mathbf{v}, \mathbf{v} \rangle}$, angles, orthogonality, and the Cauchy-Schwarz and triangle inequalities, is derived from those three axioms alone and never from the component formula. So it all holds verbatim for any inner product, on any vector space.

:::example An inner product on functions
The [[vector-spaces|vector space]] $C[a,b]$ of continuous functions has no finite basis, yet it carries an inner product just as $\mathbb{R}^n$ does:

$$
\langle f, g \rangle = \int_a^b f(x)\,g(x)\,dx .
$$

It is symmetric and linear because the integral is, and positive-definite because $\langle f, f \rangle = \int_a^b f(x)^2\,dx \ge 0$ vanishes only for $f \equiv 0$. Its induced norm $\lVert f \rVert = \sqrt{\int_a^b f(x)^2\,dx}$ measures the size of a function, and two functions count as orthogonal when $\int_a^b f g = 0$, the relation underneath Fourier series. The dot product is the discrete shadow of this integral: replace the integral by a finite sum and functions by their sampled values.
:::

## Norms

A **norm** is a function $\lVert \cdot \rVert$ that assigns each vector a real number, intuitively its length, and satisfies a short list of properties:

- it is non-negative, assigning every vector a length of zero or more
- it is definite: $\lVert\mathbf{x}\rVert = 0$ if and only if $\mathbf{x} = \mathbf{0}$
- it is absolutely scalable: $\lVert s\mathbf{x} \rVert = |s|\,\lVert\mathbf{x}\rVert$ for any $s \in \mathbb{R}$, so scaling a vector scales its length by the absolute value of the scalar
- it satisfies the triangle inequality, which is proved later on this page

There are many norms, but the most common are the $L_1$ and $L_2$ norms, also known as the Manhattan and Euclidean norms, and the $L_p$ norm generalizes both. The subscript marks the type, as in $\lVert\mathbf{x}\rVert_1$ or $\lVert\mathbf{x}\rVert_2$, and when the subscript is omitted the $L_2$ norm is meant.

### The Manhattan norm

The **Manhattan norm** or **$L_1$ norm** is the sum of the [[absolute-value|absolute values]] of the components:

$$
\lVert\mathbf{x}\rVert_1 = |x_1| + |x_2| + \dots + |x_n| = \sum_{i=1}^n |x_i|
$$

The name comes from thinking of the vector as a journey between two points in a city with a grid layout: no matter which route you take along the streets, the distance travelled along the axes is always the same.

![Every staircase between the two corners costs the same, because only the axis-aligned distance is counted and a route that never doubles back spends four across and three up however it interleaves them.|440](../../../assets/inner-product/vector-manhattan-norm.webp)

:::example
For $\mathbf{x} = \begin{bmatrix} 1 \\ 2 \\ 3 \end{bmatrix}$:

$$
\lVert\mathbf{x}\rVert_1 = |1| + |2| + |3| = 6
$$
:::

### The Euclidean norm

The **Euclidean norm** or **$L_2$ norm** is the straight-line distance between two points. In 2D it is exactly the Pythagorean theorem, the length of the hypotenuse of the right-angled triangle formed by the components:

$$
\lVert\mathbf{x}\rVert_2 = \sqrt{x_1^2 + x_2^2 + \dots + x_n^2} = \sqrt{\sum_{i=1}^n x_i^2}
$$

![In the plane the length is the hypotenuse of the two components, which is Pythagoras applied once.|440](../../../assets/inner-product/vector-euclidean-norm.webp)

A third component costs nothing new. The first two give a diagonal across the base, and that diagonal together with the third component are themselves the legs of a right triangle, so Pythagoras applied a second time gives the length in space. Every further dimension adds one more term the same way.

![The base diagonal is the plane's answer for the first two components, and the space diagonal is Pythagoras applied again to that diagonal and the third. Nothing new is needed, which is why the formula simply grows a term.|500](../../../assets/inner-product/euclidean-norm-in-space.webp)

Comparing with the definition of the dot product shows that the Euclidean norm is the square root of the dot product of the vector with itself:

$$
\lVert\mathbf{x}\rVert_2 = \sqrt{\mathbf{x} \cdot \mathbf{x}} = \sqrt{\langle \mathbf{x}, \mathbf{x} \rangle}
$$

This is consistent: the norm must be non-negative, and the dot product of a vector with itself is always non-negative, so the square root always exists.

A vector is called a **unit vector** if its norm is one, $\lVert\mathbf{x}\rVert_2 = 1$. The set of all unit vectors in 2D forms a circle of radius one around the origin, the **unit circle**.

### The p-norm

The **$L_p$ norm** generalizes the previous two:

$$
\lVert\mathbf{x}\rVert_p = \left(|x_1|^p + |x_2|^p + \dots + |x_n|^p\right)^{\frac{1}{p}} = \left(\sum_{i=1}^n |x_i|^p\right)^{\frac{1}{p}}
$$

Arbitrary values of $p$ are rare in practice, where $p = 1$ and $p = 2$ dominate. One further case does see use, the **$L_\infty$ norm**, which simply takes the largest component in absolute value:

$$
\lVert\mathbf{x}\rVert_\infty = \max_i |x_i|
$$

The personality of each norm is visible in its unit circle, the set of vectors with norm one: a diamond for $L_1$, a circle for $L_2$, and a square for $L_\infty$.

![The same length one, measured three ways. Each outline is the set of vectors its norm calls unit, and they nest. The corners of the diamond are where a single component carries everything, which is the geometry behind an $L_1$ penalty preferring sparse answers.|440](../../../assets/inner-product/vector-norms.webp)

:::note Norms as regularization in machine learning
In machine learning these norms are used for regularization, limiting the size of the weights to prevent overfitting. An $L_1$ penalty tends to push individual weights all the way to zero, which gives sparse models. In linear regression this produces the lasso. A squared $L_2$ penalty shrinks weights smoothly toward zero and gives ridge regression in the linear case. In deep learning the related practice is weight decay, and modern optimizers such as AdamW apply it decoupled from the gradient update rather than treating it as an ordinary $L_2$ gradient term.
:::

:::example
For $\mathbf{x} = \begin{bmatrix} 1 \\ 2 \\ 3 \end{bmatrix}$, the $L_4$ norm is

$$
\lVert\mathbf{x}\rVert_4 = \left(|1|^4 + |2|^4 + |3|^4\right)^{\frac{1}{4}} = \left(1 + 16 + 81\right)^{\frac{1}{4}} = 98^{\frac{1}{4}} \approx 3.15
$$

and the $L_\infty$ norm is

$$
\lVert\mathbf{x}\rVert_\infty = \max\{|1|, |2|, |3|\} = 3
$$
:::

## Normalization

Normalizing a vector means scaling it so that its length becomes one, which is just division by a scalar. The normalized version of $\mathbf{x}$ is written with a hat:

$$
\hat{\mathbf{x}} = \frac{\mathbf{x}}{\lVert\mathbf{x}\rVert_2}
$$

The result points in the same direction as the original but has length one. Stripping away the length means a direction can be identified uniquely by a single vector, which makes it possible to compare vectors by direction alone, ignoring magnitude. All such normalized vectors are unit vectors, and placed at the origin in 2D their tips trace out the unit circle.

![Dividing by the length keeps the direction and throws the size away, so every normalized vector lands on the unit circle. What survives is exactly the part two vectors can be compared on when their magnitudes are beside the point.|460](../../../assets/inner-product/vector-normalization.webp)

## The angle between two vectors

What does the dot product actually measure? It is not just a formula, it encodes how two vectors point relative to each other. To see this, derive the relationship between the dot product and the angle between two vectors.

Since the angle between two vectors depends neither on their lengths nor on a simultaneous rotation of both, it is enough to look at the case $\mathbf{v} = \mathbf{e}_1$ and $\mathbf{w}$ a unit vector making an angle $\theta$ with it. Both have length one, and from trigonometry the components of $\mathbf{w}$ are $\cos(\theta)$ and $\sin(\theta)$. The triangle with hypotenuse $\lVert\mathbf{v} - \mathbf{w}\rVert$ has legs $\sin(\theta)$ and $1 - \cos(\theta)$, so the Pythagorean theorem gives:

$$
\begin{aligned}
\lVert\mathbf{v} - \mathbf{w}\rVert^2 &= \sin^2(\theta) + (1 - \cos(\theta))^2 \\
&= \sin^2(\theta) + 1 - 2\cos(\theta) + \cos^2(\theta) \\
&= 2 - 2\cos(\theta)
\end{aligned}
$$

Expanding the same quantity with the dot product, using that $\mathbf{v}$ and $\mathbf{w}$ are unit vectors:

$$
\begin{aligned}
(\mathbf{v} - \mathbf{w}) \cdot (\mathbf{v} - \mathbf{w}) &= \mathbf{v} \cdot \mathbf{v} - 2\mathbf{v} \cdot \mathbf{w} + \mathbf{w} \cdot \mathbf{w} \\
&= 2 - 2\mathbf{v} \cdot \mathbf{w}
\end{aligned}
$$

Comparing the two expressions leaves a remarkably simple statement: for unit vectors,

$$
\mathbf{v} \cdot \mathbf{w} = \cos(\theta)
$$

![The derivation itself. Two unit vectors, one taken along the axis, leave a right triangle with legs $\sin\theta$ and $1 - \cos\theta$, and Pythagoras on that triangle against the dot product expansion of the same length is the comparison that yields $\cos\theta$.|460](../../../assets/inner-product/vector-dot-product-angle.webp)

Because the angle does not depend on lengths, the general case follows by normalizing both vectors. For any two nonzero vectors $\mathbf{x}$ and $\mathbf{y}$:

$$
\cos(\theta) = \frac{\mathbf{x} \cdot \mathbf{y}}{\lVert\mathbf{x}\rVert \lVert\mathbf{y}\rVert}
$$

Rearranging gives the geometric form of the dot product:

$$
\mathbf{x} \cdot \mathbf{y} = \lVert\mathbf{x}\rVert \lVert\mathbf{y}\rVert \cos(\theta)
$$

Read from right to left, that formula is a picture. The factor $\lVert\mathbf{x}\rVert \cos(\theta)$ is the length of the shadow $\mathbf{x}$ casts on the line through $\mathbf{y}$, so the dot product is that shadow times the length of $\mathbf{y}$: a measure of how much of one vector lies along the other, scaled by how long the other is.

![Dropping $\mathbf{x}$ onto the line through $\mathbf{y}$ leaves a shadow of length $\lVert\mathbf{x}\rVert \cos\theta$, and the dot product is that shadow times $\lVert\mathbf{y}\rVert$. Everything else on this page is this picture rearranged.|500](../../../assets/inner-product/dot-product-projection.webp)

The sign alone already says something useful. A shadow falling along $\mathbf{y}$ makes the product positive, one falling against it makes the product negative, and the crossover is exactly perpendicularity.

![Sharing a direction makes the product positive and opposing it makes it negative, so the sign says which side of a right angle the pair is on. The crossover is where the shadow has no length at all.|660](../../../assets/inner-product/dot-product-sign.webp)

and solving for the angle itself:

$$
\theta = \cos^{-1}\left(\frac{\mathbf{x} \cdot \mathbf{y}}{\lVert\mathbf{x}\rVert \lVert\mathbf{y}\rVert}\right)
$$

where $\cos^{-1}$ is the inverse cosine, also written $\arccos$. In machine learning the ratio $\frac{\mathbf{x} \cdot \mathbf{y}}{\lVert\mathbf{x}\rVert \lVert\mathbf{y}\rVert}$ is used directly under the name cosine similarity, for example to compare embedding vectors as in [[word-embeddings]].

The angle this returns always lies between $0^\circ$ and $180^\circ$, and nothing is lost by stopping there. The dot product is symmetric, so it carries no sense of turning *from* one vector *to* the other, and reflecting either one across the other leaves the product untouched. An angle past $180^\circ$ would only report a cosine that some smaller angle has already given.

![Reflecting $\mathbf{y}$ across $\mathbf{x}$ casts the same shadow, so both give the same dot product. That is why the angle between vectors is unsigned and never taken past $180^\circ$: beyond that the cosine repeats itself.|520](../../../assets/inner-product/angle-is-unsigned.webp)

:::example
For

$$
\mathbf{x} = \begin{bmatrix} 3 \\ -2 \end{bmatrix} \quad \text{and} \quad \mathbf{y} = \begin{bmatrix} 1 \\ 7 \end{bmatrix}
$$

the angle between them is

$$
\begin{aligned}
\theta &= \cos^{-1}\left(\frac{\mathbf{x} \cdot \mathbf{y}}{\lVert\mathbf{x}\rVert \lVert\mathbf{y}\rVert}\right) \\
&= \cos^{-1}\left(\frac{3 \cdot 1 + (-2) \cdot 7}{\sqrt{3^2 + (-2)^2} \sqrt{1^2 + 7^2}}\right) \\
&= \cos^{-1}\left(\frac{-11}{\sqrt{13} \sqrt{50}}\right) \\
&\approx 115.6^\circ
\end{aligned}
$$
:::

### Orthogonal vectors

Two vectors are **orthogonal** if the angle between them is $90^\circ$, that is they are perpendicular. Since $\cos(90^\circ) = 0$, orthogonality has a clean algebraic test:

$$
\mathbf{x} \cdot \mathbf{y} = 0
$$

:::example
$$
\begin{bmatrix} 1 \\ 2 \end{bmatrix} \cdot \begin{bmatrix} -2 \\ 1 \end{bmatrix} = 1 \cdot (-2) + 2 \cdot 1 = -2 + 2 = 0
$$

and likewise

$$
\begin{bmatrix} 4 \\ 2 \end{bmatrix} \cdot \begin{bmatrix} -1 \\ 2 \end{bmatrix} = 4 \cdot (-1) + 2 \cdot 2 = -4 + 4 = 0
$$
:::

## The Cauchy-Schwarz inequality

The **Cauchy-Schwarz inequality** states that the absolute value of the dot product never exceeds the product of the norms:

$$
|\mathbf{x} \cdot \mathbf{y}| \leq \lVert\mathbf{x}\rVert_2 \lVert\mathbf{y}\rVert_2
$$

Dividing both sides by $\lVert\mathbf{x}\rVert_2 \lVert\mathbf{y}\rVert_2$ shows what the inequality really says: the ratio in the angle formula above always lies between $-1$ and $1$. Geometrically it is the statement $|\cos(\theta)| \leq 1$, and it is exactly what guarantees the angle formula is well defined in any dimension. It is also one of the most useful tools in all of mathematics for bounding quantities.

![Turning one vector changes the product but never lifts the bar past the product of the lengths, and the bar fills only when the two lie along one line. Divided through by both lengths, that ceiling is exactly $|\cos(\theta)| \leq 1$.|560](../../../assets/inner-product/cauchy-schwarz.webp)

:::proof
The proof proceeds in three cases.

**Case 1: one vector is the zero vector.** Then both sides are zero, since the dot product vanishes and one of the norms is zero, and $0 \leq 0$ holds.

**Case 2: both vectors are unit vectors.** The inequality becomes $|\mathbf{x} \cdot \mathbf{y}| \leq 1$. For unit vectors the dot product is the cosine of the angle,

$$
\mathbf{x} \cdot \mathbf{y} = \lVert\mathbf{x}\rVert_2 \lVert\mathbf{y}\rVert_2 \cos(\theta) = \cos(\theta)
$$

and the cosine always lies between $-1$ and $1$, so $|\mathbf{x} \cdot \mathbf{y}| = |\cos(\theta)| \leq 1$.

**Case 3: arbitrary nonzero vectors.** Normalize both:

$$
\mathbf{u} = \frac{\mathbf{x}}{\lVert\mathbf{x}\rVert_2} \quad \text{and} \quad \mathbf{v} = \frac{\mathbf{y}}{\lVert\mathbf{y}\rVert_2}
$$

Division by zero is not a concern because case 1 already covered zero vectors. From case 2, $|\mathbf{u} \cdot \mathbf{v}| \leq 1$, and factoring the norms out of the dot product gives

$$
\begin{aligned}
\mathbf{x} \cdot \mathbf{y} &= \lVert\mathbf{x}\rVert_2 \lVert\mathbf{y}\rVert_2 (\mathbf{u} \cdot \mathbf{v}) \\
|\mathbf{x} \cdot \mathbf{y}| &= \lVert\mathbf{x}\rVert_2 \lVert\mathbf{y}\rVert_2 \, |\mathbf{u} \cdot \mathbf{v}| \\
|\mathbf{x} \cdot \mathbf{y}| &\leq \lVert\mathbf{x}\rVert_2 \lVert\mathbf{y}\rVert_2
\end{aligned}
$$
:::

One remark on logic: case 2 of the proof borrows the cosine formula, which in 2D was derived from geometry, so within the plane the argument is a consistency check rather than an independent proof. The inequality itself holds in every dimension without any appeal to angles, and it is precisely what licenses using $\cos(\theta) = \frac{\mathbf{x} \cdot \mathbf{y}}{\lVert\mathbf{x}\rVert \lVert\mathbf{y}\rVert}$ to define the angle between vectors in higher dimensions, where no geometric picture is available. Combining the two:

$$
\begin{aligned}
|\mathbf{x} \cdot \mathbf{y}| &\leq \lVert\mathbf{x}\rVert_2 \lVert\mathbf{y}\rVert_2 \\
\left|\frac{\mathbf{x} \cdot \mathbf{y}}{\lVert\mathbf{x}\rVert_2 \lVert\mathbf{y}\rVert_2}\right| &\leq 1 \\
-1 &\leq \cos(\theta) \leq 1
\end{aligned}
$$

## The triangle inequality

The **triangle inequality** states that the norm of a sum never exceeds the sum of the norms:

$$
\lVert\mathbf{x} + \mathbf{y}\rVert_2 \leq \lVert\mathbf{x}\rVert_2 + \lVert\mathbf{y}\rVert_2
$$

In 2D this is the familiar fact that the direct path between two points is never longer than a detour through a third point: one side of a triangle is always shorter than the other two sides combined.

![Going out along one vector and then the other is a detour, and the arrow straight across is never the longer of the two. Equality survives only when they point the same way and there is no corner to cut.|460](../../../assets/inner-product/triangle-inequality.webp)

:::proof
Both sides are non-negative, so it suffices to compare the squares. Expand the left side with the dot product:

$$
\begin{aligned}
\lVert\mathbf{x} + \mathbf{y}\rVert_2^2 &= (\mathbf{x} + \mathbf{y}) \cdot (\mathbf{x} + \mathbf{y}) \\
&= \mathbf{x} \cdot \mathbf{x} + \mathbf{x} \cdot \mathbf{y} + \mathbf{y} \cdot \mathbf{x} + \mathbf{y} \cdot \mathbf{y} \\
&= \lVert\mathbf{x}\rVert_2^2 + 2\mathbf{x} \cdot \mathbf{y} + \lVert\mathbf{y}\rVert_2^2
\end{aligned}
$$

Apply the Cauchy-Schwarz inequality to the middle term, $2\mathbf{x} \cdot \mathbf{y} \leq 2\lVert\mathbf{x}\rVert_2 \lVert\mathbf{y}\rVert_2$, and the right side becomes a perfect square:

$$
\begin{aligned}
\lVert\mathbf{x} + \mathbf{y}\rVert_2^2 &\leq \lVert\mathbf{x}\rVert_2^2 + 2\lVert\mathbf{x}\rVert_2 \lVert\mathbf{y}\rVert_2 + \lVert\mathbf{y}\rVert_2^2 \\
&= (\lVert\mathbf{x}\rVert_2 + \lVert\mathbf{y}\rVert_2)^2
\end{aligned}
$$

Taking square roots on both sides gives the triangle inequality.
:::

## Orthonormal vectors

Combining orthogonality with normalization gives **orthonormal** vectors: vectors that are pairwise orthogonal and each have length one.

![Both panels are perpendicular pairs, and only the right one has been cut down to the unit circle. That single extra condition is everything the second word adds.|620](../../../assets/inner-product/vector-orthonormal.webp)

## Standard unit vectors

The canonical example of orthonormal vectors are the **standard unit vectors**, the vectors corresponding to the axes of a coordinate system. Later we will see that they span any vector space and form its standard basis. They are written $\mathbf{e}_i$, where the index $i$ marks the single component that is one while all others are zero:

$$
\mathbf{e}_i = \begin{bmatrix} 0 \\ \vdots \\ 1 \\ \vdots \\ 0 \end{bmatrix}
$$

The ambient dimension is inferred from context: $\mathbf{e}_1$ means $\begin{bmatrix} 1 \\ 0 \end{bmatrix}$ in $\mathbb{R}^2$ and $\begin{bmatrix} 1 \\ 0 \\ 0 \end{bmatrix}$ in $\mathbb{R}^3$.

That the standard unit vectors are orthonormal is immediate: distinct pairs have dot product zero and each has length one. It is equally direct that every vector is a linear combination of them, $\mathbf{x} = \sum_i x_i \mathbf{e}_i$, which is why they become central when discussing vector spaces and bases.

![Each $\mathbf{e}_i$ is one step along one axis, so the components of a vector are just how far to walk along each before arriving. The dashed path is that walk for $\mathbf{x}$.|460](../../../assets/inner-product/vector-standard-unit-vectors.webp)

## Completeness and Hilbert spaces

So far we have gone from inner product $\to$ norm $\to$ distance: $\lVert \mathbf{u} - \mathbf{v} \rVert$ is how far apart two vectors are. Having a distance lets us talk about **convergence**, a sequence of vectors closing in on a limit, and that raises a question the algebra alone cannot answer: when a sequence *looks* like it is settling down, is the thing it settles on actually in the space? A space is **complete** when it always is. Precisely, every **Cauchy sequence**, one whose terms eventually stay arbitrarily close to *each other*, converges to a limit that lies **inside the space**. Completeness says the space has no holes for a convergent process to fall through.

This is not a fringe concern, and it does not only matter in infinite dimensions. It is the property that makes the real line usable: $\mathbb{R}$ is complete and $\mathbb{Q}$ is not, and that single fact is why calculus is done over $\mathbb{R}$. Completeness is fully at work in finite dimensions too, $\mathbb{R}^n$ has it and every limit argument leans on it. The reason it stays quiet in ordinary linear algebra is not that it is absent but that for spaces built on $\mathbb{R}$ or $\mathbb{C}$ finite dimension *guarantees* it, so there is nothing to check. It turns into something you must verify in exactly two situations: when the scalars themselves are incomplete, or when the dimension is infinite. A **Hilbert space** is a complete inner product space, the setting where both failures are ruled out and infinite processes over vectors are safe.

:::example Incomplete scalars break completeness already in dimension one
Take $\mathbb{Q}$ as a one-dimensional inner product space over the field $\mathbb{Q}$, with $\langle x, y \rangle = xy$. Iterate the Babylonian map

$$
h_{t+1} = \tfrac{1}{2}h_t + \frac{1}{h_t}, \qquad h_0 = 2,
$$

giving $h_1 = \tfrac{3}{2}$, $h_2 = \tfrac{17}{12}$, $h_3 = \tfrac{577}{408}, \ldots$. Every term is rational and the terms bunch arbitrarily close together, so this is a Cauchy sequence in $\mathbb{Q}$. But its limit is $\sqrt{2}$, which is not rational: the sequence converges to a hole. So $\mathbb{Q}$ is an inner product space that is not a Hilbert space, and its dimension is *one*. Finite dimension did not save it, because the field of scalars was already incomplete.
:::

:::example Infinite dimension: continuous functions are not complete
Over the complete field $\mathbb{R}$, completeness can still fail once the space is infinite-dimensional. On $[0,1]$ with the integral inner product $\langle f, g \rangle = \int_0^1 f g$ from before, take the continuous ramps

$$
f_n(x) = \begin{cases}
0 & 0 \le x \le \tfrac12, \\[2pt]
n\!\left(x - \tfrac12\right) & \tfrac12 < x \le \tfrac12 + \tfrac1n, \\[2pt]
1 & \tfrac12 + \tfrac1n < x \le 1.
\end{cases}
$$

Each $f_n$ is continuous, so each lies in $C[0,1]$. They march toward the step function $g$ that is $0$ on $[0,\tfrac12]$ and $1$ on $(\tfrac12, 1]$, and the integral norm makes that precise: the two agree except on the ramp interval, where

$$
\lVert f_n - g \rVert^2
= \int_{1/2}^{1/2 + 1/n}\!\big(n(x - \tfrac12) - 1\big)^2 dx
= \int_0^{1/n}(nu - 1)^2\,du
= \frac{1}{3n} \xrightarrow{\ n\to\infty\ } 0 .
$$

So $(f_n)$ is Cauchy, since $\lVert f_n - f_m \rVert \le \lVert f_n - g \rVert + \lVert g - f_m \rVert \to 0$. Yet its limit $g$ jumps at $\tfrac12$, so it is not continuous and not in $C[0,1]$; nor can any continuous function be the limit, since it would have to agree with the step almost everywhere. The Cauchy sequence has nowhere to land inside $C[0,1]$: the space is incomplete. Its completion is $L^2[0,1]$, the square-integrable functions, which *is* a Hilbert space.
:::

Two facts close the loop. First, every inner product space can be **completed** into a Hilbert space by formally adding the missing limits, the way $\mathbb{R}$ is the completion of $\mathbb{Q}$ and $L^2[0,1]$ is the completion of $C[0,1]$; an incomplete inner product space is for that reason called a *pre-Hilbert* space. Second, this is why representation-based [[language-modeling|language models]] are set in a Hilbert space. A model builds a vector for the context one symbol at a time, and over arbitrarily long strings that construction is an infinite process whose limit must be guaranteed to land somewhere in the space, exactly what completeness provides and an incomplete space cannot.

## The cross product

There is a second way to multiply vectors, the familiar **cross product** $\mathbf{x} \times \mathbf{y}$. Unlike the dot product, this vector-valued operation is not defined in arbitrary dimensions. Its standard elementary form lives in three-dimensional space, returns a vector orthogonal to both inputs, and follows the right-hand rule. Its magnitude is the area of the parallelogram spanned by the two vectors:

$$
\lVert\mathbf{x} \times \mathbf{y}\rVert = \lVert\mathbf{x}\rVert \lVert\mathbf{y}\rVert \sin(\theta)
$$

![The product leaves the plane its inputs span, at right angles to both, and its length is the area of the parallelogram they close. The curl from $\mathbf{x}$ round to $\mathbf{y}$ is the hand rule: sweep that way and the product comes out on that side. The dot marks the unit normal $\hat{\mathbf{n}}$, which is shorter here because the area exceeds one.|500](../../../assets/inner-product/cross-product.webp)

Two things about that length are worth pinning down, because both are easy to assume wrongly.

**A cross product of unit vectors is not a unit vector.** With $\lVert\mathbf{x}\rVert = \lVert\mathbf{y}\rVert = 1$ the formula collapses to $\lVert\mathbf{x} \times \mathbf{y}\rVert = \sin(\theta)$, which equals one only when the two are perpendicular. Two unit vectors $10^\circ$ apart produce a normal of length $0.17$, and two parallel ones produce the zero vector. To get a unit normal in general, normalize as usual:

$$
\hat{\mathbf{n}} = \frac{\mathbf{x} \times \mathbf{y}}{\lVert\mathbf{x} \times \mathbf{y}\rVert}
$$

which for unit inputs is simply division by $\sin(\theta)$. The direction was never in doubt; only the length needed fixing.

**The direction is fixed by a convention, not by the geometry.** Being orthogonal to both inputs pins the product to a line, and that line has two ends. The **right-hand rule** picks one: point the fingers of the right hand along $\mathbf{x}$, curl them toward $\mathbf{y}$, and the thumb gives $\mathbf{x} \times \mathbf{y}$. Sweeping the other way reverses it, which is the same statement as $\mathbf{y} \times \mathbf{x} = -(\mathbf{x} \times \mathbf{y})$: the cross product is **anticommutative**, where the dot product was commutative.

![Nothing about the pair changes except the order it is swept in, and the normal comes out on the other side. That is anticommutativity, and it is why a hand has to be named at all: the geometry fixes the line the product lies on, and only a convention picks which end.|620](../../../assets/inner-product/right-hand-rule.webp)

Using the left hand instead would flip every cross product, which is why left-handed coordinate frames, common in computer graphics, reverse the sign of every cross product computed in them. The component formula below already has the right-hand convention baked into its signs.

In components, for $\mathbf{x}, \mathbf{y} \in \mathbb{R}^3$:

$$
\mathbf{x} \times \mathbf{y} = \begin{bmatrix} x_2y_3 - x_3y_2 \\ x_3y_1 - x_1y_3 \\ x_1y_2 - x_2y_1 \end{bmatrix}
$$

The cross product is a workhorse of 3D physics and computer graphics, but it plays almost no role in machine learning, where vectors live in spaces of thousands of dimensions. Higher-dimensional geometry uses related constructions such as the exterior product, but there is no standard cross product with these same inputs and outputs in every dimension. The dot product, which works in every dimension, is the operation that matters there.
