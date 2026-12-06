---
title: "Distributed Representations of Words and Phrases"
type: paper
created: 2026-06-24
updated: 2026-07-15
tags: [paper, embeddings, theory]
status: draft
sources: ["src:b21848e7b9", "src:5eaeac5d20"]
authors: [Mikolov T., Sutskever I., Chen K., Corrado G., Dean J.]
year: 2013
venue: NeurIPS
url: https://arxiv.org/abs/1310.4546
raw: "src:b21848e7b9"
---

# Distributed Representations of Words and Phrases and their Compositionality

**Paper:** [arXiv](https://arxiv.org/abs/1310.4546)

The NIPS 2013 follow-up to [[word2vec-2013]]. It keeps the skip-gram model of [[word2vec]] but makes it faster and better with two training refinements, then extends it from words to phrases. The new training recipe here, not the original paper's, is what most later work means by "word2vec".

## Key contributions

- **[[negative-sampling]]**: a simplified noise-contrastive estimation objective that replaces the hierarchical softmax. It is cheaper and produces better vectors, especially for frequent words.
- **Subsampling of frequent words**: discard a word with probability $1 - \sqrt{t/f(w)}$, giving a 2x to 10x speedup and more accurate rare-word vectors. See [[word2vec]].
- **Phrase vectors**: detect collocations like "New York Times" with a data-driven bigram score and treat each as a single token, so the model can represent idiomatic phrases that are not the sum of their parts.
- **Additive compositionality**: vec("Russia") + vec("river") is close to vec("Volga River"); see the explanation in [[word-embeddings]].

## Results

- On the word-analogy task, negative sampling with $k = 15$ reached 61% total accuracy versus 47% for hierarchical softmax; subsampling sped training several-fold and improved accuracy.
- The country-to-capital structure is strikingly linear (the PCA plot reproduced in [[word-embeddings]]).
- A phrase model trained on about 33 billion words reached 72% on a new phrase-analogy test set ("Montreal" : "Montreal Canadiens" :: "Toronto" : "Toronto Maple Leafs"), with data scale the decisive factor.

## Takeaways

- Negative sampling is the lasting algorithmic contribution; it became the default objective for learning [[word-embeddings]] and is derived step by step in [[word2vec-explained-2014]].
- Treating phrases as single tokens is a cheap, effective alternative to composing word vectors, and foreshadows subword and multi-token units in later models.
- The recurring theme across both word2vec papers: a simple model plus far more data beats a complex model on less.
