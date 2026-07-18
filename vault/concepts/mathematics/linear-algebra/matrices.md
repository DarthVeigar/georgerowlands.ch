---
title: Matrices
type: concept
created: 2026-07-17
updated: 2026-07-18
tags: [linear-algebra, math]
status: mature
sources: ["src:b6af326de2"]
---

# Matrices

A matrix is a rectangle of objects arranged in rows and columns, like a chessboard, or a 2D array to a computer scientist. A matrix with $m$ rows and $n$ columns is called an $m \times n$ matrix, and the number of rows and columns define its dimensions. The objects are called elements or entries. A matrix containing only real numbers is a real matrix:

$$
\mathbf{A} = \begin{bmatrix}
a_{11} & a_{12} & \cdots & a_{1n} \\
a_{21} & a_{22} & \cdots & a_{2n} \\
\vdots & \vdots & \ddots & \vdots \\
a_{m1} & a_{m2} & \cdots & a_{mn}
\end{bmatrix} \in \mathbb{R}^{m \times n}
$$

Elements are indexed by row first, then column: $a_{ij}$, sometimes written $(\mathbf{A})_{ij}$, is the element in the $i$-th row and $j$-th column. A matrix can therefore also be defined compactly as $\mathbf{A} = [a_{ij}]_{1 \leq i \leq m,\ 1 \leq j \leq n}$.

:::example
$$
\mathbf{A} = \begin{bmatrix} 1 & 2 & 3 \\ 4 & 5 & 6 \end{bmatrix} \qquad \mathbf{B} = \begin{bmatrix} 1 & 1 & 1 \\ 1 & 1 & 1 \\ 1 & 1 & 1 \end{bmatrix}
$$
:::

:::warning
Dimensions are always written rows first, columns second. A matrix with 2 rows and 3 columns is a $2 \times 3$ matrix, $\mathbf{A} \in \mathbb{R}^{2 \times 3}$, never a $3 \times 2$ matrix.
:::

A matrix with only one row is called a row vector, and one with only one column a column vector. When we talk about [[vectors]] we usually mean column vectors. A $1 \times 1$ matrix is just a number, a scalar, and the brackets are dropped. To tell the three apart we write matrices as bold capital letters, column vectors as bold lowercase letters, and scalars as plain lowercase letters.

:::example
A column vector, our usual vector:

$$
\mathbf{v} \in \mathbb{R}^{n \times 1} = \begin{bmatrix} v_1 \\ v_2 \\ \vdots \\ v_n \end{bmatrix}
$$

A row vector:

$$
\mathbf{v} \in \mathbb{R}^{1 \times n} = \begin{bmatrix} v_1 & v_2 & \cdots & v_n \end{bmatrix}
$$

A scalar:

$$
v \in \mathbb{R}^{1 \times 1} = \begin{bmatrix} v \end{bmatrix} = v
$$
:::

## Outer product

A matrix can be constructed from two vectors via the **outer product**. Where the [[inner-product|dot product]] multiplies a row vector with a column vector and returns a scalar, the outer product multiplies a column vector with a row vector and returns a matrix. For $\mathbf{x} \in \mathbb{R}^{m \times 1}$ and $\mathbf{y} \in \mathbb{R}^{n \times 1}$, the result is $\mathbf{A} \in \mathbb{R}^{m \times n}$, written either as a matrix product or with the symbol $\otimes$:

$$
\mathbf{A} = \mathbf{x}\mathbf{y}^\top = \mathbf{x} \otimes \mathbf{y} = \begin{bmatrix} x_1 \\ x_2 \\ \vdots \\ x_m \end{bmatrix} \begin{bmatrix} y_1 & y_2 & \dots & y_n \end{bmatrix} = \begin{bmatrix}
x_1y_1 & x_1y_2 & \dots & x_1y_n \\
x_2y_1 & x_2y_2 & \dots & x_2y_n \\
\vdots & \vdots & \ddots & \vdots \\
x_my_1 & x_my_2 & \dots & x_my_n
\end{bmatrix}
$$

Entry by entry, $(\mathbf{A})_{ij} = x_i y_j$. Every column of the result is the first vector scaled by one component of the second, and every row is the second vector scaled by one component of the first. The columns are therefore all multiples of each other. If both vectors are nonzero, the largest independent set among the columns has size one, so the outer product has [[matrix-rank|rank]] one. If either vector is zero, the result is the zero matrix and has rank zero.

:::example
$$
\begin{bmatrix} 1 \\ 2 \\ 3 \end{bmatrix} \begin{bmatrix} 4 & 5 & 6 \end{bmatrix} = \begin{bmatrix}
1 \cdot 4 & 1 \cdot 5 & 1 \cdot 6 \\
2 \cdot 4 & 2 \cdot 5 & 2 \cdot 6 \\
3 \cdot 4 & 3 \cdot 5 & 3 \cdot 6
\end{bmatrix} = \begin{bmatrix}
4 & 5 & 6 \\
8 & 10 & 12 \\
12 & 15 & 18
\end{bmatrix}
$$
:::

## Square matrices

A **square matrix** has equally many rows and columns. The shared count $n$ is called the order of the matrix, so a square matrix of order $n$ is $\mathbf{A} \in \mathbb{R}^{n \times n}$. Square matrices have many special properties and show up constantly in applications.

:::example
$$
\mathbf{A} = \begin{bmatrix} 1 & 2 & 3 \\ 4 & 5 & 6 \\ 7 & 8 & 9 \end{bmatrix}
$$
:::

## The zero matrix

A matrix whose elements are all zero is called a **zero matrix** or null matrix, written $\mathbf{O}$ with the dimensions implied by context, or $\mathbf{O}_{m \times n}$ when they should be explicit:

$$
\mathbf{O} = \begin{bmatrix} 0 & 0 & 0 \\ 0 & 0 & 0 \\ 0 & 0 & 0 \end{bmatrix}
$$

If the matrix is a column vector, this is the zero vector $\mathbf{0}$.

## Diagonal matrices

A **diagonal matrix** is a square matrix in which every element off the main diagonal is zero. The main diagonal runs from the top left to the bottom right, the entries $a_{ij}$ with $i = j$. So a diagonal matrix satisfies $a_{ij} = 0$ for all $i \neq j$, and it is fully specified by its diagonal entries:

$$
\mathbf{D} = \mathrm{diag}(d_{11}, d_{22}, \ldots, d_{nn}) = \begin{bmatrix}
d_{11} & 0 & \cdots & 0 \\
0 & d_{22} & \cdots & 0 \\
\vdots & \vdots & \ddots & \vdots \\
0 & 0 & \cdots & d_{nn}
\end{bmatrix}
$$

:::example
$$
\mathbf{D} = \begin{bmatrix} 1 & 0 & 0 \\ 0 & 2 & 0 \\ 0 & 0 & 3 \end{bmatrix} = \mathrm{diag}(1, 2, 3)
$$
:::

The notion extends to non-square matrices: such a matrix is still called diagonal when all entries off the main diagonal are zero.

:::example
$$
\mathbf{D}_1 = \begin{bmatrix} 1 & 0 & 0 \\ 0 & 4 & 0 \\ 0 & 0 & -3 \\ 0 & 0 & 0 \end{bmatrix} \quad \text{and} \quad \mathbf{D}_2 = \begin{bmatrix} 1 & 0 & 0 & 0 & 0 \\ 0 & 4 & 0 & 0 & 0 \\ 0 & 0 & -3 & 0 & 0 \end{bmatrix}
$$
:::

## The identity matrix

An **identity matrix**, sometimes called a unit matrix, is a square diagonal matrix whose diagonal entries are all $1$. It is written $\mathbf{I}$, or $\mathbf{I}_n$ when the order matters.

:::example
$$
\mathbf{I}_3 = \begin{bmatrix} 1 & 0 & 0 \\ 0 & 1 & 0 \\ 0 & 0 & 1 \end{bmatrix} = \mathrm{diag}(1, 1, 1)
$$
:::

## Matrix addition

Two matrices can be added when they have the same dimensions, $\mathbf{A}, \mathbf{B} \in \mathbb{R}^{m \times n}$. Addition is element-wise:

$$
\mathbf{A} + \mathbf{B} = \begin{bmatrix}
a_{11} + b_{11} & a_{12} + b_{12} & \cdots & a_{1n} + b_{1n} \\
a_{21} + b_{21} & a_{22} + b_{22} & \cdots & a_{2n} + b_{2n} \\
\vdots & \vdots & \ddots & \vdots \\
a_{m1} + b_{m1} & a_{m2} + b_{m2} & \cdots & a_{mn} + b_{mn}
\end{bmatrix}
$$

or formally, $(\mathbf{A} + \mathbf{B})_{ij} = (\mathbf{A})_{ij} + (\mathbf{B})_{ij}$.

:::example
$$
\begin{bmatrix} 1 & 2 & 3 \\ 4 & 5 & 6 \end{bmatrix} + \begin{bmatrix} 7 & 8 & 9 \\ 10 & 11 & 12 \end{bmatrix} = \begin{bmatrix} 8 & 10 & 12 \\ 14 & 16 & 18 \end{bmatrix}
$$
:::

### Additive identity

As expected, adding the zero matrix changes nothing:

$$
\mathbf{A} + \mathbf{O} = \mathbf{A}
$$

### Additive inverse

For every matrix there is another that brings the sum back to the zero matrix:

$$
\mathbf{A} + \mathbf{B} = \mathbf{O}
$$

This $\mathbf{B}$ is the additive inverse of $\mathbf{A}$, written $-\mathbf{A}$, and it negates every element: $(-\mathbf{A})_{ij} = -(\mathbf{A})_{ij}$. Subtraction is then defined as adding the additive inverse:

$$
\mathbf{A} - \mathbf{B} = \mathbf{A} + (-\mathbf{B})
$$

:::example
$$
\mathbf{A} - \mathbf{B} = \begin{bmatrix} 7 & 8 & 9 \\ 10 & 11 & 12 \end{bmatrix} - \begin{bmatrix} 1 & 2 & 3 \\ 4 & 5 & 6 \end{bmatrix} = \begin{bmatrix} 6 & 6 & 6 \\ 6 & 6 & 6 \end{bmatrix}
$$
:::

## Scalar multiplication

Multiplying a matrix by a scalar multiplies every element:

$$
s \cdot \mathbf{A} = \begin{bmatrix}
s \cdot a_{11} & s \cdot a_{12} & \cdots & s \cdot a_{1n} \\
s \cdot a_{21} & s \cdot a_{22} & \cdots & s \cdot a_{2n} \\
\vdots & \vdots & \ddots & \vdots \\
s \cdot a_{m1} & s \cdot a_{m2} & \cdots & s \cdot a_{mn}
\end{bmatrix}
$$

or formally, $(s \cdot \mathbf{A})_{ij} = s \cdot (\mathbf{A})_{ij}$.

:::example
$$
5 \cdot \begin{bmatrix} 1 & 2 & 3 \\ 4 & 5 & 6 \end{bmatrix} = \begin{bmatrix} 5 & 10 & 15 \\ 20 & 25 & 30 \end{bmatrix}
$$
:::

Matrix multiplication is a larger topic of its own and gets a dedicated page: [[matrix-multiplication]]. The rest of this page covers the special matrix forms and operations that live on top of addition and multiplication.

## Triangular matrices

A **triangular matrix** is a square matrix in which all elements on one side of the main diagonal are zero. If the nonzero elements live below the diagonal it is a **lower triangular matrix**:

$$
(\mathbf{L})_{ij} = 0 \text{ for all } i < j
$$

If they live above the diagonal it is an **upper triangular matrix**:

$$
(\mathbf{U})_{ij} = 0 \text{ for all } i > j
$$

Note that the diagonal itself may contain zeros: triangularity only constrains the two off-diagonal regions.

:::example
A lower and an upper triangular matrix:

$$
\mathbf{L} = \begin{bmatrix} 1 & 0 & 0 \\ 2 & 3 & 0 \\ 4 & 5 & 6 \end{bmatrix} \qquad \mathbf{U} = \begin{bmatrix} 1 & 2 & 3 \\ 0 & 0 & 5 \\ 0 & 0 & 6 \end{bmatrix}
$$
:::

Adding two triangular matrices of the same type clearly gives a triangular matrix of the same type. Multiplication is more interesting. Starting visually with two lower triangular matrices:

$$
\begin{bmatrix} 1 & 0 & 0 \\ 2 & 3 & 0 \\ 4 & 5 & 6 \end{bmatrix} \cdot \begin{bmatrix} a & 0 & 0 \\ b & c & 0 \\ d & e & f \end{bmatrix} = \begin{bmatrix}
a & 0 & 0 \\
2a + 3b & 3c & 0 \\
4a + 5b + 6d & 5c + 6e & 6f
\end{bmatrix}
$$

The product is again lower triangular. Formally, let $\mathbf{L}_1$ and $\mathbf{L}_2$ be $n \times n$ lower triangular, so $(\mathbf{L}_1)_{ij} = 0$ and $(\mathbf{L}_2)_{ij} = 0$ for $i < j$. In the product

$$
(\mathbf{L}_1\mathbf{L}_2)_{ij} = \sum_{k=1}^n (\mathbf{L}_1)_{ik} (\mathbf{L}_2)_{kj}
$$

take $i < j$ and ask which terms can be nonzero. For $k \leq i$ we have $k < j$, so $(\mathbf{L}_2)_{kj} = 0$ and those terms vanish. For $k > i$ we have $(\mathbf{L}_1)_{ik} = 0$ and those terms vanish too. So $(\mathbf{L}_1\mathbf{L}_2)_{ij} = 0$ for $i < j$, which is exactly the definition of lower triangular.

:::example
$$
\mathbf{L}_1\mathbf{L}_2 = \begin{bmatrix} 1 & 0 & 0 \\ 2 & 3 & 0 \\ 4 & 5 & 6 \end{bmatrix} \begin{bmatrix} 7 & 0 & 0 \\ 8 & 9 & 0 \\ 10 & 11 & 12 \end{bmatrix} = \begin{bmatrix}
7 & 0 & 0 \\
14 + 24 & 27 & 0 \\
28 + 40 + 60 & 45 + 66 & 72
\end{bmatrix} = \begin{bmatrix} 7 & 0 & 0 \\ 38 & 27 & 0 \\ 128 & 111 & 72 \end{bmatrix}
$$
:::

The same holds for two upper triangular matrices:

$$
\begin{bmatrix} 1 & 2 & 3 \\ 0 & 4 & 5 \\ 0 & 0 & 6 \end{bmatrix} \cdot \begin{bmatrix} a & b & c \\ 0 & d & e \\ 0 & 0 & f \end{bmatrix} = \begin{bmatrix}
a & b + 2d & c + 2e + 3f \\
0 & 4d & 5e + 6f \\
0 & 0 & 6f
\end{bmatrix}
$$

Formally, if $(\mathbf{U}_1)_{ij} = 0$ and $(\mathbf{U}_2)_{ij} = 0$ for $i > j$, then in $(\mathbf{U}_1\mathbf{U}_2)_{ij} = \sum_k (\mathbf{U}_1)_{ik}(\mathbf{U}_2)_{kj}$ a term can only survive when $i \leq k$ and $k \leq j$ at once. For $i > j$ no such $k$ exists, so the product vanishes below the diagonal and is again upper triangular.

:::example
$$
\mathbf{U}_1\mathbf{U}_2 = \begin{bmatrix} 1 & 2 & 3 \\ 0 & 4 & 5 \\ 0 & 0 & 6 \end{bmatrix} \begin{bmatrix} 7 & 8 & 9 \\ 0 & 10 & 11 \\ 0 & 0 & 12 \end{bmatrix} = \begin{bmatrix}
7 & 8 + 20 & 9 + 22 + 36 \\
0 & 40 & 44 + 60 \\
0 & 0 & 72
\end{bmatrix} = \begin{bmatrix} 7 & 28 & 67 \\ 0 & 40 & 104 \\ 0 & 0 & 72 \end{bmatrix}
$$
:::

Mixing the two types breaks the pattern. The product of a lower and an upper triangular matrix is not triangular in general, unless one of the factors is diagonal, in which case it only scales rows or columns of the other and the type survives.

:::example
$$
\mathbf{U}\mathbf{L} = \begin{bmatrix} 1 & 2 \\ 0 & 3 \end{bmatrix} \begin{bmatrix} 4 & 0 \\ 5 & 6 \end{bmatrix} = \begin{bmatrix} 4 + 10 & 0 + 12 \\ 0 + 15 & 0 + 18 \end{bmatrix} = \begin{bmatrix} 14 & 12 \\ 15 & 18 \end{bmatrix}
$$
:::

A triangular matrix times a general matrix "mixes" the rows or columns of the general matrix in a one-sided way. Multiplying a lower triangular matrix from the left:

$$
\begin{bmatrix} a & 0 & 0 \\ b & c & 0 \\ d & e & f \end{bmatrix} \cdot \begin{bmatrix} x_1 & y_1 & z_1 \\ x_2 & y_2 & z_2 \\ x_3 & y_3 & z_3 \end{bmatrix} = \begin{bmatrix}
a x_1 & a y_1 & a z_1 \\
b x_1 + c x_2 & b y_1 + c y_2 & b z_1 + c z_2 \\
d x_1 + e x_2 + f x_3 & d y_1 + e y_2 + f y_3 & d z_1 + e z_2 + f z_3
\end{bmatrix}
$$

Each row of the result is a combination of the rows up to and including that row of the original matrix: $(\mathbf{L}\mathbf{A})_{ij}$ depends only on rows $1, \dots, i$ of $\mathbf{A}$. Multiplying a lower triangular matrix from the right instead:

$$
\begin{bmatrix} x_1 & y_1 & z_1 \\ x_2 & y_2 & z_2 \\ x_3 & y_3 & z_3 \end{bmatrix} \cdot \begin{bmatrix} a & 0 & 0 \\ b & c & 0 \\ d & e & f \end{bmatrix} = \begin{bmatrix}
x_1 a + y_1 b + z_1 d & y_1 c + z_1 e & z_1 f \\
x_2 a + y_2 b + z_2 d & y_2 c + z_2 e & z_2 f \\
x_3 a + y_3 b + z_3 d & y_3 c + z_3 e & z_3 f
\end{bmatrix}
$$

Each column of the result is a combination of the columns from that column onward: $(\mathbf{A}\mathbf{L})_{ij}$ depends only on columns $j, \dots, n$ of $\mathbf{A}$.

The upper triangular cases mirror this. From the left, each output row mixes the rows below it:

$$
\begin{bmatrix} a & b & c \\ 0 & d & e \\ 0 & 0 & f \end{bmatrix} \cdot \begin{bmatrix} x_1 & y_1 & z_1 \\ x_2 & y_2 & z_2 \\ x_3 & y_3 & z_3 \end{bmatrix} = \begin{bmatrix}
a x_1 + b x_2 + c x_3 & a y_1 + b y_2 + c y_3 & a z_1 + b z_2 + c z_3 \\
d x_2 + e x_3 & d y_2 + e y_3 & d z_2 + e z_3 \\
f x_3 & f y_3 & f z_3
\end{bmatrix}
$$

so $(\mathbf{U}\mathbf{A})_{ij}$ depends only on rows $i, \dots, n$. From the right, each output column mixes the columns up to it:

$$
\begin{bmatrix} x_1 & y_1 & z_1 \\ x_2 & y_2 & z_2 \\ x_3 & y_3 & z_3 \end{bmatrix} \cdot \begin{bmatrix} a & b & c \\ 0 & d & e \\ 0 & 0 & f \end{bmatrix} = \begin{bmatrix}
x_1 a & x_1 b + y_1 d & x_1 c + y_1 e + z_1 f \\
x_2 a & x_2 b + y_2 d & x_2 c + y_2 e + z_2 f \\
x_3 a & x_3 b + y_3 d & x_3 c + y_3 e + z_3 f
\end{bmatrix}
$$

so $(\mathbf{A}\mathbf{U})_{ij}$ depends only on columns $1, \dots, j$.

In summary:

- adding two triangular matrices of the same type gives the same type, while mixing types gives a general matrix
- multiplying two triangular matrices of the same type gives the same type, while a lower times an upper triangular matrix is a general matrix
- lower triangular from the left mixes rows above, lower triangular from the right mixes columns to the right
- upper triangular from the left mixes rows below, upper triangular from the right mixes columns to the left

## The transpose

The **transpose** of a matrix swaps its rows and columns and is written $\mathbf{A}^\top$. The element in row $i$, column $j$ of $\mathbf{A}$ becomes the element in row $j$, column $i$ of $\mathbf{A}^\top$:

$$
\mathbf{A} = \begin{bmatrix}
a_{11} & a_{12} & \cdots & a_{1n} \\
a_{21} & a_{22} & \cdots & a_{2n} \\
\vdots & \vdots & \ddots & \vdots \\
a_{m1} & a_{m2} & \cdots & a_{mn}
\end{bmatrix} \quad \Longrightarrow \quad \mathbf{A}^\top = \begin{bmatrix}
a_{11} & a_{21} & \cdots & a_{m1} \\
a_{12} & a_{22} & \cdots & a_{m2} \\
\vdots & \vdots & \ddots & \vdots \\
a_{1n} & a_{2n} & \cdots & a_{mn}
\end{bmatrix}
$$

Formally $(\mathbf{A}^\top)_{ij} = (\mathbf{A})_{ji}$. The transpose of an $m \times n$ matrix is $n \times m$, and transposing swaps row and column vectors into each other.

:::example
$$
\mathbf{A} = \begin{bmatrix} 1 & 2 & 3 \\ 4 & 5 & 6 \end{bmatrix} \quad \Longrightarrow \quad \mathbf{A}^\top = \begin{bmatrix} 1 & 4 \\ 2 & 5 \\ 3 & 6 \end{bmatrix}
$$

Transposing a column vector gives a row vector, which is handy for writing vectors compactly in running text, so textbooks often define vectors as transposed column vectors:

$$
\mathbf{v} = \begin{bmatrix} v_1 \\ v_2 \\ \vdots \\ v_n \end{bmatrix} \quad \Longrightarrow \quad \mathbf{v}^\top = \begin{bmatrix} v_1 & v_2 & \cdots & v_n \end{bmatrix}
$$
:::

Transposing twice returns the original:

$$
(\mathbf{A}^\top)^\top = \mathbf{A}
$$

When the transpose is applied to a compound expression, the order of the factors reverses. For addition this is invisible since addition is commutative, but for multiplication it matters:

$$
\begin{aligned}
(\mathbf{A} + \mathbf{B})^\top &= \mathbf{A}^\top + \mathbf{B}^\top \\
(\mathbf{A} \cdot \mathbf{B})^\top &= \mathbf{B}^\top \cdot \mathbf{A}^\top \\
(\mathbf{ABCD})^\top &= \mathbf{D}^\top \cdot \mathbf{C}^\top \cdot \mathbf{B}^\top \cdot \mathbf{A}^\top
\end{aligned}
$$

### Symmetric matrices

A matrix equal to its own transpose is called **symmetric**: $\mathbf{A} = \mathbf{A}^\top$, that is $a_{ij} = a_{ji}$ for every element. Only square matrices can be symmetric, since otherwise the transpose would have different dimensions. Every diagonal matrix is symmetric, because all off-diagonal elements are zero.

:::example
$$
\mathbf{A} = \begin{bmatrix} 1 & 2 & 3 \\ 2 & 4 & 5 \\ 3 & 5 & 6 \end{bmatrix} = \mathbf{A}^\top \qquad \mathbf{D} = \begin{bmatrix} 1 & 0 & 0 \\ 0 & 2 & 0 \\ 0 & 0 & 3 \end{bmatrix} = \mathbf{D}^\top
$$
:::

### Skew-symmetric matrices

A **skew-symmetric** matrix equals the negative of its transpose: $\mathbf{A} = -\mathbf{A}^\top$, that is $a_{ij} = -a_{ji}$. In particular the diagonal entries satisfy $a_{ii} = -a_{ii}$, so they are all zero.

:::example
$$
\mathbf{A} = \begin{bmatrix} 0 & 2 & -3 \\ -2 & 0 & 5 \\ 3 & -5 & 0 \end{bmatrix} \quad \Longrightarrow \quad \mathbf{A}^\top = \begin{bmatrix} 0 & -2 & 3 \\ 2 & 0 & -5 \\ -3 & 5 & 0 \end{bmatrix} = -\mathbf{A}
$$
:::

### Transposing on a computer

On a computer, transposing a matrix often requires no work at all: instead of moving data, you just change how you access it, reading column by column rather than row by row.

![Transposing can be done lazily by swapping the access pattern instead of moving data.|420](../../../assets/matrices/matrix-transpose-on-computers.png)

For one or two accesses this is much faster than physically transposing. If the transposed matrix is read many times, physically transposing first pays off because of memory locality. A square matrix can be transposed in place by swapping each pair of elements across the diagonal:

```java
for (int i = 0; i < n; i++) {
    for (int j = i + 1; j < n; j++) {
        swap(A[i][j], A[j][i]);
    }
}
```

Non-square matrices need a slightly more involved algorithm, since the shape itself changes.

## The inverse

The **inverse** of a matrix, written $\mathbf{A}^{-1}$, is the multiplicative counterpart of the matrix: multiplying the two in either order gives the identity matrix.

$$
\mathbf{A} \cdot \mathbf{A}^{-1} = \mathbf{A}^{-1} \cdot \mathbf{A} = \mathbf{I}
$$

Not every matrix has an inverse. A matrix with an inverse is called regular, invertible or non-singular, and one without is called degenerate, singular or non-invertible. How to compute the inverse, and how to tell whether one exists, is the subject of [[matrix-inverse]] and is closely tied to the [[matrix-rank]] of the matrix.

:::example
Invertibility is not visually obvious. This random-looking matrix is invertible:

$$
\mathbf{A} = \begin{bmatrix} 1 & 2 & 1 \\ 4 & 4 & 5 \\ 6 & 7 & 7 \end{bmatrix} \quad \text{with} \quad \mathbf{A}^{-1} = \begin{bmatrix} -7 & -7 & 6 \\ 2 & 1 & -1 \\ 4 & 5 & -4 \end{bmatrix}
$$

while this much simpler one is not:

$$
\mathbf{A} = \begin{bmatrix} 2 & 4 \\ 2 & 4 \end{bmatrix}
$$
:::

### Permutation matrices

A **permutation matrix** is a square matrix that reorders the rows or columns of another matrix or vector. A permutation itself is a reordering of elements, formalized as a bijective function $\pi: \{1, 2, \dots, n\} \to \{1, 2, \dots, n\}$ in which each number appears exactly once as an output.

:::example
The permutation $\pi$ with $\pi(1) = 2$, $\pi(2) = 1$, $\pi(3) = 3$ swaps the first two elements and leaves the third. Because a permutation is a bijection, it has an inverse function $\pi^{-1}$ with $\pi^{-1}(\pi(i)) = i$, which here coincides with $\pi$ itself.
:::

Permutations compose: applying $\pi_1$ and then $\pi_2$ gives the permutation $(\pi_2 \circ \pi_1)(i) = \pi_2(\pi_1(i))$. The inverse of a composition undoes the last permutation first:

$$
(\pi_2 \circ \pi_1)^{-1} = \pi_1^{-1} \circ \pi_2^{-1}
$$

To permute the components of a vector we encode the permutation as a matrix, since multiplying a vector by a matrix transforms it into another vector. The **permutation matrix** $\mathbf{P} \in \mathbb{R}^{n \times n}$ of a permutation $\pi$ is obtained by permuting the rows of the identity matrix $\mathbf{I}_n$ accordingly:

$$
(\mathbf{P})_{ij} = \begin{cases} 1 & \text{if } j = \pi(i) \\ 0 & \text{otherwise} \end{cases}
$$

Each row and each column contains exactly one $1$. In row $i$, the position of the $1$ says where the $i$-th entry of the input goes in the output.

:::example
Take

$$
\mathbf{P} = \begin{bmatrix} 0 & 1 & 0 \\ 0 & 0 & 1 \\ 1 & 0 & 0 \end{bmatrix}
$$

Row one of $\mathbf{P}$ is $(0, 1, 0)$, so the first entry of the output is $0 \cdot x_1 + 1 \cdot x_2 + 0 \cdot x_3 = x_2$. Row two picks out $x_3$, row three picks out $x_1$:

$$
\mathbf{P}\mathbf{x} = \begin{bmatrix} x_2 \\ x_3 \\ x_1 \end{bmatrix}
$$

To undo this we need $\mathbf{Q}$ with $\mathbf{Q}\mathbf{P}\mathbf{x} = \mathbf{x}$: it must move $x_2$ from position one back to position two, $x_3$ from two to three, and $x_1$ from three to one. So $\mathbf{Q}$ has its ones at row 1 column 3, row 2 column 1, row 3 column 2:

$$
\mathbf{Q} = \begin{bmatrix} 0 & 0 & 1 \\ 1 & 0 & 0 \\ 0 & 1 & 0 \end{bmatrix}, \qquad \mathbf{Q} \begin{bmatrix} x_2 \\ x_3 \\ x_1 \end{bmatrix} = \begin{bmatrix} x_1 \\ x_2 \\ x_3 \end{bmatrix}
$$

Comparing the two, $\mathbf{Q}$ is exactly the transpose of $\mathbf{P}$:

$$
\mathbf{P}^\top = \begin{bmatrix} 0 & 0 & 1 \\ 1 & 0 & 0 \\ 0 & 1 & 0 \end{bmatrix} = \mathbf{Q}
$$

This is always true: the inverse of a permutation matrix is its transpose.
:::

Composing permutation matrices composes the underlying permutations, and inverting inverts them:

$$
\mathbf{P}_{\pi_2} \mathbf{P}_{\pi_1} = \mathbf{P}_{\pi_2 \circ \pi_1} \qquad \mathbf{P}_{\pi}^{-1} = \mathbf{P}_{\pi^{-1}} = \mathbf{P}_{\pi}^\top
$$

:::example
For the permutation $\pi(1) = 3$, $\pi(2) = 1$, $\pi(3) = 4$, $\pi(4) = 2$:

$$
\mathbf{P} = \begin{bmatrix} 0 & 0 & 1 & 0 \\ 1 & 0 & 0 & 0 \\ 0 & 0 & 0 & 1 \\ 0 & 1 & 0 & 0 \end{bmatrix}, \qquad \mathbf{P} \begin{bmatrix} a \\ b \\ c \\ d \end{bmatrix} = \begin{bmatrix} c \\ a \\ d \\ b \end{bmatrix}
$$

The inverse permutation is $\pi^{-1}(1) = 2$, $\pi^{-1}(2) = 4$, $\pi^{-1}(3) = 1$, $\pi^{-1}(4) = 3$, and multiplying back with the transpose undoes the reordering:

$$
\mathbf{P}^{-1} = \mathbf{P}^\top = \begin{bmatrix} 0 & 1 & 0 & 0 \\ 0 & 0 & 0 & 1 \\ 1 & 0 & 0 & 0 \\ 0 & 0 & 1 & 0 \end{bmatrix}, \qquad \mathbf{P}^\top \begin{bmatrix} c \\ a \\ d \\ b \end{bmatrix} = \begin{bmatrix} a \\ b \\ c \\ d \end{bmatrix}
$$
:::

Since multiplying on the left transforms the rows and multiplying on the right transforms the columns, $\mathbf{P}\mathbf{A}$ permutes the rows of $\mathbf{A}$ while $\mathbf{A}\mathbf{P}$ permutes its columns.

:::example
Swapping the first two rows of a matrix, and the first two columns:

$$
\mathbf{P} = \begin{bmatrix} 0 & 1 & 0 \\ 1 & 0 & 0 \\ 0 & 0 & 1 \end{bmatrix}, \qquad \mathbf{P}\mathbf{A} = \begin{bmatrix} 0 & 1 & 0 \\ 1 & 0 & 0 \\ 0 & 0 & 1 \end{bmatrix} \begin{bmatrix} 1 & 2 & 3 \\ 4 & 5 & 6 \\ 7 & 8 & 9 \end{bmatrix} = \begin{bmatrix} 4 & 5 & 6 \\ 1 & 2 & 3 \\ 7 & 8 & 9 \end{bmatrix}
$$

$$
\mathbf{A}\mathbf{P} = \begin{bmatrix} 1 & 2 & 3 \\ 4 & 5 & 6 \\ 7 & 8 & 9 \end{bmatrix} \begin{bmatrix} 0 & 1 & 0 \\ 1 & 0 & 0 \\ 0 & 0 & 1 \end{bmatrix} = \begin{bmatrix} 2 & 1 & 3 \\ 5 & 4 & 6 \\ 8 & 7 & 9 \end{bmatrix}
$$
:::

## The Frobenius norm

The **Frobenius norm** measures the size of a matrix as the square root of the sum of the squares of all its elements. For $\mathbf{A} \in \mathbb{R}^{m \times n}$:

$$
\lVert\mathbf{A}\rVert_F = \sqrt{\sum_{i=1}^m \sum_{j=1}^n a_{ij}^2}
$$

Equivalently, flatten the matrix into one long vector and take its Euclidean norm.

:::example
$$
\mathbf{A} = \begin{bmatrix} 1 & 2 & 3 \\ 4 & 5 & 6 \end{bmatrix}, \qquad \lVert\mathbf{A}\rVert_F = \sqrt{1^2 + 2^2 + 3^2 + 4^2 + 5^2 + 6^2} = \sqrt{91} \approx 9.539
$$
:::

## The trace

The **trace** of a square matrix is the sum of its diagonal elements, written $\mathrm{tr}(\mathbf{A})$:

$$
\mathrm{tr}(\mathbf{A}) = \sum_{i=1}^n a_{ii} = a_{11} + a_{22} + \cdots + a_{nn}
$$

:::example
$$
\mathrm{tr}\left(\begin{bmatrix} 1 & 2 & 3 \\ 4 & 5 & 6 \\ 7 & 8 & 9 \end{bmatrix}\right) = 1 + 5 + 9 = 15
$$
:::

Useful properties follow directly from the definition. The trace is linear:

$$
\mathrm{tr}(\mathbf{A} + \mathbf{B}) = \mathrm{tr}(\mathbf{A}) + \mathrm{tr}(\mathbf{B}) \qquad \mathrm{tr}(s\mathbf{A}) = s\,\mathrm{tr}(\mathbf{A})
$$

invariant under transposition, $\mathrm{tr}(\mathbf{A}^\top) = \mathrm{tr}(\mathbf{A})$, and cyclic under multiplication:

$$
\mathrm{tr}(\mathbf{A}\mathbf{B}) = \mathrm{tr}(\mathbf{B}\mathbf{A})
$$

:::proof
For $\mathbf{A} \in \mathbb{R}^{m \times n}$ and $\mathbf{B} \in \mathbb{R}^{n \times m}$, expand both sides and swap the order of summation:

$$
\mathrm{tr}(\mathbf{A}\mathbf{B}) = \sum_{i=1}^m (\mathbf{A}\mathbf{B})_{ii} = \sum_{i=1}^m \sum_{k=1}^n a_{ik} b_{ki} = \sum_{k=1}^n \sum_{i=1}^m b_{ki} a_{ik} = \sum_{k=1}^n (\mathbf{B}\mathbf{A})_{kk} = \mathrm{tr}(\mathbf{B}\mathbf{A})
$$
:::

The trace also equals the sum of the eigenvalues of the matrix, a connection we return to once eigenvalues are introduced.

## Orthogonal matrices

An **orthogonal matrix** is a square matrix whose columns form an orthonormal set: each column is a unit vector and distinct columns are orthogonal. The name is slightly misleading, since the columns must be orthonormal, not merely orthogonal. Stacked into matrix form, the definition becomes

$$
\mathbf{Q}^\top\mathbf{Q} = \mathbf{I}
$$

because $(\mathbf{Q}^\top\mathbf{Q})_{ij} = \mathbf{q}_i \cdot \mathbf{q}_j$ is exactly the dot product of columns $i$ and $j$, which must be $1$ when $i = j$ and $0$ otherwise. Comparing with the definition of the inverse shows that

$$
\mathbf{Q}^{-1} = \mathbf{Q}^\top
$$

which makes orthogonal matrices the cheapest matrices to invert. The same argument run on the rows shows that the rows of an orthogonal matrix are orthonormal as well.

Geometrically, multiplying by an orthogonal matrix preserves lengths and angles, since it preserves dot products:

$$
(\mathbf{Q}\mathbf{x}) \cdot (\mathbf{Q}\mathbf{y}) = (\mathbf{Q}\mathbf{x})^\top(\mathbf{Q}\mathbf{y}) = \mathbf{x}^\top\mathbf{Q}^\top\mathbf{Q}\mathbf{y} = \mathbf{x}^\top\mathbf{y} = \mathbf{x} \cdot \mathbf{y}
$$

Such transformations are rotations and reflections. This length-preserving property makes orthogonal matrices numerically very well behaved, which is why they are central to numerical linear algebra.

:::example
Every permutation matrix is orthogonal: its columns are the standard unit vectors in some order, so they are orthonormal. This gives another proof that $\mathbf{P}^{-1} = \mathbf{P}^\top$.

The 2D rotation matrix is the other canonical example:

$$
\mathbf{Q} = \begin{bmatrix} \cos(\theta) & -\sin(\theta) \\ \sin(\theta) & \cos(\theta) \end{bmatrix}
$$

Its columns are unit vectors, since $\cos^2(\theta) + \sin^2(\theta) = 1$, and their dot product is $-\cos(\theta)\sin(\theta) + \sin(\theta)\cos(\theta) = 0$.
:::

### Householder matrices

A **Householder matrix** is a particular orthogonal matrix that reflects vectors across a hyperplane. Given a nonzero vector $\mathbf{v}\in\mathbb{R}^n$,

$$
\mathbf{H}=\mathbf{I}_n-2\frac{\mathbf{v}\mathbf{v}^\top}{\mathbf{v}^\top\mathbf{v}}.
$$

The component of an input parallel to $\mathbf{v}$ changes sign, while every component orthogonal to $\mathbf{v}$ stays fixed. The matrix is symmetric and orthogonal:

$$
\mathbf{H}^\top=\mathbf{H}
\qquad\text{and}\qquad
\mathbf{H}^\top\mathbf{H}=\mathbf{H}^2=\mathbf{I}_n.
$$

Householder reflections are used to introduce zeros below a diagonal without magnifying numerical errors, which makes them a standard building block of QR decompositions.

## Other structured matrices

Several recurring matrix families are defined by where their entries may be nonzero or by which entries must match.

### Block matrices

A **block matrix** partitions a matrix into smaller rectangular matrices that can be manipulated as units:

$$
\mathbf{A}=\begin{bmatrix}
\mathbf{A}_{11}&\mathbf{A}_{12}\\
\mathbf{A}_{21}&\mathbf{A}_{22}
\end{bmatrix}.
$$

Block addition is entrywise at the block level. Block multiplication follows ordinary matrix multiplication whenever the block dimensions are compatible. The notation exposes large-scale structure, such as treating a neural-network weight matrix as several projections or separating variables in a system.

### Banded matrices

A **band matrix** has nonzero entries only near the main diagonal. If it has lower bandwidth $p$ and upper bandwidth $q$, then

$$
a_{ij}=0 \quad\text{whenever}\quad i-j>p \text{ or } j-i>q.
$$

A **bidiagonal matrix** has the main diagonal and only one adjacent diagonal, so $(p,q)$ is either $(1,0)$ or $(0,1)$. A **tridiagonal matrix** has the main diagonal and both adjacent diagonals, so $p=q=1$. Their sparse structure makes storage and linear solves much cheaper than for a dense matrix.

### Toeplitz and Hankel matrices

A **Toeplitz matrix** is constant along every diagonal from top left to bottom right:

$$
a_{ij}=t_{i-j}.
$$

A **Hankel matrix** is constant along every anti-diagonal from top right to bottom left:

$$
a_{ij}=h_{i+j}.
$$

Both reuse a small number of parameters across many entries. Toeplitz matrices in particular encode discrete convolutions, which is why their structure appears throughout signal processing and machine learning.
