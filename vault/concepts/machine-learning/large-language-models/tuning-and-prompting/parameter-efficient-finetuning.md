---
title: Parameter-efficient finetuning
type: concept
created: 2026-07-11
updated: 2026-07-27
tags: [transformer, training, optimization]
status: draft
sources: ["src:d44d17cb61", "src:8c9686b240"]
---

# Parameter-efficient finetuning

**Parameter-efficient finetuning (PEFT)** adapts a large pretrained model to a downstream task by training only a small subset of parameters, or a few newly added ones, while keeping most of the model frozen. It is the practical answer to the cost of full [[transfer-learning|finetuning]], which retrains every weight and so produces a complete new copy of the model for each task.

## Why not just finetune everything

Full finetuning is the strong baseline, but at the scale of modern language models it has three problems that PEFT is designed to address:

- **Storage and serving.** Each task needs its own full copy of the weights. Serving $N$ tasks means storing $N$ models, which is infeasible for a 175-billion-parameter model and hopeless if the goal is one model per user (personalization).
- **Catastrophic forgetting.** Updating all weights on a small task can overwrite what pretraining taught the model, degrading it on everything else. Freezing the backbone protects that knowledge.
- **Overfitting on small data.** With few labeled examples, tuning hundreds of millions of parameters overfits. Restricting the trainable parameters is a strong regularizer.

The goal is to adapt the model *just a little* while retaining most of the original, and to make multi-task adaptation space-efficient by sharing one frozen backbone across tasks.

## A map of the methods

PEFT methods differ in **which** parameters they train and whether they add anything to the network.

### Train a subset of existing parameters

The simplest idea is to pick part of the network and tune only that, leaving the rest frozen (specification-based tuning).

- **Top-layer finetuning.** Fine-tune only the last few layers. Tuning the final quarter of BERT/RoBERTa recovers about $90\%$ of full-finetuning performance.
- **BitFit.** Train only the **bias vectors**, freezing every weight matrix. Biases appear throughout a [[transformer]] layer, in the attention projections and the feed-forward and [[layer-normalization|layer-norm]] sublayers:

$$
\mathbf{Q} = \mathbf{W}_q\mathbf{x} + \mathbf{b}_q, \quad
\mathbf{h}_4 = \mathrm{GELU}(\mathbf{W}_2\mathbf{h}_3 + \mathbf{b}_2), \quad
\text{out} = \mathbf{g}_{LN} \odot \frac{(\mathbf{h}_5 + \mathbf{h}_3) - \mu}{\sigma} + \mathbf{b}_{LN}.
$$

Training only these $\mathbf{b}_\ast$ terms touches about $0.04\%$ of the parameters yet reaches over $95\%$ of full-finetuning quality on several benchmarks, evidence that even a tiny, fixed slice of parameters can steer a pretrained model.

### Learn which parameters to update

Rather than fixing the subset by hand, **diff pruning** (Guo et al., 2021) learns it. It writes the finetuned parameters as the pretrained ones plus a **sparse** update:

$$
\boldsymbol{\theta}_{\text{FT}} = \boldsymbol{\theta}_{\text{LM}} + \boldsymbol{\delta}_{\text{Diff}}, \qquad \boldsymbol{\delta}_{\text{Diff}} \text{ sparse.}
$$

An $L_1$ penalty shrinks values but does not directly count how many survive. Diff pruning instead uses stochastic gates and a differentiable approximation to the $L_0$ objective, which penalizes the expected number of nonzero update entries. Only the entries whose gates remain active are stored per task. Its drawback is training cost: the dense update and its gates are materialized during finetuning, so it can use more memory than full finetuning, which limits it on the largest models.

### Add small trainable modules

Instead of touching existing weights, insert new trainable pieces into the frozen network.

- [[adapter-tuning|Adapters]] add a small bottleneck module after each sublayer and train only those.
- [[prefix-tuning|Prefix tuning]] prepends trainable "virtual token" activations to the sequence at every layer and trains only the prefix.

### Reparameterize the update

- [[low-rank-adaptation|LoRA]] leaves the architecture unchanged and expresses each weight's update as a low-rank product $\mathbf{B}\mathbf{A}$, which can be merged back into the weights so inference is unchanged.

## Comparing the families

| Family | Method | What is trained | Trainable params | Inference cost |
| --- | --- | --- | --- | --- |
| Partial | Top layers | last few layers | moderate | none |
| Partial | BitFit | bias vectors only | ~0.04% | none |
| Sparse | Diff pruning | sparse update over all weights | small (stored) | none, but high training memory |
| Additive | Adapters | inserted bottleneck modules | ~0.5-4% | added latency (run in sequence) |
| Additive | Prefix tuning | prepended prefix activations | ~0.1% | uses up sequence length |
| Reparam. | LoRA | low-rank weight update | ~0.01-1% | none (merged into weights) |

The families trade off along two axes: how few parameters they train, and what they cost at inference. BitFit and diff pruning are the leanest but constrained. Adapters and prefix tuning are flexible but add serving overhead. LoRA is the one that reaches full-finetuning quality with a tiny footprint and no added inference cost, which is why it became the default.
