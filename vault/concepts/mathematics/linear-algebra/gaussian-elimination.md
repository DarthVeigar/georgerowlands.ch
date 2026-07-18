---
title: Gaussian elimination
type: concept
created: 2026-07-17
updated: 2026-07-18
tags: [linear-algebra, math]
status: mature
sources: ["src:b7430e9484"]
---

# Gaussian elimination

**Gaussian elimination**, sometimes called row reduction, is the standard algorithm for solving a [[linear-equations|system of linear equations]]. It uses only three elementary operations:

- swapping two equations
- multiplying an equation by a non-zero number, which includes dividing, since division is multiplication by the reciprocal
- adding a multiple of one equation to another, where the multiple may be negative, so subtraction is covered too

These operations are enough. When you solve a system by hand with the substitution or addition method, you are performing exactly these operations under another name.

:::example Why these operations are allowed
Take the system

$$
\begin{cases}
2x - 2y + 4z = 6 \\
-5x + 6y - 7z = -7 \\
3x + 2y + z = 9
\end{cases}
$$

With the substitution method you would solve the first equation for $x$,

$$
x = y - 2z + 3
$$

and substitute into the second:

$$
-5(y - 2z + 3) + 6y - 7z = -7 \quad \Longrightarrow \quad y + 3z = 8
$$

The elimination view achieves the same thing in one step: subtract $-\frac{5}{2}$ times the first equation from the second. Multiplying the first equation out:

$$
-\frac{5}{2}(2x - 2y + 4z) = -\frac{5}{2} \cdot 6 \quad \Longrightarrow \quad -5x + 5y - 10z = -15
$$

and subtracting it from the second equation:

$$
-5x + 6y - 7z - (-5x + 5y - 10z) = -7 - (-15) \quad \Longrightarrow \quad y + 3z = 8
$$

Same result, and the same trick works on the third equation. Substitution is elimination in disguise.
:::

## Why row operations preserve the solution set

The algorithm is legitimate because each elementary operation leaves the solution set unchanged. Swapping the order of two equations obviously changes nothing. Scaling an equation by a non-zero number multiplies both sides by the same value, which is always allowed. Adding one equation to another needs a small argument. Take

$$
\begin{cases}
5x + 3y = 200 \\
2x + y = 100
\end{cases}
$$

You cannot just add $100$ to one side of the first equation, but you can add the left side of the second equation to the left side of the first, and the right side to the right side, because the second equation says those two quantities are equal. So you are really adding the same amount to both sides:

$$
5x + 3y + 2x + y = 200 + 100 \quad \Longrightarrow \quad 7x + 4y = 300
$$

Combining scaling and adding, any multiple of one equation may be added to another without changing the solutions.

## The augmented matrix

To work efficiently, the system is written as a matrix. For a system of $m$ equations in $n$ variables, build a matrix with $m$ rows and $n + 1$ columns: the first $n$ columns hold the coefficients, one row per equation, and the last column holds the right-hand side constants. A vertical line separates the constants for readability. The $m\times n$ block of coefficients alone is called the coefficient matrix, and the full thing the **augmented matrix**.

:::example
The system

$$
\begin{cases}
2x + 3y = 6 \\
x - y = \frac{1}{2}
\end{cases}
$$

has the coefficient matrix and augmented matrix

$$
\begin{bmatrix} 2 & 3 \\ 1 & -1 \end{bmatrix} \qquad \left[\begin{array}{cc|c} 2 & 3 & 6 \\ 1 & -1 & \frac{1}{2} \end{array}\right]
$$
:::

The first examples use equally many equations and variables, but the same row operations work without change for rectangular coefficient matrices.

## Row echelon form

Some systems are nearly solved already:

$$
\begin{cases}
2x + 3y + 4z = 19 \\
5y + 6z = 17 \\
7z = 14
\end{cases}
$$

The last equation gives $z = 2$ immediately, substituting back gives $y = 1$, and one more substitution gives $x = 4$. The coefficient matrix of such a system is upper triangular:

$$
\begin{bmatrix} 2 & 3 & 4 \\ 0 & 5 & 6 \\ 0 & 0 & 7 \end{bmatrix}
$$

This is the shape the algorithm aims for. Since triangular matrices are a square-matrix concept, the general target is the **row echelon form**, defined by two conditions:

- the first non-zero element of each row, called the leading entry or **pivot**, sits strictly to the right of every pivot above it
- rows of all zeros lie at the bottom

:::example
In row echelon form:

$$
\begin{bmatrix} 1 & 2 & 3 & 4 \\ 0 & 2 & 2 & 3 \\ 0 & 0 & 0 & 3 \\ 0 & 0 & 0 & 0 \end{bmatrix}
$$

The pivot of the third row is not directly right of the one above, but any number of zero columns in between is fine. Not in row echelon form:

$$
\begin{bmatrix} 1 & 2 & 3 & 4 \\ 0 & 2 & 2 & 3 \\ 0 & 1 & 2 & 3 \\ 0 & 0 & 0 & 0 \end{bmatrix}
$$

because the pivot of the third row is not right of the second row's pivot.
:::

## Elimination

The plan: use the elementary operations, now viewed as row operations on the augmented matrix, to reach row echelon form. The row operations are swapping two rows, multiplying a row by a non-zero number, and adding a multiple of one row to another. The process, called **elimination**, goes column by column:

1. find the first column with a non-zero entry and bring a non-zero entry to the top by swapping rows if needed. This entry is the pivot (if no column has one, the matrix is the zero matrix)
2. eliminate every entry below the pivot by subtracting the right multiple of the pivot row from each row below
3. move to the next column, now looking only at the rows below the previous pivot, and repeat until the bottom is reached

:::example
Solve the system

$$
\begin{cases}
2x + 3y + 4z = 19 \\
4x + 11y + 14z = 55 \\
2x + 8y + 17z = 50
\end{cases}
$$

Write the augmented matrix and eliminate (pivots in bold, entries about to be cleared in red, cleared entries in green):

$$
\begin{aligned}
\left[\begin{array}{ccc|c}
\mathbf{2} & 3 & 4 & 19 \\
\textcolor{red}{4} & 11 & 14 & 55 \\
\textcolor{red}{2} & \textcolor{red}{8} & 17 & 50
\end{array}\right] & \quad R_2 = R_2 - 2R_1 \\
\left[\begin{array}{ccc|c}
\mathbf{2} & 3 & 4 & 19 \\
\textcolor{green}{0} & 5 & 6 & 17 \\
\textcolor{red}{2} & \textcolor{red}{8} & 17 & 50
\end{array}\right] & \quad R_3 = R_3 - R_1 \\
\left[\begin{array}{ccc|c}
\mathbf{2} & 3 & 4 & 19 \\
\textcolor{green}{0} & \mathbf{5} & 6 & 17 \\
\textcolor{green}{0} & \textcolor{red}{5} & 13 & 31
\end{array}\right] & \quad R_3 = R_3 - R_2 \\
\left[\begin{array}{ccc|c}
\mathbf{2} & 3 & 4 & 19 \\
\textcolor{green}{0} & \mathbf{5} & 6 & 17 \\
\textcolor{green}{0} & \textcolor{green}{0} & \mathbf{7} & 14
\end{array}\right] &
\end{aligned}
$$

If the natural pivot position is zero, swap with a lower row to bring a non-zero entry up.
:::

## Back substitution

From row echelon form the solution falls out by **back substitution**: read the last variable off the last row, substitute into the row above, and repeat upward.

:::example
Continuing the system above, whose row echelon form is

$$
\left[\begin{array}{ccc|c} 2 & 3 & 4 & 19 \\ 0 & 5 & 6 & 17 \\ 0 & 0 & 7 & 14 \end{array}\right]
$$

The last row says $7z = 14$, so $z = 2$. Substituting into the second row:

$$
5y + 6 \cdot 2 = 17 \quad \Longrightarrow \quad 5y = 5 \quad \Longrightarrow \quad y = 1
$$

and into the first:

$$
2x + 3 \cdot 1 + 4 \cdot 2 = 19 \quad \Longrightarrow \quad 2x = 8 \quad \Longrightarrow \quad x = 4
$$

The solution is $x = 4$, $y = 1$, $z = 2$.
:::

## When elimination breaks down

Two failure modes show up in row echelon form. The first is a row of zeros in the coefficient part with a non-zero constant: that row says $0 = 1$, so the system is inconsistent and has no solution.

:::example
$$
\left[\begin{array}{cc|c} 3 & 0 & 9 \\ 0 & 0 & 1 \end{array}\right]
$$

The first row gives $x = 3$, but the second demands $0 = 1$, which never holds. No solution.
:::

The second is a row that is entirely zero, constants included: it carries no information, so the variable without a pivot can be chosen freely and the system has infinitely many solutions.

:::example
$$
\left[\begin{array}{cc|c} 3 & 0 & 9 \\ 0 & 0 & 0 \end{array}\right]
$$

Here $x = 3$ and any value of $y$ works, since the second row just says $0 = 0$. Infinitely many solutions.
:::

Notice the pattern: in every case without a unique solution, the row echelon form is not full rank, and in every case with a unique solution it is. Elimination removes the dependencies between the rows, and each pivot marks a column that cannot be expressed as a combination of the others. So the number of pivots equals the number of independent columns, which is the [[matrix-rank|rank]] of the matrix. A column without a pivot signals a dependent variable and with it no solution or infinitely many.

:::note The cost of elimination
For an $n \times n$ system, eliminating column $k$ touches roughly $(n - k)^2$ entries, and summing over all $n$ columns gives about $\frac{n^3}{3}$ multiply-add operations: Gaussian elimination runs in $O(n^3)$ time. Back substitution is only $O(n^2)$, so the elimination dominates.
:::

## Gauss-Jordan elimination

Gaussian elimination works for rectangular systems with $m$ equations and $n$ variables as well as square ones. The **Gauss-Jordan elimination algorithm** continues the same row operations beyond row echelon form to reach reduced row echelon form. From that stronger form, the solution, the pivot columns, and the rank can be read directly with no back substitution.

### Reduced row echelon form

A matrix is in **reduced row echelon form** (RREF) when:

- it is in row echelon form
- every pivot equals $1$, called a **leading 1**
- every column containing a leading 1 has zeros everywhere else, so the column is a standard unit vector

![The shape of a matrix in reduced row echelon form.|420](../../../assets/gaussian-elimination/reduced-row-echelon-form.png)

Equivalently, after permuting columns so that the leading 1s come first, the matrix has the block shape

$$
\begin{bmatrix} \mathbf{I}_r & \mathbf{X} \\ \mathbf{O} & \mathbf{O} \end{bmatrix}
$$

where $\mathbf{I}_r$ is the $r \times r$ identity, $\mathbf{X}$ is an $r \times (n - r)$ block of mixed entries, and $r$ is the rank. The reduced row echelon form of a matrix is unique. If its zero rows are dropped, the remaining compact matrix has $r$ rows. Since the pivots identify the independent columns of the original matrix, the number of leading 1s is the rank. The compact form also has one nonzero row per pivot, which shows once more that row rank equals column rank.

:::example
The row echelon matrix from the earlier example is not in reduced form:

$$
\begin{bmatrix} 1 & 2 & 3 & 4 \\ 0 & 2 & 2 & 3 \\ 0 & 0 & 0 & 3 \\ 0 & 0 & 0 & 0 \end{bmatrix}
$$

Scaling the rows to make leading 1s and clearing above them gives

$$
\begin{bmatrix} 1 & 0 & 3 & 0 \\ 0 & 1 & 2 & 0 \\ 0 & 0 & 0 & 1 \\ 0 & 0 & 0 & 0 \end{bmatrix}
$$

which is in reduced row echelon form with pivots in columns one, two, and four. Dropping the zero row gives its compact nonzero-row form. The rank is 3, the independent columns of the original matrix are the first, second, and fourth, and the third column is dependent: it is $3$ times the first plus $2$ times the second, which is exactly what the non-pivot column of the reduced form records.
:::

### The Gauss-Jordan algorithm

The algorithm runs like Gaussian elimination with two extra habits per column: scale the pivot row so the pivot becomes 1, then eliminate the pivot column not just below the pivot but above it too. Repeating for every column yields the reduced row echelon form.

:::example
Apply the algorithm to

$$
\mathbf{A} = \left[\begin{array}{cccc|c}
2 & 4 & 2 & 2 & -2 \\
6 & 12 & 6 & 7 & 1 \\
4 & 8 & 2 & 2 & 6
\end{array}\right]
$$

$$
\begin{aligned}
\left[\begin{array}{cccc|c}
2 & 4 & 2 & 2 & -2 \\
6 & 12 & 6 & 7 & 1 \\
4 & 8 & 2 & 2 & 6
\end{array}\right] & \quad R_1 = \frac{1}{2}R_1 \\
\left[\begin{array}{cccc|c}
1 & 2 & 1 & 1 & -1 \\
6 & 12 & 6 & 7 & 1 \\
4 & 8 & 2 & 2 & 6
\end{array}\right] & \quad R_2 = R_2 - 6R_1 \\
\left[\begin{array}{cccc|c}
1 & 2 & 1 & 1 & -1 \\
0 & 0 & 0 & 1 & 7 \\
4 & 8 & 2 & 2 & 6
\end{array}\right] & \quad R_3 = R_3 - 4R_1 \\
\left[\begin{array}{cccc|c}
1 & 2 & 1 & 1 & -1 \\
0 & 0 & 0 & 1 & 7 \\
0 & 0 & -2 & -2 & 10
\end{array}\right] & \quad \text{swap } R_2 \text{ and } R_3 \\
\left[\begin{array}{cccc|c}
1 & 2 & 1 & 1 & -1 \\
0 & 0 & -2 & -2 & 10 \\
0 & 0 & 0 & 1 & 7
\end{array}\right] & \quad R_2 = -\frac{1}{2}R_2 \\
\left[\begin{array}{cccc|c}
1 & 2 & 1 & 1 & -1 \\
0 & 0 & 1 & 1 & -5 \\
0 & 0 & 0 & 1 & 7
\end{array}\right] & \quad R_1 = R_1 - R_2 \\
\left[\begin{array}{cccc|c}
1 & 2 & 0 & 0 & 4 \\
0 & 0 & 1 & 1 & -5 \\
0 & 0 & 0 & 1 & 7
\end{array}\right] & \quad R_2 = R_2 - R_3 \\
\left[\begin{array}{cccc|c}
1 & 2 & 0 & 0 & 4 \\
0 & 0 & 1 & 0 & -12 \\
0 & 0 & 0 & 1 & 7
\end{array}\right] &
\end{aligned}
$$

The leading 1s sit in columns one, three, and four, so the matrix is in reduced row echelon form with rank 3. It has no zero rows, so its compact form is the same matrix. We call the result $\mathbf{R}_0$:

$$
\mathbf{R}_0 = \begin{bmatrix} 1 & 2 & 0 & 0 & 4 \\ 0 & 0 & 1 & 0 & -12 \\ 0 & 0 & 0 & 1 & 7 \end{bmatrix}
$$

The second column has no pivot, so $x_2$ is free, and the rows read off $x_1 = 4 - 2x_2$, $x_3 = -12$, $x_4 = 7$.
:::

Like Gaussian elimination, the Gauss-Jordan process is a product of elimination matrices, $\mathbf{R}_0 = \mathbf{M}_n \cdots \mathbf{M}_2 \mathbf{M}_1 \mathbf{A}$. The elimination matrices stay square even when $\mathbf{A}$ is not: they act on the rows, so for $\mathbf{A} \in \mathbb{R}^{m \times n}$ they are $m \times m$:

$$
{\color{blue}{m}} \times {\color{red}{m}} \; \cdot \; {\color{red}{m}} \times {\color{orange}{n}} \; = \; {\color{blue}{m}} \times {\color{orange}{n}}
$$

They are no longer purely lower triangular, because they also scale rows and clear entries above the pivots. Scaling the first row by $\frac{1}{2}$, subtracting row one from row two, and subtracting row two from row one look like this:

$$
\mathbf{M}_1 = \begin{bmatrix} \frac{1}{2} & 0 & 0 \\ 0 & 1 & 0 \\ 0 & 0 & 1 \end{bmatrix} \qquad \mathbf{M}_2 = \begin{bmatrix} 1 & 0 & 0 \\ -1 & 1 & 0 \\ 0 & 0 & 1 \end{bmatrix} \qquad \mathbf{M}_3 = \begin{bmatrix} 1 & -1 & 0 \\ 0 & 1 & 0 \\ 0 & 0 & 1 \end{bmatrix}
$$

For the worked example above, the full product of elimination matrices is

$$
\mathbf{M} = \begin{bmatrix} -\frac{1}{2} & 0 & \frac{1}{2} \\ 4 & -1 & -\frac{1}{2} \\ 3 & 1 & 0 \end{bmatrix}
$$

which is a general invertible matrix rather than a triangular one.

### Solving general systems

With the RREF in hand, any system of $m$ equations in $n$ variables can be solved by reading. Write the system, augment, reduce, then sort into three cases. Case one: the coefficient matrix is square with rank $n$, so the reduced form is the identity and the last column is the unique solution.

:::example
$$
\left[\begin{array}{ccc|c} 1 & 0 & 0 & 2 \\ 0 & 1 & 0 & -1 \\ 0 & 0 & 1 & 4 \end{array}\right]
$$

reads off $x_1 = 2$, $x_2 = -1$, $x_3 = 4$ directly.
:::

Case two: a contradictory row, all zeros on the left with a non-zero constant, means the system is inconsistent.

:::example
$$
\left[\begin{array}{ccc|c} 1 & 0 & 0 & 2 \\ 0 & 1 & 0 & -1 \\ 0 & 0 & 0 & 5 \end{array}\right]
$$

The last row says $0 = 5$, so there is no solution.
:::

Case three: no contradictory row, but columns without pivots. Those columns correspond to **free variables** that can take any value, and the pivot variables are expressed through them. With $n$ columns and rank $r$, the number of free variables is

$$
n - r
$$

which is called the **nullity** of the matrix, or the number of degrees of freedom of the system.

:::example
$$
\left[\begin{array}{ccc|c} 1 & 0 & 2 & 3 \\ 0 & 1 & -1 & 4 \\ 0 & 0 & 0 & 0 \end{array}\right]
$$

Columns one and two have pivots, column three does not, so $x_3 = t$ is free and

$$
x_1 = 3 - 2t, \qquad x_2 = 4 + t, \qquad x_3 = t
$$

All solutions form the line $(3 - 2t,\ 4 + t,\ t)$ in $\mathbb{R}^3$, one degree of freedom matching the single free variable.
:::

The outcomes summarize neatly:

| Rank of the coefficient matrix | Contradictory row? | Solution type |
| --- | --- | --- |
| $r = n$ | no | unique solution |
| $r < n$ | no | infinitely many solutions |
| $r \leq n$ | yes | no solution |

## CR decomposition

The reduced row echelon form also yields a factorization. The pivot columns of $\mathbf{A}$ are independent, and every other column is a combination of them, so we can split the matrix into a part holding the independent columns and a part holding the combination weights. For $\mathbf{A} \in \mathbb{R}^{m \times n}$ of rank $r$, the **CR decomposition** is

$$
\mathbf{A} = \mathbf{C}\mathbf{R}
$$

with $\mathbf{C} \in \mathbb{R}^{m \times r}$ containing the independent columns and $\mathbf{R} \in \mathbb{R}^{r \times n}$ containing the weights. Take

$$
\mathbf{A} = \begin{bmatrix} 1 & 2 & 0 & 3 \\ 2 & 4 & 1 & 4 \\ 3 & 6 & 2 & 5 \end{bmatrix}
$$

The rank is 2: the second column is double the first, and the fourth is a combination of the first and third. Collect the independent columns:

$$
\mathbf{C} = \begin{bmatrix} 1 & 0 \\ 2 & 1 \\ 3 & 2 \end{bmatrix}
$$

Since a matrix product forms combinations of the columns of its left factor weighted by the entries of its right factor, $\mathbf{R}$ must hold exactly the weights that rebuild each column of $\mathbf{A}$ from the columns of $\mathbf{C}$.

![The CR decomposition: independent columns in C, combination weights in R.|560](../../../assets/gaussian-elimination/cr-decomposition.png)

And here is the pleasant surprise: $\mathbf{R}$ is exactly the reduced row echelon form of $\mathbf{A}$ with the zero rows removed. The pivot columns of the RREF are standard unit vectors, which pick out the columns of $\mathbf{C}$, and each non-pivot column of the RREF literally lists the weights of its combination, as the earlier example showed with its $3$ and $2$. So Gauss-Jordan hands us both factors at once, and we can write

$$
\mathbf{R}_0 = \mathbf{M}\mathbf{A} = \mathbf{M}\mathbf{C}\mathbf{R}
$$

where $\mathbf{M}$ is the accumulated elimination matrix.

:::example A rank-one CR decomposition
For

$$
\mathbf{A} = \begin{bmatrix} 1 & 2 & 3 \\ 2 & 4 & 6 \end{bmatrix}
$$

every column is a multiple of the first, so the rank is 1 and

$$
\mathbf{R}_0 = \begin{bmatrix} 1 & 2 & 3 \\ 0 & 0 & 0 \end{bmatrix} \qquad \mathbf{C} = \begin{bmatrix} 1 \\ 2 \end{bmatrix} \qquad \mathbf{R} = \begin{bmatrix} 1 & 2 & 3 \end{bmatrix}
$$

The decomposition collapses to a [[matrices#outer-product|outer product]], as every rank-one matrix should:

$$
\mathbf{A} = \mathbf{C}\mathbf{R} = \begin{bmatrix} 1 \\ 2 \end{bmatrix} \begin{bmatrix} 1 & 2 & 3 \end{bmatrix} = \begin{bmatrix} 1 & 2 & 3 \\ 2 & 4 & 6 \end{bmatrix}
$$
:::

## Calculating the inverse

Gauss-Jordan elimination also computes [[matrix-inverse|matrix inverses]]. Every row operation is an invertible elimination matrix, so reducing $\mathbf{A}$ gives

$$
\mathbf{E}_k \cdots \mathbf{E}_2 \mathbf{E}_1 \mathbf{A} = \mathbf{R}_0
$$

If $\mathbf{A}$ is square and full rank, $\mathbf{R}_0 = \mathbf{I}$, and taking inverses on both sides, reversing the order as the [[matrix-inverse#properties-of-the-inverse|product rule]] demands,

$$
\mathbf{A} = \mathbf{E}_1^{-1} \cdots \mathbf{E}_k^{-1} \qquad \text{and therefore} \qquad \mathbf{A}^{-1} = \mathbf{E}_k \cdots \mathbf{E}_1
$$

So the inverse is exactly the accumulated row operations, and applying the same operations to the identity matrix builds $\mathbf{A}^{-1}$. This suggests the practical scheme: augment $\mathbf{A}$ with the identity,

$$
[\mathbf{A} | \mathbf{I}]
$$

and row-reduce the left half. Every operation applied to the left half is applied to the right half too, so the right half accumulates $\mathbf{E}_k \cdots \mathbf{E}_1$. When the left half becomes $\mathbf{I}$, the right half is $\mathbf{A}^{-1}$:

$$
[\mathbf{A} | \mathbf{I}] \quad \longrightarrow \quad [\mathbf{I} | \mathbf{A}^{-1}]
$$

:::example
Invert

$$
\mathbf{A} = \begin{bmatrix} 2 & 4 & -2 \\ 4 & 9 & -3 \\ -2 & -3 & 7 \end{bmatrix}
$$

Augment and reduce:

$$
\begin{aligned}
\left[\begin{array}{ccc|ccc}
2 & 4 & -2 & 1 & 0 & 0 \\
4 & 9 & -3 & 0 & 1 & 0 \\
-2 & -3 & 7 & 0 & 0 & 1
\end{array}\right] & \quad R_1 = \frac{1}{2}R_1 \\
\left[\begin{array}{ccc|ccc}
1 & 2 & -1 & \frac{1}{2} & 0 & 0 \\
4 & 9 & -3 & 0 & 1 & 0 \\
-2 & -3 & 7 & 0 & 0 & 1
\end{array}\right] & \quad R_2 = R_2 - 4R_1 \\
\left[\begin{array}{ccc|ccc}
1 & 2 & -1 & \frac{1}{2} & 0 & 0 \\
0 & 1 & 1 & -2 & 1 & 0 \\
-2 & -3 & 7 & 0 & 0 & 1
\end{array}\right] & \quad R_3 = R_3 + 2R_1 \\
\left[\begin{array}{ccc|ccc}
1 & 2 & -1 & \frac{1}{2} & 0 & 0 \\
0 & 1 & 1 & -2 & 1 & 0 \\
0 & 1 & 5 & 1 & 0 & 1
\end{array}\right] & \quad R_3 = R_3 - R_2 \\
\left[\begin{array}{ccc|ccc}
1 & 2 & -1 & \frac{1}{2} & 0 & 0 \\
0 & 1 & 1 & -2 & 1 & 0 \\
0 & 0 & 4 & 3 & -1 & 1
\end{array}\right] & \quad R_3 = \frac{1}{4}R_3 \\
\left[\begin{array}{ccc|ccc}
1 & 2 & -1 & \frac{1}{2} & 0 & 0 \\
0 & 1 & 1 & -2 & 1 & 0 \\
0 & 0 & 1 & \frac{3}{4} & -\frac{1}{4} & \frac{1}{4}
\end{array}\right] & \quad R_2 = R_2 - R_3 \\
\left[\begin{array}{ccc|ccc}
1 & 2 & -1 & \frac{1}{2} & 0 & 0 \\
0 & 1 & 0 & -\frac{11}{4} & \frac{5}{4} & -\frac{1}{4} \\
0 & 0 & 1 & \frac{3}{4} & -\frac{1}{4} & \frac{1}{4}
\end{array}\right] & \quad R_1 = R_1 + R_3 \\
\left[\begin{array}{ccc|ccc}
1 & 2 & 0 & \frac{5}{4} & -\frac{1}{4} & \frac{1}{4} \\
0 & 1 & 0 & -\frac{11}{4} & \frac{5}{4} & -\frac{1}{4} \\
0 & 0 & 1 & \frac{3}{4} & -\frac{1}{4} & \frac{1}{4}
\end{array}\right] & \quad R_1 = R_1 - 2R_2 \\
\left[\begin{array}{ccc|ccc}
1 & 0 & 0 & \frac{27}{4} & -\frac{11}{4} & \frac{3}{4} \\
0 & 1 & 0 & -\frac{11}{4} & \frac{5}{4} & -\frac{1}{4} \\
0 & 0 & 1 & \frac{3}{4} & -\frac{1}{4} & \frac{1}{4}
\end{array}\right] &
\end{aligned}
$$

The inverse appears on the right:

$$
\mathbf{A}^{-1} = \frac{1}{4}\begin{bmatrix} 27 & -11 & 3 \\ -11 & 5 & -1 \\ 3 & -1 & 1 \end{bmatrix}
$$
:::
