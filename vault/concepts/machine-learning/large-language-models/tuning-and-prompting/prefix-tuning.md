---
title: Prefix tuning
type: concept
created: 2026-07-11
updated: 2026-07-30
tags: [transformer, training, optimization]
status: draft
sources: ["src:56b91b52fc", "src:393e99b5e9", "src:4f25adad74", "src:d44d17cb61", "src:8c9686b240"]
---

# Prefix tuning

**Prefix tuning** adapts a frozen [[transformer]] to a task by prepending a small set of trainable **prefix** activations to the sequence and optimizing only those. It is the [[parameter-efficient-finetuning|parameter-efficient]] method that touches no model weight at all: unlike [[adapter-tuning|adapters]] it adds no modules, and unlike [[low-rank-adaptation|LoRA]] it changes no matrices. The whole adaptation is a handful of vectors sitting in front of the input.

The idea is **continuous prompting**. A discrete [[prompting|prompt]] steers a frozen model by choosing input tokens, but it can only use real vocabulary items, it is awkward to optimize, and a context window bounds how many examples it can carry. Prefix tuning instead learns free vectors directly in the model's activation space, "virtual tokens" that need not correspond to any word, and lets gradient descent find whatever steers the frozen model best.

Three methods share that idea. They differ in where the learned vectors are injected, which turns out to matter more than any other design choice:

- **Prefix tuning** writes activations at every layer,
- **prompt tuning** writes embeddings at the input layer only,
- **P-tuning** also works at the input layer, but scatters its vectors through the template instead of prepending them.

## Mechanism

Write the full sequence as $\mathbf{z}$, the prefix followed by the real tokens, and let $\mathcal{P}_{\text{idx}}$ be the positions the prefix occupies. At every layer, the activations $\mathbf{h}_i$ at those positions are free parameters read from a trainable matrix $\mathbf{P}_\theta$, while every other position is computed as usual by the frozen language model $\mathrm{LM}_\phi$ from its own token $z_i$ and the activations before it:

$$
\mathbf{h}_i =
\begin{cases}
\mathbf{P}_\theta[i, :], & i \in \mathcal{P}_{\text{idx}}, \\
\mathrm{LM}_\phi(z_i, \mathbf{h}_{<i}), & \text{otherwise.}
\end{cases}
$$

The real tokens [[multi-head-attention|attend]] to the prefix positions, so the learned prefix reshapes the computation throughout the network. Because $\mathbf{P}_\theta$ spans all layers, prefix tuning is more than a soft input prompt: it injects task information at every depth, and the activations it writes are *fixed across examples* rather than computed from them.

Set against finetuning, which needs a full model per task, that leaves one frozen backbone and a stack of small prefixes:

![Finetuning above, prefix tuning below, each serving translation, summarization and table-to-text. Red marks what is stored per task.|560](../../../../assets/prefix-tuning-2021/overview.png)

How many prefixes a task needs depends on the architecture, and the indexing is worth seeing concretely:

![An annotated example on a table-to-text pair, giving the activations and position indices for an autoregressive model above and an encoder-decoder below.|860](../../../../assets/prefix-tuning-2021/annotated-example.png)

A [[gpt|decoder-only]] model takes one prefix, since source and target are a single sequence. An encoder-decoder takes two, one on each side, because its encoder and decoder are separate stacks and steering only the encoder would leave generation unguided.

### Reparameterization for stable training

Optimizing $\mathbf{P}_\theta$ directly turns out to be unstable and costs a little performance. The fix is to not train it as free parameters at all, but to generate it from a smaller matrix $\mathbf{P}'_\theta$ through a shared feed-forward network:

$$
\mathbf{P}_\theta[i, :] = \mathrm{MLP}_\theta\big(\mathbf{P}'_\theta[i, :]\big).
$$

Over-parameterizing the prefix this way smooths the optimization. Once training finishes the reparameterization is dropped and only the resulting $\mathbf{P}_\theta$ is stored, so the deployed cost stays small even though the training cost did not. That gap between training and inference parameters is a real asymmetry, and it is one of the things prompt tuning removes.

### How long a prefix

The number of prefix positions trades capacity against the context it consumes:

![ROUGE-2 and ROUGE-L on XSUM summarization against prefix length, swept from 0 to 300 positions.|420](../../../../assets/prefix-tuning-2021/prefix-length.png)

Quality climbs sharply at first, then flattens, then turns down past a threshold, near $200$ positions for summarization and only about $10$ for table-to-text. Performance is therefore not monotone in the budget, which is unusual among these methods and makes the length a real hyperparameter rather than a dial to push. Part of the reason is mechanical: every prefix position is a position the actual input cannot use.

### Results

On table-to-text generation with GPT-2, against finetuning and [[adapter-tuning|adapters]] at matched budgets:

![Table-to-text results on E2E, WebNLG and DART for GPT-2 medium and large, comparing full finetuning, finetuning the top two layers, adapters at 3% and 0.1%, and prefix tuning at 0.1%.|900](../../../../assets/prefix-tuning-2021/table-1-table-to-text.png)

At $0.1\%$ of the parameters prefix tuning beats full finetuning on E2E ($69.7$ against $68.2$ BLEU) and comfortably beats the adapter given the same $0.1\%$ budget ($66.3$), landing level with the adapter given thirty times more.

The WebNLG columns are the more interesting ones, because they split *seen* from *unseen* categories. Finetuning scores $64.2$ on seen and collapses to $27.7$ on unseen, while prefix tuning scores $62.9$ and $45.6$. Giving up a little on the familiar case buys a great deal on the unfamiliar one, which is what you would expect from a method that never overwrites the pretrained weights: whatever generality the frozen model had is still there to fall back on. The same pattern shows up in low-data regimes, where prefix tuning leads finetuning outright.

## Prompt tuning, at the input layer only

[Prompt tuning](https://arxiv.org/abs/2104.08691) (Lester et al., 2021) makes one change: the learned vectors are prepended to the embedded input and nowhere else. There is no per-layer prefix, no reparameterization, and no MLP. A single matrix of a few thousand parameters is concatenated to the token embeddings and the frozen model runs unmodified from there.

That sounds like a strictly weaker method, and in one sense it is, since prefix tuning can write whatever it likes at every depth while prompt tuning gets one shot at the bottom. But it buys two things. The prompt's own representation is **contextualized** by the frozen network as it rises, so the intermediate-layer task representation adapts to each example rather than being fixed across all of them. And the parameter cost drops by orders of magnitude:

![Task-specific parameters against model size for model tuning, prefix tuning at training and at inference, WARP, prompt tuning, and prompt design, on a log-log axis with the percentage of total parameters on the right.|520](../../../../assets/prompt-tuning-2021/parameter-usage.png)

Prefix tuning needs $0.1$ to $1\%$ at inference and visibly more during training, the reparameterization gap made concrete as the distance between its two curves. Prompt tuning stays under $0.01\%$ for models past a billion parameters. For T5-XXL that is about $20{,}000$ parameters per task against $11$ billion.

The catch is in the paper's title, *The Power of Scale*:

![SuperGLUE score against model parameters for model tuning, multi-task model tuning, prompt tuning, and GPT-3 prompt design, from 10^8 to over 10^11 parameters.|520](../../../../assets/prompt-tuning-2021/power-of-scale.png)

Prompt tuning is not competitive at small scale. At $10^8$ parameters it trails model tuning by several points, and the gap only closes as the model grows, vanishing at T5-XXL where it matches even the stronger multi-task baseline. So the method does not so much beat finetuning as wait for the model to become large enough that finetuning has nothing left to add. Read the green curve as a claim about *large* models specifically. The blue curve is the other comparison worth noting: hand-designed prompts with GPT-3 few-shot trail badly, and a prompt-tuned T5-Large beats GPT-3 175B, over $220$ times its size.

The design also gives something no weight-based method can:

![Model tuning on the left against prompt tuning on the right, showing how each routes three tasks through a T5-XXL backbone at serving time.|700](../../../../assets/prompt-tuning-2021/mixed-task-batching.png)

Because a prompt is just more input, examples from different tasks can sit in the same batch, each carrying its own prompt, and be served by one frozen model. Adapters cannot do this without running different modules per example, and LoRA cannot once its update is merged into the weights. Whether that matters depends entirely on the serving pattern, and it is the clearest argument for a soft prompt over a weight edit.

Keeping the backbone frozen also helps under distribution shift. A prompt trained on Quora question pairs and evaluated zero-shot on MRPC beats a tuned model by $3.2$ points, the same effect prefix tuning shows on WebNLG's unseen categories, and for the same reason: a method with few parameters and a frozen backbone has less that can overfit. Google Research's [overview of learned soft prompts](https://research.google/blog/guiding-frozen-language-models-with-learned-soft-prompts/) walks through this result and the mixed-task picture above.

## P-tuning, at the input layer but interleaved

[P-tuning](https://arxiv.org/abs/2103.10385) (Liu et al., 2021) also learns input embeddings, but drops the assumption that they belong at the front. Its template places continuous vectors $[\mathrm{P}_i]$ around and between the input and the answer slot, at positions chosen by hand:

$$
T = \{[\mathrm{P}_{0:i}],\ \mathbf{x},\ [\mathrm{P}_{(i+1):j}],\ \mathbf{y},\ [\mathrm{P}_{(j+1):k}]\}.
$$

![Discrete prompt search on the left against P-tuning on the right, both filling the same template for "The capital of Britain is [MASK]".|860](../../../../assets/p-tuning-2021/PT.png)

Putting the two side by side states the premise all three methods share, more directly than either paper's own framing. On the left, the only signal reaching the prompt generator is a non-differentiable reward, because swapping one word for another is a jump rather than a step. On the right the same slots hold continuous vectors, and the arrow from the model back to the encoder is ordinary backpropagation.

Two details are specific to P-tuning:

- **A prompt encoder.** Rather than treating each $[\mathrm{P}_i]$ as an independent free vector, a small network, an LSTM or MLP, maps them to the embeddings actually fed in. The point is to let neighbouring prompt positions depend on one another instead of drifting apart, and it plays the same stabilizing role as prefix tuning's reparameterization. Like it, the encoder is discarded after training.
- **Anchor tokens.** Real tokens can be left in the template at load-bearing positions, such as a question mark after the hypothesis in an entailment task, which the paper reports matters a lot.

The important caveat is the setting. P-tuning is designed to work with the model either frozen or finetuned, and its strong SuperGLUE results come from the finetuned case, where the prompt and the model's weights are updated jointly. That makes it a different kind of claim from prompt tuning's, which keeps the backbone frozen throughout.

## Where the family sits

Injection depth orders the trade-off as well as the family. Reaching every layer is what lets prefix tuning work at moderate scale, and it is also what makes it expensive and awkward to optimize. Touching only the embedding layer is what makes prompt tuning cheap, simple and batchable, and also what leaves it waiting for the model to grow. P-tuning takes prompt tuning's depth and spends its freedom on position instead, at the cost of an encoder and, for its strongest results, of unfreezing the model. There is no dominant choice here, only that one axis. Implementations of all three ship in Hugging Face's PEFT library, whose [P-tuning reference](https://huggingface.co/docs/peft/en/package_reference/p_tuning) documents the prompt-encoder options directly.

All of them share one structural cost that no amount of scale removes: the prompt occupies sequence positions. Every virtual token is a real token the context window can no longer hold, and the cost is paid on every forward pass forever rather than once at training time. That, together with the non-monotone optimization, is what [[low-rank-adaptation|LoRA]] was written in response to.
