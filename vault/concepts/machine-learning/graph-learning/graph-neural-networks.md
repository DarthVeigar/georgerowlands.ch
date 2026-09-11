---
title: Graph Neural Networks
type: concept
created: 2026-09-11
updated: 2026-09-11
tags: [training, embeddings, math]
status: draft
sources: ["src:4fec85112d"]
---

# Graph Neural Networks

> Learn what to send to your neighbours, instead of fixing it in advance.

[[node-embeddings|Shallow node embeddings]] are a lookup table, and that has three consequences, all of them limiting:

- **the parameters grow with the graph.** One vector per node, nothing shared between them, so nothing learned about one node informs another;
- **they are transductive.** The embedding of a node that was not present during training does not exist, and there is no way to produce one. A new user joining the network cannot be scored without retraining;
- **node features are ignored.** Whatever is known about a node beyond its position in the graph is thrown away.

A **deep graph encoder** fixes all three by computing an embedding from a node's neighbourhood rather than storing one.

## The obvious approach, and why it fails

The tempting move is to feed the graph to an ordinary network: take a node's row of the adjacency matrix, concatenate its feature vector, and put that into a fully connected layer.

Three things go wrong, and the third is the deepest.

- the input layer has $|V|$ units, one per node, so the model is enormous and grows with the graph;
- a model trained on one graph cannot be applied to a graph of a different size, since the input dimension is fixed;
- **the adjacency row depends on the node ordering.** Relabel the nodes and every input vector permutes, but the graph is unchanged. A model that is sensitive to the labelling is learning something the data does not contain.

That last point is the design constraint everything else follows from. Whatever a graph model computes must be **permutation invariant**: the answer must not depend on the order the neighbours happen to be listed in.

:::note Nodes without features
If a node has no features, use a one-hot encoding of its identity, or a constant vector of ones. The constant is the more useful default, since it keeps the model inductive, and the one-hot reintroduces the dependence on $|V|$.
:::

## Convolution on a graph

The generalization that works is borrowed from images. A convolutional layer computes each output pixel from a **patch** of its neighbours, with the same weights at every position. The graph analogue takes a node's patch to be its neighbours, and shares the weights across all nodes.

The differences are what make it interesting. An image patch is a fixed grid, always the same size and always in the same arrangement; a graph neighbourhood is of arbitrary size and has no ordering, so "slide a window across" has no meaning. What survives is the shape of the idea: **a node aggregates information from its neighbours** into a new representation, and the aggregation is learned.

Every node therefore defines its **own computation graph**, unrolled from its own neighbourhood: its neighbours feed into it, their neighbours feed into them, and so on. Different nodes have differently shaped computation graphs, which is exactly why the parameters must be shared across them, and why sharing them is what makes the model inductive.

**Depth is hops.** A $K$-layer model lets information travel $K$ edges, so layer $k$'s representation of a node summarizes its $k$-hop neighbourhood. The layer-$0$ representation is the node's own feature vector; the last layer's output is its embedding.

The aggregation must be **order invariant**, which rules out anything that reads the neighbours as a sequence and leaves the symmetric functions: sum, mean, max. The simplest working choice is to average the neighbours, transform, and pass through a nonlinearity:

$$
h_v^{(k+1)} = \sigma\!\left( W_k \sum_{u \in N(v)} \frac{h_u^{(k)}}{|N(v)|} \;+\; B_k\, h_v^{(k)} \right)
$$

with $h_v^{(k)}$ the embedding of $v$ at layer $k$, $\sigma$ a nonlinearity, and $W_k$, $B_k$ shared by every node in the layer. This is a **graph convolutional network**.

:::warning Two things wrong in the source's version
The source places the self term inside the sum, writing $\sum_{u \in N(v)}\{h_u^{(k)}/|N(v)| + B_k h_v^{(k)}\}$, which adds the node's own contribution once per neighbour and scales it by the degree. It belongs outside, added once.

It also calls $B_k$ "the bias matrix". It is not a bias; it is a second weight matrix applied to the node's *own* previous embedding. A bias would be an additive constant with no input attached.
:::

:::info Why the self term is there at all
The source asks: "Why do we add the node embedding to the sum? Residual connection, self-transformation?"

Self-transformation. Without it, $h_v^{(k+1)}$ depends only on $v$'s neighbours and not on $v$, so a node's own features and its own previous representation are discarded at every layer, and after $K$ layers nothing of the node itself survives. Keeping a separate matrix $B_k$ for the self term also lets the model weigh "what I am" against "who I know" rather than forcing the node to be one more neighbour of itself.

It is closely related to a [[residual-connections|residual connection]] in effect, since both give a signal a path that skips the mixing, but it is a learned transformation rather than an identity shortcut.
:::

The whole layer can be written in matrix form over all nodes at once, which is how it is implemented: a sparse matrix product with the (normalized) adjacency matrix, plus a dense product for the self term.

## What this buys

**Parameter sharing** means the number of parameters depends on the feature and hidden dimensions, not on $|V|$.

**Inductive generalization** follows from it. The same weights applied to a node that did not exist at training time produce an embedding for it, because the model computes from the neighbourhood rather than looking the node up. The same weights can be applied to an entirely different graph.

**Features are used**, since they are the layer-$0$ input.

Training goes either way. **Supervised**: attach a head to the final embeddings and train against node labels, which is the direct competitor to [[collective-classification]]. **Unsupervised**: train so that connected nodes have similar embeddings, recovering the node-embedding objective with a deep encoder in place of the lookup table.

:::note GraphSAGE
The source asks twice where GraphSAGE fits, once next to its notes on classical message passing and once at the end.

Not there: the label-propagation methods on [[collective-classification]] are the classical, non-learned predecessors. GraphSAGE is a generalization of the layer above. It replaces the fixed mean with a choice of **aggregator**, mean, pooling or an LSTM over a sampled neighbourhood, and **concatenates** the self representation with the aggregated one instead of adding them. It also samples a fixed number of neighbours per layer rather than using all of them, which bounds the cost on high-degree nodes.

The paper's own emphasis, and its name, is on the inductive setting: it is the framing of these models as producing embeddings for unseen nodes, rather than a different mechanism.
:::
