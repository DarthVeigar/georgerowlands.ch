---
title: Word embeddings
type: concept
created: 2026-06-24
updated: 2026-07-12
tags: [embeddings, theory, linear-algebra]
status: draft
sources: ["[[word2vec-2013]]", "[[word2vec-phrases-2013]]", "src:82e4796082", "src:da59f9489c", "src:8c138bbe68"]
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

In practice a framework implements $\mathbf{E}^\top \mathbf{e}_w$ as a **lookup**: the token id indexes straight into the row of $\mathbf{E}$, skipping the wasteful multiply against a mostly-zero one-hot vector. The two are exactly equivalent, so the embedding layer is just an efficient one-hot encoding followed by a matrix multiplication.

:::note Embeddings buy nothing in expressive power, and that is the point
The equivalence above runs deeper than an implementation detail. Suppose a model consumes symbols through some arbitrarily elaborate representation function $\mathbf{e}': \mathcal{V} \to \mathbb{R}^{R}$ and immediately projects it, as a [[recurrent-neural-networks|recurrent cell]] does with $\mathbf{V}\mathbf{e}'(y)$ or a [[transformer]] does at its input. Restricting $\mathbf{e}'$ to plain one-hot codes costs **nothing at all**.

The reason is a counting argument. However complicated $\mathbf{e}'$ is, it is a function on a finite set, so it takes at most $V$ distinct values $\mathbf{e}'(w_1), \dots, \mathbf{e}'(w_V)$. Precompute them, and stack the *already projected* results as the columns of a new matrix

$$
\mathbf{V}' = \big[\ \mathbf{V}\mathbf{e}'(w_1)\ \ \cdots\ \ \mathbf{V}\mathbf{e}'(w_V)\ \big].
$$

Since multiplying by a one-hot vector selects a column, $\mathbf{V}'\mathbf{e}_w = \mathbf{V}\mathbf{e}'(w)$ for every $w$. The one-hot model with weights $\mathbf{V}'$ computes exactly what the elaborate model computed, so no distribution is lost.

What this rules out is a whole class of hopeful explanation. Embeddings cannot be adding representational power, because there is none to add: a lookup table already reaches every function of a finite vocabulary. What they add is everything else. They carry a **prior**, so a model need not learn each word's behaviour from scratch and in isolation, which is what makes pretrained [[word2vec]] or [[glove]] vectors worth loading. They place similar words near each other **before** any task training begins, which improves conditioning and convergence. And they can be **frozen**, separating what the representation knows from what the task head learns (see [[transfer-learning]]).

So the honest claim for embeddings is about optimization and data efficiency, not capacity. It is the same distinction that [[representational-capacity]] draws for architectures.
:::

![A token id selects one row of the embedding weight matrix, the lookup $\mathbf{E}^\top \mathbf{e}_w$ in practice: ids 2, 3, 5, 1 pick rows of a 6-by-3 matrix to give the embedded vectors. Figure from Raschka, Build a Large Language Model (From Scratch), ch. 2.|560](../../../../assets/word-embeddings/token-embedding-lookup.png)

## The distributional hypothesis

Why can such vectors be learned from unlabeled text? Because of the distributional hypothesis: words that occur in similar contexts tend to have similar meanings.

> You shall know a word by the company it keeps! — J.R. Firth, 1957

Train a model to predict a word from its neighbours, or its neighbours from the word, and two words that fit the same contexts must be given similar vectors to keep the loss low. Meaning is squeezed out of co-occurrence statistics alone. This is the principle [[word2vec]] turns into a concrete training objective, and the same principle underlies [[language-modeling]].

The geometry is usually a side effect of an objective, not a set of coordinates designed by hand. This makes word embeddings a compact example of [[representation-learning]].

:::example Learning geometry from a proxy task
Take real five-word sequences and corrupt half by replacing one word at random. A classifier reads the five embeddings and predicts whether the sequence is real or corrupted.

The loss never says that synonyms should be close. That structure still helps: replacing *few* with *several* often preserves whether a phrase is plausible, so similar vectors let the classifier reuse the same decision rule. Once words with related uses occupy nearby regions, the model can generalize to combinations of words that never appeared together during training.
:::

## What the space captures

Two kinds of structure emerge in a well-trained embedding space.

**Similarity as distance.** How close two vectors count as is set by a chosen **similarity measure**. That is a design decision, not a fixed property of the space. The usual default is **cosine similarity**, which compares only the angle between two vectors and ignores their magnitudes:

$$
\cos(\mathbf{u}, \mathbf{v}) = \frac{\mathbf{u}^\top \mathbf{v}}{\lVert\mathbf{u}\rVert_2 \, \lVert\mathbf{v}\rVert_2}.
$$

Cosine is popular because a vector's length often tracks a word's raw frequency more than its meaning, so normalizing it away compares words on direction alone. But it is one option among several. The bare **dot product** $\mathbf{u}^\top\mathbf{v}$ (cosine without the normalization, and the very quantity [[word2vec]] and [[negative-sampling]] optimize) or **Euclidean distance** $\lVert\mathbf{u}-\mathbf{v}\rVert_2$ are equally valid, and different training objectives and tasks make different measures the natural one. Under whichever measure, a word vector's nearest neighbours are typically its synonyms, its inflected forms, and words from the same topic.

![Color-coding each word vector's values (red high, blue low) makes similarity visible: "Man" and "Woman" share far more cells with each other than either does with "king".|520](../../../../assets/word-embeddings/word-vectors-colored.png)

:::example Cosine similarity works in any number of dimensions
The vector idea is not special to words. A Big Five personality test scores a person on five traits, giving a 5-D personality vector, and you can measure how similar two people are with the same cosine similarity, even though five dimensions can no longer be drawn as an arrow.

![Two five-dimensional personality vectors compared by cosine similarity.|420](../../../../assets/word-embeddings/personality-cosine.png)

You get value from the representation without knowing what any single dimension "means". Word vectors are the same trick with hundreds of dimensions: the coordinates are individually uninterpretable, yet the angle between two whole vectors tracks how related the words are.
:::

**Analogy as direction.** More surprisingly, a relationship tends to appear as a roughly constant offset vector. The step from *man* to *woman* is about the same vector as the step from *king* to *queen*, so "make it female" is a single direction shared across many word pairs. That makes analogies solvable by vector arithmetic: to answer "man is to woman as king is to ?", compute

$$
\mathbf{v}_{\text{king}} - \mathbf{v}_{\text{man}} + \mathbf{v}_{\text{woman}}
$$

and return the nearest word vector by cosine, which turns out to be $\mathbf{v}_{\text{queen}}$.

![Four word vectors forming a parallelogram: man to woman and king to queen are the same offset, so king minus man plus woman lands on queen.](../../../../assets/word2vec-2013/analogy-parallelogram.svg)

The same analogy shows up in the raw coordinates. Color each vector's cells by value (red high, blue low): subtracting *man* and adding *woman* turns king's pattern into one that closely matches the real *queen* vector.

![Word-vector arithmetic in coordinates: the cells of king minus man plus woman closely match the queen vector's own cells.|540](../../../../assets/word-embeddings/king-analogy-viz.png)

The match is more than visual. Ask a model trained on real text for the words nearest to $\mathbf{v}_{\text{king}} - \mathbf{v}_{\text{man}} + \mathbf{v}_{\text{woman}}$, and *queen* comes back at the top, ahead of *throne*, *prince*, and *princess*:

![The words nearest to king minus man plus woman, ranked by cosine similarity; queen leads at 0.85, followed by throne, prince, and princess.|440](../../../../assets/word-embeddings/king-man-woman-gensim.png)

:::proof Why the arithmetic works
Suppose each vector decomposes approximately into independent attribute directions, for instance a "royalty" direction $\mathbf{r}$ and a "gender" direction $\mathbf{g}$ added to some base:

$$
\mathbf{v}_{\text{king}} \approx \mathbf{b} + \mathbf{r} + \mathbf{g}_{\text{m}}, \quad
\mathbf{v}_{\text{man}} \approx \mathbf{b} + \mathbf{g}_{\text{m}}, \quad
\mathbf{v}_{\text{woman}} \approx \mathbf{b} + \mathbf{g}_{\text{f}}.
$$

Then $\mathbf{v}_{\text{king}} - \mathbf{v}_{\text{man}}$ cancels the base and the gender term, leaving the royalty direction $\mathbf{r}$, and adding $\mathbf{v}_{\text{woman}}$ gives $\mathbf{b} + \mathbf{r} + \mathbf{g}_{\text{f}} \approx \mathbf{v}_{\text{queen}}$. Subtraction isolates the dimension a pair differs on, and the same offset transfers to any other word.
:::

This linear structure is not just a schematic. Project real skip-gram vectors down to two dimensions and the country-to-capital offset is visibly the same arrow for every pair:

![Two-dimensional PCA projection of skip-gram country and capital-city vectors; every country-to-capital displacement points the same way. Figure from [[word2vec-phrases-2013]].](../../../../assets/word2vec-phrases-2013/countries-pca.png)

The same vectors also show additive compositionality: summing word vectors roughly combines their meanings, so vec("Russian") + vec("river") lands near vec("Volga River"), and vec("German") + vec("airlines") near vec("Lufthansa"). [[word2vec-phrases-2013]] explains this from the training objective, since a word vector encodes the distribution of contexts the word predicts, and adding two vectors favours words that fit both context distributions at once.

A single space holds many such directions at once: singular to plural, present to past, country to capital. So one word can be similar to others along several distinct axes, the "multiple degrees of similarity" that [[word2vec-2013]] set out to capture and measured with its semantic-syntactic analogy test set.

## Where embeddings sit in a model

An embedding is usually the first layer of a network: a lookup table from token id to vector, trained jointly with everything stacked above it. The [[n-gram-models#the-first-neural-language-model|feedforward neural net language model]] learned word vectors as a by-product of [[language-modeling]], while [[word2vec]] strips the model down so the vectors can be learned directly and cheaply. Not every method predicts: [[glove]] instead fits vectors to global co-occurrence counts, reaching a similar space from corpus statistics. In a [[transformer]] the same mechanism appears as the token embedding at the bottom of the stack, over [[byte-pair-encoding]] subword units and combined with [[positional-encoding]]. [[representation-learning]] develops the broader idea, including shared spaces across languages and modalities.
