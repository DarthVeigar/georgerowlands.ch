---
title: Matrix inverse
type: concept
created: 2026-07-17
updated: 2026-07-18
tags: [linear-algebra, math]
status: mature
sources: ["src:ab2358742e"]
---

# Matrix inverse

The inverse of a matrix $\mathbf{A}$, briefly introduced in [[matrices#the-inverse|matrices]], is the matrix $\mathbf{A}^{-1}$ satisfying

$$
\mathbf{A}\mathbf{A}^{-1} = \mathbf{A}^{-1}\mathbf{A} = \mathbf{I}
$$

where $\mathbf{I}$ is the identity matrix. It plays the role of a multiplicative inverse, and its killer application is solving linear systems. Given $\mathbf{A}\mathbf{x} = \mathbf{b}$ with a square invertible $\mathbf{A}$, we can "divide both sides by $\mathbf{A}$" by multiplying with $\mathbf{A}^{-1}$ from the left:

$$
\mathbf{A}^{-1}\mathbf{A}\mathbf{x} = \mathbf{A}^{-1}\mathbf{b} \qquad \Longrightarrow \qquad \mathbf{x} = \mathbf{A}^{-1}\mathbf{b}
$$

![An invertible map can be undone: multiplying b by the inverse recovers x.|460](../../../assets/matrix-inverse/inverse-undoes-map.svg)

So the inverse gives a closed formula for the solution, whenever it exists. And when it exists, it is unique.

:::proof
Suppose $\mathbf{B}$ and $\mathbf{C}$ are both inverses of $\mathbf{A}$, so $\mathbf{A}\mathbf{B} = \mathbf{B}\mathbf{A} = \mathbf{I}$ and $\mathbf{A}\mathbf{C} = \mathbf{C}\mathbf{A} = \mathbf{I}$. Then by associativity:

$$
\mathbf{B} = \mathbf{B}\mathbf{I} = \mathbf{B}(\mathbf{A}\mathbf{C}) = (\mathbf{B}\mathbf{A})\mathbf{C} = \mathbf{I}\mathbf{C} = \mathbf{C}
$$
:::

:::note Solving systems in practice
The identity $\mathbf{x}=\mathbf{A}^{-1}\mathbf{b}$ explains what the inverse means. Numerical software usually solves $\mathbf{A}\mathbf{x}=\mathbf{b}$ with elimination or a factorization instead of forming $\mathbf{A}^{-1}$ explicitly. A direct solve needs less work and usually accumulates less numerical error.
:::

## When does the inverse exist

Start with the simplest case, a $1 \times 1$ matrix, which is just a number $a \in \mathbb{R}$. Its inverse is the number $a^{-1}$ with

$$
a \cdot a^{-1} = a^{-1} \cdot a = 1
$$

which exists exactly when $a \neq 0$, namely $a^{-1} = \frac{1}{a}$, because $0 \cdot x = 0$ for every $x$. Now derive the analogous condition for a general $2 \times 2$ matrix:

$$
\mathbf{A} = \begin{bmatrix} a & b \\ c & d \end{bmatrix}
$$

We want $\mathbf{A}^{-1}$ with

$$
\mathbf{A}\mathbf{A}^{-1} = \begin{bmatrix} a & b \\ c & d \end{bmatrix} \begin{bmatrix} w & x \\ y & z \end{bmatrix} = \begin{bmatrix} aw + by & ax + bz \\ cw + dy & cx + dz \end{bmatrix} = \begin{bmatrix} 1 & 0 \\ 0 & 1 \end{bmatrix}
$$

Equating entry by entry gives a system of four equations:

$$
\begin{cases}
aw + by = 1 \\
ax + bz = 0 \\
cw + dy = 0 \\
cx + dz = 1
\end{cases}
$$

Solve for $w$ and $y$ from the first and third equations, assuming $d \neq 0$:

$$
\begin{aligned}
cw + dy &= 0 \\
y &= -\frac{c}{d}w \\
aw + b\left(-\frac{c}{d}w\right) &= 1 \\
w\left(a - \frac{bc}{d}\right) &= 1 \\
w(ad - bc) &= d \\
w &= \frac{d}{ad - bc}
\end{aligned}
$$

where the last step assumes $ad - bc \neq 0$. Substituting back:

$$
y = -\frac{c}{d} \cdot \frac{d}{ad - bc} = -\frac{c}{ad - bc}
$$

The second and fourth equations give $x$ and $z$ by the same pattern, assuming $b \neq 0$:

$$
\begin{aligned}
ax + bz &= 0 \\
z &= -\frac{a}{b}x \\
cx + d\left(-\frac{a}{b}x\right) &= 1 \\
x(cb - da) &= b \\
x &= \frac{b}{cb-da} = -\frac{b}{ad-bc}
\end{aligned}
\qquad
z = -\frac{a}{b}\left(-\frac{b}{ad-bc}\right) = \frac{a}{ad-bc}
$$

Every entry shares the denominator $ad - bc$, which factors out into the final formula:

$$
\mathbf{A}^{-1} = \frac{1}{ad - bc}\begin{bmatrix} d & -b \\ -c & a \end{bmatrix}
$$

The intermediate algebra assumed $b\ne0$ and $d\ne0$ so that those particular substitutions were available. Substituting the final matrix back into the product verifies the formula for every $2\times2$ matrix with $ad-bc\ne0$, including cases where $b$ or $d$ is zero.

The quantity $ad - bc$ is the **determinant** of the $2 \times 2$ matrix, and the derivation shows the inverse exists exactly when it is non-zero. The determinant vanishes precisely when the matrix is rank deficient. For rank zero we have the zero matrix and clearly $ad - bc = 0$. For rank one the columns are multiples of each other, say $b = \lambda a$ and $d = \lambda c$, and then

$$
ad - bc = a(\lambda c) - (\lambda a)c = \lambda ac - \lambda ac = 0
$$

So for a $2 \times 2$ matrix the inverse exists if and only if the matrix has [[matrix-rank|full rank]]. This generalizes: **an $n \times n$ matrix is invertible if and only if it has full rank, equivalently its determinant is non-zero**, $\det(\mathbf{A}) \neq 0$. A matrix must also be square to have a two-sided inverse at all.

## Properties of the inverse

Matrix multiplication is not commutative in general, but a matrix and its inverse commute: the inverse works from either side,

$$
\mathbf{A}^{-1}\mathbf{A} = \mathbf{I} = \mathbf{A}\mathbf{A}^{-1}
$$

:::proof
We show that whenever a left inverse and a right inverse both exist, they must be equal. Suppose $\mathbf{B}$ is a right inverse and $\mathbf{C}$ a left inverse of $\mathbf{A}$:

$$
\mathbf{A}\mathbf{B} = \mathbf{I} = \mathbf{C}\mathbf{A}
$$

Then by associativity:

$$
\mathbf{C} = \mathbf{C}\mathbf{I} = \mathbf{C}(\mathbf{A}\mathbf{B}) = (\mathbf{C}\mathbf{A})\mathbf{B} = \mathbf{I}\mathbf{B} = \mathbf{B}
$$
:::

The inverse of the inverse is the original matrix:

$$
(\mathbf{A}^{-1})^{-1} = \mathbf{A}
$$

:::proof
The inverse of $\mathbf{A}^{-1}$ is by definition the matrix $\mathbf{B}$ with $\mathbf{A}^{-1}\mathbf{B} = \mathbf{I} = \mathbf{B}\mathbf{A}^{-1}$. But $\mathbf{B} = \mathbf{A}$ satisfies exactly this equation, since $\mathbf{A}^{-1}\mathbf{A} = \mathbf{I} = \mathbf{A}\mathbf{A}^{-1}$, and by uniqueness it is the only one.
:::

The transpose of the inverse is the inverse of the transpose, which is especially handy for symmetric matrices:

$$
(\mathbf{A}^\top)^{-1} = (\mathbf{A}^{-1})^\top
$$

:::proof
Take the transpose of both sides of $\mathbf{A}\mathbf{A}^{-1} = \mathbf{I}$. The identity matrix is its own transpose, and the transpose of a product reverses the order:

$$
(\mathbf{A}\mathbf{A}^{-1})^\top = \mathbf{I}^\top \qquad \Longrightarrow \qquad (\mathbf{A}^{-1})^\top\mathbf{A}^\top = \mathbf{I}
$$

So $(\mathbf{A}^{-1})^\top$ is a right inverse of $\mathbf{A}^\top$. Starting from $\mathbf{A}^{-1}\mathbf{A} = \mathbf{I}$ instead shows it is also a left inverse:

$$
(\mathbf{A}^{-1}\mathbf{A})^\top = \mathbf{I} \qquad \Longrightarrow \qquad \mathbf{A}^\top(\mathbf{A}^{-1})^\top = \mathbf{I}
$$
:::

Just like the transpose, the inverse of a product is the product of the inverses in reverse order:

$$
(\mathbf{A}\mathbf{B})^{-1} = \mathbf{B}^{-1}\mathbf{A}^{-1}
$$

A key consequence: the product of two invertible matrices is again invertible. In terms of the rank inequality $\operatorname{rank}(\mathbf{A}\mathbf{B}) \leq \min(\operatorname{rank}(\mathbf{A}), \operatorname{rank}(\mathbf{B}))$, invertible $n \times n$ factors give equality, $\operatorname{rank}(\mathbf{A}\mathbf{B}) = \operatorname{rank}(\mathbf{A}) = \operatorname{rank}(\mathbf{B}) = n$.

:::proof
Verify that $\mathbf{B}^{-1}\mathbf{A}^{-1}$ does the job on both sides, using associativity:

$$
(\mathbf{A}\mathbf{B})(\mathbf{B}^{-1}\mathbf{A}^{-1}) = \mathbf{A}(\mathbf{B}\mathbf{B}^{-1})\mathbf{A}^{-1} = \mathbf{A}\mathbf{I}\mathbf{A}^{-1} = \mathbf{A}\mathbf{A}^{-1} = \mathbf{I}
$$

$$
(\mathbf{B}^{-1}\mathbf{A}^{-1})(\mathbf{A}\mathbf{B}) = \mathbf{B}^{-1}(\mathbf{A}^{-1}\mathbf{A})\mathbf{B} = \mathbf{B}^{-1}\mathbf{I}\mathbf{B} = \mathbf{B}^{-1}\mathbf{B} = \mathbf{I}
$$
:::

Finally, a non-property worth remembering: the inverse does not distribute over sums.

$$
(\mathbf{A} + \mathbf{B})^{-1} \neq \mathbf{A}^{-1} + \mathbf{B}^{-1}
$$

:::example
Take the two invertible matrices

$$
\mathbf{A} = \begin{bmatrix} 1 & 0 \\ 0 & 2 \end{bmatrix}, \qquad \mathbf{B} = \begin{bmatrix} 3 & 0 \\ 0 & 4 \end{bmatrix} \qquad \text{with} \qquad \mathbf{A}^{-1} = \begin{bmatrix} 1 & 0 \\ 0 & \frac{1}{2} \end{bmatrix}, \quad \mathbf{B}^{-1} = \begin{bmatrix} \frac{1}{3} & 0 \\ 0 & \frac{1}{4} \end{bmatrix}
$$

The sum of the inverses is

$$
\mathbf{A}^{-1} + \mathbf{B}^{-1} = \begin{bmatrix} \frac{4}{3} & 0 \\ 0 & \frac{3}{4} \end{bmatrix}
$$

but the inverse of the sum is

$$
\mathbf{A} + \mathbf{B} = \begin{bmatrix} 4 & 0 \\ 0 & 6 \end{bmatrix} \qquad \Longrightarrow \qquad (\mathbf{A} + \mathbf{B})^{-1} = \begin{bmatrix} \frac{1}{4} & 0 \\ 0 & \frac{1}{6} \end{bmatrix}
$$

which is clearly different.
:::

## The inverse theorem

The conditions for invertibility met so far can be collected into a single statement, the **inverse theorem**. For an $n \times n$ matrix $\mathbf{A}$, the following are equivalent:

1. $\mathbf{A}$ is invertible, that is there exists $\mathbf{A}^{-1}$
2. $\operatorname{rank}(\mathbf{A}) = n$, the matrix has full [[matrix-rank|rank]]
3. the columns of $\mathbf{A}$ are linearly independent
4. the rows of $\mathbf{A}$ are linearly independent
5. for every $\mathbf{b} \in \mathbb{R}^n$ the system $\mathbf{A}\mathbf{x} = \mathbf{b}$ has a unique solution $\mathbf{x} = \mathbf{A}^{-1}\mathbf{b}$
6. the [[linear-transformations|linear transformation]] $\mathbf{x} \mapsto \mathbf{A}\mathbf{x}$ on $\mathbb{R}^n$ is a bijection

## Inverting diagonal matrices

The identity matrix is its own inverse, $\mathbf{I}^{-1} = \mathbf{I}$, and diagonal matrices are nearly as easy. Recall that multiplying a diagonal matrix from the left scales the rows of the other matrix. So we need the matrix whose rows, once scaled by the diagonal entries, give the identity:

$$
\begin{bmatrix} d_1 & 0 & 0 \\ 0 & d_2 & 0 \\ 0 & 0 & d_3 \end{bmatrix} \begin{bmatrix} x_1 & x_2 & x_3 \\ y_1 & y_2 & y_3 \\ z_1 & z_2 & z_3 \end{bmatrix} = \begin{bmatrix} d_1x_1 & d_1x_2 & d_1x_3 \\ d_2y_1 & d_2y_2 & d_2y_3 \\ d_3z_1 & d_3z_2 & d_3z_3 \end{bmatrix} = \begin{bmatrix} 1 & 0 & 0 \\ 0 & 1 & 0 \\ 0 & 0 & 1 \end{bmatrix}
$$

The off-diagonal equations like $d_1x_2 = 0$ are satisfied by setting the variable to zero, and the diagonal equations $d_1x_1 = 1$ give $x_1 = \frac{1}{d_1}$ and so on. The inverse of a diagonal matrix is the diagonal matrix of reciprocals:

$$
\begin{bmatrix} d_1 & 0 & 0 \\ 0 & d_2 & 0 \\ 0 & 0 & d_3 \end{bmatrix}^{-1} = \begin{bmatrix} \frac{1}{d_1} & 0 & 0 \\ 0 & \frac{1}{d_2} & 0 \\ 0 & 0 & \frac{1}{d_3} \end{bmatrix}
$$

This works exactly when every diagonal element is non-zero, otherwise we divide by zero and no inverse exists.

## Inverting symmetric matrices

A symmetric matrix, $\mathbf{A} = \mathbf{A}^\top$, is automatically square, which is a good start for invertibility. Better still, if a symmetric matrix is invertible, its inverse is symmetric as well:

$$
(\mathbf{A}^{-1})^\top = \mathbf{A}^{-1}
$$

:::proof
Use the property shown above, that the inverse of the transpose is the transpose of the inverse, and substitute $\mathbf{A}^\top = \mathbf{A}$:

$$
(\mathbf{A}^{-1})^\top = (\mathbf{A}^\top)^{-1} = \mathbf{A}^{-1}
$$
:::

Symmetry alone is not enough though: a symmetric matrix still needs full rank to be invertible.

:::example
The symmetric matrix

$$
\begin{bmatrix} 1 & 2 \\ 2 & 4 \end{bmatrix}
$$

is its own transpose, but the second row is a multiple of the first, so it has rank one and no inverse.
:::

## Inverting triangular matrices

Triangular matrices keep their shape under inversion. Let $\mathbf{L}$ be a lower triangular $n \times n$ matrix and suppose it is invertible with inverse $\mathbf{M} = \mathbf{L}^{-1}$. Then $\mathbf{M}$ is lower triangular too. To see this, solve $\mathbf{L}\mathbf{M} = \mathbf{I}$ column by column for a $3 \times 3$ case:

$$
\mathbf{L} = \begin{bmatrix} a & 0 & 0 \\ b & c & 0 \\ d & e & f \end{bmatrix}
$$

The first column of $\mathbf{M}$ must satisfy

$$
\begin{bmatrix} a & 0 & 0 \\ b & c & 0 \\ d & e & f \end{bmatrix} \begin{bmatrix} m_{11} \\ m_{21} \\ m_{31} \end{bmatrix} = \begin{bmatrix} 1 \\ 0 \\ 0 \end{bmatrix}
$$

which is solved top to bottom by forward substitution:

- row 1: $a m_{11} = 1 \implies m_{11} = \frac{1}{a}$
- row 2: $b m_{11} + c m_{21} = 0 \implies m_{21} = -\frac{b}{c} m_{11} = -\frac{b}{ac}$
- row 3: $d m_{11} + e m_{21} + f m_{31} = 0 \implies m_{31} = -\frac{d m_{11} + e m_{21}}{f} = -\frac{d}{af} + \frac{eb}{acf}$

The second column gives

- row 1: $a m_{12} = 0 \implies m_{12} = 0$
- row 2: $b m_{12} + c m_{22} = 1 \implies m_{22} = \frac{1}{c}$
- row 3: $d m_{12} + e m_{22} + f m_{32} = 0 \implies m_{32} = -\frac{e}{cf}$

and the third column gives $m_{13} = 0$, $m_{23} = 0$ and $f m_{33} = 1$, so $m_{33} = \frac{1}{f}$. Putting it together:

$$
\mathbf{M} = \begin{bmatrix}
\frac{1}{a} & 0 & 0 \\
-\frac{b}{ac} & \frac{1}{c} & 0 \\
-\frac{d}{af} + \frac{eb}{acf} & -\frac{e}{cf} & \frac{1}{f}
\end{bmatrix}
$$

which is indeed lower triangular. Notice the diagonal equations always have the form $l_{ii} m_{ii} = 1$, so $m_{ii} = \frac{1}{l_{ii}}$. If any diagonal element is zero, this fails and $\mathbf{L}$ is not invertible. This matches the fact that [the determinant of a triangular matrix is the product of its diagonal elements](https://en.wikipedia.org/wiki/Determinant#Properties_of_the_determinant): a zero diagonal element means a zero determinant.

The same argument run bottom to top shows that an invertible upper triangular matrix has an upper triangular inverse:

$$
\mathbf{U} = \begin{bmatrix} a & b & c \\ 0 & d & e \\ 0 & 0 & f \end{bmatrix} \qquad \Longrightarrow \qquad \mathbf{U}^{-1} = \begin{bmatrix}
\frac{1}{a} & -\frac{b}{ad} & -\frac{c}{af} + \frac{be}{adf} \\
0 & \frac{1}{d} & -\frac{e}{df} \\
0 & 0 & \frac{1}{f}
\end{bmatrix}
$$

The takeaway: a triangular matrix is invertible if and only if all its diagonal elements are non-zero, and its inverse is triangular of the same type.

## Powers and nilpotent matrices

The rank of a product never exceeds the ranks of the factors, so squaring a matrix can only keep or lower the rank:

$$
\operatorname{rank}(\mathbf{A}^2) \leq \operatorname{rank}(\mathbf{A})
$$

What happens when the matrix starts at full rank? Products of invertible matrices are invertible, and setting $\mathbf{B} = \mathbf{A}$ in the product rule gives

$$
(\mathbf{A}^2)^{-1} = \mathbf{A}^{-1}\mathbf{A}^{-1} = (\mathbf{A}^{-1})^2
$$

This generalizes to every power: the inverse of the power is the power of the inverse,

$$
(\mathbf{A}^k)^{-1} = (\mathbf{A}^{-1})^k
$$

and in particular an invertible matrix stays at full rank under powers, $\operatorname{rank}(\mathbf{A}^k) = \operatorname{rank}(\mathbf{A})$.

:::proof
By induction. The base case $k = 1$ is the definition. Assume the statement holds for some $k \geq 1$, so $\mathbf{A}^k$ is invertible with $(\mathbf{A}^k)^{-1} = (\mathbf{A}^{-1})^k$. Then $\mathbf{A}^{k+1} = \mathbf{A} \cdot \mathbf{A}^k$ is a product of two invertible matrices, and the product rule gives

$$
(\mathbf{A}^{k+1})^{-1} = (\mathbf{A}^k)^{-1} \mathbf{A}^{-1} = (\mathbf{A}^{-1})^k \mathbf{A}^{-1} = (\mathbf{A}^{-1})^{k+1}
$$
:::

:::example
For

$$
\mathbf{A} = \begin{bmatrix} 1 & 2 \\ 3 & 4 \end{bmatrix} \qquad \mathbf{A}^{-1} = \frac{1}{-2}\begin{bmatrix} 4 & -2 \\ -3 & 1 \end{bmatrix} = \begin{bmatrix} -2 & 1 \\ 1.5 & -0.5 \end{bmatrix}
$$

the square and its inverse are

$$
\mathbf{A}^2 = \begin{bmatrix} 7 & 10 \\ 15 & 22 \end{bmatrix} \qquad (\mathbf{A}^2)^{-1} = \frac{1}{7 \cdot 22 - 10 \cdot 15}\begin{bmatrix} 22 & -10 \\ -15 & 7 \end{bmatrix} = \begin{bmatrix} 5.5 & -2.5 \\ -3.75 & 1.75 \end{bmatrix}
$$

and squaring the inverse gives the same matrix:

$$
(\mathbf{A}^{-1})^2 = \begin{bmatrix} -2 & 1 \\ 1.5 & -0.5 \end{bmatrix} \begin{bmatrix} -2 & 1 \\ 1.5 & -0.5 \end{bmatrix} = \begin{bmatrix} 4 + 1.5 & -2 - 0.5 \\ -3 - 0.75 & 1.5 + 0.25 \end{bmatrix} = \begin{bmatrix} 5.5 & -2.5 \\ -3.75 & 1.75 \end{bmatrix}
$$
:::

So once invertible, a matrix stays invertible under all powers. The other direction is just as rigid: a matrix that is not invertible never becomes invertible by taking powers, its rank can only stay the same or decrease. Some non-invertible matrices sink all the way to the zero matrix, and these have their own name. A square matrix $\mathbf{A}$ is **nilpotent** if for some positive integer $k$:

$$
\mathbf{A}^k = \mathbf{O}
$$

A nilpotent matrix is never invertible.

:::proof
By contradiction. Suppose $\mathbf{A}$ is nilpotent with $\mathbf{A}^k = \mathbf{O}$ and also invertible. Then by the result above, $\mathbf{A}^k$ is invertible too, so the zero matrix would be invertible: there would be a $\mathbf{B}$ with $\mathbf{O}\mathbf{B} = \mathbf{I}$. But $\mathbf{O}\mathbf{B} = \mathbf{O}$ for every $\mathbf{B}$, and $\mathbf{O} \neq \mathbf{I}$. Contradiction.
:::

:::example
$$
\mathbf{A} = \begin{bmatrix} 0 & 1 \\ 0 & 0 \end{bmatrix} \qquad \mathbf{A}^2 = \begin{bmatrix} 0 & 1 \\ 0 & 0 \end{bmatrix} \begin{bmatrix} 0 & 1 \\ 0 & 0 \end{bmatrix} = \begin{bmatrix} 0 & 0 \\ 0 & 0 \end{bmatrix}
$$

So $\mathbf{A}$ is nilpotent with $k = 2$.
:::

:::warning
Not every non-invertible matrix is nilpotent. The matrix

$$
\begin{bmatrix} 1 & 0 \\ 0 & 0 \end{bmatrix}
$$

is not invertible, since it has rank one, but every power of it is itself:

$$
\begin{bmatrix} 1 & 0 \\ 0 & 0 \end{bmatrix} \begin{bmatrix} 1 & 0 \\ 0 & 0 \end{bmatrix} = \begin{bmatrix} 1 & 0 \\ 0 & 0 \end{bmatrix}
$$

so it never reaches the zero matrix.
:::

## Left and right inverses for non-square matrices

A non-square matrix cannot have a two-sided inverse, but it can have a one-sided one. For a tall matrix $\mathbf{T} \in \mathbb{R}^{m \times n}$ with $m > n$ and full column rank $n$, the square matrix $\mathbf{T}^\top\mathbf{T} \in \mathbb{R}^{n \times n}$ is invertible. To see why, suppose $\mathbf{T}^\top\mathbf{T}\mathbf{x} = \mathbf{0}$. Then

$$
\mathbf{x}^\top\mathbf{T}^\top\mathbf{T}\mathbf{x} = (\mathbf{T}\mathbf{x}) \cdot (\mathbf{T}\mathbf{x}) = \lVert\mathbf{T}\mathbf{x}\rVert^2 = 0
$$

so $\mathbf{T}\mathbf{x} = \mathbf{0}$, and full column rank forces $\mathbf{x} = \mathbf{0}$. Hence $\mathbf{T}^\top\mathbf{T}$ has a trivial null space and is invertible. This gives the **left inverse**

$$
\mathbf{L} = (\mathbf{T}^\top\mathbf{T})^{-1}\mathbf{T}^\top \qquad \text{since} \qquad \mathbf{L}\mathbf{T} = (\mathbf{T}^\top\mathbf{T})^{-1}\mathbf{T}^\top\mathbf{T} = \mathbf{I}_n
$$

Note that $\mathbf{T}\mathbf{L}$ is an $m \times m$ matrix but not the identity, so the inverse is genuinely one-sided. Symmetrically, a wide matrix $\mathbf{W} \in \mathbb{R}^{m \times n}$ with $m < n$ and full row rank $m$ has the **right inverse**

$$
\mathbf{R} = \mathbf{W}^\top(\mathbf{W}\mathbf{W}^\top)^{-1} \qquad \text{since} \qquad \mathbf{W}\mathbf{R} = \mathbf{W}\mathbf{W}^\top(\mathbf{W}\mathbf{W}^\top)^{-1} = \mathbf{I}_m
$$

One-sided inverses are also not unique in general. The full story of how these are chosen and used belongs to the pseudo-inverse, which is a topic of its own.

## Ways to obtain the inverse

Different descriptions of a matrix expose its inverse in different ways. They agree on whether the inverse exists, but they are useful for different purposes.

### Gauss-Jordan elimination

The general constructive method augments a square matrix with the identity and applies row operations:

$$
[\mathbf{A}\mid\mathbf{I}]
\longrightarrow
[\mathbf{I}\mid\mathbf{A}^{-1}].
$$

If the left block cannot be reduced to the identity, the matrix is singular. The full derivation and algorithm are in [[gaussian-elimination#calculating-the-inverse|Gaussian elimination]]. In numerical work, an LU, QR, or related factorization is usually retained so systems can be solved without explicitly storing the inverse.

### The adjugate and determinant

Let $\mathbf{C}$ be the cofactor matrix, with

$$
C_{ij}=(-1)^{i+j}\det(\mathbf{A}_{\widehat{i},\widehat{j}}),
$$

where $\mathbf{A}_{\widehat{i},\widehat{j}}$ removes row $i$ and column $j$. The **adjugate** is $\operatorname{adj}(\mathbf{A})=\mathbf{C}^\top$, and the identity

$$
\mathbf{A}\operatorname{adj}(\mathbf{A})
=\operatorname{adj}(\mathbf{A})\mathbf{A}
=\det(\mathbf{A})\mathbf{I}
$$

gives

$$
\mathbf{A}^{-1}=\frac{1}{\det(\mathbf{A})}\operatorname{adj}(\mathbf{A})
\qquad\text{when}\qquad
\det(\mathbf{A})\ne0.
$$

This is the general form of the $2\times2$ formula derived earlier. It is valuable for proofs and small symbolic matrices, but expanding many minors is not a practical numerical algorithm. Computing the determinant alone does not produce the inverse. It only decides invertibility, while the adjugate supplies the remaining entries.

### Eigendecomposition

If $\mathbf{A}$ is diagonalizable,

$$
\mathbf{A}=\mathbf{V}\boldsymbol{\Lambda}\mathbf{V}^{-1},
$$

then it is invertible exactly when every eigenvalue on the diagonal of $\boldsymbol{\Lambda}$ is nonzero. In that case,

$$
\mathbf{A}^{-1}
=\mathbf{V}\boldsymbol{\Lambda}^{-1}\mathbf{V}^{-1},
$$

where $\boldsymbol{\Lambda}^{-1}$ is obtained by replacing each eigenvalue $\lambda_i$ with $1/\lambda_i$. This description is especially clean for symmetric matrices, whose eigenvectors can be chosen orthonormally. A defective matrix may be invertible without having an eigenbasis, so this is not a universal computation method.

### Singular value decomposition

Every real square matrix has a singular value decomposition

$$
\mathbf{A}=\mathbf{U}\boldsymbol{\Sigma}\mathbf{V}^\top.
$$

It is invertible exactly when every singular value $\sigma_i$ is positive, and then

$$
\mathbf{A}^{-1}
=\mathbf{V}\boldsymbol{\Sigma}^{-1}\mathbf{U}^\top.
$$

Unlike eigendecomposition, this route applies to every square matrix and exposes near-singularity through very small singular values. For rectangular or rank-deficient matrices, reciprocating only the nonzero singular values produces the Moore-Penrose pseudoinverse rather than an ordinary inverse.
