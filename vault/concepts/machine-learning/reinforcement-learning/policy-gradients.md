---
title: Policy gradients
type: concept
created: 2026-07-29
updated: 2026-07-29
tags: [training, optimization, probability]
status: mature
sources: ["src:a3a56fc9e2"]
---

# Policy gradients

Value-based methods learn how good actions are and obtain a policy by maximizing those values. **Policy-gradient methods** parameterize the policy itself and change its parameters to increase expected return.

This direct route is useful when actions are continuous, when the desired policy is stochastic, or when computing $\arg\max_a q(s,a)$ is difficult. A policy $\pi_{\boldsymbol{\phi}}(a\mid s)$ can output discrete probabilities or the parameters of a continuous action density.

## Expected-return objective

For a finite trajectory

$$
\tau=(S_0,A_0,R_1,\ldots,S_T),
$$

let

$$
G_0(\tau)
=
\sum_{t=0}^{T-1}\gamma^tR_{t+1}.
$$

The policy objective is

$$
J(\boldsymbol{\phi})
=
\mathbb{E}_{\tau\sim p_{\boldsymbol{\phi}}}
[G_0(\tau)].
$$

The trajectory density induced by a [[markov-decision-processes|Markov decision process]] is

$$
p_{\boldsymbol{\phi}}(\tau)
=
p_0(s_0)
\prod_{t=0}^{T-1}
\pi_{\boldsymbol{\phi}}(a_t\mid s_t)
\,p(s_{t+1},r_{t+1}\mid s_t,a_t).
$$

The policy affects which actions occur and therefore which states are later visited. Directly differentiating the environment is unnecessary because the score-function identity moves the gradient onto log policy probabilities.

## The trajectory policy gradient

For any differentiable positive density,

$$
\nabla_{\boldsymbol{\phi}}p_{\boldsymbol{\phi}}(\tau)
=
p_{\boldsymbol{\phi}}(\tau)
\nabla_{\boldsymbol{\phi}}
\log p_{\boldsymbol{\phi}}(\tau).
$$

Using this identity,

$$
\begin{aligned}
\nabla_{\boldsymbol{\phi}}J
&=
\nabla_{\boldsymbol{\phi}}
\int p_{\boldsymbol{\phi}}(\tau)G_0(\tau)\,d\tau \\
&=
\int G_0(\tau)
\nabla_{\boldsymbol{\phi}}p_{\boldsymbol{\phi}}(\tau)\,d\tau \\
&=
\mathbb{E}_{\tau\sim p_{\boldsymbol{\phi}}}
\left[
G_0(\tau)
\nabla_{\boldsymbol{\phi}}
\log p_{\boldsymbol{\phi}}(\tau)
\right].
\end{aligned}
$$

Take the logarithm of the trajectory factorization:

$$
\begin{aligned}
\log p_{\boldsymbol{\phi}}(\tau)
&=
\log p_0(s_0)
+
\sum_{t=0}^{T-1}
\log\pi_{\boldsymbol{\phi}}(a_t\mid s_t) \\
&\quad+
\sum_{t=0}^{T-1}
\log p(s_{t+1},r_{t+1}\mid s_t,a_t).
\end{aligned}
$$

The initial distribution and environment kernel do not depend on $\boldsymbol{\phi}$, so their gradients vanish:

$$
\nabla_{\boldsymbol{\phi}}
\log p_{\boldsymbol{\phi}}(\tau)
=
\sum_{t=0}^{T-1}
\nabla_{\boldsymbol{\phi}}
\log\pi_{\boldsymbol{\phi}}(a_t\mid s_t).
$$

Therefore

$$
\nabla_{\boldsymbol{\phi}}J
=
\mathbb{E}
\left[
G_0
\sum_{t=0}^{T-1}
\nabla_{\boldsymbol{\phi}}
\log\pi_{\boldsymbol{\phi}}(A_t\mid S_t)
\right].
$$

This trajectory identity is a finite-horizon form of the **policy-gradient theorem**. Its score-function estimator requires samples from the environment, but not a differentiable or known transition model.

## Reward-to-go and causality

A reward received before time $t$ cannot have been caused by $A_t$. Its expected contribution to the time-$t$ score is zero. Removing such terms gives a lower-variance form.

Define reward-to-go

$$
G_t
=
\sum_{k=t}^{T-1}
\gamma^{k-t}R_{k+1}.
$$

For the $J=\mathbb{E}[G_0]$ objective,

$$
\nabla_{\boldsymbol{\phi}}J
=
\mathbb{E}
\left[
\sum_{t=0}^{T-1}
\gamma^tG_t
\nabla_{\boldsymbol{\phi}}
\log\pi_{\boldsymbol{\phi}}(A_t\mid S_t)
\right].
$$

The factor $\gamma^t$ converts the relative discounting inside $G_t$ back to the absolute discounting of $G_0$. Some presentations absorb this factor into a discounted state-visitation distribution or optimize a slightly different finite-horizon objective, which is why formulas sometimes omit it.

Reward-to-go is not itself a baseline. It is the result of deleting causally irrelevant past rewards from each score term.

## REINFORCE

**REINFORCE** estimates the expectation with sampled complete episodes. For $N$ trajectories,

$$
\widehat{\nabla}_{\boldsymbol{\phi}}J
=
\frac{1}{N}
\sum_{i=1}^N
\sum_{t=0}^{T_i-1}
\gamma^tG_t^{(i)}
\nabla_{\boldsymbol{\phi}}
\log\pi_{\boldsymbol{\phi}}
(a_t^{(i)}\mid s_t^{(i)}).
$$

Gradient ascent uses

$$
\boldsymbol{\phi}
\leftarrow
\boldsymbol{\phi}
+
\alpha
\widehat{\nabla}_{\boldsymbol{\phi}}J.
$$

A deep-learning implementation can minimize the equivalent loss

$$
L_{\mathrm{REINFORCE}}(\boldsymbol{\phi})
=
-
\frac{1}{N}
\sum_{i=1}^N
\sum_{t=0}^{T_i-1}
\gamma^tG_t^{(i)}
\log\pi_{\boldsymbol{\phi}}
(a_t^{(i)}\mid s_t^{(i)}),
$$

where the sampled returns are treated as constants during differentiation. Positive returns increase the log probability of their actions. Negative returns decrease it.

```text reinforce.txt
repeat:
    collect a batch of trajectories using pi_phi
    compute every discounted reward-to-go G[t]
    estimate sum_t gamma^t G[t] grad log pi_phi(a[t] | s[t])
    update phi by gradient ascent
```

## Baselines

REINFORCE is unbiased under its sampling assumptions but often has high variance. Subtracting an action-independent **baseline** preserves the expected gradient:

$$
\nabla_{\boldsymbol{\phi}}J
=
\mathbb{E}
\left[
\sum_t
\gamma^t
(G_t-b(S_t))
\nabla_{\boldsymbol{\phi}}
\log\pi_{\boldsymbol{\phi}}(A_t\mid S_t)
\right].
$$

:::proof Why an action-independent baseline vanishes
Condition on a state $S_t=s$. Then

$$
\begin{aligned}
&\mathbb{E}_{A_t\sim\pi_{\boldsymbol{\phi}}(\cdot\mid s)}
\left[
b(s)
\nabla_{\boldsymbol{\phi}}
\log\pi_{\boldsymbol{\phi}}(A_t\mid s)
\right] \\
&=b(s)
\sum_a
\pi_{\boldsymbol{\phi}}(a\mid s)
\nabla_{\boldsymbol{\phi}}
\log\pi_{\boldsymbol{\phi}}(a\mid s) \\
&=b(s)
\sum_a
\nabla_{\boldsymbol{\phi}}
\pi_{\boldsymbol{\phi}}(a\mid s) \\
&=b(s)
\nabla_{\boldsymbol{\phi}}
\sum_a\pi_{\boldsymbol{\phi}}(a\mid s) \\
&=b(s)\nabla_{\boldsymbol{\phi}}1 \\
&=0.
\end{aligned}
$$

The baseline may depend on the state and time, but not on the sampled action unless an additional correction is made.
:::

A batch mean return is a simple baseline. Using the same samples to compute the mean and their gradients creates small finite-batch dependencies, so implementations detach the statistic and may use a leave-one-out mean when exact unbiasedness matters.

A learned state value $v_\pi(s)$ is more informative. Then

$$
G_t-v_\pi(S_t)
$$

estimates how much better the sampled future was than the average future from that state. Learning this baseline jointly with the policy leads to [[actor-critic]] methods.

Standardizing advantages or returns by a batch standard deviation is a common optimization heuristic. It controls gradient scale, but unlike subtracting an action-independent baseline, it is not an algebraic identity that leaves every finite-batch estimator unchanged.