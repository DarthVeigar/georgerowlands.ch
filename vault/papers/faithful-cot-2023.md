---
title: "Faithful Chain-of-Thought Reasoning"
type: paper
created: 2026-07-15
updated: 2026-07-15
tags: [paper, generative, transformer]
status: draft
sources: ["src:0391b7fd3e", "src:635e036b3f"]
authors: [Lyu Q., Havaldar S., Stein A., Zhang L., Rao D., Wong E., Apidianaki M., Callison-Burch C.]
year: 2023
venue: IJCNLP-AACL 2023
url: https://arxiv.org/abs/2301.13379
raw: "src:0391b7fd3e"
---

# Faithful Chain-of-Thought Reasoning

**Paper:** [arXiv](https://arxiv.org/abs/2301.13379)

Ordinary [[prompting#chain-of-thought|chain-of-thought]] has a hole in it: the reasoning chain is generated text, so nothing forces it to be the reason the model produced its answer. This paper closes the hole by construction rather than by encouragement, and finds that doing so also improves accuracy.

## Key contribution

**Faithful CoT** splits generation into two stages with different tools:

1. **Translation.** A language model turns the natural-language query into a *symbolic* reasoning chain, interleaving natural-language subquestions with the symbolic code that answers them: Python for math, Datalog for relational inference, PDDL for planning.
2. **Problem solving.** A **deterministic solver** executes that chain to produce the answer.

Because the answer is computed *by* the chain rather than merely alongside it, the chain is a faithful explanation by construction. Whatever the solver did is what the chain says.

This is the same instinct as program-of-thought prompting, generalized beyond Python: pick a symbolic language per domain and let an external solver do the part the model is unreliable at.

## Results

![Accuracy of Standard, CoT, Least-to-Most, and Faithful CoT on ten reasoning datasets across four domains: math word problems (GSM8K, SVAMP, MultiArith, ASDiv, AQuA), planning (SayCan), multi-hop QA (StrategyQA, Date, Sport), and relational inference (CLUTRR). Reported under both greedy and self-consistency decoding.|680](../assets/faithful-cot-2023/table1-accuracy.png)

This table is the most useful head-to-head of the prompting strategies available, because it runs Standard, CoT, Least-to-Most, and Faithful CoT over the same ten datasets. Faithful CoT beats standard CoT on 9 of 10 benchmarks, with relative gains of 6.3% on math word problems, 3.4% on planning, 5.5% on multi-hop QA, and 21.4% on relational inference. With GPT-4 and Codex it sets few-shot state of the art on 7 datasets.

Two details deserve reading off the table rather than the abstract. Least-to-most is not a uniform improvement over CoT, winning clearly on Sport and Date but losing badly on GSM8K (38.3% against 63.3%), which fits its design for problems harder than their exemplars rather than for raw arithmetic. And StrategyQA is the one benchmark where Faithful CoT loses, which the authors do not hide.

## Takeaways

- The headline is that faithfulness and accuracy are **not** a tradeoff. The intuitive worry, that constraining the chain to be executable would cost performance, is simply wrong here.
- "Faithful by construction" is a much stronger guarantee than "faithful because it looks reasonable". It is the difference between an explanation you can audit and a plausible story.
- The per-domain symbolic language is the practical cost: this is not a drop-in prompt, it needs a solver and a target formalism per task type.
- The comparison table is worth more than the method to a reader deciding what to use, since it is one of the few places all four strategies are run on the same datasets under the same decoding.
