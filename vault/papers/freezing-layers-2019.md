---
title: "Freezing Layers During Fine-Tuning"
type: paper
created: 2026-07-30
updated: 2026-07-30
tags: [paper, transformer, training, optimization]
status: draft
sources: ["src:e160846671"]
authors: [Lee J., Tang R., Lin J.]
year: 2019
venue: arXiv preprint
url: https://arxiv.org/abs/1911.03090
raw: "src:e160846671"
---

# Freezing Layers During Fine-Tuning

**Paper:** [arXiv](https://arxiv.org/abs/1911.03090)

Earlier work had observed that the last blocks of a pretrained [[transformer]] change the most during finetuning. This paper (full title "What Would Elsa Do? Freezing Layers During Transformer Fine-Tuning") turns that observation into a measurement: how many of the final blocks actually need to be trainable? It is the source for the top-layer numbers in [[parameter-efficient-finetuning]].

## Key contribution

A sweep rather than a method. For [[bert|BERT]] and [[roberta-2019|RoBERTa]], in both base and large variants, the authors freeze the embeddings and the first $N$ encoder blocks, finetune the rest on eight GLUE tasks, and vary $N$ from half the depth up to the whole stack. The unit throughout is a whole [[transformer]] block, 12 of them in the base models and 24 in the large ones, with the task head always trainable. The answer: **a fourth of the final blocks is enough for roughly $90\%$ of full-finetuning quality**, and the first half of the model can be frozen at little cost.

The design choice that makes the numbers readable is the relative score. Each frozen model is compared against its own fully finetuned baseline, which puts BERT and RoBERTa on the same zero line despite their different absolute quality.

## Results

Three operating points on BERT-base, across the GLUE development sets. Each task uses its own metric, given in the second header row, so the columns are not comparable to each other:

![Three operating points for BERT-base across nine GLUE tasks, labelled by the block frozen up to: 0th, 9th, and 12th.|820](../assets/freezing-layers-2019/table-3-bert-base.png)

"Frozen up to" counts encoder blocks from the bottom, so the $0^\text{th}$ row is ordinary full finetuning and the $12^\text{th}$ freezes the entire stack, leaving only the output and task-specific layers. The middle row is the smallest trainable set reaching $90\%$ parity, with CoLA excluded as an outlier.

Across all four models, that middle operating point lands at 3 of 12 blocks for BERT-base, 5 of 12 for RoBERTa-base, 6 of 24 for BERT-large, and 7 of 24 for RoBERTa-large:

![Operating points for BERT-base and RoBERTa-base on the left, BERT-large and RoBERTa-large on the right, over CoLA, SST-2, MRPC and STS-B. Freezing the entire stack collapses RoBERTa in particular, whose CoLA score falls to zero.|860](../assets/freezing-layers-2019/tables-4-5-all-models.png)

The fully frozen rows are worth a second look. RoBERTa degrades far more sharply than BERT when nothing in the stack is trainable, scoring $0.0$ Matthews correlation on CoLA and $20.0$ Spearman on STS-B in the base variant, against BERT's $29.4$ and $78.1$. Its representations are less usable off the shelf even though it is the stronger model once finetuned.

Sweeping $N$ continuously shows how the curve gets there. The $x$-axis counts frozen initial blocks, from every block frozen at the left to half the network trainable at the right, so trainable capacity grows to the right. The $y$-axis is the gap to that model's own full-finetuning score, which is the dashed line at zero rather than a plotted point:

![Relative quality against the number of frozen initial blocks, for BERT and RoBERTa on CoLA, SST-2, MRPC and STS-B, base variants on top and large variants below. Every curve rises steeply as the first few blocks are unfrozen, then flattens well before half the network is trainable.|780](../assets/freezing-layers-2019/frozen-layers-all.png)

Unfreezing the first block or two recovers most of the gap, after which returns diminish sharply. Freezing everything but the output and task-specific layers leaves the model at about $64\%$ of its original quality on average, so the readout alone is never sufficient.

## Takeaways

- The headline is a budget, not a mechanism: it says where the useful capacity sits, not how to exploit it. Top-layer finetuning remains expensive because transformer blocks are uniform in size, so a quarter of the blocks is a quarter of the non-embedding parameters. Methods like [[adapter-tuning|adapters]] and [[low-rank-adaptation|LoRA]] reach comparable quality two orders of magnitude cheaper.
- The result is a concrete instance of the general layerwise picture, where lower layers hold task-general features and upper layers do task-specific work. It is the same reason the adapters paper found its lower-layer modules nearly ablatable.
- Finetuning everything is not always best. On SST-2, both large models improve consistently when 12 to 16 blocks are frozen, which the authors read as overparameterization for that task.
- CoLA is the standing exception. Linguistic acceptability degrades much faster than the other tasks as blocks are frozen, and the paper excludes it when computing the $90\%$ threshold, which is worth remembering before generalizing the headline number.
