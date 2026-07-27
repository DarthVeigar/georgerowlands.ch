---
title: Multi-head attention
type: concept
created: 2026-06-19
updated: 2026-07-18
tags: [attention, transformer, architecture]
status: draft
sources: ["[[attention-2017]]", "src:198ae4c724", "src:ac3682e5b7", "src:1153cfcdd0"]
---

# Multi-head attention

A single [[attention]] head produces one normalized routing distribution for each query. If a token needs several relationships at once, one distribution must blend them into one value mixture. In "Alice tried golf and tennis and she liked them", useful relationships include subject to verb, verb to objects, and pronouns to antecedents. **Multi-head attention** ([[attention-2017]]) gives several heads independent projections and independent softmax distributions. Each head retrieves its own mixture of values, after which the layer combines their results.

## Parallel projections

Let $\mathbf{H}_Q\in\mathbb{R}^{n_q\times d_{\text{model}}}$ contain the model-width query-side inputs. Let $\mathbf{H}_K,\mathbf{H}_V\in\mathbb{R}^{n_k\times d_{\text{model}}}$ contain the key-side and value-side inputs. In self-attention all three are the same hidden-state matrix. In cross-attention, $\mathbf{H}_Q$ comes from the decoder while $\mathbf{H}_K$ and $\mathbf{H}_V$ come from the encoder.

Head $i$ applies its own query, key, and value projections, then runs the ordinary attention operation:

$$
\mathrm{head}_i
=
\mathrm{Attention}\!\left(
\mathbf{H}_Q\mathbf{W}_i^Q,\,
\mathbf{H}_K\mathbf{W}_i^K,\,
\mathbf{H}_V\mathbf{W}_i^V
\right).
$$

For $h$ heads, the full layer concatenates those outputs and applies one learned output projection:

$$
\mathrm{MultiHead}(\mathbf{H}_Q,\mathbf{H}_K,\mathbf{H}_V)
=
\mathrm{Concat}(\mathrm{head}_1,\ldots,\mathrm{head}_h)\mathbf{W}^O.
$$

The per-head projection matrices have shapes $\mathbf{W}_i^Q,\mathbf{W}_i^K\in\mathbb{R}^{d_{\text{model}}\times d_k}$ and $\mathbf{W}_i^V\in\mathbb{R}^{d_{\text{model}}\times d_v}$. The output projection has shape $\mathbf{W}^O\in\mathbb{R}^{h d_v\times d_{\text{model}}}$.

![Each head owns a separate set of query, key, and value projection matrices, giving it an independent view of the same input.|520](../../../../assets/multi-head-attention/heads-qkv.png)

![Multi-head attention projects queries, keys, and values for each head, runs scaled dot-product attention in parallel, concatenates the results, and applies an output projection.](../../../../assets/attention-2017/multi-head-attention.png)

## Combining the heads

Each head returns $\mathbf{Z}_i\in\mathbb{R}^{n_q\times d_v}$. Concatenation lays these matrices side by side:

$$
\mathbf{Z}_{\text{cat}}
=
\mathrm{Concat}(\mathbf{Z}_1,\ldots,\mathbf{Z}_h)
\in\mathbb{R}^{n_q\times h d_v}.
$$

The original Transformer chooses $h d_v=d_{\text{model}}$, but equality is not required. In either case, multiplying by $\mathbf{W}^O$ returns one $d_{\text{model}}$-wide vector per query position.

![The head outputs are concatenated into one wide matrix, then multiplied by the output projection to mix them back into one model-width vector per position.](../../../../assets/multi-head-attention/head-combination.svg)

Concatenation alone would leave each head confined to its own coordinate block. The output projection lets every output feature combine information from every head. The heads therefore provide separate retrieval channels, while $\mathbf{W}^O$ learns how to mix those channels into the residual stream.

## Cost under a fixed total width

The common setting chooses $d_k=d_v=d_{\text{model}}/h$. Under that choice, splitting one model-width attention operation into $h$ heads preserves the leading arithmetic. Each head spends $O(n_q n_k d_{\text{model}}/h)$ on its score and weighted-value products, so all heads together spend $O(n_q n_k d_{\text{model}})$.

Ignoring biases, the parameter count is also unchanged under this width split. The $h$ query matrices together contain $d_{\text{model}}^2$ parameters, as do the key and value matrices. The output projection contributes one more $d_{\text{model}}^2$, for a total of

$$
4d_{\text{model}}^2.
$$

This is an arithmetic and parameter-count comparison, not a guarantee of identical latency. Head count changes tensor shapes, softmax overhead, memory access, and how efficiently a particular kernel uses the hardware. Multi-head attention gets several routing distributions without multiplying the leading dense-attention cost by $h$, but the fastest head count remains implementation-dependent.

## What separate heads buy

Separate softmax distributions let one position retrieve several patterns without forcing them into one compromise distribution. What a single head can and cannot be made to do is easiest to see by building one by hand, which [[induction-heads]] does.  Some trained heads show recognizable behavior such as attending to nearby tokens, syntactic dependents, delimiters, or antecedents. Other heads are diffuse or redundant. A head is therefore a learned retrieval channel, not a guaranteed human-readable linguistic module, and its attention weights alone do not establish a causal explanation of the model's prediction.

![Different heads can route the token "it" toward different context positions at the same time.|360](../../../../assets/multi-head-attention/heads-viz.png)

A [[transformer]] uses multi-head attention for encoder self-attention, causal decoder self-attention, and encoder-decoder cross-attention. Decoder-only models such as [[gpt2-2019]] use its causal self-attention form throughout. The underlying retrieval, score functions, and visibility masks remain those defined on [[attention]]. Slides 52 and 53 of `src:1153cfcdd0` compare the score functions used by the heads.
