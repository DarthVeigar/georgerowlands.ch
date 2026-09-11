---
title: Likelihood Ratio Test
type: concept
created: 2026-09-11
updated: 2026-09-11
tags: [math, probability, theory]
status: draft
sources: ["src:131df51ea1"]
---

# Likelihood Ratio Test

> Which hypothesis explains the data better, and by how much?

[[hypothesis-testing]] leaves one question open: the test statistic and critical region were chosen by intuition. More correct guesses support "she can taste the difference", so count the correct guesses. That works, but it is not a method.

The **likelihood ratio test** is the method, and under the right conditions it is provably the best one available.

## The statistic

Take two **simple** hypotheses,

$$
H_0: \theta = \theta_0 \quad \text{and} \quad H_A: \theta = \theta_A
$$

with $\theta_0 \neq \theta_A$ both fixed and known, and assume $X_1, \ldots, X_n$ are jointly discrete or jointly continuous under both, so the likelihood is defined in each case. For i.i.d. data,

$$
\mathcal{L}(x_1, \ldots, x_n; \theta) = \begin{cases}
\prod_{i=1}^{n} p_{X_i}(x_i; \theta) & \text{discrete} \\
\prod_{i=1}^{n} f_{X_i}(x_i; \theta) & \text{continuous}
\end{cases}
$$

The **likelihood ratio statistic** compares the two:

$$
R(x_1, \ldots, x_n) = \frac{\mathcal{L}(x_1, \ldots, x_n \mid \theta_A)}{\mathcal{L}(x_1, \ldots, x_n \mid \theta_0)}
$$

with the convention $R = \infty$ when the denominator is zero. The test uses $T = R(X_1, \ldots, X_n)$ and rejects $H_0$ when $R$ is large, so

$$
K = (c, \infty)
$$

The reasoning is exactly what "evidence" should mean: if the observed data would be very rare under $H_0$ but unremarkable under $H_A$, that is evidence against $H_0$. Each likelihood is a number in $[0,1]$ for a probability mass function, but their **ratio** is unbounded above, so it can express arbitrarily strong evidence:

$$
\frac{0.99}{0.01} = 99 \quad\text{or}\quad \frac{0.1}{0.9} \approx 0.111 \quad\text{or}\quad \frac{0.5}{0.5} = 1
$$

A ratio of $1$ is complete indifference between the two models.

As with [[maximum-likelihood-estimation|maximum likelihood]], products are awkward and logs are not, so in practice one works with the **log-likelihood ratio**

$$
\lambda(x_1, \ldots, x_n) = \log R(x_1, \ldots, x_n) = \ell(x_1, \ldots, x_n \mid \theta_A) - \ell(x_1, \ldots, x_n \mid \theta_0)
$$

a difference of log-likelihoods, which for i.i.d. data is a sum over observations.

## The Neyman-Pearson lemma

Jerzy Neyman and Egon Pearson set this test up in the 1930s and proved that it is optimal.

For two simple hypotheses, let the likelihood ratio test $(T, K)$ have level $\hat{\alpha} = \mathbb{P}_{\theta_0}(T \in K)$. Then for **any** other test $(T', K')$ whose level is no larger,

$$
\mathbb{P}_{\theta_0}(T' \in K') \leq \hat{\alpha} \quad \implies \quad \mathbb{P}_{\theta_A}(T' \in K') \leq \mathbb{P}_{\theta_A}(T \in K)
$$

No test with at most the same false positive rate has more power. The likelihood ratio test is the **most powerful** test at its level, and the ordering by likelihood ratio is the right ordering of "extremeness".

This is the theoretical justification for the ad-hoc choices made earlier: when the intuitive statistic happens to be a monotone function of the likelihood ratio, the intuitive test **is** the optimal one. Both examples below are of that kind.

## Composite hypotheses

Simple-versus-simple is rare. The **generalized likelihood ratio test** extends the idea by taking the best fit available under each hypothesis:

$$
R(x_1, \ldots, x_n) = \frac{\sup_{\theta \in \Theta_A} \mathcal{L}(x_1, \ldots, x_n \mid \theta)}{\sup_{\theta \in \Theta_0} \mathcal{L}(x_1, \ldots, x_n \mid \theta)}
$$

and rejecting when it is large. The suprema turn "how likely is the data under this value" into "how likely under the most favourable value in this set", which is the only thing a composite hypothesis can be asked.

The Neyman-Pearson guarantee does not survive the generalization in full, but the resulting tests are good, and in many standard models they are provably optimal within a restricted class.

:::note The other convention
The generalized ratio is at least as often written the other way up, $\Lambda = \sup_{\Theta_0}\mathcal{L} \,/\, \sup_{\Theta}\mathcal{L}$, with the whole parameter space in the denominator and rejection when $\Lambda$ is **small**. The two carry the same information; the form above matches the simple-hypothesis version on this page, which is why the source uses it.
:::

:::example The tea-tasting lady
With $X_i \sim \text{Bernoulli}(\theta)$ i.i.d., $x_i \in \{0,1\}$ and $S_n = \sum_i x_i$, the mass function is

$$
p_X(x_i; \theta) = \theta^{x_i} (1 - \theta)^{1 - x_i}
$$

so the joint likelihood collapses to a function of $S_n$ alone:

$$
\mathcal{L}(x_1, \ldots, x_n \mid \theta) = \prod_{i=1}^n p_X(x_i; \theta) = \theta^{S_n} (1 - \theta)^{n - S_n}
$$

Under the null $H_0: \theta = \tfrac12$ everything cancels:

$$
\mathcal{L}(x_1, \ldots, x_n \mid H_0) = \left(\tfrac{1}{2}\right)^{S_n}\left(\tfrac{1}{2}\right)^{n-S_n} = \left(\tfrac{1}{2}\right)^n = \frac{1}{2^n}
$$

The alternative $H_A: \theta > \tfrac12$ is composite; rather than take a supremum, fix a representative $\theta_A$ and watch how the ratio behaves as it varies. Then

$$
\begin{align*}
R(x_1, \ldots, x_n; \tfrac{1}{2}, \theta_A) &= \frac{\theta_A^{S_n} (1 - \theta_A)^{n - S_n}}{\left(\frac{1}{2}\right)^n} \\
&= \left(\frac{\theta_A}{\frac{1}{2}}\right)^{S_n} \left(\frac{1 - \theta_A}{\frac{1}{2}}\right)^{n - S_n} \\
&= \left(2 \theta_A\right)^{S_n} \left(2 (1 - \theta_A)\right)^{n - S_n}
\end{align*}
$$

Since $\theta_A > \tfrac12$, the first base satisfies $2 \geq 2\theta_A > 1$ and the second $0 < 2(1-\theta_A) < 1$. So raising $S_n$ multiplies by something bigger than one and divides by something smaller than one: **the ratio increases with $S_n$**, which is exactly the intuition that more correct calls are more evidence.

Concretely at $\theta_A = 0.7$, where $2\theta_A = 1.4$ and $2(1-\theta_A) = 0.6$,

$$
R = (1.4)^{S_n}(0.6)^{10 - S_n}
$$

| $S_n$ | $R$ |
| --- | --- |
| 3 | $0.077$ |
| 5 | $0.418$ |
| 7 | $2.277$ |

so the evidence only turns in her favour somewhere between $5$ and $7$ correct calls. In logs the monotonicity is even plainer:

$$
\begin{align*}
\lambda(x_1, \ldots, x_n; \theta_0, \theta_A) &= S_n \log\theta_A + (n - S_n)\log(1 - \theta_A) - \left(S_n \log\tfrac{1}{2} + (n - S_n)\log\tfrac{1}{2}\right) \\
&= S_n \left(\log\theta_A - \log\tfrac{1}{2}\right) + (n - S_n)\left(\log(1 - \theta_A) - \log\tfrac{1}{2}\right) \\
&= S_n \log(2 \theta_A) + (n - S_n) \log(2 (1 - \theta_A))
\end{align*}
$$

which is linear and increasing in $S_n$.

So the likelihood ratio statistic is a **monotone function** of $T = \sum_i x_i$, and the two tests are the same test. Neyman-Pearson therefore says the count of correct guesses was not just a reasonable choice, it was the optimal one.
:::

:::example Normal model with known variance
Let $X_1, \ldots, X_n \sim N(\theta, \sigma^2)$ i.i.d. with $\sigma^2$ known and $\theta \in \mathbb{R}$ unknown, so

$$
f_X(x_i, \theta) = \frac{1}{\sqrt{2 \pi \sigma^2}} \exp\left(-\frac{(x_i - \theta)^2}{2 \sigma^2}\right)
$$

and the joint likelihood is

$$
\mathcal{L}(x_1, \ldots, x_n \mid \theta) = \left(\frac{1}{\sqrt{2 \pi \sigma^2}}\right)^n \exp\left(-\frac{1}{2 \sigma^2} \sum_{i=1}^n (x_i - \theta)^2\right)
$$

Testing $H_0: \theta = \mu_0$ against $H_A: \theta = \mu_A$, the normalizing constants cancel:

$$
\begin{align*}
R(x_1, \ldots, x_n)
&= \frac{\exp\left(-\frac{1}{2\sigma^2} \sum_i (x_i - \mu_A)^2\right)}{\exp\left(-\frac{1}{2\sigma^2} \sum_i (x_i - \mu_0)^2\right)} \\
&= \exp\left(\frac{1}{2\sigma^2}\left[ \sum_i (x_i - \mu_0)^2 - \sum_i (x_i - \mu_A)^2 \right]\right)
\end{align*}
$$

Expanding the bracket makes the dependence on the data explicit. The $x_i^2$ terms cancel, which is the point:

$$
\begin{align*}
& \sum_{i=1}^n (x_i - \mu_0)^2 - \sum_{i=1}^n (x_i - \mu_A)^2 \\
&= \sum_{i=1}^n \Big[ (x_i^2 - 2x_i \mu_0 + \mu_0^2) - (x_i^2 - 2x_i \mu_A + \mu_A^2) \Big] \\
&= \sum_{i=1}^n \big[2x_i(\mu_A - \mu_0) + (\mu_0^2 - \mu_A^2)\big] \\
&= 2(\mu_A - \mu_0) \sum_{i=1}^n x_i + n(\mu_0^2 - \mu_A^2)
\end{align*}
$$

so that

$$
R(x_1, \ldots, x_n) = \exp\left(\frac{\mu_A - \mu_0}{\sigma^2} \sum_{i=1}^n x_i + \frac{n}{2\sigma^2}(\mu_0^2 - \mu_A^2)\right)
$$

and taking logs,

$$
\lambda(x_1, \ldots, x_n) = \frac{\mu_A - \mu_0}{\sigma^2} \sum_{i=1}^n x_i + \frac{n}{2\sigma^2}(\mu_0^2 - \mu_A^2)
$$

Everything but $\sum_i x_i$ is constant once $n$, $\sigma^2$, $\mu_0$ and $\mu_A$ are fixed, so the sufficient statistic is again a sum:

$$
T = \sum_{i=1}^n X_i
$$

and Neyman-Pearson again certifies the obvious choice. This is where the [[z-and-t-tests|z-test]] comes from.

**The direction depends on the sign of $\mu_A - \mu_0$**, which is easy to miss. The coefficient of $T$ in $\lambda$ is $(\mu_A - \mu_0)/\sigma^2$, so:

- if $\mu_A > \mu_0$, then $\lambda$ increases with $T$ and large $T$ is the evidence, giving $K = (c_{(>)}, \infty)$;
- if $\mu_A < \mu_0$, then $\lambda$ **decreases** with $T$ and small $T$ is the evidence, giving $K = (-\infty, c_{(<)})$.

Either way the threshold is chosen to control the type 1 error, $\mathbb{P}_{\mu_0}(T \in K) \leq \alpha$, which needs the null distribution of $T$. For a sum of i.i.d. normals that is immediate:

$$
T \sim N(n \mu_0, n \sigma^2) \quad\text{under } H_0, \qquad Z = \frac{T - n\mu_0}{\sqrt{n\sigma^2}} \sim N(0, 1)
$$

For the upper-tail case, solving $\mathbb{P}_{\mu_0}(T > c) = \alpha$ gives

$$
\begin{align*}
\mathbb{P}\left(Z > \frac{c - n\mu_0}{\sqrt{n\sigma^2}}\right) &= \alpha \\
\frac{c - n\mu_0}{\sqrt{n\sigma^2}} &= \Phi^{-1}(1-\alpha) \\
c &= n\mu_0 + \sqrt{n\sigma^2}\, \Phi^{-1}(1-\alpha)
\end{align*}
$$

where $\Phi^{-1}$ is the standard normal quantile function. The lower-tail case is the same computation with $\alpha$ in place of $1 - \alpha$:

$$
c = \begin{cases}
c_{(>)} = n\mu_0 + \sqrt{n\sigma^2}\, \Phi^{-1}(1-\alpha) & \text{if } \mu_A > \mu_0 \\
c_{(<)} = n\mu_0 + \sqrt{n\sigma^2}\, \Phi^{-1}(\alpha) & \text{if } \mu_A < \mu_0
\end{cases}
$$

This is the same quantile calculation as for a [[confidence-intervals|confidence interval]], which is not a coincidence: the two are inverses of each other.
:::

:::warning A sign error in the source's lower threshold
The source gives the lower-tail threshold as $c_{(<)} = n\mu_0 - \sqrt{n\sigma^2}\,\Phi^{-1}(\alpha)$. Since $\Phi^{-1}(\alpha) < 0$ for $\alpha < \tfrac12$, that expression puts $c_{(<)}$ **above** $n\mu_0$, so the "reject when $T$ is small" region would cover more than half the null distribution and the level would be $1 - \alpha$ rather than $\alpha$.

The correct threshold is $n\mu_0 + \sqrt{n\sigma^2}\,\Phi^{-1}(\alpha)$, equivalently $n\mu_0 - \sqrt{n\sigma^2}\,\Phi^{-1}(1-\alpha)$: the minus sign goes with $1 - \alpha$, not with $\alpha$.
:::
