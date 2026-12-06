---
title: "Attention Is All You Need"
type: paper
created: 2026-06-19
updated: 2026-07-15
tags: [paper, transformer, attention, architecture]
status: draft
sources: ["src:bdfaa68d89", "src:fc91269e65"]
authors: [Vaswani A., Shazeer N., Parmar N., Uszkoreit J., Jones L., Gomez A. N., Kaiser L., Polosukhin I.]
year: 2017
venue: NeurIPS
url: https://arxiv.org/abs/1706.03762
raw: "src:bdfaa68d89"
---

# Attention Is All You Need

**Paper:** [arXiv](https://arxiv.org/abs/1706.03762)

This paper introduces the [[transformer]], a sequence transduction model built entirely from [[attention]], with no recurrence or convolution. It is the architecture underneath nearly all modern large language models.

## Key contribution

Earlier state-of-the-art translation models paired recurrent or convolutional encoders and decoders with an attention mechanism. Recurrence forces computation to proceed one position at a time, which blocks parallelism and makes long-range dependencies hard to learn. This paper shows attention alone is enough: replacing recurrence with [[multi-head-attention]] gives a model that processes a whole sequence in parallel and connects any two positions in a constant number of steps.

## What it proposes

- **Scaled dot-product [[attention]]**, with the $1/\sqrt{d_k}$ scaling that keeps softmax gradients healthy as the key dimension grows.
- **[[multi-head-attention]]**, several attention functions in parallel over different projection subspaces, used three ways: encoder self-attention, masked decoder self-attention, and encoder-decoder cross-attention.
- The **[[transformer]]** itself: stacked encoder and decoder layers of attention plus position-wise feed-forward networks, each sub-layer wrapped in [[residual-connections]] and [[layer-normalization]].
- **[[positional-encoding]]** with fixed sinusoids to supply word order to an otherwise order-agnostic model.

## Results

On WMT 2014 English-to-German the model reached 28.4 BLEU, over 2 BLEU above the previous best including ensembles. On English-to-French it set a new single-model state of the art at 41.8 BLEU after 3.5 days on eight GPUs, a small fraction of competing training budgets. It also generalized to English constituency parsing.

## Takeaways

- The lasting result is architectural, not the translation numbers: attention plus feed-forward, stacked deep, is a general and highly parallel sequence model.
- The encoder-decoder framing is incidental. The decoder half alone, with masked self-attention, became the template for autoregressive [[language-modeling]] in [[gpt2-2019]].
- Most of the design choices (scaling, multiple heads, residual-plus-norm sub-layers, positional encoding) survive essentially unchanged in later models; what mostly changed afterward was scale and the post-norm to pre-norm switch (see [[layer-normalization]]).
