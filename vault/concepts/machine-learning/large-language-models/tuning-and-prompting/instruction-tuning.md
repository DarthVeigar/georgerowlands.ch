---
title: Instruction tuning
type: concept
created: 2026-07-14
updated: 2026-07-29
tags: [training, generative, transformer]
status: mature
sources: ["src:c60e7e643b", "src:4d795014c6", "src:d44d17cb61", "[[instructgpt-2022]]"]
---

# Instruction tuning

A base [[language-modeling|language model]] is pretrained to continue text from a broad distribution. Prompted with "Give me a short list of sea creatures.", it might answer the request, but it might also continue the instruction, imitate a web page containing similar text, or produce some other plausible continuation. Pretraining teaches what text is likely. It does not by itself specify that the model should act as an assistant.

**Instruction tuning** uses supervised instruction-response demonstrations to make the desired interaction pattern likely. **[[preference-learning#rlhf|Reinforcement learning from human feedback (RLHF)]]** can then refine which valid responses people prefer. Unlike inference-time controls such as [[prompting]], [[sampling-adapters]], and [[controlled-generation]], these stages change the model's weights.

## Supervised fine-tuning

Let

$$
\mathcal{D}_{\mathrm{SFT}}
=
\left\{
(\mathbf{x}^{(i)},\mathbf{y}^{(i)})
\right\}_{i=1}^{N}
$$

be a dataset of instructions $\mathbf{x}^{(i)}$ and demonstration responses $\mathbf{y}^{(i)}$. Supervised fine-tuning, or **SFT**, minimizes the same next-token [[maximum-likelihood-estimation|negative log-likelihood]] used in pretraining:

$$
L_{\mathrm{SFT}}(\boldsymbol{\theta})
=
-
\frac{1}{N}
\sum_{i=1}^{N}
\sum_{t=1}^{T_i}
\log
\pi_{\boldsymbol{\theta}}
\left(
y_t^{(i)}
\mid
\mathbf{x}^{(i)},\mathbf{y}_{<t}^{(i)}
\right),
$$

where $\pi_{\boldsymbol{\theta}}$ is the language model and $T_i$ is the length of the demonstration response. The model is not given a new kind of loss. It is given a more specific distribution of text to imitate.

This changes the model in two related ways:

- **It specifies the interaction format.** An instruction should be followed by an answer rather than another instruction or an unrelated continuation. A few-shot prompt is no longer required merely to establish "assistant mode."
- **It concentrates probability on demonstrated responses.** The instruction-response corpus is narrower than general web text, so direct answers receive more probability. This often lowers response entropy, but that is a tendency rather than the definition of instruction tuning or a guarantee for every prompt.

The ceiling of SFT is the demonstration data. It can imitate responses that are present or generalize from their structure, but it has no direct signal that one plausible answer would be preferred over another unless that distinction is reflected in which demonstrations were selected.

:::example Continuation versus instruction following
Suppose the prompt is:

> Translate "the house" into French.

A base language model may assign probability to both `la maison` and continuations such as `Then translate "the car" into Spanish.` Both resemble text found in documents containing language exercises.

An SFT dataset repeatedly pairs instructions with completed answers. The loss increases the probability of `la maison` in this interaction format. The model is not learning what translation means from scratch. It is learning which of its possible continuations the assistant convention calls for.
:::

## Which instruction distribution?

"Instruction tuning" names the format of supervision, not one fixed dataset. The source of the instructions determines what the model learns to handle.

Early instruction-tuning collections such as FLAN and T0 converted many academic NLP datasets into natural-language templates. A template maps a dataset's fields into an instruction and target response. Several templates can express the same underlying task in different words. This reduces reliance on one fixed prompt as the task identifier.

The phrase **unseen task** is stronger than an unseen example. To test task generalization, an evaluation task, or an entire related task cluster, must be absent from the instruction-tuning mixture. Holding out examples while training on other examples from the same dataset would test ordinary within-task generalization instead.

Training over many described tasks improved zero-shot transfer to unseen tasks, but the original FLAN scaling experiment also exposed a boundary. Instruction tuning underperformed the untuned model at 0.4B, 2B, and 8B parameters, then produced large gains at 68B and 137B. These are results for one model family, task mixture, and evaluation, not universal size thresholds. They show that instructions organize capabilities the model can support. They do not create unlimited task competence independently of model capacity and data.

The [[instructgpt-2022|InstructGPT]] study asked a different question: what happens when demonstrations are built from instructions that people submit to a deployed language-model API?

Its SFT set contained 12,725 prompts, including 11,295 written by labelers and 1,430 submitted by customers. The API distribution contained many open-ended generation, brainstorming, rewriting, summarization, and question-answering requests. On that distribution, the paper's SFT model received higher labeler ratings than GPT-3 models fine-tuned on FLAN and T0. This does not make deployment data universally better. It shows that an instruction-tuned model inherits the task distribution represented by its instruction corpus, so evaluation should match the uses the tuning data was meant to support.

## What SFT contributed in InstructGPT

The InstructGPT results separate the gains from prompting, SFT, and preference learning. A carefully written few-shot prompt already improves GPT-3. SFT produces a larger step because the instruction-following behavior is stored in the weights rather than reconstructed in every prompt. PPO against human preferences then produces another step.

![Human preference scores improve from GPT-3, to prompted GPT-3, to supervised fine-tuning, and finally to PPO and PPO with a pretraining mix.|700](../../../../assets/instructgpt-2022/preference-over-sft.png)

This separation matters for interpreting RLHF. The final InstructGPT policy does not learn assistant behavior from a scalar reward starting from raw GPT-3. It begins from an SFT policy that can already follow instructions and that later serves as the reference policy. Preference learning then redistributes probability within and around that learned response distribution.

The paper also found that the 1.3B-parameter InstructGPT model was preferred to the 175B-parameter GPT-3 baseline. The safe interpretation is about behavior on the evaluated user-prompt distribution. Human data elicited and steered useful behavior more effectively than scale alone. It does not imply that the smaller model possessed every capability of the larger base model.

## How instruction tuning and preference learning compose

The two stages answer different supervision questions:

| Stage | Supervision | What it primarily teaches |
| --- | --- | --- |
| Pretraining | Predict the next token in broad text | Language, knowledge, and general capabilities |
| Instruction tuning | Imitate a demonstrated answer | What an answer to an instruction looks like |
| Preference learning | Prefer one sampled answer over another | Which answers better satisfy the evaluation criteria |

Read through the [[entropy]] lens, the usual trend is a sequence of distribution-narrowing steps. Pretraining gives a broad distribution over text, instruction tuning shifts mass toward answers, RLHF shifts it toward preferred answers, and inference-time methods constrain it for a particular request. This is an intuition for the intended effect, not a theorem that entropy decreases monotonically for every prompt.

The distinction also explains why instruction tuning remains necessary in an RLHF pipeline. Comparisons are information-efficient for relative quality, but demonstrations establish a competent initial policy and a useful response format. Starting preference optimization from that policy reduces the search problem and gives the KL penalty a meaningful reference. The [[preference-learning]] page develops the grouped ranking loss, reward model, [[proximal-policy-optimization|PPO]] objective, alignment tax, and direct preference optimization in detail.
