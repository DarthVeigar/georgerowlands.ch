---
title: Matrix definiteness
type: concept
created: 2026-07-18
updated: 2026-07-18
tags: [linear-algebra, math, optimization]
status: mature
sources: ["src:fbe081b375", "src:1fdfe24f55"]
---

# Matrix definiteness

**Definiteness** classifies a symmetric matrix by the signs of its [[quadratic-forms|quadratic form]]

$$
q(\mathbf{x})=\mathbf{x}^\top\mathbf{A}\mathbf{x}.
$$

For a real symmetric matrix $\mathbf{A}$:

- **positive definite**, written $\mathbf{A}\succ0$, means $q(\mathbf{x})>0$ for every $\mathbf{x}\ne\mathbf{0}$
- **positive semidefinite**, written $\mathbf{A}\succeq0$, means $q(\mathbf{x})\geq0$ for every $\mathbf{x}$
- **negative definite**, written $\mathbf{A}\prec0$, means $q(\mathbf{x})<0$ for every $\mathbf{x}\ne\mathbf{0}$
- **negative semidefinite**, written $\mathbf{A}\preceq0$, means $q(\mathbf{x})\leq0$ for every $\mathbf{x}$
- **indefinite** means the form is positive in some directions and negative in others

The word *semi* allows flat nonzero directions where the quadratic form equals zero.

For a nonsymmetric real matrix, the quadratic form depends only on

$$
\frac{\mathbf{A}+\mathbf{A}^\top}{2}.
$$

Definiteness is therefore normally stated for symmetric matrices. Over $\mathbb{C}$, replace symmetry and transpose by Hermitian symmetry and conjugate transpose.

## Eigenvalue test

The [[eigendecomposition#spectral-theorem|spectral theorem]] gives

$$
\mathbf{A}
=\mathbf{Q}\boldsymbol{\Lambda}\mathbf{Q}^\top.
$$

Writing $\mathbf{z}=\mathbf{Q}^\top\mathbf{x}$,

$$
\mathbf{x}^\top\mathbf{A}\mathbf{x}
=\sum_{i=1}^n\lambda_i z_i^2.
$$

The classification can therefore be read directly from the eigenvalues:

$$
\begin{array}{c|c}
\text{Class}&\text{Eigenvalues}\\ \hline
\mathbf{A}\succ0&\lambda_i>0\text{ for all }i\\
\mathbf{A}\succeq0&\lambda_i\geq0\text{ for all }i\\
\mathbf{A}\prec0&\lambda_i<0\text{ for all }i\\
\mathbf{A}\preceq0&\lambda_i\leq0\text{ for all }i\\
\text{indefinite}&\text{at least one positive and one negative}
\end{array}
$$

Thus a positive-definite matrix is invertible, while a positive-semidefinite matrix may be singular. A symmetric matrix with no zero eigenvalues can still be indefinite if its eigenvalues have mixed signs.

The Rayleigh quotient gives an equivalent directional test:

$$
\lambda_{\min}
=\min_{\mathbf{x}\ne\mathbf{0}}
\frac{\mathbf{x}^\top\mathbf{A}\mathbf{x}}
{\mathbf{x}^\top\mathbf{x}},
\qquad
\lambda_{\max}
=\max_{\mathbf{x}\ne\mathbf{0}}
\frac{\mathbf{x}^\top\mathbf{A}\mathbf{x}}
{\mathbf{x}^\top\mathbf{x}}.
$$

So $\mathbf{A}\succ0$ exactly when $\lambda_{\min}>0$.

## Geometry

For $\mathbf{A}\succ0$, the level set

$$
\mathbf{x}^\top\mathbf{A}\mathbf{x}=1
$$

is an ellipsoid. Its principal axes are the eigenvectors. Along a unit eigenvector $\mathbf{q}_i$, a point $t\mathbf{q}_i$ lies on the level set when

$$
\lambda_i t^2=1,
$$

so the corresponding semi-axis length is

$$
\frac{1}{\sqrt{\lambda_i}}.
$$

Large eigenvalues produce narrow directions and small positive eigenvalues produce long, flat directions. The ratio

$$
\kappa_2(\mathbf{A})
=\frac{\lambda_{\max}}{\lambda_{\min}}
$$

measures this anisotropy for a symmetric positive-definite matrix.

Positive-semidefinite forms can have cylindrical or flattened level sets because zero-eigenvalue directions cost nothing. Indefinite forms have saddle geometry because moving along different eigenvectors changes the sign.

![Positive-definite contours close into ellipses, semidefinite contours stay flat in one direction, and indefinite contours split by sign. Dashed orange branches mark negative levels.|760](../../../assets/matrix-definiteness/quadratic-form-level-sets.png)

## Gram matrices

For any $\mathbf{B}\in\mathbb{R}^{m\times n}$, the matrix

$$
\mathbf{G}=\mathbf{B}^\top\mathbf{B}
$$

is a **Gram matrix**. Its entries are pairwise inner products of the columns:

$$
g_{ij}=\mathbf{b}_i^\top\mathbf{b}_j.
$$

It is symmetric and positive semidefinite because

$$
\mathbf{x}^\top\mathbf{G}\mathbf{x}
=\mathbf{x}^\top\mathbf{B}^\top\mathbf{B}\mathbf{x}
=\lVert\mathbf{B}\mathbf{x}\rVert_2^2
\geq0.
$$

Moreover,

$$
N(\mathbf{B}^\top\mathbf{B})=N(\mathbf{B}),
$$

so

$$
\operatorname{rank}(\mathbf{B}^\top\mathbf{B})
=\operatorname{rank}(\mathbf{B}).
$$

The Gram matrix is positive definite exactly when $\mathbf{B}$ has full column rank:

$$
\mathbf{B}^\top\mathbf{B}\succ0
\quad\Longleftrightarrow\quad
N(\mathbf{B})=\{\mathbf{0}\}.
$$

Likewise, $\mathbf{B}\mathbf{B}^\top$ is the row Gram matrix. It is positive definite exactly when $\mathbf{B}$ has full row rank.

The nonzero eigenvalues of $\mathbf{B}^\top\mathbf{B}$ and $\mathbf{B}\mathbf{B}^\top$ are the squared singular values of $\mathbf{B}$. This links Gram matrices to [[singular-value-decomposition]].

## Principal-minor tests

For a real symmetric matrix, **Sylvester's criterion** says

$$
\mathbf{A}\succ0
$$

if and only if all **leading principal minors** are positive:

$$
\det(\mathbf{A}_{1:k,1:k})>0
\quad\text{for }k=1,\ldots,n.
$$

For a $2\times2$ symmetric matrix

$$
\mathbf{A}
=\begin{bmatrix}a&b\\b&c\end{bmatrix},
$$

positive definiteness is equivalent to

$$
a>0
\quad\text{and}\quad
ac-b^2>0.
$$

Positive semidefiniteness requires **all principal minors**, not only the leading ones, to be nonnegative. For the $2\times2$ case this becomes

$$
a\geq0,
\qquad
c\geq0,
\qquad
ac-b^2\geq0.
$$

The leading-minor shortcut does not extend from positive definiteness to semidefiniteness without this change.

## Optimization

For

$$
f(\mathbf{x})
=\frac12\mathbf{x}^\top\mathbf{A}\mathbf{x}
-\mathbf{b}^\top\mathbf{x}+c,
$$

the Hessian is $\mathbf{A}$. Its definiteness determines the shape:

- $\mathbf{A}\succ0$ gives a strictly convex quadratic and one global minimum
- $\mathbf{A}\succeq0$ gives a convex quadratic, possibly with flat directions and multiple minimizers
- $\mathbf{A}\prec0$ gives a strictly concave quadratic and one global maximum
- an indefinite $\mathbf{A}$ gives a saddle

For a twice-differentiable nonquadratic function, a positive-definite Hessian at a stationary point is a sufficient local-minimum test. A positive-semidefinite Hessian is necessary for a local minimum under standard smoothness assumptions, but is not by itself sufficient because higher-order terms can decide the outcome.

In least squares, the Hessian is

$$
2\mathbf{A}^\top\mathbf{A}\succeq0.
$$

It becomes positive definite precisely when the design matrix has full column rank. Ridge regularization replaces it by

$$
2(\mathbf{A}^\top\mathbf{A}+\lambda\mathbf{I})\succ0
$$

for every $\lambda>0$, which removes flat coefficient directions.

## Factorization tests

A real symmetric matrix is positive definite if and only if it has a [[cholesky-decomposition]]

$$
\mathbf{A}=\mathbf{L}\mathbf{L}^\top
$$

with a real lower-triangular $\mathbf{L}$ whose diagonal is positive. Successful Cholesky factorization is therefore both a computational tool and a definiteness test.

A positive-semidefinite matrix also has a square-root factorization

$$
\mathbf{A}=\mathbf{B}\mathbf{B}^\top,
$$

but $\mathbf{B}$ may be rectangular or rank deficient. Standard unpivoted Cholesky can encounter a zero pivot and needs extra care in this case.
