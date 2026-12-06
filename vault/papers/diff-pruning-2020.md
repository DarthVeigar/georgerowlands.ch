---
title: "Diff Pruning"
type: paper
created: 2026-07-30
updated: 2026-07-30
tags: [paper, transformer, training, optimization]
status: draft
sources: ["src:e4c9f421b6"]
authors: [Guo D., Rush A. M., Kim Y.]
year: 2020
venue: ACL 2021
url: https://arxiv.org/abs/2012.07463
raw: "src:e4c9f421b6"
---

# Diff Pruning

**Paper:** [arXiv](https://arxiv.org/abs/2012.07463)

Full title "Parameter-Efficient Transfer Learning with Diff Pruning". Rather than choosing which parameters to train by hand, as [[bitfit-2021|BitFit]] and top-layer finetuning do, diff pruning **learns** the choice, by adding a sparse task-specific vector to the frozen pretrained weights and penalizing how many of its entries are nonzero. It is the learned-subset method in [[parameter-efficient-finetuning]].

## Key contribution

The reparameterization is trivial. Task $\tau$'s parameters are the pretrained ones plus a **diff vector**:

$$
\boldsymbol{\theta}_\tau = \boldsymbol{\theta} + \boldsymbol{\delta}_\tau,
$$

with $\boldsymbol{\theta}$ fixed and shared. The cost of the pretrained model is amortized across tasks, so if $\boldsymbol{\delta}_\tau$ can be made sparse then the marginal cost of a new task is only its nonzero entries and their positions. The work is in making that sparsity learnable, which takes four stages rather than the one the reparameterization suggests.

**A relaxed $L_0$ penalty.** The honest objective counts nonzeros, $\lVert\boldsymbol{\delta}_\tau\rVert_0 = \sum_i \mathbb{1}\{\delta_{\tau,i} \ne 0\}$, which is not differentiable. Following Louizos et al. (2018), the diff vector is factored into a binary mask times a dense vector, $\boldsymbol{\delta}_\tau = \mathbf{z}_\tau \odot \mathbf{w}_\tau$, and $\mathbf{z}_\tau$ is relaxed from $\{0,1\}^d$ into $[0,1]^d$ using a stretched hard-concrete distribution, a deterministic differentiable function of uniform noise $\mathbf{u}$:

$$
\begin{aligned}
\mathbf{s}_\tau &= \sigma\big(\log\mathbf{u} - \log(1 - \mathbf{u}) + \boldsymbol{\alpha}_\tau\big), \\
\bar{\mathbf{s}}_\tau &= \mathbf{s}_\tau (r - l) + l, \\
\mathbf{z}_\tau &= \min(\mathbf{1}, \max(\mathbf{0}, \bar{\mathbf{s}}_\tau)).
\end{aligned}
$$

Stretching into $(l, r)$ with $l < 0 < 1 < r$ and then clamping is what puts *exact* zeros in $\mathbf{z}_\tau$ rather than merely small values. The expected $L_0$-norm then has a closed form, $\sum_i \sigma\!\big(\alpha_{\tau,i} - \log\frac{-l}{r}\big)$, so the whole objective is trainable by gradient descent over the gate logits $\boldsymbol{\alpha}_\tau$ and the weights $\mathbf{w}_\tau$.

**Projection onto the $L_0$-ball.** The penalty gives high sparsity but not a *chosen* sparsity, and a deployment budget is usually an exact number. So after training, magnitude pruning keeps the top $t\%$ of entries by $|\delta|$, note by the magnitude of the *diff* rather than of the weight.

**Fixed-mask finetuning.** The surviving entries are then retrained with the mask frozen. This is not a detail: without it, GLUE performance falls from $84.9$ to $81.4$.

**Structured diff pruning.** Parameter indices are partitioned into $G$ groups (one per weight matrix or bias vector, giving 393 groups in BERT), each with its own gate $z_\tau^j$, so an entry survives only if both its own gate and its group's gate do: $\delta_{\tau,i}^j = z_{\tau,i} \cdot z_\tau^j \cdot w_{\tau,i}$. This encourages whole groups to be pruned together, and it is the variant that performs best.

## Results

On the GLUE test server with BERT-large, at $0.5\%$ new parameters per task:

![GLUE test results with BERT-large. The top block is adapters, taken from Houlsby et al.; the bottom is full finetuning, last-layer finetuning, non-adaptive diff pruning, and the two diff pruning variants.|900](../assets/diff-pruning-2020/table-1-glue-results.png)

Structured diff pruning matches full finetuning exactly on the average, $80.6$ against $80.6$, while storing $0.5\%$ of the parameters per task rather than a whole model, which takes total storage across all tasks from $9.00\times$ to $1.05\times$. Two rows in that table do the argumentative work. **Non-adaptive** diff pruning, which magnitude-prunes an ordinary finetuning delta without ever learning a mask, reaches only $75.5$, so the learned gates are what matter rather than sparsity as such. And **last layer** finetuning, at a larger $3.8\%$ budget, reaches only $68.2$, which is the same verdict on depth-based subsets that [[freezing-layers-2019|Lee et al.]] reach from the other direction.

Sweeping the target sparsity separates the three variants, with the ordering widening as the budget tightens. Note the switch of split: this figure reports the GLUE **validation** average, where full finetuning scores $85.0$, not the test numbers in the table above.

![GLUE validation average against diff vector sparsity from 0.1% to 1.0%. Structured diff pruning leads throughout, non-structured is close behind, and non-adaptive diff pruning falls away sharply at the smallest budgets.|560](../assets/diff-pruning-2020/sparsity-vs-performance.png)

Against that $85.0$ ceiling, structured diff pruning gives up almost nothing over most of the range, scoring $84.5$ at $0.25\%$, $84.8$ at $0.5\%$, and $85.1$ at $1.0\%$, where it edges past full finetuning. Only at $0.1\%$ does it fall back to $82.5$.

On SQuAD v1.1 diff pruning does not merely match full finetuning but beats it, F$_1$ $93.2$ against $90.8$ at $1.0\%$ of the parameters, which the authors read as the sparsity constraint acting as a regularizer.

Because the mask is learned rather than specified, it can differ per task, and it does:

![Percentage of modified parameters attributable to each layer, one panel per GLUE task, layers ordered from the embedding layer at the top downwards. The distributions differ visibly across tasks.|860](../assets/diff-pruning-2020/modified-parameters-by-layer.png)

Tasks that share a linguistic demand end up with similar profiles, QNLI with QQP (both encode questions) and MRPC with STS-B (both judge sentence similarity), and the embedding layer is barely touched by any of them. The authors suggest this freedom explains the edge over adapters, which can only read and write at fixed points in the computation graph. Restricting diff pruning to the feed-forward sublayers after self-attention, to imitate that constraint, performed much worse.

## Takeaways

- The comparison to make is against a *learned* baseline, not against sparsity. Non-adaptive diff pruning is the same storage budget with the same magnitude pruning and no learned gates, and it loses five points. That is the paper's real claim.
- Sparsity here is measured on the update, not the weights. A parameter that finetuning barely moves is a cheap parameter to leave alone, which is a different criterion from a parameter being small.
- The costs land at training time, and the paper is direct about them: optimizing $\boldsymbol{\alpha}_\tau$ and $\mathbf{w}_\tau$ on top of the model needs more memory than ordinary finetuning, and each minibatch is $1.5\times$ to $2\times$ slower. They note activations dominate GPU memory at BERT scale so this did not bite them, while flagging that it would as models grow. That caveat is what later made [[low-rank-adaptation|LoRA]]'s low-rank factorization more attractive than a dense mask.
- Storage is better than adapters despite needing to store positions as well as values: $13.6$ MB per task against $49.0$ MB for adapters and $1297$ MB for a full finetuned copy.
- Structured pruning leaves $28.1\%$ of groups entirely untouched, against $6.3\%$ for the unstructured variant, so the grouping genuinely concentrates the update rather than only reordering which entries survive.
