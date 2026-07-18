---
title: Matrix rank
type: concept
created: 2026-07-17
updated: 2026-07-18
tags: [linear-algebra, math]
status: mature
sources: ["src:3791121e98"]
---

# Matrix rank

The **rank** of a matrix is one of its key measurements, famous for the fact that a square matrix has a two-sided [[matrix-inverse|inverse]] exactly when it has full rank. It is defined as the number of linearly independent rows or columns of the matrix. The number of independent rows is called the **row rank**, the number of independent columns the **column rank**, and we will see shortly that the two always agree.

Intuitively, the rank measures the amount of information in the matrix: each independent row or column adds something that cannot be derived from the others. We write

$$
r = \operatorname{rank}(\mathbf{A})
$$

Later pages give three more characterizations that matter in practice: the rank equals the number of pivots in the reduced row echelon form computed by [[gaussian-elimination]], it equals the dimension of the row space and column space from [[fundamental-subspaces]], and it equals the number of positive singular values in the [[singular-value-decomposition]]. Computing it by hand is done via row echelon form, while numerical libraries use singular values with a scale-aware tolerance for larger matrices.

Because the rank counts independent rows or columns, it can never exceed either dimension. For a matrix with $m$ rows and $n$ columns:

$$
\operatorname{rank}(\mathbf{A}) \leq \min(m, n)
$$

A square $n \times n$ matrix with $\operatorname{rank}(\mathbf{A}) = n$ is called **full rank**: all its rows and columns are independent. A tall matrix ($m > n$) with $\operatorname{rank}(\mathbf{A}) = n$ has **full column rank**, and a wide matrix ($m < n$) with $\operatorname{rank}(\mathbf{A}) = m$ has **full row rank**.

Only the zero matrix has rank zero: any non-zero row or column is already one linearly independent vector, so $\operatorname{rank}(\mathbf{A}) = 0$ forces $\mathbf{A} = \mathbf{O}$.

Rank one is also easy to manufacture. The [[matrices#outer-product|outer product]] of two nonzero vectors has rank one, because every row of the result is a scalar multiple of the second vector:

$$
\mathbf{u}\mathbf{v}^\top = \begin{bmatrix} u_1 \\ u_2 \\ \vdots \\ u_m \end{bmatrix} \begin{bmatrix} v_1 & v_2 & \ldots & v_n \end{bmatrix} = \begin{bmatrix}
u_1 v_1 & u_1 v_2 & \ldots & u_1 v_n \\
u_2 v_1 & u_2 v_2 & \ldots & u_2 v_n \\
\vdots & \vdots & \ddots & \vdots \\
u_m v_1 & u_m v_2 & \ldots & u_m v_n
\end{bmatrix}
$$

Equivalently, the rank is the dimension of the row space (the span of the rows) or of the column space (the span of the columns), that is the number of independent vectors needed to span these spaces. This is also what connects the rank to the number of pivots in the reduced row echelon form.

:::example Some matrices and their ranks
Simple cases first: a single non-zero column has rank 1, the zero matrix rank 0, the identity rank 3, and the all-ones matrix rank 1, since every row is the same.

$$
\begin{bmatrix} 1 \\ 2 \\ 4 \end{bmatrix} \; r = 1 \qquad \begin{bmatrix} 0 & 0 & 0 \\ 0 & 0 & 0 \\ 0 & 0 & 0 \end{bmatrix} \; r = 0 \qquad \begin{bmatrix} 1 & 0 & 0 \\ 0 & 1 & 0 \\ 0 & 0 & 1 \end{bmatrix} \; r = 3 \qquad \begin{bmatrix} 1 & 1 & 1 \\ 1 & 1 & 1 \\ 1 & 1 & 1 \end{bmatrix} \; r = 1
$$

Less obvious ones:

$$
\begin{bmatrix} 1 & 2 & 3 \\ 4 & 5 & 6 \\ 7 & 8 & 9 \end{bmatrix} \; r = 2 \qquad \begin{bmatrix} 1 & 3 \\ 2 & 6 \\ 4 & 12 \end{bmatrix} \; r = 1 \qquad \begin{bmatrix} 1 & 3.1 \\ 2 & 6 \\ 4 & 12 \end{bmatrix} \; r = 2 \qquad \begin{bmatrix} 1 & 3 & 2 \\ 6 & 6 & 1 \\ 4 & 2 & 0 \end{bmatrix} \; r = 3
$$

In the first, the third row is $2\,\mathbf{A}_{2,:} - \mathbf{A}_{1,:}$, so only two rows are independent. In the second, every row is a multiple of $(1, 3)$. In the third, the perturbed entry $3.1$ breaks that dependence, and the fourth has three independent rows.
:::

## Rank under scalar multiplication

Swapping rows or columns does not change the rank, since it does not change which rows or columns are independent. Scaling by a non-zero constant does not either:

$$
\operatorname{rank}(c\mathbf{A}) = \operatorname{rank}(\mathbf{A}) \quad \text{for } c \in \mathbb{R} \setminus \{0\}
$$

:::proof
Let $\mathbf{v}_1, \mathbf{v}_2, \ldots, \mathbf{v}_r$ be linearly independent columns of $\mathbf{A}$, so $\lambda_1\mathbf{v}_1 + \dots + \lambda_r\mathbf{v}_r = \mathbf{0}$ forces all $\lambda_i = 0$. After scaling, consider a combination of the scaled columns that gives zero:

$$
\lambda_1(c\mathbf{v}_1) + \dots + \lambda_r(c\mathbf{v}_r) = c(\lambda_1\mathbf{v}_1 + \dots + \lambda_r\mathbf{v}_r) = \mathbf{0}
$$

Since $c \neq 0$, this implies $\lambda_1\mathbf{v}_1 + \dots + \lambda_r\mathbf{v}_r = \mathbf{0}$, hence all $\lambda_i = 0$, so the scaled columns are still independent and the rank is unchanged. If $c = 0$ the matrix becomes the zero matrix, which is why the condition is needed.
:::

:::example
$$
5 \cdot \begin{bmatrix} 1 & 2 \\ 3 & 4 \end{bmatrix} = \begin{bmatrix} 5 & 10 \\ 15 & 20 \end{bmatrix}
$$

Both matrices have rank 2.
:::

## Rank of a sum

Adding two matrices can never create more independent directions than the two had together:

$$
\operatorname{rank}(\mathbf{A} + \mathbf{B}) \leq \operatorname{rank}(\mathbf{A}) + \operatorname{rank}(\mathbf{B})
$$

Every column of $\mathbf{A} + \mathbf{B}$ is the sum of a column of $\mathbf{A}$ and a column of $\mathbf{B}$, so it lies in the sum of the two column spaces:

$$
C(\mathbf{A} + \mathbf{B}) \subseteq C(\mathbf{A}) + C(\mathbf{B})
$$

and dimensions give

$$
\operatorname{rank}(\mathbf{A} + \mathbf{B}) \leq \dim C(\mathbf{A}) + \dim C(\mathbf{B}) = \operatorname{rank}(\mathbf{A}) + \operatorname{rank}(\mathbf{B})
$$

The inequality can be strict because the column spaces overlap, but overlap is not the only issue. Even when $C(\mathbf{A})\cap C(\mathbf{B})=\{\mathbf{0}\}$, the paired sums $\mathbf{A}_{:,j}+\mathbf{B}_{:,j}$ may fail to expose every direction in $C(\mathbf{A})+C(\mathbf{B})$. A trivial intersection makes equality possible, not automatic.

:::example
Let

$$
\mathbf{A} = \begin{bmatrix} 1 & 0 \\ 0 & 0 \end{bmatrix}, \qquad \mathbf{B} = \begin{bmatrix} 0 & 1 \\ 0 & 0 \end{bmatrix}
$$

Both have rank 1, and their column spaces both lie on the x-axis, so they overlap:

$$
\mathbf{A} + \mathbf{B} = \begin{bmatrix} 1 & 1 \\ 0 & 0 \end{bmatrix}, \qquad \operatorname{rank}(\mathbf{A} + \mathbf{B}) = 1 < 1 + 1
$$

With $\mathbf{B} = \begin{bmatrix} 0 & 0 \\ 0 & 1 \end{bmatrix}$ instead, the column spaces are the x-axis and the y-axis, whose intersection is only the zero vector:

$$
\mathbf{A} + \mathbf{B} = \begin{bmatrix} 1 & 0 \\ 0 & 1 \end{bmatrix}, \qquad \operatorname{rank}(\mathbf{A} + \mathbf{B}) = 2 = 1 + 1
$$
:::

## Rank of the transpose

The rank of a matrix and its transpose are always equal:

$$
\operatorname{rank}(\mathbf{A}^\top) = \operatorname{rank}(\mathbf{A})
$$

The important consequence is that row rank and column rank always coincide:

$$
\text{column rank}(\mathbf{A}) = \text{row rank}(\mathbf{A}) = \operatorname{rank}(\mathbf{A})
$$

This is genuinely surprising for rectangular matrices: it says you can never have three independent columns while the rows are forced into dependencies. The reason becomes visible in the reduced row echelon form. The number of pivots counts the independent columns, and the number of non-zero rows counts the independent rows. But the pivots sit one per non-zero row, so the two counts are the same number. Transposing swaps the roles of rows and columns, which carries the equality over to the transpose. The full argument is made precise in [[fundamental-subspaces]].

:::example
Let

$$
\mathbf{A} = \begin{bmatrix} 1 & 2 & 3 \\ 4 & 5 & 6 \end{bmatrix}
$$

The row rank is 2, since the rows are not multiples of each other, and the column rank is 2 as well: the first two columns are independent, but the third is their combination, $\mathbf{A}_{:,3} = 2\mathbf{A}_{:,2} - \mathbf{A}_{:,1}$. Gauss-Jordan elimination confirms both counts at once:

$$
\operatorname{RREF}(\mathbf{A}) = \begin{bmatrix} 1 & 0 & -1 \\ 0 & 1 & 2 \end{bmatrix} \qquad \operatorname{RREF}(\mathbf{A}^\top) = \begin{bmatrix} 1 & 0 \\ 0 & 1 \\ 0 & 0 \end{bmatrix}
$$

Both forms have two pivots and two non-zero rows, so $\operatorname{rank}(\mathbf{A}^\top) = \operatorname{rank}(\mathbf{A}) = 2$.
:::

## Rank of a product

Multiplication cannot create independent directions either:

$$
\operatorname{rank}(\mathbf{A}\mathbf{B}) \leq \min(\operatorname{rank}(\mathbf{A}), \operatorname{rank}(\mathbf{B}))
$$

Recall the two views of the [[matrix-multiplication#four-ways-to-view-the-product|matrix product]]: the columns of $\mathbf{A}\mathbf{B}$ are linear combinations of the columns of $\mathbf{A}$, and its rows are linear combinations of the rows of $\mathbf{B}$. So the column space of the product is contained in the column space of $\mathbf{A}$, and the row space of the product is contained in the row space of $\mathbf{B}$, and the rank, being the dimension of these spaces, can only shrink.

:::example
Let

$$
\mathbf{A} = \begin{bmatrix} 1 & 0 \\ 0 & 0 \end{bmatrix}, \qquad \mathbf{B} = \begin{bmatrix} 1 & 2 \\ 3 & 6 \end{bmatrix}
$$

so $\operatorname{rank}(\mathbf{A}) = 1$ and $\operatorname{rank}(\mathbf{B}) = 1$, the second column of $\mathbf{B}$ being twice the first. Their product

$$
\mathbf{A}\mathbf{B} = \begin{bmatrix} 1 & 2 \\ 0 & 0 \end{bmatrix}
$$

still has rank 1: the first row mixes the first row of $\mathbf{A}$ with the columns of $\mathbf{B}$, and the second row carries nothing at all.
:::

## The rank of $\mathbf{A}^\top\mathbf{A}$

A property that becomes central in the [[singular-value-decomposition]] is that multiplying by the transpose does not change the rank at all:

$$
\operatorname{rank}(\mathbf{A}) = \operatorname{rank}(\mathbf{A}^\top\mathbf{A}) = \operatorname{rank}(\mathbf{A}\mathbf{A}^\top)
$$

The reason, proved in [[fundamental-subspaces]], is that $\mathbf{A}^\top\mathbf{A}$ has the same row space as $\mathbf{A}$, and $\mathbf{A}\mathbf{A}^\top$ the same column space. Two practical consequences:

- if $\mathbf{A} \in \mathbb{R}^{m \times n}$ has full column rank $n$, then $\mathbf{A}^\top\mathbf{A} \in \mathbb{R}^{n \times n}$ also has rank $n$ and is therefore invertible
- if $\mathbf{A}$ has full row rank $m$, then $\mathbf{A}\mathbf{A}^\top \in \mathbb{R}^{m \times m}$ has rank $m$ and is invertible

This is exactly the fact used for the one-sided inverses of tall and wide matrices in [[matrix-inverse#left-and-right-inverses-for-non-square-matrices|matrix inverse]].

:::example
Let

$$
\mathbf{A} = \begin{bmatrix} 1 & 2 \\ 3 & 6 \end{bmatrix}
$$

The second column is twice the first, so the rank is 1. Computing the product with its transpose:

$$
\mathbf{A}^\top\mathbf{A} = \begin{bmatrix} 1 & 3 \\ 2 & 6 \end{bmatrix} \begin{bmatrix} 1 & 2 \\ 3 & 6 \end{bmatrix} = \begin{bmatrix} 1 + 9 & 2 + 18 \\ 2 + 18 & 4 + 36 \end{bmatrix} = \begin{bmatrix} 10 & 20 \\ 20 & 40 \end{bmatrix}
$$

The second column is again twice the first, so the rank is still 1.
:::

## Singular values, norms, and effective rank

If the singular values are ordered as

$$
\sigma_1\geq\cdots\geq\sigma_p\geq0,
$$

then

$$
\operatorname{rank}(\mathbf{A})
=|\{i:\sigma_i>0\}|.
$$

Exact rank treats every positive singular value equally, no matter how small. This makes it discontinuous: an arbitrarily small perturbation can turn a zero singular value into a positive one. In finite-precision computation, numerical rank therefore counts singular values above a tolerance relative to matrix scale and machine precision.

The [[matrix-norms#stable-rank|stable rank]]

$$
\operatorname{srank}(\mathbf{A})
=\frac{\lVert\mathbf{A}\rVert_F^2}
{\lVert\mathbf{A}\rVert_2^2}
$$

is a continuous effective-dimension summary and always satisfies

$$
\operatorname{srank}(\mathbf{A})
\leq\operatorname{rank}(\mathbf{A}).
$$

The [[matrix-norms#nuclear-norm|nuclear norm]] instead sums the singular values. It is a convex surrogate that can encourage low rank, while rank itself counts active singular directions without measuring their size.

## Regularization

For the positive-semidefinite Gram matrix $\mathbf{X}^\top\mathbf{X}$, adding a positive multiple of the identity removes every zero-eigenvalue direction. In ridge regularization, instead of solving with $\mathbf{X}^\top\mathbf{X}$, one solves with

$$
\mathbf{X}^\top\mathbf{X} + \lambda\mathbf{I}
$$

for a parameter $\lambda > 0$. This matrix is positive definite and therefore invertible, no matter the rank of $\mathbf{X}$. The claim is specific to this symmetric positive-semidefinite setting. Adding a scalar multiple of the identity to an arbitrary square matrix can still produce a singular matrix if the shift cancels one of its eigenvalues.

:::proof
Suppose $(\mathbf{X}^\top\mathbf{X} + \lambda\mathbf{I})\mathbf{v} = \mathbf{0}$ for some vector $\mathbf{v}$. Multiply from the left by $\mathbf{v}^\top$:

$$
\mathbf{v}^\top\mathbf{X}^\top\mathbf{X}\mathbf{v} + \lambda\,\mathbf{v}^\top\mathbf{v} = \lVert\mathbf{X}\mathbf{v}\rVert^2 + \lambda\lVert\mathbf{v}\rVert^2 = 0
$$

Both terms are non-negative, and for $\mathbf{v} \neq \mathbf{0}$ the second is strictly positive since $\lambda > 0$. So the equation forces $\mathbf{v} = \mathbf{0}$, the null space is trivial, and the matrix has full rank.
:::

The parameter $\lambda$ trades stability against fidelity: larger values push the solution further from the raw data but make the computation more robust, which is why it is tuned to the problem at hand.
