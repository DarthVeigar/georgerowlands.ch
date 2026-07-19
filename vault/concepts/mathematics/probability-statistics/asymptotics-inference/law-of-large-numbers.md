---
title: Law of Large Numbers
type: concept
created: 2026-07-03
updated: 2026-07-03
tags: [math, probability, theory]
status: draft
sources: ["src:bec9bf0412"]
---

# Law of large numbers

The **law of large numbers** (LLN) is the reason averaging works. Individual outcomes of a random experiment stay unpredictable no matter how long we watch, yet their **average settles down** to a fixed value as the number of trials grows. Flip a biased coin ($p = 0.7$) once and you learn almost nothing; flip it a thousand times and the fraction of heads sits reliably near $0.7$.

Given i.i.d. [[random-variables|random variables]] $X_1, X_2, \ldots$ with mean $\mu = \mathbb{E}[X_1]$, form the running **sample mean**

$$
\bar S_n = \frac{1}{n}\sum_{i=1}^n X_i
$$

The LLN says $\bar S_n \to \mu$. It comes in two strengths, differing in the mode of [[convergence-of-random-variables|convergence]].

## Weak and strong laws

The **weak law** (WLLN) is convergence **in probability**: for every $\varepsilon > 0$,

$$
\lim_{n\to\infty} \mathbb{P}\big(|\bar S_n - \mu| \geq \varepsilon\big) = 0
$$

The chance that the sample mean sits more than $\varepsilon$ from the true mean vanishes with more data. (Only $\mathbb{E}[X_1]$ needs to be finite; being i.i.d., all the $X_i$ share it.)

The **strong law** (SLLN) upgrades this to **almost sure** convergence: the sample-mean sequence itself converges to $\mu$ for almost every outcome,

$$
\mathbb{P}\Big(\lim_{n\to\infty} \bar S_n = \mu\Big) = 1
$$

The weak law allows rare large deviations to keep reappearing; the strong law rules them out eventually, along any single run.

:::proof Weak law via Chebyshev
When the variance $\sigma^2 = \mathrm{Var}(X_1)$ is finite, the sample mean has variance $\mathrm{Var}(\bar S_n) = \sigma^2/n$ (see [[variance]]). Chebyshev's inequality (from [[concentration-inequalities]]) then bounds the deviation directly:

$$
\mathbb{P}\big(|\bar S_n - \mu| \geq \varepsilon\big) \leq \frac{\mathrm{Var}(\bar S_n)}{\varepsilon^2} = \frac{\sigma^2}{n\,\varepsilon^2} \xrightarrow{n\to\infty} 0
$$

The shrinking variance is the whole engine: averaging independent noise cancels it at rate $1/n$.
:::

:::example How many flips?
For a coin with $p = 0.7$, how many flips make the observed frequency within $0.05$ of $0.7$ with good confidence? With $\sigma^2 = p(1-p) = 0.21$, Chebyshev gives

$$
\mathbb{P}(|\bar S_n - 0.7| \geq 0.05) \leq \frac{0.21}{n\,(0.05)^2} = \frac{84}{n}
$$

so $n = 1000$ already caps the chance of being off by more than $0.05$ at about $8.4\%$. (This is a loose bound; the [[central-limit-theorem]] gives sharper numbers.)
:::

## Monte Carlo integration

The LLN turns averaging into a way to **compute integrals** by random sampling, invaluable when a formula is intractable. Any integral is an [[expectation]] in disguise: for $X \sim \mathrm{Uniform}(0,1)$ (see [[uniform-distribution]]),

$$
I = \int_0^1 g(x)\,dx = \mathbb{E}[g(X)]
$$

So draw $U_1, \ldots, U_n$ uniformly and average $g$ over them; by the LLN the sample average converges to the integral:

$$
\frac{1}{n}\sum_{i=1}^n g(U_i) \xrightarrow{n\to\infty} \int_0^1 g(x)\,dx = I
$$

:::example Estimating π
Scatter random points in the square $[-1,1]^2$ and let $g$ be the **indicator** of landing inside the unit circle. Its average is the fraction of points inside, and its expectation is the hidden integral, the area of the circle over the area of the square:

$$
\mathbb{E}[g] = \mathbb{P}(X^2 + Y^2 \leq 1) = \frac{\text{area of circle}}{\text{area of square}} = \frac{\pi}{4}
$$

So the fraction of points inside estimates $\pi/4$, and multiplying by 4 estimates $\pi$; by the LLN it converges to the true value as more points are thrown. The "integral" you might not have seen is exactly this area, being sampled by indicator averages.

![Random points in the square: the fraction landing inside the circle approximates the area ratio π/4, so four times it approximates π.|300](../../../../assets/law-of-large-numbers/monte-carlo-pi.png)
:::

The LLN promises the average lands on $\mu$, but not how fast or how it fluctuates on the way. That finer question is answered by the [[central-limit-theorem]].
