---
title: Expectation
type: concept
created: 2026-07-03
updated: 2026-07-03
tags: [math, probability]
status: draft
sources: ["src:a18d1c4d20"]
---

# Expectation

The **expectation** (or **mean**, or **expected value**) of a [[random-variables|random variable]] summarizes its central tendency in a single number: the **weighted average** of its values, each weighted by its probability. For a discrete $X$ with values in $W$,

$$
\mathbb{E}[X] = \sum_{x \in W} x\,\mathbb{P}(X = x) = \sum_{\omega \in \Omega} X(\omega)\,\mathbb{P}(\{\omega\})
$$

The reading is long-run: repeat the experiment many times and the arithmetic average of the results converges to $\mathbb{E}[X]$ (this is the [[law-of-large-numbers]]). It answers "on average, what do we observe?".

:::example
For a fair die, $\mathbb{E}[X] = \tfrac16(1 + 2 + \cdots + 6) = 3.5$, an average that is not itself an attainable value. For the gambling game (lose 1 on 1-3, 0 on 4, win 2 on 5-6), $\mathbb{E}[X] = (-1)\tfrac36 + 0\cdot\tfrac16 + 2\cdot\tfrac26 = \tfrac16$, a small edge per play. And for the indicator of an event, $\mathbb{E}[\mathbf{1}_A] = 1\cdot\mathbb{P}(A) + 0\cdot\mathbb{P}(A^c) = \mathbb{P}(A)$: expectation generalizes probability.
:::

For a continuous $X$ with density $f$, sums become integrals:

$$
\mathbb{E}[X] = \int_{-\infty}^{\infty} x\, f(x)\,dx
$$

To keep this well-defined when $X$ has both signs, split into positive and negative parts $X = X_+ - X_-$. The mean is defined as $\mathbb{E}[X_+] - \mathbb{E}[X_-]$ provided $\mathbb{E}[|X|] = \mathbb{E}[X_+] + \mathbb{E}[X_-] < \infty$ (otherwise the difference could be $\infty - \infty$). The means of the named distributions ($p$ for [[bernoulli-distribution|Bernoulli]], $np$ for [[binomial-distribution|binomial]], $\lambda$ for [[poisson-distribution|Poisson]], $1/p$ for [[geometric-distribution|geometric]], $\tfrac{a+b}{2}$ for [[uniform-distribution|uniform]], $1/\lambda$ for [[exponential-distribution|exponential]]) all specialize this definition.

## Law of the unconscious statistician

To average a *function* of $X$, say $g(X)$, we do not need the distribution of $g(X)$ at all. The **law of the unconscious statistician** (LOTUS) reuses the distribution of $X$:

$$
\mathbb{E}[g(X)] = \sum_{x} g(x)\,\mathbb{P}(X = x) \qquad \text{or} \qquad \mathbb{E}[g(X)] = \int_{-\infty}^{\infty} g(x)\, f(x)\,dx
$$

:::proof (discrete)
Group the outcomes by the value $y = g(x)$:

$$
\sum_x g(x)\mathbb{P}(X=x) = \sum_y \sum_{x: g(x)=y} y\,\mathbb{P}(X=x) = \sum_y y\,\mathbb{P}(g(X) = y) = \mathbb{E}[g(X)]
$$
:::

The most-used case is $g(x) = x^2$, giving $\mathbb{E}[X^2]$, which feeds the [[variance]].

## Linearity

The single most useful property: expectation is **linear**, and this needs **no independence**, the variables may be arbitrarily dependent.

$$
\mathbb{E}\Big[\sum_{i=1}^n \lambda_i X_i\Big] = \sum_{i=1}^n \lambda_i\,\mathbb{E}[X_i]
$$

:::proof
The base case $\mathbb{E}[\lambda X] = \lambda\mathbb{E}[X]$ is the definition with $\lambda$ pulled out. For the step, $\mathbb{E}[\sum_{i=1}^{k+1}\lambda_i X_i] = \mathbb{E}[\sum_{i=1}^{k}\lambda_i X_i] + \mathbb{E}[\lambda_{k+1}X_{k+1}]$, since expectation of a sum of two variables is the sum of expectations (regroup the joint sum), and the induction hypothesis finishes it.
:::

Linearity is what makes the [[binomial-distribution|binomial]] mean trivial: writing $X = X_1 + \cdots + X_n$ as a sum of Bernoulli indicators, $\mathbb{E}[X] = \sum \mathbb{E}[X_i] = np$, with no need for the binomial formula and no independence assumption.

## Monotonicity

Expectation preserves order: if one variable never exceeds another, neither do their means.

$$
X \leq Y \text{ almost surely} \implies \mathbb{E}[X] \leq \mathbb{E}[Y]
$$

This follows from linearity applied to $Z = Y - X \geq 0$, which has $\mathbb{E}[Z] \geq 0$.

## The tailsum formula

For a **non-negative integer** variable, expectation can be summed over thresholds instead of values:

$$
\mathbb{E}[X] = \sum_{k=1}^{\infty} \mathbb{P}(X \geq k)
$$

The intuition: each unit of $X$ contributes $1$ to the count $\mathbb{P}(X \geq k)$ for every threshold $k$ it clears, so adding the tail probabilities re-adds up the value. Formally, write $x = \sum_{k=1}^{x} 1$ inside the definition and swap the order of summation:

$$
\mathbb{E}[X] = \sum_{m} m\,\mathbb{P}(X = m) = \sum_m \sum_{k=1}^{m}\mathbb{P}(X=m) = \sum_{k=1}^{\infty}\sum_{m \geq k}\mathbb{P}(X=m) = \sum_{k=1}^{\infty}\mathbb{P}(X \geq k)
$$

The continuous analogue integrates the **survival function**, $\mathbb{E}[X] = \int_0^\infty \mathbb{P}(X > x)\,dx = \int_0^\infty (1 - F(x))\,dx$. This gives the cleanest [[geometric-distribution|geometric]] mean: $\sum_{k\geq 1}(1-p)^{k-1} = 1/p$.

## Products under independence

Expectation does **not** split over products in general, but it does when the variables are [[independence|independent]]:

$$
X, Y \text{ independent} \implies \mathbb{E}[XY] = \mathbb{E}[X]\,\mathbb{E}[Y]
$$

:::proof
With independence the joint mass factorizes, $p_{X,Y}(x,y) = p_X(x)p_Y(y)$, so the double sum separates:

$$
\mathbb{E}[XY] = \sum_x \sum_y xy\, p_X(x)p_Y(y) = \Big(\sum_x x\,p_X(x)\Big)\Big(\sum_y y\,p_Y(y)\Big) = \mathbb{E}[X]\mathbb{E}[Y]
$$

The same argument gives $\mathbb{E}[g_1(X)g_2(Y)] = \mathbb{E}[g_1(X)]\mathbb{E}[g_2(Y)]$ for functions of independent variables.
:::

The converse is **false**: $\mathbb{E}[XY] = \mathbb{E}[X]\mathbb{E}[Y]$ can hold by coincidence without independence (this is the difference between uncorrelated and independent, see [[covariance]]).

## Moments and what the mean misses

The quantities $\mathbb{E}[X^n]$ are the **moments** of $X$. The mean is the first moment, and on its own it captures only the center: two very different distributions (say a [[uniform-distribution|uniform]] and a [[normal-distribution|normal]]) can share a mean while differing in spread and shape. Higher moments recover more, starting with $\mathbb{E}[X^2]$, which combines with the mean to give the [[variance]]. A first useful bound between the first two moments is $\mathbb{E}[X^2] \geq (\mathbb{E}[X])^2$, which is exactly what makes variance non-negative.
