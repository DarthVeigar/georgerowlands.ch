---
title: Sampling
type: concept
created: 2026-07-08
updated: 2026-07-08
tags: [generative, transformer]
status: draft
sources: ["src:d124aefb6f"]
---

# Sampling

At each step an autoregressive [[language-modeling|language model]] emits a probability distribution over the vocabulary for the next token, and **decoding** turns that stream of distributions into one concrete sequence. There are two families of decoders. One treats decoding as search and tries to maximize the probability of the whole sequence: greedy decoding and [[beam-search]]. The other, covered here, **samples**: it draws the next token at random from the model's distribution rather than always taking the most probable one.

The reason to sample is that maximization produces dull, repetitive text. Always picking the argmax (or the highest-probability beam) tends to loop, the way a phone keyboard cycles through the same few suggestions if you keep tapping the top one. Drawing from the distribution instead lets the model surprise itself, which is what makes a GPT-2 "ramble" into coherent, varied prose. The cost is control: sampling from the full distribution occasionally picks a low-probability token that derails the sequence, because the tail of the distribution holds thousands of individually-unlikely tokens whose probability mass adds up. The techniques below all trade off diversity against that risk.

Write the model's next-token [[logits]] as $z_1, \dots, z_V$ over a vocabulary of size $V$. The softmax turns them into a distribution, and everything here reshapes that distribution before drawing from it.

## Temperature

**Temperature** rescales the logits by a factor $T > 0$ before the softmax:

$$
P(w) = \frac{\exp(z_w / T)}{\sum_{j=1}^{V} \exp(z_j / T)}.
$$

At $T = 1$ this is the model's own distribution. Lowering $T$ sharpens it, concentrating mass on the top tokens, and in the limit $T \to 0$ it becomes greedy decoding (all mass on the argmax). Raising $T$ flattens it toward uniform, making rare tokens more likely and the output more random. Temperature is a knob on how adventurous the sampling is, and it composes with the truncation methods below.

## Top-k sampling

Sampling from the full distribution keeps the risky tail in play. **Top-k sampling** cuts it off: keep only the $k$ tokens with the highest probability, renormalize their probabilities to sum to one, and sample from that reduced set. GPT-2 exposes exactly this parameter. Setting $k = 1$ recovers greedy decoding (the single most probable token), while a middle value like $k = 40$ lets the model consider genuine alternatives without ever reaching for the long tail of implausible tokens.

![The model's output vector is scored against the vocabulary; top-k keeps the highest-scoring tokens and samples among them.|480](../../../assets/sampling/top-k-output.png)

The weakness of top-k is that $k$ is fixed while the distribution's shape is not. When the model is confident, a large $k$ dredges up junk from the tail. When it is uncertain and many tokens are reasonable, a small $k$ clips good options.

## Top-p (nucleus) sampling

**Top-p sampling**, also called nucleus sampling, fixes that by truncating on cumulative probability instead of count. Sort tokens by probability and keep the smallest set whose probabilities sum to at least $p$ (say $p = 0.9$), renormalize, and sample. The size of this set, the "nucleus", adapts to the model's confidence: it stays small at a confident step where a few tokens already cover $0.9$ of the mass, and grows at an uncertain step where the mass is spread thin. This is the main advantage over top-k, and the two are often combined with a temperature.

## Where this fits

All of these operate on the per-step distribution produced by a [[transformer]] decoder, such as a [[gpt]] model, doing [[language-modeling]]. They are the alternative to the search-based decoders in [[beam-search]]: search aims for the single most probable sequence, sampling aims for a diverse and natural-sounding one. Which is preferred depends on the task, translation and summarization usually want the faithful, high-probability output of beam search, while open-ended generation wants the variety of sampling.
