---
title: Vector Sequences
type: concept
created: 2026-08-28
updated: 2026-08-28
tags: [math, linear-algebra, theory]
status: draft
sources: ["src:cc7fff6321"]
---

# Vector Sequences

Everything so far concerned sequences of real numbers, or **real sequences**. Nothing forces the terms to be numbers, and the case that matters next is a sequence of [[vectors|vectors]], a **vector sequence** in $\mathbb{R}^d$:

$$
\mathbf{a}:\ \mathbb{N} \to \mathbb{R}^d,
\qquad
n \mapsto \mathbf{a}_n = (a_{n1}, a_{n2}, \dots, a_{nd})
\quad \text{with } a_{ni} \in \mathbb{R}
$$

The definition of a limit transfers unchanged except for how distance is measured. The absolute value $|a_n - L|$ was only ever measuring the gap between a term and the limit, so replacing it with the norm gives the definition in $\mathbb{R}^d$. A vector sequence converges to $\mathbf{L} \in \mathbb{R}^d$ when

$$
\forall \varepsilon > 0,\ \exists N_\varepsilon \in \mathbb{N} \ \text{ such that }\ \forall n \geq N_\varepsilon: \lVert \mathbf{a}_n - \mathbf{L} \rVert < \varepsilon
$$

The $\varepsilon$-neighbourhood is now a ball rather than a strip, and as with real sequences the limit is unique.

## Convergence is componentwise

Working in $d$ dimensions sounds harder than working in one, and it is not. A vector sequence converges exactly when each of its coordinate sequences converges, and its limit is assembled from theirs.

Laying the terms out as a $d \times n$ array, with each row $i$ collecting the $i$-th coordinate across all terms, makes each row a real sequence in its own right. The two statements below are equivalent:

1. $\lim_{n \to \infty} \mathbf{a}_n = \mathbf{L}$ where $\mathbf{L} = (l_1, \dots, l_d)$,
2. $\lim_{n \to \infty} a_{n,i} = l_i$ for every $i = 1, \dots, d$.

So a $d$-dimensional limit is $d$ one-dimensional limits, and the whole apparatus of [[limit-laws|limit laws]] applies coordinate by coordinate.

:::example
$$
\mathbf{a}_n = \left(\frac{1}{n},\ 1 + \frac{1}{n},\ \left(1 + \frac{1}{n}\right)^2\right), \qquad n \geq 1
$$

Reading off the coordinates one at a time, the first is the harmonic sequence

$$
(a_{n,1})_{n \geq 1} = \left(1, \frac{1}{2}, \frac{1}{3}, \dots\right) \longrightarrow 0
$$

the second tends to $1 + 0 = 1$ by the sum law, and the third tends to $1^2 = 1$ by the power law, the exponent being a fixed $2$ rather than $n$. Assembling them:

$$
\lim_{n \to \infty} \mathbf{a}_n = \left(\lim_{n \to \infty} a_{n,1},\ \lim_{n \to \infty} a_{n,2},\ \lim_{n \to \infty} a_{n,3}\right) = (0, 1, 1)
$$

A single bad coordinate is enough to spoil convergence. For

$$
\mathbf{a}_n = \left(\frac{1}{n},\ (-1)^n,\ n\right)
$$

the first coordinate converges, the second oscillates and the third diverges, so the vector sequence diverges.
:::

The arithmetic laws carry over as well. For convergent vector sequences $(\mathbf{a}_n)$ and $(\mathbf{b}_n)$ and a constant $c \in \mathbb{R}$:

$$
\begin{align*}
\lim_{n \to \infty} (\mathbf{a}_n \pm \mathbf{b}_n) &= \lim_{n \to \infty} \mathbf{a}_n \pm \lim_{n \to \infty} \mathbf{b}_n \\
\lim_{n \to \infty} (c\,\mathbf{a}_n) &= c \lim_{n \to \infty} \mathbf{a}_n
\end{align*}
$$

Both follow from the componentwise characterisation, since addition and scaling of vectors are themselves defined componentwise.

## Bounded vector sequences

A real sequence is bounded when it stays inside an interval $[l, u]$. In $\mathbb{R}^d$ there is no natural interval, so the norm does the work: a vector sequence is **bounded** when there is a single real $R > 0$ with

$$
\lVert \mathbf{a}_n \rVert \leq R \qquad \text{for all } n \in \mathbb{N}
$$

The bound is a scalar, not a vector. It confines the whole sequence to a ball of radius $R$ around the origin.

:::example
$$
\mathbf{a}_n = \left(\frac{1}{n},\ \sin(n)\right), \qquad n \geq 1
$$

The first coordinate tends to $0$ and the second oscillates in $[-1, 1]$, so the sequence should be bounded. The norm confirms it:

$$
\lVert \mathbf{a}_n \rVert = \sqrt{\left(\frac{1}{n}\right)^2 + \sin^2(n)} \leq \sqrt{1 + 1} = \sqrt 2 \qquad \text{for all } n \geq 1
$$

An unbounded example needs only one escaping coordinate:

$$
\mathbf{a}_n = \left(n,\ (-1)^n\right)
\qquad\Longrightarrow\qquad
\lVert \mathbf{a}_n \rVert = \sqrt{n^2 + 1} \geq n \longrightarrow \infty
$$
:::

Because boundedness is available, the [[cauchy-sequences|Cauchy criterion and the Bolzano-Weierstrass theorem]] both carry over to vector sequences unchanged. [[monotone-convergence|Monotone convergence]] does not. It depends on an order relation, and $\mathbb{R}^d$ has no natural order for $d > 1$, so "monotonic" has no meaning to appeal to.

## Complex sequences

A sequence of [[complex-numbers|complex numbers]] is the case $d = 2$ in disguise, since $\mathbb{C}$ is $\mathbb{R}^2$ with a multiplication attached, and the modulus $|z|$ is the Euclidean norm. Convergence is therefore componentwise in the real and imaginary parts, and the extra structure gives rules the real case has no analogue for.

For $z_n \to z$ and $w_n \to w$:

1. $\lim_{n \to \infty} \overline{z_n} = \overline{z}$, conjugation passes through the limit,
2. $\lim_{n \to \infty} |z_n| = |z|$, so does the modulus,
3. $\lim_{n \to \infty} (z_n + w_n) = z + w$,
4. $\lim_{n \to \infty} (z_n w_n) = zw$,
5. $\lim_{n \to \infty} \frac{z_n}{w_n} = \frac{z}{w}$, provided $w \neq 0$ and $w_n \neq 0$ for all sufficiently large $n$.

:::example
$$
\lim_{n \to \infty} \left(\frac{n^2 + 2}{n^3 + 1} + i\,\frac{n^3 + 2n + 1}{n^3 + n + 1}\right)
$$

Real and imaginary parts are handled separately. The real part has a numerator of lower degree than its denominator, so it tends to $0$. The imaginary part has matching degrees, so it tends to the ratio of leading coefficients, $1$. The limit is therefore

$$
0 + i \cdot 1 = i
$$
:::
