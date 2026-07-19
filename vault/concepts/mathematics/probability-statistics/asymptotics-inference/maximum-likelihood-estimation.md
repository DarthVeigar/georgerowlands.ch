---
title: Maximum Likelihood Estimation
type: concept
created: 2026-07-03
updated: 2026-07-03
tags: [math, probability, theory]
status: draft
sources: ["src:1eb4354235"]
---

# Maximum likelihood estimation

**Maximum likelihood estimation** (MLE) is the dominant recipe for building [[estimators]], and the principle behind most of how machine-learning models are fit. The idea is a single sentence: **choose the parameter that makes the observed data most probable**. Everything else is carrying that idea through the math.

## The likelihood function

Suppose the data $x_1, \ldots, x_n$ are [[random-variables|i.i.d.]] draws from a model $P_\theta$ with unknown parameter $\theta$. The **likelihood** is the joint probability of exactly that data, read as a function of $\theta$:

$$
\mathcal{L}(\theta) = \prod_{i=1}^n p(x_i;\theta) \quad\text{(discrete)}, \qquad \mathcal{L}(\theta) = \prod_{i=1}^n f(x_i;\theta) \quad\text{(continuous)}
$$

using the PMF $p$ or density $f$ (the product is the [[joint-distributions|joint distribution]] under independence). The formula is identical to a joint probability, but the **viewpoint is flipped**, and that flip is the whole concept.

:::info Probability vs likelihood
Same expression, opposite question:

- **Probability** fixes $\theta$ and varies the data: "given this $\theta$, how probable is each dataset?" It sums to one over datasets.
- **Likelihood** fixes the data and varies $\theta$: "given the data we saw, how plausible is each $\theta$?" It does **not** integrate to one over $\theta$, so a likelihood is not a probability.
:::

For a coin tossed three times giving $(1, 0, 1)$ with $X_i \sim \mathrm{Ber}(\theta)$, the likelihood is $\mathcal{L}(\theta) = \theta \cdot (1-\theta) \cdot \theta = \theta^2(1-\theta)$. Evaluating it, $\mathcal{L}(0.5) = 0.125$, $\mathcal{L}(0.7) = 0.147$, $\mathcal{L}(0.9) = 0.081$: the data $(1,0,1)$ is most plausibly explained by $\theta$ near $\tfrac23$.

![The likelihood of the data (1, 0, 1) as a function of θ, peaking at the maximum-likelihood estimate θ = 2/3.|440](../../../../assets/maximum-likelihood-estimation/likelihood-curve.png)

## Maximizing the likelihood

The **maximum likelihood estimate** is the peak of that curve:

$$
\hat\theta = \arg\max_{\theta \in \Theta} \mathcal{L}(\theta)
$$

Replacing the data by the random variables makes it the **MLE estimator** $T_{\mathrm{ML}} = t_{\mathrm{ML}}(X_1, \ldots, X_n)$, a random variable like any other estimator; plugging in observed data yields the number $\hat\theta$.

In practice we maximize the **log-likelihood** $\ell(\theta) = \log \mathcal{L}(\theta)$ instead. The logarithm is increasing, so it has the same maximizer, but it turns the product into a sum, which is numerically stable and far easier to differentiate:

$$
\ell(\theta) = \sum_{i=1}^n \log p(x_i;\theta)
$$

The recipe is then standard calculus: differentiate $\ell$, set $\ell'(\theta) = 0$, solve for $\theta$, and confirm it is a maximum (check concavity or the second derivative).

## Worked example: Bernoulli

For the tea-tasting lady, each trial is [[bernoulli-distribution|Bernoulli]]$(\theta)$ with $p(x_i;\theta) = \theta^{x_i}(1-\theta)^{1-x_i}$. Writing $s_n = \sum_i x_i$ for the number of successes, the likelihood collapses neatly:

$$
\mathcal{L}(\theta) = \prod_{i=1}^n \theta^{x_i}(1-\theta)^{1-x_i} = \theta^{s_n}(1-\theta)^{n-s_n}
$$

Take the log, turning the exponents into coefficients:

$$
\ell(\theta) = s_n \log\theta + (n - s_n)\log(1-\theta)
$$

Differentiate and set to zero (the $s_n$ and $n-s_n$ are constants in $\theta$):

$$
\ell'(\theta) = \frac{s_n}{\theta} - \frac{n - s_n}{1-\theta} = 0 \;\Longrightarrow\; s_n(1-\theta) = (n-s_n)\theta \;\Longrightarrow\; \hat\theta = \frac{s_n}{n}
$$

So the MLE is exactly the **sample mean**, $T_{\mathrm{ML}} = \bar X_n$: the most likely success rate is the fraction of successes observed, which is reassuringly what intuition already suggested.

## Worked example: Normal mean and variance

With $X_i \sim \mathcal{N}(\mu, \sigma^2)$ and *both* parameters unknown, the log-likelihood of the [[normal-distribution|normal]] density is

$$
\ell(\mu, \sigma^2) = -\frac{n}{2}\log(2\pi\sigma^2) - \frac{1}{2\sigma^2}\sum_{i=1}^n (x_i - \mu)^2
$$

**For $\mu$**, only the second term depends on it, and $\tfrac{\partial}{\partial\mu}(x_i-\mu)^2 = -2(x_i-\mu)$, so

$$
\frac{\partial \ell}{\partial \mu} = \frac{1}{\sigma^2}\sum_{i=1}^n (x_i - \mu) = 0 \;\Longrightarrow\; \hat\mu = \frac{1}{n}\sum_{i=1}^n x_i = \bar X_n
$$

the sample mean again (and $\ell$ is concave in $\mu$, so this is the global maximum).

**For $\sigma^2$**, differentiating both terms and setting to zero,

$$
\frac{\partial \ell}{\partial \sigma^2} = -\frac{n}{2\sigma^2} + \frac{1}{2\sigma^4}\sum_{i=1}^n (x_i - \mu)^2 = 0 \;\Longrightarrow\; \hat\sigma^2 = \frac{1}{n}\sum_{i=1}^n (x_i - \hat\mu)^2
$$

the plug-in variance around the estimated mean. So MLE recovers the obvious estimators, and reveals a subtlety: this $\hat\sigma^2$ divides by $n$ and is therefore **biased low**. The unbiased fix (dividing by $n-1$) is worked out on the [[estimators]] page.

## Why MLE is the default

Beyond being intuitive, the MLE has strong guarantees as the sample grows:

- **Consistent**: $\hat\theta \to \theta$ as $n \to \infty$ (by the [[law-of-large-numbers]]), so more data drives it to the truth.
- **Asymptotically normal**: the distribution of $\hat\theta$ approaches a [[normal-distribution|normal]] centered at $\theta$, which is what makes confidence intervals for it possible.
- **Asymptotically efficient**: it attains the smallest possible variance of any consistent estimator in the limit (the Cramér-Rao lower bound).

## MLE in machine learning

Training a probabilistic model is usually MLE in disguise. Maximizing the log-likelihood is the same as **minimizing the negative log-likelihood**, which for a classifier is exactly the **cross-entropy loss**, and a language model trained to predict the next token is maximizing the likelihood of its training text (see [[language-modeling]]). When there is no closed-form maximizer, as in logistic regression or a neural network, the same objective is optimized numerically with gradient descent.
