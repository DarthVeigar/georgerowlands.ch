---
title: Gaussian processes
type: concept
created: 2026-07-29
updated: 2026-07-29
tags: [probability, linear-algebra, theory]
status: mature
sources: ["src:2976937167", "src:5313ef9750"]
---

# Gaussian processes

A **Gaussian process (GP)** is a probability distribution over functions. It extends [[bayesian-linear-regression]] from a finite vector of weights to a function-space model specified directly by a mean function and a [[kernel-methods|kernel]]. Given Gaussian observation noise, its posterior and predictive distribution are available in closed form.

## From weights to functions

Start with a linear model in features:

$$
f(\mathbf{x})
=\mathbf{w}^{\top}\boldsymbol{\phi}(\mathbf{x}),
\qquad
\mathbf{w}\sim\mathcal{N}(\mathbf{0},\mathbf{S}_w).
$$

For inputs $\mathbf{x}_1,\ldots,\mathbf{x}_n$, collect the feature rows into $\boldsymbol{\Phi}$ and the corresponding function values into

$$
\mathbf{f}
=\begin{bmatrix}
f(\mathbf{x}_1)&\cdots&f(\mathbf{x}_n)
\end{bmatrix}^{\top}
=\boldsymbol{\Phi}\mathbf{w}.
$$

A linear transformation of a Gaussian is Gaussian, so

$$
\mathbf{f}
\sim
\mathcal{N}
\left(
\mathbf{0},
\boldsymbol{\Phi}\mathbf{S}_w\boldsymbol{\Phi}^{\top}
\right).
$$

Define

$$
k(\mathbf{x},\mathbf{x}')
=\boldsymbol{\phi}(\mathbf{x})^{\top}
\mathbf{S}_w
\boldsymbol{\phi}(\mathbf{x}').
$$

The covariance matrix above is the Gram matrix $\mathbf{K}$ with $K_{ij}=k(\mathbf{x}_i,\mathbf{x}_j)$. Once the kernel is known, prediction no longer requires an explicit feature map or weight vector. This is the **function-space view**.

## Definition

A stochastic process $f$ is a Gaussian process when every finite collection of its values has a joint [[multivariate-gaussian|Gaussian distribution]]. We write

$$
f\sim\mathcal{GP}(m,k),
$$

where

$$
m(\mathbf{x})=\mathbb{E}[f(\mathbf{x})]
$$

and

$$
k(\mathbf{x},\mathbf{x}')
=\operatorname{Cov}(f(\mathbf{x}),f(\mathbf{x}')).
$$

For any finite set $\mathbf{X}=\{\mathbf{x}_1,\ldots,\mathbf{x}_n\}$,

$$
\mathbf{f}\mid\mathbf{X}
\sim
\mathcal{N}(\mathbf{m},\mathbf{K}),
$$

with $m_i=m(\mathbf{x}_i)$ and $K_{ij}=k(\mathbf{x}_i,\mathbf{x}_j)$.

A zero mean is often used after centering the targets. It does not assert that every sampled function is near zero. The kernel controls the variation and dependence around that mean.

The kernel matrix must be positive semidefinite for every finite input set. Strict positive definiteness is unnecessary. If two GP values have zero covariance, they are independent because the finite collection is jointly Gaussian. That implication is special to joint Gaussianity and is false for arbitrary random variables.

## The kernel is the prior

Choosing a kernel specifies which functions receive high prior probability. An RBF kernel encodes very smooth variation. A Matérn kernel permits rougher functions. Periodic, linear, and composite kernels express other structures. [[kernel-methods]] develops their formulas and composition rules.

![Samples from a GP prior visualize the kinds of functions implied by a kernel before data are observed.](../../../assets/gaussian-processes/prior-samples.png)

Hyperparameters such as signal variance and length scale are not cosmetic. A long length scale couples distant inputs and produces slowly changing samples. A short length scale permits rapid changes. The observation model determines how strongly data override these prior correlations.

## Regression model

Assume latent function values

$$
\mathbf{f}\mid\mathbf{X}
\sim\mathcal{N}(\mathbf{m},\mathbf{K})
$$

and independent homoscedastic observations

$$
y_i=f(\mathbf{x}_i)+\epsilon_i,
\qquad
\epsilon_i\overset{\mathrm{iid}}{\sim}\mathcal{N}(0,\sigma_n^2).
$$

Then

$$
\mathbf{y}\mid\mathbf{X}
\sim
\mathcal{N}
\left(
\mathbf{m},
\mathbf{K}+\sigma_n^2\mathbf{I}
\right).
$$

Let $\mathbf{X}_*$ be $n_*$ test inputs. Define

$$
\mathbf{K}_{**}=k(\mathbf{X}_*,\mathbf{X}_*),
\qquad
\mathbf{K}_*=k(\mathbf{X},\mathbf{X}_*).
$$

Here $\mathbf{K}_*\in\mathbb{R}^{n\times n_*}$. The joint distribution of training observations and latent test values is

$$
\begin{bmatrix}
\mathbf{y}\\
\mathbf{f}_*
\end{bmatrix}
\sim
\mathcal{N}
\left(
\begin{bmatrix}
\mathbf{m}\\
\mathbf{m}_*
\end{bmatrix},
\begin{bmatrix}
\mathbf{K}+\sigma_n^2\mathbf{I} & \mathbf{K}_*\\
\mathbf{K}_*^{\top} & \mathbf{K}_{**}
\end{bmatrix}
\right).
$$

Conditioning this block Gaussian gives the exact posterior.

## Posterior predictive distribution

Define

$$
\mathbf{A}
=\mathbf{K}+\sigma_n^2\mathbf{I}.
$$

The posterior over latent test values is

$$
\mathbf{f}_*\mid\mathbf{X},\mathbf{y},\mathbf{X}_*
\sim
\mathcal{N}(\boldsymbol{\mu}_*,\boldsymbol{\Sigma}_*),
$$

where

$$
\boldsymbol{\mu}_*
=
\mathbf{m}_*
+\mathbf{K}_*^{\top}
\mathbf{A}^{-1}
(\mathbf{y}-\mathbf{m}),
$$

$$
\boldsymbol{\Sigma}_*
=
\mathbf{K}_{**}
-\mathbf{K}_*^{\top}
\mathbf{A}^{-1}
\mathbf{K}_*.
$$

The posterior mean is a kernel-weighted combination of residuals. A test point receives a large correction when it is strongly correlated with observed inputs. The posterior covariance is the prior covariance minus the part explained by those observations.

For a scalar test input,

$$
\mu(\mathbf{x}_*)
=m(\mathbf{x}_*)
+\mathbf{k}_*^{\top}\mathbf{A}^{-1}(\mathbf{y}-\mathbf{m}),
$$

$$
\sigma_f^2(\mathbf{x}_*)
=k(\mathbf{x}_*,\mathbf{x}_*)
-\mathbf{k}_*^{\top}\mathbf{A}^{-1}\mathbf{k}_*.
$$

The covariance depends on training locations, kernel hyperparameters, and noise level, but not on the observed target values. This makes it possible to plan measurements before observing their outcomes, a fact used by [[active-learning]].

![Conditioning the GP prior on observations yields a posterior mean and narrower uncertainty near informative data.](../../../assets/gaussian-processes/posterior-inference.png)

### Latent uncertainty versus observation noise

The variance $\sigma_f^2(\mathbf{x}_*)$ describes uncertainty about the latent function. It is epistemic under the assumed GP model. A future noisy observation satisfies

$$
y_*=f_*+\epsilon_*,
$$

so its predictive variance is

$$
\operatorname{Var}(y_*\mid\mathcal{D})
=
\sigma_f^2(\mathbf{x}_*)+\sigma_n^2.
$$

The added $\sigma_n^2$ is aleatoric observation noise. Confusing these two distributions leads to uncertainty bands that are too narrow when predicting measurements or too wide when visualizing the latent function.

### Noiseless limit

When observations are exact, set $\sigma_n^2=0$:

$$
\boldsymbol{\mu}_*
=\mathbf{m}_*+\mathbf{K}_*^{\top}\mathbf{K}^{-1}(\mathbf{y}-\mathbf{m}),
$$

$$
\boldsymbol{\Sigma}_*
=\mathbf{K}_{**}-\mathbf{K}_*^{\top}\mathbf{K}^{-1}\mathbf{K}_*.
$$

At a training input, the posterior interpolates the observed value and its latent variance becomes zero when the covariance matrix is nonsingular. With observation noise, the posterior smooths rather than interpolates.

![Each new observation reduces uncertainty according to its covariance with the rest of the input space.](../../../assets/gaussian-processes/uncertainty-update.gif)

## Stable computation with Cholesky factors

The formulas are written with $\mathbf{A}^{-1}$ for clarity, but implementations should not form the inverse. Since $\mathbf{A}$ is symmetric positive definite when $\sigma_n^2>0$, compute the [[cholesky-decomposition|Cholesky factorization]]

$$
\mathbf{A}=\mathbf{L}\mathbf{L}^{\top}.
$$

For the posterior mean, solve

$$
\mathbf{L}\mathbf{v}=\mathbf{y}-\mathbf{m},
\qquad
\mathbf{L}^{\top}\boldsymbol{\alpha}=\mathbf{v}.
$$

Then

$$
\boldsymbol{\mu}_*
=\mathbf{m}_*+\mathbf{K}_*^{\top}\boldsymbol{\alpha}.
$$

For the covariance, solve

$$
\mathbf{L}\mathbf{V}=\mathbf{K}_*
$$

and use

$$
\boldsymbol{\Sigma}_*
=\mathbf{K}_{**}-\mathbf{V}^{\top}\mathbf{V}.
$$

The training factorization costs $O(n^3)$ time and $O(n^2)$ memory. Once it is available, a scalar test mean costs $O(n)$ for the kernel vector and dot product, while its variance costs $O(n^2)$ because of the triangular solve. Batched linear algebra amortizes work for many test points.

A small **jitter** term $\epsilon\mathbf{I}$ is often added to the diagonal for numerical stability. Jitter addresses floating-point conditioning. It should not be silently interpreted as the model's observation noise.

A minimal implementation has this structure:

```python
import numpy as np


def gp_posterior(K, K_cross, K_test, y, mean, noise_var):
    n = K.shape[0]
    A = K + noise_var * np.eye(n)
    L = np.linalg.cholesky(A)

    residual = y - mean
    alpha = np.linalg.solve(L.T, np.linalg.solve(L, residual))
    posterior_mean = K_cross.T @ alpha

    V = np.linalg.solve(L, K_cross)
    posterior_cov = K_test - V.T @ V
    return posterior_mean, posterior_cov
```

In production code, use dedicated triangular solves, carry the test mean explicitly, symmetrize covariance before sampling if needed, and clip only tiny negative diagonal values caused by roundoff.

## Posterior over functions

A finite predictive Gaussian is not merely a list of independent pointwise intervals. The full covariance $\boldsymbol{\Sigma}_*$ couples test values. A posterior function draw can be obtained by

$$
\mathbf{f}_*
=\boldsymbol{\mu}_*+\mathbf{L}_*\mathbf{z},
\qquad
\mathbf{z}\sim\mathcal{N}(\mathbf{0},\mathbf{I}),
$$

where

$$
\boldsymbol{\Sigma}_*=\mathbf{L}_*\mathbf{L}_*^{\top}.
$$

Drawing each marginal independently would destroy those correlations and produce implausibly jagged samples. Joint samples are useful for uncertainty visualization and [[bayesian-optimization#thompson-sampling|Thompson sampling]].

## Marginal likelihood

Integrating out the latent training values gives

$$
\mathbf{y}\mid\mathbf{X},\boldsymbol{\theta}
\sim
\mathcal{N}
\left(
\mathbf{m},
\mathbf{K}_{\boldsymbol{\theta}}+\sigma_n^2\mathbf{I}
\right),
$$

where $\boldsymbol{\theta}$ contains kernel and noise hyperparameters. The log marginal likelihood is

$$
\log p(\mathbf{y}\mid\mathbf{X},\boldsymbol{\theta})
=
-\frac{1}{2}(\mathbf{y}-\mathbf{m})^{\top}
\mathbf{A}^{-1}(\mathbf{y}-\mathbf{m})
-\frac{1}{2}\log|\mathbf{A}|
-\frac{n}{2}\log(2\pi).
$$

Its three terms have complementary interpretations:

- The quadratic form measures data fit in the covariance geometry.
- The log-determinant is a complexity term that penalizes a model for spreading probability over many possible datasets.
- The constant normalizes the Gaussian density.

Using the Cholesky factor,

$$
\log|\mathbf{A}|
=2\sum_{i=1}^{n}\log L_{ii}.
$$

For a hyperparameter $\theta_j$ that affects $\mathbf{A}$,

$$
\frac{\partial}{\partial\theta_j}
\log p(\mathbf{y})
=
\frac{1}{2}
\operatorname{tr}
\left[
(\boldsymbol{\alpha}\boldsymbol{\alpha}^{\top}-\mathbf{A}^{-1})
\frac{\partial\mathbf{A}}{\partial\theta_j}
\right],
$$

where

$$
\boldsymbol{\alpha}
=\mathbf{A}^{-1}(\mathbf{y}-\mathbf{m}).
$$

The first part rewards covariance changes that explain the residuals. The second accounts for the volume and complexity of the distribution.

Maximizing this quantity is empirical Bayes. It usually works better in log-transformed positive parameters and with multiple optimization starts because the objective can have local optima. The Occam term is useful but does not make a misspecified kernel correct or prevent all hyperparameter overfitting.

Cross-validation offers another route. Hyperparameters are fitted on training folds and scored on held-out folds. That estimate is about the stated resampling procedure. Reusing the same validation data for repeated model selection makes its final error optimistic, so a separate test set or nested validation is needed for an unbiased final assessment.

A fully Bayesian treatment places hyperpriors on $\boldsymbol{\theta}$ and integrates them out. This propagates hyperparameter uncertainty but generally requires sampling or approximation.

## Where exact GPs struggle

Exact Gaussian regression is attractive because it supplies coherent uncertainty with little model machinery. Its main limitations are:

- $O(n^3)$ training time and $O(n^2)$ storage
- kernel misspecification in high-dimensional or nonstationary problems
- non-Gaussian likelihoods, which break exact conjugacy
- point-estimated hyperparameters that can understate uncertainty

[[sparse-gaussian-processes]] develops feature approximations, local models, and inducing-point methods for the scaling problem. Classification and other non-Gaussian likelihoods use [[laplace-approximation]], [[variational-inference]], or sampling.

The weight-space construction, finite-dimensional definition, posterior derivation, Cholesky algorithm, sampling argument, and marginal-likelihood gradient preserve the full development from the original GP note, together with its connection to the Bayesian linear-regression note. The latent-versus-observation variance distinction is made explicit here.
