---
title: Matrix multiplication
type: concept
created: 2026-07-17
updated: 2026-07-18
tags: [linear-algebra, math]
status: mature
sources: ["src:b6af326de2"]
---

# Matrix multiplication

Multiplying two matrices is not, as one might first guess, the element-wise operation that addition is. That element-wise product exists and has its own name, the [[hadamard-product|Hadamard product]]. The matrix product is defined differently, and the reason for the more involved definition is its deep relationship with [[linear-transformations]], which we come to later.

Matrix multiplication is only defined when the number of columns of the first matrix equals the number of rows of the second. The result then has the rows of the first and the columns of the second:

$$
\mathbf{A} \in \mathbb{R}^{{\color{red}{m}} \times {\color{blue}{n}}} \text{ and } \mathbf{B} \in \mathbb{R}^{{\color{blue}{n}} \times {\color{green}{p}}} \quad \Longrightarrow \quad \mathbf{C} = \mathbf{A} \cdot \mathbf{B} \in \mathbb{R}^{{\color{red}{m}} \times {\color{green}{p}}}
$$

![The dimension rule of matrix multiplication: the inner dimensions must match and cancel.|420](../../../assets/matrix-multiplication/matrix-multiplication-dimensions.png)

The element in the $i$-th row and $j$-th column of the result is the sum of the products of the $i$-th row of the first matrix with the $j$-th column of the second:

$$
c_{ij} = a_{i1} \cdot b_{1j} + a_{i2} \cdot b_{2j} + \cdots + a_{in} \cdot b_{nj} = \sum_{k=1}^n a_{ik} \cdot b_{kj}
$$

or more formally:

$$
\mathbf{C} = \mathbf{A} \cdot \mathbf{B} \quad \text{with} \quad (\mathbf{A} \cdot \mathbf{B})_{ij} = \sum_{k=1}^n (\mathbf{A})_{ik} \cdot (\mathbf{B})_{kj} = \sum_{k=1}^n a_{ik} \cdot b_{kj}
$$

## Four ways to view the product

There are four useful ways to think about what the product computes, and each earns its keep in different situations.

### The element view

The first view follows the definition directly: the single element $c_{ij}$ is the dot product of the $i$-th row of $\mathbf{A}$ and the $j$-th column of $\mathbf{B}$, read as vectors.

![Computing one element at a time: row i of A dotted with column j of B.|420](../../../assets/matrix-multiplication/matrix-multiplication.png)

![The element view summarized over the whole product.|520](../../../assets/matrix-multiplication/matrix-multiplication-element.png)

:::example
$$
\begin{bmatrix} 1 & 2 \\ 3 & 4 \end{bmatrix} \begin{bmatrix} a & b \\ c & d \end{bmatrix} = \begin{bmatrix} 1a + 2c & 1b + 2d \\ 3a + 4c & 3b + 4d \end{bmatrix}
$$
:::

### The column view

The second view asks how a whole column of the result is formed. Column $j$ of the result is the linear combination of the columns of the left matrix, with the weights taken from column $j$ of the right matrix.

![The column view: each output column is a linear combination of the columns of A.|520](../../../assets/matrix-multiplication/matrix-multiplication-column.png)

:::example
$$
\begin{bmatrix} 1 & 2 \\ 3 & 4 \end{bmatrix} \begin{bmatrix} a & b \\ c & d \end{bmatrix} = \begin{bmatrix} a\begin{bmatrix} 1 \\ 3 \end{bmatrix} + c\begin{bmatrix} 2 \\ 4 \end{bmatrix} & b\begin{bmatrix} 1 \\ 3 \end{bmatrix} + d\begin{bmatrix} 2 \\ 4 \end{bmatrix} \end{bmatrix} = \begin{bmatrix} 1a + 2c & 1b + 2d \\ 3a + 4c & 3b + 4d \end{bmatrix}
$$
:::

### The row view

The third view is the mirror image: row $i$ of the result is the linear combination of the rows of the right matrix, with the weights taken from row $i$ of the left matrix.

![The row view: each output row is a linear combination of the rows of B.|520](../../../assets/matrix-multiplication/matrix-multiplication-row.png)

:::example
$$
\begin{bmatrix} 1 & 2 \\ 3 & 4 \end{bmatrix} \begin{bmatrix} a & b \\ c & d \end{bmatrix} = \begin{bmatrix} 1\begin{bmatrix} a & b \end{bmatrix} + 2\begin{bmatrix} c & d \end{bmatrix} \\ 3\begin{bmatrix} a & b \end{bmatrix} + 4\begin{bmatrix} c & d \end{bmatrix} \end{bmatrix} = \begin{bmatrix} 1a + 2c & 1b + 2d \\ 3a + 4c & 3b + 4d \end{bmatrix}
$$
:::

### The outer product view

The fourth view decomposes the whole product into a sum of outer products: the $k$-th outer product of column $k$ of $\mathbf{A}$ with row $k$ of $\mathbf{B}$ contributes one layer of the result. Every nonzero outer product has [[matrix-rank|rank]] one, so this shows that any product is a sum of matrices with rank at most one.

![The outer product view: the product is a sum of rank-one layers.|560](../../../assets/matrix-multiplication/matrix-multiplication-layer.png)

:::example
$$
\begin{bmatrix} 1 & 2 \\ 3 & 4 \end{bmatrix} \begin{bmatrix} a & b \\ c & d \end{bmatrix} = \begin{bmatrix} 1 \\ 3 \end{bmatrix} \begin{bmatrix} a & b \end{bmatrix} + \begin{bmatrix} 2 \\ 4 \end{bmatrix} \begin{bmatrix} c & d \end{bmatrix} = \begin{bmatrix} a & b \\ 3a & 3b \end{bmatrix} + \begin{bmatrix} 2c & 2d \\ 4c & 4d \end{bmatrix} = \begin{bmatrix} a + 2c & b + 2d \\ 3a + 4c & 3b + 4d \end{bmatrix}
$$
:::

## Not commutative

Matrix multiplication is **not commutative**:

$$
\mathbf{A} \cdot \mathbf{B} \neq \mathbf{B} \cdot \mathbf{A}
$$

The order matters, and this is already visible in the dimensions. A $2 \times 3$ matrix times a $3 \times 2$ matrix gives a $2 \times 2$ result, while the reversed product is $3 \times 3$.

:::example
$$
\begin{bmatrix} 1 & 2 & 3 \\ 4 & 5 & 6 \end{bmatrix} \cdot \begin{bmatrix} 7 & 8 \\ 9 & 10 \\ 11 & 12 \end{bmatrix} = \begin{bmatrix} 58 & 64 \\ 139 & 154 \end{bmatrix} \qquad \begin{bmatrix} 7 & 8 \\ 9 & 10 \\ 11 & 12 \end{bmatrix} \cdot \begin{bmatrix} 1 & 2 & 3 \\ 4 & 5 & 6 \end{bmatrix} = \begin{bmatrix} 39 & 54 & 69 \\ 49 & 68 & 87 \\ 59 & 82 & 105 \end{bmatrix}
$$

Even when both products have the same shape, the results differ:

$$
\begin{bmatrix} 1 & 2 \\ 3 & 4 \end{bmatrix} \cdot \begin{bmatrix} 5 & 6 \\ 7 & 8 \end{bmatrix} = \begin{bmatrix} 19 & 22 \\ 43 & 50 \end{bmatrix} \qquad \begin{bmatrix} 5 & 6 \\ 7 & 8 \end{bmatrix} \cdot \begin{bmatrix} 1 & 2 \\ 3 & 4 \end{bmatrix} = \begin{bmatrix} 23 & 34 \\ 31 & 46 \end{bmatrix}
$$

Look at the top-left element in each order to see why:

$$
c_{11} = 1 \cdot 5 + 2 \cdot 7 = 19 \qquad c_{11} = 5 \cdot 1 + 6 \cdot 3 = 23 \qquad 19 \neq 23
$$
:::

Some special pairs of matrices do commute, and such pairs are called **commutative matrices**.

:::example
For

$$
\mathbf{A} = \begin{bmatrix} 2 & 6 \\ 1 & 7 \end{bmatrix} \qquad \mathbf{B} = \begin{bmatrix} -3 & -1 \\ 2 & 1 \end{bmatrix} \qquad \mathbf{C} = \begin{bmatrix} 15 & 6 \\ 1 & 20 \end{bmatrix}
$$

we compute

$$
\mathbf{A}\mathbf{B} = \begin{bmatrix} 6 & 4 \\ 11 & 6 \end{bmatrix} \neq \mathbf{B}\mathbf{A} = \begin{bmatrix} -7 & -25 \\ 5 & 19 \end{bmatrix} \qquad \mathbf{A}\mathbf{C} = \begin{bmatrix} 36 & 132 \\ 22 & 146 \end{bmatrix} = \mathbf{C}\mathbf{A}
$$

so $\mathbf{A}$ and $\mathbf{C}$ commute, while $\mathbf{A}$ and $\mathbf{B}$ do not.
:::

## Associativity

Matrix multiplication is associative:

$$
(\mathbf{A} \cdot \mathbf{B}) \cdot \mathbf{C} = \mathbf{A} \cdot (\mathbf{B} \cdot \mathbf{C})
$$

The grouping can be rearranged freely, but note this says nothing about the order of the factors, since the product is not commutative. Associativity is what allows multiple linear transformations to be combined into a single one.

:::proof
Let $\mathbf{A} \in \mathbb{R}^{m \times n}$, $\mathbf{B} \in \mathbb{R}^{n \times p}$ and $\mathbf{C} \in \mathbb{R}^{p \times q}$. Expanding the element $(i, k)$ of each grouping gives the same double sum:

$$
\begin{aligned}
((\mathbf{A}\mathbf{B})\mathbf{C})_{ik} &= \sum_{l=1}^p (\mathbf{A}\mathbf{B})_{il}\, c_{lk} = \sum_{l=1}^p \sum_{j=1}^n a_{ij}\, b_{jl}\, c_{lk} \\
(\mathbf{A}(\mathbf{B}\mathbf{C}))_{ik} &= \sum_{j=1}^n a_{ij}\, (\mathbf{B}\mathbf{C})_{jk} = \sum_{j=1}^n \sum_{l=1}^p a_{ij}\, b_{jl}\, c_{lk}
\end{aligned}
$$
:::

## Distributivity

The product distributes over addition from both sides:

$$
\mathbf{A} \cdot (\mathbf{B} + \mathbf{C}) = \mathbf{A} \cdot \mathbf{B} + \mathbf{A} \cdot \mathbf{C} \qquad (\mathbf{A} + \mathbf{B}) \cdot \mathbf{C} = \mathbf{A} \cdot \mathbf{C} + \mathbf{B} \cdot \mathbf{C}
$$

Both directions have to be stated separately precisely because the product is not commutative.

:::proof
For $\mathbf{A}, \mathbf{B} \in \mathbb{R}^{m \times n}$ and $\mathbf{C} \in \mathbb{R}^{n \times p}$, expand element $(i, j)$ of the right-distributive form and split the sum:

$$
\begin{aligned}
((\mathbf{A} + \mathbf{B}) \cdot \mathbf{C})_{ij} &= \sum_{k=1}^n (a_{ik} + b_{ik})\, c_{kj} \\
&= \sum_{k=1}^n a_{ik} c_{kj} + \sum_{k=1}^n b_{ik} c_{kj} \\
&= (\mathbf{A} \cdot \mathbf{C})_{ij} + (\mathbf{B} \cdot \mathbf{C})_{ij}
\end{aligned}
$$

The left-distributive form follows by the identical argument.
:::

## The multiplicative identity

The identity matrix is the neutral element of matrix multiplication: multiplying any compatible matrix by it returns the matrix unchanged, from either side. It is one of the rare matrices that commutes with everything.

$$
\mathbf{I} \cdot \mathbf{A} = \mathbf{A} \cdot \mathbf{I} = \mathbf{A}
$$

The intuition: the $1$ in row $i$ of the identity selects row $i$ of the other matrix, and every other entry in that row of $\mathbf{I}$ is zero, so nothing else contributes. From the right, the $1$ in column $j$ selects column $j$.

:::example
Multiplying from the left selects the rows:

$$
\mathbf{I} \cdot \mathbf{A} = \begin{bmatrix} 1 & 0 & 0 \\ 0 & 1 & 0 \\ 0 & 0 & 1 \end{bmatrix} \cdot \begin{bmatrix} 1 & 2 & 3 \\ 4 & 5 & 6 \\ 7 & 8 & 9 \end{bmatrix} = \begin{bmatrix}
1 \cdot 1 + 0 \cdot 4 + 0 \cdot 7 & 1 \cdot 2 + 0 \cdot 5 + 0 \cdot 8 & 1 \cdot 3 + 0 \cdot 6 + 0 \cdot 9 \\
0 \cdot 1 + 1 \cdot 4 + 0 \cdot 7 & 0 \cdot 2 + 1 \cdot 5 + 0 \cdot 8 & 0 \cdot 3 + 1 \cdot 6 + 0 \cdot 9 \\
0 \cdot 1 + 0 \cdot 4 + 1 \cdot 7 & 0 \cdot 2 + 0 \cdot 5 + 1 \cdot 8 & 0 \cdot 3 + 0 \cdot 6 + 1 \cdot 9
\end{bmatrix} = \begin{bmatrix} 1 & 2 & 3 \\ 4 & 5 & 6 \\ 7 & 8 & 9 \end{bmatrix}
$$

and multiplying from the right selects the columns:

$$
\mathbf{A} \cdot \mathbf{I} = \begin{bmatrix} 1 & 2 & 3 \\ 4 & 5 & 6 \\ 7 & 8 & 9 \end{bmatrix} \cdot \begin{bmatrix} 1 & 0 & 0 \\ 0 & 1 & 0 \\ 0 & 0 & 1 \end{bmatrix} = \begin{bmatrix}
1 \cdot 1 + 2 \cdot 0 + 3 \cdot 0 & 1 \cdot 0 + 2 \cdot 1 + 3 \cdot 0 & 1 \cdot 0 + 2 \cdot 0 + 3 \cdot 1 \\
4 \cdot 1 + 5 \cdot 0 + 6 \cdot 0 & 4 \cdot 0 + 5 \cdot 1 + 6 \cdot 0 & 4 \cdot 0 + 5 \cdot 0 + 6 \cdot 1 \\
7 \cdot 1 + 8 \cdot 0 + 9 \cdot 0 & 7 \cdot 0 + 8 \cdot 1 + 9 \cdot 0 & 7 \cdot 0 + 8 \cdot 0 + 9 \cdot 1
\end{bmatrix} = \begin{bmatrix} 1 & 2 & 3 \\ 4 & 5 & 6 \\ 7 & 8 & 9 \end{bmatrix}
$$
:::

## Multiplying diagonal matrices

Diagonal matrices multiply almost as simply as the identity. Where the identity selects rows or columns, a general diagonal matrix selects and scales them:

$$
\mathbf{D} \cdot \mathbf{A} = \begin{bmatrix} a & 0 & 0 \\ 0 & b & 0 \\ 0 & 0 & c \end{bmatrix} \cdot \begin{bmatrix} 1 & 2 & 3 \\ 4 & 5 & 6 \\ 7 & 8 & 9 \end{bmatrix} = \begin{bmatrix} a & 2a & 3a \\ 4b & 5b & 6b \\ 7c & 8c & 9c \end{bmatrix}
$$

$$
\mathbf{A} \cdot \mathbf{D} = \begin{bmatrix} 1 & 2 & 3 \\ 4 & 5 & 6 \\ 7 & 8 & 9 \end{bmatrix} \cdot \begin{bmatrix} a & 0 & 0 \\ 0 & b & 0 \\ 0 & 0 & c \end{bmatrix} = \begin{bmatrix} a & 2b & 3c \\ 4a & 5b & 6c \\ 7a & 8b & 9c \end{bmatrix}
$$

Formally, let $\mathbf{D} = \mathrm{diag}(d_{11}, \ldots, d_{nn})$ and $\mathbf{A} \in \mathbb{R}^{n \times m}$. In the product $(\mathbf{D}\mathbf{A})_{ij} = \sum_{k=1}^n d_{ik} a_{kj}$ every term with $i \neq k$ vanishes, leaving

$$
(\mathbf{D}\mathbf{A})_{ij} = d_{ii}\, a_{ij}
$$

so **multiplying from the left scales row $i$ of $\mathbf{A}$ by $d_{ii}$**. By the same argument,

$$
(\mathbf{A}\mathbf{D})_{ij} = a_{ij}\, d_{jj}
$$

so **multiplying from the right scales column $j$ of $\mathbf{A}$ by $d_{jj}$**.

:::example
$$
\mathbf{D}\mathbf{A} = \begin{bmatrix} 2 & 0 & 0 \\ 0 & 0 & 0 \\ 0 & 0 & 3 \end{bmatrix} \begin{bmatrix} 1 & 2 \\ 3 & 4 \\ 5 & 6 \end{bmatrix} = \begin{bmatrix} 2 & 4 \\ 0 & 0 \\ 15 & 18 \end{bmatrix} \qquad \mathbf{A}\mathbf{D} = \begin{bmatrix} 1 & 2 & 3 \\ 4 & 5 & 6 \end{bmatrix} \begin{bmatrix} 10 & 0 & 0 \\ 0 & 0 & 0 \\ 0 & 0 & -1 \end{bmatrix} = \begin{bmatrix} 10 & 0 & -3 \\ 40 & 0 & -6 \end{bmatrix}
$$
:::

When both matrices are diagonal it gets simpler still. Every off-diagonal term in the sum vanishes twice over, so the product of two diagonal matrices is the diagonal matrix of pairwise products:

$$
\mathbf{D}\mathbf{E} = \mathrm{diag}(d_1, \ldots, d_n) \cdot \mathrm{diag}(e_1, \ldots, e_n) = \mathrm{diag}(d_1 e_1, \ldots, d_n e_n)
$$

Restricted to the diagonal, matrix multiplication collapses to the element-wise [[hadamard-product|Hadamard product]].

:::example
$$
\mathrm{diag}(2, 3, 4) \cdot \mathrm{diag}(7, 8, 9) = \mathrm{diag}(2 \cdot 7,\ 3 \cdot 8,\ 4 \cdot 9) = \mathrm{diag}(14, 24, 36)
$$
:::

## Mixing vectors and matrices

A vector is just a matrix with one row or one column, so vector-matrix products follow the same dimension rule. For $\mathbf{A} \in \mathbb{R}^{m \times n}$ and a column vector $\mathbf{x} \in \mathbb{R}^{n \times 1}$:

$$
\mathbf{A}\mathbf{x} = \begin{bmatrix}
a_{11} & a_{12} & \dots & a_{1n} \\
a_{21} & a_{22} & \dots & a_{2n} \\
\vdots & \vdots & \ddots & \vdots \\
a_{m1} & a_{m2} & \dots & a_{mn}
\end{bmatrix} \begin{bmatrix} x_1 \\ x_2 \\ \vdots \\ x_n \end{bmatrix} = \begin{bmatrix}
a_{11}x_1 + a_{12}x_2 + \dots + a_{1n}x_n \\
a_{21}x_1 + a_{22}x_2 + \dots + a_{2n}x_n \\
\vdots \\
a_{m1}x_1 + a_{m2}x_2 + \dots + a_{mn}x_n
\end{bmatrix}
$$

The result is a column vector with $m$ components, and the column view reveals it as the linear combination of the columns of $\mathbf{A}$ weighted by the components of $\mathbf{x}$. Every matrix, square or rectangular, therefore defines a [[linear-transformations|linear transformation]] $\mathbb{R}^n\to\mathbb{R}^m$. For a non-square matrix the output has a different dimension than the input, and every output lies in the column space of the matrix.

With the vector on the left it must be transposed for the dimensions to line up. For $\mathbf{x}^\top \in \mathbb{R}^{1 \times n}$ and $\mathbf{A} \in \mathbb{R}^{n \times m}$:

$$
\mathbf{x}^\top\mathbf{A} = \begin{bmatrix} x_1 & x_2 & \dots & x_n \end{bmatrix} \begin{bmatrix}
a_{11} & a_{12} & \dots & a_{1m} \\
a_{21} & a_{22} & \dots & a_{2m} \\
\vdots & \vdots & \ddots & \vdots \\
a_{n1} & a_{n2} & \dots & a_{nm}
\end{bmatrix} = \begin{bmatrix} y_1 & y_2 & \dots & y_m \end{bmatrix}
$$

The result is a row vector, the linear combination of the rows of $\mathbf{A}$ weighted by the components of $\mathbf{x}$, living in the row space of the matrix.

:::example
A right multiplication of a matrix and a vector:

$$
\begin{bmatrix} 1 & 2 \\ 3 & 4 \end{bmatrix} \begin{bmatrix} 5 \\ 6 \end{bmatrix} = \begin{bmatrix} 1 \cdot 5 + 2 \cdot 6 \\ 3 \cdot 5 + 4 \cdot 6 \end{bmatrix} = \begin{bmatrix} 17 \\ 39 \end{bmatrix}
$$

A left multiplication:

$$
\begin{bmatrix} 5 & 6 \end{bmatrix} \begin{bmatrix} 1 & 2 \\ 3 & 4 \end{bmatrix} = \begin{bmatrix} 5 \cdot 1 + 6 \cdot 3 & 5 \cdot 2 + 6 \cdot 4 \end{bmatrix} = \begin{bmatrix} 23 & 34 \end{bmatrix}
$$
:::

## Matrix powers by squaring

Powers of a square matrix, $\mathbf{A}^k$, come up whenever a transformation is applied repeatedly. Naively $\mathbf{A}^k$ costs $k - 1$ multiplications, but associativity allows a much better schedule. The idea for numbers:

$$
a^{10} = a^{5} \cdot a^{5}
$$

Rather than 9 multiplications, we reuse intermediate results:

$$
a^{2} = a \cdot a \qquad a^{4} = a^{2} \cdot a^{2} \qquad a^{5} = a^{4} \cdot a \qquad a^{10} = a^{5} \cdot a^{5}
$$

which is only 4 multiplications. Generalized to any exponent:

$$
a^k = \begin{cases}
1 & \text{if } k = 0 \\
a & \text{if } k = 1 \\
a^{\frac{k}{2}} \cdot a^{\frac{k}{2}} & \text{if } k \text{ is even} \\
a \cdot a^{\frac{k-1}{2}} \cdot a^{\frac{k-1}{2}} & \text{if } k \text{ is odd}
\end{cases}
$$

The identical scheme works for matrices, with the identity matrix playing the role of $1$:

$$
\mathbf{A}^k = \begin{cases}
\mathbf{I} & \text{if } k = 0 \\
\mathbf{A} & \text{if } k = 1 \\
\mathbf{A}^{\frac{k}{2}} \cdot \mathbf{A}^{\frac{k}{2}} & \text{if } k \text{ is even} \\
\mathbf{A} \cdot \mathbf{A}^{\frac{k-1}{2}} \cdot \mathbf{A}^{\frac{k-1}{2}} & \text{if } k \text{ is odd}
\end{cases}
$$

This is exponentiation by squaring, and it computes $\mathbf{A}^k$ in $O(\log k)$ matrix multiplications instead of $O(k)$.

:::example Fibonacci numbers by matrix exponentiation
The Fibonacci recurrence can be written as a matrix-vector product:

$$
\begin{bmatrix} F_k \\ F_{k+1} \end{bmatrix} = \begin{bmatrix} 0 & 1 \\ 1 & 1 \end{bmatrix} \begin{bmatrix} F_{k-1} \\ F_k \end{bmatrix}
$$

Iterating from $F_0 = 0$, $F_1 = 1$ gives

$$
\begin{bmatrix} F_n \\ F_{n+1} \end{bmatrix} = \begin{bmatrix} 0 & 1 \\ 1 & 1 \end{bmatrix}^n \begin{bmatrix} 0 \\ 1 \end{bmatrix}
$$

For $n = 2$:

$$
\begin{bmatrix} 0 & 1 \\ 1 & 1 \end{bmatrix}^2 = \begin{bmatrix} 1 & 1 \\ 1 & 2 \end{bmatrix} \qquad \begin{bmatrix} 1 & 1 \\ 1 & 2 \end{bmatrix} \begin{bmatrix} 0 \\ 1 \end{bmatrix} = \begin{bmatrix} 1 \\ 2 \end{bmatrix} = \begin{bmatrix} F_2 \\ F_3 \end{bmatrix}
$$

Combined with exponentiation by squaring, this computes the $n$-th Fibonacci number in $O(\log n)$ matrix multiplications.
:::

## Matrix chain multiplication

Associativity says every grouping of a chain product gives the same answer, but the groupings can differ wildly in cost. Given matrices $\mathbf{A}_1, \mathbf{A}_2, \ldots, \mathbf{A}_n$ where $\mathbf{A}_i \in \mathbb{R}^{m_{i-1} \times m_i}$, we want the grouping with the fewest scalar multiplications.

:::example
Multiply three matrices of dimensions $k \times 1$, $1 \times k$ and $k \times 1$ in the two possible groupings:

- $(\mathbf{A}\mathbf{B})\mathbf{C}$: the product $\mathbf{A}\mathbf{B}$ is $k \times k$ and costs $k^2$ multiplications, and multiplying the $k \times k$ result by the $k \times 1$ vector costs another $k^2$, for a total of $2k^2$
- $\mathbf{A}(\mathbf{B}\mathbf{C})$: the product $\mathbf{B}\mathbf{C}$ is a scalar costing $k$ multiplications, and scaling the $k \times 1$ vector by it costs another $k$, for a total of $2k$

Same product, $O(k)$ versus $O(k^2)$ work, purely from the choice of grouping.
:::

Finding the optimal grouping is a classic dynamic programming problem. For a chain of $n$ matrices, the matrix-chain algorithm computes the best parenthesization in $O(n^3)$ planning time. This $n$ counts matrices in the chain and is separate from the dimensions that determine the cost of carrying out the chosen products.

## Strassen's algorithm

The definition of the matrix product costs $n^3$ scalar multiplications for two $n \times n$ matrices: $n^2$ entries, each a sum of $n$ products. Strassen's algorithm does asymptotically better by multiplying submatrices instead of elements.

Partition each factor into four $\frac{n}{2} \times \frac{n}{2}$ blocks. The naive block computation needs 8 block multiplications, and the recurrence $T(n) = 8\,T\left(\frac{n}{2}\right) + O(n^2)$ resolves to the familiar $O(n^3)$. Strassen found seven cleverly chosen combinations that suffice:

$$
\begin{aligned}
M_1 &= (\mathbf{A}_{11} + \mathbf{A}_{22})(\mathbf{B}_{11} + \mathbf{B}_{22}) \\
M_2 &= (\mathbf{A}_{21} + \mathbf{A}_{22})\mathbf{B}_{11} \\
M_3 &= \mathbf{A}_{11}(\mathbf{B}_{12} - \mathbf{B}_{22}) \\
M_4 &= \mathbf{A}_{22}(\mathbf{B}_{21} - \mathbf{B}_{11}) \\
M_5 &= (\mathbf{A}_{11} + \mathbf{A}_{12})\mathbf{B}_{22} \\
M_6 &= (\mathbf{A}_{21} - \mathbf{A}_{11})(\mathbf{B}_{11} + \mathbf{B}_{12}) \\
M_7 &= (\mathbf{A}_{12} - \mathbf{A}_{22})(\mathbf{B}_{21} + \mathbf{B}_{22})
\end{aligned}
$$

from which the four blocks of the result reassemble with additions only:

$$
\mathbf{C}_{11} = M_1 + M_4 - M_5 + M_7 \qquad \mathbf{C}_{12} = M_3 + M_5 \qquad \mathbf{C}_{21} = M_2 + M_4 \qquad \mathbf{C}_{22} = M_1 - M_2 + M_3 + M_6
$$

Applied recursively, the recurrence becomes $T(n) = 7\,T\left(\frac{n}{2}\right) + O(n^2)$, which resolves to $O(n^{\log_2 7}) \approx O(n^{2.81})$.

The speedup has a price. Numerical stability is somewhat reduced because the intermediate combinations involve subtractions that can cancel, and memory usage grows: both factors must be padded to the next power of two, inflating storage by up to a factor of four, and the seven auxiliary matrices each hold a quarter of the padded data.

:::note Winograd's algorithm
Winograd's variant of Strassen's scheme keeps the seven multiplications but reduces the number of additions, improving the constant factor. The famous $O(n^{2.37})$-style exponents belong to a different family, starting with the Coppersmith-Winograd algorithm, which pushes the exponent below $2.373$ but is only faster for matrices far too large to occur in practice. These algorithms are of mostly theoretical interest, while Strassen's is genuinely used.
:::
