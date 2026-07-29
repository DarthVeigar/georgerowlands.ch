---
title: GloVe
type: concept
created: 2026-06-24
updated: 2026-06-24
tags: [embeddings, training, theory]
status: draft
sources: ["[[glove-2014]]"]
---

# GloVe

GloVe (Global Vectors, [[glove-2014]]) learns [[word-embeddings]] by fitting word vectors directly to global word-word co-occurrence counts. It deliberately bridges the two older families of methods: global matrix factorization like latent semantic analysis, which uses corpus-wide statistics but gives weak analogy structure, and local window prediction like [[word2vec]], which gives good analogies but only ever looks at one window at a time. GloVe keeps the global statistics and the linear structure, by training a log-bilinear regression on the co-occurrence matrix.

## The starting insight: ratios of co-occurrence probabilities

Let $\mathbf{X}$ be the word-word co-occurrence matrix, with $X_{ij}$ the number of times word $j$ appears in the context of word $i$. Write $X_i = \sum_k X_{ik}$ for the total context count of word $i$, and $P_{ij} = P(j \mid i) = X_{ij}/X_i$ for the probability that $j$ appears in the context of $i$.

The key observation is that meaning lives not in the raw probabilities but in their *ratios*. Take $i = \text{ice}$ and $j = \text{steam}$ and probe them with a third word $k$:

| Probability and ratio | $k=\text{solid}$ | $k=\text{gas}$ | $k=\text{water}$ | $k=\text{fashion}$ |
| --- | --- | --- | --- | --- |
| $P(k\mid \text{ice})$ | $1.9\times10^{-4}$ | $6.6\times10^{-5}$ | $3.0\times10^{-3}$ | $1.7\times10^{-5}$ |
| $P(k\mid \text{steam})$ | $2.2\times10^{-5}$ | $7.8\times10^{-4}$ | $2.2\times10^{-3}$ | $1.8\times10^{-5}$ |
| $P(k\mid\text{ice})\,/\,P(k\mid\text{steam})$ | $8.9$ | $8.5\times10^{-2}$ | $1.36$ | $0.96$ |

A word that goes with ice but not steam (solid) gives a large ratio, one that goes with steam but not ice (gas) gives a small ratio, and words tied to both or neither (water, fashion) give a ratio near 1. The raw probabilities are dominated by how common each probe word is, but the ratio cancels that out and exposes the distinguishing direction. So word-vector learning should start from ratios of co-occurrence probabilities.

## From ratios to a log-bilinear model

GloVe turns that insight into a model by asking what function $F$ of three word vectors could reproduce the ratio. The derivation narrows a vast space of choices to one form. Starting from the most general statement and a word vector $\mathbf{w}$ with a separate context vector $\tilde{\mathbf{w}}$,

$$
F(\mathbf{w}_i, \mathbf{w}_j, \tilde{\mathbf{w}}_k) = \frac{P_{ik}}{P_{jk}},
$$

three steps pin down $F$. To put the ratio into a linear vector space, depend only on the difference $\mathbf{w}_i - \mathbf{w}_j$; to map vectors to the scalar ratio without scrambling dimensions, take a dot product, giving $F\big((\mathbf{w}_i - \mathbf{w}_j)^\top \tilde{\mathbf{w}}_k\big)$. Finally, because a word and a context word are interchangeable, require $F$ to be a homomorphism from $(\mathbb{R}, +)$ to $(\mathbb{R}_{>0}, \times)$:

$$
F\big((\mathbf{w}_i - \mathbf{w}_j)^\top \tilde{\mathbf{w}}_k\big) = \frac{F(\mathbf{w}_i^\top \tilde{\mathbf{w}}_k)}{F(\mathbf{w}_j^\top \tilde{\mathbf{w}}_k)},
\qquad\text{solved by}\qquad
F(\mathbf{w}_i^\top \tilde{\mathbf{w}}_k) = P_{ik} = \frac{X_{ik}}{X_i}.
$$

The homomorphism forces $F = \exp$, so $\mathbf{w}_i^\top \tilde{\mathbf{w}}_k = \log X_{ik} - \log X_i$. The $\log X_i$ term does not depend on $k$, so it is folded into a bias $b_i$, and a matching bias $\tilde{b}_k$ restores the word/context symmetry:

$$
\mathbf{w}_i^\top \tilde{\mathbf{w}}_k + b_i + \tilde{b}_k = \log X_{ik}.
$$

This is the heart of GloVe: the dot product of a word and a context vector, plus biases, should equal the **log of their co-occurrence count**. The model is "log-bilinear" because it is linear in each vector and fits a log count.

## The weighted least-squares objective

Fitting the equation above as least squares, but weighting each term by a function $f(X_{ij})$ of the count, gives the GloVe cost:

$$
J = \sum_{i,j=1}^{V} f(X_{ij}) \big(\mathbf{w}_i^\top \tilde{\mathbf{w}}_j + b_i + \tilde{b}_j - \log X_{ij}\big)^2,
$$

where $V$ is the vocabulary size. The weighting matters because most of $\mathbf{X}$ is uninformative: zero entries alone are 75 to 95% of the matrix, and rare co-occurrences are noisy, while a few pairs (with "the", "and") are enormous. So $f$ should vanish at zero ($f(0)=0$, fast enough that $f(x)\log^2 x$ stays finite), be non-decreasing so rare pairs are not overweighted, and stay small for large $x$ so frequent pairs do not dominate. GloVe uses

$$
f(x) = \begin{cases} (x/x_{\max})^{\alpha} & x < x_{\max} \\ 1 & \text{otherwise,} \end{cases}
$$

with $x_{\max} = 100$ and $\alpha = 3/4$, the same fractional power that worked for [[negative-sampling]] noise.

![The GloVe weighting function $f$ rises as a $3/4$ power up to $x_{\max}$ and is capped at 1 beyond it, so rare co-occurrences count for little and very frequent ones are not overweighted.](../../../../assets/glove-2014/weighting-function.png)

## Relationship to word2vec: count versus predict

GloVe makes explicit what [[word2vec]] does implicitly. Skip-gram models a context probability with a softmax $Q_{ij} = \exp(\mathbf{w}_i^\top \tilde{\mathbf{w}}_j) / \sum_k \exp(\mathbf{w}_i^\top \tilde{\mathbf{w}}_k)$, and its window-scanning objective can be grouped by word pair into a global form

$$
J = -\sum_{i,j} X_{ij} \log Q_{ij} = \sum_i X_i\, H(P_i, Q_i),
$$

a co-occurrence-weighted cross-entropy. GloVe swaps that cross-entropy, which models long tails badly and needs a normalized $Q$ (the expensive softmax sum, the very thing [[negative-sampling]] works around), for a least-squares fit on log-counts with a freely chosen weighting $f$. So GloVe is an *explicit* factorization of the (log) co-occurrence matrix, where skip-gram with negative sampling is an *implicit* one. The paper's argument, echoed by the [[implicit-mf-2014|Levy and Goldberg result]] that skip-gram implicitly factorizes a [[negative-sampling#sgns-as-shifted-pmi|pointwise mutual information matrix]], is that the count-based and prediction-based families are not fundamentally different: both fit the same corpus co-occurrence statistics.

## Training, complexity, and results

GloVe trains only on the nonzero entries of $\mathbf{X}$ with AdaGrad, sampling pairs stochastically. Its cost scales with the number of nonzeros, not the corpus length. Modeling co-occurrence counts as a power law of frequency rank (exponent about $1.25$), the number of nonzeros is $O(|C|^{0.8})$ in the corpus size $|C|$, better than the $O(|C|)$ of window methods and far better than the $O(V^2)$ of the full matrix. The model learns two vector sets, word vectors $\mathbf{W}$ and context vectors $\tilde{\mathbf{W}}$, and the final embedding is their sum $\mathbf{W} + \tilde{\mathbf{W}}$, which gives a small accuracy boost. Trained on 42 billion tokens it reached 75% on the [[word-embeddings|analogy]] task, beating skip-gram, CBOW, and SVD baselines, and it ranked best or near-best on word-similarity and named-entity-recognition benchmarks (best on every measure except the CoNLL NER test split, where Hellinger PCA edges it).
