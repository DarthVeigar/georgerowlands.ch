---
title: "word2vec Explained"
type: paper
created: 2026-06-24
updated: 2026-07-15
tags: [paper, embeddings, theory]
status: draft
sources: ["src:36e55674ee", "src:c526331b52"]
authors: [Goldberg Y., Levy O.]
year: 2014
venue: arXiv
url: https://arxiv.org/abs/1402.3722
raw: "src:36e55674ee"
---

# word2vec Explained: Deriving Mikolov et al.'s Negative-Sampling Word-Embedding Method

**Paper:** [arXiv](https://arxiv.org/abs/1402.3722)

A short technical note that does one thing well: it derives the [[negative-sampling]] objective (equation 4 of [[word2vec-phrases-2013]]) from first principles, because the original papers state it without explanation. It is the clearest reference for what skip-gram with negative sampling actually optimizes.

## What it clarifies

- **The objective as classification**: negative sampling is not modeling $p(\text{context} \mid \text{word})$. It models whether a word-context pair $(w, c)$ is real or fabricated, via logistic regression on the dot product $\mathbf{v}_w^\top \mathbf{v}'_c$. Maximizing the likelihood that real pairs are real and random pairs are fake gives the objective. The full derivation lives in [[negative-sampling]].
- **Why negatives are needed**: without fabricated pairs the objective collapses, since making every dot product large drives every probability to 1 and every vector to the same point. The negatives forbid that degenerate solution.
- **Separate word and context vectors**: each token has a distinct input vector and context vector, drawn from different vocabularies; this is assumed but not motivated in the original paper.
- **Context details from the code**: word2vec uses a dynamic window (sampled up to a maximum) and removes subsampled and rare words *before* building windows, which quietly increases the effective window size and makes similarities more topical.

## Takeaways

- Read this alongside [[word2vec-phrases-2013]]; it turns that paper's terse equation into an understandable training objective for [[word-embeddings]].
- The authors are candid that they do not know why the objective yields good vectors ("Good question. We don't really know."), which set up the same authors' 2014 result recasting skip-gram with negative sampling as implicit matrix factorization of a shifted [[negative-sampling#sgns-as-shifted-pmi|pointwise mutual information matrix]].
