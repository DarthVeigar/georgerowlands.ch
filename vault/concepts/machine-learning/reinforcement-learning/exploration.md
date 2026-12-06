---
title: Exploration
type: concept
created: 2026-07-29
updated: 2026-07-29
tags: [training, optimization, probability]
status: mature
sources: ["src:0955975b93", "src:a3a56fc9e2"]
---

# Exploration

An agent cannot discover an action's value without trying it, but every trial can sacrifice immediate reward. **Exploration** gathers information about uncertain actions. **Exploitation** uses current estimates to earn reward. Their tension is central to online [[reinforcement-learning]].

The difficulty is deeper than adding random noise. An exploratory action changes the next state and therefore which later actions can be tested. Good exploration must produce coverage of useful state-action pairs, not merely varied actions in states the agent already visits.

## Epsilon-greedy exploration

Given an action-value estimate $q(s,a)$, **epsilon-greedy exploration** chooses

$$
A_t=
\begin{cases}
\text{an action sampled uniformly from }\mathcal{A}(S_t),
&\text{with probability }\varepsilon_t,\\
\displaystyle\arg\max_a q(S_t,a),
&\text{with probability }1-\varepsilon_t.
\end{cases}
$$

This strategy is simple and guarantees a nonzero chance of every action in a visited state when $\varepsilon_t>0$. Its exploration is uninformed: all random actions receive equal probability even when their uncertainty and plausible value differ substantially.

A constant $\varepsilon$ keeps exploring forever but never becomes fully greedy. Decaying $\varepsilon_t$ reduces that persistent cost.

## Greedy in the limit with infinite exploration

A sequence of behavior policies is **greedy in the limit with infinite exploration (GLIE)** when:

1. every state-action pair is visited infinitely often,
2. the probability of a nongreedy action converges to zero.

These conditions separate two requirements. Decay too quickly and some actions stop being tested. Never decay and the behavior never becomes greedy.

A schedule such as $\varepsilon_t=1/t$ satisfies

$$
\varepsilon_t\to0,
\qquad
\sum_{t=1}^{\infty}\varepsilon_t=\infty,
$$

but these scalar facts alone do not prove GLIE in an arbitrary MDP. The agent must also revisit each relevant state often enough. A remote state reached only finitely many times cannot receive infinite action exploration regardless of the global schedule.

The conditions

$$
\sum_t\alpha_t=\infty,
\qquad
\sum_t\alpha_t^2<\infty
$$

are the standard Robbins-Monro conditions for stochastic-approximation **step sizes** $\alpha_t$. They should not be presented as a general sufficient test for an epsilon schedule. In particular, $\varepsilon_t=1/\sqrt{t}$ has $\sum_t\varepsilon_t^2=\sum_t1/t=\infty$, so it does not satisfy that second condition anyway.

Convergence claims for [[tabular-reinforcement-learning|SARSA or Q-learning]] therefore state their visitation and learning-rate assumptions explicitly rather than relying on "epsilon decays" alone.

## Softmax exploration

**Softmax exploration**, also called Boltzmann exploration, samples actions according to

$$
\pi_\tau(a\mid s)
=
\frac{\exp(q(s,a)/\tau)}
{\sum_{a'}\exp(q(s,a')/\tau)},
$$

where $\tau>0$ is the temperature.

- as $\tau\to\infty$, finite action values produce an almost uniform distribution,
- as $\tau\to0$, probability concentrates on maximizing actions.

Unlike epsilon-greedy exploration, softmax uses the relative value estimates even while exploring. This can be helpful, but it can also amplify poorly scaled or initially wrong Q-values. Annealing $\tau$ does not automatically guarantee GLIE. The required rate depends on value gaps and state visitation.

An epsilon-softmax hybrid samples from the softmax distribution with probability $\varepsilon$ and otherwise acts greedily.

![Epsilon-greedy assigns a separate random-action probability, while softmax changes every action probability continuously with its value.|560](../../../assets/exploration/epsilon-greedy-vs-softmax.webp)

## Optimism in the face of uncertainty

Randomized exploration does not ask which estimates are poorly known. **Optimism in the face of uncertainty (OFU)** instead evaluates uncertain actions as if they might be unusually good. If evidence later rules out that optimistic possibility, the estimate falls and attention moves elsewhere.

### Rmax

**Rmax** is a model-based tabular expression of this idea. A state-action pair remains **unknown** until it has been sampled at least $m$ times. The planning model treats an unknown pair optimistically, commonly by sending it to a fictitious absorbing state whose continuing reward is the largest allowed reward. Once the pair is known, its empirical transition and reward estimates replace that optimistic model.

This construction is stronger and more precise than simply assigning the immediate value $R_{\max}$ to an unknown action. With rewards bounded by $R_{\max}$ and discount $\gamma$, the greatest continuing value can be

$$
\frac{R_{\max}}{1-\gamma}.
$$

![Rmax plans in an optimistic model until a state-action pair has enough observations to be treated as known.|440](../../../assets/exploration/rmax.png)

The threshold $m$ must control errors in both reward estimates and transition probabilities. For one bounded reward mean $R\in[0,R_{\max}]$, [[concentration-inequalities|Hoeffding's inequality]] gives the illustrative condition

$$
m
\ge
\frac{R_{\max}^2}{2\epsilon^2}
\log\frac{2}{\delta}
$$

for absolute reward-mean error at most $\epsilon$ with probability at least $1-\delta$. A complete Rmax guarantee also accounts for every next-state probability, all state-action pairs, planning error, and a union bound. The one-line reward bound is not by itself the full Rmax sample-complexity threshold.

Because a pair changes from unknown to known only once, the expensive planning step need not run after every transition. It runs when the optimistic model gains genuinely new information.

## Exploration with learned dynamics

In [[model-based-reinforcement-learning]], uncertainty about the dynamics can guide exploration. The relevant uncertainty is epistemic: uncertainty that additional data can reduce. Aleatoric randomness cannot be eliminated by visiting the same transition repeatedly.

### Thompson-style exploration

**Thompson sampling** samples one plausible dynamics model, plans as if it were correct, and executes the resulting policy for some commitment period. A wrong sampled model can drive the agent toward observations that falsify it. A good sampled model earns reward.

A member drawn from a neural-network ensemble is only a heuristic approximation to a posterior sample. This distinction matters because ensemble spread is not automatically calibrated [[predictive-uncertainty|epistemic uncertainty]]. The approach is nevertheless closely related to posterior sampling in [[bayesian-optimization]].

### Hallucinated optimistic dynamics

Hallucinated upper-confidence RL represents a plausible transition through a mean and uncertainty envelope. In a schematic scalar form,

$$
s_{t+1}
=
\mu(s_t,a_t)
+
\eta_t\beta\sigma(s_t,a_t),
\qquad
\eta_t\in[-1,1].
$$

Planning jointly chooses the real action $a_t$ and the optimistic "luck" variable $\eta_t$. This asks whether some statistically plausible dynamics would make an uncertain region valuable. New observations then shrink or shift the uncertainty envelope.

The confidence set must be statistically valid for this interpretation. An arbitrary neural predictive variance does not turn optimistic planning into an upper-confidence guarantee.

## Safe exploration

Some environments cannot tolerate unconstrained experiments. A constrained objective might require

$$
\max_\pi J_r(\pi)
\qquad
\text{subject to}
\qquad
J_c(\pi)\le d,
$$

where $J_r$ is expected reward and $J_c$ is expected cumulative cost.

A common principle combines:

- optimism about possible reward, to seek informative high-value regions,
- pessimism about possible cost, to reject actions that could violate the safety model.

An expected-cost constraint does not guarantee that every trajectory or every time step is safe. Stronger requirements need chance constraints, robust reachable sets, or methods such as [[safe-bayesian-optimization]] that certify actions relative to explicit assumptions and a known safe starting set.