---
title: Markov decision processes
type: concept
created: 2026-07-29
updated: 2026-07-29
tags: [training, probability, theory]
status: mature
sources: ["src:807020ebbe"]
---

# Markov decision processes

A [[markov-chains|Markov chain]] describes stochastic movement between states. A **Markov decision process (MDP)** adds actions that control those transitions and rewards that evaluate their consequences. It is the standard mathematical model behind [[reinforcement-learning]].

A discounted MDP can be written as

$$
\mathcal{M}
=
(\mathcal{S},\mathcal{A},p,\bar r,p_0,\gamma),
$$

with the following components:

- $\mathcal{S}$ is the **state space**. A state can be discrete, such as a grid cell, or continuous, such as a robot's position and velocity,
- $\mathcal{A}(s)$ is the set of actions available in state $s$, and $\mathcal{A}=\bigcup_{s\in\mathcal{S}}\mathcal{A}(s)$ is the **action space**,
- $p(s'\mid s,a)$ is the **transition kernel**, the probability or density of reaching $s'$ after taking $a$ in $s$,
- $\bar r(s,a,s')$ is the expected immediate reward for that transition,
- $p_0(s)$ is the **initial-state distribution**,
- $\gamma\in[0,1)$ is the **discount factor** for a continuing discounted problem.

![An MDP connects states through action-conditioned transitions and rewards.](../../../assets/markov-decision-processes/process.png)

Terminal and nonterminal states may be distinguished as $\mathcal{S}=\mathcal{S}_{\mathrm{NT}}\cup\mathcal{S}_{\mathrm{T}}$. Finite episodic tasks can also use $\gamma=1$ when termination makes the return finite.

## Interaction over time

At time $t$, the environment is in state $S_t=s_t$. The agent samples an action from its **policy**

$$
A_t\sim\pi(\cdot\mid S_t).
$$

The environment then samples the next state and reward. With deterministic rewards this can be written

$$
S_{t+1}\sim p(\cdot\mid S_t,A_t),
\qquad
R_{t+1}=r(S_t,A_t,S_{t+1}).
$$

A stochastic reward is more precisely represented by a joint kernel

$$
p(s',r\mid s,a)
=
\mathbb{P}(S_{t+1}=s',R_{t+1}=r\mid S_t=s,A_t=a).
$$

Its expected transition reward is

$$
\bar r(s,a,s')
=
\mathbb{E}[R_{t+1}\mid S_t=s,A_t=a,S_{t+1}=s'],
$$

and marginalizing the next state gives

$$
\bar r(s,a)
=
\mathbb{E}[R_{t+1}\mid S_t=s,A_t=a]
=
\sum_{s'}p(s'\mid s,a)\bar r(s,a,s').
$$

This separates a reward [[random-variables|random variable]] from its realized scalar value and from its expectation.

The transition probabilities are valid distributions:

$$
p(s'\mid s,a)\ge 0,
\qquad
\sum_{s'\in\mathcal{S}}p(s'\mid s,a)=1.
$$

They need not be deterministic. The same action in the same state can produce different next states, as drawing another card after "hit" does in blackjack.

## The Markov property

Let $H_t=(S_0,A_0,R_1,\ldots,S_t)$ denote the full interaction history. The **Markov property** requires the current state to contain all history relevant to predicting the next transition:

$$
p(s',r\mid S_t=s,A_t=a,H_{t-1})
=
p(s',r\mid S_t=s,A_t=a).
$$

This is a property of the state representation, not a claim that the physical world has no memory. If relevant information is omitted from $S_t$, the displayed process need not be Markov.

A policy may be stochastic,

$$
\pi(a\mid s)
=
\mathbb{P}(A_t=a\mid S_t=s),
$$

or deterministic, in which case $A_t=\pi(S_t)$. Following a policy produces a **trajectory**

$$
\tau
=
(S_0,A_0,R_1,S_1,A_1,R_2,\ldots,R_T,S_T).
$$

The trajectory distribution depends jointly on the initial-state distribution, the policy, and the environment dynamics.

## Episodic and continuing tasks

An **episodic task** ends at a terminal time $T$, as a game does. A **continuing task** has no natural terminal state, as thermostat control does. The undiscounted episodic return from time $t$ is

$$
G_t
=
\sum_{k=0}^{T-t-1}R_{t+k+1}.
$$

For continuing tasks, a positive reward repeated forever can make the undiscounted sum diverge. Discounting defines

$$
\begin{aligned}
G_t
&=\sum_{k=0}^{\infty}\gamma^kR_{t+k+1} \\
&=R_{t+1}+\gamma R_{t+2}+\gamma^2R_{t+3}+\cdots,
\end{aligned}
$$

with $0\le\gamma<1$. A finite episode can use the same definition with the sum stopped at $T$.

The discount controls how quickly later rewards lose weight. At $\gamma=0$, only the next reward matters. As $\gamma$ approaches one, distant consequences matter more. Discounting can express time preference, but it is also a mathematical device that keeps bounded continuing returns finite.

Most importantly, the return has a recursive form:

$$
G_t=R_{t+1}+\gamma G_{t+1}.
$$

This one-step decomposition is the source of the [[bellman-equations|Bellman equations]] and the bootstrap targets used throughout reinforcement learning.

## Rewards and credit

The reward specifies the task, while the return evaluates a whole future. A small immediate reward can lead to poor long-run consequences, and an unpleasant action now can open a path to later gains. [[value-functions]] turn these uncertain future returns into state and action evaluations.

Designing or modifying rewards to encourage useful behavior is called **reward shaping**. It is easy to create loopholes. An agent optimizes the reward it receives, not the intention behind it, so an omitted penalty or exploitable proxy can make an unintended behavior optimal.

:::example Teleporting grid world
Consider a grid in which actions move up, down, left, or right. Ordinary moves incur a reward of $-1$. Entering cell $A$ produces reward $+10$ and teleports the agent to $A'$. Entering $B$ produces reward $+5$ and teleports it to $B'$. The state is the current cell, the transition is deterministic, and the policy controls which direction is attempted.

![A grid-world MDP with teleporting states A and B.](../../../assets/markov-decision-processes/grid-world.webp)

The negative step reward discourages wandering. It does not identify a correct move directly. Instead, it makes short routes to the rewarding teleporters more valuable than long ones.
:::

## Partial observability

An MDP assumes that the agent observes a Markov state. In many tasks it receives only an observation $O_t$ that hides some relevant state information. Poker hides the other players' cards. A robot camera shows only part of a room. The resulting model is a **partially observable Markov decision process (POMDP)**.

A POMDP adds an observation space $\mathcal{O}$ and an observation kernel such as

$$
O_t\sim p_O(\cdot\mid S_t).
$$

The observation sequence is generally not Markov because the current image or sensor reading may omit information needed to predict the future. A policy must then depend on history, memory, or a **belief state**

$$
b_t(s)
=
\mathbb{P}(S_t=s\mid O_{0:t},A_{0:t-1}),
$$

which is a probability distribution over hidden states. Belief-state updates transform the POMDP into a fully observed decision process over distributions, at the cost of a much larger continuous state space.

![A POMDP separates the hidden environment state from the observation available to the agent.](../../../assets/markov-decision-processes/partial-observability.png)