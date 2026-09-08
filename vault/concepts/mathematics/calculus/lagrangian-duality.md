---
title: Lagrangian Duality
type: concept
created: 2026-08-28
updated: 2026-08-28
tags: [math, optimization, theory]
status: draft
sources: ["src:4b6cf2f925"]
---

# Lagrangian Duality

The [[convex-optimization#kkt-conditions|KKT conditions]] turn a constrained problem into a system of equations, and that system is often intractable. Duality offers a second route: build a related problem, the **dual**, whose solution bounds the original and under mild conditions matches it exactly. The dual is frequently the easier of the two, and for support vector machines it is the one actually solved.

Throughout, $\mathcal{L}$ is the [[convex-optimization#the-method-of-lagrange-multipliers|Lagrangian]]

$$
\mathcal{L}(\lambda, \alpha, \mathbf{w}) = f(\mathbf{w}) + \sum_{i=1}^{m}\lambda_i g_i(\mathbf{w}) + \sum_{j=1}^{n}\alpha_j h_j(\mathbf{w})
$$

and the original constrained problem is called the **primal**.

## The Lagrangian bounds the objective

The whole construction rests on one observation. Take any **feasible** $\mathbf{w}$, so $g_i(\mathbf{w}) = 0$ and $h_j(\mathbf{w}) \leq 0$, and any $\alpha \geq 0$. Then

$$
\mathcal{L}(\lambda, \alpha, \mathbf{w}) = f(\mathbf{w}) + \underbrace{\sum_{i=1}^{m}\lambda_i g_i(\mathbf{w})}_{=\,0} + \underbrace{\sum_{j=1}^{n}\alpha_j h_j(\mathbf{w})}_{\leq\,0} \leq f(\mathbf{w})
$$

The equality terms vanish outright. Each inequality term is a non-negative multiplier times a non-positive constraint value, so it is non-positive, and the whole Lagrangian sits at or below the objective. The sign restriction $\alpha \geq 0$ is doing the work here, which is why it is imposed.

Minimising over **all** $\mathbf{w}$, feasible or not, can only lower the value further:

$$
\inf_{\mathbf{w}} \mathcal{L}(\lambda, \alpha, \mathbf{w}) \leq \mathcal{L}(\lambda, \alpha, \mathbf{w}) \leq f(\mathbf{w})
$$

Since this holds for every feasible $\mathbf{w}$, it holds for the optimal one:

$$
\inf_{\mathbf{w}} \mathcal{L}(\lambda, \alpha, \mathbf{w}) \leq f(\mathbf{w}^*)
$$

Every choice of multipliers with $\alpha \geq 0$ therefore produces a lower bound on the optimal value, for free.

## The dual problem

Name that bound. The **dual function** is

$$
\theta(\lambda, \alpha) := \inf_{\mathbf{w}} \mathcal{L}(\lambda, \alpha, \mathbf{w})
= \inf_{\mathbf{w}}\left[f(\mathbf{w}) + \sum_{i=1}^{m}\lambda_i g_i(\mathbf{w}) + \sum_{j=1}^{n}\alpha_j h_j(\mathbf{w})\right]
$$

and since every admissible pair gives a valid lower bound, the best one comes from maximising it. The **dual problem** is

$$
\begin{align*}
\max_{\lambda, \alpha} \quad & \theta(\lambda, \alpha) \\
\text{subject to} \quad & \alpha \geq 0
\end{align*}
$$

or equivalently $\min_{\lambda,\alpha} -\theta(\lambda,\alpha)$ subject to $\alpha \geq 0$.

**The dual function is always concave**, whether or not the primal problem is convex. This is the property that makes the dual worth forming, since maximising a concave function is itself a convex problem.

The reason is that $\theta$ is an infimum of affine functions. Fix any $\mathbf{w}$ and read the Lagrangian as a function of the multipliers alone:

$$
\mathcal{L}(\lambda, \alpha, \mathbf{w}) = f(\mathbf{w}) + \lambda^\top g(\mathbf{w}) + \alpha^\top h(\mathbf{w})
$$

With $\mathbf{w}$ fixed, every $f(\mathbf{w})$, $g(\mathbf{w})$ and $h(\mathbf{w})$ is a constant, so this is affine in $(\lambda, \alpha)$, and affine functions are both convex and concave. Taking the pointwise infimum over $\mathbf{w}$ of a family of concave functions gives a concave function, since a pointwise infimum of concave functions is concave. Geometrically, the lower envelope of a family of straight lines bends downward, never upward.

The direction of that fact is worth stating carefully, because the mirror statements are the ones usually quoted: a pointwise **maximum** of convex functions is convex, and a pointwise **minimum** of concave functions is concave. The other two combinations fail.

## Weak duality

Let $(\lambda^*, \alpha^*)$ solve the dual. Then

$$
\theta(\lambda^*, \alpha^*) \leq f(\mathbf{w}^*)
$$

which is **weak duality**: the dual optimum never exceeds the primal optimum. The shortfall

$$
f(\mathbf{w}^*) - \theta(\lambda^*, \alpha^*)
$$

is the **duality gap**. Weak duality holds always, with no convexity assumed, which makes the dual a source of certified lower bounds even on hard problems.

## Strong duality and Slater's condition

When the gap closes,

$$
\theta(\lambda^*, \alpha^*) = f(\mathbf{w}^*)
$$

the problem satisfies **strong duality**, and the dual can be solved in place of the primal with no loss. This is what makes the dual formulation of support vector machines the practical one.

**Slater's condition** is a simple sufficient condition for a convex problem. It holds when there is a **strictly feasible point** $\mathbf{w}_0$, one satisfying every inequality constraint with room to spare:

$$
h_j(\mathbf{w}_0) < 0 \quad \text{for all } j \leq n
$$

with the equality constraints satisfied as usual, $g_i(\mathbf{w}_0) = 0$. The strictness is the whole requirement: a point merely on the boundary does not qualify.

Slater's condition says the feasible region has a non-empty interior with respect to the inequality constraints, ruling out regions that are degenerate or infinitely thin. For a convex problem, Slater's condition implies strong duality.

:::example Slater's condition for the drone problem
The constraints are $z = 0$ and $x^2 + y^2 - r^2 \leq 0$. A strictly feasible point needs $z = 0$ exactly and $x^2 + y^2 < r^2$ strictly.

The centre of the disk, $(0,0,0)$, satisfies both, so Slater's condition holds and the [[convex-optimization|drone problem]] has strong duality. Any interior point of the disk would do equally well.
:::

## Complementary slackness revisited

Complementary slackness was argued geometrically when the KKT conditions were introduced. Strong duality proves it.

If strong duality holds, $\mathbf{w}^*$ is primal optimal and $(\lambda^*, \alpha^*)$ dual optimal, then

$$
\alpha_j^* h_j(\mathbf{w}^*) = 0 \qquad \text{for all } j \leq n
$$

so at the optimum each inequality constraint is either inactive with a zero multiplier, or active with a possibly non-zero one. That dichotomy is what lets a KKT system be split into a finite set of cases.

:::proof
Chain the two facts together and watch the ends meet:

$$
f(\mathbf{w}^*) = \theta(\lambda^*, \alpha^*) = \inf_{\mathbf{w}}\mathcal{L}(\lambda^*,\alpha^*,\mathbf{w}) \leq \mathcal{L}(\lambda^*,\alpha^*,\mathbf{w}^*) \leq f(\mathbf{w}^*)
$$

The first equality is strong duality. The first inequality holds because $\mathbf{w}^*$ is one of the candidates the infimum ranges over. The second is the bound established at the top of this page, valid because $\mathbf{w}^*$ is feasible and $\alpha^* \geq 0$.

The chain starts and ends at $f(\mathbf{w}^*)$, so every inequality in it is an equality, and in particular

$$
f(\mathbf{w}^*) = \mathcal{L}(\lambda^*, \alpha^*, \mathbf{w}^*)
$$

Expanding the Lagrangian and cancelling $f(\mathbf{w}^*)$ from both sides, with the equality-constraint terms vanishing by feasibility:

$$
0 = \sum_{j=1}^{n} \alpha_j^* h_j(\mathbf{w}^*)
$$

Each term has $\alpha_j^* \geq 0$ and $h_j(\mathbf{w}^*) \leq 0$, so each is non-positive. A sum of non-positive numbers is zero only when every one of them is zero, giving $\alpha_j^* h_j(\mathbf{w}^*) = 0$ for every $j$.
:::

## Solving through the dual

When the KKT system resists direct solution, the dual route is:

1. **Derive $\theta$.** Solve $\nabla_{\mathbf{w}}\mathcal{L}(\lambda,\alpha,\mathbf{w}) = 0$ for $\mathbf{w}$ as a function of the multipliers, then substitute back to eliminate $\mathbf{w}$.
2. **Maximise $\theta$** subject to $\alpha \geq 0$.
3. **Recover the primal solution** from $(\lambda^*,\alpha^*)$, if Slater's condition gives strong duality. Usually $\mathbf{w}^*$ is the minimising $\mathbf{w}$ found in step 1, evaluated at the optimal multipliers.
4. **Check complementary slackness** where it is needed to confirm which constraints are active.

The dual is easier in two respects that compound. Its constraint set is just $\alpha \geq 0$, however complicated the primal feasible region was, and its objective is concave whatever the primal looked like. A problem with many awkward constraints in $\mathbf{w}$ can become one with simple sign constraints in $\alpha$.
