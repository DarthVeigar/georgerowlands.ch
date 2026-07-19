---
title: Pointwise mutual information
type: concept
created: 2026-06-24
updated: 2026-06-24
tags: [embeddings, theory, probability]
status: draft
sources: ["[[implicit-mf-2014]]"]
---

# Pointwise mutual information

Pointwise mutual information (PMI) measures how much more two outcomes co-occur than they would by chance. It is the quantity that [[word-embeddings]] turn out to encode: skip-gram with [[negative-sampling]] does not just loosely follow the distributional hypothesis, it provably arranges its vectors so that a word-context dot product approximates the pair's PMI. That result, from [[implicit-mf-2014]], is what makes the geometry of these embeddings meaningful, and it ties the predictive models back to decades of count-based methods.

## Definition

For two outcomes $x$ and $y$ with joint distribution $P(x, y)$ and marginals $P(x), P(y)$,

$$
\mathrm{PMI}(x, y) = \log \frac{P(x, y)}{P(x)\, P(y)}.
$$

It is positive when $x$ and $y$ occur together more than independence predicts, zero when they are independent, and negative when they avoid each other. For a word $w$ and a context word $c$, PMI is estimated from corpus counts: writing $\#(w, c)$ for the number of co-occurrences, $\#(w)$ and $\#(c)$ for the totals, and $|D|$ for the number of pairs,

$$
\mathrm{PMI}(w, c) = \log \frac{\#(w, c)\, |D|}{\#(w)\, \#(c)}.
$$

PMI was introduced to NLP by Church and Hanks (1990) and has long been the standard association measure for word similarity.

## Why it matters: skip-gram factorizes the shifted PMI matrix

[[word2vec]] skip-gram with [[negative-sampling]] (SGNS) learns a word vector $\mathbf{v}_w$ and a context vector $\mathbf{v}'_c$ per word, scored by the dot product $s(w, c) = \mathbf{v}_w^\top \mathbf{v}'_c$. [[implicit-mf-2014]] asked what those dot products converge to, and the answer is exactly PMI.

Grouping the objective by word pair, the loss contributed by a single $(w, c)$ is

$$
\ell(w, c) = \#(w, c)\, \log \sigma\big(s(w, c)\big) + k\,\frac{\#(w)\, \#(c)}{|D|}\, \log \sigma\big(-s(w, c)\big),
$$

where $k$ is the number of negatives and $\sigma$ the sigmoid. If the embedding dimension is large enough that each $s(w, c)$ can take its own value, set $\partial \ell / \partial s = 0$. The stationary condition is a quadratic in $e^{s}$ whose valid root gives

$$
s^*(w, c) = \log \frac{\#(w, c)\, |D|}{\#(w)\, \#(c)} - \log k = \mathrm{PMI}(w, c) - \log k.
$$

:::proof Why the other root is discarded
The stationary condition is a quadratic in $y = e^{s}$ with roots $y = -1$ and $y = \frac{\#(w,c)\,|D|}{\#(w)\,\#(c)\,k}$. Since $y = e^{s} > 0$, the negative root is impossible, so the second one is taken, and its logarithm is $\mathrm{PMI}(w,c) - \log k$.
:::

So stacking the word vectors as the rows of a matrix $\mathbf{W}$ and the context vectors as the rows of $\mathbf{C}$, the optimum satisfies

$$
\big(\mathbf{W}\mathbf{C}^\top\big)_{wc} = \mathrm{PMI}(w, c) - \log k.
$$

SGNS is therefore an implicit low-rank factorization of the **shifted PMI matrix**, the matrix of PMI values minus the constant $\log k$. With a single negative ($k = 1$) it factorizes the PMI matrix exactly, while more negatives shift every entry down by $\log k$. This is the rigorous form of the statement that [[negative-sampling]] only gestured at, and it explains why nearby vectors mean similar words: training packs the corpus's mutual-information statistics into a $d$-dimensional space.

### What the clean result assumes: unigram negatives

The tidy "$\mathrm{PMI} - \log k$" hides one assumption: where the negative samples come from. Look back at the negative term of the per-pair objective, with its coefficient $k\,\#(w)\,\#(c)/|D|$. The factor $\#(c)/|D|$ is just $P(c)$, the plain probability of seeing context word $c$ in the corpus. That $P(c)$ is exactly the denominator of PMI (recall $\mathrm{PMI}(w,c) = \log\frac{P(w,c)}{P(w)\,P(c)}$), which is the whole reason PMI drops out of the algebra. So the derivation quietly assumes the negatives are drawn from the **unigram distribution**: each negative context is picked in proportion to its raw corpus frequency $P(c)$.

Real [[word2vec]] does not sample that way. As covered on [[negative-sampling]], it draws negatives from a **smoothed** distribution $q(c) \propto p(c)^{3/4}$, which flattens the frequencies. Repeat the exact same one-line calculation with $q(c)$ in place of $P(c)$, and the optimum is no longer plain PMI:

$$
s^*(w, c) = \mathrm{PMI}(w, c) + \tfrac{1}{4}\log p(c) + \text{const}.
$$

Equivalently, the $P(c)$ in PMI's denominator is replaced by $p(c)^{3/4}$. Here is what that means concretely. The extra term is $\tfrac{1}{4}\log p(c)$, and $\log p(c)$ is a large negative number for a rare context word but only a small one for a common word, so the term **shaves more off the score of rare contexts than common ones**. The matrix word2vec actually factorizes is therefore a *frequency-discounted* PMI, not PMI itself.

This is deliberate, and it is the same $3/4$ from [[negative-sampling]] viewed from the matrix side. Plain PMI is notorious for over-rewarding rare co-occurrences: a context word seen just once, next to a single word, still earns a large PMI on flimsy evidence. Sampling rare words as negatives more often than their raw frequency would (precisely what the $3/4$ power does) pushes those scores back down and tempers that bias. So $\mathrm{PMI} - \log k$ is the clean idealized case with unigram negatives, and the version optimized in practice is this discounted variant.

## Count versus predict, unified

The result collapses the apparent gulf between "count-based" and "prediction-based" word vectors. The classic NLP recipe builds an explicit word-context association matrix, usually PMI or a variant, and reduces its dimension; SGNS reaches the same PMI target implicitly through stochastic gradient steps. [[glove]] sits in the same family, fitting the log co-occurrence count, a close cousin of PMI. All three are low-rank factorizations of a transformed co-occurrence matrix, differing mainly in the transform and in how each entry is weighted.

## Practical variants: PPMI, SPPMI, SVD

The raw PMI matrix is awkward in practice: it is dense and assigns $-\infty$ to the many pairs that never co-occur. Two fixes from the literature, both used by [[implicit-mf-2014]] as explicit alternatives to SGNS:

- **Positive PMI:** $\mathrm{PPMI}(w, c) = \max(\mathrm{PMI}(w, c),\, 0)$. Clamping negatives to zero makes the matrix sparse and, intuitively, keeps the informative positive associations while discarding hard-to-estimate negative ones.
- **Shifted PPMI:** $\mathrm{SPPMI}_k(w, c) = \max(\mathrm{PMI}(w, c) - \log k,\, 0)$, the explicit analogue of SGNS with $k$ negatives.

Taking a truncated SVD of the SPPMI matrix yields dense vectors directly (a symmetric split $\mathbf{W} = \mathbf{U}_d \sqrt{\boldsymbol{\Sigma}_d}$ works best). [[implicit-mf-2014]] found SPPMI and its SVD perform on par with SGNS on word-similarity benchmarks, but SGNS stays ahead on syntactic analogies. The reason is that SGNS does a *weighted* factorization: the per-pair loss above scales with $\#(w, c)$, so frequent pairs are fit more carefully, whereas SVD's plain $L_2$ objective weights every matrix cell equally.
