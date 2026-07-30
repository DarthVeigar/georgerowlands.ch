---
title: Attention
type: concept
created: 2026-06-19
updated: 2026-07-18
tags: [attention, transformer, architecture]
status: draft
sources: ["[[attention-2017]]", "[[align-and-translate-2014]]", "src:198ae4c724", "src:ac3682e5b7", "src:d124aefb6f", "src:bd743a9fc8", "src:1153cfcdd0"]
---

# Attention

**Attention** lets a model build each output position as a weighted average of information from many input positions, where the weights are computed from the data itself. Each token **attends to** the other tokens: it compares a **query** vector of its own against every token's **key** vector to decide who is relevant, then blends the relevant tokens' **value** vectors into a refined representation of itself. This replaces the fixed wiring of recurrence and convolution with a content-based lookup. Learned selection mechanisms predate the Transformer. Visual glimpses, differentiable memory, and neural translation all used learned selection before the Transformer introduced the scaled dot-product form developed here ([[attention-2017]]). The lecture in `src:1153cfcdd0` traces that lineage and develops the soft-lookup analogy used below.

The motivating problem is context. A bag of [[word-embeddings]] cannot represent "the actors are good but the movie is bad": averaging the vectors loses that "good" belongs to the actors and "bad" to the movie. Words find their meaning through their relationships to other words, and attention is the mechanism that lets each token gather exactly the context it needs.

![Self-attention lets "it" draw on "The animal": each word's representation is refined by the words it relates to.|420](../../../../assets/attention/self-attention-it.png)

If you know [[recurrent-neural-networks|recurrent networks]], it helps to see attention as doing the job their hidden state does, folding in information about other relevant words, except it reaches any position directly in a single step instead of passing a summary along one token at a time.

## Queries, keys, and values

The query-key-value form is best understood as a differentiable database lookup. In a database you issue a query, the system matches it against indexed keys, and returns the associated values. Attention does the soft version: every token issues a query (what information do I need?), advertises a key (what information do I contain?), and carries a value (the information itself). Deriving the mechanism from scratch shows why all three are needed.

Suppose the rows of $\mathbf{V}$ are the values $\mathbf{v}_1,\ldots,\mathbf{v}_n$. A hard table lookup for row $j$ uses a one-hot address $\mathbf{e}_j$:

$$
\mathbf{e}_j^\top\mathbf{V}=\mathbf{v}_j^\top.
$$

Attention replaces that discrete address with weights $\boldsymbol{\alpha}$ satisfying $\alpha_i\geq 0$ and $\sum_i\alpha_i=1$:

$$
\mathbf{c}^\top=\boldsymbol{\alpha}^\top\mathbf{V}
=\sum_{i=1}^{n}\alpha_i\mathbf{v}_i^\top.
$$

![A hard table lookup selects one value row with a one-hot address. Attention replaces it with a differentiable soft address and returns a convex blend.|720](../../../../assets/attention/soft-lookup.svg)

The one-hot address is a special case of the same weighted-value operation. Softmax makes the address continuous and differentiable, so training can learn both how to construct the keys and queries and how sharply to retrieve a value.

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

![Each token's embedding is multiplied by the learned matrices to produce its query, key, and value vectors.|500](../../../../assets/attention/qkv-vectors.png)

The scalar view for one query makes the operation concrete: score each key by the dot product, scale, and softmax.

![Scoring "Thinking" against each token: the dot product q·k gives a raw score (112, 96), dividing by the square root of the key dimension (8) rescales it (14, 12), and a softmax turns the row into weights (0.88, 0.12) that will average the value vectors.|520](../../../../assets/attention/self-attention-scalar.png)

In general the queries need not come from the same sequence as the keys and values (that distinction is the subject of the self- and cross-attention sections below), so pack $n$ queries into $\mathbf{Q} \in \mathbb{R}^{n \times d_k}$ and $m$ key-value pairs into $\mathbf{K} \in \mathbb{R}^{m \times d_k}$ and $\mathbf{V} \in \mathbb{R}^{m \times d_v}$. Scaled dot-product attention is then

$$
\mathrm{Attention}(\mathbf{Q}, \mathbf{K}, \mathbf{V}) = \mathrm{softmax}\!\left(\frac{\mathbf{Q}\mathbf{K}^\top}{\sqrt{d_k}}\right)\mathbf{V}.
$$

The product $\mathbf{Q}\mathbf{K}^\top \in \mathbb{R}^{n \times m}$ holds a raw score for every query-key pair. The row-wise $\mathrm{softmax}$ turns each query's scores into a probability distribution over the values, and multiplying by $\mathbf{V}$ takes the corresponding weighted average. In this basic form, the learned projections $\mathbf{W}_Q$, $\mathbf{W}_K$, and $\mathbf{W}_V$ determine what to ask, what to advertise, and what to pass along. Multi-head variants add an output projection, and some positional schemes also modify the score.

![Packed into matrices, the input X is projected to Q, K, and V in one multiplication each.|360](../../../../assets/attention/matrix-qkv.png)

![In matrix form the whole layer is softmax(QKᵀ / √d_k) V, producing the output matrix Z.|440](../../../../assets/attention/matrix-formula.png)

![Scaled dot-product attention as an operation diagram: matrix multiply of queries and keys, scale, optional mask, softmax, then matrix multiply with values.](../../../../assets/attention-2017/scaled-dot-product-attention.png)

## How attention scores evolved

An **attention score function** turns one query and one key into a scalar compatibility score. It decides what counts as a match before the softmax turns all matches into retrieval weights. For query $\mathbf{q}$ and keys $\mathbf{k}_1,\ldots,\mathbf{k}_n$,

$$
e_j=\mathrm{score}(\mathbf{q},\mathbf{k}_j), \qquad
\alpha_j=\frac{\exp(e_j)}{\sum_{r=1}^{n}\exp(e_r)}.
$$

Changing the score function changes the matching rule, but not the weighted-value retrieval that follows it.

The broad idea of learned selection appeared before neural machine translation. [Larochelle and Hinton (2010)](https://proceedings.neurips.cc/paper/2010/hash/677e09724f0e2df9b6c000b75b5da10d-Abstract.html) trained a vision model to choose a sequence of high-resolution foveal glimpses. This was attention in the sense of deciding where to look, not yet the modern query-key-value operation. [Neural Turing Machines](https://arxiv.org/abs/1410.5401) later used differentiable content-based addressing to read from external memory.

The direct lineage to language attention starts with [[align-and-translate-2014|Bahdanau et al.]], who let each decoder step softly align itself to all encoder states instead of relying on one fixed source vector. [Luong et al.](https://arxiv.org/abs/1508.04025) then compared several simpler score families. The Transformer chose scaled dot products because a whole grid of scores becomes one fast matrix multiplication. The sequence in `src:1153cfcdd0`, slides 16 and 53, is therefore a history of score functions, not a sequence of entirely new mechanisms.

Let $\mathbf{q},\mathbf{k}\in\mathbb{R}^{d_k}$. Learned parameters below belong to the attention layer.

| Name | Score $\mathrm{score}(\mathbf{q},\mathbf{k})$ | What it adds |
| --- | --- | --- |
| Cosine content | $\dfrac{\mathbf{q}^\top\mathbf{k}}{\lVert\mathbf{q}\rVert_2\lVert\mathbf{k}\rVert_2}$ | Matches direction while ignoring vector magnitude. |
| Additive | $\mathbf{v}_a^\top\tanh(\mathbf{W}_q\mathbf{q}+\mathbf{W}_k\mathbf{k})$ | A small neural network can learn a nonlinear compatibility rule. |
| General or bilinear | $\mathbf{q}^\top\mathbf{W}_a\mathbf{k}$ | A learned matrix decides which query and key coordinates should interact. |
| Dot product | $\mathbf{q}^\top\mathbf{k}$ | No score-specific parameters and efficient matrix multiplication. |
| Scaled dot product | $\dfrac{\mathbf{q}^\top\mathbf{k}}{\sqrt{d_k}}$ | Keeps dot-product variance controlled as the key dimension grows. |

**Location-based attention** is the important exception to the table. It predicts a distribution over memory positions from the query alone. In one simple form, $\boldsymbol{\alpha}=\mathrm{softmax}(\mathbf{W}_a\mathbf{q})$. It can learn patterns such as "move one source position forward" without inspecting source content, while content-based scores ask which key best matches the query.

## Why scaled dot product won

Additive attention runs a nonlinear network on every query-key pair. Dot-product attention packs all pairs into $\mathbf{Q}\mathbf{K}^\top$, which hardware evaluates as one dense matrix multiplication. It is faster and more memory-efficient, but without scaling it degrades as $d_k$ grows. [[attention-2017]] compares the additive and dot-product forms used most directly in the Transformer lineage.

Large $d_k$ makes the scores large in magnitude, which pushes $\mathrm{softmax}$ into regions where its gradient is almost zero. Dividing by $\sqrt{d_k}$ rescales the scores back to unit variance and keeps gradients healthy.

:::proof Why the scores grow with the key dimension
Take the entries of a query $\mathbf{q}$ and key $\mathbf{k}$ as independent with mean $0$ and variance $1$. The dot product is a sum of $d_k$ independent products, so

$$
\mathrm{Var}\big(\mathbf{q}^\top \mathbf{k}\big) = \sum_{i=1}^{d_k} \mathrm{Var}(q_i k_i) = d_k.
$$

Its standard deviation is $\sqrt{d_k}$, which is exactly the factor the scaling divides out.
:::

## Choosing how scores become weights

Turning scores into weights is a modelling choice, not a law. What the step requires is only a **projection function** onto the probability simplex, some map from a real score vector to non-negative weights summing to one. The $\mathrm{softmax}$ is the usual choice, and attention built on it is called **soft attention**. It is the only kind used in practice, but it is not the only kind that has been studied, and the alternatives are worth knowing because they are what make the architecture tractable to analyze.

Driving the softmax [[sampling-adapters|temperature]] $\tau$ to zero collapses the distribution onto the largest entries, which gives **hard attention**. There the definition forks, on the seemingly pedantic question of what to do about ties, and the fork turns out to matter:

- **Averaging hard attention** spreads the mass evenly over every maximizing position. If $r = \lvert \arg\max \mathbf{x} \rvert$ positions tie, each receives $1/r$.
- **Unique hard attention** keeps one maximizing position, chosen arbitrarily or by a fixed rule such as "the first", and gives it everything.

![The score vector 2, 5, 1, 5 turned into weights three ways. Softmax spreads a little mass everywhere. Averaging hard attention splits the mass evenly over the two tied maxima. Unique hard attention gives everything to one of them and discards the other|660](../../../../assets/attention/soft-vs-hard-attention.svg)

The gap between the two hard variants looks like bookkeeping and is not. Recall that keys and values are **separate projections of the same input**, so two positions can have identical keys, and therefore tie on the score, while carrying completely different values. Averaging hard attention returns the *mean of all* those values, which lets one head **sum over a set** it has selected by a condition. Unique hard attention returns *one* of them and throws the rest away, so a head can look something up but can never aggregate over what it found.

That single capability, summing over the positions that satisfy a condition, is what most positive expressivity results are built on. It is the reason a model with unique hard attention provably cannot recognize languages that a model with averaging hard attention can, which [[transformer-expressiveness]] works through.

:::note Which definition is a claim about
Soft attention is the architecture people train. The hard variants are analytical instruments: their weights are piecewise constant, so a construction can be *designed* by hand rather than fitted, and a head can be made to attend to exactly one position with no leakage. A theorem about hard attention is a theorem about an idealization, and results transfer to the trained model only with an argument, never automatically. The published negative results about what transformers cannot recognize are sharpest under unique hard attention and become softer, in both senses, under $\mathrm{softmax}$.
:::

## Self-attention

When the queries, keys, and values all come from the same sequence ($m = n$), the layer is doing **self-attention**: each position attends to every position of its own sequence, including itself, to build a context-aware representation. Encoding "I am a student", the token "student" attends back to "I am" and comes out of the layer carrying the information that the student is the speaker. This is the layer the [[transformer]] encoder stacks, and the derivation above (one input matrix $\mathbf{X}$ feeding all three projections) is exactly the self-attention case.

:::example Disambiguating "bat" through attention
Take "The bat flew out of the cave at night" and follow the token "bat".

1. **Query.** The embedding of "bat" times $\mathbf{W}_Q$ yields a query asking, roughly, "what kind of bat am I?".
2. **Keys.** Every token offers a key: "flew" advertises a flying-related action, "cave" an animal habitat.
3. **Scores.** The dot products $\mathbf{q}_{\text{bat}}^\top \mathbf{k}_{\text{flew}}$ and $\mathbf{q}_{\text{bat}}^\top \mathbf{k}_{\text{cave}}$ come out high, because those tokens answer the query. After the softmax they dominate the attention distribution for "bat". Not every pair scores high: the keys of "the" and "at" say nothing about what kind of bat this is, so $\mathbf{q}_{\text{bat}}^\top \mathbf{k}_{\text{the}}$ and $\mathbf{q}_{\text{bat}}^\top \mathbf{k}_{\text{at}}$ stay low and the softmax squeezes their weights toward zero. For a particular query, the learned distribution is often concentrated on a few useful positions, though this is not guaranteed.
4. **Values.** The values of "flew" and "cave" carry the actual content (flight, nocturnal habitat), weighted by those scores.
5. **Output.** The new representation of "bat" mixes in that content, resolving the word toward the animal rather than the sports equipment, and passes on to the next layer.
:::

## Cross-attention

When the queries come from one sequence and the keys and values from another, the layer is doing **cross-attention**. The target sequence (length $n$) supplies the queries and the source sequence (length $m$) supplies the keys and values, so the score matrix $\mathbf{Q}\mathbf{K}^\top \in \mathbb{R}^{n \times m}$ is rectangular: entry $(i, j)$ says how much target position $i$ reads from source position $j$.

Translation makes the role split concrete. Translating "Alice played tennis" to German "Alice hat Tennis gespielt", the decoder position generating "gespielt" issues a query that is matched against the keys of every English source token and lands on "played", pulling in its value, even though the two words sit at different positions in their sentences. This is how a [[transformer]] decoder reads the encoder's output. The same pattern connects a question to the passages of a document in question answering, and caption tokens to image patches in vision-language models. The two sequences may differ in length, role, and even modality. Attention only needs their queries and keys to meet in the shared dimension $d_k$.

Translation is also where attention was invented, and for exactly this reason ([[align-and-translate-2014|Bahdanau et al. 2014]]). Encoder-decoder models used to compress the whole source sentence into **one fixed-length vector** and generate the translation from that alone, which gives a fifty-word sentence the same budget as a five-word one. Attention was the repair: keep one state per source word and let each decoding step build its own context vector by scoring all of them. The score matrix above is that repair generalized, which is why cross-attention still looks like a translation model even when the two sequences are a question and a document.

That also means the rectangular score matrix can be looked at, since for a translation pair it is an alignment between two sentences.

![Alignment matrix for "The agreement on the European Economic Area was signed in August 1992" against its French translation. Each cell is the attention weight of a source word for a target word, white being high. The weights run down the diagonal except at "European Economic Area", where they cross over to follow the reversed French "zone économique européenne".|420](../../../../assets/align-and-translate-2014/alignment-matrix.png)

The diagonal is unsurprising, since English and French largely share word order. The interesting part is where it breaks: "European Economic Area" becomes "zone économique européenne", the adjectives reverse, and the weights cross to follow. Nothing supervised that. No alignment was annotated, and the weights are learned jointly with the translation objective, so the model reordered those three words because doing so translated them better. It is a useful reminder of what the $(i, j)$ entries mean: not positions the model was told to connect, but positions it found worth connecting.

## Attention masks

An **attention mask** states which key positions each query position may read. It changes the graph of allowed information flow without changing the learned query, key, or value projections. For $n_q$ queries and $n_k$ keys, define $\mathbf{M}\in\mathbb{R}^{n_q\times n_k}$ by

$$
M_{ij}=
\begin{cases}
0, & \text{if query }i\text{ may read key }j,\\
-\infty, & \text{otherwise.}
\end{cases}
$$

Masked attention is

$$
\mathrm{softmax}\!\left(\frac{\mathbf{Q}\mathbf{K}^\top}{\sqrt{d_k}}+\mathbf{M}\right)\mathbf{V}.
$$

The mask enters before the softmax. Every blocked score becomes $-\infty$, whose exponential is zero, so blocked values receive exactly zero weight after normalization. Multiplying an already normalized weight by zero would leave the remaining row summing to less than one unless it were normalized again.

### Causal and padding masks

A **causal mask** blocks future keys. With positions numbered from $1$, query $i$ may read key $j$ only when $j\leq i$:

$$
M_{ij}=
\begin{cases}
0, & j\leq i,\\
-\infty, & j>i.
\end{cases}
$$

This lower-triangular visibility rule is how decoder self-attention and decoder-only models such as [[gpt2-2019]] preserve the left-to-right structure of [[language-modeling]].

![The causal mask sets scores for future positions to −∞, so after the row-wise softmax they become 0.|560](../../../../assets/attention/masked-scores.png)

The mask is what makes training on full sequences both honest and parallel. Without it, a model trained to predict the next token could simply read that token from its own input, scoring perfectly in training and failing at generation, where the future does not exist yet. With it, every position's representation is built only from its prefix, so every position of a training sequence becomes a valid next-token exercise, and all of them are computed in one forward pass instead of one pass per prefix.

A **padding mask** blocks placeholder tokens used to make examples in a batch share one length. Padding carries no content, so no query should read it. Padding and causal restrictions combine by adding their masks. A decoder batch normally uses both.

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

### Which Transformer operation uses which mask

![Encoder, decoder, and encoder-decoder models differ in which attention matrices are full, causal, or rectangular.|760](../../../../assets/attention/mask-families.svg)

| Architecture | Attention operation | Mask | Information available |
| --- | --- | --- | --- |
| Encoder-only, such as [[bert]] | Encoder self-attention | No causal mask, plus padding mask if needed | Every real token may read left and right context. |
| Decoder-only, such as [[gpt]] | Decoder self-attention | Causal mask, plus padding mask if needed | Each token may read only its prefix. |
| Encoder-decoder, such as [[t5|T5]] | Encoder self-attention | No causal mask, plus source padding mask | The source is encoded bidirectionally. |
| Encoder-decoder | Decoder self-attention | Causal mask, plus target padding mask | The target is generated from left to right. |
| Encoder-decoder | Decoder cross-attention | Source padding mask only | Every decoder query may read every real encoder output. |

An encoder-decoder therefore does not use one unusual mask. It contains three attention operations with three visibility rules. The encoder first builds full-context source states. The decoder builds prefix-only target states. Cross-attention then lets every target state query the completed source. Masks control visibility within these attention operations. The surrounding [[transformer]] architecture also decides which operations and blocks are present.

## Computational cost

For self-attention, the logical score matrix contains $n^2$ query-key pairs. Computing their dot products and value-weighted sums costs $O(n^2d)$ arithmetic per layer for model width $d$. A straightforward implementation also materializes the $n\times n$ weights for each head and retains enough intermediate state for backpropagation, which creates a quadratic memory cost.

:::example Explicit score storage at long context
At sequence length $n=8192$ with $16$ heads, explicitly stored score matrices contain $16\times8192^2\approx1.07$ billion values. That is about 4.3 GB in 32-bit precision before batching. A batch of 32 would require roughly 137 GB per layer for those matrices alone.
:::

Memory-efficient exact-attention kernels can tile the computation and avoid storing the complete score matrix in high-bandwidth memory. They greatly reduce the naive memory bill, but the standard dense operation still compares all $n^2$ pairs and therefore retains quadratic arithmetic. At autoregressive generation time, a different inefficiency dominates: recomputing keys and values of the fixed prefix. The [[kv-cache]] owns that inference-time optimization.

One attention distribution provides one retrieval channel per query. [[multi-head-attention]] adds several channels with independent projections, while [[transformer]] describes how those attention sublayers fit into a complete block.
