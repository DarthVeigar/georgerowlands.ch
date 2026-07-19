---
title: Automatic differentiation
type: concept
created: 2026-07-16
updated: 2026-07-16
tags: [optimization, training, math]
status: draft
sources: ["src:e513b3b742"]
---

# Automatic differentiation

[[backpropagation]] derives the gradient of a loss with respect to every weight, layer by layer, by hand. That is fine for a 2-2-1 network and impossible for anything real, and worse, the derivation has to be redone every time the architecture changes. Nobody would try a new idea if trying it meant a page of calculus first.

**Automatic differentiation** (autodiff) removes that step. It computes the gradients for us, automatically and *exactly*, and it is what turned architecture design into something you can experiment with.

The word "exactly" is doing work there, and it is worth pinning down what autodiff is not:

- It is not **numerical** differentiation, which approximates $f'(x) \approx \frac{f(x+\varepsilon)-f(x)}{\varepsilon}$ and trades one error against another as $\varepsilon$ shrinks.
- It is not **symbolic** differentiation, which manipulates expressions into a closed-form derivative and tends to produce enormous ones.

Autodiff evaluates the derivative to machine precision without ever writing it down as a formula, and the trick is that it never needs the formula, only the chain rule applied to operations it already knows.

## The computational graph

Autodiff rests on one observation: every operation in a network is built from **elementary** pieces, addition, multiplication, exponentials, sines. Each of those has a known local derivative. So if we record the sequence of operations performed, the chain rule can be applied to that record mechanically.

That record is the **computational graph**: a directed acyclic graph whose nodes are operations and whose edges carry data from one to the next. (The flattened list of intermediate operations is sometimes called the evaluation trace, or Wengert list.)

A forward pass evaluates the nodes in order. A backward pass walks the graph in reverse, attaching to each node the gradient of the loss with respect to its output and multiplying by that node's local Jacobian. **That reverse traversal is exactly backpropagation**, generalized from whole layers to arbitrary elementary operations, which is the sense in which backprop is a special case of autodiff rather than a different idea.

![A computational graph for z = l(w) with w = log(x1 x2) sin(x2). The forward pass on the left records each elementary operation; the backward pass on the right computes a local gradient for each. Where a value feeds more than one operation, the gradients returning along the different paths are added. Figure adapted from the PyTorch blog.|620](../../../assets/automatic-differentiation/computational-graph.png)

## The local rules

The rules at each node are small enough to state completely, and together they explain a question that comes up constantly, namely why an addition node just copies the incoming gradient.

- **Addition** $c = a+b$ has $\partial c/\partial a = \partial c/\partial b = 1$. Its local Jacobian is the identity, so it copies the upstream gradient unchanged to each input. That is the answer: not a convention, just the derivative of a sum.
- **Multiplication** $c = a\cdot b$ has $\partial c/\partial a = b$ and $\partial c/\partial b = a$. It routes the upstream gradient to each input scaled by the *other* input, effectively swapping the operands.
- **Fan-out**, a value feeding several downstream operations, **accumulates**. The gradients arriving along the different paths are summed, which is the multivariate chain rule once more: a change here reaches the loss by every route, and the contributions add.

That last rule is the one that makes weight sharing work, and it is why a [[recurrent-neural-networks|recurrent network]] can reuse the same matrix at every timestep and still get a correct gradient: the shared weight is a fan-out, and its gradient is the sum over timesteps.

## Backpropagation is dynamic programming

:::note Why the reuse is not a coincidence
Reverse-mode autodiff is a **dynamic programming** algorithm, and saying so explains where the efficiency comes from rather than just observing it.

The error signals $\boldsymbol{\delta}_k$ are the subproblems, and they **overlap heavily**: the error signal at a node is needed by every parameter at that node, *and* is the ingredient for the error signals of every node feeding into it, through $\boldsymbol{\delta}_k = \mathbf{J}_{k+1}^\top\boldsymbol{\delta}_{k+1}$.

Overlapping subproblems plus a recurrence is exactly the setting dynamic programming is for. Backpropagation solves each subproblem once and stores it, which is memoization. The forward pass's cache of activations does the same job for the forward quantities. Differentiating each weight independently is the naive recursion that recomputes those shared subproblems exponentially often.
:::

This is why the gradient of a function can be computed in the same complexity as evaluating the function itself, a result that sounds too good and is nonetheless true for reverse mode. You pay for it in **memory**, since the whole forward trace must be kept to be consumed on the way back, which is why activation memory rather than arithmetic is usually what limits model and batch size.

## In practice

Modern libraries implement all of this. Theano pioneered symbolic graph-based autodiff and heavily influenced what came after, while [PyTorch](https://pytorch.org/docs/stable/notes/autograd.html) and [JAX](https://docs.jax.dev/en/latest/automatic-differentiation.html) use imperative, dynamic autodiff that builds the graph as the code runs, so the graph can differ on every call and ordinary control flow just works.

What this buys, beyond convenience: gradients that are efficient and correct by construction, differentiable simulations that can be dropped straight into an optimizer, and freedom from ever deriving a gradient by hand. The cost is that when training misbehaves, the mechanism is now hidden, and the failure is usually not in the autodiff but in the product of Jacobians it is faithfully computing. That is [[vanishing-gradients]].
