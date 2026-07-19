---
title: Central Limit Theorem
type: concept
created: 2026-07-03
updated: 2026-07-03
tags: [math, probability, theory]
status: draft
sources: ["src:bec9bf0412"]
---

# Central limit theorem

The [[law-of-large-numbers]] says the sample mean $\bar S_n$ closes in on the true mean $\mu$. The **central limit theorem** (CLT) answers the next question: *how* does it fluctuate on the way? Its remarkable answer is that the fluctuations are **normal**, whatever distribution the data came from. This is why the [[normal-distribution|normal distribution]] appears everywhere: any quantity built as a sum of many small independent effects is approximately Gaussian.

## The fluctuations shrink like 1/√n

Start with the transparent case where the $X_i$ are already normal with mean $\mu$ and variance $\sigma^2$. Since sums of independent normals are normal (see [[normal-distribution]]), the sample mean is exactly

$$
\bar S_n \sim \mathcal{N}\!\left(\mu,\ \frac{\sigma^2}{n}\right)
$$

Its standard deviation is $\sigma/\sqrt{n}$, so the typical distance from $\mu$ shrinks like $1/\sqrt{n}$: at $\sigma = 1$, going from $n = 100$ to $n = 10000$ tightens the spread from $0.1$ to $0.01$. The average not only converges, it converges at a knowable rate.

## Standardizing to a fixed limit

The spread of $\bar S_n$ collapses to zero, so to see a **non-degenerate limit** we have to zoom in, rescaling the fluctuations to keep them a fixed size. Since they are of order $\sigma/\sqrt{n}$, we divide by exactly that, which is the same as **centering the sum and dividing by its standard deviation** $\sigma\sqrt{n}$:

$$
Z_n = \frac{\bar S_n - \mu}{\sigma/\sqrt{n}} = \frac{S_n - n\mu}{\sigma\sqrt{n}}, \qquad S_n = \sum_{i=1}^n X_i
$$

By construction $Z_n$ has mean $0$ and variance $1$ for every $n$, which is the point of the rescaling: it holds the distribution still (neither collapsing to a spike nor spreading to nothing) so a limiting shape can emerge.

## The theorem

For **any** i.i.d. sequence with finite mean $\mu$ and finite variance $\sigma^2$, the standardized sum converges **in distribution** (see [[convergence-of-random-variables]]) to the standard normal:

$$
Z_n = \frac{S_n - n\mu}{\sigma\sqrt{n}} \;\xrightarrow{d}\; Z \sim \mathcal{N}(0, 1), \qquad \mathbb{P}(Z_n \leq x) \to \Phi(x)
$$

The original distribution of the $X_i$ is washed out entirely, leaving only its mean and variance. Equivalently, for large $n$ the sum is approximately $S_n \approx \mathcal{N}(n\mu, n\sigma^2)$ and the mean is $\bar S_n \approx \mathcal{N}(\mu, \sigma^2/n)$.

:::example A 95% range for a sum
Since $\mathbb{P}(Z \in [-2, 2]) \approx 0.954$ for a standard normal, the CLT says that for large $n$ the sum lands within two standard deviations of $n\mu$ about $95\%$ of the time:

$$
\mathbb{P}\big(n\mu - 2\sigma\sqrt{n} \leq S_n \leq n\mu + 2\sigma\sqrt{n}\big) \approx 0.954
$$

a ready-made confidence range of width $4\sigma\sqrt{n}$ around $n\mu$, no matter what the underlying $X_i$ look like.
:::

## The de Moivre-Laplace theorem

The historical first case of the CLT is the [[binomial-distribution|binomial]], which is a sum of $n$ [[bernoulli-distribution|Bernoulli]]$(p)$ trials. For large $n$ it is well approximated by a normal with the matching mean and variance, $\mathrm{Bin}(n, p) \approx \mathcal{N}(np,\ np(1-p))$, a good approximation once $n > \tfrac{9}{p(1-p)}$. Because a discrete count is being fit by a continuous curve, accuracy improves with a **continuity correction** that widens the interval by half a unit at each end:

$$
\mathbb{P}(a \leq X \leq b) \approx \Phi\!\left(\frac{b + \tfrac12 - np}{\sqrt{np(1-p)}}\right) - \Phi\!\left(\frac{a - \tfrac12 - np}{\sqrt{np(1-p)}}\right)
$$

:::example Sixes in 1000 rolls
Roll a fair die 1000 times; how likely are between 150 and 200 sixes? Here $X \sim \mathrm{Bin}(1000, \tfrac16)$ with $np \approx 166.7$ and $np(1-p) \approx 138.9$, so $\sqrt{np(1-p)} \approx 11.79$. With the continuity correction,

$$
\mathbb{P}(150 \leq X \leq 200) \approx \Phi\!\left(\frac{200.5 - 166.7}{11.79}\right) - \Phi\!\left(\frac{149.5 - 166.7}{11.79}\right) = \Phi(2.87) - \Phi(-1.46) \approx 0.925
$$

matching the exact binomial value of $0.9265$ to three decimals.
:::
