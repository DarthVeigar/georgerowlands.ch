---
title: Entropy
type: concept
created: 2026-07-14
updated: 2026-07-29
tags: [probability, generative]
status: mature
sources: ["src:c60e7e643b", "src:d77a89c7f0"]
---

# Entropy

The **entropy** of a discrete distribution measures how uncertain a draw from it is. For a distribution $p$ over a countable set $\mathcal{X}$,

$$
H(p) = \sum_{x \in \mathcal{X}} p(x)\,\bigl(-\log p(x)\bigr) = \mathbb{E}_{x \sim p}[-\log p(x)].
$$

For an outcome with $p(x)=0$, its entropy contribution is defined as zero because

$$
\lim_{u\to0^+}-u\log u=0.
$$

An impossible outcome is never drawn, so it contributes nothing to the average even though its individual surprisal would be infinite.

The quantity $-\log p(x)$ is the **surprisal** (information content) of outcome $x$: a rarer outcome is more surprising. Entropy is the average surprisal. With $\log$ base 2 it is measured in **bits**, the number of yes/no questions needed on average to pin down the outcome.

:::note Surprisal and algorithmic complexity
Surprisal and [[kolmogorov-complexity#probabilistic-surprisal-and-algorithmic-complexity|Kolmogorov complexity]] both describe information in a particular outcome, but they use different baselines. Surprisal $-\log p(x)$ is relative to a chosen probability model $p$. Kolmogorov complexity asks for the shortest program that produces $x$. A simple string can therefore have high surprisal under a badly matched model while still having low Kolmogorov complexity.
:::

:::example Reading surprisal in bits
An outcome with probability $1/2$ has surprisal

$$
-\log_2(1/2)=1\ \text{bit},
$$

while an outcome with probability $1/8$ has surprisal $3$ bits. Independent surprises add because

$$
-\log_2\bigl(p(x)p(y)\bigr)
=-\log_2p(x)-\log_2p(y).
$$

Two independent fair-coin outcomes therefore carry $1+1=2$ bits together.
:::

For text generation it is arguably the single most useful property of a distribution to reason about, because it tells you at a glance whether there are many good next tokens or only a few.

## Reading entropy

Every entropy term is nonnegative because $0<p(x)\le1$ implies $-\log p(x)\ge0$. Hence $H(p)\ge0$. Entropy is zero only when one outcome has probability one and every other outcome has probability zero.

To see why the uniform distribution has maximum entropy, let $u(x)=1/n$ on a finite set of $n$ outcomes. Nonnegativity of [[kullback-leibler-divergence|KL divergence]] gives

$$
\begin{aligned}
0
&\le D_{\mathrm{KL}}(p\mathbin{\|}u) \\
&=\sum_xp(x)\log\frac{p(x)}{1/n} \\
&=\sum_xp(x)\log p(x)+\log n \\
&=\log n-H(p).
\end{aligned}
$$

Therefore

$$
H(p)\le\log n,
$$

with equality exactly when $p=u$. This derives the claimed maximum rather than relying only on the intuition that a flat distribution is uncertain.

Two next-token distributions over the same ten tokens illustrate the two extremes:

![Two next-token distributions over ten tokens: a peaked one (low entropy, 0.9 bits) where one token dominates, and a flat one (high entropy, 3.3 bits) where mass is spread widely.|560](../../../../assets/entropy/entropy-bars.png)

:::example The probabilities, not only the support size
For

$$
p=(0.5,0.5,0,0),
$$

only two outcomes occur, and

$$
H(p)
=-0.5\log_2 0.5-0.5\log_2 0.5
=1\ \text{bit}.
$$

For

$$
q=(0.75,0.20,0.05,0),
$$

three outcomes occur, but

$$
\begin{aligned}
H(q)
&=-0.75\log_2 0.75
  -0.20\log_2 0.20
  -0.05\log_2 0.05 \\
&\approx 0.311+0.464+0.216 \\
&\approx 0.991\ \text{bits}.
\end{aligned}
$$

The two entropies are almost the same even though their support sizes differ. The dominant $0.75$ outcome makes $q$ much easier to predict than a uniform distribution over its three possible outcomes, whose entropy would be $\log_2 3\approx1.585$ bits.
:::

## Differential entropy

For a continuous random variable with density $p$, the analogous quantity is **differential entropy**:

$$
h(p) = -\int p(x)\log p(x)\,dx.
$$

For a $d$-dimensional [[multivariate-gaussian|Gaussian]] $X\sim\mathcal{N}(\boldsymbol{\mu},\boldsymbol{\Sigma})$,

$$
h(X)
=\frac{1}{2}
\log\left((2\pi e)^d|\boldsymbol{\Sigma}|\right).
$$

In one dimension this becomes

$$
h(X)=\frac{1}{2}\log(2\pi e\sigma^2).
$$

A larger covariance determinant means that probability mass occupies a larger volume and therefore has greater differential entropy.

Differential entropy is not an absolute count of information in the way discrete entropy is. It can be negative and changes under a rescaling or other smooth coordinate transformation. If $Y=g(X)$ is one-to-one and differentiable, then

$$
h(Y)
=h(X)+\mathbb{E}
\left[
\log|\det\mathbf{J}_g(X)|
\right].
$$

:::example Why differential entropy can be negative and scale dependent
Let $X$ be uniform on $[0,1/4]$. Its density is $p(x)=4$ on that interval, so with base-2 logarithms,

$$
\begin{aligned}
h(X)
&=-\int_0^{1/4}4\log_2 4\,dx \\
&=-2\ \text{bits}.
\end{aligned}
$$

There is no contradiction. A density can exceed one because density is probability per unit, not probability itself.

For a rescaling $Y=aX$ with $a\ne0$, the Jacobian is $|a|$, so

$$
h(Y)=h(X)+\log|a|.
$$

Changing a measurement from metres to centimetres multiplies all numerical values by $100$ and adds $\log 100$ to differential entropy. The underlying physical uncertainty did not change. Only the coordinate scale did.
:::

By contrast, [[mutual-information]] and [[kullback-leibler-divergence]] remain invariant under a shared smooth one-to-one reparameterization because their Jacobian terms cancel.

The continuous definitions and Gaussian entropy used throughout the Bayesian pages follow the original variational-inference note.

## Relation to cross-entropy, KL, and perplexity

Entropy is the reference point for the losses used to train and evaluate [[language-modeling|language models]]. Given a true distribution $p$ and a model distribution $q$, the **cross-entropy** is the average surprisal assigned by $q$ to outcomes actually drawn from $p$:

$$
H(p,q)
=-\sum_xp(x)\log q(x).
$$

Subtracting the entropy of $p$ makes the extra cost explicit:

$$
\begin{aligned}
H(p,q)-H(p)
&=-\sum_xp(x)\log q(x)
  +\sum_xp(x)\log p(x) \\
&=\sum_xp(x)\log\frac{p(x)}{q(x)} \\
&=D_{\mathrm{KL}}(p\mathbin{\|}q).
\end{aligned}
$$

Therefore

$$
H(p,q)=H(p)+D_{\mathrm{KL}}(p\mathbin{\|}q).
$$

Since KL divergence is nonnegative, the cross-entropy is smallest when $q=p$. If $p$ is fixed, maximum-likelihood training minimizes this extra coding cost by moving $q$ toward the data distribution.

:::example Cross-entropy as wasted bits
Let

$$
p=(0.75,0.25),
\qquad
q=(0.5,0.5).
$$

The intrinsic uncertainty is

$$
H(p)
=-0.75\log_2 0.75-0.25\log_2 0.25
\approx0.811\ \text{bits}.
$$

The uniform model assigns one bit to either outcome, so

$$
H(p,q)
=-0.75\log_2 0.5-0.25\log_2 0.5
=1\ \text{bit}.
$$

The difference is

$$
D_{\mathrm{KL}}(p\mathbin{\|}q)
=1-0.811
\approx0.189\ \text{bits per outcome}.
$$

Those $0.189$ bits are not uncertainty inherent in the data. They are the cost of using the wrong model.
:::

When logarithms use base two, **perplexity** is

$$
\operatorname{PPL}=2^{H(p,q)}.
$$

With natural logarithms it is $\exp(H(p,q))$. Perplexity converts average code length back into an effective number of equally likely choices. The cross-entropy of $1$ bit in the example has perplexity $2^1=2$. A uniform distribution over $n$ outcomes has entropy $\log_2n$ and perplexity $n$.

## Entropy in language generation

An autoregressive model emits a next-token distribution at every step, and its entropy varies enormously with context.

- **High-entropy steps** have many plausible continuations. After "BOS My name is" a huge number of names are reasonable, so the distribution has a long tail.
- **Low-entropy steps** have few. After "BOS My name" almost all mass is on "is", with a small remainder on "'s", "was", a comma.
- **Context lowers entropy.** "My car \_\_\_" admits is / drives / was / has / runs (high entropy), but "It was so cold this morning. My car \_\_\_" concentrates on "battery" (then "didn't start"). Adding context rules options out. This is also why [[prompting]] works: a prompt narrows the plausible continuations for the tokens that matter.

The same lens describes whole *tasks* better than the usual "open-ended vs not" spectrum. Sentence translation ("J'aime vim" -> "I like vim") is **low entropy**: few good outputs. Writing a web document is **high entropy**: many good outputs. Which [[language-modeling#decoding|decoding algorithm]] to use follows from this, low-entropy tasks tolerate maximization, high-entropy tasks need sampling.

## Modes and typicality

The **mode** of a distribution is its single most probable outcome, $\arg\max_x p(x)$. Informally a distribution also has **modes** (plural): sets of *similar* outcomes that together carry meaningful probability, where similarity is semantic rather than exact. The strings "Lindy hop is a type of dance...", "Waltz is a traditional dance..." form one mode. The strings "Take two pounds of potatoes...", "First, generously season the..." form another.

For an i.i.d. sequence $X_1,\ldots,X_n$, the typical-set calculation makes the many-outcomes effect explicit. Typical sequences satisfy approximately

$$
-\frac{1}{n}\log_2p(X_1,\ldots,X_n)
\approx H(X),
$$

so each typical sequence has probability about $2^{-nH(X)}$. Because the typical set carries almost all probability, it must contain roughly $2^{nH(X)}$ such sequences. Probability is spread across exponentially many individually unlikely outcomes.

The key fact for generation is that in a high-entropy distribution **the mode is atypical**. Almost all the probability sits on the many individually-unlikely strings, so a *typical* sample looks nothing like the single most probable one, and the argmax is often degenerate (the most probable web page is "404 Error: Page not found"). This is why searching for the highest-probability string is the wrong goal for open-ended generation, and why the entropy of the target distribution, not just its peak, decides how to decode ([[language-modeling#decoding|decoding]]).

The language-generation examples and typicality discussion follow the generating-text tutorial. This version additionally writes out the maximum-entropy argument, discrete calculations, differential-entropy scaling, cross-entropy excess, and typical-set size.
