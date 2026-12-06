---
title: Kernel methods
type: concept
created: 2026-07-29
updated: 2026-07-29
tags: [linear-algebra, theory, training]
status: mature
sources: ["src:2976937167", "src:5313ef9750"]
---

# Kernel methods

**Kernel methods** fit linear models in a feature space while evaluating only inner products between feature vectors. A suitable kernel can therefore express nonlinear structure without constructing a large, or even infinite-dimensional, feature map explicitly.

Start from a model that is linear in transformed features:

$$
f(\mathbf{x})
= \mathbf{w}^{\top}\boldsymbol{\phi}(\mathbf{x}),
$$

where $\boldsymbol{\phi}:\mathcal{X}\to\mathcal{H}$ maps an input into a feature space. A polynomial feature map, for example, lets a linear model describe curved relationships in the original input space.

The difficulty is dimensionality. A total-degree-$P$ polynomial map in $d$ variables contains

$$
\binom{d+P}{P}
$$

coordinates. With $d=100$ and $P=3$, this is $176{,}851$ coordinates. Constructing and storing the design matrix can be more expensive than fitting the model.

## The kernel trick

A **kernel** computes an inner product in feature space:

$$
k(\mathbf{x},\mathbf{x}')
=\langle\boldsymbol{\phi}(\mathbf{x}),
\boldsymbol{\phi}(\mathbf{x}')\rangle_{\mathcal{H}}.
$$

If an algorithm uses the transformed observations only through such inner products, we can replace every inner product with $k$ and never evaluate $\boldsymbol{\phi}$ directly. This replacement is the **kernel trick**.

:::example An implicit polynomial feature map
Consider the degree-two polynomial kernel in two variables:

$$
k(\mathbf{x},\mathbf{z})
=(1+\mathbf{x}^{\top}\mathbf{z})^2.
$$

For $\mathbf{x}=[x_1,x_2]^{\top}$, one compatible feature map is

$$
\boldsymbol{\phi}(\mathbf{x})
=
\begin{bmatrix}
1 & \sqrt{2}x_1 & \sqrt{2}x_2 & x_1^2 & \sqrt{2}x_1x_2 & x_2^2
\end{bmatrix}^{\top}.
$$

Expanding its inner product gives

$$
\boldsymbol{\phi}(\mathbf{x})^{\top}
\boldsymbol{\phi}(\mathbf{z})
=(1+x_1z_1+x_2z_2)^2.
$$

The kernel evaluates all six feature interactions through the original two coordinates.
:::

## Valid kernels

For inputs $\mathbf{x}_1,\ldots,\mathbf{x}_n$, define the Gram matrix

$$
K_{ij}=k(\mathbf{x}_i,\mathbf{x}_j).
$$

A real-valued kernel is valid when it is symmetric and **positive semidefinite**. For every finite input set and every $\mathbf{a}\in\mathbb{R}^n$,

$$
\mathbf{a}^{\top}\mathbf{K}\mathbf{a}\ge 0.
$$

Strict positive definiteness is not required. A semidefinite Gram matrix is enough to represent inner products and define a Gaussian covariance. Observation noise or a small numerical jitter can make the matrix used in a solve positive definite.

The condition follows immediately for explicit features:

$$
\mathbf{a}^{\top}\mathbf{K}\mathbf{a}
=\left\|
\sum_{i=1}^{n}a_i\boldsymbol{\phi}(\mathbf{x}_i)
\right\|_{\mathcal{H}}^2
\ge 0.
$$

Useful closure rules let us build new valid kernels. If $k_1$ and $k_2$ are valid and $c\ge0$, then these are valid as well:

$$
k_1+k_2,
\qquad
c k_1,
\qquad
k_1k_2.
$$

If $g$ is any function, then $g(\mathbf{x})k_1(\mathbf{x},\mathbf{x}')g(\mathbf{x}')$ is also valid. Sums express additive structure. Products express interactions.

## Common kernels

![Several kernels encode different notions of similarity and therefore different function shapes.](../../../assets/kernel-methods/kernel-comparison.png)

### Linear kernel

$$
k(\mathbf{x},\mathbf{x}')
=\sigma_f^2\mathbf{x}^{\top}\mathbf{x}'+c.
$$

This kernel recovers linear functions. The constant term permits a random intercept. It is nonstationary because covariance depends on the locations themselves, not only their difference.

### Polynomial kernel

$$
k(\mathbf{x},\mathbf{x}')
=(\gamma\mathbf{x}^{\top}\mathbf{x}'+c)^P.
$$

It represents polynomial interactions up to degree $P$ when $c>0$, or exactly degree $P$ when $c=0$. Large degrees can create poorly conditioned matrices and extreme variation.

### Squared-exponential kernel

The **squared-exponential**, **Gaussian**, or **RBF** kernel is

$$
k(\mathbf{x},\mathbf{x}')
=\sigma_f^2
\exp\left(
-\frac{\|\mathbf{x}-\mathbf{x}'\|_2^2}{2\ell^2}
\right).
$$

It is stationary and isotropic. The signal scale $\sigma_f^2$ controls vertical variation. The length scale $\ell$ controls how quickly correlation decays with distance.

![A short RBF length scale permits rapid variation, while a long length scale produces smoother, more slowly changing functions.](../../../assets/kernel-methods/rbf-lengthscale.png)

The RBF kernel implies extremely smooth functions. An explicit feature expansion exists but is infinite-dimensional. In one dimension,

$$
\exp\left(-\frac{(x-z)^2}{2\ell^2}\right)
=
\exp\left(-\frac{x^2}{2\ell^2}\right)
\exp\left(-\frac{z^2}{2\ell^2}\right)
\sum_{m=0}^{\infty}
\frac{x^m z^m}{m!\ell^{2m}}.
$$

The summands can be grouped into feature coordinates whose inner product equals the kernel.

### Matérn kernel

The Matérn family is

$$
k_{\nu}(r)
=
\sigma_f^2
\frac{2^{1-\nu}}{\Gamma(\nu)}
\left(\frac{\sqrt{2\nu}r}{\ell}\right)^{\nu}
K_{\nu}
\left(\frac{\sqrt{2\nu}r}{\ell}\right),
$$

where $r=\|\mathbf{x}-\mathbf{x}'\|_2$ and $K_\nu$ is a modified Bessel function. The parameter $\nu$ controls smoothness. A Matérn process is $m$ times mean-square differentiable when $\nu>m$. Sample-path differentiability requires a slightly more careful probabilistic statement, so $\nu$ should be read as a smoothness control rather than a literal count in every setting.

At $\nu=1/2$, the Matérn kernel becomes the exponential kernel

$$
k(r)=\sigma_f^2\exp(-r/\ell),
$$

whose functions are much rougher than RBF functions. As $\nu\to\infty$, the family approaches the RBF kernel.

### Periodic kernel

For a scalar input with period $p$,

$$
k(x,x')
=\sigma_f^2
\exp\left(
-\frac{2\sin^2(\pi|x-x'|/p)}{\ell^2}
\right).
$$

This can be derived by mapping $x$ onto the unit circle and applying an RBF kernel there. The period $p$ controls repetition and $\ell$ controls smoothness within a cycle.

### Rational-quadratic kernel

$$
k(r)
=\sigma_f^2
\left(1+\frac{r^2}{2\alpha\ell^2}\right)^{-\alpha}.
$$

This kernel is a scale mixture of RBF kernels with different length scales. It is useful when variation occurs at several spatial scales. As $\alpha\to\infty$, it approaches the RBF kernel.

## Composing structure

Kernel algebra can encode assumptions directly. Suppose a signal contains a long-term trend, a periodic component, and local irregularity. One model is

$$
k
=k_{\mathrm{trend}}
+k_{\mathrm{periodic}}
+k_{\mathrm{local}}.
$$

A locally changing periodic pattern can instead use a product

$$
k
=k_{\mathrm{periodic}}k_{\mathrm{local}},
$$

which says points must be similar both in phase and in local position to have high covariance.

![Sums and products of kernels build functions with additive and interacting structure.](../../../assets/kernel-methods/kernel-composition.jpg)

Kernel choice is therefore model design. It specifies which functions are considered similar or plausible before seeing the data.

## Kernel Ridge regression

Ridge regression in feature space minimizes

$$
L(\mathbf{w})
=\|\mathbf{y}-\boldsymbol{\Phi}\mathbf{w}\|_2^2
+\lambda\|\mathbf{w}\|_2^2.
$$

The solution is

$$
\hat{\mathbf{w}}
=(\boldsymbol{\Phi}^{\top}\boldsymbol{\Phi}+\lambda\mathbf{I})^{-1}
\boldsymbol{\Phi}^{\top}\mathbf{y}.
$$

The identity

$$
(\boldsymbol{\Phi}^{\top}\boldsymbol{\Phi}+\lambda\mathbf{I})^{-1}
\boldsymbol{\Phi}^{\top}
=
\boldsymbol{\Phi}^{\top}
(\boldsymbol{\Phi}\boldsymbol{\Phi}^{\top}+\lambda\mathbf{I})^{-1}
$$

moves the solve from feature space to sample space. Define

$$
\boldsymbol{\alpha}
=(\mathbf{K}+\lambda\mathbf{I})^{-1}\mathbf{y},
\qquad
\mathbf{K}=\boldsymbol{\Phi}\boldsymbol{\Phi}^{\top}.
$$

Then

$$
\hat{\mathbf{w}}
=\boldsymbol{\Phi}^{\top}\boldsymbol{\alpha}
=\sum_{i=1}^{n}\alpha_i\boldsymbol{\phi}(\mathbf{x}_i).
$$

For a new input,

$$
\hat{f}(\mathbf{x}_*)
=\boldsymbol{\phi}(\mathbf{x}_*)^{\top}\hat{\mathbf{w}}
=\sum_{i=1}^{n}\alpha_i k(\mathbf{x}_*,\mathbf{x}_i)
=\mathbf{k}_*^{\top}(\mathbf{K}+\lambda\mathbf{I})^{-1}\mathbf{y}.
$$

The representation uses training feature vectors $\boldsymbol{\phi}(\mathbf{x}_i)$, not the raw inputs unless the feature map is the identity.

This predictive mean matches zero-mean [[gaussian-processes|Gaussian process regression]] after aligning the kernel scale, prior scale, and noise variance. A GP additionally supplies posterior covariance and a marginal likelihood.

## Reproducing kernel Hilbert spaces

Every positive-semidefinite kernel determines a **reproducing kernel Hilbert space (RKHS)** $\mathcal{H}_k$. Finite sums

$$
f(\cdot)=\sum_{i=1}^{m}\alpha_i k(\mathbf{x}_i,\cdot)
$$

form a dense subspace, and the RKHS is its completion under the kernel-induced norm. The reproducing property is

$$
f(\mathbf{x})
=\langle f,k(\mathbf{x},\cdot)\rangle_{\mathcal{H}_k}.
$$

The **representer theorem** says that a regularized empirical-risk minimizer of the form

$$
\min_{f\in\mathcal{H}_k}
\sum_{i=1}^{n}L(y_i,f(\mathbf{x}_i))
+\lambda\|f\|_{\mathcal{H}_k}^2
$$

has a solution in the finite span of kernel sections at the training inputs:

$$
f^*(\cdot)=\sum_{i=1}^{n}\alpha_i k(\mathbf{x}_i,\cdot).
$$

This theorem explains why an optimization over a potentially infinite-dimensional function space reduces to $n$ coefficients.

The RKHS and GP views are closely connected but not identical. The GP posterior mean solves a kernel-regularized problem under the Gaussian observation model. Yet for an infinite-rank kernel, a function drawn from the GP generally lies outside its associated RKHS with probability one. It is safer to identify the posterior mean with the RKHS solution than to say every GP sample is an RKHS function.

The derivations combine the nonlinear-regression and kernel discussions from the Bayesian learning note and the Gaussian process note, including their examples, while correcting the dual feature representation and the RKHS boundary.
