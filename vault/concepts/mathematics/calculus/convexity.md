---
title: Convexity
type: concept
created: 2026-08-28
updated: 2026-08-28
tags: [math, optimization, theory]
status: draft
sources: ["src:5e8d5436c4"]
---

# Convexity

Convexity describes the curvature of a graph, and it is the property that makes optimization tractable. A convex function's local minimum is automatically global, so there is nothing to get stuck in, which is why [[convex-optimization|convex optimization]] is a solved problem in a way general optimization is not.

The picture is a bowl opening upwards for convex and an arch opening downwards for concave. The precise version is about **chords**, the straight lines joining two points of the graph: a convex graph never rises above its chords, a concave one never falls below them.

$f: I \to \mathbb{R}$ is **convex** on an interval $I$ when for all $x_0, x_1 \in I$ and all $t \in [0,1]$:

$$
f\big((1-t)x_0 + tx_1\big) \leq (1-t)f(x_0) + tf(x_1)
$$

The left side is the function at a point of the segment between $x_0$ and $x_1$, and the right side is the corresponding point of the chord, with $t = 0$ at $x_0$ and $t = 1$ at $x_1$. Convexity says the function is the lower of the two everywhere in between. A strict inequality for $t \in (0,1)$ gives **strictly convex**.

$f$ is **concave** when the inequality reverses:

$$
f\big((1-t)x_0 + tx_1\big) \geq (1-t)f(x_0) + tf(x_1)
$$

so $f$ is concave exactly when $-f$ is convex, and every result below has a mirror image.

Neither definition mentions derivatives, so both apply to functions with corners. $|x|$ is convex and not differentiable at $0$.

## What convexity buys

For a convex $f$, **every local minimum is a global minimum**. A second, lower minimum elsewhere would put the chord joining them below the graph somewhere, which convexity forbids. The set of minimising points is itself an interval, possibly a single point, possibly the whole domain for a constant function.

This is the property optimization cares about. On a non-convex landscape, finding a point that beats its neighbours says nothing about the rest of the domain. On a convex one it settles the problem.

Attainment is a separate question, handled by the [[continuity-theorems#extreme-value-theorem|extreme value theorem]]. On a closed bounded interval a continuous convex function attains its minimum. On an open interval it may not: $f(x) = x$ is convex on $(0,1)$ and attains nothing.

## Derivative tests

For a differentiable $f$, convexity is a statement about the derivative:

$$
\begin{align*}
f \text{ convex on } I &\iff f' \text{ is monotonically increasing on } I \\
f \text{ concave on } I &\iff f' \text{ is monotonically decreasing on } I
\end{align*}
$$

A bowl gets steeper from left to right, its slope rising from negative through zero to positive, and that rising slope is the content of convexity.

Since [[mean-value-theorem#consequences|the sign of a derivative controls monotonicity]], applying that to $f'$ gives the **second-derivative test for convexity**:

$$
\begin{align*}
f''(x) \geq 0 \ \ \forall x \in I &\implies f \text{ is convex on } I \\
f''(x) \leq 0 \ \ \forall x \in I &\implies f \text{ is concave on } I
\end{align*}
$$

with strict inequalities giving strict convexity or concavity.

The implication runs one way. The test needs $f$ to be twice differentiable, so a convex function that is not can pass unnoticed: $|x|$ is convex with no second derivative at $0$. A positive second derivative certifies convexity, and convexity does not require one to exist.

:::example
- $ax + b$ is both convex and concave, its chords lying exactly on the graph, and strictly neither.
- $x^2$ is strictly convex, with $f'' = 2 > 0$.
- $e^x$ is strictly convex, with $f'' = e^x > 0$.
- $\ln x$ is strictly concave on $(0,\infty)$, with $f'' = -\frac{1}{x^2} < 0$.
:::

## Closure properties

Convexity survives the operations used to build objective functions, which is what makes it usable in practice rather than a curiosity.

- **Scalar multiplication.** For convex $f$ and $\lambda \geq 0$, $\lambda f$ is convex. A negative $\lambda$ flips the curvature, so $\lambda f$ is *concave* for $\lambda \leq 0$, and a concave $f$ times a negative scalar is convex.
- **Sums.** A sum of convex functions is convex, and of concave functions concave. Strictness carries over if at least one summand is strict.

Together these say the convex functions form a cone closed under addition, so an objective assembled from convex pieces with non-negative weights is convex without any further checking.

## Second-derivative test for extrema

Combining convexity with a critical point decides its type. If $f'(x_0) = 0$, then:

- $f''(x_0) > 0$: the graph curves upwards there, so $x_0$ is a strict local **minimum**,
- $f''(x_0) < 0$: it curves downwards, so $x_0$ is a strict local **maximum**,
- $f''(x_0) = 0$: **inconclusive**, and something else is needed.

Both hypotheses matter. The second derivative alone says nothing about extrema without $f'(x_0) = 0$, since a curving graph on a slope is not turning around.

## Saddle points

The inconclusive case is where the interesting behaviour lives. When $f'(x_0) = f''(x_0) = 0$, the point may still be an extremum, or it may be neither, in which case it is a **saddle point** or horizontal inflection: the graph flattens without changing direction, going from increasing through flat to increasing again.

More generally an **inflection point** is any point where $f''$ changes sign, so the curvature flips from convex to concave or back. If $f'(x_0) = 0$ as well the inflection is horizontal, giving a saddle. If $f'(x_0) \neq 0$ the graph still changes its bend, on a slope, without flattening.

:::example Two flat points that differ
For $f(x) = x^3$: $f'(x) = 3x^2$ vanishes at $0$, $f''(x) = 6x$ also vanishes at $0$, and $f'''(x) = 6 \neq 0$. The function is increasing on both sides of $0$, so the flat point is a **saddle point**.

For $f(x) = x^4$: $f'(x) = 4x^3$, $f''(x) = 12x^2$ and $f'''(x) = 24x$ all vanish at $0$, and $f^{(4)}(x) = 24 > 0$. Here the function decreases before $0$ and increases after, so it is a **strict local minimum**.

Both have $f' = f'' = 0$ at the origin and behave differently, so the second-derivative test cannot separate them. What does separate them is the order of the first derivative that survives.
:::

### Higher-order derivative test

Look at the first derivative that does not vanish. Suppose $f$ is $C^{k+1}$ near $x_0$ and

$$
f'(x_0) = f''(x_0) = \dots = f^{(k)}(x_0) = 0
$$

Then $f^{(k+1)}(x_0)$ decides the point, and its **order** decides how:

- **$k$ odd**, so the surviving derivative has even order $k+1$. Then $f^{(k+1)}(x_0) > 0$ gives a strict local **minimum** and $f^{(k+1)}(x_0) < 0$ a strict local **maximum**.
- **$k$ even**, so the surviving derivative has odd order. Then $x_0$ is **not** an extremum but a saddle. Equivalently, if $x_0$ *is* a local extremum, then $f^{(k+1)}(x_0)$ must vanish too and the test moves on to the next derivative.

An even-order leading term behaves like $x^2$ near the point, the same on both sides, and an odd-order one behaves like $x^3$, changing sign across it.

The two examples above are exactly these cases. For $x^3$ the first surviving derivative is the third, so $k = 2$ is even and the point is a saddle. For $x^4$ it is the fourth, so $k = 3$ is odd and the positive value $24$ gives a strict local minimum.
