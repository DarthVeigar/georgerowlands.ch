---
title: Low-rank adaptation
type: concept
created: 2026-07-11
updated: 2026-07-30
tags: [transformer, training, optimization]
status: draft
sources: ["[[lora-2021]]", "src:d44d17cb61"]
---

# Low-rank adaptation

**Low-rank adaptation (LoRA)** adapts a large pretrained model to a downstream task by freezing its weights and learning a small **low-rank update** to each weight matrix, instead of retraining the whole model. Like [[adapter-tuning|adapters]] it belongs to the branch of [[parameter-efficient-finetuning|parameter-efficient finetuning]] that adds new parameters rather than retraining existing ones, but it adds them in a form that can be folded away again once training ends.

The motivation is deployment cost. Full [[transfer-learning|finetuning]] produces a separate copy of every parameter for each task, so a 175-billion-parameter model means one 175B checkpoint per task, expensive to store, to load, and to switch between. LoRA replaces each task's update with two thin matrices, cutting the per-task footprint by four orders of magnitude while matching finetuning quality.

## The low-rank update

Take a pretrained weight matrix $\mathbf{W}_0 \in \mathbb{R}^{d \times k}$, for example an [[multi-head-attention|attention projection]]. Finetuning would learn a full update $\Delta\mathbf{W} \in \mathbb{R}^{d \times k}$ and use $\mathbf{W}_0 + \Delta\mathbf{W}$. LoRA constrains that update to be **low rank**, factoring it through a narrow intermediate dimension:

$$
\Delta\mathbf{W} = \mathbf{B}\mathbf{A}, \qquad \mathbf{B} \in \mathbb{R}^{d \times r},\quad \mathbf{A} \in \mathbb{R}^{r \times k},\quad r \ll \min(d, k).
$$

Here $r$ is the **rank** of the adaptation, the single knob setting its capacity. During training $\mathbf{W}_0$ is frozen and receives no gradient, and only $\mathbf{A}$ and $\mathbf{B}$ are learned. The frozen path and the update path read the same input and their outputs are summed, so the modified layer computes

$$
\mathbf{h} = \mathbf{W}_0\mathbf{x} + \Delta\mathbf{W}\mathbf{x} = \mathbf{W}_0\mathbf{x} + \mathbf{B}\mathbf{A}\mathbf{x}.
$$

![The LoRA reparametrization. The frozen pretrained matrix on the left and the trainable pair on the right both consume the input x, and their outputs are added to give h. The trapezoids show the shapes: A projects d down to r, B projects r back up to d.|420](../../../../assets/lora-2021/reparametrization.png)

The two paths run in parallel, which is the structural difference from an adapter and the reason the whole method works out as it does. An adapter sits in series, so its output must be computed before the next layer can start. A parallel branch adds to a matrix product that was going to happen anyway.

The update is also **scaled** by $\tfrac{\alpha}{r}$ for a constant $\alpha$, which keeps its magnitude roughly stable as $r$ changes so the learning rate does not have to be retuned for every rank. In practice $\alpha$ is set to the first $r$ tried and then left alone.

The trainable count is $r(d + k)$ per adapted matrix, the sizes of $\mathbf{A}$ and $\mathbf{B}$ together, against $dk$ for a full update. For a square matrix that is $2dr$ against $d^2$, so the saving grows with the matrix.

### Why B starts at zero and A does not

$\mathbf{A}$ is initialized from a random Gaussian and $\mathbf{B}$ at exactly zero, so $\Delta\mathbf{W} = \mathbf{B}\mathbf{A} = \mathbf{0}$ and training begins at the pretrained model, departing from it gradually. That is the same near-identity start [[adapter-tuning|adapters]] buy with an internal skip connection, obtained here for free: the factorization already passes through zero.

Both factors cannot start at zero, though, and the reason is worth writing out. With $\mathbf{G} = \partial L / \partial(\Delta\mathbf{W})$, the chain rule gives

$$
\frac{\partial L}{\partial \mathbf{B}} = \mathbf{G}\mathbf{A}^\top,
\qquad
\frac{\partial L}{\partial \mathbf{A}} = \mathbf{B}^\top\mathbf{G}.
$$

Each factor's gradient is routed through the *other* one. Set both to zero and both gradients vanish identically, at every step and for every input, so the adaptation sits at a saddle and never leaves it. Exactly one factor must be nonzero, and the nonzero one is what breaks the symmetry.

Which one, then? The two options look like mirror images. Zeroing $\mathbf{B}$ leaves $\partial L/\partial\mathbf{A} = \mathbf{0}$ at the first step, so $\mathbf{B}$ moves first. Zeroing $\mathbf{A}$ leaves $\partial L/\partial\mathbf{B} = \mathbf{0}$, so $\mathbf{A}$ moves first. Nothing in the algebra prefers either. But the two matrices do not play the same role. $\mathbf{A}$ **reads**, projecting the input down to $r$ dimensions, while $\mathbf{B}$ **writes**, projecting back up into the output.

That asymmetry is what settles it, and it is not a cosmetic choice. [Hayou et al. (2024)](https://arxiv.org/abs/2406.08447) analyze both schemes and find that the standard one, random $\mathbf{A}$ with $\mathbf{B} = \mathbf{0}$, consistently performs better, because it tolerates a larger learning rate without destabilizing the model's output. Since a larger usable learning rate means more adaptation within a fixed budget of steps, the gap shows up as final quality rather than merely as speed.

The intuition is about which side is still random when learning starts. With $\mathbf{A}$ random the module already holds a reasonable sketch of the input, a random projection of the kind that roughly preserves geometry, and the only thing left to learn is how strongly to write each sketched coordinate out. That written magnitude starts at zero and grows under direct gradient control. Reverse the scheme and the *output* directions are the fixed random ones: as $\mathbf{A}$ grows it pushes signal through write directions that were never chosen with reference to the task, so the output magnitude climbs in directions nothing has vetted. That is the instability, and avoiding it forces a smaller learning rate.

:::example Parameter count on GPT-3 175B
Adapt only the query and value projections, each $d_{\text{model}} \times d_{\text{model}}$ with $d_{\text{model}} = 12{,}288$, across all $96$ layers, at rank $r = 4$.

Each adapted matrix costs $2 d_{\text{model}} r = 2 \times 12{,}288 \times 4 = 98{,}304$ parameters. With two matrices per layer over $96$ layers:

$$
2 \times 96 \times 98{,}304 \approx 1.9 \times 10^{7}.
$$

That is roughly $19$ million trainable parameters against the model's $175$ billion, about $0.01\%$. For contrast, the full update $\Delta\mathbf{W}$ for a *single* $12{,}288 \times 12{,}288$ matrix would hold $1.5 \times 10^{8}$ parameters, eight times the entire LoRA adaptation of the whole network.
:::

## What it costs to run

The construction is linear in $\Delta\mathbf{W}$, so once training ends the update can be **merged** into the weights. Compute $\mathbf{W} = \mathbf{W}_0 + \mathbf{B}\mathbf{A}$ once and the adapted model has exactly the shape and speed of the original. Switching tasks means subtracting one $\mathbf{B}\mathbf{A}$ and adding another, a cheap operation on weights already in memory.

That is the decisive advantage over the two earlier families. [[adapter-tuning|Adapter layers]] insert modules that must run **sequentially** with the rest of the forward pass, and [[prefix-tuning|prefix tuning]] spends part of the usable sequence length on virtual tokens. Neither cost disappears at deployment. The adapter cost is measurable:

![Inference latency in milliseconds for a single forward pass of GPT-2 medium, averaged over 100 trials, comparing finetuning or LoRA against two adapter variants at three combinations of batch size and sequence length.|760](../../../../assets/lora-2021/table-1-inference-latency.png)

Read the columns right to left. At batch size $32$ and sequence length $512$ the adapter overhead is a couple of percent and nobody would care. At batch size $1$ and a $128$-token sequence it is $20$ to $30\%$. The overhead is not proportional to the adapter's parameters, which are negligible, but to the serialization it forces: a small extra layer costs a kernel launch and a synchronization whatever its size, and that fixed cost only disappears when there is enough parallel work to hide it. Online single-request serving is precisely where there is not, and precisely the setting these methods were built for. The LoRA row is shared with finetuning because after merging the two models are identical.

LoRA is also a strict **generalization of finetuning**. Letting $r$ grow to the full rank of the weight matrices recovers the expressiveness of training every parameter, so the method interpolates between a tiny adaptation and full finetuning as its budget grows. Adapters converge to a shallow MLP instead, and prefix methods to a model with less usable context, so both approach a *weaker* model class as they are given more capacity.

Training gets cheaper for a separate reason, that the frozen parameters need no gradients and no optimizer state:

- **Memory.** Adam keeps its two moments only for the small matrices, cutting training VRAM on GPT-3 175B from $1.2$ TB to $350$ GB, roughly two thirds.
- **Checkpoint size and task-switching.** With $r = 4$ on the query and value projections the per-task checkpoint shrinks about $10{,}000\times$, from $350$ GB to $35$ MB. A hundred tasks is one backbone plus a hundred small files, and swapping between them happens in memory rather than by reloading a model.
- **Throughput.** Skipping the backward pass for the frozen majority also speeds training, about $25\%$ on GPT-3 175B against full finetuning.

One limitation is the flip side of merging. Once $\mathbf{B}\mathbf{A}$ is folded into $\mathbf{W}_0$ the weights are task-specific, so a single batch cannot mix inputs belonging to different tasks. Serving many tasks from one batch means keeping the updates unmerged and paying the branch's cost at inference, which is exactly the trade the merge existed to avoid.

## Matching full finetuning

On the encoder side, against finetuning, BitFit and two adapter variants at matched budgets:

![GLUE results for RoBERTa-base, RoBERTa-large and DeBERTa-XXL with different adaptation methods, giving trainable parameter counts and per-task scores with standard deviations.|900](../../../../assets/lora-2021/table-2-glue-nlu.png)

The rows to compare are the ones with equal budgets. At $0.8$M parameters on RoBERTa-large, LoRA averages $88.6$ against $86.4$ for the Houlsby adapter at the same size, and it takes $3.0$M parameters of adapter to get within two tenths of it. DeBERTa-XXL is the sharper result: $4.7$M trainable parameters match and slightly beat a $1500$M full finetune. Note also that LoRA's advantage over adapters is largest on the small datasets, RTE and MRPC, where variance across seeds is high.

Scaling to GPT-3 175B, where full finetuning is barely feasible at all:

![Performance of different adaptation methods on GPT-3 175B, giving trainable parameter counts and scores on WikiSQL, MultiNLI-matched and SAMSum.|760](../../../../assets/lora-2021/table-4-gpt3.png)

LoRA at $4.7$M parameters beats the $175{,}256$M full finetune on two of the three tasks, at $0.0027\%$ of its trainable count. Beating finetuning rather than merely matching it is the part worth pausing on, and the likely reason is the same one that helps adapters on small data: constraining the update regularizes it.

The comparison against the other efficient methods is more interesting than the one against finetuning, because it exposes a failure mode that a single operating point would hide:

![GPT-3 175B validation accuracy against the log of the number of trainable parameters, on WikiSQL and MultiNLI-matched, for finetuning, prefix-embedding tuning, prefix-layer tuning, adapters and LoRA.|860](../../../../assets/lora-2021/scaling-vs-baselines.png)

The two prefix curves turn over: past a few million parameters they get *worse* with more capacity, and on WikiSQL prefix-embedding tuning falls from $0.63$ to $0.56$. That is not overfitting in the usual sense but a property of the mechanism, since the way prefix methods buy capacity is by spending more of the input sequence on virtual tokens, and eventually the tokens they displace matter more than the capacity they add. LoRA has no such ceiling and stays flat across three orders of magnitude, which is why the method's headline number is robust rather than a tuned operating point.

## Which matrices, and at what rank

LoRA can wrap any dense layer, but the paper adapts the self-attention projections $\mathbf{W}_Q, \mathbf{W}_K, \mathbf{W}_V, \mathbf{W}_O$ (written lowercase in the tables below) and leaves the MLP blocks frozen. Given a fixed budget, that leaves a choice between adapting few matrices at high rank or many at low rank:

![Validation accuracy on WikiSQL and MultiNLI for seven choices of which attention matrices to adapt, all held to a budget of 18M trainable parameters by lowering the rank as more matrices are included.|820](../../../../assets/lora-2021/table-5-weight-types.png)

Since the budget is fixed, the rank falls from $r = 8$ for a single matrix to $r = 2$ for all four, and coverage is bought with resolution. Coverage wins: all four at rank $2$ beats $\mathbf{W}_Q$ alone at rank $8$ by more than three points on WikiSQL, and even $\mathbf{W}_Q$ with $\mathbf{W}_V$ at rank $4$ is already at the top.

Fixing the set of matrices and varying the rank instead gives the more surprising result:

![Validation accuracy on WikiSQL and MultiNLI for ranks 1, 2, 4, 8 and 64, under three choices of which attention matrices to adapt.|760](../../../../assets/lora-2021/table-6-rank.png)

For $\mathbf{W}_Q$ and $\mathbf{W}_V$ together, $r = 1$ is already enough, landing inside the $\pm 0.5\%$ noise band of $r = 64$. A rank-one update to two matrices per layer competes with a rank-$64$ one in a model whose $d_{\text{model}}$ is $12{,}288$. Only the $\mathbf{W}_Q$-alone row wants a larger rank, and it never catches the others, which is the previous table's message arriving from the other direction.

## Why so little capacity is enough

The result above is the **intrinsic-rank hypothesis** made concrete: the change a model needs in order to specialize lives in a very low-dimensional subspace, even though the weights themselves are full rank. It follows earlier findings that overparametrized models have a low *intrinsic dimension* and train efficiently when confined to a small random subspace, applied here to the weight update rather than the weights.

If that is right, the extra directions a larger rank supplies should be mostly noise. Comparing the subspaces learned at two very different ranks tests it directly:

![Subspace similarity between the column vectors of A at r=8 and at r=64, for both delta-Wq and delta-Wv. The right two panels zoom into the lower-left corner of the left two.|860](../../../../assets/lora-2021/subspace-similarity-r8-r64.png)

Cell $(i, j)$ measures the overlap between the $i$-th direction of the rank-$8$ solution and the $j$-th of the rank-$64$ one, so the informative structure is the top row and left column. Both are bright, meaning the leading directions of each solution are present in the other: the rank-$64$ run rediscovers the rank-$8$ subspace and then adds $56$ directions on top.

Everything away from that first row and column is dark, so those added directions correspond to nothing the smaller run found, which is not what two independently useful subspaces would look like. The authors read them as noise accumulated during training, and a companion experiment agrees, since two $r = 64$ runs differing only in random seed also match on the top directions and diverge below them.

A second question is how the learned update relates to the weights it corrects. Projecting $\mathbf{W}_Q$ onto the top singular directions of $\Delta\mathbf{W}_Q$ and comparing against projections onto $\mathbf{W}_Q$'s own top directions and onto a random subspace:

![Frobenius norm of W_q projected onto the top-r singular directions of delta-W_q, of W_q itself, and of a random matrix, at r=4 and r=64, with the Frobenius norms of W_q and delta-W_q given below.|760](../../../../assets/lora-2021/table-7-amplification.png)

Each of the three columns at $r = 4$ rules out a different hypothesis. Against a random subspace, which scores $0.02$, the update's $0.32$ says $\Delta\mathbf{W}$ is not pointing somewhere arbitrary but lines up with directions already in $\mathbf{W}$. Against $\mathbf{W}$'s own leading directions, which score $21.67$, that same $0.32$ says it is not simply repeating what $\mathbf{W}$ already emphasizes. What is left is the interesting case: it selects directions that are present but quiet.

The magnitude then says how loudly. The update carries $\lVert\Delta\mathbf{W}_Q\rVert_F = 6.91$ where $\mathbf{W}$ contributes only $0.32$ in the same subspace, an amplification of about $21.5$. So adaptation is less a matter of learning new features than of turning up features the pretrained model already had and had left quiet, because the general pretraining objective gave it no reason to emphasize them. That reframes what a low rank means: $r$ is small not because a task needs little change, but because it needs a few existing directions turned up loudly.
