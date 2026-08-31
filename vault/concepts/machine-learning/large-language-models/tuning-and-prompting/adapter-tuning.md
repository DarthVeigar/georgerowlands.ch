---
title: Adapter tuning
type: concept
created: 2026-07-11
updated: 2026-07-30
tags: [transformer, training, optimization]
status: draft
sources: ["[[adapters-2019]]", "src:d44d17cb61"]
---

# Adapter tuning

**Adapter tuning** adapts a frozen pretrained [[transformer]] to a downstream task by inserting small trainable **adapter modules** between its existing layers and training only those, instead of retraining the whole model.

The motivation is the online, many-task setting. Full [[transfer-learning|finetuning]] produces a full copy of the model for every task, so serving $N$ tasks costs $N$ models. Adapter tuning belongs to [[parameter-efficient-finetuning|parameter-efficient finetuning]] but sits on the far side of that family's main split: rather than retraining a chosen subset of the weights the model already has, it freezes every one of them and adds new ones.

Keeping one shared backbone and attaching a small module per task gives two properties finetuning lacks. Models stay **compact**, growing little with each task, and **extensible**, since a new task never touches the parameters of an existing one and so cannot degrade it. That second property is a guarantee by construction rather than an empirical finding, which is what separates it from continual finetuning, where old tasks are forgotten. The method was shown on BERT but assumes nothing specific to it, and applies to any architecture built from stacked layers.

Because the modules are separable they also **compose**. [MAD-X](https://arxiv.org/abs/2005.00052) stacks a language adapter and a task adapter in each layer, trains the task on labelled English data, then swaps in a different language adapter at inference, so a task learned in one language transfers zero-shot to another without retraining either part.

## The adapter module

An adapter is a small neural network shaped as a **bottleneck**: it projects the $d$-dimensional layer activations down to a small dimension $m$, applies a nonlinearity, and projects back up to $d$, wrapped in an internal skip connection ([[residual-connections|residual]]).

These adapters are inserted twice in each Transformer layer, once after the attention projection and once after the feed-forward projection. Everything else in the backbone is frozen, so the only trainable parameters are the adapters, the [[layer-normalization|layer-norm]] scale and shift (retuned per task, another $2d$ per layer), and the final task classification head. Training the layer-norm parameters raises an obvious question about which component is really responsible, and the ablation below settles it: tuning them alone falls well short of any adapter setting.

![Left, a Transformer layer with the two adapters in place. Right, the inside of one adapter. Green marks every parameter that is trained.|760](../../../../assets/adapters-2019/adapter-architecture.png)

With $m \ll d$ the module is cheap: the parameters added per adapter, including biases, are

$$
2 m d + d + m,
$$

dominated by the two projection matrices. The bottleneck dimension $m$ is the single knob trading performance against size.

:::example Adapter parameters for BERT-large
BERT-large has hidden size $d = 1024$ and $24$ layers. With bottleneck $m = 64$, each adapter holds

$$
2 m d + d + m = 2 \cdot 64 \cdot 1024 + 1024 + 64 = 132{,}160
$$

parameters. Two per layer over $24$ layers is $132{,}160 \times 48 \approx 6.3$ million, about $1.9\%$ of BERT-large's $330$ million. Serving a hundred tasks costs one $330$M backbone plus a hundred $\sim\!6.3$M adapter sets, so $1 + 100 \times 1.9\% \approx 2.9\times$ the base model rather than the $100\times$ that separate finetuned copies would need.
:::

### Starting from the identity

The internal skip connection is what makes the module safe to insert into a working network. If the projection weights start near zero, the two projections contribute almost nothing and the adapter begins as an approximate **identity function**, so at the first step the adapted network computes essentially what the pretrained network did. Training then lets the adapters reshape activations gradually, instead of disturbing a trained model before it has learned anything about the task. This **near-identity initialization** is essential, and the initial weights are drawn from a zero-mean Gaussian with standard deviation $10^{-2}$. How much that number matters is measured further down.

### Why a bottleneck

Parameter count is the stated reason, and it is the whole of the storage argument. But the shape does something a plain $d \times d$ layer would not, and it is worth being precise about what, because the obvious reading is wrong.

The tempting story is an information bottleneck: squeezing to $m$ dimensions forces the module to keep only what the task needs. That is not what happens here, because the skip connection carries the full $d$-dimensional activation around the module untouched. Writing the adapter over an input $\mathbf{x}$,

$$
\mathrm{Adapter}(\mathbf{x}) = \mathbf{x} + \mathbf{W}_{\text{up}}\,f(\mathbf{W}_{\text{down}}\mathbf{x} + \mathbf{b}_{\text{down}}) + \mathbf{b}_{\text{up}},
$$

with $f$ the nonlinearity, nothing about $\mathbf{x}$ is discarded. What passes through the narrow waist is not the representation but the correction added to it, so $m$ constrains how rich that correction may be, not how much information survives.

Read that way the bottleneck is capacity control on the update. A task can move the representation only within a nonlinear family built from $m$ intermediate coordinates, which is a hard ceiling on how far adaptation can drag the model from its pretrained behaviour. On the small datasets adapters are aimed at, that ceiling acts as a regularizer, and it is the same reason the near-identity initialization matters: both keep the adapted model close to the pretrained one, one by where training starts and the other by how far it can go.

The premise this rests on is that the correction a task needs really is low-dimensional, and that is an empirical claim rather than an assumption. Sweeping $m$ tests it directly, and the result is below. [[low-rank-adaptation|LoRA]] later builds on the same premise, restricting the update to an explicit low-rank product instead of a bottleneck with a nonlinearity in it.

The authors also tried richer designs, adding normalization inside the adapter, stacking more layers in it, changing the activation, inserting adapters only in the attention sublayer, and running them in parallel to the main path rather than in series. None beat the plain bottleneck, so its simplicity is a finding and not just a starting point.

## Matching full finetuning

The design is simple, so what matters is whether it holds up. On GLUE with BERT-large, with the bottleneck size chosen per task from $\{8, 64, 256\}$:

![GLUE test results with BERT-large. Columns give total parameters across all tasks and trained parameters per task, then the nine task scores and the average.|900](../../../../assets/adapters-2019/table-1-glue-results.png)

The accuracy columns are the uninteresting part, since adapters land four tenths of a point behind finetuning and the story would be the same at half that gap. The result is in the first column. Solving all nine tasks costs $1.3\times$ one BERT-large instead of $9.0\times$, because the backbone is stored once and only the modules differ. Fixing the bottleneck at $64$ for every task instead of tuning it costs another $0.4$, so the single hyperparameter the method introduces is not delicate.

A second suite of $17$ classification tasks, deliberately varied in size and difficulty, moves to BERT-base and sweeps a smaller range of bottleneck sizes, $\{2, 4, 8, 16, 32, 64\}$, again picking the best per task. It also adds two baselines worth understanding:

![Test accuracy on 17 additional classification tasks with BERT-base, comparing a no-BERT AutoML baseline, full finetuning, variable finetuning of the top n layers, and adapters, with total and per-task parameter counts at the foot.|760](../../../../assets/adapters-2019/table-2-extra-tasks.png)

- **No BERT baseline** is not a competitor but a sanity check. These tasks have no established state of the art, so the authors ran an automated architecture search over conventional feedforward and convolutional networks stacked on frozen public text embeddings, roughly ten thousand candidate models per task. It exists to show that the BERT numbers are worth taking seriously at all, and it lands below every BERT row.
- **Variable FT** is finetuning only the top $n$ layers and freezing the rest, with $n$ swept per task. On BERT-base's twelve layers $n = 12$ is ordinary full finetuning, so this baseline contains finetuning as a special case and can only match or beat it.

And it does beat it, $74.0$ against $73.7$, which is what you would expect on small datasets where the extra capacity mostly overfits. The point is what that costs: it trains $52.9\%$ of the network on average and still needs $9.9\times$ storage. Adapters give up $0.7$ points on accuracy for $1.19\times$. Beating full finetuning on these tasks is not hard, doing it compactly is, and accuracy is simply the wrong axis to rank these methods on.

That comparison also isolates what adapters contribute, because variable FT is the closest possible control. Both train a small part of a frozen backbone, so if the gain came from training less rather than from *what* is trained, a depth-based subset at a matched budget would keep up. Sweeping both against their parameter counts settles it, on two GLUE tasks picked from opposite ends of the data range. **MNLI** (Multi-Genre Natural Language Inference) asks whether one sentence entails, contradicts, or is neutral toward another, from roughly $393$k training examples, and its *matched* split MNLI-m tests on the genres seen in training. **CoLA** (Corpus of Linguistic Acceptability) asks whether a single sentence is grammatically acceptable, from about $8.5$k.

![Validation accuracy against the number of trained parameters per task, on MNLI-m (left) and CoLA (right) with BERT-base, comparing adapters over a sweep of bottleneck sizes, top-layer finetuning over a sweep of trained layers, and layer-norm parameters alone.|860](../../../../assets/adapters-2019/param-efficiency.png)

A depth-based subset does not keep up, and the logarithmic axis is what makes the size of the gap visible. Orange is nearly flat from $10^5$ parameters upward, so the bottleneck can shrink a hundredfold before accuracy moves, which is the evidence that the correction a task needs really is low-dimensional. Blue only catches up at the far right, where it has stopped being a cheap method and is training essentially the whole model. Between those extremes the two are separated by several points at equal cost: the top layer of BERT-base alone is roughly $9$M parameters for $77.8\%$ on MNLI-m, while size-$64$ adapters are roughly $2$M for $83.7\%$, four times smaller and six points better.

The green dot closes the remaining loophole. Adapter tuning also retrains the layer-norm parameters, so those might be doing the work rather than the adapters. Tuning them alone is $40$k parameters and lands three to four points below every adapter setting, so they are not.

## Which adapters matter

Removing trained adapters after the fact, without retraining, shows where their influence sits:

![Ablation heatmaps for MNLI-m (left) and CoLA (right). Each cell is the relative drop in validation accuracy from removing the adapters in a span of layers, with the first ablated layer on the vertical axis and the last on the horizontal. Green outlines mark the diagonal, where a single layer is removed.|860](../../../../assets/adapters-2019/ablation-heatmap.png)

Each cell is the span from its row index to its column index, so the green diagonal is one layer removed and the top-right corner is all of them. Two things stand out, and they pull in opposite directions. The diagonal stays pale, since the worst single layer costs about $2\%$, yet the top-right corner is at the extreme of the scale, dropping to the majority-class rate. Adaptation is distributed: no individual adapter carries it, and the whole set is still indispensable.

The asymmetry is the second reading. Spans confined to the lower layers barely register while any span reaching the upper layers darkens sharply, so adapters concentrate their influence on the higher layers. Nothing in the method asks for this, because every layer receives an identically sized adapter and the same gradient signal. It emerges from training, and it says the model discovers on its own the division of labour that [[freezing-layers-2019|Lee et al.]] impose by hand when they freeze the bottom of the stack: lower layers hold task-general features, higher layers build task-specific ones.

## How near is near-identity

The initialization scale is the one setting that can break training outright:

![Validation accuracy against the standard deviation of the adapter's initialization distribution, on MNLI-m and CoLA with BERT-base, swept from 1e-7 to 1e-1 on a log axis.|560](../../../../assets/adapters-2019/init-scale-study.png)

The requirement turns out to be one-sided, which is the useful thing to know. Both curves are flat across five orders of magnitude and then fall away past $10^{-2}$, CoLA by more than thirteen points. So there is no scale to tune, only a ceiling to stay under: any small enough value behaves identically, while a large one perturbs a working model at the first step and the run never recovers. The chosen $10^{-2}$ sits at the edge of the safe region rather than in the middle of it.

Extractive question answering behaves the same way. On SQuAD v1.1 size-$64$ adapters reach F$_1$ $90.4$ against $90.7$ for finetuning, and shrinking them to size $2$, a tenth of a percent of the model, still reaches $89.9$.

## Relation to LoRA

The drawback is structural rather than incidental. Adding a module means adding depth, so the two adapters per layer must run **sequentially** with everything else in the forward pass. The parameters are negligible but the serialization is not, and it shows up as latency in exactly the low-batch online serving that motivated the method.

[[low-rank-adaptation|LoRA]] is the direct answer, and it keeps the low-dimensional-update premise while dropping the module. Instead of inserting a bottleneck into the path, it writes the update as a low-rank change to a weight matrix that is already there, which can be **merged** into that matrix once training ends. The adapted model is then architecturally identical to the original, so inference costs nothing extra and the parameter efficiency is unchanged. What it gives up is the composability above, since merged updates cannot be stacked and swapped the way separate modules can.
