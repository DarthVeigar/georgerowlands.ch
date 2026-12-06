---
title: "Parameter-Efficient Transfer Learning for NLP"
type: paper
created: 2026-07-11
updated: 2026-07-15
tags: [paper, transformer, training, optimization]
status: draft
sources: ["src:7889e34caf"]
authors: [Houlsby N., Giurgiu A., Jastrzebski S., Morrone B., de Laroussilhe Q., Gesmundo A., Attariyan M., Gelly S.]
year: 2019
venue: ICML 2019
url: https://arxiv.org/abs/1902.00751
raw: "src:7889e34caf"
---

# Parameter-Efficient Transfer Learning for NLP

**Paper:** [arXiv](https://arxiv.org/abs/1902.00751)

This paper introduced **adapter tuning** for NLP: adapt a frozen pretrained [[transformer]] to a task by inserting small bottleneck modules and training only those. The module design, placement, and analysis live in the concept page [[adapter-tuning]]; this page is the view over the paper.

## Key contribution

The paper shows that a frozen [[bert|BERT]] plus tiny per-layer **adapter modules** can nearly match full [[transfer-learning|finetuning]] while training two orders of magnitude fewer parameters. The technical core is a bottleneck adapter (down-project, nonlinearity, up-project, internal skip) with a **near-identity initialization**, inserted twice per Transformer layer. Because the backbone is shared and frozen, one model extends to many tasks compactly and without forgetting, which finetuning cannot do (it needs a full copy per task).

## Results

Transferring BERT to $26$ text tasks, adapters stay within a fraction of a point of finetuning at a tiny parameter cost:

| Method | Trained params/task | Total size (GLUE) | GLUE score |
| --- | ---: | ---: | ---: |
| Full finetuning (BERT-large) | 100% | $9\times$ | 80.4 |
| **Adapters (size 8-256)** | **3.6%** | **$1.3\times$** | **80.0** |
| Adapters (size 64) | 2.1% | $1.2\times$ | 79.6 |

The same pattern holds on $17$ further classification tasks ($73.3$ vs $73.7$, $1.19\times$ total parameters) and on SQuAD v1.1 (size-64 adapters reach F1 $90.4$ vs $90.7$). Finetuning only the top layers, the natural cheap baseline, loses accuracy much faster as its parameter budget drops.

## Takeaways

- This is the paper that made "freeze the backbone, train a small module" a serious competitor to finetuning for large models, a year before it became standard practice.
- The near-identity initialization is the load-bearing trick: starting the adapter as an identity keeps the pretrained model intact and makes training stable. Too large an init and the model fails to train.
- The ablation (lower-layer adapters barely matter, adapters concentrate on higher layers) is a clean piece of evidence for the general view that lower layers are task-general and higher layers task-specific.
- The unavoidable cost is inference latency: adapters are extra layers run in sequence. [[low-rank-adaptation|LoRA]] later kept the parameter efficiency while removing that latency by merging a low-rank update into the existing weights.
