---
title: Safe Bayesian optimization
type: concept
created: 2026-07-29
updated: 2026-07-29
tags: [probability, optimization, theory]
status: mature
sources: ["src:a48bd5513d"]
---

# Safe Bayesian optimization

**Safe Bayesian optimization** optimizes an expensive unknown objective while avoiding evaluations that may violate an unknown safety constraint. Exploration is permitted only when the algorithm can certify that the queried input is safe with high probability.

A robot should not try a motion that may damage its joints. A chemical process should not explore conditions that may cause an explosion. A treatment study should not administer a dosage merely because it could be informative if it may harm a patient.

Let the objective be

$$
f^*:\mathcal{X}\to\mathbb{R}
$$

and the safety function be

$$
g^*:\mathcal{X}\to\mathbb{R}.
$$

An input is safe when

$$
g^*(\mathbf{x})\ge h,
$$

where $h$ is a required threshold. The true safe set is

$$
S^*
=\{\mathbf{x}\in\mathcal{X}:g^*(\mathbf{x})\ge h\}.
$$

At a queried input $\mathbf{x}_t$, observe noisy objective and safety measurements:

$$
y_t=f^*(\mathbf{x}_t)+\epsilon_t^f,
$$

$$
z_t=g^*(\mathbf{x}_t)+\epsilon_t^g.
$$

The goal is to find a high-value point in $S^*$ without querying outside $S^*$.

![Safe Bayesian optimization models both the objective and safety constraint and queries only certified-safe points.](../../../assets/safe-bayesian-optimization/safe-region.png)

## A known safe seed

Learning safety without ever taking an unsafe action requires somewhere safe to start. The algorithm is normally given a nonempty seed set

$$
S_0\subseteq S^*
$$

whose safety is established externally.

This is not a technical nuisance. Without prior knowledge, a first query might be unsafe under one function compatible with the model and safe under another. No algorithm can guarantee safety in that case.

Safety is also limited by reachability. If the true safe set has a disconnected high-value component separated from the seed by inputs that cannot be certified safe, the algorithm cannot cross the gap. Guarantees therefore concern the safely reachable optimum, not necessarily the global optimum over every disconnected safe component.

## GP confidence bounds

Model objective and constraint with separate [[gaussian-processes|Gaussian processes]]. Let

$$
\mu_t^f(\mathbf{x}),\quad \sigma_t^f(\mathbf{x})
$$

and

$$
\mu_t^g(\mathbf{x}),\quad \sigma_t^g(\mathbf{x})
$$

be their posterior means and standard deviations after $t$ evaluations.

Define confidence bounds

$$
l_t^f(\mathbf{x})
=\mu_t^f(\mathbf{x})-\sqrt{\beta_t}\,\sigma_t^f(\mathbf{x}),
$$

$$
u_t^f(\mathbf{x})
=\mu_t^f(\mathbf{x})+\sqrt{\beta_t}\,\sigma_t^f(\mathbf{x}),
$$

and analogously $l_t^g,u_t^g$ for safety.

A fixed two-standard-deviation interval is only pointwise. Safety theory needs a schedule $\beta_t$ that gives simultaneous coverage over the relevant inputs and rounds with probability at least $1-\delta$, under assumptions on the kernel, noise, and true functions.

Some algorithms intersect current intervals with all previous intervals:

$$
C_t^g(\mathbf{x})
=
C_{t-1}^g(\mathbf{x})
\cap
[l_t^g(\mathbf{x}),u_t^g(\mathbf{x})].
$$

Writing $L_t^g$ and $U_t^g$ for the endpoints of this intersection makes confidence sets shrink monotonically.

## Pessimistic and optimistic sets

The **pessimistic safe set** is

$$
S_t
=\{\mathbf{x}\in\mathcal{X}:L_t^g(\mathbf{x})\ge h\}.
$$

Every query is restricted to $S_t$. On the event that all confidence intervals are valid,

$$
S_t\subseteq S^*.
$$

The **optimistic safe set** is

$$
\widehat{S}_t
=\{\mathbf{x}\in\mathcal{X}:U_t^g(\mathbf{x})\ge h\}.
$$

Again on the same simultaneous confidence event,

$$
S^*\subseteq\widehat{S}_t.
$$

Therefore

$$
S_t\subseteq S^*\subseteq\widehat{S}_t
$$

holds with the stated high probability, not as a deterministic identity.

If a known Lipschitz constant $L_g$ is available, an observed-safe point can certify nearby inputs. A conservative expansion is

$$
S_t
=\bigcup_{\mathbf{x}'\in S_{t-1}}
\left\{
\mathbf{x}\in\mathcal{X}:
L_t^g(\mathbf{x}')-L_gd(\mathbf{x},\mathbf{x}')\ge h
\right\}.
$$

This formalizes safe reachability from the seed through a chain of certified points.

## Potential maximizers

Among certified-safe inputs, the best guaranteed objective value is

$$
b_t
=\max_{\mathbf{x}\in S_t}L_t^f(\mathbf{x}).
$$

A point remains a **potential maximizer** if its optimistic objective could beat this baseline:

$$
M_t
=
\left\{
\mathbf{x}\in S_t:
U_t^f(\mathbf{x})\ge b_t
\right\}.
$$

The restriction to $S_t$ makes every candidate currently queryable. A broader optimistic candidate set can be useful as an information target:

$$
A_t
=
\left\{
\mathbf{x}\in\widehat{S}_t:
U_t^f(\mathbf{x})\ge b_t
\right\}.
$$

Points in $A_t\setminus S_t$ are not safe to evaluate yet. They merely identify regions that might eventually be safe and optimal.

## Potential expanders

A safe point is valuable even when its objective is poor if measuring it could certify new points. With a Lipschitz safety model, an optimistic expander set can be written

$$
G_t
=
\left\{
\mathbf{x}\in S_t:
\exists\mathbf{x}'\notin S_t
\text{ such that }
U_t^g(\mathbf{x})-L_gd(\mathbf{x},\mathbf{x}')\ge h
\right\}.
$$

The algorithm explores points in $G_t$ to expand safety and points in $M_t$ to identify the best safe objective.

A classic SafeOpt-style rule selects the most uncertain point among their union:

$$
\mathbf{x}_{t+1}
\in
\arg\max_{\mathbf{x}\in G_t\cup M_t}
\max
\left\{
U_t^f(\mathbf{x})-L_t^f(\mathbf{x}),
U_t^g(\mathbf{x})-L_t^g(\mathbf{x})
\right\}.
$$

Only a point in $S_t$ is evaluated.

## Information-based selection

The transductive view from [[active-learning#transductive-active-learning|active learning]] can target the uncertain candidate region while sampling inside the certified region.

A purely objective acquisition such as

$$
I(F_{A_t};Y_{\mathbf{x}}^f\mid\mathcal{D}_t)
$$

can identify which safe observation teaches us about candidate objective values. However, if the objective and safety models are independent, objective observations cannot expand $S_t$.

A safe information policy should value whichever observations are actually returned and relevant. For example,

$$
a_t(\mathbf{x})
=
I
\left(
(F_{A_t},G_{A_t})
;
(Y_{\mathbf{x}}^f,Y_{\mathbf{x}}^g)
\mid\mathcal{D}_t
\right),
\qquad
\mathbf{x}\in S_t.
$$

Alternatively, separate objective information and safety-expansion information with a decision-aware weight. The correct target depends on whether one evaluation reveals both functions and whether their priors are coupled.

The pessimistic-sampling and optimistic-target principle remains:

- query only where safety is certified
- gather information about points that could still be safe and optimal
- stop spending effort on points that are certainly unsafe or certainly suboptimal

## Multiple constraints

With $J$ safety functions $g_1^*,\ldots,g_J^*$ and thresholds $h_j$, the true safe set is

$$
S^*
=
\bigcap_{j=1}^{J}
\{\mathbf{x}:g_j^*(\mathbf{x})\ge h_j\}.
$$

A conservative GP set requires every lower confidence bound to satisfy its threshold:

$$
S_t
=
\bigcap_{j=1}^{J}
\{\mathbf{x}:L_{t,j}^g(\mathbf{x})\ge h_j\}.
$$

The confidence schedule must control all inputs, rounds, and constraints jointly. Independent per-constraint $95\%$ intervals do not yield a $95\%$ joint safety guarantee.

## What the guarantee requires

A high-probability safety and convergence statement normally assumes:

- a nonempty known safe seed
- valid uniform confidence bounds
- bounded or sub-Gaussian observation noise
- regularity of $f^*$ and $g^*$ relative to the chosen kernels or a known Lipschitz structure
- enough evaluations to resolve the safely reachable region
- an acquisition that continues to reduce relevant uncertainty

Under such conditions, the algorithm can avoid unsafe queries on the confidence event and approach the best safely reachable point to a specified tolerance. It cannot guarantee discovery of a disconnected safe optimum or protect against a badly misspecified confidence model.

Real safety-critical deployment needs independent engineering safeguards, conservative fallback control, monitoring, and human or regulatory oversight. A GP confidence interval is one component of a safety case, not the safety case itself.

The objective-and-constraint formulation, pessimistic and optimistic sets, competitive candidate set, and information-based selection retain the full safe-optimization development from the original garden note. The safe-seed, uniform-confidence, expandability, and reachable-optimum conditions fill the important gaps in that account.
