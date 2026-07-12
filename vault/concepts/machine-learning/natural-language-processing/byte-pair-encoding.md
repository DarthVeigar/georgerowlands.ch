---
title: Byte-pair encoding
type: concept
created: 2026-06-19
updated: 2026-07-11
tags: [transformer, generative, reference]
status: draft
sources: ["[[gpt2-2019]]", "src:dd6552b2e3"]
---

# Byte-pair encoding

Byte-pair encoding (BPE) is a subword tokenization scheme: it splits text into units that sit between whole words and single characters. It gives a [[language-modeling]] system a fixed vocabulary while allowing rare or unseen words to break into smaller known pieces. Whether it covers every possible input depends on its base symbols, with byte-level BPE providing complete coverage. BPE began as a text-compression algorithm and was adopted by OpenAI for GPT, and it now underlies GPT-2, RoBERTa, BART, and many others.

## The idea: merge the most frequent pair, repeatedly

BPE starts from a base vocabulary of individual symbols and grows it by learning **merges**. At each step it counts every adjacent pair of symbols in the corpus, merges the single most frequent pair into a new symbol, and repeats. Early merges produce two-character tokens; later ones glue those into longer subwords. The number of merges sets the final vocabulary size, trading sequence length (more merges, fewer tokens per word) against vocabulary size.

## Pre-tokenization can create hard boundaries

Many NLP pipelines use **pre-tokenization** to create boundaries before BPE runs (see [[tokenization-pipeline]]). If BPE is applied independently within each pre-token, it counts and merges pairs only inside that piece. It can count `("u", "g")` inside `hug`, but it never considers a pair that straddles two separate pre-tokens. In this setup, a learned token is a whole pre-token or part of one.

This boundary is a pipeline choice, not an intrinsic rule of BPE. The original compression algorithm can merge any adjacent symbols, and a tokenizer that runs BPE directly over a character or byte stream can learn tokens containing whitespace. Applying it separately to pre-tokens is what prevents cross-boundary merges.

What counts as a "word" is set by the pre-tokenizer. Some pre-tokenizers attach a leading space to the following word before BPE runs. Written with `␠` as an explicit space marker, `␠the` is one unit meaning space-then-"the". A learned token can therefore contain a leading space without spanning two words. Punctuation may still be split into a separate unit, so `the.` can become `␠the` and `.`.

:::example Worked example: training on a tiny corpus
Take a tiny corpus of five words with these counts, the base vocabulary being the letters that appear, `["b", "g", "h", "n", "p", "s", "u"]`:

```text
("hug", 10), ("pug", 5), ("pun", 12), ("bun", 4), ("hugs", 5)
```

Split each word into characters and count adjacent pairs across the whole corpus, weighting each pair by its word's frequency:

- `("u","g")` appears in `hug`, `pug`, `hugs`: $10 + 5 + 5 = 20$
- `("u","n")` appears in `pun`, `bun`: $12 + 4 = 16$
- `("h","u")` appears in `hug`, `hugs`: $10 + 5 = 15$, and so on.

The most frequent pair is `("u","g")` at 20, so the **first merge** is `("u","g") -> "ug"`. Re-split and recount, and the most frequent pair is now `("u","n")` at 16, the **second merge**. Recount again and `("h","ug")` wins at 15, the **third merge**, giving the first three-letter token. The corpus and vocabulary evolve like this:

| After merge | Rule | Corpus as token lists |
| --- | --- | --- |
| Start | none | `h u g` · `p u g` · `p u n` · `b u n` · `h u g s` |
| 1 | `u g → ug` | `h ug` · `p ug` · `p u n` · `b u n` · `h ug s` |
| 2 | `u n → un` | `h ug` · `p ug` · `p un` · `b un` · `h ug s` |
| 3 | `h ug → hug` | `hug` · `p ug` · `p un` · `b un` · `hug s` |

Training continues until the merge budget or another stopping condition is reached. The learned **merge list, in order**, is the model.
:::

## Tokenizing new text

A new word is tokenized by splitting it into base symbols and replaying the learned merges **in the order they were learned**. A later rule may depend on a symbol created by an earlier one.

:::example Tokenizing with the three rules
With the merges `u g → ug`, `u n → un`, `h ug → hug`:

- `bug` → `b u g` → `["b", "ug"]`
- `hugs` → `h u g s` → `["hug", "s"]`
:::

:::warning Character-level BPE can emit unknown tokens; byte-level cannot
With a character-level vocabulary, an unseen character has no base token, so `mug` → `["[UNK]", "ug"]` and `thug` → `["[UNK]", "hug"]`. A byte-level vocabulary never hits this case because all 256 byte values are already base tokens.
:::

## One notebook implementation

The small corpus above keeps the arithmetic transparent. The example below applies the same procedure to the lead sections of five related Wikipedia articles. It:

1. loads the articles and compares the most common words before and after removing English stopwords;
2. repeatedly merges the most frequent adjacent symbol pair;
3. shows the first learned merges and several resulting tokenizations; and
4. plots how each merge shortens the encoded corpus.

The filtered count uses [Sebastian Bleier's NLTK English stopword list](https://gist.github.com/sebleier/554280).

```notebook byte-pair-encoding/explore.ipynb
cells: corpus, bpe-implementation, bpe-example
```

### Try it live

Change the merge budget, the minimum pair frequency, or the word to tokenize. This shows how the learned vocabulary and a word's segmentation depend on the stopping rule. The first click starts Python in the browser and loads the dataset.

```notebook byte-pair-encoding/explore.ipynb
cells: bpe-interactive
setup: bpe-data-helpers, corpus, bpe-implementation, bpe-widget-helper
interactive
```

## Character level versus byte level

The base vocabulary can be **characters** or **bytes**, and the choice decides what counts as an atom.

- **Character level.** The base vocabulary is the set of characters seen in training. For a lower-cased English alphabet that is just 26 symbols (`a`...`z`); any character not in that set becomes the unknown token. Covering all of Unicode this way needs a base vocabulary of over 130,000 entries before a single merge.
- **Byte level.** Treat the text as its raw UTF-8 **bytes** and let the base vocabulary be the 256 possible byte values. Every possible string is some sequence of bytes, so **no input is ever out-of-vocabulary**; there is no unknown token at all.

The simplest way to see the difference is that for plain ASCII there is **no** difference. Each letter `a`...`z` is exactly one byte (`a` is byte `0x61`), so for a lower-cased alphabet byte-level BPE and character-level BPE start from the identical base symbols and behave the same. The two only diverge on non-ASCII input. The character `é` is two UTF-8 bytes (`0xC3 0xA9` = `195, 169`), so `café` is the byte sequence `[99, 97, 102, 195, 169]`: a character-level model needs `é` in its vocabulary or emits an unknown token, whereas a byte-level model just represents it as two byte-tokens that merges may later join. The cost of byte level is that rare or non-Latin characters start as several byte-tokens; the benefit is total coverage with a 256-symbol base.

GPT-2 adds one presentational trick: it maps each of the 256 byte values to a printable Unicode character, so the vocabulary and merges are over visible symbols rather than raw control bytes. In its stored vocabulary, the space byte `0x20` maps to `Ġ` (Unicode U+0120). This is an internal stand-in for a space, not a letter G from the input. For conceptual examples this page uses the clearer marker `␠`, so `␠the` means the exact text " the".

## Punctuation, spaces, and the GPT-2 rule

In the general case, pre-tokenization is what keeps punctuation and whitespace tidy: by separating letters, digits, and punctuation into different units, it stops BPE from gluing a word to its trailing punctuation and producing near-duplicate tokens.

[[gpt2-2019]] makes this explicit. It calls BPE "a practical middle ground between character and word level language modeling," but notes that "directly applying BPE to the byte sequence results in sub-optimal merges": the greedy frequency heuristic would learn "many versions of common words like dog" such as `dog.`, `dog!`, `dog?`, wasting vocabulary slots. Its fix is a rule: "prevent BPE from merging across character categories for any byte sequence," with "an exception for spaces." So letters never merge with the following punctuation, but a leading space may attach to a word. In the released GPT-2 code this rule is implemented by a pre-tokenization regular expression that first splits the text into runs of letters (with an optional leading space), runs of digits, runs of punctuation, contractions (`'s`, `'t`, ...), and whitespace, and only then runs BPE inside each run.

The payoff, in the paper's words, is that the model can "assign a probability to any Unicode string," letting it "evaluate our LMs on any dataset regardless of pre-processing, tokenization, or vocab size." GPT-2's final vocabulary is **50,257** tokens: 256 base byte values, 50,000 learned merges, and one special `<|endoftext|>` token. Because every byte is already in the base vocabulary, GPT-2 has no unknown token.

This byte-level vocabulary is what feeds the token [[word-embeddings|embeddings]] at the bottom of the [[transformer]] stack.
