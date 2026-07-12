---
title: Transformer
type: concept
created: 2026-06-19
updated: 2026-07-11
tags: [transformer, architecture, attention]
status: draft
sources: ["[[attention-2017]]", "[[gpt2-2019]]", "src:68f199f12a", "src:ac3682e5b7"]
---

# Transformer

The Transformer ([[attention-2017]]) is a sequence model built entirely from [[attention]] and position-wise feed-forward layers, with no recurrence and no convolution. Dropping recurrence removes the sequential dependency that forced earlier [[recurrent-neural-networks|recurrent models]] to process one position at a time, so a Transformer processes a whole sequence in parallel and connects any two positions in a constant number of steps.

![The Transformer: a stack of encoder layers (left) and decoder layers (right), each built from multi-head attention and feed-forward sub-layers with residual connections and layer normalization.](../../../assets/attention-2017/transformer-architecture.png)

## Encoder and decoder stacks

The original Transformer keeps the encoder-decoder shape of sequence-to-sequence models. The encoder maps an input sequence to a sequence of continuous representations. The decoder generates the output one token at a time, consuming its own previous outputs (it is autoregressive, see [[language-modeling]]).

Both halves are stacks of $N = 6$ identical layers.

- Each **encoder** layer has two sub-layers: [[multi-head-attention]] self-attention, then a position-wise feed-forward network.
- Each **decoder** layer adds a third sub-layer: cross-attention over the encoder output. Its self-attention is masked so position $i$ can only attend to positions up to $i$, preserving the autoregressive property.

![The encoder stack (left) and decoder stack (right); the top encoder's output feeds the cross-attention of every decoder layer.|460](../../../assets/transformer/encoder-decoder-stack.png)

![Inside one encoder layer: the token vectors pass through a self-attention sub-layer and then a position-wise feed-forward sub-layer, each producing new vectors of the same width.|520](../../../assets/transformer/encoder-sublayers.png)

## The sub-layer recipe

Every sub-layer is wrapped the same way, combining [[residual-connections]] with [[layer-normalization]]:

$$
\mathrm{output} = \mathrm{LayerNorm}(\mathbf{x} + \mathrm{Sublayer}(\mathbf{x})).
$$

To make the residual sums well defined, every sub-layer and embedding produces vectors of the same width $d_{\text{model}} = 512$.

![Each sub-layer's output is added back to its input and layer-normalized before flowing on.|440](../../../assets/transformer/encoder-layer-residual.png)

### Position-wise feed-forward network

Between attention sub-layers, each position passes independently through the same two-layer network with a $\mathrm{ReLU}$ in between:

$$
\mathrm{FFN}(\mathbf{x}) = \max(0,\ \mathbf{x}\mathbf{W}_1 + \mathbf{b}_1)\,\mathbf{W}_2 + \mathbf{b}_2.
$$

The inner layer is wider than the model, $d_{\text{ff}} = 2048 = 4\,d_{\text{model}}$ in the original. That 4× ratio became a de facto default that most later Transformers keep (GPT-2 small, for instance, expands $768 \to 3072$). Attention mixes information across positions, while this network transforms each position in place. Put another way, each token flows through the encoder on its own path, and the only place those paths interact is self-attention, so the feed-forward step over all positions runs fully in parallel.

### Embeddings and order

Learned [[word-embeddings|embeddings]] map input and output tokens to $d_{\text{model}}$-dimensional vectors, and a final linear layer produces one score per vocabulary token, the [[logits]], which a $\mathrm{softmax}$ turns into next-token probabilities. Because attention is order-agnostic, the model injects sequence order through [[positional-encoding]] added to the embeddings.

![The decoder ends in a linear layer and softmax that turn each position's vector into a probability distribution over the vocabulary.|520](../../../assets/transformer/output-softmax.png)

## Training: teacher forcing

Training maximizes the log probability of the ground-truth target sequence $(t_1, \dots, t_m)$ given the source $\mathbf{x}$, the cross-entropy loss of [[language-modeling]] conditioned on the source:

$$
\mathcal{L} = -\sum_{i=1}^{m} \log P(t_i \mid t_{<i},\ \mathbf{x}).
$$

The decoder is fed the ground-truth previous tokens at every position, not its own predictions. This is called **teacher forcing**: even if the model would have gotten position 1 wrong, position 2 still conditions on the true token. Combined with the causal mask, it turns training into one parallel forward pass: every position predicts its next token simultaneously, each seeing only the true prefix before it, exactly matching what generation will provide. Without teacher forcing, training would have to generate token by token, and early mistakes would corrupt every later training signal in the sequence.

The catch surfaces only at inference. The model trains exclusively on true prefixes but generates from its own, which contain mistakes, so it is never trained to recover from its own errors. This train-test mismatch is called **exposure bias**: a single early slip can compound into text that drifts off the training distribution. Remedies such as scheduled sampling mix the model's own predictions into training, but large models trained with pure teacher forcing work well enough that exposure bias is treated as a known caveat rather than a blocking problem.

## Inference: decoding one token at a time

At inference the target does not exist, so the model generates it autoregressively. The encoder runs once over the source. The decoder then starts from a start-of-sequence token and repeatedly does a forward pass over everything generated so far, takes the distribution at the last position, picks a token, and appends it, until an end-of-sequence token or a length limit.

![Autoregressive generation: each new token is produced from a forward pass over everything generated so far, then appended and fed back in.|560](../../../assets/transformer/decoding.gif)

Picking the token is a search problem over an exponentially large space of sequences. Greedy argmax and its stronger variant beam search are covered in [[beam-search]]. The per-step forward passes redo almost identical work on the growing prefix, which is what the [[kv-cache]] eliminates.

## Why attention instead of recurrence

| Layer type | Cost per layer | Sequential ops | Max path length |
| --- | --- | --- | --- |
| Self-attention | $O(n^2 \cdot d)$ | $O(1)$ | $O(1)$ |
| Recurrent | $O(n \cdot d^2)$ | $O(n)$ | $O(n)$ |
| Convolutional | $O(k \cdot n \cdot d^2)$ | $O(1)$ | $O(\log_k n)$ |

Here $n$ is the sequence length, $d$ the representation dimension, and $k$ a convolution kernel size. Self-attention's constant path length between positions makes long-range dependencies easy to learn, and its constant number of sequential operations makes training highly parallel. This combination is what let the Transformer train faster and reach higher translation quality than recurrent and convolutional baselines.

## Encoder-only, decoder-only, and beyond

The encoder-decoder form suits translation, but either half stands alone. Decoder-only Transformers, which keep only masked self-attention and feed-forward sub-layers, became the backbone of large [[language-modeling]] systems such as [[gpt2-2019]].
