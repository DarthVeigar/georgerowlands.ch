---
title: Convex Optimization
type: concept
created: 2026-08-28
updated: 2026-08-28
tags: [math, optimization, theory]
status: draft
sources: ["src:4b6cf2f925"]
---

# Convex Optimization

Optimization is the search for the best element of a set of candidates. Training a model is an optimization problem, where the candidates are parameter vectors and the objective is a loss to minimise or a likelihood to maximise. The two directions are the same problem, since maximising $f$ is minimising $-f$.

General optimization is hard, because a landscape with many local optima gives no way to tell a good solution from the best one. **Convex optimization** is the class where that difficulty disappears: any local minimum is global, so a solver that stops improving has finished. Ridge regression, Lasso and support vector machines are all convex problems, which is why they can be solved exactly rather than approximately.

## Optimization problems

An **unconstrained** problem minimises $f: \mathbb{R}^d \to \mathbb{R}$ over everything:

$$
\min_{\mathbf{w} \in \mathbb{R}^d} f(\mathbf{w})
$$

Usually not every $\mathbf{w}$ is admissible. Weights may need a bounded norm, or probabilities may need to sum to one. A **constrained** problem adds those requirements as equations and inequalities. For functions $f, g_1, \dots, g_m, h_1, \dots, h_n$ from $\mathbb{R}^d$ to $\mathbb{R}$:

$$
\begin{align*}
\min_{\mathbf{w} \in \mathbb{R}^d} \quad & f(\mathbf{w}) \\
\text{subject to} \quad & g_i(\mathbf{w}) = 0, \quad i \leq m \\
& h_j(\mathbf{w}) \leq 0, \quad j \leq n
\end{align*}
$$

Here $f$ is the **objective** (or cost) function, the $g_i(\mathbf{w}) = 0$ are **equality constraints**, and the $h_j(\mathbf{w}) \leq 0$ are **inequality constraints**. Together they carve out the **feasible region**.

A point satisfying every constraint is a **feasible solution**, and a feasible $\mathbf{w}^*$ is **optimal** when $f(\mathbf{w}^*) \leq f(\mathbf{w}')$ for every other feasible $\mathbf{w}'$.

![An objective function's contours over a feasible region cut out by the constraints, with the optimum sitting where the lowest reachable contour touches that region.](../../../assets/convex-optimization/feasible-region.jpg)

## Convex sets and functions

A set $C \subseteq \mathbb{R}^d$ is **convex** when the segment joining any two of its points stays inside it: for all $\mathbf{x}, \mathbf{y} \in C$ and $\theta \in [0,1]$,

$$
\theta\mathbf{x} + (1-\theta)\mathbf{y} \in C
$$

Hyperplanes, half-spaces, balls, and intersections of convex sets are all convex.

![A set where every chord between two of its points stays inside, beside one where a chord leaves the set through a dent in its boundary.](../../../assets/convex-optimization/convex-set.png)

A function $f: \mathbb{R}^d \to \mathbb{R}$ is **convex** when its domain is a convex set and for all $\mathbf{x}, \mathbf{y}$ in it and $\theta \in [0,1]$:

$$
f(\theta\mathbf{x} + (1-\theta)\mathbf{y}) \leq \theta f(\mathbf{x}) + (1-\theta)f(\mathbf{y})
$$

which is the [[convexity|one-dimensional definition]] with vectors in place of numbers, and says the same thing: the graph never rises above its chords.

![A graph lying below the chord joining two of its points, beside one that rises above the chord somewhere between them.](../../../assets/convex-optimization/convex-function.png)

For a twice-differentiable $f$ there is a matrix test. $f$ is convex if and only if its Hessian is [[matrix-definiteness|positive semidefinite]] everywhere, which in one dimension is the [[convexity#derivative-tests|second derivative being non-negative]].

The closure properties used to build convex objectives:

- sums of convex functions are convex,
- a convex function times a positive scalar is convex,
- the pointwise **maximum** of convex functions is convex,
- linear and affine functions are both convex and concave.

A constrained problem is a **convex optimization problem** when

1. the objective $f$ is convex,
2. the equality constraints $g_i$ are affine, of the form $g_i(\mathbf{w}) = \mathbf{a}_i^\top \mathbf{w} - b_i$,
3. the inequality constraints $h_j$ are convex,
4. the feasible set is convex.

Affine equality constraints are required rather than merely convex ones because $g(\mathbf{w}) = 0$ for a non-affine convex $g$ generally cuts out a curved, non-convex set.

The property that makes all this worthwhile: **any local minimum is a global minimum**. From a local minimum, every feasible direction leads uphill or stays level, and convexity propagates that outward across the whole feasible region rather than only across a neighbourhood.

:::example The drone problem
A drone hovers at a fixed $(x_0, y_0, z_0)$. A person stands on a flat circular disk of radius $r$ centred at the origin in the plane $z = 0$, and wants to get as close to the drone as possible without leaving the disk.

Minimising squared distance rather than distance keeps the objective smooth and changes nothing about where the minimum is:

$$
\begin{align*}
\min_{(x,y,z) \in \mathbb{R}^3} \quad & \lVert(x,y,z) - (x_0,y_0,z_0)\rVert^2 \\
\text{subject to} \quad & z = 0 \\
& x^2 + y^2 \leq r^2
\end{align*}
$$

so the three functions are

- $f(x,y,z) = \lVert(x,y,z)-(x_0,y_0,z_0)\rVert^2$, the squared distance,
- $g(x,y,z) = z$, forcing the person onto the plane,
- $h(x,y,z) = x^2 + y^2 - r^2$, keeping them inside the disk.

It is convex: the squared distance is convex, $g$ is affine, and $h$ is convex with the disk as its sublevel set.

The gradients drive everything below:

$$
\begin{align*}
\nabla f(x,y,z) &= 2(x-x_0,\ y-y_0,\ z-z_0) \\
\nabla g(x,y,z) &= (0,0,1) \\
\nabla h(x,y,z) &= (2x, 2y, 0)
\end{align*}
$$

$\nabla g$ points straight up, perpendicular to the plane, because the only way to increase $z$ is to leave the plane. $\nabla h$ points radially outward and lies in the plane, so on the rim it is perpendicular to the edge.

![A person confined to a circular disk reaching towards a drone hovering above, with the closest reachable point depending on whether the drone is over the disk's interior or beyond its rim.](../../../assets/convex-optimization/drone.jpg)
:::

## Necessary conditions for optimality

Unconstrained, a minimum requires $\nabla f(\mathbf{w}^*) = 0$, since a non-zero gradient offers the descent direction $-\nabla f$.

Constrained, that fails: the gradient may be non-zero at the optimum, with the constraints preventing the descent. What holds instead is that **the objective's gradient must be a combination of the gradients of the active constraints**, so that every remaining descent direction is blocked. The drone example shows all three cases.

**The drone is on the disk.** If $z_0 = 0$ and $x_0^2 + y_0^2 \leq r^2$, the person reaches it exactly at $\mathbf{w}^* = (x_0,y_0,0)$, where $f = 0$ and $\nabla f = 0$. No constraint is doing any work.

**The drone is above the disk's interior.** If $z_0 \neq 0$ but $x_0^2 + y_0^2 < r^2$, the best position is directly underneath, at $(x_0,y_0,0)$. The plane constraint is **active** and the disk constraint is not.

Movement is confined to directions tangent to the plane. If $\nabla f$ had any component along such a direction, moving that way would reduce $f$, so it has none, which means $\nabla f$ is perpendicular to the plane and therefore parallel to $\nabla g$:

$$
\nabla f(\mathbf{w}^*) + \lambda \nabla g(\mathbf{w}^*) = 0
$$

for a scalar $\lambda$, the **Lagrange multiplier**. Its sign is unrestricted, because an equality constraint blocks movement in both directions.

The multiplier has a reading as a **shadow price**. Relaxing the constraint from $g(\mathbf{w}) = 0$ to $g(\mathbf{w}) = \varepsilon$ changes the optimal value to approximately

$$
f(\mathbf{w}^*) - \lambda\varepsilon
$$

so a large $|\lambda|$ marks an expensive constraint whose relaxation would buy a lot, and $\lambda = 0$ marks one that is not binding at all.

**The drone is beyond the rim.** If $x_0^2 + y_0^2 > r^2$, the optimum lies on the rim, where the segment from the origin to the drone's shadow crosses it. Both constraints are active, and movement is confined to the circle. Blocking every tangent direction now needs both gradients:

$$
\nabla f(\mathbf{w}^*) + \lambda\nabla g(\mathbf{w}^*) + \alpha\nabla h(\mathbf{w}^*) = 0
$$

Here the sign of $\alpha$ is not free: it must satisfy $\alpha \geq 0$. The reason is that $\nabla h$ points outward, out of the feasible region. The descent direction $-\nabla f$ must point inward or along the boundary, never outward, since outward is where the person is not allowed to go, and that one-sidedness is what pins the sign.

### Complementary slackness

An inequality constraint is either binding or irrelevant, and the multiplier records which.

- $h_j(\mathbf{w}^*) < 0$, **inactive** with slack. The optimum sits strictly inside this constraint, small movements in any direction stay feasible with respect to it, so it is not limiting anything and $\alpha_j = 0$.
- $h_j(\mathbf{w}^*) = 0$, **active** or binding. The optimum sits on this boundary, movement outward is forbidden, the constraint is doing work, and $\alpha_j \geq 0$ may be non-zero.

Both cases are captured in one equation:

$$
\alpha_j h_j(\mathbf{w}^*) = 0
$$

If $\alpha_j > 0$ then $h_j(\mathbf{w}^*)$ must vanish, and if $h_j(\mathbf{w}^*) < 0$ then $\alpha_j$ must. They are complementary in that at most one of the pair is ever non-zero.

## The method of Lagrange multipliers

Lagrange's idea is to fold the constraints into the objective, turning a constrained problem into an unconstrained one in more variables. The **Lagrangian** is

$$
\mathcal{L}(\lambda, \alpha, \mathbf{w}) = f(\mathbf{w}) + \sum_{i=1}^{m} \lambda_i g_i(\mathbf{w}) + \sum_{j=1}^{n} \alpha_j h_j(\mathbf{w})
$$

with $\lambda \in \mathbb{R}^m$ the multipliers for the equality constraints and $\alpha \in \mathbb{R}^n$ those for the inequality constraints. On this page and on [[lagrangian-duality]], $\mathcal{L}$ denotes the Lagrangian rather than a likelihood, following the universal convention for it.

Each constraint enters weighted by its multiplier, and the multiplier measures what that constraint costs at the optimum.

### KKT conditions

The **Karush-Kuhn-Tucker conditions**, also called the first-order necessary conditions, collect everything derived above. If $\mathbf{w}^*$ is optimal for a convex problem, there are multipliers $\lambda^*$ and $\alpha^*$ with:

1. **Stationarity.** $\nabla_{\mathbf{w}}\mathcal{L}(\lambda^*, \alpha^*, \mathbf{w}^*) = 0$
2. **Primal feasibility.** $g_i(\mathbf{w}^*) = 0$ and $h_j(\mathbf{w}^*) \leq 0$
3. **Dual feasibility.** $\alpha_j^* \geq 0$
4. **Complementary slackness.** $\alpha_j^* h_j(\mathbf{w}^*) = 0$

Stationarity expanded is the gradient-balance condition:

$$
\nabla f(\mathbf{w}) + \sum_{i=1}^{m}\lambda_i\nabla g_i(\mathbf{w}) + \sum_{j=1}^{n}\alpha_j\nabla h_j(\mathbf{w}) = 0
$$

exactly what the drone example produced geometrically. The other three restate feasibility, the sign restriction on inequality multipliers, and the on-or-off behaviour of each inequality.

:::example KKT on the drone problem
$$
\mathcal{L}(\lambda,\alpha,x,y,z) = \lVert(x,y,z)-(x_0,y_0,z_0)\rVert^2 + \lambda z + \alpha(x^2+y^2-r^2)
$$

Stationarity in each coordinate:

$$
\begin{align*}
2(x - x_0) + 2\alpha x &= 0 \\
2(y - y_0) + 2\alpha y &= 0 \\
2(z - z_0) + \lambda &= 0
\end{align*}
$$

with primal feasibility $z = 0$, $x^2+y^2 \leq r^2$, dual feasibility $\alpha \geq 0$, and complementary slackness $\alpha(x^2+y^2-r^2) = 0$.

The third equation with $z = 0$ gives $\lambda = 2z_0$, and the first two give

$$
x = \frac{x_0}{1+\alpha}, \qquad y = \frac{y_0}{1+\alpha}
$$

so the multiplier acts as a shrinkage factor pulling the drone's shadow towards the origin.

If the optimum is strictly inside the disk, complementary slackness forces $\alpha = 0$ and the position is $(x_0, y_0)$, directly under the drone. If it is on the rim, $\alpha$ solves

$$
\frac{x_0^2 + y_0^2}{(1+\alpha)^2} = r^2
$$

and $x, y$ follow. The two cases of the geometric discussion are recovered as the two branches of complementary slackness.
:::

:::example Closest point on a line
Find the point of $x + y = 2$ nearest the origin:

$$
\begin{align*}
\min_{x,y} \quad & x^2 + y^2 \\
\text{subject to} \quad & x + y - 2 = 0
\end{align*}
$$

$$
\mathcal{L}(\lambda,x,y) = x^2 + y^2 + \lambda(x+y-2)
$$

The three partial derivatives, the last of which reproduces the constraint:

$$
\begin{align*}
\frac{\partial\mathcal{L}}{\partial x} &= 2x + \lambda = 0 \\
\frac{\partial\mathcal{L}}{\partial y} &= 2y + \lambda = 0 \\
\frac{\partial\mathcal{L}}{\partial \lambda} &= x + y - 2 = 0
\end{align*}
$$

The first two give $x = y = -\frac{\lambda}{2}$, and substituting into the third gives $-\lambda = 2$, so $\lambda = -2$ and $x = y = 1$. The minimum squared distance is $2$.

The multiplier reads as promised: moving the line to $x + y = 2 + \varepsilon$ changes the optimal value to about $2 - 2\varepsilon$, so pushing the line towards the origin makes the objective cheaper.
:::

## Solving convex problems

For a small problem the KKT conditions can be solved directly:

1. write down the Lagrangian,
2. set $\nabla_{\mathbf{w}}\mathcal{L} = 0$,
3. impose primal feasibility,
4. impose dual feasibility $\alpha_j \geq 0$,
5. impose complementary slackness $\alpha_j h_j(\mathbf{w}) = 0$.

Under [[lagrangian-duality#strong-duality-and-slaters-condition|Slater's condition]] the KKT conditions are sufficient as well as necessary, so any solution of this system is optimal.

Complementary slackness is what makes the system tractable, by splitting it into cases: each inequality constraint is either inactive with $\alpha_j = 0$ or active with $h_j(\mathbf{w}) = 0$, giving at most $2^n$ cases for $n$ inequality constraints.

:::example A one-dimensional problem
$$
\begin{align*}
\min_x \quad & (x-3)^2 \\
\text{subject to} \quad & x \leq 1
\end{align*}
$$

with $\mathcal{L}(\alpha,x) = (x-3)^2 + \alpha(x-1)$ and conditions: stationarity $2(x-3)+\alpha = 0$, feasibility $x \leq 1$, $\alpha \geq 0$, and $\alpha(x-1) = 0$.

**Case 1, $\alpha = 0$.** Stationarity gives $x = 3$, which violates $x \leq 1$. Infeasible.

**Case 2, $x = 1$.** Stationarity gives $2(1-3) + \alpha = 0$, so $\alpha = 4 > 0$, satisfying dual feasibility.

So $x^* = 1$ with $\alpha^* = 4$. The unconstrained minimum lies at $3$, the constraint blocks it, and the multiplier $4$ measures how hard the objective is pressing against the barrier.
:::

When the KKT system is intractable, the [[lagrangian-duality|dual problem]] offers a second route.

## Ridge regression as a constrained problem

[[bayesian-linear-regression|Ridge regression]] is usually written with the penalty inside the objective:

$$
\min_{\mathbf{w}} \ \lVert\mathbf{y} - \mathbf{X}\mathbf{w}\rVert^2 + \lambda\lVert\mathbf{w}\rVert^2
$$

with design matrix $\mathbf{X} \in \mathbb{R}^{n \times d}$, targets $\mathbf{y} \in \mathbb{R}^n$ and weights $\mathbf{w} \in \mathbb{R}^d$. The equivalent constrained form puts the penalty in a constraint instead:

$$
\begin{align*}
\min_{\mathbf{w}} \quad & \lVert\mathbf{y} - \mathbf{X}\mathbf{w}\rVert^2 \\
\text{subject to} \quad & \lVert\mathbf{w}\rVert^2 \leq t
\end{align*}
$$

for some budget $t > 0$, so the weights are confined to a ball rather than charged for their size. The Lagrangian reunites the two forms:

$$
\mathcal{L}(\alpha,\mathbf{w}) = \lVert\mathbf{y}-\mathbf{X}\mathbf{w}\rVert^2 + \alpha(\lVert\mathbf{w}\rVert^2 - t)
$$

and stationarity recovers the closed-form solution:

$$
-2\mathbf{X}^\top(\mathbf{y}-\mathbf{X}\mathbf{w}) + 2\alpha\mathbf{w} = 0
\qquad\Longrightarrow\qquad
\mathbf{w} = (\mathbf{X}^\top\mathbf{X} + \alpha\mathbf{I})^{-1}\mathbf{X}^\top\mathbf{y}
$$

This is exactly the ridge solution with $\lambda = \alpha$. The regularisation strength and the Lagrange multiplier are the same object seen from two sides: the penalty weight in one formulation is the shadow price of the norm budget in the other, which is why tightening $t$ and raising $\lambda$ have the same effect.
