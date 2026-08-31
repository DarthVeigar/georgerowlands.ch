---
title: Linear equations
type: concept
created: 2026-07-17
updated: 2026-08-11
tags: [linear-algebra, math]
status: mature
sources: ["src:e9c29c5375"]
---

# Linear equations

Linear algebra begins with the simplest kind of equation, a **linear equation**. The name comes from the geometry of its solution set, which is a straight line in two dimensions, a flat plane in three, and a hyperplane in higher dimensions, i.e always a flat subset.

A linear equation in the variables $x_1, x_2, \dots, x_n$ is an equation in which every variable appears to the first power only: no squares or higher powers, no products of two variables, no variables trapped inside other functions. Every linear equation can be written in **standard form**,

$$
a_1x_1 + a_2x_2 + \cdots + a_nx_n = b,
$$

where the numbers $a_1, a_2, \dots, a_n$ are the **coefficients** of the variables and $b$ is the **constant term**. Moving everything to one side gives the equivalent **general form** with zero on the right, $a_1x_1 + a_2x_2 + \cdots + a_nx_n - b = 0$. The two are the same equation written two ways.

A **solution** of the equation is an assignment of numbers to the variables that makes the two sides equal, and the **solution set** is the collection of all solutions.

:::example Linear or not
- $3x + 2y = 7$ is linear.
- $x^2 + 2x + 1 = 0$ is not: $x$ is squared.
- $x_1x_2 = 4$ is not: two variables are multiplied together.
- $\sin x + y = 1$ is not: $x$ sits inside the sine.
- $x + 2y - 3z = 0$ is linear, in three variables.

The restriction is on the variables, not the coefficients. Those can be any numbers at all.
:::

## Visualizing equations

The name "linear" is really geometry, earned by what the solution sets look like.

### One variable

A linear equation in one variable, $ax = b$, has a single number as its solution, $x = b/a$ whenever $a \neq 0$. The solution set is one point on the number line.

For example, $3x=6$ selects the single coordinate $x=2$. A number line visualizes the whole solution set at once: the filled point is the only real number that makes the equation true.

![One equation in one unknown picks out a single point, and every other number on the line fails it. That is what a solution set of size one looks like.|620](../../../assets/linear-equations/one-variable-solution.webp)

### Two variables

With two variables, the solution set of $a_1x + a_2y = b$ (with $a_1, a_2$ not both zero) is a line in the plane, which is what the name commemorates. When $a_2 \neq 0$ we can solve for $y$:

$$
y = -\frac{a_1}{a_2}\,x + \frac{b}{a_2},
$$

which is the **slope-intercept form** $y = mx + c$ with slope $m = -a_1/a_2$ and $y$-intercept $c = b/a_2$. Every point of the line is a solution, so one equation in two unknowns already has infinitely many.

The graph exposes each part of this formula:

- A point $(x,y)$ belongs to the line exactly when its coordinates satisfy the equation.
- The **$y$-intercept** is where the line crosses the vertical axis. Setting $x=0$ gives $(0,b/a_2)$.
- The **$x$-intercept** is where the line crosses the horizontal axis. Setting $y=0$ gives $(b/a_1,0)$ when $a_1\ne0$.
- The **slope** measures vertical change per unit of horizontal change, $m=\Delta y/\Delta x$. A positive slope rises from left to right, a negative slope falls, and zero gives a horizontal line.

For example, $2x+y=4$ becomes $y=-2x+4$. Its graph crosses the $y$-axis at $(0,4)$ and the $x$-axis at $(2,0)$. Moving one unit right along the line moves two units down, so its slope is $-2/1=-2$.

![Every number in $y = -2x + 4$ is somewhere in the picture. The two intercepts are where the line meets each axis, and the step triangle is the slope: one across and two down.|460](../../../assets/linear-equations/reading-slope-and-intercepts.webp)

More generally, for $a_1x+a_2y=b$ with $a_2\ne0$,

$$
m=-\frac{a_1}{a_2},
\qquad
y\text{-intercept}=\frac{b}{a_2},
\qquad
x\text{-intercept}=\frac{b}{a_1}\quad(a_1\ne0).
$$

These formulas also explain coefficient changes. Holding $a_1$ and $a_2$ fixed while changing $b$ moves the line parallel to itself. Changing their ratio changes the slope. Multiplying the entire equation by the same nonzero number changes none of its solutions, so it leaves the graph unchanged.

Slope-intercept form cannot describe a vertical line, the case $a_2 = 0$, where the equation collapses to $x = b/a_1$. Standard form handles that case without complaint, which is one reason it is the right default.

### $n$ variables

When at least one coefficient is nonzero, the same equation in $\mathbb{R}^n$, the space of $n$-tuples of real numbers, has for its solution set a **hyperplane**: a perfectly flat subset of dimension $n - 1$, one below the ambient space. In $\mathbb{R}^3$ a hyperplane is an ordinary plane. The counting is intuitive: $n$ unknowns give $n$ degrees of freedom, and one genuine constraint removes exactly one of them. If every coefficient is zero, the equation instead has either every point as a solution when $b=0$, or no solution when $b\ne0$.

## Solving equations

One equation in one unknown, $ax = b$, already shows the three behaviours that will occupy the rest of this page. If $a \neq 0$ there is exactly one solution, $x = b/a$. If $a = 0$ the variable drops out and the equation becomes $0 = b$: when $b \neq 0$ no number works, so there are no solutions at all, and when $b = 0$ every number works, so there are infinitely many.

One equation in several unknowns can never pin all of them down. If some coefficient, say $a_1$, is nonzero, solve for its variable:

$$
x_1 = \frac{1}{a_1}\left(b - a_2x_2 - \cdots - a_nx_n\right).
$$

The remaining $n - 1$ variables may be chosen freely, and each choice determines $x_1$. This matches the geometry: the solution set is an $(n-1)$-dimensional hyperplane, so it has $n - 1$ directions of freedom. Pinning down $n$ unknowns takes more equations, which leads to systems.

## Systems of linear equations

A **system of linear equations** is a collection of $m$ linear equations in the same $n$ unknowns, all to be satisfied at once:

$$
\begin{aligned}
a_{11}x_1 + a_{12}x_2 + \cdots + a_{1n}x_n &= b_1 \\
a_{21}x_1 + a_{22}x_2 + \cdots + a_{2n}x_n &= b_2 \\
&\vdots \\
a_{m1}x_1 + a_{m2}x_2 + \cdots + a_{mn}x_n &= b_m
\end{aligned}
$$

Here $a_{ij}$ is the coefficient of the $j$-th variable $x_j$ in the $i$-th equation, and $b_i$ is the constant term of the $i$-th equation.

A solution of the system is a single assignment of numbers to $x_1, \dots, x_n$ that solves all $m$ equations simultaneously. Geometrically it is a point lying on every one of the $m$ hyperplanes at once: a point of their intersection.

For a two-variable system, draw one line per equation. The coordinates of a crossing can be read from the axes, but they count as a solution only because substituting them makes every equation true. In the system $x+y=4$ and $2x-y=2$, the lines cross at $(2,2)$. The dashed guides below read the two coordinates from the graph, and substitution checks them algebraically.

![A crossing counts as a solution only because its coordinates satisfy both equations, and the guides are how those coordinates are read back off the axes.|460](../../../assets/linear-equations/reading-system-solution.webp)

The system is a lot of notation for a simple idea, and it compresses beautifully. Stack the coefficients into the **coefficient matrix**

$$
\mathbf{A} =
\begin{bmatrix}
a_{11} & a_{12} & \cdots & a_{1n} \\
a_{21} & a_{22} & \cdots & a_{2n} \\
\vdots & \vdots & \ddots & \vdots \\
a_{m1} & a_{m2} & \cdots & a_{mn}
\end{bmatrix},
$$

collect the unknowns into the vector $\mathbf{x} = (x_1, \dots, x_n)$ in $\mathbb{R}^n$ and the constant terms into $\mathbf{b} = (b_1, \dots, b_m)$ in $\mathbb{R}^m$, and the whole system collapses into a single equation:

$$
\mathbf{A}\mathbf{x} = \mathbf{b}.
$$

This is the same information repackaged, two ways of writing one thing. [[vectors|Vectors]], [[matrices]], and [[matrix-multiplication|their product]] each get their own page. What matters here is that "solve the system" now means "find every $\mathbf{x}$ that $\mathbf{A}$ sends to $\mathbf{b}$".

### The three possible solution sets

Here is the payoff. Every system of linear equations falls into exactly one of three cases:

1. **No solution.** The equations contradict each other. Such a system is called **inconsistent**.
2. **Exactly one solution.** The equations together pin down every unknown.
3. **Infinitely many solutions.** The equations leave some freedom over.

A system with at least one solution is called **consistent**. What never happens is two solutions, or seven, or any finite count above one.

In the plane this is a fact about two lines, since each equation in two unknowns describes one. Two distinct lines either cross in a single point (one solution) or run parallel and never meet (no solution), and the only way to share more than one point is to be the same line twice (infinitely many).

![The three systems from the example beside this, drawn. Two distinct lines either cross once or never meet, and the only way to share more than one point is to be the same line written twice.|740](../../../assets/linear-equations/three-solution-cases.webp)

:::example One system per case
Intersecting lines: $x + y = 2$ and $x - y = 0$ meet only at $(1, 1)$, the one solution of the system.

Parallel lines: $x + y = 2$ and $x + y = 3$ have the same slope and different intercepts. Subtracting the first equation from the second yields $0 = 1$, so no point can satisfy both.

Coincident lines: $x + y = 2$ and $2x + 2y = 4$ are one line written twice, since the second equation is just the first doubled. Every point $(t, 2 - t)$ with $t$ a real number solves the system.
:::

The "no finite count above one" claim deserves a proof, and the proof shows that linearity is exactly what makes it true.

:::proof Two solutions force infinitely many
Suppose $u_1, \dots, u_n$ and $v_1, \dots, v_n$ are two different solutions of the system. For any real number $t$, set

$$
w_j = (1 - t)\,u_j + t\,v_j, \qquad j = 1, \dots, n.
$$

Check $w_1, \dots, w_n$ against equation $i$, using that both given solutions satisfy it:

$$
\sum_{j=1}^{n} a_{ij}w_j
= (1 - t)\sum_{j=1}^{n} a_{ij}u_j + t\sum_{j=1}^{n} a_{ij}v_j
= (1 - t)\,b_i + t\,b_i
= b_i.
$$

So $w$ solves every equation. As $t$ ranges over $\mathbb{R}$, these assignments trace out the entire line through the two supposed solutions, one solution per real number. All the work sits in the first equality, where the coefficients factor out of the sum and the sum splits in two. That is linearity, and it is the whole argument.
:::

Note what this does not say. It does not say every system has a solution, parallel lines exist. And it does not say how to find the solution when there is one. Finding solutions is the business of the rest of the track.

## Solving systems of linear equations

The two elementary methods rest on one idea: transform the system into a simpler one with the *same* solution set.

### Substitution

**Substitution** solves one equation for one variable and substitutes the resulting expression into the remaining equations, producing a smaller system.

:::example Substitution on two equations
Take the system

$$
\begin{aligned}
x + y &= 4 \\
2x - y &= 2
\end{aligned}
$$

The first equation gives $y = 4 - x$. Substituting into the second,

$$
2x - (4 - x) = 2
\quad\Longrightarrow\quad
3x = 6
\quad\Longrightarrow\quad
x = 2,
$$

and $y = 4 - x = 2$. Check: $2 + 2 = 4$ and $2(2) - 2 = 2$, so both equations hold.
:::

### Elimination

**Elimination** (also called the addition/subtraction method) adds a multiple of one equation to another so that a variable disappears. The move is legitimate because it is reversible: adding the second equation to the first keeps every old solution, and subtracting it back keeps every new one, so the solution set is exactly preserved.

:::example Elimination on the same system
Add the two equations of the system above, and $y$ drops out:

$$
(x + y) + (2x - y) = 4 + 2
\quad\Longrightarrow\quad
3x = 6
\quad\Longrightarrow\quad
x = 2,
$$

then read $y$ off the first equation: $y = 4 - 2 = 2$. Same answer, shorter path.
:::

Both methods are comfortable on two or three unknowns, and both degenerate into error-prone bookkeeping beyond that. [[gaussian-elimination|Gaussian elimination]] is exactly these moves organized into an algorithm: it eliminates variables in a fixed order using only operations that preserve the solution set, it always terminates, and along the way it reveals which of the three cases the system is in.
