---
title: Backpropagation
type: concept
created: 2026-07-16
updated: 2026-07-16
tags: [optimization, training, math]
status: draft
sources: ["src:e513b3b742"]
---

# Backpropagation

[[gradient-descent]] needs $\nabla L$: the derivative of the loss with respect to **every single weight** in the network. A modern model has billions of them, so how that gradient is obtained is not a detail, it decides whether training is possible at all.

**Backpropagation** is the algorithm that computes all of them at once, for about the cost of a single forward pass. The reason it can is structural: a network is one big composite function, so the chain rule applies, and the work done for the layers near the output is exactly the work the layers below need. Backpropagation is the bookkeeping that does that shared work once instead of once per weight.

## The forward pass

First, the thing being differentiated. A network is a stack of layers, each applying a linear map and then a nonlinearity. Each layer has a weight matrix $\mathbf{W}$ and bias $\mathbf{b}$; the **pre-activations** $\mathbf{z}$ are what the linear map produces and the **activations** $\mathbf{h}$ are what comes out after the activation function $\sigma$:

$$
\mathbf{z} = \mathbf{W}\mathbf{x} + \mathbf{b},
\qquad
\mathbf{h} = \sigma(\mathbf{z})
$$

Running an input through the stack layer by layer is the **forward pass**, and the output of the last layer is the network's output.

:::example A forward pass through a 2-2-1 network
Two inputs, two hidden units, one output, sigmoid throughout. Weights $w_1,\dots,w_4$ connect the inputs to the hidden units and $w_5, w_6$ connect the hidden units to the output, with all biases zero.

| $x_1$ | $x_2$ | $w_1$ | $w_2$ | $w_3$ | $w_4$ | $w_5$ | $w_6$ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0.888 | -0.49 | 1.76 | 0.4 | 0.97 | 2.24 | 1.86 | -0.97 |

The first hidden unit:

$$
z_1 = 0.888 \cdot 1.76 + (-0.49)\cdot 0.4 = 1.367,
\qquad
h_1 = \sigma(1.367) = \frac{1}{1+e^{-1.367}} = 0.797
$$

The second gives $z_2 = -0.236$ and $h_2 = \sigma(-0.236) = 0.441$. With both hidden activations in hand, the output:

$$
z_3 = 0.797\cdot 1.86 + 0.441\cdot(-0.97) = 1.055,
\qquad
y = \sigma(1.055) = 0.741
$$

![The forward pass of the simple 2-2-1 network.|520](../../../assets/backpropagation/forward-pass.gif)
:::

In matrix form the whole pass is two multiplications, each followed by an activation:

$$
\mathbf{z}^{(1)} = \mathbf{W}^{(1)}\mathbf{x} + \mathbf{b}^{(1)},
\quad
\mathbf{h} = \sigma(\mathbf{z}^{(1)}),
\qquad
z^{(2)} = \mathbf{W}^{(2)}\mathbf{h} + b^{(2)},
\quad
y = \sigma(z^{(2)})
$$

so the network is the composite function

$$
y = \sigma\Big(\mathbf{W}^{(2)}\,\sigma\big(\mathbf{W}^{(1)}\mathbf{x} + \mathbf{b}^{(1)}\big) + b^{(2)}\Big).
$$

A deeper network just stacks more linear-then-activation layers. That compositional structure is the whole opening for backpropagation.

## The chain rule

:::note The chain rule
For differentiable $f$ and $g$ and the composite $h(x) = f(g(x))$,

$$
h'(x) = f'(g(x))\,g'(x)
\qquad\text{or}\qquad
\frac{dh}{dx} = \frac{df}{dg}\frac{dg}{dx}
$$

The denominator $dg$ matches the next numerator, which is the "chain", and the notation invites you to think of them cancelling. For example $h(x) = (x^2+1)^3$ factors as $f(x)=x^3$, $g(x)=x^2+1$, giving $h'(x) = 3(x^2+1)^2\cdot 2x$.

The point to carry: **the derivative of a composite can be computed step by step from the outside in.** A network is one big composite, so this is the opening.
:::

A network does not feed a single variable into each layer but a whole vector, so we need the multivariable version.

:::note The multivariate chain rule
Suppose a scalar $L$ depends on intermediates $u_1,\dots,u_m$, and each $u_j$ depends on $x$. A change in $x$ reaches $L$ through *every* $u_j$, and the contributions add:

$$
\frac{dL}{dx} = \sum_{j=1}^{m}\frac{\partial L}{\partial u_j}\frac{\partial u_j}{\partial x}
$$

If $\mathbf{u} = \mathbf{g}(\mathbf{x})$ is vector-valued and $L = f(\mathbf{u})$, stacking those sums for every input coordinate is exactly a matrix-vector product:

$$
\nabla_{\mathbf{x}}L = \mathbf{J}_{\mathbf{g}}^\top\,\nabla_{\mathbf{u}}L,
\qquad
[\mathbf{J}_{\mathbf{g}}]_{ji} = \frac{\partial u_j}{\partial x_i}
$$

This "sum over all paths" is the rule backpropagation applies at every layer.
:::

## The error signal

Write the network as a composition of layer maps $\mathbf{H}_1,\dots,\mathbf{H}_L$ with $\mathbf{z}_k = \mathbf{H}_k(\mathbf{z}_{k-1})$, input $\mathbf{z}_0 = \mathbf{x}$, and the loss $L$ computed from the output $\mathbf{z}_L$.

The naive approach differentiates the loss with respect to each weight separately. That repeats almost all of the work, because an early weight influences the loss *only through every layer above it*, and those upper layers are the same for every early weight. Backpropagation organizes the computation so each shared intermediate is computed exactly once.

The object that makes that possible is the **error signal**, or **delta**: the gradient of the loss with respect to a layer's activations,

$$
\boldsymbol{\delta}_k \coloneqq \frac{\partial L}{\partial\mathbf{z}_k}.
$$

It measures how much the loss responds to a small change in $\mathbf{z}_k$, or informally, how strongly the loss "wants" that layer's output to change.

:::note Is the error signal not just the gradient?
It is *a* gradient, but not the one we want. The error signal is the gradient with respect to an intermediate **activation**, an internal quantity. What the update needs is the gradient with respect to the **weights**.

The error signal is the bridge. Once we know how sensitive the loss is to a layer's output, one extra step of the chain rule turns that into the gradient with respect to that layer's weights. So we compute the error signals first and read the weight gradients off them.
:::

To see that last step, zoom in on a single unit $h = \phi(\langle\mathbf{w},\mathbf{z}\rangle)$ with weights $\mathbf{w}$, input $\mathbf{z}$ from the layer below, and activation $\phi$. Fix the two directions:

- **Upstream** is the input side, toward $\mathbf{x}$. The vector $\mathbf{z}$ flows in during the forward pass.
- **Downstream** is the output side, toward the loss. The error signal $\delta = \partial L/\partial h$ flows back from there during the backward pass.

The chain rule then factors the unit's weight gradient into one piece from each direction, plus a local one:

$$
\nabla_{\mathbf{w}}L
= \frac{\partial L}{\partial h}\,\nabla_{\mathbf{w}}h
= \underbrace{\delta}_{\text{downstream}}\cdot\underbrace{\phi'(\langle\mathbf{w},\mathbf{z}\rangle)}_{\text{local}}\cdot\underbrace{\mathbf{z}}_{\text{upstream}}
$$

Read it left to right: $\delta$ says how much the loss cares about this unit's output, $\phi'$ says how much the output moves when the pre-activation moves, and $\mathbf{z}$ says how much the pre-activation moves when each weight moves.

Everything except $\delta$ is already known from the forward pass. **So the whole problem reduces to computing the error signals efficiently.**

## The recurrence

Moving an error signal from one layer to the one below needs the Jacobian of a layer map, so it is worth being precise about what that is.

:::note Derivative, gradient, Jacobian, Hessian
All derivatives. They differ only in the shapes going in and out.

| object | for | is |
| --- | --- | --- |
| **derivative** $f'(x)$ | $f:\mathbb{R}\to\mathbb{R}$ | a number, the slope |
| **gradient** $\nabla f(\mathbf{x})$ | $f:\mathbb{R}^n\to\mathbb{R}$ | a vector of $n$ partials, pointing in the direction of steepest increase |
| **Jacobian** $\mathbf{J}_{\mathbf{f}}$ | $\mathbf{f}:\mathbb{R}^n\to\mathbb{R}^m$ | the $m\times n$ matrix of every $\partial f_i/\partial x_j$; row $i$ is the gradient of output $i$ |
| **Hessian** $\nabla^2 f(\mathbf{x})$ | $f:\mathbb{R}^n\to\mathbb{R}$ | the $n\times n$ matrix of second partials, describing curvature |

A gradient is just the special case $m=1$: a one-row Jacobian. The Hessian is what drives the analysis in [[gradient-descent-convergence]].
:::

A layer map $\mathbf{H}:\mathbb{R}^n\to\mathbb{R}^m$ takes one layer's activations to the next, so its Jacobian $[\mathbf{J}_{\mathbf{H}}]_{ij} = \partial h_i/\partial z_j$ says how output $i$ responds to input $j$. It is the best local linear approximation of the map, straight from the first-order Taylor expansion,

$$
\mathbf{H}(\mathbf{z}+\Delta\mathbf{z}) \approx \mathbf{H}(\mathbf{z}) + \mathbf{J}_{\mathbf{H}}(\mathbf{z})\,\Delta\mathbf{z},
$$

so near $\mathbf{z}$ the layer behaves like multiplication by the matrix $\mathbf{J}_{\mathbf{H}}$. That is exactly the object the multivariate chain rule multiplies together.

Now the heart of it. The loss reaches layer $k$ *only* through layer $k+1$, so the multivariate chain rule expresses one error signal in terms of the next:

$$
\boldsymbol{\delta}_k
= \frac{\partial L}{\partial\mathbf{z}_k}
= \left[\frac{\partial\mathbf{z}_{k+1}}{\partial\mathbf{z}_k}\right]^\top\frac{\partial L}{\partial\mathbf{z}_{k+1}}
= \mathbf{J}_{k+1}^\top\,\boldsymbol{\delta}_{k+1}
$$

Unrolling it shows the error signal at any layer is the output error pushed back through a product of transposed Jacobians:

$$
\boldsymbol{\delta}_k = \mathbf{J}_{k+1}^\top\mathbf{J}_{k+2}^\top\cdots\mathbf{J}_L^\top\,\boldsymbol{\delta}_L
$$

**The efficiency lives in never forming that product as a matrix.** Start from the output error $\boldsymbol{\delta}_L$ and multiply by one transposed Jacobian at a time, moving backwards. Each step is a **vector-Jacobian product**: an upstream gradient (a vector) against a Jacobian, costing about as much as one layer of the forward pass. Keeping a vector at every step, rather than building a full $m \times n$ Jacobian, is what makes the backward pass as cheap as the forward one. Each $\boldsymbol{\delta}_k$ is then reused for every weight in layer $k$ *and* to produce $\boldsymbol{\delta}_{k-1}$, where differentiating weight by weight would recompute those shared products over and over.

That product of Jacobians is also where training goes wrong when it goes wrong, which is [[vanishing-gradients]].

:::warning The backward pass needs the forward pass
The error signals depend implicitly on the input and target, since $\boldsymbol{\delta}_L = \boldsymbol{\delta}_L(\mathbf{x},\mathbf{y})$, and each Jacobian $\mathbf{J}_k = \mathbf{J}_k(\mathbf{z}_{k-1})$ depends on the activation feeding into it. Evaluating the Jacobians therefore requires the activations from a forward pass.

This is why training always runs a forward pass first and **caches** the activations, then a backward pass that consumes them. It is also why memory, not just compute, limits model size.
:::

### The layer Jacobian

For the usual layer $\mathbf{H}(\mathbf{z}) = \phi(\mathbf{W}\mathbf{z})$ the Jacobian is simple. Write $\mathbf{a} = \mathbf{W}\mathbf{z}$. The linear part contributes $\partial a_i/\partial z_j = w_{ij}$, that is the matrix $\mathbf{W}$; and $\phi$ acts componentwise, so $\partial h_i/\partial a_l = \phi'(a_i)$ only when $l = i$ and vanishes otherwise. A diagonal times $\mathbf{W}$:

$$
\begin{aligned}
\text{linear } (\phi = \mathrm{id}): \quad & \mathbf{J}_{\mathbf{H}} = \mathbf{W} \\
\text{ReLU}: \quad & \mathbf{J}_{\mathbf{H}} = \mathrm{diag}(\boldsymbol{\chi})\,\mathbf{W}, \quad \boldsymbol{\chi} = \mathbb{1}[\mathbf{W}\mathbf{z} > 0] \in \{0,1\}^m \\
\text{sigmoid}: \quad & \mathbf{J}_{\mathbf{H}} = \mathrm{diag}(\boldsymbol{\chi})\,\mathbf{W}, \quad \boldsymbol{\chi} = \sigma'(\mathbf{W}\mathbf{z}) \in (0,1)^m
\end{aligned}
$$

The diagonal $\boldsymbol{\chi}$ is just the activation derivative at the pre-activation: a **gate**, which for ReLU passes a coordinate or zeroes it, and for the sigmoid scales it by a number in $(0,1)$. Whether that gate is $1$ or a fraction is exactly what decides [[vanishing-gradients]].

Plugging this into the recurrence, propagating an error back through a layer means multiplying elementwise by $\phi'$ and then by $\mathbf{W}^\top$. Writing $\mathbf{a}_k = \mathbf{W}_k\mathbf{z}_{k-1} + \mathbf{b}_k$:

$$
\begin{aligned}
\boldsymbol{\delta}_{\mathbf{a}_k} &= \boldsymbol{\delta}_k \odot \phi'(\mathbf{a}_k) && \text{error at the pre-activation} \\
\frac{\partial L}{\partial\mathbf{W}_k} &= \boldsymbol{\delta}_{\mathbf{a}_k}\,\mathbf{z}_{k-1}^\top && \text{outer product of error and input} \\
\frac{\partial L}{\partial\mathbf{b}_k} &= \boldsymbol{\delta}_{\mathbf{a}_k} && \text{the bias sees the error directly} \\
\boldsymbol{\delta}_{k-1} &= \mathbf{W}_k^\top\,\boldsymbol{\delta}_{\mathbf{a}_k} && \text{error passed to the layer below}
\end{aligned}
$$

where $\odot$ is the elementwise product. The weight gradient is an outer product of the layer's pre-activation error with its input, which is the single-unit rule $\delta\,\phi'\,\mathbf{z}$ applied to every unit at once. To see where the outer product comes from, note a linear layer $\mathbf{y} = \mathbf{W}\mathbf{z}$ has $\partial y_i/\partial w_{jk} = z_k\,\mathbb{1}\{i=j\}$, since $w_{jk}$ appears only in output $y_j$, so the chain rule collapses to a single term:

$$
\left[\frac{\partial L}{\partial\mathbf{W}}\right]_{jk}
= \sum_i \frac{\partial L}{\partial y_i}\frac{\partial y_i}{\partial w_{jk}}
= \frac{\partial L}{\partial y_j}\,z_k
\quad\Longrightarrow\quad
\frac{\partial L}{\partial\mathbf{W}} = \frac{\partial L}{\partial\mathbf{y}}\,\mathbf{z}^\top
$$

## The algorithm

The recurrence needs a starting value, the error signal at the output, and that depends only on the loss:

$$
\begin{aligned}
\text{squared loss } L = \tfrac12\lVert\mathbf{y}-\boldsymbol{\Psi}(\mathbf{x})\rVert^2:\quad & \boldsymbol{\delta}_L = \boldsymbol{\Psi}(\mathbf{x}) - \mathbf{y} \\
\text{logistic loss } L = -\ln\sigma(y\Psi(\mathbf{x})),\ y \in \{-1,1\}:\quad & \delta_L = -y\,\sigma(-y\Psi(\mathbf{x}))
\end{aligned}
$$

The squared-loss error signal is just the residual, the gap between prediction and target, which is as intuitive as it gets: the loss wants the output moved by exactly how wrong it is. Training on a minibatch is then a loop:

1. Forward pass, computing and caching the activations $\mathbf{z}_1,\dots,\mathbf{z}_L$.
2. Compute the loss-specific error signal $\boldsymbol{\delta}_L$ at the output.
3. Backpropagate by vector-Jacobian products to get $\boldsymbol{\delta}_{L-1},\dots,\boldsymbol{\delta}_1$.
4. Read the weight gradients off the error signals, accumulating over the minibatch.
5. Take a [[gradient-descent#stochastic-gradient-descent|minibatch gradient descent]] step, or a step of whichever of the [[optimizers]] is in use.

:::example Backprop through the 2-2-1 network
Take the squared loss against a target $y^*$. The output error is $\delta_3 = (y-y^*)\,\sigma'(z_3)$.

The gradient of the output weight $w_5$ is $\delta_3\,h_1$, since $h_1$ is the input feeding that weight. To reach a hidden weight like $w_1$, push the error one layer further,

$$
\delta_1 = \delta_3\,w_5\,\sigma'(z_1),
\qquad
\frac{\partial L}{\partial w_1} = \delta_1\,x_1 .
$$

Notice the single factor $\delta_3$ being reused for every weight beneath it. That reuse *is* the saving over differentiating each weight on its own, and it is the whole algorithm in miniature.
:::

Deriving these by hand is fine for a 2-2-1 network and hopeless for anything real. [[automatic-differentiation]] is how the derivation itself gets automated, and it turns out to be this same backward pass generalized from whole layers to arbitrary elementary operations.
