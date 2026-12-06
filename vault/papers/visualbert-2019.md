---
title: "VisualBERT: a simple and performant baseline for vision and language"
type: paper
created: 2026-07-31
updated: 2026-07-31
tags: [paper, architecture, transformer, attention]
status: mature
sources: ["src:29283273c0", "[[vision-language-models]]", "[[bert]]"]
authors: [Li L. H., Yatskar M., Yin D., Hsieh C.-J., Chang K.-W.]
year: 2019
venue: arXiv
url: https://arxiv.org/abs/1908.03557
raw: "src:29283273c0"
---

# VisualBERT: a simple and performant baseline for vision and language

**Paper:** [arXiv](https://arxiv.org/abs/1908.03557)

Li et al. ask how much of a vision-language model needs to be designed. Their answer is almost none of it: feed detected image regions into [[bert|BERT]] as extra input vectors, pretrain on image captions, and let self-attention find the correspondences on its own. This is the canonical **merged-attention** vision-language model, and it works well enough to rival architectures built specifically for each task.

![Text tokens and detected image regions enter one Transformer. Masked-token prediction reads the contextual token states, while a pooled state supports the sentence-image objective.|900](../assets/visualbert-2019/architecture.png)

## Contribution

Three parts, none of them new individually:

- image regions from a pretrained detector, embedded as the sum of an appearance feature, a segment marker, and (only when the task supplies word-region alignments) a position embedding,
- a single BERT stack over the concatenated text and region sequence, so text encoding and cross-modal fusion are the same computation,
- two visually grounded pretraining objectives on COCO: masked language modeling in which the image is always visible, and a sentence-image prediction task that asks whether a second caption also belongs to the image.

The combination is the point. No cross-modal attention is designated, no region ordering is supplied, and no task-specific module is introduced beyond a classification head.

## Results

Comparable-setting wins on VQA (70.80 test-dev against Pythia's 68.71), VCR, NLVR2 (67.4 dev against MaxEnt's 54.1), and Flickr30k grounding.

The ablation on NLVR2 is more informative than the leaderboard numbers. Early fusion is worth 5.3 points, and pretraining on paired data is worth about 4. Losing the BERT initialization costs only 2.0, which suggests grounded pretraining recovers much of what language-only pretraining provided.

The analysis section is the part that has aged best. Without any grounding supervision, individual attention heads align entity words to the correct region at up to 0.51 accuracy against a 0.17 baseline, with accuracy rising through the layers, and some heads attend from a verb to the region of its argument.

## Takeaways

- A negative result about architecture is still a result. The paper's value is showing that the elaborate cross-modal machinery of 2019 was not load-bearing, which is why it became the baseline everything else was measured against.
- The ablation separates two claims that usually travel together: pretraining helps, *and* it has to be on paired data. Text-only pretraining on the same corpus recovers a quarter of the gain.
- Reading attention heads as evidence of learned structure is fragile in general, but the Flickr30k comparison is a genuine external ground truth rather than a plausibility argument about a heatmap.

The architecture, the objectives, the full ablation, and the grounding analysis are developed on [[vision-language-models]], alongside the co-attention alternative that [[vilbert-2019|ViLBERT]] proposed the same month.
