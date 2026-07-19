---
title: Negative sampling
type: concept
created: 2026-06-24
updated: 2026-07-11
tags: [embeddings, training, theory]
status: draft
sources: ["[[word2vec-phrases-2013]]", "[[word2vec-explained-2014]]", "src:82e4796082"]
---

# Negative sampling

Negative sampling is a cheap training objective for [[word-embeddings]]. Instead of normalizing a softmax over the whole vocabulary, it turns learning into many small yes/no problems: pull a word and its true context word together, and push the word away from a few random "negative" words. It is the objective that made [[word2vec]] skip-gram fast enough to train on hundreds of billions of words, introduced in [[word2vec-phrases-2013]] and derived cleanly in [[word2vec-explained-2014]].

## The problem it solves

Skip-gram wants the probability of a context word $c$ given a center word $w$. Writing the score of a pair as the dot product $s(w, c) = \mathbf{v}_w^\top \mathbf{v}'_c$ of the word's input vector $\mathbf{v}_w$ and the context's output vector $\mathbf{v}'_c$, the softmax form is

$$
p(c \mid w) = \frac{\exp\big(s(w, c)\big)}{\sum_{c' \in \mathcal{V}} \exp\big(s(w, c')\big)}.
$$

The denominator sums over the entire vocabulary $\mathcal{V}$, so every gradient step costs $O(V)$ with $V$ between $10^5$ and $10^7$. Hierarchical softmax (see [[word2vec]]) cuts this to about $\log_2 V$ with a tree. Negative sampling takes a different route: it abandons the goal of a normalized probability altogether.

## The objective

Replace each $\log p(c \mid w)$ term in the skip-gram objective with

$$
\log \sigma\big(s(w, c)\big) + \sum_{i=1}^{k} \mathbb{E}_{c_i \sim P_n}\big[\log \sigma\big(-s(w, c_i)\big)\big],
$$

where $\sigma(x) = 1/(1 + e^{-x})$ is the sigmoid and $k$ is the number of negative samples drawn per true pair. The first term rewards a high score for the observed pair $(w, c)$, and each of the $k$ terms rewards a low score for a word $w$ paired with a random word $c_i$. There is no sum over the vocabulary, so a step costs $O(k)$ with $k$ a small constant.

## Why it works: distinguishing data from noise

[[word2vec-explained-2014]] derives the objective by reframing the task. Forget modeling $p(c \mid w)$. Instead ask a binary question: did the pair $(w, c)$ come from the real corpus, or was it made up? Model that probability with a sigmoid of the score,

$$
p(D = 1 \mid w, c) = \sigma\big(s(w, c)\big).
$$

This turns the expensive vocabulary-sized prediction into a cheap yes/no question, "are these two words neighbours?", answered by a logistic regression on the dot product.

![The task is reframed: instead of predicting the neighbouring word, the model takes an input and a candidate word and scores whether they are neighbours.|360](../../../../assets/negative-sampling/reframe-classification.png)

Collect the observed pairs into a set $\mathcal{D}$ and a set of fabricated pairs $\mathcal{D}'$, then maximize the likelihood that real pairs are labeled real and fake pairs fake:

$$
\arg\max_{\boldsymbol{\theta}} \sum_{(w,c) \in \mathcal{D}} \log \sigma\big(s(w,c)\big) + \sum_{(w,c) \in \mathcal{D}'} \log \sigma\big(-s(w,c)\big),
$$

using $1 - \sigma(x) = \sigma(-x)$. This is exactly the objective above, written over the whole corpus instead of one pair at a time.

:::warning The fabricated pairs are not optional
Without them the objective has a trivial cheat: make every dot product huge, so $\sigma \to 1$ for every pair and every word vector collapses to the same direction. The negatives forbid that by demanding low scores for random pairs, which forces the geometry to actually separate words by their contexts.
:::

![Each real (input, context) pair gets target 1; for each, several negative examples pair the same input word with random words at target 0.|420](../../../../assets/negative-sampling/negative-sampling.png)

This connects back to the [[word-embeddings|distributional hypothesis]]: the objective raises $\mathbf{v}_w^\top \mathbf{v}'_c$ for words that really share contexts and lowers it otherwise, so words appearing in similar contexts end up with similar vectors.

:::example One skip-gram update
Suppose the sentence window gives the true pair `(cat, sat)`. Negative sampling might draw `banana`, `policy`, and `engine` from the noise distribution, so the tiny training batch is:

| center | candidate context | target |
| --- | --- | --- |
| cat | sat | 1 |
| cat | banana | 0 |
| cat | policy | 0 |
| cat | engine | 0 |

The model scores each row with a dot product and sigmoid: $\sigma(\mathbf{v}_{\text{cat}}^\top \mathbf{v}'_{\text{candidate}})$. The positive row updates the vectors for `cat` and `sat` so their dot product rises. The negative rows update `cat` away from the sampled context vectors so their dot products fall. A full-softmax skip-gram step would touch every context word in the vocabulary, while this step touches only the true context plus a few sampled impostors.
:::

![One skip-gram-with-negative-sampling step: the input word is scored against its true context (target 1) and a few random negatives (target 0) by dot product; each score is squashed by a sigmoid, the error is target minus that score, and the error updates the input vector and the involved context vectors (the highlighted rows of the Embedding and Context tables).|560](../../../../assets/negative-sampling/word2vec-training-update.png)

## The noise distribution and k

The negatives are drawn from a noise distribution $P_n(w)$. The paper found that the unigram frequency raised to the $3/4$ power,

$$
P_n(w) = \frac{U(w)^{3/4}}{Z},
$$

works best (with $U(w)$ the unigram frequency and $Z$ a normalizer). The exponent damps very frequent words and lifts rare ones relative to the raw unigram, so the negatives are neither all stopwords nor all rare words. Useful values of $k$ are 5 to 20 for small corpora and 2 to 5 for large ones.

## Relationship to NCE and hierarchical softmax

Negative sampling is a simplified noise-contrastive estimation (NCE). NCE provably approximates the log-softmax but needs the numerical noise probabilities, while negative sampling keeps only the samples and drops the normalization, because for learning embeddings we only want good vectors, not a calibrated distribution. Empirically it beats hierarchical softmax on the analogy task: in [[word2vec-phrases-2013]], negative sampling with $k = 15$ reached 61% total accuracy versus 47% for hierarchical softmax under the same setup. Because each word keeps a separate input vector and context vector, a later result (Levy and Goldberg, 2014) showed this objective implicitly factorizes a shifted [[pointwise-mutual-information]] matrix ([[implicit-mf-2014]]), tying word2vec back to classic count-based methods, and [[glove]] makes that kind of factorization explicit.
