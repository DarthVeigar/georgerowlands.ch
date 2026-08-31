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

- **Storage and serving.** Each task needs its own full copy of the weights. Serving $N$ tasks means storing $N$ models, which is infeasible for a models with billions of parameters, and hopeless if the goal is one model per user such as for personalization.
- **Training memory.** Backpropagation holds a gradient for every trainable weight, and the optimizer keeps its own state on top of that (for example, Adam stores two moments per parameter in full floating-point precision). The memory a training run needs is therefore a multiple of the model's own size. Therefore, a model that fits on a device for inference may not fit for full finetuning at all. That overhead scales with the number of *trainable* parameters, so cutting their count is what brings the job back inside a hardware budget.
- **Catastrophic forgetting.** Updating all weights on a small task can overwrite what pretraining taught the model, degrading it on everything else.
- **Overfitting on small data.** With few labeled examples, tuning hundreds of millions of parameters can overfit. Limiting how much of the model is free to move can act as a regularizer during training.

So the goal is to adapt the model just a little while retaining most of the original, and to make multi-task adaptation space-efficient by sharing one pretrained model across tasks.

## Where the line with transfer learning falls

A pretrained encoder produces representations, not task predictions, so adaptation to a classification task always starts by attaching a **task head** such as a linear layer over the learned representation of the input, giving one score per class.

Training the head and nothing else is the degenerate case, and it is fairly called transfer learning rather than finetuning. Nothing inside the pretrained model changes, only the readout of its final representation. [[transfer-learning]] names this **frozen feature extraction** and places it at one end of a spectrum whose other end is full finetuning, with PEFT in between. The boundary is not sharp, and the useful way to read it is by how much of the model is allowed to move rather than by which label a method carries. What does change across that spectrum is a capability: a head can only reweight features the model already computes, while fine-tuning alters what it computes.

That distinction also settles a natural confusion about adapters. An [[adapter-tuning|adapter]] is not a task head placed somewhere else. A head sits once at the output and consumes the final representation, whereas adapters sit inside the model, between or along the layers and alter the representation as it is built, which is exactly what frozen feature extraction gives up.

## Training a subset of existing parameters

The simplest idea is to pick part of the network by hand and tune only that, leaving the rest fixed. There are two natural ways to cut, and they are perpendicular to each other and can therefore be combined:

- **By depth.** Keep the last few layers trainable and freeze everything before them. This is the older idea, familiar from vision, where finetuning the final convolutional blocks of a pretrained backbone has long been standard.
- **By component.** Keep one kind of parameter trainable at every depth, such as every bias vector, or every normalization parameter, or only the feed-forward sublayers. Nothing restricts the choice to a contiguous block of the network.

### Top layers

**Top-layer finetuning** freezes the input embeddings and the first $N$ layers of the stack, then trains everything above them. The unit being counted matters: for an encoder like [[bert|BERT]] a "layer" here is a whole [[transformer]] block, attention and feed-forward sublayers together, not one linear map inside it. BERT-base has 12 such blocks and BERT-large has 24. The task head sits outside the stack and is trained in every configuration, including the one where all 12 blocks are frozen.

[[freezing-layers-2019|Lee et al. (2019)]] swept $N$ and reported three operating points for BERT-base on the GLUE development sets:

!["Frozen up to" counts blocks from the bottom, so the $0^\text{th}$ row is ordinary full finetuning, the $9^\text{th}$ leaves the top three blocks trainable, and the $12^\text{th}$ freezes the entire stack and trains only the head. |820](../../../../assets/freezing-layers-2019/table-3-bert-base.png)

![Relative quality against the number of frozen initial blocks, for BERT and RoBERTa base models on CoLA, SST-2, MRPC and STS-B, with zero on the vertical axis marking each model's own full-finetuning score.|680](../../../../assets/freezing-layers-2019/frozen-layers-base.png)

Read the axis carefully, since it counts what is **frozen**: the left end is every block frozen (the head-only row above) and the right end is six frozen, so the model becomes *more* trainable moving right. Full finetuning is not a point on the curve, it is the dashed line at zero that every curve approaches from below. The steep climb between the first two ticks is therefore the effect of unfreezing a single block, and the long flat stretch after it means the blocks below contribute almost nothing, so the top block matters far more than the rest.

### Choosing by component instead

Cutting by depth is not the only option. A slice can run through every block rather than sit on top of them so the same question can be asked of any component, such as training only the feed-forward sublayers, the attention projections or the layer-normalization parameters.

**BitFit** ([[bitfit-2021|Ben-Zaken et al., 2021]]) trains every **bias vector** in the network and freezes every weight matrix. Writing out one BERT-style encoder block over an input $\mathbf{X}$, with $\mathrm{LN}$ for [[layer-normalization]] and every additive term shows:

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

TODO: I dont like this notation for the standardization step, match it to notes/machine-learning/large-language-models/transformers/layer-normalization

where $\widehat{\;\cdot\;}$ is the standardization step of layer normalization and $\odot$ the elementwise product. Eight vectors per block are trained, the four attention biases $\mathbf{b}_Q, \mathbf{b}_K, \mathbf{b}_V, \mathbf{b}_O$, the two feed-forward biases $\mathbf{b}_1, \mathbf{b}_2$, and the two normalization shifts $\boldsymbol{\beta}_1, \boldsymbol{\beta}_2$. The six matrices, which hold essentially all the parameters, and the two normalization scales $\boldsymbol{\gamma}_1, \boldsymbol{\gamma}_2$ stay the same. Each bias is one vector of width $d_{\text{model}}$ against a matrix of $d_{\text{model}}^2$ entries, which is why the whole set comes to about $0.09\%$ of BERT-base.

Two of the eight move far more than the rest during finetuning: $\mathbf{b}_Q$, and $\mathbf{b}_1$, the bias of the wide expansion into the feed-forward sublayer ($768 \to 3072$ in BERT-base). The paper writes these $\mathbf{b}_q$ and $\mathbf{b}_{m_2}$. Training that pair alone is the $0.04\%$ row below. $\mathbf{b}_K$ is found to not move at all.

The paper's ablation on BERT-base, where the rightmost column is the GLUE average and the rows are what stays trainable:

![BitFit ablation on BERT-base: full finetuning, all biases, three progressively smaller bias subsets, a fully frozen model, and two random subsets matched in size to BitFit.|900](../../../../assets/bitfit-2021/table-3-bias-subsets.png)

It turns out that training all biases almost matches full finetuning and the ladder down degrades gracefully rather than falling off a cliff. The two `rand` rows are the control that makes the result meaningful: sampling the same *number* of parameters from anywhere in the model, either uniformly or as whole rows and columns, costs three to four points. The biases are not merely a small subset, they are a particularly effective one.

The catch is the data regime. Trained on growing subsets of SQuAD, BitFit leads full finetuning while examples are scarce, and the ordering reverses once there is enough data for the extra capacity to pay off:

![Exact match on the SQuAD validation set, plotted against the number of training examples on a nonlinear axis from 500 to 15,000. BitFit leads clearly below about 5,000 examples, the two meet near 7,000, and full finetuning pulls ahead after that.|560](../../../../assets/bitfit-2021/squad-exact-match.png)

## Learning which parameters to update

Rather than fixing the subset by hand, **diff pruning** ([[diff-pruning-2020|Guo et al., 2020]]) learns it. Task $\tau$'s parameters are the frozen pretrained ones plus a **sparse** update, the **diff vector** $\boldsymbol{\delta}_\tau \in \mathbb{R}^d$:

$$
\boldsymbol{\theta}_\tau = \boldsymbol{\theta} + \boldsymbol{\delta}_\tau, \qquad \lVert\boldsymbol{\delta}_\tau\rVert_0 \ll d .
$$

Here $\lVert\cdot\rVert_0$ counts nonzero entries, $\lVert\boldsymbol{\delta}_\tau\rVert_0 = \sum_i \mathbb{1}\{\delta_{\tau,i} \ne 0\}$, so the condition says almost all $d$ parameters keep their pretrained value exactly. It is written like an [[inner-product|$L_p$ norm]] but is not one: doubling a vector doubles its $L_1$ and $L_2$ norms and leaves its nonzero count untouched, so absolute scalability fails and $L_0$ is only a pseudo-norm. The name survives because it is the $p \to 0$ limit of $\sum_i |\delta_i|^p$, where every nonzero term tends to $1$ and every zero term stays $0$.

The reparameterization on its own changes nothing, since $\boldsymbol{\delta}_\tau$ is free to be any vector at all and finetuning it is finetuning the model. What it buys is a place to put a constraint. If most entries of $\boldsymbol{\delta}_\tau$ can be forced to exactly zero, then a new task costs only its nonzero values and their positions, and the pretrained $\boldsymbol{\theta}$ is stored once and shared by everything.

Note what this does *not* buy. The sparsity is a **storage** property, not a speedup: $\boldsymbol{\theta} + \boldsymbol{\delta}_\tau$ is summed once when a task is loaded, and the model then runs as an ordinary dense BERT, so inference costs exactly what full finetuning costs. Training is where the method actually loses ground, in both directions at once. Carrying gate logits and weights alongside the model needs more memory than ordinary finetuning, and drawing and clamping a gate for every parameter on every step makes each step $1.5\times$ to $2\times$ slower.

### Why the obvious version fails

The natural first attempt is to finetune the whole model as usual, form $\boldsymbol{\delta}_\tau = \boldsymbol{\theta}_\tau - \boldsymbol{\theta}$, then keep only its largest entries by magnitude. That recipe is a real method, and the paper runs it as the **non-adaptive** baseline.

However, this doesn't work well. The reason is that a finetuning run that knows nothing about a coming budget has no reason to concentrate its update, so it makes a small change to nearly every one of the 340 million weights, and the solution it finds is spread across all of them. Ranking that update by magnitude afterwards asks the wrong question: an entry's size says how far the weight drifted, not how much the answer depends on it as the effect adds up across the network.

So the selection has to happen *during* training, while the weights that survive can still adapt to the ones that do not.

### Gating the update

The quantity to penalize during training is $\lVert\boldsymbol{\delta}_\tau\rVert_0$ itself, and it resists optimization: a count of nonzeros is a sum of step functions, flat everywhere and undefined at the jumps, so there is no gradient to descend. Substituting the $L_1$ norm is the standard workaround, but it is the wrong tool here. It shrinks entries toward zero rather than counting them, and a dense vector of very small numbers stores no better than a dense vector of large ones. What is needed is not smaller values but *fewer* of them.

So diff pruning splits the update into a **gate** times a **weight**,

$$
\boldsymbol{\delta}_\tau = \mathbf{z}_\tau \odot \mathbf{w}_\tau, \qquad \mathbf{z}_\tau \in \{0,1\}^d,\ \ \mathbf{w}_\tau \in \mathbb{R}^d,
$$

so $\mathbf{w}_\tau$ decides *how far* each parameter moves and $\mathbf{z}_\tau$ decides *whether* it moves at all. Selecting a subset is now literally a variable in the model, and the count to be penalized is just $\sum_i z_{\tau,i}$.

Nothing is solved yet, though, because gradient descent can only turn **continuous dials** and a gate is a yes-or-no switch. Nudging a switch does nothing until it flips, at which point it changes everything, so there is no slope to follow. Three moves get around this, each fixing a problem the one before it leaves behind.

**Store the probability, not the decision.** Rather than keeping the switch itself, keep a real number $\alpha_{\tau,i}$ saying how *likely* entry $i$ is to open, with the gate opening with probability $\sigma(\alpha_{\tau,i})$. A probability is a continuous dial even when every outcome is discrete: raising $\alpha_{\tau,i}$ a little makes opening a little more likely. The penalty follows immediately, because the expected number of open gates,

$$
\mathbb{E}\big[\lVert\boldsymbol{\delta}_\tau\rVert_0\big] = \sum_i \mathbb{P}(z_{\tau,i} \ne 0),
$$

is a smooth function of $\boldsymbol{\alpha}_\tau$ that can be differentiated and minimized.

**Move the randomness out of the gradient's path.** The penalty is now differentiable, but the *task loss* is not, and it is the one that decides which parameters are worth keeping. The loss never sees $\boldsymbol{\alpha}_\tau$, it only sees the gate that got sampled, and "flip a coin biased by $\alpha$" has no derivative with respect to $\alpha$. The fix is to draw plain noise $\mathbf{u} \sim U(\mathbf{0}, \mathbf{1})$ that does not depend on $\boldsymbol{\alpha}_\tau$ at all, and then build the gate as ordinary arithmetic on $\mathbf{u}$ and $\boldsymbol{\alpha}_\tau$. The randomness is still there, but it now enters as an input rather than as an operation, so backpropagation walks straight through to $\boldsymbol{\alpha}_\tau$. This is the **reparameterized gradient** of [[variational-inference]], used here on a gate rather than on a latent variable.

**Clamp, so that "closed" means zero.** The natural way to combine noise and logit is a sigmoid, which returns a value strictly inside $(0,1)$ and therefore never actually closes a gate. A gate stuck at $0.001$ still yields a nonzero $\delta_{\tau,i}$, and a tiny nonzero number costs exactly as much storage as a large one. So stretch the sigmoid's output past both ends of $[0,1]$ and clip the overhang flat. A whole band of noise draws then lands on exactly zero.

Those three moves give the **stretched hard-concrete gate**, with constants $l < 0$ and $r > 1$:

$$
\begin{aligned}
\mathbf{s}_\tau &= \sigma\big(\log\mathbf{u} - \log(1 - \mathbf{u}) + \boldsymbol{\alpha}_\tau\big), \\[2pt]
\bar{\mathbf{s}}_\tau &= \mathbf{s}_\tau (r - l) + l, \\[2pt]
\mathbf{z}_\tau &= \min(\mathbf{1}, \max(\mathbf{0}, \bar{\mathbf{s}}_\tau)).
\end{aligned}
$$

first we have a noisy sigmoid: $\log\mathbf{u} - \log(1-\mathbf{u})$ spreads a uniform draw across the whole real line, and $\boldsymbol{\alpha}_\tau$ shifts it before the squash, so at $\alpha_{\tau,i} = 0$ the output is uniform, a large $\alpha_{\tau,i}$ drives $s_{\tau,i}$ toward $1$ and a negative one drives it toward $0$. The second stretches $(0,1)$ out to $(l,r)$ so it hangs off both ends. The third part is clipping, which is not a rounding step applied afterwards, it is part of the function being differentiated, and it maps an entire interval of $s$ onto the single value $0$. So a gate is nearly always genuinely shut or genuinely open, and $\alpha_{\tau,i}$ is the dial that slides mass between those two outcomes.

:::example The paper's constants
With $l = -1.5$ and $r = 1.5$ the stretch is $\bar{s} = 3s - 1.5$, so the clamp bites at $s \le \tfrac{1}{2}$ and $s \ge \tfrac{5}{6}$, the thresholds marked on the figure. Since $s \le \tfrac{1}{2}$ exactly when $\log u - \log(1-u) \le -\alpha$, the closed probability is $\mathbb{P}(z = 0) = \sigma(-\alpha)$ and the expected count has the closed form

$$
\mathbb{E}\big[\lVert\boldsymbol{\delta}_\tau\rVert_0\big] = \sum_{i=1}^d \sigma\!\Big(\alpha_{\tau,i} - \log\tfrac{-l}{r}\Big) = \sum_{i=1}^d \sigma(\alpha_{\tau,i}),
$$

the last step because these $l$ and $r$ are symmetric, so $\log\frac{-l}{r} = 0$ and each logit reads directly as its gate's probability of being open.

Training starts from $\mathbf{w}_\tau = \mathbf{0}$ and $\boldsymbol{\alpha}_\tau = \mathbf{5}$, the rightmost group in the figure, so every gate is open and the update is zero. The first steps are therefore ordinary finetuning, and gates close from there.
:::

The full objective is the task loss plus $\lambda$ times that expected count, minimized over $\boldsymbol{\alpha}_\tau$ and $\mathbf{w}_\tau$ together. $\lambda$ is like a **price per open gate**: the penalty charges for every gate unconditionally, the loss pays to keep the ones whose parameters earn their accuracy, and gradient descent settles each case. After training, $\mathbf{u}$ is drawn once to fix $\mathbf{z}_\tau$. Two stages then follow and are easy to overlook:

- **Projection.** The penalty produces a high sparsity rate but not a *chosen* one, around $1.4\%$ nonzero on average, whereas deployment wants an exact budget. Magnitude pruning keeps the top $t\%$ of entries, ranked by $|\delta_{\tau,i}|$ rather than by the weight's own size.
- **Fixed-mask finetuning.** The survivors are then retrained with the mask frozen.

### Grouping the gates

Every gate so far decides alone. Nothing in the objective knows that $\mathbf{W}_Q$ in layer 7 is one matrix rather than a set of unrelated numbers, so for the model to conclude "this task does not need that projection at all" the optimizer has to drive allof its logits negative independently, each one fighting the task loss on its own. The natural outcome is not abandoned regions but uniform thinning, a scattering of surviving entries spread evenly over the whole network.

**Structured diff pruning** gives the objective a knob for that missing decision. The indices are partitioned into $G$ groups, one per weight matrix or bias vector. Each group $g(j)$ gets its own scalar gate $z^j_\tau$ on top of the per-entry gates, and the two multiply:

$$
\delta^j_{\tau,i} = z_{\tau,i} \cdot z^j_\tau \cdot w_{\tau,i}, \qquad i \in g(j).
$$

A product of gates is an **and**: entry $i$ moves only if its own gate opens *and* its group's gate does. So one group logit going negative shuts an entire matrix at once, and the penalty rewards it, because each entry's expected cost is now the product of the two probabilities and falls for every member of the group together. The grouping encodes the assumption that relevance is regional, that a task either recruits a given projection or does not. That claim is testable, and the [[diff-pruning-2020|paper]] finds it holds: which layers get modified varies clearly from task to task.

![GLUE test results with BERT-large. The upper block is adapters at two bottleneck sizes, the lower block is full finetuning, last-layer finetuning, non-adaptive diff pruning, and the two diff pruning variants, with columns for total parameters across all tasks and new parameters per task.|900](../../../../assets/diff-pruning-2020/table-1-glue-results.png)

The two leftmost columns are the ones to read first. **New params per task** is what one task adds, as a fraction of BERT-large's own parameter count, so for diff pruning it is the target budget $t$. **Total params** is what serving all nine GLUE columns costs together, in units of one pretrained model: nine independent copies for full finetuning, against one shared copy plus nine small diffs for the rest, $1 + 9 \times 0.5\% \approx 1.05\times$. That gap widens with every task added.

Impressively, structured diff pruning matches full finetuning on the test average, $80.6$ against $80.6$, at $0.5\%$ of the parameters per task, and the unstructured variant is only slightly behind it. Sweeping the budget shows the returns diminishing above $0.5\%$, so that row is a good operating point:

![GLUE validation average against diff vector sparsity, for structured, plain and non-adaptive diff pruning at target budgets of 0.1%, 0.25%, 0.5% and 1.0%.|540](../../../../assets/diff-pruning-2020/sparsity-vs-performance.png)

Two notes on the axes. The horizontal one is labelled *sparsity* but the numbers are the fraction of entries **kept**, so $0.5\%$ means $99.5\%$ of the diff vector is zero and the budget grows to the right. And this is the GLUE *validation* average, where full finetuning scores $85.0$, so read that as the ceiling rather than comparing it to the test numbers above.

The bottom curve is what carries the argument. Non-adaptive diff pruning gets the same budget, the same magnitude pruning and the same fixed-mask retraining, and differs in one respect only, that no gate was ever learned. It trails everywhere and collapses as the budget tightens, from about a point behind at $1.0\%$ to nearly eight at $0.1\%$. So the gain comes from *learning* the subset rather than from sparsity as such, and it matters most exactly where parameter efficiency is worth having.

## Adding new trainable parameters

Both approaches above reuse parameters the model already has. The other main line of work leaves every pretrained weight fixed and introduces new ones instead such as:

- [IA3](https://arxiv.org/abs/2205.05638) inserts a trainable scalar per attention head and feed-forward sublayer, which scales the output of that component.
- [[adapter-tuning|Adapters]] insert a small bottleneck module after each sublayer and train only those modules.
- [[prefix-tuning|Prefix tuning]] prepends trainable "virtual token" activations to the sequence at every layer and trains only the prefix.
- [[low-rank-adaptation|LoRA]] leaves the architecture unchanged and expresses each weight's update as a low-rank product $\mathbf{B}\mathbf{A}$, which can be merged back into the weights so inference is unchanged.

These reach full-finetuning quality on a smaller trainable footprint than a hand-chosen subset does, and they differ mainly in what they cost at inference. LoRA became the common default because the merge leaves the forward pass exactly as it was.
