---
title: KV cache
type: concept
created: 2026-07-03
updated: 2026-07-18
tags: [transformer, attention]
status: draft
sources: ["src:68f199f12a", "src:1153cfcdd0"]
---

# KV cache

A [[transformer]] generates text one token at a time, and each new token attends over everything before it. Done naively, every generation step reruns [[attention]] over the whole growing prefix, recomputing the same keys and values again and again. The **KV cache** removes that redundancy: keys and values are computed once per token, stored, and reused for the rest of the generation. It is the standard optimization that prevents autoregressive generation from repeatedly projecting the entire prefix, and its memory footprint is a first-order constraint on serving large models.

## Prefill and decode

Inference begins with a known prompt and then extends it. These stages use the same model but have different dependency and hardware profiles.

During **prefill**, all prompt positions are known. The model evaluates them together under a [[attention#causal-and-padding-masks|causal mask]], computes the key and value of every prompt token at every layer, and writes them into the cache. Matrix operations span many token rows, so the stage exposes substantial parallel work. Prompt length primarily controls the time until the first generated token.

During **decode**, only one new position is available. The model computes that token's query, key, and value at each layer. Its query reads all cached keys and values, then its new key and value are appended for the next step. The sampled token becomes the next step's input, which creates an unavoidable dependency between decode steps.

![Prefill evaluates all known prompt positions together and initializes the cache. Decode evaluates one new token, appends its key and value, and repeats. Each decode step waits for the token sampled by the one before it.|760](../../../../assets/kv-cache/prefill-decode.svg)

Prefill is often limited by arithmetic throughput because it performs large matrix multiplications. Decode is often limited by memory bandwidth because each step reads the model weights and a growing cache to produce one token. Serving systems therefore report them separately as **time to first token** for prompt processing and **time per output token** for steady decoding. `src:1153cfcdd0`, slides 55 through 59, provides the visual sequence behind this split.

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

![Generating the next token after "Machine learning is fun": only the new token's query, key, and value are computed, while the keys and values of the earlier tokens are identical to the previous step and come out of the cache.|620](../../../../assets/kv-cache/kv-cache.svg)

Counting the same two kinds of work again shows where the savings land. The projections now run on a single token, a $1 \times d$ vector times $d \times d$ weights, costing $O(d^2)$. The attention is one query row against $t$ cached keys and then $t$ cached values, costing $O(td)$. Summing over the generation with the same $\sum_t t \approx n^2/2$:

$$
\sum_{t=1}^{n} O\big(d^2 + t d\big) = O\Big(\underbrace{n d^2}_{\text{projections}} + \underbrace{n^2 d}_{\text{attention}}\Big)
$$

per layer, the same asymptotic arithmetic as one parallel forward pass over the finished sequence. Term by term against the uncached total, the projection work falls from $n^2 d^2$ to $n d^2$ and the attention work from $n^3 d$ to $n^2 d$, a factor of $n$ on both in this simplified count. Realized latency savings depend on prompt length, kernels, batching, and hardware. In an encoder-decoder model the encoder output plays the same trick for cross-attention: it is computed once and reused at every decoder step.

## The memory bill

The speed is bought with memory. Let $d_{\text{kv}}$ be the total key width stored across all key-value heads in one layer, and let $n$ be the total cached context length. The cache holds one key and one value per position, so $L$ layers using $s$ bytes per scalar require

$$
M_{\text{KV}}
=
2Lnd_{\text{kv}}s
\quad\text{bytes per sequence}.
$$

For standard multi-head attention, the head widths add to $d_{\text{kv}}=d_{\text{model}}$. With 16-bit values, this reduces to $4Lnd_{\text{model}}$ bytes. Multi-query and grouped-query attention use fewer key-value heads, so their $d_{\text{kv}}$ and cache memory can be smaller even when the query width remains $d_{\text{model}}$.

:::example From megabytes to gigabytes
Under standard multi-head attention with $d_{\text{kv}}=d_{\text{model}}$, a small translation model with $L=6$, $d_{\text{model}}=768$, and $n=512$ cached tokens needs $4\times6\times512\times768\approx9$ MB per sequence, or about 288 MB for a batch of 32. A GPT-3-scale model with $L=96$, $d_{\text{model}}=12288$, and an $n=2048$-token context needs about 9 GB per sequence, so even a small batch competes with the weights for GPU memory.
:::

The cache is usually kept in accelerator memory for fast access. Serving systems therefore juggle per-request caches, batch requests of similar length, and often treat cache memory as the resource that bounds concurrency. Branching decoders also multiply per-token state: [[beam-search]] with beam width $k$ maintains cache state for $k$ active continuations, although implementations can share their common prefix. Generation itself is plain autoregressive [[language-modeling]]. The cache changes none of the outputs, only the cost of producing them.
