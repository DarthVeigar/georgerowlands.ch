---
title: Tokenization pipeline
type: concept
created: 2026-06-24
updated: 2026-06-24
tags: [transformer, reference]
status: draft
sources: ["src:c339df2c87", "[[gpt2-2019]]"]
---

# Tokenization pipeline

Before a subword model like [[byte-pair-encoding]] ever sees text, a tokenizer runs two preprocessing steps: **normalization** and **pre-tokenization**. They are shared by every subword tokenizer (BPE, WordPiece, Unigram), and they decide what the subword model is even allowed to learn, so they are worth understanding on their own.

![The tokenization pipeline: raw text is normalized, then pre-tokenized into words, before the subword model turns those words into token ids. Normalization and pre-tokenization are the shared front end.](../../../assets/tokenization-pipeline/pipeline.svg)

## Normalization

Normalization is general cleanup of the raw string before anything is split. Typical operations are collapsing redundant whitespace, lower-casing, stripping accents, and applying a Unicode normalization form (NFC or NFKC) so that visually identical strings with different code points become the same bytes. For example:

:::example BERT normalization
The `bert-base-uncased` normalizer lower-cases and strips accents, turning `"Héllò hôw are ü?"` into `"hello how are u?"`. A cased checkpoint would keep both.
:::

Normalization is lossy by design: once "Héllò" becomes "hello", the original casing and accents are gone.

## Pre-tokenization

Pre-tokenization splits the normalized text into small pieces, usually words. This matters because **those pieces are the boundaries the subword model cannot cross**: BPE (or WordPiece, or Unigram) only ever counts and combines symbols *within* a pre-token, so a learned token never spans two of them. This is the precise reason a [[byte-pair-encoding]] token never joins two words. Fast tokenizers also track the character **offset** of each piece, which is how a token can later be mapped back to its span in the original text.

The rules differ by tokenizer, and the differences are visible on a single example with a double space, `"Hello, how are  you?"`:

| Tokenizer | Splits on | Spaces | Result |
| --- | --- | --- | --- |
| BERT | whitespace and punctuation | dropped; repeats collapsed | `Hello` `,` `how` `are` `you` `?` |
| GPT-2 | whitespace and punctuation | kept as `Ġ`; double space kept | `Hello` `,` `Ġhow` `Ġare` `Ġ` `Ġyou` `?` |
| T5 (SentencePiece) | whitespace only | kept as `▁`; leading `▁` added, repeats collapsed | `▁Hello,` `▁how` `▁are` `▁you?` |

Three things stand out. BERT both splits punctuation off and throws spaces away, so it cannot reconstruct the original text. GPT-2 ([[gpt2-2019]]) keeps every space by encoding a leading space as the visible symbol `Ġ` (the byte `0x20` remapped to `chr(288)`, see [[byte-pair-encoding]]), and it preserves the double space. T5 splits only on whitespace, so punctuation stays attached to its word (`▁you?` is one piece), and it marks spaces with `▁` (Unicode `U+2581`).

## SentencePiece and reversible tokenization

[SentencePiece](https://github.com/google/sentencepiece) takes pre-tokenization to its logical end: it treats the text as a raw sequence of Unicode characters and simply replaces every space with `▁`, applying no language-specific splitting at all. Two consequences follow. First, it needs no separate pre-tokenization step, which is essential for languages that do not put spaces between words, such as Chinese and Japanese. Second, its tokenization is **reversible**: because spaces are encoded as ordinary `▁` symbols rather than discarded, decoding is just "concatenate the tokens and turn `▁` back into a space," recovering the normalized text exactly. A tokenizer like BERT that collapses repeated spaces is not reversible.

## Where the subword model fits

After normalization and pre-tokenization, the subword algorithm runs on each pre-token. The three common choices differ in how they build and apply their vocabulary:

- **[[byte-pair-encoding]]** (GPT-2 and others): start from a small base vocabulary and learn ordered merge rules for the most frequent pair; encode by splitting into symbols and replaying the merges.
- **WordPiece** (BERT): also merges from a small vocabulary, but picks the pair with the best score (frequency of the pair relative to its parts, favouring pairs of otherwise-rare tokens); encodes greedily by longest matching prefix.
- **Unigram** (T5): start from a large vocabulary and *prune* tokens that least hurt a corpus likelihood; encode by the most probable split.

Whichever model is used, it inherits the word boundaries that pre-tokenization drew, and produces the token ids that feed the embeddings at the bottom of the [[transformer]] stack.
