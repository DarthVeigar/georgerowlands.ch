---
title: Fourier Series
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [math, theory]
status: draft
sources: ["src:bec696a35e"]
---

# Fourier Series

> A [[taylor-series|Taylor series]] builds a function from its derivatives at a point. A Fourier series builds a periodic function from sines and cosines.

## Real form, period $2\pi$

Approximate a periodic $f(x)$ of period $T = 2\pi$ by a superposition of trigonometric functions:

$$
\hat{f}(x) = \frac{a_0}{2} + \sum_{n=1}^{\infty} \big(a_n \cos(nx) + b_n \sin(nx)\big)
$$

The **Fourier coefficients** are chosen to make the approximation as good as possible, and there is a formula for each:

$$
\begin{align*}
a_0 &= \frac{1}{\pi} \int_0^{2\pi} f(x)\,dx \\
a_n &= \frac{1}{\pi} \int_0^{2\pi} f(x)\cos(nx)\,dx \\
b_n &= \frac{1}{\pi} \int_0^{2\pi} f(x)\sin(nx)\,dx
\end{align*}
$$

for $n = 1, 2, 3, \ldots$

Each coefficient is an [[inner-product|inner product]] of $f$ with one basis function, because $\{1, \cos(nx), \sin(nx)\}$ are **orthogonal** on an interval of one period: the integral of any two distinct ones against each other is zero. That is the whole mechanism, and it is the same projection-onto-an-orthogonal-basis argument as in [[orthogonality|least squares]], with functions in place of vectors. The $\frac{a_0}{2}$ rather than $a_0$ in the series is bookkeeping so that one formula serves all the cosine coefficients; $\frac{a_0}{2}$ is the mean value of $f$.

### Symmetry halves the work

**Even functions**, where $f(-x) = f(x)$. The sine terms are odd and integrate to zero against an even function, so every $b_n$ vanishes:

$$
\hat{f}(x) = \frac{a_0}{2} + \sum_{n=1}^{\infty} a_n \cos(nx)
$$

**Odd functions**, where $f(-x) = -f(x)$. Symmetrically, every $a_n$ vanishes, including $a_0$:

$$
\hat{f}(x) = \sum_{n=1}^{\infty} b_n \sin(nx)
$$

Checking the symmetry before computing anything saves half the integrals.

:::example The square wave
A square wave of period $2\pi$:

$$
f(x) = \begin{cases}
1 & 0 \leq x \leq \pi \\
-1 & \pi < x < 2\pi
\end{cases}
$$

It is odd, so only the $b_n$ are needed, and the integral splits at the jump:

$$
\begin{align*}
b_n &= \frac{1}{\pi} \int_0^{2\pi} f(x)\sin(nx)\,dx \\
&= \frac{1}{\pi}\left[\int_0^{\pi} \sin(nx)\,dx + \int_{\pi}^{2\pi} (-1)\sin(nx)\,dx\right]
\end{align*}
$$

Evaluating both pieces with $\int \sin(nx)\,dx = -\frac{\cos(nx)}{n}$,

$$
\int_0^{\pi}\sin(nx)\,dx = \frac{1 - (-1)^n}{n}, \qquad \int_{\pi}^{2\pi}\sin(nx)\,dx = \frac{(-1)^n - 1}{n}
$$

so that

$$
b_n = \frac{1}{\pi}\cdot\frac{2\big(1 - (-1)^n\big)}{n} = \begin{cases}
\dfrac{4}{n\pi} & n \text{ odd} \\[6pt]
0 & n \text{ even}
\end{cases}
$$

and the series is

$$
\hat{f}(x) = \frac{4}{\pi}\left(\sin x + \frac{\sin 3x}{3} + \frac{\sin 5x}{5} + \cdots\right)
$$

Only odd harmonics survive, and their amplitudes decay like $1/n$. That slow decay is the signature of a **jump discontinuity**: a smoother function's coefficients fall off faster, and the rate of decay is a direct measure of smoothness. It is also why truncating this series overshoots near the jump, the Gibbs phenomenon.
:::

## Arbitrary period

Periods are not always $2\pi$. Writing $T = \frac{2\pi}{\omega_0}$, where $\omega_0$ is the **angular frequency**, the series becomes

$$
\hat{f}(x) = \frac{a_0}{2} + \sum_{n=1}^{\infty} \big(a_n \cos(n\omega_0 x) + b_n \sin(n\omega_0 x)\big)
$$

with coefficients

$$
\begin{align*}
a_0 &= \frac{2}{T} \int_{(T)} f(x)\,dx \\
a_n &= \frac{2}{T} \int_{(T)} f(x)\cos(n\omega_0 x)\,dx \\
b_n &= \frac{2}{T} \int_{(T)} f(x)\sin(n\omega_0 x)\,dx
\end{align*}
$$

The notation $\int_{(T)}$ means over any interval of length exactly one period; which one does not matter, since the integrand is periodic.

## Complex form

Euler's formula compresses all of this. Since

$$
\cos(nx) = \frac{1}{2}\left(e^{inx} + e^{-inx}\right), \qquad \sin(nx) = \frac{1}{2i}\left(e^{inx} - e^{-inx}\right)
$$

the sine and cosine families merge into a single family of complex exponentials indexed by **positive and negative** $n$:

$$
\hat{f}(x) = \sum_{n=-\infty}^{\infty} c_n e^{inx}, \qquad c_n = \frac{1}{2\pi}\int_0^{2\pi} f(x)\, e^{-inx}\,dx
$$

for $n = 0, \pm 1, \pm 2, \ldots$, and for general period $T$,

$$
\hat{f}(x) = \sum_{n=-\infty}^{\infty} c_n e^{in\omega_0 x}, \qquad c_n = \frac{1}{T}\int_0^{T} f(x)\, e^{-in\omega_0 x}\,dx
$$

One formula instead of three, one sum instead of two, and the orthogonality becomes the single clean statement that $\int_0^{2\pi} e^{i(n-m)x}dx$ is $2\pi$ when $n = m$ and zero otherwise. This is the form everything downstream uses: the discrete Fourier transform, the FFT, and the sinusoidal position encodings in transformers.

:::warning The source's Euler identity for sine is wrong
It writes $\sin(nx) = \frac{1}{2}i\left(e^{inx} + e^{-inx}\right)$, which has a plus where there must be a minus and $\frac{i}{2}$ where the factor is $\frac{1}{2i} = -\frac{i}{2}$. As written the expression equals $i\cos(nx)$, not $\sin(nx)$.

The correct identity is $\sin(nx) = \frac{1}{2i}\left(e^{inx} - e^{-inx}\right)$. It is the difference, not the sum, that isolates the odd part.
:::

### Converting between the two

$$
c_0 = \frac{1}{2}a_0, \qquad c_n = \frac{1}{2}(a_n - i b_n), \qquad c_{-n} = \frac{1}{2}(a_n + i b_n)
$$

and back,

$$
a_0 = 2c_0, \qquad a_n = c_n + c_{-n}, \qquad b_n = i(c_n - c_{-n})
$$

The pairing $c_n$ with $c_{-n}$ as complex conjugates is what makes the complex series produce a real function: the imaginary parts of the $\pm n$ terms cancel.

:::note Translated, and one figure that does not match its text
This source is written in German; the exposition above is translated. Its **Simpson's rule** counterpart on [[numerical-integration]] is likewise German.

The figure it supplies for the square wave shows a **rectangular pulse train**, an amplitude-$A$ pulse of width $\tau$ repeating with period $T$ and zero in between, not the $\pm 1$ square wave the accompanying formula defines. The two are different functions with different coefficients, so the figure is not reproduced here; the worked calculation above is for the function the text actually defines, and the source leaves that calculation at the split integral without finishing it.
:::
