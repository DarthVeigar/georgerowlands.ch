---
title: Bayesian neural networks
type: concept
created: 2026-07-29
updated: 2026-07-29
tags: [probability, architecture, training]
status: mature
sources: ["src:4dceb917e1"]
---

# Bayesian neural networks

A **Bayesian neural network (BNN)** places a probability distribution over a neural network's weights and biases. Predictions average over plausible parameter settings, allowing the model to represent epistemic uncertainty about the learned function in addition to noise in the observations.

An ordinary feed-forward network composes affine maps and nonlinear activations:

$$
\mathbf{h}^{(l)}
=\varphi
\left(
\mathbf{W}^{(l)}\mathbf{h}^{(l-1)}
+\mathbf{b}^{(l)}
\right),
$$

with $\mathbf{h}^{(0)}=\mathbf{x}$. Without a nonlinear activation, the composition of affine layers collapses to one affine map, no matter how many layers are stacked.

The hyperbolic tangent is

$$
\tanh(a)
=\frac{e^a-e^{-a}}{e^a+e^{-a}},
$$

which is bounded in $(-1,1)$ but saturates for large $|a|$. ReLU is

$$
\varphi(a)=\max(0,a).
$$

It avoids positive-side saturation but has zero derivative on its negative side, so units can become inactive. The final pre-normalization outputs in a classifier are [[logits]].

Under standard conditions, a sufficiently wide network can approximate continuous functions on compact sets. This representational result does not guarantee that training will find the approximation, that finite data identify it, or that it generalizes.

Uncertainty matters when a confident error has consequences. An autonomous vehicle should distinguish an ambiguous pedestrian image from a familiar one. A medical model should flag a case unlike its training data for human review. Posterior uncertainty can also guide [[active-learning|label acquisition]] and exploration, though only when the posterior approximation is credible.

In a conventional network, training returns one parameter vector $\hat{\boldsymbol{\theta}}$. In a BNN, the parameters are random:

$$
\boldsymbol{\theta}\sim p(\boldsymbol{\theta}),
$$

and data produce the posterior

$$
p(\boldsymbol{\theta}\mid\mathcal{D})
\propto
p(\mathcal{D}\mid\boldsymbol{\theta})p(\boldsymbol{\theta}).
$$

![A Bayesian neural network represents each connection weight as uncertain rather than fixed.](../../../assets/bayesian-neural-networks/bayesian-neural-network.png)

The posterior is intractable for realistic networks. The central challenge is therefore approximate inference at neural-network scale.

## MAP and weight decay

A Gaussian prior

$$
p(\boldsymbol{\theta})
=\mathcal{N}(\mathbf{0},\sigma_p^2\mathbf{I})
$$

combined with MAP estimation gives

$$
\hat{\boldsymbol{\theta}}_{\mathrm{MAP}}
=
\arg\min_{\boldsymbol{\theta}}
\left[
-\log p(\mathcal{D}\mid\boldsymbol{\theta})
+
\frac{1}{2\sigma_p^2}
\|\boldsymbol{\theta}\|_2^2
\right].
$$

This is the familiar $L_2$-regularized training objective. The exact coefficient depends on whether the likelihood loss is summed or averaged and on how optimizer weight decay is defined. Decoupled weight decay such as AdamW is not always identical to optimizing the literal Gaussian-prior MAP objective.

MAP gives a Bayesian motivation for regularization but still returns only one parameter vector. It does not integrate epistemic uncertainty at prediction time.

## Heteroscedastic regression

A deterministic neural network can model input-dependent observation noise. Give it two outputs:

$$
\mu_{\boldsymbol{\theta}}(\mathbf{x}),
\qquad
s_{\boldsymbol{\theta}}(\mathbf{x})
=\log\sigma_{\boldsymbol{\theta}}^2(\mathbf{x}).
$$

Assume

$$
y\mid\mathbf{x},\boldsymbol{\theta}
\sim
\mathcal{N}
\left(
\mu_{\boldsymbol{\theta}}(\mathbf{x}),
\sigma_{\boldsymbol{\theta}}^2(\mathbf{x})
\right).
$$

The negative log-likelihood for one observation, up to a constant, is

$$
L_i(\boldsymbol{\theta})
=
\frac{1}{2}
\exp(-s_i)
(y_i-\mu_i)^2
+
\frac{1}{2}s_i.
$$

The first term downweights a large residual when the model predicts high noise. The second prevents the model from making every variance arbitrarily large. Predicting log variance enforces positivity after exponentiation and tends to be numerically easier than predicting variance directly.

![A heteroscedastic network predicts both a conditional mean and an input-dependent observation variance.](../../../assets/bayesian-neural-networks/heteroscedastic-network.webp)

This model captures **aleatoric uncertainty**. It does not by itself capture uncertainty about the parameters. For that, combine the heteroscedastic likelihood with a posterior approximation over $\boldsymbol{\theta}$.

## Bayes by Backprop

**Bayes by Backprop** applies [[variational-inference]] to neural-network weights. A common mean-field family is

$$
q_{\boldsymbol{\lambda}}(\boldsymbol{\theta})
=
\prod_{j=1}^{d}
\mathcal{N}(\theta_j\mid\mu_j,\sigma_j^2),
$$

where

$$
\boldsymbol{\lambda}
=(\boldsymbol{\mu},\boldsymbol{\rho}),
\qquad
\sigma_j=\operatorname{softplus}(\rho_j).
$$

The evidence lower bound is

$$
\mathcal{J}(\boldsymbol{\lambda})
=
\mathbb{E}_{q_{\boldsymbol{\lambda}}}
[\log p(\mathcal{D}\mid\boldsymbol{\theta})]
-
D_{\mathrm{KL}}
\left(
q_{\boldsymbol{\lambda}}(\boldsymbol{\theta})
\mathbin{\|}
p(\boldsymbol{\theta})
\right).
$$

Training minimizes the negative ELBO:

$$
L_{\mathrm{VI}}
=
D_{\mathrm{KL}}(q\mathbin{\|}p)
-
\mathbb{E}_{q}[\log p(\mathcal{D}\mid\boldsymbol{\theta})].
$$

### Reparameterized weights

Sampling directly from a parameterized distribution obstructs ordinary backpropagation through the random draw. Reparameterize with fixed noise:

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

The stochasticity now lies in $\boldsymbol{\epsilon}$, whose distribution does not depend on the variational parameters. Gradients flow through the deterministic transformation.

With a mini-batch $B$ of size $b$, an unbiased estimate of the full-data likelihood term is

$$
\frac{n}{b}
\sum_{i\in B}
\log p(y_i\mid\mathbf{x}_i,\boldsymbol{\theta}^{(s)}).
$$

The KL term is applied once per full-data objective, with its scale adjusted consistently for the training convention. For Gaussian $q$ and Gaussian prior, the KL is analytic. More flexible mixture priors may require Monte Carlo estimates.

### Mean-field limitations

Mean-field weights ignore posterior correlations. Neural networks also have parameter symmetries, such as permuting hidden units, that create many equivalent modes. A single diagonal Gaussian cannot represent this geometry. It can still be useful, but its uncertainty is an approximation whose quality must be checked rather than assumed.

Local reparameterization and Flipout reduce gradient variance by decorrelating stochastic perturbations across examples. They change the estimator, not the underlying mean-field family.

## Posterior predictive distribution

For regression or classification, the Bayesian predictive distribution is

$$
p(y_*\mid\mathbf{x}_*,\mathcal{D})
=
\int
p(y_*\mid\mathbf{x}_*,\boldsymbol{\theta})
 p(\boldsymbol{\theta}\mid\mathcal{D})
\,d\boldsymbol{\theta}.
$$

Replace the posterior with $q$ and draw $S$ parameter samples:

$$
\boldsymbol{\theta}^{(s)}\sim q(\boldsymbol{\theta}),
$$

$$
p(y_*\mid\mathbf{x}_*,\mathcal{D})
\approx
\frac{1}{S}
\sum_{s=1}^{S}
p(y_*\mid\mathbf{x}_*,\boldsymbol{\theta}^{(s)}).
$$

For classification, average class probabilities, not logits and not predicted class labels. For Gaussian regression, the result is a mixture of Gaussians if each sampled network predicts a mean and variance.

Suppose

$$
y_*\mid\mathbf{x}_*,\boldsymbol{\theta}
\sim
\mathcal{N}
\left(
\mu_{\boldsymbol{\theta}}(\mathbf{x}_*),
\sigma_{\boldsymbol{\theta}}^2(\mathbf{x}_*)
\right).
$$

The predictive mean is

$$
\mathbb{E}[y_*\mid\mathbf{x}_*,\mathcal{D}]
=
\mathbb{E}_{p(\boldsymbol{\theta}\mid\mathcal{D})}
[\mu_{\boldsymbol{\theta}}(\mathbf{x}_*)].
$$

The law of total variance gives

$$
\begin{aligned}
\operatorname{Var}(y_*\mid\mathbf{x}_*,\mathcal{D})
={}&
\mathbb{E}_{p(\boldsymbol{\theta}\mid\mathcal{D})}
[\sigma_{\boldsymbol{\theta}}^2(\mathbf{x}_*)] \\
&+
\operatorname{Var}_{p(\boldsymbol{\theta}\mid\mathcal{D})}
[\mu_{\boldsymbol{\theta}}(\mathbf{x}_*)].
\end{aligned}
$$

The first term is expected aleatoric variance. The second is epistemic variance across plausible networks. [[predictive-uncertainty]] develops the interpretation and calibration of these quantities.

## Monte Carlo dropout

Ordinary dropout samples a mask during training:

$$
\tilde{\mathbf{h}}
=
\mathbf{z}\odot\mathbf{h},
\qquad
z_j\sim\operatorname{Bernoulli}(1-p).
$$

At standard deterministic inference, activations or weights are scaled to approximate an average network. **Monte Carlo dropout** instead keeps dropout stochastic at test time and performs multiple forward passes:

$$
\hat{p}(y_*\mid\mathbf{x}_*)
=
\frac{1}{S}\sum_{s=1}^{S}
p(y_*\mid\mathbf{x}_*,\mathbf{z}^{(s)},\hat{\boldsymbol{\theta}}).
$$

![Monte Carlo dropout uses different test-time masks to obtain a distribution of predictions.](../../../assets/bayesian-neural-networks/monte-carlo-dropout.png)

Under a particular variational construction and scaling, dropout training can be interpreted as approximate Bayesian inference. The interpretation is approximate and depends on the prior, mask distribution, objective scaling, and architecture. Merely enabling dropout at inference does not make an arbitrary pretrained network a calibrated Bayesian model.

MC dropout is attractive because it reuses standard training machinery. Its posterior family is restrictive, and estimates can remain overconfident under distribution shift.

## SWA and SWAG

**Stochastic weight averaging (SWA)** averages weight iterates from the later part of SGD:

$$
\bar{\boldsymbol{\theta}}
=
\frac{1}{T}\sum_{t=1}^{T}\boldsymbol{\theta}_t.
$$

The average can lie in a broad, well-performing region even when individual iterates move around its boundary.

**SWAG** fits a Gaussian to the SGD trajectory. A diagonal estimate uses

$$
\mathbf{s}
=\frac{1}{T}\sum_{t=1}^{T}\boldsymbol{\theta}_t^{\odot2}
-
\bar{\boldsymbol{\theta}}^{\odot2}.
$$

A low-rank component records recent deviations

$$
\mathbf{d}_t
=\boldsymbol{\theta}_t-\bar{\boldsymbol{\theta}}.
$$

Together these form a low-rank plus diagonal covariance from which approximate weight samples can be drawn.

![SWAG estimates a local Gaussian from the trajectory of SGD around a broad solution.](../../../assets/bayesian-neural-networks/swag.png)

SWAG is inexpensive after standard training, but its Gaussian is a local empirical fit to the optimizer trajectory. SGD iterates are not guaranteed to be samples from the exact Bayesian posterior.

## Deep ensembles

A **deep ensemble** trains $M$ networks from different random initializations and often different data orderings:

$$
\hat{p}(y_*\mid\mathbf{x}_*)
=
\frac{1}{M}
\sum_{m=1}^{M}
 p(y_*\mid\mathbf{x}_*,\hat{\boldsymbol{\theta}}_m).
$$

For heteroscedastic regression, each member predicts $(\mu_m,\sigma_m^2)$. The mixture moments are

$$
\hat{\mu}
=\frac{1}{M}\sum_{m=1}^{M}\mu_m,
$$

$$
\widehat{\operatorname{Var}}(y_*)
=
\frac{1}{M}\sum_{m=1}^{M}(\sigma_m^2+\mu_m^2)
-
\hat{\mu}^2.
$$

Ensembles are often strong empirical uncertainty baselines. Their members are not posterior samples, and shared architecture, data, and optimization can make them correlated. They also multiply training and storage cost.

## Comparing practical approximations

| Method | Distribution represented | Main advantage | Main limitation |
|---|---|---|---|
| Bayes by Backprop | Explicit variational weight posterior | Principled ELBO and direct samples | Restrictive family and noisy optimization |
| MC dropout | Distribution over masked subnetworks | Minimal architectural change | Approximate interpretation and limited family |
| SWAG | Local Gaussian from SGD iterates | Cheap post-training fit | Local and optimizer-dependent |
| Deep ensembles | Empirical mixture of fitted networks | Strong practical baseline | Expensive and not a posterior |

Hybrid methods are possible. An ensemble of variational networks, for example, can capture between-mode variation and within-mode approximation, at substantial cost.

## What Bayesian does and does not guarantee

A BNN can express uncertainty due to limited data, but only relative to its prior, likelihood, architecture, and approximate posterior. Misspecified observation noise can be absorbed into epistemic variation. A restrictive approximation can collapse uncertainty. Distribution shift can place inputs in regions where the network extrapolates confidently.

Useful evaluation therefore includes predictive log likelihood, task loss, calibration, out-of-distribution stress tests, and sensitivity to priors and posterior family. Good accuracy alone does not validate the uncertainty.

This page preserves the progression from deterministic networks through MAP, heteroscedastic regression, Bayes by Backprop, predictive mixtures, MC dropout, SWAG, and ensembles in the original deep-learning note. The universal-approximation, ReLU, weight-decay, and posterior-sampling claims are stated with their required qualifications.
