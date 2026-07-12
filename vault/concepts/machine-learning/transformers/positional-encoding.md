---
title: Positional encoding
type: concept
created: 2026-06-19
updated: 2026-07-11
tags: [transformer, attention, architecture]
status: draft
sources: ["[[attention-2017]]", "src:68f199f12a", "src:ac3682e5b7"]
---

# Positional encoding

[[attention]] treats its input as a set: permuting the positions permutes the output identically, so on its own the layer has no notion of order. That is fatal for language, where "Alice helped Bob" and "Bob helped Alice" contain the same tokens. A [[transformer]] therefore injects order explicitly by combining a **positional encoding**, a vector that encodes "this is position $pos$", with each token embedding before the first layer ([[attention-2017]]).

## Combining position with content

How should the position vector enter the token representation? Three candidates come to mind:

- **Concatenate** $[\mathbf{e}; \mathbf{p}]$. Content and position stay in separate coordinates and cannot interfere, but the width grows from $d_{\text{model}}$ to $d_{\text{model}} + d_{\text{pos}}$, and every downstream weight matrix grows with it.
- **Mix with a learned network**, feeding $[\mathbf{e}; \mathbf{p}]$ through an MLP. Maximally flexible, but adds parameters and latency at every position for a job the first attention layer can already do.
- **Add** $\mathbf{e} + \mathbf{p}$. Free: same width, no new parameters. This is what the Transformer does.

Addition looks like it should scramble the embedding, but two observations defuse that. First, concatenation followed by any linear layer is already a sum: splitting the weight matrix as $\mathbf{W} = [\mathbf{W}_e; \mathbf{W}_p]$ gives $\mathbf{W}[\mathbf{e}; \mathbf{p}] = \mathbf{W}_e\mathbf{e} + \mathbf{W}_p\mathbf{p}$, so the first projection of a concatenated input adds projected content to projected position anyway. Addition just performs that sum up front. Second, the token embeddings are learned jointly with everything else, so the model can keep content and position in approximately separate subspaces of the same $d_{\text{model}}$ dimensions and let each attention head read out the mixture it needs. A head can learn, say, to seek earlier positions (the positional part of the keys) whose features look like a subject (the semantic part). No position is emphasized over another, since the encodings have similar magnitude everywhere.

![The Transformer adds a positional-encoding vector to each token embedding before the first layer: same width, no new parameters, so every token carries both its content and its position.|560](../../../assets/positional-encoding/position-plus-embedding.png)

## From binary counting to sinusoids

The sinusoidal form looks arbitrary until you derive it from the most naive position code: the position's binary representation. Write positions $0, 1, 2, \ldots$ as bits and look at how each bit behaves as the position counts up. Bit 0 flips every step. Bit 1 flips every 2 steps, bit 2 every 4, bit $k$ every $2^k$ steps. Binary counting is a bank of square waves whose frequencies fall off geometrically: fast waves distinguish neighbors, slow waves give the coarse location.

![Counting in binary is a bank of square waves with geometrically spaced frequencies, and the sinusoidal encoding is its smooth counterpart.|640](../../../assets/positional-encoding/binary-to-sinusoids.png)

Raw bits make a poor input vector, though. The code jumps discretely, and it ignores distance: positions 7 ($0111$) and 8 ($1000$) differ in every bit while 7 and 15 differ in one, so nearest neighbors can get the most distant codes. The fix keeps the multi-frequency idea and swaps each square wave for a sinusoid at a comparable frequency. Sinusoids are continuous, stay in $[-1, 1]$, give nearby positions nearby encodings, and are defined for any position, not just those that fit in the bit budget.

One sinusoid per frequency is not quite enough: within a cycle, $\sin$ alone maps two different positions to the same value. The encoding therefore stores each frequency as a $(\sin, \cos)$ pair, a point on the unit circle, which pins down the position within the cycle unambiguously.

## Sinusoidal encoding

The original Transformer uses fixed sine and cosine functions of different frequencies. For position $pos$ and embedding dimension index $i$, the encoding $PE \in \mathbb{R}^{d_{\text{model}}}$ is

$$
PE_{(pos,\, 2i)} = \sin\!\left(\frac{pos}{10000^{2i/d_{\text{model}}}}\right), \qquad
PE_{(pos,\, 2i+1)} = \cos\!\left(\frac{pos}{10000^{2i/d_{\text{model}}}}\right).
$$

Each dimension is a sinusoid. Their wavelengths form a geometric progression from $2\pi$ up to about $10000 \cdot 2\pi$, so low dimensions oscillate quickly and high dimensions slowly, exactly like the bits above. Because the encoding has the same width $d_{\text{model}}$ as the embedding, the two simply add.

Computing it makes the structure concrete:

```notebook positional-encoding/explore.ipynb
cells: pe-function, pe-worked
```

Reading the worked example row by row: position 0 encodes as alternating $(0, 1)$ pairs (every sine starts at 0, every cosine at 1), the fast pair $(d_0, d_1)$ changes visibly from token to token, and the slow pairs $(d_4, \ldots, d_7)$ barely move over five positions. They would distinguish position 5 from position 50. Over a longer stretch the frequency bank is unmistakable:

```notebook positional-encoding/explore.ipynb
cells: pe-heatmap
```

The design goal is relative position: for any fixed offset $k$, $PE_{pos+k}$ is a linear function of $PE_{pos}$, so the model can learn to attend by relative shifts (attend three positions back, or five ahead) with a single learned linear map. Fixed sinusoids may also extrapolate to sequences longer than those seen in training, since they are defined for any position.

## Learned alternatives

Position can instead be a learned embedding, one trainable vector per index. The original Transformer found learned and sinusoidal encodings produced nearly identical quality, and chose sinusoids for the possible extrapolation benefit. Many later models, including [[gpt2-2019]], use learned positional embeddings.

:::warning Learned positions cap the context length
A model with a learned positional embedding has a trained vector only for each index it saw, so it cannot process a sequence longer than that maximum. Sinusoids are defined for every position, so they can in principle extrapolate past the training length.
:::

## Absolute vs relative position

Sinusoidal encodings and learned position tables are both **absolute**: each index gets its own vector, injected once at the input, and the model must infer offsets from it. But what attention usually needs is **relative** position ("the subject is three tokens back"), and the absolute design only serves that indirectly, through the linear-shift property noted above. Relative schemes encode the offset itself, for example by adding a learned bias to the attention score of each query-key pair as a function of their distance $i - j$, so that "three tokens back" no longer has to be reconstructed from two absolute codes. Many later models moved to relative schemes, but the absolute sinusoidal form remains the cleanest place to understand what positional information is and how a model can use it.

Positional encoding is one of the components added on top of [[transformer]]'s attention and feed-forward sub-layers to make a working sequence model.
