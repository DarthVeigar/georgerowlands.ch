---
title: "Flamingo: a visual language model for few-shot learning"
type: paper
created: 2026-07-31
updated: 2026-07-31
tags: [paper, architecture, transformer, attention, generative]
status: mature
sources: ["src:27af622bf5", "[[vision-language-models]]", "[[prompting]]", "[[transfer-learning]]"]
authors: [Alayrac J.-B., Donahue J., Luc P., Miech A., Barr I., Hasson Y., Lenc K., Mensch A., Millican K., Reynolds M., Ring R., Rutherford E., Cabi S., Han T., Gong Z., Samangooei S., Monteiro M., Menick J., Borgeaud S., Brock A., Nematzadeh A., Sharifzadeh S., Binkowski M., Barreira R., Vinyals O., Zisserman A., Simonyan K.]
year: 2022
venue: NeurIPS 2022
url: https://arxiv.org/abs/2204.14198
raw: "src:27af622bf5"
---

# Flamingo: a visual language model for few-shot learning

**Paper:** [arXiv](https://arxiv.org/abs/2204.14198)

Alayrac et al. bring [[gpt3-2020|GPT-3]]'s in-context learning to vision. Flamingo takes a sequence of images and text interleaved in any order and generates free-form text, so a new visual task is specified by a few worked examples in the prompt rather than by a fine-tuning run. Both heavy components stay frozen, and only the modules that connect them are trained.

![A frozen vision encoder and a frozen language model, joined by a Perceiver Resampler and gated cross-attention layers. Images and text enter as a single interleaved sequence.|900](../assets/flamingo-2022/architecture.png)

## Contribution

Four pieces, each solving a specific obstacle to the goal:

- a **Perceiver Resampler** that maps a variable number of visual features, from any resolution or frame count, onto exactly 64 tokens, bounding the cost of cross-attention,
- **gated cross-attention dense** blocks inserted between frozen language-model layers, whose outputs pass through a $\tanh$ gate with a scalar initialized to zero, so at initialization every inserted block is an exact identity and the conditioned model reproduces the frozen language model,
- a **per-image causal mask**, letting each text token cross-attend only to the most recent preceding image while dependence on earlier images survives through the language model's self-attention, which is what lets a model trained on five images accept 32 at evaluation,
- **M3W**, an interleaved image-and-text corpus scraped from 43 million webpages, alongside conventional image-text and video-text pairs.

The objective is plain conditional language modeling. There is no image-text matching, no contrastive term, and no masked image modeling.

## Results

Flamingo-80B, built on frozen Chinchilla 70B, beats every previous zero-shot or few-shot method on all 16 benchmarks, and beats the *fine-tuned* state of the art on six of them using 32 examples, around a thousandth of the task-specific data.

![Left: 32-shot performance against fine-tuned state of the art across benchmarks. Right: aggregate score against number of shots for the 3B, 9B, and 80B models.|900](../assets/flamingo-2022/results-scaling.png)

The ablations are unusually informative. Removing the interleaved corpus costs 17%, more than any other single change. Training the language model from scratch costs 12.9%, and *fine-tuning* the pretrained one costs 8.0%, so freezing beats both alternatives. Removing the tanh gating costs 4.2% and destabilizes training.

## Takeaways

- The strongest claim here is not few-shot performance but that **freezing beats fine-tuning**. Adapting the language model to the multimodal objective erodes the pretraining that made it worth attaching, and the paper measures the cost rather than asserting it.
- The zero-initialized gate is a general technique for grafting new capability onto a pretrained network without disturbing it at initialization, and the same idea appears in [[low-rank-adaptation|LoRA]]'s zero-initialized $\mathbf{B}$ and in ReZero. Any method that must add layers to a working model faces the same problem.
- Interleaved training data and in-context prompting are the same object. That is why removing M3W hurts most: a few-shot prompt *is* an interleaved sequence, and a model never trained on one cannot read one.
- The stated limitation is worth carrying: Flamingo's classification accuracy trails contrastive models such as [[clip|CLIP]], because those optimize retrieval directly and classification is a special case of it. Generating text is a strictly harder interface than ranking a supplied candidate set.

The architecture, the gating mechanism, the masking rule, and the ablations are developed on [[vision-language-models]].
