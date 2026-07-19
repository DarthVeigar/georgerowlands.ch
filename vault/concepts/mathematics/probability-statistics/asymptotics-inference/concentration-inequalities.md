---
title: Concentration Inequalities
type: concept
created: 2026-07-03
updated: 2026-07-03
tags: [math, probability, theory]
status: draft
sources: ["src:a18d1c4d20"]
---

# Concentration inequalities

Often we cannot compute a probability exactly but still want to **bound** it, using only coarse information like a mean or a variance. Concentration inequalities do exactly this: they cap the chance that a [[random-variables|random variable]] strays far from its center, no matter what its distribution is. They are the workhorses behind the law of large numbers and countless algorithm analyses.

## Markov's inequality

The most basic bound uses only the [[expectation|mean]] of a **non-negative** variable: a variable cannot often be much larger than its average.

$$
\mathbb{P}(X \geq a) \leq \frac{\mathbb{E}[X]}{a}, \qquad X \geq 0,\ a > 0
$$

:::proof
Let $A = \{X \geq a\}$. Since $X \geq 0$ everywhere and $X \geq a$ on $A$,

$$
\mathbb{E}[X] \geq \mathbb{E}[X\,\mathbf{1}_A] \geq \mathbb{E}[a\,\mathbf{1}_A] = a\,\mathbb{P}(A)
$$

Dividing by $a$ gives the bound.
:::

It is crude (it ignores the shape of the distribution) but needs almost nothing. Applying it to a non-decreasing transform sharpens it: $\mathbb{P}(X \geq a) \leq \mathbb{E}[g(X)]/g(a)$ for non-decreasing non-negative $g$, which is the seed of the Chernoff bound below.

:::example
If you receive $\mathbb{E}[X] = 4$ emails a day, the chance of at least 20 is $\mathbb{P}(X \geq 20) \leq \tfrac{4}{20} = 0.2$. A loose bound, but free of any distributional assumption.
:::

## Chebyshev's inequality

Adding **variance** to the picture bounds deviations on *both* sides of the mean. Applying Markov to $(X - \mathbb{E}[X])^2$ gives **Chebyshev's inequality**:

$$
\mathbb{P}\big(|X - \mathbb{E}[X]| \geq a\big) \leq \frac{\mathrm{Var}(X)}{a^2}
$$

:::proof
The event $|X - \mathbb{E}[X]| \geq a$ is the event $(X - \mathbb{E}[X])^2 \geq a^2$. Markov's inequality applied to the non-negative variable $(X - \mathbb{E}[X])^2$, whose mean is $\mathrm{Var}(X)$, gives $\mathbb{P}((X-\mathbb{E}[X])^2 \geq a^2) \leq \mathrm{Var}(X)/a^2$.
:::

Small [[variance]] means tight concentration: the values cluster near the mean, so large deviations are unlikely.

:::example
Adult heights have mean $175$ cm and standard deviation $10$ cm. The chance of being more than $15$ cm from the mean is at most $\tfrac{10^2}{15^2} = \tfrac{100}{225} \approx 44\%$. For an actual [[normal-distribution|normal]] distribution the true figure is about $13\%$, so Chebyshev is safe but conservative, the price of assuming nothing beyond the variance.
:::

## Jensen's inequality

The previous bounds are about tails. **Jensen's inequality** is about how averaging interacts with a **convex** transform. For convex $g$ and any integrable $X$,

$$
g(\mathbb{E}[X]) \leq \mathbb{E}[g(X)]
$$

and the inequality reverses for concave $g$. A convex curve lies below its chords, so the value at the average point sits below the average of the values: "transform then average" dominates "average then transform".

:::proof (finite support)
If $X$ takes values $x_i$ with probabilities $p_i$ summing to one, convexity gives $g(\sum_i p_i x_i) \leq \sum_i p_i g(x_i)$ directly, which is $g(\mathbb{E}[X]) \leq \mathbb{E}[g(X)]$.
:::

Two everyday consequences:

- With $g(x) = x^2$ (convex), $(\mathbb{E}[X])^2 \leq \mathbb{E}[X^2]$, which is exactly why [[variance]] is non-negative.
- With $g(x) = |x|$ (convex), $|\mathbb{E}[X]| \leq \mathbb{E}[|X|]$, the triangle inequality for expectation (see [[absolute-value]]).

## Chernoff bounds

Markov and Chebyshev decay only polynomially in the deviation. Feeding the transformed-Markov trick the **exponential** $g(x) = e^{tx}$ (strictly increasing and non-negative) produces a bound that can decay *exponentially*, the **Chernoff bound**:

$$
\mathbb{P}(X \geq a) \leq \inf_{t > 0} e^{-ta}\,M_X(t), \qquad M_X(t) = \mathbb{E}[e^{tX}]
$$

where $M_X(t)$ is the **moment generating function**.

:::proof
Fix any $t > 0$. Since $x \mapsto e^{tx}$ is increasing, the event $X \geq a$ is the same as $e^{tX} \geq e^{ta}$, and $e^{tX} \geq 0$, so Markov's inequality applies to it:

$$
\mathbb{P}(X \geq a) = \mathbb{P}\big(e^{tX} \geq e^{ta}\big) \leq \frac{\mathbb{E}[e^{tX}]}{e^{ta}} = e^{-ta} M_X(t)
$$

This holds for **every** $t > 0$, so we keep the tightest bound by minimizing the right-hand side over $t$.
:::

The power appears for **sums of independent** variables. For $S = \sum_{i} X_i$ the MGF factorizes, $M_S(t) = \prod_i M_{X_i}(t)$, because $\mathbb{E}[e^{tS}] = \mathbb{E}[\prod_i e^{tX_i}] = \prod_i \mathbb{E}[e^{tX_i}]$ by the product rule for independent expectations (see [[expectation]]). Every term multiplies in a factor below one, so the bound shrinks geometrically with the number of terms, the exponential tail decay behind the law of large numbers and the analysis of randomized algorithms.
