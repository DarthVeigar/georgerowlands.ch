---
title: Low-rank adaptation
type: concept
created: 2026-07-11
updated: 2026-07-27
tags: [transformer, training, optimization]
status: draft
sources: ["[[lora-2021]]", "src:d44d17cb61"]
---

# Low-rank adaptation

**Low-rank adaptation (LoRA)** adapts a large pretrained model to a downstream task by freezing its weights and learning a small **low-rank update** to each weight matrix, instead of retraining the whole model. It is a [[parameter-efficient-finetuning|parameter-efficient]] alternative to full [[transfer-learning|finetuning]]: it trains a tiny fraction of the parameters, adds no inference cost, and lets one frozen backbone serve many tasks by swapping small adapter matrices.

The motivation is deployment cost. Full finetuning produces a separate copy of every parameter for each task. For a 175-billion-parameter model that is one 175B checkpoint per task, which is expensive to store, load, and switch between. LoRA replaces each task's update with two small matrices, cutting the per-task footprint by orders of magnitude while matching finetuning quality.

## The low-rank update

Take a pretrained weight matrix $\mathbf{W}_0 \in \mathbb{R}^{d \times k}$ (for example an [[multi-head-attention|attention projection]]). Finetuning would learn a full update $\Delta\mathbf{W} \in \mathbb{R}^{d \times k}$ and use $\mathbf{W}_0 + \Delta\mathbf{W}$. LoRA instead constrains the update to be **low rank**, factoring it as a product of two thin matrices:

$$
\Delta\mathbf{W} = \mathbf{B}\mathbf{A}, \qquad \mathbf{B} \in \mathbb{R}^{d \times r},\quad \mathbf{A} \in \mathbb{R}^{r \times k},\quad r \ll \min(d, k).
$$

Here $r$ is the **rank** of the adaptation, the single knob that sets its capacity. During training $\mathbf{W}_0$ is frozen and receives no gradient, and only $\mathbf{A}$ and $\mathbf{B}$ are learned. Because the frozen path and the update path both act on the same input and are summed, the modified layer computes

$$
\mathbf{h} = \mathbf{W}_0\mathbf{x} + \Delta\mathbf{W}\mathbf{x} = \mathbf{W}_0\mathbf{x} + \mathbf{B}\mathbf{A}\mathbf{x}.
$$

![The LoRA reparametrization: the frozen pretrained matrix and a trainable low-rank path share the input and sum their outputs. The rank-r bottleneck makes the update cheap.|440](../../../../assets/low-rank-adaptation/lora-reparametrization.svg)

Two details make this train well:

- **Initialization.** $\mathbf{A}$ starts from a random Gaussian and $\mathbf{B}$ starts at zero, so $\Delta\mathbf{W} = \mathbf{B}\mathbf{A} = \mathbf{0}$ at the first step. Training therefore begins exactly at the pretrained model and departs from it gradually, rather than perturbing it randomly.
- **Scaling.** The update is scaled by $\tfrac{\alpha}{r}$ with $\alpha$ a constant. This keeps the size of the update roughly stable as $r$ changes, so the learning rate does not have to be retuned for every rank. In practice $\alpha$ is set to the first $r$ tried and then left alone.

The number of trainable parameters is $2 d r$ per adapted matrix (the sizes of $\mathbf{A}$ and $\mathbf{B}$), versus $d k$ for a full update. When $r$ is small this is a dramatic reduction.

## Why a low rank is enough

LoRA rests on the **intrinsic-rank hypothesis**: the change a model needs during adaptation lives in a very low-dimensional subspace, even though the weights themselves are full rank. This follows earlier findings that overparametrized models have a low *intrinsic dimension*, learning efficiently even when their updates are confined to a small random subspace. LoRA applies that idea directly to the weight update $\Delta\mathbf{W}$.

The paper's experiments on GPT-3 support this strongly. A rank as small as $r = 1$ or $2$ adapts the attention weights competitively, even though the full dimension is $d = 12{,}288$. Increasing $r$ barely changes which subspace is learned: the top singular directions found at $r = 8$ and $r = 64$ largely coincide, so the extra directions at high rank carry mostly noise. The useful signal is genuinely low rank.

A complementary analysis asks how the learned update relates to the frozen weights. Projecting $\mathbf{W}$ onto the subspace of $\Delta\mathbf{W}$ shows that $\Delta\mathbf{W}$ correlates with $\mathbf{W}$ far more than a random matrix would, yet it does **not** simply repeat $\mathbf{W}$'s dominant directions. Instead it **amplifies directions already present in $\mathbf{W}$ but not emphasized there**, with a large amplification factor (about $20\times$ for $r = 4$). Adaptation looks less like learning new features and more like turning up features the pretrained model already had, but had left quiet for the general task.

## No inference latency

LoRA's design is linear, so once training is done the update can be **merged** back into the weights. Compute $\mathbf{W} = \mathbf{W}_0 + \mathbf{B}\mathbf{A}$ once and run the model exactly as before: the adapted model has the same shape and the same speed as the original. To switch tasks, subtract the current $\mathbf{B}\mathbf{A}$ and add a different task's $\mathbf{B}'\mathbf{A}'$, a cheap operation.

This is the key advantage over the two earlier families of efficient adaptation, [[adapter-tuning|adapter layers]] and [[prefix-tuning|prefix tuning]]:

| Method | Mechanism | Cost it adds |
| --- | --- | --- |
| Adapter layers | insert small trainable modules between existing layers | extra layers run **sequentially** at inference, adding latency (worst in low-batch, online serving) |
| Prefix / prompt tuning | prepend trainable "virtual token" activations | consumes part of the usable sequence length, and optimizes awkwardly |
| **LoRA** | low-rank update merged into existing weights | **none**: identical inference cost by construction |

LoRA is also a strict **generalization of finetuning**. Allowing $r$ to grow to the full rank of the weight matrices recovers the expressiveness of training every parameter, so LoRA interpolates between a tiny adapter and full finetuning as its budget increases, rather than converging to a weaker model class the way adapters (toward an MLP) or prefix methods (toward a length-limited model) do.

## Where to apply it in a Transformer

LoRA can wrap any dense layer, but the paper studies the [[transformer]]'s self-attention projections: the query, key, value, and output matrices $\mathbf{W}_q, \mathbf{W}_k, \mathbf{W}_v, \mathbf{W}_o$ (see [[multi-head-attention]]). Under a fixed parameter budget, **spreading the budget across more matrices beats concentrating it in one**: adapting both $\mathbf{W}_q$ and $\mathbf{W}_v$ at a small rank outperforms adapting $\mathbf{W}_q$ alone at a larger rank. In their main experiments they adapt only $\mathbf{W}_q$ and $\mathbf{W}_v$ and freeze the MLP blocks, which is already enough to match full finetuning on [[bert|RoBERTa/DeBERTa]] and [[gpt|GPT-2/GPT-3]].

## Practical benefits

- **Memory.** Because the frozen parameters need no gradients or optimizer state, an adaptive optimizer like Adam stores its moments only for the small matrices. On GPT-3 175B this cut training VRAM from 1.2 TB to 350 GB.
- **Checkpoint size and task-switching.** With $r = 4$ on the query and value projections, the per-task checkpoint shrinks roughly $10{,}000\times$ (from 350 GB to about 35 MB). Hosting a hundred tasks then means one shared backbone plus a hundred tiny adapters, not a hundred full models.
- **Throughput.** Skipping gradients for the frozen majority of parameters also speeds training (about 25% on GPT-3 175B versus full finetuning).

The main limitation is batching: if the weights are merged for zero latency, a single forward pass cannot cheaply mix inputs that need different task adapters, unless the updates are kept separate at some latency cost.

:::example Parameter count on GPT-3 175B
Adapt only the query and value projections, each $d_{\text{model}} \times d_{\text{model}}$ with $d_{\text{model}} = 12{,}288$, across all $96$ layers, at rank $r = 4$.

Each adapted matrix costs $2 d_{\text{model}} r = 2 \times 12{,}288 \times 4 = 98{,}304$ parameters. With two matrices per layer over $96$ layers:

$$
2 \times 96 \times 98{,}304 \approx 1.9 \times 10^{7}.
$$

That is roughly $19$ million trainable parameters against the model's $175$ billion, about $0.01\%$. The full update $\Delta\mathbf{W}$ for one $12{,}288 \times 12{,}288$ matrix would have held $1.5 \times 10^{8}$ parameters on its own, more than the entire LoRA adaptation of the whole network.
:::
