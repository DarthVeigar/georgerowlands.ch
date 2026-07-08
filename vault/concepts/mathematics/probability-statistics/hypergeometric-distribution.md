---
title: Hypergeometric Distribution
type: concept
created: 2026-07-03
updated: 2026-07-03
tags: [math, probability]
status: draft
sources: ["src:031f9dd750"]
---

# Hypergeometric distribution

The **hypergeometric distribution** counts successes when drawing **without replacement**, which is what sets it apart from the [[binomial-distribution]]. Suppose an urn holds $N$ balls, of which $M$ are "special" (successes), and you draw $n$ without replacement and without regard to order. The number $X$ of special balls drawn is hypergeometric, written $X \sim \mathrm{Hyp}(N, M, n)$.

The count is pure [[combinatorics]]: of the $\binom{N}{n}$ equally likely samples, a sample with exactly $k$ specials chooses $k$ of the $M$ specials and the remaining $n - k$ from the $N - M$ ordinary balls, so with the [[binomial-coefficient]],

$$
\mathbb{P}(X = k) = \frac{\dbinom{M}{k}\dbinom{N-M}{n-k}}{\dbinom{N}{n}}
$$

valid for $k$ between $\max(0,\, n-(N-M))$ and $\min(n, M)$.

## Mean and variance

$$
\mathbb{E}[X] = n\,\frac{M}{N}, \qquad \mathrm{Var}(X) = n\,\frac{M}{N}\Big(1 - \frac{M}{N}\Big)\frac{N-n}{N-1}
$$

Writing $p = M/N$ for the fraction of specials, the mean $np$ is **identical** to the binomial's: on average, drawing $n$ balls gives the same expected count whether or not you replace. The variance, however, carries an extra **finite-population correction** factor $\frac{N-n}{N-1}$, which is less than one. Drawing without replacement makes the count less variable than the binomial $np(1-p)$, because each draw removes a ball and constrains the rest. As the urn grows large ($N \to \infty$ with $p$ fixed) the correction tends to one and the hypergeometric approaches the [[binomial-distribution]]: with a huge population, replacing a ball barely changes the odds.

:::example Lottery (6 from 49)
In a 6-from-49 lottery, the 6 drawn numbers are the "specials" ($N = 49$, $M = 6$), and your ticket picks $n = 6$ numbers. The number of matches is $X \sim \mathrm{Hyp}(49, 6, 6)$. The chance of matching exactly 4 is

$$
\mathbb{P}(X = 4) = \frac{\dbinom{6}{4}\dbinom{43}{2}}{\dbinom{49}{6}} = \frac{15 \cdot 903}{13{,}983{,}816} \approx 0.0969\%
$$
:::
