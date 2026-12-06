---
title: Model-based reinforcement learning
type: concept
created: 2026-07-29
updated: 2026-07-29
tags: [training, optimization, probability]
status: mature
sources: ["src:a3a56fc9e2"]
---

# Model-based reinforcement learning

**Model-based reinforcement learning (MBRL)** learns or uses a model of the environment, then reasons through that model to choose actions or improve a policy. Instead of learning only values or behavior, it represents how states and rewards change:

$$
p_{\boldsymbol{\theta}}(s',r\mid s,a).
$$

A learned model is also called a **world model**. Once available, the agent can simulate candidate futures, apply [[dynamic-programming|planning]], generate training targets, or use [[model-predictive-control|model-predictive control]].

![Model-based RL alternates real experience, dynamics learning, simulated planning, and action.](../../../assets/model-based-reinforcement-learning/learn-and-plan.jpg)

## Why learn a model

Real interaction can be slow, expensive, or dangerous. A model allows each real transition to support many simulated comparisons. It can:

- improve sample efficiency by reusing a learned account of the dynamics,
- predict consequences before executing an action,
- expose epistemic uncertainty that can guide [[exploration]],
- support explicit look-ahead and counterfactual planning.

Simulating "unlimited" imagined data does not create unlimited information. Every imagined transition comes from the same fitted model. If that model is wrong, more simulated rollouts can reinforce rather than correct its error. Only additional evidence or stronger assumptions reduce that epistemic gap.

Prediction is also not a safety guarantee. Safe use requires uncertainty bounds or robust constraints that remain valid in the states the planner considers.

## Learning dynamics

A replay dataset contains transitions

$$
\mathcal{D}
=
\{(s_i,a_i,r_i,s_i')\}_{i=1}^N.
$$

A deterministic model can regress to a next-state prediction

$$
\hat s'
=f_{\boldsymbol{\theta}}(s,a).
$$

A probabilistic model represents stochastic dynamics. For a vector state, one common choice is

$$
p_{\boldsymbol{\theta}}(s'\mid s,a)
=
\mathcal{N}
\left(
s';
\boldsymbol{\mu}_{\boldsymbol{\theta}}(s,a),
\boldsymbol{\Sigma}_{\boldsymbol{\theta}}(s,a)
\right).
$$

Training minimizes negative log-likelihood

$$
L_{\mathrm{NLL}}(\boldsymbol{\theta})
=
-
\frac{1}{N}
\sum_{i=1}^N
\log p_{\boldsymbol{\theta}}(s_i'\mid s_i,a_i).
$$

The reward can be known from the task or learned with a second predictor. A model that forecasts states accurately under the dataset distribution may still be poor for control if its small errors compound along planned trajectories.

## Aleatoric and epistemic uncertainty

The distinction from [[predictive-uncertainty]] is central:

- **aleatoric uncertainty** is irreducible transition randomness, represented here by an output covariance,
- **epistemic uncertainty** reflects missing knowledge about the dynamics and should shrink with informative data.

One neural network trained by maximum likelihood gives one parameter estimate. Its output variance can model aleatoric noise, but does not automatically represent epistemic uncertainty about the network parameters.

This matters because a planner actively searches for high predicted return. It can discover states where the model is confidently wrong and exploit the error, for example a learned simulator that incorrectly allows a robot to pass through a wall. This is **model exploitation**.

## Probabilistic ensembles

A practical approximation trains several probabilistic dynamics networks, often on bootstrapped or differently shuffled datasets. For one $(s,a)$:

- variation within a member's output density represents aleatoric uncertainty,
- disagreement between member means is used as a heuristic for epistemic uncertainty.

The ensemble is not automatically a calibrated Bayesian posterior. Its disagreement can understate uncertainty when all members share the same architecture, data gaps, and inductive bias. The connection to [[bayesian-neural-networks]] is therefore approximate rather than an identity.

## PETS

**Probabilistic ensembles with trajectory sampling (PETS)** combines an ensemble dynamics model with particle-based planning. Candidate action sequences are evaluated by propagating several particles through sampled model predictions.

![PETS propagates trajectory particles through probabilistic ensemble members to retain both transition noise and model disagreement.|560](../../../assets/model-based-reinforcement-learning/pets.png)

Two model-sampling choices express different assumptions:

- keep one sampled model member fixed along a particle's whole horizon, preserving temporal correlation in that model hypothesis,
- resample a model member at each transition, mixing model uncertainty more aggressively.

The original PETS terminology distinguishes these trajectory-sampling variants. Saying only "sample one bootstrap head" hides this choice.

PETS commonly optimizes open-loop action sequences with a sampling optimizer such as the cross-entropy method, executes the first action, observes the true next state, and replans. The repeated feedback belongs to MPC, while the ensemble supplies uncertainty-aware imagined rollouts.

## Model-based and model-free connections

The boundary is not rigid. A model-based agent can:

- plan directly at decision time,
- train a value function on imagined transitions,
- distill planner choices into a parametric policy,
- use a terminal value estimate after a short model rollout.

The last construction limits compounding model error by trusting the model for only a few steps, then trusting a cached value. Conversely, a model-free critic can serve as the terminal value inside a model-based planner. The useful distinction is which portion of the update explicitly predicts future states.