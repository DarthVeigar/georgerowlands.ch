---
title: KV cache
type: concept
created: 2026-07-03
updated: 2026-07-03
tags: [transformer, attention]
status: draft
sources: ["src:68f199f12a"]
---

# KV cache

A [[transformer]] generates text one token at a time, and each new token attends over everything before it. Done naively, every generation step reruns [[attention]] over the whole growing prefix, recomputing the same keys and values again and again. The **KV cache** removes that redundancy: keys and values are computed once per token, stored, and reused for the rest of the generation. It is the optimization that makes interactive generation with large models feasible, and its memory footprint is a first-order constraint on serving them.

## Why the recomputation is redundant

Under causal masking, the representation of a past token never changes when new tokens arrive: position $i$ only ever attends to positions $1, \ldots, i$, so appending token $t+1$ leaves every earlier layer input, and hence every earlier key $\mathbf{k}_i$ and value $\mathbf{v}_i$, exactly as it was. Recomputing them at each step produces identical numbers.

To see what ignoring this costs, count the work in one naive generation step. Producing token $t$ means a forward pass over the $t$-token prefix $\mathbf{X} \in \mathbb{R}^{t \times d}$, where $d$ is the model width. Per layer, that pass does two kinds of work:

1. **Projections.** $\mathbf{Q} = \mathbf{X}\mathbf{W}_Q$, $\mathbf{K} = \mathbf{X}\mathbf{W}_K$, and $\mathbf{V} = \mathbf{X}\mathbf{W}_V$ each multiply a $t \times d$ matrix by $d \times d$ weights, costing $O(t d^2)$.

2. **Attention.** The score matrix $\mathbf{Q}\mathbf{K}^\top \in \mathbb{R}^{t \times t}$ takes $t^2$ dot products of length $d$, and the weighted sum of values costs the same again, together $O(t^2 d)$.

One step therefore costs $O(td^2 + t^2 d)$ per layer. Generating $n$ tokens repeats this for $t = 1, 2, \ldots, n$, so the per-step costs accumulate as $\sum_t t$ and $\sum_t t^2$, whose closed forms are

$$
\sum_{t=1}^{n} t = \frac{n(n+1)}{2} \approx \frac{n^2}{2}, \qquad
\sum_{t=1}^{n} t^2 = \frac{n(n+1)(2n+1)}{6} \approx \frac{n^3}{3}.
$$

Substituting them turns the total into

$$
\sum_{t=1}^{n} O\big(t d^2 + t^2 d\big) = O\Big(\underbrace{n^2 d^2}_{\text{projections}} + \underbrace{n^3 d}_{\text{attention}}\Big)
$$

per layer. This is one order of $n$ worse than a single training pass over the same $n$ tokens ($O(nd^2 + n^2d)$), purely from recomputation: token 1's key and value are recomputed at every one of the $n$ steps, token 2's at $n-1$ of them, and so on, even though none of them ever change.

## Caching keys and values

Each layer (and each head, see [[multi-head-attention]]) keeps two growing matrices, the cache. After step $t$ they hold the keys $\mathbf{k}_1, \ldots, \mathbf{k}_t$ and values $\mathbf{v}_1, \ldots, \mathbf{v}_t$ as rows. Step $t+1$ then only needs to:

1. Compute the query, key, and value of the new token alone: $\mathbf{q}_{t+1}$, $\mathbf{k}_{t+1}$, $\mathbf{v}_{t+1}$.
2. Append $\mathbf{k}_{t+1}$ and $\mathbf{v}_{t+1}$ to the cache.
3. Attend with a single row. The scores $\mathbf{q}_{t+1}\mathbf{K}_{1:t+1}^\top$ form one $1 \times (t+1)$ row, which is softmaxed and used to take the weighted sum of the cached values.

No query cache is needed: past queries served their step and are never used again.

![Generating the next token after "Machine learning is fun": only the new token's query, key, and value are computed, while the keys and values of the earlier tokens are identical to the previous step and come out of the cache.|620](../../../assets/kv-cache/kv-cache.svg)

Counting the same two kinds of work again shows where the savings land. The projections now run on a single token, a $1 \times d$ vector times $d \times d$ weights, costing $O(d^2)$. The attention is one query row against $t$ cached keys and then $t$ cached values, costing $O(td)$. Summing over the generation with the same $\sum_t t \approx n^2/2$:

$$
\sum_{t=1}^{n} O\big(d^2 + t d\big) = O\Big(\underbrace{n d^2}_{\text{projections}} + \underbrace{n^2 d}_{\text{attention}}\Big)
$$

per layer, exactly the cost of one parallel forward pass over the finished sequence. Term by term against the uncached total, the projection work falls from $n^2 d^2$ to $n d^2$ and the attention work from $n^3 d$ to $n^2 d$, a factor of $n$ on both. For modern models generating hundreds of tokens this is a speedup of one to two orders of magnitude. In an encoder-decoder model the encoder output plays the same trick for cross-attention: it is computed once and reused at every decoder step.

## The memory bill

The speed is bought with memory. Per layer the cache holds $2nd$ values: $nd$ for keys and $nd$ for values. Splitting the width across $h$ heads does not change this total, since each head stores its own $d/h$ dimensions. For $L$ layers in 16-bit precision (2 bytes per value) the cache occupies

$$
2 L n d \times 2\ \text{bytes} = 4 L n d\ \text{bytes}
$$

per sequence, and every concurrently served sequence carries its own.

:::example From megabytes to gigabytes
A small translation model with $L = 6$ decoder layers, $d = 768$, generating $n = 512$ tokens needs $4 \times 6 \times 512 \times 768 \approx 9$ MB per sequence, or about 288 MB for a batch of 32: trivial. A GPT-3-scale model with $L = 96$, $d = 12288$, and a $n = 2048$-token context needs about 9 GB per sequence, so even a small batch competes with the weights for GPU memory.
:::

Like the attention matrices during training, the cache must live in GPU memory, so serving systems juggle per-request caches, batch requests of similar length, and treat cache memory as the scarce resource that bounds concurrency. The per-token state that the cache stores is also what a decoding strategy multiplies: [[beam-search]] with beam width $k$ keeps $k$ caches alive at once. Generation itself is plain autoregressive [[language-modeling]]. The cache changes none of the outputs, only the cost of producing them.
