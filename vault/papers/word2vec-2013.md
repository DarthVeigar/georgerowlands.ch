---
title: "Efficient Estimation of Word Representations in Vector Space"
type: paper
created: 2026-06-24
updated: 2026-07-15
tags: [paper, embeddings, theory]
status: draft
sources: ["src:a44d7e22d2", "src:47e740c558"]
authors: [Mikolov T., Chen K., Corrado G., Dean J.]
year: 2013
venue: ICLR Workshop
url: https://arxiv.org/abs/1301.3781
raw: "src:a44d7e22d2"
---

# Efficient Estimation of Word Representations in Vector Space

**Paper:** [arXiv](https://arxiv.org/abs/1301.3781)

This paper introduces [[word2vec]], two log-linear architectures (CBOW and continuous skip-gram) for learning [[word-embeddings]] cheaply from very large corpora. It is the work that turned dense word vectors into a standard tool and popularized their linear analogy structure.

## Key contribution

Prior neural [[language-modeling]] approaches produced word vectors but were too costly to train on more than a few hundred million words, with vector sizes of only 50 to 100. By removing the nonlinear hidden layer and using a hierarchical softmax over a Huffman tree, this paper cuts the training cost enough to learn high-quality vectors from 1.6 billion words in under a day, with vocabularies up to a million words.

## What it proposes

- **CBOW and skip-gram** (see [[word2vec]]): CBOW predicts a word from its averaged context, skip-gram predicts the context from the word.
- **A semantic-syntactic analogy test set**: about 8,900 semantic and 10,700 syntactic questions of the form "a is to b as c is to ?", answered by the vector arithmetic described in [[word-embeddings]]. The test set is what lets the authors compare architectures with a single accuracy number rather than eyeballing nearest neighbours.

## Results

- The vectors carry linear regularities: vec("king") − vec("man") + vec("woman") is closest to vec("queen"), and vec("Paris") − vec("France") + vec("Italy") is closest to vec("Rome").
- Skip-gram led on semantic analogies (about 55% vs CBOW's 24% at 640 dimensions on the same data), while CBOW was faster and slightly stronger on syntactic ones (64% vs 59%). Both far surpassed the NNLM and RNNLM baselines per unit of compute.
- Accuracy keeps climbing when vector dimension and training data are scaled together: a 1000-dimensional model on 6 billion words reached roughly 64 to 66% total accuracy.

## Takeaways

- A simpler model that can digest far more text beats a complex model on less data; scale of data matters as much as model capacity.
- The analogy structure is the headline idea reused throughout later representation learning; its substance lives in [[word-embeddings]].
- This paper uses hierarchical softmax. The NIPS 2013 follow-up, "Distributed Representations of Words and Phrases and their Compositionality", adds negative sampling and phrase vectors.
