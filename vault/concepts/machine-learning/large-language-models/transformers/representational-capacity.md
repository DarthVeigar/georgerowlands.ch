---
title: Representational capacity
type: concept
created: 2026-07-18
updated: 2026-07-18
tags: [theory, transformer, architecture]
status: draft
sources: ["[[attention-2017]]", "src:1153cfcdd0"]
---

# Representational capacity

**Representational capacity** asks which input-output functions an architecture can express with some choice of parameters. It is different from [[representation-learning]], which asks whether training discovers useful internal features, and from optimization, which asks whether a learning algorithm can find the needed parameters.

This distinction matters when comparing [[recurrent-neural-networks|recurrent networks]] with the [[transformer]] ([[attention-2017]]). A shorter dependency path can make a relation easier to learn without proving that every function is representable. A universal-approximation result can prove that parameters exist without showing that finite data or gradient descent will find them.

## Three questions that are easy to conflate

| Question | Example |
| --- | --- |
| Capacity | Can this fixed architecture implement the target sequence function? |
| Optimization | Can gradient-based training find parameters that implement it? |
| Generalization | Will the learned rule work at unseen lengths or on new input combinations? |

A model may succeed on one and fail on another. A recurrent network can have parameters that preserve one bit for thousands of steps, yet gradients may fail to assign credit across that path. A Transformer can fit a counting task within its training window, yet fail when tested at a longer length.

## RNN state vs Transformer token memory

An RNN maps the whole prefix into one fixed-width state $\mathbf{h}_t$. This gives constant-memory streaming inference, but every earlier detail must survive repeated compression into that one vector. In practical finite-precision computation, the state is an information bottleneck.

A Transformer retains one vector per token and lets each layer retrieve from all of them through [[attention]]. It does not force the whole prefix through one recurrent state, so a distant token remains directly addressable. The price is that memory grows with context length through activations and the [[kv-cache]], while full self-attention has quadratic training cost.

The phrase "a fixed-width state cannot store infinite information" is useful practical intuition, but it is not a complete mathematical theorem. Ideal real numbers have infinite precision, so theoretical recurrent constructions can hide unbounded information in a fixed number of coordinates. Such encodings are not robust to finite precision or small perturbations, which is why practical capacity questions must state the precision, width, depth, and input-length assumptions.

The source of sequence order is a separate architectural question. [[positional-encoding#why-recurrence-can-count-its-steps|Positional encoding]] derives the counting example in full: recurrence receives a clock from the number of state transitions, while attention needs an asymmetric signal in its inputs, mask, or score rule. This example illustrates architectural bias without claiming that either model family has unlimited capacity.

:::warning A short path is not unlimited capacity
Self-attention connects any two visible tokens in one layer, which improves access and gradient paths. The model still has finite width, finite depth, a finite number of heads, and a finite context window. Direct access removes one bottleneck. It does not remove every representational or extrapolation limit.
:::

ETH Zurich's Large Language Models course points forward to representational capacity because these distinctions need their own analysis. They provide the vocabulary for later results about formal-language recognition, counting, length generalization, and the effect of precision. [[rnn-expressiveness]] carries that analysis out for recurrent networks, where the same architecture is finite-state under fixed-point arithmetic and Turing complete with unbounded precision and time. [[transformer-expressiveness]] does the same for attention, where the answers depend on the choice of projection function and, more awkwardly, on which definition of model equivalence is being used.
