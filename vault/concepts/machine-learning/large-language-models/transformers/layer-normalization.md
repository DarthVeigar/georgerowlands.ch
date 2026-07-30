---
title: Layer normalization
type: concept
created: 2026-06-19
updated: 2026-07-27
tags: [training, architecture, transformer]
status: draft
sources: ["[[attention-2017]]", "[[gpt2-2019]]", "src:1153cfcdd0"]
---

# Layer normalization

**Layer normalization** computes statistics across the feature coordinates of one vector, standardizes that vector, and then applies a learned coordinatewise scale and shift. For $\mathbf{x}\in\mathbb{R}^{d}$ with mean $\mu$ and variance $\sigma^2$,

$$
\mathrm{LayerNorm}(\mathbf{x})
=
\boldsymbol{\gamma}\odot
\frac{\mathbf{x}-\mu}{\sqrt{\sigma^2+\varepsilon}}
+\boldsymbol{\beta},
$$

where $\boldsymbol{\gamma}$ and $\boldsymbol{\beta}$ are learned parameters, $\varepsilon>0$ prevents division by zero, and $\odot$ is the elementwise product. The standardized intermediate has zero mean and unit variance up to $\varepsilon$. The final output need not, because the learned scale and shift deliberately restore useful coordinate scales and offsets. Statistics come from the current vector, so the computation is independent of other batch examples and is identical at training and inference.

:::example Normalizing one token vector
Take $\mathbf{x}=(1,2,3)$, set $\boldsymbol{\gamma}=\mathbf{1}$ and $\boldsymbol{\beta}=\mathbf{0}$, and ignore the tiny $\varepsilon$ for the arithmetic. The mean and variance across the three features are

$$
\mu=2,
\qquad
\sigma^2=\frac{(1-2)^2+(2-2)^2+(3-2)^2}{3}=\frac{2}{3}.
$$

Therefore

$$
\mathrm{LayerNorm}(\mathbf{x})
=
\frac{(-1,0,1)}{\sqrt{2/3}}
\approx
(-1.225,0,1.225).
$$

The coordinates now have mean $0$ and variance $1$. A neighbouring token gets its own mean and variance, even if both tokens sit in the same sequence and batch.
:::

## Which axis is normalized

The word *layer* can hide the most important distinction. For a Transformer activation tensor $\mathsf{X}\in\mathbb{R}^{B\times T\times d}$, with batch size $B$, sequence length $T$, and feature width $d$, LayerNorm computes separate statistics for every token vector:

$$
\mu_{b,t}=\frac{1}{d}\sum_{j=1}^{d}X_{btj}, \qquad
\sigma_{b,t}^2=\frac{1}{d}\sum_{j=1}^{d}(X_{btj}-\mu_{b,t})^2.
$$

The normalized axes explain why LayerNorm and [batch normalization](https://arxiv.org/abs/1502.03167) behave differently:

| Property | Batch normalization | Layer normalization |
| --- | --- | --- |
| Statistics | One mean and variance per feature across examples, and often across spatial or token positions | One mean and variance across features for each token vector |
| Depends on other examples | Yes | No |
| Small or variable batches | Statistics become noisy | No special problem |
| Training vs inference | Uses batch statistics in training and running estimates at inference | Same computation in both modes |
| Natural sequence use | Awkward when lengths and batch composition vary | Independent at every token and time step |

BatchNorm asks whether feature $j$ is unusually large compared with feature $j$ in other examples. LayerNorm asks whether feature $j$ is unusually large compared with the other features of this token. `src:1153cfcdd0`, slide 67, motivates this contrast. The precise distinction is the normalized axis, not merely "the whole batch" versus "one input".

## What normalization helps

Normalization keeps activation scale controlled. Before the learned affine transformation, the normalized term is approximately invariant to a positive uniform rescaling of its input when $\varepsilon$ is negligible. In deep residual stacks this improves numerical behavior and often makes optimization steps more predictable.

The original BatchNorm paper explained its gains through reduced **internal covariate shift**, meaning changes in a layer's input distribution as earlier layers train. This remains useful historical intuition, but it is not a settled mechanism. [Santurkar et al. (2018)](https://papers.nips.cc/paper_files/paper/2018/hash/905056c1ac1dad141560467e0a99e1cf-Abstract.html) found that BatchNorm can help even without reducing that shift and connected its benefit to smoother, more predictable gradients. LayerNorm should therefore be understood through what it computes and the stability it produces, not through internal covariate shift as a complete proof.

## Post-norm and pre-norm

Where the normalization sits relative to the [[residual-connections]] matters for training stability.

- **Post-norm**, used in the original [[transformer]] ([[attention-2017]]), normalizes the residual sum: $\mathrm{LayerNorm}(\mathbf{x} + \mathrm{Sublayer}(\mathbf{x}))$.
- **Pre-norm** normalizes the input first and leaves the residual path clean: $\mathbf{x} + \mathrm{Sublayer}(\mathrm{LayerNorm}(\mathbf{x}))$.

:::note Pre-norm is common in modern LLMs
Pre-norm preserves an exact identity route through the residual stream and usually scales more reliably to deep stacks than post-norm. It does not remove the need for suitable initialization, learning rates, or warmup in every model.
:::

[[gpt2-2019]] moved layer normalization to the input of each subblock and added a final normalization after the last Transformer block. This is the standard pre-norm pattern: normalize the branch input, compute the update, add it to the untouched residual stream, and normalize once more before the output head.

## RMSNorm

**Root mean square normalization** (RMSNorm) keeps the per-vector rescaling but drops mean subtraction:

$$
\mathrm{RMSNorm}(\mathbf{x})
=\boldsymbol{\gamma}\odot
\frac{\mathbf{x}}{\sqrt{\frac{1}{d}\sum_{j=1}^{d}x_j^2+\varepsilon}}.
$$

It is independent of the batch for the same reason as LayerNorm, but it provides scale invariance without explicit recentering or a learned shift. [Zhang and Sennrich (2019)](https://arxiv.org/abs/1910.07467) introduced it as a simpler alternative. Many modern language models use RMSNorm while retaining the same pre-norm residual layout.
