---
title: Constructing Random Variables
type: concept
created: 2026-07-03
updated: 2026-07-03
tags: [math, probability, theory]
status: draft
sources: ["src:031f9dd750"]
---

# Constructing random variables

We usually describe a [[random-variables|random variable]] by its distribution (a PMF, PDF, or CDF) and never mention the underlying [[probability-spaces|probability space]]. Is that legitimate? Given some function $F$ that *looks* like a CDF, is there actually a random variable somewhere whose distribution is exactly $F$? The answer is yes, which is what frees us to work with distributions directly.

Recall the three properties any CDF must have: non-decreasing, right-continuous, and $F(a) \to 0$ as $a \to -\infty$, $F(a) \to 1$ as $a \to +\infty$. The **Kolmogorov existence theorem** says these are also sufficient:

> For any $F: \mathbb{R} \to [0,1]$ with those three properties, there exists a probability space $(\Omega, \mathcal{F}, \mathbb{P})$ and a random variable $X$ on it with $F_X = F$.

So specifying a distribution always corresponds to a genuine random variable, and we may forget the space. The rest of this page shows *how* to build one, which is also exactly how a computer samples from any distribution.

## A canonical source of randomness

Everything can be built from fair coin flips. Take the **canonical space** $\Omega = \{0,1\}^{\mathbb{N}}$ of infinite binary sequences, with the coordinates i.i.d. $\mathrm{Ber}(\tfrac12)$ (see [[bernoulli-distribution]]). From such a sequence $X_1, X_2, \ldots$ build

$$
U = \sum_{n=1}^{\infty} \frac{X_n}{2^n}
$$

This is just the binary expansion $0.X_1 X_2 X_3\ldots$ of a number in $[0,1]$. Since each bit is an independent fair coin, $U$ is [[uniform-distribution|uniform]] on $[0,1]$. A single uniform variable turns out to be enough to generate any distribution.

## Inverse-transform sampling

Given a target CDF $F$, define its **generalized inverse** (the quantile function), which handles flats and jumps in $F$:

$$
F^{-1}(u) = \inf\{x \in \mathbb{R} : F(x) \geq u\}
$$

Then feeding a uniform variable through it produces the target distribution.

:::proof Inverse-transform sampling
Let $U \sim \mathrm{Uniform}(0,1)$ and set $X = F^{-1}(U)$. Because $F^{-1}(u) \leq x$ exactly when $u \leq F(x)$,

$$
\mathbb{P}(X \leq x) = \mathbb{P}(F^{-1}(U) \leq x) = \mathbb{P}(U \leq F(x)) = F(x)
$$

using $\mathbb{P}(U \leq t) = t$ for the uniform. So $X$ has CDF $F$, whatever $F$ is.
:::

This is the standard recipe for simulation: draw a uniform from the random-number generator, push it through $F^{-1}$, and out comes a sample from $F$.

:::example Sampling an exponential
For $X \sim \mathrm{Exp}(\lambda)$ the CDF is $F(x) = 1 - e^{-\lambda x}$. Solving $u = 1 - e^{-\lambda x}$ gives $x = -\tfrac{1}{\lambda}\ln(1-u)$, so

$$
X = -\frac{1}{\lambda}\ln(1 - U)
$$

is [[exponential-distribution|exponentially distributed]]. (Since $1 - U$ is also uniform, $-\tfrac1\lambda \ln U$ works just as well.)
:::
