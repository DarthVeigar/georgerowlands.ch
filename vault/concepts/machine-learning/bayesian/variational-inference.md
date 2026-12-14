---
title: Variational inference
type: concept
created: 2026-07-29
updated: 2026-12-13
tags: [probability, optimization, training]
status: mature
sources: ["src:d77a89c7f0", "src:4dceb917e1"]
---

# Variational inference

**Variational inference (VI)** turns posterior approximation into optimization. It chooses a tractable distribution $q_{\boldsymbol{\lambda}}(\boldsymbol{\theta})$ from a variational family and adjusts its parameters $\boldsymbol{\lambda}$ so that it approximates the posterior $p(\boldsymbol{\theta}\mid\mathcal{D})$.

The posterior is

$$
p(\boldsymbol{\theta}\mid\mathcal{D})
=
\frac{
p(\mathcal{D},\boldsymbol{\theta})
}{
p(\mathcal{D})
},
$$

with evidence

$$
p(\mathcal{D})
=
\int p(\mathcal{D},\boldsymbol{\theta})\,d\boldsymbol{\theta}.
$$

Complex likelihoods and high-dimensional latent variables often make this integral intractable. Sampling methods approximate expectations through a Markov chain. VI instead solves a deterministic or stochastic optimization problem, which often scales better but introduces family and optimization error.

## The variational objective

A common objective minimizes reverse [[kullback-leibler-divergence|KL divergence]]:

$$
q^*
=
\arg\min_{q\in\mathcal{Q}}
D_{\mathrm{KL}}
\left(
q(\boldsymbol{\theta})
\mathbin{\|}
 p(\boldsymbol{\theta}\mid\mathcal{D})
\right).
$$

The figures on this page are shared with the pages that use variational inference for latent-variable models, so they are drawn in that notation: a latent $\mathbf{z}$ in place of $\boldsymbol{\theta}$, and an observation $\mathbf{x}$ in place of $\mathcal{D}$.

![Variational inference as a search through a family Q of tractable distributions. The optimization starts at q_init in the middle of the family, winds towards the posterior the way gradient ascent with momentum does, and stops at q*, the member closest to the posterior p(z | x). The posterior lies outside the family, and the KL divergence between it and q* is what the choice of family costs.|500](../../../assets/variational-inference/variational-family.webp)

Expanding the posterior gives

$$
\begin{aligned}
D_{\mathrm{KL}}(q\mathbin{\|}p(\boldsymbol{\theta}\mid\mathcal{D}))
={}&
\mathbb{E}_{q}
\left[
\log q(\boldsymbol{\theta})
-
\log p(\mathcal{D},\boldsymbol{\theta})
\right] \\
&+
\log p(\mathcal{D}).
\end{aligned}
$$

The evidence is unknown, but it is constant with respect to $q$. Define the **evidence lower bound (ELBO)**

$$
\mathcal{J}(q)
=
\mathbb{E}_{q}
\left[
\log p(\mathcal{D},\boldsymbol{\theta})
-
\log q(\boldsymbol{\theta})
\right].
$$

Then

$$
\log p(\mathcal{D})
=
\mathcal{J}(q)
+
D_{\mathrm{KL}}
\left(
q(\boldsymbol{\theta})
\mathbin{\|}
p(\boldsymbol{\theta}\mid\mathcal{D})
\right).
$$

Since KL divergence is nonnegative,

$$
\mathcal{J}(q)\le\log p(\mathcal{D}).
$$

Maximizing the ELBO is exactly equivalent to minimizing reverse KL within the chosen family.

![The evidence log p(x) as a flat line, since it does not depend on q, and the ELBO as a curve below it, over the members q of the family. At every q the gap between them is the KL divergence from q to the posterior. The posterior here has two modes and the family holds Gaussians of one width, so the ELBO has two maxima, one per mode: the global maximum q* leaves the smallest gap, the local one a larger gap, and neither closes it. The curves are computed, the KL by quadrature.|600](../../../assets/variational-inference/elbo-gap.webp)

## A second derivation with Jensen's inequality

Start from the evidence and multiply by $q/q$:

$$
\begin{aligned}
\log p(\mathcal{D})
&=
\log\int p(\mathcal{D},\boldsymbol{\theta})\,d\boldsymbol{\theta} \\
&=
\log\int q(\boldsymbol{\theta})
\frac{p(\mathcal{D},\boldsymbol{\theta})}
{q(\boldsymbol{\theta})}
\,d\boldsymbol{\theta} \\
&=
\log\mathbb{E}_{q}
\left[
\frac{p(\mathcal{D},\boldsymbol{\theta})}
{q(\boldsymbol{\theta})}
\right].
\end{aligned}
$$

Because $\log$ is concave, Jensen's inequality gives

$$
\log p(\mathcal{D})
\ge
\mathbb{E}_{q}
\left[
\log p(\mathcal{D},\boldsymbol{\theta})
-
\log q(\boldsymbol{\theta})
\right]
=\mathcal{J}(q).
$$

The first derivation explains what maximizing the ELBO minimizes. The Jensen derivation explains why the same expression is a lower bound.

## Likelihood, prior, and entropy

Factor the joint distribution:

$$
p(\mathcal{D},\boldsymbol{\theta})
=p(\mathcal{D}\mid\boldsymbol{\theta})p(\boldsymbol{\theta}).
$$

The ELBO becomes

$$
\begin{aligned}
\mathcal{J}(q)
={}&
\mathbb{E}_{q}
[\log p(\mathcal{D}\mid\boldsymbol{\theta})] \\
&-
D_{\mathrm{KL}}
\left(
q(\boldsymbol{\theta})
\mathbin{\|}
p(\boldsymbol{\theta})
\right).
\end{aligned}
$$

This form balances expected data fit against movement away from the prior. Equivalently,

$$
\mathcal{J}(q)
=
\mathbb{E}_{q}[\log p(\mathcal{D},\boldsymbol{\theta})]
+
H(q),
$$

where $H(q)=-\mathbb{E}_{q}[\log q]$ is entropy. The entropy term resists collapsing $q$ to a point unless the joint density strongly favors it.

For independent observations,

$$
\log p(\mathcal{D}\mid\boldsymbol{\theta})
=
\sum_{i=1}^{n}
\log p(y_i\mid\mathbf{x}_i,\boldsymbol{\theta}).
$$

This sum permits mini-batch optimization. For a uniformly sampled batch $B$ of size $b$, an unbiased estimate of the full-data expected log-likelihood is

$$
\frac{n}{b}
\sum_{i\in B}
\mathbb{E}_{q}
[\log p(y_i\mid\mathbf{x}_i,\boldsymbol{\theta})].
$$

The factor $n/b$ is required. Omitting it changes the balance between likelihood and prior.

## Variational families

The family $\mathcal{Q}$ determines which posterior shapes VI can express.

### Mean-field family

A mean-field approximation factorizes:

$$
q(\boldsymbol{\theta})
=\prod_{j=1}^{d}q_j(\theta_j).
$$

For a diagonal Gaussian,

$$
q_{\boldsymbol{\lambda}}(\boldsymbol{\theta})
=\mathcal{N}
\left(
\boldsymbol{\theta}\mid
\boldsymbol{\mu},
\operatorname{diag}(\boldsymbol{\sigma}^2)
\right).
$$

This requires only $2d$ parameters and cheap sampling. It cannot represent posterior correlations, so its marginal variances may shrink to avoid placing mass in low-density regions between correlated directions.

### Structured families

A full-covariance Gaussian captures linear dependence but requires $O(d^2)$ storage and $O(d^3)$ factorization. Low-rank plus diagonal covariance, sparse precision matrices, normalizing flows, and model-specific structured factorizations trade flexibility against computation.

A richer family can reduce approximation error, but it also creates a harder optimization problem. VI can fail because the family is restrictive, because the optimizer finds a poor local optimum, or both.

## Coordinate-ascent mean-field updates

For an unrestricted factor $q_j$ while holding the others fixed, calculus of variations gives

$$
\log q_j^*(\theta_j)
=
\mathbb{E}_{q_{-j}}
[\log p(\mathcal{D},\boldsymbol{\theta})]
+C,
$$

where

$$
q_{-j}
=\prod_{k\ne j}q_k(\theta_k).
$$

Equivalently,

$$
q_j^*(\theta_j)
\propto
\exp
\left(
\mathbb{E}_{q_{-j}}
[\log p(\mathcal{D},\boldsymbol{\theta})]
\right).
$$

Conjugate exponential-family models often make this update closed form. Cycling through the factors increases or preserves the ELBO until it reaches a local optimum. Nonconjugate models usually require gradient estimators instead.

## Score-function gradient

For an expectation

$$
\mathbb{E}_{q_{\boldsymbol{\lambda}}}
[f(\boldsymbol{\theta})],
$$

the log-derivative identity gives

$$
\nabla_{\boldsymbol{\lambda}}
\mathbb{E}_{q_{\boldsymbol{\lambda}}}[f]
=
\mathbb{E}_{q_{\boldsymbol{\lambda}}}
\left[
f(\boldsymbol{\theta})
\nabla_{\boldsymbol{\lambda}}
\log q_{\boldsymbol{\lambda}}(\boldsymbol{\theta})
\right],
$$

when $f$ has no separate dependence on $\boldsymbol{\lambda}$ and regularity permits interchanging derivative and integral.

This **score-function estimator** works even for discrete latent variables. It often has high variance. Baselines, control variates, Rao-Blackwellization, and multiple samples can reduce that variance.

Applied to the ELBO, care is needed because $-\log q_{\boldsymbol{\lambda}}$ also depends explicitly on $\boldsymbol{\lambda}$. Automatic differentiation or a correctly expanded estimator handles both paths.

## Reparameterized gradient

For a Gaussian approximation, write samples as a deterministic transformation of parameter-free noise:

$$
\boldsymbol{\epsilon}
\sim\mathcal{N}(\mathbf{0},\mathbf{I}),
$$

$$
\boldsymbol{\theta}
=
\boldsymbol{\mu}
+
\boldsymbol{\sigma}\odot\boldsymbol{\epsilon}.
$$

Then

$$
\mathbb{E}_{q_{\boldsymbol{\lambda}}}
[f(\boldsymbol{\theta})]
=
\mathbb{E}_{p(\boldsymbol{\epsilon})}
\left[
f(g_{\boldsymbol{\lambda}}(\boldsymbol{\epsilon}))
\right].
$$

The gradient can pass through the sample path:

$$
\nabla_{\boldsymbol{\lambda}}
\mathbb{E}_{p(\boldsymbol{\epsilon})}
[f(g_{\boldsymbol{\lambda}}(\boldsymbol{\epsilon}))]
=
\mathbb{E}_{p(\boldsymbol{\epsilon})}
\left[
\nabla_{\boldsymbol{\lambda}}
f(g_{\boldsymbol{\lambda}}(\boldsymbol{\epsilon}))
\right].
$$

:::example Full-covariance Gaussian reparameterization
For

$$
q(\boldsymbol{\theta})
=
\mathcal{N}
(\boldsymbol{\mu},\boldsymbol{\Sigma}),
$$

compute a [[cholesky-decomposition|Cholesky factor]]

$$
\boldsymbol{\Sigma}
=\mathbf{C}\mathbf{C}^{\top}.
$$

A reparameterized sample is

$$
\boldsymbol{\theta}
=\boldsymbol{\mu}+\mathbf{C}\boldsymbol{\epsilon},
\qquad
\boldsymbol{\epsilon}\sim\mathcal{N}(\mathbf{0},\mathbf{I}).
$$

The diagonal case takes $\mathbf{C}=\operatorname{diag}(\boldsymbol{\sigma})$ and reduces to elementwise multiplication. Optimizing a full triangular $\mathbf{C}$ captures posterior correlation but uses $O(d^2)$ parameters.
:::
This estimator usually has lower variance because nearby parameter values reuse the same noise and because it uses derivatives of $f$. The transformation must support differentiable sampling. It need not be invertible merely to obtain a pathwise gradient, although density evaluation for flow-based families imposes additional requirements.

A numerically stable diagonal Gaussian parameterizes scale as

$$
\boldsymbol{\sigma}
=\operatorname{softplus}(\boldsymbol{\rho})
$$

or $\log\boldsymbol{\sigma}$ so that standard deviations remain positive.

## Bayesian logistic-regression ELBO

For [[bayesian-logistic-regression]], let

$$
q(\mathbf{w})
=\mathcal{N}
\left(
\mathbf{w}\mid
\boldsymbol{\mu},
\operatorname{diag}(\boldsymbol{\sigma}^2)
\right)
$$

and

$$
p(\mathbf{w})
=\mathcal{N}(\mathbf{0},\alpha^{-1}\mathbf{I}).
$$

The ELBO is

$$
\mathcal{J}
=
\sum_{i=1}^{n}
\mathbb{E}_{q}
\left[
y_i\log\sigma(\mathbf{w}^{\top}\mathbf{x}_i)
+(1-y_i)\log(1-\sigma(\mathbf{w}^{\top}\mathbf{x}_i))
\right]
-
D_{\mathrm{KL}}(q(\mathbf{w})\mathbin{\|}p(\mathbf{w})).
$$

The expected log-likelihood has no simple closed form, but reparameterized Monte Carlo estimates it. The Gaussian KL is analytic:

$$
D_{\mathrm{KL}}(q\mathbin{\|}p)
=
\frac{1}{2}
\sum_{j=1}^{d}
\left[
\alpha(\sigma_j^2+\mu_j^2)
-1
-\log(\alpha\sigma_j^2)
\right].
$$

A single-sample stochastic objective for a mini-batch is therefore

$$
\widehat{\mathcal{J}}
=
\frac{n}{b}
\sum_{i\in B}
\log p(y_i\mid\mathbf{x}_i,\mathbf{w}^{(1)})
-
D_{\mathrm{KL}}(q\mathbin{\|}p),
$$

where

$$
\mathbf{w}^{(1)}
=\boldsymbol{\mu}
+\boldsymbol{\sigma}\odot\boldsymbol{\epsilon}^{(1)}.
$$

At prediction time, average probabilities over samples from the fitted $q(\mathbf{w})$.

## Relation to Laplace approximation

![Laplace approximation fixes a local Gaussian at the mode, while variational inference optimizes a Gaussian under a global divergence objective.](../../../assets/variational-inference/variational-vs-laplace.png)

[[laplace-approximation]] and Gaussian VI both return Gaussian distributions, but they choose them differently:

| Property | Laplace | Gaussian VI |
|---|---|---|
| Center | Posterior mode | Optimized variational mean |
| Scale | Inverse local curvature | Optimized through the ELBO |
| View of target | Local quadratic | Global expectation under $q$ |
| Main computation | Mode and Hessian | Repeated stochastic gradients |
| Typical failure | Misses nonlocal mass | Family and reverse-KL bias |

Neither method is uniformly better or uniformly better calibrated. A single Laplace Gaussian misses multiple modes. Reverse-KL VI may also select one mode and underestimate variance. The useful comparison is computational and model-specific.

## Interpreting the result

Variational uncertainty includes only uncertainty represented by the model and the family. A high ELBO does not imply the approximation is close in every decision-relevant respect. The bound may be loose, different families have incomparable best bounds unless optimized carefully, and stochastic optimization can stop far from its optimum.

Useful checks include:

- compare predictive performance and calibration on held-out data
- run several initializations
- monitor the ELBO and its Monte Carlo variance
- perform simulation-based calibration when data can be generated from the model
- compare selected posterior marginals with a stronger sampler on a smaller problem
- increase family flexibility and check whether conclusions change

The intractability motivation, both ELBO derivations, KL decomposition, score-function gradient, reparameterization, and logistic-regression example preserve the full sequence from the original VI note. The Gaussian weight approximation also underlies Bayes by Backprop in the deep-learning note.
