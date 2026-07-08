---
title: Multi-head attention
type: concept
created: 2026-06-19
updated: 2026-07-03
tags: [attention, transformer, architecture]
status: draft
sources: ["[[attention-2017]]", "src:198ae4c724"]
---

# Multi-head attention

A single [[attention]] layer mixes information by averaging over positions, and that averaging can wash out distinct relationships. The problem is that a sentence carries several kinds of relationships at the same time. In "Alice tried golf and tennis and she liked them", the token "tried" relates to "Alice" as its subject and to "golf" and "tennis" as its objects, while "them" refers back to "golf and tennis" and "she" back to "Alice". One attention distribution per token would have to average syntax, semantics, and coreference into a single set of weights, diluting each signal. **Multi-head attention** ([[attention-2017]]) runs several attention functions in parallel, so that one head is free to learn the subject-verb relation while another resolves the pronouns, and then combines their outputs.

## Parallel projections

Instead of attending once in the full model dimension $d_{\text{model}}$, the layer linearly projects the queries, keys, and values $h$ times with separate learned matrices, into smaller dimensions $d_k$ and $d_v$. It applies attention to each projected version in parallel, yielding $h$ output vectors of dimension $d_v$. These are concatenated and projected once more:

$$
\mathrm{MultiHead}(\mathbf{Q}, \mathbf{K}, \mathbf{V}) = \mathrm{Concat}(\mathrm{head}_1, \dots, \mathrm{head}_h)\,\mathbf{W}^O,
$$

$$
\text{where}\quad \mathrm{head}_i = \mathrm{Attention}(\mathbf{Q}\mathbf{W}^Q_i,\ \mathbf{K}\mathbf{W}^K_i,\ \mathbf{V}\mathbf{W}^V_i).
$$

The projection matrices are $\mathbf{W}^Q_i \in \mathbb{R}^{d_{\text{model}} \times d_k}$, $\mathbf{W}^K_i \in \mathbb{R}^{d_{\text{model}} \times d_k}$, $\mathbf{W}^V_i \in \mathbb{R}^{d_{\text{model}} \times d_v}$, and the output projection is $\mathbf{W}^O \in \mathbb{R}^{h d_v \times d_{\text{model}}}$.

![Multi-head attention: queries, keys, and values are linearly projected $h$ times, each fed through scaled dot-product attention in parallel, then concatenated and projected.](../../../assets/attention-2017/multi-head-attention.png)

## Why several heads cost no more

Each head works in a reduced dimension. The original Transformer uses $h = 8$ heads with $d_k = d_v = d_{\text{model}} / h = 64$. Because the per-head dimension shrinks in proportion to the number of heads, the total arithmetic is the same as a single attention layer at full dimension: each head's score matrix costs $O(n^2 \cdot d_{\text{model}}/h)$ for sequence length $n$, so all $h$ heads together cost $O(n^2 \cdot d_{\text{model}})$, the single-head figure.

That accounts for the operations. In wall-clock time the picture is at least as good, because the heads are completely independent until the final concatenation: nothing in head 2 waits on head 1. On a GPU all $h$ heads are computed as one batched matrix multiplication, so the latency of the layer matches a single full-width attention, and when a lone full-width head would be too large to keep the hardware busy efficiently, splitting it across parallel smaller heads can even finish sooner. The model gets several distinct "views" of the sequence without paying for them in time.

The parameter count is equally indifferent to the number of heads. With $d_k = d_v = d_{\text{model}}/h$, the per-head projection matrices stack into three combined $d_{\text{model}} \times d_{\text{model}}$ maps (one each for queries, keys, and values), and the output projection $\mathbf{W}^O$ is a fourth. A multi-head attention block therefore holds

$$
4\,d_{\text{model}}^2
$$

learnable parameters regardless of $h$ and of the sequence length. Choosing $h$ decides only how the computation is partitioned, not how large the layer is.

## What the heads learn

Multi-head attention lets the model jointly attend to information from different representation subspaces at different positions. Inspection of trained models confirms the specialization the intro promised: some heads track syntactic relations, some attend to the previous or next token, and some resolve references across a sentence.

![Each head runs its own attention with its own projections, producing a different attention pattern over the same sequence.|520](../../../assets/multi-head-attention/head-patterns.webp)

Two further effects help. Training attention projections is a non-convex problem, so different random initializations find different patterns. Running several heads raises the odds that some find useful ones, and the output projection learns how to weight them. And the combination behaves like a small ensemble: confining each head to a $d_{\text{model}}/h$-dimensional subspace regularizes it, while errors of one head can be compensated by the others.

This is the attention variant used everywhere in [[transformer]]: encoder self-attention, decoder masked self-attention, and encoder-decoder cross-attention. Decoder-only models such as [[gpt2-2019]] use the masked form throughout. See [[attention]] for the scaled dot-product function each head computes.
