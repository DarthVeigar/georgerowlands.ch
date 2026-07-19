---
title: BERT
type: concept
created: 2026-07-08
updated: 2026-07-09
tags: [transformer, architecture, training]
status: draft
sources: ["[[bert-2018]]", "src:7be2edb99d", "src:e99b21bf44", "src:0dd9d4578e"]
---

# BERT

**BERT** (Bidirectional Encoder Representations from Transformers, Google, [[bert-2018|Devlin et al. 2018]]) is a [[transformer]] **encoder** pretrained as a language model and then finetuned on downstream tasks. Because it is an encoder, it reads the entire sequence at once and every token attends to tokens on both its left and right. This deep bidirectionality is the point: it lets each token's representation depend on its full surroundings, unlike a [[gpt|left-to-right decoder]] or the shallowly bidirectional [[contextualized-word-embeddings|ELMo]] (a forward and a backward LM glued together).

Bidirectionality also forces a different pretraining objective. A left-to-right model can just predict the next token, but an encoder that already sees every token would trivially "predict" a token from itself. BERT therefore introduces a few nuances in its input, its loss, and its prediction heads.

## Input representation

Every input is built the same way so that one architecture can handle both single sentences and sentence pairs:

- The first token is always a special **`[CLS]`** token. The encoder's output vector at this position is used as the pooled representation for classification.
- Two sentences are packed into one sequence, separated by a **`[SEP]`** token, and a learned **segment embedding** ($E_A$ or $E_B$) is added to every token to mark which sentence it belongs to.
- Each token's input vector is the sum of three learned embeddings: its **token embedding**, its **segment embedding**, and its **position embedding**.

![BERT input: for each token, a token embedding, a segment embedding (sentence A or B), and a position embedding are summed.](../../../../assets/bert/bert-input-embeddings.png)

BERT tokenizes with **WordPiece**, a subword scheme close to [[byte-pair-encoding|BPE]] (see [[tokenization]]), with a 30,000-token vocabulary. Like BPE it learns merge rules greedily, but instead of merging the most frequent pair it merges the pair with the highest score

$$
\text{score} = \frac{\text{freq}(a, b)}{\text{freq}(a)\,\text{freq}(b)},
$$

which favors merging pieces that occur together more often than their individual frequencies would predict.

## Pretraining objectives

BERT is pretrained on two self-supervised losses at once.

**Masked language modeling (MLM).** Randomly mask about 15% of the input tokens, then predict the original token at each masked position from the final-layer vector there, through a feed-forward layer and a softmax over the vocabulary. Seeing both sides of the blank is exactly what makes the representation bidirectional. (To keep the pretraining and finetuning inputs from diverging, a masked position is replaced by `[MASK]` only 80% of the time, by a random token 10%, and left unchanged 10%.)

![Masked language modeling: about 15% of tokens are masked, and each masked position's output vector is fed through a feed-forward layer and softmax to predict the missing word over the vocabulary.](../../../../assets/bert/mlm-masked.png)

**Next sentence prediction (NSP).** Given two sentences A and B, predict from the `[CLS]` vector whether B actually followed A in the corpus. Training data is built so that 50% of pairs are genuine successors (`IsNext`) and 50% pair A with a random sentence (`NotNext`). The goal is to teach BERT relationships between sentences, which helps tasks like entailment and question answering. A side effect is that the `[CLS]` output is trained to carry sequence-level information.

That does **not** mean `[CLS]` is automatically a good sentence embedding before adaptation. The BERT paper notes that the raw `[CLS]` vector is not a meaningful sentence representation without fine-tuning. It becomes useful when a downstream classifier, or a feature-extraction setup trained on top of it, gives that position a task-specific reason to summarize the input.

![Next sentence prediction: the `[CLS]` vector classifies whether sentence B (after `[SEP]`) genuinely follows sentence A.](../../../../assets/bert/nsp.png)

**Pretraining data.** BERT is pretrained on BooksCorpus (800M words) and English Wikipedia (2,500M words), used at the document level rather than as shuffled sentences, so the model can learn from long contiguous passages (which NSP also needs).

## Finetuning to tasks

For a downstream task, add a small output layer and finetune the whole model. The same encoder covers four shapes of task by choosing which output vectors to read:

- **Sentence-pair classification** (entailment, similarity, paraphrase): classify from the `[CLS]` vector, with both sentences packed as A and B.
- **Single-sentence classification** (sentiment, acceptability): classify from the `[CLS]` vector.
- **Question answering** (SQuAD): predict a start and end position over the paragraph tokens to extract the answer span.
- **Sequence tagging** (named-entity recognition): classify every token's output vector.

![The four task shapes the BERT paper covers, each reading different output positions of the same finetuned encoder.](../../../../assets/bert/bert-tasks.png)

## Two sizes and results

| | Layers | Hidden (FFN) | Heads | Parameters |
| --- | --- | --- | --- | --- |
| BERT-base | 12 | 768 | 12 | 110M |
| BERT-large | 24 | 1024 | 16 | 340M |

BERT set new state of the art across the board. On the [[transfer-learning#evaluating-pretrained-models|GLUE]] benchmark, BERT-large reached an average of 81.9, versus 75.2 for the previous best pretrained decoder and 74.0 for pre-pretraining systems. On SQuAD question answering it passed 90 F1 with a single model. An ablation confirms both objectives earn their place: removing NSP hurts sentence-pair tasks, and replacing the bidirectional MLM with a left-to-right LM sharply drops SQuAD (from about 88 to 78 F1), because span extraction needs to see both sides of the answer.

## BERT as a feature extractor

Like [[contextualized-word-embeddings|ELMo]], a pretrained BERT can be used **without finetuning**, as a fixed source of contextual embeddings fed into a separate model (see [[transfer-learning#two-ways-to-transfer|feature extraction]]). Which layer to read matters, and combining several of the top layers works nearly as well as finetuning the whole network:

| Features used (frozen) | Dev F1 (CoNLL NER) |
| --- | --- |
| Finetune all of BERT | 96.4 |
| Concatenate last four hidden layers | 96.1 |
| Last hidden layer only | 94.9 |
| First layer (embeddings) only | 91.0 |

Finetuning still wins, but only by a little, and feature extraction is far cheaper because gradients never flow back into BERT.

![Six ways to read a contextual embedding out of BERT for CoNLL NER, from the first layer to concatenating the last four hidden layers, with their dev F1 scores.](../../../../assets/bert/feature-extraction.png)

:::example Sentence embeddings with DistilBERT and logistic regression
The simplest possible use of frozen BERT features: classify movie-review sentiment (SST-2) without finetuning BERT at all. Run each sentence through a pretrained DistilBERT (a distilled BERT, see the variants below), keep only the `[CLS]` output vector, 768 numbers, as a **sentence embedding**, and train an ordinary logistic regression on those vectors.

![A pretrained DistilBERT turns the sentence into a `[CLS]` vector; a logistic regression classifies it as positive or negative.](../../../../assets/bert/distilbert-classifier.png)

On SST-2 this reaches about 81% accuracy with no gradients ever flowing into DistilBERT. Finetuning the model on the task instead lifts it to 90.7 (DistilBERT) and 94.9 (full BERT), against a best-known 96.8. The frozen-feature route trades a few points of accuracy for a fraction of the cost.

In code, the batch is padded to a common length and passed with an attention mask, so the encoder ignores padding tokens. The feature matrix handed to logistic regression has shape `examples x 768`: one row per sentence, one column per hidden dimension of the `[CLS]` vector.
:::

## Variants

BERT spawned a family of encoders that keep the architecture but change the pretraining.

- **RoBERTa** (Robustly Optimized BERT, 2019) shows BERT was undertrained. Same model, better pretraining: a much larger corpus (16 GB → 160 GB), larger batches, longer training, longer inputs, **dynamic masking** (a fresh mask each time a sentence is seen), and **no NSP**. This alone lifts BERT-large's GLUE average by several points.
- **ALBERT** (A Lite BERT, 2019) targets parameter efficiency. It **shares parameters across all Transformer layers**, **factorizes the embedding matrix** into two smaller matrices ($\mathbf{A} = \mathbf{U}\mathbf{V}$ with a small intermediate dimension), and replaces NSP with **sentence-order prediction (SOP)**: distinguish two consecutive segments in their true order from the same two segments swapped, a harder, symmetric task that better models coherence. ALBERT cuts BERT-base from 108M to 12M parameters with a modest quality drop.
- **DistilBERT** (2019) applies [[knowledge-distillation|knowledge distillation]] to compress BERT. A small **student** is trained to reproduce the outputs of the pretrained BERT **teacher**, matching its softened token distribution alongside the usual MLM loss, giving a network with about 40% fewer parameters that runs roughly 60% faster while keeping about 97% of BERT's performance.
- **ELECTRA** (2020) changes the objective from generative to discriminative. A small generator (an MLM) replaces some tokens with plausible fakes, and the main model, the **discriminator**, is trained on **replaced-token detection (RTD)**: for every token, decide whether it is original or a replacement. Because the loss is defined on all tokens rather than only the ~15% that are masked, ELECTRA gets more training signal per example and matches RoBERTa at a fraction of the compute. Only the discriminator is finetuned downstream.

![ELECTRA: a small generator fills masked positions with plausible tokens, and the discriminator classifies each token as original or replaced.](../../../../assets/bert/electra.png)
