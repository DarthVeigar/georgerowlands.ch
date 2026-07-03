---
title: Layer normalization
type: concept
created: 2026-06-19
updated: 2026-06-19
tags: [training, architecture, transformer]
status: draft
sources: ["[[attention-2017]]", "[[gpt2-2019]]"]
---

# Layer normalization

Layer normalization stabilizes training by standardizing each feature vector to zero mean and unit variance, computed across the features of a single example rather than across a batch. For an input $\mathbf{x} \in \mathbb{R}^{d}$ with per-vector mean $\mu$ and standard deviation $\sigma$,

$$
\mathrm{LayerNorm}(\mathbf{x}) = \boldsymbol{\gamma} \odot \frac{\mathbf{x} - \mu}{\sigma} + \boldsymbol{\beta},
$$

where $\boldsymbol{\gamma}$ and $\boldsymbol{\beta}$ are learned scale and shift parameters and $\odot$ is the elementwise product. Because the statistics come from one vector, the layer behaves identically at training and inference and does not depend on batch size, which makes it a natural fit for sequence models.

## Post-norm and pre-norm

Where the normalization sits relative to the [[residual-connections]] matters for training stability.

- **Post-norm**, used in the original [[transformer]] ([[attention-2017]]), normalizes the residual sum: $\mathrm{LayerNorm}(\mathbf{x} + \mathrm{Sublayer}(\mathbf{x}))$.
- **Pre-norm** normalizes the input first and leaves the residual path clean: $\mathbf{x} + \mathrm{Sublayer}(\mathrm{LayerNorm}(\mathbf{x}))$.

:::note Pre-norm is the modern default
Almost every large model since [[gpt2-2019]] uses pre-norm. The clean identity path keeps gradients stable as the stack deepens, which is what lets very deep models train without the careful learning-rate warmup that post-norm needs.
:::

Pre-norm keeps an unnormalized identity path from input to output, which yields better-behaved gradients in deep stacks. [[gpt2-2019]] moved layer normalization to the input of each sub-block and added one more after the final self-attention block, a pre-norm design that helped train its deeper models. This is one of the few architectural changes that separate GPT-2 from the original Transformer decoder.
