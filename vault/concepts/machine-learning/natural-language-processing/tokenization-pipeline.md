---
title: Tokenization pipeline
type: concept
created: 2026-06-24
updated: 2026-07-10
tags: [transformer, reference]
status: draft
sources: ["src:c339df2c87"]
---

# Tokenization pipeline

Before a subword model like [[byte-pair-encoding]] sees text, many tokenizer pipelines run two preprocessing steps: **normalization** and optional **pre-tokenization**. Their rules determine what distinctions the tokenizer preserves and which symbol sequences the subword model is allowed to combine.

![A common tokenization pipeline: raw text is normalized and may be split into pre-tokens before the subword model produces token ids.](../../../assets/tokenization-pipeline/pipeline.svg)

## Normalization

Normalization is general cleanup of the raw string before anything is split. Typical operations are collapsing redundant whitespace, lower-casing, stripping accents, and applying a Unicode normalization form (NFC or NFKC) so that visually identical strings with different code points become the same bytes. For example:

:::example A possible normalization rule
A normalizer configured to lower-case and strip accents turns `"Héllò hôw are ü?"` into `"hello how are u?"`. A different normalizer may preserve casing and accents.
:::

Normalization is lossy by design: once "Héllò" becomes "hello", the original casing and accents are gone.

## Pre-tokenization

Pre-tokenization splits normalized text into smaller pieces, often words or runs of letters, digits, punctuation, and whitespace. When the subword model is applied independently to each piece, **those pieces become boundaries it cannot cross**. A learned token can then cover all or part of one pre-token, but never two separate pre-tokens. Tokenizers often also track the character **offset** of each piece, which allows a token to be mapped back to its span in the original text.

The rules differ by tokenizer, and the differences are visible on a single example with a double space, `"Hello, how are  you?"`:

| Example rule set | Splits on | Space handling | Possible pre-tokens |
| --- | --- | --- | --- |
| Word-and-punctuation splitting | whitespace and punctuation | dropped and repeated spaces collapsed | `Hello` `,` `how` `are` `you` `?` |
| Whitespace-preserving splitting | whitespace and punctuation | retained as explicit `␠` symbols | `Hello` `,` `␠how` `␠are` `␠` `␠you` `?` |
| Whitespace-only splitting | whitespace | represented by a visible `␠` marker | `␠Hello,` `␠how` `␠are` `␠you?` |

These are illustrative rule sets, not prescribed implementations. The first cannot reconstruct the original spacing. The second preserves every space, with `␠` used here only to make spaces visible. The third keeps punctuation attached to neighboring text while using the same visible space marker. A real tokenizer may combine these choices differently.

## Whitespace as an ordinary symbol

One general design is to treat normalized text as a sequence of characters or bytes and represent each space with an ordinary visible marker, written here as `␠`. This avoids language-specific word splitting, which is useful for languages that do not mark every word boundary with a space. It can also make tokenization **reversible**: if every space is preserved, decoding can concatenate the tokens and turn the marker back into a space. A pipeline that drops or collapses whitespace cannot recover the normalized text exactly.

## Where the subword model fits

After preprocessing, the subword algorithm turns the remaining symbol sequences into vocabulary entries. If the pipeline created hard pre-token boundaries, the algorithm operates independently inside each one. Without those boundaries, it operates directly on the normalized character or byte stream. Three common subword approaches differ in how they build and apply their vocabularies:

- **[[byte-pair-encoding]].** Start from a small base vocabulary, learn ordered merges of frequent adjacent pairs, and encode by replaying those merges.
- **WordPiece.** Learn a vocabulary of reusable subwords and commonly encode a word by repeatedly taking the longest vocabulary entry that matches its remaining prefix. Exact vocabulary-training procedures vary by implementation.
- **Unigram.** Start with many candidate tokens, prune candidates under a probabilistic objective, and encode using a high-probability segmentation.

Whichever approach is used, the tokenizer maps text to token ids that a model can turn into [[word-embeddings|embedding vectors]]. The preprocessing choices are part of the tokenizer itself, not properties of the downstream model architecture.
