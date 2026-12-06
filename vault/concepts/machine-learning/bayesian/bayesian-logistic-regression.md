---
title: Bayesian logistic regression
type: concept
created: 2026-07-29
updated: 2026-07-29
tags: [probability, training, optimization]
status: mature
sources: ["src:d77a89c7f0"]
---

# Bayesian logistic regression

**Bayesian logistic regression** places a posterior distribution over the weights of a logistic classifier. It retains the familiar sigmoid likelihood but represents uncertainty about the decision boundary instead of committing to one fitted weight vector.

For a binary label $y_i\in\{0,1\}$, define

$$
p(y_i=1\mid\mathbf{x}_i,\mathbf{w})
=\sigma(\mathbf{w}^{\top}\mathbf{x}_i),
$$

where

$$
\sigma(a)=\frac{1}{1+e^{-a}}.
$$

The Bernoulli likelihood for one observation is

$$
p(y_i\mid\mathbf{x}_i,\mathbf{w})
=
\sigma(\mathbf{w}^{\top}\mathbf{x}_i)^{y_i}
\left[1-\sigma(\mathbf{w}^{\top}\mathbf{x}_i)\right]^{1-y_i}.
$$

Assuming conditional independence,

$$
p(\mathbf{y}\mid\mathbf{X},\mathbf{w})
=\prod_{i=1}^{n}p(y_i\mid\mathbf{x}_i,\mathbf{w}).
$$

A common prior is

$$
\mathbf{w}\sim\mathcal{N}(\mathbf{0},\alpha^{-1}\mathbf{I}),
$$

where the precision $\alpha$ controls how strongly weights are expected to concentrate near zero.

![A posterior over logistic-regression weights induces uncertainty about the classification boundary.](../../../assets/bayesian-logistic-regression/posterior-classifier.jpg)

## The posterior is not conjugate

Bayes' rule gives

$$
p(\mathbf{w}\mid\mathbf{X},\mathbf{y})
=
\frac{
p(\mathbf{y}\mid\mathbf{X},\mathbf{w})p(\mathbf{w})
}{
p(\mathbf{y}\mid\mathbf{X})
}.
$$

The evidence is

$$
p(\mathbf{y}\mid\mathbf{X})
=
\int
p(\mathbf{y}\mid\mathbf{X},\mathbf{w})p(\mathbf{w})
\,d\mathbf{w}.
$$

Unlike the Gaussian likelihood in [[bayesian-linear-regression]], the sigmoid Bernoulli likelihood is not conjugate to a Gaussian prior. The likelihood times prior is not Gaussian, and the evidence integral has no general closed form.

This small change in likelihood marks the boundary between exact and approximate Bayesian inference. Common choices are:

- [[laplace-approximation]], which fits a local Gaussian around the posterior mode
- [[variational-inference]], which globally optimizes a tractable approximation
- Markov chain Monte Carlo, which approximates posterior expectations with correlated samples

## MAP estimation

Even when the normalized posterior is unavailable, its mode can be found because the evidence is constant in $\mathbf{w}$. The log-posterior is

$$
\log p(\mathbf{w}\mid\mathcal{D})
=
\sum_{i=1}^{n}
\left[
y_i\log\sigma(a_i)
+(1-y_i)\log(1-\sigma(a_i))
\right]
-
\frac{\alpha}{2}\mathbf{w}^{\top}\mathbf{w}
+C,
$$

where $a_i=\mathbf{w}^{\top}\mathbf{x}_i$.

Equivalently, the MAP estimate minimizes regularized binary cross-entropy:

$$
\hat{\mathbf{w}}_{\mathrm{MAP}}
=
\arg\min_{\mathbf{w}}
\left[
-\sum_{i=1}^{n}
\log p(y_i\mid\mathbf{x}_i,\mathbf{w})
+
\frac{\alpha}{2}\|\mathbf{w}\|_2^2
\right].
$$

The gradient of the negative log-posterior is

$$
\nabla L(\mathbf{w})
=
\mathbf{X}^{\top}(\boldsymbol{\pi}-\mathbf{y})
+alpha\mathbf{w},
$$

where

$$
\pi_i=\sigma(\mathbf{w}^{\top}\mathbf{x}_i).
$$

The Hessian is

$$
\nabla^2 L(\mathbf{w})
=
\mathbf{X}^{\top}\mathbf{R}\mathbf{X}
+alpha\mathbf{I},
$$

with

$$
\mathbf{R}
=\operatorname{diag}
\left(
\pi_i(1-\pi_i)
\right).
$$

Since $0<\pi_i(1-\pi_i)\le1/4$ and $\alpha>0$, the objective is strictly convex when the prior covers all weight directions. Newton's method or iteratively reweighted least squares can therefore find the unique MAP solution.

Points near $\pi_i=1/2$ receive the largest scalar curvature weight. Their total information also depends on the direction and magnitude of $\mathbf{x}_i$, which enters through $\mathbf{x}_i\mathbf{x}_i^{\top}$.

## Posterior prediction

A plug-in classifier uses only the MAP weights:

$$
p(y_*=1\mid\mathbf{x}_*,\mathcal{D})
\approx
\sigma(\hat{\mathbf{w}}_{\mathrm{MAP}}^{\top}\mathbf{x}_*).
$$

Full Bayesian prediction averages over plausible weights:

$$
p(y_*=1\mid\mathbf{x}_*,\mathcal{D})
=
\int
\sigma(\mathbf{w}^{\top}\mathbf{x}_*)
 p(\mathbf{w}\mid\mathcal{D})
\,d\mathbf{w}.
$$

This integral is also intractable in general. Once an approximate posterior $q(\mathbf{w})$ is available, it can be estimated by Monte Carlo:

$$
p(y_*=1\mid\mathbf{x}_*,\mathcal{D})
\approx
\frac{1}{S}\sum_{s=1}^{S}
\sigma((\mathbf{w}^{(s)})^{\top}\mathbf{x}_*),
\qquad
\mathbf{w}^{(s)}\sim q(\mathbf{w}).
$$

Averaging probabilities is not the same as applying the sigmoid to the average logit:

$$
\mathbb{E}[\sigma(A)]
\ne
\sigma(\mathbb{E}[A]).
$$

The difference grows when the posterior is uncertain. That is precisely when a point estimate is least adequate.

## Uncertainty and separation

In ordinary unregularized logistic regression, linearly separable data can drive the likelihood toward its supremum as $\|\mathbf{w}\|\to\infty$. A proper Gaussian prior prevents this divergence by penalizing extreme weights and yields a proper posterior under ordinary conditions.

Posterior uncertainty is directional. If the training data constrain some combinations of coefficients but leave others ambiguous, the posterior can be narrow in one direction and broad in another. Inputs aligned with broad directions produce greater epistemic uncertainty.

The model still has limitations. A linear log-odds function may be misspecified, the Gaussian prior may be inappropriate, and posterior approximation can understate uncertainty. Bayesian treatment quantifies uncertainty within the assumed model. It does not automatically include uncertainty about the model class itself.

This page isolates the complete logistic-regression model and its MAP and predictive calculations from the original variational-inference note. The approximation methods now follow as separate concepts instead of being mixed with the model definition.
