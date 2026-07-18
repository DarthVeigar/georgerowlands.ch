---
title: LU decomposition
type: concept
created: 2026-07-17
updated: 2026-07-18
tags: [linear-algebra, math]
status: mature
sources: ["src:b7430e9484"]
---

# LU decomposition

Just like any natural number splits into prime factors, a matrix can be factored into simpler matrices. The number 1001, for instance, decomposes as

$$
1001 = 7 \cdot 11 \cdot 13
$$

and such a factorization reveals structure: comparing $1001 = 7 \cdot 11 \cdot 13$ with $2002 = 2 \cdot 7 \cdot 11 \cdot 13$ immediately gives $\gcd(1001, 2002) = 1001$. Matrix factorizations play the same role, and the most common one is the **LU decomposition**, which writes a matrix as a product of a lower triangular matrix $\mathbf{L}$ and an upper triangular matrix $\mathbf{U}$:

$$
\mathbf{A} = \mathbf{L}\mathbf{U}
$$

Its purpose is solving systems efficiently, and it falls out of [[gaussian-elimination]] almost for free.

## Elimination matrices

Every row operation of Gaussian elimination can be written as a matrix multiplication. Swapping rows is multiplication by a [[matrices#permutation-matrices|permutation matrix]], and adding a multiple of one row to another is multiplication by an **elimination matrix**: an identity matrix with one extra off-diagonal entry. Adding $c_{21}$ times the first row to the second row of a $3 \times 3$ matrix:

$$
\begin{bmatrix} 1 & 0 & 0 \\ c_{21} & 1 & 0 \\ 0 & 0 & 1 \end{bmatrix} \begin{bmatrix} a_{11} & a_{12} & a_{13} \\ a_{21} & a_{22} & a_{23} \\ a_{31} & a_{32} & a_{33} \end{bmatrix}
$$

and subtracting $c_{31}$ times the first row from the third:

$$
\begin{bmatrix} 1 & 0 & 0 \\ 0 & 1 & 0 \\ -c_{31} & 0 & 1 \end{bmatrix} \begin{bmatrix} a_{11} & a_{12} & a_{13} \\ a_{21} & a_{22} & a_{23} \\ a_{31} & a_{32} & a_{33} \end{bmatrix}
$$

Each elimination matrix is a memory of one operation. Chaining them, the whole elimination process becomes one product. Ignoring row swaps for now, if $\mathbf{E}_1, \mathbf{E}_2, \ldots$ are the elimination matrices and $\mathbf{U}$ the resulting row echelon form:

$$
\mathbf{E}_n \cdots \mathbf{E}_2 \mathbf{E}_1 \mathbf{A} = \mathbf{U}
$$

Since every $\mathbf{E}_i$ is invertible, this also proves once more that elimination preserves the solution set of any system when the same row operations are applied to both sides. The coefficient matrix itself does not need to be invertible for the row operations to be reversible.

Multiplying the elimination matrices together directly gives an untidy matrix:

$$
\begin{bmatrix} 1 & 0 & 0 \\ 0 & 1 & 0 \\ 0 & -c_{32} & 1 \end{bmatrix} \begin{bmatrix} 1 & 0 & 0 \\ 0 & 1 & 0 \\ -c_{31} & 0 & 1 \end{bmatrix} \begin{bmatrix} 1 & 0 & 0 \\ -c_{21} & 1 & 0 \\ 0 & 0 & 1 \end{bmatrix} = \begin{bmatrix} 1 & 0 & 0 \\ -c_{21} & 1 & 0 \\ c_{32}c_{21} - c_{31} & -c_{32} & 1 \end{bmatrix}
$$

It is lower triangular, as a product of lower triangular matrices must be, but the multipliers get mixed together. The inverse of this product is much nicer:

$$
\mathbf{A} = \underbrace{\begin{bmatrix} 1 & 0 & 0 \\ c_{21} & 1 & 0 \\ c_{31} & c_{32} & 1 \end{bmatrix}}_{\mathbf{L}} \mathbf{U}
$$

The multipliers each sit in their own position, with no mixing.

:::proof
Multiply the two candidates and check that the identity comes out:

$$
\begin{bmatrix} 1 & 0 & 0 \\ -c_{21} & 1 & 0 \\ c_{32}c_{21} - c_{31} & -c_{32} & 1 \end{bmatrix} \begin{bmatrix} 1 & 0 & 0 \\ c_{21} & 1 & 0 \\ c_{31} & c_{32} & 1 \end{bmatrix} = \begin{bmatrix} 1 & 0 & 0 \\ 0 & 1 & 0 \\ 0 & 0 & 1 \end{bmatrix}
$$

For example, the bottom-left entry is $(c_{32}c_{21} - c_{31}) + (-c_{32})c_{21} + c_{31} = 0$.
:::

So $\mathbf{L}$ costs nothing to build: the multiplier $c_{ij}$ used to clear position $(i, j)$ during elimination goes directly into position $(i, j)$ of $\mathbf{L}$. The factorization $\mathbf{A} = \mathbf{L}\mathbf{U}$ is a byproduct of doing elimination at all.

## Solving systems with LU

Once $\mathbf{A} = \mathbf{L}\mathbf{U}$ is known, solving $\mathbf{A}\mathbf{x} = \mathbf{b}$ for any right-hand side splits into two easy triangular solves:

$$
\mathbf{A}\mathbf{x} = \mathbf{b} \quad \Longrightarrow \quad \mathbf{L}\mathbf{U}\mathbf{x} = \mathbf{b} \quad \Longrightarrow \quad \mathbf{L}\mathbf{y} = \mathbf{b} \ \text{where}\ \mathbf{y} = \mathbf{U}\mathbf{x}
$$

First **forward substitution** solves $\mathbf{L}\mathbf{y} = \mathbf{b}$ from top to bottom, then **back substitution** solves $\mathbf{U}\mathbf{x} = \mathbf{y}$ from bottom to top. Each substitution only touches one triangle, so each costs $\frac{n(n+1)}{2} \in O(n^2)$ operations. The decomposition itself costs $O(n^3)$, but it is paid once: any new right-hand side is solved in $O(n^2)$ instead of rerunning the whole elimination.

:::example
Consider

$$
\mathbf{A} = \begin{bmatrix} 2 & 3 & 1 \\ 4 & 7 & 7 \\ -2 & 4 & 5 \end{bmatrix}, \qquad \mathbf{b} = \begin{bmatrix} 5 \\ 19 \\ 13 \end{bmatrix}
$$

Elimination subtracts $2$ times row one from row two, adds $1$ times row one to row three, then subtracts $7$ times row two from row three. Recording the multipliers in $\mathbf{L}$ and keeping the echelon form as $\mathbf{U}$:

$$
\mathbf{L} = \begin{bmatrix} 1 & 0 & 0 \\ 2 & 1 & 0 \\ -1 & 7 & 1 \end{bmatrix}, \qquad \mathbf{U} = \begin{bmatrix} 2 & 3 & 1 \\ 0 & 1 & 5 \\ 0 & 0 & -29 \end{bmatrix}
$$

Forward substitution solves $\mathbf{L}\mathbf{y} = \mathbf{b}$:

$$
\begin{cases}
y_1 = 5 \\
2y_1 + y_2 = 19 \\
-y_1 + 7y_2 + y_3 = 13
\end{cases} \quad \Longrightarrow \quad y_1 = 5, \quad y_2 = 19 - 10 = 9, \quad y_3 = 13 + 5 - 63 = -45
$$

Back substitution solves $\mathbf{U}\mathbf{x} = \mathbf{y}$:

$$
\begin{cases}
2x_1 + 3x_2 + x_3 = 5 \\
x_2 + 5x_3 = 9 \\
-29x_3 = -45
\end{cases} \quad \Longrightarrow \quad x_3 = \frac{45}{29}, \quad x_2 = 9 - \frac{225}{29} = \frac{36}{29}, \quad x_1 = \frac{5 - \frac{108}{29} - \frac{45}{29}}{2} = -\frac{4}{29}
$$

The solution is $\mathbf{x} = \begin{bmatrix} -\frac{4}{29} \\ \frac{36}{29} \\ \frac{45}{29} \end{bmatrix}$.
:::

## Partial pivoting

Plain elimination stalls when the pivot position holds a zero, even if perfectly good pivots sit further down the column. The fix is to swap rows, which in matrix language is multiplication by a permutation matrix. Using only row swaps is called **partial pivoting**, and the process becomes

$$
\mathbf{U} = \mathbf{P}_n\mathbf{E}_n \cdots \mathbf{P}_2\mathbf{E}_2\mathbf{P}_1\mathbf{E}_1\mathbf{A}
$$

It turns out that all the permutation matrices can be gathered to one side, giving

$$
\mathbf{P}\mathbf{A} = \mathbf{L}\mathbf{U}
$$

The full proof is lengthy, but the intuition is an oracle that tells you all the row swaps up front: swapping the rows of $\mathbf{A}$ first and then running plain elimination on the pre-swapped matrix obviously works, and the operations can be reorganized into that order. Since [[matrices#permutation-matrices|the inverse of a permutation matrix is its transpose]], left-multiplying by $\mathbf{P}^\top$ gives the standard form:

$$
\mathbf{A} = \mathbf{P}^\top\mathbf{L}\mathbf{U}
$$

Every square matrix therefore admits a pivoted factorization $\mathbf{P}\mathbf{A}=\mathbf{L}\mathbf{U}$, including matrices whose unpivoted elimination would stall. Solving a system changes only slightly:

$$
\mathbf{A}\mathbf{x} = \mathbf{b} \quad \Longrightarrow \quad \mathbf{P}^\top\mathbf{L}\mathbf{U}\mathbf{x} = \mathbf{b} \quad \Longrightarrow \quad \mathbf{L}\mathbf{U}\mathbf{x} = \mathbf{P}\mathbf{b}
$$

So permute the right-hand side first, then run the two triangular solves as before:

$$
\mathbf{L}\mathbf{y} = \mathbf{P}\mathbf{b} \qquad \mathbf{U}\mathbf{x} = \mathbf{y}
$$

still $O(n^2)$ per right-hand side.

## Full pivoting

Partial pivoting searches the current column for a good pivot. **Full pivoting** searches the whole remaining submatrix and may swap columns as well as rows, at the price of permuting the unknowns. It is written with a second permutation matrix $\mathbf{Q}$:

$$
\mathbf{P}\mathbf{A}\mathbf{Q} = \mathbf{L}\mathbf{U}
$$

To solve $\mathbf{A}\mathbf{x} = \mathbf{b}$, substitute $\mathbf{A} = \mathbf{P}^\top\mathbf{L}\mathbf{U}\mathbf{Q}^\top$:

$$
\mathbf{P}^\top\mathbf{L}\mathbf{U}\mathbf{Q}^\top\mathbf{x} = \mathbf{b} \quad \Longrightarrow \quad \mathbf{L}\mathbf{U}\mathbf{Q}^\top\mathbf{x} = \mathbf{P}\mathbf{b}
$$

and the solve becomes three steps: forward substitute $\mathbf{L}\mathbf{y} = \mathbf{P}\mathbf{b}$, back substitute $\mathbf{U}\mathbf{z} = \mathbf{y}$, and unpermute the unknowns with $\mathbf{x} = \mathbf{Q}\mathbf{z}$. The wider search can control element growth more strongly, but it costs extra comparisons and column movement. Dense numerical libraries usually use partial pivoting because it gives a strong practical stability-cost trade-off, while full pivoting is reserved for cases that need the additional safeguard or an explicit rank-revealing permutation.

## LDU decomposition

The LU factorization can be refined by splitting the pivots out of $\mathbf{U}$. Factor the diagonal of $\mathbf{U}$ into a diagonal matrix $\mathbf{D}$ and scale each row of $\mathbf{U}$ by the reciprocal of its pivot, leaving ones on the diagonal:

$$
\mathbf{A} = \mathbf{L}\mathbf{D}\mathbf{U}
$$

Now $\mathbf{L}$ is unit lower triangular (ones on the diagonal), $\mathbf{D}$ holds the pivots, and $\mathbf{U}$ is unit upper triangular. For the example above:

$$
\begin{bmatrix} 2 & 3 & 1 \\ 4 & 7 & 7 \\ -2 & 4 & 5 \end{bmatrix} = \begin{bmatrix} 1 & 0 & 0 \\ 2 & 1 & 0 \\ -1 & 7 & 1 \end{bmatrix} \begin{bmatrix} 2 & 0 & 0 \\ 0 & 1 & 0 \\ 0 & 0 & -29 \end{bmatrix} \begin{bmatrix} 1 & \frac{3}{2} & \frac{1}{2} \\ 0 & 1 & 5 \\ 0 & 0 & 1 \end{bmatrix}
$$

The LDU decomposition has two advantages: the pivots are collected explicitly on the diagonal of $\mathbf{D}$, where their signs and zeros are easy to inspect, and when an unpivoted factorization with nonzero pivots exists, the factorization into unit triangular factors and a diagonal is unique. With pivoting, the same statement applies to the permuted matrix $\mathbf{P}\mathbf{A}$.

## The LDLᵀ decomposition

When $\mathbf{A}$ is symmetric and admits an unpivoted LDU factorization with nonzero pivots, the factorization becomes symmetric as well:

$$
\mathbf{A} = \mathbf{L}\mathbf{D}\mathbf{L}^\top
$$

:::proof
Start from $\mathbf{A} = \mathbf{L}\mathbf{D}\mathbf{U}$ with unit triangular factors and use symmetry:

$$
\mathbf{L}\mathbf{D}\mathbf{U} = \mathbf{A} = \mathbf{A}^\top = (\mathbf{L}\mathbf{D}\mathbf{U})^\top = \mathbf{U}^\top\mathbf{D}^\top\mathbf{L}^\top = \mathbf{U}^\top\mathbf{D}\mathbf{L}^\top
$$

since a diagonal matrix is its own transpose. Now $\mathbf{U}^\top$ is unit lower triangular and $\mathbf{L}^\top$ is unit upper triangular, so both sides are LDU factorizations of the same invertible matrix. By uniqueness, $\mathbf{U}^\top = \mathbf{L}$, that is $\mathbf{U} = \mathbf{L}^\top$.
:::

If the matrix is additionally positive definite, every pivot in $\mathbf{D}$ is positive, and writing $\mathbf{D}^{\frac{1}{2}}$ for the diagonal matrix of square roots gives

$$
\mathbf{A} = \mathbf{L}\mathbf{D}^{\frac{1}{2}} \big(\mathbf{L}\mathbf{D}^{\frac{1}{2}}\big)^\top = \mathbf{G}\mathbf{G}^\top
$$

which is the Cholesky decomposition, a topic of its own.
