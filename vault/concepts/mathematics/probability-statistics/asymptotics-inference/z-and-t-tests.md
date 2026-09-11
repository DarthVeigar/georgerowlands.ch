---
title: Z-Tests and T-Tests
type: concept
created: 2026-09-11
updated: 2026-09-11
tags: [math, probability, theory]
status: draft
sources: ["src:131df51ea1"]
---

# Z-tests and t-tests

> The standard tests for a mean. Which one you use depends on a single question: do you know the variance?

These are the workhorse instances of [[hypothesis-testing]], and the [[likelihood-ratio-test]] is what justifies them: for a normal mean, the optimal statistic really is the sample mean.

## Z-test

The **z-test** handles the mean of a normal distribution when the variance $\sigma^2$ is **known**. The name comes from the test statistic being standardized to a $Z \sim N(0,1)$ under the null.

For $X_1, \ldots, X_n \sim N(\theta, \sigma^2)$ i.i.d. with $\sigma^2$ known, test

$$
H_0: \theta = \theta_0
$$

against one of

- **one-sided**: $H_A: \theta > \theta_0$ (right) or $H_A: \theta < \theta_0$ (left);
- **two-sided**: $H_A: \theta \neq \theta_0$.

Which one is right is a question about the science, not the data, and it has to be settled before looking.

The estimator is the sample mean, standardized:

$$
\bar{X}_n = \frac{1}{n} \sum_{i=1}^n X_i, \qquad Z = \frac{\bar{X}_n - \theta_0}{\sigma / \sqrt{n}} \sim N(0, 1) \quad \text{under } H_0
$$

The critical region depends on the alternative, and in each case the threshold is a standard normal quantile.

**Right one-sided**, against $H_A: \theta > \theta_0$. Reject for large $Z$, so $K = (c_{(>)}, \infty)$ with

$$
\mathbb{P}_{\theta_0}(Z > c_{(>)}) = 1 - \Phi(c_{(>)}) = \alpha \quad \implies \quad c_{(>)} = \Phi^{-1}(1 - \alpha)
$$

In terms of the sample mean itself, reject when

$$
\bar{X}_n > \theta_0 + \frac{\sigma}{\sqrt{n}}\, \Phi^{-1}(1 - \alpha)
$$

**Left one-sided**, against $H_A: \theta < \theta_0$. Reject for small $Z$, so $K = (-\infty, c_{(<)})$ with

$$
\mathbb{P}_{\theta_0}(Z < c_{(<)}) = \Phi(c_{(<)}) = \alpha \quad \implies \quad c_{(<)} = \Phi^{-1}(\alpha)
$$

and by the symmetry of the normal, $\Phi^{-1}(\alpha) = -\Phi^{-1}(1-\alpha)$, so the two thresholds are mirror images.

**Two-sided**, against $H_A: \theta \neq \theta_0$. Reject for large $|Z|$, so

$$
K = (-\infty, -c_{(=)}) \cup (c_{(=)}, \infty)
$$

and the level is split between the two tails. By symmetry each gets $\alpha/2$:

$$
\mathbb{P}_{\theta_0}(|Z| > c_{(=)}) = \alpha \quad \implies \quad c_{(=)} = \Phi^{-1}(1 - \alpha/2)
$$

That halving is the price of not committing to a direction: at $\alpha = 0.05$ the threshold moves from $1.645$ to $1.96$, so a two-sided test needs stronger evidence for the same level.

:::note The source's two-sided region
It writes $K = (-\infty, c_{(=)}) \cup (c_{(=)}, \infty)$, without the minus sign on the lower endpoint. As written the two pieces cover the whole line except a point, and the accompanying $\mathbb{P}(Z < c_{(=)})$ should be $\mathbb{P}(Z < -c_{(=)})$. Its own p-value section later writes the two-tailed family correctly as $(-\infty, -t) \cup (t, \infty)$.
:::

:::example Ostrich eggs
Mr. Smith and Dr. Thurston disagree about the mean weight of ostrich eggs. They weigh $n = 8$ of them, in grams:

$$
1090,\ 1150,\ 1170,\ 1080,\ 1210,\ 1230,\ 1180,\ 1140
$$

modelled as $X_1, \ldots, X_8 \sim N(\theta, \sigma^2)$ with $\sigma = 55$ known. The sample mean is

$$
\bar{X}_8 = \frac{9250}{8} = 1156.25
$$

**Dr. Thurston tests Mr. Smith's claim.** At $\alpha = 0.05$,

$$
H_0: \theta = 1100 \quad \text{against} \quad H_A: \theta > 1100
$$

with critical value $\Phi^{-1}(0.95) \approx 1.645$ and statistic

$$
Z = \frac{1156.25 - 1100}{55 / \sqrt{8}} \approx 2.89 \;>\; 1.645
$$

so $H_0$ is rejected.

**Mr. Smith tests Dr. Thurston's claim.** Same data, other direction:

$$
H_0: \theta = 1200 \quad \text{against} \quad H_A: \theta < 1200
$$

with critical value $\Phi^{-1}(0.05) \approx -1.645$ and

$$
Z = \frac{1156.25 - 1200}{55 / \sqrt{8}} \approx -2.25 \;<\; -1.645
$$

so this $H_0$ is rejected too. Neither claimed value survives, and the true mean is somewhere between them.
:::

:::info Two tests are not an interval
The example's conclusion, that the mean is "between 1100g and 1200g", is the right *idea* and the wrong *instrument*. Each test controls its own error rate at $5\%$; running two and combining the conclusions does not give a statement with a $5\%$ error rate, and nothing here says how far inside the range the mean is.

The tool that answers the question directly is a [[confidence-intervals|confidence interval]], which reports every value that would **not** be rejected, with one stated coverage level. Tests and intervals are two readings of the same calculation, and when the question is "what values are plausible" rather than "is this specific value plausible", the interval is the one to report.
:::

## T-test

The **t-test** is the same test when the variance is **unknown**, which is the situation almost always.

For $X_1, \ldots, X_n \sim N(\theta, \sigma^2)$ i.i.d. with both parameters unknown, testing $H_0: \theta = \theta_0$ is strictly a **composite** null, since $\sigma^2$ is unspecified:

$$
\Theta_0 = \{\theta_0\} \times (0, \infty)
$$

Estimate the variance from the data with the unbiased sample variance

$$
S^2 = \frac{1}{n-1} \sum_{i=1}^n (X_i - \bar{X}_n)^2
$$

and substitute it into the standardization. The result is the **t-statistic**, which follows a [[t-distribution]] rather than a normal:

$$
T = \frac{\bar{X}_n - \theta_0}{S / \sqrt{n}} \sim t_{n-1} \quad \text{under } H_0
$$

Everything else is unchanged; only the quantiles come from a different table:

- **right one-sided** against $H_A: \theta > \theta_0$: reject when $T > t_{n-1,\, 1 - \alpha}$;
- **left one-sided** against $H_A: \theta < \theta_0$: reject when $T < t_{n-1,\, \alpha}$;
- **two-sided** against $H_A: \theta \neq \theta_0$: reject when $|T| > t_{n-1,\, 1 - \alpha/2}$.

Because the t-distribution has heavier tails, its quantiles are further out than the normal's, so the t-test is **more conservative**. That is the cost of not knowing $\sigma^2$, and it shrinks as $n$ grows.

:::note What follows the t-distribution
The source says "the sample mean follows a t-distribution with $n-1$ degrees of freedom". It is the *standardized* sample mean, divided by $S/\sqrt{n}$, that does. The sample mean itself is normal.
:::

:::example Ostrich eggs without the known variance
The same eggs, now without assuming $\sigma$. The sample mean is still $1156.25$ and the sample variance is

$$
S^2 = \frac{1}{n-1} \sum_{i=1}^n (X_i - \bar{X}_n)^2 = \frac{19587.5}{7} = 2798.21, \qquad S \approx 52.90
$$

**Dr. Thurston's test**, $H_0: \theta = 1100$ against $H_A: \theta > 1100$ at $\alpha = 0.05$, with $t_{7,\,0.95} \approx 1.895$:

$$
T = \frac{1156.25 - 1100}{52.90 / \sqrt{8}} \approx 3.008 \;>\; 1.895
$$

**Mr. Smith's test**, $H_0: \theta = 1200$ against $H_A: \theta < 1200$, with $t_{7,\,0.05} = -t_{7,\,0.95} \approx -1.895$:

$$
T = \frac{1156.25 - 1200}{52.90 / \sqrt{8}} \approx -2.339 \;<\; -1.895
$$

Both are rejected again. Note that the t-statistics are slightly *larger* in magnitude than the z-statistics were, because the estimated standard deviation $52.90$ came out below the assumed $55$, while the thresholds moved further out. Which effect wins is not decidable in advance.
:::

:::note A slip in the source's intermediate step
It writes the computational form of the sample variance as $\frac{1}{n}\left(\sum_i X_i^2 - n\bar{X}^2\right)$, with $\frac1n$, immediately after defining $S^2$ with $\frac{1}{n-1}$. The divisor must be $n-1$ for the identity to hold, and its own numerical answer $2798.21$ does use $n-1$: the sum of squared deviations is $19587.5$, and $19587.5/7 = 2798.21$ while $19587.5/8 = 2448.44$.
:::

## Two-sample tests

More often the question is not about one mean but about **two populations**: does the new drug lower blood pressure more than the standard one? The data are two samples, possibly of different sizes, and the question is whether the observed difference in means is larger than chance variation would produce.

Two settings, and choosing the wrong one is a common and consequential error.

- **Paired**, where each observation in one sample has a natural partner in the other: the same patient before and after treatment.
- **Unpaired**, where the samples are independent: different patients in two arms of a trial.

### Paired

With measurements $X_1, \ldots, X_n$ (before) and $Y_1, \ldots, Y_n$ (after) on the same $n$ subjects, and pairs independent of each other, the trick is to **collapse to one sample** by differencing:

$$
Z_i = X_i - Y_i, \quad i = 1, \ldots, n
$$

The differences are normal, with

$$
\mathbb{E}[Z_i] = \mathbb{E}[X_i] - \mathbb{E}[Y_i] = \mu_X - \mu_Y
$$

and, **if $X_i$ and $Y_i$ are independent within a pair** and share a variance $\sigma^2$,

$$
\mathrm{Var}[Z_i] = \mathrm{Var}[X_i] + \mathrm{Var}[Y_i] = 2\sigma^2
$$

so $Z_i \sim N(\mu_X - \mu_Y,\, 2\sigma^2)$. The normal family being closed under linear combinations is what makes this work at all.

The two-sample question becomes a one-sample question about the mean of the $Z_i$:

$$
\begin{align*}
H_0&: \mu_X = \mu_Y \qquad (\mu_X - \mu_Y = 0) \\
H_A&: \mu_X \neq \mu_Y \qquad (\mu_X - \mu_Y \neq 0)
\end{align*}
$$

With $\sigma^2$ known, use a z-test on the differences:

$$
Z = \frac{\bar{Z}}{\sqrt{2\sigma^2 / n}} \sim N(0,1) \quad\text{under } H_0, \qquad \bar{Z} = \frac{1}{n}\sum_{i=1}^n Z_i
$$

With $\sigma^2$ unknown, estimate the variance of the differences directly and use a t-test:

$$
S_Z^2 = \frac{1}{n-1} \sum_{i=1}^n (Z_i - \bar{Z})^2, \qquad T = \frac{\bar{Z} - 0}{S_Z / \sqrt{n}} \sim t_{n-1} \quad\text{under } H_0
$$

The $0$ in the numerator is the null value: the hypothesis is that the mean difference is zero.

:::warning Within-pair independence is the wrong assumption, and the t-test does not need it
The source assumes $X_i$ and $Y_i$ are independent within a pair, which is what gives $\mathrm{Var}[Z_i] = 2\sigma^2$. But pairing is used precisely *because* the two measurements are **correlated**: a patient with high blood pressure before tends to have high blood pressure after. In general

$$
\mathrm{Var}[Z_i] = \sigma_X^2 + \sigma_Y^2 - 2\,\mathrm{Cov}(X_i, Y_i)
$$

and positive covariance makes this **smaller** than $2\sigma^2$. That reduction is the entire benefit of pairing: differencing cancels the subject-to-subject variation and leaves only the treatment effect, which is why a paired design is more powerful than an unpaired one on the same number of measurements.

The t-test version above is unaffected, because $S_Z^2$ estimates $\mathrm{Var}[Z_i]$ from the differences themselves, whatever the correlation. Only the known-variance z-test needs a value for $\mathrm{Var}[Z_i]$, and $2\sigma^2$ is the right value only in the uncorrelated case the pairing was meant to exploit.
:::

:::example Blood pressure before and after treatment
Six patients, variance unknown, so a paired t-test.

| Patient | Before ($X_i$) | After ($Y_i$) | $Z_i = X_i - Y_i$ |
| --- | :---: | :---: | :---: |
| 1 | 140 | 130 | 10 |
| 2 | 135 | 132 | 3 |
| 3 | 150 | 140 | 10 |
| 4 | 145 | 143 | 2 |
| 5 | 138 | 132 | 6 |
| 6 | 142 | 139 | 3 |

The mean difference and its sample variance are

$$
\bar{Z} = \frac{10 + 3 + 10 + 2 + 6 + 3}{6} = 5.67, \qquad S_Z^2 = \frac{1}{5}\sum_{i=1}^6 (Z_i - \bar{Z})^2 = 13.07
$$

and the statistic is

$$
T = \frac{\bar{Z}}{S_Z / \sqrt{n}} = \frac{5.667}{\sqrt{13.067 / 6}} = \frac{5.667}{1.476} \approx 3.84
$$

Compare against $t_{5,\,1-\alpha/2}$; at $\alpha = 0.05$ that is $2.571$, so the treatment effect is significant.
:::

:::warning The source's paired statistic is wrong by a factor
It reports $T \approx 8.3674$ for this data. Recomputing, $S_Z/\sqrt{n} = \sqrt{13.0667/6} = 1.4757$ and $5.6667 / 1.4757 = 3.84$. The written formula is also garbled as $\frac{\bar{Z}}{S_Z - 0/\sqrt{n}}$, with the null value misplaced inside the denominator; it belongs in the numerator as $\bar{Z} - 0$.

The conclusion is unchanged, since $3.84$ still exceeds $t_{5,0.975} = 2.571$ comfortably.
:::

### Unpaired

Now two independent samples of possibly different sizes:

$$
X_1, \ldots, X_n \sim N(\mu_X, \sigma^2), \qquad Y_1, \ldots, Y_m \sim N(\mu_Y, \sigma^2)
$$

with no pairing available, testing $H_0: \mu_X = \mu_Y$ against $H_A: \mu_X \neq \mu_Y$.

The statistic is the difference of **sample means**, not of sums:

$$
D = \bar{X}_n - \bar{Y}_m
$$

Averaging first is what makes the comparison fair when $n \neq m$; comparing $\sum_i X_i$ against $\sum_j Y_j$ would let the larger group dominate purely by being larger.

Each mean is normal, being an average of independent normals, and they are independent of each other:

$$
\bar{X}_n \sim N\!\left(\mu_X, \tfrac{\sigma^2}{n}\right), \qquad \bar{Y}_m \sim N\!\left(\mu_Y, \tfrac{\sigma^2}{m}\right)
$$

so

$$
\mathbb{E}[D] = \mu_X - \mu_Y, \qquad \mathrm{Var}[D] = \frac{\sigma^2}{n} + \frac{\sigma^2}{m} = \sigma^2\left(\frac{1}{n} + \frac{1}{m}\right)
$$

and $D \sim N\!\left(\mu_X - \mu_Y,\ \sigma^2\left(\frac{1}{n} + \frac{1}{m}\right)\right)$. Note that variances **add** even though the means are subtracted.

With $\sigma^2$ known, a z-test:

$$
T = \frac{\bar{X}_n - \bar{Y}_m}{\sigma \sqrt{\frac{1}{n} + \frac{1}{m}}} \sim N(0,1) \quad\text{under } H_0
$$

With $\sigma^2$ unknown, both groups estimate the same $\sigma^2$ by assumption, so the two estimates are **pooled**:

$$
S_X^2 = \frac{1}{n-1} \sum_{i=1}^n (X_i - \bar{X}_n)^2, \qquad S_Y^2 = \frac{1}{m-1} \sum_{j=1}^m (Y_j - \bar{Y}_m)^2
$$

$$
S^2 = \frac{(n-1) S_X^2 + (m-1) S_Y^2}{n + m - 2}
$$

a weighted average with the degrees of freedom as weights, which is the same thing as summing all the squared deviations from both groups and dividing by the total degrees of freedom. Pooling uses all the data for one quantity and is markedly more stable when the groups are small. The statistic is then

$$
T = \frac{\bar{X}_n - \bar{Y}_m}{S \sqrt{\frac{1}{n} + \frac{1}{m}}} \sim t_{n+m-2} \quad\text{under } H_0
$$

with $n + m - 2$ degrees of freedom, two having been spent on the two sample means.

:::example Two drugs
$n = 8$ patients on a new drug and $m = 10$ on the old one, measuring the reduction in blood pressure:

- new drug $X$: $12, 8, 11, 13, 7, 10, 9, 14$
- old drug $Y$: $8, 6, 9, 7, 5, 9, 10, 8, 7, 6$

Sample means and variances:

$$
\bar{X}_8 = \frac{84}{8} = 10.5, \qquad \bar{Y}_{10} = \frac{75}{10} = 7.5
$$

$$
S_X^2 = \frac{42}{7} = 6, \qquad S_Y^2 = \frac{22.5}{9} = 2.5
$$

Pooled:

$$
S^2 = \frac{7 \cdot 6 + 9 \cdot 2.5}{8 + 10 - 2} = \frac{64.5}{16} = 4.031
$$

and the statistic:

$$
T = \frac{10.5 - 7.5}{\sqrt{4.031 \left(\frac{1}{8} + \frac{1}{10}\right)}} = \frac{3}{\sqrt{0.907}} = \frac{3}{0.952} \approx 3.15
$$

Against $t_{16,\,0.975} \approx 2.12$ at $\alpha = 0.05$, so the new drug is significantly better.
:::

:::warning An arithmetic slip in the source's final step
It sets up the same computation and then writes $\frac{3}{0.951} \approx 2.85$. The division is $3 / 0.9524 = 3.15$, not $2.85$; every preceding quantity is correct. The conclusion is unchanged, since both exceed $2.12$.
:::

:::note When the variances are not equal
Pooling assumes both groups share one $\sigma^2$. When that is implausible, the pooled test is replaced by **Welch's t-test**, which estimates each variance separately and uses a fractional degrees-of-freedom correction. The source does not cover it, and it is the default in most software for good reason: it costs almost nothing when the variances *are* equal and is much safer when they are not.
:::
