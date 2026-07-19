---
title: Independence
type: concept
created: 2026-07-03
updated: 2026-07-03
tags: [math, probability]
status: draft
sources: ["src:8d450ba905", "src:da315f8e56"]
---

# Independence

Knowing that an event $B$ occurred usually changes the probability of another event $A$, as [[conditional-probability]] makes precise. Sometimes it does not: the information in $B$ leaves $A$ exactly as likely as before. Then $A$ and $B$ are **(stochastically) independent**. Formally this is $\mathbb{P}(A \mid B) = \mathbb{P}(A)$, but substituting the definition of the conditional gives the symmetric, division-free form that is taken as the definition:

$$
\mathbb{P}(A \cap B) = \mathbb{P}(A)\,\mathbb{P}(B)
$$

The joint probability factorizes into the product of the individual ones. This form is preferred because it needs no $\mathbb{P}(B) \neq 0$ and it is visibly symmetric: if $A$ is independent of $B$ then $B$ is independent of $A$. Dividing by $\mathbb{P}(A)$ instead recovers $\mathbb{P}(B \mid A) = \mathbb{P}(B)$, the same statement from the other side.

:::example Two coins
Toss two fair coins and let $A$ be "coin 1 heads" and $B$ "coin 2 heads". Each has probability $\tfrac{1}{2}$, and knowing coin 1 tells you nothing about coin 2:

$$
\mathbb{P}(A \mid B) = \frac{\mathbb{P}(A \cap B)}{\mathbb{P}(B)} = \frac{1/4}{1/2} = \frac{1}{2} = \mathbb{P}(A)
$$

Because they are independent, the joint probability is just the product, $\mathbb{P}(A \cap B) = \tfrac{1}{2}\cdot\tfrac{1}{2} = \tfrac{1}{4}$.
:::

## Independence of several events

With more than two events, independence must hold for **every** sub-collection, not just pairs. A finite family $A_1, \ldots, A_n$ is **independent** if for every subset $J \subseteq \{1, \ldots, n\}$ with $|J| \geq 2$,

$$
\mathbb{P}\Big(\bigcap_{j \in J} A_j\Big) = \prod_{j \in J} \mathbb{P}(A_j)
$$

For three events this is four separate conditions: the three pairwise products **and** the triple product. Pairwise independence alone is strictly weaker, it does not imply the triple condition, so all subsets must be checked.

:::example Pairwise and mutual independence
Roll two fair dice, a Laplace experiment (see [[probability-spaces]]) with $|\Omega| = 36$. Define $A$ as "first die even", $B$ as "second die odd", and $C$ as "both dice $\leq 2$". The single probabilities are $\mathbb{P}(A) = \mathbb{P}(B) = \tfrac{1}{2}$ and $\mathbb{P}(C) = \tfrac{4}{36} = \tfrac{1}{9}$. Checking every subset:

| Events | Probability | Product | Independent? |
| --- | --- | --- | --- |
| $A \cap B$ | $\tfrac{9}{36} = \tfrac14$ | $\tfrac12\cdot\tfrac12 = \tfrac14$ | yes |
| $A \cap C$ | $\tfrac{2}{36} = \tfrac1{18}$ | $\tfrac12\cdot\tfrac19 = \tfrac1{18}$ | yes |
| $B \cap C$ | $\tfrac{2}{36} = \tfrac1{18}$ | $\tfrac12\cdot\tfrac19 = \tfrac1{18}$ | yes |
| $A \cap B \cap C$ | $\tfrac{1}{36}$ | $\tfrac12\cdot\tfrac12\cdot\tfrac19 = \tfrac1{36}$ | yes |

All four hold, so $A$, $B$, $C$ are (mutually) independent, even though the link between "small values" and parity is not obvious. Now add $D$: the dice sum to at most 3, with $D = \{(1,1),(1,2),(2,1)\}$ and $\mathbb{P}(D) = \tfrac{3}{36} = \tfrac{1}{12}$. It is independent of none of them:

| Events | Probability | Product | Independent? |
| --- | --- | --- | --- |
| $A \cap D$ | $\tfrac{1}{36}$ | $\tfrac12\cdot\tfrac1{12} = \tfrac1{24}$ | no |
| $B \cap D$ | $\tfrac{1}{36}$ | $\tfrac12\cdot\tfrac1{12} = \tfrac1{24}$ | no |
| $C \cap D$ | $\tfrac{3}{36}$ | $\tfrac19\cdot\tfrac1{12} = \tfrac1{108}$ | no |

:::

## Physical vs stochastic independence

Stochastic independence is about numbers, not physics. Two events from the **same** physical roll can be independent, and physically separate ones can be dependent. What matters is only whether the product rule holds.

:::example Same roll, still independent
Throw two dice and let $A$ be "first die even" ($\mathbb{P}(A) = \tfrac{18}{36}$) and $B$ be "the two dice sum to 7" ($\mathbb{P}(B) = \tfrac{6}{36}$). They share the same physical experiment, yet

$$
\mathbb{P}(A \cap B) = \tfrac{3}{36} = \tfrac{1}{12} = \tfrac{18}{36}\cdot\tfrac{6}{36} = \mathbb{P}(A)\,\mathbb{P}(B)
$$

so they are independent. Change the target to "sum to 6" ($C$, with 5 outcomes) and independence breaks: $\mathbb{P}(A \cap C) = \tfrac{2}{36} = \tfrac{1}{18}$ but $\mathbb{P}(A)\mathbb{P}(C) = \tfrac{18}{36}\cdot\tfrac{5}{36} = \tfrac{5}{72}$. The reason is balance: among the six ways to sum to 7 the first die is even in exactly half, so parity carries no information, but among the five ways to sum to 6 the first die is even in only two, so parity does matter.
:::

## Conditional independence

True independence is rare in practice, because events often share a common cause. A weaker and far more useful notion is **conditional independence**: $A$ and $B$ are independent **once $C$ is known**. Formally,

$$
\mathbb{P}(A \cap B \mid C) = \mathbb{P}(A \mid C)\,\mathbb{P}(B \mid C)
$$

or equivalently $\mathbb{P}(A \mid B \cap C) = \mathbb{P}(A \mid C)$ when $\mathbb{P}(B \cap C) > 0$: given $C$, further knowing $B$ adds nothing about $A$. Events can be dependent overall yet conditionally independent, which is the backbone of models like the Naive Bayes classifier and of causal reasoning, where variables are treated as independent given their direct causes.

:::example Shoe size and reading ability
For a random child let $A$ be "large shoe size" and $B$ "high reading ability". These are **positively correlated**: bigger feet suggest an older child, and older children read better, so $\mathbb{P}(A \cap B) \neq \mathbb{P}(A)\,\mathbb{P}(B)$. But condition on age, say $C$ = "the child is 10". Among ten-year-olds, shoe size says nothing about reading:

$$
\mathbb{P}(A \cap B \mid C) = \mathbb{P}(A \mid C)\,\mathbb{P}(B \mid C)
$$

Age is a **confounder** creating a spurious correlation between shoe size and reading, which vanishes once we hold age fixed.
:::

## Simpson's paradox

Confounders can do something more alarming than weaken an association: they can **reverse** it. **Simpson's paradox** is when a trend that holds in every subgroup of the data flips direction once the subgroups are pooled. The same numbers then support opposite conclusions, depending only on whether you look stratified or aggregated.

:::example Two kidney-stone treatments
A classic medical study compared treatment A (open surgery) against treatment B (a less invasive procedure) on kidney stones, split by stone size:

| Group | Treatment A | Treatment B |
| --- | --- | --- |
| Small stones | **93%** (81/87) | 87% (234/270) |
| Large stones | **73%** (192/263) | 69% (55/80) |
| **Both combined** | 78% (273/350) | **83%** (289/350) |

Treatment A wins on small stones **and** on large stones, yet loses overall. A doctor reading the rows would prescribe A. A doctor reading only the bottom line would prescribe B. Here the stakes are recovery from surgery, so the wrong reading of the same data is dangerous.
:::

### Why it happens

An overall rate is not the average of the subgroup rates, it is a **weighted average**, and the weights are how many cases fall in each subgroup. By the [[conditional-probability|law of total probability]], with $R$ = recovery, $T$ = treatment, and the confounder $S$ = stone size,

$$
\mathbb{P}(R \mid T) = \mathbb{P}(R \mid T, \text{small})\,\mathbb{P}(\text{small} \mid T) + \mathbb{P}(R \mid T, \text{large})\,\mathbb{P}(\text{large} \mid T)
$$

The two treatments are weighted completely differently: treatment A was given mostly to **large** stones ($263/350 \approx 75\%$ of its cases), treatment B mostly to **small** ones ($270/350 \approx 77\%$). Large stones recover less often whichever treatment is used, so A's average is dragged down toward its large-stone rate while B's is lifted toward its small-stone rate. That gap in the weights is enough to outweigh A's per-group advantage.

At bottom this is just the fact that **rates do not add like fractions**. Even when

$$
\frac{a_1}{b_1} > \frac{c_1}{d_1} \quad\text{and}\quad \frac{a_2}{b_2} > \frac{c_2}{d_2},
$$

it does **not** follow that $\dfrac{a_1 + a_2}{b_1 + b_2} > \dfrac{c_1 + c_2}{d_1 + d_2}$. The pooled fraction is a mediant, and its value depends on the denominators (the group sizes), not only on the individual ratios.

### Resolving it: which view is right?

The paradox is not a contradiction in the data, it is a question the data alone cannot answer: **should you stratify or aggregate?** That depends on the causal story, specifically on whether $S$ is a **confounder**, a variable influencing both the treatment chosen and the outcome.

![Stone size is a confounder: it influences both which treatment is chosen and the chance of recovery, so it must be held fixed to compare treatments fairly.|430](../../../../assets/independence/confounder-dag.svg)

Because stone size affects both the treatment assignment and the recovery chance, comparing raw treatment totals mixes the effect of the treatment with the effect of severity. To isolate the treatment you must **hold the confounder fixed**, that is compare within each stone-size group, which points to treatment A. A blunt sanity check makes it obvious: if you have a small stone you prefer A, and if you have a large stone you prefer A, and you must have one or the other, so you always prefer A.

Aggregation is not always wrong, though. If there were no confounder, or if the grouping variable were itself part of what you want to average over, the pooled number is the right one. The lesson is that a rate can be read two ways, and only the data-generating process, not the numbers alone, tells you which reading answers your question.

## Probabilistic vs stochastic

A terminology note, since the two words are often blurred. **Probabilistic** describes anything governed by chance rather than determinism. **Stochastic** more specifically describes a system that evolves over time or stages, each step carrying a random component. That is why we speak of stochastic **processes** (multi-step random systems) and of **stochastic** independence: the outcome of one stage in a sequence not influencing the others.
