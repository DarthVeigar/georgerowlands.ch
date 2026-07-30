---
title: Negative sampling
type: concept
created: 2026-06-24
updated: 2026-07-29
tags: [embeddings, training, theory]
status: draft
sources: ["[[word2vec-phrases-2013]]", "[[word2vec-explained-2014]]", "[[implicit-mf-2014]]", "src:82e4796082"]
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

## SGNS as shifted PMI

Skip-gram with negative sampling (SGNS) learns one word vector $\mathbf{v}_w$ and one context vector $\mathbf{v}'_c$ for each vocabulary item. Their score is

$$
s(w,c)
=\mathbf{v}_w^{\top}\mathbf{v}'_c.
$$

The analysis in [[implicit-mf-2014]] asks what each score would become if the embedding dimension were large enough that every pair could reach its own optimum. It shows that the answer is a shifted [[mutual-information#pointwise-mutual-information|pointwise mutual information (PMI)]] value.

With $k$ negative samples drawn from the unigram context distribution, the objective contributed by one pair is

$$
\ell(w,c)
=
\#(w,c)\log\sigma(s)
+
k\frac{\#(w)\#(c)}{|D|}
\log\sigma(-s),
$$

where $s=s(w,c)$ and $\sigma$ is the sigmoid. Define

$$
a=\#(w,c),
\qquad
b=k\frac{\#(w)\#(c)}{|D|}.
$$

Since

$$
\frac{d}{ds}\log\sigma(s)=\sigma(-s)
$$

and

$$
\frac{d}{ds}\log\sigma(-s)=-\sigma(s),
$$

the stationary condition is

$$
a\sigma(-s)-b\sigma(s)=0.
$$

Using

$$
\frac{\sigma(s)}{\sigma(-s)}=e^s,
$$

we obtain

$$
e^{s^*}=\frac{a}{b}
$$

and therefore

$$
\begin{aligned}
s^*(w,c)
&=
\log\frac{\#(w,c)|D|}
{k\#(w)\#(c)} \\
&=
\operatorname{PMI}(w,c)-\log k.
\end{aligned}
$$

Stacking word vectors into $\mathbf{W}$ and context vectors into $\mathbf{C}$ gives

$$
(\mathbf{W}\mathbf{C}^{\top})_{wc}
\approx
\operatorname{PMI}(w,c)-\log k.
$$

SGNS is therefore an implicit low-rank factorization of the **shifted PMI matrix**. With $k=1$, the idealized target is the ordinary PMI matrix. More negatives shift every target score downward by $\log k$. This gives the geometry a concrete meaning: training compresses the corpus's word-context association statistics into a $d$-dimensional space, so words with similar context profiles acquire similar vectors.

:::note The stationary equation has one solution
The sigmoid denominator is strictly positive. Clearing it leaves the linear equation $a-be^s=0$. A derivation that retains a factor $1+e^s$ may appear to produce $e^s=-1$, but that value is outside the range of an exponential and comes from a denominator rather than a second stationary point.
:::

### The noise distribution changes the matrix

The clean $\operatorname{PMI}-\log k$ result assumes negatives are sampled from the raw unigram distribution $p(c)$. More generally, if the negative context distribution is $q(c)$, the negative coefficient is

$$
k\#(w)q(c),
$$

and the same stationary calculation gives

$$
s^*(w,c)
=
\log\frac{p(w,c)}{p(w)q(c)}-\log k.
$$

The original word2vec implementation uses

$$
q(c)
=
\frac{p(c)^{3/4}}{Z},
$$

where $Z$ normalizes the distribution. Substitution gives

$$
\begin{aligned}
s^*(w,c)
&=
\operatorname{PMI}(w,c)
+
\log p(c)-\log q(c)-\log k \\
&=
\operatorname{PMI}(w,c)
+
\frac{1}{4}\log p(c)
+
\log Z-\log k.
\end{aligned}
$$

Since $\log p(c)$ is more negative for rare contexts, this term discounts rare co-occurrences more strongly. That is useful because raw PMI can assign extreme scores to pairs supported by only one or two observations. The matrix targeted by practical word2vec is therefore a frequency-discounted PMI matrix, not plain PMI. The $3/4$ noise distribution tempers this rare-event bias from the matrix perspective.

### Positive and shifted PMI matrices

Raw PMI is awkward as an explicit matrix. A pair that never occurs has $\operatorname{PMI}=-\infty$, and unreliable rare pairs can receive very large positive values.

**Positive PMI (PPMI)** clamps negative associations to zero. This makes the explicit matrix sparse and keeps informative positive associations while discarding negative associations that are difficult to estimate reliably:

$$
\operatorname{PPMI}(w,c)
=
\max(\operatorname{PMI}(w,c),0).
$$

**Shifted positive PMI (SPPMI)** also applies the SGNS shift:

$$
\operatorname{SPPMI}_k(w,c)
=
\max(\operatorname{PMI}(w,c)-\log k,0).
$$

A truncated [[singular-value-decomposition|SVD]] of the SPPMI matrix yields dense word vectors directly. The symmetric split that Levy and Goldberg found worked best among the splits they tested is

$$
\mathbf{W}_d
=
\mathbf{U}_d\boldsymbol{\Sigma}_d^{1/2},
\qquad
\mathbf{C}_d
=
\mathbf{V}_d\boldsymbol{\Sigma}_d^{1/2}.
$$

Levy and Goldberg found that SPPMI-based vectors can match SGNS on word-similarity tasks, while SGNS remains stronger on syntactic analogies. The objectives weight matrix cells differently. SVD under an ordinary Frobenius loss weights every represented cell equally, whereas the SGNS pair objective scales with corpus counts and therefore fits frequent pairs more strongly.

This unifies the apparent divide between count-based and prediction-based embeddings. Classical methods build and reduce a transformed co-occurrence matrix explicitly. SGNS reaches a related matrix through stochastic prediction updates. [[glove]] fits log co-occurrence counts with another weighting scheme. All three learn low-rank structure from corpus co-occurrence statistics.

## Relationship to NCE and hierarchical softmax

Negative sampling is a simplified noise-contrastive estimation (NCE). NCE provably approximates the log-softmax but needs the numerical noise probabilities, while negative sampling keeps only the samples and drops the normalization, because for learning embeddings we only want good vectors, not a calibrated distribution. Empirically it beats hierarchical softmax on the analogy task: in [[word2vec-phrases-2013]], negative sampling with $k = 15$ reached 61% total accuracy versus 47% for hierarchical softmax under the same setup. The shifted-PMI derivation above explains why this uncalibrated classifier still produces meaningful vector geometry. It ties word2vec back to classic count-based methods, while [[glove]] makes that kind of factorization explicit.
