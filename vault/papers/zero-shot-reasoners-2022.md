---
title: "Large Language Models are Zero-Shot Reasoners"
type: paper
created: 2026-07-15
updated: 2026-07-15
tags: [paper, generative, transformer]
status: draft
sources: ["src:43a3d73c77", "src:fdd9e78713"]
authors: [Kojima T., Gu S. S., Reid M., Matsuo Y., Iwasawa Y.]
year: 2022
venue: NeurIPS 2022
url: https://arxiv.org/abs/2205.11916
raw: "src:43a3d73c77"
---

# Large Language Models are Zero-Shot Reasoners

**Paper:** [arXiv](https://arxiv.org/abs/2205.11916)

This is the "Let's think step by step" paper. [[prompting#few-shot-demonstrate-the-reasoning|Chain-of-thought prompting]] had already shown that large models reason better when shown worked rationales, and the cost of that was writing the rationales. This paper shows that on many tasks you do not have to: one fixed sentence, task-agnostic and example-free, recovers a large share of the gain.

## Key contribution

**Zero-shot-CoT** is a single template appended to the question, with no exemplars at all. Its surprise is that the trigger is not task-specific. The same sentence works across arithmetic, symbolic, and logical reasoning, which is evidence that broad reasoning ability is latent in the model and merely needs eliciting, rather than being taught by demonstrations.

![The four prompting settings compared on the same question. Few-shot standard shows question-answer exemplars; few-shot CoT shows exemplars whose answers contain worked rationales; zero-shot standard asks the question with "A:"; zero-shot CoT appends "Let's think step by step." to the answer prefix. Both CoT columns produce a worked solution and the correct answer.|680](../assets/zero-shot-reasoners-2022/four-settings.png)

The method is **two prompts, not one**, which is the detail most summaries drop. The first pass appends the trigger and lets the model generate the reasoning. The second pass concatenates that generated reasoning and appends an answer-extraction prompt ("Therefore, the answer is") so the result can be parsed. The chain has to be produced before it can be used, and the paper handles that plumbing explicitly.

## Results

![Accuracy of zero-shot versus zero-shot-CoT across arithmetic (SingleEq, AddSub, MultiArith, GSM8K, AQUA, SVAMP), common sense (CommonSenseQA, StrategyQA), other reasoning (Date Understanding, Shuffled Objects), and symbolic reasoning (Last Letter, Coin Flip). Each cell holds two values for two answer-extraction prompts.|680](../assets/zero-shot-reasoners-2022/table1-zero-shot-cot.png)

The model is `text-davinci-002`, and the two values in each cell are two answer-extraction prompts, not two models: the left uses a prompt matched to the answer format, the right uses the standard "The answer is". Reading the table by task type matters more than reading any single number.

- **Multi-step arithmetic** is transformed: MultiArith 17.7% to 78.7%, GSM8K 10.4% to 40.7%.
- **Single-step arithmetic** is not: SingleEq and AddSub barely move, and the paper says why, since those tasks do not require multi-step reasoning.
- **Common sense** does not improve, and CommonSenseQA drops slightly.
- **Symbolic reasoning** gains hugely: Coin Flip 12.8% to 91.4%.

The pattern is the point: the trigger helps exactly where the answer is the end of a chain, and does nothing where it is a lookup.

![Comparison with baselines on MultiArith and GSM8K, covering zero-shot, few-shot, zero-shot-CoT, few-shot-CoT at several exemplar counts, finetuned GPT-3 with and without a verifier, and PaLM 540B including self-consistency.|560](../assets/zero-shot-reasoners-2022/table2-baselines.png)

The baseline table places zero-shot-CoT in the landscape. On MultiArith it beats few-shot standard prompting with 8 examples (78.7% against 33.8%), so one sentence outperforms eight demonstrations. It still trails few-shot-CoT (93.0%), so rationale demonstrations remain better when you can afford to write them. The PaLM 540B rows carry the scale story, where zero-shot-CoT reaches 66.1% on MultiArith and self-consistency lifts it to 89.0%.

## Takeaways

- The strongest claim is not the accuracy, it is the *task-agnosticism*: a single sentence, chosen once, moves many unrelated benchmarks. That is hard to explain unless the ability was already there.
- Zero-shot-CoT is the honest baseline any new reasoning-prompt method should beat, and it is nearly free.
- Reasoning aloud is not universally good. The common-sense results are a useful counterexample to "always add step by step".
- The two-prompt structure (generate the chain, then extract the answer) is the template later work reuses, including the solver-backed variants in [[faithful-cot-2023]].
