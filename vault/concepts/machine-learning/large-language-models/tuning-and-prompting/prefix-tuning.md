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

**Prefix tuning** adapts a frozen [[transformer]] by prepending a short sequence of trainable vectors to the input and optimizing only those. No weight of the model changes and no module is inserted, so the entire per-task artifact is one small matrix.

The starting point is that [[prompting|prompting]] already works: the right text in front of an input steers a frozen model to a task. But a written prompt can only use tokens that exist in the vocabulary, and finding a good one means searching a discrete space where the search is brittle. On a knowledge-probing task, changing a single word of a prompt has been measured to move accuracy by twenty points. So drop the requirement that a prompt be made of words. Replace the tokens with free vectors living in the same space, and finding a prompt becomes ordinary gradient descent.

Those vectors are **soft prompts**, or virtual tokens. Three methods share the idea and differ in where the vectors are injected, which turns out to matter more than any other design choice:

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

### What is actually stored

Nothing is shared between layers. Each row of $\mathbf{P}_\theta$ is one prefix position, and that row holds the activations every layer needs at that position, stacked. Writing $\mathbf{h}_i = [\mathbf{h}_i^{(1)}; \cdots; \mathbf{h}_i^{(L)}]$ for the concatenation over the $L$ layers, where each $\mathbf{h}_i^{(j)}$ is the key and value pair layer $j$ reads,

$$
\mathbf{P}_\theta \in \mathbb{R}^{|\mathcal{P}_{\text{idx}}| \times \dim(\mathbf{h}_i)},
\qquad
\dim(\mathbf{h}_i) = 2 L d,
$$

with $d$ the model width. On GPT-2 medium ($L = 24$, $d = 1024$) each position therefore costs $49{,}152$ numbers, and a ten-position prefix comes to about $500$k against the model's $345$M. That is what the $0.1\%$ figure counts: the stored vectors themselves, not the network used to produce them.

How many prefixes a task needs depends on the architecture, and the indexing is worth seeing concretely:

![An annotated example on a table-to-text pair, giving the activations and position indices for an autoregressive model above and an encoder-decoder below.|860](../../../../assets/prefix-tuning-2021/annotated-example.png)

A [[gpt|decoder-only]] model takes one prefix, since source and target are a single sequence. An encoder-decoder takes two, one on each side, because its encoder and decoder are separate stacks and steering only the encoder would leave generation unguided.

### Reparameterization for stable training

Optimizing $\mathbf{P}_\theta$ directly turns out to be unstable and costs a little performance. The fix is to not train it as free parameters at all, but to generate it from a smaller matrix $\mathbf{P}'_\theta$ through a shared feed-forward network:

$$
\mathbf{P}_\theta[i, :] = \mathrm{MLP}_\theta\big(\mathbf{P}'_\theta[i, :]\big).
$$

Over-parameterizing the prefix this way smooths the optimization, and once training finishes the MLP is discarded and only the resulting $\mathbf{P}_\theta$ is kept. The two costs are very different, though. $\mathbf{P}'_\theta$ is narrow, $k = 512$ columns for table-to-text, but the MLP mapping $k$ up to $\dim(\mathbf{h}_i)$ holds roughly $512 \times 49{,}152 \approx 25$M parameters, some fifty times the prefix it exists to generate. Training therefore pays far more than deployment does, an asymmetry the next section makes visible and prompt tuning removes entirely.

### How long a prefix

The number of prefix positions trades capacity against the context it consumes:

![ROUGE-2 and ROUGE-L on XSUM summarization against prefix length, swept from 0 to 300 positions.|420](../../../../assets/prefix-tuning-2021/prefix-length.png)

Quality climbs sharply at first, then flattens, then turns down past a threshold, near $200$ positions for summarization and only about $10$ for table-to-text. Performance is therefore not monotone in the budget, which is unusual among these methods and makes the length a real hyperparameter rather than a dial to push. Part of the reason is mechanical: every prefix position is a position the actual input cannot use.

### Against finetuning and adapters

On table-to-text generation with GPT-2, at matched budgets:

![Table-to-text results on E2E, WebNLG and DART for GPT-2 medium and large, comparing full finetuning, finetuning the top two layers, adapters at 3% and 0.1%, and prefix tuning at 0.1%.|900](../../../../assets/prefix-tuning-2021/table-1-table-to-text.png)

At $0.1\%$ of the parameters prefix tuning beats full finetuning on E2E and comfortably beats the adapter given the same budget, landing level with the adapter given thirty times more.

The WebNLG columns are the more interesting ones, because they split *seen* from *unseen* categories. Finetuning scores $64.2$ on seen and collapses to $27.7$ on unseen, while prefix tuning scores $62.9$ and $45.6$. Giving up a little on the familiar case buys a great deal on the unfamiliar one, which is what you would expect from a method that never overwrites the pretrained weights: whatever generality the frozen model had is still there to fall back on. The same pattern shows up in low-data regimes, where prefix tuning leads finetuning outright.

## Prompt tuning, at the input layer only

[Prompt tuning](https://arxiv.org/abs/2104.08691) (Lester et al., 2021) makes one change: the learned vectors are prepended to the embedded input and nowhere else. There is no per-layer prefix, no reparameterization and no MLP.

The mechanism is easiest to see as a small edit to prompt design. A model embeds $n$ input tokens into a matrix $\mathbf{X}_e \in \mathbb{R}^{n \times d}$. The soft prompt is a parameter matrix $\mathbf{P}_e \in \mathbb{R}^{p \times d}$ of the same width, one row per virtual token, and the two are simply stacked:

$$
[\mathbf{P}_e; \mathbf{X}_e] \in \mathbb{R}^{(p + n) \times d}.
$$

That matrix then flows through the frozen encoder and decoder exactly as an ordinary embedded input would. Training maximizes the likelihood of the target sequence in the usual way, gradients flow back through the entire frozen network, and the optimizer updates $\mathbf{P}_e$ alone.

So both prompt design and prompt tuning put $p$ extra vectors in front of the input, and they differ only in where those vectors may come from. Prompt design must pick rows out of the embedding table, making the search a combinatorial one over the vocabulary. Prompt tuning cuts the same $p$ slots loose from the table, so they become free coordinates in $\mathbb{R}^d$ and the search becomes gradient descent. Nothing else about the model or the forward pass changes.

Giving up the per-layer prefix sounds like a strict loss, and in one sense it is, since prefix tuning can write whatever it likes at every depth while prompt tuning gets one shot at the bottom. But it buys two things. The prompt's own representation is **contextualized** by the frozen network as it rises, so the intermediate-layer task representation adapts to each example rather than being fixed across all of them. And the parameter cost drops by orders of magnitude:

![Task-specific parameters against model size for model tuning, prefix tuning at training and at inference, WARP, prompt tuning, and prompt design, on a log-log axis with the percentage of total parameters on the right.|520](../../../../assets/prompt-tuning-2021/parameter-usage.png)

Prefix tuning appears twice here, and the distance between its two curves is exactly the MLP from earlier: *infer* counts the stored $\mathbf{P}_\theta$ at $0.1$ to $1\%$, while *train* counts the reparameterization that produced it. Prompt tuning has no such gap and stays under $0.01\%$ for models past a billion parameters, about $20{,}000$ parameters per task for T5-XXL against its $11$ billion.

The catch is in the paper's title, *The Power of Scale*:

![SuperGLUE score against model parameters for model tuning, multi-task model tuning, prompt tuning, and GPT-3 prompt design, from 10^8 to over 10^11 parameters.|520](../../../../assets/prompt-tuning-2021/power-of-scale.png)

Prompt tuning is not competitive at small scale. At $10^8$ parameters it trails model tuning by several points, and the gap only closes as the model grows, vanishing at T5-XXL where it matches even the stronger multi-task baseline. So the method does not so much beat finetuning as wait for the model to become large enough that finetuning has nothing left to add. The other comparison worth noting is the bottom curve: hand-designed prompts with GPT-3 few-shot trail badly, and a prompt-tuned T5-Large beats GPT-3 175B, over $220$ times its size.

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

### The prompt encoder

The one piece of machinery P-tuning adds is that the $[\mathrm{P}_i]$ are not handed to the model directly. They are trainable embeddings passed first through a small network, an LSTM or an MLP, and it is that network's outputs the model reads. As with prefix tuning's reparameterization, the encoder exists only during training and is thrown away afterwards, leaving the vectors it produced.

The reason to bother is measured rather than assumed. Optimizing the embeddings on their own, with no encoder, is the ablation's `EMB` setting, and it works on most tasks but is unstable, falling well behind LSTM and MLP on WiC and CB. Independent free vectors have nothing tying them together, so they drift apart during training; routing them through one small network makes the prompt move as a coordinated sequence. Hugging Face's [P-tuning reference](https://huggingface.co/docs/peft/en/package_reference/p_tuning) exposes exactly this choice as its main configuration option.

One caveat matters for reading the results. P-tuning is designed to work with the model either frozen or finetuned, and its strong SuperGLUE numbers come from the finetuned case, where the prompt and the model's weights are updated jointly. That is a weaker claim than prompt tuning's, which keeps the backbone frozen throughout.

## The cost they all share

No amount of scale removes the one structural cost: the prompt occupies sequence positions. Every virtual token is a real token the context window can no longer hold, and the cost is paid on every forward pass forever rather than once at training time. That, together with the non-monotone optimization, is what [[low-rank-adaptation|LoRA]] was written in response to.
