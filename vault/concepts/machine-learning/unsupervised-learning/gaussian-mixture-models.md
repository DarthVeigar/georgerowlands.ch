---
title: Gaussian Mixture Models
type: concept
created: 2026-12-12
updated: 2026-12-13
tags: [generative, probability, training]
status: draft
sources: ["src:f8de44d159", "src:e0f71f0222", "src:daf8e63832"]
---

# Gaussian Mixture Models

A **Gaussian mixture model** (GMM) describes data that falls into a few clusters by giving each cluster its own Gaussian, and mixing them. It is the simplest **latent variable model** with a real job to do: behind every observation $\mathbf{x}_i \in \mathbb{R}^D$ sits an unobserved label $z_i \in \{1, \dots, K\}$ saying which cluster produced it. The density of one observation sums over that hidden choice:

$$
p_\theta(\mathbf{x}) = \sum_{k=1}^{K} \pi_k\, \mathcal{N}(\mathbf{x};\ \boldsymbol{\mu}_k, \boldsymbol{\Sigma}_k), \qquad \pi_k \geq 0, \quad \sum_{k=1}^{K}\pi_k = 1
$$

The parameters $\theta = \{\pi_k, \boldsymbol{\mu}_k, \boldsymbol{\Sigma}_k\}_{k=1}^{K}$ have one meaning each:

- the **mean** $\boldsymbol{\mu}_k$ is the centre of cluster $k$,
- the **covariance** $\boldsymbol{\Sigma}_k$ is its spread and orientation, the ellipse a [[multivariate-gaussian|multivariate Gaussian]] draws,
- the **mixing weight** $\pi_k$ is the chance of choosing cluster $k$ at all.

The latent variable here is discrete and the model is shallow, which is what makes everything below computable in closed form. The [[variational-autoencoders|variational autoencoder]] keeps the same latent-variable idea with a continuous $\mathbf{z}$ and a neural network in place of the Gaussians, and loses exactly that closed form.

## Generating a sample

A GMM is a **generative model**: it says how data would be produced, in two steps.

1. Sample a component identity from the mixing weights, $z \sim \mathrm{Categorical}(\pi_1, \dots, \pi_K)$.
2. Sample an observation from that component, $\mathbf{x} \mid z = k \sim \mathcal{N}(\boldsymbol{\mu}_k, \boldsymbol{\Sigma}_k)$.

Repeating the two steps produces data distributed according to the mixture density. Summing the joint $p(z = k)\,p(\mathbf{x} \mid z = k) = \pi_k \mathcal{N}(\mathbf{x}; \boldsymbol{\mu}_k, \boldsymbol{\Sigma}_k)$ over $k$ is exactly how the density above arises. Drawing the parent first and the child given the parent is called **ancestral sampling**, and every model in the generative family works this way: a [[generative-adversarial-networks|GAN]] or a VAE samples a latent from its prior and then decodes it.

## Inferring the component

The reverse question is **inference**: given a point $\mathbf{x}_i$, which Gaussian is likely to have generated it? Bayes' rule answers it with the prior $p(z_i = k) = \pi_k$ and the likelihood $p(\mathbf{x}_i \mid z_i = k) = \mathcal{N}(\mathbf{x}_i; \boldsymbol{\mu}_k, \boldsymbol{\Sigma}_k)$:

$$
\gamma_{ik} = p(z_i = k \mid \mathbf{x}_i) = \frac{\pi_k\,\mathcal{N}(\mathbf{x}_i;\ \boldsymbol{\mu}_k, \boldsymbol{\Sigma}_k)}{\sum_{j=1}^{K} \pi_j\,\mathcal{N}(\mathbf{x}_i;\ \boldsymbol{\mu}_j, \boldsymbol{\Sigma}_j)}
$$

The denominator is the probability of the data point under the current model, $p_\theta(\mathbf{x}_i)$, obtained by summing over all components. The posterior $\gamma_{ik}$ is called the **responsibility** of component $k$ for point $i$. It is a soft assignment: a point between two clusters gets a share of each, and the posterior expresses that uncertainty instead of forcing a choice.

:::example One point, three components
Take a fitted three-component mixture and a point $\mathbf{x}_i \approx (-0.119, 0.070)$ lying between the left and top clusters. The posterior is proportional to prior times likelihood:

| Component | Prior $\pi_k$ | Likelihood $\mathcal{N}(\mathbf{x}_i; \boldsymbol{\mu}_k, \boldsymbol{\Sigma}_k)$ | Prior $\times$ likelihood | Posterior $\gamma_{ik}$ |
| --- | --- | --- | --- | --- |
| 1 | $0.395$ | $0.00905$ | $0.003575$ | $57.2\%$ |
| 2 | $0.374$ | $0.00714$ | $0.002670$ | $42.8\%$ |
| 3 | $0.232$ | $0.00000204$ | $0.000000473$ | $0.008\%$ |

The products sum to $p_\theta(\mathbf{x}_i) \approx 0.006246$, and dividing each product by it gives the last column. The point could plausibly have come from either of the first two clusters. The third is far away, so its likelihood is tiny and its moderate prior cannot rescue it.
:::

The denominator $p_\theta(\mathbf{x}_i)$ is useful on its own. It is small for a point that no component explains well, one far from every cluster, so a fitted mixture doubles as an **anomaly detector**: flag the points whose density falls below a threshold. A clustering such as [[k-means]] assigns every point to some cluster, however far away, and gives no such number.

## Learning by maximum likelihood

Fitting the model means choosing $\theta$ to make the observations $\mathbf{x}_1, \dots, \mathbf{x}_N$ probable, by [[maximum-likelihood-estimation|maximum likelihood]]. This is the standard objective for any generative model: maximizing the average log-likelihood of samples from the data distribution is the same as minimizing the forward [[kullback-leibler-divergence|KL divergence]] $D_{\mathrm{KL}}(p_{\mathrm{data}} \| p_\theta)$, because the two differ only by the entropy of $p_{\mathrm{data}}$, which does not depend on $\theta$. The log-likelihood of the mixture is

$$
\ell(\theta) = \sum_{i=1}^{N} \log p_\theta(\mathbf{x}_i) = \sum_{i=1}^{N} \log \sum_{k=1}^{K} \pi_k\,\mathcal{N}(\mathbf{x}_i;\ \boldsymbol{\mu}_k, \boldsymbol{\Sigma}_k)
$$

If the labels $z_i$ were observed, this would be easy. Each point would belong to one Gaussian, the log of a single Gaussian is a quadratic, and each component's parameters would be the mean and covariance of its own points, with $\pi_k$ the fraction of points it owns. The labels are unknown, though, so the sum over components sits **inside** the logarithm. It couples all the component parameters together, and setting the gradient to zero gives no joint closed-form solution.

## Expectation maximization

**Expectation maximization** (EM) breaks the coupling by alternating the two easy problems: guess the labels softly with the current parameters, then fit the parameters as if those soft labels were observed.

![EM as a loop, drawn like the K-means loop. After the parameters θ are initialized, the E-step computes the responsibilities γ and hands them to the M-step, which refits every weight, mean and covariance weighted by them and hands the parameters back, until the log-likelihood stops rising.|720](../../../assets/gaussian-mixture-models/em-loop.webp)

- **E-step:** compute the responsibilities $\gamma_{ik}$ with the current parameters, using the formula above.
- **M-step:** hold the responsibilities fixed and update every component as a weighted version of the labelled case:

$$
N_k = \sum_{i=1}^{N} \gamma_{ik}, \qquad
\pi_k = \frac{N_k}{N}, \qquad
\boldsymbol{\mu}_k = \frac{1}{N_k}\sum_{i=1}^{N} \gamma_{ik}\,\mathbf{x}_i, \qquad
\boldsymbol{\Sigma}_k = \frac{1}{N_k}\sum_{i=1}^{N} \gamma_{ik}\,(\mathbf{x}_i - \boldsymbol{\mu}_k)(\mathbf{x}_i - \boldsymbol{\mu}_k)^\top
$$

Here $N_k$ is the effective number of points component $k$ owns. Each point contributes to every component in proportion to its responsibility, so the updates are a weighted count, a weighted mean and a weighted covariance.

![EM fitting three Gaussians to 300 points. The initial guess has equal weights and wide, overlapping circles, so every point is shared between components. After three updates the components have found the clusters and stretched along them, and at convergence each ellipse sits on one cluster. The log-likelihood rises at every update.|700](../../../assets/gaussian-mixture-models/em-iterations.png)

### Why EM works

EM is not a heuristic. It maximizes a lower bound on $\ell(\theta)$ that it keeps tight, the same **evidence lower bound** that [[variational-inference]] uses. For any distribution $r_{i1}, \dots, r_{iK}$ over the components of point $i$, multiply and divide inside the logarithm and apply Jensen's inequality, since $\log$ is concave:

$$
\log p_\theta(\mathbf{x}_i) = \log \sum_{k=1}^{K} r_{ik}\,\frac{\pi_k\,\mathcal{N}(\mathbf{x}_i;\ \boldsymbol{\mu}_k, \boldsymbol{\Sigma}_k)}{r_{ik}} \ \geq\ \sum_{k=1}^{K} r_{ik} \log \frac{\pi_k\,\mathcal{N}(\mathbf{x}_i;\ \boldsymbol{\mu}_k, \boldsymbol{\Sigma}_k)}{r_{ik}}
$$

Summing over $i$ gives a bound $B(\theta; r) \leq \ell(\theta)$. The two steps each improve it:

- **The E-step makes the bound tight.** Jensen's inequality holds with equality when the quantity inside is the same for every $k$, that is when $r_{ik} \propto \pi_k \mathcal{N}(\mathbf{x}_i; \boldsymbol{\mu}_k, \boldsymbol{\Sigma}_k)$. Normalized, that is exactly the responsibility $\gamma_{ik}$, the true posterior. In the language of variational inference, the gap is $D_{\mathrm{KL}}(r_i \| p(z_i \mid \mathbf{x}_i))$, and here the posterior is a finite sum, so it can be computed exactly and the gap closed.
- **The M-step maximizes the bound in $\theta$.** With $r = \gamma$ fixed, the term $-\sum_k \gamma_{ik}\log\gamma_{ik}$ is a constant, and what remains, $\sum_i\sum_k \gamma_{ik}\big[\log\pi_k + \log\mathcal{N}(\mathbf{x}_i; \boldsymbol{\mu}_k, \boldsymbol{\Sigma}_k)\big]$, has the log outside every Gaussian. Setting its gradients to zero gives the weighted mean and covariance above. The weights follow from maximizing $\sum_k N_k \log \pi_k$ subject to $\sum_k \pi_k = 1$: a Lagrange multiplier $\lambda$ gives $N_k / \pi_k = \lambda$, and summing over $k$ gives $\lambda = N$, so $\pi_k = N_k / N$.

Chaining the two, with $\theta$ the old parameters and $\theta'$ the new ones:

$$
\ell(\theta') \ \geq\ B(\theta'; \gamma) \ \geq\ B(\theta; \gamma) \ =\ \ell(\theta)
$$

The first inequality is the bound, the second is the M-step, and the equality is the tight E-step. So **the log-likelihood never decreases**, which is visible in the EM run above.

One round of this, computed for a two-component mixture on eight points in one dimension, with one mean $\theta$ free and everything else held fixed:

![The log-likelihood ℓ(θ) and the bound B built from the responsibilities at the current θ. The E-step makes the bound touch ℓ at θ. The M-step moves to θ', the maximum of the bound. Since the bound lies below ℓ everywhere, ℓ(θ') is higher still than B(θ'), so the log-likelihood has risen by at least as much as the bound did.|600](../../../assets/gaussian-mixture-models/em-bound.webp)

That is the guarantee, and it has limits:

- EM converges to a stationary point of $\ell$, usually a local maximum, and **not necessarily the global one**. The result depends on the initialization, so in practice EM is run from several starts, or started from a k-means clustering, and the run with the highest likelihood is kept.
- The maximum-likelihood problem is itself ill-posed. If one component's mean lands on a single data point and its covariance shrinks towards zero, that point's density grows without bound, so $\ell \to \infty$. Implementations add a small ridge to every covariance, and the Bayesian treatment in [[gibbs-sampling#finite-bayesian-gaussian-mixtures|Gibbs sampling]] avoids it with a prior on the covariances.

### EM and K-means

K-means is EM for this model with hard assignments. Fix every weight at $1/K$ and every covariance at $\sigma^2 \mathbf{I}$, and let $\sigma \to 0$: each responsibility $\gamma_{ik}$ tends to $1$ for the nearest mean and $0$ for the others, the M-step becomes the plain mean of the assigned points, and EM has become [[k-means#k-means-as-a-limit-of-the-gaussian-mixture|K-means]]. The mixture's extra freedom is what lets it fit clusters of different shapes and sizes, and it is paid for with more parameters, a costlier iteration and the singularities above.

In practice the two work together. K-means is cheap and lands its centroids near the clusters, so EM usually starts from a K-means solution: its clusters give the initial means, covariances and weights. In NumPy, the whole algorithm:

```notebook clustering/explore.py
cells: gmm_em
```

The E-step works with logarithms and normalizes with `logsumexp`, which subtracts each row's maximum before exponentiating. Far from every component, all the Gaussian densities underflow to zero, and the responsibilities would be $0/0$. The small `ridge` on each covariance is the guard against the singularity above.

### EM or gradient ascent

The log-likelihood is differentiable, so it can also be maximized by [[gradient-descent|gradient ascent]], as a neural network would be. The constraints need handling first: the weights must stay positive and sum to one, and each covariance must stay positive definite. Both are met by optimizing unconstrained parameters instead, the weights as a softmax of free logits and each covariance as $\mathbf{L}\mathbf{L}^\top$ for a lower-triangular $\mathbf{L}$ with a positive diagonal.

EM is the better tool for the plain mixture. It has no learning rate, every iteration provably increases $\ell$, and each M-step jumps straight to the optimum of the bound instead of taking a small step towards it. Gradients win when the mixture is part of something larger. A network can output the weights, means and covariances of a mixture for each input, and then the whole model is trained end to end by gradient descent on the negative log-likelihood. Such **mixture density networks** let a network predict several plausible answers with their probabilities, such as several possible poses of an object, instead of their average.

## From mixtures to variational autoencoders

The variational autoencoder is the same construction with every piece made more flexible, and the comparison shows exactly where the difficulty comes from:

| | Gaussian mixture model | Variational autoencoder |
| --- | --- | --- |
| Latent variable | discrete component $z \in \{1, \dots, K\}$ | continuous vector $\mathbf{z} \in \mathbb{R}^d$ |
| Likelihood $p_\theta(\mathbf{x} \mid z)$ | one Gaussian per component | a neural decoder |
| Marginal $p_\theta(\mathbf{x})$ | an exact finite sum | an integral, usually intractable |
| Posterior $p_\theta(z \mid \mathbf{x})$ | exact, the responsibilities | approximated by a learned encoder $q_\phi(\mathbf{z} \mid \mathbf{x})$ |
| Training | EM with a closed-form M-step | gradient ascent on the ELBO |

Both maximize the same lower bound. The GMM can make it tight at every step because its posterior is a finite sum. The VAE cannot, so it learns an approximate posterior and accepts the remaining gap.
