---
title: Prefix tuning
type: concept
created: 2026-07-11
updated: 2026-07-27
tags: [transformer, training, optimization]
status: draft
sources: ["src:d44d17cb61", "src:8c9686b240"]
---

# Prefix tuning

**Prefix tuning** adapts a frozen [[transformer]] to a task by prepending a small set of trainable **prefix** activations to the sequence and optimizing only those. It is a [[parameter-efficient-finetuning|parameter-efficient]] method that touches no model weights: the prefix is the only thing stored per task, and it is tiny, roughly $0.1\%$ of the model's parameters (Li and Liang, 2021).

The idea is **continuous prompting**. A discrete prompt steers a frozen model by choosing input tokens, but it is limited to real vocabulary items and is awkward to optimize. Prefix tuning instead learns free vectors directly in the model's activation space, "virtual tokens" that need not correspond to any word, and lets gradient descent find the activations that best steer the frozen model toward the task.

## Mechanism

Let $\mathcal{P}_{\text{idx}}$ be the positions occupied by the prefix, sitting before the real input. At every layer, the activations at those positions are free parameters read from a trainable matrix $\mathbf{P}_\theta$; every other position is computed as usual by the frozen language model $\mathrm{LM}_\phi$ from the tokens before it:

$$
\mathbf{h}_i =
\begin{cases}
\mathbf{P}_\theta[i, :], & i \in \mathcal{P}_{\text{idx}}, \\
\mathrm{LM}_\phi(z_i, \mathbf{h}_{<i}), & \text{otherwise.}
\end{cases}
$$

The real tokens can [[multi-head-attention|attend]] to the prefix positions, so the learned prefix reshapes the computation throughout the network, not just at the input. Because $\mathbf{P}_\theta$ spans all layers, prefix tuning is more than a soft input prompt: it injects task information at every depth.

![Prefix tuning freezes the whole Transformer and learns only the prefix activations prepended to the sequence at every layer; the real tokens attend to them.|520](../../../../assets/prefix-tuning/prefix-tuning.svg)

The number of prefix positions is a hyperparameter that trades capacity against cost. A [[gpt|decoder-only]] autoregressive model uses one prefix, placed before the concatenated source and target. An encoder-decoder model uses two, one on the source and one on the target.

## Reparameterization for stable training

Optimizing $\mathbf{P}_\theta$ directly turns out to be unstable and can lose a little performance. The fix is to not train $\mathbf{P}_\theta$ as free parameters but to generate it from a smaller matrix $\mathbf{P}'_\theta$ passed through a shared feed-forward network:

$$
\mathbf{P}_\theta[i, :] = \mathrm{MLP}_\theta\big(\mathbf{P}'_\theta[i, :]\big).
$$

This over-parameterizes the prefix during training, smoothing the optimization. Once training finishes the reparameterization is **dropped**: only the resulting $\mathbf{P}_\theta$ is saved, so the stored per-task cost stays small.

## Results and limitations

With about $0.1\%$ of the parameters, prefix tuning outperforms other lightweight baselines and comes close to full finetuning on table-to-text generation (E2E, WebNLG, DART) with GPT-2 medium and large. It is modular and space-efficient: one frozen backbone plus a small prefix per task.

Its two weaknesses are what motivated [[low-rank-adaptation|LoRA]]:

- **Hard to optimize.** Performance does not improve monotonically with the number of prefix tokens, and training is sensitive, which is why the reparameterization trick is needed.
- **It spends sequence length.** The prefix occupies positions in the context window, so fewer positions remain for the actual task input. Methods that adjust weights instead, like LoRA, keep the full context available.

Prefix tuning sits in the same [[parameter-efficient-finetuning|PEFT]] family as [[adapter-tuning|adapters]] (which add modules) and LoRA (which adds a low-rank weight update), but it is the one that adapts by editing activations rather than parameters.
