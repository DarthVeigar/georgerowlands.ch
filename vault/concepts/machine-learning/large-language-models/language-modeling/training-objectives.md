---
title: Training objectives
type: concept
created: 2026-07-16
updated: 2026-07-16
tags: [training, generative, theory, optimization]
status: draft
sources: ["src:914e62e397"]
---

# Training objectives

[[language-modeling]] derives the standard objective: maximize the likelihood of the corpus, equivalently minimize the negative log-likelihood, which turns out to be a sum of cross-entropies. That is the *what*.

This page asks *why that objective and not another*, and the answer reframes everything above it. Training is a search for the model closest to the data, "closest" means a **divergence**, and the objective is a *choice* of which divergence to use. Cross-entropy is one choice. It is a good one, it is nearly universal, and it is not free: most of what people complain about in generated text is a consequence of it.

## Two assumptions

Everything rests on two, and both are worth stating because both are false in practice.

:::note The i.i.d. assumption
The strings $\mathbf{y}^{(1)},\dots,\mathbf{y}^{(N)}$ in the corpus $\mathcal{D}$ are drawn independently from one unknown distribution $p_{\mathrm{LM}}$.

Real corpora violate this immediately. Documents are too long for a model's context, so they get chopped into paragraphs and each chunk is treated as its own data point, which is plainly not independent of the chunk before it. The observed cost is small and is generally judged to be outweighed by the extra usable data, but the model cannot learn anything that lives above the chunk, discourse structure being the obvious casualty.
:::

:::note The parametrized-family assumption
$p_{\mathrm{LM}}$ is a member of the family $\{p_{\boldsymbol{\theta}} \mid \boldsymbol{\theta} \in \Theta\}$ that our model can express.

For an [[n-gram-models|n-gram model]] $\boldsymbol{\theta}$ is a pile of simplices, one per context; for a neural model it is the weights. The assumption says the truth is somewhere in there and we only have to find it. It is essentially never true, and the [section on misspecification](#when-the-model-cannot-be-right) is what happens when we admit that.
:::

## The data as a distribution

We want the model close to $p_{\mathrm{LM}}$, but $p_{\mathrm{LM}}$ is exactly what we do not have. What we have is a finite sample from it, so we use the sample *as* a distribution.

The **empirical distribution** puts an equal spike of mass on each observed string and nothing anywhere else:

$$
\tilde{p}(\mathbf{y}) \coloneqq \frac{1}{N}\sum_{n=1}^{N}\delta_{\mathbf{y}^{(n)}}(\mathbf{y}),
\qquad
\delta_{\mathbf{y}'}(\mathbf{y}) = \begin{cases} 1 & \mathbf{y} = \mathbf{y}' \\ 0 & \text{otherwise}\end{cases}
$$

This is a small move with a large consequence. "Fit the training data" is a vague instruction about a *set*; $\tilde{p}$ turns it into "match this distribution", which is a precise instruction with a well-developed toolkit behind it. In machine learning $\tilde{p}$ is often called the one-hot encoding of a dataset, and per-symbol it is exactly the one-hot target vector that [[language-modeling#each-nll-term-is-a-cross-entropy|the NLL loss]] compares against.

## The objective is a choice of divergence

Now the search has a shape. Pick a measure $M$ of how far apart two distributions are, and minimize it:

$$
\hat{\boldsymbol{\theta}} = \underset{\boldsymbol{\theta}\in\Theta}{\arg\min}\ M\big(\tilde{p},\ p_{\boldsymbol{\theta}}\big)
$$

Everything hinges on $M$. The standard choice is **cross-entropy**, which for distributions $p_1$ (with support $\mathcal{Y}$) and $p_2$ is

$$
H(p_1, p_2) = -\sum_{\mathbf{y}\in\mathcal{Y}} p_1(\mathbf{y})\log p_2(\mathbf{y}).
$$

Coding theory says what that number *is*, and it is the clearest way to read it: the cross-entropy is the expected number of bits to encode an event drawn from $p_1$ when using the code that is optimal for $p_2$. Since the optimal code for $p_1$ spends $-\log p_1(\mathbf{y})$ bits on an event of probability $p_1(\mathbf{y})$, using the wrong code always costs more, and $H(p_1,p_2)$ is minimized exactly when $p_2 = p_1$. That is why minimizing it makes the model match the data. Note it is **not symmetric**: $H(p_1,p_2) \neq H(p_2,p_1)$, and which argument is the data matters enormously, as the next section shows.

The waste itself has a name. The **KL divergence** is the *extra* bits, the cross-entropy minus what an optimal code would have spent:

$$
\mathrm{KL}(p_1 \mathbin{\|} p_2)
= \sum_{\mathbf{y}\in\mathcal{Y}} \Big(p_1(\mathbf{y})\log p_1(\mathbf{y}) - p_1(\mathbf{y})\log p_2(\mathbf{y})\Big)
= H(p_1,p_2) - H(p_1)
$$

:::warning The source has this backwards
The script writes the KL definition with the two terms the other way round, $\sum p_1 \log p_2 - p_1 \log p_1$, which equals $\sum p_1 \log (p_2/p_1) = -\mathrm{KL}(p_1 \mathbin{\|} p_2)$: the *negative* of the divergence, so it is always $\le 0$. That contradicts the script's own footnote requiring $D(p\mathbin{\|}q) \ge 0$, and its own prose calling it "the additional number of bits". The form above is the correct one.
:::

Because $H(p_1)$ does not depend on $\boldsymbol{\theta}$, minimizing $\mathrm{KL}(\tilde{p} \mathbin{\|} p_{\boldsymbol{\theta}})$ and minimizing $H(\tilde{p}, p_{\boldsymbol{\theta}})$ give the same answer. And both give the same answer as maximum likelihood.

:::proof Cross-entropy against the empirical distribution is maximum likelihood
Take $0\log 0 = 0$, so the only strings contributing to the sum are those in the support of $\tilde{p}$, which is to say the corpus:

$$
\begin{aligned}
H(\tilde{p}, p_{\boldsymbol{\theta}})
&= -\sum_{\mathbf{y}\in\Sigma^*}\tilde{p}(\mathbf{y})\log p_{\boldsymbol{\theta}}(\mathbf{y}) \\
&= -\sum_{\mathbf{y}\in\Sigma^*}\frac{1}{N}\sum_{n=1}^{N}\delta_{\mathbf{y}^{(n)}}(\mathbf{y})\log p_{\boldsymbol{\theta}}(\mathbf{y}) \\
&= -\frac{1}{N}\sum_{n=1}^{N}\log p_{\boldsymbol{\theta}}\big(\mathbf{y}^{(n)}\big)
= -\frac{1}{N}\,\ell(\boldsymbol{\theta})
\end{aligned}
$$

The Dirac delta collapses the sum over all of $\Sigma^*$ onto the observed strings. So the cross-entropy is the negative log-likelihood divided by $N$, and minimizing one maximizes the other: the objectives are the same up to a constant that does not depend on $\boldsymbol{\theta}$.
:::

So three things people describe as different objectives, minimize cross-entropy, minimize KL to the data, maximize likelihood, are one objective wearing three hats. Each hat is a different intuition about what training is doing: match the data distribution, waste as few bits as possible, make the observed corpus as probable as possible.

## The cost: cross-entropy is mean-seeking

Here is the part that reframes the rest. The choice of $M$ is not neutral, and cross-entropy has a specific and consequential bias.

Look again at $H(\tilde{p}, p_{\boldsymbol{\theta}}) = -\sum \tilde{p}\log p_{\boldsymbol{\theta}}$. If the model assigns probability zero to any string the data contains, that term is $-\log 0 = \infty$ and the loss is infinite. **The model must put mass on everything in the data.** But nothing in the objective punishes it for putting mass on things *not* in the data, because those strings have $\tilde{p} = 0$ and drop out of the sum entirely.

The pressure is therefore one-directional: cover everything, at no cost for over-covering. The model responds by smearing mass across all of $\Sigma^*$, which is called **mean-seeking** behaviour. In practice that means strings a person would call gibberish get non-zero probability, because nothing ever told the model not to.

Two things make this worse rather than better. The softmax cannot output an exact zero (see [[representation-based-models#what-the-softmax-is-actually-optimizing]]), so a model *cannot* rule a string out even if it wanted to. And whether the behaviour is a defect at all depends on the use: if you are scoring strings and care about their relative ranking, refusing to write anything off is arguably right; if you are generating, it is exactly the reservoir of bad text that [[sampling-adapters|truncation samplers]] exist to cut away.

The opposite bias has a name too. Minimizing the **reverse** direction $\mathrm{KL}(p_{\boldsymbol{\theta}} \mathbin{\|} p_{\mathrm{LM}})$ is **mode-seeking**: it penalizes the model for putting mass where the truth has none, so the model retreats onto a few high-probability modes and is willing to abandon parts of the true support. For generation that sounds like what we want.

:::note So why is nobody using reverse KL?
Not because it is worse. Because of what each direction needs to *compute*.

The forward direction $\mathrm{KL}(\tilde{p} \mathbin{\|} p_{\boldsymbol{\theta}})$ takes its expectation over $\tilde{p}$, and we have samples from the data, so a Monte Carlo estimate is exactly the average over the corpus. That is the whole trick.

The reverse direction $\mathrm{KL}(p_{\boldsymbol{\theta}} \mathbin{\|} p_{\mathrm{LM}})$ needs $p_{\mathrm{LM}}(\mathbf{y})$, a *probability*, for strings the model dreams up. Nobody can query the true distribution of English for the probability of an arbitrary string. We have samples from $p_{\mathrm{LM}}$, not access to it.

So the choice is forced by what a dataset is, not by which divergence describes language better. That asymmetry is also why methods reaching for mode-seeking behaviour end up borrowing from reinforcement learning, where a reward model stands in for the query we cannot make.
:::

## When the model cannot be right

The parametrized-family assumption said the truth is inside our model family. If it is, the theory is reassuring: under regularity conditions, and given i.i.d. data and a unique minimizer, the maximum likelihood estimate is **consistent**, converging in probability to the true parameters as $N$ grows (see [[estimators]]).

It is not. Real models are misspecified: $p_{\mathrm{LM}}$ is simply not in the family. So is the fitted model meaningless?

No, and the reason is worth carrying. The optimum becomes an **information projection**: the point on the manifold of reachable models $\{p_{\boldsymbol{\theta}}\}$ that is closest to $p_{\mathrm{LM}}$, where "closest" is measured by the divergence you picked. Training does not fail when the truth is unreachable, it lands on the nearest reachable thing.

That gives the choice of $M$ its final significance. It is not only an objective, it is the definition of *which* wrong model you get when no right one exists. Different divergences project to different points, with different properties, and since misspecification is the normal case, that projection is what a trained model always is.

## Teacher forcing and exposure bias

One more choice is buried in the objective. Every conditional is $p_{\boldsymbol{\theta}}(y_t \mid \mathbf{y}_{<t})$, and at training time we get to decide what $\mathbf{y}_{<t}$ actually contains: the ground-truth prefix from the corpus, or what the model itself predicted for the earlier positions.

Using the ground truth is **teacher forcing**. Even when the model gets a step wrong, we hand it the correct history for the next one. Cross-entropy essentially mandates this, since the conditionals in the objective are defined against the ground-truth context.

The trouble arrives at generation time, when there is no teacher. The model must condition on its *own* output, a situation it never saw in training, so an early mistake shifts the context off the training distribution, which makes the next mistake likelier, and the errors compound. This is **exposure bias**, and it is a mismatch between the training and inference regimes rather than a bug in either.

The obvious fix is to feed the model its own predictions during training, which is what **scheduled sampling** does after an initial teacher-forced period. It is unstable early on, when the model's own outputs are noise, and it costs something real: the resulting estimator is no longer consistent.

## Other objectives

**Masked language modelling** conditions on both sides of a position rather than only the left:

$$
\ell_{\texttt{MLM}}(\boldsymbol{\theta}) = \sum_{n=1}^{N}\sum_{t=1}^{|\mathbf{y}|}\log p_{\boldsymbol{\theta}}\big(y_t \mid \mathbf{y}_{<t},\, \mathbf{y}_{>t}\big)
$$

This is a **pseudolikelihood**, an approximation to the true log-likelihood by a product of conditionals, an idea from thermodynamics where the full conditionals of an Ising model were far easier to compute than the marginal they multiply to. Its motivation is the Cloze task from psychology: predict the omitted word from a passage. [[bert|BERT]] is the well-known instance.

The catch is formal and worth being blunt about: **a masked language model is not a language model.** It does not define a distribution over $\Sigma^*$ at all, so nothing in [[tightness]] even applies to it. It is a useful pretrained encoder, and calling it a language model is a category error.

**Auxiliary tasks** bolt on a second objective, as BERT did with next-sentence prediction. These have no formal relationship to language modelling, and they likely break the criteria in [[tightness]] as well.

## Training in practice

Everything above says *what* to minimize. Making it happen is mostly the machinery in the [[gradient-descent|optimization track]], and only a few pieces are specific to language models.

**The data is split** into a training set and a test set, with the test set held back so final performance is measured on data that had no say in the parameters. Overlap between them is **data leakage** and quietly invalidates the number. A **validation** set carved out of training data acts as the in-flight check on generalization, and is what stopping decisions read.

**The optimization itself** is standard: [[backpropagation]] supplies the gradients, [[gradient-descent]] and specifically its [[gradient-descent#stochastic-gradient-descent|minibatch form]] takes the steps, and in practice one of the [[optimizers]], almost always Adam or AdamW. One language-model-specific wrinkle: minibatches are drawn *without* replacement, which breaks the i.i.d. sampling the unbiasedness proof assumes, so the gradient estimates are technically biased. It does not appear to hurt, and the ordering matters enough that choosing it well is its own subfield in curriculum learning.

**Initialization** matters more than it looks, since where you start decides which minimum you reach and how long it takes. The language-model-specific point is that the embedding layer and the output projection have very different input and output sizes, which aggravates [[vanishing-gradients|vanishing and exploding gradients]]; Xavier and He initialization exist to keep the variance of activations comparable across layers of unequal width.

**Early stopping** halts training when validation performance stops improving, trading training fit for generalization, which makes it a regularizer. It is not unambiguously good: the **grokking** phenomenon has models sitting at mediocre validation performance for a long time, apparently overfit, and then suddenly generalizing. Early stopping would have cut that off.

**Regularization** is any change that buys generalization at the cost of training performance. Weight decay penalizes large parameters, and the distinction between it and $L_2$ regularization is not cosmetic once an adaptive optimizer is involved (see [[optimizers#adamw]]). Dropout randomly zeroes activations during training, penalizing over-reliance on any single unit.

The one regularizer specific to language models is **entropy regularization**, and it follows directly from the mean-seeking discussion. A model that has overfit tends to dump all its mass on one symbol, so we push back by rewarding [[entropy|high-entropy]] output distributions, in the spirit of the maximum entropy principle: prefer the distribution that is least committed beyond what the data forces.

- **Label smoothing** moves a slice of mass in the *target* distribution off the ground-truth symbol and spreads it over the rest of the vocabulary. It is equivalent to adding $\mathrm{KL}(u \mathbin{\|} p_{\boldsymbol{\theta}})$ to the loss, with $u$ uniform.
- The **confidence penalty** works on the model's own output, adding $-\beta H(p_{\boldsymbol{\theta}})$ to the loss so that low-entropy, overconfident distributions are penalized.

:::warning A sign to watch in the source
The script says the confidence penalty adds $H(p_{\boldsymbol{\theta}})$ to the loss "to encourage high entropy". Adding entropy to a quantity being *minimized* rewards **low** entropy, which is the opposite of a confidence penalty and contradicts the sentence's own intent. The term enters with a minus sign, as above.
:::
