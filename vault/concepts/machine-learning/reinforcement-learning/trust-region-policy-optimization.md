---
title: Trust region policy optimization
type: concept
created: 2026-07-29
updated: 2026-07-29
tags: [training, optimization, probability]
status: mature
sources: ["src:a3a56fc9e2"]
---

# Trust region policy optimization

A [[policy-gradients|policy-gradient]] step can be small in parameter space and still change action probabilities dramatically. **Trust region policy optimization (TRPO)** limits change in policy space, where the size of an update is measured by [[kullback-leibler-divergence|KL divergence]].

Let $\pi_{\mathrm{old}}$ generate a batch and let $\pi_{\boldsymbol{\phi}}$ be the candidate policy. The action-probability ratio is

$$
r_t(\boldsymbol{\phi})
=
\frac{\pi_{\boldsymbol{\phi}}(A_t\mid S_t)}
{\pi_{\mathrm{old}}(A_t\mid S_t)}.
$$

If the candidate doubles the probability of the sampled action, the ratio is two. If it halves the probability, the ratio is one half.

## The surrogate objective

The basic surrogate is

$$
L_{\mathrm{sur}}(\boldsymbol{\phi})
=
\mathbb{E}_{(S_t,A_t)\sim\pi_{\mathrm{old}}}
\left[
r_t(\boldsymbol{\phi})
\widehat A_t
\right],
$$

where $\widehat A_t$ estimates the old policy's [[actor-critic#advantage-functions|advantage]]. The ratio corrects the conditional action probability:

$$
\mathbb{E}_{A\sim\pi_{\mathrm{old}}(\cdot\mid s)}
\left[
\frac{\pi_{\boldsymbol{\phi}}(A\mid s)}
{\pi_{\mathrm{old}}(A\mid s)}
f(A)
\right]
=
\mathbb{E}_{A\sim\pi_{\boldsymbol{\phi}}(\cdot\mid s)}[f(A)].
$$

It does not exactly correct the state distribution, which also changes when a new policy alters earlier actions. The surrogate holds the old state-visitation distribution fixed and is accurate locally, which is why controlling policy movement matters.

## The trust-region constraint

TRPO approximately solves

$$
\begin{aligned}
\max_{\boldsymbol{\phi}}
&\quad
L_{\mathrm{sur}}(\boldsymbol{\phi}) \\
\text{subject to}
&\quad
\mathbb{E}_{S\sim d_{\mathrm{old}}}
\left[
D_{\mathrm{KL}}
\left(
\pi_{\mathrm{old}}(\cdot\mid S)
\mathbin{\|}
\pi_{\boldsymbol{\phi}}(\cdot\mid S)
\right)
\right]
\le\delta,
\end{aligned}
$$

where $d_{\mathrm{old}}$ is the old policy's sampled state distribution and $\delta$ is the trust-region radius.

![TRPO accepts policy updates only when their average KL remains inside a chosen trust region.|460](../../../assets/trust-region-policy-optimization/trust-region.png)

The direction of KL is explicit. States are weighted under the old policy, and at each state the expectation inside KL is also taken under the old action distribution.

## Local approximation

Solving the nonlinear constrained problem exactly would be expensive. Around the old parameters $\boldsymbol{\phi}_{\mathrm{old}}$, TRPO:

- linearizes the surrogate objective,
- approximates the KL constraint quadratically,
- uses the KL Hessian, closely related to the Fisher information matrix, as the local geometry.

If $\mathbf{g}$ is the surrogate gradient and $\mathbf{F}$ is the local KL curvature, the idealized step direction is

$$
\Delta\boldsymbol{\phi}
\propto
\mathbf{F}^{-1}\mathbf{g}.
$$

This is a natural-gradient direction. Practical TRPO does not form and invert a dense Fisher matrix. It uses Fisher-vector products and conjugate gradient to approximate the direction, scales it to the KL radius, and applies a line search to check the actual surrogate improvement and divergence.

TRPO normally performs one constrained policy update from a batch. It should not be justified as a method for taking many unrestricted epochs over the same on-policy data. [[proximal-policy-optimization|PPO]] is the later method designed around multiple minibatch epochs with a simpler first-order objective.