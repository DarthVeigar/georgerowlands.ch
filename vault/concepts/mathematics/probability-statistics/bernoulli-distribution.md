---
title: Bernoulli Distribution
type: concept
created: 2026-07-03
updated: 2026-07-03
tags: [math, probability]
status: draft
sources: ["src:031f9dd750"]
---

# Bernoulli distribution

The **Bernoulli distribution** is the simplest non-trivial [[random-variables|random variable]]: a single trial with two outcomes, **success** (1) and **failure** (0). It is the distribution of one [[probability-spaces|Bernoulli experiment]], and every other distribution on this track is built from it. We write $X \sim \mathrm{Ber}(p)$, where $p \in [0,1]$ is the success probability.

$$
\mathbb{P}(X = 1) = p, \qquad \mathbb{P}(X = 0) = 1 - p
$$

so the PMF is $p_X(1) = p$, $p_X(0) = 1-p$, and $0$ elsewhere. A Bernoulli variable is exactly the indicator of the success event, which is why indicators and Bernoullis are interchangeable. The CDF is the two-step staircase

$$
F_X(a) = \begin{cases} 0 & a < 0 \\ 1 - p & 0 \leq a < 1 \\ 1 & a \geq 1 \end{cases}
$$

## Mean and variance

Both follow directly from the two-value definition:

$$
\mathbb{E}[X] = 1 \cdot p + 0 \cdot (1-p) = p
$$

Since $X^2 = X$ (as $0^2 = 0$ and $1^2 = 1$), we also have $\mathbb{E}[X^2] = p$, so

$$
\mathrm{Var}(X) = \mathbb{E}[X^2] - (\mathbb{E}[X])^2 = p - p^2 = p(1-p)
$$

The variance is largest at $p = \tfrac12$ (maximum uncertainty) and vanishes at $p = 0$ or $p = 1$ (a sure outcome does not vary).

:::example Penalty kick
A striker who scores 80% of penalties is a Bernoulli trial $X \sim \mathrm{Ber}(0.8)$, with $1$ for a goal and $0$ for a miss. The expected outcome is $0.8$ and the variance is $0.8 \cdot 0.2 = 0.16$.
:::

:::note Rademacher distribution
A close relative is the **Rademacher distribution**, a Bernoulli rescaled to take $-1$ and $+1$ with equal probability $\tfrac12$. It has mean $0$ and variance $1$, and shows up as a random sign.
:::

Summing $n$ independent $\mathrm{Ber}(p)$ trials counts total successes and gives the [[binomial-distribution]], so a Bernoulli is the $n = 1$ case of the binomial.
