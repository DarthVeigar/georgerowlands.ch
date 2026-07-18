---
title: Fundamental subspaces
type: concept
created: 2026-07-18
updated: 2026-07-18
tags: [linear-algebra, math, theory]
status: mature
sources: ["src:f7ff8fca5b"]
---

# Fundamental subspaces

Every matrix carries four canonical [[vector-spaces|subspaces]]. For a matrix $\mathbf{A} \in \mathbb{R}^{m \times n}$ of rank $r$:

- the **column space** $C(\mathbf{A}) \subseteq \mathbb{R}^m$ contains every possible output $\mathbf{A}\mathbf{x}$ and has dimension $r$
- the **row space** $R(\mathbf{A}) \subseteq \mathbb{R}^n$ contains every linear combination of the rows and also has dimension $r$
- the **null space** $N(\mathbf{A}) \subseteq \mathbb{R}^n$ contains every input sent to zero and has dimension $n-r$
- the **left null space** $N(\mathbf{A}^\top) \subseteq \mathbb{R}^m$ contains every combination of the rows that gives zero and has dimension $m-r$

The spaces come in two pairs. The row space and null space divide the input space $\mathbb{R}^n$. The column space and left null space divide the output space $\mathbb{R}^m$. Together they explain what a matrix can reach, what information it loses, which systems have solutions, and how many solutions there are.

## Column space

A matrix can be read as a collection of column vectors. The **column space** of $\mathbf{A}$ is the span of those columns:

$$
C(\mathbf{A}) = \mathrm{span}\{\mathbf{A}_{:,1}, \dots, \mathbf{A}_{:,n}\} = \{\mathbf{A}\mathbf{x} \mid \mathbf{x} \in \mathbb{R}^n\} \subseteq \mathbb{R}^m.
$$

The second definition follows from the column view of [[matrix-multiplication]]. If $\mathbf{x}=(x_1,\dots,x_n)$, then

$$
\mathbf{A}\mathbf{x} = x_1\mathbf{A}_{:,1} + \cdots + x_n\mathbf{A}_{:,n},
$$

so every product is a linear combination of the columns, and every such combination is obtained by choosing its weights as the components of $\mathbf{x}$.

The same set is the **image** of the [[linear-transformations|linear transformation]] $T(\mathbf{x})=\mathbf{A}\mathbf{x}$:

$$
C(\mathbf{A}) = \operatorname{Im}(T).
$$

The column space therefore describes the reach of the transformation, meaning all outputs it can produce. Its ambient space is $\mathbb{R}^m$ because every column has $m$ components. Its dimension is the number of independent columns, which is the [[matrix-rank|rank]]:

$$
\dim C(\mathbf{A}) = r.
$$

This does not mean $C(\mathbf{A})=\mathbb{R}^r$. It means that $C(\mathbf{A})$ is an $r$-dimensional subspace sitting inside $\mathbb{R}^m$. It equals the whole output space precisely when $r=m$, which is full row rank.

:::example Finding a basis for the column space
Take

$$
\mathbf{A} = \begin{bmatrix}
1 & 2 & 0 & 3 \\
2 & 4 & 1 & 4 \\
3 & 6 & 2 & 5
\end{bmatrix}.
$$

[[gaussian-elimination|Gauss-Jordan elimination]] gives

$$
\operatorname{RREF}(\mathbf{A}) = \begin{bmatrix}
1 & 2 & 0 & 3 \\
0 & 0 & 1 & -2 \\
0 & 0 & 0 & 0
\end{bmatrix}.
$$

The pivots are in columns one and three, so the corresponding columns of the **original matrix** form a basis:

$$
C(\mathbf{A}) = \mathrm{span}\left\{
\begin{bmatrix}1\\2\\3\end{bmatrix},
\begin{bmatrix}0\\1\\2\end{bmatrix}
\right\} \subseteq \mathbb{R}^3.
$$

The rank is two, so this is a plane through the origin in $\mathbb{R}^3$. The columns of the reduced matrix must not be used as the basis. Row operations reveal which original columns are independent, but they generally change the column space itself.
:::

### Membership in the column space

Asking whether a vector $\mathbf{b}\in\mathbb{R}^m$ lies in $C(\mathbf{A})$ means asking whether it is a combination of the columns. This is exactly the system

$$
\mathbf{A}\mathbf{x}=\mathbf{b}.
$$

If the system has a solution, its components are the combination weights and $\mathbf{b}\in C(\mathbf{A})$. If it has no solution, $\mathbf{b}\notin C(\mathbf{A})$.

:::example A vector in the column space
The vector on the right is in the column space because the displayed weights produce it:

$$
\begin{bmatrix}
2 & 1 \\
4 & 4 \\
0 & 0
\end{bmatrix}
\begin{bmatrix}1\\2\end{bmatrix}
=
\begin{bmatrix}4\\12\\0\end{bmatrix}.
$$
:::

There is an equivalent rank test. Append $\mathbf{b}$ as one more column and compare ranks:

$$
\mathbf{b}\in C(\mathbf{A})
\quad\Longleftrightarrow\quad
\operatorname{rank}([\mathbf{A}\mid\mathbf{b}])=\operatorname{rank}(\mathbf{A}).
$$

If the rank stays the same, the new column was already a combination of the old ones. If it increases, $\mathbf{b}$ adds a new direction and was not in the column space.

### How matrix operations affect it

The column space is tied to the directions spanned by the columns, so different operations affect it differently:

- Scaling by a nonzero scalar does not change it, $C(c\mathbf{A})=C(\mathbf{A})$ for $c\ne0$. Scaling by zero collapses it to $\{\mathbf{0}\}$.
- Adding another matrix can change it in either direction. For example, $C(\mathbf{O}+\mathbf{I})$ is the whole space while $C(-\mathbf{I}+\mathbf{I})=\{\mathbf{0}\}$.
- Transposition generally changes both the vectors and the ambient space. The column space of $\mathbf{A}^\top$ is the row space of $\mathbf{A}$, not usually the column space of $\mathbf{A}$.
- Left multiplication by an invertible $\mathbf{M}\in\mathbb{R}^{m\times m}$ transforms the whole column space: $C(\mathbf{M}\mathbf{A})=\mathbf{M}(C(\mathbf{A}))$. It preserves the dimension but not generally the subspace itself. This is why row reduction preserves rank while changing the column space.
- For a square matrix, every column of $\mathbf{A}^2$ is a combination of the columns of $\mathbf{A}$, so $C(\mathbf{A}^2)\subseteq C(\mathbf{A})$. Equality holds when $\mathbf{A}$ is invertible, while a nilpotent matrix can eventually collapse the space to zero.

:::example Row reduction changes the column space
Let

$$
\mathbf{A}=\begin{bmatrix}1&5\\2&10\end{bmatrix},
\qquad
\mathbf{M}=\begin{bmatrix}1&0\\-2&1\end{bmatrix}.
$$

The columns of $\mathbf{A}$ span the line through $(1,2)$. After the row operation encoded by $\mathbf{M}$,

$$
\mathbf{M}\mathbf{A}=\begin{bmatrix}1&5\\0&0\end{bmatrix},
$$

whose columns span the x-axis. The rank remains one, but the actual line changes.
:::

## Row space

The **row space** is the span of the rows of $\mathbf{A}$. Since the rows become columns after transposition,

$$
R(\mathbf{A}) = C(\mathbf{A}^\top)
= \{\mathbf{A}^\top\mathbf{y}\mid\mathbf{y}\in\mathbb{R}^m\}
\subseteq\mathbb{R}^n.
$$

Its ambient space is $\mathbb{R}^n$ because each row has $n$ components. Its dimension is the number of independent rows, which equals the number of independent columns:

$$
\dim R(\mathbf{A}) = \dim C(\mathbf{A}) = r.
$$

The equality of row rank and column rank is one of the central facts behind the single word *rank*. In reduced row echelon form, every nonzero row has exactly one pivot, every pivot occupies its own nonzero row, and the pivots also identify the independent columns. Both counts are therefore $r$.

Unlike the column space, the row space **is preserved by row operations**. Each new row is a combination of the old rows, so the new row space is contained in the old one. Since every elementary operation is reversible, every old row is also a combination of the new rows, giving equality. For any invertible $\mathbf{M}$,

$$
R(\mathbf{M}\mathbf{A})=R(\mathbf{A}).
$$

This means the nonzero rows of $\operatorname{RREF}(\mathbf{A})$ form a basis for the row space. Here the reduced rows themselves may be used, while the column-space basis had to come from the original matrix.

:::example A basis for the row space
For the running matrix,

$$
R(\mathbf{A}) = \mathrm{span}\left\{
\begin{bmatrix}1&2&0&3\end{bmatrix},
\begin{bmatrix}0&0&1&-2\end{bmatrix}
\right\} \subseteq \mathbb{R}^4.
$$

This is a two-dimensional subspace of $\mathbb{R}^4$, not $\mathbb{R}^2$. The original first two rows also form a basis in this example, but the nonzero reduced rows are the basis that row reduction gives directly.
:::

The row and column spaces have the same dimension but are not generally the same set. They even live in different ambient spaces when $m\ne n$. For a symmetric square matrix they do coincide because $\mathbf{A}=\mathbf{A}^\top$. A full-rank square matrix is another simple case, since both spaces then equal $\mathbb{R}^n$.

## Null space

The **null space**, also called the kernel, contains all inputs that the matrix sends to zero:

$$
N(\mathbf{A}) = \{\mathbf{x}\in\mathbb{R}^n\mid\mathbf{A}\mathbf{x}=\mathbf{0}\} \subseteq\mathbb{R}^n.
$$

It is the kernel of the represented linear transformation, $N(\mathbf{A})=\ker(T)$. The zero vector is always a solution, called the **trivial solution**. Nonzero solutions reveal directions that the transformation collapses. If two inputs differ by a null-space vector, the matrix cannot distinguish them:

$$
\mathbf{A}(\mathbf{x}+\mathbf{z})=\mathbf{A}\mathbf{x}
\quad\text{for every }\mathbf{z}\in N(\mathbf{A}).
$$

Row operations preserve the null space. If $\mathbf{M}$ is invertible, then

$$
\mathbf{A}\mathbf{x}=\mathbf{0}
\quad\Longleftrightarrow\quad
\mathbf{M}\mathbf{A}\mathbf{x}=\mathbf{0},
$$

so $N(\mathbf{A})=N(\mathbf{M}\mathbf{A})$. This makes reduced row echelon form the natural way to compute a basis.

:::example Computing a basis for the null space
For the running matrix, the reduced homogeneous system is

$$
\begin{bmatrix}
1 & 2 & 0 & 3 \\
0 & 0 & 1 & -2 \\
0 & 0 & 0 & 0
\end{bmatrix}
\begin{bmatrix}x_1\\x_2\\x_3\\x_4\end{bmatrix}
=\mathbf{0}.
$$

Columns one and three contain pivots, so $x_1$ and $x_3$ are pivot variables. The variables $x_2$ and $x_4$ are free. The nonzero rows give

$$
x_1=-2x_2-3x_4,
\qquad
x_3=2x_4.
$$

Writing the general solution as one contribution per free variable,

$$
\begin{bmatrix}x_1\\x_2\\x_3\\x_4\end{bmatrix}
=x_2\begin{bmatrix}-2\\1\\0\\0\end{bmatrix}
+x_4\begin{bmatrix}-3\\0\\2\\1\end{bmatrix}.
$$

Therefore

$$
N(\mathbf{A})=\mathrm{span}\left\{
\begin{bmatrix}-2\\1\\0\\0\end{bmatrix},
\begin{bmatrix}-3\\0\\2\\1\end{bmatrix}
\right\}.
$$

The two basis vectors describe the column dependencies. The first says $-2\mathbf{A}_{:,1}+\mathbf{A}_{:,2}=\mathbf{0}$, so column two is twice column one. The second says $-3\mathbf{A}_{:,1}+2\mathbf{A}_{:,3}+\mathbf{A}_{:,4}=\mathbf{0}$, which gives the dependency involving column four.
:::

### Rank-nullity theorem

The dimension of the null space is the **nullity**. Each of the $n$ variables is either a pivot variable or a free variable. There are $r$ pivots and therefore $n-r$ free variables, one basis direction per free variable. This gives the **rank-nullity theorem**:

$$
\operatorname{rank}(\mathbf{A})+\operatorname{nullity}(\mathbf{A})=n,
$$

or equivalently

$$
\dim C(\mathbf{A})+\dim N(\mathbf{A})=n.
$$

If the nullity is zero, the columns are independent and $\mathbf{A}\mathbf{x}=\mathbf{b}$ has at most one solution. It has exactly one whenever $\mathbf{b}$ lies in the column space. If the nullity is positive, every consistent system has infinitely many solutions because a null-space vector can be added with any scalar weight. Full column rank does not by itself make a rectangular matrix invertible. A two-sided inverse additionally requires the matrix to be square.

## Left null space

The **left null space** of $\mathbf{A}$ is the null space of its transpose:

$$
N(\mathbf{A}^\top)
=\{\mathbf{y}\in\mathbb{R}^m\mid\mathbf{A}^\top\mathbf{y}=\mathbf{0}\}
=\{\mathbf{y}\in\mathbb{R}^m\mid\mathbf{y}^\top\mathbf{A}=\mathbf{0}^\top\}.
$$

It is called *left* because the transposed vector appears on the left in $\mathbf{y}^\top\mathbf{A}$. Such a vector gives weights that combine the **rows** of $\mathbf{A}$ to zero. Equivalently, $\mathbf{A}^\top\mathbf{y}=\mathbf{0}$ says that $\mathbf{y}$ is orthogonal to every **column** of $\mathbf{A}$.

Applying rank-nullity to $\mathbf{A}^\top\in\mathbb{R}^{n\times m}$ gives

$$
\dim N(\mathbf{A}^\top)=m-r.
$$

A basis can be found by row-reducing $\mathbf{A}^\top$ and solving its homogeneous system.

:::example Computing the left null space
For the running matrix,

$$
\operatorname{RREF}(\mathbf{A}^\top)
=
\begin{bmatrix}
1&0&-1\\
0&1&2\\
0&0&0\\
0&0&0
\end{bmatrix}.
$$

The equations $y_1-y_3=0$ and $y_2+2y_3=0$ give

$$
\mathbf{y}=y_3\begin{bmatrix}1\\-2\\1\end{bmatrix},
\qquad
N(\mathbf{A}^\top)=\mathrm{span}\left\{\begin{bmatrix}1\\-2\\1\end{bmatrix}\right\}.
$$

Read on the left, this basis vector records the row dependency

$$
\begin{bmatrix}1&-2&1\end{bmatrix}\mathbf{A}=\mathbf{0}^\top,
$$

so the first row minus twice the second plus the third is zero.
:::

There is also a useful elimination shortcut. Row-reducing the augmented matrix $[\mathbf{A}\mid\mathbf{I}_m]$ produces $[\mathbf{R}_0\mid\mathbf{M}]$ with $\mathbf{R}_0=\mathbf{M}\mathbf{A}$. Every row of $\mathbf{M}$ whose corresponding row of $\mathbf{R}_0$ is zero satisfies $\mathbf{y}^\top\mathbf{A}=\mathbf{0}^\top$. Those rows form a basis for the left null space.

## Orthogonal complements

The four spaces fit together more tightly than their dimensions suggest. Every null-space vector is orthogonal to every row, because for $\mathbf{x}\in N(\mathbf{A})$ the $i$-th component of $\mathbf{A}\mathbf{x}$ is the dot product of row $i$ with $\mathbf{x}$, and every component is zero. Therefore

$$
N(\mathbf{A})=R(\mathbf{A})^\perp.
$$

The dimensions confirm that no directions are missing: $\dim R(\mathbf{A})=r$ and $\dim N(\mathbf{A})=n-r$, which add to $n$. In the output space the same argument applied to the transpose gives

$$
N(\mathbf{A}^\top)=C(\mathbf{A})^\perp.
$$

So each ambient space splits as an orthogonal direct sum:

$$
\mathbb{R}^n=R(\mathbf{A})\oplus N(\mathbf{A}),
\qquad
\mathbb{R}^m=C(\mathbf{A})\oplus N(\mathbf{A}^\top).
$$

This is the geometric core of the four-subspace picture. The matrix acts on the row-space component of an input and erases its null-space component. In the output space, the reachable directions are the column space and every unreachable direction is in the left null space.

## The Gram products

The matrices $\mathbf{A}^\top\mathbf{A}$ and $\mathbf{A}\mathbf{A}^\top$ are symmetric and preserve the relevant fundamental spaces:

$$
R(\mathbf{A}^\top\mathbf{A})=R(\mathbf{A}),
\qquad
C(\mathbf{A}\mathbf{A}^\top)=C(\mathbf{A}).
$$

The first equality follows from the null spaces. Clearly $N(\mathbf{A})\subseteq N(\mathbf{A}^\top\mathbf{A})$. Conversely, if $\mathbf{A}^\top\mathbf{A}\mathbf{x}=\mathbf{0}$, then

$$
\mathbf{x}^\top\mathbf{A}^\top\mathbf{A}\mathbf{x}
=\lVert\mathbf{A}\mathbf{x}\rVert_2^2=0,
$$

so $\mathbf{A}\mathbf{x}=\mathbf{0}$. Thus the null spaces are equal, and taking orthogonal complements gives equal row spaces. Applying the same argument to $\mathbf{A}^\top$ gives the column-space equality. It also proves the familiar rank identity

$$
\operatorname{rank}(\mathbf{A})
=\operatorname{rank}(\mathbf{A}^\top\mathbf{A})
=\operatorname{rank}(\mathbf{A}\mathbf{A}^\top).
$$

Because $\mathbf{A}^\top\mathbf{A}$ is symmetric, its row and column spaces coincide, both equal to $R(\mathbf{A})$. Likewise the row and column spaces of $\mathbf{A}\mathbf{A}^\top$ both equal $C(\mathbf{A})$. For a rectangular matrix, $C(\mathbf{A}^\top\mathbf{A})$ is therefore the row space of $\mathbf{A}$, not the column space of $\mathbf{A}$.

The entries of these products are pairwise inner products. In particular,

$$
(\mathbf{A}^\top\mathbf{A})_{ii}=\lVert\mathbf{A}_{:,i}\rVert_2^2
\quad\text{and}\quad
(\mathbf{A}\mathbf{A}^\top)_{ii}=\lVert\mathbf{A}_{i,:}\rVert_2^2.
$$

So the diagonal of $\mathbf{A}^\top\mathbf{A}$ contains squared column lengths, while the diagonal of $\mathbf{A}\mathbf{A}^\top$ contains squared row lengths.

## Solution sets

For a right-hand side $\mathbf{b}\in\mathbb{R}^m$, the **solution set** is

$$
\operatorname{Sol}(\mathbf{A},\mathbf{b})
=\{\mathbf{x}\in\mathbb{R}^n\mid\mathbf{A}\mathbf{x}=\mathbf{b}\}.
$$

It is nonempty exactly when $\mathbf{b}\in C(\mathbf{A})$. If $\mathbf{b}=\mathbf{0}$, it is the null space and therefore a subspace. If $\mathbf{b}\ne\mathbf{0}$ and a particular solution $\mathbf{x}_p$ exists, every solution is that point plus a null-space vector:

$$
\operatorname{Sol}(\mathbf{A},\mathbf{b})
=\mathbf{x}_p+N(\mathbf{A})
=\{\mathbf{x}_p+\mathbf{z}\mid\mathbf{z}\in N(\mathbf{A})\}.
$$

Indeed, $\mathbf{A}(\mathbf{x}_p+\mathbf{z})=\mathbf{b}$ for every $\mathbf{z}\in N(\mathbf{A})$. Conversely, if $\mathbf{x}$ is any solution, then $\mathbf{A}(\mathbf{x}-\mathbf{x}_p)=\mathbf{0}$, so $\mathbf{x}-\mathbf{x}_p\in N(\mathbf{A})$. A nonhomogeneous solution set is therefore an affine translate of the null space, not a subspace, since it does not generally contain the origin.

![A nonhomogeneous solution set is the null space shifted through one particular solution.|560](../../../assets/fundamental-subspaces/vector-shifting-null-space.png)

The nullity determines the shape of every consistent solution set. Nullity zero gives one point. Nullity one gives a line. Nullity two gives a plane, and higher nullity gives the corresponding higher-dimensional affine space.

![Solution sets with zero, one, and two free directions: a point, a line, and a plane.|700](../../../assets/fundamental-subspaces/vector-solution-space.png)

The inconsistent case is different. It does not occur because the null space is empty, since $\mathbf{0}$ is always in the null space. It occurs because $\mathbf{b}$ lies outside the column space, so no input reaches it.

## Computing all four at once

Gauss-Jordan elimination can expose all four spaces in one pass. Reduce

$$
[\mathbf{A}\mid\mathbf{I}_m]
\quad\longrightarrow\quad
[\mathbf{R}_0\mid\mathbf{M}],
\qquad
\mathbf{R}_0=\mathbf{M}\mathbf{A},
$$

where $\mathbf{M}$ is the invertible product of the elementary row-operation matrices. If $\mathbf{A}$ is square and invertible, $\mathbf{R}_0=\mathbf{I}$ and $\mathbf{M}=\mathbf{A}^{-1}$. For a general matrix of rank $r$, the same reduction gives:

- a basis of $C(\mathbf{A})$: the pivot columns of the original $\mathbf{A}$
- a basis of $R(\mathbf{A})$: the nonzero rows of $\mathbf{R}_0$
- a basis of $N(\mathbf{A})$: solve $\mathbf{R}_0\mathbf{x}=\mathbf{0}$, with one basis vector per free variable
- a basis of $N(\mathbf{A}^\top)$: the rows of $\mathbf{M}$ corresponding to the zero rows of $\mathbf{R}_0$

The dimensions line up as

$$
\begin{aligned}
\dim C(\mathbf{A}) &= r,
&\qquad \dim R(\mathbf{A}) &= r,\\
\dim N(\mathbf{A}) &= n-r,
&\qquad \dim N(\mathbf{A}^\top) &= m-r.
\end{aligned}
$$

![Gauss-Jordan elimination reveals bases for all four fundamental subspaces from the pivot columns, nonzero reduced rows, free variables, and elimination matrix.|760](../../../assets/fundamental-subspaces/vector-subspaces-calculation.png)

This is the full picture: the column space says what outputs are possible, the null space says which input differences are invisible, the row space contains the input directions the matrix can actually measure, and the left null space contains the output directions it can never reach.
