---
title: Variance
type: concept
created: 2026-07-03
updated: 2026-07-03
tags: [math, probability]
status: draft
sources: ["src:a18d1c4d20"]
---

# Variance and standard deviation

The [[expectation]] locates the center of a [[random-variables|random variable]], but says nothing about how far its values scatter. **Variance** measures that spread: the average squared distance from the mean. With $m = \mathbb{E}[X]$,

$$
\mathrm{Var}(X) = \sigma_X^2 = \mathbb{E}\big[(X - m)^2\big]
$$

Why squared, rather than the more obvious mean absolute deviation $\mathbb{E}|X - m|$? The absolute value has a kink at the mean (not differentiable) and behaves badly under scaling, whereas the square is smooth and algebraically clean. Squaring also weights large deviations more heavily. The price is a change of units, so we take the square root to get back to the original scale, the **standard deviation** $\sigma_X = \sqrt{\mathrm{Var}(X)}$.

A more computable form comes from expanding the square (using linearity and $\mathbb{E}[X] = m$):

$$
\mathrm{Var}(X) = \mathbb{E}[X^2] - (\mathbb{E}[X])^2
$$

:::proof
$$
\mathbb{E}[(X - m)^2] = \mathbb{E}[X^2 - 2mX + m^2] = \mathbb{E}[X^2] - 2m\mathbb{E}[X] + m^2 = \mathbb{E}[X^2] - m^2
$$
:::

This is non-negative because $\mathbb{E}[X^2] \geq (\mathbb{E}[X])^2$. A **constant** has zero variance, $\mathrm{Var}(c) = 0$: it never deviates.

:::example A fair die
With $\mathbb{E}[X] = 3.5$ and $\mathbb{E}[X^2] = \tfrac16(1 + 4 + \cdots + 36) = \tfrac{91}{6}$,

$$
\mathrm{Var}(X) = \tfrac{91}{6} - 3.5^2 \approx 2.917, \qquad \sigma_X \approx 1.71
$$

so a die roll sits about $1.7$ from its mean on average.
:::

## How variance transforms

Shifting a variable slides the whole distribution and leaves the spread untouched, while scaling stretches deviations, so variance picks up the **square** of the scale:

$$
\mathrm{Var}(X + c) = \mathrm{Var}(X), \qquad \mathrm{Var}(\lambda X) = \lambda^2\,\mathrm{Var}(X), \qquad \mathrm{Var}(aX + b) = a^2\,\mathrm{Var}(X)
$$

:::proof (scaling)
With $\mathbb{E}[\lambda X] = \lambda m$, $\ \mathrm{Var}(\lambda X) = \mathbb{E}[(\lambda X - \lambda m)^2] = \lambda^2\,\mathbb{E}[(X-m)^2] = \lambda^2\mathrm{Var}(X)$.
:::

## Variance of a sum

Unlike expectation, variance is **not** linear. For independent variables the variances simply add,

$$
X_1, \ldots, X_n \text{ independent} \implies \mathrm{Var}\Big(\sum_{i=1}^n X_i\Big) = \sum_{i=1}^n \mathrm{Var}(X_i)
$$

:::proof (two variables)
Expanding, $\mathrm{Var}(X_1 + X_2) = \mathrm{Var}(X_1) + \mathrm{Var}(X_2) + 2\,\mathbb{E}[(X_1 - \mathbb{E}X_1)(X_2 - \mathbb{E}X_2)]$. Under independence the cross-term factorizes into $\mathbb{E}[X_1 - \mathbb{E}X_1]\,\mathbb{E}[X_2 - \mathbb{E}X_2] = 0$.
:::

That cross-term is the [[covariance]], so in general $\mathrm{Var}(X + Y) = \mathrm{Var}(X) + \mathrm{Var}(Y) + 2\,\mathrm{Cov}(X, Y)$. Independence only makes it vanish. Additivity gives the [[binomial-distribution|binomial]] variance instantly: a sum of $n$ independent $\mathrm{Ber}(p)$ each with variance $p(1-p)$ gives $\mathrm{Var}(X) = np(1-p)$.
