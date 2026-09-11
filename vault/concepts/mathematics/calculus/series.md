---
title: Series
type: concept
created: 2026-08-28
updated: 2026-08-28
tags: [math]
status: draft
sources: ["src:e58f4f9805"]
---

# Series

A series is what a [[sequences|sequence]] becomes when its terms are added together. The idea carries well beyond calculus, into physics, engineering and computer science, because so many quantities are naturally described as an accumulation of small contributions.

The building block is the partial sum. The **$n$-th partial sum** of a sequence $a_1, a_2, a_3, \dots$ is the total of its first $n$ terms:

$$
\begin{align*}
S_1 &= a_1 \\
S_2 &= a_1 + a_2 \\
&\ \ \vdots \\
S_n &= a_1 + a_2 + a_3 + \dots + a_n = \sum_{i=1}^{n} a_i
\end{align*}
$$

A sequence with $n$ terms therefore has $n$ partial sums, and the partial sums form a sequence of their own.

A **series** is the sum of the terms of a sequence. For a finite sequence $a_1, \dots, a_n$ it is just the last partial sum:

$$
S = a_1 + a_2 + a_3 + \dots + a_n = \sum_{i=1}^{n} a_i
$$

A finite sequence gives a finite series, and an infinite sequence gives an **infinite series**, written with an infinite upper bound:

$$
S = a_1 + a_2 + a_3 + a_4 + \dots = \sum_{n=1}^{\infty} a_n
$$

The infinite case is the interesting one, and the notation above is a promise rather than a computation. Adding infinitely many numbers is not an operation arithmetic supplies, so the symbol only means something once $S$ is defined as the limit of the partial sums $(S_n)$, which is the subject of [[convergent-series]].

## Arithmetic series

The best known series is the arithmetic one, usually met through a single special case, the Gaussian sum:

$$
\sum_{k=1}^{n} k = 1 + 2 + 3 + \dots + n = \frac{n(n+1)}{2}
$$

This formula is the standard first example of a proof by [[mathematical-induction|induction]].

The general form starts from the **arithmetic sequence**, fixed by a first term $a_1$, a **common difference** $d$, and a number of terms $n$. Each term adds $d$ to the one before:

$$
a_1,\ a_1 + d,\ a_1 + 2d,\ a_1 + 3d,\ \dots
\qquad \text{or simply} \qquad
a_n = a_1 + (n-1)d
$$

The odd numbers and the even numbers are both arithmetic sequences, each with $d = 2$:

$$
1, 3, 5, 7, 9, \dots
\qquad \text{and} \qquad
2, 4, 6, 8, 10, \dots
$$

Summing an arithmetic sequence gives the **arithmetic series**, and it has a closed form for the same reason the Gaussian sum does. Write the sum forwards and then backwards, using the [[summation#properties|reversal property]], and add the two rows:

$$
\begin{align*}
S_n &= a_1 + (a_1 + d) + \dots + \big(a_1 + (n-1)d\big) \\
S_n &= a_n + (a_n - d) + \dots + \big(a_n - (n-1)d\big)
\end{align*}
$$

Every column of that pair totals $a_1 + a_n$, because whatever multiple of $d$ one row gains the other loses. There are $n$ columns, so $2S_n = n(a_1 + a_n)$:

$$
\begin{align*}
S_n &= \frac{n}{2}\left(a_1 + a_n\right) \\
&= \frac{n}{2}\left(2a_1 + (n-1)d\right) \\
&= \frac{n}{2}\left(\text{first term} + \text{last term}\right)
\end{align*}
$$

The pairing is easier seen than described. Laying a rotated copy of the progression on top of the original fills a rectangle, whose area is $n$ times the constant column total, and the series is half of it.

![A staircase of blocks representing the progression, with a rotated faded copy laid on top. The two together fill a rectangle of n columns each totalling the first plus the last term, so the series is half that rectangle.|400](../../../assets/series/arithmetic-series.svg)

Setting $a_1 = 1$, $d = 1$ and $a_n = n$ recovers the Gaussian sum as the special case it is:

$$
S_n = \frac{n}{2}(1 + n) = \frac{n(n+1)}{2} = \sum_{k=1}^{n} k
$$

## Other types of series

The arithmetic series is the one that closes by pairing. Others close, or fail to close, for their own reasons, and each is met where its behaviour is the point. The **geometric**, **harmonic** and **telescoping** series all appear on [[convergent-series]], where they serve as the standard examples of convergence, divergence, and cancellation respectively. A **[[power-series|power series]]** carries a variable rather than fixed terms, which turns a series into a function of $x$. **[[taylor-series|Taylor]]** and **[[fourier-series|Fourier]]** series are both special power-series-style expansions, one built from derivatives at a point and the other from trigonometric terms.
