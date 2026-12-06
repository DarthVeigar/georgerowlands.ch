---
title: "Calibrating Large Language Models with Sample Consistency"
type: paper
created: 2026-07-15
updated: 2026-07-15
tags: [paper, generative, transformer]
status: draft
sources: ["src:360dca3398", "src:3d32c2bfd6"]
authors: [Lyu Q., Shridhar K., Malaviya C., Zhang L., Elazar Y., Tandon N., Apidianaki M., Sachan M., Callison-Burch C.]
year: 2024
venue: AAAI 2025
url: https://arxiv.org/abs/2402.13904
raw: "src:360dca3398"
---

# Calibrating Large Language Models with Sample Consistency

**Paper:** [arXiv](https://arxiv.org/abs/2402.13904)

The paper's own subject is **confidence calibration**: how do you know when a model's answer should be trusted, given only its outputs? Its answer is to sample several generations and read confidence off how much they agree, rather than off the model's own reported probabilities.

## Key contribution

Draw $n$ samples for a question and derive a confidence score from the *distribution* of answers, using three measures of consistency: agreement-based, entropy-based, and first-second-distance. This is post-hoc and needs no access to logits or training, which is what makes it usable on closed models. The measures beat existing post-hoc calibration approaches, and the paper reports that intermediate explanations, model scale, and larger sample sizes all improve calibration, while instruction-tuning makes it harder.

The mechanism is a close relative of self-consistency in [[language-modeling#sequence-level-methods|the sequence-level methods]]. Self-consistency takes the majority answer and throws the vote counts away, and this paper keeps the vote counts and reads them as confidence.

## Why it matters here

To study how prompting strategy affects calibration, the authors had to run every strategy on every model, which incidentally produced the broadest accuracy comparison of prompting strategies available.

![Accuracy averaged across all datasets for Codex, GPT-3.5-turbo, GPT-4, LLaMA-7B/13B/70B, Mistral-7B, and Mistral-7B-instruct, under Standard, CoT, LtM, PoT, and Faithful CoT prompting, with the best per model in bold.|540](../assets/sample-consistency-2024/table4-strategy-comparison.png)

Nine reasoning datasets, eight open and closed models, five strategies. Read the Standard column against every other: it loses on all eight models, by 15 to 30 points. Among the rest there is no single winner, with plain CoT best on the LLaMA and Mistral base models and Faithful CoT best on Codex, GPT-4, and Mistral-7B-instruct. Program of thought never tops a row, which is worth knowing before reaching for it, since averaging across nine mixed datasets dilutes the numerical-computation tasks it was built for.

## Takeaways

- Consistency across samples is a usable confidence signal, and it works on models you cannot see inside.
- The strategy table is the paper's most-cited-in-passing artifact and it is a by-product of the real experiment, which is a good reminder that the most useful table in a paper is often not the one it is about.
- "Instruction-tuning makes calibration more difficult" is an uncomfortable finding worth remembering, since the models people actually deploy are the instruction-tuned ones. Compare Mistral-7B and Mistral-7B-instruct in the table: the instruct model is *worse* on every strategy.
