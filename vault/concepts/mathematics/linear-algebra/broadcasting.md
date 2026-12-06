---
title: Broadcasting
type: concept
created: 2026-07-18
updated: 2026-07-18
tags: [linear-algebra, math, theory]
status: mature
sources: ["src:60f56ab272"]
---

# Broadcasting

**Broadcasting** is an array-programming convention that lets an elementwise operation combine arrays with compatible but unequal shapes. The smaller array is treated as if it had been repeated along dimensions of size one, without usually storing those copies in memory.

Suppose

$$
\mathbf{A}=\begin{bmatrix}1&2\\3&4\end{bmatrix},
\qquad c=2.
$$

Adding the scalar to the [[matrices|matrix]] means adding it to every entry:

$$
\mathbf{A}+c
=\begin{bmatrix}1+2&2+2\\3+2&4+2\end{bmatrix}
=\begin{bmatrix}3&4\\5&6\end{bmatrix}.
$$

Conceptually, the scalar expands from shape $()$ to shape $(2,2)$:

$$
2\rightsquigarrow\begin{bmatrix}2&2\\2&2\end{bmatrix}.
$$

The expansion is a way to understand the operation. Array libraries normally implement it as a view or indexing rule, so no full repeated array needs to be allocated.

![A scalar is virtually repeated across both dimensions before elementwise addition.|620](../../../assets/broadcasting/broadcasting.png)

Broadcasting is not a new algebraic product. It specifies how operands are aligned before an existing elementwise operation such as addition, subtraction, multiplication, or comparison is applied. In particular, broadcasted multiplication is usually a [[hadamard-product|Hadamard product]], not [[matrix-multiplication]].

## Shape compatibility

Compare the shapes from their **trailing**, or rightmost, dimensions. Two dimensions are compatible when

- they are equal, or
- at least one of them is $1$.

If one shape has fewer dimensions, imagine adding dimensions of size $1$ on its left. The output uses the larger size in every aligned position.

For example, shapes $(5,4,3)$ and $(4,1)$ align as

$$
\begin{array}{rccc}
&5&4&3\\
&1&4&1\\ \hline
&5&4&3
\end{array}
$$

and are compatible. By contrast, $(5,4,3)$ and $(4,2)$ are not compatible because their final dimensions $3$ and $2$ differ and neither is one.

This right-alignment matters. A vector of shape $(3,)$ broadcasts across the rows of a matrix of shape $(2,3)$:

$$
\begin{bmatrix}
a&b&c\\
d&e&f
\end{bmatrix}
+
\begin{bmatrix}x&y&z\end{bmatrix}
=
\begin{bmatrix}
a+x&b+y&c+z\\
d+x&e+y&f+z
\end{bmatrix}.
$$

To add one value per row instead, the second operand needs shape $(2,1)$:

$$
\begin{bmatrix}
a&b&c\\
d&e&f
\end{bmatrix}
+
\begin{bmatrix}x\\y\end{bmatrix}
=
\begin{bmatrix}
a+x&b+x&c+x\\
d+y&e+y&f+y
\end{bmatrix}.
$$

The values may look like the same one-dimensional list, but the shapes $(2,)$ and $(2,1)$ encode different alignment instructions.

## Outer products through broadcasting

Broadcasting makes the [[matrix-multiplication#the-outer-product-view|outer product]] particularly transparent. Let

$$
\mathbf{x}=\begin{bmatrix}x_1\\x_2\\x_3\end{bmatrix}
\quad\text{and}\quad
\mathbf{y}^\top=\begin{bmatrix}y_1&y_2\end{bmatrix}.
$$

Viewed as arrays, $\mathbf{x}$ has shape $(3,1)$ and $\mathbf{y}^\top$ has shape $(1,2)$. Broadcasted elementwise multiplication expands them to the shared shape $(3,2)$:

$$
\mathbf{x}\odot\mathbf{y}^\top
=
\begin{bmatrix}
x_1y_1&x_1y_2\\
x_2y_1&x_2y_2\\
x_3y_1&x_3y_2
\end{bmatrix}
=\mathbf{x}\mathbf{y}^\top.
$$

![A column vector and row vector broadcast to produce every pairwise product.|620](../../../assets/broadcasting/outer-product-vector.png)

The same idea extends to more than two vectors. If arrays have shapes $(p,1,1)$, $(1,q,1)$, and $(1,1,r)$, then their broadcasted product has shape $(p,q,r)$ and entry

$$
T_{ijk}=x_i y_j z_k.
$$

![Three singleton-aligned vectors broadcast into a three-dimensional outer-product tensor.|620](../../../assets/broadcasting/outer-product-three-vectors.png)

## Why broadcasting is useful

Broadcasting expresses repeated elementwise work without explicit loops or materialized copies. Common examples include

- adding one bias per feature to every row of a data matrix
- centering every feature by subtracting a vector of column means
- scaling each row or column by its own factor
- constructing every pairwise difference or product between two sets of values

The compact notation is useful only when the shapes make the intention unambiguous. Before trusting a broadcasted expression, write down the operand shapes, align them on the right, and determine the output shape. This catches the most common bug: an operation succeeds, but repeats values along a different axis than intended.
