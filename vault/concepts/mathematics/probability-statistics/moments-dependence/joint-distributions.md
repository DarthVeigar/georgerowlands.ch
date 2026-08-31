---
title: Joint Distributions
type: concept
created: 2026-07-03
updated: 2026-07-28
tags: [math, probability]
status: draft
sources: ["src:1658776363"]
---

# Joint distributions

A single [[random-variables|random variable]] answers questions about one quantity. A **joint distribution** describes several at once, capturing not only how each behaves but **how they relate**. It is the probability structure of a **random vector** $\mathbf{X} = (X_1, \ldots, X_n)$, and it is what lets us ask things like "is the person under 30 **and** taller than 1.8m?".

## Discrete joint distributions

For two discrete variables $X, Y$, the **joint probability mass function** gives the probability of each pair of values (read the comma as "and"):

$$
p(x, y) = \mathbb{P}(X = x,\, Y = y)
$$

This is a table over the grid $W_X \times W_Y$, and its entries sum to one. The **joint CDF** accumulates it, $F(x,y) = \mathbb{P}(X \leq x, Y \leq y) = \sum_{x' \leq x}\sum_{y' \leq y} p(x', y')$. For $n$ variables the same holds over the Cartesian product, with $\sum p(x_1, \ldots, x_n) = 1$ (the value-events partition $\Omega$, so [[probability-spaces|countable additivity]] applies).

:::example Two coins
Two [[independence|independent]] fair coins have four equally likely outcomes, so every cell is $\tfrac14$:

| $X \backslash Y$ | 0 | 1 |
| --- | --- | --- |
| **0** | 1/4 | 1/4 |
| **1** | 1/4 | 1/4 |

Contrast the joint distribution of $(X, X)$ (the same coin twice), where the variables are forced to agree:

| $X \backslash X$ | 0 | 1 |
| --- | --- | --- |
| **0** | 1/2 | 0 |
| **1** | 0 | 1/2 |

Same variable $X$, but very different joints. The off-diagonal zeros encode "$X$ cannot be both 0 and 1".
:::

## Transforming several random variables

A function of several variables creates a new random variable from their joint outcome. If

$$
Z = g(X,Y),
$$

then its PMF is obtained by collecting the joint probability of every pair that maps to $z$:

$$
p_Z(z) = \sum_{x \in W_X}\sum_{y \in W_Y} p(x,y)\,\mathbb{1}[g(x,y)=z].
$$

This is the multivariable version of [[random-variables#transforming-random-variables|transforming a random variable]]. The joint distribution matters because it determines how much probability lies on each level set of $g$.

:::example Sum of two coin flips
Let $X$ and $Y$ be independent fair-coin indicators, and let $Z=X+Y$. Then

$$
p_Z(z)=
\begin{cases}
\tfrac14 & z=0, \\
\tfrac12 & z=1, \\
\tfrac14 & z=2, \\
0 & \text{otherwise}.
\end{cases}
$$

The middle outcome has two preimages, $(0,1)$ and $(1,0)$, so their probabilities add. The joint distribution of $(X,Z)$ is

| $X \backslash Z$ | 0 | 1 | 2 |
| --- | --- | --- | --- |
| **0** | 1/4 | 1/4 | 0 |
| **1** | 0 | 1/4 | 1/4 |
:::

## Marginal distributions

To recover the distribution of one variable from the joint, sum out the others. This **marginal distribution** (the **sum rule** or **marginalization**) is the random-variable version of the [[conditional-probability|law of total probability]]:

$$
p_X(x) = \sum_{y \in W_Y} p(x, y)
$$

Collapsing the table onto the $X$ axis discards all information about $Y$. Crucially the arrow only runs one way: the joint determines every marginal, but the **marginals do not determine the joint**. The two coins $(X, Y)$ and the copy $(X, X)$ above have identical marginals ($\tfrac12, \tfrac12$ each) yet different joints, because the marginals cannot see the dependence between the variables.

## Conditional distributions and the product rule

Fixing $Y = y$ and renormalizing gives the **conditional PMF**, exactly the [[conditional-probability]] definition lifted to variables:

$$
p_{X \mid Y}(x \mid y) = \frac{p(x, y)}{p_Y(y)}, \qquad p_Y(y) > 0
$$

Rearranging is the **product rule** for distributions, and iterating it is the **chain rule**, the analogues of $\mathbb{P}(A \cap B) = \mathbb{P}(A \mid B)\mathbb{P}(B)$:

$$
p(x, y) = p_{X\mid Y}(x \mid y)\,p_Y(y), \qquad p(x_1, \ldots, x_n) = p(x_1)\,p(x_2 \mid x_1)\cdots p(x_n \mid x_1, \ldots, x_{n-1})
$$

This is how complex models are built: specify one marginal and a chain of conditionals rather than the whole joint at once.

## Independence

Two variables are **independent** exactly when the joint factorizes into the product of marginals for all values (see [[independence]]):

$$
p(x, y) = p_X(x)\,p_Y(y) \qquad \text{(and } p(x_1, \ldots, x_n) = \prod_i p_{X_i}(x_i) \text{ in general)}
$$

The two fair coins satisfy this ($\tfrac14 = \tfrac12 \cdot \tfrac12$), so they are independent. But if $Y = X + 1$, the joint puts mass $\tfrac12$ on $(0,1)$ while $p_X(0)p_Y(1) = \tfrac12 \cdot \tfrac12 = \tfrac14$, so it does **not** factorize and the variables are dependent.

**Conditional independence** relaxes this to hold only once a third variable is known:

$$
p_{X,Y \mid Z}(x, y \mid z) = p_{X \mid Z}(x \mid z)\,p_{Y \mid Z}(y \mid z)
$$

meaning that given $Z$, learning $Y$ says nothing more about $X$. This is the structural assumption behind Bayesian networks and the Naive Bayes classifier: a huge joint $p(x_1, \ldots, x_n)$ collapses into small conditional pieces by assuming each variable depends directly only on a few "parents".

## Expectation over a joint distribution

Expectation is only defined for a single random variable, so to average a function of several we apply it to the new variable $\varphi(X_1, \ldots, X_n)$, weighting by the joint (a multivariate [[expectation|LOTUS]]):

$$
\mathbb{E}[\varphi(X_1, \ldots, X_n)] = \sum_{x_1, \ldots, x_n} \varphi(x_1, \ldots, x_n)\,p(x_1, \ldots, x_n)
$$

Choosing $\varphi(x, y) = xy$ recovers $\mathbb{E}[XY]$, the quantity behind [[covariance]]. Choosing $\varphi = x_i$ recovers a marginal mean. For two dice, $\mathbb{E}[X + Y] = 7$ drops out of this sum, matching $\mathbb{E}[X] + \mathbb{E}[Y]$ by linearity.

## Continuous joint distributions

For continuous variables the joint PMF becomes a **joint density** $f(x_1, \ldots, x_n)$, and probabilities of regions are integrals rather than sums:

$$
\mathbb{P}\big((X_1, \ldots, X_n) \in A\big) = \int_A f(x_1, \ldots, x_n)\,dx_1 \cdots dx_n
$$

Everything above carries over with integrals in place of sums. **Marginal densities** integrate out the other variables, $f_X(x) = \int_{-\infty}^{\infty} f(x, y)\,dy$, and independence is again factorization, $f(x, y) = f_X(x) f_Y(y)$.

:::example Uniform square vs uniform disk
![The square has the same vertical slice length everywhere, while the disk has shorter vertical slices near the left and right edges. The marginal density of x is proportional to the vertical slice length.|620](../../../../assets/joint-distributions/square-vs-disk.svg)

A point uniform on the unit **square** $[0,1]^2$ has density $f(x,y) = 1$. Its marginals are $f_X(x) = \int_0^1 1\,dy = 1$ and likewise for $Y$, and since $1 = f_X(x) f_Y(y)$, the coordinates are **independent**.

A point uniform on the unit **disk** has density $f(x,y) = \tfrac1\pi$ inside $x^2 + y^2 \leq 1$. Now the marginal is a semicircle,

$$
f_X(x) = \int_{-\sqrt{1-x^2}}^{\sqrt{1-x^2}} \frac{1}{\pi}\,dy = \frac{2}{\pi}\sqrt{1 - x^2}
$$

concentrated near the center. Here $f(x,y) \neq f_X(x)f_Y(y)$, so the coordinates are **dependent**: knowing $X$ is near $1$ forces $Y$ near $0$. The geometry of the region couples them even though every point is equally likely.
:::

The most important continuous joint distribution, and the one that stays tractable for large $n$, is the [[multivariate-gaussian]], where the whole dependence structure is carried by a single covariance matrix.
