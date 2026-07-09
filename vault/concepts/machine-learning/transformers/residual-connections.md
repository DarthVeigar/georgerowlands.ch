---
title: Residual connections
type: concept
created: 2026-06-19
updated: 2026-06-19
tags: [architecture, training, transformer]
status: draft
sources: ["[[attention-2017]]", "src:ac3682e5b7"]
---

# Residual connections

A residual connection adds a sub-layer's input back to its output, so the layer only has to learn a change to its input rather than a full transformation. If $\mathrm{Sublayer}(\mathbf{x})$ is the function a layer computes, the residual form is

$$
\mathbf{y} = \mathbf{x} + \mathrm{Sublayer}(\mathbf{x}).
$$

## Why it helps

The addition gives gradients a direct path back through the network. During backpropagation the derivative of $\mathbf{y}$ with respect to $\mathbf{x}$ includes an identity term, so the signal does not have to survive multiplication by every layer's weights to reach the early layers. This is what makes very deep stacks trainable, and it lets the network fall back to an identity mapping when a layer is not useful.

## In the Transformer

Every sub-layer in a [[transformer]] ([[attention-2017]]) is wrapped in a residual connection followed by [[layer-normalization]]:

$$
\mathrm{output} = \mathrm{LayerNorm}(\mathbf{x} + \mathrm{Sublayer}(\mathbf{x})).
$$

![Each sub-layer in an encoder is wrapped by a residual connection and a layer-normalization step.|440](../../../assets/residual-connections/residual-layernorm.png)

For the additions to be defined, every sub-layer and embedding emits vectors of the same width $d_{\text{model}}$. The unbroken residual path running the full height of the stack is also where the model accumulates information; deep [[language-modeling]] models such as [[gpt2-2019]] rescale the residual contributions at initialization to keep that growing sum stable as depth increases.
