---
title: Multivariate Gaussian
type: concept
created: 2026-07-03
updated: 2026-07-28
tags: [math, probability, linear-algebra]
status: draft
sources: ["src:04fb52557e"]
---

# Multivariate Gaussian

The **multivariate Gaussian** (or multivariate normal) is the [[normal-distribution|normal distribution]] lifted to a **random vector** $\mathbf{X} = (X_1, \ldots, X_n)^\top$. It is the default model for the [[joint-distributions|joint distribution]] of many continuous variables, because it stays tractable in high dimensions where a general discrete joint distribution becomes impossible.

## The curse of dimensionality

A general joint distribution over $n$ variables is unaffordable. For $n$ binary variables the joint has $2^n$ outcomes, needing $2^n - 1$ free probabilities: a tiny $10 \times 10$ binary image would take $2^{100} - 1$ parameters to specify. Worse, inference compounds the cost, since a marginal $\mathbb{P}(X_1) = \sum_{x_2}\cdots\sum_{x_n}\mathbb{P}(X_1, x_2, \ldots, x_n)$ sums over exponentially many terms. This exponential blow-up in parameters and computation is the **curse of dimensionality**, and it is why we reach for a distribution described by a handful of parameters instead.

## The distribution

A random vector $\mathbf{X} \in \mathbb{R}^n$ is multivariate normal, $\mathbf{X} \sim \mathcal{N}(\boldsymbol{\mu}, \boldsymbol{\Sigma})$, if its density is

$$
\mathcal{N}(\mathbf{x};\, \boldsymbol{\mu}, \boldsymbol{\Sigma}) = \frac{1}{\sqrt{(2\pi)^n \det(\boldsymbol{\Sigma})}}\exp\!\left(-\tfrac12 (\mathbf{x} - \boldsymbol{\mu})^\top \boldsymbol{\Sigma}^{-1}(\mathbf{x} - \boldsymbol{\mu})\right)
$$

It is pinned down by just two parameters:

- the **mean vector** $\boldsymbol{\mu} \in \mathbb{R}^n$, with $\mu_i = \mathbb{E}[X_i]$, the center of the cloud;
- the **covariance matrix** $\boldsymbol{\Sigma} \in \mathbb{R}^{n\times n}$, with $\Sigma_{ij} = \mathrm{Cov}(X_i, X_j)$ (see [[covariance]]), whose diagonal $\Sigma_{ii} = \mathrm{Var}(X_i)$ gives the per-variable spreads and whose off-diagonals set the tilt.

The [[quadratic-forms|quadratic form]] $(\mathbf{x} - \boldsymbol{\mu})^\top \boldsymbol{\Sigma}^{-1}(\mathbf{x} - \boldsymbol{\mu})$ is a squared, covariance-weighted distance from the mean (a Mahalanobis distance), and its level sets are **ellipses** oriented by $\boldsymbol{\Sigma}$.

![Bivariate Gaussians: with Σ = I the contours are circles; adding off-diagonal covariance tilts and stretches them into ellipses.|560](../../../../assets/multivariate-gaussian/covariance-shapes.png)

Crucially the parameter count grows only **quadratically**: $\boldsymbol{\mu}$ has $n$ entries, and $\boldsymbol{\Sigma}$ is symmetric so it has $\tfrac{n(n+1)}{2}$ free entries, a total of $O(n^2)$ versus the exponential discrete count.

### Covariance structure

$\boldsymbol{\Sigma}$ is always **symmetric** ($\mathrm{Cov}(X_i, X_j) = \mathrm{Cov}(X_j, X_i)$) and **[[matrix-definiteness|positive semi-definite]]**: for any $\mathbf{v}$, $\mathbf{v}^\top\boldsymbol{\Sigma}\mathbf{v} = \mathrm{Var}(\mathbf{v}^\top\mathbf{X}) \geq 0$, since it is the [[variance]] of a real combination. The density needs $\boldsymbol{\Sigma}$ **[[matrix-inverse|invertible]]**, which for a symmetric matrix means **positive definite** ($\mathbf{v}^\top\boldsymbol{\Sigma}\mathbf{v} > 0$ for $\mathbf{v} \neq \mathbf{0}$), equivalently all [[eigenvalues-and-eigenvectors|eigenvalues]] strictly positive. A zero eigenvalue would flatten the distribution onto a lower-dimensional subspace (a degenerate Gaussian) where the density is undefined.

The inverse $\boldsymbol{\Lambda} = \boldsymbol{\Sigma}^{-1}$ is the **precision matrix**. Where $\boldsymbol{\Sigma}$ encodes marginal covariance, $\boldsymbol{\Lambda}$ encodes **[[independence|conditional independence]]**: $\Lambda_{ij} = 0$ means $X_i$ and $X_j$ are conditionally independent given all the other variables. The simplest case is the **isotropic** Gaussian $\boldsymbol{\Sigma} = \sigma^2\mathbf{I}$, where the variables are uncorrelated with equal variance and the contours are perfect spheres.

## Uncorrelated implies independent

For general variables, zero covariance does **not** give independence (see [[covariance]]). For **Gaussians it does**, a special and heavily used fact. If $\boldsymbol{\Sigma}$ is diagonal, so is $\boldsymbol{\Sigma}^{-1}$, and the exponent splits into a sum, so the joint density factors into univariate normals:

$$
\mathcal{N}(\mathbf{x};\, \boldsymbol{\mu}, \operatorname{diag}(\sigma_1^2, \ldots, \sigma_n^2)) = \prod_{i=1}^n \frac{1}{\sqrt{2\pi\sigma_i^2}}\exp\!\left(-\frac{(x_i - \mu_i)^2}{2\sigma_i^2}\right) = \prod_{i=1}^n \mathcal{N}(x_i;\, \mu_i, \sigma_i^2)
$$

A joint that factors into marginals is exactly [[independence]], so uncorrelated jointly-Gaussian variables are mutually independent.

## Marginals and conditionals are Gaussian

Both slicing and conditioning a Gaussian return a Gaussian, which is what makes it so convenient. Partition $\mathbf{X}$ into blocks $\mathbf{X}_A, \mathbf{X}_B$ with matching mean blocks and covariance blocks $\boldsymbol{\Sigma}_{AA}, \boldsymbol{\Sigma}_{AB}, \boldsymbol{\Sigma}_{BB}$.

The **marginal** just drops the other block:

$$
\mathbf{X}_A \sim \mathcal{N}(\boldsymbol{\mu}_A,\, \boldsymbol{\Sigma}_{AA})
$$

(cleanest to see via the characteristic function $\phi_{\mathbf{X}}(\mathbf{t}) = \exp(i\mathbf{t}^\top\boldsymbol{\mu} - \tfrac12\mathbf{t}^\top\boldsymbol{\Sigma}\mathbf{t})$, setting the $\mathbf{t}_B$ block to zero).

The **conditional** on an observation $\mathbf{X}_B = \mathbf{x}_B$ is

$$
\mathbf{X}_A \mid \mathbf{X}_B = \mathbf{x}_B \sim \mathcal{N}(\boldsymbol{\mu}_{A\mid B},\, \boldsymbol{\Sigma}_{A\mid B})
$$

$$
\boldsymbol{\mu}_{A\mid B} = \boldsymbol{\mu}_A + \boldsymbol{\Sigma}_{AB}\boldsymbol{\Sigma}_{BB}^{-1}(\mathbf{x}_B - \boldsymbol{\mu}_B), \qquad \boldsymbol{\Sigma}_{A\mid B} = \boldsymbol{\Sigma}_{AA} - \boldsymbol{\Sigma}_{AB}\boldsymbol{\Sigma}_{BB}^{-1}\boldsymbol{\Sigma}_{BA}
$$

Two things to read off. The mean **shifts** toward the observation by an amount set by how correlated the blocks are, $\boldsymbol{\Sigma}_{AB}\boldsymbol{\Sigma}_{BB}^{-1}(\mathbf{x}_B - \boldsymbol{\mu}_B)$; if the blocks are uncorrelated ($\boldsymbol{\Sigma}_{AB} = \mathbf{0}$) it stays put. The covariance **shrinks** by a positive semi-definite amount (observing reduces uncertainty), and, notably, the conditional covariance does **not** depend on the observed value $\mathbf{x}_B$, only on the correlation structure. This all follows by completing the square in the exponent (a Schur-complement identity on $\boldsymbol{\Lambda}$).

![Correlated bivariate Gaussian: observing $X_2$ gives a conditional (purple) with a shifted mean and smaller spread than the marginal (black); with no correlation the conditional would equal the marginal.|560](../../../../assets/multivariate-gaussian/marginal-conditional.png)

## Affine transformations

An **[[linear-transformations|affine map]]** $\mathbf{Y} = \mathbf{A}\mathbf{X} + \mathbf{b}$ (a linear transform plus a shift, the multivariate $Y = aX + b$) keeps a Gaussian Gaussian:

$$
\mathbf{X} \sim \mathcal{N}(\boldsymbol{\mu}, \boldsymbol{\Sigma}) \implies \mathbf{Y} = \mathbf{A}\mathbf{X} + \mathbf{b} \sim \mathcal{N}(\mathbf{A}\boldsymbol{\mu} + \mathbf{b},\ \mathbf{A}\boldsymbol{\Sigma}\mathbf{A}^\top)
$$

:::proof Mean and covariance
By linearity of [[expectation]], $\mathbb{E}[\mathbf{Y}] = \mathbf{A}\boldsymbol{\mu} + \mathbf{b}$. For the covariance the shift cancels,

$$
\mathrm{Cov}(\mathbf{Y}) = \mathbb{E}\big[\mathbf{A}(\mathbf{X}-\boldsymbol{\mu})(\mathbf{X}-\boldsymbol{\mu})^\top\mathbf{A}^\top\big] = \mathbf{A}\,\boldsymbol{\Sigma}\,\mathbf{A}^\top
$$

and the characteristic function confirms the result is still Gaussian.
:::

Two consequences: any scaling of a Gaussian is Gaussian, and the **sum of independent Gaussians** is Gaussian with the means and covariances adding, $\mathbf{X} + \mathbf{Y} \sim \mathcal{N}(\boldsymbol{\mu}_X + \boldsymbol{\mu}_Y,\ \boldsymbol{\Sigma}_X + \boldsymbol{\Sigma}_Y)$, extending the univariate stability of the [[normal-distribution]].

## Conditional linear Gaussian

Because the conditional mean is a *linear* function of the observation, we can also run the construction backwards: a marginal plus a linear-Gaussian conditional builds a joint Gaussian. Take $\mathbf{X}_B \sim \mathcal{N}(\boldsymbol{\mu}_B, \boldsymbol{\Sigma}_{BB})$ and

$$
\mathbf{X}_A = \mathbf{A}\mathbf{X}_B + \mathbf{b} + \boldsymbol{\epsilon}, \qquad \boldsymbol{\epsilon} \sim \mathcal{N}(\mathbf{0}, \boldsymbol{\Sigma}_\epsilon)\ \text{independent}
$$

Then $\mathbf{X}_A \mid \mathbf{X}_B \sim \mathcal{N}(\mathbf{A}\mathbf{X}_B + \mathbf{b}, \boldsymbol{\Sigma}_\epsilon)$ and, since $(\mathbf{X}_B, \boldsymbol{\epsilon})$ is jointly Gaussian and $(\mathbf{X}_A, \mathbf{X}_B)$ is an affine map of it, the full joint is Gaussian too. This **conditional linear Gaussian** template is the backbone of **linear regression** (inputs $\mathbf{X}_B$, targets $\mathbf{X}_A$) and the **Kalman filter** (state $\mathbf{X}_B$, observation $\mathbf{X}_A$).
