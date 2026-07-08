---
title: Byte-pair encoding
type: concept
created: 2026-06-19
updated: 2026-06-28
tags: [transformer, generative, reference]
status: draft
sources: ["[[gpt2-2019]]", "src:dd6552b2e3"]
---

# Byte-pair encoding

Byte-pair encoding (BPE) is a subword tokenization scheme: it splits text into units that sit between whole words and single characters. It gives a [[language-modeling]] system a fixed vocabulary that still covers any input, since rare or unseen words break down into smaller known pieces instead of becoming a single unknown token. BPE began as a text-compression algorithm and was adopted by OpenAI for GPT, and it now underlies GPT-2, RoBERTa, BART, and many others.

## The idea: merge the most frequent pair, repeatedly

BPE starts from a base vocabulary of individual symbols and grows it by learning **merges**. At each step it counts every adjacent pair of symbols in the corpus, merges the single most frequent pair into a new symbol, and repeats. Early merges produce two-character tokens; later ones glue those into longer subwords. The number of merges sets the final vocabulary size, trading sequence length (more merges, fewer tokens per word) against vocabulary size.

## Pre-tokenization: merges stay inside words

A BPE token never spans more than one word, and the reason is **pre-tokenization**. Before BPE runs, the tokenizer normalizes the text and splits it into words (the full preprocessing front end is its own topic, see [[tokenization-pipeline]]). BPE then counts and merges pairs **only within** each of those pieces: it counts `("u", "g")` inside `hug`, but never a pair straddling the boundary between two words, because the words are processed as separate lists. So a learned token is always a whole pre-token or a piece of one, never two words glued together. In that sense the merge search "only looks up to the next boundary." (The original 1994 compression BPE had no notion of words and could merge across anything; NLP BPE adds pre-tokenization precisely to keep merges within words.)

What counts as a "word" is set by the pre-tokenizer, which is why GPT-2 tokens often start with `Ġ`: GPT-2 attaches a single leading space to the following word and renders that space as `Ġ`, so `Ġthe` is the single unit space-then-"the". A token can therefore contain a space, but only the one leading space of a single word, never a space joining two. Punctuation is split into its own unit (`the.` becomes `Ġthe` and `.`), which is part of how GPT-2 avoids near-duplicate tokens (see the GPT-2 rule below).

:::example Worked example: training on a tiny corpus
Take a tiny corpus of five words with these counts, the base vocabulary being the letters that appear, `["b", "g", "h", "n", "p", "s", "u"]`:

```text
("hug", 10), ("pug", 5), ("pun", 12), ("bun", 4), ("hugs", 5)
```

Split each word into characters and count adjacent pairs across the whole corpus (weighting by word frequency):

- `("u","g")` appears in `hug`, `pug`, `hugs`: $10 + 5 + 5 = 20$
- `("u","n")` appears in `pun`, `bun`: $12 + 4 = 16$
- `("h","u")` appears in `hug`, `hugs`: $10 + 5 = 15$, and so on.

The most frequent pair is `("u","g")` at 20, so the **first merge** is `("u","g") -> "ug"`. Re-split and recount, and the most frequent pair is now `("u","n")` at 16, the **second merge**. Recount again and `("h","ug")` wins at 15, the **third merge**, giving the first three-letter token. The corpus and vocabulary evolve like this:

| After merge | rule | corpus (as token lists) |
| --- | --- | --- |
| (start) | – | `h u g` · `p u g` · `p u n` · `b u n` · `h u g s` |
| 1 | `u g → ug` | `h ug` · `p ug` · `p u n` · `b u n` · `h ug s` |
| 2 | `u n → un` | `h ug` · `p ug` · `p un` · `b un` · `h ug s` |
| 3 | `h ug → hug` | `hug` · `p ug` · `p un` · `b un` · `hug s` |

Training continues until the target vocabulary size is reached. The learned **merge list, in order**, is the model: it is replayed at tokenization time.
:::

## Tokenizing new text

A new word is tokenized by splitting it into base symbols and applying the learned merges **in the order they were learned**.

:::example Tokenizing with the three rules
With the merges `u g → ug`, `u n → un`, `h ug → hug`:

- `bug` → `b u g` → `["b", "ug"]`
- `hugs` → `h u g s` → `["hug", "s"]`
:::

:::warning Character-level BPE can emit unknown tokens; byte-level cannot
With a character-level vocabulary, an unseen character has no base token, so `mug` → `["[UNK]", "ug"]` (the letter `m` was never in the corpus) and `thug` → `["[UNK]", "hug"]`. A byte-level vocabulary never hits this case, because all 256 byte values are already base tokens (next section).
:::

## A minimal implementation

This self-contained version reproduces the worked example exactly (no external tokenizer). It is the un-optimized, general algorithm, not a production tokenizer.

```python bpe.py
from collections import defaultdict

word_freqs = {"hug": 10, "pug": 5, "pun": 12, "bun": 4, "hugs": 5}

# split each word into characters
splits = {w: list(w) for w in word_freqs}

# count adjacent pairs (within words)
def pair_freqs(splits):
    pf = defaultdict(int)
    for w, f in word_freqs.items():
        s = splits[w]
        for i in range(len(s) - 1):
            pf[(s[i], s[i + 1])] += f
    return pf

# merge a pair everywhere it occurs
def apply_merge(a, b, splits):
    for w, s in splits.items():
        i, out = 0, []
        while i < len(s):
            if i < len(s) - 1 and s[i] == a and s[i + 1] == b:
                out.append(a + b); i += 2
            else:
                out.append(s[i]); i += 1
        splits[w] = out

# repeat: merge the most frequent pair
merges = []
for _ in range(3):
    best = max(pair_freqs(splits), key=pair_freqs(splits).get)
    merges.append(best)
    apply_merge(*best, splits)

# merges == [('u','g'), ('u','n'), ('h','ug')]

# apply learned merges, in order
def tokenize(word):
    s = list(word)
    for a, b in merges:
        i, out = 0, []
        while i < len(s):
            if i < len(s) - 1 and s[i] == a and s[i + 1] == b:
                out.append(a + b); i += 2
            else:
                out.append(s[i]); i += 1
        s = out
    return s

# tokenize("bug") == ['b', 'ug']
# tokenize("hugs") == ['hug', 's']
```

The only thing real tokenizers add around this core is a normalization and pre-tokenization front end (which splits the raw text into the `word_freqs` keys) and a byte-level base vocabulary.

## Running it on real text

The toy corpus keeps the merges easy to follow, but the same algorithm scales straight to real text. These cells, embedded from a notebook (`notebooks/byte-pair-encoding/explore.ipynb`), run it on the tiny-Shakespeare dataset. Pre-tokenization lower-cases the text and splits it into words (the word-count table below); BPE then learns merges over those words, and the first ones it picks are exactly the common English letter pairs (`th`, `ou`, `an`, `er`, `in`), soon gluing `th` and `e` into `the`. Each merge shortens the encoded corpus, as the plot shows.

```notebook byte-pair-encoding/explore.ipynb
cells: word-counts, merge-loop, vocab-growth
```

### Try it live

Drag the slider to change the number of merges and watch the learned merges and a word's tokenization update. This runs the real BPE code in your browser, so the first click downloads a small Python runtime (a few seconds, once).

```notebook byte-pair-encoding/explore.ipynb
cells: merge-interactive
interactive
```

## Character level versus byte level

The base vocabulary can be **characters** or **bytes**, and the choice decides what counts as an atom.

- **Character level.** The base vocabulary is the set of characters seen in training. For a lower-cased English alphabet that is just 26 symbols (`a`...`z`); any character not in that set becomes the unknown token. Covering all of Unicode this way needs a base vocabulary of over 130,000 entries before a single merge.
- **Byte level.** Treat the text as its raw UTF-8 **bytes** and let the base vocabulary be the 256 possible byte values. Every possible string is some sequence of bytes, so **no input is ever out-of-vocabulary**; there is no unknown token at all.

The simplest way to see the difference is that for plain ASCII there is **no** difference. Each letter `a`...`z` is exactly one byte (`a` is byte `0x61`), so for a lower-cased alphabet byte-level BPE and character-level BPE start from the identical base symbols and behave the same. The two only diverge on non-ASCII input. The character `é` is two UTF-8 bytes (`0xC3 0xA9` = `195, 169`), so `café` is the byte sequence `[99, 97, 102, 195, 169]`: a character-level model needs `é` in its vocabulary or emits an unknown token, whereas a byte-level model just represents it as two byte-tokens that merges may later join. The cost of byte level is that rare or non-Latin characters start as several byte-tokens; the benefit is total coverage with a 256-symbol base.

GPT-2 adds one presentational trick: it maps each of the 256 byte values to a printable Unicode character, so the vocabulary and merges are over visible symbols rather than raw control bytes. The space byte `0x20` maps to `Ġ` (Unicode `chr(288)`), which is why GPT-2 tokens look like `Ġthe` for " the". This is the same `Ġ` seen in any GPT-2 tokenizer output.

## Punctuation, spaces, and the GPT-2 rule

In the general case, pre-tokenization is what keeps punctuation and whitespace tidy: by separating letters, digits, and punctuation into different units, it stops BPE from gluing a word to its trailing punctuation and producing near-duplicate tokens.

[[gpt2-2019]] makes this explicit. It calls BPE "a practical middle ground between character and word level language modeling," but notes that "directly applying BPE to the byte sequence results in sub-optimal merges": the greedy frequency heuristic would learn "many versions of common words like dog" such as `dog.`, `dog!`, `dog?`, wasting vocabulary slots. Its fix is a rule: "prevent BPE from merging across character categories for any byte sequence," with "an exception for spaces." So letters never merge with the following punctuation, but a leading space may attach to a word. In the released GPT-2 code this rule is implemented by a pre-tokenization regular expression that first splits the text into runs of letters (with an optional leading space), runs of digits, runs of punctuation, contractions (`'s`, `'t`, ...), and whitespace, and only then runs BPE inside each run.

The payoff, in the paper's words, is that the model can "assign a probability to any Unicode string," letting it "evaluate our LMs on any dataset regardless of pre-processing, tokenization, or vocab size." GPT-2's final vocabulary is **50,257** tokens: 256 base byte values, 50,000 learned merges, and one special `<|endoftext|>` token. Because every byte is already in the base vocabulary, GPT-2 has no unknown token.

This byte-level vocabulary is what feeds the token [[word-embeddings|embeddings]] at the bottom of the [[transformer]] stack.
