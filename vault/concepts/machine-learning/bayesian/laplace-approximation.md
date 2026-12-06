---
title: Laplace approximation
type: concept
created: 2026-07-29
updated: 2026-07-29
tags: [probability, linear-algebra, optimization]
status: mature
sources: ["src:d77a89c7f0"]
---

# Laplace approximation

The **Laplace approximation** replaces a smooth probability density by a Gaussian fitted at one of its modes. In Bayesian inference, it turns an intractable posterior into a local Gaussian whose mean is the MAP estimate and whose covariance is the inverse local curvature.

Let the unnormalized posterior be

$$
p(\boldsymbol{\theta}\mid\mathcal{D})
\propto
p(\mathcal{D}\mid\boldsymbol{\theta})p(\boldsymbol{\theta}).
$$

Define its log up to an additive constant:

$$
g(\boldsymbol{\theta})
=
\log p(\mathcal{D}\mid\boldsymbol{\theta})
+
\log p(\boldsymbol{\theta}).
$$

Let

$$
\hat{\boldsymbol{\theta}}
=
\arg\max_{\boldsymbol{\theta}}g(\boldsymbol{\theta}).
$$

At an interior differentiable mode,

$$
\nabla g(\hat{\boldsymbol{\theta}})=\mathbf{0}.
$$

## Taylor expansion at the mode

A second-order Taylor expansion around $\hat{\boldsymbol{\theta}}$ gives

$$
\begin{aligned}
g(\boldsymbol{\theta})
\approx{}&
g(\hat{\boldsymbol{\theta}})
+
(\boldsymbol{\theta}-\hat{\boldsymbol{\theta}})^{\top}
\nabla g(\hat{\boldsymbol{\theta}}) \\
&+
\frac{1}{2}
(\boldsymbol{\theta}-\hat{\boldsymbol{\theta}})^{\top}
\mathbf{H}
(\boldsymbol{\theta}-\hat{\boldsymbol{\theta}}),
\end{aligned}
$$

where

$$
\mathbf{H}
=
\nabla^2g(\hat{\boldsymbol{\theta}}).
$$

The gradient term vanishes at the mode. A strict local maximum has negative-definite Hessian, so define the positive-definite precision

$$
\boldsymbol{\Lambda}
=-\mathbf{H}.
$$

Then

$$
g(\boldsymbol{\theta})
\approx
 g(\hat{\boldsymbol{\theta}})
-
\frac{1}{2}
(\boldsymbol{\theta}-\hat{\boldsymbol{\theta}})^{\top}
\boldsymbol{\Lambda}
(\boldsymbol{\theta}-\hat{\boldsymbol{\theta}}).
$$

Exponentiating produces the Gaussian form

$$
p(\boldsymbol{\theta}\mid\mathcal{D})
\approx
q_{\mathrm{Lap}}(\boldsymbol{\theta})
=
\mathcal{N}
\left(
\boldsymbol{\theta}\mid
\hat{\boldsymbol{\theta}},
\boldsymbol{\Lambda}^{-1}
\right).
$$

![Laplace approximation matches the height and curvature of a target density at a mode.](../../../assets/laplace-approximation/local-gaussian.png)

The approximation reads local curvature as uncertainty. A sharply curved log-posterior yields small variance. A flat direction yields large variance.

![The inverse negative Hessian converts sharp curvature into small covariance and shallow curvature into large covariance.](../../../assets/laplace-approximation/curvature-and-covariance.png)

:::warning Singular curvature
Positive semidefiniteness is not enough to define a full covariance. If $-\mathbf{H}$ has zero eigenvalues, its inverse does not exist. One must add damping, impose a proper prior, restrict the approximation to identifiable directions, or use a generalized approximation whose singularity is handled explicitly.
:::

## Normalizing integral

Laplace's method also approximates integrals. For

$$
Z=\int e^{g(\boldsymbol{\theta})}\,d\boldsymbol{\theta},
$$

the quadratic expansion yields

$$
Z
\approx
 e^{g(\hat{\boldsymbol{\theta}})}
(2\pi)^{d/2}
|\boldsymbol{\Lambda}|^{-1/2}.
$$

Taking logs,

$$
\log Z
\approx
 g(\hat{\boldsymbol{\theta}})
+
\frac{d}{2}\log(2\pi)
-
\frac{1}{2}\log|\boldsymbol{\Lambda}|.
$$

In Bayesian model comparison, $Z$ can be the marginal likelihood. The mode term rewards fit. The determinant accounts for the width of the high-density region and supplies a local complexity correction.

## Bayesian logistic regression

For [[bayesian-logistic-regression]], use

$$
\mathbf{w}\sim\mathcal{N}(\mathbf{0},\alpha^{-1}\mathbf{I})
$$

and

$$
\pi_i
=\sigma(\mathbf{w}^{\top}\mathbf{x}_i).
$$

The negative log-posterior is

$$
L(\mathbf{w})
=
-\sum_{i=1}^{n}
\left[
y_i\log\pi_i+(1-y_i)\log(1-\pi_i)
\right]
+
\frac{\alpha}{2}\mathbf{w}^{\top}\mathbf{w}
+C.
$$

Its gradient is

$$
\nabla L(\mathbf{w})
=
\mathbf{X}^{\top}(\boldsymbol{\pi}-\mathbf{y})
+alpha\mathbf{w}.
$$

Define

$$
\mathbf{R}
=\operatorname{diag}
\left(
\pi_i(1-\pi_i)
\right).
$$

The Hessian is

$$
\nabla^2L(\mathbf{w})
=
\mathbf{X}^{\top}\mathbf{R}\mathbf{X}
+alpha\mathbf{I}.
$$

Because $L=-g+C$, this Hessian is the Laplace precision at the MAP solution:

$$
\mathbf{S}_{\mathrm{Lap}}^{-1}
=
\mathbf{X}^{\top}\hat{\mathbf{R}}\mathbf{X}
+alpha\mathbf{I}.
$$

Thus

$$
p(\mathbf{w}\mid\mathcal{D})
\approx
\mathcal{N}
\left(
\mathbf{w}\mid
\hat{\mathbf{w}}_{\mathrm{MAP}},
\mathbf{S}_{\mathrm{Lap}}
\right).
$$

### Finding the mode

Newton's method updates

$$
\mathbf{w}_{t+1}
=
\mathbf{w}_t
-
\left(
\mathbf{X}^{\top}\mathbf{R}_t\mathbf{X}
+alpha\mathbf{I}
\right)^{-1}
\left[
\mathbf{X}^{\top}(\boldsymbol{\pi}_t-\mathbf{y})
+alpha\mathbf{w}_t
\right].
$$

An implementation solves the linear system instead of forming the inverse. Line search or trust-region damping can keep steps stable when the quadratic model is poor far from the optimum.

This update can also be written as **iteratively reweighted least squares**. Observations with $\pi_i$ near $1/2$ have large scalar weights $\pi_i(1-\pi_i)$, while confidently classified points have smaller weights. Their directional influence still depends on $\mathbf{x}_i\mathbf{x}_i^{\top}$.

## Predictive probability

For a new feature vector $\mathbf{x}_*$, the approximate posterior logit

$$
a_*=\mathbf{w}^{\top}\mathbf{x}_*
$$

is Gaussian:

$$
a_*\mid\mathcal{D}
\approx
\mathcal{N}(\mu_a,\sigma_a^2),
$$

with

$$
\mu_a=\hat{\mathbf{w}}_{\mathrm{MAP}}^{\top}\mathbf{x}_*,
\qquad
\sigma_a^2=\mathbf{x}_*^{\top}\mathbf{S}_{\mathrm{Lap}}\mathbf{x}_*.
$$

The predictive class probability is the logistic-Gaussian integral

$$
p(y_*=1\mid\mathbf{x}_*,\mathcal{D})
\approx
\int\sigma(a)\mathcal{N}(a\mid\mu_a,\sigma_a^2)\,da.
$$

This integral lacks a closed form. Monte Carlo uses

$$
a_*^{(s)}\sim\mathcal{N}(\mu_a,\sigma_a^2)
$$

and estimates

$$
p(y_*=1\mid\mathbf{x}_*,\mathcal{D})
\approx
\frac{1}{S}\sum_{s=1}^{S}\sigma(a_*^{(s)}).
$$

A common analytic approximation is

$$
\int\sigma(a)\mathcal{N}(a\mid\mu_a,\sigma_a^2)\,da
\approx
\sigma
\left(
\frac{\mu_a}{\sqrt{1+\pi\sigma_a^2/8}}
\right).
$$

As posterior variance grows, the denominator pulls the probability toward $1/2$. Uncertainty about the logit should reduce classification confidence.

## Strengths and limitations

Laplace approximation is attractive when a reliable mode and Hessian are available. It is deterministic, conceptually direct, and exact for a Gaussian target.

Its limitations follow from its local construction:

- It represents only one mode unless separate local approximations are combined.
- It forces symmetric Gaussian tails even when the posterior is skewed or heavy-tailed.
- It can be poor when important mass lies far from the mode.
- A dense Hessian costs $O(d^2)$ memory and $O(d^3)$ to factor in $d$ parameters.
- Neural-network posteriors contain symmetries, flat directions, and many modes that challenge a single full-rank local Gaussian.

Diagonal, block-diagonal, Kronecker-factored, and low-rank curvature approximations reduce cost but discard some dependencies. Damping can stabilize the solve, though it also changes the approximate posterior.

[[variational-inference]] fits a chosen family by optimizing a global objective rather than matching only the mode's curvature. It is not automatically less overconfident. Reverse KL and restrictive variational families can also underestimate uncertainty.

The Taylor, Gaussian, logistic-Hessian, Newton, and predictive-integral derivations retain the complete Laplace development from the original note, with the conditions for invertible curvature stated explicitly.
