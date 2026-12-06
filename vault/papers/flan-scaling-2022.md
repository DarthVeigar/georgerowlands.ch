---
title: "Scaling Instruction-Finetuned Language Models"
type: paper
created: 2026-07-31
updated: 2026-07-31
tags: [paper, transformer, training]
status: mature
sources: ["src:771f758c1b", "[[instruction-tuning]]", "[[flan-2021]]"]
authors: [Chung H. W., Hou L., Longpre S., Zoph B., Tay Y., Fedus W., Li Y., Wang X., Dehghani M., Brahma S., Webson A., Gu S. S., Dai Z., Suzgun M., Chen X., Chowdhery A., Castro-Ros A., Pellat M., Robinson K., Valter D., Narang S., Mishra G., Yu A., Zhao V., Huang Y., Dai A., Yu H., Petrov S., Chi E. H., Dean J., Devlin J., Roberts A., Zhou D., Le Q. V., Wei J.]
year: 2022
venue: JMLR 2024
url: https://arxiv.org/abs/2210.11416
raw: "src:771f758c1b"
---

# Scaling Instruction-Finetuned Language Models

**Paper:** [arXiv](https://arxiv.org/abs/2210.11416)

This is [[flan-2021|FLAN]] pushed along three axes at once: more tasks (1,836 instead of 62), bigger models (up to 540B), and a finetuning mixture that includes chain-of-thought. The resulting models are Flan-PaLM and the publicly released Flan-T5 checkpoints. Lecture slides sometimes label its figures "InstructGPT", which is a different paper with a different method. Nothing here uses human preferences or reinforcement learning.

![Finetuning on 1.8K tasks with and without exemplars and with and without chain-of-thought, then evaluating on unseen tasks.|720](../assets/flan-scaling-2022/overview.png)

## The mixture

![The finetuning data comprises 473 datasets, 146 task categories, and 1,836 tasks drawn from four prior collections.|600](../assets/flan-scaling-2022/task-mixtures.png)

The 1,836 tasks come from four collections combined: Muffin (80 tasks, the FLAN 62 plus dialog and program synthesis), T0-SF (193), NIV2 (1,554), and a new chain-of-thought mixture of nine datasets for which human raters wrote reasoning chains, with about ten templates hand-written per task.

![Each task is formatted four ways: with and without few-shot exemplars, crossed with with and without chain-of-thought.|700](../assets/flan-scaling-2022/data-formats.png)

The format matters as much as the task list. Every task is rendered with and without few-shot exemplars, and the nine reasoning datasets are additionally rendered with and without a chain of thought, so one collection supervises four inference-time regimes.

## Results worth carrying

**Both axes help, one with sharp diminishing returns.** At 8B, 62B, and 540B, instruction finetuning gained 15.5, 10.4, and 9.4 normalized-average points over no finetuning. Task scaling gave most of its benefit by 282 tasks and only about one more point from there to 1,836. The paper's own explanation is that instruction finetuning teaches the model to express knowledge it already has, which fits the budget: 1.4B finetuning tokens against 780B pretraining tokens, and 0.2% of pretraining compute for Flan-PaLM 540B.

**Instruction finetuning without chain-of-thought damages reasoning.** This is the paper's sharpest negative result. Finetuning on non-CoT data alone degrades held-out CoT performance substantially, and adding just nine CoT datasets repairs it without costing anything on non-CoT evaluations. The stated reading is that instruction finetuning transfers to unseen tasks within the same *prompting paradigm*, so both formats have to be present. It also unlocks zero-shot "let's think step-by-step" on BIG-Bench Hard, which un-finetuned PaLM cannot do.

**The scale threshold from FLAN does not reappear.** Every Flan-T5 model from 80M to 11B improved, and Flan-T5-XL at 3B scores 52.4% on MMLU against GPT-3 175B's 43.9%. Flan-PaLM 540B reaches 75.2% on MMLU with CoT and self-consistency.

**Open-ended usability improves too.** On 190 open-ended prompts across creativity, reasoning, planning, and explanation, raters preferred Flan-PaLM to PaLM 79% of the time.

![PaLM continues with related text, repeats the question, or fails to stop, where Flan-PaLM answers.|700](../assets/flan-scaling-2022/usability-examples.png)

The failure modes in that comparison are the concrete version of why [[instruction-tuning]] exists. PaLM keeps generating related text instead of answering, restates the input question with small edits, and does not know when to stop, which the authors attribute partly to pretraining without end-of-sequence tokens.

## Takeaways

- Instruction finetuning is cheap post-training that pays across model families, architectures, and pretraining objectives. It stacks with UL2 continued pretraining rather than competing with it.
- The finetuning mixture must contain every format you intend to use at inference. This generalizes the earlier held-out-task story: an unseen *task* transfers, an unseen *prompting paradigm* does not.
- Counting tasks overstates diversity. Going from 282 to 1,836 tasks adds a great deal of data and roughly one point, so the marginal task is mostly a rephrasing of something already in the mixture.
- Releasing the Flan-T5 checkpoints is arguably the paper's largest practical effect, since it made a strong instruction-tuned model available at sizes that fit on one machine.
