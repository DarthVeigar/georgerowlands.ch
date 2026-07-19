---
title: Uniform Distribution
type: concept
created: 2026-07-03
updated: 2026-07-03
tags: [math, probability]
status: draft
sources: ["src:031f9dd750"]
---

# Uniform distribution

The **continuous uniform distribution** is the continuous version of "all outcomes equally likely", the [[probability-spaces|Laplace model]] stretched over an interval instead of a finite set. A value $X \sim \mathrm{Uniform}(a, b)$ is equally likely to land anywhere in $[a, b]$, modelling complete uncertainty over that range with no preferred subinterval. Its [[random-variables|density]] is flat:

$$
f_X(x) = \begin{cases} \dfrac{1}{b-a} & x \in [a, b] \\ 0 & \text{otherwise} \end{cases}
$$

The height $\frac{1}{b-a}$ is whatever makes the area one. Integrating gives a CDF that rises linearly across the interval:

$$
F_X(x) = \begin{cases} 0 & x < a \\ \dfrac{x-a}{b-a} & a \leq x \leq b \\ 1 & x > b \end{cases}
$$

so the probability of any subinterval is just its **length as a fraction** of the whole:

$$
\mathbb{P}(c \leq X \leq d) = \frac{d - c}{b - a}, \qquad a \leq c < d \leq b
$$

As with any [[random-variables|continuous variable]], a single point has probability zero.

## Mean and variance

The mean is the midpoint, and the variance grows with the square of the width:

$$
\mathbb{E}[X] = \frac{a+b}{2}, \qquad \mathrm{Var}(X) = \frac{(b-a)^2}{12}
$$

:::proof
The mean integrates $x$ against the flat density and uses $b^2 - a^2 = (b-a)(b+a)$:

$$
\mathbb{E}[X] = \int_a^b \frac{x}{b-a}\,dx = \frac{1}{b-a}\cdot\frac{b^2 - a^2}{2} = \frac{a+b}{2}
$$

For the variance, $\mathbb{E}[X^2] = \int_a^b \frac{x^2}{b-a}\,dx = \frac{b^3 - a^3}{3(b-a)}$, and subtracting $(\mathbb{E}[X])^2 = \big(\tfrac{a+b}{2}\big)^2$ simplifies to $\frac{(b-a)^2}{12}$.
:::

:::example A random time
Pick a time uniformly between 2pm and 4pm, $X \sim \mathrm{Uniform}(2, 4)$. The density is $\tfrac12$, the mean is 3pm, and the variance is $\tfrac{(4-2)^2}{12} = \tfrac13$. The probability of arriving between 2:30 and 3:30 is $\tfrac{3.5 - 2.5}{2} = \tfrac12$.
:::

Sampling a $\mathrm{Uniform}(0,1)$ value is the starting point for generating any other distribution, via the inverse of its CDF.
