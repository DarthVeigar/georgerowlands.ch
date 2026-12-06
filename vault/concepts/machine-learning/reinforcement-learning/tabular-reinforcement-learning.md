---
title: Tabular reinforcement learning
type: concept
created: 2026-07-29
updated: 2026-07-29
tags: [training, optimization, probability]
status: mature
sources: ["src:0955975b93"]
---

# Tabular reinforcement learning

Planning assumes that the [[markov-decision-processes|MDP]] model is known. **Tabular reinforcement learning** instead estimates a model, [[value-functions|value function]], or policy from experience while storing one entry per finite state or state-action pair.

The representation is what makes the method tabular. A state-value table needs $O(|\mathcal{S}|)$ entries, an action-value table needs $O(|\mathcal{S}||\mathcal{A}|)$, and a dense transition model can need $O(|\mathcal{S}|^2|\mathcal{A}|)$.

## Learning a tabular model

Given transitions $(s,a,r,s')$, a model-based learner counts

$$
N(s,a,s')
=
\text{number of observed }s\xrightarrow{a}s'
$$

and

$$
N(s,a)=\sum_{s'}N(s,a,s').
$$

For $N(s,a)>0$, the maximum-likelihood transition estimate is

$$
\hat p(s'\mid s,a)
=
\frac{N(s,a,s')}{N(s,a)}.
$$

The expected immediate reward is estimated by the sample mean

$$
\hat r(s,a)
=
\frac{1}{N(s,a)}
\sum_{i=1}^{N(s,a)}r_i.
$$

These are ordinary [[maximum-likelihood-estimation|maximum-likelihood]] or sample-mean estimates. Conditional on the observed number of visits, the transition frequency is unbiased for the categorical probability, and the reward mean is unbiased when the recorded rewards have the target conditional distribution. Neither estimate exists for an unvisited pair.

Once the model is estimated, [[dynamic-programming|policy iteration or value iteration]] can plan in it. Any behavior policy can contribute transition data because the environment dynamics do not depend on which policy generated a visited $(s,a)$ pair. Coverage remains essential: an off-policy dataset cannot reveal the consequence of an action it never contains.

## Monte Carlo policy evaluation

For a fixed policy $\pi$,

$$
v_\pi(s)
=
\mathbb{E}_\pi[G_t\mid S_t=s].
$$

A **Monte Carlo (MC)** estimator replaces this expectation with complete sampled returns:

$$
\hat v(s)
=
\frac{1}{N(s)}
\sum_{i=1}^{N(s)}G^{(i)}(s).
$$

As visits grow, the [[law-of-large-numbers|law of large numbers]] drives the sample average toward the value under the data-generating policy. The target is an actual return, so no learned estimate is used inside it. This avoids bootstrap bias but can have high variance when episodes are long or stochastic.

- **First-visit MC** uses only the return following the first occurrence of $s$ in each episode,
- **every-visit MC** uses the return following every occurrence of $s$.

Both variants are consistent under their standard episodic assumptions. Every-visit updates use more within-episode observations, but those observations can be correlated.

The sample mean can be maintained without storing all earlier returns. If the $n$th observed return is $G_n$, then

$$
\begin{aligned}
\hat v_n(s)
&=\frac{1}{n}\sum_{i=1}^nG_i \\
&=\hat v_{n-1}(s)
+\frac{1}{n}\left[G_n-\hat v_{n-1}(s)\right].
\end{aligned}
$$

A constant step size $\alpha$ gives

$$
\hat v(s)
\leftarrow
\hat v(s)+\alpha[G_t-\hat v(s)].
$$

This update is incremental in memory and computation, but an episodic Monte Carlo method must still wait until the relevant future return is observed. Replacing $1/n$ by constant $\alpha$ no longer computes the unbiased sample mean. It exponentially emphasizes recent returns, which is useful when the target changes.

## Temporal-difference learning

**Temporal-difference learning**, specifically TD(0), updates after one transition by bootstrapping from the current next-state estimate:

$$
\hat v(S_t)
\leftarrow
\hat v(S_t)
+
\alpha\delta_t,
$$

where the **TD error** is

$$
\delta_t
=
R_{t+1}
+
\gamma\hat v(S_{t+1})
-
\hat v(S_t).
$$

The bracketed quantity

$$
Y_t=R_{t+1}+\gamma\hat v(S_{t+1})
$$

is the **TD target**. It combines one real reward with one learned prediction. The agent therefore updates before the episode ends and can apply TD learning to continuing tasks.

The TD error measures how surprising the transition was relative to the current prediction. Positive error says the observed reward and continuation were better than expected. Negative error says they were worse.

Monte Carlo and TD expose a [[bias-variance-tradeoff|bias-variance trade-off]]:

- a full return uses no bootstrap and often has high variance,
- a one-step target has lower variance but inherits error from $\hat v(S_{t+1})$.

The learning rate controls update size, but it does not remove the bias caused by an inaccurate bootstrap value. Multi-step returns and the $\lambda$ parameter in [[actor-critic#generalized-advantage-estimation|GAE or TD($\lambda$)]] control how far an estimator moves between one-step bootstrapping and Monte Carlo returns.

## SARSA

State values evaluate a policy but do not directly identify an action when the model is unknown. **SARSA**, named for State-Action-Reward-State-Action, learns an action-value function on-policy:

$$
\begin{aligned}
\delta_t^{\mathrm{SARSA}}
&=
R_{t+1}
+
\gamma\hat q(S_{t+1},A_{t+1})
-
\hat q(S_t,A_t),\\
\hat q(S_t,A_t)
&\leftarrow
\hat q(S_t,A_t)
+
\alpha\delta_t^{\mathrm{SARSA}}.
\end{aligned}
$$

The next action is sampled from the current behavior policy,

$$
A_{t+1}\sim\pi(\cdot\mid S_{t+1}),
$$

which is why the update evaluates the policy actually being followed. It is a sampled version of the action-value [[bellman-equations|Bellman expectation equation]]:

$$
q_\pi(s,a)
=
\mathbb{E}_\pi
\left[
R_{t+1}+\gamma q_\pi(S_{t+1},A_{t+1})
\mid S_t=s,A_t=a
\right].
$$

Control alternates this evaluation update with an exploratory policy, often epsilon-greedy with respect to $\hat q$. Under finite-MDP, visitation, and learning-rate conditions, a GLIE version can converge to an optimal policy. Being on-policy does not itself make SARSA suboptimal.

## Expected SARSA

**Expected SARSA** replaces the sampled next action value by its conditional expectation:

$$
\begin{aligned}
\delta_t^{\mathrm{Exp}}
=
R_{t+1}
+
\gamma
\sum_{a'}\pi(a'\mid S_{t+1})
\hat q(S_{t+1},a')
-
\hat q(S_t,A_t).
\end{aligned}
$$

This removes variance from sampling $A_{t+1}$ while retaining transition and reward randomness. Expected SARSA is not inherently off-policy. It is on-policy when the expectation uses the behavior policy and can be used off-policy when it evaluates a distinct target policy with suitable assumptions.

## Q-learning

**Q-learning** targets the optimal action-value function directly:

$$
\begin{aligned}
\delta_t^Q
&=
R_{t+1}
+
\gamma\max_{a'}\hat q(S_{t+1},a')
-
\hat q(S_t,A_t),\\
\hat q(S_t,A_t)
&\leftarrow
\hat q(S_t,A_t)
+
\alpha\delta_t^Q.
\end{aligned}
$$

This is a sampled Bellman optimality backup:

$$
q_*(s,a)
=
\mathbb{E}
\left[
R_{t+1}+\gamma\max_{a'}q_*(S_{t+1},a')
\mid S_t=s,A_t=a
\right].
$$

The behavior policy selects $A_t$, but the target assumes a greedy next action. Q-learning is therefore off-policy. This separation permits exploratory behavior while learning greedy values, but it does not create exploration automatically. The behavior policy must still visit every state-action pair needed by the convergence argument.

Once $\hat q$ is accurate, a greedy policy is

$$
\pi(s)\in\arg\max_a\hat q(s,a).
$$

The table requires $O(|\mathcal{S}||\mathcal{A}|)$ memory. A naive update evaluates all $m=|\mathcal{A}|$ next actions, giving $O(m)$ time per transition and $O(Tm)$ across $T$ transitions.

## Optimistic Q initialization

If rewards are bounded above by $R_{\max}\ge0$, then

$$
q_*(s,a)
\le
\frac{R_{\max}}{1-\gamma}.
$$

Initializing

$$
\hat q_0(s,a)=Q_{\max}
\ge
\frac{R_{\max}}{1-\gamma}
$$

makes unvisited actions look unusually good. Real targets usually decrease visited values, so a greedy agent is drawn toward actions whose optimistic estimates have not yet been corrected.

This is an [[exploration|optimistic exploration]] heuristic, not a universal coverage guarantee. It works poorly when optimistic values are erased by resets, when function approximation generalizes updates into unvisited regions, or when reaching a novel state requires a coordinated sequence of actions rather than one locally unfamiliar action.