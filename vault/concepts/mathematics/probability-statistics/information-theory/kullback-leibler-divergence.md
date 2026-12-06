---
title: Kullback-Leibler divergence
type: concept
created: 2026-07-29
updated: 2026-07-29
tags: [probability, theory]
status: mature
sources: ["src:d77a89c7f0"]
---

# Kullback-Leibler divergence

The **Kullback-Leibler divergence** measures the expected extra log loss incurred when a distribution $q$ is used to describe data generated from a distribution $p$. For discrete distributions,

$$
D_{\mathrm{KL}}(p\mathbin{\|}q)
=\sum_x p(x)\log\frac{p(x)}{q(x)}.
$$

For densities,

$$
D_{\mathrm{KL}}(p\mathbin{\|}q)
=\int p(x)\log\frac{p(x)}{q(x)}\,dx.
$$

Throughout this page, $\log$ denotes the natural logarithm.

The expectation is taken under $p$:

$$
D_{\mathrm{KL}}(p\mathbin{\|}q)
=\mathbb{E}_{X\sim p}
\left[
\log p(X)-\log q(X)
\right].
$$

When the distributions are equal, every observed outcome is compared with itself:

$$
\begin{aligned}
D_{\mathrm{KL}}(p\mathbin{\|}p)
&=\mathbb{E}_{X\sim p}
\left[
\log\frac{p(X)}{p(X)}
\right] \\
&=\mathbb{E}_{X\sim p}[\log 1] \\
&=0.
\end{aligned}
$$

The converse also holds: KL divergence is zero only when $p=q$ almost everywhere. It can be infinite when the distributions differ, most directly when $p$ assigns positive probability to an outcome for which $q$ assigns zero probability. Equal distributions therefore give zero KL, never infinite KL.

This direction matters. In general,

$$
D_{\mathrm{KL}}(p\mathbin{\|}q)
\ne
D_{\mathrm{KL}}(q\mathbin{\|}p).
$$

:::example The same distributions in both directions
Let

$$
p=(0.9,0.1),
\qquad
q=(0.5,0.5).
$$

Then

$$
\begin{aligned}
D_{\mathrm{KL}}(p\mathbin{\|}q)
&=0.9\log\frac{0.9}{0.5}
 +0.1\log\frac{0.1}{0.5} \\
&\approx 0.368,
\end{aligned}
$$

whereas

$$
\begin{aligned}
D_{\mathrm{KL}}(q\mathbin{\|}p)
&=0.5\log\frac{0.5}{0.9}
 +0.5\log\frac{0.5}{0.1} \\
&\approx 0.511.
\end{aligned}
$$

Reversing the arguments changes two things at once. The log ratio is inverted and the weights outside the logarithm change from $p(x)$ to $q(x)$. The second divergence therefore is not the negative of the first.

The same numbers give a triangle-inequality counterexample. Let $r=(0.1,0.9)$. Then

$$
D_{\mathrm{KL}}(p\mathbin{\|}r)
=0.8\log 9
\approx1.758,
$$

but

$$
D_{\mathrm{KL}}(p\mathbin{\|}q)
+D_{\mathrm{KL}}(q\mathbin{\|}r)
\approx0.368+0.511
=0.879.
$$

Thus $D_{\mathrm{KL}}(p\mathbin{\|}r)$ is larger than the proposed two-leg path, which violates the triangle inequality.
:::

KL divergence is therefore not a metric. It is asymmetric and does not obey the triangle inequality.

## From surprisal to cross-entropy

The **surprisal** of an outcome under $q$ is

$$
-\log q(x).
$$

A rare outcome carries more surprisal than a common one. Averaging surprisal under the true distribution gives [[entropy]]:

$$
H(p)
=\mathbb{E}_{p}[-\log p(X)].
$$

Scoring $p$'s outcomes under another distribution $q$ gives the **cross-entropy**

$$
H(p,q)
=\mathbb{E}_{p}[-\log q(X)].
$$

Subtracting entropy from cross-entropy yields

$$
\begin{aligned}
H(p,q)-H(p)
&=\mathbb{E}_{p}[-\log q(X)+\log p(X)] \\
&=D_{\mathrm{KL}}(p\mathbin{\|}q).
\end{aligned}
$$

Hence

$$
H(p,q)
=H(p)+D_{\mathrm{KL}}(p\mathbin{\|}q).
$$

If $p$ is fixed, minimizing cross-entropy over $q$ is equivalent to minimizing forward KL. This is the population form of maximum-likelihood training.

## Nonnegativity

KL divergence is always nonnegative when it is defined:

$$
D_{\mathrm{KL}}(p\mathbin{\|}q)\ge0.
$$

One proof uses the inequality $\log u\le u-1$. Since $-\log u\ge1-u$, set $u=q(x)/p(x)$. When the divergence is finite,

$$
\begin{aligned}
D_{\mathrm{KL}}(p\mathbin{\|}q)
&=\mathbb{E}_{p}
\left[-\log\frac{q(X)}{p(X)}\right] \\
&\ge \mathbb{E}_{p}
\left[1-\frac{q(X)}{p(X)}\right] \\
&=1-\int_{\{x:p(x)>0\}}q(x)\,dx \\
&\ge0.
\end{aligned}
$$

The last inequality follows because $q$ can place at most total mass one on the support of $p$. In the discrete case,

$$
\mathbb{E}_{p}\left[\frac{q(X)}{p(X)}\right]
=\sum_{x:p(x)>0}p(x)\frac{q(x)}{p(x)}
=\sum_{x:p(x)>0}q(x)
\le1.
$$

Equality in $-\log u\ge1-u$ requires $u=1$. Consequently, equality in KL requires $q(x)=p(x)$ wherever $p(x)>0$. Since both distributions normalize to one, this leaves no mass elsewhere, so $p=q$ almost everywhere.
The support condition is important. If $p(x)>0$ somewhere that $q(x)=0$, then

$$
D_{\mathrm{KL}}(p\mathbin{\|}q)=\infty.
$$

In measure-theoretic language, finite forward KL requires $p$ to be absolutely continuous with respect to $q$.

:::example Support mismatch is directional
Let $p=(1,0)$ and $q=(1/2,1/2)$. Using the convention $0\log(0/a)=0$ for $a>0$,

$$
D_{\mathrm{KL}}(p\mathbin{\|}q)
=1\log\frac{1}{1/2}
+0\log\frac{0}{1/2}
\approx0.693.
$$

In the other direction,

$$
D_{\mathrm{KL}}(q\mathbin{\|}p)
=\frac{1}{2}\log\frac{1/2}{1}
+\frac{1}{2}\log\frac{1/2}{0}
=\infty.
$$

The second outcome is impossible under $p$ but receives positive mass under $q$. That creates the infinite reverse-KL term. The same two distributions therefore have finite divergence in one direction and infinite divergence in the other.
:::

## Forward and reverse directions

Suppose a simple approximation $q$ must represent a complicated target $p$. The two objectives contain the same log ratio in opposite directions, but they average it over different distributions:

$$
D_{\mathrm{KL}}(p\mathbin{\|}q)
=\sum_{x:p(x)>0}p(x)\log\frac{p(x)}{q(x)},
$$

$$
D_{\mathrm{KL}}(q\mathbin{\|}p)
=\sum_{x:q(x)>0}q(x)\log\frac{q(x)}{p(x)}.
$$

Read the weight outside each logarithm first:

- If $p(x)$ is substantial but $q(x)$ is tiny, the forward term $p(x)\log(p(x)/q(x))$ is large. Missing target mass is expensive.
- If $q(x)$ is tiny at that same point, its reverse term $q(x)\log(q(x)/p(x))$ contributes little. Reverse KL can ignore a target region that the approximation does not visit.
- If $q(x)$ is substantial where $p(x)$ is tiny, the reverse term is large. Placing approximation mass in a target valley is expensive.
- If $p(x)$ is tiny in that valley, the corresponding forward term receives little weight. Forward KL can tolerate some approximation mass there if doing so helps cover the target elsewhere.

:::example Two modes and a low-probability valley
Represent the sample space by three regions: a left mode, the valley between modes, and a right mode. Let

$$
p=(0.499,0.002,0.499).
$$

Compare a broad approximation and a left-mode approximation:

| distribution | left mode | valley | right mode |
| --- | ---: | ---: | ---: |
| $p$ | $0.499$ | $0.002$ | $0.499$ |
| $q_{\mathrm{cover}}$ | $1/3$ | $1/3$ | $1/3$ |
| $q_{\mathrm{mode}}$ | $0.998$ | $0.001$ | $0.001$ |

For forward KL,

$$
\begin{aligned}
D_{\mathrm{KL}}(p\mathbin{\|}q_{\mathrm{cover}})
&=2(0.499)\log\frac{0.499}{1/3}
 +0.002\log\frac{0.002}{1/3} \\
&\approx 0.392, \\
D_{\mathrm{KL}}(p\mathbin{\|}q_{\mathrm{mode}})
&=0.499\log\frac{0.499}{0.998}
 +0.002\log\frac{0.002}{0.001}
 +0.499\log\frac{0.499}{0.001} \\
&\approx 2.756.
\end{aligned}
$$

The last term is enormous because $q_{\mathrm{mode}}$ almost misses the right mode, where $p$ places probability $0.499$. Forward KL therefore prefers the broad candidate.

For reverse KL,

$$
\begin{aligned}
D_{\mathrm{KL}}(q_{\mathrm{cover}}\mathbin{\|}p)
&=\frac{2}{3}\log\frac{1/3}{0.499}
 +\frac{1}{3}\log\frac{1/3}{0.002} \\
&\approx 1.436, \\
D_{\mathrm{KL}}(q_{\mathrm{mode}}\mathbin{\|}p)
&=0.998\log\frac{0.998}{0.499}
 +0.001\log\frac{0.001}{0.002}
 +0.001\log\frac{0.001}{0.499} \\
&\approx 0.685.
\end{aligned}
$$

Now the broad candidate pays heavily for placing one third of its mass in a valley whose target probability is only $0.002$. The ignored right mode barely affects $q_{\mathrm{mode}}\mathbin{\|}p$ because its term is weighted by $q_{\mathrm{mode}}(\text{right})=0.001$. Reverse KL therefore prefers the left-mode candidate.

Individual summands in either KL sum can be negative when the numerator is smaller than the denominator. Nonnegativity applies to the complete weighted sum, not to every outcome separately.
:::

![Forward and reverse KL can prefer different approximations to the same multimodal target.](../../../../assets/kullback-leibler-divergence/forward-reverse-kl.jpg)

This motivates the common descriptions **mode covering** for forward KL and **mode seeking** for reverse KL. They are useful geometric heuristics, not universal theorems. The outcome depends on the target, approximation family, parameterization, and optimization.

## Gaussian KL divergence

For univariate Gaussians

$$
p=\mathcal{N}(\mu_p,\sigma_p^2),
\qquad
q=\mathcal{N}(\mu_q,\sigma_q^2),
$$

one obtains

$$
D_{\mathrm{KL}}(p\mathbin{\|}q)
=
\log\frac{\sigma_q}{\sigma_p}
+
\frac{\sigma_p^2+(\mu_p-\mu_q)^2}{2\sigma_q^2}
-
\frac{1}{2}.
$$

Swapping the arguments changes which variance appears in the denominator:

$$
D_{\mathrm{KL}}(q\mathbin{\|}p)
=
\log\frac{\sigma_p}{\sigma_q}
+
\frac{\sigma_q^2+(\mu_q-\mu_p)^2}{2\sigma_p^2}
-
\frac{1}{2}.
$$

:::example Equal means, different variances
Let $p=\mathcal{N}(0,1)$ and $q=\mathcal{N}(0,4)$.

$$
D_{\mathrm{KL}}(p\mathbin{\|}q)
=\log 2+\frac{1}{8}-\frac{1}{2}
\approx 0.318,
$$

while

$$
D_{\mathrm{KL}}(q\mathbin{\|}p)
=\log\frac{1}{2}+\frac{4}{2}-\frac{1}{2}
\approx 0.807.
$$

The broad $q$ is a less costly model for data drawn from narrow $p$ than the narrow $p$ is for data drawn from broad $q$. In the reverse direction, samples in $q$'s tails are evaluated under a distribution that assigns them much less density.
:::

For $d$-dimensional Gaussians

$$
p=\mathcal{N}(\boldsymbol{\mu}_p,\boldsymbol{\Sigma}_p),
\qquad
q=\mathcal{N}(\boldsymbol{\mu}_q,\boldsymbol{\Sigma}_q),
$$

$$
\begin{aligned}
D_{\mathrm{KL}}(p\mathbin{\|}q)
=\frac{1}{2}\Bigl[&
\operatorname{tr}(\boldsymbol{\Sigma}_q^{-1}\boldsymbol{\Sigma}_p)
+(\boldsymbol{\mu}_q-\boldsymbol{\mu}_p)^{\top}
\boldsymbol{\Sigma}_q^{-1}
(\boldsymbol{\mu}_q-\boldsymbol{\mu}_p) \\
&-d
+\log\frac{|\boldsymbol{\Sigma}_q|}{|\boldsymbol{\Sigma}_p|}
\Bigr].
\end{aligned}
$$

The trace compares covariance shape, the quadratic term compares means in $q$'s precision geometry, and the log-determinant compares volume.

## KL divergence in Bayesian inference

KL divergence appears in Bayesian learning in several distinct roles.

### Information gain

The expected change from prior to posterior is [[mutual-information|mutual information]]:

$$
I(\Theta;Y)
=
\mathbb{E}_{Y}
\left[
D_{\mathrm{KL}}
\left(
 p(\Theta\mid Y)\mathbin{\|}p(\Theta)
\right)
\right].
$$

This is the basis of information-based [[active-learning]].

### Variational inference

When the posterior $p(\boldsymbol{\theta}\mid\mathcal{D})$ is intractable, [[variational-inference]] chooses a tractable $q(\boldsymbol{\theta})$ by minimizing

$$
D_{\mathrm{KL}}
\left(
q(\boldsymbol{\theta})
\mathbin{\|}
p(\boldsymbol{\theta}\mid\mathcal{D})
\right).
$$

Bayes' rule makes the algebra explicit:

$$
p(\boldsymbol{\theta}\mid\mathcal{D})
=\frac{p(\mathcal{D},\boldsymbol{\theta})}{p(\mathcal{D})}.
$$

Substituting this into reverse KL gives

$$
\begin{aligned}
D_{\mathrm{KL}}
\left(q(\boldsymbol{\theta})
\mathbin{\|}
p(\boldsymbol{\theta}\mid\mathcal{D})\right)
&=\mathbb{E}_q
\left[
\log q(\boldsymbol{\theta})
-\log p(\mathcal{D},\boldsymbol{\theta})
+\log p(\mathcal{D})
\right] \\
&=\log p(\mathcal{D})
-\left(
\mathbb{E}_q[\log p(\mathcal{D},\boldsymbol{\theta})]
-\mathbb{E}_q[\log q(\boldsymbol{\theta})]
\right) \\
&=\log p(\mathcal{D})-\operatorname{ELBO}(q).
\end{aligned}
$$

The log evidence $\log p(\mathcal{D})$ does not depend on $q$. Minimizing reverse KL is therefore exactly equivalent to maximizing the [[variational-inference#the-variational-objective|evidence lower bound]]. The intractable evidence remains in the equality but disappears from the optimization over $q$.

### Regularization toward a prior

Variational objectives often contain

$$
D_{\mathrm{KL}}
\left(
q(\boldsymbol{\theta})\mathbin{\|}p(\boldsymbol{\theta})
\right).
$$

This term penalizes posterior approximations that move far from the prior unless the expected data fit justifies the movement.

## Related divergences

Other discrepancies alter the tradeoff:

- The Jensen-Shannon divergence symmetrizes and smooths KL through a mixture distribution.
- Rényi and $\alpha$-divergences form families whose direction and order can interpolate between different mass-covering behavior.
- Total variation controls differences in event probabilities directly.
- Wasserstein distance incorporates the geometry of the sample space, unlike KL.

No divergence is universally best. The appropriate choice depends on what discrepancies matter and which expectations can be estimated.

The surprise, entropy, cross-entropy, nonnegativity, and directionality arguments follow the original variational-inference note. This version makes the asymmetry, support mismatch, forward-versus-reverse weighting, Gaussian direction, and ELBO identity explicit with worked substitutions while retaining mode covering versus seeking as a qualified approximation heuristic.
