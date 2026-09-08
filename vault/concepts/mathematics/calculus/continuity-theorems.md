---
title: Continuity Theorems
type: concept
created: 2026-08-28
updated: 2026-08-28
tags: [math, theory]
status: draft
sources: ["src:af81d9887e"]
---

# Continuity Theorems

Continuity is defined point by point, and yet its most useful consequences are global statements about a whole interval. The intermediate value theorem says a continuous function cannot skip values, and the extreme value theorem says that on a closed bounded interval it must attain its largest and smallest ones. Both are what turn "the graph has no breaks" into something that can be used.

## Intermediate value theorem

For an interval $I \subseteq \mathbb{R}$ and a [[continuous-functions|continuous]] $f: I \to \mathbb{R}$, take $a, b \in I$ with $a < b$ and $f(a) < f(b)$. Then for every $y$ with $f(a) < y < f(b)$ there is at least one $c \in (a,b)$ with

$$
f(c) = y
$$

The function takes every value between $f(a)$ and $f(b)$ somewhere in between. Getting from one height to another without passing through the heights in between would require a jump, and continuity forbids jumps.

![A continuous curve joining the heights f of a and f of b must cross every horizontal level between them at least once.](../../../assets/continuity-theorems/intermediate-value.png)

:::proof
Assume $f(a) < y < f(b)$, the reverse case following by swapping the roles. Build two sequences by repeated bisection.

Set $a_1 = a$, $b_1 = b$, and for each $n$ let $m_n = \frac{a_n+b_n}{2}$ be the midpoint. Then:

- if $f(m_n) < y$, set $a_{n+1} = m_n$ and $b_{n+1} = b_n$,
- if $f(m_n) > y$, set $a_{n+1} = a_n$ and $b_{n+1} = m_n$,
- if $f(m_n) = y$, take $c = m_n$ and stop.

The intervals nest, halving each time, so $|b_n - a_n| = \frac{b-a}{2^{n-1}} \to 0$, and by construction $f(a_n) < y < f(b_n)$ throughout. The left endpoints increase and the right endpoints decrease, both bounded, so both converge by [[monotone-convergence|monotone convergence]], and to the same point $c \in [a,b]$ because the gap vanishes.

Continuity now transfers the sandwich from the arguments to the values. Since $a_n \to c$ and $b_n \to c$, the [[continuous-functions#continuity-as-a-limit-of-sequences|sequential characterisation]] gives $f(a_n) \to f(c)$ and $f(b_n) \to f(c)$. The strict inequalities $f(a_n) < y < f(b_n)$ relax to $f(c) \leq y \leq f(c)$ in the limit, which forces $f(c) = y$.

Finally $c \neq a$ and $c \neq b$, since $f(a)$ and $f(b)$ both differ from $y$, so $c \in (a,b)$.
:::

The bisection in that proof is not incidental. It is an algorithm, and it is exactly how root-finding by bisection works in practice: each step halves the bracket containing the solution.

The special case $y = 0$ is the one used most:

$$
f \text{ continuous on } [a,b], \quad f(a) < 0 < f(b) \implies \exists c \in (a,b): f(c) = 0
$$

A continuous function that changes sign has a root in between.

This settles a fact about polynomials. An odd-degree polynomial with real coefficients always has at least one real root, because its two ends run off in opposite directions, so it is negative somewhere and positive somewhere, and the theorem supplies a crossing. Even degree gives no such guarantee: $x^2 + 1$ has no real root at all.

:::example Locating a root
Show that $f(x) = 4x^3 - 6x^2 + 3x - 2$ has a real root in $(1,2)$.

Polynomials are continuous, so the theorem applies. Evaluating at the endpoints:

$$
f(1) = 4 - 6 + 3 - 2 = -1
$$

$$
f(2) = 32 - 24 + 6 - 2 = 12
$$

The sign changes from negative to positive, so there is a $c \in (1,2)$ with $f(c) = 0$. The theorem gives existence and no more: it does not say where $c$ is, nor that it is the only one.
:::

## Extreme value theorem

If $f$ is continuous on a **compact** interval $I = [a,b]$, meaning closed and bounded, then $f$ attains both a global maximum and a global minimum on $I$. There are points $x_{\min}, x_{\max} \in I$ with

$$
f(x_{\min}) \leq f(x) \leq f(x_{\max}) \qquad \forall x \in I
$$

The values attained are the infimum and supremum of the image, so those are not merely approached but reached:

$$
f(x_{\min}) = \inf\{f(x) \mid x \in I\}
\qquad\qquad
f(x_{\max}) = \sup\{f(x) \mid x \in I\}
$$

A consequence is that $f$ is bounded on $I$, and a sharper one is that the image $f(I)$ is itself a closed interval, with the two extreme values as its endpoints. Combined with the intermediate value theorem, which says the image contains everything in between, this pins the image down completely.

Both hypotheses are needed, and they fail in different ways.

- On the **open** interval $(a,b)$, $f(x) = x$ attains no maximum. The supremum is $b$, which is not in the interval.
- On $[0,1)$, $f(x) = x$ has a minimum at $0$ and no maximum. It is perfectly bounded, by $1$, and simply never reaches its supremum. Attainment, not boundedness, is what the missing endpoint costs.
- On the **unbounded** $[0,\infty)$, $f(x) = x^2$ has a minimum at $0$ and no maximum, and here it really is unbounded.

Closing the interval fixes all of it: on $[0,1]$ the function $f(x) = x$ attains its minimum $0$ and its maximum $1$.

:::example An unbounded case
On $I = (0,1]$, which is bounded but not closed, $f(x) = \frac{1}{x}$ has a minimum of $1$ at $x=1$ and no maximum, running off to infinity as $x$ approaches the missing endpoint $0$. The single absent point is enough to break the theorem.
:::

:::proof
Take $f$ continuous on $[a,b]$. The maximum is treated below, and the minimum follows by applying the same argument to $-f$.

**Boundedness first.** Suppose $f$ were unbounded above. Then for each $n$ there is an $x_n \in [a,b]$ with $f(x_n) > n$. Since $[a,b]$ is closed and bounded, [[cauchy-sequences#the-bolzano-weierstrass-theorem|Bolzano-Weierstrass]] extracts a convergent subsequence $x_{n_k} \to x^*$, and the limit stays in $[a,b]$ because the interval is closed. Continuity gives

$$
f(x_{n_k}) \to f(x^*)
$$

while $f(x_{n_k}) > n_k \to \infty$. A sequence cannot converge to the real number $f(x^*)$ and diverge to infinity at once, so $f$ is bounded above, and by the same argument below.

**Attainment.** Boundedness makes $M := \sup\{f(x) \mid x \in [a,b]\}$ a finite real number. Because $M$ is the *least* upper bound, nothing below it bounds $f$, so for each $n$ there is an $x_n \in [a,b]$ with

$$
f(x_n) > M - \frac{1}{n}
$$

Bolzano-Weierstrass again gives a convergent subsequence $x_{n_k} \to x_{\max} \in [a,b]$, and continuity gives $f(x_{n_k}) \to f(x_{\max})$. The values are squeezed between $M - \frac{1}{n_k}$ and $M$, so they converge to $M$, and limits are unique:

$$
f(x_{\max}) = M
$$

Both places where the hypotheses enter are visible here. Boundedness of the interval is what lets Bolzano-Weierstrass produce a convergent subsequence, and closedness is what keeps its limit inside the interval where $f$ is defined and continuous.
:::
