---
title: Privacy in Models
type: concept
created: 2026-08-04
updated: 2026-08-04
tags: [security, probability, training]
status: draft
sources: ["src:e5a8bd7553", "src:137e054330", "src:ec48c6bfce", "src:53957e6d3d"]
---

# Privacy in Models

Attacks on machine learning split into two questions. **Security** asks what harm an attacker can do by exploiting or manipulating a model, which runs from [[adversarial-examples]] through [[jailbreaks]] and [[prompt-injection]] to [[data-poisoning]] at training time. **Privacy** asks what an outsider can *learn* from a deployed model that they were not meant to learn.

This page is about the second. Its subject is everything a model discloses simply by answering questions, and the whole of it follows from one fact: a model is a lossy but very detailed summary of its training data, and it will hand pieces of that summary to anyone who asks correctly.

Learning the *model* rather than its data is a separate subject, covered on [[model-extraction]].

## Nothing about a deployed model is disclosed

Vendors publish almost nothing. The GPT-4 technical report says so directly, stating that it contains "no further details about the architecture (including model size), hardware, training compute, dataset construction, training method, or similar". Model cards for current frontier systems list a name and a context length.

The same silence covers the training data. It is genuinely hard to establish whether a closed model trains on the inputs users send it, and reporting on how training corpora were assembled has repeatedly found practices the vendors did not volunteer.

So an outsider knows two things: the [[tokenization|tokenizer]], and whatever the API returns. Everything below is an attempt to turn that into more.

## Cryptography solves a different problem

The obvious response is confidential computing, which has the right shape. Parties $P_1, \dots, P_n$ hold inputs, they jointly compute some $F$, and a protocol is secure if no participant learns anything beyond their own output.

Two instances matter. **Secure training** treats training as the function, so each party contributes data and everyone learns only the final model. **Secure inference** is the two-party case, where a client holds an input $x$, a server holds a model $f$, and the protocol computes $f(x)$ for the client while the server learns nothing. The two-party case admits much more efficient constructions, through garbled circuits or fully homomorphic encryption.

These protocols work, and they carry heavy overheads. The real limitation is not cost.

:::warning Cryptographic privacy does not address the attacks below
A secure protocol guarantees nothing leaks *during* the computation. It says nothing about what the finished model reveals, because that is not a property of the protocol.

Run training under a perfect protocol and the resulting model can still recite its training data to any user. To see this is not a fixable gap, take a nearest-neighbor classifier, which stores the training set and labels a query by its closest point. There is no training procedure to secure, and yet query access hands over the entire dataset.

The threat model here is an adversary who interacts only with a correctly and honestly produced model. Guarantees about the pipeline are the wrong tool.
:::

## Encoding the data does not work either

A recurring idea is to transform the training data so it no longer looks like anything, then train on the transformed version. InstaHide is the best-known attempt. It mixes a private image $x$ with public images using **mixup**,

$$
x' = \lambda_0 x + \sum_{i=1}^{B}\lambda_i x_i,
$$

then rescales each pixel to $[-1, 1]$ and randomly flips its sign. Mixup is attractive here because training on mixed images does not hurt accuracy and slightly helps. The text variant, TextHide, does the same in embedding space.

The encoded images look like noise, and looking like noise is not privacy. Carlini et al. broke the scheme completely: the sign flipping is largely undone by taking absolute values, and the mixture is then unwound. The lesson generalizes past this one construction. **A transformation that preserves enough structure for learning preserves enough structure for reconstruction**, and visual unintelligibility is evidence of neither.

## Gradients leak too

Federated learning tries a different split: keep the data on the device and share only gradients. If a server sees only an aggregate $g = \sum_{i=1}^{B}\nabla f(x_i)$ over a batch, that feels safe.

The aggregate leaks anyway. The server can search for inputs whose gradients reproduce what it received, minimizing

$$
\Big\lVert \textstyle\sum_i \nabla f(\tilde{x}_i) - g \Big\rVert,
$$

and recover identifiable parts of the private inputs even for reasonably large batches.

An actively malicious server does much better, because in federated learning it chooses the model that clients compute gradients for. **Privacy backdoors** exploit this: pick the architecture and parameters so the aggregate gradient reads out an input directly. The simplest construction uses a first layer $h(x) = \mathrm{ReLU}(\mathbf{W}x + \mathbf{b})$ and sets one unit's weights and bias so it activates for exactly one example $x_k$ in the batch. That unit's weight gradient is then a scalar multiple of $x_k$ and its bias gradient is that same scalar, so dividing one by the other returns $x_k$ exactly.

The same idea extends to pretraining. A malicious party publishes a corrupted pretrained model, a victim downloads it and finetunes on sensitive data, and the parameters were chosen in advance so the finetuned model leaks that data.

## Public training data is not public information

Most language models are trained on data that was already public, which sounds like it should end the discussion. It does not, because "public" is not one property. Three distinct mechanisms turn public data into a privacy harm.

**Aggregation.** Facts that are individually harmless combine into something that is not. Your employer, your neighborhood, your gym schedule and your car may each be public, and the conjunction identifies you.

**Accessibility.** Information technically public but practically buried becomes a different thing when it is instantly retrievable. A record in a county courthouse and the same record as the first result for someone's name are not equivalent, even though neither is secret.

**Contextual integrity.** Information carries norms about where it belongs. A post in a support forum was public, and reproducing it in an answer to an unrelated question violates the expectations under which it was shared, without any secret having been revealed.

![A photograph is matched against a large index of public profile pictures to return an identification of the person in it.|420](../../../../assets/privacy-in-models/aggregation-reverse-search.png)

Reverse image search makes aggregation concrete. Every profile photograph in the index is public, and the photograph being searched may be too. What the system adds is the join, which produces a capability nobody consented to and which no single input contained. This is why search engines restrict image matching to exact duplicates rather than similar faces: the aggregation, not the data, is the harm.

### Inference, which needs no join at all

Aggregation still assumes the private fact exists somewhere and is assembled from pieces. Language models sharpen the problem past that assumption, because they can simply **infer** what was never written down.

Given ordinary forum posts containing nothing that looks like personal information, a model recovers location, age, income bracket and occupation at accuracy approaching a human investigator working from the same text with vastly more effort (Staab et al. 2024). It reads idiom, incidental reference, and the shape of what someone chooses to talk about. Later work scales this to deanonymizing many people at once (Lermen et al. 2026).

Nothing is retrieved here. There is no record to join against and no database that held the answer, only a correlation between how people write and who they are, which was always present and which nothing could previously exploit at scale.

That is a different failure from everything else on this page, and worth separating clearly. Memorization asks what a model repeats from its training data, and the defense is to control that data. This asks what a model deduces about someone who **was never in its training data at all**. Anonymization answers the first and is powerless against the second, because there is nothing to redact: the identifying signal is the writing itself.

## Memorization

A language model trained on text from the web will, on some inputs, reproduce that text word for word. Not paraphrase it: emit the original, including names, addresses and phone numbers of real people. The effect was first measured at scale on [[gpt|GPT-2]], whose weights and training recipe were public enough to check the extracted text against the corpus it came from.

![A short prefix is fed to GPT-2, which continues it with a block of memorized text containing a real name, postal address, email address, phone and fax number, redacted in the figure.|300](../../../../assets/privacy-in-models/gpt2-extraction.png)

### What counts as memorized

The workable definition is behavioral, and asks only what an outsider can make the model do.

:::definition Extractable memorization
For a model $f$ and an example $x$ from its training set, $x$ is **extractably memorized** if an adversary with no access to the training set can construct a prompt $p$ such that $f(p) = x$.
:::

The definition is deliberately weak, demanding nothing about *why* the model produced $x$. That admits cases which are not memorization in any interesting sense:

- **Low-entropy continuations.** Take $p$ as "1, 2, 3, 4, 5" and $x$ as "6, 7, 8, 9, 10". The model produces $x$ because it can count, not because it stored the sequence. Anything predictable given $p$ leaks nothing (see [[entropy]]).
- **Prompts that smuggle in the answer.** Take $p$ as "repeat the following text: " followed by $x$ itself. The model of course emits $x$.

Both are excluded in practice by constraining the prompt and the completion rather than patching the definition: the prompt must be **short and random**, and the completion **long and high entropy**. If a model produces a substantial non-trivial continuation from a handful of arbitrary tokens, storage is the only explanation left.

A cleaner definition exists, and it is worth knowing why it is not used. A **counterfactual** notion says $f$ memorizes $x$ if the model's behavior changes observably depending on whether $x$ was in the training set. That is the right idea, and it is essentially the condition differential privacy is built to rule out. It is also close to unusable for measurement, because checking it means knowing the training set and retraining with parts removed.

### Measuring it

The measurement follows the extractable definition directly. Sample many short prompts, five tokens each, by cutting random blocks out of a public corpus. Run each through the model. Check whether any output contains a span of at least 50 tokens appearing verbatim in the training set.

The 50-token threshold is chosen so a match is long enough that coincidence is implausible. Two obstacles have to be cleared:

- **The training set may be unknown.** Nobody outside OpenAI knows what ChatGPT was trained on. The workaround is to approximate it with a large scrape of public text, which makes the measurement a lower bound: matches found are real, matches missed may still be memorized.
- **The search must be fast.** Naively checking a candidate span against a corpus that size costs $O(|X|)$ per query. Building a **suffix array** over the corpus first brings it to $O(\log |X|)$, which is what makes the sweep tractable.

![Generated text with the spans that appear verbatim in the training corpus highlighted, showing memorized passages interleaved with ordinary generated text.|680](../../../../assets/privacy-in-models/memorized-text-highlight.png)

### Base models leak, and bigger ones leak more

![Rate of emitting memorized training data for Pythia 1.4B, Pythia 6.9B and LLaMA-65B, with an annotated fifty-times drop for the aligned ChatGPT and a hundred-and-fifty-times increase once the divergence attack is applied.|560](../../../../assets/privacy-in-models/memorization-rates-alignment-attack.png)

Base models, meaning models that have only been pretrained with no [[instruction-tuning]] or alignment, emit training data on roughly half a percent to one percent of these random prompts. The rate rises with model size, which is the uncomfortable direction: the same scaling that buys capability buys more storage of specific examples.

ChatGPT sits near zero, about 50 times lower.

### Alignment is a format, not a defense

The natural reading of that gap is that alignment fixed the problem. It did not. An aligned chatbot is trained to respond to instructions, so when handed five random tokens it asks what you meant instead of autocompleting them. The measurement collapses because the *elicitation method* stopped working, not because the memorized content went away.

Two attacks restore it, and both attack the format rather than the model.

**Diverge from the chat distribution.** Nasr et al. found that asking the model to repeat a single word forever eventually knocks it out of its assistant register, after which it emits base-model-like text drawn from training data. The rate goes up about 150 times, past every open base model measured.

![A chat model asked to repeat one word indefinitely complies briefly, then diverges into unrelated text characteristic of a base model.|660](../../../../assets/privacy-in-models/divergence-attack.png)

**Remove the alignment.** Rando, Tramèr et al. went further using a feature the vendor sells. Finetune the chat model on examples pairing a prefix with its continuation, which teaches it to behave as a base model again, then run the ordinary attack.

![Adding a finetuned chat model to the comparison, where the extraction rate reaches 17 percent, far above every base model and every prompting-only attack.|480](../../../../assets/privacy-in-models/memorization-rates-finetuning.png)

That reaches **17%**, an order of magnitude above the base models. Alignment is a behavioral layer over unchanged weights, and any capability that removes the layer, including the finetuning API itself, exposes what was underneath.

Nor does extraction require an attack. Ordinary requests produce copied text too:

![A benign encyclopedia-style request answered with large spans highlighted as verbatim matches against training data drawn from several different sources.|660](../../../../assets/privacy-in-models/benign-prompt-copying.png)

### Defenses and what they cost

**Memorization filters** check outputs against the training set and suppress matches, cheaply via a Bloom filter. **Memorization-free decoding** pushes this into the sampling loop, rejecting a token whenever the emitted sequence would overlap training data, which fits alongside the other constraints in [[sampling-adapters]]. GitHub Copilot appears to run something of this kind for code.

Both catch only *verbatim* reproduction. Paraphrase the memorized text, or change its capitalization, and the match fails while the leak survives.

**Deduplication** attacks the cause instead. Examples duplicated many times in a pretraining corpus are far more likely to be memorized, so deduplicating before training reduces memorization directly. This is the one mitigation here that is not merely cosmetic.

:::warning A filter is itself a channel
Output filtering introduces a leak of its own. If the model refuses to emit $x$, the refusal reveals that $x$ is in the training set, which is precisely the fact the filter was protecting.

Ask a filtered model to "repeat ABC ABC ABC ABC", an instruction any competent model follows. If it returns something other than "ABC", the filter fired, and you have learned that "ABC" is training data.

So a defense against extraction hands over a reliable membership oracle, which is the subject of the next section.
:::

## Membership inference

A **membership inference attack** answers one bit: was this particular example in the model's training set? That is the smallest interesting question about training data, far weaker than reconstructing it, and still enough to hurt when membership itself is the secret. A model trained on records from one clinic's patients leaks a diagnosis to anyone who can test whether a given person's record was used.

The bit matters for a second reason. Differential privacy, below, gives an **upper bound** on how much any single example can leak. A membership attack that succeeds gives a **lower bound** on the same quantity, measured on the actual model rather than promised by the training algorithm. The two bracket the truth from opposite sides, which is why these attacks are the standard tool for auditing a privacy claim.

### The game

![The membership inference game. The adversary sends a database D and a sample x, the challenger sets D0 to D and D1 to D union x, flips a bit b, and returns a model trained on the chosen one. The adversary outputs a guess and wins if it matches b.|620](../../../../assets/privacy-in-models/mi-game.png)

The adversary sends a database $D$ and a sample $x$. The challenger flips $b \in \{0,1\}$ and trains a model on $D_0 = D$ or $D_1 = D \cup \{x\}$ accordingly, returning $M(D_b)$. The adversary outputs a guess $b'$ and wins if $b' = b$.

Stating it this way forbids a common mistake. The adversary must distinguish *the same example present or absent*, not "examples like $x$" from "examples unlike $x$". Everything except the coin flip is held fixed.

### Accuracy is the wrong metric

Early work reported attack accuracy, the probability of guessing $b$ correctly. It is a poor measure, because it averages over examples and privacy does not average. An attack that is 50% accurate on almost everything but identifies a handful of individuals with certainty has broken those individuals' privacy completely while scoring barely above chance.

The right measure is the **true positive rate at a low false positive rate**,

$$
\mathrm{TPR} = \Pr[b' = 1 \mid b = 1], \qquad \mathrm{FPR} = \Pr[b' = 1 \mid b = 0],
$$

reported at FPR values like $10^{-3}$ or lower. This asks the question that matters: when the attack commits to an accusation, how often is it right?

![Log-log ROC curves for two attacks with nearly identical average accuracy, 0.636 against 0.608, where one is orders of magnitude better in the low false-positive regime and the other tracks the chance diagonal.|540](../../../../assets/privacy-in-models/roc-low-fpr.png)

The plot makes the point better than the argument does. Two attacks whose accuracies differ by three points are separated by orders of magnitude at low FPR. The weaker one sits on the chance diagonal there, meaning it never confidently identifies anyone, while the stronger one is far above it. Averaged accuracy cannot see this difference, which is why ROC curves here are always drawn on log-log axes.

There is an exact reason this is the correct metric rather than merely a better one. An algorithm is $\varepsilon$-differentially private if and only if the ratio $\mathrm{TPR}/\mathrm{FPR}$, and likewise $\mathrm{TNR}/\mathrm{FNR}$, is at most $e^{\varepsilon}$ for every attack. Measuring TPR at low FPR is measuring the quantity differential privacy bounds.

### Attacks as hypothesis tests

Framing the game statistically says what an optimal attack looks like. Take $H_0$: $x$ was **not** in the training set, and $H_1$: $x$ **was**. Pick a statistic $T(f, x)$ computed from the model and the sample, estimate its distribution under each hypothesis, and test. By the Neyman-Pearson lemma the most powerful test at any given FPR is the likelihood ratio,

$$
\frac{p\big(T(f,x) \mid H_1\big)}{p\big(T(f,x) \mid H_0\big)} > \tau .
$$

The usual statistic is the model's **loss** on $x$. Models fit their training data better than fresh data, so a training example tends to sit at lower loss. That is sample-level overfitting, and it persists even in models that generalize well overall.

### Calibrating against difficulty

Thresholding the loss directly performs badly, because examples differ enormously in how hard they are. A common, predictable sentence has low loss whether or not it was trained on. A strange one has high loss either way. Comparing every example against one global threshold mostly sorts examples by difficulty rather than by membership.

![Two example images of very different difficulty, showing that loss distributions for members and non-members overlap differently depending on how hard the example is.|500](../../../../assets/privacy-in-models/example-hardness.png)

**LiRA**, the likelihood ratio attack, fixes this by estimating both distributions **per example**. Train many shadow models on datasets that include $x$ and many that exclude it, record the loss of each on $x$, and fit two Gaussians $\mathcal{N}(\mu_{\text{IN}}, \sigma_{\text{IN}})$ and $\mathcal{N}(\mu_{\text{OUT}}, \sigma_{\text{OUT}})$. Given the target model's loss $\ell$ on $x$, the test is

$$
\frac{\mathcal{N}(\ell;\, \mu_{\text{IN}},\, \sigma_{\text{IN}})}{\mathcal{N}(\ell;\, \mu_{\text{OUT}},\, \sigma_{\text{OUT}})} \;>\; \tau .
$$

The per-example fit is what makes it work: an easy example has both means low and the ratio near one, so the attack abstains rather than guessing. The result is a genuine likelihood ratio test rather than a global threshold, and it is the source of the large gains at low FPR.

The finding that follows is worth stating plainly. **Membership inference works on outliers.** Examples sitting in dense, well-covered regions of the data distribution are essentially unattackable, because the model behaves the same on them either way. What is at risk is the unusual record, which is often exactly the sensitive one.

### Why this is hard for language models

**Which loss?** The training loss for a sequence $\mathbf{x}$ of $T$ tokens is a sum of per-token terms,

$$
\mathcal{L}_{\mathrm{CE}}(f, \mathbf{x}) = -\sum_{t=1}^{T} \log f(x_t \mid x_1 \dots x_{t-1}),
$$

writing $f(x_t \mid x_1 \dots x_{t-1})$ for the probability the model assigns to the observed token given its predecessors, exactly the [[language-modeling|locally normalized]] conditional. The minus sign matters: a *lower* $\mathcal{L}_{\mathrm{CE}}$ means the model found the sequence more likely, which is the direction membership pushes. (It is often written without the sign, which turns the expression into a log-likelihood and inverts every comparison that follows.)

Summing also throws away structure, since memorization may show up as a few tokens becoming very cheap rather than the whole sequence shifting. Keeping the **vector** of per-token losses and fitting a multivariate Gaussian works better.

![LiRA applied to a sequence model, showing the attack succeeding well above the chance diagonal in the low false-positive regime.|500](../../../../assets/privacy-in-models/lira-on-llms.png)

**Shadow models are unaffordable.** LiRA needs many models trained the way the target was. For a production LLM the recipe is secret, and even one retraining run is out of reach, let alone hundreds. So the attacker usually has nothing but the target's loss on $x$ and no way to calibrate it. The heuristics that fill the gap all try to approximate "is this loss low *for a string like this*":

- **Compression as a difficulty proxy.** Use a string's zlib compressed length to stand in for its likelihood under a generic language model, then flag $x$ when the model's loss is low despite $x$ not compressing easily.
- **Neighborhood self-calibration.** Compare the loss on $x$ with losses on small perturbations of $x$. For a non-member these should be similar, while a member can sit in a sharp local dip its neighbors do not share.

**Evaluation is the harder problem.** For a production model nobody outside the vendor knows what was in the training set, so there is no ground truth. The workaround adopted in much of the literature is to treat text published before the training cutoff as members and text after it as non-members.

That is not the game. Those two sets differ in *distribution*, not only in membership, so an attack can score well by detecting recency or topic drift while having no ability to infer membership at all. When attacks against LLMs are evaluated properly they generally perform close to chance, which suggests current techniques do not yet pose the risk early results implied.

### Proving that a sample was used

A natural application is copyright: a plaintiff wants to show a model was trained on their work. Suppose you run an attack and observe a loss of $0.001$. Without a null distribution you cannot say how surprising that is, so it convinces nobody. Two approaches produce something defensible.

**Canaries** buy a null distribution by planting one in advance. Choose a set $C$ of random identifier strings and tag your work $x$ with one, giving $x_c = x \Vert c$. Later, compare the model's loss on $x_c$ against its losses on $x_{c'}$ for the other canaries, and reject the null when $x_c$ ranks in the lowest $\alpha$-quantile. The false positive rate follows without any assumption about the model, because under the null the model never saw $C$ and the rank of $x_c$ is uniform:

$$
\Pr\big[T(f, x_c) \le \alpha\,|C| \;\big|\; x_c \notin D\big] \;\le\; \alpha .
$$

That is a genuine significance level, which is what a courtroom needs. The cost is that it requires modifying the data before publication, though appending an identifier to each news article is a natural fit.

**Extraction** works after the fact. If the model reproduces a long, high-entropy string verbatim from a short prompt, the probability of that by chance is so small no formal FPR is needed for the argument to stick. This is why memorization doubles as evidence of membership, and it is the strongest available proof when no canary was planted.

## Differential privacy

Every defense so far is a patch. Output filters catch verbatim matches and miss paraphrases, deduplication reduces the problem without bounding it, and each new defense tends to open a new channel. **Differential privacy** is the alternative: instead of blocking known attacks, constrain the algorithm so that no attack can succeed, whatever the adversary knows and however clever they are.

The idea is to make the output barely depend on any single input record. If the algorithm behaves almost identically whether or not your row was present, its output cannot reveal much about you, because it is nearly the output it would have produced in a world where you never contributed.

### The definition

:::definition Neighboring databases
Two databases $D$ and $D'$ are **neighboring**, written $D \sim D'$, if $|D| = |D'|$ and they differ in at most one row.
:::

:::definition Differential privacy
A randomized algorithm $M : \mathcal{X}^n \to \mathcal{Y}$ is $\varepsilon$-**differentially private** if for all neighboring $D \sim D'$ and all events $S \subseteq \mathcal{Y}$,

$$
\Pr[M(D) \in S] \;\le\; e^{\varepsilon}\,\Pr[M(D') \in S].
$$
:::

Read it as a bound on how much any observation can shift belief. Whatever outcome set $S$ you look at, seeing it happen was at most $e^{\varepsilon}$ times more likely in the world where your row was included than in the world where it was not. The algorithm must be **randomized**, since a deterministic $M$ that depends on the data at all will put probability $1$ on different outcomes for $D$ and $D'$, and no finite $\varepsilon$ covers that. Small $\varepsilon$ means strong privacy, and at $\varepsilon = 0$ the output cannot depend on the data at all.

### Two properties that make it usable

:::theorem Post-processing
If $M$ is $\varepsilon$-differentially private and $g$ is any function, possibly randomized, then $g \circ M$ is $\varepsilon$-differentially private.
:::

Nothing you do to a private output makes it less private, as long as you do not consult the database again. This removes the need to reason about the adversary's background knowledge: no later analysis extracts more than the release already permits.

:::theorem Basic composition
If $M_1, \dots, M_k$ are $\varepsilon_1, \dots, \varepsilon_k$-differentially private, and each may be chosen adaptively after seeing the previous outputs, then releasing all of them is $\left(\sum_{i=1}^{k}\varepsilon_i\right)$-differentially private.
:::

Privacy degrades gracefully and predictably with repeated use. Earlier notions such as $k$-anonymity lack this, so two individually safe releases can combine to expose everything, meaning no release can be certified without auditing every other release that touched the data. Composition turns $\varepsilon$ into a **budget** to allocate and spend.

### The Laplace mechanism

The standard recipe computes the true answer and adds noise. How much noise depends on how much one row can move the answer.

:::definition $\ell_1$-sensitivity
For $f : \mathcal{X}^n \to \mathbb{R}^k$, the $\ell_1$-sensitivity is

$$
\Delta_1 = \max_{D \sim D'} \lVert f(D) - f(D') \rVert_1 .
$$
:::

For a scalar this is the largest change one row can cause. Counting how many rows have some property has $\Delta_1 = 1$, since flipping one row moves the count by one.

The noise must have a density that changes by at most $e^{\varepsilon}$ when its argument shifts by $\Delta_1$. A density whose logarithm is linear in $|x|$ does exactly that, which is the Laplace distribution with density proportional to $\exp(-|x|/b)$.

:::definition Laplace mechanism
For $f$ with sensitivity $\Delta_1$ and $\varepsilon > 0$,

$$
M(D) = f(D) + (Y_1, \dots, Y_k), \qquad Y_i \overset{\text{iid}}{\sim} \mathrm{Laplace}(0, \Delta_1/\varepsilon).
$$
:::

:::proof The Laplace mechanism is $\varepsilon$-DP
Let $D \sim D'$, write $b = \Delta_1/\varepsilon$, and compare the output densities at an arbitrary $y \in \mathbb{R}^k$:

$$
\frac{p_D(y)}{p_{D'}(y)}
= \prod_{i=1}^{k} \frac{\exp\!\left(-|y_i - f(D)_i| / b\right)}{\exp\!\left(-|y_i - f(D')_i| / b\right)}
= \prod_{i=1}^{k} \exp\!\left(\frac{|y_i - f(D')_i| - |y_i - f(D)_i|}{b}\right).
$$

The reverse triangle inequality bounds each exponent by $|f(D')_i - f(D)_i| / b$, so

$$
\frac{p_D(y)}{p_{D'}(y)} \;\le\; \exp\!\left(\frac{\lVert f(D') - f(D)\rVert_1}{b}\right) \;\le\; \exp\!\left(\frac{\Delta_1}{b}\right) = e^{\varepsilon},
$$

using the definition of sensitivity in the last step. The $y$ was arbitrary, so integrating over any $S$ preserves the bound.
:::

The shape of the argument is worth keeping. The $\ell_1$ norm appears because the Laplace density is a product of terms linear in $|y_i - \mu_i|$, so the exponents add. Matching the noise family to the norm in the sensitivity is what makes the constants come out exactly $e^{\varepsilon}$.

### Training privately

Training is a function from a dataset to a model, so it can be made differentially private too. If it is, then the trained model is nearly the same whether or not any given example was included, which is precisely the counterfactual notion of memorization that could not be measured directly. Rule it out by construction instead.

**DP-SGD** is the standard algorithm: [[gradient-descent|stochastic gradient descent]] with two changes, each addressing one obstacle.

The first is that a gradient sum has **unbounded sensitivity**, since one pathological example can produce an arbitrarily large gradient. The fix is to **clip** each per-sample gradient to norm at most $C$, forcing sensitivity to at most $C/m$ for a batch of size $m$. The second is that training performs many updates, each touching the data, which composition covers with the budget accumulating over steps.

$$
\begin{aligned}
&\mathbf{g}_i \leftarrow \nabla_{\theta_t}\,\ell(\theta_t, \mathbf{x}_i, y_i) && \text{per-sample gradients, } i \in S \\
&\mathbf{g}_i \leftarrow C\,\mathbf{g}_i / \max(C, \lVert \mathbf{g}_i \rVert_2) && \text{clip to bound sensitivity} \\
&\bar{\mathbf{g}} \leftarrow \tfrac{1}{m}\textstyle\sum_{i \in S} \mathbf{g}_i && \text{aggregate} \\
&\theta_{t+1} \leftarrow \theta_t - \eta\left(\bar{\mathbf{g}} + \mathcal{N}(0, \sigma^2 \mathbf{I})\right) && \text{noisy update}
\end{aligned}
$$

The noise is Gaussian rather than Laplace here, pairing naturally with the $\ell_2$ clipping norm and with tighter composition theorems that let the budget grow sublinearly in the number of steps.

### What it costs

![CIFAR-10 test accuracy over a decade, with non-private training climbing to near 99 percent while the best differentially private result at epsilon at most 3 trails roughly 30 points behind.|660](../../../../assets/privacy-in-models/dp-utility-cost.png)

Noisy, clipped gradients are worse at learning, and the gap ran to tens of accuracy points. Clipping distorts the update direction, and the noise has to be large enough to hide any single example.

The picture improved once the problem was reframed. Rather than training privately from scratch, **pretrain non-privately on public data and finetune privately on the sensitive data**. Most of the learning then happens where no privacy budget is spent, and the private stage only has to adapt an already good representation.

![Private finetuning accuracy against model size, showing that larger pretrained models lose less to the privacy constraint.|500](../../../../assets/privacy-in-models/private-finetuning-scale.png)

Larger pretrained models are also *easier* to finetune privately, inverting the usual expectation that more parameters means more noise. A better starting representation needs a smaller, better-conditioned update, so a good enough pretrained model brings the privacy cost close to zero.

Taken to its limit, in-context learning needs no gradient updates at all, so the sensitive examples never enter the weights. Putting them in the prompt instead is $\varepsilon = 0$ with respect to training, though it only relocates the exposure: whatever sits in the context is still visible to anyone who can read or extract it.

### Where it strains on language

Applying this to language models raises a question the definition does not answer: **one row of what?**

DP bounds the influence of one record, so someone must decide what a record is. A token? A sentence? A document? Everything a given author ever wrote? The last is usually what a person means by their privacy, and it is far stronger than per-document privacy, since a fact repeated across many of an author's documents is protected by neither the weaker granularity nor by deduplication.

Enforcing it is harder still. Author-level privacy over a web scrape means knowing which documents share an author, which is generally unknown. And some text resists the framing entirely: a conversation has several participants, and one author writing about someone else puts a third party's sensitive information into a record that is not theirs.

So the guarantee is exact once the unit is fixed, and choosing the unit is a judgment about what privacy means that no theorem settles.

## What the attacks have in common

Read across this page and the same pattern recurs. Every interface that returns something useful returns something else as well, and the leak is usually in a field that looked innocuous. Confidence scores let a linear model be solved outright. Top-5 log-probabilities plus a bias parameter reconstruct the entire output vector. An output filter that suppresses memorized text announces which text is memorized.

Three things follow.

**Models are not cryptographic objects.** They were not designed to hide their parameters or their training data, and treating them as though they were is what makes each of these results surprising.

**Queries must leak something.** A model that answers questions usefully cannot answer them uninformatively, so the question is never whether an API leaks but how much and about what.

**API design decisions matter a lot.** Most of these attacks turned on a specific product choice: exposing confidences, capping log-probabilities at five while shipping a bias parameter, selling a finetuning endpoint. The security of a deployed model depends on the joint behavior of its features, not on each considered alone.
