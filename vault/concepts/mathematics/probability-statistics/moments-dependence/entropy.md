---
title: Entropy
type: concept
created: 2026-07-14
updated: 2026-07-15
tags: [probability, generative]
status: draft
sources: ["src:c60e7e643b"]
---

# Entropy

The **entropy** of a discrete distribution measures how uncertain a draw from it is. For a distribution $p$ over a countable set $\mathcal{X}$,

$$
H(p) = \sum_{x \in \mathcal{X}} p(x)\,\bigl(-\log p(x)\bigr) = \mathbb{E}_{x \sim p}[-\log p(x)].
$$

The quantity $-\log p(x)$ is the **surprisal** (information content) of outcome $x$: a rarer outcome is more surprising. Entropy is the average surprisal. With $\log$ base 2 it is measured in **bits**, the number of yes/no questions needed on average to pin down the outcome.

For text generation it is arguably the single most useful property of a distribution to reason about, because it tells you at a glance whether there are many good next tokens or only a few.

## Reading entropy

Entropy is highest when the distribution is uniform (maximally uncertain, $H = \log|\mathcal{X}|$) and zero when all mass is on one outcome (no uncertainty). Two next-token distributions over the same ten tokens:

![Two next-token distributions over ten tokens: a peaked one (low entropy, 0.9 bits) where one token dominates, and a flat one (high entropy, 3.3 bits) where mass is spread widely.|560](../../../../assets/entropy/entropy-bars.png)

A subtlety worth internalizing: entropy is not the *count* of nonzero outcomes. The distribution $[0.5, 0.5, 0, 0]$ has exactly 1 bit (as uncertain as two equal options), and $[0.75, 0.2, 0.05, 0]$ also has about 1 bit despite having three nonzero outcomes. Entropy weights each outcome by how much probability it actually carries.

## Relation to cross-entropy, KL, and perplexity

Entropy is the reference point for the losses used to train and evaluate [[language-modeling|language models]]. Given a second distribution $q$, the **cross-entropy** $H(p, q) = -\sum_x p(x)\log q(x)$ is the average surprisal of $p$'s outcomes scored under $q$, and it splits as

$$
H(p, q) = H(p) + D_{\mathrm{KL}}(p \mathbin{\|} q),
$$

where the **Kullback-Leibler divergence** $D_{\mathrm{KL}}(p \mathbin{\|} q) \ge 0$ is the extra cost of using $q$ instead of the true $p$. Maximum-likelihood training minimizes exactly this cross-entropy against the data distribution, and it is smallest, equal to the true entropy $H(p)$, when $q = p$. **Perplexity** is $\exp$ (or $2^{\,\cdot}$) of the per-token cross-entropy, the effective number of equally likely choices (see [[language-modeling]]).

## Entropy in language generation

An autoregressive model emits a next-token distribution at every step, and its entropy varies enormously with context.

- **High-entropy steps** have many plausible continuations. After "BOS My name is" a huge number of names are reasonable, so the distribution has a long tail.
- **Low-entropy steps** have few. After "BOS My name" almost all mass is on "is", with a small remainder on "'s", "was", a comma.
- **Context lowers entropy.** "My car \_\_\_" admits is / drives / was / has / runs (high entropy), but "It was so cold this morning. My car \_\_\_" concentrates on "battery" (then "didn't start"). Adding context rules options out. This is also why [[prompting]] works: a prompt narrows the plausible continuations for the tokens that matter.

The same lens describes whole *tasks* better than the usual "open-ended vs not" spectrum. Sentence translation ("J'aime vim" -> "I like vim") is **low entropy**: few good outputs. Writing a web document is **high entropy**: many good outputs. Which [[language-modeling#decoding|decoding algorithm]] to use follows from this, low-entropy tasks tolerate maximization, high-entropy tasks need sampling.

## Modes and typicality

The **mode** of a distribution is its single most probable outcome, $\arg\max_x p(x)$. Informally a distribution also has **modes** (plural): sets of *similar* outcomes that together carry meaningful probability, where similarity is semantic rather than exact. The strings "Lindy hop is a type of dance...", "Waltz is a traditional dance..." form one mode; "Take two pounds of potatoes...", "First, generously season the..." form another.

The key fact for generation is that in a high-entropy distribution **the mode is atypical**. Almost all the probability sits on the many individually-unlikely strings, so a *typical* sample looks nothing like the single most probable one, and the argmax is often degenerate (the most probable web page is "404 Error: Page not found"). This is why searching for the highest-probability string is the wrong goal for open-ended generation, and why the entropy of the target distribution, not just its peak, decides how to decode ([[language-modeling#decoding|decoding]]).
