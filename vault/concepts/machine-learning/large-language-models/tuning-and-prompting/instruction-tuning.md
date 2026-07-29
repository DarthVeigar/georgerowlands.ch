---
title: Instruction tuning
type: concept
created: 2026-07-14
updated: 2026-07-29
tags: [training, generative, transformer]
status: draft
sources: ["src:c60e7e643b"]
---

# Instruction tuning

A base [[language-modeling|language model]] is pretrained on diverse text, so many kinds of continuation remain plausible. Prompted with "Give me a short list of sea creatures.", it might continue with an answer, but it might also continue the *instruction*, because both patterns occur in ordinary text. **Instruction tuning** and **[[preference-learning#rlhf|reinforcement learning from human feedback (RLHF)]]** are fine-tuning stages that reshape this distribution toward assistant-like responses. Unlike the inference-time levers ([[prompting]], [[sampling-adapters]], [[controlled-generation]]), they change the weights, so they are more powerful but resource-intensive. They often concentrate probability on a narrower family of responses, but lower entropy is a tendency rather than their definition or a universal guarantee.

## Instruction tuning: supervised fine-tuning

**Instruction tuning** is ordinary supervised fine-tuning ([[transfer-learning]]) on a dataset of instruction-answer pairs: the same next-token cross-entropy loss as pretraining, but on curated `(instruction, response)` examples ([Wei et al. 2021](https://arxiv.org/abs/2109.01652)). It does two things:

- **Specifies the format.** After tuning, the model knows that an instruction should be followed by an *answer*, not by more instructions. It no longer needs a few-shot [[prompting|prompt]] to infer that it is in "assistant" mode.
- **Concentrates the response format.** The instruction-answer distribution is narrower than general web text, so the fine-tuned model puts more mass on direct answers. Whether entropy falls for every prompt is an empirical question.

This is still just maximum-likelihood on a different corpus. Its ceiling is the quality of the demonstration data: the model learns to imitate the responses it was shown.

## RLHF: learning from preferences

Demonstrations are expensive and cannot easily express "this answer is better than that one". **Reinforcement learning from human feedback (RLHF)** uses comparisons to learn which responses people prefer, then adjusts the language model toward those responses. The usual pipeline begins with the instruction-tuned model, trains a reward model from pairwise comparisons, and optimizes the policy under a KL penalty that keeps it near the supervised reference ([Ouyang et al. 2022](https://arxiv.org/abs/2203.02155)).

The full [[preference-learning]] page develops the Bradley–Terry comparison model, the reward-model loss, KL-regularized policy optimization with [[proximal-policy-optimization|PPO]], and direct preference optimization. Here, the important point is how the stages compose: instruction tuning teaches the broad response format, while preference learning reweights possible responses according to comparative judgments.

## How the stages compose

Read through the [[entropy]] lens, the usual trend is a sequence of distribution-narrowing steps: pretraining gives a broad distribution over text, instruction tuning shifts mass toward answers, RLHF shifts it toward *preferred* answers, and inference-time methods constrain it further per request. This is a useful picture of the intended effect, not a monotonicity guarantee for every prompt. A second caveat is that many sampling adapters and controlled-generation methods were developed on smaller base models, so their behavior can change when applied to instruction-tuned models that already follow prompts strongly.
