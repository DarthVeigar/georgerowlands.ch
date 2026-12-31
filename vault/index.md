---
title: Index
type: index
created: 2026-06-19
updated: 2026-12-30
tags: [reference]
status: mature
sources: []
---

# Index

Catalog of pages by topic. Append new pages here on ingest. Writing and math conventions are in the `writing` skill (`.agents/skills/writing/`), and the workflow in `AGENTS.md`, both at the repository root.

## Concepts

### General machine learning

- [[representation-learning]]: learned features as the source of generalization, transfer, aligned languages, and shared cross-modal spaces.
- [[transfer-learning]]: reusing source knowledge in a related target setting, source and target risk, distribution shift and OOD data, what transfers, adaptation choices, and negative transfer.

### Computer vision

- [[vision-language-models]]: image-text, language-defined vision, and video-text tasks, visual and text encoders, dual versus merged versus co-attention fusion, multimodal pretraining objectives, and VisualBERT, ViLBERT, and Flamingo in full.
- [[clip]]: dual image and text encoders, the symmetric contrastive loss, temperature scaling, in-batch alternatives, zero-shot classifier generation, prompting, retrieval, training scale, results, and limitations.
- [[autoencoders]]: the encoder-decoder bottleneck, reconstruction error, why a non-linear autoencoder is not just PCA, and the infomax principle.
- [[linear-autoencoders]]: affine versus linear maps, the rank constraint, orthogonal projections and the pseudoinverse, and the full proof that the optimum spans the top principal subspace.
- [[variational-autoencoders]]: the generative and inference models, both ELBO derivations, the reparameterization trick, posterior collapse, beta-VAE, and learned conditional priors (HuMoR's motion model).
- [[generative-adversarial-networks]]: the adversarial game as one likelihood, the optimal discriminator, why the generator minimizes Jensen-Shannon (and $2\,\mathrm{JS} - \log 4$ in the value-function form), mode collapse, and a discriminator as a learned prior.
- [[wasserstein-gan]]: why Jensen-Shannon saturates on disjoint supports, the earth-mover distance, Kantorovich-Rubinstein duality, critics, weight clipping, and gradient penalty.
- [[diffusion-models]]: the DDPM forward and reverse chains, the closed form for $q(x_t \mid x_0)$, noise as convolution of the data distribution, both ELBO derivations, the reverse posterior by completing the square, the noise parameterization, and the training and sampling algorithms.
- [[stochastic-differential-equations]]: Ito SDEs and Brownian motion, the Euler-Maruyama scheme, Langevin dynamics, the Fokker-Planck equation, and the unadjusted Langevin algorithm.
- [[score-matching]]: Hyvarinen's objective, noise conditional score networks, annealed Langevin sampling, Anderson's reverse-time SDE, and the VP-SDE equivalence with DDPM.
- [[denoising-diffusion-implicit-models]]: the non-Markovian family sharing DDPM's marginals, the stochasticity parameter, and strided sampling.
- [[conditional-diffusion]]: classifier guidance, conditional training, cross-attention and concatenation conditioning, and classifier-free guidance.
- [[latent-diffusion]]: the U-Net and transformer backbones, and moving diffusion into a pretrained autoencoder's latent space.

### Information retrieval

- [[sparse-retrieval]]: bag-of-words vectors, four TF choices, TF-IDF cosine scoring and its short-query simplification, inverted indexes, and the principal BM25 variants.
- [[minhash-and-lsh]]: near-duplicate detection at scale: shingling documents into sets, min-hashing them into signatures whose collision probability is the Jaccard similarity, and banded locality-sensitive hashing to avoid all-pairs comparison.
- [[dense-retrieval]]: bi-encoders from mean-pooled word embeddings through Sentence Transformers, cross-encoder reranking, DPR's contrastive objective, and ANN search with Faiss, HNSW, and IVFFlat.

### Supervised learning

- [[bias-variance-tradeoff]]: expected squared prediction error as squared bias, estimator variance, and irreducible noise, together with underfitting, overfitting, regularization, averaging, and boosting.
- [[linear-regression]]: the linear conditional-mean model, OLS and its Gaussian likelihood, coefficient bias and variance, Ridge, Lasso, noisy targets, and polynomial features.
- [[decision-trees]]: recursive axis-aligned partitions for classification and regression, including Gini impurity, entropy, information gain, and complexity control.
- [[random-forests]]: bootstrap aggregation and random feature selection as a way to average strong, decorrelated trees, plus OOB evaluation and feature importance.
- [[boosting]]: sequential additive learning through AdaBoost, exponential loss, the training-error bound, and gradient boosting.
- [[support-vector-machines]]: maximum-margin classification, primal and dual problems, support vectors, soft margins and hinge loss, kernels, and multiclass extensions.

### Unsupervised learning

- [[gaussian-mixture-models]]: clusters as a latent component choice, ancestral sampling, responsibilities by Bayes' rule, why the log-sum blocks closed-form maximum likelihood, EM as a tight ELBO with its monotonicity guarantee and limits, and the comparison with variational autoencoders.

### Bayesian learning

- [[bayesian-inference]]: prior, likelihood, posterior, evidence, conjugacy, MLE and MAP, priors as regularizers, and posterior decision rules.
- [[bayesian-linear-regression]]: Gaussian weight posterior, latent and noisy predictive distributions, marginal likelihood, and rank-one sequential updates.
- [[kernel-methods]]: implicit feature maps, valid and composite kernels, Kernel Ridge regression, RKHSs, and the representer theorem.
- [[gaussian-processes]]: function-space priors, exact regression, latent versus observation uncertainty, Cholesky inference, sampling, and marginal-likelihood training.
- [[sparse-gaussian-processes]]: random Fourier and Nyström features, local models, and the distinct SoR, DTC, FITC, and variational inducing approximations.
- [[bayesian-logistic-regression]]: Gaussian weight priors with a Bernoulli likelihood, MAP optimization, posterior intractability, and predictive integration.
- [[laplace-approximation]]: a local Gaussian from the posterior mode and negative Hessian, including the full logistic-regression construction.
- [[variational-inference]]: reverse-KL posterior approximation, two ELBO derivations, mean field, coordinate ascent, and score-function or reparameterized gradients.
- [[predictive-uncertainty]]: aleatoric and epistemic uncertainty through total variance, classification disagreement, calibration, and acquisition implications.
- [[bayesian-neural-networks]]: MAP, heteroscedastic likelihoods, Bayes by Backprop, predictive mixtures, MC dropout, SWAG, and deep ensembles.
- [[gibbs-sampling]]: conditional MCMC, NIW Gaussian updates, finite Bayesian mixtures, collapsing, Rao-Blackwellization, and label switching.
- [[bayesian-nonparametrics]]: the CRP, exchangeability, de Finetti's theorem, Dirichlet processes, and collapsed Dirichlet-process mixtures.
- [[active-learning]]: query settings, information gain, submodular batch selection, uncertainty sampling, BALD, and transductive targets.
- [[bayesian-optimization]]: Gaussian-process black-box optimization, regret, UCB, PI, the full expected-improvement derivation, and Thompson sampling.
- [[safe-bayesian-optimization]]: certified safe sets, safe expansion, potential maximizers, and safely reachable optima.

### Reinforcement learning

- [[reinforcement-learning]]: learning through interaction, the agent-environment loop, returns and credit assignment, and the model-based, online, and policy-data distinctions.
- [[markov-decision-processes]]: states, actions, transition and reward kernels, trajectories, returns, policies, Markov assumptions, partial observability, and the continuing-task objective.
- [[value-functions]]: state and action values, policy averaging, advantages, optimal values, and the relationship between value and reward.
- [[bellman-equations]]: recursive policy and optimality equations, expectation and matrix forms, contraction, fixed points, and greedy policies.
- [[dynamic-programming]]: model-based policy evaluation, policy improvement, policy iteration, modified policy iteration, and value iteration.
- [[exploration]]: optimistic initialization, epsilon-greedy and softmax action selection, UCB bonuses, GLIE, and RMax-style optimism.
- [[tabular-reinforcement-learning]]: Monte Carlo prediction and control, TD learning, SARSA, Expected SARSA, Q-learning, eligibility traces, and the bias-variance tradeoff across return estimators.
- [[deep-reinforcement-learning]]: function approximation for large state and action spaces, semi-gradients, the deadly triad, and discrete-versus-continuous action choices.
- [[deep-q-learning]]: DQN with replay and target networks, Double DQN, overestimation bias, prioritized replay, and dueling networks.
- [[policy-gradients]]: the policy-gradient theorem, likelihood-ratio derivation, REINFORCE, reward-to-go, baselines, and variance reduction.
- [[actor-critic]]: learned critics, TD-error advantages, A2C, generalized advantage estimation, multi-step returns, and synchronous batched collection.
- [[trust-region-policy-optimization]]: the local policy surrogate, expected KL constraint, natural-gradient step, conjugate gradients, and line search.
- [[proximal-policy-optimization]]: probability ratios, the clipped surrogate for positive and negative advantages, limited batch reuse, and its relationship to trust regions.
- [[deterministic-policy-gradients]]: deterministic policy gradients, off-policy state sampling, DDPG, target actors and critics, and stochastic value gradients.
- [[maximum-entropy-reinforcement-learning]]: reward plus policy entropy, its equivalence to KL toward a uniform policy, entropy bonuses, and their limits as exploration mechanisms.
- [[model-based-reinforcement-learning]]: learning transition and reward models, planning with learned models, model bias, uncertainty, ensembles, and PETS.
- [[model-predictive-control]]: finite-horizon planning, receding-horizon feedback, random shooting, cross-entropy method planning, and trajectory sampling through ensembles.

### Transformers

- [[attention]]: soft query-key-value retrieval, score-function history, scaled dot products, and causal or padding masks.
- [[multi-head-attention]]: parallel attention over multiple projection subspaces.
- [[positional-encoding]]: how Transformers receive order, combining content and position, absolute sinusoids, and RoPE with canonical 2D rotation blocks and context scaling.
- [[residual-connections]]: identity shortcuts that keep deep stacks trainable.
- [[layer-normalization]]: per-token normalization, BatchNorm and RMSNorm, post-norm vs pre-norm.
- [[transformer]]: attention-only sequence architecture, encoder and decoder stacks.
- [[gpt]]: decoder-only pretrained language models from task-specific finetuning, through zero-shot and in-context learning, to the InstructGPT post-training recipe that preceded ChatGPT.
- [[bert]]: bidirectional Transformer encoder with masked language modeling and next-sentence prediction, finetuning, feature extraction, and the RoBERTa and ALBERT variants.
- [[t5]]: encoder-decoder Transformer that casts every task as text-to-text generation, with task prefixes, C4 pretraining, and sentinel-based span corruption.
- [[kv-cache]]: prefill and decode, reusing keys and values, and the memory cost of serving.
- [[representational-capacity]]: capacity vs optimization and generalization, with recurrent state, token memory, counting, and finite precision.
- [[induction-heads]]: attention weights written by hand; a head that finds one word, reading content and position in separate subspaces, the rotation trick for relative offsets, and the two-layer circuit that copies from context.
- [[transformer-expressiveness]]: what attention can and cannot recognize; why the published results look contradictory, the averaging argument behind the negative ones, model versus homomorphism equivalence, and the n-gram construction in full.

### Tuning and prompting

- [[parameter-efficient-finetuning]]: adapting a frozen model by training few parameters; the motivation and a taxonomy (partial/BitFit, diff pruning, adapters, prefix, LoRA).
- [[adapter-tuning]]: parameter-efficient transfer through small trainable bottleneck modules inserted into a frozen Transformer, near-identity initialization, and MAD-X composition of language and task adapters.
- [[prefix-tuning]]: freeze the Transformer and train prefix activations prepended at every layer; continuous prompting.
- [[low-rank-adaptation]]: parameter-efficient finetuning; a frozen backbone plus a trainable low-rank update per weight matrix, merged for zero inference cost.
- [[instruction-tuning]]: supervised instruction-response fine-tuning; building the dataset by templating existing corpora, whether the instructions or the task mixture carry the gain, held-out-task evaluation and the scaling boundary that later dissolved, the gap between NLP tasks and user needs, what the human demonstrations cost, and the distinct roles of demonstrations and later preference learning.
- [[preference-learning]]: pairwise and grouped response rankings, reward-guided best-of-N selection, the policy-gradient bridge, the InstructGPT PPO-ptx objective, the alignment tax, and the complete DPO derivation.
- [[prompting]]: in-context learning as a change of scoring function, rephrasing a task as a cloze with a template plus label-word mapping, why demonstrations need scale, prompt engineering and its automation, and prompting for intermediate steps (chain of thought, least-to-most, program of thought).

### Security and privacy

- [[adversarial-examples]]: inputs built to make a model fail, the perturbation set as a stand-in for perceptual similarity, PGD as gradient ascent on the input with clipping and the sign step, transfer and query-based attacks without gradients, and why a continuous image channel reopens the attack surface on multimodal models.
- [[jailbreaks]]: eliciting refused output from an aligned model, the affirmative-prefix loss that stands in for an undifferentiable goal, adversarial suffixes over discrete tokens, GCG splitting gradient proposal from exact evaluation, transfer from open to closed models, and why each defence becomes another optimization target.
- [[prompt-injection]]: a third party injecting instructions into content a model must read, why an agent cannot read without obeying, why the SQL-injection analogy misleads since a parser enforces a boundary and a model only has a prior, and the move from delimiters and detectors through instruction hierarchy to dual-LLM isolation and CaMeL.
- [[data-poisoning]]: training-time attacks, backdoor triggers as the easiest signal in a dataset, clean-label poisoning through adversarial examples, poisoning the reward model to backdoor RLHF, buying expired domains to own 0.01% of a web-scale dataset, timing an edit into a Wikipedia dump, and why integrity checks are hard.
- [[watermarking]]: why perplexity-based detection fails and gets worse as models improve, planting a signal instead of searching for one, the red-green partition seeded by the previous token, the z-test that turns a green count into a false positive rate, why hard lists break on low-entropy text, the soft penalty, and brittleness under paraphrasing, edits, and watermark stealing.
- [[privacy-in-models]]: what a deployed model discloses by answering questions, why cryptographic protocols and encoded data do not address it, gradient leakage and privacy backdoors, the aggregation and inference mechanisms that make public data a privacy problem, extractable memorization with its measurement and the divergence and finetuning attacks, membership inference from the security game through LiRA and canaries, and differential privacy from the definition and Laplace mechanism through DP-SGD and its utility cost.
- [[model-extraction]]: recovering a deployed model through its query interface, test error versus functional equivalence, distillation as the cheap behavioral copy with Alpaca and the flat imitation curve, detecting distillation from traffic patterns, cryptanalysis from logistic regression through label-only search to ReLU networks, the low-rank attack on a production model's final layer, and stealing the system prompt.

### Word representations

- [[word-embeddings]]: dense vectors for words; distributional hypothesis, cosine similarity, linear analogies.
- [[contextualized-word-embeddings]]: CoVe and ELMo; a vector per token occurrence from a pretrained biLSTM, used as frozen features.
- [[word2vec]]: CBOW and skip-gram, and fast log-linear training of word vectors.
- [[negative-sampling]]: cheap data-vs-noise training for skip-gram, its exact shifted-PMI optimum, smoothed-noise correction, and explicit matrix variants.
- [[glove]]: word vectors fit to global co-occurrence counts; log-bilinear, count-based.

### Recurrent networks

- [[recurrent-neural-networks]]: networks with a loop for sequential data; the hidden state, unrolling, input/output topologies, bidirectional and deep variants, backprop through time, and the vanishing-gradient problem; as language models, the softmax readout over the hidden state, symbol/string encodings versus the neural n-gram, Elman versus Jordan, tightness (bounded activations are tight, ReLU can leak), and the sequential bottleneck that motivated transformers and linear state-space models.
- [[long-short-term-memory]]: gated memory that carries information across long gaps; cell state, forget/input/output gates, GRU and other variants.
- [[rnn-expressiveness]]: what a recurrent network can represent; Heaviside RNNs as deterministic probabilistic automata (both directions, with Minsky's construction worked out), the exponential state count and the non-determinizable counterexample, Turing completeness from a stack encoded in the digits of one coordinate, LSTMs as counter machines, and the undecidability of tightness, equivalence, minimization, and the most probable string.

### Language modeling

- [[language-modeling]]: the whole chapter in one page. Sequence models versus language models, global and local normalization, the next-token simplex, tightness (the leak to infinite sequences and the divergent-series condition), the representation-based framework (represent-compare-project, the inner product as compatibility, the softmax as a choice of projection), training (maximum likelihood, the objective as a choice of divergence, why cross-entropy is mean-seeking, label smoothing and the confidence penalty, teacher forcing and exposure bias), perplexity, decoding, and self-supervised pretraining.
- [[n-gram-models]]: the classical count-based language model; the Markov assumption and unigram/bigram/trigram, learning as counting, the sparsity wall and Laplace smoothing, and why storage, no cross-word generalization, and novel long contexts sent the field to neural models.
- [[classical-language-models]]: turning a weighted machine into a distribution over strings; the two normalizations and where they differ on tightness, finite-state models with the final weight as the stop probability, n-grams as the strictly-local floor, context-free and pushdown models, why maximum likelihood cannot produce a leaky grammar, the Poisson distribution no grammar can express, and the table of what stops being checkable at each level.
- [[logits]]: raw pre-softmax scores; log-odds, why the name, temperature/masking/stability.

### Tokenization

- [[tokenization]]: from text to tokens; the normalization and pre-tokenization front end, special tokens (BOS/EOS/UNK/PAD/MASK/CLS/SEP), why one string has many tokenizations (canonicity and the prompt-boundary problem), and inspecting a tokenizer.
- [[byte-pair-encoding]]: subword and byte-level tokenization.

### Decoding

- [[beam-search]]: deterministic decoding as bounded probability search, covering greedy failures, explicit beam updates and stopping conditions, length penalties, and neural degeneration.
- [[sampling-adapters]]: decoding by sampling; ancestral sampling and its unbiasedness, scoring-function adapters (temperature, top-k, top-p, mirostat, locally typical, η), contrastive decoding, and the precision-recall tradeoff.
- [[controlled-generation]]: steering a frozen LM toward an external target; the Bayesian posterior and its intractable normalizer, heuristic scoring functions (FUDGE, DExperts, self-debiasing) vs heuristic algorithms (energy-based sampling), and constrained decoding for grammars, JSON, and tool calling.

### Optimization and training

- [[gradient-descent]]: walking downhill on the loss; why the negative gradient is steepest (Taylor plus Cauchy-Schwarz), what the learning rate really controls, and SGD with the minibatch-unbiasedness proof.
- [[gradient-descent-convergence]]: when the walk arrives; the local quadratic model, coordinate decoupling, the condition number, smoothness and the descent lemma, the PL condition, and strong convexity.
- [[backpropagation]]: the gradient of every weight for the price of one forward pass; the error signal, the Jacobian recurrence, vector-Jacobian products, and the outer-product weight gradient.
- [[automatic-differentiation]]: the computational graph and reverse mode; backprop generalized to arbitrary elementary operations, and why it is dynamic programming.
- [[vanishing-gradients]]: how realized Jacobian gains compound across depth and time; sigmoid saturation, diagnosis, initialization and normalization, residual paths, gated memory, and the limits of clipping and truncated BPTT.
- [[optimizers]]: momentum and Nesterov, AdaGrad, RMSProp, Adam and AdamW's decoupled weight decay, and Muon's matrix-level orthogonalization.

### Discrete mathematics

#### Logic and proofs

- [[propositional-logic]]: statements and connectives, truth tables, the conditional and biconditional, tautologies and contradictions, the named laws with their derivations, and valid inference against its two lookalike fallacies.
- [[predicate-logic]]: open sentences as predicates, the universal and existential quantifiers, negation as De Morgan across a set, and why the order of nested quantifiers changes the claim.
- [[proofs]]: direct, case, contrapositive and contradiction proofs, biconditionals, constructive versus non-constructive existence, uniqueness, counterexamples and the asymmetry of disproof, element chasing, double counting, and resolution.
- [[mathematical-induction]]: base case and inductive step, the well-ordering argument for why it works, strong induction, how many base cases a step needs, and the smallest-counterexample variant.
- [[recurrence-relations]]: sequences defined from earlier terms, order and initial conditions, the Fibonacci call tree and its recomputation, and closed forms via the characteristic equation.

#### Sets and relations

- [[sets]]: elements and cardinality, subsets, set-builder notation, the five operations with their algebraic laws, De Morgan, power sets, partitions, indexed families, and multisets.
- [[relations]]: relations as sets of pairs, matrix and digraph views, the six properties, heterogeneous relations, inverses, and composition as boolean matrix multiplication.
- [[equivalence-relations]]: reflexive, symmetric and transitive as the abstraction of equality, equivalence classes and why they partition a set, quotient sets, and congruence modulo $n$.
- [[order-relations]]: partial, strict and total orders, posets and incomparability, Hasse diagrams and cover relations, maximal versus greatest elements, and well-orders.
- [[functions]]: functions as single-valued relations, image versus codomain and preimage, injective, surjective and bijective, composition, and inverses.
- [[countability]]: infinity as a concept and its indeterminate forms, equinumerosity by bijection, countable sets including $\mathbb{Q}$, Cantor's diagonal argument, and Cantor's theorem.

#### Counting

- [[factorial]]: $n!$ as ordered arrangements; the recurrence, why $0!=1$, and Stirling's approximation guessed from a Riemann sum, the trapezoid correction that supplies the $\sqrt{n}$, and where $\sqrt{2\pi}$ comes from.
- [[binomial-coefficient]]: "$n$ choose $k$"; subsets, the binomial theorem, Pascal's triangle and rule.
- [[combinatorics]]: counting toolkit; permutations, combinations, stars and bars, inclusion-exclusion, pigeonhole, derangements, the urn model.

### Number systems

- [[scientific-notation]]: significand and exponent form, normalized notation, "E" notation.
- [[absolute-value]]: sign-stripping and distance-from-zero; the triangle and reverse triangle inequalities with proofs.

#### Numbers and order

- [[number-sets]]: the chain $\mathbb{N} \subset \mathbb{Z} \subset \mathbb{Q} \subset \mathbb{R} \subset \mathbb{C}$ read as successive closure repairs, rationals and irrationals, and algebraic versus transcendental.
- [[real-numbers]]: order compatible with arithmetic and its consequences, completeness against the gaps in $\mathbb{Q}$, the Archimedean property, existence of square roots, and Young's inequality.
- [[intervals]]: the four interval forms, what closed actually means, and compactness as closed plus bounded.
- [[supremum-and-infimum]]: upper and lower bounds, maximum and minimum, least upper bounds with the epsilon characterization, and the behaviour of sup and inf under unions, scaling and set addition.
- [[complex-numbers]]: the imaginary unit, Cartesian and polar form, the complex plane, multiplication as rotation-scaling, de Moivre's theorem and roots, and Euler's formula with complex logarithms.

#### Abstract algebra

- [[algebraic-structures]]: operations as functions, closure and the five operation properties, the magma-to-field hierarchy with semirings and vector spaces, lattices and Boolean algebras, and homomorphisms.

### Linear algebra

- [[linear-equations]]: linear constraints, their flat solution sets, systems, and substitution or elimination.
- [[vectors]]: vectors as lists, arrows, and movements, including addition, scaling, subtraction, linear combinations, and independence.
- [[inner-product]]: dot products, norms, normalization, angles, orthogonality, Cauchy-Schwarz, the triangle inequality, and the 3D cross product.
- [[matrices]]: rectangular arrays, common matrix families, addition, scaling, transposes, permutation matrices, trace, and orthogonal structure.
- [[hadamard-product]]: elementwise matrix multiplication, NumPy broadcasting, algebraic properties, gates, masks, and activation derivatives.
- [[broadcasting]]: trailing-dimension shape compatibility, virtual expansion, row and column alignment, and outer products.
- [[matrix-multiplication]]: dimension rules, element, row, column, and outer-product views, algebraic properties, efficient powers, and matrix chains.
- [[vector-spaces]]: fields, vector-space axioms, subspaces, span, independence, bases, coordinates, dimension, and the Steinitz exchange lemma.
- [[linear-transformations]]: linear maps and their matrix representations, kernels, images, composition, bijections, and rotations.
- [[matrix-rank]]: independent rows and columns, row-rank equals column-rank, rank inequalities, transpose products, and regularization.

#### Linear systems

- [[gaussian-elimination]]: elementary row operations, row echelon and reduced row echelon forms, general solution sets, CR decomposition, and inversion.
- [[lu-decomposition]]: elimination matrices, triangular solves, partial and full pivoting, LDU, LDLᵀ, and the route to Cholesky.
- [[determinant]]: signed volume, row-operation rules, products, block matrices, permutations, cofactors, adjugates, and Cramer's rule.
- [[matrix-inverse]]: existence, uniqueness, inverse identities, special matrix families, nilpotence, and one-sided inverses.

#### Orthogonality and least squares

- [[fundamental-subspaces]]: column, row, null, and left-null spaces, orthogonal complements, rank-nullity, and affine solution sets.
- [[orthogonality]]: orthogonal vectors and subspaces, complements, orthonormal bases, and orthogonal matrices.
- [[orthogonal-projections]]: closest points in subspaces, projector matrices, complementary projections, and the four fundamental spaces.
- [[least-squares]]: normal equations, projection geometry, full-rank and rank-deficient solutions, polynomial fitting, and ridge regularization.
- [[qr-decomposition]]: Gram-Schmidt, reduced and full QR, triangular coordinates, linear solves, and stable least squares.

#### Eigenvalues and quadratic forms

- [[complex-linear-algebra]]: complex vectors, conjugate transposes, Hermitian and unitary matrices, and conjugate eigenpairs.
- [[eigenvalues-and-eigenvectors]]: invariant directions, characteristic polynomials, eigenspaces, multiplicities, trace, determinant, and special matrix families.
- [[eigendecomposition]]: eigenbasis changes, diagonalizability, powers and matrix functions, similarity, the spectral theorem, and Rayleigh quotients.
- [[quadratic-forms]]: symmetric representations, eigenbasis geometry, Rayleigh quotients, and quadratic objectives.
- [[matrix-definiteness]]: sign classifications, eigenvalue and principal-minor tests, Gram matrices, geometry, and convexity.
- [[cholesky-decomposition]]: positive-definite triangular factorization, construction, solves, determinants, and semidefinite caveats.

#### Singular values and low-rank methods

- [[singular-value-decomposition]]: full and compact forms, singular triplets, fundamental subspaces, low-rank approximation, and conditioning.
- [[matrix-norms]]: spectral, Frobenius, nuclear, atomic, and Schatten norms, their rank inequalities, and stable rank.
- [[moore-penrose-pseudoinverse]]: SVD construction, Moore-Penrose conditions, least-squares and minimum-norm solutions, and projection matrices.
- [[principal-component-analysis]]: centered covariance, maximum-variance directions, SVD scores, explained variance, and optimal low-rank reconstruction.

### Calculus

- [[sequences]]: lists where order matters; indexing, enumeration, closed forms, recursion, equality, tuples, monotonicity, and boundedness.
- [[summation]]: sigma notation as a loop, empty and single-element sums, nested sums, the linearity and index-manipulation rules, and closed forms.
- [[series]]: partial sums, finite and infinite series, arithmetic series by pairing, and the Gaussian sum as its special case.
- [[real-functions]]: functions on subsets of the reals, pointwise operations and the function vector space, boundedness, and monotonicity.

#### Sequences and convergence

- [[convergent-sequences]]: the epsilon-neighbourhood and entry index, both forms of the limit definition, uniqueness, boundedness, null sequences, and worked epsilon proofs.
- [[limit-laws]]: sums, products, quotients, powers and roots of limits, the index shift, the failing converses, and the squeeze theorem.
- [[monotone-convergence]]: existence without naming the limit; geometric sequences, the polynomial-versus-exponential race, Bernoulli's inequality, and Euler's number.
- [[recursive-sequences]]: prove existence then solve for the value; Heron's method for square roots.
- [[limit-superior-and-inferior]]: infima and suprema of tails, their monotonicity, the band a bounded sequence oscillates in, and the convergence test they give.
- [[cauchy-sequences]]: convergence without a limit in hand, subsequences, Bolzano-Weierstrass, the subsequence criterion, and reordering.
- [[vector-sequences]]: componentwise convergence in $\mathbb{R}^d$, norms in place of absolute values, boundedness, and complex sequences.

#### Series and convergence

- [[convergent-series]]: partial sums, the vanishing-terms condition, geometric, harmonic and telescoping series, the Cauchy criterion, and direct comparison.
- [[absolute-convergence]]: absolute versus conditional convergence, the alternating series test, and the Riemann and Dirichlet rearrangement theorems.
- [[convergence-tests]]: the ratio and root tests as self-generated geometric comparisons, the exponential series, and radius of convergence.
- [[power-series]]: series as functions, the radius formula from the root test, and the Riemann zeta function's convergence threshold.
- [[double-series]]: order-dependent summation, Fubini's theorem under absolute convergence, and the Cauchy product with the exponential functional equation.

#### Limits and continuity

- [[limits-of-functions]]: accumulation points, the epsilon-delta and sequential definitions, limit laws and indeterminate forms, one-sided and infinite limits, and removable discontinuities.
- [[continuous-functions]]: the epsilon-delta definition, the sequential characterisation, the algebra of continuity, and the Dirichlet function.
- [[continuity-theorems]]: the intermediate value theorem by bisection, the extreme value theorem, and why compactness is needed for each.
- [[inverse-function-theorem]]: continuous strictly monotonic functions are invertible; roots, the exponential, and the logarithm laws that follow.
- [[uniform-continuity]]: one delta for the whole interval, the Heine-Cantor theorem, and why continuity on a compact interval gives integrability.
- [[sequences-of-functions]]: pointwise versus uniform convergence, the quantifier order that separates them, and the preservation of continuity.
- [[series-of-functions]]: the Weierstrass M-test, uniform convergence of power series on closed subintervals, and the trigonometric identities from the series.

#### Differentiation

- [[differentiable-functions]]: secants to tangents, the difference quotient, the tangent as best linear approximation, Weierstrass' criterion, and differentiability implying continuity.
- [[derivative-rules]]: constant, factor, sum, product, quotient, power, inverse and chain rules, and higher-order derivatives with the Leibniz rule.
- [[mean-value-theorem]]: critical points and Fermat's theorem, Rolle's theorem, and the consequences that turn derivative signs into monotonicity and Lipschitz bounds.
- [[lhopitals-rule]]: the extended mean value theorem, indeterminate forms and how to rewrite them, and repeated application.

#### Convexity and optimization

- [[convexity]]: chords and curvature, why local minima are global, the derivative tests, saddle points, and the higher-order derivative test.
- [[convex-optimization]]: constrained problems and feasible regions, convex sets and functions, the KKT conditions, and ridge regression as a constrained problem.
- [[lagrangian-duality]]: the dual function as a lower bound, weak duality and the duality gap, Slater's condition, and complementary slackness.

#### Integration

- [[riemann-integral]]: partitions, upper and lower sums, Riemann's criterion, linearity and additivity, the integral inequalities, and the mean value theorem for integrals.
- [[antiderivatives]]: the main theorem of calculus, uniqueness up to a constant, indefinite integrals, and the fundamental theorem.
- [[integration-techniques]]: integration by parts from the product rule, substitution from the chain rule, and partial fractions.
- [[improper-integrals]]: unbounded intervals and unbounded integrands as limits, the power integrals, comparison, and the integral test.
- [[taylor-series]]: approximating a function by the polynomial matching its derivatives at a point, the Lagrange remainder and the error bounds it gives, worked expansions of exp and sine, and the smooth function whose Taylor series is identically zero.
- [[fourier-series]]: building a periodic function from sines and cosines, the coefficient integrals as projections onto an orthogonal basis, the simplification for even and odd functions, the square wave worked out, and the complex-exponential form.
- [[rational-functions]]: polynomials and their linear factorization by long division, then zeros, poles and their order, removable gaps and why cancelling decides which is which, and the three cases of behaviour at infinity.
- [[numerical-integration]]: the trapezoid rule, its derivation from the trapezoid area and why interior nodes carry double weight, and where Simpson's rule improves on it.
- [[trigonometry]]: the unit circle, degrees against radians and why calculus insists on radians, the six ratios in a right triangle, and the identification of the triangle with a point on the circle that makes sine and cosine periodic.
- [[exponentials-and-logarithms]]: a reference sheet of the exponent and logarithm identities, with the product-to-sum rules that make log-likelihoods and cross-entropy work and the change-of-base identity that makes the base a convention.

### Probability

- [[probability-spaces]]: the $(\Omega, \mathcal{F}, \mathbb{P})$ triple; sample space, sigma-algebras, Kolmogorov axioms, union bound, continuity, Laplace and Bernoulli experiments.
- [[conditional-probability]]: updating on information; product and chain rules, multi-stage experiments, law of total probability, Bayes' theorem.
- [[independence]]: when information does not change a probability; pairwise vs mutual, physical vs stochastic, conditional independence, Simpson's paradox.
- [[random-variables]]: functions from outcomes to numbers; measurability, PMF/CDF/PDF, almost-sure events, conditioning, transforms, independence and i.i.d.
- [[pseudorandom-number-generation]]: linear congruential generators, seeds and periods, Knuth's conditions for a full period, rescaling to an interval, and why none of this is fit for cryptography.

### Distributions

- [[bernoulli-distribution]]: a single success/failure trial; the atom of the other distributions.
- [[binomial-distribution]]: number of successes in $n$ independent Bernoulli trials; the normal approximation at large $n$.
- [[geometric-distribution]]: trials until the first success; the memoryless discrete waiting time.
- [[poisson-distribution]]: counts of rare events at a fixed rate; the many-trials limit of the binomial.
- [[hypergeometric-distribution]]: successes when drawing without replacement; the finite-population binomial.
- [[uniform-distribution]]: equally likely over an interval; the continuous Laplace model.
- [[exponential-distribution]]: waiting time until the next Poisson event; the memoryless continuous distribution.
- [[normal-distribution]]: the Gaussian bell curve; central limit theorem, standard normal, three-sigma rule.
- [[constructing-random-variables]]: Kolmogorov existence and inverse-transform sampling; building any distribution from a uniform.
- [[chi-squared-and-gamma-distributions]]: the Gamma function as the factorial extended off the integers, chi-squared as a sum of squared standard normals, where the lost degree of freedom goes when the mean is estimated, and the Gamma distribution that contains both it and the exponential.
- [[t-distribution]]: what the standardized sample mean follows once the variance is estimated too: heavier tails than the normal, Cauchy at one degree of freedom, normal in the limit, and the normal-over-root-chi-squared construction it comes from.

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

### Information theory

- [[entropy]]: surprisal and average uncertainty, an explicit maximum-entropy proof, differential-entropy scaling, cross-entropy and perplexity calculations, and typicality in text generation.
- [[mutual-information]]: explicit entropy and KL derivations, binary and nonlinear examples, pointwise information, posterior information gain, Gaussian channels, and data processing.
- [[kullback-leibler-divergence]]: cross-entropy excess, nonnegativity, numerical asymmetry and support examples, explicit forward-versus-reverse mass behavior, Gaussian KL, and the ELBO identity.

### Limit theorems and statistics

- [[convergence-of-random-variables]]: the modes of convergence (almost sure, in probability, in distribution) and their hierarchy.
- [[law-of-large-numbers]]: sample averages converge to the mean; weak/strong laws, Monte Carlo integration.
- [[central-limit-theorem]]: normalized sums are asymptotically normal; the $1/\sqrt{n}$ rate, de Moivre-Laplace and its Stirling-based derivation, continuity correction.
- [[estimators]]: inferring model parameters from data; bias, mean squared error, the sample-variance $n-1$ correction.
- [[maximum-likelihood-estimation]]: the parameter that makes the data most probable; likelihood vs probability, worked Bernoulli and normal derivations.
- [[hypothesis-testing]]: null and alternative hypotheses, test statistics and critical regions, the asymmetry of type 1 and type 2 errors, significance level against the power function, the p-value and its uniformity under the null, and randomized tests for discrete statistics.
- [[likelihood-ratio-test]]: comparing how well two hypotheses explain the data, the log-likelihood ratio, the Neyman-Pearson lemma certifying it as the most powerful test at its level, the generalized version for composite hypotheses, and why the intuitive statistic is often the optimal one.
- [[z-and-t-tests]]: testing a normal mean with the variance known and unknown, one- and two-sided critical regions, the composite null the t-test really has, and the paired and unpaired two-sample versions with pooled variance.
- [[confidence-intervals]]: what the coverage statement is actually about and the three standard misreadings, pivots and inversion, intervals for a mean and for a variance, CLT-based approximate intervals with the Wilson, conservative and Wald versions for a proportion, and the duality with hypothesis tests.
- [[queueing-theory]]: Kendall notation for service systems, the M|M|1|0 chain and its blocking probability, the general M|M|s|c limiting distribution and its performance measures, Little's law, and why waiting time blows up hyperbolically as load approaches capacity.

### Algorithms

- [[analysis-of-algorithms]]: why benchmarking answers the wrong question, which operations get counted, the standard growth functions, and why exponentials ignore their base while polynomials cannot.
- [[solving-recurrences]]: turning a recursive algorithm's running time into a closed form by telescoping, verifying it by induction, and reading divide-and-conquer costs straight off the master theorem.
- [[karatsuba-multiplication]]: the schoolbook method's $n^2$ digit products, and the 1960 divide-and-conquer trick that buys the middle coefficient with one extra product for $O(n^{\log_2 3})$.
- [[searching]]: linear and binary search, the recurrences for each, and the decision-tree lower bounds showing both are optimal for their setting.
- [[elementary-sorts]]: bubble, selection and insertion sort as three readings of two loop invariants, their comparison and swap counts, and what stability means.
- [[merge-sort]]: divide and conquer sorting, the linear merge, and the decision-tree proof that no comparison sort beats n log n.
- [[quicksort]]: partitioning around a pivot, why the pivot choice decides everything, randomization, and median of medians.
- [[counting-sort]]: sorting without comparisons by tallying values, the prefix-sum scatter that makes it stable, and why neither version is in place.
- [[memoization-and-tabulation]]: overlapping subproblems and optimal substructure, memoization against tabulation, the six questions for a bottom-up solution, and collapsing the table to save space.
- [[knapsack]]: the 0/1 problem, why every greedy rule fails, both table orientations, pseudo-polynomial time, and the rounding scheme that gives a fully polynomial approximation.
- [[subset-sum]]: canSum through bestSum as variations on one recurrence, memoizing on the remainder, and pseudo-polynomial time explained through input length.
- [[sequence-alignment]]: longest common subsequence and Levenshtein edit distance on the same table, their differing base cases, and the two-row space collapse.
- [[maximum-segment-sum]]: the same problem at four complexities, from cubic brute force through divide and conquer to Kadane's linear scan.
- [[jump-game]]: minimum jumps by dynamic programming, inverting the table to store reach rather than cost, and the frontier that makes it linear.
- [[coins-in-a-line]]: a two-player game where greedy loses, and the parity strategy that guarantees a win without guaranteeing the maximum.
- [[data-streams]]: one-pass sublinear computation, why sampling records answers questions about entities wrongly, and reservoir sampling with its uniformity proof.
- [[sliding-window-counting]]: counting ones in the last N elements, why two counters assume uniformity, and DGIM's exponentially sized blocks in log-squared space.
- [[bloom-filters]]: membership testing against a set too large to store, why the structure has no false negatives, and how to size it.
- [[counting-distinct-elements]]: Flajolet-Martin cardinality estimation, why averaging the exponents is biased, and the moments of a stream with the second as a surprise number.

### Data structures

- [[abstract-data-types]]: bags, sets, stacks and queues as contracts rather than implementations, with the cost of each on sorted and unsorted arrays.
- [[linked-lists]]: nodes and references against contiguous arrays, the singly, doubly and circular forms, and which operations the pointers actually make cheaper.
- [[trees]]: rooted trees and their vocabulary, the full, complete and perfect distinction, binary trees, and the three depth-first traversal orders.
- [[binary-search-trees]]: the search-tree property, the three removal cases, and why insertion order alone can degrade every operation to linear.
- [[avl-trees]]: the balance factor, the Fibonacci bound proving logarithmic height, and the four rotations that restore it.
- [[b-trees]]: high fan-out for data on disk, splitting upward on insertion, borrowing and combining on removal, and why the height is the only cost that matters.
- [[heaps]]: the completeness and heap properties, the array layout, sinking and swimming, Floyd's linear construction, and heap sort.
- [[hash-tables]]: hash codes and index functions, separate chaining against open addressing, double hashing, sentinels for deletion, and the load factor.
- [[union-find]]: disjoint sets as representative trees, path compression, union by rank, and the inverse Ackermann bound the two give together.
- [[consistent-hashing]]: hashing keys and nodes into one circular ID space so a joining node disturbs only its successor's arc, the routing-table versus lookup-cost spectrum from complete graph to successor ring, and Chord's exponential finger tables reaching both in log n.

### Graphs

- [[graphs]]: vertices, edges, order and degree, graphs versus networks, why adjacency is not an equivalence relation, the handshaking lemma for undirected and directed graphs and what it says about average, odd and regular degrees, weighted graphs, complete graphs, density and sparse graphs, grid graphs, the moves of a knight and hypercubes, and storing a graph as a matrix, edge list or adjacency lists.
- [[walks-paths-cycles]]: the six kinds of walks on one example graph, why every walk contains a path, walks in directed graphs, subgraphs and induced subgraphs, acyclic graphs, and trees and forests with their unique paths, number of edges and leaves.
- [[connected-components]]: the components as equivalence classes, how many there are at least for a given number of edges, counting them with a traversal, weak versus strong connectivity in directed graphs and why a path in one direction is not enough for an equivalence relation, the condensation and why it has no cycles, random graphs, and why a giant component appears at an average degree of 1.
- [[breadth-first-search]]: visiting a graph level by level with a queue, why it costs $O(n^2)$ on a matrix and $O(n+m)$ on lists, when to mark a vertex, why it finds shortest paths in unweighted graphs and why no edge skips a level, and the way out of a maze.
- [[depth-first-search]]: recursive and iterative forms and when to mark a vertex, the right-hand rule in a maze, the DFS tree, pre and post numbers, classifying tree, back, forward and cross edges by their intervals, the white-path theorem, back edges as the test for cycles and the three colours, and Kosaraju's algorithm for strongly connected components.
- [[topological-ordering]]: dependency order on a DAG, reverse post-order of a depth first search with three-state cycle detection, and Kahn's in-degree peeling.
- [[shortest-path]]: the diameter, breadth first search on unweighted graphs and the shortest path tree, the triangle inequality and optimal substructure, Dijkstra with a priority queue, and Bellman-Ford with negative weights and negative-cycle detection.
- [[minimum-spanning-trees]]: spanning trees and total weight, the cut and cycle properties with their tie-breaking caveats, uniqueness under distinct weights, and Boruvka, Prim and Kruskal as three orders of applying the same cut property.
- [[all-pairs-shortest-paths]]: the cost table for repeating a single-source algorithm, Floyd-Warshall as a dynamic program over permitted intermediate vertices, Johnson's potential reweighting so Dijkstra can handle negative weights, and counting triangles from the trace of the cubed adjacency matrix.
- [[eulerian-graphs]]: walks and tours that use every edge once, the degree conditions for each on directed and undirected graphs, and Hierholzer's algorithm splicing cycles together in linear time.
- [[hamiltonian-graphs]]: visiting every vertex once, why that is NP-complete where the Eulerian question is linear, Held-Karp over subsets, the inclusion-exclusion count, and the grid, hypercube and Dirac cases that are easy.
- [[traveling-salesman]]: the cheapest Hamiltonian cycle, the reduction showing no constant-factor approximation exists in general, and the metric case where the triangle inequality gives the double-tree and Christofides guarantees.
- [[matchings]]: independent edge sets, maximal versus maximum and the factor-of-two greedy guarantee, Hall's theorem and Frobenius on regular bipartite graphs, and augmenting paths through Hopcroft-Karp and Edmonds' blossoms.
- [[graph-coloring]]: the chromatic number, why two colours are easy and three are NP-complete, greedy colouring and the degeneracy ordering, the degenerate bounds for trees and planar graphs, and Brooks' theorem.
- [[multirelational-graphs]]: multigraphs and edge types, multiplex layers, signed graphs, and structural balance as a parity condition on triads.
- [[bipartite-graphs]]: two-mode networks, odd cycles as the only obstruction, and the simple, weighted, Newman and overlap projections onto one vertex kind.
- [[connectivity]]: vertex and edge connectivity as removals-to-disconnection, separators and Menger's theorem, bridges and articulation points via Tarjan's low-values, and blocks with the block-cut tree.
- [[centrality]]: degree, closeness and betweenness, eigenvector centrality through power iteration, prestige on directed graphs, group measures, and Freeman's centralization between the star and the ring.
- [[communities]]: cliques and their k-core, p-clique and n-clique relaxations, the clustering coefficient, and clustering by Girvan-Newman, label propagation and Louvain modularity.
- [[diffusion]]: Rogers' adopter segments and the market share, the independent cascade and linear threshold models, spread maximization with the proof that it is NP-hard and the greedy algorithm, and the voter model with the probability of each consensus.
- [[link-prediction]]: scoring non-adjacent pairs by common neighbours, Jaccard, resource allocation, Adamic-Adar, Soundarajan-Hopcroft and preferential attachment, and how they were evaluated on co-authorship data.
- [[network-reduction]]: local, global, context and ego views of a large network, filtering by edge weight, and the inter- versus intra-edge split.
- [[network-statistics]]: why network data breaks the independence assumption, permutation tests, monadic and dyadic hypotheses, and the quadratic assignment procedure.

### Graph learning

- [[node-embeddings]]: encoder-decoder framing, random walks as sentences and DeepWalk's skip-gram objective, where the efficiency actually comes from, node2vec's biased second-order walk, whole-graph embeddings by aggregation, virtual node or anonymous walks, and the matrix-factorization view of the same idea.
- [[collective-classification]]: predicting all unknown labels together: homophily versus influence, the local/relational/collective-inference shape shared by all three classical methods, relational and iterative classification, and belief propagation with its loopy variant.
- [[graph-neural-networks]]: why shallow embeddings are transductive and feature-blind, permutation invariance as the design constraint, graph convolution as a learned neighbourhood aggregation, the self-transformation term, and what parameter sharing buys.

### Concurrency

- [[concurrent-programming]]: why multicore made this unavoidable, Amdahl's law and the ceiling the serial fraction imposes, and the difference between concurrency as structure and parallelism as execution.
- [[threads]]: processes against threads and what sharing an address space buys and costs, the 1:1, N:1 and M:N threading models, cooperative versus preemptive scheduling, and the Java thread API down to daemons, priorities and why exceptions do not cross threads.
- [[locking]]: interleavings and why i++ loses updates, counting the interleavings, race conditions, mutual exclusion with synchronized, deadlock's four conditions and global lock ordering, reentrancy, and the explicit Lock interface with fairness.
- [[java-memory-model]]: why caches and compiler reordering make writes invisible, the six happens-before rules, what volatile actually guarantees, and double-checked locking as the case where it all comes together.
- [[lock-free-programming]]: contention and priority inversion as the cost of locks, compare-and-swap and the read-compute-attempt-retry loop, atomics and atomic references, the ABA problem and stamped references, and non-blocking stacks and queues.
- [[safe-object-sharing]]: removing the shared or the mutable instead of synchronizing: safe publication, what final fields guarantee and how this can escape a constructor, and thread confinement with ThreadLocal.
- [[coordination-primitives]]: condition variables with wait and notify and why the check must be a while loop, notify versus notifyAll, semaphores, read-write locks, latches, barriers, exchangers and blocking queues, and cooperative interruption with the lost-wakeup problem.
- [[actor-model]]: isolated state reached only by message, mailboxes and behaviour, Akka's actor systems and hierarchies, at-most-once delivery, the two happens-before guarantees that make an actor's own mutable state safe, and hot-swapped behaviour as a state machine.

### Computer architecture

- [[integer-representation]]: unsigned integers, sign magnitude and one's complement and their two zeros, two's complement as arithmetic modulo $2^n$, sign extension, and byte ordering.
- [[floating-point]]: binary fractions and fixed point, IEEE 754's sign/exponent/mantissa split, the implicit leading bit and the biased exponent, denormals and special values, why precision is relative, guard/round/sticky and round-to-even, and where bfloat16 and the FP8 minifloats sit on the range-versus-precision axis.
- [[risc-v]]: an open RISC instruction set: CISC versus RISC and why x86 is a hybrid, the extension scheme, the register file and its caller/callee-saved contract, and the pseudo-instructions that lean on the hardwired zero register.
- [[risc-v-arithmetic-and-logic]]: the fixed two-source one-destination shape and why regularity is cheap, immediate operands, the two right shifts, NOT as XOR with all ones, building constants larger than 12 bits with lui, and what a compiler does with all of it.
- [[risc-v-data-transfer]]: a load-store architecture: byte addressing and little-endian order, the word/halfword/byte loads and their signed and unsigned forms, one addressing mode, pointers as addresses in registers, and why array subscripts scale by four.
- [[risc-v-control-flow]]: branches as compare-and-add-to-PC, why there is no branch-greater-than, basic blocks and why compilers want fewer and larger ones, and jal/jalr for reaching further and for linking a return address.
- [[risc-v-procedure-calls]]: the six steps of a call, argument and return registers, the stack growing downward, caller-saved versus callee-saved and why both classes exist, the frame pointer, and what recursion pushes.
- [[pagerank]]: importance as a recursive vote, the column-stochastic flow equation and its stationary-distribution reading, dead ends and spider traps, teleportation and the Google matrix, how it is computed on a web-sized graph, topic-specific and personalized variants, hubs and authorities, and link spam with TrustRank.

### Systems programming

- [[system-programming]]: the kernel as the thing between a program and the hardware, user against kernel mode, system calls as the controlled door between them and what that costs, and what POSIX standardizes.
- [[posix-file-io]]: file descriptors and the three-level indirection behind them, open/close and their flags and modes, read and write and why their return values are not optional, lseek, ftruncate and fsync.
- [[processes-and-signals]]: processes and the process tree, the segments of an address space and what a segfault really is, signals and handlers and masks, fork with copy-on-write, exec, wait, and zombies.
- [[interprocess-communication]]: the split between data transfer and shared memory, pipes as a bounded kernel buffer with backpressure, why unused ends must be closed, reimplementing the shell's pipe operator with dup2, FIFOs, POSIX semaphores and shared memory.
- [[sockets]]: domains and types, the call sequence for stream and datagram sockets, Unix domain sockets and why they are not TCP or UDP, socket pairs, network byte order, address structures and getaddrinfo.
- [[pthreads]]: what threads share and what they do not, creating and joining, passing values in and out and the lifetime problems in each direction, detached threads, mutexes and condition variables, and why errno is per-thread.
- [[measuring-time]]: calendar time against process time and why benchmarking needs the second, the epoch and broken-down time, formatting and parsing, user against system CPU time, interval timers and the three clocks they count against, and sleeping.

### Cryptography

- [[cryptography]]: confidentiality, integrity and authenticity as three separate guarantees, symmetric encryption and the Caesar cipher with why key space alone is not enough, the key distribution problem, public-key cryptography and what each direction of a key pair proves, what the simple picture leaves out, and a TLS cipher suite read as the map of the track.
- [[cryptographic-hash-functions]]: the check-digit analogy, the three practical requirements against preimage, second-preimage and collision resistance, the birthday bound, the avalanche effect computed on SHA-1, why speed matters for passwords and not otherwise, MD5 to SHA-3 as a history of broken hashes, SHA-1 from the inside with Merkle-Damgard, padding and the compression function checked against hashlib, and why the feed-forward is what makes it one-way.
- [[diffie-hellman]]: creating a key without sending it, the paint-mixing picture, the mathematics on a clock modulo p with a worked exchange, the discrete logarithm problem and why multiple exponents do not help Eve, the man in the middle, RSA with its 91-hour-clock example and the proof via Fermat's little theorem, RSA against Diffie-Hellman, digital signatures and why they sign a hash, certificates, authenticated key exchange, and forward secrecy.
- [[elliptic-curve-cryptography]]: chord-and-tangent point addition and why a line always meets the curve exactly once more, the point at infinity and the group, scalar multiplication and double-and-add, curves over a finite field, elliptic-curve Diffie-Hellman, why the curve discrete log buys shorter keys, keeping only x, and who chose the curve: P-256's unexplained seed, nothing-up-my-sleeve numbers, and Dual EC DRBG as a backdoor in a standard.

### Software design

- [[oop-design-principles]]: SOLID with the meme posters that make each one stick, plus composition over inheritance, programming to an interface, encapsulating what varies, and KISS.
- [[creational-patterns]]: factory method and the cost of making it static, abstract factory and why the family matters, singleton with eager, lazy, holder-idiom and enum forms and the serialization hole, and prototype with clone, copy constructors and serialization.
- [[structural-patterns]]: composite as recursion in the type system, where the managing methods go and what each choice costs, cycle prevention, and decorator as additive stacking instead of a class per combination.
- [[behavioural-patterns]]: strategy and state and why the same diagram means different things, observer with push against pull and the four ways it goes wrong, command and what turning a request into an object buys, and template method as inheritance's answer to strategy.
- [[iterator]]: traversal without exposing the representation, several iterators at once, ListIterator's between-elements position, removal and the fail-fast modification counter, and a linked-list implementation with its two trailing pointers.

### C

- [[c-language]]: C's Unix lineage and standards, the four phases from source to executable and which errors come from which, the two forms of #include, control flow and switch fall-through, and command-line arguments.
- [[c-types-and-variables]]: implementation-defined type sizes, enums and the three ways to get a boolean, format specifiers and why %n is a security hole, the operator precedence table and the bitwise trap in it, scope and the two unrelated meanings of static, and #define against const.
- [[c-pointers-and-memory]]: addresses and dereferencing, void and const pointers and how to read their declarations, why pointers-to-pointers exist, and the three storage durations with malloc, calloc and free.
- [[c-arrays-and-strings]]: arrays as addresses with no bounds checking, what is and is not zero-initialized, pointer arithmetic and why arr[i] means *(arr+i), null-terminated strings and what a missing terminator does, wide characters, and the conversion, comparison and classification functions.
- [[c-functions]]: prototypes, why everything is pass by value and what that forces, function pointers as C's behaviour parameter, qsort and the comparator that must not subtract, and macros with the two ways they bite.
- [[c-structs]]: grouping values, designated initializers and compound literals, anonymous, nested and arrays of structs, the arrow operator and why APIs take pointers to structs, and typedef.
- [[c-file-io]]: streams over file descriptors, the modes and which one destroys your file, the three buffering strategies and when a flush happens, reading and writing at three granularities, and why fgetc returns an int.

### C++

- [[cpp-types-and-variables]]: auto and decltype resolved at compile time, constexpr, the four named casts and when each applies, scoped enum classes, unions and why reading the wrong member is undefined in C++, and struct padding as a function of member order.
- [[cpp-classes]]: why the initializer list beats assigning in the body, the most vexing parse, explicit constructors, temporaries, and what const on a member function actually promises.
- [[cpp-inheritance]]: slicing, name hiding and why lookup never reaches the base, up- and down-casting with RTTI, why nothing is virtual by default, the access-specifier table, interfaces as pure virtual classes, and the diamond problem with virtual inheritance.
- [[cpp-overloading]]: member against free operators, why overloading && destroys short-circuiting, returning a reference from operator[] so assignment works, the dummy int that distinguishes postfix, conversion and literal operators, and the output operator.
- [[cpp-pointers-and-memory]]: new and delete against malloc and free, RAII as the central idea, references against pointers, parameter and return conventions, and unique, shared and weak pointers with what each costs.
- [[cpp-copy-and-move]]: the value category lattice, rvalue references and why a named one is an lvalue, the rule of five worked through a resource-owning class, and copy elision.
- [[cpp-templates]]: non-type parameters, explicit instantiation and compile times, full and partial specialization against overloading, variadic packs, perfect forwarding, template metaprogramming from type traits to tag dispatch and SFINAE, and concepts.
- [[cpp-containers-and-strings]]: C arrays on the heap and why RAII replaces the delete loop, std::array and vector with what reserve does, structured bindings, std::string and string_view, why wide string literals print as addresses, and raw literals.
- [[cpp-standard-library]]: numeric_limits and chrono, optional against any against variant, the container vocabulary that makes the algorithms generic, iterators and their adaptors, the algorithm catalogue, and why remove does not remove.
- [[cpp-stream-io]]: streams as typed formatting, manipulators as functions and why endl is not newline, the three state bits and the query functions in terms of them, why while(!eof()) reads once too many, and why a struct containing a std::string cannot be written to a binary file.
- [[cpp-functional]]: functors as callable objects with state, lambdas and what the compiler generates for them, capture by value against by reference as a lifetime question, mutable, and std::function as type erasure with its cost.

### C#

- [[csharp-language]]: the CLR, CIL and JIT compilation, assemblies and namespaces, the access modifiers and which ones are not, value against reference types with boxing, strings and their immutability, and control flow.
- [[csharp-classes]]: auto-properties and what they generate, abstract classes, the five parameter modes of ref, out, in, params and optional, ref locals and returns, expression-bodied members, interfaces, and the difference between overriding and hiding.
- [[csharp-collections-and-generics]]: arrays and the split between rectangular and jagged, Index and Range with the hat operator, indexers as user-defined subscripting, the collection hierarchy, and generics with the constraint vocabulary.
- [[csharp-delegates-and-events]]: delegates as type-safe function pointers, multicast invocation and what happens to the return values, Action, Func and Predicate, variance, and events as delegates the outside world may only subscribe to.
- [[csharp-lambdas-and-linq]]: lambdas and closures with the captured loop variable trap, deferred execution and why a query runs twice, method against query syntax, the whole operator catalogue, grouping, Distinct and why GetHashCode is not optional, joins and SelectMany.
- [[csharp-concurrency]]: threads and the obsolete Suspend, Resume and Abort, foreground against background, the thread pool and why it exists, data against task parallelism, Parallel.For and Invoke, PLINQ and its partitioning, and async/await with the await-inside-the-loop mistake.
- [[csharp-advanced]]: operator overloading as static methods, implicit against explicit conversions by lossiness, the four-way obligation between ==, Equals, GetHashCode and IEquatable, extension methods as the mechanism behind LINQ, and yield as a compiler-generated state machine.
- [[csharp-resource-management]]: the tracing, compacting, stop-the-world collector and what compaction implies, finalizers against IDisposable, the dispose pattern and what the disposing flag is for, using, and file I/O with lazy against eager reading.
- [[csharp-reflection-and-interop]]: assemblies, types and the MemberInfo family, the plugin pattern and why to leave reflection at the boundary, attributes and AttributeUsage, the dynamic type with ExpandoObject and DynamicObject, P/Invoke and marshalling, and COM.

### JavaScript

- [[javascript-language]]: var against let and const with the temporal dead zone, arrow functions, the four rules that decide what this is and why bind exists, the prototype chain and class as syntax over it, and modules with why imports are static.
- [[javascript-arrays-and-collections]]: arrays as objects and what makes one sparse, the mutating against non-mutating split, sorting by string unless given a comparator, the search, slice, splice, map and reduce catalogue, Set and Map with SameValueZero and reference equality, and the weak collections.
- [[javascript-async]]: the single thread and the event loop, tasks against microtasks, callback hell and which half of it promises actually fix, the three states and the chaining rules, the combinators, and async/await with what it buys over a chain.

### Databases

- [[sql-tables-and-constraints]]: DDL against DML, creating tables and reading the schema back from information_schema, the data types and why money is NUMERIC, NOT NULL and DEFAULT and the difference between omitting a column and writing NULL, primary keys, SERIAL and why the column list is not optional with it, composite keys, and ALTER TABLE.
- [[sql-queries]]: the order a query is evaluated in and what it explains, projection and selection, expressions and aliases, NULL as unknown with the three-valued truth tables, type conversion, the set operators, DISTINCT applying to the whole row, ORDER BY and pagination, and GROUP BY with what each aggregate does to a NULL.
- [[sql-joins]]: a join as a cross product with a condition, the five kinds and which unmatched rows each keeps, NATURAL JOIN and why a schema change silently breaks it, ON against WHERE and how a filter turns an outer join into an inner one, self-joins, and window functions.
- [[sql-subqueries-and-views]]: subqueries in FROM, SELECT and WHERE, correlated subqueries, why a semi-join needs no DISTINCT, NOT IN against NOT EXISTS, common table expressions, views as a stored query against CREATE TABLE AS as a stored result, materialized views, and bulk loading.

### Cloud computing

- [[aws-fundamentals]]: the five NIST criteria and the capex-for-opex trade, IaaS against PaaS against SaaS as a responsibility table, regions, availability zones and what an edge location actually is, the shared responsibility model, IAM with policies, groups, roles and the three policy kinds, MFA and access keys, and budgets.
- [[aws-ec2-and-storage]]: launching an instance and what user data is named after, key pairs and Instance Connect, elastic IPs, reading an instance type, security groups with their defaults and the timeout-against-refused diagnostic, the seven purchasing options, EBS and what block storage means, snapshots, AMIs and Image Builder, the ephemeral instance store, EFS and FSx.
- [[aws-load-balancing-and-scaling]]: vertical against horizontal scaling and how elasticity, agility and high availability differ from both, load balancers and the four types with what the layer buys, target groups, auto scaling groups and launch templates, and the five scaling policies split by whether the trigger is a measurement, a clock or a forecast.
- [[aws-s3]]: buckets with a global namespace and regional data, keys and why there are no directories, the 5 TB and 5 GB limits, metadata, tags and versions, user- against resource-based policies, what a Principal adds, and Block Public Access.

### Other languages

- [[python-data-model]]: notes from the first two chapters of Fluent Python: the dunder protocols and why two of them make a class a sequence, repr against str, default truthiness, comprehensions and generator expressions, tuples as records, unpacking, deque, slices as objects, and array against bisect.
- [[java-records]]: what a one-line record declaration generates, the restrictions and why transparency is the point rather than a limitation, shallow immutability, and canonical against compact constructors.
- [[spring-dependency-injection]]: dependency injection as an instance of inversion of control, the container and the application context, @Component against @Bean, component scanning and why a bean above the main package is invisible, the three injection styles and why constructor injection wins, qualifiers, profiles, the lifecycle, stereotypes, and scopes.
- [[kotlin-from-java]]: the same bytecode from a different compiler, entry points, semicolons, the implicit imports behind println, val against var, why a declaration with no initializer cannot infer a type, and final as the default rather than a keyword.

### Tooling

- [[git]]: the config levels, the working-directory/staged/committed lifecycle, remotes, branches as movable pointers, fast-forward versus three-way merges, and resolving conflicts.
- [[makefiles]]: rules, targets, dependencies and the tab that must not be spaces, and the timestamp comparison that is the whole of make, including the stale-binary failure that a missing dependency causes.
- [[uv]]: one tool for projects, dependencies, environments, tools and interpreters: uv run and why nothing needs activating, pyproject.toml against the lock file, workspaces for a monorepo, uvx for tools, and managed Python versions.

### Theory of computation

- [[formal-languages]]: alphabets, words, and languages; operations, the canonical order, homomorphisms.
- [[decision-problems]]: problems as languages, deciding vs generating vs enumerating, and why deciding separates from recognizing for Turing machines.
- [[kolmogorov-complexity]]: shortest-program description length, incompressible strings, invariance, and the distinction between algorithmic complexity and probabilistic surprisal.
- [[finite-automata]]: DFA and NFA, regular languages, product construction, subset construction; then the weighted extension, with the initial and final weight functions λ and ρ, path weight versus stringsum versus allsum, the matrix-inverse normalizer and its spectral condition, probabilistic automata, weight pushing, and termination as accessible-implies-co-accessible.
- [[pumping-lemma]]: proving non-regularity via the pigeonhole loop and the Kolmogorov method.
- [[context-free-languages]]: grammars, derivations, and parse trees; ambiguity and derivation sets, Dyck languages, reachable and generating symbols, pushdown automata and their infinite configuration space, why determinism costs power here, and the two-stack jump to Turing completeness inside the Chomsky hierarchy; then the weighted extension, with tree weights and stringsums, the allsum as a nonlinear system, termination as extinction of a branching process (generation levels and the first-moment matrix), weight pushing for grammars, and weighted pushdown automata.
- [[turing-machine]]: the tape model, recursively enumerable vs recursive, computable functions, multi-tape and nondeterministic robustness, the Church-Turing thesis, encoding machines.
- [[cellular-automata]]: a grid of cells that all follow the same local rule, with its formal definition, the Moore and von Neumann neighbourhoods, the 256 elementary rules and their numbering (rules 90, 30 and 110), Conway's Game of Life with still lifes, oscillators, spaceships, the glider gun and short Python code, why its future can't be predicted in general, and the step from grids to networks.
- [[undecidability]]: counting machines against languages, the diagonal language no machine recognizes, Turing ($\leq_R$) and many-one ($\leq_{EE}$) reduction, the universal language, halting, emptiness and equivalence, and Rice's theorem.
- [[computational-complexity]]: time and space on a multi-tape machine, why constants are meaningless and $O$/$\Omega$/$\Theta$/$o$ therefore exist, Blum's speedup theorem, P/PSPACE/DLOG/EXPTIME and their nondeterministic twins, the hierarchy theorems, Savitch's theorem and PSPACE = NPSPACE.
- [[np-completeness]]: verifiers and VP = NP, polynomial reduction, NP-hard vs NP-complete, Cook's theorem, and the SAT / 3SAT / CLIQUE / independent set / vertex cover chain.

## Papers

- [[align-and-translate-2014]]: "Neural Machine Translation by Jointly Learning to Align and Translate" (Bahdanau et al., 2014); attention invented to fix the fixed-length-vector bottleneck, and the alignment matrix that made it legible.
- [[attention-2017]]: "Attention Is All You Need" (Vaswani et al., 2017), the Transformer.
- [[gpt2-2019]]: "Language Models are Unsupervised Multitask Learners" (Radford et al., 2019), GPT-2.
- [[gpt3-2020]]: "Language Models are Few-Shot Learners" (Brown et al., 2020), GPT-3; in-context learning and the zero/one/few-shot settings, and the aggregate plot showing larger models use their context better.
- [[clip-2021]]: "Learning Transferable Visual Models From Natural Language Supervision" (Radford et al., 2021), CLIP's web-scale image-text pretraining, generated zero-shot classifiers, transfer results, and limitations.
- [[visualbert-2019]]: "VisualBERT: A Simple and Performant Baseline for Vision and Language" (Li et al., 2019); regions as extra BERT tokens, the ablation isolating early fusion and paired pretraining, and attention heads that ground entities without supervision.
- [[vilbert-2019]]: "ViLBERT: Pretraining Task-Agnostic Visiolinguistic Representations" (Lu et al., 2019); two streams joined by co-attentional layers that swap keys and values, masked regions supervised by KL over detector classes, and cacheable retrieval.
- [[flamingo-2022]]: "Flamingo: a Visual Language Model for Few-Shot Learning" (Alayrac et al., 2022); a frozen vision encoder and frozen LM joined by a Perceiver Resampler and zero-initialized gated cross-attention, interleaved web data, and freezing beating fine-tuning.
- [[flan-2021]]: "Finetuned Language Models Are Zero-Shot Learners" (Wei et al., 2021), FLAN; instruction tuning built from 62 existing datasets via ten hand-written templates each, held-out task clusters, and the ablations showing instructions carry the gain while extra phrasings mostly do not.
- [[instructgpt-2022]]: "Training language models to follow instructions with human feedback" (Ouyang et al., 2022), the three-stage InstructGPT recipe, its user-preference results, alignment-tax ablation, limitations, and place between GPT-3 and ChatGPT.
- [[flan-scaling-2022]]: "Scaling Instruction-Finetuned Language Models" (Chung et al., 2022), Flan-PaLM and Flan-T5; 1,836 tasks, diminishing returns past 282, and why leaving chain-of-thought out of the mixture destroys reasoning.
- [[zero-shot-reasoners-2022]]: "Large Language Models are Zero-Shot Reasoners" (Kojima et al., 2022); "Let's think step by step" as a task-agnostic trigger, its two-prompt structure, and where reasoning aloud helps or hurts.
- [[faithful-cot-2023]]: "Faithful Chain-of-Thought Reasoning" (Lyu et al., 2023); a symbolic chain executed by a deterministic solver, faithful by construction, plus the cleanest head-to-head of Standard, CoT, least-to-most, and Faithful CoT.
- [[sample-consistency-2024]]: "Calibrating Large Language Models with Sample Consistency" (Lyu et al., 2024); confidence read off how much sampled generations agree, and, as a by-product, the broadest accuracy comparison of prompting strategies across eight models.
- [[neural-text-degeneration-2020]]: "The Curious Case of Neural Text Degeneration" (Holtzman et al., 2020), degeneration under maximization and nucleus sampling.
- [[tokens-to-characters-2025]]: "From Language Models over Tokens to Language Models over Characters" (Vieira et al., 2025); converting a token-level LM into a character-level one by marginalizing over tokenizations, and the prompt-boundary problem.
- [[cove-2017]]: "Learned in Translation: Contextualized Word Vectors" (McCann et al., 2017), CoVe; transferring a translation encoder.
- [[elmo-2018]]: "Deep Contextualized Word Representations" (Peters et al., 2018), ELMo; deep biLM features, a learned combination of all layers.
- [[bert-2018]]: "BERT: Pre-training of Deep Bidirectional Transformers" (Devlin et al., 2018), the finetuned bidirectional encoder.
- [[roberta-2019]]: RoBERTa: A Robustly Optimized BERT Pretraining Approach (Liu et al., 2019), showing how dynamic masking, packed long inputs, larger batches, more data, and longer training strengthen BERT's MLM recipe.
- [[albert-2019]]: ALBERT: A Lite BERT for Self-supervised Learning of Language Representations (Lan et al., 2020), factorized token embeddings, shared parameters across depth, and sentence order prediction.
- [[t5-2019]]: Exploring the Limits of Transfer Learning with a Unified Text-to-Text Transformer (Raffel et al., 2020), the T5 framework, C4 corpus, span corruption, and scaling study.
- [[gpt1-2018]]: "Improving Language Understanding by Generative Pre-Training" (Radford et al., 2018), GPT-1; the pretrain-then-finetune decoder with task-aware input transformations.
- [[adapters-2019]]: "Parameter-Efficient Transfer Learning for NLP" (Houlsby et al., 2019), adapter tuning; frozen BERT plus small bottleneck modules.
- [[freezing-layers-2019]]: "What Would Elsa Do? Freezing Layers During Transformer Fine-Tuning" (Lee et al., 2019), how many final layers actually need to be trainable.
- [[diff-pruning-2020]]: "Parameter-Efficient Transfer Learning with Diff Pruning" (Guo et al., 2020), learning a sparse task-specific update with a relaxed $L_0$ penalty.
- [[bitfit-2021]]: "BitFit: Simple Parameter-efficient Fine-tuning" (Ben-Zaken et al., 2021), training only the bias terms of a frozen BERT.
- [[lora-2021]]: "LoRA: Low-Rank Adaptation of Large Language Models" (Hu et al., 2021), parameter-efficient finetuning via low-rank weight updates.
- [[nplm-2003]]: "A Neural Probabilistic Language Model" (Bengio et al., 2003); the first neural language model, a next-word predictor over an n-gram window with learned word feature vectors, whose parameters scale linearly rather than as $|\Sigma|^n$.
- [[word2vec-2013]]: "Efficient Estimation of Word Representations in Vector Space" (Mikolov et al., 2013), word2vec.
- [[word2vec-phrases-2013]]: "Distributed Representations of Words and Phrases" (Mikolov et al., 2013), negative sampling, subsampling, phrases.
- [[word2vec-explained-2014]]: "word2vec Explained" (Goldberg & Levy, 2014), derivation of the negative-sampling objective.
- [[glove-2014]]: "GloVe: Global Vectors for Word Representation" (Pennington et al., 2014), count-based word vectors.
- [[implicit-mf-2014]]: "Neural Word Embedding as Implicit Matrix Factorization" (Levy & Goldberg, 2014), SGNS = shifted-PMI factorization.

