---
title: Deterministic policy gradients
type: concept
created: 2026-07-29
updated: 2026-07-29
tags: [training, optimization, architecture]
status: mature
sources: ["src:a3a56fc9e2"]
---

# Deterministic policy gradients

A discrete Q-network can evaluate every action and take a maximum. In a continuous action space, that maximum is itself a difficult optimization problem. **Deterministic policy-gradient** methods learn an actor $\mu_{\boldsymbol{\phi}}(s)$ that directly proposes the action maximizing a critic.

The policy is deterministic, but training behavior need not be. An exploratory behavior policy can add noise while the learned target policy remains $\mu_{\boldsymbol{\phi}}$.

## Deterministic actor gradient

Let $q(s,a;\boldsymbol{\theta})$ be a differentiable action-value critic. The actor objective over a state distribution $d$ is

$$
J(\boldsymbol{\phi})
=
\mathbb{E}_{S\sim d}
\left[
q(S,\mu_{\boldsymbol{\phi}}(S);\boldsymbol{\theta})
\right].
$$

The chain rule passes through the critic's action input:

$$
\nabla_{\boldsymbol{\phi}}J
=
\mathbb{E}_{S\sim d}
\left[
\left.
\nabla_aq(S,a;\boldsymbol{\theta})
\right|_{a=\mu_{\boldsymbol{\phi}}(S)}
\nabla_{\boldsymbol{\phi}}
\mu_{\boldsymbol{\phi}}(S)
\right].
$$

The critic says which local change in action raises value. The actor Jacobian says how to change its parameters to produce that action change.

An equivalent actor loss is

$$
L_\mu(\boldsymbol{\phi})
=
-
\mathbb{E}_{S\sim d}
\left[
q(S,\mu_{\boldsymbol{\phi}}(S);\boldsymbol{\theta})
\right].
$$

## Deep deterministic policy gradient

**Deep deterministic policy gradient (DDPG)** combines this actor with the replay and target-network machinery of [[deep-q-learning]]. It has:

- online actor $\mu(\cdot;\boldsymbol{\phi})$,
- online critic $q(\cdot,\cdot;\boldsymbol{\theta})$,
- target actor $\mu(\cdot;\boldsymbol{\phi}^-)$,
- target critic $q(\cdot,\cdot;\boldsymbol{\theta}^-)$,
- replay buffer $\mathcal{D}$.

For replay transition $(s,a,r,s',d)$, the stopped critic target is

$$
y
=
r
+
\gamma(1-d)
q
\left(
s',
\mu(s';\boldsymbol{\phi}^-);
\boldsymbol{\theta}^-
\right).
$$

Both networks in the bootstrap target are lagged. Using the online actor inside an otherwise lagged target, as in

$$
q(s',\mu(s';\boldsymbol{\phi});\boldsymbol{\theta}^-),
$$

would make the target move immediately with every actor update and is not the standard DDPG target.

The critic minimizes

$$
L_Q(\boldsymbol{\theta})
=
\mathbb{E}_{\mathcal{D}}
\left[
\left(
y-q(s,a;\boldsymbol{\theta})
\right)^2
\right],
$$

and the actor minimizes

$$
L_\mu(\boldsymbol{\phi})
=
-
\mathbb{E}_{S\sim\mathcal{D}}
\left[
q(S,\mu(S;\boldsymbol{\phi});\boldsymbol{\theta})
\right].
$$

DDPG is off-policy because its deterministic target actor learns from states and transitions stored under noisy, older behavior policies.

## Exploration noise

A deterministic actor would repeat one action in each state. During collection, DDPG uses

$$
A_t
=
\mu(S_t;\boldsymbol{\phi})
+\boldsymbol{\epsilon}_t,
$$

with noise such as

$$
\boldsymbol{\epsilon}_t
\sim
\mathcal{N}(\mathbf{0},\sigma^2\mathbf{I}).
$$

This explores a local neighborhood in action space. It can still struggle when useful exploration requires temporally coherent or state-directed action sequences, which is why the choice of [[exploration]] process matters.

## Twin delayed DDPG

**Twin delayed DDPG (TD3)** addresses several DDPG failure modes:

- two critics estimate the target and the smaller target value is used, reducing overestimation,
- the actor and target networks update less often than the critics,
- clipped noise is added to the target action, smoothing narrow critic peaks.

With target critics $q_1^-$ and $q_2^-$, a schematic target is

$$
y
=
r
+
\gamma(1-d)
\min_{i\in\{1,2\}}
q_i^-
\left(
s',
\mu^-(s')+\operatorname{clip}(\boldsymbol{\epsilon})
\right).
$$

The minimum does not make the critic exact. It deliberately trades some downward bias for less destructive positive maximization bias.

## Stochastic pathwise gradients

A stochastic policy can retain the low-variance chain-rule idea through reparameterization:

$$
A
=
g_{\boldsymbol{\phi}}(S,\boldsymbol{\epsilon}),
\qquad
\boldsymbol{\epsilon}\sim p(\boldsymbol{\epsilon}).
$$

For a Gaussian policy,

$$
A
=
\boldsymbol{\mu}_{\boldsymbol{\phi}}(S)
+
\boldsymbol{\sigma}_{\boldsymbol{\phi}}(S)
\odot\boldsymbol{\epsilon},
\qquad
\boldsymbol{\epsilon}\sim\mathcal{N}(\mathbf{0},\mathbf{I}).
$$

The resulting pathwise gradient is

$$
\nabla_{\boldsymbol{\phi}}J
=
\mathbb{E}
\left[
\left.
\nabla_aq(S,a)
\right|_{a=g_{\boldsymbol{\phi}}(S,\boldsymbol{\epsilon})}
\nabla_{\boldsymbol{\phi}}
g_{\boldsymbol{\phi}}(S,\boldsymbol{\epsilon})
\right].
$$

This is the core intuition behind stochastic value-gradient methods: randomness is represented by parameter-independent noise, so gradients flow through the sampled action instead of using the high-variance score-function estimator. Specific SVG algorithms differ in whether they also differentiate through learned dynamics and how they correct off-policy data. When the policy variance collapses to zero, the action path approaches the deterministic policy-gradient case.