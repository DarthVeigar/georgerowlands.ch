---
title: "From Language Models over Tokens to Language Models over Characters"
type: paper
created: 2026-07-12
updated: 2026-07-15
tags: [paper, generative, theory]
status: draft
sources: ["src:b89746810f"]
authors: [Vieira T., LeBrun B., Giulianelli M., Gastaldi J. L., DuSell B., Terilla J., O'Donnell T. J., Cotterell R.]
year: 2025
venue: ICML 2025
url: https://arxiv.org/abs/2412.03719
raw: "src:b89746810f"
---

# From Language Models over Tokens to Language Models over Characters

**Paper:** [arXiv](https://arxiv.org/abs/2412.03719)

A neural language model is mathematically a distribution over **token** strings, but users think in **characters**. This paper gives algorithms to convert a token-level model into a genuine character-level one by marginalizing over tokenizations, and formalizes the prompt-boundary problem that conversion fixes. The setup (the tokenizer $\tau$ and detokenizer $\kappa$, canonical tokenizations, and why one string has many) lives in [[tokenization]]; this page is the view over the paper.

## Key contribution

To condition a token-level model on a character prompt you must tokenize the prompt, but a single **canonical tokenization** is brittle. The paper formalizes this as the **prompt boundary problem**: moving a common prefix across the prompt boundary should not change the relative probability of two continuations, yet it does. Their running example is GPT-2 on `"In the kingdom of the blind, the"`: greedy decoding completes the proverb, but appending one trailing space makes ` the ` a non-canonical prefix and the natural continuation's probability collapses from $0.98$ to $5\times10^{-7}$.

The fix is to model the right object, the character-level distribution
$$p(\mathbf{y}) = \sum_{\mathbf{t}\,:\,\kappa(\mathbf{t}) = \mathbf{y}} p_\Delta(\mathbf{t}),$$
and its next-character conditionals. The paper computes this by enumerating a **covering** of a character string (the token strings consistent with it): an exact recursive algorithm (`enum_cover`), and an **approximate** beam-search variant with a budget $K$ that runs in linear time and becomes exact as $K$ grows. This turns the marginalization from an unreachable ideal into a computable model, giving a principled alternative to the **token-healing** heuristic (see [[byte-pair-encoding|BPE]]).

## Results

Across four public models (Llama-3.2-1B, Llama-3.1-8B, DeepSeek-R1-Distill-Llama-8B, and phi-4), the approximation is accurate at a modest budget: the error (Jensen-Shannon distance per byte) flattens once $K \ge 8$, because the model concentrates its mass on a few tokenizations. Estimating the corpus probability as a character string rather than a canonical token string also **improves compression** (bits per byte) over the canonical-token baseline.

![Surprisal (bits/byte, lower is better) versus speed (bytes/sec) for four models. Solid points are the character-level estimate at beam sizes $K \in \{2,\dots,64\}$; the dotted line is the canonical-tokenization baseline. Every model beats the baseline, and accuracy saturates by $K\approx 8$.](../assets/tokens-to-characters-2025/img/byte_lm_surprisal.png)

## Takeaways

- The prompt boundary problem is a symptom of conditioning a token model on **one** tokenization of the prompt. The cure is to marginalize over tokenizations, not to patch the boundary heuristically.
- Character-level surprisal beating canonical-token surprisal (bits/byte) is concrete evidence that scoring only the canonical tokenization leaves probability, and compression, on the table (see [[language-modeling#perplexity|perplexity]]).
- The practical win is that exact marginalization is expensive but unnecessary: a small beam ($K \ge 8$) already captures almost all the mass, because token-level models put their probability on very few tokenizations of any given string.
