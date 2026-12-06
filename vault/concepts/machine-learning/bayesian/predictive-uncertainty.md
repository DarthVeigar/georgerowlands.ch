---
title: Predictive uncertainty
type: concept
created: 2026-07-29
updated: 2026-07-29
tags: [probability, theory, training]
status: mature
sources: ["src:2976937167", "src:4dceb917e1", "src:3fb9f59148"]
---

# Predictive uncertainty

**Predictive uncertainty** describes how uncertain a model is about an outcome at a given input. In Bayesian learning, it is useful to distinguish variation inherent in the observation process from variation caused by incomplete knowledge of the model.

For data $\mathcal{D}$, parameters $\boldsymbol{\theta}$, and a new input $\mathbf{x}_*$, the posterior predictive distribution is

$$
p(y_*\mid\mathbf{x}_*,\mathcal{D})
=
\int
p(y_*\mid\mathbf{x}_*,\boldsymbol{\theta})
 p(\boldsymbol{\theta}\mid\mathcal{D})
\,d\boldsymbol{\theta}.
$$

It averages the conditional prediction of every plausible parameter setting according to posterior probability. A point estimate omits this averaging and can hide uncertainty that matters for decisions or data collection.

## Aleatoric uncertainty

**Aleatoric uncertainty** is randomness in the outcome conditional on a fully specified model. Measurement error, stochastic physical variation, and class overlap are examples. In a regression model

$$
y
=\mu_{\boldsymbol{\theta}}(\mathbf{x})+\epsilon,
$$

with

$$
\epsilon\mid\mathbf{x}
\sim
\mathcal{N}(0,\sigma_{\boldsymbol{\theta}}^2(\mathbf{x})),
$$

the conditional variance

$$
\sigma_{\boldsymbol{\theta}}^2(\mathbf{x})
=\operatorname{Var}(y\mid\mathbf{x},\boldsymbol{\theta})
$$

is aleatoric. It is **homoscedastic** when constant across inputs and **heteroscedastic** when it changes with $\mathbf{x}$.

More data cannot remove genuine aleatoric randomness, though data can improve the estimate of its magnitude and structure.

## Epistemic uncertainty

**Epistemic uncertainty** comes from not knowing the correct model parameters or function. Under Bayesian inference, it is represented by

$$
p(\boldsymbol{\theta}\mid\mathcal{D}).
$$

Different plausible parameter settings give different predictions. This uncertainty can shrink when new observations constrain the relevant parameter directions.

Epistemic uncertainty is not the same as raw distance from training examples. In [[bayesian-linear-regression]], it depends on feature geometry. In [[gaussian-processes]], it depends on the kernel covariance with observed locations. In neural networks, it also depends on the prior, architecture, likelihood, and posterior approximation.

![Aleatoric uncertainty describes outcome noise, while epistemic uncertainty describes uncertainty over plausible predictive functions.](../../../assets/predictive-uncertainty/aleatoric-epistemic.png)

## Law of total variance

The split follows directly from [[conditional-expectation|conditional expectation]] and the [[conditional-expectation#law-of-total-variance|law of total variance]]. Condition on the parameters:

$$
\begin{aligned}
\operatorname{Var}(y_*\mid\mathbf{x}_*,\mathcal{D})
={}&
\mathbb{E}_{p(\boldsymbol{\theta}\mid\mathcal{D})}
\left[
\operatorname{Var}(y_*\mid\mathbf{x}_*,\boldsymbol{\theta})
\right] \\
&+
\operatorname{Var}_{p(\boldsymbol{\theta}\mid\mathcal{D})}
\left[
\mathbb{E}(y_*\mid\mathbf{x}_*,\boldsymbol{\theta})
\right].
\end{aligned}
$$

The first term is expected aleatoric uncertainty. The second is epistemic disagreement among conditional means.

For a heteroscedastic Gaussian predictor,

$$
y_*\mid\mathbf{x}_*,\boldsymbol{\theta}
\sim
\mathcal{N}
\left(
\mu_{\boldsymbol{\theta}}(\mathbf{x}_*),
\sigma_{\boldsymbol{\theta}}^2(\mathbf{x}_*)
\right),
$$

so

$$
\begin{aligned}
\operatorname{Var}(y_*\mid\mathbf{x}_*,\mathcal{D})
={}&
\mathbb{E}_{\boldsymbol{\theta}}
[\sigma_{\boldsymbol{\theta}}^2(\mathbf{x}_*)] \\
&+
\operatorname{Var}_{\boldsymbol{\theta}}
[\mu_{\boldsymbol{\theta}}(\mathbf{x}_*)].
\end{aligned}
$$

Monte Carlo samples $\boldsymbol{\theta}^{(1)},\ldots,\boldsymbol{\theta}^{(S)}$ estimate these moments. Let

$$
\mu_s=\mu_{\boldsymbol{\theta}^{(s)}}(\mathbf{x}_*),
\qquad
v_s=\sigma_{\boldsymbol{\theta}^{(s)}}^2(\mathbf{x}_*),
$$

and

$$
\bar{\mu}=\frac{1}{S}\sum_{s=1}^{S}\mu_s.
$$

Then

$$
\widehat{\operatorname{Var}}(y_*)
=
\frac{1}{S}\sum_{s=1}^{S}v_s
+
\frac{1}{S}\sum_{s=1}^{S}(\mu_s-\bar{\mu})^2.
$$

This is the predictive-mixture calculation used by [[bayesian-neural-networks]] and deep ensembles.

## Relation to bias and variance

The aleatoric-epistemic split and the [[bias-variance-tradeoff]] answer different questions.

The bias-variance decomposition averages the squared error of a learning procedure across hypothetical training datasets. Its estimator variance asks how much the fitted predictor would change if the training sample changed. The Bayesian predictive decomposition conditions on the observed dataset and averages over the posterior.

They are related because both use the law of total variance and both separate irreducible observation noise from uncertainty in the fitted prediction. They are not term-for-term identical unless the Bayesian model and the repeated-sampling setup are aligned.

## Classification uncertainty

For $K$ classes and one parameter sample, let

$$
\mathbf{p}_{\boldsymbol{\theta}}(\mathbf{x})
=
\begin{bmatrix}
p(y=1\mid\mathbf{x},\boldsymbol{\theta})&\cdots&p(y=K\mid\mathbf{x},\boldsymbol{\theta})
\end{bmatrix}^{\top}.
$$

The posterior predictive probabilities are

$$
\bar{\mathbf{p}}(\mathbf{x})
=
\mathbb{E}_{p(\boldsymbol{\theta}\mid\mathcal{D})}
[\mathbf{p}_{\boldsymbol{\theta}}(\mathbf{x})].
$$

Predictive entropy is

$$
H[y\mid\mathbf{x},\mathcal{D}]
=
-\sum_{c=1}^{K}
\bar{p}_c(\mathbf{x})
\log\bar{p}_c(\mathbf{x}).
$$

It mixes ambiguity within each model and disagreement between models. The expected conditional entropy is

$$
\mathbb{E}_{p(\boldsymbol{\theta}\mid\mathcal{D})}
H[y\mid\mathbf{x},\boldsymbol{\theta}].
$$

Their difference is

$$
I(y;\boldsymbol{\theta}\mid\mathbf{x},\mathcal{D})
=
H[y\mid\mathbf{x},\mathcal{D}]
-
\mathbb{E}_{p(\boldsymbol{\theta}\mid\mathcal{D})}
H[y\mid\mathbf{x},\boldsymbol{\theta}].
$$

This [[mutual-information|mutual information]] isolates posterior disagreement and is the BALD acquisition used in [[active-learning#bayesian-active-learning-by-disagreement]].

A high predictive entropy does not necessarily mean high epistemic uncertainty. Every plausible classifier may agree that an input is inherently ambiguous, producing high expected conditional entropy but little disagreement.

## Calibration

An uncertainty estimate is **calibrated** when its stated probabilities match empirical frequencies under the relevant data distribution. Among predictions made with confidence near $0.8$, roughly $80\%$ should be correct.

A reliability diagram groups predictions by confidence and compares average confidence with empirical accuracy in each bin.

![A reliability diagram reveals underconfidence or overconfidence by comparing confidence with observed accuracy.](../../../assets/predictive-uncertainty/reliability-diagram.png)

For bins $B_1,\ldots,B_M$, define

$$
\operatorname{acc}(B_m)
=
\frac{1}{|B_m|}
\sum_{i\in B_m}
\mathbf{1}(\hat{y}_i=y_i),
$$

$$
\operatorname{conf}(B_m)
=
\frac{1}{|B_m|}
\sum_{i\in B_m}
\hat{p}_i.
$$

The **expected calibration error (ECE)** is

$$
\operatorname{ECE}
=
\sum_{m=1}^{M}
\frac{|B_m|}{n}
\left|
\operatorname{acc}(B_m)
-
\operatorname{conf}(B_m)
\right|.
$$

The **maximum calibration error (MCE)** is

$$
\operatorname{MCE}
=
\max_m
\left|
\operatorname{acc}(B_m)
-
\operatorname{conf}(B_m)
\right|.
$$

ECE depends on bin boundaries and sample size. It can hide class-specific, subgroup, and low-frequency errors. Confidence calibration of the top predicted class also does not establish calibration of the full multiclass distribution.

Proper scoring rules provide complementary tests. Negative log likelihood and the Brier score reward both sharpness and calibration without binning. Coverage of predictive intervals should be tested across input regions, not only in aggregate.

## Post-hoc calibration

**Temperature scaling** learns one positive scalar $T$ on held-out calibration data and transforms logits $\mathbf{z}$ to

$$
p_T(y=c\mid\mathbf{x})
=
\frac{\exp(z_c/T)}
{\sum_j\exp(z_j/T)}.
$$

For $T>1$, probabilities become softer. For $T<1$, they become sharper. Temperature scaling preserves the predicted class because it does not change logit order.

More flexible methods include vector scaling, isotonic regression, and calibration models conditioned on groups or covariates. Greater flexibility needs more calibration data and can itself overfit.

Post-hoc calibration corrects probabilities on data similar to the calibration set. It does not repair a wrong causal model, guarantee calibration under distribution shift, or turn an ensemble into posterior inference.

## Uncertainty for data acquisition

Uncertainty matters operationally when it changes which action is taken. [[active-learning]] uses epistemic uncertainty or information gain to choose labels that are expected to teach the model. [[bayesian-optimization]] combines uncertainty with reward to choose evaluations that may improve an objective.

Under heteroscedastic noise, querying the largest predictive variance can repeatedly select noisy regions. Information gain accounts for the ratio between latent uncertainty and observation noise:

$$
I(f;y)
=
\frac{1}{2}
\log\left(1+\frac{\sigma_f^2}{\sigma_n^2}\right)
$$

in the scalar Gaussian case. High total uncertainty is not automatically high learnable uncertainty.

The linear-regression decomposition comes from the Bayesian learning note, while the neural mixture and calibration treatment follows the deep-learning note. The acquisition interpretation is retained from the active-learning note.
