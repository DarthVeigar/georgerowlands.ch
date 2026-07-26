---
title: Central Limit Theorem
type: concept
created: 2026-07-03
updated: 2026-07-26
tags: [math, probability, theory]
status: draft
sources: ["src:bec9bf0412", "src:6dd3bfcfcd"]
---

# Central limit theorem

The [[law-of-large-numbers]] says the sample mean $\bar S_n$ closes in on the true mean $\mu$. The **central limit theorem** (CLT) answers the next question: *how* does it fluctuate on the way? Its remarkable answer is that the fluctuations are **normal**, whatever distribution the data came from. This is why the [[normal-distribution|normal distribution]] appears everywhere: any quantity built as a sum of many small independent effects is approximately Gaussian.

## The fluctuations shrink like 1/√n

Start with the transparent case where the $X_i$ are already normal with mean $\mu$ and variance $\sigma^2$. Since sums of independent normals are normal (see [[normal-distribution]]), the sample mean is exactly

$$
\bar S_n \sim \mathcal{N}\!\left(\mu,\ \frac{\sigma^2}{n}\right)
$$

Its standard deviation is $\sigma/\sqrt{n}$, so the typical distance from $\mu$ shrinks like $1/\sqrt{n}$: at $\sigma = 1$, going from $n = 100$ to $n = 10000$ tightens the spread from $0.1$ to $0.01$. The average not only converges, it converges at a knowable rate.

## Standardizing to a fixed limit

The spread of $\bar S_n$ collapses to zero, so to see a **non-degenerate limit** we have to zoom in, rescaling the fluctuations to keep them a fixed size. Since they are of order $\sigma/\sqrt{n}$, we divide by exactly that, which is the same as **centering the sum and dividing by its standard deviation** $\sigma\sqrt{n}$:

$$
Z_n = \frac{\bar S_n - \mu}{\sigma/\sqrt{n}} = \frac{S_n - n\mu}{\sigma\sqrt{n}}, \qquad S_n = \sum_{i=1}^n X_i
$$

By construction $Z_n$ has mean $0$ and variance $1$ for every $n$, which is the point of the rescaling: it holds the distribution still (neither collapsing to a spike nor spreading to nothing) so a limiting shape can emerge.

## The theorem

For **any** i.i.d. sequence with finite mean $\mu$ and finite variance $\sigma^2$, the standardized sum converges **in distribution** (see [[convergence-of-random-variables]]) to the standard normal:

$$
Z_n = \frac{S_n - n\mu}{\sigma\sqrt{n}} \;\xrightarrow{d}\; Z \sim \mathcal{N}(0, 1), \qquad \mathbb{P}(Z_n \leq x) \to \Phi(x)
$$

The original distribution of the $X_i$ is washed out entirely, leaving only its mean and variance. Equivalently, for large $n$ the sum is approximately $S_n \approx \mathcal{N}(n\mu, n\sigma^2)$ and the mean is $\bar S_n \approx \mathcal{N}(\mu, \sigma^2/n)$.

That is easy to state and hard to believe, so it is worth seeing. Sample from a sharply skewed density with a long right tail, add up enough draws, and the histogram of the sum comes out symmetric and bell shaped:

![Two histograms side by side. Left: samples of a single skew normal variable, a spike near zero with a long right tail out to 70. Right: the sum of many such samples, a symmetric bell centred near 52.|720](../../../../assets/central-limit-theorem/skew-normal-sum.png)

:::example A 95% range for a sum
Since $\mathbb{P}(Z \in [-2, 2]) \approx 0.954$ for a standard normal, the CLT says that for large $n$ the sum lands within two standard deviations of $n\mu$ about $95\%$ of the time:

$$
\mathbb{P}\big(n\mu - 2\sigma\sqrt{n} \leq S_n \leq n\mu + 2\sigma\sqrt{n}\big) \approx 0.954
$$

a ready-made confidence range of width $4\sigma\sqrt{n}$ around $n\mu$, no matter what the underlying $X_i$ look like.
:::

## The de Moivre-Laplace theorem

The historical first case of the CLT is the [[binomial-distribution|binomial]], where the $X_i$ are $n$ [[bernoulli-distribution|Bernoulli]]$(p)$ trials and the sum $S_n$ counts the successes. Abraham de Moivre proved the fair-coin case in 1733 and folded it into the 1738 edition of *The Doctrine of Chances*, roughly two centuries before the general statement above. Laplace later extended it to any $p$, which is why both names are attached.

Write $q := 1 - p$ for the failure probability, so the count has mean $np$ and variance $npq$. The claim is that it is asymptotically normal with exactly those parameters,

$$
\overbrace{X_1 + X_2 + \cdots + X_n}^{S_n} \;\simeq\; \mathcal{N}(np,\ npq)
$$

where $\simeq$ denotes asymptotic equivalence as $n \to \infty$. This is also the most persuasive case to look at, because the convergence is visible almost immediately. Plot the binomial PMF for growing $n$ and the bars fill in the bell curve by $n = 30$:

![Three binomial PMFs at p = 0.5 and n = 4, 30, 500, drawn as blue bars, each with the density of the normal distribution of mean np and variance npq overlaid as a red curve. Even at n = 4 the five bars track the curve, and by n = 500 the bars are indistinguishable from it.|720](../../../../assets/central-limit-theorem/binomial-to-normal.png)

Convincing as it is, the picture is not an explanation. It does not say why the limiting curve is a Gaussian rather than some other bell shape, or where the $1/\sqrt{2\pi npq}$ out front comes from. De Moivre's argument does both.

### Deriving the limit

The proof is a chain of approximations, each one aimed at getting $n$ into a denominator, where growing it makes a term vanish (the version below follows [Gundersen](https://gregorygundersen.com/blog/2025/03/08/de-moivre-laplace/)). Start from the binomial PMF and replace its factorials using [[stirlings-approximation|Stirling's approximation]],

$$
n! \simeq \sqrt{2\pi n}\left(\frac{n}{e}\right)^n
$$

Applying it to all three factorials in the [[binomial-coefficient|binomial coefficient]] gives a square root times a ratio of powers, once the powers of $e$ cancel against each other ($e^{-n+k+(n-k)} = 1$):

$$
\binom{n}{k} \simeq \sqrt{\frac{2\pi n}{(2\pi k)\,(2\pi (n-k))}}\left(\frac{n}{e}\right)^{n}\left(\frac{k}{e}\right)^{-k}\left(\frac{n-k}{e}\right)^{k-n} = \sqrt{\frac{n}{2\pi k (n-k)}}\left(\frac{n^n}{k^k (n-k)^{n-k}}\right)
$$

Multiplying by the raw probabilities $p^k q^{n-k}$ and gathering the terms raised to $k$ and to $n - k$ gives the whole PMF as a prefactor times a product of two powers:

$$
\binom{n}{k}p^k q^{n-k} \simeq \underbrace{\sqrt{\frac{n}{2\pi k (n-k)}}}_{\text{prefactor}} \underbrace{\left(\frac{np}{k}\right)^{k}\left(\frac{nq}{n-k}\right)^{n-k}}_{\text{probability term}}
$$

These two factors become the two halves of the normal density, the normalizing constant and the exponential kernel, and each is handled separately.

:::proof The prefactor is the Gaussian normalizing constant
Pull a factor of $n$ out of each of $k$ and $n - k$, so the square root sees only the **success fraction** $k/n$:

$$
\sqrt{\frac{n}{2\pi k (n-k)}} = \sqrt{\frac{n}{2\pi \cdot n\frac{k}{n} \cdot n\left(1 - \frac{k}{n}\right)}} = \sqrt{\frac{1}{2\pi n \frac{k}{n}\left(1 - \frac{k}{n}\right)}}
$$

The [[law-of-large-numbers|law of large numbers]] puts almost all of the binomial's mass where the success fraction is close to $p$, so over the range of $k$ that matters $k/n \to p$ and $1 - k/n \to q$, leaving

$$
\sqrt{\frac{n}{2\pi k (n-k)}} \simeq \frac{1}{\sqrt{2\pi n p q}}
$$

which is $1/\sqrt{2\pi\sigma^2}$ at the binomial variance $\sigma^2 = npq$.
:::

For the probability term, the standard move is to write it as the exponential of its own logarithm, which turns the product of powers into a sum of logs:

$$
\left(\frac{np}{k}\right)^{k}\left(\frac{nq}{n-k}\right)^{n-k} = \exp\left\{-k\log\left(\frac{k}{np}\right) + (k-n)\log\left(\frac{n-k}{nq}\right)\right\}
$$

Now express the count $k$ through its **z-score**, which is the [$Z_n$ from before](#standardizing-to-a-fixed-limit) evaluated at $S_n = k$:

$$
z := \frac{k - \mathbb{E}[S_n]}{\sqrt{\mathrm{Var}(S_n)}} = \frac{k - np}{\sqrt{npq}}, \qquad k = np + z\sqrt{npq}
$$

Substituting $k = np + z\sqrt{npq}$ is what puts $n$ where it is wanted. Both fractions inside the logs collapse to $1$ plus or minus a term carrying $\sqrt{n}$ in its denominator, since $\sqrt{npq}/(np) = \sqrt{q/np}$ and $\sqrt{npq}/(nq) = \sqrt{p/nq}$:

$$
\exp\left\{-k\log\left(1 + z\sqrt{\frac{q}{np}}\right) + (k-n)\log\left(1 - z\sqrt{\frac{p}{nq}}\right)\right\}
$$

Both logs are now of the form $\log(1 + x)$ with a small $x$, which is exactly what a series expansion wants.

:::proof The exponent collapses to the Gaussian kernel
Expand each log with the Maclaurin series $\log(1+x) = x - \tfrac{x^2}{2} + \tfrac{x^3}{3} - \dots$, taking $x = z\sqrt{q/np}$ in the first and $x = -z\sqrt{p/nq}$ in the second. For the first log, multiply the series by $-k = -(np + z\sqrt{npq})$:

$$
-k\log\left(1 + z\sqrt{\frac{q}{np}}\right) = -\left(np + z\sqrt{npq}\right)\left[z\left(\frac{q}{np}\right)^{1/2} - \frac{1}{2}z^2\frac{q}{np} + \frac{1}{3}z^3\left(\frac{q}{np}\right)^{3/2} - \dots\right]
$$

Multiplying out, each term picks up a factor of $n$ or $\sqrt{n}$ against the $n$ already in its denominator, and survives only if that leaves nothing downstairs. Below, the first bracket is the series times $-np$ and the second is the series times $-z\sqrt{npq}$. Between them exactly three terms survive, and everything else still carries an $n$ in its denominator and dies as $n \to \infty$:

$$
\left[-z\sqrt{npq} + \frac{1}{2}z^2 q - \frac{1}{3}z^3\frac{q^{3/2}}{\sqrt{np}} + \dots\right] + \left[-z^2 q + \frac{1}{2}z^3\frac{q^{3/2}}{\sqrt{np}} - \dots\right] \simeq -z\sqrt{npq} - \frac{1}{2}z^2 q
$$

The same expansion on the second log, with $k - n = -nq + z\sqrt{npq}$, gives the mirror image:

$$
(k-n)\log\left(1 - z\sqrt{\frac{p}{nq}}\right) \simeq z\sqrt{npq} - \frac{1}{2}z^2 p
$$

Adding the two, the $\pm z\sqrt{npq}$ terms cancel. They are the only ones that grow with $n$, so their cancellation is what leaves a finite limit at all, and the two remaining halves recombine through $p + q = 1$:

$$
\exp\left\{-z\sqrt{npq} - \frac{1}{2}z^2 q + z\sqrt{npq} - \frac{1}{2}z^2 p\right\} = \exp\left\{-\frac{1}{2}z^2 (p+q)\right\} = \exp\left\{-\frac{1}{2}z^2\right\}
$$
:::

The surviving exponential is the standard normal kernel. Putting it back together with the prefactor and unfolding $z$,

$$
\binom{n}{k}p^k q^{n-k} \;\simeq\; \frac{1}{\sqrt{2\pi npq}}\exp\left\{-\frac{1}{2}\left(\frac{k - np}{\sqrt{npq}}\right)^2\right\}
$$

The right side is the [[normal-distribution|normal density]] with mean $np$ and variance $npq$, evaluated at $k$. The binomial's own mean and variance are the only things that appear, which is the CLT's forgetting in miniature.

:::note This is a stronger statement than the CLT above
The general theorem is about the CDF: $\mathbb{P}(Z_n \le x) \to \Phi(x)$. What the derivation above gives is pointwise agreement of the **PMF with the density**, a **local limit theorem**. Two caveats come with it. The $k/n \simeq p$ step holds only where $k$ stays within a few standard deviations of $np$, so the approximation is a statement about the central region and not about the far tails, where the relative error is uncontrolled. And a PMF is being compared to a density, so the two agree only after the discrete mass at $k$ is read as the density on a unit-width interval around $k$. That reading is exactly what the continuity correction below makes precise.
:::

### Using the approximation

In practice the approximation $\mathrm{Bin}(n, p) \approx \mathcal{N}(np,\ npq)$ is good once $n > \tfrac{9}{pq}$. Because a discrete count is being fit by a continuous curve, accuracy improves with a **continuity correction** that widens the interval by half a unit at each end, so that every integer in $[a, b]$ contributes its full unit of density:

$$
\mathbb{P}(a \leq S_n \leq b) \approx \Phi\!\left(\frac{b + \tfrac12 - np}{\sqrt{npq}}\right) - \Phi\!\left(\frac{a - \tfrac12 - np}{\sqrt{npq}}\right)
$$

:::example Sixes in 1000 rolls
Roll a fair die 1000 times. How likely are between 150 and 200 sixes? Here $S_n \sim \mathrm{Bin}(1000, \tfrac16)$ with $np \approx 166.7$ and $npq \approx 138.9$, so $\sqrt{npq} \approx 11.79$. With the continuity correction,

$$
\mathbb{P}(150 \leq S_n \leq 200) \approx \Phi\!\left(\frac{200.5 - 166.7}{11.79}\right) - \Phi\!\left(\frac{149.5 - 166.7}{11.79}\right) = \Phi(2.87) - \Phi(-1.46) \approx 0.925
$$

matching the exact binomial value of $0.9265$ to three decimals.
:::
