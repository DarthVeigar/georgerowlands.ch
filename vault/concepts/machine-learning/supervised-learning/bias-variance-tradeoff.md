---
title: Bias-variance tradeoff
type: concept
created: 2026-07-28
updated: 2026-07-28
tags: [theory, probability, training]
status: mature
sources: ["src:c9bc1da3f2", "src:86c4c7000e"]
---

# Bias-variance tradeoff

## Overfitting and underfitting

The ultimate goal of machine learning is **generalization**: the ability of a model to perform well on unseen data. We typically train our model on a **training set**, but we care about its performance on a held-out **test set**. There are two common pitfalls that can prevent good generalization:
- **Underfitting**: Occurs when the model is too simple to capture the underlying structure of the data. For example, trying to fit a straight line to data that is clearly quadratic. The model has high **bias** and fails to learn the patterns in the training data. For a model or [[estimators|estimator]], bias is defined using [[expectation]] over possible training sets:

$$
\mathrm{Bias} = \mathbb{E}[\hat{f}(\mathbf{x})] - f(\mathbf{x})
$$

where $\hat{f}(\mathbf{x})$ is the prediction of the model and $f(\mathbf{x})$ is the true underlying function. High bias means that the model's predictions are systematically off from the true values.

- **Overfitting**: Occurs when the model is too complex and learns the noise in the training data as if it were signal. The model fits the training data perfectly but fails to generalize to new data. The model has high **[[variance]]**. Its mathematical definition is:

$$
\mathrm{Variance} = \mathbb{E}[(\hat{f}(\mathbf{x}) - \mathbb{E}[\hat{f}(\mathbf{x})])^2]
$$

where $\hat{f}(\mathbf{x})$ is the prediction of the model. High variance means that the model's predictions vary significantly with different training sets.

![Underfitting has high bias, an appropriate fit balances the two errors, and overfitting has high variance.|600](../../../assets/bias-variance-tradeoff/underfitting-overfitting.svg)

This is also what ultimately leads us to the **Bias-Variance Tradeoff**. As we increase model complexity (e.g., adding more features, using higher degree polynomials), bias typically decreases, but variance increases. The goal is to find the sweet spot that minimizes the total error. The relationship between model complexity and error can also be quantified by the **Bias-Variance Decomposition**. The expected test error can be decomposed into three terms: **Bias**, **Variance**, and **Irreducible Error**.

Let's assume the true relationship is $y = f(\mathbf{x}) + \epsilon$, where $\mathbb{E}[\epsilon] = 0$ and $\mathrm{Var}(\epsilon) = \sigma^2$. We estimate $f(\mathbf{x})$ with our model $\hat{f}(\mathbf{x})$. We want to analyze the expected squared error at a query point $\mathbf{x}$:

$$
\mathbb{E}[(y - \hat{f}(\mathbf{x}))^2]
$$

We can expand the term inside the expectation. Note that $y = f(\mathbf{x}) + \epsilon$ is a [[random-variables|random variable]] due to $\epsilon$, and $\hat{f}(\mathbf{x})$ is a random variable because it depends on the specific training set $\mathcal{D}$ used to learn the weights.

$$
\begin{align*}
\mathbb{E}[(y - \hat{f}(\mathbf{x}))^2] &= \mathbb{E}[(f(\mathbf{x}) + \epsilon - \hat{f}(\mathbf{x}))^2] \\
&= \mathbb{E}[( (f(\mathbf{x}) - \hat{f}(\mathbf{x})) + \epsilon )^2] \\
&= \mathbb{E}[(f(\mathbf{x}) - \hat{f}(\mathbf{x}))^2] + \mathbb{E}[\epsilon^2] + 2\mathbb{E}[(f(\mathbf{x}) - \hat{f}(\mathbf{x}))\epsilon]
\end{align*}
$$

Since $\epsilon$ is [[independence|independent]] of $\hat{f}(\mathbf{x})$ and has mean 0, the cross term vanishes: $\mathbb{E}[(f(\mathbf{x}) - \hat{f}(\mathbf{x}))\epsilon] = \mathbb{E}[f(\mathbf{x}) - \hat{f}(\mathbf{x})]\mathbb{E}[\epsilon] = 0$. Also, $\mathbb{E}[\epsilon^2] = \mathrm{Var}(\epsilon) + (\mathbb{E}[\epsilon])^2 = \sigma^2$.

Now we focus on the first term $\mathbb{E}[(f(\mathbf{x}) - \hat{f}(\mathbf{x}))^2]$. Let's add and subtract $\mathbb{E}[\hat{f}(\mathbf{x})]$ (the average prediction of our model over many training sets):

$$
\begin{align*}
\mathbb{E}[(f(\mathbf{x}) - \hat{f}(\mathbf{x}))^2] &= \mathbb{E}[(f(\mathbf{x}) - \mathbb{E}[\hat{f}(\mathbf{x})] + \mathbb{E}[\hat{f}(\mathbf{x})] - \hat{f}(\mathbf{x}))^2] \\
&= \mathbb{E}[(f(\mathbf{x}) - \mathbb{E}[\hat{f}(\mathbf{x})])^2] + \mathbb{E}[(\mathbb{E}[\hat{f}(\mathbf{x})] - \hat{f}(\mathbf{x}))^2] \\
&\quad + 2\mathbb{E}[(f(\mathbf{x}) - \mathbb{E}[\hat{f}(\mathbf{x})])(\mathbb{E}[\hat{f}(\mathbf{x})] - \hat{f}(\mathbf{x}))]
\end{align*}
$$

The cross term again vanishes because $f(\mathbf{x}) - \mathbb{E}[\hat{f}(\mathbf{x})]$ is constant with respect to the expectation over training sets, and $\mathbb{E}[\mathbb{E}[\hat{f}(\mathbf{x})] - \hat{f}(\mathbf{x})] = \mathbb{E}[\hat{f}(\mathbf{x})] - \mathbb{E}[\hat{f}(\mathbf{x})] = 0$.

So we are left with:

$$
\mathbb{E}[(y - \hat{f}(\mathbf{x}))^2] = \underbrace{(f(\mathbf{x}) - \mathbb{E}[\hat{f}(\mathbf{x})])^2}_{\mathrm{Bias}^2} + \underbrace{\mathbb{E}[(\hat{f}(\mathbf{x}) - \mathbb{E}[\hat{f}(\mathbf{x})])^2]}_{\mathrm{Variance}} + \underbrace{\sigma^2}_{\mathrm{Irreducible\ Error}}
$$

We can interpret the three terms as follows:
- **Bias**: The difference between the average prediction of our model and the correct value. High bias means the model is too simple to capture the underlying structure of the data (underfitting).
- **Variance**: The variability of the model prediction for a given data point across different realizations of the training set. High variance means the model is too sensitive to the noise in the training data (overfitting).
- **Irreducible Error**: The noise inherent in the problem itself. We cannot reduce this term.

A common technique to assess model performance and generalization is to split the dataset into training and test sets. The model is trained on the training set, and its performance is evaluated on the test set using metrics like Mean Squared Error (MSE) or R-squared ($R^2$). Performing this split once can lead to high variance in the performance estimate, especially with small datasets, so instead we often use cross-validation, where the data is split multiple times to get a more robust estimate of test error. This helps in selecting model hyperparameters not just based on training performance but also on validation performance. The most common method is **$k$-fold Cross-Validation**:

1.  Split the training data into $k$ equal-sized folds.
2.  For each fold $i \in \{1, \dots, k\}$ we validate (test) the model on fold $i$ and we train the model on the other $k-1$ folds.
3.  Average the validation errors to get an estimate of the test error.

This allows us to tune hyperparameters without touching the final test set, preventing data leakage.
