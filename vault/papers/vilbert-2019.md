---
title: "ViLBERT: pretraining task-agnostic visiolinguistic representations"
type: paper
created: 2026-07-31
updated: 2026-07-31
tags: [paper, architecture, transformer, attention, embeddings]
status: mature
sources: ["src:7dc9e620eb", "[[vision-language-models]]", "[[bert]]", "[[transfer-learning]]"]
authors: [Lu J., Batra D., Parikh D., Lee S.]
year: 2019
venue: NeurIPS 2019
url: https://arxiv.org/abs/1908.02265
raw: "src:7dc9e620eb"
---

# ViLBERT: pretraining task-agnostic visiolinguistic representations

**Paper:** [arXiv](https://arxiv.org/abs/1908.02265)

Lu et al. argue that **visual grounding should itself be pretrained**, rather than learned separately inside every downstream task from separately pretrained vision and language models. Their model keeps two parallel [[bert|BERT]]-style streams and connects them with co-attentional layers that exchange keys and values, which makes it the canonical **co-attention** vision-language architecture.

![Two parallel streams, one visual and one linguistic, connected by co-attentional Transformer blocks at chosen depths. The text stream is processed alone for L-k layers before the first exchange.|900](../assets/vilbert-2019/architecture.png)

## Contribution

The technical core is the **co-attentional transformer layer**. Each stream computes its own queries, keys, and values, then hands its keys and values to the other, so the visual stream attends with visual queries over linguistic keys and the linguistic stream does the reverse. Everything after the attention block, including the residual add, is a standard Transformer block.

Two consequences follow that a single-stream model cannot have. The streams may have different depths, matching the fact that detector region features are already high-level while subwords are not. And the point at which the two inputs stop being independent is a design parameter, which is what makes cached retrieval possible.

Pretraining on 3.1 million Conceptual Captions pairs uses masked multi-modal modeling and multi-modal alignment prediction. The masked-region target is a distribution over the detector's semantic classes, supervised by KL divergence against the detector's own output, rather than a regression onto the original feature vector. The paper's reasoning is that language identifies high-level semantics and cannot reconstruct exact features, and that a squared-error loss is hard to balance against a cross-entropy language loss.

## Results

State of the art on VQA, VCR, RefCOCO+, and Flickr30k caption-based retrieval, by 2 to 10 points, with only a classification layer added per task.

The controlled comparison against a single-stream ablation is what makes the architectural claim rather than the scale claim: two streams beat one both with and without pretraining, and the single-stream baseline could not be evaluated on retrieval at all because no representation can be cached.

Zero-shot retrieval reaches 31.86 R1 on Flickr30k with no fine-tuning on it, against 48.60 for the fine-tuned prior state of the art, and 0.00 without pretraining.

## Takeaways

- The KL-over-classes target is the most reusable idea here. It states a principle about masked modeling generally: match the granularity of the target to the granularity the conditioning signal can actually determine.
- The depth ablation refuses a single answer. VQA and retrieval want six to eight co-attentional blocks, while VCR and referring expressions do better shallower, so how much cross-modal aggregation to do is a property of the task rather than a hyperparameter with a best value.
- The caching argument is the practical reason co-attention persisted after merged attention stopped scaling, and it is the same argument that later favoured one-directional cross-attention in [[flamingo-2022|Flamingo]].
- Published within days of [[visualbert-2019|VisualBERT]], which reached similar conclusions from the opposite architectural premise. Read together they bracket the design space that the field then spent three years filling in.

The co-attention mechanism, the objectives, and the results are developed on [[vision-language-models]].
