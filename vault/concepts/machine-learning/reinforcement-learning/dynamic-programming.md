---
title: Dynamic programming
type: concept
created: 2026-07-29
updated: 2026-07-29
tags: [optimization, training, theory]
status: mature
sources: ["src:81d8fa6ae7"]
---

# Dynamic programming

When a finite [[markov-decision-processes|MDP]] and its transition and reward model are known, **planning** computes a good policy without gathering new real-world experience. **Dynamic programming (DP)** exploits the recursive [[bellman-equations|Bellman equations]] to reuse state-value subproblems instead of enumerating complete future trajectories.

The two central control algorithms are **policy iteration**, which alternates complete policy evaluation and improvement, and **value iteration**, which merges partial evaluation and greedy improvement into one update.

## Iterative policy evaluation

For a fixed policy $\pi$, direct evaluation solves

$$
\mathbf{v}_\pi
=
(\mathbf{I}-\gamma\mathbf{P}_\pi)^{-1}\mathbf{r}_\pi.
$$

A dense solve costs roughly $O(|\mathcal{S}|^3)$ and can discard useful transition sparsity. **Iterative policy evaluation** instead starts from any value estimate $v_0$ and repeatedly applies the Bellman expectation operator

$$
(\mathcal{T}^\pi v)(s)
=
\sum_a\pi(a\mid s)
\sum_{s',r}p(s',r\mid s,a)
\left[
r+\gamma v(s')
\right].
$$

The update is

$$
v_{k+1}=\mathcal{T}^\pi v_k,
$$

or state by state,

$$
v_{k+1}(s)
=
\sum_a\pi(a\mid s)
\sum_{s',r}p(s',r\mid s,a)
\left[
r+\gamma v_k(s')
\right].
$$

The desired value function is a fixed point:

$$
v_\pi=\mathcal{T}^\pi v_\pi.
$$

A practical implementation stops when one full sweep changes no state by more than a tolerance $\varepsilon$:

$$
\lVert v_{k+1}-v_k\rVert_\infty
=
\max_s|v_{k+1}(s)-v_k(s)|
<\varepsilon.
$$

![Iterative policy evaluation repeatedly applies one Bellman backup to every state.|420](../../../assets/dynamic-programming/policy-evaluation.png)

## Why policy evaluation converges

The Bellman expectation operator is a **contraction** in the max norm when $0\le\gamma<1$:

$$
\lVert\mathcal{T}^\pi u-\mathcal{T}^\pi v\rVert_\infty
\le
\gamma\lVert u-v\rVert_\infty.
$$

:::proof Bellman expectation contraction
For any state $s$, the reward terms cancel:

$$
\begin{aligned}
| (\mathcal{T}^\pi u)(s)-(\mathcal{T}^\pi v)(s) |
&=
\left|
\gamma\sum_a\pi(a\mid s)
\sum_{s'}p(s'\mid s,a)
[u(s')-v(s')]
\right| \\
&\le
\gamma\sum_a\pi(a\mid s)
\sum_{s'}p(s'\mid s,a)
|u(s')-v(s')| \\
&\le
\gamma\lVert u-v\rVert_\infty
\sum_a\pi(a\mid s)
\sum_{s'}p(s'\mid s,a) \\
&=
\gamma\lVert u-v\rVert_\infty.
\end{aligned}
$$

Taking the maximum over $s$ gives the contraction bound. Since $\gamma<1$, the Banach fixed-point theorem gives one unique fixed point and convergence to it from every initial $v_0$. It also gives the geometric error bound

$$
\lVert v_k-v_\pi\rVert_\infty
\le
\gamma^k\lVert v_0-v_\pi\rVert_\infty.
$$
:::

Each sweep propagates reward information one transition farther through the state space. The contraction says that disagreement between any two initial guesses shrinks by at least a factor $\gamma$ per sweep.

## Policy improvement

After evaluating $\pi$, consider taking a different action once and then returning to $\pi$. Its value is $q_\pi(s,a)$. A **greedy improvement** chooses

$$
\pi'(s)
\in
\arg\max_a q_\pi(s,a),
$$

where

$$
q_\pi(s,a)
=
\sum_{s',r}p(s',r\mid s,a)
\left[
r+\gamma v_\pi(s')
\right].
$$

Because $v_\pi(s)$ is the policy-weighted average of these action values,

$$
v_\pi(s)
=
\sum_a\pi(a\mid s)q_\pi(s,a)
\le
\max_a q_\pi(s,a).
$$

This compares one action followed by the old policy. It does not by itself justify writing $q_\pi(s,\pi'(s))=v_{\pi'}(s)$, because $v_{\pi'}$ follows the new policy at every later state. The policy-improvement theorem supplies the missing argument.

:::proof Policy-improvement theorem
Greediness gives

$$
(\mathcal{T}^{\pi'}v_\pi)(s)
=
q_\pi(s,\pi'(s))
\ge
v_\pi(s).
$$

The operator $\mathcal{T}^{\pi'}$ is monotone, so repeated application preserves the inequality:

$$
v_\pi
\le
\mathcal{T}^{\pi'}v_\pi
\le
(\mathcal{T}^{\pi'})^2v_\pi
\le
\cdots.
$$

The contraction result says this sequence converges to the unique fixed point $v_{\pi'}$. Therefore

$$
v_{\pi'}(s)\ge v_\pi(s)
\qquad
\text{for every }s.
$$

If at least one relevant inequality is strict, the new policy is strictly better from some state.
:::

## Policy iteration

**Policy iteration** repeats two phases:

1. evaluate $\pi_k$ to obtain $v_{\pi_k}$,
2. choose a policy $\pi_{k+1}$ greedy with respect to $v_{\pi_k}$.

![Policy iteration alternates evaluation and greedy improvement until the policy is stable.|500](../../../assets/dynamic-programming/policy-iteration-cycle.png)

For a finite MDP, there are finitely many deterministic policies. With consistent tie handling, every changed policy is strictly better somewhere, so the process must eventually reach an optimal policy. Without consistent tie handling, switching arbitrarily among equally good actions can change the policy without improving its value, so "the policy did not change" must be interpreted carefully.

![Policy iteration evaluates the current policy, improves it greedily, and repeats.|420](../../../assets/dynamic-programming/policy-iteration.png)

:::example Policy iteration in the teleporting grid
Begin with a random policy. Evaluation estimates the long-run return of every cell under that behavior. Improvement then points each cell toward the action with greatest one-step reward plus discounted continuation value. Repeating these phases produces paths that reach the rewarding teleporters more quickly.

![Successive policy-iteration sweeps improve the grid-world value and action choices.](../../../assets/dynamic-programming/grid-world-policy-iteration.png)
:::

Exact policy evaluation can be unnecessarily expensive. **Modified policy iteration** performs only a limited number of evaluation sweeps before improving again, interpolating between policy iteration and value iteration.

## Value iteration

**Value iteration** applies the Bellman optimality operator directly:

$$
(\mathcal{T}^*v)(s)
=
\max_a
\sum_{s',r}p(s',r\mid s,a)
\left[
r+\gamma v(s')
\right].
$$

Its update is

$$
v_{k+1}=\mathcal{T}^*v_k.
$$

Each backup performs a one-step look-ahead and a greedy action choice. Unlike policy iteration, it does not fully evaluate an explicit policy between improvements.

The optimal value is its fixed point:

$$
v_*=\mathcal{T}^*v_*.
$$

The maximum is non-expansive,

$$
|\max_a f(a)-\max_a g(a)|
\le
\max_a|f(a)-g(a)|,
$$

so the same argument as before gives

$$
\lVert\mathcal{T}^*u-\mathcal{T}^*v\rVert_\infty
\le
\gamma\lVert u-v\rVert_\infty.
$$

Consequently,

$$
\lVert v_k-v_*\rVert_\infty
\le
\gamma^k\lVert v_0-v_*\rVert_\infty.
$$

After convergence, recover a greedy policy:

$$
\pi_*(s)
\in
\arg\max_a
\sum_{s',r}p(s',r\mid s,a)
\left[
r+\gamma v_*(s')
\right].
$$

![Value iteration repeatedly applies optimal Bellman backups, then extracts a greedy policy.|420](../../../assets/dynamic-programming/value-iteration.png)

:::example Values propagate backward
If $v_0(s)=0$, the first sweep sees only immediate rewards. The next sweep incorporates rewards reachable in two transitions. With each iteration, information propagates roughly one step farther backward through the grid. After enough sweeps, every state's estimate reflects long paths to $A$ and $B$, discounted and balanced against the $-1$ step cost.

This effective-horizon view explains why value iteration approaches the infinite-horizon optimum asymptotically rather than identifying it after one fixed look-ahead.
:::

Policy iteration often needs fewer outer iterations but spends more work evaluating each policy. Value iteration uses cheaper backups but may need more sweeps. Transition sparsity helps both methods because each backup then sums over only a few reachable next states.