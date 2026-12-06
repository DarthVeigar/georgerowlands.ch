---
title: Support vector machines
type: concept
created: 2026-07-28
updated: 2026-07-28
tags: [optimization, linear-algebra, training]
status: mature
sources: ["src:7fa92f9a39"]
---

# Support vector machines

**Support vector machines** (SVMs) are a fundamental tool in machine learning that rely heavily on convex optimization to find optimal decision boundaries between classes. The key insight behind SVMs is to find a hyperplane that separates classes with the maximum possible margin. This approach provides better generalization than simpler methods like the perceptron and produces classifiers that are robust to small perturbations in the data.

![A separating hyperplane with a maximum margin in three dimensions.](../../../assets/support-vector-machines/maximum-margin-3d.gif)

The perceptron (which you can think of as a single-layer neural network with a step activation function) is a classic algorithm that finds a linear separator for linearly separable data by iteratively adjusting weights until all points are correctly classified. However, the perceptron suffers from a critical instability problem. When data is linearly separable, there exist infinitely many hyperplanes that correctly classify all training points. The perceptron will find one of these hyperplanes, but which one it finds depends on the initialization and the order in which training examples are processed.

This instability means that small changes in the training data or the training procedure can lead to very different decision boundaries. Some of these boundaries may lie very close to the training points, making them sensitive to noise and leading to poor generalization on new data. We need a principled way to select the "best" hyperplane among all possible separating hyperplanes.

## The maximum-margin principle

In binary classification, we use a **hyperplane** as our decision boundary to separate the two classes. A hyperplane in $d$-dimensional space is a $(d-1)$-dimensional flat subspace defined by the equation:

$$
\mathbf{w}^\top \mathbf{x} + w_0 = 0
$$

where $\mathbf{w} \in \mathbb{R}^d$ is the normal vector perpendicular to the hyperplane and $w_0 \in \mathbb{R}$ is the bias term. Points on one side of the hyperplane (where $\mathbf{w}^\top \mathbf{x} + w_0 > 0$) are classified as positive, while points on the other side (where $\mathbf{w}^\top \mathbf{x} + w_0 < 0$) are classified as negative.

Support Vector Machines address the perceptron's instability by introducing the concept of a **margin**, which measures how far the decision boundary is from the nearest training points. Intuitively, a larger margin means the decision boundary has more "breathing room" around it, making it more robust to noise and more likely to generalize well. The SVM approach is to find the hyperplane that maximizes this margin, giving us a unique solution that depends only on the data, not on the training procedure. The training points that lie exactly on the margin boundaries are called **support vectors**, and remarkably, the optimal hyperplane depends only on these support vectors.

For a linearly separable binary classification problem with labels $y_i \in \{+1, -1\}$ and data points $\mathbf{x}^{(i)}$, we require that positive examples satisfy $\mathbf{w}^\top \mathbf{x}^{(i)} + w_0 > 0$ and negative examples satisfy $\mathbf{w}^\top \mathbf{x}^{(i)} + w_0 < 0$. We can combine these constraints into a single condition $y_i(\mathbf{w}^\top \mathbf{x}^{(i)} + w_0) > 0$ for all training points, which works because multiplying by $y_i$ flips the sign for negative examples.

The **geometric margin** for a point $\mathbf{x}^{(i)}$ is the perpendicular distance from that point to the hyperplane. Let $\mathbf{x}^+$ be a positive example on the margin boundary and $\mathbf{x}^-$ be a negative example on the margin boundary. We define $m(\mathbf{w}, w_0)$ as the distance from the separating hyperplane to either margin boundary. The total **margin width** is therefore $2m(\mathbf{w}, w_0)$ because it spans the distance between the two parallel hyperplanes on either side of the decision boundary (one containing the closest positive examples and one containing the closest negative examples). The factor of 2 comes from measuring the full width from the positive margin boundary to the negative margin boundary, passing through the central hyperplane.

To compute this distance, we project both points onto the normal vector $\mathbf{w}$ of the hyperplane. The projection of $\mathbf{x}^+$ is $\frac{\mathbf{w}^\top \mathbf{x}^+}{\lVert\mathbf{w}\rVert}$ and the projection of $\mathbf{x}^-$ is $\frac{\mathbf{w}^\top \mathbf{x}^-}{\lVert\mathbf{w}\rVert}$. The distance between these projections gives us:

$$
2m(\mathbf{w}, w_0) = \left\lVert \frac{\mathbf{w}^\top \mathbf{x}^+}{\lVert\mathbf{w}\rVert} - \frac{\mathbf{w}^\top \mathbf{x}^-}{\lVert\mathbf{w}\rVert} \right\rVert = \frac{\mathbf{w}^\top \mathbf{x}^+ - \mathbf{w}^\top \mathbf{x}^-}{\lVert\mathbf{w}\rVert}
$$

![The geometric margin and support vectors around a decision boundary.](../../../assets/support-vector-machines/maximum-margin.png)

### The normalization trick

The margin $m(\mathbf{w}, w_0)$ does not depend on the magnitude of $\mathbf{w}$ or $w_0$. Intuitively, $\mathbf{w}$ is the normal vector to the hyperplane, which defines the direction perpendicular to the decision boundary. A normal vector can have any length while still pointing in the same direction. Conventionally, normal vectors are normalized to have unit length ($\lVert\mathbf{w}\rVert = 1$), but mathematically, $\mathbf{w}$ and $\gamma \mathbf{w}$ for any $\gamma > 0$ point in the same direction and define the same hyperplane orientation.

To see why scaling doesn't change the solution, consider what happens when we scale both parameters by a positive constant $\gamma > 0$. The hyperplane equation becomes $(\gamma \mathbf{w})^\top \mathbf{x} + \gamma w_0 = 0$, which simplifies to $\gamma(\mathbf{w}^\top \mathbf{x} + w_0) = 0$. Since $\gamma \neq 0$, dividing both sides by $\gamma$ gives us back $\mathbf{w}^\top \mathbf{x} + w_0 = 0$. The geometric location of the decision boundary remains unchanged.

Similarly, when computing the margin width $\frac{2}{\lVert\mathbf{w}\rVert}$, if we use $\gamma \mathbf{w}$ instead, we get $\frac{2}{\lVert\gamma \mathbf{w}\rVert} = \frac{2}{\gamma \lVert\mathbf{w}\rVert}$. However, the constraints $y_i(\mathbf{w}^\top \mathbf{x}^{(i)} + w_0) \geq 1$ also get scaled to $y_i((\gamma \mathbf{w})^\top \mathbf{x}^{(i)} + \gamma w_0) \geq \gamma$, so the geometry of the margin remains the same. This **scale invariance** means that infinitely many $(\mathbf{w}, w_0)$ pairs represent the same geometric solution.

This scale invariance allows us to use a clever normalization trick. We can choose the scale such that the closest points to the hyperplane satisfy $\mathbf{w}^\top \mathbf{x}^+ + w_0 = 1$ for positive examples and $\mathbf{w}^\top \mathbf{x}^- + w_0 = -1$ for negative examples. With this normalization, the margin simplifies to:

$$
2m(\mathbf{w}, w_0) = \frac{|\mathbf{w}^\top \mathbf{x}^+ - \mathbf{w}^\top \mathbf{x}^-|}{\lVert\mathbf{w}\rVert} = \frac{|1 - (-1)|}{\lVert\mathbf{w}\rVert} = \frac{2}{\lVert\mathbf{w}\rVert}
$$

Therefore, maximizing the margin is equivalent to maximizing:

$$
m(\mathbf{w}, w_0) = \frac{1}{\lVert\mathbf{w}\rVert}
$$

which is the same as minimizing $\lVert\mathbf{w}\rVert$.

## Hard-margin SVM

With the normalization trick, we can now formulate the SVM optimization problem. We want to maximize the margin $\frac{2}{\lVert\mathbf{w}\rVert}$, which is equivalent to minimizing $\lVert\mathbf{w}\rVert$ or, more conveniently, minimizing $\frac{1}{2}\lVert\mathbf{w}\rVert^2$. The factor of $\frac{1}{2}$ simplifies the derivatives we will compute later.

This results in a constrained convex optimization problem called the **hard margin SVM primal problem**:

$$
\begin{aligned}
\min_{\mathbf{w}, w_0} \quad & \frac{1}{2} \mathbf{w}^\top \mathbf{w} \\
\text{subject to} \quad & y_i(\mathbf{w}^\top \mathbf{x}^{(i)} + w_0) \geq 1 \quad \text{for } i = 1, \ldots, n
\end{aligned}
$$

This is a convex optimization problem for two reasons. First, the objective function $\frac{1}{2} \mathbf{w}^\top \mathbf{w} = \frac{1}{2} \lVert\mathbf{w}\rVert^2$ is convex. It is a [[quadratic-forms|quadratic form]] with a [[matrix-definiteness|positive semidefinite]] Hessian (the Hessian is the identity matrix), which means it is strictly convex. Geometrically, this function forms a paraboloid that curves upward in all directions.

Second, the feasible region defined by the constraints is convex. Each constraint $y_i(\mathbf{w}^\top \mathbf{x}^{(i)} + w_0) \geq 1$ defines a halfspace (the region on one side of a hyperplane in the $(\mathbf{w}, w_0)$ space). The intersection of convex sets is convex, so the feasible region is convex. Together, minimizing a convex function over a convex set makes this a convex optimization problem, which guarantees that any local minimum is also a global minimum and that efficient algorithms exist to solve it.

## The dual problem

While we could solve the primal problem directly, because it is a convex optimization problem as shown in Convex Optimization, there exists a related **dual problem** that is often easier to solve. The dual formulation has several important advantages for SVMs. First, the dual depends only on [[inner-product|inner products]] between data points, which allows us to apply the kernel trick later. Second, the dual does not depend on the dimensionality of the feature space, only on the number of training examples. Third, solving the dual directly gives us the Lagrange multipliers, which tell us which points are support vectors.

In general, the dual problem provides a lower bound on the optimal value of the primal problem (this is called weak duality). Under certain conditions (which we will verify for SVMs), the dual and primal optimal values are equal (strong duality), allowing us to solve the dual instead of the primal.

To derive the dual, we use the method of **Lagrange multipliers** from constrained optimization. The Lagrangian is a function that combines the objective function with the constraints, weighted by Lagrange multipliers. For each inequality constraint of the form $g_i(\mathbf{x}) \geq 0$, we introduce a multiplier $\alpha_i \geq 0$ and add the term $\alpha_i g_i(\mathbf{x})$ to the objective. The Lagrangian converts the constrained optimization problem into an unconstrained one by penalizing constraint violations.

For the SVM primal problem, we rewrite each constraint as $1 - y_i(\mathbf{w}^\top \mathbf{x}^{(i)} + w_0) \leq 0$ and introduce Lagrange multipliers $\alpha_i \geq 0$:

$$
\mathcal{J}(\mathbf{w}, w_0, \alpha) = \frac{1}{2} \mathbf{w}^\top \mathbf{w} + \sum_{i=1}^n \alpha_i [1 - y_i(\mathbf{w}^\top \mathbf{x}^{(i)} + w_0)]
$$

Expanding this expression:

$$
\mathcal{J}(\mathbf{w}, w_0, \alpha) = \frac{1}{2} \mathbf{w}^\top \mathbf{w} + \sum_{i=1}^n \alpha_i - \sum_{i=1}^n \alpha_i y_i \mathbf{w}^\top \mathbf{x}^{(i)} - w_0 \sum_{i=1}^n \alpha_i y_i
$$

To find the dual function, we minimize the Lagrangian with respect to the primal variables $\mathbf{w}$ and $w_0$. Taking derivatives:

$$
\frac{\partial \mathcal{J}}{\partial \mathbf{w}} = \mathbf{w} - \sum_{i=1}^n \alpha_i y_i \mathbf{x}^{(i)} = 0
$$

$$
\frac{\partial \mathcal{J}}{\partial w_0} = -\sum_{i=1}^n \alpha_i y_i = 0
$$

From the first condition, we obtain that the optimal $\mathbf{w}$ is a linear combination of the training points:

$$
\mathbf{w}^* = \sum_{i=1}^n \alpha_i y_i \mathbf{x}^{(i)}
$$

The second condition gives us an additional constraint for the dual:

$$
\sum_{i=1}^n \alpha_i y_i = 0
$$

The first equation is the key insight of SVMs: the optimal weight vector $\mathbf{w}^*$ can be expressed entirely in terms of the training data and the Lagrange multipliers $\alpha_i$. It only depends on datapoints and not their dimensionality directly. It also shows that only points with $\alpha_i > 0$ contribute to $\mathbf{w}^*$, which will turn out to be the support vectors.

Now we substitute $\mathbf{w} = \sum_i \alpha_i y_i \mathbf{x}^{(i)}$ and $\sum_i \alpha_i y_i = 0$ back into the Lagrangian to eliminate the primal variables. Starting with:

$$
\mathcal{J}(\mathbf{w}, w_0, \alpha) = \frac{1}{2} \mathbf{w}^\top \mathbf{w} + \sum_{i=1}^n \alpha_i - \sum_{i=1}^n \alpha_i y_i \mathbf{w}^\top \mathbf{x}^{(i)} - w_0 \sum_{i=1}^n \alpha_i y_i
$$

The last term vanishes because $\sum_i \alpha_i y_i = 0$. For the first term, we have:

$$
\frac{1}{2} \mathbf{w}^\top \mathbf{w} = \frac{1}{2} \left(\sum_i \alpha_i y_i \mathbf{x}^{(i)}\right)^\top \left(\sum_j \alpha_j y_j \mathbf{x}^{(j)}\right) = \frac{1}{2} \sum_{i=1}^n \sum_{j=1}^n \alpha_i \alpha_j y_i y_j \mathbf{x}^{(i)\top} \mathbf{x}^{(j)}
$$

For the third term:

$$
\sum_{i=1}^n \alpha_i y_i \mathbf{w}^\top \mathbf{x}^{(i)} = \sum_{i=1}^n \alpha_i y_i \left(\sum_j \alpha_j y_j \mathbf{x}^{(j)}\right)^\top \mathbf{x}^{(i)} = \sum_{i=1}^n \sum_{j=1}^n \alpha_i \alpha_j y_i y_j \mathbf{x}^{(j)\top} \mathbf{x}^{(i)}
$$

Since $\mathbf{x}^{(i)\top} \mathbf{x}^{(j)} = \mathbf{x}^{(j)\top} \mathbf{x}^{(i)}$ (the inner product is symmetric), the third term equals the first term. Combining everything:

$$
\theta(\alpha) = \sum_{i=1}^n \alpha_i - \frac{1}{2} \sum_{i=1}^n \sum_{j=1}^n \alpha_i \alpha_j y_i y_j \mathbf{x}^{(i)\top} \mathbf{x}^{(j)}
$$

The **dual problem** is then:

$$
\begin{aligned}
\max_{\alpha} \quad & \sum_{i=1}^n \alpha_i - \frac{1}{2} \sum_{i=1}^n \sum_{j=1}^n \alpha_i \alpha_j y_i y_j \mathbf{x}^{(i)\top} \mathbf{x}^{(j)} \\
\text{subject to} \quad & \alpha_i \geq 0 \quad \text{for } i = 1, \ldots, n \\
& \sum_{i=1}^n \alpha_i y_i = 0
\end{aligned}
$$

This is also a convex quadratic programming problem, and it can be solved efficiently using standard QP solvers. The dual objective might look complicated, but it has a natural interpretation. The first term $\sum_i \alpha_i$ encourages large values of $\alpha_i$, which correspond to points near or on the margin boundaries (the support vectors). The second term is the negative of $\frac{1}{2}\lVert \mathbf{w}\rVert^2$ after writing $\mathbf{w}$ as a weighted combination of the training points. It couples the multipliers through label-weighted inner products. Together, the two terms select the maximum-margin separator while satisfying the dual constraints.

### Strong duality and Slater's condition

As discussed in Convex Optimization, **weak duality** states that the dual optimal value provides a lower bound on the primal optimal value. This always holds for any optimization problem. However, **strong duality** is the stronger condition where the dual and primal optimal values are exactly equal. Strong duality does not always hold, but for convex optimization problems satisfying certain constraint qualifications (like Slater's condition), strong duality is guaranteed.

For the dual problem to give us the same optimal value as the primal (strong duality), we need Slater's condition to hold. **Slater's condition** is a constraint qualification that requires the existence of a strictly feasible point for the primal problem. For a problem with inequality constraints $g_i(\mathbf{x}) \geq 0$, Slater's condition requires that there exists at least one point $\mathbf{x}$ such that all inequality constraints are satisfied with strict inequality: $g_i(\mathbf{x}) > 0$ for all $i$.

For the SVM primal problem with constraints $y_i(\mathbf{w}^\top \mathbf{x}^{(i)} + w_0) \geq 1$, Slater's condition requires finding $(\mathbf{w}, w_0)$ such that:

$$
y_i(\mathbf{w}^\top \mathbf{x}^{(i)} + w_0) > 1 \quad \text{for all } i = 1, \ldots, n
$$

When does this hold? If the data is linearly separable, there exists some hyperplane $(\mathbf{w}', w_0')$ that perfectly separates the classes, meaning $y_i(\mathbf{w}'^\top \mathbf{x}^{(i)} + w_0') > 0$ for all $i$. Since the data is finite and the inequality is strict, there exists some $\epsilon > 0$ such that $y_i(\mathbf{w}'^\top \mathbf{x}^{(i)} + w_0') \geq \epsilon$ for all $i$.

Now, using the scale invariance property, we can scale $(\mathbf{w}', w_0')$ by a factor $\gamma = \frac{1+\delta}{\epsilon}$ for any small $\delta > 0$ to get:

$$
y_i((\gamma \mathbf{w}')^\top \mathbf{x}^{(i)} + \gamma w_0') = \gamma \cdot y_i(\mathbf{w}'^\top \mathbf{x}^{(i)} + w_0') \geq \gamma \epsilon = 1 + \delta > 1
$$

This shows that $(\mathbf{w}, w_0) = (\gamma \mathbf{w}', \gamma w_0')$ is strictly feasible, satisfying Slater's condition. Therefore, strong duality holds for hard margin SVMs on linearly separable data, guaranteeing that solving the dual problem gives us the optimal solution to the primal.

### Complementary slackness and support vectors

Strong duality implies that the KKT (Karush-Kuhn-Tucker) conditions hold at the optimum. One of these conditions is **complementary slackness**:

$$
\alpha_i^* (1 - y_i(\mathbf{w}^{*\top} \mathbf{x}^{(i)} + w_0^*)) = 0 \quad \text{for all } i
$$

This condition means that for each training point, either $\alpha_i^* = 0$ or the constraint is active (the point lies exactly on the margin boundary). As mentioned earlier, these points with $\alpha_i^* > 0$ are the **support vectors**. These are the points that lie exactly on the margin boundaries, satisfying $y_i(\mathbf{w}^{*\top} \mathbf{x}^{(i)} + w_0^*) = 1$. The optimal hyperplane depends only on these support vectors. Points with $\alpha_i^* = 0$ do not contribute to $\mathbf{w}^* = \sum_i \alpha_i y_i \mathbf{x}^{(i)}$ and could be removed from the training set without changing the solution.

In practice, the solution vector $\alpha^*$ is typically sparse, meaning most $\alpha_i^*$ are zero. This sparsity is a key property of SVMs and makes them efficient at test time since predictions only require computing inner products with the support vectors rather than all training points.

### Computing the hyperplane

After solving the dual problem, we obtain $\alpha^*$ and can compute $\mathbf{w}^* = \sum_i \alpha_i^* y_i \mathbf{x}^{(i)}$ easily. However, we still need to find $w_0^*$. We can use any support vector for this. If $\mathbf{x}^+$ is a positive support vector (with $y = +1$ and $\alpha > 0$), then it satisfies $\mathbf{w}^{*\top} \mathbf{x}^+ + w_0^* = 1$, giving us $w_0^* = 1 - \mathbf{w}^{*\top} \mathbf{x}^+$. Similarly, if $\mathbf{x}^-$ is a negative support vector, it satisfies $\mathbf{w}^{*\top} \mathbf{x}^- + w_0^* = -1$, giving us $w_0^* = -1 - \mathbf{w}^{*\top} \mathbf{x}^-$.

While theoretically any support vector gives the correct $w_0^*$, in practice numerical errors from the optimization solver mean that different support vectors may give slightly different values. Averaging over all support vectors provides a more stable and robust estimate that is less sensitive to these numerical inaccuracies. The standard approach is to average over one positive and one negative support vector (or over all support vectors):

$$
w_0^* = -\frac{1}{2}(\mathbf{w}^{*\top} \mathbf{x}^+ + \mathbf{w}^{*\top} \mathbf{x}^-)
$$

where $\mathbf{x}^+$ is any positive support vector and $\mathbf{x}^-$ is any negative support vector. This can be further improved by averaging over all support vectors, which gives the most numerically stable result.

:::example
Consider a simple 2D dataset with four points:
- Positive class: $x_1 = (1, 1)$ with $y_1 = +1$ and $x_2 = (2, 2)$ with $y_2 = +1$
- Negative class: $x_3 = (-1, -1)$ with $y_3 = -1$ and $x_4 = (-2, -2)$ with $y_4 = -1$

The dual problem for this dataset is:

$$
\max_{\alpha} \sum_{i=1}^4 \alpha_i - \frac{1}{2} \sum_{i=1}^4 \sum_{j=1}^4 \alpha_i \alpha_j y_i y_j \mathbf{x}^{(i)\top} \mathbf{x}^{(j)}
$$

subject to $\alpha_i \geq 0$ and $\sum_{i=1}^4 \alpha_i y_i = 0$.

Computing the inner products: $x_1^\top x_1 = 2$, $x_1^\top x_3 = -2$, $x_3^\top x_3 = 2$, etc. The symmetry of this dataset means that the optimal solution has $\alpha_1 = \alpha_3 = \alpha$ for some value $\alpha > 0$, and $\alpha_2 = \alpha_4 = 0$ (the points further from the boundary are not support vectors).

Solving the optimization problem yields $\alpha_1 = \alpha_3 = 0.25$. This gives us:

$$
\mathbf{w}^* = \alpha_1 y_1 x_1 + \alpha_3 y_3 x_3 = 0.25 \cdot 1 \cdot (1,1) + 0.25 \cdot (-1) \cdot (-1,-1) = (0.5, 0.5)
$$

Using the support vector $x_1 = (1,1)$:

$$
w_0^* = 1 - \mathbf{w}^{*\top} x_1 = 1 - 0.5 \cdot 1 - 0.5 \cdot 1 = 0
$$

The optimal hyperplane is $0.5 x_1 + 0.5 x_2 = 0$, or equivalently $x_1 + x_2 = 0$, which perfectly bisects the two classes with support vectors at $(1,1)$ and $(-1,-1)$.

![The hard-margin solution for a symmetric two-dimensional dataset.](../../../assets/support-vector-machines/hard-margin-example.png)
:::

### Making predictions

Once we have trained the SVM and obtained the optimal parameters $\mathbf{w}^*$ and $w_0^*$, we can classify a new data point $\mathbf{x}$ by computing the signed distance to the decision boundary. The prediction is given by:

$$
\hat{y} = \operatorname{sign}(\mathbf{w}^{*\top} \mathbf{x} + w_0^*)
$$

Since $\mathbf{w}^* = \sum_{i=1}^n \alpha_i^* y_i \mathbf{x}^{(i)}$, we can write this in terms of the support vectors:

$$
\hat{y} = \operatorname{sign}\left(\sum_{i \in SV} \alpha_i^* y_i \mathbf{x}^{(i)\top} \mathbf{x} + w_0^*\right)
$$

where the sum is only over support vectors (points with $\alpha_i^* > 0$). After division by $\lVert \mathbf{w}^*\rVert$, the magnitude $|\mathbf{w}^{*\top} \mathbf{x} + w_0^*|$ gives the geometric distance to the decision boundary. The raw score itself is not a calibrated probability. This formulation in terms of inner products $\mathbf{x}^{(i)\top} \mathbf{x}$ will become important when we introduce kernels.

## Soft-margin SVM

The hard margin SVM requires that the data be linearly separable. In practice, data is often not linearly separable due to noise or inherent overlap between classes. Even if the data is technically separable, enforcing perfect separation may lead to overfitting.

Soft margin SVMs relax the hard margin constraints by introducing **slack variables** $\xi_i \geq 0$ for each training point. The slack variable $\xi_i$ measures how much point $i$ violates the margin constraint. If $\xi_i = 0$, the point satisfies the margin constraint perfectly. If $0 < \xi_i < 1$, the point is correctly classified but within the margin. If $\xi_i > 1$, the point is misclassified as it lies on the wrong side of the hyperplane. The modified constraint becomes:

$$
y_i(\mathbf{w}^\top \mathbf{x}^{(i)} + w_0) \geq 1 - \xi_i
$$

We want to minimize the total amount of slack, so we add a penalty term $C \sum_i \xi_i$ to the objective:

$$
\begin{aligned}
\min_{\mathbf{w}, w_0, \xi} \quad & \frac{1}{2} \mathbf{w}^\top \mathbf{w} + C \sum_{i=1}^n \xi_i \\
\text{subject to} \quad & y_i(\mathbf{w}^\top \mathbf{x}^{(i)} + w_0) \geq 1 - \xi_i \quad \text{for } i = 1, \ldots, n \\
& \xi_i \geq 0 \quad \text{for } i = 1, \ldots, n
\end{aligned}
$$

![A soft-margin SVM uses slack variables to allow margin violations.](../../../assets/support-vector-machines/soft-margin.png)

The hyperparameter $C > 0$ controls the trade-off between maximizing the margin and minimizing classification errors. A large value of $C$ penalizes slack heavily, pushing the solution toward the hard margin SVM (perfect separation if possible). A small value of $C$ allows more slack, resulting in a wider margin that may misclassify some training points.

You can interpret $C$ as a regularization parameter. When $C$ is large, we prioritize fitting the training data (low regularization). When $C$ is small, we prioritize finding a simple decision boundary with a large margin (high regularization).

![The value of C changes the balance between margin width and constraint violations.](../../../assets/support-vector-machines/regularization-strength.jpg)

### Soft-margin dual

The dual problem for soft margin SVMs is similar to the hard margin dual, with one important difference: the Lagrange multipliers are now upper-bounded by $C$. To see where this upper bound comes from, we need to derive the dual carefully.

We form the Lagrangian by introducing multipliers $\alpha_i \geq 0$ for the margin constraints and $\beta_i \geq 0$ for the non-negativity constraints on the slack variables:

$$
\mathcal{J}(\mathbf{w}, w_0, \xi, \alpha, \beta) = \frac{1}{2} \mathbf{w}^\top \mathbf{w} + C \sum_{i=1}^n \xi_i + \sum_{i=1}^n \alpha_i [1 - \xi_i - y_i(\mathbf{w}^\top \mathbf{x}^{(i)} + w_0)] - \sum_{i=1}^n \beta_i \xi_i
$$

To find the dual, we minimize with respect to the primal variables. Taking derivatives:

$$
\frac{\partial \mathcal{J}}{\partial \mathbf{w}} = \mathbf{w} - \sum_{i=1}^n \alpha_i y_i \mathbf{x}^{(i)} = 0 \implies \mathbf{w} = \sum_{i=1}^n \alpha_i y_i \mathbf{x}^{(i)}
$$

$$
\frac{\partial \mathcal{J}}{\partial w_0} = -\sum_{i=1}^n \alpha_i y_i = 0 \implies \sum_{i=1}^n \alpha_i y_i = 0
$$

$$
\frac{\partial \mathcal{J}}{\partial \xi_i} = C - \alpha_i - \beta_i = 0 \implies \alpha_i + \beta_i = C
$$

The third condition is crucial. Since $\beta_i \geq 0$, we have $\alpha_i = C - \beta_i \leq C$. Combined with $\alpha_i \geq 0$, this gives us the box constraint $0 \leq \alpha_i \leq C$. Substituting these conditions back into the Lagrangian and simplifying (following the same steps as for the hard margin case), we obtain:

$$
\begin{aligned}
\max_{\alpha} \quad & \sum_{i=1}^n \alpha_i - \frac{1}{2} \sum_{i=1}^n \sum_{j=1}^n \alpha_i \alpha_j y_i y_j \mathbf{x}^{(i)\top} \mathbf{x}^{(j)} \\
\text{subject to} \quad & 0 \leq \alpha_i \leq C \quad \text{for } i = 1, \ldots, n \\
& \sum_{i=1}^n \alpha_i y_i = 0
\end{aligned}
$$

The complementary slackness conditions now become more nuanced. For each point:
- If $\alpha_i = 0$, the point is correctly classified and outside the margin
- If $0 < \alpha_i < C$, the point is a support vector on the margin boundary
- If $\alpha_i = C$, the point is either on the wrong side of the margin or misclassified

The soft margin formulation applies even when data is not linearly separable, making it much more practical than the hard margin SVM.

It is important to understand that $C$ does not directly specify the number of errors allowed. A common misconception is that "C=1 allows 1 error", but this is incorrect. Instead, $C$ is a penalty coefficient that controls the trade-off between margin width and constraint violations. Looking at the objective $\frac{1}{2}\lVert\mathbf{w}\rVert^2 + C \sum_i \xi_i$, we see that $C$ weights how much we care about the total slack $\sum_i \xi_i$ relative to the margin term $\lVert\mathbf{w}\rVert^2$. The actual number of margin violations and misclassifications that occur depends on the data and the optimization, not on the specific value of $C$. When the data is separable, increasing $C$ moves the solution toward the hard-margin SVM, while smaller values of $C$ allow the optimizer to accept more slack in exchange for a larger margin.

## Kernel methods

So far, we have considered only linear decision boundaries. However, many real-world problems require non-linear decision boundaries. Kernel methods provide an elegant way to extend SVMs to non-linear classification without explicitly working in high-dimensional feature spaces.

The key idea behind non-linear SVMs is the same as in [[linear-regression|polynomial regression]]: transform the input data $\mathbf{x}$ into a higher-dimensional feature space using a feature map $\phi: \mathbb{R}^d \to \mathbb{R}^D$ where typically $D \gg d$. In this higher-dimensional space, the data may become linearly separable even if it was not separable in the original space. We then apply a linear SVM in the transformed feature space, which corresponds to a non-linear decision boundary in the original input space.

For example, consider data in $\mathbb{R}^2$ that is not linearly separable but can be separated by a circle. We can use the feature map:

$$
\phi(\mathbf{x}) = (x_1^2, \sqrt{2} x_1 x_2, x_2^2)
$$

This maps 2D points into 3D space, and a linear separator in 3D corresponds to a conic section (circle, ellipse, etc.) in the original 2D space.

### The kernel trick

Computing $\phi(\mathbf{x})$ explicitly can be expensive or even impossible when $D$ is very large or infinite. However, notice that the SVM dual only requires computing inner products between data points: $\mathbf{x}^{(i)\top} \mathbf{x}^{(j)}$ appears in the dual objective. If we use a feature map, we would need to compute $\phi(\mathbf{x}^{(i)})^\top \phi(\mathbf{x}^{(j)})$.

The **kernel trick** exploits the fact that for many useful feature maps, we can compute the inner product $\phi(\mathbf{x}^{(i)})^\top \phi(\mathbf{x}^{(j)})$ directly without explicitly computing $\phi(\mathbf{x}^{(i)})$ and $\phi(\mathbf{x}^{(j)})$. A **kernel function** $K(\mathbf{x}, \mathbf{x}')$ is defined as:

$$
K(\mathbf{x}, \mathbf{x}') = \phi(\mathbf{x})^\top \phi(\mathbf{x}')
$$

Not every function can serve as a valid kernel. The finite-set criterion is that every kernel matrix must be symmetric and positive semidefinite. Under the regularity assumptions of Mercer's theorem, this is equivalent to an inner-product representation in a feature space. This means that for any finite set of points $\{x_1, \ldots, x_n\}$, the kernel matrix $K_{ij} = K(\mathbf{x}^{(i)}, \mathbf{x}^{(j)})$ must be positive semidefinite.

Common kernel functions include the linear kernel $K(\mathbf{x}, \mathbf{x}') = \mathbf{x}^\top \mathbf{x}'$, polynomial kernels, and the RBF (Radial Basis Function) kernel. For a comprehensive discussion of kernel functions and their properties, see the kernel functions section in the Gaussian Processes notes. The choice of kernel and its hyperparameters significantly affects the decision boundary's shape and the model's generalization performance.

![Different kernels produce different nonlinear decision boundaries.](../../../assets/support-vector-machines/kernel-boundaries.png)

### Training and prediction with kernels

To see how kernels are used in SVMs, recall the soft margin dual problem:

$$
\max_{\alpha} \sum_{i=1}^n \alpha_i - \frac{1}{2} \sum_{i=1}^n \sum_{j=1}^n \alpha_i \alpha_j y_i y_j \mathbf{x}^{(i)\top} \mathbf{x}^{(j)}
$$

subject to $0 \leq \alpha_i \leq C$ and $\sum_i \alpha_i y_i = 0$. Notice that the objective depends on the data only through inner products $\mathbf{x}^{(i)\top} \mathbf{x}^{(j)}$.

Now suppose we want to work in a transformed feature space defined by $\phi$. If we were to derive the dual problem in this transformed space, we would replace each $\mathbf{x}$ with $\phi(\mathbf{x})$, giving:

$$
\max_{\alpha} \sum_{i=1}^n \alpha_i - \frac{1}{2} \sum_{i=1}^n \sum_{j=1}^n \alpha_i \alpha_j y_i y_j \phi(\mathbf{x}^{(i)})^\top \phi(\mathbf{x}^{(j)})
$$

The kernel trick is to recognize that we can replace $\phi(\mathbf{x}^{(i)})^\top \phi(\mathbf{x}^{(j)})$ with a kernel function $K(\mathbf{x}^{(i)}, \mathbf{x}^{(j)})$ without ever computing $\phi$ explicitly. This gives us the kernelized dual problem:

$$
\begin{aligned}
\max_{\alpha} \quad & \sum_{i=1}^n \alpha_i - \frac{1}{2} \sum_{i=1}^n \sum_{j=1}^n \alpha_i \alpha_j y_i y_j K(\mathbf{x}^{(i)}, \mathbf{x}^{(j)}) \\
\text{subject to} \quad & 0 \leq \alpha_i \leq C \\
& \sum_{i=1}^n \alpha_i y_i = 0
\end{aligned}
$$

For prediction on a new point $\mathbf{x}$, we again just need inner products between $\mathbf{x}$ and the training points. The prediction rule becomes:

$$
\hat{y} = \operatorname{sign}\left(\sum_{i \in SV} \alpha_i y_i K(\mathbf{x}^{(i)}, \mathbf{x}) + w_0\right)
$$

where the sum is over support vectors only. Notice that we never need to explicitly compute $\phi(\mathbf{x})$ or $\mathbf{w}$ in the feature space. Everything is expressed in terms of kernel evaluations.

## Multiclass SVMs

The SVM formulation we have developed is inherently binary (two classes). For multiclass problems with $M > 2$ classes, there are several approaches.

One approach is **one-vs-rest**: train $M$ binary SVMs, where classifier $k$ separates class $k$ from all other classes. At test time, classify a point $\mathbf{x}$ according to the classifier with the highest score, where the score for classifier $k$ is the decision function value $\mathbf{w}_k^\top \mathbf{x} + \mathbf{w}_{k,0}$. The point is assigned to the class $\arg\max_k (\mathbf{w}_k^\top \mathbf{x} + \mathbf{w}_{k,0})$, corresponding to the classifier that is most confident in its positive prediction.

Another approach is **one-vs-one**: train $\binom{M}{2}$ binary SVMs, one for each pair of classes. At test time, use voting to determine the final class.

A more principled approach is to extend the margin concept directly to multiple classes. For each class $z \in \{1, 2, \ldots, M\}$, we introduce a separate weight vector $\mathbf{w}_z \in \mathbb{R}^d$ and bias term $w_{z,0}$. Each weight vector $\mathbf{w}_z$ lives in the same $d$-dimensional feature space as the original data. The concatenation notation $\mathbf{W} = [\mathbf{w}_1, \mathbf{w}_2, \ldots, \mathbf{w}_M] \in \mathbb{R}^{d \times M}$ is simply a compact way to represent all $M$ weight vectors as columns of a matrix, where column $z$ contains the weights for class $z$. There are no "spaces inbetween" - this is purely a mathematical notation for organizing the parameters.

For prediction, we compute a score $\mathbf{w}_z^\top \mathbf{x} + w_{z,0}$ for each class $z$ by taking the inner product of the input $\mathbf{x}$ with that class's weight vector $\mathbf{w}_z$. The class with the highest score is chosen. For a point with true label $z_i$, we require:

$$
\mathbf{w}_{z_i}^\top \mathbf{x}^{(i)} + \mathbf{w}_{z_i,0} \geq \max_{z \neq z_i} (\mathbf{w}_z^\top \mathbf{x}^{(i)} + w_{z,0}) + 1
$$

This ensures that the score for the correct class exceeds the score for any incorrect class by at least a margin of 1. This formulation leads to a multiclass SVM that can be solved similarly to the binary case.

![Decision boundaries for a multiclass SVM.](../../../assets/support-vector-machines/multiclass-boundaries.png)
