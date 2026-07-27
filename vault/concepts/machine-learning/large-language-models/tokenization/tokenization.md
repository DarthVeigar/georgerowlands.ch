---
title: Tokenization
type: concept
created: 2026-06-24
updated: 2026-07-15
tags: [transformer, reference]
status: draft
sources: ["src:c339df2c87", "src:66632b8539", "src:8c138bbe68", "[[tokens-to-characters-2025]]"]
---

# Tokenization

**Tokenization** turns raw text into the sequence of discrete units a model actually consumes. A **token** is an entry in a fixed **vocabulary**, and a **tokenizer** maps a string to a list of token ids that index into that vocabulary. Everything downstream, the [[word-embeddings|embedding]] lookup and the whole [[language-modeling|language model]], operates on those ids, never on characters directly.

The core difficulty is choosing what a token should be. Text is a sequence of symbols from an alphabet, written $\mathbf{y}\in\Sigma^*$ (see [[formal-languages]] for $\Sigma^*$), and the vocabulary has to be finite. On this page $\Sigma$ always means the **character** alphabet, single symbols and nothing larger, because tokenization is precisely the question of how those characters get grouped. Two obvious choices each fail:

- **Whole words.** The vocabulary can never be complete. Spelling mistakes, proper names, invented words ("blamestorming"), numbers, and emojis are all **out of vocabulary (OOV)**. The early fix, a single `[UNK]` token for anything unseen, throws away information: "The calender is too full" (a misspelling) loses the word entirely, and a name like "Vladimir" that should be copied through a translation system becomes `[UNK]`.
- **Characters (or bytes).** Nothing is ever OOV, but sequences get very long, so the model spends its context and compute on many tiny steps.

**Subword** tokenization is the middle ground: a finite vocabulary of characters, frequent subwords, and whole common words. A word in the vocabulary is one token, and a rare word breaks into known pieces. This is the compromise worth making: average sequence length is far shorter than with characters, frequent patterns collapse into single tokens, and both tokenization and detokenization run in linear time. [[byte-pair-encoding|Byte-pair encoding]] is the dominant way to build such a vocabulary, and byte-level BPE removes OOV entirely by starting from the 256 byte values.

:::note Why text needs this step and images do not
An image arrives as a fixed-size grid of numbers that already vary continuously, so a model can consume the pixels directly and a small perturbation of the input is a small perturbation of the meaning. Text has neither property. It is a sequence of **discrete** units with no metric between them, and it is of **variable length**. Something has to decide what the indivisible unit is before any of the usual machinery applies.

That decision is not neutral bookkeeping. It fixes the average sequence length, and therefore the compute; it fixes how much capacity is spent on the vocabulary; and it fixes which strings the model can represent at all. Choosing the units is already a modelling decision, made before the model exists.
:::

## The tokenization pipeline

Before a subword model like [[byte-pair-encoding|BPE]] sees text, most tokenizer pipelines run two preprocessing steps, **normalization** and optional **pre-tokenization**. Their rules determine what distinctions the tokenizer preserves and which symbol sequences the subword model is allowed to combine.

![A common tokenization pipeline: raw text is normalized and may be split into pre-tokens before the subword model produces token ids.](../../../../assets/tokenization/pipeline.svg)

### Normalization

Normalization is general cleanup of the raw string before anything is split. Typical operations are collapsing redundant whitespace, lower-casing, stripping accents, and applying a Unicode normalization form (NFC or NFKC) so that visually identical strings with different code points become the same bytes. For example:

:::example A possible normalization rule
A normalizer configured to lower-case and strip accents turns `"Héllò hôw are ü?"` into `"hello how are u?"`. A different normalizer may preserve casing and accents.
:::

Normalization is lossy by design: once "Héllò" becomes "hello", the original casing and accents are gone.

### Pre-tokenization

Pre-tokenization splits normalized text into smaller pieces, often words or runs of letters, digits, punctuation, and whitespace. When the subword model is applied independently to each piece, **those pieces become boundaries it cannot cross**. A learned token can then cover all or part of one pre-token, but never two separate pre-tokens. Tokenizers often also track the character **offset** of each piece, which allows a token to be mapped back to its span in the original text.

The rules differ by tokenizer, and the differences are visible on a single example with a double space, `"Hello, how are  you?"`:

| Example rule set | Splits on | Space handling | Possible pre-tokens |
| --- | --- | --- | --- |
| Word-and-punctuation splitting | whitespace and punctuation | dropped and repeated spaces collapsed | `Hello` `,` `how` `are` `you` `?` |
| Whitespace-preserving splitting | whitespace and punctuation | retained as explicit `␠` symbols | `Hello` `,` `␠how` `␠are` `␠` `␠you` `?` |
| Whitespace-only splitting | whitespace | represented by a visible `␠` marker | `␠Hello,` `␠how` `␠are` `␠you?` |

These are illustrative rule sets, not prescribed implementations. The first cannot reconstruct the original spacing. The second preserves every space, with `␠` used here only to make spaces visible. The third keeps punctuation attached to neighboring text while using the same visible space marker. A real tokenizer may combine these choices differently.

### Whitespace as an ordinary symbol

One general design is to treat normalized text as a sequence of characters or bytes and represent each space with an ordinary visible marker, written here as `␠`. This avoids language-specific word splitting, which is useful for languages that do not mark every word boundary with a space. It can also make tokenization **reversible**: if every space is preserved, decoding can concatenate the tokens and turn the marker back into a space. A pipeline that drops or collapses whitespace cannot recover the normalized text exactly. Newer byte-level tokenizers take this route and do not rely on blank space for word segmentation at all.

### Where the subword model fits

After preprocessing, the subword algorithm turns the remaining symbol sequences into vocabulary entries. If the pipeline created hard pre-token boundaries, the algorithm operates independently inside each one. Without those boundaries, it operates directly on the normalized character or byte stream. Three common subword approaches differ in how they build and apply their vocabularies:

- **[[byte-pair-encoding]].** Start from a small base vocabulary, learn ordered merges of frequent adjacent pairs, and encode by replaying those merges.
- **WordPiece.** Learn a vocabulary of reusable subwords and commonly encode a word by repeatedly taking the longest vocabulary entry that matches its remaining prefix. Exact vocabulary-training procedures vary by implementation.
- **Unigram.** Start with many candidate tokens, prune candidates under a probabilistic objective, and encode using a high-probability segmentation.

Whichever approach is used, the tokenizer maps text to token ids that a model can turn into [[word-embeddings|embedding vectors]]. The preprocessing choices are part of the tokenizer itself, not properties of the downstream model architecture.

## One string, many tokenizations

It is tempting to think of a tokenizer as a reversible encoding, but it is not a bijection. Write the tokenizer as a function $\tau : \Sigma^* \to \Delta^*$ from character strings over the alphabet $\Sigma$ to token strings over the token vocabulary $\Delta$, and the detokenizer as $\kappa : \Delta^* \to \Sigma^*$ going back. Reading tokens back out always recovers the text, so $\kappa \circ \tau = \mathrm{id}_{\Sigma^*}$:

![The tokenizer τ maps text to one token string and the detokenizer κ maps back, and the round trip κ∘τ recovers the original text, but τ∘κ does not, because many token strings decode to the same text.|520](../../../../assets/tokenization/tokenizer-detokenizer.svg)

Two alphabets are in play here, and keeping them apart is the whole point of this section: $\Sigma$ holds characters, $\Delta$ holds tokens, and a language model is a distribution over $\Delta^*$, never over $\Sigma^*$. Every other page in this track only ever needs the token level, so it drops the distinction and calls the model's alphabet $\Sigma$. What [[language-modeling]] writes as $\Sigma$ is what this page writes as $\Delta$.

The reverse composition is **not** the identity. Many different token strings decode to the same text, and $\tau$ picks exactly one of them. Take the BPE codebook `{forest, lo, est, a…z}`. It tokenizes `forest` as the single token `[forest]`, but `[f, o, r, est]` and `[f, o, r, e, s, t]` also decode to "forest". BPE emits the one produced by replaying its learned merges in order, the **canonical tokenization**. So $\tau$ is far from surjective: the vast majority of token strings in $\Delta^*$ are valid decodings that $\tau$ would never produce. These units are an artifact of a greedy compressor, chosen to shorten sequences rather than to be linguistically meaningful.

This has two consequences for the model's probabilities:

- **The principled probability of a string is a sum over tokenizations.** The probability a token-level model assigns to a piece of text should marginalize over every way to tokenize it,
   $$
   p(\mathbf{y}) = \sum_{\mathbf{t}\,:\,\kappa(\mathbf{t}) = \mathbf{y}} p_\Delta(\mathbf{t}).
   $$
   In practice models train and score on the single canonical tokenization instead. This empirical shortcut works well but is not the same quantity. [[tokens-to-characters-2025|Vieira et al. (2025)]] show the marginal is actually computable, exactly or approximately with a beam, which converts a token-level model into a genuine character-level one and even improves its compression rate.
- **Probability leaks onto noncanonical strings.** The model is a distribution over all of $\Delta^*$, so it places some mass on the noncanonical token strings that $\tau$ never emits and that never appeared in training. That mass is wasted, so the probability assigned to canonically reachable text is strictly less than one, $P(\Sigma^*) < 1$.

:::example Putting numbers on the two consequences
Take a model whose vocabulary can spell the word `at` two ways, as the single token `[at]` or as the pair `[a, t]` (both decode to "at"), and suppose it assigns

$$
p_\Delta([\texttt{at}]) = 0.6, \qquad p_\Delta([\texttt{a}, \texttt{t}]) = 0.1,
$$

with the remaining $0.3$ spread over token strings that spell other text.

**Consequence 1.** The probability of the *text* "at" is the mass on every token string that decodes to it:

$$
p(\text{"at"}) = p_\Delta([\texttt{at}]) + p_\Delta([\texttt{a}, \texttt{t}]) = 0.6 + 0.1 = 0.7.
$$

Scoring only the canonical `[at]` reports $0.6$ and misses the $0.1$ hiding on `[a, t]`.

**Consequence 2.** That $0.1$ sits on a token string $\tau$ can never output, because $\tau(\text{"at"}) = [\texttt{at}]$ every time. So if you score every possible text by its canonical tokenization alone and add the results up, each stray bit of noncanonical mass is left out and the total falls short of one:

$$
\sum_{\mathbf{y} \in \Sigma^*} p_\Delta(\tau(\mathbf{y})) = 1 - (\text{mass on noncanonical token strings}) < 1.
$$

Here that leaves $0.6 + 0.3 = 0.9$. The model spent $0.1$ describing "at" a second way, and from the canonical point of view that probability is simply lost.
:::

### The prompt boundary problem

The two consequences come back to bite at inference in the **prompt boundary problem**. When you send a prompt as text, the tokenizer commits to its canonical tokenization $\tau(\text{prompt})$, which locks in one token path. But the text you want next can re-tokenize *across* that boundary, so that $\tau(\text{prompt} + \text{continuation}) \ne \tau(\text{prompt}) + (\text{tokens of the continuation})$. You are then conditioning the model on a prefix that is not the canonical tokenization of any full string, and those noncanonical prefixes are exactly the ones it never saw in training, so it gives the natural continuation almost no probability. The classic trigger is a **trailing space**.

:::warning A trailing space wrecks the continuation
Take the prompt `"In the kingdom of the blind, the"`. Its canonical BPE encoding ends with `␠the` (space-then-"the") as one token, id 262, and the model continues fluently, assigning the natural next token `␠one` (id 530) probability $0.98$.

Add one trailing space, `"In the kingdom of the blind, the "`. Now that space is its own token (id 220), and `␠the␠` is no longer a canonical prefix of `␠the␠one`: the model would have to continue with a token that starts mid-word (`one`, id 505). The probability of the sensible continuation collapses to about $5\times10^{-7}$, and the model instead produces something incoherent. (Example and numbers from [[tokens-to-characters-2025|Vieira et al., 2025]].)

Practical rule: do not end a prompt with a trailing space. Strip it, and let the model add the space as part of its next token.
:::

There is a training-time counterpart. **BPE dropout** deliberately randomly drops merges while encoding training text, so the model sees many noncanonical segmentations of the same word rather than only the canonical one. This teaches it that a word has multiple tokenizations, softening boundary effects and adding robustness to misspellings (see [[byte-pair-encoding]]).

## Special tokens

Not every token comes from the text. **Special tokens** are vocabulary entries the tokenizer inserts to carry structure, not content. The subword compressor never learns them and the model does not emit them in ordinary positions (with the exception of an end token).

![Special tokens are entries appended to the vocabulary. Here a word-level vocabulary is extended with `<|unk|>` (id 783) for out-of-vocabulary words and `<|endoftext|>` (id 784) to separate documents. Figure from Raschka, Build a Large Language Model (From Scratch), ch. 2.|520](../../../../assets/tokenization/special-tokens-vocab.png)

The common ones:

- **`[BOS]` / `[EOS]`** (also written `<s>` / `</s>`): beginning-of-sequence and end-of-sequence markers. `[BOS]` gives the first real token a left context to attend to. This is worth lining up with the theory: the first draw of a generated string conditions on the **empty prefix** $\epsilon$, and `[BOS]` is how an implementation hands that empty prefix to a network that needs at least one input vector to run. So $p_{\mathrm{SM}}(\cdot \mid \epsilon)$ on the decoding pages and "condition on `[BOS]`" in code are the same step. `[EOS]` is the other end, how an autoregressive model signals that generation is finished, which is what [[beam-search]] and [[sampling-adapters]] watch for to stop. GPT-2 folds both roles into a single `<|endoftext|>` token that also separates documents (see [[byte-pair-encoding]]).
- **`[UNK]`**: the fallback for input the vocabulary cannot represent. It is only needed by character-level or word-level vocabularies. Byte-level BPE has no unknown token because every byte is already in the base vocabulary.
- **`[PAD]`**: filler that makes every sequence in a batch the same length. The attention mask zeroes it out so it never influences other positions.
- **`[CLS]` and `[SEP]`**: BERT's **classification** and **separator** tokens. `[CLS]` is a single dummy token prepended to every input. It has **no meaning drawn from the text**: it is a fixed symbol occupying position zero. What makes it useful is that training gives that position a job: BERT's next-sentence-prediction objective and every downstream classification head read the final-layer vector at the `[CLS]` position, so gradients push the encoder to route whole-sequence information into it. This is learned, not automatic. Before finetuning the raw `[CLS]` vector is **not** a good sentence embedding, and it becomes one only because a task trains that slot to summarize the input. `[SEP]` marks the boundary between two packed segments (sentence A and sentence B) and the end of the input, and a learned segment embedding tells the model which side each token is on.

:::example The [CLS] token as a fixed handle for classification
Say we want to label a movie review as positive or negative. The tokenizer wraps the sentence in the special tokens [[bert|BERT]] was trained with:

```text
[CLS] this movie was great [SEP]
```

BERT runs its bidirectional [[attention]] over all six positions, so the vector it produces at position 0, the `[CLS]` slot, has attended to every word and can stand for the whole review. We then read **only that one vector** $\mathbf{h}_{\texttt{[CLS]}} \in \mathbb{R}^{768}$ and pass it through a small linear head to the two label scores:

$$
\mathbf{z} = \mathbf{W}\,\mathbf{h}_{\texttt{[CLS]}} + \mathbf{b}, \qquad \mathbf{W}\in\mathbb{R}^{2\times 768},
$$

and a softmax over $\mathbf{z}$ gives $P(\text{positive})$ and $P(\text{negative})$.

The point of the dedicated token is that classification gets **one fixed position to read**, whatever the input length: you always take the output at index 0 instead of pooling over a variable number of word vectors. During finetuning, the cross-entropy loss on $\mathbf{z}$ back-propagates through $\mathbf{h}_{\texttt{[CLS]}}$, and that is exactly what teaches the encoder to pack a sentence-level summary into that slot. The word positions keep their own vectors for token-level tasks like tagging, while `[CLS]` is reserved for whole-sequence decisions.
:::

One more special token reuses that exact mechanism:

- **`[MASK]`**: the placeholder at corrupted positions in masked language modeling. It is read by the same mechanism shown for `[CLS]` in the example above, with only the head and the target changed: [[bert|BERT]] reads the final-layer vector **at each masked position** and passes it through a head that is a softmax over the whole vocabulary, trained to recover the original hidden token rather than to pick a class label. Same read-the-vector-then-attach-a-head picture, different output space (see [[language-modeling]]).

## Chat templates

Special tokens are also how a base model becomes a **chat** model. An instruction-tuned model is trained on conversations laid out in a fixed format, where each turn is wrapped in delimiter tokens that mark the speaker's role. A **chat template** is a small [Jinja](https://jinja.palletsprojects.com/) template stored on the tokenizer (`tokenizer.chat_template`) that renders a list of role and content messages into exactly that token string, so you never assemble the delimiters by hand.

Qwen3, for example, uses the ChatML format, with `<|im_start|>` and `<|im_end|>` marking the start and end of each turn:

```python
from transformers import AutoTokenizer
tok = AutoTokenizer.from_pretrained("Qwen/Qwen3-0.6B")
messages = [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "Hi!"},
]
print(tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True))
```

renders to the ChatML string:

```text
<|im_start|>system
You are a helpful assistant.<|im_end|>
<|im_start|>user
Hi!<|im_end|>
<|im_start|>assistant
```

`apply_chat_template` inserts the role delimiters and, with `add_generation_prompt=True`, appends the opening `<|im_start|>assistant` line so the model knows it is its turn to continue. Different families use different delimiters (Llama, Mistral, and Gemma each have their own), which is why you let the tokenizer's template build the prompt rather than hard-coding a format. The [Transformers chat-templating guide](https://huggingface.co/docs/transformers/en/chat_templating) documents the API and how to write or override a template.

## Inspecting a tokenizer

When you load a model with `AutoTokenizer`/`AutoModel`, the returned tokenizer object carries its own identity and configuration, so you can check which tokenizer and vocabulary you actually got rather than guessing from the model name.

```python
from transformers import AutoTokenizer
tok = AutoTokenizer.from_pretrained("Qwen/Qwen3-0.6B")

tok.name_or_path         # 'Qwen/Qwen3-0.6B'      the checkpoint it came from
type(tok).__name__       # 'Qwen2TokenizerFast'   the implementation class
tok.is_fast              # True                   backed by the Rust `tokenizers` lib
tok.vocab_size           # 151643                 size of the base vocabulary
len(tok)                 # 151669                 vocab_size + added/special tokens
tok.special_tokens_map   # {'eos_token': '<|im_end|>', 'pad_token': '<|endoftext|>', ...}

# the fast tokenizer exposes its underlying subword model
tok.backend_tokenizer.model.__class__.__name__   # 'BPE'
```

The exact values are version-dependent, but the fields are stable: `name_or_path` traces the source checkpoint, the class name and `is_fast` identify the implementation, `special_tokens_map` lists the structural tokens the model expects, and `backend_tokenizer.model` names the subword algorithm. Full metadata also lives in the `tokenizer_config.json` on the model's Hub page, and `AutoConfig.from_pretrained(...)` returns the matching model config.
