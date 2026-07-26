---
title: Stirling's Approximation
type: concept
created: 2026-07-26
updated: 2026-07-26
tags: [math]
status: draft
sources: ["src:eb6e0e7908"]
---

# Stirling's approximation

The [[factorial]] is defined by a product of $n$ growing terms, which is exact but analytically inert: you cannot differentiate it, take its asymptotics, or see how two factorials compare without computing both. **Stirling's approximation** replaces it with a smooth closed form that you can do all of those things to:

$$
n! \approx \sqrt{2\pi n}\left(\frac{n}{e}\right)^n
$$

The relative error shrinks as $n$ grows, already under $1\%$ by $n = 10$, which is why this is the standard first move in the asymptotics of counting problems and probabilities. Replacing the three factorials of a [[binomial-coefficient|binomial coefficient]] with this formula is how the [[central-limit-theorem|de Moivre-Laplace theorem]] gets started.

Stated cold, the formula looks like magic. Where would a $\sqrt{2\pi n}$ come from, and why $(n/e)^n$? The useful thing is that most of it can be *guessed* with school calculus, which is roughly how it was found: de Moivre and Stirling had to believe a formula of this shape before anyone could prove one.

## From a product to a sum

The one move that makes any product tractable is to take its logarithm, which turns it into a sum:

$$
\log(n!) = \sum_{i=1}^{n} \log i
$$

That sum is a **Riemann sum**. Each term $\log i$ is the area of a rectangle of width $1$ and height $\log i$, so the whole sum approximates the area under $\log x$:

![The curve of log x from 1 to 20 in blue, with unit-width rectangles of height log i drawn underneath it. Because log is increasing, each rectangle sits below the curve and the sum slightly undershoots the area.|680](../../../assets/stirlings-approximation/log-riemann-sum.png)

So the first guess is to trade the sum for the integral, which unlike the sum has a closed form (by parts):

$$
\sum_{i=1}^{n} \log i \approx \int_1^n \log x \,dx = n\log n - n + 1
$$

Exponentiating both sides turns that back into a statement about $n!$ itself:

$$
n! \approx g(n) := e\left(\frac{n}{e}\right)^n
$$

The $(n/e)^n$ has already appeared, for free, out of one integral. Only the prefactor is wrong: $g$ has a constant $e$ where the true formula has $\sqrt{2\pi n}$.

## Checking the first guess

How would you discover what is missing without knowing the answer? Compute both sides and look at the ratio. Plotting $n!$ against $g(n)$ directly is useless because $n!$ explodes and the last point owns the axis, but their **ratio** is well behaved:

![The ratio of n factorial to g(n), plotted for n up to 100. It rises steadily from 1 with the concave shape of a square root, reaching about 9.2 at n = 100.|680](../../../assets/stirlings-approximation/ratio-to-first-guess.png)

The shape is a square root, and reading off values confirms it: the ratio is about $4.1$ at $n = 20$, $5.8$ at $n = 40$, and $9.2$ at $n = 100$, against $\sqrt{n}$ of $4.5$, $6.3$ and $10$. So $g$ undershoots by something growing like $\sqrt{n}$, times a constant a little under one.

That is the empirical route. The same $\sqrt{n}$ also falls out of doing the integral better.

## The trapezoid correction

Look again at the first figure. Every rectangle sits *below* the curve, so the Riemann sum systematically undershoots the integral, and it undershoots by the little triangular caps between each rectangle top and the curve. The **trapezoidal rule** is exactly the fix: approximate each strip by a trapezoid rather than a rectangle, which adds back half of each cap.

![The same log curve and rectangles, now with the triangular caps between each rectangle and the curve shaded in a darker red, showing the area the plain Riemann sum leaves out.|680](../../../assets/stirlings-approximation/log-trapezoid-rule.png)

Written out over unit-width strips, the trapezoidal rule counts every interior point once and the two **endpoints only half** each:

$$
\int_{x_0}^{x_n} f(x)\,dx \approx \tfrac{1}{2}f(x_0) + f(x_1) + \cdots + f(x_{n-1}) + \tfrac{1}{2}f(x_n)
$$

Each interior point gets $\tfrac12 f(x_i)$ from the strip on its left and $\tfrac12 f(x_i)$ from the strip on its right, and those two halves pair up into a full $f(x_i)$. Only $x_0$ and $x_n$ have no partner.

Compare that with the sum we actually have, $\sum_{i=1}^n \log i$, which counts *every* point in full, endpoints included. The two differ by exactly the half-weights at the two ends:

$$
\sum_{i=1}^{n} \log i - \tfrac{1}{2}\left(\log 1 + \log n\right) \approx \int_1^n \log x \,dx
$$

Since $\log 1 = 0$, the correction is a single term, $\tfrac12 \log n$. Carrying it through gives a sharper estimate,

$$
\log(n!) \approx n\log n - n + 1 + \tfrac{1}{2}\log n
\qquad\Longrightarrow\qquad
n! \approx h(n) := e\sqrt{n}\left(\frac{n}{e}\right)^n
$$

and there is the $\sqrt{n}$, from nothing more than counting the endpoints correctly.

## All that is left is a constant

Divide $h$ by the true formula and every $n$ cancels. The entire remaining discrepancy is one number:

$$
\frac{h(n)}{\sqrt{2\pi n}\,(n/e)^n} = \frac{e\sqrt{n}}{\sqrt{2\pi n}} = \frac{e}{\sqrt{2\pi}} \approx 1.08
$$

So $h$ overshoots by a fixed $8\%$, and the ratio $n!/h(n)$ should settle onto its reciprocal $\sqrt{2\pi}/e \approx 0.92$ rather than drift. It does:

![The ratio of n factorial to h(n), plotted for n up to 100. It falls steeply from 1.0 and levels off just above a dashed horizontal line marking sqrt(2 pi) over e, around 0.922.|680](../../../assets/stirlings-approximation/ratio-to-refined-guess.png)

The guessed constant $e \approx 2.72$ sits that $8\%$ above the true $\sqrt{2\pi} \approx 2.51$, close enough that napkin arithmetic cannot tell them apart ($\sqrt{2\pi} \approx \sqrt{6.28} \approx 2.5$). That is the honest end of the plausibility argument: elementary calculus delivers the shape $\sqrt{n}\,(n/e)^n$ and pins the constant to within a few percent, but it cannot produce $\sqrt{2\pi}$.

Which is precisely why the result carries Stirling's name. De Moivre had the form and knew the constant only numerically. Stirling identified it as $\sqrt{2\pi}$, and that missing piece is the whole of his contribution.

:::note Why π appears at all
Nothing in the setup mentions circles, so the $\pi$ is genuinely surprising. It enters through the Gaussian integral $\int_{-\infty}^{\infty} e^{-x^2} dx = \sqrt{\pi}$, which is also where the $\sqrt{2\pi}$ in the [[normal-distribution|normal density]] comes from. The two meet in the [[central-limit-theorem|de Moivre-Laplace theorem]], where Stirling's $\sqrt{2\pi n}$ is what becomes the normal distribution's normalizing constant.
:::

## The rigorous route

The argument above is plausibility, not proof: it swaps sums for integrals and never bounds the error it makes doing so. The standard proof goes through the continuous extension of the factorial instead.

:::note Where the formula comes from
The factorial extends from integers to a continuous function, the **gamma function**, via the integral

$$
n! = \Gamma(n+1) = \int_{0}^{\infty} t^{n} e^{-t}\, dt
$$

Writing the integrand as $e^{\,n\ln t - t}$, the exponent peaks sharply at $t = n$. Approximating the peak by a Gaussian (Laplace's method) and integrating that Gaussian is exactly where the $\sqrt{2\pi n}$ and the $(n/e)^n$ fall out. So Stirling is a calculus statement: it is the leading term of the gamma integral evaluated around its maximum.
:::

This also explains why the plausibility argument got so close. Laplace's method *is* the trapezoid intuition done carefully, and the Gaussian it integrates is the same one that puts a $\sqrt{\pi}$ into the answer.
