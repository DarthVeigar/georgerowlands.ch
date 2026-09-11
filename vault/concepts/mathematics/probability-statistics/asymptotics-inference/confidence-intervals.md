---
title: Confidence Intervals
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [math, probability, theory]
status: draft
sources: ["src:8750add608"]
---

# Confidence Intervals

> A point estimate is a guess with no error bar. This is the error bar.

[[estimators|Point estimators]] give a single best guess for an unknown $\theta$, and say nothing about how much to trust it. Toss a coin $100$ times, see $70$ heads, and the [[maximum-likelihood-estimation|maximum likelihood estimator]] returns $0.7$. Is that $0.7 \pm 0.01$ or $0.7 \pm 0.2$? The point estimate cannot tell you.

A **confidence interval** is an *interval estimate*: a range of values for $\theta$ that the data support.

## Definition

Fix a **confidence level** $1 - \alpha$, with $\alpha$ small, usually $0.05$ for $95\%$ or $0.01$ for $99\%$.

Given a sample $X_1, \ldots, X_n$ from $\mathbb{P}_\theta$, a confidence interval is a **random interval** $I = [A, B]$ whose endpoints are functions of the data,

$$
\begin{align*}
a, b&: \mathbb{R}^n \rightarrow \mathbb{R} \\
A &= a(X_1, \ldots, X_n) \\
B &= b(X_1, \ldots, X_n)
\end{align*}
$$

such that for every $\theta \in \Theta$,

$$
\mathbb{P}_\theta(A \leq \theta \leq B) = 1 - \alpha
$$

$A$ and $B$ are random because the sample is; $\theta$ is fixed but unknown. Which is where almost every misreading of a confidence interval comes from.

## What it does not mean

Confidence intervals are misinterpreted constantly, including by people who use them professionally, and the errors are worth naming individually.

- **Not** "there is a $95\%$ probability that $\theta$ lies in this interval." Once the data are in and the interval is computed, nothing is random any more: $\theta$ either is or is not inside it. The probability statement is about the **procedure**, before the data arrive.
- **Not** "$95\%$ of the data lie in the interval." The interval is about the parameter, not the observations, and is typically far narrower than the spread of the data.
- **Not** "a repeat experiment has a $95\%$ chance of landing its estimate in this interval." That is a different and smaller probability.

**The correct reading:** if the experiment were repeated many times, each time computing an interval this way, about $95\%$ of those intervals would contain the true $\theta$.

:::example Metal rods
A factory samples $25$ rods and computes a $95\%$ confidence interval for the mean length of $[36.8, 39.0]$ mm.

Wrong: "there is a $95\%$ probability the true mean is between $36.8$ and $39.0$." The true mean is a fixed number; it is in there or it is not.

Right: "if we took many samples and computed an interval each time, about $95\%$ of them would contain the true mean."
:::

## Constructing one

The general recipe has three steps, and the middle one is the only difficult part.

1. **Find an estimator $T$ for $\theta$**, typically by [[maximum-likelihood-estimation|maximum likelihood]] or the method of moments.
2. **Find a pivot**: a random variable $Z = f(T, \theta)$ whose distribution does **not depend on $\theta$**. This is what makes the probability statement computable without knowing the answer.
3. **Invert** the probability statement, solving the inequality for $\theta$ to get $[A, B]$.

:::example Normal model with known variance
A factory measures $n$ rods, modelled as

$$
X_1, \ldots, X_n \sim N(\mu, \sigma^2)
$$

with $\sigma^2 = 1$ known. The MLE for $\mu$ is the sample mean $\bar{X}_n$.

For the pivot, standardize:

$$
\sqrt{n}\,\frac{\bar{X}_n - \mu}{\sigma} = \sqrt{n}\,(\bar{X}_n - \mu) = Z \sim N(0,1)
$$

using $\sigma = 1$. The distribution of $Z$ is free of $\mu$, which is exactly the pivot property, so a symmetric interval can be built around it:

$$
1 - \alpha = \mathbb{P}_\mu\!\left(-c \leq \sqrt{n}(\bar{X}_n - \mu) \leq c\right) = \mathbb{P}(-c \leq Z \leq c)
$$

Splitting the probability and using the symmetry $\Phi(-c) = 1 - \Phi(c)$,

$$
\mathbb{P}(-c \leq Z \leq c) = \Phi(c) - \Phi(-c) = \Phi(c) - (1 - \Phi(c)) = 2\Phi(c) - 1
$$

where $\Phi$ is the standard normal CDF. Setting this to $1 - \alpha$ and solving,

$$
2\Phi(c) - 1 = 1 - \alpha \implies \Phi(c) = 1 - \frac{\alpha}{2} \implies c = \Phi^{-1}\!\left(1 - \frac{\alpha}{2}\right)
$$

Inverting the inequality for $\mu$,

$$
\begin{align*}
-c \leq \sqrt{n}(\bar{X}_n - \mu) \leq c \\
\bar{X}_n - \frac{c}{\sqrt{n}} \leq \mu \leq \bar{X}_n + \frac{c}{\sqrt{n}}
\end{align*}
$$

At $\alpha = 0.05$, $c = \Phi^{-1}(0.975) \approx 1.96$, giving the interval every statistics course opens with:

$$
\left[\bar{X}_n - \frac{1.96}{\sqrt{n}},\ \bar{X}_n + \frac{1.96}{\sqrt{n}} \right]
$$

With $\bar{X}_n = 37.9$ mm in each case:

| $n$ | margin $1.96/\sqrt{n}$ | 95% interval (mm) |
| --- | --- | --- |
| 25 | $0.392$ | $[37.508,\ 38.292]$ |
| 100 | $0.196$ | $[37.704,\ 38.096]$ |
| 400 | $0.098$ | $[37.802,\ 37.998]$ |

The width goes as $1/\sqrt{n}$. Sixteen times the data halves the interval twice, which is the fundamental and unflattering exchange rate of statistics: precision is expensive, and gets more expensive the more of it you have.
:::

:::note The CLT is not needed here, and the $\sigma$ is missing from it
The source justifies the pivot by appeal to the [[central-limit-theorem|central limit theorem]]. For a **normal** sample the standardized mean is exactly $N(0,1)$ for every $n$; no limit theorem is involved. The CLT is what licenses the *approximate* intervals below, where the data are not normal.

The source also states the CLT as $\frac{X_1 + \cdots + X_n - n\mu}{\sqrt{n}} \sim N(0,1)$, which is missing the $\sigma$ in the denominator. It happens to be right in this example because $\sigma^2 = 1$, but as a statement of the theorem the denominator is $\sqrt{n}\,\sigma$, as the approximate-interval section later writes correctly.
:::

## Unknown variance: the t-interval

When $\sigma^2$ is unknown it has to be estimated too, and the pivot picks up the extra uncertainty by becoming a [[t-distribution|t-distributed]] quantity rather than a normal one:

$$
T = \frac{\bar{X}_n - \mu}{S/\sqrt{n}} \sim t_{n-1}, \qquad S^2 = \frac{1}{n-1}\sum_{i=1}^n (X_i - \bar{X}_n)^2
$$

The construction is identical, with $t$ quantiles in place of normal ones. Because the t-distribution is symmetric,

$$
1 - \alpha = \mathbb{P}\!\left(-c \leq \frac{\bar{X}_n - \mu}{S/\sqrt{n}} \leq c\right) = 2 F_{t_{n-1}}(c) - 1 \implies c = t_{n-1,\,1-\alpha/2}
$$

and inverting gives

$$
\bar{X}_n - t_{n-1,\,1-\alpha/2}\,\frac{S}{\sqrt{n}} \;\leq\; \mu \;\leq\; \bar{X}_n + t_{n-1,\,1-\alpha/2}\,\frac{S}{\sqrt{n}}
$$

## An interval for the variance

The same pivot logic applies to $\sigma^2$, using the [[chi-squared-and-gamma-distributions|chi-squared]] fact

$$
\frac{(n-1)S^2}{\sigma^2} \sim \chi^2_{n-1}
$$

which is a pivot for the same reason: its distribution does not involve $\sigma^2$.

One thing changes. The chi-squared distribution is **not symmetric**, so the two tails cannot be handled by a single $\pm c$. Two separate quantiles are needed, one per tail:

$$
c_1 = \chi^2_{n-1,\,\alpha/2}, \qquad c_2 = \chi^2_{n-1,\,1-\alpha/2}
$$

Inverting $c_1 \leq \frac{(n-1)S^2}{\sigma^2} \leq c_2$ requires taking reciprocals, which **reverses the inequalities**, so the larger quantile ends up in the lower bound:

$$
\frac{(n-1)S^2}{\chi^2_{n-1,\,1-\alpha/2}} \;\leq\; \sigma^2 \;\leq\; \frac{(n-1)S^2}{\chi^2_{n-1,\,\alpha/2}}
$$

That swap is the step to be careful with, and it is why the interval for a variance is visibly asymmetric around $S^2$.

:::example Ostrich eggs, both parameters
The same $n = 8$ eggs as on [[z-and-t-tests]]:

$$
1090,\ 1150,\ 1170,\ 1080,\ 1210,\ 1230,\ 1180,\ 1140
$$

modelled as $N(m, \sigma^2)$ with **both** unknown, giving $\bar{X}_8 = 1156.25$ and $S^2 = 2798.21$, so $S = 52.90$.

**A 99% interval for the mean.** With $t_{7,\,0.995} = 3.499$,

$$
\text{margin} = 3.499 \cdot \frac{52.90}{\sqrt{8}} \approx 65.44
$$

$$
[1156.25 - 65.44,\ 1156.25 + 65.44] = [1090.81,\ 1221.69]
$$

Both disputed values, $1100$ and $1200$, lie inside, so at the $99\%$ level neither can be ruled out. Compare that with the $95\%$ **tests** on [[z-and-t-tests]], which rejected both: the level is different and the question is different, and this is exactly why the interval is the more informative report.

**A 95% interval for the variance.** With $\chi^2_{7,\,0.025} = 1.69$ and $\chi^2_{7,\,0.975} = 16.01$, and $(n-1)S^2 = 19587.5$,

$$
\left[\frac{19587.5}{16.01},\ \frac{19587.5}{1.69}\right] = [1223.45,\ 11590.23]
$$

An interval spanning nearly a factor of ten. Variances are estimated far less precisely than means from the same data, which is the practical reason the t-test exists at all.
:::

:::note Two broken lines in the source's derivations
Both interval derivations open with $1 - \alpha = \mathbb{P}_\theta(c \leq \mu \leq c)$, which is missing the minus sign on the lower bound and names $\mu$ where the pivot belongs; the next line of each is correct. The chi-squared quantile definition is also cut off mid-expression, ending at `c_2 = \chi^2_{n-1, 1-\alpha/` with no closing brace, and the inversion that follows carries a spurious $-c$ on a strictly positive quantity and prints the same $c$ in both bounds. The final results are right; the working is not.
:::

## Approximate intervals

Exact intervals need the exact sampling distribution of the estimator, which is available for the normal model and rarely elsewhere. In general the [[central-limit-theorem|central limit theorem]] supplies an approximate one.

For i.i.d. $X_i$ with mean $\mu$ and finite variance $\sigma^2$, the CLT says the standardized sum is asymptotically standard normal:

$$
\frac{S_n - n\mu}{\sqrt{n}\,\sigma} \to Z \sim N(0,1), \qquad S_n = X_1 + \cdots + X_n
$$

Substituting $S_n = n\bar{X}_n$ turns this into a statement about the mean:

$$
\frac{n\bar{X}_n - n\mu}{\sqrt{n}\,\sigma} = \frac{\sqrt{n}(\bar{X}_n - \mu)}{\sigma}
$$

so that, approximately for large $n$,

$$
\bar{X}_n \sim N\!\left(\mu,\, \frac{\sigma^2}{n}\right) \qquad\text{and}\qquad S_n \sim N\!\left(n\mu,\, n\sigma^2\right)
$$

where $\mu = \mathbb{E}[X_i]$ and $\sigma^2 = \mathrm{Var}[X_i]$. Crucially the $X_i$ need not be normal, or even close: only a finite variance and a large enough $n$. Everything from the exact normal case then carries over, with "exactly $1-\alpha$" weakened to "approximately $1-\alpha$".

:::example A proportion, three ways
The tea taster of [[hypothesis-testing]] gets $s = 6$ of $n = 10$ right. What is a $95\%$ interval for her true ability $\theta$?

The count is binomial, $S_n \sim \mathrm{Bin}(n, \theta)$, with mean $n\theta$ and variance $n\theta(1-\theta)$, so by the CLT

$$
S_n^* = \frac{S_n - n\theta}{\sqrt{n\,\theta(1-\theta)}} \approx N(0,1)
$$

and with $\Phi = \Phi^{-1}(1-\alpha/2) = 1.96$ the pivot inequality is

$$
\left|\frac{S_n - n\theta}{\sqrt{n\,\theta(1-\theta)}}\right| \leq \Phi
\qquad\Longleftrightarrow\qquad
(S_n - n\theta)^2 \leq \Phi^2\, n\,\theta(1-\theta)
$$

This is where it gets awkward: $\theta$ appears on **both sides**, inside the variance as well as the mean. There are three ways out.

**Solve the quadratic exactly.** Rearranging gives $\theta^2(n + \Phi^2) - \theta(2S_n + \Phi^2) + \frac{S_n^2}{n} \leq 0$, whose roots are

$$
\theta_{1,2} = \frac{(2S_n + \Phi^2) \pm \sqrt{(2S_n + \Phi^2)^2 - 4(n + \Phi^2)\frac{S_n^2}{n}}}{2(n + \Phi^2)}
$$

This is the **Wilson score interval**, and it is the honest answer. For $s = 6$, $n = 10$ it gives $[0.313,\ 0.832]$.

**Bound the variance.** Since $\theta(1-\theta) \leq \tfrac14$ always, with equality at $\theta = \tfrac12$, replacing it by its maximum gives a conservative interval in which $\theta$ no longer appears on the right:

$$
\left[\hat{\theta} - \frac{\Phi}{2\sqrt{n}},\ \hat{\theta} + \frac{\Phi}{2\sqrt{n}}\right], \qquad \hat{\theta} = \frac{S_n}{n}
$$

For $s = 6$, $n = 10$: $0.6 \pm \frac{1.96}{2\sqrt{10}} = 0.6 \pm 0.310$, giving $[0.290,\ 0.910]$.

**Plug in the estimate.** Replace the unknown $\theta$ inside the variance by $\hat\theta$, a second approximation on top of the CLT:

$$
\left[\hat{\theta} - \Phi\sqrt{\frac{\hat{\theta}(1-\hat{\theta})}{n}},\ \hat{\theta} + \Phi\sqrt{\frac{\hat{\theta}(1-\hat{\theta})}{n}}\right]
$$

For $s = 6$, $n = 10$: $0.6 \pm 1.96\sqrt{0.24/10} = 0.6 \pm 0.304$, giving $[0.296,\ 0.904]$. This is the **Wald interval**, the one taught most often and the one that behaves worst near $\theta = 0$ or $1$.

At $n = 100$ with the same $\hat\theta = 0.6$, all three tighten and converge:

| Method | $n = 10$ | $n = 100$ |
| --- | --- | --- |
| Wilson (exact quadratic) | $[0.313,\ 0.832]$ | $[0.502,\ 0.691]$ |
| Conservative ($\theta(1-\theta) \leq \tfrac14$) | $[0.290,\ 0.910]$ | $[0.502,\ 0.698]$ |
| Wald (plug-in) | $[0.296,\ 0.904]$ | $[0.504,\ 0.696]$ |

At $n = 10$ the approximations disagree noticeably, and the asymmetry of the Wilson interval, which is pulled toward $\tfrac12$, is the honest signal that a normal approximation to $10$ binomial trials is being pushed. By $n = 100$ the three nearly coincide.
:::

:::warning The source's quadratic has no real roots
It gives the discriminant as $(2S_n + \Phi^2)^2 - 4nS_n^2\left(1 + \frac{\Phi^2}{n}\right)$, which expands to $(2S_n + \Phi^2)^2 - 4S_n^2(n + \Phi^2)$, a factor of $n$ too large in the subtracted term. At $s = 6$, $n = 10$ that evaluates to $250.96 - 1993.2 < 0$, so the formula returns no interval at all.

The correct subtracted term is $4(n + \Phi^2)\frac{S_n^2}{n}$, giving $250.96 - 199.32 = 51.64$ and the roots $[0.3127, 0.8317]$ above. The source's own quoted answer, $[0.3127, 0.8318]$, is right, so only the printed formula is wrong.

Its plug-in expression is similarly mistyped as $\frac{\Phi}{\sqrt{n}}\sqrt{\frac{\hat\theta(1-\hat\theta)}{n}}$, dividing by $n$ twice; the quoted numbers again correspond to the correct single division.
:::

## The duality with tests

A confidence interval and a [[hypothesis-testing|hypothesis test]] are the same computation read in two directions.

The $1-\alpha$ confidence interval is exactly **the set of null values $\theta_0$ that a two-sided level-$\alpha$ test would not reject.** Both come from inverting the same pivot; the test fixes $\theta_0$ and asks about the data, the interval fixes the data and asks about $\theta_0$.

That is why the interval is usually the better thing to report. A test returns one bit. The interval returns the whole set of values compatible with the data, which answers the test's question for every $\theta_0$ at once and, unlike a p-value, carries the units and the magnitude of the effect.
