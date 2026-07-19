---
title: Exponential Distribution
type: concept
created: 2026-07-03
updated: 2026-07-03
tags: [math, probability]
status: draft
sources: ["src:031f9dd750"]
---

# Exponential distribution

The **exponential distribution** models the **waiting time until the next event** in a process where events occur at a constant average rate, the continuous-time counterpart of the [[geometric-distribution]]'s "trials until first success". If events arrive as a [[poisson-distribution|Poisson]] process at rate $\lambda > 0$ per unit time, the gap until the first one is $X \sim \mathrm{Exp}(\lambda)$, with [[random-variables|density]] on $x \geq 0$:

$$
f_X(x) = \lambda e^{-\lambda x}
$$

The tie to Poisson is direct: "no event yet by time $x$" is a Poisson count of zero over that window, $\mathbb{P}(X > x) = e^{-\lambda x}$, which is exactly the exponential **survival function**. Integrating the density gives the CDF

$$
F_X(x) = \mathbb{P}(X \leq x) = 1 - e^{-\lambda x}, \qquad x \geq 0
$$

so the chance of still waiting decays exponentially, which names the distribution.

## Mean and variance

$$
\mathbb{E}[X] = \frac{1}{\lambda}, \qquad \mathrm{Var}(X) = \frac{1}{\lambda^2}
$$

The mean $1/\lambda$ is intuitive: at $\lambda$ events per unit time, one waits on average $1/\lambda$ for the next.

:::proof Mean
Integrate by parts with $u = x$, $dv = \lambda e^{-\lambda x}\,dx$:

$$
\mathbb{E}[X] = \int_0^\infty x\,\lambda e^{-\lambda x}\,dx = \Big[-x e^{-\lambda x}\Big]_0^\infty + \int_0^\infty e^{-\lambda x}\,dx = 0 + \frac{1}{\lambda}
$$
:::

## Memorylessness

Like the geometric distribution, the exponential is **memoryless**, and it is the only continuous distribution that is: having already waited $s$ tells you nothing about the remaining wait.

$$
\mathbb{P}(X > s + t \mid X > s) = \mathbb{P}(X > t)
$$

:::proof
With $\mathbb{P}(X > x) = e^{-\lambda x}$,

$$
\mathbb{P}(X > s+t \mid X > s) = \frac{e^{-\lambda(s+t)}}{e^{-\lambda s}} = e^{-\lambda t} = \mathbb{P}(X > t)
$$
:::

:::example Waiting for a bus
Buses arrive at rate $\lambda = 6$ per hour (one every 10 minutes on average). The chance of waiting more than 15 minutes ($0.25$ h) is

$$
\mathbb{P}(X > 0.25) = e^{-6 \cdot 0.25} = e^{-1.5} \approx 0.223
$$

and the expected wait is $1/\lambda = \tfrac16$ h $= 10$ minutes. By memorylessness this is still 10 minutes even if you arrived some time after the last bus.
:::
