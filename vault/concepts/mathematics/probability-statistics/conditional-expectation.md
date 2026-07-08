---
title: Conditional Expectation
type: concept
created: 2026-07-03
updated: 2026-07-03
tags: [math, probability]
status: draft
sources: ["src:a18d1c4d20"]
---

# Conditional expectation

Just as [[conditional-probability]] updates a probability once we learn an event, **conditional expectation** updates a mean once we learn the value of another variable. Given $Y = y$, the conditional expectation of $X$ is its average under the conditional distribution:

$$
\mathbb{E}[X \mid Y = y] = \sum_x x\,\mathbb{P}(X = x \mid Y = y)
$$

(with an integral against the conditional density in the continuous case). The key subtlety: this is a **number** for each fixed $y$, but as $y$ ranges over the values of $Y$ it becomes a **function of $Y$**, hence itself a [[random-variables|random variable]], written $\mathbb{E}[X \mid Y]$.

:::example Gambling game by parity
Take the game (lose 1 on 1-3, 0 on 4, win 2 on 5-6) and let $Y$ indicate an even roll. Given even ($\{2,4,6\}$), the values $-1, 0, 2$ are equally likely, so $\mathbb{E}[X \mid Y = 1] = \tfrac13(-1 + 0 + 2) = \tfrac13$. Given odd ($\{1,3,5\}$), the values are $-1, -1, 2$, so $\mathbb{E}[X \mid Y = 0] = 0$.
:::

## Law of total expectation

Since $\mathbb{E}[X \mid Y]$ is a random variable, we can take *its* expectation, and it returns the plain mean. This is the **law of total expectation** (the **tower property** or **iterated expectation**):

$$
\mathbb{E}\big[\mathbb{E}[X \mid Y]\big] = \mathbb{E}[X]
$$

Intuitively, to get a population average you can first average within each subgroup (each value of $Y$), then average those subgroup means weighted by the subgroup sizes. In the example, $\tfrac13\cdot\tfrac12 + 0\cdot\tfrac12 = \tfrac16$, recovering $\mathbb{E}[X]$.

:::proof
$$
\mathbb{E}[\mathbb{E}[X \mid Y]] = \sum_y \Big(\sum_x x\,\mathbb{P}(X=x \mid Y=y)\Big)\mathbb{P}(Y=y) = \sum_x x \sum_y \mathbb{P}(X=x, Y=y) = \sum_x x\,\mathbb{P}(X=x) = \mathbb{E}[X]
$$

using $\mathbb{P}(X=x \mid Y=y)\mathbb{P}(Y=y) = \mathbb{P}(X=x, Y=y)$ and then summing out $y$ (the law of total probability from [[conditional-probability]]).
:::

:::example Random sum
Flip a coin $N$ times where $N \sim \mathrm{Poi}(\lambda)$ is itself random, and let $S = \sum_{i=1}^N X_i$ count heads with each $X_i \sim \mathrm{Ber}(p)$. Conditioning on $N$, $\mathbb{E}[S \mid N] = Np$, so by the tower property

$$
\mathbb{E}[S] = \mathbb{E}[Np] = p\,\mathbb{E}[N] = p\lambda
$$
:::

## Law of total variance

Variance decomposes the same way, into variation *within* groups plus variation *between* group means. This is the **law of total variance** (**Eve's law**):

$$
\mathrm{Var}(X) = \underbrace{\mathbb{E}\big[\mathrm{Var}(X \mid Y)\big]}_{\text{within-group}} + \underbrace{\mathrm{Var}\big(\mathbb{E}[X \mid Y]\big)}_{\text{between-group}}
$$

:::proof
From $\mathrm{Var}(X \mid Y) = \mathbb{E}[X^2 \mid Y] - (\mathbb{E}[X \mid Y])^2$ and the tower property $\mathbb{E}[X^2] = \mathbb{E}[\mathbb{E}[X^2 \mid Y]]$,

$$
\mathrm{Var}(X) = \mathbb{E}[X^2] - (\mathbb{E}[X])^2 = \mathbb{E}\big[\mathrm{Var}(X \mid Y) + (\mathbb{E}[X\mid Y])^2\big] - (\mathbb{E}[\mathbb{E}[X\mid Y]])^2
$$

The last two terms are exactly $\mathrm{Var}(\mathbb{E}[X \mid Y])$, leaving $\mathbb{E}[\mathrm{Var}(X\mid Y)] + \mathrm{Var}(\mathbb{E}[X\mid Y])$.
:::

:::example Random sum, continued
With $\mathbb{E}[S \mid N] = Np$ and $\mathrm{Var}(S \mid N) = Np(1-p)$, and using $\mathbb{E}[N] = \mathrm{Var}(N) = \lambda$ for the [[poisson-distribution|Poisson]],

$$
\mathrm{Var}(S) = \mathbb{E}[Np(1-p)] + \mathrm{Var}(Np) = p(1-p)\lambda + p^2\lambda = \lambda p
$$

So $\mathbb{E}[S] = \mathrm{Var}(S) = \lambda p$: the random sum of Bernoullis is itself Poisson.
:::
