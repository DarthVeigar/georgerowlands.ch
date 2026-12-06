---
title: Proximal policy optimization
type: concept
created: 2026-07-29
updated: 2026-07-29
tags: [training, optimization, probability]
status: mature
sources: ["src:a3a56fc9e2"]
---

# Proximal policy optimization

**Proximal policy optimization (PPO)** reuses a recent on-policy batch for several first-order minibatch updates while discouraging each update from changing sampled action probabilities too aggressively. It retains the local-surrogate idea of [[trust-region-policy-optimization|TRPO]] without solving a second-order constrained problem.

PPO remains an on-policy method. The batch comes from a frozen old policy and is used for a limited number of epochs. Importance ratios make that short reuse possible, but do not turn an arbitrarily old replay buffer into valid on-policy data.

## Probability ratios

For a sampled pair $(S_t,A_t)$, define

$$
r_t(\boldsymbol{\phi})
=
\frac{\pi_{\boldsymbol{\phi}}(A_t\mid S_t)}
{\pi_{\mathrm{old}}(A_t\mid S_t)}.
$$

Initially $r_t=1$. A ratio greater than one means the new policy makes the sampled action more likely. A ratio below one means it makes that action less likely.

The unclipped surrogate is

$$
r_t(\boldsymbol{\phi})\widehat A_t,
$$

where $\widehat A_t$ is usually computed with [[actor-critic#generalized-advantage-estimation|GAE]]. Positive advantage asks to increase the sampled action's probability. Negative advantage asks to decrease it.

## The clipped surrogate

PPO's clipped objective is

$$
J_{\mathrm{clip}}(\boldsymbol{\phi})
=
\mathbb{E}_t
\left[
\min
\left(
r_t(\boldsymbol{\phi})\widehat A_t,
\operatorname{clip}
(r_t(\boldsymbol{\phi}),1-\varepsilon,1+\varepsilon)
\widehat A_t
\right)
\right].
$$

The minimum is easier to understand by separating the sign of the advantage.

When $\widehat A_t>0$,

$$
\min(r_t\widehat A_t,
\operatorname{clip}(r_t)\widehat A_t)
=
\widehat A_t\min(r_t,1+\varepsilon).
$$

Increasing the probability helps until $r_t=1+\varepsilon$. Beyond that point, this sample supplies no further incentive to increase it.

When $\widehat A_t<0$, multiplication reverses the ordering:

$$
\min(r_t\widehat A_t,
\operatorname{clip}(r_t)\widehat A_t)
=
\widehat A_t\max(r_t,1-\varepsilon).
$$

Decreasing the bad action's probability helps until $r_t=1-\varepsilon$. Beyond that point, this sample supplies no further incentive to decrease it.

The objective keeps the pessimistic of the unclipped and clipped improvements. It does not ignore every ratio outside the interval:

- if a good action becomes much less likely, $r_t<1-\varepsilon$, its low unclipped objective remains active,
- if a bad action becomes much more likely, $r_t>1+\varepsilon$, its harmful unclipped objective remains active.

![For positive advantages PPO flattens the gain above the upper ratio, and for negative advantages it flattens the gain below the lower ratio.|520](../../../assets/proximal-policy-optimization/clipped-objective.webp)

## Clipping is not a hard trust region

The interval $[1-\varepsilon,1+\varepsilon]$ is not a constraint requiring every probability ratio to remain inside it. Ratios can leave the interval because parameters are shared across states and samples, and because the objective becomes flat only in the direction that would improve the surrogate too much.

PPO therefore creates a trust-region-like effect rather than enforcing the expected [[kullback-leibler-divergence|KL]] constraint used by TRPO. Implementations often monitor approximate KL and stop an epoch early if the policy moves too far.

## Actor and critic updates

The policy maximizes $J_{\mathrm{clip}}$. Equivalently, an optimizer minimizes

$$
L_\pi(\boldsymbol{\phi})
=-J_{\mathrm{clip}}(\boldsymbol{\phi}).
$$

The critic regresses toward a stopped return target $\widehat V_t$, often $V(S_t)+\widehat A_t^{\mathrm{GAE}}$:

$$
L_V(\boldsymbol{\theta})
=
\mathbb{E}_t
\left[
\left(
v(S_t;\boldsymbol{\theta})-\widehat V_t
\right)^2
\right].
$$

An entropy bonus is sometimes added to the actor objective, linking PPO to [[maximum-entropy-reinforcement-learning]]. Advantage normalization, value clipping, gradient clipping, and early stopping are common implementation choices, but they are separate from the defining clipped surrogate.

## Training cycle

```text ppo.txt
repeat for each iteration:
    collect trajectories with pi_old
    store old log probabilities
    compute stopped GAE advantages and value targets

    repeat for several shuffled minibatch epochs:
        ratio = exp(log pi_phi(a | s) - log pi_old(a | s))
        maximize mean(min(ratio * A, clip(ratio) * A))
        fit the critic to the stopped value targets

    set pi_old to the updated policy
```

The old log probabilities must remain frozen during all minibatch epochs. Recomputing them after each update would reset the ratios toward one and remove the meaning of the clip.

PPO is also used as the policy optimizer in some [[preference-learning#rlhf|reinforcement learning from human feedback]] pipelines. That application changes the environment, reward, and action sequence, but not the core ratio-and-advantage mechanism described here.