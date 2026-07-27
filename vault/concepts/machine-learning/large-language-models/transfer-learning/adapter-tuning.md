---
title: Adapter tuning
type: concept
created: 2026-07-11
updated: 2026-07-27
tags: [transformer, training, optimization]
status: draft
sources: ["[[adapters-2019]]", "src:d44d17cb61"]
---

# Adapter tuning

**Adapter tuning** adapts a frozen pretrained [[transformer]] to a downstream task by inserting small trainable **adapter modules** between its existing layers and training only those, instead of retraining the whole model. It was the first [[parameter-efficient-finetuning|parameter-efficient]] alternative to full [[transfer-learning|finetuning]] to nearly match it on NLP: on GLUE it comes within $0.4\%$ of finetuned BERT while adding about $3.6\%$ new parameters per task.

The motivation is the online, many-task setting. Finetuning produces a full copy of the model for every task, so serving $N$ tasks costs $N$ models. Adapter tuning instead keeps one shared frozen backbone and attaches a small set of task-specific parameters per task, giving two properties finetuning lacks: models stay **compact** (little growth per task) and **extensible** (a new task is added without touching the parameters of existing ones, so nothing is forgotten).

## The adapter module

An adapter is a **bottleneck**: it projects the $d$-dimensional layer activations down to a small dimension $m$, applies a nonlinearity, and projects back up to $d$, wrapped in an internal skip connection ([[residual-connections|residual]]).

![The bottleneck adapter (right) and where it is inserted in a Transformer layer (left). Only the adapters and layer-norm parameters are trained; the attention and feed-forward weights stay frozen.|560](../../../../assets/adapter-tuning/adapter-architecture.svg)

With $m \ll d$ the module is cheap: the parameters added per adapter, including biases, are

$$
2 m d + d + m,
$$

dominated by the two projection matrices. The bottleneck dimension $m$ is the single knob trading performance against size; in practice it sits at roughly $0.5$ to $8\%$ of the model's parameters.

The skip connection is what makes the module safe to insert. If the projection weights start near zero, the adapter starts as an approximate **identity function**, so at the first step the adapted network computes almost exactly what the pretrained network did. Training then gradually lets the adapters reshape the activations rather than perturbing a working model from the start. This **near-identity initialization** is essential: the paper draws the initial weights from a zero-mean Gaussian with standard deviation $10^{-2}$, and finds training is robust below that but degrades if the initialization is too large.

## Where the adapters go

Each Transformer layer has two sub-layers, [[multi-head-attention|multi-head attention]] and a feed-forward block, each followed by a projection back to the input size, a skip connection, and [[layer-normalization]]. Adapter tuning inserts **two adapters per layer**: one right after the attention projection and one right after the feed-forward projection, each placed on the sub-layer output before the residual add and layer norm.

Everything else in the backbone is frozen. The only trainable parameters are the adapters, the [[layer-normalization|layer-norm]] scale and shift (retuned per task, another $2d$ per layer), and the final task classification head. Retuning the layer-norm parameters alone, however, is not enough for good performance, so the adapters are doing the real work.

## Why it stays compact and extensible

The three transfer methods differ in what they train. Write the pretrained network as $\phi_{\mathbf{w}}$ with frozen weights $\mathbf{w}$, and the task-specific parameters as $\mathbf{v}$:

- **Feature-based transfer** stacks a new model on frozen features, $\chi_{\mathbf{v}}(\phi_{\mathbf{w}}(\mathbf{x}))$, and trains only $\mathbf{v}$.
- **Finetuning** adjusts $\mathbf{w}$ itself for each task, so each task keeps its own full copy.
- **Adapter tuning** defines a new function $\psi_{\mathbf{w},\mathbf{v}}$ with $\mathbf{w}$ copied from pretraining and initialized so that $\psi_{\mathbf{w},\mathbf{v}_0}(\mathbf{x}) \approx \phi_{\mathbf{w}}(\mathbf{x})$, then trains only $\mathbf{v}$ with $\lvert\mathbf{v}\rvert \ll \lvert\mathbf{w}\rvert$.

Because $\mathbf{w}$ is shared and frozen, many tasks reuse it and the total size stays near $1\times$ the base model. And because tasks never modify shared weights, adding a task cannot degrade an old one: unlike continual finetuning, adapter tuning has perfect memory of previous tasks by construction, which is its link to **continual** and **multi-task learning** (but without needing all tasks at once).

## What the results show

Transferring BERT to $26$ text tasks, adapters track full finetuning closely at a fraction of the parameters:

| Setting | Adapters | Full finetuning | Adapter params/task |
| --- | ---: | ---: | ---: |
| GLUE (BERT-large) | 80.0 | 80.4 | 3.6% (total $1.3\times$ vs $9\times$) |
| 17 extra classification tasks | 73.3 | 73.7 | 1.14% (total $1.19\times$ vs $17\times$) |
| SQuAD v1.1 (F1, size 64) | 90.4 | 90.7 | ~2% |

The headline is two orders of magnitude fewer trained parameters at roughly equal quality. Finetuning only the top few layers, a cheaper baseline, degrades far faster as its parameter count shrinks, so the gain is not simply from training fewer layers.

An ablation is revealing: removing any single layer's adapters barely changes accuracy, but removing all of them collapses the model to majority-class guessing. Removing the adapters in the lowest layers has almost no effect, so adapters **automatically concentrate their influence on the higher layers**, matching the intuition that lower layers hold task-general features and higher layers task-specific ones.

## Composing language and task adapters

Adapters can separate *which language* an input uses from *which task* the model should perform. **MAD-X** (Multiple ADapters for Cross-lingual transfer, Pfeiffer et al. 2020) trains three components around one frozen multilingual backbone:

- a **language adapter** for each language, trained with masked language modeling on unlabeled text,
- a **task adapter**, trained on labeled data above the source-language adapter,
- an **invertible adapter** around the embedding layer, trained with the language adapter to correct the mismatch between the shared vocabulary and one language's lexical space.

The language and task adapters are stacked inside every Transformer layer. The diagram shows that repeated layer once, rather than implying that either adapter sits only after the complete backbone.

![MAD-X first learns a language adapter from unlabeled text, then learns a task adapter above the source-language adapter. At transfer time it keeps the task adapter and swaps only the language adapter.|700](../../../../assets/adapter-tuning/mad-x-composition.svg)

The key operation is swapping. Train an English named-entity recognition adapter above the English language adapter, then replace only the English language adapter with a Quechua one at inference. The task adapter still sees the kind of language-normalized representation it learned to consume, so labeled English data can support zero-shot transfer to Quechua.

The invertible adapter uses an additive coupling transform. Split an embedding into two vectors, $\mathbf{e} = [\mathbf{e}_1;\mathbf{e}_2]$, and compute

$$
\mathbf{o}_1 = \mathbf{e}_1 + F(\mathbf{e}_2),
\qquad
\mathbf{o}_2 = \mathbf{e}_2 + G(\mathbf{o}_1).
$$

No special restriction on the nonlinear functions $F$ and $G$ is needed. The order itself makes the map reversible:

$$
\mathbf{e}_2 = \mathbf{o}_2 - G(\mathbf{o}_1),
\qquad
\mathbf{e}_1 = \mathbf{o}_1 - F(\mathbf{e}_2).
$$

The forward transform adapts the input embeddings before the shared backbone. When the input and output embeddings are tied, the inverse transform before the output layer returns hidden representations to the shared vocabulary space. Language adapters and task adapters therefore compose without permanently changing either the backbone or one another.

## Relation to LoRA

Adapter tuning established parameter-efficient adaptation, and [[low-rank-adaptation|LoRA]] is the direct response to its main drawback. Because an adapter is an extra module inserted into the computation path, it must be run **sequentially** at inference, adding latency that is most noticeable in low-batch, online serving. LoRA instead expresses the update as a low-rank change to an existing weight matrix, which can be **merged** back into that matrix after training, so it adds no inference cost while keeping the same parameter efficiency.

:::example Adapter parameters for BERT-large
BERT-large has hidden size $d = 1024$ and $24$ layers. With bottleneck $m = 64$ and two adapters per layer, each adapter holds

$$
2 m d + d + m = 2 \cdot 64 \cdot 1024 + 1024 + 64 = 132{,}160
$$

parameters. Across two per layer over $24$ layers that is $132{,}160 \times 48 \approx 6.3$ million, about $2\%$ of BERT-large's $330$ million. Serving a hundred tasks then costs one $330$M backbone plus a hundred $\sim\!6$M adapter sets, roughly $1.9\times$ the base model, instead of a hundred separate $330$M finetuned copies.
:::
