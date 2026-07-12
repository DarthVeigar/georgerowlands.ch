---
title: Representation learning
type: concept
created: 2026-07-11
updated: 2026-07-11
tags: [theory, embeddings, training]
status: draft
sources: ["src:da59f9489c"]
---

# Representation learning

**Representation learning** trains a model to transform raw input into features that make useful structure easier to express. If an encoder $h_{\boldsymbol{\psi}}$ maps an input $\mathbf{x}$ to a latent vector

$$
\mathbf{z} = h_{\boldsymbol{\psi}}(\mathbf{x}),
$$

then a task module $g_{\boldsymbol{\phi}}$ acts on $\mathbf{z}$ rather than directly on $\mathbf{x}$. Training the composed model

$$
f_{\boldsymbol{\theta}}(\mathbf{x})
= g_{\boldsymbol{\phi}}\!\left(h_{\boldsymbol{\psi}}(\mathbf{x})\right)
$$

learns both the decision rule and the coordinates in which that rule is simple. [[word-embeddings]] are the clearest example: words begin as unrelated ids, but training arranges them in a space whose neighborhoods and directions reflect how the words are used.

![Text, images, and another language pass through separate encoders into an aligned latent space, which several downstream tasks can reuse.|760](../../../assets/representation-learning/latent-space.svg)

## Universality is not generalization

A universal approximator can represent any function in a broad class if it has enough capacity. That statement says little about whether training will find a useful function or whether the result will behave sensibly on unseen inputs.

:::proof A lookup table is universal on binary inputs
For an input $\mathbf{x} \in \{0,1\}^n$, there are only $2^n$ possible inputs. A hidden layer can contain one unit for each possible bit pattern, with that unit active only on its assigned pattern. The output weights can then store an arbitrary answer for every input.

This construction represents every function on the finite input space, but it needs exponentially many hidden units and shares no information between nearby cases. It memorizes instead of discovering structure.
:::

The practical question is therefore not only what functions a network can represent. It is which solutions its architecture, objective, data, and optimization make easy to learn. A good representation supplies an **inductive bias**: inputs that should behave similarly become close or share features, so evidence about one case constrains many related cases.

## A proxy objective can create useful geometry

The training target need not describe the representation we ultimately want. Consider a model that decides whether a five-word sequence came from real text or was corrupted by replacing one word. Each word passes through an embedding matrix, and a classifier reads the five resulting vectors.

The loss only rewards correct real-versus-corrupted predictions. It never directly asks for synonyms to be close or for grammatical relationships to form consistent directions. Those properties can still emerge because they make the prediction problem easier. If replacing *few* with *several* usually preserves whether a phrase looks plausible, assigning similar vectors to those words lets the classifier reuse the same evidence.

This creates combinatorial generalization. A model cannot observe every possible sentence, but it can observe each word in enough contexts to learn neighborhoods and directions. It can then handle new combinations because a sentence with several familiar substitutions moves only a moderate distance in representation space. [[language-modeling]], masked-token prediction, and contrastive objectives use different targets, but they follow the same pattern: solve a proxy task that forces the encoder to retain reusable structure.

## Reuse and alignment

Learned representations support two complementary forms of reuse.

| Pattern | What remains shared | Example |
| --- | --- | --- |
| One input type, several tasks | The encoder | Reuse text features for tagging, parsing, and classification. |
| Several input types, one space | The latent geometry | Align two languages or align images with word vectors. |

The first pattern is [[transfer-learning]]. Pretraining learns $h_{\boldsymbol{\psi}}$ on a data-rich source task. A target task then freezes or finetunes that encoder and learns a new head. The source labels themselves are not transferred. What transfers is a coordinate system that exposes useful regularities.

The second pattern uses separate encoders but encourages their outputs to agree on paired **anchors**. For bilingual embeddings, translated word pairs anchor two language spaces. If each monolingual space already places similar words in similar arrangements, aligning enough anchors can also align unseen translation pairs.

The same idea crosses modalities. An image encoder can be trained to place a dog image near the vector for *dog*. At test time, an image from an unseen class may still land near the corresponding word vector because visual and linguistic similarity have been aligned. This is an early form of **zero-shot learning**: the label has no training images, but its semantic representation tells the model where it belongs.

## Composition builds larger representations

A word vector represents one symbol, while most tasks need phrases, sentences, images, or documents. Larger representations arise by composing smaller ones:

- [[recursive-neural-networks]] combine child representations along a tree.
- [[recurrent-neural-networks]] update a state along a sequence.
- A [[transformer]] lets every token representation exchange information through [[attention]].

All three architectures learn a function that turns local representations into contextual ones. Their structural biases differ, but their goal is the same: preserve the information a downstream objective needs while discarding distinctions that do not help.

## Limits of the representation view

A latent space is not a neutral map of reality. It reflects the objective, training distribution, model capacity, and similarity measure. Useful regularities can coexist with social biases, frequency artifacts, and missing distinctions. Linear analogies are striking evidence of structure, but they are approximate and do not establish that every concept occupies a single interpretable direction.

Representation learning explains how optimization can produce reusable internal structure. It does not by itself guarantee that the structure is complete, causal, fair, or robust outside the training distribution.
