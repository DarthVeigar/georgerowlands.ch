---
title: Sparse Gaussian processes
type: concept
created: 2026-07-29
updated: 2026-07-29
tags: [probability, optimization, training]
status: mature
sources: ["src:5313ef9750"]
---

# Sparse Gaussian processes

**Sparse Gaussian process methods** reduce the $O(n^3)$ time and $O(n^2)$ memory of exact [[gaussian-processes|Gaussian process regression]]. They do so by approximating the kernel, restricting which observations interact, or summarizing the function through a smaller set of inducing variables.

These approaches make different approximations. A low-rank kernel approximation changes the prior covariance. A local method changes the dependency structure. A variational inducing method retains the original prior and approximates the posterior. Their uncertainty estimates should not be interpreted as interchangeable.

## Why exact inference scales cubically

Exact GP regression factorizes

$$
\mathbf{K}_{ff}+\sigma_n^2\mathbf{I}_n,
$$

where $\mathbf{K}_{ff}\in\mathbb{R}^{n\times n}$. A dense [[cholesky-decomposition|Cholesky factorization]] costs $O(n^3)$ and stores $O(n^2)$ entries. Prediction also retains an $n$-dimensional representation.

An approximation introduces a smaller dimension $m\ll n$ or a block size $b\ll n$. The aim is not simply to lower the arithmetic cost. It is to preserve the correlations and uncertainty needed by the downstream task.

## Explicit kernel approximations

A feature approximation replaces the kernel by

$$
k(\mathbf{x},\mathbf{x}')
\approx
\mathbf{z}(\mathbf{x})^{\top}\mathbf{z}(\mathbf{x}'),
$$

with $\mathbf{z}(\mathbf{x})\in\mathbb{R}^m$. GP regression then becomes Bayesian linear regression in $m$ features. Training can scale as $O(nm^2+m^3)$ with $O(nm+m^2)$ storage, or less with streaming sufficient statistics.

### Random Fourier features

Bochner's theorem says that a continuous stationary kernel on $\mathbb{R}^d$ is the Fourier transform of a nonnegative spectral measure. After normalizing the kernel scale, write

$$
k(\mathbf{x}-\mathbf{x}')
=
\mathbb{E}_{\boldsymbol{\omega}\sim p(\boldsymbol{\omega})}
\left[
 e^{i\boldsymbol{\omega}^{\top}(\mathbf{x}-\mathbf{x}')}
\right].
$$

Using random phases converts the complex exponential to real features. Draw

$$
\boldsymbol{\omega}_j\sim p(\boldsymbol{\omega}),
\qquad
b_j\sim\operatorname{Uniform}(0,2\pi),
$$

and define

$$
z_j(\mathbf{x})
=\sqrt{\frac{2\sigma_f^2}{m}}
\cos(\boldsymbol{\omega}_j^{\top}\mathbf{x}+b_j).
$$

Then

$$
\mathbf{z}(\mathbf{x})^{\top}\mathbf{z}(\mathbf{x}')
$$

is an unbiased Monte Carlo approximation to the stationary kernel. For the RBF kernel with length scale $\ell$,

$$
\boldsymbol{\omega}_j
\sim\mathcal{N}(\mathbf{0},\ell^{-2}\mathbf{I}).
$$

Increasing $m$ reduces approximation error but raises compute and memory. The sampled frequencies can also be optimized, though doing so changes the clean random-feature interpretation and may overfit.

### Nyström approximation

The **Nyström method** chooses $m$ landmark inputs $\mathbf{Z}=\{\mathbf{z}_1,\ldots,\mathbf{z}_m\}$. Define

$$
\mathbf{K}_{uu}=k(\mathbf{Z},\mathbf{Z}),
\qquad
\mathbf{K}_{fu}=k(\mathbf{X},\mathbf{Z}).
$$

The training covariance is approximated by

$$
\mathbf{K}_{ff}
\approx
\mathbf{Q}_{ff}
=\mathbf{K}_{fu}\mathbf{K}_{uu}^{-1}\mathbf{K}_{uf}.
$$

If

$$
\mathbf{K}_{uu}=\mathbf{U}\boldsymbol{\Lambda}\mathbf{U}^{\top},
$$

one explicit feature map on the training points is

$$
\mathbf{Z}_f
=\mathbf{K}_{fu}
\mathbf{U}\boldsymbol{\Lambda}^{-1/2}.
$$

Then $\mathbf{Q}_{ff}=\mathbf{Z}_f\mathbf{Z}_f^{\top}$. Landmarks can be sampled uniformly, selected by leverage scores or clustering, or optimized as continuous inducing locations.

Random Fourier features sample in the kernel's spectral domain. Nyström features sample or optimize representative locations in the input domain.

## Local methods

A local GP partitions the data and fits smaller exact models. If each of $J$ partitions contains about $b=n/J$ observations, the total factorization cost is approximately

$$
J O(b^3)=O(nb^2),
$$

and prediction can consult only one or a few local experts.

This works well when dependence is genuinely local. Hard partitions may create discontinuities at boundaries and discard long-range correlations. Mixtures of experts, overlapping neighborhoods, and continuity constraints soften those problems but add gating and aggregation choices.

Nearest-neighbor GPs build a small model around each test point. They avoid a global partition but repeat local factorizations unless neighborhoods and factors are cached.

## Inducing variables

Choose $m$ inducing inputs $\mathbf{Z}$ and let

$$
\mathbf{u}=f(\mathbf{Z}).
$$

Under the original GP prior,

$$
\begin{bmatrix}
\mathbf{f}\\
\mathbf{u}
\end{bmatrix}
\sim
\mathcal{N}
\left(
\mathbf{0},
\begin{bmatrix}
\mathbf{K}_{ff} & \mathbf{K}_{fu}\\
\mathbf{K}_{uf} & \mathbf{K}_{uu}
\end{bmatrix}
\right).
$$

Conditioning gives

$$
p(\mathbf{f}\mid\mathbf{u})
=
\mathcal{N}
\left(
\mathbf{K}_{fu}\mathbf{K}_{uu}^{-1}\mathbf{u},
\mathbf{K}_{ff}-\mathbf{Q}_{ff}
\right),
$$

where

$$
\mathbf{Q}_{ff}
=\mathbf{K}_{fu}\mathbf{K}_{uu}^{-1}\mathbf{K}_{uf}.
$$

The residual covariance $\mathbf{K}_{ff}-\mathbf{Q}_{ff}$ is the function variation that the inducing variables do not determine.

The exact joint conditional is $p(\mathbf{f},\mathbf{f}_*\mid\mathbf{u})$. It does not generally factor into $p(\mathbf{f}\mid\mathbf{u})p(\mathbf{f}_*\mid\mathbf{u})$. Classical sparse methods differ precisely in which residual conditional dependencies they discard.

## Subset of regressors

The **subset of regressors (SoR)** approximation makes the function deterministic given $\mathbf{u}$:

$$
q_{\mathrm{SoR}}(\mathbf{f}\mid\mathbf{u})
=
\delta
\left(
\mathbf{f}-\mathbf{K}_{fu}\mathbf{K}_{uu}^{-1}\mathbf{u}
\right).
$$

It replaces the prior covariance everywhere by the low-rank covariance

$$
\mathbf{K}_{ff}\approx\mathbf{Q}_{ff}.
$$

For test inputs it likewise uses

$$
\mathbf{K}_{**}\approx\mathbf{Q}_{**}
=\mathbf{K}_{*u}\mathbf{K}_{uu}^{-1}\mathbf{K}_{u*}.
$$

SoR is efficient but can be severely overconfident away from inducing points because the approximate prior has rank at most $m$ and omits residual variance.

## Deterministic training conditional

The **deterministic training conditional (DTC)** approximation uses a deterministic conditional for training values but retains the exact conditional covariance for test values. Its effective blocks are

$$
\operatorname{Cov}(\mathbf{f})\approx\mathbf{Q}_{ff},
$$

$$
\operatorname{Cov}(\mathbf{f},\mathbf{f}_*)\approx\mathbf{Q}_{f*},
$$

$$
\operatorname{Cov}(\mathbf{f}_*)=\mathbf{K}_{**}.
$$

This differs from SoR only at prediction time. DTC restores the test prior variance $\mathbf{K}_{**}$ instead of replacing it by $\mathbf{Q}_{**}$. It can therefore become more uncertain away from inducing points, although its training covariance is still low rank.

## Fully independent training conditional

The **fully independent training conditional (FITC)** approximation preserves each training point's residual variance but drops residual correlations between different training points:

$$
\mathbf{K}_{ff}
\approx
\mathbf{Q}_{ff}
+
\operatorname{diag}
(\mathbf{K}_{ff}-\mathbf{Q}_{ff}).
$$

It uses the low-rank cross-covariance $\mathbf{Q}_{f*}$ and the exact test covariance $\mathbf{K}_{**}$. The diagonal correction improves marginal training variances while maintaining scalable algebra.

FITC can be interpreted as an exact GP with a modified, input-dependent covariance. That interpretation also exposes a weakness: optimized inducing points and noise can exploit the diagonal correction in ways that do not match the original GP posterior.

SoR, DTC, and FITC should therefore not be merged under one formula:

| Method | Training covariance | Test covariance | Residual treatment |
|---|---|---|---|
| SoR | $\mathbf{Q}_{ff}$ | $\mathbf{Q}_{**}$ | Removes all residual covariance |
| DTC | $\mathbf{Q}_{ff}$ | $\mathbf{K}_{**}$ | Removes training residual covariance |
| FITC | $\mathbf{Q}_{ff}+\operatorname{diag}(\mathbf{K}_{ff}-\mathbf{Q}_{ff})$ | $\mathbf{K}_{**}$ | Keeps training residual variances only |

## Variational inducing points

A variational method keeps the original GP prior and approximates its posterior. Choose

$$
q(\mathbf{u})
=\mathcal{N}(\mathbf{m}_u,\mathbf{S}_u)
$$

and define

$$
q(\mathbf{f},\mathbf{u})
=p(\mathbf{f}\mid\mathbf{u})q(\mathbf{u}).
$$

For Gaussian regression, optimizing the evidence lower bound over $q(\mathbf{u})$ produces the collapsed bound

$$
\begin{aligned}
\mathcal{F}
={}&
\log\mathcal{N}
\left(
\mathbf{y}\mid\mathbf{0},
\mathbf{Q}_{ff}+\sigma_n^2\mathbf{I}
\right) \\
&-
\frac{1}{2\sigma_n^2}
\operatorname{tr}
(\mathbf{K}_{ff}-\mathbf{Q}_{ff}).
\end{aligned}
$$

The trace term penalizes inducing sets that fail to explain prior variance. Unlike DTC's approximate marginal likelihood, this expression is a lower bound on the exact log evidence. Adding inducing points can tighten the best achievable bound.

Predictions integrate the exact conditional through $q(\mathbf{u})$:

$$
q(\mathbf{f}_*)
=
\int p(\mathbf{f}_*\mid\mathbf{u})q(\mathbf{u})\,d\mathbf{u}.
$$

This yields

$$
\mathbb{E}_{q}[\mathbf{f}_*]
=
\mathbf{K}_{*u}\mathbf{K}_{uu}^{-1}\mathbf{m}_u,
$$

$$
\begin{aligned}
\operatorname{Cov}_{q}(\mathbf{f}_*)
={}&
\mathbf{K}_{**}-\mathbf{Q}_{**} \\
&+
\mathbf{K}_{*u}\mathbf{K}_{uu}^{-1}
\mathbf{S}_u
\mathbf{K}_{uu}^{-1}\mathbf{K}_{u*}.
\end{aligned}
$$

The first line retains residual prior uncertainty. The second propagates uncertainty in the inducing variables.

For non-Gaussian likelihoods, [[variational-inference]] optimizes an uncollapsed ELBO. Mini-batches become possible because the expected log-likelihood decomposes over observations. With $m$ inducing variables, a common cost is $O(nm^2)$ for a full pass and $O(m^3)$ for global matrix operations.

## Choosing inducing points

Inducing inputs need not be a subset of training inputs. They are variational or model parameters that can be optimized jointly with kernel hyperparameters. Practical choices include:

- initialize with a random subset or $k$-means centers
- cover regions with data and regions where calibrated uncertainty matters
- constrain points when the input domain has physical boundaries
- increase $m$ until validation performance and the variational bound stop improving materially

A larger $m$ improves representational capacity but increases the $m^2$ storage and $m^3$ global computation. Poorly placed points can leave local structure unexplained even when $m$ appears large.

## Which approximation to use

- Random features are appealing for stationary kernels, streaming data, and linear-model infrastructure.
- Nyström methods work well when a small set of representative landmarks captures the Gram matrix.
- Local GPs suit domains whose correlations are genuinely local and where boundaries can be managed.
- Variational inducing points are the usual starting point when posterior uncertainty, non-Gaussian likelihoods, or mini-batch optimization matter.

Approximation quality must be checked on both predictions and uncertainty. A method can match the posterior mean while producing variance that is too small, too large, or shaped incorrectly.

The original note identified kernel approximations, local models, and inducing points but left the Fourier and Nyström sections empty and conflated several inducing approximations. This page fills those gaps while preserving the intended scalability progression from the original Gaussian-process note.
