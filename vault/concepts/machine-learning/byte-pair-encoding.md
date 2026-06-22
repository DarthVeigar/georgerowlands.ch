---
title: Byte-pair encoding
type: concept
created: 2026-06-19
updated: 2026-06-19
tags: [transformer, generative, reference]
status: draft
sources: ["[[gpt2-2019]]"]
---

# Byte-pair encoding

Byte-pair encoding (BPE) is a subword tokenization scheme: it splits text into units that sit between whole words and single characters. It gives a [[language-modeling]] system a fixed vocabulary that still covers any input, since rare or unseen words break down into smaller known pieces instead of becoming a single unknown token.

## How the vocabulary is built

BPE starts from a base vocabulary of individual symbols and repeatedly merges the most frequent adjacent pair into a new token. Frequent sequences like common words end up as single tokens, while infrequent sequences stay split into several. The number of merges sets the final vocabulary size, trading sequence length against vocabulary size.

## Byte-level BPE in GPT-2

[[gpt2-2019]] applies BPE over raw bytes rather than Unicode characters. This matters because a Unicode-level base vocabulary would need over 130,000 entries before any merges, whereas the set of bytes is only 256. A byte-level base vocabulary can therefore represent any string, in any language or symbol set, while keeping the vocabulary small.

A naive byte-level merge tends to produce many near-duplicate tokens for one word, such as `dog`, `dog.`, and `dog!`, wasting vocabulary slots. GPT-2 prevents merges across character categories (for example letters with punctuation), with an exception for spaces, which keeps tokens clean while preserving compression. The result is a vocabulary of 50,257 tokens.

This byte-level input means the model can assign a probability to any string with no preprocessing, lossy tokenization, or out-of-vocabulary tokens, so it can be evaluated on any text dataset directly. It feeds the token embeddings at the bottom of the [[transformer]] stack.
