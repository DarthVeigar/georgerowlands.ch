---
title: Collective Classification
type: concept
created: 2026-09-11
updated: 2026-09-11
tags: [probability, training, theory]
status: draft
sources: ["src:4fec85112d"]
---

# Collective Classification

> Some nodes are labelled. Label the rest.

A network of accounts where a few are known to be fraudulent and a few are known to be legitimate, and the rest are unknown. The labels could be predicted one node at a time from each node's own features, ignoring the graph, but that throws away the most useful thing available: **who is connected to whom**.

This is a semi-supervised problem on a partially labelled graph, and the methods here predate [[graph-neural-networks]] while sharing their central assumption.

## Why the graph helps

**Collective classification** is the name for predicting all the unknown labels *together* rather than independently, and it rests on the observation that network structure correlates with node labels. Three mechanisms produce that correlation, and they are worth keeping distinct because they point in opposite causal directions:

- **homophily**: nodes with the same label tend to connect. Football fans befriend football fans. Birds of a feather flock together;
- **influence**: connections change labels. A football fan turns their friends into football fans;
- **guilt by association**: whatever the mechanism, a node adjacent to a fraudster is more likely to be a fraudster.

Homophily says the label came first and the edge followed; influence says the edge came first and the label followed. For prediction either will do, since both make a neighbour's label informative, but they are not the same claim and only one of them licenses an intervention.

So a node's label depends on three things: its own features, its neighbours' labels, and its neighbours' features. The methods below differ in which of the three they actually use.

## The shape of all three methods

Each one is an iterative procedure in three parts:

1. a **local classifier** assigns initial labels from each node's own features, $P(y_v \mid x_v)$. Applied once, at the start, and it does not use the network at all;
2. a **relational classifier** revises a node's label from its neighbourhood, $P(y_v \mid \{y_u : u \in N(v)\})$;
3. **collective inference** applies the relational classifier repeatedly until the labels stop changing.

Underneath is a first-order Markov assumption: a node's label depends on its neighbours and, given them, on nothing further away. Influence still travels further than one hop, but it does so by propagating through the iterations rather than by appearing in the model.

None of these methods is guaranteed to converge.

## Relational classification

The simplest instance. A node's class probability is the **weighted average** of its neighbours':

$$
P(y_v = c) = \frac{1}{\sum_{u \in N(v)} w_{vu}} \sum_{u \in N(v)} w_{vu}\, P(y_u = c)
$$

where $w_{vu}$ weights the edge. Initialize labelled nodes at their ground truth and unlabelled nodes at the uniform distribution, $0.5$ each for two classes, and iterate.

:::warning The source's formula averages the node with itself
It writes $P(y_v = c)$ on both sides, inside the sum as well as outside. The summand has to be $P(y_u = c)$, the *neighbour's* probability, or the update says nothing and propagates nothing.
:::

Two limitations, both real: it does not converge in general, and it **ignores node features entirely**, using only the graph and the labels on it.

:::info Update order matters
The source raises this and leaves it unresolved: nodes can be updated in index order, at random, by degree, and "not better to do them all at the same time???"

Both disciplines are used and they behave differently. **Synchronous** updates compute every new label from the old ones and swap at the end of a round; this is a clean fixed-point iteration and is prone to oscillating between two states. **Asynchronous** updates write each new label immediately, so later nodes in the same sweep see earlier updates; information travels further per sweep and oscillation is rarer, at the cost of making the result depend on the order. Convergence is not guaranteed either way, which is why a node whose label stops changing is simply left alone and the process is stopped when nothing changes at all.
:::

## Iterative classification

The fix for the second limitation is to use the features.

Each node has a feature vector $x_v$ and a label $y_v$. Build a **summary** $z_v$ of the neighbourhood's labels: a histogram of neighbouring labels, the most common one, the count of the most common one, whatever suits. Then train two classifiers:

- $\phi_1(x_v)$, predicting the label from the node's own features;
- $\phi_2(x_v, z_v)$, predicting the label from the features *and* the neighbourhood summary.

Training uses whatever labelled nodes are available. At inference, $\phi_1$ sets the initial labels everywhere, each $z_v$ is computed from them, $\phi_2$ re-predicts, and the loop repeats until the labels settle.

The structure is the same three-part procedure as before, with $\phi_1$ as the local classifier and $\phi_2$ as the relational one. What changed is that the relational classifier is *learned*, and it can weigh the neighbourhood against a node's own evidence rather than being forced to average.

## Belief propagation

The third method is a **message passing** algorithm, and it is the one that most directly anticipates [[graph-neural-networks]].

> A node listens to the incoming messages from its neighbours, updates its belief, and sends messages to its neighbours.

The mechanic is easiest to see on a task with no uncertainty in it. To count the nodes of a path graph, each node passes along "what I received, plus one", and the count arrives at the far end. On a tree, start at the leaves and work toward the root. In both cases each node does something purely local, and the global answer assembles itself.

For classification the messages carry distributions instead of counts, and two ingredients define the model:

- the **prior belief** $\psi(y_v)$, a node's own estimate of its label from its features alone;
- the **label-label potential** $\phi_{uv}(y_u, y_v)$, which scores how compatible it is for $u$ to have label $y_u$ while its neighbour $v$ has $y_v$. This is where homophily is written down: for a homophilous network the diagonal entries are large.

A message from $u$ to $v$ is $u$'s belief about $v$'s label, formed from $u$'s prior, the potential, and every message $u$ received *except* the one from $v$. Excluding it is what stops a node's own opinion echoing back and reinforcing itself. A node's belief is then its prior multiplied by all incoming messages, normalized.

:::note What the potential is
The source describes $\phi_{uv}(y_u, y_v)$ as "the probability of node $u$ having label $y_u$ and node $v$ having label $y_v$". It is not a probability and does not have to sum to one: it is a non-negative compatibility score, and the joint distribution is proportional to the product of all the potentials and priors. The normalizing constant is exactly the quantity that is expensive, which is why the algorithm passes messages rather than computing it.

The source marks this section "The above is very weird. I don't understand it." The description above is written here, and the remaining detail, the message update equation and its derivation, is left open.
:::

On a **tree**, one sweep from the leaves to the root and back computes the exact marginals. Real graphs have cycles, which breaks the derivation entirely: a message can travel around a loop and return as apparent independent evidence for a belief it came from. Running the algorithm anyway is called **loopy belief propagation**, it has no convergence guarantee, and it works well often enough to be standard practice.

## Where this leads

All three methods share a shape: every node computes something local, passes it to its neighbours, and repeats. What they lack is any *learned* notion of what to send or how to combine what arrives, which is precisely what a graph neural network adds.
