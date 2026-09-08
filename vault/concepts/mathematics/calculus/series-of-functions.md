---
title: Series of Functions
type: concept
created: 2026-08-28
updated: 2026-08-28
tags: [math, theory]
status: draft
sources: ["src:baba0dabb6"]
---

# Series of Functions

Given functions $f_n: D \to \mathbb{R}$, the [[series]] built from them is

$$
\sum_{n=0}^{\infty} f_n(x)
$$

and as with [[convergent-series|numerical series]], it is defined through its partial sums, which are themselves functions:

$$
S_N(x) = \sum_{n=0}^{N} f_n(x)
$$

The series **converges pointwise** on $D$ when $(S_N(x))$ converges for every $x \in D$, and the **pointwise limit function** is $f(x) = \lim_{N \to \infty} S_N(x)$. It **converges uniformly** when the [[sequences-of-functions#uniform-convergence|sequence of partial sums converges uniformly]], so that for every $\varepsilon > 0$ there is an $N$ with

$$
|S_n(x) - f(x)| < \varepsilon \qquad \text{for all } n \geq N \text{ and all } x \in D
$$

Pointwise convergence alone is a weak conclusion. Uniform convergence is what lets the limit inherit continuity, and what licenses swapping the sum with an integral or a derivative. The question is how to check it, since the limit function is usually unknown.

## The Weierstrass M-test

The M-test answers that by replacing each function with a single number bounding it everywhere.

Suppose $f_n: D \to \mathbb{R}$ and for each $n$ there is an $M_n \geq 0$ with

$$
|f_n(x)| \leq M_n \qquad \text{for all } x \in D
$$

If the numerical series $\sum_{n=0}^{\infty} M_n$ converges, then $\sum_{n=0}^{\infty} f_n(x)$ converges uniformly **and** [[absolute-convergence|absolutely]] on $D$.

The bound $M_n$ caps how far the $n$-th function can spike anywhere on the domain. If those caps have a finite total, the series cannot run away at any point, and the same numerical tail controls every $x$ at once, which is precisely uniformity.

:::proof
For $N > M \geq 0$ the difference of two partial sums is a block, bounded by the triangle inequality and then by the caps:

$$
|S_N(x) - S_M(x)| = \left|\sum_{n=M+1}^{N} f_n(x)\right| \leq \sum_{n=M+1}^{N} |f_n(x)| \leq \sum_{n=M+1}^{N} M_n
$$

Since $\sum M_n$ converges, its tails vanish: for every $\varepsilon > 0$ there is a $K$ such that

$$
\sum_{n=M+1}^{\infty} M_n < \varepsilon \qquad \text{for all } M \geq K
$$

The final bound does not mention $x$, so one $K$ works for every point at once, and the [[sequences-of-functions#uniform-convergence|uniform Cauchy criterion]] is satisfied. Absolute convergence at each point follows from the same comparison.
:::

:::example
$$
\sum_{n=1}^{\infty} \frac{\sin(nx)}{n^2}
$$

The oscillating numerator is bounded by $1$ whatever $x$ and $n$ are, which gives the caps immediately:

$$
\left|\frac{\sin(nx)}{n^2}\right| \leq \frac{1}{n^2}
$$

Take $M_n = \frac{1}{n^2}$. The series $\sum \frac{1}{n^2}$ is a convergent $p$-series, summing to $\frac{\pi^2}{6}$, so the M-test gives uniform and absolute convergence on all of $\mathbb{R}$.

Every term is continuous, so the sum is a continuous function of $x$, which would not follow from pointwise convergence alone.
:::

## Power series

The most important series of functions are the [[power-series|power series]]:

$$
\sum_{n=0}^{\infty} c_n x^n
$$

Their [[power-series#radius-of-convergence|radius of convergence]] comes from the root test,

$$
r = \frac{1}{\displaystyle\limsup_{n \to \infty} |c_n|^{1/n}}
$$

with the convention $\frac{1}{0} = \infty$. The series converges absolutely for $|x| < r$ and diverges for $|x| > r$, and behaviour at $|x| = r$ has to be settled case by case.

The M-test adds the uniform statement. Convergence is **not** in general uniform on the whole open interval $(-r, r)$, but it is uniform on every closed interval strictly inside it. Fix $0 \leq r_0 < r$. For $|x| \leq r_0$,

$$
|c_n x^n| \leq |c_n| r_0^n
$$

and $\sum |c_n| r_0^n$ converges because $r_0$ is inside the radius. So $M_n = |c_n| r_0^n$ satisfies the M-test and the series converges uniformly on $[-r_0, r_0]$.

Since each term $c_n x^n$ is continuous and the convergence is uniform there, the sum is continuous on $[-r_0, r_0]$, and as $r_0$ can be taken as close to $r$ as desired, the sum is continuous throughout $(-r, r)$. A power series is a continuous function wherever it converges in the open interval, and polynomials are the special case where the series terminates.

:::example The exponential, sine and cosine
The [[convergence-tests#exponential-series|exponential series]] has infinite radius, since the ratio test gives

$$
\left|\frac{a_{n+1}}{a_n}\right| = \left|\frac{x^{n+1}/(n+1)!}{x^n/n!}\right| = \left|\frac{x}{n+1}\right| \longrightarrow 0
$$

for every $x$. So $\exp$ converges uniformly on every bounded interval and is continuous everywhere.

Sine and cosine are defined by their own power series,

$$
\sin(x) = \sum_{n=0}^{\infty} \frac{(-1)^n x^{2n+1}}{(2n+1)!}
\qquad\qquad
\cos(x) = \sum_{n=0}^{\infty} \frac{(-1)^n x^{2n}}{(2n)!}
$$

and the same test gives both an infinite radius, so both are continuous everywhere.
:::

## Trigonometric identities from the series

Defining $\sin$ and $\cos$ by series rather than by triangles makes their identities consequences of series manipulation, mostly of the [[double-series#cauchy-product|Cauchy product]]. Splitting the exponential series at a purely imaginary argument into even and odd powers gives the even part as $\cos$ and the odd part as $i \sin$, which is Euler's formula:

$$
\exp(ix) = \cos(x) + i\sin(x)
$$

Everything else follows from it. Replacing $x$ by $-x$ and combining with the formula above isolates each function:

$$
\sin(x) = \frac{e^{ix} - e^{-ix}}{2i}
\qquad\qquad
\cos(x) = \frac{e^{ix} + e^{-ix}}{2}
$$

from which the standard identities drop out:

- $\cos(-x) = \cos(x)$, so cosine is even, since its series has only even powers,
- $\sin(x+y) = \sin(x)\cos(y) + \cos(x)\sin(y)$,
- $\cos(x+y) = \cos(x)\cos(y) - \sin(x)\sin(y)$,
- the double-angle forms $\sin(2x) = 2\sin(x)\cos(x)$ and $\cos(2x) = \cos^2(x) - \sin^2(x)$, both the case $y = x$ of the two above,
- the Pythagorean identity $\sin^2(x) + \cos^2(x) = 1$,
- $\sin(\pi) = 0$, with $\pi$ defined as twice the smallest positive zero of $\cos$, which makes $\pi$ an output of the theory rather than an assumption.

The two addition formulas are the real and imaginary parts of the single exponential statement $e^{i(x+y)} = e^{ix}e^{iy}$, which is the functional equation of $\exp$ carried over to [[complex-numbers|complex arguments]].
