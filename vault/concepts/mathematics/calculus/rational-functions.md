---
title: Rational Functions
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [math, theory]
status: draft
sources: ["src:9320f193b0"]
---

# Rational Functions

> Factor the top and the bottom, cancel, and every feature of the function is visible in what is left.

## Polynomials

A function $f: \mathbb{R} \to \mathbb{R}$ of the form

$$
f(x) = a_n x^n + a_{n-1}x^{n-1} + \cdots + a_1 x + a_0
$$

with $a_n \neq 0$ is a **polynomial of degree $n$**, and the real numbers $a_0, \ldots, a_n$ are its **coefficients**.

:::example
$f_1(x) = x^3 - x + 2$ has degree $3$. $f_2(x) = 2x^7 - 4x^5 + x^2 - 3x + 2$ has degree $7$.
:::

The **fundamental theorem of algebra** says that a polynomial of degree $n$ has exactly $n$ roots in the complex plane, counted with multiplicity. Over the reals it may have fewer, since complex roots come in conjugate pairs; see [[complex-numbers]].

### Linear factors

If $x_0$ is a root of a degree-$n$ polynomial $f$, then $(x - x_0)$ divides it:

$$
f(x) = (x - x_0)\big(b_{n}x^{n-1} + \cdots + b_2 x + b_1\big)
$$

A degree-$n$ polynomial therefore has at most $n$ distinct roots, and when it has $n$ of them it splits completely:

$$
f(x) = a_n(x - x_1)(x - x_2)\cdots(x - x_n)
$$

The practical way to split off a factor is **polynomial long division**.

:::example Factoring $x^3 - 7x^2 - 10x + 16$
Guessing small integers, $f(1) = 1 - 7 - 10 + 16 = 0$, so $x_1 = 1$ is a root and $(x-1)$ divides $f$. Dividing,

$$
(x^3 - 7x^2 - 10x + 16) \div (x - 1) = x^2 - 6x - 16
$$

Each step cancels the current leading term and brings the next one down:

$$
\begin{align*}
x^3 - 7x^2 - 10x + 16 \;-\; x^2(x - 1) &= -6x^2 - 10x + 16 \\
-6x^2 - 10x + 16 \;-\; (-6x)(x - 1) &= -16x + 16 \\
-16x + 16 \;-\; (-16)(x - 1) &= 0
\end{align*}
$$

The multipliers $x^2$, $-6x$ and $-16$ read off as the quotient, and the final $0$ confirms the division was exact, so $f(x) = (x-1)(x^2 - 6x - 16)$, and the quadratic factors further as $(x+2)(x-8)$:

$$
f(x) = x^3 - 7x^2 - 10x + 16 = (x - 1)(x + 2)(x - 8)
$$
:::

## Rational functions

A **rational function** is a quotient of two polynomials:

$$
f(x) = \frac{g(x)}{h(x)} = \frac{a_m x^m + a_{m-1}x^{m-1} + \cdots + a_1 x + a_0}{b_n x^n + b_{n-1}x^{n-1} + \cdots + b_1 x + b_0}
$$

A polynomial is the special case $n = 0$. The quotient is called **proper** when $m < n$ and **improper** when $m \geq n$; an improper one can always be written as a polynomial plus a proper remainder by division, which is the first step of [[integration-techniques|partial fractions]].

## Reading off the features

Everything about a rational function is visible once numerator and denominator are **factored into linear factors as far as possible and common factors cancelled**. That cancellation step is what the whole analysis turns on, and the order matters: what was cancelled is not the same as what was never there.

**Zeros.** The linear factors remaining in the numerator $g(x)$ give the zeros of $f$.

**Poles.** The linear factors remaining in the denominator $h(x)$ give the **poles**. If a factor appears as $(x - x_0)^k$, then $x_0$ is a **pole of order $k$**, and the order decides the shape:

- $k$ **even**: a pole **without** sign change. The function goes to $+\infty$ on both sides, or to $-\infty$ on both sides.
- $k$ **odd**: a pole **with** sign change. The function goes to $+\infty$ on one side and $-\infty$ on the other.

:::example
$f(x) = \frac{1}{x+1}$ has a pole of order $1$ at $x = -1$, with a sign change.

$f(x) = \frac{1}{(x-1)^2}$ has a pole of order $2$ at $x = 1$, without one: it goes to $+\infty$ from both sides.
:::

**Domain gaps.** Before any cancelling, every zero of the denominator must be removed from the domain. These are the **gaps in the domain**, and a function is simply undefined there.

**Removable gaps.** The factors that cancelled *completely* are the **removable** gaps. The function still has no value there, because the original denominator vanishes, but the limit exists and is finite, so a single value can be assigned to make the function continuous. $\frac{x^2-1}{x-1}$ at $x = 1$ is the standard case: it is $x+1$ everywhere except at $1$, where it is undefined and where defining it as $2$ repairs everything.

The distinction between a pole and a removable gap is exactly whether the denominator's factor survived the cancellation.

## Behaviour at infinity

The limit as $x \to \infty$ is decided by the two leading terms alone, since every lower-order term is eventually negligible:

$$
\lim_{x \to \infty} f(x) = \begin{cases}
0 & \deg g < \deg h \\
\dfrac{a_m}{b_n} & \deg g = \deg h \\
\pm\infty & \deg g > \deg h
\end{cases}
$$

The three cases are the three ways the horizontal asymptote can behave: the $x$-axis, a horizontal line at the ratio of leading coefficients, or no asymptote at all. This is the same trichotomy as for [[sequences|rational sequences]], for the same reason.

:::note Three slips in the source's limit
It writes $\lim_{n \to \infty}$ where the variable is $x$; it gives the middle case as $\frac{a_n}{b_n}$, using the denominator's index $n$ for the numerator's leading coefficient, which is $a_m$; and it writes the third case as "$\frac{a_n}{b_n} \cdot \infty$". The magnitude does diverge, but the sign depends on the sign of $\frac{a_m}{b_n}$ and, as $x \to -\infty$, on the parity of $m - n$, so the honest statement is $\pm\infty$ with the sign worked out case by case.
:::

:::note Newton's method is not written up
The source begins a digression on **Newton's method** inside its discussion of zeros, motivating it with the observation that even $x^3 + x = 1$ cannot be solved in closed form and that any equation can be put in the form $f(x) = 0$. It then stops without giving the iteration.

For the record it is $x_{k+1} = x_k - \frac{f(x_k)}{f'(x_k)}$: follow the tangent at the current guess down to the axis and take that as the next guess. Convergence is quadratic near a simple root and can fail entirely from a bad start. Left open as a page of its own.
:::

:::note What was taken from this source
`functionAnalysis.mdx` is a broad German-language survey of school calculus: real functions, polynomials, rational functions, inverse functions, power, root, exponential, logarithmic and trigonometric functions, derivatives, monotonicity, curvature, extrema and inflection points. Almost all of it is already covered here, on [[real-functions]], [[differentiable-functions]], [[derivative-rules]], [[convexity]], [[continuous-functions]] and [[complex-numbers]], and the exponential and logarithm rules on [[exponentials-and-logarithms]].

The polynomial and rational-function material above is the part that had no page, so it is the only part ingested.
:::
