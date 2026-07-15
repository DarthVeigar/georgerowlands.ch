---
title: Index
type: index
created: 2026-06-19
updated: 2026-07-15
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

- [[transfer-learning]]: source and target domains/tasks, proxy pretraining, feature extraction vs finetuning, domain adaptation, Transformer families, multilingual transfer, GLUE.
- [[contextualized-word-embeddings]]: CoVe and ELMo; a vector per token occurrence from a pretrained biLSTM, used as frozen features.
- [[bert]]: bidirectional Transformer encoder; masked language modeling and next-sentence prediction, finetuning, feature extraction, and the RoBERTa/ALBERT/ELECTRA/DistilBERT variants.
- [[gpt]]: decoder-only pretrained language models; pretrain-then-finetune, zero-shot, and in-context (few-shot) learning.
- [[knowledge-distillation]]: compressing a large teacher into a small student via soft targets and temperature; DistilBERT.
- [[parameter-efficient-finetuning]]: adapting a frozen model by training few parameters; the motivation and a taxonomy (partial/BitFit, diff pruning, adapters, prefix, LoRA).
- [[adapter-tuning]]: parameter-efficient transfer; small trainable bottleneck modules inserted into a frozen Transformer, with a near-identity initialization.
- [[prefix-tuning]]: freeze the Transformer and train prefix activations prepended at every layer; continuous prompting.
- [[low-rank-adaptation]]: parameter-efficient finetuning; a frozen backbone plus a trainable low-rank update per weight matrix, merged for zero inference cost.

### Word representations

- [[representation-learning]]: learned features as the source of generalization, transfer, aligned languages, and shared cross-modal spaces.
- [[word-embeddings]]: dense vectors for words; distributional hypothesis, cosine similarity, linear analogies.
- [[word2vec]]: CBOW and skip-gram, fast log-linear training of word vectors.
- [[negative-sampling]]: cheap data-vs-noise objective that trains skip-gram without a full softmax.
- [[glove]]: word vectors fit to global co-occurrence counts; log-bilinear, count-based.
- [[pointwise-mutual-information]]: what word vectors encode; skip-gram implicitly factorizes the PMI matrix.

### Recurrent networks

- [[recurrent-neural-networks]]: networks with a loop for sequential data; the hidden state, unrolling, input/output topologies, bidirectional and deep variants, backprop through time, and the vanishing-gradient problem.
- [[recursive-neural-networks]]: tree-structured composition from word vectors to phrase and sentence representations.
- [[long-short-term-memory]]: gated memory that carries information across long gaps; cell state, forget/input/output gates, GRU and other variants.

### Language models

- [[language-modeling]]: sequence models versus language models, global and local normalization, tightness, the next-token simplex, maximum-likelihood training, perplexity, pretraining, and decoding.
- [[logits]]: raw pre-softmax scores; log-odds, why the name, temperature/masking/stability.
- [[beam-search]]: deterministic decoding as bounded probability search, covering greedy failures, explicit beam updates and stopping conditions, length penalties, and neural degeneration.
- [[sampling-adapters]]: decoding by sampling; ancestral sampling and its unbiasedness, scoring-function adapters (temperature, top-k, top-p, mirostat, locally typical, η), contrastive decoding, and the precision-recall tradeoff.
- [[controlled-generation]]: steering a frozen LM toward an external target; the Bayesian posterior and its intractable normalizer, heuristic scoring functions (FUDGE, DExperts, self-debiasing) vs heuristic algorithms (energy-based sampling), and constrained decoding for grammars, JSON, and tool calling.
- [[prompting]]: in-context learning as a change of scoring function, rephrasing a task as a cloze with a template plus label-word mapping, why demonstrations need scale, prompt engineering and its automation, and prompting for intermediate steps (chain of thought, least-to-most, program of thought).
- [[instruction-tuning]]: aligning a base LM by fine-tuning; supervised instruction tuning and RLHF as entropy-reducing stages, and the reward-model link to best-of-N.
- [[tokenization]]: from text to tokens; the normalization and pre-tokenization front end, special tokens (BOS/EOS/UNK/PAD/MASK/CLS/SEP), why one string has many tokenizations (canonicity and the prompt-boundary problem), and inspecting a tokenizer.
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
- [[entropy]]: average surprisal of a distribution; bits, uniform maximizes it, the relation to cross-entropy/KL/perplexity, and the entropy lens for text generation (high/low-entropy steps, modes, typicality).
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

- [[align-and-translate-2014]]: "Neural Machine Translation by Jointly Learning to Align and Translate" (Bahdanau et al., 2014); attention invented to fix the fixed-length-vector bottleneck, and the alignment matrix that made it legible.
- [[attention-2017]]: "Attention Is All You Need" (Vaswani et al., 2017), the Transformer.
- [[gpt2-2019]]: "Language Models are Unsupervised Multitask Learners" (Radford et al., 2019), GPT-2.
- [[gpt3-2020]]: "Language Models are Few-Shot Learners" (Brown et al., 2020), GPT-3; in-context learning and the zero/one/few-shot settings, and the aggregate plot showing larger models use their context better.
- [[zero-shot-reasoners-2022]]: "Large Language Models are Zero-Shot Reasoners" (Kojima et al., 2022); "Let's think step by step" as a task-agnostic trigger, its two-prompt structure, and where reasoning aloud helps or hurts.
- [[faithful-cot-2023]]: "Faithful Chain-of-Thought Reasoning" (Lyu et al., 2023); a symbolic chain executed by a deterministic solver, faithful by construction, plus the cleanest head-to-head of Standard, CoT, least-to-most, and Faithful CoT.
- [[sample-consistency-2024]]: "Calibrating Large Language Models with Sample Consistency" (Lyu et al., 2024); confidence read off how much sampled generations agree, and, as a by-product, the broadest accuracy comparison of prompting strategies across eight models.
- [[neural-text-degeneration-2020]]: "The Curious Case of Neural Text Degeneration" (Holtzman et al., 2020), degeneration under maximization and nucleus sampling.
- [[tokens-to-characters-2025]]: "From Language Models over Tokens to Language Models over Characters" (Vieira et al., 2025); converting a token-level LM into a character-level one by marginalizing over tokenizations, and the prompt-boundary problem.
- [[cove-2017]]: "Learned in Translation: Contextualized Word Vectors" (McCann et al., 2017), CoVe; transferring a translation encoder.
- [[elmo-2018]]: "Deep Contextualized Word Representations" (Peters et al., 2018), ELMo; deep biLM features, a learned combination of all layers.
- [[bert-2018]]: "BERT: Pre-training of Deep Bidirectional Transformers" (Devlin et al., 2018), the finetuned bidirectional encoder.
- [[gpt1-2018]]: "Improving Language Understanding by Generative Pre-Training" (Radford et al., 2018), GPT-1; the pretrain-then-finetune decoder with task-aware input transformations.
- [[adapters-2019]]: "Parameter-Efficient Transfer Learning for NLP" (Houlsby et al., 2019), adapter tuning; frozen BERT plus small bottleneck modules.
- [[lora-2021]]: "LoRA: Low-Rank Adaptation of Large Language Models" (Hu et al., 2021), parameter-efficient finetuning via low-rank weight updates.
- [[word2vec-2013]]: "Efficient Estimation of Word Representations in Vector Space" (Mikolov et al., 2013), word2vec.
- [[word2vec-phrases-2013]]: "Distributed Representations of Words and Phrases" (Mikolov et al., 2013), negative sampling, subsampling, phrases.
- [[word2vec-explained-2014]]: "word2vec Explained" (Goldberg & Levy, 2014), derivation of the negative-sampling objective.
- [[glove-2014]]: "GloVe: Global Vectors for Word Representation" (Pennington et al., 2014), count-based word vectors.
- [[implicit-mf-2014]]: "Neural Word Embedding as Implicit Matrix Factorization" (Levy & Goldberg, 2014), SGNS = shifted-PMI factorization.

## Reference

- [[style-guide]]: binding writing and math style guide.
