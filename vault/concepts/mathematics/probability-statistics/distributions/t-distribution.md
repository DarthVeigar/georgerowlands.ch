---
title: T-Distribution
type: concept
created: 2026-09-11
updated: 2026-09-11
tags: [math, probability]
status: draft
sources: ["src:8750add608"]
---

# T-distribution

> What the standardized sample mean follows once you have to estimate the variance too.

Many [[estimators|estimators]], the sample mean among them, are exactly or approximately [[normal-distribution|normal]]. That story assumes the population variance $\sigma^2$ is known, and in practice it essentially never is: it has to be estimated from the same data. That second estimate carries its own uncertainty, and the correct sampling distribution is then not the standard normal but the **t-distribution**.

## Definition

$X \sim t_k$, with $k > 0$ degrees of freedom, has density

$$
f_X(x) = \frac{\Gamma\!\left(\frac{k+1}{2}\right)}{\sqrt{k\pi}\ \Gamma\!\left(\frac{k}{2}\right)}
         \left(1 + \frac{x^2}{k}\right)^{-\frac{k+1}{2}}, \quad x \in \mathbb{R}
$$

where $\Gamma$ is the [[chi-squared-and-gamma-distributions|Gamma function]]. Two properties bracket it:

- at $k = 1$ it is the **Cauchy distribution**, which is heavy-tailed enough to have no mean at all;
- as $k \to \infty$ it converges to $N(0,1)$.

So it is symmetric and bell-shaped like the normal but with **heavier tails**, and the tails get lighter as the degrees of freedom grow. That extra tail mass is precisely the extra uncertainty from having estimated $\sigma^2$: with few observations the variance estimate can be badly off, and the distribution has to allow for the standardized statistic landing further out than a normal would.

This is why the t-distribution is the right tool for small samples, and why for large $n$ it stops mattering which one you use.

## Where it comes from

Take $X_1, \ldots, X_n \sim N(\mu, \sigma^2)$ i.i.d. With $\sigma^2$ **known**, the standardized sample mean is exactly standard normal:

$$
Z = \frac{\bar{X}_n - \mu}{\sigma / \sqrt{n}} \sim N(0,1)
$$

With $\sigma^2$ **unknown**, estimate it by the sample variance

$$
S^2 = \frac{1}{n-1} \sum_{i=1}^{n} (X_i - \bar{X}_n)^2
$$

and substitute. The result is the **t-statistic**

$$
T = \frac{\bar{X}_n - \mu}{S / \sqrt{n}} \sim t_{n-1}
$$

with $n - 1$ degrees of freedom.

The reason is visible in the two halves of the ratio. The numerator $\bar{X}_n - \mu$ is normal with standard deviation $\sigma/\sqrt{n}$. The denominator involves $S^2$, which is a sum of squared normals and therefore [[chi-squared-and-gamma-distributions|chi-squared]]. That combination has a name:

$$
Z \sim N(0,1), \quad V \sim \chi^2_k, \quad Z \perp V \quad \implies \quad \frac{Z}{\sqrt{V/k}} \sim t_k
$$

Applying it needs $(n-1)S^2/\sigma^2 \sim \chi^2_{n-1}$, which is where the $n-1$ comes from, and it needs $\bar{X}_n$ and $S^2$ to be **independent**. That independence is special to the normal distribution and is exactly what makes the exact t-distribution available for normal samples and not in general.

The $\sigma$ cancels between numerator and denominator, which is the whole point: the resulting distribution does not depend on the unknown $\sigma^2$, so it can be used as a pivot for building [[confidence-intervals]] and running [[z-and-t-tests|t-tests]].
