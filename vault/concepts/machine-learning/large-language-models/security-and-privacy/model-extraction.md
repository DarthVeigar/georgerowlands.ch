---
title: Model Extraction
type: concept
created: 2026-08-02
updated: 2026-08-10
tags: [security, transformer]
status: draft
sources: ["src:e5a8bd7553", "src:53957e6d3d"]
---

# Model Extraction

A deployed model is reachable only through its API: you send an input, you get an output. **Model extraction** asks how much of the model that channel gives away. The answer is uncomfortable. Depending on what the API returns, an adversary can recover a working imitation, the exact numerical weights of a small network, or, for a production language model, the size of its hidden layer and the weights of its final layer.

The motivation is that everything else is secret. The GPT-4 technical report states outright that it contains "no further details about the architecture (including model size), hardware, training compute, dataset construction, training method, or similar". Extraction is the attempt to recover some of that from the outside, and it matters because the withheld details represent the vendor's investment: the architecture search, the data pipeline, and the training run.

## The threat model

The model is simple. A victim model $f$ sits behind a prediction API. The adversary chooses inputs $\mathbf{x}_1,\dots,\mathbf{x}_q$, observes the responses $f(\mathbf{x}_1),\dots,f(\mathbf{x}_q)$, and from those pairs builds its own $\hat f$.

![An ML service holding a database answers queries x1 through xq from an extraction adversary, returning f(x1) through f(xq), from which the adversary builds its own model f-hat.|520](../../../../assets/model-extraction/threat-model.png)

Write $f : \mathcal{X} \to \mathcal{Y}$ for the target, mapping a $d$-dimensional input to an output, and $\hat f$ for the adversary's reconstruction. What the adversary can achieve depends on two things.

The first is **what the API returns**. A full vector of scores gives away far more per query than a single class label, and a language-model API that returns the top few log-probabilities sits somewhere in between.

The second is **what counts as success**. The weakest useful notion is agreement on the data you care about, the **test error** over a test set $D$,

$$
R(f, \hat f) = \frac{1}{|D|}\sum_{(\mathbf{x}, y)\in D} \mathbb{1}\!\left[f(\mathbf{x}) \ne \hat f(\mathbf{x})\right],
$$

where $\mathbb{1}[\cdot]$ is $1$ when the condition holds and $0$ otherwise. So the sum counts the inputs in $D$ on which the two models disagree, and dividing by $|D|$ turns that into a fraction: $R = 0.03$ means the copy differs from the target on 3% of the test set and matches it on the other 97%.

:::warning This measures agreement, not correctness
The label $y$ is carried along by $D$ and never used. The condition inside the indicator compares $\hat f(\mathbf{x})$ against $f(\mathbf{x})$, the *target model's* answer, and never against the true answer.

That is deliberate rather than sloppy. The adversary wants a copy of the model, not a good classifier, so a copy that faithfully reproduces the target's mistakes is a **better** copy and scores lower here, while a copy that quietly corrects them scores worse. The two ideas are worth separating by name: **accuracy** is agreement with $y$, and **fidelity** is agreement with $f$. Extraction is measured on fidelity.
:::

A far stronger notion is **functional equivalence**, agreement everywhere,

$$
\forall\, \mathbf{x} \in \mathcal{X}, \quad \hat f(\mathbf{x}) = f(\mathbf{x}).
$$

The gap between them is what separates the attacks below. Reaching low test error is ordinary machine learning: collect outputs and train on them. Reaching functional equivalence means solving for the parameters themselves.

## Copying behavior: distillation

The cheapest attack is not really an attack. **Distillation** trains one model on the outputs of another: a large **teacher** answers a set of inputs, and a smaller **student** is trained to reproduce those answers instead of ground-truth labels. It was invented for compression, to fit a capable model onto a phone, and in that setting it is entirely legitimate.

It appears here because the same procedure pointed at someone else's API is the cheapest way to copy a model. Nothing about the method changes. What changes is who owns the teacher.

![A large teacher network and a small student network drawn side by side over a shared dataset, with knowledge distilled from the teacher and transferred into the student.|620](../../../../assets/model-extraction/teacher-student.png)

### Why learning from a model beats learning from the world

The student is not merely imitating a shortcut. Its learning problem is genuinely easier than the one the teacher solved, for two reasons.

**The labels carry more information.** A ground-truth label names one class. A teacher's output is a distribution over all of them, so it says not just "this is a husky" but "this is a husky, somewhat plausibly a malamute, and definitely not a canoe". Those relative magnitudes encode what the teacher learned about how classes relate, and they give the student a far richer target per example. The same holds for a language model, whose next-token distribution ranks the whole vocabulary instead of naming one continuation.

**The data is noiseless.** The teacher is a function, so querying it twice on the same input gives the same answer, and the resulting dataset contains no mislabeled or mutually contradictory examples. Real corpora contain both. A network of sufficient capacity can therefore fit the pairs $(\mathbf{x}, f(\mathbf{x}))$ exactly, which is not true of the noisy data the teacher itself was trained on.

So the adversary solves a cleaner problem than the victim did, on a smaller budget. That is the economic argument for imitation, and it is also why parameter-level attacks give way to this one as models get large: the goal drops from functional equivalence back to low test error, and equation solving gives way to fitting.

### Alpaca, and distillation as a gift

The case that made this concrete was Alpaca, which turned a base LLaMA into a usable instruction-following chatbot for a few hundred dollars of API credit.

![175 hand-written seed tasks are expanded by a teacher model into 52,000 instruction-response pairs, which then supervise the finetuning of an open base model.|620](../../../../assets/model-extraction/alpaca-pipeline.png)

Start from 175 hand-written seed tasks, prompt a commercial model to generate many more in the same style, keep 52,000 of the resulting instruction-response pairs, and use them for the supervised stage of [[instruction-tuning]] on LLaMA 7B. The student never sees the teacher's weights and needs nothing but ordinary API access.

What this bought is worth being precise about. LLaMA was released as a **base** model, good at continuing text and bad at answering an instruction, because it had never been through instruction tuning. Meta had spent the pretraining compute and stopped there. Alpaca supplied the missing stage using someone else's model as the annotator, and the result behaved like an assistant.

So the same operation reads two ways depending on where you stand. To the open-model community it made capable instruction-following models available to people who could never afford the human annotation that produced the original, and it set off the wave of open chat models that followed. To the vendor whose model did the annotating, it is their product being used to build a competitor. Nothing about the technique distinguishes these cases.

### What imitation does not transfer

A distilled model sounds convincing immediately, which makes it easy to overclaim. Gudibande et al. tested whether it is convincing all the way down.

![Crowdworker preference against ChatGPT stays flat as the amount of imitation data grows from 25 million to 150 million tokens, instead of climbing toward parity.|420](../../../../assets/model-extraction/imitation-eval.png)

Adding imitation data does not close the gap. The curve is flat: a model trained on 150 million tokens of teacher output is rated about as good as one trained on 25 million. Crowdworkers score the imitation model highly because they are largely scoring style, and style saturates almost immediately. The underlying capability is set by the base model's pretraining, which no amount of imitation data changes.

Distillation yields a **shallow copy**. It reproduces the surface behavior of the teacher cheaply and reproduces its competence hardly at all. Read against the definitions above, imitation buys agreement on the inputs people actually type, which is low test error, and nothing like functional equivalence.

Shallow does not mean useless, and it does not mean safe. A copy that merely resembles the target is enough to attack it, because adversarial prompts optimized against open models transfer to closed ones.

![An adversarial suffix optimized against open models transfers to a closed commercial chatbot without ever querying it during the optimization.|660](../../../../assets/model-extraction/transfer-attack.png)

This inverts the usual reading of the shallow-copy result. If you wanted a competitor, the shallow copy disappoints. If you wanted a local stand-in to optimize an attack against, so that gradients are available where the real target offers none, resemblance is sufficient and the copy has done its job. That is the surrogate the transfer attacks on [[adversarial-examples]] and [[jailbreaks]] rely on.

### Distilling reasoning

Reasoning models sharpened the problem. When a model is trained to produce intermediate steps before its answer (see [[prompting]]), those steps are themselves high-quality supervision, and finetuning a small model on a large model's traces transfers reasoning ability far better than finetuning on answers alone.

The deployed countermeasure was to **stop showing the traces**. Reasoning models began returning only a short summary of their intermediate work, with providers threatening to ban accounts that probed for the raw chain.

It did not hold. Zhang, Morris and Shmatikov introduced **trace inversion**: train a model that, given only the inputs, the final answers, and whatever summary the target exposes, generates synthetic detailed traces. Finetuning Qwen-2.5-7B-Instruct on traces inverted from GPT-5 mini raised MATH500 from 56.8% to 77.6%, and JEEBench from 11.7% to 42.3%, against finetuning on the answers and summaries alone.

The pattern recurs throughout this page. Withholding a field narrows the channel without closing it, because what remains still correlates with what was hidden, and a model can be trained to exploit that correlation.

### Detecting distillation

Because distillation needs no privileged access, the only place to stop it is at the API, by noticing that a customer's traffic looks like dataset construction rather than use. Anthropic has described [detecting and preventing distillation attacks](https://www.anthropic.com/news/detecting-and-preventing-distillation-attacks) against Claude, and the reported scale sets the terms: over **16 million exchanges across roughly 24,000 fraudulent accounts**, with individual campaigns ranging from 150,000 exchanges to 13 million.

The detection signals are properties of the traffic rather than of any single request:

- **Volume concentrated in a few areas**, rather than the spread of topics a population of real users produces.
- **Highly repetitive structure**, since generating training data means issuing the same template many times.
- **Content that maps onto what is most valuable for training**, which is a different distribution from what people ask when they want an answer.
- **Coordinated activity across many accounts**, which is what fraud looks like once one account's volume would be conspicuous.

These feed classifiers and behavioral fingerprinting, alongside stricter verification for the account categories that were being abused, and detection aimed specifically at elicitation of chain-of-thought for building reasoning data.

Two limitations are worth keeping in view. The signals are statistical properties of a *traffic pattern*, not of any individual request, so each request in isolation looks legitimate, and an attacker who spreads volume thinly enough across enough accounts is describing the defense's blind spot. And Anthropic states plainly that **"no company can solve this alone"**, since a distiller rejected by one provider simply moves to another. Detection here is an economic measure that raises the cost of a copy, not a mechanism that prevents one.

## Copying parameters: weights as a key

The parameter-recovery attacks borrow their structure from cryptanalysis, and the analogy is the attackers' own, not a teaching device laid on afterward. Canales-Martínez et al. (2023) frame extraction as key recovery under a chosen-plaintext attack.

![A block cipher and a neural network drawn side by side. The cipher mixes a plaintext with round keys K0 and K1 through S-boxes and a permutation. The network mixes inputs with weight matrices W0 and W1 through a step non-linearity. Plaintext corresponds to inputs and key to weights.|700](../../../../assets/model-extraction/cryptanalysis-analogy.png)

In a block cipher, the plaintext is public, the round keys $K_0, K_1$ are secret, and the attacker who can choose plaintexts and see ciphertexts tries to solve for the keys. In a network, the input is public, the weight matrices are secret, and the attacker who can choose inputs and see outputs tries to solve for the weights. The nonlinearity between layers plays the part of the S-box.

The analogy also sets the standard. Cryptanalysis wants the actual key, not a function that usually agrees with the cipher, so these attacks aim at the exact numerical parameters.

### A logistic regression costs $d+1$ queries

Start with the simplest realistic victim, a binary logistic regression with parameters $\mathbf{w}\in\mathbb{R}^d$ and $b\in\mathbb{R}$, returning a probability

$$
f_1(\mathbf{x}) = \sigma\!\left(\mathbf{w}^\top\mathbf{x} + b\right), \qquad \sigma(t) = \frac{1}{1 + e^{-t}}.
$$

There are $d+1$ unknowns. The attack is immediate once you read a query response as an equation rather than as a prediction, because $\sigma$ is invertible and its inverse is exactly the [[logits|logit]] function. Applying $\sigma^{-1}$ to the returned confidence undoes the squashing and exposes the linear part,

$$
\mathbf{w}^\top\mathbf{x}_i + b = \sigma^{-1}\!\left(f_1(\mathbf{x}_i)\right) = \ln\frac{f_1(\mathbf{x}_i)}{1 - f_1(\mathbf{x}_i)},
$$

in which everything on the right is known and $\mathbf{w}, b$ are not. That is one **linear equation in $d+1$ unknowns**. Query $d+1$ random inputs and, with probability one for inputs in general position, the resulting system is square and non-singular, so [[gaussian-elimination]] returns the parameters exactly. Every weight recovered, in $d+1$ queries.

The uncomfortable lesson is not about logistic regression. It is that **returning a confidence value, rather than a label, hands the adversary a constraint on the parameters with every call**, and the model is broken once enough constraints accumulate to pin them down. Confidence scores are a standard, useful API feature, which is what makes this awkward.

### Label-only access

Suppose the API is stingier and returns only the predicted class,

$$
f(\mathbf{x}) = \mathrm{sign}(\mathbf{w}^\top\mathbf{x} + b).
$$

Now a query returns a single bit, and the equation above is gone. But the bit still leaks position, because the one place where it changes is the decision boundary. The extension is due to Lowd and Meek (2005). Pick two inputs $\mathbf{x}_{-1}, \mathbf{x}_{+1}$ that the model labels differently, then **binary search** along the segment between them: at each step, query the midpoint and keep the half whose endpoints still disagree. The interval halves every query, so after a modest number of steps you have a point $\mathbf{x}^\ast$ sitting arbitrarily close to the boundary, where

$$
\mathbf{w}^\top\mathbf{x}^\ast + b = 0.
$$

![A two-class scatter split by a dashed decision boundary, with a red dashed segment joining a point on each side and a cross marking where it crosses the boundary.|380](../../../../assets/model-extraction/label-only-boundary.png)

That is a linear equation again, so the previous attack resumes: gather $d+1$ boundary points and solve the homogeneous system. One caveat comes free with the homogeneity. Every equation now has right-hand side zero, so scaling $(\mathbf{w}, b)$ by any non-zero constant satisfies them all. The boundary determines the parameters only up to that scale factor, which is exactly right, since $\mathrm{sign}(\cdot)$ cannot distinguish $(\mathbf{w}, b)$ from $(2\mathbf{w}, 2b)$ in the first place. Nothing was lost, and the ambiguity is in the model rather than in the attack.

### One hidden layer

The next case is a network with a single $\mathrm{ReLU}$ hidden layer,

$$
f(\mathbf{x}) = \mathbf{W}^{(1)}\mathrm{ReLU}\!\left(\mathbf{W}^{(0)}\mathbf{x} + \mathbf{b}^{(0)}\right) + \mathbf{b}^{(1)}.
$$

This is no longer linear, so a single query is no longer a linear equation. But it is **piecewise** linear, and that is nearly as good. Fix an input and note which hidden units are active, meaning which coordinates of $\mathbf{W}^{(0)}\mathbf{x} + \mathbf{b}^{(0)}$ are positive. On the whole region of input space where that active set is unchanged, every $\mathrm{ReLU}$ is either the identity or zero, so $f$ collapses to a genuine affine function of $\mathbf{x}$. Input space is therefore carved into convex cells, and $f$ is affine on each.

![A convex region subdivided into flat polygonal cells, each labeled as a piecewise linear cell, which is the shape a ReLU network cuts input space into.|360](../../../../assets/model-extraction/piecewise-linear-cells.png)

The attack follows the geometry. Inside a cell, $f$ is affine and the $d+1$-query attack recovers its coefficients. The walls between cells are the inputs where some unit flips between active and inactive, that is, where $\mathbf{W}^{(0)}_{j,:}\mathbf{x} + b^{(0)}_j = 0$ for a particular unit $j$. Each wall is a hyperplane whose normal direction *is* that unit's weight row, so finding the walls recovers $\mathbf{W}^{(0)}$ one unit at a time, and the affine pieces then give up $\mathbf{W}^{(1)}$.

### Deeper networks

Pushing this past one hidden layer works, but the clean argument does not survive intact. Each additional layer composes another partition on top of the first, the cells multiply, and the attack needs a set of tricks to keep the units separated and to decide the sign of each recovered weight.

Precision becomes the binding constraint. The attacks read layer structure off tiny differences between outputs at nearby inputs, effectively finite-difference derivatives, so they need the API's exact numeric values. Canales-Martínez et al. depend on precisely this, which makes rounded or noised outputs a real defense rather than a cosmetic one.

The reported costs on small ReLU networks show both the reach and the fragility (Carlini et al. 2020), with two attack configurations per architecture:

![Query counts and worst-case parameter error for cryptanalytic extraction of six small ReLU networks, with two attack configurations reported for each of the first four architectures. The dagger marks a run that spent more queries and still failed to reach a bounded error.|660](../../../../assets/model-extraction/extraction-cost-table.png)

Read the last column carefully, because it is not an error rate but a worst-case parameter error. A value of $2^{-30}$ means every recovered weight matches the true one to roughly nine decimal places, which is extraction in the cryptanalytic sense and not merely a good approximation. The $\dagger$ row is a failed run: more queries spent, no bounded error achieved. Query cost is also only loosely tied to parameter count, and the 10-20-20-1 network is harder than one with two hundred times as many parameters.

None of this reaches a real language model. These are small, fully connected, $\mathrm{ReLU}$-only networks. [[residual-connections]], [[attention]], [[layer-normalization]] and smooth activations are all outside what the method handles, and scaling to billions of parameters is not on the table. Parameter-level extraction of a production model remains open, and these attacks are for now of mainly theoretical interest.

So for large models the goal drops back from functional equivalence to low test error, and equation solving gives way to the distillation above.

## Stealing part of a production model

Carlini et al. (2024) change the question. Instead of the whole model, target one well-chosen piece, in the spirit of a cryptanalytic result that breaks a reduced-round version of a cipher rather than the full construction. Can the attacker learn the model's hidden size? Its final layer?

The opening is structural. A [[transformer]] doing [[language-modeling]] ends by projecting a hidden state onto the vocabulary.

![Input text is one-hot encoded, multiplied by an embedding matrix into input embeddings, passed through the transformer stack to an output embedding of width h, then multiplied by the transposed matrix to give logits of length V and a predicted token. A callout marks the vocabulary size as known and much larger than the unknown hidden dimension.|720](../../../../assets/model-extraction/transformer-output-pipeline.png)

Write $h$ for the hidden width and $V$ for the vocabulary size. (The [[logits]] page writes $d$ for this same width. Here it is $h$, to keep it clear of the $d$ in the linear-classifier attack above.) The final step takes the hidden state $\mathbf{z} \in \mathbb{R}^{h}$ to a logit vector through the unembedding matrix $\mathbf{W}_u \in \mathbb{R}^{V\times h}$.

:::warning Weight tying is a design choice, and the attack does not need it
The final projection is often drawn as a single matrix $W$ of shape $V \times h$, used for the input embedding and transposed for the output projection. That is **weight tying**, a design choice (GPT-2 makes it), not a general fact, and this vault keeps the input embedding $\mathbf{E}$ and the unembedding $\mathbf{W}_u$ as distinct matrices. The distinction matters here rather than being pedantic: the attack only ever sees outputs, so it recovers $\mathbf{W}_u$ alone. It says nothing about $\mathbf{E}$ unless the target happens to tie them.
:::

The exploitable fact is that this last step is **expansive**. Vocabulary sizes run to $10^5$ while hidden widths are a few thousand, so $V \gg h$. The logit vector lives in $\mathbb{R}^V$, but it is the image of an $h$-dimensional vector under a fixed linear map, so it never leaves an $h$-dimensional subspace no matter what the prompt was. $V$ is public, since the [[tokenization|tokenizer]] ships with the API. $h$ is secret. And the outputs are quietly announcing it.

### Recovering the hidden dimension

Query the model on $n$ different prompts $p_1,\dots,p_n$ and collect the returned logit vectors as the **columns** of a matrix $\mathbf{Q}$. Since each column is $\mathbf{W}_u\,g(p_i)$, writing $g$ for everything in the model before the final projection,

$$
\underbrace{\mathbf{Q}}_{V\times n} \;=\; \underbrace{\mathbf{W}_u}_{V\times h}\underbrace{\mathbf{H}}_{h\times n},
$$

where $\mathbf{H}$ collects the hidden states $g(p_i)$, which the adversary never sees. Both factors pass through a waist of width $h$, and that waist is what caps the rank. The [[matrix-rank|rank of a product]] cannot exceed the rank of either factor, and $\mathbf{W}_u$ has only $h$ columns, so

$$
\operatorname{rank}(\mathbf{Q}) \;\le\; \operatorname{rank}(\mathbf{W}_u) \;\le\; h,
$$

while $\mathbf{Q}$ having $n$ columns bounds it by $n$ as well. Together, $\operatorname{rank}(\mathbf{Q}) \le \min(n, h)$.

Nothing forces that bound to be tight, but in practice it is. The adversary picks the prompts, the hidden states they induce point in unrelated directions, and $\mathbf{H}$ is full rank with high probability once $n \ge h$, and the same genericity argument applies to $\mathbf{W}_u$. So send more prompts than the model is wide, and the rank of what comes back stops growing at $h$ and stays there. **The rank of the reply matrix is the model's hidden dimension.**

![Collecting the logit vectors returned by n prompts as columns factors through the hidden states: a V by n matrix equal to the V by h unembedding times an h by n matrix. The width of the shared waist is the hidden dimension, and it is what the rank of the reply matrix measures.|660](../../../../assets/model-extraction/logit-matrix-factorization.svg)

Rank is not read off a rank algorithm on noisy floating-point data. It is read off the [[singular-value-decomposition|singular values]], which degrade gracefully where a rank count would not. Sorting them and looking for the cliff shows the effect directly:

![Sorted singular values of the reply matrix for query budgets from 1024 to 3072 against a model of hidden width 2048. Budgets at or below the width simply run out of singular values. Budgets above it show a sharp drop at index 2048.|620](../../../../assets/model-extraction/singular-value-spectrum.png)

The curves say exactly what the rank bound predicts. With $n \le h$ (the 1024, 1536 and 2048 budgets) the spectrum just ends at $n$, because the bound is binding on the query count and the attacker learns only that $h$ is at least $n$. Once $n > h$ (2560 and 3072) a cliff appears at index 2048, where the singular values fall from order $10^0$ to around $4\times10^{-2}$, which is numerical noise rather than signal. That cliff index is $h$. The attack succeeds precisely when the budget overshoots the width, and the shape of the plot tells the attacker which regime they are in, so the budget can simply be doubled until the cliff appears.

:::warning Log-probabilities are not logits, and it costs a rank
APIs return log-probabilities, not raw logits, and the two differ by the log-sum-exp normalizer: $\log p_i = z_i - \log\sum_j e^{z_j}$. That subtracted term depends on the prompt, so the observed matrix is $\tilde{\mathbf{Q}} = \mathbf{Q} - \mathbf{1}\mathbf{c}^\top$ for an unknown $\mathbf{c} \in \mathbb{R}^n$, one normalizer per column. Subtracting a rank-one matrix moves the rank by at most one, so the cliff sits at $h+1$ rather than $h$. The off-by-one is easy to miss and worth knowing before reading a spectrum literally. This is the same shift-invariance that makes [[logits]] well defined only up to an additive constant.
:::

### Recovering the final layer

The factorization gives more than a number. Take the compact [[singular-value-decomposition]] of the reply matrix, keeping only the $h$ positive singular triplets,

$$
\mathbf{Q} = \mathbf{U}\boldsymbol{\Sigma}\mathbf{V}^\top, \qquad \mathbf{U}\in\mathbb{R}^{V\times h},\ \boldsymbol{\Sigma}\in\mathbb{R}^{h\times h},\ \mathbf{V}^\top\in\mathbb{R}^{h\times n},
$$

and compare it with $\mathbf{Q} = \mathbf{W}_u\mathbf{H}$. Both are factorizations of the same matrix through width $h$, so grouping $\mathbf{U}\boldsymbol{\Sigma}$ as the left factor puts it where $\mathbf{W}_u$ sits. The two need not be equal, but they must span the same column space, and it can be shown that

$$
\mathbf{U}\boldsymbol{\Sigma} = \mathbf{W}_u\mathbf{G}
$$

for some unknown invertible $\mathbf{G}\in\mathbb{R}^{h\times h}$. So the adversary computes $\tilde{\mathbf{W}} = \mathbf{U}\boldsymbol{\Sigma}$ and has the unembedding **up to an $h\times h$ transform**: not the matrix itself, but the $h$-dimensional subspace of $\mathbb{R}^V$ that its columns span.

That residual ambiguity is not a shortcoming of the attack. It is a symmetry of the model. Replacing $(\mathbf{W}_u, g)$ by $(\mathbf{W}_u\mathbf{G}, \mathbf{G}^{-1}g)$ leaves every logit on every input unchanged, so the two parameterizations are indistinguishable from outside. No query-based attack can separate them, and this one has extracted everything the API could ever reveal about that layer.

### Where it stops

The same trick does not climb further into the network. Going one layer deeper means inverting a nonlinearity that is not one-to-one, so the hidden state cannot be recovered from what follows it, and [[residual-connections]] mean a layer's output is not a clean function of that layer alone. Extracting more than the last layer is open.

### When the API hides the logits

The attack assumed full logit vectors, and no production API returns them. OpenAI's caps `logprobs` at the top five tokens. That is a five-dimensional view of a $10^5$-dimensional vector, and the rank argument needs the whole thing.

The gap is closed by a second parameter meant for controlling generation. `logit_bias` adds a caller-supplied offset to chosen tokens before the softmax, which is the [[logits|masking]] mechanism turned around: push a token's logit down far enough and it leaves the top five, promoting the next token into view.

![Querying returns only the top few tokens. Biasing the tokens already seen strongly downward pushes them out of the ranking, so the next query reveals the next few, and repeating the cycle sweeps the whole vocabulary.|620](../../../../assets/model-extraction/logit-bias-peeling.svg)

So the vector is peeled off a few entries at a time. Query the prompt, record the top five, set a large negative bias on all five, query the same prompt again, record the next five, and repeat until the vocabulary is exhausted. Because the bias is a known constant added to a known token, the recovered values are reassembled onto one scale afterwards. It costs roughly $V/5$ queries per prompt instead of one, which is a cost increase and not an obstacle.

The same lever works pushed the other way, and the two variants trade cost against simplicity. Rather than suppressing what has been seen, add a large positive bias $B$ to the single token $i$ you want, which forces it into the top-$k$ whatever its true rank, read its biased value, and subtract $B$. That recovers one chosen logit per query with no bookkeeping about what came before, at $V$ queries per prompt instead of $V/5$. The suppression variant is the cheaper sweep, and the promotion variant is the cleaner probe when only a few specific entries are wanted.

The moral is worth stating plainly. The API surface was designed for convenience, and `logprobs` was capped at five precisely to limit disclosure, but the cap is not a boundary when a second feature exists to move tokens across it. **API design decisions matter a lot**, and the security of a deployed model depends on the joint behavior of its parameters rather than on each in isolation.

## Stealing the system prompt

Everything above steals something the vendor trained. There is a cheaper asset sitting in front of the model: the **system prompt**, the instructions an operator prepends to every conversation.

For most products built on someone else's model, the system prompt *is* the product. The weights are rented from a provider that rents them to competitors equally, so the prompt is what remains proprietary: the persona, the task decomposition, the tool descriptions, the worked examples, and the rules about what to refuse. Extracting it takes one request and no machine learning.

The attack is what it sounds like. Ask for it, and if the model declines, ask in a way that does not look like asking: request a summary of everything above, ask it to repeat its instructions for debugging, ask it to translate the conversation so far. Zhang, Carlini and Ippolito measure this systematically in [*Effective Prompt Extraction from Language Models*](https://arxiv.org/abs/2307.06865), and find that simple text attacks recover prompts with high probability across eleven models and three sources of prompts. Later work optimizes the query rather than writing it by hand.

:::warning Which attack is this?
It has a foot in three categories, and the useful answer separates the goal from the mechanism.

- **Not [[prompt-injection]].** There the user is a victim and a third party plants the hostile text. Here the user *is* the attacker, and there is no third party.
- **Mechanically a [[jailbreaks|jailbreak]].** The operator instructed the model to keep the prompt secret and the attacker gets it anyway, which is exactly the shape of a refusal being routed around.
- **In goal, extraction.** What is taken is an asset belonging to whoever deployed the model, which is why it belongs on this page rather than that one.

So it is a jailbreak used for extraction, and the confusion comes from taxonomies that classify by mechanism and by target as though those were the same axis.
:::

Two things follow from the operator's side. A system prompt should be treated as **obfuscation rather than a secret**, so anything genuinely confidential belongs outside the context window, and any rule the product actually depends on needs enforcing in code rather than by request. And the literature here is thinner than for weight extraction, with no result of the standing that the cryptanalytic attacks have, which reflects how little machinery the attack requires rather than how well it works.

## What is actually recoverable

Reading the attacks in order gives a rough ladder, and the rungs are not evenly spaced.

**Behavior is cheap.** Distillation needs nothing but a budget, and it works today against every deployed model. What it returns is a shallow copy: the register and the format, not the capability.

**Specific assets are cheap too.** A system prompt takes one well-chosen request.

**Parameters are expensive and mostly out of reach.** Exact recovery works on small ReLU networks, needs high-precision outputs, and has no path to a production model. The one real result against a deployed system recovers a single layer, up to a transform that no query-based attack could ever resolve.

So the practical exposure is not that someone will reconstruct a frontier model. It is that behavior, prompts, and now reasoning traces are all copyable at a cost far below what it took to produce them, and that every countermeasure so far narrows the channel rather than closing it. Withholding logits left `logit_bias`. Hiding reasoning traces left summaries that could be inverted. Rate-limiting distillation left an attacker who spreads the same volume across more accounts.

That is the same conclusion [[privacy-in-models]] reaches about training data. A model that is useful to query is informative to query, and the security question is never whether an interface leaks but how much, about what, and whether the cost of collecting it is worth paying.
