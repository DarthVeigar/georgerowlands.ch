---
title: Quadratic forms
type: concept
created: 2026-07-18
updated: 2026-07-18
tags: [linear-algebra, math, theory]
status: mature
sources: ["src:ef0b95cff0", "src:1fdfe24f55"]
---

# Quadratic forms

A **quadratic form** is a scalar-valued function

$$
q(\mathbf{x})=\mathbf{x}^\top\mathbf{A}\mathbf{x},
$$

where $\mathbf{A}\in\mathbb{R}^{n\times n}$. It combines pairs of coordinates and measures how the matrix acts in the direction $\mathbf{x}$.

For

$$
\mathbf{A}
=\begin{bmatrix}a&b\\c&d\end{bmatrix},
\qquad
\mathbf{x}=\begin{bmatrix}x\\y\end{bmatrix},
$$

expansion gives

$$
q(x,y)=ax^2+(b+c)xy+dy^2.
$$

Only the sum $b+c$ matters. This is why every real quadratic form can be represented by a symmetric matrix.

## Only the symmetric part matters

Every square matrix splits into symmetric and skew-symmetric parts:

$$
\mathbf{A}
=\underbrace{\frac{\mathbf{A}+\mathbf{A}^\top}{2}}_{\mathbf{S}}
+\underbrace{\frac{\mathbf{A}-\mathbf{A}^\top}{2}}_{\mathbf{K}}.
$$

Since $\mathbf{K}^\top=-\mathbf{K}$,

$$
\mathbf{x}^\top\mathbf{K}\mathbf{x}=0.
$$

Indeed, the scalar equals its transpose:

$$
\mathbf{x}^\top\mathbf{K}\mathbf{x}
=(\mathbf{x}^\top\mathbf{K}\mathbf{x})^\top
=\mathbf{x}^\top\mathbf{K}^\top\mathbf{x}
=-\mathbf{x}^\top\mathbf{K}\mathbf{x}.
$$

Therefore

$$
\mathbf{x}^\top\mathbf{A}\mathbf{x}
=\mathbf{x}^\top\mathbf{S}\mathbf{x}.
$$

We can assume $\mathbf{A}$ is symmetric without changing the form.

To represent

$$
q(x,y)=ax^2+2bxy+cy^2,
$$

use

$$
\mathbf{A}=\begin{bmatrix}a&b\\b&c\end{bmatrix}.
$$

The factor two in the cross term comes from the two symmetric off-diagonal contributions.

## Eigenbasis geometry

Using the symmetric [[eigendecomposition]],

$$
\mathbf{A}
=\mathbf{Q}\boldsymbol{\Lambda}\mathbf{Q}^\top.
$$

Set $\mathbf{z}=\mathbf{Q}^\top\mathbf{x}$. Since $\mathbf{Q}$ is orthogonal,

$$
q(\mathbf{x})
=\mathbf{z}^\top\boldsymbol{\Lambda}\mathbf{z}
=\sum_{i=1}^n\lambda_i z_i^2.
$$

The eigenvectors give the principal axes of the geometry, and the eigenvalues give the curvature along those axes. Cross terms appear only because the original coordinate axes are rotated relative to the eigenvectors.

In two dimensions, level sets

$$
\mathbf{x}^\top\mathbf{A}\mathbf{x}=c
$$

can be

- ellipses when both eigenvalues have the same positive sign
- hyperbolas when the eigenvalues have opposite signs
- parallel lines or other degenerate sets when an eigenvalue is zero

The next page, [[matrix-definiteness]], makes this sign classification precise.

## Rayleigh quotient

On the unit sphere, a quadratic form becomes the Rayleigh quotient:

$$
\lVert\mathbf{x}\rVert_2=1
\quad\Longrightarrow\quad
\mathbf{x}^\top\mathbf{A}\mathbf{x}
=R_{\mathbf{A}}(\mathbf{x}).
$$

For symmetric $\mathbf{A}$,

$$
\lambda_{\min}
\leq
\frac{\mathbf{x}^\top\mathbf{A}\mathbf{x}}
{\mathbf{x}^\top\mathbf{x}}
\leq
\lambda_{\max}.
$$

So the smallest and largest eigenvalues are the minimum and maximum values of the quadratic form over unit directions.

## Quadratic objectives

A general quadratic objective can be written

$$
f(\mathbf{x})
=\frac12\mathbf{x}^\top\mathbf{A}\mathbf{x}
-\mathbf{b}^\top\mathbf{x}+c,
$$

with symmetric $\mathbf{A}$. Its gradient and Hessian are

$$
\nabla f(\mathbf{x})
=\mathbf{A}\mathbf{x}-\mathbf{b},
\qquad
\nabla^2 f(\mathbf{x})=\mathbf{A}.
$$

If $\mathbf{A}$ is positive definite, the unique stationary point is the global minimum:

$$
\mathbf{x}_*=\mathbf{A}^{-1}\mathbf{b}.
$$

Completing the square makes the geometry explicit:

$$
f(\mathbf{x})
=\frac12(\mathbf{x}-\mathbf{x}_*)^\top
\mathbf{A}(\mathbf{x}-\mathbf{x}_*)
+c-\frac12\mathbf{b}^\top\mathbf{A}^{-1}\mathbf{b}.
$$

The eigenvalues of $\mathbf{A}$ determine how narrow or flat the objective is in each principal direction. Their ratio controls conditioning and therefore affects how quickly first-order optimization methods can move across the level sets.

## Least squares as a quadratic form

The squared residual in [[least-squares]] expands to

$$
\begin{aligned}
\lVert\mathbf{A}\mathbf{x}-\mathbf{b}\rVert_2^2
&=(\mathbf{A}\mathbf{x}-\mathbf{b})^\top
(\mathbf{A}\mathbf{x}-\mathbf{b})\\
&=\mathbf{x}^\top\mathbf{A}^\top\mathbf{A}\mathbf{x}
-2\mathbf{b}^\top\mathbf{A}\mathbf{x}
+\mathbf{b}^\top\mathbf{b}.
\end{aligned}
$$

Its Hessian is $2\mathbf{A}^\top\mathbf{A}$, which is always positive semidefinite and is positive definite exactly when $\mathbf{A}$ has full column rank. This explains why full column rank gives a unique least-squares coefficient vector.

## Complex quadratic forms

Over $\mathbb{C}$, the natural form is

$$
q(\mathbf{x})=\mathbf{x}^H\mathbf{A}\mathbf{x}.
$$

Hermitian $\mathbf{A}$ ensures the result is real. The spectral and definiteness results then carry over with orthogonal matrices replaced by unitary matrices.
