---
title: Model-predictive control
type: concept
created: 2026-07-29
updated: 2026-07-29
tags: [optimization, training, architecture]
status: mature
sources: ["src:a3a56fc9e2"]
---

# Model-predictive control

**Model-predictive control (MPC)** plans over a finite future, executes only the first planned action, observes what actually happened, and plans again. It is also called **receding-horizon control**.

Assume deterministic dynamics

$$
s_{t+1}=f(s_t,a_t)
$$

and reward $r(s_t,a_t)$. Infinite-horizon action-sequence optimization would solve

$$
\max_{a_{t:\infty}}
\sum_{k=0}^{\infty}
\gamma^k r(s_{t+k},a_{t+k}),
$$

subject to the dynamics. This is usually intractable, so MPC chooses a finite horizon $H$.

## Finite-horizon objective

A terminal value estimates reward beyond the explicit look-ahead:

$$
J_H(a_{t:t+H-1})
=
\sum_{k=0}^{H-1}
\gamma^k r(s_{t+k},a_{t+k})
+
\gamma^H v(s_{t+H}).
$$

The planner optimizes the action sequence under the model, but executes only $a_t$. At the next real state, it discards or shifts the remaining sequence and solves a new horizon problem.

![MPC plans H actions, executes the first, advances to the observed next state, and replans.|540](../../../assets/model-predictive-control/receding-horizon.png)

Replanning corrects for disturbances and model errors before they compound across the entire original plan. The terminal value reduces the short-horizon tendency to choose actions that look good before the cutoff and disastrous just after it.

## One-step look-ahead

At $H=1$,

$$
a_t
\in
\arg\max_a
\left[
r(s_t,a)
+
\gamma v(f(s_t,a))
\right].
$$

This has the same algebraic form as a greedy Bellman backup. It does not become model-free, because it still uses $f$ to predict the next state. It shows how one-step model-based look-ahead and value-based control meet: the model handles the next transition and the cached [[value-functions|value]] handles everything after it.

Larger $H$ relies on the model for more transitions. This can improve foresight when the model is accurate and amplify model error when it is not.

## Open-loop plans and closed-loop execution

A shooting planner normally optimizes one fixed sequence

$$
(a_t,a_{t+1},\ldots,a_{t+H-1})
$$

before seeing the intermediate outcomes. That candidate sequence is **open loop** inside the horizon.

The overall MPC controller is **closed loop** because only the first action is executed and the plan is recomputed from the next observation. Calling MPC simply closed loop can hide this distinction: feedback enters between horizon optimizations, while each candidate rollout may contain no feedback policy.

A richer planner can optimize a feedback law inside the horizon, but this is more expensive than optimizing an open-loop action sequence.

## Stochastic dynamics

Under stochastic dynamics

$$
S_{t+1}\sim p(\cdot\mid S_t,A_t),
$$

one action sequence induces a distribution over trajectories. The planning objective becomes

$$
\max_{a_{t:t+H-1}}
\mathbb{E}[J_H(a_{t:t+H-1})].
$$

**Trajectory sampling** approximates this expectation. For each candidate sequence, sample $M$ model rollouts and average their returns:

$$
\widehat J_H
=
\frac{1}{M}
\sum_{i=1}^M
J_H^{(i)}.
$$

![Several stochastic rollouts estimate the return distribution of each candidate action sequence.|560](../../../assets/model-predictive-control/trajectory-sampling.jpg)

A risk-neutral planner uses the mean. A safety- or risk-sensitive planner may instead penalize variance, optimize a lower quantile, or reject candidates with excessive constraint-violation probability.

## Optimizing the action sequence

If the learned transition can be reparameterized,

$$
S_{k+1}
=
g_{\boldsymbol{\theta}}(S_k,A_k,\boldsymbol{\epsilon}_k),
\qquad
\boldsymbol{\epsilon}_k\sim p(\boldsymbol{\epsilon}),
$$

and both dynamics and reward are differentiable, gradients can flow through the unrolled model to the actions. This is the same pathwise idea used in [[deterministic-policy-gradients#stochastic-pathwise-gradients|stochastic value gradients]].

Reparameterization is not required for MPC. Sampling optimizers can evaluate action sequences without differentiating the model. The cross-entropy method, random shooting, and model-predictive path integral control are examples of this broader route.

## Distilling a planner into a policy

Replanning can be computationally expensive. A parametric policy $\mu_{\boldsymbol{\phi}}(s)$ can imitate the planner's selected actions or optimize a model-unrolled objective:

$$
\max_{\boldsymbol{\phi}}
\mathbb{E}
\left[
\sum_{k=0}^{H-1}
\gamma^k
r(S_k,\mu_{\boldsymbol{\phi}}(S_k))
+
\gamma^H v(S_H)
\right].
$$

The policy provides fast closed-loop actions at deployment. It can also serve as a proposal distribution that makes future MPC searches faster. This connects [[model-based-reinforcement-learning]] with actor-critic and deterministic policy-gradient methods rather than placing them in mutually exclusive categories.