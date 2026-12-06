---
title: Decision trees
type: concept
created: 2026-07-28
updated: 2026-07-28
tags: [training, optimization]
status: mature
sources: ["src:86c4c7000e"]
---

# Decision trees

**Decision trees** are a fundamental class of models for both classification and regression that recursively partition the input space into regions, making predictions based on which region a new input falls into. While individual trees are interpretable and fast, they suffer from several limitations that motivate **ensemble methods**, which combine multiple models to achieve better generalization. Some of the key limitations of single decision trees include:

1. **[[bias-variance-tradeoff|High variance]]**: Small changes in the training data can lead to very different trees. This is because the greedy splitting procedure makes hard decisions at each node and a different split at the root cascades to completely different subtrees.
2. **Bias Toward Features with Many Levels**: Features with more unique values have more potential split points and may be favored regardless of their predictive power.
3. **Axis-Aligned Boundaries**: Standard trees only make splits parallel to feature axes, making them inefficient for diagonal decision boundaries.
4. **Instability**: Because trees make hard partitions of the input space, they cannot express smooth decision boundaries or interpolate between regions.

These limitations, especially high variance, motivate ensemble methods. This page focuses primarily on classification trees. The ensemble theory continues in [[random-forests]] and [[boosting]].

A decision tree consists of **decision nodes** (internal nodes) and **leaf nodes** (terminal nodes). Each decision node asks a question about an input feature and splits the data based on the answer. Each leaf node contains a prediction: either a class label (classification) or a continuous value (regression).

Mathematically, a decision tree defines a **partition of the input space** $\mathcal{X} \subseteq \mathbb{R}^d$ into disjoint regions $R_1, R_2, \ldots, R_M$ (one per leaf), where $\bigcup_{m=1}^M R_m = \mathcal{X}$ and $R_i \cap R_j = \emptyset$ for $i \neq j$. Each region $R_m$ corresponds to a unique path from the root to a leaf, defined by a conjunction of feature tests. The prediction function is then:

$$
\hat{f}(\mathbf{x}) = \sum_{m=1}^M c_m \cdot \mathbb{1}[\mathbf{x} \in R_m]
$$

where $c_m$ is the prediction for region $R_m$. The indicator function $\mathbb{1}[\mathbf{x} \in R_m]$ equals 1 if $\mathbf{x}$ belongs to region $R_m$ and 0 otherwise. Since exactly one region contains $\mathbf{x}$, exactly one indicator is 1 and all others are 0, so the sum returns $c_m$ for whichever region $m$ contains $\mathbf{x}$.

For **classification**, $c_m$ is a class label (the majority class in region $R_m$). For **regression**, $c_m$ is a continuous value (typically the mean of all target values in region $R_m$). This makes the prediction function a **piecewise constant function** over the input space. The decision tree approximates the true underlying function by dividing the space into regions and assigning a constant prediction within each region.

:::example
Consider a binary classification tree with $d=2$ features ($x_1, x_2$) and 3 leaf regions:
- $R_1$: $\{x_1 \leq 5\}$ predicts class $+1$ (so $c_1 = +1$)
- $R_2$: $\{x_1 > 5, x_2 \leq 3\}$ predicts class $-1$ (so $c_2 = -1$)
- $R_3$: $\{x_1 > 5, x_2 > 3\}$ predicts class $+1$ (so $c_3 = +1$)

For input $\mathbf{x} = (6, 2)$: Since $x_1 = 6 > 5$ and $x_2 = 2 \leq 3$, we have $\mathbf{x} \in R_2$, so:
$$\hat{f}(\mathbf{x}) = (+1) \cdot 0 + (-1) \cdot 1 + (+1) \cdot 0 = -1$$
:::

The goal is to construct a tree that partitions the input space such that each partition (leaf) contains examples that are as "pure" as possible, ideally all belonging to the same class. Decision tree learning proceeds by **recursive partitioning**: starting with the entire training dataset $\mathcal{D} = \{(\mathbf{x}^{(i)}, y_i)\}_{i=1}^n$ at the root node, we:

1. **Select the best split**: Choose the feature and threshold that maximizes some purity criterion
2. **Partition the data**: Split the data into subsets based on this split
3. **Recurse**: Apply the same procedure to each subset
4. **Stop**: When a stopping criterion is met, create a leaf node

For a **binary split** on a continuous feature $x_j$ with threshold $t$, we partition the data $\mathcal{D}_m$ at node $m$ into:
- Left child: $\mathcal{D}_{m_L} = \{(\mathbf{x}, y) \in \mathcal{D}_m : x_j \leq t\}$
- Right child: $\mathcal{D}_{m_R} = \{(\mathbf{x}, y) \in \mathcal{D}_m : x_j > t\}$

**Stopping criteria (pre-pruning)** control when to stop splitting and create a leaf instead:
- **Maximum depth**: Stop when the tree reaches a specified depth
- **Minimum samples per node**: Stop when a node has fewer than $k$ samples
- **Minimum impurity decrease**: Stop when the best split improves impurity by less than $\epsilon$
- **Pure node**: Stop when all examples belong to the same class

Without proper stopping criteria, trees continue splitting until every leaf is pure, containing only one class or even a single training example. This leads to **deep trees** that achieve perfect training accuracy but severely overfit:
- **High variance**: Extremely sensitive to small changes in training data
- **Poor generalization**: Decision boundaries fit noise rather than true patterns
- **Memorization**: The tree memorizes the training set instead of learning generalizable patterns

The stopping criteria provide **regularization** by limiting tree complexity and controlling the bias-variance tradeoff. Shallow trees have higher bias but lower variance, while deep trees have lower bias but higher variance.

![Example of a decision tree with feature tests at decision nodes and predictions at leaf nodes.](../../../assets/decision-trees/tree-structure.png)

## Classification trees

In classification, each leaf predicts the majority class among the training examples that reach it. Let $\mathcal{D}_m$ denote the set of training examples at node $m$, with $|\mathcal{D}_m| = n_m$ examples. For a $K$-class problem, we can then define the **class proportions** at node $m$:

$$
\hat{p}_{mk} = \frac{1}{n_m} \sum_{(\mathbf{x}, y) \in \mathcal{D}_m} \mathbb{1}[y = k]
$$

This is the fraction of examples at node $m$ belonging to class $k$. The predicted class at node $m$ is then the majority class:

$$
\hat{y}_m = \arg\max_k \hat{p}_{mk}
$$

![As a classification tree grows deeper, its decision boundaries become increasingly complex and fit the training data more tightly.](../../../assets/decision-trees/classification-boundaries.gif)

As we can see from the figure, decision trees can be quite prone to overfitting if grown too deep. This can be visually seen by the slim decision boundaries that tightly fit the training data, carving out narrow regions to accommodate individual training points. **Outliers and noisy examples** exacerbate this problem: as the tree grows deeper, it creates isolated decision regions around individual points that don't follow the general pattern, learning the noise rather than the underlying decision boundary. To prevent this, we need to carefully choose splits that improve the purity of the nodes while controlling tree complexity through appropriate stopping criteria.

### Impurity measures

To decide which split is "best," we need to quantify how "pure" or "impure" a node is. A node is pure if all examples belong to the same class ($\hat{p}_{mk} = 1$ for some $k$ and 0 for all others).

#### Misclassification rate

The simplest impurity measure is the **misclassification rate**:

$$
E(m) = 1 - \max_k \hat{p}_{mk}
$$

This is the fraction of examples that would be misclassified if we predict the majority class. For binary classification with $p = \hat{p}_{m1}$:

$$
E(m) = \min(p, 1-p)
$$

The misclassification rate is intuitive as it directly measures the error we would make. However, it is **not a good splitting criterion** because it is piecewise linear. Consider two potential splits that both achieve the same majority class in each child but with different class proportions. The misclassification rate may be identical for both, even though one split produces much purer children. The misclassification rate does not reward making both children purer, only the majority class matters.

:::example
Consider a parent node with 100 examples and two candidate splits (assume equal-sized children for simplicity):

**Split A**: Creates children with proportions $(p=0.4, 1-p=0.6)$ and $(p=0.3, 1-p=0.7)$
- Child 1: 40% class 1, 60% class 2, so $E = \min(0.4, 0.6) = 0.4$
- Child 2: 30% class 1, 70% class 2, so $E = \min(0.3, 0.7) = 0.3$
- Total: $(0.4 + 0.3)/2 = 0.35$

**Split B**: Creates children with $(p=0.45, 1-p=0.55)$ and $(p=0.45, 1-p=0.55)$
- Child 1: $E = \min(0.45, 0.55) = 0.45$
- Child 2: $E = \min(0.45, 0.55) = 0.45$
- Total: $(0.45 + 0.45)/2 = 0.45$

Split A has lower weighted misclassification rate (0.35 vs 0.45), but the metric fails to distinguish between splits with the same majority class but different purities. As we'll see, Gini provides a smoother signal.
:::

#### Gini impurity

The **Gini impurity** (or Gini index) measures the probability of misclassifying a randomly chosen example if it were labeled according to the class distribution at the node, where $\hat{p}_{mk}$ is the probability of class $k$ at node $m$:

$$
G(m) = \sum_{k=1}^K \hat{p}_{mk}(1 - \hat{p}_{mk}) = 1 - \sum_{k=1}^K \hat{p}_{mk}^2
$$

For binary classification with $p = \hat{p}_{m1}$ we get from substituting $\hat{p}_{m2} = 1 - p$:

$$
\begin{align*}
G(m) &= p(1 - p) + (1 - p)(1 - (1 - p)) \\
&= p(1 - p) + (1 - p)p \\
&= 2p(1 - p)
\end{align*}
$$

The Gini impurity ranges from 0 (pure) to a maximum when classes are equally distributed. For binary classification, the maximum is $G = 0.5$ when $p = 0.5$.

Intuitively we are randomly picking two examples from node $m$ with replacement and labeling the second according to the class distribution. The Gini impurity is the probability that they belong to different classes. If the node is pure, this probability is 0. If classes are equally mixed, this probability is maximized.

While both Gini impurity and misclassification rate quantify node impurity and reach their maximum at $p = 0.5$ for binary classification, they differ crucially in their sensitivity to changes in class proportions. The misclassification rate is **piecewise linear** (with a corner at $p=0.5$), while Gini is **strictly concave** (a smooth parabola).

This difference has important implications for splitting. Consider two potential splits in binary classification:
- Split A creates children with $(p=0.4, 1-p=0.6)$ and $(p=0.3, 1-p=0.7)$
- Split B creates children with $(p=0.45, 1-p=0.55)$ and $(p=0.45, 1-p=0.55)$

Using misclassification rate:
- Split A: $E = \min(0.4, 0.6) + \min(0.3, 0.7) = 0.4 + 0.3 = 0.7$
- Split B: $E = \min(0.45, 0.55) + \min(0.45, 0.55) = 0.45 + 0.45 = 0.9$

Using Gini impurity:
- Split A: $G = 2(0.4)(0.6) + 2(0.3)(0.7) = 0.48 + 0.42 = 0.9$
- Split B: $G = 2(0.45)(0.55) + 2(0.45)(0.55) = 0.495 + 0.495 = 0.99$

Both prefer Split A (the purer split), but Gini provides a **smooth signal** that consistently rewards purer nodes across all probability ranges, not just when the majority class changes. This makes Gini a much better splitting criterion, as it provides a clear signal pushing toward purer nodes throughout the entire probability space.

Gini is often preferred in practice because it is computationally cheap, differentiable everywhere, and tends to produce similar trees to entropy-based methods.

:::example
Using the same splits from the misclassification rate example:

**Split A**: Children with $(p=0.4)$ and $(p=0.3)$
- Child 1: $G = 2(0.4)(0.6) = 0.48$
- Child 2: $G = 2(0.3)(0.7) = 0.42$
- Total: $(0.48 + 0.42)/2 = 0.45$

**Split B**: Children with $(p=0.45)$ and $(p=0.45)$
- Child 1: $G = 2(0.45)(0.55) = 0.495$
- Child 2: $G = 2(0.45)(0.55) = 0.495$
- Total: $(0.495 + 0.495)/2 = 0.495$

Split A has lower Gini impurity (0.45 vs 0.495), correctly identifying it as producing purer children. The difference (0.045) provides a smooth gradient for optimization, unlike the piecewise linear misclassification rate.
:::

:::proof
For binary classification, the Gini impurity is $G(p) = 2p(1-p)$ where $p \in [0,1]$. To show strict concavity, compute the second derivative:

$$
\frac{dG}{dp} = 2(1-p) - 2p = 2 - 4p
$$

$$
\frac{d^2G}{dp^2} = -4 < 0
$$

Since the second derivative is strictly negative everywhere, $G(p)$ is strictly concave. This means Gini has a smooth parabolic shape that consistently rewards purer splits across all probability ranges, providing clear gradients for optimization.
:::

#### Entropy and information gain

**Entropy** measures the uncertainty or disorder in the class distribution. In information theory, the **Shannon entropy** (see [[entropy]]) of a [[random-variables|discrete random variable]] $Z$ with probability mass function $p(z)$ is defined as:

$$
H[Z] = \mathbb{E}[-\log_2 p(Z)] = -\sum_{z} p(z) \log_2 p(z)
$$

This quantifies the [[expectation|expected]] "surprise" or information content when observing $Z$. The expectation form makes clear that entropy is the average information content across all possible outcomes. Note that entropy is defined for **discrete** random variables. For classification, the class label is naturally discrete. For regression trees with continuous targets, we instead use variance as the splitting criterion, as entropy is not defined for continuous distributions in the same way (differential entropy exists but doesn't have the same properties).

For a classification node $m$, we view the class label as a discrete random variable with distribution given by the empirical class proportions $\hat{p}_{mk}$. The **node entropy** is:

$$
H(m) = -\sum_{k=1}^K \hat{p}_{mk} \log_2 \hat{p}_{mk}
$$

By convention, $0 \log 0 = 0$. For binary classification ($K=2$) with $p = \hat{p}_{m1}$, we can rewrite this using $\hat{p}_{m2} = 1 - p$:

$$
\begin{align*}
H(m) &= -\sum_{k=1}^2 \hat{p}_{mk} \log_2 \hat{p}_{mk} \\
&= -\hat{p}_{m1} \log_2 \hat{p}_{m1} - \hat{p}_{m2} \log_2 \hat{p}_{m2} \\
&= - p \log_2 p - (1 - p) \log_2 (1 - p)
\end{align*}
$$

Entropy has the following properties:
- $H(m) = 0$ when the node is pure (all examples in one class)
- $H(m) = \log_2 K$ when all classes are equally represented (maximum uncertainty)
- For binary classification: $H(m) = 1$ when $p = 0.5$ (maximum uncertainty)

Entropy is more sensitive to changes in class probabilities near 0 and 1 than Gini, due to the logarithm approaching $-\infty$ as its argument approaches 0.

The entropy formula quantifies the expected "surprise" or uncertainty about the class label at node $m$. If we view the class distribution $(\hat{p}_{m1}, \ldots, \hat{p}_{mK})$ as a probability distribution, then $H(m)$ measures how uncertain we are about which class a random example from node $m$ belongs to.

This connection to information theory gives us a principled way to evaluate splits through **information gain**. Recall from information theory that the **mutual information** between random variables $C$ (class label) and $S$ (split indicator) is:

$$
I(C; S) = H[C] - H[C \mid S]
$$

This measures the expected reduction in uncertainty about $C$ when we observe $S$. The **conditional entropy** $H[C \mid S]$ is defined as:

$$
H[C \mid S] = \mathbb{E}_{S}[H[C \mid S = s]] = \sum_{s} p(s) H[C \mid S = s]
$$

This is the expected entropy of $C$ after observing $S$, weighted by the probability of each outcome $s$ of $S$.

In the context of decision trees at node $m$, let $C$ denote the class label and consider a candidate split that partitions the node into children. For a **binary split** into left child $m_L$ and right child $m_R$, the split indicator $S$ takes two values corresponding to the two children. Each example at node $m$ goes to either $m_L$ or $m_R$, with probabilities:

$$
p(S = L) = \frac{n_{m_L}}{n_m}, \quad p(S = R) = \frac{n_{m_R}}{n_m}
$$

The conditional entropy after the split is:

$$
H[C \mid S] = \frac{n_{m_L}}{n_m} H(m_L) + \frac{n_{m_R}}{n_m} H(m_R)
$$

This is the **expected entropy** after the split, where we weight each child's entropy by the probability (fraction) of examples that reach that child. Without this weighting, we would treat all splits equally regardless of how they distribute the data, favoring splits that create tiny pure nodes while leaving large impure ones.

The **information gain** of the split is then:

$$
\text{IG}(m) = H(m) - \left[ \frac{n_{m_L}}{n_m} H(m_L) + \frac{n_{m_R}}{n_m} H(m_R) \right]
$$

Without weighting by $n_{m_L}/n_m$ and $n_{m_R}/n_m$, we would favor splits that create very small pure nodes while leaving large impure nodes. Consider a split that isolates a single example (pure, $H=0$) while leaving $n-1$ examples with unchanged entropy. Without weighting, this would appear to have information gain $H(m)/2$, despite barely improving our situation. The weighting ensures we account for the fact that most examples still end up in the impure node.

Equivalently, the weighting computes the **expected** entropy after the split: if we randomly draw an example from node $m$, the expected entropy of the node it lands in is exactly the weighted sum.

### Impurity reduction

The information gain formulation generalizes to any impurity measure. For a split $S$ that partitions node $m$ into children $m_L$ and $m_R$, the **impurity reduction** is:

$$
\Delta I(S, m) = I(m) - \left[ \frac{n_{m_L}}{n_m} I(m_L) + \frac{n_{m_R}}{n_m} I(m_R) \right]
$$

where $I(\cdot)$ is any impurity measure (entropy, Gini, or misclassification rate). The best split maximizes the impurity reduction:

$$
S^* = \arg\max_S \Delta I(S, m)
$$

For continuous features, we typically sort the values and consider all midpoints between adjacent values as candidate thresholds. If a feature has $n$ unique values, there are $n-1$ candidate thresholds. However, this can be computationally expensive for large datasets, so heuristics or random sampling of thresholds may be used in practice.

## Regression trees

While we've focused on classification, decision trees also handle regression by predicting continuous values. At each leaf, instead of predicting the majority class, we predict the **mean** of the target values:

$$
\hat{y}_m = \frac{1}{n_m}\sum_{(\mathbf{x}, y) \in \mathcal{D}_m} y
$$

For splitting, we minimize **[[variance]]** (or equivalently, mean squared error) instead of entropy or Gini:

$$
I(m) = \frac{1}{n_m}\sum_{(\mathbf{x}, y) \in \mathcal{D}_m} (y - \hat{y}_m)^2
$$

The impurity reduction becomes the reduction in variance:

$$
\Delta I(S, m) = \mathrm{Var}(m) - \left[\frac{n_{m_L}}{n_m}\mathrm{Var}(m_L) + \frac{n_{m_R}}{n_m}\mathrm{Var}(m_R)\right]
$$

All ensemble methods (bagging, boosting) apply to regression trees by averaging predictions instead of voting.

![A regression tree partitions the input space and predicts a constant value in each region.](../../../assets/decision-trees/regression-tree.gif)
