---
title: Recursive neural networks
type: concept
created: 2026-07-11
updated: 2026-07-11
tags: [architecture, embeddings, theory]
status: draft
sources: ["src:da59f9489c"]
---

# Recursive neural networks

A **recursive neural network** applies the same learned composition function repeatedly over a tree. Leaves hold representations of atomic inputs such as words. Every internal node combines its children into a representation of a larger constituent, so the root represents the whole phrase or sentence.

![A shared composition module combines word embeddings bottom-up along a parse tree until the root represents the complete phrase.|620](../../../assets/recursive-neural-networks/tree-composition.svg)

For a binary tree, let $\mathbf{h}_\ell$ and $\mathbf{h}_r$ be the left and right child vectors. A parent representation is

$$
\mathbf{h}_p
= \phi\!\left(
\mathbf{W}
\begin{bmatrix}
\mathbf{h}_\ell \\
\mathbf{h}_r
\end{bmatrix}
+ \mathbf{b}
\right),
$$

where $\mathbf{W}$ and $\mathbf{b}$ are shared across every node and $\phi$ is a nonlinearity. At a leaf for word $w$, the vector comes from a [[word-embeddings|word embedding]] $\mathbf{h}_w = \mathbf{E}^\top\mathbf{e}_w$.

## Composition follows structure

A flat model with five input slots can only process five words. Recursive composition removes that fixed-width restriction. The same function combines two words, two phrases, or a word and a phrase, so it can process any tree size with one parameter set.

:::example Building a sentence bottom-up
Consider the bracketing “((the cat) (sat (on (the mat))))”.

The network first combines *the* and *cat* into a noun-phrase vector. It separately combines *the* and *mat*, then joins that result with *on*. Repeating the same operation eventually produces one root vector for the entire sentence.

The tree matters. Combining *not* with *good* before joining the rest of a review can represent the local negation directly. A different tree exposes different constituents to the composition function.
:::

The tree can come from a parser or be learned jointly with the task. A task head may read only the root, or it may make a prediction at every node. Recursive sentiment models use the latter approach: each phrase receives a sentiment label, which lets the model distinguish a positive clause inside an overall negative sentence.

## Recursive is not recurrent

The similar names hide different computational graphs.

| Architecture | Shared structure | Information path | Natural input |
| --- | --- | --- | --- |
| Recursive network | Tree | Children to parent | Parse trees and other hierarchies |
| [[recurrent-neural-networks|Recurrent network]] | Chain over time | Previous state to next state | Ordered sequences |

A chain is a special kind of tree, so the underlying idea of weight sharing is related. The inductive biases are not the same. A recurrent model privileges left-to-right or bidirectional order. A recursive model privileges an explicit hierarchy and can connect two distant words through a short path if they form one constituent.

## Reconstructing and translating

An encoder that repeatedly merges children compresses a variable-size sentence into a fixed-size vector. One can add a disassociation module $D$ that tries to reconstruct both children from their parent:

$$
\begin{bmatrix}
\widehat{\mathbf{h}}_\ell \\
\widehat{\mathbf{h}}_r
\end{bmatrix}
= D(\mathbf{h}_p).
$$

Training can combine a task loss with a reconstruction loss between the true and reconstructed children. If the root retained all relevant information, decoding it recursively could recover the sentence. A bilingual version can encode an English phrase and decode a French phrase, turning the latent vector into a shared sentence representation.

This goal is difficult because a fixed-size vector is an information bottleneck and natural-language meaning permits many valid surface forms. Later encoder-decoder [[recurrent-neural-networks|RNNs]] made this idea practical for translation, and [[attention]] removed the requirement that every source detail pass through one root vector. The [[transformer]] then replaced the recurrence while keeping the encoder-decoder interface.

## Strengths and limitations

Recursive networks make syntax an explicit architectural prior and create representations at every constituent. They work well when reliable trees are available and when the task follows hierarchical composition.

Their main cost is dependence on tree structure. External parses can be wrong, dynamic batching is awkward, and a single binary composition function may discard word order or fine detail. Sequential and attention-based models became more common because they learn directly from token order and scale more efficiently, but recursive networks remain a clear example of [[representation-learning|representation learning through structured composition]].
