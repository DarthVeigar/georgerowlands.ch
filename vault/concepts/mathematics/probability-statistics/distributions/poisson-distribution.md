---
title: Poisson Distribution
type: concept
created: 2026-07-03
updated: 2026-07-03
tags: [math, probability]
status: draft
sources: ["src:031f9dd750"]
---

# Poisson distribution

The **Poisson distribution** models the number of times a **rare** event happens in a fixed interval of time or space, when there are **many** independent chances for it to occur: typos on a page, emails per hour, decays per second, buses per 10 minutes. Writing $X \sim \mathrm{Poi}(\lambda)$, the single parameter $\lambda > 0$ is the **rate**, the average count per interval, and $X$ takes values in $\{0, 1, 2, \ldots\}$:

$$
\mathbb{P}(X = k) = \frac{\lambda^k}{k!}\, e^{-\lambda}
$$

where $k!$ is the [[factorial]].

## From binomial to Poisson

The Poisson is the [[binomial-distribution]] pushed to its limit. Split the interval into $n$ tiny slots, each a Bernoulli trial with success probability $p = \lambda / n$ (so the expected count $np = \lambda$ stays fixed), and let $n \to \infty$:

$$
\binom{n}{k}\Big(\frac{\lambda}{n}\Big)^k\Big(1 - \frac{\lambda}{n}\Big)^{n-k}
= \underbrace{\frac{n(n-1)\cdots(n-k+1)}{n^k}}_{\to\, 1}\cdot\frac{\lambda^k}{k!}\cdot\underbrace{\Big(1-\frac{\lambda}{n}\Big)^{n}}_{\to\, e^{-\lambda}}\cdot\underbrace{\Big(1-\frac{\lambda}{n}\Big)^{-k}}_{\to\, 1}
\;\xrightarrow{n\to\infty}\; \frac{\lambda^k}{k!}e^{-\lambda}
$$

So the Poisson is what the binomial becomes for a huge number of trials each with a tiny success probability.

:::proof The PMF sums to one
Factoring out $e^{-\lambda}$ leaves the Taylor series for $e^{\lambda}$:

$$
\sum_{k=0}^{\infty} \frac{\lambda^k}{k!} e^{-\lambda} = e^{-\lambda}\sum_{k=0}^{\infty}\frac{\lambda^k}{k!} = e^{-\lambda} e^{\lambda} = 1
$$
:::

## Mean and variance

Both equal the rate:

$$
\mathbb{E}[X] = \lambda, \qquad \mathrm{Var}(X) = \lambda
$$

The mean drops out of the PMF by cancelling one factor of $k$:

$$
\mathbb{E}[X] = \sum_{k=1}^{\infty} k\,\frac{\lambda^k}{k!}e^{-\lambda} = \lambda \sum_{k=1}^{\infty}\frac{\lambda^{k-1}}{(k-1)!}e^{-\lambda} = \lambda
$$

The equal mean and variance is a signature of the Poisson: data with variance far from its mean is a sign the model does not fit.

## Adding Poissons

Independent Poisson counts pool by adding rates. If emails from Alice are $X \sim \mathrm{Poi}(\lambda_1)$ and from Bob $Y \sim \mathrm{Poi}(\lambda_2)$, the total is

$$
X + Y \sim \mathrm{Poi}(\lambda_1 + \lambda_2)
$$

(shown by convolving the PMFs, where the binomial theorem turns the sum into $(\lambda_1 + \lambda_2)^k / k!$).

:::example Misprints on a page
A page has $n = 10^4$ characters, each misprinted with probability $p = 10^{-3}$, so $np = 10$. With $n$ large and $p$ small the count is well approximated by $\mathrm{Poi}(10)$, and the chance of exactly 10 misprints is

$$
\mathbb{P}(X = 10) = \frac{10^{10}}{10!}e^{-10} \approx 0.125
$$

Likewise a bakery with $\lambda = 3$ customers per 10 minutes sees no one in a given 10 minutes with probability $e^{-3} \approx 0.050$.
:::

The waiting **time** between Poisson events (rather than their count) is governed by the [[exponential-distribution]].
