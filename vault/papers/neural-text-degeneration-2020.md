---
title: "The Curious Case of Neural Text Degeneration"
type: paper
created: 2026-07-14
updated: 2026-07-15
tags: [paper, generative, transformer]
status: draft
sources: ["src:f0749cc4db"]
authors: [Holtzman A., Buys J., Du L., Forbes M., Choi Y.]
year: 2020
venue: ICLR 2020
url: https://arxiv.org/abs/1904.09751
raw: "src:f0749cc4db"
---

# The Curious Case of Neural Text Degeneration

**Paper:** [arXiv](https://arxiv.org/abs/1904.09751)

This paper identifies **neural text degeneration**, the failure of strong [[language-modeling|language models]] to produce good open-ended text when paired with the wrong [[language-modeling#decoding|decoder]]. Likelihood maximization gives bland or repetitive text, while sampling from the full distribution can draw incoherent tokens from its unreliable tail. The paper introduces nucleus sampling as a middle path. The method and its modern relatives live in [[sampling-adapters]].

## Key contribution

The paper separates two failures that look similar at the surface. [[beam-search|Beam search]] follows the high-probability mode and can enter a repetition loop whose probability increases with every copy. Pure ancestral sampling preserves diversity, but the small probabilities of thousands of unreliable tokens add up, so an occasional tail draw can derail the continuation.

**Nucleus sampling**, now usually called top-p sampling, keeps the smallest set of next tokens whose cumulative probability reaches a threshold $p$, renormalizes their probabilities, and samples. Unlike top-k, the candidate count changes with the distribution's shape. A peaked step may keep only a few tokens, while a flat step may keep hundreds. This treats the model's probability mass, rather than a fixed vocabulary count, as its local confidence region.

## Results

The authors generated $5{,}000$ continuations with [[gpt2-2019|GPT-2 Large]], conditioning on the first $1$ to $40$ tokens of held-out WebText documents and stopping at $200$ tokens. They compared each decoder with human continuations using generated-text perplexity, Self-BLEU, repetition, and Human Unified with Statistical Evaluation (HUSE). HUSE combines model likelihood with human typicality judgments to assess quality and diversity together.

| Decoder | Perplexity | Self-BLEU-4 | Repetition | HUSE |
| --- | ---: | ---: | ---: | ---: |
| Human | 12.38 | 0.31 | 0.28% | - |
| Greedy | 1.50 | 0.50 | 73.66% | - |
| Beam, $b=16$ | 1.48 | 0.44 | 28.94% | - |
| Pure sampling | 22.73 | 0.28 | 0.22% | 0.67 |
| Temperature, $T=0.9$ | 10.25 | 0.35 | 0.66% | 0.79 |
| Top-k, $k=40$ | 6.88 | 0.39 | 0.78% | 0.19 |
| Top-k, $k=640$ | 13.82 | 0.32 | 0.28% | 0.94 |
| Nucleus, $p=0.95$ | 13.13 | 0.32 | 0.36% | 0.97 |

Nucleus sampling at $p=0.95$ comes closest to human text across the metrics and receives the best HUSE score. Its usual parameter range also stays near the human repetition rate, while low temperature and aggressive truncation move toward greedy behavior. The paper's per-method loop rates, which separate the two maximizing decoders from the sampling ones, are covered in [[beam-search]].

The HUSE comparison needs one caveat. Hard truncation gives discarded tokens probability zero, which made the original HUSE calculation collapse. For this evaluation only, the authors mixed $0.1$ of the untruncated distribution back into top-k and nucleus sampling before computing the score.

## Takeaways

- The most probable continuation is not necessarily typical human text. Natural writing moves through lower-probability, more informative choices instead of maximizing predictability at every step, a distinction sharpened by [[entropy]].
- Truncation needs to adapt to context. A fixed $k$ is too large for peaked distributions and too small for flat ones, while a cumulative-mass threshold changes the candidate count automatically.
- The repetition loop is a model-decoder interaction, not only a weak-model defect. Once a phrase repeats, the model can make another copy more probable, which gives a maximizing decoder exactly the signal it follows.
- The empirical claim is scoped to open-ended generation with one 762M-parameter GPT-2 model. The paper explicitly distinguishes directed tasks such as translation, where search can remain appropriate, and its 2020 result does not establish top-p as universally optimal for later models or tasks.

