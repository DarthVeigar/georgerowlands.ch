---
title: Prompting
type: concept
created: 2026-07-14
updated: 2026-07-15
tags: [generative, transformer]
status: draft
sources: ["src:c60e7e643b"]
---

# Prompting

**Prompting**, also called **in-context learning**, is the simplest way to steer a language model: augment the context with instructions, a template, or worked examples, and let the model condition on them when predicting continuations. It applies no hard constraint, it asks the model nicely to cooperate, and it changes nothing about the weights. It rose to prominence with [[gpt|GPT-3]], which could perform many tasks from a few in-context examples with no gradient updates ([Brown et al. 2020](https://arxiv.org/abs/2005.14165)).

## Prompting as a change of scoring function

In the [[language-modeling#decoding-as-an-algorithm-plus-a-scoring-function|decoding taxonomy]] (algorithm plus scoring function), prompting is a change to the **scoring function**: it replaces the model's plain next-token distribution with one conditioned on a prompt $\mathbf{x}$,

$$
s(\mathbf{y}_{<t}, y) = p_{\mathrm{SM}}(y \mid \mathbf{y}_{<t}) \quad\longrightarrow\quad s(\mathbf{y}_{<t}, y) = p_{\mathrm{SM}}(y \mid \mathbf{y}_{<t}, \mathbf{x}).
$$

The prompt is just more conditioning context, prepended to whatever is generated. That is why prompting composes freely with the sampling algorithms and adapters in [[sampling-adapters]]: it reshapes the distribution being sampled, upstream of temperature or truncation.

## Why prompting works

The mechanism is that **context lowers [[entropy]]** for the token decisions that matter. On its own, "The capital of Canada is \_\_\_" is a fairly high-entropy step (many grammatical continuations: "Ottawa", "located", "in", ...). Prepend one example, "The capital of Germany is Berlin. The capital of Canada is \_\_\_", and most of those continuations become implausible: the distribution collapses onto "Ottawa".

![Without a prompt, "The capital of Canada is \_\_\_" has many plausible continuations (high entropy), while prepending "The capital of Germany is Berlin." concentrates the distribution on "Ottawa" (low entropy).|560](../../../assets/prompting/prompting-lowers-entropy.svg)

The same move turns an open-ended model into a task solver by casting the task as a low-entropy continuation: "French: J'aime vim / English: \_\_\_" elicits a translation; "... TL;DR: \_\_\_" elicits a summary. Prompting does not add knowledge, it narrows the model onto the part of its distribution that already answers the task.

## Downstream tasks as conditional language modeling

Let $\mathbf{y}_{\mathrm{in}}$ be an input string and $\mathbf{y}_{\mathrm{out}}$ an output string. A downstream task can be represented by a conditional distribution over complete outputs:

$$
p_{\mathrm{task}}
(\mathbf{y}_{\mathrm{out}}
\mid
\mathbf{y}_{\mathrm{in}},\mathrm{task}).
$$

For a generative model, the task description and input become part of the prefix. The same [[language-modeling#sequence-models-and-language-models|sequence model]] then factorizes the output distribution token by token. Translation, for example, becomes an instruction and source string followed by a target-language continuation.

Prompting and supervised fine-tuning obtain this conditional behavior in different ways. A prompt places the task description, demonstrations, and input in the context while leaving the model parameters fixed. Supervised fine-tuning applies next-token loss to $\mathbf{y}_{\mathrm{out}}$ and changes the parameters so that the desired conditional behavior becomes more likely. A classifier with a label-specific output head remains an alternative when the output is not naturally text.

The key observation behind [[gpt2-2019]] is that a model trained on sufficiently broad text may learn some task patterns during pretraining itself. A prompt can specify the task and input, and the frozen model can attempt the output as an ordinary continuation without task-specific gradient updates. GPT-2's zero-shot translation, question answering, and summarization were limited, but they improved with model scale.

## Kinds of prompting

- **Demonstrations (few-shot).** Concatenate input-output pairs and let the model infer the pattern, then complete a final input. Many seemingly arbitrary choices, the order of examples, the connector symbols, the label wording, can swing accuracy substantially ([Zhao et al. 2021](https://arxiv.org/abs/2102.09690)).
- **Learned / soft prompts (prompt tuning).** Rather than write the prompt in words, train a small set of continuous "prompt" vectors prepended to the input while the model stays frozen ([Lester et al. 2021](https://arxiv.org/abs/2104.08691)). This is lightweight fine-tuning and closely related to [[prefix-tuning]]. The cost is interpretability, since the tuned context is not a natural-language string.
- **Chain-of-thought.** For multi-step or algorithmic tasks, prompt the model to "reason through" intermediate steps before the answer, which markedly improves accuracy ([Wei et al. 2022](https://arxiv.org/abs/2201.11903)). Writing the exemplar reasoning traces is the main cost. Sampling many chains and voting (self-consistency) builds directly on this, one of the [[language-modeling#sequence-level-methods|sequence-level methods]].

## Limits

Prompting is not a guarantee. Asking for "5 short sentences" may yield a long answer, and asking a model to avoid unsafe content may not stop it. Because the prompt only *tilts* the distribution rather than constraining it, hard requirements (valid JSON, a grammar, a guaranteed attribute) call for the stronger machinery of [[controlled-generation]], and durable behavior changes call for fine-tuning such as [[instruction-tuning]].
