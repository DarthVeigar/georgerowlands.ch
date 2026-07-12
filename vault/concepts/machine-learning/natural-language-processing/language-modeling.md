---
title: Language modeling
type: concept
created: 2026-06-19
updated: 2026-07-11
tags: [generative, training, transformer]
status: draft
sources: ["[[gpt2-2019]]", "src:d124aefb6f", "src:82e4796082"]
---

# Language modeling

A language model estimates a probability distribution over sequences of symbols. In modern neural language models, those symbols are usually **tokens**: discrete units from a fixed vocabulary chosen by a [[tokenization-pipeline|tokenizer]]. Common tokenizers use [[byte-pair-encoding|BPE]] or another subword method, but the probability model does not depend on one particular tokenization scheme.

Because language has a natural left-to-right order, it is standard to factor the joint probability of a token sequence $\mathbf{x} = (s_1, \dots, s_n)$ into a product of next-token conditionals:

$$
p(\mathbf{x}) = \prod_{i=1}^{n} p(s_i \mid s_1, \dots, s_{i-1}).
$$

This autoregressive factorization is exact, and it makes both training and sampling tractable: the model only ever has to predict the next token given the tokens before it.

## Why maximum likelihood becomes next-token prediction

Let $p_{\theta}$ be a model with parameters $\theta$, and let $\mathbf{x}=(s_1,\dots,s_n)$ be an observed sequence from the training corpus. **Maximum-likelihood training** chooses parameters that assign high probability to this real text. Maximizing the likelihood is equivalent to minimizing its negative logarithm. Applying the logarithm to the autoregressive product turns it into a sum:

$$
\begin{aligned}
\mathcal{L}_{\mathrm{NLL}}(\mathbf{x},\theta)
&= -\log p_{\theta}(\mathbf{x}) \\
&= -\log \prod_{i=1}^{n}p_{\theta}(s_i \mid s_{<i}) \\
&= -\sum_{i=1}^{n}\log p_{\theta}(s_i \mid s_{<i}).
\end{aligned}
$$

The summand at position $i$ depends only on the probability assigned to the actual next token $s_i$. To see why this is also a classification loss, let $y_{i,v}$ be one when vocabulary item $v$ is the observed token $s_i$, and zero otherwise. The cross-entropy between this one-hot target and the model's next-token distribution is

$$
\begin{aligned}
H(\mathbf{y}_i,p_{\theta})
&= -\sum_{v \in \mathcal{V}} y_{i,v}\log p_{\theta}(v \mid s_{<i}) \\
&= -\log p_{\theta}(s_i \mid s_{<i}).
\end{aligned}
$$

Every term except the one for the observed token vanishes because its target value is zero. Therefore, sequence negative log-likelihood is exactly the sum of the next-token cross-entropies. Minimizing one minimizes the other. In a corpus, training averages or sums the same terms over all sequences and positions.

The factorization does not prescribe an architecture. A [[recurrent-neural-networks|recurrent network]] processes each known prefix one step at a time. A [[transformer]] decoder uses a causal mask in its [[attention]] (see [[multi-head-attention]]) and [[transformer#training-teacher-forcing|teacher forcing]] to compute the losses for all positions in parallel.

## The output layer

To produce a conditional distribution, a neural language model first represents the relevant context with a hidden vector $\mathbf{h}_i \in \mathbb{R}^d$, where $d$ is the hidden dimension. An RNN uses its recurrent state for $\mathbf{h}_i$. A Transformer decoder produces it through masked self-attention over the prefix.

For a standard token-predicting model, projecting this vector onto the vocabulary with an unembedding matrix $\mathbf{W}_u \in \mathbb{R}^{V \times d}$, where $V$ is the vocabulary size, and applying a softmax gives the next-token distribution:

$$
p(s_i \mid s_{<i}) = \mathrm{softmax}(\mathbf{W}_u \mathbf{h}_i).
$$

Each row of $\mathbf{W}_u$ is a vector for one vocabulary token, so a token's [[logits|logit]] is the dot product of the hidden state with that token's row. This output layer scores the state against every item in the tokenizer's vocabulary. The same construction can sit on an RNN, a Transformer, or another architecture. Masked language models apply a vocabulary projection at the corrupted positions, while a downstream classifier can instead use an output head whose entries are task labels rather than tokens.

When the input and output vocabularies and dimensions match, **weight tying** reuses the input [[word-embeddings|embedding matrix]] $\mathbf{E} \in \mathbb{R}^{V \times d}$ as this unembedding, setting $\mathbf{W}_u = \mathbf{E}$, as GPT-2 does. The same vector that represents a token on the way in then measures affinity for it on the way out. Because $V$ is large (about 50,000 for GPT-2), this folds the two largest parameter tables into one and saves a substantial fraction of the model's parameters.

![A token-predicting model multiplies its hidden vector by the embedding matrix to score it against every token in the vocabulary.|460](../../../assets/language-modeling/output-projection.png)

Turning this stream of distributions into actual text is decoding, either by search ([[beam-search]]) or by [[sampling]].

## Perplexity

For an autoregressive language model, **perplexity** is the exponential of the average negative log-likelihood per token. If

$$
\overline{\mathcal{L}}_{\mathrm{NLL}}
= -\frac{1}{n}\sum_{i=1}^{n}\log p_{\theta}(s_i \mid s_{<i}),
$$

then

$$
\mathrm{PPL} = \exp\!\left(\overline{\mathcal{L}}_{\mathrm{NLL}}\right).
$$

Perplexity therefore contains no new training criterion. It puts the same average next-token loss onto a more intuitive multiplicative scale. Writing $p_i=p_{\theta}(s_i \mid s_{<i})$ makes this interpretation explicit:

$$
\begin{aligned}
\mathrm{PPL}
&= \exp\!\left(-\frac{1}{n}\log \prod_{i=1}^{n}p_i\right) \\
&= \frac{1}{\left(\prod_{i=1}^{n}p_i\right)^{1/n}}.
\end{aligned}
$$

The denominator is the geometric mean probability that the model assigned to the tokens that actually occurred. A lower perplexity means a higher average probability for the correct next tokens.

:::example From token probabilities to perplexity
Suppose the model assigns probabilities $1/2$, $1/4$, and $1/8$ to the three tokens that actually occur. Their geometric mean is

$$
\left(\frac{1}{2}\times\frac{1}{4}\times\frac{1}{8}\right)^{1/3}
= \left(\frac{1}{64}\right)^{1/3}
= \frac{1}{4}.
$$

The perplexity is its reciprocal, $4$. The model performed as if it had faced four equally likely choices at each position and selected the observed one. If it had assigned probability $1/20$ to every observed token, its perplexity would be $20$.
:::

### Relation to entropy and uncertainty

The entropy connection appears when the test text is viewed as samples from a true next-token distribution. For a fixed context $\mathbf{c}$, let $q(v\mid\mathbf{c})$ be the true probability of next token $v$, and let $p_{\theta}(v\mid\mathbf{c})$ be the model's prediction. The model's expected negative log-likelihood is the **cross-entropy**

$$
H(q,p_{\theta})
= -\sum_{v\in\mathcal{V}}q(v\mid\mathbf{c})\log p_{\theta}(v\mid\mathbf{c}).
$$

Cross-entropy separates into two parts:

$$
H(q,p_{\theta})
= H(q) + D_{\mathrm{KL}}(q\mathbin{\|}p_{\theta}).
$$

The entropy $H(q)$ is the uncertainty inherent in what people may write next. The Kullback-Leibler divergence $D_{\mathrm{KL}}(q\mathbin{\|}p_{\theta})$ is the extra loss caused by the model differing from that true distribution. Since this divergence cannot be negative, the expected negative log-likelihood is minimized when $p_{\theta}=q$. At that point the cross-entropy equals the true entropy, and perplexity is $\exp(H(q))$, the effective number of equally likely next-token choices.

This makes “lower perplexity means less uncertainty” a useful intuition, with one important qualification. Perplexity measures probability assigned to the tokens that actually occurred. The model's own entropy,

$$
H(p_{\theta})
= -\sum_{v\in\mathcal{V}}p_{\theta}(v\mid\mathbf{c})\log p_{\theta}(v\mid\mathbf{c}),
$$

measures how spread out its prediction is before the outcome is known. A model can have low entropy because it is extremely confident, yet have terrible perplexity if it is confidently wrong. Low perplexity means the model was both confident enough and aligned with the observed text.

Per-token perplexities are comparable only when models use the same tokenizer and evaluation data. Changing the tokenization changes both the prediction units and the number of terms being averaged.

## Self-supervised pretraining

Language modeling can be the final task, but it can also serve as a proxy task for [[transfer-learning|pretraining]]. It is **self-supervised** because the training targets come from the text itself, so no human has to label each example.

![Self-supervision from raw text: sliding a window across running text turns each position into a training example, its context as input and the following word as the label, so the labels are read straight from the corpus with no human annotation.|560](../../../assets/language-modeling/sliding-window-dataset.png)

Autoregressive prediction is one such objective, not an alternative to self-supervision. Other objectives change which tokens the model predicts and which context it may use:

- **Causal (left-to-right) LM.** Predict $s_i$ from its left context $s_{<i}$ only, the autoregressive factorization above. It supports generation and underlies [[gpt|GPT]].
- **Masked LM (MLM).** Corrupt a fraction of the tokens and predict them from the rest of the sequence at once, maximizing $\sum_{i \in \mathcal{M}} \log p(s_i \mid \mathbf{s}_{\setminus \mathcal{M}})$ over the masked set $\mathcal{M}$. This trades the ability to generate for genuinely bidirectional context and is the objective of [[bert|BERT]].
- **Bidirectional LM.** Train a separate forward and backward causal LM and combine their states, the approach used by [[contextualized-word-embeddings|ELMo]]. Each direction remains autoregressive, but their representations jointly contain left and right context.
- **Span corruption (text infilling).** Mask contiguous spans and train an encoder-decoder to generate the missing text, the objective of [[transfer-learning#text-to-text-t5|T5]].

These are pretraining objectives, not downstream tasks. Their purpose is to make the model learn reusable parameters and representations from a large unlabeled corpus. A pretrained model can then transfer in several ways: freeze it and train a task-specific head, finetune some or all of its weights on labeled examples, or condition a generative model with instructions and examples in a prompt. Translation, summarization, classification, and question answering are downstream tasks that can use the resulting model.

The pretraining objective shapes what transfers naturally. A causal decoder can generate text directly, a masked or bidirectional encoder supplies representations for tasks that read a complete input, and an encoder-decoder naturally maps one sequence to another. These objectives often use cross-entropy over tokens, but they expose the model to different context and do not produce interchangeable capabilities.

## Downstream tasks as conditional language modeling

One way to reuse a pretrained generative model is to express the downstream task itself as conditional language modeling. Many supervised problems can be written as predicting output text from input text, $p(\mathrm{output} \mid \mathrm{input})$. A general system should also condition on which task to perform, $p(\mathrm{output} \mid \mathrm{input}, \mathrm{task})$. The task, input, and output can all be represented as text. Translation, for example, becomes an instruction and a source sentence followed by a target sentence.

During supervised finetuning, the model learns $p(\mathrm{output} \mid \mathrm{input}, \mathrm{task})$ by applying its next-token loss to the output text. This is transfer learning because pretraining supplies the starting parameters and finetuning adapts them to the target task. It also avoids a separate output format and architecture for every task, although a classification model with a label-specific head remains a valid alternative.

The key observation behind [[gpt2-2019]] is that a model trained on sufficiently broad text may learn some of these conditional patterns during pretraining itself. A prompt can then specify the task and input, and the frozen model can attempt the output as an ordinary continuation, without task-specific gradient updates. GPT-2's zero-shot translation, question answering, and summarization were limited, but they improved with model scale. This prompted setting and supervised text-to-text finetuning use the same conditional interface, while differing in whether the downstream examples update the model's weights.
