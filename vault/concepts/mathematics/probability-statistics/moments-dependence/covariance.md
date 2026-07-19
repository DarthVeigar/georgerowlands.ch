---
title: Covariance
type: concept
created: 2026-07-03
updated: 2026-07-03
tags: [math, probability]
status: draft
sources: ["src:a18d1c4d20"]
---

# Covariance

[[variance|Variance]] measures how one [[random-variables|random variable]] fluctuates. **Covariance** measures how *two* fluctuate **together**: do they tend to be large at the same time, or does one run high when the other runs low? It is the average product of their deviations from their means,

$$
\mathrm{Cov}(X, Y) = \mathbb{E}\big[(X - \mathbb{E}[X])(Y - \mathbb{E}[Y])\big] = \mathbb{E}[XY] - \mathbb{E}[X]\,\mathbb{E}[Y]
$$

the second form following by expanding with linearity of [[expectation]]. Setting $Y = X$ recovers $\mathrm{Cov}(X, X) = \mathrm{Var}(X)$, so covariance generalizes variance to a pair. The **sign** tells the story. When large $X$ pairs with large $Y$ the product of deviations is usually positive (positive covariance). When large $X$ pairs with small $Y$ it is negative. When they move unrelatedly the terms cancel toward zero. (Finite second moments $\mathbb{E}[X^2], \mathbb{E}[Y^2] < \infty$ keep it well-defined, via $2|XY| \leq X^2 + Y^2$.)

Covariance is exactly the cross-term in the variance of a sum:

$$
\mathrm{Var}(X + Y) = \mathrm{Var}(X) + \mathrm{Var}(Y) + 2\,\mathrm{Cov}(X, Y)
$$

## Independence and zero covariance

If $X$ and $Y$ are [[independence|independent]] then $\mathbb{E}[XY] = \mathbb{E}[X]\mathbb{E}[Y]$, so

$$
X, Y \text{ independent} \implies \mathrm{Cov}(X, Y) = 0
$$

The converse **fails**: zero covariance means only *uncorrelated*, not independent. Covariance sees only **linear** association and is blind to nonlinear dependence.

:::example Uncorrelated but dependent
Let $X$ be uniform on $[-1, 1]$ and $Y = X^2$. Then $\mathbb{E}[X] = 0$ and $\mathbb{E}[XY] = \mathbb{E}[X^3] = 0$ by symmetry, so $\mathrm{Cov}(X, Y) = 0$. Yet $Y$ is a deterministic function of $X$, about as dependent as two variables can be. The dependence is purely nonlinear, so covariance cannot detect it.
:::

Covariance carries the units of $X$ times $Y$, which makes its magnitude hard to interpret. Dividing by the two standard deviations removes the scale and gives the [[correlation|Pearson correlation coefficient]],

$$
\rho_{X,Y} = \frac{\mathrm{Cov}(X, Y)}{\sigma_X\,\sigma_Y} \in [-1, 1]
$$

a unitless measure of **linear** relationship: $+1$ and $-1$ are perfect increasing and decreasing linear relations, and $0$ is uncorrelated. Being a normalized covariance, it inherits the same blind spot for nonlinear dependence.

For a random vector the pairwise covariances are collected into a **covariance matrix**, the second parameter of the [[multivariate-gaussian]], where the general "uncorrelated does not imply independent" caveat notably *does* reverse for jointly Gaussian variables.
