---
title: Complex linear algebra
type: concept
created: 2026-07-18
updated: 2026-07-18
tags: [linear-algebra, math, theory]
status: mature
sources: ["src:02a06ec5de"]
---

# Complex linear algebra

Complex numbers extend the real line with a number $i$ satisfying

$$
i^2=-1.
$$

Every complex number has the form

$$
z=a+bi,
\qquad a,b\in\mathbb{R}.
$$

Its real and imaginary parts are $\operatorname{Re}(z)=a$ and $\operatorname{Im}(z)=b$. Its **complex conjugate** reverses the sign of the imaginary part:

$$
\overline{z}=a-bi.
$$

Multiplying a number by its conjugate produces a nonnegative real value:

$$
z\overline{z}=a^2+b^2.
$$

The complex magnitude is therefore

$$
|z|=\sqrt{z\overline{z}}=\sqrt{a^2+b^2}.
$$

Geometrically, $a+bi$ is the point $(a,b)$ in the complex plane. In polar form,

$$
z=r e^{i\theta},
$$

where $r=|z|$ and $\theta$ is its angle. Multiplication multiplies magnitudes and adds angles, which is why complex eigenvalues naturally encode simultaneous scaling and rotation.

## Complex vectors

A complex vector belongs to

$$
\mathbf{x}\in\mathbb{C}^n,
$$

so each component may have a real and imaginary part. Its conjugate is taken entrywise. The **conjugate transpose**, also called the Hermitian transpose, is

$$
\mathbf{x}^H=\overline{\mathbf{x}}^\top.
$$

For example,

$$
\mathbf{x}
=\begin{bmatrix}1+i\\2-3i\end{bmatrix}
\quad\Longrightarrow\quad
\mathbf{x}^H
=\begin{bmatrix}1-i&2+3i\end{bmatrix}.
$$

The complex [[inner-product|inner product]] is

$$
\langle\mathbf{x},\mathbf{y}\rangle
=\mathbf{x}^H\mathbf{y}
=\sum_{j=1}^n\overline{x_j}y_j.
$$

Under this convention it is conjugate-linear in its first argument and linear in its second:

$$
\langle c\mathbf{x},\mathbf{y}\rangle
=\overline{c}\langle\mathbf{x},\mathbf{y}\rangle,
\qquad
\langle\mathbf{x},c\mathbf{y}\rangle
=c\langle\mathbf{x},\mathbf{y}\rangle.
$$

It also has conjugate symmetry:

$$
\langle\mathbf{x},\mathbf{y}\rangle
=\overline{\langle\mathbf{y},\mathbf{x}\rangle}.
$$

The conjugate is essential because it makes the squared norm real and nonnegative:

$$
\lVert\mathbf{x}\rVert_2^2
=\mathbf{x}^H\mathbf{x}
=\sum_{j=1}^n|x_j|^2.
$$

Using $\mathbf{x}^\top\mathbf{x}$ instead could give zero or a negative or complex number for a nonzero complex vector. For instance, $(1,i)^\top(1,i)=1+i^2=0$, while its Hermitian squared norm is $2$.

Two complex vectors are orthogonal when

$$
\mathbf{x}^H\mathbf{y}=0.
$$

All the real-space ideas in [[orthogonality]] then carry over with transposes replaced by conjugate transposes.

## Complex matrices

For $\mathbf{A}\in\mathbb{C}^{m\times n}$,

$$
\mathbf{A}^H=\overline{\mathbf{A}}^\top.
$$

The operation reverses products:

$$
(\mathbf{A}\mathbf{B})^H
=\mathbf{B}^H\mathbf{A}^H,
$$

and satisfies

$$
(\mathbf{A}^H)^H=\mathbf{A}.
$$

The complex analogues of symmetric and orthogonal matrices have their own names.

### Hermitian matrices

A square matrix is **Hermitian** when

$$
\mathbf{A}^H=\mathbf{A}.
$$

Its diagonal entries are real. More importantly, every Hermitian matrix has real eigenvalues and an orthonormal basis of eigenvectors. It therefore has a unitary eigendecomposition

$$
\mathbf{A}=\mathbf{U}\boldsymbol{\Lambda}\mathbf{U}^H,
$$

with real diagonal $\boldsymbol{\Lambda}$. Real symmetric matrices are precisely the real-valued special case.

A matrix is **skew-Hermitian** when $\mathbf{A}^H=-\mathbf{A}$. Its eigenvalues are purely imaginary or zero.

### Unitary matrices

A square matrix is **unitary** when

$$
\mathbf{U}^H\mathbf{U}
=\mathbf{U}\mathbf{U}^H
=\mathbf{I}.
$$

Thus

$$
\mathbf{U}^{-1}=\mathbf{U}^H.
$$

Unitary transformations preserve complex inner products and norms:

$$
\langle\mathbf{U}\mathbf{x},\mathbf{U}\mathbf{y}\rangle
=\mathbf{x}^H\mathbf{U}^H\mathbf{U}\mathbf{y}
=\langle\mathbf{x},\mathbf{y}\rangle.
$$

Real orthogonal matrices are the real-valued special case. Every eigenvalue $\lambda$ of a unitary matrix satisfies

$$
|\lambda|=1.
$$

The eigenvalues can therefore be complex phases such as $e^{i\theta}$, not only $1$ and $-1$.

## Complex eigenpairs of real matrices

A real matrix can have no real eigenvectors while still having complex eigenvectors. The $90^\circ$ rotation

$$
\mathbf{R}
=\begin{bmatrix}0&-1\\1&0\end{bmatrix}
$$

has characteristic polynomial

$$
\det(\mathbf{R}-\lambda\mathbf{I})
=\lambda^2+1,
$$

so its eigenvalues are $i$ and $-i$. Over the real plane, no nonzero vector keeps its direction under a quarter turn. Over $\mathbb{C}^2$, the eigenvectors encode the rotating motion.

If a real matrix satisfies

$$
\mathbf{A}\mathbf{v}=\lambda\mathbf{v},
$$

then conjugating gives

$$
\mathbf{A}\overline{\mathbf{v}}
=\overline{\lambda}\,\overline{\mathbf{v}}.
$$

Complex eigenvalues of real matrices therefore occur in conjugate pairs. Their product is real, which is consistent with the matrix having a real [[determinant]].

## Positive definiteness over complex vectors

For complex matrices, a quadratic form uses the conjugate transpose:

$$
\mathbf{x}^H\mathbf{A}\mathbf{x}.
$$

A Hermitian matrix is positive definite when

$$
\mathbf{x}^H\mathbf{A}\mathbf{x}>0
\quad\text{for every }\mathbf{x}\ne\mathbf{0}.
$$

Hermitian symmetry ensures this quantity is real. This is the complex version of [[matrix-definiteness]] and is the setting in which eigenvalue tests and Cholesky factorization continue to hold.
