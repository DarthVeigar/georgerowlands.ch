---
title: Bayesian inference
type: concept
created: 2026-07-29
updated: 2026-07-29
tags: [probability, theory]
status: mature
sources: ["src:2976937167"]
---

# Bayesian inference

**Bayesian inference** updates beliefs about uncertain quantities after observing data. Unlike logical inference, which concerns implications that are true or false, probabilistic inference concerns degrees of plausibility.

Suppose the ground is wet. That observation makes rain more plausible, but it does not prove that it rained because a sprinkler offers another explanation. Seeing a blue sky may shift probability back toward the sprinkler. Bayesian inference formalizes this repeated movement from prior belief to updated belief.

For parameters or hypotheses $\boldsymbol{\theta}$ and data $\mathcal{D}$, [[conditional-probability|Bayes' rule]] gives

$$
p(\boldsymbol{\theta} \mid \mathcal{D})
= \frac{p(\mathcal{D} \mid \boldsymbol{\theta})p(\boldsymbol{\theta})}{p(\mathcal{D})}.
$$

Its four parts have distinct roles:

- The **prior** $p(\boldsymbol{\theta})$ represents beliefs before seeing the current data.
- The **likelihood** $p(\mathcal{D} \mid \boldsymbol{\theta})$ says how compatible the observations are with each parameter setting. As a function of $\boldsymbol{\theta}$, it need not integrate to one.
- The **posterior** $p(\boldsymbol{\theta} \mid \mathcal{D})$ is the updated distribution after combining prior and likelihood.
- The **marginal likelihood**, or **evidence**, normalizes the posterior:

$$
p(\mathcal{D})
= \int p(\mathcal{D} \mid \boldsymbol{\theta})p(\boldsymbol{\theta})\,d\boldsymbol{\theta}.
$$

![A likelihood reweights a prior to produce the posterior.](../../../assets/bayesian-inference/prior-likelihood-posterior.webp)

The posterior is therefore proportional to likelihood times prior:

$$
p(\boldsymbol{\theta} \mid \mathcal{D})
\propto p(\mathcal{D} \mid \boldsymbol{\theta})p(\boldsymbol{\theta}).
$$

This proportional form is enough for many derivations, but prediction and model comparison may still require the normalizing evidence.

## What a prior means

A prior can encode earlier measurements, domain expertise, structural assumptions, or a deliberately weak starting point. Its effect is strongest when data are scarce and usually weakens as sufficiently informative data accumulate.

Common motivations include:

- A **subjective prior** records concrete domain knowledge, such as a known range of plausible disease prevalence.
- A **weakly informative prior** rules out implausible scales while allowing the data considerable influence.
- A **maximum-entropy prior** is the distribution with greatest [[entropy]] subject to stated constraints. A Gaussian is maximum entropy among continuous distributions with a fixed mean and variance.
- A **reference or objective prior** is designed to interfere as little as possible under a stated criterion.

A continuous "uniform prior" is not automatically non-informative. Uniformity depends on the parameterization, and an improper flat prior may not define a probability distribution at all. The resulting posterior must still be proper.

:::warning Cromwell's rule
Assign probability zero only to a logically impossible event. Since the posterior is proportional to the prior, ordinary evidence cannot revive a hypothesis that the prior excluded exactly.
:::

## Conjugacy

A prior is **conjugate** to a likelihood when the posterior belongs to the same distribution family as the prior. Conjugacy does not remove the evidence integral. It makes the integral and the posterior update available in closed form.

For example, a Gaussian prior combined with a Gaussian likelihood produces a Gaussian posterior. Instead of representing an arbitrary new density after every observation, we update the Gaussian mean and covariance. [[bayesian-linear-regression]] develops this case in full.

Conjugacy is computationally convenient, but convenience alone is not a reason to impose a poor prior. Modern approximate inference methods such as [[laplace-approximation]] and [[variational-inference]] allow more flexible models when exact conjugacy is unavailable.

## Maximum likelihood

**[[maximum-likelihood-estimation|Maximum likelihood estimation]] (MLE)** chooses the parameter setting under which the observed data are most probable:

$$
\hat{\boldsymbol{\theta}}_{\mathrm{MLE}}
= \arg\max_{\boldsymbol{\theta}} \mathcal{L}(\boldsymbol{\theta};\mathcal{D})
= \arg\max_{\boldsymbol{\theta}} p(\mathcal{D}\mid\boldsymbol{\theta}).
$$

Because the logarithm is strictly increasing, it has the same maximizer:

$$
\hat{\boldsymbol{\theta}}_{\mathrm{MLE}}
= \arg\max_{\boldsymbol{\theta}} \ell(\boldsymbol{\theta};\mathcal{D}),
\qquad
\ell = \log \mathcal{L}.
$$

The log turns products over independent observations into sums. MLE uses the likelihood only. Ten heads in ten coin flips therefore gives the unconstrained estimate $\hat{p}=1$.

MLE is not unbiased or efficient by definition. Those are properties that may hold under additional assumptions, exactly in special models or asymptotically in regular ones.

### Gaussian linear regression as MLE

Assume

$$
y_i = \mathbf{w}^{\top}\mathbf{x}_i + \epsilon_i,
\qquad
\epsilon_i \overset{\mathrm{iid}}{\sim} \mathcal{N}(0,\sigma_n^2).
$$

The likelihood is

$$
\mathcal{L}(\mathbf{w};\mathcal{D})
= \prod_{i=1}^{n}
\frac{1}{\sqrt{2\pi\sigma_n^2}}
\exp\left(
-\frac{(y_i-\mathbf{w}^{\top}\mathbf{x}_i)^2}{2\sigma_n^2}
\right).
$$

For fixed $\sigma_n^2$, its log is

$$
\ell(\mathbf{w};\mathcal{D})
= -\frac{n}{2}\log(2\pi\sigma_n^2)
-\frac{1}{2\sigma_n^2}
\sum_{i=1}^{n}(y_i-\mathbf{w}^{\top}\mathbf{x}_i)^2.
$$

The first term does not depend on $\mathbf{w}$, and the remaining positive scale does not change the minimizer. Hence

$$
\hat{\mathbf{w}}_{\mathrm{MLE}}
= \arg\min_{\mathbf{w}}
\|\mathbf{y}-\mathbf{X}\mathbf{w}\|_2^2.
$$

This is why Gaussian linear-model MLE equals [[linear-regression#ordinary-least-squares|ordinary least squares]]. The equivalence follows from the likelihood, not from a general claim that both estimators are unbiased or optimal.

## Maximum a posteriori estimation

**Maximum a posteriori (MAP) estimation** chooses the posterior mode:

$$
\hat{\boldsymbol{\theta}}_{\mathrm{MAP}}
= \arg\max_{\boldsymbol{\theta}}
 p(\boldsymbol{\theta}\mid\mathcal{D})
= \arg\max_{\boldsymbol{\theta}}
 \left[
 \ell(\boldsymbol{\theta};\mathcal{D})
 + \log p(\boldsymbol{\theta})
 \right].
$$

The evidence disappears from the optimization because it does not depend on $\boldsymbol{\theta}$. MAP reduces a posterior distribution to one point, so it does not retain the uncertainty available in full Bayesian inference. The mode is also not invariant under nonlinear reparameterization because densities change with the Jacobian.

:::example Coin-flip MAP
For a coin with $k$ heads in $n$ tosses and a $\operatorname{Beta}(\alpha,\beta)$ prior, the posterior is

$$
p \mid \mathcal{D}
\sim \operatorname{Beta}(\alpha+k,\beta+n-k).
$$

When both posterior shape parameters exceed one, the MAP estimate is

$$
\hat{p}_{\mathrm{MAP}}
= \frac{\alpha+k-1}{\alpha+\beta+n-2}.
$$

Unlike MLE, this estimate combines the observations with prior pseudo-counts.
:::

## Priors as regularizers

MAP makes the link between Bayesian priors and regularization explicit. Under the Gaussian linear likelihood, let

$$
\mathbf{w}\sim\mathcal{N}(\mathbf{0},\sigma_p^2\mathbf{I}).
$$

The negative log-posterior, after dropping constants, is

$$
-\log p(\mathbf{w}\mid\mathcal{D})
= \frac{1}{2\sigma_n^2}
\|\mathbf{y}-\mathbf{X}\mathbf{w}\|_2^2
+ \frac{1}{2\sigma_p^2}\|\mathbf{w}\|_2^2.
$$

Multiplying by $2\sigma_n^2$ gives

$$
\hat{\mathbf{w}}_{\mathrm{MAP}}
= \arg\min_{\mathbf{w}}
\left[
\|\mathbf{y}-\mathbf{X}\mathbf{w}\|_2^2
+ \lambda\|\mathbf{w}\|_2^2
\right],
\qquad
\lambda = \frac{\sigma_n^2}{\sigma_p^2}.
$$

Thus a zero-mean isotropic Gaussian prior produces [[linear-regression#ridge-regression|Ridge regression]]. A smaller prior variance means a stronger belief that weights lie near zero and therefore stronger shrinkage.

A zero-mean Laplace prior factorizes as

$$
p(\mathbf{w})
\propto \exp\left(-\frac{\|\mathbf{w}\|_1}{b}\right).
$$

Its negative log-prior is proportional to $\|\mathbf{w}\|_1$, so MAP gives [[linear-regression#lasso-regression|Lasso regression]]. The sharp peak at zero encourages sparse solutions.

The exact numerical coefficient depends on whether an implementation averages or sums the data loss. Decoupled optimizer weight decay is also not always identical to optimizing a Gaussian-prior MAP objective.

## Prediction and Bayesian decision theory

A posterior distribution is not yet an action. For a new input $\mathbf{x}_*$, first integrate parameter uncertainty to obtain the posterior predictive distribution:

$$
p(y_*\mid\mathbf{x}_*,\mathcal{D})
= \int p(y_*\mid\mathbf{x}_*,\boldsymbol{\theta})
 p(\boldsymbol{\theta}\mid\mathcal{D})
 \,d\boldsymbol{\theta}.
$$

**Bayesian decision theory** then chooses an action $a$ that minimizes posterior expected loss:

$$
a^*
= \arg\min_a
\mathbb{E}_{y_*\sim p(y_*\mid\mathbf{x}_*,\mathcal{D})}
[L(a,y_*)].
$$

The appropriate point prediction therefore depends on the cost of mistakes:

- Squared-error loss $L(a,y)=(a-y)^2$ gives the posterior mean.
- Absolute-error loss $L(a,y)=|a-y|$ gives a posterior median.
- Asymmetric absolute loss gives a posterior quantile, useful when underprediction and overprediction have different costs.
- Zero-one loss for a discrete outcome gives a posterior mode.

This separates inference from decision-making. The same posterior can support different actions when the practical loss changes.

The development above follows the full argument in the original garden note, while making the assumptions behind MLE, weak priors, and MAP regularization explicit.
