---
title: 'ALBERT: A Lite BERT for Self-supervised Learning of Language Representations'
type: paper
created: 2026-07-28
updated: 2026-07-28
tags: [paper, transformer, architecture]
status: draft
sources: ["src:d631c30f3f"]
authors: [Lan Z., Chen M., Goodman S., Gimpel K., Sharma P., Soricut R.]
year: 2020
venue: ICLR
url: https://arxiv.org/abs/1909.11942
raw: "src:d631c30f3f"
---

# ALBERT: A Lite BERT for Self-supervised Learning of Language Representations

**Paper:** [arXiv](https://arxiv.org/abs/1909.11942)

ALBERT asks whether a [[bert|BERT]] encoder can become much wider without letting its parameter count grow at the same rate. It keeps the bidirectional [[transformer]] backbone and masked language modeling, then makes three changes: factorize the vocabulary embedding, reuse one set of Transformer-block parameters across depth, and replace next sentence prediction (NSP) with sentence order prediction (SOP).

The mechanisms, diagrams, and source tables are synthesized in the [[bert#albert|ALBERT section of the BERT concept page]]. This page records the experimental argument and its limits.

## Experimental setup

The controlled experiments use the same 16 GB BooksCorpus and English Wikipedia corpus as BERT. Relative to original BERT, ALBERT changes the following parts of the recipe:

- a 30K SentencePiece vocabulary replaces the 30K WordPiece vocabulary,
- the batch rises from 256 to 4,096 sequences, while updates fall from 1M to 125K,
- the 512-token maximum applies throughout rather than only during BERT's final 10% of updates,
- one-to-three-word masking spans replace independently selected subword positions,
- SOP replaces NSP while MLM remains.

These controls matter because the headline final model uses a different recipe. It is trained for 1M or 1.5M updates, removes dropout, and adds data described only through references to earlier large-data training recipes. The paper does not enumerate that combined corpus or report its total size. A more precise dataset list would therefore go beyond what the source establishes.

## What the ablations establish

**Factorizing the token embedding creates room for wider hidden layers.** Using the wiki's standard notation, BERT has one $|\Sigma| \times d$ token table. ALBERT replaces it with a $|\Sigma| \times d_e$ table followed by a $d_e \times d$ projection, where $d_e \ll d$. This lets the hidden width grow without widening every vocabulary entry.

**Full sharing makes a parameter-for-quality trade.** The ablation compares no sharing, attention-only sharing, feed-forward-only sharing, and sharing the whole block. Attention-only sharing preserves the most quality, while full sharing removes the most parameters. The authors choose full sharing because parameter efficiency is the design goal.

**SOP tests coherence more directly than NSP.** NSP negatives replace the second segment with text from another document, so topic mismatch and incorrect continuity are mixed together. SOP negatives keep the same two adjacent segments and reverse them.

The paper tests whether the objectives learn the same signal by crossing **training objective** with **evaluation task**. The three exact row configurations and their intrinsic evaluations are explained beside Table 5 on the [[bert#albert|BERT concept page]]. The experiment finds that NSP does not transfer to SOP, whereas SOP transfers partly to NSP and helps multi-segment downstream tasks more consistently.

**Parameter count and computation are different quantities.** Sharing weights does not remove repeated Transformer applications. Its main advantage is that a wide model stores and communicates fewer weights, not that every forward pass becomes cheaper by the same factor. The paper explicitly notes that ALBERT-xxlarge is computationally more expensive than BERT-large despite having fewer parameters.

## Results and limits

The 12-layer ALBERT-xxlarge uses hidden size 4,096, embedding size 128, and 235M parameters. In a time-matched comparison, it trains for 125K updates in 32 hours and reaches an average of 88.7 across the paper's representative development tasks. BERT-large trains for 400K updates in 34 hours and reaches 87.2.

The final system reports 89.4 on the GLUE test benchmark, 92.2 F1 on SQuAD 2.0 test, and 89.4 accuracy on RACE test. Those headline numbers combine ALBERT-xxlarge, longer training, extra data, no dropout, task-specific finetuning choices, and ensembles. They demonstrate the strength of the complete system, but they do not isolate the contribution of parameter sharing or SOP alone.
