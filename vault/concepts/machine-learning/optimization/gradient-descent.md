---
title: Gradient descent
type: concept
created: 2026-07-16
updated: 2026-07-23
tags: [optimization, training, math]
status: draft
sources: ["src:bfa6742977"]
---

# Gradient descent

Training a model means choosing the parameters that make a loss as small as possible. For anything past the simplest models there is no closed form to solve for, so the parameters have to be found by walking towards them: start somewhere, take a small step downhill, repeat.

**Gradient descent** is that walk. At every step it moves in the direction the loss falls fastest, which is the negative gradient.

Write $L: \mathbb{R}^d \to \mathbb{R}$ for the loss as a function of the parameters $\boldsymbol{\theta} \in \mathbb{R}^d$. The **gradient** is the vector of partial derivatives,

$$
\nabla L(\boldsymbol{\theta}) = \left(\frac{\partial L}{\partial\theta_1},\ \dots,\ \frac{\partial L}{\partial\theta_d}\right),
$$

and it points in the direction of steepest *increase*. So its negative points downhill, and the algorithm is one line, starting from some $\boldsymbol{\theta}_0$ and using a **step size** (or **learning rate**) $\eta > 0$:

$$
\boldsymbol{\theta}_{k+1} = \boldsymbol{\theta}_k - \eta\,\nabla L(\boldsymbol{\theta}_k)
$$

![A path descending a non-convex loss surface towards a minimum. Where the path ends up depends on where it started.|560](../../../assets/gradient-descent/loss-surface-descent.png)

Two pages carry the rest of the story. [[backpropagation]] is what makes $\nabla L$ cheap to compute for a neural network, without which none of this is practical. [[gradient-descent-convergence]] asks when the walk actually arrives, and its answer is the reason [[optimizers]] exist at all.

## Why the negative gradient

Calling the negative gradient "downhill" is worth earning rather than asserting, and the argument also explains what the step size is really doing.

Stand at $\boldsymbol{\theta}$ and consider stepping by some small vector $\mathbf{d}$. A first-order Taylor expansion replaces the loss near $\boldsymbol{\theta}$ with a flat tilted plane:

$$
L(\boldsymbol{\theta} + \mathbf{d}) \approx L(\boldsymbol{\theta}) + \nabla L(\boldsymbol{\theta})^\top\mathbf{d}
$$

We want the loss to drop as much as possible, so among all directions $\mathbf{d}$ of some fixed small length we want the one making $\nabla L(\boldsymbol{\theta})^\top\mathbf{d}$ as *negative* as it can be. The Cauchy-Schwarz inequality bounds that inner product,

$$
\left|\nabla L(\boldsymbol{\theta})^\top\mathbf{d}\right| \le \lVert\nabla L(\boldsymbol{\theta})\rVert\,\lVert\mathbf{d}\rVert,
$$

with equality only when $\mathbf{d}$ is parallel to the gradient. The inner product is therefore most negative when $\mathbf{d}$ points exactly opposite the gradient. That is what singles out $-\nabla L(\boldsymbol{\theta})$: not "downhill" loosely, but the *steepest* downhill direction, and Cauchy-Schwarz is what proves no other direction beats it.

![A curve, its tangent line at a point, and the step taken along the negative gradient. The step size controls how far we trust the tangent before recomputing.|520](../../../assets/gradient-descent/taylor-step.png)

The learning rate now has a clear job. The Taylor expansion is only a local fiction, trustworthy near $\boldsymbol{\theta}$ and worthless far from it, and $\eta$ decides how far to trust it before recomputing the gradient. Too large a step lands somewhere the linear picture never described, so the loss can rise instead of fall. Too small a step is safe and slow.

:::example Steepest descent in one dimension
Take $L(\theta) = \tfrac12\theta^2$, so $L'(\theta) = \theta$. At $\theta_0 = 3$ the loss is $4.5$ and the derivative is $3$: a positive slope, so the tangent rises to the right and falls to the left. Stepping against the derivative moves left,

$$
\theta_1 = 3 - \eta\cdot 3 = 2.7 \quad (\eta = 0.1),
\qquad
L(\theta_1) = 3.645 < 4.5 .
$$

In one dimension "opposite the gradient" is just "downhill" and there is nothing to choose. In higher dimensions there are infinitely many downhill directions, and the Cauchy-Schwarz argument above is what picks the best one.
:::

## Convex and non-convex

If the loss is **convex**, gradient descent reaches the global minimum, because a convex function has no suboptimal local minima to fall into. That is the comfortable case and it is not ours.

The losses that matter for deep models are non-convex: high-dimensional surfaces littered with local minima, flat plateaus, and saddle points, any of which can stall the walk. Where you end up depends on where you started. Most of what can still be said is local, and [[gradient-descent-convergence]] says it.

## Stochastic gradient descent

There is a second problem, and it is about cost rather than geometry.

What we actually want to minimize is the **risk**, the expected loss over the whole data distribution, $\mathbb{E}_{(\mathbf{x},y)}\left[L_{\boldsymbol{\theta}}(\mathbf{x},y)\right]$. We cannot: that expectation needs the distribution, and we have a finite training set instead. So we minimize the **empirical risk**, the average loss over the $n$ training examples,

$$
L(\boldsymbol{\theta}) = \frac{1}{n}\sum_{i=1}^{n}L_i(\boldsymbol{\theta}),
$$

which is a Monte Carlo estimate of the risk, the sample mean standing in for the expectation (see [[law-of-large-numbers]]).

That still leaves every step summing over all $n$ examples, which is hopeless when $n$ is large. **Stochastic gradient descent** takes the same idea one level further: if a sample average can stand in for the risk, a *smaller* sample average can stand in for the gradient. Draw a random **minibatch** $S_t \subseteq \{1,\dots,n\}$ and step on its gradient alone:

$$
\boldsymbol{\theta}_{k+1} = \boldsymbol{\theta}_k - \eta\,\frac{1}{|S_t|}\sum_{i \in S_t}\nabla L_i(\boldsymbol{\theta}_k)
$$

This is only legitimate because the minibatch gradient is an **unbiased** estimate of the full gradient: its expected value *is* the thing it estimates, so there is no systematic error, only noise that averages out (see [[estimators]]). Here the randomness is the draw of the minibatch.

:::proof The minibatch gradient is unbiased
Draw a minibatch of fixed size $m = |S_t|$ uniformly at random from the $n$ examples. By symmetry every index is equally likely to be included, and since $m$ slots are filled from $n$ examples, $\mathbb{P}(i \in S_t) = m/n$. Write the minibatch gradient with an indicator and take expectations:

$$
\begin{aligned}
\mathbb{E}_{S_t}\!\left[\frac{1}{m}\sum_{i\in S_t}\nabla L_i(\boldsymbol{\theta})\right]
&= \frac{1}{m}\sum_{i=1}^{n}\mathbb{P}(i \in S_t)\,\nabla L_i(\boldsymbol{\theta}) \\
&= \frac{1}{m}\sum_{i=1}^{n}\frac{m}{n}\,\nabla L_i(\boldsymbol{\theta}) \\
&= \frac{1}{n}\sum_{i=1}^{n}\nabla L_i(\boldsymbol{\theta})
= \nabla L(\boldsymbol{\theta})
\end{aligned}
$$

The batch size cancels, leaving exactly the full gradient. Note what this does *not* say: the estimate is unbiased for any $m$, including $m=1$, so batch size trades variance against compute and not correctness.
:::

So on average SGD walks the same way full-batch gradient descent does, with random noise around it. The noise is cheap, since each step reads a handful of examples instead of all $n$. It is also, unexpectedly, useful: at a saddle point the gradient nearly vanishes even though the point is not a minimum, and plain gradient descent has nothing to push it off. The noise does that pushing.

:::note In practice the draws are not independent
The unbiasedness above assumed each minibatch is a fresh uniform sample. Real training does something subtly different: it shuffles the dataset once and sweeps through it in disjoint minibatches, an **epoch**, so within an epoch the examples are drawn *without replacement*. Averaged over the shuffle a single batch is still the full gradient in expectation, but the batches of one epoch form a partition rather than independent draws. Conditioned on the batches already consumed this epoch, the next one can only hold the not-yet-seen examples, so it is a *biased* estimate of the full gradient. The i.i.d. assumption the unbiasedness rests on is broken.

Empirically the bias does not seem to hurt, and it even turns the *order* of the data into a lever. The subfield of **curriculum learning** studies which ordering trains the best model, and even randomly chosen orderings measurably change the final result ([Dodge et al. 2020](https://arxiv.org/abs/2002.06305)).
:::

That is worth holding onto, because it is a rare case of an approximation being better than the thing it approximates. The convergence analysis in [[gradient-descent-convergence]] is nonetheless written for full-batch descent, which isolates the geometry of the loss from the sampling noise.
