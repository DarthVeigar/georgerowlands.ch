---
title: Vectors
type: concept
created: 2026-07-17
updated: 2026-08-11
tags: [linear-algebra, math]
status: mature
sources: ["src:3335e81c5c"]
---

# Vectors

Linear algebra has to start somewhere, and the choice is genuinely awkward: vectors can be seen as a special case of [[matrices]], but a matrix can equally be seen as a collection of vectors. The usual order wins because vectors are the ones you can draw.

What a vector *is* depends on who you ask. In computer science a vector is just a list of numbers, a 1D array or $n$-tuple such as `[1, 2, 4]`. The entries of that list are called the **components** of the vector. In mathematics a vector can be pictured as an arrow in space with a starting point and an ending point, the **tail** and the **head**. The vector defined by two coordinate points $A = (2,1)$ and $B = (4,5)$ is written $\overrightarrow{AB}$, the vector that says how to get from $A$ to $B$. Most often the tail sits at the origin, $(0,0)$ in 2D or $(0,0,0)$ in 3D, in which case the vector is in **standard position** and its components are exactly the coordinates of its head. Crucially, the vector does not care where it starts: only its direction and length matter, so the same vector can be placed anywhere in space.

![The accented vector is in standard position, where its head lands on the very coordinates that name it. The two grey copies are the same vector: a vector is a movement, and a movement does not remember where it was made.|520](../../../assets/vectors/vector-position.webp)

Vectors are easy to visualize in 2D and 3D and extend to any number of dimensions. If all vectors share the same starting point, each is uniquely determined by its ending point, which is the same information as its direction and its length, also called its **magnitude**. Read as movement rather than position, a vector needs no fixed location at all.

That reading matches physics, where vectors represent quantities with both magnitude and direction: velocity, force, acceleration. A force vector says how hard and in which direction something is pushed, and it can be applied at any point.

![Length is how much and heading is which way, which is the whole of what a vector carries. Velocity and acceleration point the same way here because the car is speeding up along its own direction.|480](../../../assets/vectors/vector-physics.webp)

We write vectors as **column vectors**, their components stacked vertically, in bold lowercase. The vector with all components zero is the **zero vector** $\mathbf{0}$.

:::example A vector and the zero vector
A vector $\mathbf{v}$ in 2D space with coordinates $(3, 4)$ is written

$$
\mathbf{v} = \begin{bmatrix} 3 \\ 4 \end{bmatrix}
$$

The vector from the point $A = (0, 0)$ to the point $B = (3, 4)$ is

$$
\overrightarrow{AB} = \begin{bmatrix} 3 - 0 \\ 4 - 0 \end{bmatrix} = \begin{bmatrix} 3 \\ 4 \end{bmatrix} = \mathbf{v}
$$

so the movement from $A$ to $B$ *is* the vector $\mathbf{v}$. The zero vector in 2D is

$$
\mathbf{0} = \begin{bmatrix} 0 \\ 0 \end{bmatrix}
$$
:::

## Vector addition

Two vectors are added component by component, so they must have the same number of components (this is exactly matrix addition, see [[matrices]]). For $\mathbf{x}, \mathbf{y} \in \mathbb{R}^n$:

$$
\begin{bmatrix} x_1 \\ x_2 \\ \vdots \\ x_n \end{bmatrix} + \begin{bmatrix} y_1 \\ y_2 \\ \vdots \\ y_n \end{bmatrix} = \begin{bmatrix} x_1 + y_1 \\ x_2 + y_2 \\ \vdots \\ x_n + y_n \end{bmatrix}
$$

:::example
$$
\begin{bmatrix} 1 \\ 2 \\ 3 \end{bmatrix} + \begin{bmatrix} 4 \\ 5 \\ 6 \end{bmatrix} = \begin{bmatrix} 1 + 4 \\ 2 + 5 \\ 3 + 6 \end{bmatrix} = \begin{bmatrix} 5 \\ 7 \\ 9 \end{bmatrix}
$$
:::

Geometrically, adding two vectors means chaining the two movements: first move along the first vector, then along the second, which means placing the tail of the second at the head of the first. The sum runs from the tail of the first to the head of the second. The order of the two legs can be swapped, and the two orders form a parallelogram with the same diagonal, which is the geometric proof that vector addition is **commutative**: $\mathbf{x} + \mathbf{y} = \mathbf{y} + \mathbf{x}$.

![Chaining the two movements in either order lands in the same place, so the two routes close a parallelogram and the sum is its diagonal. That is commutativity drawn rather than asserted.|440](../../../assets/vectors/vector-addition.webp)

The same chaining works for many vectors, and addition is also **associative**:

$$
\mathbf{a} + \mathbf{b} + \mathbf{c} = (\mathbf{a} + \mathbf{b}) + \mathbf{c} = \mathbf{a} + (\mathbf{b} + \mathbf{c})
$$

Visually, every grouping and every order gives a different route to the same endpoint. The number of routes is the number of ways to order the vectors, which for $n$ vectors is $n!$.

![Every route at once. The faint scaffold's corners are the eight running totals and its edges the single steps between them, so each of the six orders of $\mathbf{a}$, $\mathbf{b}$ and $\mathbf{c}$ is one way of walking from the origin to the opposite corner. Six is $3!$, and all six finish in the same place.|500](../../../assets/vectors/vector-addition-associative.webp)

## Scalar multiplication

A vector is multiplied by a **scalar** (an ordinary number) by multiplying each component, as with a matrix:

$$
s\,\mathbf{x} = s \begin{bmatrix} x_1 \\ x_2 \\ \vdots \\ x_n \end{bmatrix} = \begin{bmatrix} s x_1 \\ s x_2 \\ \vdots \\ s x_n \end{bmatrix}
$$

:::example
$$
2 \begin{bmatrix} 1 \\ 2 \\ 3 \end{bmatrix} = \begin{bmatrix} 2 \cdot 1 \\ 2 \cdot 2 \\ 2 \cdot 3 \end{bmatrix} = \begin{bmatrix} 2 \\ 4 \\ 6 \end{bmatrix}
$$
:::

Geometrically, scalar multiplication stretches or shrinks the vector by the scalar, which is why the operation is also called **scaling** and the number a scalar. A negative scalar additionally flips the vector around, so it points in the opposite direction.

![Scaling changes the length, and a negative scalar turns the vector around as well. Every multiple lands on one line through the origin, which is the line a single vector spans.|480](../../../assets/vectors/vector-scalar-multiplication.webp)

Multiplying by the scalar $0$ shrinks the vector all the way to a point, the zero vector:

$$
0\,\mathbf{x} = \begin{bmatrix} 0 \cdot x_1 \\ 0 \cdot x_2 \\ \vdots \\ 0 \cdot x_n \end{bmatrix} = \mathbf{0}
$$

## Subtraction

Subtracting two vectors is adding the first to the negative of the second, that is multiplying the second by $-1$:

$$
\mathbf{x} - \mathbf{y} = \mathbf{x} + (-\mathbf{y})
$$

:::example
$$
\begin{bmatrix} 1 \\ 2 \\ 3 \end{bmatrix} - \begin{bmatrix} 4 \\ 5 \\ 6 \end{bmatrix} = \begin{bmatrix} 1 \\ 2 \\ 3 \end{bmatrix} + \begin{bmatrix} -4 \\ -5 \\ -6 \end{bmatrix} = \begin{bmatrix} 1 + (-4) \\ 2 + (-5) \\ 3 + (-6) \end{bmatrix} = \begin{bmatrix} -3 \\ -3 \\ -3 \end{bmatrix}
$$
:::

Geometrically there are two useful readings. The first follows the definition: flip the second vector and chain it onto the first.

![Subtraction by its definition, with the second vector flipped and chained onto the first. This is $\mathbf{x} + (-\mathbf{y})$ drawn exactly as it is written.|440](../../../assets/vectors/vector-subtraction.webp)

The second places both tails at the same point: then $\mathbf{x} - \mathbf{y}$ is the vector from the head of $\mathbf{y}$ to the head of $\mathbf{x}$. This reading shows that subtraction is **not commutative**: swapping the order flips the result, exactly as with numbers, where $1 - 2 = -1$ but $2 - 1 = 1$.

Which of the two heads the arrow points at is the part that is easy to get backwards, and one rule settles it: **the difference points at whichever vector is written first**. The reason is that

$$
\mathbf{y} + (\mathbf{x} - \mathbf{y}) = \mathbf{x}
$$

so walking $\mathbf{y}$ and then the difference must arrive at $\mathbf{x}$, which leaves the difference no choice but to end there. It is the same rule as $\overrightarrow{AB} = B - A$ from the top of this page, ends minus starts: the vector from one point to another is the destination minus the origin, so the one being subtracted is the one you leave.

![The same two vectors twice, and the only difference between the panels is which way the arrow runs. It points at whichever vector is written first, because that is the one it arrives at.|640](../../../assets/vectors/vector-subtraction-geometric.webp)

## Linear combinations

Combining addition and scalar multiplication gives the single most important operation on vectors. Given two vectors $\mathbf{x}, \mathbf{y} \in \mathbb{R}^m$ and two scalars $s, t \in \mathbb{R}$, the vector

$$
\mathbf{z} = s\mathbf{x} + t\mathbf{y} = s\begin{bmatrix} x_1 \\ x_2 \\ \vdots \\ x_m \end{bmatrix} + t\begin{bmatrix} y_1 \\ y_2 \\ \vdots \\ y_m \end{bmatrix} = \begin{bmatrix} sx_1 + ty_1 \\ sx_2 + ty_2 \\ \vdots \\ sx_m + ty_m \end{bmatrix}
$$

is called a **linear combination** of $\mathbf{x}$ and $\mathbf{y}$. The same construction works for any number of vectors. Given vectors $\mathbf{v}_1, \mathbf{v}_2, \dots, \mathbf{v}_n \in \mathbb{R}^m$ and scalars $s_1, s_2, \dots, s_n \in \mathbb{R}$:

$$
\mathbf{z} = s_1\begin{bmatrix} v_{11} \\ v_{12} \\ \vdots \\ v_{1m} \end{bmatrix} + s_2\begin{bmatrix} v_{21} \\ v_{22} \\ \vdots \\ v_{2m} \end{bmatrix} + \dots + s_n\begin{bmatrix} v_{n1} \\ v_{n2} \\ \vdots \\ v_{nm} \end{bmatrix} = s_1\mathbf{v}_1 + s_2\mathbf{v}_2 + \dots + s_n\mathbf{v}_n = \sum_{i=1}^n s_i\mathbf{v}_i
$$

The scalars $s_1, s_2, \dots, s_n$ are often called **weights**, since they control how much each vector contributes to the result. Linear combinations are literally the basis (you will get this joke later on) of linear algebra: linear independence, vector spaces and linear transformations are all built on top of them.

:::example
Given

$$
\mathbf{v} = \begin{bmatrix} 2 \\ 3 \end{bmatrix} \quad \text{and} \quad \mathbf{w} = \begin{bmatrix} 3 \\ -1 \end{bmatrix}
$$

the combination with weights $2$ and $-1$ is

$$
2\mathbf{v} + (-1)\mathbf{w} = 2\begin{bmatrix} 2 \\ 3 \end{bmatrix} + (-1)\begin{bmatrix} 3 \\ -1 \end{bmatrix} = \begin{bmatrix} 4 \\ 6 \end{bmatrix} + \begin{bmatrix} -3 \\ 1 \end{bmatrix} = \begin{bmatrix} 1 \\ 7 \end{bmatrix}
$$
:::

:::example All vectors are linear combinations
Every vector in the plane can be written as a linear combination of other vectors. The simplest choice of building blocks is

$$
\mathbf{e}_1 = \begin{bmatrix} 1 \\ 0 \end{bmatrix} \quad \text{and} \quad \mathbf{e}_2 = \begin{bmatrix} 0 \\ 1 \end{bmatrix}
$$

Thinking of these as the x and y axes, any point in 2D space is given by its coordinates, that is by the linear combination $u_1\mathbf{e}_1 + u_2\mathbf{e}_2$. This pair is known as the standard basis vectors and is revisited later in this track. They are not the only workable choice though. Take instead

$$
\mathbf{v} = \begin{bmatrix} 2 \\ 3 \end{bmatrix} \quad \text{and} \quad \mathbf{w} = \begin{bmatrix} 3 \\ -1 \end{bmatrix}
$$

To show that any vector $\mathbf{u} \in \mathbb{R}^2$ can be built from these, set up the system $\mu\mathbf{v} + \lambda\mathbf{w} = \mathbf{u}$ and check that it always has a solution:

$$
\mu\begin{bmatrix} 2 \\ 3 \end{bmatrix} + \lambda\begin{bmatrix} 3 \\ -1 \end{bmatrix} = \begin{bmatrix} u_1 \\ u_2 \end{bmatrix} \quad \Longleftrightarrow \quad \begin{cases} 2\mu + 3\lambda = u_1 \\ 3\mu - \lambda = u_2 \end{cases}
$$

Eliminate $\lambda$ by multiplying the second equation by $3$ and adding it to the first:

$$
\begin{aligned}
(2\mu + 3\lambda) + 3(3\mu - \lambda) &= u_1 + 3u_2 \\
2\mu + 3\lambda + 9\mu - 3\lambda &= u_1 + 3u_2 \\
11\mu &= u_1 + 3u_2 \\
\mu &= \frac{u_1 + 3u_2}{11}
\end{aligned}
$$

Substituting $\mu$ back into the second equation gives $\lambda$:

$$
\begin{aligned}
3\left(\frac{u_1 + 3u_2}{11}\right) - \lambda &= u_2 \\
\lambda &= \frac{3u_1 + 9u_2}{11} - u_2 \\
\lambda &= \frac{3u_1 - 2u_2}{11}
\end{aligned}
$$

So there is an explicit formula for the weights that produce any $\mathbf{u}$. For example, to construct $\mathbf{u} = \begin{bmatrix} 11 \\ 11 \end{bmatrix}$:

$$
\mu = \frac{11 + 3 \cdot 11}{11} = \frac{44}{11} = 4 \quad \text{and} \quad \lambda = \frac{3 \cdot 11 - 2 \cdot 11}{11} = \frac{11}{11} = 1
$$

and indeed

$$
4\mathbf{v} + 1\mathbf{w} = 4\begin{bmatrix} 2 \\ 3 \end{bmatrix} + 1\begin{bmatrix} 3 \\ -1 \end{bmatrix} = \begin{bmatrix} 8 \\ 12 \end{bmatrix} + \begin{bmatrix} 3 \\ -1 \end{bmatrix} = \begin{bmatrix} 11 \\ 11 \end{bmatrix}
$$

Geometrically, $\mathbf{v}$ and $\mathbf{w}$ act as the axes of a skewed coordinate system: any point in the plane is reached by walking some distance along $\mathbf{v}$ and then some distance along $\mathbf{w}$. Drawing shifted copies of both axes so that they cross at $\mathbf{u}$ shows exactly where the walk switches from one axis to the other. This is the **column picture** of the system, where the two vectors span the plane and the weights say how far to move along each.

![The two vectors act as a skewed pair of axes, and reaching $\mathbf{u}$ means going twice along $\mathbf{v}$ and then once back along $\mathbf{w}$. The dashed copies of both directions are where the walk changes from one axis to the other.|520](../../../assets/vectors/vector-column-picture.webp)

The **row picture** looks at the same system from the other side. Each equation defines a line in the $\mu$-$\lambda$ plane, and the solution is the point where the two lines intersect. The two pictures describe the same system in different coordinates: in the row picture the unknown weights themselves are the coordinates.

![The same system with the weights themselves as the coordinates. Each equation is a line in the $\mu$-$\lambda$ plane, and the pair of weights that solves both is where the two lines cross.|480](../../../assets/vectors/vector-row-picture.webp)
:::

:::example The general case
Instead of two specific vectors, consider arbitrary $\mathbf{v}, \mathbf{w} \in \mathbb{R}^2$ and ask when the system

$$
\begin{cases} \mu v_1 + \lambda w_1 = u_1 \\ \mu v_2 + \lambda w_2 = u_2 \end{cases}
$$

can be solved for any target $\mathbf{u}$. Assume $\mathbf{v} \neq \mathbf{0}$, since otherwise the system is only solvable when $\mathbf{u}$ is a multiple of $\mathbf{w}$, and the pair spans nothing more than a line.

Solve the first equation for $\mu$, which is valid as long as $v_1 \neq 0$ (if $v_1 = 0$, use the second equation instead, since at least one component of $\mathbf{v}$ is nonzero):

$$
\mu = \frac{u_1 - \lambda w_1}{v_1}
$$

Substitute this into the second equation and solve for $\lambda$:

$$
\begin{aligned}
v_2\left(\frac{u_1 - \lambda w_1}{v_1}\right) + \lambda w_2 &= u_2 \\
\frac{v_2 u_1}{v_1} - \frac{v_2 w_1}{v_1}\lambda + \lambda w_2 &= u_2 \\
\lambda\left(w_2 - \frac{v_2 w_1}{v_1}\right) &= u_2 - \frac{v_2 u_1}{v_1} \\
\lambda &= \frac{u_2 - \frac{v_2 u_1}{v_1}}{w_2 - \frac{v_2 w_1}{v_1}}
\end{aligned}
$$

This works whenever the denominator is nonzero, so the interesting question is when the denominator vanishes:

$$
w_2 - \frac{v_2 w_1}{v_1} = 0 \quad \Longleftrightarrow \quad v_1 w_2 - v_2 w_1 = 0
$$

In the branch considered here $v_1\ne0$, so set $k=w_1/v_1$. The equation $v_1w_2=v_2w_1$ then gives $w_2=kv_2$, hence $\mathbf{w}=k\mathbf{v}$. This determinant form avoids dividing by $v_2$, which may be zero. The two vectors are multiples of each other, which is exactly what it means for them to be linearly dependent.

So two vectors in the plane generate every vector in the plane precisely when they are not multiples of each other. Dependent pairs fail. With

$$
\mathbf{v} = \begin{bmatrix} 2 \\ 3 \end{bmatrix} \quad \text{and} \quad \mathbf{w} = \begin{bmatrix} 4 \\ 6 \end{bmatrix}
$$

the second vector is just $\mathbf{w} = 2\mathbf{v}$, so every combination $s\mathbf{v} + t\mathbf{w} = (s + 2t)\mathbf{v}$ lands on the single line through $\mathbf{v}$. One vector alone can never fill the plane for the same reason. To fill the whole space, the vectors must form a basis for it.
:::

### Special combinations

Restricting the weights produces a family of useful special cases:

- **Linear combination**: the general case above, where the weights can be any real numbers, $s_1, s_2, \dots, s_n \in \mathbb{R}$.
- **Affine combination**: the weights sum to one, $\sum_{i=1}^n s_i = 1$. Affine combinations of two vectors trace out the line through their tips, because the combination can be rewritten as

  $$
  s_1\mathbf{v}_1 + s_2\mathbf{v}_2 = s_1\mathbf{v}_1 + (1 - s_1)\mathbf{v}_2 = \mathbf{v}_2 + s_1(\mathbf{v}_1 - \mathbf{v}_2)
  $$

  which starts at $\mathbf{v}_2$ and moves along the direction $\mathbf{v}_1 - \mathbf{v}_2$.
- **Conic combination**: the weights are non-negative, $s_1, s_2, \dots, s_n \geq 0$. These fill the cone generated by the vectors, the region reachable without ever reversing direction.
- **Convex combination**: both restrictions at once, $s_i \geq 0$ and $\sum_{i=1}^n s_i = 1$. These fill the **convex hull** of the vectors, the smallest convex set containing them. For two vectors this is exactly the line segment between their tips.

![Each restriction on the weights cuts the reachable set down. Free weights reach the whole plane, weights summing to one reach a line, weights kept non-negative reach the wedge between the two vectors, and both restrictions at once leave only the segment between their tips.|560](../../../assets/vectors/vector-combination-types.webp)

## Linear independence

Two vectors are **linearly independent** if neither can be written as a scalar multiple of the other. As is often the case, the negative property is the easier one to define and check. Two vectors $\mathbf{a}$ and $\mathbf{b}$ are **linearly dependent** if one is a scalar multiple of the other. When $\mathbf{b}\ne\mathbf{0}$, this can be written as: there exists a scalar $c \in \mathbb{R}$ such that

$$
\mathbf{a} = c\mathbf{b}
$$

which can also be written as

$$
\mathbf{a} - c\mathbf{b} = \mathbf{0}
$$

If $\mathbf{b}=\mathbf{0}$, the pair is still dependent because $\mathbf{b}=0\mathbf{a}$. Geometrically, dependence says the two vectors are **collinear**: they lie on the same line through the origin. For two nonzero vectors, independence is equivalently $\mathbf{a}-c\mathbf{b}\ne\mathbf{0}$ for every $c\in\mathbb{R}$.

![Dependence is collinearity, and in two dimensions that is the whole of it. The independent pair opens an angle and between them reaches the plane, while the dependent pair lies along one line and every combination of the two stays on it.|560](../../../assets/vectors/vector-linear-dependence-2d.webp)

:::example
The vectors

$$
\mathbf{a} = \begin{bmatrix} 1 \\ 2 \\ 3 \end{bmatrix} \quad \text{and} \quad \mathbf{b} = \begin{bmatrix} 2 \\ 4 \\ 6 \end{bmatrix}
$$

are linearly dependent because $\mathbf{b} = 2\mathbf{a}$. In contrast,

$$
\mathbf{a} = \begin{bmatrix} 1 \\ 2 \\ 3 \end{bmatrix} \quad \text{and} \quad \mathbf{b} = \begin{bmatrix} 2 \\ 3 \\ 4 \end{bmatrix}
$$

are linearly independent, since no scalar multiple of $\mathbf{b}$ can equal $\mathbf{a}$: the ratios $2/1$, $3/2$ and $4/3$ would all have to be the same number.
:::

The idea extends from pairs to sets. A set of vectors $\{\mathbf{v}_1, \mathbf{v}_2, \dots, \mathbf{v}_n\}$ is **linearly dependent** if any of the following equivalent conditions holds:

- some vector in the set can be written as a linear combination of the others
- some vector can be written as a linear combination of the vectors listed before it
- there is a non-trivial combination that gives the zero vector, that is scalars $c_1, c_2, \dots, c_n$, not all zero, with $c_1\mathbf{v}_1 + c_2\mathbf{v}_2 + \dots + c_n\mathbf{v}_n = \mathbf{0}$

The three conditions are the same statement at different levels of detail. If the third holds with $c_i \neq 0$, solving the equation for $\mathbf{v}_i$ writes it as a combination of the others, which is the first condition, and choosing the last nonzero coefficient does the same using only earlier vectors, which is the second. Conversely, if some vector is a combination of the others, moving it to the other side of the equation produces a non-trivial combination equal to zero.

The formal definition is usually stated in the third form. The set is linearly dependent when

$$
c_1\mathbf{v}_1 + c_2\mathbf{v}_2 + \dots + c_n\mathbf{v}_n = \mathbf{0}
$$

has a solution beyond the trivial one $c_1 = c_2 = \dots = c_n = 0$, and **linearly independent** when the trivial solution is the only one.

An immediate consequence: any set containing the zero vector is dependent, and the set $\{\mathbf{0}\}$ on its own is too, because $c\mathbf{0} = \mathbf{0}$ holds with the non-trivial weight $c = 1$.

Linear combinations raise two questions that the rest of this track picks up. Asking which vectors a given set can generate leads to span, bases and dimension, developed in [[vector-spaces]]. Asking how vectors relate geometrically, in terms of lengths and angles, leads to the dot product, developed in [[inner-product]].
