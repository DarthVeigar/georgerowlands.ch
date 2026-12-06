---
title: Deep reinforcement learning
type: concept
created: 2026-07-29
updated: 2026-07-29
tags: [training, optimization, architecture]
status: mature
sources: ["src:a3a56fc9e2"]
---

# Deep reinforcement learning

A tabular value function stores a separate number for every state or state-action pair. This becomes impossible when states are images, action spaces are continuous, or useful generalization between similar situations is required. **Deep reinforcement learning** uses neural function approximators for values, policies, or environment models.

The benefit is generalization. Updating one input can improve predictions at related inputs. The danger is also generalization: one update can damage values elsewhere, and the training targets often depend on the same changing functions being trained.

## Discrete and continuous actions

A policy over a finite action set can output logits followed by a [[logits|softmax]] distribution:

$$
\pi_{\boldsymbol{\phi}}(a\mid s)
=
\frac{\exp z_a(s;\boldsymbol{\phi})}
{\sum_{a'}\exp z_{a'}(s;\boldsymbol{\phi})}.
$$

For a continuous action, the network can output parameters of a density, such as

$$
A_t
\sim
\mathcal{N}
\left(
\boldsymbol{\mu}_{\boldsymbol{\phi}}(S_t),
\boldsymbol{\Sigma}_{\boldsymbol{\phi}}(S_t)
\right).
$$

Sampling gives a stochastic policy and a mechanism for exploration. A deterministic continuous-control policy instead outputs one action and adds separate exploration noise, as in [[deterministic-policy-gradients]].

![Discrete policies output probabilities over listed actions, while continuous policies commonly parameterize an action density.](../../../assets/deep-reinforcement-learning/discrete-vs-continuous-actions.jpg)

## Value approximation as a semi-gradient update

Let $v(s;\boldsymbol{\theta})$ approximate a policy's state value. From one transition, define a stopped bootstrap target

$$
y_t
=
R_{t+1}
+
\gamma v(S_{t+1};\boldsymbol{\theta}^-),
$$

where $\boldsymbol{\theta}^-$ is held fixed while differentiating the current update. The sampled loss is

$$
L_V(\boldsymbol{\theta})
=
\frac{1}{2}
\left[
y_t-v(S_t;\boldsymbol{\theta})
\right]^2.
$$

Its gradient is not just the scalar TD error. The chain rule gives

$$
\nabla_{\boldsymbol{\theta}}L_V
=
-
\delta_t
\nabla_{\boldsymbol{\theta}}v(S_t;\boldsymbol{\theta}),
$$

with

$$
\delta_t
=
y_t-v(S_t;\boldsymbol{\theta}).
$$

A gradient step is therefore

$$
\boldsymbol{\theta}
\leftarrow
\boldsymbol{\theta}
+
\alpha\delta_t
\nabla_{\boldsymbol{\theta}}v(S_t;\boldsymbol{\theta}).
$$

It is called a **semi-gradient** update because the bootstrap target is treated as constant even though it was produced by a related learned function. Differentiating through both sides would optimize a different residual-gradient objective.

For a linear approximator

$$
v(s;\boldsymbol{\theta})
=
\boldsymbol{\theta}^\top\boldsymbol{\phi}(s),
$$

we have $\nabla_{\boldsymbol{\theta}}v=\boldsymbol{\phi}(s)$ and

$$
\boldsymbol{\theta}
\leftarrow
\boldsymbol{\theta}
+
\alpha\delta_t\boldsymbol{\phi}(S_t).
$$

A one-hot feature vector recovers the tabular TD update because only the coordinate belonging to $S_t$ changes.

## Action-value approximation

The same construction applies to Q-learning. Define

$$
y_t^Q
=
R_{t+1}
+
\gamma\max_{a'}q(S_{t+1},a';\boldsymbol{\theta}^-)
$$

and

$$
L_Q(\boldsymbol{\theta})
=
\frac{1}{2}
\left[
y_t^Q-q(S_t,A_t;\boldsymbol{\theta})
\right]^2.
$$

Then

$$
\boldsymbol{\theta}
\leftarrow
\boldsymbol{\theta}
+
\alpha\delta_t^Q
\nabla_{\boldsymbol{\theta}}
q(S_t,A_t;\boldsymbol{\theta}),
$$

where $\delta_t^Q=y_t^Q-q(S_t,A_t;\boldsymbol{\theta})$.

This sampled squared TD error should not be confused with the exact mean-squared Bellman error. Its target uses a sample transition and a stopped, learned bootstrap estimate. [[deep-q-learning|DQN]] adds replay and a lagged target network to make this coupled optimization more stable.

## Values, policies, and models

Deep RL can place function approximation in different parts of the agent:

- **value-based methods** such as DQN learn $q(s,a)$ and derive a greedy policy,
- **policy-gradient methods** learn $\pi_{\boldsymbol{\phi}}(a\mid s)$ directly,
- **actor-critic methods** learn a policy and a value estimator together,
- **model-based methods** learn transition dynamics and plan through them.

These categories can overlap. A model-based agent can train a parametric policy from imagined rollouts, and an actor-critic method can use replay to learn off-policy. The meaningful question is which objects are represented and which distribution supplies each update.