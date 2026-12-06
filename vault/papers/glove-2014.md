---
title: "GloVe: Global Vectors for Word Representation"
type: paper
created: 2026-06-24
updated: 2026-07-15
tags: [paper, embeddings, theory]
status: draft
sources: ["src:c67dd6181d"]
authors: [Pennington J., Socher R., Manning C. D.]
year: 2014
venue: EMNLP
url: https://nlp.stanford.edu/pubs/glove.pdf
raw: "src:c67dd6181d"
---

# GloVe: Global Vectors for Word Representation

**Paper:** [PDF](https://nlp.stanford.edu/pubs/glove.pdf)

GloVe learns [[word-embeddings]] by regressing word vectors onto global word-word co-occurrence counts. It was written to unify the two competing families of the time, count-based matrix factorization (LSA) and prediction-based windows ([[word2vec]]), and to explain *why* word vectors carry linear analogy structure. The model itself is on [[glove]].

## Key contribution

- The argument that **ratios of co-occurrence probabilities**, not the probabilities themselves, are the right starting point, because a ratio cancels out non-discriminative words (the ice/steam example).
- A **global log-bilinear model** derived from that insight: $\mathbf{w}_i^\top \tilde{\mathbf{w}}_k + b_i + \tilde{b}_k = \log X_{ik}$, fit by a weighted least-squares objective with a $3/4$-power weighting on counts. See [[glove]].
- A demonstration that count-based and prediction-based methods are two views of the same co-occurrence statistics, with skip-gram and negative sampling recoverable as a related global objective (see [[negative-sampling]]).

## Results

- 75% on the word-analogy task (300-dimensional vectors, 42 billion tokens), beating skip-gram, CBOW, and SVD baselines, often at smaller vector or corpus size.
- Best or near-best on five word-similarity datasets (Spearman correlation) and on CoNLL-2003 named-entity recognition.
- Trains efficiently on only the nonzero co-occurrence entries: $O(|C|^{0.8})$ in corpus size.

## Takeaways

- "Count versus predict" is a smaller divide than it looks: GloVe is an explicit matrix factorization, skip-gram with [[negative-sampling]] an implicit one, and both fit the same statistics.
- The trick of using two vector sets and summing them ($\mathbf{W} + \tilde{\mathbf{W}}$) recurs in later models.
- Not on arXiv (EMNLP 2014); the PDF was captured manually from the Stanford NLP group page.
