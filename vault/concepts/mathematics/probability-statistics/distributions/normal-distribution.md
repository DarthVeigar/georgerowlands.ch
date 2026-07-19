---
title: Normal Distribution
type: concept
created: 2026-07-03
updated: 2026-07-03
tags: [math, probability]
status: draft
sources: ["src:031f9dd750"]
---

# Normal distribution

The **normal** (or **Gaussian**) distribution is the most important continuous [[random-variables|random variable]] in probability. Its **bell curve** models any quantity that arises as the accumulation of many small independent effects: measurement noise, heights, test scores. The reason it appears everywhere is the [[central-limit-theorem]], which says the sum or average of many independent, identically distributed variables is approximately normal whatever their original distribution (it is also why a [[binomial-distribution]] with large $n$ looks bell-shaped). A normal variable with mean $\mu$ and variance $\sigma^2$ is written $X \sim \mathcal{N}(\mu, \sigma^2)$, with [[random-variables|density]]

$$
f_X(x) = \frac{1}{\sqrt{2\pi\sigma^2}}\exp\!\left(-\frac{(x - \mu)^2}{2\sigma^2}\right)
$$

$$
\mathbb{E}[X] = \mu, \qquad \mathrm{Var}(X) = \sigma^2
$$

The distribution is completely determined by its mean and variance: $\mu$ sets the centre of the symmetric bell, and $\sigma$ its width (larger $\sigma$ is wider and flatter). Its support is all of $\mathbb{R}$, and its CDF has **no closed form** in elementary functions, so it is tabulated or computed numerically.

## Closed under linear combinations

Much of the normal's convenience is that linear operations keep it normal. Shifting and scaling follow from how the [[random-variables|mean and variance]] transform:

$$
X + c \sim \mathcal{N}(\mu + c,\ \sigma^2), \qquad aX \sim \mathcal{N}(a\mu,\ a^2\sigma^2)
$$

and, crucially, the sum of **independent** normals is normal (see [[independence]]):

$$
X_1 \sim \mathcal{N}(\mu_1, \sigma_1^2),\ X_2 \sim \mathcal{N}(\mu_2, \sigma_2^2)\ \text{independent} \implies X_1 + X_2 \sim \mathcal{N}(\mu_1 + \mu_2,\ \sigma_1^2 + \sigma_2^2)
$$

Combining these, **any** linear combination of independent normals is again normal, its mean and variance following the general rules. This **stability** is a large part of why the normal is so central.

## The standard normal

Because we can shift and scale freely, every normal reduces to one reference case, the **standard normal** $Z \sim \mathcal{N}(0, 1)$, via the **z-score**

$$
Z = \frac{X - \mu}{\sigma}
$$

which centres the mean at 0 and rescales the variance to 1. Its density and CDF get their own symbols, $\varphi$ and $\Phi$:

$$
\varphi(z) = \frac{1}{\sqrt{2\pi}}e^{-z^2/2}, \qquad \Phi(z) = \mathbb{P}(Z \leq z)
$$

Any normal probability becomes a standard-normal lookup:

$$
\mathbb{P}(X \leq a) = \Phi\!\left(\frac{a - \mu}{\sigma}\right)
$$

The inverse $\Phi^{-1}$ is the **quantile function**: the value with a given probability below it is $c = \mu + \sigma\,\Phi^{-1}(a)$, used to set thresholds for confidence intervals and outlier cutoffs. (The median is $\Phi^{-1}(0.5) = 0$, giving $c = \mu$.)

:::example Standardizing heights
Student heights are $X \sim \mathcal{N}(175, 10^2)$ cm. The chance a student is under 170 cm standardizes to $z = \frac{170 - 175}{10} = -0.5$, so $\mathbb{P}(X < 170) = \Phi(-0.5) \approx 0.31$, about 31%. To be in the tallest 5% needs $c = 175 + 10\,\Phi^{-1}(0.95) \approx 175 + 10(1.645) = 191.5$ cm.
:::

## The three-sigma rule

A normal's probability is concentrated within a few standard deviations of the mean:

- about **68%** within $\mu \pm \sigma$,
- about **95%** within $\mu \pm 2\sigma$,
- about **99.7%** within $\mu \pm 3\sigma$.

Formally $\mathbb{P}(|X - \mu| < k\sigma) = 2\Phi(k) - 1$, which depends only on $k$, not on $\mu$ or $\sigma$. So a "three-sigma event" has probability about $0.27\%$, which is why deviations beyond $3\sigma$ are flagged as anomalies in quality control.

The generalization to a random vector, with a mean vector and covariance matrix in place of $\mu$ and $\sigma^2$, is the [[multivariate-gaussian]].
