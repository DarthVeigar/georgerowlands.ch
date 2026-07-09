---
title: Index
type: index
created: 2026-06-19
updated: 2026-07-03
tags: [reference]
status: mature
sources: []
---

# Index

Catalog of pages by topic. Append new pages here on ingest. See [[style-guide]] for writing and math conventions, and `CLAUDE.md` for the workflow.

## Concepts

### Architecture and attention

- [[transformer]]: attention-only sequence architecture, encoder and decoder stacks.
- [[attention]]: scaled dot-product attention (queries, keys, values, masking).
- [[multi-head-attention]]: parallel attention over multiple projection subspaces.
- [[positional-encoding]]: injecting word order into an order-agnostic model.
- [[residual-connections]]: identity shortcuts that keep deep stacks trainable.
- [[layer-normalization]]: per-vector normalization, post-norm vs pre-norm.
- [[kv-cache]]: reusing keys and values across generation steps; the memory cost of serving.

### Transfer learning and pretrained models

- [[transfer-learning]]: pretrain on abundant data then adapt to a target task; feature extraction vs finetuning, the encoder/decoder/encoder-decoder families, T5, multilingual models, GLUE.
- [[contextualized-word-embeddings]]: CoVe and ELMo; a vector per token occurrence from a pretrained biLSTM, used as frozen features.
- [[bert]]: bidirectional Transformer encoder; masked language modeling and next-sentence prediction, finetuning, feature extraction, and the RoBERTa/ALBERT/ELECTRA/DistilBERT variants.
- [[gpt]]: decoder-only pretrained language models; pretrain-then-finetune, zero-shot, and in-context (few-shot) learning.

### Word representations

- [[word-embeddings]]: dense vectors for words; distributional hypothesis, cosine similarity, linear analogies.
- [[word2vec]]: CBOW and skip-gram, fast log-linear training of word vectors.
- [[negative-sampling]]: cheap data-vs-noise objective that trains skip-gram without a full softmax.
- [[glove]]: word vectors fit to global co-occurrence counts; log-bilinear, count-based.
- [[pointwise-mutual-information]]: what word vectors encode; skip-gram implicitly factorizes the PMI matrix.

### Recurrent networks

- [[recurrent-neural-networks]]: networks with a loop for sequential data; the hidden state, unrolling, input/output topologies, bidirectional and deep variants, backprop through time, and the vanishing-gradient problem.
- [[long-short-term-memory]]: gated memory that carries information across long gaps; cell state, forget/input/output gates, GRU and other variants.

### Language models

- [[language-modeling]]: autoregressive factorization, perplexity, tasks as conditional LM.
- [[beam-search]]: decoding as search; greedy decoding vs keeping the k best hypotheses.
- [[sampling]]: decoding by drawing from the distribution; temperature, top-k, and top-p (nucleus).
- [[tokenization-pipeline]]: normalization and pre-tokenization, the shared front end before the subword model.
- [[byte-pair-encoding]]: subword and byte-level tokenization.

### Mathematics

- [[scientific-notation]]: significand and exponent form, normalized notation, "E" notation.
- [[absolute-value]]: sign-stripping and distance-from-zero; the triangle and reverse triangle inequalities with proofs.
- [[factorial]]: $n!$ as ordered arrangements; the recurrence, why $0!=1$, Stirling's approximation.
- [[binomial-coefficient]]: "$n$ choose $k$"; subsets, the binomial theorem, Pascal's triangle and rule.
- [[combinatorics]]: counting toolkit; permutations, combinations, stars and bars, inclusion-exclusion, pigeonhole, derangements, the urn model.

### Probability

- [[probability-spaces]]: the $(\Omega, \mathcal{F}, \mathbb{P})$ triple; sample space, sigma-algebras, Kolmogorov axioms, union bound, continuity, Laplace and Bernoulli experiments.
- [[conditional-probability]]: updating on information; product and chain rules, multi-stage experiments, law of total probability, Bayes' theorem.
- [[independence]]: when information does not change a probability; pairwise vs mutual, physical vs stochastic, conditional independence, Simpson's paradox.
- [[random-variables]]: functions from outcomes to numbers; measurability, PMF/CDF/PDF, almost-sure events, conditioning, transforms, independence and i.i.d.

### Distributions

- [[bernoulli-distribution]]: a single success/failure trial; the atom of the other distributions.
- [[binomial-distribution]]: number of successes in $n$ independent Bernoulli trials.
- [[geometric-distribution]]: trials until the first success; the memoryless discrete waiting time.
- [[poisson-distribution]]: counts of rare events at a fixed rate; the many-trials limit of the binomial.
- [[hypergeometric-distribution]]: successes when drawing without replacement; the finite-population binomial.
- [[uniform-distribution]]: equally likely over an interval; the continuous Laplace model.
- [[exponential-distribution]]: waiting time until the next Poisson event; the memoryless continuous distribution.
- [[normal-distribution]]: the Gaussian bell curve; central limit theorem, standard normal, three-sigma rule.
- [[constructing-random-variables]]: Kolmogorov existence and inverse-transform sampling; building any distribution from a uniform.

### Summary statistics

- [[expectation]]: the mean as a weighted average; LOTUS, linearity, monotonicity, the tailsum formula, products under independence, moments.
- [[variance]]: average squared spread; standard deviation, transformation rules, variance of independent sums.
- [[covariance]]: how two variables move together, the cross-term in the variance of a sum.
- [[correlation]]: standardized covariance with Pearson and Spearman coefficients, nonlinear relationships, outliers, and correlation matrices.
- [[conditional-expectation]]: the mean given another variable; tower property, law of total variance.
- [[concentration-inequalities]]: Markov, Chebyshev, Jensen, and Chernoff bounds on tail probabilities.
- [[joint-distributions]]: several variables together; joint PMF/PDF, marginals, conditionals, independence and conditional independence.
- [[multivariate-gaussian]]: the normal distribution for a random vector; mean vector and covariance matrix, Gaussian marginals/conditionals, affine closure.
- [[markov-chains]]: memoryless state processes; transition matrix, distribution evolution, stationary distributions and convergence, PageRank and MCMC.

### Limit theorems and statistics

- [[convergence-of-random-variables]]: the modes of convergence (almost sure, in probability, in distribution) and their hierarchy.
- [[law-of-large-numbers]]: sample averages converge to the mean; weak/strong laws, Monte Carlo integration.
- [[central-limit-theorem]]: normalized sums are asymptotically normal; the $1/\sqrt{n}$ rate, de Moivre-Laplace.
- [[estimators]]: inferring model parameters from data; bias, mean squared error, the sample-variance $n-1$ correction.
- [[maximum-likelihood-estimation]]: the parameter that makes the data most probable; likelihood vs probability, worked Bernoulli and normal derivations.

### Theory of computation

- [[formal-languages]]: alphabets, words, and languages; operations, the canonical order, homomorphisms.
- [[decision-problems]]: problems as languages, recognizing vs generating vs enumerating, recursive languages.
- [[kolmogorov-complexity]]: shortest-program description length; incompressible/random strings, invariance.
- [[finite-automata]]: DFA and NFA, regular languages, product construction, subset construction.
- [[pumping-lemma]]: proving non-regularity via the pigeonhole loop and the Kolmogorov method.
- [[turing-machine]]: the tape model, recursively enumerable vs recursive, computable functions, multi-tape and nondeterministic robustness, the Church-Turing thesis, encoding machines.

## Papers

- [[attention-2017]]: "Attention Is All You Need" (Vaswani et al., 2017), the Transformer.
- [[gpt2-2019]]: "Language Models are Unsupervised Multitask Learners" (Radford et al., 2019), GPT-2.
- [[word2vec-2013]]: "Efficient Estimation of Word Representations in Vector Space" (Mikolov et al., 2013), word2vec.
- [[word2vec-phrases-2013]]: "Distributed Representations of Words and Phrases" (Mikolov et al., 2013), negative sampling, subsampling, phrases.
- [[word2vec-explained-2014]]: "word2vec Explained" (Goldberg & Levy, 2014), derivation of the negative-sampling objective.
- [[glove-2014]]: "GloVe: Global Vectors for Word Representation" (Pennington et al., 2014), count-based word vectors.
- [[implicit-mf-2014]]: "Neural Word Embedding as Implicit Matrix Factorization" (Levy & Goldberg, 2014), SGNS = shifted-PMI factorization.

## Reference

- [[style-guide]]: binding writing and math style guide.
