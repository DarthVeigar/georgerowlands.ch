---
title: Index
type: index
created: 2026-06-19
updated: 2026-07-03
tags: [reference]
status: mature
sources: []
---

# Index

Catalog of pages by topic. Append new pages here on ingest. See [[style-guide]] for writing and math conventions, and `CLAUDE.md` for the workflow.

## Concepts

### Architecture and attention

- [[transformer]]: attention-only sequence architecture, encoder and decoder stacks.
- [[attention]]: scaled dot-product attention (queries, keys, values, masking).
- [[multi-head-attention]]: parallel attention over multiple projection subspaces.
- [[positional-encoding]]: injecting word order into an order-agnostic model.
- [[residual-connections]]: identity shortcuts that keep deep stacks trainable.
- [[layer-normalization]]: per-vector normalization, post-norm vs pre-norm.
- [[kv-cache]]: reusing keys and values across generation steps; the memory cost of serving.

### Word representations

- [[word-embeddings]]: dense vectors for words; distributional hypothesis, cosine similarity, linear analogies.
- [[word2vec]]: CBOW and skip-gram, fast log-linear training of word vectors.
- [[negative-sampling]]: cheap data-vs-noise objective that trains skip-gram without a full softmax.
- [[glove]]: word vectors fit to global co-occurrence counts; log-bilinear, count-based.
- [[pointwise-mutual-information]]: what word vectors encode; skip-gram implicitly factorizes the PMI matrix.

### Language models

- [[language-modeling]]: autoregressive factorization, perplexity, tasks as conditional LM.
- [[beam-search]]: decoding as search; greedy decoding vs keeping the k best hypotheses.
- [[tokenization-pipeline]]: normalization and pre-tokenization, the shared front end before the subword model.
- [[byte-pair-encoding]]: subword and byte-level tokenization.

### Mathematics

- [[scientific-notation]]: significand and exponent form, normalized notation, "E" notation.

### Theory of computation

- [[formal-languages]]: alphabets, words, and languages; operations, the canonical order, homomorphisms.
- [[decision-problems]]: problems as languages, recognizing vs generating vs enumerating, recursive languages.
- [[kolmogorov-complexity]]: shortest-program description length; incompressible/random strings, invariance.
- [[finite-automata]]: DFA and NFA, regular languages, product construction, subset construction.
- [[pumping-lemma]]: proving non-regularity via the pigeonhole loop and the Kolmogorov method.
- [[turing-machine]]: the tape model, recursively enumerable vs recursive, computable functions, multi-tape and nondeterministic robustness, the Church-Turing thesis, encoding machines.

## Papers

- [[attention-2017]]: "Attention Is All You Need" (Vaswani et al., 2017), the Transformer.
- [[gpt2-2019]]: "Language Models are Unsupervised Multitask Learners" (Radford et al., 2019), GPT-2.
- [[word2vec-2013]]: "Efficient Estimation of Word Representations in Vector Space" (Mikolov et al., 2013), word2vec.
- [[word2vec-phrases-2013]]: "Distributed Representations of Words and Phrases" (Mikolov et al., 2013), negative sampling, subsampling, phrases.
- [[word2vec-explained-2014]]: "word2vec Explained" (Goldberg & Levy, 2014), derivation of the negative-sampling objective.
- [[glove-2014]]: "GloVe: Global Vectors for Word Representation" (Pennington et al., 2014), count-based word vectors.
- [[implicit-mf-2014]]: "Neural Word Embedding as Implicit Matrix Factorization" (Levy & Goldberg, 2014), SGNS = shifted-PMI factorization.

## Reference

- [[style-guide]]: binding writing and math style guide.
