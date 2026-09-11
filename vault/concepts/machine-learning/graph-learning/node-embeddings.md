---
title: Node Embeddings
type: concept
created: 2026-09-11
updated: 2026-09-11
tags: [embeddings, training, math]
status: draft
sources: ["src:adf2e3f20a", "src:7cc55d1338"]
---

# Node Embeddings

> Nodes that are close in the graph should be close in the embedding space.

A [[graphs|graph]] is not something a neural network can consume. The aim here is to map each node to a vector such that the geometry of the vectors reflects the structure of the graph, after which any ordinary model can be run on top: classification, clustering, [[link-prediction]].

## Encoder and decoder

The framing is a pair of maps.

- the **encoder** takes a node to its embedding, $\mathrm{ENC}(u) = \mathbf{z}_u$;
- the **decoder** takes a pair of embeddings to a predicted similarity, usually the dot product $\mathbf{z}_u^\top \mathbf{z}_v$.

Training makes the decoded similarity match a similarity defined on the graph, so the whole design reduces to one question: **what does it mean for two nodes to be similar?**

The simplest encoder is a **lookup table**: an embedding matrix with one row per node, learned directly. There is no computation in the encoder at all, only storage, which is both why it is easy and why it does not scale. The matrix is $|V| \times d$, growing with the graph, and it learns nothing that transfers to a node it has not seen. Those limits are what [[graph-neural-networks]] exist to fix.

:::info Why a dot product, and not cosine similarity
The source asks. The dot product $\mathbf{z}_u^\top \mathbf{z}_v$ keeps magnitude, so a node can express "similar to many things" by having a long vector, and the probabilistic objectives below feed it directly into a softmax, which expects an unbounded score. Cosine similarity divides magnitude out, which is what you want when comparing two vectors *by direction alone*, and is the usual choice at retrieval time. Training with dot products and querying with cosine is a common and coherent combination.
:::

Note what this does and does not use. The embeddings come from the **structure** only, not from any node features, and no labels are involved, so the training is unsupervised and the embeddings are task-independent: learn once, use for whatever comes next.

## Similarity by random walk

Candidate definitions of "similar" run from crude to useful: nodes that are linked, nodes that share neighbours, nodes with similar surroundings. The last is the interesting one, and **random walks** are how it is made computable.

The analogy driving it is direct:

| Text | Graph |
| --- | --- |
| sentence | random walk |
| word | node |
| similar contexts mean similar words | similar contexts mean similar nodes |

So run short random walks from each node, treat each walk as a sentence, and hand the result to the [[word2vec|skip-gram]] model, which is trained to predict the context around a token given the token. That is **DeepWalk**.

:::note Skip-gram, not CBOW
The source asks. DeepWalk uses skip-gram, predicting the surrounding walk from the node, which is the form that works better for infrequent items, and most nodes in a large graph are infrequent.
:::

Write $N_R(u)$ for the **multiset** of nodes visited by walks from $u$ under strategy $R$. A multiset, not a set, because a node visited on three separate walks is three times the evidence. The objective is to maximize the log-likelihood of that neighbourhood given the node's embedding:

$$
\max_{\mathbf{z}} \sum_{u \in V} \sum_{v \in N_R(u)} \log P(v \mid \mathbf{z}_u)
$$

with the model probability given by a softmax over the dot products,

$$
P(v \mid \mathbf{z}_u) = \frac{\exp(\mathbf{z}_u^\top \mathbf{z}_v)}{\sum_{w \in V} \exp(\mathbf{z}_u^\top \mathbf{z}_w)}
$$

The softmax turns a vector of scores into a distribution summing to one, a smooth stand-in for taking the maximum.

:::warning $N_R(u)$ is what the walks visited, not a ball
The source reads it as "if we use a random walk of length 10, then $N_R(u)$ is the set of nodes that are within 10 hops of node $u$". Those are different things. A ball of radius $10$ is most of a typical graph, and enumerating it is exactly the cost the walks exist to avoid. $N_R(u)$ contains only the nodes the sampled walks actually stepped on, with multiplicity, which is a small biased sample of that ball, biased toward nodes that are easy to reach. That bias is the signal.
:::

### Where the efficiency comes from

The source asks a sharp question and does not answer it: if the lookup table is still $|V| \times d$, in what sense are random walks efficient?

Not in the parameter count, which is unchanged. Two other places:

- the **similarity matrix is never formed**. Defining similarity by a walk means sampling from it, so the $|V|^2$ pairwise similarities are never computed or stored;
- the **normalizer is approximated**. The softmax denominator sums over every node, so the objective as written is $O(|V|^2)$ per pass. Replacing it with [[negative-sampling|negative sampling]], a handful of random non-neighbours per positive pair, drops the cost per term to a constant. This is the same fix, for the same reason, as in word2vec.

One small thing that is easy to get wrong when implementing this: the walk may step back to where it came from. Nothing forbids it, and forbidding it changes the distribution.

## node2vec

DeepWalk's walk is **unbiased**: at each step it chooses uniformly among the neighbours. **node2vec** keeps everything else and biases the walk, which lets one model interpolate between two different notions of similarity.

The walk is **second order**: the next step depends on both the current node and the one before it, so the walk remembers where it came from. Two parameters control it:

- $p$, the **return** parameter, governs how likely the walk is to step straight back;
- $q$, the **in-out** parameter, governs whether it prefers nodes at the same distance from the previous node or nodes further out.

Small $q$ pushes the walk outward, exploring like a [[depth-first-search|depth-first search]] and capturing *structural* roles at a distance. Large $q$ keeps it local, exploring like a [[breadth-first-search|breadth-first search]] and capturing tightly knit communities. Which is right depends entirely on the downstream task, which is the point of exposing it as a knob.

:::note LINE
The source has a `## LINE` heading with nothing under it. Left open.
:::

## Embedding a whole graph

Sometimes the object to embed is the entire graph, or a subgraph: classifying molecules, for instance, where each molecule is a graph.

**Aggregate the node embeddings.** Sum or average them. Crude, and it was used successfully for molecule classification in 2016, which is worth remembering before reaching for something complicated.

**Add a virtual node.** Introduce one extra node connected to every node in the graph or subgraph to be embedded, run node embedding as usual, and take the virtual node's vector as the graph's. It aggregates by construction.

**Use anonymous walks.** Replace the node identities in a walk by the order of first appearance, so $A \to B \to A$ and $A \to C \to A$ both become $1 \to 2 \to 1$. The walk is now agnostic to which nodes it touched and records only the *shape* of the traversal, which is what makes walks comparable across different graphs.

The number of distinct anonymous walks of a given length is fixed and small: there are $5$ of length $3$, namely $1212$, $1213$, $1231$, $1232$ and $1234$. So a graph can be represented as a **bag of anonymous walks**, a vector of length $5$ in that case, counting how often each shape occurs, normalized into a distribution. Alternatively the anonymous walks can themselves be embedded and learned rather than counted.

:::note How many walks to sample
The source notes that the number of walks needed to estimate that distribution follows "a formula with epsilon and delta", the usual sample-complexity bound for estimating a distribution to accuracy $\varepsilon$ with confidence $1 - \delta$, and does not write it down. Left open.
:::

## The matrix factorization view

There is a second way to arrive at the same place, and the source raises it at the end of its [[pagerank|PageRank]] notes.

Drop random walks and define similarity as bluntly as possible: two nodes are similar if they are **connected**. The similarity matrix is then the adjacency matrix $\mathbf{A}$ itself, and the objective is to make $\mathbf{z}_u^\top \mathbf{z}_v$ match $A_{uv}$, that is

$$
\mathbf{A} \approx \mathbf{Z}^\top \mathbf{Z}
$$

which is exactly a low-rank [[singular-value-decomposition|matrix factorization]] of the adjacency matrix. The embedding dimension is the rank.

This is not a separate family of methods so much as a second description of the same one. Both DeepWalk and node2vec can be shown to be implicitly factorizing a matrix built from the graph; the walks change *which* matrix, not the fact that one is being factorized. It also explains the scaling limit from a different direction: a factorization has one vector per row, so there is nothing to apply to a row that was not there during training.
