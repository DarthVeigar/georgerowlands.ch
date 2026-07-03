---
title: Transformer
type: concept
created: 2026-06-19
updated: 2026-06-19
tags: [transformer, architecture, attention]
status: draft
sources: ["[[attention-2017]]", "[[gpt2-2019]]"]
---

# Transformer

The Transformer ([[attention-2017]]) is a sequence model built entirely from [[attention]] and position-wise feed-forward layers, with no recurrence and no convolution. Dropping recurrence removes the sequential dependency that forced earlier models to process one position at a time, so a Transformer processes a whole sequence in parallel and connects any two positions in a constant number of steps.

![The Transformer: a stack of encoder layers (left) and decoder layers (right), each built from multi-head attention and feed-forward sub-layers with residual connections and layer normalization.](../../assets/attention-2017/transformer-architecture.png)

## Encoder and decoder stacks

The original Transformer keeps the encoder-decoder shape of sequence-to-sequence models. The encoder maps an input sequence to a sequence of continuous representations; the decoder generates the output one token at a time, consuming its own previous outputs (it is autoregressive, see [[language-modeling]]).

Both halves are stacks of $N = 6$ identical layers.

- Each **encoder** layer has two sub-layers: [[multi-head-attention]] self-attention, then a position-wise feed-forward network.
- Each **decoder** layer adds a third sub-layer: cross-attention over the encoder output. Its self-attention is masked so position $i$ can only attend to positions up to $i$, preserving the autoregressive property.

## The sub-layer recipe

Every sub-layer is wrapped the same way, combining [[residual-connections]] with [[layer-normalization]]:

$$
\mathrm{output} = \mathrm{LayerNorm}(\mathbf{x} + \mathrm{Sublayer}(\mathbf{x})).
$$

To make the residual sums well defined, every sub-layer and embedding produces vectors of the same width $d_{\text{model}} = 512$.

### Position-wise feed-forward network

Between attention sub-layers, each position passes independently through the same two-layer network with a $\mathrm{ReLU}$ in between:

$$
\mathrm{FFN}(\mathbf{x}) = \max(0,\ \mathbf{x}\mathbf{W}_1 + \mathbf{b}_1)\,\mathbf{W}_2 + \mathbf{b}_2.
$$

The inner layer is wider than the model, $d_{\text{ff}} = 2048$. Attention mixes information across positions; this network transforms each position in place.

### Embeddings and order

Learned [[word-embeddings|embeddings]] map input and output tokens to $d_{\text{model}}$-dimensional vectors, and a final linear layer plus $\mathrm{softmax}$ turns decoder outputs into next-token probabilities. Because attention is order-agnostic, the model injects sequence order through [[positional-encoding]] added to the embeddings.

## Why attention instead of recurrence

| Layer type | Cost per layer | Sequential ops | Max path length |
| --- | --- | --- | --- |
| Self-attention | $O(n^2 \cdot d)$ | $O(1)$ | $O(1)$ |
| Recurrent | $O(n \cdot d^2)$ | $O(n)$ | $O(n)$ |
| Convolutional | $O(k \cdot n \cdot d^2)$ | $O(1)$ | $O(\log_k n)$ |

Here $n$ is the sequence length, $d$ the representation dimension, and $k$ a convolution kernel size. Self-attention's constant path length between positions makes long-range dependencies easy to learn, and its constant number of sequential operations makes training highly parallel. This combination is what let the Transformer train faster and reach higher translation quality than recurrent and convolutional baselines.

## Encoder-only, decoder-only, and beyond

The encoder-decoder form suits translation, but either half stands alone. Decoder-only Transformers, which keep only masked self-attention and feed-forward sub-layers, became the backbone of large [[language-modeling]] systems such as [[gpt2-2019]].
