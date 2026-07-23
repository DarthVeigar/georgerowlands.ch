---
title: BERT
type: concept
created: 2026-07-08
updated: 2026-07-22
tags: [transformer, architecture, training]
status: draft
sources: ["[[bert-2018]]", "src:7be2edb99d", "src:e99b21bf44", "src:0dd9d4578e"]
---

# BERT

**BERT** (Bidirectional Encoder Representations from Transformers, Google, [[bert-2018|Devlin et al. 2018]]) is a stack of [[transformer]] **encoder** blocks and nothing else. The original Transformer is an encoder-decoder: an encoder reads the source sentence and a decoder generates the target, a shape built for translation. BERT keeps only the encoder half. Because there is no decoder and no causal mask, every token attends to every other token on both its left and its right. That full, bidirectional self-attention is the whole idea, and the name: a **Bidirectional Encoder**. By contrast [[gpt|GPT's masked decoder]] attends only leftward, since it is built for left-to-right next-token prediction, and the earlier [[contextualized-word-embeddings|ELMo]] is only shallowly bidirectional, a forward and a backward language model glued together.

Why this mattered: BERT showed that a single Transformer encoder, pretrained once on a huge unlabeled corpus, becomes a general-purpose language-understanding model. Adding only a small task head and finetuning it produced state-of-the-art results across a wide range of downstream tasks at once, single-sentence classification (sentiment, acceptability), sentence-pair tasks (entailment, paraphrase, similarity), extractive question answering, and sequence tagging (named-entity recognition). The team open-sourced the code and released downloadable pretrained weights, so anyone could drop BERT in as a ready-made component instead of training a language model from scratch.

That was a break from how NLP transfer had worked before. Earlier transfer was mostly **feature-based**: pretrain static [[word-embeddings|word embeddings]] ([[word2vec]], [[glove|GloVe]]), or later contextual embeddings ([[contextualized-word-embeddings|CoVe and ELMo]]), then feed those frozen vectors as inputs to a bespoke, task-specific architecture trained from scratch for each task. [[gpt|GPT]] had just shown you could instead finetune a whole pretrained Transformer decoder; BERT did the same with an encoder and usually beat the feature-based predecessors. BERT can still be used their way too, as a source of contextual word embeddings like CoVe and ELMo but stronger, which the feature-extraction section below covers.

The recipe is two steps: **pretrain** once on a large unlabeled corpus (expensive, done by whoever releases the weights), then **finetune** on a much smaller labeled dataset for each task (cheap). The costly language learning happens once and is reused everywhere.

![BERT is developed in two steps: pretraining on a large unlabeled corpus (done once, downloadable), then finetuning on a smaller labeled dataset for each downstream task.|560](../../../../assets/bert/bert-transfer-learning.png)

## Architecture

BERT is a stack of identical Transformer encoder blocks. Each block applies [[multi-head-attention|self-attention]] so every position mixes in information from all others, passes the result through a feed-forward network, and hands it up to the next block. The paper releases two sizes:

| | Layers | Hidden (FFN) | Heads | Parameters |
| --- | --- | --- | --- | --- |
| BERT-base | 12 | 768 | 12 | 110M |
| BERT-large | 24 | 1024 | 16 | 340M |

**Inputs.** The first token is always a special **`[CLS]`** token; its output vector serves as the pooled representation of the whole sequence for classification. When a task needs two sentences (a question and a passage, a premise and a hypothesis), they are packed into one sequence separated by a **`[SEP]`** token, so the same architecture handles both single sentences and sentence pairs. BERT tokenizes with **WordPiece**, a subword scheme close to [[byte-pair-encoding|BPE]] (see [[tokenization]]), with a 30,000-token vocabulary. Like BPE it learns merge rules greedily, but instead of merging the most frequent pair it merges the pair with the highest score

$$
\text{score} = \frac{\text{freq}(a, b)}{\text{freq}(a)\,\text{freq}(b)},
$$

which favors merging pieces that occur together more often than their individual frequencies would predict.

**Outputs.** Each position emits a vector of size *hidden* (768 in BERT-base), a contextual representation of that token. Downstream use is a matter of which output vectors you read: the `[CLS]` vector for a sequence-level label, or the per-token vectors for token-level tasks.

![Every input position produces one output vector of size *hidden* (768 in BERT-base). The `[CLS]` position's vector is highlighted, since it is the one read for sequence-level classification.|420](../../../../assets/bert/bert-output-vector.png)

## Finetuning to downstream tasks

For a downstream task, add a small output layer on top and finetune the whole model end to end. Which task a head solves comes down to which output vectors it reads; the paper groups the options into four shapes.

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

**Masked language modeling (MLM).** Randomly mask about 15% of the input tokens, then predict the original token at each masked position from the final-layer vector there, through a feed-forward layer and a softmax over the vocabulary. Predicting a hidden token from both its left and right context is exactly what makes bidirectional attention useful rather than circular. (To keep the pretraining and finetuning inputs from diverging, since `[MASK]` never appears at finetuning time, a masked position is replaced by `[MASK]` only 80% of the time, by a random token 10%, and left unchanged 10%.)

![Masked language modeling: about 15% of tokens are masked, and each masked position's output vector is fed through a feed-forward layer and softmax to predict the missing word over the vocabulary.](../../../../assets/bert/mlm-masked.png)

**Next sentence prediction (NSP).** Some downstream tasks are about the relationship between two sentences (does the hypothesis follow from the premise, does the passage answer the question), which single-sentence MLM never exercises. So BERT adds a second objective: given two sentences A and B, predict from the `[CLS]` vector whether B actually followed A in the corpus. Training data is built so 50% of pairs are genuine successors (`IsNext`) and 50% pair A with a random sentence (`NotNext`). A side effect is that the `[CLS]` output learns to carry sequence-level information.

![Next sentence prediction: the `[CLS]` vector classifies whether sentence B (after `[SEP]`) genuinely follows sentence A.](../../../../assets/bert/nsp.png)

That does **not** mean `[CLS]` is automatically a good sentence embedding before adaptation. The BERT paper notes the raw `[CLS]` vector is not a meaningful sentence representation without finetuning. It becomes useful when a downstream classifier, or a feature-extraction setup trained on top of it, gives that position a task-specific reason to summarize the input.

**Pretraining data.** BERT is pretrained on BooksCorpus (800M words) and English Wikipedia (2,500M words), used at the document level rather than as shuffled sentences, so the model can learn from long contiguous passages (which NSP also needs).

## Results

BERT set new state of the art across the board. On the [[transfer-learning#evaluating-pretrained-models|GLUE]] benchmark, BERT-large reached an average of 81.9, versus 75.2 for the previous best pretrained decoder and 74.0 for pre-pretraining systems. It also set a new mark on extractive question answering with a single model. An ablation confirms both objectives earn their place: removing NSP hurts sentence-pair tasks, and replacing the bidirectional MLM with a left-to-right LM sharply hurts extractive question answering, because span extraction needs to see both sides of the answer.

The gains were not confined to benchmarks. Within a year of the paper, [Google applied BERT to Search](https://blog.google/products-and-platforms/products/search/search-language-understanding-bert/) to better interpret the intent behind conversational queries, calling it one of the biggest leaps in the history of Search: a case where the same pretrained encoder, finetuned to rank passages, went straight into a production system serving hundreds of millions of queries.

## BERT as a feature extractor

Like [[contextualized-word-embeddings|ELMo]], a pretrained BERT can be used **without finetuning**, as a fixed source of contextual embeddings fed into a separate model (see [[transfer-learning#two-ways-to-transfer|feature extraction]]). Run the sequence through the frozen encoder, take the output vectors as contextual word embeddings, and hand them to whatever task model you already have.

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

![A pretrained BERT encodes each sentence into its `[CLS]` vector; a logistic regression trained on those vectors predicts the label, for example positive or negative sentiment.](../../../../assets/bert/distilbert-classifier.png)

In code, the batch is padded to a common length and passed with an attention mask, so the encoder ignores padding tokens. The feature matrix handed to logistic regression has shape `examples x hidden`: one row per sentence, one column per dimension of the `[CLS]` vector.
:::

## Variants

BERT spawned a family of encoders that keep the architecture but change the pretraining.

### RoBERTa

**Robustly Optimized BERT** (2019) shows BERT was undertrained. Same model, better pretraining: a much larger corpus (16 GB → 160 GB), larger batches, longer training, longer inputs, **dynamic masking** (a fresh mask each time a sentence is seen), and **no NSP**. This alone lifts BERT-large's GLUE average by several points.

### ALBERT

**A Lite BERT** (2019) targets parameter efficiency. It **shares parameters across all Transformer layers**, **factorizes the embedding matrix** into two smaller matrices ($\mathbf{A} = \mathbf{U}\mathbf{V}$ with a small intermediate dimension), and replaces NSP with **sentence-order prediction (SOP)**: distinguish two consecutive segments in their true order from the same two segments swapped, a harder, symmetric task that better models coherence. ALBERT cuts BERT-base from 108M to 12M parameters with a modest quality drop.

### DistilBERT

**DistilBERT** (2019) applies [[knowledge-distillation|knowledge distillation]] to compress BERT. A small **student** is trained to reproduce the outputs of the pretrained BERT **teacher**, matching its softened token distribution alongside the usual MLM loss, giving a network with about 40% fewer parameters that runs roughly 60% faster while keeping about 97% of BERT's performance.
