---
title: Active learning
type: concept
created: 2026-07-29
updated: 2026-07-29
tags: [probability, training, optimization]
status: mature
sources: ["src:3fb9f59148"]
---

# Active learning

**Active learning** lets a learner choose which observation or label to acquire next. It is useful when unlabeled inputs are plentiful but experiments, measurements, or expert labels are expensive.

Classical supervised learning receives a fixed dataset

$$
\mathcal{D}_n
=\{(\mathbf{x}_i,y_i)\}_{i=1}^{n}.
$$

An active learner additionally receives a set or mechanism of possible queries. At each round it selects a query, observes the result, updates the model, and repeats until its budget is exhausted.

A pharmaceutical researcher may choose the next drug-dose combination to test. A robot may choose which maneuver to try. An image classifier may request labels for examples from classes it confuses, such as cats and dogs or handwritten fives and sixes. The aim is not simply to collect more data. It is to collect data whose expected value justifies their cost.

![A selected observation reduces model uncertainty in the region correlated with that observation.](../../../assets/active-learning/active-learning-loop.webp)

## Query settings

Three common settings differ in what the learner can request:

- **Pool-based active learning** chooses from a fixed collection of unlabeled inputs.
- **Stream-based selective sampling** observes inputs one at a time and decides whether each label is worth acquiring.
- **Membership-query synthesis** constructs an input anywhere in an allowed domain and requests its outcome.

Synthetic queries can be highly informative mathematically but invalid or uninterpretable physically. Pool constraints avoid that issue at the cost of limiting where the model can learn.

## Bayesian formulation

Let the unknown function or parameters be $F$. Given current data $\mathcal{D}_n$, a query $x$ will produce a random observation $Y_x$. Before observing its value, the expected information supplied by the query is

$$
I(F;Y_x\mid\mathcal{D}_n).
$$

Using [[mutual-information|mutual information]],

$$
I(F;Y_x\mid\mathcal{D}_n)
=
H(F\mid\mathcal{D}_n)
-
\mathbb{E}_{Y_x\mid\mathcal{D}_n}
H(F\mid\mathcal{D}_n,Y_x).
$$

Equivalently,

$$
I(F;Y_x\mid\mathcal{D}_n)
=
H(Y_x\mid\mathcal{D}_n)
-
\mathbb{E}_{F\mid\mathcal{D}_n}
H(Y_x\mid F).
$$

The first form asks how much the observation reduces uncertainty about the model. The second subtracts irreducible observation ambiguity from total predictive uncertainty.

## Information gain for Gaussian processes

Let

$$
f\sim\mathcal{GP}(0,k)
$$

and

$$
y_x=f(x)+\epsilon_x,
\qquad
\epsilon_x\sim\mathcal{N}(0,\sigma_n^2(x)).
$$

After conditioning on current data, suppose the latent marginal at $x$ has variance $\sigma_f^2(x)$. The observation has variance

$$
\sigma_y^2(x)
=\sigma_f^2(x)+\sigma_n^2(x).
$$

The entropy of a scalar Gaussian is

$$
H(\mathcal{N}(\mu,\sigma^2))
=
\frac{1}{2}\log(2\pi e\sigma^2).
$$

Conditioned on the latent value, only observation noise remains. Therefore

$$
\begin{aligned}
I(f(x);y_x\mid\mathcal{D}_n)
&=H(y_x\mid\mathcal{D}_n)-H(y_x\mid f(x)) \\
&=\frac{1}{2}
\log\left(
1+\frac{\sigma_f^2(x)}{\sigma_n^2(x)}
\right).
\end{aligned}
$$

The acquisition depends on a signal-to-noise ratio. Large latent uncertainty is useful. Large observation noise makes it harder for the query to resolve that uncertainty.

For a set $S$ of observations with independent homoscedastic Gaussian noise,

$$
I(\mathbf{f}_S;\mathbf{y}_S\mid\mathcal{D}_n)
=
\frac{1}{2}
\log\det
\left(
\mathbf{I}+\sigma_n^{-2}\mathbf{K}_{S\mid n}
\right),
$$

where $\mathbf{K}_{S\mid n}$ is the current posterior covariance over latent values at $S$.

![Information gain rewards observations that jointly reduce posterior uncertainty.](../../../assets/active-learning/information-gain.png)

A useful GP property is that posterior covariance depends on observed input locations but not on observed target values when the kernel and noise hyperparameters are fixed. We can therefore plan a whole batch of measurement locations before seeing their outcomes. If hyperparameters are re-estimated or the likelihood is non-Gaussian, the future covariance may also depend on the observed values.

## Set selection is combinatorial

Suppose the pool has $N$ candidates and the budget permits $b$ observations. Exhaustive optimization evaluates

$$
\binom{N}{b}
$$

subsets. This quickly becomes infeasible.

A greedy algorithm starts from $S_0=\varnothing$ and repeatedly chooses

$$
x_t
=
\arg\max_{x\notin S_{t-1}}
\left[
F(S_{t-1}\cup\{x\})-F(S_{t-1})
\right],
$$

where $F(S)$ is the information objective. It then sets

$$
S_t=S_{t-1}\cup\{x_t\}.
$$

The important question is when this simple algorithm is near-optimal.

## Submodularity

A set function $F$ is **submodular** when it has diminishing returns. For $A\subseteq B$ and $x\notin B$,

$$
F(A\cup\{x\})-F(A)
\ge
F(B\cup\{x\})-F(B).
$$

The same measurement provides less new information after a larger set of related measurements is already known.

![Submodularity formalizes diminishing marginal information as the selected set grows.](../../../assets/active-learning/submodularity.webp)

For latent variables $F$ and conditionally independent observations $Y_x$ given $F$, define

$$
\mathcal{I}(S)=I(F;Y_S).
$$

The marginal value of $x$ is

$$
\begin{aligned}
\mathcal{I}(A\cup\{x\})-\mathcal{I}(A)
&=I(F;Y_x\mid Y_A) \\
&=H(Y_x\mid Y_A)-H(Y_x\mid F,Y_A).
\end{aligned}
$$

Conditional independence gives

$$
H(Y_x\mid F,Y_A)=H(Y_x\mid F).
$$

For $A\subseteq B$, conditioning reduces entropy:

$$
H(Y_x\mid Y_A)
\ge
H(Y_x\mid Y_B).
$$

The noise term $H(Y_x\mid F)$ is unchanged, so

$$
I(F;Y_x\mid Y_A)
\ge
I(F;Y_x\mid Y_B).
$$

Thus $\mathcal{I}$ is submodular under the conditional-independence assumption. It is also normalized and monotone:

$$
\mathcal{I}(\varnothing)=0,
$$

$$
\mathcal{I}(A\cup\{x\})-\mathcal{I}(A)
=I(F;Y_x\mid Y_A)\ge0.
$$

The assumptions matter. Correlated observation noise, adaptive hyperparameter learning, or a different utility can break this proof.

### Greedy guarantee

Let $S^*$ be the best set of size $b$, and let $S_t$ be the greedy set after $t$ selections. For a normalized monotone submodular function,

$$
F(S_b)
\ge
\left(1-\frac{1}{e}\right)F(S^*).
$$

One way to see the bound is to compare the remaining gap with the best available marginal gain. Submodularity implies that the total gain of adding all elements of $S^*\setminus S_t$ to $S_t$ is at most the sum of their individual marginal gains at $S_t$. Since there are at most $b$ such elements, the greedy choice gains at least

$$
\frac{F(S^*)-F(S_t)}{b}.
$$

Therefore

$$
F(S^*)-F(S_{t+1})
\le
\left(1-\frac{1}{b}\right)
[F(S^*)-F(S_t)].
$$

Iterating from $F(S_0)=0$ gives

$$
F(S^*)-F(S_b)
\le
\left(1-\frac{1}{b}\right)^bF(S^*)
\le
e^{-1}F(S^*).
$$

Rearranging yields the guarantee. It is a worst-case statement, not a claim that greedy is always exactly optimal.

## Uncertainty sampling

The simplest acquisition selects the input with greatest uncertainty. For GP regression, one may choose

$$
x_{n+1}
=
\arg\max_{x\in\mathcal{U}}
\sigma_f^2(x),
$$

where $\mathcal{U}$ is the unlabeled pool and $\sigma_f^2$ is latent posterior variance.

Under homoscedastic Gaussian noise, maximizing latent variance also maximizes one-point information gain because

$$
\frac{1}{2}
\log\left(1+\frac{\sigma_f^2(x)}{\sigma_n^2}\right)
$$

is increasing in $\sigma_f^2(x)$.

Under heteroscedastic noise, the equivalence fails. Maximizing total predictive variance

$$
\sigma_f^2(x)+\sigma_n^2(x)
$$

can repeatedly query a region that is uncertain only because it is noisy. Information gain discounts that region through $\sigma_f^2(x)/\sigma_n^2(x)$.

This corrects a common intuition: active learning should target uncertainty that the observation can reduce, not uncertainty in general.

## Classification

For a classifier with posterior predictive probabilities

$$
p(y=c\mid\mathbf{x},\mathcal{D}),
$$

predictive-entropy sampling chooses

$$
x_{n+1}
=
\arg\max_{x\in\mathcal{U}}
H[y\mid\mathbf{x},\mathcal{D}],
$$

where

$$
H[y\mid\mathbf{x},\mathcal{D}]
=
-\sum_{c=1}^{K}
p(y=c\mid\mathbf{x},\mathcal{D})
\log p(y=c\mid\mathbf{x},\mathcal{D}).
$$

Entropy is largest when class probabilities are diffuse. Yet diffuse probabilities can arise because the label is intrinsically ambiguous, even when every plausible model agrees.

## Bayesian active learning by disagreement

**Bayesian active learning by disagreement (BALD)** isolates epistemic disagreement by measuring

$$
I(y;\boldsymbol{\theta}\mid\mathbf{x},\mathcal{D}).
$$

Using the entropy identity,

$$
\begin{aligned}
I(y;\boldsymbol{\theta}\mid\mathbf{x},\mathcal{D})
={}&
H[y\mid\mathbf{x},\mathcal{D}] \\
&-
\mathbb{E}_{p(\boldsymbol{\theta}\mid\mathcal{D})}
H[y\mid\mathbf{x},\boldsymbol{\theta}].
\end{aligned}
$$

The first term is total predictive uncertainty. The second is the expected ambiguity within one parameter setting. Their difference is disagreement between plausible models.

With posterior samples $\boldsymbol{\theta}^{(1)},\ldots,\boldsymbol{\theta}^{(S)}$, compute

$$
\bar{\mathbf{p}}
=
\frac{1}{S}
\sum_{s=1}^{S}
\mathbf{p}^{(s)},
$$

where $p_c^{(s)}=p(y=c\mid\mathbf{x},\boldsymbol{\theta}^{(s)})$. Then

$$
\widehat{\operatorname{BALD}}(\mathbf{x})
=
H(\bar{\mathbf{p}})
-
\frac{1}{S}
\sum_{s=1}^{S}H(\mathbf{p}^{(s)}).
$$

If each model confidently predicts a different class, the first entropy is high and the second is low, giving a high BALD score. If every model gives the same uncertain distribution, both terms are high and the score is low.

BALD is especially common in classification because entropy is easy to compute there. The mutual-information definition itself applies more generally.

## Transductive active learning

Standard active learning often seeks a model that performs well across the whole input domain. **Transductive active learning** instead focuses on a known target set $T$.

A student may be able to study many topics but care specifically about questions likely to appear on an exam. A sensor network may have many possible measurement sites but care about predicting only a critical region.

Let $F_T$ be latent values at target inputs and let $Y_x$ be a candidate observation. An information-based acquisition is

$$
a_T(x)
=I(F_T;Y_x\mid\mathcal{D}_n).
$$

For a Gaussian model,

$$
I(F_T;Y_x\mid\mathcal{D}_n)
=
H(F_T\mid\mathcal{D}_n)
-
H(F_T\mid\mathcal{D}_n,Y_x).
$$

A query can be valuable even when it lies outside the target set, provided the kernel or model couples it strongly to target predictions.

For a target set and a batch of candidate observations $S$, use

$$
I(F_T;Y_S\mid\mathcal{D}_n).
$$

Submodularity and greedy guarantees require their own assumptions in this targeted setting. They should be verified rather than inherited automatically from the global GP case.

## Practical concerns

An acquisition is only as useful as its model uncertainty. Common failure modes include:

- a misspecified kernel or likelihood gives confident extrapolation
- approximate posteriors understate epistemic uncertainty
- the unlabeled pool differs from the deployment distribution
- queried labels are delayed, noisy, or have unequal costs
- batch queries are redundant because they were scored independently
- repeatedly adapting to one evaluation set leaks information into assessment

Cost-sensitive selection can maximize information per unit cost. Batch acquisition should account for joint information. Stopping can be based on budget, marginal utility, target uncertainty, or decision quality.

The pharmaceutical and classification motivations, GP planning property, Gaussian information calculation, submodularity proof, greedy guarantee, BALD derivation, and target-set construction preserve the full teaching sequence of the original active-learning note. The query settings and the heteroscedastic-noise boundary fill gaps in that treatment.
