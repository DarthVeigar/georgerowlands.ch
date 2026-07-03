---
title: Positional encoding
type: concept
created: 2026-06-19
updated: 2026-06-19
tags: [transformer, attention, architecture]
status: draft
sources: ["[[attention-2017]]"]
---

# Positional encoding

[[attention]] treats its input as a set: permuting the positions permutes the output identically, so on its own the layer has no notion of order. A [[transformer]] therefore injects order explicitly by adding a positional encoding to each token embedding before the first layer ([[attention-2017]]).

## Sinusoidal encoding

The original Transformer uses fixed sine and cosine functions of different frequencies. For position $pos$ and embedding dimension index $i$, the encoding $PE \in \mathbb{R}^{d_{\text{model}}}$ is

$$
PE_{(pos,\, 2i)} = \sin\!\left(\frac{pos}{10000^{2i/d_{\text{model}}}}\right), \qquad
PE_{(pos,\, 2i+1)} = \cos\!\left(\frac{pos}{10000^{2i/d_{\text{model}}}}\right).
$$

Each dimension is a sinusoid. Their wavelengths form a geometric progression from $2\pi$ up to about $10000 \cdot 2\pi$, so low dimensions oscillate quickly and high dimensions slowly. Because the encoding has the same width $d_{\text{model}}$ as the embedding, the two simply add.

The design goal is relative position: for any fixed offset $k$, $PE_{pos+k}$ is a linear function of $PE_{pos}$, so the model can learn to attend by relative shifts. Fixed sinusoids may also extrapolate to sequences longer than those seen in training, since they are defined for any position.

## Learned alternatives

Position can instead be a learned embedding, one trainable vector per index. The original Transformer found learned and sinusoidal encodings produced nearly identical quality, and chose sinusoids for the possible extrapolation benefit. Many later models, including [[gpt2-2019]], use learned positional embeddings.

:::warning Learned positions cap the context length
A model with a learned positional embedding has a trained vector only for each index it saw, so it cannot process a sequence longer than that maximum. Sinusoids are defined for every position, so they can in principle extrapolate past the training length.
:::

This is one of the components added on top of [[transformer]]'s attention and feed-forward sub-layers to make a working sequence model.
