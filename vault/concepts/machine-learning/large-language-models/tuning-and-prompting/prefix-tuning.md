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

Optimizing $\mathbf{P}_\theta$ directly turns out to be unstable and costs a little performance. Seeing why takes a moment on how the gradient reaches it at all.

Trained directly, $\mathbf{P}_\theta$ is an ordinary parameter matrix, initialized at random. The forward pass reads its rows as the activations at the prefix positions, the real tokens attend to them, and a loss comes out at the end. The backward pass then runs through the whole stack and the gradient arrives at those rows from every attention operation that consumed them. Freezing the model does not skip that traversal: gradients have to cross every layer, because that path is the only route from the loss back to the prefix. What freezing skips is applying the resulting updates, so the frozen weights are read during the backward pass but never changed.

The problem is that each row of $\mathbf{P}_\theta$ is then a free parameter updated on its own. Nothing ties position $i$ to position $j$, or one layer's slice of a row to the next layer's, so a few tens of thousands of coordinates all drift independently. The fix is to stop making them parameters. Generate them instead from a much narrower matrix $\mathbf{P}'_\theta$ pushed through a feed-forward network:

$$
\mathbf{P}_\theta[i, :] = \mathrm{MLP}_\theta\big(\mathbf{P}'_\theta[i, :]\big).
$$

Now $\mathbf{P}_\theta$ is not a parameter at all but an intermediate value, recomputed every step. The trainable things are $\mathbf{P}'_\theta$ and the MLP's own weights, both randomly initialized like anything else. The gradient still arrives at $\mathbf{P}_\theta$ exactly as before, and then keeps going by the chain rule, into the MLP's weights and on into the row of $\mathbf{P}'_\theta$ that produced it.

That extra hop is the whole point, because the MLP is shared across all prefix positions. A gradient arriving at one position changes weights that determine every other position too, so the prefix has to move as one object rather than as thousands of independent coordinates. Once training finishes the MLP is run once over the trained $\mathbf{P}'_\theta$, the resulting $\mathbf{P}_\theta$ is saved, and both the MLP and $\mathbf{P}'_\theta$ are thrown away.

Deployment therefore costs far less than training. $\mathbf{P}'_\theta$ is narrow, $k = 512$ columns for table-to-text, but the MLP mapping $k$ up to $\dim(\mathbf{h}_i)$ holds roughly $512 \times 49{,}152 \approx 25$M parameters, some fifty times the prefix it exists to generate. That asymmetry is visible in the next section, and prompt tuning removes it entirely by having nothing to reparameterize.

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

That matrix then flows through the frozen encoder and decoder exactly as an ordinary embedded input would, and training maximizes the likelihood of the target sequence in the usual way. The gradient reaches $\mathbf{P}_e$ by the same route as before, crossing every frozen layer to get back to the input, and the optimizer updates $\mathbf{P}_e$ alone. Here it is a genuine parameter matrix with nothing generating it, so there is no reparameterization to strip out afterwards and no gap between what training costs and what deployment stores.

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

Keeping the backbone frozen also buys robustness under distribution shift, training on SQuAD and evaluating zero-shot on the out-of-domain sets of the MRQA shared task:

![F1 for a model trained on SQuAD and evaluated zero-shot on six out-of-domain question answering datasets, comparing model tuning against prompt tuning, with the domain of each dataset and the difference between the two.|560](../../../../assets/prompt-tuning-2021/domain-shift.png)

The ordering matters more than any single row. Prompt tuning's advantage grows with the size of the shift, reaching $+12.5$ F1 on TextbookQA, whose passages are school textbooks rather than encyclopedia articles, while it gives up ground on DROP. DROP is the tell, because it is drawn from Wikipedia like SQuAD itself, so there is hardly any shift to be robust to. In-domain the two are a wash at $-0.1$.

The explanation is the one that keeps recurring. Tuning every weight lets a model fit lexical cues and spurious correlations specific to its training distribution, which is free accuracy while the distribution holds and a liability once it moves. A few thousand prompt parameters cannot represent that much task-specific detail, so there is less to lose. The same reading covers prefix tuning on WebNLG's unseen categories and a second transfer here, QQP to MRPC, worth $+3.2$ accuracy.

Ensembling comes almost free from the same batching trick. Train $N$ prompts on one task against one frozen model, then at inference replicate an example across a batch of $N$ rows and vary the prompt down the batch: one forward pass, $N$ effectively different models, one copy of the weights. Five prompts on T5-XXL beat both the average single prompt and the best of the five on SuperGLUE. Google Research's [overview of learned soft prompts](https://research.google/blog/guiding-frozen-language-models-with-learned-soft-prompts/) walks through these results.

## P-tuning, at the input layer but interleaved

[P-tuning](https://arxiv.org/abs/2103.10385) (Liu et al., 2021) also learns input embeddings, but drops the assumption that they belong at the front. Its template places continuous vectors $[\mathrm{P}_i]$ around and between the input and the answer slot, at positions chosen by hand:

$$
T = \{[\mathrm{P}_{0:i}],\ \mathbf{x},\ [\mathrm{P}_{(i+1):j}],\ \mathbf{y},\ [\mathrm{P}_{(j+1):k}]\}.
$$

![Discrete prompt search on the left against P-tuning on the right, both filling the same template for "The capital of Britain is [MASK]".|860](../../../../assets/p-tuning-2021/PT.png)

Putting the two side by side states the premise all three methods share, more directly than either paper's own framing. On the left, the only signal reaching the prompt generator is a non-differentiable reward, because swapping one word for another is a jump rather than a step. On the right the same slots hold continuous vectors, and the arrow from the model back to the encoder is ordinary backpropagation.

### The prompt encoder

The one piece of machinery P-tuning adds is that the $[\mathrm{P}_i]$ are not handed to the model directly. They are trainable embeddings passed first through a small network, an LSTM or an MLP, and it is that network's output the model reads.

This is prefix tuning's reparameterization under a different name, doing the same job for the same reason. The encoder is shared across the prompt positions, so a gradient arriving at one moves parameters that determine all of them, and the prompt is optimized as one object instead of as independent coordinates. As before, it exists only during training and is discarded afterwards, leaving the vectors it produced.

Whether it earns its place is measured rather than assumed:

![Few-shot accuracy and F1 on WiC, CB and BoolQ with ALBERT, comparing an LSTM encoder, an MLP encoder, and EMB, which optimizes the prompt embeddings directly with no encoder at all.|560](../../../../assets/p-tuning-2021/prompt-encoder-ablation.png)

The encoder is insurance rather than a uniform gain. On BoolQ all three sit within noise of each other and `EMB`, the no-encoder setting, is nominally the best of them. On CB it is not close, with `EMB` at $67.3$ F1 against the MLP's $84.2$. So going without costs nothing on the tasks where it costs nothing, and collapses on the ones where it matters, which is the ordinary argument for keeping a cheap safeguard. LSTM and MLP are interchangeable within noise, and Hugging Face's [P-tuning reference](https://huggingface.co/docs/peft/en/package_reference/p_tuning) exposes that choice as its main configuration option.

One thing to hold in mind when reading P-tuning's headline numbers. Prompt tuning freezes the backbone throughout, so its results say what a frozen model can be steered into doing. P-tuning's fully supervised SuperGLUE results come from training the prompt embeddings *together with* the pretrained weights, so they say instead that continuous prompts are a good thing to finetune alongside. The method runs in either setting, but only one of them is a claim about frozen models.

## The cost they all share

No amount of scale removes the one structural cost: the prompt occupies sequence positions. Every virtual token is a real token the context window can no longer hold, and the cost is paid on every forward pass forever rather than once at training time. That, together with the non-monotone optimization, is what [[low-rank-adaptation|LoRA]] was written in response to.
