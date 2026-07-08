---
title: Language modeling
type: concept
created: 2026-06-19
updated: 2026-06-19
tags: [generative, training, transformer]
status: draft
sources: ["[[gpt2-2019]]"]
---

# Language modeling

A language model estimates a probability distribution over sequences of tokens. Because language has a natural left-to-right order, it is standard to factor the joint probability of a sequence $\mathbf{x} = (s_1, \dots, s_n)$ into a product of next-token conditionals:

$$
p(\mathbf{x}) = \prod_{i=1}^{n} p(s_i \mid s_1, \dots, s_{i-1}).
$$

This autoregressive factorization is exact, and it makes both training and sampling tractable: the model only ever has to predict the next token given the tokens before it. Training minimizes the negative log-likelihood of real text under this product, which is equivalent to predicting each next token. A [[transformer]] decoder computes all of these conditionals in parallel during training by using a causal mask in its [[attention]] (see [[multi-head-attention]]).

## Perplexity

Quality is usually reported as perplexity, the exponentiated average negative log-likelihood per token:

$$
\mathrm{PPL} = \exp\!\left(-\frac{1}{n}\sum_{i=1}^{n} \log p(s_i \mid s_{<i})\right).
$$

Lower is better.

:::note Perplexity as a branching factor
Perplexity is roughly the model's average branching factor: how many equally likely tokens it is effectively choosing among at each step. A perplexity of 20 means the model is, on average, as uncertain as if it were guessing uniformly among 20 words.
:::

## Tasks as conditional language modeling

Many supervised problems can be written as predicting output text from input text, $p(\mathrm{output} \mid \mathrm{input})$. A general system should also condition on which task to perform, $p(\mathrm{output} \mid \mathrm{input}, \mathrm{task})$. Both inputs and the task can be expressed in the same stream of tokens, for example by phrasing a translation example or a question directly in natural language.

The key observation behind [[gpt2-2019]] is that a plain language model trained on enough diverse text already learns to do this. The supervised objective for a task is the same next-token objective evaluated on a subset of the sequence, so a model that fits the data well enough begins to perform tasks zero-shot, with no task-specific training or architecture. GPT-2 showed this capacity grows smoothly with model size. The token vocabulary such a model predicts over is set by its tokenizer, typically [[byte-pair-encoding]].
