---
title: Least squares
type: concept
created: 2026-07-18
updated: 2026-07-18
tags: [linear-algebra, math, optimization]
status: mature
sources: ["src:94a7e04a88"]
---

# Least squares

A system $\mathbf{A}\mathbf{x}=\mathbf{b}$ is inconsistent when $\mathbf{b}$ lies outside the column space of $\mathbf{A}$. **Least squares** replaces exact equality by the closest attainable output:

$$
\hat{\mathbf{x}}
\in\operatorname*{arg\,min}_{\mathbf{x}\in\mathbb{R}^n}
\lVert\mathbf{A}\mathbf{x}-\mathbf{b}\rVert_2^2.
$$

The fitted vector

$$
\hat{\mathbf{b}}=\mathbf{A}\hat{\mathbf{x}}
$$

is the [[orthogonal-projections|orthogonal projection]] of $\mathbf{b}$ onto $C(\mathbf{A})$. The residual

$$
\mathbf{e}=\mathbf{b}-\hat{\mathbf{b}}
$$

is perpendicular to every column of $\mathbf{A}$:

$$
\mathbf{A}^\top\mathbf{e}=\mathbf{0}.
$$

![Least squares chooses the point in the column space closest to the target vector.|560](../../../assets/least-squares/least-squares.png)

This geometry separates two objects that are easy to confuse. The coefficient vector $\hat{\mathbf{x}}$ lives in $\mathbb{R}^n$. The fitted vector $\mathbf{A}\hat{\mathbf{x}}$ and target $\mathbf{b}$ live in $\mathbb{R}^m$.

## Normal equations

The orthogonality condition gives

$$
\mathbf{A}^\top(\mathbf{b}-\mathbf{A}\hat{\mathbf{x}})=\mathbf{0},
$$

or

$$
\mathbf{A}^\top\mathbf{A}\hat{\mathbf{x}}
=\mathbf{A}^\top\mathbf{b}.
$$

These are the **normal equations**. The same result follows by differentiating

$$
f(\mathbf{x})
=\lVert\mathbf{A}\mathbf{x}-\mathbf{b}\rVert_2^2
=(\mathbf{A}\mathbf{x}-\mathbf{b})^\top
(\mathbf{A}\mathbf{x}-\mathbf{b}),
$$

since

$$
\nabla f(\mathbf{x})
=2\mathbf{A}^\top(\mathbf{A}\mathbf{x}-\mathbf{b}).
$$

Setting the gradient to zero gives the same equations.

Least-squares minimizers **always exist** in finite dimensions because the column space is closed and every vector has a projection onto it. What rank determines is whether the coefficient vector is unique.

## Full column rank

If $\mathbf{A}\in\mathbb{R}^{m\times n}$ has full column rank $n$, then $\mathbf{A}^\top\mathbf{A}$ is positive definite and invertible. There is one minimizer:

$$
\hat{\mathbf{x}}
=(\mathbf{A}^\top\mathbf{A})^{-1}\mathbf{A}^\top\mathbf{b}.
$$

The fitted vector is

$$
\hat{\mathbf{b}}
=\mathbf{A}(\mathbf{A}^\top\mathbf{A})^{-1}
\mathbf{A}^\top\mathbf{b}.
$$

This expression is mathematically useful, but explicitly forming $(\mathbf{A}^\top\mathbf{A})^{-1}$ is usually not the preferred numerical method. Forming $\mathbf{A}^\top\mathbf{A}$ squares the 2-norm condition number:

$$
\kappa_2(\mathbf{A}^\top\mathbf{A})=\kappa_2(\mathbf{A})^2.
$$

A [[qr-decomposition]] avoids that amplification, while the [[singular-value-decomposition]] is the most revealing method when rank deficiency or ill-conditioning matters.

## Rank-deficient systems

If the columns are dependent, the fitted vector remains unique but its coefficients may not be. Every minimizer has the form

$$
\mathbf{x}
=\mathbf{A}^\dagger\mathbf{b}
+\mathbf{z},
\qquad
\mathbf{z}\in N(\mathbf{A}),
$$

where $\mathbf{A}^\dagger$ is the [[moore-penrose-pseudoinverse]]. Adding a null-space vector does not change the fit because $\mathbf{A}\mathbf{z}=\mathbf{0}$.

Among all minimizers, the pseudoinverse selects

$$
\hat{\mathbf{x}}_{\min}=\mathbf{A}^\dagger\mathbf{b},
$$

the unique one with minimum Euclidean norm. It lies in $R(\mathbf{A})=N(\mathbf{A})^\perp$, so every other minimizer adds an orthogonal null-space component and must be at least as long.

## Fitting a line

Suppose the data points are $(t_i,y_i)$ and we want a line

$$
y\approx\beta_0+\beta_1t.
$$

For $m$ observations, write

$$
\mathbf{A}
=\begin{bmatrix}
1&t_1\\
1&t_2\\
\vdots&\vdots\\
1&t_m
\end{bmatrix},
\qquad
\boldsymbol{\beta}
=\begin{bmatrix}\beta_0\\\beta_1\end{bmatrix},
\qquad
\mathbf{y}
=\begin{bmatrix}y_1\\y_2\\\vdots\\y_m\end{bmatrix}.
$$

Then $\mathbf{A}\boldsymbol{\beta}$ contains the predicted values and

$$
\hat{\boldsymbol{\beta}}
\in\operatorname*{arg\,min}_{\boldsymbol{\beta}}
\sum_{i=1}^m
(\beta_0+\beta_1t_i-y_i)^2.
$$

When the $t_i$ are not all equal, the two columns of $\mathbf{A}$ are independent and the solution is unique.

:::example Three points
Fit a line to $(0,1)$, $(1,2)$, and $(2,2)$. Then

$$
\mathbf{A}
=\begin{bmatrix}1&0\\1&1\\1&2\end{bmatrix},
\qquad
\mathbf{y}=\begin{bmatrix}1\\2\\2\end{bmatrix}.
$$

The normal equations are

$$
\begin{bmatrix}3&3\\3&5\end{bmatrix}
\begin{bmatrix}\beta_0\\\beta_1\end{bmatrix}
=\begin{bmatrix}5\\6\end{bmatrix},
$$

which give

$$
\hat\beta_0=\frac{7}{6},
\qquad
\hat\beta_1=\frac12.
$$

The fitted values are $(7/6,5/3,13/6)$ and their residuals sum to zero because the constant column is in the design matrix.
:::

## Fitting a parabola

The same method fits models that are nonlinear in the input but linear in their coefficients. For

$$
y\approx\beta_0+\beta_1t+\beta_2t^2,
$$

use the design matrix

$$
\mathbf{A}
=\begin{bmatrix}
1&t_1&t_1^2\\
1&t_2&t_2^2\\
\vdots&\vdots&\vdots\\
1&t_m&t_m^2
\end{bmatrix}.
$$

Least squares then solves for $(\beta_0,\beta_1,\beta_2)$ exactly as before. Polynomial fitting is still a linear least-squares problem because the unknown coefficients enter linearly. High powers can make this monomial basis ill-conditioned, so rescaling the inputs or using a better polynomial basis can matter numerically.

## Ridge-regularized least squares

When coefficients are unstable or a smaller solution is preferred, ridge regression solves

$$
\operatorname*{minimize}_{\mathbf{x}}
\left(
\lVert\mathbf{A}\mathbf{x}-\mathbf{b}\rVert_2^2
+\lambda\lVert\mathbf{x}\rVert_2^2
\right),
\qquad \lambda>0.
$$

Its first-order condition is

$$
(\mathbf{A}^\top\mathbf{A}+\lambda\mathbf{I})\hat{\mathbf{x}}
=\mathbf{A}^\top\mathbf{b}.
$$

The regularizer changes the problem rather than making the original columns independent. Adding $\lambda\mathbf{I}$ makes the coefficient matrix of the new normal equations positive definite, even if $\mathbf{A}$ is rank deficient. In the singular-vector basis it shrinks component $i$ by

$$
\frac{\sigma_i}{\sigma_i^2+\lambda}
$$

instead of applying the potentially large reciprocal $1/\sigma_i$. This connects regularization directly to the spectrum discussed in [[singular-value-decomposition]].

## Reading the result

Least squares guarantees the smallest residual norm within the chosen model space. It does not guarantee that the model is appropriate, that future predictions are accurate, or that the coefficients have a causal interpretation. A small residual can coexist with poor generalization, and a large residual may reveal that the column space cannot express important structure in the target.
