---
title: Bayesian linear regression
type: concept
created: 2026-07-29
updated: 2026-07-29
tags: [linear-algebra, probability, training]
status: mature
sources: ["src:2976937167"]
---

# Bayesian linear regression

**Bayesian linear regression** places a probability distribution over the coefficients of a linear model. Instead of returning only one fitted line, it produces a posterior over plausible lines and a predictive distribution that separates observation noise from uncertainty about the coefficients.

The ordinary linear model is

$$
y_i = \mathbf{w}^{\top}\boldsymbol{\phi}(\mathbf{x}_i)+\epsilon_i,
\qquad
\epsilon_i\overset{\mathrm{iid}}{\sim}\mathcal{N}(0,\sigma_n^2),
$$

where $\boldsymbol{\phi}(\mathbf{x})$ is a chosen feature map. Taking $\boldsymbol{\phi}(\mathbf{x})=\mathbf{x}$ gives ordinary [[linear-regression]]. Polynomial or other basis functions make the conditional mean nonlinear in the original input while keeping it linear in $\mathbf{w}$.

Collect the row vectors $\boldsymbol{\phi}(\mathbf{x}_i)^{\top}$ into the design matrix $\boldsymbol{\Phi}\in\mathbb{R}^{n\times m}$. Then

$$
\mathbf{y}\mid\mathbf{w}
\sim \mathcal{N}(\boldsymbol{\Phi}\mathbf{w},\sigma_n^2\mathbf{I}_n).
$$

We place a Gaussian prior over the weights:

$$
\mathbf{w}\sim\mathcal{N}(\mathbf{m}_0,\mathbf{S}_0).
$$

This prior is conjugate to the Gaussian likelihood, so the posterior is Gaussian as well.

## Gaussian identities behind the model

The closed form follows from properties of the [[multivariate-gaussian|multivariate Gaussian]]. Its density is

$$
\mathcal{N}
(\mathbf{x}\mid\boldsymbol{\mu},\boldsymbol{\Sigma})
=
\frac{1}
{(2\pi)^{d/2}|\boldsymbol{\Sigma}|^{1/2}}
\exp\left(
-\frac{1}{2}
(\mathbf{x}-\boldsymbol{\mu})^{\top}
\boldsymbol{\Sigma}^{-1}
(\mathbf{x}-\boldsymbol{\mu})
\right).
$$

The inverse covariance

$$
\boldsymbol{\Lambda}=\boldsymbol{\Sigma}^{-1}
$$

is the **precision matrix**. Bayesian derivations often add precision contributions from the prior and likelihood before inverting once to recover posterior covariance.

Partition a jointly Gaussian vector as

$$
\begin{bmatrix}
\mathbf{x}_A\\
\mathbf{x}_B
\end{bmatrix}
\sim
\mathcal{N}
\left(
\begin{bmatrix}
\boldsymbol{\mu}_A\\
\boldsymbol{\mu}_B
\end{bmatrix},
\begin{bmatrix}
\boldsymbol{\Sigma}_{AA} & \boldsymbol{\Sigma}_{AB}\\
\boldsymbol{\Sigma}_{BA} & \boldsymbol{\Sigma}_{BB}
\end{bmatrix}
\right).
$$

Marginalization simply selects the corresponding mean and covariance block:

$$
\mathbf{x}_A
\sim
\mathcal{N}
(\boldsymbol{\mu}_A,\boldsymbol{\Sigma}_{AA}).
$$

Conditioning also preserves Gaussian form:

$$
\mathbf{x}_A\mid\mathbf{x}_B
\sim
\mathcal{N}
(\boldsymbol{\mu}_{A\mid B},\boldsymbol{\Sigma}_{A\mid B}),
$$

where

$$
\boldsymbol{\mu}_{A\mid B}
=
\boldsymbol{\mu}_A
+
\boldsymbol{\Sigma}_{AB}
\boldsymbol{\Sigma}_{BB}^{-1}
(\mathbf{x}_B-\boldsymbol{\mu}_B),
$$

$$
\boldsymbol{\Sigma}_{A\mid B}
=
\boldsymbol{\Sigma}_{AA}
-
\boldsymbol{\Sigma}_{AB}
\boldsymbol{\Sigma}_{BB}^{-1}
\boldsymbol{\Sigma}_{BA}.
$$

The predictive distribution later uses marginalization to integrate uncertain weights and observation noise. The posterior can be derived either by this conditioning identity or by completing the square, which makes the prior-plus-data precision structure especially clear.
## Deriving the posterior

Bayes' rule gives

$$
p(\mathbf{w}\mid\mathbf{y},\boldsymbol{\Phi})
\propto
p(\mathbf{y}\mid\boldsymbol{\Phi},\mathbf{w})p(\mathbf{w}).
$$

Ignoring constants independent of $\mathbf{w}$, the log-posterior is

$$
\log p(\mathbf{w}\mid\mathcal{D})
=
-\frac{1}{2\sigma_n^2}
(\mathbf{y}-\boldsymbol{\Phi}\mathbf{w})^{\top}
(\mathbf{y}-\boldsymbol{\Phi}\mathbf{w})
-\frac{1}{2}
(\mathbf{w}-\mathbf{m}_0)^{\top}
\mathbf{S}_0^{-1}
(\mathbf{w}-\mathbf{m}_0)
+C.
$$

Expand the terms that contain $\mathbf{w}$:

$$
\begin{aligned}
\log p(\mathbf{w}\mid\mathcal{D})
={}&
-\frac{1}{2}\mathbf{w}^{\top}
\left(
\mathbf{S}_0^{-1}
+\frac{1}{\sigma_n^2}\boldsymbol{\Phi}^{\top}\boldsymbol{\Phi}
\right)\mathbf{w} \\
&+\mathbf{w}^{\top}
\left(
\mathbf{S}_0^{-1}\mathbf{m}_0
+\frac{1}{\sigma_n^2}\boldsymbol{\Phi}^{\top}\mathbf{y}
\right)+C.
\end{aligned}
$$

Completing the square identifies

$$
p(\mathbf{w}\mid\mathcal{D})
=\mathcal{N}(\mathbf{w}\mid\mathbf{m}_n,\mathbf{S}_n),
$$

with posterior precision and mean

$$
\mathbf{S}_n^{-1}
=
\mathbf{S}_0^{-1}
+\frac{1}{\sigma_n^2}\boldsymbol{\Phi}^{\top}\boldsymbol{\Phi},
$$

$$
\mathbf{m}_n
=\mathbf{S}_n
\left(
\mathbf{S}_0^{-1}\mathbf{m}_0
+\frac{1}{\sigma_n^2}\boldsymbol{\Phi}^{\top}\mathbf{y}
\right).
$$

The formula has a useful precision interpretation. Prior precision $\mathbf{S}_0^{-1}$ and data precision $\sigma_n^{-2}\boldsymbol{\Phi}^{\top}\boldsymbol{\Phi}$ add. Directions well constrained by the data gain precision. Directions that the design matrix barely observes remain governed by the prior.

For the common isotropic zero-mean prior

$$
\mathbf{m}_0=\mathbf{0},
\qquad
\mathbf{S}_0=\sigma_p^2\mathbf{I},
$$

we obtain

$$
\mathbf{S}_n
=
\left(
\frac{1}{\sigma_p^2}\mathbf{I}
+\frac{1}{\sigma_n^2}\boldsymbol{\Phi}^{\top}\boldsymbol{\Phi}
\right)^{-1},
$$

$$
\mathbf{m}_n
=
\frac{1}{\sigma_n^2}\mathbf{S}_n\boldsymbol{\Phi}^{\top}\mathbf{y}.
$$

The posterior mean equals the MAP estimate because a Gaussian is symmetric and unimodal. After multiplying the objective by $2\sigma_n^2$, this is also Ridge regression with $\lambda=\sigma_n^2/\sigma_p^2$. Full Bayesian regression adds the posterior covariance that Ridge alone discards.

![As observations arrive, a distribution over plausible regression functions concentrates around functions supported by the data.](../../../assets/bayesian-linear-regression/posterior-evolution.gif)

## Predictive distribution

At a new input $\mathbf{x}_*$, let $\boldsymbol{\phi}_*=\boldsymbol{\phi}(\mathbf{x}_*)$. The latent function value is

$$
f_* = \mathbf{w}^{\top}\boldsymbol{\phi}_*.
$$

Because a linear transformation of a Gaussian is Gaussian,

$$
f_*\mid\mathbf{x}_*,\mathcal{D}
\sim
\mathcal{N}
\left(
\boldsymbol{\phi}_*^{\top}\mathbf{m}_n,
\boldsymbol{\phi}_*^{\top}\mathbf{S}_n\boldsymbol{\phi}_*
\right).
$$

A future noisy target is $y_*=f_*+\epsilon_*$ with independent $\epsilon_*\sim\mathcal{N}(0,\sigma_n^2)$. Integrating over both $\mathbf{w}$ and the new noise gives

$$
y_*\mid\mathbf{x}_*,\mathcal{D}
\sim
\mathcal{N}
\left(
\boldsymbol{\phi}_*^{\top}\mathbf{m}_n,
\sigma_n^2
+\boldsymbol{\phi}_*^{\top}\mathbf{S}_n\boldsymbol{\phi}_*
\right).
$$

The two variance terms mean different things:

$$
\operatorname{Var}(y_*\mid\mathbf{x}_*,\mathcal{D})
=
\underbrace{\sigma_n^2}_{\text{aleatoric}}
+
\underbrace{\boldsymbol{\phi}_*^{\top}\mathbf{S}_n\boldsymbol{\phi}_*}_{\text{epistemic}}.
$$

The aleatoric term is the assumed irreducible observation noise. The epistemic term comes from not knowing $\mathbf{w}$ exactly and can shrink as informative data arrive. [[predictive-uncertainty]] generalizes this decomposition beyond linear-Gaussian models.

It is tempting to say that epistemic uncertainty grows whenever a test input is far from the training data. More precisely, it grows in feature directions that the training design leaves uncertain. Euclidean distance in the raw input is only a proxy when the feature map makes it one.

## Marginal likelihood

The evidence evaluates the complete probabilistic model after integrating out the coefficients:

$$
p(\mathbf{y}\mid\boldsymbol{\Phi},\sigma_n^2,\mathbf{m}_0,\mathbf{S}_0)
=
\int
p(\mathbf{y}\mid\boldsymbol{\Phi},\mathbf{w},\sigma_n^2)
 p(\mathbf{w}\mid\mathbf{m}_0,\mathbf{S}_0)
\,d\mathbf{w}.
$$

The convolution is Gaussian:

$$
\mathbf{y}
\sim
\mathcal{N}
\left(
\boldsymbol{\Phi}\mathbf{m}_0,
\sigma_n^2\mathbf{I}
+\boldsymbol{\Phi}\mathbf{S}_0\boldsymbol{\Phi}^{\top}
\right).
$$

For a zero-mean isotropic prior, define

$$
\mathbf{C}
=\sigma_n^2\mathbf{I}
+\sigma_p^2\boldsymbol{\Phi}\boldsymbol{\Phi}^{\top}.
$$

Then

$$
\log p(\mathbf{y})
=-\frac{1}{2}\mathbf{y}^{\top}\mathbf{C}^{-1}\mathbf{y}
-\frac{1}{2}\log|\mathbf{C}|
-\frac{n}{2}\log(2\pi).
$$

The data-fit term rewards models that explain $\mathbf{y}$. The log-determinant penalizes models that spread probability across a needlessly large range of possible datasets. This is the Bayesian Occam effect. It is a model-dependent tradeoff, not a guarantee against misspecification or overfitting hyperparameters.

We can choose prior scales, noise variance, or feature-map hyperparameters by maximizing the marginal likelihood. Since those quantities are estimated from the same data, this is often called **empirical Bayes** or **type-II maximum likelihood**. A fully Bayesian alternative places hyperpriors over them and integrates them out.

## Sequential updates

Bayes' rule makes learning recursive. After observing one point $(\boldsymbol{\phi}_{n+1},y_{n+1})$, the old posterior becomes the new prior:

$$
p(\mathbf{w}\mid\mathcal{D}_{n+1})
\propto
p(y_{n+1}\mid\mathbf{w},\boldsymbol{\phi}_{n+1})
 p(\mathbf{w}\mid\mathcal{D}_n).
$$

The precision update is rank one:

$$
\mathbf{S}_{n+1}^{-1}
=
\mathbf{S}_n^{-1}
+\frac{1}{\sigma_n^2}
\boldsymbol{\phi}_{n+1}\boldsymbol{\phi}_{n+1}^{\top}.
$$

Applying the Sherman-Morrison formula gives a covariance update without recomputing an inverse:

$$
\mathbf{S}_{n+1}
=
\mathbf{S}_n
-
\frac{
\mathbf{S}_n\boldsymbol{\phi}_{n+1}
\boldsymbol{\phi}_{n+1}^{\top}\mathbf{S}_n
}{
\sigma_n^2
+\boldsymbol{\phi}_{n+1}^{\top}
\mathbf{S}_n\boldsymbol{\phi}_{n+1}
}.
$$

Define the predictive residual and gain

$$
e_{n+1}
= y_{n+1}-\boldsymbol{\phi}_{n+1}^{\top}\mathbf{m}_n,
$$

$$
\mathbf{g}_{n+1}
=
\frac{\mathbf{S}_n\boldsymbol{\phi}_{n+1}}
{\sigma_n^2+\boldsymbol{\phi}_{n+1}^{\top}\mathbf{S}_n\boldsymbol{\phi}_{n+1}}.
$$

The posterior mean update becomes

$$
\mathbf{m}_{n+1}
=\mathbf{m}_n+\mathbf{g}_{n+1}e_{n+1}.
$$

A surprising observation causes a large residual. An input in a well-known direction receives a small gain. This is the same structure as recursive least squares and the measurement update of a Kalman filter.

The covariance update also shows why collecting a redundant point helps little. It removes uncertainty mainly along $\mathbf{S}_n\boldsymbol{\phi}_{n+1}$, the direction probed by the new feature vector.

## From basis functions to kernels

Explicit basis expansions can grow quickly. A total-degree-$P$ polynomial basis in $d$ variables has

$$
\binom{d+P}{P}
$$

features. If the estimator depends on features only through inner products, a [[kernel-methods|kernel]] can compute those inner products without constructing every coordinate.

For the zero-mean isotropic prior, define

$$
k(\mathbf{x},\mathbf{x}')
=\sigma_p^2
\boldsymbol{\phi}(\mathbf{x})^{\top}
\boldsymbol{\phi}(\mathbf{x}').
$$

The induced prior covariance over function values is exactly this kernel. Taking the function-space view leads to [[gaussian-processes]], which preserves the predictive distribution while avoiding an explicit finite weight vector.

This page retains the posterior, prediction, evidence, and recursive derivations from the original garden note, with the feature-space and uncertainty qualifications made explicit.
