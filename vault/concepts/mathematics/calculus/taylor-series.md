---
title: Taylor Series
type: concept
created: 2026-09-12
updated: 2026-09-12
tags: [math, theory]
status: draft
sources: ["src:a2d0d7023b"]
---

# Taylor Series

> Replace a function near a point by the polynomial that agrees with it to as many derivatives as you like.

## From the tangent line up

A [[differentiable-functions|differentiable]] function is approximated near $x_0$ by its tangent, which is the **first-order Taylor polynomial**:

$$
f(x) \approx T_1(x) = f(x_0) + f'(x_0)(x - x_0)
$$

The error is the **remainder**

$$
R_1(f, x, x_0) = f(x) - T_1(x)
$$

and what makes the tangent a good approximation rather than merely a nearby line is that this error vanishes **faster than linearly**:

$$
\lim_{x \to x_0} \frac{R_1(f, x, x_0)}{x - x_0} = 0
$$

That suggests the obvious improvement: use more derivatives. If $f$ is $n$ times differentiable at $x_0$, the **$n$th-degree Taylor polynomial** is

$$
T_n(x) = f(x_0) + f'(x_0)(x - x_0) + \frac{f''(x_0)}{2!}(x - x_0)^2 + \cdots + \frac{f^{(n)}(x_0)}{n!}(x - x_0)^n
$$

or compactly

$$
T_n(x) = \sum_{k=0}^n \frac{f^{(k)}(x_0)}{k!}(x - x_0)^k
$$

The factorials are not decoration: they are exactly what makes the $k$th derivative of $T_n$ at $x_0$ equal $f^{(k)}(x_0)$, since differentiating $(x-x_0)^k$ $k$ times produces $k!$. The Taylor polynomial is the unique degree-$n$ polynomial agreeing with $f$ in value and first $n$ derivatives at the point.

With remainder $R_n(f, x, x_0) = f(x) - T_n(x)$, the same statement holds one order higher:

$$
\lim_{x \to x_0} \frac{R_n(f, x, x_0)}{(x - x_0)^{n}} = 0
$$

Each extra derivative captures more of the local behaviour, so the error shrinks faster as $x \to x_0$.

## Taylor's theorem

The limit statement says the error is small; **Taylor's theorem** says how small, by giving the remainder a closed form.

Let $f: [a,b] \to \mathbb{R}$ be $n+1$ times differentiable on an open interval containing $a$ and $x$. Then there exists some $y$ strictly between $a$ and $x$ with

$$
f(x) = \sum_{k=0}^n \frac{f^{(k)}(a)}{k!}(x - a)^k + R_n(f, x, a)
$$

where the remainder takes the **Lagrange form**

$$
R_n(f, x, a) = \frac{f^{(n+1)}(y)}{(n+1)!}(x - a)^{n+1}
$$

The remainder is the *next* term of the series with the derivative evaluated at an unknown intermediate point instead of at $a$. That is what makes it usable: the exact $y$ is unknown, but a **bound** on $f^{(n+1)}$ over the interval bounds the error.

The proof is repeated application of the [[mean-value-theorem|mean value theorem]], and the $n = 0$ case *is* the mean value theorem.

Dividing through recovers the limit statement,

$$
\frac{R_n(f, x, a)}{(x - a)^{n}} = \frac{f^{(n+1)}(y)}{(n+1)!}(x - a) \;\longrightarrow\; 0 \quad \text{as } x \to a
$$

since the factor $(x-a)$ goes to zero and $f^{(n+1)}$ is bounded near $a$.

:::example The exponential at $x_0 = 0$
Every derivative of $e^x$ is $e^x$, so $f^{(k)}(0) = 1$ for all $k$ and

$$
T_n(x) = \sum_{k=0}^n \frac{x^k}{k!}
$$

The remainder is

$$
R_n(f, x, 0) = \frac{e^{y}}{(n+1)!}\, x^{n+1}, \qquad y \in (0, x)
$$

For $x \in (0,1)$, $e^y \leq e < 3$ and $x^{n+1} < 1$, so

$$
|R_n(f, x, 0)| < \frac{e}{(n+1)!}
$$

At $n = 5$ this is $\frac{e}{6!} < \frac{3}{720} = \frac{1}{240}$: a fifth-degree polynomial gets $e^x$ right to better than half a percent across the whole unit interval, uniformly in $x$.
:::

:::example Sine at $x_0 = 0$
The derivatives of $\sin$ at $0$ cycle through $0, 1, 0, -1, \ldots$, killing every even term:

$$
T_1(x) = x, \qquad T_3(x) = x - \frac{x^3}{3!}, \qquad T_5(x) = x - \frac{x^3}{3!} + \frac{x^5}{5!}
$$

and in general

$$
\sin(x) = \sum_{k=0}^n \frac{(-1)^k}{(2k+1)!} x^{2k+1} + R_{2n+1}(f, x, 0)
$$

Here the remainder bound is free: $f^{(2n+2)}$ is $\pm\sin$ or $\pm\cos$, so $|f^{(2n+2)}(y)| \leq 1$ everywhere and

$$
|R_{2n+1}(f, x, 0)| \leq \frac{|x|^{2n+2}}{(2n+2)!}
$$

The bound holds for **all** $x$, not just near zero, which is why the sine series converges everywhere. $T_1(x) = x$ is the small-angle approximation that physics uses constantly.
:::

## The Taylor series

For a smooth function $f \in C^\infty$, letting $n \to \infty$ gives the **Taylor series** at $a$:

$$
T_\infty(x, a) = \sum_{k=0}^{\infty} \frac{f^{(k)}(a)}{k!} (x-a)^k
$$

a [[power-series|power series]] centred at $a$, and everything known about power series applies: it has a **radius of convergence** $r$, which may be $0$, finite, or infinite.

Two failures are possible, and they are different failures.

- the series may **not converge** away from $a$, when $r = 0$;
- the series may converge and **converge to the wrong thing**. Inside the radius of convergence it defines *some* smooth function, and that function equals $f$ only when $f$ is **analytic** at $a$.

:::example A smooth function whose Taylor series is useless
$$
f(x) = \begin{cases}
e^{-1/x^2} & x \neq 0 \\
0 & x = 0
\end{cases}
$$

This is infinitely differentiable everywhere, and **every** derivative at the origin vanishes:

$$
f^{(k)}(0) = 0 \quad \text{for all } k
$$

because $e^{-1/x^2}$ goes to zero faster than any polynomial grows. So its Taylor series at $0$ is identically zero, converges everywhere, and agrees with $f$ at exactly one point.

Smooth is therefore strictly weaker than analytic, and the gap is not a technicality: it is the whole reason "analytic" is a separate word. It is also why bump functions exist, which is what makes partitions of unity and compactly supported smooth kernels possible.
:::

Where the series does converge to $f$, it is the cleanest possible description of the function: an infinite list of numbers, its derivatives at one point, determining it everywhere in a neighbourhood.

:::note Where Taylor expansions get used here
Almost every second-order optimization method is a Taylor argument: Newton's method minimizes the second-order Taylor polynomial of the objective at the current iterate, and the quadratic form that appears is the Hessian. Gradient descent is the first-order version. The bias-correction terms in Adam, the reparameterizations behind natural gradients, and the local analyses on [[convexity]] and [[convex-optimization]] are all reading a function through its Taylor polynomial at a point.
:::
