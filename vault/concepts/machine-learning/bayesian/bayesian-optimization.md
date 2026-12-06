---
title: Bayesian optimization
type: concept
created: 2026-07-29
updated: 2026-07-29
tags: [probability, optimization, training]
status: mature
sources: ["src:a48bd5513d"]
---

# Bayesian optimization

**Bayesian optimization** finds good inputs to an expensive black-box function by alternating probabilistic modeling and strategic evaluation. It is designed for objectives whose gradients are unavailable and whose evaluations may require a clinical trial, production run, simulation, or model-training job.

Examples include:

- choosing drug dosages to balance efficacy and side effects
- tuning a manufacturing process to maximize yield
- selecting learning rates, regularization, and architecture under an expensive training budget
- searching alloy compositions that must be synthesized in a laboratory

Formally, suppose

$$
f:\mathcal{X}\to\mathbb{R}
$$

is unknown and we seek

$$
\mathbf{x}^*
=\arg\max_{\mathbf{x}\in\mathcal{X}}f(\mathbf{x}).
$$

At round $t$, we choose $\mathbf{x}_t$ and observe

$$
y_t=f(\mathbf{x}_t)+\epsilon_t,
$$

with measurement noise $\epsilon_t$. The function is a black box because we can evaluate it but cannot use a reliable analytic form or gradient.

![Bayesian optimization alternates fitting a surrogate, scoring candidates, evaluating the black box, and updating the data.](../../../assets/bayesian-optimization/optimization-loop.jpg)

Optimization from a small number of observations requires structure. A common surrogate is a [[gaussian-processes|Gaussian process]]

$$
f\sim\mathcal{GP}(m_0,k),
$$

whose kernel says that related inputs should have related outputs. After data $\mathcal{D}_t$, the posterior supplies a mean $\mu_t(\mathbf{x})$ and standard deviation $\sigma_t(\mathbf{x})$.

## Optimization loop

A Bayesian-optimization round is:

1. Fit or update the surrogate using $\mathcal{D}_t$.
2. Build an acquisition function $a_t(\mathbf{x})$ from the surrogate posterior.
3. Select

$$
\mathbf{x}_{t+1}
=\arg\max_{\mathbf{x}\in\mathcal{X}}a_t(\mathbf{x}).
$$

4. Evaluate the black box and observe $y_{t+1}$.
5. Add $(\mathbf{x}_{t+1},y_{t+1})$ to the data.

The acquisition is cheap relative to the black box, so it can be optimized with many starts, gradients, evolutionary search, or enumeration over a candidate pool.

[[active-learning]] uses similar machinery but has a different goal. Active learning queries points that improve knowledge or predictions. Bayesian optimization explores only in service of finding high objective values.

## Exploration and exploitation

**Exploitation** favors inputs with high posterior mean. **Exploration** favors inputs whose uncertain value could be much better than currently believed.

Pure exploitation can remain near a misleading early optimum. Pure uncertainty sampling spends evaluations in uncertain but low-value regions. A useful acquisition values uncertainty according to its potential effect on the optimization objective.

## Bandit view

A multi-armed bandit has $K$ actions with unknown reward distributions. At each round, the learner chooses an arm $a_t$ and observes reward $r_t$. It wants large cumulative reward while simultaneously learning which arms are good.

Bayesian optimization is a correlated, often continuous-armed bandit. Each input is an arm, and the GP kernel shares information between nearby or structurally related arms. In hyperparameter tuning, observing validation accuracy at learning rate $0.01$ changes beliefs about rate $0.011$. An independent-arm bandit would not generalize between them.

## Regret

Let

$$
\mathbf{x}^*
\in\arg\max_{\mathbf{x}\in\mathcal{X}}f(\mathbf{x}).
$$

The **instantaneous regret** is

$$
\Delta_t
=f(\mathbf{x}^*)-f(\mathbf{x}_t).
$$

The **cumulative regret** is

$$
R_T
=\sum_{t=1}^{T}\Delta_t
=T f(\mathbf{x}^*)-
\sum_{t=1}^{T}f(\mathbf{x}_t).
$$

A no-regret strategy has

$$
\frac{R_T}{T}\to0.
$$

This says average regret vanishes. Because $\Delta_t\ge0$, it also implies that the fraction of rounds with regret above any fixed $\epsilon>0$ goes to zero. It does not require every individual sequence value $\Delta_t$ to converge to zero. Occasional exploratory evaluations may continue.

Cumulative regret is appropriate when every evaluation's reward matters, as in online treatment allocation. In pure black-box optimization, the final recommendation may matter more. Then **simple regret** is

$$
s_T
=f(\mathbf{x}^*)-f(\hat{\mathbf{x}}_T),
$$

where $\hat{\mathbf{x}}_T$ is the recommended solution after $T$ evaluations.

## Upper confidence bound

The **upper confidence bound (UCB)** acquisition is

$$
a_t^{\mathrm{UCB}}(\mathbf{x})
=
\mu_t(\mathbf{x})
+
\sqrt{\beta_{t+1}}\,\sigma_t(\mathbf{x}).
$$

Some conventions absorb the square root into $\beta_t$. The mean is exploitation. The uncertainty bonus is exploration.

UCB follows the principle of optimism under uncertainty. Act as if every point could attain its current plausible upper value. If the selected point performs well, the learner receives a good reward. If it performs poorly, the observation removes an optimistic possibility.

A fixed multiplier such as two standard deviations is only a pointwise Gaussian interval. GP-UCB theory requires a schedule $\beta_t$ chosen so that confidence holds uniformly across the relevant inputs and rounds with high probability. The schedule depends on the domain, kernel assumptions, desired failure probability, and whether $f$ is assumed to be a GP draw or an RKHS-bounded function.

Under suitable assumptions, a typical high-probability bound has the form

$$
R_T
=O\left(
\sqrt{T\beta_T\gamma_T}
\right),
$$

up to constants and logarithmic factors. Here

$$
\gamma_T
=
\max_{S\subseteq\mathcal{X},\,|S|=T}
I(\mathbf{f}_S;\mathbf{y}_S)
$$

is the maximum information obtainable from $T$ noisy evaluations. For homoscedastic Gaussian noise,

$$
\gamma_T
=
\max_{|S|=T}
\frac{1}{2}
\log\det
\left(
\mathbf{I}+\sigma_n^{-2}\mathbf{K}_{SS}
\right).
$$

The bound connects optimization and learning. If observations constrain the function efficiently, $\gamma_T$ grows slowly and low regret is possible. Linear kernels have logarithmic growth times their effective dimension. RBF kernels on bounded low-dimensional domains have polylogarithmic growth. Finite-smoothness Matérn kernels have polynomial growth whose exponent worsens with input dimension and improves with smoothness. Exact exponents depend on the theorem's domain and spectral assumptions.

If observations reveal no information about other inputs, information can grow linearly and this style of bound need not be sublinear. This is the curse of dimensionality in another form. Bayesian optimization works best when a modest-dimensional structured representation makes generalization between evaluations credible.

## Probability of improvement

Let $\tau_t$ be the improvement threshold. In noise-free optimization this can be the best observed value. With noisy observations, using $\max_i y_i$ can select a noise outlier. A common alternative uses the best posterior latent mean at evaluated points, or a noisy acquisition that integrates uncertainty in the incumbent.

The **probability of improvement (PI)** is

$$
a_t^{\mathrm{PI}}(\mathbf{x})
=
\mathbb{P}
(f(\mathbf{x})>\tau_t\mid\mathcal{D}_t).
$$

Under the GP posterior,

$$
f(\mathbf{x})\mid\mathcal{D}_t
\sim
\mathcal{N}
(\mu_t(\mathbf{x}),\sigma_t^2(\mathbf{x})).
$$

Define

$$
z_t(\mathbf{x})
=
\frac{\mu_t(\mathbf{x})-\tau_t}
{\sigma_t(\mathbf{x})}.
$$

For $\sigma_t(\mathbf{x})>0$,

$$
\begin{aligned}
a_t^{\mathrm{PI}}(\mathbf{x})
&=
\mathbb{P}
\left(
\frac{f(\mathbf{x})-\mu_t(\mathbf{x})}
{\sigma_t(\mathbf{x})}
>
\frac{\tau_t-\mu_t(\mathbf{x})}
{\sigma_t(\mathbf{x})}
\right) \\
&=
\Phi(z_t(\mathbf{x})),
\end{aligned}
$$

where $\Phi$ is the standard-normal CDF.

PI cares whether improvement occurs, not how large it is. It may prefer a point with a high chance of tiny improvement over one with a smaller chance of a major gain. An exploration offset can raise the threshold to $\tau_t+\xi$, though $\xi$ then becomes a tuning choice.

## Expected improvement

Define improvement

$$
I_t(\mathbf{x})
=\max(0,f(\mathbf{x})-\tau_t).
$$

The **expected improvement (EI)** acquisition is

$$
a_t^{\mathrm{EI}}(\mathbf{x})
=
\mathbb{E}
[I_t(\mathbf{x})\mid\mathcal{D}_t].
$$

For Gaussian $f(\mathbf{x})$ and positive posterior standard deviation,

$$
a_t^{\mathrm{EI}}(\mathbf{x})
=
(\mu_t(\mathbf{x})-\tau_t)
\Phi(z_t(\mathbf{x}))
+
\sigma_t(\mathbf{x})
\phi(z_t(\mathbf{x})),
$$

where $\phi$ is the standard-normal density.

The first term rewards a large predicted gain weighted by its probability. The second rewards uncertainty near the improvement boundary.

![Expected improvement is positive where either the posterior mean or uncertainty permits a gain over the incumbent.](../../../assets/bayesian-optimization/expected-improvement.png)

### Derivation

Let

$$
Z
=
\frac{f(\mathbf{x})-\mu_t(\mathbf{x})}
{\sigma_t(\mathbf{x})}
\sim\mathcal{N}(0,1).
$$

Then

$$
f(\mathbf{x})
=\mu_t(\mathbf{x})+\sigma_t(\mathbf{x})Z.
$$

Improvement is positive when $Z>-z_t(\mathbf{x})$. Therefore

$$
\begin{aligned}
a_t^{\mathrm{EI}}(\mathbf{x})
={}&
\sigma_t(\mathbf{x})
\int_{-z_t(\mathbf{x})}^{\infty}
[z+z_t(\mathbf{x})]\phi(z)\,dz \\
={}&
\sigma_t(\mathbf{x})
\left[
 z_t(\mathbf{x})
 \int_{-z_t(\mathbf{x})}^{\infty}\phi(z)\,dz
+
 \int_{-z_t(\mathbf{x})}^{\infty}z\phi(z)\,dz
\right].
\end{aligned}
$$

By symmetry,

$$
\int_{-z_t}^{\infty}\phi(z)\,dz
=\Phi(z_t).
$$

Since $\phi'(z)=-z\phi(z)$,

$$
\int_{-z_t}^{\infty}z\phi(z)\,dz
=\phi(-z_t)
=\phi(z_t).
$$

Substitution gives

$$
\begin{aligned}
a_t^{\mathrm{EI}}(\mathbf{x})
&=
\sigma_t z_t\Phi(z_t)
+
\sigma_t\phi(z_t) \\
&=
(\mu_t-\tau_t)\Phi(z_t)
+
\sigma_t\phi(z_t).
\end{aligned}
$$

When $\sigma_t(\mathbf{x})=0$, define EI by continuity as

$$
\max(0,\mu_t(\mathbf{x})-\tau_t).
$$

In noisy settings, **noisy expected improvement** averages improvement over uncertainty in latent values and the incumbent. Batch versions value the joint improvement from several simultaneous evaluations. EI has useful theoretical results under stated assumptions, but it should not be described as universally parameter-free or as having the same regret behavior as every UCB variant.

## Thompson sampling

**Thompson sampling** uses probability matching. Draw one function from the posterior

$$
\tilde{f}_{t+1}
\sim p(f\mid\mathcal{D}_t)
$$

and evaluate its maximizer:

$$
\mathbf{x}_{t+1}
\in
\arg\max_{\mathbf{x}\in\mathcal{X}}
\tilde{f}_{t+1}(\mathbf{x}).
$$

Let

$$
\pi_t(\mathbf{x})
=
\mathbb{P}
\left(
\mathbf{x}\in\arg\max_{\mathbf{x}'}f(\mathbf{x}')
\mid\mathcal{D}_t
\right).
$$

The posterior sample's maximizer is distributed according to $\pi_t$. To see this, write

$$
\pi_t(\mathbf{x})
=
\mathbb{E}_{f\mid\mathcal{D}_t}
\left[
\mathbf{1}
\left\{
\mathbf{x}\in\arg\max_{\mathbf{x}'}f(\mathbf{x}')
\right\}
\right].
$$

One sampled function supplies one Monte Carlo draw of this indicator's maximizer. The randomization naturally explores when different plausible functions have different optima and exploits when their optima agree.

On a finite candidate set, draw the joint posterior vector and take its argmax. On a continuous domain, approximate function sampling with random Fourier features or another finite representation, then optimize that sample. Independent pointwise draws are invalid because they destroy the GP's correlations.

## Comparing acquisitions

![UCB, PI, EI, and Thompson sampling express different exploration and exploitation choices.](../../../assets/bayesian-optimization/acquisition-functions.webp)

| Acquisition | Rule | Strength | Common weakness |
|---|---|---|---|
| UCB | $\mu_t+\sqrt{\beta_t}\sigma_t$ | Transparent optimism and regret theory | Confidence schedule must be chosen |
| PI | $\Phi(z_t)$ | Simple probability of beating a threshold | Ignores improvement magnitude |
| EI | $(\mu_t-\tau_t)\Phi(z_t)+\sigma_t\phi(z_t)$ | Values magnitude and probability jointly | Incumbent handling is delicate with noise |
| Thompson | Maximize a posterior function draw | Natural randomized probability matching | Function sampling and inner optimization can be costly |

Information-theoretic acquisitions target entropy of the maximizer or of high-value regions. They can focus exploration more directly than global uncertainty sampling, but often require nested Monte Carlo or approximations.

## Practical optimization

The acquisition itself can be multimodal. Continuous optimization commonly uses many random or quasi-random starts followed by gradient-based refinement. Mixed categorical and continuous spaces may require specialized kernels and optimizers.

Important practical details include:

- transform positive hyperparameters to log scale
- normalize objective values and continuous inputs
- account for observation noise and repeated evaluations
- model evaluation cost when it varies across inputs
- use batch acquisitions when evaluations run in parallel
- include constraints rather than assigning an arbitrary penalty after evaluation
- avoid treating integer and categorical choices as ordinary smooth coordinates without justification

The surrogate must be checked as data accumulate. Kernel hyperparameters fitted from very few observations can produce unstable uncertainty. Priors and bounds should rule out pathological length scales and noise levels.

## When Bayesian optimization is a poor fit

Bayesian optimization is less attractive when evaluations are cheap enough for ordinary global optimization, reliable gradients are available, input dimension is high without lower-dimensional structure, or the objective changes faster than the sequential model can adapt.

Its sample efficiency comes from assumptions. If similar inputs need not have similar outputs under the chosen representation, the surrogate cannot generalize and acquisitions cannot outperform broad search reliably.

The motivating applications, active-learning contrast, bandit interpretation, regret discussion, UCB information connection, PI calculation, full EI proof, and Thompson-sampling argument preserve the sequence of the original garden note. The regret notation, confidence schedule, noisy incumbent, and theorem conditions are corrected.
