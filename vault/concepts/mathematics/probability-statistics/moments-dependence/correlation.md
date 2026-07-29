---
title: Correlation
type: concept
created: 2026-07-03
updated: 2026-07-28
tags: [math, probability]
status: draft
sources: ["src:06a18ab7a9", "src:a18d1c4d20"]
---

# Correlation

[[covariance|Covariance]] measures how two [[random-variables|random variables]] move together, but its units are the product of the two original units. **Correlation** removes those units. It rescales covariance by the two standard deviations, so the result is a unitless number between $-1$ and $1$.

For nonconstant random variables $X$ and $Y$, the **Pearson correlation coefficient** is

$$
\rho_{X,Y} =
\frac{\mathrm{Cov}(X, Y)}{\sigma_X\,\sigma_Y}
=
\frac{\mathbb{E}\big[(X - \mathbb{E}[X])(Y - \mathbb{E}[Y])\big]}
{\sqrt{\mathrm{Var}(X)}\sqrt{\mathrm{Var}(Y)}}.
$$

The sign gives the direction of the linear relationship. A positive value means large $X$ tends to appear with large $Y$. A negative value means large $X$ tends to appear with small $Y$. The magnitude gives the strength of that linear relationship, with $+1$ and $-1$ meaning a perfect line. A value near $0$ means **uncorrelated**, not necessarily unrelated.

![Scatter plots with positive, negative, and weak linear correlation|560](../../../../assets/correlation/linear-correlation.png)

Common strength labels such as "weak", "moderate", and "strong" are only rules of thumb. The same coefficient can be impressive in a noisy social-science setting and weak in a calibrated physical measurement.

:::warning Correlation is not causation
Correlation only describes association. Ice-cream sales and drownings can both rise in summer, but buying ice cream is not what makes swimming more dangerous. A hidden variable such as temperature can move both variables at once. This is the same kind of confounding that makes [[independence|conditional independence]] and Simpson's paradox important.
:::

## Why it lies between -1 and 1

Let $U = X - \mathbb{E}[X]$ and $V = Y - \mathbb{E}[Y]$. Then $\mathrm{Cov}(X, Y) = \mathbb{E}[UV]$, $\sigma_X^2 = \mathbb{E}[U^2]$, and $\sigma_Y^2 = \mathbb{E}[V^2]$. [[inner-product#the-cauchy-schwarz-inequality|Cauchy-Schwarz]] gives

$$
|\mathbb{E}[UV]| \leq \sqrt{\mathbb{E}[U^2]}\sqrt{\mathbb{E}[V^2]},
$$

so $|\rho_{X,Y}| \leq 1$ after dividing by $\sigma_X\sigma_Y$. Equality means one centered variable is a scalar multiple of the other. In plain terms: all the points lie on a line.

## Sample Pearson correlation

For paired observations $(x_1,y_1),\ldots,(x_n,y_n)$, the sample Pearson correlation is

$$
r =
\frac{\sum_{i=1}^{n}(x_i-\bar{x})(y_i-\bar{y})}
{\sqrt{\sum_{i=1}^{n}(x_i-\bar{x})^2}\sqrt{\sum_{i=1}^{n}(y_i-\bar{y})^2}},
$$

where $\bar{x}$ and $\bar{y}$ are the sample means. This is the sample [[covariance]] divided by the two sample standard deviations. The shortcut formula is often useful for hand calculation:

$$
r =
\frac{n\sum_i x_i y_i - \left(\sum_i x_i\right)\left(\sum_i y_i\right)}
{\sqrt{n\sum_i x_i^2 - \left(\sum_i x_i\right)^2}
\sqrt{n\sum_i y_i^2 - \left(\sum_i y_i\right)^2}}.
$$

:::example GPA and SAT scores
Suppose we measure GPA and SAT scores for seven students:

| Student | GPA $x_i$ | SAT $y_i$ |
| --- | ---: | ---: |
| 1 | 3.4 | 595 |
| 2 | 3.2 | 520 |
| 3 | 3.9 | 715 |
| 4 | 2.3 | 405 |
| 5 | 3.9 | 680 |
| 6 | 2.5 | 490 |
| 7 | 3.5 | 565 |

The sufficient sums are

$$
\sum_i x_i = 22.7,\quad
\sum_i y_i = 3970,\quad
\sum_i x_i y_i = 13261.5,\quad
\sum_i x_i^2 = 76.01,\quad
\sum_i y_i^2 = 2321400.
$$

Then

$$
r =
\frac{7(13261.5) - 22.7(3970)}
{\sqrt{7(76.01) - 22.7^2}\sqrt{7(2321400) - 3970^2}}
\approx 0.947.
$$

The data have a strong positive linear association: higher GPAs tend to appear with higher SAT scores in this small sample.
:::

## Nonlinear relationships and outliers

Pearson correlation is a linear summary. It can miss a strong nonlinear relationship, because upward and downward deviations can cancel.

![Scatter plots where linear correlation misses nonlinear structure|600](../../../../assets/correlation/nonlinear-correlation.png)

It is also sensitive to outliers. One extreme point can create or destroy a linear trend, so scatter plots matter more than the single coefficient.

![An outlier changing the apparent correlation|460](../../../../assets/correlation/outlier-effect.png)

## Spearman rank correlation

**Spearman's rank correlation** measures monotone association rather than linear association. Replace each value by its rank, then compute the Pearson correlation of those ranks. This makes Spearman correlation respond to "as $X$ increases, $Y$ usually increases" even when the relationship is curved.

If all ranks are unique and $d_i$ is the difference between the two ranks for observation $i$, then

$$
r_s = 1 - \frac{6\sum_{i=1}^{n}d_i^2}{n(n^2 - 1)}.
$$

With ties, use average ranks and compute Pearson correlation on the ranked data directly.

![Pearson and Spearman correlation compared on curved monotone data|560](../../../../assets/correlation/spearman-vs-pearson.png)

## Correlation matrices

A **[[matrices|correlation matrix]]** stores pairwise correlations among several variables. Entry $(i,j)$ is the correlation between variables $X_i$ and $X_j$. The diagonal entries are $1$, and the matrix is symmetric. It is useful for spotting redundant features, clusters of related measurements, and variables that may need a closer look in a [[joint-distributions|joint distribution]].

## Related time-series ideas

Cross-correlation, autocorrelation, and partial autocorrelation reuse the same idea in signals and time series. **Cross-correlation** compares one series with shifted versions of another. **Autocorrelation** compares a series with shifted versions of itself. **Partial autocorrelation** asks for the correlation at a lag after removing the effect of shorter lags.

Those ideas deserve a focused time-series page because the interpretation depends on stationarity, lag choice, and model class. The useful takeaway here is simpler: correlation becomes a function of lag once order in time matters.
