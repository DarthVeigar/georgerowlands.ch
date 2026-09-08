---
title: Real Functions
type: concept
created: 2026-08-28
updated: 2026-08-28
tags: [math, theory]
status: draft
sources: ["src:331dab0c78"]
---

# Real Functions

A **real function** is a [[functions|function]] that assigns to every element of its domain $D \subseteq \mathbb{R}$ a unique real number:

$$
f:\ D \to \mathbb{R}
$$

The **image** of $f$ is the set of values it actually takes, $f(D) = \{f(x) \mid x \in D\}$. Collecting every function with a given domain $D$ gives the set

$$
\mathbb{R}^D = \{f \mid f: D \to \mathbb{R}\}
$$

## Operations on functions

For $f, g \in \mathbb{R}^D$ and $c \in \mathbb{R}$, two operations are defined pointwise, meaning the value at each $x$ is computed from the values of the ingredients at that same $x$:

- **addition**: $(f + g)(x) := f(x) + g(x)$,
- **scalar multiplication**: $(c \cdot f)(x) := c \cdot f(x)$.

With these, $\mathbb{R}^D$ is a [[vector-spaces|vector space]] over $\mathbb{R}$. Its zero vector is the **null function** $f_0(x) = 0$ for every $x \in D$. This is worth pausing on, because it means functions can be treated as vectors: they can be added, scaled, and combined linearly, and the whole apparatus of linear algebra applies to them.

Three further operations do not belong to the vector space structure but are used constantly:

- **product**: $(f \cdot g)(x) := f(x) \cdot g(x)$, which makes the **constant function** $f_1(x) = 1$ a multiplicative identity,
- **quotient**: $\left(\frac{f}{g}\right)(x) := \frac{f(x)}{g(x)}$, defined only where $g(x) \neq 0$,
- **composition**: for $f: D \to \mathbb{R}$ and $g: E \to \mathbb{R}$ with $f(D) \subseteq E$, $(g \circ f)(x) := g(f(x))$.

The domain condition on composition is not a formality. Feeding $f$ into $g$ requires every output of $f$ to be an input $g$ accepts, which is exactly $f(D) \subseteq E$.

## Bounded functions

A function $f: D \to \mathbb{R}$ is **bounded** when its image is a [[supremum-and-infimum|bounded]] subset of $\mathbb{R}$, so there is an $M > 0$ with

$$
|f(x)| \leq M \qquad \forall x \in D
$$

Split into the two directions, $f$ is bounded **above** when some $M$ has $f(x) \leq M$ everywhere, and bounded **below** when some $m$ has $f(x) \geq m$ everywhere. This is the same notion applied to [[sequences#bounded-sequences|bounded sequences]], with the index set widened from $\mathbb{N}$ to $D$.

:::example
The constant function $f(x) = c$ is bounded for every $c \in \mathbb{R}$, since $|f(x)| = |c| \leq M$ for any choice of $M \geq |c|$.
:::

:::example
The identity function $f(x) = x$ is not bounded on $\mathbb{R}$, because no single $M$ can dominate every real number. Restricting the domain fixes this: on $D = [a,b]$ the inequality $a \leq x \leq b$ gives $|f(x)| \leq \max(|a|, |b|)$.

Boundedness is therefore a property of a function together with its domain, not of the formula alone.
:::

## Monotonic functions

A function $f: D \to \mathbb{R}$ is **monotonic** when it respects the order of its inputs, never reversing direction. For $x_1, x_2 \in D$ with $x_1 < x_2$:

- $f$ is **increasing** when $f(x_1) \leq f(x_2)$,
- $f$ is **decreasing** when $f(x_1) \geq f(x_2)$,
- $f$ is **strictly increasing** when $f(x_1) < f(x_2)$,
- $f$ is **strictly decreasing** when $f(x_1) > f(x_2)$.

The non-strict versions allow flat stretches, which is the only difference between the two columns and the reason a constant function counts as monotonic at all.

:::example
The constant function $f(x) = c$ is both increasing and decreasing, since $f(x_1) = f(x_2) = c$ satisfies $\leq$ and $\geq$ at once. It is strictly neither.
:::

:::example
The identity function $f(x) = x$ is strictly increasing on $\mathbb{R}$ and unbounded there. Restricted to $[a,b]$ it is strictly increasing and bounded, since $a \leq f(x) \leq b$.

Monotonicity and boundedness are independent properties, and a function can have either without the other.
:::

:::example Odd powers
The power function $f(x) = x^n$ is strictly increasing on all of $\mathbb{R}$ when $n$ is odd. The derivative shows why:

$$
f'(x) = n x^{n-1}
$$

For odd $n$ the exponent $n - 1$ is even, so $x^{n-1} \geq 0$ for every real $x$ and the derivative is non-negative throughout, vanishing only at $x = 0$ when $n > 1$. A derivative that is non-negative everywhere and zero only at an isolated point gives a strictly increasing function, which is the argument made precise on [[mean-value-theorem]].

On $[-1,1]$ these functions are also bounded, since $|f(x)| \leq 1$ there. On $\mathbb{R}$ they are not, and the failure can be written out directly. Given any $M > 0$, choosing $x > M^{1/3}$ gives

$$
|f(x)| = |x^3| > M
$$

so no bound survives, whatever $M$ is proposed.
:::
