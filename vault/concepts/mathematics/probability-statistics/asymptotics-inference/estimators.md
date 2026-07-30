---
title: Estimators
type: concept
created: 2026-07-03
updated: 2026-07-28
tags: [math, probability, theory]
status: draft
sources: ["src:1eb4354235"]
---

# Estimators

Statistics works backwards from probability: instead of computing outcomes from a known distribution, we observe outcomes and infer the distribution that produced them. An **estimator** is the tool for that inference. It is a rule that turns a **sample** of data into a guess for an unknown parameter of the underlying model.

## The setup

We start with a **sample**, data points $x_1, x_2, \ldots, x_n$, whose count $n$ is the **sample size**. We model these as realizations of [[random-variables|random variables]] $X_1, \ldots, X_n$ drawn from a **population distribution** (or **model**) $P_\theta$, indexed by an unknown parameter $\theta$ living in a **parameter space** $\Theta$. The goal is to recover $\theta$ from the data.

Formally the model is a [[joint-distributions|joint distribution]] over $X_1, \ldots, X_n$ (variables can depend on each other), but the common and simplest assumption is that they are **i.i.d.** (see [[random-variables]]), so the joint factorizes into a product of one shared distribution $P_\theta$. We imagine some true $\theta$ generated the data, and we want a good guess for it.

## An estimator is a random variable

An **estimator** is a function of the sample,

$$
T = t(X_1, X_2, \ldots, X_n)
$$

Because it is built from the random variables $X_i$, the estimator $T$ is **itself a random variable** (before the data is seen). Once we observe concrete values $x_i$, plugging them in gives a single number, the **estimate** $\hat\theta = t(x_1, \ldots, x_n)$. Keeping this distinction straight is the key to the whole subject: $T$ has a distribution and we study its average and spread, while $\hat\theta$ is one realization.

:::example Two estimators for the tea-tasting lady
A lady claims she can taste whether milk or tea was poured first. Over $n$ trials we record $x_i = 1$ for a correct call and $0$ otherwise, modelling each trial as [[bernoulli-distribution|Bernoulli]]$(\theta)$ with $\theta$ her true success rate. Two candidate estimators:

- the **last-observation** estimator $T^{(1)} = X_n$, using only the final trial,
- the **sample-mean** estimator $T^{(2)} = \bar X_n = \tfrac1n\sum_i X_i$, the fraction correct.

On the data $1, 0, 1, 1, 0$ they give $\hat\theta^{(1)} = x_5 = 0$ and $\hat\theta^{(2)} = \tfrac{3}{5} = 0.6$. Both are valid estimators; the rest of this page is about deciding which is *better*.
:::

## Bias

The first quality measure is **bias**: does the estimator hit the target on average? For a true parameter $\theta$,

$$
\mathrm{Bias}_\theta(T) = \mathbb{E}_\theta[T] - \theta
$$

where $\mathbb{E}_\theta$ is the expectation assuming $\theta$ is true. If the bias is zero for **every** $\theta$, the estimator is **unbiased**: repeated over many samples it neither systematically overshoots nor undershoots. A nonzero bias means a systematic error baked in even on average.

## Mean squared error

Bias ignores *variability*. An estimator can be right on average yet swing wildly from sample to sample. The **mean squared error** captures both at once, the average squared distance from the target:

$$
\mathrm{MSE}_\theta(T) = \mathbb{E}_\theta[(T - \theta)^2]
$$

and it splits cleanly into a variance part (random error) and a bias part (systematic error):

$$
\mathrm{MSE}_\theta(T) = \mathrm{Var}_\theta(T) + \mathrm{Bias}_\theta(T)^2
$$

:::proof
Write $m = \mathbb{E}_\theta[T]$ and add and subtract it inside the square:

$$
\mathbb{E}[(T - \theta)^2] = \mathbb{E}[(T - m)^2] + 2(m - \theta)\underbrace{\mathbb{E}[T - m]}_{=\,0} + (m - \theta)^2 = \mathrm{Var}(T) + \mathrm{Bias}(T)^2
$$
:::

This is the same MSE minimized when fitting machine-learning models, and the same **[[bias-variance-tradeoff|bias-variance]]** split that governs them.

:::example Why the sample mean wins
Both tea estimators are unbiased: $\mathbb{E}_\theta[X_n] = \theta$ and $\mathbb{E}_\theta[\bar X_n] = \tfrac1n\sum_i \mathbb{E}[X_i] = \theta$. They differ entirely in variance. The single trial has $\mathrm{Var}(T^{(1)}) = \theta(1-\theta)$, while averaging $n$ independent trials shrinks it by a factor $n$ (see [[variance]]):

$$
\mathrm{Var}_\theta(T^{(2)}) = \frac{1}{n^2}\sum_{i=1}^n \mathrm{Var}(X_i) = \frac{\theta(1-\theta)}{n}
$$

So $\mathrm{MSE}(T^{(2)}) = \tfrac{\theta(1-\theta)}{n}$ against $\mathrm{MSE}(T^{(1)}) = \theta(1-\theta)$: the sample mean uses all the data and is $n$ times more concentrated. As $n \to \infty$ its MSE tends to zero.
:::

An estimator whose MSE tends to zero as the sample grows is **consistent**: it converges to the true parameter with more data, a guarantee made precise by the [[law-of-large-numbers]].

## The sample variance and the $n-1$ correction

The most famous bias story is estimating a variance $\sigma^2$. The natural "plug-in" estimator replaces the true mean with the sample mean $\bar X_n$,

$$
\hat\sigma^2 = \frac{1}{n}\sum_{i=1}^n (X_i - \bar X_n)^2
$$

but this is **biased low**, because the data hugs its own sample mean more tightly than the true mean:

$$
\mathbb{E}[\hat\sigma^2] = \frac{n-1}{n}\,\sigma^2 < \sigma^2
$$

:::proof
Use the identity $\sum_i (X_i - \bar X_n)^2 = \sum_i (X_i - \mu)^2 - n(\bar X_n - \mu)^2$ and take expectations. The first term has expectation $n\sigma^2$; the second is $n\,\mathrm{Var}(\bar X_n) = n\cdot\tfrac{\sigma^2}{n} = \sigma^2$. So

$$
\mathbb{E}\Big[\sum_i (X_i - \bar X_n)^2\Big] = n\sigma^2 - \sigma^2 = (n-1)\sigma^2
$$

and dividing by $n$ gives $\tfrac{n-1}{n}\sigma^2$.
:::

Dividing by $n-1$ instead of $n$ removes the bias exactly, which is where the mysterious denominator comes from. This is the **(unbiased) sample variance**:

$$
S^2 = \frac{1}{n-1}\sum_{i=1}^n (X_i - \bar X_n)^2, \qquad \mathbb{E}[S^2] = \sigma^2
$$

The bias vanishes as $n\to\infty$ regardless (the plug-in estimator is **asymptotically unbiased**), so the correction matters most for small samples.

:::note Unbiased is not always best
Forcing the bias to zero has a cost: $S^2$ actually has a **higher MSE** than the biased plug-in estimator. Removing the bias adds enough variance that the total error grows. Classical statistics prizes unbiasedness, but when overall accuracy (MSE) is what matters, a little bias can be worth it, exactly the bias-variance trade-off again.
:::

## Constructing estimators

The examples above were guessed, but there are systematic recipes. The dominant one, and the workhorse behind most of machine learning, is [[maximum-likelihood-estimation]]: pick the parameter that makes the observed data most probable. (Beyond a point estimate $\hat\theta$, one can also report a whole plausible *region* for $\theta$, a confidence interval, and test whether a model fits, both topics of their own.)
