---
title: Boosting
type: concept
created: 2026-07-28
updated: 2026-07-28
tags: [training, optimization]
status: mature
sources: ["src:86c4c7000e"]
---

# Boosting

While [[random-forests|bagging]] reduces [[variance]] by averaging [[independence|independent]] models, **boosting** takes a fundamentally different approach. It sequentially trains models where each new model focuses on correcting the errors of the ensemble so far. Where bagging primarily reduces variance by decorrelating models through bootstrap sampling, boosting reduces both [[bias-variance-tradeoff|bias and variance]] through a sequential adaptive process. The key insight is that we can build a strong classifier by combining many **weak learners**. A weak learner is a classifier whose error rate is only slightly better than random guessing (that is, error rate less than 0.5 for binary classification). Common choices include decision stumps (trees with only one split) and shallow trees (limited depth of 2-4 levels).

Each weak learner has high bias because it is deliberately simple and cannot fit complex patterns. However, by adaptively combining many weak learners, the ensemble builds up the capacity to fit complex decision boundaries, thereby reducing bias. Unlike bagging where we seek diversity through randomization, boosting creates diversity by having each learner specialize in correcting the mistakes of the ensemble so far.

We focus on **AdaBoost** (Adaptive Boosting), introduced by Freund and Schapire in 1995. AdaBoost is a deterministic algorithm that maintains a weight distribution over training examples. Initially all weights are equal, but after each iteration, misclassified examples receive higher weights. This forces subsequent learners to focus on the hard cases that previous learners struggled with. The sequential nature means that weak learners are highly [[correlation|correlated]] by design (each targets similar hard examples), but this correlation does not harm performance as it does in bagging because boosting operates in a different regime: it builds complexity to reduce bias rather than averaging to reduce variance. Although boosting is deterministic (given the same data, it produces the same model), the weighted voting scheme prevents any single weak learner from dominating the ensemble. As we add more weak learners, the ensemble becomes more stable because no single classifier can dramatically change the final prediction. This provides a form of variance reduction despite the high correlation between learners.

![Bagging trains models independently in parallel, while boosting trains models sequentially to correct previous errors.](../../../assets/boosting/bagging-vs-boosting.png)

Consider binary classification with training data $\mathcal{D} = \{(\mathbf{x}^{(i)}, y_i)\}_{i=1}^n$ where labels $y_i \in \{-1, +1\}$. Let $c_b(\mathbf{x})$ denote the output of the $b$-th weak classifier, where $c_b(\mathbf{x}) \in \{-1, +1\}$.

AdaBoost builds a strong classifier as a weighted combination:

$$
\hat{C}(\mathbf{x}) = \operatorname{sign}\left(\sum_{b=1}^B \alpha_b c_b(\mathbf{x})\right)
$$

where $\alpha_b$ is the weight assigned to classifier $b$ based on its performance. The algorithm starts by initializing all weights of the training examples equally: $w_i^{(1)} = 1/n$ for all $i = 1, \ldots, n$. We then sequentially train $B$ weak classifiers, updating the weights after each iteration:

1. **Train** a weak classifier $c_b(\mathbf{x})$ on the training data using weights $w_i^{(b)}$.

   The weights $w_i^{(b)}$ modify the training objective to focus on harder examples. For [[decision-trees]], the weights affect the impurity calculations at each split. Recall that for an unweighted tree, we choose splits to maximize the impurity reduction. With weights, we modify the impurity measures to use weighted counts. For example, the weighted Gini impurity at node $m$ becomes:

   $$
   G_{\text{weighted}}(m) = 1 - \sum_{k=1}^K \left(\frac{\sum_{i \in m} w_i \mathbb{1}[y_i = k]}{\sum_{i \in m} w_i}\right)^2
   $$

   where the class proportions are now weighted. Examples with larger weights contribute more to determining the best split. This means the tree will prioritize reducing errors on high-weight examples (those misclassified by previous classifiers) over low-weight examples (those already correctly classified). In practice, many implementations sample with replacement from the training set according to the weights, creating a dataset where difficult examples appear more frequently.

2. **Compute weighted error**:
   $$
   \epsilon_b = \frac{\sum_{i=1}^n w_i^{(b)} \mathbb{1}[c_b(\mathbf{x}^{(i)}) \neq y_i]}{\sum_{i=1}^n w_i^{(b)}}
   $$

    where $\mathbb{1}[\cdot]$ is the indicator function that equals 1 if the condition is true and 0 otherwise. So if classifier $b$ misclassifies example $i$, we add its weight $w_i^{(b)}$ to the numerator. The denominator normalizes by the total weight of all examples. This is the probability of misclassification under the weighted data distribution. The normalization by the total weight ensures that $\epsilon_b$ is a valid probability between 0 and 1.

3. **Compute classifier weight**:
   $$
   \alpha_b = \frac{1}{2}\ln\frac{1 - \epsilon_b}{\epsilon_b}
   $$

   This determines how much we trust classifier $b$ in the final vote. If $\epsilon_b < 0.5$ (better than random), then $\alpha_b > 0$. As $\epsilon_b \to 0$ (perfect classifier), we have $\alpha_b \to \infty$ because the fraction $(1 - \epsilon_b)/\epsilon_b$ becomes very large and thus its logarithm grows without bound. As $\epsilon_b \to 0.5$ (random classifier), we have $\alpha_b \to 0$ because the fraction approaches 1 and $\ln(1) = 0$. If $\epsilon_b > 0.5$ (worse than random), then $\alpha_b < 0$, meaning we would actually subtract this classifier's vote in the final decision.

4. **Update weights**: Lastly, we update the weights for the next iteration:
   $$
   w_i^{(b+1)} = \frac{w_i^{(b)} \exp(-\alpha_b y_i c_b(\mathbf{x}^{(i)}))}{Z_b}
   $$

   Here $Z_b$ normalizes the updated weights to sum to one. The product $y_i c_b(\mathbf{x}^{(i)})$ equals 1 when the prediction is correct and $-1$ when it is incorrect.

**Return** the final classifier $\hat{C}(\mathbf{x}) = \operatorname{sign}\left(\sum_{b=1}^B \alpha_b c_b(\mathbf{x})\right)$. So the more confident classifiers (with larger $\alpha_b$) have more influence on the final decision.

The weight update has an elegant interpretation. When classifier $c_b$ correctly classifies example $i$, the weight is multiplied by $e^{-\alpha_b} < 1$ (decreased). When it misclassifies example $i$, the weight is multiplied by $e^{\alpha_b} > 1$ (increased). The magnitude of the change depends on how confident we are in classifier $b$ through $\alpha_b$. This reweighting scheme ensures that the next classifier focuses more attention on the examples that previous classifiers found difficult.

## Forward stagewise additive modeling

Where do these formulas for $\alpha_b$ and the weight updates come from? We now show that AdaBoost is performing **forward stagewise additive modeling** to minimize the **exponential loss**. Let's define the cumulative sum of weighted classifiers up to iteration $b$:

$$
F_b(\mathbf{x}) = \sum_{t=1}^b \alpha_t c_t(\mathbf{x})
$$

We can think of $F_b(\mathbf{x})$ as the current ensemble's confidence score for classifying $\mathbf{x}$ as class $+1$ and the final prediction is $\operatorname{sign}(F_B(\mathbf{x}))$. If the sum is very positive, we are confident in class $+1$. If it is very negative, we are confident in class $-1$.

Consider the **exponential loss function**:

$$
L(y, F(\mathbf{x})) = \exp(-y F(\mathbf{x}))
$$

For binary classification with $y \in \{-1, +1\}$. When $y F(\mathbf{x}) > 0$ (correct sign), the loss is less than 1. When $y F(\mathbf{x}) < 0$ (wrong sign), the loss exceeds 1 and grows exponentially with the magnitude of the error. The loss is differentiable everywhere, making it suitable for optimization. For a training set $\{(\mathbf{x}^{(i)}, y_i)\}_{i=1}^n$, the total loss over the training set is:

$$
L(F) = \sum_{i=1}^n \exp(-y_i F(\mathbf{x}^{(i)}))
$$

In **forward stagewise modeling**, we build $F$ one term at a time. At iteration $b$, given the previous model $F_{b-1}$, we choose the next classifier $c_b$ and weight $\alpha_b$ to make the next cumulative model $F_b = F_{b-1} + \alpha_b c_b$ that minimizes the total loss:

$$
L(F_{b-1} + \alpha_b c_b) = \sum_{i=1}^n \exp(-y_i(F_{b-1}(\mathbf{x}^{(i)}) + \alpha_b c_b(\mathbf{x}^{(i)})))
$$

We can rewrite this by factoring out $\exp(-y_i F_{b-1}(\mathbf{x}^{(i)}))$:

$$
\begin{align*}
L(F_{b-1} + \alpha_b c_b) &= \sum_{i=1}^n \exp(-y_i F_{b-1}(\mathbf{x}^{(i)})) \exp(-y_i \alpha_b c_b(\mathbf{x}^{(i)})) \\
&= \sum_{i=1}^n w_i^{(b)} \exp(-y_i \alpha_b c_b(\mathbf{x}^{(i)}))
\end{align*}
$$

where $w_i^{(b)} = \exp(-y_i F_{b-1}(\mathbf{x}^{(i)}))$ are exactly the weights for the next iteration from the AdaBoost algorithm (up to normalization). These weights represent how much exponential loss each example contributes based on all previous classifiers.

Since $y_i, c_b(\mathbf{x}^{(i)}) \in \{-1, +1\}$, the product $y_i c_b(\mathbf{x}^{(i)})$ equals $+1$ when the classifier is correct and $-1$ when incorrect. We can split the sum:

$$
L(F_{b-1} + \alpha_b c_b) = \sum_{i: y_i = c_b(\mathbf{x}^{(i)})} w_i^{(b)} e^{-\alpha_b} + \sum_{i: y_i \neq c_b(\mathbf{x}^{(i)})} w_i^{(b)} e^{\alpha_b}
$$

Let $W = \sum_{i=1}^n w_i^{(b)}$ be the total weight. we then define the weighted error rate of classifier $c_b$ as:

$$
\epsilon_b = \frac{1}{W}\sum_{i: y_i \neq c_b(\mathbf{x}^{(i)})} w_i^{(b)}
$$

Then $1 - \epsilon_b = \frac{1}{W}\sum_{i: y_i = c_b(\mathbf{x}^{(i)})} w_i^{(b)}$ is the weighted accuracy. The loss becomes:

$$
L(F_{b-1} + \alpha_b c_b) = W[(1-\epsilon_b)e^{-\alpha_b} + \epsilon_b e^{\alpha_b}]
$$

**Optimizing over $c_b$**: For fixed $\alpha_b > 0$, we have $e^{\alpha_b} > e^{-\alpha_b}$, so the loss is minimized by choosing $c_b$ to minimize the weighted error $\epsilon_b$. This is precisely what AdaBoost does: train the weak learner to minimize the weighted misclassification rate.

**Optimizing over $\alpha_b$**: For a fixed classifier $c_b$, we minimize the loss by taking the derivative with respect to $\alpha_b$ and setting it to zero:

$$
\begin{align*}
\frac{d}{d\alpha_b}[(1-\epsilon_b)e^{-\alpha_b} + \epsilon_b e^{\alpha_b}] &= -(1-\epsilon_b)e^{-\alpha_b} + \epsilon_b e^{\alpha_b} = 0 \\
\epsilon_b e^{\alpha_b} &= (1-\epsilon_b)e^{-\alpha_b} \\
e^{2\alpha_b} &= \frac{1-\epsilon_b}{\epsilon_b} \\
\alpha_b &= \frac{1}{2}\ln\frac{1-\epsilon_b}{\epsilon_b}
\end{align*}
$$

This is exactly the formula AdaBoost uses for $\alpha_b$. Thus, the AdaBoost reweighting algorithm is equivalent to forward stagewise additive modeling with exponential loss.

## Gradient boosting

We can also view AdaBoost through the lens of optimization in function space. The exponential loss is:

$$
L(F) = \sum_{i=1}^n \exp(-y_i F(\mathbf{x}^{(i)}))
$$

The gradient of this loss with respect to $F(\mathbf{x}^{(i)})$ is:

$$
-\frac{\partial L}{\partial F(\mathbf{x}^{(i)})} = y_i \exp(-y_i F(\mathbf{x}^{(i)})) = y_i w_i^{(b)}
$$

This is the negative gradient (direction of steepest descent) for reducing the loss at each training point $\mathbf{x}^{(i)}$. In gradient descent, we would update $F(\mathbf{x}^{(i)}) \gets F(\mathbf{x}^{(i)}) + \eta \cdot y_i w_i^{(b)}$ for some step size $\eta$.

However, we cannot directly follow this gradient because we are constrained to add a function from our weak learner class. Instead, we choose the weak learner $c_b(\mathbf{x})$ that best approximates the negative gradient in a weighted least squares sense:

$$
c_b \approx \arg\min_{c} \sum_{i=1}^n w_i^{(b)} (y_i - c(\mathbf{x}^{(i)}))^2
$$

The use of a second-order Taylor approximation in the derivation makes this a **Newton-like update** rather than pure gradient descent. The key insight is that AdaBoost can be viewed as taking Newton steps in function space, where the "function parameter" being optimized is $F$ itself. This perspective generalizes to **Gradient Boosting**, which works with any differentiable loss function by fitting weak learners to approximate the negative gradient of the loss.

## Training error bound

A remarkable property of AdaBoost is that the training error decreases exponentially fast. The training error is the fraction of misclassified training examples:

$$
\text{Training Error} = \frac{1}{n}\sum_{i=1}^n \mathbb{1}[y_i \neq \operatorname{sign}(F_B(\mathbf{x}^{(i)}))]
$$

Note that $\mathbb{1}[y_i \neq \operatorname{sign}(F_B(\mathbf{x}^{(i)}))] = \mathbb{1}[y_i F_B(\mathbf{x}^{(i)}) \leq 0]$ since the classification is wrong when the sign disagrees. We can bound this indicator by the exponential loss:

$$
\mathbb{1}[y_i F_B(\mathbf{x}^{(i)}) \leq 0] \leq \exp(-y_i F_B(\mathbf{x}^{(i)}))
$$

This holds because the exponential function is always positive, and when $y_i F_B(\mathbf{x}^{(i)}) \leq 0$, we have $\exp(-y_i F_B(\mathbf{x}^{(i)})) \geq \exp(0) = 1$, which upper bounds the indicator that equals 0 or 1.

Therefore:

$$
\begin{align*}
\text{Training Error} &= \frac{1}{n}\sum_{i=1}^n \mathbb{1}[y_i F_B(\mathbf{x}^{(i)}) \leq 0] \\
&\leq \frac{1}{n}\sum_{i=1}^n \exp(-y_i F_B(\mathbf{x}^{(i)}))
\end{align*}
$$

Now recall that the exponential loss after $B$ iterations is:

$$
L(F_B) = \sum_{i=1}^n \exp(-y_i F_B(\mathbf{x}^{(i)}))
$$

We showed earlier that at each iteration $b$, the loss is:

$$
L(F_b) = W_b[(1-\epsilon_b)e^{-\alpha_b} + \epsilon_b e^{\alpha_b}]
$$

where $W_b = \sum_i w_i^{(b)}$ is the total weight at iteration $b$. For this proof, $W_b$ denotes the unnormalized exponential-loss weights. They are proportional to the normalized algorithm weights, and $W_1=n$. Then:

$$
W_{b+1} = \sum_i w_i^{(b+1)} = \sum_i w_i^{(b)} \exp(-\alpha_b y_i c_b(\mathbf{x}^{(i)})) = W_b[(1-\epsilon_b)e^{-\alpha_b} + \epsilon_b e^{\alpha_b}]
$$

Therefore, by telescoping:

$$
L(F_B) = W_{B+1} = n \prod_{b=1}^B [(1-\epsilon_b)e^{-\alpha_b} + \epsilon_b e^{\alpha_b}]
$$

Substituting $\alpha_b = \frac{1}{2}\ln\frac{1-\epsilon_b}{\epsilon_b}$, we get $e^{-\alpha_b} = \sqrt{\frac{\epsilon_b}{1-\epsilon_b}}$ and $e^{\alpha_b} = \sqrt{\frac{1-\epsilon_b}{\epsilon_b}}$. Thus:

$$
\begin{align*}
(1-\epsilon_b)e^{-\alpha_b} + \epsilon_b e^{\alpha_b} &= (1-\epsilon_b)\sqrt{\frac{\epsilon_b}{1-\epsilon_b}} + \epsilon_b\sqrt{\frac{1-\epsilon_b}{\epsilon_b}} \\
&= \sqrt{\epsilon_b(1-\epsilon_b)} + \sqrt{\epsilon_b(1-\epsilon_b)} \\
&= 2\sqrt{\epsilon_b(1-\epsilon_b)}
\end{align*}
$$

Therefore:

$$
\text{Training Error} \leq \frac{1}{n}L(F_B) = \prod_{b=1}^B 2\sqrt{\epsilon_b(1-\epsilon_b)}
$$

This shows how the training error is bounded by the product of terms involving the weighted errors of each weak learner.

Now suppose each weak learner achieves weighted error $\epsilon_b \leq \frac{1}{2} - \gamma$ for some $\gamma > 0$ (that is, each is at least $\gamma$ better than random guessing which we assume by using weak learners). Then:

$$
\begin{align*}
\epsilon_b(1-\epsilon_b) &\leq \left(\frac{1}{2} - \gamma\right)\left(\frac{1}{2} + \gamma\right) \\
&= \frac{1}{4} - \gamma^2
\end{align*}
$$

Therefore:

$$
2\sqrt{\epsilon_b(1-\epsilon_b)} \leq 2\sqrt{\frac{1}{4} - \gamma^2} = \sqrt{1 - 4\gamma^2}
$$

Using the Taylor expansion $\sqrt{1-x} \approx e^{-x/2}$ for small $x$ (or more precisely, $\sqrt{1-x} \leq e^{-x/2}$ for $x \in [0, 1]$), we have:

$$
\sqrt{1 - 4\gamma^2} \leq e^{-2\gamma^2}
$$

Thus:

$$
\text{Training Error} \leq \prod_{b=1}^B e^{-2\gamma^2} = e^{-2\gamma^2 B}
$$

**The training error decreases exponentially with the number of weak learners**. If each weak learner is even slightly better than random (that is, $\gamma > 0$), adding more weak learners drives the training error toward zero at an exponential rate. However, we must be cautious as low training error does not automatically guarantee low test error. Interestingly, boosting can sometimes continue to improve test error even after training error reaches zero. This seemingly paradoxical behavior occurs because boosting increases the **margin** of correctly classified examples. Even after all training examples are classified correctly (that is, $y_i F(\mathbf{x}^{(i)}) > 0$ for all $i$), continuing to boost can increase $|F(\mathbf{x}^{(i)})|$ for correctly classified examples, making the classifier more confident and improving generalization. The exponential loss encourages not just correct classification but large margins, which provides implicit regularization. However, with too many iterations or in the presence of label noise, boosting can overfit. The exponential loss heavily penalizes misclassified examples, which can cause the algorithm to overfit to noisy labels when boosting for too long.

In practice, boosting with decision trees (such as gradient boosted decision trees or XGBoost) often outperforms random forests on tabular data because it can achieve lower bias while maintaining reasonable variance, particularly when using shallow trees and appropriate regularization.
