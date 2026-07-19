---
title: Logits
type: concept
created: 2026-07-09
updated: 2026-07-15
tags: [math, training]
status: draft
sources: ["src:d124aefb6f"]
---

# Logits

Logits are the raw, unnormalized scores a network produces at its final layer, just before a $\mathrm{softmax}$ (for a multi-class output) or a sigmoid (for a binary one). They are real numbers with no bound: a logit can be negative, zero, or large and positive. The softmax or sigmoid is what turns them into a probability distribution, so the logits are the model's opinion expressed on an unconstrained additive scale, before that opinion is squashed into $[0, 1]$.

![A linear layer scores the last hidden state against the vocabulary to produce logits, and softmax normalizes them into probabilities.|620](../../../../assets/logits/logits-pipeline.svg)

## Where they come from

In a [[transformer]] doing [[language-modeling]], the model turns the context into a hidden vector $\mathbf{h} \in \mathbb{R}^d$ and projects it onto the vocabulary with an unembedding matrix $\mathbf{W}_u \in \mathbb{R}^{V \times d}$, where $V$ is the vocabulary size. (Language modeling writes that vocabulary as $\Sigma_{\mathrm{EOS}}$, the tokens plus the stop symbol, so $V = |\Sigma_{\mathrm{EOS}}|$ there. This page keeps $V$ because logits are not particular to language models.) The result is the logit vector $\mathbf{z} = \mathbf{W}_u \mathbf{h} \in \mathbb{R}^V$, one score per token, and the softmax normalizes it:

$$
\mathbf{z} = \mathbf{W}_u \mathbf{h}, \qquad p_i = \frac{\exp(z_i)}{\sum_{j=1}^{V} \exp(z_j)}.
$$

Each logit $z_i$ is the dot product of the hidden state with token $i$'s row of $\mathbf{W}_u$, so it measures the affinity between the current context and that token. The same holds in any classifier: the pre-activation inputs to the final softmax (multi-class) or sigmoid (binary) are the logits, whatever produced them.

## Why they are called logits

The name comes from the **logit function** in statistics, the inverse of the sigmoid (logistic) function. For a probability $p$,

$$
\mathrm{logit}(p) = \ln\!\left(\frac{p}{1 - p}\right),
$$

the **log-odds**: the logarithm of the odds $p/(1-p)$. Joseph Berkson coined the term in 1944 as a contraction of "log-it", by analogy with "probit" (probability unit).

The link to neural networks is exact in the binary case. The sigmoid $\sigma(z) = 1 / (1 + e^{-z})$ maps a log-odds value back to a probability, and it is the inverse of the logit, so $\sigma(\mathrm{logit}(p)) = p$. The raw score $z$ fed into a sigmoid therefore *is* the log-odds of the positive class. That is literally a logit, and the name stuck.

For the multi-class case the term is a loose generalization. Softmax is the multivariable analogue of the sigmoid, so its inputs get called logits too, but softmax is shift-invariant, $\mathrm{softmax}(\mathbf{z} + c\,\mathbf{1}) = \mathrm{softmax}(\mathbf{z})$, so the individual $z_i$ are pinned down only up to a shared additive constant. What is well defined is a *difference*: $z_i - z_j = \ln(p_i / p_j)$ is the exact log-odds between classes $i$ and $j$. So multi-class logits are log-odds up to an arbitrary offset, which is why the original binary meaning generalizes only loosely.

## Why work with logits at all

Because logits live on an unbounded additive scale, several operations are clean there that would be awkward after the softmax has compressed everything into $[0, 1]$:

- **Temperature.** Dividing logits by $T$ before the softmax, $p_i \propto \exp(z_i / T)$, sharpens or flattens the distribution. This is the temperature knob in [[sampling-adapters]] and the softened targets in [[knowledge-distillation]].
- **Masking.** Setting a logit to $-\infty$ (in practice a large negative number) drops a token, giving it zero probability after softmax. This is how causal masks and forbidden-token constraints are applied.
- **Numerical stability.** Training does not softmax then take a log. It computes the cross-entropy loss directly from the logits with the log-sum-exp trick, which avoids overflow and underflow. This is why deep-learning libraries pair a loss with logits (for example "cross-entropy with logits") rather than with probabilities. The cross-entropy objective of [[language-modeling]] and [[maximum-likelihood-estimation]] is defined in these terms.

In short, the logits carry all the information of the output distribution in a form that is easy to reshape, so most of the machinery around a model's predictions operates on logits and applies the softmax only at the very end.
