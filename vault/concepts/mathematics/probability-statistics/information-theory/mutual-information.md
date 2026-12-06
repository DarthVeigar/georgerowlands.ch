---
title: Mutual information
type: concept
created: 2026-07-29
updated: 2026-07-29
tags: [probability, theory, embeddings]
status: mature
sources: ["src:3fb9f59148", "[[implicit-mf-2014]]"]
---

# Mutual information

**Mutual information** measures how much learning one random variable reduces uncertainty about another. It detects any statistical dependence, not only linear dependence, and it is symmetric even though its entropy-reduction interpretations are directional.

For random variables $X$ and $Y$ with a joint density or mass function, conditional entropy is

$$
H(X\mid Y)
=\mathbb{E}_{(x,y)\sim p(x,y)}[-\log p(x\mid y)].
$$

Writing out the expectation shows both levels of averaging:

$$
\begin{aligned}
H(X\mid Y)
&=\sum_y p(y)H(X\mid Y=y) \\
&=-\sum_y p(y)\sum_xp(x\mid y)\log p(x\mid y) \\
&=-\sum_{x,y}p(x,y)\log p(x\mid y).
\end{aligned}
$$

The quantity $H(X\mid Y=y)$ is the uncertainty after one particular observation $y$. Conditional entropy $H(X\mid Y)$ averages that remaining uncertainty over all values of $Y$, weighted by how often each value occurs.

Mutual information is the expected reduction in entropy:

$$
I(X;Y)
=H(X)-H(X\mid Y).
$$

By symmetry, it is also

$$
I(X;Y)
=H(Y)-H(Y\mid X).
$$

![Mutual information is the part of the uncertainty in two variables that is shared.](../../../../assets/mutual-information/shared-information.png)

## Equivalent forms

The entropy chain rules are

$$
H(X,Y)=H(X)+H(Y\mid X)=H(Y)+H(X\mid Y).
$$

Use the second equality to replace the conditional entropy in the definition:

$$
\begin{aligned}
I(X;Y)
&=H(X)-H(X\mid Y) \\
&=H(X)-\bigl(H(X,Y)-H(Y)\bigr) \\
&=H(X)+H(Y)-H(X,Y).
\end{aligned}
$$

The last expression is unchanged if $X$ and $Y$ are swapped. This proves the symmetry

$$
I(X;Y)=I(Y;X),
$$

even though the first interpretation talks about reducing uncertainty in $X$ by observing $Y$.

Writing each entropy as an expectation gives another useful form:

$$
\begin{aligned}
I(X;Y)
&=\sum_{x,y}p(x,y)
\left[
\log p(x,y)-\log p(x)-\log p(y)
\right] \\
&=\sum_{x,y}p(x,y)
\log\frac{p(x,y)}{p(x)p(y)} \\
&=D_{\mathrm{KL}}
\left(
 p(x,y)\mathbin{\|}p(x)p(y)
\right).
\end{aligned}
$$

The comparison distribution $p(x)p(y)$ is what the joint distribution would be under independence. Mutual information therefore measures how far the actual joint behavior is from independence.

Because [[kullback-leibler-divergence|KL divergence]] is nonnegative,

$$
I(X;Y)\ge0.
$$

Equality holds exactly when $p(x,y)=p(x)p(y)$ almost everywhere, which is the definition of independence.

:::example Independent bits versus a copied bit
Let $X$ and $Y$ both be fair binary variables.

If they are independent, each joint outcome has probability $1/4$, while each marginal product is also

$$
p(x)p(y)=\frac{1}{2}\frac{1}{2}=\frac{1}{4}.
$$

Every log ratio is therefore $\log_2((1/4)/(1/4))=0$, so

$$
I(X;Y)=0.
$$

Now let $Y=X$. Only $(0,0)$ and $(1,1)$ occur, each with probability $1/2$. For either realized pair,

$$
\log_2\frac{p(x,y)}{p(x)p(y)}
=\log_2\frac{1/2}{(1/2)(1/2)}
=1\ \text{bit}.
$$

Averaging the two one-bit contributions gives

$$
I(X;Y)=1\ \text{bit}.
$$

Observing $Y$ reveals the formerly unknown bit $X$ exactly.
:::

Unlike [[correlation]], mutual information also detects nonlinear dependence.

:::example Zero correlation but positive mutual information
Let $X$ be uniform on $\{-1,0,1\}$ and set $Y=X^2$. Then

$$
\operatorname{Cov}(X,Y)
=\mathbb{E}[X^3]-\mathbb{E}[X]\mathbb{E}[X^2]
=0-0\cdot\frac{2}{3}
=0.
$$

The Pearson correlation is zero, but $Y$ is completely determined by $X$. Since $P(Y=0)=1/3$ and $P(Y=1)=2/3$,

$$
\begin{aligned}
I(X;Y)
&=H(Y)-H(Y\mid X) \\
&=H(Y) \\
&=-\frac{1}{3}\log_2\frac{1}{3}
  -\frac{2}{3}\log_2\frac{2}{3} \\
&\approx0.918\ \text{bits}.
\end{aligned}
$$

Correlation misses the symmetric nonlinear relationship because positive and negative values of $X$ cancel. Mutual information does not.
:::

:::note Continuous variables and coordinate changes
Differential entropy can be negative and changes under coordinate transformations. Mutual information remains nonnegative because it is a KL divergence.

For smooth one-to-one transformations $U=g(X)$ and $V=h(Y)$, the joint density gains one inverse-Jacobian factor for $g$ and one for $h$. The product of the marginal densities gains exactly the same two factors. They cancel in

$$
\frac{p_{U,V}(u,v)}{p_U(u)p_V(v)},
$$

so $I(U;V)=I(X;Y)$. This is why mutual information is invariant even though the individual differential entropies are not.
:::

## Pointwise mutual information

**Pointwise mutual information (PMI)** is the log-density ratio inside the expectation that defines mutual information. For a particular pair of outcomes $(x,y)$,

$$
\operatorname{PMI}(x,y)
=
\log\frac{p(x,y)}{p(x)p(y)}.
$$

It measures how much more or less often that pair occurs than independence predicts:

- $\operatorname{PMI}(x,y)>0$ means the pair occurs together more often than expected,
- $\operatorname{PMI}(x,y)=0$ means the pair has exactly the probability predicted by independence,
- $\operatorname{PMI}(x,y)<0$ means the outcomes avoid each other relative to independence.

Mutual information is the average PMI under the joint distribution:

$$
I(X;Y)
=
\mathbb{E}_{(X,Y)\sim p}
[\operatorname{PMI}(X,Y)].
$$

This explains why PMI can be negative for an individual pair while mutual information cannot be negative overall.

For a word $w$ and context $c$, estimate the probabilities from a corpus of word-context pairs $D$. Writing $\#(w,c)$ for their joint count, $\#(w)$ and $\#(c)$ for marginal counts, and $|D|$ for the total number of pairs,

$$
\operatorname{PMI}(w,c)
=
\log
\frac{\#(w,c)|D|}
{\#(w)\#(c)}.
$$

:::example A word-context association from counts
Suppose a corpus contains $|D|=10{,}000$ word-context pairs, with

$$
\#(w)=100,
\qquad
\#(c)=200,
\qquad
\#(w,c)=10.
$$

Under independence, the expected co-occurrence count would be

$$
\frac{\#(w)\#(c)}{|D|}
=\frac{100\cdot200}{10{,}000}
=2.
$$

The observed pair occurs five times as often as that baseline, so

$$
\operatorname{PMI}(w,c)
=\log_2\frac{10}{2}
=\log_2 5
\approx2.322\ \text{bits}.
$$

PMI is therefore the log of the observed-to-expected co-occurrence ratio.
:::

Church and Hanks introduced PMI to natural-language processing in 1990 as an association measure for words. It becomes especially important because [[word2vec]] with [[negative-sampling|skip-gram negative sampling]] implicitly learns a low-rank transformation of this matrix. The exact optimum, practical noise correction, and explicit matrix variants are developed in [[negative-sampling#sgns-as-shifted-pmi|SGNS as shifted PMI]].

## Information gain

When $Y$ is an observation and $X$ is an unknown quantity, mutual information is often called **expected information gain**. Expanding the conditional entropy makes the expectation explicit:

$$
\begin{aligned}
I(X;Y)
&=H(X)-H(X\mid Y) \\
&=H(X)-\sum_y p(y)H(X\mid Y=y) \\
&=\sum_y p(y)\bigl[H(X)-H(X\mid Y=y)\bigr].
\end{aligned}
$$

Before observing $Y$, we do not know which posterior uncertainty $H(X\mid Y=y)$ will result. Mutual information averages the reduction over every possible observation $y$.

The same quantity is an expected change from prior to posterior:

$$
\begin{aligned}
\mathbb{E}_{Y}
\left[
D_{\mathrm{KL}}
\left(
 p(X\mid Y)\mathbin{\|}p(X)
\right)
\right]
&=\sum_{x,y}p(x,y)
\log\frac{p(x\mid y)}{p(x)} \\
&=\sum_{x,y}p(x,y)
\log\frac{p(x,y)}{p(x)p(y)} \\
&=I(X;Y).
\end{aligned}
$$

The second line uses $p(x\mid y)=p(x,y)/p(y)$. Once $Y=y$ is observed, the realized information gain is the particular divergence

$$
D_{\mathrm{KL}}
\left(
 p(X\mid y)\mathbin{\|}p(X)
\right).
$$

Mutual information is its expectation before the outcome is known.

:::example A perfect one-bit observation
Let the prior be $P(X=0)=P(X=1)=1/2$ and observe $Y=X$. If $Y=0$, the posterior is $(1,0)$, so

$$
D_{\mathrm{KL}}
\left((1,0)\mathbin{\|}(1/2,1/2)\right)
=\log_2 2
=1\ \text{bit}.
$$

The same calculation gives one bit when $Y=1$. Each outcome occurs with probability $1/2$, hence

$$
I(X;Y)
=\frac{1}{2}(1)+\frac{1}{2}(1)
=1\ \text{bit}.
$$
:::

For an additional observation $Z$, the **conditional mutual information** is

$$
I(X;Y\mid Z)
=H(X\mid Z)-H(X\mid Y,Z).
$$

It measures the extra information $Y$ supplies after $Z$ is already known. The chain rule follows by adding and subtracting $H(X\mid Z)$:

$$
\begin{aligned}
I(X;Y,Z)
&=H(X)-H(X\mid Y,Z) \\
&=\bigl[H(X)-H(X\mid Z)\bigr]
 +\bigl[H(X\mid Z)-H(X\mid Y,Z)\bigr] \\
&=I(X;Z)+I(X;Y\mid Z).
\end{aligned}
$$

This chain rule is the mathematical basis of sequential experimental design. The value of a new measurement is its information beyond measurements already selected.

## Gaussian information channel

Let the unknown latent quantity be

$$
f\sim\mathcal{N}(0,\sigma_f^2),
$$

and observe it with independent noise

$$
y=f+\epsilon,
\qquad
\epsilon\sim\mathcal{N}(0,\sigma_n^2).
$$

The marginal observation distribution is

$$
y\sim\mathcal{N}(0,\sigma_f^2+\sigma_n^2).
$$

The entropy of a scalar Gaussian with variance $\sigma^2$ is

$$
H(\mathcal{N}(\mu,\sigma^2))
=\frac{1}{2}\log(2\pi e\sigma^2).
$$

Conditioned on $f$, only the observation noise remains, so

$$
H(y\mid f)
=\frac{1}{2}\log(2\pi e\sigma_n^2).
$$

Therefore

$$
\begin{aligned}
I(f;y)
&=H(y)-H(y\mid f) \\
&=\frac{1}{2}
\log\left(
\frac{\sigma_f^2+\sigma_n^2}{\sigma_n^2}
\right) \\
&=\frac{1}{2}
\log\left(1+\frac{\sigma_f^2}{\sigma_n^2}\right).
\end{aligned}
$$

With base-2 logarithms the scale is concrete:

- If $\sigma_f^2/\sigma_n^2=0$, then $I(f;y)=0$. There is no varying signal to learn.
- If $\sigma_f^2/\sigma_n^2=1$, then $I(f;y)=\tfrac{1}{2}\log_2 2=0.5$ bits.
- If $\sigma_f^2/\sigma_n^2=3$, then $I(f;y)=\tfrac{1}{2}\log_2 4=1$ bit.

Information depends on signal-to-noise ratio. A large latent variance can make a measurement informative, while large observation noise limits what the measurement reveals. This is why simply querying the largest predictive variance can be misleading under heteroscedastic noise.

For a Gaussian vector $\mathbf{f}_S$ observed with independent noise covariance $\boldsymbol{\Sigma}_{\epsilon,S}$,

$$
I(\mathbf{f}_S;\mathbf{y}_S)
=\frac{1}{2}
\log\det
\left(
\mathbf{I}
+\boldsymbol{\Sigma}_{\epsilon,S}^{-1/2}
\mathbf{K}_S
\boldsymbol{\Sigma}_{\epsilon,S}^{-1/2}
\right).
$$

With homoscedastic noise $\boldsymbol{\Sigma}_{\epsilon,S}=\sigma_n^2\mathbf{I}$, this reduces to

$$
I(\mathbf{f}_S;\mathbf{y}_S)
=\frac{1}{2}\log\det
\left(\mathbf{I}+\sigma_n^{-2}\mathbf{K}_S\right).
$$

The determinant measures how much volume the observation set resolves jointly. To see the contribution by direction, let $\lambda_1,\ldots,\lambda_d$ be the eigenvalues of the noise-whitened covariance

$$
\boldsymbol{\Sigma}_{\epsilon,S}^{-1/2}
\mathbf{K}_S
\boldsymbol{\Sigma}_{\epsilon,S}^{-1/2}.
$$

Then

$$
I(\mathbf{f}_S;\mathbf{y}_S)
=\frac{1}{2}\sum_{i=1}^d\log(1+\lambda_i).
$$

Each independent signal direction contributes its own scalar signal-to-noise term. Highly correlated measurements mostly enlarge eigenvalues in directions already represented, while a precise measurement in a new direction adds another term. This is why redundant observations add less information than equally precise but complementary ones.

## Data processing

If $X\to Y\to Z$ forms a Markov chain, so $Z$ depends on $X$ only through $Y$, the **data-processing inequality** states

$$
I(X;Z)\le I(X;Y).
$$

The chain rule proves the inequality directly. The Markov condition makes $X$ and $Z$ conditionally independent given $Y$, so

$$
\begin{aligned}
I(X;Y,Z)
&=I(X;Y)+I(X;Z\mid Y) \\
&=I(X;Y).
\end{aligned}
$$

Expanding the same joint information in the other order gives

$$
I(X;Y,Z)
=I(X;Z)+I(X;Y\mid Z)
\ge I(X;Z),
$$

because conditional mutual information is nonnegative. Combining the two expressions yields $I(X;Y)\ge I(X;Z)$.

A downstream transformation cannot create information about $X$ that was absent from its input. It can only preserve information or discard some of it.

:::example Adding noise to a copied bit
Let $X$ be a fair bit and set $Y=X$, so

$$
I(X;Y)=1\ \text{bit}.
$$

Now flip $Y$ independently with probability $\varepsilon$ to obtain

$$
Z=Y\mathbin{\oplus}N,
\qquad
N\sim\operatorname{Bernoulli}(\varepsilon).
$$

The output $Z$ is still a fair bit, so $H(Z)=1$. Given $X$, the only uncertainty in $Z$ is whether the flip occurred. Therefore

$$
H(Z\mid X)
=h_2(\varepsilon)
=-\varepsilon\log_2\varepsilon
 -(1-\varepsilon)\log_2(1-\varepsilon),
$$

and

$$
I(X;Z)
=H(Z)-H(Z\mid X)
=1-h_2(\varepsilon)
\le1.
$$

For $\varepsilon=0.1$, $h_2(0.1)\approx0.469$, so $I(X;Z)\approx0.531$ bits. At $\varepsilon=0$ the channel preserves the full bit. At $\varepsilon=1/2$ the output is independent of the input and the information falls to zero.
:::

Equality in data processing is possible when the transformation from $Y$ to $Z$ preserves everything in $Y$ that is relevant to $X$.

## Why it matters for learning

Mutual information connects probability to data selection:

- [[active-learning]] selects labels or measurements expected to reduce model or target uncertainty.
- Bayesian experimental design selects interventions with high expected information gain.
- [[bayesian-optimization]] balances information with the value of the points being optimized.
- Representation learning can seek features that retain information about a target while discarding nuisance information.

The entropy-reduction, KL, Gaussian signal-to-noise, and set-information derivations come from the original active-learning note. This version writes out the symmetry, independence comparison, nonlinear-dependence example, posterior-change identity, chain rules, eigenvalue interpretation, and data-processing proof so active learning can link to a complete underlying probability concept.
