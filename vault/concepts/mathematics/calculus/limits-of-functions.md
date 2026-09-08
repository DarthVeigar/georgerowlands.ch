---
title: Limits of Functions
type: concept
created: 2026-08-28
updated: 2026-08-28
tags: [math, theory]
status: draft
sources: ["src:c0277ebc97", "src:77d07eb5b4"]
---

# Limits of Functions

A [[convergent-sequences|sequence]] has one direction to travel in, the index running to infinity. A [[real-functions|function]] can be approached from either side of any point of its domain, and even from points where it is not defined at all. The limit of a function makes precise what value it heads towards on that approach, which is the notion that both continuity and the derivative are built on.

## Accumulation points

Asking what $f$ does near $x_0$ is only meaningful if there are points of the domain near $x_0$ to look at. That requirement has a name.

A point $x_0$ is an **accumulation point** (or limit point) of a set $D$ when every neighbourhood of $x_0$ contains a point of $D$ other than $x_0$ itself:

$$
\forall \varepsilon > 0: \quad \big((x_0 - \varepsilon, x_0 + \varepsilon) \setminus \{x_0\}\big) \cap D \neq \emptyset
$$

Excluding $x_0$ is the whole point of the definition. Without it every point of $D$ would qualify trivially, and the condition is meant to catch points that $D$ crowds around, whether or not $D$ contains them.

:::example Isolated points and edges
Take $D = \{0\} \cup (1,2)$.

$x_0 = 0$ is **not** an accumulation point, even though $0 \in D$. Choosing $\varepsilon = 1$ gives the neighbourhood $(-1,1)$, and removing $0$ leaves nothing of $D$ in it, since the rest of $D$ starts at $1$. Shrinking $\varepsilon$ only makes matters worse. The point $0$ sits alone in $D$, and is called isolated.

$x_0 = 1$ **is** an accumulation point, even though $1 \notin D$. Any neighbourhood $(1-\varepsilon, 1+\varepsilon)$ overlaps $(1,2)$ just to the right of $1$, so it always catches points of $D$. The same argument from the other side makes $2$ an accumulation point.

Every point of $[1,2]$ works this way, so the set of accumulation points is $D' = [1,2]$. Membership in $D$ and being an accumulation point of $D$ are independent conditions.

For $D = (1,2) \cup (3,5)$ the accumulation points are $D' = [1,2] \cup [3,5]$. A point $x$ in the gap $(2,3)$ fails, because there is room around it to fit a neighbourhood clear of $D$:

$$
\varepsilon = \frac{\min(3-x,\ x-2)}{2}
$$

At $x = 2.2$ the two distances are $0.8$ and $0.2$, so $\varepsilon = 0.1$ gives $(2.1, 2.3)$, which misses $D$ entirely. Even at $x = 2.001$, where the room is only $0.001$ wide, $\varepsilon = 0.0005$ still fits. Being close to $D$ is not the same as being crowded by it.
:::

## The limit of a function

For $f: D \to \mathbb{R}$ and an accumulation point $x_0$ of $D$, the function has **limit $L$ at $x_0$**, written

$$
\lim_{x \to x_0} f(x) = L
$$

when values of $f$ can be forced arbitrarily close to $L$ by taking $x$ close enough to $x_0$:

$$
\forall \varepsilon > 0,\ \exists \delta > 0,\ \forall x \in \big((x_0-\delta, x_0+\delta) \setminus \{x_0\}\big) \cap D: \quad |f(x) - L| < \varepsilon
$$

The tolerance $\varepsilon$ is chosen first and the closeness $\delta$ produced in response, as in the sequence definition. What is new is the punctured neighbourhood: $x_0$ itself is excluded, so the value $f(x_0)$ has no bearing on the limit and need not exist. The limit describes the approach, not the destination.

![As x moves towards the accumulation point from either side, the function values are driven into an epsilon band around L, which fixes how small delta must be.](../../../assets/limits-of-functions/function-limit.png)

Requiring $x_0$ to be an accumulation point is what stops the definition from being vacuous. At an isolated point the punctured neighbourhood eventually contains nothing of $D$, and every $L$ whatsoever would satisfy the condition.

### The sequence formulation

There is a second definition, and it is often the easier one to use. If $x_0$ is an accumulation point of $D$, then $\lim_{x \to x_0} f(x) = L$ exactly when

$$
\lim_{n \to \infty} f(a_n) = L
$$

for **every** sequence $(a_n)$ in $D \setminus \{x_0\}$ with $a_n \to x_0$.

This hands the whole apparatus of sequence limits over to functions. It is also the practical way to prove a limit does *not* exist: exhibit two sequences approaching $x_0$ whose function values head to different places.

:::example
For $f(x) = 2x$ at $x_0 = 0$, approaching from the right along $a_n = \frac{1}{n}$:

$$
\lim_{x \to 0} f(x) = \lim_{n \to \infty} f\left(\frac{1}{n}\right) = \lim_{n \to \infty} \frac{2}{n} = 0
$$

and from the left along $a_n = -\frac{1}{n}$:

$$
\lim_{n \to \infty} f\left(-\frac{1}{n}\right) = \lim_{n \to \infty} -\frac{2}{n} = 0
$$

Both give $0$. Two sequences do not prove the limit, since the definition quantifies over all of them, but disagreement between any two would disprove it.
:::

### Limits and continuity

The limit is what continuity is defined against. A function is continuous at $x_0$ when the limit exists **and** matches the value there:

$$
\lim_{x \to x_0} f(x) = f(x_0)
$$

The two can come apart in both directions. The limit may exist where $f(x_0)$ is undefined, and it may exist and differ from $f(x_0)$, which is a discontinuity. Continuity, by contrast, guarantees the limit exists and equals the value.

![A function whose limit at a point exists but disagrees with the value there, next to one where the two agree and the graph passes through unbroken.](../../../assets/limits-of-functions/limits-and-continuity.png)

:::example
$$
f(x) = \begin{cases} x & \text{if } x \neq 2 \\ 3 & \text{if } x = 2 \end{cases}
$$

Approaching $2$, the values follow $x$ and head to $2$, so $\lim_{x \to 2} f(x) = 2$. The value is $f(2) = 3$. The limit exists and disagrees with the value, so $f$ is discontinuous at $2$. The single relocated point is invisible to the limit, which never looks at $x_0$ itself.
:::

## Limit laws

For $f$ and $g$ defined on $D$ with finite limits at $x_0$,

$$
\lim_{x \to x_0} f(x) = A
\qquad\qquad
\lim_{x \to x_0} g(x) = B
$$

the limits combine exactly as the [[limit-laws|laws for sequences]] do, which the sequence formulation makes immediate:

$$
\begin{align*}
\lim_{x \to x_0} \big(f(x) \pm g(x)\big) &= A \pm B \\
\lim_{x \to x_0} \big(f(x) \cdot g(x)\big) &= A \cdot B \\
\lim_{x \to x_0} \frac{f(x)}{g(x)} &= \frac{A}{B} \qquad \text{provided } B \neq 0 \\
\lim_{x \to x_0} f(x)^{g(x)} &= A^{B}
\end{align*}
$$

Every one of these requires the individual limits to exist and be finite. That hypothesis is doing real work rather than being boilerplate: applied to $x^2 - x$ as $x \to \infty$, the difference rule would report $\infty - \infty$, which is not a number, while the function itself tends to $\infty$ perfectly well once written as $x(x-1)$. When a law returns an indeterminate form, the expression has to be rewritten before any law applies, or handed to [[lhopitals-rule|L'Hôpital's rule]].

Where one side is infinite the arithmetic still behaves predictably in the non-indeterminate cases. With $C$ a finite constant and $f \to C$, $g \to \infty$:

$$
\begin{align*}
\lim C &= C \\
C + \infty &= \infty \\
C \cdot \infty &= \begin{cases} \infty & \text{if } C > 0 \\ -\infty & \text{if } C < 0 \end{cases} \\
\frac{C}{\infty} &= 0 \\
\frac{\infty}{C} &= \begin{cases} \infty & \text{if } C > 0 \\ -\infty & \text{if } C < 0 \end{cases} \\
\infty^{C} &= \begin{cases} \infty & \text{if } C > 0 \\ 0 & \text{if } C < 0 \end{cases} \\
C^{\infty} &= \begin{cases} \infty & \text{if } C > 1 \\ 0 & \text{if } 0 < C < 1 \end{cases} \\
C^{-\infty} &= \begin{cases} 0 & \text{if } C > 1 \\ \infty & \text{if } 0 < C < 1 \end{cases}
\end{align*}
$$

Each line is shorthand for a statement about functions, so $C \cdot \infty = \infty$ means that a function tending to a positive $C$ times one tending to $\infty$ tends to $\infty$. Replacing $\infty$ by $-\infty$ swaps the signs throughout. The forms deliberately absent, $\infty - \infty$, $0 \cdot \infty$, $\frac{\infty}{\infty}$, $\frac{0}{0}$, $1^\infty$, are the indeterminate ones, where the answer depends on the particular functions and no rule can be given.

## Squeeze theorem for limits

The [[limit-laws#squeeze-theorem|squeeze theorem]] transfers to functions unchanged. If three functions on $D$ satisfy

$$
a(x) \leq f(x) \leq b(x) \qquad \text{for all } x \in D
$$

and the outer two share a limit at $x_0$,

$$
\lim_{x \to x_0} a(x) = \lim_{x \to x_0} b(x) = L
$$

then $f$ is trapped and

$$
\lim_{x \to x_0} f(x) = L
$$

This is the standard tool for functions that oscillate or are undefined at the point in question, such as $\frac{\sin x}{x}$ at $0$.

## Left and right limits

A point can be approached from two sides, and the approaches can disagree. Restricting the domain to one side gives the one-sided limits.

The **left limit** uses only points below $x_0$:

$$
\lim_{x \to x_0^-} f(x) = L
\qquad \text{on} \qquad
D^- = \{x \in D \mid x < x_0\} = D \cap (-\infty, x_0)
$$

and the **right limit** only points above:

$$
\lim_{x \to x_0^+} f(x) = L
\qquad \text{on} \qquad
D^+ = \{x \in D \mid x > x_0\} = D \cap (x_0, \infty)
$$

The two-sided limit exists exactly when both one-sided limits exist and agree:

$$
\lim_{x \to x_0^-} f(x) = \lim_{x \to x_0^+} f(x) = L
\iff
\lim_{x \to x_0} f(x) = L
$$

Agreement gives the limit and not continuity. Continuity needs the further step $L = f(x_0)$, which is exactly what a removable discontinuity fails.

:::example Two pieces meeting cleanly
$$
f(x) = \begin{cases} \cos(x) & \text{if } x \geq 0 \\ x + 1 & \text{if } x < 0 \end{cases}
$$

Each piece is continuous on its own side, so the only question is what happens at $0$.

$$
\lim_{x \to 0^-} f(x) = \lim_{x \to 0^-} (x+1) = 1
\qquad\qquad
\lim_{x \to 0^+} f(x) = \lim_{x \to 0^+} \cos(x) = \cos(0) = 1
$$

Both are $1$, so the limit exists and equals $1$. The value is $f(0) = \cos(0) = 1$ as well, and only that third fact makes $f$ continuous at $0$. Had the first piece been $\cos(x) + 5$ for $x \geq 0$, the one-sided limits would disagree and no limit would exist.
:::

## Infinite limits and limits at infinity

Two further cases replace one of the two $\varepsilon$-$\delta$ roles with an unbounded one.

A function **diverges to infinity** at $x_0$ when it eventually exceeds every threshold near that point:

$$
\lim_{x \to x_0} f(x) = \infty
\quad \text{if} \quad
\forall T > 0,\ \exists \delta > 0,\ \forall x \in D \setminus \{x_0\}: \ |x - x_0| < \delta \implies f(x) > T
$$

and to $-\infty$ when the same holds with $f(x) < -T$. The $\varepsilon$-band around a finite $L$ has become a half-line above $T$.

:::example
$f(x) = \frac{1}{x}$ is undefined at $0$, and the two sides disagree about how:

$$
\lim_{x \to 0^-} \frac{1}{x} = -\infty
\qquad\qquad
\lim_{x \to 0^+} \frac{1}{x} = \infty
$$

For the right limit, given any $T > 0$ the choice $\delta = \frac{1}{T}$ works, since $0 < x < \frac1T$ gives $\frac1x > T$.
:::

:::example
$\lim_{x \to 0^+} \ln(x) = -\infty$, the logarithm falling without bound as its argument approaches zero from the right.
:::

The mirror-image case sends the argument off instead of the value. A function has **limit $L$ at infinity** when it eventually stays within any band around $L$:

$$
\lim_{x \to \infty} f(x) = L
\quad \text{if} \quad
\forall \varepsilon > 0,\ \exists c > 0,\ \forall x \in D: \ x > c \implies |f(x) - L| < \varepsilon
$$

with the case $x \to -\infty$ replacing the condition by $x < -c$. Here $c$ plays the part the entry index $N_\varepsilon$ plays for sequences, which is exactly the correspondence: a limit at infinity is the sequence definition with a continuous variable in place of the index.

:::example
$\lim_{x \to \infty} \frac{1}{x} = 0$. Given $\varepsilon > 0$, taking $c = \frac{1}{\varepsilon}$ gives $\left|\frac1x - 0\right| = \frac1x < \varepsilon$ for every $x > c$.
:::

## Removable discontinuity

A function has a **removable discontinuity** at $x_0$ when the limit exists from both sides but the value does not match it, either because $f(x_0)$ is undefined or because it is defined as something else:

$$
\lim_{x \to x_0^-} f(x) = \lim_{x \to x_0^+} f(x) = L
\qquad \text{but} \qquad
f(x_0) \neq L \ \text{ or } \ f(x_0) \text{ undefined}
$$

The name says what to do about it. Redefining the function at the single offending point,

$$
\hat{f}(x) = \begin{cases} f(x) & x \neq x_0 \\ L & x = x_0 \end{cases}
$$

produces a function continuous at $x_0$ and identical to $f$ everywhere else. The discontinuity was a property of one value rather than of the function's behaviour.

:::example
$$
f(x) = \begin{cases} \dfrac{x^2-1}{x-1} & x \neq 1 \\[6pt] 3 & x = 1 \end{cases}
$$

For $x \neq 1$ the numerator factors as $(x-1)(x+1)$ and the fraction simplifies to $x+1$, so the limit at $1$ is $2$. The value is $f(1) = 3$.

The sequence formulation shows it directly: along $a_n = 1 + \frac{1}{n}$, the values are $f(a_n) = a_n + 1 \to 2$, while $f(1) = 3$. Redefining $f(1) := 2$ removes the discontinuity, and what is left is the function $x + 1$.
:::
