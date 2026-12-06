---
title: "Training language models to follow instructions with human feedback"
type: paper
created: 2026-07-29
updated: 2026-07-29
tags: [paper, transformer, training, optimization]
status: mature
sources: ["src:c1984bb50a", "[[instruction-tuning]]", "[[preference-learning]]", "[[gpt]]"]
authors: [Ouyang L., Wu J., Jiang X., Almeida D., Wainwright C., Mishkin P., Zhang C., Agarwal S., Slama K., Ray A., Schulman J., Hilton J., Kelton F., Miller L., Simens M., Askell A., Welinder P., Christiano P., Leike J., Lowe R.]
year: 2022
venue: NeurIPS 2022
url: https://arxiv.org/abs/2203.02155
raw: "src:c1984bb50a"
---

# Training language models to follow instructions with human feedback

**Paper:** [arXiv](https://arxiv.org/abs/2203.02155)

InstructGPT is the paper that made the modern assistant-training pipeline concrete. It starts from [[gpt|GPT-3]], uses [[instruction-tuning|supervised demonstrations]] to teach it how to answer instructions, learns a reward model from ranked responses, and then optimizes the language model with [[preference-learning#rlhf|reinforcement learning from human feedback (RLHF)]]. Its most important result is not merely that RLHF helps. A 1.3B-parameter InstructGPT model was preferred to the 175B-parameter GPT-3, showing that behavior learned from carefully collected human data could matter more to users than another two orders of magnitude of model scale.

## Where it sits in the GPT timeline

The chronology prevents two common confusions:

- **2020:** GPT-3 established strong few-shot [[prompting|in-context learning]] at 175B parameters.
- **January and March 2022:** OpenAI announced InstructGPT in January, then released this paper in March. Every policy model in the paper uses the GPT-3 architecture, at 1.3B, 6B, or 175B parameters.
- **November 2022:** OpenAI released ChatGPT, calling it a sibling of InstructGPT. ChatGPT was fine-tuned from a GPT-3.5-series model with the same broad RLHF method, but with dialogue data and differences in data collection.
- **March 2023:** GPT-4 followed, with further alignment work informed by ChatGPT.

InstructGPT therefore belongs **after GPT-3 and before ChatGPT and GPT-4**. It is not the ChatGPT model and the figure below is not a literal diagram of ChatGPT's full training run. It is, however, one of the clearest early public descriptions of the training recipe that immediately preceded ChatGPT.

## The three-stage recipe

![The InstructGPT pipeline: supervised fine-tuning on demonstrations, reward-model training on ranked outputs, then PPO against the learned reward.|760](../assets/instructgpt-2022/training-pipeline.png)

The paper separates three kinds of human supervision:

| Stage | Human data | Training result | Training prompts |
| --- | --- | --- | ---: |
| Supervised fine-tuning (SFT) | Labelers write a desired response | An instruction-following policy | 12,725 |
| Reward modeling (RM) | Labelers rank 4 to 9 sampled responses | A scalar predictor of preferences | 33,207 |
| PPO | No new label per rollout. The RM supplies the reward | A policy optimized toward preferred responses | 31,144 |

The prompts came from labelers and real OpenAI API use, after filtering personally identifiable information. This matters because the target distribution was not a collection of academic classification tasks. It included open-ended generation, brainstorming, rewriting, question answering, summarization, and other requests people actually submitted to a language-model API.

For each ranking, the paper turns $K$ ordered responses into all $\binom{K}{2}$ winner-loser pairs. These pairs share a prompt and are correlated, so the reward-model loss treats the whole ranking as one grouped training element instead of pretending that every pair is an independent prompt. The learned reward then supplies one sequence-level score to [[proximal-policy-optimization|PPO]].

## What the main result shows

![Human preference scores improve in steps from GPT-3, to prompted GPT-3, to supervised fine-tuning, and finally to PPO and PPO with a pretraining mix.|700](../assets/instructgpt-2022/preference-over-sft.png)

The progression in the plot is as important as the final bar. A carefully written few-shot prompt makes GPT-3 better. Supervised demonstrations produce another substantial improvement. Preference optimization produces another. At 175B parameters, labelers preferred InstructGPT to unprompted GPT-3 **85 ± 3%** of the time and to prompted GPT-3 **71 ± 4%** of the time.

The result also holds across scale. The 1.3B InstructGPT model beats the 175B GPT-3 baseline in direct comparisons. This does not mean a small aligned model has all the capabilities of a large base model. It means that, on the customer prompt distribution and under the paper's labeler judgments, eliciting and steering existing capabilities dominated raw scale.

![Compared with GPT-3, the PPO models more often attempt the requested task, follow explicit constraints, avoid closed-domain hallucinations, and use language appropriate for an assistant.|760](../assets/instructgpt-2022/behavior-metadata.png)

The more concrete behavior labels explain why the preference score moved. InstructGPT was more likely to attempt the correct instruction, respect explicit constraints, and use assistant-appropriate language. On closed-domain tasks such as summarization, where facts should come only from the input, its hallucination rate was 21% rather than GPT-3's 41%.

## The alignment tax and PPO-ptx

Preference optimization created regressions on some academic evaluations, including SQuAD, DROP, HellaSwag, and WMT translation. The paper calls this an **alignment tax**. A policy can become better on the behavior being rewarded while losing some of the broad capability retained from pretraining.

The proposed repair is **PPO-ptx**. During PPO, the model also receives ordinary next-token updates on the pretraining distribution. This auxiliary objective largely recovers the regressions without materially reducing human preference scores. Merely increasing the reference-policy KL penalty did not recover the same capabilities, so "stay close to SFT" and "continue rehearsing pretraining data" are not interchangeable constraints. The exact objective and ablation are developed on [[preference-learning#the-instructgpt-objective|the preference-learning page]].

## What the paper does not establish

- **The reward is not human values.** It predicts judgments from a particular group of mostly English-speaking contractors, under instructions written by the researchers and policies shaped by customers and OpenAI.
- **Held-out labelers are a limited generalization test.** Reward-model accuracy fell only from $72.4 \pm 0.4\%$ within the training-labeler groups to $69.6 \pm 0.9\%$ on a held-out group, but those labelers came from the same contractor sources.
- **Truthfulness improves, but is not solved.** InstructGPT improved TruthfulQA and reduced closed-domain hallucination. It still invented facts, accepted false premises, and sometimes produced long hedging answers.
- **Toxicity improvements are conditional.** The reduction was clearest when the prompt explicitly requested a respectful answer. The advantage largely disappeared without that instruction, and a model trained to follow instructions could also comply more readily with a request for toxic content.
- **Bias did not significantly improve.** Results on Winogender and CrowS-Pairs showed no significant advantage over GPT-3.
- **Helpfulness and safety can conflict.** The paper's training data primarily rewarded helpful instruction following. Reliable refusal of harmful instructions remained an open problem.

## Takeaways

- InstructGPT turns the assistant-training stack into a reproducible sequence of demonstrations, comparisons, reward learning, and policy optimization.
- Its strongest empirical message is that preference-aligned behavior can outweigh a very large parameter advantage in what users actually prefer.
- Its second major contribution is the alignment-tax ablation. Preserving broad capabilities required explicit rehearsal of pretraining data, not only a stronger KL anchor.
- The pipeline is a direct conceptual precursor to ChatGPT, but the paper should not be read as a complete account of how ChatGPT was trained.
- The paper is unusually candid about the boundary of the claim. The system is aligned to a data-collection process and a group of evaluators, not to one universal definition of good behavior.
