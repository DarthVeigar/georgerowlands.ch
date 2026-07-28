---
title: BERT
type: concept
created: 2026-07-08
updated: 2026-07-28
tags: [transformer, architecture, training]
status: draft
sources: ['[[bert-2018]]', '[[roberta-2019]]', '[[albert-2019]]', src:d44d17cb61, src:7be2edb99d, src:e99b21bf44, src:0dd9d4578e]
---

# BERT

**BERT** (Bidirectional Encoder Representations from Transformers, Google, [[bert-2018|Devlin et al. 2018]]) is a stack of [[transformer]] **encoder** blocks and nothing else. The original Transformer is an encoder-decoder: an encoder reads the source sentence and a decoder generates the target, a shape built for translation. BERT keeps only the encoder half. Because there is no decoder and no causal mask, every token attends to every other token on both its left and its right. That full, bidirectional self-attention is the whole idea, and the name: a **Bidirectional Encoder**. By contrast [[gpt|GPT's masked decoder]] attends only leftward, since it is built for left-to-right next-token prediction, and the earlier [[contextualized-word-embeddings|ELMo]] is only shallowly bidirectional, a forward and a backward language model glued together.

Why this mattered: BERT showed that a single Transformer encoder, pretrained once on a huge unlabeled corpus, becomes a general-purpose language-understanding model. Adding only a small task head and finetuning it produced state-of-the-art results across a wide range of downstream tasks at once, single-sentence classification (sentiment, acceptability), sentence-pair tasks (entailment, paraphrase, similarity), extractive question answering, and sequence tagging (named-entity recognition). The team open-sourced the code and released downloadable pretrained weights, so anyone could drop BERT in as a ready-made component instead of training a language model from scratch.

That was a break from how NLP transfer had worked before. Earlier transfer was mostly **feature-based**: pretrain static [[word-embeddings|word embeddings]] ([[word2vec]], [[glove|GloVe]]), or later contextual embeddings ([[contextualized-word-embeddings|CoVe and ELMo]]), then feed those frozen vectors as inputs to a bespoke, task-specific architecture trained from scratch for each task. [[gpt|GPT]] had just shown you could instead finetune a whole pretrained Transformer decoder. BERT did the same with an encoder and usually beat the feature-based predecessors. BERT can still be used their way too, as a source of contextual word embeddings like CoVe and ELMo but stronger, which the feature-extraction section below covers.

The recipe is two steps: **pretrain** once on a large unlabeled corpus (expensive, done by whoever releases the weights), then **finetune** on a much smaller labeled dataset for each task (cheap). The costly language learning happens once and is reused everywhere.

![BERT is developed in two steps: pretraining on a large unlabeled corpus (done once, downloadable), then finetuning on a smaller labeled dataset for each downstream task.|560](../../../../assets/bert/bert-transfer-learning.png)

## Architecture

BERT is a stack of identical Transformer encoder blocks. Each block applies [[multi-head-attention|self-attention]] so every position mixes in information from all others, passes the result through a feed-forward network, and hands it up to the next block. The paper releases two sizes:

| | Layers | Hidden size | FFN size | Heads | Parameters |
| --- | --- | --- | --- | --- | --- |
| BERT-base | 12 | 768 | 3072 | 12 | 110M |
| BERT-large | 24 | 1024 | 4096 | 16 | 340M |

**Inputs.** The first token is always a special **`[CLS]`** token. Its output vector serves as the pooled representation of the whole sequence for classification. When a task needs two sentences (a question and a passage, a premise and a hypothesis), they are packed into one sequence separated by a **`[SEP]`** token, so the same architecture handles both single sentences and sentence pairs.

Each position starts as the sum of three learned vectors: its token embedding, its [[positional-encoding|position embedding]], and a segment embedding that marks whether it belongs to sentence A or B. If token $y_i$ occurs at position $i$ in segment $s_i \in \{A,B\}$, then

$$
\mathbf{x}_i = \mathbf{E}_{y_i,:} + \mathbf{P}_{i,:} + \mathbf{S}_{s_i,:}.
$$

The sum keeps the hidden width fixed while carrying three kinds of information. The token embedding says **what** the token is, the position embedding says **where** it occurs, and the segment embedding says **which input span** it belongs to.

Original BERT learns only two segment vectors, $\mathbf{S}_{A,:}$ and $\mathbf{S}_{B,:}$. They are also called **token-type embeddings**. For a single-sentence input, every position uses segment A. For a sentence pair, `[CLS]`, the first sentence, and its `[SEP]` use A, while the second sentence and its final `[SEP]` use B. These vectors do not summarize either sentence or encode its meaning. They are reusable labels that mark membership in the first or second span.

The word **sentence embedding** is therefore potentially misleading here. In descriptions of BERT it can refer to two entirely different things:

| Term | What it is | What it does |
| --- | --- | --- |
| A/B segment embedding | One of two learned input vectors, repeated at every position in a span | Labels a token as belonging to the first or second input span |
| `[CLS]` output vector | A contextual output produced after all Transformer layers | Represents the whole packed sequence for NSP or a downstream classifier |

Neither is a pretrained word embedding. Original BERT does not start with imported word2vec or GloVe vectors: its WordPiece token embeddings, position embeddings, A/B segment embeddings, Transformer, and pretraining heads are initialized as model parameters and learned during BERT pretraining. The A/B vectors provide structural information about the packed input. The contextual `[CLS]` representation is computed from that input.

:::example Segment labels in a packed pair

Suppose BERT receives a premise followed by a hypothesis:

```text
token:   [CLS] A dog ran . [SEP] An animal moved . [SEP]
segment:   A   A  A   A  A   A   B    B     B   B   B
```

The word identity can change and the second span can begin at a different absolute position, but each token still receives a stable indication of its role. Token, position, and segment embeddings therefore answer three different questions: what token is this, where is it, and which side of the pair supplied it?
:::

Why is this useful when `[SEP]` already marks the boundary? `[SEP]` is one token at one location. In principle, a Transformer could learn to find that token and infer which side every other token lies on. The segment embedding writes that answer directly into every input vector before the first attention layer. This is a small inductive bias for pair tasks such as question answering and natural-language inference, where identical words can play different roles depending on whether they came from the question or passage, or from the premise or hypothesis. Because attention computes queries, keys, and values from $\mathbf{x}_i$, it can learn to use the segment direction to favor within-segment context, compare corresponding material across segments, or treat the two spans differently.

The segment vectors have no separate training objective. They are randomly initialized parameters in a two-row matrix $\mathbf{S}$ and are optimized jointly with the token embeddings, position embeddings, and Transformer layers. They were not added to compensate for using pretrained word embeddings. Backpropagation passes through the addition above. In particular, the gradient reaching one segment vector accumulates the input gradients from every position carrying that label:

$$
\nabla_{\mathbf{S}_{A,:}} L
= \sum_{i:s_i=A} \nabla_{\mathbf{x}_i} L,
\qquad
\nabla_{\mathbf{S}_{B,:}} L
= \sum_{i:s_i=B} \nabla_{\mathbf{x}_i} L.
$$

Masked language modelling rewards segment vectors when they help predict masked tokens from the packed context. Next sentence prediction also sends a sentence-pair signal through the `[CLS]` output, giving the model an incentive to distinguish and relate the A and B spans. During downstream fine-tuning, the segment vectors normally keep learning with the rest of BERT unless the encoder is frozen.

Segment embeddings are a helpful interface choice, not a fundamental requirement of self-attention. Original BERT supports only A and B, so these are not general sentence numbers. Later models can omit this distinction or use a single token type, showing that a model may instead learn span structure from separators and context.

BERT tokenizes with **WordPiece**, a subword scheme close to [[byte-pair-encoding|BPE]] (see [[tokenization]]), with a 30,000-token vocabulary. Like BPE it learns merge rules greedily, but instead of merging the most frequent pair it merges the pair with the highest score

$$
\text{score} = \frac{\text{freq}(a, b)}{\text{freq}(a)\,\text{freq}(b)},
$$

which favors merging pieces that occur together more often than their individual frequencies would predict.

**Outputs.** Each position emits a vector of size *hidden* (768 in BERT-base), a contextual representation of that token. Downstream use is a matter of which output vectors you read: the `[CLS]` vector for a sequence-level label, or the per-token vectors for token-level tasks.

![Every input position produces one output vector of size *hidden* (768 in BERT-base). The `[CLS]` position's vector is highlighted, since it is the one read for sequence-level classification.|420](../../../../assets/bert/bert-output-vector.png)

## Finetuning to downstream tasks

For a downstream task, add a small output layer on top and finetune the whole model end to end. Which task a head solves comes down to which output vectors it reads. The paper groups the options into four shapes.

![The four task shapes the BERT paper covers, each reading different output positions of the same finetuned encoder.](../../../../assets/bert/bert-tasks.png)

Three of the four are immediate. **Single-sentence classification** (sentiment, acceptability) and **sentence-pair classification** (entailment, paraphrase, similarity) both read the single `[CLS]` vector and pass it to a small classifier, differing only in whether one or two sentences were packed into the input. **Sequence tagging** (named-entity recognition) instead classifies every token from its own output vector. Single-sentence classification is the simplest of all: the `[CLS]` vector feeds a single-layer network, and almost all the work is done by the pretrained encoder.

![Single-sentence classification: the `[CLS]` output vector is passed to a small feed-forward classifier that predicts the label (for example spam or not spam).|420](../../../../assets/bert/bert-classifier.png)

**Question answering** is the one that does not fit the read-one-position mould, so it is worth spelling out. The question is packed as sentence A and the passage as sentence B, and the answer is a contiguous span of passage tokens, so the head must pick that span's **start** and **end** positions rather than emit a class. Finetuning adds only two learned vectors, a start vector $\mathbf{s} \in \mathbb{R}^{d}$ and an end vector $\mathbf{e} \in \mathbb{R}^{d}$ (with $d$ the hidden size), shared across all positions. For each passage token $i$ with final-layer output vector $\mathbf{T}_i \in \mathbb{R}^{d}$, a dot product scores how well that token starts the answer, and a softmax over every passage position turns those scores into a distribution (and likewise for the end):

$$
P_{\text{start}}(i) = \frac{e^{\,\mathbf{s}^{\top}\mathbf{T}_i}}{\sum_{j} e^{\,\mathbf{s}^{\top}\mathbf{T}_j}},
\qquad
P_{\text{end}}(i) = \frac{e^{\,\mathbf{e}^{\top}\mathbf{T}_i}}{\sum_{j} e^{\,\mathbf{e}^{\top}\mathbf{T}_j}} .
$$

Training maximizes the log-probabilities of the correct start and end tokens. At inference the predicted answer is the span $(i, j)$ with $j \ge i$ that maximizes $\mathbf{s}^{\top}\mathbf{T}_i + \mathbf{e}^{\top}\mathbf{T}_j$. So where classification reads one fixed position (`[CLS]`) and tagging reads each position once, question answering scores every position twice, once as a candidate start and once as a candidate end, and never adds a classifier over a fixed label set at all.

## Pretraining objectives

The architecture above and its finetuning heads only pay off if pretraining teaches the encoder language in the first place. How? The [[gpt|OpenAI transformer]] had a clean answer for a **decoder**: pretrain it with ordinary left-to-right [[language-modeling|language modeling]], predicting each next token, which is well defined precisely because the decoder's masked self-attention hides future tokens. BERT cannot reuse this. It is a **bidirectional** encoder in which every token already attends to every other, so "predict the next token" is trivial: through the stacked layers a token would indirectly see itself. A bidirectional encoder needs objectives built for it. BERT introduces two, trained together.

**Masked language modeling (MLM).** BERT first selects 15% of the WordPiece positions as prediction targets. It then changes the input shown at each selected position using the **80/10/10 replacement rule**. Suppose the selected original token is `hairy`:

- **80% of the time:** the input contains `[MASK]`, but the target remains `hairy`,
- **10% of the time:** the input contains a random token such as `apple`, but the target remains `hairy`,
- **10% of the time:** the input still contains `hairy`, and the target is also `hairy`.

The split applies only to the selected 15%, not to every input token. Across all positions, about 12% become `[MASK]`, 1.5% become random tokens, and 1.5% stay unchanged while still being prediction targets. The remaining 85% are not direct MLM targets, although they still provide context and receive gradients through the encoder. In all three selected cases, the MLM head must predict the original token.

Why sometimes reveal or randomly replace the target? If every selected position became `[MASK]`, pretraining would rely on a symbol that never occurs during finetuning. The random and unchanged cases also prevent the encoder from treating only visible `[MASK]` positions as places where contextual information matters.

![Masked language modeling: 15% of positions are selected as targets, and the model predicts each selected position's original token from its contextual output.|620](../../../../assets/bert/mlm-masked.png)

**Next sentence prediction (NSP).** Some downstream tasks are about the relationship between two sentences (does the hypothesis follow from the premise, does the passage answer the question), which single-sentence MLM never exercises. So BERT adds a second objective: given two sentences A and B, predict from the `[CLS]` vector whether B actually followed A in the corpus. Training data is built so 50% of pairs are genuine successors (`IsNext`) and 50% pair A with a random sentence (`NotNext`). A side effect is that the `[CLS]` output learns to carry sequence-level information.

![Next sentence prediction: the `[CLS]` vector classifies whether sentence B (after `[SEP]`) genuinely follows sentence A.](../../../../assets/bert/nsp.png)

### How MLM and NSP run together

MLM and NSP are not alternating stages in original BERT. A pretraining example is prepared for both objectives and processed in one forward pass:

1. Construct a packed pair, `[CLS] A [SEP] B [SEP]`, choosing B as the true next sentence or a random sentence to create the NSP label. Add A/B segment embeddings to mark which span supplied every token.
2. Select 15% of the WordPiece positions across the packed pair for MLM. Apply the 80% `[MASK]`, 10% random-token, and 10% unchanged corruption rule while retaining each selected token's original identity as its MLM target.
3. Run the corrupted pair through BERT once. The MLM head predicts the original tokens only at the selected positions, while the NSP head predicts `IsNext` or `NotNext` from the same run's `[CLS]` output.
4. Add the two losses and perform one backward update through the shared encoder and input embeddings:

$$
L_{\text{pretrain}} = L_{\text{MLM}} + L_{\text{NSP}}.
$$

Thus the pair construction serves NSP, the token corruption serves MLM, and the resulting input serves both at the same time. Multiple “Mask LM” arrows in an overview diagram are multiple selected token positions contributing to one MLM objective, not separate training phases. Both losses can update the token, position, and segment embeddings because all three are part of the input to the same shared encoder.

That does **not** mean `[CLS]` is automatically a good sentence embedding before adaptation. The BERT paper notes the raw `[CLS]` vector is not a meaningful sentence representation without finetuning. It becomes useful when a downstream classifier, or a feature-extraction setup trained on top of it, gives that position a task-specific reason to summarize the input.

**Pretraining data.** BERT is pretrained on BooksCorpus (800M words) and English Wikipedia (2,500M words), used at the document level rather than as shuffled sentences, so the model can learn from long contiguous passages (which NSP also needs).

## Results

BERT set new state of the art across the board. On the [[transfer-learning#evaluating-pretrained-models|GLUE]] benchmark, BERT-large reached an average of 81.9, versus 75.2 for the previous best pretrained decoder and 74.0 for pre-pretraining systems. It also set a new mark on extractive question answering with a single model. An ablation confirms both objectives earn their place: removing NSP hurts sentence-pair tasks, and replacing the bidirectional MLM with a left-to-right LM sharply hurts extractive question answering, because span extraction needs to see both sides of the answer.

The gains were not confined to benchmarks. Within a year of the paper, [Google applied BERT to Search](https://blog.google/products-and-platforms/products/search/search-language-understanding-bert/) to better interpret the intent behind conversational queries, calling it one of the biggest leaps in the history of Search: a case where the same pretrained encoder, finetuned to rank passages, went straight into a production system serving hundreds of millions of queries.

## BERT as a feature extractor

Like [[contextualized-word-embeddings|ELMo]], a pretrained BERT can be used **without finetuning**, as a fixed source of contextual embeddings fed into a separate model (see [[transfer-learning#ways-to-transfer|feature extraction]]). Run the sequence through the frozen encoder, take the output vectors as contextual word embeddings, and hand them to whatever task model you already have.

![BERT as a feature extractor: the frozen encoder turns each input token into a contextualized embedding, which is then fed into a separate task-specific model.](../../../../assets/bert/bert-contextualized-embeddings.png)

Which layer to read matters, and combining several of the top layers works nearly as well as finetuning the whole network:

| Features used (frozen) | Dev F1 (CoNLL NER) |
| --- | --- |
| Finetune all of BERT | 96.4 |
| Concatenate last four hidden layers | 96.1 |
| Last hidden layer only | 94.9 |
| First layer (embeddings) only | 91.0 |

Finetuning still wins, but only by a little, and feature extraction is far cheaper because gradients never flow back into BERT.

![Six ways to read a contextual embedding out of BERT for CoNLL NER, from the first layer to concatenating the last four hidden layers, with their dev F1 scores.](../../../../assets/bert/feature-extraction.png)

:::example Sentence embeddings from frozen features
The simplest possible use of frozen BERT features: classify short texts (for instance movie-review sentiment) without finetuning BERT at all. Run each sentence through a pretrained BERT, keep only the `[CLS]` output vector as a **sentence embedding**, and train an ordinary logistic regression on those vectors. No gradients ever flow into BERT, only the small classifier is fit, so the expensive encoder runs in inference mode only. This trades a little accuracy against fully finetuning BERT for a large saving in compute.

![A pretrained BERT encodes each sentence into its `[CLS]` vector. A logistic regression trained on those vectors predicts the label, for example positive or negative sentiment.](../../../../assets/bert/distilbert-classifier.png)

In code, the batch is padded to a common length and passed with an attention mask, so the encoder ignores padding tokens. The feature matrix handed to logistic regression has shape `examples x hidden`: one row per sentence, one column per dimension of the `[CLS]` vector.
:::

## Variants

BERT spawned a family of bidirectional encoder models that change the pretraining objective, the parameterization, or both.

### RoBERTa

**RoBERTa** (Robustly Optimized BERT, [[roberta-2019|Liu et al. 2019]]) is a better-trained BERT rather than a new encoder. RoBERTa-large keeps BERT-large's 24 layers, hidden size 1024, and 16 attention heads. Its main question is how much BERT improves when it sees more data, longer examples, and many more sequence presentations.

**More data.** Original BERT uses 16 GB of uncompressed text from BooksCorpus and English Wikipedia. RoBERTa keeps those sources and adds:

- **CC-News:** 76 GB from 63 million English news articles collected between September 2016 and February 2019,
- **OpenWebText:** 38 GB recreating GPT-2's WebText from highly rated Reddit links,
- **Stories:** 31 GB of Common Crawl text filtered for a story-like style.

Together, the sources contain about 161 GB, which the paper reports as over 160 GB.

**Bigger batches and longer training.** A batch size says how many sequences BERT processes before one parameter update. A training step is one such update. Keeping those two quantities separate makes the comparison clearer:

- **Original BERT:** $256$ sequences per step for $1{,}000{,}000$ steps, or $256$ million sequence presentations.
- **Large-batch control:** increasing the batch from $256$ to roughly $8{,}000$, about $32$ times larger, requires only about $31{,}000$ steps to present the same number of sequences. This is why the paper can compare $256\times1\mathrm{M}$ with $8\mathrm{K}\times31\mathrm{K}$ while holding the number of passes through the data fixed.
- **Final RoBERTa:** roughly $8{,}000$ sequences per step for $500{,}000$ steps, or about $4$ billion sequence presentations. That is about 16 times BERT's sequence count. This is not the compute-matched control: RoBERTa combines the larger batch with far more total training.

The sequence presentations are not equal in length either. BERT uses a maximum length of 128 for its first 90% of updates and switches to 512 only for the last 10%. It also injects some deliberately short examples. RoBERTa uses the 512-token maximum throughout and does not inject short examples, so it processes many more tokens as well as more sequences.

![RoBERTa paper Table 4. The cumulative experiment changes data size first, then training duration, while keeping the 8K batch fixed.|760](../../../../assets/roberta-2019/table-4-data-and-training.png)

Two qualifications are not visible from the rows alone. The 13 GB shown for the published BERT and XLNet baselines reflects different data cleaning from RoBERTa's 16 GB reconstruction. Also, adding CC-News, OpenWebText, and Stories changes both the amount and the variety of text, so Table 4 cannot say which of those two changes caused the improvement.

RoBERTa also changes the input vocabulary from 30K WordPiece tokens to 50K byte-level BPE tokens. Byte-level BPE can represent arbitrary text without an unknown token or language-specific preprocessing. The larger vocabulary raises RoBERTa-large from about 340M to 355M parameters.

**Dynamic masking.** Both models select 15% of token positions as MLM targets and apply the same 80/10/10 replacement rule. They differ in when those positions are chosen:

- **BERT's static masking:** preprocessing stores ten differently masked copies of each sequence. Training runs for about forty passes through the data, so each of those ten patterns is reused about four times.
- **RoBERTa's dynamic masking:** every time a sequence enters a batch, the data loader samples a new mask. One visit might hide `cat`, the next might hide `sat`, and a later visit might select both.

Dynamic masking therefore changes the variety of corruptions, not the MLM task itself.

![RoBERTa paper Table 1. Static and dynamic masking use the same MLM objective but choose masked positions at different times.|520](../../../../assets/roberta-2019/table-1-dynamic-masking.png)

**Input construction and NSP.** In Table 2, `segment` and `sentence` describe how much text is placed on sides A and B. They do not name different embedding mechanisms. Both pair formats use `[CLS] A [SEP] B [SEP]`, the same A/B token-type embeddings, and the NSP objective. The difference is what A and B contain:

- **`segment-pair` with NSP:** BERT's original format. A segment is a token chunk that may contain several natural sentences. A and B together contain at most 512 tokens. For an `IsNext` example, B is the chunk immediately after A in the same document. For a `NotNext` example, B is sampled from another document.
- **`sentence-pair` with NSP:** each segment contains exactly one natural sentence. Positive examples use consecutive sentences from one document, while negative examples draw the second sentence from another document. These examples are much shorter, so the experiment increases the number of pairs per batch to keep the total token count comparable.

:::example Segment pair versus sentence pair
Let $S_1,S_2,S_3,S_4$ be four consecutive natural sentences in one document, and let $T_1,T_2$ come from another document.

```text
segment-pair IsNext:  A = S1 + S2    B = S3 + S4
segment-pair NotNext: A = S1 + S2    B = T1 + T2

sentence-pair IsNext:  A = S1         B = S2
sentence-pair NotNext: A = S1         B = T1
```

The segment-pair format can fill much more of the 512-token input because each side may hold multiple sentences. Sentence-pair restricts each side to one.
:::

The other two rows abandon the A/B relationship task entirely:

- **`full-sentences` without NSP:** pack consecutive complete sentences into one long block of at most 512 tokens. Packing may continue into the next document, with a separator marking the boundary.
- **`doc-sentences` without NSP:** build the same kind of block, but stop at the current document boundary. A block near the end of a document may therefore be short, so the experiment varies the batch size to keep the total number of tokens per batch comparable.

![RoBERTa paper Table 2. The experiment changes both the input-packing format and whether NSP is used.|760](../../../../assets/roberta-2019/table-2-input-format-nsp.png)

The `doc-sentences` row scores slightly better, but RoBERTa adopts `full-sentences` because its fixed-size batches make comparisons and training simpler. More importantly, the table does not isolate NSP: both no-NSP rows also switch away from BERT's paired input construction. It supports the combined RoBERTa choice of long packed blocks without NSP, not the stronger claim that removing only the NSP loss must cause the improvement.

### XLNet

**XLNet** avoids the artificial `[MASK]` token by training autoregressively under many sampled **factorization orders**. Let $\mathbf{z} = (z_1,\ldots,z_T)$ be a permutation of the positions in a sequence $\mathbf{x}$. One sampled order factors the probability as

$$
p(\mathbf{x}) = \prod_{t=1}^{T} p\!\left(x_{z_t} \mid \mathbf{x}_{z_{<t}}\right).
$$

The tokens stay in their original positions. Only the attention mask changes which positions are available when predicting a target. Averaging the negative log-likelihood over many permutations lets every token eventually be predicted from context on both sides.

:::example The order changes access, not the sentence
For `the chef cooked dinner`, the factorization order $(3,2,4,1)$ first predicts `cooked` without context, then predicts `chef` while seeing `cooked`, then `dinner` while seeing both, and finally `the` from the other three tokens. The input was never rearranged to `cooked chef dinner the`. The permutation controls the conditional dependencies.
:::

This creates a leakage problem that ordinary causal attention does not have: the representation at a target position contains that target's identity. XLNet solves it with two attention streams. A **content stream** carries token content for later predictions. A **query stream** knows the target position and the permitted context but not the target token itself, and that is the stream used to predict the token.

### ALBERT

**A Lite BERT** ([[albert-2019|Lan et al. 2020]]) is a parameter-efficient BERT, not a distilled shallow model. It keeps the bidirectional encoder, the packed `[CLS] A [SEP] B [SEP]` input, A/B token-type embeddings, and masked language modeling. It changes how parameters are stored and replaces NSP with sentence order prediction (SOP).

**What changes relative to original BERT.** The paper's controlled comparisons keep the corpus fixed but change several parts of the training recipe:

- **Training data:** both use BooksCorpus plus English Wikipedia, about 16 GB. Extra data is therefore not responsible for the controlled ALBERT comparisons.
- **Tokenizer:** both have a 30K-token vocabulary. BERT uses WordPiece, while ALBERT uses SentencePiece.
- **Batch and updates:** BERT uses 256 sequences per update for 1M updates. ALBERT uses 4,096 sequences per update for 125K updates. ALBERT therefore makes one eighth as many parameter updates, but each update contains 16 times as many sequences. This is 512M sequence presentations rather than BERT's 256M. Those totals are not equal-compute comparisons because the sequence lengths also differ.
- **Sequence length:** BERT uses a maximum length of 128 for the first 90% of its updates and 512 for the final 10%. ALBERT permits up to 512 tokens throughout training. Both deliberately make 10% of examples shorter than the maximum.
- **MLM target selection:** BERT selects individual WordPiece positions. ALBERT instead selects spans containing one to three complete words, with shorter spans sampled more often. If a selected word contains several subwords, all of them become prediction targets. Both methods select about 15% of tokens and then use the same 80/10/10 replacement rule described above.
- **Sentence-pair objective:** BERT trains MLM and NSP together. ALBERT trains MLM and SOP together.

The final ALBERT-xxlarge result is a different experiment. It uses 1M or 1.5M updates, removes dropout, and adds data described only as the additional data used by RoBERTa and XLNet. The paper does not enumerate that corpus or report its total size. The headline result therefore combines the ALBERT design with more data, longer training, no dropout, and, for some test results, an ensemble.

**1. Factorized token embeddings.** This change applies to the token-embedding branch. Position and A/B token-type embeddings are still added in the usual way.

Let $\Sigma$ be the vocabulary, $d$ the Transformer hidden width, and $\mathbf{x}_i$ the one-hot row vector for token $i$. BERT uses one lookup matrix:

$$
\mathbf{e}_i
=
\mathbf{x}_i \mathbf{E}_{\text{BERT}},
\qquad
\mathbf{E}_{\text{BERT}}
\in
\mathbb{R}^{|\Sigma| \times d}.
$$

ALBERT makes the lookup width $d_e$ smaller than the Transformer width and learns a projection between them:

$$
\mathbf{e}_i
=
\mathbf{x}_i
\underbrace{\mathbf{E}_{\text{ALBERT}}}_{|\Sigma| \times d_e}
\underbrace{\mathbf{P}}_{d_e \times d},
\qquad
d_e \ll d.
$$

Equivalently, ALBERT's effective full token table would be

$$
\widetilde{\mathbf{E}}
=
\mathbf{E}_{\text{ALBERT}}\mathbf{P}
\in
\mathbb{R}^{|\Sigma| \times d},
\qquad
\operatorname{rank}\!\left(\widetilde{\mathbf{E}}\right) \le d_e.
$$

This is a **low-rank matrix factorization**. It is an outer product only in the special case $d_e=1$. In general, the product is a sum of $d_e$ rank-one outer products:

$$
\mathbf{E}_{\text{ALBERT}}\mathbf{P}
=
\sum_{k=1}^{d_e}
\mathbf{E}_{\text{ALBERT},:,k}
\mathbf{P}_{k,:}.
$$

The token-embedding parameters therefore change from

$$
|\Sigma|d
\quad\longrightarrow\quad
|\Sigma|d_e + d_e d.
$$

Both matrices are trained jointly from the start. ALBERT is therefore not approximating an already trained BERT embedding table. It directly restricts the learned token-to-hidden mapping to this factorized form. This also differs from [[low-rank-adaptation|LoRA]], which keeps a pretrained matrix and learns a low-rank update to it. The narrow matrix stores each token in a compact space, and $\mathbf{P}$ maps that representation to the width expected by the Transformer. The paper uses $d_e=128$ for its main models.

![BERT stores one unrestricted vocabulary-to-hidden table. ALBERT represents that effective table as a low-rank product of a narrow token table and a projection.|700](../../../../assets/albert-2019/factorized-embedding.svg)

**2. Cross-layer parameter sharing.** Let $\mathbf{H}^{(\ell)} \in \mathbb{R}^{n \times d}$ contain the hidden states after layer $\ell$. BERT stores a different parameter set for every Transformer block:

$$
\mathbf{H}^{(\ell)}
=
\operatorname{Block}\!\left(
\mathbf{H}^{(\ell-1)};
\boldsymbol{\theta}^{(\ell)}
\right),
\qquad \ell=1,\ldots,L.
$$

ALBERT stores one parameter set and reuses it at every depth:

$$
\mathbf{H}^{(\ell)}
=
\operatorname{Block}\!\left(
\mathbf{H}^{(\ell-1)};
\boldsymbol{\theta}
\right),
\qquad \ell=1,\ldots,L.
$$

The repeated $\boldsymbol{\theta}$ is the entire point of the notation. BERT has $\boldsymbol{\theta}^{(1)},\ldots,\boldsymbol{\theta}^{(L)}$, while ALBERT has one $\boldsymbol{\theta}$. The hidden-state matrix still changes after every application, so ALBERT remains an $L$-layer computation. Sharing reduces stored parameters, not the number of times a Transformer block runs. The default ALBERT configuration shares both its attention and feed-forward parameters.

![BERT learns different block parameters at each depth. ALBERT applies the same block parameters repeatedly to changing hidden states.|660](../../../../assets/albert-2019/cross-layer-sharing.svg)

![ALBERT paper Table 1. The main configurations separate embedding width from hidden width and share parameters across depth.|680](../../../../assets/albert-2019/table-1-model-configurations.png)

Here **lite** refers to the number of stored parameters, not necessarily to computation. ALBERT-xxlarge uses fewer parameters than BERT-large but is computationally more expensive because its hidden layers are much wider.

**3. Sentence order prediction.** Despite its name, SOP operates on **segments**, and a segment may contain more than one natural sentence. The input format and A/B token-type embeddings are unchanged:

```text
[CLS] first segment [SEP] second segment [SEP]
```

The label is constructed in one of two ways:

- **Positive:** choose two consecutive segments from one document and keep their original order.
- **Negative:** choose those same two consecutive segments and swap their order.

The token-type labels mean **first input slot** and **second input slot**. After a negative swap, the content moved into the first slot receives the A embedding, and the content moved into the second slot receives the B embedding. The segment embeddings do not remember which chunk was originally first.

This differs from BERT's NSP negative, which keeps A but replaces B with a random segment from another document. Such a pair often changes topic as well as breaking continuity. SOP holds the document and topic fixed, leaving order and discourse coherence as the useful signal.

![NSP and SOP use the same positive consecutive pair. Their negative examples differ: NSP substitutes an unrelated second segment, while SOP reverses the original pair.|800](../../../../assets/albert-2019/sentence-order-prediction.svg)

MLM and SOP run together in one forward pass, just as MLM and NSP do in original BERT. The MLM head predicts the selected original words from their token outputs, while an SOP classifier reads `[CLS]`. Their losses are added:

$$
L_{\text{pretrain}} = L_{\text{MLM}} + L_{\text{SOP}}.
$$

Table 5 uses the same ALBERT-base architecture for three training configurations. Every row includes MLM. The row label under `SP tasks` states which additional **sentence-prediction loss** is used:

- **`None` row:** train with MLM only. There is no NSP or SOP loss.
- **`NSP` row:** train with MLM plus NSP. For the NSP loss, a positive pair contains consecutive segments from one document. A negative pair keeps the first segment but replaces the second with a random segment from another document.
- **`SOP` row:** train with MLM plus SOP. For the SOP loss, a positive pair contains consecutive segments in their original order. A negative pair contains those same segments in reverse order.

The three `Intrinsic Tasks` columns then test each trained model directly on pretraining-style examples:

- **`MLM` column:** accuracy at predicting the original tokens selected as MLM targets.
- **`NSP` column:** binary accuracy on positive consecutive pairs versus negative random-second-segment pairs.
- **`SOP` column:** binary accuracy on positive correctly ordered pairs versus negative reversed pairs.

Read each row from left to right. In the `NSP` row, the MLM column checks masked-token prediction, the NSP column checks the sentence task used during training, and the SOP column asks whether what was learned from NSP also recognizes reversed pairs. In the `SOP` row, the last two roles are reversed. The `None` row provides the MLM-only baseline, with no sentence-prediction objective teaching the model either binary distinction. The downstream columns on the right instead show results after each pretrained model is fine-tuned for SQuAD, MNLI, SST-2, or RACE.

![ALBERT paper Table 5. Rows identify the sentence-prediction loss used in pretraining, while the intrinsic columns identify the task used for evaluation.|850](../../../../assets/albert-2019/table-5-sop-ablation.png)

The cross-task cells answer the paper's main objective question. The NSP-trained model remains near chance on SOP examples, while the SOP-trained model can also distinguish NSP examples. The authors interpret this as evidence that NSP can rely mainly on topic mismatch, whereas SOP has to learn order and coherence within the same topic.

### ELECTRA

**ELECTRA** replaces masked-token reconstruction with **replaced-token detection**. A small masked language model acts as a generator: it fills selected positions with plausible samples. A larger discriminator then labels every position as either original or replaced. The generator is discarded after pretraining and the discriminator becomes the downstream encoder.

:::example Dense supervision from one replacement
Suppose the original sentence is `the chef cooked the meal`, and the generator changes `cooked` to `ate`. The discriminator receives `the chef ate the meal` and produces five binary decisions:

`the` is original, `chef` is original, `ate` is replaced, and the final `the` and `meal` are original.

BERT's MLM loss would supervise only selected masked positions. ELECTRA learns from the decision at every position, which makes better use of a fixed pretraining budget.
:::

The replacements must come from a learned generator rather than a simple random-token process. Random corruptions are usually easy to spot from local grammar, while plausible generator samples force the discriminator to model meaning and context.

### DistilBERT

**DistilBERT** (2019) applies [[knowledge-distillation|knowledge distillation]] to compress BERT. A small **student** is trained to reproduce the outputs of the pretrained BERT **teacher**, matching its softened token distribution alongside the usual MLM loss, giving a network with about 40% fewer parameters that runs roughly 60% faster while keeping about 97% of BERT's performance.
