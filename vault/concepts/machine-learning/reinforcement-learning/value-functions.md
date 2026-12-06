---
title: Value functions
type: concept
created: 2026-07-29
updated: 2026-07-29
tags: [training, probability, theory]
status: mature
sources: ["src:807020ebbe"]
---

# Value functions

A reward evaluates one transition. A **value function** compresses the entire uncertain future into one expected return, giving an agent a map of which states and decisions are promising in a [[markov-decision-processes|Markov decision process]].

This distinction matters whenever immediate and delayed consequences disagree. Eating a cookie can give positive reward now and contribute to worse health later. Exercising can feel costly now and improve future outcomes. Value asks about the complete discounted future, not only the next reward.

## State values

The **state-value function** under policy $\pi$ is

$$
v_\pi(s)
=
\mathbb{E}_\pi[G_t\mid S_t=s].
$$

For an infinite-horizon discounted problem,

$$
v_\pi(s)
=
\mathbb{E}_\pi
\left[
\sum_{k=0}^{\infty}\gamma^kR_{t+k+1}
\,
\middle|
\,
S_t=s
\right].
$$

The subscript is essential. A state is not valuable on its own. Its value depends on what the policy will do from that state onward. A strong chess policy and a beginner can assign very different values to the same board position because they have different chances of converting it into a win.

In a stationary MDP with a stationary policy, the function does not depend explicitly on $t$. Finite-horizon problems may instead require a time-indexed value $v_{\pi,t}(s)$ because ten remaining moves and one remaining move define different futures.

## Action values

The state value says how good it is to arrive in $s$ and then behave according to $\pi$. It does not separate the available actions. The **action-value function**, or **Q-function**, fixes the current action before returning to the policy:

$$
q_\pi(s,a)
=
\mathbb{E}_\pi[G_t\mid S_t=s,A_t=a].
$$

Thus:

- $v_\pi(s)$ evaluates being in $s$ and following $\pi$ immediately,
- $q_\pi(s,a)$ evaluates taking $a$ once in $s$, then following $\pi$ afterward.

The chosen action can disagree with the policy's usual choice. This is exactly why $q_\pi$ is useful for policy improvement: it asks what would happen if the agent deviated now.

## From action values to state values

The policy induces a distribution over the first action, so the state value is the policy-weighted average of action values:

$$
v_\pi(s)
=
\sum_{a\in\mathcal{A}(s)}
\pi(a\mid s)q_\pi(s,a).
$$

For a deterministic policy, all probability lies on $a=\pi(s)$ and the sum collapses:

$$
v_\pi(s)=q_\pi(s,\pi(s)).
$$

This makes the interpretation concrete. The value of a state is the average value of the actions the policy will actually take there.

## From state values to action values

An action value can be decomposed into the immediate reward and the discounted value of the next state:

$$
q_\pi(s,a)
=
\sum_{s',r}
p(s',r\mid s,a)
\left[
r+\gamma v_\pi(s')
\right].
$$

Equivalently, when $\bar r(s,a)$ denotes expected immediate reward,

$$
q_\pi(s,a)
=
\bar r(s,a)
+
\gamma\sum_{s'}p(s'\mid s,a)v_\pi(s').
$$

:::proof Why the decomposition holds
Start from the definition and use the recursive return $G_t=R_{t+1}+\gamma G_{t+1}$:

$$
\begin{aligned}
q_\pi(s,a)
&=\mathbb{E}_\pi[G_t\mid S_t=s,A_t=a] \\
&=\mathbb{E}_\pi[R_{t+1}+\gamma G_{t+1}\mid S_t=s,A_t=a].
\end{aligned}
$$

Condition on the realized next state $s'$ and reward $r$:

$$
\begin{aligned}
q_\pi(s,a)
&=\sum_{s',r}p(s',r\mid s,a)
\left[
r+\gamma
\mathbb{E}_\pi[G_{t+1}\mid S_{t+1}=s']
\right] \\
&=\sum_{s',r}p(s',r\mid s,a)
\left[
r+\gamma v_\pi(s')
\right].
\end{aligned}
$$

The final equality uses the Markov property: once $S_{t+1}=s'$ is known, the policy's expected future return is $v_\pi(s')$.
:::

## Optimal values

The **optimal state-value function** and **optimal action-value function** are the best values attainable by any policy:

$$
v_*(s)=\max_\pi v_\pi(s),
\qquad
q_*(s,a)=\max_\pi q_\pi(s,a).
$$

At least one optimal policy is greedy with respect to $q_*$:

$$
\pi_*(s)\in\arg\max_a q_*(s,a).
$$

A stochastic optimal policy may distribute probability among tied maximizing actions. The [[bellman-equations|Bellman optimality equations]] explain how $v_*$ and $q_*$ recursively encode that greedy continuation.

:::example Values in the teleporting grid
In the teleporting grid from [[markov-decision-processes#rewards-and-credit]], $v_\pi(s)$ is high when policy $\pi$ tends to reach $A$ or $B$ quickly. It is smaller when the policy wanders through many $-1$ transitions.

Action values distinguish choices within the same cell. If moving down enters $A$, then $q_\pi(s,\text{down})$ includes the immediate $+10$ reward. Moving left may instead incur $-1$ and require a longer route, so its action value is lower.

![A state-value function assigns one expected long-run return to every grid cell.](../../../assets/value-functions/grid-world-values.webp)

The value surface exposes desirable states, while the action values identify which move produces that desirability.
:::