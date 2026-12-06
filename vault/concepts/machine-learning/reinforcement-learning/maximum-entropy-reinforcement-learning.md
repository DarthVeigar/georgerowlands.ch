---
title: Maximum-entropy reinforcement learning
type: concept
created: 2026-07-29
updated: 2026-07-29
tags: [training, optimization, probability]
status: draft
sources: ["src:a3a56fc9e2"]
---

# Maximum-entropy reinforcement learning

Ordinary reinforcement learning rewards successful behavior. **Maximum-entropy reinforcement learning** additionally rewards a policy for remaining stochastic, so the agent seeks high return without collapsing prematurely to one action wherever several behaviors remain plausible.

A finite-horizon objective is

$$
J(\pi)
=
\mathbb{E}_\pi
\left[
\sum_{t=0}^{T-1}
\gamma^t
\left(
R_{t+1}
+
\alpha H(\pi(\cdot\mid S_t))
\right)
\right],
$$

where $\alpha\ge0$ is the temperature and [[entropy|policy entropy]] is

$$
H(\pi(\cdot\mid s))
=
-
\mathbb{E}_{A\sim\pi(\cdot\mid s)}
[\log\pi(A\mid s)].
$$

At $\alpha=0$, the objective reduces to expected discounted reward. Larger $\alpha$ assigns more value to diffuse action distributions.

![Low-entropy distributions concentrate mass, while high-entropy distributions spread it more evenly.|460](../../../assets/maximum-entropy-reinforcement-learning/policy-entropy.jpg)

## Why entropy favors spread-out policies

For $m$ discrete actions, let $u(a)=1/m$ be uniform. Then

$$
\begin{aligned}
D_{\mathrm{KL}}(\pi\mathbin{\|}u)
&=
\sum_a\pi(a\mid s)
\log\frac{\pi(a\mid s)}{1/m} \\
&=
\sum_a\pi(a\mid s)\log\pi(a\mid s)
+
\log m \\
&=
\log m-H(\pi(\cdot\mid s)).
\end{aligned}
$$

Therefore

$$
H(\pi(\cdot\mid s))
=
\log m
-
D_{\mathrm{KL}}(\pi\mathbin{\|}u).
$$

Maximizing entropy is equivalent to reducing [[kullback-leibler-divergence|KL divergence]] to the uniform action distribution when no reward term is present. The reward term competes with this pull. A clearly superior action can still dominate when its return advantage outweighs the entropy gain from spreading probability.

## Entropy bonuses in actor objectives

A [[proximal-policy-optimization|PPO]] actor can maximize

$$
J_{\mathrm{actor}}(\boldsymbol{\phi})
=
J_{\mathrm{clip}}(\boldsymbol{\phi})
+
\alpha
\mathbb{E}_t
\left[
H(\pi_{\boldsymbol{\phi}}(\cdot\mid S_t))
\right].
$$

If the implementation minimizes a loss, the sign reverses:

$$
L_{\mathrm{actor}}
=
-J_{\mathrm{clip}}
-
\alpha\mathbb{E}_t[H].
$$

The entropy definition already contains a negative log probability. There is no additional sign mystery: entropy is added to an objective being maximized and subtracted from a loss being minimized.

## What the entropy bonus does not guarantee

High action entropy creates local behavioral diversity. It does not guarantee useful [[exploration]] of the state space. A policy can randomize among actions in one familiar region and never discover the coordinated action sequence needed to reach a distant region.

The entropy term also changes the optimization problem. Its solution is generally a soft stochastic optimum rather than the deterministic reward-maximizing optimum. Temperature therefore expresses a deliberate preference, not merely a temporary numerical stabilizer, unless it is annealed toward zero.

Soft actor-critic is a prominent off-policy actor-critic algorithm built on this maximum-entropy objective.