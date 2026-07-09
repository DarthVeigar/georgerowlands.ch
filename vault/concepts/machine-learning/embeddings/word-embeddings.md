---
title: Word embeddings
type: concept
created: 2026-06-24
updated: 2026-06-24
tags: [embeddings, theory, linear-algebra]
status: draft
sources: ["[[word2vec-2013]]", "[[word2vec-phrases-2013]]", "src:82e4796082"]
---

# Word embeddings

A word embedding maps each word to a dense vector of real numbers, chosen so that distances and directions in the vector space mirror relationships in meaning and grammar. It is the most basic example of a learned latent representation: the model is handed only raw text, yet the geometry it discovers places similar words near each other.

## From atomic symbols to dense vectors

Classic NLP treats a word as an index into a vocabulary $\mathcal{V}$ of size $V = |\mathcal{V}|$. The word $w$ is encoded as a one-hot vector $\mathbf{e}_w \in \{0,1\}^V$, all zeros except a single one. Any two distinct one-hot vectors are orthogonal and equidistant: $\mathbf{e}_{\text{cat}}^\top \mathbf{e}_{\text{dog}} = 0$, exactly as for $\mathbf{e}_{\text{cat}}$ and $\mathbf{e}_{\text{car}}$. The encoding carries no notion of similarity, and its dimension grows with the entire vocabulary.

An embedding replaces that one-hot code with a learned dense vector $\mathbf{v}_w \in \mathbb{R}^d$, where the embedding dimension $d$ (often 100 to 1000) is far smaller than $V$ (often $10^5$ to $10^6$). Stack every word vector as a row of an embedding matrix $\mathbf{E} \in \mathbb{R}^{V \times d}$. Looking a word up is then just

$$
\mathbf{v}_w = \mathbf{E}^\top \mathbf{e}_w,
$$

the row of $\mathbf{E}$ selected by the one-hot index. The entries of $\mathbf{E}$ are model parameters: training nudges them until the geometry reflects how words are used. The $d$ coordinates are not designed by hand, they are latent factors the model infers from data, which is why these vectors are called a latent representation.

## The distributional hypothesis

Why can such vectors be learned from unlabeled text? Because of the distributional hypothesis: words that occur in similar contexts tend to have similar meanings ("you shall know a word by the company it keeps"). Train a model to predict a word from its neighbours, or its neighbours from the word, and two words that fit the same contexts must be given similar vectors to keep the loss low. Meaning is squeezed out of co-occurrence statistics alone. This is the principle [[word2vec]] turns into a concrete training objective, and the same principle underlies [[language-modeling]].

## What the space captures

Two kinds of structure emerge in a well-trained embedding space.

**Similarity as distance.** Closeness is read off with cosine similarity, which compares the angle between two vectors and ignores their lengths:

$$
\cos(\mathbf{u}, \mathbf{v}) = \frac{\mathbf{u}^\top \mathbf{v}}{\lVert\mathbf{u}\rVert_2 \, \lVert\mathbf{v}\rVert_2}.
$$

A word vector's nearest neighbours are typically its synonyms, its inflected forms, and words from the same topic.

![Color-coding each word vector's values (red high, blue low) makes similarity visible: "Man" and "Woman" share far more cells with each other than either does with "king".|520](../../../assets/word-embeddings/word-vectors-colored.png)

:::example Cosine similarity works in any number of dimensions
The vector idea is not special to words. A Big Five personality test scores a person on five traits, giving a 5-D personality vector, and you can measure how similar two people are with the same cosine similarity, even though five dimensions can no longer be drawn as an arrow.

![Two five-dimensional personality vectors compared by cosine similarity.|420](../../../assets/word-embeddings/personality-cosine.png)

You get value from the representation without knowing what any single dimension "means". Word vectors are the same trick with hundreds of dimensions: the coordinates are individually uninterpretable, yet the angle between two whole vectors tracks how related the words are.
:::

**Analogy as direction.** More surprisingly, a relationship tends to appear as a roughly constant offset vector. The step from *man* to *woman* is about the same vector as the step from *king* to *queen*, so "make it female" is a single direction shared across many word pairs. That makes analogies solvable by vector arithmetic: to answer "man is to woman as king is to ?", compute

$$
\mathbf{v}_{\text{king}} - \mathbf{v}_{\text{man}} + \mathbf{v}_{\text{woman}}
$$

and return the nearest word vector by cosine, which turns out to be $\mathbf{v}_{\text{queen}}$.

![Four word vectors forming a parallelogram: man to woman and king to queen are the same offset, so king minus man plus woman lands on queen.](../../../assets/word2vec-2013/analogy-parallelogram.svg)

:::proof Why the arithmetic works
Suppose each vector decomposes approximately into independent attribute directions, for instance a "royalty" direction $\mathbf{r}$ and a "gender" direction $\mathbf{g}$ added to some base:

$$
\mathbf{v}_{\text{king}} \approx \mathbf{b} + \mathbf{r} + \mathbf{g}_{\text{m}}, \quad
\mathbf{v}_{\text{man}} \approx \mathbf{b} + \mathbf{g}_{\text{m}}, \quad
\mathbf{v}_{\text{woman}} \approx \mathbf{b} + \mathbf{g}_{\text{f}}.
$$

Then $\mathbf{v}_{\text{king}} - \mathbf{v}_{\text{man}}$ cancels the base and the gender term, leaving the royalty direction $\mathbf{r}$; adding $\mathbf{v}_{\text{woman}}$ gives $\mathbf{b} + \mathbf{r} + \mathbf{g}_{\text{f}} \approx \mathbf{v}_{\text{queen}}$. Subtraction isolates the dimension a pair differs on, and the same offset transfers to any other word.
:::

This linear structure is not just a schematic. Project real skip-gram vectors down to two dimensions and the country-to-capital offset is visibly the same arrow for every pair:

![Two-dimensional PCA projection of skip-gram country and capital-city vectors; every country-to-capital displacement points the same way. Figure from [[word2vec-phrases-2013]].](../../../assets/word2vec-phrases-2013/countries-pca.png)

The same vectors also show additive compositionality: summing word vectors roughly combines their meanings, so vec("Russian") + vec("river") lands near vec("Volga River"), and vec("German") + vec("airlines") near vec("Lufthansa"). [[word2vec-phrases-2013]] explains this from the training objective, since a word vector encodes the distribution of contexts the word predicts, and adding two vectors favours words that fit both context distributions at once.

A single space holds many such directions at once: singular to plural, present to past, country to capital. So one word can be similar to others along several distinct axes, the "multiple degrees of similarity" that [[word2vec-2013]] set out to capture and measured with its semantic-syntactic analogy test set.

## Where embeddings sit in a model

An embedding is usually the first layer of a network: a lookup table from token id to vector, trained jointly with everything stacked above it. The feedforward neural net language model learned word vectors as a by-product of [[language-modeling]]; [[word2vec]] strips the model down so the vectors can be learned directly and cheaply. Not every method predicts: [[glove]] instead fits vectors to global co-occurrence counts, reaching a similar space from corpus statistics. In a [[transformer]] the same mechanism appears as the token embedding at the bottom of the stack, over [[byte-pair-encoding]] subword units and combined with [[positional-encoding]]. Everything later in this wiki that talks about a "representation" or a "latent space" is a descendant of this idea.
