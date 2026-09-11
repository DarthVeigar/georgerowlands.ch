---
title: Chi-Squared and Gamma Distributions
type: concept
created: 2026-09-11
updated: 2026-09-11
tags: [math, probability]
status: draft
sources: ["src:8750add608"]
---

# Chi-Squared and Gamma distributions

Inference needs more than point [[estimators]]: it needs the **distribution of the estimator**. Two families turn up repeatedly there, in the analysis of variance, in [[hypothesis-testing|hypothesis tests]], and in [[confidence-intervals]] for a variance. Both are built from the same function.

## The Gamma function

The **Gamma function** extends the factorial to non-integer arguments. For $x > 0$,

$$
\Gamma(x) = \int_0^\infty t^{x-1} e^{-t} \, dt
$$

and for natural numbers it reproduces the factorial, shifted by one:

$$
\Gamma(n) = (n-1)!
$$

So the factorial is the special case, and $\Gamma$ is what makes "half a degree of freedom" meaningful.

## Chi-squared distribution

The **chi-squared distribution** is what you get by squaring standard normals and adding them up. For $k$ independent

$$
X_i \sim N(0, 1), \quad i = 1, \ldots, k
$$

the sum of squares

$$
S_k = \sum_{i=1}^k X_i^2
$$

follows a chi-squared distribution with $k$ **degrees of freedom**, written $S_k \sim \chi^2_k$, with density

$$
f_X(x) = \frac{1}{2^{k/2} \Gamma(k/2)} x^{k/2 - 1} e^{-x/2}, \quad x > 0
$$

It lives on the positive half-line, since it is a sum of squares. For small $k$ its mass piles up near zero; as $k$ grows it spreads out and becomes more symmetric, which is the [[central-limit-theorem|central limit theorem]] acting on the sum.

:::info Two degrees of freedom is an exponential
Setting $k = 2$ in the density gives

$$
f(x) = \frac{1}{2^{2/2}\, \Gamma(2/2)} x^{2/2 - 1} e^{-x/2} = \frac{1}{2 \cdot 1} x^{0} e^{-x/2} = \frac{1}{2} e^{-x/2}
$$

which is exactly the [[exponential-distribution|exponential]] density with rate $\lambda = 1/2$. So $\chi^2_2$ **is** $\mathrm{Exp}(1/2)$, the same distribution under two names.

This is a coincidence of one particular rate, not a general containment: a general $\mathrm{Exp}(\lambda)$ is not a chi-squared. The relationship that does hold in general is through the Gamma distribution below.
:::

### Where the degrees of freedom go

The chi-squared distribution is how the **sample variance** is analysed.

Take $X_1, \ldots, X_n \sim N(\mu, \sigma^2)$ i.i.d. Standardizing each gives $Z_i = \frac{X_i - \mu}{\sigma} \sim N(0,1)$, so

$$
\sum_{i=1}^n Z_i^2 = \frac{1}{\sigma^2} \sum_{i=1}^n (X_i - \mu)^2 \sim \chi^2_n
$$

with $n$ degrees of freedom, one per independent observation.

In practice $\mu$ is unknown and is replaced by the sample mean $\bar{X}_n$. That **costs one degree of freedom**:

$$
\frac{1}{\sigma^2} \sum_{i=1}^n (X_i - \bar{X}_n)^2 \sim \chi^2_{n-1}
$$

and in terms of the unbiased sample variance $S^2 = \frac{1}{n-1}\sum_{i=1}^n (X_i - \bar{X}_n)^2$,

$$
\frac{(n-1) S^2}{\sigma^2} \sim \chi^2_{n-1}
$$

Two ways to see why one is lost. Probabilistically, the residuals $X_i - \bar{X}_n$ are no longer independent: they sum to zero by construction, so knowing $n-1$ of them determines the last. Geometrically, subtracting the mean **projects** the $n$-dimensional data vector onto the $(n-1)$-dimensional subspace orthogonal to $(1, 1, \ldots, 1)$, and only that many independent normal coordinates remain.

:::warning The source switches sample-variance conventions mid-page
It defines $S^2$ with $\frac{1}{n}$ in this derivation, giving $\frac{nS^2}{\sigma^2} \sim \chi^2_{n-1}$, and with $\frac{1}{n-1}$ in its later sections, where $\frac{(n-1)S^2}{\sigma^2} \sim \chi^2_{n-1}$. Both statements are correct for their own $S^2$, but the symbol means two different things. Everything here uses the unbiased $\frac{1}{n-1}$ version, which is also what [[estimators]] uses.
:::

:::example The length of a random normal vector
For $\mathbf{Z} = (X_1, \ldots, X_n)$ with i.i.d. standard normal components, the squared length is a chi-squared by definition:

$$
\lVert \mathbf{Z} \rVert^2 = X_1^2 + \cdots + X_n^2 \sim \chi^2_n
$$

Its square root $Y = \lVert \mathbf{Z} \rVert$ follows the **chi distribution** with $n$ degrees of freedom, and for large $n$ the length concentrates sharply:

$$
\frac{Y}{\sqrt{n}} \to 1 \quad \text{as } n \to \infty
$$

In high dimensions the length of a random normal vector is nearly deterministic, and almost all such vectors have nearly the same length $\sqrt{n}$. This is one of the standard sources of high-dimensional intuition, and it is why random initializations of a large weight matrix all have nearly equal norm.
:::

## Gamma distribution

The **Gamma distribution** generalizes both of the above. With shape $\alpha > 0$ and rate $\lambda > 0$, $X \sim \mathrm{Gamma}(\alpha, \lambda)$ has density

$$
f_X(x) = \frac{\lambda^\alpha}{\Gamma(\alpha)} x^{\alpha - 1} e^{-\lambda x}, \quad x > 0
$$

Both earlier families are instances:

$$
\chi^2_k = \mathrm{Gamma}\!\left( \alpha = \tfrac{k}{2},\ \lambda = \tfrac{1}{2} \right), \qquad \mathrm{Exp}(\lambda) = \mathrm{Gamma}(\alpha = 1, \lambda)
$$

so every chi-squared is a Gamma, and the $\chi^2_2 = \mathrm{Exp}(1/2)$ coincidence above is just the two parameterizations meeting at $\alpha = 1$.

The Gamma has a direct interpretation as a **waiting time**. In a [[poisson-distribution|Poisson]] process with rate $\lambda$, the time until the $\alpha$-th event is $\mathrm{Gamma}(\alpha, \lambda)$, and the exponential is the special case of waiting for the first. That also explains the shape parameter: adding independent exponentials adds their shapes.
