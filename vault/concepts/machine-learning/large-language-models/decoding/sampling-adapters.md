---
title: Sampling adapters
type: concept
created: 2026-07-08
updated: 2026-07-15
tags: [generative, transformer]
status: draft
sources: ["src:d124aefb6f", "src:14566a02bb", "src:c60e7e643b", "[[neural-text-degeneration-2020]]"]
---

# Sampling adapters

The sampling half of [[language-modeling#decoding|decoding]] draws each next token at random instead of searching for the most probable one. Recall the decoding taxonomy: a decoder is an **algorithm** plus a **scoring function** $s(\mathbf{y}_{<t}, y)$. Here the algorithm is fixed to *sample from the scores*, and all the design freedom is in the scoring function. A **sampling adapter** is a scoring function that reshapes the model's next-token distribution $p_{\mathrm{SM}}(\cdot \mid \mathbf{y}_{<t})$ before sampling, to get more favorable behavior **without retraining the model** ([Meister et al. 2023](https://arxiv.org/abs/2307.03749)):

$$
\widetilde{p}_{\mathrm{SM}}(\cdot \mid \mathbf{y}_{<t}) \propto s\bigl(p_{\mathrm{SM}}(\cdot \mid \mathbf{y}_{<t})\bigr).
$$

## Ancestral sampling: the identity adapter

The baseline uses the identity scoring function, $s(\mathbf{y}_{<t}, y) = p_{\mathrm{SM}}(y \mid \mathbf{y}_{<t})$. This is **ancestral sampling**: draw $y_1 \sim p_{\mathrm{SM}}(\cdot \mid \epsilon)$ from the empty prefix, append it, draw $y_2 \sim p_{\mathrm{SM}}(\cdot \mid y_1)$, and continue until the model draws $\mathrm{EOS}$. Nothing is reshaped.

The name comes from directed graphical models, where the general recipe for sampling a joint distribution is to visit the variables in an order that draws every node only after its parents, conditioning on the values they took. Each node is therefore drawn given its **ancestors**, which is where the name comes from. An autoregressive language model is the simplest such graph, a chain in which the ancestors of $y_t$ are exactly the tokens before it, so the recipe collapses to plain left-to-right generation.

It is **unbiased** with respect to the full-string distribution $p_{\mathrm{LN}}$: a single run is an exact draw $\mathbf{y} \sim p_{\mathrm{LN}}$, even though the procedure never reasons about whole strings and only ever touches local conditionals. This unbiasedness is the property every adapter below deliberately gives up: they sample from a *different* distribution than $p_{\mathrm{LN}}$ on purpose.

:::proof An ancestral run returns $\mathbf{y}$ with probability $p_{\mathrm{LN}}(\mathbf{y})$
Fix a string $\mathbf{y} = (y_1, \dots, y_m)$ and write $Y_t$ for the random token the sampler draws at step $t$. The run returns exactly $\mathbf{y}$ when it draws $y_1$ first, then $y_2$, and so on to $y_m$, and then $\mathrm{EOS}$. That is one joint event, and the multiplication rule for [[conditional-probability]] factors it into one term per step:

$$
\Pr[\text{run} = \mathbf{y}] = \Pr[Y_1 = y_1] \cdot \prod_{t=2}^{m} \Pr[Y_t = y_t \mid \mathbf{Y}_{<t} = \mathbf{y}_{<t}] \cdot \Pr[Y_{m+1} = \mathrm{EOS} \mid \mathbf{Y}_{\le m} = \mathbf{y}].
$$

Each factor asks for the probability of one draw *given the exact prefix the earlier draws produced*. By construction that draw was made from $p_{\mathrm{SM}}(\cdot \mid \mathbf{y}_{<t})$, so the factor is $p_{\mathrm{SM}}(y_t \mid \mathbf{y}_{<t})$. Substituting every factor gives the [[language-modeling#global-and-local-normalization|locally normalized]] probability of the string:

$$
\Pr[\text{run} = \mathbf{y}] = p_{\mathrm{SM}}(\mathrm{EOS} \mid \mathbf{y}) \prod_{t=1}^{m} p_{\mathrm{SM}}(y_t \mid \mathbf{y}_{<t}) = p_{\mathrm{LN}}(\mathbf{y}).
$$

Nothing is approximated: the multiplication rule is an identity, and each factor matches the model by construction. Ancestral sampling is exact precisely because a locally normalized model is *defined* by the same conditionals the sampler consumes.
:::

Unbiasedness in the estimator sense follows. Run the sampler $n$ times independently and let $\hat{p}_n(\mathbf{y})$ be the fraction of runs returning $\mathbf{y}$. Each run contributes an indicator with expectation $p_{\mathrm{LN}}(\mathbf{y})$, so $\mathbb{E}[\hat{p}_n(\mathbf{y})] = p_{\mathrm{LN}}(\mathbf{y})$ at every $n$: the empirical frequency is an unbiased [[estimators|estimator]] of the true probability, and the [[law-of-large-numbers|law of large numbers]] sends it to that value as $n$ grows.

### Watching it converge: total variation distance

The law of large numbers settles one string at a time, and only in the limit. It does not say how far the *whole* distribution is from the truth after a finite $n$, and there are as many strings as the model can produce. **Total variation distance** collapses all of that into one number:

$$
\mathrm{TV}(\hat{p}_n, p_{\mathrm{LN}}) = \frac{1}{2} \sum_{\mathbf{y}} \bigl| \hat{p}_n(\mathbf{y}) - p_{\mathrm{LN}}(\mathbf{y}) \bigr| = \max_{\mathcal{A} \subseteq \Sigma^*} \bigl| \hat{p}_n(\mathcal{A}) - p_{\mathrm{LN}}(\mathcal{A}) \bigr|.
$$

It is an $L^1$ quantity rather than a squared one, so it does resemble a mean absolute error more than an MSE. But that analogy hides the point. An MSE scores predictions against targets and its value has no meaning beyond "smaller is better", whereas the second equality above gives TV a concrete operational reading, and the factor $\tfrac{1}{2}$ is exactly what buys it.

That reading is the idea worth keeping. An **event** $\mathcal{A}$ is any yes/no question you could ask about a sample: does the string start with "the", is it longer than ten tokens, does it contain a repeated phrase. TV is the *largest* disagreement between the two distributions over every such question at once. So $\mathrm{TV} = 0.03$ says that no question whatsoever, including ones nobody thought to ask, has an answer more than three points off. It is $0$ only when the distributions are identical and $1$ when they share no possible outcome, which is what makes it a scale for "how distinguishable are these two distributions".

The halving is what makes the two sides agree. Both distributions sum to one, so wherever $\hat{p}_n$ carries excess mass it must lack exactly that much elsewhere, and the absolute sum counts that same discrepancy twice. Taking the worst event, $\mathcal{A} = \{\mathbf{y} : \hat{p}_n(\mathbf{y}) > p_{\mathrm{LN}}(\mathbf{y})\}$, collects the excess once.

![Ancestral sampling from a small model over nine strings: as the number of samples grows the empirical frequencies (green) approach the true p_LN (grey) and the total variation distance falls from 0.73 to 0.03.|620](../../../../assets/sampling-adapters/ancestral-tv.png)

## Why reshape the distribution?

If the model were a flawless estimator we could just sample from it. It is not, and the flaws concentrate in the **tail** of each next-token distribution. Three forces put unreliable mass there (see [[language-modeling]]):

- **Exposure bias.** Training only ever conditions on ground-truth prefixes, so the model is never taught to recover from its own mistakes.
- **The softmax.** It assigns strictly positive probability to every token, so nothing is ever truly ruled out.
- **Mean-seeking maximum likelihood.** The training objective spreads mass to cover the data rather than concentrating it.

Individually each of those tokens is negligible. Collectively they are not, and the arithmetic is worth doing once because the answer is larger than intuition suggests.

:::example The tail is not rare, it is just spread out
Suppose $100$ tokens each carry probability $10^{-5}$, so together they hold $10^{-3}$ of the mass at every step. Over a generation of $1000$ tokens, the probability of never drawing one of them is

$$
\left(1 - 100 \cdot 10^{-5}\right)^{1000} = \left(1 - 10^{-3}\right)^{1000} \approx 0.368 ,
$$

recognizably $e^{-1}$. So there is a **$63\%$ chance** of sampling at least one token from that set in a single passage of ordinary length.

An event with probability $10^{-5}$ feels like it will never happen, and at one draw that is right. Repeated a thousand times over a set of a hundred, it is closer to a coin flip. This is why the poor calibration of the tail matters at all: the model does not need to put much mass there for the sampler to reach it regularly, and one badly-scored token is enough to derail everything conditioned on it afterwards.
:::

The result: sampling from the full distribution occasionally draws a low-probability token that derails the sequence, and a smaller model cannot recover.

Two motivations for reshaping recur, and they pull in opposite directions.

**The tail is bad.** Translating "J'aime vim", the model rightly favors "I like vim.", but the tail also holds nonsense that ancestral sampling will occasionally emit. This argues for cutting the tail away.

**On high-entropy steps the mode is bad too.** High [[entropy]] means the distribution is *flat*: the model is uncertain because many continuations are genuinely legitimate. Its argmax is then not "the right answer" but the winner of a near-tie, holding a few percent of the mass while the other ninety-odd percent of plausible text gets discarded. Worse, the tie breaks the same way every time, so a maximizing decoder returns the same safe token in exactly the contexts that called for variety. This is the "404 Error" problem from [[language-modeling#why-the-most-probable-string-is-out-of-reach|the argmax discussion]], and it argues against sharpening too far toward the mode.

Adapters navigate between the two: trim enough tail to stay coherent, without collapsing onto a mode that is only an artifact of the model's uncertainty.

Formally, a next-token distribution is a point on the **probability simplex** $\Delta(\Sigma_{\mathrm{EOS}})$ ([[language-modeling#the-next-token-simplex|the geometry]]), and an adapter is a **simplex-to-simplex map** $\boldsymbol{\alpha} : \Delta(\Sigma_{\mathrm{EOS}}) \to \Delta(\Sigma_{\mathrm{EOS}})$: it takes one valid distribution and returns another, so we can still sample from it.

![The same three-token simplex and the same base distribution (0.45, 0.35, 0.20) as on the language-modeling page, now acted on by two adapters. Temperature at T = 0.25 sharpens it to (0.71, 0.26, 0.03) and stays inside the triangle, while dropping EOS and renormalizing lands on the a-b face at (0.56, 0.44, 0).|560](../../../../assets/sampling-adapters/simplex.svg)

The geometry separates the two families cleanly. Temperature never leaves the interior: every token keeps some mass, and the point only slides between the argmax vertex as $T \to 0$ and the centre as $T \to \infty$. Truncation leaves the interior for a **face**, where some token's probability is exactly zero, and no later step can bring it back. (Sharpening also shows why the mode is a slippery target: it moves mass toward the likeliest tokens, so with $a$ and $b$ nearly tied here, the first thing it does is drain $\mathrm{EOS}$ rather than head straight for $a$.)

## Temperature

**Temperature** rescales the [[logits]] by a factor $T > 0$ before the softmax. Writing the model's next-token logits as $z_y$,

$$
\widetilde{p}_{\mathrm{SM}}(y \mid \mathbf{y}_{<t}) = \frac{\exp(z_y / T)}{\sum_{y' \in \Sigma} \exp(z_{y'} / T)} = \frac{p_{\mathrm{SM}}(y \mid \mathbf{y}_{<t})^{1/T}}{\sum_{y' \in \Sigma} p_{\mathrm{SM}}(y' \mid \mathbf{y}_{<t})^{1/T}}.
$$

Temperature is a knob on the [[entropy]] of the distribution. At $T = 1$ it is unchanged. Lowering $T$ sharpens it toward greedy, and $T \to 0$ puts all mass on the argmax. Raising $T$ flattens it toward uniform.

![One next-token distribution reshaped by temperature: T = 0.5 sharpens it (entropy 1.88 bits), T = 2 flattens it (3.18 bits), with the base distribution shown in grey.|640](../../../../assets/sampling-adapters/temperature.png)

Peaky distributions (low $T$) yield mostly high-probability strings but can be repetitive, while flat distributions (high $T$) yield diverse but sometimes incoherent text.

## Truncation: top-k and top-p

A **truncation** adapter keeps a chosen set of tokens $\mathcal{C}(p_{\mathrm{SM}}(\cdot \mid \mathbf{y}_{<t})) \subseteq \Sigma$, sets the rest to zero, and renormalizes:

$$
\widetilde{p}_{\mathrm{SM}}(y \mid \mathbf{y}_{<t}) \propto
\begin{cases}
p_{\mathrm{SM}}(y \mid \mathbf{y}_{<t}) & y \in \mathcal{C}(p_{\mathrm{SM}}(\cdot \mid \mathbf{y}_{<t})) \\
0 & \text{otherwise.}
\end{cases}
$$

The methods differ only in how they choose the kept set $\mathcal{C}$.

**Top-k sampling** keeps the $k$ highest-probability tokens. GPT-2 exposes exactly this parameter, and $k = 1$ recovers greedy decoding.

![The output vector is scored against the vocabulary, and top-k keeps the highest-scoring tokens and samples among them.|480](../../../../assets/sampling-adapters/top-k-output.png)

The weakness is that $k$ is fixed while the distribution's shape is not: on a confident (low-entropy) step the top few tokens already cover almost all the mass, so a fixed $k$ dredges up junk from the tail. On an uncertain (high-entropy) step the same $k$ clips good options.

**Top-p sampling**, also called **nucleus sampling** ([[neural-text-degeneration-2020|Holtzman et al. 2020]]), fixes that by truncating on cumulative probability instead of count: keep the smallest set whose mass reaches a threshold $\pi$,

$$
\mathcal{C}(p_{\mathrm{SM}}(\cdot \mid \mathbf{y}_{<t})) = \underset{\Sigma' \subseteq \Sigma}{\arg\min}\ |\Sigma'| \quad \text{s.t.} \quad \sum_{y \in \Sigma'} p_{\mathrm{SM}}(y \mid \mathbf{y}_{<t}) \ge \pi.
$$

The size of this "nucleus" adapts to the model's confidence, small at a confident step and large at an uncertain one.

![Top-k (fixed k) versus nucleus (fixed mass) on a peaky and a flat distribution: fixed k = 5 reaches into the tail when the model is confident and clips good tokens when it is uncertain, while the nucleus keeps 2 tokens or 9 as the distribution demands.|560](../../../../assets/sampling-adapters/truncation.png)

## Adaptive truncation by information content

Nucleus sampling adapts the *size* of the kept set. A further family adapts *which* tokens by the **surprisal** $-\log p_{\mathrm{SM}}(y \mid \mathbf{y}_{<t})$, the information content of a token. High-quality human text tends to keep surprisal in a narrow band, neither too predictable nor too surprising ([Zhang et al. 2021](https://arxiv.org/abs/2004.10450)), which motivates targeting that band directly.

- **Mirostat** ([Basu et al. 2021](https://arxiv.org/abs/2007.14966)) tunes $k$ on the fly to hit a target surprisal $\tau$: at each step it keeps $k = |\{y : -\log p_{\mathrm{SM}}(y \mid \mathbf{y}_{<t}) \le 2\tau\}|$, samples, then nudges $\tau$ using the surprisal of the token it drew. Low $k$ risks repetition, large $k$ risks incoherence, and the feedback keeps it in between.
- **Locally typical sampling** ([Meister et al. 2023](https://arxiv.org/abs/2202.00666)) keeps tokens whose surprisal is closest to the distribution's own entropy $H(p_{\mathrm{SM}}(\cdot \mid \mathbf{y}_{<t}))$, i.e. the *locally typical set* $\{y : |\log p_{\mathrm{SM}}(y \mid \mathbf{y}_{<t}) + H(\cdot \mid \mathbf{y}_{<t})| < \varepsilon\}$ for a tolerance $\varepsilon > 0$, on the assumption that natural language carries information content close to the expected value given context. Unlike plain truncation it does not always pick the highest-probability tokens, which promotes lexical diversity and avoids the dull mode.
- **$\eta$-sampling** ([Hewitt et al. 2022](https://arxiv.org/abs/2210.15191)) combines an absolute floor with a relative one: keep $\{y : p_{\mathrm{SM}}(y \mid \mathbf{y}_{<t}) > \eta\}$ with $\eta = \min(\varepsilon, \sqrt{\varepsilon}\,\exp(-H(\cdot \mid \mathbf{y}_{<t})))$ for a floor $\varepsilon > 0$, so a token is dropped only if it is both rare in absolute terms and rare relative to the rest.

## Contrastive decoding

A different idea uses a second, weaker model to *locate* the tail rather than a threshold. **Contrastive decoding** ([Li et al. 2023](https://arxiv.org/abs/2210.15097)) scores a large **expert** $p_{\mathrm{EXP}}$ against a small **amateur** $p_{\mathrm{AMA}}$ (say GPT-2 XL vs GPT-2 small), because the failure modes shared by both, generic tokens and repetition, are exactly what the amateur over-weights. The scoring function is the log-ratio, restricted by a plausibility constraint that first discards tokens the expert deems unlikely:

$$
\mathcal{C} = \{y : p_{\mathrm{EXP}}(y \mid \mathbf{y}_{<t}) \ge \alpha \max_{y'} p_{\mathrm{EXP}}(y' \mid \mathbf{y}_{<t})\}, \qquad
s(\mathbf{y}_{<t}, y) = \frac{p_{\mathrm{EXP}}(y \mid \mathbf{y}_{<t})}{p_{\mathrm{AMA}}(y \mid \mathbf{y}_{<t})} \ \text{ for } y \in \mathcal{C}.
$$

This rewards tokens the expert prefers *more than* the amateur does, producing text most distinguishable as coming from the larger model.

## The precision-recall tradeoff

Every adapter that trims the tail is making the same bet, readable as a precision-recall tradeoff over sequences (the same efficacy study, [Meister et al. 2023](https://arxiv.org/abs/2307.03749)). Think of the "good" strings as the ones a human might write.

- **High precision** means placing probability *only* on good sequences. Sharpening (low $T$, small $k$ or $\pi$) raises precision: the tail is cut, so almost everything sampled is fluent.
- **High recall** means placing probability on *all* good sequences, even at the cost of some bad ones. Keeping the distribution broad raises recall: rare-but-valid text stays reachable, at the risk of occasional nonsense.

The two pull against each other, so no setting maximizes both. Choosing an adapter and its parameter decides how much recall to give up for precision: aggressive truncation buys precision and loses recall (safe but bland), light truncation does the reverse. The right balance depends on the task's [[entropy]], which is why temperature and top-p are exposed as knobs rather than fixed.

Every adapter here reshapes the model's *own* distribution, trading fluency against diversity. Steering generation toward an **external** target instead, a sentiment classifier, a grammar, or a JSON schema, is a different lever, covered in [[controlled-generation]].
