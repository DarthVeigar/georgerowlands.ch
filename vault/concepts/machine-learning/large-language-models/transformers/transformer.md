---
title: Transformer
type: concept
created: 2026-06-19
updated: 2026-07-27
tags: [transformer, architecture, attention]
status: draft
sources: ["[[attention-2017]]", "[[gpt2-2019]]", "src:68f199f12a", "src:ac3682e5b7", "src:1153cfcdd0"]
---

# Transformer

The **Transformer** ([[attention-2017]]) is a sequence architecture whose blocks alternate [[attention]] with position-wise feed-forward networks, connected by residual paths and normalization. It uses neither recurrence nor convolution for sequence mixing. Dropping recurrence removes the sequential dependency that forced earlier [[recurrent-neural-networks|recurrent models]] to process one position at a time during sequence encoding and training. A Transformer can therefore process all known positions in parallel and connect any two visible positions through one attention layer. Autoregressive generation remains sequential because token $t+1$ does not exist until token $t$ has been chosen.

![The Transformer: a stack of encoder layers (left) and decoder layers (right), each built from multi-head attention and feed-forward sub-layers with residual connections and layer normalization.](../../../../assets/attention-2017/transformer-architecture.png)

## Encoder and decoder stacks

The original Transformer keeps the encoder-decoder shape of sequence-to-sequence models. The encoder maps an input sequence to a sequence of continuous representations. The decoder generates the output one token at a time, consuming its own previous outputs (it is autoregressive, see [[language-modeling]]).

Both halves contain $N=6$ layers with the same structure but separate learned parameters.

- Each **encoder** layer has two sub-layers: [[multi-head-attention]] self-attention, then a position-wise feed-forward network.
- Each **decoder** layer adds a third sub-layer: cross-attention over the encoder output. Its self-attention uses the autoregressive visibility rule defined with the [[attention#causal-and-padding-masks|attention masks]].

![The encoder stack appears on the left and the decoder stack on the right. The top encoder output feeds the cross-attention of every decoder layer.|460](../../../../assets/transformer/encoder-decoder-stack.png)

The same components form three common model families. An **encoder-only Transformer** retains the encoder stack to build representations from the whole input. A **decoder-only Transformer** retains decoder-style self-attention and feed-forward blocks but omits the encoder and cross-attention, which makes it the standard architecture for autoregressive [[language-modeling]] systems such as [[gpt2-2019]]. An **encoder-decoder Transformer** retains both stacks for source-conditioned generation. The exact full, causal, and padding visibility rules live with the attention operation.

![Inside one encoder layer: the token vectors pass through a self-attention sub-layer and then a position-wise feed-forward sub-layer, each producing new vectors of the same width.|520](../../../../assets/transformer/encoder-sublayers.png)

## The sub-layer recipe

In the original Transformer, every sublayer uses the same **post-norm** wrapper, combining [[residual-connections]] with [[layer-normalization]]:

$$
\mathrm{output}
=
\mathrm{LayerNorm}\!\left(
\mathbf{x}+\mathrm{Sublayer}(\mathbf{x})
\right).
$$

Many later models use pre-norm instead, but the block still consists of a model-width residual stream plus an attention or feed-forward update. To make every residual sum well defined, all sublayers and embeddings produce vectors of the same width, $d_{\text{model}}=512$ in the original model.

![Each sub-layer's output is added back to its input and layer-normalized before flowing on.|440](../../../../assets/transformer/encoder-layer-residual.png)

### Position-wise feed-forward network

Between attention sub-layers, each position passes independently through the same two-layer network with a $\mathrm{ReLU}$ in between:

$$
\mathrm{FFN}(\mathbf{x}) = \max(0,\ \mathbf{x}\mathbf{W}_1 + \mathbf{b}_1)\,\mathbf{W}_2 + \mathbf{b}_2.
$$

The inner layer is wider than the model, $d_{\text{ff}} = 2048 = 4\,d_{\text{model}}$ in the original. That fourfold expansion became a common default that many later Transformers retain (GPT-2 small, for instance, expands $768 \to 3072$). Attention mixes information across positions, while this network transforms each position in place. Put another way, each token flows through the encoder on its own path, and the only place those paths interact is self-attention, so the feed-forward step over all positions runs fully in parallel.

### Inputs, position, and outputs

Learned [[word-embeddings|embeddings]] map input and output tokens to $d_{\text{model}}$-dimensional vectors, and a final linear layer produces one score per vocabulary token, the [[logits]], which a $\mathrm{softmax}$ turns into next-token probabilities. Because attention is order-agnostic, the model injects sequence order through [[positional-encoding]]. Absolute methods add position to the embeddings, while relative methods can modify attention internally.

![The decoder ends in a linear layer and softmax that turn each position's vector into a probability distribution over the vocabulary.|520](../../../../assets/transformer/output-softmax.png)

## Why attention instead of recurrence

| Layer type | Cost per layer | Sequential ops | Max path length |
| --- | --- | --- | --- |
| Self-attention | $O(n^2 \cdot d)$ | $O(1)$ | $O(1)$ |
| Recurrent | $O(n \cdot d^2)$ | $O(n)$ | $O(n)$ |
| Convolutional | $O(k \cdot n \cdot d^2)$ | $O(1)$ | $O(\log_k n)$ |

:::note The table is per layer, and it omits the projections
Two things are easy to misread here. The self-attention row counts the score and weighted-value products, but each layer also projects queries, keys, and values, which multiplies an $n \times d$ matrix by a $d \times d$ one three times over. So a layer really costs

$$
O(n^2 d) \ +\ O(n d^2),
$$

and which term dominates is a question about whether the sequence is longer than the model is wide. Summing over $L$ layers and adding the embedding and unembedding gives a whole-model $O\big(L(n^2 d + n d^2)\big) + O(\lvert\overline{\Sigma}\rvert d)$, against $O(L n d^2)$ for a stack of recurrent layers. **The transformer does strictly more total work**, by the $n^2 d$ term, and wins anyway because that work is parallel while the recurrent network's is not.

Parameters tell a different story from arithmetic, because they do not depend on $n$ at all: $4d^2$ per attention layer (see [[multi-head-attention#cost-under-a-fixed-total-width|below]], or $3d^2$ if the output projection is dropped), plus $\lvert\overline{\Sigma}\rvert d$ for the shared embedding table. A transformer's quadratic cost lives entirely in the activations, which is exactly why context length, and not parameter count, is the thing that gets rationed.
:::

Here $n$ is the sequence length, $d$ the representation dimension, and $k$ a convolution kernel size. The convolutional path-length entry assumes a dilated stack. Without dilation, connecting positions across a length-$n$ sequence takes $O(n/k)$ layers. Self-attention's constant path length gives distant tokens a direct interaction and gives their learning signal a shorter route. Its constant number of sequential operations also makes full-sequence training highly parallel. These properties improved trainability and helped the Transformer surpass recurrent and convolutional translation baselines. They do not guarantee that every long-range function is represented or learned. [[representational-capacity]] separates direct access, expressivity, optimization, and length generalization.

## As a language model

Everything above describes an architecture. To make it a [[language-modeling|language model]] it is dropped into the representation-based slot, exactly where a [[recurrent-neural-networks|recurrent network]] would go:

$$
\mathbf{h}_t = \mathrm{enc}_{\mathcal{T}}(\mathbf{y}_{\leq t}),
\qquad
p_{\mathrm{SM}}(y_t \mid \mathbf{y}_{<t}) = \mathrm{softmax}\big(\mathbf{W}_u\,\mathbf{h}_{t-1}\big)_{y_t} .
$$

The readout is the same, the training objective is the same, and the [[language-modeling#tightness|tightness]] question is the same. All that changes is how $\mathbf{h}_t$ is built: by $L$ applications of the attention-plus-feed-forward layer to the whole prefix at once, rather than by $t$ applications of a recurrence. That substitution is the entire architectural claim.

Because the layer count $L$ is fixed while $t$ is not, the number of *sequential* steps needed to encode a prefix no longer grows with its length. Some recurrence remains, since the layers are stacked and must run in order, but its depth is a constant of the model rather than a function of the input.

## Tightness comes for free

A locally normalized model can leak: if the stop probability decays fast enough, the generative process may never halt, and the mass that goes missing sits on infinite sequences. For recurrent networks this is a real hazard that [[recurrent-neural-networks|depends on the parameters]], with an unbounded activation able to push $p(\mathrm{EOS} \mid \mathbf{y}_{<t})$ to zero geometrically. For a fixed-depth soft-attention Transformer whose input representations stay bounded at every position, it cannot happen.

:::proof Every fixed-depth soft-attention Transformer with bounded inputs is tight
The argument is three steps, and the load is carried by one geometric fact about averaging.

**The inputs start in a compact set.** Each first-layer input is a symbol embedding plus a positional signal. The embeddings come from a finite vocabulary, and the positional contribution is assumed bounded, so all inputs lie in one compact $\mathcal{K} \subset \mathbb{R}^D$. Sinusoidal encodings are bounded coordinatewise, RoPE preserves vector norms, and a learned table is bounded on its fixed context window. An unbounded positional feature falls outside this proof and needs separate analysis.

**A layer cannot escape a compact set, and the set does not depend on the length.** This is the crux. The value projection maps the compact input set to another compact set. An attention output is a **convex combination** of those projected values, $\mathbf{a}_j = \sum_i s_i \mathbf{v}_i$ with $\mathbf{s}$ on the simplex, so by convexity of the norm

$$
\lVert \mathbf{a}_j \rVert \ \leq\ \sum_i s_i \lVert \mathbf{v}_i \rVert \ \leq\ \max_i \lVert \mathbf{v}_i \rVert .
$$

Averaging is a contraction onto the convex hull: no matter how many positions are averaged, the result stays inside the ball the inputs came from. The remaining pieces of a layer, the feed-forward network, the [[residual-connections|residual]] additions, and [[layer-normalization]], are all continuous functions applied position by position, and a continuous image of a compact set is compact. Composing $L$ layers gives one compact $\mathcal{K}'$ containing **every** hidden state, at every position, for **every** input length.

**A continuous function on a compact set attains its minimum.** The stop probability is a continuous map $\mathcal{K}' \to (0,1)$, so its image is compact, hence closed, hence contains its own infimum $\epsilon$. Since the image lies strictly inside $(0,1)$, that infimum is $\epsilon > 0$. A stop probability bounded below by a constant makes $\sum_t p(\mathrm{EOS} \mid \mathbf{y}_{<t})$ diverge, which is the sufficient condition for tightness.
:::

Two conditions in that statement are load-bearing, and seeing why is more useful than the result.

**Length-independence is the whole difficulty.** It is tempting to shortcut the middle step by citing "continuous functions preserve compactness" and stopping. That does not work, because attention over a length-$t$ prefix is a *different function* for each $t$. The general theorem would hand back a separate compact set $\mathcal{K}_t$ for each length, and a bound that grows with $t$ is worth nothing here, since the failure being ruled out is precisely one that appears only as $t \to \infty$. The convexity argument is needed because it gives a bound that is the same for all $t$.

**Fixed depth is not decoration.** Residual connections *add*, so the norm can genuinely grow from layer to layer. That growth is harmless only because it happens $L$ times, and $L$ is a property of the model rather than of the input. A depth that scaled with sequence length would break the argument.

:::note Why the same reasoning fails for a recurrent network
The contrast is sharp and it is not about continuity, since a recurrent cell is continuous too. It is about **which direction the state moves**. A recurrent network *iterates* its update once per symbol, so a cell such as $\mathbf{h}_t = \mathbf{h}_{t-1} + 1$ has $\lVert\mathbf{h}_t\rVert = t$ and its states escape every compact set. A transformer *averages* over the prefix instead, and an average of vectors in a set never leaves that set's convex hull. Depth is bounded and averaging does not accumulate, so there is nowhere for the norm to run.

Under the bounded-input and fixed-depth assumptions, tightness is a theorem about the architecture. It holds for every finite parameter setting rather than being a property to check or train for. It says nothing about what the model can *compute*, where the picture is much less tidy: see [[transformer-expressiveness]].
:::
