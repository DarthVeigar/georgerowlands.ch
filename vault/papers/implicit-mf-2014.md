---
title: "Neural Word Embedding as Implicit Matrix Factorization"
type: paper
created: 2026-06-24
updated: 2026-07-15
tags: [paper, embeddings, theory]
status: draft
sources: ["src:71876d3258"]
authors: [Levy O., Goldberg Y.]
year: 2014
venue: NeurIPS
url: https://proceedings.neurips.cc/paper_files/paper/2014/hash/b78666971ceae55a8e87efb7cbfd9ad4-Abstract.html
raw: "src:71876d3258"
---

# Neural Word Embedding as Implicit Matrix Factorization

**Paper:** [PDF](https://proceedings.neurips.cc/paper_files/paper/2014/file/b78666971ceae55a8e87efb7cbfd9ad4-Paper.pdf)

This paper opens up the black box of [[word2vec]]. It proves that skip-gram with [[negative-sampling]] (SGNS) is implicitly factorizing a word-context matrix whose entries are [[mutual-information#pointwise-mutual-information|pointwise mutual information]] values, shifted by a constant. It is the bridge between predictive neural embeddings and the older count-based, matrix-factorization tradition.

## Key contribution

- The exact analytic optimum of the SGNS objective: a word-context dot product converges to $\mathrm{PMI}(w, c) - \log k$, where $k$ is the number of negative samples. So SGNS factorizes the **shifted PMI matrix** $M = \mathrm{PMI} - \log k$ (the plain PMI matrix when $k = 1$). The complete derivation is in [[negative-sampling#sgns-as-shifted-pmi|SGNS as shifted PMI]].
- The same analysis casts NCE as factorizing a shifted log-conditional-probability matrix, $\log P(w \mid c) - \log k$.

## What it proposes

- **Shifted Positive PMI (SPPMI)**, $\max(\mathrm{PMI} - \log k,\, 0)$, a sparse explicit matrix that closely matches SGNS's objective without any training.
- **SVD over SPPMI** as a fast, exact spectral alternative to stochastic gradient training, with a symmetric split of the singular values.

## Results

- On word similarity (WordSim353, MEN), SPPMI and its SVD perform on par with, or slightly better than, SGNS.
- On syntactic analogies, SGNS stays ahead. The paper attributes this to SGNS doing a *weighted* factorization that favors frequent pairs, where SVD weights all cells equally.

## Takeaways

- "Count versus predict" is a false dichotomy: SGNS is count-based factorization in disguise, a point [[glove-2014]] makes from the other direction.
- The shift $-\log k$ is the precise meaning of the "shifted PMI matrix"; the derivation lives in [[negative-sampling#sgns-as-shifted-pmi|SGNS as shifted PMI]].
- Not on arXiv (NeurIPS 2014); the PDF was captured manually from the NeurIPS proceedings.
