---
title: Transfer learning
type: concept
created: 2026-07-08
updated: 2026-07-08
tags: [training, transformer, architecture]
status: draft
sources: ["src:7be2edb99d", "src:e99b21bf44"]
---

# Transfer learning

Transfer learning reuses the knowledge gained while solving one problem to solve a **different but related** problem. Instead of training every new model from scratch, you **pretrain** once on a large dataset, then **adapt** that model to a target task with far less data. The idea is old: it was applied to neural networks as far back as the 1970s. What is new is that it now dominates both vision and language.

## The idea, in vision

The cleanest way to see transfer learning is in image recognition. Suppose you have a large labeled dataset of cars but only a small one of trucks. Rather than train a truck classifier from scratch on the small set, pretrain a network to recognize cars, then finetune it on the trucks.

![Pretrain on a large dataset of cars, then transfer that knowledge to recognize trucks by finetuning on a small truck dataset.](../../../assets/transfer-learning/cars-to-trucks.png)

This works because the two tasks share structure. A network trained on cars learns generic visual features in its early layers, edges, corners, textures, wheels, windows, and only its last layers specialize to "car". Those early features are exactly what a truck detector needs too, so most of the network can be carried over and only a little truck-specific data is needed to adjust the rest. The knowledge that transfers is the **representation**, not the labels.

This is exactly what happened in vision once ImageNet-pretrained networks could be downloaded and reused. When the same became true for language in 2018, with strong pretrained models like ELMo, ULM-FiT, and then [[bert]] released for anyone to finetune, it was dubbed NLP's **"ImageNet moment"**.

## Two ways to transfer

Once you have a pretrained model, there are two standard ways to use it on a target task.

- **Feature extraction.** Freeze the pretrained weights and treat the network as a fixed function that turns an input into a representation. Train only a small new head (a classifier or another task-specific model) on top of those frozen features. Cheap, and it never disturbs what pretraining learned.
- **Finetuning.** Continue training the pretrained weights themselves on the target task, usually together with a fresh head. More expensive and more data-hungry, but it lets the representation itself adapt to the new task, and it usually wins when you have enough target data.

The split recurs throughout this track: [[contextualized-word-embeddings|ELMo and CoVe]] are used mainly as frozen features, while [[bert]] and [[gpt]] are usually finetuned (though BERT can also be used as a [[bert#bert-as-a-feature-extractor|frozen feature extractor]]).

## Transfer learning with language models

In NLP the pretraining task of choice is **[[language-modeling|language modeling]]**: predict tokens from their context. It needs no human labels, only raw text, of which there is effectively an unlimited supply. A model trained to fit a broad enough distribution of text has to learn syntax, facts, and a great deal of world knowledge along the way, and that knowledge transfers to almost any downstream NLP task.

The payoff is data efficiency. Supervised NLP systems used to need millions of labeled examples to learn a task. Starting from a pretrained language model, a few thousand often suffice, because the model no longer has to learn language from scratch, only how to apply what it already knows to the new task.

The method that established this recipe for NLP is **ULM-FiT** (2018). It showed that a language model pretrained on a general corpus could be finetuned into a strong classifier for any target task, reusing the whole model rather than just its embeddings, with finetuning tricks (discriminative learning rates that vary per layer, slanted triangular learning-rate schedules, and gradual unfreezing of layers) that keep the pretrained knowledge from being washed out. [[contextualized-word-embeddings|ELMo]] contributed contextual features and ULM-FiT the finetuning discipline, and the [[bert|encoder]] and [[gpt|decoder]] families that followed inherited both.

The [[transformer]] is what made this practical at scale. It is not always better than a [[recurrent-neural-networks|recurrent network]] on its own, but it pretrains and finetunes far better, which is why it became the standard backbone for large pretrained language models.

## Three architectural families

Any part of the Transformer can be pretrained as a language model, giving three families, each better suited to different tasks:

| Family | What is pretrained | Objective | Example |
| --- | --- | --- | --- |
| Encoder | bidirectional encoder | masked language modeling | [[bert]] |
| Decoder | causal decoder | next-token prediction | [[gpt]] |
| Encoder-decoder | full seq2seq | text infilling | T5, BART |

Encoders read the whole sequence at once and are strong at understanding tasks (classification, tagging, span extraction). Decoders generate left to right and are strong at generation. Encoder-decoders keep the [[transformer|sequence-to-sequence]] shape and suit tasks framed as mapping one text to another.

### Text-to-text: T5

The encoder-decoder family is exemplified by **T5** (Text-to-Text Transfer Transformer). Its trick is to cast every NLP task as text in, text out: translation, classification, similarity scoring, and summarization all become "read a string, write a string", distinguished only by a task prefix (`"translate English to German: ..."`, `"cola sentence: ..."`). One model and one training objective then cover them all.

T5 is pretrained with a **text infilling** (span corruption) objective: mask out spans of contiguous tokens, replace each with a single **sentinel** token added to the vocabulary, and train the model to generate the missing spans. It generalizes [[bert#pretraining-objectives|masked language modeling]] from single tokens to variable-length spans.

![T5 text infilling: contiguous spans are replaced by sentinel tokens (`<X>`, `<Y>`) in the input, and the decoder is trained to produce the spans they stand for.](../../../assets/transfer-learning/t5-text-infilling.png)

T5 was trained (up to 11B parameters) on the **C4** corpus (Colossal Clean Crawled Corpus), about 750 GB of English text filtered from Common Crawl.

## Multilingual models

The same recipe extends across languages: pretrain on text in many languages at once, with a shared, larger vocabulary, and the model implicitly learns to represent all of them in one space. This turns each monolingual model into a multilingual one, BERT into mBERT, RoBERTa into XLM-RoBERTa, T5 into mT5, often with useful zero-shot transfer from high-resource to low-resource languages.

## Evaluating pretrained models

Because the whole point is one model that adapts to many tasks, evaluation uses task suites rather than a single benchmark. **GLUE** (General Language Understanding Evaluation) bundles nine language-understanding tasks (single- and pair-sentence classification, similarity, entailment) with a leaderboard, and became the standard yardstick for transfer-learning models. It was quickly saturated by models nearing human performance, so it was extended to **SuperGLUE** with harder, more diverse tasks.
