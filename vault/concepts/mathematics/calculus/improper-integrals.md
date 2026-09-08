---
title: Improper Integrals
type: concept
created: 2026-08-28
updated: 2026-08-28
tags: [math, theory]
status: draft
sources: ["src:1b58264144"]
---

# Improper Integrals

The [[riemann-integral|Riemann integral]] is built for a bounded function on a compact interval. Both requirements can fail in useful cases, and an **improper integral** is what extends the definition to them by taking a limit of proper integrals.

Two things can go wrong. The **interval** can be unbounded:

$$
\int_a^{\infty} f(x)\,dx
\qquad
\int_{-\infty}^{b} f(x)\,dx
\qquad
\int_{-\infty}^{\infty} f(x)\,dx
$$

or the **function** can be unbounded somewhere in it, as $\frac{1}{\sqrt x}$ is at $0$.

In both cases the fix is the same: retreat to a region where the integral is proper, and take a limit.

:::example An unbounded integrand
$$
\int_0^1 \frac{1}{\sqrt x}\,dx
$$

is improper because the integrand blows up at $0$. Cutting off just short of the singularity gives an ordinary integral:

$$
\begin{align*}
\int_{\varepsilon}^{1}\frac{1}{\sqrt x}\,dx &= \big[2\sqrt x\big]_{\varepsilon}^{1} \\
&= 2 - 2\sqrt\varepsilon
\end{align*}
$$

Letting the cut-off close in, the correction $2\sqrt\varepsilon$ vanishes:

$$
\int_0^1 \frac{1}{\sqrt x}\,dx = \lim_{\varepsilon \to 0}\int_{\varepsilon}^{1}\frac{1}{\sqrt x}\,dx = 2
$$

The area is finite even though the region is infinitely tall, because the spike narrows faster than it grows.
:::

## Definitions

For $f: [a,\infty) \to \mathbb{R}$ integrable on $[a,b]$ for every $b > a$:

$$
\int_a^{\infty} f(x)\,dx = \lim_{b \to \infty}\int_a^b f(x)\,dx
$$

and $f$ is **integrable on $[a,\infty)$** when this limit exists, in which case the improper integral **converges**. Otherwise it **diverges**. The mirror case is

$$
\int_{-\infty}^{b} f(x)\,dx = \lim_{a \to -\infty}\int_a^b f(x)\,dx
$$

Over the whole line, split at any point and require **both** halves to converge separately:

$$
\int_{-\infty}^{\infty} f(x)\,dx = \lim_{b \to -\infty}\int_b^{a} f(x)\,dx + \lim_{c \to \infty}\int_a^{c} f(x)\,dx
$$

Independence of the two limits matters. Letting a single bound run to $\pm\infty$ symmetrically can assign a value to a divergent integral, which is a different quantity from the one defined here.

:::example A convergent tail
$$
\begin{align*}
\int_0^{\infty} e^{-x}\,dx &= \lim_{b \to \infty}\int_0^b e^{-x}\,dx \\
&= \lim_{b \to \infty}\big[-e^{-x}\big]_0^b \\
&= \lim_{b \to \infty}\left(1 - e^{-b}\right) = 1
\end{align*}
$$

An infinitely long region with finite area, because the exponential decays fast enough for the tail to contribute almost nothing.
:::

:::example The power integrals
$$
\int_1^{\infty}\frac{1}{x^c}\,dx
$$

is the family that separates fast enough from not fast enough, and the exponent $c$ decides it. The antiderivative changes form at $c = 1$, since that is where the power rule would divide by zero:

$$
\int_1^{b} x^{-c}\,dx =
\begin{cases}
\big[\ln x\big]_1^b = \ln b & c = 1 \\[6pt]
\left[\dfrac{x^{1-c}}{1-c}\right]_1^b = \dfrac{b^{1-c} - 1}{1-c} & c \neq 1
\end{cases}
$$

Now let $b \to \infty$ and watch the exponent $1-c$:

- $c = 1$: $\ln b \to \infty$, so the integral **diverges**.
- $c < 1$: the exponent $1-c$ is positive, so $b^{1-c} \to \infty$ and the integral **diverges**.
- $c > 1$: the exponent $1-c$ is negative, so $b^{1-c} \to 0$ and the integral **converges**, to

$$
\int_1^{\infty}\frac{1}{x^c}\,dx = \frac{1}{c-1}
$$

So the integral converges exactly when $c > 1$, with $c = 1$ the borderline case that fails. This is the same threshold as the [[power-series#the-riemann-zeta-function|$p$-series]] $\sum \frac{1}{n^c}$, which is no accident.
:::

## The direct comparison test

Improper integrals often cannot be evaluated at all, because the integrand has no elementary antiderivative. The Gaussian $e^{-x^2}$ is the standard case, and it is far too useful to abandon. Convergence can still be decided by comparison, exactly as for [[convergent-series#direct-comparison-test|series]].

For $0 \leq f(x) \leq g(x)$ on $[a,\infty)$:

- if $\int_a^\infty g$ converges, so does $\int_a^\infty f$,
- if $\int_a^\infty f$ diverges, so does $\int_a^\infty g$.

Non-negativity makes the truncated integrals increasing in the upper limit, so they converge exactly when they are bounded, and domination transfers the bound. It is the same argument as for series, with partial sums replaced by partial integrals.

The technique is to compare against a power integral, whose behaviour is now known.

## The integral test

The comparison runs the other way too, using integrals to decide **series**. The rectangles of a Riemann sum for a decreasing function bracket the area under its curve, which is what made the [[convergent-series|harmonic series]] diverge.

For $f$ positive, decreasing and continuous on $[1,\infty)$, the series $\sum_{n=1}^{\infty} f(n)$ and the integral $\int_1^{\infty} f(x)\,dx$ converge or diverge together.

Each term $f(n)$ is the area of a rectangle of width one, and those rectangles over- or under-estimate the corresponding strip under the curve depending on which endpoint sets their height. Since $f$ decreases, the two estimates differ by at most $f(1)$, so the series and the integral are finite together.

This settles the $p$-series in one step. Since $\int_1^\infty x^{-c}\,dx$ converges exactly for $c > 1$, so does

$$
\sum_{n=1}^{\infty}\frac{1}{n^c}
$$

giving from the integral what the blocking argument gave by hand.
