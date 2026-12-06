---
title: Actor-critic
type: concept
created: 2026-07-29
updated: 2026-07-29
tags: [training, optimization, architecture]
status: mature
sources: ["src:a3a56fc9e2"]
---

# Actor-critic

**Actor-critic** methods learn a policy and a value estimator together. The **actor** $\pi_{\boldsymbol{\phi}}(a\mid s)$ chooses actions. The **critic** estimates how good the resulting states or actions are and supplies a lower-variance learning signal to the actor.

This combines the direct control of [[policy-gradients]] with the bootstrapping efficiency of [[tabular-reinforcement-learning#temporal-difference-learning|temporal-difference learning]]. The exchange is a familiar [[bias-variance-tradeoff|bias-variance trade-off]]: a Monte Carlo return is noisy but does not bootstrap, while a learned critic reduces variance and can introduce bias through approximation error.

![The actor produces actions, while the critic evaluates the actor's experience and supplies a learning signal.|620](../../../assets/actor-critic/architecture.png)

## An action-value critic

The policy gradient can be written using the action value:

$$
\nabla_{\boldsymbol{\phi}}J
=
\mathbb{E}
\left[
\sum_t
\gamma^t
q_\pi(S_t,A_t)
\nabla_{\boldsymbol{\phi}}
\log\pi_{\boldsymbol{\phi}}(A_t\mid S_t)
\right].
$$

A critic $q(S_t,A_t;\boldsymbol{\theta})$ can replace the unknown exact value. An on-policy SARSA target is

$$
y_t^Q
=
R_{t+1}
+
\gamma(1-d_t)
q(S_{t+1},A_{t+1};\boldsymbol{\theta}^-),
$$

where $A_{t+1}\sim\pi_{\boldsymbol{\phi}}(\cdot\mid S_{t+1})$. The critic minimizes

$$
L_Q(\boldsymbol{\theta})
=
\frac{1}{2}
\left[
y_t^Q-q(S_t,A_t;\boldsymbol{\theta})
\right]^2.
$$

The actor uses the critic's value as a stopped weight:

$$
L_\pi(\boldsymbol{\phi})
=
-
q(S_t,A_t;\boldsymbol{\theta})
\log\pi_{\boldsymbol{\phi}}(A_t\mid S_t).
$$

The critic TD error trains the critic. It is not automatically the correct actor weight for an action-value critic. The actor weight here is $q(S_t,A_t;\boldsymbol{\theta})$, or preferably an advantage obtained by subtracting a baseline.

## Advantage functions

The **advantage function** compares one action with the policy's average action at the same state:

$$
A_\pi(s,a)
=
q_\pi(s,a)-v_\pi(s).
$$

It is positive when $a$ is better than the policy's usual behavior in $s$ and negative when it is worse. Since

$$
\mathbb{E}_{A\sim\pi(\cdot\mid s)}[A_\pi(s,A)]
=0,
$$

advantages center actor updates around local action quality rather than the absolute scale of all future rewards.

The state value is an action-independent [[policy-gradients#baselines|baseline]], so replacing $q_\pi$ by $A_\pi$ does not change the exact expected policy gradient:

$$
\nabla_{\boldsymbol{\phi}}J
=
\mathbb{E}
\left[
\sum_t
\gamma^tA_\pi(S_t,A_t)
\nabla_{\boldsymbol{\phi}}
\log\pi_{\boldsymbol{\phi}}(A_t\mid S_t)
\right].
$$

## One-step advantage actor-critic

Learning both $q_\pi$ and $v_\pi$ is often redundant. The Bellman relation gives

$$
q_\pi(s,a)
=
\mathbb{E}
\left[
R_{t+1}+\gamma v_\pi(S_{t+1})
\mid S_t=s,A_t=a
\right].
$$

Therefore the sampled one-step TD error

$$
\delta_t
=
R_{t+1}
+
\gamma(1-d_t)v(S_{t+1};\boldsymbol{\theta})
-
v(S_t;\boldsymbol{\theta})
$$

is an advantage estimator. If $v=v_\pi$ exactly, then

$$
\mathbb{E}[\delta_t\mid S_t=s,A_t=a]
=A_\pi(s,a).
$$

With an approximate critic, calling $\delta_t$ "unbiased" is no longer generally justified. Critic error enters the target and baseline.

The critic minimizes a stopped-target loss

$$
L_V(\boldsymbol{\theta})
=
\frac{1}{2}
\left[
R_{t+1}
+
\gamma(1-d_t)v(S_{t+1};\boldsymbol{\theta}^-)
-
v(S_t;\boldsymbol{\theta})
\right]^2,
$$

while the actor minimizes

$$
L_\pi(\boldsymbol{\phi})
=
-
\widehat A_t
\log\pi_{\boldsymbol{\phi}}(A_t\mid S_t),
\qquad
\widehat A_t=\operatorname{stopgrad}(\delta_t).
$$

**Advantage actor-critic (A2C)** commonly refers to a synchronous, batched implementation of this pattern. Actor and critic may use different learning rates because their optimization problems have different scales and conditioning.

![A2C shares experience between a policy actor and a state-value critic.|360](../../../assets/actor-critic/advantage-actor-critic.png)

```text a2c.txt
repeat:
    collect on-policy transitions
    compute delta = r + gamma * (1 - done) * V(s_next) - V(s)
    update the critic toward the stopped TD target
    update the actor using stop_gradient(delta) * grad log pi(a | s)
```

## Generalized advantage estimation

A one-step TD advantage has relatively low variance and can have substantial bootstrap bias. A complete Monte Carlo advantage

$$
G_t-v(S_t)
$$

uses less bootstrapping but has high variance. **Generalized advantage estimation (GAE)** interpolates between them with parameter $\lambda\in[0,1]$.

First define every one-step TD residual

$$
\delta_t
=
R_{t+1}
+
\gamma(1-d_t)v(S_{t+1})
-
v(S_t).
$$

For a finite trajectory, GAE is

$$
\widehat A_t^{\mathrm{GAE}(\gamma,\lambda)}
=
\sum_{l=0}^{T-t-1}
(\gamma\lambda)^l\delta_{t+l}.
$$

Equivalently, compute it backward:

$$
\widehat A_t
=
\delta_t
+
\gamma\lambda(1-d_t)\widehat A_{t+1}.
$$

At $\lambda=0$,

$$
\widehat A_t=\delta_t,
$$

so the estimate is one-step TD. At $\lambda=1$, the residuals telescope. If the trajectory truly terminates and the terminal value is zero,

$$
\widehat A_t=G_t-v(S_t).
$$

For a rollout truncated before the environment terminates, the final bootstrap value must be retained. Treating a time-limit truncation as a terminal state introduces a separate bias.

![The lambda parameter moves an estimator from one-step bootstrapping toward a full Monte Carlo return.|620](../../../assets/actor-critic/td-lambda.webp)

The associated value target is

$$
\widehat V_t^{\lambda}
=
v(S_t)+\widehat A_t^{\mathrm{GAE}}.
$$

A critic can regress toward this stopped target:

$$
L_V(\boldsymbol{\theta})
=
\frac{1}{2}
\left[
\widehat V_t^{\lambda}
-
v(S_t;\boldsymbol{\theta})
\right]^2.
$$

The actor uses the stopped GAE advantage in its log-probability loss. Values such as $\lambda=0.9$ to $0.99$ are common, but the best setting depends on reward noise, horizon, discounting, and critic accuracy.

```text gae.txt
for each trajectory, moving backward:
    delta[t] = r[t] + gamma * (1 - done[t]) * V(s[t+1]) - V(s[t])
    A[t] = delta[t] + gamma * lambda * (1 - done[t]) * A[t+1]
    value_target[t] = A[t] + V(s[t])

update the critic toward value_target
update the actor using the stopped A values
```