---
title: Mean Value Theorem
type: concept
created: 2026-08-28
updated: 2026-08-28
tags: [math, theory]
status: draft
sources: ["src:5e8d5436c4"]
---

# Mean Value Theorem

The [[differentiable-functions|derivative]] at a point is a local object, describing the tilt of the graph there and nothing else. The mean value theorem is what converts local derivative information into global statements about a function on an interval, and almost every use of the derivative to reason about shape passes through it.

## Critical points and extrema

A graph has to level out before it can turn around. The places where that can happen are the **critical points**: $x_0$ is critical for $f$ when

$$
f'(x_0) = 0 \qquad \text{or} \qquad f'(x_0) \text{ does not exist}
$$

$f$ has a **local maximum** at $x_0$ when some $\delta > 0$ makes $f(x) \leq f(x_0)$ for all $x \in (x_0-\delta, x_0+\delta)$, and a **local minimum** when $f(x) \geq f(x_0)$ on such an interval. "Local" is the operative word, since a function may have many, each dominating only its own neighbourhood. An extremum that dominates the whole domain is **global**.

A non-zero derivative rules out an extremum. If $f'(x_0) > 0$ then there is a $\delta > 0$ with

- $f(x) < f(x_0)$ for $x \in (x_0-\delta, x_0)$, so the function is lower just before $x_0$,
- $f(x) > f(x_0)$ for $x \in (x_0, x_0+\delta)$, so it is higher just after.

The point is therefore neither a maximum nor a minimum, since it is beaten on one side and beats the other. If $f'(x_0) < 0$ the two inequalities swap and the same conclusion follows.

Contrapositively, this is **Fermat's theorem**: if $f$ is differentiable at $x_0$ and has a local extremum there, then

$$
f'(x_0) = 0
$$

The implication runs one way only. A vanishing derivative is **necessary** for an interior extremum of a differentiable function and not sufficient: $f(x) = x^3$ has $f'(0) = 0$ and no extremum at $0$, only a moment of flatness on the way up. Critical points are candidates, and deciding between them needs a test.

### First-derivative test

Suppose $f$ is continuous at $x_0$ and differentiable on $(x_0-\delta, x_0) \cup (x_0, x_0+\delta)$. Then the sign of $f'$ on either side decides the point:

- $f'$ changes from **positive to negative**: a local **maximum**, the graph rising into $x_0$ and falling out of it.
- $f'$ changes from **negative to positive**: a local **minimum**.
- $f'$ **does not change sign**: not an extremum, and the graph merely flattens, as $x^3$ does at $0$.

The test needs no second derivative, so it applies where the [[convexity#second-derivative-test-for-extrema|second-derivative test]] cannot.

## Rolle's theorem

For $f: [a,b] \to \mathbb{R}$ continuous on $[a,b]$ and differentiable on $(a,b)$:

$$
f(a) = f(b) \implies \exists c \in (a,b): f'(c) = 0
$$

A function that returns to its starting height must be flat somewhere in between, having turned around at least once.

:::proof
$f$ is continuous on a compact interval, so by the [[continuity-theorems#extreme-value-theorem|extreme value theorem]] it attains a maximum and a minimum on $[a,b]$. Two cases:

1. **Both occur at the endpoints.** Then they are equal, since $f(a) = f(b)$, so the maximum equals the minimum and $f$ is constant. Then $f'(x) = 0$ throughout $(a,b)$ and any $c$ works.
2. **At least one occurs at an interior point $c$.** An interior extremum of a differentiable function is critical by Fermat's theorem, so $f'(c) = 0$.

The differentiability hypothesis is needed only in the interior, which is why the theorem still applies to functions with corners at the endpoints.
:::

## The theorem

Dropping the requirement that the endpoint values agree gives the **mean value theorem**. For $f: [a,b] \to \mathbb{R}$ continuous on $[a,b]$ and differentiable on $(a,b)$, there is at least one $c \in (a,b)$ with

$$
f'(c) = \frac{f(b) - f(a)}{b-a}
$$

Somewhere inside the interval the instantaneous rate of change equals the average rate of change across it. A car averaging 60 km/h over an hour is doing exactly 60 km/h at some instant.

Rolle's theorem is the special case $f(a) = f(b)$, where the average slope is zero. In the other direction, the mean value theorem follows from Rolle's applied to $f$ with the chord subtracted off, which tilts the picture until the endpoints match.

## Consequences

Most of what the derivative says about a function's shape is a corollary of this one theorem, because it is what converts a hypothesis about $f'$ everywhere into a conclusion about $f$.

**A vanishing derivative means constant.**

$$
f'(x) = 0 \ \ \forall x \in (a,b) \implies f \text{ is constant on } [a,b]
$$

For any two points, the theorem supplies a $c$ between them with $f(y) - f(x) = f'(c)(y-x) = 0$, so all values agree.

**Equal derivatives mean a constant offset.** For $f, g$ continuous on $[a,b]$ and differentiable on $(a,b)$:

$$
f'(x) = g'(x) \ \ \forall x \in (a,b) \implies f(x) = g(x) + C
$$

Apply the previous result to $f - g$. Two lines with the same slope and different intercepts are the simplest case, and this is the fact that makes an [[antiderivatives|antiderivative]] unique up to a constant.

**The sign of the derivative gives monotonicity.**

$$
\begin{align*}
f'(x) \geq 0 \ \ \forall x \in (a,b) &\implies f \text{ is monotonically increasing on } [a,b] \\
f'(x) \leq 0 \ \ \forall x \in (a,b) &\implies f \text{ is monotonically decreasing on } [a,b]
\end{align*}
$$

For $x < y$ the theorem gives $f(y) - f(x) = f'(c)(y-x)$, whose sign is the sign of $f'(c)$. Strict inequalities give strict monotonicity.

That last implication does not reverse. A strictly increasing function may have a zero derivative at isolated points: $f(x) = x^3$ is strictly increasing on $\mathbb{R}$ with $f'(0) = 0$. Strict positivity is sufficient for strict monotonicity and not necessary.

**The Lipschitz estimate.** If $|f'(x)| \leq M$ throughout $(a,b)$, then for all $x, y \in [a,b]$:

$$
|f(x) - f(y)| \leq M|x-y|
$$

A bounded derivative bounds how fast the function can move. Applying the theorem to the pair $x, y$ gives $|f(x)-f(y)| = |f'(c)||x-y| \leq M|x-y|$. This is **Lipschitz continuity**, stronger than continuity: it fixes a rate rather than merely forbidding jumps, and it is the condition that appears throughout optimization and numerical analysis when a guarantee needs a modulus attached.
