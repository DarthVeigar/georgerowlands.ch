---
title: Attention (scaled dot-product)
type: concept
created: 2026-06-19
updated: 2026-06-19
tags: [attention, transformer, architecture]
status: draft
sources: ["[[attention-2017]]"]
---

# Attention (scaled dot-product)

Attention lets a model build each output position as a weighted average of information from many input positions, where the weights are computed from the data itself. It replaces the fixed wiring of recurrence and convolution with a content-based lookup: every position asks a question and reads from every position that answers it well. The scaled dot-product form described here was introduced by the Transformer ([[attention-2017]]).

## Queries, keys, and values

An attention function maps a query and a set of key-value pairs to an output. The query, keys, values, and output are all vectors. The output is a weighted sum of the values, and the weight on each value comes from a compatibility function between the query and that value's key.

Pack the queries into a matrix $\mathbf{Q} \in \mathbb{R}^{n \times d_k}$, the keys into $\mathbf{K} \in \mathbb{R}^{m \times d_k}$, and the values into $\mathbf{V} \in \mathbb{R}^{m \times d_v}$, where $n$ is the number of queries, $m$ the number of key-value pairs, $d_k$ the key and query dimension, and $d_v$ the value dimension. Scaled dot-product attention is then

$$
\mathrm{Attention}(\mathbf{Q}, \mathbf{K}, \mathbf{V}) = \mathrm{softmax}\!\left(\frac{\mathbf{Q}\mathbf{K}^\top}{\sqrt{d_k}}\right)\mathbf{V}.
$$

The product $\mathbf{Q}\mathbf{K}^\top \in \mathbb{R}^{n \times m}$ holds a raw score for every query-key pair. The row-wise $\mathrm{softmax}$ turns each query's scores into a probability distribution over the values, and multiplying by $\mathbf{V}$ takes the corresponding weighted average.

![Scaled dot-product attention: matrix multiply of queries and keys, scale, optional mask, softmax, then matrix multiply with values.](../../assets/attention-2017/scaled-dot-product-attention.png)

## Why divide by the square root of the key dimension

Dot-product attention is faster and more memory-efficient than the additive attention of earlier work, since it reduces to highly optimized matrix multiplication. But without scaling it degrades as $d_k$ grows.

Large $d_k$ makes the scores large in magnitude, which pushes $\mathrm{softmax}$ into regions where its gradient is almost zero. Dividing by $\sqrt{d_k}$ rescales the scores back to unit variance and keeps gradients healthy.

:::proof Why the scores grow with the key dimension
Take the entries of a query $\mathbf{q}$ and key $\mathbf{k}$ as independent with mean $0$ and variance $1$. The dot product is a sum of $d_k$ independent products, so

$$
\mathrm{Var}\big(\mathbf{q}^\top \mathbf{k}\big) = \sum_{i=1}^{d_k} \mathrm{Var}(q_i k_i) = d_k.
$$

Its standard deviation is $\sqrt{d_k}$, which is exactly the factor the scaling divides out.
:::

## Self-attention and cross-attention

When the queries, keys, and values all come from the same sequence, the layer is doing self-attention: each position attends to every other position in the same sequence to build a context-aware representation of itself. When the queries come from one sequence and the keys and values from another, the layer is doing cross-attention, for example a decoder position reading over an encoder's output.

Self-attention connects any two positions with a constant number of sequential operations, independent of their distance. A recurrent layer needs $O(n)$ steps to do the same. The price is an $O(n^2 \cdot d)$ cost per layer, which is favorable when the sequence length $n$ is smaller than the representation dimension $d$.

## Causal masking

To use attention in an autoregressive model, position $i$ must not see positions after it. A causal mask enforces this by setting the pre-softmax score for every disallowed query-key pair to $-\infty$, so $\mathrm{softmax}$ assigns it zero weight. This is how the decoder self-attention and decoder-only models such as [[gpt2-2019]] preserve the left-to-right structure of [[language-modeling]].

A single attention layer averages information, which can blur distinct signals. [[multi-head-attention]] runs several attention functions in parallel to recover detail, and the full layout of attention sub-layers is described in [[transformer]].
