---
title: Attention (scaled dot-product)
type: concept
created: 2026-06-19
updated: 2026-07-15
tags: [attention, transformer, architecture]
status: draft
sources: ["[[attention-2017]]", "[[align-and-translate-2014]]", "src:198ae4c724", "src:ac3682e5b7", "src:d124aefb6f", "src:bd743a9fc8"]
---

# Attention (scaled dot-product)

Attention lets a model build each output position as a weighted average of information from many input positions, where the weights are computed from the data itself. Each token **attends to** the other tokens: it compares a **query** vector of its own against every token's **key** vector to decide who is relevant, then blends the relevant tokens' **value** vectors into a refined representation of itself. This replaces the fixed wiring of recurrence and convolution with a content-based lookup. The scaled dot-product form described here was introduced by the Transformer ([[attention-2017]]).

The motivating problem is context. A bag of [[word-embeddings]] cannot represent "the actors are good but the movie is bad": averaging the vectors loses that "good" belongs to the actors and "bad" to the movie. Words find their meaning through their relationships to other words, and attention is the mechanism that lets each token gather exactly the context it needs.

![Self-attention lets "it" draw on "The animal": each word's representation is refined by the words it relates to.|420](../../../assets/attention/self-attention-it.png)

If you know [[recurrent-neural-networks|recurrent networks]], it helps to see attention as doing the job their hidden state does, folding in information about other relevant words, except it reaches any position directly in a single step instead of passing a summary along one token at a time.

## Queries, keys, and values

The query-key-value form is best understood as a differentiable database lookup. In a database you issue a query, the system matches it against indexed keys, and returns the associated values. Attention does the soft version: every token issues a query (what information do I need?), advertises a key (what information do I contain?), and carries a value (the information itself). Deriving the mechanism from scratch shows why all three are needed.

Start from the input matrix $\mathbf{X} \in \mathbb{R}^{n \times d}$, whose row $\mathbf{x}_i \in \mathbb{R}^d$ is the embedding of token $i$ in a sequence of length $n$. We want a new representation of each token that mixes in information from the tokens relevant to it.

**First attempt: raw similarity.** Score every pair of tokens by the dot product of their embeddings, normalize each row into a probability distribution, and average:

$$
\mathbf{S} = \mathrm{softmax}\big(\mathbf{X}\mathbf{X}^\top\big) \in \mathbb{R}^{n \times n}, \qquad \mathbf{A} = \mathbf{S}\mathbf{X}.
$$

Row $i$ of $\mathbf{A}$ is a weighted average of all embeddings, weighted by how similar they are to token $i$. This already mixes context, but it has two flaws. There are no learnable parameters, so the notion of "relevant" is frozen into whatever the embeddings happen to encode. And the score matrix $\mathbf{X}\mathbf{X}^\top$ is symmetric, while linguistic relevance is not: "Alice" relates to "tried" as the subject performing the action, which is a different relationship than "tried" has to "Alice".

**Second attempt: one learned map.** Transform the embeddings with a learnable $\mathbf{W} \in \mathbb{R}^{d \times d}$ before scoring, $\tilde{\mathbf{X}} = \mathbf{X}\mathbf{W}$. Now the model can learn which features matter, but the symmetry survives: $\tilde{\mathbf{X}}\tilde{\mathbf{X}}^\top = \mathbf{X}\mathbf{W}\mathbf{W}^\top\mathbf{X}^\top$ equals its own transpose, because both sides of every dot product live in the same transformed space.

**The fix: separate query, key, and value maps.** Give each of the three roles its own learned projection. The query map produces what a token seeks, the key map what it offers, and the value map what it hands over:

$$
\mathbf{Q} = \mathbf{X}\mathbf{W}_Q, \qquad \mathbf{K} = \mathbf{X}\mathbf{W}_K, \qquad \mathbf{V} = \mathbf{X}\mathbf{W}_V,
$$

with $\mathbf{W}_Q, \mathbf{W}_K \in \mathbb{R}^{d \times d_k}$ and $\mathbf{W}_V \in \mathbb{R}^{d \times d_v}$. The score matrix $\mathbf{Q}\mathbf{K}^\top$ is no longer symmetric in general, so token $i$ can attend strongly to token $j$ while $j$ attends weakly to $i$. Queries and keys must share the dimension $d_k$ because they meet in a dot product. The values may use their own dimension $d_v$, since they are what gets averaged, not what gets compared.

![Each token's embedding is multiplied by the learned matrices to produce its query, key, and value vectors.|500](../../../assets/attention/qkv-vectors.png)

The scalar view for one query makes the operation concrete: score each key by the dot product, scale, and softmax.

![Scoring "Thinking" against each token: the dot product q·k gives a raw score (112, 96), dividing by the square root of the key dimension (8) rescales it (14, 12), and a softmax turns the row into weights (0.88, 0.12) that will average the value vectors.|520](../../../assets/attention/self-attention-scalar.png)

In general the queries need not come from the same sequence as the keys and values (that distinction is the subject of the self- and cross-attention sections below), so pack $n$ queries into $\mathbf{Q} \in \mathbb{R}^{n \times d_k}$ and $m$ key-value pairs into $\mathbf{K} \in \mathbb{R}^{m \times d_k}$ and $\mathbf{V} \in \mathbb{R}^{m \times d_v}$. Scaled dot-product attention is then

$$
\mathrm{Attention}(\mathbf{Q}, \mathbf{K}, \mathbf{V}) = \mathrm{softmax}\!\left(\frac{\mathbf{Q}\mathbf{K}^\top}{\sqrt{d_k}}\right)\mathbf{V}.
$$

The product $\mathbf{Q}\mathbf{K}^\top \in \mathbb{R}^{n \times m}$ holds a raw score for every query-key pair. The row-wise $\mathrm{softmax}$ turns each query's scores into a probability distribution over the values, and multiplying by $\mathbf{V}$ takes the corresponding weighted average. Everything the layer learns lives in $\mathbf{W}_Q$, $\mathbf{W}_K$, $\mathbf{W}_V$: what to ask, what to advertise, and what to pass along.

![Packed into matrices, the input X is projected to Q, K, and V in one multiplication each.|360](../../../assets/attention/matrix-qkv.png)

![In matrix form the whole layer is softmax(QKᵀ / √d_k) V, producing the output matrix Z.|440](../../../assets/attention/matrix-formula.png)

![Scaled dot-product attention as an operation diagram: matrix multiply of queries and keys, scale, optional mask, softmax, then matrix multiply with values.](../../../assets/attention-2017/scaled-dot-product-attention.png)

:::example Disambiguating "bat" through attention
Take "The bat flew out of the cave at night" and follow the token "bat".

1. **Query.** The embedding of "bat" times $\mathbf{W}_Q$ yields a query asking, roughly, "what kind of bat am I?".
2. **Keys.** Every token offers a key: "flew" advertises a flying-related action, "cave" an animal habitat.
3. **Scores.** The dot products $\mathbf{q}_{\text{bat}}^\top \mathbf{k}_{\text{flew}}$ and $\mathbf{q}_{\text{bat}}^\top \mathbf{k}_{\text{cave}}$ come out high, because those tokens answer the query. After the softmax they dominate the attention distribution for "bat". Not every pair scores high: the keys of "the" and "at" say nothing about what kind of bat this is, so $\mathbf{q}_{\text{bat}}^\top \mathbf{k}_{\text{the}}$ and $\mathbf{q}_{\text{bat}}^\top \mathbf{k}_{\text{at}}$ stay low and the softmax squeezes their weights toward zero. A trained attention distribution is typically peaked: a few tokens matter and the rest are ignored.
4. **Values.** The values of "flew" and "cave" carry the actual content (flight, nocturnal habitat), weighted by those scores.
5. **Output.** The new representation of "bat" mixes in that content, resolving the word toward the animal rather than the sports equipment, and passes on to the next layer.
:::

## Why divide by the square root of the key dimension

Before the Transformer, encoder-decoder models mostly used **additive attention**, which scores a query-key pair with a small one-hidden-layer feed-forward network instead of a dot product. Dot-product attention is faster and more memory-efficient because it reduces to highly optimized matrix multiplication, but without scaling it degrades as $d_k$ grows ([[attention-2017]] compares the two forms directly).

Large $d_k$ makes the scores large in magnitude, which pushes $\mathrm{softmax}$ into regions where its gradient is almost zero. Dividing by $\sqrt{d_k}$ rescales the scores back to unit variance and keeps gradients healthy.

:::proof Why the scores grow with the key dimension
Take the entries of a query $\mathbf{q}$ and key $\mathbf{k}$ as independent with mean $0$ and variance $1$. The dot product is a sum of $d_k$ independent products, so

$$
\mathrm{Var}\big(\mathbf{q}^\top \mathbf{k}\big) = \sum_{i=1}^{d_k} \mathrm{Var}(q_i k_i) = d_k.
$$

Its standard deviation is $\sqrt{d_k}$, which is exactly the factor the scaling divides out.
:::

## Self-attention

When the queries, keys, and values all come from the same sequence ($m = n$), the layer is doing **self-attention**: each position attends to every position of its own sequence, including itself, to build a context-aware representation. Encoding "I am a student", the token "student" attends back to "I am" and comes out of the layer carrying the information that the student is the speaker. This is the layer the [[transformer]] encoder stacks, and the derivation above (one input matrix $\mathbf{X}$ feeding all three projections) is exactly the self-attention case.

Self-attention connects any two positions with a constant number of sequential operations, independent of their distance. A [[recurrent-neural-networks|recurrent layer]] needs $O(n)$ steps to do the same. The price is an $O(n^2 \cdot d)$ cost per layer, which is favorable when the sequence length $n$ is smaller than the representation dimension $d$.

## Cross-attention

When the queries come from one sequence and the keys and values from another, the layer is doing **cross-attention**. The target sequence (length $n$) supplies the queries and the source sequence (length $m$) supplies the keys and values, so the score matrix $\mathbf{Q}\mathbf{K}^\top \in \mathbb{R}^{n \times m}$ is rectangular: entry $(i, j)$ says how much target position $i$ reads from source position $j$.

Translation makes the role split concrete. Translating "Alice played tennis" to German "Alice hat Tennis gespielt", the decoder position generating "gespielt" issues a query that is matched against the keys of every English source token and lands on "played", pulling in its value, even though the two words sit at different positions in their sentences. This is how a [[transformer]] decoder reads the encoder's output. The same pattern connects a question to the passages of a document in question answering, and caption tokens to image patches in vision-language models. The two sequences may differ in length, role, and even modality. Attention only needs their queries and keys to meet in the shared dimension $d_k$.

Translation is also where attention was invented, and for exactly this reason ([[align-and-translate-2014|Bahdanau et al. 2014]]). Encoder-decoder models used to compress the whole source sentence into **one fixed-length vector** and generate the translation from that alone, which gives a fifty-word sentence the same budget as a five-word one. Attention was the repair: keep one state per source word and let each decoding step build its own context vector by scoring all of them. The score matrix above is that repair generalized, which is why cross-attention still looks like a translation model even when the two sequences are a question and a document.

That also means the rectangular score matrix can be looked at, since for a translation pair it is an alignment between two sentences.

![Alignment matrix for "The agreement on the European Economic Area was signed in August 1992" against its French translation. Each cell is the attention weight of a source word for a target word, white being high. The weights run down the diagonal except at "European Economic Area", where they cross over to follow the reversed French "zone économique européenne".|420](../../../assets/align-and-translate-2014/alignment-matrix.png)

The diagonal is unsurprising, since English and French largely share word order. The interesting part is where it breaks: "European Economic Area" becomes "zone économique européenne", the adjectives reverse, and the weights cross to follow. Nothing supervised that. No alignment was annotated, and the weights are learned jointly with the translation objective, so the model reordered those three words because doing so translated them better. It is a useful reminder of what the $(i, j)$ entries mean: not positions the model was told to connect, but positions it found worth connecting.

## The quadratic bill

The $n \times n$ score matrix is not just a time cost but a memory one: each attention head materializes $n^2$ scores, and during training they are held for the backward pass. This quadratic footprint, multiplied by heads, layers, and batch size, is what caps context length in practice, since it must sit in GPU memory next to the weights.

:::example Attention matrices at long context
At sequence length $n = 8192$ with $16$ heads, one layer's score matrices hold $16 \times 8192^2 \approx 1.07$ billion values, about 4.3 GB in 32-bit precision, before any batching. A batch of 32 such sequences would need roughly 137 GB per layer, far beyond a single GPU's memory. Memory, not arithmetic, is usually the binding constraint on context length.
:::

At generation time a different inefficiency dominates: recomputing keys and values of the fixed prefix at every step. The standard fix is the [[kv-cache]].

## Causal masking

To use attention in an autoregressive model, position $i$ must not see positions after it. A **causal mask** enforces this by setting the pre-softmax score for every disallowed query-key pair to $-\infty$, so $\mathrm{softmax}$ assigns it zero weight. The mask is lower triangular: position $i$ keeps its scores for positions $1, \ldots, i$ and loses the rest. This is how the decoder self-attention and decoder-only models such as [[gpt2-2019]] preserve the left-to-right structure of [[language-modeling]].

![The causal mask sets scores for future positions to −∞, so after the row-wise softmax they become 0.|560](../../../assets/attention/masked-scores.png)

The mask is what makes training on full sequences both honest and parallel. Without it, a model trained to predict the next token could simply read that token from its own input, scoring perfectly in training and failing at generation, where the future does not exist yet. With it, every position's representation is built only from its prefix, so every position of a training sequence becomes a valid next-token exercise, and all of them are computed in one forward pass instead of one pass per prefix.

:::example One sentence, five training steps in a single pass
Train on "The cat sat on the mat". Under the causal mask, the representation at position $i$ sees only tokens $1, \ldots, i$, and the prediction head at position $i$ is trained to output token $i+1$:

| position | visible prefix | prediction target |
| --- | --- | --- |
| 1 | The | cat |
| 2 | The cat | sat |
| 3 | The cat sat | on |
| 4 | The cat sat on | the |
| 5 | The cat sat on the | mat |

Sequential generation would step through these five prefixes one forward pass at a time. Masked attention computes all five prefix representations simultaneously in one pass, and the training loss simply sums the five next-token terms. No row leaks information from its own future, so what the model practices during training is exactly what generation will ask of it.
:::

A single attention layer averages information, which can blur distinct signals. [[multi-head-attention]] runs several attention functions in parallel to recover detail, and the full layout of attention sub-layers is described in [[transformer]].
