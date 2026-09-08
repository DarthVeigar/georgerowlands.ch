---
title: Convergent Series
type: concept
created: 2026-08-28
updated: 2026-08-28
tags: [math, theory]
status: draft
sources: ["src:4d2a408523"]
---

# Convergent Series

A [[series]] is the sum of the terms of a [[sequences|sequence]], and adding infinitely many numbers is not an operation arithmetic supplies. The definition routes around that by never adding infinitely many things at once. Each partial sum is a finite sum, the partial sums form a sequence, and the series is defined to be the limit of that sequence:

$$
\begin{align*}
\text{Sequence} &: (a_1, a_2, a_3, \dots) \\
\text{Partial sum} &: S_n = \sum_{k=1}^{n} a_k = a_1 + a_2 + \dots + a_n \\
\text{Sequence of partial sums} &: S_1, S_2, S_3, \dots
\end{align*}
$$

The series **converges** when $(S_n)$ [[convergent-sequences|converges]], and its limit is the **sum** or **value** of the series. When $(S_n)$ diverges, so does the series. Every result about sequences is therefore available for series, applied one level up.

## The terms must vanish

$$
\sum_{n=1}^{\infty} a_n \text{ converges} \implies \lim_{n \to \infty} a_n = 0
$$

If the terms do not shrink to nothing, each new one moves the running total by a non-vanishing amount and the partial sums never settle.

The implication runs one way only. Terms tending to zero is **necessary but not sufficient**, and the harmonic series below is the standard witness: its terms vanish and its sum is infinite. Used in reverse the condition is a quick divergence test, since terms that fail to vanish rule out convergence immediately.

## What the opening terms do not decide

Changing where the summation starts cannot turn a convergent series divergent or the reverse, since it only adds or removes finitely many terms. For any $m \geq N_0$:

$$
\sum_{n=N_0}^{\infty} a_n \text{ converges} \iff \sum_{n=m}^{\infty} a_n \text{ converges}
$$

The *value* does change, by exactly the finitely many terms dropped. Convergence is a property of the tail, the value is a property of the whole.

Reordering is a different matter, and a much more delicate one. Rearranging the terms of a series is safe only when the series [[absolute-convergence|converges absolutely]]. For a merely convergent series a rearrangement can be made to converge to any value at all, which is the Riemann rearrangement theorem. So the commutativity of addition, which holds for any finite sum, does not survive the passage to infinity.

## Three series worth knowing

:::example Geometric series
The geometric sequence multiplies by a constant $q \in \mathbb{C}$ at each step, $a_n = q^n$, and as $n \to \infty$:

- $|q| < 1$: the sequence converges to $0$,
- $q = 1$: the sequence is constantly $1$,
- $q = -1$: the sequence alternates between $1$ and $-1$,
- $|q| > 1$: the magnitude grows without bound.

The **geometric series** sums it:

$$
\sum_{k=0}^{\infty} q^k
$$

Its partial sums have a closed form, obtained by subtracting a shifted copy so that everything in the middle cancels:

$$
\begin{align*}
S_n &= 1 + q + q^2 + \dots + q^n \\
q S_n &= \phantom{1 + {}} q + q^2 + \dots + q^n + q^{n+1} \\
S_n - q S_n &= 1 - q^{n+1} \\
S_n &= \frac{1 - q^{n+1}}{1-q}
\end{align*}
$$

For $|q| < 1$ the term $q^{n+1}$ vanishes, and the distance from the candidate limit confirms it:

$$
\left|\frac{1-q^{n+1}}{1-q} - \frac{1}{1-q}\right| = \left|\frac{q^{n+1}}{1-q}\right| \longrightarrow 0
$$

So

$$
\sum_{k=0}^{\infty} q^k = \frac{1}{1-q} \qquad \text{for } |q| < 1
$$

At $q = \frac{1}{2}$ this gives

$$
\sum_{k=0}^{\infty} \left(\frac{1}{2}\right)^k = 1 + \frac{1}{2} + \frac{1}{4} + \frac{1}{8} + \dots = \frac{1}{1 - \frac{1}{2}} = 2
$$

and the tail from $k=1$ onwards, being the whole minus the first term, packs exactly into a unit square:

![A unit square filled by rectangles of area one half, one quarter, one eighth and so on, each halving the remaining space, so the total is exactly one.|400](../../../assets/convergent-series/geometric-square.jpg)

Starting the index at $1$ instead of $0$ shows the earlier point concretely. Convergence is unaffected, the value drops by the removed term $q^0 = 1$:

$$
\sum_{k=1}^{\infty} q^k = \frac{1}{1-q} - 1 = \frac{q}{1-q}
$$

which at $q = \frac{1}{2}$ is $1$ rather than $2$. Removing two more terms leaves $2 - 1 - \frac12 - \frac14 = \frac14$, so

$$
\sum_{k=3}^{\infty} \frac{1}{2^k} = \frac{1}{4}
$$
:::

:::example Harmonic series
$$
\sum_{n=1}^{\infty} \frac{1}{n} = 1 + \frac{1}{2} + \frac{1}{3} + \frac{1}{4} + \dots
$$

The terms are the harmonic sequence, which converges to $0$, so the necessary condition is satisfied. The series still diverges:

$$
\sum_{n=1}^{\infty} \frac{1}{n} = \infty
$$

This is the example that shows the necessary condition is not sufficient.

The reason is that the terms shrink, but not fast enough to stop groups of them from adding up. Two terms after $\frac12$ already replace it:

$$
\frac{1}{2} \leq \frac{1}{3} + \frac{1}{4}
$$

and so do the next four:

$$
\frac{1}{4} \leq \frac{1}{5} + \frac{1}{6} + \frac{1}{7} + \frac{1}{8}
$$

Each doubling of the block length contributes at least another fixed amount, and infinitely many fixed amounts add to infinity.

The same fact is visible against the curve $y = \frac{1}{x}$. Each term $\frac1n$ is the area of a rectangle of width one and height $\frac1n$, and those rectangles cover the region under the curve from $1$ onwards, whose area is unbounded.

![Rectangles of width one and heights one, one half, one third and so on, standing above the curve y equals one over x, so their total area exceeds the unbounded area under the curve.|400](../../../assets/convergent-series/harmonic-rectangles.png)

Turning this comparison into a general test gives the [[improper-integrals#the-integral-test|integral test]].
:::

:::example Telescoping series
$$
\sum_{n=1}^{\infty} \frac{1}{n(n+1)}
$$

Splitting the term into partial fractions reveals what the name refers to:

$$
\frac{1}{n(n+1)} = \frac{1}{n} - \frac{1}{n+1}
$$

Written out, each negative half cancels the positive half of the next term, the way a collapsing telescope shortens:

$$
\left(1 - \frac{1}{2}\right) + \left(\frac{1}{2} - \frac{1}{3}\right) + \left(\frac{1}{3} - \frac{1}{4}\right) + \dots
$$

Only the first term and the trailing negative half survive to the $n$-th partial sum, so

$$
\sum_{n=1}^{\infty} \frac{1}{n(n+1)} = \lim_{n \to \infty} \left(1 - \frac{1}{n+1}\right) = 1
$$

The cancellation is legitimate because it happens inside each finite partial sum, before any limit is taken.
:::

:::warning Infinite sums are not sums
The [[summation#properties|rules for the sum operator]] do not transfer to series unchanged, because a divergent series has no value to manipulate.

The telescoping series is exactly where this bites. It looks as though the split could be performed on the whole series:

$$
\sum_{n=1}^{\infty} \frac{1}{n(n+1)} \ \overset{?}{=}\ \sum_{n=1}^{\infty} \frac{1}{n} - \sum_{n=1}^{\infty} \frac{1}{n+1}
$$

but both series on the right diverge, so the right-hand side is $\infty - \infty$ and means nothing. That the answer $1$ can be recovered from it is an accident of how the terms happen to line up. The same move applied to

$$
0 \ \overset{?}{=}\ \sum_{n=1}^{\infty} 1 - \sum_{n=1}^{\infty} 1
$$

produces $\infty - \infty$ again, and here no answer is recoverable at all.

What makes the telescoping argument valid is that the cancellation is done inside the finite partial sums, where ordinary arithmetic applies, and only then is the limit taken.

Series may be combined term by term only when both converge. Given convergent $\sum_{k=1}^{\infty} a_k$ and $\sum_{k=1}^{\infty} b_k$ and a constant $c \in \mathbb{C}$:

- $\sum_{k=1}^{\infty} c\,a_k = c \sum_{k=1}^{\infty} a_k$
- $\sum_{k=1}^{\infty} (a_k \pm b_k) = \sum_{k=1}^{\infty} a_k \pm \sum_{k=1}^{\infty} b_k$
:::

## Cauchy criterion for series

The [[cauchy-sequences|Cauchy criterion]] applied to the partial sums becomes a statement about blocks of terms. A series converges exactly when every late block sums to something small:

$$
\forall \varepsilon > 0,\ \exists N_\varepsilon \in \mathbb{N}: \left|\sum_{k=n}^{m} a_k\right| < \varepsilon \quad \text{for all } m \geq n \geq N_\varepsilon
$$

Past some point, no stretch of the series, however long, moves the total appreciably.

:::proof
A series converges when its partial sums do, and by the Cauchy criterion for sequences that happens exactly when the partial sums draw together. Writing $S_n = \sum_{k=1}^{n} a_k$, the difference of two partial sums is precisely a block:

$$
|S_m - S_{n-1}| = \left|\sum_{k=1}^{m} a_k - \sum_{k=1}^{n-1} a_k\right| = \left|\sum_{k=n}^{m} a_k\right|
$$

so the two conditions are the same statement.
:::

The necessary condition on the terms drops straight out of it.

:::proof The terms of a convergent series vanish
Apply the criterion with $m = n$, so the block is a single term:

$$
\left|\sum_{k=n}^{n} a_k\right| = |a_n| = |a_n - 0| < \varepsilon \qquad \text{for all } n \geq N_\varepsilon
$$

which is exactly the statement that $(a_n)$ is a null sequence.
:::

## Direct comparison test

The comparison test is the most intuitive of the convergence tests, and it comes from [[monotone-convergence|monotone convergence]] rather than from Cauchy.

Start with a series whose terms are eventually non-negative, $a_n \geq 0$ for all $n \geq k$. Then the partial sums cannot decrease:

$$
S_{n+1} - S_n = a_{n+1} \geq 0
$$

An increasing sequence converges exactly when it is bounded, so for a non-negative series:

$$
\sum_{n=1}^{\infty} a_n \text{ converges} \iff \text{the partial sums are bounded}
$$

That equivalence is what makes comparison work. If a second series dominates the first term by term and has bounded partial sums, the first has bounded partial sums too.

Formally, if $0 \leq a_k \leq b_k$ for all $k$, then

$$
\sum_{n=1}^{\infty} b_n \text{ converges} \implies \sum_{n=1}^{\infty} a_n \text{ converges}
$$

and contrapositively, a smaller series that diverges drags the larger one with it:

$$
\sum_{n=1}^{\infty} a_n \text{ diverges} \implies \sum_{n=1}^{\infty} b_n \text{ diverges}
$$

Non-negativity matters. Without it a series can fail to converge by oscillating rather than by growing, and being dominated says nothing about that.

:::proof
Suppose $\sum b_n$ converges. By the Cauchy criterion, for every $\varepsilon > 0$ there is an $N$ with

$$
\left|\sum_{k=n}^{m} b_k\right| < \varepsilon \qquad \text{for all } m \geq n \geq N
$$

The terms are non-negative so the absolute value can be dropped, and the domination $a_k \leq b_k$ then gives

$$
\left|\sum_{k=n}^{m} a_k\right| = \sum_{k=n}^{m} a_k \leq \sum_{k=n}^{m} b_k < \varepsilon
$$

So $\sum a_n$ satisfies the Cauchy criterion and converges.
:::

Since only the tail decides convergence, the hypothesis need only hold eventually: it is enough that $0 \leq a_k \leq b_k$ for all $k \geq m$, for some $m$. Finitely many misbehaving terms change the value and not the verdict.

:::example The $p$-series
The harmonic series diverges. Squaring the denominator changes the answer:

$$
\sum_{n=1}^{\infty} \frac{1}{n^2}
$$

converges, by comparison with a telescoping series. From $n = 2$ onwards,

$$
k(k-1) \leq k^2 \implies \frac{1}{k^2} \leq \frac{1}{k(k-1)}
$$

which the first few terms make visible:

| $k$ | $\frac{1}{k^2}$ | $\frac{1}{k(k-1)}$ |
|-----|-----------------|--------------------|
| 1   | $1$             | undefined          |
| 2   | $\frac{1}{4}$   | $\frac{1}{2}$      |
| 3   | $\frac{1}{9}$   | $\frac{1}{6}$      |
| 4   | $\frac{1}{16}$  | $\frac{1}{12}$     |
| 5   | $\frac{1}{25}$  | $\frac{1}{20}$     |
| 6   | $\frac{1}{36}$  | $\frac{1}{30}$     |

The dominating series $\sum_{n=2}^{\infty} \frac{1}{n(n-1)}$ telescopes to $1$, so the tail $\sum_{n=2}^{\infty} \frac{1}{n^2}$ converges, and adding back the single term $n=1$ leaves it convergent.

Higher powers follow at once, since $k^3 \geq k^2$ gives $\frac{1}{k^3} \leq \frac{1}{k^2}$ for all $k \geq 1$, so $\sum \frac{1}{n^3}$ converges by comparison with $\sum \frac{1}{n^2}$.

The general pattern is that $\sum_{n=1}^{\infty} \frac{1}{n^p}$ converges for $p > 1$ and diverges for $p \leq 1$. The case $p = \frac{1}{2}$ illustrates the divergent half, comparing downwards to the harmonic series:

$$
\sqrt{n} \leq n \implies \frac{1}{\sqrt{n}} \geq \frac{1}{n}
$$

A series dominating a divergent one diverges, so $\sum \frac{1}{\sqrt n}$ diverges. The full statement for every $p$ is settled on the [[power-series#the-riemann-zeta-function|Riemann zeta function]].
:::

:::example Reciprocal factorials
$$
\sum_{n=1}^{\infty} \frac{1}{n!}
$$

The factorial outgrows any power, so a comparison with $\sum \frac{1}{n^2}$ works. The domination only starts at $n = 4$, where $4! = 24$ first exceeds $4^2 = 16$:

$$
\frac{1}{n!} \leq \frac{1}{n^2} \qquad \text{for all } n \geq 4
$$

That is enough, since the tail decides. The three earlier terms change the value and not the verdict, so the series converges.

A sharper comparison replaces every factor after the second by $2$, which only shrinks the product:

$$
k! = 1 \cdot 2 \cdot 3 \cdots k \geq 1 \cdot 2 \cdot 2 \cdots 2 = 2^{k-1} \qquad \text{for all } k \geq 2
$$

so $\frac{1}{k!} \leq \frac{1}{2^{k-1}}$ from $k = 2$ onwards, and the dominating tail $\sum_{n=2}^{\infty} \frac{1}{2^{n-1}}$ is a geometric series with ratio $\frac{1}{2}$. The bound this gives is close: the true value is $e - 1$.
:::
