---
title: Principal component analysis
type: concept
created: 2026-07-18
updated: 2026-07-28
tags: [linear-algebra, math, optimization]
status: mature
sources: ["src:9e4b11abce", "src:3f641a5d5a", "src:1fdfe24f55"]
---

# Principal component analysis

**Principal component analysis** finds orthogonal directions that capture as much variation in a dataset as possible. It rotates the feature coordinates to a basis ordered from greatest to least [[variance|sample variance]], then optionally keeps only the first few directions.

Suppose $\mathbf{X}\in\mathbb{R}^{N\times d}$ contains $N$ observations as rows and $d$ features as columns. PCA begins by centering every feature:

$$
\mathbf{X}_c
=\mathbf{X}
-\mathbf{1}\boldsymbol{\mu}^\top,
$$

where

$$
\boldsymbol{\mu}
=\frac{1}{N}\mathbf{X}^\top\mathbf{1}.
$$

Without centering, the leading direction can point toward the data mean rather than describe variation around it.

## The maximum-variance direction

For a unit vector $\mathbf{v}\in\mathbb{R}^d$, projecting each centered observation onto $\mathbf{v}$ gives the score vector

$$
\mathbf{z}=\mathbf{X}_c\mathbf{v}.
$$

Its sample variance is

$$
\frac{1}{N-1}\lVert\mathbf{X}_c\mathbf{v}\rVert_2^2
=\mathbf{v}^\top
\left(
\frac{1}{N-1}\mathbf{X}_c^\top\mathbf{X}_c
\right)
\mathbf{v}.
$$

Define the [[covariance|sample covariance matrix]]

$$
\mathbf{S}
=\frac{1}{N-1}\mathbf{X}_c^\top\mathbf{X}_c.
$$

Then the first principal direction solves

$$
\mathbf{v}_1
\in
\operatorname*{arg\,max}_{\lVert\mathbf{v}\rVert_2=1}
\mathbf{v}^\top\mathbf{S}\mathbf{v}.
$$

This is the [[eigendecomposition#rayleigh-quotient|Rayleigh-quotient problem]], so $\mathbf{v}_1$ is an eigenvector of $\mathbf{S}$ with largest eigenvalue $\lambda_1$. The second component maximizes variance subject to being orthogonal to the first, giving the next eigenvector. Continuing yields

$$
\mathbf{S}
=\mathbf{V}\boldsymbol{\Lambda}\mathbf{V}^\top,
$$

where

$$
\lambda_1\geq\lambda_2\geq\cdots\geq\lambda_d\geq0.
$$

The covariance matrix is [[matrix-definiteness|positive semidefinite]], so its eigenvalues are real and nonnegative.

![PC1 follows the greatest spread of the centered data. Orange points are orthogonal projections, with gray segments showing the discarded component.|620](../../../assets/principal-component-analysis/principal-direction-projection.png)

## PCA through the SVD

Take the compact [[singular-value-decomposition]]

$$
\mathbf{X}_c
=\mathbf{U}\boldsymbol{\Sigma}\mathbf{V}^\top.
$$

Then

$$
\mathbf{S}
=\frac{1}{N-1}
\mathbf{V}\boldsymbol{\Sigma}^2\mathbf{V}^\top.
$$

Therefore

- columns of $\mathbf{V}$ are the principal directions, or loading vectors
- covariance eigenvalue $i$ is

$$
\lambda_i=\frac{\sigma_i^2}{N-1}
$$

- principal-component scores are

$$
\mathbf{Z}
=\mathbf{X}_c\mathbf{V}
=\mathbf{U}\boldsymbol{\Sigma}
$$

Computing the SVD of centered data is usually preferable to explicitly forming the covariance matrix. It avoids squaring the condition number and works naturally when the number of observations and features differ greatly.

## Keeping only k components

Let $\mathbf{V}_k$ contain the first $k$ principal directions. The reduced coordinates are

$$
\mathbf{Z}_k=\mathbf{X}_c\mathbf{V}_k
\in\mathbb{R}^{N\times k}.
$$

Mapping them back into the original centered feature space gives

$$
\widehat{\mathbf{X}}_{c,k}
=\mathbf{Z}_k\mathbf{V}_k^\top
=\mathbf{X}_c\mathbf{V}_k\mathbf{V}_k^\top.
$$

The matrix $\mathbf{V}_k\mathbf{V}_k^\top$ is the [[orthogonal-projections|orthogonal projector]] onto the principal subspace. Add the mean back to reconstruct the data on its original scale:

$$
\widehat{\mathbf{X}}_k
=\widehat{\mathbf{X}}_{c,k}
+\mathbf{1}\boldsymbol{\mu}^\top.
$$

The truncated-SVD theorem says this is a best rank-$k$ approximation in [[matrix-norms|Frobenius norm]]:

$$
\widehat{\mathbf{X}}_{c,k}
\in
\operatorname*{arg\,min}_{\operatorname{rank}(\mathbf{Y})\leq k}
\lVert\mathbf{X}_c-\mathbf{Y}\rVert_F.
$$

The squared reconstruction error is

$$
\lVert\mathbf{X}_c-\widehat{\mathbf{X}}_{c,k}\rVert_F^2
=\sum_{i>k}\sigma_i^2.
$$

PCA therefore has two equivalent readings:

- choose a $k$-dimensional subspace with maximum projected variance
- choose a $k$-dimensional linear reconstruction with minimum squared error

## Explained variance

The total sample variance is

$$
\operatorname{tr}(\mathbf{S})
=\sum_i\lambda_i
=\frac{1}{N-1}\lVert\mathbf{X}_c\rVert_F^2.
$$

Component $i$ explains the fraction

$$
\frac{\lambda_i}{\sum_j\lambda_j}
=\frac{\sigma_i^2}{\sum_j\sigma_j^2}.
$$

The cumulative explained-variance ratio for the first $k$ components is

$$
\frac{\sum_{i=1}^k\lambda_i}
{\sum_j\lambda_j}.
$$

A target such as $95\%$ explained variance can guide the choice of $k$, but it is not automatically the best value for prediction or interpretation. Low-variance directions can still contain task-relevant signal.

## Centering, scaling, and units

Centering is part of standard PCA. Scaling is a modeling choice.

If one feature is measured in units that produce much larger numerical variance than another, covariance-based PCA may be dominated by that scale. Standardizing each feature to unit sample variance performs PCA on the [[correlation|correlation matrix]]:

$$
\widetilde{x}_{ij}
=\frac{x_{ij}-\mu_j}{s_j}.
$$

This treats relative variation across features more equally, but it also discards meaningful scale differences. The right choice depends on what feature units mean.

The same issue makes PCA sensitive to outliers. Squared distances and variances give extreme observations high influence. Robust PCA variants change the loss or model sparse corruptions, but they solve a different problem.

## Rank and degeneracy

Centered data satisfies

$$
\mathbf{1}^\top\mathbf{X}_c=\mathbf{0}^\top,
$$

so

$$
\operatorname{rank}(\mathbf{X}_c)
\leq\min(N-1,d).
$$

There are at most $\min(N-1,d)$ positive principal variances. This matters in high-dimensional datasets with fewer observations than features.

Each principal direction is defined only up to sign. Replacing $\mathbf{v}_i$ by $-\mathbf{v}_i$ also reverses its scores and leaves every reconstruction unchanged. If eigenvalues are repeated, individual directions within that eigenspace are not unique, though the principal subspace is.

## What PCA does and does not do

PCA is a linear, unsupervised method. It uses no target labels and assumes that useful structure is captured by high-variance orthogonal directions. It decorrelates the retained coordinates:

$$
\frac{1}{N-1}\mathbf{Z}^\top\mathbf{Z}
=\boldsymbol{\Lambda}.
$$

Uncorrelated does not generally mean [[independence|statistically independent]]. PCA identifies directions, not a subset of original features. Loading magnitudes help describe how features contribute, but a component is a linear combination and its sign is arbitrary.

PCA also does not automatically handle missing entries. Standard SVD requires a complete matrix, so missing-data problems need imputation or methods that optimize only over observed entries.
