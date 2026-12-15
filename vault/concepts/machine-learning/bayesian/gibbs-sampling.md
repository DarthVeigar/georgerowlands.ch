---
title: Gibbs sampling
type: concept
created: 2026-07-29
updated: 2026-12-07
tags: [probability, generative, training]
status: mature
sources: ["src:34e220cb2f"]
---

# Gibbs sampling

**Gibbs sampling** is a [[markov-chains|Markov chain]] Monte Carlo method that updates one variable or block at a time from its conditional distribution given all the others. It is especially useful when the joint posterior is difficult to sample but its full conditional distributions are tractable.

Let the target density be

$$
p(\boldsymbol{\theta})
=p(\theta_1,\ldots,\theta_d).
$$

One Gibbs sweep performs

$$
\theta_1^{(t+1)}
\sim
p(\theta_1\mid\theta_2^{(t)},\ldots,\theta_d^{(t)}),
$$

then

$$
\theta_2^{(t+1)}
\sim
p(\theta_2\mid\theta_1^{(t+1)},\theta_3^{(t)},\ldots,\theta_d^{(t)}),
$$

and continues until $\theta_d$ has been updated using the newest available values.

Under irreducibility, aperiodicity, and recurrence conditions, this Markov chain has $p(\boldsymbol{\theta})$ as its stationary distribution. After convergence, empirical averages estimate posterior expectations:

$$
\mathbb{E}_{p}[h(\boldsymbol{\theta})]
\approx
\frac{1}{T}
\sum_{t=1}^{T}
h(\boldsymbol{\theta}^{(t)}).
$$

The samples are correlated. Discarding an initial burn-in period does not make them independent, and convergence is not guaranteed merely because the sampler has run for many iterations.

## Blocking and mixing

Strong posterior dependence can make single-coordinate Gibbs updates move slowly. Suppose two variables lie near a narrow diagonal ridge. Updating one while holding the other fixed permits only a small move, so the chain explores the ridge gradually.

A **blocked Gibbs sampler** draws a related group jointly:

$$
\boldsymbol{\theta}_A
\sim
p(\boldsymbol{\theta}_A\mid\boldsymbol{\theta}_{-A}).
$$

Good blocks reduce posterior dependence across updates but may require harder conditional sampling. Reparameterization can also turn a tightly coupled posterior into a better-conditioned one.

Diagnostics should include multiple chains from dispersed initial states, trace plots, effective sample size, autocorrelation, and a between-chain statistic such as $\hat{R}$. No finite diagnostic proves convergence, but several consistent diagnostics can expose obvious failures.

## Conjugate Gaussian model

Gibbs sampling is particularly convenient for Bayesian Gaussian models. For multivariate observations $\mathbf{x}_i\in\mathbb{R}^d$, assume

$$
\mathbf{x}_i\mid\boldsymbol{\mu},\boldsymbol{\Sigma}
\sim
\mathcal{N}(\boldsymbol{\mu},\boldsymbol{\Sigma}).
$$

The **normal-inverse-Wishart (NIW)** prior is

$$
\boldsymbol{\Sigma}
\sim
\operatorname{IW}(\nu_0,\boldsymbol{\Lambda}_0),
$$

$$
\boldsymbol{\mu}\mid\boldsymbol{\Sigma}
\sim
\mathcal{N}
\left(
\boldsymbol{\mu}_0,
\frac{1}{\kappa_0}\boldsymbol{\Sigma}
\right).
$$

It is conjugate for an unknown Gaussian mean and covariance. Define

$$
\bar{\mathbf{x}}
=\frac{1}{n}\sum_{i=1}^{n}\mathbf{x}_i
$$

and the centered scatter

$$
\mathbf{S}
=\sum_{i=1}^{n}
(\mathbf{x}_i-\bar{\mathbf{x}})
(\mathbf{x}_i-\bar{\mathbf{x}})^{\top}.
$$

The posterior parameters are

$$
\kappa_n=\kappa_0+n,
\qquad
\nu_n=\nu_0+n,
$$

$$
\boldsymbol{\mu}_n
=
\frac{
\kappa_0\boldsymbol{\mu}_0+n\bar{\mathbf{x}}
}{\kappa_n},
$$

$$
\boldsymbol{\Lambda}_n
=
\boldsymbol{\Lambda}_0
+
\mathbf{S}
+
\frac{\kappa_0n}{\kappa_n}
(\bar{\mathbf{x}}-\boldsymbol{\mu}_0)
(\bar{\mathbf{x}}-\boldsymbol{\mu}_0)^{\top}.
$$

The final rank-one term records disagreement between the sample mean and prior mean. Omitting it gives the wrong posterior unless those means coincide.

The posterior is

$$
\boldsymbol{\Sigma}\mid\mathcal{D}
\sim
\operatorname{IW}(\nu_n,\boldsymbol{\Lambda}_n),
$$

$$
\boldsymbol{\mu}\mid\boldsymbol{\Sigma},\mathcal{D}
\sim
\mathcal{N}
\left(
\boldsymbol{\mu}_n,
\frac{1}{\kappa_n}\boldsymbol{\Sigma}
\right).
$$

Integrating out both parameters gives a multivariate Student predictive distribution:

$$
\mathbf{x}_*\mid\mathcal{D}
\sim
t_{\nu_n-d+1}
\left(
\boldsymbol{\mu}_n,
\frac{\kappa_n+1}
{\kappa_n(\nu_n-d+1)}
\boldsymbol{\Lambda}_n
\right).
$$

The heavier tails account for uncertainty in both mean and covariance.

## Semi-conjugate priors

A semi-conjugate alternative assumes independent priors such as

$$
\boldsymbol{\mu}
\sim\mathcal{N}(\boldsymbol{\mu}_0,\mathbf{V}_0),
$$

$$
\boldsymbol{\Sigma}
\sim\operatorname{IW}(\nu_0,\boldsymbol{\Lambda}_0).
$$

The joint posterior no longer belongs to one standard family because mean and covariance become coupled through the likelihood. Yet each full conditional remains standard:

$$
p(\boldsymbol{\mu}\mid\boldsymbol{\Sigma},\mathcal{D})
$$

is Gaussian, and

$$
p(\boldsymbol{\Sigma}\mid\boldsymbol{\mu},\mathcal{D})
$$

is inverse-Wishart. Gibbs sampling alternates between them. This illustrates its main advantage: joint conjugacy is unnecessary when conditional conjugacy remains.

## Finite Bayesian Gaussian mixtures

A $K$-component Bayesian Gaussian mixture has

$$
\boldsymbol{\pi}
\sim
\operatorname{Dirichlet}(\alpha_1,\ldots,\alpha_K),
$$

$$
z_i\mid\boldsymbol{\pi}
\sim
\operatorname{Categorical}(\boldsymbol{\pi}),
$$

$$
(\boldsymbol{\mu}_k,\boldsymbol{\Sigma}_k)
\sim
\operatorname{NIW}
(\boldsymbol{\mu}_0,\kappa_0,\nu_0,\boldsymbol{\Lambda}_0),
$$

$$
\mathbf{x}_i\mid z_i=k,\boldsymbol{\mu}_k,\boldsymbol{\Sigma}_k
\sim
\mathcal{N}(\boldsymbol{\mu}_k,\boldsymbol{\Sigma}_k).
$$

The observed likelihood is a mixture:

$$
p(\mathbf{x}_i)
=
\sum_{k=1}^{K}
\pi_k
\mathcal{N}(\mathbf{x}_i\mid\boldsymbol{\mu}_k,\boldsymbol{\Sigma}_k).
$$

In maximum-likelihood Gaussian mixtures, the likelihood is unbounded because a covariance can collapse around a data point. Bayesian priors can regularize this pathology when they assign sufficiently little mass to degenerate covariance matrices.

![A Gaussian mixture represents a multimodal density through latent component assignments.](../../../assets/bayesian-nonparametrics/gaussian-mixture-model.png)

### Full Gibbs sampler

Conditioned on assignments, the mixing proportions are

$$
\boldsymbol{\pi}\mid\mathbf{z}
\sim
\operatorname{Dirichlet}
(\alpha_1+n_1,\ldots,\alpha_K+n_K),
$$

where $n_k$ is the number of observations assigned to component $k$.

Each component's parameters follow the NIW posterior computed from the points assigned to it. Each assignment is categorical with

$$
p(z_i=k\mid-)
\propto
\pi_k
\mathcal{N}
(\mathbf{x}_i\mid\boldsymbol{\mu}_k,\boldsymbol{\Sigma}_k).
$$

A sweep therefore alternates:

1. Sample each $z_i$ from its categorical conditional.
2. Sample $\boldsymbol{\pi}$ from its Dirichlet conditional.
3. Sample each $(\boldsymbol{\mu}_k,\boldsymbol{\Sigma}_k)$ from its NIW conditional.

The notation $-$ means all current variables other than the one being updated.

## Collapsed Gibbs sampling

**Collapsed Gibbs sampling** integrates out some variables analytically before constructing the chain. Integrating out $\boldsymbol{\pi}$ gives

$$
p(z_i=k\mid\mathbf{z}_{-i})
\propto
n_{-i,k}+\alpha_k.
$$

Integrating out each component's Gaussian parameters gives the NIW posterior predictive density. The assignment update becomes

$$
p(z_i=k\mid\mathbf{z}_{-i},\mathbf{X})
\propto
(n_{-i,k}+\alpha_k)
\,p(\mathbf{x}_i\mid\mathbf{X}_{-i,k}),
$$

where

$$
p(\mathbf{x}_i\mid\mathbf{X}_{-i,k})
$$

is the multivariate Student distribution obtained from the points currently assigned to component $k$, excluding $i$.

This update balances cluster size and predictive fit. A large cluster has greater prior assignment mass. A cluster whose posterior predictive density fits $\mathbf{x}_i$ receives greater likelihood mass.

Removing $i$ before computing the update is essential. Otherwise the point partly predicts itself and assignments become too sticky.

## Rao-Blackwellization

Suppose the goal is to estimate $\mathbb{E}[h(\boldsymbol{\theta})]$. Replacing a noisy estimator by its conditional expectation can reduce variance:

$$
\operatorname{Var}
\left(
\mathbb{E}[h(\boldsymbol{\theta})\mid\mathbf{z}]
\right)
\le
\operatorname{Var}(h(\boldsymbol{\theta})).
$$

This is the **Rao-Blackwell theorem**. Collapsing integrates nuisance variables exactly, so each retained state averages over their conditional uncertainty instead of carrying one random draw.

That variance reduction is an estimator statement. The effect on Markov-chain mixing is model-dependent. Collapsing often helps, but it can create stronger dependencies among the remaining variables or make updates more expensive.

Posterior cluster probabilities should similarly be estimated from conditional probabilities when available:

$$
p(z_i=k\mid\mathcal{D})
\approx
\frac{1}{T}
\sum_{t=1}^{T}
 p(z_i=k\mid\mathbf{z}_{-i}^{(t)},\mathcal{D}),
$$

rather than only counting the sampled indicator $\mathbf{1}(z_i^{(t)}=k)$.

## Label switching

A mixture likelihood is unchanged when component labels are permuted. The posterior therefore has $K!$ symmetric labelings unless the prior or constraints distinguish them. A chain that switches labels may look unstable even though the mixture density is stable.

Inference about component-specific parameters requires relabeling, identifiability constraints, or permutation-invariant summaries. Predictive density and co-clustering probabilities avoid the arbitrary names of components.

The sampler, NIW updates, finite Bayesian mixture, collapsed assignment, and Rao-Blackwell argument preserve the detailed progression from the original nonparametrics note. The covariance update and MLE pathology are corrected explicitly.
