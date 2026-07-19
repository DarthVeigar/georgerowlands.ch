---
title: Instruction tuning
type: concept
created: 2026-07-14
updated: 2026-07-14
tags: [training, generative, transformer]
status: draft
sources: ["src:c60e7e643b"]
---

# Instruction tuning

A base [[language-modeling|language model]] is pretrained on trillions of tokens of diverse web text, which makes it a **high-[[entropy]]** distribution: prompted with "Give me a short list of sea creatures.", it might continue with an answer, but it might just as well continue the *instruction*, because both are plausible web text. **Instruction tuning** and **RLHF** are fine-tuning stages that reshape this distribution toward being a helpful assistant. Unlike the inference-time levers ([[prompting]], [[sampling-adapters]], [[controlled-generation]]), they change the weights, so they are more powerful but resource-intensive, and each stage lowers entropy.

## Instruction tuning: supervised fine-tuning

**Instruction tuning** is ordinary supervised fine-tuning ([[transfer-learning]]) on a dataset of instruction-answer pairs: the same next-token cross-entropy loss as pretraining, but on curated `(instruction, response)` examples ([Wei et al. 2021](https://arxiv.org/abs/2109.01652)). It does two things:

- **Specifies the format.** After tuning, the model knows that an instruction should be followed by an *answer*, not by more instructions. It no longer needs a few-shot [[prompting|prompt]] to infer that it is in "assistant" mode.
- **Lowers entropy.** The instruction-answer distribution is far narrower than raw web text, so the fine-tuned model concentrates mass on responses.

This is still just maximum-likelihood on a different corpus. Its ceiling is the quality of the demonstration data: the model learns to imitate the responses it was shown.

## RLHF: learning from preferences

Demonstrations are expensive and cannot easily express "this answer is better than that one". **Reinforcement learning from human feedback (RLHF)** instead learns a **reward model** $r(\mathbf{y})$ from human preference comparisons, then optimizes the language model so its samples score highly under $r$ ([Ouyang et al. 2022](https://arxiv.org/abs/2203.02155), InstructGPT). The reward model is the same object used to re-rank in [[language-modeling#sequence-level-methods|best-of-N]]; RLHF folds it into training rather than applying it once at inference.

Two points recur in the tutorial framing:

- **It reshapes toward preferred generations**, mitigating bad behavior and emphasizing good, and is speculated to reduce entropy further (a preferred answer is chosen over many acceptable ones).
- **It must regularize back to the instruction-tuned model** to avoid **mode collapse**: pure reward maximization would concentrate all mass on a few high-reward strings, so successful methods add a KL penalty keeping the policy close to the SFT model.

## The pipeline

![Three stages: high-entropy base LM from diverse pretraining, then instruction-tuned via supervised learning on instruction-answer pairs, then an RLHF model trained against a preference/reward model; entropy decreases left to right.|620](../../../../assets/instruction-tuning/pipeline.svg)

Read through the [[entropy]] lens, generation is a sequence of distribution-narrowing steps: pretraining gives a broad distribution over text, instruction tuning narrows it to answers, RLHF narrows it to *preferred* answers, and the inference-time methods narrow it further per request. A caveat: most sampling adapters and controlled-generation methods were developed on smaller base models, and it is an open question how well they transfer to large instruction-tuned and RLHF models, which already exhibit emergent behaviors and strong in-context learning.
