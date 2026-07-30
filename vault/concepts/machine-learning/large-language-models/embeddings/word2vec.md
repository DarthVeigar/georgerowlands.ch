---
title: word2vec
type: concept
created: 2026-06-24
updated: 2026-07-29
tags: [embeddings, architecture, training]
status: draft
sources: ["[[word2vec-2013]]", "[[word2vec-phrases-2013]]", "src:82e4796082"]
---

# word2vec

word2vec is a pair of simple, fast models, the continuous bag-of-words (CBOW) and continuous skip-gram architectures, that learn [[word-embeddings]] from raw text. Introduced by [[word2vec-2013]], they made it practical to train high-quality word vectors on billions of words by stripping a language model down to its bare minimum.

## The key idea: remove the hidden layer

Earlier neural networks already learned word vectors, but as an expensive side effect of [[language-modeling]]. A [[n-gram-models#the-first-neural-language-model|feedforward neural net language model]] (NNLM) has a cost per training example of

$$
Q = N \times D + N \times D \times H + H \times V,
$$

where $N$ is the number of context words, $D$ the word-vector dimension, $H$ the hidden-layer width, and $V$ the vocabulary size. The cost is dominated by the nonlinear hidden layer term $N \times D \times H$ and the output term $H \times V$ over the whole vocabulary.

word2vec removes the nonlinear hidden layer entirely, leaving a log-linear model: context vectors feed almost directly into a softmax over words. To tame the output term, it replaces the flat softmax over $V$ words with a hierarchical softmax. The vocabulary is arranged as the leaves of a binary Huffman tree (frequent words get short codes), so scoring a word costs about $\log_2 V$ binary decisions instead of $V$. That is what lets a hidden-layer-free model stay cheap.

## Two architectures

![CBOW predicts the current word from the summed (bag-of-words) context vectors; skip-gram mirrors it, predicting each surrounding context word from the current word. Purple marks what the model predicts.](../../../../assets/word2vec/cbow-skipgram.svg)

**CBOW** predicts the current (center) word from its surrounding context. The context word vectors are summed, or equivalently averaged, into one vector (a bag of words, so their order is ignored), and that vector is scored against the vocabulary. With $N$ context words and hierarchical softmax,

$$
Q_{\text{CBOW}} = N \times D + D \times \log_2 V.
$$

The paper used four words of history and four of the future as context.

**Skip-gram** is the mirror image: it predicts each surrounding context word from the current word. For a maximum window $C$, each training word samples a random window size $R \in [1, C]$ and predicts its $2R$ neighbours, which weights nearby words more by sampling them more often. Its cost is higher,

$$
Q_{\text{skip}} = C \times (D + D \times \log_2 V),
$$

because one center word produces several predictions.

![Skip-gram turns one center word into several training pairs: with the window on *red*, it pairs *red* with each neighbour in turn (*by*, *a*, *bus*, *in*).|440](../../../../assets/word2vec/skipgram-window-samples.png)

## Training and its refinements

Both models slide a window over the corpus and adjust the word vectors by stochastic gradient descent with backpropagation, raising the probability of the correct word or words. There are two vector tables, one for words as input and one for words as context (output), and the input table is the embedding kept and used afterward.

![Two matrices, `Embedding` and `Context`, each with a row per vocabulary word; after training the `Context` matrix is discarded and `Embedding` is kept.|420](../../../../assets/word2vec/embedding-context-matrix.png) A single pass or a few passes over the data suffice. The original paper learned 300 to 600 dimensional vectors from hundreds of millions to billions of words in hours to a few days, far faster than the NNLM and recurrent baselines.

The original [[word2vec-2013]] normalizes with hierarchical softmax. Its NIPS 2013 follow-up, [[word2vec-phrases-2013]], added two refinements that became standard:

- **[[negative-sampling]]** replaces the softmax with a few binary logistic-regression problems, separating the true context word from a handful of random "negative" words. It trains faster than hierarchical softmax and often gives better vectors. At the idealized pairwise optimum, SGNS factorizes a shifted PMI matrix. The exact result is derived in [[negative-sampling#sgns-as-shifted-pmi|SGNS as shifted PMI]].
- **Subsampling of frequent words** randomly drops a very common word like "the" with probability $P(w) = 1 - \sqrt{t / f(w)}$, where $f(w)$ is its corpus frequency and $t \approx 10^{-5}$. This speeds training and, by deleting uninformative words from windows, effectively widens the context and sharpens rare-word vectors.

word2vec also uses a dynamic window: for each center word the effective window is drawn uniformly up to the maximum, which weights nearer words more. With these refinements an optimized implementation trains on 100 billion words in about a day.

Each pair is one training example. In the basic form the model takes the input word, produces a probability over the whole vocabulary, and is scored against the one-hot target; the difference is an error vector that updates the vectors, repeated over the corpus for a few epochs. The whole-vocabulary softmax is what [[negative-sampling]] later replaces with a handful of binary decisions.

![One skip-gram training step: the model turns the input word into a probability over the vocabulary, the error is the actual target minus that prediction, and the error updates the model's parameters.|560](../../../../assets/word2vec/skipgram-training-loop.png)

The maximum window size itself shapes what "similar" ends up meaning. Small windows (roughly 2 to 15 words) push together words that are **interchangeable**, which often includes antonyms, since "good" and "bad" appear in nearly the same immediate contexts. Larger windows (15 to 50 or more) instead capture broad **topical relatedness**, grouping words that belong to the same subject rather than the same slot. The number of negative samples is the other main knob: the paper suggests 5 to 20 for small corpora and 2 to 5 for large ones.

## Which to use, and why it mattered

On the analogy benchmark, skip-gram is stronger on semantic questions (France is to Paris as Japan is to Tokyo), while CBOW is faster and slightly better on syntactic ones (apparent is to apparently as rapid is to rapidly). Both beat the much slower NNLM and RNNLM at a fraction of the compute. The lasting result is twofold: the log-linear recipe scales word-vector training to web-scale corpora, and the resulting vectors show the linear analogy structure described in [[word-embeddings]]. These pretrained vectors became a standard input to downstream NLP systems and a direct conceptual precursor to the learned token embeddings in [[transformer]] models.

## Beyond words

The recipe needs only sequences of tokens, not language. Treat any sequence, a user's stream of clicked products, played songs, or booked listings, as a "sentence" and its items as "words", and skip-gram with [[negative-sampling]] learns an embedding per item where items that occur in similar sessions land near each other. This item-embedding idea powers recommendation engines at companies like Airbnb, Alibaba, Spotify, and Anghami: once items are vectors, "more like this" is just a nearest-neighbour lookup by cosine similarity, exactly as with words.
