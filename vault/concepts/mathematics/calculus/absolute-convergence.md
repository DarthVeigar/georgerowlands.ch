---
title: Absolute Convergence
type: concept
created: 2026-08-28
updated: 2026-08-28
tags: [math, theory]
status: draft
sources: ["src:4d2a408523"]
---

# Absolute Convergence

A [[convergent-series|series]] can converge for two quite different reasons. Its terms may be small enough that they add up to something finite, or they may be large but arranged so that positives and negatives cancel. Absolute convergence separates the two cases, and almost every convenient property of series belongs to the first one.

A series **converges absolutely** when the series of absolute values converges:

$$
\sum_{n=1}^{\infty} |a_n| \text{ converges}
$$

Absolute convergence implies convergence:

$$
\sum_{n=1}^{\infty} |a_n| \text{ converges} \implies \sum_{n=1}^{\infty} a_n \text{ converges}
$$

The converse fails. A series that converges without converging absolutely is **conditionally convergent**, and it is convergent only by virtue of cancellation.

:::proof
By the [[convergent-series#cauchy-criterion-for-series|Cauchy criterion]]. If $\sum |a_n|$ converges then for every $\varepsilon > 0$ there is an $N$ with $\sum_{k=n}^{m} |a_k| < \varepsilon$ for all $m \geq n \geq N$. The triangle inequality passes this to the original series:

$$
\left|\sum_{k=n}^{m} a_k\right| \leq \sum_{k=n}^{m} |a_k| < \varepsilon
$$

so $\sum a_n$ satisfies the criterion too.
:::

The same inequality survives the limit, so the value of a series never exceeds the value of its absolute version. Writing $S_n = \sum_{k=1}^{n} a_k$ and $T_n = \sum_{k=1}^{n} |a_k|$:

$$
\left|\sum_{k=1}^{\infty} a_k\right| = \left|\lim_{n \to \infty} S_n\right| = \lim_{n \to \infty} |S_n| \leq \lim_{n \to \infty} T_n = \sum_{k=1}^{\infty} |a_k|
$$

or in short, an infinite triangle inequality:

$$
\left|\sum_{n=1}^{\infty} a_n\right| \leq \sum_{n=1}^{\infty} |a_n|
$$

The payoff is robustness. An absolutely convergent series survives operations that a merely convergent one does not: any subseries of it converges, and so does any rearrangement, to the same value. Taking absolute values removes the possibility of cancellation, so nothing depends on the order in which the cancellation happens.

:::example The alternating harmonic series
$$
\sum_{n=1}^{\infty} (-1)^{n+1} \frac{1}{n} = 1 - \frac{1}{2} + \frac{1}{3} - \frac{1}{4} + \dots
$$

Its terms tend to zero, and the series converges, to $\ln(2)$.

Taking absolute values gives the harmonic series, which diverges. So this series is convergent but not absolutely convergent, and it is the standard example of conditional convergence. Its sum exists entirely because of the alternation.
:::

:::example Squares and products of absolutely convergent series
If $\sum a_n$ converges absolutely then so does $\sum a_n^2$.

Absolute convergence forces $a_n \to 0$, so the terms are bounded: there is a $C \in \mathbb{R}$ and an $N$ with $|a_n| \leq C$ for all $n \geq N$. Multiplying that bound by $|a_n|$:

$$
|a_n|^2 \leq C|a_n| \qquad \text{for all } n \geq N
$$

Since $\sum |a_n|$ converges, so does $\sum C|a_n|$, and the [[convergent-series#direct-comparison-test|comparison test]] gives convergence of $\sum |a_n|^2$.

The same argument with a second bounded series $\sum b_n$ gives $|a_n b_n| \leq C|b_n|$, so $\sum a_n b_n$ converges absolutely as well.
:::

## Alternating series test

Conditionally convergent series need a test of their own, since the comparison test requires non-negative terms. The alternating series test is that test for series whose signs strictly alternate.

For a series of the form

$$
\sum_{n=1}^{\infty} (-1)^{n+1} a_n
$$

where the $a_n$ all have the same sign, the absolute values are eventually decreasing, $|a_{n+1}| \leq |a_n|$ for all $n \geq N_0$, and $a_n \to 0$, the series converges.

Each term overshoots the eventual sum and the next term corrects back by a smaller amount, so the partial sums close in from alternating sides.

That geometry also bounds the sum. With positive decreasing terms, the sum $S$ is trapped between the first partial sum and the second:

$$
a_1 - a_2 \leq S \leq a_1
$$

since the first term is the largest and every later pair contributes a diminishing correction. For the alternating harmonic series this reads

$$
1 - \frac{1}{2} \leq S \leq 1
\qquad\Longrightarrow\qquad
\frac{1}{2} \leq S \leq 1
$$

which brackets $\ln 2 \approx 0.693$.

:::proof The alternating harmonic series converges
The argument is the odd and even partial sums squeezing together, and it is worth seeing in full because it explains the bracket above.

The odd partial sums decrease. Going two steps takes off $a_{2n}$ and adds back the smaller $a_{2n+1}$:

$$
S_{2n+1} = S_{2n-1} + (a_{2n+1} - a_{2n}), \qquad a_{2n+1} - a_{2n} < 0
$$

The even partial sums increase, by the same computation with the signs the other way:

$$
S_{2n} = S_{2n-2} + (a_{2n-1} - a_{2n}), \qquad a_{2n-1} - a_{2n} > 0
$$

Each is bounded by the other, since every even partial sum sits below every odd one:

$$
a_1 - a_2 = S_2 \leq S_{2n} \leq S_{2n+1} \leq S_1 = a_1
$$

Both are monotone and bounded, so both converge by [[monotone-convergence|monotone convergence]], say to $L_1$ and $L_2$. They differ by a single term, $S_{2n} = S_{2n-1} + a_{2n}$ with $a_{2n} \to 0$, so $L_2 = L_1$.

The odd-indexed and even-indexed [[cauchy-sequences#the-subsequence-criterion|subsequences]] of the partial sums therefore converge to the same limit, and together they exhaust the sequence, so the partial sums converge and the series does too.
:::

## The Riemann rearrangement theorem

A **rearrangement** of $\sum_{n=1}^{\infty} a_n$ is the series $\sum_{n=1}^{\infty} x_n$ where $x_n = a_{f(n)}$ for a bijection $f: \mathbb{N} \to \mathbb{N}$. Every term appears exactly once, in a different order.

For a conditionally convergent series, rearrangement can produce any answer at all. Riemann showed that such a series can be rearranged to converge to any prescribed $L \in \mathbb{R}$, or to diverge to $+\infty$ or $-\infty$.

The alternating harmonic series is the standard illustration. It converges to $\ln 2$ and not absolutely, so its terms can be reordered to sum to $0$, to $100$, or to nothing at all.

The mechanism is that its positive terms alone and its negative terms alone each diverge. So there are always enough positive terms left to push the running total above any target, and always enough negative ones to pull it back below, and alternating between overshooting and undershooting by ever less converges to whatever target was chosen. Absolute convergence is exactly the condition that rules this out, since then neither the positive nor the negative part has infinite reserves to draw on.

### Dirichlet's rearrangement theorem

The positive result completing the picture: if a series converges absolutely, then every rearrangement of it converges, and to the same value.

Together the two theorems say that unconditional summation and absolute convergence are the same property. A series whose sum does not depend on the order of its terms is precisely one that converges absolutely.
