---
title: Random forests
type: concept
created: 2026-07-28
updated: 2026-07-28
tags: [training, probability]
status: mature
sources: ["src:86c4c7000e"]
---

# Random forests

The fundamental insight behind ensemble methods is that combining multiple models can reduce [[variance]] and improve generalization. This is sometimes called the **"wisdom of crowds"** principle where aggregating diverse opinions often yields better estimates than any single expert. A classic example is Francis Galton's 1907 observation at a county fair: when 787 people guessed the weight of an ox, the median guess was remarkably accurate (within 1% of the true weight), even though most individual guesses were far off. The errors of individual guesses cancelled out when aggregated, leaving a highly accurate estimate.

To understand why ensembles work, we need to analyze the **[[bias-variance-tradeoff|bias-variance decomposition]]** of prediction error. For a regression problem with noisy target observations $y = f(\mathbf{x}) + \varepsilon$ where $\mathbb{E}[\varepsilon] = 0$ and $\mathrm{Var}[\varepsilon] = \sigma^2$, the expected squared error of a predictor $\hat{f}(\mathbf{x})$ can be decomposed as:

$$
\mathbb{E}[(\hat{f}(\mathbf{x}) - y)^2] = \underbrace{(\mathbb{E}[\hat{f}(\mathbf{x})] - f(\mathbf{x}))^2}_{\mathrm{Bias}^2} + \underbrace{\mathbb{E}[(\hat{f}(\mathbf{x}) - \mathbb{E}[\hat{f}(\mathbf{x})])^2]}_{\mathrm{Variance}} + \underbrace{\sigma^2}_{\mathrm{Irreducible\ Noise}}
$$

This is what leads to the bias-variance tradeoff:
- **Bias**: Error from approximating the true function with a simplified model. High bias means the model is too simple (underfitting).
- **Variance**: Sensitivity to the particular training set. High variance means the model changes significantly with different training data (overfitting).
- **Irreducible noise**: Fundamental randomness in the data that no model can capture.

So we need to balance bias and variance to minimize total error. For example, deep [[decision-trees]] have **low bias** as they can fit complex patterns but have **high variance** as they're sensitive to the training data. Ensemble methods aim to reduce variance while maintaining low bias.

:::proof
Starting from the expected squared error for a fixed point $\mathbf{x}$:

$$
\begin{align*}
\mathbb{E}[(y - \hat{f}(\mathbf{x}))^2] &= \mathbb{E}[(f(\mathbf{x}) + \varepsilon - \hat{f}(\mathbf{x}))^2] \\
&= \mathbb{E}[(f(\mathbf{x}) - \hat{f}(\mathbf{x}))^2] + \mathbb{E}[\varepsilon^2] + 2\mathbb{E}[(f(\mathbf{x}) - \hat{f}(\mathbf{x}))\varepsilon] \\
&= \mathbb{E}[(f(\mathbf{x}) - \hat{f}(\mathbf{x}))^2] + \sigma^2
\end{align*}
$$

where we used $\mathbb{E}[\varepsilon] = 0$ and independence of $\varepsilon$ and $\hat{f}(\mathbf{x})$ to eliminate the cross-term. Now expand the first term by adding and subtracting $\mathbb{E}[\hat{f}(\mathbf{x})]$:

$$
\begin{align*}
\mathbb{E}[(f(\mathbf{x}) - \hat{f}(\mathbf{x}))^2] &= \mathbb{E}[(f(\mathbf{x}) - \mathbb{E}[\hat{f}(\mathbf{x})] + \mathbb{E}[\hat{f}(\mathbf{x})] - \hat{f}(\mathbf{x}))^2] \\
&= (f(\mathbf{x}) - \mathbb{E}[\hat{f}(\mathbf{x})])^2 + \mathbb{E}[(\hat{f}(\mathbf{x}) - \mathbb{E}[\hat{f}(\mathbf{x})])^2] \\
&\quad + 2(f(\mathbf{x}) - \mathbb{E}[\hat{f}(\mathbf{x})])\mathbb{E}[\hat{f}(\mathbf{x}) - \mathbb{E}[\hat{f}(\mathbf{x})]] \\
&= (f(\mathbf{x}) - \mathbb{E}[\hat{f}(\mathbf{x})])^2 + \mathrm{Var}[\hat{f}(\mathbf{x})] \\
&= \mathrm{Bias}^2[\hat{f}(\mathbf{x})] + \mathrm{Var}[\hat{f}(\mathbf{x})]
\end{align*}
$$

The cross-term vanishes because $\mathbb{E}[\hat{f}(\mathbf{x}) - \mathbb{E}[\hat{f}(\mathbf{x})]] = 0$.
:::

A fuller version of this derivation, together with underfitting, overfitting, and cross-validation, appears in [[bias-variance-tradeoff]]. We now analyze the additional question that matters for an ensemble: what averaging does to the bias and variance of several [[estimators]].

Now let us analyze how averaging multiple estimators affects bias and variance and therefore the overall error. Suppose we have $B$ estimators $\{\hat{f}_1(\mathbf{x}), \ldots, \hat{f}_B(\mathbf{x})\}$ and we average them:

$$
\hat{f}_{\text{avg}}(\mathbf{x}) = \frac{1}{B}\sum_{b=1}^B \hat{f}_b(\mathbf{x})
$$

How does this affect bias and variance? Taking expectations:

$$
\begin{align*}
\mathbb{E}[\hat{f}_{\text{avg}}(\mathbf{x})] &= \mathbb{E}\left[\frac{1}{B}\sum_{b=1}^B \hat{f}_b(\mathbf{x})\right] \\
&= \frac{1}{B}\mathbb{E}\left[\sum_{b=1}^B \hat{f}_b(\mathbf{x})\right] \quad \text{(expectation is linear)} \\
&= \frac{1}{B}\sum_{b=1}^B \mathbb{E}[\hat{f}_b(\mathbf{x})] \quad \text{(expectation of sum = sum of expectations)}
\end{align*}
$$

If all estimators have the same expected value $\mathbb{E}[\hat{f}_b(\mathbf{x})] = \mu(\mathbf{x})$ for all $b$, then:

$$
\mathbb{E}[\hat{f}_{\text{avg}}(\mathbf{x})] = \frac{1}{B}\sum_{b=1}^B \mu(\mathbf{x}) = \frac{1}{B} \cdot B\mu(\mathbf{x}) = \mu(\mathbf{x})
$$

The $1/B$ factor cancels out the sum of $B$ identical terms. Now recall that **bias** is defined as:

$$
\mathrm{Bias}[\hat{f}(\mathbf{x})] = \mathbb{E}[\hat{f}(\mathbf{x})] - f(\mathbf{x})
$$

This measures the systematic error: the difference between the expected prediction and the true value. For the average estimator:

$$
\mathrm{Bias}[\hat{f}_{\text{avg}}(\mathbf{x})] = \mathbb{E}[\hat{f}_{\text{avg}}(\mathbf{x})] - f(\mathbf{x}) = \mu(\mathbf{x}) - f(\mathbf{x})
$$

For an individual estimator:

$$
\mathrm{Bias}[\hat{f}_b(\mathbf{x})] = \mathbb{E}[\hat{f}_b(\mathbf{x})] - f(\mathbf{x}) = \mu(\mathbf{x}) - f(\mathbf{x})
$$

Since both have the same expectation $\mu(\mathbf{x})$, they have the same bias! This means **averaging preserves bias**: if the individual estimators are unbiased (or all have the same bias), the average has exactly the same bias.

Now consider variance. For any [[random-variables|random variables]], the variance of their sum can be expressed using [[covariance|covariances]]:

$$
\mathrm{Var}\left[\sum_{b=1}^B \hat{f}_b(\mathbf{x})\right] = \sum_{i=1}^B \sum_{j=1}^B \mathrm{Cov}[\hat{f}_i(\mathbf{x}), \hat{f}_j(\mathbf{x})]
$$

This double sum includes all pairwise covariances. When $i = j$, we have $\mathrm{Cov}[\hat{f}_i(\mathbf{x}), \hat{f}_i(\mathbf{x})] = \mathrm{Var}[\hat{f}_i(\mathbf{x})]$ (there are $B$ such diagonal terms). When $i \neq j$, we have the covariance between different estimators (there are $B(B-1)$ such off-diagonal terms).

For the average, we have a factor of $1/B$:

$$
\mathrm{Var}[\hat{f}_{\text{avg}}(\mathbf{x})] = \mathrm{Var}\left[\frac{1}{B}\sum_{b=1}^B \hat{f}_b(\mathbf{x})\right] = \frac{1}{B^2} \mathrm{Var}\left[\sum_{b=1}^B \hat{f}_b(\mathbf{x})\right] = \frac{1}{B^2}\sum_{i=1}^B \sum_{j=1}^B \mathrm{Cov}[\hat{f}_i(\mathbf{x}), \hat{f}_j(\mathbf{x})]
$$

**Case 1: [[independence|Independent]] estimators.** If the estimators are independent and identically distributed with variance $\sigma^2(\mathbf{x})$, then $\mathrm{Cov}[\hat{f}_i(\mathbf{x}), \hat{f}_j(\mathbf{x})] = 0$ for $i \neq j$. Only the $B$ diagonal terms (variance terms) remain:

$$
\mathrm{Var}[\hat{f}_{\text{avg}}(\mathbf{x})] = \frac{1}{B^2}\sum_{b=1}^B \mathrm{Var}[\hat{f}_b(\mathbf{x})] = \frac{1}{B^2} \cdot B\sigma^2(\mathbf{x}) = \frac{\sigma^2(\mathbf{x})}{B}
$$

The $B^2$ in the denominator comes from squaring the $1/B$ factor, and we sum $B$ variance terms (each equal to $\sigma^2(\mathbf{x})$) in the numerator, giving $B\sigma^2(\mathbf{x})/B^2 = \sigma^2(\mathbf{x})/B$. So **averaging reduces variance by a factor of $B$** while preserving bias! This is why ensembles work: if we can train $B$ low-bias, high-variance models (like deep trees) and average them, we get a low-bias, low-variance ensemble.

**Case 2: Correlated estimators.** However, there's a crucial assumption: **independence**. In practice, models trained on the same data are not independent - they tend to make similar errors. If the estimators have equal variance $\sigma^2(\mathbf{x})$ and pairwise [[correlation]] $\rho(\mathbf{x})$, then $\mathrm{Cov}[\hat{f}_i(\mathbf{x}), \hat{f}_j(\mathbf{x})] = \rho(\mathbf{x})\sigma^2(\mathbf{x})$ for $i \neq j$, and $\mathrm{Cov}[\hat{f}_i(\mathbf{x}), \hat{f}_i(\mathbf{x})] = \sigma^2(\mathbf{x})$ for $i = j$. The variance becomes:

$$
\begin{align*}
\mathrm{Var}[\hat{f}_{\text{avg}}(\mathbf{x})] &= \frac{1}{B^2}\sum_{i=1}^B \sum_{j=1}^B \mathrm{Cov}[\hat{f}_i(\mathbf{x}), \hat{f}_j(\mathbf{x})] \\
&= \frac{1}{B^2}\left[\sum_{i=1}^B \sigma^2(\mathbf{x}) + \sum_{i=1}^B \sum_{j \neq i} \rho(\mathbf{x})\sigma^2(\mathbf{x})\right] \quad \text{(split diagonal and off-diagonal)} \\
&= \frac{1}{B^2}\left[B\sigma^2(\mathbf{x}) + B(B-1)\rho(\mathbf{x})\sigma^2(\mathbf{x})\right] \quad \text{($B$ diagonal, $B(B-1)$ off-diagonal)} \\
&= \frac{B\sigma^2(\mathbf{x})}{B^2} + \frac{B(B-1)\rho(\mathbf{x})\sigma^2(\mathbf{x})}{B^2} \\
&= \frac{\sigma^2(\mathbf{x})}{B} + \frac{B-1}{B}\rho(\mathbf{x})\sigma^2(\mathbf{x})
\end{align*}
$$

Let's examine this result more carefully. The variance has two terms:
- $\sigma^2(\mathbf{x})/B$: This term decreases to 0 as $B \to \infty$
- $[(B-1)/B]\rho(\mathbf{x})\sigma^2(\mathbf{x})$: This term depends on the correlation

As $B \to \infty$, note that:

$$
\frac{B-1}{B} = \frac{B}{B} - \frac{1}{B} = 1 - \frac{1}{B} \to 1
$$

Therefore:

$$
\begin{align*}
\lim_{B \to \infty} \mathrm{Var}[\hat{f}_{\text{avg}}(\mathbf{x})] &= \lim_{B \to \infty} \left[\frac{\sigma^2(\mathbf{x})}{B} + \frac{B-1}{B}\rho(\mathbf{x})\sigma^2(\mathbf{x})\right] \\
&= 0 + 1 \cdot \rho(\mathbf{x})\sigma^2(\mathbf{x}) \\
&= \rho(\mathbf{x})\sigma^2(\mathbf{x})
\end{align*}
$$

The key insight is that **the variance reduction is limited by the correlation $\rho$ between models**. If models are perfectly correlated ($\rho = 1$), averaging provides no benefit. If models are independent ($\rho = 0$), variance decreases as $1/B$. **To maximize variance reduction, we need diverse (decorrelated) models.**

This is what leads us to **random forests** where we aim to create an ensemble of decorrelated decision trees. We do this through two main mechanisms:
1. **Bootstrap Aggregating (Bagging)**: We train each tree on a different bootstrap sample of the data.
2. **Random Feature Selection**: At each split, consider only a random subset of features.

## Bootstrap sampling

A **bootstrap sample** of size $n$ is drawn by sampling $n$ times **with replacement** from the original dataset $\mathcal{D} = \{(\mathbf{x}^{(i)}, y_i)\}_{i=1}^n$. This means:
- Some examples appear multiple times in the bootstrap sample.
- Some examples don't appear at all (called **out-of-bag** or OOB examples).

The idea of bootstrap sampling is to create different training sets for each tree, introducing variability. Each tree sees a slightly different dataset, leading to different splits and predictions. Specifically if we use **with replacement** then each draw is independent and identically distributed. Because each tree also sees different data, they will look different and make different errors, reducing correlation between them, which is crucial for variance reduction!

The probability that a specific example is **not** selected in any of $n$ draws is:

$$
\left(1 - \frac{1}{n}\right)^n \approx e^{-1} \approx 0.368
$$

So about 36.8% of examples are out-of-bag for each tree (not picked), while about 63.2% are included (some multiple times). This means each tree is trained on a different subset of the data, further promoting diversity.

Since each tree is trained on only about 63.2% of the data, we can use the OOB examples for validation. The **OOB error estimate** is computed as follows:

1. For each training example $(\mathbf{x}^{(i)}, y_i)$, collect predictions only from trees where $\mathbf{x}^{(i)}$ was OOB.
2. Aggregate these predictions (majority vote for classification).
3. Compute the error rate across all training examples.

This OOB error provides a useful internal estimate of test error, so a separate validation set is not always needed. It is not exactly unbiased in every finite-sample setting, and it should not be identified with leave-one-out cross-validation without additional assumptions.

![Bootstrap aggregation draws several training samples, fits one model to each, and aggregates their predictions.](../../../assets/random-forests/bootstrap-aggregation.png)

## Random feature selection

A further way to reduce correlation between trees is to introduce randomness in the feature selection at each split. Instead of considering all $d$ features when finding the best split at a node, we randomly select a subset of $m$ features ($m < d$) and find the best split only among those. Typical choices for $m$ are:
- Classification: $m = \sqrt{d}$
- Regression: $m = d/3$

We use this because even with bootstrap sampling, trees trained on similar data tend to select the same strong features at the top levels, making them correlated. By forcing each split to choose from a random subset, we ensure that even if one feature is globally optimal, it won't always be selected, allowing other features to contribute and increasing diversity.

![At each random-forest split, the tree considers only a random subset of the available features.](../../../assets/random-forests/random-feature-selection.jpeg)

## Feature importance

Random forests provide a natural measure of feature importance based on how much each feature contributes to reducing impurity across all trees in the forest. For each tree $b$, we track the impurity decrease $\Delta I_m$ at each node $m$ where a feature $j$ is used for splitting. Let $n_m$ be the number of training examples that reach node $m$, and $n$ be the total number of training examples. The **impurity-based importance** of feature $j$ is:

$$
\text{Importance}(j) = \frac{1}{B}\sum_{b=1}^B \sum_{m \in T_b} \mathbb{1}[\text{split}_m \text{ uses feature } j] \cdot \Delta I_m \cdot \frac{n_m}{n}
$$

This averages the total impurity reduction from feature $j$ across all trees, weighted by the number of samples at each split. However, this measure has important limitations:

1. **Bias toward high-cardinality features**: Features with many unique values (like continuous variables or IDs) tend to have higher importance scores simply because they offer more potential split points, even if they have no true predictive power.

2. **Unreliable with correlated features**: When two features are correlated, the importance can be arbitrarily divided between them depending on which gets selected first in each tree. This makes the scores unstable and difficult to interpret.

3. **Computed on training data**: The impurity reduction is measured on the training set, which can overstate the importance of features that enable overfitting.

A more reliable alternative is **permutation importance**, which directly measures how much each feature contributes to prediction accuracy. The idea is simple: if a feature is important, randomly shuffling its values should break the relationship with the target and increase prediction error. For each feature $j$:

1. Compute the baseline OOB error on the unmodified test set
2. Randomly permute the values of feature $j$ across all OOB samples (this shuffles $x_j$ while keeping all other features and the labels fixed)
3. Recompute the OOB error with the permuted feature
4. The permutation importance is the increase in error: $\text{PermImportance}(j) = \text{Error}_{\text{permuted}} - \text{Error}_{\text{baseline}}$

For example, if predicting house prices and we permute the square footage feature, predictions become much worse because we have broken the relationship between size and price. However, permuting a random ID variable would not affect predictions because it was never informative.

Permutation importance avoids the direct high-cardinality bias of impurity-based importance and can be computed on held-out OOB samples. Correlated features still require care: one feature can substitute for another after shuffling, which can make both appear less important than their shared predictive information.
