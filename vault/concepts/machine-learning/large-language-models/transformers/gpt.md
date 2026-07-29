---
title: GPT
type: concept
created: 2026-07-08
updated: 2026-07-29
tags: [transformer, generative, training]
status: draft
sources: ["src:d44d17cb61", "src:7be2edb99d", "[[gpt1-2018]]", "[[gpt2-2019]]", "[[instructgpt-2022]]", "src:d124aefb6f", "src:e99b21bf44"]
---

# GPT

The **GPT** series (Generative Pretrained Transformer, OpenAI) is the decoder branch of [[transfer-learning|transfer learning]]. Each model is a decoder-only [[transformer]] pretrained with the ordinary [[language-modeling|next-token prediction]] objective,

$$
-\frac{1}{T}\sum_{i} \log P(c_i \mid c_1, \dots, c_{i-1}),
$$

using [[multi-head-attention|masked self-attention]] so each position sees only the tokens before it. Being generative, the same pretrained model can both produce text and, increasingly, perform tasks. The story of the series is what happens as this one recipe is scaled up.

![A GPT model is a stack of decoder blocks; each of the up-to-1024 input positions flows through the stack along its own path.|560](../../../../assets/gpt/decoder-only-stack.png)

## GPT-1: pretrain then finetune

GPT-1 ([[gpt1-2018|Radford et al. 2018]]) established the two-stage template: pretrain the decoder on a large corpus by next-token prediction, then **finetune** on each target task with a small linear head on top of the final token's representation.

The trick for finetuning is to reformat every task as a single token sequence the pretrained decoder can read, wrapped in special delimiters (a start token, delimiters between parts, and an extract token whose output feeds the classifier):

- **Classification:** `[Start] text [Extract]`.
- **Entailment:** `[Start] premise [Delim] hypothesis [Extract]`.
- **Similarity:** run both orderings of the two sentences and combine.
- **Multiple choice:** score each answer as `[Start] context [Delim] answer [Extract]` and softmax over the options.

![The OpenAI transformer's input transformations: classification, entailment, similarity, and multiple choice are each serialized into one delimited token sequence so the same pretrained decoder plus a linear head can handle them all.|560](../../../../assets/gpt/openai-input-transformations.png)

**From representation to output.** The delimiters are only half the story; the other half is what happens to the decoder's output. Run the reformatted sequence $x^1,\dots,x^m$ (ending in the extract token at position $m$) through the pretrained decoder and read off its **final-layer hidden state at that last position**, $\mathbf{h} \in \mathbb{R}^{d}$, where $d$ is the model width. This one vector is the sequence's summary, because masked self-attention lets the last token attend to everything before it. A single added linear layer $\mathbf{W}_y$ turns $\mathbf{h}$ into logits, and a softmax turns those into a distribution over the label set $\mathcal{Y}$:

$$
P(y \mid x^1,\dots,x^m) = \operatorname{softmax}\!\big(\mathbf{h}\,\mathbf{W}_y\big), \qquad \mathbf{W}_y \in \mathbb{R}^{d \times |\mathcal{Y}|}.
$$

Finetuning maximizes $\log P(y \mid \mathbf{x})$ over the labeled set. **Classification** and **entailment** use this equation directly: the two-class or three-class label is read straight from the softmax, and the tasks differ only in how the sequence was assembled (one span, versus premise and hypothesis joined by the delimiter). The remaining two task types reuse the very same head with a small twist.

**Similarity** has no natural sentence order, so both orderings are encoded independently, giving two extract-token states $\mathbf{h}_{AB}$ and $\mathbf{h}_{BA}$. They are added element-wise before the head, which makes the score symmetric in the two sentences:

$$
P(y \mid A, B) = \operatorname{softmax}\!\big((\mathbf{h}_{AB} + \mathbf{h}_{BA})\,\mathbf{W}_y\big).
$$

**Multiple choice** has a per-example label set rather than a fixed one. For a context $z$ (document plus question) and $K$ candidate answers $a_1,\dots,a_K$, each candidate is packed into its own sequence `[Start] z [Delim] a_k [Extract]` and encoded separately. Now the head $\mathbf{w}_y \in \mathbb{R}^{d}$ collapses each candidate's state $\mathbf{h}_k$ to a single scalar score, and the softmax runs **across candidates** instead of across a fixed label vocabulary:

$$
s_k = \mathbf{h}_k^{\top}\mathbf{w}_y \in \mathbb{R}, \qquad P(a_k \mid z) = \frac{e^{\,s_k}}{\sum_{j=1}^{K} e^{\,s_j}} .
$$

Training then maximizes the log-probability of the correct answer. The pattern throughout is the same: the pretrained decoder produces one summary vector, and a single linear layer projects it either to class logits or to a per-candidate score.

Because the only new parameters are that linear head, almost all the task's capability comes from what pretraining already learned. Fine-tuning also keeps the language-model objective as an auxiliary term, $L = L_{\text{task}} + \lambda L_{\text{LM}}$, which improves generalization and speeds convergence. Ablations make the point that pretraining is the load-bearing part: training the same decoder on the tasks with no pretraining costs about 15% average score, and swapping the Transformer for an LSTM loses several points more. GPT-1 even noticed that, with no finetuning at all, the pretrained model could already do some tasks through simple heuristics, and that this zero-shot ability grew with pretraining, the observation GPT-2 would scale up.

Those heuristics are worth naming because they show what "task as language modeling" meant before prompting became explicit. For acceptability, GPT-1 scored a sentence by its average token log-probability and thresholded it. For sentiment, it appended a cue like "very" and compared the restricted next-token probabilities of "positive" and "negative". For multiple-choice reading comprehension, it chose the answer whose full text received the highest average log-probability given the document and question. These are crude probes, but their steady improvement during pretraining was an early sign that a generative model was learning task-relevant structure before any supervised head touched it.

## GPT-2: zero-shot from scale

GPT-2 ([[gpt2-2019|Radford et al. 2019]]) keeps the GPT-1 decoder but removes the supervised finetuning step from the story. It trains a family of models up to 1.5B parameters on WebText, a 40 GB corpus of web pages gathered from upvoted Reddit outbound links, and evaluates tasks by turning them into prompts.

![The four GPT-2 sizes differ only in how many decoder blocks are stacked (12 to 48) and the model width (768 to 1600).|560](../../../../assets/gpt/gpt2-sizes.png)

Compared with GPT-1, the engineering changes are modest: byte-level [[byte-pair-encoding]], a 1024-token context window, pre-norm [[layer-normalization]], and scaled residual initialization. The conceptual change is larger. A task can be another piece of text in the context: a prompt ending in `A:` invites an answer, `TL;DR:` invites a summary, and example translation pairs invite the next translation.

The paper's zero-shot results are mixed but revealing. LAMBADA accuracy reaches 63.24%, CoQA reaches 55 F1 without the supervised training set, and Natural Questions remains only 4.1% exact match despite useful confidence calibration. Performance rises smoothly with model size across the paper's scaling plots, while failures on summarization, translation, and open-domain QA show that fluent continuation is not the same as robust task competence.

GPT-2 also makes the data and evaluation caveats explicit. WebText contains naturally occurring task demonstrations, so zero-shot transfer is partly learned imitation of text patterns on the web. The paper checks benchmark overlap with 8-gram Bloom filters and finds memorization is not the main source of the headline scores, though generated samples can repeat long strings when the prompt strongly induces them. See [[gpt2-2019]] for the full table and figure pass.

## GPT-3: in-context learning

GPT-3 (2020) scaled again, to 175 billion parameters, about 100 times the largest GPT-2, and exhibits strong **in-context learning**: it can pick up a task from the prompt itself, with no gradient updates. You append a task description and a few worked demonstrations to the input, and the model produces the answer by autoregressively continuing the pattern. The number of demonstrations names the setting:

- **Zero-shot:** only a task description, then the prompt.
- **One-shot:** the description plus a single example.
- **Few-shot:** the description plus a handful of examples.

![In-context learning: the task description and zero, one, or a few demonstrations are placed in the prompt itself, and the model answers by continuing the pattern. No gradient updates are performed.](../../../../assets/gpt/in-context-learning.png)

The contrast with finetuning is the key point. Traditional finetuning performs repeated **gradient updates** on task examples, permanently changing the model's weights. In-context learning changes **nothing**: the demonstrations live only in the prompt for that one query, and the same frozen model handles the next task from a different prompt. This reframes "train a model for a task" as "condition a general model with a prompt", the prompting paradigm that later models leaned on heavily.

## From GPT-3 to ChatGPT

GPT-3 showed that a base language model could perform many tasks through prompting, but it did not reliably behave like an assistant. [[instructgpt-2022|InstructGPT]] addressed this through post-training rather than a new base-model generation. Starting from GPT-3 checkpoints, [[instruction-tuning|supervised fine-tuning]] taught the model to answer instructions, then [[preference-learning#rlhf|RLHF]] moved it toward responses that human labelers preferred. The result that a 1.3B InstructGPT model was preferred to the 175B GPT-3 baseline showed how much useful behavior could be elicited through human feedback rather than scale alone.

This training recipe led directly into ChatGPT. In November 2022, [OpenAI described ChatGPT as a sibling of InstructGPT](https://openai.com/index/chatgpt/), trained with the same broad method but adapted to dialogue. Human trainers wrote conversations, ranked alternative replies, and the resulting reward model was used with [[proximal-policy-optimization|PPO]]. ChatGPT began from a model in the GPT-3.5 series rather than from one of the GPT-3 checkpoints used in the InstructGPT paper.

[OpenAI says that the GPT-3.5 model used for ChatGPT finished training in early 2022](https://openai.com/index/chatgpt/), but does not say whether its pretraining continued from GPT-3 weights or began from a fresh initialization. The numbered name alone therefore does not establish the checkpoint lineage.

For GPT-4, [OpenAI describes GPT-3.5 as a test run of its rebuilt training system and GPT-4 as a separate training run](https://openai.com/index/gpt-4-research/). The [GPT-4 technical report](https://cdn.openai.com/papers/gpt-4.pdf) says that a GPT-4 base model was pretrained and then post-trained with RLHF, but deliberately withholds further training details. The public evidence therefore supports calling GPT-4 a new pretraining run. It does not establish whether its initial weights were fresh or inherited from GPT-3.5.
