---
title: Linear transformations
type: concept
created: 2026-07-17
updated: 2026-07-18
tags: [linear-algebra, math, theory]
status: mature
sources: ["src:ecf9bf21ed"]
---

# Linear transformations

A **linear transformation**, also called a linear map, is a function between two vector spaces, a concept we get to in [[vector-spaces]]. For now, think of it as a function that takes in a vector and outputs a vector, possibly of a different dimension:

$$
T: \mathbb{R}^N \rightarrow \mathbb{R}^M
$$

Here $T$ is the transformation, $\mathbb{R}^N$ is the input space of $N$-dimensional vectors and $\mathbb{R}^M$ the output space of $M$-dimensional ones. When the dimensions differ, a map from $\mathbb{R}^3$ to $\mathbb{R}^2$ can be pictured as looking at a cube from above and flattening it onto the plane. This picture resembles a projection, but changing dimension alone does not make a map a projection in the strict mathematical sense.

:::note A word on "projection"
Used loosely, projection here just means a map that changes dimension. Strictly speaking, a projection is a map $P$ with $P \circ P = P$, and an orthogonal projection additionally keeps the difference between a point and its image orthogonal to the target space. The maps in this page's examples satisfy the loose sense, and some satisfy the strict one.
:::

What makes a transformation linear is that it preserves the two vector operations, addition and scalar multiplication. Formally, for vectors $\mathbf{u}$ and $\mathbf{v}$ and a scalar $c$, a function $T$ is linear if and only if:

- **Additivity**: $T(\mathbf{u} + \mathbf{v}) = T(\mathbf{u}) + T(\mathbf{v})$
- **Homogeneity**: $T(c\mathbf{u}) = c\,T(\mathbf{u})$

The two conditions generalize to arbitrary linear combinations. For vectors $\mathbf{x}_1, \mathbf{x}_2, \ldots, \mathbf{x}_n$ and scalars $\lambda_1, \lambda_2, \ldots, \lambda_n$, linearity means

$$
T\left(\sum_{i=1}^{n} \lambda_i \mathbf{x}_i\right) = \sum_{i=1}^{n} \lambda_i T(\mathbf{x}_i)
$$

![A linear transformation preserves addition: transforming a sum equals summing the transforms.|520](../../../assets/linear-transformations/linear-transformation-addition.png)

![A linear transformation preserves scaling: transforming a scaled vector equals scaling the transform.|520](../../../assets/linear-transformations/linear-transformation-scaling.png)

For excellent visualizations of these ideas, watch the [3Blue1Brown video on linear transformations](https://www.youtube.com/watch?v=kYB8IZa5AuE). The geometric summary: a transformation is linear exactly when lines stay lines and the origin stays fixed. Linear transformations are built from scaling, rotating, reflecting and shearing, so they preserve the structure of the space.

:::example A valid linear transformation
Consider a transformation between spaces of the same dimension:

$$
T: \mathbb{R}^2 \rightarrow \mathbb{R}^2, \quad T\begin{bmatrix} x \\ y \end{bmatrix} = \begin{bmatrix} 2x \\ 3y \end{bmatrix}
$$

Check both conditions. Additivity:

$$
\begin{aligned}
T(\mathbf{u} + \mathbf{v}) &= T\begin{bmatrix} x_1 + x_2 \\ y_1 + y_2 \end{bmatrix} = \begin{bmatrix} 2(x_1 + x_2) \\ 3(y_1 + y_2) \end{bmatrix} = \begin{bmatrix} 2x_1 + 2x_2 \\ 3y_1 + 3y_2 \end{bmatrix} \\
T(\mathbf{u}) + T(\mathbf{v}) &= \begin{bmatrix} 2x_1 \\ 3y_1 \end{bmatrix} + \begin{bmatrix} 2x_2 \\ 3y_2 \end{bmatrix} = \begin{bmatrix} 2x_1 + 2x_2 \\ 3y_1 + 3y_2 \end{bmatrix}
\end{aligned}
$$

Homogeneity:

$$
\begin{aligned}
T(c\mathbf{u}) &= T\begin{bmatrix} cx \\ cy \end{bmatrix} = \begin{bmatrix} 2(cx) \\ 3(cy) \end{bmatrix} = \begin{bmatrix} 2cx \\ 3cy \end{bmatrix} \\
c\,T(\mathbf{u}) &= c\begin{bmatrix} 2x \\ 3y \end{bmatrix} = \begin{bmatrix} 2cx \\ 3cy \end{bmatrix}
\end{aligned}
$$

Both conditions hold, so $T$ is a linear transformation.
:::

:::example Linear transformations between different dimensions
The dimensions of input and output may differ. Going up:

$$
T: \mathbb{R}^2 \rightarrow \mathbb{R}^3, \quad T\begin{bmatrix} x \\ y \end{bmatrix} = \begin{bmatrix} 2x \\ 3y \\ 0 \end{bmatrix}
$$

The extra output dimension is simply set to zero, which does not disturb linearity:

$$
\begin{aligned}
T(\mathbf{u} + \mathbf{v}) &= \begin{bmatrix} 2(x_1 + x_2) \\ 3(y_1 + y_2) \\ 0 \end{bmatrix} = T(\mathbf{u}) + T(\mathbf{v}) \\
T(c\mathbf{u}) &= \begin{bmatrix} 2cx \\ 3cy \\ 0 \end{bmatrix} = c\,T(\mathbf{u})
\end{aligned}
$$

Going down:

$$
T: \mathbb{R}^3 \rightarrow \mathbb{R}^2, \quad T\begin{bmatrix} x \\ y \\ z \end{bmatrix} = \begin{bmatrix} 2x \\ 3y \end{bmatrix}
$$

The extra input dimension is simply ignored, and again both conditions check out:

$$
\begin{aligned}
T(\mathbf{u} + \mathbf{v}) &= \begin{bmatrix} 2(x_1 + x_2) \\ 3(y_1 + y_2) \end{bmatrix} = T(\mathbf{u}) + T(\mathbf{v}) \\
T(c\mathbf{u}) &= \begin{bmatrix} 2cx \\ 3cy \end{bmatrix} = c\,T(\mathbf{u})
\end{aligned}
$$
:::

:::example An invalid linear transformation
Not every transformation is linear. Squaring the components breaks both conditions:

$$
T: \mathbb{R}^2 \rightarrow \mathbb{R}^2, \quad T\begin{bmatrix} x \\ y \end{bmatrix} = \begin{bmatrix} x^2 \\ y^2 \end{bmatrix}
$$

Additivity fails:

$$
\begin{aligned}
T(\mathbf{u} + \mathbf{v}) &= \begin{bmatrix} (x_1 + x_2)^2 \\ (y_1 + y_2)^2 \end{bmatrix} = \begin{bmatrix} x_1^2 + 2x_1x_2 + x_2^2 \\ y_1^2 + 2y_1y_2 + y_2^2 \end{bmatrix} \\
T(\mathbf{u}) + T(\mathbf{v}) &= \begin{bmatrix} x_1^2 + x_2^2 \\ y_1^2 + y_2^2 \end{bmatrix}
\end{aligned}
$$

and so does homogeneity:

$$
T(c\mathbf{u}) = \begin{bmatrix} c^2x^2 \\ c^2y^2 \end{bmatrix} \neq c\begin{bmatrix} x^2 \\ y^2 \end{bmatrix} = c\,T(\mathbf{u})
$$
:::

:::example Another invalid one: the Manhattan norm
The [[inner-product#the-manhattan-norm|Manhattan norm]] viewed as a map $T: \mathbb{R}^n \rightarrow \mathbb{R}$ is not linear either. Homogeneity already fails for negative scalars, since factoring out $c = -1$ gives

$$
T(-\mathbf{x}) = \sum_{i=1}^n |{-x_i}| = \sum_{i=1}^n |x_i| = T(\mathbf{x}) \neq -T(\mathbf{x})
$$

Additivity fails as well: for $\mathbf{x} = (1, 1)$ and $\mathbf{y} = (-1, -1)$ we get $T(\mathbf{x} + \mathbf{y}) = 0$ but $T(\mathbf{x}) + T(\mathbf{y}) = 4$.
:::

## Matrices as transformations

When we discussed the [[matrix-multiplication#mixing-vectors-and-matrices|matrix-vector product]] we said a matrix can be thought of as transforming one vector into another. This is not just an analogy: between finite-dimensional coordinate spaces, every linear transformation has a matrix representation, and every matrix defines a linear transformation. Formally, if $T: \mathbb{R}^N \rightarrow \mathbb{R}^M$ is linear, then there is a unique matrix $\mathbf{A}$ relative to the standard bases with $T(\mathbf{x}) = \mathbf{A}\mathbf{x}$ for all $\mathbf{x} \in \mathbb{R}^N$, called the **matrix representation** of $T$.

To see where the matrix comes from, note that $T(\mathbf{x}) = \mathbf{A}\mathbf{x}$ must in particular hold for each standard basis vector, $T(\mathbf{e}_j) = \mathbf{A}\mathbf{e}_j$. But $\mathbf{A}\mathbf{e}_j$ is just the $j$-th column of $\mathbf{A}$. So the matrix representation is simply the matrix whose columns are the images of the standard basis vectors:

$$
\mathbf{A} = \begin{bmatrix} T(\mathbf{e}_1) & T(\mathbf{e}_2) & \cdots & T(\mathbf{e}_N) \end{bmatrix}
$$

Since the outputs live in $\mathbb{R}^M$ and there are $N$ standard basis vectors of the input space, $\mathbf{A}$ has dimensions $M \times N$. Linearity then does the rest of the work for every vector:

$$
T(\mathbf{x}) = T\left(\sum_{i=1}^{N} x_i \mathbf{e}_i\right) = \sum_{i=1}^{N} x_i T(\mathbf{e}_i) = \mathbf{A}\mathbf{x}
$$

So a linear transformation is completely determined by what it does to the standard unit vectors. This also means that to transform a whole shape, say a square, it is enough to transform the corner vectors and connect the dots, because every point of the shape is a linear combination of the corners and the transformation preserves those combinations.

![Mirroring and stretching a shape by transforming its corners with a matrix.|560](../../../assets/linear-transformations/linear-transformations-matrix-1.png)

![Rotating and shearing a shape by transforming its corners with a matrix.|560](../../../assets/linear-transformations/linear-transformations-matrix-2.png)

:::example Reconstructing the matrix of a transformation
Suppose we are given the effect of an unknown linear transformation on two vectors,

$$
T\left(\begin{bmatrix} 1 \\ 0 \end{bmatrix}\right) = \begin{bmatrix} 1 \\ 1 \\ 2 \end{bmatrix}, \qquad T\left(\begin{bmatrix} 1 \\ 1 \end{bmatrix}\right) = \begin{bmatrix} 2 \\ 3 \\ 2 \end{bmatrix}
$$

and are asked to find its matrix. The inputs live in $\mathbb{R}^2$ and the outputs in $\mathbb{R}^3$, so the matrix must be $3 \times 2$, and its columns must be the images of the two standard basis vectors. We already have the first column, $T(\mathbf{e}_1)$, but not the second. Linearity supplies it, because

$$
\begin{bmatrix} 0 \\ 1 \end{bmatrix} = \begin{bmatrix} 1 \\ 1 \end{bmatrix} - \begin{bmatrix} 1 \\ 0 \end{bmatrix}
$$

and therefore

$$
T\left(\begin{bmatrix} 0 \\ 1 \end{bmatrix}\right) = T\left(\begin{bmatrix} 1 \\ 1 \end{bmatrix}\right) - T\left(\begin{bmatrix} 1 \\ 0 \end{bmatrix}\right) = \begin{bmatrix} 2 \\ 3 \\ 2 \end{bmatrix} - \begin{bmatrix} 1 \\ 1 \\ 2 \end{bmatrix} = \begin{bmatrix} 1 \\ 2 \\ 0 \end{bmatrix}
$$

The matrix and the general formula follow:

$$
\mathbf{A} = \begin{bmatrix} 1 & 1 \\ 1 & 2 \\ 2 & 0 \end{bmatrix} \qquad T\begin{bmatrix} x \\ y \end{bmatrix} = x\begin{bmatrix} 1 \\ 1 \\ 2 \end{bmatrix} + y\begin{bmatrix} 1 \\ 2 \\ 0 \end{bmatrix} = \begin{bmatrix} x + y \\ x + 2y \\ 2x \end{bmatrix}
$$
:::

:::example Why an offset breaks linearity
Take a matrix with one extra column,

$$
\mathbf{A} = \begin{bmatrix} \mathbf{v}_1 & \mathbf{v}_2 & \ldots & \mathbf{v}_n & \mathbf{v}_{n+1} \end{bmatrix}, \qquad \mathbf{v}_i \in \mathbb{R}^M
$$

and define a transformation that always appends a $1$ to its input:

$$
T: \mathbb{R}^N \rightarrow \mathbb{R}^M, \quad T(\mathbf{x}) = \mathbf{A}\begin{bmatrix} x_1 \\ x_2 \\ \vdots \\ x_n \\ 1 \end{bmatrix}
$$

This transformation is linear for all $\mathbf{x}$ **only if** the last column is the zero vector, $\mathbf{v}_{n+1} = \mathbf{0}$. To see why, first recall that a linear map must send zero to zero, $T(\mathbf{0}) = \mathbf{0}$, which follows from homogeneity with $c = 0$. But here

$$
T(\mathbf{0}) = \mathbf{A}\begin{bmatrix} 0 \\ \vdots \\ 0 \\ 1 \end{bmatrix} = \mathbf{v}_{n+1}
$$

so unless $\mathbf{v}_{n+1} = \mathbf{0}$, the origin is not fixed and $T$ cannot be linear. The two defining conditions fail for the same reason. Writing $T(\mathbf{x}) = \sum_{i=1}^n x_i \mathbf{v}_i + \mathbf{v}_{n+1}$, we get

$$
T(\mathbf{x}) + T(\mathbf{y}) = \sum_{i=1}^n (x_i + y_i)\mathbf{v}_i + 2\mathbf{v}_{n+1} \neq T(\mathbf{x} + \mathbf{y}) = \sum_{i=1}^n (x_i + y_i)\mathbf{v}_i + \mathbf{v}_{n+1}
$$

and

$$
c\,T(\mathbf{x}) = \sum_{i=1}^n c x_i \mathbf{v}_i + c\,\mathbf{v}_{n+1} \neq T(c\mathbf{x}) = \sum_{i=1}^n c x_i \mathbf{v}_i + \mathbf{v}_{n+1}
$$

unless $\mathbf{v}_{n+1} = \mathbf{0}$. Intuitively, the last column acts as a constant offset that shifts every output by the same amount, and a linear transformation is not allowed to shift anything. Once $\mathbf{v}_{n+1} = \mathbf{0}$, the map reduces to the usual matrix-vector product $T(\mathbf{x}) = \sum_{i=1}^n x_i \mathbf{v}_i$ and is linear. This is exactly why neural network layers with a bias term are called affine rather than linear.
:::

## Kernel and image

Because linear transformations are functions, they come with an image and a kernel. The **image** is the set of all reachable outputs:

$$
\operatorname{Im}(\mathbf{A}) = \{ \mathbf{A}\mathbf{x} \in \mathbb{R}^M \mid \mathbf{x} \in \mathbb{R}^N \}
$$

Since $\mathbf{A}\mathbf{x}$ is a linear combination of the columns of $\mathbf{A}$ weighted by the components of $\mathbf{x}$, the image is exactly the column space of the matrix:

$$
\operatorname{Im}(\mathbf{A}) = C(\mathbf{A})
$$

The zero vector is always in the image, since $\mathbf{A}\mathbf{0} = \mathbf{0}$.

The **kernel** is the set of all inputs that map to the zero vector, which in matrix terms is the null space:

$$
\operatorname{Ker}(\mathbf{A}) = \{ \mathbf{x} \in \mathbb{R}^N \mid \mathbf{A}\mathbf{x} = \mathbf{0} \} = N(\mathbf{A})
$$

:::example
For the identity transformation $T(\mathbf{x}) = \mathbf{x}$ on $\mathbb{R}^N$:

$$
\operatorname{Im}(T) = \mathbb{R}^N \quad \text{and} \quad \operatorname{Ker}(T) = \{\mathbf{0}\}
$$

Every vector is reached, and only the zero vector maps to zero. For the opposite extreme $T'(\mathbf{x}) = \mathbf{0}$:

$$
\operatorname{Im}(T') = \{\mathbf{0}\} \quad \text{and} \quad \operatorname{Ker}(T') = \mathbb{R}^N
$$
:::

Column space and null space get a full treatment in [[fundamental-subspaces]], where we also prove the rank-nullity theorem: the dimension of the input space always splits into the dimension of the kernel plus the dimension of the image.

## Transforming multiple vectors

A useful consequence of the column view of [[matrix-multiplication]]: applying a matrix to a matrix transforms each column independently. To transform many vectors at once, stack them as the columns of a matrix and multiply once:

$$
\mathbf{A} \begin{bmatrix} \mathbf{x}_1 & \mathbf{x}_2 & \cdots & \mathbf{x}_k \end{bmatrix} = \begin{bmatrix} \mathbf{A}\mathbf{x}_1 & \mathbf{A}\mathbf{x}_2 & \cdots & \mathbf{A}\mathbf{x}_k \end{bmatrix}
$$

This is why batched computation in machine learning is natural: a batch of inputs is just a matrix, and one matrix product applies the transformation to the whole batch.

## Composition of linear transformations

Transformations are functions, so they can be chained. Given $T_1: \mathbb{R}^N \rightarrow \mathbb{R}^M$ and $T_2: \mathbb{R}^M \rightarrow \mathbb{R}^P$, their composition is

$$
S: \mathbb{R}^N \rightarrow \mathbb{R}^P, \qquad S(\mathbf{x}) = T_2(T_1(\mathbf{x}))
$$

The composition is again linear, since both defining conditions pass through the chain:

$$
\begin{aligned}
S(\mathbf{u} + \mathbf{v}) &= T_2(T_1(\mathbf{u} + \mathbf{v})) = T_2(T_1(\mathbf{u}) + T_1(\mathbf{v})) = T_2(T_1(\mathbf{u})) + T_2(T_1(\mathbf{v})) = S(\mathbf{u}) + S(\mathbf{v}) \\
S(c\mathbf{u}) &= T_2(T_1(c\mathbf{u})) = T_2(c\,T_1(\mathbf{u})) = c\,T_2(T_1(\mathbf{u})) = c\,S(\mathbf{u})
\end{aligned}
$$

Its matrix representation is just the product of the individual matrices. If $\mathbf{A}_1$ represents $T_1$ and $\mathbf{A}_2$ represents $T_2$, then

$$
\mathbf{A}_S = \mathbf{A}_2 \mathbf{A}_1
$$

which follows from the associativity of matrix multiplication:

$$
S(\mathbf{x}) = T_2(T_1(\mathbf{x})) = \mathbf{A}_2(\mathbf{A}_1\mathbf{x}) = (\mathbf{A}_2\mathbf{A}_1)\mathbf{x} = \mathbf{A}_S\mathbf{x}
$$

This is the real reason matrix multiplication is defined the way it is: the matrix product corresponds to the composition of linear transformations. The same correspondence extends to chains of any length, as long as the output dimension of each transformation matches the input dimension of the next. Bracketing does not matter:

$$
T_{(\mathbf{A}\mathbf{B})(\mathbf{C}\mathbf{D})} = T_{\mathbf{A}}(T_{\mathbf{B}}(T_{\mathbf{C}}(T_{\mathbf{D}})))
$$

but order does, since matrix multiplication is not commutative:

$$
T_{(\mathbf{C}\mathbf{D})(\mathbf{A}\mathbf{B})}(\mathbf{x}) = T_{\mathbf{C}}(T_{\mathbf{D}}(T_{\mathbf{A}}(T_{\mathbf{B}}(\mathbf{x})))) \neq T_{\mathbf{A}}(T_{\mathbf{B}}(T_{\mathbf{C}}(T_{\mathbf{D}}(\mathbf{x})))) = T_{(\mathbf{A}\mathbf{B})(\mathbf{C}\mathbf{D})}(\mathbf{x})
$$

When the chain is long, the choice of bracketing decides how much work the product costs. The [[matrix-multiplication#matrix-chain-multiplication|matrix chain multiplication]] algorithm finds the bracketing with the fewest operations.

## Bijective linear transformations

Some transformations lose information. Projecting every point of the plane onto a line sends different points to the same image, and the original can no longer be reconstructed. Other transformations lose nothing: every output comes from exactly one input, and the transformation can be undone. These are the **bijective linear transformations**, the reversible ones, such as stretching without collapsing a direction to zero, rotating, reflecting, and shearing without flattening the space.

Formally, $T: \mathbb{R}^N \to \mathbb{R}^M$ is bijective when it is both:

- **Injective (one-to-one)**: each output is the image of at most one input, so $T(\mathbf{x}_1) = T(\mathbf{x}_2)$ implies $\mathbf{x}_1 = \mathbf{x}_2$
- **Surjective (onto)**: each vector $\mathbf{y} \in \mathbb{R}^M$ is the image of at least one input, so the transformation covers the whole output space

A bijective transformation pairs inputs and outputs one-to-one, so it can be undone: there is an **inverse transformation** $T^{-1}$ with

$$
T^{-1}(T(\mathbf{x})) = \mathbf{x} \quad \text{for all } \mathbf{x} \in \mathbb{R}^N \qquad \text{and} \qquad T(T^{-1}(\mathbf{y})) = \mathbf{y} \quad \text{for all } \mathbf{y} \in \mathbb{R}^M
$$

For finite-dimensional spaces, a bijective linear transformation forces $N=M$, so its matrix $\mathbf{A}$ is square. The map is then bijective exactly when $\mathbf{A}$ is invertible, meaning its determinant is non-zero and its columns are linearly independent and span the output space. The inverse transformation is given by the [[matrix-inverse|inverse matrix]]:

$$
T^{-1}(\mathbf{y}) = \mathbf{A}^{-1}\mathbf{y}
$$

:::example Non-bijective linear transformations
The most drastic collapse sends everything to zero:

$$
T: \mathbb{R}^2 \to \mathbb{R}^2, \quad T\begin{bmatrix} x \\ y \end{bmatrix} = \begin{bmatrix} 0 \\ 0 \end{bmatrix} \qquad \mathbf{A} = \begin{bmatrix} 0 & 0 \\ 0 & 0 \end{bmatrix}
$$

Not injective: every input shares the same output, nothing can be recovered, and the determinant is zero. Collapsing onto a line is the milder version:

$$
T: \mathbb{R}^3 \to \mathbb{R}^2, \quad T\begin{bmatrix} x \\ y \\ z \end{bmatrix} = \begin{bmatrix} x \\ 0 \end{bmatrix} \qquad \mathbf{A} = \begin{bmatrix} 1 & 0 & 0 \\ 0 & 0 & 0 \end{bmatrix}
$$

Again not injective: all vectors with the same x-coordinate land together. Going up in dimension fails differently:

$$
T: \mathbb{R}^2 \to \mathbb{R}^3, \quad T\begin{bmatrix} x \\ y \end{bmatrix} = \begin{bmatrix} x \\ y \\ 0 \end{bmatrix} \qquad \mathbf{A} = \begin{bmatrix} 1 & 0 \\ 0 & 1 \\ 0 & 0 \end{bmatrix}
$$

This one is injective but not surjective: every output lies in the plane $z = 0$, so no point with a non-zero z-coordinate is ever reached.
:::

:::example A bijective linear transformation
Swapping coordinates,

$$
T: \mathbb{R}^2 \to \mathbb{R}^2, \quad T\begin{bmatrix} x \\ y \end{bmatrix} = \begin{bmatrix} y \\ x \end{bmatrix} \qquad \mathbf{A} = \begin{bmatrix} 0 & 1 \\ 1 & 0 \end{bmatrix}
$$

is a reflection across the line $y = x$ and is bijective. Rather than checking injectivity and surjectivity separately, check that the matrix is invertible via its determinant:

$$
\det(\mathbf{A}) = (0)(0) - (1)(1) = -1 \neq 0
$$

So $T$ is bijective with a unique inverse, which here is $T$ itself, since swapping twice restores the original:

$$
T^{-1}\begin{bmatrix} y \\ x \end{bmatrix} = \begin{bmatrix} x \\ y \end{bmatrix}
$$
:::

The examples reveal the pattern. Whether a transformation can be bijective depends first on the dimensions:

- If $N > M$, more inputs than outputs, the map collapses the space: the columns of $\mathbf{A}$ outnumber the rows and cannot be independent, so the map cannot be injective
- If $N < M$, the map cannot fill the output space, so it cannot be surjective
- Only for $N = M$, a square matrix, can the map be both, and then it must have full [[matrix-rank|rank]]

So only square transformations $T: \mathbb{R}^N \to \mathbb{R}^N$ can be bijective, and they are exactly the ones with linearly independent columns, equivalently non-zero determinant.

### Rotation matrices

Rotations are the classic bijective transformations: they preserve the structure of the space, collapse nothing and are easy to visualize. A counter-clockwise rotation by the angle $\theta$ in $\mathbb{R}^2$ is

$$
\mathbf{R}(\theta) = \begin{bmatrix} \cos(\theta) & -\sin(\theta) \\ \sin(\theta) & \cos(\theta) \end{bmatrix}
$$

Intuitively a rotation is undone by rotating back, and the determinant confirms invertibility:

$$
\det(\mathbf{R}(\theta)) = \cos(\theta) \cdot \cos(\theta) - (-\sin(\theta)) \cdot \sin(\theta) = \cos^2(\theta) + \sin^2(\theta) = 1
$$

What happens when two rotations are chained? Multiplying the matrices:

$$
\begin{aligned}
\mathbf{R}(\theta_2)\mathbf{R}(\theta_1) &= \begin{bmatrix} \cos(\theta_2) & -\sin(\theta_2) \\ \sin(\theta_2) & \cos(\theta_2) \end{bmatrix} \begin{bmatrix} \cos(\theta_1) & -\sin(\theta_1) \\ \sin(\theta_1) & \cos(\theta_1) \end{bmatrix} \\
&= \begin{bmatrix} \cos(\theta_2)\cos(\theta_1) - \sin(\theta_2)\sin(\theta_1) & -\cos(\theta_2)\sin(\theta_1) - \sin(\theta_2)\cos(\theta_1) \\ \sin(\theta_2)\cos(\theta_1) + \cos(\theta_2)\sin(\theta_1) & -\sin(\theta_2)\sin(\theta_1) + \cos(\theta_2)\cos(\theta_1) \end{bmatrix} \\
&= \begin{bmatrix} \cos(\theta_1 + \theta_2) & -\sin(\theta_1 + \theta_2) \\ \sin(\theta_1 + \theta_2) & \cos(\theta_1 + \theta_2) \end{bmatrix}
\end{aligned}
$$

where the last step uses the angle-sum identities. So chaining rotations adds the angles:

$$
\mathbf{R}(\theta_1)\mathbf{R}(\theta_2) = \mathbf{R}(\theta_1 + \theta_2)
$$

and undoing a rotation is rotating by the negative angle:

$$
\mathbf{R}(\theta)^{-1} = \mathbf{R}(-\theta) \qquad \text{since} \qquad \mathbf{R}(\theta)\mathbf{R}(-\theta) = \mathbf{R}(0) = \begin{bmatrix} 1 & 0 \\ 0 & 1 \end{bmatrix} = \mathbf{I}
$$

:::proof
The same result falls out of the explicit inverse formula. The inverse of a $2 \times 2$ matrix $\mathbf{M} = \begin{bmatrix} a & b \\ c & d \end{bmatrix}$ is

$$
\mathbf{M}^{-1} = \frac{1}{ad - bc}\begin{bmatrix} d & -b \\ -c & a \end{bmatrix}
$$

For the rotation matrix the determinant is $\cos^2(\theta) + \sin^2(\theta) = 1$, so

$$
\mathbf{R}(\theta)^{-1} = \begin{bmatrix} \cos(\theta) & \sin(\theta) \\ -\sin(\theta) & \cos(\theta) \end{bmatrix}
$$

Because cosine is even and sine is odd, $\cos(-\theta) = \cos(\theta)$ and $\sin(-\theta) = -\sin(\theta)$, this is exactly

$$
\mathbf{R}(-\theta) = \begin{bmatrix} \cos(-\theta) & -\sin(-\theta) \\ \sin(-\theta) & \cos(-\theta) \end{bmatrix} = \begin{bmatrix} \cos(\theta) & \sin(\theta) \\ -\sin(\theta) & \cos(\theta) \end{bmatrix}
$$

so $\mathbf{R}(\theta)^{-1} = \mathbf{R}(-\theta)$: the inverse of a 2D rotation matrix is the rotation by the negative angle.
:::

:::example
Rotate $\mathbf{x} = \begin{bmatrix} 2 \\ 1 \end{bmatrix}$ by $\theta = 90^\circ = \frac{\pi}{2}$:

$$
\mathbf{R}\left(\tfrac{\pi}{2}\right) = \begin{bmatrix} 0 & -1 \\ 1 & 0 \end{bmatrix} \qquad \mathbf{R}\left(\tfrac{\pi}{2}\right)\begin{bmatrix} 2 \\ 1 \end{bmatrix} = \begin{bmatrix} 0 \cdot 2 + (-1) \cdot 1 \\ 1 \cdot 2 + 0 \cdot 1 \end{bmatrix} = \begin{bmatrix} -1 \\ 2 \end{bmatrix}
$$

Applying the inverse rotation by $-90^\circ$ recovers the original vector:

$$
\mathbf{R}\left(-\tfrac{\pi}{2}\right) = \begin{bmatrix} 0 & 1 \\ -1 & 0 \end{bmatrix} \qquad \mathbf{R}\left(-\tfrac{\pi}{2}\right)\begin{bmatrix} -1 \\ 2 \end{bmatrix} = \begin{bmatrix} 0 \cdot (-1) + 1 \cdot 2 \\ -1 \cdot (-1) + 0 \cdot 2 \end{bmatrix} = \begin{bmatrix} 2 \\ 1 \end{bmatrix}
$$
:::
