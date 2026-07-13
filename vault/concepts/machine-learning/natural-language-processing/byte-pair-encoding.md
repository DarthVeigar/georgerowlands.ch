---
title: Byte-pair encoding
type: concept
created: 2026-06-19
updated: 2026-07-12
tags: [transformer, generative, reference]
status: draft
sources: ["[[gpt2-2019]]", "src:dd6552b2e3", "src:72017c9d05"]
---

# Byte-pair encoding

Byte-pair encoding (BPE) is a subword tokenization scheme: it splits text into units that sit between whole words and single characters. It gives a [[language-modeling]] system a fixed vocabulary while allowing rare or unseen words to break into smaller known pieces. Whether it covers every possible input depends on its base symbols, with byte-level BPE providing complete coverage. BPE began as a text-compression algorithm and was adopted by OpenAI for GPT, and it now underlies GPT-2, RoBERTa, BART, and many others. It is one of the subword methods introduced in [[tokenization]], and this page is the detailed view of how it works.

## The idea: merge the most frequent pair, repeatedly

BPE starts from a base vocabulary of individual symbols and grows it by learning **merges**. At each step it counts every adjacent pair of symbols in the corpus, merges the single most frequent pair into a new symbol, and repeats. Early merges produce two-character tokens, and later ones glue those into longer subwords. The number of merges sets the final vocabulary size, trading sequence length (more merges, fewer tokens per word) against vocabulary size.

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

:::warning Character-level BPE can emit unknown tokens, byte-level cannot
With a character-level vocabulary, an unseen character has no base token, so `mug` → `["[UNK]", "ug"]` and `thug` → `["[UNK]", "hug"]`. A byte-level vocabulary never hits this case because all 256 byte values are already base tokens.
:::

## Character level versus byte level

The base vocabulary can be **characters** or **bytes**, and the choice decides what counts as an atom.

- **Character level.** The base vocabulary is the set of characters seen in training. For a lower-cased English alphabet that is just 26 symbols (`a`...`z`), and any character not in that set becomes the unknown token. Covering all of Unicode this way needs a base vocabulary of over 130,000 entries before a single merge.
- **Byte level.** Treat the text as its raw UTF-8 **bytes** and let the base vocabulary be the 256 possible byte values. Every possible string is some sequence of bytes, so **no input is ever out-of-vocabulary**, and there is no unknown token at all.

The simplest way to see the difference is that for plain ASCII there is **no** difference. Each letter `a`...`z` is exactly one byte (`a` is byte `0x61`), so for a lower-cased alphabet byte-level BPE and character-level BPE start from the identical base symbols and behave the same. The two only diverge on non-ASCII input. The character `é` is two UTF-8 bytes (`0xC3 0xA9` = `195, 169`), so `café` is the byte sequence `[99, 97, 102, 195, 169]`: a character-level model needs `é` in its vocabulary or emits an unknown token, whereas a byte-level model just represents it as two byte-tokens that merges may later join. The cost of byte level is that rare or non-Latin characters start as several byte-tokens, and the benefit is total coverage with a 256-symbol base.

GPT-2 adds one presentational trick: it maps each of the 256 byte values to a printable Unicode character, so the vocabulary and merges are over visible symbols rather than raw control bytes. In its stored vocabulary, the space byte `0x20` maps to `Ġ` (Unicode U+0120). This is an internal stand-in for a space, not a letter G from the input. For conceptual examples this page uses the clearer marker `␠`, so `␠the` means the exact text " the".

## Punctuation, spaces, and the GPT-2 rule

BPE runs **inside** each pre-token produced by the [[tokenization#the-tokenization-pipeline|pre-tokenizer]], so it only ever merges symbols within one piece and a learned token never spans two pre-tokens. That boundary is a pipeline choice, not intrinsic to BPE: the original compression algorithm can merge any adjacent symbols, and BPE run directly over a raw byte stream can even learn tokens containing whitespace. Pre-tokenization is what keeps punctuation and whitespace tidy: by separating letters, digits, and punctuation into different pieces, it stops BPE from gluing a word to its trailing punctuation and producing near-duplicate tokens.

[[gpt2-2019]] makes this explicit. It calls BPE "a practical middle ground between character and word level language modeling," but notes that "directly applying BPE to the byte sequence results in sub-optimal merges": the greedy frequency heuristic would learn "many versions of common words like dog" such as `dog.`, `dog!`, `dog?`, wasting vocabulary slots. Its fix is a rule: "prevent BPE from merging across character categories for any byte sequence," with "an exception for spaces." So letters never merge with the following punctuation, but a leading space may attach to a word. In the released GPT-2 code this rule is implemented by a pre-tokenization regular expression that first splits the text into runs of letters (with an optional leading space), runs of digits, runs of punctuation, contractions (`'s`, `'t`, ...), and whitespace, and only then runs BPE inside each run.

The payoff, in the paper's words, is that the model can "assign a probability to any Unicode string," letting it "evaluate our LMs on any dataset regardless of pre-processing, tokenization, or vocab size." GPT-2's final vocabulary is **50,257** tokens: 256 base byte values, 50,000 learned merges, and one special `<|endoftext|>` token. Because every byte is already in the base vocabulary, GPT-2 has no unknown token.

## BPE dropout: sampling alternate segmentations

Replaying the full merge list always yields the same segmentation of a word, its **canonical tokenization** (see [[tokenization#one-string-many-tokenizations|one string, many tokenizations]]). **BPE dropout** turns that deterministic replay into a stochastic one: while encoding training text, each merge is skipped with some small probability $p$ (around $0.1$). A dropped merge leaves a word split into smaller pieces, so `hello` might come out as `he llo` or `h e llo` instead of the single token `hello`.

:::example Dropping one merge changes the segmentation
Say `hello` is built by these merges, applied in the order they were learned:

| Step | Merge | Word so far |
| --- | --- | --- |
| start | — | `h e l l o` |
| 1 | `h·e → he` | `he l l o` |
| 2 | `l·l → ll` | `he ll o` |
| 3 | `ll·o → llo` | `he llo` |
| 4 | `he·llo → hello` | `hello` |

Replaying all four merges gives the canonical single token `[hello]`. Under dropout, suppose step 4 is skipped: the replay stops at `he llo`, so the word is emitted as the two tokens `[he, llo]`. Skip step 1 as well and it comes out `[h, e, llo]`. Each training pass rolls this dice independently, so across the corpus the model meets `hello` written every one of these ways.
:::

Because different passes over the same corpus produce different segmentations, the model sees a word under many tokenizations rather than only its canonical one. This is exactly the many-tokenizations picture from [[tokenization#one-string-many-tokenizations|the ambiguity section]], turned into a training signal: the noncanonical segmentations that a plain model never sees, and therefore mishandles, are now shown to it on purpose.

This is a form of regularization, **subword regularization**. It stops the model overfitting to one rigid segmentation, teaches it that a word's pieces compose to the same meaning, and directly softens the prompt boundary problem: when a boundary forces a noncanonical prefix, the model is no longer meeting one for the first time. The gains are largest with little training data, and at inference the dropout is switched off and the ordinary canonical tokenization is used.

## Implementations in practice

BPE began as a compression algorithm ([Gage, 1994](http://www.pennelynn.com/Documents/CUJ/HTML/94HTML/19940045.HTM), "A New Algorithm for Data Compression") and was brought to neural machine translation by [Sennrich et al., 2016](https://arxiv.org/abs/1508.07909). Modern tokenizers are refinements of the same merge-based idea, differing in their base units, their vocabulary-learning objective, and whether a tool **learns** a vocabulary or just **applies** an existing one:

- **WordPiece** (BERT family). Close to BPE, but it chooses each merge to maximize the corpus likelihood rather than raw pair frequency, and does not optimize directly for sequence length. Vocabularies are typically around 30K.
- **GPT-1** used BPE with a vocabulary near 40K. **GPT-2** switched to the byte-level BPE described above, near 50K.
- **SentencePiece** (Kudo & Richardson, 2018) is a vocabulary **trainer and tokenizer**: it learns a vocabulary from a raw corpus, with **Unigram** language-model segmentation as its default and BPE as an option (see [[tokenization]]). It works over Unicode codepoints, with an optional byte fallback for unseen characters, and encodes whitespace as an ordinary marker (its `▁`) so it needs no language-specific pre-tokenization. It builds the tokenizers for T5, Llama, Mistral/Mixtral, and Gemma.
- **tiktoken** (OpenAI, 2022) is a fast byte-level BPE **runtime**: it does not learn a vocabulary, it ships OpenAI's pre-computed ones (`cl100k_base` for GPT-3.5 and GPT-4, `o200k_base` for GPT-4o) and only encodes and decodes against them.

This split is the practical point. Building a model means either **learning a vocabulary** from your own corpus (BPE, WordPiece, or a SentencePiece training run) or **adopting a fixed one** (loading a tiktoken encoding). You can still train a language model on tiktoken's output, but you are then committing to a vocabulary someone else learned on their data rather than one fit to your corpus. Either way, learning the merges is a separate step from training the language model that later runs on the token ids. A larger vocabulary buys shorter sequences at the cost of a bigger embedding and output table, the tradeoff set by the number of merges.

### Where it stands in modern models

Byte-level BPE has become the default across frontier models, and the changes since GPT-2 are scale and refinement rather than a new algorithm. The clearest trend is vocabulary growth: 50,257 for GPT-2, 100,256 for `cl100k_base` (GPT-3.5 and GPT-4), about 128K for Llama 3 and DeepSeek-V3, 199,997 for `o200k_base` (GPT-4o and the o-series), and 256K for Gemma. A few concrete points:

- **OpenAI** uses `tiktoken` byte-level BPE. The `o200k_base` family (about 200K tokens) backs GPT-4o and the o-series, and an `o200k_harmony` variant adds special tokens for tool use and structured responses.
- **DeepSeek** ships an open byte-level BPE tokenizer with its weights: 128K tokens for V3 and R1, with a pretokenizer refined to merge punctuation with line breaks and retuned for multilingual compression (DeepSeek-V3 technical report).
- **Claude** also uses byte-level BPE, but the tokenizer for recent versions is not publicly released, so token counts come from the API rather than a downloadable vocabulary.
- **Llama** shows the shift directly: Llama 2 used SentencePiece at 32K, and Llama 3 moved to a tiktoken-style byte-level BPE at 128K. **Qwen** uses byte-level BPE near 150K, while **Gemma** stays on SentencePiece at 256K.

Two things absorb most of the per-model tuning: the pretokenization regular expression (how digits, whitespace, code indentation, and punctuation are split) and the special tokens for chat and tools. Research on tokenizer-free byte models continues, but production frontier models remain BPE-based.

## Implementing BPE

The tiny worked example earlier traced the merges by hand. The notebook below runs the same procedure on the lead sections of five related Wikipedia articles. It:

1. loads the articles and compares the most common words before and after removing English stopwords,
2. repeatedly merges the most frequent adjacent symbol pair,
3. shows the first learned merges and several resulting tokenizations, and
4. plots how each merge shortens the encoded corpus.

The filtered count uses [Sebastian Bleier's NLTK English stopword list](https://gist.github.com/sebleier/554280).

The implementation embedded below is compact and educational. For fuller from-scratch versions that add a training loop and can load OpenAI's published GPT-2 or GPT-4 vocabulary and merges, see Karpathy's [minBPE](https://github.com/karpathy/minbpe) and Raschka's [BPE-from-scratch notebook](https://sebastianraschka.com/blog/2025/bpe-from-scratch.html).

```notebook byte-pair-encoding/explore.ipynb
cells: corpus, bpe-implementation, bpe-example
```

### Tuning hyperparameters

Change the merge budget, the minimum pair frequency, or the word to tokenize. This shows how the learned vocabulary and a word's segmentation depend on the stopping rule. The first click starts Python in the browser and loads the dataset.

```notebook byte-pair-encoding/explore.ipynb
cells: bpe-interactive
setup: bpe-data-helpers, corpus, bpe-implementation, bpe-widget-helper
interactive
```

### From the toy tokenizer to a real one

The merges above are character level. A production tokenizer is the byte-level BPE described earlier, already trained and running on a real model. The `tiktoken` library that GPT-2 and GPT-4 use lets us see both the raw bytes of a string and how GPT-2's learned vocabulary collapses them.

```notebook byte-pair-encoding/explore.ipynb
cells: bytes-view, gpt2-tiktoken
```

The 17 bytes of `"This is some text"` become just four GPT-2 tokens, and `decode(encode(x))` returns the original string. GPT-2's first 256 ids are exactly the byte values, so the learned merges begin at id 256, where `' t'` and `' a'` show that even the earliest merges are already multi-character pieces.

To explore this interactively without any code, [Tiktokenizer](https://tiktokenizer.vercel.app/) shows the live token split (and ids) for a pasted string across GPT-2, GPT-4, and other models.

This byte-level vocabulary is what feeds the token [[word-embeddings|embeddings]] at the bottom of the [[transformer]] stack.
