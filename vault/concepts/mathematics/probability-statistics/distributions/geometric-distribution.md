---
title: Geometric Distribution
type: concept
created: 2026-07-03
updated: 2026-07-03
tags: [math, probability]
status: draft
sources: ["src:031f9dd750"]
---

# Geometric distribution

Where the [[binomial-distribution]] fixes the number of trials and counts successes, the **geometric distribution** flips the question: how many independent [[bernoulli-distribution|Bernoulli]] trials until the **first** success? It is the "waiting time" distribution for a repeated experiment. Writing $X \sim \mathrm{Geom}(p)$, the variable takes values in $\{1, 2, 3, \ldots\}$, the trial on which the first success lands.

Reaching the first success on trial $k$ means $k - 1$ failures followed by one success, so by independence

$$
\mathbb{P}(X = k) = (1-p)^{k-1}\, p
$$

Its CDF and **survival function** follow from the geometric series (hence the name), where $X > k$ means the first $k$ trials all failed:

$$
F_X(k) = \mathbb{P}(X \leq k) = 1 - (1-p)^k, \qquad \mathbb{P}(X > k) = (1-p)^k
$$

A success is almost sure: $\mathbb{P}(X = \infty) = \lim_{k\to\infty}(1-p)^k = 0$.

## Mean and variance

$$
\mathbb{E}[X] = \frac{1}{p}, \qquad \mathrm{Var}(X) = \frac{1-p}{p^2}
$$

The mean is cleanest from the survival function via the tailsum $\mathbb{E}[X] = \sum_{k\geq 1}\mathbb{P}(X \geq k)$, a geometric series:

$$
\mathbb{E}[X] = \sum_{k=1}^{\infty} (1-p)^{k-1} = \frac{1}{1 - (1-p)} = \frac{1}{p}
$$

Intuitively, if success is rare you wait long: $p = 0.2$ gives an average of $5$ trials, $p = 0.5$ gives $2$.

## Memorylessness

The geometric distribution is the only discrete distribution that is **memoryless** (the discrete **Markov property**): having already waited $n$ failures does not change how much longer you must wait.

$$
\mathbb{P}(X > m + n \mid X > n) = \mathbb{P}(X > m)
$$

:::proof
Using the survival function $\mathbb{P}(X > k) = (1-p)^k$ and the definition of conditional probability,

$$
\mathbb{P}(X > m+n \mid X > n) = \frac{\mathbb{P}(X > m+n)}{\mathbb{P}(X > n)} = \frac{(1-p)^{m+n}}{(1-p)^n} = (1-p)^m = \mathbb{P}(X > m)
$$

The past failures are forgotten: each trial is a fresh start.
:::

The continuous analogue of this waiting-time-with-no-memory is the [[exponential-distribution]].

:::example Free throws
A player makes each free throw with probability $p = 0.3$. The chance the first make comes on the 4th attempt is

$$
\mathbb{P}(X = 4) = (0.7)^3 (0.3) \approx 0.103
$$

and the expected number of attempts until a make is $1/0.3 \approx 3.33$.
:::
