---
title: Instruction tuning
type: concept
created: 2026-07-14
updated: 2026-07-27
tags: [training, generative, transformer]
status: draft
sources: ["src:c60e7e643b"]
---

# Instruction tuning

A base [[language-modeling|language model]] is pretrained on diverse text, so many kinds of continuation remain plausible. Prompted with "Give me a short list of sea creatures.", it might continue with an answer, but it might also continue the *instruction*, because both patterns occur in ordinary text. **Instruction tuning** and **reinforcement learning from human feedback (RLHF)** are fine-tuning stages that reshape this distribution toward assistant-like responses. Unlike the inference-time levers ([[prompting]], [[sampling-adapters]], [[controlled-generation]]), they change the weights, so they are more powerful but resource-intensive. They often concentrate probability on a narrower family of responses, but lower entropy is a tendency rather than their definition or a universal guarantee.

## Instruction tuning: supervised fine-tuning

**Instruction tuning** is ordinary supervised fine-tuning ([[transfer-learning]]) on a dataset of instruction-answer pairs: the same next-token cross-entropy loss as pretraining, but on curated `(instruction, response)` examples ([Wei et al. 2021](https://arxiv.org/abs/2109.01652)). It does two things:

- **Specifies the format.** After tuning, the model knows that an instruction should be followed by an *answer*, not by more instructions. It no longer needs a few-shot [[prompting|prompt]] to infer that it is in "assistant" mode.
- **Concentrates the response format.** The instruction-answer distribution is narrower than general web text, so the fine-tuned model puts more mass on direct answers. Whether entropy falls for every prompt is an empirical question.

This is still just maximum-likelihood on a different corpus. Its ceiling is the quality of the demonstration data: the model learns to imitate the responses it was shown.

## RLHF: learning from preferences

Demonstrations are expensive and cannot easily express "this answer is better than that one". **Reinforcement learning from human feedback (RLHF)** instead learns a **reward model** $r(\mathbf{y})$ from human preference comparisons, then optimizes the language model so its samples score highly under $r$ ([Ouyang et al. 2022](https://arxiv.org/abs/2203.02155), InstructGPT). The reward model is the same object used to re-rank in [[language-modeling#sequence-level-methods|best-of-N]]; RLHF folds it into training rather than applying it once at inference.

Two points recur in the tutorial framing:

- **It reshapes toward preferred generations**, mitigating bad behavior and emphasizing good, and is speculated to reduce entropy further (a preferred answer is chosen over many acceptable ones).
- **It must regularize back to the instruction-tuned model** to avoid **mode collapse**: pure reward maximization would concentrate all mass on a few high-reward strings, so successful methods add a KL penalty keeping the policy close to the SFT model.

## How the stages compose

Read through the [[entropy]] lens, the usual trend is a sequence of distribution-narrowing steps: pretraining gives a broad distribution over text, instruction tuning shifts mass toward answers, RLHF shifts it toward *preferred* answers, and inference-time methods constrain it further per request. This is a useful picture of the intended effect, not a monotonicity guarantee for every prompt. A second caveat is that many sampling adapters and controlled-generation methods were developed on smaller base models, so their behavior can change when applied to instruction-tuned models that already follow prompts strongly.
