---
title: Parameter-efficient finetuning
type: concept
created: 2026-07-11
updated: 2026-07-30
tags: [transformer, training, optimization]
status: draft
sources: ["[[bitfit-2021]]", "[[diff-pruning-2020]]", "[[freezing-layers-2019]]", "[[adapters-2019]]", "src:d44d17cb61", "src:8c9686b240"]
---

# Parameter-efficient finetuning

**Parameter-efficient finetuning (PEFT)** is a family of methods that adapt a large pretrained model to a downstream task while updating far fewer parameters than full [[transfer-learning|finetuning]], which retrains every weight and so produces a complete new copy of the model for each task.

## Why not just finetune everything

Full finetuning is the strong baseline, but at the scale of modern language models it runs into several problems that PEFT is designed to address:

- **Storage and serving.** Each task needs its own full copy of the weights. Serving $N$ tasks means storing $N$ models, which is infeasible for a 175-billion-parameter model and hopeless if the goal is one model per user (personalization).
- **Training memory.** Backpropagation holds a gradient for every trainable weight, and the optimizer keeps its own state on top of that (Adam stores two moments per parameter). The memory a training run needs is therefore a multiple of the model's own size, before activations. A model that fits on a device for inference may not fit for full finetuning at all. That overhead scales with the number of *trainable* parameters, so cutting their count is what brings the job back inside a hardware budget.
- **Catastrophic forgetting.** Updating all weights on a small task can overwrite what pretraining taught the model, degrading it on everything else.
- **Overfitting on small data.** With few labeled examples, tuning hundreds of millions of parameters can overfit. Limiting how much of the model is free to move can act as a regularizer.

The goal is to adapt the model *just a little* while retaining most of the original, and to make multi-task adaptation space-efficient by sharing one pretrained model across tasks.

## Where the line with transfer learning falls

A pretrained encoder produces representations, not task predictions, so adaptation to a classification task always starts by attaching a **task head**: a linear layer over the pooled representation of the input, giving one score per class. Every method below trains that head, so it is not what distinguishes them, and the parameter counts quoted later refer to what is trained *inside* the pretrained model.

Training the head and nothing else is the degenerate case, and it is fairly called transfer learning rather than finetuning. Nothing inside the pretrained model changes, only the readout of its final representation. [[transfer-learning]] names this **frozen feature extraction** and places it at one end of a spectrum whose other end is full finetuning, with PEFT in between. The boundary is not sharp, and the useful way to read it is by how much of the model is allowed to move rather than by which label a method carries. What does change across that spectrum is a capability: a head can only reweight features the model already computes, while every method below alters what it computes. Both tables in the next section include the head-only row, and it is the worst row in each.

That distinction also settles a natural confusion about adapters. An [[adapter-tuning|adapter]] is not a task head placed somewhere else. A head sits once at the output and consumes the final representation, whereas adapters sit inside every layer and alter the representation as it is built, which is exactly what frozen feature extraction gives up.

## Training a subset of existing parameters

The simplest idea is to pick part of the network by hand and tune only that, leaving the rest fixed. There are two natural ways to cut, and they are perpendicular to each other:

- **By depth.** Keep the last few layers trainable and freeze everything before them. This is the older idea, familiar from vision, where finetuning the final convolutional blocks of a pretrained backbone has long been standard.
- **By component.** Keep one kind of parameter trainable at every depth, such as every bias vector, or every normalization parameter, or only the feed-forward sublayers. Nothing restricts the choice to a contiguous block of the network.

Both are covered below. The second is the less obvious one and turns out to be far more parameter-efficient.

### Top layers

**Top-layer finetuning** freezes the input embeddings and the first $N$ layers of the stack, then trains everything above them. The unit being counted matters: for an encoder like [[bert|BERT]] a "layer" here is a whole [[transformer]] block, attention and feed-forward sublayers together, not one linear map inside it. BERT-base has 12 such blocks and BERT-large has 24. The task head sits outside the stack and is trained in every configuration, including the one where all 12 blocks are frozen.

[[freezing-layers-2019|Lee et al. (2019)]] swept $N$ and reported three operating points for BERT-base on the GLUE development sets:

![Three operating points for BERT-base on GLUE, labelled by the block index frozen up to: 0th is full finetuning, 9th leaves the top three blocks trainable, and 12th freezes the whole stack.|820](../../../../assets/freezing-layers-2019/table-3-bert-base.png)

"Frozen up to" counts blocks from the bottom, so the $0^\text{th}$ row is ordinary full finetuning, the $9^\text{th}$ leaves the top three blocks trainable, and the $12^\text{th}$ freezes the entire stack and trains only the head. Each task carries its own metric, so the columns are not comparable across.

Three blocks of twelve hold most tasks within $10\%$ of full finetuning, and the pattern repeats at scale: 6 of BERT-large's 24 blocks, 7 of RoBERTa-large's. CoLA is the outlier the paper excludes when computing that threshold, losing eleven points where the others lose one or two. The bottom row is frozen feature extraction, and it collapses on the harder tasks, MNLI worst of all.

Sweeping $N$ continuously shows where the value sits:

![Relative quality against the number of frozen initial blocks, for BERT and RoBERTa base models on CoLA, SST-2, MRPC and STS-B. The axis runs from every block frozen at the left to six frozen at the right, and zero is each model's own full-finetuning score.|680](../../../../assets/freezing-layers-2019/frozen-layers-base.png)

Read the axis carefully, since it counts what is **frozen**: the left end is every block frozen (the head-only row above) and the right end is six frozen, so the model becomes *more* trainable moving right. Full finetuning is not a point on the curve, it is the dashed line at zero that every curve approaches from below. The steep climb between the first two ticks is therefore the effect of unfreezing a single block, and the long flat stretch after it means the blocks below contribute almost nothing. That is the whole finding: the gain is concentrated at the top and saturates quickly.

What this buys is training memory, not a small per-task footprint. Transformer blocks are uniform in size, so a quarter of the blocks is a quarter of the non-embedding parameters, and each task still ships a large delta. [[adapters-2019|Houlsby et al. (2019)]] measured the far end of that trade on MNLI with BERT-base: tuning only the top block costs about 9M parameters and reaches $77.8\%$ against $84.4\%$ for full finetuning, while adapters reach $83.7\%$ from 2M. Top-layer finetuning is the natural first thing to try rather than the efficient thing to do.

### Choosing by component instead

Cutting by depth is not the only option. The same paper that measured top-layer tuning also tried training **only the layer-normalization parameters**, every $\boldsymbol{\gamma}$ and $\boldsymbol{\beta}$ in the network and nothing else, which is 40k parameters in BERT-base. That fails, costing roughly 3.5 points on CoLA and 4 on MNLI, but it establishes the shape of the idea: a slice can run through every block rather than sit on top of them. The same question can be asked of any component, such as training only the feed-forward sublayers, or only the attention projections.

The version that works is the one that picks the biases.

### BitFit

**BitFit** ([[bitfit-2021|Ben-Zaken et al., 2021]]) trains every **bias vector** in the network and freezes every weight matrix. Writing out one BERT-style encoder block over an input $\mathbf{X}$, with $\mathrm{LN}$ for [[layer-normalization]] and every additive term shown:

$$
\begin{aligned}
\mathbf{Q} &= \mathbf{X}\mathbf{W}_Q + \mathbf{b}_Q, \qquad
\mathbf{K} = \mathbf{X}\mathbf{W}_K + \mathbf{b}_K, \qquad
\mathbf{V} = \mathbf{X}\mathbf{W}_V + \mathbf{b}_V, \\[2pt]
\mathbf{A} &= \mathrm{Attention}(\mathbf{Q}, \mathbf{K}, \mathbf{V})\,\mathbf{W}^O + \mathbf{b}_O, \\[2pt]
\mathbf{H} &= \mathrm{LN}(\mathbf{X} + \mathbf{A}) = \boldsymbol{\gamma}_1 \odot \widehat{(\mathbf{X} + \mathbf{A})} + \boldsymbol{\beta}_1, \\[2pt]
\mathbf{F} &= \mathrm{GELU}(\mathbf{H}\mathbf{W}_1 + \mathbf{b}_1)\,\mathbf{W}_2 + \mathbf{b}_2, \\[2pt]
\mathbf{Y} &= \mathrm{LN}(\mathbf{H} + \mathbf{F}) = \boldsymbol{\gamma}_2 \odot \widehat{(\mathbf{H} + \mathbf{F})} + \boldsymbol{\beta}_2,
\end{aligned}
$$

where $\widehat{\;\cdot\;}$ is the standardization step of layer normalization and $\odot$ the elementwise product. Eight vectors per block are trained, the four attention biases $\mathbf{b}_Q, \mathbf{b}_K, \mathbf{b}_V, \mathbf{b}_O$, the two feed-forward biases $\mathbf{b}_1, \mathbf{b}_2$, and the two normalization shifts $\boldsymbol{\beta}_1, \boldsymbol{\beta}_2$. Everything else stays at its pretrained value: the six matrices, which hold essentially all the parameters, and the two normalization scales $\boldsymbol{\gamma}_1, \boldsymbol{\gamma}_2$. Each bias is one vector of width $d_{\text{model}}$ against a matrix of $d_{\text{model}}^2$ entries, which is why the whole set comes to $0.09\%$ of BERT-base and $0.08\%$ of BERT-large.

Two of the eight move far more than the rest during finetuning: $\mathbf{b}_Q$, and $\mathbf{b}_1$, the bias of the wide expansion into the feed-forward sublayer ($768 \to 3072$ in BERT-base). The paper writes these $\mathbf{b}_q$ and $\mathbf{b}_{m_2}$. Training that pair alone is the $0.04\%$ row below, and $\mathbf{b}_K$ turns out not to move at all.

The paper's ablation on BERT-base, where the rightmost column is the GLUE average and the rows are what stays trainable:

![BitFit ablation on BERT-base: full finetuning, all biases, three progressively smaller bias subsets, a fully frozen model, and two random subsets matched in size to BitFit.|900](../../../../assets/bitfit-2021/table-3-bias-subsets.png)

Three things fall out of it. Training all biases matches full finetuning ($82.4$ against $82.3$), and the ladder down through $0.04\%$ and $0.03\%$ degrades gracefully rather than falling off a cliff. Neither of the two mobile biases works alone, since $\mathbf{b}_{m_2}$ by itself gives $80.0$ and $\mathbf{b}_q$ by itself $76.6$, so both kinds of adjustment are doing something. And the two `rand` rows are the control that makes the result meaningful: sampling the same *number* of parameters from anywhere in the model, either uniformly or as whole rows and columns, costs three to four points. The biases are not merely a small subset, they are a particularly effective one.

The catch is the data regime. Trained on growing subsets of SQuAD, BitFit leads full finetuning while examples are scarce, and the ordering reverses once there is enough data for the extra capacity to pay off:

![Exact match on the SQuAD validation set, plotted against the number of training examples on a nonlinear axis from 500 to 15,000. BitFit leads clearly below about 5,000 examples, the two meet near 7,000, and full finetuning pulls ahead after that.|560](../../../../assets/bitfit-2021/squad-exact-match.png)

The horizontal axis is the size of the training subset, from 500 examples to 15,000, and the vertical axis is exact-match score. At 500 examples BitFit leads by seven points. The curves cross at roughly 7,000, and by 15,000 full finetuning is six points ahead.

The two cuts are independent, because the bias vectors and the top blocks are disjoint sets of parameters, so they compose: a run can train every bias term together with the final few blocks. Any hand-chosen subset is a method in this family, so the real question is how small a subset still suffices.

## Learning which parameters to update

Rather than fixing the subset by hand, **diff pruning** ([[diff-pruning-2020|Guo et al., 2020]]) learns it. Task $\tau$'s parameters are the frozen pretrained ones plus a **sparse** update, the diff vector:

$$
\boldsymbol{\theta}_\tau = \boldsymbol{\theta} + \boldsymbol{\delta}_\tau, \qquad \boldsymbol{\delta}_\tau \text{ sparse.}
$$

Only the nonzero entries and their positions are stored per task, so the pretrained model's cost is amortized across every task that reuses it.

The difficulty is that what you want to penalize, the *number* of nonzero entries $\lVert\boldsymbol{\delta}_\tau\rVert_0$, is not differentiable. An $L_1$ penalty is differentiable but shrinks values rather than counting them, and shrinking leaves a dense vector of small numbers, which stores no better than a dense vector of large ones. Diff pruning instead factors the update into a gate times a weight, $\boldsymbol{\delta}_\tau = \mathbf{z}_\tau \odot \mathbf{w}_\tau$, and relaxes the binary gate into a continuous distribution that is stretched beyond $[0,1]$ and then clamped back into it. The clamping is what produces exact zeros rather than merely small values, and it makes the expected $L_0$-norm available in closed form, so gates and weights train together by gradient descent.

Two stages follow training and are easy to overlook. The learned penalty gives a high sparsity rate but not a chosen one, so magnitude pruning on the diff vector projects onto an exact budget, and the surviving entries are then retrained with the mask held fixed. That last step is load-bearing: skipping it costs three and a half GLUE points.

On the GLUE test server with BERT-large, against full finetuning and the baselines:

![GLUE test results with BERT-large. The upper block is adapters at two bottleneck sizes; the lower block is full finetuning, last-layer finetuning, non-adaptive diff pruning, and the two diff pruning variants, with columns for total parameters across all tasks and new parameters per task.|900](../../../../assets/diff-pruning-2020/table-1-glue-results.png)

Structured diff pruning ties full finetuning on the average, $80.6$ against $80.6$, on $0.5\%$ of the parameters per task. The two leftmost columns are where the method pays off: serving every GLUE task costs $1.05\times$ one model rather than $9.00\times$. The **last layer** row is the depth-based subset from earlier in this page, and at a *larger* budget of $3.8\%$ it reaches only $68.2$, which is the same verdict on top-layer tuning that [[freezing-layers-2019|Lee et al.]] arrive at from the other direction.

Sweeping the budget shows how the tie holds up as it tightens. The figure below reports the GLUE *validation* average, where full finetuning scores $85.0$, so read that as the ceiling the curves are chasing rather than comparing it to the test numbers above:

![GLUE validation average against diff vector sparsity, at target budgets of 0.1%, 0.25%, 0.5% and 1.0%. Structured diff pruning leads at every budget, plain diff pruning sits just below it, and non-adaptive diff pruning trails and falls away sharply at the tightest budgets.|540](../../../../assets/diff-pruning-2020/sparsity-vs-performance.png)

Structured diff pruning reaches $84.8$ at $0.5\%$ and $85.1$ at $1.0\%$, so it draws level with full finetuning, and slightly past it, on a hundredth of the parameters. The comparison that carries the argument, though, is the bottom curve. **Non-adaptive** diff pruning is ordinary finetuning, magnitude-pruned to the same budget, with no gates ever learned. It trails the other two everywhere and collapses as the budget tightens, from about a point behind at $1.0\%$ to nearly eight at $0.1\%$. So the gain comes from *learning* the subset, not from sparsity alone, and it matters most exactly where parameter efficiency is worth having. The grouped variant leads throughout, which is why it is the one quoted above.

The costs are at training time. Optimizing the gates and weights on top of the model needs more memory than ordinary finetuning, and each step runs $1.5\times$ to $2\times$ slower. The authors note that activations dominate GPU memory at BERT scale so it did not hinder them, while flagging it as a problem at larger scale, which is the pressure that later made a low-rank update more attractive than a dense mask.

## Adding new trainable parameters

Both approaches above reuse parameters the model already has. The other main line of work leaves every pretrained weight fixed and introduces new ones instead, and each of these methods has its own page:

- [[adapter-tuning|Adapters]] insert a small bottleneck module after each sublayer and train only those modules.
- [[prefix-tuning|Prefix tuning]] prepends trainable "virtual token" activations to the sequence at every layer and trains only the prefix.
- [[low-rank-adaptation|LoRA]] leaves the architecture unchanged and expresses each weight's update as a low-rank product $\mathbf{B}\mathbf{A}$, which can be merged back into the weights so inference is unchanged.

These reach full-finetuning quality on a smaller trainable footprint than a hand-chosen subset does, and they differ mainly in what they cost at inference. LoRA became the common default because the merge leaves the forward pass exactly as it was.
