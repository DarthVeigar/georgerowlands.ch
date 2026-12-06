---
title: Deep Q-learning
type: concept
created: 2026-07-29
updated: 2026-07-29
tags: [training, optimization, architecture]
status: mature
sources: ["src:a3a56fc9e2"]
---

# Deep Q-learning

**Deep Q-learning** replaces the action-value table in [[tabular-reinforcement-learning#q-learning|Q-learning]] with a neural network. A **deep Q-network (DQN)** receives a state, such as stacked game frames, and outputs one estimated value for each discrete action.

For transition $(s,a,r,s')$, the one-step target is

$$
y
=
r+\gamma(1-d)
\max_{a'}q(s',a';\boldsymbol{\theta}^-),
$$

where $d=1$ marks a terminal transition and $\boldsymbol{\theta}^-$ denotes target-network parameters. The online parameters $\boldsymbol{\theta}$ minimize

$$
L_{\mathrm{DQN}}(\boldsymbol{\theta})
=
\frac{1}{2}
\left[
y-q(s,a;\boldsymbol{\theta})
\right]^2.
$$

Holding $y$ fixed gives the [[deep-reinforcement-learning#action-value-approximation|semi-gradient]]

$$
\nabla_{\boldsymbol{\theta}}L_{\mathrm{DQN}}
=
-
\left[
y-q(s,a;\boldsymbol{\theta})
\right]
\nabla_{\boldsymbol{\theta}}q(s,a;\boldsymbol{\theta}).
$$

DQN made this construction work on high-dimensional Atari observations by combining a convolutional value network with two stabilizing mechanisms.

## Why naive neural Q-learning is unstable

Three moving parts interact:

- **bootstrapping** makes the target depend on a learned value,
- **off-policy learning** allows the behavior distribution to differ from the greedy target policy,
- **function approximation** lets one parameter update change values for many state-action pairs.

Consecutive environment transitions are also strongly correlated. A robot's next camera frame usually resembles its current frame, so ordinary sequential minibatches are far from the shuffled data used by standard supervised learning.

When the same network both predicts $q(s,a)$ and immediately changes the target $r+\gamma\max q(s',a')$, it chases a target that moves with every update. Replay buffers and target networks slow these feedback loops.

## Experience replay

An **experience replay buffer** $\mathcal{D}$ stores transitions

$$
(s_t,a_t,r_{t+1},s_{t+1},d_t).
$$

Training samples random minibatches from $\mathcal{D}$ rather than updating only on the newest transition. Replay:

- breaks much of the short-range temporal correlation,
- reuses each environment interaction for several updates,
- mixes experience from older behavior policies.

That last point makes replay naturally off-policy. It improves sample reuse, but an old buffer can also differ substantially from the state distribution of the current policy.

![DQN separates environment interaction, replay storage, minibatch learning, and the lagged target network.](../../../assets/deep-q-learning/architecture.png)

![Experience replay samples past transitions in shuffled minibatches instead of learning only from adjacent frames.](../../../assets/deep-q-learning/experience-replay.jpg)

## Target networks

The **online network** $q(\cdot,\cdot;\boldsymbol{\theta})$ is optimized every gradient step. The **target network** $q(\cdot,\cdot;\boldsymbol{\theta}^-)$ supplies the bootstrap value.

A hard target update periodically copies

$$
\boldsymbol{\theta}^-
\leftarrow
\boldsymbol{\theta}.
$$

A soft update instead uses

$$
\boldsymbol{\theta}^-
\leftarrow
(1-\rho)\boldsymbol{\theta}^-
+
\rho\boldsymbol{\theta},
$$

with small $\rho$. The update schedule is independent of whether the replay buffer has just become large enough to train. Its purpose is to make targets change more slowly than online predictions.

## Maximization bias

Suppose the next-action estimates contain noise:

$$
\hat q(s',a)=q(s',a)+\epsilon_a.
$$

Even if every $\epsilon_a$ has mean zero, selecting the maximum tends to select an action with a positive noise realization:

$$
\mathbb{E}
\left[
\max_a\hat q(s',a)
\right]
\ge
\max_a q(s',a).
$$

DQN uses the same target-network estimates to select and evaluate the maximum, so this selection effect can systematically overestimate action values.

## Double DQN

**Double DQN (DDQN)** separates action selection from evaluation. The online network selects

$$
a^*
=
\arg\max_{a'}q(s',a';\boldsymbol{\theta}),
$$

while the target network evaluates that selected action:

$$
y^{\mathrm{DDQN}}
=
r
+
\gamma(1-d)
q(s',a^*;\boldsymbol{\theta}^-).
$$

The corresponding loss is

$$
L_{\mathrm{DDQN}}(\boldsymbol{\theta})
=
\frac{1}{2}
\left[
y^{\mathrm{DDQN}}-q(s,a;\boldsymbol{\theta})
\right]^2.
$$

The online and target networks can make different estimation errors, so the positive error that wins the online argmax is not automatically reused as its evaluation. This reduces maximization bias, though it does not guarantee unbiased values.

![DQN selects and evaluates the target maximum with one network, while Double DQN assigns those roles to different networks.](../../../assets/deep-q-learning/double-dqn.png)

DQN and DDQN assume that maximizing over the action set is practical, which is why they fit discrete actions. In a continuous action space, a separate actor can learn which action maximizes the critic, leading to [[deterministic-policy-gradients|DDPG-style methods]].