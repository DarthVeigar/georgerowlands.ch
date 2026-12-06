---
title: Bellman equations
type: concept
created: 2026-07-29
updated: 2026-07-29
tags: [training, probability, linear-algebra, theory]
status: mature
sources: ["src:807020ebbe"]
---

# Bellman equations

The definition of a [[value-functions|value function]] appears to require an expectation over every possible future trajectory. The **Bellman equations** replace that infinite look-ahead with a one-step reward plus the value of the remaining future.

Their source is the recursive return

$$
G_t=R_{t+1}+\gamma G_{t+1}.
$$

This same decomposition underlies planning, temporal-difference learning, Q-learning, actor-critic methods, and model-predictive control.

## Bellman expectation equation for state values

For a fixed policy $\pi$,

$$
v_\pi(s)
=
\sum_a\pi(a\mid s)
\sum_{s',r}p(s',r\mid s,a)
\left[
r+\gamma v_\pi(s')
\right].
$$

The outer sum averages over the action selected by the policy. The inner sum averages over the next reward and state selected by the [[markov-decision-processes|MDP]]. In expectation notation, the same equation is

$$
v_\pi(s)
=
\mathbb{E}_\pi
\left[
R_{t+1}+\gamma v_\pi(S_{t+1})
\mid S_t=s
\right].
$$

:::proof Derivation from the return
Start from the state-value definition and isolate the first reward:

$$
\begin{aligned}
v_\pi(s)
&=\mathbb{E}_\pi[G_t\mid S_t=s] \\
&=\mathbb{E}_\pi[R_{t+1}+\gamma G_{t+1}\mid S_t=s].
\end{aligned}
$$

Condition first on $A_t=a$, then on $S_{t+1}=s'$ and $R_{t+1}=r$:

$$
\begin{aligned}
v_\pi(s)
&=\sum_a\pi(a\mid s)
\mathbb{E}_\pi[R_{t+1}+\gamma G_{t+1}\mid S_t=s,A_t=a] \\
&=\sum_a\pi(a\mid s)
\sum_{s',r}p(s',r\mid s,a)
\left[
r+\gamma
\mathbb{E}_\pi[G_{t+1}\mid S_{t+1}=s']
\right] \\
&=\sum_a\pi(a\mid s)
\sum_{s',r}p(s',r\mid s,a)
\left[
r+\gamma v_\pi(s')
\right].
\end{aligned}
$$

The last step uses the Markov property and recognizes the remaining conditional expectation as the value of $s'$.
:::

The relation with action values is now visible:

$$
q_\pi(s,a)
=
\sum_{s',r}p(s',r\mid s,a)
\left[
r+\gamma v_\pi(s')
\right],
$$

followed by

$$
v_\pi(s)=\sum_a\pi(a\mid s)q_\pi(s,a).
$$

## Bellman expectation equation for action values

Substituting the state value at the next state gives a recursion involving only action values:

$$
q_\pi(s,a)
=
\sum_{s',r}p(s',r\mid s,a)
\left[
r+\gamma
\sum_{a'}\pi(a'\mid s')q_\pi(s',a')
\right].
$$

The current action $a$ is fixed. The policy returns at the next state and averages over $a'$.

## Matrix form

For a finite state space, collect the values into $\mathbf{v}_\pi$. Define the policy-induced transition matrix

$$
P_{\pi,ij}
=
\sum_a\pi(a\mid s_i)p(s_j\mid s_i,a),
$$

and expected reward vector

$$
r_{\pi,i}
=
\sum_a\pi(a\mid s_i)
\sum_{s',r}p(s',r\mid s_i,a)r.
$$

The Bellman expectation equations become the [[linear-equations|linear system]]

$$
\mathbf{v}_\pi
=
\mathbf{r}_\pi
+
\gamma\mathbf{P}_\pi\mathbf{v}_\pi.
$$

Rearranging gives

$$
(\mathbf{I}-\gamma\mathbf{P}_\pi)\mathbf{v}_\pi
=
\mathbf{r}_\pi,
$$

so

$$
\mathbf{v}_\pi
=
(\mathbf{I}-\gamma\mathbf{P}_\pi)^{-1}\mathbf{r}_\pi.
$$

The [[matrix-inverse|inverse]] exists for $0\le\gamma<1$. Because $\mathbf{P}_\pi$ is stochastic, its [[eigenvalues-and-eigenvectors|eigenvalues]] have magnitude at most one. Every eigenvalue of $\gamma\mathbf{P}_\pi$ therefore has magnitude below one, so one cannot be an eigenvalue and $\mathbf{I}-\gamma\mathbf{P}_\pi$ is nonsingular.

The inverse also has the Neumann-series interpretation

$$
(\mathbf{I}-\gamma\mathbf{P}_\pi)^{-1}
=
\sum_{k=0}^{\infty}\gamma^k\mathbf{P}_\pi^k.
$$

Multiplying by $\mathbf{r}_\pi$ adds the expected rewards zero, one, two, and more transitions into the future. Directly solving the system is useful for small problems. [[dynamic-programming|Iterative policy evaluation]] avoids forming the inverse for larger ones.

## Bellman optimality equations

Policy evaluation averages over the action distribution $\pi$. Control asks for the best attainable continuation. The **Bellman optimality equation for state values** replaces that average by a maximum:

$$
v_*(s)
=
\max_a
\sum_{s',r}p(s',r\mid s,a)
\left[
r+\gamma v_*(s')
\right].
$$

Define the optimal action value by

$$
q_*(s,a)
=
\sum_{s',r}p(s',r\mid s,a)
\left[
r+\gamma v_*(s')
\right].
$$

Then

$$
v_*(s)=\max_a q_*(s,a),
$$

and substituting this identity one step ahead gives

$$
q_*(s,a)
=
\sum_{s',r}p(s',r\mid s,a)
\left[
r+\gamma\max_{a'}q_*(s',a')
\right].
$$

The maximum makes the optimality equations nonlinear. They cannot generally be solved as one linear system, but their recursive structure supports value iteration and Q-learning.

An optimal policy is greedy with respect to either optimal value function:

$$
\pi_*(s)
\in
\arg\max_a q_*(s,a)
=
\arg\max_a
\sum_{s',r}p(s',r\mid s,a)
\left[
r+\gamma v_*(s')
\right].
$$

Both the immediate reward and the next-state value matter. Choosing only the neighbor with greatest $v_*(s')$ is valid only when competing actions have the same immediate reward and comparable transition structure.

:::example Optimal teleporting-grid policy
In the teleporting grid, a greedy action compares

$$
r(s,a,s')+\gamma v_*(s').
$$

Entering $A$ is attractive not merely because of the destination $A'$, but because the transition itself pays $+10$. Ordinary moves pay $-1$, so a longer route is penalized even if it eventually reaches the same region.

![The optimal state values and a greedy policy for the teleporting grid.](../../../assets/bellman-equations/optimal-grid-world.png)

If several actions attain the same maximum, any one of them can be selected, or an optimal stochastic policy can mix among them.
:::