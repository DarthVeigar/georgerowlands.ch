---
title: Binomial Distribution
type: concept
created: 2026-07-03
updated: 2026-07-26
tags: [math, probability]
status: draft
sources: ["src:031f9dd750"]
---

# Binomial distribution

The **binomial distribution** counts the number of successes in $n$ **independent** [[bernoulli-distribution|Bernoulli]] trials, each with the same success probability $p$. Writing $X \sim \mathrm{Bin}(n, p)$, the variable takes values in $\{0, 1, \ldots, n\}$, and the single-trial case $\mathrm{Bin}(1, p)$ is just $\mathrm{Ber}(p)$.

The probability of exactly $k$ successes multiplies the chance of one specific success/failure pattern, $p^k (1-p)^{n-k}$, by the number of patterns with $k$ successes, which is the [[binomial-coefficient]]:

$$
\mathbb{P}(X = k) = \binom{n}{k} p^k (1-p)^{n-k}
$$

The three factors read as: **choose** which $k$ of the $n$ trials succeed, times the probability those $k$ succeed, times the probability the other $n - k$ fail.

:::proof The PMF sums to one
This is the [[binomial-coefficient|binomial theorem]] in disguise, with $a = p$ and $b = 1-p$:

$$
\sum_{k=0}^{n} \binom{n}{k} p^k (1-p)^{n-k} = \big(p + (1-p)\big)^n = 1^n = 1
$$
:::

## Mean and variance

Because a binomial is a sum of $n$ independent Bernoullis $X = X_1 + \cdots + X_n$, its mean and variance come for free from the [[bernoulli-distribution]] values by linearity and independence (see [[random-variables]]):

$$
\mathbb{E}[X] = \sum_{i=1}^n \mathbb{E}[X_i] = np, \qquad \mathrm{Var}(X) = \sum_{i=1}^n \mathrm{Var}(X_i) = np(1-p)
$$

The mean $np$ matches intuition: 10 flips of a fair coin average 5 heads.

## Large n is bell shaped

Those two numbers are also all that survives as $n$ grows. Being a sum of independent trials, the binomial falls under the [[central-limit-theorem]], and its PMF flattens onto the normal density with the matching mean and variance, $\mathrm{Bin}(n, p) \approx \mathcal{N}(np,\ np(1-p))$. This special case predates the general theorem by two centuries and carries its own name, the **de Moivre-Laplace theorem**, whose derivation starts by feeding [[stirlings-approximation|Stirling's approximation]] into the binomial coefficient above.

## Adding binomials

Two independent binomials with the **same** $p$ combine by pooling their trials:

$$
X \sim \mathrm{Bin}(n_1, p), \ Y \sim \mathrm{Bin}(n_2, p) \implies X + Y \sim \mathrm{Bin}(n_1 + n_2, p)
$$

This is obvious from the Bernoulli view ($n_1 + n_2$ trials in total) and can also be shown by convolving the PMFs, where the sum $\sum_j \binom{n_1}{j}\binom{n_2}{k-j} = \binom{n_1+n_2}{k}$ collapses by [[binomial-coefficient|Vandermonde's identity]].

:::example Guessing a multiple-choice exam
Ten questions, four options each, answered by pure guessing: each is $\mathrm{Ber}(\tfrac14)$, so the number correct is $X \sim \mathrm{Bin}(10, 0.25)$. The chance of exactly 6 right (a passing 60%) is

$$
\mathbb{P}(X = 6) = \binom{10}{6}(0.25)^6(0.75)^4 \approx 0.016
$$

about $1.6\%$, so studying pays off. (The chance of *at least* 6 is a little higher, summing $k = 6, \ldots, 10$.)
:::
